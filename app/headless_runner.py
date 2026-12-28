"""Headless plan execution without PySide6.

Supports route=tools (tool_worker), route=commands (Atomsk argv plans),
and model-recipe routes such as wire/edge that the desktop wizard runs.
"""
from __future__ import annotations

import json
import math
import re
import subprocess
import sys
import time
from pathlib import Path

from command_plan import validate as validate_commands
from paths import BASE, ENGINE
from project_lifecycle import mark


ERROR_RE = re.compile(r"\bERROR\b|X!X|FATAL", re.I)
WARN_RE = re.compile(r"WARNINGS?\b|/!\\", re.I)


def _engine_path(explicit=None):
    path = Path(explicit) if explicit else Path(ENGINE)
    if not path.is_file():
        raise ValueError(
            "未找到 Atomsk 可执行文件："
            + str(path)
            + "。请设置环境变量 ATOMSK_ENGINE，或运行 Configure-Atomsk.cmd。"
        )
    return path


def _run(program, args, cwd, log_path, timeout=1800):
    env = dict(**{k: v for k, v in __import__("os").environ.items()})
    env["PYTHONIOENCODING"] = "utf-8"
    env.setdefault("PYTHONUTF8", "1")
    completed = subprocess.run(
        [str(program), *[str(a) for a in args]],
        cwd=str(cwd),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
        env=env,
    )
    output = (completed.stdout or "") + (completed.stderr or "")
    Path(log_path).write_text(output, encoding="utf-8")
    return completed.returncode, output


def _inspect_structure(project, structure_name, report_name):
    code, output = _run(
        sys.executable,
        [str(BASE / "preview.py"), str(project / structure_name), str(project / report_name)],
        project,
        project / (Path(report_name).stem + ".preview.log"),
        timeout=600,
    )
    if code:
        raise ValueError("结构检查失败：" + output[-800:])
    data = json.loads((project / report_name).read_text(encoding="utf-8"))
    if not data.get("finite") or data.get("count", 0) < 1:
        raise ValueError("模型检查未通过")
    return data


def expand_options(project, plan_files, args):
    from catalog import split_tokens, validate_tokens
    from command_plan import switches
    from command_semantics import check

    result = []
    i = 0
    while i < len(args):
        if args[i] == "-options":
            path = project / args[i + 1]
            parts = []
            for line in path.read_text(encoding="ascii").splitlines():
                parts.extend(split_tokens(line.split("#", 1)[0]))
            if "-options" in parts:
                raise ValueError("辅助选项文件不能递归引用")
            validate_tokens(parts)
            known = switches()
            if any(t.startswith("-") and t[1:2].isalpha() and t not in known for t in parts):
                raise ValueError("选项文件含未知命令")
            if any(t in known and known[t]["id"] == "option_velocity" for t in parts):
                raise ValueError("本机 velocity 未通过测试")
            check(parts, known, {f["name"] for f in plan_files})
            result.extend(parts)
            i += 2
        else:
            result.append(args[i])
            i += 1
    return result


