import json,sys,requests,re
from pathlib import Path
from ollama_service import tags
from local_models import require_model
from task_understanding import interpret

def generate(task,project):
    project=Path(project)
    if not isinstance(task.get('query'),str) or not 0<len(task['query'].strip())<=6000:
        raise ValueError('需求长度应为 1—6000 字符')
    from cube_3nm_recipe import COMMAND, LEGACY_COMMAND, PARAMETER_COMMAND, OPERATION, checked_params, SHAPE_COMMANDS
    query_text = task['query'].replace('\r\n', '\n').replace('\r', '\n').strip()
    heading, _, payload = query_text.partition('\n')
    heading = heading.strip()
    payload = payload.strip()
    if heading in {COMMAND, LEGACY_COMMAND, *SHAPE_COMMANDS}:
        if payload and heading not in SHAPE_COMMANDS:
            raise ValueError('如需修改参数，请使用可调参数命令')
        if heading in SHAPE_COMMANDS and not payload:
            supplied = {}
        elif heading in SHAPE_COMMANDS:
            try:
                supplied = json.loads(payload)
            except json.JSONDecodeError as exc:
                raise ValueError('可调参数必须是JSON对象') from exc
        else:
            supplied = {}
        if heading in SHAPE_COMMANDS:
            if 'shape' in supplied and supplied['shape'] != SHAPE_COMMANDS[heading]:
                raise ValueError('shape与任务标题不一致')
            supplied['shape'] = SHAPE_COMMANDS[heading]
        params = checked_params(supplied)
        from tool_planner import validate
        plan = dict(route='tools', summary=f'从零生成定向Cu含刃型位错基体，嵌入边长{params["edge"]:g} Å的TiB₂ {params["shape"]} 颗粒。孔表面外扩{params["clearance"]:g} Å，导出XYZ和LAMMPS。',
                    operations=[dict(op=OPERATION,target='new',params=params)],
                    questions=[], assumptions=[], decomposition=[])
        validate(plan)
        records = {'ai-plan.json': dict(plan=plan, model=task.get('model')),
                   'tool-job.json': dict(plan=plan, source_project=None, source_sha256=None, auto_repair=False),
                   'object-registry.json': {'matrix': ['component_1'], 'cube_particle': ['component_2']}}
        for name, record in records.items():
            (project/name).write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding='utf8')
        return records['ai-plan.json']
    from ceramic_inclusion import known_request
    compiled = known_request(task, project)
    if compiled is not None:return compiled
    from described_composite import described_params
    described = described_params(task['query'])
    if described is not None:
        params = checked_params(described)
        from tool_planner import validate
        plan = dict(route='tools', summary=f'从零生成定向Cu含刃型位错基体，嵌入边长{params["edge"]:g} Å的TiB₂ {params["shape"]} 颗粒。孔表面外扩{params["clearance"]:g} Å，导出XYZ和LAMMPS。',
                    operations=[dict(op=OPERATION,target='new',params=params)],
                    questions=[], assumptions=[], decomposition=[])
        validate(plan)
        records = {'ai-plan.json': dict(plan=plan, model=task.get('model')),
                   'tool-job.json': dict(plan=plan, source_project=None, source_sha256=None, auto_repair=False),
                   'object-registry.json': {'matrix': ['component_1'], 'cube_particle': ['component_2']}}
        for name, record in records.items():
            (project/name).write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding='utf8')
        print('已将详细的Cu–TiB₂静态建模说明编译为从零构建流程，无需本地模型。', flush=True)
        return records['ai-plan.json']
    from clarification_gates import underspecified_nanowire_error, underspecified_monopoly_error
    wire_err = underspecified_nanowire_error(task["query"])
    if wire_err is not None:
        raise ValueError(wire_err)
    poly_err = underspecified_monopoly_error(task["query"])
    if poly_err is not None:
        raise ValueError(poly_err)
    if not task.get("previous_project"):
        from example_frameworks import compile_from_frameworks
        from grounded_program import compile_program
        from task_understanding import discussion_only
        # A request the grounded compiler already parses completely must keep the
        # deterministic tools path. Example-framework search otherwise replaces it
        # with a nearby recipe, or rejects it for missing example sizes.
        grounded_complete = False
        if not discussion_only(task['query']):
            try:
                grounded_complete = compile_program(task['query'], {}) is not None
            except (ValueError, KeyError, TypeError):
                grounded_complete = False
        framework_result = None
        if not grounded_complete:
            try:
                framework_result = compile_from_frameworks(task['query'], project)
            except ValueError:
                raise
        if framework_result is not None:
            (project/'ai-plan.json').write_text(json.dumps(framework_result, ensure_ascii=False, indent=2), encoding='utf-8')
            print('已先在内置例子中检索建模框架并整合为可执行方案，无需绕开例子另起流程。', flush=True)
            return framework_result

        from nanowire_request import compile_nanowire
        wire_compiled = compile_nanowire(task["query"])
        if wire_compiled is not None:
            import json as _json
            from tool_planner import validate
            from material_operations import ENGINES
            from model_objects import resolve
            plan, requirements, repairs = wire_compiled
            plan = dict(plan)
            meta = {"components": [], "object_registry": {}, "next_component": 1, "snapshot_sha256": None}
            plan, registry = resolve(plan, meta)
            plan["route"] = "tools"
            validate(plan)
            def _engine(op_name):
                return ENGINES.get(op_name, "LAMMPS" if op_name in ["wave", "relax"] else "ASE")
            tools = [{"operation": o["op"], "engine": _engine(o["op"])} for o in plan["operations"]]
            records = {
                "ai-plan.json": dict(plan=plan, model=task.get("model"), tools=tools),
                "tool-job.json": dict(plan=plan, source_project=None, source_sha256=None, auto_repair=False, requirements=requirements),
                "requirements.json": dict(requirements=requirements, method="nanowire_compiler"),
                "plan-repairs.json": repairs,
                "object-registry.json": registry,
                "tool-selection.json": tools,
            }
            for name, record in records.items():
                (project/name).write_text(_json.dumps(record, ensure_ascii=False, indent=2), encoding="utf8")
            print("已按原文直径和长度确定性编译圆柱纳米线，无需本地模型补写晶格常数。", flush=True)
            return records["ai-plan.json"]
    from mixed_tool_workflow import compile_mixed_tools
    mixed_compiled = compile_mixed_tools(task['query'])
    if mixed_compiled is not None:
        import json as _json
        from tool_planner import validate
        from material_operations import ENGINES
        from model_objects import resolve
        plan, requirements, repairs = mixed_compiled
        plan = dict(plan)
        meta = {'components': [], 'object_registry': {}, 'next_component': 1, 'snapshot_sha256': None}
        plan, registry = resolve(plan, meta)
        plan['route'] = 'tools'
        validate(plan)
        def _engine(op_name):
            return ENGINES.get(op_name, 'LAMMPS' if op_name in ['wave', 'relax'] else 'ASE')
        tools = [{'operation': o['op'], 'engine': _engine(o['op'])} for o in plan['operations']]
        records = {
            'ai-plan.json': dict(plan=plan, model=task.get('model'), tools=tools),
            'tool-job.json': dict(plan=plan, source_project=None, source_sha256=None, auto_repair=False, requirements=requirements),
            'requirements.json': dict(requirements=requirements, method='mixed_tool_workflow_compiler'),
            'plan-repairs.json': repairs,
            'object-registry.json': registry,
            'tool-selection.json': tools,
        }
        for name, record in records.items():
            (project/name).write_text(_json.dumps(record, ensure_ascii=False, indent=2), encoding='utf8')
        print('点名软件的分步指令已确定性编译，按内置引擎分工后整合，无需本地模型重分类。', flush=True)
        return records['ai-plan.json']
    from named_step_workflow import compile_named_steps
    named_compiled = compile_named_steps(task["query"])
    if named_compiled is not None:
        import json as _json
        from tool_planner import validate
        from material_operations import ENGINES
        from model_objects import resolve
        plan, requirements, repairs = named_compiled
        plan = dict(plan)
        meta = {'components': [], 'object_registry': {}, 'next_component': 1, 'snapshot_sha256': None}
        plan, registry = resolve(plan, meta)
        plan['route'] = 'tools'
        validate(plan)
        def _engine(op_name):
            return ENGINES.get(op_name, 'LAMMPS' if op_name in ['wave', 'relax'] else 'ASE')
        tools = [{'operation': o['op'], 'engine': _engine(o['op'])} for o in plan['operations']]
        records = {
            'ai-plan.json': dict(plan=plan, model=task.get('model'), tools=tools),
            'tool-job.json': dict(plan=plan, source_project=None, source_sha256=None, auto_repair=False, requirements=requirements),
            'requirements.json': dict(requirements=requirements, method='named_step_workflow_compiler'),
            'plan-repairs.json': repairs,
            'object-registry.json': registry,
            'tool-selection.json': tools,
        }
        for name, record in records.items():
            (project/name).write_text(_json.dumps(record, ensure_ascii=False, indent=2), encoding='utf8')
        print('点名软件的较长分步指令已确定性编译，按内置引擎分工后整合，无需本地模型重分类。', flush=True)
        return records['ai-plan.json']
    from literal_requirements import compile_literal_plan
    literal_compiled = compile_literal_plan(task['query'])
    if literal_compiled is not None:
        import json as _json
        plan, requirements, repairs = literal_compiled
        from tool_planner import validate
        from material_operations import BUILDERS, ENGINES
        builders = set(BUILDERS) | {'ase_crystal','atomsk_bulk','pmg_bulk','pmg_slab','pmg_interface','am_dislocation','ase_nanotube','polycrystal_cnt','cu_tib2_edge','cu_tib2_cube_3nm'}
        name_map = {}
        next_id = 1
        ops = []
        for op in plan['operations']:
            item = dict(op)
            item['params'] = dict(op.get('params') or {})
            if item.get('op') in builders and item.get('target') == 'new':
                cid = 'component_' + str(next_id)
                next_id += 1
                if item.get('name'):
                    name_map[item['name']] = cid
            elif item.get('target') in name_map:
                item['target'] = name_map[item['target']]
            # place_relative reference may also be a name
            ref = item['params'].get('reference')
            if isinstance(ref, str) and ref in name_map:
                item['params']['reference'] = name_map[ref]
            ops.append(item)
        plan = dict(plan)
        plan['operations'] = ops
        plan['route'] = 'tools'
        validate(plan)
        # keep requirements quotes; update operation targets for execution binding
        reqs = []
        for req in requirements:
            r = dict(req)
            if r.get('kind') == 'operation':
                if r.get('target') in name_map:
                    r['target'] = name_map[r['target']]
                params = dict(r.get('params') or {})
                if params.get('reference') in name_map:
                    params['reference'] = name_map[params['reference']]
                    r['params'] = params
            reqs.append(r)
        registry = {name: [cid] for name, cid in name_map.items()}
        records = {
            'ai-plan.json': dict(plan=plan, model=task.get('model'), tools=(lambda ENGINES: [{'operation': o['op'], 'engine': ENGINES.get(o['op'], 'LAMMPS' if o['op'] in ['wave', 'relax'] else 'ASE')} for o in plan['operations']])(__import__('material_operations', fromlist=['ENGINES']).ENGINES)),
            'tool-job.json': dict(plan=plan, source_project=None, source_sha256=None, auto_repair=False, requirements=reqs),
            'requirements.json': dict(requirements=reqs, method='literal_plan_compiler'),
            'plan-repairs.json': repairs,
            'object-registry.json': registry,
        }
        for name, record in records.items():
            (project/name).write_text(_json.dumps(record, ensure_ascii=False, indent=2), encoding='utf8')
        print('明确几何步骤已由字面编译器生成可执行方案，无需本地模型。', flush=True)
        return records['ai-plan.json']
    from importlib.util import find_spec
    from paths import ENGINE,BASE
    from material_runtime import python_path
    catalog={'Atomsk':{'available':ENGINE.is_file(),'role':'新建晶体、缺陷、独立新增组件'},'ASE':{'available':find_spec('ase') is not None,'role':'基于完整结构的组件平移、旋转、元素替换、删除、扩胞、导出'},'LAMMPS':{'available':(BASE/'lammps-runtime/lammps').is_dir(),'role':'新增组件合并；已验证的非周期波形与纯Cu弛豫'},'pymatgen':{'available':False,'role':'尚未接入'},'atomman':{'available':False,'role':'尚未接入'}}
    catalog['pymatgen']={'available':python_path().is_file(),'role':'晶体、指定晶面表面、共格界面匹配；隔离环境'}
    catalog['atomman']={'available':python_path().is_file(),'role':'FCC位错独立组件、指定组件单空位；隔离环境'}
    catalog['polycrystal_cnt']={'available':find_spec('ase') is not None,'role':'Fe/Cu双相Voronoi多晶与单壁碳管嵌入、金属清理、晶格验收，有限非周期'}
    (project/'tool-catalog.json').write_text(json.dumps(catalog,ensure_ascii=False,indent=2),encoding='utf-8')
    s=requests.Session();s.trust_env=False;model=task.get('model') or ''
    print('理解当前任务、对象与保留条件…',flush=True)
    from task_understanding import scene, continuation, discussion_only
    from grounded_program import compile_program
    evidence=scene(task)
    query=task['query']
    use_old=bool(evidence) and continuation(query)
    # A missing or altered baseline must not silently turn an edit into a new model.
    if task.get('previous_project') and not evidence and continuation(query) and not discussion_only(query):
        raise ValueError('上次结构未通过完整性检查，已停止本次增量修改。请切换到一个已完成版本。')
    source_meta={}
    if evidence:
        from structure_state import load
        _,source_meta=load(task['previous_project'])
    program=None
    if not discussion_only(query):
        if source_meta and (use_old or not re.search(r'创建|新建|生成|建立|构建',query)):
            program=compile_program(query,source_meta)
            use_old=bool(program) or use_old
        if not program and not use_old and not (evidence and re.search(r'新增|添加|继续|原有|现有|已有|上方|下方|旁边',query)):
            program=compile_program(query,{})
    try:
        model=require_model(tags(s,model),model)
        task=dict(task,model=model)
        state=interpret(task,s,model,project,evidence=evidence)
    except (ValueError,KeyError,TimeoutError,requests.RequestException) as exc:
        if not program:raise
        print('本地模型未能完成意图识别，改用已完整解析的原文指令。',flush=True)
        state=dict(revision=int((task.get('task_state') or {}).get('revision',0))+1,
                   scene=evidence,status='interpreted_not_executed',fallback=str(exc)[:300],intent={})
    intent=state['intent']
    if program:
        creates=any(o['target']=='new' for o in program[0]['operations'])
        action=('add' if creates else 'modify') if use_old else 'create'
        if all(o['op']=='export' for o in program[0]['operations']):action='export'
        if intent:state['model_interpretation']=dict(intent)
        intent.update(action=action,workflow='tools',request=query,reply='',targets=[],preserve=[],defaults=[])
        state['planner']='grounded_program'
        (project/'task-state.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8')
    if intent['action'] in ('modify','remove','export','add') and not evidence:
        raise ValueError('没有可编辑的已完成结构')
    if intent['action'] in ['discuss','compare','undo']:
        result={'assistant_action':intent['action'],'reply':intent['reply'],'task_state':state}
        (project/'ai-plan.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');return result
    # Route specialized constructors and mixed recipes into the same transaction runner.
    specialized=any(word in task['query'].lower() for word in ['相对定位','空心','裁剪','圆柱孔','纳米线','纳米管','碳纳米管','双相','pymatgen','atomman','混合调用','联合调用','共格','晶格匹配','异质界面','指定晶面','切表面','空位'])
    specialized |= bool(re.search(r'\bASE\b|使用\s*ASE|用\s*ASE|TiB[₂2]|ase_crystal',query,re.I))
    if intent['action'] in ['modify','remove','export'] or specialized or intent.get('workflow')=='tools':
        from tool_planner import generate as edit
        print('选择工具、解析步骤依赖并规划结构构建/修改…',flush=True)
        result=edit(task,state,s,model,project,program=program)
        (project/'tool-selection.json').write_text(json.dumps(result['tools'],ensure_ascii=False,indent=2),encoding='utf-8')
        (project/'ai-plan.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');return result
    # Compound insert/embed of distinct materials needs multi-tool integration, not a single example.
    compound = re.search(r'(加入|插入|嵌入|并在.+中加入)', task['query'])
    multi_object = bool(re.search(r'多晶|石墨烯|钙钛矿|纳米颗粒|单晶', task['query'])) and bool(compound)
    if multi_object and intent['action'] == 'create':
        has_graphene_cu = ('石墨烯' in task['query']) and re.search(r'铜|Cu', task['query'])
        has_perovskite_poly = ('钙钛矿' in task['query']) and ('多晶' in task['query'])
        if has_perovskite_poly:
            raise ValueError('当前没有通用钙钛矿纳米多晶适配器，无法把「钙钛矿纳米多晶体 + 铜纳米颗粒」自动编成可执行的多工具方案。请补充化学式、晶粒数/取向，或改用已支持的 polycrystal_cnt（Fe/Cu+碳管）分步说明；缺少参数时不会擅自填默认值冒充完成。')
        if has_graphene_cu:
            raise ValueError('「石墨烯插入铜单晶」需要把石墨烯构建与铜单晶构建后在同一结构中合并。当前单例 graphene 路线只能生成石墨烯层，不能当作已完成插入铜单晶。请改用点名工具的分步说明（例如 Atomsk/ASE 分别创建并 place_relative/合并），并给出尺寸与间距。')
        if compound and not specialized:
            raise ValueError('检测到多个对象的加入/插入/嵌入要求，但缺少可映射的多工具分工说明。请写出各对象的材料、尺寸，以及使用哪个内置软件完成哪一步；不会用单一示例默认值伪造成功。')
    from modeling_methods import retrieve
    methods=retrieve(task['query'])
    (project/'modeling-methods.json').write_text(json.dumps(methods,ensure_ascii=False,indent=2),encoding='utf-8')
    enriched=dict(task);enriched['modeling_methods']=methods;enriched['query']=task['query']+ '\n任务解释：'+intent['request']+'\n必须保留：'+'；'.join(intent['preserve'])+'\n采用默认解释：'+'；'.join(intent['defaults']);enriched['task_state']=state
    incremental=None
    if intent['action']=='add':
        from ai_planner import chat
        import hashlib
        schema={'type':'object','properties':{'new_request':{'type':'string'},'axis':{'type':'string','enum':['x','y','z']},'side':{'type':'integer','enum':[-1,1]},'gap_A':{'type':'number','minimum':0,'maximum':10000}},'required':['new_request','axis','side','gap_A'],'additionalProperties':False}
        placement=chat(model,[{'role':'system','content':'提取新增组件单独的建模要求new_request，不包含旧组件，不合并。必须保留新增组件的材料、形状、尺寸；缺省用例子默认。另提取放置轴、方向和表面间距Å。上方+z，下方-z，旁边默认+x；未给间距默认10Å。只输出JSON。'},{'role':'user','content':task['query']}],schema,s,max_tokens=800)
        import jsonschema
        jsonschema.validate(placement,schema)
        source=Path(task['previous_project'])/state['scene'][0]['file']
        incremental=dict(placement,source=str(source),sha256=hashlib.sha256(source.read_bytes()).hexdigest())
        (project/'incremental.json').write_text(json.dumps(incremental,ensure_ascii=False,indent=2),encoding='utf-8')
        enriched['query']=placement['new_request'];enriched['previous_plan']=None;enriched['task_state']={};enriched['execution_feedback']=[]
        from example_planner import generate as build
    elif intent['action']=='remove':
        # Multi-component requests require the unrestricted validated command route.
        from command_plan import generate as build
        enriched['query']+='\n自动选择可由Atomsk完成的界面方案和缺省参数，先输出完整几何模型。原有组件参数：'+json.dumps(state['scene'],ensure_ascii=False)
        enriched['autonomous_interfaces']=True
    else:
        from example_planner import generate as build
    from joint_planner import choose
    joint=choose(enriched['query'],model,s)
    if joint:
        (project/'lammps-job.json').write_text(json.dumps(joint,ensure_ascii=False,indent=2),encoding='utf-8')
        enriched['query']=joint['base_request']
    result=build(enriched,project);result['task_state']=state
    if joint:
        result['lammps']=joint
        result['plan']['summary']+='\n联合执行：Atomsk构建基础结构 → LAMMPS '+joint['template']+' → 验收与显示。'
        result['plan']['assumptions'].append('LAMMPS模板参数：'+json.dumps({k:v for k,v in joint.items() if k!='base_request'},ensure_ascii=False))
    if incremental:result['incremental']=incremental
    selected=['Atomsk']+(['LAMMPS'] if joint or incremental else [])
    (project/'tool-selection.json').write_text(json.dumps({'engines':selected,'reason':'创建基础结构并按需执行已验证的联合操作'},ensure_ascii=False,indent=2),encoding='utf-8')
    (project/'ai-plan.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');return result
if __name__=='__main__':
    try:generate(json.loads(Path(sys.argv[1]).read_text(encoding='utf-8')),Path(sys.argv[1]).parent)
    except Exception as e:print('ERROR: '+str(e),flush=True);sys.exit(1)
