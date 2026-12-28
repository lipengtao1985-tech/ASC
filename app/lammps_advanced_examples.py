"""Original parameterized builders for the second collection of free LAMMPS topics.

Only the public topic index is referenced. Molecular and coarse-grained force
fields below are teaching models unless a specific installed potential is named.
"""
from __future__ import annotations

import itertools
import json
import math
import re
from pathlib import Path

import numpy as np

import lammps_classic_examples as base
from lammps_classic_examples import (
    Structure, bulk, lattice, centered, isolated, graphene, oriented, slab,
    merge, exact_assign, periodic_delta, fmt, FCC, DIAMOND,
)

SOURCE_URL = "https://mp.weixin.qq.com/s/z76FO493dqGBMqLn0DDzWQ"

# number, slug, title, family, description
ROWS = [
 (1,"cu_nemd","热导率模拟（NEMD）","nemd","Cu 两端施加冷热源，计算非平衡热流与温度梯度。"),
 (2,"graphene_emd","石墨烯热导率模拟（EMD）","emd","石墨烯平衡态热流涨落与 Green–Kubo 分析。"),
 (3,"graphene_tension","石墨烯单轴拉伸之deform方式","mapped","复用石墨烯单轴拉伸案例。"),
 (4,"al_graphene_sinter","Al/石墨烯复合物烧结（混合势）","interface","Al 纳米颗粒位于石墨烯上，使用混合势进行烧结。"),
 (5,"sic_crack","SiC拉伸下的裂纹扩展","crystal","含预制裂纹的 SiC 单轴拉伸。"),
 (6,"pe_tension","聚乙烯拉伸","polymer","聚乙烯链体系的单轴拉伸。"),
 (7,"polymer_break","聚合物断键拉伸","polymer","拉伸聚合物链，键长超过阈值时断开。"),
 (8,"pe_shear","聚乙烯PE剪切","polymer","聚乙烯链体系的剪切变形。"),
 (9,"ni_shear_slip","Ni剪切过程中位错滑移","crystal","Ni 剪切并输出中心对称参数以识别局部滑移。"),
 (10,"fe_triaxial","单晶Fe三向拉伸","crystal","BCC Fe 三个方向同时拉伸。"),
 (11,"ni_graphene_indent","Ni/石墨烯复合材料纳米压痕","interface","球形压头压入 Ni/石墨烯复合薄膜。"),
 (12,"cu111_surface","Cu(111)表面能的计算","energy","比较 Cu(111) 双表面薄膜与同原子数块体的能量。"),
 (13,"fe_lattice","计算Fe晶格常数","energy","扫描 BCC Fe 晶格常数并拟合能量最低值。"),
 (14,"cu_interstitial","Cu间隙原子形成能","energy","比较含八面体间隙原子的 Cu 与完整晶体能量。"),
 (15,"cu_vacancy","空位形成能","energy","比较含单空位的 Cu 与完整晶体能量。"),
 (16,"reax_hydrogen","ReaxFF氢气燃烧","reactive","H2/O2 混合气体高温反应，统计分子种类。"),
 (17,"reax_feoh3","ReaxFF Fe(OH)3高温反应","reactive","Fe(OH)3 团簇高温反应模拟。"),
 (18,"stacking_energy","堆垛层错能的计算","energy","比较含层错与无层错 Cu 薄膜的能量。"),
 (19,"obstacle_flow","流体绕过障碍物","fluid","Ar 流体绕过固定圆柱障碍物。"),
 (20,"reax_setup","反应力场reax/c设置","reactive","水分子体系的 ReaxFF 与电荷平衡设置。"),
 (21,"cnt_tension","CNT拉伸","carbon","单壁碳纳米管沿轴向拉伸。"),
 (22,"molecular_freefall","分子自由落体运动","molecular","CO2 分子在重力作用下自由下落并与底面碰撞。"),
 (23,"crosslinking","交联反应","polymer","聚合物链端在距离阈值内形成交联键。"),
 (24,"go_water","氧化石墨烯+水平衡","interface","含羟基的氧化石墨烯与水的平衡模拟。"),
 (25,"al_shock","Al冲击过程","crystal","Al 活塞高速冲击目标晶体。"),
 (26,"cu_compression","单晶Cu压缩","crystal","单晶 Cu 单轴压缩。"),
 (27,"al_polyurethane","Al/聚氨酯界面","interface","Al 基底与聚氨酯链组成的界面。"),
 (28,"ni_shear","Ni剪切模拟","crystal","单晶 Ni 的 xy 剪切。"),
 (29,"water_exfoliation","水分子剥离多层石墨烯","interface","水分子进入多层石墨烯间隙，辅助剥离上层。"),
 (30,"cual_diffusion","Cu/Al界面原子扩散","crystal","Cu/Al 界面升温并分别统计两相扩散。"),
 (31,"rigid_molecules","小分子刚体设置","molecular","依次演示 CO2 小分子的两种刚体积分设置。"),
 (32,"gcmc_ar","GCMC模拟","adsorption","Ar 原子的巨正则蒙特卡洛插入与删除。"),
 (33,"gcmc_graphene_water","石墨烯吸附水分子（GCMC）","adsorption","石墨烯表面巨正则吸附水分子。"),
 (34,"interface_energy","界面能的计算","energy","比较 Cu/Ni 界面与分离表面的能量。"),
 (35,"fe_cohesive","Fe内聚能的计算","energy","计算 BCC Fe 相对于孤立原子的内聚能。"),
 (36,"melting_coexistence","晶体材料熔点的模拟","crystal","Cu 固液共存模型，用于熔点附近的两相模拟。"),
 (37,"tip4p_evaporation","TIP4P水球蒸发","molecular","TIP4P 水滴高温蒸发。"),
 (38,"cu_ar_evaporation","Cu基底Ar蒸发","interface","Cu 基底上的 Ar 原子受热蒸发。"),
 (39,"co2_diffusion","CO2扩散模拟","molecular","CO2 气体扩散与均方位移统计。"),
 (40,"friction","施加载荷下的摩擦","crystal","上滑块在法向载荷下沿 Cu 基底滑动。"),
 (41,"batio3","BaTiO3钙钛矿铁电","ionic","BaTiO3 钙钛矿，Ti/O 初始反向位移并统计极化。"),
 (42,"nacl_melting","NaCl融化","ionic","NaCl 岩盐晶体升温熔化。"),
 (43,"water_slit","水分子在石墨烯狭缝中流动","interface","水分子在两层石墨烯狭缝中受驱流动。"),
 (44,"green_kubo","Green–Kubo热导模拟","emd","Cu 平衡态 Green–Kubo 热导率计算。"),
 (45,"filtration","薄膜渗透过滤（1）","membrane","压力驱动的 Ar/He 混合流体通过多孔膜。"),
 (46,"filtration_relax","薄膜渗透过滤（2）平衡弛豫","membrane","多孔膜与混合流体体系的平衡弛豫。"),
 (47,"filtration_porosity","薄膜渗透过滤（3）不同孔隙率","membrane","比较三种孔隙率薄膜的流体通过数量。"),
 (48,"casting","浇注过程的模拟","fluid","高温 Al 液滴落入容器并冷却。"),
 (49,"gcmc_cnt_water","GCMC模拟CNT吸附水分子","adsorption","碳纳米管内部巨正则吸附水分子。"),
 (50,"water_nucleation","气体环境下水分子形核","molecular","Ar 气体环境中的水分子聚集与团簇统计。"),
 (51,"laser_heating","激光加热案例","crystal","Cu 表面局部区域吸收能量，模拟激光加热。"),
 (52,"shot_peening","喷丸过程模拟","crystal","多个 Ni 球形颗粒高速撞击 Cu 表面。"),
 (53,"water_thermal","水分子热导模拟","nemd","水分子体系的非平衡热传导。"),
 (54,"fluid_flow","流体flow模拟","fluid","Ar 流体在平行板通道中的驱动流动。"),
 (55,"molecular_deposition_1","分子沉积模拟（1）","deposition","CO2 分子以垂直速度沉积到 Cu 基底。"),
 (56,"molecular_deposition_2","分子沉积模拟（2）","deposition","CH4 分子以倾斜速度沉积到 Cu 基底。"),
 (57,"ag_sintering","Ag球烧结模拟","crystal","两个 Ag 纳米球接触并升温烧结。"),
 (58,"adf","角度分布(ADF)","crystal","统计 Cu 晶体的局部角度分布函数。"),
 (59,"h2_compression","NPT系综H2压缩","molecular","H2 分子在 NPT 系综下受压压缩。"),
 (60,"grain_boundary","金属晶界生成","crystal","生成并弛豫 Cu 双晶晶界。"),
 (61,"random_collisions","小球随机碰撞","fluid","多个 Ar 原子以随机速度在封闭盒中碰撞。"),
 (62,"polymer_maze","聚合物链走迷宫","polymer","聚合物链在固定障碍柱之间受驱运动。"),
 (63,"gas_diffusion","气体扩散现象","fluid","初始分离的 Ar 与 He 气体相互扩散。"),
 (64,"liquid_rdf","液体平衡态RDF","fluid","高温 Ar 流体平衡后计算径向分布函数。"),
 (65,"au_melting","金球融化模拟","crystal","Au 球形纳米颗粒升温熔化。"),
 (66,"cluster_melting","团簇融化过程","crystal","小型 Cu 团簇升温熔化。"),
 (67,"c_si_deposition","C原子在Si基底沉积","deposition","C 原子沉积到 Si 基底。"),
 (68,"chain_addforce","addforce方法实现链的拉伸","polymer","对聚合物链两端施加反向力进行拉伸。"),
 (69,"cluster_analysis","团簇计算案例","crystal","识别分散 Cu 原子中的团簇并统计团簇大小。"),
 (70,"axis_rotation","小球绕固定轴旋转","crystal","Cu 小球绕固定 Z 轴旋转。"),
 (71,"coreshell_forcefield","Coreshell核壳模型力场","crystal","Ni/Cu 核壳颗粒的力场设置与热平衡。"),
 (72,"torsion","扭转模拟","crystal","Cu 纳米柱两端施加反向扭转。"),
 (73,"peg_water","水溶液中的聚乙二醇拉伸","polymer","水溶液中聚乙二醇链的拉伸。"),
 (74,"sic_binding","SiC结合能的计算","energy","计算 SiC 晶体相对于孤立 Si 和 C 原子的结合能。"),
 (75,"solution_shear","溶液剪切流动","molecular","NaCl 水溶液的剪切流动。"),
 (76,"pouring","原子倒入容器","fluid","Ar 原子在重力作用下倒入容器。"),
 (77,"monte_carlo","蒙特卡洛MC模拟","crystal","CuNi 合金原子交换蒙特卡洛与分子动力学。"),
 (78,"deposition","Deepseek实现lammps沉积模拟","mapped","复用原子沉积案例。"),
 (79,"graphene_cu_sinter","石墨烯/Cu纳米颗粒烧结","interface","Cu 纳米颗粒在石墨烯表面烧结。"),
 (80,"gcmc_graphene_methane","石墨烯吸附甲烷（GCMC）","adsorption","石墨烯表面巨正则吸附甲烷分子。"),
]

