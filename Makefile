# Card Rewards Platform: developer commands. Run `make` to list them.
SHELL := /bin/bash
.SHELLFLAGS := -eu -o pipefail -c
.DEFAULT_GOAL := help

# Load .env if present, so make uses the same settings as Compose.
ifneq (,$(wildcard .env))
include .env
export
endif

S3_ENDPOINT := http://localhost:$(SEAWEEDFS_S3_PORT)
AWS := AWS_ACCESS_KEY_ID=$(S3_ACCESS_KEY) AWS_SECRET_ACCESS_KEY=$(S3_SECRET_KEY) \
	AWS_DEFAULT_REGION=us-east-1 \
	AWS_REQUEST_CHECKSUM_CALCULATION=when_required \
	AWS_RESPONSE_CHECKSUM_VALIDATION=when_required \
	uvx --from awscli aws --endpoint-url $(S3_ENDPOINT)

.PHONY: help check up down ps logs psql smoke smoke-pg smoke-s3 clean migrate migrate-info seed-reference test format seed generate

help: ## Show this help
	@grep -hE '^[a-zA-Z0-9_-]+:.*## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*## "}; {printf "  %-14s %s\n", $$1, $$2}'

check: ## Check that Docker is running and .env exists
	@docker info > /dev/null 2>&1 || { echo "Docker engine not reachable: start Docker Desktop."; exit 1; }
	@test -f .env || { echo ".env missing: run 'cp .env.example .env' and set the secrets."; exit 1; }

up: check ## Start base services and wait until they are healthy
	docker compose up -d --wait --wait-timeout 120
	@docker compose ps

down: ## Stop services (data is kept)
	docker compose down

ps: ## Show service status
	docker compose ps

logs: ## Follow logs, e.g. make logs s=postgres
	docker compose logs -f $(s)

psql: ## Open a psql shell in the source database
	docker compose exec postgres psql -U $(POSTGRES_USER) -d $(POSTGRES_DB)

smoke: smoke-pg smoke-s3 ## Run all smoke tests

smoke-pg: ## Postgres answers and logical replication is on
	@docker compose exec -T postgres psql -U $(POSTGRES_USER) -d $(POSTGRES_DB) -tAc "show wal_level" | grep -qx logical
	@echo "postgres: OK (wal_level=logical)"

smoke-s3: ## S3: create bucket, write, read back, delete
	@$(AWS) s3 rb s3://crp-smoke --force > /dev/null 2>&1 || true
	@echo "hello from crp" > /tmp/crp-smoke.txt
	@$(AWS) s3 mb s3://crp-smoke > /dev/null
	@$(AWS) s3 cp /tmp/crp-smoke.txt s3://crp-smoke/smoke.txt > /dev/null
	@$(AWS) s3 cp s3://crp-smoke/smoke.txt - | grep -qx "hello from crp"
	@$(AWS) s3 rb s3://crp-smoke --force > /dev/null
	@echo "s3: OK (bucket create, write, read, delete)"

clean: ## Stop services AND delete all local data (asks first)
	@read -p "Delete all local data volumes? [y/N] " ans && [ "$$ans" = y ]
	docker compose down -v

migrate: check ## Apply pending database migrations
	docker compose run --rm flyway migrate

migrate-info: check ## Show which migrations are applied
	docker compose run --rm flyway info

seed-reference: check ## Load reference data (safe to rerun)
	docker compose exec -T postgres psql -v ON_ERROR_STOP=1 --single-transaction \
		-U $(POSTGRES_USER) -d $(POSTGRES_DB) -f - < db/seed/reference_data.sql

test: ## RUn Python tests
	uv run pytest -q

format: ## Format and check Python code
	uv run ruff check --fix src tests
	uv run ruff format src tests

seed: seed-reference ## Load all master data (safe to rerun)
	uv run python -m crp.seed

generate: ## Write a day of purchases, e.g. make generate date=2026-12-01
	uv run python -m crp.generate --date $(date) $(if $(count),--count $(count))

