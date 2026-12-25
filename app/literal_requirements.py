"""Compile explicit geometric quantities without asking a model to reinterpret numbers.

Unrecognized prose remains visible as manual review; this is not a universal NL parser.
When the literals already form a complete executable sequence, compile_literal_plan
turns them into a tools plan so the local model does not have to rediscover them.
"""
import copy
import re

NUMBER=r'[+−-]?\d+(?:\.\d+)?'

_SOFT_REVIEW=re.compile(
    r'(?:不要|不必|无需|禁止|不做).{0,8}(?:弛豫|能量|最小化)|'
    r'(?:只保留|仅保留).{0,16}(?:壳|金壳|结果|原子)|'
    r'(?:并)?显示|检查|保存|报告|'
    r'^(?:请)?(?:新建|实际构建|构建一个|创建一个).{0,40}$|'
    r'所有长度|三个方向|非周期边界|总原则'
)

def compile_literals(query):
    fragments=[s.strip() for s in re.split(r'[。；;\n]+',query) if s.strip()]
    requirements=[];covered=set();current=None;center=None
    if any(word in query for word in ['双相','Voronoi','共格','Atomsk','pymatgen']):return []
    def emit(i,op,target,params,name=None):
        item=dict(kind='operation',source_index=i,quote=fragments[i],op=op,target=target,params=params,origin='literal_parser')
        if name:item['name']=name
        requirements.append(item);covered.add(i)
    for i,fragment in enumerate(fragments):
        named=re.search(r'(?:名称|名为)\s*([A-Za-z_][A-Za-z0-9_-]*)',fragment)
        if named:current=named[1]
        crystal=re.search(r'(?<![A-Za-z])([A-Z][a-z]?)\s*(FCC|BCC|HCP|diamond|sc)',fragment,re.I)
        lattice_a=re.search(r'(?:晶格常数|a\s*=)\s*('+NUMBER+')',fragment)
        repeat=re.search(r'(?:重复|扩胞)\s*(\d+)\s*[xX×*]\s*(\d+)\s*[xX×*]\s*(\d+)',fragment)
        if crystal and lattice_a and repeat and re.search(r'创建|构建|新增|生成',fragment):
            element=crystal[1][0].upper()+crystal[1][1:].lower();current=current or element
            params=dict(element=element,lattice=crystal[2].lower(),a=float(lattice_a[1]),repeat=list(map(int,repeat.groups())))
            if '非周期' in fragment:params['periodic']=False
            emit(i,'ase_crystal','new',params,name=current)
        coords=re.search(r'[\[（(]\s*('+NUMBER+r')\s*[,，]\s*('+NUMBER+r')\s*[,，]\s*('+NUMBER+r')\s*[\]）)]\s*(?:Å|埃|A)?\s*(?:为)?(?:共同)?(?:球心|中心)',fragment)
        if coords:center=[float(v.replace('−','-')) for v in coords.groups()]
        for cut in re.finditer(r'(保留|删除|移除|挖除)\s*(?:半径(?:为)?\s*)('+NUMBER+r')\s*(Å|埃|nm|纳米)?\s*(?:的)?\s*(球|圆柱)(内|外)',fragment):
            if not current:continue
            verb,value,unit,shape,side=cut.groups();radius=float(value.replace('−','-'))*(10 if unit in ['nm','纳米'] else 1)
            keep='inside' if (verb=='保留')==(side=='内') else 'outside'
            params=dict(shape='sphere' if shape=='球' else 'cylinder',keep=keep,radius=radius)
            if center is not None:params['center']=center
            emit(i,'crop_region',current,params)
        placement=re.search(r'将\s*([A-Za-z_][A-Za-z0-9_-]*)\s*放在\s*([A-Za-z_][A-Za-z0-9_-]*)\s*的\s*([+−-]?)([xyzXYZ])\s*侧.*?表面间距\s*('+NUMBER+r')\s*(Å|埃|nm|纳米)',fragment)
        if placement:
            target,reference,sign,axis,gap,unit=placement.groups()
            emit(i,'place_relative',target,dict(reference=reference,axis=axis.lower(),side=-1 if sign in ['-','−'] else 1,gap=float(gap)*(10 if unit in ['nm','纳米'] else 1)))
        if re.search(r'导出|输出',fragment) and not re.search(r'不要|禁止|无需|不必',fragment):
            if 'xyz' in fragment.lower():emit(i,'export','all',{'format':'xyz'})
            if 'lammps' in fragment.lower():emit(i,'export','all',{'format':'lammps-data'})
        if re.search(r'弛豫|能量最小化',fragment) and not re.search(r'(?:不要|不必|无需|禁止|不做).{0,12}(?:弛豫|能量|最小化)',fragment):
            emit(i,'relax','all',{})
    if not any(r.get('op')!='export' for r in requirements if r.get('kind')=='operation'):return []
    for i,fragment in enumerate(fragments):
        if i not in covered:requirements.append(dict(kind='review',source_index=i,quote=fragment,op='',target='',params={},origin='unmapped_literal'))
    return requirements

