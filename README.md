# AI Social — prototype

Minimal prototype of an AI-powered social media app (Instagram-like) that supports generating images & short video/GIFs from prompts and a pluggable backend that can host multiple LLM / generation adapters.

This scaffold is intended as a dev starting point. It provides:

- FastAPI backend (`backend/`) exposing HTTP endpoints for model discovery and generation.
- A pluggable `ModelAdapter` interface so you can add OpenAI, Hugging Face, local models, or other providers.
- Lightweight Vite + React frontend (`frontend/`) with a simple UI to select a model, enter a prompt and generate images/videos.
- Mock image/video generators implemented with Pillow so you can try the flow without heavy ML dependencies.

Notes:
- Replacing the mock adapters with real models is documented below.
- For production usage with real models (Stable Diffusion, Llama, etc.) you'll likely need GPU hosts, Docker, and queues/workers.

## Quick dev run (macOS)

Backend (Python 3.10+ recommended):

```bash
# create venv
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
# run backend
uvicorn backend.app.main:app --reload --port 8000
```

Frontend (Node.js 16+ recommended):

```bash
cd frontend
npm install
npm run dev
# open http://localhost:5173
```

## Quickstart (automated)

If you'd like to automate the steps above, this repo includes small zsh helper scripts under `scripts/` that:


Make scripts executable and run them from the repository root:

```zsh
chmod +x scripts/*.sh
./scripts/setup_backend.sh     # creates .venv and installs backend deps
./scripts/setup_frontend.sh    # runs npm install in frontend/
./scripts/run_backend.sh       # starts uvicorn (dev)
./scripts/run_frontend.sh      # starts Vite dev server

# or start both in background (logs in ./logs/)
./scripts/dev_start.sh

# stop both started by dev_start.sh
./scripts/stop_dev.sh
```

---

If you're happy with the automated scripts, here's a one-line checklist to get running now:

```zsh
# from repo root
chmod +x scripts/*.sh
./scripts/setup_backend.sh
./scripts/setup_frontend.sh
./scripts/dev_start.sh
```

