"""Source-bound instructions for common operations; partial parses fall back to AI."""
import math
import re
from copy import deepcopy
from material_operations import MATERIALS

NUM=r'([+-]?(?:\d+(?:\.\d+)?|\.\d+))'
LEN=NUM+r'\s*(Å|埃|nm|纳米)?'
ELEMENTS=dict(铜='Cu',金='Au',铝='Al',铁='Fe',镍='Ni',硅='Si',银='Ag',钨='W',钛='Ti',铂='Pt',镁='Mg',碳='C')
LATTICES=dict(面心立方='fcc',体心立方='bcc',金刚石='diamond',简单立方='sc',密排六方='hcp')
DIRECTIONS={'上方':('z',1),'上面':('z',1),'下方':('z',-1),'下面':('z',-1),'右侧':('x',1),'旁边':('x',1),'左侧':('x',-1)}
NEW=r'(?:新建|创建|建立|构建|生成|添加|新增|增加|加上|加|建)'


def length(n,unit):
    return float(n)*(10 if unit and unit.lower() in ('nm','纳米') else 1)


def inclusion(text):
    """Finite Cu/TiB2 inclusion. Only consume dimensions with explicit meanings."""
    if not (re.search(r'Cu|铜',text,re.I) and re.search(r'TiB[₂2]|二硼化钛',text,re.I)
            and re.search(r'刃型位错|刃形位错',text)):return
    if not re.search(r'创建|构建|建立|新建|生成|植入|插入|嵌入',text):return
    params={}
    for pattern,key in [(r'(?:(?:基体|模拟盒|盒子)(?:尺寸|边长)|边长)','box_size'),
                        (r'(?:颗粒|粒子)?半径','particle_radius'),(r'(?:颗粒|粒子)?直径','diameter'),
                        (r'(?:界面)?间隙','clearance'),(r'沿\s*\+?x\s*(?:轴|正方向|方向)?偏移','offset_x'),
                        (r'泊松比','poisson')]:
        m=re.search(pattern+r'\s*(?:为|约|=)?\s*'+LEN,text,re.I)
        if m:
            if key=='poisson' and m[2]:return
            params[key]=length(m[1],m[2]);text=text[:m.start()]+' '+text[m.end():]
    if 'diameter' in params:
        if 'particle_radius' in params:return
        params['particle_radius']=params.pop('diameter')/2
    rest=re.sub(r'[\s,，、。:：]+|(?:一个|一条|一颗|一粒|一根)|请|实际|新建|创建|构建|建立|生成|再|然后|并且|并|将|在|的|中|内|包含|含有|嵌入|植入|插入|加入|添加|基体|FCC|铜|Cu|TiB[₂2]|二硼化钛|球形|纳米|陶瓷|颗粒|粒子|刃型位错|刃形位错|复合|模型|结构|非周期|边界','',text,flags=re.I)
    if rest:return
    return params


