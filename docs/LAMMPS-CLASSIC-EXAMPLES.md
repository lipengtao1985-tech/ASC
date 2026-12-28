# LAMMPS 免费经典与进阶案例

本目录收录两篇公开文章中的免费案例主题，所有结构和脚本均为 ASC 原创教学实现。

- 第一篇：LAMMPS交流站，https://mp.weixin.qq.com/s/Gn3zW-9YduLFkGwbGV9N-A，仅第 02 节免费经典案例（41 条，去重后 39 项）。
- 第二篇：lammps加油站，https://mp.weixin.qq.com/s/z76FO493dqGBMqLn0DDzWQ ，仅 80 个进阶免费案例。
- 不包含两篇文章中的付费案例。

## 使用方法

在 ASC 建模工作台的「新工程模板」中选择带有【LAMMPS经典】或【LAMMPS进阶】的条目，载入后调整参数并执行。

命令行：

    python app/cli.py --list-classic
    python app/cli.py --example lc_01 --output-dir projects
    python app/cli.py --example la_03 --output-dir projects

可用 --example-params 传入 JSON 参数。运行方式 execution 可设为「自动」「仅生成输入」或「必须运行」。
LAMMPS 会从 ASC 自带运行库、环境变量 ASC_LAMMPS_RUNTIME、Atomsk 所在安装目录或 PATH 中查找。
每次运行在工程内创建独立目录。初始结构为 initial.lmp 和 initial.xyz；模拟输入为 in.*.lammps。

默认短步数只用于验证流程。README.md 和 result.json 会记录实际使用的势函数；通用 LJ 和简化分子力场不适用于定量研究。

## 第一篇免费经典案例

| 原文编号 | ASC ID | 名称 |
|---|---|---|
| 1 | lc_cu_melting | Cu的熔化模拟 |
| 2 | lc_hexa_core_shell | 六面体核壳结构建模 |
| 3 | lc_spherical_shell | 球壳结构建模 |
| 4 | lc_capsule | 胶囊粒子建模 |
| 5 | lc_nanotube | 纳米管道建模 |
| 6 | lc_hea | 高熵合金建模 |
| 7 | lc_graphene_tension | 石墨烯单轴拉伸 |
| 8 | lc_hea_tension | 高熵合金拉伸过程 |
| 9 | lc_laminate | 复合材料/层合结构建模 |
| 10 | lc_cuni_melting | CuNi合金熔化模拟 |
| 11 | lc_porous | lammps多孔结构 |
| 12 | lc_nizr_melt_solidify | NiZr合金熔化及凝固模拟 |
| 13 | lc_capsule_core_shell | 胶囊核壳结构建模及OVITO渲染 |
| 14 | lc_rdf | lammps输出RDF（径向分布函数） |
| 15 | lc_msd | lammps输出MSD（均方根位移） |
| 16 | lc_hea_melting | 高熵合金熔炼过程 |
| 17 | lc_atom_count | lammps统计原子个数 |
| 18 | lc_funnel_flow | lammps实现漏斗流体流动 |
| 19 | lc_deposition | lammps原子沉积实例教程 |
| 20 | lc_crack_2d | lammps二维维度模拟裂纹扩散 |
| 21 | lc_load_balance | lammps动态负载均衡 |
| 22 | lc_ovito_stress | OVITO绘制原子应力云图 |
| 23 | lc_ovito_displacement | OVITO绘制位移云图及矢量图 |
| 24 | lc_ovito_tracks | OVITO绘制原子运动轨迹线 |
| 25 | lc_ovito_rdf | OVITO输出RDF曲线 |
| 26 | lc_temperature_map | lammps绘制温度云图 |
| 27 | lc_ovito_origin | OVITO导出云图数据-origin绘制精美云图 |
| 28、40 | lc_graphene_impact | 金刚石撞击单/双层石墨烯 |
| 29、38 | lc_indentation | 纳米压痕模拟 |
| 30 | lc_python_nano | 用python实现纳米材料建模 |
| 31 | lc_random_particles | 用python实现纳米颗粒的随机分布 |
| 32 | lc_stacking_fault | ATOMSK建模-Stacking Fault |
| 33 | lc_drilling_milling | 钻削铣削模拟 |
| 34 | lc_exact_hea | 精确原子比高熵合金建模 |
| 35 | lc_bcc_edge_void | BCC刃位错与孔洞作用 |
| 36 | lc_ultrasonic_upsetting | 超声振动镦粗模拟 |
| 37 | lc_directional_solidification | 凝固and定向凝固 |
| 39 | lc_dislocation_twin | 位错与共格孪晶相互作用 |
| 41 | lc_evaporation | 金属挥发模拟 |

## 第二篇免费进阶案例

