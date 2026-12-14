"""Run the board's normal heat-load and plate equations over a common cutout."""
from pathlib import Path
import sys
import numpy as np
import shapely as s
from provenance import DESIGN,PCB,save,sha

sys.path.insert(0,str(DESIGN/'fields'))
from plate import (GAPS,CORE,TCU,KCU,KFR,CFR,CCU,H,PAD,RECTS,spread,tubes)
from plate_solve import Plate
from heat_load import switches,devices,ref,model
from metal import Cache,Z

BOX=(236,194,264,212)
LANDS={'Q401':'BU.QH','Q402':'BU.QL'}
STEP=.0625


def sample(db):
    x0,y0,x1,y1=BOX
    y,x=np.mgrid[y0+STEP/2:y1:STEP,x0+STEP/2:x1:STEP]
    valid=s.box(*BOX)
    occ=np.zeros((6,*y.shape),dtype=bool)
    pads={}
    holes=[]
    area=np.zeros(6)
    for m in db.many():
        for i,g in enumerate(m.layers):
            if g.is_empty or not g.intersects(valid):
                continue
            geo=s.intersection(g,valid)
            s.prepare(geo)
            occ[i]|=s.contains_xy(geo,x,y)
            area[i]+=geo.area
        for name in LANDS:
            if name+'.9' in m.pads:
                g=m.pads[name+'.9']
                assert valid.covers(g)
                pads[name]=g
        for a,b,d,_,layers in m.barrels:
            p=s.Point(a,b)
            if valid.distance(p)<d/2:
                if not valid.contains(p) or valid.boundary.distance(p)<d/2 or len(layers)!=6:
                    raise ValueError('Window slices a via or the board now has a partial-depth via')
                holes.append([a-x0,b-y0,d])
    assert len(pads)==2 and len(holes)>0
    for a,b,d,*_ in db.header['holes']:
        assert valid.distance(s.Point(a,b))>d/2
    return occ,pads,np.array(holes),area


def run(parts,watts,h,out):
    occ,pads,holes,area=parts
    x0,y0,x1,y1=BOX
    dx=h*.001
    ny,nx=int((y1-y0)/h),int((x1-x0)/h)
    n=round(h/STEP)
    assert n*STEP==h
    fill=occ.reshape(6,ny,n,nx,n).mean((2,4))
    cap=dx*dx*(CORE[:,None,None]*CFR+fill*(TCU*CCU))
    gx=np.stack([spread(u,n,t*KFR,TCU*KCU) for u,t in zip(occ,CORE)])
    gy=np.stack([spread(u.T,n,t*KFR,TCU*KCU).T for u,t in zip(occ,CORE)])
    tube=tubes(holes,h,ny,nx)
    gz=KFR*(dx*dx-tube[None])/GAPS[:,None,None]+KCU*tube[None]/(np.diff(Z)*.001)[:,None,None]
    y,x=np.mgrid[y0:y1:h,x0:x1:h]
    ux,uy=x+h/2,y+h/2
    mask=np.zeros_like(x,dtype=bool)
    for l,t,r,b in RECTS:
        mask|=(ux>=l)&(ux<r)&(uy>=t)&(uy<b)
    assert np.array_equal(mask,uy<210.)
    cells=s.box(x,y,x+h,y+h)
    q=np.zeros_like(cap)
    weights={}
    for name,g in pads.items():
        w=s.area(s.intersection(cells,g))/g.area
        assert abs(w.sum()-1.)<1.e-6
        q[0]+=watts[name]*w
        weights[name]=w
    results=[]
    for film in [PAD,2*PAD]:
        plate=Plate(gx,gy,gz,cap,mask,dx,pad=film)
        # Fixed reference temperature on the far side of the interface.
        # Cut edges insulated. Same sink/ambient zero in both methods.
        v,body=plate.factor()(q,1.e-10)
        assert body<1.e-7
        value={name:float((v[0]*w).sum()) for name,w in weights.items()}
        cooling=float(plate.g@v.ravel())
        air=float(plate.air@v.ravel())
        error=abs((air+cooling)/q.sum()-1.)
        if error>.001:
            raise ValueError('Primary power balance')
        if h==.25:
            np.save(out/f'front-{film:g}.npy',v[0],allow_pickle=False)
        results.append(dict(film=film,mean_K=value,peak_K=float(v.max()),
                            flux_W=cooling,air_W=air,balance_fraction=float(error),cell_mm=h))
    return results


if __name__=='__main__':
    out=Path(sys.argv[1])
    db=Cache()
    data=sample(db)
    edges=switches(out)
    q=devices(30,edges)
    for name,key in LANDS.items():
        if ref(key,9)!=name+'.9':
            raise ValueError('Switch identity changed')
    watts={name:q[key] for name,key in LANDS.items()}
    print('Losses',watts,flush=True)
    p=dict(watts=watts,pcb=sha(PCB),region=BOX,contact_limit_mm=210.,air=H,film=PAD,
           foil_k=KCU,core_k=KFR,holes=len(data[2]),area_mm2=data[3].tolist(),
           land={name:g.bounds for name,g in data[1].items()})
    save(out/'spec.json',p)
    rows=[run(data,watts,h,out) for h in [1.,.5,.25]]
    print(rows,flush=True)
    save(out/'primary.json',rows)
