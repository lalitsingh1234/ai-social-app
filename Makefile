PROJECT_NAME := ai-social

.PHONY: help setup dev dev-stop prod prod-down build-backend build-frontend test

help:
	@echo "Makefile targets:"
	@echo "  make setup        - run setup scripts for backend+frontend"
	@echo "  make dev          - start dev services (dev_start.sh)"
	@echo "  make dev-stop     - stop dev services (stop_dev.sh)"
	@echo "  make prod         - build and start production compose (docker-compose.prod.yml)"
	@echo "  make prod-down    - stop production compose"
	@echo "  make build-backend  - build backend prod image"
	@echo "  make build-frontend - build frontend prod image"
	@echo "  make test         - run pytest"

setup:
	chmod +x scripts/*.sh || true
	./scripts/setup_backend.sh
	./scripts/setup_frontend.sh

dev:
	./scripts/dev_start.sh

dev-stop:
	./scripts/stop_dev.sh

prod:
	docker compose -f docker-compose.prod.yml up --build -d

prod-down:
	docker compose -f docker-compose.prod.yml down

build-backend:
	docker build -f backend/Dockerfile.prod -t $(PROJECT_NAME)-backend:prod .

build-frontend:
	docker build -f frontend/Dockerfile.prod -t $(PROJECT_NAME)-frontend:prod .

test:
	python3 -m venv .venv-test || true
.
	. .venv-test/bin/activate && pip install -r backend/requirements.txt pytest && pytest -q