INDEX = []


def register_catalog():
    for number, slug, title, family, desc in ROWS:
        if family == "mapped":
            target = "lc_" + slug
            INDEX.append(dict(number=number, title=title, id=target, mapped=True))
        else:
            target = f"la_{number:02d}_{slug}"
            c = dict(number=number, id=target, slug=slug, title=title, kind="simulation",
                     description=desc, source_numbers=[number], related_model=None,
                     collection=2, source_url=SOURCE_URL, family=family)
            base.CATALOG.append(c)
            base.BY_ID[target] = c
            INDEX.append(dict(number=number, title=title, id=target, mapped=False))
        base.ALIASES[f"la_{number:02d}"] = INDEX[-1]["id"]


def rotation(rng):
    q = rng.normal(size=4)
    q /= np.linalg.norm(q)
    w, x, y, z = q
    return np.array([
        [1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)],
        [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)],
        [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)],
    ])


def molecule(kind):
    if kind in ("water", "tip4p"):
        angle = math.radians(104.52 if kind == "tip4p" else 109.47)
        bond = .9572 if kind == "tip4p" else 1.0
        q = .52 if kind == "tip4p" else .4238
        pos = [[0, 0, 0], [bond*math.sin(angle/2), bond*math.cos(angle/2), 0],
               [-bond*math.sin(angle/2), bond*math.cos(angle/2), 0]]
        return dict(pos=np.array(pos), sp=["O","H","H"], q=[-2*q,q,q],
                    bonds=[(0,1),(0,2)], angles=[(1,0,2)])
    if kind == "co2":
        return dict(pos=np.array([[0.,0,0],[1.16,0,0],[-1.16,0,0]]), sp=["C","O","O"],
                    q=[.7,-.35,-.35], bonds=[(0,1),(0,2)], angles=[(1,0,2)])
    if kind == "h2":
        return dict(pos=np.array([[-.37,0,0],[.37,0,0]]), sp=["H","H"], q=[0,0],
                    bonds=[(0,1)], angles=[])
    if kind == "o2":
        return dict(pos=np.array([[-.605,0,0],[.605,0,0]]), sp=["O","O"], q=[0,0],
                    bonds=[(0,1)], angles=[])
    if kind == "ch4":
        v = np.array([[1,1,1],[1,-1,-1],[-1,1,-1],[-1,-1,1]],float)
        v *= 1.09 / math.sqrt(3)
        return dict(pos=np.vstack([[0,0,0],v]), sp=["C","H","H","H","H"],
                    q=[-.24,.06,.06,.06,.06], bonds=[(0,i) for i in range(1,5)],
                    angles=[(i,0,j) for i,j in itertools.combinations(range(1,5),2)])
    raise ValueError(kind)


class Assembly:
    def __init__(self, box, pbc=(True,True,True), initial=None):
        self.box = np.array(box,float)
        self.pbc = tuple(pbc)
        self.pos, self.sp, self.groups = [], [], []
        self.q, self.mol = [], []
        self.bonds, self.angles = [], []
        self.bond_types, self.angle_types = [], []
        self.nmol = 0
        self.meta = {}
        if initial is not None:
            self.box = initial.box.copy()
            self.pbc = initial.pbc
            self.add(initial.pos, initial.sp.tolist(), initial.groups.tolist())

    def add(self, pos, sp, group="matrix", q=None, bonds=(), angles=(), molecular=False):
        pos = np.asarray(pos,float).reshape(-1,3)
        n = len(pos)
        start = len(self.pos)
        sp = [sp]*n if isinstance(sp,str) else list(sp)
        groups = [group]*n if isinstance(group,str) else list(group)
        if molecular:
            self.nmol += 1
        self.pos.extend(pos.tolist())
        self.sp.extend(sp)
        self.groups.extend(groups)
        self.q.extend([0.0]*n if q is None else list(q))
        self.mol.extend([self.nmol if molecular else 0]*n)
        for i,j in bonds:
            length = float(np.linalg.norm(pos[i]-pos[j]))
            pair = tuple(sorted((sp[i],sp[j])))
            spec = (pair, round(length,3))
            if spec not in self.bond_types:
                self.bond_types.append(spec)
            self.bonds.append((self.bond_types.index(spec)+1,start+i,start+j))
        for i,j,k in angles:
            u, v = pos[i]-pos[j], pos[k]-pos[j]
            angle = math.degrees(math.acos(float(np.clip(np.dot(u,v)/(np.linalg.norm(u)*np.linalg.norm(v)),-1,1))))
            spec = round(angle,2)
            if spec not in self.angle_types:
                self.angle_types.append(spec)
            self.angles.append((self.angle_types.index(spec)+1,start+i,start+j,start+k))
        return list(range(start,start+n))

    def moladd(self, kind, center, rng=None, group=None, rotate=True):
        m = molecule(kind)
        p = m["pos"].copy()
        if rng is not None and rotate:
            p = p @ rotation(rng).T
        return self.add(p+np.asarray(center),m["sp"],group or kind,m["q"],m["bonds"],m["angles"],True)

    def finish(self, molecular=True):
        meta = dict(self.meta)
        if molecular:
            meta["topology"] = dict(molecules=np.array(self.mol,int), bonds=self.bonds, angles=self.angles,
                                    bond_types=self.bond_types, angle_types=self.angle_types)
        if molecular or any(abs(x)>0 for x in self.q):
            meta["charges"] = np.array(self.q,float)
        return Structure(self.pos,self.sp,self.box,self.pbc,self.groups,meta)


def sites(lo, hi, spacing=3.4):
    axes = []
    for a,b in zip(lo,hi):
        count = max(1,int(math.floor((b-a)/spacing))+1)
        width = (count-1)*spacing
        mid = (a+b)/2
        axes.append(mid-width/2+np.arange(count)*spacing)
    return [np.array(x,float) for x in itertools.product(*axes)]


def fill(a, kind, count, lo, hi, rng, spacing=3.4, group=None, predicate=None, candidates=None):
    pts = sites(lo,hi,spacing) if candidates is None else list(candidates)
    if predicate:
        pts = [p for p in pts if predicate(p)]
    if len(pts) < count:
        raise ValueError(f"无法放置 {count} 个 {kind} 分子，可用位置 {len(pts)}")
    # Spread molecules over the available volume.
    order = np.linspace(0,len(pts)-1,count).astype(int) if count else []
    for i in order:
        a.moladd(kind,pts[int(i)],rng,group=group)
    return a


def chain_geometry(kind="pe", n=10):
    if kind == "pe":
        sp = ["C"]*n
    elif kind == "peg":
        sp = [["C","C","O"][i%3] for i in range(n)]
    elif kind == "pu":
        # Simplified united-atom urethane repeat: -C-C-O-C(=O)-N-C-
        sp = [["C","C","O","C","N","C"][i%6] for i in range(n)]
    else:
        raise ValueError(kind)
    pos = [[0.,0.,0.]]
    for i in range(1,n):
        length = 1.43 if "O" in (sp[i-1],sp[i]) else 1.53
        dx = length*math.sin(math.radians(112/2))
        dy = length*math.cos(math.radians(112/2))
        pos.append([pos[-1][0]+dx, dy if i%2 else 0.,0.])
    pos = np.array(pos,float)
    pos -= pos.mean(0)
    bonds = [(i,i+1) for i in range(n-1)]
    angles = [(i,i+1,i+2) for i in range(n-2)]
    return pos,sp,bonds,angles


def add_chain(a, kind, center, n=10, ends=False):
    pos,sp,bonds,angles = chain_geometry(kind,n)
    groups = ["polymer"]*n
    if ends:
        groups[0] = "end_a"
        groups[-1] = "end_b"
    ids = a.add(pos+np.asarray(center),sp,groups,bonds=bonds,angles=angles,molecular=True)
    if kind == "pu":
        # Add carbonyl oxygen to each urethane carbonyl carbon.
        for j in range(3,n,6):
            p = pos[j]+np.asarray(center)+[0,0,1.23]
            # Appending bonded atoms requires a consistent molecule id; update below.
            oid = a.add([p],"O","polymer",molecular=False)[0]
            a.mol[oid] = a.mol[ids[j]]
            spec = (("C","O"),1.23)
            if spec not in a.bond_types:
                a.bond_types.append(spec)
            a.bonds.append((a.bond_types.index(spec)+1,ids[j],oid))
    return ids


def sphere(element, radius, a, kind="fcc"):
    q = centered([2*radius]*3,a,kind)
    return q[np.linalg.norm(q,axis=1)<=radius]


def nanotube(nx=6, ny=4):
    g = graphene(nx,ny)
    circ = g.box[0]
    radius = circ/(2*np.pi)
    angle = 2*np.pi*g.pos[:,0]/circ
    center = radius+8
    pos = np.column_stack([center+radius*np.cos(angle),center+radius*np.sin(angle),g.pos[:,1]])
    return Structure(pos,"C",[2*center,2*center,g.box[1]],(False,False,True),["carbon"]*len(pos),
                     dict(radius=radius))


def sic(n=(3,3,3)):
    a0 = 4.36
    cells = np.array(list(itertools.product(*[range(k) for k in n])),float)
    p = ((cells[:,None,:]+DIAMOND[None,:,:])*a0).reshape(-1,3)
    sp = np.tile(np.array(["Si"]*4+["C"]*4),len(cells))
    return Structure(p,sp,np.array(n)*a0)


def rocksalt(n=3,a=5.64):
    p,sp = [],[]
    for i,j,k in itertools.product(range(2*n),repeat=3):
        p.append(np.array([i,j,k])*a/2)
        sp.append("Na" if (i+j+k)%2==0 else "Cl")
    return Structure(p,sp,[n*a]*3)


