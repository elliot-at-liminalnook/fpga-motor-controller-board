"""Switch currents beyond 72 A if the phase window can open late.

Isolate the current effect by reusing the precise coupled fine site model.
Test two electrical conditions. These are forced-current switching events,
not a simulation of short-circuit survival or the time to clear a fault.
"""
import argparse
from dataclasses import replace
import csv
import json
import math
from pathlib import Path

from edge_sweep import execute,digest,WORK,write
from loops import ROOT,LEGS,dump
from metal import digest as board_hash
from site_switch import stimuli,values,MEASURE

BOARD=Path(__file__).resolve().parents[1]
FILES=BOARD/'out/qualification/live'
DIRECTIONS={'p':'into_motor','n':'from_motor'}


def rated(leg,rows):
    """Choose the next 5 A step above the slowest static estimate."""
    needed={}
    for sign,polarity in DIRECTIONS.items():
        line=[r for r in rows if r['leg']==leg and r['direction']==polarity and r['fitted']=='True'
              and r['group'] in ('nominal_contact','alternate_contact','cool','ideal')]
        if not line or {v['group'] for v in line}!={'nominal_contact','alternate_contact','cool','ideal'}:
            raise ValueError('Missing fitted phase limits for '+leg)
        later=max(float(t['latest_A']) for t in line)
        if not 60.<later<100.:
            raise ValueError('Changed stress range')
        needed[sign]=later
    return needed,math.ceil(max(needed.values())/5.)*5.


def tests(leg,amp):
    base=dict(stimuli(leg,'fine'))
    if amp<=72.:
        raise ValueError('Expected step beyond previous stress')
    for i,s in [('p',1),('n',-1)]:
        for category,name in (('normal','60'),('stress','_loose')):
            fixed=base[i+name+'_coupled']
            step=replace(fixed,amp=s*amp)
            prefix=i+'_'+category
            yield prefix,step
            if category=='stress':
                yield prefix+'_step',replace(step,step=.25,reltol=1.e-5)
                # Further 20 A gives a nominal extra 10 mV at the sensor.
                # The negative-going case has different device tolerance.
                yield prefix+'_rise',replace(step,amp=s*(amp+20.))


def run(legs):
    meta=FILES/'phase-limits.json'
    table=FILES/'phase-limits.csv'
    rev=board_hash()
    info=json.loads(meta.read_text())
    if info['board_sha256']!=rev or info['files'][table.name]!=digest(table):
        raise ValueError('Stale window assumptions')
    with table.open() as f:
        data=list(csv.DictReader(f))
    output=[]
    inputs=[meta,table,Path(__file__),Path(__file__).with_name('site_switch.py')]
    for leg in legs:
        latest,amp=rated(leg,data)
        cases=dict(tests(leg,amp))
        if len(cases)!=8:
            raise ValueError('Missing late switch cases')
        prefix='late_'+leg
        execute(prefix,cases.items(),resume=True)
        stats=values(WORK/prefix,cases)
        prior=dict(stimuli(leg,'fine',omit=True))
        original='site_'+leg+'_fine'
        old=values(WORK/original,prior)
        inputs.extend([WORK/(prefix+'.csv'),WORK/(original+'.csv')])
        for event,p in cases.items():
            sign=event[0]
            source=sign+('60' if 'normal' in event else '_loose')+'_coupled'
            match=prior[source]
            if replace(p,amp=match.amp,step=match.step,reltol=match.reltol)!=match:
                raise ValueError('Other electrical conditions differ')
            values_here=stats[event]
            step=stats.get(event+'_step')
            shift=(step['maxV']/values_here['maxV']-1.)*100. if step else None
            output.append(dict(PCB=rev,leg=leg,event=event,direction=DIRECTIONS[sign],amp_A=p.amp,
                bus_V=p.bus,latest_estimate_A=latest[sign],requested_ns=p.step,
                step_ns=values_here['step_ns'],backend=values_here['backend'],retries=values_here['retries'],
                matched=source,matched_A=match.amp,
                matched_max_V=old[source]['maxV'],step_change_pct=shift,
                **{k:values_here[k] for k in MEASURE},over_screen=values_here['maxV']>160.,
                over_device=values_here['maxV']>200.,gate_over_limit=max(values_here['onGateV'],
                values_here['idleGateV'],-values_here['minGateV'])>20.))
            print(leg,event,p.amp,'A. Peak',round(values_here['maxV'],3),'V. Change',
                  round(values_here['maxV']-old[source]['maxV'],3),'V')
    name='late_edges' if tuple(legs)==tuple(LEGS) else 'late_edges_'+'_'.join(legs)
    summary=WORK/(name+'.csv')
    write(summary,output)
    dump(WORK/(name+'.json'),dict(PCB=rev,legs=legs,records=len(output),
         inputs={str(f.resolve().relative_to(BOARD)):digest(f) for f in inputs},
         outputs={summary.name:digest(summary)}))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--legs',nargs='+',choices=LEGS,default=LEGS)
    args=p.parse_args()
    if len(set(args.legs))!=len(args.legs):
        p.error('Repeated phase')
    run(args.legs)
