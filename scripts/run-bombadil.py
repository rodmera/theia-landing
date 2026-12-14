#!/usr/bin/env python3
"""Ejecuta Bombadil (property-based UI testing) contra theia-landing en servidor local estilo GitHub Pages."""
from __future__ import annotations

import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
_TIME_LIMIT_RE = re.compile(r"^\s*(\d+)\s*([smh]?)\s*$", re.IGNORECASE)
_TIME_UNITS = {"": 1, "s": 1, "m": 60, "h": 3600}


class _DaemonHTTPServer(ThreadingHTTPServer):
    daemon_threads = True


class GitHubPagesHandler(SimpleHTTPRequestHandler):
    """Sirve archivos estáticos resolviendo URLs sin extensión (.html) como GitHub Pages."""

    timeout = 5.0

    def send_head(self):
        raw_path = unquote(self.path.split("#", 1)[0].split("?", 1)[0])
        rel_parts = [p for p in raw_path.split("/") if p]
        if any(p.startswith(".") for p in rel_parts):
            self.send_error(404, "Not found")
            return None
        return super().send_head()

    def translate_path(self, path: str) -> str:
        translated = super().translate_path(path)
        p = Path(translated)
        if not p.exists() and not p.suffix:
            html_cand = Path(f"{translated}.html")
            if html_cand.is_file():
                return str(html_cand)
        return translated

    def log_message(self, format: str, *args) -> None:
        pass


def _find_bombadil() -> str:
    found = shutil.which("bombadil")
    if found:
        return found
    local_bin = Path.home() / ".local/bin/bombadil"
    if local_bin.is_file() and os.access(local_bin, os.X_OK):
        return str(local_bin)
    raise FileNotFoundError("bombadil no encontrado en PATH ni en ~/.local/bin/bombadil")


def parse_time_limit(time_limit: str) -> tuple[int, str]:
    m = _TIME_LIMIT_RE.match(time_limit or "")
    if not m:
        raise ValueError(f"time_limit inválido: {time_limit!r} (ej: 30s, 2m, 1h)")
    val = int(m.group(1))
    if val <= 0:
        raise ValueError(f"time_limit debe ser > 0: {time_limit!r}")
    unit = (m.group(2) or "s").lower()
    return val * _TIME_UNITS[unit], f"{val}{unit}"


def prepare_output_path(output_path: str | None) -> str:
    if output_path is None:
        base = Path(tempfile.mkdtemp(prefix="bombadil-theia-"))
        return str(base / "trace")
    raw = str(output_path).strip()
    if not raw or raw in (".", ".."):
        raise ValueError(f"output_path inválido: {output_path!r}")
    p = Path(raw).expanduser()
    resolved = p.resolve(strict=False)
    root_res = ROOT.resolve()
    cwd_res = Path.cwd().resolve()
    exact_protected = {
        Path("/"),
        Path.home().resolve(),
        cwd_res,
        Path(tempfile.gettempdir()).resolve(),
    }
    tree_protected = [
        root_res,
        *(Path(p).resolve() for p in ("/etc", "/var", "/usr", "/bin", "/sbin", "/lib", "/boot", "/dev", "/proc", "/sys")),
    ]
    if (
        resolved in exact_protected
        or resolved in root_res.parents
        or resolved in cwd_res.parents
        or any(resolved.is_relative_to(tp) for tp in tree_protected)
    ):
        raise ValueError(f"output_path apunta a ruta protegida: {resolved}")
    if p.is_symlink() or p.is_file():
        p.unlink()
    elif p.is_dir():
        tmp_root = Path(tempfile.gettempdir()).resolve()
        if resolved.is_relative_to(tmp_root) and resolved != tmp_root:
            shutil.rmtree(p)
        else:
            raise ValueError(f"output_path apunta a un directorio existente fuera de {tmp_root}: {resolved}")
    p.parent.mkdir(parents=True, exist_ok=True)
    return str(p)


def _kill_process_group(proc: subprocess.Popen) -> None:
    try:
        os.killpg(proc.pid, signal.SIGTERM)
    except OSError:
        pass
    try:
        proc.wait(timeout=1.5)
    except (subprocess.TimeoutExpired, OSError):
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except OSError:
            pass
        try:
            proc.wait(timeout=1.0)
        except (subprocess.TimeoutExpired, OSError):
            pass


def run_bombadil(
    *,
    time_limit: str = "30s",
    output_path: str | None = None,
    exit_on_violation: bool = True,
) -> int:
    limit_s, norm_limit = parse_time_limit(time_limit)
    bombadil_bin = _find_bombadil()
    out_str = prepare_output_path(output_path)

    handler = partial(GitHubPagesHandler, directory=str(ROOT))
    server = _DaemonHTTPServer(("127.0.0.1", 0), handler)
    srv_started = False
    srv_thread: threading.Thread | None = None
    proc: subprocess.Popen | None = None
    prev_sigterm = None
    try:
        if threading.current_thread() is threading.main_thread():
            prev_sigterm = signal.getsignal(signal.SIGTERM)
            signal.signal(signal.SIGTERM, lambda *_: (_ for _ in ()).throw(SystemExit(143)))
        port = int(server.server_address[1])
        srv_thread = threading.Thread(target=server.serve_forever, daemon=True)
        srv_thread.start()
        srv_started = True
        cmd = [
            bombadil_bin,
            "browser",
            "test",
            "--headless",
            "--time-limit",
            norm_limit,
            "--output-path",
            out_str,
        ]
        if exit_on_violation:
            cmd.append("--exit-on-violation")
        cmd.append(f"http://127.0.0.1:{port}/")
        proc = subprocess.Popen(cmd, start_new_session=True)
        try:
            return proc.wait(timeout=limit_s + 30)
        except subprocess.TimeoutExpired:
            _kill_process_group(proc)
            print(f"[bombadil] timeout tras {limit_s + 30}s", file=sys.stderr)
            return 124
    finally:
        if proc is not None and proc.poll() is None:
            _kill_process_group(proc)
        try:
            if srv_started:
                server.shutdown()
        finally:
            server.server_close()
            if srv_thread is not None:
                srv_thread.join(timeout=2.0)
            if prev_sigterm is not None:
                signal.signal(signal.SIGTERM, prev_sigterm)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Property-based UI testing con Bombadil para theia-landing.")
    ap.add_argument("--time-limit", default="30s", help="Duración de exploración (default: 30s)")
    ap.add_argument("--output-path", default=None, help="Archivo/directorio de traza (default: único en /tmp)")
    ap.add_argument("--no-exit-on-violation", action="store_true", help="Continuar hasta agotar time-limit aunque haya violaciones")
    args = ap.parse_args(argv)
    try:
        return run_bombadil(
            time_limit=args.time_limit,
            output_path=args.output_path,
            exit_on_violation=not args.no_exit_on_violation,
        )
    except (FileNotFoundError, ValueError, OSError) as exc:
        print(f"[bombadil] {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
