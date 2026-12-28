"""Original, parameterized LAMMPS molecular simulation examples for ASC.

Covers 54 independent, reproducible teaching & research-workflow examples spanning:
A. Modeling & basic MD analysis methods (6)
B. Nanoindentation, nanomachining, friction & lubrication (12)
C. Tensile, fracture, dislocation & mechanical loading variants (15)
D. Sintering, nanotubes, shock, laser, deposition, thermal/interface & welding (21)

Pure Cu examples can use LAMMPS's bundled Cu_u3.eam when available; all other
systems use self-contained teaching Morse/LJ/harmonic potentials so every example
runs out of the box with zero missing potential files. Teaching potentials are
explicitly labeled as such in every generated script and metadata file.
"""
from __future__ import annotations

import argparse
import copy
import itertools
import json
import math
import os
import re
import shutil
import sys
from collections import Counter
from pathlib import Path

import numpy as np

CATEGORY = "LAMMPS 分子模拟原创示例"
CAUTION = (
    "独立原创参数化分子动力学示例。纯 Cu 体系在可用时自动调用 Cu_u3.eam；"
    "其余多元素/非金属/复合体系默认使用自包含教学 Morse/LJ/Harmonic 势以确保开箱即跑，"
    "不等价于文献定量力场。短步数仅用于验证建模与数值稳定性。"
)

MASS = {
    "H": 1.008, "He": 4.0026, "B": 10.811, "C": 12.011, "N": 14.007, "O": 15.999,
    "Mg": 24.305, "Al": 26.982, "Si": 28.085, "S": 32.06, "Ar": 39.948,
    "Ca": 40.078, "Ti": 47.867, "Cr": 51.996, "Mn": 54.938, "Fe": 55.845,
    "Co": 58.933, "Ni": 58.693, "Cu": 63.546, "Zn": 65.38, "Ga": 69.723,
    "Ge": 72.63, "As": 74.922, "Nb": 92.906, "Mo": 95.95, "Pd": 106.42,
    "Ta": 180.948, "W": 183.84, "Re": 186.207, "Au": 196.967,
}

LATTICE = {
    "Cu": 3.615, "Al": 4.05, "Ni": 3.52, "Fe": 2.8665, "Mg": 3.21,
    "Ti": 2.95, "Nb": 3.30, "W": 3.165, "Au": 4.078, "Si": 5.431,
    "Ge": 5.658, "C": 3.567, "SiC": 4.36, "GaN": 4.50, "AlN": 4.38,
    "GaAs": 5.653, "NiTi": 3.015, "HEA": 3.58, "MEA": 3.56, "SS316L": 3.59,
    "TiN": 4.24, "WC": 4.26, "TiB2": 3.03,
}

FCC = [(0.0, 0.0, 0.0), (0.0, 0.5, 0.5), (0.5, 0.0, 0.5), (0.5, 0.5, 0.0)]
BCC = [(0.0, 0.0, 0.0), (0.5, 0.5, 0.5)]
DIA = FCC + [(x + 0.25, y + 0.25, z + 0.25) for x, y, z in FCC]
B1 = FCC + [(0.5, 0.0, 0.0), (0.0, 0.5, 0.0), (0.0, 0.0, 0.5), (0.5, 0.5, 0.5)]

HEA_CANTOR = ["Cr", "Mn", "Fe", "Co", "Ni"]
HEA_PALLADIUM = ["Co", "Cu", "Fe", "Ni", "Pd"]
MEA_NICOCR = ["Ni", "Co", "Cr"]
SS316L_EL = ["Fe", "Cr", "Ni"]


def f(x):
    if isinstance(x, str):
        return x
    if isinstance(x, (int, np.integer)):
        return str(int(x))
    v = float(x)
    if abs(v) < 5e-13:
        return "0"
    return f"{v:.8g}"


def P(key, label, default, lo=0.001, hi=10000, kind=None, choices=None):
    if kind is None:
        kind = "choice" if choices else ("int" if isinstance(default, int) else "float")
    return dict(key=key, label=label, default=default, kind=kind, min=lo, max=hi, choices=choices)


def BASE_FIELDS(steps=100, temp=300.0):
    return [
        P("size_scale", "尺寸缩放因子", 1.0, 0.6, 2.0),
        P("temperature", "模拟温度 (K)", float(temp), 10.0, 3000.0),
        P("steps", "每阶段步数", int(steps), 10, 50000),
        P("seed", "随机种子", 202612, 1, 9999999),
    ]


def distances(a, b=None, box=None, periodic=(False, False, False)):
    a = np.asarray(a, dtype=float).reshape(-1, 3)
    b = a if b is None else np.asarray(b, dtype=float).reshape(-1, 3)
    d = a[:, None, :] - b[None, :, :]
    if box is not None:
        for k in range(3):
            if periodic[k]:
                d[:, :, k] -= np.round(d[:, :, k] / box[k]) * box[k]
    return np.sqrt(np.einsum("ijk,ijk->ij", d, d))


def min_distance(pos, box=None, periodic=(False, False, False)):
    pos = np.asarray(pos, dtype=float).reshape(-1, 3)
    if len(pos) < 2:
        return 99.0
    best = float("inf")
    for i in range(0, len(pos), 256):
        d = distances(pos[i:i + 256], pos, box, periodic)
        for j in range(d.shape[0]):
            d[j, i + j] = np.inf
        if d.size:
            best = min(best, float(d.min()))
    return best


def transform(points, matrix):
    points = np.asarray(points, dtype=float)
    return np.sum(points[..., :, None] * matrix, axis=-2)


def rotation_z(angle):
    c, s = math.cos(angle), math.sin(angle)
    return np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])


def material_info(material):
    if isinstance(material, tuple):
        return material
    table = {
        "Cu": ("fcc", ["Cu"], LATTICE["Cu"]),
        "Al": ("fcc", ["Al"], LATTICE["Al"]),
        "Ni": ("fcc", ["Ni"], LATTICE["Ni"]),
        "Au": ("fcc", ["Au"], LATTICE["Au"]),
        "Fe": ("bcc", ["Fe"], LATTICE["Fe"]),
        "W": ("bcc", ["W"], LATTICE["W"]),
        "Nb": ("bcc", ["Nb"], LATTICE["Nb"]),
        "Ti": ("fcc", ["Ti"], 4.10),
        "Mg": ("fcc", ["Mg"], 4.45),
        "Si": ("diamond", ["Si"], LATTICE["Si"]),
        "Ge": ("diamond", ["Ge"], LATTICE["Ge"]),
        "C": ("diamond", ["C"], LATTICE["C"]),
        "SiC": ("zincblende", ["Si", "C"], LATTICE["SiC"]),
        "GaN": ("zincblende", ["Ga", "N"], LATTICE["GaN"]),
        "AlN": ("zincblende", ["Al", "N"], LATTICE["AlN"]),
        "GaAs": ("zincblende", ["Ga", "As"], LATTICE["GaAs"]),
        "NiTi": ("b2", ["Ni", "Ti"], LATTICE["NiTi"]),
        "HEA": ("fcc", HEA_CANTOR, LATTICE["HEA"]),
        "HEA_Pd": ("fcc", HEA_PALLADIUM, 3.66),
        "NiCoCr": ("fcc", MEA_NICOCR, LATTICE["MEA"]),
        "SS316L": ("fcc", SS316L_EL, LATTICE["SS316L"]),
        "TiN": ("b1", ["Ti", "N"], LATTICE["TiN"]),
        "WC": ("b1", ["W", "C"], LATTICE["WC"]),
        "TiB2": ("b1", ["Ti", "B"], 4.10),
        "WRe": ("bcc", ["W", "W", "W", "Re"], LATTICE["W"]),
        "CuTa": ("fcc", ["Cu", "Cu", "Cu", "Ta"], 3.63),
        "AlSi10Mg": ("fcc", ["Al", "Al", "Al", "Al", "Si", "Mg"], 4.04),
        "MgAl": ("fcc", ["Mg", "Mg", "Al"], 4.35),
        "CoFreeMEA": ("fcc", ["Fe", "Ni", "Cr", "Al"], 3.57),
    }
    return table[material]


class System:
    def __init__(self, p):
        self.p = p
        self.s = float(p["size_scale"])
        self.rng = np.random.default_rng(int(p["seed"]))
        self.pos = []
        self.elements = []
        self.groups = []
        self.roles = []
        self.mols = []
        self.charges = []
        self.bonds = []
        self.angles = []
        self.box = np.array([40.0, 40.0, 60.0])
        self.boundary = "p p f"
        self.commands = []
        self.fixed = []
        self.moving = []
        self.notes = []
        self.extra = {}
        self.dt = 0.001
        self.molecule_counter = 0
        self.initial_velocity = {}
        self.allow_eam = True
        self.extra_files = {}

    def __len__(self):
        return len(self.pos)

    def new_mol(self):
        self.molecule_counter += 1
        return self.molecule_counter

    def add(self, pos, elements, group="work", role="solid", mol=None, charges=None, clean=1.25):
        pos = np.asarray(pos, dtype=float).reshape(-1, 3)
        n = len(pos)
        if n == 0:
            return {}
        if isinstance(elements, str):
            elements = [elements] * n
        mols = [0] * n if mol is None else ([mol] * n if isinstance(mol, int) else list(mol))
        qs = [0.0] * n if charges is None else list(charges)
        keep = np.ones(n, dtype=bool)
        if clean and len(self.pos) and n:
            old = np.asarray(self.pos, dtype=float)
            for i in range(0, n, 256):
                d = distances(pos[i:i + 256], old)
                keep[i:i + 256] = np.all(d >= clean, axis=1)
        mapping = {}
        for i in np.flatnonzero(keep):
            mapping[int(i)] = len(self.pos)
            self.pos.append(pos[i].copy())
            self.elements.append(elements[i])
            self.groups.append(group)
            self.roles.append(role)
            self.mols.append(int(mols[i]))
            self.charges.append(float(qs[i]))
        return mapping

    def idx(self, *groups):
        return np.array([i for i, g in enumerate(self.groups) if g in groups], dtype=int)

    def xyz(self, *groups):
        a = np.asarray(self.pos, dtype=float).reshape(-1, 3)
        return a[self.idx(*groups)] if groups else a

    def alloy(self, n, elements):
        if len(elements) == 1:
            return [elements[0]] * n
        labels = [elements[i % len(elements)] for i in range(n)]
        self.rng.shuffle(labels)
        return labels

    def crystal(self, lo, hi, material="Cu", shape=None, center=None, angle=0.0, origin=None):
        lattice, elements, a = material_info(material)
        lo = np.asarray(lo, dtype=float)
        hi = np.asarray(hi, dtype=float)
        origin = lo if origin is None else np.asarray(origin, dtype=float)
        basis = {
            "fcc": FCC,
            "bcc": BCC,
            "b2": BCC,
            "diamond": DIA,
            "zincblende": DIA,
            "b1": B1,
        }[lattice]
        rot = rotation_z(angle)
        corners = np.array(list(itertools.product(*zip(lo, hi))))
        local = transform(corners - origin, rot)
        start = np.floor(local.min(axis=0) / a).astype(int) - 1
        stop = np.ceil(local.max(axis=0) / a).astype(int) + 1
        grid = np.array(list(itertools.product(*[range(start[k], stop[k] + 1) for k in range(3)])), dtype=float)
        pts = (grid[:, None, :] + np.asarray(basis)[None, :, :]).reshape(-1, 3) * a
        pts = transform(pts, rot.T) + origin
        mask = np.all((pts >= lo - 1e-7) & (pts < hi - 1e-7), axis=1)
        if shape is not None:
            c = (lo + hi) / 2.0 if center is None else np.asarray(center, dtype=float)
            mask &= shape(pts - c)
        sub = np.tile(np.arange(len(basis)), len(grid))[mask]
        pts = pts[mask]
        if lattice == "zincblende":
            labels = [elements[0] if k < 4 else elements[1] for k in sub]
        elif lattice == "b2":
            labels = [elements[0] if k == 0 else elements[1] for k in sub]
        elif lattice == "b1":
            labels = [elements[0] if k < 4 else elements[1] for k in sub]
        else:
            labels = self.alloy(len(pts), elements)
        return pts, labels

    def block(self, lo, hi, material="Cu", group="work", **kw):
        clean = kw.pop("clean", 1.25)
        role = kw.pop("role", "solid")
        pts, labels = self.crystal(lo, hi, material, **kw)
        self.add(pts, labels, group, role=role, clean=clean)
        return len(pts)

    def sphere(self, center, radius, material="Cu", group="work", **kw):
        c = np.asarray(center, dtype=float)
        r = float(radius)
        return self.block(c - r - 0.01, c + r + 0.01, material, group,
                          shape=lambda q: np.sum(q * q, axis=1) <= r * r, center=c, **kw)

    def cylinder_z(self, center_xy, z0, z1, radius, material="Cu", group="work", **kw):
        cx, cy = float(center_xy[0]), float(center_xy[1])
        r = float(radius)
        lo = [cx - r - 0.01, cy - r - 0.01, z0]
        hi = [cx + r + 0.01, cy + r + 0.01, z1]
        c = np.array([cx, cy, 0.5 * (z0 + z1)])
        return self.block(lo, hi, material, group,
                          shape=lambda q: (q[:, 0] ** 2 + q[:, 1] ** 2) <= r * r, center=c, **kw)

    def delete(self, indices):
        remove = set(int(i) for i in indices)
        mapping = {}
        keep = []
        for i in range(len(self.pos)):
            if i not in remove:
                mapping[i] = len(keep)
                keep.append(i)
        for name in ("pos", "elements", "groups", "roles", "mols", "charges"):
            old = getattr(self, name)
            setattr(self, name, [old[i] for i in keep])
        self.bonds = [(mapping[i], mapping[j], k, r) for i, j, k, r in self.bonds
                      if i in mapping and j in mapping]
        self.angles = [(mapping[i], mapping[j], mapping[k], force, theta)
                       for i, j, k, force, theta in self.angles
                       if i in mapping and j in mapping and k in mapping]

    def set_group_by_mask(self, mask, group, role=None):
        for i in np.flatnonzero(mask):
            self.groups[int(i)] = group
            if role is not None:
                self.roles[int(i)] = role

    def split_layers_z(self, z_fixed, z_thermo=None, source="work"):
        xyz = self.xyz()
        for i in range(len(self.pos)):
            if self.groups[i] != source:
                continue
            z = xyz[i, 2]
            if z <= z_fixed:
                self.groups[i] = "fixed"
                self.roles[i] = "fixed"
            elif z_thermo is not None and z <= z_thermo:
                self.groups[i] = "thermo"
                self.roles[i] = "solid"
        if "fixed" not in self.fixed:
            self.fixed.append("fixed")

    def add_sheet_2d(self, lo_xy, hi_xy, z, bond=1.42, elements=("C", "C"), group="sheet", role="2d", clean=1.2):
        x0, y0 = lo_xy
        x1, y1 = hi_xy
        a1 = np.array([math.sqrt(3.0) * bond, 0.0])
        a2 = np.array([0.5 * math.sqrt(3.0) * bond, 1.5 * bond])
        pts, els = [], []
        nx = int(math.ceil((x1 - x0) / a1[0])) + 4
        ny = int(math.ceil((y1 - y0) / a2[1])) + 4
        for i in range(-ny, nx + 2):
            for j in range(-2, ny + 2):
                base = np.array([x0, y0]) + i * a1 + j * a2
                for k, offset in enumerate((np.array([0.0, 0.0]), np.array([0.0, bond]))):
                    p2 = base + offset
                    if x0 <= p2[0] < x1 - 1e-6 and y0 <= p2[1] < y1 - 1e-6:
                        pts.append([p2[0], p2[1], z])
                        els.append(elements[k % len(elements)])
        return self.add(pts, els, group=group, role=role, clean=clean)

    def add_mos2_layer(self, lo_xy, hi_xy, z_mid, bond=1.84, dz=1.56, group="mos2", role="2d", clean=1.2):
        x0, y0 = lo_xy
        x1, y1 = hi_xy
        a = bond * math.sqrt(3.0)
        a1 = np.array([a, 0.0])
        a2 = np.array([0.5 * a, 0.5 * math.sqrt(3.0) * a])
        pts, els = [], []
        nx = int(math.ceil((x1 - x0) / a)) + 4
        ny = int(math.ceil((y1 - y0) / a2[1])) + 4
        for i in range(-ny, nx + 2):
            for j in range(-2, ny + 2):
                base = np.array([x0, y0]) + i * a1 + j * a2
                if x0 <= base[0] < x1 - 1e-6 and y0 <= base[1] < y1 - 1e-6:
                    pts.append([base[0], base[1], z_mid])
                    els.append("Mo")
                s_xy = base + np.array([0.0, bond])
                if x0 <= s_xy[0] < x1 - 1e-6 and y0 <= s_xy[1] < y1 - 1e-6:
                    pts.append([s_xy[0], s_xy[1], z_mid + dz])
                    els.append("S")
                    pts.append([s_xy[0], s_xy[1], z_mid - dz])
                    els.append("S")
        return self.add(pts, els, group=group, role=role, clean=clean)

    def add_nanotube(self, center, radius, length, axis="x", bond=1.44, elements=("C", "C"), group="tube", role="2d"):
        c = np.asarray(center, dtype=float)
        circ = 2.0 * math.pi * radius
        n_theta = max(8, int(round(circ / (math.sqrt(3.0) * bond))))
        d_axial = 1.5 * bond
        n_ax = max(6, int(round(length / d_axial)))
        pts, els = [], []
        for j in range(n_ax):
            ax_coord = -0.5 * length + (j + 0.25) * d_axial
            shift = 0.5 if (j % 2 == 1) else 0.0
            for i in range(n_theta):
                th0 = 2.0 * math.pi * (i + shift) / n_theta
                th1 = 2.0 * math.pi * (i + shift + 0.33) / n_theta
                for k, (th, da) in enumerate(((th0, 0.0), (th1, 0.5 * bond))):
                    u = radius * math.cos(th)
                    v = radius * math.sin(th)
                    w = ax_coord + da
                    if axis == "x":
                        pts.append([c[0] + w, c[1] + u, c[2] + v])
                    elif axis == "y":
                        pts.append([c[0] + u, c[1] + w, c[2] + v])
                    else:
                        pts.append([c[0] + u, c[1] + v, c[2] + w])
                    els.append(elements[k % len(elements)])
        return self.add(pts, els, group=group, role=role, clean=1.1)

    def add_water_droplet(self, center, radius, spacing=3.15, group="water", role="fluid"):
        c = np.asarray(center, dtype=float)
        r = float(radius)
        xs = np.arange(c[0] - r, c[0] + r + 0.01, spacing)
        ys = np.arange(c[1] - r, c[1] + r + 0.01, spacing)
        zs = np.arange(c[2] - r, c[2] + r + 0.01, spacing)
        pts, els, mols, qs = [], [], [], []
        bond_oh = 0.96
        half_ang = math.radians(52.26)
        for x in xs:
            for y in ys:
                for z in zs:
                    o = np.array([x, y, z])
                    if np.linalg.norm(o - c) <= r - 0.8:
                        mid = self.new_mol()
                        h1 = o + np.array([bond_oh * math.sin(half_ang), 0.0, bond_oh * math.cos(half_ang)])
                        h2 = o + np.array([-bond_oh * math.sin(half_ang), 0.0, bond_oh * math.cos(half_ang)])
                        pts.extend([o, h1, h2])
                        els.extend(["O", "H", "H"])
                        mols.extend([mid, mid, mid])
                        qs.extend([0.0, 0.0, 0.0])
        mapping = self.add(pts, els, group=group, role=role, mol=mols, charges=qs, clean=1.4)
        for k in range(0, len(pts), 3):
            if k in mapping and (k + 1) in mapping and (k + 2) in mapping:
                io, ih1, ih2 = mapping[k], mapping[k + 1], mapping[k + 2]
                self.bonds.append((io, ih1, 15.0, 0.96))
                self.bonds.append((io, ih2, 15.0, 0.96))
                self.angles.append((ih1, io, ih2, 3.0, 104.52))
        return len(mapping)

    def add_amorphous_block(self, lo, hi, elements, spacing=2.35, group="work", role="solid"):
        lo = np.asarray(lo, dtype=float)
        hi = np.asarray(hi, dtype=float)
        xs = np.arange(lo[0] + 0.5 * spacing, hi[0] - 0.3 * spacing, spacing)
        ys = np.arange(lo[1] + 0.5 * spacing, hi[1] - 0.3 * spacing, spacing)
        zs = np.arange(lo[2] + 0.5 * spacing, hi[2] - 0.3 * spacing, spacing)
        pts = []
        for x in xs:
            for y in ys:
                for z in zs:
                    jitter = self.rng.uniform(-0.18 * spacing, 0.18 * spacing, size=3)
                    p = np.clip(np.array([x, y, z]) + jitter, lo + 0.6, hi - 0.6)
                    pts.append(p)
        labels = self.alloy(len(pts), elements)
        return self.add(pts, labels, group=group, role=role, clean=1.35)


