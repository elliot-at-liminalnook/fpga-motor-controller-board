"""Find the narrow fixed-rate choices that satisfy two distinct commercial screens."""
import argparse
import math
from itertools import product
import numpy as np

from . import commercial as c, junction as j, harness as h, actuator as ac, population as pop
from .held import HERE, EVIDENCE, digest, need, data_hash, canonical
from .baseline import rounded, save, tab


def line(job,gear,layout):
    """Per phase at 80 C in the reference harness. One lead and its two terminals."""
    s=h.Setting(gear=gear)
    _,_,phases=h.groups(layout,s)
    subset={p.R(s) for p,k in zip(phases,s.jobs) if h.LABEL[k]==job}
    need(len(subset)==1,'Distinct phase paths')
    return subset.pop()


def stationary(job,gear,device,fan,pack,hz,ambient,lead,angles=360):
    need(job in pop.JOBS and pack in (8,10) and 15000<=hz<=30000 and hz%2==0,'Candidate frequency')
    p=c.PROF[job]
    factor=p['gear']/gear
    current=p['continuous']*factor
    pulse=p['peak']*factor
    vmin,_,v=ac.PACKS[pack]
    path=j.PATH_R[job]+lead
    axis=ac.Axis(job,reduction=1./factor,series=path-p['R'],util=1.-2.4e-6*hz)
    margin=vmin*.95-axis.vbus(pulse,p['speed'])
    load=axis.power(pulse,p['speed'])
    terminal=load['shaft']+load['winding']+1.5*lead*pulse**2
    power=c.power_limit(device,v,hz)
    loss=c.loss_w(device,v,hz,current)
    need(0<=current<=pulse<=c.M[device]['maxCurrent'],'Current rating')
    theta=np.arange(angles)*math.tau/angles
    sensor,temp,_=j.common(device,v,hz,fan,ambient,theta,True,current,path)
    allowed=float(j.thermal_limit(device,sensor,float(temp.max())))
    board=c.M[device]['maxTemp']-sensor
    # Also require the study's published temperature ceilings, even if the
    # gradually reduced current could still make the requested torque.
    hot=c.M[device]['maxJunctionTemp']-float(temp.max())
    steady=(allowed>=current and board>=0. and hot>=0.)
    return dict(job=job,gear=gear,model=device,cooler=fan,cells=pack,ambient_C=ambient,
       rate_Hz=hz,lead_mohm=lead*1000.,continuous_A=current,peak_A=pulse,drive_W=loss,
       input_peak_W=terminal,capacity_W=power,power_margin_W=power-terminal,
       min_rail_margin_V=margin,hold_sensor_C=sensor,hold_junction_C=float(temp.max()),
       board_margin_C=board,junction_margin_C=hot,thermal_cap_A=allowed,
       ceiling_margin_A=allowed-current,static_fit=int(steady),moving_power_fit=int(
           margin>=0. and power>=terminal),both=int(steady and margin>=0. and power>=terminal))


def devices():
    yield 'P',10,'c1','none'
    yield 'arm',8,'n1','fan_5v'
    yield 'arm',8,'x1','none'
    for g in (8,12):
        yield 'H',g,'x1','fan_12v'


def trial():
    for (k,g,m,cool),n,ta,layout in product(devices(),(8,10),(25.,40.,50.),
                                           ('local_bus','regional_bus','central')):
        lead=line(k,g,layout)
        cases=[]
        for f in range(15000,30001,250):
            case=stationary(k,g,m,cool,n,f,ta,lead)
            cases.append(case)
        valid=[x for x in cases if x['both']]
        wanted=next((x for x in cases if x['moving_power_fit']),None)
        cheapest=min(valid,key=lambda x:x['drive_W']) if valid else None
        limit=[x for x in cases if x['static_fit']]
        yield rounded(dict(job=k,gear=g,model=m,cooler=cool,cells=n,ambient_C=ta,placement=layout,
            phase_mohm=lead*1.e3,
            first_power_Hz=wanted['rate_Hz'] if wanted else '',
            last_static_Hz=limit[-1]['rate_Hz'] if limit else '',
            common_rates=len(valid),least_heat_Hz=cheapest['rate_Hz'] if cheapest else '',
            min_drive_W=cheapest['drive_W'] if cheapest else '',
            power_margin_W=cheapest['power_margin_W'] if cheapest else '')),cases


