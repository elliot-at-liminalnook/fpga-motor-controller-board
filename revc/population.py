"""Common, explicit system configurations for C energy, cost and fault comparisons."""
from dataclasses import dataclass
from functools import lru_cache

from . import commercial as shop, harness, support, gate_result
from .held import need

JOBS = ('P','arm','H')
# Same external support at all architectures. Neither mechanical example
# demonstrates capture after an arbitrary loss of power.
SUPPORT={'motor':{'arm':60,'H':80}, 'direct':{'arm':90,'H':120}}


@dataclass(frozen=True)
class Architecture:
    layout:str
    engines:tuple
    network:str

    def __post_init__(self):
        need(self.layout in harness.LAYOUT and len(self.engines)==3,'Installation')
        need(all(x in ('c1','n1','x1','m4','ecp') for x in self.engines),'Controller')
        need(self.network in ('can','spi','line','pair'),'Unknown link')
        if self.network=='pair':
            need(self.engines==('ecp',)*3 and self.layout in ('regional_bus','central'),'Pair')
        elif self.network in ('spi','line'):
            need(self.layout.startswith('regional') and self.engines==('m4',)*3,'Short serial only')
        else:
            need('ecp' not in self.engines,'Pair needs separate link')

    def engine(self,job):
        return self.engines[JOBS.index(job)]

    @property
    def group(self):
        return 2 if self.network=='pair' else 4

    @property
    def shared(self):
        return self.layout.endswith('_bus')


# Structured counterfactuals. Keep the electronics fixed to isolate location.
BUY=('c1','x1','x1')
PER=('m4',)*3
PAIR=('ecp',)*3
PLANS={
    'buy':Architecture('local_bus',BUY,'can'),
    'buy-n1':Architecture('local_bus',('c1','n1','x1'),'can'),
    'buy-near':Architecture('regional_bus',BUY,'can'),
    'heavy-only':Architecture('local_bus',('c1','x1','m4'),'can'),
    'buy-small':Architecture('local_bus',('c1','m4','m4'),'can'),
    'local':Architecture('local_bus',PER,'can'),
    'local-star':Architecture('local_star',PER,'can'),
    'region':Architecture('regional_bus',PER,'spi'),
    'region-star':Architecture('regional_star',PER,'spi'),
    'line':Architecture('regional_bus',PER,'line'),
    'pair':Architecture('regional_bus',PAIR,'pair'),
    'central':Architecture('central',PAIR,'pair'),
}


@dataclass(frozen=True)
class System:
    name:str='region'
    axes:int=24
    cells:int=8
    gear:int=8
    brakes:str='motor'
    length:float=1.35
    bank:str='ZS'
    condition:str='change'

    def __post_init__(self):
        need(self.name in PLANS and self.axes in (24,48) and self.cells in (8,10)
             and self.gear in (8,12) and self.brakes in SUPPORT and self.length>0.,'System')
        need(self.bank in ('FS','ZS','ZL') and self.condition in ('initial','change','missing'),'Storage')

    @property
    def plan(self):
        return PLANS[self.name]

    @property
    def wire(self):
        return harness.Setting(axes=self.axes,gear=self.gear,cells=self.cells,length=self.length)

    def reduction(self,k):
        return self.gear if k=='H' else shop.PROF[k]['gear']

    def brake(self,k):
        return support.BRAKES[SUPPORT[self.brakes][k]] if k!='P' else None

    def store(self,k):
        return inventory()[k,self.reduction(k),self.cells,self.bank,self.condition]

    def cooler(self,k):
        model=self.plan.engine(k)
        return 'fan_12v' if model=='x1' and k=='H' else 'fan_5v' if model=='n1' else 'none'

    def rate(self,k):
        model=self.plan.engine(k)
        if model in ('m4','ecp'):return 60000
        if k=='H' and self.cells==10 and self.gear==8:return 17000
        return 15000


@lru_cache(maxsize=1)
def inventory():
    rows=gate_result.read('reservoir')
    out={(x['motor'],x['gear'],x['cells'],x['family'],x['condition']):x for x in rows}
    need(len(out)==len(rows)==160,'Bank inventory')
    return out
