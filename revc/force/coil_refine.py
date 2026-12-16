"""Hold all controller clocks fixed while refining the physical integration."""
import argparse
from ..held import need
from ..baseline import save,tab
from . import EVIDENCE
from .coil_driver import FEATHER,FIRM,STRONG,DRIFT,PULSE,analyze
from .reference import rounded


def convergence():
    for i,t,out in ((3,FIRM,DRIFT),(13,FEATHER,DRIFT),(2,FEATHER,PULSE),(9,STRONG,DRIFT)):
        rows=[analyze(i,t,out,refine=k) for k in (1,2,4)]
        for r in rows:
            yield rounded(dict(i=i,N=t.baseline,seed=r["seed"],driver=r["law"],refine=r["refine"],
                   error_gf=r["rms_gf"],deviation_gf=r["rms_gf"]-rows[-1]["rms_gf"],
                   peak_gf=r["extreme_gf"],peak_deviation_gf=r["extreme_gf"]-rows[-1]["extreme_gf"],
                   heat_mW=r["extra_mW"],gain=r["gain"],peak_A=r["peak_A"],
                   trip=r["blocked"],passed=r["trigger"],work_nJ=r["balance_nJ"]),8)


def main(record):
    data=list(convergence())
    for k in ("deviation_gf","peak_deviation_gf","work_nJ"):
        print(k,max(abs(r[k]) for r in data))
    need(max(r["work_nJ"] for r in data)<2.,"combined work")
    save(EVIDENCE/"coil_refine.csv",tab(data),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
