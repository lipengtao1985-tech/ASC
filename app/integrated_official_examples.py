"""Official-site example adaptations for every modeling package ASC integrates.

Original tutorials remain on the official sites. ASC registers reduced atomistic
geometries that can be selected as in-software examples.

When a native adapter exists (ASE / pymatgen / atomman), prefer that engine and
record it. Atomsk-owned tutorials run on Atomsk. LAMMPS lattice/region examples
keep Atomsk-equivalent geometry and are labeled honestly — ASC does not execute
LAMMPS create_atoms for those catalog entries. OVITO examples that only document
Python pipelines stay documented-only; ASC structure exports still use OVITO I/O
when available.

Energy minimization, MD loading, and electronic-structure workflows from the
tutorials are documented honestly and are not claimed as completed simulations.
"""
from __future__ import annotations

import json

REVIEWED = '2026-12-28'

# status: structure = recipe registered; documented = listed in-software, not auto-built.
# preferred_engine: engine ASC should use when building this example.
# recipe_engine: engine used by the Atomsk-stage recipe path (often Atomsk even for ASE/pymatgen catalog entries).
CATALOG = [
    # ---- Atomsk (https://atomsk.univ-lille.fr/) ----
    dict(id='io_atomsk_si_sphere', title='Si 金刚石纳米球（Atomsk 官网）', status='structure',
         package='Atomsk', preferred_engine='Atomsk', recipe_engine='Atomsk',
         source_url='https://atomsk.univ-lille.fr/tutorial_Si_sphere.php',
         simulation='不执行表面弛豫；仅按官网步骤生成缩小 Si 球几何。'),
    dict(id='io_atomsk_cuta', title='Ta 基底上的 Cu 半球（Atomsk 官网）', status='structure',
         package='Atomsk', preferred_engine='Atomsk', recipe_engine='Atomsk',
         source_url='https://atomsk.univ-lille.fr/tutorial_CuTa.php',
         simulation='不弛豫 Cu/Ta 界面；仅生成缩小基底+半球初始几何。'),
    dict(id='io_atomsk_cnt', title='单壁碳纳米管（Atomsk 官网）', status='structure',
         package='Atomsk', preferred_engine='Atomsk', recipe_engine='Atomsk',
         source_url='https://atomsk.univ-lille.fr/tutorial_nanotubes.php',
         simulation='官网纳米管教程的缩小管段；不执行力学加载。'),
    dict(id='io_atomsk_polyx', title='三维多晶（Atomsk 官网）', status='structure',
         package='Atomsk', preferred_engine='Atomsk', recipe_engine='Atomsk',
         source_url='https://atomsk.univ-lille.fr/tutorial_polycrystal.php',
         simulation='Voronoi 初始多晶；不保证平衡晶界。'),
    dict(id='io_atomsk_al_edge', title='Al FCC 刃型位错（Atomsk 官网）', status='structure',
         package='Atomsk', preferred_engine='Atomsk', recipe_engine='Atomsk',
         source_url='https://atomsk.univ-lille.fr/tutorial_Al_edge.php',
         simulation='各向同性弹性位移场初始模型；需后续弛豫与 DXA。'),
    dict(id='io_atomsk_al_screw', title='Al FCC 螺型位错（Atomsk 官网）', status='structure',
         package='Atomsk', preferred_engine='Atomsk', recipe_engine='Atomsk',
         source_url='https://atomsk.univ-lille.fr/tutorial_Al_screw.php',
         simulation='官网 Al_screw 教程的缩小螺型位错几何；需后续弛豫与分析。'),
    dict(id='io_atomsk_stacking', title='FCC 层错（Atomsk 官网）', status='structure',
         package='Atomsk', preferred_engine='Atomsk', recipe_engine='Atomsk',
         source_url='https://atomsk.univ-lille.fr/tutorial_stackingfault.php',
         simulation='几何层错初始构型；不计算层错能。'),
    dict(id='io_atomsk_vacancy', title='点缺陷空位（Atomsk 官网）', status='structure',
         package='Atomsk', preferred_engine='Atomsk', recipe_engine='Atomsk',
         source_url='https://atomsk.univ-lille.fr/tutorial_pointdefects.php',
         simulation='仅删除原子生成空位几何；不计算形成能。'),
    dict(id='io_atomsk_orient', title='定向 Al 超胞（Atomsk 官网）', status='structure',
         package='Atomsk', preferred_engine='Atomsk', recipe_engine='Atomsk',
         source_url='https://atomsk.univ-lille.fr/tutorial_orient.php',
         also=['https://atomsk.univ-lille.fr/tutorial_unitcells.php'],
         simulation='仅构造定向超胞几何。'),
    # ---- ASE (https://docs.ase-lib.org/) ----
    dict(id='io_ase_bulk_cu', title='ASE bulk：FCC Cu 晶体', status='structure',
         package='ASE', preferred_engine='ASE', recipe_engine='Atomsk',
         source_url='https://docs.ase-lib.org/ase/build/build.html',
         also=['https://ase-lib.org/', 'https://wiki.fysik.dtu.dk/ase/'],
         simulation='正常选用本例子时通过 tools 路线调用 ase.build.bulk（ASE）。'),
    dict(id='io_ase_nanotube', title='ASE nanotube：单壁碳管', status='structure',
         package='ASE', preferred_engine='ASE', recipe_engine='Atomsk',
         source_url='https://docs.ase-lib.org/ase/build/build.html',
         also=['https://ase-lib.org/'],
         simulation='正常选用本例子时通过 tools 路线调用 ase.build.nanotube（ASE）。'),
    dict(id='io_ase_graphene', title='ASE graphene：石墨烯片', status='structure',
         package='ASE', preferred_engine='ASE', recipe_engine='Atomsk',
         source_url='https://docs.ase-lib.org/ase/build/surface.html',
         also=['https://docs.ase-lib.org/ase/build/build.html'],
         simulation='正常选用本例子时通过 tools 路线调用 ase.build.graphene（ASE）。'),
    dict(id='io_ase_fcc111', title='ASE fcc111：Cu(111) 表面', status='structure',
         package='ASE', preferred_engine='ASE', recipe_engine='Atomsk',
         source_url='https://docs.ase-lib.org/ase/build/surface.html',
         simulation='正常选用本例子时通过 tools 路线调用 ase.build.fcc111（ASE）；未放置吸附物。'),
    # ---- pymatgen (https://pymatgen.org/) ----
    dict(id='io_pmg_spacegroup_cu', title='pymatgen：Fm-3m Cu 晶胞', status='structure',
         package='pymatgen', preferred_engine='pymatgen', recipe_engine='Atomsk',
         source_url='https://pymatgen.org/usage.html',
         also=['https://pymatgen.org/pymatgen.core.html'],
         simulation='正常选用本例子时通过 tools 路线调用 pmg_bulk（pymatgen）。'),
    dict(id='io_pmg_slab111', title='pymatgen：Cu(111) 薄板', status='structure',
         package='pymatgen', preferred_engine='pymatgen', recipe_engine='Atomsk',
         source_url='https://pymatgen.org/pymatgen.core.surface.html',
         also=['https://pymatgen.org/usage.html'],
         simulation='正常选用本例子时通过 tools 路线调用 pmg_slab（pymatgen）。'),
    dict(id='io_pmg_interface', title='pymatgen：共格界面双层', status='structure',
         package='pymatgen', preferred_engine='pymatgen', recipe_engine='Atomsk',
         source_url='https://pymatgen.org/pymatgen.analysis.interfaces.html',
         simulation='正常选用本例子时通过 tools 路线调用 pmg_interface（pymatgen）。'),
    # ---- atomman (NIST) ----
    dict(id='io_am_al_edge', title='atomman：Al 刃型位错（NIST 教程）', status='structure',
         package='atomman', preferred_engine='atomman', recipe_engine='Atomsk',
         source_url='https://www.ctcms.nist.gov/potentials/atomman/tutorial/4.9._Dislocation_configurations_generator.html',
         also=['https://www.ctcms.nist.gov/potentials/atomman/'],
         simulation='正常选用本例子时通过 tools 路线调用 am_dislocation（atomman）。'),
    dict(id='io_am_vacancy', title='atomman：空位缺陷（NIST 教程）', status='structure',
         package='atomman', preferred_engine='atomman', recipe_engine='Atomsk',
         source_url='https://www.ctcms.nist.gov/potentials/atomman/tutorial/4._Defect_creation_and_analysis.html',
         also=['https://www.ctcms.nist.gov/potentials/atomman/'],
         simulation='正常选用本例子时通过 tools 路线先 atomsk_bulk 再调用 am_vacancy（atomman）。'),
    # ---- LAMMPS docs (geometry equivalents) ----
    dict(id='io_lmp_fcc_box', title='LAMMPS：lattice + create_atoms 盒子', status='structure',
         package='LAMMPS', preferred_engine='Atomsk', recipe_engine='Atomsk',
         source_url='https://docs.lammps.org/latest/create_atoms.html',
         also=['https://docs.lammps.org/lattice.html'],
         simulation='官网 lattice/create_atoms 盒子填充的概念例子；ASC 用 Atomsk/atomsk_bulk 生成等价 FCC 超胞，不执行 LAMMPS create_atoms。'),
    dict(id='io_lmp_sphere', title='LAMMPS：region sphere 颗粒', status='structure',
         package='LAMMPS', preferred_engine='Atomsk', recipe_engine='Atomsk',
         source_url='https://docs.lammps.org/region.html',
         also=['https://docs.lammps.org/latest/create_atoms.html'],
         simulation='官网 region sphere 概念例子；ASC 用 Atomsk 球形裁剪生成等价几何，不执行 LAMMPS region/create_atoms。'),
    # ---- OVITO (docs / I/O) ----
    dict(id='io_doc_ovito_pipeline', title='OVITO：数据流水线与修饰器（仅文档）', status='documented',
         package='OVITO', preferred_engine='OVITO',
         source_url='https://docs.ovito.org/python/introduction/examples/index.html',
         also=['https://docs.ovito.org/'],
         simulation='OVITO 官方 Python 示例以分析/可视化流水线为主；ASC 不把这些脚本当作自动建模方案执行。'),
    dict(id='io_doc_ovito_export', title='OVITO：结构导出（仅文档，运行时 I/O）', status='documented',
         package='OVITO', preferred_engine='OVITO',
         source_url='https://docs.ovito.org/reference/file_formats/file_formats_output.html',
         simulation='ASC 在 tools 路线写出 LAMMPS data 时调用 OVITO 导出；本条只说明官网文件格式文档，不是独立建模例子。'),

    dict(id='io_link_atomsk_twin', title='Al (111) 孪晶界（链接已有官网改编）', status='linked',
         package='Atomsk', preferred_engine='Atomsk', links_model='official_twin',
         source_url='https://atomsk.univ-lille.fr/tutorial_twin.php',
         simulation='ASC 已有 official_twin 模型对应 Atomsk 孪晶教程；在此收录官网链接，不重复注册菜谱。'),
    dict(id='io_link_atomsk_box_pillar', title='Au 基底方柱（链接已有官网改编）', status='linked',
         package='Atomsk', preferred_engine='Atomsk', links_model='official_box_pillar',
         source_url='https://atomsk.univ-lille.fr/tutorial_nanopillars.php',
         simulation='ASC 已有 official_box_pillar / cylinder / array 模型对应纳米柱教程。'),
    dict(id='io_link_atomsk_cylinder_pillar', title='Au 基底圆柱（链接已有官网改编）', status='linked',
         package='Atomsk', preferred_engine='Atomsk', links_model='official_cylinder_pillar',
         source_url='https://atomsk.univ-lille.fr/tutorial_nanopillars.php',
         simulation='对应 Atomsk 圆柱纳米柱教程；使用已有 official_cylinder_pillar。'),
    dict(id='io_link_atomsk_bicrystal', title='双晶粒晶界（链接已有模型）', status='linked',
         package='Atomsk', preferred_engine='Atomsk', links_model='bicrystal',
         source_url='https://atomsk.univ-lille.fr/tutorial_bicrystal.php',
         simulation='ASC 通用 bicrystal 模型覆盖双晶/倾转晶界几何；对应 Atomsk bicrystal 教程概念。'),
    dict(id='io_link_atomsk_loop', title='FCC 滑移位错环（链接已有模型）', status='linked',
         package='Atomsk', preferred_engine='Atomsk', links_model='loop',
         source_url='https://atomsk.univ-lille.fr/tutorial_Al_loop.php',
         simulation='ASC 已有 loop 模型对应 Atomsk Al 滑移位错环教程的缩小几何。'),
    dict(id='io_link_atomsk_graphene', title='石墨烯单层（链接已有模型）', status='linked',
         package='Atomsk', preferred_engine='Atomsk', links_model='graphene',
         source_url='https://atomsk.univ-lille.fr/tutorial_nanotubes.php',
         simulation='ASC graphene 模型对应 Atomsk 石墨烯/纳米管教程中的单层石墨步骤。'),
    dict(id='io_link_atomsk_nanotube', title='单壁纳米管（链接已有模型）', status='linked',
         package='Atomsk', preferred_engine='Atomsk', links_model='nanotube',
         source_url='https://atomsk.univ-lille.fr/tutorial_nanotubes.php',
         simulation='ASC nanotube 与 io_atomsk_cnt 均可构建；本条链接通用 nanotube 模型到官网教程。'),
    dict(id='io_doc_atomsk_frank_loop', title='Frank 攀移位错环（仅文档）', status='documented',
         package='Atomsk', preferred_engine='Atomsk',
         source_url='https://atomsk.univ-lille.fr/tutorial_Frank-Loop.php',
         simulation='官网 Frank/climb 位错环需要精确部分位错与较大超胞；ASC 当前无对应缩小可执行菜谱，仅收录文档。'),
    dict(id='io_doc_atomsk_anisotropic', title='各向异性介质中的位错（仅文档）', status='documented',
         package='Atomsk', preferred_engine='Atomsk',
         source_url='https://atomsk.univ-lille.fr/tutorial_Fe_disloc.php',
         simulation='需要各向异性弹性常数与 Fe BCC 专用位移场；超出 ASC 当前各向同性 dislocation 菜谱，仅文档。'),
    dict(id='io_doc_atomsk_inclusion', title='位错与夹杂（仅文档）', status='documented',
         package='Atomsk', preferred_engine='Atomsk',
         source_url='https://atomsk.univ-lille.fr/tutorial_inclusion.php',
         simulation='官网位错+夹杂组合步骤依赖多选项串联与特定材料参数；ASC 未做缩小可执行改编，仅文档。'),
    dict(id='io_doc_atomsk_polyx_multi', title='多相多晶（仅文档）', status='documented',
         package='Atomsk', preferred_engine='Atomsk',
         source_url='https://atomsk.univ-lille.fr/tutorial_polyx_multi.php',
         simulation='需要多节点多晶参数文件与多相晶胞；ASC 现有 io_atomsk_polyx 为单相 Voronoi，本条仅文档。'),
    dict(id='io_ase_mx2', title='ASE mx2：MoS2 二维材料单层', status='structure',
         package='ASE', preferred_engine='ASE', recipe_engine='ASE',
         source_url='https://docs.ase-lib.org/ase/build/surface.html',
         also=['https://docs.ase-lib.org/ase/build/build.html'],
         simulation='正常选用本例子时通过 tools 路线调用 ase.build.mx2（ASE，MoS2 2H，4×4×1，真空 10 Å）；不弛豫。'),
    dict(id='io_ase_nanoribbon', title='ASE graphene_nanoribbon：氢饱和锯齿型石墨烯纳米带', status='structure',
         package='ASE', preferred_engine='ASE', recipe_engine='ASE',
         source_url='https://docs.ase-lib.org/ase/build/build.html',
         simulation='正常选用本例子时通过 tools 路线调用 ase.build.graphene_nanoribbon(2, 6, zigzag, saturated=True)（ASE 官网示例参数）；不弛豫。'),
    dict(id='io_ase_cluster', title='ASE cluster：FCC Cu 纳米颗粒', status='structure',
         package='ASE', preferred_engine='ASE', recipe_engine='ASE',
         source_url='https://docs.ase-lib.org/ase/cluster/cluster.html',
         simulation='正常选用本例子时通过 tools 路线调用 ase.cluster.cubic.FaceCenteredCubic（ASE 官网示例：Cu，{100}/{110}/{111} 层数 6/9/5，a=3.61 Å）；不弛豫。'),
    dict(id='io_ase_fcc100', title='ASE fcc100：Cu(100) 表面', status='structure',
         package='ASE', preferred_engine='ASE', recipe_engine='ASE',
         source_url='https://docs.ase-lib.org/ase/build/surface.html',
         also=['https://docs.ase-lib.org/ase/build/build.html'],
         simulation='正常选用本例子时通过 tools 路线调用 ase.build.fcc100（ASE，Cu 4×4×4，真空 10 Å）；未放置吸附物。bcc/hcp 等其他表面函数仍未接入。'),
    dict(id='io_am_al_screw', title='atomman：Al 螺型位错（NIST 教程）', status='structure',
         package='atomman', preferred_engine='atomman', recipe_engine='Atomsk',
         source_url='https://www.ctcms.nist.gov/potentials/atomman/tutorial/4.9._Dislocation_configurations_generator.html',
         also=['https://www.ctcms.nist.gov/potentials/atomman/'],
         simulation='正常选用本例子时通过 tools 路线调用 am_dislocation(character=screw)（atomman）。'),
    dict(id='io_doc_ovito_create_particles', title='OVITO：程序化创建粒子（仅文档）', status='documented',
         package='OVITO', preferred_engine='OVITO',
         source_url='https://docs.ovito.org/python/introduction/examples/creating_particles.html',
         also=['https://docs.ovito.org/python/introduction/examples/index.html'],
         simulation='Example B3 以 Python API 创建粒子/键，属分析脚本而非 ASC 建模菜谱；ASC 导出仍可用 OVITO I/O。'),

    # ---- documented-only workflows ----
    dict(id='io_doc_pmg_molecule', title='pymatgen Molecule 读写（仅文档）', status='documented',
         package='pymatgen', preferred_engine='pymatgen',
         source_url='https://pymatgen.org/usage.html',
         simulation='分子 IO 与电子结构工作流超出 ASC 当前晶体建模适配器范围。'),
    dict(id='io_doc_ase_molecule', title='ASE molecule 数据库（仅文档）', status='documented',
         package='ASE', preferred_engine='ASE',
         source_url='https://docs.ase-lib.org/ase/build/build.html',
         simulation='ase.build.molecule 分子库不在 ASC 当前晶体/表面适配器范围内。'),
    dict(id='io_doc_am_free_surface', title='atomman 自由表面生成（FreeSurface，仅文档）', status='documented',
         package='atomman', preferred_engine='atomman',
         source_url='https://www.ctcms.nist.gov/potentials/atomman/tutorial/4.2._Free_surface_generator.html',
         simulation='atomman.defect.FreeSurface 可按 Miller 指数切出任意晶面自由表面；ASC 的 atomman 适配器目前只有 am_dislocation 与 am_vacancy，未接入 FreeSurface，因此不构建，仅收录官网来源。'),
    dict(id='io_doc_am_stacking_fault', title='atomman 层错生成（StackingFault，仅文档）', status='documented',
         package='atomman', preferred_engine='atomman',
         source_url='https://www.ctcms.nist.gov/potentials/atomman/tutorial/4.3._Stacking_fault_generator.html',
         simulation='atomman.defect.StackingFault 生成广义层错构型；ASC 未接入该 atomman 类，不构建，仅收录官网来源。ASC 另有 Atomsk 层错例子 io_atomsk_stacking，但那不是 atomman 执行。'),
    dict(id='io_doc_am_point_defects', title='atomman 间隙、置换与哑铃点缺陷（仅文档）', status='documented',
         package='atomman', preferred_engine='atomman',
         source_url='https://www.ctcms.nist.gov/potentials/atomman/tutorial/4.1._Point_defect_generation.html',
         simulation='官网 4.1 除 vacancy 外还有 interstitial、substitutional、dumbbell；ASC 只接入 am_vacancy（见 io_am_vacancy），其余点缺陷未接入，不构建，仅收录官网来源。'),
    dict(id='io_doc_lmp_minimize', title='LAMMPS minimize 弛豫（仅文档）', status='documented',
         package='LAMMPS', preferred_engine='LAMMPS',
         source_url='https://docs.lammps.org/latest/minimize.html',
         simulation='需要经验势与完整输入；ASC 受控模板仅对已核验势开放，不把官网脚本当作可执行方案。'),
]

