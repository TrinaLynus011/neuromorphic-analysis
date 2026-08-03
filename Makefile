.PHONY: help build run stop test lint format db-migrate db-upgrade

help:
	@echo "NeuCareFlow Build and Development Automation Commands:"
	@echo "  build        - Build all backend and frontend container images"
	@echo "  run          - Launch full stack locally using Docker Compose"
	@echo "  stop         - Stop all active local containers"
	@echo "  test         - Run all backend (pytest) and frontend (jest) test targets"
	@echo "  test-e2e     - Run end-to-end frontend Playwright checks"
	@echo "  lint         - Lint codebase using Ruff (backend) and Next (frontend)"
	@echo "  format       - Run black formatter on Python sources"
	@echo "  db-migrate   - Generate new database migration version using Alembic"
	@echo "  db-upgrade   - Apply outstanding database schema updates"

build:
	docker compose build

run:
	docker compose up -d

stop:
	docker compose down

test:
	pytest backend/tests/
	cd frontend && npm run test

test-e2e:
	cd frontend && npm run test:e2e

lint:
	ruff check backend/
	cd frontend && npm run lint

format:
	black backend/

db-migrate:
	cd backend && alembic revision --autogenerate -m "auto_migration"

db-upgrade:
	cd backend && alembic upgrade head
