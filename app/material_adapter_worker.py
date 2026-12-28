"""Executed exclusively with materials-runtime Python (no OVITO/GUI imports)."""
import json,sys,importlib.metadata
from pathlib import Path
import numpy as np
from material_operations import MATERIALS

def crystal(material,a=None):
    from pymatgen.core import Structure,Lattice
    kind,default=MATERIALS[material];a=a or default
    if kind=='perovskite':return Structure(Lattice.cubic(a),['Sr','Ti','O','O','O'],[[0,0,0],[.5,.5,.5],[.5,.5,0],[.5,0,.5],[0,.5,.5]])
    group={'fcc':'Fm-3m','bcc':'Im-3m','diamond':'Fd-3m'}[kind]
    return Structure.from_spacegroup(group,Lattice.cubic(a),[material],[[0,0,0]])

def canonical(positions,vectors):
    q,r=np.linalg.qr(np.asarray(vectors).T);q=q@np.diag(np.where(np.diag(r)<0,-1.,1.))
    return np.asarray(positions)@q,np.asarray(vectors)@q

def fcc_ucell(material,a):
    import atomman as am
    cell=am.Box.cubic(a)
    basis=np.array([[0.,0.,0.],[0.,.5,.5],[.5,0.,.5],[.5,.5,0.]])
    return am.System(atoms=am.Atoms(pos=basis,atype=np.ones(4,dtype=int)),box=cell,scale=True,symbols=material)

def system_to_arrays(result, material_fallback=None):
    positions,vectors=canonical(result.atoms.pos-result.box.origin, result.box.vects)
    symbols=list(result.symbols) if getattr(result,'symbols',None) is not None else None
    if symbols and all(symbols):
        # atomman atype is 1-based into symbols
        atype=np.asarray(result.atoms.atype,dtype=int)
        species=np.array([str(symbols[i-1]) if 1<=i<=len(symbols) and symbols[i-1] else (material_fallback or 'X') for i in atype])
    else:
        species=np.array([material_fallback or 'X']*result.natoms)
    components=np.ones(result.natoms,dtype=int)
    pbc=np.asarray(result.pbc,dtype=bool)
    return positions, vectors, species, components, pbc