CATEGORY = '官网教程 · 分步实例'
INDEX = {
    'Atomsk': 'https://atomsk.univ-lille.fr/tutorials.php',
    'ASE': 'https://docs.ase-lib.org/',
    'pymatgen': 'https://pymatgen.org/',
    'atomman': 'https://www.ctcms.nist.gov/potentials/atomman/',
    'LAMMPS': 'https://docs.lammps.org/',
    'OVITO': 'https://docs.ovito.org/python/introduction/examples/index.html',
}

BY_ID = {c['id']: c for c in CATALOG}

# Native tools plans: only examples that actually invoke the named package.
NATIVE_PLANS = {
    'io_ase_bulk_cu': {
        'summary': 'ASE 官网 bulk 例子：FCC Cu 晶体（ase.build.bulk）',
        'operations': [
            {'op': 'ase_crystal', 'target': 'new',
             'params': {'element': 'Cu', 'lattice': 'fcc', 'a': 3.6, 'repeat': [3, 3, 3], 'periodic': False}},
        ],
    },
    'io_ase_nanotube': {
        'summary': 'ASE 官网 nanotube 例子：单壁碳管（ase.build.nanotube）',
        'operations': [
            {'op': 'ase_nanotube', 'target': 'new',
             'params': {'chirality': [6, 6], 'length': 8.0, 'bond': 1.42, 'periodic': False}},
        ],
    },
    'io_ase_graphene': {
        'summary': 'ASE 官网 graphene 例子：石墨烯片（ase.build.graphene）',
        'operations': [
            {'op': 'ase_graphene', 'target': 'new',
             'params': {'size': [4, 4], 'vacuum': 15.0, 'periodic': False}},
        ],
    },
    'io_ase_fcc111': {
        'summary': 'ASE 官网 fcc111 例子：Cu(111) 表面（ase.build.fcc111）',
        'operations': [
            {'op': 'ase_fcc111', 'target': 'new',
             'params': {'element': 'Cu', 'size': [4, 4, 3], 'a': 3.615, 'vacuum': 10.0, 'periodic': False}},
        ],
    },
    'io_pmg_spacegroup_cu': {
        'summary': 'pymatgen 官网用法：Fm-3m Cu 晶胞（pmg_bulk）',
        'operations': [
            {'op': 'pmg_bulk', 'target': 'new',
             'params': {'material': 'Cu', 'a': 3.6, 'repeat': [2, 2, 2], 'periodic': False}},
        ],
    },
    'io_pmg_slab111': {
        'summary': 'pymatgen 薄板：Cu(111)（pmg_slab）',
        'operations': [
            {'op': 'pmg_slab', 'target': 'new',
             'params': {'material': 'Cu', 'miller': [1, 1, 1], 'thickness': 10.0, 'vacuum': 12.0,
                        'repeat': [2, 2, 1], 'periodic': False}},
        ],
    },
    'io_pmg_interface': {
        'summary': 'pymatgen 共格界面：Cu(001)/Ni(001)（pmg_interface）',
        'operations': [
            {'op': 'pmg_interface', 'target': 'new',
             'params': {'material': 'Cu', 'film': 'Ni', 'miller': [0, 0, 1], 'film_miller': [0, 0, 1],
                        'thickness': 8.0, 'film_thickness': 8.0, 'gap': 2.0, 'periodic': False}},
        ],
    },
    'io_am_al_edge': {
        'summary': 'atomman NIST 教程相关：Al 刃型位错（am_dislocation）',
        'operations': [
            {'op': 'am_dislocation', 'target': 'new',
             'params': {'material': 'Al', 'character': 'edge', 'size': [20.0, 40.0, 40.0]}},
        ],
    },
    'io_am_al_screw': {
        'summary': 'atomman NIST 教程相关：Al 螺型位错（am_dislocation screw）',
        'operations': [
            {'op': 'am_dislocation', 'target': 'new',
             'params': {'material': 'Al', 'character': 'screw', 'size': [20.0, 40.0, 40.0]}},
        ],
    },
    'io_am_vacancy': {
        'summary': 'atomman NIST 教程相关：块体 + 空位（atomsk_bulk + am_vacancy）',
        'operations': [
            {'op': 'atomsk_bulk', 'target': 'new',
             'params': {'material': 'Al', 'repeat': [4, 4, 4], 'periodic': False}},
            {'op': 'am_vacancy', 'target': 'component_1', 'params': {}},
        ],
    },
    'io_ase_mx2': {
        'summary': 'ASE 官网 mx2：MoS2 2H 单层（ase.build.mx2）',
        'operations': [
            {'op': 'ase_mx2', 'target': 'new',
             'params': {'formula': 'MoS2', 'kind': '2H', 'size': [4, 4, 1], 'vacuum': 10.0, 'periodic': False}},
        ],
    },
    'io_ase_nanoribbon': {
        'summary': 'ASE 官网 graphene_nanoribbon：氢饱和锯齿型纳米带（ase.build.graphene_nanoribbon）',
        'operations': [
            {'op': 'ase_nanoribbon', 'target': 'new',
             'params': {'ribbon_n': 2, 'ribbon_m': 6, 'ribbon_type': 'zigzag', 'saturated': True,
                        'vacuum': 3.0, 'periodic': False}},
        ],
    },
    'io_ase_cluster': {
        'summary': 'ASE 官网 cluster：FCC Cu 纳米颗粒（ase.cluster.cubic.FaceCenteredCubic）',
        'operations': [
            {'op': 'ase_cluster', 'target': 'new',
             'params': {'element': 'Cu', 'cluster_layers': [6, 9, 5], 'a': 3.61}},
        ],
    },
    'io_ase_fcc100': {
        'summary': 'ASE 官网 fcc100：Cu(100) 表面（ase.build.fcc100）',
        'operations': [
            {'op': 'ase_fcc100', 'target': 'new',
             'params': {'element': 'Cu', 'size': [4, 4, 4], 'a': 3.615, 'vacuum': 10.0, 'periodic': False}},
        ],
    },
    # Honest Atomsk geometry for LAMMPS-concept examples (not LAMMPS create_atoms execution)
    'io_lmp_fcc_box': {
        'summary': 'LAMMPS lattice/create_atoms 概念对应的 FCC 盒子（atomsk_bulk，非 LAMMPS 执行）',
        'operations': [
            {'op': 'atomsk_bulk', 'target': 'new',
             'params': {'material': 'Cu', 'repeat': [5, 5, 5], 'periodic': False}},
        ],
    },
}


