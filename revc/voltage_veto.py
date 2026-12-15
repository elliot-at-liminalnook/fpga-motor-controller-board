"""Can an independent overvoltage path distinguish a valid return from a disconnected drive?

This is a budget for a prospective circuit. Propagation on arbitrary ramps,
startup and failure independence are unverified. No board or trip setting.
"""
import argparse
import itertools
import math
from dataclasses import asdict,dataclass,replace
from functools import lru_cache
from . import cutoff_room as cut
from .baseline import rounded,save,tab
from .held import HERE,ROOT,EVIDENCE,canonical,digest,data_hash,need
from .source_window import read

TI='https://www.ti.com/lit/ds/symlink/'
PAPERS={'tlv3202':('SBOS561C p5','c906e41a02f11b40b9b2f748623dda778bc170d94a3cac9a4d402ee7cb9bfaf2'),
        'ref34':('SBAS804G pp6-7','dae4f764918995a93cba6cf43b8cbd55852d28e9961fd38cdb532fd6f1f619a6'),
        'tlv4041':('SNVSB04C pp2,6-7,14-17','e93186cbdd27f092635a4a100d7d11fade6bf962901a1255dc657e44b42132e3'),
        'tps3701':('SBVS240C pp5-6','27c94a6c3a243bf539e98942d26f0bd9ed979c5775c12cf86b7c1a8c3d7d9560')}


@dataclass(frozen=True)
class Detector:
    ref:float
    error_mV:float
    od_mV:float
    delay_us:float
    bias_nA:float
    supply:float
    timing:str


DEVICES={
    # REF3425 allowance 5 mV, TLV3202 offset 6 mV, hysteresis trial
    # 2.4 mV, supply and common-mode allowance 0.8 mV.
    'separate':Detector(2.5,14.2,20.,.055,5.,5.,'table delay with assumed ramp response'),
    'TLV4051R1':Detector(1.2,12.,100.,.36,5.,3.3,'typical, bias allowance assumed'),
    # INB going high makes OUTB go low. The delay subscript is for
    # the INPUT direction in the TPS3701 table, not output direction.
    'TPS3701':Detector(.4,3.,10.,28.1,25.,24.,'typical, rising input at 24 V')
}
DIVIDERS={
    ('separate',9):(29.4,30.1,30.9,31.6,32.4),
    ('separate',10):(32.4,33.2,34.,34.8,35.7),
    ('TLV4051R1',9):(61.9,63.4,64.9,66.5,68.1),
    ('TLV4051R1',10):(69.8,71.5,73.2,75.,76.8),
    ('TPS3701',9):(187.,191.,196.,200.,205.),
    ('TPS3701',10):(210.,215.,221.,226.,232.)
}
FILTERS=(100,220,330,470,680,1000,1500,2200,3300,4700)


@dataclass(frozen=True)
class Scenario:
    family:str='separate'
    upper_k:float=30.9
    bottom_k:float=2.
    pf:float=680.
    leg:float=.003
    tolerance:float=.15
    injected_V:float=8.
    duration_ns:float=25.
    downstream_us:float=1.
    lift_V:float=1.

    def __post_init__(self):
        need(self.family in DEVICES and min(self.upper_k,self.bottom_k,self.pf)>0. and
             0.<=self.leg<.1 and 0.<=self.tolerance<1. and
             min(self.injected_V,self.duration_ns,self.downstream_us,self.lift_V)>=0.,
             'Unsupported filter')

    @property
    def sensor(self):
        return DEVICES[self.family]

    @property
    def time_us(self):
        return self.pf*.001/(1./self.bottom_k+1./self.upper_k)

    def limits(self):
        d=self.sensor
        ratio=self.upper_k/self.bottom_k
        b=(1.+self.leg)/(1.-self.leg)
        bias=d.bias_nA*1.e-6*self.upper_k*(1.+self.leg)
        first=(d.ref-d.error_mV*.001)*(1.+ratio/b)-bias
        last=(d.ref+d.error_mV*.001)*(1.+ratio*b)+bias
        qualifying=last+d.od_mV*.001*(1.+ratio*b)
        short=self.time_us*(1.-self.leg)*(1.-self.tolerance)
        long=self.time_us*(1.+self.leg)*(1.+self.tolerance)
        return first,last,qualifying,short,long


def interference(amplitude,duration,period,tau):
    """Output excursion from a repeated unipolar disturbance at the bus.

    At most duration total on-time in any sliding period. A falling
    exponential gives the most weight to the most recent duration of each.
    """
    need(amplitude>=0. and 0.<=duration<=period and min(period,tau)>0.,'Pulse envelope')
    return amplitude*math.expm1(-duration/tau)/math.expm1(-period/tau)


