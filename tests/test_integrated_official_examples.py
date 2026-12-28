"""Tests for integrated official-site example catalog."""
from __future__ import annotations


def test_catalog_covers_integrated_packages():
    from integrated_official_examples import CATALOG, INDEX

    packages = {c["package"] for c in CATALOG}
    assert packages >= {"Atomsk", "ASE", "pymatgen", "atomman", "LAMMPS"}
    for name, url in INDEX.items():
        assert url.startswith("http")


def test_structure_recipes_registered_with_source_urls():
    from integrated_official_examples import CATALOG
    from model_recipes import BY_ID

    structure_ids = [c["id"] for c in CATALOG if c["status"] == "structure"]
    assert len(structure_ids) >= 15
    for mid in structure_ids:
        model = BY_ID[mid]
        assert model["source_url"].startswith("http")
        assert model.get("package")
        assert any(s["key"] not in {"check", "export"} for s in model["steps"])


def test_documented_entries_are_not_models():
    from integrated_official_examples import CATALOG
    from model_recipes import BY_ID

    for item in CATALOG:
        if item["status"] == "documented":
            assert item["id"] not in BY_ID


def _prepare(steps):
    for step in steps:
        step["params"] = {f["key"]: f["default"] for f in step.get("fields", [])}
        step["output"] = f"{step['key']}.cfg"
        step["summary"] = {
            "cell": [[20.0, 0, 0], [0, 20.0, 0], [0, 0, 20.0]],
            "count": 500,
        }


def test_build_command_for_simple_official_examples():
    from model_recipes import build_command, new_steps

    for mid in ["io_ase_bulk_cu", "io_lmp_fcc_box", "io_pmg_spacegroup_cu", "io_atomsk_orient"]:
        steps = new_steps(mid)
        _prepare(steps)
        for i, step in enumerate(steps):
            if step["key"] in {"check", "export"}:
                continue
            args, files = build_command(mid, steps, i, f"out-{i}.cfg")
            assert args
            assert all(a is not None for a in args)


def test_cuta_edge_and_interface_custom_stages():
    from model_recipes import build_command, new_steps

    for mid in ["io_atomsk_cuta", "io_atomsk_al_edge", "io_pmg_interface", "io_ase_nanotube"]:
        steps = new_steps(mid)
        _prepare(steps)
        for i, step in enumerate(steps):
            if step["key"] in {"check", "export"}:
                continue
            args, files = build_command(mid, steps, i, f"out-{i}.cfg")
            assert isinstance(args, list)
            assert args


def test_edge_official_models_registered():
    from model_recipes import BY_ID
    assert "io_atomsk_al_edge" in BY_ID
    assert "io_am_al_edge" in BY_ID


def test_capability_tags_include_new_official_ids():
    from example_frameworks import CAPABILITY_TAGS

    assert "io_atomsk_si_sphere" in CAPABILITY_TAGS["sphere"]["ids"]
    assert "io_lmp_sphere" in CAPABILITY_TAGS["sphere"]["ids"]
    assert "io_ase_nanotube" in CAPABILITY_TAGS["nanotube"]["ids"]
    assert "io_atomsk_cnt" in CAPABILITY_TAGS["nanotube"]["ids"]
    assert "io_ase_graphene" in CAPABILITY_TAGS["graphene"]["ids"]
    assert "io_pmg_slab111" in CAPABILITY_TAGS["slab"]["ids"]
    assert "io_ase_fcc111" in CAPABILITY_TAGS["slab"]["ids"]
    assert "io_atomsk_polyx" in CAPABILITY_TAGS["poly"]["ids"]
    assert "io_atomsk_stacking" in CAPABILITY_TAGS["stacking"]["ids"]
    assert "io_am_vacancy" in CAPABILITY_TAGS["vacancy"]["ids"]
    assert "io_pmg_interface" in CAPABILITY_TAGS["bilayer"]["ids"]
    assert "io_ase_bulk_cu" in CAPABILITY_TAGS["unitcell"]["ids"]


def test_modeling_methods_lists_integrated_catalog():
    from modeling_methods import retrieve

    data = retrieve("pymatgen slab ASE nanotube atomman dislocation LAMMPS")
    integrated = data.get("integrated_official") or []
    assert integrated, "modeling_methods.retrieve should expose integrated official catalog"
    packages = {item.get("package") for item in integrated}
    assert {"ASE", "pymatgen", "atomman", "LAMMPS"} & packages




def test_catalog_includes_ovito_and_screw():
    from integrated_official_examples import CATALOG, NATIVE_PLANS, BY_ID
    packages = {c["package"] for c in CATALOG}
    assert "OVITO" in packages
    assert "io_atomsk_al_screw" in BY_ID
    assert BY_ID["io_atomsk_al_screw"]["status"] == "structure"
    assert "io_ase_bulk_cu" in NATIVE_PLANS
    assert "io_pmg_spacegroup_cu" in NATIVE_PLANS
    assert "io_am_al_edge" in NATIVE_PLANS
    assert NATIVE_PLANS["io_pmg_spacegroup_cu"]["operations"][0]["op"] == "pmg_bulk"
    assert NATIVE_PLANS["io_am_al_edge"]["operations"][0]["op"] == "am_dislocation"
    assert NATIVE_PLANS["io_ase_bulk_cu"]["operations"][0]["op"] == "ase_crystal"


def test_native_plans_validate():
    from integrated_official_examples import NATIVE_PLANS
    from tool_planner import validate
    for eid, plan in NATIVE_PLANS.items():
        steps = validate(plan)
        assert steps, eid


def test_capability_tags_include_screw():
    from example_frameworks import CAPABILITY_TAGS
    assert "io_atomsk_al_screw" in CAPABILITY_TAGS["dislocation"]["ids"]
    assert "io_am_al_screw" in CAPABILITY_TAGS["dislocation"]["ids"]




def test_linked_and_documented_catalog_entries():
    from integrated_official_examples import CATALOG
    from model_recipes import BY_ID
    linked = [c for c in CATALOG if c["status"] == "linked"]
    assert linked
    for item in linked:
        assert item.get("links_model") in BY_ID
        assert item["source_url"].startswith("http")
    documented = [c for c in CATALOG if c["status"] == "documented"]
    assert any(c["id"] == "io_doc_atomsk_frank_loop" for c in documented)
    assert any(c["id"] == "io_doc_ovito_create_particles" for c in documented)
    for item in documented:
        assert item["id"] not in BY_ID

def test_native_tools_helpers_and_am_screw():
    from integrated_official_examples import NATIVE_PLANS, uses_native_tools, native_tools_plan
    from model_recipes import BY_ID
    assert uses_native_tools("io_ase_bulk_cu")
    assert uses_native_tools("io_am_al_screw")
    assert not uses_native_tools("io_atomsk_al_screw")
    assert BY_ID["io_ase_bulk_cu"].get("execution_mode") == "native_tools"
    assert "io_am_al_screw" in NATIVE_PLANS
    assert NATIVE_PLANS["io_am_al_screw"]["operations"][0]["params"]["character"] == "screw"
    plan = native_tools_plan("io_pmg_spacegroup_cu")
    assert plan["route"] == "tools"

def test_ovito_index_url_is_live_docs():
    from integrated_official_examples import INDEX, CATALOG
    assert "docs.ovito.org" in INDEX["OVITO"]
    ovito = [c for c in CATALOG if c["package"] == "OVITO"]
    assert ovito
    assert all("docs.ovito.org" in c["source_url"] for c in ovito)
def load_tests(loader, tests, pattern):
    from unittest_compat import function_suite
    import sys

    return function_suite(sys.modules[__name__])
