# ASC modeling operation manual

This manual is for someone using ASC for the first time. It follows the real operating order: install and launch, type a modeling request in the desktop app, load and edit a built-in example, write a natural-language request, use the Python command line, and decide whether a result succeeded.

Interface labels, button names, example titles, parameter names, and defaults come from the current source (`app/model_wizard.py`, `app/builder_hub.py`, `app/ai_panel.py`, `app/ai_model_workspace.py`, `app/model_recipes.py`, `app/official_examples.py`, `app/cavs_examples.py`, `app/example_frameworks.py`, `app/cube_3nm_recipe.py`, `app/cli.py`) and from the existing manuals. The desktop UI labels below are the Chinese labels shown by the application. This manual does not invent menus.

Related documents:

- [English README](../README.md) · [中文 README](../README.zh-CN.md)
- [Windows installation](../INSTALL.md) · [macOS installation](../INSTALL-macOS.md)
- [Desktop operation manual](../OPERATION_MANUAL.md)
- [Cu–TiB₂ static construction](CU-TIB2-STATIC.md)
- 中文详细版: [MODELING-MANUAL.zh-CN.md](MODELING-MANUAL.zh-CN.md)

---

## Contents

1. What ASC does and does not do
2. Installation and first launch
3. The three work areas and common buttons
4. Desktop modeling, step by step
5. Load and run a built-in example
6. Catalog of built-in examples
7. How to write a natural-language request
8. Search example frameworks, then compose the task
9. Cu–TiB₂ cube, hexagonal prism, and disk
10. Other supported tasks and copyable requests
11. Python command line
12. How to judge a result, and export formats
13. Known limitations
14. Troubleshooting
15. Privacy

---

## 1. What ASC does and does not do

ASC (Atomistic Structure Construction) is a local atomistic modeling workbench. You can:

- choose a template in **建模工作台** (Modeling Workbench), set parameters, and run steps;
- describe a structure in Chinese or English in **AI协助生成模型** (AI-assisted Modeling);
- plan and run the same kind of request from the Python command line, without a window.

ASC builds and exports geometry. Unless a workflow explicitly says that relaxation was performed, the result is normally an **unrelaxed** starting structure.

When the dependencies are installed and the request needs them, ASC can coordinate Atomsk, ASE, pymatgen, atomman, and configured LAMMPS helpers. That coordination is among modeling programs, not among several local language models.

Deterministic routes, including from-scratch Cu–TiB₂ static composites, sized nanowires, and example-framework search, do **not** require Ollama or LM Studio. Open-ended requests that the program cannot fully parse may depend on a local chat model.

---

## 2. Installation and first launch

The public download is a **source preview**, not a single EXE. Use the download currently linked from the README:

