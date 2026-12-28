"""Deterministic compiler for short mixed named-tool build scripts.

Compiles requests that explicitly name pymatgen / atomman / Atomsk / ASE / LAMMPS
with concrete geometry numbers. The long polycrystal_cnt script stays in
explicit_workflow. Negative constraints such as 「不要弛豫」remain review text.

Supports the classic five-op interface+vacancy script, and same-task combinations
that include pymatgen bulk crystals (pmg_bulk) and atomman dislocations
(am_dislocation) together with Atomsk / ASE / LAMMPS steps.
"""
import copy
import re

N = r'([+\u2212-]?\d+(?:\.\d+)?)'
TIMES = r'[xX\u00d7*]'


def _f(value):
    text = str(value).replace('\u2212', '-').replace('−', '-')
    return float(text)


def compile_mixed_tools(query):
    """Return (plan, requirements, repairs) or None when this pattern does not apply."""
    lower = query.lower()
    named = sum(1 for word in ('pymatgen', 'atomman', 'atomsk', 'lammps') if word in lower)
    if re.search(r'\bASE\b|使用\s*ASE|用\s*ASE', query):
        named += 1
    if named < 3 and '混合调用' not in query:
        return None
    if 'polycrystal_cnt' in query:
        return None

    fragments = [part.strip() for part in re.split(r'[。；;\n]+', query) if part.strip()]
    operations = []
    sources = []
    covered = set()
    bulk_name = None
    interface_name = None
    last_builder = None

    def emit(index, op, target, params, name=None):
        nonlocal last_builder
        item = {'op': op, 'target': target, 'params': dict(params)}
        if name:
            item['name'] = name
        operations.append(item)
        sources.append([index])
        covered.add(index)
        if op in {'pmg_interface', 'pmg_slab', 'pmg_bulk', 'am_dislocation', 'atomsk_bulk'}:
            last_builder = name or op
        return item

    for index, text in enumerate(fragments):
        if re.search(r'(?:不要|不必|无需|禁止|不做).{0,12}(?:弛豫|能量最小化|最小化)', text):
            continue
        # Bare intro only; do not swallow a glued first step such as 「新模型：先用pymatgen…」.
        if re.match(r'^(?:请)?(?:混合调用工具创建|创建一个新模型|新建一个模型|实际构建)[:：]?$', text):
            covered.add(index)
            continue

        interface = re.search(
            r'([A-Z][a-z]?)\((\d)(\d)(\d)\).{0,24}([A-Z][a-z]?)\((\d)(\d)(\d)\)',
            text,
        )
        if re.search(r'pymatgen|共格界面', text, re.I) and interface:
            groups = interface.groups()
            params = {
                'material': groups[0],
                'film': groups[4],
                'miller': list(map(int, groups[1:4])),
                'film_miller': list(map(int, groups[5:8])),
                'periodic': False,
            }
            thickness = re.search(r'各厚\s*' + N + r'\s*Å', text)
            if not thickness:
                thickness = re.search(r'厚度(?:均为|为)\s*' + N + r'\s*Å', text)
            if thickness:
                value = _f(thickness[1])
                params['thickness'] = value
                params['film_thickness'] = value
            gap = re.search(r'界面间距\s*' + N + r'\s*Å', text)
            if gap:
                params['gap'] = _f(gap[1])
            strain = re.search(r'应变不超过\s*' + N + r'\s*%', text)
            if strain:
                params['max_strain'] = _f(strain[1]) / 100.0
            interface_name = 'interface'
            emit(index, 'pmg_interface', 'new', params, name=interface_name)
            continue

        # pymatgen bulk crystal (not slab/interface)
        if (
            re.search(r'pymatgen', text, re.I)
            and re.search(r'晶体|块体|超胞', text)
            and not re.search(r'界面|薄板|表面薄板|共格', text)
        ):
            mat = re.search(
                r'(?:建立|构建|生成|创建)\s*([A-Z][a-z]?(?:[A-Z][a-z]?\d*)?)\s*(?:晶体|块体|超胞)',
                text,
            )
            if not mat:
                mat = re.search(
                    r'pymatgen.{0,40}?([A-Z][a-z]?(?:[A-Z][a-z]?\d*)?)\s*(?:晶体|块体|超胞)',
                    text,
                    re.I,
                )
            if mat:
                params = {'material': mat[1], 'periodic': False}
                rep = re.search(
                    r'(?:晶格)?重复\s*(\d+)\s*' + TIMES + r'\s*(\d+)\s*' + TIMES + r'\s*(\d+)',
                    text,
                )
                if not rep:
                    rep = re.search(
                        r'(\d+)\s*' + TIMES + r'\s*(\d+)\s*' + TIMES + r'\s*(\d+)',
                        text,
                    )
                if rep:
                    params['repeat'] = [int(rep[1]), int(rep[2]), int(rep[3])]
                if re.search(r'周期(?!性)', text) and not re.search(r'非周期', text):
                    params['periodic'] = True
                emit(index, 'pmg_bulk', 'new', params, name=mat[1])
                continue

        # atomman independent dislocation
        if re.search(r'atomman', text, re.I) and re.search(r'位错', text):
            mat = re.search(
                r'(?:建立|构建|生成|创建)\s*([A-Z][a-z]?)\s*(?:刃型|螺型|edge|screw)?\s*位错',
                text,
                re.I,
            )
            if not mat:
                mat = re.search(r'([A-Z][a-z]?)\s*(?:刃型|螺型)\s*位错', text)
            if not mat:
                mat = re.search(r'atomman.{0,40}?([A-Z][a-z]?)\s*(?:刃型|螺型|位错)', text, re.I)
            if mat:
                character = 'edge'
                if re.search(r'螺型|screw', text, re.I):
                    character = 'screw'
                elif re.search(r'刃型|edge', text, re.I):
                    character = 'edge'
                params = {'material': mat[1], 'character': character}
                size = re.search(
                    r'尺寸\s*' + N + r'\s*' + TIMES + r'\s*' + N + r'\s*' + TIMES + r'\s*' + N + r'\s*Å',
                    text,
                )
                if size:
                    params['size'] = [_f(size[1]), _f(size[2]), _f(size[3])]
                for key, pat in (
                    ('C11', r'C11\s*=\s*' + N),
                    ('C12', r'C12\s*=\s*' + N),
                    ('C44', r'C44\s*=\s*' + N),
                ):
                    m = re.search(pat, text, re.I)
                    if m:
                        params[key] = _f(m[1])
                place = re.search(r'(?:上方|之上)\s*' + N + r'\s*Å', text)
                if place:
                    params['gap'] = _f(place[1])
                    params['axis'] = 'z'
                    params['side'] = 1
                emit(index, 'am_dislocation', 'new', params, name=mat[1])
                continue

        if re.search(r'atomman', text, re.I) and '空位' in text:
            film = None
            match = re.search(r'在([A-Z][a-z]?)(?:薄膜)?中心', text)
            if match:
                film = match[1]
            if interface_name and film:
                target = interface_name + ':' + film
            else:
                target = 'component_2'
            emit(index, 'am_vacancy', target, {})
            continue

        bulk = re.search(
            r'Atomsk.{0,48}?(\d+)\s*' + TIMES + r'\s*(\d+)\s*' + TIMES + r'\s*(\d+).{0,24}?([A-Z][a-z]?)(?:块体|晶体|超胞)',
            text,
            re.I,
        )
        if not bulk:
            bulk = re.search(
                r'Atomsk.{0,48}?([A-Z][a-z]?)(?:块体|晶体|超胞).{0,24}?(\d+)\s*' + TIMES + r'\s*(\d+)\s*' + TIMES + r'\s*(\d+)',
                text,
                re.I,
            )
            if bulk:
                element, nx, ny, nz = bulk.group(1), bulk.group(2), bulk.group(3), bulk.group(4)
            else:
                element = nx = ny = nz = None
        else:
            nx, ny, nz, element = bulk.group(1), bulk.group(2), bulk.group(3), bulk.group(4)
        if element and nx:
            params = {
                'material': element,
                'repeat': [int(nx), int(ny), int(nz)],
                'periodic': False,
            }
            place = re.search(r'(?:上方|之上)\s*' + N + r'\s*Å', text)
            if place:
                params['gap'] = _f(place[1])
                params['axis'] = 'z'
                params['side'] = 1
            bulk_name = element
            emit(index, 'atomsk_bulk', 'new', params, name=bulk_name)
            continue

        if re.search(r'ASE', text, re.I) and '平移' in text:
            axis_match = re.search(r'沿\s*([XYZxyz])\s*方向', text)
            dist_match = re.search(r'平移\s*' + N + r'\s*Å', text)
            if axis_match and dist_match:
                vector = [0.0, 0.0, 0.0]
                vector['xyz'.index(axis_match[1].lower())] = _f(dist_match[1])
                target = bulk_name or last_builder or 'Al'
                named = re.search(r'将\s*([A-Z][a-z]?)\s*(?:块|组件|薄膜)?', text)
                if named:
                    target = named[1]
                emit(index, 'translate', target, {'vector': vector})
                continue

        if re.search(r'LAMMPS|正弦', text, re.I) and re.search(r'正弦|sin|位移', text, re.I):
            amp = re.search(r'振幅\s*' + N + r'\s*Å', text)
            wave = re.search(r'波长\s*' + N + r'\s*Å', text)
            if amp and wave:
                emit(index, 'wave', 'all', {
                    'amplitude': _f(amp[1]),
                    'wavelength': _f(wave[1]),
                })
                continue

        if re.search(
            r'^(?:\d+\.\s*)?(?:请|不要|不能|不得|不使用|不运行|不做|未指定|保存|报告|验证|显示|检查|其他原子保持)',
            text,
        ):
            continue

        if re.search(r'创建|构建|生成|建立|删除|空位|平移|旋转|裁剪|导出|嵌入|弛豫|界面|块体|波|晶体|位错', text):
            return None

    if not operations:
        return None
    ops = {item['op'] for item in operations}
    builders = ops & {'pmg_interface', 'pmg_slab', 'pmg_bulk', 'am_dislocation', 'atomsk_bulk'}
    if not builders:
        return None
    if len(operations) < 2:
        return None

    for item in operations:
        if item['op'] == 'atomsk_bulk':
            if item['params'].get('axis') not in (None, 'z'):
                return None
            if item['params'].get('gap') is not None and item['params'].get('side') != 1:
                return None
        if item['op'] == 'pmg_interface' and 'vacuum' in item['params']:
            return None

    assumptions = []
    if 'am_dislocation' in ops and len(builders) > 1:
        assumptions.append(
            'atomman 位错组件沿位错线周期；与其他独立组件放入同一任务时，合并为共享有限非周期盒（保留几何，不保留位错线周期边界）。'
        )

    plan = {
        'summary': '按原文编译点名软件的分步指令，由 pymatgen / atomman / Atomsk / ASE / LAMMPS 分工后在同一结构中整合。',
        'operations': operations,
        'questions': [],
        'assumptions': assumptions,
        'decomposition': [],
    }
    from tool_planner import validate
    validate(plan)

    requirements = []
    for item, indices in zip(operations, sources):
        req = {
            'kind': 'operation',
            'source_index': indices[0],
            'quote': '；'.join(fragments[j] for j in indices),
            'op': item['op'],
            'target': item['target'],
            'params': copy.deepcopy(item['params']),
            'origin': 'literal_parser',
        }
        if item.get('name'):
            req['name'] = item['name']
        requirements.append(req)
    for index, text in enumerate(fragments):
        if index not in covered:
            requirements.append({
                'kind': 'review',
                'source_index': index,
                'quote': text,
                'op': '',
                'target': '',
                'params': {},
                'origin': 'unmapped_literal',
            })
    return plan, requirements, []