def _meta(key):
    if key not in BY_ID:
        raise KeyError(key)
    return BY_ID[key]


def register(models, seed, orientation, expand, stage, field, model):
    """Register structure recipes into model_recipes.MODELS."""
    wrap = stage('wrap', '包裹周期坐标', '将原子映射回周期晶胞；不改变模拟程序中的边界类型。', source='option_wrap.html')

    def add(key, title, steps, note):
        meta = _meta(key)
        engine_note = ''
        if meta.get('preferred_engine') and meta.get('preferred_engine') != meta.get('recipe_engine'):
            if meta.get('recipe_engine') == meta.get('preferred_engine'):
                engine_note = (
                    f" 正常选用本例子时将通过 tools 路线调用 {meta['preferred_engine']}；不再需要单独运行 native_official_runner。"
                )
            else:
                engine_note = (
                    f" 本菜谱步骤走 {meta.get('recipe_engine', 'Atomsk')}；"
                    f"正常选用本例子时将通过 tools 路线调用 {meta['preferred_engine']}；不再需要单独运行 native_official_runner。"
                )
        caution = (
            f"{meta['package']} 官网例子的缩小尺寸改编；原始教程仍在官网。"
            + meta['simulation']
            + engine_note
            + ' 不复制教程脚本全文。参数不是材料数据库，输出需进一步弛豫与结构分析。'
        )
        model(key, title, CATEGORY, note, steps, caution)
        m = models[-1]
        m['source_url'] = meta['source_url']
        m['package'] = meta['package']
        m['preferred_engine'] = meta.get('preferred_engine')
        m['recipe_engine'] = meta.get('recipe_engine', 'Atomsk')
        m['adaptation'] = note
        m['simulation_status'] = meta['simulation']
        m['reviewed'] = REVIEWED
        m['catalog_index'] = INDEX.get(meta['package'])
        m['has_native_plan'] = key in NATIVE_PLANS
        if key in NATIVE_PLANS and meta.get('preferred_engine') in ('ASE', 'pymatgen', 'atomman'):
            m['execution_mode'] = 'native_tools'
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

    add('io_atomsk_cnt', '单壁碳纳米管（Atomsk 官网）',
        [stage('tube', '创建石墨纳米管', '按手性指数生成单壁管段。',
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
        '官网 nanotubes 教程的缩小管段。')

    add('io_atomsk_polyx', '三维多晶（Atomsk 官网）',
        [seed('fcc', 'Al', 4.05, fixed=True),
         stage('polycrystal', 'Voronoi 多晶填充', '随机晶粒取向填充盒子。',
               [field('grains', '晶粒数', 8, 'int', 2, 64),
                field('nx', '盒 X / Å', 40),
                field('ny', '盒 Y / Å', 40),
                field('nz', '盒 Z / Å', 40)],
               source='mode_polycrystal.html'),
         stage('clean', '清理晶界重叠', '删除距离小于阈值的重叠原子。',
               [field('distance', '重叠阈值 / Å', 1.5)],
               source='option_rmd.html')],
        '官网 polycrystal 教程的缩小三维多晶。')

    add('io_atomsk_al_edge', 'Al FCC 刃型位错（Atomsk 官网）',
        [seed('fcc', 'Al', 4.05, fixed=True),
         orientation('[1-10] [111] [-1-12]', True),
         expand(nx=8, ny=6, nz=4),
         stage('io_edge', '植入刃型位错对', '各向同性弹性场刃型位错对。',
               [field('x1', '位错1 相对 X', 0.30, minimum=0.05, maximum=0.95),
                field('x2', '位错2 相对 X', 0.70, minimum=0.05, maximum=0.95),
                field('y', '滑移面相对 Y', 0.50, minimum=0.05, maximum=0.95),
                field('nu', '泊松比', 0.33, minimum=0.0, maximum=0.49)],
               source='option_dislocation.html'),
         wrap],
        '官网 Al_edge 教程的缩小刃型位错对。')

    add('io_atomsk_al_screw', 'Al FCC 螺型位错（Atomsk 官网）',
        [seed('fcc', 'Al', 4.05, fixed=True),
         orientation('[1-10] [111] [-1-12]', True),
         expand(nx=8, ny=6, nz=4),
         stage('io_screw', '植入螺型位错', '官网 Al_screw 教程相关的螺型几何。',
               [field('x', '位错相对 X', 0.50, minimum=0.05, maximum=0.95),
                field('y', '滑移面相对 Y', 0.50, minimum=0.05, maximum=0.95),
                field('nu', '泊松比', 0.33, minimum=0.0, maximum=0.49)],
               source='option_dislocation.html'),
         wrap],
        '官网 Al_screw 教程的缩小螺型位错。')

    add('io_atomsk_stacking', 'FCC 层错（Atomsk 官网）',
        [seed('fcc', 'Al', 4.05, fixed=True),
         orientation('[11-2] [111] [1-10]', True),
         expand(nx=4, ny=8, nz=4),
         stage('fault', '施加层错位移', '在指定 {111} 面上方平移。',
               [field('plane', '滑移面相对 Y', 0.50, minimum=0.05, maximum=0.95)],
               source='option_shift.html'),
         wrap],
        '官网 stackingfault 教程的缩小层错几何。')

    add('io_atomsk_vacancy', '点缺陷空位（Atomsk 官网）',
        [seed('fcc', 'Cu', 3.615, fixed=True),
         expand(nx=4, ny=4, nz=4),
         stage('vacancy', '随机删除原子生成空位', '官网点缺陷教程的空位几何。',
               [field('number', '空位数', 1, 'int', 1, 100)],
               source='option_rmatom.html')],
        '官网 pointdefects 教程的空位几何缩小版。')

    add('io_atomsk_orient', '定向 Al 超胞（Atomsk 官网）',
        [seed('fcc', 'Al', 4.05, fixed=True),
         orientation('[110] [001] [1-10]', True),
         expand(nx=4, ny=4, nz=4)],
        '官网 orient / unitcells 教程：指定立方晶向后扩胞。')

    add('io_ase_bulk_cu', 'ASE bulk：FCC Cu 晶体',
        [seed('fcc', 'Cu', 3.6, fixed=True),
         expand(nx=3, ny=3, nz=3)],
        'ase.build.bulk("Cu", "fcc") 的菜谱等价缩小超胞；原生构建请用 ASE 适配器。')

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
        'ase.build.nanotube(6,6) 的菜谱等价缩小管段。')

    add('io_ase_graphene', 'ASE graphene：石墨烯片',
        [seed('graphite', 'C', 2.46, 6.7, True),
         stage('monolayer', '截取单层', '去掉多余石墨层，保留单层。', source='option_cut.html'),
         expand(nx=4, ny=4, nz=1),
         stage('vacuum_z', '添加法向真空', '沿 Z 加入真空。',
               [field('vacuum', '真空总厚度 / Å', 15)],
               source='option_add-atom.html')],
        'ase.build.graphene 思路的菜谱单层片；原生构建请用 ASE graphene 适配器。')

    add('io_ase_fcc111', 'ASE fcc111：Cu(111) 表面',
        [seed('fcc', 'Cu', 3.615, fixed=True),
         orientation('[11-2] [111] [1-10]', True),
         expand(nx=4, ny=3, nz=4),
         stage('vacuum_z', '添加 (111) 法向真空', '形成自由表面薄板。',
               [field('vacuum', '真空总厚度 / Å', 15)],
               source='option_add-atom.html')],
        'ase.build.fcc111 的菜谱等价定向薄板；原生构建请用 ASE fcc111 适配器。')

    add('io_pmg_spacegroup_cu', 'pymatgen：Fm-3m Cu 晶胞',
        [seed('fcc', 'Cu', 3.6, fixed=True),
         expand(nx=2, ny=2, nz=2)],
        'Structure.from_spacegroup 思路的菜谱 FCC Cu；原生构建请用 pmg_bulk。')

    add('io_pmg_slab111', 'pymatgen：Cu(111) 薄板',
        [seed('fcc', 'Cu', 3.615, fixed=True),
         orientation('[11-2] [111] [1-10]', True),
         expand(nx=3, ny=4, nz=3),
         stage('vacuum_z', '添加表面真空', 'SlabGenerator 风格的真空层。',
               [field('vacuum', '真空总厚度 / Å', 12)],
               source='option_add-atom.html')],
        'SlabGenerator (111) 思路的菜谱薄板；原生构建请用 pmg_slab。')

    add('io_pmg_interface', 'pymatgen：共格界面双层',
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
        'pymatgen 界面分析的简化共格双层菜谱；原生构建请用 pmg_interface。')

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
        'atomman 缺陷教程相关的菜谱刃型位错对；原生构建请用 am_dislocation。')

    add('io_am_vacancy', 'atomman：空位缺陷（NIST 教程）',
        [seed('fcc', 'Al', 4.05, fixed=True),
         expand(nx=4, ny=4, nz=4),
         stage('vacancy', '删除原子生成空位', '生成空位几何。',
               [field('number', '空位数', 1, 'int', 1, 100)],
               source='option_rmatom.html')],
        'atomman 缺陷教程相关的菜谱空位几何；原生构建请用 am_vacancy。')

    add('io_lmp_fcc_box', 'LAMMPS：lattice + create_atoms 盒子',
        [seed('fcc', 'Cu', 3.615, fixed=True),
         expand(nx=5, ny=5, nz=5)],
        'docs.lammps.org lattice/create_atoms 盒子填充的 Atomsk 等价 FCC 超胞。')

    add('io_lmp_sphere', 'LAMMPS：region sphere 颗粒',
        [seed('fcc', 'Cu', 3.615, fixed=True),
         expand(nx=8, ny=8, nz=8),
         stage('shape', '按球形区域保留原子', '对应 region sphere + create_atoms region。',
               [field('radius', '球半径 / Å', 8)],
               source='option_select.html')],
        'LAMMPS region/create_atoms 球形区域的 Atomsk 等价实现。')


    for key, title, note in [
        ('io_ase_mx2', 'ASE mx2：MoS2 二维材料单层', 'ase.build.mx2 官网二维材料；由 ASE 原生构建。'),
        ('io_ase_nanoribbon', 'ASE graphene_nanoribbon：氢饱和锯齿型石墨烯纳米带', 'ase.build.graphene_nanoribbon 官网示例；由 ASE 原生构建。'),
        ('io_ase_cluster', 'ASE cluster：FCC Cu 纳米颗粒', 'ase.cluster.cubic.FaceCenteredCubic 官网示例；由 ASE 原生构建。'),
        ('io_ase_fcc100', 'ASE fcc100：Cu(100) 表面', 'ase.build.fcc100 官网表面函数；由 ASE 原生构建。'),
    ]:
        if key in {m['id'] for m in models}:
            continue
        add(key, title,
            [stage('io_native_ase', '由 ASE 原生构建', '本步骤不调用 Atomsk；选用本例子并执行时，ASC 通过 tools 路线调用 ASE 生成结构。',
                   source='mode_create.html')],
            note)

    # Enrich already-registered models referenced by linked catalog entries.
    by_model = {m['id']: m for m in models}
    for item in CATALOG:
        if item.get('status') != 'linked':
            continue
        target = by_model.get(item.get('links_model') or '')
        if not target:
            continue
        target.setdefault('official_links', [])
        target['official_links'].append({
            'catalog_id': item['id'],
            'package': item['package'],
            'source_url': item['source_url'],
            'title': item['title'],
        })
        if not target.get('source_url'):
            target['source_url'] = item['source_url']
        target.setdefault('package', item['package'])

    if 'io_am_al_screw' not in {m['id'] for m in models}:
        add('io_am_al_screw', 'atomman：Al 螺型位错（NIST 教程）',
            [seed('fcc', 'Al', 4.05, fixed=True),
             orientation('[1-10] [111] [-1-12]', True),
             expand(nx=8, ny=6, nz=4),
             stage('io_screw', '植入螺型位错', 'NIST 教程相关的 FCC 螺型几何对照。',
                   [field('x', '位错相对 X', 0.50, minimum=0.05, maximum=0.95),
                    field('y', '滑移面相对 Y', 0.50, minimum=0.05, maximum=0.95),
                    field('nu', '泊松比', 0.33, minimum=0.0, maximum=0.49)],
                   source='option_dislocation.html'),
             wrap],
            'atomman 螺型位错；正常选用时走 native_tools / am_dislocation。')

    register_library_entries(models)


