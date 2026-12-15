"""Do not assign full winding energy to both bus voltage and current at once.

The original disconnect bound remains a separate primary screen. This extra
bound assumes a single streaming source after the switches are blocked, the
passively rectified three-wire machine. No other current or energy enters.
"""
import argparse
from dataclasses import dataclass,replace
import math
import itertools
from functools import lru_cache

from . import coast,island,reservoir,pricing
from .held import HERE,EVIDENCE,ROOT,digest,canonical,data_hash,need
from .baseline import save,rounded,tab
from .source_window import read

INF=math.inf
ZS=reservoir.CANS['ZS']


def energy_bound(v,emf,c,L,j,r):
    """Closed form maximum on an ellipse. Assumes constant winding L and C."""
    need(v>emf>=0. and min(L,c)>0. and min(j,r)>=0.,'Energy model inputs')
    width=(v-emf)**2+2.*j/c
    return emf+math.sqrt(width*(1.+2.*c*r*r/(3.*L)))


def voltage(upper,emf,c,L,i,delay,r,lower=None):
    """Return old, tightened and delay voltage bounds. Two-sided cutoff uncertainty."""
    need(all(math.isfinite(k) for k in [upper,emf,c,L,i,delay,r]) and
         min(upper,c,L)>0 and min(i,delay,r,emf)>=0.,'Physical inputs')
    lower=upper if lower is None else lower
    need(0.<lower<=upper,'Voltage uncertainty')
    v=upper+i*delay/c
    first=v+i*r
    if lower-i*delay/c<=emf:
        return INF,INF,first
    j=L*i*i
    old=island.envelope(upper,emf,c,i,j,delay,r)
    simultaneous=energy_bound(v,emf,c,L,j,r)
    return old,min(old,max(first,simultaneous)),first


def replay():
    """Independent check against archived 25 ns trajectories and the solver set."""
    observed=read('coast.csv')
    circuits=read('coast-spice.csv')
    cases=list(coast.jobs())
    rows=[]
    for sample,obs in zip(cases,observed,strict=True):
        a=sample.a
        name=sample.name
        need(obs['name']==name and abs(float(obs['start_V'])-sample.initial)<1.e-5
             and abs(float(obs['peak_line_V'])-a.emf)<1.e-5 and
             abs(float(obs['effective_uF'])-a.c*1.e6)<1.e-4, 'Unmatched coast '+name)
        old,new,unused=voltage(a.trip,a.emf,a.c,a.L,a.i,a.dt,a.esr)
        readings=[r for r in circuits if r['case']==name]
        witness=float(obs['peak_terminal_V'])
        cv=max((float(r[k]) for r in readings for k in ['ng_V','xy_V']),default=None)
        state='other starting point' if sample.start is not None else 'speed or delay' if not math.isfinite(old) else 'compared'
        row=dict(case=name,status=state,limit_V=a.budget,coast_V=witness,solver_pairs=len(readings),
                 maximum_solver_V=cv if cv is not None else '',original_V='',joint_V='',
                 improvement_V='',margin_over_trial_V='',margin_over_solver_V='')
        if state=='compared':
            need(abs(old-float(obs['bound_V']))<.00001 and new<=old,'Original bound changed '+name)
            need(witness<=new+.002,'Counterexample to joint estimate '+name)
            if cv is not None:
                need(cv<=new+.002,'Solver exceeds revised bound '+name)
            row.update(original_V=old,joint_V=new,improvement_V=old-new,margin_over_trial_V=new-witness,
                       margin_over_solver_V=new-cv if cv is not None else '')
        else:
            need(obs['bound_V']=='','Omitted a reference '+name)
        rows.append(rounded(row))
    need(sum(x['solver_pairs'] for x in rows)==len(circuits),'Unmatched solver check')
    return rows


@dataclass(frozen=True)
class Storage:
    job:str='H'
    ratio:int=12
    series:int=9
    offset:float=1.
    latency:float=10.
    speed:float=1.
    part:reservoir.Can=ZS
    headroom:float=0.

    def __post_init__(self):
        need(self.series in (9,10) and (self.job,self.ratio) in
             [('H',8),('H',12),('P',10),('arm',8)] and self.latency>=0. and self.speed>=0.
             and self.headroom>=0. and self.part.volts>=self.budget,'Study envelope')
        need(self.trip>4.2*self.series,'Below source ceiling')

    @property
    def trip(self):
        return {9:42.5,10:47.}[self.series]+self.offset

    @property
    def budget(self):
        return {9:50.,10:55.}[self.series]-self.headroom

    @lru_cache(maxsize=8192)
    def model(self):
        return island.Island(self.job,self.ratio,8,latency_us=self.latency,ratio=self.speed)

    def bounds(self,n):
        need(type(n) is int and n>=1,'Active capacitor count')
        a=self.model()
        c=n*self.part.uF*self.part.factor*.8e-6
        r=self.part.mohms*.002/n
        # The improved expression need not decrease with C for arbitrary
        # resistance. Its squared radical is separately convex in C and L.
        # Maximize it at the four corners, retain the original worst case.
        old,_,pre=voltage(self.trip,a.emf,c,a.L,a.i,a.dt,r)
        if not math.isfinite(old):return INF,INF,pre
        both=pre
        for ck,l in itertools.product([c,n*self.part.uF*1.20e-6],[a.axis.L*.85+1.e-6,a.L]):
            u=self.trip+a.i*a.dt/ck
            both=max(both,energy_bound(u,a.emf,ck,l,l*a.i**2,r))
        return old,min(old,both),pre