@lru_cache(maxsize=12)
def returning(n,g):
    row,=[r for r in read('rail-choice-supply.csv') if
           (r['window'],r['implementation'],r['axes'],r['reduction'],r['offer_A'])==
           (str(n),'region','24',str(g),'150.0')]
    return float(row['full_V'])+float(row['return_lift_V'])


def analyze(s,m,active,heavy_gear=12):
    """Return both the false-alarm and missed-trip sides at a common threshold."""
    k=m.ratio if m.job=='H' else heavy_gear
    need(k in (8,12) and type(active) is int and active>=1 and m.part.code=='ZS','Installation')
    first,late,qual,short,long=s.limits()
    d=s.sensor
    trial=m.model()
    cap=active*96. # effective µF
    r=.03/active
    step=trial.i*r
    slew=trial.i/cap
    carrier=1.e6/60000.
    ripple=slew*carrier/4.
    pulse=interference(s.injected_V,s.duration_ns*.001,carrier,short)
    hub=returning(m.series,k)
    nuisance=hub+s.lift_V+ripple+step+pulse
    delay=d.delay_us+s.downstream_us
    # Error at the internal capacitor when the FILTER sees the decision.
    # Both signs must allow for full terminal current, lag and interference.
    hidden=step+slew*long+pulse
    lower=first-hidden
    upper=qual+hidden
    need(lower>0.,'No positive threshold')
    prior=replace(m,offset=upper-m.trip+m.offset,latency=delay)
    older,combined,pre=prior.bounds(active)
    if lower-slew*delay<=trial.emf:
        older=combined=math.inf
    room=first-nuisance
    after=m.budget-older
    both=m.budget-combined
    state=('no passive bound' if not math.isfinite(older) else 'both miss' if min(room,after)<0. and max(room,after)<0.
           else 'early' if room<=0. else 'late' if after<0. else 'model window')
    return rounded(dict(cells=m.series,heavy_gear=k,job=m.job,gear=m.ratio,count=active,
        rad_s=trial.w,family=s.family,upper_k=s.upper_k,lower_k=s.bottom_k,pF=s.pf,
        disturbance_V=s.injected_V,total_ns=s.duration_ns,downstream_us=s.downstream_us,
        carrier_us=carrier,winding_bound_A=trial.i,bank_uF=cap,estimated_mean_V=hub,
        extra_V=s.lift_V,capacitive_V=ripple,resistive_V=step,noise_V=pulse,
        early_V=first,static_late_V=late,overdrive_V=qual-late,tau_min_us=short,tau_max_us=long,
        ramp_V=slew*long,capacitor_ceiling_V=upper,qual_to_off_us=delay,
        active_ceiling_V=pre,limit_V=m.budget,
        original_V=older if math.isfinite(older) else '',joint_V=combined if math.isfinite(combined) else '',
        early_room_V=room,late_room_V=after if math.isfinite(after) else '',
        joint_room_V=both if math.isfinite(both) else '',
        smaller_room_V=min(room,after) if math.isfinite(after) else '',
        divider_at_limit_mW=m.budget**2/(s.upper_k+s.bottom_k),status=state))


def explore(duration=25.,delay=1.,extra=0):
    for series,gear in [(9,12),(9,8),(10,8),(10,12)]:
        for job,g in [('P',10),('arm',8),('H',gear)]:
            m=cut.Storage(job,g,series)
            n=int(cut.demand()[series,job,g]['installed'])+extra
            for family in DEVICES:
                for upper,pf in itertools.product(DIVIDERS[family,series],FILTERS):
                    yield analyze(Scenario(family,upper,pf=pf,duration_ns=duration,downstream_us=delay),m,n,gear)

VARIATIONS={'baseline':(25.,1.),'challenge':(100.,5.),'longer':(300.,5.)}
PLANS=[(9,12),(9,8),(10,8),(10,12)]


def common(rows):
    """Apply one detector design to all three kinds of drive in an installation."""
    group={}
    for r in rows:
        key=tuple(r[x] for x in ('cells','heavy_gear','family','upper_k','pF'))
        group.setdefault(key,[]).append(r)
    for key,entries in group.items():
        n,g,f,u,cap=key
        need(sorted(e['job'] for e in entries)==['H','P','arm'],'Missing window case')
        def room(name):
            e=min(entries,key=lambda r:r[name])
            return e[name],e['job']
        early,left=room('early_room_V')
        late,right=room('late_room_V')
        yield dict(cells=n,gear=g,detector=f,upper_k=u,pF=cap,early_V=early,early_axis=left,
                   late_V=late,late_axis=right,minimum_V=min(early,late),
                   count_24=sum(r['count'] for r in entries)*8,
                   meets=int(all(r['status']=='model window' for r in entries)))


