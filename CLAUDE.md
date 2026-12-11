# CLAUDE.md

FastAPI template. The application lives in `api/`; the repo root holds Docker Compose files, CI, and check scripts.

## Commands

- `make install` / `make update`: install or upgrade dependencies (uv, in `api/`).
- `make format`: format with Ruff.
- `make lint`: Ruff check, Ruff format check and ty (Docker).
- `make test-unit`: unit tests with coverage (Docker).
- `make ci`: lint, Dockerfile lint, tests, dependency audit, secrets scan.
- `docker compose watch`: run the API for development.

## Conventions

- Indentation is **tabs** for Python (enforced by `ruff format`), spaces for Markdown, YAML and JSON (see `.editorconfig`).
- Settings come from environment variables in `api/src/config.py`. Forward new ones in `api/docker-compose.yml` (`api-environment`) and document them in `.env`.
- Add routes under `api/routes/`, register them in `api/app.py`, and add tests under `api/tests/` mirroring the source layout.
- Tooling config (Ruff, ty, pytest, coverage) lives in `api/pyproject.toml`.
- Dev dependency groups: `test`, `test-watch`, `lint`; `dev` includes all three.
