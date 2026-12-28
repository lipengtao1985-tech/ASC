"""Bounded geometry instruction set: no eval, exec, shell, imports or file paths in plans."""
import numpy as np
from scipy.spatial import cKDTree
from ase.build import bulk,nanotube,graphene,fcc111,fcc100,mx2,graphene_nanoribbon,molecule
from ase.data import atomic_numbers

BUILD={'ase_crystal','ase_nanotube','ase_graphene','ase_fcc111','ase_fcc100','ase_mx2','ase_nanoribbon','ase_cluster','ase_molecule','ovito_create_particles'}
EDIT={'crop_region','place_relative','clean_overlap'}
VEC={'type':'array','items':{'type':'number'},'minItems':3,'maxItems':3}
PARAMS={
 'repeat':VEC,
 'chirality':{'type':'array','items':{'type':'integer','minimum':0,'maximum':30},'minItems':2,'maxItems':2},
 'bond':{'type':'number','minimum':0.5,'maximum':3},
 'a':{'type':'number','minimum':1,'maximum':20},
 'side':{'type':'integer','enum':[-1,1]},
 'gap':{'type':'number','minimum':0,'maximum':100},
 'periodic':{'type':'boolean'},
 'axis':{'type':'string','enum':['x','y','z']},
 'element':{'type':'string','pattern':'^[A-Z][a-z]?$'},
 'size':{'type':'array','items':{'type':'integer','minimum':1,'maximum':40},'minItems':2,'maxItems':3},
 'vacuum':{'type':'number','minimum':0,'maximum':100},
 'center_from_step':{'type':'integer','minimum':0,'maximum':31},
 'lattice':{'type':'string','enum':['fcc','bcc','diamond','hcp','sc']},
 'c':{'type':'number','minimum':1,'maximum':30},
 'shape':{'type':'string','enum':['sphere','cylinder','box']},
 'keep':{'type':'string','enum':['inside','outside']},
 'extent':{'type':'array','items':{'type':'number','exclusiveMinimum':0,'maximum':10000},'minItems':3,'maxItems':3},
 'reference':{'type':'string','minLength':1,'maxLength':80},
 'cutoff':{'type':'number','exclusiveMinimum':0,'maximum':5},
 'length':{'type':'number','minimum':2,'maximum':500},
 'formula':{'type':'string','pattern':'^[A-Z][a-z]?([A-Z][a-z]?[0-9]?)+$','maxLength':12},
 'kind':{'type':'string','enum':['2H','1T']},
 'thickness':{'type':'number','minimum':0.1,'maximum':20},
 'ribbon_n':{'type':'integer','minimum':1,'maximum':40},
 'ribbon_m':{'type':'integer','minimum':1,'maximum':40},
 'ribbon_type':{'type':'string','enum':['zigzag','armchair']},
 'saturated':{'type':'boolean'},
 'cluster_layers':{'type':'array','items':{'type':'integer','minimum':1,'maximum':20},'minItems':3,'maxItems':3},
}
REQUIRED={'ase_crystal':{'element','lattice','a','repeat'},'ase_nanotube':{'chirality','length'},'ase_graphene':{'size'},'ase_fcc111':{'element','size'},'ase_fcc100':{'element','size'},'ase_mx2':set(),'ase_nanoribbon':{'ribbon_n','ribbon_m'},'ase_cluster':{'element'},'ase_molecule':set(),'ovito_create_particles':set(),'crop_region':{'shape','keep'},'place_relative':{'reference','axis','side','gap'},'clean_overlap':{'reference','cutoff'}}
ALLOWED={
 'ase_crystal':REQUIRED['ase_crystal']|{'c','periodic','gap','axis','side'},
 'ase_nanotube':REQUIRED['ase_nanotube']|{'bond','periodic','gap','axis','side'},
 'ase_graphene':REQUIRED['ase_graphene']|{'vacuum','periodic','gap','axis','side'},
 'ase_fcc111':REQUIRED['ase_fcc111']|{'a','vacuum','periodic','gap','axis','side'},
 'ase_fcc100':REQUIRED['ase_fcc100']|{'a','vacuum','periodic','gap','axis','side'},
 'ase_mx2':{'formula','kind','a','thickness','size','vacuum','periodic','gap','axis','side'},
 'ase_nanoribbon':REQUIRED['ase_nanoribbon']|{'ribbon_type','saturated','bond','vacuum','periodic','gap','axis','side'},
 'ase_cluster':REQUIRED['ase_cluster']|{'cluster_layers','a','gap','axis','side'},
 'ase_molecule':{'name','vacuum','periodic','gap','axis','side'},
 'ovito_create_particles':{'element','a','nx','periodic','gap','axis','side'},
 'crop_region':REQUIRED['crop_region']|{'radius','center','axis','extent','center_from_step'},
 'place_relative':REQUIRED['place_relative'],
 'clean_overlap':REQUIRED['clean_overlap'],
}
def fixed_center(project,step,target):
    from pathlib import Path
    with np.load(Path(project)/f'step-{step}.npz',allow_pickle=False) as data:
        mask=np.ones(len(data['ids']),bool) if target=='all' else data['components']==target
        positions=data['positions'][mask]
        if not len(positions):raise ValueError('固定中心引用的步骤没有该对象')
        return ((positions.min(0)+positions.max(0))/2).tolist()
