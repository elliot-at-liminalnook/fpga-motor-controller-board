"""Recurring manufacturing scenarios. These are estimates for unlaid electronics."""
from collections import Counter
from dataclasses import dataclass
import csv
import math

from . import population as pop, pricing, distribution as supply, commercial
from .held import HERE, need

REF=HERE/'reference'
BLOCKS={x['block']:x for x in csv.DictReader((REF/'cost-blocks.csv').read_text().splitlines())}
JOINTS={x['part']:x for x in csv.DictReader((REF/'assembly-counts.csv').read_text().splitlines())}
METER={'P':'CSS2H-3920K-3L00F','arm':'CSS2H-3920R-1L00F','H':'CSS2H-3920R-L500F'}
HALL={'arm':'TMCS1133A2AQDVGR','H':'TMCS1133A1AQDVGR'}
PROXY={'TMCS1133A2AQDVGR':'TMCS1133A1AQDVGR'}
LINK={'LAN9252I/ML':'LAN9252I-ML'}
MASS={'FS':7.,'ZS':2.414}
BOOK=supply.BOOK
DRIVE_MARKET={model:'moteus-'+model for model in commercial.M}
FANS={'fan_12v':'x1-12V-fan','fan_5v':'n1-5V-fan'}


@dataclass(frozen=True)
class Process:
    # All budgets are USD except where units are indicated.
    side_count:int=1
    good:float=.95
    completion:float=0.
    board_per_cm2:float=.10
    board_g_cm2:float=.34
    labor_hour:float=45.
    area_scale:float=1.
    service_scale:float=1.
    part_scale:float=1.
    purchase_scale:float=1.
    omitted_scale:float=1.
    arm_price_scale:float=1.
    spare_kits:int=0
    buy_storage:bool=True
    # A counterfactual cost floor credits the commercial unit with the
    # independent checker. This has no demonstrated equivalent function.
    vendor_safety:bool=False

    def __post_init__(self):
        need(self.side_count in (1,2) and 0.<self.good<=1. and self.spare_kits in (0,1) and 0.<=self.completion<1.
             and min(self.area_scale,self.board_per_cm2,self.board_g_cm2,self.arm_price_scale,
                     self.purchase_scale,self.part_scale,self.omitted_scale,self.service_scale)>0.
             and self.labor_hour>=0.,'Cost assumptions')


STANDARD=Process()


@dataclass(frozen=True)
class Use:
    role:str
    part:str
    qty:int=1


@dataclass(frozen=True)
class Board:
    name:str
    units:int
    blocks:tuple
    materials:tuple
    storage:int=0
    bank:str='ZS'
    cutoff:int=0

    def __post_init__(self):
        need(self.units>0 and len(self.blocks)==len(set(self.blocks))
             and all(b in BLOCKS for b in self.blocks) and self.bank in MASS,'Board services')
        need(all(u.part in JOINTS and type(u.qty) is int and u.qty>0 for u in self.materials),
             'Board charge data')
        need(self.storage>=0 and self.cutoff>=0,'Storage and cutoff')

    def burden(self,k):
        return sum(float(BLOCKS[block][k]) for block in self.blocks)

    def joints(self,k):
        return sum(int(JOINTS[u.part][k])*u.qty for u in self.materials)

    def estimate(self,p):
        solder=int(self.burden('joints'))+self.joints('joints')
        manual=int(self.burden('hand'))+self.joints('hand')
        hidden=int(self.burden('xray'))+self.joints('hidden')
        feeders=int(self.burden('feeders'))+len({u.part for u in self.materials if
                     not int(JOINTS[u.part]['hand'])})
        # Blocks include the corresponding active package mass and its
        # keepout. Add the two explicitly variable items here.
        can_area={'ZS':1.44,'FS':3.24}[self.bank]
        area=(self.burden('cm2')+can_area*self.storage+.60*self.cutoff)*p.area_scale
        mass=self.burden('parts_g')+MASS[self.bank]*self.storage+.12*self.cutoff+area*p.board_g_cm2
        return dict(area_cm2=area,installed_g=mass,feeder_types=feeders,
            placements=sum(u.qty for u in self.materials)+int(self.burden('placements')),
            solder_joints=solder,manual_joints=manual,hidden_count=hidden,
            missing_USD=p.omitted_scale*self.burden('USD'),
            test_minutes=self.burden('test_minutes')*p.service_scale)


