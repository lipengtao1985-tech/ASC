"""Small, executable adaptations of CAVS/ICME LAMMPS tutorials; originals remain on the official site.

ASC builds reduced atomistic geometries with Atomsk. Controlled LAMMPS templates do not
execute arbitrary downloaded input decks. Energy, MD loading, and polymer workflows from
the tutorials are documented honestly and are not claimed as completed simulations.
"""
BASE = 'https://www.cavs.msstate.edu/icme/code/lammps/'
INDEX = BASE + 'material_models/tutorials.php'
CATEGORY = 'CAVS教程 · 分步实例'
REVIEWED = '2026-12-26'

# Full catalog: every tutorials.php modeling entry (videos/external links excluded).
# status: structure = Atomsk recipe registered; documented = listed in-software, not auto-built.
CATALOG = [
    dict(id='cavs_al_cell', title='Al FCC 晶胞（内聚能教程结构）', status='structure',
         source_url=BASE+'tutorials/lammps/tutorial1.php',
         also=['tutorials/lammps/tutorial2.php'],
         simulation='不执行内聚能/晶格常数能量扫描；仅生成 Al FCC 几何。'),
    dict(id='cavs_al_tension', title='Al <100> 单晶拉伸几何', status='structure',
         source_url=BASE+'tutorials/lammps/uniaxial_tension.php',
         simulation='不执行 MD 拉伸与成核；仅生成缩小超胞并可施加几何应变。'),
    dict(id='cavs_al_compression', title='Al <100> 单晶压缩几何', status='structure',
         source_url=BASE+'tutorials/lammps/compression.php',
         simulation='不执行 MD 压缩；仅生成缩小超胞并可施加几何应变。'),
    dict(id='cavs_al_sigma5', title='Al Σ5(310) 对称倾转晶界', status='structure',
         source_url=BASE+'tutorials/lammps/help3.php',
         simulation='不执行晶界能量最小化与平移扫描；仅生成缩小双晶几何。'),
    dict(id='cavs_fe_stgb', title='Fe 对称倾转晶界（断裂教程结构）', status='structure',
         source_url=BASE+'tutorials/lammps/fracture.php',
         simulation='不执行断裂加载与应力输出；仅生成缩小 Fe BCC 双晶初始结构。'),
    dict(id='cavs_al_stacking', title='Al FCC 层错初始构型', status='structure',
         source_url=BASE+'tutorials/lammps/stacking.php',
         simulation='不计算层错能曲线；仅生成 {111} 面相对位移几何。'),
    dict(id='cavs_mg_nanowire', title='Mg HCP 圆柱纳米线', status='structure',
         source_url=BASE+'tutorials/lammps/nanowire.php',
         simulation='不执行纳米线 MD 变形；仅生成缩小圆柱几何。'),
    dict(id='cavs_ni_al_bilayer', title='Ni/Al FCC 双层结构', status='structure',
         source_url=BASE+'tutorials/lammps/bi-layer.php',
         simulation='不自动弛豫界面；共格近似使用共用晶格常数，需后续用适用势弛豫。'),
    dict(id='cavs_cu_vacancy', title='Cu FCC 空位结构', status='structure',
         source_url=BASE+'tutorials/lammps/vacancy.php',
         simulation='不计算空位形成能；仅删除原子生成空位几何。'),
    dict(id='cavs_cu_interstitial', title='Cu FCC 间隙结构', status='structure',
         source_url=BASE+'tutorials/lammps/interstitial.php',
         simulation='不计算间隙形成能；仅插入间隙原子几何。'),
    dict(id='cavs_ni_isf', title='Ni FCC 本征层错几何', status='structure',
         source_url=BASE+'material_models/LAMMPS_intrinsic.php',
         simulation='不计算本征层错能；仅生成相对位移几何。'),
    dict(id='cavs_al_edge', title='Al FCC 刃型位错对（迁移率教程相关结构）', status='structure',
         source_url=BASE+'material_models/LAMMPS_dislocation.php',
         simulation='原教程使用外部生成的 BCC Ta 位错构型；此处改为 ASC 可构建的 Al FCC 刃型位错对，不执行位错迁移率 MD。'),
    dict(id='cavs_al_gb_research', title='Al 晶界生成（研究页缩小结构）', status='structure',
         source_url=BASE+'atomistic_research/metals/aluminum_grain.php',
         simulation='研究页强调多自由度扫描与能量最小化；此处提供 Σ5 风格缩小双晶，不执行扫描。'),
    dict(id='cavs_al_disloc_nuc', title='Al 单晶位错成核用超胞', status='structure',
         source_url=BASE+'atomistic_research/metals/aluminum_dislocation.php',
         simulation='不执行拉伸成核 MD；结构与单轴拉伸教程同类，缩小尺寸。'),
    dict(id='cavs_mg_gb', title='Mg HCP 双晶粒界面（缩小）', status='structure',
         source_url=BASE+'atomistic_research/metals/magnesium_grain.php',
         simulation='不执行平移/重叠删除能量扫描；仅生成双晶粒初始几何。'),
    dict(id='cavs_mg_tension', title='Mg HCP 单晶拉伸几何', status='structure',
         source_url=BASE+'atomistic_research/metals/magnesium_uniaxial.php',
         simulation='索引列出该页，抓取时返回 404；仍提供缩小 Mg HCP 超胞与几何应变，不执行 MD。'),
    dict(id='cavs_cu_gb_index', title='Cu 晶界（索引指向 Al 晶界页）', status='documented',
         source_url=BASE+'atomistic_research/metals/aluminum_grain.php',
         simulation='tutorials.php 中 “Grain Boundary Generation of Cu” 链接与 Al 晶界页相同，未提供独立 Cu 脚本；请使用 Al Σ5/晶界示例或自建 Cu 双晶。不编造独立 Cu 输入。'),
    dict(id='cavs_polymer_chain', title='聚合物链行为（文档）', status='documented',
         source_url=BASE+'tutorials/lammps/polymer.php',
         simulation='ASC/Atomsk 不自动生成聚合物链；本条仅保留来源与说明，不提供可执行结构配方。'),
    dict(id='cavs_amorphous_deform', title='无定形聚合物变形（文档）', status='documented',
         source_url=BASE+'atomistic_research/polymers/amorphous.php',
         simulation='不执行聚合物变形脚本；ASC 无受控聚合物力场建模路径。'),
    dict(id='cavs_amorphous_gen', title='聚乙烯无定形生成器（文档）', status='documented',
         source_url=BASE+'tutorials/processing/amorphousGenerator.php',
         simulation='不运行外部无定形链生成器；请在官网获取原流程。'),
]

