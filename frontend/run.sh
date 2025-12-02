#!/usr/bin/env zsh
set -e

# Helper to install frontend deps (if needed) and run Vite dev server
cd frontend
if [ ! -d "node_modules" ]; then
  npm install
fi
npm run dev