LIBRARY_LABELS = {'documented': '仅文档', 'linked': '链接已有模型'}


def library_description(item, by_model=None):
    """Human-readable explanation shown when a documented/linked entry is selected."""
    status = item.get('status')
    lines = []
    if status == 'documented':
        lines.append('【仅文档】' + item['title'])
        lines.append('此条目不会构建结构。')
    elif status == 'linked':
        target = (by_model or {}).get(item.get('links_model') or '')
        target_title = target['title'] if target else item.get('links_model')
        lines.append('【链接已有模型】' + item['title'])
        lines.append(f"此条目本身不单独构建；对应的已有模型是：{target_title}（{item.get('links_model')}）。请在例子列表中选择该已有模型进行构建。")
    lines.append('官网来源：' + item['source_url'])
    for url in item.get('also') or []:
        lines.append('相关页面：' + url)
    lines.append('说明：' + item['simulation'])
    return '\n'.join(lines)


def register_library_entries(models):
    """Expose documented and linked catalog entries in the model library.

    These entries are selectable and described, but they never build a structure.
    """
    by_model = {m['id']: m for m in models}
    present = set(by_model)
    for item in CATALOG:
        status = item.get('status')
        if status not in LIBRARY_LABELS or item['id'] in present:
            continue
        label = LIBRARY_LABELS[status]
        title = item['title'].replace('（仅文档）', '').replace('（仅文档，运行时 I/O）', '')
        if not title.startswith('【'):
            title = f'【{label}】' + title
        entry = dict(
            id=item['id'],
            title=title,
            category=CATEGORY,
            summary=library_description(item, by_model),
            caution=('仅文档：ASC 不构建此条目，只展示官网来源与未构建原因。' if status == 'documented'
                     else '链接已有模型：请改用对应的已有模型构建。'),
            steps=[],
            source_url=item['source_url'],
            package=item['package'],
            preferred_engine=item.get('preferred_engine'),
            catalog_status=status,
            library_only=True,
            links_model=item.get('links_model'),
            simulation_status=item['simulation'],
            reviewed=REVIEWED,
            catalog_index=INDEX.get(item['package']),
            has_native_plan=False,
        )
        if item.get('also'):
            entry['also_urls'] = list(item['also'])
        models.append(entry)
        present.add(item['id'])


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

    if key == 'io_screw':
        b = lookup('lattice_a') / math.sqrt(2)
        return [previous,
                '-dislocation', f"{p['x']}*box", f"{p['y']}*box", 'screw', 'z', 'y', b,
                out]

    if key == 'io_cell_b':
        sp = str(p['species']).split()
        if len(sp) != 1:
            raise ValueError('第二相请填写单个元素符号。')
        return ['--create', 'fcc', p['a']] + sp + [out]

    if key == 'io_expand_b':
        return [lookup('cell_b'), '-duplicate', p['nx'], p['ny'], p['nz'], out]

    raise ValueError('未知官网集成步骤 ' + key)



