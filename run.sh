#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
VENV="$ROOT/backend/.venv"
PY="$VENV/bin/python"

if [ ! -d "$VENV" ]; then
  echo "[run] creating Python venv..."
  python3 -m venv "$VENV"
fi

echo "[run] installing backend dependencies..."
"$PY" -m pip install -q -r "$ROOT/backend/requirements.txt"

if [ ! -d "$ROOT/frontend/node_modules" ]; then
  echo "[run] installing frontend dependencies..."
  (cd "$ROOT/frontend" && npm install --no-audit --no-fund)
fi

cleanup() {
  trap - EXIT INT TERM
  kill 0 2>/dev/null || true
  wait 2>/dev/null || true
}
trap cleanup EXIT INT TERM

echo "[run] starting backend on http://127.0.0.1:5000"
(cd "$ROOT" && "$PY" backend/app.py) &

echo "[run] starting frontend on http://127.0.0.1:5173"
(cd "$ROOT/frontend" && npm run dev) &

echo "[run] press Ctrl+C to stop both."
wait
