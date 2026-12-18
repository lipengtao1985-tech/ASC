# Cu–TiB₂ static construction / 静态建模

Use the current main-branch source ZIP. Extract it, run Install-Dependencies.cmd
(Python 3.11 x64 required), select an official Atomsk executable with
Configure-Atomsk.cmd, then launch Start-ASC.cmd. Old release ZIPs do not contain
this feature. These deterministic commands need no Ollama model or old project.

下载当前 main 分支源码 ZIP，解压后先运行 Install-Dependencies.cmd，再用
Configure-Atomsk.cmd 配置官方 Atomsk，最后启动 Start-ASC.cmd。
此路径需要核心依赖和 Atomsk，无需 Ollama 模型或已有工程。
在 AI 建模工作台粘贴以下整段并点击发送。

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

For the other shapes, replace the first line with either title below:

- 从零构建可调参数Cu–TiB₂六棱柱静态模型
- 从零构建可调参数Cu–TiB₂盘状静态模型

Lengths are Å. edge means cube edge, prism corner-to-corner diameter, or disk
diameter. height is prism height or disk thickness (ignored for cubes).
Set height to 6 for a thin disk. Prism/disk axes are z. Cu orientations are
x[-1 2 -1], y[-1 0 1], z[1 1 1]. The dislocation line is x, Burgers vector is y
with magnitude cu_a/sqrt(2). core_y/core_z locate the core. The particle center
is (Lx/2,core_y+offset_y,core_z). clearance expands the cavity surfaces.

The pipeline creates a fresh Cu matrix and dislocation, builds TiB₂ independently,
crops and embeds it, preserves surviving Cu coordinates, and exports extended XYZ,
LAMMPS atomic data and an audit JSON without relaxation. Set boundary p p f in
LAMMPS. The GUI displays a sampled preview. Progress is shown in execution details.

A full-size 1.7-million-atom cube was tested on Windows. All three parameterized
shapes have clean-profile small-cell execution and export readback tests.
Full-size prism/disk and macOS execution remain unverified. The code enforces a
2-million-Cu-atom budget. Hardware and Atomsk runtime vary.

The older sphere-reference replacement commands require a reference project;
use the from-scratch commands above for a fresh installation.
