# ASC Modeling Operation Manual

This manual describes how to build atomistic models with **ASC (Atomistic Structure Construction)** as it exists in the current source tree. It covers the desktop workbench and the portable Python command-line mode. It does **not** invent menus, example names, or capabilities that are not present in the software.

Related documents:

- [README (English)](../README.md) · [README (中文)](../README.zh-CN.md)
- [Installation (Windows)](../INSTALL.md) · [Installation (macOS)](../INSTALL-macOS.md)
- [UI operation manual](../OPERATION_MANUAL.md) (desktop work areas, labels, save/export UI)
- [Cu–TiB₂ static construction](CU-TIB2-STATIC.md)
- Chinese version of this modeling manual: [MODELING-MANUAL.zh-CN.md](MODELING-MANUAL.zh-CN.md)

---

## 1. What ASC is and who it is for

ASC is a desktop atomistic modeling workbench. You describe the structure you want in natural language (Chinese or English), or select a built-in step-by-step example. ASC plans the steps and calls installed modeling tools from one workspace.

**Typical users**

- Researchers and students who need an initial geometry (crystal, nanowire, grain boundary, dislocation, composite particle, vacancy, …) before relaxation or MD.
- Users who prefer not to memorize separate Atomsk/ASE/pymatgen command lines for every task.
- Users who want a **headless / scriptable** path (`python -m asc` or `python -m app`) in addition to the GUI.

**What ASC produces**

ASC focuses on **geometry construction and export**. Unless a workflow explicitly says otherwise, results are **unrelaxed** structures. You should relax and analyze them with an appropriate potential and workflow afterwards.

**Tools ASC can coordinate**

Depending on what you installed and what the request asks for, ASC may use Atomsk, ASE, pymatgen, atomman, and (where configured) LAMMPS-related helpers. Deterministic structure recipes such as the Cu–TiB₂ static composite and many sized nanowires do **not** require a local LLM.

---

## 2. Installation and dependencies (clean download)

Do **not** copy a developer machine’s absolute Python or Atomsk paths into a public install. On a new computer:

