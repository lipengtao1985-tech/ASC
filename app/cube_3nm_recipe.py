"""Build and verify the static Cu–TiB2 cube from the recorded Atomsk CFG."""
import json
import subprocess
from itertools import dropwhile
from math import ceil, isfinite, sqrt

import numpy as np
from scipy.spatial import cKDTree

COMMAND = '从零构建3纳米立方TiB₂颗粒含刃型位错Cu静态模型'
LEGACY_COMMAND = '构建3纳米立方TiB₂颗粒含刃型位错Cu静态模型'
OPERATION = 'cu_tib2_cube_3nm'


PARAMETER_COMMAND = '从零构建可调参数Cu–TiB₂立方静态模型'
DEFAULTS = dict(cu_a=3.615, repeat_x=69, repeat_y=138, repeat_z=30,
                core_y=95, core_z=93, poisson=0.34, tib2_a=3.03, tib2_c=3.23,
                edge=30, offset_y=160.5, clearance=2)
BOUNDS = dict(cu_a=(3.4,3.9), repeat_x=(1,150), repeat_y=(1,250), repeat_z=(1,100),
              core_y=(0,650), core_z=(0,650), poisson=(0.01,0.49),
              tib2_a=(2.8,3.3), tib2_c=(3,3.5), edge=(5,60),
              offset_y=(-300,300), clearance=(0.1,5))
SHAPE_COMMANDS = {
    PARAMETER_COMMAND: 'cube',
    '从零构建可调参数Cu–TiB₂六棱柱静态模型': 'hexagonal_prism',
    '从零构建可调参数Cu–TiB₂盘状静态模型': 'disk',
}
DEFAULTS.update(shape='cube', height=30)
BOUNDS['height'] = (2,60)
REPEATS = ('repeat_x','repeat_y','repeat_z')


def checked_params(params):
    if not isinstance(params, dict) or set(params)-DEFAULTS.keys():
        raise ValueError('参数必须是JSON对象，且只能使用支持的字段')
    values = dict(DEFAULTS, **params)
    if values['shape'] not in {'cube','hexagonal_prism','disk'}:
        raise ValueError('不支持的颗粒形状')
    for name, value in values.items():
        if name == 'shape':
            continue
        lo, hi = BOUNDS[name]
        if type(value) not in (float,int) or not lo <= value <= hi or not isfinite(value):
            raise ValueError(f'{name} 必须是 {lo} 至 {hi} 的有限数字')
        if name in REPEATS and type(value) is not int:
            raise ValueError(f'{name} 必须是整数')
    nx, ny, nz = (values[k] for k in REPEATS)
    if 6*nx*ny*nz > 2_000_000:
        raise ValueError('当前静态构建路径的Cu基体上限为200万原子，请减小重复次数')
    a = values['cu_a']
    box = np.array([nx*a*sqrt(6)/2, ny*a/sqrt(2), nz*a*sqrt(3)])
    cy, cz, offset = (values[k] for k in ('core_y','core_z','offset_y'))
    half = max(values['edge'], values['height'] if values['shape'] != 'cube' else values['edge'])/2+values['clearance']
    if not (0<cy<box[1] and 0<cz<box[2]):
        raise ValueError('位错芯必须在模拟盒内部，请检查 core_y 和 core_z')
    if not (half<box[0]/2 and half<cy+offset<box[1]-half and half<cz<box[2]-half):
        raise ValueError('立方颗粒及界面间隙必须完整位于模拟盒内')
    if not (half<abs(offset)<box[1]/2):
        raise ValueError('offset_y 的绝对值必须大于立方孔半宽且小于盒长 Ly/2')
    return values


