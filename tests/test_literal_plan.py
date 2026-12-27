# -*- coding: utf-8 -*-
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'app'))

from literal_requirements import compile_literals, compile_literal_plan
from tool_planner import validate


def test_hollow_gold_sphere_literal_plan():
    query = (
        '请新建一个空心金纳米球。先创建名称gold_shell的Au FCC晶体，晶格常数4.078 Å，'
        '重复8×8×8个常规晶胞，非周期。以[15,15,15] Å为共同球心，先保留半径12 Å球内原子，'
        '再删除半径6 Å球内原子。只保留金壳。导出XYZ和LAMMPS data并显示。不做弛豫。'
    )
    reqs = compile_literals(query)
    ops = [r for r in reqs if r['kind'] == 'operation']
    assert any(r['op'] == 'ase_crystal' and r.get('name') == 'gold_shell' for r in ops)
    crops = [r for r in ops if r['op'] == 'crop_region']
    assert len(crops) >= 2
    assert {c['params']['radius'] for c in crops} >= {12.0, 6.0}
    assert any(c['params']['keep'] == 'inside' for c in crops)
    assert any(c['params']['keep'] == 'outside' for c in crops)
    compiled = compile_literal_plan(query)
    assert compiled is not None
    plan, requirements, repairs = compiled
    assert repairs == []
    validate(plan)
    assert [o['op'] for o in plan['operations']].count('crop_region') >= 2
    assert any(o['op'] == 'export' and o['params']['format'] == 'xyz' for o in plan['operations'])
    assert any(o['op'] == 'export' and o['params']['format'] == 'lammps-data' for o in plan['operations'])


def test_literal_plan_rejects_incomplete_construction():
    query = '请创建一个铜基体，再把一个尚未说明形状的颗粒嵌进去并导出XYZ。'
    assert compile_literal_plan(query) is None


def test_simple_named_crystal_literals():
    query = '创建名称matrix的Cu FCC晶体，晶格常数3.615 Å，重复4×4×4个常规晶胞，非周期。导出XYZ。'
    compiled = compile_literal_plan(query)
    assert compiled is not None
    plan, _, _ = compiled
    validate(plan)
    assert plan['operations'][0]['op'] == 'ase_crystal'
    assert plan['operations'][0].get('name') == 'matrix'

def test_positive_relax_is_compiled():
    query = '创建名称matrix的Cu FCC晶体，晶格常数3.615 Å，重复4×4×4个常规晶胞，非周期。然后对整个结构做能量最小化弛豫。导出XYZ。'
    compiled = compile_literal_plan(query)
    assert compiled is not None
    plan, requirements, _ = compiled
    validate(plan)
    assert [o['op'] for o in plan['operations']] == ['ase_crystal', 'relax', 'export']
    assert not any(r.get('origin') == 'unmapped_literal' and '弛豫' in (r.get('quote') or '') for r in requirements)


def test_negative_relax_remains_soft():
    query = '创建名称matrix的Cu FCC晶体，晶格常数3.615 Å，重复4×4×4个常规晶胞，非周期。导出XYZ。不做弛豫。'
    compiled = compile_literal_plan(query)
    assert compiled is not None
    plan, _, _ = compiled
    validate(plan)
    assert 'relax' not in [o['op'] for o in plan['operations']]

def load_tests(loader, tests, pattern):
    import sys
    from unittest_compat import function_suite
    tests.addTests(function_suite(sys.modules[__name__]))
    return tests
