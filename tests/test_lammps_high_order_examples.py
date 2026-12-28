import json
import math
import os
import subprocess
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))

import lammps_high_order_examples as ho
import model_recipes
import example_frameworks


def read_lammps_data(path):
    text = Path(path).read_text(encoding="utf-8")
    lines = text.splitlines()
    count = next(int(line.split()[0]) for line in lines if line.endswith(" atoms"))
    start = next(i for i, line in enumerate(lines) if line.startswith("Atoms #"))
    molecular = "full" in lines[start]
    atoms = []
    for line in lines[start+2:]:
        if not line.strip():
            break
        p = line.split()
        if molecular:
            atoms.append((int(p[0]), int(p[2]), float(p[3]), *map(float, p[4:7])))
        else:
            atoms.append((int(p[0]), int(p[1]), 0.0, *map(float, p[2:5])))
    return count, atoms


class HighOrderExamplesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(prefix="asc-high-order-")
        cls.root = Path(cls.tmp.name)
        cls.built = {}
        for eid in ho.CATALOG:
            project = cls.root / eid
            cls.built[eid] = ho.build(eid, project, {"steps": 20})

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_catalog_covers_all_forty_topics(self):
        numbers = [n for item in ho.CATALOG.values() for n in item["numbers"]]
        self.assertEqual(sorted(numbers), list(range(1, 41)))
        self.assertEqual(len(ho.CATALOG), 39)
        self.assertEqual(ho.resolve("ho_cu_three_point_bending"), "ho_three_point_bending")
        for eid, item in ho.CATALOG.items():
            self.assertIn(eid, model_recipes.BY_ID)
            self.assertEqual(model_recipes.BY_ID[eid]["execution_mode"], "high_order")
            for alias in item["aliases"]:
                with self.subTest(eid=eid, alias=alias):
                    self.assertIn(eid, [e["id"] for e in ho.search(alias)])
                    hits = example_frameworks.search(alias)
                    self.assertTrue(hits)
                    self.assertEqual(hits[0]["id"], eid)

    def test_all_structures_and_inputs(self):
        for eid, meta in self.built.items():
            with self.subTest(eid=eid):
                project = self.root / eid
                files = meta["files"]
                for name in files.values():
                    self.assertTrue((project / name).is_file(), name)
                count, atoms = read_lammps_data(project / files["data"])
                self.assertEqual(count, meta["atom_count"])
                self.assertEqual(len(atoms), count)
                self.assertEqual([a[0] for a in atoms], list(range(1, count+1)))
                pos = np.array([a[3:] for a in atoms])
                box = np.array(meta["box_A"])
                self.assertTrue(np.isfinite(pos).all())
                self.assertTrue(np.all(pos >= -1e-6))
                self.assertTrue(np.all(pos <= box + 1e-6))
                self.assertGreater(meta["minimum_distance_A"], .85)
                self.assertAlmostEqual(sum(a[2] for a in atoms), 0.0, places=5)
                xyz = (project / files["xyz"]).read_text(encoding="utf-8").splitlines()
                self.assertEqual(int(xyz[0]), count)
                self.assertEqual(Counter(line.split()[0] for line in xyz[2:]), Counter(meta["composition"]))
                saved = json.loads((project / files["metadata"]).read_text(encoding="utf-8"))
                self.assertEqual(saved["id"], eid)
                script = (project / files["input"]).read_text(encoding="utf-8")
                for command in ("units metal", "read_data ", "pair_style ", "pair_coeff ",
                                "timestep ", "run ", "dump trajectory ", "write_data "):
                    self.assertIn(command, script)
                self.assertNotIn(str(ROOT), script)
                self.assertNotIn(str(project), script)
                self.assertTrue(all(v > 0 for v in meta["groups"].values()))

    def test_characteristic_materials_and_processes(self):
        expected = {
            "ho_woven_cnt": {"C"},
            "ho_fe_free_fall": {"Fe"},
            "ho_diamond_cut_cu": {"Cu", "C"},
            "ho_sic_elliptic_cut": {"Cu", "Si", "C"},
            "ho_hea_indentation": set(ho.HEA),
            "ho_cu_al_welding": {"Cu", "Al"},
            "ho_water_cu_wetting": {"Cu", "O", "H"},
            "ho_co2_oil_displacement": {"Si", "C", "O", "H"},
            "ho_polycrystal_sine_interface": {"Cu", "Al"},
        }
        for eid, elements in expected.items():
            self.assertEqual(set(self.built[eid]["composition"]), elements)
        required = {
            "ho_sic_elliptic_cut": "move variable",
            "ho_hea_indentation": "indent 10 sphere",
            "ho_electric_field_wetting": "efield",
            "ho_moving_laser": "heat 1",
            "ho_complex_fluid_channel": "create_atoms",
            "ho_graphene_nemd": "thermal_profile.dat",
            "ho_directional_solidification": "langevin",
        }
        for eid, command in required.items():
            meta = self.built[eid]
            script = (self.root / eid / meta["files"]["input"]).read_text(encoding="utf-8")
            self.assertIn(command, script)

    def test_parameter_changes_and_reproducibility(self):
        with tempfile.TemporaryDirectory() as tmp:
            a = ho.build("ho_hea_tension", Path(tmp)/"a", {"seed": 7, "potential": "teaching"})
            b = ho.build("ho_hea_tension", Path(tmp)/"b", {"seed": 7, "potential": "teaching"})
            c = ho.build("ho_hea_tension", Path(tmp)/"c",
                         {"seed": 8, "size_scale": 1.25, "temperature": 500, "potential": "teaching"})
            da = (Path(tmp)/"a"/a["files"]["data"]).read_bytes()
            db = (Path(tmp)/"b"/b["files"]["data"]).read_bytes()
            self.assertEqual(da, db)
            self.assertGreater(c["atom_count"], a["atom_count"])
            self.assertIn("variable temp equal 500",
                          (Path(tmp)/"c"/c["files"]["input"]).read_text(encoding="utf-8"))
            counts = list(a["composition"].values())
            self.assertLessEqual(max(counts)-min(counts), 1)

    def test_alternative_geometries(self):
        with tempfile.TemporaryDirectory() as tmp:
            rigid = ho.build("ho_fe_free_fall", Path(tmp)/"rigid", {"substrate": "rigid"})
            self.assertNotIn("substrate", rigid["groups"])
            woven = ho.build("ho_woven_cnt", Path(tmp)/"woven", {"weave_layers": 2, "strands": 2})
            self.assertGreater(woven["bonds"], 0)
            piston = ho.build("ho_cu_impact", Path(tmp)/"piston", {"impactor": "piston"})
            self.assertNotIn("flyer", piston["groups"])
            perfect = ho.build("ho_graphene_vacancy_tension", Path(tmp)/"perfect", {"vacancies": 0})
            self.assertEqual(perfect["atom_count"] - self.built["ho_graphene_vacancy_tension"]["atom_count"], 4)

    def test_invalid_parameters(self):
        cases = [
            {"unknown": 1}, {"steps": 0}, {"steps": 1.5}, {"temperature": float("nan")},
            {"size_scale": 10}, {"potential": "invalid"}, {"seed": True},
        ]
        with tempfile.TemporaryDirectory() as tmp:
            for values in cases:
                with self.subTest(values=values), self.assertRaises(ValueError):
                    ho.build("ho_moving_laser", tmp, values)
            with self.assertRaises(ValueError):
                ho.build("ho_water_cu_wetting", tmp, {"potential": "eam"})
            with self.assertRaises(ValueError):
                ho.build("ho_graphene_nemd", tmp, {"hot_temperature": 100, "cold_temperature": 200})

    def test_headless_plan_integration(self):
        from headless_runner import run_recipe, run_official_example
        with tempfile.TemporaryDirectory() as tmp:
            plan = {"route": "ho_three_point_bending",
                    "steps": {"high_order_build": {"steps": 10, "speed": 1.0}}}
            result = run_recipe(plan, Path(tmp)/"plan")
            self.assertTrue(result["success"])
            self.assertTrue(Path(result["final_structure"]).is_file())
            result = run_official_example("ho_moving_laser", Path(tmp)/"official")
            self.assertTrue(result["success"])

    def test_headless_generated_examples_do_not_require_atomsk(self):
        from unittest.mock import patch
        import headless_runner
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "missing-atomsk"
            with patch.object(headless_runner, "ENGINE", missing):
                for route in ("ho_three_point_bending", "ms_01_hex_twin_polycrystal"):
                    with self.subTest(route=route):
                        result = headless_runner.run_recipe(
                            {"route": route, "steps": {}}, Path(tmp) / route)
                        self.assertTrue(result["success"])
                        self.assertTrue(Path(result["final_structure"]).is_file())
                with self.assertRaisesRegex(ValueError, "Atomsk"):
                    headless_runner.run_recipe({"route": "wire", "steps": []}, Path(tmp) / "wire")

    def test_framework_compiles_named_example(self):
        result = example_frameworks.compile_from_frameworks("Cu 三点弯曲")
        self.assertIsNotNone(result)
        self.assertEqual(result["plan"]["route"], "ho_three_point_bending")

    def test_cli_builds_every_example(self):
        env = dict(os.environ, PYTHONIOENCODING="utf-8")
        with tempfile.TemporaryDirectory() as tmp:
            env["ASC_DATA"] = str(Path(tmp)/"data")
            for eid in ho.CATALOG:
                with self.subTest(eid=eid):
                    out = Path(tmp)/eid
                    p = subprocess.run(
                        [sys.executable, "-m", "asc", "--example", eid, "--set", "steps=10",
                         "-o", str(out), "--json"],
                        cwd=ROOT, env=env, capture_output=True, text=True, encoding="utf-8",
                        errors="replace", timeout=120)
                    self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
                    result = json.loads(p.stdout)
                    self.assertTrue(result["success"])
                    project = Path(result["project"])
                    for name in result["files"].values():
                        self.assertTrue((project/name).is_file())
            p = subprocess.run(
                [sys.executable, "-m", "asc", "--list-high-order", "三点弯曲", "--json"],
                cwd=ROOT, env=env, capture_output=True, text=True, encoding="utf-8", timeout=120)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertEqual(json.loads(p.stdout)[0]["id"], "ho_three_point_bending")
            p = subprocess.run(
                [sys.executable, "-m", "asc", "--example", "ho_moving_laser",
                 "--set", "steps=0", "-o", str(Path(tmp)/"bad")],
                cwd=ROOT, env=env, capture_output=True, text=True, encoding="utf-8", timeout=120)
            self.assertEqual(p.returncode, 2)


if __name__ == "__main__":
    unittest.main()
