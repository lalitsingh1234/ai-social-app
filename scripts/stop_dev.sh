#!/usr/bin/env zsh
set -euo pipefail

BASE_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$BASE_DIR"

if [ -f .backend.pid ]; then
  bpid=$(cat .backend.pid)
  echo "Stopping backend pid $bpid"
  kill $bpid || true
  rm -f .backend.pid
fi

if [ -f .frontend.pid ]; then
  fpid=$(cat .frontend.pid)
  echo "Stopping frontend pid $fpid"
  kill $fpid || true
  rm -f .frontend.pid
fi

echo "Stopped dev services."
