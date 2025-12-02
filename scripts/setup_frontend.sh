#!/usr/bin/env zsh
set -euo pipefail

BASE_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$BASE_DIR/frontend"

echo "Installing frontend dependencies (npm)..."
npm install

echo "Frontend setup complete. To run the frontend: ./scripts/run_frontend.sh"
