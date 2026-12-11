# API

FastAPI service.

## Project structure

```
.
├── app.py                # FastAPI app, lifespan hook & router registration
├── routes/               # API routers (/ index page, /health)
├── src/
│   ├── config.py         # Reads env vars, provides defaults
│   └── logging_utils.py  # JSON logging & per-request trace id middleware
├── tests/
└── docker/               # Entrypoints for the CLI, lint & test images
```

## Configuration

Settings are read from environment variables (see [src/config.py](src/config.py)):

| Variable                           | Default   | Description                              |
|------------------------------------|-----------|------------------------------------------|
| `HOST`                             | `0.0.0.0` | Bind address (when running `python app.py`) |
| `PORT`                             | `8000`    | Bind port                                |
| `APP_ENV`                          | `prod`    | Deployment environment                   |
| `LOG_LEVEL`                        | `INFO`    | Log level                                |
| `GUNICORN_WORKERS` / `GUNICORN_TIMEOUT` | `1` / `300` | Gunicorn settings (production image) |

To add a setting, define it in `src/config.py` and forward it in the `api-environment` block of [docker-compose.yml](docker-compose.yml).

## Development

From this directory, with [uv](https://docs.astral.sh/uv/):

```sh
uv sync
uv run uvicorn app:app --reload
uv run pytest
uv run ruff check .
uv run ruff format --check .
uv run ty check
```

Or with Docker, from the repository root (see the root [README](../README.md)).