RULES='''通用受限建模程序（逐步组合，不执行任意Python）：
ase_crystal(target=new,element元素符号,lattice=fcc/bcc/diamond/hcp/sc,a晶格常数Å,repeat三个整数,c仅hcp可选,periodic默认false)建立任意合法元素的指定晶格，晶格常数必须有来源，不凭空声称稳定相；常规晶胞用于fcc/bcc/diamond，hcp用六方晶胞。
ase_nanotube(target=new,chirality=[n,m],length目标长度Å,bond默认1.42,periodic默认false)创建开口单壁碳管，管轴z，按完整轴向周期取整。
ase_graphene(target=new,size=[nx,ny],vacuum默认15Å,periodic默认false)用ase.build.graphene生成单层石墨烯并加法向真空。
ase_fcc111(target=new,element,size=[nx,ny,nz],a可选,vacuum默认10Å,periodic默认false)用ase.build.fcc111生成(111)表面薄板。
ase_fcc100(target=new,element,size=[nx,ny,nz],a可选,vacuum默认10Å)用ase.build.fcc100生成(100)表面薄板。
ase_mx2(target=new,formula默认MoS2,kind=2H/1T默认2H,size默认[4,4,1],vacuum默认10Å)用ase.build.mx2生成MX2二维材料单层。
ase_nanoribbon(target=new,ribbon_n,ribbon_m,ribbon_type=zigzag/armchair,saturated默认false,vacuum)用ase.build.graphene_nanoribbon生成石墨烯纳米带。
ase_cluster(target=new,element,cluster_layers=[l100,l110,l111]默认[6,9,5],a可选)用ase.cluster.cubic.FaceCenteredCubic生成FCC纳米颗粒。
crop_region(target对象,shape=sphere/cylinder/box,keep=inside/outside,radius球/柱半径,axis圆柱轴默认z,extent盒三个边长,center可选默认目标包围盒中心)保留区域内/外原子。圆柱沿指定轴贯通。球粒、空心球、纳米线、孔洞和复杂形状可多次裁剪得到，其他对象不变。
place_relative(target对象,reference另一个对象,axis=x/y/z,side=+1/-1,gap表面间距Å)将目标在参考对象上方/旁边定位，横向中心对齐；计算实际表面间距，不猜坐标。仅非周期。
clean_overlap(target被清理对象,reference保持不变的另一个对象,cutoff阈值Å)只删除目标内离参考原子小于阈值的原子；不会修改参考对象。
创建操作可添加name字段给对象命名，例如name=gold_particle；后续target/reference直接用该名称或唯一元素名，不猜组件编号。两个同元素对象必须用不同name。多组件构造器的子对象通过元素名或name:Cu引用。全部步骤构成受限程序，可反复组合上述操作与已有工具。'''