[ASC v0.3.4 source preview](https://github.com/lipengtao1985-tech/ASC/releases/download/v0.3.4-preview/ASC-v0.3.4-preview.zip)

Do not copy a developer machine's Python or Atomsk path into a public configuration.

### 2.1 Windows

1. Install **Python 3.11 x64**, including the `py` launcher. Check:

```bat
py -3.11 --version
py -3.11 -c "import struct; print(struct.calcsize('P') * 8)"
```

The second command should print `64`.

2. Download and **extract** the ZIP. Do not run scripts from inside the archive. Use a writable folder such as `C:\ASC`. Keep `app`, `asc`, `docs`, and the launcher scripts together.

3. Double-click `Install-Dependencies.cmd`. It creates `.venv` and installs the hashed packages in `requirements-core.lock.txt`. Equivalent commands are in [INSTALL.md](../INSTALL.md).

4. Install Atomsk separately from the [official download page](https://atomsk.univ-lille.fr/dl.php). The source package does **not** include the Atomsk executable.

5. Double-click `Start-ASC.cmd`, or `Start-ZH.cmd` for the Chinese interface and `Start-EN.cmd` for the English interface. If the engine is not found on first launch, select your `atomsk.exe`. To change it later, run `Configure-Atomsk.cmd`. You can also put the Atomsk directory on `PATH`, or set `ATOMSK_ENGINE` to the full path of `atomsk.exe`.

6. Optional: from **Miniforge Prompt**, enter the extracted folder and run `Install-Materials.cmd` for the separate pymatgen / atomman environment. Run `Install-LAMMPS.cmd` only if you need the exposed LAMMPS operations.

7. Optional local AI: install Ollama or LM Studio and start the local service. **Manual step-by-step modeling, and deterministic requests such as Cu–TiB₂ or a sized nanowire, do not require this.**

### 2.2 macOS

From the extracted folder:

```bash
bash Install-macOS.command
bash Start-macOS.command
```

See [INSTALL-macOS.md](../INSTALL-macOS.md). The preview has not treated macOS pymatgen, atomman, and LAMMPS integration as verified.

### 2.3 What you should see

- The top bar contains **打开结构**, **打开项目**, **保存项目**, **导出**, **结束本项目**, **停止任务**, **专家工具**, and **使用说明**.
- The workspace tabs are **建模工作台** and **AI协助生成模型**. The **专家工具** tab is hidden until you open it with the top **专家工具** button.
- If asked whether to continue the previous task or start a new one, a new user should choose **开始全新任务**.

### 2.4 Data directory

A new installation stores projects under `%LOCALAPPDATA%\ASC\projects`. `ASC_DATA` can point to another writable directory. Changing it does not migrate earlier projects.

### 2.5 Installation checks

```bat
.venv\Scripts\python.exe preflight.py
.venv\Scripts\python.exe -m pip check
.venv\Scripts\python.exe smoke_release.py
```

After installing the materials environment, you can also run `smoke_materials.py`. These checks do not replace inspection of a particular model.

---

## 3. The three work areas and common buttons

### 3.1 Modeling Workbench — 建模工作台

The top of this area has:

- the label **新工程模板：**
- a drop-down whose first item is **自定义 · 五步建模**, followed by the built-in example titles
- the button **载入模板 / 新建工程**

After an example is loaded, the middle shows the step list and the parameters of the current step. The right side shows the preview, **本步日志**, and **本步执行命令**.

Step status text includes **待执行**, **执行中**, **已完成**, **失败**, **需重算**, and **已停止**.

| Button | Role |
| --- | --- |
| 应用参数 | Apply the edited parameters of the current step. If you skip this, execution still uses the old values |
| 本步官方说明 | Open the official note for the selected step |
| 执行下一步 | Run only the next step |
| 连续完成剩余步骤 | Run the remaining steps |
| 停止 | Stop the current operation without deleting the project |
| 打开工程目录 | Open the project directory |

Some templates open the five-step builder, and others open the staged example builder. Both provide **应用参数**, **执行下一步**, and **连续完成剩余步骤**. The five-step caption “基础晶体 → 大晶胞 → 结构与界面 → 清理 → 导出” is an organizational guide, not a claim that every example has exactly five engine commands.

### 3.2 AI-assisted Modeling — AI协助生成模型

The heading is **AI 协助生成模型 / 对话实验室**.

- The request box placeholder says that unspecified items use example defaults.
- **Do not read that placeholder as permission to invent missing critical sizes.** For deterministic framework matches such as nanowires, polycrystals, grain boundaries, and dislocation supercells, missing critical sizes are asked for. Some frameworks reuse example defaults only after you explicitly write 「按例子默认」 or an equivalent phrase. See section 7.
- Buttons under the request box: **发送**, **停止**, **多工具建模示例**, **方案与执行详情**.
- On the right: the preview, the **结果版本 · 切换仅查看** list, and **从此版本继续**.
- Rotate by dragging, zoom with the wheel, and pan with Shift + drag. The full structure is stored in the project; the canvas may be sampled.
- **方案与执行详情** opens a drawer with **需求与界面讨论**, **命令方案**, and **执行当前方案**.

**发送** plans the request. If the plan has no open questions and assumptions are allowed, it continues into execution. It is not a draft-only button. Wait until execution and export have finished before judging the model.

### 3.3 Top buttons

| Button | Role |
| --- | --- |
| 打开结构 | Open an existing structure file |
| 打开项目 | Restore a saved `model-project.json` or `ai-plan.json` |
| 保存项目 | Save the workflow. This is not the same as exporting an atomic structure |
| 导出 | Move to the export step or output area for the current route. It is not a universal Save As dialog |
| 结束本项目 | After confirmation, stop and **delete** the current project directory. Copy out anything you need first |
| 停止任务 | Stop the current operation without deleting the project |
| 使用说明 | Open the local documentation entry |

---

## 4. Desktop modeling, step by step

This walkthrough uses a sized copper nanowire. Configure Atomsk first.

### 4.1 Type and send

1. Start ASC and open **AI协助生成模型**.
2. Click **新对话** if you want a fresh conversation. Saved project files are kept.
3. Paste:

```text
铜纳米线 直径10Å 长度40Å
```

4. Click **发送**.
5. Watch the status text and the conversation. If planning succeeds and nothing is missing, the current version continues into execution.

### 4.2 Read a clarification instead of treating it as success

If the request omits a critical size, for example:

```text
铜纳米线
```

ASC should ask for the diameter or radius and the axial length. It should not build a default nanowire and call that your result.

On the desktop, a missing size can appear as:

- **待补充：** in the conversation, or **需要补充：** in the details;
- or a failed plan whose conversation says **本次修订未通过校验，上一版工作已保留。**, followed by the concrete reason, such as a missing nanowire size.

In either case, the requested final structure was **not** produced. Add the missing sizes and click **发送** again.

The command line prints the question and exits with code **2** and status `needs_input`. See section 11.

### 4.3 Inspect the preview and project files

1. The right canvas is a preview. Large structures may be sampled, so **visible points are not an authoritative atom count**.
2. Use **结果版本 · 切换仅查看** to look at a completed version. Changing the selection only changes the view.
3. To continue from a completed version, select it, click **从此版本继续**, then type the next edit.
4. Open **方案与执行详情** to read the summary, steps, and assumptions.
5. Open the project directory for files. Desktop AI projects are timestamped folders under `projects` in the data directory. A command-line project created under `--output-dir` starts with `cli_`.

Typical nanowire files:

- `ai-task.json`: the request
- `ai-plan.json`: the plan
- `example-framework-search.json`: framework search record, when that path is used
- `model-project.json`: staged project
- `step_*.cfg`: intermediate structures
- `step_*_export*.lmp`: exported LAMMPS data
- `cli-result.json` and `cli-execution.json`: command-line summary and execution record

### 4.4 Export

1. Confirm that construction finished, rather than stopping at a question or an error.
2. The top **导出** button moves to the export step or output area for the current route. For a command plan it may switch to the corresponding builder.
3. Open the project directory and confirm that the export exists and is not empty.
4. The example export step defaults to `lmp`. Choices include `lmp`, `cfg`, `xsf`, `xyz`, `pos`, `cif`, and `pdb`. The extra-format field accepts space-separated formats, or `none`.
5. `xyz` does not keep the original cell. LAMMPS export first reduces cell tilt. An export is geometry; it does not contain a potential.

### 4.5 What a successful nanowire should show

A local command-line run of `铜纳米线 直径10Å 长度40Å` exited 0, used route `wire`, and produced **231** atoms. Desktop clicking was not re-accepted in this manual revision, but the same files and counts are what you should check. A sentence saying the model is done is not enough.

That run recorded these assumptions:

- the Cu lattice type was not stated, so the verified material table supplied fcc;
- the Cu lattice constant was not stated, so a = 3.615 Å was used;
- axial length 40 Å was converted with a = 3.615 Å to nz = 11;
- the lateral isolation vacuum was not stated, so the example-framework value 20 Å was kept and marked as not a user-specified model size.

---

## 5. Load and run a built-in example

Built-in examples are chosen from the **新工程模板：** drop-down in **建模工作台**. Categories include:

- 基础晶体
- 晶粒组织
- 表面与纳米结构
- 成分与点缺陷
- 位错与面缺陷
- 变形与复合结构
- 官网教程 · 分步实例
- CAVS教程 · 分步实例

### 5.1 Steps

1. Open **建模工作台**.
2. In **新工程模板：**, choose the example title, for example **圆柱纳米线**, **Al (111) 孪晶界**, or **Mg HCP 圆柱纳米线**.
3. Click **载入模板 / 新建工程**.
4. Select a step in the step list. The middle shows “第 N 步 ·” plus the step title, the step description, and the parameter form.
5. Edit parameters, then click **应用参数**. Invalid values produce a red message, for example when the base thickness or pillar radius exceeds the current cell.
6. Prefer **执行下一步** first, and read **本步日志** and **本步执行命令**.
7. After the inputs are reviewed, **连续完成剩余步骤** can finish the workflow.
8. After each step, the right summary shows the atom count, composition, and cell lengths, and notes that the structure has not been checked by energy relaxation.
9. When finished, the status line gives the final file path. Click **打开工程目录** and inspect the export.
10. If you change an earlier step, later steps are marked **需重算**. Re-run the affected steps. Do not treat an old preview as the result of the new parameters.

### 5.2 When editing parameters

- Use the unit in the field label. Most lengths are in Å. Do not enter `3.615e-10` in a field that asks for an Å lattice constant.
- Lattice type and orientation are physical inputs. Changing only the element name does not create a different phase.
- Example lattice constants are demonstration values, not a materials database.

### 5.3 Multi-tool examples

In **AI协助生成模型**, click **多工具建模示例**. The dialog title is **多工具建模示例与适用条件**. Select an example, read its steps, requirements, and execution status, click **将示例要求放入输入框**, then click **发送**.

One entry is **Cu/TiB₂ 球形纳米颗粒与刃型位错**. That spherical example is not the same workflow as the cube, hexagonal-prism, and disk from-scratch commands. Its full request is `app/cu_tib2_request.txt`.

---

## 6. Catalog of built-in examples

Defaults below come from the current `model_recipes.py`, `official_examples.py`, and `cavs_examples.py`. Each executable example ends with **检查模型** and **导出最终模型**. The check covers atom count, composition, cell, and finite coordinates. It is not relaxation or DXA.

### 6.1 Built-in crystals, grains, surfaces, and defects

| Title | Purpose | Structure steps, before check and export | Main adjustable parameters and defaults |
| --- | --- | --- | --- |
| 基础晶胞 / 化合物 | Smallest periodic cell | 建立基础晶胞 | Lattice default fcc; choices include sc, bcc, fcc, L12, fluorite, diamond, zincblende, rocksalt, perovskite, A15, C15, st, bct, fct, hcp, wurtzite, graphite, BN, C14, C36. Species default Cu. a default 3.615 Å. c default 5.21 Å, used only for tetragonal and hexagonal lattices |
| 定向单晶 / 超胞 | Orient and replicate | cell → orientation → expand | Orientation method default “指定立方晶向”, or “保持默认晶胞”. Axes default `[100] [010] [001]`. Repeats default 8×8×8 |
| 三维等轴多晶 | Periodic Voronoi grains | cell → grains → wrap → overlap cleanup | Box default 60×60×60 Å. Grain count default 8. Overlap threshold default 1.8 Å |
| 柱状多晶 | 2D Voronoi, then extend along Z | cell → grains → column extension → wrap → cleanup | Box X/Y default 60 Å. Grain count default 8. Z repeats default 12. Overlap threshold default 1.8 Å |
| 双晶粒 / 倾转晶界 | Two grains rotated oppositely about Z; interface normal X | cell → grains → wrap → cleanup | Box default 60×60×60 Å. Total rotation default 20 degrees. Overlap threshold default 1.8 Å |
| 薄膜 / 自由表面 | Add vacuum along Z | cell → orientation → expand → surface vacuum | Repeats default 8×8×4. Added vacuum default 20 Å |
| 球形纳米颗粒 | Keep atoms inside a sphere | cell → expand → cut → isolation vacuum | Repeats default 8×8×8. Radius default 10 Å. Vacuum default 20 Å |
| 圆柱纳米线 | Keep a cylinder along Z | cell → expand → cut → isolation vacuum | Repeats default 8×8×8. Radius default 10 Å. Vacuum default 20 Å |
| 含球形孔洞的块体 | Remove an internal sphere | cell → expand → cut | Repeats default 8×8×8. Radius default 10 Å |
| 石墨烯单层 | Extract one graphite layer | cell → extract layer → expand → interlayer vacuum | graphite, C, a default 2.46 Å, c default 6.7 Å. Repeats default 8×8×1. Vacuum default 20 Å |
| 单壁纳米管 | Build from chiral indices and extend | nanotube cell → extend → lateral spacing | Bond length a0 default 1.42 Å. m and n default 5 and 5. Species C. Axial repeats default 6. Vacuum default 20 Å |
| 随机置换固溶体 | Substitute a fraction of atoms | cell → expand → substitution | Solute default Ni. Fraction default 10% |
| 空位 / 随机空位群 | Randomly delete atoms | cell → expand → vacancy | Deleted atoms default 1 |
| 间隙原子 | Insert at a tetrahedral site | cell → expand → interstitial | Inserted species default Cu. Reference atom index default 1 |
| FCC 刃型位错对 | Oriented supercell with an opposite-sign edge pair | cell → orientation → expand → dislocation pair → wrap | Axes default `[1-10] [111] [-1-12]`. Repeats default 8×8×8. Dislocation X defaults 0.35 Lx and 0.65 Lx. Y default 0.51 Ly. Poisson ratio default 0.34. Burgers magnitude is a/√2 |
| FCC 螺型位错对 | Opposite-sign screw pair | same pattern | Axes default `[1-12] [1-1-1] [110]`. Position and Poisson defaults match the edge pair |
| FCC 滑移位错环 | Glide loop on the plane normal to Y | cell → orientation → expand → loop → wrap | Loop radius default 8 Å. Poisson ratio default 0.34 |
| FCC 层错初始构型 | Relative {111} shift of the upper crystal | cell → orientation → expand → fault → wrap | Axes default `[11-2] [111] [1-10]`. Cut Y/Ly default 0.51 |
| I / II / III 型裂纹 | Linear-elastic crack displacement field | cell → expand → crack field | Mode default I, choices I/II/III. Plane assumption default strain, choices strain/stress. Stress intensity default 10 GPa·Å^½. Shear modulus default 48 GPa. Poisson ratio default 0.34 |
| 拉伸 / 压缩 / 剪切晶体 | Uniform geometric strain | cell → expand → strain | Component default x, choices x/y/z/xy/xz/yz. Engineering strain default 0.02. Uniaxial Poisson ratio default 0 |
| 共格双层异质结构 | Two species stacked along Z | cell → second cell → expand → expand second phase → merge along Z | First species default Cu, a default 3.615 Å. Second species default Ni. Repeats default 8×8×4 |

These polycrystals are periodic Voronoi starting structures. They do not guarantee a special Σ boundary or an equilibrated boundary.

### 6.2 Official tutorial adaptations — 官网教程 · 分步实例 (6 executable entries)

These are reduced-size adaptations of Atomsk official methods. The originals remain on the official site. The output still needs later relaxation and analysis.

| Title | Steps | Adjustable parameters and defaults | Check after the run |
| --- | --- | --- | --- |
| Al (111) 孪晶界 | cell → orientation → expand → mirror the second crystal → merge the twin | Al, a default 4.02 Å. Axes `[11-2] [111] [1-10]`. Repeats default 3×8×3 | A twin boundary along Y. Periodic boundaries add another interface |
| Au 基底方柱 | cell → expand → carve a pillar and keep the base | Au, a default 4.08 Å. Repeats default 8×8×8. Section box. The radius field defaults to 9 Å. Base thickness default 6 Å | Atoms outside the pillar and above the base are removed. Pillar axis is Y. An oversized base or radius is rejected |
| Au 基底方柱阵列 | previous steps, then duplicate the pillar array | same; duplicated twice along X and Z; the base stays continuous | Confirm an array, not a single pillar |
| Au 基底圆柱 | same as the box pillar, section cylinder | Radius default 9 Å. Base thickness default 6 Å | Check the circular section and the retained base |
| Au 基底圆柱阵列 | cylinder, then array duplication | same | Check the array |
| 双球组合纳米颗粒 | cell → expand → combine two spherical regions | Al, a default 4.046 Å. Operation default add; choices add, intersect, rm, xor. Sphere radius default 12 Å | Centers are at X=0.35L and 0.65L. The radius must be smaller than half the box edge |

### 6.3 CAVS tutorial adaptations — CAVS教程 · 分步实例

These adapt the CAVS/ICME LAMMPS tutorial index. ASC builds **reduced geometry** with Atomsk. It does **not** run the original MD, energy scans, or polymer simulations.

**Executable structure recipes: 16**

| Title | Steps | Adjustable parameters and defaults | Not performed |
| --- | --- | --- | --- |
| Al FCC 晶胞（内聚能教程结构） | cell → expand | Al fcc, a default 4.05 Å. Repeats default 2×2×2 | Cohesive-energy or lattice-constant scan |
| Al <100> 单晶拉伸几何 | cell → orientation `[100] [010] [001]` → expand → geometric tensile strain | Repeats default 6×6×6. Strain component default x. Engineering strain default 0.02. Poisson ratio default 0.0 | MD tension and nucleation |
| Al <100> 单晶压缩几何 | same, compressive strain | Engineering strain default -0.02 | MD compression |
| Al Σ5(310) 对称倾转晶界 | upper grain → lower grain → merge along Y → overlap cleanup | Upper-grain a default 4.05 Å. Repeats default 2×4×2. Overlap threshold default 0.5 Å | Grain-boundary energy minimization and translation scan |
| Fe 对称倾转晶界（断裂教程结构） | Fe BCC upper grain → lower grain → merge along Y → cleanup | a default 2.86 Å. Repeats default 4×6×4. Overlap threshold default 0.5 Å | Fracture loading and stress output |
| Al FCC 层错初始构型 | cell → orientation `[11-2] [111] [1-10]` → expand → fault shift | Repeats default 4×6×3. Cut Y/Ly default 0.51 | Stacking-fault energy curve |
| Mg HCP 圆柱纳米线 | cell → expand → cylinder cut → lateral vacuum | Mg hcp, a default 3.21 Å, c default 5.21 Å. Repeats default 12×12×10. Radius default 8.0 Å. Vacuum default 20 Å | Nanowire MD deformation |
| Ni/Al FCC 双层结构 | cell → expand → Al layer cell → expand second phase → merge along Z | Ni, a default 3.52 Å. Repeats default 5×5×3. Second species default Al. Shared lattice constant default 3.52 Å | Automatic interface relaxation. This is a coherent approximation |
| Cu FCC 空位结构 | cell → expand → vacancy | Cu, a default 3.615 Å. Repeats default 4×4×4. Deleted atoms default 1 | Vacancy formation energy |
| Cu FCC 间隙结构 | cell → expand → interstitial | Repeats default 4×4×4. Inserted species default Cu. Reference index default 1 | Interstitial formation energy |
| Ni FCC 本征层错几何 | cell → orientation → expand → intrinsic fault shift | Ni, a default 3.52 Å. Repeats default 4×6×3. Cut Y/Ly default 0.51 | Intrinsic stacking-fault energy |
| Al FCC 刃型位错对（迁移率教程相关结构） | cell → orientation `[1-10] [111] [-1-12]` → expand → edge pair → wrap | Al, a default 4.05 Å. Repeats default 8×6×4. Dislocation X defaults 0.35 and 0.65. Y default 0.51. Poisson ratio default 0.34 | Dislocation-mobility MD. The original external BCC Ta configuration is not copied |
| Al 晶界生成（研究页缩小结构） | upper grain → lower grain → merge along Y → cleanup | a default 4.05 Å. Repeats default 2×4×2. Overlap threshold default 0.5 Å | Full degree-of-freedom scan |
| Al 单晶位错成核用超胞 | cell → orientation `[100] [010] [001]` → expand | Repeats default 6×6×6 | Loading |
| Mg HCP 双晶粒界面（缩小） | cell → bicrystal → wrap → cleanup | Mg hcp. Box default 40×40×30 Å. Total rotation default 30 degrees. Overlap threshold default 1.5 Å | Interface-energy calculation |
| Mg HCP 单晶拉伸几何 | cell → expand → geometric tensile strain | Repeats default 6×6×6. Strain component default z. Engineering strain default 0.02. Poisson ratio default 0.0 | MD. The indexed page returned 404 when collected; the structure is a conventional HCP Mg model |

**Documentation-only entries: 4.** They are recorded in the CAVS catalog with status documented. They are **not** in the executable model library, so they do not provide runnable construction steps and are not built automatically:

- Cu 晶界（索引指向 Al 晶界页）. The index link is the Al grain-boundary page; there is no separate Cu script. Use an Al Σ5 / grain-boundary example, or build a Cu bicrystal yourself.
- 聚合物链行为（文档）
- 无定形聚合物变形（文档）
- 聚乙烯无定形生成器（文档）

Do not treat these four entries as generated polymer or Cu grain-boundary models.

### 6.4 Checks after an example

1. The final check and export steps should be **已完成**.
2. Read the atom count and composition in the right summary. An uncut conventional FCC 4×4×4 supercell has 256 atoms; that is the introductory check in the operation manual, not the count of every example.
3. Open the project directory and confirm that the final export exists and is not empty.
4. Read the example caution. Geometric success is not relaxation, and it is not completion of the original tutorial simulation.

---

## 7. How to write a natural-language request

### 7.1 Include the required fields

- **Material / element**: Cu, Al, Mg, Ni, and so on.
- **Structure type**: nanowire, grain boundary, edge dislocation, twin, vacancy, Cu–TiB₂ composite.
- **Required sizes and units**: diameter or radius, axial length, supercell repeats, grain count, box lengths, particle edge. Lengths are read as **Å**. If you think in nanometres, convert first. Do not assume nm will be read as Å.
- **Order**: use “先…再…” (“first … then …”). Order changes a composed workflow. See section 8.
- State orientation, clearance, or relaxation only when you need them. Most geometry workflows do not relax.

### 7.2 Copyable requests

```text
铜纳米线 直径10Å 长度40Å
```

```text
先建铜刃型位错再裁成半径8Å长度30Å纳米线 扩胞5×5×5
```

```text
先建铜纳米线再植入刃型位错，半径8Å，长度30Å，扩胞5×5×5
```

```text
铝FCC刃型位错 扩胞 6×6×6
```

```text
Cu 空位 超胞 4×4×4 删除1个空位
```

```text
按例子默认做一个铜的孪晶
```

### 7.3 Missing sizes

ASC does not silently turn an unstated diameter, length, grain count, or box length into “your” size.

| Situation | Behavior |
| --- | --- |
| Nanowire missing radius or diameter, or missing axial length / cell repeats | Asks. Does not substitute the example radius or repeats |
| Sphere missing radius | Asks |
| Polycrystal missing grain count or box size | Asks |
| Vacancy request missing the number to delete | Asks for the vacancy count |
| Twin missing supercell repeats | Asks, and says to write 「按例子默认」 if the tutorial size should be used |
| Dislocation supercell missing repeats | Asks, and says 「按例子默认」 may be written |
| Aluminum grain boundary missing critical sizes | Asks, and says 「按例子默认」 may be written |

Command-line checks: `铜纳米线` and `做一个铝的晶界` both exited 2 with `needs_input`. The grain-boundary message is similar to:

```text
已在例子中检索到建模框架（cavs_al_sigma5），但关键尺寸未给出：cavs_sigma5_a.nx、…。请补充这些尺寸，或写明「按例子默认」。不会用例子默认尺寸冒充完成。
```

### 7.4 What 「按例子默认」 means

The program treats these phrases as permission to reuse example default sizes: “按例子”, “按示例”, “按教程”, “按官网”, “按CAVS”, “使用默认”, “沿用默认”, “教程尺寸”, and “例子默认”.

A tested request is:

```text
按例子默认做一个铜的孪晶
```

It matches the official twin example `official_twin` and sets the species to the requested Cu. It means you **explicitly allow** that example's default sizes. The assumption record says that the example default was used because the user declared it.

Notes:

- If you neither write this phrase nor give the size, do not expect a default size to be chosen for you.
- 「按例子默认」 is not a universal switch for every open-ended request. If the material is still missing, the program may still ask for the element.
- The request-box placeholder says unspecified items use example defaults. That hint is not identical to the clarification rules above. Trust the actual question and the assumption record.

### 7.5 Order words and expansion

- “先 A 再 B” sets the composition order.
- If one request gives both an axial length and an explicit supercell **扩胞** repeat, the current implementation uses the **explicit repeat**.
- If only the axial length is given, the axial repeat can be converted from the length and the lattice constant. Transverse repeats can be derived from the radius so that the cylinder fits in the box.

---

## 8. Search example frameworks, then compose the task

For a new modeling task, the deterministic path first searches built-in examples for a modeling framework, then adapts or combines them.

1. **Search**: score examples and write `example-framework-search.json` when a project directory exists.
2. **Bind**: use the material and sizes in the request when possible. Ask if a critical size is missing.
3. **Compile**:
   - one match becomes that example route, for example `wire` for a sized copper nanowire;
   - several examples that can be sequenced become a `commands` Atomsk workflow.
4. **Execute**: write intermediate structures and the export.

### 8.1 Dislocation first, then cut a nanowire

```text
先建铜刃型位错再裁成半径8Å长度30Å纳米线 扩胞5×5×5
```

Expected:

- route `commands`
- summary similar to composition of edge + wire, in the order stated by the request
- command titles: create the cell, orient, expand, insert the opposite-sign dislocation pair, wrap, then crop the geometry, add lateral vacuum, and export
- local command-line run: exit 0, **340** atoms, final structure `step_08_export.lmp`
- assumption recorded: lateral isolation vacuum was not stated, so the example-framework value 20 Å was kept

Check:

1. The integration mode and selected examples in `example-framework-search.json`.
2. In `ai-plan.json`, the dislocation step is before the crop.
3. Intermediate files include the dislocated structure and the cropped structure, for example `step_04_dislocation.cfg` and `step_06_shape.cfg`.
4. Whether the export box is small enough to clip the requested radius. With expand 5×5×5, a radius of 8 Å can be clipped along x.

### 8.2 Nanowire first, then insert a dislocation

```text
先建铜纳米线再植入刃型位错，半径8Å，长度30Å，扩胞5×5×5
```

Expected: route `commands`, but the crop is before the dislocation. The installed desktop previously executed this reverse order successfully and exported **340** atoms. The final coordinates differ between the two orders, so one does not replace the other.

Use the same checks, and confirm that cropping happened before the dislocation was inserted.

### 8.3 A search record is not the final structure

`example-framework-search.json` only records which frameworks were found. Success still requires finished execution, an existing export, and a check of atom count and geometry.

---

## 9. Cu–TiB₂ cube, hexagonal prism, and disk

Use the **from-scratch** commands. The older sphere-reference replacement flow needs an existing reference project and is not suitable for a clean installation.

Paste the whole request into **AI协助生成模型** and click **发送**, or pass the same text to the command line. The deterministic path does not need Ollama.

### 9.1 Full-size cube

```text
从零构建可调参数Cu–TiB₂立方静态模型
{
  "cu_a": 3.615,
  "repeat_x": 69,
  "repeat_y": 138,
  "repeat_z": 30,
  "core_y": 95,
  "core_z": 93,
  "poisson": 0.34,
  "tib2_a": 3.03,
  "tib2_c": 3.23,
  "edge": 30,
  "height": 30,
  "offset_y": 160.5,
  "clearance": 2
}
```

On Windows, a full-size cube of about 1.7 million atoms was built from an empty project and read back after export. It is large. Use the small example below for a first trial.

### 9.2 Hexagonal prism

Change the first line to:

```text
从零构建可调参数Cu–TiB₂六棱柱静态模型
```

The JSON may be the same, but `edge` is then the prism **corner-to-corner diameter**, and `height` is the prism height. The prism axis is z.

A local collaboration record says the installed app once completed the full-size hexagonal-prism command with about 1,713,760 atoms. The public note is more cautious about full-size prism acceptance. Use the audit file from your own export.

### 9.3 Disk

Change the first line to:

```text
从零构建可调参数Cu–TiB₂盘状静态模型
```

`edge` is the disk **diameter**, and `height` is the disk **thickness**. A thin disk can use `height` 6. The disk axis is z. Do not treat a cube or prism success as acceptance of a full-size disk.

All three shapes have small-cell from-scratch execution, export readback, and project-save checks.

### 9.4 Small cube, 9,501 atoms in a command-line run

This parameter set succeeded on the command line, route `tools`, **9,501** atoms:

```text
从零构建可调参数Cu–TiB₂立方静态模型
{"cu_a": 3.615, "repeat_x": 10, "repeat_y": 20, "repeat_z": 8, "core_y": 25.56, "core_z": 25.05, "poisson": 0.34, "tib2_a": 3.03, "tib2_c": 3.23, "edge": 8, "offset_y": 7.0, "clearance": 2, "shape": "cube", "height": 8}
```

That audit recorded:

- cell lengths about 44.27 × 51.12 × 50.46 Å
- counts Cu 9448, Ti 21, B 32
- 152 Cu atoms removed
- minimum Cu–TiB₂ distance about 2.819 Å
- surviving Cu coordinates preserved
- `relaxed` false
- `readback_passed` true
- exports `Cu_TiB2_Cube_0.8nm.xyz` and `Cu_TiB2_Cube_0.8nm.lmp`
- audit file `cube-3nm-audit.json`

A smaller set failed because the particle did not fit in the box:

```text
{"shape": "cube", "edge": 8.0, "clearance": 1.0, "repeat_x": 4, "repeat_y": 8, "repeat_z": 4, "core_y": 4, "core_z": 2, "offset_y": 10.0}
```

The error was that the cubic particle and its interface clearance must lie entirely inside the simulation box. Parsed parameters are not necessarily a legal geometry.

### 9.5 Every field

Lengths are in Å. Omitted fields use the defaults.

| Field | Default | Allowed range | Meaning |
| --- | --- | --- | --- |
| `cu_a` | 3.615 | 3.4 to 3.9 | Cu lattice constant |
| `repeat_x` | 69 | 1 to 150, integer | Cu repeats along x |
| `repeat_y` | 138 | 1 to 250, integer | Cu repeats along y |
| `repeat_z` | 30 | 1 to 100, integer | Cu repeats along z |
| `core_y` | 95 | 0 to 650 | Edge-dislocation core y |
| `core_z` | 93 | 0 to 650 | Edge-dislocation core z |
| `poisson` | 0.34 | 0.01 to 0.49 | Poisson ratio used to build the dislocation |
| `tib2_a` | 3.03 | 2.8 to 3.3 | TiB₂ lattice constant a |
| `tib2_c` | 3.23 | 3.0 to 3.5 | TiB₂ lattice constant c |
| `edge` | 30 | 5 to 60 | Cube edge; prism corner-to-corner diameter; disk diameter |
| `height` | 30 | 2 to 60 | Prism height or disk thickness. Ignored for a cube |
| `offset_y` | 160.5 | -300 to 300 | Particle-center offset from the dislocation core along y |
| `clearance` | 2 | 0.1 to 5 | Extra clearance when cutting the cavity in Cu |
| `shape` | cube | cube, hexagonal_prism, disk | Normally chosen by the title |

The JSON object may contain only these fields. Unknown fields are rejected.

Geometry constraints:

- The dislocation core must be inside the box.
- The particle and its clearance must lie entirely inside the box.
- The absolute value of `offset_y` must be greater than the cavity half-width and smaller than Ly/2.
- The Cu matrix budget is 2 million atoms, estimated as about `6 * repeat_x * repeat_y * repeat_z`. Reduce the repeats if this is exceeded.

Orientation: Cu x is along [-1 2 -1], y along [-1 0 1], z along [1 1 1]. The dislocation line is x, and the Burgers vector is along y with magnitude `cu_a/sqrt(2)`. The particle center is `(Lx/2, core_y + offset_y, core_z)`.

### 9.6 Pipeline and checks after export

Pipeline: oriented FCC Cu → edge dislocation → independent TiB₂ → crop to the shape → cut a cavity in Cu → embed and merge → export extended XYZ, LAMMPS atomic data, and an audit JSON. **No relaxation.**

After export:

1. In command-line `cli-result.json`, `success` is true, `status` is `completed`, and `route` is `tools`.
2. `acceptance.json` has `passed` true.
3. Open `cube-3nm-audit.json`. Check that `parameters` matches the submitted values, `counts` contains Cu, Ti, and B, `readback_passed` is true, and `relaxed` is false.
4. Confirm that the `.xyz` and `.lmp` files exist and are not empty.
5. For a later LAMMPS run, the open direction is suggested as boundary `p p f`. That is a later simulation setting, not a relaxation already done by ASC.

A shape title without JSON uses that shape's default parameters. The defaults are large and are not a good first trial.

---

## 10. Other supported tasks and copyable requests

This table describes capabilities covered by the current code and existing tests. It is not a guarantee for every wording.

| Task | Copyable request | Note |
| --- | --- | --- |
| Sized nanowire | `铜纳米线 直径10Å 长度40Å` | Missing sizes are asked for |
| Dislocation, then nanowire | `先建铜刃型位错再裁成半径8Å长度30Å纳米线 扩胞5×5×5` | Route commands |
| Nanowire, then dislocation | `先建铜纳米线再植入刃型位错，半径8Å，长度30Å，扩胞5×5×5` | Reverse order; coordinates differ |
| Twin using example sizes | `按例子默认做一个铜的孪晶` | The default phrase must be explicit |
| Aluminum edge dislocation | `铝FCC刃型位错 扩胞 6×6×6` | Tested with repeats 6×6×6 |
| Vacancy | `Cu 空位 超胞 4×4×4 删除1个空位` | Missing delete count is asked for |
| Small natural-language Cu–TiB₂ cube | `从零构建含刃型位错的铜基体，嵌入边长8Å的TiB2立方颗粒，界面间隙2Å。基体重复约10×20×8个常规晶胞。` | Tests checked edge 8 and repeats 10×20×8 |
| Multi-tool examples | Insert from **多工具建模示例** | Includes mixed-tool construction, atomman aluminum edge dislocation, pymatgen SrTiO3 surface, and spherical Cu/TiB₂ |

Do not describe the following as completed by ASC:

- MD, energy scans, fracture loading, or polymer generation from the original CAVS tutorials;
- the 4 documentation-only CAVS entries;
- a model whose chemical formula, grain count, or particle size was guessed because it was not specified;
- an equilibrated structure after geometry construction.

If a request names a combination that has no general adapter, ASC should fail explicitly rather than substitute another material.

---

## 11. Python command line

The command line uses the same planning logic as the desktop, without a window. 3D preview and clicking examples remain desktop features.

### 11.1 From the source root

The source root contains `asc/`, `app/`, and `ASC-CLI.cmd`. After dependencies are installed, prefer that folder's `.venv`:

```bat
.venv\Scripts\python.exe -m asc "铜纳米线 直径10Å 长度40Å"
.venv\Scripts\python.exe -m asc --file request.txt
ASC-CLI.cmd "铜纳米线 直径10Å 长度40Å"
```

If `.venv\Scripts\python.exe` exists beside `ASC-CLI.cmd`, the script uses it for `python -m asc`. Otherwise it uses `python` from `PATH`.

### 11.2 Installed layout with only the app package

Some installed copies have no top-level `asc` package. From the parent of the `app` directory:

```bat
python -m app "铜纳米线 直径10Å 长度40Å"
python -m app --file request.txt --json
```

Do not assume every installation can run `python -m asc`.

### 11.3 Arguments

```text
usage: asc [-h] [-f FILE] [-o OUTPUT_DIR] [--engine ENGINE] [--plan-only]
           [--json]
           [query]
```

| Argument | Meaning |
| --- | --- |
| `query` | Modeling request text |
| `-f` / `--file` | Read the request from a UTF-8 text file. The file may contain several lines, such as a title plus JSON |
| `-o` / `--output-dir` | Create a timestamped project starting with `cli_` under this directory |
| `--engine` | Path to the Atomsk executable |
| `--plan-only` | Plan only; do not execute |
| `--json` | Print a JSON summary at the end |
| `-h` / `--help` | Show help |

If there is no request text and no `--file`, the command reports an error and exits 2. An empty request file also fails.

### 11.4 Exit codes

| Exit code | Status | Meaning |
| --- | --- | --- |
| 0 | `planned` or `completed` | Planning succeeded, or planning and execution succeeded |
| 2 | `needs_input` | More information is required, or the request text is missing. Not success |
| 1 | failure | Execution error, unsupported route, or similar |

### 11.5 Output

Each run creates a project directory and writes `cli-result.json`. A successful execution also writes `cli-execution.json`. The terminal prints the project directory, and on success the final structure and atom count.

### 11.6 Success example

```bat
.venv\Scripts\python.exe -m asc "铜纳米线 直径10Å 长度40Å" --json
```

Expected: exit 0, `success` true, `status` `completed`, `route` `wire`, 231 atoms.

Plan only:

```bat
.venv\Scripts\python.exe -m asc "铜纳米线 直径10Å 长度40Å" --plan-only --json
```

Expected: exit 0, `status` `planned`, no final structure.

For a multi-line Cu–TiB₂ request in a UTF-8 file `request.txt`:

```bat
.venv\Scripts\python.exe -m asc --file request.txt --output-dir asc-out --json
```

### 11.7 Missing-size examples

```bat
.venv\Scripts\python.exe -m asc "铜纳米线" --json
```

Expected: exit 2, `success` false, `status` `needs_input`, and a message that the diameter or radius and the axial length or axial repeats are missing.

```bat
.venv\Scripts\python.exe -m asc "做一个铝的晶界" --json
```

Expected: exit 2, with a prompt to supply the sizes or write 「按例子默认」.

### 11.8 Routes supported by the command line

Headless execution supports:

- `tools`, for example from-scratch Cu–TiB₂ static composites
- `commands`, for example a composed dislocation and nanowire
- model-recipe routes, for example `wire`

An unsupported route fails instead of pretending to finish.

---

## 12. How to judge a result, and export formats

| Class | How to recognize it | What to do |
| --- | --- | --- |
| Success | Command-line exit 0 and `status` `completed`; a final structure in the project; atom count greater than 0. Desktop steps are completed, and the export is in the project directory | Then check counts, elements, sizes, and the audit file |
| Needs input | Open questions, or command-line exit 2 and `needs_input` | Add the sizes, or write 「按例子默认」 where that is accepted, and submit again |
| Failure | Exit 1, or the desktop reports that the revision failed, a step failed, or parameters were rejected | Read the concrete error. Keep the last successful result. Do not treat the failure message as a new model |

Check at least:

1. Total and per-element atom counts.
2. Cell lengths and units.
3. Whether the requested radius, length, or edge is actually present.
4. Which sizes in the assumptions came from example defaults or conversion.
5. Whether the export can be read back.
6. Whether the audit says the structure was not relaxed.

| Format | Use |
| --- | --- |
| lmp | LAMMPS data. Geometry and types, no potential |
| cfg | Richer structure attributes |
| xyz | Coordinates. Does not keep the original cell |
| xsf | Structure exchange |
| cif | Crystal |
| pos | VASP-related coordinates |
| pdb | PDB |

The from-scratch Cu–TiB₂ workflow writes both extended XYZ and LAMMPS atomic data.

---

## 13. Known limitations

- This manual revision did not re-test desktop button clicks. Command-line results and earlier records are not the same as a new UI click test.
- Open-ended local-model tasks depend on a working Ollama or LM Studio service. Deterministic routes should not pretend to succeed when the model fails.
- If one request gives both an axial length and an expansion, the explicit expansion wins.
- A small expansion can clip the requested nanowire radius.
- An unspecified isolation vacuum may keep the example default and should be recorded as an assumption.
- Cu–TiB₂ and many example outputs are static, unrelaxed structures.
- Documentation-only CAVS entries are not built automatically.
- The public source preview requires you to install Python 3.11 and dependencies. It is not a single-file installer.
- Do not overwrite the public `paths.py` with an installed local `paths.py`.
- The request-box placeholder mentions example defaults, but deterministic requests that lack critical sizes ask for them. See section 7.

---

## 14. Troubleshooting

| Symptom | Check |
| --- | --- |
| Asked to run Install-Dependencies.cmd first | `.venv` has not been created |
| Atomsk not found | Run `Configure-Atomsk.cmd`, or set `--engine`, `ATOMSK_ENGINE`, or `PATH` |
| Dependency or hash installation fails | See [INSTALL.md](../INSTALL.md). Do not drop `--require-hashes` just to continue |
| Command-line exit code 2 | Read the question and supply the sizes. This is expected |
| `python -m asc` works in the source tree, but an installation cannot find asc | Use `python -m app` |
| Parameters changed but the result did not | Click **应用参数** after editing, and check whether later steps are **需重算** |
| Cu–TiB₂ says the particle must be inside the box | Increase matrix repeats, or reduce edge, height, or clearance, and check core and offset_y |
| Expansion rejected as too large | Reduce repeats. The Cu–TiB₂ path has a budget of about 2 million Cu atoms |
| Empty OpenGL view | Update the graphics driver, or set `ATOMSK_RENDERER=cpu` |
| Local AI unavailable | Start Ollama or LM Studio, or use a deterministic request or a built-in example |
| The conversation says done, but there is no export | Trust the files in the project directory, not the sentence alone |

Keep the project directory and logs when reporting a problem, but do not upload credentials or private projects.

---

## 15. Privacy

Do not commit or upload credentials, private projects, model weights, developer personal configuration, or collaboration notes that contain local absolute paths. Keep a machine-specific `paths.py` local.

---

*This manual describes ASC itself. Read third-party tutorials on their original sites.*
