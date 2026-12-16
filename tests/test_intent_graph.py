import copy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from intent_graph import validate_graph, IntentError, compile_intent, graph_schema

META={'components':[],'next_component':1,'object_registry':{}}

def example():
    clauses=['一、测试对象 specimen', '使用 ASE 创建 FCC Ni 晶体，晶格常数 3.52 Å，重复 6×6×2', '记录裁剪前中心，以下裁剪共用同一中心', '保留距 z 轴不超过 8 Å 的原子', '删除距同一 z 轴不超过 4 Å 的原子', '导出 XYZ', '检查原子数']
    actions=[dict(op='ase_crystal',target='new',name='specimen',params={'element':'Ni','lattice':'fcc','a':3.52,'repeat':[6,6,2]},source_indices=[0,1]),dict(op='crop_region',target='specimen',params={'shape':'cylinder','axis':'z','keep':'inside','radius':8,'center_from_step':0},source_indices=[2,3]),dict(op='crop_region',target='specimen',params={'shape':'cylinder','axis':'z','keep':'outside','radius':4,'center_from_step':0},source_indices=[2,4]),dict(op='export',target='all',params={'format':'xyz'},source_indices=[5])]
    graph={'summary':'镍环','actions':actions,'clauses':[{'source_index':i,'role':'context' if i in (0,2) else 'check' if i==6 else 'action'} for i in range(len(clauses))],'unsupported':[]}
    return clauses,graph

class IntentGraphTest(unittest.TestCase):
    def test_preservation_clause_can_also_request_an_edit(self):
        from intent_graph import imperative,demanded_families
        text='保留现有 tube 的所有碳原子，只将 tube 沿 y 轴平移 -3 Å'
        self.assertTrue(imperative(text));self.assertIn({'translate'},demanded_families(text))
        self.assertFalse(imperative('保留已经挖孔的硅基底，不重新生成或覆盖它'))
    def test_general_named_geometry_and_source_contract(self):
        clauses,graph=example();plan,req,_=validate_graph(graph,clauses,META)
        self.assertEqual(len(plan['operations']),4)
        self.assertEqual(req[1]['evidence_indices'],[2,3])
        self.assertEqual(plan['operations'][2]['params']['center_from_step'],0)

    def test_cannot_hide_creation_as_check_or_drop_clause(self):
        clauses,graph=example();graph['clauses'][1]['role']='check'
        with self.assertRaisesRegex(IntentError,'明确的建模动作'):validate_graph(graph,clauses,META)
        graph['clauses'].pop()
        with self.assertRaisesRegex(IntentError,'覆盖不完整'):validate_graph(graph,clauses,META)

    def test_wrong_vacancy_and_guessed_numeric_rejected(self):
        clauses,graph=example();graph['actions'][0].update(op='am_vacancy',target='specimen',params={})
        with self.assertRaisesRegex(IntentError,'缺少对应动作|空位操作'):validate_graph(graph,clauses,META)
        clauses,graph=example();graph['actions'][1]['params']['radius']=9
        with self.assertRaisesRegex(IntentError,'数值来源'):validate_graph(graph,clauses,META)

    def test_center_and_dependencies_checked(self):
        clauses,graph=example();graph['actions'][1]['params']['center_from_step']=2
        with self.assertRaisesRegex(IntentError,'固定中心'):validate_graph(graph,clauses,META)
        clauses,graph=example();graph['actions'][1]['target']='not_created'
        with self.assertRaisesRegex(ValueError,'对象名称不存在'):validate_graph(graph,clauses,META)

    def test_citing_crop_on_creator_cannot_replace_crop(self):
        clauses,graph=example();graph['actions'][0]['source_indices'].extend([2,3]);graph['actions'].pop(1)
        with self.assertRaisesRegex(IntentError,'缺少对应动作'):validate_graph(graph,clauses,META)

    def test_context_cannot_become_extra_operation(self):
        clauses,graph=example();graph['actions'].append(dict(op='translate',target='specimen',params={'vector':[0,0,0]},source_indices=[2]))
        with self.assertRaisesRegex(IntentError,'操作必须引用'):validate_graph(graph,clauses,META)

    def test_capabilities_include_default_constructor(self):
        schema=graph_schema('请创建铜纳米球，参数默认',['请创建铜纳米球，参数默认'])
        names=[x['properties']['op']['const'] for x in schema['properties']['actions']['items']['oneOf']]
        self.assertIn('atomsk_bulk',names);self.assertIn('crop_region',names)

    def test_single_object_export_scope_matches_contract(self):
        from model_objects import resolve
        from requirement_contract import match
        clauses,graph=example();graph['actions'][-1]['target']='specimen'
        plan,requirements,_=validate_graph(graph,clauses,META)
        resolved,registry=resolve(plan,META)
        self.assertEqual(plan['operations'][-1]['target'],'all')
        self.assertTrue(match(requirements,resolved,registry))

    def test_retry_receives_failed_graph_and_error(self):
        clauses,good=example();bad=copy.deepcopy(good);bad['actions'][1]['params']['radius']=9
        seen=[]
        def chat(*args,**kwargs):
            seen.append(copy.deepcopy(args[1]));return bad if len(seen)==1 else good
        blueprint={'components':[{'name':'specimen','state':'new','existing_ref':'','material':'Ni','source_indices':[1],'construction_order':[],'shape':'镍环','features':[],'example_candidates':[]}],'interfaces':[],'preservation':[]}
        with tempfile.TemporaryDirectory() as d,patch('component_planner.prepare',return_value=blueprint),patch('intent_slots.generate_graph',side_effect=chat):
            result=compile_intent({'query':'。'.join(clauses)},'gpt-oss:20b',object(),Path(d),META)
            self.assertEqual(len(result[0]['operations']),4)
            self.assertEqual(len(seen),2)
            self.assertTrue(any(x['role']=='assistant' and '9' in x['content'] for x in seen[1]))
            self.assertIn('数值来源',seen[1][-1]['content'])
            self.assertTrue((Path(d)/'intent-graph.json').exists())

if __name__=='__main__':unittest.main()
