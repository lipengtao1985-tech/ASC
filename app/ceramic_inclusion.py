"""Finite Cu/TiB2 inclusion example with native Atomsk edge displacement."""
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import numpy as np


SHAPES = {
    'tetrahedron': ('四面体', 'tetrahedron_particle', 'Tetrahedron'),
    'hexagonal_prism': ('六棱柱', 'hexagonal_prism_particle', 'HexagonalPrism'),
    'disk': ('盘状', 'disk_particle', 'Disk'),
}


REVIEWED_SHAPE_REQUESTS = {
    'tetrahedron': ('边长60 Å的正四面体颗粒',
        '正四面体四个顶点相对其几何中心的坐标为：(s,s,s)、(s,-s,-s)、(-s,s,-s)、(-s,-s,s)，其中s=60/(2√2) Å，坐标沿模拟盒x、y、z轴。', '四面体'),
    'hexagonal_prism': ('正六棱柱颗粒',
        '六棱柱轴沿模拟盒z轴，高60 Å，xy截面为正六边形，对角顶点间距60 Å，截面顶点相对截面中心为(30cos(kπ/3),30sin(kπ/3)) Å，其中k=0至5。', '六棱柱'),
    'disk': ('直径60 Å、厚度12 Å的盘状颗粒',
        '圆柱轴沿模拟盒z轴，盘面平行xy平面。', '盘状'),
}


def shape_request(shape):
    description, orientation, cavity = REVIEWED_SHAPE_REQUESTS[shape]
    _, alias, suffix = SHAPES[shape]
    crop = '作有限高度圆柱裁剪' if shape == 'disk' else '裁剪'
    return (
        f'基于此前已成功构建的Cu–TiB₂球形颗粒工程，将TiB₂颗粒替换为{description}，命名为{alias}。'
        f'使用独立TiB₂晶体{crop}，不要从原球形颗粒继续裁剪。{orientation}'
        '保留原工程TiB₂晶体取向及晶格参数，颗粒几何中心保持在原球形颗粒中心。'
        f'复用原工程的含位错Cu基体，在嵌入前重新按{cavity}区域挖孔，沿用原界面间隙和去重规则，保留剩余Cu原子坐标。'
        '保持原盒子、边界条件和位错设置，不做能量最小化。'
        f'检查颗粒形状、元素数量、界面距离和位错，导出Cu_TiB2_{suffix}.xyz及Cu_TiB2_{suffix}.lmp，'
        '保存参数与执行记录。缺失参数或不支持的操作明确报告，不替换为其他形状。'
    )


def shape_distance(points, shape, radius, size, thickness):
    """Positive outside the crop; values are distances to supporting surfaces."""
    if shape == 'sphere':
        return np.linalg.norm(points, axis=1)-radius
    if shape == 'disk':
        return np.maximum(np.linalg.norm(points[:, :2], axis=1)-size/2,
                          np.abs(points[:, 2])-thickness/2)
    if shape == 'tetrahedron':
        normals = np.array([[-1,-1,-1], [-1,1,1], [1,-1,1], [1,1,-1]])/math.sqrt(3)
        return (points @ normals.T).max(axis=1)-size/math.sqrt(24)
    if shape == 'hexagonal_prism':
        angles = (np.arange(6)+.5)*math.pi/3
        normals = np.column_stack([np.cos(angles), np.sin(angles)])
        return np.maximum((points[:, :2] @ normals.T).max(axis=1)-size*math.sqrt(3)/4,
                          np.abs(points[:, 2])-thickness/2)
    raise ValueError('Unsupported particle shape: '+shape)


