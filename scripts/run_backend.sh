#!/usr/bin/env zsh
set -euo pipefail

BASE_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$BASE_DIR"

if [ ! -f .venv/bin/activate ]; then
  echo "No venv found. Run ./scripts/setup_backend.sh first." >&2
  exit 1
fi

# load .env if present and export variables
if [ -f "$BASE_DIR/.env" ]; then
  echo "Loading environment variables from .env"
  set -a
  # shellcheck disable=SC1090
  source "$BASE_DIR/.env"
  set +a
fi

echo "Starting backend (uvicorn) on http://localhost:8000 ..."
source .venv/bin/activate
export PYTHONPATH="$BASE_DIR"
uvicorn backend.app.main:app --reload --port 8000