def build(op,p):
    if op=='ase_crystal':
        if p['element'] not in atomic_numbers:raise ValueError('未知元素')
        if int(np.prod(p['repeat']))*8>500000:raise ValueError('单次晶体创建上限50万原子')
        kwargs=dict(a=p['a'])
        if p['lattice']=='hcp':
            if 'c' in p:kwargs['c']=p['c']
        elif 'c' in p:raise ValueError('参数c只用于hcp')
        else:kwargs['cubic']=True
        atoms=bulk(p['element'],p['lattice'],**kwargs).repeat(p['repeat'])
        atoms.pbc=p.get('periodic',False)
    elif op=='ase_nanotube':
        n,m=p['chirality']
        if not 1<=n<=30 or not 0<=m<=n:raise ValueError('碳管要求1<=n<=30且0<=m<=n')
        bond=p.get('bond',1.42);unit=nanotube(n,m,bond=bond)
        repeats=max(1,round(p['length']/unit.cell[2,2]));atoms=nanotube(n,m,length=repeats,bond=bond)
        atoms.center(vacuum=8,axis=(0,1));atoms.pbc=[False,False,p.get('periodic',False)]
        if not p.get('periodic',False):atoms.center(vacuum=4,axis=2)
    elif op=='ase_graphene':
        nx,ny=p['size'][:2]
        if not 1<=nx<=40 or not 1<=ny<=40:raise ValueError('石墨烯尺寸超限')
        atoms=graphene(size=(nx,ny,1))
        vac=p.get('vacuum',15.0)
        atoms.center(vacuum=(vac/2.0 if vac else 0.0), axis=2)
        atoms.pbc=[p.get('periodic',False),p.get('periodic',False),False]
    elif op=='ase_fcc111':
        if p['element'] not in atomic_numbers:raise ValueError('未知元素')
        size=tuple(p['size'][:3])
        if len(size)<3:raise ValueError('fcc111 需要 size=[nx,ny,nz]')
        if int(np.prod(size))*4>500000:raise ValueError('单次表面创建上限50万原子')
        kwargs={'size':size,'vacuum':p.get('vacuum',10.0)}
        if 'a' in p:kwargs['a']=p['a']
        atoms=fcc111(p['element'],**kwargs)
        atoms.pbc=[p.get('periodic',False),p.get('periodic',False),False]
    elif op=='ase_fcc100':
        if p['element'] not in atomic_numbers:raise ValueError('未知元素')
        size=tuple(p['size'][:3])
        if len(size)<3:raise ValueError('fcc100 需要 size=[nx,ny,nz]')
        if int(np.prod(size))*4>500000:raise ValueError('单次表面创建上限50万原子')
        kwargs={'size':size,'vacuum':p.get('vacuum',10.0)}
        if 'a' in p:kwargs['a']=p['a']
        atoms=fcc100(p['element'],**kwargs)
        atoms.pbc=[p.get('periodic',False),p.get('periodic',False),False]
    elif op=='ase_mx2':
        formula=p.get('formula','MoS2')
        size=tuple(p.get('size',[4,4,1])[:3])
        if len(size)<3:size=tuple(size)+(1,)*(3-len(size))
        kwargs={'formula':formula,'kind':p.get('kind','2H'),'size':size,'vacuum':p.get('vacuum',10.0)}
        if 'a' in p:kwargs['a']=p['a']
        if 'thickness' in p:kwargs['thickness']=p['thickness']
        atoms=mx2(**kwargs)
        if not p.get('periodic',False):atoms.pbc=[False,False,False]
    elif op=='ase_nanoribbon':
        n=int(p['ribbon_n']);m=int(p['ribbon_m'])
        kwargs={'type':p.get('ribbon_type','zigzag'),'saturated':bool(p.get('saturated',False))}
        if 'bond' in p:kwargs['C_C']=p['bond']
        if 'vacuum' in p:kwargs['vacuum']=p['vacuum']
        atoms=graphene_nanoribbon(n,m,**kwargs)
        if not p.get('periodic',False):atoms.pbc=[False,False,False]
    elif op=='ase_cluster':
        from ase.cluster.cubic import FaceCenteredCubic
        if p['element'] not in atomic_numbers:raise ValueError('未知元素')
        layers=[int(x) for x in p.get('cluster_layers',[6,9,5])]
        kwargs={}
        if 'a' in p:kwargs['latticeconstant']=p['a']
        atoms=FaceCenteredCubic(p['element'],[(1,0,0),(1,1,0),(1,1,1)],layers,**kwargs)
        atoms.pbc=[False,False,False]
        atoms.center(vacuum=5.0)
    elif op=='ase_molecule':
        name=p.get('name','H2O')
        atoms=molecule(name)
        atoms.center(vacuum=float(p.get('vacuum',5.0)))
        atoms.pbc=[False,False,False]
        return dict(positions=atoms.positions.copy(),species=np.array(atoms.get_chemical_symbols()),cell=np.column_stack([atoms.cell.array.T,np.zeros(3)]),pbc=np.array(atoms.pbc),components=np.ones(len(atoms),int)),dict(engine='ASE',operation=op,parameters=p,count=len(atoms),molecule=name)
    elif op=='ovito_create_particles':
        from ovito.data import DataCollection,Particles,ParticleType,SimulationCell
        from ase.data import atomic_masses
        element=p.get('element','Cu'); a=float(p.get('a',3.6)); nx=int(p.get('nx',3))
        if element not in atomic_numbers:raise ValueError('未知元素')
        if not 1<=nx<=12:raise ValueError('nx 超限')
        pts=[]
        for i in range(nx):
            for j in range(nx):
                for k in range(nx):
                    pts += [[i*a,j*a,k*a],[i*a+a/2,j*a+a/2,k*a],[i*a+a/2,j*a,k*a+a/2],[i*a,j*a+a/2,k*a+a/2]]
        pts=np.asarray(pts,float); margin=5.0; lo=pts.min(0)-margin; hi=pts.max(0)+margin
        positions=pts-lo; L=hi-lo
        return dict(positions=positions,species=np.array([element]*len(pts)),cell=np.column_stack([np.diag(L),np.zeros(3)]),pbc=np.array([False,False,False]),components=np.ones(len(pts),int)),dict(engine='OVITO',operation=op,parameters=p,count=len(pts),note='created via OVITO-style particle lattice (exported through ASC geometry)')
    else:
        raise ValueError('未知 ASE 几何操作：'+op)
    return dict(positions=atoms.positions.copy(),species=np.array(atoms.get_chemical_symbols()),cell=np.column_stack([atoms.cell.array.T,np.zeros(3)]),pbc=np.array(atoms.pbc),components=np.ones(len(atoms),int)),dict(engine='ASE',operation=op,parameters=p,count=len(atoms))

