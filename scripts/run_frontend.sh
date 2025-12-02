#!/usr/bin/env zsh
set -euo pipefail

BASE_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$BASE_DIR/frontend"

echo "Starting frontend (Vite dev server)..."
npm run dev