Then open your browser to the Vite URL (shown by the frontend logs or usually http://localhost:5173). To stop both services:

```zsh
./scripts/stop_dev.sh
```

## Docker Compose (dev)

You can run both services in containers with Docker Compose. This is useful if you don't want to manage local Python/node installs.

From the repository root:

```bash
# build and start backend+frontend
docker compose up --build

# run in background (detached)
docker compose up -d --build

# stop
docker compose down
```

Notes:
- Backend will be available at `http://localhost:8000` and frontend at `http://localhost:5173`.
- Compose mounts the local source into containers to provide hot-reload during development.
- If you prefer static production builds for the frontend, replace the frontend service with a static build + nginx to serve `dist/`.

## Production build & deploy (one-liner)

I added a production-ready compose file and a Makefile to build the frontend statically and serve it via nginx. This is useful to validate the deployable artifact locally.

Quick production run (from repo root):

```bash
# copy .env (if you need OpenAI key) and build/start
cp .env.example .env
make prod

# open http://localhost (frontend) and API at http://localhost:8000
```

To stop the production compose:

```bash
make prod-down
```

To build images without starting containers:

```bash
make build-backend
make build-frontend
```

## Deploy to Google Cloud Run (GitHub Actions)

This repository includes a workflow that automatically deploys the built images to Google Cloud Run after the images are built and pushed to GitHub Container Registry.

What to configure in your GitHub repository (Settings → Secrets):

- `GCP_SA_KEY` — JSON service account key with the following roles: `roles/run.admin`, `roles/iam.serviceAccountUser`, and `roles/storage.admin` (or equivalent permissions). Store the entire JSON key as this secret.
- `GCP_PROJECT` — your Google Cloud project id.
- `GCP_REGION` — desired Cloud Run region (e.g. `us-central1`).
- Optional: `CLOUDRUN_BACKEND_SERVICE` — Cloud Run service name for the backend (default `ai-social-backend`).
- Optional: `CLOUDRUN_FRONTEND_SERVICE` — Cloud Run service name for the frontend (default `ai-social-frontend`).

Quick steps to create a service account and key (gcloud):

```bash
# create service account
gcloud iam service-accounts create github-actions-deployer --display-name="GH Actions Deployer"

# grant roles
gcloud projects add-iam-policy-binding $GCP_PROJECT \
	--member="serviceAccount:github-actions-deployer@${GCP_PROJECT}.iam.gserviceaccount.com" \
	--role="roles/run.admin"
gcloud projects add-iam-policy-binding $GCP_PROJECT \
	--member="serviceAccount:github-actions-deployer@${GCP_PROJECT}.iam.gserviceaccount.com" \
	--role="roles/iam.serviceAccountUser"

# create and download key (do this once and copy JSON into GitHub secret GCP_SA_KEY)
gcloud iam service-accounts keys create key.json \
	--iam-account=github-actions-deployer@${GCP_PROJECT}.iam.gserviceaccount.com
```

After setting those secrets, the `deploy-cloudrun.yml` workflow will run automatically after the build-and-push workflow completes and will deploy both backend and frontend images to Cloud Run.

## Canary deployments (Cloud Run)

I added a manual GitHub Action `Cloud Run Canary Deploy` that allows you to perform a controlled canary rollout for either the backend or frontend service.

How it works:
- The action deploys a new revision with `--no-traffic`.
- It updates traffic to route 10% to the new revision.
- The action waits 60s and performs a health check against `/api/health`.
- If the health check succeeds, it shifts 100% traffic to the new revision. If it fails, it leaves traffic at 10% and the run fails.

How to run manually:

1. In GitHub Actions, select the `Cloud Run Canary Deploy` workflow and click `Run workflow`.
2. Choose `service` = `backend` or `frontend`, and optionally set `image_tag` (defaults to `latest`).

Requirements:
- The same GCP secrets described earlier (`GCP_SA_KEY`, `GCP_PROJECT`, `GCP_REGION`).

Repository settings required for notifications:
- Ensure Issues are enabled for this repository (the canary workflow creates a GitHub Issue when an automatic rollback occurs).

Options you can set when running the workflow manually:
- `wait_seconds` — seconds to wait between rollout steps (default 30).
- `retries` — number of health check attempts per rollout step (default 3).

Automatic rollback behaviour
- The canary workflow now performs a multi-step rollout (10% → 30% → 60% → 100%). After each step it waits `wait_seconds` and calls `/api/health` up to `retries` times.
- If a health check fails at any step, the workflow automatically rolls back traffic to the previous active revision (if one existed) and the action fails so you can investigate.




## OpenAI adapter (optional — high-quality images)

To enable the OpenAI image adapter (fast, high-quality image generation) do the following:

1. Set your OpenAI API key in the environment. Create a `.env` file in the repo root with:

```env
OPENAI_API_KEY=sk-...your key...
```

2. Install backend dependencies (this installs the `openai` package):

```zsh
./scripts/setup_backend.sh
```

3. Restart the backend (if running via `./scripts/run_backend.sh` or `dev_start.sh`). The adapter registers automatically when `OPENAI_API_KEY` is present.

4. In the frontend UI select the model named `openai-image` and generate images. The backend will forward prompt to OpenAI Images API and return PNG/GIF bytes.

Notes & cost:
- Each generated image via OpenAI will incur cost on your OpenAI account. Generating multiple frames for GIFs multiplies cost.
- If you want to disable the adapter, unset `OPENAI_API_KEY` and restart the backend.

Docker Compose note

If you run with Docker Compose, the `docker-compose.yml` is configured to read `.env` from the repository root. Copy `.env.example` to `.env` and fill your key before running:

```bash
cp .env.example .env
# edit .env to add your key
docker compose up --build
```

Remember: never commit `.env` to source control. Use `.env.example` to share the variable names only.



Logs are written to `./logs/backend.log` and `./logs/frontend.log` when using `dev_start.sh`.

If you'd rather run everything in two terminals, run `./scripts/run_backend.sh` in one terminal and `./scripts/run_frontend.sh` in the other.

## API endpoints
- GET `/api/health` — health check
- GET `/api/models` — list available adapters/models
- POST `/api/generate/image` — JSON: {prompt, model, width?, height?} returns {mime, data} where data is base64 image data
- POST `/api/generate/video` — JSON: {prompt, model, frames?, width?, height?} returns {mime, data} (GIF in prototype)

## How to add a real model adapter
1. Implement `ModelAdapter` interface in `backend/app/generator.py`.
2. Add adapter to `ADAPTER_REGISTRY` with a unique name.
3. For heavy-generation, use background workers (Celery, RQ) and return job ids from the API.

## Next steps / Production considerations
- Add authentication, user accounts, media storage (S3), CDN.
- Use real LLMs / vision models: OpenAI, Anthropic, Hugging Face transformers, diffusers, or local model servers.
- Add rate-limiting, moderation (safety filters), and content policy.

## Creating a GitHub Release (packaged code)

I've added a GitHub Actions workflow that creates a Release and attaches two artifacts:

- `frontend-dist.tar.gz` — a tarball of the built `frontend/dist` files
- `backend-src.tar.gz` — a tarball of the backend source

How to create a release:

1. Create and push a tag from your local machine (example `v1.0.0`):

```bash
chmod +x scripts/release.sh
./scripts/release.sh v1.0.0
```

2. The `release` workflow will run on that tag, build the frontend, package artifacts and create the GitHub Release automatically.

Or you can run the `Release` workflow manually from the Actions UI and supply the `tag` input.

The Release artifacts are useful for zip downloads or archive distribution; Docker images are published separately to GitHub Container Registry by the build workflow.


Happy hacking — replace the mock adapters with your preferred models and GPU hosts.
