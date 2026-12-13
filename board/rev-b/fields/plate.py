"""Heat spreading on the actual six-layer board, with one shared mounting body.

SI inside the finite volume system. Inputs use KiCad millimetres.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import time

import numpy as np
import shapely as s
from heat_load import OUT, GRID
from metal import Cache, Z, digest

GAPS=np.array([.1,.4,.39,.4,.1])*1.e-3
CORE=(np.r_[0.,GAPS]+np.r_[GAPS,0.])*.5
TCU=35.e-6
KCU=390.
KFR=.30
CFR=1850.*1100.
CCU=8960.*385.
AIR=45.
H=7.
PAD=1500.
MASS=.200*897.
RECTS=((64.,32.,282.,64.),(64.,178.,282.,210.))


def shape(h):
    ny,nx=round(242/h),round(294/h)
    assert (ny*h,nx*h)==(242,294)
    return ny,nx


def dimple_check(db,rects=RECTS):
    # The whole pad area needs insulation from the live underside.
    # Reject a strip through a terminal, alignment or mounting hole.
    holes=[h for record in db.nets.values() for h in record['barrels'] if h[3]]
    holes.extend(db.header['holes'])
    pad=s.union_all([s.box(*r) for r in rects])
    closest=min((pad.distance(s.Point(x,y)),name) for x,y,_,name,*_ in holes)
    if closest[0]<6.:
        raise ValueError(f'Contact over hardware {closest}')
    return closest


def surface(h):
    y,x=np.mgrid[:shape(h)[0],:shape(h)[1]]
    x,y=(x+.5)*h,(y+.5)*h
    mask=np.zeros(x.shape,bool)
    for l,t,r,b in RECTS:
        mask|=(x>=l)&(x<r)&(y>=t)&(y<b)
    assert mask.sum()*h*h==13952.
    return mask


def raster(db, step):
    """Sample each actual flashed and drilled polygon, excluding gaps and holes."""
    ny,nx=shape(step)
    occ=np.zeros((6,ny,nx),bool)
    y=(np.arange(ny)+.5)*step
    x=(np.arange(nx)+.5)*step
    exact=np.zeros(6)
    for m in db.many():
        for k,g in enumerate(m.layers):
            if g.is_empty:
                continue
            exact[k]+=g.area
            x0,y0,x1,y1=g.bounds
            left,right=np.searchsorted(x,[x0,x1],side='left')
            top,bottom=np.searchsorted(y,[y0,y1],side='left')
            if left==right or top==bottom:
                continue
            s.prepare(g)
            for a in range(top,bottom,180):
                b=min(a+180,bottom)
                occ[k,a:b,left:right]|=s.contains_xy(g,x[None,left:right],y[a:b,None])
    approx=occ.sum((1,2))*step**2
    print('Copper mm²',np.round(exact,2),np.round(approx,2),flush=True)
    assert max(abs(approx/exact-1.))<.02
    return occ,exact


def spread(binary, n, carcass, sheet):
    # Each row of subcells is in series between cell centers. A missing
    # sliver of copper leaves just the dielectric. Adjacent rows conduct
    # in parallel. Unlike area-only averaging this keeps narrow gaps.
    ny,nx=binary.shape
    assert ny%n==nx%n==0 and n%2==0
    if nx<=n:
        return np.zeros((ny//n,0))
    num=binary[:,n//2:-n//2].reshape((ny//n,n,nx//n-1,n)).sum(axis=-1)
    paths=1./(num/(sheet+carcass)+(n-num)/carcass)
    return paths.sum(axis=1)


def tubes(holes,h,ny,nx,n=96):
    """Divide each conducting wall among the cells it actually crosses."""
    x,y,d=holes.T
    mid=d-.025
    area=np.pi*.025*mid*1.e-6
    assert np.all(area>0)
    angle=(np.arange(n)+.5)*(2*math.pi/n)
    u=(x[:,None]+mid[:,None]*.5*np.cos(angle))/h
    v=(y[:,None]+mid[:,None]*.5*np.sin(angle))/h
    assert np.all((u>=0)&(u<nx)&(v>=0)&(v<ny))
    gid=v.astype(int)*nx+u.astype(int)
    tube=np.bincount(gid.ravel(),weights=area.repeat(n)/n,minlength=nx*ny).reshape(ny,nx)
    assert math.isclose(tube.sum(),area.sum(),rel_tol=1.e-12)
    return tube


def plane(db, occ, step, h):
    n=round(h/step)
    assert n*step==h
    ny,nx=shape(h)
    fill=occ.reshape(6,ny,n,nx,n).mean((2,4))
    dx=h*.001
    cap=dx*dx*(CORE[:,None,None]*CFR+fill*(TCU*CCU))
    gx=np.stack([spread(layer,n,t*KFR,TCU*KCU) for layer,t in zip(occ,CORE)])
    gy=np.stack([spread(layer.T,n,t*KFR,TCU*KCU).T for layer,t in zip(occ,CORE)])
    # Include every plated barrel. The drill is the outside diameter,
    # aligned with sheets.Process. No credit for conductive fill or solder.
    holes=np.array([b[:3] for rec in db.nets.values() for b in rec['barrels']])
    tube=tubes(holes,h,ny,nx)
    gz=(KFR*(dx*dx-tube[None,:,:])/GAPS[:,None,None]+
        KCU*tube[None,:,:]/(np.diff(Z)*.001)[:,None,None])
    assert (gz>0).all()
    return dict(gx=gx,gy=gy,gz=gz,cap=cap,fill=fill,wall_m2=tube,h=h,step=step,pcb=digest())


def heat(path,amp,h):
    data=json.loads((path/'loss.json').read_text())
    assert data['pcb']==digest() and data['pitch_mm']==GRID.pitch
    load=path/'load.npz'
    assert hashlib.sha256(load.read_bytes()).hexdigest()==data['file_sha256']
    with np.load(load) as record:
        raw=record['heat'+str(amp)]
    ny,nx=shape(h)
    n=round(h/GRID.pitch)
    arr=raw.reshape(6,ny,n,nx,n).sum((2,4))
    assert np.isclose(arr.sum(),data['loads'][str(amp)]['total_W'],rtol=1.e-10)
    return arr


def generate(folder=OUT,step=.125,pitches=(2.,1.,.5)):
    folder.mkdir(parents=True,exist_ok=True)
    db=Cache()
    start=time.monotonic()
    print('Contact clearance', dimple_check(db))
    occ,areas=raster(db,step)
    for h in pitches:
        name=folder/f'primary_{h:g}.npz'
        np.savez_compressed(name,**plane(db,occ,step,h),area_mm2=areas)
        print('Grid',h,'mm',round(time.monotonic()-start,2),'s',flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,default=OUT)
    args=parser.parse_args()
    generate(args.out)