def register(models, seed, orientation, expand, stage, field, model):
    sources = {c['id']: c for c in CATALOG if c['status'] == 'structure'}

    def add(key, title, steps, note):
        meta = sources[key]
        caution = (
            'CAVS/ICME 教程的缩小尺寸改编；原始教程仍在官网。'
            + meta['simulation']
            + ' 不复制教程输入脚本全文。参数不是材料数据库。'
        )
        model(key, title, CATEGORY, note, steps, caution)
        m = models[-1]
        m['source_url'] = meta['source_url']
        m['adaptation'] = note
        m['simulation_status'] = meta['simulation']
        m['reviewed'] = REVIEWED
        m['catalog_index'] = INDEX
        for s in m['steps']:
            s['source_url'] = m['source_url']

    add('cavs_al_cell', 'Al FCC 晶胞（内聚能教程结构）',
        [seed('fcc', 'Al', 4.05, fixed=True), expand(nx=2, ny=2, nz=2)],
        '教程1/2：铝 FCC 晶胞与扩胞，便于检查原子数与晶格；能量扫描不在此执行。')

    add('cavs_al_tension', 'Al <100> 单晶拉伸几何',
        [seed('fcc', 'Al', 4.05, fixed=True),
         orientation('[100] [010] [001]', True),
         expand(nx=6, ny=6, nz=6),
         stage('strain', '施加几何拉伸应变', '正值拉伸；仅改变几何，不替代势函数加载。',
               [field('direction', '应变分量', 'x', 'choice', choices=['x', 'y', 'z']),
                field('epsilon', '工程应变', 0.02, minimum=-0.5, maximum=0.5),
                field('nu', '泊松比（单轴）', 0.0, minimum=0, maximum=0.49)],
               source='option_deform.html')],
        '单轴拉伸教程的缩小超胞；默认 6×6×6，可调几何应变。')

    add('cavs_al_compression', 'Al <100> 单晶压缩几何',
        [seed('fcc', 'Al', 4.05, fixed=True),
         orientation('[100] [010] [001]', True),
         expand(nx=6, ny=6, nz=6),
         stage('strain', '施加几何压缩应变', '负值压缩；仅改变几何。',
               [field('direction', '应变分量', 'x', 'choice', choices=['x', 'y', 'z']),
                field('epsilon', '工程应变', -0.02, minimum=-0.5, maximum=0.5),
                field('nu', '泊松比（单轴）', 0.0, minimum=0, maximum=0.49)],
               source='option_deform.html')],
        '单轴压缩教程的缩小超胞；默认压缩应变 -0.02。')

    add('cavs_al_sigma5', 'Al Σ5(310) 对称倾转晶界',
        [stage('cavs_sigma5_a', '建立上晶粒（Σ5 取向）',
               'FCC Al，X=[031], Y=[0-13], Z=[100]，再沿晶向扩胞。',
               [field('a', '晶格常数 a / Å', 4.05),
                field('nx', 'X 重复', 2, 'int', 1, 40),
                field('ny', 'Y 重复', 4, 'int', 1, 40),
                field('nz', 'Z 重复', 2, 'int', 1, 40)],
               source='mode_create.html'),
         stage('cavs_sigma5_b', '建立下晶粒（镜像倾转取向）',
               'X=[03-1], Y=[013], Z=[100]。',
               [field('nx', 'X 重复', 2, 'int', 1, 40),
                field('ny', 'Y 重复', 4, 'int', 1, 40),
                field('nz', 'Z 重复', 2, 'int', 1, 40)],
               source='mode_create.html'),
         stage('cavs_merge_y', '沿 Y 拼接双晶', '合并上下晶粒；周期边界处还有一个界面。', source='mode_merge.html'),
         stage('cavs_clean', '清理晶界重叠', '删除过近原子；阈值需小于最近邻。',
               [field('distance', '重叠阈值 / Å', 0.5)], source='option_rmd.html')],
        'Help3 Σ5(310) STGB 的 Atomsk 改编：双取向创建后拼接，尺寸缩小。')

    add('cavs_fe_stgb', 'Fe 对称倾转晶界（断裂教程结构）',
        [stage('cavs_fe_a', '建立 Fe BCC 上晶粒', '简化对称倾转取向，缩小尺寸。',
               [field('a', '晶格常数 a / Å', 2.86),
                field('nx', 'X 重复', 4, 'int', 1, 40),
                field('ny', 'Y 重复', 6, 'int', 1, 40),
                field('nz', 'Z 重复', 4, 'int', 1, 40)],
               source='mode_create.html'),
         stage('cavs_fe_b', '建立 Fe BCC 下晶粒', '反向倾转取向。',
               [field('nx', 'X 重复', 4, 'int', 1, 40),
                field('ny', 'Y 重复', 6, 'int', 1, 40),
                field('nz', 'Z 重复', 4, 'int', 1, 40)],
               source='mode_create.html'),
         stage('cavs_merge_y', '沿 Y 拼接双晶', '合并为含晶界的初始结构。', source='mode_merge.html'),
         stage('cavs_clean', '清理晶界重叠', '删除过近原子。',
               [field('distance', '重叠阈值 / Å', 0.5)], source='option_rmd.html')],
        '断裂教程所需 Fe 晶界的几何起点；原教程的删除远区原子与拉伸加载不执行。')

    add('cavs_al_stacking', 'Al FCC 层错初始构型',
        [seed('fcc', 'Al', 4.05, fixed=True),
         orientation('[11-2] [111] [1-10]', True),
         expand(nx=4, ny=6, nz=3),
         stage('fault', '施加层间相对位移', '沿 {111} 对上半晶体施加 a/6<112> 位移。',
               [field('plane', '切割 Y / Ly', 0.51, minimum=0.05, maximum=0.95)],
               source='option_shift.html')],
        '层错能曲线教程的几何起点；缩小尺寸。')

    add('cavs_mg_nanowire', 'Mg HCP 圆柱纳米线',
        [seed('hcp', 'Mg', 3.21, 5.21, True),
         expand(nx=12, ny=12, nz=10),
         stage('cavs_cylinder', '裁剪圆柱纳米线', '沿 Z 保留圆柱，删除柱外原子。',
               [field('radius', '半径 / Å', 8.0)], source='option_select.html'),
         stage('vacuum_xy', '增加横向真空', '扩大 X/Y 盒子并居中。',
               [field('vacuum', '新增真空总厚度 / Å', 20)], source='option_cell.html')],
        '纳米线变形教程的 Mg HCP 圆柱几何；半径与扩胞可调。')

    add('cavs_ni_al_bilayer', 'Ni/Al FCC 双层结构',
        [seed('fcc', 'Ni', 3.52, fixed=True),
         expand(nx=5, ny=5, nz=3),
         stage('cavs_cell_b', '建立 Al 层晶胞', '第二层 Al；共格近似使用 Ni 的晶格常数。',
               [field('species', '第二相元素', 'Al', 'text'),
                field('a', '共用晶格常数 a / Å', 3.52)],
               source='mode_create.html'),
         stage('cavs_expand_b', '扩展第二相', '与第一相相同的面内重复与层厚。', source='option_duplicate.html'),
         stage('cavs_merge_z', '沿 Z 拼接双层', '合并两层。', source='mode_merge.html')],
        'Ni/Al 双层教程改编：共格近似；原教程分区使用 3.52 与 4.05。')

    add('cavs_cu_vacancy', 'Cu FCC 空位结构',
        [seed('fcc', 'Cu', 3.615, fixed=True),
         expand(nx=4, ny=4, nz=4),
         stage('vacancy', '引入空位', '随机删除指定数量原子。',
               [field('number', '删除原子数', 1, 'int', 1, 100000)],
               source='option_rmatom.html')],
        '空位形成能教程的结构部分；默认 4×4×4 超胞删 1 个原子。')

    add('cavs_cu_interstitial', 'Cu FCC 间隙结构',
        [seed('fcc', 'Cu', 3.615, fixed=True),
         expand(nx=4, ny=4, nz=4),
         stage('interstitial', '插入间隙原子', '在参考原子附近四面体位置插入。',
               [field('species', '插入元素', 'Cu', 'text'),
                field('index', '参考原子编号', 1, 'int', 1, 100000000)],
               source='option_addatom.html')],
        '间隙形成能教程的结构部分。')

    add('cavs_ni_isf', 'Ni FCC 本征层错几何',
        [seed('fcc', 'Ni', 3.52, fixed=True),
         orientation('[11-2] [111] [1-10]', True),
         expand(nx=4, ny=6, nz=3),
         stage('fault', '施加本征层错位移', 'a/6<112> 相对位移。',
               [field('plane', '切割 Y / Ly', 0.51, minimum=0.05, maximum=0.95)],
               source='option_shift.html')],
        '本征层错能教程的几何起点。')

    add('cavs_al_edge', 'Al FCC 刃型位错对（迁移率教程相关结构）',
        [seed('fcc', 'Al', 4.05, fixed=True),
         orientation('[1-10] [111] [-1-12]', True),
         expand(nx=8, ny=6, nz=4),
         stage('cavs_edge_pair', '植入异号刃型位错对', '位错线沿 Z，切割面法向 Y；柏氏矢量 a/√2。',
               [field('x1', '第一条位错 X / Lx', 0.35, minimum=0.05, maximum=0.95),
                field('x2', '第二条位错 X / Lx', 0.65, minimum=0.05, maximum=0.95),
                field('y', '位错 Y / Ly', 0.51, minimum=0.05, maximum=0.95),
                field('nu', '泊松比', 0.34, minimum=0.01, maximum=0.49)],
               source='option_disloc.html'),
         stage('wrap', '包裹周期坐标', '映射回周期晶胞。', source='option_wrap.html')],
        '位错迁移率教程相关的可构建结构；原 Ta BCC 外部构型不照搬。')

    add('cavs_al_gb_research', 'Al 晶界生成（研究页缩小结构）',
        [stage('cavs_sigma5_a', '建立上晶粒', '与 Σ5 教程相同的取向族，便于对照。',
               [field('a', '晶格常数 a / Å', 4.05),
                field('nx', 'X 重复', 2, 'int', 1, 40),
                field('ny', 'Y 重复', 4, 'int', 1, 40),
                field('nz', 'Z 重复', 2, 'int', 1, 40)],
               source='mode_create.html'),
         stage('cavs_sigma5_b', '建立下晶粒', '镜像倾转取向。',
               [field('nx', 'X 重复', 2, 'int', 1, 40),
                field('ny', 'Y 重复', 4, 'int', 1, 40),
                field('nz', 'Z 重复', 2, 'int', 1, 40)],
               source='mode_create.html'),
         stage('cavs_merge_y', '沿 Y 拼接', '双晶界面。', source='mode_merge.html'),
         stage('cavs_clean', '清理重叠', '删除过近原子。',
               [field('distance', '重叠阈值 / Å', 0.5)], source='option_rmd.html')],
        'Al 晶界研究页的可执行缩小结构；完整自由度扫描见官网。')

    add('cavs_al_disloc_nuc', 'Al 单晶位错成核用超胞',
        [seed('fcc', 'Al', 4.05, fixed=True),
         orientation('[100] [010] [001]', True),
         expand(nx=6, ny=6, nz=6)],
        '位错成核研究脚本对应的单晶超胞；加载过程不执行。')

    add('cavs_mg_gb', 'Mg HCP 双晶粒界面（缩小）',
        [seed('hcp', 'Mg', 3.21, 5.21, True),
         stage('cavs_bicrystal', '构建双晶粒', '两晶粒绕 Z 反向旋转，界面法向 X。',
               [field('lx', '盒子 X / Å', 40),
                field('ly', '盒子 Y / Å', 40),
                field('lz', '盒子 Z / Å', 30),
                field('angle', '两晶粒总转角 / 度', 30, minimum=0.01, maximum=180)],
               source='mode_polycrystal.html'),
         stage('wrap', '包裹周期坐标', '映射回周期晶胞。', source='option_wrap.html'),
         stage('cavs_clean', '清理重叠', '删除过近原子。',
               [field('distance', '重叠阈值 / Å', 1.5)], source='option_rmd.html')],
        'Mg 晶界研究页的缩小双晶初始结构。')

    add('cavs_mg_tension', 'Mg HCP 单晶拉伸几何',
        [seed('hcp', 'Mg', 3.21, 5.21, True),
         expand(nx=6, ny=6, nz=6),
         stage('strain', '施加几何拉伸应变', '仅改变几何。',
               [field('direction', '应变分量', 'z', 'choice', choices=['x', 'y', 'z']),
                field('epsilon', '工程应变', 0.02, minimum=-0.5, maximum=0.5),
                field('nu', '泊松比（单轴）', 0.0, minimum=0, maximum=0.49)],
               source='option_deform.html')],
        '索引中的 Mg 单轴条目；官网页曾 404，结构按 HCP Mg 常规建模提供。')


