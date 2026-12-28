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
    dict(id='io_ovito_pipeline', title='OVITO：建结构并跑 CNA 流水线', status='structure',
         package='OVITO', preferred_engine='OVITO', recipe_engine='ASE',
         source_url='https://docs.ovito.org/python/introduction/examples/index.html',
         also=['https://docs.ovito.org/'],
         simulation='先用 ASE 生成缩小 FCC Cu，再调用 OVITO CommonNeighborAnalysis 写分析报告；原子坐标不因分析而改写。'),
    dict(id='io_ovito_export', title='OVITO：建结构并导出多种格式', status='structure',
         package='OVITO', preferred_engine='OVITO', recipe_engine='ASE',
         source_url='https://docs.ovito.org/reference/file_formats/file_formats_output.html',
         simulation='ASE 生成缩小 Cu 晶体后，经 ASC 的 OVITO 写出路径导出 XYZ 与 LAMMPS data。'),
    dict(id='io_atomsk_frank_loop', title='Frank 攀移位错环（Atomsk 官网缩小）', status='structure',
         package='Atomsk', preferred_engine='Atomsk', recipe_engine='Atomsk',
         source_url='https://atomsk.univ-lille.fr/tutorial_Frank-Loop.php',
         simulation='按官网 -dislocation loop（柏氏矢量沿 Y）生成 Al Frank 攀移环；扩胞缩小为 8×6×10，环半径 6 Å（官网约 20×14×30、半径 14 Å）。'),
    dict(id='io_atomsk_anisotropic', title='各向异性 Fe 螺型位错（Atomsk 官网缩小）', status='structure',
         package='Atomsk', preferred_engine='Atomsk', recipe_engine='Atomsk',
         source_url='https://atomsk.univ-lille.fr/tutorial_Fe_disloc.php',
         simulation='写入 α-Fe Voigt 弹性常数并 -prop 后植入螺型位错；扩胞缩小为 8×10×1（官网 20×30×1）。'),
    dict(id='io_atomsk_inclusion', title='Al 螺型位错 + Si 夹杂（Atomsk 官网缩小）', status='structure',
         package='Atomsk', preferred_engine='Atomsk', recipe_engine='Atomsk',
         source_url='https://atomsk.univ-lille.fr/tutorial_inclusion.php',
         simulation='Al 基体植入螺型位错并挖球孔，再并入 Si 球；扩胞/半径缩小（约 10×6×6，球半径 5 Å）。'),
    dict(id='io_atomsk_polyx_multi', title='Cu–W 多相多晶（Atomsk 官网缩小）', status='structure',
         package='Atomsk', preferred_engine='Atomsk', recipe_engine='Atomsk',
         source_url='https://atomsk.univ-lille.fr/tutorial_polyx_multi.php',
         simulation='同一节点文件分别生成 Cu/W 多晶，删除互补晶粒后 merge；盒子缩小为 24³ Å、4 晶粒。'),
    dict(id='io_ovito_create_particles', title='OVITO：程序化创建 FCC 粒子', status='structure',
         package='OVITO', preferred_engine='OVITO', recipe_engine='OVITO',
         source_url='https://docs.ovito.org/python/introduction/examples/creating_particles.html',
         also=['https://docs.ovito.org/python/introduction/examples/index.html'],
         simulation='按官网创建粒子思路，用 OVITO/ASC 路径生成有限 FCC Cu 粒子点阵（nx=3）。'),
    dict(id='io_pmg_molecule', title='pymatgen Molecule：H2O 分子', status='structure',
         package='pymatgen', preferred_engine='pymatgen', recipe_engine='pymatgen',
         source_url='https://pymatgen.org/usage.html',
         simulation='正常选用时通过 tools 调用 pmg_molecule（pymatgen Molecule），分子置于真空盒，不弛豫。'),
    dict(id='io_ase_molecule', title='ASE molecule：H2O 分子', status='structure',
         package='ASE', preferred_engine='ASE', recipe_engine='ASE',
         source_url='https://docs.ase-lib.org/ase/build/build.html',
         simulation='正常选用时通过 tools 调用 ase.build.molecule("H2O")，加真空居中，不弛豫。'),
    dict(id='io_am_free_surface', title='atomman：Al(111) 自由表面', status='structure',
         package='atomman', preferred_engine='atomman', recipe_engine='atomman',
         source_url='https://www.ctcms.nist.gov/potentials/atomman/tutorial/4.2._Free_surface_generator.html',
         simulation='正常选用时调用 am_free_surface（atomman.defect.FreeSurface），sizemults=[2,2,2]，真空 10 Å。'),
    dict(id='io_am_stacking_fault', title='atomman：Al(111) 层错', status='structure',
         package='atomman', preferred_engine='atomman', recipe_engine='atomman',
         source_url='https://www.ctcms.nist.gov/potentials/atomman/tutorial/4.3._Stacking_fault_generator.html',
         simulation='正常选用时调用 am_stacking_fault（atomman.defect.StackingFault），a1=0.5，sizemults=[2,2,2]。'),
    dict(id='io_am_point_defects', title='atomman：Al 哑铃点缺陷', status='structure',
         package='atomman', preferred_engine='atomman', recipe_engine='atomman',
         source_url='https://www.ctcms.nist.gov/potentials/atomman/tutorial/4.1._Point_defect_generation.html',
         simulation='正常选用时调用 am_point_defect(ptd_type=db)（atomman.defect.point）；3×3×3 超胞。间隙/置换可用同一适配器换 ptd_type。'),
    dict(id='io_lmp_minimize', title='LAMMPS minimize：Cu 能量最小化', status='structure',
         package='LAMMPS', preferred_engine='LAMMPS', recipe_engine='ASE',
         source_url='https://docs.lammps.org/latest/minimize.html',
         simulation='ASE 生成缩小非周期 Cu 后，用 ASC 已核验的 LAMMPS relax_interface 模板（Cu_u3.eam）执行 minimize 并导出。'),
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

    'io_ase_molecule': {
        'summary': 'ASE 官网 molecule：H2O（ase.build.molecule）',
        'operations': [
            {'op': 'ase_molecule', 'target': 'new',
             'params': {'name': 'H2O', 'vacuum': 5.0, 'periodic': False}},
        ],
    },
    'io_pmg_molecule': {
        'summary': 'pymatgen Molecule：H2O',
        'operations': [
            {'op': 'pmg_molecule', 'target': 'new',
             'params': {'name': 'H2O', 'vacuum': 6.0, 'periodic': False}},
        ],
    },
    'io_am_free_surface': {
        'summary': 'atomman FreeSurface：Al(111)',
        'operations': [
            {'op': 'am_free_surface', 'target': 'new',
             'params': {'material': 'Al', 'miller': [1,1,1], 'sizemults': [2,2,2], 'vacuum': 10.0}},
        ],
    },
    'io_am_stacking_fault': {
        'summary': 'atomman StackingFault：Al(111) a1=0.5',
        'operations': [
            {'op': 'am_stacking_fault', 'target': 'new',
             'params': {'material': 'Al', 'miller': [1,1,1], 'sizemults': [2,2,2], 'vacuum': 10.0, 'a1': 0.5}},
        ],
    },
    'io_am_point_defects': {
        'summary': 'atomman point defect：Al dumbbell',
        'operations': [
            {'op': 'am_point_defect', 'target': 'new',
             'params': {'material': 'Al', 'repeat': [3,3,3], 'ptd_type': 'db', 'db_vect': [0.5,0.5,0.5], 'ptd_id': 0}},
        ],
    },
    'io_ovito_create_particles': {
        'summary': 'OVITO 程序化创建 FCC Cu 粒子',
        'operations': [
            {'op': 'ovito_create_particles', 'target': 'new',
             'params': {'element': 'Cu', 'a': 3.6, 'nx': 3, 'periodic': False}},
        ],
    },
    'io_ovito_pipeline': {
        'summary': 'ASE Cu + OVITO CommonNeighborAnalysis',
        'operations': [
            {'op': 'ase_crystal', 'target': 'new',
             'params': {'element': 'Cu', 'lattice': 'fcc', 'a': 3.6, 'repeat': [3,3,3], 'periodic': False}},
            {'op': 'ovito_cna', 'target': 'all', 'params': {}},
            {'op': 'export', 'target': 'all', 'params': {'format': 'lammps-data'}},
        ],
    },
    'io_ovito_export': {
        'summary': 'ASE Cu + OVITO/ASC 导出 XYZ 与 LAMMPS',
        'operations': [
            {'op': 'ase_crystal', 'target': 'new',
             'params': {'element': 'Cu', 'lattice': 'fcc', 'a': 3.6, 'repeat': [2,2,2], 'periodic': False}},
            {'op': 'export', 'target': 'all', 'params': {'format': 'xyz'}},
            {'op': 'export', 'target': 'all', 'params': {'format': 'lammps-data'}},
        ],
    },
    'io_lmp_minimize': {
        'summary': 'ASE Cu + LAMMPS minimize（Cu_u3.eam）',
        'operations': [
            {'op': 'ase_crystal', 'target': 'new',
             'params': {'element': 'Cu', 'lattice': 'fcc', 'a': 3.615, 'repeat': [3,3,3], 'periodic': False}},
            {'op': 'relax', 'target': 'all', 'params': {}},
            {'op': 'export', 'target': 'all', 'params': {'format': 'lammps-data'}},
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


    for key, title, note, stage_key, stage_title in [
        ('io_ase_mx2', 'ASE mx2：MoS2 二维材料单层', 'ase.build.mx2 官网二维材料；由 ASE 原生构建。', 'io_native_ase', '由 ASE 原生构建'),
        ('io_ase_nanoribbon', 'ASE graphene_nanoribbon：氢饱和锯齿型石墨烯纳米带', 'ase.build.graphene_nanoribbon 官网示例；由 ASE 原生构建。', 'io_native_ase', '由 ASE 原生构建'),
        ('io_ase_cluster', 'ASE cluster：FCC Cu 纳米颗粒', 'ase.cluster.cubic.FaceCenteredCubic 官网示例；由 ASE 原生构建。', 'io_native_ase', '由 ASE 原生构建'),
        ('io_ase_fcc100', 'ASE fcc100：Cu(100) 表面', 'ase.build.fcc100 官网表面函数；由 ASE 原生构建。', 'io_native_ase', '由 ASE 原生构建'),
        ('io_ase_molecule', 'ASE molecule：H2O 分子', 'ase.build.molecule 官网分子库；由 ASE 原生构建。', 'io_native_ase', '由 ASE 原生构建'),
        ('io_pmg_molecule', 'pymatgen Molecule：H2O 分子', 'pymatgen Molecule；由 pymatgen 原生构建。', 'io_native_pmg', '由 pymatgen 原生构建'),
        ('io_am_free_surface', 'atomman：Al(111) 自由表面', 'atomman.defect.FreeSurface；由 atomman 原生构建。', 'io_native_am', '由 atomman 原生构建'),
        ('io_am_stacking_fault', 'atomman：Al(111) 层错', 'atomman.defect.StackingFault；由 atomman 原生构建。', 'io_native_am', '由 atomman 原生构建'),
        ('io_am_point_defects', 'atomman：Al 哑铃点缺陷', 'atomman.defect.point dumbbell；由 atomman 原生构建。', 'io_native_am', '由 atomman 原生构建'),
        ('io_ovito_create_particles', 'OVITO：程序化创建 FCC 粒子', 'OVITO DataCollection 创建粒子；由 OVITO/ASC 路径构建。', 'io_native_ovito', '由 OVITO 原生构建'),
        ('io_ovito_pipeline', 'OVITO：建结构并跑 CNA 流水线', 'ASE 建结构 + OVITO CommonNeighborAnalysis。', 'io_native_ovito', '由 ASE+OVITO 构建/分析'),
        ('io_ovito_export', 'OVITO：建结构并导出多种格式', 'ASE 建结构后经 OVITO/ASC 导出。', 'io_native_ovito', '由 ASE+OVITO 构建/导出'),
        ('io_lmp_minimize', 'LAMMPS minimize：Cu 能量最小化', 'ASE 建 Cu 后 LAMMPS relax_interface 最小化。', 'io_native_lmp', '由 ASE+LAMMPS 构建/弛豫'),
    ]:
        if key in {m['id'] for m in models}:
            continue
        add(key, title,
            [stage(stage_key, stage_title, '本步骤不调用 Atomsk；选用本例子并执行时，ASC 通过 tools 路线调用对应软件生成或处理结构。',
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
    # Newly buildable Atomsk official tutorials (reduced)
    add('io_atomsk_frank_loop', 'Frank 攀移位错环（Atomsk 官网缩小）',
        [seed('fcc', 'Al', 4.05, fixed=True),
         orientation('[11-2] [111] [1-10]', True),
         expand(nx=8, ny=6, nz=10),
         stage('io_frank_loop', '植入 Frank 攀移环', '环平面法向 Y，柏氏矢量沿 Y（官网 climb loop）。',
               [field('radius', '环半径 / Å', 6),
                field('nu', '泊松比', 0.33, minimum=0.05, maximum=0.45)],
               source='option_disloc.html')],
        '官网 Frank-Loop 教程缩小版：-dislocation loop，b 沿 Y。')

    add('io_atomsk_anisotropic', '各向异性 Fe 螺型位错（Atomsk 官网缩小）',
        [stage('io_fe_aniso', '各向异性弹性场螺型位错', '写入 Fe 弹性常数并植入 1/2[111] 螺型位错。',
               [field('a', 'Fe 晶格常数 a / Å', 2.856),
                field('nx', 'X 重复', 8, 'int', 1, 40),
                field('ny', 'Y 重复', 10, 'int', 1, 40),
                field('nz', 'Z 重复', 1, 'int', 1, 10)],
               source='option_disloc.html')],
        '官网 Fe_disloc 教程缩小版：-prop elastic + anisotropic screw。')

    add('io_atomsk_inclusion', 'Al 螺型位错 + Si 夹杂（Atomsk 官网缩小）',
        [stage('io_inc_matrix', 'Al 基体 + 螺型位错 + 球孔', '定向 Al，植入螺型位错并挖球孔。',
               [field('a', 'Al 晶格常数 a / Å', 4.05),
                field('nx', 'X 重复', 10, 'int', 1, 40),
                field('ny', 'Y 重复', 6, 'int', 1, 40),
                field('nz', 'Z 重复', 6, 'int', 1, 40),
                field('radius', '孔/球半径 / Å', 5)],
               source='option_disloc.html'),
         stage('io_inc_sphere', 'Si 球夹杂', '金刚石 Si 球并平移到孔心附近。',
               [field('a', 'Si 晶格常数 a / Å', 5.431),
                field('nx', 'X 重复', 4, 'int', 1, 20),
                field('ny', 'Y 重复', 4, 'int', 1, 20),
                field('nz', 'Z 重复', 4, 'int', 1, 20),
                field('radius', '球半径 / Å', 5),
                field('shift_x', '平移 X / Å', 28),
                field('shift_y', '平移 Y / Å', 14),
                field('shift_z', '平移 Z / Å', 14)],
               source='option_select.html'),
         stage('io_inc_merge', '合并基体与夹杂', 'Atomsk --merge 两个构型。',
               source='mode_merge.html')],
        '官网 inclusion 教程缩小版：螺型位错基体 + Si 球 + merge。')

    add('io_atomsk_polyx_multi', 'Cu–W 多相多晶（Atomsk 官网缩小）',
        [stage('io_polyx_cu_uc', 'Cu 晶胞', 'FCC Cu 种子晶胞。',
               [field('a', 'Cu 晶格常数 a / Å', 3.61)],
               source='mode_create.html'),
         stage('io_polyx_cu', 'Cu 多晶', 'Voronoi 多晶填充。',
               [field('lx', '盒 X / Å', 24), field('ly', '盒 Y / Å', 24), field('lz', '盒 Z / Å', 24),
                field('grains', '晶粒数', 4, 'int', 2, 16)],
               source='mode_polycrystal.html'),
         stage('io_polyx_cu_sel', '删除 Cu 晶粒 1', '保留其余 Cu 晶粒。',
               [field('remove', '删除 grainID', 1, 'int', 1, 16)],
               source='option_select.html'),
         stage('io_polyx_w_uc', 'W 晶胞', 'BCC W 种子晶胞。',
               [field('a', 'W 晶格常数 a / Å', 3.16)],
               source='mode_create.html'),
         stage('io_polyx_w', 'W 多晶（同节点）', '同一 box/random 节点文件。',
               [field('lx', '盒 X / Å', 24), field('ly', '盒 Y / Å', 24), field('lz', '盒 Z / Å', 24),
                field('grains', '晶粒数', 4, 'int', 2, 16)],
               source='mode_polycrystal.html'),
         stage('io_polyx_w_sel', '删除 W 晶粒 2:4', '只保留 grainID=1 的 W。',
               [field('remove', '删除 grainID 范围', '2:4', 'text')],
               source='option_select.html'),
         stage('io_polyx_merge', '合并 Cu/W 晶粒', 'Atomsk --merge。',
               source='mode_merge.html')],
        '官网 polyx_multi 教程缩小版：互补晶粒删除后 merge。')

    # Native-tools examples still need selectable model entries with empty Atomsk steps;
    # register() already creates Atomsk-style recipes for ASE/pymatgen/atomman via earlier adds.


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
    from pathlib import Path
    from pathlib import Path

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

    if key.startswith('io_native_'):
        raise ValueError('该官网例子走 tools 原生软件路线，不通过 Atomsk 步骤执行。')

    if key == 'io_expand_b':
        return [lookup('cell_b'), '-duplicate', p['nx'], p['ny'], p['nz'], out]

    if key == 'io_frank_loop':
        import math
        a = float(lookup('lattice_a'))
        by = a * math.sqrt(3.0) / 3.0
        radius = float(p['radius'])
        dims = lookup('dimensions')
        if radius >= min(float(dims[0]), float(dims[2])) * 0.45:
            raise ValueError('Frank 环半径太大；请先扩展 X、Z 尺寸。')
        return [previous,
                '-dislocation', 'loop', '0.5*box', '0.5*box', '0.5*box', 'Y',
                radius, 0.0, -by, 0.0, p['nu'], out]

    if key == 'io_fe_aniso':
        import math
        a = float(p['a'])
        b = a * math.sqrt(3.0) / 2.0
        elastic = '# Elastic constants for alpha-Fe (GPa)\nelastic Voigt\n243.30 243.30 243.30\n145.00 145.00 145.00\n119.00 119.00 119.00\norientation\n[121]\n[-101]\n[1-11]\n'
        name = 'elastic_fe.txt'
        args = ['--create', 'bcc', a, 'Fe', 'orient', '[121]', '[-101]', '[1-11]',
                '-duplicate', p['nx'], p['ny'], p['nz'],
                '-prop', name,
                '-disloc', '0.501*box', '0.501*box', 'screw', 'z', 'y', b, out]
        return args, {name: elastic}

    if key == 'io_inc_matrix':
        import math
        a = float(p['a']); b = a / math.sqrt(2.0)
        return ['--create', 'fcc', a, 'Al', 'orient', '[1-12]', '[-111]', '[110]',
                '-duplicate', p['nx'], p['ny'], p['nz'],
                '-dislocation', '0.25*box', '0.5*box', 'screw', 'Z', 'Y', b,
                '-select', 'in', 'sphere', '0.75*box', '0.5*box', '0.5*box', p['radius'],
                '-rmatom', 'select', out]

    if key == 'io_inc_sphere':
        return ['--create', 'diamond', p['a'], 'Si',
                '-duplicate', p['nx'], p['ny'], p['nz'],
                '-select', 'out', 'sphere', '0.5*box', '0.5*box', '0.5*box', p['radius'],
                '-rmatom', 'select',
                '-shift', p['shift_x'], p['shift_y'], p['shift_z'], out]

    if key == 'io_inc_merge':
        return ['--merge', 2, lookup('merge_left'), lookup('merge_right'), out]

    if key == 'io_polyx_cu_uc':
        return ['--create', 'fcc', p['a'], 'Cu', out]

    if key == 'io_polyx_cu':
        from pathlib import Path as _P
        name = _P(out).stem + '_nodes.txt'
        content = "box %s %s %s" % (p["lx"], p["ly"], p["lz"]) + chr(10) + "random %s" % p["grains"] + chr(10).format(lx=p["lx"], ly=p["ly"], lz=p["lz"], grains=p["grains"])
        return ['--polycrystal', previous, name, out], {name: content}

    if key == 'io_polyx_cu_sel':
        return [previous, '-select', 'prop', 'grainID', str(p['remove']), '-rmatom', 'select', out]

    if key == 'io_polyx_w_uc':
        return ['--create', 'bcc', p['a'], 'W', out]

    if key == 'io_polyx_w':
        from pathlib import Path as _P
        name = _P(out).stem + '_nodes.txt'
        content = "box %s %s %s" % (p["lx"], p["ly"], p["lz"]) + chr(10) + "random %s" % p["grains"] + chr(10).format(lx=p["lx"], ly=p["ly"], lz=p["lz"], grains=p["grains"])
        return ['--polycrystal', previous, name, out], {name: content}

    if key == 'io_polyx_w_sel':
        return [previous, '-select', 'prop', 'grainID', str(p['remove']), '-rmatom', 'select', out]

    if key == 'io_polyx_merge':
        return ['--merge', 2, lookup('merge_left'), lookup('merge_right'), out]

    raise ValueError('未知官网集成步骤 ' + key)



def preferred_engine(example_id: str) -> str:
    item = BY_ID.get(example_id) or {}
    return item.get("preferred_engine") or item.get("package") or "Atomsk"

def uses_native_tools(example_id: str) -> bool:
    item = BY_ID.get(example_id) or {}
    return bool(
        example_id in NATIVE_PLANS
        and item.get("preferred_engine") in ("ASE", "pymatgen", "atomman", "LAMMPS", "OVITO")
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
