#!/usr/bin/env python3
"""Verifica en <0.1s que todo import de terceros en tests/ esté declarado en tests/requirements.txt."""
from __future__ import annotations

import ast
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
IMPORT_TO_PKG = {
    "bs4": "beautifulsoup4",
    "cv2": "opencv-python",
    "dateutil": "python-dateutil",
    "dotenv": "python-dotenv",
    "jwt": "pyjwt",
    "PIL": "pillow",
    "yaml": "pyyaml",
}


def _norm(name: str) -> str:
    return name.strip().lower().replace("-", "_")


def load_declared_packages(req_path: Path) -> set[str]:
    pkgs: set[str] = set()
    for raw in req_path.read_text(encoding="utf-8").splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line or line.startswith("-"):
            continue
        pkg = re.split(r"[=<>!~\[;\s]", line, maxsplit=1)[0]
        if pkg:
            pkgs.add(_norm(pkg))
    return pkgs


def local_module_names(root: Path, tests_dir: Path) -> set[str]:
    names = {p.stem for p in tests_dir.glob("*.py")}
    names |= {p.stem for p in root.glob("*.py")}
    scripts_dir = root / ".agents"
    if scripts_dir.is_dir():
        names |= {p.stem for p in scripts_dir.rglob("*.py")}
    return names


def find_undeclared_imports(
    tests_dir: Path,
    req_path: Path,
    *,
    root: Path | None = None,
) -> list[tuple[str, str, str]]:
    base = root or tests_dir.parent
    declared = load_declared_packages(req_path)
    local_mods = local_module_names(base, tests_dir)
    stdlib = set(sys.stdlib_module_names)
    missing: list[tuple[str, str, str]] = []

    for py_file in sorted(tests_dir.glob("*.py")):
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        seen_in_file: set[str] = set()
        for node in ast.walk(tree):
            mods: list[str] = []
            if isinstance(node, ast.Import):
                mods = [alias.name.split(".")[0] for alias in node.names]
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                mods = [node.module.split(".")[0]]
            for mod in mods:
                if mod in seen_in_file or mod in stdlib or mod in local_mods:
                    continue
                seen_in_file.add(mod)
                pkg = IMPORT_TO_PKG.get(mod, mod)
                if _norm(pkg) not in declared:
                    missing.append((py_file.name, mod, pkg))
    return missing


def main() -> int:
    tests_dir = ROOT / "tests"
    req_path = tests_dir / "requirements.txt"
    missing = find_undeclared_imports(tests_dir, req_path, root=ROOT)
    if missing:
        for fname, mod, pkg in missing:
            print(
                f"ERROR: tests/{fname} importa '{mod}' pero '{pkg}' no está en tests/requirements.txt",
                file=sys.stderr,
            )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
