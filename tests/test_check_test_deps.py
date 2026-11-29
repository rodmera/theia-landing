"""Pruebas del chequeo rápido de dependencias de tests (check_test_deps.py)."""
from pathlib import Path

import check_test_deps


def test_real_tests_dir_has_no_undeclared_imports():
    tests_dir = Path(__file__).resolve().parent
    missing = check_test_deps.find_undeclared_imports(tests_dir, tests_dir / "requirements.txt")
    assert missing == [], f"Imports no declarados en tests/requirements.txt: {missing}"


def test_detects_undeclared_third_party_import_and_maps_bs4(tmp_path):
    tdir = tmp_path / "tests"
    tdir.mkdir()
    req = tdir / "requirements.txt"
    req.write_text("pytest==8.3.4\n", encoding="utf-8")
    (tdir / "test_sample.py").write_text("import json\nimport bs4\nimport requests\n", encoding="utf-8")

    missing = check_test_deps.find_undeclared_imports(tdir, req, root=tmp_path)
    assert ("test_sample.py", "bs4", "beautifulsoup4") in missing
    assert ("test_sample.py", "requests", "requests") in missing
    assert all(m[1] != "json" for m in missing)

    req.write_text("pytest==8.3.4\nbeautifulsoup4==4.15.0\nrequests==2.32.0\n", encoding="utf-8")
    assert check_test_deps.find_undeclared_imports(tdir, req, root=tmp_path) == []