# =====================================================================
# Section A: Modeling & Basic MD Analysis Methods (ms_01 - ms_06)
# =====================================================================

def build_01_hex_twin_polycrystal(m: System):
    s = m.s
    metal = m.p["metal"]
    g_nm = float(m.p["grain_size_nm"])
    with_twin = m.p["with_twin"] == "yes"
    d_hex = max(14.0, min(28.0, g_nm * 3.5)) * s
    lx = 2.0 * d_hex
    ly = math.sqrt(3.0) * d_hex
    lz = 16.0 * s
    m.box = np.array([lx, ly, lz])
    m.boundary = "p p p"
    centers = [
        (0.25 * lx, 0.25 * ly, 0.0),
        (0.75 * lx, 0.25 * ly, 0.42),
        (0.50 * lx, 0.75 * ly, 0.85),
        (0.00 * lx, 0.75 * ly, 1.25),
    ]
    pts_all, els_all = [], []
    for gx, gy, ang in centers:
        p_c, e_c = m.crystal([0, 0, 0], [lx, ly, lz], metal, angle=ang, origin=[gx, gy, 0.0])
        if len(p_c) == 0:
            continue
        dx = p_c[:, 0] - gx
        dx -= np.round(dx / lx) * lx
        dy = p_c[:, 1] - gy
        dy -= np.round(dy / ly) * ly
        d_self = dx * dx + dy * dy
        keep = np.ones(len(p_c), dtype=bool)
        for ox, oy, _ in centers:
            if (ox, oy) == (gx, gy):
                continue
            ddx = p_c[:, 0] - ox
            ddx -= np.round(ddx / lx) * lx
            ddy = p_c[:, 1] - oy
            ddy -= np.round(ddy / ly) * ly
            keep &= d_self <= (ddx * ddx + ddy * ddy) + 1e-6
        if with_twin:
            p_sel = p_c[keep]
            e_sel = [e_c[i] for i in np.flatnonzero(keep)]
            lower = p_sel[:, 2] < 0.5 * lz
            p_lo = p_sel[lower]
            e_lo = [e_sel[i] for i in np.flatnonzero(lower)]
            p_hi = p_lo.copy()
            p_hi[:, 2] = lz - p_lo[:, 2] - 0.1
            mask_hi = (p_hi[:, 2] >= 0.5 * lz + 0.8) & (p_hi[:, 2] < lz - 0.5)
            pts_all.append(np.vstack([p_lo, p_hi[mask_hi]]))
            els_all.extend(e_lo + [e_lo[i] for i in np.flatnonzero(mask_hi)])
        else:
            pts_all.append(p_c[keep])
            els_all.extend([e_c[i] for i in np.flatnonzero(keep)])
    m.add(np.vstack(pts_all), els_all, group="work", role="solid", clean=1.6)
    t = float(m.p["temperature"])
    n = int(m.p["steps"])
    m.commands = [
        f"velocity mobile create {f(t)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        f"fix eq mobile npt temp {f(t)} {f(t)} 0.1 iso 0.0 0.0 1.0",
        "compute cna all cna/atom 3.1",
        f"run {n}",
    ]
    m.notes.append(f"六边形柱状多晶（晶粒标称 {g_nm} nm，孪晶={m.p['with_twin']}，元素={metal}）。")


def build_02_gradient_polycrystal(m: System):
    s = m.s
    metal = m.p["metal"]
    lx, ly, lz = 30.0 * s, 20.0 * s, 36.0 * s
    m.box = np.array([lx, ly, lz])
    m.boundary = "p p p"
    layer_specs = [
        (0.0, lz / 3.0, 4, "fine_grain"),
        (lz / 3.0, 2.0 * lz / 3.0, 2, "mid_grain"),
        (2.0 * lz / 3.0, lz, 1, "coarse_grain"),
    ]
    for z0, z1, n_grains, grp in layer_specs:
        seeds = [(lx * (k + 0.5) / n_grains, ly * (0.3 + 0.4 * (k % 2)), 0.37 * k + 0.15 * n_grains)
                 for k in range(n_grains)]
        for gx, gy, ang in seeds:
            pts, els = m.crystal([0, 0, z0], [lx, ly, z1], metal, angle=ang, origin=[gx, gy, z0])
            if len(pts) == 0:
                continue
            dx = pts[:, 0] - gx
            dx -= np.round(dx / lx) * lx
            dy = pts[:, 1] - gy
            dy -= np.round(dy / ly) * ly
            d_self = dx * dx + dy * dy
            keep = np.ones(len(pts), dtype=bool)
            for ox, oy, _ in seeds:
                if (ox, oy) == (gx, gy):
                    continue
                ddx = pts[:, 0] - ox
                ddx -= np.round(ddx / lx) * lx
                ddy = pts[:, 1] - oy
                ddy -= np.round(ddy / ly) * ly
                keep &= d_self <= (ddx * ddx + ddy * ddy) + 1e-6
            m.add(pts[keep], [els[i] for i in np.flatnonzero(keep)], group=grp, role="solid", clean=1.65)
    t = float(m.p["temperature"])
    n = int(m.p["steps"])
    m.commands = [
        f"velocity mobile create {f(t)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        f"fix eq mobile npt temp {f(t)} {f(t)} 0.1 iso 0.0 0.0 1.0",
        f"run {n}",
    ]
    m.notes.append(f"沿 Z 向三层梯度晶粒尺寸多晶（细晶-中晶-粗晶，材料={metal}）。")


def build_03_metal_compound_overlayer(m: System):
    s = m.s
    sub = m.p["substrate_metal"]
    comp = m.p["overlayer_compound"]
    layers = int(m.p["overlayer_layers"])
    lx, ly = 24.0 * s, 24.0 * s
    z_sub = 14.0 * s
    dz_comp = max(3.5, layers * 2.1) * s
    m.box = np.array([lx, ly, z_sub + dz_comp + 16.0 * s])
    m.boundary = "p p f"
    m.block([0, 0, 1.0], [lx, ly, z_sub], sub, group="work")
    m.block([0, 0, z_sub + 2.0], [lx, ly, z_sub + 2.0 + dz_comp], comp, group="overlayer", clean=1.6)
    m.split_layers_z(4.0, 7.0, source="work")
    t = float(m.p["temperature"])
    n = int(m.p["steps"])
    m.commands = [
        f"velocity mobile create {f(t)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        f"fix nvt_run mobile nvt temp {f(t)} {f(t)} 0.1",
        f"run {n}",
    ]
    m.notes.append(f"单质金属基底({sub})表面铺设金属化合物({comp})原子层，层数={layers}。")


def build_04_patterned_cylinder_indentation(m: System):
    s = m.s
    metal = m.p["metal"]
    pr = float(m.p["pattern_radius"]) * s
    ph = float(m.p["pattern_height"]) * s
    lx, ly = 32.0 * s, 32.0 * s
    z_base = 12.0 * s
    r_ind = 5.0 * s
    m.box = np.array([lx, ly, z_base + ph + 2.0 * r_ind + 18.0 * s])
    m.boundary = "p p f"
    m.block([0, 0, 1.0], [lx, ly, z_base], metal, group="work")
    for cx in (0.25 * lx, 0.75 * lx):
        for cy in (0.25 * ly, 0.75 * ly):
            m.cylinder_z((cx, cy), z_base - 0.1, z_base + ph, pr, metal, group="work", clean=1.5)
    m.split_layers_z(3.5, 6.5, source="work")
    z_ind_c = z_base + ph + r_ind + 2.2
    m.sphere([0.5 * lx, 0.5 * ly, z_ind_c], r_ind, "C", group="indenter", role="rigid", clean=1.5)
    m.moving.append("indenter")
    t = float(m.p["temperature"])
    n = int(m.p["steps"])
    vz = -float(m.p["indent_vel"])
    m.commands = [
        f"velocity mobile create {f(t)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        f"fix nvt_th thermo nvt temp {f(t)} {f(t)} 0.1",
        "fix nve_wk work nve",
        f"fix move_ind indenter move linear 0.0 0.0 {f(vz)}",
        "compute fz_ind indenter reduce sum fz",
        "fix log_f all ave/time 1 1 __OUT_EVERY__ c_fz_ind file indent_force.dat",
        f"run {n}",
    ]
    m.notes.append("圆柱花纹基底建模与刚性压头纳米压痕。")


def build_05_dynamic_region_atom_count(m: System):
    s = m.s
    lx, ly, lz = 26.0 * s, 26.0 * s, 26.0 * s
    m.box = np.array([lx, ly, lz])
    m.boundary = "p p p"
    m.block([0, 0, 0], [lx, ly, lz], "CuTa", group="work")
    t = float(m.p["temperature"])
    n = int(m.p["steps"])
    m.commands = [
        f"velocity mobile create {f(t)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        f"region probe_box block {f(0.25*lx)} {f(0.75*lx)} {f(0.25*ly)} {f(0.75*ly)} {f(0.25*lz)} {f(0.75*lz)} units box",
        "group probe_dyn dynamic all region probe_box every 1",
        "group type1_grp type 1",
        "group type1_in_probe dynamic type1_grp region probe_box every 1",
        "variable n_probe equal count(probe_dyn)",
        "variable n_t1_probe equal count(type1_in_probe)",
        "variable n_t1_total equal count(type1_grp)",
        "fix cnt_log all ave/time 1 1 __OUT_EVERY__ v_n_probe v_n_t1_probe v_n_t1_total file region_counts.dat",
        f"fix eq mobile nvt temp {f(t)} {f(t)} 0.1",
        f"run {n}",
    ]
    m.notes.append("演示 group ... dynamic 动态区域原子计数与指定原子类型计数输出至 region_counts.dat。")


def build_06_layered_density_profile(m: System):
    s = m.s
    lx, ly, lz = 24.0 * s, 24.0 * s, 40.0 * s
    m.box = np.array([lx, ly, lz])
    m.boundary = "p p p"
    m.block([0, 0, 2.0], [lx, ly, 12.0 * s], "Cu", group="work")
    m.add_water_droplet([0.5 * lx, 0.5 * ly, 12.0 * s + 9.0 * s], 7.5 * s, group="water")
    m.split_layers_z(4.5, None, source="work")
    bin_w = float(m.p["bin_width"])
    t = float(m.p["temperature"])
    n = int(m.p["steps"])
    m.commands = [
        f"velocity mobile create {f(t)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        f"compute zbins all chunk/atom bin/1d z lower {f(bin_w)} units box",
        "fix dens_out all ave/chunk 1 5 5 zbins density/number density/mass file density_profile.dat",
        f"fix eq mobile nvt temp {f(t)} {f(t)} 0.1",
        f"run {n}",
    ]
    m.notes.append(f"基于 compute chunk/atom + fix ave/chunk 统计沿 Z 方向分层数密度与质量密度（bin={bin_w} Å）。")


# =====================================================================
# Section B: Indentation, Cutting, Friction & Lubrication (ms_07 - ms_18)
# =====================================================================

def build_07_diamond_cutting_gan(m: System):
    s = m.s
    lx, ly, lz = 44.0 * s, 16.0 * s, 32.0 * s
    m.box = np.array([lx, ly, lz])
    m.boundary = "s p f"
    m.block([2.0, 0.0, 1.0], [34.0 * s, ly, 15.0 * s], "GaN", group="work")
    m.split_layers_z(3.5, 6.5, source="work")
    m.block([35.5 * s, 2.0, 11.5 * s], [42.0 * s, ly - 2.0, 20.0 * s], "C", group="tool", role="rigid", clean=1.5)
    m.moving.append("tool")
    t = float(m.p["temperature"])
    n = int(m.p["steps"])
    vx = -float(m.p["cut_speed"])
    m.commands = [
        f"velocity mobile create {f(t)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        "compute peratom_stress work stress/atom NULL",
        "compute vm_sum work reduce sum c_peratom_stress[1] c_peratom_stress[2] c_peratom_stress[3]",
        f"fix th thermo nvt temp {f(t)} {f(t)} 0.1",
        "fix wk work nve",
        f"fix cut tool move linear {f(vx)} 0.0 0.0",
        "fix stress_log all ave/time 1 1 __OUT_EVERY__ c_vm_sum[1] c_vm_sum[2] c_vm_sum[3] file gan_cutting_stress.dat",
        f"run {n}",
    ]
    m.notes.append("金刚石刀具切削宽禁带半导体 GaN，输出原子应力张量分量。")


def build_08_wbg_multi_indenter(m: System):
    s = m.s
    mat = m.p["material"]
    shape = m.p["indenter_shape"]
    patterned = m.p["patterned"] == "yes"
    lx, ly = 32.0 * s, 32.0 * s
    z_sub = 13.0 * s
    m.box = np.array([lx, ly, z_sub + 26.0 * s])
    m.boundary = "p p f"
    m.block([0, 0, 1.0], [lx, ly, z_sub], mat, group="work")
    if patterned:
        m.cylinder_z((0.5 * lx, 0.5 * ly), z_sub - 0.1, z_sub + 3.0 * s, 5.0 * s, mat, group="work", clean=1.5)
    m.split_layers_z(3.5, 6.5, source="work")
    z_tip = z_sub + (5.2 * s if patterned else 2.2)
    cx, cy = 0.5 * lx, 0.5 * ly
    if shape == "sphere":
        m.sphere([cx, cy, z_tip + 5.0 * s], 5.0 * s, "C", group="indenter", role="rigid", clean=1.4)
    elif shape == "cyl_cone":
        m.block([cx - 5.5 * s, cy - 5.5 * s, z_tip], [cx + 5.5 * s, cy + 5.5 * s, z_tip + 10.0 * s], "C",
                group="indenter", role="rigid", center=[cx, cy, z_tip],
                shape=lambda q: (q[:, 2] >= 0) & (
                    ((q[:, 2] <= 5.0 * s) & (np.sqrt(q[:, 0]**2 + q[:, 1]**2) <= 1.2 + 0.75 * q[:, 2])) |
                    ((q[:, 2] > 5.0 * s) & (np.sqrt(q[:, 0]**2 + q[:, 1]**2) <= 5.0 * s))
                ), clean=1.4)
    else:
        m.block([cx - 4.5 * s, cy - 4.5 * s, z_tip + 2.5 * s], [cx + 4.5 * s, cy + 4.5 * s, z_tip + 9.5 * s],
                "C", group="indenter", role="rigid", clean=1.4)
        m.sphere([cx, cy, z_tip + 3.5 * s], 3.5 * s, "C", group="indenter", role="rigid", clean=1.4)
    m.moving.append("indenter")
    t = float(m.p["temperature"])
    n = int(m.p["steps"])
    m.commands = [
        f"velocity mobile create {f(t)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        f"fix th thermo nvt temp {f(t)} {f(t)} 0.1",
        "fix wk work nve",
        "fix load indenter move linear 0.0 0.0 -0.4",
        "compute fz indenter reduce sum fz",
        "fix flog all ave/time 1 1 __OUT_EVERY__ c_fz file indenter_load.dat",
        f"run {n}",
    ]
    m.notes.append(f"宽禁带半导体({mat})多形状压头({shape})纳米压痕，花纹基底={m.p['patterned']}。")


def build_09_patterned_substrate_cutting(m: System):
    s = m.s
    lx, ly, lz = 44.0 * s, 16.0 * s, 30.0 * s
    m.box = np.array([lx, ly, lz])
    m.boundary = "s p f"
    m.block([2.0, 0.0, 1.0], [34.0 * s, ly, 12.0 * s], "Cu", group="work")
    for rx in (8.0 * s, 18.0 * s, 28.0 * s):
        m.block([rx - 2.2 * s, 0.0, 11.9 * s], [rx + 2.2 * s, ly, 15.0 * s], "Cu", group="work", clean=1.5)
    m.split_layers_z(3.5, 6.5, source="work")
    m.block([36.0 * s, 2.0, 12.5 * s], [42.0 * s, ly - 2.0, 20.0 * s], "C", group="tool", role="rigid", clean=1.5)
    m.moving.append("tool")
    t = float(m.p["temperature"])
    n = int(m.p["steps"])
    m.commands = [
        f"velocity mobile create {f(t)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        f"fix th thermo nvt temp {f(t)} {f(t)} 0.1",
        "fix wk work nve",
        "fix cut tool move linear -0.8 0.0 0.0",
        "compute fx tool reduce sum fx",
        "fix cutlog all ave/time 1 1 __OUT_EVERY__ c_fx file pattern_cut_force.dat",
        f"run {n}",
    ]
    m.notes.append("花纹基底三层控温（固定层/恒温层/牛顿层）纳米切削。")


def build_10_metal_graphene_composite_indenter(m: System):
    s = m.s
    lx, ly = 32.0 * s, 32.0 * s
    z_sub = 11.0 * s
    m.box = np.array([lx, ly, z_sub + 28.0 * s])
    m.boundary = "p p f"
    m.block([0, 0, 1.0], [lx, ly, z_sub], "Cu", group="work")
    m.add_sheet_2d((0.5, 0.5), (lx - 0.5, ly - 0.5), z_sub + 2.4, bond=1.42, elements=("C", "C"), group="graphene", role="2d")
    m.split_layers_z(3.5, 6.0, source="work")
    cx, cy, z0 = 0.5 * lx, 0.5 * ly, z_sub + 5.2
    shell_t = float(m.p["shell_thickness"]) * s
    def hollow_cone_sphere(q):
        r_xy = np.sqrt(q[:, 0]**2 + q[:, 1]**2)
        in_sphere = (q[:, 0]**2 + q[:, 1]**2 + (q[:, 2] - 4.5*s)**2) <= (4.5*s)**2
        out_sphere_core = (q[:, 0]**2 + q[:, 1]**2 + (q[:, 2] - 4.5*s)**2) >= max(0.5, 4.5*s - shell_t)**2
        in_cone = (q[:, 2] >= 4.5*s) & (q[:, 2] <= 11.0*s) & (r_xy <= 4.5*s + 0.35*(q[:, 2] - 4.5*s))
        out_cone_core = r_xy >= np.maximum(0.5, 4.5*s + 0.35*(q[:, 2] - 4.5*s) - shell_t)
        return (in_sphere & out_sphere_core) | (in_cone & out_cone_core)
    m.block([cx - 8.0 * s, cy - 8.0 * s, z0], [cx + 8.0 * s, cy + 8.0 * s, z0 + 11.5 * s],
            "C", group="indenter", role="rigid", center=[cx, cy, z0], shape=hollow_cone_sphere, clean=1.4)
    m.moving.append("indenter")
    t = float(m.p["temperature"])
    n = int(m.p["steps"])
    m.commands = [
        f"velocity mobile create {f(t)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        f"fix th thermo nvt temp {f(t)} {f(t)} 0.1",
        "fix wk work nve",
        "fix gr graphene nve",
        "fix load indenter move linear 0.0 0.0 -0.35",
        f"run {n}",
    ]
    m.notes.append("金属+石墨烯表面组合空心压头（cone+sphere 并集挖空壳体）纳米压痕。")


