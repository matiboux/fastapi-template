#!/bin/sh
# Audit known vulnerabilities in the Python dependencies of the API, using
# pip-audit (https://github.com/pypa/pip-audit) on the locked dependencies.
#
# Usage: check_python_audit.sh [dir]        (from the repo root)
#
# The project directory ('api' by default) must contain a pyproject.toml and a
# uv.lock. Requires `uv` in PATH. Fails with exit code 1 if vulnerabilities are
# found.
set -eu

dir="${1:-${PYTHON_AUDIT_DIR:-api}}"

if [ ! -f "${dir}/uv.lock" ]; then
	echo "No uv.lock found in '${dir}'" >&2
	exit 0
fi

if ! command -v uv >/dev/null 2>&1; then
	echo "⚠️  uv not found on PATH" >&2
	exit 2
fi

requirements="$(mktemp)"
trap 'rm -f "${requirements}"' EXIT

# Export locked prod dependencies (with hashes), then audit them without
# resolving anything again.
(cd "${dir}" && uv export --frozen --no-dev --no-emit-project --format requirements-txt) > "${requirements}"
uvx pip-audit --requirement "${requirements}" --no-deps --disable-pip
