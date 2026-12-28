"""ASC command-line modeling entry.

Usage examples (from the repository root, with dependencies installed):

  python -m asc "Cu nanowire diameter 10A length 40A"
  python -m asc --file request.txt --engine /path/to/atomsk

Does not invent missing sizes. Clarification questions are printed and the
process exits without pretending success. Desktop GUI launch is unchanged.
"""
from __future__ import annotations

import argparse
import json
import sys
import traceback
from datetime import datetime
from pathlib import Path


def _prepare_sys_path():
    app_dir = Path(__file__).resolve().parent
    if str(app_dir) not in sys.path:
        sys.path.insert(0, str(app_dir))


def build_parser():
    p = argparse.ArgumentParser(
        prog="asc",
        description="ASC Atomistic Structure Construction - command-line modeling",
    )
    p.add_argument("query", nargs="?", help="Modeling request text.")
    p.add_argument("-f", "--file", dest="file", help="Read request from a UTF-8 text file.")
    p.add_argument(
        "-o",
        "--output-dir",
        dest="output_dir",
        help="Optional project parent directory. Creates a timestamped project under it.",
    )
    p.add_argument("--engine", help="Path to atomsk executable.")
    p.add_argument("--plan-only", action="store_true", help="Only plan; do not execute.")
    p.add_argument("--json", action="store_true", help="Print JSON summary at the end.")
    p.add_argument("--example", default="", help="run official example id")
    p.add_argument("--list-high-order", nargs="?", const="", default=None, metavar="QUERY",
                   help="list or search original high-order LAMMPS examples")
    p.add_argument("--list-molsim", nargs="?", const="", default=None, metavar="QUERY",
                   help="list or search original LAMMPS molecular simulation examples")
    p.add_argument("--set", dest="high_order_params", action="append", default=[], metavar="KEY=VALUE",
                   help="set a parameter of a high-order example; repeat for multiple parameters")
    p.add_argument("--list-classic", action="store_true", help="list free classic LAMMPS examples as JSON")
    p.add_argument("--example-params", default="", help="JSON object overriding parameters of a classic example")
    return p


def _read_query(args):
    if args.file:
        text = Path(args.file).read_text(encoding="utf-8")
        text = text.replace(chr(13) + chr(10), chr(10)).replace(chr(13), chr(10)).strip()
        if not text:
            raise ValueError("request file is empty")
        return text
    if args.query:
        text = args.query.replace(chr(13) + chr(10), chr(10)).replace(chr(13), chr(10)).strip()
        if not text:
            raise ValueError("request text is empty")
        return text
    raise ValueError("provide a modeling request text, or use --file")


def _make_project(output_dir=None):
    from paths import PROJECTS
    from project_lifecycle import mark, MARKER
    import uuid

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    if output_dir:
        parent = Path(output_dir).expanduser().resolve()
        parent.mkdir(parents=True, exist_ok=True)
        project = parent / ("cli_" + stamp)
        project.mkdir(parents=True, exist_ok=False)
        (project / MARKER).write_text(
            json.dumps({"application": "ASC", "id": uuid.uuid4().hex, "via": "cli"}),
            encoding="utf-8",
        )
        return project
    return mark(PROJECTS / stamp)


def _print_questions(plan, prefix="需要补充"):
    questions = plan.get("questions") or []
    print(prefix + "：", flush=True)
    for q in questions:
        print(" - " + q, flush=True)


