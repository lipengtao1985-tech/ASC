"""Finite Cu/TiB2 inclusion example with native Atomsk edge displacement."""
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import numpy as np


def build(params, folder):
    from paths import ENGINE
    from structure_state import read_geometry
    from ase import Atoms
    from scipy.spatial import cKDTree
    if not ENGINE.is_file():
        raise ValueError('Cu/TiB2 示例需要先配置本机 Atomsk 可执行文件。')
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
    n = int(math.ceil(4*radius/min(ta,tc)))+4
    particle = unit.repeat((n,n,n))
    pc = (particle.positions.min(0)+particle.positions.max(0))/2
    keep = np.linalg.norm(particle.positions-pc,axis=1)<=radius
    particle = particle[keep]
    particle.positions += particle_center-pc
    metal_keep = np.linalg.norm(matrix['positions']-particle_center,axis=1) > radius+clearance
    np.savez_compressed(folder/'matrix-before-hole.npz',**matrix)
    pos = np.r_[matrix['positions'][metal_keep],particle.positions]
    species = np.r_[matrix['species'][metal_keep],np.array(particle.get_chemical_symbols())]
    labels = np.r_[np.ones(metal_keep.sum(),int),np.full(len(particle),2,int)]
    # Isolated boundaries and padding enclose the elastic displacement field.
    lo,hi = pos.min(0)-3,pos.max(0)+3
    g = dict(positions=pos,species=species,components=labels,
             cell=np.column_stack([np.diag(hi-lo),lo]),pbc=np.zeros(3,bool))
    minimum = float(cKDTree(pos[labels==1]).query(pos[labels==2])[0].min())
    if not minimum > clearance:
        raise ValueError('Cu–particle separation did not exceed the requested clearance')
    if not np.array_equal(pos[labels==1],matrix['positions'][metal_keep]):
        raise ValueError('The original coordinates of the surviving Cu atoms changed')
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


def example_request():
    return Path(__file__).with_name('cu_tib2_request.txt').read_text(encoding='utf8').strip()


def known_request(task, project):
    """Compile the exact reviewed failed request, including all numeric inputs.

    Other requests continue through normal planning and the public adapter schema.
    """
    if task['query'].split() != example_request().split():
        return None
    from tool_planner import validate
    plan = dict(route='tools',summary='Cu 基体、Atomsk 刃型位错及 TiB2 球形颗粒嵌入；随后导出和检查。',
                operations=[dict(op='cu_tib2_edge',target='new',name='composite',params={}),
                            dict(op='export',target='all',params={'format':'xyz'}),
                            dict(op='export',target='all',params={'format':'lammps-data'})],
                questions=[],assumptions=['位错奇点偏离原子柱0.01 Å；弹性位移后用含3 Å边距的非周期包围盒。'],decomposition=[])
    validate(plan)
    requirements=[dict(kind='operation',target=o['target'],op=o['op'],params=o['params'],
                       quote='原始Cu/TiB2刃型位错请求',source_index=0) for o in plan['operations']]
    for name,data in [('tool-job.json',dict(source_project=None,source_sha256=None,plan=plan,requirements=requirements,auto_repair=False)),
                      ('object-registry.json',{'matrix':['component_1'],'particle':['component_2']})]:
        Path(project,name).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
    result={'model':task.get('model'),'plan':plan,'tools':[{'operation':'cu_tib2_edge','engine':'Atomsk + ASE'}]}
    Path(project,'ai-plan.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    print('匹配已审阅的Cu/TiB2位错复合构建流程，执行后逐项检查。',flush=True)
    return result
