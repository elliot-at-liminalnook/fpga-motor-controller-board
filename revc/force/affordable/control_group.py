"""Unmodified force-law baseline across the first development specimens."""
import argparse
from . import jobs as j,EVIDENCE
from ..reference import rounded
from ...baseline import save,tab


def run(record=False):
    for job in j.PRESS:
        data=[]
        for k in range(32):
            d=j.sample(j.POP["development"],k)
            row=j.evaluate(d,job)
            data.append(rounded(dict(job=job,device=k,material=d.material,gap_um=d.gap*1.e6,**row)))
        print(job, sum(d["success"] for d in data),sum(not d["valid"] for d in data),flush=True)
        save(EVIDENCE/f"control_{job}.csv",tab(data),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    run(p.parse_args().record)
