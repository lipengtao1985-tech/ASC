"""Public, bounded adapter contracts; implementations run in an isolated environment."""
BUILDERS={'pmg_bulk','pmg_slab','pmg_interface','pmg_molecule','am_dislocation','am_free_surface','am_stacking_fault','am_point_defect','atomsk_bulk'}
ENGINES={'pmg_bulk':'pymatgen','pmg_slab':'pymatgen','pmg_interface':'pymatgen','pmg_molecule':'pymatgen','am_dislocation':'atomman','am_free_surface':'atomman','am_stacking_fault':'atomman','am_point_defect':'atomman','am_vacancy':'atomman','atomsk_bulk':'Atomsk','ovito_create_particles':'OVITO','ovito_cna':'OVITO'}
MATERIALS={'Cu':('fcc',3.615),'Ni':('fcc',3.52),'Au':('fcc',4.078),'Al':('fcc',4.05),'Fe':('bcc',2.866),'Si':('diamond',5.431),'SrTiO3':('perovskite',3.905)}
def vector(kind='integer',minimum=-6,maximum=6):return {'type':'array','items':{'type':kind,'minimum':minimum,'maximum':maximum},'minItems':3,'maxItems':3}
PARAMS={
    'material':{'type':'string','enum':list(MATERIALS)},'film':{'type':'string','enum':list(MATERIALS)},
    'a':{'type':'number','minimum':1,'maximum':20},'film_a':{'type':'number','minimum':1,'maximum':20},
    'miller':vector(),'film_miller':vector(),'thickness':{'type':'number','minimum':2,'maximum':200},'film_thickness':{'type':'number','minimum':2,'maximum':200},
    'vacuum':{'type':'number','minimum':2,'maximum':100},'gap':{'type':'number','minimum':.5,'maximum':100},
    'max_area':{'type':'number','minimum':10,'maximum':400},'max_strain':{'type':'number','minimum':.001,'maximum':.1},
    'character':{'type':'string','enum':['edge','screw']},'size':vector('number',10,150),
    'C11':{'type':'number','minimum':1,'maximum':1000},'C12':{'type':'number','minimum':0,'maximum':1000},'C44':{'type':'number','minimum':1,'maximum':1000},
    'side':{'type':'integer','enum':[-1,1]},'periodic':{'type':'boolean'},
    'name':{'type':'string'},'vacuum':{'type':'number','minimum':1,'maximum':50},
    'sizemults':{'type':'array','items':{'type':'integer','minimum':1,'maximum':10},'minItems':3,'maxItems':3},
    'a1':{'type':'number','minimum':0,'maximum':1},'ptd_type':{'type':'string','enum':['i','s','db']},
    'substitute':{'type':'string'},'db_vect':{'type':'array','items':{'type':'number'},'minItems':3,'maxItems':3},
    'ptd_id':{'type':'integer','minimum':0,'maximum':100000},'nx':{'type':'integer','minimum':1,'maximum':20},
    'element':{'type':'string'},
}
REQUIRED={'pmg_bulk':{'material'},'pmg_slab':{'material','miller'},'pmg_interface':{'material','film','miller','film_miller'},'pmg_molecule':set(),'am_dislocation':{'material','character'},'am_free_surface':set(),'am_stacking_fault':set(),'am_point_defect':set(),'am_vacancy':set(),'atomsk_bulk':{'material'},'ovito_create_particles':set(),'ovito_cna':set()}
PLACEMENT={'axis','side','gap'}
ALLOWED={
    'pmg_bulk':{'material','a','repeat','periodic'}|PLACEMENT,
    'pmg_slab':{'material','a','miller','thickness','vacuum','repeat','periodic'}|PLACEMENT,
    'pmg_interface':{'material','a','film','film_a','miller','film_miller','thickness','film_thickness','vacuum','max_area','max_strain','repeat','periodic'}|PLACEMENT,
    'am_dislocation':{'material','a','character','size','C11','C12','C44'}|PLACEMENT,
    'am_free_surface':{'material','a','miller','sizemults','vacuum','periodic'}|PLACEMENT,
    'am_stacking_fault':{'material','a','miller','sizemults','vacuum','a1','periodic'}|PLACEMENT,
    'am_point_defect':{'material','a','repeat','ptd_type','substitute','db_vect','ptd_id','periodic'}|PLACEMENT,
    'pmg_molecule':{'name','vacuum','periodic'}|PLACEMENT,
    'am_vacancy':{'center'},'atomsk_bulk':{'material','a','repeat','periodic'}|PLACEMENT,
    'ovito_create_particles':{'element','a','nx','periodic'}|PLACEMENT,
    'ovito_cna':set(),
}
RULES='''新增工具（均为真实适配器）：
pmg_bulk(material,a可选,repeat默认[4,4,4])建立晶体；pmg_slab(material,miller三整数,thickness默认12Å,vacuum默认12Å,repeat默认[2,2,1])建立指定晶面薄板；pmg_interface(material基底,film薄膜,miller和film_miller,thickness/film_thickness默认12Å,gap默认2Å,max_strain默认0.05,max_area默认100Å²)搜索共格匹配并生成含两个组件的界面，报告薄膜应变；采用第一个表面终止方案作为初始几何，不声称最稳定。
am_dislocation(material默认Al,character edge或screw,size默认[20,50,50]Å)建立独立FCC位错组件。Al缺省弹性常数沿用NIST教学例105/70/45 GPa；其他FCC金属必须提供C11/C12/C44，不能编造。不是向任意现有对象植入位错。am_vacancy(target已有组件,center可选Å)在指定组件中删除最接近center的一个原子，缺省选组件中心附近原子。
atomsk_bulk(material,a可选,repeat默认[4,4,4])用Atomsk创建单元素FCC/BCC/diamond块体，可与以上步骤混用。
am_free_surface(material默认Al,miller默认[1,1,1],sizemults默认[2,2,2],vacuum默认10Å)用atomman.defect.FreeSurface生成自由表面；am_stacking_fault(... ,a1默认0.5)用atomman.defect.StackingFault生成层错；am_point_defect(ptd_type=i/s/db)在FCC超胞中生成间隙/置换/哑铃；pmg_molecule(name默认H2O)用pymatgen Molecule生成小分子并放入真空盒；ovito_create_particles用OVITO DataCollection程序化创建FCC粒子；ovito_cna对现有结构跑CommonNeighborAnalysis并写报告。

所有创建操作target必须是new。首个创建操作建立初始结构；后续创建操作自动分配新component_N并加入当前结构，原有原子不变。pmg_interface新增两个组件（基底在前，薄膜在后），其他创建操作新增一个。多个组件默认沿+z以10Å表面间距放置，可用axis/side/gap改变；pmg_interface的gap同时作为其内部界面间距，追加到旧模型时也使用该值。未指定periodic时普通新结构采用有限非周期盒，若明确周期则periodic=true；am_dislocation沿位错线周期，不能冒充非周期。已有周期体系不允许自动追加不匹配结构，不能偷偷更改边界。
material/film当前支持Cu、Ni、Au、Al、Fe、Si、SrTiO3。构造默认晶格常数为几何例值，不是材料温度/势函数标定值。保留所有用户要求，按依赖顺序自由组合现有操作；不要只完成其中一项。'''

