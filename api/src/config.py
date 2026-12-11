"""Application configuration, read from environment variables."""

import os

# == ENVIRONMENT CONFIGURATION

# -- Server
# Bind all interfaces by default: the app runs in a container.
HOST = os.environ.get("HOST") or "0.0.0.0"  # noqa: S104
PORT = int(os.environ.get("PORT") or "8000")

# -- Application
APP_ENV = os.environ.get("APP_ENV") or "prod"
LOG_LEVEL = os.environ.get("LOG_LEVEL") or "INFO"
