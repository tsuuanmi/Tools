#!/bin/sh
set -eu

project_dir=$(CDPATH= cd -P -- "$(dirname -- "$0")/.." && pwd)
exec "${PYTHON:-python3}" "$project_dir/src/tools_cli.py" "$@"