def compile_literal_plan(query):
    """If literals already encode a complete executable sequence, return a tools plan."""
    requirements=compile_literals(query)
    operations=[r for r in requirements if r.get('kind')=='operation' and r.get('origin')=='literal_parser']
    if not operations:return None
    hard=[]
    for r in requirements:
        if r.get('origin')!='unmapped_literal':continue
        quote=r.get('quote') or ''
        if _SOFT_REVIEW.search(quote):continue
        if re.search(r'弛豫|能量最小化|波形|正弦|空位|界面|多晶|插入|嵌入',quote):
            hard.append(quote);continue
        if re.search(r'创建|构建|生成|裁剪|挖|删除|保留|放置|平移|旋转|导出|输出|嵌入|扩胞',quote):
            hard.append(quote)
    if hard:return None
    if not any(r['op']!='export' for r in operations):return None
    ops=[]
    for r in operations:
        item=dict(op=r['op'],target=r['target'],params=copy.deepcopy(r['params']))
        if r.get('name'):item['name']=r['name']
        ops.append(item)
    plan=dict(summary='根据原文明确几何参数直接编译，不经本地模型重述数值。',
              operations=ops,questions=[],assumptions=[],decomposition=[])
    return plan,requirements,[]

def bind_literals(requirements,plan,registry):
    """Apply exact user parameters only when the corresponding operation is unique."""
    repairs=[]
    builders={'ase_crystal','atomsk_bulk','pmg_bulk','pmg_slab','pmg_interface','am_dislocation',
              'ase_nanotube','polycrystal_cnt','cu_tib2_edge','cu_tib2_cube_3nm'}
    for req in requirements:
        if req.get('origin')!='literal_parser' or req['kind']!='operation':continue
        targets=registry.get(req['target'],[req['target']])
        if len(targets)!=1:continue
        candidates=[o for o in plan['operations'] if o['op']==req['op'] and o['target']==targets[0]]
        for key in ['keep','shape','element','format']:
            if key in req['params'] and len(candidates)>1:candidates=[o for o in candidates if o['params'].get(key)==req['params'][key]]
        if len(candidates)!=1:continue
        operation=candidates[0]
        for key,value in req['params'].items():
            if key=='reference':
                names=registry.get(value,[value])
                if len(names)!=1:continue
                value=names[0]
            previous=operation['params'].get(key)
            if previous!=value:
                operation['params'][key]=value
                repairs.append(dict(operation=operation['op'],target=operation['target'],parameter=key,previous=previous,value=value,source=req['quote']))
        if operation['op']=='crop_region' and operation['params']['shape']!='box':operation['params'].pop('extent',None)
        if req.get('name') and operation['op'] in builders and operation.get('name')!=req['name']:
            previous=operation.get('name');operation['name']=req['name']
            repairs.append(dict(operation=operation['op'],target=operation['target'],parameter='name',previous=previous,value=req['name'],source=req['quote']))
    return repairs
