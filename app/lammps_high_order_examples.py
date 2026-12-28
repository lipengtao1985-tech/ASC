"""Original, parameterized advanced molecular-dynamics teaching examples for ASC.

All builders and LAMMPS inputs in this module are generated from public physical
topics and standard LAMMPS commands. Generic Morse/LJ parameters are teaching
models, not validated material force fields.
"""
from __future__ import annotations

import argparse
import copy
import itertools
import json
import math
import os
import shutil
import sys
from collections import Counter
from pathlib import Path

import numpy as np

MASS = {
    "H": 1.008, "C": 12.011, "O": 15.999, "Al": 26.982, "Si": 28.085,
    "Cr": 51.996, "Fe": 55.845, "Co": 58.933, "Ni": 58.693, "Cu": 63.546,
    "Zr": 91.224, "Ar": 39.948,
}
LATTICE = {
    "Cu": 3.615, "Fe": 2.8665, "Al": 4.05, "Ni": 3.52, "Si": 5.431,
    "C": 3.567, "SiC": 4.36, "HEA": 3.58, "AlHEA": 3.60, "CuZr": 3.25,
}
FCC = [(0, 0, 0), (0, .5, .5), (.5, 0, .5), (.5, .5, 0)]
BCC = [(0, 0, 0), (.5, .5, .5)]
DIA = FCC + [tuple(v + .25 for v in p) for p in FCC]
HEA = ["Fe", "Ni", "Cr", "Co", "Cu"]
HEA_AL = ["Al", "Co", "Cr", "Fe", "Ni"]
CATEGORY = "高阶 LAMMPS 原创示例"
CAUTION = (
    "独立原创的缩小尺寸教学模型。纯 Cu 可使用 LAMMPS 随附的 Cu_u3.eam；"
    "其他体系默认使用通用教学 Morse/LJ 势，不能直接用于定量研究。"
    "短步数运行仅验证输入和数值稳定性，不代表已完成相应物理过程。"
)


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
    pos = np.asarray(pos, dtype=float)
    best = float("inf")
    for i in range(0, len(pos), 256):
        d = distances(pos[i:i + 256], pos, box, periodic)
        for j in range(d.shape[0]):
            d[j, i + j] = np.inf
        if d.size:
            best = min(best, float(d.min()))
    return best


def transform(points, matrix):
    # Element-wise 3D transform also works with Python environments lacking a working BLAS.
    points = np.asarray(points, dtype=float)
    return np.sum(points[..., :, None] * matrix, axis=-2)


def rotation_z(angle):
    c, s = math.cos(angle), math.sin(angle)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])


