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
import html, pathlib, re, shutil, sys

repo = pathlib.Path(sys.argv[1])
dst = pathlib.Path(sys.argv[2])
shutil.copytree(repo, dst, dirs_exist_ok=True, ignore=shutil.ignore_patterns(".git", "screenshots", "tests", ".venv", "__pycache__"))

layout = (repo / "_layouts/post.html").read_text(encoding="utf-8")
for path in sorted((repo / "_posts").glob("*.md")):
    raw = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)", raw, re.S)
    if not m:
        continue
    fm_txt, body = m.group(1), m.group(2)
    title_m = re.search(r'^title:\s*["\']?(.*?)["\']?\s*$', fm_txt, re.M)
    title = title_m.group(1) if title_m else path.stem
    slug = path.stem[11:]
    paras = []
    for blk in re.split(r"\n\s*\n", body.strip()):
        blk = blk.strip()
        if not blk or blk.startswith("|"):
            continue
        if blk.startswith("### "):
            paras.append(f"<h3>{html.escape(blk[4:].strip())}</h3>")
        elif blk.startswith("## "):
            paras.append(f"<h2>{html.escape(blk[3:].strip())}</h2>")
        elif blk.startswith("# "):
            paras.append(f"<h1>{html.escape(blk[2:].strip())}</h1>")
        else:
            paras.append(f"<p>{html.escape(blk)}</p>")
    rendered = layout.replace("{{ page.title }}", html.escape(title)).replace("{{ content }}", "\n".join(paras))
    rendered = re.sub(r"\{%-?.*?-%\}", "", rendered, flags=re.S)
    rendered = re.sub(r"\{\{.*?\}\}", "", rendered)
    out_dir = dst / "blog" / slug
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "index.html").write_text(rendered, encoding="utf-8")
PY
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
