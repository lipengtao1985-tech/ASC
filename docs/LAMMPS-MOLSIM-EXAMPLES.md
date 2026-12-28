# ASC 原创 LAMMPS 分子模拟案例库（54 项）

本文档记录 `app/lammps_molsim_examples.py` 提供的 **54 个独立原创、参数可调、开箱即跑** 的分子动力学示例，涵盖建模与基础分析、纳米压痕/切削/摩擦润滑、拉伸/断裂/位错/力学加载变体，以及烧结/纳米管/冲击/激光/沉积/热传导/界面润湿/焊接等主题。

## 势函数与物理说明
- 纯 Cu 无成键体系在检测到 LAMMPS 随附 `Cu_u3.eam` 时自动使用 EAM 势。
- 其余多元素/半导体/陶瓷/流体/二维材料体系默认使用自包含教学 Morse/Harmonic 势，确保在任意安装了 LAMMPS 的机器上零缺文件即可运行；生成的每个 `in.*.lammps` 与 JSON 元数据均明确标注教学势性质，不替代文献定量力场。
- 涉及的高阶原生 LAMMPS/OVITO 能力：`group ... dynamic`、`compute chunk/atom` + `fix ave/chunk`、`fix atom/swap`、`fix addtorque`、`compute xrd`、`fix ttm`、`fix deposit`（含 `molecule` 团簇模板）、`fix move wiggle`，以及 `ms_52` 附带的 OVITO `CreateBondsModifier` 实时成键分析脚本。

## 命令行用法
```bash
# 列出全部 54 个案例（支持按关键词搜索与 --json）
python app/cli.py --list-molsim
python app/cli.py --list-molsim 焊接 --json

# 仅查看参数规划（不生成文件）
python app/cli.py --example ms_08_wbg_multi_indenter --set material=SiC --set indenter_shape=cube_arc --plan-only

# 构建完整结构 + LAMMPS 输入脚本（支持 --set 或 --example-params JSON）
python app/cli.py --example ms_42_ultrashort_laser_ttm --set electron_temp=4000 --set steps=100 -o ./out
python app/cli.py --example ms_52_dual_cylinder_hot_press_weld --example-params "{\"steps\": 100}" -o ./out
```

## 全部 54 个案例清单

### 建模与基础方法（6 项）

| 编号 | 示例 ID | 标题 | 可调参数 |
|---:|---|---|---|
| 1 | `ms_01_hex_twin_polycrystal` | 六边形柱状多晶与含孪晶多晶建模 | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612, `metal`=Cu, `grain_size_nm`=6.0, `with_twin`=yes |
| 2 | `ms_02_gradient_polycrystal` | 晶粒尺寸梯度多晶建模 | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612, `metal`=Cu |
| 3 | `ms_03_metal_compound_overlayer` | 单质金属表面铺设金属化合物原子层 | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612, `substrate_metal`=Cu, `overlayer_compound`=TiN, `overlayer_layers`=3 |
| 4 | `ms_04_patterned_cylinder_indentation` | 圆柱花纹基底建模与纳米压痕 | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612, `metal`=Cu, `pattern_radius`=4.2, `pattern_height`=4.0, `indent_vel`=0.35 |
| 5 | `ms_05_dynamic_region_atom_count` | 动态区域原子计数与按类型统计 | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612 |
| 6 | `ms_06_layered_density_profile` | MD 分层密度分布统计 | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612, `bin_width`=2.5 |

### 压痕切削与摩擦（12 项）