def mark_fixed(s, mask, group="fixed"):
    s.groups[np.asarray(mask,bool)] = group
    split = list(s.meta.get("split_groups",[]))
    if group not in split:
        split.append(group)
    s.meta["split_groups"] = split


def split(s,*groups):
    current = list(s.meta.get("split_groups",[]))
    for g in groups:
        if g not in current:
            current.append(g)
    s.meta["split_groups"] = current
    return s


def substrate_with_particle(element, a, k, particle=True):
    g = graphene(max(5,int(round(7*k))),max(3,int(round(4*k))))
    g.pos[:,2] = 5.0
    g.groups[:] = "fixed"
    g.box[2] = 32
    g.pbc = (True,True,True)
    if particle:
        radius = 4.5*k
        q = sphere(element,radius,a)
        q += [g.box[0]/2,g.box[1]/2,8.3-q[:,2].min()]
        merge(g,q,element,"particle")
    return split(g,"fixed","particle")


def membrane(porosity_index=1,k=1.0):
    # A porous wall made of fixed carbon atoms.
    lx=ly=18.0*k
    spacing=2.5
    nx=int(round(lx/spacing))
    pts=[]
    radius=[2.5,4.0,5.5][porosity_index]*k
    for i,j,l in itertools.product(range(nx),range(nx),range(2)):
        x=(i+.5)*lx/nx
        y=(j+.5)*ly/nx
        if math.hypot(x-lx/2,y-ly/2)>radius:
            pts.append([x,y,18+l*2.0])
    return Structure(pts,"C",[lx,ly,40],(True,True,False),["fixed"]*len(pts),
                     dict(split_groups=["fixed"],pore_radius=radius))