BUILDERS.add('polycrystal_cnt')
ENGINES['polycrystal_cnt']='ASE + SciPy + OVITO'
PARAMS.update(box=vector('number',60,160),grains={'type':'integer','minimum':4,'maximum':24},seed={'type':'integer','minimum':0,'maximum':2147483647},chirality={'type':'array','items':{'type':'integer','minimum':0,'maximum':30},'minItems':2,'maxItems':2},bond={'type':'number','minimum':1.3,'maximum':1.6},tube_length={'type':'number','minimum':20,'maximum':150},clearance={'type':'number','minimum':1.5,'maximum':5},cleanup={'type':'number','minimum':1,'maximum':2.2},a_fe={'type':'number','minimum':2.7,'maximum':3.1},a_cu={'type':'number','minimum':3.4,'maximum':3.9})
REQUIRED['polycrystal_cnt']=set()
ALLOWED['polycrystal_cnt']={'box','grains','seed','chirality','bond','tube_length','clearance','cleanup','a_fe','a_cu'}
RULES+='\npolycrystal_cnt(target=new)用于全新Fe/Cu双相Voronoi多晶嵌单壁碳管。单个调用完成全部内部步骤：BCC Fe/FCC Cu分晶粒填充、清理金属晶界、ASE碳管、按实际管径挖贯通孔、合并、OVITO内部晶格验收；不要再添加挖孔、合并或平移重复步骤。参数box三数Å默认[120,120,120]，grains偶数默认12（两相各半），seed默认20261130，chirality默认[10,10]，bond默认1.42，tube_length默认100Å，clearance默认2.5Å，cleanup默认2Å，a_fe默认2.866，a_cu默认3.615。非周期、开口碳管、无弛豫。创建grains+1组件，各晶粒依序编号，最后碳管。其他材料组合暂不支持，不能替换元素冒充。只需随后export全部模型。'

