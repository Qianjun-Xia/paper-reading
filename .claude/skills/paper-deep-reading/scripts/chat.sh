#!/usr/bin/env bash
# Start the in-note chat server (if not already running) and open the site.
# Idempotent: safe to run repeatedly. Uses claude.ai / Max via serve.py.
#
# Usage: chat.sh [PORT] [OPEN_PATH]
#   PORT       default 8765
#   OPEN_PATH  page to open, default index.html (e.g. "【arXiv'2026】rigidformer.html")
set -euo pipefail

PORT="${1:-8765}"
OPEN_PATH="${2:-index.html}"

# repo root = four levels up from this script (.../.claude/skills/paper-deep-reading/scripts)
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/../../../.." && pwd)"
cd "$REPO_ROOT"

URL="http://localhost:${PORT}/"
PAGE_URL="${URL}$(python3 -c "import urllib.parse,sys; print(urllib.parse.quote(sys.argv[1]))" "$OPEN_PATH")"

# (re)build so site/ is fresh with any new notes / chat history
python3 .claude/skills/paper-deep-reading/scripts/build_html.py --notes notes --out site >/dev/null 2>&1 || true

if curl -s -o /dev/null "${URL}api/health" 2>/dev/null; then
  echo "chat server already running on :${PORT}"
else
  echo "starting chat server on :${PORT} (backend: claude -p via Max)…"
  mkdir -p "$REPO_ROOT/.claude/.cache"
  LOG="$REPO_ROOT/.claude/.cache/chat-server.log"
  nohup python3 .claude/skills/paper-deep-reading/scripts/serve.py \
      --port "$PORT" --notes notes --site site --model sonnet \
      > "$LOG" 2>&1 &
  echo "  pid $! · log $LOG"
  # wait up to ~10s for health
  for _ in $(seq 1 40); do
    curl -s -o /dev/null "${URL}api/health" 2>/dev/null && break
    sleep 0.25
  done
fi

echo "opening ${PAGE_URL}"
( xdg-open "$PAGE_URL" >/dev/null 2>&1 \
  || python3 -m webbrowser "$PAGE_URL" >/dev/null 2>&1 \
  || echo "无法自动打开浏览器，请手动访问：${PAGE_URL}" ) &