def build(op,p):
    audit={'engine':'atomman' if op.startswith('am_') else 'pymatgen','operation':op,'parameters':p}
    if op=='am_dislocation':
        import atomman as am
        import atomman.unitconvert as uc
        material=p['material'];kind,a=MATERIALS[material];a=p.get('a',a)
        if kind!='fcc':raise ValueError('当前atomman位错适配器仅验证了FCC的a/2<101>{111}')
        if material!='Al' and not all(k in p for k in ['C11','C12','C44']):raise ValueError('非Al位错必须给出材料弹性常数C11/C12/C44(GPa)，不能套用Al教学值')
        c=[p.get(k,v) for k,v in zip(['C11','C12','C44'],[105,70,45])]
        if c[0]<=c[1] or c[0]+2*c[1]<=0 or c[2]<=0:raise ValueError('弹性常数不满足立方晶体稳定条件')
        system=fcc_ucell(material,a)
        C=am.ElasticConstants(**{k:uc.set_in_units(v,'GPa') for k,v in zip(['C11','C12','C44'],c)})
        burgers=[.5,0,-.5];line=[.5,-1,.5] if p['character']=='edge' else burgers
        dislocation=am.defect.Dislocation(system,C,burgers,line,[1,1,1],conventional_setting='f')
        size=p.get('size',[20,50,50]);base,result=dislocation.monopole(amin=size[0],bmin=size[1],cmin=size[2],boundarywidth=0,return_base_system=True)
        positions,vectors,species,components,pbc=system_to_arrays(result, material)
        audit.update(character_angle=float(dislocation.dislsol.characterangle()),burgers_A=dislocation.dislsol.burgers.tolist(),max_displacement_A=float(np.linalg.norm(result.atoms.pos-base.atoms.pos,axis=1).max()),elastic_constants_GPa=c,elastic_constants_source='NIST Al tutorial defaults' if material=='Al' and not any(k in p for k in ['C11','C12','C44']) else 'user supplied',relaxed=False)
    elif op in ('am_free_surface','am_stacking_fault','am_point_defect'):
        import atomman as am
        material=p.get('material','Al');kind,a=MATERIALS[material];a=p.get('a',a)
        if kind!='fcc':raise ValueError('当前 atomman 表面/层错/点缺陷适配器仅验证了 FCC')
        ucell=fcc_ucell(material,a)
        miller=list(p.get('miller',[1,1,1]))
        sizemults=list(p.get('sizemults',[2,2,2]))
        vacuum=float(p.get('vacuum',10.0))
        if op=='am_free_surface':
            fs=am.defect.FreeSurface(hkl=miller, ucell=ucell, cutboxvector='c', conventional_setting='f')
            result=fs.surface(sizemults=sizemults, vacuumwidth=vacuum)
            positions,vectors,species,components,pbc=system_to_arrays(result, material)
            audit.update(miller=miller, sizemults=sizemults, vacuumwidth_A=vacuum, surfacearea_A2=float(fs.surfacearea))
        elif op=='am_stacking_fault':
            sf=am.defect.StackingFault(hkl=miller, ucell=ucell, cutboxvector='c', conventional_setting='f')
            base=sf.surface(sizemults=sizemults, vacuumwidth=vacuum)
            a1=float(p.get('a1',0.5)); result=sf.fault(a1=a1)
            positions,vectors,species,components,pbc=system_to_arrays(result, material)
            audit.update(miller=miller, sizemults=sizemults, vacuumwidth_A=vacuum, a1=a1, max_displacement_A=float(np.linalg.norm(result.atoms.pos-base.atoms.pos,axis=1).max()))
        else:
            repeats=list(p.get('repeat',[3,3,3]))
            if len(repeats)!=3:raise ValueError('repeat 需要三个整数')
            bulk=ucell.supersize(*[int(x) for x in repeats])
            ptd=p.get('ptd_type','db')
            if ptd=='i':
                pos=bulk.atoms.pos[0]+np.array([a/4,a/4,a/4])
                result=am.defect.point(bulk,'i',pos=pos.tolist())
            elif ptd=='s':
                sub=p.get('substitute','Ni')
                # two-species system for substitutional
                bulk2=am.System(atoms=am.Atoms(pos=bulk.atoms.pos, atype=np.ones(bulk.natoms,dtype=int)), box=bulk.box, pbc=bulk.pbc, symbols=[material, sub])
                result=am.defect.point(bulk2,'s',ptd_id=int(p.get('ptd_id',0)), atype=2)
            elif ptd=='db':
                db=list(p.get('db_vect',[0.5,0.5,0.5]))
                result=am.defect.point(bulk,'db',ptd_id=int(p.get('ptd_id',0)), db_vect=db)
            else:
                raise ValueError('ptd_type 仅支持 i/s/db（空位请用 am_vacancy）')
            positions,vectors,species,components,pbc=system_to_arrays(result, material)
            # for substitutional, prefer explicit symbols
            if ptd=='s':
                atype=np.asarray(result.atoms.atype,dtype=int)
                species=np.array([material if i==1 else p.get('substitute','Ni') for i in atype])
            audit.update(ptd_type=ptd, repeat=repeats, count_before=int(bulk.natoms))
    elif op=='pmg_molecule':
        from pymatgen.core import Molecule
        name=p.get('name','H2O')
        catalog={
            'H2O':(['O','H','H'],[[0.0,0.0,0.0],[0.9584,0.0,0.0],[-0.2392,0.9285,0.0]]),
            'CH4':(['C','H','H','H','H'],[[0,0,0],[1.09,0,0],[-0.363,1.027,0],[-0.363,-0.513,0.889],[-0.363,-0.513,-0.889]]),
            'NH3':(['N','H','H','H'],[[0,0,0],[0.94,0,0],[-0.47,0.814,0],[-0.47,-0.407,0.705]]),
            'CO2':(['C','O','O'],[[0,0,0],[1.16,0,0],[-1.16,0,0]]),
        }
        if name not in catalog:raise ValueError('pmg_molecule 当前内置分子：'+', '.join(sorted(catalog)))
        elements,coords=catalog[name]
        mol=Molecule(elements, coords)
        coords=np.asarray(mol.cart_coords,float); coords-=coords.mean(0)
        vac=float(p.get('vacuum',6.0))
        lo=coords.min(0)-vac; hi=coords.max(0)+vac
        positions=coords-lo; vectors=np.diag(hi-lo)
        species=np.array([str(s.specie) for s in mol]); components=np.ones(len(mol),dtype=int); pbc=np.array([False,False,False])
        audit.update(molecule=name, vacuum_A=vac, formula=mol.composition.formula)
    else:
        substrate=crystal(p['material'],p.get('a'))
        if op=='pmg_bulk':result=substrate
        elif op=='pmg_slab':
            from pymatgen.core.surface import SlabGenerator
            slabs=SlabGenerator(substrate,tuple(p['miller']),p.get('thickness',12),p.get('vacuum',12),center_slab=True).get_slabs()
            if not slabs:raise ValueError('没有可生成的表面终止方案')
            result=slabs[0];audit.update(termination_candidates=len(slabs),termination_selected=0,miller=p['miller'])
        elif op=='pmg_interface':
            from pymatgen.analysis.interfaces.coherent_interfaces import CoherentInterfaceBuilder
            from pymatgen.analysis.interfaces.zsl import ZSLGenerator
            film=crystal(p['film'],p.get('film_a'));limit=p.get('max_strain',.05)
            builder=CoherentInterfaceBuilder(substrate,film,tuple(p['film_miller']),tuple(p['miller']),zslgen=ZSLGenerator(max_area=p.get('max_area',100),max_length_tol=limit,max_angle_tol=.01))
            if not builder.terminations:raise ValueError('没有可用表面终止方案')
            result=None
            for candidate in builder.get_interfaces(builder.terminations[0],gap=p.get('gap',2),vacuum_over_film=p.get('vacuum',12),film_thickness=p.get('film_thickness',12),substrate_thickness=p.get('thickness',12),in_layers=False):
                strain=np.asarray(candidate.interface_properties['strain']);principal=np.linalg.eigvalsh(strain)
                if np.any(1+2*principal<=0):continue
                maximum=float(np.max(np.abs(np.sqrt(1+2*principal)-1)))
                if maximum<=limit+1e-8:result=candidate;audit.update(max_principal_strain=maximum,strain_measure='principal engineering strain; matrix is Green-Lagrange',selected_termination=list(builder.terminations[0]),strain=strain.tolist());break
            if result is None:raise ValueError('给定最大面积和应变范围内没有匹配界面；应调整晶面、面积上限或应变容差，不能伪造匹配')
        else:raise ValueError('Unknown builder')
        repeats=p.get('repeat',[4,4,4] if op=='pmg_bulk' else [2,2,1] if op=='pmg_slab' else [1,1,1])
        if len(result)*int(np.prod(repeats))>500000:raise ValueError('材料构造适配器单次上限50万原子，请之后分步扩胞')
        result.make_supercell(repeats)
        positions,vectors=canonical(result.cart_coords,result.lattice.matrix);species=np.array([str(s.specie) for s in result])
        components=np.array([1 if label=='substrate' else 2 for label in result.site_properties['interface_label']]) if op=='pmg_interface' else np.ones(len(result),dtype=int)
        pbc=[p.get('periodic',False)]*2+[p.get('periodic',False) if op=='pmg_bulk' else False]
        if op=='pmg_interface':
            actual_gap=float(positions[components==2,2].min()-positions[components==1,2].max());audit['measured_interface_gap_A']=actual_gap
            if abs(actual_gap-p.get('gap',2))>1e-5:raise ValueError('界面实际间距不符合要求')
    audit.update(count=len(positions),pbc=list(map(bool,pbc)),version=importlib.metadata.version(audit['engine']))
    return dict(positions=positions,species=species,cell=np.column_stack([vectors.T,np.zeros(3)]),pbc=np.array(pbc,dtype=bool),components=components),audit

