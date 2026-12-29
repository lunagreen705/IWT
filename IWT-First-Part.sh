#!/bin/sh
set -eu
export PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1
if ! command -v python3 >/dev/null || ! python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3,11) else 1)'; then
    echo 'IWT First Part requires Python 3.11 or newer.' >&2
    exit 1
fi
here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
exec python3 "$here/tools/part1_offline.py" "$@"
