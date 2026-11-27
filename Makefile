# RPH AI Media Factory - Makefile (P1)
# Jalankan dari WSL2 (Ubuntu) atau Git Bash. Butuh: make, docker compose v2, python3.
SHELL   := /bin/sh
COMPOSE ?= docker compose
PY      ?= python3

.DEFAULT_GOAL := help
.PHONY: help init config build up down restart ps logs health verify test test-local lint clean

help: ## Tampilkan daftar perintah
	@grep -E '^[a-zA-Z_-]+:.*## ' $(MAKEFILE_LIST) | awk 'BEGIN{FS=":.*## "}{printf "  %-12s %s\n", $$1, $$2}'

init: ## Buat .env (password DB acak) dan folder storage/ lokal
	@if [ ! -f .env ]; then \
	  cp .env.example .env; \
	  $(PY) -c "import secrets,pathlib; p=pathlib.Path('.env'); t=p.read_text(); p.write_text(t.replace('POSTGRES_PASSWORD=\n','POSTGRES_PASSWORD='+secrets.token_urlsafe(24)+'\n',1))"; \
	  echo ".env dibuat dengan password PostgreSQL acak. Jangan di-commit."; \
	else echo ".env sudah ada - tidak diubah."; fi
	@mkdir -p storage/projects storage/cache storage/library

.env:
	@$(MAKE) --no-print-directory init

config: .env ## Validasi docker-compose.yml (tanpa menjalankan)
	$(COMPOSE) config --quiet && echo "docker-compose.yml valid"

build: .env ## Build image api dan worker
	$(COMPOSE) build

up: .env ## Build + nyalakan semua service, tunggu sampai healthy
	$(COMPOSE) up -d --build --wait --wait-timeout 180
	@$(COMPOSE) ps

down: ## Matikan service (data volume tetap ada)
	$(COMPOSE) down

restart: ## Restart semua service
	$(COMPOSE) restart

ps: ## Status dan health service
	$(COMPOSE) ps

logs: ## Ikuti log semua service
	$(COMPOSE) logs -f --tail=100

health: ## Cek health tiap container + endpoint /healthz
	@$(COMPOSE) ps --format "table {{.Service}}\t{{.Status}}"
	@$(PY) -c "import os,sys,urllib.request as u; r=u.urlopen('http://127.0.0.1:'+os.environ.get('API_PORT','8000')+'/healthz',timeout=5); print('GET /healthz ->',r.status,r.read().decode()); sys.exit(0 if r.status==200 else 1)"

verify: up health ## Gate P1: up (tunggu healthy) lalu cek health

test: ## Jalankan unit test di container python:3.12 (tanpa install lokal)
	docker run --rm -v "$(CURDIR)":/work -w /work/backend python:3.12-slim \
	  sh -c "pip install -q --no-cache-dir -r requirements-dev.txt && python -m pytest -p no:cacheprovider"

test-local: ## Unit test dengan Python lokal (butuh: pip install -r backend/requirements-dev.txt)
	cd backend && $(PY) -m pytest

lint: ## Lint dengan ruff (butuh ruff terpasang)
	ruff check --config backend/pyproject.toml backend tests

clean: ## Matikan service dan HAPUS volume data (konfirmasi manual)
	@printf "Ini menghapus data Postgres & Redis lokal. Ketik 'ya' untuk lanjut: "; read a; \
	  [ "$$a" = "ya" ] && $(COMPOSE) down -v || echo "Dibatalkan."
