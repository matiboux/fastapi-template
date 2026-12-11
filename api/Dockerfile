#syntax=docker/dockerfile:1

# This Dockerfile uses the service folder as context.


# --
# Global build arguments

ARG DOCKER_HUB_MIRROR='docker.io'
ARG GHCR_MIRROR='ghcr.io'
ARG UID=1001


# --
# Upstream images

# (see uv releases: https://github.com/astral-sh/uv/releases)

FROM ${DOCKER_HUB_MIRROR}/alpine:3.24 AS alpine_upstream
FROM ${GHCR_MIRROR}/astral-sh/uv:0.13 AS python_uv_upstream
FROM ${DOCKER_HUB_MIRROR}/python:3.12-slim AS python_upstream


# --
# Alpine base stage

FROM alpine_upstream AS alpine_base

# Set app directory
WORKDIR /app


# --
# Python base stage

FROM python_upstream AS python_base

# Set app directory
WORKDIR /app
ENV PYTHONPATH=/app

# Set home directory for cache
ENV HOME=/tmp

# Set venv configuration
ENV UV_PROJECT_ENVIRONMENT=/app/.venv
ENV VIRTUAL_ENV="$UV_PROJECT_ENVIRONMENT"
ENV PATH="$VIRTUAL_ENV/bin:$PATH"


# --
# Python build base stage

FROM python_base AS python_build_base

# Install uv (package manager)
COPY --from=python_uv_upstream --link --chmod=755 /uv /uvx /usr/local/bin/

# Install build dependencies
# (hadolint: Ignore non-pinned apt package version)
# hadolint ignore=DL3008
RUN --mount=type=cache,sharing=locked,id=apt-cache,target=/var/cache/apt \
	--mount=type=cache,sharing=locked,id=apt-lib,target=/var/lib/apt \
	apt-get update && \
	apt-get install -y --no-install-recommends build-essential


# --
# Deps base stage

FROM python_build_base AS deps_base

# Copy build configuration
COPY --link ./pyproject.toml ./uv.lock ./


# --
# Deps dev stage

FROM deps_base AS deps_dev

# Install dev Python dependencies
# (hadolint: Ignore pip cache usage, because cache is stored in a mount point)
# hadolint ignore=DL3042
RUN --mount=type=cache,id=uv,target=/tmp/uv-cache \
	export UV_CACHE_DIR=/tmp/uv-cache && \
	export UV_LINK_MODE=copy && \
	uv sync --frozen


# --
# Deps prod stage

FROM deps_base AS deps_prod

# Precompile bytecode to speed up imports on container start
ENV UV_COMPILE_BYTECODE=1

# Install prod Python dependencies
# (hadolint: Ignore pip cache usage, because cache is stored in a mount point)
# hadolint ignore=DL3042
RUN --mount=type=cache,id=uv,target=/tmp/uv-cache \
	export UV_CACHE_DIR=/tmp/uv-cache && \
	export UV_LINK_MODE=copy && \
	uv sync --frozen --no-dev


# --
# Deps lint stage

FROM deps_base AS deps_lint

# Install lint Python dependencies
# (hadolint: Ignore pip cache usage, because cache is stored in a mount point)
# hadolint ignore=DL3042
RUN --mount=type=cache,id=uv,target=/tmp/uv-cache \
	export UV_CACHE_DIR=/tmp/uv-cache && \
	export UV_LINK_MODE=copy && \
	uv sync --frozen --only-group lint


# --
# Deps test stage

FROM deps_dev AS deps_test

# Install test Python dependencies
# (hadolint: Ignore pip cache usage, because cache is stored in a mount point)
# hadolint ignore=DL3042
RUN --mount=type=cache,id=uv,target=/tmp/uv-cache \
	export UV_CACHE_DIR=/tmp/uv-cache && \
	export UV_LINK_MODE=copy && \
	uv sync --frozen --group test


# --
# Deps test-watch stage

FROM deps_dev AS deps_test_watch

# Install test-watch Python dependencies
# (hadolint: Ignore pip cache usage, because cache is stored in a mount point)
# hadolint ignore=DL3042
RUN --mount=type=cache,id=uv,target=/tmp/uv-cache \
	export UV_CACHE_DIR=/tmp/uv-cache && \
	export UV_LINK_MODE=copy && \
	uv sync --frozen --group test --group test-watch


# --
# CLI base stage

FROM python_build_base AS app_cli_base

# Create command aliases (pip)
COPY --link --chmod=755 ./docker/pip-cli-alias.sh /usr/local/bin/aliases/pip
ENV PATH="/usr/local/bin/aliases:$PATH"


# --
# CLI image

FROM app_cli_base AS app_cli

# Build arguments
ARG UID

# Set uv configuration
ENV UV_LINK_MODE=copy

# Install sudo
# (hadolint: Ignore non-pinned apt package version)
# hadolint ignore=DL3008
RUN --mount=type=cache,sharing=locked,id=apt-cache,target=/var/cache/apt \
	--mount=type=cache,sharing=locked,id=apt-lib,target=/var/lib/apt \
	apt-get update && \
	apt-get install -y --no-install-recommends sudo && \
	echo '%sudo ALL=(ALL) NOPASSWD:ALL' >> /etc/sudoers

