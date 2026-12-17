from pathlib import Path
import os, shutil, json, sys
BASE = Path(__file__).resolve().parent
ROOT = BASE.parent
DATA_ROOT = (Path.home()/'Library'/'Application Support' if sys.platform == 'darwin' else Path(os.environ.get('LOCALAPPDATA', Path.home()/'.local/share')))
# Continue using an existing profile without copying or moving user data.
LEGACY_DATA = DATA_ROOT/'AtomskStudioPreview'
DEFAULT_DATA = DATA_ROOT/'ASC'
if not DEFAULT_DATA.exists() and LEGACY_DATA.is_dir():
    DEFAULT_DATA = LEGACY_DATA
DATA = Path(os.environ.get('ASC_DATA') or os.environ.get('ATOMSK_STUDIO_DATA') or DEFAULT_DATA).expanduser().resolve()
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
