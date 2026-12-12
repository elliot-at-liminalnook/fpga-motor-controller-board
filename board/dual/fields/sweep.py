#!/usr/bin/env python3
"""Power terminal and phase DC sweeps on a specified filled revision."""
import argparse
import csv
import gzip
import json
import re
from pathlib import Path

import numpy as np
from dc import Mesh, FOIL, RHO, Z, ring_area


def cases():
    # Terminal boundary values, A. DC stress snapshots, not continuous ratings.
    yield 'VBUS','battery',{'J15.1':40.,'Q1.2':-20.,'Q7.2':-20.}
    yield 'GND','battery',{'J16.1':-40.,'Q4.3':20.,'Q10.3':20.}
    yield 'VBUS','regen',{'Q1.2':60.,'Q7.2':60.,'J17.1':-60.,'J19.1':-60.}
    yield 'GND','regen',{'Q13.3':60.,'Q15.3':60.,'Q4.3':-60.,'Q10.3':-60.}
    for i,c in enumerate("AB"):
        yield 'DUMP_SW_'+c,'brake',{f'J{18+2*i}.1':60.,f'Q{13+2*i}.2':-60.}
    for n in range(2):
        for j,c in enumerate('ABC'):
            phase=f'M{n+1}_PH_{c}'
            shunt=f'R{1+49*n+j}'
            hi=1+6*n+2*j
            yield phase,'upper',{f'Q{hi}.3':60.,shunt+'.1':-60.}
            yield phase,'lower',{f'Q{hi+1}.2':60.,shunt+'.1':-60.}
            yield phase,'commutate',{f'Q{hi}.3':60.,f'Q{hi+1}.2':-60.}
            yield phase.replace('PH','MOT'),'wire',{shunt+'.2':60.,f'J{1+3*n+j}.1':-60.}


def compare(m,v,amps,net,kind,log):
    """Dissipation inside layoutcheck's exact B.Cu longitudinal interval.
    Integrate edge lengths overlapping the cut, including lateral current.
    Compute mean through-flow to flag parallel paths outside the section."""
    if kind not in ('upper','lower','wire'):
        return {}
    wire=kind=='wire'
    start,end=(10.1,13.3) if wire else (21.3,32.)
    x,y=m.flow(v,3)
    align=lambda d:(np.arange(len(y))+m.y0+d)*m.h
    yy=align(1.)
    fraction=np.minimum(end,yy+m.h/2)-np.maximum(start,yy-m.h/2)
    fy=fraction.clip(0,m.h)/m.h
    fx=(((np.arange(len(x))+m.y0+.5)*m.h>=start)&((np.arange(len(x))+m.y0+.5)*m.h<end))
    r=(np.sum(y*y*fy[:,None])+np.sum(x[fx]**2))*RHO/FOIL[3]/amps**2
    match=re.search(r'\('+net+r'\): [\d.]+ mm long, ([\d.]+) mOhm', log)
    if not match:
        raise ValueError('missing layoutcheck result '+net)
    return dict(cut_mOhm=float(match[1]),region_mOhm=float(r),region_flow_A=float(abs(y.sum(axis=1)@fy/fy.sum())))