# Create user 'user' in group 'root' & 'sudo'
# (hadolint: Ignore unchecked pipe failures)
# hadolint ignore=DL4006
RUN USERNAME="$(getent passwd "${UID}" 2>/dev/null | cut -d: -f1 || true)"; \
	if [ -z "${USERNAME}" ]; then \
		useradd -lm -u "${UID}" -U -G 0,sudo user; \
	else \
		usermod -a -G 0,sudo "${USERNAME}"; \
	fi

# Run as created non-root user
USER ${UID}

# Mount source code
VOLUME /app

# Run CLI command
COPY --link --chmod=755 ./docker/cli-entrypoint.sh /usr/local/bin/app-cli-entrypoint
ENTRYPOINT [ "app-cli-entrypoint" ]
CMD []


# --
# Source dev stage

FROM alpine_base AS source_dev

# Copy source code
COPY --link . .


# --
# Source prod stage

FROM source_dev AS source_prod

# Remove unnecessary source code for prod
RUN rm -rf \
	./tests


# --
# Lint image

FROM python_base AS app_lint

# Build arguments
ARG UID

# Copy lint virtual environment
COPY --from=deps_lint --link --chmod=755 /app/.venv /app/.venv

# Copy source code
RUN chown "${UID}:0" .
COPY --from=source_dev --link --chown="${UID}:0" /app .

# Run as non-root user
USER ${UID}:0

COPY --link --chmod=755 ./docker/lint-command.sh /usr/local/bin/app-lint-command
CMD [ "app-lint-command" ]


# --
# Python jq base stage

FROM python_base AS python_jq_base

# Install jq (used to read the Pytest coverage report)
# (hadolint: Ignore non-pinned apt package version)
# hadolint ignore=DL3008
RUN --mount=type=cache,sharing=locked,id=apt-cache,target=/var/cache/apt \
	--mount=type=cache,sharing=locked,id=apt-lib,target=/var/lib/apt \
	apt-get update && \
	apt-get install -y --no-install-recommends jq


# --
# Test base stage

FROM python_jq_base AS app_test_base

# Build arguments
ARG UID

# Copy test virtual environment
COPY --from=deps_test --link --chmod=755 /app/.venv /app/.venv

# Copy source code
RUN chown "${UID}:0" .
COPY --from=source_dev --link --chown="${UID}:0" /app .


# --
# Test image

FROM app_test_base AS app_test

# Build arguments
ARG UID

# Run as non-root user
USER ${UID}:0

COPY --link --chmod=755 ./docker/test-command.sh /usr/local/bin/app-test-command
CMD [ "app-test-command" ]


# --
# Test watch image

FROM app_test_base AS app_test_watch

# Build arguments
ARG UID

# Copy test-watch virtual environment
COPY --from=deps_test_watch --link --chmod=755 /app/.venv /app/.venv

# Create user 'user' in group 'root'
# (hadolint: Ignore unchecked pipe failures)
# hadolint ignore=DL4006
RUN USERNAME="$(getent passwd "${UID}" 2>/dev/null | cut -d: -f1 || true)"; \
	if [ -z "${USERNAME}" ]; then \
		useradd -lm -u "${UID}" -U -G 0 user; \
	else \
		usermod -a -G 0 "${USERNAME}"; \
	fi

# Run as created non-root user
USER ${UID}

COPY --link --chmod=755 ./docker/test-watch-command.sh /usr/local/bin/app-test-watch-command
CMD [ "app-test-watch-command" ]


# --
# Dev image

FROM python_base AS app_dev

# Build arguments
ARG UID

# Copy dev virtual environment
COPY --from=deps_dev --link --chmod=755 /app/.venv /app/.venv

# Copy source code
COPY --from=source_dev --link --chown="${UID}:0" /app .

# Set environment variables
ENV PYTHONUNBUFFERED=1

# Run as non-root user
USER ${UID}:0

# Set exposed port
ARG PORT=8000
ENV PORT=${PORT}
EXPOSE ${PORT}

CMD [ "sh", "-c", "uvicorn app:app --reload --host 0.0.0.0 --port ${PORT}" ]


# --
# Prod image

FROM python_base AS app_prod

# Build arguments
ARG UID

# Copy virtual environment
COPY --from=deps_prod --link --chmod=755 /app/.venv /app/.venv

# Copy source code
COPY --from=source_prod --link --chown="${UID}:0" /app .

# Set environment variables
ENV PYTHONUNBUFFERED=1

# Run as non-root user
USER ${UID}:0

# Set exposed port
ARG PORT=8000
ENV PORT=${PORT}
EXPOSE ${PORT}

CMD [ "sh", "-c", "gunicorn --bind \"0.0.0.0:${PORT}\" -k uvicorn.workers.UvicornWorker --workers ${GUNICORN_WORKERS:-1} --timeout ${GUNICORN_TIMEOUT:-300} app:app" ]
