#!/bin/sh
set -eu
ROOT=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
if ! command -v python3 >/dev/null 2>&1; then
  echo 'Python 3.11+ is required for offline backup.' >&2
  exit 1
fi
export PYTHONUTF8=1
exec python3 "$ROOT/tools/project_backup.py" "$@"