def measure(m,v,current,net,case,power,log,out,save):
    amps=sum(a for a in current.values() if a>0)
    q=m.quantities(v)
    assert abs(q['loss_W']-power)<max(1e-8,power*1e-6)
    barrel=m.barrel_flow(v)
    # Terminal current is lateral flux out of all entrance cells of that
    # pin plus the axial current in its first segment. Shared post node.
    x,y=m.flow(v,0)
    div=np.zeros_like(m.label[0],dtype=float)
    div[:,:-1]+=x; div[:,1:]-=x
    div[:-1]+=y; div[1:]-=y
    pins={}
    shunt=[]
    via=[]
    name=f'{net}-{case}'
    details=[]
    for k,(px,py,d,ref) in enumerate(m.vias):
        pk=float(np.max(abs(barrel[k])))
        pin=None
        if not ref:
            via.append(pk)
            if case in ('upper','lower','wire') and (13.2<=py<=16.7 if case=='wire' else 18.7<=py<=21.7):
                shunt.append(pk)
        elif ref in current:
            iy,ix=round(py/m.h-m.y0-.5),round(px/m.h-m.x0-.5)
            r=max(2,int(d/2/m.h)+2)
            sl=(slice(max(0,iy-r),iy+r+1),slice(max(0,ix-r),ix+r+1))
            pin=float(barrel[k,0]+div[sl][m.label[0][sl]==m.ports[ref]].sum())
            pins.setdefault(ref,[]).append(pin)
        if save:
            details.append([px,py,d,ref,*barrel[k],pk/ring_area(d),pin])
    for key,a in pins.items():
        assert abs(sum(a)-current[key])<1e-4, (key,sum(a),current[key])
    if save:
        write(out/(name+'-barrels.csv'),['x_mm','y_mm','drill_mm','pin','top_to_1_A','1_to_2_A','2_to_back_A','max_A_mm2','front_contact_A'],details)
        # Recreate voltage/current fields for plotting without another solve.
        np.savez_compressed(out/(name+'.npz'),label=m.label,v=v,h=m.h,x0=m.x0,y0=m.y0,
                            barrel=barrel,via_xy=np.array([p[:3] for p in m.vias]))
    result=dict(net=net,case=case,h_mm=m.h,amps=amps,mOhm=power*1000/amps**2,mV=power*1000/amps,
                W=power,barrel_W=q['barrels_W'],peak_face_A_mm2=q['max_face'][0],
                layer=q['max_face'][1],x=q['max_face'][2],y=q['max_face'][3],
                via_peak=max(via,default=0.),shunt_vias=len(shunt),shunt_max=max(shunt,default=0.),
                shunt_mean=float(np.mean(shunt)) if shunt else 0.,
                pin_peak=max([abs(i) for a in pins.values() if len(a)>1 for i in a],default=0.),
                **m.solve_info,**compare(m,v,amps,net,case,log))
    return result


def write(path,keys,rows):
    with path.open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(keys)
        w.writerows(rows)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('geometry',type=Path)
    parser.add_argument('layoutcheck',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--cases',default='.*')
    parser.add_argument('--local',default='.15,.075,.05')
    parser.add_argument('--plane',default='.30,.225,.175')
    parser.add_argument('--no-save',action='store_true')
    args=parser.parse_args()
    out=args.out
    out.mkdir(parents=True,exist_ok=True)
    log=args.layoutcheck.read_text()
    data=json.load(gzip.open(args.geometry))
    (out/'revision.txt').write_text(data['sha256']+'\n')
    rows=[]
    for net,case,term in cases():
        if not re.fullmatch(args.cases,net+'-'+case):
            continue
        grid=args.plane if net in ('VBUS','GND') else args.local
        grid=list(map(float,grid.split(',')))
        for h in grid:
            m=Mesh(data['nets'][net],h,term)
            v,p=m.solve(term)
            report=measure(m,v,term,net,case,p,log,out,h==grid[-1] and not args.no_save)
            rows.append(report)
            print(f"{net}-{case} {h:g} mm, {report['mOhm']:.4f} mOhm, {p:.3f} W, worst via {report['via_peak']:.2f} A",flush=True)
            del m,v
        change=abs(rows[-1]['mOhm']/rows[-2]['mOhm']-1) if len(grid)>1 else None
        rows[-1]['last_change']=change
        keys=list(dict.fromkeys(k for row in rows for k in row))
        write(out/'results.csv',keys,[[r.get(k,'') for k in keys] for r in rows])
    assert rows
    for r in rows:
        if (r.get('last_change') or 0)>.05:
            print('HOLD mesh change over 5%',r['net'],r['case'],r['last_change'])


if __name__=='__main__':
    main()
