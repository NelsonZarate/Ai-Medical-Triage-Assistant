.PHONY: \
	setup dev venv install clean reset env check-uv \
	up down restart logs build shell \
	current migrate migrations \
	test test-local test-docker \
	lint lint-fix format ci

# =========================
# Variáveis
# =========================

VENV := .venv
PYTHON := $(VENV)/bin/python

# =========================
# Setup
# =========================

check-uv:
	@command -v uv >/dev/null 2>&1 || { \
		echo "❌ 'uv' não encontrado."; \
		echo "👉 Instala em: https://github.com/astral-sh/uv"; \
		exit 1; \
	}

venv:
	@if [ ! -d "$(VENV)" ]; then \
		echo "🚀 Criando ambiente virtual..."; \
		uv venv $(VENV); \
	else \
		echo "ℹ️  Ambiente virtual já existe"; \
	fi

env:
	@if [ ! -f .env ]; then \
		cp .env.example .env; \
		echo "✅ .env criado"; \
	else \
		echo "ℹ️  .env já existe"; \
	fi

install:
	@echo "📦 Instalando dependências..."
	@uv sync

setup: check-uv venv env install 
	@echo "✅ Projeto configurado"

dev: up logs


all: setup up wait-db migrations
	@echo ""
	@echo "🎉 Projeto pronto!"
	@echo "👉 API: http://localhost:8000"
	@echo "👉 Frontend: http://localhost:3000"

# =========================
# Docker
# =========================

up:
	@echo "🐳 Subindo containers..."
	@docker compose up --build -d api frontend database adminer

down:
	@echo "🛑 Parando containers..."
	@docker compose down -v --remove-orphans

restart: down up

build:
	@echo "🏗️  Building containers..."
	@docker compose build api frontend database adminer

logs:
	@docker compose logs -f api

shell:
	@docker compose exec api bash

# =========================
# Database / Alembic
# =========================

current:
	@docker compose exec api \
		uv run alembic -c backend/alembic.ini current

migrate:
	@docker compose exec api \
		uv run alembic -c backend/alembic.ini revision --autogenerate -m "$(m)"

migrations:
	@docker compose exec api \
		uv run alembic -c backend/alembic.ini upgrade head

wait-db:
	@echo "⏳ Esperando database ficar pronta..."
	@until docker compose exec database pg_isready -U postgres > /dev/null 2>&1; do \
		sleep 2; \
	done
	@echo "✅ Database pronta"

# =========================
# Testes
# =========================

test: test-docker

test-local:
	@echo "🧪 Running local tests..."
	@uv run pytest

test-docker:
	@echo "🧪 Running docker tests..."
	@docker compose exec api uv run pytest

# =========================
# Lint / Format
# =========================

lint:
	@echo "🔍 Running lint..."
	@uv run ruff check .

lint-fix:
	@echo "🛠️  Fixing lint issues..."
	@uv run ruff check . --fix

format:
	@echo "🎨 Formatting code..."
	@uv run ruff format .

# =========================
# CrewAI
# =========================

crewai:
	@docker compose exec api \
		uv run backend/src/app/agents/crew.py run

# =========================
# Cleanup
# =========================

clean:
	@echo "🧹 Limpando cache..."
	@find . -type d -name "__pycache__" -exec rm -rf {} +
	@find . -type f -name "*.pyc" -delete
	@echo "✨ Limpeza concluída"

reset: down clean
	@echo "♻️  Projeto resetado"

# =========================
# CI
# =========================

ci: check-uv install lint test-local
	@echo "✅ CI concluído"