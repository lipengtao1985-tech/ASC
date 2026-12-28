# ASC · Atomistic Structure Construction

[English](README.md) · [下载 ASC v0.3.5 源码预览版](https://github.com/lipengtao1985-tech/ASC/releases/download/v0.3.5-preview/ASC-v0.3.5-preview.zip) · [操作手册](OPERATION_MANUAL.md) · [建模操作手册](docs/MODELING-MANUAL.zh-CN.md) · [Modeling manual](docs/MODELING-MANUAL.md) · [引用 ASC](#引用-asc) · [开源致谢](docs/ACKNOWLEDGEMENTS.md)

ASC 是一款在本机运行的原子结构建模工具。你可以在同一个工作台中构建晶体、引入缺陷、查看三维结构，并将结果导出为 XYZ 或 LAMMPS 数据文件。

建模时，你可以在工作台中分步设置参数，也可以用自然语言描述想要的结构。例如，先让 ASC「构建一块铜晶体」，在三维视图中旋转晶体、观察原子排列，再让它「删除离晶体几何中心最近的一个铜原子」。这样就能得到含单空位的铜晶体。

[安装与启动](#安装与启动) · [动手构建铜晶体单空位](#试试两轮对话构建一个单空位) · [查看建模案例](#ai-建模成功案例) · [了解测试范围](#预览版的测试范围)


## 210 个内置 LAMMPS 示例

当前源码内置 **210 个 LAMMPS 示例**：117 个经典与进阶示例、39 个原创高阶示例，以及 54 个原创分子模拟示例。较早发布的下载包可能不包含这些示例。

- [经典与进阶案例（117 项）](docs/LAMMPS-CLASSIC-EXAMPLES.md)
- [原创分子模拟案例（54 项）](docs/LAMMPS-MOLSIM-EXAMPLES.md)
- [中文建模操作手册](docs/MODELING-MANUAL.zh-CN.md#builtin-lammps-examples) · [English modeling manual](docs/MODELING-MANUAL.md#builtin-lammps-examples)

```bash
python app/cli.py --list-classic
python app/cli.py --list-high-order 三点弯曲 --json
python app/cli.py --list-molsim 焊接 --json
python app/cli.py --example ms_01_hex_twin_polycrystal --set temperature=500 --set steps=100 --plan-only
python app/cli.py --example lc_01 --example-params '{"run_steps": 100, "execution": "仅生成输入"}' -o projects
```

参数支持范围、输出文件和势函数限制见[命令行说明](docs/MODELING-MANUAL.zh-CN.md#builtin-lammps-cli)。

## 最新修改

下面这些修改已经包含在 v0.3.5-preview 源码包中。此前的 v0.3.3-preview 与 v0.3.2-preview 下载包仍然保留，但不含下列最新内容。

- 新增可移植的 Python 命令行模式（源码树使用 `python -m asc`；部分安装布局使用 `python -m app`），支持规划与无界面执行，参数包括 `--file`、`--output-dir`、`--engine`、`--plan-only`、`--json`。缺少关键尺寸时会提问并以非零退出码结束，不会编造直径或长度。
- 新增非常详细的中英文建模操作手册：[docs/MODELING-MANUAL.zh-CN.md](docs/MODELING-MANUAL.zh-CN.md) 与 [docs/MODELING-MANUAL.md](docs/MODELING-MANUAL.md)。
- 遇到新的建模任务时，ASC 会先在内置例子中检索建模框架，再适配或整合这些框架。单个例子会生成对应方案。能够按先后顺序衔接的多个例子，会整合成一条可执行的 Atomsk 命令流程。例如，可以先建铜的刃型位错再裁成纳米线，也可以先建纳米线再植入刃型位错。
- 加入了 CAVS/ICME LAMMPS 教程中的分步例子，可在例子列表的「CAVS教程 · 分步实例」中选择。聚合物、非晶等少数条目只保留说明，不能当作可执行结构。
- 复杂任务可以按内置工具分工：pymatgen、atomman、Atomsk、ASE 和 LAMMPS 分别处理适合的步骤，再汇总到同一个建模流程。
- 纳米线、多晶和 Cu–TiB₂ 等请求如果缺少直径、长度、晶粒数或边长，会先询问，不再把未声明的默认尺寸写成用户已经给出的尺寸。已经给出尺寸的纳米线请求可以继续生成方案。
- 能够完整解析的几何描述会先由程序生成可执行步骤。本地模型调用失败时，可以改在 CPU 上重试。

这些修改在 Windows 开发机上做过规划和 Atomsk 执行检查。软件界面里的点击执行没有作为这一版的验收。如果同一句话既写了轴向长度，又写了扩胞次数，目前以明确写出的扩胞为准。

## 安装与启动

Windows 和 macOS 使用同一个[源码压缩包](https://github.com/lipengtao1985-tech/ASC/releases/download/v0.3.5-preview/ASC-v0.3.5-preview.zip)。请先安装 Python 3.11，再解压源码包。**手动建模无需安装本地 AI 模型。**

### 在 Windows 上开始使用

1. 确认已安装 64 位 Python 3.11。
2. 打开解压后的文件夹，双击 `Install-Dependencies.cmd` 安装核心依赖。
3. 安装完成后，双击 `Start-ZH.cmd` 启动中文界面。

如需练习下文的铜晶体单空位示例，请先打开 Miniforge Prompt，进入 ASC 目录，运行 `Install-Materials.cmd` 安装 pymatgen 和 atomman。详见 [Windows 安装指南](INSTALL.md)。

### 在 macOS 上开始使用

在解压后的文件夹中打开终端，依次运行以下命令。

```bash
bash Install-macOS.command
bash Start-macOS.command
```

Apple Silicon 和 Intel Mac 均可按上述步骤安装。预览版尚未验证 macOS 上的 pymatgen、atomman 和 LAMMPS 集成。详见 [macOS 安装指南](INSTALL-macOS.md)和[版本说明](https://github.com/lipengtao1985-tech/ASC/releases/tag/v0.3.5-preview)。

### 配置建模工具和本地模型

- **建模工具**　核心依赖包含 ASE。使用 Atomsk 前需单独安装该引擎。需要调用 LAMMPS 执行特定操作时，再按平台指南配置。
- **本地 AI**　启动 Ollama 或 LM Studio 的本地服务，在 ASC 中选择已安装的对话模型。先下载模型或先安装 ASC 均可。
- **刷新模型列表**　ASC 启动时会读取模型列表，空闲时每 15 秒更新一次。安装新模型后，点击「刷新模型」即可立即选择，无需重装 ASC。

模型推理在本机完成。安装依赖、下载模型和在线查阅手册时需要联网。

## 试试两轮对话，构建一个单空位

这个练习用原子数和坐标来检验建模结果。请先配置本地对话模型、pymatgen 和 atomman，然后打开 **AI 协助生成模型**。

**第一步，构建含 108 个原子的面心立方（FCC）铜晶体。**

> 用 pymatgen 构建一个名为 copper_block 的 FCC 铜晶体，晶格常数为 3.615 Å。将常规晶胞沿三个方向分别重复 3 次（3×3×3），三个方向均采用非周期性边界条件。显示生成的结构。

**第二步，在同一对话中删除一个原子并导出结构。**

> 用 atomman 删除 copper_block 中离几何中心最近的一个铜原子，保持其余原子的坐标不变。将结果导出为扩展 XYZ 文件和 LAMMPS 数据文件（atom_style atomic）。

**如何检查结果？** FCC 常规晶胞含 4 个原子，扩胞后应有 4 × 3 × 3 × 3 = 108 个原子。删除一个原子后，应剩下 **107 个原子**，且这 107 个原子的坐标应与删除前一致。

[发布测试](release-validation.json)已验证晶体构建和空位生成这两项工具操作，并核对了保留原子的坐标。自然语言规划仍处于试验阶段，使用不同模型时，请检查生成的步骤和最终结构。

## 本地 AI 如何调用建模工具

1. **描述要修改的部分。** 本地模型根据已有结构和建模示例规划步骤。对于由多个组件组成的结构，可以明确指定「保持基底不动，只旋转颗粒」，也可以给出两个表面之间的目标距离。
2. **执行建模步骤。** ASC 检查参数和依赖后，调用 Atomsk、ASE 等工具生成原子坐标。可选工具中，pymatgen 可用于构建表面和界面，atomman 可用于引入缺陷，LAMMPS 可用于施加特定形变。
3. **检查并调整结构。** 通过三维预览、中间结构和执行日志检查每一步，再核对原子数、组件间距或重新读入导出文件。遇到部分可修复的错误时，助手可以查阅手册，从检查点重试。

**从历史版本继续建模。** 例如，给铜基底添加金球后，如果还想比较带孔的基底，可以选中最初的铜基底版本，在此基础上开孔。两个方案都会保留，便于对照。

本地模型不可用时，ASC 仍可执行程序能够完整解析的指令。你也可以在五步建模工作台中手动设置参数，逐步构建结构。

## AI 建模成功案例

在开发测试中，ASC 按照本地 Qwen 3.5 4B 模型规划的步骤，分别构建了含 480 个原子的铜超晶胞和含 2,048 个原子的 Fe–Cr–Ni 固溶体。以下三个案例展示了颗粒、位错、界面和多晶结构的建模结果。

### Cu/TiB₂ 球形纳米颗粒与刃型位错（88,189 个原子）

ASC 从独立的 TiB₂ 晶格中截取半径为 12 Å 的球形颗粒，再将其嵌入含刃型位错的 FCC 铜基体。为便于观察颗粒和位错的相对位置，下方的 90° 侧视图隐藏了铜原子。橙色和蓝色分别表示 Ti 原子和 B 原子，绿线表示 OVITO 通过位错提取算法（DXA）识别出的位错线。[查看建模步骤](docs/ai-examples/cu-tib2-dislocation.md)

![隐藏铜基体后的 TiB₂ 球形颗粒与刃型位错，90° 侧视图](docs/ai-examples/Cu-TiB2-side-90deg.png)

### Cu/Ni 共格界面、缺陷与 Au/Al 块体（14,275 个原子）

按照 Qwen 3.5 9B 规划的步骤，ASC 先在 Cu 中引入一个空位，再在 Ni 中开出半径为 6 Å 的球形孔洞，随后分别旋转和平移 Au、Al 块体，并对整个结构施加正弦位移。最终结构导出为 XYZ 和 LAMMPS 数据文件。

![Cu/Ni 共格界面与 Au、Al 块体在 XZ 和 XY 平面上的投影](docs/ai-examples/cu-ni-interface.png)

### Fe/Cu 多晶与 (10,10) 碳纳米管（141,480 个原子）

GPT-OSS 20B 规划的多晶基体边长为 120 Å，含 12 个晶粒。图中绿色部分为碳纳米管。经核查，金属原子与碳原子之间的最短距离为 2.528 Å。

![Fe/Cu 多晶与碳纳米管在 XZ 和 XY 平面上的投影](docs/ai-examples/polycrystal-cnt.png)

Cu/Ni 和 Fe/Cu 两组投影图均根据最终导出的 XYZ 坐标绘制，颜色区分不同元素。

## 其他建模与分析练习

[表面与界面](#表面与界面)和[位错分析](#位错分析)两项练习供探索使用。具体操作见[操作手册](OPERATION_MANUAL.md) · [建模操作手册](docs/MODELING-MANUAL.zh-CN.md) · [Modeling manual](docs/MODELING-MANUAL.md)。

### 表面与界面

在建模工作台中，按指定的晶面取向分别构建两个薄片，再设定界面间距。导出前，核对晶胞参数、晶面取向和实际间距，并检查界面附近是否有原子重叠。

### 位错分析

打开含有已知位错的参考结构，选择对应的晶体类型，运行 OVITO 的 DXA 工具。将识别出的位错线与参考结果进行对比。

## 预览版的测试范围

| 平台 | 已通过的测试 | 仍需验证的项目 |
| --- | --- | --- |
| Windows x64 | 在开发机的独立环境中启动窗口、导出并重新读入铜结构、生成单空位 | 全新 Windows 环境下的安装、开放式自然语言建模、大型结构的 GPU 显示性能 |
| macOS 15（Apple Silicon 和 Intel） | 自动安装依赖、在无显示环境下创建图形界面、导出并重新读入结构 | GPU 交互显示、完整的 AI 建模流程、可选模拟引擎集成 |

详见[预览版说明](RELEASE-BLOCKERS.txt)。

## 开源致谢

特别感谢 Pierre Hirel 和 Atomsk 社区编写的手册，ASC 的命令目录由此生成。感谢 ASE、OVITO、pymatgen、atomman、LAMMPS、Ollama 及各依赖项目的开发者和维护者。[查看完整致谢名单与各项目贡献](docs/ACKNOWLEDGEMENTS.md)。

## 引用 ASC

如果研究中使用了 ASC，请引用实际使用的版本。以下是 v0.3.3-preview 的参考文献格式。

> lipengtao1985-tech. (2026). *ASC (Atomistic Structure Construction)* (Version 0.3.3-preview) [Computer software]. GitHub. [https://github.com/lipengtao1985-tech/ASC/releases/tag/v0.3.5-preview](https://github.com/lipengtao1985-tech/ASC/releases/tag/v0.3.5-preview)

[引用元数据](CITATION.cff) · [BibTeX](CITATION.bib)

如果还使用了 Atomsk、ASE 等建模工具，请按各工具作者的要求分别引用。

## 许可与反馈

ASC 是独立的集成项目，应用源码采用 GPL-3.0-or-later 许可。详见[许可范围](LICENSE-SCOPE.txt)和[第三方软件声明](THIRD-PARTY-NOTICES.txt)。

遇到问题时，欢迎在 [GitHub Issues](https://github.com/lipengtao1985-tech/ASC/issues) 中提供操作系统、ASC 版本和复现步骤。如果 ASC 对你的研究有帮助，欢迎在 GitHub 上为项目点 Star。

[Cu–TiB₂ static construction commands / 静态建模命令](docs/CU-TIB2-STATIC.md) — current main source, setup and validation limits.


## 命令行版（无界面）

更完整的安装、例子、Cu–TiB₂ 参数、退出码与限制说明见[建模操作手册](docs/MODELING-MANUAL.zh-CN.md)（以及 [English modeling manual](docs/MODELING-MANUAL.md)）。

在已安装依赖并配置 Atomsk 后，可在仓库根目录使用：

```text
python -m asc "铜纳米线 直径10Å 长度40Å"
python -m asc --file request.txt
python -m asc "铜纳米线"
```

缺少直径/长度等关键尺寸时会提问并退出，不会编造尺寸。
可选参数：`--engine` 指定 atomsk 路径，`--output-dir` 指定工程父目录，`--plan-only` 只规划不执行，`--json` 输出机器可读摘要。
命令行支持 tools、commands 以及桌面例子路线（如 wire）。三维预览与点选例子仍仅在桌面版提供。