from geometry_program import BUILD as G_BUILD, EDIT as G_EDIT, PARAMS as G_PARAMS, REQUIRED as G_REQUIRED, ALLOWED as G_ALLOWED, RULES as G_RULES
BUILDERS.update(G_BUILD);PARAMS.update(G_PARAMS);REQUIRED.update(G_REQUIRED);ALLOWED.update(G_ALLOWED)
ENGINES.update({name:'ASE + SciPy' for name in (G_BUILD|G_EDIT)-{'ovito_create_particles'}});ENGINES['ovito_create_particles']='OVITO';RULES+='\n'+G_RULES

BUILDERS.add('cu_tib2_edge')
ENGINES['cu_tib2_edge']='Atomsk + ASE'
REQUIRED['cu_tib2_edge']=set()
PARAMS.update(box_size={'type':'number','minimum':60,'maximum':150},particle_radius={'type':'number','minimum':3,'maximum':25},offset_x={'type':'number','minimum':0,'maximum':40},poisson={'type':'number','minimum':0,'maximum':.49},a_tib2={'type':'number','minimum':2.8,'maximum':3.3},c_tib2={'type':'number','minimum':3,'maximum':3.5})
ALLOWED['cu_tib2_edge']={'a_cu','a_tib2','c_tib2','box_size','particle_radius','clearance','offset_x','poisson'}
RULES+='\ncu_tib2_edge创建有限非周期Cu/TiB2刃型位错复合体；包含matrix和particle两个组件，内部完成Cu定向扩胞、Atomsk edge位移、TiB2 P6/mmm基元、颗粒裁剪与挖孔合并。默认a_cu=3.615,a_tib2=3.03,c_tib2=3.23,box_size=100,particle_radius=12,clearance=2,offset_x=22,poisson=.34；所有长度Å，位错线z、法向y、b沿x，x[1-10] y[111] z[-1-12]。只支持这组材料取向，不能冒充其他体系。后续导出即可。'

PARAMS.update(particle_shape={'type':'string','enum':['tetrahedron','hexagonal_prism','disk']},
              shape_size={'type':'number','minimum':5,'maximum':60},
              shape_thickness={'type':'number','minimum':2,'maximum':60})
ALLOWED['cu_tib2_edge'].update({'particle_shape','shape_size','shape_thickness'})


BUILDERS.add('cu_tib2_cube_3nm')
ENGINES['cu_tib2_cube_3nm'] = 'ASC + NumPy/SciPy'
REQUIRED['cu_tib2_cube_3nm'] = set()
from cube_3nm_recipe import BOUNDS as CUBE_BOUNDS, REPEATS as CUBE_REPEATS
for key, (low, high) in CUBE_BOUNDS.items():
    PARAMS.setdefault(key, {'type':'integer' if key in CUBE_REPEATS else 'number',
                           'minimum':low,'maximum':high})
ALLOWED['cu_tib2_cube_3nm'] = set(CUBE_BOUNDS)|{'shape'}

PARAMS['shape'] = dict(PARAMS.get('shape', {}), type='string', enum=list(dict.fromkeys(PARAMS.get('shape', {}).get('enum', [])+['cube','hexagonal_prism','disk'])))
