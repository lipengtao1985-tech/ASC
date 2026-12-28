import json
import subprocess
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'app'))

import lammps_molsim_examples as ms
import model_recipes
import example_frameworks
import cli


def read_lammps_data(path):
    text = Path(path).read_text(encoding='utf-8')
    lines = text.splitlines()
    count = next(int(line.split()[0]) for line in lines if line.endswith(' atoms'))
    start = next(i for i, line in enumerate(lines) if line.startswith('Atoms #'))
    molecular = 'full' in lines[start]
    atoms = []
    for line in lines[start + 2:]:
        if not line.strip():
            break
        p = line.split()
        if molecular:
            atoms.append((int(p[0]), int(p[2]), float(p[3]), *map(float, p[4:7])))
        else:
            atoms.append((int(p[0]), int(p[1]), 0.0, *map(float, p[2:5])))
    return count, atoms


class MolsimExamplesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(prefix='asc-molsim-')
        cls.root = Path(cls.tmp.name)
        cls.built = {}
        for eid in ms.CATALOG:
            cls.built[eid] = ms.build(eid, cls.root / eid, {'steps': 20})

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_catalog_and_registration(self):
        self.assertEqual(len(ms.CATALOG), 54)
        nums = sorted(item['number'] for item in ms.CATALOG.values())
        self.assertEqual(nums, list(range(1, 55)))
        for eid, item in ms.CATALOG.items():
            self.assertIn(eid, model_recipes.BY_ID)
            self.assertEqual(model_recipes.BY_ID[eid]['execution_mode'], 'molsim')
            for alias in item['aliases']:
                with self.subTest(eid=eid, alias=alias):
                    self.assertIn(eid, [e['id'] for e in ms.search(alias)])
                    hits = example_frameworks.search(alias)
                    self.assertTrue(hits)
                    self.assertEqual(hits[0]['id'], eid)

    def test_all_54_structures_and_inputs(self):
        for eid, meta in self.built.items():
            with self.subTest(eid=eid):
                proj = self.root / eid
                files = meta['files']
                for name in files.values():
                    self.assertTrue((proj / name).is_file(), name)
                count, atoms = read_lammps_data(proj / files['data'])
                self.assertEqual(count, meta['atom_count'])
                self.assertEqual(len(atoms), count)
                self.assertEqual([a[0] for a in atoms], list(range(1, count + 1)))
                pos = np.array([a[3:] for a in atoms])
                box = np.array(meta['box_A'])
                self.assertTrue(np.isfinite(pos).all())
                self.assertTrue(np.all(pos >= -1e-6))
                self.assertTrue(np.all(pos <= box + 1e-6))
                self.assertGreater(meta['minimum_distance_A'], 0.85)
                self.assertAlmostEqual(sum(a[2] for a in atoms), 0.0, places=5)
                xyz = (proj / files['xyz']).read_text(encoding='utf-8').splitlines()
                self.assertEqual(int(xyz[0]), count)
                self.assertEqual(Counter(line.split()[0] for line in xyz[2:]), Counter(meta['composition']))

    def test_parameter_validation_and_overrides(self):
        p = ms.parameters('ms_08_wbg_multi_indenter', {'material': 'SiC', 'indenter_shape': 'cube_arc', 'patterned': 'yes'})
        self.assertEqual(p['material'], 'SiC')
        self.assertEqual(p['indenter_shape'], 'cube_arc')
        with self.assertRaises(ValueError):
            ms.parameters('ms_08_wbg_multi_indenter', {'material': 'InvalidMat'})
        with self.assertRaises(ValueError):
            ms.parameters('ms_01_hex_twin_polycrystal', {'grain_size_nm': 999.0})

    def test_cli_list_plan_and_build(self):
        with tempfile.TemporaryDirectory(prefix='asc-molsim-cli-') as td:
            rc = cli.main(['--list-molsim', '超声波焊接', '--json'])
            self.assertEqual(rc, 0)
            rc2 = cli.main(['--example', 'ms_54_cu_ultrasonic_welding', '--set', 'usw_amp_A=3.0', '--plan-only'])
            self.assertEqual(rc2, 0)
            rc3 = cli.main(['--example', 'ms_52_dual_cylinder_hot_press_weld', '--example-params', '{"steps": 20}', '-o', td])
            self.assertEqual(rc3, 0)
            projs = list(Path(td).iterdir())
            self.assertEqual(len(projs), 1)
            self.assertTrue((projs[0] / 'analyze_bonds_ovito.py').is_file())


if __name__ == '__main__':
    unittest.main()