def _build_structure(c,p):
    name=c["slug"]
    k=float(p["size_scale"])
    rng=np.random.default_rng(int(p["random_seed"]))
    def r(n,minimum=2):
        return max(minimum,int(round(n*k)))

    if name in ("cu_nemd","water_thermal"):
        if name=="cu_nemd":
            return bulk("Cu",(r(8),3,3))
        a=Assembly([24*k,12*k,12*k])
        pts=sites([1.5,1.5,1.5],a.box-1.5,3.1)
        for pt in pts:
            a.moladd("water",pt,rng)
        return a.finish()
    if name=="graphene_emd":
        g=graphene(r(6),r(4)); g.pbc=(True,True,True)
        return g
    if name in ("al_graphene_sinter","graphene_cu_sinter"):
        return substrate_with_particle("Al" if name=="al_graphene_sinter" else "Cu",
                                       4.05 if name=="al_graphene_sinter" else 3.615,k)
    if name=="sic_crack":
        s=sic((r(4),r(4),2))
        crack=(s.pos[:,0]<s.box[0]*.45)&(np.abs(s.pos[:,1]-s.box[1]*.5)<1.5)
        s.meta["removed_atoms"]=int(crack.sum())
        return s.subset(~crack)
    if name in ("ni_shear_slip","ni_shear"):
        return bulk("Ni",(r(4),)*3,3.52)
    if name in ("fe_triaxial","fe_lattice","fe_cohesive"):
        return bulk("Fe",(r(3),)*3,2.866,"bcc")
    if name in ("cu_compression","green_kubo","adf"):
        return bulk("Cu",(r(4),)*3)
    if name=="cu111_surface":
        s=oriented("fcc",(r(6),r(2),r(3)))
        s.meta["reference_box"]=s.box.tolist()
        s.pos[:,2]+=8
        s.box[2]+=16
        return s
    if name in ("cu_interstitial","cu_vacancy"):
        s=bulk("Cu",(r(4),)*3)
        center=s.box/2
        if name=="cu_vacancy":
            idx=int(np.argmin(np.linalg.norm(s.pos-center,axis=1)))
            mask=np.ones(len(s.pos),bool); mask[idx]=False
            s.subset(mask)
        else:
            merge(s,[center+[3.615/2,0,0]],"Cu","interstitial")
        return s
    if name=="stacking_energy":
        c0=base.BY_ID["lc_stacking_fault"]
        return base.build_structure(c0,base.defaults(c0["id"])|{"size_scale":k})
    if name=="cnt_tension":
        s=nanotube(r(6),r(4))
        return s

    if name in ("pe_tension","polymer_break","pe_shear","crosslinking","chain_addforce","polymer_maze"):
        n=10
        if name=="crosslinking":
            a=Assembly([24,20,16])
            for j,y in enumerate([4.,8.,12.,16.]):
                add_chain(a,"pe",[12.+(0 if j%2==0 else 0),y,8],n=10,ends=True)
            # Arrange alternating chain orientations so reactive ends approach each other.
            # The chains above are parallel; add short neighboring chains near their ends.
            return finish_crosslink(a)
        if name=="chain_addforce":
            a=Assembly([40,16,16],(False,False,False))
            add_chain(a,"pe",[20,8,8],n=12,ends=True)
            s=a.finish()
            return split(s,"end_a","end_b")
        if name=="polymer_maze":
            a=Assembly([36,24,12],(True,False,False))
            add_chain(a,"pe",[10,12,6],n=10,ends=True)
            pts=[]
            for x in [19.,27.]:
                for y in [3.,6.,9.,15.,18.,21.]:
                    for z in [3.,6.,9.]:
                        pts.append([x,y,z])
            a.add(pts,"Ni","fixed")
            s=a.finish()
            return split(s,"fixed","end_a","end_b")
        a=Assembly([24*k,16*k,12*k])
        for y,z in itertools.product([4.,8.,12.],[3.,7.]):
            add_chain(a,"pe",[a.box[0]/2,y*k,z*k],n=n)
        return a.finish()

    if name=="peg_water":
        a=Assembly([32,18,18])
        add_chain(a,"peg",[16,9,9],n=12,ends=True)
        polymer=np.array(a.pos)
        pts=sites([1.5,1.5,1.5],a.box-1.5,3.5)
        pts=[pt for pt in pts if np.min(np.linalg.norm(polymer-pt,axis=1))>3.2]
        fill(a,"water",min(70,len(pts)),None,None,rng,candidates=pts)
        return split(a.finish(),"end_a","end_b")

    if name=="ni_graphene_indent":
        s=slab("Ni",(r(5),r(5),3),3.52,top=20)
        mark_fixed(s,s.pos[:,2]<4.8)
        # Graphene sheet strained to the Ni lateral cell.
        g=graphene(max(2,int(round(s.box[0]/2.4595))),max(2,int(round(s.box[1]/4.26))))
        g.pos[:,0]*=s.box[0]/g.box[0]
        g.pos[:,1]*=s.box[1]/g.box[1]
        g.pos[:,2]=s.pos[:,2].max()+3.2
        merge(s,g.pos,"C","graphene")
        s.meta["surface_z"]=float(s.pos[:,2].max())
        return split(s,"fixed","graphene")

    if name=="interface_energy":
        s=bulk("Cu",(r(4),r(4),6),3.57)
        s.sp[s.pos[:,2]>=s.box[2]/2]="Ni"
        s.groups[s.pos[:,2]>=s.box[2]/2]="upper"
        s.groups[s.pos[:,2]<s.box[2]/2]="lower"
        s.box[2]+=16
        s.pos[:,2]+=8
        return s

    if name=="cual_diffusion":
        s=bulk("Cu",(r(4),r(4),6),3.83)
        s.sp[s.pos[:,2]>=s.box[2]/2]="Al"
        return s

    if name=="reax_hydrogen":
        a=Assembly([16*k]*3)
        pts=sites([2,2,2],a.box-2,3.5)
        rng.shuffle(pts)
        for i in range(12):
            a.moladd("h2" if i<8 else "o2",pts[i],rng)
        return reactive(a)
    if name=="reax_feoh3":
        a=Assembly([20,20,20])
        # Two Fe(OH)3 units, with tetrahedral-like arrangement around each Fe.
        for center in ([8.,10,10],[12.5,10,10]):
            center=np.array(center)
            a.add([center],"Fe","iron")
            for v in ([[1,0,0],[-.5,.866,0],[-.5,-.866,0]] if center[0]<10 else [[0,1,0],[0,-1,0],[1,0,0]]):
                v=np.asarray(v,float)
                o=center+1.95*v
                a.add([o],"O","hydroxyl")
                a.add([o+.97*v],"H","hydroxyl")
        return reactive(a)
    if name=="reax_setup":
        a=Assembly([14*k]*3)
        fill(a,"water",16,[2,2,2],a.box-2,rng,spacing=3.2)
        return reactive(a)

    if name in ("molecular_freefall","rigid_molecules","co2_diffusion"):
        a=Assembly([20*k,20*k,30 if name=="molecular_freefall" else 20*k],
                   (False,False,False) if name=="molecular_freefall" else (True,True,True))
        lo=[3,3,15] if name=="molecular_freefall" else [2,2,2]
        fill(a,"co2",12 if name!="rigid_molecules" else 6,lo,a.box-2,rng,spacing=4.2)
        return a.finish()

    if name=="tip4p_evaporation":
        a=Assembly([30,30,30])
        pts=sites([9,9,9],[21,21,21],3.0)
        pts=[pt for pt in pts if np.linalg.norm(pt-15)<=5.5]
        fill(a,"tip4p",len(pts),None,None,rng,candidates=pts)
        return a.finish()

    if name in ("go_water","water_exfoliation","water_slit"):
        layers=3 if name=="water_exfoliation" else (2 if name=="water_slit" else 1)
        g=graphene(r(6),r(4),layers)
        g.pos[:,2]-=12
        g.pos[:,2]+=5
        g.box[2]=32
        g.pbc=(True,True,True)
        if name=="water_exfoliation":
            # Expand interlayer spacing to accommodate water molecules.
            for layer in range(layers):
                mask=np.isclose(g.pos[:,2],5+layer*3.35)
                g.pos[mask,2]=5+layer*7.0
                g.groups[mask]="fixed" if layer==0 else ("upper" if layer==layers-1 else "middle")
        elif name=="water_slit":
            g.pos[np.isclose(g.pos[:,2],8.35),2]=19
            g.groups[:]="fixed"
        else:
            g.groups[:]="fixed"
        a=Assembly(g.box,g.pbc,g)
        if name=="go_water":
            # Hydroxyl groups attached above selected carbon atoms.
            for idx in range(0,len(g.pos),12):
                cp=g.pos[idx]
                o=cp+[0,0,1.43]
                h=o+[.76,0,.60]
                a.add([o,h],["O","H"],"hydroxyl",q=[-.6,.3],bonds=[(0,1)],molecular=True)
            lo,hi=8.5,19
        elif name=="water_exfoliation":
            lo,hi=8.5,15.5
        else:
            lo,hi=8.5,15.5
        pts=sites([1.5,1.5,lo],[a.box[0]-1.5,a.box[1]-1.5,hi],3.2)
        existing=np.asarray(a.pos)
        pts=[pt for pt in pts if np.min(np.linalg.norm(existing-pt,axis=1))>2.8]
        fill(a,"water",min(36,len(pts)),None,None,rng,candidates=pts)
        s=a.finish()
        return split(s,"fixed",*(["upper","middle"] if name=="water_exfoliation" else []))

    if name=="al_polyurethane":
        s=slab("Al",(r(5),r(5),2),4.05,top=20)
        mark_fixed(s,s.pos[:,2]<5)
        a=Assembly(s.box,s.pbc,s)
        z=s.pos[:,2].max()+3.5
        for y in [s.box[1]*.3,s.box[1]*.7]:
            add_chain(a,"pu",[s.box[0]/2,y,z],n=12)
        return split(a.finish(),"fixed")

    if name in ("gcmc_ar","gcmc_graphene_water","gcmc_cnt_water","gcmc_graphene_methane"):
        if name=="gcmc_ar":
            a=Assembly([18*k]*3)
            a.add([[6*k,6*k,6*k],[12*k,6*k,6*k],[6*k,12*k,12*k],[12*k,12*k,12*k]],"Ar","gas")
            return split(a.finish(),"gas")
        if name=="gcmc_cnt_water":
            t=nanotube(r(8),r(4))
            t.groups[:]="fixed"
            a=Assembly(t.box,t.pbc,t)
            a.moladd("water",t.box/2,rng,group="water")
            s=a.finish(); s.meta["radius"]=t.meta["radius"]
            return split(s,"fixed")
        g=graphene(r(6),r(4))
        g.pos[:,2]=4
        g.box[2]=24
        g.pbc=(True,True,True)
        g.groups[:]="fixed"
        a=Assembly(g.box,g.pbc,g)
        kind="water" if name=="gcmc_graphene_water" else "ch4"
        a.moladd(kind,[g.box[0]/2,g.box[1]/2,8],rng,group=kind)
        return split(a.finish(),"fixed")

    if name=="al_shock":
        s=bulk("Al",(3,3,r(10)),4.05)
        s.groups[s.pos[:,2]<4.05]="piston"
        return split(s,"piston")

    if name=="cu_ar_evaporation":
        s=slab("Cu",(r(4),r(4),2),top=22)
        mark_fixed(s,s.pos[:,2]<4.8)
        z=s.pos[:,2].max()
        pts=sites([1,1,z+3.2],[s.box[0]-1,s.box[1]-1,z+6.8],3.6)
        merge(s,pts,"Ar","gas")
        return split(s,"fixed","gas")

    if name=="friction":
        s=bulk("Cu",(r(5),r(5),4))
        lower=s.pos[:,2]<3.615*2
        s.groups[lower]="lower"
        s.groups[~lower]="upper"
        # Separate the two blocks slightly to create a sliding interface.
        s.pos[~lower,2]+=.8
        s.box[2]+=12
        s.pos[:,2]+=3
        s.pbc=(True,True,False)
        s.groups[(s.pos[:,2]<4.8)]="fixed"
        return split(s,"fixed","upper")

    if name=="batio3":
        a0=4.00
        pts=[]; sp=[]; qs=[]
        basis=[("Ba",[0,0,0],2),("Ti",[.5,.5,.5],4),
               ("O",[.5,.5,0],-2),("O",[.5,0,.5],-2),("O",[0,.5,.5],-2)]
        n=r(3)
        for cell in itertools.product(range(n),repeat=3):
            for el,b,q in basis:
                pos=(np.array(cell)+b)*a0
                if el=="Ti": pos[2]+=.12
                if el=="O": pos[2]-=.04
                pts.append(pos);sp.append(el);qs.append(q)
        return Structure(pts,sp,[n*a0]*3,meta=dict(charges=np.array(qs,float)))
    if name=="nacl_melting":
        s=rocksalt(r(3))
        s.meta["charges"]=np.where(s.sp=="Na",1.,-1.)
        return s

    if name in ("filtration","filtration_relax","filtration_porosity"):
        s=membrane(int(p.get("porosity",1)),k)
        pts=sites([1.5,1.5,23],[s.box[0]-1.5,s.box[1]-1.5,35],3.5)
        rng.shuffle(pts)
        pts=pts[:48]
        sp=["Ar" if i%2==0 else "He" for i in range(len(pts))]
        for el in ("Ar","He"):
            merge(s,[pt for pt,e in zip(pts,sp) if e==el],el,"fluid")
        return split(s,"fixed","fluid")

    if name in ("obstacle_flow","fluid_flow","polymer_maze"):
        box=np.array([32.,20.,12.])*k
        pts=sites([1.5,1.5,1.5],box-1.5,3.8)
        center=box/2
        obstacle=[]
        if name=="obstacle_flow":
            for z in np.arange(1,box[2],2.5):
                for ang in np.linspace(0,2*np.pi,12,endpoint=False):
                    obstacle.append([center[0]+3.2*math.cos(ang),center[1]+3.2*math.sin(ang),z])
            pts=[pt for pt in pts if np.hypot(pt[0]-center[0],pt[1]-center[1])>5.5]
        a=Assembly(box,(True,False,True) if name=="fluid_flow" else (True,True,True))
        a.add(pts,"Ar","fluid")
        if obstacle:
            a.add(obstacle,"Ni","fixed")
        return split(a.finish(molecular=False),"fluid","fixed")

    if name in ("casting","pouring"):
        box=np.array([26.,26.,38.])
        if name=="casting":
            q=sphere("Al",5.5*k,4.05)
            q += [13,13,20]
            return Structure(q,"Al",box,(False,False,False))
        q,_=lattice((4,4,4),3.8)
        q += [13-q[:,0].max()/2,13-q[:,1].max()/2,15]
        return Structure(q,"Ar",box,(False,False,False))

    if name=="water_nucleation":
        a=Assembly([26*k]*3)
        pts=sites([2,2,2],a.box-2,4.0)
        rng.shuffle(pts)
        for pt in pts[:20]:
            a.moladd("water",pt,rng)
        a.add(pts[20:40],"Ar","gas")
        return a.finish()

    if name in ("laser_heating","shot_peening"):
        s=slab("Cu",(r(6),r(6),3),top=22)
        mark_fixed(s,s.pos[:,2]<4.8)
        if name=="shot_peening":
            z=float(s.pos[:,2].max())
            for j,(fx,fy) in enumerate([(.3,.3),(.7,.7)]):
                q=sphere("Ni",3.2*k,3.52)
                q += [s.box[0]*fx,s.box[1]*fy,z+3.0-q[:,2].min()+j*1.0]
                merge(s,q,"Ni","projectile")
            split(s,"projectile")
        return s

    if name in ("molecular_deposition_1","molecular_deposition_2"):
        s=slab("Cu",(r(4),r(4),2),top=20)
        mark_fixed(s,s.pos[:,2]<4.8)
        a=Assembly(s.box,s.pbc,s)
        kind="co2" if name=="molecular_deposition_1" else "ch4"
        z=float(s.pos[:,2].max())
        pts=sites([2,2,z+4],[s.box[0]-2,s.box[1]-2,z+8],4.5)
        for pt in pts[:8]:
            a.moladd(kind,pt,rng,group="deposit")
        return split(a.finish(),"fixed")

    if name=="c_si_deposition":
        s=bulk("Si",(3,3,2),5.431,"diamond")
        s.pos[:,2]+=3
        s.box[2]+=20
        s.pbc=(True,True,False)
        mark_fixed(s,s.pos[:,2]<5.8)
        s.meta["surface_z"]=float(s.pos[:,2].max())
        s.meta["extra_types"]=[("C","deposit")]
        return split(s,"fixed","deposit")

    if name=="ag_sintering":
        q=sphere("Ag",5.5*k,4.09)
        p1=q.copy();p2=q.copy()
        p1[:,0]-=5.5*k+1.2
        p2[:,0]+=5.5*k+1.2
        return isolated(np.vstack([p1,p2]),"Ag",groups=["particle_1"]*len(q)+["particle_2"]*len(q))
    if name=="h2_compression":
        a=Assembly([20*k]*3)
        fill(a,"h2",24,[2,2,2],a.box-2,rng,spacing=4)
        return a.finish()
    if name=="grain_boundary":
        a0=3.615
        s=bulk("Cu",(r(6),r(6),3))
        # Build a bicrystal by rotating the two halves in opposite directions.
        half=s.box[0]/2
        left=s.pos[:,0]<half
        center=np.array([0,s.box[1]/2])
        pts=[]; groups=[]
        for side,angle in [(0,12.),(1,-12.)]:
            theta=math.radians(angle)
            rot=np.array([[math.cos(theta),-math.sin(theta)],[math.sin(theta),math.cos(theta)]])
            big,_=lattice((r(6)*3,r(6)*3,3))
            big[:,:2]-=np.array([r(6)*3*a0/2,r(6)*3*a0/2])
            big[:,:2]=big[:,:2]@rot.T
            big[:,:2]+=s.box[:2]/2
            mask=(big[:,0]>=side*half)&(big[:,0]<(side+1)*half)&(big[:,1]>=0)&(big[:,1]<s.box[1])
            pts.extend(big[mask].tolist());groups.extend([f"grain_{side+1}"]*int(mask.sum()))
        s=Structure(pts,"Cu",s.box,groups=groups)
        # Remove atoms too close across grain boundaries.
        base.remove_core_overlaps(s,2.0)
        return s
    if name in ("random_collisions","gas_diffusion","liquid_rdf"):
        if name=="liquid_rdf":
            return bulk("Ar",(r(4),)*3,5.3)
        box=np.array([30.,16.,16.])*k
        pts=sites([1.5,1.5,1.5],box-1.5,3.8)
        if name=="gas_diffusion":
            left=[pt for pt in pts if pt[0]<box[0]/2]
            right=[pt for pt in pts if pt[0]>=box[0]/2]
            a=Assembly(box)
            a.add(left,"Ar","gas1");a.add(right,"He","gas2")
            return a.finish(molecular=False)
        return Structure(pts,"Ar",box,(False,False,False))
    if name in ("au_melting","cluster_melting","axis_rotation"):
        el,a0,rad=("Au",4.08,6.) if name=="au_melting" else ("Cu",3.615,4.2 if name=="cluster_melting" else 6.)
        return isolated(sphere(el,rad*k,a0),el)
    if name=="cluster_analysis":
        a=Assembly([36,24,24])
        for j,center in enumerate([[8,8,8],[24,8,12],[16,18,17]]):
            a.add(sphere("Cu",(3.0+j)*k,3.615)+center,"Cu",f"cluster_{j+1}")
        a.add([[30,20,5],[4,20,20]],"Cu","isolated")
        return a.finish(molecular=False)
    if name=="coreshell_forcefield":
        c0=base.BY_ID["lc_hexa_core_shell"]
        s=base.build_structure(c0,base.defaults(c0["id"])|{"size_scale":k})
        return s
    if name=="torsion":
        q=centered([12*k,12*k,22*k])
        q=q[(np.hypot(q[:,0],q[:,1])<=6*k)&(np.abs(q[:,2])<=11*k)]
        s=isolated(q,"Cu")
        lo,hi=s.pos[:,2].min(),s.pos[:,2].max()
        s.groups[s.pos[:,2]<lo+2.0]="bottom"
        s.groups[s.pos[:,2]>hi-2.0]="top"
        return split(s,"bottom","top")
    if name=="solution_shear":
        a=Assembly([20*k,20*k,20*k])
        pts=sites([1.5,1.5,1.5],a.box-1.5,3.3)
        rng.shuffle(pts)
        for pt in pts[:64]:
            a.moladd("water",pt,rng)
        a.add(pts[64:68],"Na","ion",q=[1]*4)
        a.add(pts[68:72],"Cl","ion",q=[-1]*4)
        return a.finish()
    if name=="monte_carlo":
        s=bulk("Cu",(r(4),)*3,3.57)
        s.sp=exact_assign(len(s.pos),["Cu","Ni"],[1,1],rng)
        return s
    if name=="melting_coexistence":
        s=bulk("Cu",(3,3,r(8)))
        upper=s.pos[:,2]>=s.box[2]/2
        s.pos[upper]+=rng.normal(0,.28,size=(int(upper.sum()),3))
        s.groups[upper]="liquid"
        return s
    if name=="sic_binding":
        return sic((2,2,2))
    raise ValueError("未定义进阶案例："+name)


