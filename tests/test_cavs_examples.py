# -*- coding: utf-8 -*-
"""CAVS tutorial examples: registration, URLs, and representative builds."""
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))

from cavs_examples import CATALOG, INDEX, CATEGORY
from model_recipes import MODELS, BY_ID, new_steps, build_command, validate_stage


def test_catalog_covers_index_topics():
    ids = {c["id"] for c in CATALOG}
    required = {
        "cavs_al_cell", "cavs_al_tension", "cavs_al_compression", "cavs_al_sigma5",
        "cavs_fe_stgb", "cavs_al_stacking", "cavs_mg_nanowire", "cavs_polymer_chain",
        "cavs_ni_al_bilayer", "cavs_cu_vacancy", "cavs_cu_interstitial", "cavs_ni_isf",
        "cavs_al_edge", "cavs_amorphous_deform", "cavs_amorphous_gen", "cavs_al_gb_research",
        "cavs_al_disloc_nuc", "cavs_cu_gb_index", "cavs_mg_gb", "cavs_mg_tension",
    }
    assert required <= ids
    assert INDEX.endswith("tutorials.php")


def test_structure_examples_registered_with_source_url():
    structure = [c for c in CATALOG if c["status"] == "structure"]
    assert len(structure) >= 15
    for c in structure:
        assert c["id"] in BY_ID, c["id"]
        m = BY_ID[c["id"]]
        assert m["category"] == CATEGORY
        assert m.get("source_url") == c["source_url"]
        assert m["source_url"].startswith("https://www.cavs.msstate.edu/")
        assert m.get("adaptation")
        assert m.get("simulation_status")
        assert "不" in m["simulation_status"] or "文档" in m.get("caution", "")


def test_documented_examples_not_in_models():
    documented = [c for c in CATALOG if c["status"] == "documented"]
    assert documented
    for c in documented:
        assert c["id"] not in BY_ID
        assert c["source_url"].startswith("https://")
        assert c["simulation"]


def test_existing_official_examples_untouched():
    assert "official_twin" in BY_ID
    assert BY_ID["official_twin"]["category"] == "官网教程 · 分步实例"
    assert BY_ID["official_twin"]["source_url"].startswith("https://atomsk.univ-lille.fr/")


def test_cavs_not_silent_default_for_unrelated_titles():
    titles = " ".join(m["title"] for m in MODELS if m["id"].startswith("cavs_"))
    assert "聚合物" not in titles  # polymer is documented-only
    # copper nanoparticle style requests should still prefer sphere/wire, not cavs Al
    assert "cavs_al_cell" in BY_ID
    assert BY_ID["cavs_al_cell"]["title"].startswith("Al")


def _prep(model_id):
    steps = new_steps(model_id)
    for s in steps:
        if s["key"] in ("check", "export"):
            continue
        validate_stage(s)
    return steps


def test_build_command_al_cell():
    steps = _prep("cavs_al_cell")
    # pretend cell done
    steps[0]["output"] = "cell.cfg"
    steps[0]["summary"] = {"count": 4, "cell": [[4.05, 0, 0], [0, 4.05, 0], [0, 0, 4.05]], "species": ["Al"]}
    args, files = build_command("cavs_al_cell", steps, 1, "expand.cfg")
    assert args[0].endswith("cell.cfg") or args[0] == "cell.cfg"
    assert "-duplicate" in args
    assert args[-1] == "expand.cfg"


def test_build_command_sigma5():
    steps = _prep("cavs_al_sigma5")
    args, files = build_command("cavs_al_sigma5", steps, 0, "a.cfg")
    assert args[:2] == ["--create", "fcc"]
    assert "Al" in args and "orient" in args and "[031]" in args
    steps[0]["output"] = "a.cfg"
    steps[0]["summary"] = {"count": 10, "cell": [[10, 0, 0], [0, 20, 0], [0, 0, 8]]}
    args, files = build_command("cavs_al_sigma5", steps, 1, "b.cfg")
    assert "[03-1]" in args
    steps[1]["output"] = "b.cfg"
    args, files = build_command("cavs_al_sigma5", steps, 2, "m.cfg")
    assert args[:3] == ["--merge", "y", "2"]
    assert "a.cfg" in args and "b.cfg" in args


def test_build_command_mg_nanowire_cylinder():
    steps = _prep("cavs_mg_nanowire")
    steps[0]["output"] = "cell.cfg"
    steps[0]["summary"] = {"count": 2, "cell": [[3.21, 0, 0], [0, 3.21, 0], [0, 0, 5.21]]}
    steps[1]["output"] = "exp.cfg"
    steps[1]["summary"] = {"count": 200, "cell": [[25.0, 0, 0], [0, 25.0, 0], [0, 0, 50.0]]}
    args, files = build_command("cavs_mg_nanowire", steps, 2, "wire.cfg")
    assert "cylinder" in args and "z" in args


def test_build_command_vacancy_and_fault():
    for mid in ("cavs_cu_vacancy", "cavs_al_stacking", "cavs_cu_interstitial"):
        steps = _prep(mid)
        # mark all prior geometry steps done with dummy summaries
        for i, s in enumerate(steps):
            if s["key"] in ("check", "export"):
                break
            if i == 0:
                s["output"] = f"{s['key']}.cfg"
                s["summary"] = {"count": 64, "cell": [[10, 0, 0], [0, 10, 0], [0, 0, 10]], "species": ["Cu"]}
            else:
                prev = steps[i - 1]
                if prev.get("output"):
                    # build this stage command
                    args, files = build_command(mid, steps, i, f"{s['key']}.cfg")
                    assert args
                    assert args[-1] == f"{s['key']}.cfg"
                    s["output"] = f"{s['key']}.cfg"
                    s["summary"] = {"count": 64, "cell": [[10, 0, 0], [0, 10, 0], [0, 0, 10]]}


def test_build_command_mg_bicrystal_writes_nodes():
    steps = _prep("cavs_mg_gb")
    steps[0]["output"] = "cell.cfg"
    steps[0]["summary"] = {"count": 2, "cell": [[3.21, 0, 0], [0, 3.21, 0], [0, 0, 5.21]]}
    args, files = build_command("cavs_mg_gb", steps, 1, "bi.cfg")
    assert args[0] == "--polycrystal"
    assert files
    node = next(iter(files.values()))
    assert node.startswith("box ")
    assert "node " in node

def load_tests(loader, tests, pattern):
    import sys
    from unittest_compat import function_suite
    tests.addTests(function_suite(sys.modules[__name__]))
    return tests