def material_info(material):
    if isinstance(material, tuple):
        return material
    table = {
        "Cu": ("fcc", ["Cu"], LATTICE["Cu"]),
        "Fe": ("bcc", ["Fe"], LATTICE["Fe"]),
        "Al": ("fcc", ["Al"], LATTICE["Al"]),
        "Ni": ("fcc", ["Ni"], LATTICE["Ni"]),
        "Si": ("diamond", ["Si"], LATTICE["Si"]),
        "C": ("diamond", ["C"], LATTICE["C"]),
        "SiC": ("zincblende", ["Si", "C"], LATTICE["SiC"]),
        "HEA": ("fcc", HEA, LATTICE["HEA"]),
        "AlHEA": ("fcc", HEA_AL, LATTICE["AlHEA"]),
        "CuZr": ("bcc", ["Cu", "Zr"], LATTICE["CuZr"]),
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

    def __len__(self):
        return len(self.pos)

    def new_mol(self):
        self.molecule_counter += 1
        return self.molecule_counter

    def add(self, pos, elements, group="work", role="solid", mol=None, charges=None, clean=1.25):
        pos = np.asarray(pos, dtype=float).reshape(-1, 3)
        n = len(pos)
        elements = [elements] * n if isinstance(elements, str) else list(elements)
        mols = [0] * n if mol is None else list(mol)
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
        basis = {"fcc": FCC, "bcc": BCC, "diamond": DIA, "zincblende": DIA}[lattice]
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
            c = (lo + hi) / 2 if center is None else np.asarray(center, dtype=float)
            mask &= shape(pts - c)
        sub = np.tile(np.arange(len(basis)), len(grid))[mask]
        pts = pts[mask]
        if lattice == "zincblende":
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
        return self.block(c - r - .01, c + r + .01, material, group,
                          shape=lambda q: np.sum(q * q, axis=1) <= r * r, center=c, **kw)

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

    def assign(self, indices, group):
        for i in indices:
            self.groups[int(i)] = group

    def split_bottom(self, group="work", thickness=2.0, new="base"):
        ids = self.idx(group)
        z = np.asarray(self.pos)[ids, 2]
        chosen = ids[z <= z.min() + thickness + 1e-7]
        self.assign(chosen, new)
        if new not in self.fixed:
            self.fixed.append(new)
        return chosen

    def cmd(self, *lines):
        for line in lines:
            if isinstance(line, (list, tuple)):
                self.commands.extend(line)
            elif line is not None:
                self.commands.append(line)

    def run(self, fraction=1.0, reset=True):
        if reset:
            self.cmd("reset_timestep 0")
        if fraction == 1:
            self.cmd("run ${nsteps}")
        else:
            name = f"runsteps{len(self.commands)}"
            self.cmd(f"variable {name} equal max(1,round(v_nsteps*{f(fraction)}))",
                     "run ${" + name + "}")

    def network(self, ids, cutoff=1.75, angle=120.0, periodic=(False, False, False),
                bond_k=12.0, angle_k=1.5):
        ids = np.asarray(ids, dtype=int)
        if len(ids) == 0:
            return
        pos = np.asarray(self.pos)[ids]
        d = distances(pos, box=self.box, periodic=periodic)
        adj = {int(i): [] for i in ids}
        for a, b in zip(*np.where(np.triu(d < cutoff, 1))):
            i, j = int(ids[a]), int(ids[b])
            self.bonds.append((i, j, bond_k, round(float(d[a, b]), 5)))
            adj[i].append(j)
            adj[j].append(i)
        for j, neigh in adj.items():
            for a, b in itertools.combinations(neigh, 2):
                self.angles.append((a, j, b, angle_k, angle))

    def graphene(self, nx, ny, z, origin=(0.0, 0.0), group="graphene"):
        cc = 1.42
        ax, ay = math.sqrt(3) * cc, 3 * cc
        pts = []
        for i in range(nx):
            for j in range(ny):
                for bx, by in [(0, 0), (0, cc), (ax / 2, 1.5 * cc), (ax / 2, 2.5 * cc)]:
                    pts.append([origin[0] + i * ax + bx, origin[1] + j * ay + by, z])
        mol = self.new_mol()
        m = self.add(pts, "C", group, role="network", mol=[mol] * len(pts), clean=0)
        return list(m.values())

    def nanotube(self, n=5, length_cells=8, center=(0, 0, 0), axis="x", group="tube", path=None):
        cc = 1.42
        circ = 3 * cc * n
        radius = circ / (2 * math.pi)
        pts = []
        for i in range(n):
            for j in range(length_cells):
                for u, v in [(0, 0), (cc, 0), (1.5 * cc, math.sqrt(3) * cc / 2),
                             (2.5 * cc, math.sqrt(3) * cc / 2)]:
                    theta = 2 * math.pi * (i * 3 * cc + u) / circ
                    axial = j * math.sqrt(3) * cc + v
                    pts.append((axial, radius * math.cos(theta), radius * math.sin(theta)))
        pts = np.asarray(pts)
        if path is None:
            out = {"x": pts, "y": pts[:, [1, 0, 2]], "z": pts[:, [1, 2, 0]]}[axis].copy()
            out += np.asarray(center)
        else:
            out = np.array([path(a, b, c) for a, b, c in pts])
        mol = self.new_mol()
        m = self.add(out, "C", group, role="network", mol=[mol] * len(out), clean=0)
        ids = list(m.values())
        self.network(ids, 1.75, 120.0)
        return ids, radius

    def polymer(self, start, count=12, axis="x", group="polymer"):
        """All-atom trans polyethylene segment with explicit terminal hydrogens."""
        carbons = [np.array([i * 1.27, 0.0, (-1) ** i * .44]) for i in range(count)]
        pts = [c.copy() for c in carbons]
        els = ["C"] * count
        local_bonds = [(i - 1, i, 10.0, 1.54) for i in range(1, count)]
        def unit(v):
            return v / math.sqrt(float(np.sum(v*v)))

        for i, c in enumerate(carbons):
            neighbors = [unit(carbons[j]-c) for j in (i-1, i+1) if 0 <= j < count]
            if len(neighbors) == 2:
                u, v = neighbors
                b = unit(-(u+v))
                n = unit(np.cross(u, v))
                beta = math.acos(max(-1.0, min(1.0, math.sqrt(float(np.sum((u+v)**2)))/2)))
                hs = [math.cos(beta)*b + math.sin(beta)*n,
                      math.cos(beta)*b - math.sin(beta)*n]
            else:
                axis_dir = -neighbors[0]
                n1 = unit(np.cross(axis_dir, np.array([0.0, 1.0, 0.0])))
                n2 = unit(np.cross(axis_dir, n1))
                beta = math.radians(70.5288)
                hs = []
                for k in range(3):
                    phi = 2*math.pi*k/3
                    hs.append(math.cos(beta)*axis_dir + math.sin(beta)*(math.cos(phi)*n1 + math.sin(phi)*n2))
            for h in hs:
                pts.append(c + unit(h) * 1.09)
                els.append("H")
                local_bonds.append((i, len(pts)-1, 15.0, 1.09))
        pts = np.asarray(pts)
        if axis == "y":
            pts = pts[:, [1, 0, 2]] * np.array([-1, 1, 1])
        elif axis == "z":
            pts = pts[:, [2, 1, 0]] * np.array([-1, 1, 1])
        pts += np.asarray(start, dtype=float)
        mol = self.new_mol()
        m = self.add(pts, els, group, role="polymer", mol=[mol] * len(pts), clean=0)
        ids = [m[i] for i in range(len(pts))]
        adj = {i: [] for i in ids}
        for i, j, k, r in local_bonds:
            self.bonds.append((ids[i], ids[j], k, r))
            adj[ids[i]].append(ids[j])
            adj[ids[j]].append(ids[i])
        for j, ns in adj.items():
            for a, b in itertools.combinations(ns, 2):
                self.angles.append((a, j, b, 1.2, 109.5))
        return ids

    def water(self, center, group="water"):
        mol = self.new_mol()
        half = math.radians(104.52 / 2)
        local = np.array([[0, 0, 0], [math.sin(half), 0, math.cos(half)],
                          [-math.sin(half), 0, math.cos(half)]])
        u1, u2, u3 = self.rng.uniform(0, 1, size=3)
        # Uniform random quaternion for molecular orientation.
        qw, qx = math.sqrt(1-u1)*math.sin(2*math.pi*u2), math.sqrt(1-u1)*math.cos(2*math.pi*u2)
        qy, qz = math.sqrt(u1)*math.sin(2*math.pi*u3), math.sqrt(u1)*math.cos(2*math.pi*u3)
        q = np.array([
            [1-2*(qy*qy+qz*qz), 2*(qx*qy-qz*qw), 2*(qx*qz+qy*qw)],
            [2*(qx*qy+qz*qw), 1-2*(qx*qx+qz*qz), 2*(qy*qz-qx*qw)],
            [2*(qx*qz-qy*qw), 2*(qy*qz+qx*qw), 1-2*(qx*qx+qy*qy)],
        ])
        m = self.add(transform(local, q.T) + np.asarray(center, dtype=float), ["O", "H", "H"],
                     group, role="water", mol=[mol] * 3,
                     charges=[-.8476, .4238, .4238], clean=0)
        o, h1, h2 = m[0], m[1], m[2]
        self.bonds += [(o, h1, 22.0, 1.0), (o, h2, 22.0, 1.0)]
        self.angles.append((h1, o, h2, 2.0, 104.52))
        return [o, h1, h2]

    def co2(self, center, group="co2"):
        mol = self.new_mol()
        c = np.asarray(center, dtype=float)
        angle = float(self.rng.uniform(-.35, .35))
        v = np.array([math.sin(angle), math.cos(angle), 0.0])
        m = self.add([c, c + 1.16 * v, c - 1.16 * v], ["C", "O", "O"], group,
                     role="co2", mol=[mol] * 3, charges=[.70, -.35, -.35], clean=0)
        a, b, d = m[0], m[1], m[2]
        self.bonds += [(a, b, 30.0, 1.16), (a, d, 30.0, 1.16)]
        self.angles.append((b, a, d, 2.0, 180.0))
        return [a, b, d]


CATALOG = {}
ALIASES = {}


def example(number, key, title, family, description, params=(), aliases=(), temperature=300.0):
    def deco(fn):
        eid = "ho_" + key
        fields = [
            P("size_scale", "尺寸缩放", 1.0, .75, 2.0),
            P("temperature", "初始温度 / K", float(temperature), 1.0, 6000.0),
            P("steps", "每阶段运行步数", 1000, 1, 10000000, "int"),
            P("seed", "随机种子", 12345, 1, 900000000, "int"),
            P("potential", "势函数", "auto", choices=["auto", "teaching", "eam"]),
        ]
        fields.extend(params)
        CATALOG[eid] = dict(id=eid, numbers=[number], title=title, family=family,
                            description=description, fields=fields, builder=fn,
                            aliases=list(aliases))
        for a in aliases:
            ALIASES[a] = eid
        return fn
    return deco


def speed(default=2.0, label="加载/进给速度 / (Å/ps)"):
    return P("speed", label, float(default), 0.0, 200.0)


def radius(default=5.0, label="刀具/压头半径 / Å"):
    return P("tool_radius", label, float(default), 3.0, 15.0)


def laser(default=20.0):
    return P("laser_power", "激光功率 / (eV/ps)", float(default), 0.0, 2000.0)


def slab(m, material="Cu", nx=8, ny=5, nz=4, group="work", bottom=2.0, margin=12.0,
         top=30.0, periodic=True):
    _, _, a = material_info(material)
    nx, ny, nz = [max(2, int(round(v * m.s))) for v in (nx, ny, nz)]
    lx, ly, lz = nx * a, ny * a, nz * a
    x0 = 0.0 if periodic else margin
    y0 = 0.0 if periodic else margin
    z0 = 6.0
    m.block((x0, y0, z0), (x0 + lx, y0 + ly, z0 + lz), material, group)
    m.box = np.array([lx + (0 if periodic else 2 * margin),
                      ly + (0 if periodic else 2 * margin), z0 + lz + top], dtype=float)
    m.boundary = "p p f" if periodic else "f f f"
    if bottom:
        m.split_bottom(group, min(bottom, a * .55))
    return dict(x0=x0, y0=y0, z0=z0, lx=lx, ly=ly, lz=lz,
                top=float(m.xyz()[:, 2].max()), a=a)


def integrate(m, groups=None, mode="nvt", t1=None, t2=None, name="dyn"):
    if groups is None:
        g = "mobile"
    elif isinstance(groups, str):
        g = groups
    else:
        g = name + "_group"
        m.cmd(f"group {g} union " + " ".join(groups))
    t1 = "v_temp" if t1 is None else f(t1)
    t2 = t1 if t2 is None else f(t2)
    if mode == "nve":
        m.cmd(f"fix {name} {g} nve")
    elif mode == "nvt":
        m.cmd(f"fix {name} {g} nvt temp {t1} {t2} 0.1")
    elif mode == "langevin":
        m.cmd(f"fix {name} {g} nve",
              f"fix {name}_bath {g} langevin {t1} {t2} 0.1 {int(m.p['seed']) + 17}")
    return g


def stop(m, name="dyn", langevin=False):
    if langevin:
        m.cmd(f"unfix {name}_bath")
    m.cmd(f"unfix {name}")


def move(m, group, vx=0, vy=0, vz=0, name=None):
    name = name or ("move_" + group)
    if group not in m.moving:
        m.moving.append(group)
    m.cmd(f"fix {name} {group} move linear {f(vx)} {f(vy)} {f(vz)} units box")
    return name


def force_output(m, group, name="toolforce"):
    m.cmd(f"compute {name} {group} reduce sum fx fy fz",
          f"fix out_{name} {group} ave/time 1 1 ${{output_every}} c_{name}[1] c_{name}[2] c_{name}[3] file {name}.dat")


def indent_output(m, name):
    m.cmd(f"fix out_{name} all ave/time 1 1 ${{output_every}} f_{name}[1] f_{name}[2] f_{name}[3] file {name}.dat")


def droplet_sites(center, r, spacing=3.15, hemisphere=False):
    c = np.asarray(center, dtype=float)
    n = int(math.ceil(r / spacing)) + 1
    sites = []
    for i, j, k in itertools.product(range(-n, n + 1), repeat=3):
        q = np.array([i, j, k], dtype=float) * spacing
        if math.sqrt(float(np.sum(q*q))) <= r + 1e-8 and (not hemisphere or q[2] >= 0):
            sites.append(c + q)
    return sites


def water_drop(m, g, r=5.0):
    c = (g["x0"] + g["lx"] / 2, g["y0"] + g["ly"] / 2, g["top"] + 3.4)
    for site in droplet_sites(c, r * m.s, hemisphere=True):
        m.water(site)
    m.dt = .00025


def add_laser(m, g, group="work", pulse=False):
    x = g["x0"] + g["lx"] * .25
    y = g["y0"] + g["ly"] / 2
    width = max(3.0, g["lx"] * .16)
    m.cmd(f"variable laser_x equal {f(x)}+v_speed*step*dt")
    if m.boundary.split()[0] == "p":
        m.cmd("variable laser_dx atom x-v_laser_x-lx*round((x-v_laser_x)/lx)")
    else:
        m.cmd("variable laser_dx atom x-v_laser_x")
    pulse_expr = ""
    if pulse:
        m.cmd(f"variable pulse_time index {f(m.p.get('pulse_time', .2))}")
        pulse_expr = "*(step*dt<=v_pulse_time)"
    m.cmd(
        f"variable laser_w atom exp(-(v_laser_dx^2+(y-{f(y)})^2)/(2*{f(width)}^2))*exp(-max(0,{f(g['top'])}-z)/{f(max(3.0, g['lz']))})",
        f"compute laser_sum {group} reduce sum v_laser_w",
        f"variable laser_total equal c_laser_sum",
        f"variable laser_flux atom v_laser_power*v_laser_w/max(v_laser_total,1.0e-12){pulse_expr}",
        f"fix laser {group} heat 1 v_laser_flux",
    )


def id_group(m, name, ids):
    ids = [int(i) + 1 for i in ids]
    if not ids:
        raise ValueError(f"原子组 {name} 为空，请调整参数。")
    for k in range(0, len(ids), 80):
        m.cmd(f"group {name} id " + " ".join(str(i) for i in ids[k:k + 80]))


def split_ids(m, name, ids, fixed=False, moving=False):
    m.assign(ids, name)
    if fixed and name not in m.fixed:
        m.fixed.append(name)
    if moving and name not in m.moving:
        m.moving.append(name)
    return name


MACH = "切削、磨削、压痕与摩擦"
THERM = "激光、热传导与相变"
COMP = "复合材料、界面与拉拔"
DROP = "液滴润湿、蒸发与流体"
FORM = "成形、冲击与复杂结构"
ALLOY = "高熵合金与力学变形"


# ---------------------------------------------------------------------------
# Cutting, grinding, indentation and friction
# ---------------------------------------------------------------------------

def machining(m, material="Cu", tool="C", kind="grind", heated=False):
    p = m.p
    r = float(p["tool_radius"])
    g = slab(m, material, nx=7, ny=4, nz=3, periodic=False, margin=2 * r + 12, top=2 * r + 25)
    cy = g["y0"] + g["ly"] / 2
    depth = float(p.get("depth", 2.0))
    depth = min(depth, g["lz"] * .4)
    if kind == "cut" or kind == "elliptic":
        # Wedge-shaped cutting tool. The right-hand face is the rake face.
        tip_z = g["top"] - depth
        tip_x = g["x0"] - 3.0
        slope = math.tan(math.radians(p.get("rake_angle", 10.0)))
        height = 2 * r
        width = 1.6 * r

        def wedge(q):
            x = q[:, 0] + (width / 2)
            z = q[:, 2] + height / 2
            right = width + z * slope * .5
            left = width - (width * .25 + z * .65)
            return (z >= 0) & (z <= height) & (x <= right) & (x >= left) & (np.abs(q[:, 1]) <= max(2.0, g["ly"] / 2))

        lo = (tip_x - width, cy - g["ly"] / 2, tip_z)
        hi = (tip_x + height * abs(slope) + .5, cy + g["ly"] / 2, tip_z + height)
        center = (tip_x - width / 2, cy, tip_z + height / 2)
        m.block(lo, hi, tool, "tool", shape=wedge, center=center, clean=0)
        c = np.array([tip_x - width / 2, cy, tip_z + height / 2])
    elif kind == "cone":
        height = 1.8 * r
        tip_z = g["top"] + 2.5
        c = np.array([g["x0"] + g["lx"] * .3, cy, tip_z])

        def cone(q):
            z = q[:, 2]
            rr = 1.2 + (r - 1.2) * np.clip(z / height, 0, 1)
            return (z >= 0) & (z <= height) & (q[:, 0] ** 2 + q[:, 1] ** 2 <= rr ** 2)

        m.block((c[0] - r, c[1] - r, tip_z), (c[0] + r, c[1] + r, tip_z + height + .01),
                tool, "tool", shape=cone, center=c, clean=0)
    else:
        c = np.array([g["x0"] + g["lx"] * .3, cy, g["top"] + r + 2.5])
        m.sphere(c, r, tool, "tool", clean=0)
    if not len(m.idx("tool")):
        raise ValueError("刀具原子为空。")
    m.moving.append("tool")
    m.box[2] = max(m.box[2], float(m.xyz()[:, 2].max()) + 15)
    m.box[0] = max(m.box[0], float(m.xyz()[:, 0].max()) + 15)
    if float(m.xyz()[:, 0].min()) < 1:
        raise ValueError("刀具超出模拟盒。")

    if heated:
        integrate(m, mode="nve")
        add_laser(m, g)
        m.run(.5)
        m.cmd("unfix laser")
        stop(m)

    integrate(m, mode="langevin")
    if kind == "cut":
        move(m, "tool", "v_speed", 0, 0)
    elif kind == "elliptic":
        m.cmd(
            "variable ell_w equal 2*PI*v_frequency",
            "variable ell_x equal v_speed*step*dt+v_amp_x*sin(v_ell_w*step*dt)",
            "variable ell_z equal -min(v_depth,step*dt*v_speed*2)+v_amp_z*(cos(v_ell_w*step*dt)-1)",
            "variable ell_vx equal v_speed+v_amp_x*v_ell_w*cos(v_ell_w*step*dt)",
            "variable ell_vz equal v_amp_z*(-v_ell_w)*sin(v_ell_w*step*dt)",
            "fix move_tool tool move variable v_ell_x NULL v_ell_z v_ell_vx NULL v_ell_vz units box",
        )
    else:
        # Lower the abrasive into the surface, then feed while rotating.
        plunge = 2.5 + depth
        # Limit plunge speed to avoid an impulsive initial contact.
        m.cmd(
            "variable plunge_speed equal 3*v_speed",
            f"variable tool_z equal -min({f(plunge)},v_plunge_speed*step*dt)",
            f"variable tool_vz equal -v_plunge_speed*({f(plunge)}>v_plunge_speed*step*dt)",
            "fix move_tool tool move variable NULL NULL v_tool_z NULL NULL v_tool_vz units box",
        )
        m.run(.3)
        m.cmd("unfix move_tool", "variable actual_plunge equal $(-v_tool_z)")
        axis = "0 0 1" if kind == "cone" else "0 1 0"
        m.cmd(
            "variable rot_period equal 1/v_frequency",
            f"fix move_tool tool move transrot v_speed 0 0 {f(c[0])} {f(c[1])} $( {f(c[2])}-v_actual_plunge ) {axis} $(v_rot_period) units box",
        )
    if heated:
        add_laser_restart(m)
    force_output(m, "tool")
    m.run()


def add_laser_restart(m):
    m.cmd("fix laser work heat 1 v_laser_flux")


def mach_params(default_r=4.5):
    return [speed(5.0), radius(default_r), P("depth", "加工深度 / Å", 2.0, .2, 5.0),
            P("frequency", "旋转/振动频率 / (1/ps)", .5, .01, 10.0)]


@example(3, "diamond_cut_cu", "金刚石刀具纳米切削铜", MACH,
         "带前角的金刚石楔形刀具沿 X 切削 FCC Cu，输出切削力。",
         mach_params() + [P("rake_angle", "刀具前角 / 度", 10.0, -20.0, 30.0)],
         ["金刚石刀具纳米切削铜", "金刚石刀具切削"])
def e03(m):
    machining(m, "Cu", "C", "cut")


@example(4, "sic_elliptic_cut", "碳化硅刀具椭圆振动切削", MACH,
         "SiC 刀具沿椭圆轨迹振动切削 Cu 工件。",
         mach_params() + [P("rake_angle", "刀具前角 / 度", 5.0, -20.0, 30.0),
                          P("amp_x", "椭圆振动 X 振幅 / Å", 1.5, .1, 5),
                          P("amp_z", "椭圆振动 Z 振幅 / Å", .8, .1, 3)],
         ["碳化硅刀具椭圆振动切削", "椭圆振动切削"])
def e04(m):
    machining(m, "Cu", "SiC", "elliptic")


@example(9, "laser_assisted_grinding", "激光辅助磨削", MACH,
         "移动高斯激光预热 Cu，随后旋转金刚石磨粒进给磨削。",
         mach_params() + [laser(20)], ["激光辅助磨削"])
def e09(m):
    machining(m, "Cu", "C", "grind", True)


@example(10, "sic_cone_grind_si", "圆锥形 SiC 纳米磨削单晶硅", MACH,
         "圆锥形 SiC 磨粒下压并旋转、平移磨削单晶硅。",
         mach_params(), ["圆锥形 SiC 纳米磨削单晶硅", "圆锥形SiC纳米磨削单晶硅"])
def e10(m):
    machining(m, "Si", "SiC", "cone")


@example(30, "hea_diamond_grinding", "高熵合金 FeNiCrCoAl 磨削", MACH,
         "金刚石球同时旋转和直线进给，磨削 FeNiCrCoAl 高熵合金。",
         mach_params(), ["高熵合金 FeNiCrCoAl 磨削", "高熵合金FeNiCrCoAl磨削"])
def e30(m):
    machining(m, "AlHEA", "C", "grind")


@example(11, "hea_indentation", "高熵合金 FeNiCrCoCu 纳米压痕", MACH,
         "球形虚拟压头压入 FeNiCrCoCu 后卸载，记录压痕力。",
         [speed(3), radius(5)], ["高熵合金 FeNiCrCoCu 纳米压痕", "高熵合金FeNiCrCoCu纳米压痕"])
def e11(m):
    g = slab(m, "HEA", 6, 6, 4)
    r = m.p["tool_radius"]
    m.box[2] = max(m.box[2], g["top"] + 2 * r + 15)
    integrate(m)
    m.cmd(
        f"variable iz equal {f(g['top']+r)}-v_speed*step*dt",
        f"fix indenter work indent 10 sphere {f(g['lx']/2)} {f(g['ly']/2)} v_iz {f(r)} units box",
    )
    indent_output(m, "indenter")
    m.run()
    m.cmd(
        "variable iz_start equal $(v_iz)",
        "reset_timestep 0",
        "variable iz equal v_iz_start+v_speed*step*dt",
    )
    m.run(.5)


def friction(m, material="Cu", atomic=False, heated=False):
    p = m.p
    g = slab(m, material, 7, 5, 3)
    r = float(p["tool_radius"])
    cx, cy = g["lx"] * .3, g["ly"] / 2
    if atomic:
        c = [cx, cy, g["top"] + r + 2.4]
        m.sphere(c, r, "C", "tool", clean=0)
        m.moving.append("tool")
    m.box[2] = max(m.box[2], g["top"] + 2 * r + 15)
    if heated:
        integrate(m, mode="nve")
        add_laser(m, g)
    else:
        integrate(m, mode="langevin")
    if atomic:
        move(m, "tool", 0, 0, "-v_speed")
        m.run(.3)
        m.cmd("unfix move_tool")
        m.cmd("fix move_tool tool move linear v_speed 0 0 units box")
        force_output(m, "tool", "friction")
        m.cmd("variable friction_coeff equal abs(c_friction[1])/max(abs(c_friction[3]),1.0e-6)")
    else:
        m.cmd(
            f"variable fz_ind equal {f(g['top']+r)}-min(v_depth,v_speed*step*dt)",
            f"fix scratch work indent v_stiffness sphere {f(cx)} {f(cy)} v_fz_ind {f(r)} units box",
        )
        indent_output(m, "scratch")
        m.run(.3)
        m.cmd(
            "unfix out_scratch", "unfix scratch",
            f"variable sx equal {f(cx)}+v_speed*step*dt",
            f"variable sz equal {f(g['top']+r)}-min(v_depth,v_speed*0.3*v_nsteps*dt)",
            f"fix scratch work indent v_stiffness sphere v_sx {f(cy)} v_sz {f(r)} units box",
            "variable friction_coeff equal abs(f_scratch[1])/max(abs(f_scratch[3]),1.0e-6)",
        )
        # Append sliding data to the same output file.
        m.cmd("fix out_scratch all ave/time 1 1 ${{output_every}} f_scratch[1] f_scratch[2] f_scratch[3] file scratch_slide.dat")
    m.cmd("thermo_style custom step temp pe ke etotal press v_friction_coeff")
    m.run()


def friction_params():
    return [speed(3), radius(4.5), P("depth", "压入深度 / Å", 1.5, .1, 4),
            P("stiffness", "压头刚度 / (eV/Å³)", 10.0, .1, 1000)]


@example(12, "indent_friction", "fix indent 命令实现纳米摩擦及摩擦力计算", MACH,
         "使用 fix indent 先压入 Cu 表面，再横向滑动，记录摩擦力和摩擦系数。",
         friction_params(), ["fix indent 命令实现纳米摩擦及摩擦力计算", "纳米摩擦及摩擦力计算"])
def e12(m):
    friction(m)


@example(25, "hea_diamond_friction", "高熵合金 AlCoCrFeNi / 金刚石摩擦", MACH,
         "金刚石球压入 AlCoCrFeNi 表面并滑动，记录原子刀具受力。",
         friction_params(), ["高熵合金 AlCoCrFeNi / 金刚石摩擦", "高熵合金AlCoCrFeNi/金刚石摩擦"])
def e25(m):
    friction(m, "AlHEA", True)


@example(37, "laser_hea_friction", "激光辅助加热的高熵合金摩擦模拟", MACH,
         "移动激光加热 FeNiCrCoCu，同时以金刚石球进行摩擦。",
         friction_params() + [laser(20)], ["激光辅助加热的高熵合金摩擦模拟"])
def e37(m):
    friction(m, "HEA", True, True)


# ---------------------------------------------------------------------------
# High-entropy alloys and mechanical deformation
# ---------------------------------------------------------------------------

def bulk(m, material="Cu", n=(5, 5, 5), z0=0.0):
    _, _, a = material_info(material)
    ns = [max(2, int(round(v * m.s))) for v in n]
    size = np.array(ns, dtype=float) * a
    m.block((0, 0, z0), (size[0], size[1], z0 + size[2]), material, "work")
    m.box = size.copy()
    m.boundary = "p p p"
    return size


def stress_output(m, axis="x"):
    m.cmd(
        f"variable strain equal (l{axis}-v_initial_{axis})/v_initial_{axis}",
        f"variable stress equal -p{axis}{axis}/10000.0",
        "fix stresslog all ave/time 1 1 ${{output_every}} v_strain v_stress file stress_strain.dat",
        "thermo_style custom step temp pe ke etotal press v_strain v_stress",
    )


@example(17, "hea_tension", "高熵合金 FeNiCrCoCu 建模及拉伸模拟", ALLOY,
         "构建近等原子比 FCC FeNiCrCoCu，弛豫后沿 X 单轴拉伸。",
         [P("strain_rate", "应变率 / (1/ps)", .02, .00001, 1.0)],
         ["高熵合金 FeNiCrCoCu 建模及拉伸模拟", "高熵合金FeNiCrCoCu建模及拉伸模拟"])
def e17(m):
    size = bulk(m, "HEA", (6, 4, 4))
    integrate(m)
    m.run(.3)
    stop(m)
    m.cmd(f"variable initial_x equal {f(size[0])}",
          "fix deform all deform 1 x erate v_strain_rate units box remap x")
    integrate(m)
    stress_output(m, "x")
    m.run()


def graphene_box(m, nx=10, ny=6, z=12.0, layers=1, group="graphene"):
    nx = max(3, int(round(nx * m.s)))
    ny = max(2, int(round(ny * m.s)))
    lx, ly = nx * math.sqrt(3) * 1.42, ny * 3 * 1.42
    m.box = np.array([lx, ly, z + 25 + 3.35 * (layers - 1)])
    m.boundary = "p p f"
    all_ids = []
    for k in range(layers):
        ids = m.graphene(nx, ny, z + 3.35 * k, origin=(0, 1.42 * (k % 2)), group=group)
        m.network(ids, 1.75, 120, (True, True, False))
        all_ids.extend(ids)
    m.dt = .0005
    return all_ids


@example(21, "graphene_vacancy_tension", "空位缺陷对石墨烯拉伸力学性能影响", ALLOY,
         "在周期石墨烯中删除指定数量的碳原子，沿 X 拉伸并输出应力应变。",
         [P("vacancies", "空位数量", 4, 0, 40, "int"),
          P("strain_rate", "应变率 / (1/ps)", .02, .00001, 1.0)],
         ["空位缺陷对石墨烯拉伸力学性能影响"])
def e21(m):
    ids = graphene_box(m, 10, 6)
    count = int(m.p["vacancies"])
    if count >= len(ids) // 4:
        raise ValueError("空位数量过多。")
    chosen = sorted(int(i) for i in m.rng.choice(ids, size=count, replace=False))
    m.delete(chosen)
    m.extra["removed_vacancies"] = count
    integrate(m)
    m.run(.3)
    stop(m)
    m.cmd(f"variable initial_x equal {f(m.box[0])}",
          "fix deform all deform 1 x erate v_strain_rate units box remap x")
    integrate(m)
    stress_output(m)
    m.run()
    m.notes.append("应力为整个模拟盒（含真空）的平均应力；换算石墨烯应力需乘以盒高/有效厚度。")


def voronoi(m, lo, hi, grains=4, material="Cu", group="work", columnar=False):
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    size = hi - lo
    seeds = []
    # Stratified seeds avoid coincident grains.
    for k in range(grains):
        q = m.rng.uniform(.15, .85, size=3)
        q[0] = (k + m.rng.uniform(.2, .8)) / grains
        if columnar:
            q[2] = .5
        seeds.append(lo + q * size)
    seeds = np.array(seeds)
    accepted = []
    for k, seed in enumerate(seeds):
        pts, labels = m.crystal(lo, hi, material, angle=float(m.rng.uniform(0, math.pi / 2)),
                                origin=seed)
        if not len(pts):
            continue
        own = np.argmin(np.sum((pts[:, None, :] - seeds[None, :, :]) ** 2, axis=2), axis=1)
        mask = own == k
        m.add(pts[mask], [labels[i] for i in np.flatnonzero(mask)], group, clean=1.9)
        accepted.append(int(mask.sum()))
    m.extra.setdefault("voronoi", []).append(dict(group=group, seeds=seeds.tolist(), atoms=accepted))


@example(6, "cu_multitrack_rolling", "多晶铜多轨轧制模拟", FORM,
         "双辊对多晶 Cu 板进行多道次、不同横向轨道的旋转平移轧制。",
         [speed(5), radius(5, "轧辊半径 / Å"),
          P("passes", "轧制道次", 2, 1, 4, "int"),
          P("reduction", "每道次压下量 / Å", .6, .1, 2),
          P("grain_count", "晶粒数", 4, 2, 12, "int")],
         ["多径/多晶铜多轨轧制模拟", "多径铜多轨轧制", "多晶铜多轨轧制", "多轨轧制"])
def e06(m):
    rolling(m, multi=True)


@example(33, "metal_rolling", "LAMMPS 轧制（金属板材轧制）", FORM,
         "上下两个 Cu 轧辊反向旋转并平移，对单晶 Cu 板进行单道次轧制。",
         [speed(5), radius(5, "轧辊半径 / Å"),
          P("reduction", "每道次压下量 / Å", .8, .1, 2)],
         ["LAMMPS 轧制", "LAMMPS轧制", "金属板材轧制"])
def e33(m):
    rolling(m, multi=False)


def rolling(m, multi=False):
    p = m.p
    r = float(p["tool_radius"])
    a = LATTICE["Cu"]
    nx, ny, nz = [max(3, int(round(v * m.s))) for v in (8, 6 if multi else 4, 3)]
    lx, ly, lz = nx * a, ny * a, nz * a
    x0 = 2 * r + 10
    y0 = 8.0
    z0 = 2 * r + 12
    lo, hi = (x0, y0, z0), (x0 + lx, y0 + ly, z0 + lz)
    if multi:
        voronoi(m, lo, hi, int(p["grain_count"]), "Cu", columnar=True)
    else:
        m.block(lo, hi, "Cu")
    ids = m.idx("work")
    pos = m.xyz()
    split_ids(m, "clamp", ids[pos[ids, 0] >= x0 + lx - a * .6], fixed=True)
    passes = int(p.get("passes", 1)) if multi else 1
    cx = x0 - r - 3.0
    reduction = float(p["reduction"])
    tracks = []
    for k in range(passes):
        cy = y0 + ly * ((k + 1) / (passes + 1)) if multi else y0 + ly / 2
        tracks.append((np.array([cx, cy, z0 + lz + r - reduction * (k + 1)]),
                       np.array([cx, cy, z0 - r + reduction * (k + 1)])))
    half = min(ly / 2, max(3.0, ly / (passes + .5))) if multi else ly / 2
    for side, c in zip(("upper", "lower"), tracks[0]):
        m.block(c - [r, half, r], c + [r, half, r], "Cu", side,
                shape=lambda q: (q[:, 0] ** 2 + q[:, 2] ** 2 <= r * r) & (np.abs(q[:, 1]) <= half),
                center=c, clean=1.5)
        m.moving.append(side)
    m.box = np.array([x0 + lx + 2 * r + 15, ly + 16, z0 + lz + 2 * r + 12], float)
    m.boundary = "f f f"
    integrate(m, mode="langevin")
    period = 2 * math.pi * r / max(float(p["speed"]), .01)
    for k, (upper, lower) in enumerate(tracks):
        if k:
            pu, pl = tracks[k-1]
            m.cmd(
                "compute roller_com upper com",
                "run 0",
                f"variable return_x equal {f(upper[0])}-c_roller_com[1]",
                "variable return_x0 equal $(v_return_x)",
            )
            # Return both rollers to the entrance, shift to the next track and reduce the gap.
            m.cmd(
                f"displace_atoms upper move $(v_return_x0) {f(upper[1]-pu[1])} {f(upper[2]-pu[2])} units box",
                f"displace_atoms lower move $(v_return_x0) {f(lower[1]-pl[1])} {f(lower[2]-pl[2])} units box",
                "uncompute roller_com",
                "variable return_x delete",
                "variable return_x0 delete",
            )
        m.cmd(
            f"fix roll_upper upper move transrot v_speed 0 0 {f(upper[0])} {f(upper[1])} {f(upper[2])} 0 1 0 {f(period)} units box",
            f"fix roll_lower lower move transrot v_speed 0 0 {f(lower[0])} {f(lower[1])} {f(lower[2])} 0 -1 0 {f(period)} units box",
        )
        m.run()
        m.cmd("unfix roll_upper", "unfix roll_lower")
    if multi:
        m.notes.append("每道次结束后，同一对轧辊返回入口并移至下一横向轨道，同时减小辊隙。")


@example(1, "woven_cnt", "碳纳米管编织结构", FORM,
         "沿 X、Y 交替上下交错的原子级碳纳米管编织结构，可选二维或三维叠层。",
         [P("strands", "每个方向的纤维数", 3, 2, 6, "int"),
          P("weave_layers", "编织层数（1 为二维，多层为三维）", 1, 1, 3, "int"),
          P("tube_n", "碳纳米管手性指数 (n,n)", 4, 3, 6, "int")],
         ["编织结构", "三维编织结构", "二维编织结构"])
def e01(m):
    p = m.p
    count = int(p["strands"])
    n = int(p["tube_n"])
    r = 3 * 1.42 * n / (2 * math.pi)
    pitch = 5 * r + 8.0
    length = count * pitch
    lc = max(3, int(math.ceil(length * m.s / (math.sqrt(3) * 1.42))))
    actual = lc * math.sqrt(3) * 1.42
    pitch_eff = actual / count
    amp = r + 1.8
    layer_gap = 2 * amp + 2 * r + 3.5
    for layer in range(int(p["weave_layers"])):
        for direction in range(2):
            for j in range(count):
                transverse = 8 + (j + .5) * pitch_eff
                zc = 10 + amp + r + layer * layer_gap

                def path(a, b, c, j=j, direction=direction, transverse=transverse, zc=zc):
                    phase = math.pi * (a / pitch_eff - .5) + j * math.pi
                    sign = 1 if direction == 0 else -1
                    slope = -sign * amp * math.sin(phase) * math.pi / pitch_eff
                    norm = math.sqrt(1 + slope*slope)
                    axial = a - c * slope / norm
                    z = zc + sign * amp * math.cos(phase) + c / norm
                    return (8 + axial, transverse + b, z) if direction == 0 else (transverse - b, 8 + axial, z)

                m.nanotube(n, lc, group="work", path=path)
    m.box = np.array([actual + 16, actual + 16, 20 + 2 * (amp + r) + int(p["weave_layers"]) * layer_gap])
    m.boundary = "f f f"
    m.dt = .0005
    # Remove any accidental inter-tube contacts while preserving bonded topology.
    pos = m.xyz()
    mols = np.asarray(m.mols)
    remove = set()
    for i in range(0, len(pos), 256):
        d = distances(pos[i:i + 256], pos)
        aa, bb = np.where(d < 1.3)
        for a, b in zip(aa, bb):
            ia = i + int(a)
            ib = int(b)
            if ib > ia and mols[ia] != mols[ib] and ia not in remove:
                remove.add(ib)
    if remove:
        m.delete(remove)
    integrate(m)
    m.run()


@example(2, "fe_free_fall", "铁球自由落体及回弹", FORM,
         "BCC Fe 纳米球在增强重力下落向原子基底或刚性基底，记录质心高度与速度。",
         [P("ball_radius", "铁球半径 / Å", 5.0, 3, 12),
          P("drop_height", "下落间隙 / Å", 5.0, 2, 30),
          P("gravity", "加速度 / (Å/ps²)", 10.0, 0, 200),
          P("substrate", "基底类型", "atomic", choices=["atomic", "rigid"])],
         ["铁球自由落体及回弹", "铁球自由落体与回弹", "铁球自由落体"])
def e02(m):
    p = m.p
    r = float(p["ball_radius"]) * m.s
    g = slab(m, "Fe", 5, 5, 2, group="substrate", bottom=0, top=2 * r + p["drop_height"] + 25)
    if p["substrate"] == "rigid":
        m.delete(list(range(len(m))))
        surface = 6.0
        m.cmd("fix floor all wall/harmonic zlo 6.0 20.0 0.0 2.0")
    else:
        m.fixed.append("substrate")
        surface = g["top"]
    m.sphere((g["lx"] / 2, g["ly"] / 2, surface + p["drop_height"] + r), r, "Fe", "ball", clean=0)
    integrate(m, "ball", mode="nve")
    m.cmd(
        "variable gravity_force atom -mass*v_gravity/9648.53312",
        "fix falling ball addforce 0.0 0.0 v_gravity_force",
        "compute ball_com ball com",
        "variable ball_vz atom vz",
        "compute ball_v ball reduce ave v_ball_vz",
        "fix balllog ball ave/time 1 1 ${{output_every}} c_ball_com[3] c_ball_v file rebound.dat",
    )
    m.run()
    m.notes.append("为缩短演示时间使用增强重力；真实重力约为 9.81e-14 Å/ps²。")


@example(5, "cu_powder_compaction", "Cu 纳米颗粒粉末压制模拟", FORM,
         "多颗 Cu 纳米球在上下移动压板之间压制并升温烧结。",
         [speed(3, "压板速度 / (Å/ps)"), P("particle_count", "颗粒数量", 4, 2, 8, "int"),
          P("ball_radius", "颗粒半径 / Å", 4.5, 3, 9),
          P("sinter_temperature", "烧结温度 / K", 800.0, 1, 3000)],
         ["Cu 纳米颗粒粉末压制模拟", "Cu纳米颗粒粉末压制", "粉末压制"])
def e05(m):
    p = m.p
    r = float(p["ball_radius"]) * m.s
    count = int(p["particle_count"])
    cols = 2
    spacing = 2 * r + 1.0
    rows = math.ceil(count / cols)
    lx = cols * spacing + 2
    ly = spacing + 2
    for k in range(count):
        i, j = k % cols, k // cols
        m.sphere((1 + spacing * (i + .5), ly / 2, 6 + r + j * spacing), r, "Cu", "work")
    top = float(m.xyz()[:, 2].max()) + 1.0
    bottom = float(m.xyz()[:, 2].min()) - 1.0
    m.box = np.array([lx, ly, top + 20])
    m.boundary = "f f f"
    m.cmd(
        f"fix lower all indent 20 plane z {f(bottom)} lo units box",
        f"variable upper_z equal {f(top)}-min({f(max(1.0,(top-bottom)*.3))},v_speed*step*dt)",
        "fix upper all indent 20 plane z v_upper_z hi units box",
        "fix sides all wall/harmonic xlo 0.0 20 0 2 xhi EDGE 20 0 2 ylo 0.0 20 0 2 yhi EDGE 20 0 2",
    )
    indent_output(m, "upper")
    integrate(m, mode="langevin", t1="v_temp", t2="v_sinter_temperature")
    m.run()


@example(7, "three_point_bending", "三点弯曲 / Cu 三点弯曲", FORM,
         "Cu 金属梁两端由圆柱支撑，中心圆柱压头下压，记录载荷与挠度。",
         [speed(2), radius(3.5, "压头及支撑半径 / Å")],
         ["三点弯曲", "Cu 三点弯曲", "Cu三点弯曲", "金属梁三点弯曲"])
def e07(m):
    g = slab(m, "Cu", 12, 3, 3, bottom=0, periodic=False, margin=6, top=25)
    r = float(m.p["tool_radius"])
    cx = g["x0"] + g["lx"] / 2
    left = g["x0"] + g["lx"] * .12
    right = g["x0"] + g["lx"] * .88
    bottom = float(m.xyz()[:, 2].min())
    m.cmd(
        f"fix support_l all indent 20 cylinder y {f(left)} {f(bottom-r)} {f(r)} units box",
        f"fix support_r all indent 20 cylinder y {f(right)} {f(bottom-r)} {f(r)} units box",
        f"variable bend_z equal {f(g['top']+r)}-v_speed*step*dt",
        f"fix indenter all indent 20 cylinder y {f(cx)} v_bend_z {f(r)} units box",
    )
    ids = m.idx("work")
    pos = m.xyz()
    center = ids[np.abs(pos[ids, 0] - cx) < 2.0]
    split_ids(m, "center", center)
    integrate(m, mode="langevin")
    indent_output(m, "indenter")
    m.cmd("compute center_com center com",
          f"variable deflection equal {f(float(pos[center,2].mean()))}-c_center_com[3]",
          "thermo_style custom step temp pe ke etotal f_indenter[3] v_deflection")
    m.run()


CATALOG["ho_three_point_bending"]["numbers"].append(26)
ALIASES["ho_cu_three_point_bending"] = "ho_three_point_bending"


def impact(m, material="Cu"):
    g = slab(m, material, 4, 4, 8, bottom=2, top=35)
    a = g["a"]
    z = g["top"] + 2.6
    if m.p["impactor"] == "flyer":
        m.block((0, 0, z), (g["lx"], g["ly"], z + 2 * a), material, "flyer", clean=0)
        m.initial_velocity["flyer"] = (0, 0, "$(-v_speed)")
        integrate(m, mode="nve")
    else:
        m.cmd(
            "variable piston_z equal " + f(g["top"] + .5) + "-v_speed*step*dt",
            "fix piston work indent 20 plane z v_piston_z hi units box",
        )
        indent_output(m, "piston")
        integrate(m, mode="nve")
    m.cmd(
        "compute layers all chunk/atom bin/1d z lower 2.0 units box",
        "fix profile all ave/chunk 10 10 10 layers density/number vz temp file shock_profile.dat",
    )
    m.run()


def impact_params():
    return [speed(20, "冲击速度 / (Å/ps)"),
            P("impactor", "冲击方式", "flyer", choices=["flyer", "piston"])]


@example(8, "cu_impact", "分子动力学冲击模拟", FORM,
         "Cu 飞片或活塞高速冲击 Cu 靶材，输出沿冲击方向的分层剖面。",
         impact_params(), ["分子动力学冲击模拟", "飞片冲击"])
def e08(m):
    impact(m, "Cu")


@example(32, "hea_impact", "高熵合金 FeNiCrCoCu 冲击", FORM,
         "飞片或活塞冲击 FeNiCrCoCu 高熵合金靶材。",
         impact_params(), ["高熵合金 FeNiCrCoCu 冲击", "高熵合金FeNiCrCoCu冲击"])
def e32(m):
    impact(m, "HEA")


@example(13, "fe_graphene_irradiation", "Fe 原子辐照轰击多层石墨烯", FORM,
         "单个 Fe 原子以指定能量轰击双层石墨烯，边缘碳原子固定。",
         [P("energy", "入射能量 / eV", 100.0, 1, 5000),
          P("layers", "石墨烯层数", 2, 1, 4, "int")],
         ["Fe 原子辐照轰击多层石墨烯", "Fe原子辐照轰击多层石墨烯"])
def e13(m):
    ids = graphene_box(m, 9, 5, 10, int(m.p["layers"]))
    pos = m.xyz()
    edge = [i for i in ids if pos[i, 0] < 1.3 or pos[i, 0] > m.box[0] - 1.3
            or pos[i, 1] < 1.3 or pos[i, 1] > m.box[1] - 1.3]
    split_ids(m, "edge", edge, fixed=True)
    top = float(pos[:, 2].max())
    m.add([[m.box[0] * .5 + .3, m.box[1] * .5 + .4, top + 4]], "Fe", "projectile", clean=0)
    # Convert kinetic energy in eV to velocity in Angstrom/ps.
    velocity = math.sqrt(2 * float(m.p["energy"]) * 9648.53312 / MASS["Fe"])
    m.initial_velocity["projectile"] = (0, 0, -velocity)
    m.dt = .00025
    integrate(m, mode="nve")
    m.run()
    m.notes.append("教学势未包含高能 ZBL 核排斥；高能辐照研究需替换为适用的多体势。")


@example(35, "torsion_compression", "LAMMPS 扭转压缩复合变形过程", ALLOY,
         "Cu 纳米柱下端固定，上端同时绕 Z 轴扭转并沿 Z 压缩。",
         [speed(2, "压缩速度 / (Å/ps)"),
          P("twist_rate", "扭转角速度 / (rad/ps)", .5, .01, 10),
          P("ball_radius", "纳米柱半径 / Å", 5.0, 3, 12)],
         ["LAMMPS 扭转压缩复合变形过程", "LAMMPS扭转压缩复合变形过程", "扭转压缩"])
def e35(m):
    r = float(m.p["ball_radius"]) * m.s
    h = 25 * m.s
    c = r + 8
    m.block((c-r, c-r, 6), (c+r, c+r, 6+h), "Cu", "work",
            shape=lambda q: q[:, 0]**2 + q[:, 1]**2 <= r*r, center=(c, c, 6))
    m.box = np.array([2*c, 2*c, h+18])
    m.boundary = "f f f"
    m.split_bottom("work", 2.0)
    ids = m.idx("work")
    pos = m.xyz()
    top = ids[pos[ids, 2] >= pos[ids, 2].max() - 2]
    split_ids(m, "grip", top, moving=True)
    ztop = float(pos[top, 2].mean())
    m.cmd(
        "variable twist_period equal 2*PI/v_twist_rate",
        f"fix twist grip move transrot 0 0 -v_speed {f(c)} {f(c)} {f(ztop)} 0 0 1 $(v_twist_period) units box",
    )
    integrate(m, mode="langevin")
    force_output(m, "grip", "gripforce")
    m.run()


@example(39, "polycrystal_sine_interface", "LAMMPS 多晶正弦粗糙界面建模", FORM,
         "分别生成 Cu、Al 的 Voronoi 多晶，按正弦界面裁剪并拼接，清除界面重叠。",
         [P("amplitude", "正弦界面振幅 / Å", 2.0, 0, 5),
          P("waves", "界面波数", 1, 1, 4, "int"),
          P("grain_count", "每侧晶粒数", 4, 2, 12, "int"),
          P("interface_gap", "界面间隙 / Å", 1.0, 0, 4)],
         ["LAMMPS 多晶正弦粗糙界面建模", "LAMMPS多晶正弦粗糙界面建模", "多晶正弦粗糙界面"])
def e39(m):
    p = m.p
    lx, ly = 28 * m.s, 16 * m.s
    amp = float(p["amplitude"])
    h = max(12 * m.s, 2 * amp + 6)
    z0 = 6.0
    mid = z0 + h
    gap = float(p["interface_gap"])
    voronoi(m, (0, 0, z0), (lx, ly, mid + amp + 1), int(p["grain_count"]), "Cu", "lower")
    voronoi(m, (0, 0, mid - amp - 1), (lx, ly, mid + h), int(p["grain_count"]), "Al", "upper")
    pos = m.xyz()
    remove = []
    for i, q in enumerate(pos):
        interface = mid + amp * math.sin(2 * math.pi * int(p["waves"]) * q[0] / lx)
        if m.groups[i] == "lower" and q[2] > interface - gap / 2:
            remove.append(i)
        elif m.groups[i] == "upper" and q[2] < interface + gap / 2:
            remove.append(i)
    m.delete(remove)
    m.box = np.array([lx, ly, mid + h + 12])
    m.boundary = "p p f"
    # Remove periodic overlaps between grains across the lateral boundaries.
    pos = m.xyz()
    removed = set()
    for i in range(0, len(pos), 256):
        d = distances(pos[i:i+256], pos, m.box, (True, True, False))
        aa, bb = np.where(d < 1.9)
        for a, b in zip(aa, bb):
            ia, ib = i + int(a), int(b)
            if ia < ib and ia not in removed:
                removed.add(ib)
    m.delete(removed)
    m.split_bottom("lower", 1.8)
    integrate(m)
    m.run()


# ---------------------------------------------------------------------------
# Composite interfaces, pulling and wrapping
# ---------------------------------------------------------------------------

def graphene_composite(m, material="Al", disorder=False):
    cc = 1.42
    nx = max(4, int(round(8 * m.s)))
    ny = max(3, int(round(5 * m.s)))
    lx, ly = nx * math.sqrt(3) * cc, ny * 3 * cc
    _, _, a = material_info(material)
    mx, my = max(2, round(lx / a)), max(2, round(ly / a))
    nz = max(2, int(round(3 * m.s)))
    h = nz * a

    def metal_layer(z, group="work"):
        pts, labels = m.crystal((0, 0, 0), (mx*a, my*a, h), material)
        pts[:, 0] *= lx / (mx*a)
        pts[:, 1] *= ly / (my*a)
        pts[:, 2] += z
        if disorder:
            pts += m.rng.uniform(-.25, .25, size=pts.shape)
        m.add(pts, labels, group, clean=0)

    z0 = 8.0
    metal_layer(z0)
    lower = m.graphene(nx, ny, z0 + h + 2.8)
    metal_layer(z0 + h + 5.6 + a * .15)
    m.box = np.array([lx, ly, z0 + 2*h + 30])
    m.boundary = "p p f"
    m.network(lower, 1.75, 120, (True, True, False))
    m.dt = .0005
    return dict(lx=lx, ly=ly, z0=z0)


@example(14, "al_graphene_compression", "铝基石墨烯复合物压缩变形", COMP,
         "Al/石墨烯/Al 三明治结构，上下压板沿 Z 压缩。",
         [speed(2, "压缩速度 / (Å/ps)")],
         ["铝基石墨烯复合物压缩变形"])
def e15(m):
    graphene_composite(m)
    pos = m.xyz()
    lo, hi = float(pos[:, 2].min()) - .5, float(pos[:, 2].max()) + .5
    m.cmd(
        f"fix lower_plate all indent 20 plane z {f(lo)} lo units box",
        f"variable upper_z equal {f(hi)}-v_speed*step*dt",
        "fix upper_plate all indent 20 plane z v_upper_z hi units box",
    )
    indent_output(m, "upper_plate")
    integrate(m)
    m.run()


@example(15, "graphene_wrap_fe", "石墨烯自动卷曲到 Fe 纳米线", COMP,
         "将石墨烯片置于 BCC Fe 纳米线旁，通过界面吸引使其向纳米线卷曲。",
         [P("wire_radius", "Fe 纳米线半径 / Å", 4.0, 3, 9),
          P("adhesion", "界面吸引强度 / eV", .08, .005, .5),
          P("initial_gap", "初始界面距离 / Å", 3.0, 2.5, 5)],
         ["石墨烯自动卷曲到 Fe 纳米线", "石墨烯自动卷曲到Fe纳米线", "石墨烯自动卷曲"])
def e16(m):
    p = m.p
    r = float(p["wire_radius"])
    ny = max(2, int(round(3*m.s)))
    ly = ny * 3 * 1.42
    nx = max(5, int(round((2*math.pi*(r+3.0))/(math.sqrt(3)*1.42) * m.s)))
    width = nx * math.sqrt(3)*1.42
    cx = width/2 + 12
    cz = r + 12
    a = LATTICE["Fe"]
    nz = max(1, round(ly/a))
    pts, labels = m.crystal((-r, 0, -r), (r, nz*a, r), "Fe",
                            shape=lambda q: q[:, 0]**2 + q[:, 2]**2 <= r*r,
                            center=(0, 0, 0))
    pts[:, 1] *= ly/(nz*a)
    pts += [cx, 0, cz]
    m.add(pts, labels, "wire", clean=0)
    ids = m.graphene(nx, ny, cz+r+float(p["initial_gap"]), origin=(cx-width/2, 0))
    m.box = np.array([width+24, ly, cz+r+30])
    m.boundary = "f p f"
    m.network(ids, 1.75, 120, (False, True, False))
    m.fixed.append("wire")
    m.dt = .0005
    integrate(m)
    m.run()



@example(16, "al_graphene_crystallization", "铝/石墨烯复合物结晶过程", COMP,
         "Al/石墨烯复合物先升温熔化铝，再降温观察石墨烯界面附近的结晶。",
         [P("hot_temperature", "熔化温度 / K", 1800.0, 100, 6000),
          P("cold_temperature", "冷却终止温度 / K", 300.0, 1, 3000)],
         ["铝/石墨烯复合物结晶过程", "铝石墨烯复合物结晶"])
def e16b(m):
    graphene_composite(m, disorder=True)
    integrate(m, t1="v_temp", t2="v_hot_temperature")
    m.run(.5)
    stop(m)
    integrate(m, t1="v_hot_temperature")
    m.run(.5)
    stop(m)
    integrate(m, t1="v_hot_temperature", t2="v_cold_temperature")
    m.cmd("compute cna work cna/atom 3.2",
          "compute cna_fcc work reduce sum c_cna")
    # CNA values are written per atom; use a separate dump for structural analysis.
    m.cmd("uncompute cna_fcc",
          "dump structure all custom ${{output_every}} structure.lammpstrj id type x y z c_cna")
    m.run()
    stop(m)
    integrate(m, t1="v_cold_temperature")
    m.run(.3)


@example(18, "cu_al_welding", "Cu/Al 焊接过程", COMP,
         "Cu 与 Al 界面在压力和高温下进行热压扩散焊，随后冷却。",
         [speed(1, "热压速度 / (Å/ps)"),
          P("weld_temperature", "焊接温度 / K", 850.0, 100, 3000),
          P("interface_gap", "初始界面间隙 / Å", 2.4, 2.0, 4.0)],
         ["Cu/Al 焊接过程", "Cu/Al焊接", "Cu/Al 焊接"])
def e18(m):
    p = m.p
    g = slab(m, "Cu", 5, 5, 3, top=35)
    a = LATTICE["Al"]
    nx, ny = max(2, round(g["lx"]/a)), max(2, round(g["ly"]/a))
    nz = max(2, round(3*m.s))
    pts, labels = m.crystal((0, 0, 0), (nx*a, ny*a, nz*a), "Al")
    pts[:, 0] *= g["lx"]/(nx*a)
    pts[:, 1] *= g["ly"]/(ny*a)
    pts[:, 2] += g["top"] + float(p["interface_gap"])
    m.add(pts, labels, "upper", clean=0)
    top = float(m.xyz()[:, 2].max())
    ids = m.idx("upper")
    split_ids(m, "press", ids[m.xyz()[ids, 2] >= top-1.0], moving=True)
    move(m, "press", 0, 0, "-v_speed")
    integrate(m, t1="v_temp", t2="v_weld_temperature")
    m.run(.3)
    stop(m)
    m.cmd("unfix move_press")
    integrate(m, t1="v_weld_temperature")
    m.cmd("compute diffusion all msd com yes",
          "fix difflog all ave/time 1 1 ${{output_every}} c_diffusion[4] file diffusion.dat")
    m.run()
    stop(m)
    integrate(m, t1="v_weld_temperature", t2="v_temp")
    m.run(.5)



def pullout(m, lateral=False):
    nx = max(6, int(round(12*m.s)))
    ny = max(3, int(round(4*m.s)))
    lx, ly = nx*math.sqrt(3)*1.42, ny*3*1.42
    m.box = np.array([lx+30, ly+16, 55.0])
    m.boundary = "f f f"
    lower = m.graphene(nx, ny, 10, origin=(5, 8), group="graphene")
    count = max(6, int(round(10*m.s)))
    start_x = 5 + lx - count*1.27 - 1.0 if not lateral else 5 + (lx-count*1.27)/2
    chain = m.polymer((start_x, 8+ly/2, 13.5), count=count)
    m.network(lower, 1.75, 120)
    if not lateral:
        upper = m.graphene(nx, ny, 17.0, origin=(5, 8), group="graphene")
        m.network(upper, 1.75, 120)
    m.fixed.append("graphene")
    # Drive one terminal carbon; the remaining chain follows through bonded forces.
    split_ids(m, "pull", [chain[count-1]], moving=True)
    m.dt = .00025
    integrate(m, mode="langevin")
    if lateral:
        move(m, "pull", 0, 0, "v_speed")
    else:
        move(m, "pull", "v_speed", 0, 0)
    m.cmd(
        "compute interaction polymer group/group graphene",
        "fix interactionlog polymer ave/time 1 1 ${{output_every}} c_interaction file interaction.dat",
    )
    force_output(m, "pull", "pullforce")
    m.run()


@example(22, "pe_graphene_axial_pullout", "聚乙烯和石墨烯界面 pull out（轴向拉拔）", COMP,
         "聚乙烯链夹在双层石墨烯之间，沿链轴方向拉拔。",
         [speed(3, "拉拔速度 / (Å/ps)")],
         ["聚乙烯和石墨烯界面 pull out", "聚乙烯和石墨烯界面pull out", "聚乙烯轴向拉拔"])
def e22(m):
    pullout(m, False)


@example(23, "pe_graphene_lateral_pullout", "聚乙烯/石墨烯侧面 pull out（侧向剥离/拉拔）", COMP,
         "聚乙烯链吸附于单层石墨烯表面，拉动链端使其从表面剥离。",
         [speed(3, "剥离速度 / (Å/ps)")],
         ["聚乙烯/石墨烯侧面 pull out", "聚乙烯/石墨烯侧面pull out", "聚乙烯侧面剥离"])
def e23(m):
    pullout(m, True)


# ---------------------------------------------------------------------------
# Droplets, wetting, evaporation and fluids
# ---------------------------------------------------------------------------

@example(20, "water_cu_wetting", "水在 Cu 表面润湿过程", DROP,
         "带部分电荷的柔性水分子液滴在 Cu 表面铺展，记录液滴横向半径。",
         [P("drop_radius", "液滴半径 / Å", 5.0, 3, 12),
          P("adhesion", "水与基底吸引强度 / eV", .04, .001, .5)],
         ["水在 Cu 表面润湿过程", "水在Cu表面润湿过程", "水在Cu表面润湿"])
def e20(m):
    g = slab(m, "Cu", 7, 7, 2, top=30)
    water_drop(m, g, float(m.p["drop_radius"]))
    integrate(m)
    droplet_output(m)
    m.run()


def droplet_output(m, group="water"):
    m.cmd(
        f"compute drop_gyration {group} gyration",
        f"compute drop_com {group} com",
        f"fix droplog {group} ave/time 1 1 ${{output_every}} c_drop_gyration c_drop_com[3] file droplet.dat",
    )


@example(27, "complex_fluid_channel", "使用 LAMMPS 自带命令构建复杂流体模型", DROP,
         "LAMMPS 使用 lattice、region 和 create_atoms 在微通道内生成流体，并绕过固定多孔障碍柱。",
         [P("drive_force", "驱动单原子作用力 / (eV/Å)", .005, 0, .2),
          P("obstacle_radius", "障碍柱半径 / Å", 3.5, 2, 6),
          P("fluid_spacing", "流体初始间距 / Å", 3.8, 3.4, 5.0)],
         ["使用 LAMMPS 自带命令构建复杂流体模型", "使用LAMMPS自带命令构建复杂流体模型", "复杂流体模型"])
def e27(m):
    p = m.p
    g = slab(m, "Cu", 8, 5, 2, bottom=0, group="walls", top=24)
    m.fixed.append("walls")
    lx, ly = g["lx"], g["ly"]
    zlo = g["top"] + 3.0
    zhi = zlo + 12*m.s
    # Upper wall and two cylindrical pillars.
    a = LATTICE["Cu"]
    nx, ny = round(lx/a), round(ly/a)
    m.block((0, 0, zhi+3), (lx, ly, zhi+3+a), "Cu", "walls", clean=0)
    r = float(p["obstacle_radius"])
    pillars = []
    for cx, cy in [(lx*.35, ly*.3), (lx*.7, ly*.7)]:
        pillars.append((cx, cy))
        m.block((cx-r, cy-r, zhi*0+g["top"]+2.5), (cx+r, cy+r, zhi+.5), "Cu", "walls",
                shape=lambda q: q[:, 0]**2+q[:, 1]**2 <= r*r, center=(cx, cy, 0), clean=1.8)
    spacing = float(p["fluid_spacing"])
    # Reserve an argon type. The initial exported structure also contains the same fluid sites.
    sites = []
    for x in np.arange(spacing/2, lx-spacing*.25, spacing):
        for y in np.arange(spacing/2, ly-spacing*.25, spacing):
            for z in np.arange(zlo, zhi+.001, spacing):
                if all((x-cx)**2+(y-cy)**2 >= (r+2.8)**2 for cx, cy in pillars):
                    sites.append([x, y, z])
    m.add(sites, "Ar", "fluid", role="fluid", clean=0)
    m.box[2] = zhi+3+a+10
    m.extra["native_fluid"] = dict(lx=lx, ly=ly, zlo=zlo, zhi=zhi, spacing=spacing,
                                   pillars=pillars, radius=r+2.8, count=len(sites))
    integrate(m, mode="langevin")
    m.cmd(
        "fix drive fluid addforce v_drive_force 0.0 0.0",
        "compute flow fluid chunk/atom bin/1d z lower 2.0 units box",
        "fix flowlog fluid ave/chunk 10 10 10 flow vx density/number file flow_profile.dat",
    )
    m.run()


@example(28, "cu_sic_wetting", "金属液滴润湿模拟（Cu 液滴 / SiC 基底）", DROP,
         "Cu 液滴置于 SiC 基底上，升温后观察金属液滴润湿。",
         [P("drop_radius", "液滴半径 / Å", 5.5, 3, 12),
          P("hot_temperature", "液滴温度 / K", 1400.0, 100, 5000),
          P("adhesion", "界面吸引强度 / eV", .12, .001, 1)],
         ["金属液滴润湿模拟", "Cu 液滴 / SiC 基底", "Cu液滴/SiC基底"])
def e28(m):
    g = slab(m, "SiC", 6, 6, 2, top=35)
    r = float(m.p["drop_radius"])*m.s
    m.sphere((g["lx"]/2, g["ly"]/2, g["top"]+r+3.0), r, "Cu", "drop", clean=0)
    integrate(m, t1="v_temp", t2="v_hot_temperature")
    m.run(.5)
    stop(m)
    integrate(m, t1="v_hot_temperature")
    droplet_output(m, "drop")
    m.run()


@example(29, "cu_droplet_evaporation", "Cu 基板液滴蒸发模拟", DROP,
         "加热 Cu 基板上的水滴，统计离开基板进入气相的水分子氧原子数。",
         [P("drop_radius", "液滴半径 / Å", 5.0, 3, 12),
          P("hot_temperature", "蒸发温度 / K", 900.0, 100, 4000),
          P("adhesion", "水与基底吸引强度 / eV", .025, .001, .5)],
         ["Cu 基板液滴蒸发模拟", "Cu基板液滴蒸发模拟", "Cu基板液滴蒸发"])
def e29(m):
    g = slab(m, "Cu", 7, 7, 2, top=65)
    water_drop(m, g, float(m.p["drop_radius"]))
    integrate(m, t1="v_temp", t2="v_hot_temperature")
    m.cmd(f"region vapor block INF INF INF INF {f(g['top']+15)} INF units box")
    m.extra["vapor_region"] = True
    m.run()


@example(31, "electric_field_wetting", "电场作用下的液滴润湿", DROP,
         "对 Cu 基底上的带电水分子施加均匀电场，记录液滴形变。",
         [P("drop_radius", "液滴半径 / Å", 5.0, 3, 12),
          P("electric_field", "电场强度 / (V/Å)", .05, -2, 2),
          P("field_axis", "电场方向", "z", choices=["x", "y", "z"]),
          P("adhesion", "水与基底吸引强度 / eV", .04, .001, .5)],
         ["电场作用下的液滴润湿"])
def e31(m):
    g = slab(m, "Cu", 7, 7, 2, top=30)
    water_drop(m, g, float(m.p["drop_radius"]))
    axis = m.p["field_axis"]
    e = ["v_electric_field" if k == axis else "0.0" for k in "xyz"]
    integrate(m)
    m.cmd("fix electric water efield " + " ".join(e))
    droplet_output(m)
    m.run()


@example(36, "co2_oil_displacement", "LAMMPS CO2 驱油", DROP,
         "纳米狭缝中 CO2 受外力驱动，驱替右侧烷烃油相，记录两相质心。",
         [P("drive_force", "CO2 单原子驱动力 / (eV/Å)", .01, 0, .2),
          P("oil_chains", "烷烃链数量", 4, 2, 12, "int"),
          P("co2_count", "CO2 分子数量", 16, 4, 80, "int")],
         ["LAMMPS CO2 驱油", "LAMMPS CO2驱油", "CO2 驱油", "CO2驱油"])
def e36(m):
    p = m.p
    a = LATTICE["SiC"]
    nx, ny = max(6, round(10*m.s)), max(4, round(5*m.s))
    lx, ly = nx*a, ny*a
    m.block((0, 0, 5), (lx, ly, 5+a), "SiC", "walls", clean=0)
    bottom = float(m.xyz()[:, 2].max())
    height = 12.0
    upper = bottom + height + 3.0
    m.block((0, 0, upper), (lx, ly, upper+a), "SiC", "walls", clean=0)
    m.fixed.append("walls")
    m.box = np.array([lx, ly, upper+a+8])
    m.boundary = "f f f"
    nco2 = int(p["co2_count"])
    oil = int(p["oil_chains"])
    # Expand the channel if requested molecule counts need more room.
    co2_sites = []
    for x in np.arange(3.0, lx*.43, 3.8):
        for y in np.arange(3.0, ly-2.0, 5.0):
            for z in np.arange(bottom+3.2, upper-2.5, 3.8):
                co2_sites.append([x, y, z])
    if nco2 > len(co2_sites):
        raise ValueError(f"当前狭缝最多容纳 {len(co2_sites)} 个 CO2 分子，请增大尺寸或减少分子数。")
    for site in co2_sites[:nco2]:
        m.co2(site)
    oil_sites = []
    chain_len = 6
    for y in np.arange(2.5, ly-1.5, 4.2):
        for z in np.arange(bottom+3.2, upper-2.0, 4.0):
            for x in np.arange(lx*.50, lx-chain_len*1.27-1.0, chain_len*1.27+3):
                oil_sites.append([x, y, z])
    if oil > len(oil_sites):
        raise ValueError(f"当前狭缝最多容纳 {len(oil_sites)} 条烷烃链，请增大尺寸或减少链数。")
    for site in oil_sites[:oil]:
        m.polymer(site, count=chain_len, group="oil")
    m.dt = .00025
    m.cmd(
        "fix channel_ends mobile wall/harmonic xlo 0.0 10 0 2 xhi EDGE 10 0 2",
        "fix drive co2 addforce v_drive_force 0.0 0.0",
        "compute co2_com co2 com",
        "compute oil_com oil com",
        "fix phaselog all ave/time 1 1 ${{output_every}} c_co2_com[1] c_oil_com[1] file displacement.dat",
    )
    integrate(m, mode="langevin")
    m.run()
    m.notes.append("CO2 与水使用截断库仑作用的柔性教学模型；油相为全原子烷烃。")


# ---------------------------------------------------------------------------
# Thermal transport, phase changes and laser processing
# ---------------------------------------------------------------------------

@example(19, "cuzr_melt_crystallize", "CuZr 合金建模及熔化-固溶-结晶过程", THERM,
         "CuZr 合金升温熔化、高温保持，随后冷却并在较低温度保持。",
         [P("hot_temperature", "熔化温度 / K", 2200.0, 100, 6000),
          P("cold_temperature", "冷却终止温度 / K", 300.0, 1, 3000)],
         ["CuZr 合金建模及熔化-固溶-结晶过程", "CuZr合金建模及熔化-固溶-结晶过程", "CuZr 熔化结晶"])
def e19(m):
    bulk(m, "CuZr", (5, 5, 5))
    integrate(m, t1="v_temp", t2="v_hot_temperature")
    m.run()
    stop(m)
    integrate(m, t1="v_hot_temperature")
    m.run(.5)
    stop(m)
    integrate(m, t1="v_hot_temperature", t2="v_cold_temperature")
    m.run()
    stop(m)
    m.cmd("compute rdf all rdf 100",
          "fix rdflog all ave/time 10 10 10 c_rdf[*] file radial.dat mode vector")
    integrate(m, t1="v_cold_temperature")
    m.run(.5)


@example(24, "graphene_nemd", "石墨烯热导率模拟（NEMD 方法）", THERM,
         "石墨烯两端设置冷热区，以非平衡分子动力学建立温度梯度并输出温度剖面。",
         [P("hot_temperature", "热端温度 / K", 400.0, 10, 3000),
          P("cold_temperature", "冷端温度 / K", 200.0, 1, 3000)],
         ["石墨烯热导率模拟", "石墨烯热导率", "石墨烯 NEMD"])
def e24(m):
    if m.p["hot_temperature"] <= m.p["cold_temperature"]:
        raise ValueError("热端温度必须高于冷端温度。")
    ids = graphene_box(m, 20, 4)
    pos = m.xyz()
    lx = m.box[0]
    split_ids(m, "cold", [i for i in ids if pos[i, 0] < lx*.1], fixed=False)
    split_ids(m, "hot", [i for i in ids if lx*.5 <= pos[i, 0] < lx*.6], fixed=False)
    integrate(m)
    m.run(.3)
    stop(m)
    integrate(m, mode="nve")
    seed = int(m.p["seed"])
    m.cmd(
        f"fix hotbath hot langevin v_hot_temperature v_hot_temperature 0.1 {seed+31} tally yes",
        f"fix coldbath cold langevin v_cold_temperature v_cold_temperature 0.1 {seed+47} tally yes",
        "compute slices all chunk/atom bin/1d x lower 2.5 units box",
        "fix thermal all ave/chunk 10 10 10 slices temp file thermal_profile.dat",
        "variable hot_energy equal f_hotbath",
        "variable cold_energy equal f_coldbath",
        "fix heatlog all ave/time 1 1 ${{output_every}} v_hot_energy v_cold_energy file heat_exchange.dat",
    )
    m.run()
    m.notes.append("热导率需在达到稳态后由热流、横截面积和温度梯度计算；短步数不给出可靠热导率。")


@example(34, "moving_laser", "LAMMPS 移动激光加热", THERM,
         "移动高斯热源通过 fix heat 加热 Cu 表面，底部固定。",
         [laser(30), speed(5, "激光移动速度 / (Å/ps)")],
         ["LAMMPS 移动激光加热", "LAMMPS移动激光加热", "移动激光加热"])
def e34(m):
    g = slab(m, "Cu", 8, 5, 3)
    integrate(m, mode="nve")
    add_laser(m, g)
    m.run()


@example(38, "directional_solidification", "LAMMPS 定向凝固模拟", THERM,
         "沿 X 建立移动温度梯度，使 Cu 从一端开始定向冷却凝固。",
         [speed(5, "温度梯度移动速度 / (Å/ps)"),
          P("hot_temperature", "高温端温度 / K", 1800.0, 100, 6000),
          P("cold_temperature", "低温端温度 / K", 500.0, 1, 3000),
          P("gradient_width", "温度过渡宽度 / Å", 6.0, 1, 30)],
         ["LAMMPS 定向凝固模拟", "LAMMPS定向凝固模拟", "定向凝固"])
def e38(m):
    p = m.p
    if p["hot_temperature"] <= p["cold_temperature"]:
        raise ValueError("高温端温度必须高于低温端温度。")
    size = bulk(m, "Cu", (10, 4, 4))
    ids = np.arange(len(m))
    pos = m.xyz()
    split_ids(m, "seed_layer", ids[pos[:, 0] < LATTICE["Cu"]*.5], fixed=True)
    integrate(m, mode="langevin", t1="v_hot_temperature")
    m.run(.3)
    stop(m, langevin=True)
    zones = 8
    stages = 5
    seed = int(p["seed"])
    integrate(m, mode="nve")
    for k in range(zones):
        x0, x1 = size[0]*k/zones, size[0]*(k+1)/zones
        m.cmd(
            f"region zone{k} block {f(x0)} {f(x1)} INF INF INF INF units box",
            f"group zone{k} dynamic mobile region zone{k} every 1",
        )
    m.cmd(
        "compute slices all chunk/atom bin/1d x lower 3.615 units box",
        "fix thermal all ave/chunk 10 10 10 slices temp file directional_profile.dat",
    )
    # Advance the thermal gradient in discrete stages; each zone receives a numeric target.
    for st in range(stages):
        m.cmd(f"variable front equal v_speed*{f(st/stages)}*v_nsteps*dt")
        for k in range(zones):
            xc = size[0]*(k+.5)/zones
            m.cmd(
                f"variable zt{k} equal v_cold_temperature+(v_hot_temperature-v_cold_temperature)/(1+exp(-({f(xc)}-v_front)/v_gradient_width))",
                f"fix bath{k} zone{k} langevin $(v_zt{k}) $(v_zt{k}) 0.1 {seed+101+k+st*zones}",
            )
        m.run(1/stages)
        for k in range(zones):
            m.cmd(f"unfix bath{k}")


@example(40, "sic_laser_ablation", "SiC 激光烧蚀加工", THERM,
         "高能脉冲激光加热 SiC 表面，随后自由演化并统计离开表面的原子。",
         [laser(600), speed(3, "激光移动速度 / (Å/ps)"),
          P("pulse_time", "激光脉冲持续时间 / ps", .2, .001, 100)],
         ["SiC 激光烧蚀加工", "SiC激光烧蚀加工", "SiC 激光烧蚀"])
def e40(m):
    g = slab(m, "SiC", 5, 5, 3, top=50)
    m.dt = .00025
    integrate(m, mode="nve")
    add_laser(m, g, pulse=True)
    m.cmd(f"region vapor block INF INF INF INF {f(g['top']+6)} INF units box")
    m.extra["vapor_region"] = True
    m.run()


# ---------------------------------------------------------------------------
# Serialization, potentials and public integration API
# ---------------------------------------------------------------------------

def resolve(example_id):
    key = ALIASES.get(example_id, example_id)
    if key in CATALOG:
        return key
    if isinstance(example_id, str):
        for eid, item in CATALOG.items():
            if example_id == item["title"] or example_id in item["aliases"]:
                return eid
    raise ValueError("unknown high-order example: " + str(example_id))


def is_example(example_id):
    return isinstance(example_id, str) and (example_id in CATALOG or example_id in ALIASES)


def parameters(example_id, overrides=None):
    eid = resolve(example_id)
    fields = {p["key"]: p for p in CATALOG[eid]["fields"]}
    values = {k: p["default"] for k, p in fields.items()}
    for k, v in (overrides or {}).items():
        if k not in fields:
            raise ValueError(f"{eid}: 未知参数 {k}")
        values[k] = v
    for k, p in fields.items():
        v = values[k]
        if p["kind"] in ("int", "float"):
            if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
                raise ValueError(f"{eid}.{k}: 需要有限数值")
            if not p["min"] <= v <= p["max"]:
                raise ValueError(f"{eid}.{k}: 允许范围 [{p['min']}, {p['max']}]，实际 {v}")
            if p["kind"] == "int":
                if int(v) != v:
                    raise ValueError(f"{eid}.{k}: 必须为整数")
                values[k] = int(v)
        elif v not in (p["choices"] or []):
            raise ValueError(f"{eid}.{k}: 不支持的值 {v}")
    return values


def find_cu_potential():
    base = Path(__file__).resolve().parent
    candidates = []
    env = os.environ.get("LAMMPS_POTENTIAL")
    if env:
        candidates.extend(Path(p) / "Cu_u3.eam" for p in env.split(os.pathsep) if p)
    for root in (base / "lammps-runtime", base.parent / "lammps-runtime",
                 Path(sys.prefix), Path(sys.prefix) / "lammps-runtime"):
        candidates += [
            root / "lammps/share/lammps/potentials/Cu_u3.eam",
            root / "lammps/share/lammps/bench/Cu_u3.eam",
            root / "share/lammps/potentials/Cu_u3.eam",
            root / "Lib/site-packages/lammps/share/lammps/potentials/Cu_u3.eam",
        ]
    try:
        import importlib.util
        spec = importlib.util.find_spec("lammps")
        if spec and spec.submodule_search_locations:
            for location in spec.submodule_search_locations:
                candidates.append(Path(location) / "share/lammps/potentials/Cu_u3.eam")
    except (ImportError, ValueError, ModuleNotFoundError):
        pass
    return next((p for p in candidates if p.is_file()), None)


def solid_params(element):
    # D0 (eV), alpha (1/Angstrom), equilibrium distance (Angstrom).
    table = {
        "Cu": (.35, 1.40, 2.556), "Fe": (.40, 1.40, 2.482),
        "Al": (.28, 1.30, 2.864), "Ni": (.40, 1.45, 2.489),
        "Cr": (.38, 1.40, 2.53), "Co": (.40, 1.45, 2.53),
        "Zr": (.45, 1.25, 3.05), "Si": (1.20, 1.50, 2.352),
        "C": (1.80, 1.80, 1.544),
    }
    return table.get(element, (.35, 1.4, 2.55))


def lj_params(element, role):
    if role == "water":
        return (.0067, 3.166) if element == "O" else (0.0, 1.0)
    if role == "co2":
        return (.0024, 2.80) if element == "C" else (.0068, 3.05)
    if role == "network":
        return (.0028, 3.40)
    if role == "polymer":
        return (.0030, 3.50) if element == "C" else (.0010, 2.50)
    if role == "fluid":
        return (.0104, 3.405)
    return (.08, solid_params(element)[2] / (2 ** (1/6)))


def pair_potential(m, types):
    p = m.p
    pure_cu = all(e == "Cu" and role == "solid" for e, _, role in types)
    source = find_cu_potential()
    choice = p["potential"]
    if choice == "eam" and not pure_cu:
        raise ValueError("Cu_u3.eam 仅适用于纯 Cu 体系。")
    if choice == "eam" and source is None:
        raise ValueError("未找到 Cu_u3.eam；请安装 LAMMPS 势函数或选择 teaching。")
    if pure_cu and choice != "teaching" and source is not None:
        return ["# Potential: Cu EAM (Cu_u3.eam)", "pair_style eam",
                "pair_coeff * * Cu_u3.eam"], "eam", source

    charged = any(abs(q) > 1e-12 for q in m.charges)
    lj_style = "lj/cut/coul/cut" if charged else "lj/cut"
    if charged:
        lines = ["# Potential: generic teaching Morse + Lennard-Jones + truncated Coulomb",
                 "pair_style hybrid morse 6.0 lj/cut/coul/cut 6.0 8.0"]
    else:
        lines = ["# Potential: generic teaching Morse + Lennard-Jones; not a validated research force field",
                 "pair_style hybrid morse 6.0 lj/cut 6.0"]
    for i, (e1, _, r1) in enumerate(types, 1):
        for j in range(i, len(types)+1):
            e2, _, r2 = types[j-1]
            g1, g2 = types[i-1][1], types[j-1][1]
            tool_groups = {"tool"}
            tool_contact = (g1 in tool_groups) != (g2 in tool_groups)
            if tool_contact:
                lines.append(f"pair_coeff {i} {j} {lj_style} 0.08 2.8")
            elif r1 == "solid" and r2 == "solid" and e1 in ("Si", "C") and e2 in ("Si", "C"):
                def covalent_kind(group):
                    els = {m.elements[k] for k in m.idx(group)}
                    if {"Si", "C"} <= els:
                        return "SiC"
                    return "Si" if "Si" in els else "C"
                k1, k2 = covalent_kind(g1), covalent_kind(g2)
                if k1 != k2:
                    lines.append(f"pair_coeff {i} {j} {lj_style} 0.08 2.8")
                else:
                    bond = {"SiC": 1.8879, "Si": 2.352, "C": 1.5445}[k1]
                    second = bond * math.sqrt(8.0/3.0)
                    cutoff = (bond + second) / 2
                    bonded = k1 != "SiC" or e1 != e2
                    depth = {"SiC": 1.4, "Si": 1.2, "C": 1.8}[k1] if bonded else 0.0
                    lines.append(f"pair_coeff {i} {j} morse {f(depth)} 1.8 {f(bond)} {f(cutoff)}")
            elif r1 == "solid" and r2 == "solid":
                d1, a1, x1 = solid_params(e1)
                d2, a2, x2 = solid_params(e2)
                depth = math.sqrt(d1*d2)
                if e1 != e2 and "adhesion" in p:
                    depth = float(p["adhesion"])
                equilibrium = (x1+x2)/2
                lines.append(f"pair_coeff {i} {j} morse {f(depth)} {f((a1+a2)/2)} {f(equilibrium)} {f(1.35*equilibrium)}")
            else:
                ep1, s1 = lj_params(e1, r1)
                ep2, s2 = lj_params(e2, r2)
                eps = math.sqrt(ep1*ep2)
                sig = (s1+s2)/2
                if (r1 == "solid") != (r2 == "solid"):
                    fluid_role = r2 if r1 == "solid" else r1
                    fluid_el = e2 if r1 == "solid" else e1
                    if fluid_role == "water" and fluid_el == "H":
                        eps = 0.0
                    elif "adhesion" in p:
                        eps = float(p["adhesion"])
                    else:
                        eps = .025
                    sig = 2.9 if fluid_role in ("water", "co2", "polymer", "network") else 3.0
                lines.append(f"pair_coeff {i} {j} {lj_style} {f(eps)} {f(sig)}")
    used = {line.split()[3] for line in lines if line.startswith("pair_coeff ")}
    if used == {"morse"}:
        lines = [line.replace(" morse ", " ") if line.startswith("pair_coeff ") else line for line in lines]
        lines = ["pair_style morse 6.0" if line.startswith("pair_style ") else line for line in lines]
    elif used == {lj_style}:
        lines = [line.replace(" " + lj_style + " ", " ") if line.startswith("pair_coeff ") else line for line in lines]
        style = "lj/cut/coul/cut 6.0 8.0" if charged else "lj/cut 6.0"
        lines = ["pair_style " + style if line.startswith("pair_style ") else line for line in lines]
    lines.append("pair_modify shift yes")
    return lines, "teaching", None


def native_fluid_commands(m, types):
    info = m.extra.get("native_fluid")
    if not info:
        return []
    fluid_type = next(i for i, t in enumerate(types, 1) if t[1] == "fluid")
    sp = info["spacing"]
    lines = [
        "# Rebuild the fluid inside LAMMPS from lattice and region commands.",
        "delete_atoms group fluid compress no",
        f"lattice sc {f(sp)} origin 0.5 0.5 {f((info['zlo']/sp) % 1)}",
        f"region fluid_channel block 0 {f(info['lx']-sp*.25-1e-6)} 0 {f(info['ly']-sp*.25-1e-6)} {f(info['zlo']-1e-6)} {f(info['zhi']+1e-6)} units box",
    ]
    for k, (cx, cy) in enumerate(info["pillars"]):
        lines.append(f"region pillar{k} cylinder z {f(cx)} {f(cy)} {f(info['radius'])} INF INF side out units box")
    pillars = " ".join(f"pillar{k}" for k in range(len(info["pillars"])))
    lines += [
        f"region fluid_available intersect {1+len(info['pillars'])} fluid_channel {pillars}",
        f"create_atoms {fluid_type} region fluid_available",
        "lattice sc 1.0",
        f"group fluid type {fluid_type}",
    ]
    return lines


def normalize_script(script, m):
    """Adapt constant parameters to commands that require immediate numeric values."""
    import re

    def replace_minmax(text):
        pattern = re.compile(r"(?<![\w.])(min|max)\(")
        while True:
            match = pattern.search(text)
            if not match:
                return text
            start = match.end()
            depth = 1
            comma = None
            end = None
            for i in range(start, len(text)):
                ch = text[i]
                if ch == "(":
                    depth += 1
                elif ch == ")":
                    depth -= 1
                    if depth == 0:
                        end = i
                        break
                elif ch == "," and depth == 1:
                    comma = i
            if end is None or comma is None:
                raise ValueError("无法解析 LAMMPS 表达式：" + text)
            a, b = text[start:comma], text[comma+1:end]
            op = "<" if match.group(1) == "min" else ">"
            replacement = f"ternary(({a}){op}({b}),({a}),({b}))"
            text = text[:match.start()] + replacement + text[end+1:]

    constants = {"temp", "nsteps"} | {
        p["key"] for p in CATALOG[m.extra["example_id"]]["fields"]
        if p["kind"] in ("int", "float")
    }
    output = []
    for line in script.splitlines():
        if line.startswith("#") or not line.strip():
            output.append(line)
            continue
        line = replace_minmax(line)
        tokens = line.split()
        if line.strip() == "clear":
            output.extend([line, "variable phase_start equal 0"])
            continue
        if line.strip() == "reset_timestep 0":
            output.append("variable phase_start equal $(step)")
            continue
        if tokens[0] == "variable" and len(tokens) > 3 and tokens[2] in ("equal", "atom"):
            line = re.sub(r"(?<![\w.$])step(?![\w])", "(step-v_phase_start)", line)
        if tokens[0] == "fix" and len(tokens) > 3:
            style = tokens[3]
            if style in ("nvt", "langevin", "move", "gravity", "addforce", "indent", "deform", "efield"):
                for i in range(4, len(tokens)):
                    tok = tokens[i]
                    match = re.fullmatch(r"(-?)v_(\w+)", tok)
                    if match and (match.group(2) in constants or match.group(1)):
                        tokens[i] = "$(" + tok + ")"
                line = " ".join(tokens)
        if re.search(r"\bave/chunk 10 10 10\b", line):
            line = line.replace("ave/chunk 10 10 10", "ave/chunk 1 10 10")
        if re.search(r"\bave/time 10 10 10\b", line):
            line = line.replace("ave/time 10 10 10", "ave/time 1 10 10")
        output.append(line)
    return "\n".join(output) + "\n"


def serialize(eid, m):
    m.extra["example_id"] = eid
    if not len(m):
        raise ValueError("生成的结构没有原子。")
    pos = np.asarray(m.pos, dtype=float)
    if not np.isfinite(pos).all() or np.any(m.box <= 0):
        raise ValueError("结构坐标或模拟盒无效。")
    periodic = tuple(b == "p" for b in m.boundary.split())
    for k in range(3):
        if periodic[k]:
            pos[:, k] %= m.box[k]
            pos[pos[:, k] >= m.box[k], k] = 0.0
    if np.any(pos < -1e-7) or np.any(pos > m.box + 1e-7):
        raise ValueError(f"{eid}: 原子超出模拟盒：min={pos.min(axis=0)}, max={pos.max(axis=0)}, box={m.box}")
    m.pos = [q.copy() for q in pos]

    types = []
    atom_types = []
    lookup = {}
    for e, g, role in zip(m.elements, m.groups, m.roles):
        key = (e, g, role)
        if key not in lookup:
            lookup[key] = len(types)+1
            types.append(key)
        atom_types.append(lookup[key])

    molecular = bool(m.bonds or m.angles or any(abs(q) > 0 for q in m.charges))
    atom_style = "full" if molecular else "atomic"
    bond_types, angle_types = [], []
    bond_lookup, angle_lookup = {}, {}
    bonds, angles = [], []
    for i, j, k, r in m.bonds:
        key = (round(float(k), 4), round(float(r), 2))
        if key not in bond_lookup:
            bond_lookup[key] = len(bond_types)+1
            bond_types.append(key)
        bonds.append((bond_lookup[key], i+1, j+1))
    for i, j, k, force, theta in m.angles:
        key = (round(float(force), 4), round(float(theta), 3))
        if key not in angle_lookup:
            angle_lookup[key] = len(angle_types)+1
            angle_types.append(key)
        angles.append((angle_lookup[key], i+1, j+1, k+1))

    data = [f"ASC original high-order example {eid}", "", f"{len(m)} atoms"]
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

    xyz = [str(len(m)),
           'Lattice="' + " ".join(f(v) for v in [m.box[0], 0, 0, 0, m.box[1], 0, 0, 0, m.box[2]])
           + '" Properties=species:S:1:pos:R:3 pbc="' + " ".join("T" if b else "F" for b in periodic) + '"']
    xyz += [f"{e} {q[0]:.8f} {q[1]:.8f} {q[2]:.8f}" for e, q in zip(m.elements, pos)]

    item = CATALOG[eid]
    p = m.p
    pairs, potential, source = pair_potential(m, types)
    data_name = f"{eid}.lmp"
    lines = [
        f"# ASC original example: {eid}",
        f"# Family: {item['builder'].__module__}; builder: {item['builder'].__name__}",
        "# Units: metal (Angstrom, ps, eV, K). Run from this project directory.",
        "# Teaching model; increase run length and validate potentials before research use.",
        "clear",
        "units metal",
        f"boundary {m.boundary}",
        f"atom_style {atom_style}",
    ]
    if molecular:
        lines += ["bond_style harmonic", "angle_style harmonic",
                  "special_bonds lj 0.0 0.0 0.0 coul 0.0 0.0 0.0"]
    lines += ["", "# Adjustable parameters"]
    lines.append(f"variable nsteps equal {int(p['steps'])}")
    lines.append(f"variable temp equal {f(p['temperature'])}")
    for field in item["fields"]:
        k = field["key"]
        if k not in ("steps", "temperature", "size_scale", "seed", "potential") and field["kind"] in ("int", "float"):
            lines.append(f"variable {k} equal {f(p[k])}")
    output_every = max(1, min(20, int(p["steps"]) // 5))
    lines += [f"variable output_every equal {output_every}", "",
              f"read_data {data_name}", ""]
    lines += pairs
    if molecular:
        for i, (k, r) in enumerate(bond_types, 1):
            lines.append(f"bond_coeff {i} {f(k)} {f(r)}")
        for i, (k, theta) in enumerate(angle_types, 1):
            lines.append(f"angle_coeff {i} {f(k)} {f(theta)}")
    lines += ["", "neighbor 2.0 bin", "neigh_modify every 1 delay 0 check yes", ""]

    groups = list(dict.fromkeys(m.groups))
    for g in groups:
        ts = [str(i) for i, t in enumerate(types, 1) if t[1] == g]
        lines.append(f"group {g} type " + " ".join(ts))
    lines += native_fluid_commands(m, types)

    constrained = set(m.fixed) | set(m.moving)
    mobile = [g for g in groups if g not in constrained]
    if not mobile:
        raise ValueError(f"{eid}: 没有可运动原子。")
    mobile_types = [str(i) for i, t in enumerate(types, 1) if t[1] in mobile]
    lines.append("group mobile type " + " ".join(mobile_types))
    lines += [
        f"timestep {f(m.dt)}",
        f"velocity all set 0.0 0.0 0.0",
        f"velocity mobile create $(v_temp) {int(p['seed'])} mom yes rot no dist gaussian" + (" loop geom" if m.extra.get("native_fluid") else ""),
    ]
    for g, vel in m.initial_velocity.items():
        if g == "projectile":
            lines.append(f"velocity {g} set " + " ".join(f(v) for v in vel) + " units box")
        else:
            lines.append(f"velocity {g} set " + " ".join(f(v) for v in vel) + " sum yes units box")
    for g in m.fixed:
        if g in groups:
            lines.append(f"fix freeze_{g} {g} setforce 0.0 0.0 0.0")

    # Enclose finite directions with distant reflecting boundaries.
    walls = []
    for k, axis in enumerate("xyz"):
        if not periodic[k]:
            walls += [f"{axis}lo EDGE", f"{axis}hi EDGE"]
    if walls:
        lines.append("fix enclosure mobile wall/reflect " + " ".join(walls))

    thermal_group = "mobile"
    if "projectile" in groups:
        lines.append("group thermal subtract mobile projectile")
        thermal_group = "thermal"
    lines += [
        f"compute mobile_temp {thermal_group} temp",
        f"thermo {output_every}",
        "thermo_style custom step atoms temp pe ke etotal press",
        "thermo_modify temp mobile_temp lost error flush yes",
        f"dump trajectory all custom {output_every} {eid}.lammpstrj id type element x y z vx vy vz",
        "dump_modify trajectory element " + " ".join(t[0] for t in types) + " sort id",
        "",
    ]
    commands = list(m.commands)
    if m.extra.get("vapor_region"):
        target = "water" if "water" in groups else "work"
        extra = [
            f"group vapor dynamic {target} region vapor every 1",
            "variable vapor_count equal count(vapor)",
            f"fix vaporlog all ave/time 1 1 {output_every} v_vapor_count file vapor.dat",
        ]
        at = next(i for i, c in enumerate(commands) if c.startswith("run "))
        commands[at:at] = extra
    lines += commands
    lines += ["", f"write_data {eid}_final.lmp", ""]
    script = "\n".join(lines)
    # LAMMPS immediate substitutions of output intervals are resolved here.
    script = script.replace("${{output_every}}", str(output_every))
    script = script.replace("${output_every}", str(output_every))
    script = normalize_script(script, m)
    # Changing thermo_style resets thermo_modify options.
    script = chr(10).join(
        line + (chr(10) + "thermo_modify temp mobile_temp lost error flush yes"
                if line.startswith("thermo_style ") else "")
        for line in script.splitlines()
    ) + chr(10)
    return chr(10).join(data) + chr(10), chr(10).join(xyz) + chr(10), script, types, potential, source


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
        (project / files[key]).write_text(text, encoding="utf-8", newline="\n")
    if source is not None:
        shutil.copy2(source, project / "Cu_u3.eam")
        files["potential"] = "Cu_u3.eam"
    periodic = tuple(b == "p" for b in m.boundary.split())
    item = CATALOG[eid]
    metadata = dict(
        id=eid, title=item["title"], family=item["family"], source_numbers=item["numbers"],
        aliases=item["aliases"], original=True, parameters=p, atom_count=len(m),
        composition=dict(Counter(m.elements)), groups=dict(Counter(m.groups)),
        box_A=m.box.tolist(), boundary=m.boundary,
        atom_style="full" if (m.bonds or m.angles or any(m.charges)) else "atomic",
        types=[dict(type=i, element=t[0], group=t[1], role=t[2]) for i, t in enumerate(types, 1)],
        bonds=len(m.bonds), angles=len(m.angles), potential=potential,
        potential_description="Cu_u3.eam" if potential == "eam" else "Generic teaching Morse/LJ",
        timestep_ps=m.dt, minimum_distance_A=min_distance(m.pos, m.box, periodic),
        files=files, notes=m.notes, details=m.extra,
    )
    (project / files["metadata"]).write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
    return metadata


def report(metadata, project):
    project = Path(project)
    files = metadata["files"]
    return dict(success=True, built=True, model=metadata["id"], route="high_order",
                preferred_engine="NumPy/LAMMPS", atom_count=metadata["atom_count"],
                final_structure=str(project / files["data"]),
                lammps_input=str(project / files["input"]), files=files)


def run_plan(plan, project):
    eid = resolve(plan["route"])
    overrides = {}
    for key, values in (plan.get("steps") or {}).items():
        if key == "high_order_build":
            overrides.update(values or {})
    metadata = build(eid, project, overrides)
    result = report(metadata, project)
    (Path(project) / "cli-execution.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return result


def register(models, stage, field, model):
    existing = {m["id"] for m in models}
    for eid, item in CATALOG.items():
        if eid in existing:
            raise ValueError("重复的高阶示例 ID：" + eid)
        fields = [field(p["key"], p["label"], p["default"], p["kind"],
                        p["min"], p["max"], p["choices"]) for p in item["fields"]]
        summary = item["description"] + " 检索别名：" + "；".join(item["aliases"])
        model(eid, item["title"], CATEGORY, summary,
              [stage("high_order_build", "构建高阶分子动力学示例", item["description"], fields)],
              CAUTION)
        models[-1].update(preferred_engine="NumPy/LAMMPS", recipe_engine="NumPy",
                          execution_mode="high_order", family=item["family"],
                          aliases=list(item["aliases"]), source_numbers=list(item["numbers"]))


def exact_matches(query):
    if not isinstance(query, str):
        return []
    q = query.strip().casefold()
    compact = "".join(q.split())
    found = []
    for eid, item in CATALOG.items():
        names = [eid, item["title"]] + item["aliases"]
        if any(compact == "".join(n.casefold().split()) for n in names):
            found.append(eid)
    for alias, eid in ALIASES.items():
        if compact == "".join(alias.casefold().split()) and eid not in found:
            found.append(eid)
    return found


def relevant_to_query(query):
    """Keep advanced process examples out of unrelated basic-geometry searches."""
    if exact_matches(query):
        return True
    q = "".join(str(query).casefold().split())
    keywords = (
        "高阶", "编织", "自由落体", "回弹", "切削", "磨削", "粉末压制", "轧制",
        "三点弯曲", "冲击", "激光", "压痕", "摩擦", "辐照", "轰击", "卷曲",
        "结晶", "焊接", "润湿", "蒸发", "pullout", "pull-out", "拉拔", "剥离",
        "热导", "流体", "电场", "扭转", "驱油", "凝固", "烧蚀", "粗糙界面",
        "高熵", "cuzr", "ho_",
    )
    return any(k in q for k in keywords)


def search(query="", limit=100):
    if not query or not query.strip():
        return list(CATALOG.values())
    exact = exact_matches(query)
    q = "".join(query.casefold().split())
    result = list(exact)
    for eid, item in CATALOG.items():
        blob = "".join(" ".join([eid, item["title"], item["family"], item["description"]] + item["aliases"]).casefold().split())
        if eid not in result and q in blob:
            result.append(eid)
    return [CATALOG[eid] for eid in result[:limit]]


def parse_overrides(values):
    result = {}
    for value in values or []:
        if "=" not in value:
            raise ValueError("参数格式应为 key=value：" + str(value))
        k, v = value.split("=", 1)
        k, v = k.strip(), v.strip()
        try:
            parsed = json.loads(v)
        except json.JSONDecodeError:
            parsed = v
        result[k] = parsed
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description="Build original ASC high-order LAMMPS examples")
    parser.add_argument("example", nargs="?")
    parser.add_argument("-o", "--output-dir", default=".")
    parser.add_argument("--set", dest="settings", action="append", default=[])
    parser.add_argument("--params-file")
    parser.add_argument("--list", action="store_true")
    args = parser.parse_args(argv)
    if args.list:
        for eid, item in CATALOG.items():
            print(eid, item["title"])
        return 0
    if not args.example:
        parser.error("example is required")
    overrides = {}
    if args.params_file:
        overrides.update(json.loads(Path(args.params_file).read_text(encoding="utf-8")))
    overrides.update(parse_overrides(args.settings))
    metadata = build(args.example, args.output_dir, overrides)
    print(json.dumps(report(metadata, args.output_dir), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