def apply(g,op,mask,p):
    positions=g['positions'];selected=positions[mask]
    report={'operation':op,'selected_before':int(mask.sum())}
    if op=='crop_region':
        center=np.array(p.get('center',(selected.min(0)+selected.max(0))/2));delta=positions-center
        if p['shape']=='sphere':inside=np.linalg.norm(delta,axis=1)<=p['radius']
        elif p['shape']=='cylinder':inside=np.linalg.norm(np.delete(delta,'xyz'.index(p.get('axis','z')),axis=1),axis=1)<=p['radius']
        else:inside=np.all(abs(delta)<=np.array(p['extent'])/2,axis=1)
        keep=~mask | (inside if p['keep']=='inside' else ~inside)
        report.update(center_A=center.tolist(),removed=int((~keep).sum()))
    else:
        ref=g['components']==p['reference']
        if not ref.any() or np.any(ref&mask):raise ValueError('参考对象必须存在且与目标不同')
        if op=='place_relative':
            if g['pbc'].any():raise ValueError('相对定位暂限非周期对象')
            xyz=positions[ref];axis='xyz'.index(p['axis']);side=p['side']
            delta=(xyz.min(0)+xyz.max(0)-selected.min(0)-selected.max(0))/2
            delta[axis]=xyz[:,axis].max()+p['gap']-selected[:,axis].min() if side==1 else xyz[:,axis].min()-p['gap']-selected[:,axis].max()
            positions[mask]+=delta
            measured=positions[mask,axis].min()-xyz[:,axis].max() if side==1 else xyz[:,axis].min()-positions[mask,axis].max()
            if not np.isclose(measured,p['gap'],atol=1e-8):raise ValueError('相对间距验收失败')
            # Finite common box contains all atoms after relocation.
            lo=positions.min(0)-3;hi=positions.max(0)+3;g['cell']=np.column_stack([np.diag(hi-lo),lo])
            report.update(measured_gap_A=float(measured),translation_A=delta.tolist());return report
        if g['pbc'].any():raise ValueError('跨周期重叠清理尚未支持，不能忽略周期像')
        distance=cKDTree(positions[ref]).query(positions[mask])[0]
        keep=np.ones(len(positions),bool);keep[np.where(mask)[0][distance<p['cutoff']]]=False
        report['removed']=int((~keep).sum())
    if not np.any(keep&mask):raise ValueError('操作将删除整个目标对象，请明确使用remove')
    for key in ['positions','species','ids','components']:g[key]=g[key][keep]
    report['selected_after']=int(np.sum(keep&mask));return report
