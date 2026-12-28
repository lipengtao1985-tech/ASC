# -*- coding: utf-8 -*-
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'app'))

from mixed_tool_workflow import compile_mixed_tools
from tool_planner import validate
from material_operations import ENGINES


MIXED = (
    '请混合调用工具创建一个新模型：先用pymatgen建立Cu(001)基底与Ni(001)薄膜的共格界面，'
    '两个部分各厚8Å，界面间距2Å，应变不超过5%，整体非周期；用atomman在Ni薄膜中心附近生成一个空位，'
    '其他原子保持；再用Atomsk建立2x2x2晶胞的Al块体，放在整个界面上方5Å处；用ASE将铝块沿X方向平移2Å；'
    '最后用LAMMPS对全部原子的z坐标施加沿x变化的正弦位移，振幅0.2Å，波长20Å。不要弛豫。'
)


def test_mixed_named_tools_compile_with_no_relax():
    compiled = compile_mixed_tools(MIXED)
    assert compiled is not None
    plan, requirements, repairs = compiled
    assert repairs == []
    validate(plan)
    ops = [o['op'] for o in plan['operations']]
    assert ops == ['pmg_interface', 'am_vacancy', 'atomsk_bulk', 'translate', 'wave']
    iface = plan['operations'][0]
    assert iface['params']['gap'] == 2.0
    assert 'vacuum' not in iface['params']
    assert iface['params']['thickness'] == 8.0
    assert iface['params']['film_thickness'] == 8.0
    assert iface['params']['max_strain'] == 0.05
    bulk = plan['operations'][2]
    assert bulk['params']['gap'] == 5.0
    assert bulk['params']['axis'] == 'z'
    assert bulk['params']['side'] == 1
    assert bulk['params']['repeat'] == [2, 2, 2]
    tr = plan['operations'][3]
    assert tr['params']['vector'] == [2.0, 0.0, 0.0]
    wave = plan['operations'][4]
    assert wave['params']['amplitude'] == 0.2
    assert wave['params']['wavelength'] == 20.0
    assert 'relax' not in ops


def test_mixed_without_no_relax_still_compiles():
    query = MIXED.replace('不要弛豫。', '')
    compiled = compile_mixed_tools(query)
    assert compiled is not None
    plan, _, _ = compiled
    validate(plan)
    assert [o['op'] for o in plan['operations']][-1] == 'wave'


def test_engine_labels_are_real_software():
    compiled = compile_mixed_tools(MIXED)
    plan, _, _ = compiled
    engines = [ENGINES.get(o['op'], 'LAMMPS' if o['op'] in ['wave', 'relax'] else 'ASE') for o in plan['operations']]
    assert 'literal-compiler' not in engines
    assert engines[0] == 'pymatgen'
    assert engines[1] == 'atomman'
    assert engines[2] == 'Atomsk'
    assert engines[3] == 'ASE'
    assert engines[4] == 'LAMMPS'



BULK_DISL = (
    '请混合调用工具创建一个新模型：先用pymatgen建立Cu晶体，晶格重复2×2×2，非周期；'
    '再用atomman建立Al刃型位错，尺寸20×40×40Å；'
    '再用Atomsk建立2x2x2晶胞的Ni块体，放在上方5Å处；'
    '用ASE将镍块沿X方向平移1Å；'
    '最后用LAMMPS对全部原子的z坐标施加沿x变化的正弦位移，振幅0.1Å，波长15Å。不要弛豫。'
)


def test_mixed_bulk_and_dislocation_same_task():
    compiled = compile_mixed_tools(BULK_DISL)
    assert compiled is not None
    plan, requirements, repairs = compiled
    assert repairs == []
    validate(plan)
    ops = [o['op'] for o in plan['operations']]
    assert ops == ['pmg_bulk', 'am_dislocation', 'atomsk_bulk', 'translate', 'wave']
    bulk = plan['operations'][0]
    assert bulk['params']['material'] == 'Cu'
    assert bulk['params']['repeat'] == [2, 2, 2]
    assert bulk['params']['periodic'] is False
    disl = plan['operations'][1]
    assert disl['params']['material'] == 'Al'
    assert disl['params']['character'] == 'edge'
    assert disl['params']['size'] == [20.0, 40.0, 40.0]
    ni = plan['operations'][2]
    assert ni['params']['material'] == 'Ni'
    assert ni['params']['repeat'] == [2, 2, 2]
    assert ni['params']['gap'] == 5.0
    engines = [ENGINES.get(o['op'], 'LAMMPS' if o['op'] in ['wave', 'relax'] else 'ASE') for o in plan['operations']]
    assert engines == ['pymatgen', 'atomman', 'Atomsk', 'ASE', 'LAMMPS']

def load_tests(loader, tests, pattern):
    import sys
    from unittest_compat import function_suite
    tests.addTests(function_suite(sys.modules[__name__]))
    return tests
