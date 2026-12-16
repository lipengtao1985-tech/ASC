import unittest,tempfile
from component_planner import validate,bind_routes,normalize
class Components(unittest.TestCase):
 def test_local_rotation_not_an_interface_and_literal_placement_direction(self):
  b={'components':[{'name':'a','features':[]},{'name':'b','features':[]}],'interfaces':[{'target':'a','reference':'a','method':'rotate','source_indices':[0]},{'target':'a','reference':'b','method':'place','source_indices':[1]}]}
  normalize(b,['仅将 a 绕自身中心旋转30度','将 b 放到 a 的 +x 侧'])
  self.assertEqual(len(b['interfaces']),1);self.assertEqual(b['interfaces'][0]['target'],'b')
  self.assertEqual(b['components'][0]['features'][0]['source_indices'],[0])
 def blueprint(self):return {'components':[{'name':'shell','state':'new','existing_ref':'','material':'Ni','shape':'球壳','features':[{'goal':'内腔','source_indices':[2]}],'example_candidates':[]}],'interfaces':[],'preservation':[]}
 def test_existing_must_refer_to_real_scene(self):
  b=self.blueprint();b['components'][0].update(state='existing',existing_ref='unknown')
  with self.assertRaisesRegex(ValueError,'不存在'):validate(b,{'components':[]})
 def test_missing_local_feature_blocks_component_completion(self):
  b=self.blueprint();g={'actions':[{'op':'ase_crystal','name':'shell','target':'new','source_indices':[0],'params':{}}]}
  with tempfile.TemporaryDirectory() as d:
   with self.assertRaisesRegex(ValueError,'局部特征'):bind_routes(g,b,d)
   g['actions'].append({'op':'crop_region','target':'shell','source_indices':[2],'params':{}})
   r=bind_routes(g,b,d);self.assertEqual(r['components'][0]['steps'],[0,1])
 def test_unknown_relation_and_duplicate_names_rejected(self):
  b=self.blueprint();b['interfaces']=[{'target':'shell','reference':'missing'}]
  with self.assertRaisesRegex(ValueError,'未知组件'):validate(b,{})
  b=self.blueprint();b['components'].append(dict(b['components'][0]))
  with self.assertRaisesRegex(ValueError,'唯一'):validate(b,{})
if __name__=='__main__':unittest.main()