def axis(s,k,p=STANDARD,cutoff=supply.REFERENCE):
    e=s.plan.engine(k)
    purchased=e in commercial.M
    groups=['entry','services','feedback']
    if k!='P':groups.append('brake')
    count=cutoff.contacts(k)
    items=[Use('branch switch',cutoff.switch.part,count),
           Use('signed supply sensing',METER[k]),Use('signed supply sensing','INA241A3IDGKR'),
           Use('independent allowance','TCAN1042HGVDRQ1')]
    if not (purchased and p.vendor_safety):
        groups+=['watch','protection']
        items+=[Use('monitor','MSPM0G3507SPTR'),Use('clock veto','ICE40HX1K-VQ100'),
                Use('window trip','TLV3202AIDGKR',3)]
        if k=='P':
            items+=[Use('cross-check',METER[k],3),Use('cross-check','INA240A2PWR',3)]
        else:
            items+=[Use('cross-check',HALL[k],3)]
    if purchased:
        groups.append('adapter')
    else:
        if e=='m4':
            groups.append('local')
            items+=[Use('controller','STM32G474VET6'),Use('phase','INA241A3IDGKR',3)]
            if s.plan.network=='can':
                items.append(Use('motion network','TCAN1042HGVDRQ1'))
        else:
            groups.append('isolated')
            items.append(Use('phase','AMC1306M05DWVR',3))
        items.append(Use('phase',METER[k],3))
        if k=='H':
            groups.append('power-heavy')
            items+=[Use('inverter','EPC2361',6),Use('inverter','LMG1210RVRR',3)]
        else:
            groups.append('power-light')
            items.append(Use('inverter','LMG2100R044RARR',3))
    n=0
    if not purchased or p.buy_storage:
        inventory=s.store(k)
        n=int(inventory['installed'])
        items.append(Use('storage',inventory['part'],n))
    return Board(k+'-'+e,s.axes//3,tuple(groups),tuple(items),n,s.bank,count)


def gateway(s):
    groups=['gateway']
    network=s.plan.network
    items=[Use('gateway','STM32H563ZIT6')]
    if network=='pair':
        groups.append('logic')
        items.append(Use('controller','LFE5U-25F-6BG256I'))
    if network=='line':
        groups.append('line')
        items.append(Use('motion network','LAN9252I/ML'))
    else:
        items.append(Use('motion network','LAN8742AI-CZ-TR'))
    if network=='can':
        items.append(Use('motion network','TCAN1042HGVDRQ1',2))
    return Board('gateway-'+network,s.axes//s.plan.group,tuple(groups),tuple(items))


def boards(s,p=STANDARD,cutoff=supply.REFERENCE):
    return [*(axis(s,k,p,cutoff) for k in pop.JOBS),gateway(s)]


def finished(s):
    q=Counter()
    for job in pop.JOBS:
        model=s.plan.engine(job)
        if model in DRIVE_MARKET:
            q[DRIVE_MARKET[model]]+=s.axes//3
            fan=s.cooler(job)
            if fan!='none':q[FANS[fan]]+=s.axes//3
    return q


def rate(n,tiers):
    need(type(n) is int and n>=0,'Count')
    for stop,fee in tiers:
        if n<=stop:return fee
    raise ValueError('Outside public fee table')


def assembly(info,n,sides):
    """One lot per variant. Standard fees as a transparent index."""
    need(type(n) is int and 0<n<=500 and sides in (1,2),'Assembly lot')
    smt=n*info['solder_joints']
    manual=n*info['manual_joints']
    hidden=n*info['hidden_count']
    units=rate(n,((29,2),(99,3),(199,5),(349,10),(499,15),(500,20)))
    x=rate(hidden,((10,1.64),(50,.82),(200,.49),(500,.33),(1000,.25),(3000,.16),(99999,.082)))
    auto=rate(smt,((50000,.0016),(100000,.0013),(1000000,.0012)))
    through=rate(manual,((10000,.0164),(30000,.015),(100000,.012)))
    return dict(setup_USD=sides*25.56,stencil_USD=sides*8.21,
        fixture_USD=units*8.21,feeders_USD=info['feeder_types']*1.53,
        inspect_USD=x*hidden,automatic_USD=max(.48*n,auto*smt),
        manual_USD=manual*through+(3.58 if manual else 0.),
        packing_USD=n*(.50+.00003*info['area_cm2']),
        large_USD=57.46 if info['area_cm2']>650. else 0.)


def lots(n):
    """Sheets assume many identical orders of at most 500 boards."""
    need(type(n) is int and n>=1,'Quantity')
    parts=math.ceil(n/500)
    length,extra=divmod(n,parts)
    return [length+int(i<extra) for i in range(parts)]


def complete(needed,n,good):
    """Binomial conditional on an assumed independent trial for every board."""
    need(0<needed<=n and 0.<good<=1.,'Completion')
    if good==1.:return 1.
    # Avoid floating overflow in binomial coefficients at large order sizes.
    return min(1.,math.fsum(math.exp(math.lgamma(n+1)-math.lgamma(k+1)-math.lgamma(n-k+1)
          +k*math.log1p(-good)+(n-k)*math.log(good)) for k in range(n-needed+1)))


def budget(needed,p,variants):
    n=math.ceil(needed/p.good)
    if p.completion:
        minimum=1.-(1.-p.completion)/variants
        while complete(needed,n,p.good)<minimum:n+=1
    return n


def piece(part,n,p):
    code=LINK.get(part,PROXY.get(part,part))
    qty,cost=pricing.tier(code,n,BOOK)
    scale=p.arm_price_scale if part in PROXY else 1.
    return qty,cost*p.part_scale*scale,code


def manufacture(s,robots,p=STANDARD,cutoff=supply.REFERENCE):
    need(type(robots) is int and robots>=1 and type(p.spare_kits) is int,'Batch')
    stack=boards(s,p,cutoff)
    starts={}
    demand=Counter()
    assembled=[]
    parts=[]
    for b in stack:
        # Each service kit has one of each variant for the lot. It is
        # priced, but does not contribute to installed mass.
        required=b.units*robots+p.spare_kits
        n=budget(required,p,len(stack))
        starts[b.name]=n
        for use in b.materials:demand[use.part]+=n*use.qty
    for b in stack:
        n=starts[b.name]
        d=b.estimate(p)
        fees=Counter()
        for qty in lots(n):fees.update(assembly(d,qty,p.side_count))
        body=0.
        for use in b.materials:
            qty,cost,code=piece(use.part,demand[use.part],p)
            value=use.qty*n*cost
            body+=value
            parts.append(dict(board=b.name,role=use.role,part=use.part,unit_qty=use.qty,start_qty=use.qty*n,
                volume=demand[use.part],price_key=code,tier=qty,unit_USD=cost,
                proxy=int(use.part in PROXY),lot_USD=value))
        bare=d['area_cm2']*p.board_per_cm2*n
        unlisted=d['missing_USD']*n
        labor=d['test_minutes']*p.labor_hour/60.*n
        total=body+bare+unlisted+labor+sum(fees.values())
        assembled.append(dict(board=b.name,installed=b.units,starts=n,order_count=len(lots(n)),
             spare_per_batch=p.spare_kits,**d,**dict(fees),lot_material_USD=body,lot_unlisted_USD=unlisted,
             lot_laminate_USD=bare,lot_test_USD=labor,lot_assembly_USD=sum(fees.values()),
             lot_total_USD=total,per_good_USD=total/(robots*b.units+p.spare_kits)))
    need(abs(sum(x['lot_material_USD'] for x in assembled)-sum(x['lot_USD'] for x in parts))<1.e-6,
         'Material rollup')
    products=[]
    for name,per in finished(s).items():
        n=robots*per+p.spare_kits
        currency,list_price=commercial.unit(name,n)
        need(currency=='USD','Currency')
        price=list_price*p.purchase_scale
        products.append(dict(product=name,per_robot=per,lot_qty=n,unit_USD=price,lot_USD=n*price,
                         each_g=float(commercial.PRICES[name]['base_g'])))
    return assembled,parts,products
