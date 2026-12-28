# ASC · Atomistic Structure Construction

[中文版](README.zh-CN.md) · [Download ASC v0.3.5 source preview](https://github.com/lipengtao1985-tech/ASC/releases/download/v0.3.5-preview/ASC-v0.3.5-preview.zip) · [Operation manual](OPERATION_MANUAL.md) · [Modeling manual](docs/MODELING-MANUAL.md) · [建模操作手册](docs/MODELING-MANUAL.zh-CN.md) · [Cite ASC](#cite-asc) · [Acknowledgements](docs/ACKNOWLEDGEMENTS.md)

Start with “Build a copper crystal.” Rotate it in the 3D viewer, then say “Remove the atom closest to the center.”

**That’s how you can start your first atomistic model.** Describe the structure you want. A small model running locally with Ollama or LM Studio plans the steps, and ASC calls installed tools such as Atomsk and ASE from a single workspace. Inspect the result, revise it in the same conversation, and export it as XYZ or LAMMPS data. This saves you from looking up separate commands and switching between programs. Once your model and tools are installed, AI planning runs on your computer without a cloud model.

In development tests, plans from a **local Qwen 3.5 4B model** successfully built a 480-atom copper supercell and a 2,048-atom Fe–Cr–Ni solid solution. The gallery shows what more involved builds look like, including a Cu/Ni coherent interface and a **141,480-atom** polycrystal with a carbon nanotube. [Try the copper vacancy example](#try-a-crystal-and-a-single-vacancy) · [See the final structures](#successful-ai-modeling-examples)

**Already have a local model?** Start Ollama or the LM Studio local server. ASC lists your chat models at launch and checks again every 15 seconds while idle. If you install a model later, click **Refresh models** to use it right away. No reinstall is needed.

**Explore another version.** Select a completed result and click **Continue from this version** to try another design. After adding a gold sphere to a copper slab, for example, you can return to the original slab and cut a hole while keeping both results. ASC can also run fully parsed instructions when the local model is unavailable.


## 210 built-in LAMMPS examples

The current source includes **210 LAMMPS examples**: 117 classic and advanced examples, 39 original high-order examples, and 54 original molecular simulation examples. These may not be included in earlier downloadable releases.

- [Classic and advanced examples (117)](docs/LAMMPS-CLASSIC-EXAMPLES.md)
- [Original molecular simulation examples (54)](docs/LAMMPS-MOLSIM-EXAMPLES.md)
- [English modeling manual](docs/MODELING-MANUAL.md#builtin-lammps-examples) · [中文建模操作手册](docs/MODELING-MANUAL.zh-CN.md#builtin-lammps-examples)

```bash
python app/cli.py --list-classic
python app/cli.py --list-high-order bending --json
python app/cli.py --list-molsim welding --json
python app/cli.py --example ms_01_hex_twin_polycrystal --set temperature=500 --set steps=100 --plan-only
python app/cli.py --example lc_01 --example-params '{"run_steps": 100, "execution": "仅生成输入"}' -o projects
```

See the [command-line guide](docs/MODELING-MANUAL.md#builtin-lammps-cli) for parameter support, output files, and potential limitations.

## Latest changes

These changes are included in the v0.3.5-preview source package. Earlier v0.3.3-preview and v0.3.2-preview downloads remain available but do not contain the newest items below.

- Added a portable Python command-line mode (`python -m asc` in the source tree; `python -m app` in some installed layouts) for planning and headless execution, including `--file`, `--output-dir`, `--engine`, `--plan-only`, and `--json`. Missing sizes still cause clarification and a non-zero exit instead of invented diameters or lengths.
- Added a detailed modeling operation manual in English and Chinese: [docs/MODELING-MANUAL.md](docs/MODELING-MANUAL.md) and [docs/MODELING-MANUAL.zh-CN.md](docs/MODELING-MANUAL.zh-CN.md).
- For a new modeling task, ASC first searches the built-in examples for a modeling framework, then adapts or combines those frameworks. One matching example becomes the corresponding plan. Examples that can be joined in sequence become one executable Atomsk command workflow. For example, an edge dislocation can be inserted before a nanowire is cut, or the nanowire can be made first and the dislocation inserted afterwards.
- Step-by-step examples adapted from the CAVS/ICME LAMMPS tutorials are available under “CAVS教程 · 分步实例”. A few entries, such as polymer and amorphous models, are documentation only and are not executable structures.
- A complex task can be divided among the built-in tools pymatgen, atomman, Atomsk, ASE, and LAMMPS, then combined into one modeling workflow.
- If a nanowire, polycrystal, or Cu–TiB₂ request is missing a diameter, length, grain count, or edge length, ASC asks for it instead of presenting an undeclared default size as if the user had given it. A nanowire request that already includes its size can continue to a plan.
- Geometry descriptions that can be parsed completely are turned into executable steps by the program. If a local model call fails, ASC can retry on the CPU.

These changes were checked on the Windows development machine by planning and by running Atomsk. Clicking Execute in the desktop interface was not part of this release check. If one request states both an axial length and a supercell repeat, the stated repeat is used.

| Platform | Download | Setup |
| --- | --- | --- |
| Windows x64 | [ASC ZIP](https://github.com/lipengtao1985-tech/ASC/releases/download/v0.3.5-preview/ASC-v0.3.5-preview.zip) | [Windows guide](INSTALL.md) |
| macOS (Apple Silicon and Intel) | [ASC ZIP](https://github.com/lipengtao1985-tech/ASC/releases/download/v0.3.5-preview/ASC-v0.3.5-preview.zip) | [Mac guide](INSTALL-macOS.md) |

| Example | What to check |
| --- | --- |
| [Copper crystal and single vacancy](#try-a-crystal-and-a-single-vacancy) | 108 → 107 atoms, with all surviving coordinates preserved. The tool sequence was tested. |
| [Surfaces and interfaces](#surface-and-interface) | Check slab orientation, separation, and overlapping atoms. Exploratory workflow. |
| [Dislocation inspection](#dislocation-inspection) | Inspect a known defect structure with OVITO DXA. Exploratory workflow. |

### Successful AI modeling examples

**Spherical TiB₂ particle and an edge dislocation in Cu · 88,189 atoms.** The built-in example cuts a 12 Å radius TiB₂ particle from its own crystal lattice and embeds it in an FCC Cu matrix with an edge dislocation. The final 90° side view shows Ti in orange, B in blue, and the OVITO DXA dislocation line in green. The Cu atoms are hidden to show the interior. [Reproduce this example](docs/ai-examples/cu-tib2-dislocation.md)

![Final 90° side view of a spherical TiB₂ particle and a separate DXA dislocation line in copper](docs/ai-examples/Cu-TiB2-side-90deg.png)

**Cu/Ni coherent interface with defects and Au/Al blocks · 14,275 atoms.** Qwen 3.5 9B planned a Cu vacancy, a 6 Å spherical pore in Ni, rotation and placement of separate Au/Al blocks, and sinusoidal displacement before exporting XYZ and LAMMPS data.

![Final Cu/Ni interface with Au/Al blocks, XZ and XY projections](docs/ai-examples/cu-ni-interface.png)

**Fe/Cu polycrystal with a (10,10) carbon nanotube · 141,480 atoms.** GPT-OSS 20B planned a 12-grain matrix in a 120 Å cube. The audit measured a minimum metal–carbon distance of 2.528 Å. The nanotube is green in both views.

![Final Fe/Cu polycrystal and nanotube, XZ and XY projections](docs/ai-examples/polycrystal-cnt.png)

The Cu/Ni and Fe/Cu figures are element-colored projections of the final XYZ exports from successful development runs.

### Run on macOS

Install Python 3.11, extract the ASC source preview, then open Terminal in the extracted folder and run:

```bash
bash Install-macOS.command
bash Start-macOS.command
```

Apple Silicon and Intel macOS 15 CI passed dependency installation, offscreen GUI construction, and structure export/readback. This is a source preview; interactive GPU graphics, live AI planning, and optional simulation engines still need validation. See the [macOS release](https://github.com/lipengtao1985-tech/ASC/releases/tag/v0.3.5-preview) for details.

### Try a crystal and a single vacancy

**FCC copper (108 atoms) → Remove one atom (107 atoms) → Export XYZ or LAMMPS data**

With a local chat model and the optional material tools installed, open **AI-assisted Modeling** and try these requests one at a time.

> Use pymatgen to build an FCC copper crystal named copper_block. Use a lattice constant of 3.615 Å and repeat the conventional cell 3 × 3 × 3. Use nonperiodic boundaries in all directions. Show the structure.

After the crystal appears, send a second request in the same conversation.

> Use atomman to remove the one Cu atom nearest the center of copper_block. Keep all other atoms at their current coordinates. Export the result as extended XYZ and LAMMPS atomic data.

You can check the result yourself. A conventional FCC cell contains four atoms, so the block should start with 108 and finish with 107. The release test exercised these two tool operations and checked the surviving coordinates. The prompts above are for trying the experimental planner. [Validation results](release-validation.json)

### How local AI builds the model

- **Plan from the current structure.** The assistant can separate a request into components, choose from supported operations and consult modeling examples. You can specify what to preserve, which component to move and the gap between two surfaces.
- **Run the tools on your computer.** The selected local model proposes the steps. The workbench checks parameters and dependencies, then calls the installed tools. Atomsk and ASE handle crystal and geometry operations. Optional adapters add pymatgen surfaces and interfaces, atomman defects and selected LAMMPS transformations.
- **Inspect before the next edit.** Review the preview, intermediate structures, logs and output files. For supported failures, the assistant can consult manuals and retry from a checkpoint. Use the saved result and the checks for your task to decide whether the structure is ready.

ASC connects to local Ollama or LM Studio for inference. Dependency installation, model downloads and online manual lookup need network access. You can also build step by step in the manual workbench and inspect defects with the OVITO-based DXA tools.

### Run the Windows preview

Install Python 3.11 x64, extract the download, run `Install-Dependencies.cmd`, then launch `Start-EN.cmd`. For AI, start Ollama or the LM Studio server and select a local chat model. For the vacancy example, run `Install-Materials.cmd` from a Miniforge Prompt. The guide covers separate Atomsk installation and optional LAMMPS support. [Installation guide](INSTALL.md)

**Tested scope.** Isolated environments on the development Windows machine passed GUI startup, Cu structure export and readback, and the crystal-to-vacancy sequence. Open-ended AI planning, fresh Windows installations and large-model GPU performance still need broader testing. [Preview limitations](RELEASE-BLOCKERS.txt)

ASC is an independent integration project. Application source is available under GPL-3.0-or-later. [License scope](LICENSE-SCOPE.txt) · [Third-party notices](THIRD-PARTY-NOTICES.txt)

### Surface and interface

In the modeling workspace, prepare two slabs with specified orientations. Set the intended interface separation, then inspect the cell and check for overlapping atoms before export. See the [operation manual](OPERATION_MANUAL.md).

### Dislocation inspection

Open a reference structure with a known dislocation. Run DXA using its crystal type and compare the detected lines with the reference. See the [operation manual](OPERATION_MANUAL.md).

### Acknowledgements

We thank Pierre Hirel and the Atomsk contributors for the manuals behind ASC’s command catalog. We also thank the teams behind ASE, OVITO, pymatgen, atomman, LAMMPS, Ollama and the many libraries that support ASC. [See all project and package credits](docs/ACKNOWLEDGEMENTS.md).

### Cite ASC

If you used ASC in your research, cite the version you ran. For v0.3.3-preview, use the following reference.

> lipengtao1985-tech. (2026). *ASC (Atomistic Structure Construction)* (Version 0.3.3-preview) [Computer software]. GitHub. [https://github.com/lipengtao1985-tech/ASC/releases/tag/v0.3.5-preview](https://github.com/lipengtao1985-tech/ASC/releases/tag/v0.3.5-preview)

[Citation metadata](CITATION.cff) · [BibTeX](CITATION.bib)

Please also cite the modeling tools you used, such as Atomsk or ASE, according to their authors’ instructions.

If ASC helps with your research, consider starring the repository. To report a problem, include your platform, version and reproduction steps in [GitHub Issues](https://github.com/lipengtao1985-tech/ASC/issues).

[Cu–TiB₂ static construction commands / 静态建模命令](docs/CU-TIB2-STATIC.md) — current main source, setup and validation limits.


## Command-line mode

See the detailed [Modeling manual](docs/MODELING-MANUAL.md) (and [中文建模操作手册](docs/MODELING-MANUAL.zh-CN.md)) for installation, examples, Cu–TiB₂ parameters, CLI exit codes, and limitations.

After installing dependencies and configuring Atomsk, from the repository root:

```text
python -m asc "Cu nanowire diameter 10 angstrom length 40 angstrom"
python -m asc --file request.txt
```

Use `--engine` for the Atomsk binary, `--output-dir` for the project parent, `--plan-only` to skip execution, and `--json` for a machine-readable summary.
Missing critical sizes are asked in the terminal; they are not invented. 3D preview remains desktop-only.

