"""Official-site example adaptations for every modeling package ASC integrates.

Original tutorials remain on the official sites. ASC registers reduced atomistic
geometries that can be built with the portable Atomsk path (and, where noted,
with ASE / pymatgen / atomman adapters when those packages are installed).

Energy minimization, MD loading, and electronic-structure workflows from the
tutorials are documented honestly and are not claimed as completed simulations.
"""
from __future__ import annotations

REVIEWED = '2026-12-28'

# status: structure = Atomsk recipe registered; documented = listed in-software, not auto-built.
CATALOG = [
    # ---- Atomsk (https://atomsk.univ-lille.fr/) ----
    dict(id='io_atomsk_si_sphere', title='Si 金刚石纳米球（Atomsk 官网）', status='structure',
         package='Atomsk',
         source_url='https://atomsk.univ-lille.fr/tutorial_Si_sphere.php',
         simulation='不执行表面弛豫；仅按官网步骤生成缩小 Si 球几何。'),
    dict(id='io_atomsk_cuta', title='Ta 基底上的 Cu 半球（Atomsk 官网）', status='structure',
         package='Atomsk',
         source_url='https://atomsk.univ-lille.fr/tutorial_CuTa.php',
         simulation='不弛豫 Cu/Ta 界面；仅生成缩小基底+半球初始几何。'),
    dict(id='io_atomsk_cnt', title='单壁碳纳米管（Atomsk 官网）', status='structure',
         package='Atomsk',
         source_url='https://atomsk.univ-lille.fr/tutorial_nanotubes.php',
         simulation='官网纳米管教程的缩小管段；不执行力学加载。'),
    dict(id='io_atomsk_polyx', title='三维多晶（Atomsk 官网）', status='structure',
         package='Atomsk',
         source_url='https://atomsk.univ-lille.fr/tutorial_polycrystal.php',
         simulation='Voronoi 初始多晶；不保证平衡晶界。'),
    dict(id='io_atomsk_al_edge', title='Al FCC 刃型位错（Atomsk 官网）', status='structure',
         package='Atomsk',
         source_url='https://atomsk.univ-lille.fr/tutorial_Al_edge.php',
         simulation='各向同性弹性位移场初始模型；需后续弛豫与 DXA。'),
    dict(id='io_atomsk_stacking', title='FCC 层错（Atomsk 官网）', status='structure',
         package='Atomsk',
         source_url='https://atomsk.univ-lille.fr/tutorial_stackingfault.php',
         simulation='几何层错初始构型；不计算层错能。'),
    dict(id='io_atomsk_vacancy', title='点缺陷空位（Atomsk 官网）', status='structure',
         package='Atomsk',
         source_url='https://atomsk.univ-lille.fr/tutorial_pointdefects.php',
         simulation='仅删除原子生成空位几何；不计算形成能。'),
    dict(id='io_atomsk_orient', title='定向 Al 超胞（Atomsk 官网）', status='structure',
         package='Atomsk',
         source_url='https://atomsk.univ-lille.fr/tutorial_orient.php',
         simulation='仅构造定向超胞几何。'),
    # ---- ASE (https://wiki.fysik.dtu.dk/ase/ , https://ase-lib.org/) ----
    dict(id='io_ase_bulk_cu', title='ASE bulk：FCC Cu 晶体', status='structure',
         package='ASE',
         source_url='https://gitlab.com/ase/ase/-/blob/master/ase/build/bulk.py',
         also=['https://wiki.fysik.dtu.dk/ase/', 'https://ase-lib.org/'],
         simulation='对应 ase.build.bulk；ASC 用 Atomsk 生成等价 FCC 几何，本机有 ASE 时可对照。'),
    dict(id='io_ase_nanotube', title='ASE nanotube：单壁碳管', status='structure',
         package='ASE',
         source_url='https://gitlab.com/ase/ase/-/blob/master/ase/build/tube.py',
         also=['https://wiki.fysik.dtu.dk/ase/', 'https://ase-lib.org/'],
         simulation='对应 ase.build.nanotube；ASC 生成缩小开口管段。'),
    dict(id='io_ase_graphene', title='ASE graphene：石墨烯片', status='structure',
         package='ASE',
         source_url='https://gitlab.com/ase/ase/-/blob/master/ase/build/surface.py',
         also=['https://wiki.fysik.dtu.dk/ase/', 'https://ase-lib.org/'],
         simulation='对应 ase.build.graphene / 表面构建；ASC 生成单层石墨片并加真空。'),
    dict(id='io_ase_fcc111', title='ASE fcc111：Cu(111) 表面', status='structure',
         package='ASE',
         source_url='https://gitlab.com/ase/ase/-/blob/master/ase/build/surface.py',
         also=['https://wiki.fysik.dtu.dk/ase/', 'https://ase-lib.org/'],
         simulation='对应 ase.build.fcc111；ASC 用定向+真空生成 (111) 薄板，不做吸附/弛豫。'),
    # ---- pymatgen (https://pymatgen.org/) ----
    dict(id='io_pmg_spacegroup_cu', title='pymatgen：Fm-3m Cu 晶胞', status='structure',
         package='pymatgen',
         source_url='https://pymatgen.org/pymatgen.core.html',
         also=['https://pymatgen.org/usage.html', 'https://materialsproject.github.io/pymatgen/'],
         simulation='对应 Structure.from_spacegroup 思路；ASC 用 FCC Cu 几何等价实现。可选 pymatgen 适配器 pmg_bulk。'),
    dict(id='io_pmg_slab111', title='pymatgen：Cu(111) 薄板', status='structure',
         package='pymatgen',
         source_url='https://pymatgen.org/pymatgen.core.html',
         also=['https://pymatgen.org/usage.html', 'https://materialsproject.github.io/pymatgen/'],
         simulation='对应 SlabGenerator 表面薄板思路；ASC 生成缩小 (111) 薄板。可选 pmg_slab。'),
    dict(id='io_pmg_interface', title='pymatgen：共格界面双层（文档化结构）', status='structure',
         package='pymatgen',
         source_url='https://pymatgen.org/pymatgen.analysis.interfaces.html',
         also=['https://pymatgen.org/usage.html'],
         simulation='界面匹配搜索的简化共格双层；不声称最优匹配。可选 pmg_interface。'),
    # ---- atomman / NIST (https://www.ctcms.nist.gov/potentials/atomman/) ----
    dict(id='io_am_al_edge', title='atomman：Al 刃型位错（NIST 教程）', status='structure',
         package='atomman',
         source_url='https://www.ctcms.nist.gov/potentials/atomman/tutorial/4._Defect_creation_and_analysis.html',
         also=['https://www.ctcms.nist.gov/potentials/atomman/',
               'https://www.ctcms.nist.gov/potentials/atomman/tutorial/4.6._Dislocation_analysis_tools.html'],
         simulation='NIST atomman 缺陷教程相关几何；ASC 生成缩小 Al 刃型位错对。可选 am_dislocation。'),
    dict(id='io_am_vacancy', title='atomman：空位缺陷（NIST 教程）', status='structure',
         package='atomman',
         source_url='https://www.ctcms.nist.gov/potentials/atomman/tutorial/4._Defect_creation_and_analysis.html',
         also=['https://www.ctcms.nist.gov/potentials/atomman/'],
         simulation='仅生成含空位的超胞几何；不计算形成能。可选 am_vacancy。'),
    # ---- LAMMPS official docs ----
    dict(id='io_lmp_fcc_box', title='LAMMPS：lattice + create_atoms 盒子', status='structure',
         package='LAMMPS',
         source_url='https://docs.lammps.org/latest/create_atoms.html',
         also=['https://docs.lammps.org/latest/lattice.html'],
         simulation='对应 lattice fcc + create_atoms box；ASC 生成等价 FCC 超胞，不运行 LAMMPS 输入脚本。'),
    dict(id='io_lmp_sphere', title='LAMMPS：region sphere 颗粒', status='structure',
         package='LAMMPS',
         source_url='https://docs.lammps.org/latest/region.html',
         also=['https://docs.lammps.org/latest/create_atoms.html',
               'https://docs.lammps.org/latest/lattice.html'],
         simulation='对应 region sphere + create_atoms region；ASC 用母体裁剪生成球，不执行任意 LAMMPS 脚本。'),
    # Documented-only entries (cannot be faithfully auto-built as ASC recipes yet)
    dict(id='io_doc_pmg_molecule', title='pymatgen Molecule 读写（仅文档）', status='documented',
         package='pymatgen',
         source_url='https://pymatgen.org/usage.html',
         simulation='分子对象 I/O 教程；ASC 当前建模入口以晶体/纳米结构为主，不自动构建任意分子。'),
    dict(id='io_doc_ase_molecule', title='ASE molecule 数据库（仅文档）', status='documented',
         package='ASE',
         source_url='https://gitlab.com/ase/ase/-/blob/master/ase/build/molecule.py',
         also=['https://wiki.fysik.dtu.dk/ase/', 'https://ase-lib.org/'],
         simulation='ASE 分子库例子；ASC 不自动抓取 G2 分子集。'),
    dict(id='io_doc_lmp_minimize', title='LAMMPS minimize 弛豫（仅文档）', status='documented',
         package='LAMMPS',
         source_url='https://docs.lammps.org/latest/minimize.html',
         simulation='需要经验势与完整输入；ASC 受控模板仅对已核验势开放，不把官网脚本当作可执行方案。'),
]

