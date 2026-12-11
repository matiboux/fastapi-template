DOCKER_COMPOSE ?= docker compose

.PHONY: help install update format lint lint-docker test-unit audit secrets ci

help:
	@printf '%s\n' \
		'install     Install dependencies' \
		'update      Update dependencies' \
		'format      Format source code with Ruff' \
		'lint        Lint source code (Ruff, ty)' \
		'lint-docker Lint Dockerfiles' \
		'test-unit   Run unit tests' \
		'audit       Audit Python dependencies' \
		'secrets     Scan git history for secrets' \
		'ci          Run lint, tests, audit, and secrets scan'

install:
	@cd api && uv sync --frozen

update:
	@cd api && uv lock --upgrade && uv sync

format:
	@cd api && uv run ruff format .

lint:
	@docker compose -f docker-compose.lint.yml run --rm --build api

lint-docker:
	@sh scripts/check_docker_lint.sh

test-unit:
	@docker compose -f docker-compose.test-unit.yml run --rm --build api

audit:
	@sh scripts/check_python_audit.sh

secrets:
	@sh scripts/check_secrets_scan.sh

ci: lint lint-docker test-unit audit secrets
