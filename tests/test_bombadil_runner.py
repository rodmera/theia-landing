"""Tests unitarios para scripts/run-bombadil.py (sin abrir navegador real)."""
from __future__ import annotations

from functools import partial
import importlib.util
from pathlib import Path
import subprocess
import tempfile
import threading
from unittest.mock import MagicMock, patch
import urllib.error
import urllib.request

import pytest

SCRIPT = Path(__file__).resolve().parent.parent / "scripts/run-bombadil.py"
spec = importlib.util.spec_from_file_location("run_bombadil", SCRIPT)
mod = importlib.util.module_from_spec(spec)
assert spec and spec.loader
spec.loader.exec_module(mod)


def test_github_pages_handler_http_extensionless_query_and_dotfiles(tmp_path: Path) -> None:
    (tmp_path / "nosotros.html").write_text("<h1>Nosotros</h1>", encoding="utf-8")
    (tmp_path / ".secret").write_text("hidden", encoding="utf-8")
    (tmp_path / ".git").mkdir()
    (tmp_path / ".git" / "HEAD").write_text("ref: refs/heads/main", encoding="utf-8")
    handler = partial(mod.GitHubPagesHandler, directory=str(tmp_path))
    srv = mod._DaemonHTTPServer(("127.0.0.1", 0), handler)
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    hung = None
    try:
        port = srv.server_address[1]
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/nosotros?utm=1", timeout=3) as resp:
            assert resp.status == 200 and "Nosotros" in resp.read().decode("utf-8")
        for blocked in ("/.secret", "/%2esecret", "/.git/HEAD", "/%2egit/HEAD", "/../etc/passwd", "/%2e%2e/etc/passwd"):
            with pytest.raises(urllib.error.HTTPError) as err_dot:
                urllib.request.urlopen(f"http://127.0.0.1:{port}{blocked}", timeout=3)
            assert err_dot.value.code == 404

        import socket as _sock
        from concurrent.futures import ThreadPoolExecutor

        def _get_status(_):
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/nosotros", timeout=3) as r:
                return r.status

        hung = _sock.create_connection(("127.0.0.1", port), timeout=2)
        with ThreadPoolExecutor(max_workers=4) as ex:
            statuses = list(ex.map(_get_status, range(4)))
        assert statuses == [200, 200, 200, 200]
        with pytest.raises(urllib.error.HTTPError) as err_404:
            urllib.request.urlopen(f"http://127.0.0.1:{port}/no-existe", timeout=3)
        assert err_404.value.code == 404
    finally:
        srv.shutdown()
        srv.server_close()
        t.join(timeout=2.0)
        assert not t.is_alive()
        if hung is not None:
            hung.close()


