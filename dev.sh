#!/usr/bin/env bash
# Sobe a API (porta 8000) e a interface (porta 5173) juntas. Ctrl+C encerra as duas.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"

command -v uv  >/dev/null || { echo "Instale o uv: brew install uv"; exit 1; }
command -v npm >/dev/null || { echo "Instale o Node: brew install node"; exit 1; }

(cd "$ROOT/backend" && uv sync --quiet)
[ -d "$ROOT/frontend/node_modules" ] || (cd "$ROOT/frontend" && npm install)

trap 'kill 0' EXIT INT TERM
(cd "$ROOT/backend" && uv run uvicorn netmap.main:app --reload --port 8000) &
(cd "$ROOT/frontend" && npm run dev -- --port 5173 --strictPort) &

echo ""
echo "  Abra no navegador: http://localhost:5173"
echo ""
wait
