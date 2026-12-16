"""Set a separate motion limit near a fragile object. Development sweep."""
import argparse
from . import prototype as p,lab,jobs as j,EVIDENCE
from ..reference import rounded
from ...baseline import save,tab


def run(record=False):
    rows=[]
    for motor in ("micro","gm28"):
        for rate,speed in ((0.,0.),(42,.006),(42,.009),(42,.013),(60,.009),(85,.009),
                           (60,.013),(45,.017)):
            for i in range(16):
                a=j.sample(j.POP["development"],i)
                q=p.respond(p.configuration(a,motor),motor=="micro",i*.53)
                if speed:
                    q=q.modify(law=dict(near_rate=rate,near_speed=speed))
                else:
                    q=q.modify(law=dict(mode=3))
                y=lab.engine(q,2)
                d=j.grade(2,y,q.device.gap)
                rows.append(rounded(dict(motor=motor,rate=rate,cap_mm_s=speed*1000,
                    device=i,material=a.material,success=d["success"],peak_N=d["peak_N"],
                    error_gf=d["tail_worst_gf"],last_exit_ms=d["settle_ms"],
                    first_ms=d["first_ms"])))
            part=rows[-16:]
            print(motor,rate,speed,sum(r["success"] for r in part),
                max(r["peak_N"] for r in part),max(r["last_exit_ms"] for r in part))
    save(EVIDENCE/"approach_speed.csv",tab(rows),record)


if __name__=="__main__":
    cmd=argparse.ArgumentParser(description=__doc__)
    cmd.add_argument("--record",action="store_true")
    run(cmd.parse_args().record)
