"""Compare local capacitor volume, cost, ripple and disconnect energy on each supply."""
from dataclasses import dataclass
import argparse
import csv
import json
import math

from . import pricing, island, bus_pulses as bp, gate_result
from .held import HERE, EVIDENCE, digest, canonical, data_hash, need
from .baseline import rounded, save, tab

SOURCE = HERE/'reference/capacitors.csv'


@dataclass(frozen=True)
class Can:
    code:str
    part:str
    uF:float
    volts:float
    factor:float
    diameter:float
    length:float
    mohms:float
    rating:float
    multiplier:float

    @property
    def current(self):
        return self.rating*self.multiplier

    @property
    def volume(self):
        return math.pi/4.*self.diameter**2*self.length*.001


def catalog():
    with SOURCE.open() as f:
        for r in csv.DictReader(f):
            p = Can(r['code'],r['part'],*(float(r[k]) for k in (
                'uF','limit_V','min_fraction','diameter_mm','length_mm','spec_mohm',
                'ripple_A','rate_factor_at_60k')))
            need(0.<p.factor<=1. and 0.<p.multiplier<=1. and
                 min(p.volts,p.volume,p.mohms,p.current,p.uF)>0., 'Can parameters')
            yield p


CANS = {part.code:part for part in catalog()}


@dataclass(frozen=True)
class Condition:
    remaining:float=1.    # multiplier on already tolerance-reduced C
    resistance:float=1.   # sensitivity to lumped resistance
    unequal:float=1.      # hottest unit versus equal sharing
    lost:int=0            # disconnection of one unit
    latency:float=5.      # microseconds after late voltage trip

    def __post_init__(self):
        need(0.<self.remaining<=1. and self.resistance>0. and self.unequal>=1. and
             self.lost in (0,1) and self.latency>=0.,'Stress factors')


SCENES = {'initial':Condition(), 'sharing':Condition(unequal=1.25),
          'change':Condition(.8,2.,1.25), 'missing':Condition(.8,2.,1.25,1),
          'late':Condition(latency=50.)}


def task(motor,gear,cells,rows,measured):
    current = bp.actuator.PROF[motor]['continuous']*(8./gear if motor=='H' else 1.)
    peak = bp.actuator.PROF[motor]['peak']*(8./gear if motor=='H' else 1.)
    def match(x,field):
        return x['motor']==motor and x['gear']==gear and (
            (22.04<=x[field]<=33.6) if cells==8 else (27.55<=x[field]<=42.))
    seen=[x for x in rows if match(x,'volts')]
    given=[x for x in measured if match(x,'rail')]
    need(len(seen)==36 and given and all(x['Hz']==60000 for x in seen)
         and all(x['stop']==-1. for x in given), 'Not a completed comparison')
    def largest(a):
        return max([x['capacitor_A'] for x in seen if x['current']==a]+
                   [x['rms28_A'] for x in given if x['amps']==a])
    need(cells in (8,10) and (motor,gear) in bp.PROFILES, 'Unsupported pack')
    return largest(current),largest(peak)


def fraction(run,peak,rating):
    need(min(run,rating)>=0. and peak>=run,'Invalid occupancy')
    if rating<run:return 0.
    if peak<=rating:return 1.
    return (rating**2-run**2)/(peak**2-run**2)


def screen(part,cond,count,job,run,peak):
    n = count-cond.lost
    need(n>0 and type(n) is int and part.volts>=job.budget, 'No credible local storage')
    c = n*part.uF*part.factor*cond.remaining
    esr = part.mohms*cond.resistance/n
    high = island.envelope(job.trip,job.emf,c*1.e-6,job.i,job.J,job.dt,esr*.001)
    rating = n*part.current/(cond.unequal if n>1 else 1.)
    return c,esr,high,rating