def build_11_rake_angle_cutting(m: System):
    s = m.s
    rake = float(m.p["rake_angle_deg"])
    lx, ly, lz = 44.0 * s, 16.0 * s, 30.0 * s
    m.box = np.array([lx, ly, lz])
    m.boundary = "s p f"
    m.block([2.0, 0.0, 1.0], [33.0 * s, ly, 14.0 * s], "Cu", group="work")
    m.split_layers_z(3.5, 6.5, source="work")
    tan_a = math.tan(math.radians(rake))
    x0, z0 = 35.0 * s, 11.5 * s
    def tool_shape(q):
        return (q[:, 2] >= 0.0) & (q[:, 2] <= 8.0 * s) & (q[:, 0] >= q[:, 2] * tan_a) & (q[:, 0] <= 6.5 * s + q[:, 2] * tan_a)
    m.block([x0 - 2.0, 2.0, z0], [x0 + 10.0 * s, ly - 2.0, z0 + 8.5 * s],
            "C", group="tool", role="rigid", center=[x0, 0.5 * ly, z0], shape=tool_shape, clean=1.4)
    m.moving.append("tool")
    t = float(m.p["temperature"])
    n = int(m.p["steps"])
    m.commands = [
        f"velocity mobile create {f(t)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        f"fix th thermo nvt temp {f(t)} {f(t)} 0.1",
        "fix wk work nve",
        "fix cut tool move linear -0.8 0.0 0.0",
        "compute fx tool reduce sum fx",
        "compute fz tool reduce sum fz",
        "fix cutlog all ave/time 1 1 __OUT_EVERY__ c_fx c_fz file rake_cutting_force.dat",
        f"run {n}",
    ]
    m.notes.append(f"不同前角刀具切削对比，当前前角={rake}°。")


def build_12_l_tool_hea_cutting(m: System):
    s = m.s
    lx, ly, lz = 44.0 * s, 16.0 * s, 30.0 * s
    m.box = np.array([lx, ly, lz])
    m.boundary = "s p f"
    m.block([2.0, 0.0, 1.0], [33.0 * s, ly, 14.0 * s], "HEA", group="work")
    m.split_layers_z(3.5, 6.5, source="work")
    x0, z0 = 35.0 * s, 11.5 * s
    def l_shape(q):
        vert = (q[:, 0] >= 0.0) & (q[:, 0] <= 3.0 * s) & (q[:, 2] >= 0.0) & (q[:, 2] <= 8.5 * s)
        horiz = (q[:, 0] >= 0.0) & (q[:, 0] <= 7.0 * s) & (q[:, 2] >= 0.0) & (q[:, 2] <= 3.0 * s)
        return vert | horiz
    m.block([x0, 2.0, z0], [x0 + 7.5 * s, ly - 2.0, z0 + 9.0 * s],
            "C", group="tool", role="rigid", center=[x0, 0.5 * ly, z0], shape=l_shape, clean=1.4)
    m.moving.append("tool")
    t = float(m.p["temperature"])
    n = int(m.p["steps"])
    m.commands = [
        f"velocity mobile create {f(t)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        f"fix th thermo nvt temp {f(t)} {f(t)} 0.1",
        "fix wk work nve",
        "fix cut tool move linear -0.8 0.0 0.0",
        "compute fx tool reduce sum fx",
        "fix flog all ave/time 1 1 __OUT_EVERY__ c_fx file l_tool_hea_force.dat",
        f"run {n}",
    ]
    m.notes.append("L 形金刚石刀具切削 CrMnFeCoNi 高熵合金。")