1. Install **Python 3.11 x64** (Windows) or a compatible Python 3.11 on macOS.
2. Download the published source preview ZIP from the [ASC releases](https://github.com/lipengtao1985-tech/ASC/releases) page (see the README download link).
3. Extract the archive to a writable folder.
4. Run `Install-Dependencies.cmd` (Windows) or follow [INSTALL-macOS.md](../INSTALL-macOS.md).
5. Install an official **Atomsk** binary separately, then run `Configure-Atomsk.cmd` (or set `ATOMSK_ENGINE` / PATH) so ASC can find it.
6. Optional: `Install-Materials.cmd` (from a Miniforge Prompt) for atomman / materials-related examples; `Install-LAMMPS.cmd` only if you need LAMMPS support.
7. Optional local AI: install **Ollama** or **LM Studio**, pull a chat model, and start the local server. Manual / deterministic modeling does **not** require this.

Details, hash-locked installs, and troubleshooting for dependency downloads are in [INSTALL.md](../INSTALL.md).

**Data directory.** Prefer a writable `ASC_DATA` (or the default projects location under the install) so projects and exports can be saved. Do not point public documentation at a private user profile path.

---

## 3. Starting the desktop app

From the extracted source directory (Windows):

| Launcher | Purpose |
| --- | --- |
| `Start-ASC.cmd` | Default start |
| `Start-ZH.cmd` / `Start-EN.cmd` | Language-oriented shortcuts when present |
| `ASC-CLI.cmd` | Convenience wrapper for command-line mode (see §10) |

After a successful dependency install, the desktop window opens the modeling workspace. Desktop layout details (Modeling Workbench, AI-assisted Modeling, Expert Tools) are in [OPERATION_MANUAL.md](../OPERATION_MANUAL.md).

---

## 4. How to describe a modeling task

### 4.1 Preferred style

Write a complete request that includes:

- **Material / species** (e.g. Cu, Al, Mg, Fe/Cu)
- **Structure type** (nanowire, grain boundary, edge dislocation, twin, vacancy, Cu–TiB₂ composite, …)
- **Required sizes with units**, usually **ångströms (Å)**
- Any **orientation**, **supercell expand**, or **sequence** (“first … then …”)

Examples that are sized enough to plan:

```text
铜纳米线 直径10Å 长度40Å
```

```text
先建铜刃型位错再裁成半径8Å长度30Å纳米线 扩胞5×5×5
```

```text
从零构建可调参数Cu–TiB₂立方静态模型
{ ... JSON parameters ... }
```

(See [CU-TIB2-STATIC.md](CU-TIB2-STATIC.md) for the full JSON fields.)

### 4.2 Units

Lengths in the modeling requests and Cu–TiB₂ JSON are in **Å**. Do not assume nanometres unless you convert explicitly.

### 4.3 What happens when sizes are missing

ASC is designed **not to invent** undeclared diameters, lengths, grain counts, or particle edge lengths and then pretend the user’s sizes were used.

If a nanowire request lacks diameter/radius or length, clarification gates return a clear question (desktop) or the CLI prints the question and exits with status `needs_input` / exit code **2**.

If a single-element nano-polycrystal request lacks box size or grain count, the same policy applies.

**Do not** treat silence or a “successful” empty run as success when sizes were never given.

---

## 5. Built-in examples

ASC ships two example families in the model catalog.

### 5.1 Official Atomsk tutorial adaptations (“官网教程 · 分步实例”)

Small, executable adaptations. Original tutorials remain on the Atomsk site. Current adaptations include:

| Key (internal) | Title (as registered) | Notes |
| --- | --- | --- |
| `official_twin` | Al (111) 孪晶界 | Oriented Al, mirror, merge |
| `official_box_pillar` | Au 基底方柱 | Cut pillar above a base |
| `official_box_array` | Au 基底方柱阵列 | Pillar + duplicate array |
| `official_cylinder_pillar` | Au 基底圆柱 | Cylinder cut |
| `official_cylinder_array` | Au 基底圆柱阵列 | Cylinder + array |
| `official_boolean` | 双球组合纳米颗粒 | add / intersect / rm / xor |

Parameters such as pillar radius, base thickness, and boolean radius are editable in the example steps. Sizes are **reduced for learning**; outputs still need relaxation and analysis for materials conclusions.

### 5.2 CAVS / ICME tutorial adaptations (“CAVS教程 · 分步实例”)

Adapted from the CAVS/ICME LAMMPS material-models tutorials index. ASC builds **reduced geometries with Atomsk**. It does **not** claim to have run the original MD, energy scans, or polymer simulations.

**Executable structure recipes (`status=structure`)** — 16 entries, including:

- Al FCC cell; Al ⟨100⟩ tension / compression supercells
- Al Σ5(310) symmetric tilt GB; Fe symmetric tilt GB (fracture-tutorial geometry)
- Al stacking-fault initial geometry; Ni intrinsic stacking fault geometry
- Mg HCP cylindrical nanowire; Mg HCP bicrystal interface; Mg HCP tension geometry
- Ni/Al bilayer; Cu vacancy; Cu interstitial
- Al edge-dislocation pair (mobility-tutorial–related geometry, Al FCC instead of external Ta)
- Al GB research-page reduced geometry; Al dislocation-nucleation supercell

**Documented only (`status=documented`)** — 4 entries (listed in-software, not auto-built):

- Cu grain-boundary index pointer
- Polymer chain behaviour (documentation)
- Amorphous polymer deformation (documentation)
- Polyethylene amorphous generator (documentation)

How to use them in the desktop app: open the example category, select an entry, review/adjust step parameters, then run the example workflow. Prefer the in-app titles over inventing new tutorial names.

---

## 6. Searching examples for a modeling framework

When a **new** modeling task arrives, ASC first **searches** the built-in example index for a matching **framework**, then **adapts or combines** frameworks:

1. **Search** — score example cards against the request.
2. **Integrate** — bind sizes and materials from the user’s wording where possible; ask critical questions when required sizes are missing.
3. **Compile**
   - One strong match → plan for that framework.
   - Several examples that can be sequenced (e.g. “build an edge dislocation, then cut a nanowire”) → one executable Atomsk **commands** workflow.
4. **Execute** — run the planned tools/commands and write project artefacts (`ai-plan.json`, logs, structure files, checks).

Framework search and composition are available to both the desktop planner path and the CLI headless runner. Open-ended tasks that still need a local chat model depend on Ollama or LM Studio being available; fully parsed / example-backed paths can proceed without inventing a model reply.

---

## 7. Adjustable Cu–TiB₂ static composite

Use the **from-scratch** parametric commands (not the older sphere-reference replacement flow). Paste the whole block into the AI modeling workbench and send, or feed the same text to the CLI.

Titles:

- `从零构建可调参数Cu–TiB₂立方静态模型`
- `从零构建可调参数Cu–TiB₂六棱柱静态模型`
- `从零构建可调参数Cu–TiB₂盘状静态模型`

Follow the title with a JSON object. Important fields (Å unless noted):

| Field | Role |
| --- | --- |
| `cu_a`, `tib2_a`, `tib2_c` | Lattice parameters |
| `repeat_x/y/z` | Cu supercell repeats |
| `core_y`, `core_z` | Edge-dislocation core location |
| `poisson` | Poisson ratio for the dislocation construction |
| `edge` | Cube edge; prism corner-to-corner diameter; or disk diameter |
| `height` | Prism height or disk thickness (**ignored for cubes**); use e.g. `6` for a thin disk |
| `offset_y` | Particle centre offset relative to the core |
| `clearance` | Extra cavity clearance when cutting the Cu hole |

Pipeline (deterministic): oriented FCC Cu → edge dislocation → independent TiB₂ crystal → clip to shape → cut cavity in Cu → embed → export extended XYZ, LAMMPS atomic data, audit JSON. **No relaxation.** Prefer LAMMPS boundary `p p f` for the open direction as documented in [CU-TIB2-STATIC.md](CU-TIB2-STATIC.md).

Cu orientations: x[-1 2 -1], y[-1 0 1], z[1 1 1]. Dislocation line along x; Burgers vector along y with magnitude `cu_a/sqrt(2)`.

Validation notes from development: a full-size ~1.7×10⁶-atom cube was built on Windows; all three shapes passed small-cell from-scratch tests. Full-size prism/disk and macOS runs may still be unverified. A Cu-atom budget (~2×10⁶) is enforced in code.

---

## 8. Other supported modeling tasks (as implemented)

The following are supported by current code paths when requests are sufficiently specified. This is not a materials guarantee; it is a capability map.

| Task family | What to specify | Notes |
| --- | --- | --- |
| Sized nanowires | Species + diameter or radius + length (Å) | Underspecified → ask, do not invent |
| Edge dislocation then nanowire (compose) | Dislocation + wire sizes; optional expand | Explicit expand can override a stated axial length |
| Grain boundaries / twins | Species, misorientation or example selection | Official twin and CAVS GB examples exist |
| Vacancies / interstitials | Species + supercell context | CAVS Cu vacancy / interstitial recipes |
| Stacking faults | Species / example | Geometry only; not an energy curve |
| Bilayers / polycrystal+CNT style workflows | Follow the supported step wording | e.g. documented Fe/Cu polycrystal + CNT gallery case |
| Multi-tool named workflows | Name tools (pymatgen, atomman, Atomsk, ASE, LAMMPS) when asking for mixed calls | Coordination among engines, not multiple local LLMs |
| Literal / fully parsed geometry steps | Complete numeric geometry | Can compile without a successful LLM call |

**Known geometric caveat:** a small expand (e.g. 5×5×5) can **clip** a requested nanowire radius in x if the box is too small. Check the plan and the exported box size.

**Isolation vacuum:** if the user does not specify vacuum/isolation thickness, an example default may remain and should be recorded as an **assumption**, not as a user-given size.

---

## 9. Viewing results, projects, and exporting

Desktop:

- Projects are stored as timestamped folders under the configured projects / `ASC_DATA` location.
- Typical artefacts: `ai-plan.json`, execution JSON/logs, structure outputs (e.g. extended XYZ, CFG/Atomsk intermediates depending on the route), `check-*.json` summaries when the worker writes them, audit JSON for Cu–TiB₂.
- The 3D view shows a **sampled preview** for large models; export files hold the full structure when the run succeeds.
- Export / save / continue-from-version behaviour is described in [OPERATION_MANUAL.md](../OPERATION_MANUAL.md).

CLI:

- By default a timestamped project is created under the configured projects directory.
- `--output-dir DIR` creates the timestamped project **under** `DIR`.
- With `--json`, a machine-readable summary is printed (and written) including `success`, `status`, `route`, atom counts when available, and questions when input is required.

---

## 10. Python command-line usage

### 10.1 Source repository layout

From the **repository root** (folder that contains `asc/` and `app/`), after dependencies and Atomsk are configured:

```text
python -m asc "Cu nanowire diameter 10A length 40A"
python -m asc "铜纳米线 直径10Å 长度40Å"
python -m asc --file request.txt
python -m asc --file request.txt --output-dir D:\asc-out --json
python -m asc "铜纳米线 直径10Å 长度40Å" --plan-only --json
python -m asc "..." --engine C:\path\to\atomsk.exe
```

Windows helper (from the same root): `ASC-CLI.cmd` followed by the same arguments.

### 10.2 Installed application layout

Some installed copies expose the package as `app` only (no top-level `asc` package). From the **install parent** that contains the `app` package directory:

```text
python -m app "铜纳米线 直径10Å 长度40Å"
python -m app --file request.txt --json
```

Do not assume `python -m asc` works on every installed layout.

### 10.3 Arguments

| Argument | Meaning |
| --- | --- |
| `query` | Modeling request text (positional) |
| `-f` / `--file` | Read UTF-8 request from a file |
| `-o` / `--output-dir` | Parent directory for a new timestamped project |
| `--engine` | Path to the Atomsk executable |
| `--plan-only` | Plan only; do not execute |
| `--json` | Print JSON summary |

### 10.4 Exit codes and statuses

| Exit code | Typical `status` | Meaning |
| --- | --- | --- |
| 0 | `planned` / success after run | Plan-only success, or executed successfully |
| 2 | `needs_input` | Clarification required (missing sizes, etc.); **not** a silent success |
| 1 | failure | Planning/execution error or unexpected exception |

Missing-size example:

```text
python -m asc "铜纳米线"
```

Expected: questions about diameter/radius and/or length; exit code **2**; no fabricated nanowire presented as the user’s sized result.

Successful sized example (when Atomsk and deps work):

```text
python -m asc "铜纳米线 直径10Å 长度40Å" --json
```

Expected: `success` true, a project folder, structure output, exit code **0**.

### 10.5 Routes

CLI summaries may report routes such as `wire`, `tools`, or `commands` depending on whether a sized nanowire compiler, tool plan, or composed example-command workflow was used.

---

## 11. Known limitations (honest)

- **Desktop “Execute” click** may not have been fully re-verified in every release check that focused on planning and Atomsk runs. Treat UI click-path verification as separate from CLI/headless tests when the release notes say so.
- **Open-ended local-model tasks** need a working Ollama or LM Studio chat model; deterministic recipes and fully parsed requests should not pretend the LLM succeeded if it did not.
- If a request states **both** an axial length and a supercell **expand**, the **explicit expand** is used.
- A requested **radius can be clipped** by a small expand box.
- Unspecified **isolation vacuum** may keep an example default and should be recorded as an assumption.
- Cu–TiB₂ and many example outputs are **static / unrelaxed**.
- Documented-only CAVS entries are **not** executable structure builds.
- Public source previews require the user to install Python and dependencies; they are not a single-file frozen GUI binary unless a future release explicitly provides one.
- Do **not** overwrite a public `paths.py` with a machine-specific installed `paths.py`.

---

## 12. Troubleshooting

| Symptom | What to check |
| --- | --- |
| Atomsk not found | Run `Configure-Atomsk.cmd`; set `--engine` / `ATOMSK_ENGINE` / PATH |
| Dependency / hash install failure | See [INSTALL.md](../INSTALL.md); do not strip `--require-hashes` casually |
| CLI exit 2 with questions | Supply the missing sizes; this is expected, not a crash |
| CLI works in source but `python -m asc` fails when installed | Use `python -m app` from the install parent |
| Empty or failed OpenGL view | Update GPU drivers or try `ATOMSK_RENDERER=cpu` |
| Local AI unavailable | Start Ollama/LM Studio; or use deterministic / fully parsed requests |
| Particle / cube validation error | Ensure the particle and clearance fit inside the simulation box (see Cu–TiB₂ docs) |
| Huge expand / atom count rejected | Headless command runner enforces a large-atom safety limit (millions of atoms) |

Preserve the project folder and logs when reporting a failure.

---

## 13. Privacy and what not to publish

Do not commit or upload credentials, private projects, model weights, developer personal configuration, or collaboration notes that embed local absolute paths. Keep machine-specific `paths.py` local.

---

*This modeling manual describes ASC operations. Tutorial text from third-party sites is not reproduced verbatim; follow the original sites for their full teaching material.*