def build_structure(c,p):
    s=_build_structure(c,p)
    for component in ("water","deposit","ch4","fluid"):
        if component in set(s.groups.tolist()):
            split(s,component)
    if c["slug"] in ("cu_ar_evaporation","laser_heating"):
        mask=s.sp=="Cu"
        s.meta["surface_z"]=float(s.pos[mask,2].max())
    if any(g in ("polymer","end_a","end_b") for g in set(s.groups.tolist())):
        s.meta["united_atom"]=True
    return s


def finish_crosslink(a):
    # Rebuild with chains arranged end-to-end in pairs.
    b=Assembly([32,20,16])
    for j,y in enumerate([5.,10.,15.]):
        add_chain(b,"pe",[9.0,y,8],n=8,ends=True)
        add_chain(b,"pe",[20.5,y,8],n=8,ends=True)
    return split(b.finish(),"end_a","end_b")


def reactive(a):
    s=a.finish(molecular=False)
    s.meta["charges"]=np.zeros(len(s.pos))
    s.meta["reactive"]=True
    return s


def ids_where(keys, predicate):
    return [i for i,(el,g) in enumerate(keys,1) if predicate(el,g)]


def group_by(keys, name, predicate):
    ids=ids_where(keys,predicate)
    if not ids:
        raise ValueError("缺少原子组："+name)
    return f"group {name} type "+" ".join(map(str,ids))


def molecular_lj(el,g=""):
    if el=="O": return .0067,3.166
    if el=="H": return .0001,1.0
    if el=="C": return .0040,3.5
    if el=="N": return .0074,3.25
    if el=="Na": return .0056,2.35
    if el=="Cl": return .0043,4.40
    if el=="He": return .00088,2.556
    if el=="Ar": return .0104,3.405
    if el=="Ba": return .01,3.8
    return base.lj_parameters(el)


def generic_pairs(keys, charged=False, cutoff=8.0):
    style="lj/cut/coul/cut" if charged else "lj/cut"
    lines=[f"pair_style {style} {fmt(cutoff)}"]
    for i,(ei,gi) in enumerate(keys):
        for j in range(i,len(keys)):
            ej,gj=keys[j]
            a,sa=molecular_lj(ei,gi); b,sb=molecular_lj(ej,gj)
            if ei==ej and ei=="H":
                a,sa=.0001,1.0
            lines.append(f"pair_coeff {i+1} {j+1} {fmt(math.sqrt(a*b))} {fmt((sa+sb)/2)}")
    return lines


def bonded_lines(s):
    t=s.meta.get("topology")
    if t is None:
        return []
    lines=["bond_style harmonic","angle_style harmonic",
           "special_bonds lj 0.0 0.0 0.5 coul 0.0 0.0 0.5"]
    for i,(pair,length) in enumerate(t["bond_types"],1):
        lines.append(f"bond_coeff {i} 12.0 {fmt(length)}")
    for i,angle in enumerate(t["angle_types"],1):
        lines.append(f"angle_coeff {i} 1.5 {fmt(angle)}")
    if not t["bond_types"]:
        lines.append("bond_coeff 1 12.0 1.0")
    if not t["angle_types"]:
        lines.append("angle_coeff 1 1.5 109.47")
    return lines


def hybrid_carbon(keys,pot):
    """Combine a metal EAM or LJ description with Tersoff carbon/silicon."""
    elements=[el for el,_ in keys]
    if not pot.available("SiC.tersoff"):
        pot.description="通用 Lennard-Jones 演示势（非定量材料势）"
        return generic_pairs(keys)
    pot.copy("SiC.tersoff")
    metals=set(el for el in elements if el not in ("C","Si","O","H","Ar","He"))
    metal_spec=None
    if len(metals)==1:
        metal=next(iter(metals))
        candidates={"Cu":("eam/alloy","Cu_mishin1.eam.alloy"),
                    "Al":("eam/alloy","AlCu.eam.alloy"),
                    "Ni":("eam/alloy","CuNi.eam.alloy")}
        if metal in candidates and pot.available(candidates[metal][1]):
            metal_spec=candidates[metal]
    charged=False
    ljstyle="lj/cut"
    styles=["tersoff"]
    lines=[]
    mapping=" ".join(el if el in ("C","Si") else "NULL" for el in elements)
    if metal_spec:
        styles.insert(0,metal_spec[0])
        pot.copy(metal_spec[1])
    lines.append("pair_style hybrid/overlay "+" ".join(styles)+" lj/cut 6.0")
    if metal_spec:
        lines.append(f"pair_coeff * * {metal_spec[0]} {metal_spec[1]} "+
                     " ".join(el if el in metals else "NULL" for el in elements))
    lines.append(f"pair_coeff * * tersoff SiC.tersoff {mapping}")
    for i,(ei,gi) in enumerate(keys):
        for j in range(i,len(keys)):
            ej,gj=keys[j]
            a,sa=molecular_lj(ei,gi); b,sb=molecular_lj(ej,gj)
            eps=math.sqrt(a*b); sig=(sa+sb)/2
            if metal_spec and ei in metals and ej in metals:
                eps=0.0
            if ei in ("C","Si") and ej in ("C","Si") and i==j:
                eps=0.0
            # Avoid duplicating strong intramolecular interactions; LJ remains weak for carbon.
            lines.append(f"pair_coeff {i+1} {j+1} lj/cut {fmt(eps)} {fmt(sig)}")
    pot.description="hybrid/overlay: "+(metal_spec[1]+" + " if metal_spec else "")+"SiC.tersoff + 通用 LJ"
    return lines+["pair_modify shift yes"]


def write_molecule_file(path,kind,keys,group):
    m=molecule(kind)
    lines=["ASC molecule template","",f"{len(m['sp'])} atoms",f"{len(m['bonds'])} bonds",
           f"{len(m['angles'])} angles","","Coords",""]
    for i,p in enumerate(m["pos"],1):
        lines.append(f"{i} "+" ".join(fmt(v) for v in p))
    lines += ["","Types",""]
    for i,el in enumerate(m["sp"],1):
        t=ids_where(keys,lambda e,g:e==el and (g==group or g==""))
        if not t:
            t=ids_where(keys,lambda e,g:e==el)
        lines.append(f"{i} {t[0]}")
    lines += ["","Charges",""]
    for i,q in enumerate(m["q"],1):
        lines.append(f"{i} {fmt(q)}")
    lines += ["","Bonds",""]
    # Bond and angle type numbering is supplied by the caller through the same ordering.
    return lines,m


def molecule_template(s,keys,pot,kind,group):
    path=pot.out/(kind+".molecule")
    lines,m=write_molecule_file(path,kind,keys,group)
    t=s.meta["topology"]
    for i,(a,b) in enumerate(m["bonds"],1):
        length=float(np.linalg.norm(m["pos"][a]-m["pos"][b]))
        spec=(tuple(sorted((m["sp"][a],m["sp"][b]))),round(length,3))
        bt=t["bond_types"].index(spec)+1
        lines.append(f"{i} {bt} {a+1} {b+1}")
    lines += ["","Angles",""]
    for i,(a,b,c) in enumerate(m["angles"],1):
        u=m["pos"][a]-m["pos"][b]; v=m["pos"][c]-m["pos"][b]
        angle=math.degrees(math.acos(float(np.clip(np.dot(u,v)/(np.linalg.norm(u)*np.linalg.norm(v)),-1,1))))
        at=t["angle_types"].index(round(angle,2))+1
        lines.append(f"{i} {at} {a+1} {b+1} {c+1}")
    base.write_text(path,"\n".join(lines)+"\n")
    return path.name


def static_script(c,s,keys,pot,label):
    """Create an independent energy-evaluation input for a reference structure."""
    # Reference files are written into a temporary subdirectory, then moved.
    temp=pot.out/("_"+label)
    temp.mkdir(exist_ok=True)
    k2,_,style=base.write_structure(temp,base.normalize(s))
    target=pot.out/(label+".lmp")
    (temp/"initial.lmp").replace(target)
    import shutil
    shutil.rmtree(temp)
    lines=["clear","units metal",f"atom_style {style}","boundary "+" ".join("p" if x else "f" for x in s.pbc),
           f"read_data {target.name}"]
    lines += forcefield(c,s,k2,pot)
    lines += ["run 0",f'print "ASC_ENERGY {label} $(pe:%.12g) $(atoms) $(vol:%.12g)" append energies.dat',
              f'print "ASC_DONE" ']
    return lines