def pulse(source,detail=False):
    model,v,hz,cool,i,target,t=(
        source['model'],ac.PACKS[source['cells']][-1],source['rate_Hz'],source['cooler'],
        source['continuous_A'],source['peak_A'],source['ambient_C'])
    resistance=j.PATH_R[source['job']]+source['lead_mohm']*.001
    uncoupled=j.timed(model,v,hz,cool,True,i,target,t,path=resistance)
    result=j.timed(model,v,hz,cool,True,i,target,t,angles=720 if detail else 360,
                 dt=.00025 if detail else .001,path=resistance,coupled=True,
                 euler=not detail,keep=True)
    last,wave=result if isinstance(result,tuple) else (result,[])
    hottest=max((x['high_C'] for x in wave),default='')
    sensor=max((x['sensor_C'] for x in wave),default='')
    sustained=j.sustainable(model,v,hz,cool,t,True,angles=720 if detail else 360,path=resistance)
    return dict(**last,sustained_thermal_A=sustained,max_junction_C=hottest,
        max_board_C=sensor,uncoupled_final_A=uncoupled['delivered_A'],
        uncoupled_first_cut_ms=uncoupled['ceiling_first_ms'],both_plus_boost=int(
        bool(source['both']) and last['state']=='full request'
        and sensor<=c.M[model]['maxTemp'] and hottest<=c.M[model]['maxJunctionTemp']))


def select():
    for k,g,m,cool in devices():
        for n in (8,10):
            rates = (15000,16500,17000,17500,18000,19000,20000) if k=='H' else (
                    (15000,30000) if k=='P' else (15000,20000))
            for hz in rates:
                for l in ('local_bus','regional_bus','central'):
                    case=stationary(k,g,m,cool,n,hz,40.,line(k,g,l))
                    q=pulse(case)
                    yield rounded(dict(placement=l,**case,**q))


def refinement():
    for k,g,m,cool in devices():
        for n in (8,10):
            for f in ((15000,17000,17500,20000) if k=='H' else (15000,)):
                case=stationary(k,g,m,cool,n,f,40.,line(k,g,'local_bus'))
                low=pulse(case)
                high=pulse(case,True)
                ok=low['state']==high['state'] and low['both_plus_boost']==high['both_plus_boost']
                def change(key):
                    if '' in (low[key],high[key]):return ''
                    return abs(low[key]-high[key])
                yield rounded(dict(job=k,gear=g,model=m,cells=n,rate=f,stable=int(ok),
                   sustained_A=change('sustained_thermal_A'),delivered_A=change('delivered_A'),
                   first_cut_ms=change('ceiling_first_ms'),hot_C=change('max_junction_C')))


def verify(record=False):
    bounds,grid=zip(*trial())
    checked=list(select())
    finer=list(refinement())
    focus=[rounded(dict(layout=b['placement'],**x)) for b,sl in zip(bounds,grid)
        if b['model']=='x1' and b['job']=='H' and b['ambient_C']==40. for x in sl]
    need(len(bounds)==90 and len(checked)==120 and len(finer)==22 and len(focus)==732,
         'Operating range')
    meta=dict(source={p:digest(HERE/p) for p in ('buyer_rates.py','population.py','commercial.py',
            'actuator.py','harness.py','reference/conductors.csv','junction.py','thermal.py',
            'reference/mjbots/points.json','reference/mjbots/heat.json','../revb/profiles.json')},
            origin=c.REV,numpy=np.__version__,scipy=j.scipy.__version__,
            trials=sum(len(sl) for sl in grid),grids=data_hash(tab([rounded(x) for sl in grid for x in sl]).encode()),
            tables=[data_hash(tab(a).encode()) for a in (bounds,checked,finer,focus)])
    for key,group in [('windows',bounds),('pulse',checked),('refine',finer),('heavy',focus)]:
        save(EVIDENCE/f'buyer-{key}.csv',tab(group),record)
    save(EVIDENCE/'buyer-rates.json',canonical(meta),record)
    print(meta['trials'],'sustained/power tests,',len(checked),'boost comparisons,',
          sum(not r['stable'] for r in finer),'classification changes')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    verify(cli.parse_args().record)
