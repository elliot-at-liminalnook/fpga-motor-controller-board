"""Can a plain linear spring replace the progressive cable and membrane?"""
import argparse
from collections import defaultdict
import numpy as np
from . import prototype as p,jobs as j,lab,EVIDENCE
from .approach import result
from ..reference import rounded
from ...baseline import save,tab


def cable(q,k=2600.,b=0.):
    # Preserve relative build variations on purpose. Change the
    # controller's design constant and the plant's nominal value.
    w=q.device.world
    return q.modify(world=dict(series=w["series"]*(k/600.),curve=w["curve"]*(b/8e5)),
                    law=dict(spring=k,spring_curve=b))


def pad(q,m=.25,k=100.,gap=.00025,back=22000.,ramp=.0001,dash=.2):
    return q.modify(world=dict(face_spring=k,face_knee=gap,face_mass=m*.001,face_stiff=back,
        face_web=0.,face_ramp=ramp,face_dash=dash,face_visc=.3 if back else 0.))


def types(q):
    yield "full",q
    for m in (.06,.25,.5,1.,2.):
        yield "membrane_%g"%m,q.modify(world=dict(face_mass=m*.001))
        yield "backed_%g"%m,pad(q,m,25.)
        yield "rigid_%g"%m,pad(q,m,22000.,0.,0.,0.)
    for k in (100.,250.,500.,1000.,2500.):
        yield "spring_%g"%k,pad(q,.25,k)


def inspect(q,k):
    y=lab.engine(q,k)
    d=j.grade(k,y,q.device.gap)
    return rounded(dict(success=d["success"],trip=d["trip"],peak_gf=d["peak_N"]/j.GF,
        tail_gf=d["tail_worst_gf"],first_ms=d["first_ms"],travel_mm=d["travel_mm"],
        compression_um=1.e6*np.max(y.carrier-y.finger),overshoot_N=d["peak_N"]-np.max(y.request)))


def run(record=False):
    face=[]
    drive=[]
    for motor in ("micro","gm28"):
        for i in range(8):
            a=j.sample(j.POP["development"],i)
            initial=p.respond(p.configuration(a,motor),motor=="micro",i*.53)
            spec=dict(motor=motor,device=i,material=a.material)
            for name,q in types(cable(initial)):
                face.append(spec|dict(pad=name)|inspect(q,1))
            for k,b in ((600,8e5),(900,1.4e6),(1800,8e5),(2600,0.),(4000,0.),(8000,0.)):
                q=cable(initial,k,b)
                d=result(q,3)
                s=result(q,5)
                drive.append(rounded(spec|dict(series_N_m=k,curve_N_m2=b,
                    valid=d["valid"],step=d["success"],squeeze=s["success"],
                    relative_gf=d["relative_gf"],ripple_gf=d["ripple_gf"],
                    travel_mm=d["travel_mm"],squeeze_peak_N=s["peak_N"])))
    save(EVIDENCE/"springs.csv",tab(drive),record)
    save(EVIDENCE/"faces.csv",tab(face),record)


if __name__=="__main__":
    cmd=argparse.ArgumentParser(description=__doc__)
    cmd.add_argument("--record",action="store_true")
    run(cmd.parse_args().record)
