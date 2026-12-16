import copy,json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from dialogue_state import collect,filter_questions,restore_methods,resolved_text,validate_confirmed
from requirement_planner import analyze

class DialogueTests(unittest.TestCase):
    def setUp(self):
        from requirement_planner import STAGES
        self.task=dict(query='钙钛矿基体的模拟盒尺寸采用默认值，铜纳米颗粒的晶格取向相对于 SrTiO3 基体无特定要求',
                       conversation=[dict(role='user',content='iface_1：保留间隙')])
        self.analysis=dict(
            requirements=[dict(id=i,text=t) for i,t in [('r1','建立钙钛矿基体'),('r2','生成铜颗粒')]],
            components=[dict(id=i,title=t,requirement_ids=[r],five_steps=dict(STAGES))
                        for i,t,r in [('c1','SrTiO3','r1'),('c2','Cu','r2')]],
            assembly_required=True,assembly_goal='将铜球放在基体上',
            interfaces=[dict(id='iface_1',title='SrTiO3/Cu',participants=['c1','c2'],
                             options={k:dict(title=v,method=v,tradeoff='几何示例') for k,v in zip('ABC',['保留间隙','配准','清理重叠'])})],
            questions=['模拟盒尺寸是多少？','晶向是否有要求？','选择界面 A/B/C？'])

    def test_real_repeated_reply(self):
        with tempfile.TemporaryDirectory() as d, patch('ai_planner.chat',return_value=copy.deepcopy(self.analysis)) as chat:
            result=analyze(self.task,{},'qwen3.5:9b',None,Path(d))
            self.assertEqual(result['analysis']['questions'],[])
            self.assertEqual(result['accepted']['iface_1']['choice'],'A')
            self.assertEqual(result['confirmed_constraints']['box']['value_A'],[60,60,60])
            self.assertIn('60×60×60',chat.call_args.args[1][0]['content'])
            self.assertEqual(chat.call_count,1)

    def test_persist_without_chat_history(self):
        state=collect(self.task)
        later=collect({'query':'继续','confirmed_constraints':state})
        self.assertEqual(later,state)
        self.assertEqual(filter_questions(self.analysis['questions'],later,True),[])

    def test_user_revision_wins(self):
        state=collect({'query':'模拟盒尺寸改为 8x7x6 nm，铜晶向必须改为 [111]','confirmed_constraints':collect(self.task)})
        self.assertEqual(state['box']['value_A'],[80,70,60])
        self.assertNotIn('orientation',state)

    def test_new_questions_still_visible(self):
        q=['铜半径是多少？','盒尺寸是否为60，去重阈值是多少？']
        self.assertEqual(filter_questions(q,collect(self.task),True),q)

    def test_changed_method_not_silently_accepted(self):
        a=copy.deepcopy(self.analysis)
        a['interfaces'][0]['options']['A']['method']='另一种未选择的界面方法'
        self.assertEqual(restore_methods(a,{},collect(self.task)),{})

    def test_real_qwen_compound_question(self):
        q=['钙钛矿基体的模拟盒尺寸已确认为默认值（60×60×60 Å），铜颗粒半径为 1nm，晶向无特定要求，但需从界面方案 A/B/C 中选择一个具体执行策略。']
        self.assertEqual(filter_questions(q,collect(self.task),True),[])
        self.assertEqual(filter_questions(q,collect(self.task),False),q)

    def test_generated_box_must_match_answer(self):
        plan={'files':[{'name':'nodes.txt','text':'box 60 60 60\nrandom 8'}], 'commands':[{'argv':['--polycrystal','seed.cfg','nodes.txt','final.cfg']}]}
        validate_confirmed(plan,collect(self.task))
        plan['files'][0]['text']='box 30 30 30\nrandom 8'
        with self.assertRaises(ValueError):validate_confirmed(plan,collect(self.task))

if __name__=='__main__':unittest.main()
