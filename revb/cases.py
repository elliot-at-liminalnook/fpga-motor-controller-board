"""Compare actuator demands in SI. Gear ratio is motor / joint speed."""
from itertools import product
from pathlib import Path
import json
import math

ROOT = Path(__file__).resolve().parent
SPEC = json.loads((ROOT/'profiles.json').read_text())
P, H, ARM = (SPEC[k] for k in ('P','H','arm'))

def check(ok, reason):
    if not ok:
        raise AssertionError(reason)

def kt(p):
    return p['kt']*p['gear']*p['eff']

def demand(p,torque,speed):
    # Positive motoring. Ignores iron, controller and cable losses.
    current = torque/kt(p)
    watts = torque*speed/p['eff'] + 1.5*p['R']*current**2
    return current,watts

def comparison():
    # Manufacturer default switching rate. Other firmware/settings require re-evaluation.
    rows=[]
    for p,v in [(P,24),(ARM,36),(H,36),(H,44),(H,50.4)]:
        limit = 1333-666*min(1,max(0,(v-36)/8))
        for phase,amps,speed in [('hold',.8*p['continuous'],0),
                                 ('rated',p['continuous'],p['speed']),
                                 ('burst',p['peak'],p['speed'])]:
            t=amps*kt(p)
            i,w=demand(p,t,speed)
            check(math.isclose(i,amps),'torque scaling')
            check(math.isclose(w,t*speed/p['eff']+3*p['R']*(amps/math.sqrt(2))**2),'copper')
            blockers=[]
            if w>limit: blockers.append('power')
            if i>(100 if phase=='burst' else 26): blockers.append('current')
            rows.append([p['id'],v,phase,round(t,5),speed,round(i,3),round(w,3),limit,blockers])
    check(math.isclose(demand(H,17.28,12)[1],283.05),'rated H')
    check(rows[-2][-1]==['current'] and rows[-1][-1]==['power'],'n1 limits')
    return rows

if __name__=='__main__':
    print(json.dumps(comparison(),indent=2))