def build_13_ws2_coated_cu_indent_scratch(m: System):
    s = m.s
    coated = m.p["coating_mode"] == "coated"
    load_mode = m.p["load_mode"]
    lx, ly = 34.0 * s, 22.0 * s
    z_sub = 11.0 * s
    m.box = np.array([lx, ly, z_sub + 24.0 * s])
    m.boundary = "p p f"
    m.block([0, 0, 1.0], [lx, ly, z_sub], "Cu", group="work")
    z_top = z_sub
    if coated:
        m.add_mos2_layer((0.5, 0.5), (lx - 0.5, ly - 0.5), z_sub + 3.2, bond=1.84, dz=1.55, group="coating", role="2d")
        for i in range(len(m.elements)):
            if m.groups[i] == "coating" and m.elements[i] == "Mo":
                m.elements[i] = "W"
        z_top = z_sub + 5.0
    m.split_layers_z(3.5, 6.0, source="work")
    r_ind = 4.5 * s
    m.sphere([0.35 * lx, 0.5 * ly, z_top + r_ind + 2.0], r_ind, "C", group="indenter", role="rigid", clean=1.4)
    m.moving.append("indenter")
    t = float(m.p["temperature"])
    n = int(m.p["steps"])
    n1 = max(5, n // 2)
    cmds = [
        f"velocity mobile create {f(t)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        f"fix th thermo nvt temp {f(t)} {f(t)} 0.1",
        "fix wk work nve",
    ]
    if coated:
        cmds.append("fix ct coating nve")
    cmds += [
        "fix load indenter move linear 0.0 0.0 -0.35",
        f"run {n1}",
        "unfix load",
    ]
    if load_mode == "indent_scratch":
        cmds += [
            "fix scratch indenter move linear 0.6 0.0 0.0",
            f"run {n - n1}",
        ]
    else:
        cmds += [
            "fix unload indenter move linear 0.0 0.0 0.35",
            f"run {n - n1}",
        ]
    m.commands = cmds
    m.notes.append(f"WS2 涂层铜基底纳米压痕与划痕（coating={m.p['coating_mode']}，mode={load_mode}）。")


def build_14_rotating_tool_fe_indent_scratch(m: System):
    s = m.s
    mode = m.p["tool_mode"]
    omega = float(m.p["omega_rad_ps"])
    lx, ly = 34.0 * s, 22.0 * s
    z_sub = 11.0 * s
    m.box = np.array([lx, ly, z_sub + 24.0 * s])
    m.boundary = "p p f"
    m.block([0, 0, 1.0], [lx, ly, z_sub], "Fe", group="work")
    m.split_layers_z(3.5, 6.0, source="work")
    r_ind = 4.5 * s
    cx, cy, cz = 0.4 * lx, 0.5 * ly, z_sub + r_ind + 2.0
    m.sphere([cx, cy, cz], r_ind, "C", group="tool", role="rigid", clean=1.4)
    m.moving.append("tool")
    t = float(m.p["temperature"])
    n = int(m.p["steps"])
    period = max(0.5, 2.0 * math.pi / max(0.05, omega))
    if mode == "drill":
        move_cmd = f"fix rot tool move rotate {f(cx)} {f(cy)} {f(cz)} 0.0 0.0 1.0 {f(period)}"
    else:
        move_cmd = f"fix rot tool move rotate {f(cx)} {f(cy)} {f(cz)} 0.0 1.0 0.0 {f(period)}"
    m.commands = [
        f"velocity mobile create {f(t)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        f"fix th thermo nvt temp {f(t)} {f(t)} 0.1",
        "fix wk work nve",
        move_cmd,
        f"run {n}",
    ]
    m.notes.append(f"旋转刀具对 Fe 基底压痕/划伤（模式={mode}，角速度={omega} rad/ps）。")


def build_15_nicocr_hold_indent_mc(m: System):
    s = m.s
    lx, ly = 28.0 * s, 28.0 * s
    z_sub = 12.0 * s
    m.box = np.array([lx, ly, z_sub + 22.0 * s])
    m.boundary = "p p f"
    m.block([0, 0, 1.0], [lx, ly, z_sub], "NiCoCr", group="work")
    m.split_layers_z(3.5, 6.0, source="work")
    r_ind = 4.5 * s
    m.sphere([0.5 * lx, 0.5 * ly, z_sub + r_ind + 2.0], r_ind, "C", group="indenter", role="rigid", clean=1.4)
    m.moving.append("indenter")
    t = float(m.p["temperature"])
    n = int(m.p["steps"])
    n_mc = max(10, n // 3)
    n_in = max(10, n // 3)
    n_hold = max(10, n - n_mc - n_in)
    m.extra["mc_swap_work_types"] = True
    m.commands = [
        f"velocity mobile create {f(t)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        f"fix th thermo nvt temp {f(t)} {f(t)} 0.1",
        "fix wk work nve",
        "__MC_SWAP_LINE__",
        f"run {n_mc}",
        "unfix mc_sro",
        "fix indent_in indenter move linear 0.0 0.0 -0.35",
        f"run {n_in}",
        "unfix indent_in",
        "fix indent_hold indenter move linear 0.0 0.0 0.0",
        f"run {n_hold}",
    ]
    m.notes.append("NiCoCr 中熵合金 MC-MD（fix atom/swap）短程有序退火 + 压入 + 保载压痕。")


def build_16_2d_heterostructure_sliding(m: System):
    s = m.s
    pair = m.p["hetero_pair"]
    lx, ly = 26.0 * s, 24.0 * s
    m.box = np.array([lx, ly, 24.0 * s])
    m.boundary = "p p f"
    if pair == "mos2_graphene":
        m.add_sheet_2d((0.5, 0.5), (lx - 0.5, ly - 0.5), 5.0, bond=1.42, elements=("C", "C"), group="bottom", role="fixed")
        m.add_mos2_layer((0.5, 0.5), (lx - 0.5, ly - 0.5), 10.5, bond=1.84, dz=1.55, group="slider", role="2d")
    elif pair == "graphene_hbn":
        m.add_sheet_2d((0.5, 0.5), (lx - 0.5, ly - 0.5), 5.0, bond=1.45, elements=("B", "N"), group="bottom", role="fixed")
        m.add_sheet_2d((0.5, 0.5), (lx - 0.5, ly - 0.5), 8.6, bond=1.42, elements=("C", "C"), group="slider", role="2d")
    else:
        m.add_sheet_2d((0.5, 0.5), (lx - 0.5, ly - 0.5), 5.0, bond=1.45, elements=("B", "N"), group="bottom", role="fixed")
        m.add_mos2_layer((0.5, 0.5), (lx - 0.5, ly - 0.5), 10.5, bond=1.84, dz=1.55, group="slider", role="2d")
    m.fixed.append("bottom")
    m.moving.append("slider")
    t = float(m.p["temperature"])
    n = int(m.p["steps"])
    m.commands = [
        f"velocity slider create {f(t)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        "fix slide slider move linear 0.5 0.0 0.0",
        "compute f_lat slider reduce sum fx",
        "compute f_norm slider reduce sum fz",
        "fix fric all ave/time 1 1 __OUT_EVERY__ c_f_lat c_f_norm file hetero_friction.dat",
        f"run {n}",
    ]
    m.notes.append(f"二维异质结({pair})层间范德华滑动与超低摩擦演化。")


def build_17_fe_sac_tribochemistry(m: System):
    s = m.s
    lx, ly, lz = 26.0 * s, 26.0 * s, 32.0 * s
    m.box = np.array([lx, ly, lz])
    m.boundary = "p p f"
    m.block([0, 0, 1.0], [lx, ly, 8.0 * s], "Fe", group="lower_sub")
    m.split_layers_z(3.5, None, source="lower_sub")
    cat_pts = [[(i + 0.5) * lx / 3.0, (j + 0.5) * ly / 3.0, 9.8 * s] for i in range(3) for j in range(3)]
    m.add(cat_pts, "Fe", group="sac_sites", role="solid", clean=1.5)
    m.add_amorphous_block([2.0, 2.0, 11.5 * s], [lx - 2.0, ly - 2.0, 19.0 * s], ["C", "C", "H", "H"], spacing=2.6, group="lubricant", role="fluid")
    m.block([0, 0, 21.0 * s], [lx, ly, 27.0 * s], "Fe", group="upper_slider", role="rigid")
    m.moving.append("upper_slider")
    t = float(m.p["temperature"])
    n = int(m.p["steps"])
    m.commands = [
        f"velocity mobile create {f(t)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        f"fix eq mobile nvt temp {f(t)} {f(t)} 0.1",
        "fix shear upper_slider move linear 0.6 0.0 -0.05",
        f"run {n}",
    ]
    m.notes.append("铁单原子催化润滑剂生成石墨碳摩擦化学自包含教学势能演示（非 ReaxFF 定量反应力场）。")


def build_18_go_mwcnt_nanofluid_lubrication(m: System):
    s = m.s
    lx, ly, lz = 34.0 * s, 26.0 * s, 36.0 * s
    m.box = np.array([lx, ly, lz])
    m.boundary = "p p f"
    m.block([0, 0, 1.0], [lx, ly, 8.0 * s], "Ni", group="work")
    m.split_layers_z(3.5, 6.0, source="work")
    m.add_sheet_2d((4.0 * s, 4.0 * s), (16.0 * s, 20.0 * s), 10.8 * s, bond=1.42, elements=("C", "C"), group="go_sheet", role="2d")
    m.add_nanotube([24.0 * s, 0.5 * ly, 12.8 * s], 2.8 * s, 10.0 * s, axis="y", bond=1.42, elements=("C", "C"), group="mwcnt", role="2d")
    m.add_water_droplet([0.5 * lx, 0.5 * ly, 13.5 * s], 5.5 * s, spacing=3.3, group="fluid", role="fluid")
    m.sphere([0.35 * lx, 0.5 * ly, 23.0 * s], 5.0 * s, "Fe", group="fe_ball", role="rigid", clean=1.5)
    m.moving.append("fe_ball")
    t = float(m.p["temperature"])
    n = int(m.p["steps"])
    m.commands = [
        f"velocity mobile create {f(t)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        f"fix eq mobile nvt temp {f(t)} {f(t)} 0.1",
        "fix slide fe_ball move linear 0.6 0.0 -0.05",
        "compute fx fe_ball reduce sum fx",
        "fix flog all ave/time 1 1 __OUT_EVERY__ c_fx file nanofluid_friction.dat",
        f"run {n}",
    ]
    m.notes.append("氧化石墨烯(GO)+碳纳米管(MWCNT)混合纳米流体润滑下 Fe 球在 Ni 表面滑动。")


# =====================================================================
# Section C: Tensile, Fracture, Dislocation & Loading Variants (ms_19 - ms_33)
# =====================================================================

def build_19_torsion_then_tension(m: System):
    s = m.s
    metal = m.p["metal"]
    lx, ly, lz = 22.0 * s, 22.0 * s, 40.0 * s
    m.box = np.array([lx, ly, lz])
    m.boundary = "f f f"
    cx, cy = 0.5 * lx, 0.5 * ly
    m.cylinder_z((cx, cy), 4.0, lz - 6.0, 6.5 * s, metal, group="work")
    xyz = m.xyz()
    for i in range(len(m.pos)):
        if xyz[i, 2] <= 7.5:
            m.groups[i] = "bot_grip"
            m.roles[i] = "fixed"
        elif xyz[i, 2] >= lz - 9.5:
            m.groups[i] = "top_grip"
            m.roles[i] = "rigid"
    m.fixed.append("bot_grip")
    m.moving.append("top_grip")
    t = float(m.p["temperature"])
    n = int(m.p["steps"])
    n1 = max(5, n // 2)
    m.commands = [
        f"velocity work create {f(t)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        f"fix eq work nvt temp {f(t)} {f(t)} 0.1",
        f"fix twist top_grip move rotate {f(cx)} {f(cy)} {f(lz-7.5)} 0.0 0.0 1.0 20.0",
        f"run {n1}",
        "unfix twist",
        "fix pull top_grip move linear 0.0 0.0 0.25",
        f"run {n - n1}",
    ]
    m.notes.append(f"两阶段复合加载：先绕 Z 轴扭转，再沿 Z 轴单轴拉伸（材料={metal}）。")


def build_20_addtorque_torsion(m: System):
    s = m.s
    metal = m.p["metal"]
    torque = float(m.p["torque_ev"])
    lx, ly, lz = 22.0 * s, 22.0 * s, 36.0 * s
    m.box = np.array([lx, ly, lz])
    m.boundary = "f f f"
    cx, cy = 0.5 * lx, 0.5 * ly
    m.cylinder_z((cx, cy), 4.0, lz - 4.0, 6.5 * s, metal, group="work")
    xyz = m.xyz()
    for i in range(len(m.pos)):
        if xyz[i, 2] <= 7.5:
            m.groups[i] = "bot_grip"
            m.roles[i] = "fixed"
        elif xyz[i, 2] >= lz - 7.5:
            m.groups[i] = "top_grip"
            m.roles[i] = "solid"
    m.fixed.append("bot_grip")
    t = float(m.p["temperature"])
    n = int(m.p["steps"])
    m.commands = [
        f"velocity mobile create {f(t)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        f"fix eq mobile nvt temp {f(t)} {f(t)} 0.1",
        f"fix ext_torq top_grip addtorque 0.0 0.0 {f(torque)}",
        f"run {n}",
    ]
    m.notes.append(f"使用 fix addtorque 对纳米柱上端施加外转矩（Tz={torque} eV）进行扭转加载。")


def build_21_dual_platen_compression(m: System):
    s = m.s
    metal = m.p["metal"]
    lx, ly, lz = 26.0 * s, 26.0 * s, 42.0 * s
    m.box = np.array([lx, ly, lz])
    m.boundary = "p p f"
    m.block([0, 0, 2.0], [lx, ly, 6.0], "C", group="bot_platen", role="rigid")
    m.block([3.0 * s, 3.0 * s, 8.2], [lx - 3.0 * s, ly - 3.0 * s, lz - 8.2], metal, group="work")
    m.block([0, 0, lz - 6.0], [lx, ly, lz - 2.0], "C", group="top_platen", role="rigid")
    m.moving.extend(["bot_platen", "top_platen"])
    t = float(m.p["temperature"])
    n = int(m.p["steps"])
    v = float(m.p["platen_vel"])
    m.commands = [
        f"velocity work create {f(t)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        f"fix eq work nvt temp {f(t)} {f(t)} 0.1",
        f"fix mv_bot bot_platen move linear 0.0 0.0 {f(v)}",
        f"fix mv_top top_platen move linear 0.0 0.0 {f(-v)}",
        "compute ftop top_platen reduce sum fz",
        "fix comp_log all ave/time 1 1 __OUT_EVERY__ c_ftop file dual_platen_force.dat",
        f"run {n}",
    ]
    m.notes.append(f"使用 fix move 驱动上下双刚性压板相向双向压缩 {metal} 试样。")


def build_22_tensile_ensemble_damping(m: System):
    s = m.s
    ens = m.p["ensemble"]
    tdamp = float(m.p["tdamp"])
    pdamp = float(m.p["pdamp"])
    lx, ly, lz = 18.0 * s, 18.0 * s, 32.0 * s
    m.box = np.array([lx, ly, lz])
    m.boundary = "p p p"
    m.block([0, 0, 0], [lx, ly, lz], "Cu", group="work")
    t = float(m.p["temperature"])
    n = int(m.p["steps"])
    if ens == "npt":
        thermo_fix = f"fix tens mobile npt temp {f(t)} {f(t)} {f(tdamp)} x 0.0 0.0 {f(pdamp)} y 0.0 0.0 {f(pdamp)}"
        deform_fix = "fix def all deform 1 z erate 0.002 remap x"
    elif ens == "nvt":
        thermo_fix = f"fix tens mobile nvt temp {f(t)} {f(t)} {f(tdamp)}"
        deform_fix = "fix def all deform 1 z erate 0.002 remap x"
    else:
        thermo_fix = f"fix tens mobile nvt temp {f(t)} {f(t)} {f(tdamp)}"
        deform_fix = "fix def all deform 1 z erate 0.002 x volume y volume remap x"
    m.commands = [
        f"velocity mobile create {f(t)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        thermo_fix,
        deform_fix,
        "variable s_zz equal -pzz/10000.0",
        "fix ss all ave/time 1 1 __OUT_EVERY__ v_s_zz file tensile_stress.dat",
        f"run {n}",
    ]
    m.notes.append(f"拉伸系综与阻尼参数对比（ensemble={ens}, tdamp={tdamp}, pdamp={pdamp}）。")


def build_23_nanolaminated_hea_tension(m: System):
    s = m.s
    lx, ly, lz = 18.0 * s, 18.0 * s, 36.0 * s
    m.box = np.array([lx, ly, lz])
    m.boundary = "p p p"
    # Alternating FCC HEA and BCC Fe-Cr-Ni nanolamellae
    n_layers = 4
    dz = lz / n_layers
    for k in range(n_layers):
        z0, z1 = k * dz, (k + 1) * dz
        if k % 2 == 0:
            m.block([0, 0, z0], [lx, ly, z1], "HEA", group="fcc_layer", clean=1.5)
        else:
            m.block([0, 0, z0], [lx, ly, z1], "Fe", group="bcc_layer", clean=1.5)
    t = float(m.p["temperature"])
    n = int(m.p["steps"])
    m.commands = [
        f"velocity mobile create {f(t)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        f"fix tens mobile npt temp {f(t)} {f(t)} 0.1 x 0.0 0.0 1.0 y 0.0 0.0 1.0",
        "fix def all deform 1 z erate 0.002 remap x",
        f"run {n}",
    ]
    m.notes.append("FCC/BCC 交替纳米层状高熵合金单轴拉伸（理想塑性/超弹性演示）。")


def build_24_sro_hea_cocufenipd_tension(m: System):
    s = m.s
    lx, ly, lz = 18.0 * s, 18.0 * s, 30.0 * s
    m.box = np.array([lx, ly, lz])
    m.boundary = "p p p"
    m.block([0, 0, 0], [lx, ly, lz], "HEA_Pd", group="work")
    t = float(m.p["temperature"])
    n = int(m.p["steps"])
    n_mc = max(10, n // 3)
    m.extra["mc_swap_work_types"] = True
    m.commands = [
        f"velocity mobile create {f(t)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        f"fix eq mobile nvt temp {f(t)} {f(t)} 0.1",
        "__MC_SWAP_LINE__",
        f"run {n_mc}",
        "unfix mc_sro",
        "unfix eq",
        f"fix tens mobile npt temp {f(t)} {f(t)} 0.1 x 0.0 0.0 1.0 y 0.0 0.0 1.0",
        "fix def all deform 1 z erate 0.002 remap x",
        f"run {n - n_mc}",
    ]
    m.notes.append("CoCuFeNiPd 高熵合金 MC 短程有序调控后单轴拉伸。")


def build_25_eutectoid_co_free_mea_tension(m: System):
    s = m.s
    lx, ly, lz = 24.0 * s, 20.0 * s, 32.0 * s
    m.box = np.array([lx, ly, lz])
    m.boundary = "p p p"
    m.block([0, 0, 0], [lx, ly, lz], "CoFreeMEA", group="matrix")
    # Carve two precipitate regions and fill with L12 (Ni3Al-like) and BCC (FeCr-like)
    xyz = m.xyz()
    c1 = np.array([0.32 * lx, 0.5 * ly, 0.35 * lz])
    c2 = np.array([0.68 * lx, 0.5 * ly, 0.68 * lz])
    r_p = 4.2 * s
    rm = np.flatnonzero((np.linalg.norm(xyz - c1, axis=1) < r_p) | (np.linalg.norm(xyz - c2, axis=1) < r_p))
    m.delete(rm)
    m.sphere(c1, r_p - 0.5, ("fcc", ["Ni", "Ni", "Ni", "Al"], 3.56), group="l12_ppt", clean=1.5)
    m.sphere(c2, r_p - 0.5, ("bcc", ["Fe", "Cr"], 2.87), group="bcc_ppt", clean=1.5)
    t = float(m.p["temperature"])
    n = int(m.p["steps"])
    m.commands = [
        f"velocity mobile create {f(t)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        f"fix tens mobile npt temp {f(t)} {f(t)} 0.1 x 0.0 0.0 1.0 y 0.0 0.0 1.0",
        "fix def all deform 1 z erate 0.002 remap x",
        f"run {n}",
    ]
    m.notes.append("含 L12 与 BCC 双相共析析出相的无钴中熵合金（FeNiCrAl）拉伸。")


def build_26_amorphous_oxide_tension(m: System):
    s = m.s
    oxide = m.p["oxide"]
    lx, ly, lz = 20.0 * s, 20.0 * s, 30.0 * s
    m.box = np.array([lx, ly, lz])
    m.boundary = "p p p"
    els = ["Si", "O", "O"] if oxide == "a-SiO2" else ["Al", "Al", "O", "O", "O"]
    m.add_amorphous_block([0.5, 0.5, 0.5], [lx - 0.5, ly - 0.5, lz - 0.5], els, spacing=2.35, group="work")
    t = float(m.p["temperature"])
    n = int(m.p["steps"])
    m.commands = [
        f"velocity mobile create {f(t)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        f"fix tens mobile npt temp {f(t)} {f(t)} 0.1 x 0.0 0.0 1.0 y 0.0 0.0 1.0",
        "fix def all deform 1 z erate 0.002 remap x",
        f"run {n}",
    ]
    m.notes.append(f"非晶氧化物（{oxide}）拉伸塑性变形教学模型。")


def build_27_csh_gel_tension_creep(m: System):
    s = m.s
    mode = m.p["mode"]
    lx, ly, lz = 22.0 * s, 20.0 * s, 30.0 * s
    m.box = np.array([lx, ly, lz])
    m.boundary = "p p p"
    # Layered C-S-H gel skeleton (Ca, Si, O) with interlayer water
    m.add_amorphous_block([0.5, 0.5, 1.0], [lx - 0.5, ly - 0.5, 11.0 * s], ["Ca", "Si", "O", "O"], spacing=2.5, group="csh_bot")
    m.add_amorphous_block([0.5, 0.5, 19.0 * s], [lx - 0.5, ly - 0.5, lz - 1.0], ["Ca", "Si", "O", "O"], spacing=2.5, group="csh_top")
    m.add_water_droplet([0.5 * lx, 0.5 * ly, 15.0 * s], 4.2 * s, spacing=3.2, group="pore_water")
    t = float(m.p["temperature"])
    n = int(m.p["steps"])
    if mode == "tension":
        load_cmds = [
            f"fix tens mobile npt temp {f(t)} {f(t)} 0.1 x 0.0 0.0 1.0 y 0.0 0.0 1.0",
            "fix def all deform 1 z erate 0.002 remap x",
        ]
    else:
        load_cmds = [
            f"fix creep mobile npt temp {f(t)} {f(t)} 0.1 x 0.0 0.0 1.0 y 0.0 0.0 1.0 z -5000.0 -5000.0 1.0",
        ]
    m.commands = [
        f"velocity mobile create {f(t)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        *load_cmds,
        f"run {n}",
    ]
    m.notes.append(f"C-S-H 水泥水化硅酸钙含水凝胶体系（模式={mode}）。")


def build_28_wre_he_bubble_crack(m: System):
    s = m.s
    lx, ly, lz = 36.0 * s, 14.0 * s, 28.0 * s
    m.box = np.array([lx, ly, lz])
    m.boundary = "p p p"
    m.block([0, 0, 0], [lx, ly, lz], "WRe", group="work")
    xyz = m.xyz()
    # Edge crack on left + spherical cavity filled with He bubble ahead of crack tip
    crack = (xyz[:, 0] < 9.0 * s) & (np.abs(xyz[:, 2] - 0.5 * lz) < 2.2 * s)
    bc = np.array([17.0 * s, 0.5 * ly, 0.5 * lz])
    r_bub = 4.0 * s
    bubble = np.linalg.norm(xyz - bc, axis=1) < r_bub
    m.delete(np.flatnonzero(crack | bubble))
    m.sphere(bc, r_bub - 1.2, ("fcc", ["He"], 3.6), group="he_bubble", role="fluid", clean=1.6)
    t = float(m.p["temperature"])
    n = int(m.p["steps"])
    m.commands = [
        f"velocity mobile create {f(t)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        f"fix tens mobile nvt temp {f(t)} {f(t)} 0.1",
        "fix def all deform 1 z erate 0.003 remap x",
        f"run {n}",
    ]
    m.notes.append("W-Re 合金预制裂纹前方含 He 气泡的裂纹扩展与交互作用。")


def build_29_nanocrystalline_graphene_fracture(m: System):
    s = m.s
    lx, ly = 44.0 * s, 30.0 * s
    m.box = np.array([lx, ly, 16.0])
    m.boundary = "p p f"
    # Two misoriented graphene grains meeting at x = lx/2 + central notch
    m.add_sheet_2d((0.5, 0.5), (0.5 * lx - 0.7, ly - 0.5), 8.0, bond=1.42, elements=("C", "C"), group="grain1", role="2d")
    m.add_sheet_2d((0.5 * lx + 0.7, 0.5), (lx - 0.5, ly - 0.5), 8.0, bond=1.45, elements=("C", "C"), group="grain2", role="2d")
    xyz = m.xyz()
    notch = (np.abs(xyz[:, 0] - 0.5 * lx) < 4.5 * s) & (np.abs(xyz[:, 1] - 0.5 * ly) < 1.8 * s)
    m.delete(np.flatnonzero(notch))
    t = float(m.p["temperature"])
    n = int(m.p["steps"])
    m.commands = [
        f"velocity mobile create {f(t)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        f"fix tens mobile nvt temp {f(t)} {f(t)} 0.1",
        "fix def all deform 1 y erate 0.003 remap x",
        f"run {n}",
    ]
    m.notes.append("含晶界与中心缺口的纳米晶石墨烯断裂韧性与强度测试。")


def build_30_sic_graphene_crack_bridging(m: System):
    s = m.s
    lx, ly, lz = 34.0 * s, 16.0 * s, 28.0 * s
    m.box = np.array([lx, ly, lz])
    m.boundary = "p p p"
    m.block([0, 0, 0], [lx, ly, 11.5 * s], "SiC", group="sic_bot")
    m.block([0, 0, 16.5 * s], [lx, ly, lz], "SiC", group="sic_top")
    m.add_sheet_2d((0.5, 0.5), (lx - 0.5, ly - 0.5), 14.0 * s, bond=1.42, elements=("C", "C"), group="graphene_bridge", role="2d")
    xyz = m.xyz()
    # Notch in lower SiC only so graphene bridges the crack
    notch = (np.array(m.groups) == "sic_bot") & (xyz[:, 0] < 10.0 * s) & (xyz[:, 2] > 7.5 * s)
    m.delete(np.flatnonzero(notch))
    t = float(m.p["temperature"])
    n = int(m.p["steps"])
    m.commands = [
        f"velocity mobile create {f(t)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        f"fix tens mobile nvt temp {f(t)} {f(t)} 0.1",
        "fix def all deform 1 z erate 0.0025 remap x",
        f"run {n}",
    ]
    m.notes.append("SiC/石墨烯复合材料中石墨烯片层对裂纹的桥接增韧模型。")


def build_31_hea_crack_tip_amorphization(m: System):
    s = m.s
    lx, ly, lz = 38.0 * s, 14.0 * s, 28.0 * s
    m.box = np.array([lx, ly, lz])
    m.boundary = "p p p"
    m.block([0, 0, 0], [lx, ly, lz], "HEA", group="work")
    xyz = m.xyz()
    crack = (xyz[:, 0] < 11.0 * s) & (np.abs(xyz[:, 2] - 0.5 * lz) < 2.0 * s)
    m.delete(np.flatnonzero(crack))
    t = float(m.p["temperature"])
    n = int(m.p["steps"])
    m.commands = [
        f"velocity mobile create {f(t)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        "compute cna all cna/atom 3.1",
        f"fix tens mobile nvt temp {f(t)} {f(t)} 0.1",
        "fix def all deform 1 z erate 0.003 remap x",
        f"run {n}",
    ]
    m.notes.append("CrMnFeCoNi 高熵合金裂纹尖端晶体→非晶相变演化（配合 CNA 追踪非晶区）。")


def build_32_al_non_schmid_dislocation(m: System):
    s = m.s
    lx, ly, lz = 34.0 * s, 18.0 * s, 28.0 * s
    m.box = np.array([lx, ly, lz])
    m.boundary = "p p f"
    m.block([0, 0, 1.0], [lx, ly, lz - 1.0], "Al", group="work")
    # Introduce an edge-dislocation-like half-plane removal in upper half center
    xyz = m.xyz()
    rm = (xyz[:, 2] > 0.5 * lz) & (np.abs(xyz[:, 0] - 0.5 * lx) < 1.8)
    m.delete(np.flatnonzero(rm))
    xyz = m.xyz()
    for i in range(len(m.pos)):
        if xyz[i, 2] <= 4.0:
            m.groups[i] = "bot_wall"
            m.roles[i] = "fixed"
        elif xyz[i, 2] >= lz - 4.0:
            m.groups[i] = "top_wall"
            m.roles[i] = "solid"
    m.fixed.append("bot_wall")
    tau_s = float(m.p["schmid_force"])
    tau_e = float(m.p["escaig_force"])
    sig_n = float(m.p["normal_force"])
    t = float(m.p["temperature"])
    n = int(m.p["steps"])
    m.commands = [
        f"velocity mobile create {f(t)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        f"fix eq mobile nvt temp {f(t)} {f(t)} 0.1",
        f"fix ns_load top_wall addforce {f(tau_s)} {f(tau_e)} {f(sig_n)}",
        f"run {n}",
    ]
    m.notes.append(f"FCC Al 非 Schmid 应力加载（Schmid fx={tau_s}, Escaig fy={tau_e}, 法向 fz={sig_n} eV/Å）调控位错迁移。")


def build_33_niti_ni4ti3_interface_migration(m: System):
    s = m.s
    lx, ly, lz = 34.0 * s, 18.0 * s, 22.0 * s
    m.box = np.array([lx, ly, lz])
    m.boundary = "p p p"
    # Left austenite (B2 NiTi), right sheared martensite-like NiTi, plus Ni4Ti3 precipitate obstacle
    m.block([0, 0, 0], [0.5 * lx, ly, lz], "NiTi", group="austenite")
    m.block([0.5 * lx, 0, 0], [lx, ly, lz], "NiTi", group="martensite", angle=0.12, origin=[0.5 * lx, 0.5 * ly, 0.5 * lz], clean=1.55)
    xyz = m.xyz()
    pc = np.array([0.62 * lx, 0.5 * ly, 0.5 * lz])
    r_p = 3.8 * s
    m.delete(np.flatnonzero(np.linalg.norm(xyz - pc, axis=1) < r_p))
    m.sphere(pc, r_p - 0.5, ("fcc", ["Ni", "Ni", "Ni", "Ni", "Ti", "Ti", "Ti"], 3.55), group="ni4ti3_ppt", clean=1.5)
    t = float(m.p["temperature"])
    n = int(m.p["steps"])
    m.commands = [
        f"velocity mobile create {f(t)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        f"fix eq mobile npt temp {f(t)} {f(t)} 0.1 y 0.0 0.0 1.0 z 0.0 0.0 1.0",
        "fix drive all deform 1 x erate 0.0015 remap x",
        f"run {n}",
    ]
    m.notes.append("NiTi 形状记忆合金中 Ni4Ti3 析出物对相变界面迁移的阻碍作用模型。")


# =====================================================================
# Section D: Sintering, Nanotubes, Shock, Laser, Deposition, Thermal & Welding (ms_34 - ms_54)
# =====================================================================

def build_34_gan_nanoparticle_sintering(m: System):
    s = m.s
    r = 6.5 * s
    lx, ly, lz = 4.5 * r + 12.0, 3.0 * r + 10.0, 3.0 * r + 10.0
    m.box = np.array([lx, ly, lz])
    m.boundary = "p p p"
    cy, cz = 0.5 * ly, 0.5 * lz
    m.sphere([0.5 * lx - r - 0.6, cy, cz], r, "GaN", group="np1")
    m.sphere([0.5 * lx + r + 0.6, cy, cz], r, "GaN", group="np2", clean=1.5)
    t0 = float(m.p["temperature"])
    t1 = float(m.p["target_temp"])
    n = int(m.p["steps"])
    m.commands = [
        f"velocity mobile create {f(t0)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        f"fix heat mobile nvt temp {f(t0)} {f(t1)} 0.1",
        f"run {n}",
    ]
    m.notes.append(f"GaN 双纳米颗粒升温烧结（{t0} K → {t1} K）。")


def build_35_alsi10mg_nanoparticle_sintering(m: System):
    s = m.s
    ratio = float(m.p["size_ratio"])
    r1 = 6.8 * s
    r2 = max(4.0, r1 * ratio)
    lx, ly, lz = 2.0 * (r1 + r2) + 14.0, 2.5 * max(r1, r2) + 10.0, 2.5 * max(r1, r2) + 10.0
    m.box = np.array([lx, ly, lz])
    m.boundary = "p p p"
    cy, cz = 0.5 * ly, 0.5 * lz
    x1 = 0.5 * lx - r1 - 0.5
    x2 = 0.5 * lx + r2 + 0.5
    m.sphere([x1, cy, cz], r1, "AlSi10Mg", group="np_a")
    m.sphere([x2, cy, cz], r2, "AlSi10Mg", group="np_b", clean=1.5)
    t0 = float(m.p["temperature"])
    t1 = float(m.p["target_temp"])
    n = int(m.p["steps"])
    m.commands = [
        f"velocity mobile create {f(t0)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        f"fix heat mobile nvt temp {f(t0)} {f(t1)} 0.1",
        f"run {n}",
    ]
    m.notes.append(f"AlSi10Mg 纳米颗粒烧结（粒径比={ratio}，{t0} K → {t1} K）。")


def build_36_bnnt_clamped_bending(m: System):
    s = m.s
    lx, ly, lz = 46.0 * s, 24.0 * s, 28.0 * s
    m.box = np.array([lx, ly, lz])
    m.boundary = "f f f"
    m.add_nanotube([0.5 * lx, 0.5 * ly, 0.45 * lz], 4.2 * s, 38.0 * s, axis="x", bond=1.45, elements=("B", "N"), group="bnnt", role="2d")
    xyz = m.xyz()
    for i in range(len(m.pos)):
        if xyz[i, 0] < 8.5 * s or xyz[i, 0] > lx - 8.5 * s:
            m.groups[i] = "clamps"
            m.roles[i] = "fixed"
    m.fixed.append("clamps")
    # Cylindrical indenter above midpoint
    m.sphere([0.5 * lx, 0.5 * ly, 0.45 * lz + 4.2 * s + 4.5 * s + 1.8], 4.0 * s, "C", group="loader", role="rigid", clean=1.4)
    m.moving.append("loader")
    t = float(m.p["temperature"])
    n = int(m.p["steps"])
    m.commands = [
        f"velocity mobile create {f(t)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        f"fix eq mobile nvt temp {f(t)} {f(t)} 0.1",
        "fix bend loader move linear 0.0 0.0 -0.3",
        "compute fz loader reduce sum fz",
        "compute st bnnt stress/atom NULL",
        "compute s_xz bnnt reduce sum c_st[5]",
        "fix blog all ave/time 1 1 __OUT_EVERY__ c_fz c_s_xz file bend_stress.dat",
        f"run {n}",
    ]
    m.notes.append("BN 纳米管两端固定、中点加载弯曲，输出载荷与剪切应力至 bend_stress.dat。")


def build_37_cnt_vdw_collapse(m: System):
    s = m.s
    lx, ly, lz = 30.0 * s, 26.0 * s, 28.0 * s
    m.box = np.array([lx, ly, lz])
    m.boundary = "p p f"
    # Van der Waals encapsulation: bottom & top graphene plates compressing a CNT
    m.add_sheet_2d((0.5, 0.5), (lx - 0.5, ly - 0.5), 4.5, bond=1.42, elements=("C", "C"), group="bot_plate", role="fixed")
    m.add_nanotube([0.5 * lx, 0.5 * ly, 13.5], 5.5 * s, 24.0 * s, axis="x", bond=1.42, elements=("C", "C"), group="cnt", role="2d")
    m.add_sheet_2d((0.5, 0.5), (lx - 0.5, ly - 0.5), 22.5, bond=1.42, elements=("C", "C"), group="top_plate", role="rigid")
    m.fixed.append("bot_plate")
    m.moving.append("top_plate")
    t = float(m.p["temperature"])
    n = int(m.p["steps"])
    m.commands = [
        f"velocity cnt create {f(t)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        f"fix eq cnt nvt temp {f(t)} {f(t)} 0.1",
        "fix press top_plate move linear 0.0 0.0 -0.25",
        f"run {n}",
    ]
    m.notes.append("碳纳米管在范德华封装板局部高压下的径向压扁与塌陷演化。")


def build_38_fe_bullet_graphene_penetration(m: System):
    s = m.s
    lx, ly, lz = 34.0 * s, 34.0 * s, 40.0 * s
    m.box = np.array([lx, ly, lz])
    m.boundary = "p p f"
    m.add_sheet_2d((0.5, 0.5), (lx - 0.5, ly - 0.5), 14.0 * s, bond=1.42, elements=("C", "C"), group="graphene", role="2d")
    xyz = m.xyz()
    for i in range(len(m.pos)):
        if xyz[i, 0] < 3.0 or xyz[i, 0] > lx - 3.0 or xyz[i, 1] < 3.0 or xyz[i, 1] > ly - 3.0:
            m.groups[i] = "edge_fix"
            m.roles[i] = "fixed"
    m.fixed.append("edge_fix")
    # Bullet-shaped Fe projectile (hemisphere nose + cylinder body)
    cx, cy, z0 = 0.5 * lx, 0.5 * ly, 20.0 * s
    rb = 4.0 * s
    m.sphere([cx, cy, z0 + rb], rb, "Fe", group="bullet", clean=1.4)
    m.cylinder_z((cx, cy), z0 + rb, z0 + 2.6 * rb, rb, "Fe", group="bullet", clean=1.4)
    v_imp = -float(m.p["impact_vel"])
    t = float(m.p["temperature"])
    n = int(m.p["steps"])
    m.commands = [
        f"velocity graphene create {f(t)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        f"velocity bullet set 0.0 0.0 {f(v_imp)} units box",
        "fix dyn mobile nve",
        f"run {n}",
    ]
    m.notes.append(f"子弹形 Fe 弹丸高速穿透单层石墨烯（初速度 vz={v_imp} Å/ps）。")


def build_39_crconi_void_spallation(m: System):
    s = m.s
    lx, ly, lz = 18.0 * s, 18.0 * s, 44.0 * s
    m.box = np.array([lx, ly, lz])
    m.boundary = "p p f"
    m.block([0, 0, 2.0], [lx, ly, lz - 4.0], "NiCoCr", group="work")
    xyz = m.xyz()
    # Carve 3 random spherical nanovoids in interior
    void_centers = [
        np.array([0.35 * lx, 0.35 * ly, 0.45 * lz]),
        np.array([0.65 * lx, 0.60 * ly, 0.55 * lz]),
        np.array([0.45 * lx, 0.70 * ly, 0.68 * lz]),
    ]
    mask = np.zeros(len(xyz), dtype=bool)
    for vc in void_centers:
        mask |= np.linalg.norm(xyz - vc, axis=1) < 2.6 * s
    m.delete(np.flatnonzero(mask))
    xyz = m.xyz()
    for i in range(len(m.pos)):
        if xyz[i, 2] < 6.5:
            m.groups[i] = "piston"
            m.roles[i] = "rigid"
    m.moving.append("piston")
    t = float(m.p["temperature"])
    n = int(m.p["steps"])
    n1 = max(5, n // 2)
    m.commands = [
        f"velocity work create {f(t)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        "fix dyn work nve",
        "fix shock piston move linear 0.0 0.0 2.0",
        f"run {n1}",
        "unfix shock",
        "fix release piston move linear 0.0 0.0 0.0",
        f"run {n - n1}",
    ]
    m.notes.append("含随机纳米空洞的 CrCoNi 中熵合金活塞冲击与层裂演化。")


def build_40_cuta_shock_diffraction(m: System):
    s = m.s
    lx, ly, lz = 18.0 * s, 18.0 * s, 36.0 * s
    m.box = np.array([lx, ly, lz])
    m.boundary = "p p p"
    m.block([0, 0, 0], [lx, ly, lz], "CuTa", group="work")
    t = float(m.p["temperature"])
    n = int(m.p["steps"])
    m.extra["xrd_elements"] = True
    m.commands = [
        f"velocity mobile create {f(t)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        "fix dyn mobile nve",
        "fix shock all deform 1 z erate -0.004 remap v",
        "__XRD_COMPUTE_LINE__",
        "fix xrd_out all ave/histo/weight 1 1 __OUT_EVERY__ 30 90 60 c_xrd_all[1] c_xrd_all[2] mode vector file xrd.dat",
        f"run {n}",
    ]
    m.notes.append("纳米晶 Cu-Ta 合金冲击压缩 + 原位 X 射线衍射（compute xrd）分析，输出 xrd.dat。")


def build_41_cluster_irrad_mos2_nanopore(m: System):
    s = m.s
    supported = m.p["support_mode"] == "supported"
    lx, ly, lz = 32.0 * s, 32.0 * s, 36.0 * s
    m.box = np.array([lx, ly, lz])
    m.boundary = "p p f"
    z_mos2 = 14.0 * s
    if supported:
        m.block([0, 0, 1.0], [lx, ly, 8.5 * s], "Si", group="support", role="fixed")
        m.fixed.append("support")
    m.add_mos2_layer((0.5, 0.5), (lx - 0.5, ly - 0.5), z_mos2, bond=1.84, dz=1.55, group="mos2", role="2d")
    xyz = m.xyz()
    for i in range(len(m.pos)):
        if m.groups[i] == "mos2" and (xyz[i, 0] < 3.0 or xyz[i, 0] > lx - 3.0 or xyz[i, 1] < 3.0 or xyz[i, 1] > ly - 3.0):
            m.groups[i] = "edge_fix"
            m.roles[i] = "fixed"
    if "edge_fix" not in m.fixed:
        m.fixed.append("edge_fix")
    # Ar noble-gas cluster above center
    m.sphere([0.5 * lx, 0.5 * ly, z_mos2 + 9.0 * s], 3.8 * s, ("fcc", ["Ar"], 4.2), group="ar_cluster", role="fluid", clean=1.6)
    t = float(m.p["temperature"])
    n = int(m.p["steps"])
    m.commands = [
        f"velocity mos2 create {f(t)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        "velocity ar_cluster set 0.0 0.0 -8.0 units box",
        "fix dyn mobile nve",
        f"run {n}",
    ]
    m.notes.append(f"Ar 惰性气体团簇辐照单层 MoS2 制备纳米孔（支撑模式={m.p['support_mode']}）。")


def build_42_ultrashort_laser_ttm(m: System):
    s = m.s
    metal = m.p["metal"]
    lx, ly, lz = 20.0 * s, 20.0 * s, 32.0 * s
    m.box = np.array([lx, ly, lz])
    m.boundary = "p p p"  # fix ttm requires 3D periodic box
    m.block([0, 0, 2.0], [lx, ly, 20.0 * s], metal, group="work")
    t = float(m.p["temperature"])
    t_elec = float(m.p["electron_temp"])
    n = int(m.p["steps"])
    seed = int(m.p["seed"])
    m.commands = [
        f"velocity mobile create {f(t)} {seed} mom yes rot yes dist gaussian",
        f"fix ttm_laser mobile ttm {seed} 0.01 1.0 0.01 1.0 0.1 1.0 4 4 4 set {f(t_elec)}",
        "fix dyn mobile nve",
        f"run {n}",
    ]
    m.notes.append(f"超短脉冲激光双温模型（真实 fix ttm）辐照 {metal} 金属表面，初始电子温度={t_elec} K。")


def build_43_fs_laser_316l_wettability(m: System):
    s = m.s
    treated = m.p["laser_treated"] == "yes"
    lx, ly, lz = 30.0 * s, 30.0 * s, 38.0 * s
    m.box = np.array([lx, ly, lz])
    m.boundary = "p p f"
    z_sub = 10.0 * s
    m.block([0, 0, 1.0], [lx, ly, z_sub], "SS316L", group="work")
    if treated:
        # Laser-induced micro-nano ridges on 316L surface
        for gx in (7.5 * s, 15.0 * s, 22.5 * s):
            m.block([gx - 1.8 * s, 0.0, z_sub - 0.1], [gx + 1.8 * s, ly, z_sub + 2.8 * s], "SS316L", group="work", clean=1.5)
        z_drop = z_sub + 2.8 * s + 7.5 * s + 1.5
    else:
        z_drop = z_sub + 7.5 * s + 1.5
    m.split_layers_z(3.5, 6.5, source="work")
    m.add_water_droplet([0.5 * lx, 0.5 * ly, z_drop], 7.0 * s, spacing=3.15, group="droplet")
    t = float(m.p["temperature"])
    n = int(m.p["steps"])
    m.commands = [
        f"velocity mobile create {f(t)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        f"fix eq mobile nvt temp {f(t)} {f(t)} 0.1",
        "compute drop_com droplet com",
        "fix com_log all ave/time 1 1 __OUT_EVERY__ c_drop_com[3] file contact_height.dat",
        f"run {n}",
    ]
    m.notes.append(f"飞秒激光微纳织构调控 316L 不锈钢表面润湿性（laser_treated={m.p['laser_treated']}），追踪液滴质心高度与接触角。")


def build_44_ti_nb_multilayer_deposition(m: System):
    s = m.s
    lx, ly, lz = 24.0 * s, 24.0 * s, 36.0 * s
    m.box = np.array([lx, ly, lz])
    m.boundary = "p p f"
    m.block([0, 0, 1.0], [lx, ly, 9.0 * s], "Ti", group="work")
    m.block([0, 0, 9.0 * s], [lx, ly, 12.5 * s], "Nb", group="nb_seed", clean=1.5)
    m.split_layers_z(3.5, 6.5, source="work")
    t = float(m.p["temperature"])
    n = int(m.p["steps"])
    n1 = max(5, n // 2)
    seed = int(m.p["seed"])
    m.extra["deposit_types"] = ("Ti", "Nb")
    m.commands = [
        f"velocity mobile create {f(t)} {seed} mom yes rot yes dist gaussian",
        f"region dep_box block 2.0 {f(lx-2.0)} 2.0 {f(ly-2.0)} {f(18.0*s)} {f(24.0*s)} units box",
        f"fix th thermo nvt temp {f(t)} {f(t)} 0.1",
        "fix dyn mobile nve",
        "__DEPOSIT_TI_LINE__",
        f"run {n1}",
        "unfix dep_ti",
        "__DEPOSIT_NB_LINE__",
        f"run {n - n1}",
    ]
    m.notes.append("Ti/Nb 多层薄膜交替沉积生长（fix deposit 交替沉积 Ti 与 Nb 原子层）。")


def build_45_mg_alloy_spinodal_decomposition(m: System):
    s = m.s
    lx, ly, lz = 22.0 * s, 22.0 * s, 22.0 * s
    m.box = np.array([lx, ly, lz])
    m.boundary = "p p p"
    m.block([0, 0, 0], [lx, ly, lz], "MgAl", group="work")
    t = float(m.p["temperature"])
    n = int(m.p["steps"])
    # Slightly repulsive unlike interaction to drive spinodal phase separation in teaching model
    m.extra["spinodal_demix"] = True
    m.commands = [
        f"velocity mobile create {f(t)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        f"fix eq mobile npt temp {f(t)} {f(t)} 0.1 iso 0.0 0.0 1.0",
        "compute rdf_all all rdf 40 1 1 1 2 2 2",
        "fix rdf_out all ave/time 1 1 __OUT_EVERY__ c_rdf_all[*] file spinodal_rdf.dat mode vector",
        f"run {n}",
    ]
    m.notes.append("Mg-Al 镁合金旋节分解（相分离）教学模型，输出局部 RDF 演化至 spinodal_rdf.dat。")


def build_46_nanocluster_deposition(m: System):
    s = m.s
    lx, ly, lz = 26.0 * s, 26.0 * s, 38.0 * s
    m.box = np.array([lx, ly, lz])
    m.boundary = "p p f"
    m.block([0, 0, 1.0], [lx, ly, 10.0 * s], "Cu", group="work")
    m.split_layers_z(3.5, 6.5, source="work")
    # 4-atom tetrahedral Cu nanocluster molecule template for fix deposit
    m.extra_files["cluster.mol"] = (
        "# 4-atom tetrahedral nanocluster template\n\n"
        "4 atoms\n\n"
        "Coords\n\n"
        "1 0.0 0.0 0.0\n"
        "2 2.55 0.0 0.0\n"
        "3 1.275 2.208 0.0\n"
        "4 1.275 0.736 2.082\n\n"
        "Types\n\n"
        "1 1\n"
        "2 1\n"
        "3 1\n"
        "4 1\n"
    )
    t = float(m.p["temperature"])
    n = int(m.p["steps"])
    seed = int(m.p["seed"])
    m.commands = [
        f"velocity mobile create {f(t)} {seed} mom yes rot yes dist gaussian",
        "molecule clus_tpl cluster.mol",
        f"region dep_zone block 4.0 {f(lx-4.0)} 4.0 {f(ly-4.0)} {f(20.0*s)} {f(28.0*s)} units box",
        f"fix th thermo nvt temp {f(t)} {f(t)} 0.1",
        "fix dyn mobile nve",
        f"fix dep_clus all deposit 3 0 15 {seed} region dep_zone mol clus_tpl vz -1.5 -1.0 near 2.2",
        f"run {n}",
    ]
    m.notes.append("基底纳米团簇沉积生长：使用 molecule 模板 + fix deposit 沉积四原子团簇。")


def build_47_mos2_cvd_nucleation(m: System):
    s = m.s
    lx, ly, lz = 26.0 * s, 26.0 * s, 32.0 * s
    m.box = np.array([lx, ly, lz])
    m.boundary = "p p f"
    m.block([0, 0, 1.0], [lx, ly, 8.0 * s], "Si", group="substrate", role="fixed")
    m.fixed.append("substrate")
    # Precursor Mo and S atoms above substrate forming amorphous 2D embryo
    m.add_amorphous_block([4.0, 4.0, 10.5 * s], [lx - 4.0, ly - 4.0, 17.5 * s], ["Mo", "S", "S"], spacing=2.8, group="precursor", role="solid")
    t = float(m.p["temperature"])
    n = int(m.p["steps"])
    m.commands = [
        f"velocity precursor create {f(t)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        f"fix eq precursor nvt temp {f(t)} {f(t)} 0.1",
        "fix grav precursor addforce 0.0 0.0 -0.02",
        f"run {n}",
    ]
    m.notes.append("MoS2 化学气相沉积（CVD）二维非晶胚胎成核教学演示（自包含势，非 ReaxFF）。")


def build_48_graphene_pseudogauge_shielding(m: System):
    s = m.s
    lx, ly = 36.0 * s, 32.0 * s
    m.box = np.array([lx, ly, 18.0])
    m.boundary = "f f f"
    m.add_sheet_2d((3.0, 3.0), (lx - 3.0, ly - 3.0), 9.0, bond=1.42, elements=("C", "C"), group="graphene", role="2d")
    # Apply subtle triaxial in-plane displacement field to create pseudomagnetic strain pattern
    xyz = m.xyz()
    cx, cy = 0.5 * lx, 0.5 * ly
    amp = float(m.p["strain_amp"])
    for i in range(len(m.pos)):
        dx = (xyz[i, 0] - cx) / max(1.0, lx)
        dy = (xyz[i, 1] - cy) / max(1.0, ly)
        # Triaxial C3v-symmetric displacement: u_x ~ 2xy, u_y ~ x^2 - y^2
        m.pos[i][0] = float(np.clip(xyz[i, 0] + amp * 4.0 * dx * dy * lx, 0.5, lx - 0.5))
        m.pos[i][1] = float(np.clip(xyz[i, 1] + amp * 2.0 * (dx * dx - dy * dy) * ly, 0.5, ly - 0.5))
        if math.hypot(xyz[i, 0] - cx, xyz[i, 1] - cy) > 0.42 * min(lx, ly):
            m.groups[i] = "rim"
            m.roles[i] = "fixed"
    m.fixed.append("rim")
    t = float(m.p["temperature"])
    n = int(m.p["steps"])
    m.commands = [
        f"velocity mobile create {f(t)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        f"fix eq mobile nvt temp {f(t)} {f(t)} 0.1",
        f"run {n}",
    ]
    m.notes.append("石墨烯三轴非均匀弹性应变（赝规范场/赝磁场）弛豫与应变屏蔽演示。")


def build_49_defect_enhanced_thermal_cond(m: System):
    s = m.s
    ge_frac = float(m.p["ge_fraction"])
    lx, ly, lz = 44.0 * s, 16.0 * s, 16.0 * s
    m.box = np.array([lx, ly, lz])
    m.boundary = "p p p"
    m.block([0, 0, 0], [lx, ly, lz], "Si", group="work")
    # Dope central region with Ge point defects
    xyz = m.xyz()
    for i in range(len(m.pos)):
        if 0.25 * lx < xyz[i, 0] < 0.75 * lx and rng_choice(m, ge_frac):
            m.elements[i] = "Ge"
    t = float(m.p["temperature"])
    dt = float(m.p["delta_temp"])
    n = int(m.p["steps"])
    m.commands = [
        f"velocity mobile create {f(t)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        f"region hot_reg block 0.0 {f(0.15*lx)} INF INF INF INF units box",
        f"region cold_reg block {f(0.85*lx)} {f(lx)} INF INF INF INF units box",
        "group hot_grp region hot_reg",
        "group cold_grp region cold_reg",
        f"fix hot_th hot_grp langevin {f(t + 0.5*dt)} {f(t + 0.5*dt)} 0.1 {int(m.p['seed'])} tally yes",
        f"fix cold_th cold_grp langevin {f(max(10.0, t - 0.5*dt))} {f(max(10.0, t - 0.5*dt))} 0.1 {int(m.p['seed'])+1} tally yes",
        "fix dyn mobile nve",
        "compute xbins all chunk/atom bin/1d x lower 4.0 units box",
        "compute ke_a all ke/atom",
        "variable t_a atom c_ke_a/(1.5*8.617333e-5)",
        "fix tprof all ave/chunk 1 5 5 xbins v_t_a file thermal_profile.dat",
        f"run {n}",
    ]
    m.notes.append(f"Si 掺 Ge（Ge 比例={ge_frac}）纳米加热区非平衡热传导温度梯度演化，输出 thermal_profile.dat。")


def rng_choice(m: System, prob: float) -> bool:
    return bool(m.rng.random() < prob)


def build_50_ice_shear_rigid_surface(m: System):
    s = m.s
    wet = m.p["wettability"]
    lx, ly, lz = 26.0 * s, 26.0 * s, 32.0 * s
    m.box = np.array([lx, ly, lz])
    m.boundary = "p p f"
    m.block([0, 0, 1.0], [lx, ly, 7.0 * s], "Cu", group="substrate", role="fixed")
    m.fixed.append("substrate")
    # Crystalline ice-like water slab above substrate
    xs = np.arange(2.0, lx - 1.5, 3.2)
    ys = np.arange(2.0, ly - 1.5, 3.2)
    zs = np.arange(9.5 * s, 19.5 * s, 3.2)
    pts, els, mols, qs = [], [], [], []
    b = 0.96
    ha = math.radians(52.26)
    for x in xs:
        for y in ys:
            for z in zs:
                mid = m.new_mol()
                o = np.array([x, y, z])
                pts.extend([o, o + [b * math.sin(ha), 0.0, b * math.cos(ha)], o + [-b * math.sin(ha), 0.0, b * math.cos(ha)]])
                els.extend(["O", "H", "H"])
                mols.extend([mid, mid, mid])
                qs.extend([0.0, 0.0, 0.0])
    mp = m.add(pts, els, group="ice", role="fluid", mol=mols, charges=qs, clean=1.3)
    for k in range(0, len(pts), 3):
        if k in mp and (k + 1) in mp and (k + 2) in mp:
            m.bonds.append((mp[k], mp[k + 1], 15.0, 0.96))
            m.bonds.append((mp[k], mp[k + 2], 15.0, 0.96))
            m.angles.append((mp[k + 1], mp[k], mp[k + 2], 3.0, 104.52))
    # Top rigid shearing plate
    m.block([0, 0, 21.5 * s], [lx, ly, 25.5 * s], "Cu", group="top_plate", role="rigid")
    m.moving.append("top_plate")
    m.extra["ice_wettability"] = wet
    t = float(m.p["temperature"])
    n = int(m.p["steps"])
    m.commands = [
        f"velocity ice create {f(t)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        f"fix eq ice nvt temp {f(t)} {f(t)} 0.1",
        "fix shear top_plate move linear 0.5 0.0 0.0",
        "compute fx top_plate reduce sum fx",
        "fix flog all ave/time 1 1 __OUT_EVERY__ c_fx file ice_shear_force.dat",
        f"run {n}",
    ]
    m.notes.append(f"刚性表面冰层剪切行为（基底润湿性={wet}，教学势能演示）。")


def build_51_droplet_impact_substrate(m: System):
    s = m.s
    v_imp = -float(m.p["impact_vel_A_ps"])
    lx, ly, lz = 30.0 * s, 30.0 * s, 38.0 * s
    m.box = np.array([lx, ly, lz])
    m.boundary = "p p f"
    m.block([0, 0, 1.0], [lx, ly, 8.0 * s], "Cu", group="work")
    m.split_layers_z(3.5, 6.0, source="work")
    m.add_water_droplet([0.5 * lx, 0.5 * ly, 21.0 * s], 7.0 * s, spacing=3.15, group="droplet")
    t = float(m.p["temperature"])
    n = int(m.p["steps"])
    m.commands = [
        f"velocity mobile create {f(t)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        f"velocity droplet set 0.0 0.0 {f(v_imp)} sum yes units box",
        f"fix th thermo nvt temp {f(t)} {f(t)} 0.1",
        "fix wk work nve",
        "fix dr droplet nve",
        "compute drop_com droplet com",
        "fix dlog all ave/time 1 1 __OUT_EVERY__ c_drop_com[3] file droplet_impact.dat",
        f"run {n}",
    ]
    m.notes.append(f"液滴撞击固体基底铺展-收缩-反弹动力学（撞击速度 vz={v_imp} Å/ps）。")


def build_52_dual_cylinder_hot_press_weld(m: System):
    s = m.s
    lx, ly, lz = 38.0 * s, 20.0 * s, 36.0 * s
    m.box = np.array([lx, ly, lz])
    m.boundary = "p p f"
    # Two adjacent plates (left & right) squeezed by upper & lower cylindrical heating rods
    m.block([2.0, 0.0, 12.0 * s], [0.5 * lx - 0.6, ly, 22.0 * s], "Cu", group="plate_left")
    m.block([0.5 * lx + 0.6, 0.0, 12.0 * s], [lx - 2.0, ly, 22.0 * s], "Cu", group="plate_right", clean=1.5)
    # Lower and upper cylindrical heating rods (axes along Y, approximated as horizontal cylinders)
    cx = 0.5 * lx
    r_rod = 4.2 * s
    m.block([cx - r_rod, 0.0, 2.5 * s], [cx + r_rod, ly, 2.5 * s + 2.0 * r_rod], "W",
            group="rod_bot", role="rigid", center=[cx, 0.5 * ly, 2.5 * s + r_rod],
            shape=lambda q: (q[:, 0]**2 + q[:, 2]**2) <= r_rod**2, clean=1.4)
    m.block([cx - r_rod, 0.0, 24.0 * s], [cx + r_rod, ly, 24.0 * s + 2.0 * r_rod], "W",
            group="rod_top", role="rigid", center=[cx, 0.5 * ly, 24.0 * s + r_rod],
            shape=lambda q: (q[:, 0]**2 + q[:, 2]**2) <= r_rod**2, clean=1.4)
    m.moving.extend(["rod_bot", "rod_top"])
    t = float(m.p["temperature"])
    t_weld = float(m.p["weld_temp"])
    n = int(m.p["steps"])
    m.commands = [
        f"velocity plate_left create {f(t)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        f"velocity plate_right create {f(t)} {int(m.p['seed'])+1} mom yes rot yes dist gaussian",
        f"fix heat_l plate_left nvt temp {f(t)} {f(t_weld)} 0.1",
        f"fix heat_r plate_right nvt temp {f(t)} {f(t_weld)} 0.1",
        "fix press_b rod_bot move linear 0.0 0.0 0.25",
        "fix press_t rod_top move linear 0.0 0.0 -0.25",
        f"run {n}",
    ]
    # Include runnable OVITO CreateBondsModifier analysis script
    m.extra_files["analyze_bonds_ovito.py"] = 'import csv\nimport sys\nfrom pathlib import Path\nfrom ovito.io import import_file\nfrom ovito.modifiers import CreateBondsModifier\n\ndef main():\n    traj = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("ms_52_dual_cylinder_hot_press_weld.lammpstrj")\n    out_csv = traj.parent / "ovito_bonds.csv"\n    pipeline = import_file(str(traj))\n    pipeline.modifiers.append(CreateBondsModifier(cutoff=3.1))\n    rows = []\n    for frame in range(pipeline.source.num_frames):\n        data = pipeline.compute(frame)\n        nbonds = data.particles.bonds.count if data.particles.bonds is not None else 0\n        rows.append((frame, data.particles.count, nbonds))\n    with out_csv.open("w", newline="", encoding="utf-8") as fh:\n        w = csv.writer(fh)\n        w.writerow(["frame", "atoms", "bonds"])\n        w.writerows(rows)\n    print(f"OVITO CreateBonds analyzed {len(rows)} frames -> {out_csv} (last frame bonds={rows[-1][2] if rows else 0})")\n\nif __name__ == "__main__":\n    main()\n'
    m.notes.append("双圆柱加热棒相向挤压热压焊接，附带 OVITO CreateBondsModifier 实时成键分析脚本 analyze_bonds_ovito.py。")


def build_53_friction_stir_spot_welding(m: System):
    s = m.s
    pair = m.p["weld_pair"]
    lx, ly, lz = 32.0 * s, 32.0 * s, 34.0 * s
    m.box = np.array([lx, ly, lz])
    m.boundary = "p p f"
    mat_bot = "Mg" if pair == "Al-Mg" else "Al"
    m.block([0, 0, 1.0], [lx, ly, 8.5 * s], mat_bot, group="bot_plate")
    m.block([0, 0, 8.8 * s], [lx, ly, 16.0 * s], "Al", group="top_plate", clean=1.5)
    m.split_layers_z(3.5, 6.0, source="bot_plate")
    cx, cy = 0.5 * lx, 0.5 * ly
    r_tool = 4.5 * s
    m.sphere([cx, cy, 16.0 * s + r_tool + 1.5], r_tool, "W", group="stir_tool", role="rigid", clean=1.4)
    m.moving.append("stir_tool")
    t = float(m.p["temperature"])
    n = int(m.p["steps"])
    n1 = max(5, n // 2)
    m.commands = [
        f"velocity mobile create {f(t)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        f"fix th thermo nvt temp {f(t)} {f(t)} 0.1",
        "fix dyn mobile nve",
        "fix plunge stir_tool move linear 0.0 0.0 -0.3",
        f"run {n1}",
        "unfix plunge",
        f"fix stir stir_tool move rotate {f(cx)} {f(cy)} {f(16.0*s + r_tool)} 0.0 0.0 1.0 10.0",
        f"run {n - n1}",
    ]
    m.notes.append(f"{pair} 旋转球形工具摩擦搅拌点焊（压入 + 旋转搅拌）。")


def build_54_cu_ultrasonic_welding(m: System):
    s = m.s
    amp = float(m.p["usw_amp_A"])
    period = float(m.p["usw_period_ps"])
    lx, ly, lz = 28.0 * s, 22.0 * s, 32.0 * s
    m.box = np.array([lx, ly, lz])
    m.boundary = "p p f"
    m.block([0, 0, 1.0], [lx, ly, 11.5 * s], "Cu", group="bot_cu")
    m.block([0, 0, 12.2 * s], [lx, ly, 23.0 * s], "Cu", group="top_cu", clean=1.5)
    xyz = m.xyz()
    for i in range(len(m.pos)):
        if m.groups[i] == "bot_cu" and xyz[i, 2] <= 3.8:
            m.groups[i] = "bot_fix"
            m.roles[i] = "fixed"
        elif m.groups[i] == "top_cu" and xyz[i, 2] >= 20.0 * s:
            m.groups[i] = "sonotrode"
            m.roles[i] = "rigid"
    m.fixed.append("bot_fix")
    m.moving.append("sonotrode")
    t = float(m.p["temperature"])
    n = int(m.p["steps"])
    n1 = max(5, n // 3)
    m.commands = [
        f"velocity mobile create {f(t)} {int(m.p['seed'])} mom yes rot yes dist gaussian",
        f"fix eq mobile nvt temp {f(t)} {f(t)} 0.1",
        "fix clamp sonotrode move linear 0.0 0.0 -0.2",
        f"run {n1}",
        "unfix clamp",
        f"fix usw sonotrode move wiggle {f(amp)} 0.0 0.0 {f(period)}",
        f"run {n - n1}",
    ]
    m.notes.append(f"铜/铜超声波焊接：先法向压紧再施加往复剪切振动（振幅={amp} Å，周期={period} ps）。")


# =====================================================================
# Catalog of all 54 original LAMMPS molecular simulation examples
# =====================================================================

def E(eid, num, title, family, desc, aliases, builder, extra_fields=None, steps=100, temp=300.0):
    fields = list(BASE_FIELDS(steps=steps, temp=temp)) + list(extra_fields or [])
    return (eid, dict(
        id=eid, number=num, title=title, family=family, description=desc,
        aliases=list(aliases), builder=builder, fields=fields,
    ))


CATALOG = dict([
    # A. 建模与基础方法 (1-6)
    E("ms_01_hex_twin_polycrystal", 1, "六边形柱状多晶与含孪晶多晶建模", "建模与基础方法",
      "构建六边形柱状多晶及含相干孪晶界的纳米多晶模型，支持 3/6/9 nm 标称晶粒尺寸调节。",
      ["六边形多晶", "含孪晶六边形多晶", "hexagonal polycrystal twin", "3nm 6nm 9nm多晶"],
      build_01_hex_twin_polycrystal,
      [P("metal", "金属元素", "Cu", choices=["Cu", "Al", "Ni"]),
       P("grain_size_nm", "标称晶粒尺寸 (nm)", 6.0, 3.0, 12.0),
       P("with_twin", "是否含孪晶界", "yes", choices=["yes", "no"])]),
    E("ms_02_gradient_polycrystal", 2, "晶粒尺寸梯度多晶建模", "建模与基础方法",
      "构建沿 Z 向细晶-中晶-粗晶（如 3-6-9 nm）分层梯度晶粒尺寸多晶模型。",
      ["梯度多晶", "晶粒尺寸梯度", "gradient grain polycrystal", "3-6-9nm梯度多晶"],
      build_02_gradient_polycrystal,
      [P("metal", "金属元素", "Cu", choices=["Cu", "Al", "Ni"])]),
    E("ms_03_metal_compound_overlayer", 3, "单质金属表面铺设金属化合物原子层", "建模与基础方法",
      "在单质金属基底表面外延铺设指定层数的金属化合物（TiN/TiB2/WC）原子层并驰豫。",
      ["金属表面铺设化合物原子层", "金属化合物覆层", "metal compound overlayer"],
      build_03_metal_compound_overlayer,
      [P("substrate_metal", "基底金属", "Cu", choices=["Cu", "Fe", "Al"]),
       P("overlayer_compound", "表层化合物", "TiN", choices=["TiN", "TiB2", "WC"]),
       P("overlayer_layers", "化合物原子层数", 3, 1, 8)]),
    E("ms_04_patterned_cylinder_indentation", 4, "圆柱花纹基底建模与纳米压痕", "建模与基础方法",
      "构建表面含 2x2 圆柱凸起花纹的金属基底并进行刚性球形压头纳米压痕。",
      ["圆柱花纹基底", "花纹基底压痕", "cylindrical patterned substrate indentation"],
      build_04_patterned_cylinder_indentation,
      [P("metal", "基底金属", "Cu", choices=["Cu", "Al", "Ni"]),
       P("pattern_radius", "圆柱花纹半径 (Å)", 4.2, 2.0, 8.0),
       P("pattern_height", "圆柱花纹高度 (Å)", 4.0, 1.5, 10.0),
       P("indent_vel", "压头速度 (Å/ps)", 0.35, 0.05, 2.0)]),
    E("ms_05_dynamic_region_atom_count", 5, "动态区域原子计数与按类型统计", "建模与基础方法",
      "使用 group ... dynamic 实时统计动态区域内总原子数及指定类型原子数并写入文件。",
      ["动态区域原子计数", "group dynamic计数", "dynamic region atom count"],
      build_05_dynamic_region_atom_count),
    E("ms_06_layered_density_profile", 6, "MD 分层密度分布统计", "建模与基础方法",
      "使用 compute chunk/atom 与 fix ave/chunk 统计固液界面沿 Z 向分层数密度与质量密度。",
      ["分层密度统计", "chunk/atom密度分布", "layered density profile ave/chunk"],
      build_06_layered_density_profile,
      [P("bin_width", "分层厚度 (Å)", 2.5, 0.5, 10.0)]),

    # B. 纳米压痕、切削、摩擦与磨损 (7-18)
    E("ms_07_diamond_cutting_gan", 7, "金刚石切削宽禁带半导体 GaN", "压痕切削与摩擦",
      "刚性金刚石刀具纳米切削 GaN 工件并实时输出原子应力张量分布。",
      ["金刚石切削GaN", "GaN纳米切削", "diamond cutting GaN"],
      build_07_diamond_cutting_gan,
      [P("cut_speed", "切削速度 (Å/ps)", 0.8, 0.1, 3.0)]),
    E("ms_08_wbg_multi_indenter", 8, "宽禁带半导体多形状异形压头纳米压痕", "压痕切削与摩擦",
      "支持 GaN/AlN/SiC/GaAs 基底与球形/圆柱+圆锥/正方体+圆弧异形压头及花纹基底切换。",
      ["宽禁带半导体异形压头", "多形状压头压痕", "GaN AlN SiC GaAs indentation"],
      build_08_wbg_multi_indenter,
      [P("material", "半导体材料", "GaN", choices=["GaN", "AlN", "SiC", "GaAs"]),
       P("indenter_shape", "压头形状", "cyl_cone", choices=["sphere", "cyl_cone", "cube_arc"]),
       P("patterned", "是否花纹基底", "no", choices=["no", "yes"])]),
    E("ms_09_patterned_substrate_cutting", 9, "花纹基底三层控温纳米切削", "压痕切削与摩擦",
      "在带周期性表面凸脊花纹的金属基底上执行固定层/恒温层/牛顿层三层控温纳米切削。",
      ["花纹基底切削", "三层控温纳米切削", "patterned substrate nanomachining"],
      build_09_patterned_substrate_cutting),
    E("ms_10_metal_graphene_composite_indenter", 10, "金属+石墨烯表面组合空心压头压痕", "压痕切削与摩擦",
      "构建圆锥+球体并集挖空形成的空心壳体压头，对石墨烯覆层金属基底执行纳米压痕。",
      ["组合空心压头", "金属石墨烯复合压痕", "hollow union indenter graphene metal"],
      build_10_metal_graphene_composite_indenter,
      [P("shell_thickness", "空心压头壁厚 (Å)", 2.2, 1.2, 4.0)]),
    E("ms_11_rake_angle_cutting", 11, "不同前角刀具纳米切削对比", "压痕切削与摩擦",
      "通过前角参数（0°/10°/20° 可调）生成斜前刀面金刚石刀具并对比切削力响应。",
      ["不同前角刀具切削", "前角切削对比", "rake angle nanomachining"],
      build_11_rake_angle_cutting,
      [P("rake_angle_deg", "刀具前角 (°)", 10.0, -20.0, 35.0)]),
    E("ms_12_l_tool_hea_cutting", 12, "L 形刀具切削高熵合金", "压痕切削与摩擦",
      "构建 L 形几何金刚石刀具对 CrMnFeCoNi 高熵合金工件执行纳米切削。",
      ["L形刀具切削高熵合金", "L-shaped tool HEA cutting"],
      build_12_l_tool_hea_cutting),
    E("ms_13_ws2_coated_cu_indent_scratch", 13, "WS2 涂层铜基底纳米压痕与划痕", "压痕切削与摩擦",
      "在铜基底上铺设单层 WS2 润滑涂层（可切换裸铜对比），执行压入+划痕或压入+卸载。",
      ["WS2涂层铜压痕划痕", "二硫化钨涂层摩擦", "WS2 coated Cu indentation scratch"],
      build_13_ws2_coated_cu_indent_scratch,
      [P("coating_mode", "涂层模式", "coated", choices=["coated", "bare"]),
       P("load_mode", "加载模式", "indent_scratch", choices=["indent_scratch", "indent"])]),
    E("ms_14_rotating_tool_fe_indent_scratch", 14, "旋转刀具对铁基底压痕与划伤", "压痕切削与摩擦",
      "刚性球形刀具以钻削（绕 Z 轴）或滚动（绕 Y 轴）旋转模式对铁基底加载。",
      ["旋转刀具铁基底压痕划伤", "rotating tool iron indentation scratching"],
      build_14_rotating_tool_fe_indent_scratch,
      [P("tool_mode", "旋转模式", "drill", choices=["drill", "roll"]),
       P("omega_rad_ps", "角速度 (rad/ps)", 0.5, 0.05, 5.0)]),
    E("ms_15_nicocr_hold_indent_mc", 15, "NiCoCr 中熵合金 MC-MD 保载压痕", "压痕切削与摩擦",
      "结合 fix atom/swap 蒙特卡洛短程有序退火与压入-保载纳米压痕全流程。",
      ["NiCoCr保载压痕", "蒙特卡洛短程有序压痕", "NiCoCr MC-MD hold indentation"],
      build_15_nicocr_hold_indent_mc),
    E("ms_16_2d_heterostructure_sliding", 16, "二维异质结构层间范德华滑动超低摩擦", "压痕切削与摩擦",
      "支持 MoS2/石墨烯、石墨烯/h-BN、MoS2/h-BN 二维异质结层间滑动与摩擦力输出。",
      ["二维异质结滑动", "MoS2石墨烯h-BN超低摩擦", "2D heterostructure superlubricity sliding"],
      build_16_2d_heterostructure_sliding,
      [P("hetero_pair", "异质结组合", "mos2_graphene", choices=["mos2_graphene", "graphene_hbn", "mos2_hbn"])]),
    E("ms_17_fe_sac_tribochemistry", 17, "铁单原子催化润滑剂摩擦化学演示", "压痕切削与摩擦",
      "在铁基底单原子催化位点与烃类润滑剂界面施加剪切压缩（自包含教学势能演示）。",
      ["铁单原子催化润滑", "摩擦化学生成石墨碳", "Fe single atom catalyst tribochemistry"],
      build_17_fe_sac_tribochemistry),
    E("ms_18_go_mwcnt_nanofluid_lubrication", 18, "氧化石墨烯/碳纳米管纳米流体润滑", "压痕切削与摩擦",
      "铁球在含 GO 片层、MWCNT 与水基纳米流体的 Ni 基底表面滑动润滑模拟。",
      ["氧化石墨烯碳纳米管纳米流体润滑", "GO MWCNT nanofluid lubrication Fe Ni"],
      build_18_go_mwcnt_nanofluid_lubrication),

    # C. 拉伸、断裂、位错与力学加载变体 (19-33)
    E("ms_19_torsion_then_tension", 19, "先扭转再拉伸两阶段复合加载", "拉伸断裂与位错",
      "对金属纳米柱先执行绕轴旋转扭转，再切换为沿轴向单轴拉伸的两阶段加载。",
      ["先扭转再拉伸", "扭转拉伸复合加载", "torsion then tension"],
      build_19_torsion_then_tension,
      [P("metal", "金属材料", "Cu", choices=["Cu", "Al", "Ni"])]),
    E("ms_20_addtorque_torsion", 20, "fix addtorque 外转矩加载扭转", "拉伸断裂与位错",
      "使用 LAMMPS fix addtorque 命令对纳米柱顶部夹持端施加外转矩进行扭转变形。",
      ["fix addtorque扭转", "外转矩加载旋转", "addtorque torsion"],
      build_20_addtorque_torsion,
      [P("metal", "金属材料", "Cu", choices=["Cu", "Al", "Ni"]),
       P("torque_ev", "外加转矩 Tz (eV)", 0.5, 0.05, 10.0)]),
    E("ms_21_dual_platen_compression", 21, "fix move 上下刚性压板双向压缩", "拉伸断裂与位错",
      "上下双刚性压板由 fix move 相向运动，对中间金属试样实施对称双向压缩。",
      ["上下压板双向压缩", "fix move双向压缩", "dual platen compression"],
      build_21_dual_platen_compression,
      [P("metal", "试样金属", "Cu", choices=["Cu", "Al", "Fe"]),
       P("platen_vel", "单侧压板速度 (Å/ps)", 0.25, 0.05, 2.0)]),
    E("ms_22_tensile_ensemble_damping", 22, "拉伸系综与阻尼参数对比", "拉伸断裂与位错",
      "在同一金属单晶拉伸中自由切换 NPT / NVT / 等容拉伸及 Tdamp/Pdamp 阻尼参数。",
      ["拉伸阻尼参数对比", "NPT NVT等容拉伸对比", "tensile ensemble damping comparison"],
      build_22_tensile_ensemble_damping,
      [P("ensemble", "拉伸系综模式", "npt", choices=["npt", "nvt", "iso_vol"]),
       P("tdamp", "控温阻尼 Tdamp (ps)", 0.1, 0.01, 2.0),
       P("pdamp", "控压阻尼 Pdamp (ps)", 1.0, 0.1, 10.0)]),
    E("ms_23_nanolaminated_hea_tension", 23, "纳米层状高熵合金拉伸", "拉伸断裂与位错",
      "FCC/BCC 交替纳米层状高熵合金异质结构单轴拉伸与塑性演化。",
      ["纳米层状高熵合金拉伸", "nanolaminated HEA tension"],
      build_23_nanolaminated_hea_tension),
    E("ms_24_sro_hea_cocufenipd_tension", 24, "短程有序高熵合金 CoCuFeNiPd 拉伸", "拉伸断裂与位错",
      "对 CoCuFeNiPd 高熵合金先经 fix atom/swap 短程有序退火，再执行单轴拉伸。",
      ["CoCuFeNiPd高熵合金拉伸", "短程有序高熵合金", "SRO CoCuFeNiPd HEA tension"],
      build_24_sro_hea_cocufenipd_tension),
    E("ms_25_eutectoid_co_free_mea_tension", 25, "共析强化无钴中熵合金拉伸", "拉伸断裂与位错",
      "构建含 L12 与 BCC 双相共析析出相的无钴 FeNiCrAl 中熵合金并执行单轴拉伸。",
      ["共析强化无钴中熵合金", "L12 BCC析出相拉伸", "eutectoid Co-free MEA tension"],
      build_25_eutectoid_co_free_mea_tension),
    E("ms_26_amorphous_oxide_tension", 26, "非晶氧化物（a-SiO2 / a-Al2O3）拉伸塑性", "拉伸断裂与位错",
      "构建非晶 SiO2 或非晶 Al2O3 无序网络并执行单轴拉伸塑性变形。",
      ["非晶氧化物拉伸", "a-SiO2 a-Al2O3拉伸塑性", "amorphous oxide tension"],
      build_26_amorphous_oxide_tension,
      [P("oxide", "非晶氧化物种类", "a-SiO2", choices=["a-SiO2", "a-Al2O3"])]),
    E("ms_27_csh_gel_tension_creep", 27, "C-S-H 水泥凝胶含水体系拉伸与蠕变", "拉伸断裂与位错",
      "含层间孔隙水的 C-S-H 水化硅酸钙凝胶模型，支持单轴拉伸与恒应力蠕变切换。",
      ["C-S-H水泥凝胶拉伸蠕变", "水化硅酸钙凝胶断裂", "C-S-H gel tension creep"],
      build_27_csh_gel_tension_creep,
      [P("mode", "加载模式", "tension", choices=["tension", "creep"])]),
    E("ms_28_wre_he_bubble_crack", 28, "W-Re 合金含氦气泡裂纹扩展", "拉伸断裂与位错",
      "在预制边缘裂纹的 W-Re 合金前方植入 He 气泡，观察裂纹扩展与气泡交互作用。",
      ["W-Re含氦气泡裂纹扩展", "钨铼合金氦泡裂纹", "W-Re helium bubble crack propagation"],
      build_28_wre_he_bubble_crack),
    E("ms_29_nanocrystalline_graphene_fracture", 29, "纳米晶石墨烯断裂韧性与强度", "拉伸断裂与位错",
      "含晶界与中心预制缺口的纳米晶石墨烯单轴拉伸断裂演化。",
      ["纳米晶石墨烯断裂韧性", "nanocrystalline graphene fracture toughness"],
      build_29_nanocrystalline_graphene_fracture),
    E("ms_30_sic_graphene_crack_bridging", 30, "SiC/石墨烯复合材料裂纹桥接增韧", "拉伸断裂与位错",
      "在含预制缺口的 SiC 基体界面嵌入石墨烯增强层，演示裂纹桥接与断裂增韧。",
      ["SiC石墨烯裂纹桥接", "碳化硅石墨烯复合材料断裂韧性", "SiC graphene crack bridging"],
      build_30_sic_graphene_crack_bridging),
    E("ms_31_hea_crack_tip_amorphization", 31, "CrMnFeCoNi 高熵合金裂纹尖端非晶相变", "拉伸断裂与位错",
      "带边缘裂纹的 CrMnFeCoNi 高熵合金拉伸，结合 CNA 追踪裂纹尖端晶体→非晶相变。",
      ["高熵合金裂纹尖端非晶相变", "CrMnFeCoNi crack tip amorphization"],
      build_31_hea_crack_tip_amorphization),
    E("ms_32_al_non_schmid_dislocation", 32, "FCC 铝非 Schmid 应力调控位错迁移", "拉伸断裂与位错",
      "对含刃型位错的 FCC Al 施加独立可调的 Schmid 剪力、Escaig 剪力与法向力。",
      ["非Schmid应力位错运动", "Escaig应力FCC铝位错", "Al non-Schmid Escaig dislocation"],
      build_32_al_non_schmid_dislocation,
      [P("schmid_force", "Schmid 剪力 fx (eV/Å)", 0.015, -0.1, 0.1),
       P("escaig_force", "Escaig 剪力 fy (eV/Å)", 0.008, -0.1, 0.1),
       P("normal_force", "法向力 fz (eV/Å)", -0.005, -0.1, 0.1)]),
    E("ms_33_niti_ni4ti3_interface_migration", 33, "NiTi 合金含 Ni4Ti3 析出物相变界面迁移", "拉伸断裂与位错",
      "构建奥氏体/马氏体两相 NiTi 与 Ni4Ti3 析出相障碍，模拟应力驱动界面迁移。",
      ["NiTi相变界面迁移", "Ni4Ti3析出物阻碍界面", "NiTi Ni4Ti3 interface migration"],
      build_33_niti_ni4ti3_interface_migration),

    # D. 烧结、纳米管、冲击、激光、沉积、热/界面与焊接 (34-54)
    E("ms_34_gan_nanoparticle_sintering", 34, "GaN 双纳米颗粒升温烧结", "烧结冲击激光与焊接",
      "双 GaN 纳米球升温烧结与烧结颈演化模拟。",
      ["GaN纳米颗粒烧结", "GaN双纳米球烧结", "GaN nanoparticle sintering"],
      build_34_gan_nanoparticle_sintering,
      [P("target_temp", "目标烧结温度 (K)", 1200.0, 400.0, 2500.0)]),
    E("ms_35_alsi10mg_nanoparticle_sintering", 35, "AlSi10Mg 纳米颗粒升温烧结", "烧结冲击激光与焊接",
      "支持等径与不等径（粒径比可调）AlSi10Mg 合金双纳米球 300→1200 K 烧结。",
      ["AlSi10Mg纳米颗粒烧结", "不等径颗粒烧结", "AlSi10Mg nanoparticle sintering"],
      build_35_alsi10mg_nanoparticle_sintering,
      [P("size_ratio", "第二颗粒粒径比", 0.75, 0.5, 1.0),
       P("target_temp", "目标烧结温度 (K)", 1200.0, 400.0, 2000.0)]),
    E("ms_36_bnnt_clamped_bending", 36, "BN 纳米管两端固定弯曲", "烧结冲击激光与焊接",
      "两端夹持固定的氮化硼纳米管中点压弯模拟，输出载荷与剪切应力分量。",
      ["BN纳米管弯曲", "氮化硼纳米管弯曲剪切应力", "BNNT clamped bending"],
      build_36_bnnt_clamped_bending),
    E("ms_37_cnt_vdw_collapse", 37, "碳纳米管范德华封装局部高压塌陷", "烧结冲击激光与焊接",
      "上下石墨烯范德华封装板加压导致碳纳米管径向压扁与塌陷的原子演化。",
      ["碳纳米管高压塌陷", "范德华封装CNT压扁", "CNT vdW encapsulation collapse"],
      build_37_cnt_vdw_collapse),
    E("ms_38_fe_bullet_graphene_penetration", 38, "子弹形铁弹丸穿透单层石墨烯", "烧结冲击激光与焊接",
      "子弹形 Fe 弹丸高速撞击并穿透周边固定的单层石墨烯薄膜。",
      ["铁弹丸穿透石墨烯", "子弹穿透单层石墨烯", "Fe bullet graphene penetration"],
      build_38_fe_bullet_graphene_penetration,
      [P("impact_vel", "弹丸初速度 (Å/ps)", 8.0, 1.0, 30.0)]),
    E("ms_39_crconi_void_spallation", 39, "CrCoNi 中熵合金含随机空洞冲击层裂", "烧结冲击激光与焊接",
      "含随机纳米空洞的 CrCoNi 中熵合金活塞冲击压缩与卸载层裂模拟。",
      ["CrCoNi含空洞冲击层裂", "中熵合金冲击层裂", "CrCoNi void shock spallation"],
      build_39_crconi_void_spallation),
    E("ms_40_cuta_shock_diffraction", 40, "纳米晶 Cu-Ta 合金冲击加载与 XRD 衍射分析", "烧结冲击激光与焊接",
      "Cu-Ta 合金冲击加载并调用真实 compute xrd 输出原位 X 射线衍射谱 xrd.dat。",
      ["Cu-Ta冲击衍射分析", "compute xrd衍射", "Cu-Ta shock XRD diffraction"],
      build_40_cuta_shock_diffraction),
    E("ms_41_cluster_irrad_mos2_nanopore", 41, "惰性气体团簇辐照 MoS2 单层打孔", "烧结冲击激光与焊接",
      "Ar 团簇轰击悬空或基底支撑的单层 MoS2 制造纳米孔（可切换悬空/支撑模式）。",
      ["团簇辐照MoS2打孔", "MoS2单层纳米孔辐照", "cluster irradiation MoS2 nanopore"],
      build_41_cluster_irrad_mos2_nanopore,
      [P("support_mode", "支撑模式", "suspended", choices=["suspended", "supported"])]),
    E("ms_42_ultrashort_laser_ttm", 42, "超短脉冲激光双温模型（fix ttm）辐照金属", "烧结冲击激光与焊接",
      "调用 LAMMPS 原生 fix ttm 双温模型模拟超短脉冲激光辐照金属表面的电声耦合传热。",
      ["超短脉冲激光双温模型", "fix ttm激光辐照", "ultrashort laser TTM metal"],
      build_42_ultrashort_laser_ttm,
      [P("metal", "金属靶材", "Cu", choices=["Cu", "Au", "Al"]),
       P("electron_temp", "初始电子温度 (K)", 3000.0, 500.0, 15000.0)]),
    E("ms_43_fs_laser_316l_wettability", 43, "飞秒激光调控 316L 不锈钢润湿性", "烧结冲击激光与焊接",
      "对比光滑与激光微纳织构 316L 不锈钢表面液滴铺展与接触角高度变化。",
      ["飞秒激光316L不锈钢润湿性", "激光表面接触角", "femtosecond laser 316L wettability"],
      build_43_fs_laser_316l_wettability,
      [P("laser_treated", "是否激光微纳织构处理", "yes", choices=["yes", "no"])]),
    E("ms_44_ti_nb_multilayer_deposition", 44, "Ti/Nb 多层薄膜交替沉积生长", "烧结冲击激光与焊接",
      "在 Ti/Nb 基底上通过 fix deposit 交替沉积 Ti 与 Nb 原子构建纳米多层薄膜。",
      ["Ti/Nb多层薄膜沉积", "交替薄膜沉积生长", "Ti Nb multilayer deposition"],
      build_44_ti_nb_multilayer_deposition),
    E("ms_45_mg_alloy_spinodal_decomposition", 45, "镁合金旋节分解相分离演化", "烧结冲击激光与焊接",
      "Mg-Al 合金固溶体旋节分解相分离教学模型，输出偏 RDF 追踪成分调幅演化。",
      ["镁合金旋节分解", "旋节分解相分离", "Mg alloy spinodal decomposition"],
      build_45_mg_alloy_spinodal_decomposition, temp=600.0),
    E("ms_46_nanocluster_deposition", 46, "基底纳米团簇沉积生长（fix deposit 团簇）", "烧结冲击激光与焊接",
      "使用 molecule 模板文件与 fix deposit 命令向金属基底沉积多原子纳米团簇。",
      ["基底纳米团簇沉积", "fix deposit团簇沉积", "nanocluster deposition fix deposit"],
      build_46_nanocluster_deposition),
    E("ms_47_mos2_cvd_nucleation", 47, "MoS2 化学气相沉积非晶胚胎成核", "烧结冲击激光与焊接",
      "Si 基底上 Mo/S 前驱体气相沉积并聚集为二维非晶胚胎的成核教学模型。",
      ["MoS2化学气相沉积成核", "二维非晶胚胎成核", "MoS2 CVD amorphous nucleation"],
      build_47_mos2_cvd_nucleation, temp=900.0),
    E("ms_48_graphene_pseudogauge_shielding", 48, "石墨烯赝规范场弹性应变屏蔽", "烧结冲击激光与焊接",
      "对石墨烯施加 C3v 三轴非均匀弹性应变场并弛豫，演示赝规范场应变分布。",
      ["石墨烯赝规范场", "弹性应变屏蔽", "graphene pseudogauge strain shielding"],
      build_48_graphene_pseudogauge_shielding,
      [P("strain_amp", "三轴应变幅值", 0.03, 0.005, 0.1)]),
    E("ms_49_defect_enhanced_thermal_cond", 49, "缺陷散射增强纳米尺度热导率（Si 掺 Ge）", "烧结冲击激光与焊接",
      "Si 掺 Ge 纳米加热区两端 Langevin 控温非平衡热传导，输出沿 X 向温度梯度。",
      ["缺陷散射增强热导率", "Si掺Ge纳米热传导", "defect enhanced nanoscale thermal conductivity"],
      build_49_defect_enhanced_thermal_cond,
      [P("ge_fraction", "Ge 掺杂比例", 0.15, 0.0, 0.5),
       P("delta_temp", "冷热端温差 (K)", 80.0, 10.0, 300.0)]),
    E("ms_50_ice_shear_rigid_surface", 50, "刚性表面冰层剪切行为", "烧结冲击激光与焊接",
      "支持亲水/疏水刚性基底表面冰层受顶板剪切的界面滑移与剪切力统计。",
      ["刚性表面冰层剪切", "冰层界面剪切摩擦", "ice shear rigid surface"],
      build_50_ice_shear_rigid_surface,
      [P("wettability", "基底润湿性", "hydrophilic", choices=["hydrophilic", "hydrophobic"])],
      temp=240.0),
    E("ms_51_droplet_impact_substrate", 51, "液滴撞击固体基底铺展-收缩-反弹", "烧结冲击激光与焊接",
      "可调初速度的水液滴撞击固体基底动力学过程，追踪液滴质心高度演化。",
      ["液滴撞击固体基底", "液滴铺展收缩反弹", "droplet impact substrate dynamics"],
      build_51_droplet_impact_substrate,
      [P("impact_vel_A_ps", "撞击初速度 (Å/ps)", 2.5, 0.2, 10.0)]),
    E("ms_52_dual_cylinder_hot_press_weld", 52, "双圆柱加热棒热压焊接 + OVITO 实时成键分析", "烧结冲击激光与焊接",
      "上下双圆柱加热棒挤压加热相邻铜板实现热压焊接，并附带 OVITO CreateBondsModifier 成键分析脚本。",
      ["双圆柱加热棒热压焊接", "OVITO create bonds成键", "dual cylinder hot press welding OVITO"],
      build_52_dual_cylinder_hot_press_weld,
      [P("weld_temp", "焊接加热温度 (K)", 1100.0, 500.0, 2000.0)]),
    E("ms_53_friction_stir_spot_welding", 53, "Al-Al / Al-Mg 旋转球形工具摩擦搅拌点焊", "烧结冲击激光与焊接",
      "支持 Al-Al 同种或 Al-Mg 异种叠板在旋转球形搅拌头作用下的压入与搅拌点焊。",
      ["摩擦搅拌点焊", "Al-Al Al-Mg搅拌焊", "friction stir spot welding Al-Mg"],
      build_53_friction_stir_spot_welding,
      [P("weld_pair", "焊接板材组合", "Al-Mg", choices=["Al-Mg", "Al-Al"])]),
    E("ms_54_cu_ultrasonic_welding", 54, "铜板压紧与往复剪切超声波焊接", "烧结冲击激光与焊接",
      "上下铜板先法向压紧，再由焊头施加高频往复剪切振动（fix move wiggle）实现超声波焊接。",
      ["铜板超声波焊接", "压紧往复剪切焊接", "Cu ultrasonic welding wiggle"],
      build_54_cu_ultrasonic_welding,
      [P("usw_amp_A", "超声往复振幅 (Å)", 2.0, 0.5, 6.0),
       P("usw_period_ps", "超声振动周期 (ps)", 1.0, 0.2, 5.0)]),
])


def find_eam():
    here = Path(__file__).resolve().parent
    candidates = [
        here / "lammps-runtime" / "lammps" / "potentials" / "Cu_u3.eam",
        here / "lammps" / "potentials" / "Cu_u3.eam",
        here.parent / "potentials" / "Cu_u3.eam",
    ]
    for env_key in ("LAMMPS_POTENTIALS", "ASC_LAMMPS_POTENTIALS"):
        val = os.environ.get(env_key, "")
        if val:
            candidates.append(Path(val) / "Cu_u3.eam")
    for p in candidates:
        if p.is_file():
            return p
    return None


def _pair_morse_params(e1, e2, role1, role2, extra):
    # Teaching Morse parameters: D0 (eV), alpha (1/A), r0 (A)
    if "fluid" in (role1, role2):
        # Water/He/Ar/lubricant weak interaction
        if extra.get("ice_wettability") == "hydrophilic" and ({"Cu", "O"} == {e1, e2}):
            return 0.14, 1.4, 2.75
        if extra.get("ice_wettability") == "hydrophobic" and ({"Cu", "O"} == {e1, e2}):
            return 0.025, 1.4, 3.25
        if "H" in (e1, e2):
            return 0.015, 1.5, 2.2
        if "He" in (e1, e2) or "Ar" in (e1, e2):
            return 0.02, 1.4, 3.1
        return 0.06, 1.4, 3.05
    if "2d" in (role1, role2) and role1 != role2:
        # Interlayer vdW coupling between 2D sheet and substrate/indenter
        return 0.045, 1.35, 3.25
    if role1 == "2d" and role2 == "2d":
        if {e1, e2} <= {"C", "B", "N"}:
            return 0.65, 1.85, 1.44
        return 0.42, 1.60, 2.40
    if extra.get("spinodal_demix") and e1 != e2:
        return 0.18, 1.35, 3.15
    # Metal / ceramic / semiconductor teaching Morse parameters
    r_map = {
        "C": 1.65, "N": 1.95, "O": 2.05, "B": 1.95, "H": 1.50,
        "Si": 2.45, "Ge": 2.55, "Al": 2.86, "Mg": 3.10, "Ca": 3.20,
        "Ti": 2.85, "Cr": 2.55, "Mn": 2.58, "Fe": 2.54, "Co": 2.52,
        "Ni": 2.52, "Cu": 2.60, "Ga": 2.65, "As": 2.65, "Nb": 2.88,
        "Mo": 2.75, "Pd": 2.78, "Ta": 2.88, "W": 2.78, "Re": 2.76, "Au": 2.88, "S": 2.35,
    }
    r0 = 0.5 * (r_map.get(e1, 2.65) + r_map.get(e2, 2.65))
    d0 = 0.34 if e1 == e2 else 0.30
    return d0, 1.40, r0


def serialize(eid, m: System):
    m.extra["example_id"] = eid
    if not len(m):
        raise ValueError(f"{eid}: 生成的结构没有原子。")
    pos = np.asarray(m.pos, dtype=float)
    if not np.isfinite(pos).all() or np.any(m.box <= 0):
        raise ValueError(f"{eid}: 结构坐标或模拟盒无效。")
    periodic = tuple(b == "p" for b in m.boundary.split())
    for k in range(3):
        if periodic[k]:
            pos[:, k] %= m.box[k]
            pos[pos[:, k] >= m.box[k], k] = 0.0
    if np.any(pos < -1e-6) or np.any(pos > m.box + 1e-6):
        raise ValueError(f"{eid}: 原子超出模拟盒 min={pos.min(axis=0)} max={pos.max(axis=0)} box={m.box}")
    m.pos = [q.copy() for q in pos]
    # Deduplicate any non-bonded atoms closer than 1.25 A across periodic boundaries
    bonded_atoms = {i for b in m.bonds for i in (b[0], b[1])}
    if any(periodic) and len(m.pos) > 1:
        arr = np.asarray(m.pos, dtype=float)
        drop = set()
        for i in range(len(arr)):
            if i in drop:
                continue
            if i + 1 >= len(arr):
                break
            diff = arr[i+1:] - arr[i]
            for k in range(3):
                if periodic[k]:
                    diff[:, k] -= np.round(diff[:, k] / m.box[k]) * m.box[k]
            d2 = np.einsum('ij,ij->i', diff, diff)
            close = np.flatnonzero(d2 < 1.25 * 1.25)
            for off in close:
                j = i + 1 + int(off)
                if j in drop:
                    continue
                if i in bonded_atoms and j in bonded_atoms:
                    continue
                if j not in bonded_atoms:
                    drop.add(j)
                elif i not in bonded_atoms:
                    drop.add(i)
                    break
        if drop:
            m.delete(drop)
            pos = np.asarray(m.pos, dtype=float)

    types = []
    atom_types = []
    lookup = {}
    for e, g, role in zip(m.elements, m.groups, m.roles):
        key = (e, g, role)
        if key not in lookup:
            lookup[key] = len(types) + 1
            types.append(key)
        atom_types.append(lookup[key])

    molecular = bool(m.bonds or m.angles or any(abs(q) > 0 for q in m.charges))
    atom_style = "full" if molecular else "atomic"
    bond_types, angle_types = [], []
    bond_lookup, angle_lookup = {}, {}
    bonds, angles = [], []
    for i, j, k_val, r_val in m.bonds:
        key = (round(float(k_val), 4), round(float(r_val), 3))
        if key not in bond_lookup:
            bond_lookup[key] = len(bond_types) + 1
            bond_types.append(key)
        bonds.append((bond_lookup[key], i + 1, j + 1))
    for i, j, k, k_val, th_val in m.angles:
        key = (round(float(k_val), 4), round(float(th_val), 3))
        if key not in angle_lookup:
            angle_lookup[key] = len(angle_types) + 1
            angle_types.append(key)
        angles.append((angle_lookup[key], i + 1, j + 1, k + 1))

    data = [f"ASC original LAMMPS molsim example {eid}", "", f"{len(m)} atoms"]
    if molecular:
        data += [f"{len(bonds)} bonds", f"{len(angles)} angles"]
    data += [f"{len(types)} atom types"]
    if molecular:
        data += [f"{len(bond_types)} bond types", f"{len(angle_types)} angle types"]
    data += [""]
    for k, axis in enumerate("xyz"):
        data.append(f"0.0 {m.box[k]:.8f} {axis}lo {axis}hi")
    data += ["", "Masses", ""]
    for i, (e, g, role) in enumerate(types, 1):
        data.append(f"{i} {MASS[e]:.6f} # {e} {g}")
    data += ["", f"Atoms # {atom_style}", ""]
    for i, q in enumerate(pos):
        coords = " ".join(f"{v:.8f}" for v in q)
        if molecular:
            data.append(f"{i+1} {m.mols[i]} {atom_types[i]} {m.charges[i]:.6f} {coords}")
        else:
            data.append(f"{i+1} {atom_types[i]} {coords}")
    if bonds:
        data += ["", "Bonds", ""]
        data += [f"{n} {t} {i} {j}" for n, (t, i, j) in enumerate(bonds, 1)]
    if angles:
        data += ["", "Angles", ""]
        data += [f"{n} {t} {i} {j} {k}" for n, (t, i, j, k) in enumerate(angles, 1)]

    xyz = [
        str(len(m)),
        'Lattice="' + " ".join(f(v) for v in [m.box[0], 0, 0, 0, m.box[1], 0, 0, 0, m.box[2]])
        + '" Properties=species:S:1:pos:R:3',
    ]
    for e, q in zip(m.elements, pos):
        xyz.append(f"{e} {q[0]:.6f} {q[1]:.6f} {q[2]:.6f}")

    # Determine potential: pure Cu without bonds/angles can use Cu_u3.eam when present
    unique_els = {t[0] for t in types}
    source = find_eam() if (m.allow_eam and unique_els == {"Cu"} and not molecular) else None
    potential = "eam" if source is not None else "morse"

    n_steps = int(m.p["steps"])
    output_every = max(1, min(10, n_steps // 5 if n_steps >= 5 else 1))

    lines = [
        f"# ASC Original LAMMPS Example: {eid}",
        f"# Title: {CATALOG[eid]['title']}",
        f"# Potential: {'Cu_u3.eam (bundled EAM)' if potential == 'eam' else 'Self-contained teaching Morse/Harmonic potential (not a quantitative force field)'}",
        "units metal",
        "dimension 3",
        f"boundary {m.boundary}",
        f"atom_style {atom_style}",
        f"read_data {eid}.lmp",
        "",
    ]

    if potential == "eam":
        lines += [
            "pair_style eam",
            "pair_coeff * * Cu_u3.eam",
        ]
    else:
        lines += ["pair_style morse 5.5"]
        for i in range(len(types)):
            for j in range(i, len(types)):
                e1, _, r1 = types[i]
                e2, _, r2 = types[j]
                d0, alpha, r0 = _pair_morse_params(e1, e2, r1, r2, m.extra)
                lines.append(f"pair_coeff {i+1} {j+1} {f(d0)} {f(alpha)} {f(r0)}")
    if molecular:
        lines += ["bond_style harmonic", "angle_style harmonic"]
        for idx, (k_val, r_val) in enumerate(bond_types, 1):
            lines.append(f"bond_coeff {idx} {f(k_val)} {f(r_val)}")
        for idx, (k_val, th_val) in enumerate(angle_types, 1):
            lines.append(f"angle_coeff {idx} {f(k_val)} {f(th_val)}")

    lines += [
        "",
        "neighbor 2.0 bin",
        "neigh_modify delay 0 every 1 check yes",
        f"timestep {f(m.dt)}",
        "",
    ]

    # Define groups from atom types
    group_to_types = {}
    for idx, (e, g, role) in enumerate(types, 1):
        group_to_types.setdefault(g, []).append(str(idx))
    for g, tlist in group_to_types.items():
        lines.append(f"group {g} type " + " ".join(tlist))

    immobile = list(dict.fromkeys(m.fixed + m.moving))
    if immobile:
        lines.append("group immobile union " + " ".join(immobile))
        lines.append("group mobile subtract all immobile")
    else:
        lines.append("group mobile union all")

    # Freeze fixed groups
    if m.fixed:
        lines.append("group fixed_all union " + " ".join(m.fixed))
        lines.append("velocity fixed_all set 0.0 0.0 0.0")
        lines.append("fix freeze_fixed fixed_all setforce 0.0 0.0 0.0")

    # Gentle short minimization on mobile atoms to eliminate any local close contacts
    lines += [
        "minimize 1.0e-4 1.0e-5 30 60",
        "reset_timestep 0",
        "",
        "compute mobile_temp mobile temp",
        f"thermo {output_every}",
        "thermo_style custom step atoms temp pe ke etotal press",
        "thermo_modify temp mobile_temp lost error flush yes",
        f"dump trajectory all custom {output_every} {eid}.lammpstrj id type element x y z vx vy vz",
        "dump_modify trajectory element " + " ".join(t[0] for t in types) + " sort id",
        "",
    ]

    # Resolve special dynamic command placeholders
    cmds = []
    for c in m.commands:
        if c == "__MC_SWAP_LINE__":
            work_types = [idx for idx, (e, g, role) in enumerate(types, 1) if g == "work"]
            t1, t2 = work_types[0], work_types[1]
            cmds.append(f"fix mc_sro work atom/swap 5 4 {int(m.p['seed'])} {f(m.p['temperature'])} types {t1} {t2}")
        elif c == "__XRD_COMPUTE_LINE__":
            el_list = " ".join(t[0] for t in types)
            cmds.append(f"compute xrd_all all xrd 1.541838 {el_list} 2Theta 30 90 c 1 1 1 LP 1 echo")
        elif c == "__DEPOSIT_TI_LINE__":
            ti_t = next(idx for idx, (e, g, role) in enumerate(types, 1) if e == "Ti")
            cmds.append(f"fix dep_ti all deposit 4 {ti_t} 10 {int(m.p['seed'])} region dep_box vz -1.5 -1.0 near 2.0")
        elif c == "__DEPOSIT_NB_LINE__":
            nb_t = next(idx for idx, (e, g, role) in enumerate(types, 1) if e == "Nb")
            cmds.append(f"fix dep_nb all deposit 4 {nb_t} 10 {int(m.p['seed'])+1} region dep_box vz -1.5 -1.0 near 2.0")
        else:
            cmds.append(c.replace("__OUT_EVERY__", str(output_every)))

    lines += cmds
    lines += ["", f"write_data {eid}_final.lmp", ""]
    script = chr(10).join(lines) + chr(10)
    return chr(10).join(data) + chr(10), chr(10).join(xyz) + chr(10), script, types, potential, source


def resolve(name):
    key = str(name or "").strip()
    if key in CATALOG:
        return key
    low = key.lower()
    for eid, item in CATALOG.items():
        if eid.lower() == low or item["title"].lower() == low:
            return eid
        if any(a.lower() == low for a in item["aliases"]):
            return eid
    raise ValueError("未知的 LAMMPS 分子模拟示例：" + key)


def is_example(name):
    try:
        resolve(name)
        return True
    except ValueError:
        return False


def parameters(example_id, overrides=None):
    eid = resolve(example_id)
    item = CATALOG[eid]
    fields = {p["key"]: p for p in item["fields"]}
    result = {p["key"]: p["default"] for p in item["fields"]}
    for key, raw in (overrides or {}).items():
        if key not in fields:
            raise ValueError(f"{eid} 不支持参数：{key}")
        spec = fields[key]
        kind = spec["kind"]
        if kind == "choice":
            val = str(raw).strip()
            if val not in spec["choices"]:
                raise ValueError(f"{key} 仅支持 {spec['choices']}，实际={val!r}")
        elif kind == "int":
            val = int(float(raw))
            if not (spec["min"] <= val <= spec["max"]):
                raise ValueError(f"{key} 超出范围 [{spec['min']}, {spec['max']}]：{val}")
        else:
            val = float(raw)
            if not math.isfinite(val) or not (spec["min"] <= val <= spec["max"]):
                raise ValueError(f"{key} 超出范围 [{spec['min']}, {spec['max']}]：{val}")
        result[key] = val
    return result


def parse_overrides(items):
    out = {}
    for entry in items or []:
        if "=" not in entry:
            raise ValueError("参数格式必须为 KEY=VALUE：" + str(entry))
        k, v = entry.split("=", 1)
        out[k.strip()] = v.strip()
    return out


def build(example_id, project, overrides=None):
    eid = resolve(example_id)
    p = parameters(eid, overrides)
    m = System(p)
    CATALOG[eid]["builder"](m)
    data, xyz, script, types, potential, source = serialize(eid, m)
    project = Path(project)
    project.mkdir(parents=True, exist_ok=True)
    files = {
        "data": f"{eid}.lmp",
        "xyz": f"{eid}.xyz",
        "input": f"in.{eid}.lammps",
        "metadata": f"{eid}.json",
    }
    for key, text in (("data", data), ("xyz", xyz), ("input", script)):
        (project / files[key]).write_text(text, encoding="utf-8", newline=chr(10))
    if source is not None:
        shutil.copy2(source, project / "Cu_u3.eam")
        files["potential"] = "Cu_u3.eam"
    for fname, content in m.extra_files.items():
        (project / fname).write_text(content, encoding="utf-8", newline=chr(10))
        files[fname] = fname
    periodic = tuple(b == "p" for b in m.boundary.split())
    item = CATALOG[eid]
    metadata = dict(
        id=eid,
        number=item["number"],
        title=item["title"],
        family=item["family"],
        aliases=item["aliases"],
        original=True,
        parameters=p,
        atom_count=len(m),
        composition=dict(Counter(m.elements)),
        groups=dict(Counter(m.groups)),
        box_A=m.box.tolist(),
        boundary=m.boundary,
        atom_style="full" if (m.bonds or m.angles or any(m.charges)) else "atomic",
        types=[dict(type=i, element=t[0], group=t[1], role=t[2]) for i, t in enumerate(types, 1)],
        bonds=len(m.bonds),
        angles=len(m.angles),
        potential=potential,
        potential_description="Cu_u3.eam" if potential == "eam" else "Self-contained teaching Morse/Harmonic",
        timestep_ps=m.dt,
        minimum_distance_A=min_distance(m.pos, m.box, periodic),
        files=files,
        notes=m.notes,
        details=m.extra,
    )
    (project / files["metadata"]).write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
    return metadata


def report(metadata, project):
    project = Path(project)
    files = metadata["files"]
    return dict(
        success=True,
        built=True,
        model=metadata["id"],
        route="molsim",
        preferred_engine="NumPy/LAMMPS",
        atom_count=metadata["atom_count"],
        final_structure=str(project / files["data"]),
        lammps_input=str(project / files["input"]),
        files=files,
    )


def run_plan(plan, project):
    eid = resolve(plan["route"])
    overrides = {}
    for key, values in (plan.get("steps") or {}).items():
        if key == "molsim_build":
            overrides.update(values or {})
    metadata = build(eid, project, overrides)
    result = report(metadata, project)
    (Path(project) / "cli-execution.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return result


def register(models, stage, field, model):
    existing = {m["id"] for m in models}
    for eid, item in CATALOG.items():
        if eid in existing:
            raise ValueError("重复的 LAMMPS 分子模拟示例 ID：" + eid)
        fields = [
            field(p["key"], p["label"], p["default"], p["kind"], p["min"], p["max"], p["choices"])
            for p in item["fields"]
        ]
        summary = item["description"] + " 检索别名：" + "；".join(item["aliases"])
        model(
            eid,
            item["title"],
            CATEGORY,
            summary,
            [stage("molsim_build", "构建 LAMMPS 分子模拟示例", item["description"], fields)],
            CAUTION,
        )
        models[-1].update(
            preferred_engine="NumPy/LAMMPS",
            recipe_engine="NumPy",
            execution_mode="molsim",
            family=item["family"],
            aliases=list(item["aliases"]),
            source_number=item["number"],
        )


def search(query=""):
    q = str(query or "").strip().lower()
    if not q:
        return list(CATALOG.values())
    hits = []
    for eid, item in CATALOG.items():
        hay = " ".join([eid, item["title"], item["family"], item["description"], *item["aliases"]]).lower()
        if q in hay or all(tok in hay for tok in q.split()):
            hits.append(item)
    return hits


def exact_matches(query):
    q = str(query or "").strip().lower()
    if not q:
        return []
    matched = []
    for eid, item in CATALOG.items():
        if q == eid.lower() or q == item["title"].lower() or any(q == a.lower() for a in item["aliases"]):
            matched.append(eid)
    return matched


_MOLSIM_CUES = (
    "molsim", "ms_", "六边形多晶", "梯度多晶", "金属化合物原子层", "圆柱花纹", "动态区域",
    "分层密度", "chunk/atom", "ave/chunk", "宽禁带", "异形压头", "前角", "L形刀具",
    "WS2涂层", "旋转刀具", "保载压痕", "短程有序", "atom/swap", "二维异质结", "单原子催化",
    "纳米流体润滑", "先扭转再拉伸", "addtorque", "双向压缩", "阻尼参数", "纳米层状",
    "CoCuFeNiPd", "共析强化", "无钴中熵", "非晶氧化物", "C-S-H", "水泥凝胶", "氦气泡",
    "裂纹桥接", "非晶相变", "Escaig", "非Schmid", "Ni4Ti3", "AlSi10Mg", "BN纳米管",
    "范德华封装", "弹丸穿透", "冲击层裂", "xrd", "衍射", "团簇辐照", "双温模型", "ttm",
    "316L", "旋节分解", "团簇沉积", "非晶胚胎", "赝规范场", "声子热导", "冰层剪切",
    "液滴撞击", "热压焊接", "搅拌点焊", "超声波焊接", "wiggle",
)


def relevant_to_query(query):
    q = str(query or "").strip().lower()
    if not q:
        return False
    if exact_matches(q):
        return True
    return any(cue.lower() in q for cue in _MOLSIM_CUES)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Build an original LAMMPS molecular simulation example for ASC.")
    parser.add_argument("example", help="Example ID or alias")
    parser.add_argument("--output-dir", required=True, help="Target project directory")
    parser.add_argument("--params-file", default="", help="Optional JSON file with parameter overrides")
    parser.add_argument("--set", dest="overrides", action="append", default=[], metavar="KEY=VALUE")
    args = parser.parse_args(argv)
    overrides = {}
    if args.params_file:
        overrides.update(json.loads(Path(args.params_file).read_text(encoding="utf-8")))
    overrides.update(parse_overrides(args.overrides))
    meta = build(args.example, args.output_dir, overrides)
    print(json.dumps(report(meta, args.output_dir), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
