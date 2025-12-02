#!/usr/bin/env zsh
set -e

# Simple helper to create venv, install deps, and run the FastAPI backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt

# Run uvicorn on port 8000
uvicorn backend.app.main:app --reload --port 8000
