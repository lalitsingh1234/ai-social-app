#!/usr/bin/env zsh
set -euo pipefail

# Start backend and frontend in background, write PIDs to top-level files, logs to ./logs/
BASE_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$BASE_DIR"

mkdir -p "$BASE_DIR/logs"

echo "Starting backend in background (logs/backend.log)..."
nohup ./scripts/run_backend.sh > "$BASE_DIR/logs/backend.log" 2>&1 &
echo $! > "$BASE_DIR/.backend.pid"
sleep 1

echo "Starting frontend in background (logs/frontend.log)..."
nohup ./scripts/run_frontend.sh > "$BASE_DIR/logs/frontend.log" 2>&1 &
echo $! > "$BASE_DIR/.frontend.pid"

echo "Started backend(pid $(cat $BASE_DIR/.backend.pid)) and frontend(pid $(cat $BASE_DIR/.frontend.pid))."
echo "Tail logs with: tail -f logs/backend.log logs/frontend.log"