def preferred_engine(example_id: str) -> str:
    item = BY_ID.get(example_id) or {}
    return item.get("preferred_engine") or item.get("package") or "Atomsk"

def uses_native_tools(example_id: str) -> bool:
    item = BY_ID.get(example_id) or {}
    return bool(
        example_id in NATIVE_PLANS
        and item.get("preferred_engine") in ("ASE", "pymatgen", "atomman")
    )


def native_tools_plan(example_id: str) -> dict:
    if example_id not in NATIVE_PLANS:
        raise KeyError(example_id)
    plan = dict(NATIVE_PLANS[example_id])
    plan["route"] = "tools"
    return plan


def prepare_native_tools_project(example_id: str, project) -> dict:
    """Write ai-plan.json so the normal tools route calls the real engine."""
    from pathlib import Path
    from material_operations import ENGINES

    project = Path(project)
    project.mkdir(parents=True, exist_ok=True)
    plan = native_tools_plan(example_id)
    tools = [
        {"operation": op["op"], "engine": ENGINES.get(op["op"], op["op"])}
        for op in plan["operations"]
    ]
    item = BY_ID.get(example_id) or {}
    official = {
        "id": example_id,
        "package": item.get("package"),
        "source_url": item.get("source_url"),
        "preferred_engine": preferred_engine(example_id),
    }
    record = {
        "plan": plan,
        "model": example_id,
        "tools": tools,
        "source_url": official["source_url"],
        "preferred_engine": official["preferred_engine"],
        "official_example": official,
    }
    job = {
        "plan": plan,
        "source_project": None,
        "source_sha256": None,
        "auto_repair": False,
        "official_example": official,
    }
    (project / "ai-plan.json").write_text(
        json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (project / "tool-job.json").write_text(
        json.dumps(job, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (project / "official-example.json").write_text(
        json.dumps(official, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return record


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
            'preferred_engine': c.get('preferred_engine'),
            'has_native_plan': c['id'] in NATIVE_PLANS,
            'links_model': c.get('links_model'),
            'execution_mode': (
                'native_tools'
                if c['id'] in NATIVE_PLANS and c.get('preferred_engine') in ('ASE', 'pymatgen', 'atomman')
                else None
            ),
        }
        for c in CATALOG
    ]
