#!/bin/sh
set -eu
root=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
if command -v python3 >/dev/null 2>&1 && python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3,11) else 1)'; then
  exec python3 "$root/tools/production_center.py" "$@"
fi
if [ "$#" -ne 0 ]; then
  echo 'Python 3.11+ is required for desktop/CLI tools.' >&2
  exit 1
fi
if command -v xdg-open >/dev/null 2>&1; then exec xdg-open "$root/editor/production.html"; fi
if command -v open >/dev/null 2>&1; then exec open "$root/editor/production.html"; fi
printf 'Open this local page in your browser: %s\n' "$root/editor/production.html"
