"""Deterministic compiler for longer named multi-step tool scripts.

Handles SrTiO3 slab + Au and complex Cu/Ni + hole + Au/Al workflows that
are fully specified with pymatgen/atomman/Atomsk/ASE/LAMMPS but do not fit
the short mixed_tool_workflow five-op template.
"""
import copy
import re

N = r'([+\u2212-]?\d+(?:\.\d+)?)'
TIMES = r'[xX\u00d7*]'


def _f(value):
    text = str(value).replace(chr(0x2212), '-')
    return float(text)


def _named_count(query):
    lower = query.lower()
    n = sum(1 for w in ('pymatgen', 'atomman', 'atomsk', 'lammps') if w in lower)
    if re.search(r'\bASE\b|使用\s*ASE|用\s*ASE', query):
        n += 1
    return n


def compile_named_steps(query):
    """Return (plan, requirements, repairs) or None."""
    if _named_count(query) < 3:
        return None
    if 'polycrystal_cnt' in query or '混合调用' in query:
        return None

    fragments = [p.strip() for p in re.split(r'[。；;]+|(?:\r?\n)+', query) if p.strip()]
    operations = []
    sources = []
    covered = set()
    bulk_names = []
    interface_name = None
    last_new = None

    def emit(index, op, target, params, name=None):
        nonlocal last_new
        item = {'op': op, 'target': target, 'params': dict(params)}
        if name:
            item['name'] = name
        operations.append(item)
        sources.append([index])
        covered.add(index)
        if name and op in {'pmg_interface', 'pmg_slab', 'pmg_bulk', 'am_dislocation', 'atomsk_bulk'}:
            last_new = name
            if op == 'atomsk_bulk':
                bulk_names.append(name)
        return item

    def parse_wave(text):
        amp = re.search(r'振幅\s*' + N + r'\s*Å', text)
        wave = re.search(r'波长\s*' + N + r'\s*Å', text)
        if amp and wave:
            return _f(amp[1]), _f(wave[1])
        formula = re.search(
            r'(?:z_new\s*=\s*z_old\s*\+)\s*' + N + r'\s*\*\s*sin\s*\(\s*2\s*\*?\s*pi\s*\*?\s*x\s*/\s*' + N + r'\s*\)',
            text, re.I)
        if formula:
            return _f(formula[1]), _f(formula[2])
        return None

    def rot_trans(index, text, target):
        did = False
        rot = re.search(r'旋转\s*' + N + r'\s*(?:°|度)', text)
        axis = re.search(r'([xyzXYZ])\s*轴', text)
        if rot:
            emit(index, 'rotate', target, {'axis': (axis[1].lower() if axis else 'z'), 'angle': _f(rot[1])})
            did = True
        tr = re.search(r'平移\s*' + N + r'\s*Å', text)
        axis_tr = re.search(r'沿\s*([xyzXYZ])\s*(?:轴|方向)', text)
        if tr and axis_tr:
            v = [0.0, 0.0, 0.0]
            v['xyz'.index(axis_tr[1].lower())] = _f(tr[1])
            emit(index, 'translate', target, {'vector': v})
            did = True
        return did

    for index, text in enumerate(fragments):
        if re.search(r'(?:不要|不必|无需|禁止|不做).{0,12}(?:弛豫|能量最小化|最小化)', text):
            covered.add(index); continue
        # Bare intro only; do not swallow a glued first modeling step.
        if re.match(r'^(?:请)?(?:新建一个|创建一个新模型|实际构建|混合调用工具创建)[:：]?$', text):
            covered.add(index); continue

        interface = re.search(
            r'([A-Z][a-z]?)\((\d)(\d)(\d)\).{0,24}([A-Z][a-z]?)\((\d)(\d)(\d)\)', text)
        if re.search(r'pymatgen|共格界面|共格双层', text, re.I) and interface and not re.search(r'薄板|表面薄板', text):
            g = interface.groups()
            params = {'material': g[0], 'film': g[4], 'miller': list(map(int, g[1:4])), 'film_miller': list(map(int, g[5:8])), 'periodic': False}
            th = re.search(r'(?:目标)?厚度(?:均为|为)\s*' + N + r'\s*Å', text) or re.search(r'各厚\s*' + N + r'\s*Å', text)
            if th:
                params['thickness'] = params['film_thickness'] = _f(th[1])
            gap = re.search(r'界面间距\s*' + N + r'\s*Å', text)
            if gap: params['gap'] = _f(gap[1])
            st = re.search(r'(?:应变不超过|最大允许匹配应变)\s*' + N + r'\s*%', text)
            if st: params['max_strain'] = _f(st[1]) / 100.0
            rep = re.search(r'面内重复\s*(\d+)\s*' + TIMES + r'\s*(\d+)', text)
            if rep: params['repeat'] = [int(rep[1]), int(rep[2]), 1]
            interface_name = 'interface'
            emit(index, 'pmg_interface', 'new', params, name=interface_name)
            continue

        if re.search(r'pymatgen', text, re.I) and re.search(r'表面薄板|薄板', text):
            slab = re.search(
                r'([A-Z][a-z]?(?:[A-Z][a-z]?\d*)+).{0,40}?\(?\s*(\d)\s*(\d)\s*(\d)\s*\)?.{0,16}(?:表面薄板|薄板)', text)
            if slab:
                params = {'material': slab[1], 'miller': [int(slab[2]), int(slab[3]), int(slab[4])], 'periodic': False}
                th = re.search(r'(?:目标)?厚度\s*' + N + r'\s*Å', text)
                if th: params['thickness'] = _f(th[1])
                vac = re.search(r'真空层\s*' + N + r'\s*Å', text)
                if vac: params['vacuum'] = _f(vac[1])
                rep = re.search(r'面内重复\s*(\d+)\s*' + TIMES + r'\s*(\d+)', text)
                if rep: params['repeat'] = [int(rep[1]), int(rep[2]), 1]
                emit(index, 'pmg_slab', 'new', params, name='slab')
                continue


        if (
            re.search(r'pymatgen', text, re.I)
            and re.search(r'晶体|块体|超胞', text)
            and not re.search(r'界面|薄板|表面薄板|共格', text)
        ):
            mat = re.search(
                r'(?:建立|构建|生成|创建)s*([A-Z][a-z]?(?:[A-Z][a-z]?d*)?)s*(?:晶体|块体|超胞)',
                text,
            )
            if not mat:
                mat = re.search(
                    r'pymatgen.{0,40}?([A-Z][a-z]?(?:[A-Z][a-z]?d*)?)s*(?:晶体|块体|超胞)',
                    text,
                    re.I,
                )
            if mat:
                params = {'material': mat[1], 'periodic': False}
                rep = re.search(
                    r'(?:晶格)?重复s*(d+)s*' + TIMES + r's*(d+)s*' + TIMES + r's*(d+)',
                    text,
                )
                if not rep:
                    rep = re.search(
                        r'(d+)s*' + TIMES + r's*(d+)s*' + TIMES + r's*(d+)',
                        text,
                    )
                if rep:
                    params['repeat'] = [int(rep[1]), int(rep[2]), int(rep[3])]
                if re.search(r'周期(?!性)', text) and not re.search(r'非周期', text):
                    params['periodic'] = True
                emit(index, 'pmg_bulk', 'new', params, name=mat[1])
                continue

        if re.search(r'atomman', text, re.I) and re.search(r'位错', text):
            mat = re.search(
                r'(?:建立|构建|生成|创建)s*([A-Z][a-z]?)s*(?:刃型|螺型|edge|screw)?s*位错',
                text,
                re.I,
            )
            if not mat:
                mat = re.search(r'([A-Z][a-z]?)s*(?:刃型|螺型)s*位错', text)
            if not mat:
                mat = re.search(r'atomman.{0,40}?([A-Z][a-z]?)s*(?:刃型|螺型|位错)', text, re.I)
            if mat:
                character = 'edge'
                if re.search(r'螺型|screw', text, re.I):
                    character = 'screw'
                elif re.search(r'刃型|edge', text, re.I):
                    character = 'edge'
                params = {'material': mat[1], 'character': character}
                size = re.search(
                    r'尺寸s*' + N + r's*' + TIMES + r's*' + N + r's*' + TIMES + r's*' + N + r's*Å',
                    text,
                )
                if size:
                    params['size'] = [_f(size[1]), _f(size[2]), _f(size[3])]
                for key, pat in (
                    ('C11', r'C11s*=s*' + N),
                    ('C12', r'C12s*=s*' + N),
                    ('C44', r'C44s*=s*' + N),
                ):
                    m = re.search(pat, text, re.I)
                    if m:
                        params[key] = _f(m[1])
                place = re.search(r'(?:上方|之上|表面间距)s*' + N + r's*Å', text)
                if place:
                    params['gap'] = _f(place[1]); params['axis'] = 'z'; params['side'] = 1
                emit(index, 'am_dislocation', 'new', params, name=mat[1])
                continue

        if re.search(r'atomman', text, re.I) and '空位' in text:
            m = re.search(r'在\s*([A-Z][a-z]?)(?:薄膜|组件)?', text)
            film = m[1] if m else None
            if interface_name and film:
                target = interface_name + ':' + film
            elif film:
                target = film
            else:
                target = last_new or 'component_2'
            emit(index, 'am_vacancy', target, {})
            continue

        if re.search(r'ASE', text, re.I) and re.search(r'球形孔|挖出|挖掉|孔洞', text):
            radius = re.search(r'半径\s*' + N + r'\s*Å', text)
            elem = re.search(r'只删除\s*([A-Z][a-z]?)\s*原子|删除\s*([A-Z][a-z]?)\s*原子', text)
            if radius:
                if elem:
                    el = elem[1] or elem[2]
                    target = (interface_name + ':' + el) if interface_name else el
                else:
                    target = last_new or 'component_2'
                emit(index, 'crop_region', target, {'shape': 'sphere', 'keep': 'outside', 'radius': _f(radius[1])})
                continue

        bulk = re.search(
            r'Atomsk.{0,100}?(\d+)\s*' + TIMES + r'\s*(\d+)\s*' + TIMES + r'\s*(\d+)\s*个常规晶胞的\s*(?:FCC\s*)?([A-Z][a-z]?)',
            text, re.I)
        if not bulk:
            bulk = re.search(
                r'Atomsk.{0,80}?(\d+)\s*' + TIMES + r'\s*(\d+)\s*' + TIMES + r'\s*(\d+).{0,40}?([A-Z][a-z]?)(?:块体|晶体|超胞|纳米块)',
                text, re.I)
        if bulk:
            nx, ny, nz, element = bulk.group(1), bulk.group(2), bulk.group(3), bulk.group(4)
            params = {'material': element, 'repeat': [int(nx), int(ny), int(nz)], 'periodic': False}
            place = re.search(r'(?:上方|之上|表面间距)\s*' + N + r'\s*Å', text)
            if place:
                params['gap'] = _f(place[1]); params['axis'] = 'z'; params['side'] = 1
            emit(index, 'atomsk_bulk', 'new', params, name=element)
            rot_trans(index, text, element)
            continue

        if re.search(r'ASE', text, re.I) and re.search(r'平移|旋转', text):
            target = last_new or (bulk_names[-1] if bulk_names else 'Al')
            named = re.search(r'将\s*([A-Z][a-z]?)\s*组件', text)
            if named: target = named[1]
            if rot_trans(index, text, target):
                continue

        named = re.search(r'将\s*([A-Z][a-z]?)\s*组件', text)
        if named and re.search(r'旋转|平移', text):
            if rot_trans(index, text, named[1]):
                continue

        if re.search(r'LAMMPS|正弦|波纹|z_new|sin', text, re.I) and re.search(r'正弦|sin|位移|波纹|z_new', text, re.I):
            parsed = parse_wave(text)
            if parsed:
                emit(index, 'wave', 'all', {'amplitude': parsed[0], 'wavelength': parsed[1]})
                continue
            if re.search(r'LAMMPS', text, re.I):
                covered.add(index); continue

        if re.search(r'导出|输出', text) and re.search(r'XYZ|LAMMPS|lmp|xyz|atomic\s*data', text, re.I):
            did = False
            if re.search(r'XYZ|xyz|扩展\s*XYZ', text):
                emit(index, 'export', 'all', {'format': 'xyz'}); did = True
            if re.search(r'LAMMPS|lmp|atomic\s*data', text, re.I):
                emit(index, 'export', 'all', {'format': 'lammps-data'}); did = True
            if did: continue

        if re.search(
            r'^(?:\d+\.\s*)?(?:请|不要|不能|不得|不使用|不运行|不做|未指定|保存|报告|验证|显示|检查|'
            r'其他原子保持|每一步都|添加新组件|局部操作|发生错误|如果某一步|采用非周期|'
            r'输出\s*LAMMPS|导出\s*LAMMPS|必须实际执行|在右侧显示|坐标与长度|这一步只|晶格常数和)',
            text):
            covered.add(index); continue

        if re.search(r'创建|构建|生成|建立|删除|空位|平移|旋转|裁剪|导出|嵌入|弛豫|界面|块体|波|薄板|挖出|挖掉', text):
            return None

    if not operations:
        return None
    builders = {o['op'] for o in operations} & {'pmg_interface', 'pmg_slab', 'pmg_bulk', 'am_dislocation', 'atomsk_bulk'}
    if not builders:
        return None
    ops = {o['op'] for o in operations}
    if ops == {'pmg_interface', 'am_vacancy', 'atomsk_bulk', 'translate', 'wave'}:
        return None
    if not (ops & {'pmg_slab', 'crop_region', 'rotate'} or len([o for o in operations if o['op']=='atomsk_bulk']) >= 2):
        if 'pmg_slab' not in ops and 'crop_region' not in ops and 'rotate' not in ops:
            return None

    for item in operations:
        if item['op'] == 'atomsk_bulk':
            if item['params'].get('axis') not in (None, 'z'): return None
            if item['params'].get('gap') is not None and item['params'].get('side') != 1: return None

    plan = {
        'summary': '按原文编译点名软件的分步指令，由 pymatgen / atomman / Atomsk / ASE / LAMMPS 分工后在同一结构中整合。',
        'operations': operations, 'questions': [], 'assumptions': [], 'decomposition': [],
    }
    from tool_planner import validate
    validate(plan)
    requirements = []
    for item, indices in zip(operations, sources):
        req = {
            'kind': 'operation', 'source_index': indices[0],
            'quote': '；'.join(fragments[j] for j in indices),
            'op': item['op'], 'target': item['target'],
            'params': copy.deepcopy(item['params']), 'origin': 'literal_parser',
        }
        if item.get('name'): req['name'] = item['name']
        requirements.append(req)
    for index, text in enumerate(fragments):
        if index not in covered:
            requirements.append({
                'kind': 'review', 'source_index': index, 'quote': text,
                'op': '', 'target': '', 'params': {}, 'origin': 'unmapped_literal'})
    return plan, requirements, []
