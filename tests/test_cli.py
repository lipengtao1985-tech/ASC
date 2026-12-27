# -*- coding: utf-8 -*-
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))
sys.path.insert(0, str(ROOT))

from cli import build_parser, plan_and_maybe_run, _read_query
from headless_runner import expand_options
from example_frameworks import compile_from_frameworks
from clarification_gates import underspecified_nanowire_error


def test_parser_accepts_query_and_flags():
    args = build_parser().parse_args(["copper nanowire", "--plan-only", "--json"])
    assert "nanowire" in args.query
    assert args.plan_only and args.json


def test_read_query_from_file(tmp_path):
    path = tmp_path / "req.txt"
    path.write_text("铜纳米线 直径10Å 长度40Å", encoding="utf-8")

    class A:
        pass

    a = A()
    a.file = str(path)
    a.query = None
    assert "直径" in _read_query(a)


def test_underspecified_nanowire_gate():
    msg = underspecified_nanowire_error("铜纳米线")
    assert msg is not None
    assert ("直径" in msg) or ("半径" in msg)


def test_plan_only_sized_nanowire(tmp_path):
    project = tmp_path / "proj"
    project.mkdir()
    summary = plan_and_maybe_run("铜纳米线 直径10Å 长度40Å", project, plan_only=True)
    assert summary["success"] is True
    assert summary["status"] == "planned"
    assert summary["route"] in {"wire", "tools", "commands"}
    assert (project / "ai-plan.json").is_file()


def test_missing_size_exits_needs_input(tmp_path):
    project = tmp_path / "proj2"
    project.mkdir()
    summary = plan_and_maybe_run("铜纳米线", project, plan_only=False)
    assert summary["success"] is False
    assert summary["status"] == "needs_input"
    assert summary["exit_code"] == 2
    err = summary.get("error") or ""
    joined = err + " " + " ".join(summary.get("questions") or [])
    assert ("直径" in joined) or ("半径" in joined) or ("长度" in joined)


def test_compose_plan_is_commands_route():
    result = compile_from_frameworks("先建铜刃型位错再裁成半径8Å长度30Å纳米线 扩胞5×5×5")
    assert result["plan"]["route"] == "commands"
    assert result["plan"]["commands"]
    assert not result["plan"]["questions"]


def test_expand_options_passthrough(tmp_path):
    args = expand_options(tmp_path, [], ["--create", "fcc", "3.615", "Cu", "a.cfg"])
    assert args[0] == "--create"

def load_tests(loader, tests, pattern):
    import sys
    from unittest_compat import function_suite
    tests.addTests(function_suite(sys.modules[__name__]))
    return tests
