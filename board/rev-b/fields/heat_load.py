"""Construct matched electrical heat inputs for the dual H board.

A stationary positive A-W and B-U pair exercises the farthest feed.
Both axes switch in phase. At 30 A, 9% of each carrier applies an active
voltage vector. Each zero vector takes 45.5%. The two other phases on
each motor conduct -15 A each. Temperatures are fixed in these loss inputs.
"""
import argparse
from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path
import sys
import time

import numpy as np
import shapely as geom
from metal import FOLDER, Cache, LEGS, table, digest
from loads import links, model, ref
from mapping import Grid, project
from rail_budget import Demand, high, stages, hand
from sheets import Network

OUT = FOLDER / 'heat'
FREQ = 20000.
DEAD = 1.e-6   # assumed effective diode-conduction duration at each transition
GRID = Grid(pitch=.5)


def store(path, data):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(data,allow_nan=False,indent=2)+'\n')


def states(amp):
    # Branch and phase currents are distinct. Ramp the applied duty with
    # load under an assumed nearly resistive winding at low speed.
    assert amp in (30.,60.)
    active = amp*.003
    zero = .5*(1.-active)
    leg = {k:amp if k in ('AW','BU') else -.5*amp for k in LEGS}
    assert all(sum(i for k,i in leg.items() if k[0]==motor)==0 for motor in 'AB')
    return active, zero, leg


def cases(amp):
    active,zero,leg = states(amp)
    select = {k for k,i in leg.items() if i>0}
    out = {}
    for net in ('LINK','GND'):
        all_on = {k:-i for k,i in leg.items()}
        used = {k:-i for k,i in leg.items() if (k in select)==(net=='LINK')}
        used['branch']=-sum(used.values())
        out[net] = [('active',active,used),('zero',zero,all_on)]
    out['FEED'] = [('active',active,{'pair':amp*2,'shunt':-amp*2})]
    for k,i in leg.items():
        top = zero + (active if i>0 else 0.)
        out[k+'_SW'] = [('upper',top,{'upper':i,'shunt':-i}),
                        ('lower',1.-top,{'lower':i,'shunt':-i})]
        out[k+'_MOTOR'] = [('wire',1.,{'shunt':i,'lead':-i})]
    return out


def copper(db, folder, mesh=.14, grid=GRID):
    # The current doubles in each state. Loss rises by four in that state.
    # Reweight the populations to account for the different active duty.
    obj = {amp:np.zeros((6,*grid.shape)) for amp in (30,60)}
    rows = []
    other = cases(60.)
    for net,loads in cases(30.).items():
        t = time.monotonic()
        system = Network(db.read(net),links(net),mesh).compile()
        for (tag,duty,load),(tag2,b,load2) in zip(loads,other[net],strict=True):
            assert tag==tag2 and load2=={k:v*2 for k,v in load.items()}
            sol = system.solve(load)
            sol.summary()
            result = project(sol,grid)
            arr = result['loss_W']
            arr[:-1]+=result['barrel_W']/2
            arr[1:]+=result['barrel_W']/2
            assert math.isclose(arr.sum(),sol.watts,rel_tol=2.e-7,abs_tol=1.e-9)
            obj[30]+=duty*arr
            obj[60]+=4*b*arr
            rows.append([net,tag,duty,b,sol.watts,duty*sol.watts,4*b*sol.watts])
        print(net,'copper',round(time.monotonic()-t,2),'s',flush=True)
        del sol,system,arr,result
    table(folder/'transport.csv','Net State Fraction30 Fraction60 State30_W Mean30_W Mean60_W',rows)
    for j,amp in enumerate([30,60]):
        assert math.isclose(obj[amp].sum(),sum(r[5+j] for r in rows),rel_tol=2.e-7)
    return obj


def switches(folder):
    """Recompute both signs using the fitted gate parts and the A-U loop."""
    from edge_sweep import run,measure,records
    from drive_cases import series
    data = {}
    for current in (30.,-15.,60.,-30.):
        case=series(current)['normal']
        path=folder/f'spice_{int(current)}'
        path.mkdir(exist_ok=True,parents=True)
        prompt=records(case)
        assert case.on==51. and case.off==3.3 and case.extra_nf==3.3
        assert case.power.temp==100 and prompt['PCB']==digest() and not case.freeze
        report=measure(case,run(case,path))
        assert report['activeEdge_uJ']>0 and report['baseline_W']>0
        store(path/'switch.json',dict(prompt=prompt,stats=report))
        print('A-U', current, report['activeEdge_uJ'],'µJ',report['baseline_W'],'W',
              report['idleForward_W'],'W',flush=True)
        data[current]=report
    return data


