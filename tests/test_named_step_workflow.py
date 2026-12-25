# -*- coding: utf-8 -*-
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'app'))

from named_step_workflow import compile_named_steps
from clarification_gates import underspecified_nanowire_error, underspecified_monopoly_error
from mixed_tool_workflow import compile_mixed_tools
from tool_planner import validate

COMPLEX = (
    Path(r'C:/Users/hp/Documents/ASC/grok-modeling-test/20261127_225316_834954.txt')
    .read_text(encoding='utf-8').strip()
)
SRTIO3 = (
    Path(r'C:/Users/hp/Documents/ASC/grok-modeling-test/20261128_192248_217397.txt')
    .read_text(encoding='utf-8').strip()
)
MIXED = (
    Path(r'C:/Users/hp/Documents/ASC/grok-modeling-test/20261126_172806_598101.txt')
    .read_text(encoding='utf-8').strip()
)


def test_complex_named_steps_include_wave_and_crop():
    compiled = compile_named_steps(COMPLEX)
    assert compiled is not None
    plan, requirements, repairs = compiled
    assert repairs == []
    validate(plan)
    ops = [o['op'] for o in plan['operations']]
    assert ops[0] == 'pmg_interface'
    assert 'crop_region' in ops
    assert 'wave' in ops
    assert ops.count('atomsk_bulk') == 2
    assert plan['operations'][0]['params']['repeat'] == [24, 24, 1]
    assert plan['operations'][0]['params']['thickness'] == 18.0
    wave = next(o for o in plan['operations'] if o['op'] == 'wave')
    assert wave['params']['amplitude'] == 1.2
    assert wave['params']['wavelength'] == 60.0


def test_srtio3_au_named_steps():
    compiled = compile_named_steps(SRTIO3)
    assert compiled is not None
    plan, _, _ = compiled
    validate(plan)
    ops = [o['op'] for o in plan['operations']]
    assert ops[0] == 'pmg_slab'
    assert plan['operations'][0]['params']['material'] == 'SrTiO3'
    assert plan['operations'][0]['params']['vacuum'] == 15.0
    assert 'rotate' in ops and 'translate' in ops and 'am_vacancy' in ops and 'wave' in ops
    wave = next(o for o in plan['operations'] if o['op'] == 'wave')
    assert wave['params'] == {'amplitude': 0.5, 'wavelength': 40.0}


def test_short_mixed_still_uses_mixed_compiler_not_named():
    assert compile_mixed_tools(MIXED) is not None
    assert compile_named_steps(MIXED) is None


def test_vague_nanowire_asks_for_sizes():
    msg = underspecified_nanowire_error('帮我做一个铜纳米线模型，要尽量合理')
    assert msg is not None
    assert '直径' in msg and '长度' in msg
    assert underspecified_nanowire_error('创建铜纳米线，直径5Å，长度40Å') is None


def test_pt_nanopoly_without_box_asks():
    msg = underspecified_monopoly_error('请帮我构建Pt元素的纳米多晶体')
    assert msg is not None
    assert '模拟盒' in msg and '晶粒数' in msg
    assert underspecified_monopoly_error('请帮我构建Pt纳米多晶体，模拟盒60×60×60Å，8个晶粒') is None
