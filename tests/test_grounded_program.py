import json,unittest,tempfile
from pathlib import Path
from unittest.mock import patch
import numpy as np
from grounded_program import compile_program
from task_dispatcher import generate
from task_understanding import discussion_only
from structure_state import load
from tool_worker import execute
from paths import ENGINE
from component_planner import normalize
from requirement_contract import match

META={'components':[dict(id='component_1',elements=['Cu'])],'next_component':2,'object_registry':{'base':['component_1']}}
CU='请用 ASE 创建一个 6×5×4 的 FCC 铜晶体，命名为 base，晶格常数 3.615 Å，非周期，导出 XYZ。'
CERAMIC='请在Cu基体中植入一个半径 8 Å 的 TiB2 陶瓷纳米颗粒，然后插入一条刃型位错，基体边长 80 Å，沿 x 正方向偏移 18 Å，导出 XYZ 和 LAMMPS atomic data。'
class Programs(unittest.TestCase):
    def test_full_consumption(self):
        for text in ['创建一个 Cu 晶体。再插入螺型位错。','不要创建铜球','请创建铜球，只分析','请创建铜球，导出 CIF','请创建多晶铜球','添加两个金球','创建非周期铜球，晶向沿[111]','创建一个直径 1 nm 的 Au 球，添加一层氧化物']:
            self.assertIsNone(compile_program(text,{}),text)
    def test_discussion(self):
        self.assertTrue(discussion_only('请创建铜晶体，先不要执行'))
        self.assertFalse(discussion_only('请创建铜晶体，不要执行能量弛豫。不要生成空位'))
    def test_solid(self):
        ops=compile_program(CU,{})[0]['operations']
        self.assertEqual(ops[0],dict(op='ase_crystal',name='base',target='new',params=dict(element='Cu',lattice='fcc',a=3.615,repeat=[6,5,4],periodic=False)))
        self.assertEqual(ops[-1]['params']['format'],'xyz')
    def test_typed_inclusion(self):
        p=compile_program(CERAMIC,{})[0]['operations']
        self.assertEqual(p[0]['params'],dict(box_size=80,particle_radius=8,offset_x=18))
        for old,new in [('刃型','螺型'),('TiB2','TiC'),('x 正方向','y 正方向'),('一条','两条')]:
            self.assertIsNone(compile_program(CERAMIC.replace(old,new),{}))
    def test_two_edits_need_two_steps(self):
        plan,req,_=compile_program('沿 x 轴平移 2 Å。沿 x 轴平移 2 Å。',META)
        self.assertEqual([i for _,i in match(req,plan,{})],[0,1])
        plan['operations'].pop()
        with self.assertRaises(ValueError):match(req,plan,{})
    def test_named_add(self):
        ops=compile_program('在 base 下面 1 nm 的地方建一个直径为 5 Å 的 Cu 球。',META)[0]['operations']
        self.assertEqual(ops[1]['params']['radius'],2.5)
        self.assertEqual(ops[2]['params'],dict(axis='z',side=-1,gap=10,reference='component_1'))
    def test_component_identity(self):
        import copy
        initial=dict(name='tube',state='new',material='C',features=[],source_indices=[0])
        edited=dict(initial,name='shifted',existing_ref='tube',source_indices=[1])
        sample=dict(components=[initial,edited],interfaces=[dict(target='shifted',reference='tube',source_indices=[1])])
        for text,count in [('将 tube 平移 3 Å',1),('复制 tube 再平移 3 Å',2)]:
            b=normalize(copy.deepcopy(sample),['创建碳管',text])
            self.assertEqual(len(b['components']),count)
            if count==1:self.assertFalse(b['interfaces'])
    def test_offline_and_growth(self):
        self.check_offline_growth('ASE')

    def test_atomsk_selection(self):
        plan=compile_program('使用 Atomsk 创建 FCC Ni，重复 3×3×3。',{})[0]
        self.assertEqual(plan['operations'][0]['op'],'atomsk_bulk')

    @unittest.skipUnless(ENGINE.is_file(), 'Optional Atomsk executable is not installed')
    def test_atomsk_offline_and_growth(self):
        self.check_offline_growth('Atomsk')

    def check_offline_growth(self,engine):
        with tempfile.TemporaryDirectory() as d,patch('task_dispatcher.tags',side_effect=ValueError('offline')):
            p=Path(d);task=dict(query=f'使用 {engine} 创建 FCC Ni，重复 3×3×3。沿 z 轴平移 30 Å。导出 XYZ 和 LAMMPS atomic data。')
            result=generate(task,p)
            self.assertEqual(result['task_state']['fallback'],'offline')
            execute(p);g,meta=load(p);self.assertEqual(len(g['ids']),108)
            self.assertTrue(np.all(g['positions'].max(0)<g['cell'][:,3]+np.diag(g['cell'][:,:3])))
            self.assertTrue(json.loads((p/'model-result-audit.json').read_text())['passed'])
    def test_no_implicit_start_over(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaisesRegex(ValueError,'完整性检查'):
                generate(dict(query='在 base 上方添加金球',previous_project=d),Path(d))
    def test_label_refresh_after_substitution(self):
        from structure_state import commit
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);(p/'file').write_text('sample')
            (p/'object-registry.json').write_text(json.dumps({'bead':['component_1'],'Au':['component_1'],'gone':['component_2']}))
            meta=commit(p,'file',dict(positions=np.zeros((1,3)),cell=np.eye(3,4),species=np.array(['Ni']),pbc=np.zeros(3,bool),ids=np.array([1]),components=np.array(['component_1'])))
            self.assertEqual(set(meta['object_registry']),{'bead','Ni','component_1'})

if __name__=='__main__':unittest.main()