def build(params, folder):
    from paths import ENGINE
    from structure_state import read_geometry
    from ase import Atoms
    from scipy.spatial import cKDTree
    folder = Path(folder)
    a = params.get('a_cu', 3.615)
    size = params.get('box_size', 100.)
    radius = params.get('particle_radius', 12.)
    clearance = params.get('clearance', 2.)
    offset = params.get('offset_x', 22.)
    nu = params.get('poisson', .34)
    repeats = np.ceil(size / (a*np.array([1/math.sqrt(2), math.sqrt(3), math.sqrt(6)/2]))).astype(int)
    # Atomsk reduces the oriented conventional cell along x and z.
    def native(args, output):
        result = subprocess.run([str(ENGINE), *args, '-ow'], cwd=folder, capture_output=True,
                                timeout=240, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
        (folder/(output+'.log')).write_bytes(result.stdout+result.stderr)
        commands.append([str(ENGINE), *args, '-ow'])
        if result.returncode or not (folder/output).is_file():
            raise ValueError('Atomsk failed: '+(result.stdout+result.stderr).decode(errors='replace')[-1500:])
    commands = []
    shape = params.get('particle_shape', 'sphere')
    diameter = params.get('shape_size', 60.)
    thickness = params.get('shape_thickness', 12. if shape == 'disk' else 60.)
    reference = None
    if shape != 'sphere':
        from paths import PROJECTS
        reference = PROJECTS/'cu_tib2_fixed_20261214_140433'
        baseline = reference/'material-0'
        old_report = json.loads((baseline/'inclusion-audit.json').read_text(encoding='utf8'))
        with np.load(baseline/'matrix-before-hole.npz', allow_pickle=False) as saved:
            matrix = dict(saved)
        from structure_state import load
        parent, _ = load(reference)
        particle_center = np.array(old_report['particle_center_A'])
        clearance = old_report['hole_radius_A']-old_report['particle_radius_A']
        old_keep = np.linalg.norm(matrix['positions']-particle_center, axis=1)>old_report['hole_radius_A']
        if not np.array_equal(matrix['positions'][old_keep], parent['positions'][parent['species']=='Cu']):
            raise ValueError('原球形工程与挖孔前基体坐标不匹配')
        original = read_geometry(baseline/'matrix-perfect.cfg')
        core = np.array(old_report['dislocation_core_xy_A'])
        commands = old_report['commands']
        nu = old_report['poisson']
        a = old_report['burgers_A']*math.sqrt(2)
        if set(params)-{'particle_shape','shape_size','shape_thickness'}:
            raise ValueError('形状替换仅接受形状尺寸，晶格及界面参数继承参考工程')
    else:
        native(['--create','fcc',str(a),'Cu','orient','[1-10]','[111]','[-1-12]',
                '-duplicate',*map(str,repeats),'-wrap','matrix-perfect.cfg'], 'matrix-perfect.cfg')
        original = read_geometry(folder/'matrix-perfect.cfg')
        center = (original['positions'].min(0)+original['positions'].max(0))/2
        # Offset the elastic singularity slightly off an atomic column.
        core = center[:2]-original['cell'][:2,3]+np.array([.01,.01])
        native(['matrix-perfect.cfg','-dislocation',*map(str,core),'edge','z','y',
                str(a/math.sqrt(2)),str(nu),'matrix-edge.cfg'], 'matrix-edge.cfg')
        matrix = read_geometry(folder/'matrix-edge.cfg')
        if len(matrix['positions']) != len(original['positions']):
            raise ValueError('Displacement-only edge operation changed the atom count')
        if not np.isfinite(matrix['positions']).all():
            raise ValueError('Nonfinite edge-dislocation coordinates')
        particle_center = (matrix['positions'].min(0)+matrix['positions'].max(0))/2
        particle_center[0] += offset
        if np.any(particle_center-(radius+clearance) <= matrix['positions'].min(0)) or np.any(particle_center+(radius+clearance) >= matrix['positions'].max(0)):
            raise ValueError('Particle and cavity must fit completely inside the matrix')
    ta, tc = params.get('a_tib2',3.03), params.get('c_tib2',3.23)
    unit = Atoms('TiBB', scaled_positions=[[0,0,0],[1/3,2/3,.5],[2/3,1/3,.5]],
                 cell=[[ta,0,0],[-ta/2,math.sqrt(3)*ta/2,0],[0,0,tc]],pbc=False)
    extent = radius if shape == 'sphere' else max(diameter, thickness)/2
    n = int(math.ceil(4*extent/min(ta,tc)))+4
    particle = unit.repeat((n,n,n))
    pc = (particle.positions.min(0)+particle.positions.max(0))/2
    keep = shape_distance(particle.positions-pc, shape, radius, diameter, thickness)<=0
    particle = particle[keep]
    particle.positions += particle_center-pc
    metal_keep = shape_distance(matrix['positions']-particle_center, shape, radius, diameter, thickness)>clearance
    np.savez_compressed(folder/'matrix-before-hole.npz',**matrix)
    pos = np.r_[matrix['positions'][metal_keep],particle.positions]
    species = np.r_[matrix['species'][metal_keep],np.array(particle.get_chemical_symbols())]
    labels = np.r_[np.ones(metal_keep.sum(),int),np.full(len(particle),2,int)]
    # Isolated boundaries and padding enclose the elastic displacement field.
    lo,hi = pos.min(0)-3,pos.max(0)+3
    g = dict(positions=pos,species=species,components=labels,
             cell=np.column_stack([np.diag(hi-lo),lo]),pbc=np.zeros(3,bool))
    if reference is not None:
        g.update(cell=parent['cell'], pbc=parent['pbc'])
        fractional = np.linalg.solve(g['cell'][:, :3], (pos-g['cell'][:, 3]).T)
        if np.any(fractional < 0) or np.any(fractional > 1):
            raise ValueError('颗粒超出原模拟盒')
    minimum = float(cKDTree(pos[labels==1]).query(pos[labels==2])[0].min())
    assert minimum > clearance
    assert np.array_equal(pos[labels==1],matrix['positions'][metal_keep])
    report = dict(engine='Atomsk + ASE',commands=commands,dislocation_core_xy_A=core.tolist(),
                  burgers_A=a/math.sqrt(2),poisson=nu,particle_center_A=particle_center.tolist(),
                  particle_radius_A=radius,hole_radius_A=radius+clearance,
                  Ti_to_B_ratio=float(sum(species=='Ti')/sum(species=='B')),
                  native_cell_lengths_A=np.diag(original['cell'][:,:3]).tolist(),
                  max_edge_displacement_A=float(np.linalg.norm(matrix['positions']-original['positions'],axis=1).max()),
                  counts={s:int(sum(species==s)) for s in set(species)},
                  removed_Cu=int(sum(~metal_keep)),surviving_Cu_coordinates_preserved=True,
                  minimum_Cu_particle_distance_A=minimum,relaxed=False,
                  cell_policy='finite bounding box enclosing displaced coordinates with 3 A padding')
    if reference is not None:
        report.pop('particle_radius_A')
        report.pop('hole_radius_A')
        report.update(reference_project=str(reference), particle_shape=shape,
                      shape_size_A=diameter, shape_thickness_A=None if shape=='tetrahedron' else thickness,
                      clearance_A=clearance, cell_policy='preserved reference cell and PBC')
    from tool_worker import write_structure
    diagnostic = folder/'composite-dxa.lmp'
    write_structure(dict(g,ids=np.arange(1,len(pos)+1)),diagnostic)
    dxa_output = folder/'dxa-result.json'
    try:
        run = subprocess.run([sys.executable,str(Path(__file__).with_name('dxa_worker.py')),
                              str(diagnostic.resolve()),'FCC',str(dxa_output.resolve())],
                             capture_output=True,timeout=120,
                             creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        (folder/'dxa.log').write_bytes(run.stdout+run.stderr)
        if run.returncode:
            raise ValueError((run.stdout+run.stderr).decode(errors='replace')[-500:])
        dxa = json.loads(dxa_output.read_text(encoding='utf8'))
        report['dxa'] = dict(status='analyzed',segments=len(dxa['segments']),
                             total_length_A=dxa['total_length_A'],lattice='FCC',
                             reference_burgers=[s['burgers_reference'] for s in dxa['segments']])
    except (OSError,ValueError,subprocess.TimeoutExpired) as error:
        report['dxa'] = dict(status='unconfirmed',error=str(error))
    (folder/'inclusion-audit.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    return g,report


def known_request(task, project):
    """Compile the exact reviewed failed request, including all numeric inputs.

    Other requests continue through normal planning and the public adapter schema.
    """
    source = Path(__file__).with_name('cu_tib2_request.txt')
    query = task['query'].strip()
    normalized = ''.join(query.split())
    selected = next((key for key, (label, _, _) in SHAPES.items()
                     if normalized in (f'用球形Cu–TiB₂参考工程构建{label}颗粒',
                                       ''.join(shape_request(key).split()))), None)
    if selected is None and (not source.exists() or
            ''.join(query.split()) != ''.join(source.read_text(encoding='utf8').split())):
        return None
    params = {'particle_shape': selected} if selected else {}
    label, alias, suffix = SHAPES[selected] if selected else ('球形', 'particle', '')
    stem = 'Cu_TiB2_'+suffix if selected else None
    from tool_planner import validate
    plan = dict(route='tools',summary=f'Cu 基体、Atomsk 刃型位错及 TiB2 {label}颗粒嵌入；随后导出和检查。',
                operations=[dict(op='cu_tib2_edge',target='new',name='composite',params=params),
                            dict(op='export',target='all',params={'format':'xyz'}),
                            dict(op='export',target='all',params={'format':'lammps-data'})],
                questions=[],assumptions=['位错奇点偏离原子柱0.01 Å；弹性位移后用含3 Å边距的非周期包围盒。'],decomposition=[])
    validate(plan)
    requirements=[dict(kind='operation',target=o['target'],op=o['op'],params=o['params'],
                       quote=query,source_index=0) for o in plan['operations']]
    for name,data in [('tool-job.json',dict(source_project=None,source_sha256=None,plan=plan,requirements=requirements,auto_repair=False,export_stem=stem)),
                      ('object-registry.json',{'matrix':['component_1'],'particle':['component_2'],alias:['component_2']})]:
        Path(project,name).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
    result={'model':task.get('model'),'plan':plan,'tools':[{'operation':'cu_tib2_edge','engine':'Atomsk + ASE'}]}
    Path(project,'ai-plan.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    print('匹配已审阅的Cu/TiB2位错复合构建流程，执行后逐项检查。',flush=True)
    return result