def auxiliary():
    hand()
    demand=Demand(0).all_loads()
    loads=defaultdict(float)
    outside=0.
    upstream={(s.inlet,s.inlet_pin) for s in stages.values()}
    for rail,shares in demand.ports.items():
        if rail=='GND':
            continue
        v=48. if rail=='LINK' else stages[rail].volts
        for (key,pin),current in shares.items():
            if current<=0. or (key,pin) in upstream:
                continue
            power=v*current
            if key in ('SENSA.PWR','SENSB.PWR'):
                outside+=power
            elif key=='IN.BLEED0':
                for i in range(4):
                    loads['IN.BLEED'+str(i)]+=power/4
            elif key.endswith('.BIAS') and rail=='DRV15':
                h=high(0)
                assert math.isclose(h['input_W'],power)
                k=key[:3]
                loads[key]+=h['converter_W']
                loads[k+'REG']+=h['reg_W']
                loads[k+'LIM']+=h['limit_W']
                loads[k+'OC']+=5*h['comp_A']
                loads[k+'MOD']+=5*h['mod_A']
                loads[k+'DRVH']+=h['bias_W']-h['reg_W']-h['limit_W']-5*(h['comp_A']+h['mod_A'])
                extra=h['charge_H_A']*h['bias_V']
                loads[k+'DRVH']-=extra
                loads[k+'AUXH']+=extra
            elif key.endswith('.DRVL') and rail=='DRV15':
                extra=high(0)['charge_L_A']*v
                loads[key]+=power-extra
                loads[key[:3]+'AUXL']+=extra
            elif key=='ETH.BEAD':
                loads['ETH.PHY']+=power
            else:
                loads[key]+=power
        if rail in stages:
            # Aggregate package/diode/inductor dissipation at the supply block.
            loss=demand.totals[rail][3]
            stage=stages[rail]
            loads[stage.control]+=.65*loss
            loads[stage.source]+=.20*loss
            loads['DRV.D' if rail=='DRV15' else stage.control]+=.15*loss
    assert math.isclose(outside+sum(loads.values()),demand.totals['LINK'][2],abs_tol=1.e-8)
    return loads,outside


def devices(amp, edges, *, dead=DEAD, freq=FREQ):
    active,zero,leg=states(amp)
    losses=defaultdict(float)
    # The hard-switched channel carries the active vector and one zero vector.
    # Two dead intervals occur during each PWM period. Give the diode the
    # corresponding conduction time and remove it from the channel total.
    assert 0.<=dead*freq<zero
    for k,i in leg.items():
        r=edges[i]
        first='H' if i>0 else 'L'
        other='L' if i>0 else 'H'
        losses[k+'.Q'+first]+=r['baseline_W']*(active+zero-dead*freq)
        losses[k+'.Q'+first]+=r['activeEdge_uJ']*1.e-6*freq
        losses[k+'.Q'+other]+=r['baseline_W']*(zero-dead*freq)
        losses[k+'.Q'+other]+=r['idleForward_W']*(2*dead*freq)
        losses[k+'.Q'+other]+=r['idleEdge_uJ']*1.e-6*freq
        for pair in ('SNH','SNL','BK','BK2','DC0','DC1','DC2','DC3','DAMP'):
            losses[k+'.'+('RDC' if pair=='DAMP' else pair)]+=r[pair+'_uJ']*freq*1.e-6
        assert model().parts[k+'.SH'].value.startswith('0.5m ')
        losses[k+'.SH']+=i*i*.0005
    assert model().parts['IN.SH'].value.startswith('0.5m ')
    losses['IN.SH']+=active*(amp*2)**2*.0005
    assert min(losses.values())>=0
    return losses


def contacts(db):
    # Thermal pads for TOLL switches. For other parts use all front copper
    # lands as an area-weighted heat path, including through-hole contacts.
    result=defaultdict(list)
    for m in db.many():
        for name,g in m.pads.items():
            key,_,pin=name.rpartition('.')
            if key.startswith('Q') and pin!='9':
                continue
            result[key].append(g)
    return {k:geom.union_all(arr) for k,arr in result.items()}


def fraction(grid, g):
    x,y,x1,y1=g.bounds
    x0,y0,x1,y1=[int(v) for v in (math.floor(x/grid.pitch),math.floor(y/grid.pitch),
                                      math.ceil(x1/grid.pitch),math.ceil(y1/grid.pitch))]
    assert x0>=0 and y0>=0 and x1<=grid.shape[1] and y1<=grid.shape[0]
    xx,yy=np.meshgrid(np.arange(x0,x1), np.arange(y0,y1))
    cells=geom.box(xx*grid.pitch,yy*grid.pitch,(xx+1)*grid.pitch,(yy+1)*grid.pitch)
    area=geom.area(geom.intersection(cells,g))
    assert g.area>0 and math.isclose(area.sum(),g.area,rel_tol=1.e-6)
    return (slice(y0,y1),slice(x0,x1)),area/area.sum()


def make(folder, db, edges, sheet):
    pins=contacts(db)
    aux,offboard=auxiliary()
    info=dict(pcb=digest(), freq_Hz=FREQ,dead_us=1.e6*DEAD,pitch_mm=GRID.pitch,
              aux_W=sum(aux.values()),external_W=offboard,loads={})
    rows=[]
    fields={}
    for amp in (30,60):
        heat=sheet[amp].copy()
        device=devices(amp,edges)
        totals=defaultdict(float,aux)
        for k,w in device.items():
            totals[k]+=w
        for key,w in sorted(totals.items()):
            part=model().parts[key].ref
            contact=pins[part]
            region,weights=fraction(GRID,contact)
            heat[0][region]+=w*weights
            rows.append([amp,key,part,w,contact.area,*contact.bounds])
        x=dict(copper_W=sheet[amp].sum(), devices_W=sum(device.values()), total_W=heat.sum(),
               by_key_W=dict(totals))
        assert math.isclose(x['total_W'],sum(totals.values())+x['copper_W'],abs_tol=1.e-8)
        print(amp,{k:round(v,4) for k,v in x.items() if k!='by_key_W'},
              'largest sources',sorted(totals.items(),key=lambda t:-t[1])[:4])
        fields['heat'+str(amp)]=heat
        info['loads'][amp]=x
    table(folder/'parts.csv','Phase_A Key Ref W Area_mm2 X0 Y0 X1 Y1',rows)
    np.savez_compressed(folder/'load.npz',**fields)
    info['file_sha256']=hashlib.sha256((folder/'load.npz').read_bytes()).hexdigest()
    store(folder/'loss.json',info)
    return info


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,default=OUT)
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    db=Cache()
    make(args.out,db,switches(args.out),copper(db,args.out))