| 原文编号 | ASC ID | 名称 |
|---|---|---|
| 1 | la_01_cu_nemd | 热导率模拟（NEMD） |
| 2 | la_02_graphene_emd | 石墨烯热导率模拟（EMD） |
| 3 | lc_graphene_tension | 石墨烯单轴拉伸之deform方式（复用） |
| 4 | la_04_al_graphene_sinter | Al/石墨烯复合物烧结（混合势） |
| 5 | la_05_sic_crack | SiC拉伸下的裂纹扩展 |
| 6 | la_06_pe_tension | 聚乙烯拉伸 |
| 7 | la_07_polymer_break | 聚合物断键拉伸 |
| 8 | la_08_pe_shear | 聚乙烯PE剪切 |
| 9 | la_09_ni_shear_slip | Ni剪切过程中位错滑移 |
| 10 | la_10_fe_triaxial | 单晶Fe三向拉伸 |
| 11 | la_11_ni_graphene_indent | Ni/石墨烯复合材料纳米压痕 |
| 12 | la_12_cu111_surface | Cu(111)表面能的计算 |
| 13 | la_13_fe_lattice | 计算Fe晶格常数 |
| 14 | la_14_cu_interstitial | Cu间隙原子形成能 |
| 15 | la_15_cu_vacancy | 空位形成能 |
| 16 | la_16_reax_hydrogen | ReaxFF氢气燃烧 |
| 17 | la_17_reax_feoh3 | ReaxFF Fe(OH)3高温反应 |
| 18 | la_18_stacking_energy | 堆垛层错能的计算 |
| 19 | la_19_obstacle_flow | 流体绕过障碍物 |
| 20 | la_20_reax_setup | 反应力场reax/c设置 |
| 21 | la_21_cnt_tension | CNT拉伸 |
| 22 | la_22_molecular_freefall | 分子自由落体运动 |
| 23 | la_23_crosslinking | 交联反应 |
| 24 | la_24_go_water | 氧化石墨烯+水平衡 |
| 25 | la_25_al_shock | Al冲击过程 |
| 26 | la_26_cu_compression | 单晶Cu压缩 |
| 27 | la_27_al_polyurethane | Al/聚氨酯界面 |
| 28 | la_28_ni_shear | Ni剪切模拟 |
| 29 | la_29_water_exfoliation | 水分子剥离多层石墨烯 |
| 30 | la_30_cual_diffusion | Cu/Al界面原子扩散 |
| 31 | la_31_rigid_molecules | 小分子刚体设置 |
| 32 | la_32_gcmc_ar | GCMC模拟 |
| 33 | la_33_gcmc_graphene_water | 石墨烯吸附水分子（GCMC） |
| 34 | la_34_interface_energy | 界面能的计算 |
| 35 | la_35_fe_cohesive | Fe内聚能的计算 |
| 36 | la_36_melting_coexistence | 晶体材料熔点的模拟 |
| 37 | la_37_tip4p_evaporation | TIP4P水球蒸发 |
| 38 | la_38_cu_ar_evaporation | Cu基底Ar蒸发 |
| 39 | la_39_co2_diffusion | CO2扩散模拟 |
| 40 | la_40_friction | 施加载荷下的摩擦 |
| 41 | la_41_batio3 | BaTiO3钙钛矿铁电 |
| 42 | la_42_nacl_melting | NaCl融化 |
| 43 | la_43_water_slit | 水分子在石墨烯狭缝中流动 |
| 44 | la_44_green_kubo | Green–Kubo热导模拟 |
| 45 | la_45_filtration | 薄膜渗透过滤（1） |
| 46 | la_46_filtration_relax | 薄膜渗透过滤（2）平衡弛豫 |
| 47 | la_47_filtration_porosity | 薄膜渗透过滤（3）不同孔隙率 |
| 48 | la_48_casting | 浇注过程的模拟 |
| 49 | la_49_gcmc_cnt_water | GCMC模拟CNT吸附水分子 |
| 50 | la_50_water_nucleation | 气体环境下水分子形核 |
| 51 | la_51_laser_heating | 激光加热案例 |
| 52 | la_52_shot_peening | 喷丸过程模拟 |
| 53 | la_53_water_thermal | 水分子热导模拟 |
| 54 | la_54_fluid_flow | 流体flow模拟 |
| 55 | la_55_molecular_deposition_1 | 分子沉积模拟（1） |
| 56 | la_56_molecular_deposition_2 | 分子沉积模拟（2） |
| 57 | la_57_ag_sintering | Ag球烧结模拟 |
| 58 | la_58_adf | 角度分布(ADF) |
| 59 | la_59_h2_compression | NPT系综H2压缩 |
| 60 | la_60_grain_boundary | 金属晶界生成 |
| 61 | la_61_random_collisions | 小球随机碰撞 |
| 62 | la_62_polymer_maze | 聚合物链走迷宫 |
| 63 | la_63_gas_diffusion | 气体扩散现象 |
| 64 | la_64_liquid_rdf | 液体平衡态RDF |
| 65 | la_65_au_melting | 金球融化模拟 |
| 66 | la_66_cluster_melting | 团簇融化过程 |
| 67 | la_67_c_si_deposition | C原子在Si基底沉积 |
| 68 | la_68_chain_addforce | addforce方法实现链的拉伸 |
| 69 | la_69_cluster_analysis | 团簇计算案例 |
| 70 | la_70_axis_rotation | 小球绕固定轴旋转 |
| 71 | la_71_coreshell_forcefield | Coreshell核壳模型力场 |
| 72 | la_72_torsion | 扭转模拟 |
| 73 | la_73_peg_water | 水溶液中的聚乙二醇拉伸 |
| 74 | la_74_sic_binding | SiC结合能的计算 |
| 75 | la_75_solution_shear | 溶液剪切流动 |
| 76 | la_76_pouring | 原子倒入容器 |
| 77 | la_77_monte_carlo | 蒙特卡洛MC模拟 |
| 78 | lc_deposition | Deepseek实现lammps沉积模拟（复用） |
| 79 | la_79_graphene_cu_sinter | 石墨烯/Cu纳米颗粒烧结 |
| 80 | la_80_gcmc_graphene_methane | 石墨烯吸附甲烷（GCMC） |