def allowance(s,n,upper,measure):
    """Largest allowed value in [0,upper], including velocity preconditions."""
    def ok(t):
        x=replace(s,**{measure:t})
        return x.bounds(n)[1]<=x.budget
    if not ok(0.):
        return ''
    need(not ok(upper),'Unbracketed cutoff search')
    low=0.
    for _ in range(44):
        mid=.5*(low+upper)
        if ok(mid):low=mid
        else:upper=mid
    return low


def margins():
    out=[]
    for series,gear in [(9,12),(9,8),(10,8),(10,12)]:
        for parts,inc,us in itertools.product((5,6,7,8,10,11,12),(-1.,0.,1.),(1.,5.,10.)):
            s=Storage(ratio=gear,series=series,offset=inc,latency=us)
            a=s.model()
            old,combined,first=s.bounds(parts)
            slow=allowance(s,parts,500.,'latency')
            fastest=allowance(s,parts,10.,'speed')
            out.append(rounded(dict(series=series,ratio=gear,active=parts,late_V=s.trip,
                delay_us=us,speed_rad_s=a.w,budget_V=s.budget,original_V=old,delay_bound_V=first,
                joint_V=combined,remaining_V=s.budget-combined,delay_ceiling_us=slow,
                speed_ceiling_rad_s=fastest*a.w if fastest!='' else '')))
    return out

@lru_cache(maxsize=1)
def demand():
    rows=read('rail-choice-storage.csv')
    return {(int(r['window']),r['job'],int(r['gear'])):r for r in rows
        if r['window'] in ('9','10') and r['condition']=='change' and
        float(r['speed_ratio'])==1. and float(r['extra_trip_V'])==0.}


def count(s):
    row=demand()[s.series,s.job,s.ratio]
    run=float(row['continuous_A'])
    first=second=None
    for n in range(1,65):
        rating=n*s.part.current/(1.25 if n>1 else 1.)
        if rating<run:continue
        old,new,_=s.bounds(n)
        if new<=s.budget and second is None:
            second=n
        if old<=s.budget:
            first=n
            break
    return first,second


def inventory():
    studies=[('earlier',0.,5.,1.,0.),('slower',1.,10.,1.,0.),
             ('quicker',1.,1.,1.,0.),('forced',1.,10.,2.,0.),
             ('tight',1.,10.,1.,4.),('external',1.,10.,4.,0.)]
    for series,gear in [(9,12),(9,8),(10,8),(10,12)]:
        for label,inc,delay,speed,tighter in studies:
            for part in reservoir.CANS.values():
                ss=[Storage(k,g,series,inc,delay,speed if k=='H' else 1.,part,tighter)
                    for k,g in [('P',10),('arm',8),('H',gear)]]
                by_job=[count(s) for s in ss]
                if part.code=='ZS' and label=='earlier':
                    need(all(x==int(demand()[s.series,s.job,s.ratio]['installed'])
                             for s,(x,_) in zip(ss,by_job)),'Original inventory discrepancy')
                for j,name in enumerate(['original','joint']):
                    active=[x[j] for x in by_job]
                    full=all(active)
                    n=sum(active)*8 if full else None
                    k=ss[-1]
                    h=active[-1]
                    heavy=demand()[series,'H',gear]
                    frac=reservoir.fraction(float(heavy['continuous_A']),float(heavy['peak_A']),
                                   h*part.current/(1.25 if h>1 else 1.)) if h else ''
                    def usd(qty):
                        return pricing.unit(part.part,qty)*qty if qty and part.part in pricing.BOOK else ''
                    attempt=k.model().emf>=k.trip
                    status='within screen' if full else 'motor voltage' if attempt else 'no count through 64'
                    yield rounded(dict(series=series,gear=gear,case=label,method=name,part=part.code,
                        trip_V=k.trip,delay_us=delay,budget_V=k.budget,heavy_rad_s=k.model().w,
                        status=status,light=active[0] or '',arm=active[1] or '',heavy=h or '',
                        heavy_V=k.bounds(h)[j] if h else '',heavy_peak_fraction=frac,
                        caps_24=n or '',indexed_USD=usd(n),cylinder_cm3=n*part.volume if full else '',
                        ZS_body_g=2.414*n if full and part.code=='ZS' else '',
                        with_one_open_each_USD=usd(n+24 if full else None)))


def verify(record=False):
    sources=[HERE/p for p in ('cutoff_room.py','island.py','actuator.py','coast.py','reservoir.py',
                 'pricing.py','source_window.py','evidence/coast.csv','evidence/coast-spice.csv',
                 'evidence/rail-choice-storage.csv')]
    sources.extend([reservoir.SOURCE,pricing.PRICES,island.PROFILES])
    rec=dict(inputs={str(p.relative_to(ROOT)):digest(p) for p in sources},tables={})
    for k,rows in [('replay',replay()),('margin',margins()),('inventory',list(inventory()))]:
        output=tab(rows)
        save(EVIDENCE/('cutoff-'+k+'.csv'),output,record)
        rec['tables'][k]=data_hash(output.encode())
        print(k,len(rows))
    save(EVIDENCE/'cutoff-room.json',canonical(rec),record)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    verify(p.parse_args().record)