def solid(text):
    def take(pattern):
        nonlocal text
        m=re.search(pattern,text,re.I)
        if m:text=text[:m.start()]+' '+text[m.end():]
        return m
    name=take(r'(?:命名为|名称为|名为|取名为)\s*([A-Za-z_][A-Za-z_0-9-]*)')
    engine=take(r'(?:使用|采用|用)?\s*(ASE|Atomsk)(?![a-z])')
    rep=take(r'(?:重复|扩胞至|扩胞|复制)?\s*(\d+)\s*[x×*]\s*(\d+)\s*[x×*]\s*(\d+)(?![\d.])')
    a=take(r'(?:晶格常数\s*(?:a\s*)?(?:[=＝]|为|取)?|(?<![a-z])a\s*[=＝])\s*'+LEN)
    c=take(r'(?<![a-z])c\s*[=＝]\s*'+LEN)
    boundary=take(r'(?:三个方向均为|三个方向均|三个方向都|全部|采用)?(非周期|周期)(?:边界条件|边界)?')
    size=take(r'(半径|直径)(?:为|约)?\s*'+LEN)
    shape=take(r'球形纳米颗粒|纳米颗粒|纳米球|球形颗粒|球体|小球|球|颗粒')
    lattice=take(r'(diamond|fcc|bcc|hcp|(?<![a-z])sc(?![a-z])|'+'|'.join(LATTICES)+')')
    if not take(NEW):return
    text=re.sub(r'[\s,，、：:]+|一个|一块|一颗|一粒|个|的|常规晶胞|晶胞|纳米块|块体|晶体|单晶|方块|基底|块|默认参数|参数默认|扩胞','',text)
    element=ELEMENTS.get(text,text)
    if not re.fullmatch(r'[A-Z][a-z]?',element):return
    from ase.data import atomic_numbers
    if element not in atomic_numbers or element=='X':return
    default,value=MATERIALS.get(element,(None,None))
    kind=LATTICES.get(lattice[1],lattice[1].lower()) if lattice else default
    if not kind or (not a and kind!=default):return
    value=length(*a.groups()) if a else value
    periodic=bool(boundary and boundary[1]=='周期')
    if not value or value<=0 or (size and not shape) or (shape and (periodic or kind=='hcp')):return
    radius=None
    if shape:
        radius=length(size[2],size[3])/(2 if size[1]=='直径' else 1) if size else 10.
        if radius<=0:raise ValueError('颗粒半径必须大于零')
    repeat=list(map(int,rep.groups())) if rep else [math.ceil(2*radius/value)+1 if radius else 4]*3
    if radius and min(repeat)*value<2*radius:raise ValueError('指定晶胞重复数不足以容纳所需球体')
    params=dict(a=value,repeat=repeat,periodic=periodic)
    if c:
        if kind!='hcp':raise ValueError('该晶格不使用独立的 c 轴参数')
        params['c']=length(*c.groups())
    if engine and engine[1].lower()=='atomsk':
        if kind!=default or element not in MATERIALS:return
        op='atomsk_bulk';params['material']=element
    else:
        op='ase_crystal';params.update(element=element,lattice=kind)
    return op,params,name[1] if name else None,radius


