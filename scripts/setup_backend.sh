#!/usr/bin/env zsh
set -euo pipefail

# Create and populate Python virtualenv for backend
BASE_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$BASE_DIR"

if [ -d ".venv" ]; then
  echo ".venv already exists — skipping venv creation"
else
  echo "Creating Python venv at .venv..."
  python3 -m venv .venv
fi

echo "Activating venv and installing backend requirements..."
source .venv/bin/activate
pip install --upgrade pip
pip install -r backend/requirements.txt

echo "Backend setup complete. To run the backend: ./scripts/run_backend.sh"
