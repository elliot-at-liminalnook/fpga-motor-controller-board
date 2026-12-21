"""Challenge the gear screen with acceleration under load and longer pulses.

Calculate the external 17.28 N m load AND 100 rad/s^2; peak motion and a
stationary heat test at the required motor current remain separate.
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
from itertools import product
import math

from .records import EVIDENCE, check, receipt, compare, csv_text
from .reduction import (Job, H, LEAD, CASES, INPUTS as DEPS,
                        j, motion, buyer_interface, mj_limit)

MASTER = EVIDENCE/'reduction-refine.csv'
INPUTS = [__file__, MASTER, EVIDENCE/'reduction.json','reve/lab/reduction.py',*DEPS]
BIASED = 17.28
GEARS = tuple(g/4 for g in range(32,57))
RATES = (15000,16000,17000,18000,20000)
SHARES = (0, .1, .3)


def demand(axis, share, gravity=BIASED):
    """Hold external inertia fixed for each starting rotor inertia hypothesis."""
    total = H['inertia']
    load = total*(1-share)
    rotor = total*share/H['gear']**2
    speed = H['speed']
    accel = H['accel']
    g, eta, k = axis.G, axis.eta, axis.K
    current = (gravity+accel*load)/(k*g*eta) + rotor*g*accel/k
    # Independent energy balance over a constant acceleration ramp.
    t = speed/accel
    dx = speed*t/2
    shaft_work = dx*g*current*k
    inputs = ((gravity*dx+.5*load*speed**2)/eta+.5*rotor*(g*speed)**2)
    check(abs(shaft_work-inputs) < 1e-10,'kinetic work')
    check(abs(axis.accel_current(gravity)-current)<1e-9,'current model')
    return current, shaft_work


def screen(job, rate, share):
    from dataclasses import replace
    axis=replace(job.axis(rate),rotor_J=H['inertia']*share/H['gear']**2)
    current,shaft_work=demand(axis,share)
    spec=buyer_interface.limit('x1',rate)
    bus=job.cells*4.2
    low=job.cells*.95*2.9
    vlim,plim,net=motion.speed(axis,current,low,mj_limit('x1',bus,rate/1000),axis.series)
    clamp=motion.planned_limit(axis,low,spec['fraction'])
    electrical=min(net,clamp)>=H['speed'] and current<=spec['max_A']
    board_pass=current<=H['peak']
    # Keep 60 A as the challenge budget even if this drive advertises more.
    return dict(ratio=job.gear,hz=rate,test=job.condition,rotor_share=share,
                load_kg_m2=(1-share)*H['inertia'],J_total_kg_m2=axis.inertia,
                hold_A=BIASED/axis.torque_per_A,accel_A=current,
                motor_work_J=shaft_work,wire_and_winding_J=1.5*current**2*(axis.R+LEAD)*
                         H['speed']/H['accel'],speed_limit_rad_s=min(net,clamp),
                under_60=int(board_pass),in_motion=int(electrical))


def heat(item):
    row,dt,angles,seconds=item
    a=Job(9,40,row['ratio'],row['test']).axis(row['hz'])
    r=j.timed('x1',37.8,row['hz'],'fan_12v',True,row['hold_A'],row['accel_A'],
              40,pulse=seconds,angles=angles,dt=dt,path=a.Rs,coupled=True,keep=True)
    z,wave=r if isinstance(r,tuple) else (r, [])
    peak=max((x['high_C'] for x in wave),default=None)
    sensor=max((x['sensor_C'] for x in wave),default=None)
    ok=z['state']=='full request' and peak<=125 and sensor<=100
    return dict(**row,step_ms=1000*dt,angles=angles,seconds=seconds,
                  ceiling_ms=z['ceiling_first_ms'],junction_C=peak,sensor_C=sensor,
                  warm_pass=int(ok),all_pass=int(ok and row['under_60'] and row['in_motion']))


def dense():
    # Verify both flipped results against a smaller step under the original demand.
    with MASTER.open() as handle:
        for r in csv.DictReader(handle):
            if r['both']==r['coarse_both']:
                continue
            a=Job(int(r['cells']),int(r['air_C']),float(r['ratio']),r['test'])
            f=int(r['hz'])
            z,wave=j.timed('x1',a.cells*4.2,f,'fan_12v',True,float(r['hold_A']),
                      float(r['pulse_A']),a.air,pulse=.20,angles=1440,dt=.000125,
                      path=a.axis(f).Rs,coupled=True,keep=True)
            hottest=max(x['high_C'] for x in wave)
            yield dict(cells=a.cells,hz=f,ratio=a.gear,test=a.condition,
                       coarse_C=float(r['coarse_peak']),fine_C=float(r['pulse_hot_C']),
                       dense_C=hottest,full=z['state']=='full request')


def round_row(row):
    return {k:round(v,7) if type(v) is float else v for k,v in row.items()}


def run(workers=1,record=False):
    check(workers in range(1,5),'workers')
    edge=list(dense())
    print('Reconsidering both fine mesh flips',edge,flush=True)
    cases=[screen(Job(9,40,g,case),rate,share)
           for g,rate,share,case in product(GEARS,RATES,SHARES,('nominal','combined'))]
    coarse=[(r,.001,180,.20) for r in cases]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        rows=list(pool.map(heat,coarse,chunksize=6))
        print('Coarse',len(rows),flush=True)
        near=[(r,.00025,720,.20) for r,z in zip(cases,rows,strict=True)
              if z['junction_C'] and abs(z['junction_C']-125)<.8]
        extra=iter(pool.map(heat,near,chunksize=4))
        rows=[next(extra) if z['junction_C'] and abs(z['junction_C']-125)<.8 else z for z in rows]
        check(next(extra,None) is None, 'refinement map')
        winners=[]
        for share,mode in product(SHARES,('nominal','combined')):
            ok=[r for r in rows if r['test']==mode and r['rotor_share']==share and r['all_pass']]
            candidate=min(ok,key=lambda p:(p['ratio'],p['hz'])) if ok else None
            winners.append(dict(rotor_share=share,test=mode,count=len(ok),first=candidate))
        # Extended holds use the actual command values with inertia assigned to the
        # motor. Compare at fixed settings. A 2-second acceleration is NOT implied.
        pilot=[(r,.0005,360,p) for r in cases if r['ratio'] in (8,9,11,12,13,14)
               and r['hz'] in (15000,17000) and r['rotor_share']==.1
               for p in (.24,2.)]
        attempts=list(pool.map(heat,pilot,chunksize=2))
    print('Onsets',[(z['test'],z['rotor_share'],z['count'],
          z['first'] and z['first']['ratio']) for z in winners])
    file=EVIDENCE/'lift.csv'
    compare(file,csv_text([round_row(x) for x in rows+attempts]),record)
    receipt('lift',INPUTS,dict(finer=edge,settings=len(cases),edge_retests=len(near),
          separate_long_cases=len(attempts),least_ratios=winners),record,[file])


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--workers',type=int,default=1)
    args=ap.parse_args()
    run(args.workers,args.record)
