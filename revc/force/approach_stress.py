"""Independent release, impact and zero-error challenges for the moving finger."""
import argparse

from ..baseline import tab,save
from . import EVIDENCE,OUT
from .backoff import attempt,REACH,OPEN,SECOND,summarize
from .encounter import SKINS,GF
from .unseen import PADS


def settings():
    for state in ("bare","light","firm"):
        yield state,"base",REACH,{},"mechanics",GF
    for condition in ("drift","bearing","wide"):
        yield "light",condition,REACH,{},condition,GF
    for case,params,effort in (
          ("tap",{},.25),("half",{},.5),("warm",dict(fault=.3*GF),1.),
          ("wall",dict(pad=4.e-6,power=1.,g1=0.,g2=0.,g3=0.,refine=4.),1.)):
        yield "light",case,REACH,params,"mechanics",GF*effort
    yield "firm","wall",REACH,dict(pad=4.e-6,power=1.,g1=0.,g2=0.,g3=0.,refine=4.),"mechanics",GF
    for state in ("light","firm"):
        yield state,"careful",OPEN,dict(pad=4.e-6,power=1.,g1=0.,g2=0.,g3=0.,refine=4.),"mechanics",GF


def challenge(n=64):
    for i in range(n):
        for cover,name,law,params,style,goal in settings():
            j=8 if name in ("wall","careful") else 4 if name in ("tap","half") else 1
            if i>=64//j: continue
            override={k:v for k,v in params.items() if k!="fault"}
            # 1.45 s for the slower controller, and longer for the tiny taps.
            end=1.45 if name=="careful" else 1.75 if goal<GF else 1.
            _,d=attempt(i,SKINS[cover],law,SECOND,goal,end,style=style,plant=override,
                        fault=params.get("fault",0.))
            yield dict(i=i,material="stiff" if "pad" in params else PADS[i%8],
                       cover=cover,test=name,**d)
        if i%8==7: print("cases",i+1,flush=True)


def main(record=False):
    rows=list(challenge())
    stats=list(summarize(rows,("cover","test")))
    OUT.mkdir(exist_ok=True,parents=True)
    (OUT/"approach_stress.csv").write_text(tab(rows))
    save(EVIDENCE/"approach_stress.csv",tab(stats),record)
    print(tab(stats))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(**vars(p.parse_args()))