def create_matrix(root, p):
    from paths import ENGINE
    if not ENGINE.is_file():
        raise ValueError('未找到ASC的Atomsk引擎：'+str(ENGINE))
    commands = [
        ['--create','fcc',str(p['cu_a']),'Cu','orient','[-12-1]','[-101]','[111]',
         '-duplicate',*(str(p[k]) for k in REPEATS),'-wrap','matrix-perfect.cfg','-ow'],
        ['matrix-perfect.cfg','-dislocation',str(p['core_y']),str(p['core_z']),'edge','x','z',
         str(p['cu_a']/sqrt(2)),str(p['poisson']),'matrix-edge-3nm.cfg','-ow'],
    ]
    executable = [str(ENGINE)]
    for args, label in zip(commands, ['生成定向FCC Cu基体', '植入刃型位错并保存基体']):
        output = args[-2]
        print(label+'…', flush=True)
        log = root/(output+'.log')
        with log.open('wb') as handle:
            process = subprocess.run(executable+args, cwd=root, stdin=subprocess.DEVNULL,
                                     stdout=handle, stderr=subprocess.STDOUT, timeout=240,
                                     creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
        if process.returncode or not (root/output).is_file() or b'Program terminated successfully' not in log.read_bytes():
            raise ValueError('Atomsk执行失败，见 '+str(log))
    return root/commands[-1][-2], [executable+args for args in commands]


def build(root, params):
    p = checked_params(params)
    source, commands = create_matrix(root, p)
    print('裁剪TiB₂、嵌入Cu基体并写出、回读两种格式…', flush=True)
    with source.open() as stream:
        header = [next(stream).strip() for _ in range(12)]
        for line in stream:
            if line.strip() == "Cu":
                break
        else:
            raise ValueError("No Cu atom block in CFG")
        box = np.array([float(header[i].split("=")[1]) for i in (3, 7, 11)])
        cu = np.loadtxt(stream, usecols=(0, 1, 2)) * box
    assert len(cu) == 6*np.prod([p[k] for k in REPEATS]) and np.isfinite(cu).all()

    center = np.array([box[0] / 2, p['core_y'] + p['offset_y'], p['core_z']])
    a, c = p['tib2_a'], p['tib2_c']
    half, gap = p['edge']/2, p['clearance']
    lattice = np.array([[a, 0, 0], [-a/2, a*np.sqrt(3)/2, 0], [0, 0, c]])
    basis = np.array([[0, 0, 0], [1/3, 2/3, 0.5], [2/3, 1/3, 0.5]])
    n = ceil(max(p['edge'],p['height'])/min(a,c))+3
    repeat = np.indices((2*n+1,)*3).reshape(3, -1).T - n
    local = ((repeat[:, None, :] + basis) @ lattice).reshape(-1, 3)
    def distance(points):
        if p['shape'] == 'cube':
            return np.max(np.abs(points),axis=1)-half
        radial = np.linalg.norm(points[:,:2],axis=1)-half
        if p['shape'] == 'hexagonal_prism':
            angles=(np.arange(6)+0.5)*np.pi/3
            normals=np.column_stack([np.cos(angles),np.sin(angles)])
            radial=(points[:,:2]@normals.T).max(axis=1)-half*np.sqrt(3)/2
        return np.maximum(radial,np.abs(points[:,2])-p['height']/2)
    inside = distance(local) <= 0
    particle = local[inside] + center
    particle_types = np.tile([2, 3, 3], len(repeat))[inside]

    delta = cu - center
    delta[:, :2] -= box[:2] * np.rint(delta[:, :2] / box[:2])
    face_distance = distance(delta)
    keep = face_distance > gap
    shell = keep & (face_distance < gap+7)
    minimum = float(cKDTree(delta[shell]).query(local[inside])[0].min())
    assert gap < minimum < gap+7
    positions = np.vstack([cu[keep], particle])
    assert np.array_equal(positions[:keep.sum()], cu[keep])
    types = np.r_[np.ones(keep.sum(), dtype=int), particle_types]

    lo_z = min(0.0, float(positions[:, 2].min()) - 0.01)
    hi_z = max(box[2], float(positions[:, 2].max()) + 0.01)
    origin = [0, 0, lo_z]
    lengths = np.array([*box[:2], hi_z-lo_z])
    labels = np.array(["", "Cu", "Ti", "B"])
    shape_name={'cube':'Cube','hexagonal_prism':'HexagonalPrism','disk':'Disk'}[p['shape']]
    stem = root / f"Cu_TiB2_{shape_name}_{p['edge']/10:g}nm"
    with (stem.parent / (stem.name+".xyz")).open("w") as xyz, (stem.parent / (stem.name+".lmp")).open("w") as lmp:
        lx, ly, lz = lengths
        xyz.write(f'{len(types)}\nLattice="{lx} 0 0 0 {ly} 0 0 0 {lz}" '
                  f'Origin="0 0 {lo_z}" Properties=species:S:1:pos:R:3 pbc="T T F"\n')
        lmp.write(f"Cu-TiB2 cube; use boundary p p f\n\n{len(types)} atoms\n3 atom types\n\n"
                  f"0 {lx} xlo xhi\n0 {ly} ylo yhi\n{lo_z} {hi_z} zlo zhi\n\n"
                  "Masses\n\n1 63.546 # Cu\n2 47.867 # Ti\n3 10.81 # B\n\nAtoms # atomic\n\n")
        for start in range(0, len(types), 50000):
            end = min(start+50000, len(types))
            block = positions[start:end]
            species = labels[types[start:end]]
            xyz.writelines(f"{s} {x:.9f} {y:.9f} {z:.9f}\n" for s, (x, y, z) in zip(species, block))
            rows = np.column_stack([np.arange(start+1, end+1), types[start:end], block])
            np.savetxt(lmp, rows, fmt="%d %d %.9f %.9f %.9f")

    xyz_path = stem.parent / (stem.name+".xyz")
    lmp_path = stem.parent / (stem.name+".lmp")
    for path, style in [(xyz_path, "xyz"), (lmp_path, "lmp")]:
        with path.open() as stream:
            if style == "lmp":
                lines = dropwhile(lambda line: not line.startswith("Atoms #"), stream)
                next(lines)
                rows = np.loadtxt(lines, usecols=(1, 2, 3, 4))
                assert np.array_equal(rows[:, 0], types)
                actual = rows[:, 1:]
            else:
                rows = np.loadtxt(stream, skiprows=2, dtype=[("s", "U2"), ("x", float),
                                  ("y", float), ("z", float)])
                assert np.array_equal(rows["s"], labels[types])
                actual = np.column_stack([rows[k] for k in ("x", "y", "z")])
            np.testing.assert_allclose(actual, positions, atol=5.1e-10, rtol=0)

    audit = {
        "source": str(source), "atomsk_commands": commands, "cell_lengths_A": lengths.tolist(), "origin_A": origin,
        "pbc": [True, True, False], "particle_shape": p["shape"], "nominal_size_A": p["edge"], "height_A": p["height"], "parameters": p, "xyz": xyz_path.name, "lammps": lmp_path.name, "cube_center_A": center.tolist(),
        "dislocation_core_yz_A": [p["core_y"], p["core_z"]], "line_axis": "x", "burgers_axis": "y",
        "burgers_A": p["cu_a"]/sqrt(2), "poisson_ratio": p["poisson"],
        "nominal_core_to_center_A": abs(p["offset_y"]), "cavity_face_clearance_A": gap,
        "minimum_Cu_TiB2_distance_A": minimum, "removed_Cu": int((~keep).sum()),
        "counts": {label: int((types == i).sum()) for i, label in enumerate(labels) if i},
        "surviving_Cu_coordinates_preserved": True, "relaxed": False, "readback_passed": True,
    }
    (root / "cube-3nm-audit.json").write_text(json.dumps(audit, indent=2), encoding="utf8")
    species = labels[types]
    g = dict(positions=positions, species=species, ids=np.arange(1, len(types)+1),
             components=np.where(types==1, 'component_1', 'component_2'),
             cell=np.column_stack([np.diag(lengths), origin]), pbc=np.array([True, True, False]))
    return g, audit
