"""Separate module heat paths from switching losses on the Rev B carrier.

Treat each connector as a two-way thermal port. Project it onto the actual
land union, both when heating and when reading temperatures. The exact DC
port reduction uses reciprocity. Board loss at fixed current stays linear.
"""
import csv
import json
import math
from pathlib import Path

import numpy as np
from cooling_options import MODES,OUTPUT,footprint,sha,CODE
from heat_load import contacts,fraction,Grid,devices,model,store,FREQ
from plate import OUT,Cache,AIR,digest,heat
from plate_solve import Plate


SOCKETS=('SOM.J2','SOM.J1')
OBSERVE=('J2501','J2502','U701','U901','U902','Q301','Q302','Q401','Q402','TH301','TH401')
MODES_USED={'as_drawn':(2.,1.,.5,.25),'airflow':(1.,.5),'combined':(1.,.5,.25)}
# Unknown connector and module-to-air K/W. These are trial resistances.
LINKS=(5.,20.,80.)
EXTERNAL=(None,40.,20.,10.,5.)


def solve_probes(board,transfer,links,ambient,power):
    """All temperatures are rises above ambient. Allow cooling by the module."""
    if min(links)<=0. or (ambient is not None and ambient<=0.) or power<0.:
        raise ValueError('Invalid thermal branch')
    n=len(links)
    if transfer.shape!=(n,n) or not np.allclose(transfer,transfer.T,rtol=2.e-6,atol=2.e-6):
        raise ValueError('Cross-coupling is not reciprocal')
    if np.linalg.eigvalsh(transfer).min()<=0.:
        raise ValueError('Nonpassive transfer')
    system=np.ones((n+1,n+1))
    system[:-1,:-1]=transfer+np.diag(links)
    system[:-1,-1]=-1.
    system[-1,-1]=0. if ambient is None else 1./ambient
    solution=np.linalg.solve(system,np.r_[-board,power])
    flow,body=solution[:n],solution[-1]
    bypass=body/ambient if ambient is not None else 0.
    pads=board+transfer@flow
    if not np.allclose(pads+links*flow,body) or not math.isclose(flow.sum()+bypass,power,abs_tol=1.e-9):
        raise ArithmeticError('Thermal port balance')
    return flow,body,bypass


def sources(h,folder,points):
    q=heat(folder,30,h)
    totals=json.loads((folder/'loss.json').read_text())['loads']['30']['by_key_W']
    edges={}
    for current in (30,-15):
        v=json.loads((folder/f'spice_{current}/switch.json').read_text())
        p=v['prompt']
        if p['PCB']!=digest() or p['amp']!=current or p['power_temp']!=100.:
            raise ValueError('Wrong fitted waveform')
        edges[current]=v['stats']
    native=devices(30,edges)
    slow=devices(30,edges,freq=FREQ/2)
    for k in native:
        if not math.isclose(native[k],totals[k],rel_tol=1.e-9):
            raise ValueError('Different primary source '+k)
    channels=[]
    # Change only the explicit occurrences of switching energy and dead
    # intervals. Retain the primary gate supply estimate and state losses.
    delta=np.zeros_like(q)
    for k,value in slow.items():
        part=model().parts[k].ref
        cut,weights=points[part]
        delta[0][cut]+=(value-native[k])*weights
    a=q.copy()
    for key in SOCKETS:
        port=np.zeros_like(q)
        region,weights=points[model().parts[key].ref]
        port[0][region]=weights
        channels.append(port)
        a-=totals[key]*port
    b=a+delta
    if min(a.min(),b.min())<-1.e-9 or not np.isclose(delta.sum(),sum(slow.values())-sum(native.values())):
        raise ArithmeticError('Source conservation')
    return np.array([totals[k] for k in SOCKETS]),(a,b,*channels)


def values(weights,cells):
    return np.array([(cells[0][region]*w).sum() for region,w in weights])


def transfer_map(port_weights,response):
    return np.column_stack([values(port_weights,y[0]) for y in response])


def inputs(h):
    base=OUT
    return [*CODE,Path(__file__),Path(__file__).with_name('cooling_options.py'),
            base/f'primary_{h:g}.npz',base/'loss.json',base/'load.npz',
            base/'spice_30/switch.json',base/'spice_-15/switch.json',
            OUTPUT/f'record-{h:g}.json',OUTPUT/f'options-{h:g}.csv']


