"""Select a concrete local example, fill parameters, validate, then execute its tested stages."""
import json,sys,requests,re
from pathlib import Path
from model_recipes import BY_ID,new_steps
from example_frameworks import search as search_frameworks
from ai_planner import chat as model_chat,schema_for,knowledge,normalize_inactive,validate_plan,validate_request
from ollama_service import tags
from local_models import require_model

def chat(model,messages,schema,session,**kwargs):
    try:return model_chat(model,messages,schema,session,**kwargs)
    except ValueError as e:
        if '截断' not in str(e):raise
        # One bounded retry; preserve request, shorten prose, increase output budget.
        options=dict(kwargs);options['max_tokens']=min(5000,options.get('max_tokens',2500)*2)
        return model_chat(model,messages+[{'role':'user','content':'上次输出长度超限。只给紧凑JSON，理由一句话，不重复历史，不输出思考过程。'}],schema,session,**options)

POLICY='''你是ASC（Atomistic Structure Construction）的建模助手，依照实例使用 Atomsk。若任务已检索到例子建模框架，必须沿用其结构步骤与工具分工，不得绕开例子另起一套。未指定的临界尺寸（直径/半径/长度/晶粒数/盒长/空位个数等）必须写入 questions 追问，不得用例子默认值冒充用户尺寸；仅当用户明确说按例子/教程默认，或非临界项（导出格式等）时才可写入 assumptions 采用默认。明确给定的要求必须保留。根据材料采用合理的晶格类型和晶格常数，声明示例近似值，不能声称已做能量弛豫。仅输出可由例子真实实现的几何模型。普通缺省参数不得放 questions；只有例子不能表达核心结构或明确要求互相矛盾时才报告具体限制。后续修改沿用 previous_plan 中未要求改变的参数。输出 steps 的参数，不输出任意代码。'''

def generate(task,project):
    model=task.get('model') or '';s=requests.Session();s.trust_env=False
    model=require_model(tags(s,model),model)
    hits=search_frameworks(task.get('query') or '')
    if hits:
        menu=[{'id':h['id'],'title':h['title'],'summary':h.get('summary') or '','score':h.get('score'),'stage_keys':h.get('stage_keys')} for h in hits]
        (project/'example-framework-search.json').write_text(json.dumps({'hits':menu,'source':'example_planner'},ensure_ascii=False,indent=2),encoding='utf-8')
    else:
        menu=[{'id':k,'title':v['title'],'summary':v['summary']} for k,v in BY_ID.items()]
    route_enum=[h['id'] for h in hits] if hits else list(BY_ID)
    schema={'type':'object','properties':{'route':{'type':'string','enum':route_enum},'reason':{'type':'string','maxLength':100}},'required':['route','reason'],'additionalProperties':False}
    context={k:task.get(k) for k in ['query','previous_plan','execution_feedback','task_state','modeling_methods']}
    if context.get('previous_plan'):context['previous_plan']={k:v for k,v in context['previous_plan'].items() if k not in ['summary','decomposition','assumptions']}
    print('本地模型正在匹配最接近的实例…',flush=True)
    selected=chat(model,[{'role':'system','content':POLICY+'从 examples 中选择最接近的现成实例，优先专用例子，组合结构才选择 five_step。'},{'role':'user','content':json.dumps({'context':context,'examples':menu},ensure_ascii=False)}],schema,s,max_tokens=900)
    route=selected['route'];defaults={x['key']:x['params'] for x in new_steps(route)};docs=knowledge(route)
    (project/'ai-example.json').write_text(json.dumps({'selection':selected,'defaults':defaults,'sources':docs},ensure_ascii=False,indent=2),encoding='utf-8')
    from repair_knowledge import POLICY as REPAIR_POLICY,diagnosis
    messages=[{'role':'system','content':POLICY+'\n'+REPAIR_POLICY},{'role':'user','content':json.dumps({'context':context,'selected_example':BY_ID[route],'defaults':defaults,'manual':docs},ensure_ascii=False)}]
    for attempt in range(2):
        print('将需求代入实例参数，未指定项沿用实例…',flush=True)
        try:
            plan=chat(model,messages,schema_for(route,task['query']),s,max_tokens=3500 if not attempt else 4500);plan['route']=route
            (project/f'example-response-{attempt}.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf-8')
            removed=normalize_inactive(plan)
            (project/f'example-normalization-{attempt}.json').write_text(json.dumps({'inactive_fields_removed':removed},ensure_ascii=False),encoding='utf-8')
            plan['questions']=[q for q in plan['questions'] if not re.fullmatch(r'\s*(?:无|没有|无需补充|无待补充问题|none|n/a)(?:[（(][^？?()（）]*[)）])?[。.!！]?\s*',q,re.I)]
            validate_request(task['query'],plan);validate_plan(plan)
            if plan['questions']:raise ValueError('请自行采用默认参数完成；仅确实无法表达核心结构才报告失败：'+'；'.join(plan['questions']))
            break
        except (ValueError,KeyError,TypeError) as e:
            report=diagnosis(locals().get('plan',{'route':route}),e)
            (project/f'example-repair-{attempt}.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
            if attempt:raise
            messages.extend([{'role':'assistant','content':json.dumps(locals().get('plan',{}),ensure_ascii=False)},{'role':'user','content':'按诊断修复且不改变原要求：'+json.dumps(report,ensure_ascii=False)}])
    plan['summary']='参考实例：'+BY_ID[route]['title']+'。'+selected['reason']+'\n'+plan['summary']
    result={'plan':plan,'model':model,'status':'ready','example':selected}
    (project/'ai-plan.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    return result

if __name__=='__main__':
    try:generate(json.loads(Path(sys.argv[1]).read_text(encoding='utf-8')),Path(sys.argv[1]).parent)
    except Exception as e:print('ERROR: '+str(e),flush=True);sys.exit(1)
