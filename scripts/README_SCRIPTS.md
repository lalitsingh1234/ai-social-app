# Scripts in scripts/

Small zsh helper scripts included in `scripts/`:

- `setup_backend.sh` — create `.venv` and install backend deps (Python + Pillow)
- `run_backend.sh` — run `uvicorn backend.app.main:app` (dev)
- `setup_frontend.sh` — run `npm install` in `frontend/`
- `run_frontend.sh` — run `npm run dev` in `frontend/`
- `dev_start.sh` — start backend & frontend in background (logs in `logs/`, pids in `./.backend.pid` and `./.frontend.pid`)
- `stop_dev.sh` — stop the backgrounded processes created by `dev_start.sh`

Permissions: make scripts executable:

```zsh
chmod +x scripts/*.sh
```

Logs created by `dev_start.sh` are stored in `./logs/`.
