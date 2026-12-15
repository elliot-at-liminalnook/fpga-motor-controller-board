"""Run the earlier control settings and the best stationary alternatives on fresh fixtures."""
import argparse

from ..baseline import tab,save
from . import EVIDENCE,OUT
from .grip_panel import change
from .strength import aggregate,describe,designs,replay
from .stronger import ATTEMPTS,TASKS

NEW=109621
HOLD=("base","calm","pressure","stiff")


def evaluate(seed=NEW,n=24):
    for t in (t for t in designs() if t.name in TASKS):
        for option in HOLD:
            q=t.design()
            if option!="base": q=change(q,**ATTEMPTS[option])
            rows=[]
            for i in range(n):
                y,w=replay(i,q,seed)
                rows.append(dict(variant=option,name=t.name,seed=seed,**describe(i,y,w,q)))
            stats=aggregate(rows)
            print(t.name,option,stats["strong_ok"],stats["strong95_gf"],flush=True)
            yield rows,dict(variant=option,seed=seed,**stats)


def main(record=False):
    sets=list(evaluate())
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"load_gains.csv").write_text(tab([r for rows,_ in sets for r in rows]))
    save(EVIDENCE/"load_gains.csv",tab([r for _,r in sets]),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(**vars(p.parse_args()))
