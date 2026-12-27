"""python -m asc -- portable CLI entry for Atomistic Structure Construction."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "app"
if str(APP) not in sys.path:
    sys.path.insert(0, str(APP))

from cli import main

if __name__ == "__main__":
    raise SystemExit(main())
