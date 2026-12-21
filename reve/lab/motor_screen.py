"""Match H, arm and P task effort with actual three-phase catalog motors.

Independent of the controller. Use the prior rotating pulse solver without
changing the original experiment or its outputs. No release thresholds set.
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from hashlib import sha256
from itertools import product
import json
from math import sqrt, pi, hypot

from revc import winding_cycle as waves
from . import catalog
from .buy import PROFILES
from .records import check, receipt, compare, EVIDENCE, csv_text, OUT

PROFILE=json.loads(PROFILES.read_bytes())
RATIOS=(1,2,4,6,8,9,10,11,12,14,16,20,24)
RATES=(15,20,40,60,100)
RAILS=(6,9,10,12)
REQUESTS={'H':.05,'P':.005,'arm':.025}
STATUS=('rated inputs','combined')
SPEED={'BW':110.,'N34':3000.}
INPUTS=[__file__,PROFILES,'reve/lab/catalog.py','reve/lab/buy.py','reve/reference/contract.json',
    catalog.RAW,'reve/evidence/catalog.json','docs/rev-e/MOTOR-SCREEN.md',
    'revc/winding_cycle.py','revc/bus_pulses.py','reve/lab/records.py']


@dataclass(frozen=True)
class Phase:
    """Axis fields used in revc.winding_cycle.Point. SI and peak phase."""
    R: float
    L: float
    K: float
    poles: int
    G: float
    series: float=.005
    util: float=.90

    @property
    def Rs(self):
        return self.R+self.series


@dataclass(frozen=True)
class Spec:
    job:str
    motor:str
    gear:int
    cells:int
    condition:str

    def __post_init__(self):
        check(self.motor in catalog.OD and (self.motor!='BW' or self.gear==1) and
              self.job in REQUESTS and self.condition in STATUS and self.cells in RAILS
              and self.gear in RATIOS, 'profile or mechanism')

    def build(self):
        m=catalog.winding(self.motor)
        h=PROFILE[self.job]
        scale=(1.,1.,1.,0.) if self.condition==STATUS[0] else (1.30,.55,.90,.10)
        a=Phase(m.R*scale[0],m.Ld*scale[1],m.K*scale[2],m.pairs,self.gear)
        eta=(h['eff']-scale[3]) if self.gear>1 else 1.
        # Available motor inputs do not depend on the proposed stage.
        source=h['eff']*h['gear']*h['kt']
        mult=source/(eta*a.G*a.K)
        return a,h,eta,mult


def specs():
    for j,k,g,c,t in product(REQUESTS,catalog.OD,RATIOS,RAILS,STATUS):
        if k!='BW' or g==1:
            yield Spec(j,k,g,c,t)


def averaged(case):
    a,h,eta,m=case.build()
    d=catalog.data()[case.motor]
    w=h['speed']
    high,low=case.cells*4.2,case.cells*2.9*.95
    steady,request,fine=[m*x for x in (h['continuous'],h['peak'],REQUESTS[case.job])]
    rpm=w*a.G*30/pi
    motor_max=SPEED.get(case.motor)
    shaft=a.K*request*a.G*w
    winding=1.5*a.R*request**2
    power=shaft+winding+1.5*a.series*request**2
    # Independent voltage occupancy via direct/quadrature fields and
    # recomputation of shaft power using the original demand.
    vd=-a.L*request*a.poles*a.G*w
    vq=a.Rs*request+(2/3)*a.K*a.G*w
    vneed=hypot(vd,vq)*sqrt(3)/a.util
    check(abs(1.5*vq*request-power)<1e-8 and abs(shaft*eta-h['peak']*h['gear']*h['kt']*
           h['eff']*w)<1e-8,'task power')
    stage_hold=steady<=h['continuous']+1e-9
    stage_peak=request<=h['peak']+1e-9
    forced=d['fan_A'] or d['cont_A']
    gates=(steady<=forced,request<=d['peak_A'],stage_hold,stage_peak,
           vneed<=low,not motor_max or rpm<=motor_max)
    tags=('motor hold','motor peak','stage hold','stage peak','voltage','speed above rated')
    return dict(job=case.job,motor=case.motor,gear=case.gear,cells=case.cells,test=case.condition,
            rpm=rpm,electrical_Hz=rpm/60*a.poles,low_V=low,high_V=high,
            required_V=vneed,hold_A=steady,peak_A=request,change_mA=1000*fine,
            hold_copper_W=1.5*a.R*steady**2,peak_copper_W=winding,bridge_output_W=power,
            free_air=int(steady<=d['cont_A']),forced_capacity=int(gates[0]),
            motor_burst=int(gates[1]),stage_amplitude=int(stage_hold and stage_peak),
            voltage=int(vneed<=low),speed_known=int(bool(motor_max)),
            challenge_V=sqrt(3)*hypot(2*vd,vq+(2/3)*a.K*a.G*w)/a.util,
            eligible=int(all(gates)),issues=' + '.join(name for name,b in zip(tags,gates) if not b))


def point(case,rate,mode,voltage=None):
    a,h,_,mult=case.build()
    values={'hold':h['continuous'],'move':h['continuous'],'burst':h['peak'],
            'fine':REQUESTS[case.job],'zero':0.}
    return waves.Point(a,case.cells*4.2 if voltage is None else voltage,
                       rate*1000,values[mode]*mult,0. if mode=='hold' else h['speed'])


def switched(item,n=243,order=4):
    s,rate=item
    ref=averaged(s)
    check(ref['voltage'],'insufficient modulation')
    outcomes={}
    for mode in ('burst','fine','zero','hold','move'):
        p=point(s,rate,mode)
        if mode=='burst':
            check(abs(p.margin-(p.v-ref['required_V'])*p.axis.util)<1e-8,'point voltage')
        outcomes[mode]=waves.evaluate(p,n,order)
    b,f,z,h,m=[outcomes[k] for k in ('burst','fine','zero','hold','move')]
    step=(f['iq_A']-z['iq_A'])*1e3
    pair=f['pair_error_mA']-z['pair_error_mA']
    target=ref['change_mA']
    return dict(job=s.job,motor=s.motor,gear=s.gear,cells=s.cells,test=s.condition,kHz=rate,
          stage_amplitude=ref['stage_amplitude'],eligible=ref['eligible'],
          hold_A=ref['hold_A'],burst_A=ref['peak_A'],change_mA=target,
          burst_seen_A=b['phase_A'],burst_upper_A=b['phase_upper_A'],
          burst_missed_A=b['phase_upper_A']-ref['peak_A'],
          peak_copper_W=b['copper_W'],move_copper_W=m['copper_W'],hold_copper_W=h['copper_W'],
          hold_ripple_A=h['iqripple_A'],burst_ripple_A=b['iqripple_A'],
          zero_offset_mA=z['q_error_mA'],fine_real_mA=f['iq_A']*1e3,
          fine_pair_mA=f['iq_A']*1e3+f['pair_error_mA'],fine_ripple_A=f['iqripple_A'],
          step_real_mA=step,step_pair_mA=step+pair,
          pair_err_pct=100*(step+pair-target)/target,
          burst_over_motor=int(b['phase_upper_A']>catalog.data()[s.motor]['peak_A']),
          burst_over_72_A=int(b['phase_upper_A']>72),
          balance_uW=max(abs(u['balance_W']) for u in outcomes.values())*1e6)


def trial_keys(case):
    d=averaged(case)
    # All near-viable cases, with the original gear preserved as a negative control.
    return bool(d['voltage'] and (d['eligible'] or case.gear==PROFILE[case.job]['gear']
               or case.gear==1 or (d['motor_burst'] and d['forced_capacity'] and
                   d['peak_A']<=PROFILE[case.job]['peak']*1.25)))


def tidy(rows):
    return [{k:round(v,8) if type(v) is float else v for k,v in r.items()} for r in rows]


def signs(rows):
    out=[]
    for job,rate in product(('P','arm','H'),RATES):
        panel=[r for r in rows if r['eligible'] and r['job']==job and r['kHz']==rate]
        out.append(dict(job=job,kHz=rate,amplitude_cases=len(panel),
               nonpositive_mean=sum(r['fine_real_mA']<=0 for r in panel),
               nonpositive_read=sum(r['fine_pair_mA']<=0 for r in panel),
               different_sign=sum((r['fine_real_mA']>0)!=(r['fine_pair_mA']>0) for r in panel),
               worst_step_pct=max(abs(r['pair_err_pct']) for r in panel),
               burst_over_72=sum(r['burst_over_72_A'] for r in panel)))
    return out


def key(r):
    return r['job'],r['motor'],r['gear'],r['cells'],r['test']


def summary(dcs,rows):
    book={key(x):x for x in dcs}
    results=[]
    for j,k,c,t in product(REQUESTS,catalog.OD,RAILS,STATUS):
        live=[x for x in rows if (x['job'],x['motor'],x['cells'],x['test'])==(j,k,c,t)
              and x['eligible']]
        for rate in RATES:
            sample=[x for x in live if x['kHz']==rate]
            passing=[x for x in sample if not x['burst_over_motor']
                     and (not x['burst_over_72_A'] or x['job']!='H')]
            b=min(passing,key=lambda x:x['gear']) if passing else None
            original=book.get((j,k,PROFILE[j]['gear'] if k!='BW' else 1,c,t))
            results.append(dict(job=j,motor=k,cells=c,test=t,kHz=rate,
               original_gear=original['gear'],original_peak_A=original['peak_A'],
               original_issues=original['issues'],amplitude_options=len(sample),
               guarded_options=len(passing),least_ratio=b['gear'] if b else None,
               first_peak_A=b['burst_upper_A'] if b else None,
               fine_target_mA=b['change_mA'] if b else None,
               absolute_fine_mA=b['fine_pair_mA'] if b else None))
    return results


def run(record=False,raw=False,workers=1):
    check(1<=workers<=4,'worker count')
    noms=list(specs())
    averages=[averaged(s) for s in noms]
    cases=[(s,f) for s in noms if trial_keys(s) for f in RATES]
    print(len(averages),'moving cases;',len(cases),'five-waveform trials',flush=True)
    with ProcessPoolExecutor(max_workers=workers) as pool:
        rows=[]
        for i,r in enumerate(pool.map(switched,cases,chunksize=10),1):
            rows.append(r)
            if i%1000==0:
                print(i,flush=True)
    table=summary(averages,rows)
    reduced=[r for r in rows if r['cells']==9 and r['gear'] in (1,6,8,9,10,11,12,14,16,20)
             and r['kHz'] in (15,20,60)]
    out=[]
    for name,tab in [('motion',averages),('pulse',reduced),('options',table),('sign',signs(rows))]:
        file=EVIDENCE/('match-'+name+'.csv')
        compare(file,csv_text(tidy(tab)),record)
        out.append(file)
    grid=csv_text(tidy(rows))
    if raw:
        OUT.mkdir(exist_ok=True,parents=True)
        (OUT/'motor-grid.csv').write_text(grid)
    receipt('motor-screen',INPUTS,dict(n_average=len(averages),n_group=len(rows),
        complete_sha256=sha256(grid.encode()).hexdigest(),waveforms=5*len(rows),
        max_balance_uW=max(r['balance_uW'] for r in rows),
        upper_peak_over_motor=sum(r['burst_over_motor'] and r['eligible'] for r in rows),
        over_72=sum(r['burst_over_72_A'] and r['eligible'] and r['job']=='H' for r in rows)),
        record,out)
    print('Waveform grid',len(rows),'retained summary',len(table),flush=True)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--workers',type=int,default=1)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--raw',action='store_true')
    a=ap.parse_args()
    run(a.record,a.raw,a.workers)