def forcefield(c,s,keys,pot):
    name=c["slug"]
    if s.meta.get("reactive"):
        ff="ffield.reax.Fe_O_C_H" if name=="reax_feoh3" else "ffield.reax.cho"
        if pot.available(ff):
            pot.copy(ff)
            style="reaxff"
            pot.description=f"{style}: {ff} (real units)"
            return [f"pair_style {style} NULL",f"pair_coeff * * {ff} "+" ".join(el for el,_ in keys),
                    f"fix charges all qeq/{style} 1 0.0 10.0 1.0e-6 {style}"]
        pot.description="通用 Lennard-Jones 演示势；未使用反应力场，不能描述化学反应"
        return generic_pairs(keys)
    if name=="tip4p_evaporation":
        pot.description="TIP4P 水模型（截断库仑相互作用）"
        lines=["pair_style lj/cut/tip4p/cut 1 2 1 1 0.15 8.0"]
        for i in range(1,3):
            for j in range(i,3):
                lines.append(f"pair_coeff {i} {j} "+("0.00674 3.154" if i==j==1 else "0.0 1.0"))
        return lines
    if name in ("batio3","nacl_melting"):
        pot.description="简化带电 Lennard-Jones + 截断库仑势（教学演示，非定量离子势）"
        return generic_pairs(keys,charged=True,cutoff=8.0)
    if name in ("sic_crack","sic_binding","cnt_tension","graphene_emd"):
        return base.carbon_potential(keys,pot,cross=False)
    if name in ("al_graphene_sinter","graphene_cu_sinter","ni_graphene_indent","water_exfoliation","c_si_deposition"):
        return hybrid_carbon(keys,pot)
    if s.meta.get("topology") is not None:
        charged=bool(np.any(np.abs(s.meta.get("charges",np.zeros(1)))>0))
        pot.description="柔性分子模型：谐振子键/角 + 通用 LJ"+(" + 截断库仑势" if charged else "")+"（教学演示）"
        return generic_pairs(keys,charged=charged)
    if any(el in ("Ar","He") for el,_ in keys):
        pot.description="Lennard-Jones 流体/气体模型"
        return generic_pairs(keys,cutoff=8.0)+["pair_modify shift yes"]
    return base.metal_or_lj(keys,pot)


