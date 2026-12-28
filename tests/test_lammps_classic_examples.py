import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))

import lammps_classic_examples as classic
from lammps_advanced_examples import INDEX as SECOND


class LammpsClassicExamplesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory(prefix="asc-classic-")
        cls.root = Path(cls.temp.name)
        cls.reports = {}
        cls.errors = {}
        for c in classic.CATALOG:
            try:
                cls.reports[c["id"]] = classic.build(c["id"], cls.root / c["id"])
            except Exception as exc:
                cls.errors[c["id"]] = repr(exc)

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def structure(self, example_id, **params):
        c = classic.BY_ID[example_id]
        p = classic.validate_params(c, params)
        return classic.prepare_structure(c, p)

    def test_catalog_covers_only_free_topics(self):
        from model_recipes import BY_ID, MODELS
        first = [c for c in classic.CATALOG if c.get("collection", 1) == 1]
        self.assertEqual(len(first), 39)
        covered = sorted(n for c in first for n in c["source_numbers"])
        self.assertEqual(covered, list(range(1, 42)))
        self.assertEqual(classic.resolve("lc_38"), "lc_indentation")
        self.assertEqual(classic.resolve("lc_40"), "lc_graphene_impact")
        self.assertEqual([x["number"] for x in SECOND], list(range(1, 81)))
        self.assertEqual(sum(x["mapped"] for x in SECOND), 2)
        ids = [m["id"] for m in MODELS]
        self.assertEqual(len(ids), len(set(ids)))
        for c in classic.CATALOG:
            self.assertIn(c["id"], BY_ID)
            self.assertFalse(BY_ID[c["id"]].get("library_only", False))
        for item in SECOND:
            self.assertIn(item["id"], BY_ID)
        # Paid advanced topics from the first article are not part of this collection.
        titles = " ".join(c["title"] for c in classic.CATALOG)
        for paid in ("编织结构", "铁球自由落体", "三点弯曲", "激光辅助磨削", "多轨轧制"):
            self.assertNotIn(paid, titles)

    def test_every_example_generates_valid_outputs(self):
        self.assertEqual(self.errors, {})
        self.assertEqual(len(self.reports), len(classic.CATALOG))
        for example_id, report in self.reports.items():
            with self.subTest(example=example_id):
                out = Path(report["output_directory"])
                self.assertTrue(report["success"])
                self.assertGreater(report["atom_count"], 0)
                self.assertGreaterEqual(report["minimum_distance_A"], .65)
                lines = (out / "initial.xyz").read_text(encoding="utf-8").splitlines()
                self.assertEqual(int(lines[0]), report["atom_count"])
                self.assertEqual(len(lines), report["atom_count"] + 2)
                coords = np.array([[float(v) for v in line.split()[1:4]] for line in lines[2:]])
                self.assertTrue(np.isfinite(coords).all())
                data = (out / "initial.lmp").read_text(encoding="utf-8")
                self.assertIn(f"{report['atom_count']} atoms", data)
                c = classic.BY_ID[example_id]
                if c["kind"] != "model" or c["slug"] == "capsule_core_shell":
                    script = out / f"in.{c['slug']}.lammps"
                    self.assertTrue(script.is_file())
                    text = script.read_text(encoding="utf-8")
                    self.assertIn("read_data initial.lmp", text)
                    self.assertIn("write_data final.lmp", text)
                    if classic.find_lammps():
                        self.assertEqual(report["simulation_status"], "completed")
                        self.assertTrue((out / "final.lmp").is_file())
                        self.assertTrue((out / "trajectory.lammpstrj").is_file())
                if c["kind"] == "analysis" or c["slug"] == "capsule_core_shell":
                    self.assertTrue((out / "analyze_ovito.py").is_file())
                    if report["simulation_status"] == "completed":
                        import importlib.util
                        if importlib.util.find_spec("ovito") and importlib.util.find_spec("matplotlib"):
                            self.assertEqual(report["analysis_status"], "completed")
                            self.assertTrue((out / "ovito_report.json").is_file())

    def test_specific_geometries_and_compositions(self):
        s = self.structure("lc_exact_hea", elements="Fe Ni Cr", ratios="2 1 1")
        counts = Counter(s.sp.tolist())
        n = len(s.pos)
        self.assertEqual(counts["Fe"], n // 2)
        self.assertEqual(counts["Ni"], n // 4)
        self.assertEqual(counts["Cr"], n // 4)
        for name in ("lc_hexa_core_shell", "lc_capsule_core_shell"):
            s = self.structure(name)
            self.assertEqual(set(s.sp.tolist()), {"Cu", "Ni"})
        mono = self.structure("lc_graphene_impact", layers="单层")
        bi = self.structure("lc_graphene_impact", layers="双层")
        self.assertEqual(int(np.sum(bi.groups == "graphene")), 2 * int(np.sum(mono.groups == "graphene")))
        s = self.structure("lc_crack_2d")
        self.assertTrue(np.all(s.pos[:, 2] == 0))
        s = self.structure("lc_random_particles", particle_count=3)
        self.assertEqual(len(s.meta["particle_centers"]), 3)
        a = self.structure("lc_hea", random_seed=7)
        b = self.structure("lc_hea", random_seed=7)
        np.testing.assert_array_equal(a.sp, b.sp)

    def test_simulation_specific_results(self):
        if not classic.find_lammps():
            self.skipTest("LAMMPS is not installed")
        dep = self.reports["lc_deposition"]
        self.assertEqual(dep["final_atom_count"], dep["atom_count"] + 8)
        cdep = self.reports["la_67_c_si_deposition"]
        self.assertEqual(cdep["final_atom_count"], cdep["atom_count"] + 6)
        for name in ("la_12_cu111_surface", "la_13_fe_lattice", "la_14_cu_interstitial",
                     "la_15_cu_vacancy", "la_18_stacking_energy", "la_34_interface_energy",
                     "la_35_fe_cohesive", "la_74_sic_binding", "la_47_filtration_porosity"):
            with self.subTest(example=name):
                out = Path(self.reports[name]["output_directory"])
                data = json.loads((out / "analysis_results.json").read_text(encoding="utf-8"))
                self.assertTrue(data)

    def test_cli_and_framework_routes(self):
        import cli
        import example_frameworks
        from headless_runner import execute_plan
        stream = io.StringIO()
        with contextlib.redirect_stdout(stream):
            code = cli.main(["--example", "lc_40", "--output-dir", str(self.root / "cli"),
                             "--example-params", json.dumps({"layers": "双层", "execution": "仅生成输入"}, ensure_ascii=False)])
        self.assertEqual(code, 0)
        payload = json.loads(stream.getvalue())
        self.assertEqual(payload["example"], "lc_graphene_impact")
        self.assertEqual(payload["simulation_status"], "generated_only")
        stream = io.StringIO()
        with contextlib.redirect_stdout(stream):
            self.assertEqual(cli.main(["--list-classic"]), 0)
        self.assertEqual(len(json.loads(stream.getvalue())["second_collection"]), 80)
        plan = example_frameworks.compile_from_frameworks("六面体核壳结构建模")
        self.assertIsNotNone(plan)
        self.assertEqual(plan["plan"]["route"], "lc_hexa_core_shell")
        report = execute_plan(plan, self.root / "framework")
        self.assertTrue(report["success"])

    def test_invalid_parameters_are_rejected(self):
        with self.assertRaises(ValueError):
            classic.build("lc_exact_hea", self.root / "bad", {"elements": "Cu Ni", "ratios": "1"})
        with self.assertRaises(ValueError):
            classic.build("lc_capsule", self.root / "bad", {"size_scale": 100})
        with self.assertRaises(ValueError):
            classic.build("lc_capsule", self.root / "bad", {"unknown": 1})


if __name__ == "__main__":
    unittest.main()
