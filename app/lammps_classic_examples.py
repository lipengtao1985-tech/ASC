"""Original, self-contained adaptations of the free classic LAMMPS example topics.

Source index: LAMMPS交流站, https://mp.weixin.qq.com/s/Gn3zW-9YduLFkGwbGV9N-A,
section 02 (free classic examples). Only topic names and numbering are taken from
that index; all builders and scripts here are original ASC implementations.
"""
from __future__ import annotations

import copy
import csv
import importlib.util
import itertools
import json
import math
import os
import shutil
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np

SOURCE_URL = "https://mp.weixin.qq.com/s/Gn3zW-9YduLFkGwbGV9N-A"
BASE = Path(__file__).resolve().parent
FCC = np.array([[0, 0, 0], [0, .5, .5], [.5, 0, .5], [.5, .5, 0]], float)
BCC = np.array([[0, 0, 0], [.5, .5, .5]], float)
DIAMOND = np.concatenate([FCC, FCC + .25])

# number, slug, title, kind, description
_ROWS = [
 (1,"cu_melting","Cu的熔化模拟","simulation","FCC Cu 从 300 K 加热到 2000 K，记录热力学量与轨迹。"),
 (2,"hexa_core_shell","六面体核壳结构建模","model","Ni 内核与 Cu 外壳组成的长方体核壳颗粒。"),
 (3,"spherical_shell","球壳结构建模","model","删除内外球之间以外的原子，生成空心 Cu 球壳。"),
 (4,"capsule","胶囊粒子建模","model","圆柱体加两个半球端盖组成的实心胶囊颗粒。"),
 (5,"nanotube","纳米管道建模","model","由石墨烯卷曲而成、沿管轴周期的单壁碳纳米管。"),
 (6,"hea","高熵合金建模","model","CoCrFeMnNi 五元高熵合金，按概率随机占据 FCC 晶格。"),
 (7,"graphene_tension","石墨烯单轴拉伸","simulation","单层石墨烯沿 X 方向施加均匀拉伸应变。"),
 (8,"hea_tension","高熵合金拉伸过程","simulation","CoCrFeMnNi 高熵合金单轴拉伸并输出应力。"),
 (9,"laminate","复合材料/层合结构建模","model","沿 Z 交替堆叠的 Cu/Ni/Al 多层共格层合结构。"),
 (10,"cuni_melting","CuNi合金熔化模拟","simulation","CuNi 固溶体升温熔化模拟。"),
 (11,"porous","lammps多孔结构","model","在周期 Cu 晶体中挖去多个互不重叠的球形孔洞。"),
 (12,"nizr_melt_solidify","NiZr合金熔化及凝固模拟","simulation","NiZr 合金先加热熔化，再均匀冷却。"),
 (13,"capsule_core_shell","胶囊核壳结构建模及OVITO渲染","model","Ni/Cu 胶囊核壳结构，并生成 OVITO 渲染脚本与图像。"),
 (14,"rdf","lammps输出RDF（径向分布函数）","simulation","Cu 分子动力学轨迹中统计径向分布函数。"),
 (15,"msd","lammps输出MSD（均方根位移）","simulation","Cu 原子均方位移随时间的变化。"),
 (16,"hea_melting","高熵合金熔炼过程","simulation","高熵合金升温、高温保温并输出各元素计数。"),
 (17,"atom_count","lammps统计原子个数","simulation","按元素和空间区域动态统计原子数量。"),
 (18,"funnel_flow","lammps实现漏斗流体流动","simulation","Ar 流体在外力驱动下通过锥形漏斗。"),
 (19,"deposition","lammps原子沉积实例教程","simulation","向固定底部的 Cu 基底逐个沉积 Cu 原子。"),
 (20,"crack_2d","lammps二维维度模拟裂纹扩散","simulation","二维三角晶格中的预制裂纹及拉伸加载。"),
 (21,"load_balance","lammps动态负载均衡","simulation","非均匀分布的原子体系使用递归坐标二分动态负载均衡。"),
 (22,"ovito_stress","OVITO绘制原子应力云图","analysis","读取 LAMMPS 原子应力，导出应力 CSV 与云图。"),
 (23,"ovito_displacement","OVITO绘制位移云图及矢量图","analysis","计算相对初始帧的位移，导出位移和矢量数据。"),
 (24,"ovito_tracks","OVITO绘制原子运动轨迹线","analysis","按原子编号追踪多帧非包裹坐标，导出轨迹线。"),
 (25,"ovito_rdf","OVITO输出RDF曲线","analysis","用 OVITO 计算多帧径向分布函数并导出曲线。"),
 (26,"temperature_map","lammps绘制温度云图","simulation","两端不同温度的 Cu 体系，按空间网格统计局部温度。"),
 (27,"ovito_origin","OVITO导出云图数据-origin绘制精美云图","analysis","导出可直接导入 Origin 的 XYZ 网格数据与矩阵。"),
 (28,"graphene_impact","金刚石撞击单/双层石墨烯","simulation","金刚石颗粒撞击单层或双层石墨烯。"),
 (29,"indentation","纳米压痕模拟","simulation","球形虚拟压头压入 Cu 薄膜，记录压痕力。"),
 (30,"python_nano","用python实现纳米材料建模","model","Python 构建基底上的圆柱纳米柱与球形纳米颗粒组合。"),
 (31,"random_particles","用python实现纳米颗粒的随机分布","model","在周期基体中嵌入随机位置、随机取向且互不重叠的纳米颗粒。"),
 (32,"stacking_fault","ATOMSK建模-Stacking Fault","model","FCC (111) 内禀层错；可用时调用 Atomsk 平移上半晶体。"),
 (33,"drilling_milling","钻削铣削模拟","simulation","圆柱刀具旋转并进给，对 Cu 工件进行钻削或铣削。"),
 (34,"exact_hea","精确原子比高熵合金建模","model","按指定原子比精确分配元素数量的高熵合金。"),
 (35,"bcc_edge_void","BCC刃位错与孔洞作用","model","BCC Fe 刃位错对及其滑移面前方的球形孔洞。"),
 (36,"ultrasonic_upsetting","超声振动镦粗模拟","simulation","上下压板压缩 Cu 柱，上压板叠加超声振动。"),
 (37,"directional_solidification","凝固and定向凝固","simulation","沿 Z 设置温度梯度，从底部向顶部依次冷却。"),
 (39,"dislocation_twin","位错与共格孪晶相互作用","model","FCC Cu 共格孪晶及孪晶层内的刃位错。"),
 (41,"evaporation","金属挥发模拟","simulation","高温加热 Cu 表面，统计并移除逸出到上方真空的原子。"),
]
DUPLICATES = {38: 29, 40: 28}
RELATED = {
 5:"nanotube", 6:"alloy", 7:"graphene", 9:"bilayer", 11:"void",
 20:"crack", 32:"io_atomsk_stacking", 34:"alloy", 35:"edge", 39:"official_twin",
}
CATEGORY_NAMES = {"model":"LAMMPS经典 · 结构建模","simulation":"LAMMPS经典 · 模拟与统计","analysis":"LAMMPS经典 · OVITO后处理"}

CATALOG = []
for _n, _slug, _title, _kind, _desc in _ROWS:
    CATALOG.append(dict(number=_n, id="lc_" + _slug, slug=_slug, title=_title, kind=_kind,
                        description=_desc, source_numbers=[_n] + [d for d, o in DUPLICATES.items() if o == _n],
                        related_model=RELATED.get(_n)))
BY_ID = {c["id"]: c for c in CATALOG}
ALIASES = {}
for _c in CATALOG:
    for _n in _c["source_numbers"]:
        ALIASES[f"lc_{_n:02d}"] = _c["id"]


def resolve(example_id):
    load_advanced()
    return ALIASES.get(example_id, example_id)


def is_classic(example_id):
    return resolve(example_id) in BY_ID


def _f(key, label, default, kind="float", minimum=.001, maximum=10000, choices=None):
    return dict(key=key, label=label, default=default, kind=kind, min=minimum, max=maximum, choices=choices)


def fields_for(c):
    s = c["slug"]
    fs = [_f("size_scale", "尺寸比例", 1.0, minimum=.75, maximum=1.5),
          _f("random_seed", "随机种子", 12345, "int", 1, 900000000)]
    if s == "exact_hea":
        fs += [_f("elements", "元素（空格分隔）", "Co Cr Fe Mn Ni", "text"),
               _f("ratios", "原子比（空格分隔）", "2 1 1 1 1", "text")]
    if s == "random_particles":
        fs.append(_f("particle_count", "纳米颗粒数量", 4, "int", 1, 8))
    if s == "graphene_impact":
        fs.append(_f("layers", "石墨烯层数", "单层", "choice", choices=["单层", "双层"]))
    if s == "drilling_milling":
        fs.append(_f("machining", "加工方式", "钻削", "choice", choices=["钻削", "铣削"]))
    if c["kind"] != "model" or s == "capsule_core_shell":
        fs += [_f("run_steps", "每个模拟阶段的步数", 40, "int", 10, 100000),
               _f("execution", "运行方式", "自动", "choice", choices=["自动", "仅生成输入", "必须运行"]),
               _f("potential", "势函数", "优先专用势", "choice", choices=["优先专用势", "通用LJ"])]
    return fs