CATEGORY = '官网教程 · 分步实例'
INDEX = {
    'Atomsk': 'https://atomsk.univ-lille.fr/tutorials.php',
    'ASE': 'https://wiki.fysik.dtu.dk/ase/',
    'pymatgen': 'https://pymatgen.org/',
    'atomman': 'https://www.ctcms.nist.gov/potentials/atomman/',
    'LAMMPS': 'https://docs.lammps.org/',
}


def _meta(key):
    for item in CATALOG:
        if item['id'] == key:
            return item
    raise KeyError(key)


def register(models, seed, orientation, expand, stage, field, model):
    """Register structure recipes into model_recipes.MODELS."""
    wrap = stage('wrap', '包裹周期坐标', '将原子映射回周期晶胞；不改变模拟程序中的边界类型。', source='option_wrap.html')
    clean = stage('clean', '清理晶界重叠', '删除距离小于阈值的重叠原子。', [field('distance', '重叠阈值 / Å', 1.5)], source='option_rmd.html')

    def add(key, title, steps, note):
        meta = _meta(key)
        caution = (
            f"{meta['package']} 官网例子的缩小尺寸改编；原始教程仍在官网。"
            + meta['simulation']
            + ' 不复制教程脚本全文。参数不是材料数据库，输出需进一步弛豫与结构分析。'
        )
        model(key, title, CATEGORY, note, steps, caution)
        m = models[-1]
        m['source_url'] = meta['source_url']
        m['package'] = meta['package']
        m['adaptation'] = note
        m['simulation_status'] = meta['simulation']
        m['reviewed'] = REVIEWED
        m['catalog_index'] = INDEX.get(meta['package'])
        if meta.get('also'):
            m['also_urls'] = list(meta['also'])
        for s in m['steps']:
            s['source_url'] = m['source_url']

    # Atomsk Si sphere (reduced vs 30x30x30 / r=70)
    add('io_atomsk_si_sphere', 'Si 金刚石纳米球（Atomsk 官网）',
        [seed('diamond', 'Si', 5.431, fixed=True),
         expand(nx=8, ny=8, nz=8),
         stage('shape', '裁出球形纳米颗粒', '删除球外原子；球心取盒心。',
               [field('radius', '球半径 / Å', 8)],
               source='option_select.html')],
        '官网 Si 球教程：金刚石晶胞 → 扩胞 → 球形裁剪；尺寸缩小便于学习。')

    # Atomsk Cu half-sphere on Ta (reduced)
    add('io_atomsk_cuta', 'Ta 基底上的 Cu 半球（Atomsk 官网）',
        [stage('io_ta_sub', '建立 BCC Ta 基底', '取向 [1-10]/[001]/[110]，(110) 表面朝上。',
               [field('a', 'Ta 晶格常数 a / Å', 3.31),
                field('nx', 'X 重复', 6, 'int', 1, 40),
                field('ny', 'Y 重复', 8, 'int', 1, 40),
                field('nz', 'Z 重复', 3, 'int', 1, 40)],
               source='mode_create.html'),
         stage('io_cu_half', '建立 FCC Cu 半球', '取向使 (111) 贴合基底；球心在 Z=0 形成半球。',
               [field('a', 'Cu 晶格常数 a / Å', 3.61),
                field('nx', 'X 重复', 6, 'int', 1, 40),
                field('ny', 'Y 重复', 8, 'int', 1, 40),
                field('nz', 'Z 重复', 4, 'int', 1, 40),
                field('radius', '球半径 / Å', 10)],
               source='option_select.html'),
         stage('io_merge_z', '沿 Z 拼接基底与半球', '堆叠 Ta 与 Cu；界面未弛豫。',
               source='mode_merge.html')],
        '官网 Cu/Ta 教程的缩小改编：定向 Ta 基底 + Cu 半球 + 沿 Z 合并。')

    # Atomsk nanotube
    add('io_atomsk_cnt', '单壁碳纳米管（Atomsk 官网）',
        [stage('tube', '创建石墨纳米管', '按手性指数生成单壁管段。',
               [field('bond', 'C-C 键长 / Å', 1.42),
                field('m', '手性指数 m', 6, 'int', 0, 40),
                field('n', '手性指数 n', 6, 'int', 0, 40),
                field('species', '元素', 'C', 'text')],
               source='mode_create.html'),
         stage('length', '沿管轴延长', '沿 Z 重复管段。',
               [field('nz', '沿管轴重复数', 3, 'int', 1, 40)],
               source='option_duplicate.html'),
         stage('tube_vacuum', '添加横向真空', '在垂直管轴方向加入隔离真空。',
               [field('vacuum', '横向真空总厚度 / Å', 16)],
               source='option_add-atom.html')],
        '官网 nanotubes 教程的缩小 (6,6) 管段。')

    # Atomsk polycrystal
    add('io_atomsk_polyx', '三维多晶（Atomsk 官网）',
        [seed('fcc', 'Al', 4.05, fixed=True),
         stage('grains', 'Voronoi 多晶填充', '随机节点填充。',
               [field('lx', '盒子 X / Å', 40),
                field('ly', '盒子 Y / Å', 40),
                field('lz', '盒子 Z / Å', 40),
                field('grains', '晶粒数', 4, 'int', 2, 64)],
               source='mode_polycrystal.html'),
         wrap, clean],
        '官网 polycrystal 教程的缩小 Al 多晶。')

    # Atomsk Al edge
    add('io_atomsk_al_edge', 'Al FCC 刃型位错（Atomsk 官网）',
        [seed('fcc', 'Al', 4.05, fixed=True),
         orientation('[1-10] [111] [-1-12]', True),
         expand(nx=8, ny=6, nz=4),
         stage('io_edge', '植入刃型位错对', '异号刃型位错对；柏氏矢量沿 X。',
               [field('x1', '位错1 相对 X', 0.30, minimum=0.05, maximum=0.95),
                field('x2', '位错2 相对 X', 0.70, minimum=0.05, maximum=0.95),
                field('y', '滑移面相对 Y', 0.50, minimum=0.05, maximum=0.95),
                field('nu', '泊松比', 0.33, minimum=0.0, maximum=0.49)],
               source='option_dislocation.html'),
         wrap],
        '官网 Al_edge 教程的缩小刃型位错对。')

    # Atomsk stacking fault
    add('io_atomsk_stacking', 'FCC 层错（Atomsk 官网）',
        [seed('fcc', 'Al', 4.05, fixed=True),
         orientation('[11-2] [111] [1-10]', True),
         expand(nx=4, ny=8, nz=4),
         stage('fault', '施加层错位移', '在指定 {111} 面上方平移。',
               [field('plane', '滑移面相对 Y', 0.50, minimum=0.05, maximum=0.95)],
               source='option_shift.html'),
         wrap],
        '官网 stackingfault 教程的缩小层错几何。')

    # Atomsk point defect vacancy
    add('io_atomsk_vacancy', '点缺陷空位（Atomsk 官网）',
        [seed('fcc', 'Cu', 3.615, fixed=True),
         expand(nx=4, ny=4, nz=4),
         stage('vacancy', '随机删除原子生成空位', '官网点缺陷教程的空位几何。',
               [field('number', '空位数', 1, 'int', 1, 100)],
               source='option_rmatom.html')],
        '官网 pointdefects 教程的空位几何缩小版。')

    # Atomsk orient
    add('io_atomsk_orient', '定向 Al 超胞（Atomsk 官网）',
        [seed('fcc', 'Al', 4.05, fixed=True),
         orientation('[110] [001] [1-10]', True),
         expand(nx=4, ny=4, nz=4)],
        '官网 orient 教程：指定立方晶向后扩胞。')

    # ASE bulk Cu
    add('io_ase_bulk_cu', 'ASE bulk：FCC Cu 晶体',
        [seed('fcc', 'Cu', 3.6, fixed=True),
         expand(nx=3, ny=3, nz=3)],
        'ase.build.bulk("Cu", "fcc") 的等价缩小超胞；默认 a=3.6 与 ASE 示例常用值一致。')

    # ASE nanotube
    add('io_ase_nanotube', 'ASE nanotube：单壁碳管',
        [stage('tube', '创建碳纳米管', '手性与 ase.build.nanotube 对应。',
               [field('bond', 'C-C 键长 / Å', 1.42),
                field('m', '手性指数 m', 6, 'int', 0, 40),
                field('n', '手性指数 n', 6, 'int', 0, 40),
                field('species', '元素', 'C', 'text')],
               source='mode_create.html'),
         stage('length', '沿管轴延长', '沿 Z 重复。',
               [field('nz', '沿管轴重复数', 2, 'int', 1, 40)],
               source='option_duplicate.html'),
         stage('tube_vacuum', '添加横向真空', '隔离管与周期像。',
               [field('vacuum', '横向真空总厚度 / Å', 12)],
               source='option_add-atom.html')],
        'ase.build.nanotube(6,6,length=2) 的等价缩小管段。')

    # ASE graphene
    add('io_ase_graphene', 'ASE graphene：石墨烯片',
        [seed('graphite', 'C', 2.46, 6.7, True),
         stage('monolayer', '截取单层', '去掉多余石墨层，保留单层。', source='option_cut.html'),
         expand(nx=4, ny=4, nz=1),
         stage('vacuum_z', '添加法向真空', '沿 Z 加入真空。',
               [field('vacuum', '真空总厚度 / Å', 15)],
               source='option_add-atom.html')],
        'ase.build.graphene 思路的单层片；ASC 用石墨晶格+真空实现。')

    # ASE fcc111
    add('io_ase_fcc111', 'ASE fcc111：Cu(111) 表面',
        [seed('fcc', 'Cu', 3.615, fixed=True),
         orientation('[11-2] [111] [1-10]', True),
         expand(nx=4, ny=3, nz=4),
         stage('vacuum_z', '添加 (111) 法向真空', '形成自由表面薄板。',
               [field('vacuum', '真空总厚度 / Å', 15)],
               source='option_add-atom.html')],
        'ase.build.fcc111 的等价定向薄板；未放置吸附物。')

    # pymatgen spacegroup Cu
    add('io_pmg_spacegroup_cu', 'pymatgen：Fm-3m Cu 晶胞',
        [seed('fcc', 'Cu', 3.6, fixed=True),
         expand(nx=2, ny=2, nz=2)],
        'Structure.from_spacegroup("Fm-3m", ...) 思路的 FCC Cu；装有 pymatgen 时也可用 pmg_bulk。')

    # pymatgen slab
    add('io_pmg_slab111', 'pymatgen：Cu(111) 薄板',
        [seed('fcc', 'Cu', 3.615, fixed=True),
         orientation('[11-2] [111] [1-10]', True),
         expand(nx=3, ny=4, nz=3),
         stage('vacuum_z', '添加表面真空', 'SlabGenerator 风格的真空层。',
               [field('vacuum', '真空总厚度 / Å', 12)],
               source='option_add-atom.html')],
        'SlabGenerator (111) 思路的缩小薄板；装有 pymatgen 时也可用 pmg_slab。')

    # pymatgen interface simplified bilayer
    add('io_pmg_interface', 'pymatgen：共格界面双层（文档化结构）',
        [seed('fcc', 'Ni', 3.52, fixed=True),
         expand(nx=4, ny=4, nz=3),
         stage('io_cell_b', '建立第二相 FCC 晶胞', '与基底共用近似晶格常数（共格近似）。',
               [field('species', '第二相元素', 'Al', 'text'),
                field('a', '晶格常数 a / Å', 3.52)],
               source='mode_create.html'),
         stage('io_expand_b', '扩展第二相', '与基底相同重复数。',
               [field('nx', 'X 重复', 4, 'int', 1, 40),
                field('ny', 'Y 重复', 4, 'int', 1, 40),
                field('nz', 'Z 重复', 3, 'int', 1, 40)],
               source='option_duplicate.html'),
         stage('io_merge_z', '沿 Z 合并为双层', '简化共格界面；未做应变匹配搜索。',
               source='mode_merge.html')],
        'pymatgen 界面分析的简化共格双层；完整匹配请用 pmg_interface 适配器。')

    # atomman Al edge
    add('io_am_al_edge', 'atomman：Al 刃型位错（NIST 教程）',
        [seed('fcc', 'Al', 4.05, fixed=True),
         orientation('[1-10] [111] [-1-12]', True),
         expand(nx=8, ny=6, nz=4),
         stage('io_edge', '植入刃型位错对', 'NIST 教程相关的 FCC 刃型几何。',
               [field('x1', '位错1 相对 X', 0.30, minimum=0.05, maximum=0.95),
                field('x2', '位错2 相对 X', 0.70, minimum=0.05, maximum=0.95),
                field('y', '滑移面相对 Y', 0.50, minimum=0.05, maximum=0.95),
                field('nu', '泊松比', 0.33, minimum=0.0, maximum=0.49)],
               source='option_dislocation.html'),
         wrap],
        'atomman 缺陷教程相关的 Al 刃型位错对；装有 atomman 时也可用 am_dislocation。')

    # atomman vacancy
    add('io_am_vacancy', 'atomman：空位缺陷（NIST 教程）',
        [seed('fcc', 'Al', 4.05, fixed=True),
         expand(nx=4, ny=4, nz=4),
         stage('vacancy', '删除原子生成空位', '生成空位几何。',
               [field('number', '空位数', 1, 'int', 1, 100)],
               source='option_rmatom.html')],
        'atomman 缺陷教程相关的空位几何；装有 atomman 时也可用 am_vacancy。')

    # LAMMPS create_atoms box
    add('io_lmp_fcc_box', 'LAMMPS：lattice + create_atoms 盒子',
        [seed('fcc', 'Cu', 3.615, fixed=True),
         expand(nx=5, ny=5, nz=5)],
        'docs.lammps.org lattice/create_atoms 盒子填充的等价 FCC 超胞。')

    # LAMMPS region sphere
    add('io_lmp_sphere', 'LAMMPS：region sphere 颗粒',
        [seed('fcc', 'Cu', 3.615, fixed=True),
         expand(nx=8, ny=8, nz=8),
         stage('shape', '按球形区域保留原子', '对应 region sphere + create_atoms region。',
               [field('radius', '球半径 / Å', 8)],
               source='option_select.html')],
        'LAMMPS region/create_atoms 球形区域的 Atomsk 等价实现。')


