.PHONY: setup venv install clean run-dev env check-uv down up it current migrate migrations test test-local test-docker lint build ci

# Variáveis
VENV = .venv
PYTHON = $(VENV)/bin/python
UV = $(shell which uv)

env:
	cp .env.example .env
	
check-uv:
	@command -v uv >/dev/null 2>&1 || { echo >&2 "Instala o 'uv' para maior rapidez: https://github.com/astral-sh/uv"; }

setup: check-uv venv env install

venv:
	@echo "🚀 Criando ambiente virtual..."
	uv venv $(VENV) --clear
# source .venv/bin/activate

install:
	@echo "📦 Instalando dependências..."
	uv sync

clean:
	rm -rf $(VENV)
	find . -type d -name "__pycache__" -exec rm -rf {} +
	@echo "✨ Limpeza concluída."


down: 
	docker compose down -v --remove-orphans
up: 
	docker compose up --build api database adminer frontend
build:
	docker compose build api database adminer

it:
	docker compose run -it api bash

current:
	docker compose exec -it api uv run alembic -c backend/alembic.ini current

migrate:
	docker compose exec -it api uv run alembic -c backend/alembic.ini revision --autogenerate -m "${m}"

migrations:
	docker compose exec -it api uv run alembic -c backend/alembic.ini upgrade head

test:
	docker compose exec -it api uv run pytest

test-local:
	uv run pytest

test-docker:
	docker compose exec -it api uv run pytest

lint:
	uv run ruff check .

crewai:
	docker compose exec -it api uv run backend/src/app/agents/crew.py run

ci: setup lint test-local build