#!/bin/sh
set -e

PYTEST_DIR="$HOME/pytest"
PYTEST_CACHE="$PYTEST_DIR/.cache"
COVERAGE_FILE="$PYTEST_DIR/.coverage"

mkdir -p "$PYTEST_DIR"

# Coverage threshold: defaults to `fail_under` from pyproject.toml, override with COVERAGE_THRESHOLD
THRESHOLD_ARGS=""
if [ -n "$COVERAGE_THRESHOLD" ]; then
	THRESHOLD_ARGS="--cov-fail-under=$COVERAGE_THRESHOLD"
fi

# Run Pytest with coverage (fails if coverage is below the threshold)
# shellcheck disable=SC2086
COVERAGE_FILE="$COVERAGE_FILE" \
pytest \
	-vv \
	-o cache_dir="$PYTEST_CACHE" \
	--asyncio-mode auto \
	--cov \
	--cov-report term-missing:skip-covered \
	$THRESHOLD_ARGS