def plan_and_maybe_run(query, project, engine=None, plan_only=False):
    from task_dispatcher import generate
    from headless_runner import execute_plan
    from ai_planner import validate_plan

    task = {
        "query": query,
        "model": None,
        "conversation": [],
        "previous_plan": None,
        "execution_feedback": None,
        "previous_project": None,
        "action": "plan",
        "interface_decisions": [],
        "auto_repair": False,
    }
    (project / "ai-task.json").write_text(
        json.dumps(task, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print("工程目录：" + str(project), flush=True)
    print("开始规划…", flush=True)
    try:
        result = generate(task, project)
    except ValueError as exc:
        message = str(exc)
        print("无法直接建模：" + message, flush=True)
        summary = {
            "success": False,
            "status": "needs_input",
            "project": str(project),
            "error": message,
            "exit_code": 2,
        }
        (project / "cli-result.json").write_text(
            json.dumps({k: v for k, v in summary.items() if k != "exit_code"}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        return summary

    plan = result.get("plan") if isinstance(result, dict) and "plan" in result else result
    if not isinstance(plan, dict):
        raise ValueError("invalid plan result")

    if isinstance(result, dict) and "plan" in result:
        (project / "ai-plan.json").write_text(
            json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    questions = plan.get("questions") or []
    status = result.get("status") if isinstance(result, dict) else None
    if questions or status == "needs_input":
        _print_questions(plan)
        summary = {
            "success": False,
            "status": "needs_input",
            "project": str(project),
            "route": plan.get("route"),
            "summary": plan.get("summary"),
            "questions": questions,
            "exit_code": 2,
        }
        (project / "cli-result.json").write_text(
            json.dumps({k: v for k, v in summary.items() if k != "exit_code"}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        print("已停止：缺少关键参数，未执行构建。", flush=True)
        return summary

    validate_plan(plan)
    print("方案路线：" + str(plan.get("route")), flush=True)
    print("方案摘要：" + str(plan.get("summary", ""))[:500], flush=True)
    if plan.get("assumptions"):
        print("默认/假设项：", flush=True)
        for item in plan["assumptions"]:
            print(" - " + item, flush=True)

    if plan_only:
        summary = {
            "success": True,
            "status": "planned",
            "project": str(project),
            "route": plan.get("route"),
            "summary": plan.get("summary"),
            "assumptions": plan.get("assumptions") or [],
            "exit_code": 0,
        }
        (project / "cli-result.json").write_text(
            json.dumps({k: v for k, v in summary.items() if k != "exit_code"}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        print("仅规划完成（--plan-only）。", flush=True)
        return summary

    print("开始执行…", flush=True)
    report = execute_plan(result if isinstance(result, dict) and "plan" in result else {"plan": plan}, project, engine=engine)
    summary = {
        "success": True,
        "status": "completed",
        "project": str(project),
        "route": report.get("route"),
        "summary": plan.get("summary"),
        "final_structure": report.get("final_structure"),
        "atom_count": report.get("atom_count"),
        "assumptions": plan.get("assumptions") or [],
        "exit_code": 0,
    }
    (project / "cli-result.json").write_text(
        json.dumps({k: v for k, v in summary.items() if k != "exit_code"}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print("构建完成。", flush=True)
    print("工程目录：" + str(project), flush=True)
    if summary.get("final_structure"):
        print("最终结构：" + str(summary["final_structure"]), flush=True)
    if summary.get("atom_count") is not None:
        print("原子数：" + "{:,}".format(summary["atom_count"]), flush=True)
    return summary


def main(argv=None):
    _prepare_sys_path()
    parser = build_parser()
    args = parser.parse_args(argv)
    if getattr(args, "list_high_order", None) is not None:
        from lammps_high_order_examples import search as search_high_order
        entries = [
            dict(id=e["id"], title=e["title"], family=e["family"],
                 source_numbers=e["numbers"], aliases=e["aliases"],
                 parameters={p["key"]: p["default"] for p in e["fields"]})
            for e in search_high_order(args.list_high_order)
        ]
        if args.json:
            print(json.dumps(entries, ensure_ascii=False, indent=2))
        else:
            for e in entries:
                print(e['id'], e['family'], e['title'], sep=" | ")
        return 0

    if getattr(args, "list_molsim", None) is not None:
        from lammps_molsim_examples import search as search_molsim
        entries = [
            dict(id=e["id"], number=e["number"], title=e["title"], family=e["family"],
                 aliases=e["aliases"], parameters={p["key"]: p["default"] for p in e["fields"]})
            for e in search_molsim(args.list_molsim)
        ]
        if args.json:
            print(json.dumps(entries, ensure_ascii=False, indent=2))
        else:
            for e in entries:
                print(e['id'], e['family'], e['title'], sep=" | ")
        return 0
    if getattr(args, "high_order_params", None) and not getattr(args, "example", ""):
        parser.error("--set requires --example")
    if getattr(args, "list_classic", False):
        from lammps_classic_examples import catalog_entries
        from lammps_advanced_examples import INDEX
        print(json.dumps({"examples": catalog_entries(), "second_collection": INDEX}, ensure_ascii=False, indent=2))
        return 0
    classic_params = None
    molsim_json_params = None
    if getattr(args, "example_params", ""):
        from lammps_classic_examples import is_classic, BY_ID as CLASSIC_BY_ID, resolve, validate_params
        from lammps_molsim_examples import is_example as is_molsim
        req_ex = (args.example or "").strip()
        if req_ex and is_molsim(req_ex):
            try:
                molsim_json_params = json.loads(args.example_params)
                if not isinstance(molsim_json_params, dict):
                    raise ValueError("参数必须是 JSON 对象")
            except ValueError as exc:
                parser.error(str(exc))
        elif not req_ex or not is_classic(req_ex):
            parser.error("--example-params requires a classic or molsim --example")
        else:
            try:
                classic_params = json.loads(args.example_params)
                if not isinstance(classic_params, dict):
                    raise ValueError("参数必须是 JSON 对象")
                validate_params(CLASSIC_BY_ID[resolve(req_ex)], classic_params)
            except ValueError as exc:
                parser.error(str(exc))
    if getattr(args, "example", ""):
        from lammps_high_order_examples import is_example, resolve, build, report, parse_overrides
        requested = args.example.strip()
        if is_example(requested):
            try:
                example_id = resolve(requested)
                overrides = parse_overrides(args.high_order_params)
                from lammps_high_order_examples import parameters
                parameters(example_id, overrides)
                if args.plan_only:
                    from lammps_high_order_examples import CATALOG
                    print(json.dumps(dict(example=example_id, title=CATALOG[example_id]["title"],
                                          parameters=parameters(example_id, overrides), built=False),
                                     ensure_ascii=False, indent=2))
                    return 0
                project = _make_project(args.output_dir)
                metadata = build(example_id, project, overrides)
                payload = report(metadata, project)
                payload.update(example=example_id, project=str(project))
                (project / "cli-execution.json").write_text(
                    json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
                print(json.dumps(payload, ensure_ascii=False, indent=2))
                return 0
            except (ValueError, OSError) as exc:
                print("错误：" + str(exc), flush=True)
                return 2
        from lammps_molsim_examples import is_example as is_ms, resolve as res_ms, build as build_ms, report as rep_ms, parse_overrides as parse_ms, parameters as params_ms, CATALOG as MS_CAT
        if is_ms(requested):
            try:
                example_id = res_ms(requested)
                overrides = dict(molsim_json_params or {})
                overrides.update(parse_ms(args.high_order_params))
                params_ms(example_id, overrides)
                if args.plan_only:
                    print(json.dumps(dict(example=example_id, title=MS_CAT[example_id]["title"],
                                          parameters=params_ms(example_id, overrides), built=False),
                                     ensure_ascii=False, indent=2))
                    return 0
                project = _make_project(args.output_dir)
                metadata = build_ms(example_id, project, overrides)
                payload = rep_ms(metadata, project)
                payload.update(example=example_id, project=str(project))
                (project / "cli-execution.json").write_text(
                    json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
                print(json.dumps(payload, ensure_ascii=False, indent=2))
                return 0
            except (ValueError, OSError) as exc:
                print("错误：" + str(exc), flush=True)
                return 2
        if args.high_order_params:
            parser.error("--set is supported only for high-order examples")
        from model_recipes import BY_ID as MODEL_BY_ID
        from integrated_official_examples import BY_ID as IO_BY_ID
        from headless_runner import run_official_example
        example_id = args.example.strip()
        from lammps_classic_examples import resolve as resolve_classic
        example_id = resolve_classic(example_id)
        if example_id not in MODEL_BY_ID and example_id not in IO_BY_ID:
            raise SystemExit('unknown example id: ' + example_id)
        project = _make_project(args.output_dir)
        if classic_params is not None:
            from lammps_classic_examples import build as build_classic
            report = build_classic(example_id, project, classic_params, engine=args.engine)
        else:
            report = run_official_example(example_id, project, engine=args.engine)
        payload = {"example": example_id, "success": report.get("success", True), "atom_count": report.get("atom_count"), "project": str(project), "route": report.get("route"), "preferred_engine": report.get("preferred_engine")}
        if report.get("route") == "lammps_classic":
            for key in ("output_directory", "final_structure", "final_atom_count", "simulation_status",
                        "analysis_status", "potential", "files", "elapsed_seconds"):
                payload[key] = report.get(key)
        if report.get("route") == "library_only":
            payload["built"] = False
            payload["catalog_status"] = report.get("catalog_status")
            payload["source_url"] = report.get("source_url")
            payload["links_model"] = report.get("links_model")
            payload["message"] = report.get("message")
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0 if report.get("success", True) else 1
    try:
        query = _read_query(args)
        project = _make_project(args.output_dir)
        summary = plan_and_maybe_run(query, project, engine=args.engine, plan_only=args.plan_only)
        if args.json:
            print(
                json.dumps({k: v for k, v in summary.items() if k != "exit_code"}, ensure_ascii=False, indent=2),
                flush=True,
            )
        return int(summary.get("exit_code", 1))
    except ValueError as exc:
        print("错误：" + str(exc), flush=True)
        return 2
    except Exception as exc:
        print("执行失败：" + str(exc), flush=True)
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
