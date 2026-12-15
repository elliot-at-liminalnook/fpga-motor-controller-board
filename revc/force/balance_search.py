"""Try a bounded slow pressure correction after seeing the coupled failures."""
import argparse

from ..baseline import save,tab
from . import EVIDENCE,GF,OUT
from .opposed import COORDINATED,SEED,example,pulse,summary

HOLD=681513
GENTLE=dict(boost=1.,boost_below=0.,boost_hz=140.,boost_error=.003)
CONDITIONS=(("pinch",4.,1.),("touch",.12,1.),("tiny",GF,.25))


def screens():
    for g in (0.,1.,2.,3.,4.,6.):
        for task,goal,step in CONDITIONS:
            rows=[]
            for j in (0,2,3,7,9,11,13,16,18,21,23):
                r=pulse(j,example(j,SEED),COORDINATED,goal,step=step,law=GENTLE|dict(boost=g))
                rows.append(dict(test=task,mode=str(int(g)),**r))
            yield summary(rows)


def new_cases(size=32):
    for task,goal,step in CONDITIONS:
        for name,law in (("original",None),("all",GENTLE)):
            rows=[]
            for j in range(size):
                r=pulse(j,example(j,HOLD),COORDINATED,goal,step=step,law=law)
                rows.append(dict(test=task,mode=name,**r))
            yield rows


def main(record=False):
    OUT.mkdir(exist_ok=True,parents=True)
    save(EVIDENCE/"balance_screen.csv",tab(list(screens())),record)
    detail=[]
    results=[]
    for rows in new_cases():
        detail.extend(rows)
        results.append(summary(rows))
        print(tab(results[-1:]).splitlines()[-1],flush=True)
    (OUT/"balance-fresh.csv").write_text(tab(detail))
    save(EVIDENCE/"balance_fresh.csv",tab(results),record)


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record",action="store_true")
    main(**vars(ap.parse_args()))
