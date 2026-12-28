# ASC modeling operation manual (detailed English edition)

This manual is for people using ASC (Atomistic Structure Construction) for the first time. In the order you actually work, it explains: how to get the download, how to install on Windows and macOS, how to install dependencies and configure Atomsk, how to start the desktop app and the Python command line, where project files are stored, how to write a modeling request, what to do when the software asks a question, what 「按例子默认」 ("use the example defaults") means, how example-framework search works, how to adjust the built-in examples and the Cu–TiB₂ composite models, how to view results and check atom counts and audit files, how to export, how to continue or revise a task, how local AI differs from offline deterministic planning, and how to troubleshoot.

The interface labels, button names, example titles, parameter names, defaults, command-line options, and error messages come from the current public source (`app/`, `asc/`, the launcher scripts, `INSTALL.md`, `INSTALL-macOS.md`, `OPERATION_MANUAL.md`) and from command-line runs made for this manual on Linux with Atomsk b0.13.1 and no local AI running. The manual does not invent buttons or behavior. **Desktop button clicks were not tested for this revision.** Anything written from the source alone, without a run, is marked "not tested".

The desktop interface is Chinese by default when started with `Start-ZH.cmd`, and English when started with `Start-EN.cmd` or `Start-ASC.cmd` (the release default language is English). This manual gives the English label first and the Chinese label in parentheses where the two differ. Some example titles, such as the Au substrate pillars and the CAVS examples, have no English translation and stay in Chinese even in the English interface. Modeling requests can be written in Chinese or English; the Chinese request texts below are the ones that were actually run.

Related documents:

- [English README](../README.md) · [中文 README](../README.zh-CN.md)
- [Windows installation](../INSTALL.md) · [macOS installation](../INSTALL-macOS.md)
- [Desktop operation manual](../OPERATION_MANUAL.md) (the three work areas, interface labels, and the difference between saving and exporting)
- [Cu–TiB₂ static construction](CU-TIB2-STATIC.md)
- 中文版：[MODELING-MANUAL.zh-CN.md](MODELING-MANUAL.zh-CN.md)

---

## Contents

1. Before you start: what ASC does and does not do
2. Obtaining the download
3. Windows installation
4. macOS installation
5. Dependencies, optional tools, and Atomsk configuration
6. Starting the desktop app
7. Project folders and the data directory
8. Getting to know the interface
9. Modeling Workbench: loading and running a built-in example
10. The five-step interface and custom modeling
11. AI-assisted Modeling: typing, sending, and reading the reply
12. How to write a natural-language modeling request
13. Clarification questions: what to do when the software asks
14. 「按例子默认」 (use the example defaults)
15. Example-framework search and composition
16. Catalog of built-in examples and all adjustable parameters
17. Particle shapes and Cu–TiB₂ static composite models
18. Viewing results, checking atom counts, and audit files
19. Exporting
20. Continuing, revising, and undoing a task
21. Local AI versus offline deterministic planning
22. Python command line
23. Worked examples (complete request text and JSON)
24. Telling success, needs-input, and failure apart
25. Known limitations and observed anomalies
26. Troubleshooting
27. Privacy and what not to upload
28. What this manual verified

---

## 1. Before you start: what ASC does and does not do

### 1.1 What ASC is

ASC is an atomistic structure modeling workbench that runs on your own computer. It organizes modeling programs such as Atomsk into workflows that can be executed and checked step by step. There are three ways to build a model:

| Way | Entry point | Good for |
| --- | --- | --- |
| Step-by-step from a template | Desktop **Modeling Workbench** (建模工作台) | Seeing and editing every parameter and checking intermediate structures |
| Describing the model in words | Desktop **AI-assisted Modeling** (AI协助生成模型) | Writing what you want and letting ASC plan and execute |
| Running without a window | **Python command line** `python -m asc` | Scripts, servers, reproducing runs; no 3D preview |

### 1.2 What it can do

- Build primitive unit cells, oriented single crystals, and supercells.
- Build 3D polycrystals, columnar polycrystals, bicrystals / tilt boundaries, twin boundaries, and Σ5 boundaries.
- Build thin films / free surfaces, spherical nanoparticles, cylindrical nanowires, spherical voids, graphene monolayers, and single-walled nanotubes.
- Build solid solutions, vacancies, and interstitial atoms.
- Insert FCC edge/screw dislocation pairs and glide loops, and construct stacking faults, crack displacement fields, and uniform strain.
- Join coherent bilayers.
- Run reduced-size adaptations of the official Atomsk tutorials and the CAVS tutorials, plus the six-package official example catalog in §16.10 (buildable or linked to existing models).
- Build from scratch a static composite: a TiB₂ cube, hexagonal prism, or disk embedded in a Cu matrix that contains an edge dislocation.
- For some requests that spell out the steps, carry out geometry operations such as creation, translation, cropping, and export with ASE and other tools.

### 1.3 What must not be treated as already done

- ASC focuses on **geometry construction and export**. Unless a workflow explicitly says it relaxed the structure, the result is an **unrelaxed** initial structure. Suitable potentials and relaxation or molecular dynamics are still needed afterwards.
- The MD, energy scans, fracture loading, and polymer simulations of the CAVS tutorials are **not** executed.
- An exported LAMMPS data file contains geometry and atom types only, **not a potential**.
- The number of dots on the canvas is not the authoritative atom count; large structures may be sampled for display.
- The word "completed" in the conversation does not mean the export file has been written and checked.

### 1.4 What you need

| Item | Required? | Notes |
| --- | --- | --- |
| Python 3.11 | Required | Windows needs 64-bit Python with the `py` launcher |
| Core dependencies | Required | Installed into `.venv` in the extracted folder by `Install-Dependencies.cmd` (Windows) or `Install-macOS.command` (macOS) |
| Atomsk | Required for Atomsk routes | Download separately from the official site; the source package does not include Atomsk |
| pymatgen / atomman environment | Optional | Only needed for workflows that use these tools |
| LAMMPS | Optional | Only needed for the exposed LAMMPS operations |
| Ollama or LM Studio | Optional | Only open-ended requests that the program cannot parse completely may need it |

---

## 2. Obtaining the download

