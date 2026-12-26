#!/bin/sh
# macOS and Linux. Double-click or run: ./start-filtration.sh
cd "$(dirname "$0")" || exit 1
command -v python3 >/dev/null 2>&1 || { echo "Python 3 is not installed. Get it from https://www.python.org/downloads/"; exit 1; }
exec python3 serve.py "$@"
