"""Application configuration, read from environment variables."""

import os


def _bool(val: str) -> bool:
    return val.strip().lower() in ("true", "1", "yes")


# == ENVIRONMENT CONFIGURATION

# -- Server
HOST = os.environ.get("HOST") or "0.0.0.0"
PORT = int(os.environ.get("PORT") or "8000")

# -- Application
APP_ENV = os.environ.get("APP_ENV") or "prod"
LOG_LEVEL = os.environ.get("LOG_LEVEL") or "INFO"
