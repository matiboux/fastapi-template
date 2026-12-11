#!/bin/sh
# Rename the template for a new project.
#
# Usage: init_template.sh <project-name> ["Project description"]   (from the repo root)
#
# Replaces the template name in the config files, then reminds you of the manual steps.
set -eu

if [ $# -lt 1 ]; then
	echo "Usage: $0 <project-name> [description]" >&2
	exit 1
fi

name="$1"
description="${2:-}"

case "${name}" in
	*[!a-z0-9-]* | '' | -*)
		echo "Project name must be lowercase letters, digits and dashes (e.g. my-api)" >&2
		exit 1
		;;
esac

old='fastapi-template'

for file in .env docker-compose.yml docker-compose.lint.yml api/pyproject.toml README.md; do
	sed -i "s/${old}/${name}/g" "${file}"
done

if [ -n "${description}" ]; then
	sed -i "s|^description = .*|description = \"${description}\"|" api/pyproject.toml
fi

# Refresh the lock file so the project name stays in sync
(cd api && uv lock)

echo "Renamed '${old}' to '${name}'."
echo "Remaining manual steps:"
echo "  - Update the copyright holder and license in LICENSE, README.md and api/pyproject.toml"
echo "  - Update the page title in api/routes/index.py"
echo "  - Remove the 'TODO' comments in api/pyproject.toml"
