# Cu/TiB₂ 球形纳米颗粒与刃型位错

[English](#spherical-tib₂-nanoparticle-and-edge-dislocation-in-copper)

![最终模型的侧视图，Ti 为橙色，B 为蓝色，DXA 位错线为绿色](Cu-TiB2-side-90deg.png)

最终结构的 90° 侧视图。黑框为模拟盒，图中隐藏了 Cu 原子以显示内部。橙色为 Ti、蓝色为 B、绿色为 OVITO DXA 识别的位错线。

1. **加载示例。** 配置 Atomsk 后，在 AI 工作台开启新对话，点击「多工具建模示例」，选择「Cu/TiB₂ 球形纳米颗粒与刃型位错」，点击「将示例要求放入输入框」并发送。[完整建模要求](../../app/cu_tib2_request.txt)
2. **单独生成球形颗粒。** 先扩展六方 AlB₂ 型 TiB₂ 晶格，再以固定中心裁剪出半径 12 Å 的球体，保留球内原有的 Ti 和 B 原子。
3. **把颗粒嵌入含位错的铜基体。** 先用 Atomsk 在 FCC Cu 中沿 z 方向植入一条刃型位错。将颗粒中心放在基体中心沿 +x 偏移 22 Å 的位置，移除该位置半径 14 Å 范围内的 Cu 原子，再将颗粒填入孔中。孔外 Cu 原子保留位错引入后的坐标。
4. **检查并导出。** 实跑得到 **88,189 个原子**（Cu 87,346、Ti 286、B 557），移除 974 个 Cu 原子，最小 Cu–颗粒原子距离为 **2.186 Å**。OVITO DXA 识别到一段约 **103.4 Å** 长的位错线。输出为扩展 XYZ 和 LAMMPS atomic data。

图中展示的是能量弛豫前的几何嵌入结构，颗粒中心与位错线在初始结构中彼此分开。

## Spherical TiB₂ nanoparticle and edge dislocation in copper

The 90° side view hides the Cu atoms to reveal the interior. The black outline marks the simulation box, orange and blue mark Ti and B, and the green line is the dislocation detected by OVITO DXA.

1. **Load the example.** With Atomsk configured, start a new chat in the AI workspace. Open **Multi-tool modeling examples**, select **Cu/TiB₂ spherical nanoparticle and edge dislocation**, place the example in the input box, and send it. [Full model request in Chinese](../../app/cu_tib2_request.txt)
2. **Cut a spherical nanoparticle.** Replicate a hexagonal AlB₂-type TiB₂ lattice and keep its Ti and B atoms inside a sphere of radius 12 Å.
3. **Embed the particle in the dislocated matrix.** Use Atomsk to insert an edge dislocation along z in FCC Cu. Position the particle center 22 Å from the matrix center along +x. Remove Cu within 14 Å of the particle center, retain all other Cu coordinates, and insert the particle into the cavity.
4. **Inspect and export.** The run produced **88,189 atoms** (87,346 Cu, 286 Ti, 557 B) and removed 974 Cu atoms. The minimum Cu-to-particle distance was **2.186 Å**. OVITO DXA detected one dislocation segment about **103.4 Å** long. The model was exported as extended XYZ and LAMMPS atomic data.

The image shows the structure after geometric placement and before energy relaxation. The particle center is offset from the dislocation line in the initial configuration.
