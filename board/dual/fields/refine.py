#!/usr/bin/env python3
"""Local via convergence from a whole-board DC solution, constant pad current."""
import argparse
import csv
import gzip
import json
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree

from dc import Mesh, ring_area


def edge_voltage(m,coarse):
    # Transfer the coarse field to actual conductor edges, retaining
    # layer differences. Leave edges that lack nearby metal insulated.
    # Transferring pointwise voltages preserves the coarse-scale gradient.
    boundary=np.full(m.n,np.nan)
    h=coarse['h']
    x0,y0=coarse['x0'],coarse['y0']
    ref=coarse['v']
    nh,nw=m.label.shape[1:]
    n=skipped=0
    for i,L in enumerate(m.label):
        rim=np.zeros_like(L,dtype=bool)
        rim[[0,-1],:]=True
        rim[:,[0,-1]]=True
        y,x=np.nonzero(rim&(L>=0))
        if not len(y):
            continue
        pos=((np.c_[x,y]+[m.x0,m.y0]+.5)*m.h/h-[x0,y0]-.5)
        lo=np.floor(pos.min(axis=0)).astype(int)-4
        hi=np.ceil(pos.max(axis=0)).astype(int)+5
        a,b=lo.clip(0)
        c,d=hi
        parent=coarse['label'][i,b:d,a:c]
        row,col=np.nonzero(parent>=0)
        n+=len(x)
        if not len(row):
            skipped+=len(x)
            continue
        dist,ix=cKDTree(np.c_[col+a,row+b]).query(pos,k=min(4,len(row)))
        if dist.ndim==1:
            dist,ix=dist[:,None],ix[:,None]
        ok=dist[:,0]<1.6
        skipped+=int((~ok).sum())
        wt=(dist<1.6)/np.maximum(.01,dist)**2
        vals=ref[parent[row[ix],col[ix]]]
        phi=(vals*wt).sum(axis=1)/np.maximum(1e-12,wt.sum(axis=1))
        ids=L[y[ok],x[ok]]
        unique,back=np.unique(ids,return_inverse=True)
        boundary[unique]=np.bincount(back,weights=phi[ok])/np.bincount(back)
    return boundary,skipped/max(1,n)


def run(data,field,terminal,amps,centre,width,h,offset):
    x,y=centre
    a=width/2
    m=Mesh(data,h,[terminal],bounds=(x-a,y-a,x+a,y+a),offset=offset)
    edge,skipped=edge_voltage(m,field)
    edge-=np.nanmedian(edge)
    m.graph(edge)
    v,p=m.solve({terminal:amps})
    q=m.quantities(v)
    if abs(q['loss_W']-p)>1e-6 or abs(m.solve_info['imbalance_A'])>1e-4:
        raise ArithmeticError(m.solve_info)
    currents=m.barrel_flow(v)
    # Only report holes well inside every crop. Local watts include
    # the artificial boundary so do not substitute this for board loss.
    group=[k for k,(px,py,d,name) in enumerate(m.vias)
           if not name and max(abs(px-x),abs(py-y))<6.]
    peak=max(group,key=lambda k:abs(currents[k]).max())
    px,py,d,_=m.vias[peak]
    amp=abs(currents[peak]).max()
    return dict(terminal=terminal,width_mm=width,h_mm=h,dx=offset[0],dy=offset[1],
                via_x=px,via_y=py,peak_A=amp,density_A_mm2=amp/ring_area(d),
                barrels=len(group),skipped_fraction=skipped,crop_W=p,**m.solve_info)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('geometry',type=Path)
    ap.add_argument('folder',type=Path)
    ap.add_argument('--pitches',default='.10,.075,.05,.0375,.025')
    args=ap.parse_args()
    data=json.load(gzip.open(args.geometry))
    folder=args.folder
    assert data['sha256']==(folder/'revision.txt').read_text().strip()
    with np.load(folder/'GND-regen.npz') as z:
        field={k:z[k] for k in ('label','v','h','x0','y0')}
    with (folder/'via-refinement.csv').open('w') as f:
        writer=None
        for pin,centre in [('Q4.3',(56.95,25.)),('Q10.3',(162.95,25.))]:
            values=[]
            pitches=list(map(float,args.pitches.split(',')))
            for width,h,shift in ([(18,h,(0.,0.)) for h in pitches]+
                                  [(18,pitches[-1],(.43,.31)),(22,pitches[-1],(0.,0.))]):
                row=run(data['nets']['GND'],field,pin,-60.,centre,width,h,shift)
                if writer is None:
                    writer=csv.DictWriter(f,fieldnames=row)
                    writer.writeheader()
                writer.writerow(row)
                f.flush()
                values.append(row['peak_A'])
                print(pin,width,h,shift,round(values[-1],4),'A at',row['via_x'],row['via_y'],
                      'unmapped',round(row['skipped_fraction'],4),flush=True)
            spread=max(values[-4:])/min(values[-4:])-1
            print('HOLD' if spread>.05 else 'PASS',pin,'last two pitches, offset and window spread',spread)


if __name__=='__main__':
    main()
