"""Compare cooling options using the two loaded motors and the filled six-layer PCB.

The module contacts receive the full modeled input in every case. Solve the
same power balance as plate_solve. Never infer a junction or motor rating.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np
from heat_load import Grid, contacts, fraction, store
from plate import AIR, H, PAD, OUT, RECTS, Cache, digest, dimple_check, heat, shape, surface
from plate_solve import Plate, observe


# Extra strips avoid all terminal and mounting centers by at least 6 mm.
# These are mounting hypotheses. Flatness, electrical isolation, real stack
# clearance and contact pressure still require a mechanical design.
LOGIC=((189.,100.,195.,142.),(14.,145.,52.,185.))
POWER=tuple((x,23.,x+20,32.) for x in (94.,170.,246.))+tuple(
    (x,210.,x+20,219.) for x in (82.,158.,234.))
MODES={
    'as_drawn':(RECTS,PAD,H),
    'extra_patches':(RECTS+LOGIC+POWER,PAD,H),
    'better_contact':(RECTS,3000.,H),
    'better_both':(RECTS+LOGIC+POWER,3000.,H),
    'airflow':(RECTS,1500.,25.),
    'combined':(RECTS+LOGIC+POWER,3000.,25.),
    'contact_limit':(RECTS+LOGIC+POWER,6000.,H)}
RTH=(2.,1.,.5,.25,.05)
META=Path(__file__).resolve()
CODE=(META,*(META.with_name(k+'.py') for k in ('plate','plate_solve','heat_load','metal','mapping')))
OUTPUT=OUT/'options'
REFS=('Q301','Q401','TH301','TH401','J2501','J2502','U701')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def footprint(h,rects):
    ny,nx=shape(h)
    mask=np.zeros((ny,nx),bool)
    for rect in rects:
        x0,y0,x1,y1=(round(q/h) for q in rect)
        if not np.allclose(rect,np.array([x0,y0,x1,y1])*h,atol=1.e-9,rtol=0):
            raise ValueError('Partial cells at contact edge')
        if not (0<=x0<x1<=nx and 0<=y0<y1<=ny):
            raise ValueError('Contact outside PCB')
        if mask[y0:y1,x0:x1].any():
            raise ValueError('Overlapping contacts')
        mask[y0:y1,x0:x1]=True
    return mask


def sample(grid,pads):
    return {ref:fraction(grid,poly) for ref,poly in sorted(pads.items())}


def temperatures(field,weights):
    # The warmest cell intersecting a solderable land can be hotter than
    # the pad mean. This is mesh-resolved copper, not the device junction.
    for ref,(region,w) in weights.items():
        cells=field[0][region]
        selected=cells[w>0.]
        yield ref,(float(np.sum(cells*w))+AIR,float(np.max(selected))+AIR)


def solve_case(data,q,h,mode,weights,primary):
    rects,interface,air=MODES[mode]
    mask=footprint(h,rects)
    network=Plate(*(data[k] for k in ('gx','gy','gz','cap')),mask,h*.001,
                  pad=interface,air=air)
    for name,(cells,body) in network.stationary(q,{k:k for k in RTH}):
        results=observe(cells,body,{},h)
        if mode=='as_drawn' and name in (1.,2.):
            expected=primary['steady']['sink' if name==1. else 'frame']
            if np.max(np.abs(np.array(expected['banks_C'])-results['banks_C']))>1.e-5:
                raise ValueError('Original plate model mismatch')
        local=dict(temperatures(cells,weights))
        balance=body/name+network.air@cells.ravel()-q.sum()
        if abs(balance)>2.e-5:
            raise ValueError('Heat balance')
        record=dict(pitch_mm=h,case=mode,rth_K_W=name,contact_W_m2K=interface,
                    area_mm2=int(mask.sum()*h*h),air_W_m2K=air,
                    load_W=float(q.sum()),ambient_C=AIR,plate_C=AIR+body,
                    plate_W=body/name,air_W=network.air@cells.ravel(),
                    residual_W=balance,A_C=results['banks_C'][0],B_C=results['banks_C'][1],
                    max_C=results['max_C'],layer=results['hot_layer'],
                    X_mm=results['xy_mm'][0],Y_mm=results['xy_mm'][1])
        for ref in REFS:
            record[ref+'_C']=local[ref][0]
        yield record,local,cells


def run(pitch,folder=OUT,out=OUTPUT):
    db=Cache()
    h=pitch
    grid=folder/f'primary_{h:g}.npz'
    ref=folder/f'main_30_{h:g}.json'
    original=json.loads(ref.read_text())
    if original['board']!=digest() or original['phase_A']!=30 or original['pitch_mm']!=h:
        raise ValueError('Wrong baseline')
    q=heat(folder,30,h)
    with np.load(grid) as rec:
        if str(rec['pcb'])!=digest() or float(rec['h'])!=h:
            raise ValueError('Stale thermal grid')
        data={k:rec[k] for k in ('gx','gy','gz','cap')}
    weights=sample(Grid(pitch=h),contacts(db))
    assert np.array_equal(footprint(h,RECTS),surface(h))
    out.mkdir(exist_ok=True,parents=True)
    options=[]
    maps={}
    samples=out/f'land-{h:g}.csv'
    primary_paths=[grid,ref,folder/'load.npz',folder/'loss.json']
    receipt=dict(pcb=digest(),pitch_mm=h,
                 inputs={p.name:sha(p) for p in (*CODE,*primary_paths)},geometry={})
    with samples.open('w',newline='') as f:
        stream=csv.writer(f)
        stream.writerow(['pitch_mm','case','rth_K_W','ref','mean_C','peak_C'])
        for mode,(rects,interface,air) in MODES.items():
            gap=dimple_check(db,rects)
            receipt['geometry'][mode]=dict(rectangles_mm=rects,center_gap_mm=gap)
            for row,local,cells in solve_case(data,q,h,mode,weights,original):
                r=row['rth_K_W']
                for k,v in local.items():
                    stream.writerow((h,mode,r,k,*v))
                if r in (1.,.5,.25):
                    maps[mode+'_'+str(r)]=cells[0].astype('float32')+AIR
                options.append(row)
                print('h',h,mode,r,'K/W  stage max, J2501, board max, plate',
                      *(round(k,2) for k in [max(row['A_C'],row['B_C']),row['J2501_C'],
                                              row['max_C'],row['plate_C']]),flush=True)
    summary=out/f'options-{h:g}.csv'
    with summary.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(options[0]))
        w.writeheader()
        w.writerows(options)
    fields=out/f'front-{h:g}.npz'
    np.savez_compressed(fields,**maps)
    receipt['outputs']={p.name:sha(p) for p in (samples,summary,fields)}
    if receipt['pcb']!=digest() or receipt['inputs']!={p.name:sha(p) for p in (*CODE,*primary_paths)}:
        raise ValueError('Inputs changed during run')
    store(out/f'record-{h:g}.json',receipt)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--pitch',nargs='+',type=float,choices=[1.,.5],default=[1.,.5])
    for pitch in p.parse_args().pitch:
        run(pitch)