def load_advanced():
    if "lammps_advanced_examples" not in sys.modules:
        import lammps_advanced_examples  # noqa: F401


def register(models, seed=None, orientation=None, expand=None, stage=None, field=None, model=None):
    load_advanced()
    existing = {m["id"] for m in models}
    for c in CATALOG:
        if c["id"] in existing:
            raise ValueError("重复的经典案例编号：" + c["id"])
        nums = "、".join(str(n) for n in c["source_numbers"])
        summary = c["description"] + f" 对应免费经典案例第 {nums} 条。"
        if c.get("collection") == 2:
            summary = c["description"] + f" 对应第二篇免费进阶案例第 {nums} 条。"
        else:
            from lammps_advanced_examples import INDEX
            for item in INDEX:
                if item["mapped"] and item["id"] == c["id"]:
                    summary += f" 同时对应第二篇免费进阶案例第 {item['number']} 条：{item['title']}。"
        if c["related_model"]:
            summary += " 相关已有模型：" + c["related_model"] + "。"
        caution = "原创教学示例。默认短步数仅用于验证流程，不代表达到熔化、凝固或断裂等物理平衡；研究计算请使用经过验证的势函数并延长模拟。"
        st = dict(key="classic_build", title="构建经典案例并生成输出",
                  description=c["description"] + " 执行后一次性完成结构检查和导出；重新执行会保留之前的结果目录。",
                  fields=fields_for(c), source="mode_create.html", source_url=c.get("source_url", SOURCE_URL))
        models.append(dict(id=c["id"], title=(f"【LAMMPS进阶 {c['number']:02d}】" if c.get("collection") == 2 else f"【LAMMPS经典 {c['number']:02d}】") + c["title"],
                           category=CATEGORY_NAMES[c["kind"]], summary=summary, caution=caution,
                           steps=[st], execution_mode="lammps_classic",
                           preferred_engine="ASC", source_url=c.get("source_url", SOURCE_URL)))


def defaults(example_id):
    c = BY_ID[resolve(example_id)]
    return {f["key"]: f["default"] for f in fields_for(c)}


def validate_params(c, params=None):
    p = defaults(c["id"])
    if params:
        unknown = set(params) - set(p)
        if unknown:
            raise ValueError("未知参数：" + ", ".join(sorted(unknown)))
        p.update(params)
    for f in fields_for(c):
        v = p[f["key"]]
        if f["kind"] in ("int", "float"):
            if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or not f["min"] <= v <= f["max"]:
                raise ValueError(f"{f['label']} 超出范围：{v!r}")
            if f["kind"] == "int" and int(v) != v:
                raise ValueError(f["label"] + " 必须是整数")
        elif not isinstance(v, str) or not v.strip() or any(ch in v for ch in "\r\n\x00"):
            raise ValueError("请填写 " + f["label"])
        elif f["choices"] and v not in f["choices"]:
            raise ValueError("不支持的 " + f["label"])
    return p


class Structure:
    def __init__(self, pos, species, box, pbc=(True, True, True), groups=None, meta=None):
        self.pos = np.asarray(pos, dtype=float).reshape(-1, 3).copy()
        n = len(self.pos)
        self.sp = np.array([species] * n if isinstance(species, str) else species, dtype="U2")
        self.box = np.asarray(box, dtype=float).copy()
        self.pbc = tuple(bool(x) for x in pbc)
        self.groups = np.array(["matrix"] * n if groups is None else groups, dtype="U16")
        self.meta = dict(meta or {})

    def subset(self, mask):
        self.pos, self.sp, self.groups = self.pos[mask], self.sp[mask], self.groups[mask]
        return self


def lattice(n=(4, 4, 4), a=3.615, kind="fcc"):
    basis = {"fcc": FCC, "bcc": BCC, "diamond": DIAMOND}[kind]
    cells = np.array(list(itertools.product(*[range(int(k)) for k in n])), dtype=float)
    return ((cells[:, None, :] + basis[None, :, :]) * a).reshape(-1, 3), np.array(n, float) * a


def bulk(element="Cu", n=(4, 4, 4), a=3.615, kind="fcc"):
    p, b = lattice(n, a, kind)
    return Structure(p, element, b)


def centered(extent, a=3.615, kind="fcc"):
    n = [int(math.ceil(e / a)) + 2 for e in extent]
    p, b = lattice(n, a, kind)
    return p - b / 2 + np.array([.137, .219, .311])


def isolated(p, sp, vacuum=8.0, groups=None, meta=None):
    p = np.asarray(p, float)
    if not len(p):
        raise ValueError("生成的结构没有原子")
    lo, hi = p.min(0), p.max(0)
    return Structure(p - lo + vacuum, sp, hi - lo + 2 * vacuum, (False, False, False), groups, meta)


def exact_assign(n, elements, ratios, rng):
    ratios = np.asarray(ratios, float)
    raw = n * ratios / ratios.sum()
    counts = np.floor(raw).astype(int)
    order = np.argsort(-(raw - counts), kind="stable")
    counts[order[:n - int(counts.sum())]] += 1
    out = np.concatenate([np.repeat(e, k) for e, k in zip(elements, counts)])
    rng.shuffle(out)
    return out.astype("U2")


def graphene(nx=6, ny=4, layers=1):
    bond = 1.42
    ax, ay = math.sqrt(3) * bond, 3 * bond
    basis = np.array([[0, 0], [0, bond], [ax / 2, 1.5 * bond], [ax / 2, 2.5 * bond]])
    pts, groups = [], []
    for layer in range(layers):
        for i, j in itertools.product(range(nx), range(ny)):
            q = basis + [i * ax, j * ay]
            if layer % 2:
                q = q + [0, bond]
            q[:, 0] %= nx * ax
            q[:, 1] %= ny * ay
            for x, y in q:
                pts.append([x, y, 12.0 + layer * 3.35])
                groups.append("graphene")
    return Structure(pts, "C", [nx * ax, ny * ay, 48.0], (True, True, False), groups)


_ORIENTED_CACHE = {}


def oriented_unit(kind):
    if kind in _ORIENTED_CACHE:
        p, L = _ORIENTED_CACHE[kind]
        return p.copy(), L.copy()
    if kind == "fcc":
        dirs = [[1, -1, 0], [1, 1, -2], [1, 1, 1]]
        L = np.array([math.sqrt(2) / 2, math.sqrt(6), math.sqrt(3)])
        basis = FCC
    else:
        dirs = [[1, 1, 1], [1, -1, 0], [1, 1, -2]]
        L = np.array([math.sqrt(3) / 2, math.sqrt(2), math.sqrt(6)])
        basis = BCC
    R = np.array([np.asarray(d, float) / np.linalg.norm(d) for d in dirs])
    cells = np.array(list(itertools.product(range(-7, 8), repeat=3)), float)
    q = (cells[:, None, :] + basis[None, :, :]).reshape(-1, 3) @ R.T
    q = q[np.all((q >= -1e-7) & (q < L - 1e-7), axis=1)]
    q[np.abs(q) < 1e-7] = 0
    _ORIENTED_CACHE[kind] = (q.copy(), L.copy())
    return q, L


def oriented(kind="fcc", n=(4, 2, 3), a=3.615, element="Cu"):
    q, L = oriented_unit(kind)
    cells = np.array(list(itertools.product(*[range(int(k)) for k in n])), float)
    p = ((cells[:, None, :] * L + q[None, :, :]) * a).reshape(-1, 3)
    return Structure(p, element, L * np.array(n) * a)


def elastic_edge(pos, center, b, nu=.3, sign=1):
    x = pos[:, 0] - center[0]
    y = pos[:, 1] - center[1]
    r2 = x * x + y * y
    core = r2 < 1e-10
    x = np.where(core, 1e-5, x)
    r2 = np.where(core, 1e-10, r2)
    theta = np.arctan2(y, x)
    ux = b / (2 * np.pi) * (theta + x * y / (2 * (1 - nu) * r2))
    uy = -b / (2 * np.pi) * ((1 - 2 * nu) / (4 * (1 - nu)) * np.log(r2) + (x * x - y * y) / (4 * (1 - nu) * r2))
    out = np.zeros_like(pos)
    out[:, 0], out[:, 1] = sign * ux, sign * uy
    return out


def slab(element="Cu", n=(5, 5, 3), a=3.615, top=22.0, bottom=3.0):
    s = bulk(element, n, a)
    s.pos[:, 2] += bottom
    s.box[2] = s.box[2] + bottom + top
    s.pbc = (True, True, False)
    return s


def merge(a, pos, species, group):
    pos = np.asarray(pos, float)
    sp = np.array([species] * len(pos) if isinstance(species, str) else species, dtype="U2")
    a.pos = np.concatenate([a.pos, pos])
    a.sp = np.concatenate([a.sp, sp])
    a.groups = np.concatenate([a.groups, np.array([group] * len(pos), dtype="U16")])
    return a


def periodic_delta(d, box, pbc=(True, True, True)):
    d = np.array(d, dtype=float, copy=True)
    for k in range(3):
        if pbc[k]:
            d[..., k] -= np.round(d[..., k] / box[k]) * box[k]
    return d


