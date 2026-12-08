#!/usr/bin/env sh
set -eu
if [ "$#" -ne 1 ]; then
  echo "Usage: ./run.sh path-to-config.cfg" >&2
  exit 2
fi
project_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
if [ ! -x "$project_dir/.venv/bin/python" ]; then
  echo "Python environment not found. Run the setup commands from README.md." >&2
  exit 2
fi
"$project_dir/.venv/bin/python" "$project_dir/src/main.py" --input "$1"
