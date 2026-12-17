import json
import os
from pathlib import Path
import runpy
import sys
import tempfile
import unittest
from unittest.mock import patch

import project_lifecycle


class AscProfileTests(unittest.TestCase):
    def test_new_and_existing_profiles(self):
        script = Path(__file__).resolve().parents[1] / 'app' / 'paths.py'
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            base = root / 'Library' / 'Application Support' if sys.platform == 'darwin' else root
            with patch.dict(os.environ, {'LOCALAPPDATA': tmp, 'ASC_DATA': '',
                                         'ATOMSK_STUDIO_DATA': ''}), patch.object(Path, 'home', return_value=root):
                legacy = base / 'AtomskStudioPreview'
                legacy.mkdir(parents=True)
                self.assertEqual(runpy.run_path(str(script))['DATA'], legacy)
                os.environ['ATOMSK_STUDIO_DATA'] = str(root / 'custom')
                self.assertEqual(runpy.run_path(str(script))['DATA'], root / 'custom')
                os.environ['ASC_DATA'] = str(root / 'override')
                self.assertEqual(runpy.run_path(str(script))['DATA'], root / 'override')
                os.environ['ASC_DATA'] = os.environ['ATOMSK_STUDIO_DATA'] = ''
                legacy.rename(base / 'backup')
                self.assertEqual(runpy.run_path(str(script))['DATA'], base / 'ASC')

    def test_project_ownership(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            with patch.object(project_lifecycle, 'PROJECTS', root):
                project = project_lifecycle.mark(root / 'example')
                marker = project / project_lifecycle.MARKER
                self.assertEqual(json.loads(marker.read_text())['application'], 'ASC')
                self.assertEqual(project_lifecycle.validate(project), project)
                marker.write_text(json.dumps({'application': 'AtomskStudio'}))
                self.assertEqual(project_lifecycle.validate(project), project)
                marker.write_text(json.dumps({'application': 'unrelated'}))
                with self.assertRaises(ValueError):
                    project_lifecycle.validate(project)