def build_structure(c, p):
    sname = c["slug"]
    k = float(p["size_scale"])
    rng = np.random.default_rng(int(p["random_seed"]))

    def r(n, minimum=2):
        return max(minimum, int(round(n * k)))

    hea = ["Co", "Cr", "Fe", "Mn", "Ni"]
    if sname == "hexa_core_shell":
        n = [r(6), r(5), r(5)]
        s = bulk("Cu", n)
        center = (s.pos.min(0) + s.pos.max(0)) / 2
        half = (s.pos.max(0) - s.pos.min(0)) / 2
        core = np.all(np.abs(s.pos - center) <= half * .5 + 1e-8, axis=1)
        s.sp[core] = "Ni"
        return isolated(s.pos, s.sp, groups=np.where(core, "core", "shell"))
    if sname == "spherical_shell":
        outer, inner = 10.0 * k, 6.5 * k
        q = centered([2 * outer] * 3)
        rad = np.linalg.norm(q, axis=1)
        return isolated(q[(rad <= outer) & (rad >= inner)], "Cu", meta=dict(inner_radius=inner, outer_radius=outer))
    if sname in ("capsule", "capsule_core_shell"):
        radius, half = 7.0 * k, 6.0 * k
        q = centered([2 * radius, 2 * radius, 2 * (radius + half)])
        dz = np.maximum(np.abs(q[:, 2]) - half, 0)
        d = np.sqrt(q[:, 0] ** 2 + q[:, 1] ** 2 + dz ** 2)
        q, d = q[d <= radius], d[d <= radius]
        sp = np.full(len(q), "Cu", dtype="U2")
        groups = np.full(len(q), "matrix", dtype="U16")
        if sname == "capsule_core_shell":
            core = d <= radius - 3.0 * k
            sp[core] = "Ni"
            groups = np.where(core, "core", "shell")
        return isolated(q, sp, groups=groups, meta=dict(radius=radius, cylinder_length=2 * half))
    if sname == "nanotube":
        g = graphene(r(6), r(4))
        circ = g.box[0]
        radius = circ / (2 * np.pi)
        angle = 2 * np.pi * g.pos[:, 0] / circ
        center = radius + 8
        pos = np.column_stack([center + radius * np.cos(angle), center + radius * np.sin(angle), g.pos[:, 1]])
        return Structure(pos, "C", [2 * center, 2 * center, g.box[1]], (False, False, True),
                         meta=dict(radius=radius))
    if sname in ("hea", "hea_tension", "hea_melting"):
        s = bulk("Cu", (r(4),) * 3, 3.60)
        s.sp = rng.choice(hea, size=len(s.pos), p=[.2] * 5).astype("U2")
        return s
    if sname == "exact_hea":
        elements = p["elements"].split()
        from model_recipes import ELEMENTS
        if len(elements) < 2 or len(set(elements)) != len(elements) or any(e not in ELEMENTS for e in elements):
            raise ValueError("请填写至少两种不重复的有效元素")
        try:
            ratios = [float(x) for x in p["ratios"].split()]
        except ValueError:
            raise ValueError("原子比必须是数字") from None
        if len(ratios) != len(elements) or any(not math.isfinite(x) or x <= 0 for x in ratios):
            raise ValueError("原子比数量须与元素数量一致，且均为正数")
        s = bulk("Cu", (r(5),) * 3, 3.60)
        s.sp = exact_assign(len(s.pos), elements, ratios, rng)
        s.meta["requested_ratios"] = dict(zip(elements, ratios))
        return s
    if sname == "laminate":
        s = bulk("Cu", (r(4), r(4), r(8)), 3.60)
        layer = np.minimum((s.pos[:, 2] / (2 * 3.60)).astype(int), 100)
        sequence = ["Cu", "Ni", "Al", "Ni"]
        s.sp = np.array([sequence[int(i) % 4] for i in layer], dtype="U2")
        s.meta["layer_thickness_A"] = 7.2
        return s
    if sname == "porous":
        s = bulk("Cu", (r(7), r(7), r(4)))
        centers = np.array([[.25, .25, .5], [.75, .25, .5], [.25, .75, .5], [.75, .75, .5]]) * s.box
        radius = min(s.box[0], s.box[1]) * .14
        remove = np.zeros(len(s.pos), bool)
        for center in centers:
            remove |= np.linalg.norm(periodic_delta(s.pos - center, s.box), axis=1) < radius
        initial = len(s.pos)
        s.subset(~remove)
        s.meta.update(initial_atoms=initial, removed_atoms=int(remove.sum()), pore_radius=float(radius))
        return s
    if sname == "python_nano":
        base = bulk("Cu", (r(7), r(7), 2))
        cx, cy = base.box[0] / 2, base.box[1] / 2
        a = 3.615
        pillar, _ = lattice((r(7), r(7), r(3)), a)
        pillar[:, 2] += base.box[2]
        pillar = pillar[(pillar[:, 0] - cx * .65) ** 2 + (pillar[:, 1] - cy) ** 2 <= (5.0 * k) ** 2]
        base.groups[:] = "substrate"
        merge(base, pillar, "Cu", "pillar")
        q = centered([10 * k] * 3, 3.52)
        q = q[np.linalg.norm(q, axis=1) <= 5.0 * k]
        q += [cx * 1.45, cy, base.box[2] + 5.0 * k + 1.0]
        # Remove pillar atoms that would overlap the second particle, then substrate atoms too close.
        for_remove = np.zeros(len(base.pos), bool)
        for i in range(0, len(base.pos), 256):
            dd = np.linalg.norm(base.pos[i:i+256, None, :] - q[None, :, :], axis=2)
            for_remove[i:i+256] = np.any(dd < 2.0, axis=1)
        base.subset(~for_remove)
        merge(base, q, "Ni", "particle")
        base.box[2] = base.pos[:, 2].max() + 8
        base.pbc = (True, True, False)
        return base
    if sname == "random_particles":
        count = int(p["particle_count"])
        n = r(10) if count <= 4 else r(12)
        s = bulk("Cu", (n, n, n))
        radius = 4.6 * k
        centers = []
        for _ in range(5000):
            center = rng.uniform(0, s.box)
            if all(np.linalg.norm(periodic_delta(center - old, s.box)) >= 2 * radius + 3.0 for old in centers):
                centers.append(center)
                if len(centers) == count:
                    break
        if len(centers) != count:
            raise ValueError("无法放置指定数量的纳米颗粒，请增大尺寸或减少数量")
        for idx, center in enumerate(centers):
            d = periodic_delta(s.pos - center, s.box)
            inside = np.linalg.norm(d, axis=1) <= radius
            s.sp[inside] = "Ni"
            s.groups[inside] = f"particle_{idx+1}"
            # Rotate the embedded particle while retaining the surrounding matrix.
            angle = float(rng.uniform(0, 2 * np.pi))
            rot = np.array([[math.cos(angle), -math.sin(angle), 0],
                            [math.sin(angle), math.cos(angle), 0], [0, 0, 1.]])
            q = centered([2 * radius] * 3, 3.52)
            q = q[np.linalg.norm(q, axis=1) <= radius - .8] @ rot.T
            candidate = (q + center) % s.box
            outside = s.pos[~inside]
            keep = np.ones(len(candidate), bool)
            for j in range(0, len(candidate), 64):
                dd = periodic_delta(candidate[j:j+64, None, :] - outside[None, :, :], s.box)
                keep[j:j+64] = np.all(np.linalg.norm(dd, axis=2) >= 1.9, axis=1)
            candidate = candidate[keep]
            remaining = ~inside
            s.subset(remaining)
            merge(s, candidate, "Ni", f"particle_{idx+1}")
        s.meta["particle_centers"] = [x.tolist() for x in centers]
        return s
    if sname == "stacking_fault":
        a = 3.615
        s = oriented("fcc", (r(6), r(2), r(3)), a)
        layers = np.unique(np.round(s.pos[:, 2], 6))
        mid = len(layers) // 2
        cut = float((layers[mid - 1] + layers[mid]) / 2)
        # a/6[11-2] partial displacement along Y.
        shift = a / math.sqrt(6)
        s.meta.update(cut_z=cut, shift_y=shift)
        s.pos[s.pos[:, 2] > cut, 1] += shift
        s.pos[:, 1] %= s.box[1]
        # Free surfaces normal to the fault avoid a second, artificial periodic fault.
        s.pos[:, 2] += 4.0
        s.box[2] += 8.0
        s.meta["cut_z"] = cut + 4.0
        s.pbc = (True, True, False)
        return s
    if sname == "bcc_edge_void":
        a = 2.866
        s = oriented("bcc", (r(12), r(5), 2), a, "Fe")
        b = a * math.sqrt(3) / 2
        c1 = (s.box[0] * .30 + .113, s.box[1] * .5 + .071)
        c2 = (s.box[0] * .78 + .137, s.box[1] * .5 + .071)
        disp = elastic_edge(s.pos, c1, b, .3, 1) + elastic_edge(s.pos, c2, b, .3, -1)
        s.pos += disp
        s.pos %= s.box
        void = np.array([s.box[0] * .53, s.box[1] * .5, s.box[2] * .5])
        radius = 3.5 * k
        # Use a cylindrical void through the thin Z direction.
        d = periodic_delta(s.pos - void, s.box)
        remove = np.linalg.norm(d[:, :2], axis=1) < radius
        s.subset(~remove)
        s.meta.update(burgers_vector=b, dislocations=[list(c1), list(c2)], void_center=void.tolist(),
                      void_radius=radius, void_shape="cylindrical through Z", removed_atoms=int(remove.sum()))
        return s
    if sname == "dislocation_twin":
        a = 3.615
        s = oriented("fcc", (r(10), r(2), 6), a)
        dz = a / math.sqrt(3)
        idx = np.rint(s.pos[:, 2] / dz).astype(int)
        # Mirror the stacking across two coherent twin boundaries.
        total = int(idx.max()) + 1
        first, second = total // 3, 2 * total // 3
        # Build each layer from the three FCC stacking positions.
        layer_templates = []
        for j in range(3):
            layer_templates.append(s.pos[idx == j, :2].copy())
        seq = []
        for j in range(total):
            if j <= first:
                v = j
            elif j <= second:
                v = 2 * first - j
            else:
                v = 2 * first - second + (j - second)
            seq.append(v % 3)
        newpos = []
        for j, v in enumerate(seq):
            xy = layer_templates[v]
            newpos.append(np.column_stack([xy, np.full(len(xy), j * dz)]))
        pos = np.concatenate(newpos)
        s = Structure(pos, "Cu", s.box)
        # Edge dislocation in the XY projection: rotate so that glide is horizontal.
        # Apply displacement in the X-Z plane (X = [1-10], Z = [111]).
        b = a / math.sqrt(2)
        center = (s.box[0] * .35 + .113, (first + second) / 2 * dz + .071)
        local = s.pos[:, [0, 2, 1]].copy()
        c2 = (s.box[0] * .72 + .137, center[1])
        disp = elastic_edge(local, center, b, .34, 1) + elastic_edge(local, c2, b, .34, -1)
        s.pos[:, 0] += disp[:, 0]
        s.pos[:, 2] += disp[:, 1]
        s.pos %= s.box
        s.meta.update(burgers_vector=b, twin_boundaries_z=[first * dz, second * dz],
                      stacking_sequence="".join("ABC"[v] for v in seq),
                      dislocations=[list(center), list(c2)])
        return s

    # Simulation and analysis structures.
    if sname in ("graphene_tension",):
        g = graphene(r(6), r(4))
        g.pbc = (True, True, True)
        return g
    if sname == "graphene_impact":
        layers = 2 if p["layers"] == "双层" else 1
        g = graphene(r(7), r(4), layers)
        q = centered([8 * k] * 3, 3.567, "diamond")
        q = q[np.linalg.norm(q, axis=1) <= 4.0 * k]
        q[:, 0] += g.box[0] / 2
        q[:, 1] += g.box[1] / 2
        q[:, 2] += g.pos[:, 2].max() + 3.2 - q[:, 2].min()
        merge(g, q, "C", "projectile")
        g.box[2] = max(g.box[2], g.pos[:, 2].max() + 12)
        return g
    if sname == "cuni_melting":
        s = bulk("Cu", (r(4),) * 3, 3.57)
        s.sp = exact_assign(len(s.pos), ["Cu", "Ni"], [1, 1], rng)
        return s
    if sname == "nizr_melt_solidify":
        s = bulk("Ni", (r(4),) * 3, 3.95)
        s.sp = exact_assign(len(s.pos), ["Ni", "Zr"], [1, 1], rng)
        return s
    if sname == "funnel_flow":
        # Funnel axis is Z; wide at the top and narrow at the bottom.
        box = np.array([36., 36., 44.]) * [k, k, 1]
        cx, cy = box[0] / 2, box[1] / 2
        p0, _ = lattice((12, 12, 8), 3.8)
        p0[:, 0] += cx - p0[:, 0].max() / 2
        p0[:, 1] += cy - p0[:, 1].max() / 2
        p0[:, 2] += 20
        zlo, zhi = 10., 38.
        rlo, rhi = 3.5 * k, 15.0 * k
        rad = rlo + (rhi - rlo) * (p0[:, 2] - zlo) / (zhi - zlo)
        mask = (p0[:, 2] <= 36) & (np.hypot(p0[:, 0] - cx, p0[:, 1] - cy) < rad - 2.0)
        return Structure(p0[mask], "Ar", box, (False, False, False),
                         meta=dict(zlo=zlo, zhi=zhi, rlo=rlo, rhi=rhi))
    if sname in ("deposition", "indentation", "drilling_milling", "evaporation"):
        s = slab("Cu", (r(5), r(5), 3), top=24)
        s.groups[s.pos[:, 2] < 3.0 + 1.81] = "fixed"
        s.meta["surface_z"] = float(s.pos[:, 2].max())
        if sname == "drilling_milling":
            radius = 3.5 * k
            q = centered([2 * radius, 2 * radius, 9], 3.52)
            q = q[(np.hypot(q[:, 0], q[:, 1]) <= radius) & (np.abs(q[:, 2]) <= 4)]
            q[:, 0] += s.box[0] / 2
            q[:, 1] += s.box[1] / 2
            q[:, 2] += s.meta["surface_z"] + 2.5 - q[:, 2].min()
            merge(s, q, "Ni", "tool")
        return s
    if sname == "ultrasonic_upsetting":
        radius, height = 6.0 * k, 18.0 * k
        q = centered([2 * radius, 2 * radius, height])
        q = q[(np.hypot(q[:, 0], q[:, 1]) <= radius) & (np.abs(q[:, 2]) <= height / 2)]
        return isolated(q, "Cu", vacuum=6)
    if sname == "crack_2d":
        # Triangular lattice, periodic in X and Y.
        d = 2.556
        nx, ny = r(12), r(12)
        ny += ny % 2
        pts = []
        for j in range(ny):
            for i in range(nx):
                pts.append([(i + .5 * (j % 2)) * d, j * d * math.sqrt(3) / 2, 0.])
        pos = np.array(pts)
        box = np.array([nx * d, ny * d * math.sqrt(3) / 2, 2.0])
        crack = (pos[:, 0] > box[0] * .25) & (pos[:, 0] < box[0] * .65) & (np.abs(pos[:, 1] - box[1] * .5) < d * .65)
        s = Structure(pos[~crack], "Cu", box, (True, True, True),
                      meta=dict(dimension=2, removed_atoms=int(crack.sum())))
        return s
    if sname == "load_balance":
        s = bulk("Cu", (r(4),) * 3)
        s.box = s.box * [2.0, 1.0, 1.0]
        return s
    if sname == "directional_solidification":
        return bulk("Cu", (r(3), r(3), r(8)))
    return bulk("Cu", (r(4),) * 3)

