#!/bin/sh
# Open the offline workspace by default; CLI diagnostics/build are optional.
set -eu
export PYTHONUTF8=1
ROOT=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
for PY in python3 python; do
    if command -v "$PY" >/dev/null 2>&1 && "$PY" -c 'import sys; sys.exit(0 if sys.version_info >= (3,11) else 1)' >/dev/null 2>&1; then
        exec "$PY" "$ROOT/tools/local_launcher.py" "$@"
    fi
done
if [ "$#" -ne 0 ]; then
    echo 'Python 3.11+ is required for CLI options. Open editor/workspace.html for offline editing.' >&2
    exit 1
fi
if command -v xdg-open >/dev/null 2>&1; then exec xdg-open "$ROOT/editor/workspace.html"; fi
if command -v open >/dev/null 2>&1; then exec open "$ROOT/editor/workspace.html"; fi
printf 'Open in a browser: %s\n' "$ROOT/editor/workspace.html"
