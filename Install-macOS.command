#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
PYTHON="${PYTHON:-python3.11}"
"$PYTHON" -c 'import sys; assert sys.version_info[:2] == (3, 11), "Python 3.11 is required"'
"$PYTHON" -m venv .venv
.venv/bin/python -m pip --isolated install --only-binary=:all: -r requirements-macos.txt
.venv/bin/python -m pip check
echo 'Installation complete. Run bash Start-macOS.command'