def choice(motor,gear,cells,run,peak,part,scenario):
    cond = SCENES[scenario]
    job = island.Island(motor,gear,cells,latency_us=cond.latency)
    first_v = first_i = min_count = None
    for count in range(1+cond.lost,33):
        c,esr,high,rating = screen(part,cond,count,job,run,peak)
        if high<=job.budget and first_v is None:first_v=count
        if rating>=run and first_i is None:first_i=count
        if first_v and first_i:
            min_count=count
            break
    need(min_count is not None and min_count==max(first_v,first_i),'No bank within search')
    price = part.part in pricing.BOOK
    return rounded(dict(motor=motor,gear=gear,cells=cells,part=part.part,family=part.code,
        condition=scenario,continuous_A=run,boost_A=peak,ripple_count=first_i,energy_count=first_v,
        installed=count,remaining=count-cond.lost,capacity_uF=c,proxy_mohm=esr,
        voltage_bound_V=high,budget_V=job.budget,continuous_budget_A=rating,
        boost_fraction=fraction(run,peak,rating),
        balanced_loss_W=run**2*esr/1000.,pulse_loss_W=peak**2*esr/1000.,
        stored_full_J=c*1.e-6*job.full**2/2.,cylinders_cm3=count*part.volume,
        body_height_mm=part.length,can_area_mm2=count*math.pi*part.diameter**2/4.,
        USD_at1=count*pricing.unit(part.part,1) if price else '',
        USD_at100=count*pricing.unit(part.part,100) if price else '',price='index' if price else 'unknown'))


def combine(rows, gear, cells, scenario, picks, axes):
    need(axes in (24,48) and len(picks)==3,'Fleet mix')
    chosen=[]
    for (m,g),family in zip((('P',10),('arm',8),('H',gear)),picks,strict=True):
        select=[x for x in rows if (x['motor'],x['gear'],x['cells'],x['condition'],x['family'])==
                (m,g,cells,scenario,family)]
        need(len(select)==1,'Incomplete or duplicate inventory')
        chosen.append(select[0])
    multiples=axes//3
    counts={}
    for x in chosen:
        counts[x['part']]=counts.get(x['part'],0)+x['installed']*multiples
    known=sum(n*pricing.unit(mpn,n) for mpn,n in counts.items() if mpn in pricing.BOOK)
    absent=sum(n for mpn,n in counts.items() if mpn not in pricing.BOOK)
    def total(k):return sum(x[k] for x in chosen)*multiples
    full=island.RAIL[cells][0]
    nominal=sum(CANS[x['family']].uF*x['installed'] for x in chosen)*multiples
    return rounded(dict(axes=axes,H_gear=gear,cells=cells,condition=scenario,types='/'.join(picks),
        can_count=sum(counts.values()),per_axis='/'.join(str(x['installed']) for x in chosen),
        cost_of_priced_USD=known,unpriced_count=absent,total_USD=known if not absent else '',
        cylinder_cm3=total('cylinders_cm3'),normal_heat_W=total('balanced_loss_W'),
        nominal_mF=nominal*.001,stored_full_J=nominal*.5e-6*full*full,
        energy_at_plus20_J=nominal*.6e-6*full*full))


def verify(record=False):
    for key in ('bus-pulses','supply-pulses'):
        meta=json.loads((EVIDENCE/(key+'.json')).read_text())
        need(all(digest(HERE/k)==v for k,v in meta['methods'].items()),'Stale pulse source')
        sha = meta['table'] if key=='bus-pulses' else meta['tables'][0]
        need(digest(EVIDENCE/(key+'.csv'))==sha,'Stale pulse table')
    estimated = gate_result.read('bus-pulses')
    measured = gate_result.read('supply-pulses')
    banks=[]
    for k,gear in bp.PROFILES:
        for cells in (8,10):
            run,peak=task(k,gear,cells,estimated,measured)
            for part in CANS.values():
                for scenario in SCENES:
                    banks.append(choice(k,gear,cells,run,peak,part,scenario))
    fleet=[combine(banks,gear,cells,condition,picks,n)
           for n in (24,48) for gear in (8,12) for cells in (8,10) for condition in SCENES
           for picks in [*((x,)*3 for x in CANS),('ZT','ZS','ZS'),('ZT','FS','FS'),('ZT','ZL','ZL')]]
    need(len(banks)==160 and len(fleet)==280,'Inventory')
    doc = dict(files={f:digest(HERE/f) for f in ('reservoir.py','island.py','reference/capacitors.csv',
         'reference/interface-prices.csv','pricing.py','evidence/bus-pulses.json','evidence/supply-pulses.json')},
         tables=[data_hash(tab(k).encode()) for k in (banks,fleet)])
    save(EVIDENCE/'reservoir.csv',tab(banks),record)
    save(EVIDENCE/'reservoir-robot.csv',tab(fleet),record)
    save(EVIDENCE/'reservoir.json',canonical(doc),record)
    print(len(banks),'bank checks and',len(fleet),'installed inventories')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    verify(cli.parse_args().record)