def run_tools(project):
    from tool_worker import execute

    steps = execute(Path(project), resume=False)
    report = {
        "success": bool(steps) and all(s.get("status") == "done" for s in steps),
        "route": "tools",
        "project": str(project),
        "steps": [
            {
                "key": s.get("key"),
                "status": s.get("status"),
                "output": s.get("output"),
                "summary": s.get("summary"),
            }
            for s in steps
        ],
    }
    final = None
    for s in reversed(steps):
        if s.get("output"):
            final = project / s["output"]
            break
    atom_count = None
    for s in reversed(steps):
        if isinstance(s.get("summary"), dict) and "count" in s["summary"]:
            atom_count = s["summary"]["count"]
            break
    report["final_structure"] = str(final) if final else None
    report["atom_count"] = atom_count
    (project / "cli-execution.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    if not report["success"]:
        raise ValueError("tools 路线执行未全部完成")
    return report


def run_commands(plan, project, engine=None):
    project = Path(project)
    engine = _engine_path(engine)
    steps = validate_commands(plan)
    # Never reuse stale files as evidence of a successful command.
    for f in plan["files"]:
        p = project / f["name"]
        if p.exists() and p.read_text(encoding="ascii") != f["text"]:
            raise ValueError("辅助文件已经存在且内容不同")
    for c in plan["commands"]:
        for f in c["outputs"]:
            if (project / f["name"]).exists():
                raise ValueError("输出已存在，请在新工程运行：" + f["name"])
    for f in plan["files"]:
        (project / f["name"]).write_text(f["text"], encoding="ascii")
    for c in plan["commands"]:
        c["argv"] = expand_options(project, plan["files"], c["argv"])

    index = 0
    while index < len(steps):
        s = steps[index]
        for name in s["command"]["inputs"]:
            if not (project / name).is_file():
                raise ValueError("缺少输入 " + name)
        args = expand_options(project, plan["files"], s["command"]["argv"])
        count = 4 if "--create" in args else max(
            [x.get("summary", {}).get("count", 1) for x in steps[:index]] or [1]
        )
        for j, a in enumerate(args):
            if a in ["-duplicate", "-dup"]:
                count *= math.prod(max(1, abs(int(v))) for v in args[j + 1 : j + 4])
        if count > 5000000:
            raise ValueError("扩胞估算超过自动运行的 500 万原子限制")
        s["status"] = "running"
        print(f"[{index + 1}/{len(steps)}] {s['title']}", flush=True)
        code, output = _run(
            engine, args, project, project / f"command-{index}-engine.log", timeout=1800
        )
        if code or ERROR_RE.search(output):
            s["status"] = "failed"
            (project / "command-execution.json").write_text(
                json.dumps({"steps": steps, "status": "failed"}, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            raise ValueError("引擎或结果检查失败，见日志 command-%d-engine.log" % index)
        checks = []
        for f in s["command"]["outputs"]:
            p = project / f["name"]
            if not p.is_file() or not p.stat().st_size:
                raise ValueError("缺少/空输出 " + f["name"])
            if f["kind"] == "structure":
                checks.append(f)
        s["warnings"] = bool(WARN_RE.search(output))
        for check_i, f in enumerate(checks):
            report_name = f"check-{index}.json" if check_i == 0 else f"check-{index}-{check_i}.json"
            # Match GUI: first structure check uses check-{index}.json
            if check_i == 0:
                report_name = f"check-{index}.json"
            summary = _inspect_structure(project, f["name"], report_name)
            if f.get("atoms") and summary["count"] != f["atoms"]:
                raise ValueError("原子数与方案不一致")
            if summary["count"] > 5000000:
                raise ValueError("超过当前自动预览原子上限")
            s["summary"] = {
                k: v for k, v in summary.items() if k not in ["points", "species", "grains"]
            }
        s["artifacts"] = {
            f["name"]: [
                (project / f["name"]).stat().st_size,
                (project / f["name"]).stat().st_mtime_ns,
            ]
            for f in s["command"]["outputs"]
        }
        s["status"] = "done"
        index += 1
        (project / "command-execution.json").write_text(
            json.dumps({"steps": steps, "status": "running"}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    (project / "command-execution.json").write_text(
        json.dumps({"steps": steps, "status": "全部命令完成并检查输出。"}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    final = None
    atom_count = None
    for s in reversed(steps):
        if s.get("summary") and "count" in s["summary"]:
            atom_count = s["summary"]["count"]
        outs = s.get("command", {}).get("outputs") or []
        for f in outs:
            if f.get("kind") == "structure":
                final = project / f["name"]
                break
        if final:
            break
    report = {
        "success": True,
        "route": "commands",
        "project": str(project),
        "final_structure": str(final) if final else None,
        "atom_count": atom_count,
        "steps": [
            {
                "title": s.get("title"),
                "status": s.get("status"),
                "summary": s.get("summary"),
            }
            for s in steps
        ],
    }
    (project / "cli-execution.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return report


def run_recipe(plan, project, engine=None):
    """Execute a desktop model-recipe route (wire, edge, ...) without Qt."""
    from ai_planner import validate_plan, check_budget
    from model_recipes import BY_ID, build_command

    if BY_ID.get(plan.get("route"), {}).get("execution_mode") == "lammps_classic":
        from lammps_classic_examples import run_plan
        return run_plan(plan, project, engine=engine)

    project = Path(project)
    engine = _engine_path(engine)
    route = plan["route"]
    if route in BY_ID and BY_ID[route].get("execution_mode") == "high_order":
        from lammps_high_order_examples import run_plan
        return run_plan(plan, project)
    if route in BY_ID and BY_ID[route].get("execution_mode") == "molsim":
        from lammps_molsim_examples import run_plan
        return run_plan(plan, project)
    if route not in BY_ID:
        raise ValueError("未知模型路线：" + str(route))

    # Official ASE/pymatgen/atomman examples: use tools route so the real engine runs.
    try:
        from integrated_official_examples import uses_native_tools, prepare_native_tools_project
    except Exception:
        uses_native_tools = None
    if uses_native_tools and uses_native_tools(route):
        prepare_native_tools_project(route, project)
        report = run_tools(project)
        report["route"] = "tools"
        report["model"] = route
        report["official_example"] = True
        report["preferred_engine"] = (BY_ID[route].get("preferred_engine") if route in BY_ID else None)
        (project / "cli-execution.json").write_text(
            __import__("json").dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        return report
    steps = validate_plan(plan)
    ai_atom_limit = 5000000

    for i, s in enumerate(steps):
        if s["status"] == "done":
            continue
        record = f"run_{i + 1:02d}_{time.time_ns()}"
        print(f"[{i + 1}/{len(steps)}] {s['title']}", flush=True)
        for j, prev in enumerate(steps[:i]):
            path = project / prev["output"]
            if (
                not path.is_file()
                or path.stat().st_size != prev.get("size")
                or path.stat().st_mtime_ns != prev.get("mtime_ns")
            ):
                raise ValueError(f"第 {j + 1} 步文件已丢失或被修改，请重新执行。")
        suffix = s["params"]["format"] if s["key"] == "export" else "cfg"
        check_budget(steps, i, ai_atom_limit)
        output = f"step_{i + 1:02d}_{s['key']}_{time.time_ns()}.{suffix}"
        if route == "five_step" or s["key"] == "export":
            from five_recipe import build_plan
            from model_recipes import LATTICES, species, axes_valid

            pending, files = build_plan(steps, i, output, (LATTICES, species, axes_valid))
            args = pending[0]["args"] if pending else []
            pending_commands = pending
        else:
            args, files = build_command(route, steps, i, output)
            pending_commands = [dict(tool="atomsk", args=args)] if args else []
        for name, text in files.items():
            (project / name).write_text(text, encoding="utf-8")
        if s["key"] == "check":
            output = steps[i - 1]["output"]
        expected = output
        s.update(status="running", argv=args)
        (project / (record + ".json")).write_text(
            json.dumps(
                dict(model=route, step=s["key"], params=s["params"], argv=args),
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )
        logs = ""
        if args:
            while pending_commands:
                item = pending_commands.pop(0)
                if item.get("tool") == "python":
                    program = sys.executable
                    cmd_args = [str(BASE / "stage_tools.py"), *item["args"]]
                else:
                    program = engine
                    cmd_args = item["args"]
                code, output_text = _run(
                    program, cmd_args, project, project / (record + ".log"), timeout=1800
                )
                logs += output_text
                if code or ERROR_RE.search(output_text):
                    s["status"] = "failed"
                    raise ValueError("本步骤执行失败，请查看日志：" + record + ".log")
            if not (project / expected).is_file():
                s["status"] = "failed"
                raise ValueError("Atomsk 没有生成预期文件：" + expected)
        preview_name = record + "_preview.json"
        source = (
            steps[i - 1]["output"]
            if s["key"] == "export" and s["params"].get("format") == "xyz"
            else expected
        )
        data = _inspect_structure(project, source, preview_name)
        path = project / expected
        stat = path.stat()
        s.update(
            status="done",
            output=expected,
            summary={k: v for k, v in data.items() if k not in ["points", "grains", "species"]},
            preview=preview_name,
            size=stat.st_size,
            mtime_ns=stat.st_mtime_ns,
        )
        if s["key"] == "export" and s["params"].get("format") == "xyz":
            s["summary"]["validation_source"] = steps[i - 1]["output"]
        (project / "model-project.json").write_text(
            json.dumps(dict(schema=1, model=route, steps=steps), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        print(f"  -> {data['count']:,} atoms", flush=True)

    final = project / steps[-1]["output"]
    atom_count = None
    for s in reversed(steps):
        if isinstance(s.get("summary"), dict) and "count" in s["summary"]:
            atom_count = s["summary"]["count"]
            break
    report = {
        "success": True,
        "route": route,
        "project": str(project),
        "final_structure": str(final),
        "atom_count": atom_count,
        "steps": [
            {
                "key": s.get("key"),
                "title": s.get("title"),
                "status": s.get("status"),
                "output": s.get("output"),
                "summary": s.get("summary"),
            }
            for s in steps
        ],
    }
    (project / "cli-execution.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return report




def run_official_example(example_id, project, engine=None):
    """Run an official/integrated example by id with default parameters."""
    from model_recipes import BY_ID, new_steps
    from integrated_official_examples import uses_native_tools, prepare_native_tools_project

    if example_id not in BY_ID:
        raise ValueError('unknown example id: ' + str(example_id))
    meta = BY_ID[example_id]
    if meta.get('execution_mode') == 'high_order':
        from lammps_high_order_examples import run_plan
        return run_plan({'route': example_id, 'steps': {}}, project)
    if meta.get('execution_mode') == 'molsim':
        from lammps_molsim_examples import run_plan
        return run_plan({'route': example_id, 'steps': {}}, project)
    if meta.get('execution_mode') == 'lammps_classic':
        from lammps_classic_examples import build
        return build(example_id, project, engine=engine)
    if meta.get('library_only'):
        status = meta.get('catalog_status')
        report = {
            'success': False,
            'built': False,
            'model': example_id,
            'catalog_status': status,
            'route': 'library_only',
            'source_url': meta.get('source_url'),
            'links_model': meta.get('links_model'),
            'message': meta.get('summary'),
            'atom_count': None,
        }
        project = Path(project)
        project.mkdir(parents=True, exist_ok=True)
        (project / 'cli-execution.json').write_text(
            json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8'
        )
        return report
    if uses_native_tools(example_id):
        prepare_native_tools_project(example_id, project)
        report = run_tools(project)
        report['route'] = 'tools'
        report['model'] = example_id
        report['official_example'] = True
        report['preferred_engine'] = BY_ID[example_id].get('preferred_engine')
        (Path(project) / 'cli-execution.json').write_text(
            json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8'
        )
        return report
    steps = new_steps(example_id)
    plan = {
        'route': example_id,
        'summary': BY_ID[example_id].get('title') or example_id,
        'steps': {s['key']: dict(s['params']) for s in steps},
        'decomposition': [],
        'assumptions': [],
        'questions': [],
    }
    return run_recipe(plan, project, engine=engine)
def execute_plan(plan_record, project, engine=None):
    """Execute an ai-plan.json style record or a bare plan dict."""
    project = Path(project)
    if "plan" in plan_record and isinstance(plan_record["plan"], dict):
        plan = plan_record["plan"]
    else:
        plan = plan_record
    questions = plan.get("questions") or []
    if questions:
        raise ValueError("方案仍有待补充问题，不能执行：\n- " + "\n- ".join(questions))
    route = plan.get("route")
    if route == "tools":
        return run_tools(project)
    if route == "commands":
        return run_commands(plan, project, engine=engine)
    from model_recipes import BY_ID

    if route in BY_ID:
        return run_recipe(plan, project, engine=engine)
    raise ValueError("命令行暂不支持该建模路线：" + str(route))
