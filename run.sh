#!/usr/bin/env sh
set -eu
if [ "$#" -ne 1 ]; then
  echo "Usage: ./run.sh path-to-config.cfg" >&2
  exit 2
fi
python3 "$(dirname "$0")/src/main.py" --input "$1"
