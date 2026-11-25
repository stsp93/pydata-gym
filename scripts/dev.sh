#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

trap 'kill 0' EXIT

echo "Starting Python for ML backend on http://127.0.0.1:8000 ..."
.venv/bin/uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000 &

echo "Starting Python for ML frontend on http://127.0.0.1:5173 ..."
(cd frontend && npm run dev) &

wait