def compile_program(query,meta):
    actions=[];requirements=[];details=[]
    existing=[c['id'] for c in meta.get('components',[])]
    current=existing[0] if len(existing)==1 else None
    next_id=meta.get('next_component',1)
    aliases={key:[key] for key in existing}
    for c in meta.get('components',[]):
        if len(c['elements'])==1:aliases.setdefault(c['elements'][0],[]).append(c['id'])
    aliases.update(deepcopy(meta.get('object_registry',{})))
    def target(word):
        word=word.strip()
        if word in ('全部','整体','整个模型','整个结构','全部原子','当前模型','当前结构','all'):return 'all'
        if word in ('','它','该组件','这个球','该颗粒','该晶体'):return current
        if word not in aliases:word=re.sub(r'(?:纳米球|颗粒|晶体|组件|基底|块|球)$','',word)
        options=aliases.get(ELEMENTS.get(word,word),[])
        if len(options)>1:raise ValueError('存在多个同名组件，请使用唯一名称或组件编号：'+word)
        return options[0] if options else None
    def emit(op,who,params,name=None):
        action=dict(op=op,target=who,params=params)
        if name:action['name']=name
        actions.append(action)
        requirements.append(dict(kind='operation',source_index=i,quote=raw,op=op,target=who,params=deepcopy(params),origin='grounded_program'))
    parts=re.split(r'[。；;\n]+|[，,]\s*(?=(?:然后|再|并且|并|最后)?(?:导出|输出|保存为|仅将|只将|沿(?=[^，,。]{0,10}(?:平移|移动))|绕|挖出|挖掉|创建|构建|添加|新增|在[^，,。]+?(?:上方|下方|旁边)))',query)
    for i,raw in enumerate(parts):
        t=re.sub(r'^(?:\d+[.、)]\s*)?(?:请你|请)?(?:帮我)?(?:实际|直接)?(?:然后|接着|再|并且|并|最后)?\s*','',raw.strip()).replace('−','-').strip()
        if not t:continue
        if re.fullmatch(r'(?:不做|不要|无需)(?:能量)?弛豫|(?:其余|其他组件|原有结构)(?:保持)?不变',t):
            requirements.append(dict(kind='review',source_index=i,quote=raw,op='',target='',params={}))
            continue
        if re.match(r'导出|输出|保存为',t):
            formats=[]
            rest=re.sub(r'^(?:导出|输出|保存为)(?:整个模型|完整结构|为)?','',t)
            for token,fmt in [(r'(?:扩展\s*)?(?:ext)?xyz','xyz'),(r'lammps(?:\s*atomic)?(?:\s*data)?','lammps-data')]:
                if re.search(token,rest,re.I):
                    formats.append(fmt);rest=re.sub(token,'',rest,flags=re.I)
            if not formats or re.sub(r'[\s、，,+和及与]|格式|文件','',rest):return
            for fmt in formats:emit('export','all',{'format':fmt})
            continue
        m=re.fullmatch(r'(?:仅|只)?(?:将|把)?(.*?)\s*沿\s*([xyz])\s*(?:轴|方向)?\s*(?:平移|移动)\s*'+LEN,t,re.I)
        if m:
            who=target(m[1])
            if not who:return
            v=[0.,0.,0.];v['xyz'.index(m[2].lower())]=length(m[3],m[4])
            emit('translate',who,dict(vector=v));continue
        m=re.fullmatch(r'(?:仅|只)?(?:将|把)?(.*?)\s*绕\s*(?:自身中心的?|中心的?)?\s*([xyz])\s*轴?\s*旋转\s*'+NUM+r'\s*(?:度|°)',t,re.I)
        if m:
            who=target(m[1])
            if not who:return
            emit('rotate',who,dict(axis=m[2].lower(),angle=float(m[3])));continue
        m=re.fullmatch(r'(?:在|以)?(.*?)(?:的)?(?:几何中心|中心|中央|自身中心)?\s*(?:沿\s*([xyz])\s*(?:轴|方向)?)?\s*(?:挖出|挖掉|开|挖)(?:一个)?(半径|直径)(?:为)?\s*'+LEN+r'\s*的?(?:贯通)?(球形|圆柱形?|球|柱形)(?:孔洞|孔|空腔|通孔)',t,re.I)
        if m:
            who=target(m[1])
            if not who:return
            p=dict(shape='sphere' if '球' in m[6] else 'cylinder',keep='outside',radius=length(m[4],m[5])/(2 if m[3]=='直径' else 1))
            if p['shape']=='cylinder':p['axis']=(m[2] or 'z').lower()
            elif m[2]:return
            emit('crop_region',who,p);continue
        ceramic=inclusion(t)
        if ceramic is not None:
            if existing:return
            emit('cu_tib2_edge','new',ceramic,'composite')
            details.append(f'非周期 Cu 基体约 {ceramic.get("box_size",100):g} Å，TiB₂ 半径 {ceramic.get("particle_radius",12):g} Å，间隙 {ceramic.get("clearance",2):g} Å，沿 +x 偏移 {ceramic.get("offset_x",22):g} Å，刃型位错线沿 z')
            existing.extend(['component_1','component_2']);next_id=3
            aliases.update(matrix=['component_1'],particle=['component_2'])
            continue
        position=None
        m=re.match(r'在\s*(.*?)\s*的?('+'|'.join(DIRECTIONS)+r')\s*(?:'+LEN+r'\s*(?:的地方)?)?\s*(?:再)?',t,re.I)
        if m:
            ref=target(m[1])
            if not ref:return
            axis,side=DIRECTIONS[m[2]]
            position=dict(axis=axis,side=side,gap=length(m[3],m[4]) if m[3] else 10.)
            t=t[m.end():]
            gap=re.search(r'[，,]\s*(?:表面)?间距(?:为)?\s*'+LEN+r'\s*$',t,re.I)
            if gap:
                if m[3]:return
                position['gap']=length(*gap.groups());t=t[:gap.start()]
        parsed=solid(t)
        if not parsed:return
        op,p,name,radius=parsed
        element=p.get('element',p.get('material'))
        current=f'component_{next_id}';next_id+=1
        aliases[current]=[current]
        aliases.setdefault(element,[]).append(current)
        if name:aliases[name]=[current]
        if position and ref=='all':
            if len(existing)==1:ref=existing[0]
            elif radius:return
            else:p.update(position)
        emit(op,'new',p,name)
        details.append(f'{name or current} · {element} · a={p["a"]:g} Å · 重复 {"×".join(map(str,p["repeat"]))} · '+('周期' if p['periodic'] else '非周期'))
        if radius:
            emit('crop_region',current,dict(shape='sphere',keep='inside',radius=radius))
            details.append(f'球形裁剪半径 {radius:g} Å')
        if position and ref!='all':emit('place_relative',current,dict(reference=ref,**position))
        existing.append(current)
    if not actions or (not meta.get('components') and actions[0]['target']!='new'):return
    return dict(summary='；'.join(details) or '按选定结构的原子与组件编号继续操作。',operations=actions),requirements,[]
