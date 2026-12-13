#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
if [ ! -x .venv/bin/python ]; then
  echo 'Run bash Install-macOS.command first.'
  exit 1
fi
export PYTHONUTF8=1 PYTHONNOUSERSITE=1
export ATOMSK_RENDERER="${ATOMSK_RENDERER:-cpu}"
exec .venv/bin/python launch.py "$@"
