"""Reusable OVITO post-processing for ASC classic examples.

Usage: python analyze_ovito.py [directory]
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np
from ovito.io import import_file, export_file
from ovito.modifiers import (CalculateDisplacementsModifier, ColorCodingModifier,
                             CoordinationAnalysisModifier, CreateBondsModifier)
from ovito.pipeline import Pipeline, StaticSource
from ovito.data import DataCollection, Particles, SimulationCell


def save_csv(path, header, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def ordered(data):
    ids = np.asarray(data.particles["Particle Identifier"])
    return np.argsort(ids)


def plot_map(path, x, y, values, title, label, vectors=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(6.4, 5.0), dpi=120)
    sc = ax.scatter(x, y, c=values, s=24, cmap="viridis")
    if vectors is not None:
        step = max(1, len(x) // 120)
        ax.quiver(x[::step], y[::step], vectors[::step, 0], vectors[::step, 1],
                  angles="xy", scale_units="xy", scale=.08, width=.003, color="black", alpha=.6)
    fig.colorbar(sc, ax=ax, label=label)
    ax.set(xlabel="X (angstrom)", ylabel="Y (angstrom)", title=title, aspect="equal")
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def line_plot(path, series, title, xlabel, ylabel):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(6.4, 4.6), dpi=120)
    for label, x, y in series:
        ax.plot(x, y, label=label, linewidth=1.3)
    ax.set(xlabel=xlabel, ylabel=ylabel, title=title)
    if len(series) <= 8:
        ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def load(out):
    traj = out / "trajectory.lammpstrj"
    if traj.is_file():
        pipeline = import_file(str(traj), sort_particles=True)
    else:
        pipeline = import_file(str(out / "initial.xyz"))
    return pipeline


def unwrapped(data):
    p = data.particles
    if "Position" in p and "Unwrapped Position" in p:
        return np.asarray(p["Unwrapped Position"], float)
    return np.asarray(p.positions, float)


def read_unwrapped(path):
    """Read xu/yu/zu columns written by ASC; retain atom-id ordering."""
    frames = []
    if not path.is_file():
        return frames
    lines = path.read_text(encoding="utf-8").splitlines()
    i = 0
    while i < len(lines):
        if lines[i].startswith("ITEM: TIMESTEP"):
            step = int(lines[i+1])
            n = int(lines[i+3])
            j = i + 4
            while not lines[j].startswith("ITEM: ATOMS"):
                j += 1
            cols = lines[j].split()[2:]
            rows = [lines[j+1+k].split() for k in range(n)]
            rows.sort(key=lambda r: int(r[cols.index("id")]))
            frame = {"step": step}
            for c in cols:
                if c == "element":
                    frame[c] = [r[cols.index(c)] for r in rows]
                else:
                    frame[c] = np.array([float(r[cols.index(c)]) for r in rows])
            frames.append(frame)
            i = j + 1 + n
        else:
            i += 1
    return frames


def render_structure(out, pipeline, frame=-1):
    from ovito.vis import Viewport, TachyonRenderer
    idx = pipeline.source.num_frames - 1 if frame < 0 else frame
    data = pipeline.compute(idx)
    static = Pipeline(source=StaticSource(data=data))
    colors = {"Cu": (.85, .45, .25), "Ni": (.25, .55, .85), "C": (.3, .3, .3)}
    with open(out / "atoms.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    lookup = {int(r["id"]): r["element"] for r in rows}
    if "Particle Identifier" in data.particles:
        ids = np.asarray(data.particles["Particle Identifier"])
    else:
        ids = np.arange(1, data.particles.count + 1)
    col = np.array([colors.get(lookup.get(int(i), ""), (.6, .6, .6)) for i in ids])
    def colorize(frame, data):
        data.particles_.create_property("Color", data=col)
        data.particles_.create_property("Radius", data=np.full(len(ids), 1.0))
    static.modifiers.append(colorize)
    pos = np.asarray(data.positions if hasattr(data, "positions") else data.particles.positions)
    center = (pos.min(0) + pos.max(0)) / 2
    size = max(float(np.ptp(pos, axis=0).max()), 1.0)
    vp = Viewport(type=Viewport.Type.Ortho, camera_dir=(-1, -1, -.6))
    direction = np.array([-1., -1., -.6])
    direction /= np.linalg.norm(direction)
    vp.camera_pos = tuple(center - direction * size * 3)
    vp.fov = size * .85
    try:
        vp.render_image(filename=str(out / "ovito_render.png"), size=(640, 480),
                        background=(1, 1, 1), renderer=TachyonRenderer())
        return "ovito_render.png"
    finally:
        pass


def analyze(out):
    out = Path(out)
    meta = json.loads((out / "analysis.json").read_text(encoding="utf-8"))
    kind = meta["kind"]
    pipeline = load(out)
    frames = read_unwrapped(out / "trajectory.lammpstrj")
    last = pipeline.compute(pipeline.source.num_frames - 1)
    first = pipeline.compute(0)
    order = ordered(last) if "Particle Identifier" in last.particles else np.arange(last.particles.count)
    pos = np.asarray(last.particles.positions)[order]
    ids = (np.asarray(last.particles["Particle Identifier"])[order] if "Particle Identifier" in last.particles
           else np.arange(1, len(pos)+1))
    report = dict(engine="OVITO", frames=int(pipeline.source.num_frames), atoms=int(len(pos)), kind=kind)

    if frames:
        track = np.stack([np.column_stack([f["xu"], f["yu"], f["zu"]]) for f in frames])
        steps = [f["step"] for f in frames]
    else:
        track = pos[None, :, :]
        steps = [0]

    if kind in ("ovito_stress", "ovito_origin"):
        if not frames:
            raise ValueError("缺少 LAMMPS 应力轨迹")
        f = frames[-1]
        cols = [f"c_atomic_stress[{i}]" for i in range(1, 7)]
        stress = np.column_stack([f[c] for c in cols])
        # LAMMPS stress/atom is stress * volume in bar*angstrom^3.
        atomic_volume = float(np.prod(meta["box"])) / len(pos)
        gpa = -stress / atomic_volume * 1.0e-4
        xx, yy, zz, xy, xz, yz = gpa.T
        vm = np.sqrt(.5 * ((xx-yy)**2 + (yy-zz)**2 + (zz-xx)**2) + 3*(xy**2+xz**2+yz**2))
        save_csv(out / "stress.csv",
                 ["id", "x", "y", "z", "sxx_GPa", "syy_GPa", "szz_GPa", "sxy_GPa", "sxz_GPa", "syz_GPa", "von_mises_GPa"],
                 ([int(i), *p, *g, float(v)] for i, p, g, v in zip(ids, pos, gpa, vm)))
        plot_map(out / "stress_map.png", pos[:, 0], pos[:, 1], vm, "Atomic von Mises stress", "GPa")
        report.update(mean_von_mises_GPa=float(vm.mean()), max_von_mises_GPa=float(vm.max()),
                      stress_definition="LAMMPS virial stress divided by average atomic volume; tensile positive")
        if kind == "ovito_origin":
            nx = ny = 6
            box = np.asarray(last.cell)[:, :3]
            lengths = np.diag(box)
            origin = np.asarray(last.cell)[:, 3]
            ix = np.clip(((pos[:, 0]-origin[0]) / lengths[0] * nx).astype(int), 0, nx-1)
            iy = np.clip(((pos[:, 1]-origin[1]) / lengths[1] * ny).astype(int), 0, ny-1)
            sums = np.zeros((ny, nx))
            counts = np.zeros((ny, nx), int)
            np.add.at(sums, (iy, ix), vm)
            np.add.at(counts, (iy, ix), 1)
            grid = np.divide(sums, counts, out=np.zeros_like(sums), where=counts > 0)
            xs = origin[0] + (np.arange(nx)+.5)*lengths[0]/nx
            ys = origin[1] + (np.arange(ny)+.5)*lengths[1]/ny
            save_csv(out / "origin_xyz.csv", ["X_A", "Y_A", "von_mises_GPa", "atom_count"],
                     ([float(xs[i]), float(ys[j]), float(grid[j, i]), int(counts[j, i])]
                      for j in range(ny) for i in range(nx)))
            save_csv(out / "origin_matrix.csv", ["Y_A\\X_A"] + [float(x) for x in xs],
                     ([float(ys[j])] + [float(v) for v in grid[j]] for j in range(ny)))
            report["grid"] = [nx, ny]

    elif kind == "ovito_displacement":
        # Use unwrapped coordinates so periodic crossings do not create false jumps.
        delta = track[-1] - track[0]
        modifier = CalculateDisplacementsModifier(reference_frame=0, minimum_image_convention=False,
                                                  affine_mapping=CalculateDisplacementsModifier.AffineMapping.Off)
        pipeline.modifiers.append(modifier)
        d = pipeline.compute(pipeline.source.num_frames-1)
        # OVITO displacement uses stored positions; export the unwrapped result below.
        magnitude = np.linalg.norm(delta, axis=1)
        save_csv(out / "displacement.csv", ["id", "x", "y", "z", "dx", "dy", "dz", "magnitude_A"],
                 ([int(i), *p, *v, float(m)] for i, p, v, m in zip(ids, pos, delta, magnitude)))
        data = DataCollection()
        data.cell = d.cell
        data.create_particles(count=len(pos))
        data.particles_.create_property("Particle Identifier", data=ids)
        data.particles_.create_property("Position", data=pos)
        data.particles_.create_property("Displacement", data=delta)
        data.particles_.create_property("Displacement Magnitude", data=magnitude)
        export_file(data, str(out / "displacement.xyz"), "xyz",
                    columns=["Particle Identifier", "Position.X", "Position.Y", "Position.Z",
                             "Displacement.X", "Displacement.Y", "Displacement.Z", "Displacement Magnitude"])
        plot_map(out / "displacement_map.png", pos[:, 0], pos[:, 1], magnitude,
                 "Displacement and vectors", "angstrom", vectors=delta)
        report.update(mean_displacement_A=float(magnitude.mean()), max_displacement_A=float(magnitude.max()))

    elif kind == "ovito_tracks":
        selected = np.linspace(0, track.shape[1]-1, min(12, track.shape[1]), dtype=int)
        rows = []
        for j in selected:
            for t in range(len(track)):
                rows.append([int(ids[j]), int(steps[t]), *track[t, j]])
        save_csv(out / "tracks.csv", ["id", "step", "xu", "yu", "zu"], rows)
        line_plot(out / "tracks.png",
                  [(str(int(ids[j])), track[:, j, 0]-track[0, j, 0], track[:, j, 1]-track[0, j, 1]) for j in selected],
                  "Atomic trajectories", "dX (angstrom)", "dY (angstrom)")
        report["tracked_atoms"] = [int(ids[j]) for j in selected]

    elif kind == "ovito_rdf":
        pipeline.modifiers.append(CoordinationAnalysisModifier(cutoff=6.0, number_of_bins=100))
        curves = []
        for t in range(pipeline.source.num_frames):
            d = pipeline.compute(t)
            table = d.tables["coordination-rdf"]
            curves.append(np.asarray(table.xy()[:, 1]))
            radius = np.asarray(table.xy()[:, 0])
        curves = np.asarray(curves)
        avg = curves.mean(0)
        save_csv(out / "ovito_rdf.csv", ["r_A"] + [f"frame_{t}" for t in range(len(curves))] + ["average"],
                 ([float(radius[i]), *curves[:, i].tolist(), float(avg[i])] for i in range(len(radius))))
        line_plot(out / "ovito_rdf.png", [("average", radius, avg)], "Radial distribution function", "r (angstrom)", "g(r)")
        report["peak_r_A"] = float(radius[int(np.argmax(avg))])

    elif kind == "capsule_core_shell":
        try:
            report["render"] = render_structure(out, pipeline, 0)
        except Exception as ex:
            # Headless systems may lack a rendering backend; retain a projection and report why.
            import matplotlib
            matplotlib.use("Agg")
            import matplotlib.pyplot as plt
            with open(out / "atoms.csv", encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
            fig, ax = plt.subplots(figsize=(5, 5), dpi=120)
            for element, color in [("Cu", "#d97340"), ("Ni", "#408cd9")]:
                pts = np.array([[float(r["x"]), float(r["z"])] for r in rows if r["element"] == element])
                ax.scatter(pts[:, 0], pts[:, 1], s=8, c=color, label=element)
            ax.set_aspect("equal")
            ax.legend()
            fig.savefig(out / "ovito_render.png")
            plt.close(fig)
            report["render"] = "ovito_render.png"
            report["render_fallback"] = str(ex)
        pipeline.modifiers.append(CoordinationAnalysisModifier(cutoff=3.2))
        d = pipeline.compute(0)
        coord = np.asarray(d.particles["Coordination"])
        save_csv(out / "coordination.csv", ["id", "coordination"],
                 ([i+1, int(v)] for i, v in enumerate(coord)))
    else:
        raise ValueError("未知分析类型：" + kind)

    (out / "ovito_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report


if __name__ == "__main__":
    directory = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
    print(json.dumps(analyze(directory), ensure_ascii=False))
