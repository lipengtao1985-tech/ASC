from pathlib import Path
import os, shutil, json, sys
BASE = Path(__file__).resolve().parent
ROOT = BASE.parent
DEFAULT_DATA = (Path.home()/'Library'/'Application Support'/'AtomskStudioPreview' if sys.platform == 'darwin' else Path(os.environ.get('LOCALAPPDATA', Path.home()/'.local/share'))/'AtomskStudioPreview')
DATA = Path(os.environ.get('ATOMSK_STUDIO_DATA', str(DEFAULT_DATA))).expanduser().resolve()
DATA.mkdir(parents=True, exist_ok=True)
PROJECTS = DATA/'projects'
PROJECTS.mkdir(exist_ok=True)
try:
    SETTINGS = json.loads((DATA/'settings.json').read_text(encoding='utf8'))
    if not isinstance(SETTINGS, dict): SETTINGS = {}
except (OSError, ValueError):
    SETTINGS = {}
ENGINE = Path(os.environ.get('ATOMSK_ENGINE') or SETTINGS.get('atomsk_engine') or shutil.which('atomsk') or str(ROOT/'engine'/('atomsk.exe' if os.name == 'nt' else 'atomsk')))
DOC = Path(os.environ.get('ATOMSK_DOCS', str(ROOT/'docs/en')))
