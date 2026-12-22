"""Architecture-level sourcing. One manufacturer, code and supply route per line."""
from collections import Counter
from dataclasses import dataclass,replace
from functools import lru_cache
from math import ceil
from . import offers as a
from .offers import s,check,EVIDENCE

ITEMS=s.REFERENCE/'items.psv'
BLOCKS=s.REFERENCE/'allowances.psv'
INPUTS=[*a.INPUTS,a.__file__,__file__,a.TRACE,ITEMS,BLOCKS,EVIDENCE/'offers.json','docs/rev-e/PRICE-TEST.md']
ASSORTMENT={x['item']:x for x in a.load('item',ITEMS)}
UNRESOLVED={b['block']:b for b in a.load('block',BLOCKS)}
OFFERS=a.index()


@dataclass(frozen=True)
class Budget:
    label:str='basis'
    route:str='library'            # prefer library, any known offer, or simulate outage
    unknown:float=1.               # cost of engineering allowances
    fab:float=1.
    labor:float=48.                # USD per hour
    attrition:float=.002
    rate:float=.025                # illustrative post-delivery board service fraction
    floor:int=2
    sides:int=1
    fixture:bool=True
    xray:bool=True
    freight:float=1.
    def __post_init__(self):
        check(self.route in ('library','least','direct','local','no_up','large','no_ktt')and
              0<=self.attrition<=.5 and self.unknown>0 and self.fab>0 and self.labor>=0 and
              0<=self.rate<=1. and self.floor>=1 and self.sides in (1,2)and self.freight>=0,
              'cost bounds')


BASE=Budget()
CHANGES=(
    BASE,replace(BASE,label='lower',unknown=.65,fab=.55,labor=24.,freight=.75),
    replace(BASE,label='higher',unknown=1.6,fab=1.8,labor=78.,freight=1.5),
    replace(BASE,label='two_sides',sides=2),replace(BASE,label='no_fixture',fixture=False),
    replace(BASE,label='one_built',floor=1),replace(BASE,label='more_loss',attrition=.02),
    replace(BASE,label='unpaid',labor=0.),replace(BASE,label='more_service',rate=.10),
    *(replace(BASE,label=name,route=name)for name in ('least','direct','local','no_up','large','no_ktt')))
ROUTES={x.label:x for x in CHANGES}


def key(item):
    v=ASSORTMENT[item]
    return v['company'],v['mpn']


@lru_cache(maxsize=None)
def candidates(item):
    maker,name=key(item)
    choices=tuple(q for q in OFFERS.values() if (q.maker,q.name)==(maker,name) and q.tiers)
    check(choices,('no offer',item))
    return choices


def warehouse(q):
    if q.channel in ('assembly','distributor'):
        return ('shared',q.maker,q.name)
    return (q.channel,q.key)


def line(item,n,ticket=BASE,remaining=None):
    """Rank feasibility before a price. Never add same-location inventory."""
    check(isinstance(n,int) and n>0,'quantity')
    if item=='entry' and ticket.route=='large':item='large'
    options=[]
    part=ASSORTMENT[item]
    outside=int(part['joints'])==0
    for q in candidates(item):
        inhouse=q.channel=='assembly'
        ceiling=q.stock
        if remaining is not None and q.stock>=0:
            ceiling=max(0,ceiling-remaining.get(warehouse(q),0))
        count=q.order(n)if inhouse else n
        if not outside:count=max(count,n+ceil(n*ticket.attrition))
        # Except for the exact user-removable hardware, even a distributor
        # part needs a route into an assembly service. Log the assumption.
        blocked=((ticket.route=='local'and not inhouse and not outside)or
                 (ticket.route=='direct'and inhouse)or
                 (ticket.route=='no_up'and item=='logic')or
                 (ticket.route=='no_ktt' and item in ('entry','large')))
        if blocked:status='excluded'
        elif ceiling<0:status='unknown'
        elif ceiling<count:status='short'
        else:status='listed'
        rate=q.unit(count)
        dollars=rate*count
        priority={'listed':0,'unknown':1,'short':2,'excluded':3}[status]
        # With no available offer, use the price at the deepest stocked
        # route as a planning placeholder, never turn the shortfall green.
        policy=int(not inhouse)if ticket.route=='library'and status=='listed' else 0
        rank=(priority,-min(count,ceiling)if status=='short' else 0,policy,dollars,q.key)
        options.append((rank,dict(
            item=item,maker=q.maker,mpn=q.name,offer=q.key,channel=q.channel,
            category=q.category,assembly=q.mode,route=q.route,package=q.package,
            fitted=n,order=count,on_hand=ceiling if ceiling>=0 else '',status=status,
            missing=max(0,count-ceiling)if status in ('listed','short') else '',
            outside=int(outside),consign=int(not outside and not inhouse),
            unit=float(rate),value=float(rate*n),billed=float(dollars),extra=float(rate*(count-n)),
            grams=float(part['grams'])*n,url=q.url,purpose=part['purpose'])))
    row=min(options,key=lambda a:a[0])[1]
    if remaining is not None:
        loc=warehouse(OFFERS[row['offer']])
        remaining[loc]=remaining.get(loc,0)+row['order']
    return row