def run(h):
    primary=OUT/f'primary_{h:g}.npz'
    def source_hashes():
        return {str(p.resolve().relative_to(OUT.parent.parent.parent)):sha(p) for p in inputs(h)}
    first=source_hashes()
    board=digest()
    with np.load(primary) as grid:
        if str(grid['pcb'])!=board or float(grid['h'])!=h:
            raise ValueError('Stale thermal source')
        arrays=[grid[k] for k in ('gx','gy','gz','cap')]
    original=json.loads((OUTPUT/f'record-{h:g}.json').read_text())
    saved=OUTPUT/f'options-{h:g}.csv'
    if original['pcb']!=board or sha(saved)!=original['outputs'][saved.name]:
        raise ValueError('Unmatched cooling baseline')
    with saved.open() as f:
        baseline={(r['case'],float(r['rth_K_W'])):r for r in csv.DictReader(f)}
    pads=contacts(Cache())
    points={k:fraction(Grid(pitch=h),p) for k,p in pads.items()}
    weights=[points[model().parts[k].ref] for k in SOCKETS]
    original_flow,loads=sources(h,OUT,points)
    total=original_flow.sum()
    results=[]
    for mode,paths in MODES_USED.items():
        rects,interface,air=MODES[mode]
        plate=Plate(*arrays,footprint(h,rects),h*.001,pad=interface,air=air)
        solve=plate.factor()
        # Evaluate all body-to-air paths per source. factor reuses the same
        # inverse for the plate even when the thermal load changes.
        answers=[{r:solve(q,r) for r in paths} for q in loads]
        for r in paths:
            response=[p[r] for p in answers[2:]]
            transfer=transfer_map(weights,response)
            for i,hz in enumerate((20000,10000)):
                field,plate_t=answers[i][r]
                background=values(weights,field)
                cases=[('primary_split',None,None,original_flow,None,0.),
                       ('direct_to_air',None,None,np.zeros(2),None,total)]
                for k in LINKS:
                    for ambient in EXTERNAL:
                        split=solve_probes(background,transfer,np.full(2,k),ambient,total)
                        cases.append(('two_way',k,ambient,*split))
                refs=OBSERVE
                by_port=[points[k] for k in refs]
                simple=values(by_port,field)
                effects=transfer_map(by_port,response)
                for name,k,ra,flow,module,bypass in cases:
                    actual=simple+effects@flow
                    plate_C=plate_t+sum(w*y[1] for w,y in zip(flow,response))
                    load=loads[i].sum()+total
                    leak=plate.air@field.ravel()+sum(w*(plate.air@y[0].ravel())
                                                     for w,y in zip(flow,response))
                    if abs(load-plate_C/r-leak-bypass)>2.e-5:
                        raise ArithmeticError('Assembly heat balance')
                    # Resolve the true maximum for every trial. A new hot
                    # spot can take over when one heat path improves.
                    hot=field.copy()
                    for w,(u,_) in zip(flow,response):
                        hot+=w*u
                    stage=AIR+max(hot[:,:round(80/h)].max(),hot[:,-round(80/h):].max())
                    tip=np.unravel_index(hot.argmax(),hot.shape)
                    if name=='primary_split' and i==0:
                        standard=baseline[mode,r]
                        check=[float(standard['max_C']),float(standard['J2501_C']),float(standard['plate_C'])]
                        if np.max(abs(np.array(check)-[hot.max()+AIR,actual[0]+AIR,plate_C+AIR]))>1.e-5:
                            raise ValueError('Cannot reproduce primary thermal field')
                    row=dict(pitch_mm=h,case=mode,rth_K_W=r,freq_Hz=hz,split=name,connector_K_W=k,
                             module_air_K_W=ra,module_C=None if module is None else module+AIR,
                             p_J2501_W=flow[0],p_J2502_W=flow[1],bypass_W=bypass,
                             R11=transfer[0,0],R12=transfer[0,1],R21=transfer[1,0],R22=transfer[1,1],
                             total_W=load,ambient_C=AIR,plate_C=plate_C+AIR,air_W=leak,
                             stage_C=stage,max_C=hot.max()+AIR,
                             x_mm=(tip[2]+.5)*h,y_mm=(tip[1]+.5)*h)
                    for key,v in zip(refs,actual):
                        row[key+'_C']=v+AIR
                    results.append(row)
                print(h,mode,r,hz,'80/10 K/W sample W, stage, J2501, module, U901, board max',
                      *(round(results[-2][z],3) for z in ('total_W','stage_C','J2501_C','module_C',
                      'U901_C','max_C')),flush=True)
        del solve,answers,plate
    file=OUTPUT/f'ports-{h:g}.csv'
    with file.open('w',newline='') as f:
        out=csv.DictWriter(f,fieldnames=list(results[0]))
        out.writeheader()
        out.writerows(results)
    if source_hashes()!=first or board!=digest():
        raise ValueError('Inputs changed')
    store(OUTPUT/f'ports-{h:g}.json',dict(pcb=board,pitch_mm=h,inputs=first,
          note='K/W for thermal response matrix. Constant loss, steady temperatures with 45 C air.',
          outputs={file.name:sha(file)}))


if __name__=='__main__':
    for h in (1.,.5):
        run(h)