| 编号 | 示例 ID | 标题 | 可调参数 |
|---:|---|---|---|
| 7 | `ms_07_diamond_cutting_gan` | 金刚石切削宽禁带半导体 GaN | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612, `cut_speed`=0.8 |
| 8 | `ms_08_wbg_multi_indenter` | 宽禁带半导体多形状异形压头纳米压痕 | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612, `material`=GaN, `indenter_shape`=cyl_cone, `patterned`=no |
| 9 | `ms_09_patterned_substrate_cutting` | 花纹基底三层控温纳米切削 | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612 |
| 10 | `ms_10_metal_graphene_composite_indenter` | 金属+石墨烯表面组合空心压头压痕 | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612, `shell_thickness`=2.2 |
| 11 | `ms_11_rake_angle_cutting` | 不同前角刀具纳米切削对比 | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612, `rake_angle_deg`=10.0 |
| 12 | `ms_12_l_tool_hea_cutting` | L 形刀具切削高熵合金 | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612 |
| 13 | `ms_13_ws2_coated_cu_indent_scratch` | WS2 涂层铜基底纳米压痕与划痕 | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612, `coating_mode`=coated, `load_mode`=indent_scratch |
| 14 | `ms_14_rotating_tool_fe_indent_scratch` | 旋转刀具对铁基底压痕与划伤 | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612, `tool_mode`=drill, `omega_rad_ps`=0.5 |
| 15 | `ms_15_nicocr_hold_indent_mc` | NiCoCr 中熵合金 MC-MD 保载压痕 | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612 |
| 16 | `ms_16_2d_heterostructure_sliding` | 二维异质结构层间范德华滑动超低摩擦 | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612, `hetero_pair`=mos2_graphene |
| 17 | `ms_17_fe_sac_tribochemistry` | 铁单原子催化润滑剂摩擦化学演示 | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612 |
| 18 | `ms_18_go_mwcnt_nanofluid_lubrication` | 氧化石墨烯/碳纳米管纳米流体润滑 | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612 |

### 拉伸断裂与位错（15 项）

| 编号 | 示例 ID | 标题 | 可调参数 |
|---:|---|---|---|
| 19 | `ms_19_torsion_then_tension` | 先扭转再拉伸两阶段复合加载 | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612, `metal`=Cu |
| 20 | `ms_20_addtorque_torsion` | fix addtorque 外转矩加载扭转 | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612, `metal`=Cu, `torque_ev`=0.5 |
| 21 | `ms_21_dual_platen_compression` | fix move 上下刚性压板双向压缩 | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612, `metal`=Cu, `platen_vel`=0.25 |
| 22 | `ms_22_tensile_ensemble_damping` | 拉伸系综与阻尼参数对比 | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612, `ensemble`=npt, `tdamp`=0.1, `pdamp`=1.0 |
| 23 | `ms_23_nanolaminated_hea_tension` | 纳米层状高熵合金拉伸 | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612 |
| 24 | `ms_24_sro_hea_cocufenipd_tension` | 短程有序高熵合金 CoCuFeNiPd 拉伸 | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612 |
| 25 | `ms_25_eutectoid_co_free_mea_tension` | 共析强化无钴中熵合金拉伸 | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612 |
| 26 | `ms_26_amorphous_oxide_tension` | 非晶氧化物（a-SiO2 / a-Al2O3）拉伸塑性 | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612, `oxide`=a-SiO2 |
| 27 | `ms_27_csh_gel_tension_creep` | C-S-H 水泥凝胶含水体系拉伸与蠕变 | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612, `mode`=tension |
| 28 | `ms_28_wre_he_bubble_crack` | W-Re 合金含氦气泡裂纹扩展 | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612 |
| 29 | `ms_29_nanocrystalline_graphene_fracture` | 纳米晶石墨烯断裂韧性与强度 | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612 |
| 30 | `ms_30_sic_graphene_crack_bridging` | SiC/石墨烯复合材料裂纹桥接增韧 | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612 |
| 31 | `ms_31_hea_crack_tip_amorphization` | CrMnFeCoNi 高熵合金裂纹尖端非晶相变 | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612 |
| 32 | `ms_32_al_non_schmid_dislocation` | FCC 铝非 Schmid 应力调控位错迁移 | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612, `schmid_force`=0.015, `escaig_force`=0.008, `normal_force`=-0.005 |
| 33 | `ms_33_niti_ni4ti3_interface_migration` | NiTi 合金含 Ni4Ti3 析出物相变界面迁移 | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612 |

