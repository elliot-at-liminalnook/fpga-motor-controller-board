"""Check whether the placement conclusion survives voltage and winding assumptions."""
import argparse
import csv
from itertools import product
import math
import numpy as np

from . import routed_arm as route,arm_trip
from .held import HERE,EVIDENCE,need,digest
from .baseline import rounded

f=route.f
LAYOUTS=('region','central-mcu','local')
SUPPLIES=(24.795,26.1,37.8)
COILS=(8.8,16.)
PROFILES=('normal','fast')


def trials():
    for v,L,profile in product(SUPPLIES,COILS,PROFILES):
        tag=f'{round(v*1000)}_{round(L*10)}_{profile}'
        for layout in LAYOUTS:
            yield route.Run(f'{layout}_{tag}',layout=layout,supply=v,L=L,**route.MODES[profile])
    # The 68 ms rise challenges a useful limit. Test the earliest trigger
    # and repeat the full electrical integration with half-sized intervals.
    for v,L in product(SUPPLIES,COILS):
        tag=f'{round(v*1000)}_{round(L*10)}'
        for layout in LAYOUTS:
            yield route.Run(f'{layout}_{tag}_first',layout=layout,supply=v,L=L,
                            gate='first',**route.MODES['fast'])
        for mode in PROFILES:
            yield route.Run(f'region_{tag}_{mode}_fine',layout='region',steps=2,
                            supply=v,L=L,**route.MODES[mode])


def residual(item,t):
    # Independently recover the output displacement by rotating the second
    # link in the frame of the first. Also check the supply at every frame.
    h,e=t['H_q'],t['arm_q']
    reach=np.exp(1j*h)*(240.+160.*np.exp(1j*e))
    target=np.exp(1j*t['H_target'])*(240.+160.*np.exp(1j*t['arm_target']))
    error=np.abs(reach-target)
    amps=t['H_dc']+t['arm_dc']
    need(len(amps)==item.frames and np.max(abs(t['V']-item.supply))<1.e-8,'Fixed source')
    for k in ('H','arm'):
        pending=np.flatnonzero(t[k+'_stop'])
        if pending.size:
            off=int(pending[0])+1
            need(np.all(t[k+'_stop'][off:]!=0) and not np.any(t[k+'_active'][off:]),'Unexpected restart')
    return float(error.max()),float(error[-1]),math.fsum(amps)*item.supply*.00005,float(amps.max()),float(amps.min())


def score(item,t,*signals):
    p=f.score(item,t,*signals)
    peak,final,energy,draw,give=residual(item,t)
    need(abs(peak-p['tip_peak_mm'])<.0001 and abs(final-p['tip_end_mm'])<.0001
         and abs(energy-p['net_J'])<.00001,'Decision audit geometry or energy')
    active=(p['H_stop']==p['arm_stop']==-1)
    fields=('tip_peak_mm tip_end_mm net_J in_J back_J H_peak_A arm_peak_A H_stop arm_stop H_flags '
            'arm_flags H_trip arm_trip H_max_residual arm_max_residual H_spare arm_spare '
            'H_clips arm_clips balance_J balance_check_J force_N').split()
    return rounded(dict(case=item.label,layout=item.layout,supply_V=item.supply,coil_uH=item.L,
        move='fast' if item.travel==1360 else 'normal',rise_ms=item.travel*.05,cap_A=item.limit,
        gate=item.gate,steps=item.steps,frames=item.frames,completed=int(active),
        shoulder_space=item.tolerance-p['H_max_residual'],elbow_space=item.tolerance-p['arm_max_residual'],
        first_limit_A=arm_trip.profile('high')['first_A'],phase_allowance_A=63.-p['H_peak_A'],
        peak_draw_A=draw,min_draw_A=give,**{k:p[k] for k in fields}))


def compare(rows):
    matches=list(trials())
    need(len(rows)==len(matches) and [x['case'] for x in rows]==[t.label for t in matches],
         'Operating audit stimulus list')
    groups={}
    for row,item in zip(rows,matches,strict=True):
        key=tuple(row[k] for k in ('layout','supply_V','coil_uH','move','gate','steps'))
        need(key not in groups and item.motor('H').inductance==row['coil_uH'] and
             row['gate']==item.gate and row['layout']==item.layout and row['supply_V']==item.supply and
             row['steps']==item.steps and row['frames']==item.frames and row['cap_A']==item.limit
             and row['rise_ms']==item.travel*.05 and row['move']==('fast' if item.travel==1360 else 'normal'),
             'Mismatched operating cases')
        need(row['balance_check_J']<2.e-8 and row['balance_J']<2.e-4,'Energy mismatch')
        need(row['completed']==int(row['H_stop']==row['arm_stop']==-1),'Completion classification')
        groups[key]=row
    with (EVIDENCE/'routed-arm-results.csv').open() as src:
        original={r['case']:r for r in csv.DictReader(src)}
    output=[]
    for v,L,mode in product(SUPPLIES,COILS,PROFILES):
        a,b,c=[groups[k,v,L,mode,'high',1] for k in LAYOUTS]
        if L==16. and (v==26.1 or (v==24.795 and mode=='normal')):
            for r in (a,b,c):
                before=original[r['layout']+'_'+(mode if v==26.1 else 'floor')]
                need(all(abs(r[k]-float(before[k]))<.00001 for k in (
                    'H_stop','arm_stop','H_peak_A','arm_peak_A','tip_peak_mm','net_J')),
                    'Changed placement baseline')
        fine=groups['region',v,L,mode,'high',2]
        drift=abs(a['tip_peak_mm']-fine['tip_peak_mm'])
        joules=abs(a['net_J']-fine['net_J'])
        stable=drift<.1 and joules<.15 and all(a[k]==fine[k] for k in ('H_stop','arm_stop'))
        all_done=all(q['completed'] for q in (a,b,c))
        complete=lambda k:groups[k,v,L,mode,'first',1]['completed'] if mode=='fast' else ''
        output.append(rounded(dict(supply_V=v,coil_uH=L,move=mode,
            nearby_run=a['completed'],cabinet_run=b['completed'],motor_run=c['completed'],
            nearby_first=complete('region'),cabinet_first=complete('central-mcu'),motor_first=complete('local'),
            energy_gap_J=joules,error_gap_mm=drift,step_check='within' if stable else 'unresolved',
            nearby_J=a['net_J'],cabinet_J=b['net_J'],motor_J=c['net_J'],
            nearby_mm=a['tip_peak_mm'],cabinet_mm=b['tip_peak_mm'],motor_mm=c['tip_peak_mm'],
            saving_pct=100.*(1.-a['net_J']/c['net_J']) if all_done else '',
            ranking='nearby first' if all_done and a['net_J']<b['net_J']<c['net_J'] else
                    'changed' if all_done else 'interrupted')))
    return output


def verify(record=False):
    rows,_,notes=f.execute(list(trials()),(),score)
    report=compare(rows)
    notes['inputs'].update({k:digest(HERE/k) for k in ('operating_audit.py','routed_arm.py',
        'route_budget.py','full_output.py','robot_bill.py','arm_trip.py','trip_pair.py',
        'harness.py','evidence/routed-arm-results.csv','evidence/trip-pair.json')})
    f.write('operating-audit',record,notes,results=rows,groups=report)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(**vars(ap.parse_args()))