1. Open the ASC repository on GitHub: <https://github.com/lipengtao1985-tech/ASC>.
2. Find the download link at the top of the README. The current README points to the **ASC v0.3.4 source preview**:
   [ASC-v0.3.4-preview.zip](https://github.com/lipengtao1985-tech/ASC/releases/download/v0.3.4-preview/ASC-v0.3.4-preview.zip)
3. Alternatively, open the repository's **Releases** page, choose `v0.3.4-preview`, and download the ZIP attached there.
4. The download is a **source preview package**, not a single EXE and not a macOS .app/DMG.
5. Extract the ZIP before running any script in it. Do not double-click scripts inside the ZIP.

Notes:

- **Code → Download ZIP** on the repository home page downloads the current `main` branch source, which may be newer than the Release attachment. Both should contain `app`, `asc`, `docs`, and the launcher scripts.
- If the ZIP has no `asc` folder or no `ASC-CLI.cmd`, `python -m asc` is unavailable; use `python -m app` instead (see section 22).

---

## 3. Windows installation

### 3.1 Install Python 3.11 x64

1. Install **Python 3.11 x64** from the [python.org Windows downloads](https://www.python.org/downloads/windows/), keeping the **Windows Python launcher (`py`)**.
2. Open Command Prompt and check:

```bat
py -3.11 --version
py -3.11 -c "import struct; print(struct.calcsize('P') * 8)"
```

3. The first command should print `Python 3.11.x`; the second should print `64`. If `py` is not found, reinstall with the launcher selected and reopen Command Prompt.

### 3.2 Extract

1. Extract the ZIP into a writable folder, for example `C:\ASC`.
2. Avoid protected folders such as `Program Files`, and avoid temporary folders inside sync services.
3. Paths containing spaces were tested, but a short path is more convenient for external scientific tools.
4. Check that the extracted folder contains `app`, `asc`, `docs`, `licenses`, `Install-Dependencies.cmd`, `Start-ASC.cmd`, and `ASC-CLI.cmd` together. Do not download individual Python files.

### 3.3 Install the core dependencies

1. Double-click `Install-Dependencies.cmd`.
2. It will:
   - create `.venv` in the extracted folder (without inheriting system packages);
   - install the pinned versions in `requirements-core.lock.txt` and check their SHA-256 hashes;
   - run `pip check`.
3. On success the window shows `Installation finished. Start with Start-ASC.cmd`. On failure it shows `Installation failed. Python 3.11 x64 and internet access are required.`
4. Equivalent manual commands, run in the extracted folder:

```bat
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip --isolated install --require-hashes -r requirements-core.lock.txt
.venv\Scripts\python.exe -m pip check
```

5. Core dependencies include PySide6, NumPy, SciPy, ASE, the OVITO Python module, PyOpenGL, Requests, and JSON Schema. `No broken requirements found` only means the dependencies are consistent; it does not verify graphics drivers or every modeling operation.
6. Do not remove `--require-hashes` just to get the installation to continue.

### 3.4 Install Atomsk

See section 5.

### 3.5 First launch

Double-click `Start-ASC.cmd`. Use `Start-ZH.cmd` for the Chinese interface and `Start-EN.cmd` for the English interface. If `.venv` does not exist, the window says `Run Install-Dependencies.cmd first.` and exits.

---

## 4. macOS installation

The macOS version is a source preview, not a signed or notarized .app/DMG.

1. Install **Python 3.11** for your Mac architecture (Apple Silicon or Intel). Do not mix Intel and ARM Python or packages.
2. Extract the source package and open Terminal in that folder.
3. Install dependencies (internet required):

```bash
bash Install-macOS.command
```

   The script checks that Python is 3.11, creates `.venv`, installs from `requirements-macos.txt`, and runs `pip check`. On success it prints `Installation complete. Run bash Start-macOS.command`.
   `requirements-macos.txt` pins direct dependencies but is not a complete hashed platform lock.
4. Start:

```bash
bash Start-macOS.command
```

   If `.venv` does not exist, it prints `Run bash Install-macOS.command first.`
5. The macOS launcher uses the CPU renderer by default. To try the experimental OpenGL renderer:

```bash
ATOMSK_RENDERER=gpu bash Start-macOS.command
```

6. Atomsk: install it separately, then put `atomsk` on `PATH`, set `ATOMSK_ENGINE` to its full path, or select it in the first-run dialog. You may skip Atomsk setup to use the viewer and ASE features.
7. Data directory: new installations use `~/Library/Application Support/ASC`.
8. The Windows-only Conda and LAMMPS lock files must not be used on macOS. pymatgen, atomman, and LAMMPS integration on macOS is not validated by this preview.

---

## 5. Dependencies, optional tools, and Atomsk configuration

### 5.1 Configure Atomsk

1. Download and extract Atomsk from the [official Atomsk download page](https://atomsk.univ-lille.fr/dl.php). Windows uses `atomsk.exe`; macOS uses `atomsk`.
2. On first launch, if the engine is not found, a dialog titled **配置 Atomsk** (Configure Atomsk) appears:

```text
尚未找到 Atomsk 引擎。是否选择已安装的 atomsk.exe？
选择“否”可先使用查看和 ASE 功能；以后运行 Configure-Atomsk.cmd 配置。
```

   (The Atomsk engine was not found. Select the installed atomsk.exe? Choose "No" to use the viewer and ASE features first; run Configure-Atomsk.cmd later to configure it.)
3. Choose **Yes** and select `atomsk.exe` in the file dialog **选择官方 Atomsk 引擎** (Select the official Atomsk engine).
4. If the wrong file is chosen, the message is `请选择实际存在且可执行的 atomsk.exe。` (Please select an atomsk.exe that exists and is executable.)
5. To change the engine later, run `Configure-Atomsk.cmd` on Windows, or `.venv/bin/python configure.py` on macOS.
6. The selection is saved in `settings.json` in the data directory, not in the source folder. Selection only checks the path and file name; it does not authenticate the file. Select the engine you obtained from the official source.

The order in which ASC looks for Atomsk (source `app/paths.py`):

1. the environment variable `ATOMSK_ENGINE`;
2. `atomsk_engine` saved in `settings.json`;
3. `atomsk` on `PATH`;
4. `engine/atomsk.exe` (Windows) or `engine/atomsk` in the extracted folder.

To set it for the current Command Prompt only:

```bat
set "ATOMSK_ENGINE=C:\Tools\Atomsk\atomsk.exe"
Start-ASC.cmd
```

The command line can also take `--engine` (see section 22).

### 5.2 Optional: pymatgen and atomman (Windows)

These tools use a separate environment because their dependencies differ from the core display environment.

1. Install [Miniforge](https://github.com/conda-forge/miniforge) for Windows x64.
2. Open **Miniforge Prompt** and change into the extracted folder.
3. Run `Install-Materials.cmd`. It creates `.materials-conda` from `materials-conda-win64.lock.txt`.
4. The default adapter looks for `.materials-conda\python.exe`. Advanced users can set `ATOMSK_MATERIALS_PYTHON` to another interpreter, but that configuration is not covered by the packaged smoke test.

### 5.3 Optional: LAMMPS (Windows)

After installing the core dependencies, run `Install-LAMMPS.cmd`. It installs the LAMMPS Python package into `.venv`. Installing LAMMPS does not make every LAMMPS command available through ASC; only exposed, validated adapter operations are available. Energy minimization needs a suitable potential.

### 5.4 Optional: local AI

See section 21.

### 5.5 Installation checks

In the extracted folder:

```bat
.venv\Scripts\python.exe preflight.py
.venv\Scripts\python.exe -m pip check
.venv\Scripts\python.exe smoke_release.py
```

After installing the material tools you can also run `smoke_materials.py`. `preflight.py` reports whether modules, the engine, and the manual can be found; the smoke tests actually build small structures and read back exports. These checks do not replace checking your own modeling results. On macOS, replace `.venv\Scripts\python.exe` with `.venv/bin/python`.

---

## 6. Starting the desktop app

1. Windows: double-click `Start-ASC.cmd` (or `Start-ZH.cmd` / `Start-EN.cmd`). macOS: `bash Start-macOS.command`.
2. The window title is **ASC · Atomistic Structure Construction**, and the blue title bar reads **ASC · Atomistic Structure Construction    |    AI 辅助材料建模** (AI-assisted materials modeling).
3. If there is a previous session, a dialog titled **开始建模任务** (Start modeling task) asks **继续上一次任务，还是开始全新任务？** (Continue Previous Task or Start New Task?), with the note **全新任务清空当前对话、任务记忆和三维显示；已保存的工程文件保留。** (A new task clears the current conversation, task memory, and 3D display; saved project files are kept.)
   - New users, or anyone starting over: click **Start New Task** (开始全新任务).
   - To continue: click **Continue Previous Task** (继续上一次任务), the default button.
4. After startup the **AI-assisted Modeling** work area is shown.
5. Interface language: `Start-ZH.cmd` selects Chinese and `Start-EN.cmd` selects English. The release default language is English (`release-default.json`). In the English interface some example titles (for example the Au substrate pillars and the CAVS examples) are not translated and remain in Chinese.
6. If a task is still running when you close the window, ASC shows **任务进行中 / 请先停止或完成任务。** (Task in progress / Please stop or finish the task first.)

---

## 7. Project folders and the data directory

### 7.1 Data directory

| System | Default data directory for new installations |
| --- | --- |
| Windows | `%LOCALAPPDATA%\ASC` |
| macOS | `~/Library/Application Support/ASC` |

- If an older `AtomskStudioPreview` data directory exists and the `ASC` directory does not, the older directory continues to be used.
- The environment variable `ASC_DATA` moves the data directory to another writable folder. Changing it does not migrate old projects automatically.
- The data directory contains `projects`, the session file `ai-session.json`, `settings.json` (the saved Atomsk path), and other state.

### 7.2 Project folders

- Each time the desktop sends a request or creates a template project, it creates a new folder named with a timestamp under `projects`, for example `20261227_225928_289295`.
- If the command line is given `-o` / `--output-dir`, it creates a folder named `cli_` plus a timestamp inside that directory; otherwise it uses `projects` in the data directory, like the desktop.
- Every send creates a new project folder; older projects are not overwritten.

### 7.3 Common files in a project

| File | Meaning | Appears in |
| --- | --- | --- |
| `ai-task.json` | The request text and context | All AI / command-line requests |
| `ai-plan.json` | The planned route, steps, and assumptions | When planning succeeds |
| `example-framework-search.json` | Example-framework search record | When framework search runs |
| `model-project.json` | Step-by-step project with each step's status, parameters, and summary | Example routes (such as `wire`, `sphere`, `official_twin`) |
| `step_NN_<step>_<id>.cfg` | Intermediate structures | Example routes |
| `step_NN_export_<id>.lmp` | Final exported structure | Example routes |
| `step_NN_<step>.cfg`, `step_NN_export.lmp` | Intermediate and final structures (no id suffix) | `commands` route |
| `command-N-engine.log` | Log of each Atomsk command | `commands` route |
| `check-N.json` | Structure check for each step | `commands` and `tools` routes |
| `tool-job.json` | Execution plan of the tools route | `tools` route |
| `tool-result.json` | Execution result of the tools route | `tools` route |
| `model-result-audit.json` | Independent result audit (counts, distances, export readback) | `tools` route |
| `acceptance.json` | Requirement acceptance result | `tools` route |
| `task-state.json` | Task interpretation record | Grounded (literal) route |
| `cube-3nm-audit.json` | Audit of the from-scratch Cu–TiB₂ build | From-scratch Cu–TiB₂ route |
| `Cu_TiB2_<shape>_<size>nm.xyz` / `.lmp` | Cu–TiB₂ exports | From-scratch Cu–TiB₂ route |
| `structure-state.json` | Components and structure state, used for further edits | `tools` and `commands` routes |
| `ai-execution.json` | Desktop execution record | After desktop execution |
| `cli-result.json` | Command-line summary | Command line |
| `cli-execution.json` | Command-line execution record (status of each step) | After command-line execution |

These files are diagnostic records; their format is not guaranteed to stay identical across versions.

---

## 8. Getting to know the interface

### 8.1 Top buttons

| Button | What it does | Notes |
| --- | --- | --- |
| Open Structure (打开结构) | Opens an existing structure file (`cfg`, `cif`, `xsf`, `lmp`, `data`, `xyz`, `pos`, `pdb`) and enters five-step modeling with "import structure" | Not available while a task is running |
| Open Project (打开项目) | Opens a saved `model-project.json` or `ai-plan.json` | After opening an AI plan the status bar says **已恢复保存的方案，请检查参数后执行，或载入工作台手动调整。** (Saved plan restored; check the parameters and execute, or load it into the workbench to adjust it manually.) |
| Save Project (保存项目) | Saves the current workflow | In **AI-assisted Modeling** the status bar says **AI 需求与方案已随项目自动保存。** (AI requirements and plan are saved automatically with the project.) or **请先输入需求并生成方案。** (Enter a request and generate a plan first.) Saving a project is not the same as exporting an atomic structure |
| Export (导出) | Jumps to the export step or output area of the current route | Not a general "Save As". In the AI work area, before a plan has run, the status bar says **请先执行建模方案，再导出结构。** (Run the modeling plan before exporting a structure.) |
| End and Delete Project (结束本项目) | After confirmation, stops and **permanently deletes** the current project folder | Deletes generated models, AI plans, and logs. Copy out anything you need first |
| Stop Task (停止任务) | Stops the current operation | Does not delete the project |
| Expert Tools (专家工具) | Shows and switches to the **Expert Tools** work area | The Expert Tools tab is hidden by default |
| Help (使用说明) | Opens the local help file `README.txt` | |

The **End and Delete Project** confirmation reads roughly:

```text
停止此工程任务并永久删除目录内 N 个文件：
<project folder>
包括生成模型、AI 方案与日志。外部原件和其他工程保留。请先另存需要的结果。是否继续？
```

(Stop this project task and permanently delete the N files in the folder, including generated models, AI plans, and logs. External originals and other projects are kept. Save any results you need first. Continue?)

### 8.2 Work area tabs

- **Modeling Workbench** (建模工作台): step-by-step construction from templates.
- **AI-assisted Modeling** (AI协助生成模型): conversational modeling.
- **Expert Tools** (专家工具): the full Atomsk command and workflow interface, hidden by default; open it with the top **Expert Tools** button. Closing the tab hides it again.

### 8.3 3D view controls

| Control | What it does |
| --- | --- |
| 晶粒配色 / 元素配色 (color by grain / color by element) | Colors atoms by grain or by element; element coloring is the default |
| 浅色背景 / 深色背景 (light / dark background) | Switches the background |
| Reset (复位) | Restores the view |
| unit cell (晶胞) | Shows or hides the cell box |
| DXA | Opens the **DXA 位错提取** (DXA dislocation extraction) window (provided by the GPU view) |

Mouse: drag to rotate, scroll wheel to zoom, Shift + drag to pan.

The DXA window says: **分析完整结构；请选择基体晶格。DXA 不直接支持钙钛矿、石墨烯等结构。原文件的周期边界条件将保留，分析不会修改原子坐标。** (Analyzes the complete structure; choose the matrix lattice. DXA does not directly support structures such as perovskites or graphene. The periodic boundary conditions of the original file are kept, and the analysis does not change atomic coordinates.) The lattice choices are FCC, HCP, BCC, CubicDiamond, and HexagonalDiamond. Buttons: **开始分析** (Start analysis), **取消分析** (Cancel analysis), **导出 DXA 结果 JSON** (Export DXA result JSON). Options: **显示位错线（颜色区分线段）** (show dislocation lines, colored by segment), **仅显示位错线** (show only dislocation lines), **透视位错线（不被原子遮挡）** (x-ray dislocation lines). DXA output does not replace checking local structure and boundary conditions.

If the 3D view is blank, update the graphics driver, or set `ATOMSK_RENDERER=cpu` before launching.

---

## 9. Modeling Workbench: loading and running a built-in example

### 9.1 Layout

- Top: the **New project templates:** (新工程模板：) drop-down, whose first entry is **Custom · 5-step modeling** (自定义 · 五步建模), followed by all built-in examples in model-library order; and the **Load template / New project** (载入模板 / 新建工程) button.
- Middle: the step list. Each row looks like `01  建立基础晶胞   · 待执行`. Status texts: **待执行** (pending), **执行中** (running), **已完成** (done), **失败** (failed), **需重算** (needs recomputation), **已停止** (stopped).
- Below that: the current step title (**第 N 步 · step title**), the step description, and the parameter form. Invalid parameters produce a red error under the form.
- Buttons: **Apply parameters** (应用参数), **This step official instructions** (本步官方说明), **Execute next step** (执行下一步), **Continuously complete remaining steps** (连续完成剩余步骤), **Stop** (停止), **Open project directory** (打开工程目录).
- Right: the step summary, the 3D preview, the **本步日志** (step log) and **本步执行命令** (step command) tabs, and the example's caution.

Note: the **保存工程** (save project), **打开工程** (open project), and **交给完整功能工作区继续处理** (continue in the full workspace) buttons are hidden in the unified template interface. Save with the top **Save Project** button and open with the top **Open Project** button.

### 9.2 Two kinds of step interface

After a template is loaded, one of two interfaces opens:

- **Five-step interface**: used for **Custom · 5-step modeling** and for these examples: Primitive unit cell / compound, Oriented single crystal / supercell, 3D isotropic polycrystal, Columnar polycrystal, Twin grain / tilt boundary, Thin film / free surface, Spherical nanoparticle, Cylindrical nanowire, Bulk with spherical voids, Random substitutional solid solution, FCC stacking fault initial configuration, Tensile / compressive / shear crystal, Coherent bilayer heterostructure, Al (111) twin boundary, Au 基底圆柱 (Au substrate cylinder), and Au 基底圆柱阵列 (Au substrate cylinder array). The top of the interface reads **基础晶体 → 大晶胞 → 结构与界面 → 清理 → 导出** (base crystal → large cell → structure and interfaces → cleanup → export). This is an organizing scheme, not a claim that every model takes exactly five engine commands. See section 10.
- **Step-by-step example interface**: used for the remaining examples, such as graphene monolayer, single-walled nanotube, vacancies, interstitials, dislocations, cracks, Au 基底方柱 (Au substrate square pillar), the dual-sphere nanoparticle, and all CAVS examples. The steps match the structure steps listed in section 16.

Both interfaces have **Apply parameters**, **Execute next step**, and **Continuously complete remaining steps**.

### 9.3 Step by step (general procedure, illustrated with the "Cylindrical nanowire" example)

1. Open **Modeling Workbench**.
2. In **New project templates:** choose the example's title, for example **Cylindrical nanowire** (圆柱纳米线).
3. Click **Load template / New project**. The status bar reports how many steps were imported, and the summary on the right says **工程已建立；请确认第一步材料参数。** (Project created; confirm the material parameters of the first step.)
4. Click step 1 in the step list. The middle shows **第 1 步 · 建立基础晶胞** (Step 1 · Build primitive unit cell) and the parameter form.
5. Edit parameters, for example change the **element** or the **lattice constant a / Å**.
6. Click **Apply parameters**. If something changed, the status bar says **参数已更新；本步及后续结果需重新生成，原文件已保留。** (Parameters updated; this step and later results must be regenerated, and the old files are kept.) If a parameter is invalid, red text gives the reason and the parameter returns to its previous value.
7. Click **Execute next step** to run only the next step. The status bar shows **正在执行第 N 步：step title** (Running step N), then **第 N 步完成：X 个原子。** (Step N finished: X atoms.)
8. Read **本步日志** and **本步执行命令**, and look at the summary on the right:

```text
X 原子 · Cu: X
晶胞边长 / Å：...
检查：非空、有限坐标、有效晶胞。结构尚未进行能量弛豫验证。
```

   (X atoms · Cu: X; cell edge lengths / Å; checks: non-empty, finite coordinates, valid cell. The structure has not been verified by energy relaxation.)
9. After checking step by step, you can click **Continuously complete remaining steps**.
10. When everything is finished, the status bar shows **全部构建步骤已完成。最终文件：<path>** (All construction steps completed. Final file: ...).
11. Click **Open project directory** and check that the final export exists and is not empty.

### 9.4 Changing a step that has already run

1. Select the step to change in the step list.
2. Edit the parameters and click **Apply parameters**.
3. That step and all later steps are marked **需重算** (needs recomputation).
4. Click **Execute next step** or **Continuously complete remaining steps** to rerun the affected steps.
5. Do not treat the old preview as the result of the new parameters.

### 9.5 When editing parameters

- Use the unit in the label; lengths are mostly in Å. Do not type `3.615e-10` (meters) into a lattice constant field in Å.
- Out-of-range values produce an error like `expand.nx（X 方向复制数）超出范围：实际=...，允许=[1, 300]；...` (out of range; actual = ..., allowed = [1, 300]).
- Elements must be valid chemical symbols, otherwise: `元素必须是有效化学符号，如 Cu、Mg O。`
- Orientations need three directions, otherwise: `需要按 X Y Z 顺序填写三条晶向。`; if they are not orthogonal or not right-handed: `三条晶向必须正交且组成右手系。`
- Lattice type and orientation are physical inputs. Changing only the element name while keeping a mismatched lattice does not mean the target phase has been built.
- Lattice constants in the examples are demonstration values, not a materials database.

### 9.6 Common parameter validation messages

| Message | Meaning and action |
| --- | --- |
| `半径必须小于当前盒子容纳半径 X Å。` | Sphere or cylinder radius too large; increase the repeats or reduce the radius |
| `石墨烯单层的 Z 重复数必须为 1。` | nz of graphene must be 1 |
| `手性指数不能同时为零。` | At least one of nanotube m, n must be non-zero |
| `溶质元素必须与基体不同。` | The solute must differ from the host |
| `删除数量必须小于当前原子总数。` | Too many vacancies |
| `参考原子编号超出当前原子数。` | Interstitial reference index too large |
| `两条位错位置过近；请增加间距。` | The two dislocation X positions differ by less than 0.05 |
| `位错环半径太大；请先扩展 X、Z 尺寸。` | Increase repeats or reduce the loop radius |
| `重叠阈值不能达到 FCC 最近邻距离。` | Reduce the overlap threshold |
| `非立方晶格请在定向方式中选择“保持默认晶胞”。` | Non-cubic lattices cannot use cubic orientation |
| `基底厚度或柱半径超出当前晶胞。` | Au substrate pillar parameters exceed the box |
| `球半径应小于半个盒子边长。` | Dual-sphere radius too large |
| `圆柱半径必须小于当前盒子横向半宽。` | Mg nanowire radius too large |
| `第二相请填写单个元素符号。` | The second phase of the Ni/Al bilayer must be a single element |

---

## 10. The five-step interface and custom modeling

The five-step interface divides construction into five stages, each with editable parameters.

### 10.1 The five stages and their parameters

**Stage 1 · 基础晶体与元素 (base crystal and elements)**

| Parameter label | Default | Notes |
| --- | --- | --- |
| 晶胞来源 (cell source) | 内置晶格 (built-in lattice) | Options: 内置晶格, 导入结构 (import structure) |
| 导入文件路径 (import file path) | - | Only for imported structures |
| 材料构造 (material construction) | 单元素 / 有序占位 (single element / ordered sites) | Option: 随机多元素固溶体 (random multi-element solid solution) |
| 基础晶格 (base lattice) | fcc | sc, bcc, fcc, L12, fluorite, diamond, zincblende, rocksalt, perovskite, A15, C15, st, bct, fct, hcp, wurtzite, graphite, BN, C14, C36 |
| 元素顺序 / 晶格占位 (element order / lattice sites) | Cu | Separate several elements with spaces, e.g. `Mg O` |
| 原子百分比（与元素顺序一致） (atomic percentages, same order) | 100 | Only for random solid solutions |
| 晶格常数 a / Å（示例值，需核实） (lattice constant a, example value) | 3.615 | |
| 晶格常数 c / Å | 5.21 | Shown only for tetragonal and hexagonal lattices |
| 定向方式 (orientation mode) | 默认晶向 (default orientation) | Option: 指定立方晶向 (specify cubic orientation) |
| X / Y / Z 晶向 (orientations) | [100] [010] [001] | Only when specifying a cubic orientation |
| 周期等价正交化 (periodic orthogonalization) | 是 (yes) | Options: 是, 否 |

Helper buttons: **打开元素周期表 · 多选元素** (open periodic table, multi-select), **浏览已有晶胞 / CIF / 结构文件** (browse an existing cell / CIF / structure file), **查看所选元素的 NIST 入口** (open the NIST entry of the selected element).

**Stage 2 · 构建大晶胞 (build the large cell)**

| Parameter label | Default | Notes |
| --- | --- | --- |
| 扩胞方式 (replication mode) | 指定重复数 (specify repeats) | Options: 最小基矢长度 (minimum lattice vector length), 近似目标原子数 (approximate target atom count) |
| 第一基矢重复数（负数先镜像） / 第二基矢重复数 / 第三基矢重复数 (repeats along each vector; negative mirrors first) | 8 / 8 / 8 | -500 to 500 |
| 第一/二/三基矢目标长度 / Å (target lengths) | 60 | Only for "minimum lattice vector length" |
| 目标原子数（至少达到，等比例扩胞） (target atom count) | 100000 | Only for "approximate target atom count" |
| 计算线程数 (threads) | 4 | 1 to 64 |

**Stage 3 · 结构、界面与形貌 (structure, interfaces, and shape)**

| Parameter label | Default | Notes |
| --- | --- | --- |
| 模型类型 (model type) | 保持超胞 (keep supercell) | Options: 保持超胞, 三维多晶, 柱状多晶, 双晶粒界面, FCC (111) 孪晶界, 同晶格异质双层, 导入第二相拼接, 薄膜 / 自由表面, 球形颗粒, 圆柱纳米线, 球形孔洞, 空心圆柱, 基底纳米柱, 纳米柱阵列, FCC 层错, 均匀应变 |
| 晶粒组织后的追加形貌 (extra shape after grains) | 不追加 (none) | Options: 薄膜 / 自由表面, 球形颗粒, 圆柱纳米线, 球形孔洞 |
| 晶粒数 (number of grains) | 8 | 2 to 500 |
| 双晶粒总转角 / 度 (total bicrystal rotation) | 20 | 0.01 to 180 |
| 外半径 / Å (outer radius) | 10 | |
| 内半径 / Å (inner radius) | 5 | Hollow cylinder |
| 基底厚度 / Å (substrate thickness) | 5 | Substrate pillars and arrays |
| 新增真空总厚度 / Å (added vacuum) | 20 | |
| 第二层元素 (second-layer element) | Ni | Coherent bilayer |
| 第二相结构文件 (second-phase file) | - | Import and join a second phase |
| 拼接方向 (joining direction) | z | x, y, z |
| 应变分量 (strain component) | x | x, y, z, xy, xz, yz |
| 工程应变 (engineering strain) | 0.02 | -0.4 to 0.4 |

Helper buttons: **选择第二相文件** (choose second-phase file), **应用 FCC 孪晶 / 层错所需晶向** (apply the orientation needed for FCC twins / stacking faults).

**Stage 4 · 表面与界面几何清理 (surface and interface geometric cleanup)**

| Parameter label | Default | Notes |
| --- | --- | --- |
| 清理方式 (cleanup mode) | 仅检查，不删除 (check only, do not delete) | Options: 清除过近原子 (remove too-close atoms), 保留指定厚度区间 (keep a thickness interval), 删除盒外原子 (delete atoms outside the box) |
| 最小允许间距 / Å（需按材料确认） (minimum allowed distance) | 0.2 | 0 to 20 |
| 去重作用范围 (cleanup scope) | 整个模型 (whole model) | Options: 指定界面带 (interface band), 两端表面带 (surface bands at both ends) |
| 区域法向 (region normal) | z | x, y, z |
| 下边界 / 盒长, 上边界 / 盒长 (lower / upper bound as fraction of box) | 0.4, 0.6 | 0 to 1 |
| 清理前周期包裹 (wrap before cleanup) | 是 (yes) | Options: 是, 否 |

Geometric cleanup is not energy minimization.

**Stage 5 · 选择格式并导出 (choose formats and export)**

| Parameter label | Default | Notes |
| --- | --- | --- |
| 主要格式 (primary format) | lmp | cfg, lmp, xsf, xyz, cif, pos, pdb |
| 附加格式（空格分隔，或 none） (extra formats) | cfg xyz | For example `cfg xyz cif` |

The interface note reads: **格式：cfg 保留丰富属性；lmp 用于 LAMMPS；xsf 用于结构交换；xyz 为坐标；cif 为晶体；pos 为 VASP；pdb 为 PDB。附加格式可填写多个，如 cfg xyz cif。VASP 结果以独立 .pos 检查点保存，使用时复制为 POSCAR。** (cfg keeps rich properties; lmp is for LAMMPS; xsf for structure exchange; xyz is coordinates; cif is crystals; pos is VASP; pdb is PDB. Several extra formats can be listed. VASP results are saved as separate .pos checkpoints; copy them to POSCAR for use.)

### 10.2 Introductory example: an FCC copper block (4×4×4, should be 256 atoms)

1. Open **Modeling Workbench**.
2. Choose **Custom · 5-step modeling** in **New project templates:** and click **Load template / New project**.
3. Keep FCC, Cu, a = 3.615 Å in stage 1 and click **Apply parameters**.
4. Set the three repeats to 4, 4, 4 in stage 2 and click **Apply parameters**.
5. Keep **保持超胞** in stage 3 and **仅检查，不删除** in stage 4.
6. Click **Execute next step** to run step by step, or **Continuously complete remaining steps**.
7. Choose formats in stage 5 and run the export.
8. Success criterion: an uncut conventional FCC 4×4×4 supercell has **256** Cu atoms. Open the project folder and confirm the export exists and is not empty.

(These steps follow `OPERATION_MANUAL.md`; they were not re-tested by clicking in the desktop for this revision.)

### 10.3 Starting examples

The five-step interface originally has a **新工程起始示例：** (starting example) drop-down and a **按示例新建工程** (new project from example) button, with Cu FCC 单晶, Mg HCP 单晶, NaCl 岩盐结构, SrTiO3 钙钛矿, Fe-Cr-Ni 随机固溶体, Al (111) 孪晶, Cu 三维多晶, and Au 基底纳米柱阵列. In the unified template interface this row is hidden; use the **New project templates:** drop-down instead.

---

## 11. AI-assisted Modeling: typing, sending, and reading the reply

### 11.1 Layout

The heading reads **AI 协助生成模型  /  对话实验室** (AI-assisted model generation / Dialogue Lab).

- Top right: the model drop-down (placeholder `Ollama / LM Studio`), **Refresh models** (刷新模型), **New conversation** (新对话), and the local-service status text.
- The status line starts as **就绪 · 说出目标，自动匹配例子并构建第一版** (Ready · State your goal, auto-match examples and build the first version).
- Upper left: the conversation. When empty it shows "Start with an idea… Example: Build copper nanoparticles."
- Lower left: the input box, whose placeholder is **描述要构建的模型。AI 自动找例子、填参数并执行；未指定项采用例子默认值。** (Describe the model to build. AI automatically finds examples, fills parameters, and executes; unspecified items use example defaults.)
- Buttons under the input box: **Send** (发送), **Stop** (停止), **Multi-tool modeling examples** (多工具建模示例), **Plan and execution details** (方案与执行详情).
- Right: the preview label (initially **模型画布 · 等待第一次构建**, Model canvas · Waiting for first build), the **Result version · Switch to view only** (结果版本 · 切换仅查看) drop-down, the **Continue from this version** (从此版本继续) button, and the 3D view.
- Hint on the right: **旋转：拖动  ·  缩放：滚轮  ·  平移：Shift + 拖动 / 完整原子结构保存在项目中；画布可能采用抽样显示。** (Rotate: drag · Zoom: scroll · Pan: Shift + drag. The complete atomic structure is saved in the project; the canvas may use sampling.)

**Do not read the input-box hint as meaning that the software invents missing key sizes.** For deterministic searches such as nanowires, polycrystals, grain boundaries, twins, and dislocation supercells, missing key sizes lead to a question or an error. See sections 13 and 14.

### 11.2 The plan and execution details drawer

Click **Plan and execution details** to open the drawer, which contains:

- The **需求与界面讨论** (Requirements and interface discussion) tab: requirement analysis and interface-plan choices. The interface-plan drop-down starts at **请选择（不会默认采用）** (Please select (will not be adopted by default)), offers entries like `A · plan title`, and also **自定义 · 按我的方法处理** (Custom · Process according to my method). Then click **采用界面方案并继续规划** (Adopt the interface scheme and continue planning).
- The **命令方案** (Command plan) tab: a tree of **构建步骤 / 参数** (steps / parameters) and **方案值** (plan values) on the left, and plan details on the right.
- The **Execute current plan** (执行当前方案) button.
- The check box **自动查手册纠错（当前模型，最多4轮；旧流程最多3次）** (Auto-check manual for errors; current model, max 4 rounds; old process max 3 times), checked by default.
- The check box **自动构建时采用已列明的默认值 / 示例参数（待补充问题仍会暂停）** (Auto-build uses listed default/example parameters; it still pauses for unanswered questions), checked by default.
- The buttons **在建模工作台查看 / 调整** (View / adjust in modeling workspace) and **查看使用规则与来源** (View usage rules and sources).

The details text may contain:

- **实际执行步骤（按左侧命令顺序）：** (actual execution steps, in the order on the left)
- **AI 提出的待核实项（可能包含不适用参数，不代表软件保证）：** (items proposed by the AI to verify; may include inapplicable parameters)
- **本软件采用的明确默认项：** (explicit defaults adopted by the software)
- **需要补充：** (needs input)
- **需求验收清单：** (requirement acceptance list), with **自动验收：** (checked automatically) or **需核对：** (to be checked)
- **已通过字段和参数检查；这不代替物理正确性验证。** (Field and parameter checks passed; this does not replace physical validation.)

### 11.3 What happens after Send

**Send** plans first; if the plan has no open questions and assumptions are allowed, it continues to execute. It is not a "draft only" button.

1. Type the request (1–6000 characters). If it is empty or too long, the status bar says **请输入 1—6000 字符的建模需求。** (Enter a modeling request of 1–6000 characters.)
2. Click **Send**. The status bar shows **正在通过 <model> 规划…** (Planning with <model>…).
3. When planning finishes, the conversation shows **建模计划** (modeling plan) and the plan summary; if there are questions, **待补充：** (Pending:) and the list follow.
4. If there are no open questions, execution starts automatically, and the status bar shows **已完成 N/M 步 · …** (N/M steps done).
5. When execution ends:
   - Success: the status bar starts with **构建完成。** (Build completed.); the conversation shows **结构已生成。** (Structure created.). For the `tools` route it also lists the total atom count, per-element counts, the minimum straight-line distance, and the exported and read-back files, followed by **项目目录** (project folder).
   - Failure or stop: the status bar starts with **构建停止或失败。** (Build stopped or failed.)

### 11.4 When planning fails

If the planning process returns an error, the conversation shows:

```text
本次修订未通过校验，上一版工作已保留。<specific reason>
```

(This revision failed validation; the previous version was kept.)

The status bar says **本次修订未通过，之前的方案和模型保留；可以继续说明修改意见。** (This revision failed; previous plans and models are kept; you can continue to describe changes.)

Deterministic requests that lack key sizes end with exit code 2 on the command line. On the desktop they usually appear as this "revision failed" message followed by the specific reason (desktop display not tested; based on the source). In either form, **no** final structure was produced.

### 11.5 Multi-tool modeling examples

Click **Multi-tool modeling examples** to open the dialog **多工具建模示例与适用条件** (Multi-tool modeling examples and applicable conditions). Choose an example, read its steps, prerequisites, execution status, and sources, click **Place example requirements in input box** (将示例要求放入输入框), then click **Send**.

The dialog lists:

| Example title | Request placed in the input box |
| --- | --- |
| 用晶格和几何区域生成原子 (generate atoms from a lattice and geometric regions) | `用LAMMPS将铜单晶裁成半径10Å的球体` |
| 保留已有模型并追加第二组件 (keep the existing model and append a second component) | `在当前模型上方10Å添加一个半径5Å的铜球` |
| 对已有片层施加正弦位移 (apply a sinusoidal displacement to a sheet) | `构建正弦波状石墨烯，振幅2Å，波长20Å` |
| 几何建模后的能量最小化 (energy minimization after geometric modeling) | `创建铜纳米球并使用纯Cu示例EAM做能量最小化` |
| pymatgen + atomman + Atomsk + ASE + LAMMPS 混合构建 (mixed build) | Five-tool step-by-step request (full text at the end of this section) |
| atomman 铝刃型位错（NIST教学例） (atomman Al edge dislocation, NIST tutorial) | `用atomman构建铝刃型位错，采用NIST教学例的弹性常数，尺寸至少20x50x50Å，保留位错线方向周期，不弛豫。` |
| pymatgen SrTiO3 指定晶面表面 (pymatgen SrTiO3 surface) | `用pymatgen构建SrTiO3 (001)表面，薄板厚度10Å、真空12Å、面内重复2x2，采用默认终止面。` |
| Cu/TiB₂ 球形纳米颗粒与刃型位错 (spherical Cu/TiB₂ nanoparticle with an edge dislocation) | The full request in `app/cu_tib2_request.txt` (full text at the end of this section) |

**Observed problem (checked in the source):** in the current public source, `app/ai_model_workspace.py` runs `from ceramic_inclusion import example_request` when opening this dialog, but `app/ceramic_inclusion.py` does not define `example_request`. Clicking **Multi-tool modeling examples** in the current public source therefore raises `ImportError`, and the dialog may not open (desktop not tested). If this happens, paste the request text from the table directly into the input box.

**Command-line runs (no local AI):** the example requests above do not all execute as the examples describe:

| Request | Command-line result |
| --- | --- |
| `用LAMMPS将铜单晶裁成半径10Å的球体` | Exit code 2; says the `void` framework was found but `expand.nx、expand.ny、expand.nz` are missing |
| `在当前模型上方10Å添加一个半径5Å的铜球` | Exit code 2; says the `graphene` framework was found but repeats are missing |
| `构建正弦波状石墨烯，振幅2Å，波长20Å` | Exit code 2; asks for the material/element |
| `创建铜纳米球并使用纯Cu示例EAM做能量最小化` | **Exit code 0, but the route is `unitcell`: only a 4-atom Cu cell, no nanosphere and no relaxation** |
| Five-tool mixed build | Exit code 2, `本地服务未就绪，请启动 Ollama 或 LM Studio 本地服务后刷新模型。` (local service not ready) |
| `用atomman构建铝刃型位错……尺寸至少20x50x50Å……` | Exit code 0, route `cavs_al_edge`, but `20x50x50` was taken as repeat counts, producing **300,000** atoms |
| `用pymatgen构建SrTiO3 (001)表面……` | Exit code 2, local service not ready |

When using examples, always check the route, the steps, and the atom count, not just whether it says "completed".

Full text of the five-tool step-by-step request (from the source `app/ai_model_workspace.py`):

```text
用pymatgen构建非周期Cu(001)/Ni(001)共格界面，各厚8Å，间距2Å，应变不超过5%；用atomman在Ni组件中心附近生成单空位；用Atomsk在界面上方5Å添加2x2x2晶胞Al块，用ASE把Al沿X平移2Å，最后用LAMMPS对全部原子施加沿x变化的z向正弦位移，振幅0.2Å，波长20Å，不弛豫。
```

Full text of the spherical Cu/TiB₂ example (`app/cu_tib2_request.txt`):

```text
请实际构建“Cu 基体内嵌 TiB2 纳米颗粒，并包含一条刃型位错”的复合原子模型。

1. 创建名为 matrix 的 FCC Cu 基体，晶格常数 3.615 Å。
   晶体取向为：
   x ∥ [1 -1 0]
   y ∥ [1 1 1]
   z ∥ [-1 -1 2]
   扩胞至约 100×100×100 Å，采用实际完整晶胞取整，三个方向均非周期。

2. 使用 Atomsk 在 Cu 基体内植入一条刃型位错。
   位错线沿 z，滑移面法向沿 y，Burgers 矢量沿 x，
   b = a/√2，约 2.556 Å，泊松比采用 0.34。
   位错芯位于 Cu 基体横截面中心附近，并贯穿 z 方向。
   使用官方刃型位错示例对应的受支持方法，记录实际命令。
   保存此时的成功结构。

3. 独立创建名为 particle 的 TiB2 晶体。
   采用六方 AlB2 型结构，空间群 P6/mmm。
   晶格常数采用 a=3.03 Å、c=3.23 Å。
   分数坐标为：
   Ti：(0,0,0)
   B ：(1/3,2/3,1/2)、(2/3,1/3,1/2)
   TiB2 的 c 轴沿模型 z 轴。
   扩胞后，以固定中心裁剪成半径 12 Å 的球形纳米颗粒。
   保留该晶格的实际 Ti、B 原子，不用替换 Cu 元素的方法冒充 TiB2。

4. 将颗粒中心放在 Cu 基体几何中心沿 x 正方向偏移 22 Å 的位置，
   使颗粒与位错芯分开。
   在已有的含位错 Cu 基体中，围绕颗粒中心挖出半径 14 Å 的球形孔。
   仅删除孔内 Cu 原子，保留其余 Cu 的坐标及位错位移。
   将独立生成的 TiB2 颗粒加入同一个模拟盒，保留全部颗粒原子。
   本次采用有间隙的几何嵌入，不要求共格匹配。

5. 检查总原子数、Cu/Ti/B 各元素数量、实际盒尺寸，
   检查颗粒外形、孔内 Cu 残留及最小 Cu—颗粒原子距离。
   报告有限颗粒的实际 Ti:B 比例。
   如果 DXA 支持当前取向的 FCC Cu 分析，执行分析并报告结果；
   若不能确认位错识别结果，请如实标记。

6. 导出完整结构的扩展 XYZ 和 LAMMPS atomic data，
   保存构建参数与执行记录，在右侧按元素显示最终模型。
   不做能量弛豫。

每一步基于前一步成功结构继续。
未指定参数采用对应工具已验证示例的默认值，并记录。
执行错误时查阅官方手册，在有限重试后保留最近成功结果。
若适配器无法表达 TiB2 基元或位错操作，请明确报告具体缺失能力，
不得省略该步骤或用替代材料冒充完成。
```

---

## 12. How to write a natural-language modeling request

### 12.1 Make a request as complete as possible

1. **Material / element**: Cu, 铜, Al, 铝, Mg, Ni, and so on. If the element is missing, the software may ask `请写明材料/元素（例如 Cu、Al、Mg），不会擅自指定元素冒充完成。` (Please state the material/element; an element will not be chosen for you.)
2. **Structure type**: nanowire, spherical nanoparticle, polycrystal, grain boundary, twin, edge dislocation, vacancy, Cu–TiB₂ composite, and so on.
3. **Required sizes and units**: diameter or radius, axial length, repeat counts, number of grains, box edge lengths, particle edge length.
4. **Order**: use "先…再…" (first… then…). Order changes a combined workflow; see section 15.
5. State orientation, vacuum, or relaxation when relevant. Most geometry workflows do not relax by default.

### 12.2 Units

- Example-framework search recognizes `Å`, `埃`, `A`, and also `nm` and `纳米`. `nm` and `纳米` are multiplied by 10 to convert to Å.
- Tested: `铜纳米线 直径2nm 长度4nm` was converted to a diameter of 20 Å and a length of 40 Å. The plan used radius 10.0 Å and repeats nx = 6, ny = 6, nz = 11; the step atom counts were 4 → 1,584 → 1,067, and the final result was **1,067** atoms. For comparison, `铜纳米线 直径10Å 长度40Å` used radius 5 Å, repeats 3×3×11, and 231 atoms. The two requests have the same axial length but different diameters, so the atom counts differ.
- Do not write meters or scientific notation.
- Note that a form like `20x50x50Å` may be read as repeat counts rather than box lengths (see the atomman example in 11.5). When giving repeats, write them explicitly, for example "扩胞 6×6×6".

### 12.3 Size expressions the software recognizes

| Meaning | Recognized examples |
| --- | --- |
| Radius / diameter | `半径8Å`, `半径 8 Å`, `直径10Å`, `直径2nm` |
| Axial length | `长度40Å`, `长度 40 Å` |
| Repeat counts | `扩胞5×5×5`, `扩胞 6×6×6`, `超胞 4×4×4`, `3×8×3` |
| Simulation box | `模拟盒60×60×60Å` |
| Number of grains | `晶粒数6`, `晶粒数 6`, `6个晶粒` |
| Number of vacancies | `删除1个空位`, `1个空位`, `空位数 1` |
| Vacuum | `横向真空10Å`, `真空 15 Å` |
| Lattice constant | `晶格常数 3.615 Å`, `a=3.615` |
| Strain, concentration | `应变 0.02`, `浓度 10%` |

### 12.4 Requests you can use directly (command-line runs)

| Request | Route | Result |
| --- | --- | --- |
| `铜纳米线 直径10Å 长度40Å` | `wire` | 231 atoms |
| `Cu nanowire diameter 10A length 40A` | `wire` | 231 atoms |
| `铜球形纳米颗粒 半径12Å` | `sphere` | 610 atoms |
| `铜纳米颗粒 半径 15 Å` | `sphere` | 1,168 atoms |
| `铜三维多晶 模拟盒60×60×60Å 晶粒数6` | `poly` | 17,266 atoms |
| `按例子默认做一个铜的孪晶` | `official_twin` | 864 atoms |
| `做一个铝的孪晶 扩胞 3×8×3` | `official_twin` | 864 atoms |
| `按例子默认做一个铝的晶界` | `cavs_al_sigma5` | 320 atoms |
| `铝FCC刃型位错 扩胞 6×6×6` | `cavs_al_edge` | 1,296 atoms |
| `Cu 空位 超胞 4×4×4 删除1个空位` | `cavs_cu_vacancy` | 255 atoms |
| `先建铜刃型位错再裁成半径8Å长度30Å纳米线 扩胞5×5×5` | `commands` | 340 atoms |
| `先建铜纳米线再植入刃型位错，半径8Å，长度30Å，扩胞5×5×5` | `commands` | 340 atoms |
| `使用 ASE 创建 FCC Ni，重复 3×3×3。沿 z 轴平移 30 Å。导出 XYZ 和 LAMMPS atomic data。` | `tools` | 108 Ni atoms |

### 12.5 Order words and repeats

- "先 A 再 B" (first A, then B) sets the composition order.
- If a request gives both an axial length and explicit repeat counts, the current implementation uses the **explicit repeats**. Tested: `铜纳米线 直径10Å 长度40Å 扩胞 6×6×6` planned nx = ny = nz = 6 and produced 126 atoms, not the nz = 11 that the 40 Å length would give.
- With only an axial length and no repeats, the axial repeat count is computed from the length and the lattice constant. Tested: 40 Å with a = 3.615 Å gives nz = 11. The transverse repeats are derived from the radius so that the cylinder fits in the box.

---

## 13. Clarification questions: what to do when the software asks

### 13.1 Principle

ASC does not quietly write an undeclared diameter, length, grain count, or box length as "your size". When a key size is missing, it stops and says what is missing.

### 13.2 How to recognize it on the desktop

- **待补充：** (Pending:) appears after **建模计划** in the conversation;
- **需要补充：** (Needs input:) appears in the details drawer;
- or planning fails and the conversation shows **本次修订未通过校验，上一版工作已保留。** followed by the specific reason.

The command line prints `无法直接建模：<reason>` (cannot model directly) or `需要补充：` and ends with exit code **2** and status `needs_input`.

### 13.3 What to do

1. Read which items are missing.
2. Write the **complete request** again in the input box, adding the missing sizes. Do not type only the missing number unless you know the current conversation will treat it as a supplement (for continuing edits, see section 20).
3. Click **Send** again.
4. If you really want the example's default sizes, and the message says this is possible, include 「按例子默认」 in the request (section 14).

### 13.4 Questions and errors observed

| Request | Exit code | Reason given |
| --- | --- | --- |
| `铜纳米线` | 2 | `纳米线请求缺少关键尺寸：直径或半径（Å）、轴向长度（Å）或轴向晶胞重复数。请补充后再建模；不会擅自填默认直径/长度冒充完成。` |
| `铜纳米线 半径5Å` | 2 | `纳米线请求缺少关键尺寸：轴向长度（Å）或轴向晶胞重复数。`… |
| `铜纳米线 长度40Å` | 2 | `纳米线请求缺少关键尺寸：直径或半径（Å）。`… |
| `球形纳米颗粒` | 2 | `已在例子中检索到建模框架（sphere），但关键参数不足：请写明材料/元素（例如 Cu、Al、Mg），不会擅自指定元素冒充完成。；球形颗粒缺少半径（Å）；不会用例子默认半径冒充完成。` |
| `铜多晶体` | 2 | `单质纳米多晶请求缺少：模拟盒尺寸（Å）、晶粒数。请补充后再建模；不会用示例默认盒长/晶粒数冒充已按你的尺寸完成。`… |
| `铂多晶` | 2 | `已在例子中检索到建模框架（poly），但关键参数不足：多晶缺少晶粒数；不会用例子默认晶粒数冒充完成。；多晶缺少模拟盒尺寸（Å）；不会用例子默认盒长冒充完成。` |
| `Cu 空位 超胞 4×4×4` | 2 | `已在例子中检索到建模框架（cavs_cu_vacancy），但关键参数不足：空位请求未给出删除数量；请写明空位个数，不会擅自填数量。` |
| `做一个铜的孪晶` | 2 | `已在例子中检索到建模框架（official_twin），但关键参数不足：孪晶请求未给出扩胞重复数（如 3×8×3）；不会用教程默认扩胞冒充你的尺寸。若要沿用教程尺寸请写明「按例子默认」。` |
| `铝FCC刃型位错` | 2 | `已在例子中检索到建模框架（cavs_al_edge），但关键参数不足：位错超胞未给出扩胞重复数；不会用例子默认尺寸冒充完成。若要沿用例子默认请写明「按例子默认」。` |
| `做一个铝的晶界` | 2 | `已在例子中检索到建模框架（cavs_al_sigma5），但关键尺寸未给出：cavs_sigma5_a.nx、cavs_sigma5_a.ny、cavs_sigma5_a.nz、cavs_sigma5_b.nx、cavs_sigma5_b.ny、cavs_sigma5_b.nz。请补充这些尺寸，或写明「按例子默认」。不会用例子默认尺寸冒充完成。` |
| `铜薄膜` | 2 | `slab` framework found; `expand.nx、expand.ny、expand.nz` missing |
| `Mg HCP 圆柱纳米线 半径8Å 长度50Å` | 2 | `cavs_mg_nanowire` framework found; `expand.nx、expand.ny、expand.nz` missing. The Mg nanowire did not convert the length into repeats |
| `石墨烯单层`, `单壁纳米管` | 2 | Asks for the material/element |

In English: these messages say that key sizes are missing (diameter or radius, axial length, repeats, grain count, box size, vacancy count), that default sizes will not be filled in and presented as your result, and, where applicable, that you can write 「按例子默认」 to use the example sizes.

### 13.5 Example answers

After `做一个铜的孪晶` is questioned, rewrite it as:

```text
做一个铜的孪晶 扩胞 3×8×3
```

or:

```text
按例子默认做一个铜的孪晶
```

After `铜纳米线` is questioned, rewrite it as:

```text
铜纳米线 直径10Å 长度40Å
```

---

## 14. 「按例子默认」 (use the example defaults)

### 14.1 Meaning

「按例子默认」 means you **explicitly agree** that key sizes not given in the request may take the default values of the matched built-in example.

### 14.2 Recognized phrases

A request is treated as allowing example defaults if it contains any of: **按例子, 按示例, 按教程, 按官网, 按CAVS, 使用默认, 沿用默认, 教程尺寸, 例子默认**.

Recommended wording:

```text
按例子默认做一个铜的孪晶
```

### 14.3 Tested results

- `按例子默认做一个铜的孪晶`: exit code 0, route `official_twin`, 864 atoms. The assumptions state:
  - `expand.nx 按用户声明沿用例子默认值 3。`
  - `expand.ny 按用户声明沿用例子默认值 8。`
  - `expand.nz 按用户声明沿用例子默认值 3。`
  - The element is set to the Cu in the request, and the lattice constant is Cu's a = 3.615 Å.
- `按例子默认做一个铝的晶界`: exit code 0, route `cavs_al_sigma5`, 320 atoms; all six repeat counts are recorded as taken from the example defaults.

### 14.4 Notes

- If you neither write such a phrase nor give sizes, do not expect the software to choose default sizes for you.
- 「按例子默认」 cannot supply a missing material. If the material is missing, the element is still requested.
- A nanowire missing its diameter or length is stopped earlier by the nanowire check, which asks for the sizes; supply the sizes directly.
- Some defaults are used even without 「按例子默认」, but they are recorded as assumptions. For example, if the isolation vacuum is not given, the example's 20 Å is used and noted as `这不是用户指定的模型尺寸。` (this is not a model size specified by the user).
- `请创建铜纳米球，参数默认` takes the literal (grounded) route and produces a sphere of radius 10 Å with 336 Cu atoms (see section 21).
- The input-box hint "unspecified items use example defaults" does not fully match the questioning rules above. Rely on the actual questions and the assumption records.

---

## 15. Example-framework search and composition

### 15.1 When framework search runs

For a new modeling task (no previous structure), planning proceeds roughly as follows:

1. From-scratch Cu–TiB₂ commands (title plus JSON) and the detailed Cu–TiB₂ description;
2. Natural-language descriptions of Cu–TiB₂ cube, hexagonal prism, and disk composites;
3. Questions for nanowires and single-element nano-polycrystals that lack sizes;
4. If the literal (grounded) compiler can parse the request completely (for example a request that spells out ASE steps), framework search is skipped and the literal route is used;
5. Otherwise the built-in example frameworks are searched, adapted, or combined;
6. Other deterministic compilers (nanowire, step-by-step workflows that name tools, literal geometry steps);
7. Only if none of these applies does planning move on to interpretation by a local model.

### 15.2 Search, bind, compile, execute

1. **Search**: score the built-in examples and write the candidates and scores to `example-framework-search.json`.
2. **Bind**: fill example parameters from the element, lattice, lattice constant, radius/diameter, vacuum, grain count, vacancy count, repeats, box, strain, and concentration in the request.
3. **Compile**:
   - Single match: produce the corresponding example route, for example `wire` for a copper nanowire with sizes.
   - Several examples that can be chained in order: produce an Atomsk command workflow on the `commands` route.
   - If several frameworks cannot be chained onto one structure in order, the error is: `已在例子中检索并整合多个建模框架（…），但这些步骤不能按先后顺序接到同一结构上：…。没有生成合并结果，也不会把未完成的整合说成已经完成。` (Several frameworks were found and combined, but the steps cannot be chained in order; no merged result was produced.)
4. **Execute**: write intermediate structures and export files.

When planning succeeds, the command line first prints `已先在内置例子中检索建模框架并整合为可执行方案，无需绕开例子另起流程。` (Built-in example frameworks were searched and combined into an executable plan.)

### 15.3 Dislocation first, then cut a nanowire

Request:

```text
先建铜刃型位错再裁成半径8Å长度30Å纳米线 扩胞5×5×5
```

Command-line run for this manual:

- Exit code 0, route `commands`, **340** atoms.
- Summary: `先检索例子建模框架，再按顺序整合并生成可执行步骤：edge + wire。`
- Assumptions: `检索到多个互补例子，已按任务中的先后顺序整合为一条可执行命令流程：edge + wire。` and the transverse isolation vacuum taken as 20 Å.
- File order: `step_01_cell.cfg`, `step_02_orient.cfg`, `step_03_expand.cfg`, `step_04_dislocation.cfg`, `step_05_wrap.cfg`, `step_06_shape.cfg`, `step_07_vacuum_xy.cfg`, `step_08_export.lmp`.
- Final structure: `step_08_export.lmp`.

Checks:

1. Open `ai-plan.json` and confirm the dislocation step comes before the cropping step.
2. Confirm `step_04_dislocation.cfg` comes before `step_06_shape.cfg`.
3. With repeats 5×5×5, a radius of 8 Å may be cut by the box in the transverse directions. Check the atom count after cropping and the transverse size.

### 15.4 Nanowire first, then insert a dislocation

Request:

```text
先建铜纳米线再植入刃型位错，半径8Å，长度30Å，扩胞5×5×5
```

Command-line run: exit code 0, route `commands`, **340** atoms, summary `…：wire + edge。` The file order is `step_04_shape.cfg`, `step_05_vacuum_xy.cfg`, `step_06_dislocation.cfg`, `step_07_wrap.cfg`, `step_08_export.lmp`, so cropping happens before the dislocation is inserted. The two orders have the same atom count but different final coordinates and cannot replace each other.

### 15.5 A search record is not the final structure

`example-framework-search.json` only says which frameworks were found. Success also requires completed execution, an existing export file, and checked atom counts and geometry.

---

## 16. Catalog of built-in examples and all adjustable parameters

The parameters below come from the current `app/model_recipes.py`, `app/official_examples.py`, and `app/cavs_examples.py`. Every executable example ends with **Check model** (检查模型) and **Export final model** (导出最终模型):

- **Check model**: checks the atom count, element composition, cell, and finite coordinates, and keeps the report for this step. This check does not replace energy minimization, nearest-neighbor analysis, or DXA.
- **Export final model**: **Output format** (输出格式) defaults to `lmp`, with choices `lmp`, `cfg`, `xsf`, `xyz`, `pos`, `cif`, `pdb`; **Additional format (space-separated, or none)** (附加格式（空格分隔，或 none）) defaults to `none`. LAMMPS export first reduces the box tilt; XYZ does not keep the original cell information.

Common fields:

| Field | Label | Default | Range |
| --- | --- | --- | --- |
| `nx` / `ny` / `nz` | X / Y / Z-direction repetition count | see each example | integer from 1 to 300 |
| `a` | Lattice constant a / Å | see each example | 0.001 to 10000 |
| `c` | Lattice constant c / Å (for tetragonal and hexagonal only) | 5.21 | 0.001 to 10000 |
| `vacuum` | Total vacuum thickness / Å | 20 | positive number |

### 16.1 Basic crystals

**Primitive unit cell / compound** (基础晶胞 / 化合物, `unitcell`)
Description: cubic, tetragonal, and hexagonal lattices and ordered compounds; FCC, BCC, HCP, diamond, rocksalt, perovskite, and others are available. Note: only the crystal geometry is built; Atomsk does not provide a database of material lattice constants.

| Step | Parameter | Default | Choices / range |
| --- | --- | --- | --- |
| Build basic cell | Lattice type | fcc | sc, bcc, fcc, L12, fluorite, diamond, zincblende, rocksalt, perovskite, A15, C15, st, bct, fct, hcp, wurtzite, graphite, BN, C14, C36 |
| | Element (fill according to lattice requirements, e.g., Cu or MgO) | Cu | the number of elements must match the lattice |
| | Lattice constant a / Å | 3.615 | |
| | Lattice constant c / Å (for tetragonal and hexagonal only) | 5.21 | |

Elements required by each lattice: single-element lattices include sc, bcc, fcc, diamond, st, bct, fct, hcp, graphite; two-element lattices include L12, fluorite, zincblende, rocksalt, A15, C15, wurtzite, BN, C14, C36; perovskite needs three elements (for example `Sr Ti O`).

**Oriented single crystal / supercell** (定向单晶 / 超胞, `single`)
Description: expands any basic cell into a bulk crystal; for cubic lattices, three orthogonal orientations can be specified. Note: for non-cubic lattices, choose "keep the default cell" in the orientation step.

| Step | Parameter | Default |
| --- | --- | --- |
| Build basic cell | As above; all lattice types available | fcc, Cu, 3.615 |
| Build oriented cell | Orientation method (keep the default for non-cubic lattices) | Specify cubic crystallographic direction (alternative: Keep default supercell) |
| | X / Y / Z orientation | [100] [010] [001] |
| Expand to target size | X / Y / Z-direction repetition count | 8 / 8 / 8 |

### 16.2 Grain structures

These polycrystals are periodic Voronoi initial structures; they do not guarantee coherent or special Σ boundaries or equilibrated grain boundaries.

**3D isotropic polycrystal** (三维等轴多晶, `poly`): build basic cell → build grain structure → wrap periodic coordinates → clean grain-boundary overlaps

| Parameter | Default | Range |
| --- | --- | --- |
| Lattice type | fcc (fixed) | |
| Element / a | Cu / 3.615 | |
| Box X length / Å, Box Y length / Å, Box Z length / Å | 60, 60, 60 | |
| Number of grains | 8 | 2 to 500 |
| Overlap threshold / Å | 1.8 | must not reach the FCC nearest-neighbor distance |

**Columnar polycrystal** (柱状多晶, `columnar`): build basic cell → build grain structure → extend columnar grains → wrap periodic coordinates → clean grain-boundary overlaps

| Parameter | Default |
| --- | --- |
| Box X length / Å, Box Y length / Å | 60, 60 |
| Number of grains | 8 |
| Z-direction repetition count | 12 |
| Overlap threshold / Å | 1.8 |

**Twin grain / tilt boundary** (双晶粒 / 倾转晶界, `bicrystal`): two grains are rotated in opposite directions about the Z axis, forming a bicrystal interface with normal X.

| Parameter | Default |
| --- | --- |
| Box X / Y / Z length / Å | 60 / 60 / 60 |
| Total misorientation between grains / degrees | 20 (0.01 to 180) |
| Overlap threshold / Å | 1.8 |

### 16.3 Surfaces and nanostructures

Note: the size must accommodate the chosen geometry; surface atoms are not reconstructed and no energy relaxation is performed.

**Thin film / free surface** (薄膜 / 自由表面, `slab`): build basic cell → build oriented cell → expand to target size → add surface vacuum. The lattice is fixed to fcc, Cu, a = 3.615; default orientation [100] [010] [001]; default repeats 8×8×4; default total added vacuum thickness 20 Å. The vacuum width must exceed the effective range of the interaction used; the actual boundary conditions are set in the simulation software.

**Spherical nanoparticle** (球形纳米颗粒, `sphere`): build basic cell → expand to target size → geometric cut → add isolation vacuum. Default repeats 8×8×8; default radius / Å 10; default vacuum 20 Å.

**Cylindrical nanowire** (圆柱纳米线, `wire`): build basic cell → expand to target size → geometric cut → add isolation vacuum. Keeps a cylinder along Z and adds vacuum in the transverse directions. Default repeats 8×8×8; default radius / Å 10; default vacuum 20 Å.

**Bulk with spherical voids** (含球形孔洞的块体, `void`): build basic cell → expand to target size → geometric cut. Deletes an internal spherical region. Default repeats 8×8×8; default radius / Å 10.

**Graphene monolayer** (石墨烯单层, `graphene`): build basic cell → extract a single graphite layer → expand to target size → add interlayer vacuum. Lattice graphite, element C, default a 2.46 Å, default c 6.7 Å; default repeats 8×8×1, and nz must be 1; default vacuum 20 Å. Multilayer stacking sequences are not generated automatically.

**Single-walled nanotube** (单壁纳米管, `nanotube`): build nanotube periodic unit → extend nanotube → set transverse spacing.

| Parameter | Default | Range |
| --- | --- | --- |
| Nearest-neighbor bond length a0 / Å | 1.42 | |
| Chiral index m, chiral index n | 5, 5 | 0 to 100, not both 0 |
| Element | C | |
| Tube axis repeat number | 6 | 1 to 300 |
| Total vacuum thickness / Å | 20 | |

Open or closed ends and multi-wall tubes need additional construction.

### 16.4 Composition and point defects

**Random substitutional solid solution** (随机置换固溶体, `alloy`): build basic cell → expand to target size → random substitution. Default repeats 8×8×8; default solute element Ni; default Substitution ratio / % 10 (0.01 to 99.99). Random substitution does not represent thermodynamic equilibrium.

**Vacancy / random vacancy cluster** (空位 / 随机空位群, `vacancy`): build basic cell → expand to target size → introduce vacancies. Default repeats 8×8×8; default number of atoms deleted 1, which must be smaller than the current atom count.

**Interstitial atom** (间隙原子, `interstitial`): build basic cell → expand to target size → insert interstitial atom. Inserts one atom at a tetrahedral site near a specified atom. Default Insert element Cu; default reference atom ID 1.

### 16.5 Dislocations and planar defects

**FCC edge dislocation pair** (FCC 刃型位错对, `edge`): build basic cell → build oriented cell → expand to target size → insert opposite-sign dislocation pair → wrap periodic coordinates. The Burgers vector magnitude is taken automatically as a/√2.

| Parameter | Default | Range |
| --- | --- | --- |
| X / Y / Z orientation | [1-10] [111] [-1-12] (fixed) | |
| Repeats | 8×8×8 | |
| First dislocation X / Lx | 0.35 | 0.05 to 0.95 |
| Second dislocation X / Lx | 0.65 | 0.05 to 0.95 |
| Dislocation Y / Ly | 0.51 | 0.05 to 0.95 |
| Poisson's ratio | 0.34 | 0.01 to 0.49 |

Note: an initial model from an isotropic elastic displacement field; periodic stresses are not guaranteed to be fully compatible. Relax afterwards and use DXA to confirm the dislocations that remain.

**FCC screw dislocation pair** (FCC 螺型位错对, `screw`): same steps; orientation fixed to [1-12] [1-1-1] [110]; position and Poisson's ratio defaults as for the edge dipole.

**FCC slip dislocation loop** (FCC 滑移位错环, `loop`): inserts a glide loop in the Y-normal plane of an oriented FCC crystal. Orientation [1-10] [111] [-1-12]; repeats 8×8×8; default dislocation loop radius / Å 8; default Poisson's ratio 0.34. A glide loop usually contains both edge and screw components along its line.

**FCC stacking-fault initial configuration** (FCC 层错初始构型, `fault`): applies an a/6<112> relative displacement to the upper half of the crystal along a {111} plane. Orientation [11-2] [111] [1-10]; repeats 8×8×8; default cut Y / Ly 0.51 (0.05 to 0.95). Periodic boundaries may introduce a second mismatch plane.

**Mode I / II / III crack** (I / II / III 型裂纹, `crack`): build basic cell → expand to target size → construct crack displacement field.

| Parameter | Default | Choices / range |
| --- | --- | --- |
| Crack mode | I | I, II, III |
| 2D elasticity assumption | strain | strain, stress |
| Stress intensity factor / GPa·Å^½ | 10 | |
| Shear modulus / GPa | 48 | |
| Poisson's ratio | 0.34 | 0.01 to 0.49 |

Boundary loading, bond breaking, crack propagation, and energy relaxation are handled by the subsequent simulation.

### 16.6 Deformation and composite structures

**Tension / compression / shear of a crystal** (拉伸 / 压缩 / 剪切晶体, `strain`): build basic cell → expand to target size → apply strain. Default strain component x (choices x, y, z, xy, xz, yz); default engineering strain 0.02 (-0.5 to 0.5); default uniaxial Poisson's ratio 0 (0 to 0.49). Only the geometry changes; this cannot replace a loading simulation with a potential.

**Coherent bilayer heterostructure** (共格双层异质结构, `bilayer`): build basic cell → build second-phase cell → expand to target size → expand second phase → join bilayer along Z. Default first phase Cu, default a 3.615 Å; default second-phase element Ni; default repeats 8×8×4. Sharing one lattice constant imposes a misfit strain on at least one phase.

### 16.7 Official tutorial · step-by-step examples (6)

These are **reduced-size adaptations** of methods from the Atomsk website. The parameters are not a materials database, and the output needs further relaxation and structural analysis.

| Interface title | Steps | Adjustable parameters and defaults | Check after running |
| --- | --- | --- | --- |
| Al (111) twin boundary (Al (111) 孪晶界) | build basic cell → build oriented cell → expand to target size → mirror second crystal → join twin | Al, default a 4.02 Å; orientation [11-2] [111] [1-10]; default repeats 3×8×3 | After joining along Y you should see a twin boundary; there is another boundary at the periodic boundary |
| Au 基底方柱 (Au substrate square pillar) | build basic cell → expand to target size → carve nanopillar and keep substrate | Au, default a 4.08 Å; default repeats 8×8×8; cross-section box; default cylinder radius / Å 9; default substrate thickness / Å 6 | Atoms outside the pillar and above the substrate are removed; the pillar axis is Y |
| Au 基底方柱阵列 (Au substrate square pillar array) | the previous example, then duplicate nanopillar array | as above | Check that an array, not a single pillar, was produced |
| Au 基底圆柱 (Au substrate cylinder) | same as the square pillar, cross-section cylinder | default cylinder radius 9 Å; default substrate thickness 6 Å | Check the circular cross-section and the retained substrate |
| Au 基底圆柱阵列 (Au substrate cylinder array) | cylinder, then duplicate array | as above | Check the array |
| Dual-sphere combination nanoparticle (双球组合纳米颗粒) | build basic cell → expand to target size → combine two spherical regions | Al, default a 4.046 Å; default Region operations add, choices add, intersect, rm, xor; default Two sphere radii / Å 12 | The sphere centers are at X = 0.35L and 0.65L |

### 16.8 CAVS tutorial · step-by-step examples

Adapted from the CAVS/ICME LAMMPS tutorial index. ASC uses Atomsk to generate **reduced geometry** and does **not** run the MD, energy scans, or polymer simulations of the original tutorials.

| Interface title | Steps | Adjustable parameters and defaults | Not performed |
| --- | --- | --- | --- |
| Al FCC cell (cohesive-energy tutorial structure) (Al FCC 晶胞（内聚能教程结构）) | build basic cell → expand to target size | Al fcc, default a 4.05 Å; default repeats 2×2×2 | Cohesive-energy / lattice-constant energy scan |
| Al <100> single-crystal tensile geometry (Al <100> 单晶拉伸几何) | cell → orient [100] [010] [001] → expand → apply geometric tensile strain | default repeats 6×6×6; default strain component x (x, y, z); default engineering strain 0.02; default Poisson's ratio (uniaxial) 0.0 | MD tension and nucleation |
| Al <100> single-crystal compressive geometry (Al <100> 单晶压缩几何) | as above, compressive strain | default engineering strain -0.02 | MD compression |
| Al Σ5(310) symmetric tilt grain boundary (Al Σ5(310) 对称倾转晶界) | build upper grain (Σ5 orientation) → build lower grain (mirror tilt orientation) → join bicrystal along Y → clean boundary overlaps | default upper-grain a 4.05 Å; default X/Y/Z-direction repetition count of upper and lower grains 2×4×2 (1 to 40); default overlap threshold 0.5 Å | Grain-boundary energy minimization and translation scan |
| Fe symmetric tilt grain boundary (fracture tutorial structure) (Fe 对称倾转晶界（断裂教程结构）) | build Fe BCC upper grain → build Fe BCC lower grain → join bicrystal along Y → clean boundary overlaps | default a 2.86 Å; default repeats 4×6×4; default overlap threshold 0.5 Å | Fracture loading and stress output |
| Al FCC stacking-fault initial configuration (Al FCC 层错初始构型) | cell → orient [11-2] [111] [1-10] → expand → apply interlayer relative displacement | default repeats 4×6×3; default cut Y/Ly 0.51 | Stacking-fault energy curve |
| Mg HCP cylindrical nanowire (Mg HCP 圆柱纳米线) | build basic cell → expand to target size → cut cylindrical nanowire → add transverse vacuum | Mg hcp, default a 3.21 Å, default c 5.21 Å; default repeats 12×12×10; default radius / Å 8.0; default vacuum 20 Å | Nanowire MD deformation |
| Ni/Al FCC bilayer (Ni/Al FCC 双层结构) | build basic cell → expand to target size → build Al layer cell → expand second phase → join bilayer along Z | Ni, default a 3.52 Å; default repeats 5×5×3; default second-phase element Al; default shared lattice constant a / Å 3.52 | Automatic interface relaxation. This is a coherent approximation |
| Cu FCC vacancy structure (Cu FCC 空位结构) | build basic cell → expand to target size → introduce vacancies | Cu, default a 3.615 Å; default repeats 4×4×4; default number of atoms deleted 1 | Vacancy formation energy |
| Cu FCC interstitial structure (Cu FCC 间隙结构) | build basic cell → expand to target size → insert interstitial atom | default repeats 4×4×4; default insert element Cu; default reference atom ID 1 | Interstitial formation energy |
| Ni FCC intrinsic stacking-fault geometry (Ni FCC 本征层错几何) | cell → orient → expand → apply intrinsic stacking-fault displacement | Ni, default a 3.52 Å; default repeats 4×6×3; default cut Y/Ly 0.51 | Intrinsic stacking-fault energy |
| Al FCC edge dislocation pair (mobility tutorial structure) (Al FCC 刃型位错对（迁移率教程相关结构）) | cell → orient [1-10] [111] [-1-12] → expand → insert opposite-sign edge dislocation pair → wrap periodic coordinates | Al, default a 4.05 Å; default repeats 8×6×4; default dislocation X 0.35 and 0.65; default Y 0.51; default Poisson's ratio 0.34 | Dislocation-mobility MD. The external BCC Ta configuration of the original tutorial is not copied |
| Al grain-boundary generation (reduced research-page structure) (Al 晶界生成（研究页缩小结构）) | build upper grain → build lower grain → join along Y → clean overlaps | default a 4.05 Å; default repeats 2×4×2; default overlap threshold 0.5 Å | Full degree-of-freedom scan |
| Al single-crystal supercell for dislocation nucleation (Al 单晶位错成核用超胞) | cell → orient [100] [010] [001] → expand | default repeats 6×6×6 | Loading process |
| Mg HCP bicrystal interface (reduced) (Mg HCP 双晶粒界面（缩小）) | build basic cell → build bicrystal → wrap periodic coordinates → clean overlaps | Mg hcp; default box X / Y / Z 40×40×30 Å; default total rotation of the two grains 30 degrees; default overlap threshold 1.5 Å | Interface energy calculation |
| Mg HCP single-crystal tensile geometry (Mg HCP 单晶拉伸几何) | build basic cell → expand to target size → apply geometric tensile strain | default repeats 6×6×6; default strain component z; default engineering strain 0.02; default Poisson's ratio 0.0 | MD. This page in the index returned 404 when it was collected; the structure is provided as ordinary HCP Mg |

**Documentation-only entries, 4 in total.** They are registered in the CAVS catalog with status documented, are **not** in the executable model library, and do not appear as runnable build steps: The six-package official catalog in §16.10 is buildable or linked; do not treat those rows as documentation-only.

- Cu grain boundary (the index points to the Al grain-boundary page). Use the Al Σ5 / grain-boundary examples instead, or build a Cu bicrystal yourself.
- Polymer chain behavior (documentation)
- Amorphous polymer deformation (documentation)
- Polyethylene amorphous generator (documentation)

### 16.9 Checks after running an example

1. Are the final check and export steps in the step list **Completed** (已完成)?
2. Do the atom count and element composition in the summary on the right match expectations? For example, an uncut conventional FCC 4×4×4 supercell should have 256 atoms; an unexpanded FCC cell has 4 atoms.
3. Open the project folder and confirm that the final export file exists and is not empty.
4. Read the notes for the example. Geometric success does not mean the structure has been relaxed, and it does not mean the original tutorial simulation was performed.

---

### 16.10 Official examples from six packages (all buildable or linked)

ASC folds tutorials from Atomsk, ASE, OVITO, LAMMPS, pymatgen, and atomman into the built-in example list. They appear in the Modeling Workbench **New project template** drop-down (titles usually mention the package name). The catalog has **45** entries:

| Status | Count | Meaning |
| --- | --- | --- |
| structure (buildable) | 38 | Choosing the entry builds a structure; ASC prefers the matching software adapter or Atomsk steps |
| linked | 7 | An existing ASC model already covers the tutorial; choosing the entry loads that model instead of registering a duplicate recipe |

Earlier releases marked some entries as documentation-only. Those are now buildable; the drop-down **no longer shows a documentation-only tag** for this official catalog. The separate CAVS documentation-only polymer entries in §16.8 are unrelated.

#### How to choose one

1. Open **Modeling Workbench**.
2. Pick an official-example title in **New project template**.
3. Click **Load template / New project**, then follow §9, or click **Finish remaining steps**.
4. Or run by id on the command line (see §22.3):

```text
python -m app --example io_ase_molecule --json
python -m app --example io_atomsk_frank_loop -o projects --json
```

A successful run writes `official-example.json` (id, package, upstream URL, preferred_engine) plus `cli-execution.json` and structure exports.

#### Which software actually builds what

| Package | Role when you choose the example |
| --- | --- |
| Atomsk | Runs `atomsk` steps; Frank loop, anisotropic screw, inclusion, and multiphase polycrystal use dedicated Atomsk flows |
| ASE | Calls `ase.build` / `ase.cluster` / `ase.build.molecule` on the tools route |
| pymatgen | Calls `pmg_bulk` / `pmg_slab` / `pmg_interface` / `pmg_molecule` |
| atomman | Calls `am_dislocation` / `am_vacancy` / `am_free_surface` / `am_stacking_fault` / `am_point_defect`, etc. |
| OVITO | Programmatic particle creation; or ASE-built Cu followed by CNA / OVITO writers for LAMMPS data |
| LAMMPS | `io_lmp_minimize` really runs LAMMPS minimize; `io_lmp_fcc_box` and `io_lmp_sphere` are conceptual lattice/region examples built as equivalent Atomsk geometry and labeled as such |

Install optional engines as in §5 before expecting pymatgen, atomman, or LAMMPS examples to succeed. Missing engines fail with an explicit message; ASC does not silently substitute another package.

#### Reduced sizes and orientation notes (heavy Atomsk cases)

These follow the upstream tutorial steps but use **smaller** repeats or feature sizes for local checks. Outputs remain unrelaxed starting geometries.

| Example id | What changed versus the upstream page | Atoms in this verification run |
| --- | --- | --- |
| `io_atomsk_frank_loop` | Repeats about 8×6×10 and loop radius 6 Å (upstream about 20×14×30 and radius 14 Å); Z orientation changed from `[-110]` to `[1-10]` for a right-handed basis | 2861 Al |
| `io_atomsk_anisotropic` | Repeats about 8×10×1 (upstream about 20×30×1) | 480 |
| `io_atomsk_inclusion` | Smaller cell / sphere (about 10×6×6, sphere radius about 5 Å) | 2161 (Al 2132 + Si 29) |
| `io_atomsk_polyx_multi` | Box about 24³ Å with 4 grains | about 1084 this run (Voronoi seeds can change the count slightly) |

#### Point defects, OVITO export, and LAMMPS minimize

- **atomman point-defect example** (`io_am_point_defects`) currently builds a **dumbbell** (`ptd_type=db`). On a 3×3×3 Al cell the atom count goes from 108 to **109**. The same `am_point_defect` adapter can switch `ptd_type` for interstitial or substitutional defects; those are not separate catalog rows.
- **OVITO export example** (`io_ovito_export`): ASE first builds a small Cu cell (32 atoms in this run), then ASC exports several formats. File headers show the **XYZ (`export-1.xyz`) is ASE extended XYZ**, while the **LAMMPS data (`export-2.lmp`) is written by OVITO** (“written by OVITO Pro …”). Do not describe both files as coming from the same writer.
- **OVITO pipeline example** (`io_ovito_pipeline`): ASE builds Cu (108 atoms), then OVITO runs Common Neighbor Analysis without rewriting coordinates.
- **OVITO create-particles example** (`io_ovito_create_particles`): 108 Cu atoms in this run.
- **LAMMPS minimize** (`io_lmp_minimize`): ASE builds non-periodic Cu (108 atoms), then ASC’s verified `relax_interface` template with `Cu_u3.eam` runs `minimize 1.0e-8 1.0e-6 1000 10000`. This run lowered the energy from about **-323.69** to **-326.70**. **Stopping criterion = energy tolerance**; the recorded max force was about **0.000686**, so the **1e-6 force tolerance was not met** (`force_tolerance_met: false`). The input data file is written via OVITO; the result is read back and written again via OVITO.

#### Other command-line `--example` results from this verification

| Example id | Engine / operation | Atoms | Composition |
| --- | --- | --- | --- |
| `io_ase_molecule` | ASE `ase_molecule` | 3 | H2 O1 |
| `io_pmg_molecule` | pymatgen `pmg_molecule` | 3 | H2 O1 |
| `io_am_free_surface` | atomman `am_free_surface` | 96 | Al |
| `io_am_stacking_fault` | atomman `am_stacking_fault` | 96 | Al |
| `io_ase_bulk_cu` | ASE `ase_crystal` | 108 | Cu |
| `io_ase_mx2` | ASE `ase_mx2` | 48 | Mo16 S32 |
| `io_pmg_spacegroup_cu` | pymatgen `pmg_bulk` | 32 | Cu |
| `io_am_al_edge` | atomman `am_dislocation` | 2520 | Al |
| `io_atomsk_al_edge` | Atomsk | 1152 | — |
| `io_atomsk_si_sphere` | Atomsk | 99 | — |

Linked rows (`io_link_*`) open the existing models already documented in §§16.1–16.7 (twin, pillars, bicrystal, glide loop, graphene, nanotube).

#### Honest limits

- Upstream MD, energy scans, and interactive visualization scripts do not run just because you selected an example—only the wired build / analysis / minimize steps do.
- LAMMPS lattice/region **concept** examples do not pretend to have executed LAMMPS `create_atoms`; the entry text states the Atomsk equivalent geometry.
- Reduced-size examples do **not** reproduce upstream default atom counts, radii, or grain counts; read each entry’s caution / simulation notes before comparing to the official page.

<a id="builtin-lammps-examples"></a>
### 16.11 Built-in LAMMPS examples (210)

The current source includes **210 built-in LAMMPS examples**, in addition to the other modeling templates described above. In the Modeling Workbench, open the new-project templates (「新工程模板」), select an example from one of the categories below, and adjust its parameters.

| Collection | Count | IDs | Desktop category | Details |
| --- | ---: | --- | --- | --- |
| Classic and advanced examples | 117 | `lc_*` (39), `la_*` (78) | 【LAMMPS经典 …】 and 【LAMMPS进阶 …】 | [Classic and advanced catalog](LAMMPS-CLASSIC-EXAMPLES.md) |
| Original high-order examples | 39 | `ho_*` | 「高阶 LAMMPS 原创示例」 | List with `--list-high-order`; implementation in `app/lammps_high_order_examples.py` |
| Original molecular simulation examples | 54 | `ms_01_…`–`ms_54_…` | 「LAMMPS 分子模拟原创示例」 | [Molecular simulation catalog](LAMMPS-MOLSIM-EXAMPLES.md) |

- **Classic and advanced (117):** independent ASC teaching implementations of topics from the free sections of two public articles, covering modeling, melting, deformation, statistical analysis, and OVITO post-processing. No paid examples are included.
- **High-order (39):** forming, impact, and complex structures (10); cutting, grinding, indentation, and friction (9); composites, interfaces, and pull-out (6); droplet wetting, evaporation, and fluids (6); lasers, heat conduction, and phase transitions (5); high-entropy alloys and mechanical deformation (3).
- **Molecular simulation (54):** modeling and basic analysis (6); indentation, cutting, friction, and lubrication (12); tension, fracture, and dislocations (15); sintering, nanotubes, shock, lasers, deposition, thermal transport, interfaces, and welding (21).

## 17. Particle shapes and Cu–TiB₂ static composite models

### 17.1 Available particle shapes

| Shape | From-scratch title | `shape` value | Meaning of `edge` | Meaning of `height` | Export file-name prefix |
| --- | --- | --- | --- | --- | --- |
| Cube | 从零构建可调参数Cu–TiB₂立方静态模型 | `cube` | cube edge length | ignored | `Cu_TiB2_Cube_` |
| Hexagonal prism | 从零构建可调参数Cu–TiB₂六棱柱静态模型 | `hexagonal_prism` | corner-to-corner diameter | prism height | `Cu_TiB2_HexagonalPrism_` |
| Disk | 从零构建可调参数Cu–TiB₂盘状静态模型 | `disk` | disk diameter | disk thickness | `Cu_TiB2_Disk_` |
| Sphere (older workflow) | see 17.10 | — | — | — | — |

The dash in the titles is an en dash "–" (U+2013), not an ordinary "-". The safest approach is to copy the title from this manual or from `docs/CU-TIB2-STATIC.md`.

Use the **from-scratch** (从零构建) commands. The older workflow that replaces the particle in a spherical reference project needs an existing reference project and is not suitable for a clean installation.

### 17.2 Procedure (desktop)

1. Confirm that Atomsk is configured.
2. Open **AI-assisted Modeling** (AI协助生成模型).
3. To clear the current conversation, click **New conversation** (新对话).
4. Paste the whole title and JSON into the input box. The JSON must be valid: use straight double quotes, write numbers without units, and do not put a comma after the last item.
5. Click **Send** (发送).
6. Wait for execution to finish. The full-size models have about 1.7 million atoms and take a long time; use the small size for a first try.
7. Check the audit files as described in 17.8.

The deterministic path does not need Ollama.

### 17.3 Procedure (command line)

1. Save the title and JSON as a UTF-8 text file, for example `request.txt`.
2. Run from the source root:

```bat
.venv\Scripts\python.exe -m asc --file request.txt --output-dir asc-out --json
```

3. Check the exit code and `cli-result.json`.

### 17.4 Small-size examples (recommended for the first use)

Small cube; contents of `request.txt`:

```text
从零构建可调参数Cu–TiB₂立方静态模型
{
  "cu_a": 3.615,
  "repeat_x": 10,
  "repeat_y": 20,
  "repeat_z": 8,
  "core_y": 25.56,
  "core_z": 25.05,
  "poisson": 0.34,
  "tib2_a": 3.03,
  "tib2_c": 3.23,
  "edge": 8,
  "offset_y": 7.0,
  "clearance": 2,
  "height": 8
}
```

Command-line run for this manual: exit code 0, route `tools`, **9,501** atoms; `passed` is true in `acceptance.json`. The audit `cube-3nm-audit.json` records:

- Box lengths about 44.27 × 51.12 × 50.46 Å
- Element counts Cu 9448, Ti 21, B 32
- 152 Cu atoms removed
- Minimum Cu–TiB₂ distance about 2.819 Å
- Coordinates of the surviving Cu atoms preserved
- `relaxed` is false
- `readback_passed` is true
- Exported `Cu_TiB2_Cube_0.8nm.xyz` and `Cu_TiB2_Cube_0.8nm.lmp`

Small hexagonal prism: change the first line to `从零构建可调参数Cu–TiB₂六棱柱静态模型`, with the same JSON (`edge` is the corner-to-corner diameter 8, `height` is the height 8). Run for this manual: **9,530** atoms (Cu 9497, Ti 21, B 12), exported `Cu_TiB2_HexagonalPrism_0.8nm.xyz` and `.lmp`, minimum Cu–TiB₂ distance about 3.102 Å.

Small disk: change the first line to `从零构建可调参数Cu–TiB₂盘状静态模型` and change `"height"` to `6` (disk thickness). Run for this manual: **9,531** atoms (Cu 9500, Ti 7, B 24), exported `Cu_TiB2_Disk_0.8nm.xyz` and `.lmp`, minimum Cu–TiB₂ distance about 2.658 Å.

### 17.5 Full size (default parameters)

If only the title is given, without JSON, the default parameters of that shape are used. The default size is very large.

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

Command-line runs on Linux for this manual, with the title only (that is, default parameters):

| Shape | Atoms | Element counts | Export files | Read-back |
| --- | --- | --- | --- | --- |
| Cube | 1,713,578 | Cu 1710353, Ti 945, B 2280 | `Cu_TiB2_Cube_3nm.xyz` / `.lmp` | passed |
| Hexagonal prism | 1,713,760 | Cu 1711711, Ti 549, B 1500 | `Cu_TiB2_HexagonalPrism_3nm.xyz` / `.lmp` | passed |
| Disk | 1,713,780 | Cu 1711215, Ti 765, B 1800 | `Cu_TiB2_Disk_3nm.xyz` / `.lmp` | passed |

All three have box lengths of about 305.49 × 352.75 × 188.52 Å. These are Linux command-line results; full-size runs on the Windows desktop and on macOS were not tested for this revision. The `3nm` in the file names comes from converting `edge` 30 Å.

For the hexagonal prism and the disk, only the first line needs to change to the corresponding title. For a thin disk, set `height` to `6`. The axis of the prism and the disk is z.

### 17.6 Every field

Lengths are in Å. Fields that are not written use their defaults.

| Field | Default | Allowed range | Meaning |
| --- | --- | --- | --- |
| `cu_a` | 3.615 | 3.4 to 3.9 | Cu lattice constant |
| `repeat_x` | 69 | integer 1 to 150 | Cu repeats along x |
| `repeat_y` | 138 | integer 1 to 250 | Cu repeats along y |
| `repeat_z` | 30 | integer 1 to 100 | Cu repeats along z |
| `core_y` | 95 | 0 to 650 | y position of the edge dislocation core |
| `core_z` | 93 | 0 to 650 | z position of the edge dislocation core |
| `poisson` | 0.34 | 0.01 to 0.49 | Poisson's ratio used to build the dislocation |
| `tib2_a` | 3.03 | 2.8 to 3.3 | TiB₂ lattice constant a |
| `tib2_c` | 3.23 | 3.0 to 3.5 | TiB₂ lattice constant c |
| `edge` | 30 | 5 to 60 | Cube edge length; hexagonal-prism corner-to-corner diameter; disk diameter |
| `height` | 30 | 2 to 60 | Prism height or disk thickness. Ignored for the cube |
| `offset_y` | 160.5 | -300 to 300 | Offset of the particle center from the dislocation core along y |
| `clearance` | 2 | 0.1 to 5 | Extra gap when cutting the cavity in Cu |
| `shape` | cube | cube, hexagonal_prism, disk | Determined by the title; need not be written. If written, it must match the title |

The JSON may use only these fields.

### 17.7 Parameter errors and geometric constraints

| Error message | Cause | What to do |
| --- | --- | --- |
| `可调参数必须是JSON对象` (adjustable parameters must be a JSON object) | JSON syntax error | Check quotes, commas, and braces |
| `参数必须是JSON对象，且只能使用支持的字段` (parameters must be a JSON object and may use only supported fields) | Unknown field present | Remove the unknown field |
| `shape与任务标题不一致` (shape does not match the task title) | The shape in the JSON differs from the shape in the title | Remove shape or make it consistent |
| `如需修改参数，请使用可调参数命令` (to change parameters, use the adjustable-parameter command) | Parameters were appended to the older fixed 3 nm command | Use the adjustable-parameter title |
| `<字段> 必须是 <下限> 至 <上限> 的有限数字` (<field> must be a finite number from <lower> to <upper>) | Value out of range | Move it into the allowed range |
| `repeat_x 必须是整数` (repeat_x must be an integer), and similar | A repeat count was written as a decimal | Write an integer |
| `当前静态构建路径的Cu基体上限为200万原子，请减小重复次数` (the Cu matrix limit of this static path is 2 million atoms; reduce the repeats) | 6 × repeat_x × repeat_y × repeat_z exceeds 2 million | Reduce the repeats |
| `位错芯必须在模拟盒内部，请检查 core_y 和 core_z` (the dislocation core must be inside the simulation box; check core_y and core_z) | The dislocation core is outside the box | Adjust core_y and core_z, or enlarge the box |
| `立方颗粒及界面间隙必须完整位于模拟盒内` (the cubic particle and the interface gap must lie entirely inside the simulation box) | The particle or gap extends beyond the box | Increase the matrix repeats, or reduce edge, height, and clearance, and check core and offset_y |
| `offset_y 的绝对值必须大于立方孔半宽且小于盒长 Ly/2` (the absolute value of offset_y must be greater than half the width of the cubic cavity and less than Ly/2) | The particle is too close to or too far from the dislocation core | Adjust offset_y |
| `未找到ASC的Atomsk引擎：…` (ASC's Atomsk engine was not found) | Atomsk is not configured | See section 5 |

Failure example (exit code 2 in the run for this manual):

```text
从零构建可调参数Cu–TiB₂立方静态模型
{"shape": "cube", "edge": 8.0, "clearance": 1.0, "repeat_x": 4, "repeat_y": 8, "repeat_z": 4, "core_y": 4, "core_z": 2, "offset_y": 10.0}
```

Reason: `立方颗粒及界面间隙必须完整位于模拟盒内`. Parameters that can be read are not necessarily geometrically valid.

On the command line, such parameter errors are printed starting with `无法直接建模：` (cannot model directly), with exit code 2.

Geometric relations:

- Box lengths are approximately Lx = repeat_x × cu_a × √6 / 2, Ly = repeat_y × cu_a / √2, Lz = repeat_z × cu_a × √3.
- Cu x is along [-1 2 -1], y along [-1 0 1], z along [1 1 1]. The dislocation line is along x, and the Burgers vector is along y with magnitude `cu_a/sqrt(2)`.
- The particle center is at `(Lx/2, core_y + offset_y, core_z)`.

### 17.8 Workflow and checks after export

Workflow: oriented FCC Cu → edge dislocation → generate TiB₂ separately → cut to the shape → cut a cavity in Cu → embed and merge → export extended XYZ, LAMMPS atomic data, and an audit JSON. **No relaxation is performed.**

Checks after export:

1. In the command-line `cli-result.json`, `success` is true, `status` is `completed`, and `route` is `tools`.
2. In `acceptance.json`, `passed` is true.
3. Open `cube-3nm-audit.json` and check:
   - whether `parameters` are the parameters you submitted;
   - whether `particle_shape` is the intended shape;
   - whether `counts` contains Cu, Ti, and B;
   - whether `readback_passed` is true;
   - whether `relaxed` is false;
   - whether `minimum_Cu_TiB2_distance_A` is reasonable.
4. Confirm that both the `.xyz` and `.lmp` files exist and are not empty.
5. If you continue in LAMMPS, the recommended boundary for the open direction is `p p f`. This is a setting for the later simulation, not a relaxation that ASC has already performed.

### 17.9 Describing a Cu–TiB₂ composite in natural language

You do not have to write JSON; one sentence can describe the model. The request must mention Cu (or 铜), TiB2 (or 二硼化钛), a dislocation (位错), and a particle (颗粒), and must mention only one shape (cube 立方, hexagonal prism 六棱柱, or disk 盘状). Spheres and tetrahedra do not use this from-scratch route.

Small cube (9,505 atoms in the run for this manual):

```text
从零构建含刃型位错的铜基体，嵌入边长8Å的TiB2立方颗粒，界面间隙2Å。基体重复约10×20×8个常规晶胞。
```

Audit parameters: edge 8.0, clearance 2.0, repeats 10×20×8, offset_y 7.5 (chosen by the program within the allowed range because it was not given), core_y 25.5619, core_z 25.0455. Element counts Cu 9452, Ti 21, B 32.

Small hexagonal prism (9,540 atoms):

```text
从零构建含刃型位错的铜基体，嵌入直径8Å、高度8Å的TiB2六棱柱颗粒，界面间隙2Å。基体重复约10×20×8个常规晶胞。
```

Small disk (9,527 atoms):

```text
从零构建含刃型位错的铜基体，嵌入直径8Å、高度6Å的TiB2盘状颗粒，界面间隙2Å。基体重复约10×20×8个常规晶胞。
```

Writing rules:

- Write the edge length as `边长 8 Å` or `边长8Å` (or `edge length of 8 Å`); write the size of a hexagonal prism or disk as `直径 8 Å` (or `diameter of 8 Å`).
- Write the height or thickness as `高度 8 Å` or `厚度 6 Å` (or `height of 8 Å`).
- Write the matrix size as `基体重复 10×20×8`, or as simulation-cell dimensions `44.3 × 51.1 × 50.1 Å`.
- The distance of the particle from the dislocation can be written as `距位错 7 Å`.
- If the request mentions relaxation or energy minimization and does not say "no relaxation", this from-scratch route does not take it.

Messages when parsing fails:

- `说明中提到了边长，但未能解析数值。请写成「边长 60 Å」或「edge length of 60 Å」。` (an edge length was mentioned but its value could not be parsed)
- `说明中提到了直径，但未能解析数值。请写成「直径 60 Å」或「diameter of 60 Å」。` (a diameter was mentioned but its value could not be parsed)
- `说明中提到了高度/厚度，但未能解析数值。请写成「高度 30 Å」或「height of 30 Å」。` (a height/thickness was mentioned but its value could not be parsed)
- `说明中提到了基体尺寸或重复次数，但未能解析。请写成「基体重复 10×20×8」或「simulation cell dimensions of 44.3 × 51.1 × 50.1 Å」。` (a matrix size or repeat count was mentioned but could not be parsed)
- `说明中的模拟盒尺寸无法换算为整数晶胞重复且误差超过1.5 Å。请改用「基体重复 Nx×Ny×Nz」或给出与取向匹配的盒长。` (the simulation-box size cannot be converted to integer cell repeats within 1.5 Å)
- `当前基体尺寸无法容纳颗粒及界面间隙，请增大重复次数或减小颗粒边长/高度。` (the current matrix size cannot hold the particle and interface gap)

### 17.10 Spherical Cu/TiB₂ example

The **Cu/TiB₂ 球形纳米颗粒与刃型位错** (Cu/TiB₂ spherical nanoparticle with an edge dislocation) entry under **Multi-tool modeling examples** is a spherical-particle example; its full requirements are in `app/cu_tib2_request.txt`. It is not the same workflow as the cube, hexagonal-prism, and disk from-scratch commands above. The example notes record that the original example actually produced 88,189 atoms, that DXA identified 1 dislocation line, and that the structure was not relaxed. The older commands that replace the particle shape in a spherical reference project need an existing reference project.

---

## 18. Viewing results, checking atom counts, and audit files

### 18.1 Viewing on the desktop

1. The canvas on the right shows a preview. Large structures may be displayed by sampling, so **the number of points on screen is not the authoritative atom count**.
2. The preview label shows `版本 N · X 原子` (version N · X atoms) and the project folder. If the version being viewed is not the one being edited, it adds **仅预览。点击“从此版本继续”可切换修改对象。** (Preview only. Click “Continue from this version” to edit this result.)
3. Use the **Result version · Switch to view only** (结果版本 · 切换仅查看) drop-down to view completed versions; entries look like `已完成版本 N · <工程目录名>` (completed version N · <project folder name>). Switching only changes the display.
4. Click **Plan and execution details** (方案与执行详情) to see the plan summary, steps, assumptions, and acceptance list.
5. For the `tools` and `commands` routes, **View / adjust in modeling workspace** (在建模工作台查看 / 调整) in the details opens the **AI command modeling workstation** (AI 命令建模工作台), which has **Run next step** (运行下一步), **Run remaining steps** (运行剩余步骤), **Stop** (停止), **Return to AI discussion** (返回 AI 讨论), and **Open result directory** (打开结果目录).

Only successfully executed projects appear in the version list: the project must contain `ai-execution.json` with `success` true, and a preview file that can be displayed.

### 18.2 Checking in the project folder

1. Open the project folder (section 7).
2. Find the final structure file:
   - example routes: `step_NN_export_<id>.lmp`;
   - `commands` route: `step_NN_export.lmp`;
   - `tools` route: `tool-N.lmp`, `export-N.xyz`, `export-N.lmp`, and similar;
   - Cu–TiB₂: `Cu_TiB2_<shape>_<size>nm.xyz` and `.lmp`.
3. Open `cli-execution.json` (command line) or `model-project.json` (example routes) and look at the `status` and `summary.count` of each step.
4. You can also read the export file directly: a LAMMPS data file has an `N atoms` line near the top.

### 18.3 Checking atom counts

| Route | Where to see the atom count |
| --- | --- |
| Command line | The `原子数：` (atom count) line in the terminal, and `atom_count` in `cli-result.json` |
| Example routes | `summary.count` and `summary.composition` of the last step in `model-project.json` |
| `tools` route | `counts` (atoms per element) in `model-result-audit.json` |
| Cu–TiB₂ | `counts` in `cube-3nm-audit.json` |
| Desktop | The atom count after **结构已生成。** (Structure created.) in the conversation (`tools` route), or the summary on the right of the workspace |

Reference values:

- Conventional FCC cell: 4 atoms.
- Uncut FCC n×m×k supercell: 4 × n × m × k atoms.
- Vacancies: supercell atom count minus the number deleted. Tested: `Cu 空位 超胞 4×4×4 删除1个空位` gives 256 − 1 = 255.

### 18.4 Audit files

Main fields of **`model-result-audit.json`** (`tools` route):

- `passed`: whether the audit passed;
- `checks`: the operation of each step and the atom count after it; export steps also have `export.file` and the read-back check result;
- `counts`: atoms per element;
- `components`: atoms per component;
- `cell_A`, `pbc`: cell and periodic boundaries;
- `distances.min_cartesian_distance_A`: minimum straight-line distance (periodic images not counted);
- `failures`: failed items.

The audit note states that this is an independent check of supported geometric invariants, not proof that every written requirement is covered or that the structure is at equilibrium.

**`acceptance.json`**: `passed` says whether the requirement acceptance passed; `verified` lists the checked source-text fragments and the corresponding operations.

**`cube-3nm-audit.json`**: see 17.8.

### 18.5 Assumption records

`plan.assumptions` in `ai-plan.json` lists the defaults or conversions the software adopted. The command line prints them one by one under `默认/假设项：` (defaults/assumptions). Check whether any size there was not specified by you but affects the result.

---

## 19. Exporting

### 19.1 Desktop

1. Confirm that the build has finished, rather than stopped at a question or a failure.
2. In the **Modeling Workbench** (建模工作台), select the final export step, confirm the format, and run it.
3. The top **Export** (导出) button locates the export according to the route:
   - In the AI workspace when the plan has not been executed: it says **请先执行建模方案，再导出结构。** (Execute the modeling plan before exporting the structure.)
   - `commands` route: it switches to the corresponding build interface;
   - other step-by-step projects: it switches to that project and selects the last step.
4. Click **Open project directory** (打开工程目录) and confirm that the export file exists and is not empty.

### 19.2 Formats

| Format | Use | Notes |
| --- | --- | --- |
| lmp | LAMMPS data | Geometry and types, no potential; export first reduces the box tilt |
| cfg | Atomsk format | Keeps richer structural properties |
| xyz | Coordinates | Does not keep the original cell information |
| xsf | Structure exchange | |
| cif | Crystallography | |
| pos | VASP coordinates | Copy to POSCAR when using it |
| pdb | PDB | |

The export step of the example routes defaults to format `lmp` and additional formats `none`. The five-step interface defaults the additional formats to `cfg xyz`.

The from-scratch Cu–TiB₂ workflow writes both extended XYZ and LAMMPS atomic data.

### 19.3 Command line

The command line writes files according to the export steps in the plan; there is no separate export option. The final structure path is printed on the `最终结构：` (final structure) line and written to `final_structure` in `cli-result.json`.

### 19.4 Success and failure

- Success: the export file exists, is not empty, and has the same atom count as the summary when read back.
- Failure: the `commands` route reports `缺少/空输出 <文件名>` (missing/empty output) when an output is missing; a failed structure check reports `结构检查失败：…` (structure check failed) or `模型检查未通过` (model check did not pass).

---

## 20. Continuing, revising, and undoing a task

### 20.1 Continuing from a completed version

1. Choose a completed version in **Result version · Switch to view only** (结果版本 · 切换仅查看).
2. Click **Continue from this version** (从此版本继续).
3. On success the status bar shows `后续操作基于版本 N，保留其他版本。` (Further operations are based on version N; other versions are kept.)
4. On failure it shows `无法切换，保留当前版本。` (Cannot switch; the current version is kept.) plus the reason, for example `所选版本未成功完成` (the selected version did not complete successfully).
5. Write the revision request in the input box and click **Send** (发送).

Example (from `OPERATION_MANUAL.md`): first build a copper matrix, then add a gold sphere, then select the original copper matrix again and ask for a cylindrical hole. The two results are kept separately.

### 20.2 Writing a revision request

- Name the component to change.
- State what must be kept: atom count, orientation, coordinates.
- State whether a distance is a surface gap or a center-to-center distance, and which component moves or rotates.
- State whether to relax.

For example:

```text
Keep copper_block and all its atoms.
Translate only copper_block by +5 Angstrom along x.
Do not change its orientation, species, atom count, or internal geometry.
Export updated extended XYZ and LAMMPS atomic data.
```

(This is the example wording from the operation manual; it was not tested for this revision.)

### 20.3 When a revision fails

- `本次修订未通过校验，上一版工作已保留。` (This revision failed validation; the previous version was kept.) means the change did not take effect and the previous version is still kept.
- `上次结构未通过完整性检查，已停止本次增量修改。请切换到一个已完成版本。` (The previous structure failed the integrity check; this incremental edit was stopped. Switch to a completed version.) means the base structure cannot be used; choose another completed version first.
- `没有可编辑的已完成结构` (there is no editable completed structure) means there is currently no structure that can be edited.

### 20.4 Undo

You can ask to undo in the conversation. On a successful restore the reply is `已恢复上一个完成版本作为后续修改基线；已有文件保留。` (The previous completed version was restored as the base for further edits; existing files are kept.); if there is no earlier version, the reply is `没有更早的已完成版本可撤销；当前模型保留。` (There is no earlier completed version to undo; the current model is kept.) When `撤销` (undo) was entered on the command line for this manual, the exit code was 2 with the local-service-not-ready message, because no local AI was running.

### 20.5 New conversation and continuing the last task

- **New conversation** (新对话) clears the current conversation, task memory, and display; the status bar shows **新对话；此前工程文件保留。** (New conversation; previous project files retained.)
- **Continue Previous Task** (继续上一次任务) in the startup dialog restores the last conversation and project.
- Each command-line run is a new task and does not read the previous project as the object to edit.

### 20.6 Automatic error correction

If execution fails and **Auto-check manual for errors** (自动查手册纠错) is checked, the software may correct automatically; the status bar shows `<模型> 正在依据执行与需求验收证据修正，第 N/3 次；已完成模型保留。` (<model> is correcting based on execution and requirement-acceptance evidence, attempt N/3; completed models are kept.) After repeated failures it shows `已尝试 3 次自动修正仍未通过；模型和错误记录已保留，请补充意见后继续。` (3 automatic corrections were tried and still did not pass; the model and error records are kept; add comments and continue.) Automatic correction depends on the local model.

---

## 21. Local AI versus offline deterministic planning

### 21.1 Two kinds of planning

| Kind | Needs local AI | Examples |
| --- | --- | --- |
| Offline deterministic planning | No | Cu–TiB₂ from-scratch commands and natural-language descriptions; example-framework search (nanowires, spheres, polycrystals, twins, grain boundaries, dislocations, vacancies, and so on); ASE steps compiled literally |
| Local AI planning | Needs Ollama or LM Studio | Open-ended requests the program cannot parse deterministically, discussions, some continued revisions |

### 21.2 The literal (grounded) compilation route

A request that spells out the operations can be turned directly into a `tools` plan by the literal compiler. Tested:

```text
使用 ASE 创建 FCC Ni，重复 3×3×3。沿 z 轴平移 30 Å。导出 XYZ 和 LAMMPS atomic data。
```

(Use ASE to create FCC Ni, repeat 3×3×3. Translate 30 Å along z. Export XYZ and LAMMPS atomic data.)

- Exit code 0, route `tools`, 108 Ni atoms.
- Plan steps: `ase_crystal` (Ni, a = 3.52 Å, 3×3×3, non-periodic) → `translate` (30 Å along z) → export xyz → export lammps-data.
- `passed` is true in `model-result-audit.json`; `export-2.xyz` and `export-3.lmp` were exported and read back successfully.
- `planner` is `grounded_program` in `task-state.json`. Its `fallback` field records that the local service was not ready; this only means no local model was used and does not indicate failure.

`请创建铜纳米球，参数默认` (please create a copper nanosphere, default parameters) and `构建铜纳米颗粒` (build a copper nanoparticle) also take this route: the plan is a 7×7×7 Cu supercell plus a spherical cut of radius 10 Å, giving 336 Cu atoms. Note that `构建铜纳米颗粒` gives no radius but still uses 10 Å. So for requests without sizes, also check the actual radius in the plan.

### 21.3 Configuring local AI

1. Install [Ollama](https://ollama.com/) or [LM Studio](https://lmstudio.ai/) and download a chat model that supports structured JSON replies and fits your memory.
2. Start Ollama, or enable the local server in LM Studio.
3. Choose the model in ASC's model drop-down. ASC checks the service at startup and every 15 seconds while idle; after installing or removing a model, click **Refresh models** (刷新模型).
4. Ollama's default port is 11434; use `ollama list` to see models. LM Studio's default port is 1234 and can be changed with `ASC_LM_STUDIO_PORT`; entries in the list are prefixed `LM Studio ·`. Servers that require authentication are not supported.
5. ASC does not download model weights automatically.

### 21.4 When the local service is unavailable

Requests that need the local model fail with:

```text
本地服务未就绪，请启动 Ollama 或 LM Studio 本地服务后刷新模型。
```

(The local service is not ready; start the Ollama or LM Studio local service and refresh the models.)

The command-line exit code is 2. Use a deterministic request or a built-in example instead.

---

## 22. Python command line

The command line uses the same planning logic as the desktop but opens no window. The 3D preview and clicking examples remain desktop-only.

### 22.1 Running from the source root

The source root contains `asc/`, `app/`, and `ASC-CLI.cmd`. After installing dependencies, prefer the `.venv` in that folder.

Windows:

```bat
.venv\Scripts\python.exe -m asc "铜纳米线 直径10Å 长度40Å"
.venv\Scripts\python.exe -m asc --file request.txt
ASC-CLI.cmd "铜纳米线 直径10Å 长度40Å"
```

macOS:

```bash
.venv/bin/python -m asc "铜纳米线 直径10Å 长度40Å"
.venv/bin/python -m asc --file request.txt
```

If `ASC-CLI.cmd` finds `.venv\Scripts\python.exe` next to it, it uses that to run `python -m asc`; otherwise it uses `python` from `PATH`.

### 22.2 When only the app package is present

Some installed copies have no top-level `asc` package. Run from the folder that contains the `app` directory:

```bat
python -m app "铜纳米线 直径10Å 长度40Å"
python -m app --file request.txt --json
```

### 22.3 Options

```text
usage: asc [-h] [-f FILE] [-o OUTPUT_DIR] [--engine ENGINE] [--plan-only]
           [--json]
           [query]
```

| Option | Meaning |
| --- | --- |
| `query` | Modeling request text. Quote it if it contains spaces |
| `-f` / `--file` | Read the request from a UTF-8 text file. The file may contain several lines, for example a title plus JSON. In Windows Notepad, save with UTF-8 encoding |
| `-o` / `--output-dir` | Create a new timestamped project starting with `cli_` inside this folder |
| `--engine` | Path to the Atomsk executable |
| `--plan-only` | Plan only, do not execute |
| `--example ID` | Build an official example by id (see §16.10); writes `official-example.json` on success |
| `--json` | Print a JSON summary at the end |
| `-h` / `--help` | Show help |

### 22.4 Exit codes

| Exit code | Status | Meaning |
| --- | --- | --- |
| 0 | `planned` or `completed` | Planning only succeeded, or planning and execution succeeded |
| 2 | `needs_input` | More information is needed, the request text is missing, or a parameter or local-service problem prevents direct modeling. Not success |
| 1 | failure | Execution error, request file does not exist, unsupported route, and so on |

In Windows Command Prompt, use `echo %ERRORLEVEL%` to see the exit code of the previous command; in PowerShell use `$LASTEXITCODE`; in the macOS terminal use `echo $?`.

### 22.5 Terminal output

On success it prints, in order:

```text
工程目录：<路径>
开始规划…
方案路线：<路线>
方案摘要：<摘要>
默认/假设项：
 - <假设>
开始执行…
[1/6] 建立基础晶胞
  -> 4 atoms
...
构建完成。
工程目录：<路径>
最终结构：<路径>
原子数：231
```

(Project folder; planning started; plan route; plan summary; defaults/assumptions; execution started; steps with atom counts; build completed; final structure; atom count.)

Each run creates a project folder and writes `cli-result.json`. After successful execution there is also `cli-execution.json`.

### 22.6 Success example

```bat
.venv\Scripts\python.exe -m asc "铜纳米线 直径10Å 长度40Å" --json
```

Run for this manual: exit code 0, `success` true, `status` `completed`, `route` `wire`, 231 atoms. JSON summary:

```json
{
  "success": true,
  "status": "completed",
  "project": "<工程目录>",
  "route": "wire",
  "summary": "先检索例子建模框架并适配：圆柱纳米线。按框架步骤构建，不绕开已有例子另起流程。",
  "final_structure": "<工程目录>/step_06_export_<编号>.lmp",
  "atom_count": 231,
  "assumptions": [
    "检索到最接近的例子框架：圆柱纳米线（wire）。",
    "结构步骤框架来自例子 wire。",
    "Cu 晶格类型未在原文写出，采用软件已验证材料表：fcc。",
    "Cu 晶格常数未在原文写出，采用软件已验证材料表：a=3.615 Å。",
    "轴向长度 40 Å 按 a=3.615 Å 换算为 nz=11。",
    "vacuum_xy.vacuum 未在原文给出，沿用例子框架的隔离真空 20 Å；这不是用户指定的模型尺寸。"
  ]
}
```

Plan only:

```bat
.venv\Scripts\python.exe -m asc "铜纳米线 直径10Å 长度40Å" --plan-only --json
```

Expected: exit code 0, `status` `planned`, no final structure generated.

### 22.7 Missing-size example

```bat
.venv\Scripts\python.exe -m asc "铜纳米线" --json
```

Run for this manual: exit code 2, output:

```text
无法直接建模：纳米线请求缺少关键尺寸：直径或半径（Å）、轴向长度（Å）或轴向晶胞重复数。请补充后再建模；不会擅自填默认直径/长度冒充完成。
```

```json
{
  "success": false,
  "status": "needs_input",
  "project": "<工程目录>",
  "error": "纳米线请求缺少关键尺寸：直径或半径（Å）、轴向长度（Å）或轴向晶胞重复数。请补充后再建模；不会擅自填默认直径/长度冒充完成。"
}
```

```bat
.venv\Scripts\python.exe -m asc "做一个铝的晶界" --json
```

Expected: exit code 2, with a message that you can supply the sizes or write 「按例子默认」.

### 22.8 Other errors

| Situation | Output | Exit code |
| --- | --- | --- |
| No request text and no `--file` | `错误：provide a modeling request text, or use --file` | 2 |
| Request file does not exist | `执行失败：[Errno 2] No such file or directory: ...` | 1 |
| Atomsk not found | `未找到 Atomsk 可执行文件：…。请设置环境变量 ATOMSK_ENGINE，或运行 Configure-Atomsk.cmd。` | 1 |
| Unsupported route | `命令行暂不支持该建模路线：…` | 1 |
| Supercell too large | `扩胞估算超过自动运行的 500 万原子限制` | 1 |

### 22.9 Routes supported by the command line

- `tools`: for example Cu–TiB₂ from-scratch static composites and literally compiled ASE steps;
- `commands`: for example combinations of dislocations and nanowires;
- model recipe routes: for example `wire`, `sphere`, `poly`, `official_twin`, `cavs_al_edge`, `cavs_cu_vacancy`, `cavs_al_sigma5`.

<a id="builtin-lammps-cli"></a>
### 22.10 Finding, configuring, and building the 210 LAMMPS examples

Run these commands from the repository root. See [§16.11](#builtin-lammps-examples) for the overview.

**List and search**

```bash
python app/cli.py --list-classic
python app/cli.py --list-high-order
python app/cli.py --list-high-order bending --json
python app/cli.py --list-molsim
python app/cli.py --list-molsim welding --json
```

- `--list-classic` prints JSON for all 117 classic and advanced examples (`examples`), plus the 80-entry index of the second source article (`second_collection`, which includes reused entries). It does not take a search term; search the output or browse [LAMMPS-CLASSIC-EXAMPLES.md](LAMMPS-CLASSIC-EXAMPLES.md).
- `--list-high-order [QUERY]` and `--list-molsim [QUERY]` list or search their collections. Quote a query containing spaces. Add `--json` to include parameter names and default values. Use the full IDs printed by these commands for `ho_*` and `ms_*` examples.

**Set parameters**

| Collection | `--set KEY=VALUE` | `--example-params 'JSON'` |
| --- | --- | --- |
| Classic and advanced | Not supported | Supported |
| High-order | Supported | Not supported |
| Molecular simulation | Supported | Supported |

```bash
# Classic and advanced: generate input only
python app/cli.py --example lc_01 --example-params '{"run_steps": 100, "execution": "仅生成输入"}' -o projects

# High-order: preview parameters, then build
python app/cli.py --example ho_three_point_bending --set temperature=500 --set steps=100 --plan-only
python app/cli.py --example ho_three_point_bending --set temperature=500 --set steps=100 -o projects

# Molecular simulation: either parameter syntax
python app/cli.py --example ms_08_wbg_multi_indenter --set material=SiC --set steps=100 --plan-only
python app/cli.py --example ms_01_hex_twin_polycrystal --example-params '{"temperature": 500, "steps": 100}' -o projects
```

- Repeat `--set` for multiple parameters. `--example-params` takes a JSON object. If both are given for a molecular simulation example, `--set` overrides the same keys in the JSON object.
- The commands above use single quotes, as supported by bash and PowerShell 7. On Windows PowerShell 5.1, native argument quoting can strip embedded double quotes; PowerShell 7 or the desktop parameter panel avoids this issue.
- Classic and advanced examples use `size_scale`, `random_seed`, `run_steps`, `execution`, and `potential`. `execution` accepts `自动` (run when LAMMPS is available, otherwise generate input), `仅生成输入` (generate input only), or `必须运行` (require execution). High-order and molecular simulation examples use `steps` for the number of steps per stage, along with example-specific parameters.
- For high-order and molecular simulation examples, `--plan-only` prints the resolved parameters without creating files. Without it, the CLI creates a timestamped project under `-o`/`--output-dir` containing the LAMMPS data file, an XYZ file, `in.<id>.lammps`, and JSON metadata. It does **not** run LAMMPS automatically: open the project directory printed by the CLI and run `lmp -in in.<id>.lammps`, using the `lammps_input` filename reported in the output.
- LAMMPS must include the packages required by the selected example, such as `fix ttm`, `compute xrd`, or `fix atom/swap`. OVITO post-processing requires OVITO; `ms_52_dual_cylinder_hot_press_weld` generates `analyze_bonds_ovito.py`.

These are reduced-size teaching examples. Pure-copper systems can use LAMMPS's `Cu_u3.eam` when available; many other systems use generic teaching potentials (Morse, Lennard-Jones, or harmonic). Check the generated input and metadata for the actual potential. Short default runs verify the workflow and do not establish converged results; use validated force fields and longer runs for quantitative research.

---

## 23. Worked examples (complete request text and JSON)

Unless stated otherwise, the examples below were run for this manual on the Linux command line with Atomsk b0.13.1 and no local AI. The desktop steps are based on the source and were not tested by clicking.

### 23.1 Copper nanowire

Desktop:

1. Open **AI-assisted Modeling** (AI协助生成模型).
2. Paste the request and click **Send** (发送).
3. Wait for execution to finish.

Command line:

```bat
.venv\Scripts\python.exe -m asc "铜纳米线 直径10Å 长度40Å" --json
```

Request:

```text
铜纳米线 直径10Å 长度40Å
```

On success you should see:

- route `wire`, 231 atoms;
- steps: build basic cell (4 atoms) → expand to target size (396) → geometric cut (231) → add isolation vacuum (231) → check model (231) → export final model (231);
- plan parameters: radius 5.0 Å, repeats nx = 3, ny = 3, nz = 11, vacuum 20 Å;
- cell after adding vacuum about 30.845 × 30.845 × 39.765 Å.

Signs of failure: exit code 2; or an atom count or radius that does not match the request.

### 23.2 Nanowire with a specified transverse vacuum

```text
铜纳米线 直径10Å 长度40Å 横向真空10Å
```

Tested: 231 atoms; the vacuum in the plan is 10 Å, and the assumptions no longer say that the example framework's isolation vacuum was used.

### 23.3 Spherical nanoparticle

```text
铜球形纳米颗粒 半径12Å
```

Tested: route `sphere`, 610 atoms. The repeats are taken as 7×7×7 from the 12 Å radius and a = 3.615 Å, and the assumptions state that this is not the example's default expansion. The isolation vacuum uses 20 Å.

### 23.4 3D polycrystal

```text
铜三维多晶 模拟盒60×60×60Å 晶粒数6
```

Tested: route `poly`, 17,266 atoms; the plan has 6 grains, a 60×60×60 Å box, and overlap threshold 1.8 Å.

### 23.5 Twin

```text
按例子默认做一个铜的孪晶
```

Tested: route `official_twin`, 864 atoms, repeats 3×8×3, element Cu, a = 3.615 Å.

```text
做一个铝的孪晶 扩胞 3×8×3
```

Tested: route `official_twin`, 864 atoms, Al, a = 4.05 Å (from the software's material table, not the 4.02 Å in the example).

### 23.6 Aluminum grain boundary

```text
按例子默认做一个铝的晶界
```

Tested: route `cavs_al_sigma5`, 320 atoms.

### 23.7 Aluminum edge dislocation

```text
铝FCC刃型位错 扩胞 6×6×6
```

Tested: route `cavs_al_edge`, 1,296 atoms.

### 23.8 Copper vacancy

```text
Cu 空位 超胞 4×4×4 删除1个空位
```

Tested: route `cavs_cu_vacancy`, 255 atoms.

### 23.9 Dislocation and nanowire combinations

See 15.3 and 15.4; both orders give 340 atoms.

### 23.10 ASE step-by-step request

```text
使用 ASE 创建 FCC Ni，重复 3×3×3。沿 z 轴平移 30 Å。导出 XYZ 和 LAMMPS atomic data。
```

Tested: route `tools`, 108 Ni atoms, audit passed.

### 23.11 Cu–TiB₂ small cube (from a file)

Save the following as the UTF-8 file `request.txt`:

```text
从零构建可调参数Cu–TiB₂立方静态模型
{
  "cu_a": 3.615,
  "repeat_x": 10,
  "repeat_y": 20,
  "repeat_z": 8,
  "core_y": 25.56,
  "core_z": 25.05,
  "poisson": 0.34,
  "tib2_a": 3.03,
  "tib2_c": 3.23,
  "edge": 8,
  "offset_y": 7.0,
  "clearance": 2,
  "height": 8
}
```

Run:

```bat
.venv\Scripts\python.exe -m asc --file request.txt --json
```

Tested: 9,501 atoms; see 17.4 for details.

### 23.12 Cu–TiB₂ small disk (from a file)

```text
从零构建可调参数Cu–TiB₂盘状静态模型
{
  "cu_a": 3.615,
  "repeat_x": 10,
  "repeat_y": 20,
  "repeat_z": 8,
  "core_y": 25.56,
  "core_z": 25.05,
  "poisson": 0.34,
  "tib2_a": 3.03,
  "tib2_c": 3.23,
  "edge": 8,
  "offset_y": 7.0,
  "clearance": 2,
  "height": 6
}
```

Tested: 9,531 atoms.

---

## 24. Telling success, needs-input, and failure apart

| Category | How to recognize it | What to do |
| --- | --- | --- |
| Success | Command-line exit code 0 and `status` `completed`; the project has a final structure; atom count greater than 0. On the desktop the status bar starts with **构建完成。** (Build completed.) and the project folder contains export files | Then check the route, steps, atom count, elements, sizes, and audit files |
| Needs input | Pending questions appear, or the command line exits with 2 and `needs_input` | Supply the sizes, or write 「按例子默认」 where applicable, and submit again |
| Failure | Exit code 1, or the desktop shows a failed revision, a failed step, or failed parameter validation | Read the specific error. Keep the previous successful result; do not treat a failure message as a new model |

**Exit code 0 does not necessarily mean you got the structure you asked for.** In the runs for this manual, some requests exited with 0 but produced a different structure (see section 25). Check at least:

1. Whether `route` and the plan summary correspond to the structure type you want.
2. Whether the step list contains the operations you asked for. For example, if you asked for relaxation, is there really a relaxation step?
3. The total atom count and the atoms per element.
4. Cell edge lengths and units.
5. Whether the radius, length, or edge length in the request really appears in the plan parameters and the result.
6. Which sizes in the assumptions are example defaults or conversions.
7. Whether the export files can be read back.
8. Whether the audit files state that the structure is not relaxed.

---

## 25. Known limitations and observed anomalies

- Desktop button clicks were not accepted for this revision. Conclusions from the command line and the source do not automatically mean the interface clicks were re-tested.
- Open-ended local-model tasks depend on a working Ollama or LM Studio.
- If one request gives both an axial length and repeats, the explicitly written repeats are used.
- Repeats that are too small may cut off the requested nanowire radius.
- An unspecified isolation vacuum may use the example default and should be recorded as an assumption.
- The output of Cu–TiB₂ and many examples is a static, unrelaxed structure.
- CAVS documentation-only entries are not built into structures automatically.
- The public source preview requires you to install Python 3.11 and dependencies yourself; it is not a single-file installer.
- The input-box hint says unspecified items use example defaults, but deterministic requests missing key sizes are questioned.
- Do not overwrite the public `paths.py` with an installed local `paths.py`.

Behavior observed in the command-line runs for this manual that users should watch for:

| Request | Actual result | Advice |
| --- | --- | --- |
| `创建铜纳米球并使用纯Cu示例EAM做能量最小化` | Exit code 0, route `unitcell`, only a 4-atom Cu cell, no sphere and no minimization | Check steps and atom count; do relaxation in the later simulation software |
| `Create a new component named copper_block using ASE. Use conventional FCC Cu cells with a = 3.615 Angstrom, repeat 4 x 4 x 4, and use nonperiodic boundaries in all directions. Keep all atoms. Do not crop, delete atoms, or relax the structure. Export extended XYZ and LAMMPS atomic data. Check that the structure contains 256 Cu atoms and read back both exports.` | Exit code 0, route `unitcell`, only 4 atoms instead of 256 | Check the atom count; or build the 4×4×4 supercell manually in the Modeling Workbench |
| `构建 Cu FCC 单晶，a=3.615 Å，重复 8×8×8，保留完整块体，不删除原子，输出 LAMMPS 和 CFG。` | Exit code 2, treated as a vacancy request, missing `vacancy.number` | Use **Oriented single crystal / supercell** (定向单晶 / 超胞) in the Modeling Workbench |
| `用atomman构建铝刃型位错……尺寸至少20x50x50Å……` | Exit code 0, `20x50x50` taken as repeat counts, 300,000 atoms | Check the repeats and atom count |
| `构建铜纳米颗粒` | Exit code 0, no radius given, radius 10 Å used, 336 atoms | Write the radius explicitly |
| `Mg HCP 圆柱纳米线 半径8Å 长度50Å` | Exit code 2, asks for repeats | Write the repeats, or use this example in the Modeling Workbench |
| **Multi-tool modeling examples** button | The source imports a nonexistent `example_request`, so the dialog may not open (not tested) | Paste the example request text directly |

Do not describe the following as already completed by ASC:

- The MD, energy scans, fracture loading, and polymer generation of the original CAVS tutorials;
- The 4 documentation-only CAVS entries;
- A model "guessed" by the software when the chemical formula, grain count, or particle size was not specified;
- An equilibrated configuration after geometric construction.

If a request names a combination that has no general adapter, the software should fail clearly rather than present a substitute material as completed. For example, the source has explicit failure messages for "graphene inserted into a copper single crystal" and "perovskite nano-polycrystal + copper nanoparticles". In the runs for this manual, `在铜多晶中加入石墨烯` and `钙钛矿纳米多晶体加入铜纳米颗粒` both exited with code 2 during example-framework search because sizes were missing.

---

## 26. Troubleshooting

| Symptom | What to check |
| --- | --- |
| `Run Install-Dependencies.cmd first.` | `.venv` has not been created; install the core dependencies first |
| `py` not found | Install Python 3.11 x64 and the launcher, and reopen Command Prompt |
| Dependency download fails | Check the network, proxy, and certificates. Do not disable TLS or hash checking |
| Hash mismatch | Stop and check the package source and lock file; do not remove `--require-hashes` |
| `conda` not found | Run the materials-tool installation script in the Miniforge Prompt |
| Atomsk not found | Run `Configure-Atomsk.cmd`, or set `--engine`, `ATOMSK_ENGINE`, or `PATH` |
| Command-line exit code 2 | Read the question and complete the sizes. In most cases this is expected behavior |
| Source works with `python -m asc`, installed copy says asc not found | Use `python -m app` instead |
| Request file cannot be read | Confirm the path is correct and the file is UTF-8 |
| JSON error | Use straight double quotes, check commas, and make sure the title and JSON are on separate lines |
| Parameters changed but the result did not | Did you click **Apply parameters** (应用参数) after editing, and are later steps still **Needs recalculation** (需重算)? |
| Cu–TiB₂ says the particle must be inside the simulation box | Increase the matrix repeats, or reduce edge, height, and clearance, and check core and offset_y |
| Supercell rejected as too large | Reduce the repeats. The Cu–TiB₂ path has a limit of about 2 million Cu atoms; the command route has a 5 million atom limit |
| OpenGL view is blank | Update the graphics driver, or set `ATOMSK_RENDERER=cpu` |
| Local AI unavailable | Start Ollama or LM Studio and click **Refresh models**; or use a deterministic request or a built-in example |
| The conversation says completed, but there is no export file | Rely on the files in the project folder, not only on the conversation text |
| Exit code 0, but the structure is wrong | Check the route, steps, and atom count; see section 25 |
| Access denied when saving | Choose a writable `ASC_DATA` folder |
| Multi-tool modeling examples does not open | See 11.5; paste the example request directly |

When reporting a problem, keep the project folder and logs, but do not upload credentials or private projects.

---

## 27. Privacy and what not to upload

Do not submit or upload credentials, private projects, model weights, personal settings, or collaboration notes that contain absolute paths on your machine. The machine-specific `paths.py` stays local. ASC sends model requests to the local service on your own computer; dependency installation and fetching official manuals use the network.

---

## 28. What this manual verified

This round also verified §16.10: the installed CLI `--example` path built all 13 formerly documentation-only official examples plus several ASE/pymatgen/atomman/Atomsk examples; 109 unit tests passed. Mouse-driven GUI runs of those official examples were not re-tested here.

- Checked: interface labels, buttons, example titles, parameters, defaults, ranges, command-line options, and error messages, all against the current public source `dba29da`.
- Tested: the command-line results marked "tested" in sections 12, 13, 14, 15, 17, 21, 22, 23, and 25, run on Linux with Python 3.13, Atomsk b0.13.1, and no Ollama/LM Studio. Command-line results on Windows and macOS should be the same, but were not run on those systems for this revision.
- Not tested: button clicks, dialog display, version switching, and the DXA window in the desktop; the Windows/macOS installation process; planning that involves local AI.
- Atom counts of random polycrystals may vary with the random seeds.

---

*This manual describes only the operation of ASC itself. For the original text of third-party tutorials, read the original sites.*
