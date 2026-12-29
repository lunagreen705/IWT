#!/bin/sh
set -eu
root=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
if ! command -v python3 >/dev/null 2>&1 || ! python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3,11) else 1)'; then
  printf '%s\n' 'Python 3.11+ is required. No installation or download was performed.' >&2
  exit 1
fi
exec python3 "$root/tools/part1_quality.py" --run --open