def command(key, p, previous, out, summary, lookup):
    """Return Atomsk argv for cavs_* stages. lookup(name) resolves prior outputs / params."""
    import math
    if key == 'cavs_sigma5_a':
        return ['--create', 'fcc', p['a'], 'Al', 'orient', '[031]', '[0-13]', '[100]',
                '-duplicate', p['nx'], p['ny'], p['nz'], out]
    if key == 'cavs_sigma5_b':
        return ['--create', 'fcc', lookup('a_from_sigma5_a'), 'Al', 'orient', '[03-1]', '[013]', '[100]',
                '-duplicate', p['nx'], p['ny'], p['nz'], out]
    if key == 'cavs_fe_a':
        return ['--create', 'bcc', p['a'], 'Fe', 'orient', '[001]', '[1-10]', '[110]',
                '-duplicate', p['nx'], p['ny'], p['nz'], out]
    if key == 'cavs_fe_b':
        return ['--create', 'bcc', lookup('a_from_fe_a'), 'Fe', 'orient', '[001]', '[-110]', '[110]',
                '-duplicate', p['nx'], p['ny'], p['nz'], out]
    if key == 'cavs_merge_y':
        return ['--merge', 'y', 2, lookup('merge_left'), lookup('merge_right'), out]
    if key == 'cavs_merge_z':
        return ['--merge', 'z', 2, lookup('merge_left'), lookup('merge_right'), out]
    if key == 'cavs_cylinder':
        dims = summary('dimensions')
        if p['radius'] >= min(dims[0], dims[1]) / 2:
            raise ValueError('圆柱半径必须小于当前盒子横向半宽。')
        return [previous, '-select', 'out', 'cylinder', 'z', '0.5*box', '0.5*box', p['radius'],
                '-rmatom', 'select', out]
    if key == 'cavs_cell_b':
        sp = p['species'].split()
        if len(sp) != 1:
            raise ValueError('第二相请填写单个元素符号。')
        return ['--create', 'fcc', p['a']] + sp + [out]
    if key == 'cavs_expand_b':
        e = lookup('expand_params')
        return [lookup('cell_b'), '-duplicate', e['nx'], e['ny'], e['nz'], out]
    if key == 'cavs_edge_pair':
        if abs(p['x1'] - p['x2']) < 0.05:
            raise ValueError('两条位错位置过近；请增加间距。')
        b = lookup('lattice_a') / math.sqrt(2)
        args = [previous]
        for x, sign in [(p['x1'], 1), (p['x2'], -1)]:
            args += ['-dislocation', f'{x}*box', f"{p['y']}*box", 'edge', 'z', 'y', sign * b, p['nu']]
        args += [out]
        return args
    if key == 'cavs_clean':
        if p['distance'] <= 0:
            raise ValueError('重叠阈值必须为正。')
        return [previous, '-remove-doubles', p['distance'], out]
    raise ValueError('未知 CAVS 步骤 ' + key)