def vacancy(g,p):
    import atomman as am
    names=sorted(set(g['species']));system=am.System(atoms=am.Atoms(pos=g['positions'],atype=np.array([names.index(x)+1 for x in g['species']]),old_id=g['ids']),box=am.Box(vects=g['cell'][:,:3].T,origin=g['cell'][:,3]),pbc=g['pbc'],symbols=names)
    center=p.get('center',((g['positions'].min(0)+g['positions'].max(0))/2).tolist());index=int(np.argmin(np.linalg.norm(g['positions']-center,axis=1)))
    result=am.defect.point(system,'v',ptd_id=index);keep=np.isin(g['ids'],np.asarray(result.atoms.old_id))
    if keep.sum()!=len(g['ids'])-1:raise ValueError('atomman空位原子数检查失败')
    output={k:(v[keep] if k in ['positions','species','ids','components'] else v) for k,v in g.items()}
    return output,dict(engine='atomman',operation='am_vacancy',removed_id=int(g['ids'][index]),count_before=len(keep),count_after=int(keep.sum()),version=am.__version__)

if __name__=='__main__':
    try:
        folder=Path(sys.argv[1]);request=json.loads((folder/'request.json').read_text(encoding='utf-8'))
        if request['op']=='am_vacancy':
            with np.load(folder/'input.npz',allow_pickle=False) as data:g={k:data[k] for k in data.files}
            result,audit=vacancy(g,request['params'])
        else:result,audit=build(request['op'],request['params'])
        np.savez(folder/'output.npz',**result);(folder/'audit.json').write_text(json.dumps(audit,indent=2,allow_nan=False),encoding='utf-8')
    except Exception as error:print('MATERIAL ADAPTER ERROR: '+str(error),flush=True);sys.exit(1)