def command(key, p, previous, out, summary, lookup):
    """Return Atomsk argv for io_* custom stages."""
    import math

    if key == 'io_ta_sub':
        return ['--create', 'bcc', p['a'], 'Ta', 'orient', '[1-10]', '[001]', '[110]',
                '-duplicate', p['nx'], p['ny'], p['nz'], out]

    if key == 'io_cu_half':
        if p['radius'] <= 0:
            raise ValueError('球半径必须为正。')
        return ['--create', 'fcc', p['a'], 'Cu', 'orient', '[11-2]', '[1-10]', '[111]',
                '-duplicate', p['nx'], p['ny'], p['nz'],
                '-select', 'out', 'sphere', '0.5*box', '0.5*box', '0.0', p['radius'],
                '-rmatom', 'select', out]

    if key == 'io_merge_z':
        return ['--merge', 'z', 2, lookup('merge_left'), lookup('merge_right'), out]

    if key == 'io_edge':
        if abs(p['x1'] - p['x2']) < 0.05:
            raise ValueError('两条位错位置过近；请增加间距。')
        b = lookup('lattice_a') / math.sqrt(2)
        args = [previous]
        for x, sign in [(p['x1'], 1), (p['x2'], -1)]:
            args += ['-dislocation', f'{x}*box', f"{p['y']}*box", 'edge', 'z', 'y', sign * b, p['nu']]
        args += [out]
        return args

    if key == 'io_cell_b':
        sp = str(p['species']).split()
        if len(sp) != 1:
            raise ValueError('第二相请填写单个元素符号。')
        return ['--create', 'fcc', p['a']] + sp + [out]

    if key == 'io_expand_b':
        return [lookup('cell_b'), '-duplicate', p['nx'], p['ny'], p['nz'], out]

    raise ValueError('未知官网集成步骤 ' + key)



def catalog_for_methods():
    """Compact catalog for modeling_methods.retrieve."""
    return [
        {
            'id': c['id'],
            'title': c['title'],
            'status': c['status'],
            'package': c['package'],
            'source_url': c['source_url'],
            'simulation': c['simulation'],
        }
        for c in CATALOG
    ]