def simulation(c,s,keys,p,pot):
    name=c["slug"]
    n=int(p["run_steps"]); seed=int(p["random_seed"])
    every=max(1,n//4)
    run=f"run {n}"
    style="full" if s.meta.get("topology") is not None else ("charge" if "charges" in s.meta else "atomic")
    dt=.00025 if s.meta.get("reactive") else (.0005 if style=="full" or "C" in set(s.sp) else .001)
    L=base.header(c,s,style,dt)
    L+=forcefield(c,s,keys,pot)
    L+=bonded_lines(s)
    cx,cy,cz=(s.box/2).tolist()
    fixed=base.group_types(keys,"fixed")
    if fixed:
        L += [base.define_group(keys,"fixed"),"group mobile subtract all fixed",
              "velocity fixed set 0 0 0","fix hold fixed setforce 0 0 0"]
        mob="mobile"
    else:
        mob="all"
    temp=300
    if name in ("reax_hydrogen","reax_feoh3"): temp=2000
    if name=="liquid_rdf": temp=120
    if name in ("obstacle_flow","fluid_flow","random_collisions","gas_diffusion","gcmc_ar"): temp=100
    L += base.velocity(mob,temp,seed)
    L += ["thermo_style custom step atoms temp pe ke etotal press vol lx ly lz",
          f"thermo {every}","thermo_modify lost error flush yes"]
    elements=" ".join(el for el,_ in keys)
    L += [f"dump trajectory all custom {every} trajectory.lammpstrj id type element xu yu zu",
          "dump_modify trajectory sort id element "+elements]
    B=[]
    for component in ("fluid","water","deposit","ch4"):
        ids=ids_where(keys,lambda e,g,component=component:g==component)
        if ids:
            L.append(f"group {component} type "+" ".join(map(str,ids)))
    def nv(t1=300,t2=None,g=None):
        return base.nvt(g or mob,t1,t2)
    def save(label,cols,file):
        return f"fix {label} all ave/time {every} 1 {every} {cols} file {file}"

    if name in ("cu_nemd","water_thermal"):
        lx=s.box[0]
        B=[f"region hotregion block {fmt(lx*.2)} {fmt(lx*.3)} INF INF INF INF units box",
           f"region coldregion block {fmt(lx*.7)} {fmt(lx*.8)} INF INF INF INF units box",
           "group hot region hotregion","group cold region coldregion",
           "fix integ all nve",
           f"fix hotbath hot langevin 400 400 0.1 {seed+1}",
           f"fix coldbath cold langevin 300 300 0.1 {seed+2}",
           f"compute bins all chunk/atom bin/1d x lower {fmt(lx/10)} units box",
           "compute localke all ke/atom",
           f"fix profile all ave/chunk {every} 1 {every} bins c_localke file temperature_profile.dat",
           "compute hottemp hot temp","compute coldtemp cold temp",
           save("temps","c_hottemp c_coldtemp","thermal.dat"),run]
    elif name in ("graphene_emd","green_kubo"):
        B=["fix integ all nve","compute keatom all ke/atom","compute peatom all pe/atom",
           "compute stressatom all stress/atom NULL virial",
           "compute flux all heat/flux keatom peatom stressatom",
           "variable jx equal c_flux[1]/vol","variable jy equal c_flux[2]/vol","variable jz equal c_flux[3]/vol",
           "fix fluxlog all ave/time 1 1 1 v_jx v_jy v_jz file heat_flux.dat",run]
    elif name in ("al_graphene_sinter","graphene_cu_sinter","ag_sintering"):
        B=[nv(300,700),run,"unfix integ",nv(700,400),run]
    elif name in ("sic_crack","pe_tension","polymer_break","peg_water"):
        if name=="polymer_break":
            B += ["fix breaking all bond/break 1 1 1.60"]
        if name=="peg_water":
            B += [base.define_group(keys,"enda","end_a"),base.define_group(keys,"endb","end_b"),
                  "fix pulla enda addforce -0.15 0 0","fix pullb endb addforce 0.15 0 0",nv(),run]
        else:
            rate = 1.5 if name=="polymer_break" else 0.01
            B += [nv(),f"fix stretch all deform 1 x erate {fmt(rate)} units box remap x",run]
    elif name in ("pe_shear","ni_shear","ni_shear_slip","solution_shear"):
        L.insert(next(i for i,line in enumerate(L) if line.startswith("read_data "))+1,"change_box all triclinic")
        B += ["compute deformtemp all temp/deform",
              "fix integ all nvt temp 300 300 0.1","fix_modify integ temp deformtemp",
              "fix shear all deform 1 xy erate 0.01 units box remap v",run]
        if name=="ni_shear_slip":
            B += ["compute csp all centro/atom fcc","run 0",
                  "write_dump all custom centrosymmetry.lammpstrj id type x y z c_csp modify sort id"]
    elif name=="fe_triaxial":
        B=[nv(),"fix stretch all deform 1 x erate 0.01 y erate 0.01 z erate 0.01 units box remap x",run]
    elif name=="cu_compression":
        B=[nv(),"fix compress all deform 1 x erate -0.01 units box remap x",run]
    elif name=="cnt_tension":
        B=[nv(),"fix stretch all deform 1 z erate 0.01 units box remap x",run]
    elif name=="ni_graphene_indent":
        z=float(s.pos[:,2].max())
        B=[f"variable iz equal {fmt(z+4)}-0.05*step",
           f"fix press mobile indent 10 sphere {fmt(cx)} {fmt(cy)} v_iz 4 units box",
           nv(),save("forces","v_iz f_press[3]","indentation.dat"),run]
    elif name in ("cu111_surface","fe_cohesive","sic_binding","cu_interstitial","cu_vacancy","stacking_energy","interface_energy"):
        B=["run 0",f'print "ASC_ENERGY main $(pe:%.12g) $(atoms) $(vol:%.12g)" file energies.dat',
           "min_style cg","minimize 1.0e-6 1.0e-8 30 300",
           'print "ASC_RELAXED main $(pe:%.12g) $(atoms) $(vol:%.12g)" append energies.dat']
        write_references(c,s,p,pot)
    elif name=="fe_lattice":
        B=["run 0",'print "ASC_SCAN 1.0 $(pe:%.12g) $(lx:%.12g)" file energies.dat']
        # Each scan restores the original box through absolute final dimensions.
        for scale in [.96,.98,1.0,1.02,1.04]:
            lengths=s.box*scale
            B += [f"change_box all x final 0 {fmt(lengths[0])} y final 0 {fmt(lengths[1])} z final 0 {fmt(lengths[2])} remap",
                  "run 0",f'print "ASC_SCAN {scale} $(pe:%.12g) $(lx:%.12g)" append energies.dat']
    elif s.meta.get("reactive"):
        B=[nv(temp,temp),
           f"fix species all reaxff/species {every} 1 {every} species.dat",run]
    elif name in ("obstacle_flow","fluid_flow"):
        if name=="fluid_flow":
            B += ["fix walls all wall/reflect ylo EDGE yhi EDGE"]
        B += ["fix drive fluid addforce 0.0005 0 0","fix integ fluid nve",
              f"fix bath fluid langevin 100 100 0.5 {seed+1}",
              f"compute bins fluid chunk/atom bin/1d y lower {fmt(s.box[1]/8)} units box",
              f"fix flow all ave/chunk {every} 1 {every} bins vx density/number file flow_profile.dat",run]
    elif name=="molecular_freefall":
        B=["velocity all set 0 0 0","fix gravity all addforce 0 0 -0.001",
           "fix bottom all wall/reflect zlo 2.0","fix integ all nve",
           "variable zcom equal zcm(all,z)","compute zcenter all com",
           save("height","c_zcenter[3]","height.dat"),run]
    elif name=="crosslinking":
        a=base.group_types(keys,"end_a")[0]; b=base.group_types(keys,"end_b")[0]
        bt=len(s.meta["topology"]["bond_types"])
        # Crosslinks reuse an existing carbon-carbon bond type.
        cc=next(i for i,(pair,_) in enumerate(s.meta["topology"]["bond_types"],1) if pair==("C","C"))
        B=[f"fix crosslink all bond/create 5 {a} {b} 3.0 {cc} iparam 2 {a} jparam 2 {b} molecule inter",
           nv(),"variable bond_count equal count(all,bonds)",run]
        # LAMMPS has no count(all,bonds); replace below.
        B=[x for x in B if not x.startswith("variable bond_count")]
        B.insert(-1,'print "ASC_CROSSLINK initial bonds: '+str(len(s.meta["topology"]["bonds"]))+'"')
    elif name in ("go_water","al_polyurethane"):
        B=[nv(),run]
    elif name=="al_shock":
        B=[base.define_group(keys,"piston"),"group target subtract all piston",
           "velocity piston set 0 0 15","fix holdpiston piston setforce 0 0 0",
           "fix move_piston piston move linear 0 0 15 units box",
           "fix integ target nve",run]
    elif name=="water_exfoliation":
        B=[base.define_group(keys,"upper"),"fix peel upper addforce 0 0 0.01",nv(),run]
    elif name=="cual_diffusion":
        B=[group_by(keys,"copper",lambda e,g:e=="Cu"),group_by(keys,"aluminum",lambda e,g:e=="Al"),
           "compute msda copper msd","compute msdb aluminum msd",nv(600,900),
           save("diffusion","c_msda[4] c_msdb[4]","diffusion.dat"),run]
    elif name=="rigid_molecules":
        B=["fix rigid1 all rigid/small molecule",run,"unfix rigid1",
           "fix rigid2 all rigid/nvt/small molecule temp 300 300 0.1",run]
    elif name in ("gcmc_ar","gcmc_graphene_water","gcmc_cnt_water","gcmc_graphene_methane"):
        if name=="gcmc_ar":
            B=[base.define_group(keys,"gas"),
               f"fix insert gas gcmc 1 5 5 1 {seed+1} 100 -0.10 0.2 full_energy",
               nv(100,100,"gas")]
        else:
            kind="ch4" if name=="gcmc_graphene_methane" else "water"
            group=kind
            B=[group_by(keys,"gas",lambda e,g:g==group)]
            filename=molecule_template(s,keys,pot,kind,group)
            B.append(f"molecule adsorbate {filename}")
            if name=="gcmc_cnt_water":
                B.append(f"region insert cylinder z {fmt(cx)} {fmt(cy)} {fmt(max(1,s.meta['radius']-3))} 0 {fmt(s.box[2])} units box")
            else:
                B.append(f"region insert block 0.5 {fmt(s.box[0]-0.5)} 0.5 {fmt(s.box[1]-0.5)} 7 {fmt(s.box[2]-3)} units box")
            B += [f"fix insert gas gcmc 1 3 3 0 {seed+1} 300 -0.5 0.2 mol adsorbate region insert full_energy",
                  nv(300,300,"gas")]
        B += ["variable gas_count equal count(gas)",save("adsorption","v_gas_count","adsorption.dat"),run]
    elif name=="melting_coexistence":
        B=[nv(1300),run]
    elif name=="tip4p_evaporation":
        B=["fix shakewater all shake 1.0e-4 20 100 b 1 a 1",nv(600),
           "compute clusters all cluster/atom 3.5",run]
    elif name=="cu_ar_evaporation":
        B=[base.define_group(keys,"gas"),nv(500),
           f"region vapor block INF INF INF INF {fmt(s.meta['surface_z']+8)} INF units box",
           "variable vapor_count equal count(gas,vapor)",
           save("evap","v_vapor_count","evaporation.dat"),run]
    elif name=="co2_diffusion":
        B=[nv(),"compute diffusion all msd com yes",save("diffusion","c_diffusion[4]","msd.dat"),run]
    elif name=="friction":
        B=[base.define_group(keys,"upper"),"group lower subtract all upper fixed",
           "fix load upper addforce 0 0 -0.002",
           "fix slide upper addforce 0.001 0 0",
           nv(), "compute uppervel upper com",
           save("frictionlog","c_uppervel[1] c_uppervel[3]","friction.dat"),run]
    elif name=="batio3":
        B=[nv(),"variable pz atom q*z","compute polarization all reduce sum v_pz",save("polar","c_polarization","polarization.dat"),run]
    elif name=="nacl_melting":
        B=[nv(300,1800),run]
    elif name=="water_slit":
        B=["fix drive water addforce 0.0003 0 0",nv(),run]
    elif name in ("filtration","filtration_relax","filtration_porosity"):
        B=["fix walls all wall/reflect zlo 1.0 zhi 39.0"]
        if name!="filtration_relax":
            B += ["velocity fluid set 0 0 -100 units box","fix drive fluid addforce 0 0 -0.02"]
        # Driven filtration uses NVE so that a thermostat does not remove the flow.
        integration=nv(100) if name=="filtration_relax" else f"fix integ {mob} nve"
        duration=run if name=="filtration_relax" else f"run {n*4}"
        B += [integration,"region permeate block INF INF INF INF 0 17 units box",
              "variable passed equal count(fluid,permeate)",
              save("permeation","v_passed","filtration.dat"),duration]
        if name=="filtration_porosity":
            write_filtration_variants(c,s,p,pot)
    elif name in ("casting","pouring"):
        B=["fix walls all wall/reflect xlo 2 xhi 24 ylo 2 yhi 24 zlo 2 zhi 37"]
        if name=="casting":
            B += ["fix gravity all addforce 0 0 -0.01",nv(1200,400),run]
        else:
            B += ["fix gravity all addforce 0 0 -0.001",nv(100),run]
    elif name=="water_nucleation":
        B=[group_by(keys,"oxygen",lambda e,g:e=="O"),
           "compute clusters oxygen cluster/atom 3.5",nv(300,250),run,
           "write_dump oxygen custom clusters.lammpstrj id type x y z c_clusters modify sort id"]
    elif name=="laser_heating":
        z=float(s.pos[:,2].max())
        B=[f"region laser cylinder z {fmt(cx)} {fmt(cy)} 5 {fmt(z-5)} {fmt(z+1)} units box",
           "group laser_region region laser","group heated intersect mobile laser_region",
           "fix heatin heated heat 1 0.02",
           "fix integ mobile nve",
           "compute heatedtemp heated temp",save("laserlog","c_heatedtemp","laser.dat"),run]
    elif name=="shot_peening":
        B=[base.define_group(keys,"projectile"),"velocity projectile set 0 0 -30 units box",
           "fix integ mobile nve",run]
    elif name in ("molecular_deposition_1","molecular_deposition_2"):
        B=[group_by(keys,"deposit",lambda e,g:g=="deposit"),
           "velocity deposit set "+("0 0 -8" if name=="molecular_deposition_1" else "5 0 -8")+" units box",
           nv(),run]
    elif name=="c_si_deposition":
        z=float(s.pos[:,2].max())
        t=ids_where(keys,lambda e,g:e=="C")[0]
        B=[f"region insert block 1 {fmt(s.box[0]-1)} 1 {fmt(s.box[1]-1)} {fmt(z+3)} {fmt(z+5)} units box",
           f"fix dep mobile deposit 6 {t} {max(1,n//8)} {seed+1} region insert near 1.8 vz -5 -4 units box",
           nv(),run]
    elif name=="adf":
        B=[nv(),"compute angles all adf 90 1 1 1 0.0 3.2 0.0 3.2 ordinate degree",
           f"fix angleslog all ave/time {every} 1 {every} c_angles[*] file adf.dat mode vector",run]
    elif name=="h2_compression":
        B=["fix integ all npt temp 300 300 0.1 iso 10 100 1.0",run]
    elif name=="grain_boundary":
        B=["min_style cg","minimize 1.0e-6 1.0e-8 30 300",nv(),run]
    elif name=="random_collisions":
        B=["fix walls all wall/reflect xlo EDGE xhi EDGE ylo EDGE yhi EDGE zlo EDGE zhi EDGE",
           "fix integ all nve",run]
    elif name=="polymer_maze":
        B=[base.define_group(keys,"enda","end_a"),base.define_group(keys,"endb","end_b"),
           group_by(keys,"chain",lambda e,g:g!="fixed"),
           "fix drive chain addforce 0.01 0 0",
           "fix walls chain wall/reflect ylo EDGE yhi EDGE zlo EDGE zhi EDGE",nv(),run]
    elif name=="gas_diffusion":
        B=[group_by(keys,"argon",lambda e,g:e=="Ar"),group_by(keys,"helium",lambda e,g:e=="He"),
           f"region right block {fmt(cx)} INF INF INF INF INF units box",
           "variable argon_right equal count(argon,right)",
           "variable helium_right equal count(helium,right)",
           nv(100),save("mixing","v_argon_right v_helium_right","mixing.dat"),run]
    elif name=="liquid_rdf":
        B=[nv(120),"compute rdf_all all rdf 100",
           f"fix save_rdf all ave/time {every} 1 {every} c_rdf_all[*] file rdf.dat mode vector",run]
    elif name in ("au_melting","cluster_melting"):
        B=[nv(300,1800),run]
    elif name=="chain_addforce":
        B=[base.define_group(keys,"enda","end_a"),base.define_group(keys,"endb","end_b"),
           "fix pulla enda addforce -0.1 0 0","fix pullb endb addforce 0.1 0 0",nv(),run]
    elif name=="cluster_analysis":
        B=["compute clusters all cluster/atom 3.2","fix integ all nve",run,
           "write_dump all custom clusters.lammpstrj id type x y z c_clusters modify sort id"]
    elif name=="axis_rotation":
        B=[f"fix rotate all move rotate {fmt(cx)} {fmt(cy)} {fmt(cz)} 0 0 1 0.2 units box",run]
    elif name=="coreshell_forcefield":
        B=[nv(),run]
    elif name=="torsion":
        B=[base.define_group(keys,"bottom"),base.define_group(keys,"top"),
           "group middle subtract all bottom top",
           f"fix twistbottom bottom move rotate {fmt(cx)} {fmt(cy)} {fmt(cz)} 0 0 -1 0.3 units box",
           f"fix twisttop top move rotate {fmt(cx)} {fmt(cy)} {fmt(cz)} 0 0 1 0.3 units box",
           "fix holdbottom bottom setforce 0 0 0","fix holdtop top setforce 0 0 0",
           nv(300,300,"middle"),run]
    elif name=="monte_carlo":
        B=[nv(600),f"fix swaps all atom/swap 5 20 {seed+1} 600 ke no types 1 2",run]
    else:
        raise ValueError("未定义进阶模拟："+name)

    L+=B
    L += ["write_data final.lmp nocoeff",
          "write_dump all custom final.lammpstrj id type element x y z modify sort id element "+elements]
    if s.meta.get("reactive") and pot.description.startswith("reaxff"):
        converted=[]
        for line in L:
            if line.startswith("# Units:"):
                line="# Units: real (angstrom, fs, kcal/mol, K, atm). Default runs are short demonstrations."
            elif line=="units metal":
                line="units real"
            elif line.startswith("timestep "):
                line="timestep 0.25"
            elif line.startswith("fix integ ") and " nvt temp " in line:
                line=line.rsplit(" ",1)[0]+" 100.0"
            converted.append(line)
        L=converted
    return "\n".join(L)+"\n"


def clone(s):
    return Structure(s.pos.copy(),s.sp.copy(),s.box.copy(),s.pbc,s.groups.copy(),dict(s.meta))


def write_references(c,s,p,pot):
    name=c["slug"]
    refs={}
    if name=="cu111_surface":
        ref=clone(s)
        ref.pos[:,2]-=8
        ref.box=np.array(s.meta["reference_box"],float)
        refs["reference"]=ref
    elif name in ("cu_interstitial","cu_vacancy"):
        refs["reference"]=bulk("Cu",tuple(int(round(x/3.615)) for x in s.box))
    elif name=="stacking_energy":
        ref=clone(s)
        ref.pos[ref.pos[:,2]>s.meta["cut_z"],1]-=s.meta["shift_y"]
        refs["reference"]=ref
    elif name=="interface_energy":
        for group in ("lower","upper"):
            ref=clone(s)
            ref.subset(ref.groups==group)
            refs[group]=ref
    elif name in ("fe_cohesive","sic_binding"):
        for el in dict.fromkeys(s.sp.tolist()):
            refs["isolated_"+el]=Structure([[10,10,10]],el,[20,20,20])
    scripts=[]
    for label,ref in refs.items():
        lines=static_script(c,ref,None,pot,label)
        filename=f"in.{label}.lammps"
        base.write_text(pot.out/filename,"\n".join(lines)+"\n")
        scripts.append(filename)
    base.write_json(pot.out/"auxiliary.json",dict(scripts=scripts))


def write_filtration_variants(c,s,p,pot):
    scripts=[]
    for idx in (0,2):
        pp=dict(p); pp["porosity"]=idx
        variant=base.normalize(build_structure(c,pp))
        label=f"porosity_{idx}"
        temp=pot.out/("_"+label)
        temp.mkdir()
        keys,_,_=base.write_structure(temp,variant)
        (temp/"initial.lmp").replace(pot.out/(label+".lmp"))
        import shutil
        shutil.rmtree(temp)
        # Generate a standalone run for the alternative membrane.
        other=dict(c); other["slug"]="filtration"
        lines=simulation(other,variant,keys,p,pot).splitlines()
        replacements={
            "initial.lmp":label+".lmp",
            "trajectory.lammpstrj":label+".lammpstrj",
            "final.lmp":label+"_final.lmp",
            "final.lammpstrj":label+"_final.lammpstrj",
            "filtration.dat":label+".dat",
        }
        lines=[re.sub(r"(?<![\w.])("+"|".join(re.escape(x) for x in replacements)+r")(?![\w.])",
                      lambda m:replacements[m.group(0)],ln) for ln in lines]
        filename=f"in.{label}.lammps"
        base.write_text(pot.out/filename,"\n".join(lines)+"\n")
        scripts.append(filename)
    base.write_json(pot.out/"auxiliary.json",dict(scripts=scripts))


def execute_auxiliary(out,filename,index):
    runtime=base.find_lammps()
    if runtime is None:
        raise ValueError("未找到 LAMMPS")
    if runtime.get("python_runtime"):
        cmd=[base.sys.executable,str(base.BASE/"lammps_classic_examples.py"),"--run-lammps",
             runtime["python_runtime"],filename]
    else:
        cmd=[runtime["exe"],"-in",filename,"-log",f"lammps_aux_{index}.log","-screen","none"]
    base.run_process(cmd,out,out/f"auxiliary_{index}.log",timeout=180)


def numeric_table(path):
    rows=[]
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"): continue
        try:
            rows.append([float(x) for x in line.split()])
        except ValueError:
            continue
    return rows


def last_dump(path):
    lines=Path(path).read_text(encoding="utf-8").splitlines()
    start=max(i for i,l in enumerate(lines) if l.startswith("ITEM: ATOMS"))
    cols=lines[start].split()[2:]
    return cols,[line.split() for line in lines[start+1:] if line.strip()]


def postprocess(c,s,out):
    name=c["slug"]
    aux=out/"auxiliary.json"
    if aux.is_file():
        for i,filename in enumerate(json.loads(aux.read_text(encoding="utf-8"))["scripts"],1):
            execute_auxiliary(out,filename,i)
    result={}
    energy_file=out/"energies.dat"
    if energy_file.is_file():
        energies={}; scans=[]
        for line in energy_file.read_text(encoding="utf-8").splitlines():
            t=line.split()
            if not t: continue
            if t[0]=="ASC_ENERGY":
                energies[t[1]]=dict(energy_eV=float(t[2]),atoms=int(t[3]),volume_A3=float(t[4]))
            elif t[0]=="ASC_SCAN":
                scans.append([float(t[1]),float(t[2]),float(t[3])])
        result["energies"]=energies
        if name=="fe_lattice":
            unique={row[0]:row for row in scans}
            rows=[unique[x] for x in sorted(unique)]
            scales=np.array([r[0] for r in rows]); es=np.array([r[1] for r in rows])
            coef=np.polyfit(scales,es,2)
            optimum=-coef[1]/(2*coef[0])
            result["estimated_lattice_constant_A"]=float(2.866*optimum)
            base.write_csv(out/"lattice_scan.csv",["scale","lattice_constant_A","energy_eV"],
                           [[r[0],2.866*r[0],r[1]] for r in rows])
        elif name=="cu111_surface":
            area=s.box[0]*s.box[1]
            gamma=(energies["main"]["energy_eV"]-energies["reference"]["energy_eV"])/(2*area)
            result["surface_energy_eV_A2"]=float(gamma)
        elif name in ("cu_interstitial","cu_vacancy"):
            main,ref=energies["main"],energies["reference"]
            result["formation_energy_eV"]=float(main["energy_eV"]-main["atoms"]*ref["energy_eV"]/ref["atoms"])
        elif name=="stacking_energy":
            result["stacking_fault_energy_eV_A2"]=float(
                (energies["main"]["energy_eV"]-energies["reference"]["energy_eV"])/(s.box[0]*s.box[1]))
        elif name=="interface_energy":
            result["interface_energy_eV_A2"]=float(
                (energies["main"]["energy_eV"]-energies["lower"]["energy_eV"]-energies["upper"]["energy_eV"])/(s.box[0]*s.box[1]))
            result["definition"]="界面结合能：结合界面能量减去两个分离薄膜的能量；负值表示结合"
        elif name in ("fe_cohesive","sic_binding"):
            isolated_energy=sum(energies["isolated_"+el]["energy_eV"]*int(np.sum(s.sp==el))
                                for el in dict.fromkeys(s.sp.tolist()))
            result["cohesive_energy_eV_per_atom"]=float((isolated_energy-energies["main"]["energy_eV"])/len(s.pos))
        result["note"]="能量差使用未弛豫结构的初始能量；弛豫后的主结构能量另见 energies.dat。"

    if name in ("graphene_emd","green_kubo"):
        rows=np.array(numeric_table(out/"heat_flux.dat"),float)
        flux=rows[:,1:4]
        flux=flux-flux.mean(0)
        count=len(flux)
        corr=np.array([np.mean(np.sum(flux[:count-lag]*flux[lag:],axis=1))/3 for lag in range(count)])
        dt=.0005 if name=="graphene_emd" else .001
        integral=np.cumsum(corr)*dt
        kb=8.617333262e-5
        # Convert eV/(ps K angstrom) to W/(m K).
        factor=1.602176634e-19/(1e-12*1e-10)
        kappa=np.prod(s.box)/(kb*300**2)*integral*factor
        base.write_csv(out/"green_kubo.csv",["lag_ps","correlation","running_conductivity_W_mK"],
                       [[i*dt,float(corr[i]),float(kappa[i])] for i in range(count)])
        result["green_kubo_note"]="短时轨迹仅演示计算方法，积分未收敛，不能作为材料热导率。"

    if name in ("cu_nemd","water_thermal"):
        rows=numeric_table(out/"temperature_profile.dat")
        rows=[r for r in rows if len(r)==4]
        if rows:
            last=max(r[0] for r in rows)
            kb=8.617333262e-5
            base.write_csv(out/"temperature_profile.csv",["x_A","atoms","temperature_K"],
                           [[r[1],int(r[2]),2*r[3]/(3*kb)] for r in rows if r[0]==last])

    if name in ("cluster_analysis","water_nucleation"):
        cols,rows=last_dump(out/"clusters.lammpstrj")
        from collections import Counter
        counts=Counter(int(float(r[cols.index("c_clusters")])) for r in rows)
        base.write_csv(out/"clusters.csv",["cluster_id","atoms"],sorted(counts.items()))
        result["cluster_sizes"]=sorted(counts.values(),reverse=True)

    if name in ("crosslinking","polymer_break"):
        bonds=None
        for line in (out/"final.lmp").read_text(encoding="utf-8").splitlines()[:30]:
            if line.strip().endswith(" bonds"):
                bonds=int(line.split()[0]);break
        result["initial_bonds"]=len(s.meta["topology"]["bonds"])
        result["final_bonds"]=bonds

    if name=="filtration_porosity":
        data=[]
        for idx,file in [(0,"porosity_0.dat"),(1,"filtration.dat"),(2,"porosity_2.dat")]:
            rows=numeric_table(out/file)
            data.append([idx,[2.5,4.0,5.5][idx],int(rows[-1][-1])])
        base.write_csv(out/"porosity_comparison.csv",["variant","nominal_pore_radius_A","permeated_atoms"],data)
        result["porosity_comparison"]=data

    if result:
        base.write_json(out/"analysis_results.json",result)


register_catalog()