def count_list(values):
    """Parse quantity-item pairs with explicit units at the call site."""
    res=Counter()
    for code in values.split():
        if '*' in code:
            n,name=code.split('*')
        else:n,name='1',code
        check(int(n)>0,'positive quantities')
        res[name]+=int(n)
    return res


@dataclass(frozen=True)
class Board:
    ident:str
    orders:int                     # number needed, not board minimum
    lines:tuple                     # (function, '3*part part')
    blocks:str
    rate:float                      # cm² budget in USD
    minimum:float                   # per-board cost floor
    minutes:float=0.                # test time in addition to blocks

    def build(self,ticket=BASE,remaining=None):
        check(self.orders>=1,'boards')
        needed=self.orders
        number=max(ticket.floor,needed)
        bare=max(5,number)
        blocks=count_list(self.blocks)
        def allowance(field):
            return sum(float(UNRESOLVED[k][field])*v for k,v in blocks.items())
        panel=[];groups={};counts=Counter();tags={}
        for group,labels in self.lines:
            for item,amount in count_list(labels).items():
                check(int(ASSORTMENT[item]['joints'])>0,'no external device on board')
                k=key(item)
                name=tags.setdefault(k,item)
                counts[name]+=amount
                groups.setdefault(name,[]).append(group)
        for key1,n in counts.items():
            detail=line(key1,n*number,ticket,remaining)
            panel.append(dict(module=self.ident,group=' '.join(dict.fromkeys(groups[key1])),
                         per_copy=n,**detail))
        check(len({(r['maker'],r['mpn'])for r in panel})==len(panel),'ambiguous order line')
        def cost(k):
            return sum(r[k]for r in panel)
        def named(k):
            return sum(int(ASSORTMENT[i][k])*v for i,v in counts.items())
        area=allowance('area')
        thickness=1.6 # mm, mass estimate only
        # 1.85 g/cc substrate plus 0.09 g/cm2 equivalent copper
        grams=allowance('grams')+cost('grams')/number+area*(1.85*thickness*.1+.09)
        hidden=int(number*(named('xray')+allowance('hidden')))
        joints=int(number*(named('joints')+allowance('joints')))
        hand=int(number*allowance('pins'))
        feeders=len(panel)+int(allowance('feeders'))
        fees=tariff(number,area,hidden,joints,hand,feeders,ticket)
        pcb=max(self.minimum,self.rate*area)*bare*ticket.fab+25.*ticket.fab
        test=(allowance('minutes')+self.minutes)*number
        if not ticket.xray:fees['inspection']=0.
        materials=cost('billed')
        estimate=allowance('usd')*number*ticket.unknown
        # Different board designs are separate lots. Include one inbound
        # parcel to the assembler if any customer-supplied parts are needed.
        shipping=(32.+(38. if cost('consign') else 0.))*ticket.freight
        assembly=sum(fees.values())
        labor=test*ticket.labor/60.
        check(abs(cost('value')+cost('extra')-materials)<1.e-4,'price identity')
        total=materials+pcb+estimate+assembly+shipping+labor
        budget=dict(module=self.ident,requested=needed,built=number,bare=bare,parts=materials,
                  fitted=cost('value'),extra=cost('extra'),allowance=estimate,
                  coverage=cost('value')/(cost('value')+estimate),
                  pcb=pcb,service=assembly,delivery=shipping,labor=labor,test_minutes=test,
                  total=total,per_used=total/needed,per_built=total/number,grams_each=grams,
                  hidden=hidden,area_each=area,joints=joints,manual=hand,feeders=feeders,
                  consigned=cost('consign'),library=sum(r['channel']=='assembly'for r in panel),
                  short=sum(r['status'] in ('short','excluded')for r in panel),
                  unknown=sum(r['status']=='unknown'for r in panel),**fees)
        return budget,panel


def tier(n,quantities,prices):
    return prices[sum(n>v for v in quantities)]


def tariff(number,area,hidden,joints,hand,feeders,ticket=BASE):
    # Standard assembly hypothesis at 2026-10-22 table rates. One rigid
    # design per order. Each price bracket is applied to the full count.
    check(1<=number<=499 and area>0 and 0<=hidden<=99999 and
          0<joints<=1000000 and 0<=hand<=100000 and feeders>=1,'tariff')
    stencil=8.21*ticket.sides
    setup=25.56*ticket.sides
    smt=max(number*.48,joints*tier(joints,(50000,100000),(.0016,.0013,.0012)))
    pins=(3.58+hand*tier(hand,(10000,30000),(.0164,.015,.012)))if hand else 0.
    xray=hidden*tier(hidden,(10,50,200,500,1000,3000),(1.64,.82,.49,.33,.25,.16,.082))
    fixture=tier(number,(29,99,199,349),(16.42,24.63,41.04,82.09,123.13)) if ticket.fixture else 0.
    # No handling fee assumed when Standard is required. Dual eligibility
    # needs an Economic comparison at checkout.
    return dict(setup=setup,stencil=stencil,smt=smt,manual_cost=pins,loading=feeders*1.53,
              packing=.50+.00003*area*number,inspection=xray,fixture=fixture,placement=.45,
              oversize=57.46 if area>650 else 0.)
