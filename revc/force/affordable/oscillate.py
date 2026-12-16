"""Measured in simulation. Can a dither recover one-gram steps despite gears?"""
import argparse
from collections import defaultdict
import numpy as np
from . import prototype as p,jobs as j,lab,EVIDENCE
from ..reference import rounded
from ...baseline import save,tab


def score(q):
    ys={g:lab.engine(q,3,g) for g in (0,1,-1)}
    d=j.adjustments(ys)
    y=ys[0]
    k=j.BASE
    t=y[k:]
    watts=(t.heat[-1]-y.heat[k-1])*j.HZ/len(t)
    arc=np.sum(abs(np.diff(t.x)))*j.HZ/len(t)
    return rounded(dict(success=d["success"],valid=d["valid"],travel_mm=d["travel_mm"],
        trip=d["trip"],relative_gf=d["relative_gf"],absolute_N=d["absolute_N"],
        ripple_gf=d["ripple_gf"],up_gf=d["up_gf"],still_gf=d["still_gf"],
        down_gf=d["down_gf"],max_A=d["phase_A"],winding_J=d["winding_J"],
        holding_mW=watts*1000,current_rms_A=j.rms(t.q),
        total_motor_rad_s=arc/q.law["mpr"],swing_um=np.ptp(t.x[-j.W:])*1e6))


def basic(i):
    q=p.configuration(j.sample(j.POP["development"],i),"micro")
    return q.modify(law=p.shaped(q))


def cases(i):
    q=basic(i)
    for amp,hz in [(0,200),(.070,200),(.100,200),(.100,350),(.100,100),
                   (.130,250),(.150,350)]:
        yield "%d mA at %d Hz"%(int(amp*1000),hz),q.modify(law=dict(dither=amp,dither_hz=hz))
    q=q.modify(law=dict(dither=.115,dither_hz=239.,dither_rad=i*.53))
    yield "shift phase",q
    yield "counted samples",q.modify(rig=dict(regular=1))
    for dist in (0.,.1,1.,10.,100.):
        yield "pre %g um"%dist,q.modify(world=dict(pre=dist*1e-6))
    for hard in (0.,.05,.5,.85):
        yield "dry %g"%hard,q.modify(world=dict(hard_share=hard))
    for gain in (30.,55.,65.,85.,110.,150.):
        yield "rate %g"%gain,q.modify(law=dict(omega=gain))
    for delta in (2,4):
        # Keep carrier and controller frequencies fixed.
        yield "refine %d"%delta,q.modify(world=dict(refine=delta))


def run(record=False):
    rows=[]
    results=defaultdict(list)
    for i in (2,3,4,5,7):
        for key,q in cases(i):
            d=score(q)
            rows.append(dict(device=i,material=q.device.material,change=key)|d)
            results[key].append(d)
    save(EVIDENCE/"dither.csv",tab(rows),record)
    for name,r in results.items():
        med=lambda k:round(float(np.median([x[k] for x in r])),3)
        print(name,sum(x["success"] for x in r),med("relative_gf"),med("ripple_gf"),
              med("holding_mW"),med("total_motor_rad_s"))


if __name__=="__main__":
    cmd=argparse.ArgumentParser(description=__doc__)
    cmd.add_argument("--record",action="store_true")
    run(cmd.parse_args().record)
