"""Compare opposed windings at equal voltage, stroke, clearance and press force."""
import argparse
from dataclasses import replace
from pathlib import Path

import numpy as np
from ..held import digest,canonical,need
from ..baseline import tab,save
from . import EVIDENCE,GF,OUT,ironless as q
from .reference import rounded
from .magnet_pair import Double,DISC
from . import magnet_pair

STROKE=np.linspace(-.0026,.0015,42)
RADII=(.00055,.00085)
DIAMETERS=(.01325,.01500,.01700)
HOME=.318+GF


def frame(w,grid=STROKE):
    # Assess static effort from park to press with one full adjustment.
    # The warm screen assumes the same electrical temperature throughout.
    scale=1.+q.ALPHA*40.
    force=w.field(grid)
    load=.318+120.*grid+1.25*GF
    k0=float(w.field(0.))
    hot=w.electrical(60.)
    i=load/np.maximum(.001,force*scale)
    watts=i*i*hot
    duty=hot*i
    # Follow the change in restoring force at fixed current.
    gradient=np.gradient(force,grid,edge_order=2)
    k=120.-gradient*i*scale
    flat=max(abs(force/k0-1.))
    # Static correction still available at a 5 V rail and 0.72 A cap.
    spare=min(force*scale*min(.72,5./hot)-load)
    active=HOME/k0
    p20=active**2*w.electrical()
    p60=hot*(active/scale)**2
    ok=bool(np.min(k)>=40. and spare>=.20 and min(force)>=.70*k0 and
            w.electrical()>=4. and max(duty)<=3.5 and w.height<=.016)
    return rounded(w.info()|dict(test=int(ok),BL=k0,Kmin=min(force),fraction=min(force)/k0,
           max_var_pct=100.*flat,min_N_m=min(k),mW20=p20*1000.,mW60=p60*1000.,
           peak_hot_mW=max(watts)*1000.,peak_hot_A=max(i),peak_hot_V=max(duty),reserve_N=spare))


def families():
    for magnet in (q.SMALL,q.LARGE):
        for spool in (q.A30,q.A32):
            for gap in RADII:
                for nr in range(4,16):
                    for nz in range(9,28):
                        for space in np.arange(.001,.00701,.0005):
                            w=q.Winding(magnet,spool,nr,nz,space,gap)
                            if w.outside<=max(DIAMETERS) and w.height<=.016 and w.electrical()>=4.:
                                yield w
                                yield replace(w,centre=.00055)


def pairs():
    for spool in (q.A30,q.A32):
        for gap in RADII:
            for nr in range(4,13):
                for nz in (4,6,8,10,12):
                    for mid in range(16,37,4):
                        for space in (.008,.009,.010,.011,.012,.013):
                            if space<mid*spool.pitch+.0001:continue
                            for plastic in (.0006,.0015,.0025):
                                w=Double(DISC,spool,nr,nz,space,gap,.00055,
                                             middle=mid,spacer=plastic)
                                if w.outside<=max(DIAMETERS) and w.height<=.016 and w.electrical()>=4.:
                                    yield w


def samples():
    rows=[]
    examples={}
    from itertools import chain
    for idx,w in enumerate(chain(families(),pairs())):
        row=dict(case=idx,**(dict(middle=0,spacer_mm=0.)|frame(w)))
        rows.append(row)
        for d in DIAMETERS:
            if w.outside>d or not row["test"]:continue
            key=(w.magnet.code,w.wire.awg,w.radial,d)
            if key not in examples or row["mW20"]<examples[key][0]["mW20"]:
                examples[key]=(row,w)
    return rows,examples


def choose(examples):
    for (code,awg,gap,diameter),(v,w) in examples.items():
        yield rounded(dict(case_limit_mm=diameter*1000.,**v,
              L_mH=1000.*q.inductance(w),same_sign_mH=1000.*q.inductance(w,False),
              fill=np.pi/4.*(w.wire.bare/w.wire.pitch)**2))


def restore(row):
    mag={m.code:m for m in (q.SMALL,q.LARGE,DISC)}
    w={u.awg:u for u in (q.A30,q.A32)}
    extra={}
    cls=q.Winding
    if int(row["middle"]):
        cls=Double
        extra=dict(middle=int(row["middle"]),spacer=float(row["spacer_mm"])*.001)
    return cls(mag[row["magnet"]],w[int(row["awg"])],int(row["radial"]),
            int(row["axial"]),float(row["gap_mm"])*.001,float(row["clear_mm"])*.001,
            float(row["offset_mm"])*.001,**extra)


def results(rows):
    for item in rows:
        w=restore(item)
        e=frame(w,np.linspace(-.0026,.0015,821))
        need(e["test"],"failure at finer pitch")
        yield dict(case=item["case"],**(dict(middle=0,spacer_mm=0.)|e))


def main(record):
    detail,examples=samples()
    picks=list(choose(examples))
    fine=list(results(picks))
    need(len(picks)==len(fine)>0,"winding results")
    scan=tab(detail)
    print(len(detail),"windings",sum(x["test"] for x in detail),"accepted",len(picks),flush=True)
    full=OUT/"winding_catalog.csv"
    full.parent.mkdir(parents=True,exist_ok=True)
    full.write_text(scan)
    save(EVIDENCE/"windings.csv",tab(picks),record)
    save(EVIDENCE/"windings_fine.csv",tab(fine),record)
    save(EVIDENCE/"windings.json",canonical(dict(physics=digest(Path(q.__file__)),
         pairs=digest(Path(magnet_pair.__file__)),analysis=digest(Path(__file__)),
         all=digest(full),total=len(detail),
         within=sum(x["test"] for x in detail))),record)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--record",action="store_true")
    main(cli.parse_args().record)