### 烧结冲击激光与焊接（21 项）

| 编号 | 示例 ID | 标题 | 可调参数 |
|---:|---|---|---|
| 34 | `ms_34_gan_nanoparticle_sintering` | GaN 双纳米颗粒升温烧结 | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612, `target_temp`=1200.0 |
| 35 | `ms_35_alsi10mg_nanoparticle_sintering` | AlSi10Mg 纳米颗粒升温烧结 | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612, `size_ratio`=0.75, `target_temp`=1200.0 |
| 36 | `ms_36_bnnt_clamped_bending` | BN 纳米管两端固定弯曲 | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612 |
| 37 | `ms_37_cnt_vdw_collapse` | 碳纳米管范德华封装局部高压塌陷 | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612 |
| 38 | `ms_38_fe_bullet_graphene_penetration` | 子弹形铁弹丸穿透单层石墨烯 | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612, `impact_vel`=8.0 |
| 39 | `ms_39_crconi_void_spallation` | CrCoNi 中熵合金含随机空洞冲击层裂 | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612 |
| 40 | `ms_40_cuta_shock_diffraction` | 纳米晶 Cu-Ta 合金冲击加载与 XRD 衍射分析 | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612 |
| 41 | `ms_41_cluster_irrad_mos2_nanopore` | 惰性气体团簇辐照 MoS2 单层打孔 | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612, `support_mode`=suspended |
| 42 | `ms_42_ultrashort_laser_ttm` | 超短脉冲激光双温模型（fix ttm）辐照金属 | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612, `metal`=Cu, `electron_temp`=3000.0 |
| 43 | `ms_43_fs_laser_316l_wettability` | 飞秒激光调控 316L 不锈钢润湿性 | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612, `laser_treated`=yes |
| 44 | `ms_44_ti_nb_multilayer_deposition` | Ti/Nb 多层薄膜交替沉积生长 | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612 |
| 45 | `ms_45_mg_alloy_spinodal_decomposition` | 镁合金旋节分解相分离演化 | `size_scale`=1.0, `temperature`=600.0, `steps`=100, `seed`=202612 |
| 46 | `ms_46_nanocluster_deposition` | 基底纳米团簇沉积生长（fix deposit 团簇） | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612 |
| 47 | `ms_47_mos2_cvd_nucleation` | MoS2 化学气相沉积非晶胚胎成核 | `size_scale`=1.0, `temperature`=900.0, `steps`=100, `seed`=202612 |
| 48 | `ms_48_graphene_pseudogauge_shielding` | 石墨烯赝规范场弹性应变屏蔽 | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612, `strain_amp`=0.03 |
| 49 | `ms_49_defect_enhanced_thermal_cond` | 缺陷散射增强纳米尺度热导率（Si 掺 Ge） | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612, `ge_fraction`=0.15, `delta_temp`=80.0 |
| 50 | `ms_50_ice_shear_rigid_surface` | 刚性表面冰层剪切行为 | `size_scale`=1.0, `temperature`=240.0, `steps`=100, `seed`=202612, `wettability`=hydrophilic |
| 51 | `ms_51_droplet_impact_substrate` | 液滴撞击固体基底铺展-收缩-反弹 | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612, `impact_vel_A_ps`=2.5 |
| 52 | `ms_52_dual_cylinder_hot_press_weld` | 双圆柱加热棒热压焊接 + OVITO 实时成键分析 | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612, `weld_temp`=1100.0 |
| 53 | `ms_53_friction_stir_spot_welding` | Al-Al / Al-Mg 旋转球形工具摩擦搅拌点焊 | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612, `weld_pair`=Al-Mg |
| 54 | `ms_54_cu_ultrasonic_welding` | 铜板压紧与往复剪切超声波焊接 | `size_scale`=1.0, `temperature`=300.0, `steps`=100, `seed`=202612, `usw_amp_A`=2.0, `usw_period_ps`=1.0 |

