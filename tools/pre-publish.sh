#!/usr/bin/env bash
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO"

echo "[pre-publish] 1/2 Corriendo suite pytest..."
python3 -m pytest tests/ -q --tb=short -n "${PYTEST_WORKERS:-2}" --dist loadfile

PORT="$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1]); s.close()')"
SERVE_DIR="$REPO/_site"
TMP_STAGE=""

cleanup() {
  if [ -n "${SRV_PID:-}" ]; then
    kill "$SRV_PID" 2>/dev/null || true
  fi
  if [ -n "$TMP_STAGE" ]; then
    python3 -c 'import shutil, sys; shutil.rmtree(sys.argv[1], ignore_errors=True)' "$TMP_STAGE"
  fi
}
trap cleanup EXIT

if [ ! -d "$SERVE_DIR" ]; then
  TMP_STAGE="$(mktemp -d)"
  python3 - "$REPO" "$TMP_STAGE" <<'PY'
import pathlib, shutil, sys

repo = pathlib.Path(sys.argv[1])
dst = pathlib.Path(sys.argv[2])
shutil.copytree(repo, dst, dirs_exist_ok=True, ignore=shutil.ignore_patterns(".git", "screenshots", "tests", ".venv", "__pycache__"))
PY
  python3 "$REPO/tools/render-posts-preview.py" "$REPO" "$TMP_STAGE" >/dev/null
  SERVE_DIR="$TMP_STAGE"
fi

python3 "$REPO/tests/serve_local.py" "$PORT" "$SERVE_DIR" >/dev/null 2>&1 &
SRV_PID=$!

for _ in $(seq 1 30); do
  if python3 -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:${PORT}/', timeout=2)" >/dev/null 2>&1; then
    break
  fi
  sleep 0.2
done

echo "[pre-publish] 2/2 Corriendo check-site-layout.py sobre todo el sitemap (360,390,430,1280)..."
python3 "$REPO/tools/check-site-layout.py" --base "http://127.0.0.1:${PORT}" --widths 360,390,430,1280