MASSES = dict(H=1.008, He=4.0026, C=12.011, N=14.007, O=15.999, Na=22.990, Cl=35.45, Al=26.982,
              Si=28.085, Ar=39.948, Ti=47.867, Cr=51.996, Mn=54.938, Fe=55.845, Co=58.933,
              Ni=58.693, Cu=63.546, Zr=91.224, Ag=107.868, Ba=137.327, Au=196.967)
NN = dict(H=2.4, He=2.8, C=1.42, N=3.0, O=2.8, Na=3.2, Al=2.86, Si=2.35, Ar=3.8,
          Ti=2.9, Cr=2.55, Mn=2.6, Fe=2.48, Co=2.50, Ni=2.49, Cu=2.556, Zr=3.18,
          Ag=2.89, Ba=4.0, Au=2.88)


def fmt(x):
    return f"{float(x):.8g}"


def write_text(path, text):
    Path(path).write_text(text, encoding="utf-8", newline="\n")


def write_json(path, data):
    write_text(path, json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n")


def write_csv(path, header, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def find_lammps(engine=None):
    """Locate LAMMPS without machine-specific paths."""
    roots = []
    if os.environ.get("ASC_LAMMPS_RUNTIME"):
        roots.append(Path(os.environ["ASC_LAMMPS_RUNTIME"]))
    roots.append(BASE / "lammps-runtime")
    engines = [engine]
    try:
        from paths import ENGINE
        engines.append(ENGINE)
    except Exception:
        pass
    for e in engines:
        if e:
            ep = Path(e)
            roots.append(ep.parent.parent / "app" / "lammps-runtime")
    exe_names = ["lmp.exe", "lmp_serial.exe", "lammps.exe"] if os.name == "nt" else ["lmp", "lmp_serial", "lammps"]
    for root in roots:
        for sub in ("bin", "lammps", ""):
            for name in exe_names:
                p = root / sub / name
                if p.is_file():
                    pot = root / "lammps" / "share" / "lammps" / "potentials"
                    return dict(exe=str(p), potentials=str(pot) if pot.is_dir() else None,
                                python_runtime=str(root) if (root / "lammps" / "__init__.py").is_file() else None)
    for name in exe_names:
        p = shutil.which(name)
        if p:
            candidates = [Path(p).parent.parent / "share" / "lammps" / "potentials"]
            if os.environ.get("LAMMPS_POTENTIALS"):
                candidates.insert(0, Path(os.environ["LAMMPS_POTENTIALS"]))
            pot = next((str(x) for x in candidates if x.is_dir()), None)
            return dict(exe=p, potentials=pot)
    return None


def run_process(args, cwd, log, timeout=180, env=None):
    e = dict(os.environ if env is None else env)
    e.setdefault("OMP_NUM_THREADS", "2")
    e["PYTHONIOENCODING"] = "utf-8"
    e["PYTHONUTF8"] = "1"
    try:
        p = subprocess.run([str(a) for a in args], cwd=str(cwd), capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=timeout, env=e,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except subprocess.TimeoutExpired as ex:
        write_text(log, f"Timed out after {timeout} seconds\n")
        raise ValueError(f"运行超时：{Path(str(args[0])).name}") from ex
    output = (p.stdout or "") + (p.stderr or "")
    write_text(log, output)
    if p.returncode:
        lines = [ln for ln in output.splitlines() if "ERROR" in ln or "Error" in ln or "error" in ln]
        detail = "\n".join(lines[-5:]) or output[-1500:]
        raise ValueError(f"运行失败（{Path(str(args[0])).name}，退出码 {p.returncode}）：{detail}")
    return output


def type_mapping(s):
    """Types distinguish components only when the simulation needs separate groups."""
    split = set(s.meta.get("split_groups", []))
    keys, types = [], []
    for el, g in zip(s.sp, s.groups):
        key = (str(el), str(g) if str(g) in split else "")
        if key not in keys:
            keys.append(key)
        types.append(keys.index(key) + 1)
    for extra in s.meta.get("extra_types", []):
        key = tuple(extra)
        if key not in keys:
            keys.append(key)
    return keys, np.asarray(types, int)


def normalize(s):
    if not len(s.pos) or not np.isfinite(s.pos).all():
        raise ValueError("结构为空或坐标无效")
    for k in range(3):
        if s.pbc[k]:
            s.pos[:, k] %= s.box[k]
            s.pos[np.isclose(s.pos[:, k], s.box[k]), k] = 0
    if np.any(s.pos < -1e-7) or np.any(s.pos > s.box + 1e-7):
        raise ValueError("原子超出模拟盒")
    return s


def minimum_distance(s):
    n = len(s.pos)
    best = float("inf")
    try:
        from scipy.spatial import cKDTree
    except ImportError:
        cKDTree = None
    if cKDTree is not None and n > 1:
        # Replicate periodic images only for atoms near boundaries.
        shifts = []
        for k in range(3):
            shifts.append([-1, 0, 1] if s.pbc[k] else [0])
        images, owners = [], []
        cutoff = 3.0
        for sh in itertools.product(*shifts):
            sh = np.array(sh)
            mask = np.ones(n, bool)
            for k in range(3):
                if sh[k] == -1:
                    mask &= s.pos[:, k] > s.box[k] - cutoff
                elif sh[k] == 1:
                    mask &= s.pos[:, k] < cutoff
            if np.any(mask):
                images.append(s.pos[mask] + sh * s.box)
                owners.append(np.flatnonzero(mask))
        allp = np.concatenate(images)
        tree = cKDTree(allp)
        owners = np.concatenate(owners)
        pairs = tree.query_ball_point(s.pos, cutoff)
        for i, js in enumerate(pairs):
            if js:
                jj = np.asarray(js)
                jj = jj[owners[jj] != i]
                if len(jj):
                    best = min(best, float(np.linalg.norm(allp[jj] - s.pos[i], axis=1).min()))
        if math.isfinite(best):
            return best
    for i in range(0, n, 128):
        d = periodic_delta(s.pos[i:i+128, None, :] - s.pos[None, :, :], s.box, s.pbc)
        dist = np.linalg.norm(d, axis=2)
        for j in range(len(dist)):
            dist[j, i+j] = np.inf
        if n > 1:
            best = min(best, float(dist.min()))
    return best if math.isfinite(best) else None


def write_structure(out, s):
    keys, types = type_mapping(s)
    topo = s.meta.get("topology")
    charged = "charges" in s.meta
    style = "full" if topo is not None else ("charge" if charged else "atomic")
    lines = ["ASC original classic example", "", f"{len(s.pos)} atoms"]
    bonds = topo.get("bonds", []) if topo else []
    angles = topo.get("angles", []) if topo else []
    if topo is not None:
        lines += [f"{len(bonds)} bonds", f"{len(angles)} angles"]
    lines += [f"{len(keys)} atom types"]
    if topo is not None:
        lines += [f"{max(1, len(topo.get('bond_types', [])))} bond types",
                  f"{max(1, len(topo.get('angle_types', [])))} angle types"]
    lines.append("")
    for k, axis in enumerate("xyz"):
        lo = 0.0
        hi = float(s.box[k])
        if s.meta.get("dimension") == 2 and k == 2:
            lo, hi = -1.0, 1.0
        lines.append(f"{lo:.8f} {hi:.8f} {axis}lo {axis}hi")
    lines += ["", "Masses", ""]
    for i, (el, g) in enumerate(keys, 1):
        mass = MASSES[el]
        if s.meta.get("united_atom") and g in ("polymer", "end_a", "end_b"):
            mass = {"C": 14.027, "N": 15.015, "O": 15.999}.get(el, mass)
        lines.append(f"{i} {mass:.6f} # {el}")
    lines += ["", f"Atoms # {style}", ""]
    charges = s.meta.get("charges", np.zeros(len(s.pos)))
    mols = topo.get("molecules", np.zeros(len(s.pos), int)) if topo is not None else None
    for i, (p, t) in enumerate(zip(s.pos, types)):
        xyz = " ".join(f"{v:.8f}" for v in p)
        if style == "full":
            lines.append(f"{i+1} {int(mols[i])} {t} {float(charges[i]):.6f} {xyz}")
        elif style == "charge":
            lines.append(f"{i+1} {t} {float(charges[i]):.6f} {xyz}")
        else:
            lines.append(f"{i+1} {t} {xyz}")
    if bonds:
        lines += ["", "Bonds", ""]
        for i, (t, a, b) in enumerate(bonds, 1):
            lines.append(f"{i} {t} {a+1} {b+1}")
    if angles:
        lines += ["", "Angles", ""]
        for i, (t, a, b, c) in enumerate(angles, 1):
            lines.append(f"{i} {t} {a+1} {b+1} {c+1}")
    write_text(out / "initial.lmp", "\n".join(lines) + "\n")
    write_xyz(out / "initial.xyz", s.pos, s.sp, s.box, s.pbc)
    write_csv(out / "atoms.csv", ["id", "type", "element", "component", "x", "y", "z"],
              ([i+1, int(t), str(el), str(g), *[f"{v:.8f}" for v in p]]
               for i, (p, t, el, g) in enumerate(zip(s.pos, types, s.sp, s.groups))))
    return keys, types, style


def write_xyz(path, pos, sp, box, pbc):
    lx, ly, lz = box
    head = (f'Lattice="{lx:.8f} 0 0 0 {ly:.8f} 0 0 0 {lz:.8f}" '
            'Properties=species:S:1:pos:R:3 pbc="' + " ".join("T" if x else "F" for x in pbc) + '"')
    rows = [f"{el} {p[0]:.8f} {p[1]:.8f} {p[2]:.8f}" for el, p in zip(sp, pos)]
    write_text(path, f"{len(rows)}\n{head}\n" + "\n".join(rows) + "\n")


def group_types(keys, group):
    return [i for i, (_, g) in enumerate(keys, 1) if g == group]


def define_group(keys, name, group=None):
    ts = group_types(keys, group or name)
    if not ts:
        raise ValueError("缺少原子组：" + name)
    return f"group {name} type " + " ".join(map(str, ts))


class Potential:
    def __init__(self, out, runtime, p):
        self.out = out
        self.runtime = runtime
        self.p = p
        self.description = ""
        self.files = []

    def available(self, name):
        if self.p.get("potential") == "通用LJ" or not self.runtime or not self.runtime.get("potentials"):
            return False
        return (Path(self.runtime["potentials"]) / name).is_file()

    def copy(self, name):
        shutil.copy2(Path(self.runtime["potentials"]) / name, self.out / name)
        if name not in self.files:
            self.files.append(name)
        return name


EAM = {
    ("Cu",): ("eam", "Cu_u3.eam"),
    ("Ni",): ("eam", "Ni_u3.eam"),
    ("Al",): ("eam", "Al_jnp.eam"),
    ("Ag",): ("eam", "Ag_u3.eam"),
    ("Au",): ("eam", "Au_u3.eam"),
    ("Fe",): ("eam/fs", "Fe_mm.eam.fs"),
    ("Cu", "Ni"): ("eam/alloy", "CuNi.eam.alloy"),
    ("Al", "Cu"): ("eam/alloy", "AlCu.eam.alloy"),
}


def lj_parameters(el):
    if el == "Ar":
        return .0104, 3.405
    if el == "C":
        return .00455, 3.4
    if el == "O":
        return .0067, 3.166
    if el == "H":
        return .001, 1.0
    if el in ("He", "N"):
        return .005, 3.0
    return .20, NN.get(el, 2.6) / 2 ** (1 / 6)


def lj_lines(keys, epsilon=None, cutoff=None, hybrid=False):
    params = [lj_parameters(el) for el, _ in keys]
    if epsilon is not None:
        params = [(epsilon, sig) for _, sig in params]
    cut = cutoff or min(7.5, max(3.0, 2.5 * max(sig for _, sig in params)))
    lines = [] if hybrid else [f"pair_style lj/cut {fmt(cut)}"]
    for i in range(len(keys)):
        for j in range(i, len(keys)):
            ei, si = params[i]
            ej, sj = params[j]
            lines.append(f"pair_coeff {i+1} {j+1} " + ("lj/cut " if hybrid else "") +
                         f"{fmt(math.sqrt(ei*ej))} {fmt((si+sj)/2)}")
    return lines


def metal_or_lj(keys, pot, epsilon=None):
    elements = [el for el, _ in keys]
    unique = tuple(sorted(set(elements)))
    # EAM ordering is based on the canonical tuples above.
    spec = EAM.get(unique)
    if spec is None:
        for cand, value in EAM.items():
            if set(cand) == set(unique):
                spec = value
    if spec and pot.available(spec[1]):
        style, name = spec
        pot.copy(name)
        pot.description = f"{style}: {name}"
        if style == "eam":
            if len(keys) == 1:
                return ["pair_style eam", f"pair_coeff * * {name}"]
            # Single-element EAM can be mapped across several types using alloy? 
            # Fall through to LJ only if multiple types; handled below.
        else:
            return [f"pair_style {style}", f"pair_coeff * * {name} " + " ".join(elements)]
        # Convert repeated types of the same element by using the alloy-capable file if present.
        alternative = {"Cu": "Cu_mishin1.eam.alloy"}.get(unique[0])
        if alternative and pot.available(alternative):
            pot.copy(alternative)
            pot.description = f"eam/alloy: {alternative}"
            return ["pair_style eam/alloy", f"pair_coeff * * {alternative} " + " ".join(elements)]
    pot.description = "通用 Lennard-Jones 演示势（非定量材料势）"
    return lj_lines(keys, epsilon=epsilon) + ["pair_modify shift yes"]


def carbon_potential(keys, pot, cross=True):
    """Tersoff for C/Si, with LJ cross interactions to other components."""
    elements = [el for el, _ in keys]
    covalent = [i for i, (el, g) in enumerate(keys, 1) if el in ("C", "Si")]
    if covalent and pot.available("SiC.tersoff"):
        pot.copy("SiC.tersoff")
        mapping = " ".join(el if el in ("C", "Si") else "NULL" for el in elements)
        if len(covalent) == len(keys) and not cross:
            pot.description = "tersoff: SiC.tersoff"
            return ["pair_style tersoff", f"pair_coeff * * SiC.tersoff {mapping}"]
        lines = ["pair_style hybrid/overlay tersoff lj/cut 6.0",
                 f"pair_coeff * * tersoff SiC.tersoff {mapping}"]
        for i in range(len(keys)):
            for j in range(i, len(keys)):
                ei, gi = keys[i]
                ej, gj = keys[j]
                same_covalent = ei in ("C", "Si") and ej in ("C", "Si") and i == j
                if same_covalent:
                    eps, sig = 0.0, 3.4
                else:
                    a, sa = lj_parameters(ei)
                    b, sb = lj_parameters(ej)
                    eps, sig = math.sqrt(a*b), (sa+sb)/2
                lines.append(f"pair_coeff {i+1} {j+1} lj/cut {fmt(eps)} {fmt(sig)}")
        pot.description = "hybrid/overlay: Tersoff SiC.tersoff + 通用 LJ 界面作用"
        return lines + ["pair_modify shift yes"]
    pot.description = "通用 Lennard-Jones 演示势（非定量材料势）"
    return lj_lines(keys) + ["pair_modify shift yes"]

def header(c, s, style, timestep=.001):
    lines = [f"# ASC original example: {c['id']}",
             "# Run from this directory: lmp -in in." + c["slug"] + ".lammps",
             "# Units: metal (angstrom, ps, eV, K, bar). Default runs are short demonstrations."]
    if s.meta.get("dimension") == 2:
        lines.append("dimension 2")
    lines += ["units metal", f"atom_style {style}",
              "boundary " + " ".join("p" if x else "f" for x in s.pbc),
              "atom_modify map array"]
    if s.meta.get("topology") is not None:
        lines.append("read_data initial.lmp extra/bond/per/atom 4 extra/angle/per/atom 4 extra/special/per/atom 8")
    else:
        lines.append("read_data initial.lmp")
    lines += [f"timestep {fmt(timestep)}", "neighbor 2.0 bin", "neigh_modify every 1 delay 0 check yes"]
    return lines


def velocity(group="all", temp=300, seed=12345):
    return [f"velocity {group} create {fmt(temp)} {int(seed)} mom yes rot no dist gaussian"]


def freeze(s, keys):
    return [define_group(keys, "fixed"), "group mobile subtract all fixed",
            "velocity fixed set 0.0 0.0 0.0", "fix hold fixed setforce 0.0 0.0 0.0"]


def nvt(group="all", t1=300, t2=None, name="integ"):
    t2 = t1 if t2 is None else t2
    return f"fix {name} {group} nvt temp {fmt(t1)} {fmt(t2)} 0.1"


def stress_setup():
    return ["compute atomic_stress all stress/atom NULL virial",
            "variable sx atom -(c_atomic_stress[1])/1.0",
            "compute atomic_pe all pe/atom",
            "compute atomic_ke all ke/atom"]


def dump_lines(every, extra=""):
    return [f"dump trajectory all custom {every} trajectory.lammpstrj id type element xu yu uz".replace("uz", "zu") + ((" " + extra) if extra else ""),
            "dump_modify trajectory sort id element " ]


def finish_dumps(lines, keys):
    return [ln + " ".join(el for el, _ in keys) if ln == "dump_modify trajectory sort id element " else ln for ln in lines]


def simulation(c, s, keys, p, pot):
    name = c["slug"]
    n = int(p["run_steps"])
    seed = int(p["random_seed"])
    every = max(1, n // 4)
    style = "full" if s.meta.get("topology") is not None else ("charge" if "charges" in s.meta else "atomic")
    L = header(c, s, style, .0005 if "C" in set(s.sp) else .001)
    run = f"run {n}"
    cx, cy, cz = (s.box / 2).tolist()
    extra = ""
    pre = []

    if name in ("graphene_tension", "graphene_impact"):
        L += carbon_potential(keys, pot, cross=(name == "graphene_impact"))
    elif name == "funnel_flow":
        pot.description = "Ar Lennard-Jones 流体"
        L += lj_lines(keys) + ["pair_modify shift yes"]
    else:
        L += metal_or_lj(keys, pot)

    if name in ("deposition", "indentation", "drilling_milling", "evaporation"):
        L += freeze(s, keys)
        mobile = "mobile"
    else:
        mobile = "all"

    if name == "drilling_milling":
        L += [define_group(keys, "tool"), "group work subtract all fixed tool"]
        mobile = "work"

    temp = 300
    if name == "funnel_flow":
        temp = 100
    if name == "evaporation":
        temp = 1500
    L += velocity(mobile, temp, seed)
    if name == "crack_2d":
        L += ["velocity all set NULL NULL 0.0", "fix planar all enforce2d"]

    L += ["thermo_style custom step atoms temp pe ke etotal press vol lx ly lz",
          f"thermo {every}", "thermo_modify lost error flush yes"]

    body = []
    post = []
    if name in ("cu_melting", "cuni_melting"):
        body = [nvt("all", 300, 2000), run, "unfix integ", nvt("all", 2000, 2000), run]
    elif name == "hea_melting":
        body = [nvt("all", 300, 2500), run, "unfix integ", nvt("all", 2500), run]
    elif name == "nizr_melt_solidify":
        body = [nvt("all", 300, 2200), run, "unfix integ", nvt("all", 2200, 300), run]
    elif name in ("graphene_tension", "hea_tension", "crack_2d"):
        body = [nvt(), "fix stretch all deform 1 x erate 0.01 units box remap x", run]
    elif name == "rdf":
        body = [nvt(), "compute rdf_all all rdf 100",
                f"fix save_rdf all ave/time {every} 1 {every} c_rdf_all[*] file rdf.dat mode vector", run]
    elif name == "msd":
        body = [nvt(), "compute msd_all all msd com yes",
                f"fix save_msd all ave/time {every} 1 {every} c_msd_all[1] c_msd_all[2] c_msd_all[3] c_msd_all[4] file msd.dat", run]
    elif name == "atom_count":
        body = [nvt(), f"region upper block INF INF INF INF {fmt(cz)} INF units box",
                "variable upper_count equal count(all,upper)",
                "variable total_count equal count(all)"]
        for i, (el, _) in enumerate(keys, 1):
            body += [f"group species_{i} type {i}", f"variable type_{i}_count equal count(species_{i})"]
        cols = ["v_total_count", "v_upper_count"] + [f"v_type_{i}_count" for i in range(1, len(keys)+1)]
        body += [f"fix counts all ave/time {every} 1 {every} " + " ".join(cols) + " file atom_counts.dat", run]
    elif name == "funnel_flow":
        m = s.meta
        body = [
            f"region cone_wall cone z {fmt(cx)} {fmt(cy)} {fmt(m['rlo'])} {fmt(m['rhi'])} {fmt(m['zlo'])} {fmt(m['zhi'])} side in units box open 1 open 2",
            f"region outlet cylinder z {fmt(cx)} {fmt(cy)} {fmt(m['rlo'])} 2 {fmt(m['zlo'])} side in units box open 2",
            "region funnel union 2 cone_wall outlet units box",
            "fix walls all wall/region funnel lj93 0.0104 3.405 7.0",
            "fix drive all addforce 0.0 0.0 -0.002",
            "fix integ all nve",
            f"fix bath all langevin 100 100 0.5 {seed+1}",
            f"region collected block INF INF INF INF 0 {fmt(m['zlo'])} units box",
            "variable passed equal count(all,collected)",
            f"fix flow all ave/time {every} 1 {every} v_passed file flow.dat", run]
    elif name == "deposition":
        z = s.meta["surface_z"]
        count = 8
        interval = max(1, n // (count + 1))
        body = [f"region insert block 1 {fmt(s.box[0]-1)} 1 {fmt(s.box[1]-1)} {fmt(z+3.5)} {fmt(z+5.5)} units box",
                f"fix dep all deposit {count} 1 {interval} {seed+1} region insert near 2.0 vz -5.0 -4.0 units box",
                nvt("mobile"), run]
    elif name == "load_balance":
        body = [nvt(), "comm_style tiled","fix lb all balance 10 1.0 rcb", run]
    elif name == "temperature_map":
        body = [f"region left block INF {fmt(s.box[0]/4)} INF INF INF INF units box",
                f"region right block {fmt(3*s.box[0]/4)} INF INF INF INF INF units box",
                "group hot region left", "group cold region right",
                "group middle subtract all hot cold",
                "fix integ all nve",
                f"fix hotbath hot langevin 600 600 0.1 {seed+1}",
                f"fix coldbath cold langevin 300 300 0.1 {seed+2}",
                f"compute bins all chunk/atom bin/2d x lower {fmt(s.box[0]/4)} y lower {fmt(s.box[1]/4)} units box",
                "compute localke all ke/atom",
                f"fix profile all ave/chunk {every} 1 {every} bins c_localke file temperature_profile.dat", run]
        extra = "c_localke"
        pre = []
    elif name in ("ovito_stress", "ovito_origin"):
        body = [nvt(), "fix stretch all deform 1 x erate 0.01 units box remap x", run]
        pre = stress_setup()
        extra = "c_atomic_stress[1] c_atomic_stress[2] c_atomic_stress[3] c_atomic_stress[4] c_atomic_stress[5] c_atomic_stress[6] c_atomic_pe"
    elif name in ("ovito_displacement", "ovito_tracks", "ovito_rdf", "capsule_core_shell"):
        body = [nvt(), run]
    elif name == "graphene_impact":
        body = [define_group(keys, "projectile"),
                f"region edge1 block INF INF INF 2.0 INF INF units box",
                f"region edge2 block INF INF {fmt(s.box[1]-2)} INF INF INF units box",
                "region edges union 2 edge1 edge2 units box",
                define_group(keys, "graphene"),
                "group edge_region region edges","group sheet_edges intersect graphene edge_region",
                "velocity sheet_edges set 0.0 0.0 0.0",
                "fix hold sheet_edges setforce 0.0 0.0 0.0",
                "velocity projectile set 0.0 0.0 -30.0 units box",
                "fix integ all nve", run]
    elif name == "indentation":
        z = s.meta["surface_z"]
        radius = 4.0
        body = [f"variable iz equal {fmt(z+radius)}-0.05*step",
                f"fix press mobile indent 10.0 sphere {fmt(cx)} {fmt(cy)} v_iz {fmt(radius)} units box",
                nvt("mobile"),
                f"fix forces all ave/time {every} 1 {every} v_iz f_press[3] file indentation.dat", run]
    elif name == "drilling_milling":
        tool = s.pos[s.groups == "tool"]
        tc = tool.mean(0)
        if p["machining"] == "钻削":
            motion = ["variable tx equal 0.0", "variable ty equal 0.0", "variable tz equal -20.0"]
        else:
            motion = ["variable tx equal 20.0", "variable ty equal 0.0", "variable tz equal -10.0"]
        # Prescribed rigid rotation and translation through atom-style velocity variables.
        body = motion + [
            f"variable wx atom v_tx-20.0*(y-{fmt(tc[1])})",
            f"variable wy atom v_ty+20.0*(x-{fmt(tc[0])})",
            f"fix move_tool tool move transrot {20 if p['machining']=='铣削' else 0} 0 {-10 if p['machining']=='铣削' else -20} {fmt(tc[0])} {fmt(tc[1])} {fmt(tc[2])} 0 0 1 0.314159 units box",
            "fix hold_tool tool setforce 0.0 0.0 0.0",
            nvt("work"), run]
    elif name == "ultrasonic_upsetting":
        lo, hi = float(s.pos[:, 2].min()), float(s.pos[:, 2].max())
        body = [
            f"variable lower equal {fmt(lo-2.0)}+0.01*step",
            f"variable upper equal {fmt(hi+2.0)}-0.01*step+0.15*sin(2*PI*step/20.0)",
            "fix bottom all indent 10.0 plane z v_lower lo units box",
            "fix top all indent 10.0 plane z v_upper hi units box",
            nvt(), f"fix forces all ave/time {every} 1 {every} v_lower v_upper f_bottom[3] f_top[3] file upsetting.dat", run]
    elif name == "directional_solidification":
        body = []
        # Start with a hot state; cool successive slabs from bottom to top.
        body += ["velocity all scale 1800", "fix integ all nve"]
        slabs = 4
        for i in range(slabs):
            lo = "INF" if i == 0 else fmt(s.box[2]*i/slabs)
            hi = "INF" if i == slabs-1 else fmt(s.box[2]*(i+1)/slabs)
            body += [f"region slab{i} block INF INF INF INF {lo} {hi} units box",
                     f"group slab{i} region slab{i}",
                     f"fix bath{i} slab{i} langevin 1800 1800 0.1 {seed+1+i}"]
        for i in range(slabs):
            body += [f"unfix bath{i}", f"fix bath{i} slab{i} langevin 1800 300 0.1 {seed+11+i}", run]
    elif name == "evaporation":
        z = s.meta["surface_z"]
        body = [nvt("mobile", 1500, 3000),
                f"region vapor block INF INF INF INF {fmt(z+6)} INF units box",
                "variable vapor_count equal count(all,vapor)",
                f"fix vapor_log all ave/time {every} 1 {every} v_vapor_count file evaporation.dat",
                f"fix remove mobile evaporate {every} 2 vapor {seed+1}", run]
    else:
        raise ValueError("未定义模拟：" + name)

    if name == "temperature_map":
        L += ["compute localke all ke/atom"]
        body = [line for line in body if line != "compute localke all ke/atom"]
    L += pre
    L += finish_dumps(dump_lines(every, extra), keys)
    L += body
    L += post
    L += ["write_data final.lmp nocoeff", "write_dump all custom final.lammpstrj id type element x y z modify sort id element " +
          " ".join(el for el, _ in keys)]
    return "\n".join(L) + "\n"

def remove_core_overlaps(s, threshold):
    """Remove atoms that overlap at unrelaxed dislocation cores."""
    keep = np.ones(len(s.pos), dtype=bool)
    for i in range(len(s.pos)):
        if not keep[i]:
            continue
        d = periodic_delta(s.pos[i+1:] - s.pos[i], s.box, s.pbc)
        close = np.linalg.norm(d, axis=1) < threshold
        keep[i+1:][close] = False
    s.meta["core_overlap_removed"] = int((~keep).sum())
    return s.subset(keep)


def prepare_structure(c, p):
    if c.get("collection") == 2:
        from lammps_advanced_examples import build_structure as advanced_build
        s = advanced_build(c, p)
    else:
        s = build_structure(c, p)
    name = c["slug"]
    split = {
        "deposition": ["fixed"],
        "indentation": ["fixed"],
        "evaporation": ["fixed"],
        "drilling_milling": ["fixed", "tool"],
        "graphene_impact": ["graphene", "projectile"],
    }.get(name)
    if split:
        s.meta["split_groups"] = split
    normalize(s)
    if name in ("bcc_edge_void", "dislocation_twin"):
        remove_core_overlaps(s, 1.8)
    return s


def write_cfg(path, s):
    lines = ["Number of particles = " + str(len(s.pos)), "A = 1.0 Angstrom (basic length-scale)",
             "H0(1,1) = " + fmt(s.box[0]) + " A", "H0(1,2) = 0 A", "H0(1,3) = 0 A",
             "H0(2,1) = 0 A", "H0(2,2) = " + fmt(s.box[1]) + " A", "H0(2,3) = 0 A",
             "H0(3,1) = 0 A", "H0(3,2) = 0 A", "H0(3,3) = " + fmt(s.box[2]) + " A",
             ".NO_VELOCITY.", "entry_count = 3"]
    for el in dict.fromkeys(s.sp.tolist()):
        lines += [f"{MASSES[el]:.6f}", el]
        for p in s.pos[s.sp == el]:
            lines.append(" ".join(f"{v:.10f}" for v in p / s.box))
    write_text(path, "\n".join(lines) + "\n")


def atomsk_stacking(out, s, engine=None):
    """Apply the stacking shift with Atomsk when it is installed."""
    try:
        from paths import ENGINE
        exe = Path(engine) if engine else Path(ENGINE)
    except Exception:
        exe = Path(engine) if engine else None
    if exe is None or not exe.is_file():
        return "Python（未找到 Atomsk，使用等价几何平移）"
    m = s.meta
    original = Structure(s.pos.copy(), s.sp.copy(), s.box.copy(), s.pbc, s.groups.copy(), dict(m))
    upper = original.pos[:, 2] > m["cut_z"]
    original.pos[upper, 1] -= m["shift_y"]
    original.pos[:, 1] %= original.box[1]
    temp = out / "_atomsk"
    temp.mkdir()
    try:
        write_cfg(temp / "before.cfg", original)
        args = [exe, "before.cfg", "-shift", "above", fmt(m["cut_z"]), "z", "0", fmt(m["shift_y"]), "0",
                "-wrap", "after.xyz"]
        run_process(args, temp, out / "atomsk.log", timeout=60)
        lines = (temp / "after.xyz").read_text(encoding="utf-8").splitlines()
        count = int(lines[0])
        rows = [ln.split() for ln in lines[2:2+count]]
        pos = np.array([[float(v) for v in row[1:4]] for row in rows])
        if count != len(s.pos):
            raise ValueError("Atomsk 层错输出原子数不一致")
        delta = periodic_delta(pos - s.pos, s.box, s.pbc)
        if np.max(np.abs(delta)) > 1e-3:
            from scipy.spatial import cKDTree
            tree = cKDTree(s.pos % s.box, boxsize=s.box)
            dist, _ = tree.query(pos % s.box)
            if np.max(dist) > 1e-3:
                raise ValueError("Atomsk 层错输出与预期几何不一致")
        return "Atomsk"
    finally:
        shutil.rmtree(temp, ignore_errors=True)


def postprocess_temperature(out):
    path = out / "temperature_profile.dat"
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) == 5:
            rows.append([float(x) for x in parts])
    if not rows:
        raise ValueError("温度分布文件为空")
    last = max(r[0] for r in rows)
    rows = [r for r in rows if r[0] == last]
    kb = 8.617333262e-5
    data = [[r[1], r[2], int(r[3]), 2*r[4]/(3*kb)] for r in rows]
    write_csv(out / "temperature_map.csv", ["x_A", "y_A", "atoms", "temperature_K"], data)
    if importlib.util.find_spec("matplotlib"):
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(6, 4.8), dpi=120)
        sc = ax.scatter([r[0] for r in data], [r[1] for r in data], c=[r[3] for r in data], s=250, marker="s", cmap="inferno")
        fig.colorbar(sc, ax=ax, label="K")
        ax.set(xlabel="X (angstrom)", ylabel="Y (angstrom)", title="Local temperature")
        fig.tight_layout()
        fig.savefig(out / "temperature_map.png")
        plt.close(fig)


def build(example_id, project, params=None, engine=None):
    start = time.perf_counter()
    example_id = resolve(example_id)
    if example_id not in BY_ID:
        raise ValueError("未知经典案例：" + str(example_id))
    c = BY_ID[example_id]
    p = validate_params(c, params)
    project = Path(project).resolve()
    project.mkdir(parents=True, exist_ok=True)
    token = f"{example_id}_{time.time_ns()}"
    out = project / token
    out.mkdir()
    s = prepare_structure(c, p)
    engine_used = "Python"
    if c["slug"] == "stacking_fault":
        engine_used = atomsk_stacking(out, s, engine)
    dmin = minimum_distance(s)
    if dmin is not None and dmin < .65:
        raise ValueError(f"结构存在重叠原子：最小距离 {dmin:.4f} Å")
    keys, types, style = write_structure(out, s)
    runtime = find_lammps(engine)
    needs_sim = c["kind"] != "model" or c["slug"] == "capsule_core_shell"
    status = "not_required"
    pot = Potential(out, runtime, p)
    if needs_sim:
        if c.get("collection") == 2:
            from lammps_advanced_examples import simulation as advanced_simulation
            script = advanced_simulation(c, s, keys, p, pot)
        else:
            script = simulation(c, s, keys, p, pot)
        script_name = f"in.{c['slug']}.lammps"
        write_text(out / script_name, script)
        mode = p["execution"]
        if mode == "仅生成输入":
            status = "generated_only"
        elif runtime is None:
            if mode == "必须运行":
                raise ValueError("未找到 LAMMPS；请安装 LAMMPS 或设置 ASC_LAMMPS_RUNTIME")
            status = "generated_only"
        else:
            if runtime.get("python_runtime"):
                command = [sys.executable, str(BASE / "lammps_classic_examples.py"), "--run-lammps",
                           runtime["python_runtime"], script_name]
            else:
                command = [runtime["exe"], "-in", script_name, "-log", "lammps.log", "-screen", "none"]
            run_process(command, out, out / "lammps-console.log", timeout=180)
            if not (out / "final.lmp").is_file() or not (out / "trajectory.lammpstrj").is_file():
                raise ValueError("LAMMPS 未生成最终结构或轨迹")
            status = "completed"
            if c["slug"] == "temperature_map":
                postprocess_temperature(out)
            if c.get("collection") == 2:
                from lammps_advanced_examples import postprocess
                postprocess(c, s, out)

    analysis_status = "not_required"
    if c["kind"] == "analysis" or c["slug"] == "capsule_core_shell":
        shutil.copy2(BASE / "lammps_classic_ovito.py", out / "analyze_ovito.py")
        write_json(out / "analysis.json", dict(kind=c["slug"], box=s.box.tolist()))
        if status != "completed" and c["kind"] == "analysis":
            analysis_status = "generated_only"
        elif importlib.util.find_spec("ovito") and importlib.util.find_spec("matplotlib"):
            run_process([sys.executable, str(out / "analyze_ovito.py"), str(out)],
                        out, out / "ovito.log", timeout=180)
            analysis_status = "completed"
        else:
            analysis_status = "generated_only"
            if p.get("execution") == "必须运行":
                raise ValueError("需要 OVITO 和 matplotlib 才能运行后处理")

    composition = dict(sorted(Counter(s.sp.tolist()).items()))
    final_count = len(s.pos)
    if status == "completed":
        for line in (out / "final.lmp").read_text(encoding="utf-8").splitlines()[:20]:
            if line.strip().endswith(" atoms"):
                final_count = int(line.split()[0])
                break

    readme = [
        "# " + c["title"], "", c["description"], "",
        "- ASC ID: " + c["id"],
        "- 来源索引：" + c.get("source_url", SOURCE_URL) + "（第 " + "、".join(map(str, c["source_numbers"])) + " 条）",
        f"- 初始原子数：{len(s.pos)}",
        "- 初始结构：initial.lmp、initial.xyz；元素和组件映射见 atoms.csv。",
    ]
    if needs_sim:
        readme += [f"- LAMMPS：在本目录运行 lmp -in in.{c['slug']}.lammps。",
                   f"- 势函数：{pot.description}。",
                   "- 默认短步数仅验证输入和运行流程；正式研究需增加步数并检查收敛。"]
    if (out / "analyze_ovito.py").is_file():
        readme.append("- OVITO：运行 python analyze_ovito.py。")
    if c.get("note"):
        readme += ["", c["note"]]
    write_text(out / "README.md", "\n".join(readme) + "\n")

    preview_source = project / (token + ".xyz")
    shutil.copy2(out / "initial.xyz", preview_source)
    details = {k: v for k, v in s.meta.items()
               if k not in ("topology", "charges", "report") and isinstance(v, (str, int, float, list, dict, bool))}
    report = dict(
        success=True, route="lammps_classic", model=example_id, preferred_engine=engine_used,
        project=str(project), output_directory=str(out), final_structure=str(preview_source),
        atom_count=len(s.pos), final_atom_count=final_count, composition=composition,
        minimum_distance_A=dmin, simulation_status=status, analysis_status=analysis_status,
        potential=pot.description or None, parameters=p,
        source_numbers=c["source_numbers"], source_url=c.get("source_url", SOURCE_URL),
        details=details,
    )
    report["files"] = sorted(x.name for x in out.iterdir() if x.is_file())
    report["elapsed_seconds"] = round(time.perf_counter() - start, 3)
    write_json(out / "result.json", report)
    write_json(project / "cli-execution.json", report)
    return report


def run_plan(plan, project, engine=None):
    from ai_planner import validate_plan
    steps = validate_plan(plan)
    return build(plan["route"], project, steps[0]["params"], engine=engine)


def catalog_entries():
    return [dict(id=c["id"], number=c["number"], title=c["title"], kind=c["kind"],
                 category=CATEGORY_NAMES[c["kind"]], source_numbers=c["source_numbers"],
                 source_url=c.get("source_url", SOURCE_URL), related_model=c["related_model"])
            for c in CATALOG]


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--run-lammps":
        sys.path.insert(0, sys.argv[2])
        from lammps import lammps
        engine = lammps(cmdargs=["-log", "lammps.log", "-screen", "none"])
        try:
            engine.file(sys.argv[3])
        finally:
            engine.close()
        raise SystemExit(0)
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("example")
    parser.add_argument("project")
    parser.add_argument("--params")
    args = parser.parse_args()
    values = json.loads(Path(args.params).read_text(encoding="utf-8")) if args.params else None
    result = build(args.example, args.project, values)
    print(json.dumps({k: result[k] for k in ("model", "atom_count", "simulation_status", "analysis_status", "output_directory")},
                     ensure_ascii=False))

