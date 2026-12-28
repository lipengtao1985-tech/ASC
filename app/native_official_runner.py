"""Run integrated official examples via the real package adapters when available.

Atomsk-owned tutorials stay on the Atomsk recipe path. ASE / pymatgen / atomman
examples prefer the corresponding adapter (or ASE geometry_program ops) and record
the engine that actually ran. LAMMPS lattice/region examples keep Atomsk-equivalent
geometry and are labeled as such — ASC does not execute LAMMPS create_atoms here.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

from integrated_official_examples import CATALOG, NATIVE_PLANS, BY_ID as IO_BY_ID


def catalog_item(example_id: str) -> dict:
    item = IO_BY_ID.get(example_id)
    if not item:
        raise KeyError(f"未知官网例子：{example_id}")
    return item


def native_plan(example_id: str) -> dict | None:
    """Return a tools-route plan for examples that can call the named package."""
    plan = NATIVE_PLANS.get(example_id)
    if not plan:
        return None
    return {
        "summary": plan["summary"],
        "operations": [dict(op) for op in plan["operations"]],
    }


def preferred_engine(example_id: str) -> str:
    item = catalog_item(example_id)
    return item.get("preferred_engine") or item.get("package") or "Atomsk"


def build_native(example_id: str, project: Path | str) -> dict:
    """Execute a native tools plan and return atom count + engine evidence."""
    from tool_worker import execute

    plan = native_plan(example_id)
    if plan is None:
        raise ValueError(
            f"{example_id} 没有原生适配器计划；请用 Atomsk 菜谱路径构建，或查看 documented 状态。"
        )
    project = Path(project)
    project.mkdir(parents=True, exist_ok=True)
    item = catalog_item(example_id)
    job = {
        "plan": plan,
        "source_project": None,
        "source_sha256": None,
        "auto_repair": False,
        "official_example": {
            "id": example_id,
            "package": item["package"],
            "source_url": item["source_url"],
            "preferred_engine": preferred_engine(example_id),
        },
    }
    (project / "tool-job.json").write_text(
        json.dumps(job, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (project / "official-example.json").write_text(
        json.dumps(job["official_example"], ensure_ascii=False, indent=2), encoding="utf-8"
    )
    steps = execute(project)
    result_path = project / "tool-result.json"
    audit = []
    if result_path.is_file():
        result = json.loads(result_path.read_text(encoding="utf-8"))
        audit = result.get("audit") or []
    engines = []
    for entry in audit:
        eng = entry.get("engine") or entry.get("summary", {}).get("engine")
        if not eng and isinstance(entry, dict):
            eng = entry.get("operation")
        if eng:
            engines.append(eng)
    # Prefer final structure atom count from acceptance / last step
    atom_count = None
    final_structure = None
    for name in ("acceptance.json", "tool-result.json"):
        path = project / name
        if not path.is_file():
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        if name == "acceptance.json" and data.get("atom_count") is not None:
            atom_count = data["atom_count"]
    if atom_count is None:
        # read last written lmp/xyz if present
        for step in reversed(steps or []):
            out = step.get("output")
            if out and (project / out).is_file():
                final_structure = str(project / out)
                break
        try:
            from structure_state import read_geometry

            if final_structure:
                geom = read_geometry(final_structure)
                atom_count = len(geom["ids"])
        except Exception:
            pass
    if atom_count is None and steps:
        for step in reversed(steps):
            summary = step.get("summary") or {}
            if summary.get("count") is not None:
                atom_count = summary["count"]
                break
    report = {
        "id": example_id,
        "package": item["package"],
        "preferred_engine": preferred_engine(example_id),
        "engines_ran": engines,
        "atom_count": atom_count,
        "final_structure": final_structure,
        "project": str(project),
        "source_url": item["source_url"],
        "native": True,
    }
    (project / "official-native-report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return report


def list_native_examples() -> list[str]:
    return sorted(NATIVE_PLANS)


if __name__ == "__main__":
    import argparse
    from paths import DATA

    parser = argparse.ArgumentParser(description="Build an integrated official example via native adapters")
    parser.add_argument("example_id")
    parser.add_argument("--project", default="")
    args = parser.parse_args()
    stamp = time.strftime("%Y%m%d_%H%M%S")
    project = Path(args.project) if args.project else Path(DATA) / "projects" / f"official-{args.example_id}-{stamp}"
    report = build_native(args.example_id, project)
    print(json.dumps(report, ensure_ascii=False, indent=2))
