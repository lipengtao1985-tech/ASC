# Acknowledgements · 开源项目致谢

Thank you to the authors, maintainers, documentation writers and contributors whose work makes ASC possible. When publishing results, please cite the tools and models you actually used according to their authors’ guidance.

感谢以下项目的作者、维护者、文档编写者和社区贡献者。使用 ASC 发表研究成果时，请根据实际使用的工具和模型，遵循各项目作者的引用指引。

## Modeling and analysis · 建模与分析

| Project · 项目 | Contribution to ASC | 对 ASC 的贡献 |
| --- | --- | --- |
| [Atomsk](https://github.com/pierrehirel/atomsk) | Special thanks to Pierre Hirel and contributors. ASC includes the unmodified Beta 0.13.1 manuals and derives its command catalog from them. The executable is installed separately. | 特别感谢 Pierre Hirel 和贡献者。ASC 随附 Beta 0.13.1 原版手册，并据此生成命令目录。可执行程序另行安装。 |
| [Atomic Simulation Environment (ASE)](https://ase-lib.org/) | Crystal and nanotube builders, atomic structures and file conversion | 晶体和纳米管构建、原子结构表示与文件转换 |
| [OVITO](https://www.ovito.org/) | Python tools for structure analysis and dislocation extraction (DXA) | 通过 Python 接口进行结构分析和位错提取 |
| [pymatgen](https://pymatgen.org/) | Optional crystal, surface and interface construction | 可选的晶体、表面与界面构建 |
| [atomman](https://github.com/usnistgov/atomman) | Optional defect operations, including vacancy creation | 可选的空位等缺陷操作 |
| [LAMMPS](https://www.lammps.org/) | Optional atomic displacements and structural relaxation | 可选的原子位移与结构弛豫 |

## Desktop and local AI · 桌面应用与本地 AI

- [Python](https://www.python.org/), [NumPy](https://numpy.org/) and [SciPy](https://scipy.org/) provide the runtime and numerical tools. 感谢这些项目提供运行环境、数组运算和科学计算工具。
- [Qt for Python](https://doc.qt.io/qtforpython-6/) (PySide6 and Shiboken6), [Qt](https://www.qt.io/) and [PyOpenGL](https://pyopengl.sourceforge.net/) support the desktop interface and 3D viewer. 感谢这些项目为桌面界面与三维显示提供支持。
- [Requests](https://requests.readthedocs.io/), [Beautiful Soup](https://www.crummy.com/software/BeautifulSoup/) and [jsonschema](https://github.com/python-jsonschema/jsonschema) support HTTP requests, documentation parsing and structured data validation. 感谢这些项目支持网络请求、手册解析与结构化数据校验。
- [Ollama](https://github.com/ollama/ollama) provides optional local inference. We also thank the [Qwen](https://github.com/QwenLM) and [OpenAI gpt-oss](https://github.com/openai/gpt-oss) teams for the models used in the [examples](../README.md#successful-ai-modeling-examples). ASC ships no model weights. 感谢 Ollama 提供可选的本地推理服务，感谢通义千问和 OpenAI 团队提供[示例](../README.zh-CN.md#ai-建模成功案例)中使用的 Qwen 3.5 和 GPT-OSS 模型。ASC 不附带模型权重。

## Installation and testing · 安装与测试

Thanks to [pip](https://pip.pypa.io/), [setuptools](https://setuptools.pypa.io/), [conda](https://github.com/conda/conda), [Miniforge](https://github.com/conda-forge/miniforge) and [conda-forge](https://conda-forge.org/) for packaging and environment support. We also thank the maintainers of [checkout](https://github.com/actions/checkout), [setup-python](https://github.com/actions/setup-python) and [upload-artifact](https://github.com/actions/upload-artifact) for supporting our automated tests.

感谢上述打包工具、环境管理工具和社区为安装与依赖分发提供支持，也感谢 GitHub Actions 组件的维护者帮助我们自动检出代码、配置 Python 和保存测试报告。

## Package credits · 软件包致谢名单

Our thanks extend to the contributors of every package listed below, including indirect dependencies and platform components. The lists reflect the recorded environments and overlap. Installed versions vary by platform and selected features.

我们也感谢下列每个软件包的贡献者，包括间接依赖和平台组件。两份记录有重叠，实际安装内容取决于平台和所选功能。

### Python · [Package records / 软件包记录](../dependency-licenses.json)

`ase` · `attrs` · `beautifulsoup4` · `certifi` · `charset-normalizer` · `contourpy` · `cycler` · `fonttools` · `idna` · `jsonschema`

`jsonschema-specifications` · `kiwisolver` · `lammps` · `matplotlib` · `numpy` · `ovito` · `packaging` · `pillow` · `pip` · `PyOpenGL`

`pyparsing` · `PySide6` · `PySide6_Addons` · `PySide6_Essentials` · `python-dateutil` · `referencing` · `requests` · `rpds-py` · `scipy` · `setuptools`

`shiboken6` · `soupsieve` · `traits` · `typing_extensions` · `tzdata` · `urllib3`

### Windows · [Optional materials environment / 可选材料环境](../materials-conda-provenance.json)

`_python_abi3_support` · `anyio` · `ase` · `asttokens` · `atomman` · `aws-c-auth` · `aws-c-cal` · `aws-c-common` · `aws-c-compression` · `aws-c-http`

`aws-c-io` · `aws-c-s3` · `aws-c-sdkutils` · `aws-checksums` · `bibtexparser` · `brotli` · `brotli-bin` · `bzip2` · `ca-certificates` · `cached-property`

`cached_property` · `cairo` · `cdcs` · `certifi` · `charset-normalizer` · `cloudpickle` · `colorama` · `comm` · `contourpy` · `cpython`

`cycler` · `cython` · `datamodeldict` · `dnspython` · `executing` · `font-ttf-dejavu-sans-mono` · `font-ttf-inconsolata` · `font-ttf-source-code-pro` · `font-ttf-ubuntu` · `fontconfig`

`fonts-conda-ecosystem` · `fonts-conda-forge` · `fonttools` · `freetype` · `fribidi` · `future` · `graphite2` · `h11` · `h5py` · `habanero`

`hdf5` · `httpcore2` · `httpx2` · `icu` · `idna` · `importlib-resources` · `importlib_resources` · `ipython` · `ipython_pygments_lexers` · `ipywidgets`

`jedi` · `joblib` · `jupyterlab_widgets` · `kiwisolver` · `krb5` · `lcms2` · `lerc` · `libaec` · `libblas` · `libbrotlicommon`

`libbrotlidec` · `libbrotlienc` · `libcblas` · `libcurl` · `libdeflate` · `libexpat` · `libffi` · `libfreetype` · `libfreetype6` · `libglib`

`libharfbuzz` · `libhwloc` · `libiconv` · `libintl` · `libjpeg-turbo` · `liblapack` · `liblzma` · `libpng` · `libpsl` · `libpython`

`libraqm` · `libsqlite` · `libssh2` · `libtiff` · `libwebp-base` · `libwinpthread` · `libxml2-16` · `libxml2` · `libxslt` · `libzlib`

`llvm-openmp` · `lxml` · `matplotlib-base` · `matplotlib-inline` · `mkl` · `monty` · `mpmath` · `munkres` · `narwhals` · `networkx`

`numericalunits` · `numpy` · `openjpeg` · `openssl` · `orjson` · `packaging` · `palettable` · `pandas` · `parso` · `pcre2`

`phonopy` · `pillow` · `pip` · `pixman` · `plotly` · `potentials` · `prompt-toolkit` · `psutil` · `pure_eval` · `pygments`

`pymatgen` · `pymatgen-core` · `pymongo` · `pyparsing` · `python` · `python-abi3` · `python-dateutil` · `python-gil` · `python-tzdata` · `python_abi`

`pyyaml` · `qhull` · `requests` · `ruamel.yaml` · `ruamel.yaml.clib` · `scipy` · `setuptools` · `spglib` · `stack_data` · `symfc`

`sympy` · `tabulate` · `tbb` · `tcm` · `tk` · `toolz` · `tqdm` · `traitlets` · `truststore` · `typing-extensions`

`typing_extensions` · `tzdata` · `ucrt` · `uncertainties` · `unicodedata2` · `unidecode` · `urllib3` · `vc` · `vc14_runtime` · `vcomp14`

`wcwidth` · `wheel` · `widgetsnbextension` · `xmltodict` · `yabadaba` · `yaml` · `zipp` · `zlib` · `zlib-ng` · `zstd`

## Sources and notices · 来源与声明

[Windows core](../requirements-core.lock.txt) · [LAMMPS](../requirements-lammps.lock.txt) · [macOS](../requirements-macos.txt) · [Materials lock](../materials-conda-win64.lock.txt) · [Resource origins / 资源来源](../resources.json)

Each project retains its own license and notices. 各项目保留各自的许可和声明。 [Third-party notices / 第三方声明](../THIRD-PARTY-NOTICES.txt) · [License files / 许可文件](../licenses/) · [License scope / 许可范围](../LICENSE-SCOPE.txt)
