# Atomsk Studio

[English](README.md) · [下载中文源码预览版](https://github.com/lipengtao1985-tech/atomsk-studio/releases/download/v0.2.0-preview/AtomskStudio-zh.zip) · [安装指南（英文）](INSTALL.md) · [操作手册（英文）](OPERATION_MANUAL.md)

先说「建一块铜晶体」。在三维窗口里转动晶体看一看，再接着说「把最靠近中心的那个铜原子删掉」。

**第一次做原子建模，就可以从这样的两轮对话开始。** 你描述想要的结构，Atomsk Studio 通过本机 Ollama 小模型规划步骤，再在同一个工作台调用 Atomsk、ASE 等已安装的工具来建模。你可以边看边改，确认后导出 XYZ 或 LAMMPS 数据，省去查找多套命令和来回切换软件的时间。装好模型和工具后，AI 规划就在本机完成，无需在线大模型。

在开发实测中，**本地 Qwen 3.5 4B 小模型**生成的方案已成功构建 480 原子的铜超晶胞和 2,048 原子的 Fe–Cr–Ni 固溶体。想看看复杂结构长什么样？下面的案例展示了 Cu/Ni 共格界面，以及含 **141,480 个原子**的多晶与碳纳米管组合。[试做铜晶体单空位](#试试两轮对话构建一个单空位) · [查看复杂建模结果图](#ai-建模成功案例)

| 平台 | 下载 | 安装 |
| --- | --- | --- |
| Windows x64 | [中文版 ZIP](https://github.com/lipengtao1985-tech/atomsk-studio/releases/download/v0.2.0-preview/AtomskStudio-zh.zip) · [英文版 ZIP](https://github.com/lipengtao1985-tech/atomsk-studio/releases/download/v0.2.0-preview/AtomskStudio-en.zip) | [Windows 指南](INSTALL.md) |
| macOS（Apple Silicon 与 Intel） | [源码预览版 ZIP](https://github.com/lipengtao1985-tech/atomsk-studio/releases/download/v0.2.1-macos-preview/AtomskStudio-macOS-preview.zip) | [Mac 指南](https://github.com/lipengtao1985-tech/atomsk-studio/blob/v0.2.1-macos-preview/INSTALL-macOS.md) |

| 案例 | 检查结果 |
| --- | --- |
| [铜晶体单空位](#试试两轮对话构建一个单空位) | 原子数从 108 降到 107，其余坐标保持不变。工具操作已验证。 |
| [表面与界面](#表面与界面) | 检查晶面取向、界面间距与原子重叠。探索流程。 |
| [位错分析](#位错分析) | 用 OVITO DXA 检查已知缺陷结构。探索流程。 |

### AI 建模成功案例

**Cu/TiB₂ 球形纳米颗粒与刃型位错 · 88,189 个原子。** 程序从独立的 TiB₂ 晶格裁剪出半径 12 Å 的球形颗粒，并将其嵌入含刃型位错的 FCC Cu 基体。最终的 90° 侧视图隐藏了 Cu 原子，橙色和蓝色显示颗粒中的 Ti 和 B，绿线是 OVITO DXA 识别出的位错。[查看建模步骤](docs/ai-examples/cu-tib2-dislocation.md)

![球形 TiB₂ 颗粒与刃型位错的最终 90° 侧视图](docs/ai-examples/Cu-TiB2-side-90deg.png)

**Cu/Ni 共格界面、缺陷及 Au/Al 块体 · 14,275 个原子。** Qwen 3.5 9B 规划了在 Cu 中造单空位、在 Ni 中挖半径 6 Å 的球形孔、分别旋转和平移 Au/Al 块体，以及对整体施加正弦位移，最后导出 XYZ 和 LAMMPS 数据。

![Cu/Ni 界面及 Au/Al 块体最终结果的 XZ 和 XY 投影](docs/ai-examples/cu-ni-interface.png)

**Fe/Cu 多晶与 (10,10) 碳纳米管 · 141,480 个原子。** GPT-OSS 20B 规划了边长 120 Å、含 12 个晶粒的多晶基体。结果核查记录的最小金属–碳距离为 2.528 Å，图中绿色为碳纳米管。

![Fe/Cu 多晶与碳纳米管最终结果的 XZ 和 XY 投影](docs/ai-examples/polycrystal-cnt.png)

Cu/Ni 和 Fe/Cu 两个案例的投影均由最终导出的 XYZ 坐标绘制，按元素着色。

### 在 macOS 上开始使用

安装 Python 3.11，解压 Mac 源码包，在解压文件夹中打开终端，依次执行：

```bash
bash Install-macOS.command
bash Start-macOS.command
```

Apple Silicon 与 Intel 的 macOS 15 自动测试已通过依赖安装、无界面 GUI 构造及结构导出回读。目前提供源码预览版；交互式 GPU 显示、AI 完整建模流程及可选模拟引擎仍待验证。[查看 Mac 发布说明](https://github.com/lipengtao1985-tech/atomsk-studio/releases/tag/v0.2.1-macos-preview)。

### 试试两轮对话，构建一个单空位

**FCC 铜晶体（108 个原子）→ 删除中心附近的一个原子（107 个）→ 导出 XYZ 或 LAMMPS 数据**

安装 Ollama 和可选材料工具后，打开 **AI 协助生成模型**，先发送第一条要求。

> 用 pymatgen 建一个名为 copper_block 的 FCC 铜晶体，晶格常数 3.615 Å，常规晶胞重复 3×3×3，三个方向均为非周期边界。显示结构。

看到铜晶体后，在同一对话里继续。

> 用 atomman 删除 copper_block 中离几何中心最近的一个铜原子，其余原子的坐标全部保留。导出扩展 XYZ 和 LAMMPS atomic data。

这个例子很容易验算。常规 FCC 晶胞有 4 个原子，扩胞后应有 108 个，删除一个后应剩 107 个。发布测试已实际执行这两项工具操作，并核对了保留原子的坐标。上面两条指令可用来体验仍在试验阶段的自然语言规划功能。[查看验证记录](release-validation.json)

### 本地 AI 如何调用建模工具

- **根据已有结构规划。** 助手可以识别独立组件、参考建模实例，并从支持的操作中选择步骤。你可以直接说明“保留基底”“只旋转颗粒”，也可以指定两个表面之间的距离。
- **让工具实际生成坐标。** 本机 Ollama 模型提出步骤，工作台校验参数和依赖，再调用已安装的工具。Atomsk 和 ASE 提供晶体构建与几何操作，可选的 pymatgen、atomman 和 LAMMPS 分别补充表面与界面、缺陷以及特定形变等能力。
- **看过结果再修改。** 三维预览、中间结构、执行日志和导出文件都可用于检查。对于支持修复的执行错误，助手可以查阅手册并从检查点重试。你可以用原子数、组件间距或导出回读结果判断这次修改是否符合要求。

AI 推理通过本机 Ollama 服务完成。安装依赖、下载模型和在线查阅手册需要联网。你也可以使用五步建模工作台手动构建结构，或使用基于 OVITO 的 DXA 工具分析位错。

### 在 Windows 上开始使用

安装 64 位 Python 3.11，解压源码包，运行 `Install-Dependencies.cmd`，再双击 `Start-ZH.cmd`。使用 AI 时，启动 Ollama 并在界面选择本机已有的模型。要运行上面的空位示例，请在 Miniforge Prompt 中运行 `Install-Materials.cmd`。Atomsk 引擎需单独安装，LAMMPS 按需安装。[详细安装步骤](INSTALL.md)

**已验证范围。** 开发机上的独立环境已通过窗口启动、铜结构导出回读和单空位操作测试。自由指令建模、全新 Windows 安装和大型结构的 GPU 性能仍待更广泛验证。[预览版说明](RELEASE-BLOCKERS.txt)

Atomsk Studio 是独立集成项目，应用源码采用 GPL-3.0-or-later 许可。[许可范围](LICENSE-SCOPE.txt) · [第三方软件声明](THIRD-PARTY-NOTICES.txt)

### 表面与界面

在建模工作台按指定晶面取向准备两个薄片，设定界面间距。导出前检查晶胞和原子是否重叠。参见[操作手册](OPERATION_MANUAL.md)。

### 位错分析

打开含已知位错的参考结构，按其晶体类型运行 DXA，并将识别出的位错线与参考结果比较。参见[操作手册](OPERATION_MANUAL.md)。

如果 Atomsk Studio 对你的研究有帮助，欢迎点 Star。遇到问题时，可在 [GitHub Issues](https://github.com/lipengtao1985-tech/atomsk-studio/issues) 附上平台、版本和复现步骤。