def test_run_bombadil_serves_http_during_run_and_closes_after_timeout(tmp_path: Path) -> None:
    out_trace = tmp_path / "trace"
    out_trace.write_text("old")
    seen_url: list[str] = []
    seen_cmd: list[str] = []

    def fake_popen(cmd, start_new_session=False):
        assert start_new_session is True
        seen_cmd.extend(cmd)
        url = cmd[-1]
        seen_url.append(url)
        with urllib.request.urlopen(url, timeout=3) as resp:
            assert resp.status == 200
        proc = MagicMock(pid=12345)
        proc.poll.return_value = 0
        proc.wait.return_value = 0
        return proc

    with patch.object(mod, "_find_bombadil", return_value="/usr/bin/bombadil"), \
         patch.object(mod.subprocess, "Popen", side_effect=fake_popen):
        rc = mod.run_bombadil(time_limit=" 10 ", output_path=str(out_trace), exit_on_violation=True)

    assert rc == 0 and not out_trace.exists()
    assert "--time-limit" in seen_cmd and seen_cmd[seen_cmd.index("--time-limit") + 1] == "10s"
    assert "--headless" in seen_cmd and "--exit-on-violation" in seen_cmd
    with pytest.raises(urllib.error.URLError):
        urllib.request.urlopen(seen_url[0], timeout=1)

    # TimeoutExpired mata el grupo de procesos y apaga el servidor
    seen_url2: list[str] = []
    proc_to = MagicMock(pid=99999)
    proc_to.poll.return_value = -15
    proc_to.wait.side_effect = [subprocess.TimeoutExpired(["bombadil"], 35), -15]

    def fake_popen_to(cmd, start_new_session=False):
        assert "--exit-on-violation" not in cmd
        seen_url2.append(cmd[-1])
        return proc_to

    with patch.object(mod, "_find_bombadil", return_value="/usr/bin/bombadil"), \
         patch.object(mod.subprocess, "Popen", side_effect=fake_popen_to), \
         patch.object(mod.os, "killpg") as mock_killpg:
        rc_to = mod.run_bombadil(time_limit="5s", output_path=str(tmp_path / "t2"), exit_on_violation=False)
    assert rc_to == 124 and mock_killpg.called
    with pytest.raises(urllib.error.URLError):
        urllib.request.urlopen(seen_url2[0], timeout=1)

    # KeyboardInterrupt en proc.wait() mata el grupo de procesos si sigue vivo
    proc_kb = MagicMock(pid=88888)
    proc_kb.poll.return_value = None
    proc_kb.wait.side_effect = [KeyboardInterrupt(), subprocess.TimeoutExpired(["bombadil"], 1.5), -9]
    with patch.object(mod, "_find_bombadil", return_value="/usr/bin/bombadil"), \
         patch.object(mod.subprocess, "Popen", return_value=proc_kb), \
         patch.object(mod.os, "killpg") as mock_killpg_kb:
        with pytest.raises(KeyboardInterrupt):
            mod.run_bombadil(time_limit="5s", output_path=str(tmp_path / "t_kb"))
    assert mock_killpg_kb.call_count == 2  # SIGTERM + SIGKILL fallback

    # SIGTERM durante proc.wait() dispara limpieza del grupo de procesos
    import signal as _sig
    proc_term = MagicMock(pid=77777)
    proc_term.poll.return_value = None
    wait_calls = {"n": 0}

    def wait_sigterm(timeout=None):
        wait_calls["n"] += 1
        if wait_calls["n"] == 1:
            h = _sig.getsignal(_sig.SIGTERM)
            h(_sig.SIGTERM, None)
        return 0

    proc_term.wait.side_effect = wait_sigterm
    with patch.object(mod, "_find_bombadil", return_value="/usr/bin/bombadil"), \
         patch.object(mod.subprocess, "Popen", return_value=proc_term), \
         patch.object(mod.os, "killpg") as mock_killpg_term:
        with pytest.raises(SystemExit) as se:
            mod.run_bombadil(time_limit="5s", output_path=str(tmp_path / "t_sig"))
    assert se.value.code == 143 and mock_killpg_term.called

    # Popen con OSError apaga servidor y main() retorna 2
    with patch.object(mod, "_find_bombadil", return_value="/usr/bin/bombadil"), \
         patch.object(mod.subprocess, "Popen", side_effect=OSError("exec failed")):
        assert mod.main(["--output-path", str(tmp_path / "t_os")]) == 2

    # Error antes de iniciar srv_thread no hace deadlock en server.shutdown()
    with patch.object(mod, "_find_bombadil", return_value="/usr/bin/bombadil"), \
         patch.object(mod.threading, "Thread", side_effect=RuntimeError("thread fail")):
        with pytest.raises(RuntimeError, match="thread fail"):
            mod.run_bombadil(time_limit="5s", output_path=str(tmp_path / "t3"))


def test_prepare_output_path_validation_time_limit_and_find_bombadil(tmp_path: Path, capsys) -> None:
    for bad in ("/", ".", "./", "../", str(Path.cwd()), str(Path.home()), str(mod.ROOT), str(mod.ROOT / "tests"), tempfile.gettempdir(), "/etc/foo", "/var/log", "/usr/local"):
        with pytest.raises(ValueError, match="protegida|inválido"):
            mod.prepare_output_path(bad)

    home_dir = tmp_path / "fake_home_sub"
    home_dir.mkdir()
    (home_dir / "keep.txt").write_text("importante")
    with patch.object(mod.tempfile, "gettempdir", return_value="/tmp/other_tmp"):
        with pytest.raises(ValueError, match="fuera de"):
            mod.prepare_output_path(str(home_dir))
    assert (home_dir / "keep.txt").exists()

    # Borrado de directorio existente y symlink roto
    dir_old = tmp_path / "old_dir"
    dir_old.mkdir()
    (dir_old / "a.txt").write_text("1")
    mod.prepare_output_path(str(dir_old))
    assert not dir_old.exists()

    sym = tmp_path / "dangling"
    sym.symlink_to("/nonexistent/target")
    mod.prepare_output_path(str(sym))
    assert not sym.is_symlink()

    auto_out = mod.prepare_output_path(None)
    assert Path(auto_out).parent.exists()
    Path(auto_out).parent.rmdir()

    for bad_t in ("0s", "-5s", "abc", ""):
        with pytest.raises(ValueError):
            mod.parse_time_limit(bad_t)
    assert mod.parse_time_limit("2M") == (120, "2m")

    # _find_bombadil PATH, fallback ~/.local/bin/bombadil y FileNotFoundError real
    with patch.object(mod.shutil, "which", return_value="/opt/bombadil"):
        assert mod._find_bombadil() == "/opt/bombadil"
    fake_home = tmp_path / "h"
    (fake_home / ".local/bin").mkdir(parents=True)
    bin_f = fake_home / ".local/bin/bombadil"
    bin_f.write_text("#!/bin/sh\n")
    bin_f.chmod(0o755)
    with patch.object(mod.shutil, "which", return_value=None), \
         patch.object(mod.Path, "home", return_value=fake_home):
        assert mod._find_bombadil() == str(bin_f)
    bin_f.unlink()
    with patch.object(mod.shutil, "which", return_value=None), \
         patch.object(mod.Path, "home", return_value=fake_home):
        assert mod.main([]) == 2 and "no encontrado" in capsys.readouterr().err
