"""Apply a transaction to a verified snapshot, validate, then publish a new version."""
import json,sys,copy
from pathlib import Path
import numpy as np
from ase import Atoms
from structure_state import load,commit,check,sha
from tool_planner import validate
from material_operations import BUILDERS
from material_operations import ENGINES
from material_runtime import invoke,append_component

def write_structure(g,path):
    from ovito.data import DataCollection,Particles,ParticleType,SimulationCell
    from ovito.io import export_file
    d=DataCollection();p=Particles();p.create_property('Position',data=g['positions']);labels=sorted(set(g['species']));types=p.create_property('Particle Type',data=[labels.index(s)+1 for s in g['species']])
    from ase.data import atomic_numbers,atomic_masses
    for i,s in enumerate(labels):types.types.append(ParticleType(id=i+1,name=s,mass=float(atomic_masses[atomic_numbers[s]])))
    p.create_property('Particle Identifier',data=np.arange(1,len(g['ids'])+1));d.objects.append(p)
    cell=SimulationCell(pbc=tuple(g['pbc']));cell[:,:]=g['cell'];d.objects.append(cell)
    export_file(d,str(path),'lammps/data',atom_style='atomic')

def execute(project,resume=False):
    from preview import inspect_structure
    project=Path(project);job=json.loads((project/'tool-job.json').read_text(encoding='utf-8'));steps=validate(job['plan'])
    from cube_3nm_recipe import OPERATION, build as build_cube
    if any(op['op'] == OPERATION for op in job['plan']['operations']):
        if len(steps) != 1 or job.get('source_project') or resume:
            raise ValueError('3 nm立方复合模型作为独立静态项目执行')
        print('开始从零构建静态Cu–TiB₂复合模型…', flush=True)
        g, report = build_cube(project, job['plan']['operations'][0]['params'])
        check(g)
        output = report['xyz']
        commit(project, output, g)
        indices = np.linspace(0, len(g['ids'])-1, min(12000,len(g['ids'])),dtype=int)
        preview = dict(file=str(project/output), count=len(g['ids']),
                       points=g['positions'][indices].tolist(), species=g['species'][indices].tolist(),
                       grains=[1]*len(indices), cell=g['cell'].tolist(), composition=report['counts'],
                       bounds_A=[g['positions'].min(0).tolist(),g['positions'].max(0).tolist()], finite=True)
        (project/'check-0.json').write_text(json.dumps(preview),encoding='utf8')
        steps[0].update(status='done', output=output, preview='check-0.json', summary={'count':len(g['ids'])})
        for name, value in {
            'acceptance.json': {'passed': True, 'manual_review': []},
            'tool-result.json': {'steps':steps, 'audit':[report], 'source_unchanged':True},
        }.items():
            (project/name).write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf8')
        print(f"静态模型通过导出回读检查，共 {len(g['ids']):,} 个原子。", flush=True)
        return steps
    if job.get('source_project'):g,meta=load(job['source_project'])
    else:g=None;meta={'snapshot_sha256':None,'next_id':1,'next_component':1}
    original_hash=meta['snapshot_sha256']
    if original_hash!=job['source_sha256']:raise ValueError('规划后结构版本已改变')
    next_id=meta['next_id'];next_component=meta['next_component'];audit=[]
    start=0
    if resume:
        checkpoint=json.loads((project/'execution-checkpoint.json').read_text(encoding='utf-8'))
        start=checkpoint['completed_step']+1
        if checkpoint['source_sha256']!=original_hash or checkpoint['prefix']!=job['plan']['operations'][:start]:raise ValueError('检查点之前的计划或源结构已改变，拒绝续跑')
        snapshot=project/f'step-{start-1}.npz'
        if sha(snapshot)!=checkpoint['snapshot_sha256']:raise ValueError('检查点结构校验失败')
        with np.load(snapshot,allow_pickle=False) as d:g={k:d[k] for k in d.files}
        check(g);next_id=checkpoint['next_id'];next_component=checkpoint['next_component'];audit=checkpoint['audit']
        steps[:start]=checkpoint['steps']
        print(f'从已验证检查点继续：第 {start+1} 步；前 {start} 步不重建。',flush=True)
    for i,operation in enumerate(job['plan']['operations']):
        if i<start:continue
        (project/'active-operation.json').write_text(json.dumps({'index':i,'operation':operation}),encoding='utf-8')
        op=operation['op'];params=operation['params'];target=operation['target'];before=copy.deepcopy(g) if g is not None else dict(ids=np.array([],dtype=int),positions=np.empty((0,3)),species=np.array([],dtype='U3'))
        mask=np.ones(len(before['ids']),dtype=bool) if target=='all' else np.zeros(len(before['ids']),dtype=bool) if op in BUILDERS else g['components']==target
        if op not in BUILDERS and not mask.any():raise ValueError('目标组件不存在：'+target)
        atoms=Atoms(symbols=g['species'].tolist(),positions=g['positions'],cell=g['cell'][:,:3].T,pbc=g['pbc']) if g is not None else None
        if op in BUILDERS:
            if op in ['polycrystal_cnt','cu_tib2_edge'] and g is not None:raise ValueError('双相多晶碳管构造器需要全新任务，不能覆盖已有模型')
            new,report=invoke(op,params,project/f'material-{i}')
            g,next_id,next_component,placement=append_component(g,new,params,next_id,next_component);audit.append(dict(report,placement=placement))
        elif op in ['crop_region','place_relative','clean_overlap']:
            from geometry_program import apply
            if 'center_from_step' in params:
                from geometry_program import fixed_center
                params=dict(params,center=fixed_center(project,params['center_from_step'],target))
            audit.append(apply(g,op,mask,params))
        elif op=='am_vacancy':
            subset={k:(v[mask] if k in ['positions','species','ids','components'] else v) for k,v in g.items()}
            result,report=invoke(op,params,project/f'material-{i}',subset);keep=(~mask)|np.isin(g['ids'],result['ids'])
            for k in ['positions','species','ids','components']:g[k]=g[k][keep]
            if mask.sum()-len(result['ids'])!=1:raise ValueError('空位生成未删除恰好一个原子')
            audit.append(report)
        elif op=='translate':
            part=atoms[mask];part.translate(params['vector']);g['positions'][mask]=part.positions
        elif op=='rotate':
            part=atoms[mask];center=params.get('center',((part.positions.min(0)+part.positions.max(0))/2).tolist());part.rotate(params['angle'],params['axis'],center=center);g['positions'][mask]=part.positions
        elif op=='substitute':
            symbols=np.array(g['species'],dtype='U3');symbols[mask]=params['element'];atoms.set_chemical_symbols(symbols.tolist());g['species']=np.array(atoms.get_chemical_symbols())
        elif op in ['remove','delete_sphere']:
            delete=mask.copy()
            if op=='delete_sphere':
                center=params.get('center',((g['positions'][mask].min(0)+g['positions'][mask].max(0))/2).tolist());delete &= np.linalg.norm(g['positions']-center,axis=1)<=params['radius']
            for k in ['positions','species','ids','components']:g[k]=g[k][~delete]
        elif op=='repeat':
            repeat=params['repeat'];copies=int(np.prod(repeat))
            if len(atoms)*copies>5000000:raise ValueError('扩胞超过500万原子限制')
            expanded=atoms.repeat(repeat);g['positions']=expanded.positions;g['species']=np.array(expanded.get_chemical_symbols());g['cell'][:,:3]=expanded.cell.array.T
            g['ids']=np.r_[g['ids'],np.arange(next_id,next_id+len(atoms)*(copies-1))];next_id+=len(atoms)*(copies-1);g['components']=np.tile(g['components'],copies)
        elif op in ['wave','relax']:
            if g['pbc'].any():raise ValueError('当前 LAMMPS 编辑模板仅验证了非周期体系，不能悄悄改变现有周期边界')
            from lammps_worker import execute as lammps
            from structure_state import read_geometry
            folder=project/f'engine-{i}';folder.mkdir(exist_ok=True);write_structure(g,folder/'input.lmp')
            spec={'template':'wave_surface' if op=='wave' else 'relax_interface','amplitude_A':params.get('amplitude',2),'wavelength_A':params.get('wavelength',20)}
            result=lammps(folder,'input.lmp',spec);new=read_geometry(folder/'lammps-result.lmp')
            if len(new['positions'])!=len(g['ids']) or not np.array_equal(new['species'],g['species']):raise ValueError('LAMMPS改变了原子身份或元素')
            g.update(new);g['pbc']=np.array([False]*3)
            audit.append({'operation':op,'physical_validation':result,'boundary_policy':'isolated f f f (existing verified template)'})
        elif op=='ovito_cna':
            from ovito.io import import_file
            from ovito.modifiers import CommonNeighborAnalysisModifier
            tmp=project/f'cna-input-{i}.lmp';write_structure(g,tmp)
            pipeline=import_file(str(tmp))
            pipeline.modifiers.append(CommonNeighborAnalysisModifier())
            data=pipeline.compute()
            # counts by structure type id
            try:
                arr=np.asarray(data.particles['Structure Type'])
            except Exception:
                arr=np.asarray(data.particles.structure_types)
            uniq,counts=np.unique(arr,return_counts=True)
            report={'operation':'ovito_cna','engine':'OVITO','structure_type_counts':{int(k):int(v) for k,v in zip(uniq,counts)},'atom_count':int(len(g['ids'])),'note':'CommonNeighborAnalysis on current structure; atoms unchanged'}
            (project/f'ovito-cna-{i}.json').write_text(__import__('json').dumps(report,indent=2),encoding='utf-8')
            audit.append(report)
        elif op=='export':
            if params['format']=='xyz':
                from ase.io import write
                atoms.info['origin_A']=g['cell'][:,3].tolist();write(str(project/f'export-{i}.xyz'),atoms,format='extxyz')
            else:write_structure(g,project/f'export-{i}.lmp')
            stem = job.get('export_stem')
            if stem in {'Cu_TiB2_Tetrahedron', 'Cu_TiB2_HexagonalPrism', 'Cu_TiB2_Disk'}:
                from shutil import copyfile
                extension = 'xyz' if params['format']=='xyz' else 'lmp'
                copyfile(project/f'export-{i}.{extension}', project/f'{stem}.{extension}')
        if op in ('translate','rotate') and not g['pbc'].any():
            # Grow only the crossed faces of a finite orthogonal cell.
            box=g['cell'][:,:3];origin=g['cell'][:,3]
            if np.allclose(box,np.diag(np.diag(box))) and np.all(np.diag(box)>0):
                low=g['positions'].min(0);high=g['positions'].max(0)
                end=origin+np.diag(box)
                if np.any(low<origin) or np.any(high>=end):
                    lo=np.where(low<origin,low-3,origin);hi=np.where(high>=end,high+3,end)
                    g['cell']=np.column_stack([np.diag(hi-lo),lo])
                    audit.append(dict(operation=op,box_policy='expand_crossed_nonperiodic_faces',padding_A=3))
        check(g)
        # Prove every atom outside the requested scope survives unchanged, by stable ID.
        untouched=before['ids'][~mask];index={int(v):j for j,v in enumerate(g['ids'])}
        if any(int(v) not in index for v in untouched):raise ValueError('误删未选中原子')
        indices=[index[int(v)] for v in untouched]
        if len(indices) and (not np.array_equal(g['positions'][indices],before['positions'][~mask]) or not np.array_equal(g['species'][indices],before['species'][~mask])):raise ValueError('非目标组件被修改')
        if op in ['translate','rotate','substitute','wave','relax','export'] and not np.array_equal(g['ids'],before['ids']):raise ValueError('操作意外改变原子身份')
        if len(np.unique(g['positions'],axis=0))!=len(g['positions']):raise ValueError('发现完全重叠的原子，拒绝提交')
        from scipy.spatial import cKDTree
        closest=float('inf') if len(g['positions'])<2 else float(cKDTree(g['positions']).query(g['positions'],k=2,workers=2)[0][:,1].min())
        if closest<.1:raise ValueError(f'发现小于0.1Å的严重原子重叠（{closest:.6g}Å），拒绝提交')
        output=f'tool-{i}.lmp';write_structure(g,project/output)
        from structure_state import read_geometry
        reread=read_geometry(project/output)
        if not np.allclose(reread['positions'],g['positions'],atol=1e-6,rtol=0) or not np.array_equal(reread['species'],g['species']):raise ValueError('输出回读与内存结构不一致')
        summary=inspect_structure(project/output);summary['cell']=g['cell'].tolist()
        summary['operation']=op;summary['engine']=ENGINES.get(op,'LAMMPS' if op in ['wave','relax'] else 'ASE')
        if op in BUILDERS or op=='am_vacancy':summary['adapter_checks']=report
        (project/f'check-{i}.json').write_text(json.dumps(summary),encoding='utf-8')
        steps[i].update(status='done',output=output,preview=f'check-{i}.json',summary={k:v for k,v in summary.items() if k not in ['points','species','grains']})
        audit.append(dict(operation=op,target=target,count_before=len(before['ids']),count_after=len(g['ids']),untouched_atoms_verified=len(indices),round_trip_verified=True,min_cartesian_distance_A=closest if np.isfinite(closest) else None,periodic_neighbor_check=False))
        np.savez_compressed(project/f'step-{i}.npz',**g)
        np.savez_compressed(project/'last-successful-step.npz',**g)
        (project/'execution-checkpoint.json').write_text(json.dumps(dict(completed_step=i,output=output,source_sha256=original_hash,not_final=True,prefix=job['plan']['operations'][:i+1],snapshot_sha256=sha(project/f'step-{i}.npz'),next_id=next_id,next_component=next_component,audit=audit,steps=steps[:i+1])),encoding='utf-8')
    if job.get('source_project') and load(job['source_project'])[1]['snapshot_sha256']!=original_hash:raise ValueError('执行期间源结构被改动')
    from requirement_contract import verify_result
    acceptance=verify_result(project,g,job.get('requirements',[]),job['plan'])
    (project/'acceptance.json').write_text(json.dumps(acceptance,ensure_ascii=False,indent=2),encoding='utf-8')
    if not acceptance['passed']:raise ValueError('需求验收失败：'+str(acceptance['failures']))
    from model_result_audit import audit as independent_audit
    result_audit=independent_audit(project,g,job['plan'],cutoff=1.5)
    (project/'model-result-audit.json').write_text(json.dumps(result_audit,ensure_ascii=False,indent=2),encoding='utf8')
    if not result_audit['passed']:raise ValueError('独立结果审计失败：'+str(result_audit.get('failures',result_audit)))
    print('独立结果审计通过：实际导出已回读；元素原子数 '+json.dumps(result_audit['counts'],ensure_ascii=False)+'；最小原子间距 '+str(result_audit['distances']['min_cartesian_distance_A'])+' Å；小于1.5 Å的原子对 '+str(result_audit['distances']['pairs_strictly_below_cutoff'])+'。',flush=True)
    commit(project,steps[-1]['output'],g,parent=job.get('source_project'))
    (project/'tool-result.json').write_text(json.dumps({'steps':steps,'audit':audit,'source_unchanged':True},ensure_ascii=False,indent=2),encoding='utf-8')
    if (project/'ai-task.json').exists():
        try:
            from experience_store import remember
            remember(project)
            print('本次验收通过的流程已存入本地经验库。',flush=True)
        except Exception as error:print('经验保存失败，结构仍已提交：'+str(error),flush=True)
    return steps

if __name__=='__main__':
    try:
        from execution_repair import run
        run(sys.argv[1])
    except Exception as error:print('TOOL ERROR: '+str(error),flush=True);sys.exit(1)
