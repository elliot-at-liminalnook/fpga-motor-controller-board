"""Freeze the failed direct force-feedback baseline before improving it."""
import argparse
from . import prototype as p,jobs as j,lab,EVIDENCE
from ..reference import rounded
from ...baseline import save,tab


def run(record=False):
    rows=[]
    for i in range(8):
        a=j.sample(j.POP["development"],i)
        for name in ("micro","hpcb","dc25","gm28","roller"):
            for job in (1,2,4,5,10):
                q=p.configuration(a,name)
                y=lab.engine(q,job)
                d=j.grade(job,y,a.gap)
                rows.append(rounded(dict(device=i,gap_mm=a.gap*1.e3,material=a.material,
                    motor=name,job=job,passed=d["success"],trip=d["trip"],
                    max_A=d["phase_A"],travel_mm=d["travel_mm"],peak_N=d["peak_N"],
                    tail_worst_gf=d["tail_worst_gf"],winding_J=d["winding_J"])))
    save(EVIDENCE/"first_drive.csv",tab(rows),record)


if __name__=="__main__":
    p_=argparse.ArgumentParser(description=__doc__)
    p_.add_argument("--record",action="store_true")
    run(p_.parse_args().record)