def choose(rows,scenario):
    choices=list(common(rows))
    for (n,g),f in itertools.product(PLANS,DEVICES):
        options=[r for r in choices if (r['cells'],r['gear'],r['detector'])==(n,g,f)]
        need(len(options)==len(FILTERS)*len(DIVIDERS[f,n]),'Incomplete detector sweep')
        win=max(options,key=lambda r:r['minimum_V'])
        yield dict(scenario=scenario,**win,tried=len(options),inside=sum(r['meets'] for r in options))


def options(n,gear,family,pf,upper,timing):
    """Minimum active components to satisfy the original voltage and ripple checks."""
    out=dict(cells=n,gear=gear,detector=family,upper_k=upper,pF=pf)
    duration,delay=VARIATIONS[timing]
    scenario=Scenario(family,upper,pf=pf,duration_ns=duration,downstream_us=delay)
    results=[]
    for job,g in [('H',gear),('arm',8),('P',10)]:
        m=cut.Storage(job,g,n)
        base=int(cut.demand()[n,job,g]['installed'])
        for active in range(base,25):
            row=analyze(scenario,m,active,gear)
            if row['status']=='model window':
                out[job]=active
                results.append(row)
                break
        else:
            return None
    qty=sum(r['count'] for r in results)*8
    return dict(**out,minimum_V=min(r['smaller_room_V'] for r in results),total_24=qty,
                capacitor_USD=round(cut.pricing.unit(cut.ZS.part,qty)*qty,4))


def expanded():
    for (n,gear),detector in itertools.product(PLANS,DEVICES):
        fits=[r for u,pf in itertools.product(DIVIDERS[detector,n],FILTERS)
              if (r:=options(n,gear,detector,pf,u,'challenge')) is not None]
        if fits:
            best=min(fits,key=lambda r:(r['total_24'],-r['minimum_V']))
        else:
            best=dict(cells=n,gear=gear,detector=detector,upper_k='',pF='',H='',arm='',P='',
                      minimum_V='',total_24='',capacitor_USD='')
        yield dict(**best,solutions=len(fits))


def limits():
    """Stress the fixed shared candidate, including limits the filter alone cannot fix."""
    for n,gear in PLANS:
        for job,g in [('P',10),('arm',8),('H',gear)]:
            s=Scenario(upper_k=30.9 if n==9 else 34.8,pf=1500)
            a=int(cut.demand()[n,job,g]['installed'])
            for duration,delay,rate in itertools.product((0.,25.,100.,300.),(1.,5.,10.),(1.,2.,4.) if job=='H' else (1.,)):
                m=cut.Storage(job,g,n,speed=rate)
                yield analyze(replace(s,duration_ns=duration,downstream_us=delay),m,a,gear)


def verify(record=False,local=False):
    sheets={}
    for f,(drawing,sha) in PAPERS.items():
        url=TI+f+'.pdf'
        if local:
            p=ROOT/'docs/datasheets/revc'/(f+'.pdf')
            need(p.is_file() and digest(p)==sha,'Missing or changed TI document '+url)
        sheets[f]=dict(source=url,drawing=drawing,sha256=sha)
    files=[HERE/f for f in ('voltage_veto.py','cutoff_room.py','island.py','actuator.py',
           'pricing.py','reservoir.py','source_window.py','evidence/rail-choice-storage.csv',
           'evidence/rail-choice-supply.csv')]+[cut.pricing.PRICES,cut.reservoir.SOURCE,cut.island.PROFILES]
    meta=dict(inputs={str(p.relative_to(ROOT)):digest(p) for p in files},
              source=sheets,detectors={k:asdict(v) for k,v in DEVICES.items()},tables={})
    all_rows=[]; selection=[]
    for name,(duration,delay) in VARIATIONS.items():
        rows=list(explore(duration,delay))
        all_rows.extend(rows)
        selection.extend(choose(rows,name))
    for suffix,rows in [('search',selection),('sweep',all_rows),('added',list(expanded())),('fixed',list(limits()))]:
        body=tab(rows)
        save(EVIDENCE/('voltage-'+suffix+'.csv'),body,record)
        meta['tables'][suffix]=data_hash(body.encode())
        print(suffix,len(rows))
    save(EVIDENCE/'voltage-veto.json',canonical(meta),record)
    print('Four TI sources verified' if local else 'SKIPPED local sheet validation. Use --local.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    parser.add_argument('--local',action='store_true')
    verify(**vars(parser.parse_args()))
