"""Force a position count error during contact. Compare raw and fused signals."""
import argparse
from pathlib import Path
import numpy as np
from ..baseline import save,tab
from ..held import digest,canonical
from . import crossover as x,OUT,EVIDENCE

NEW=14174391
RAW=x.Check(0.,0.,.020,0.)
GUARD=x.Check(0.,0.)
BLEND=x.Check(1.,5.)


def settings():
    # Thresholds selected with eight devices only. Vary gain separately
    # from guard and compare with a plain low pass of the same speed.
    for alpha in (0.,1.,.5):
        for hz in (0.,1.5,5.,15.,35.):
            if alpha and not hz:continue
            for i in range(8):
                for jump in (-1,0,1):
                    yield "develop",i,jump,x.Check(alpha,hz),dict(steps=12)
    for name,mode in (("raw",RAW),("bounded",GUARD),("blend",BLEND)):
        for i in range(24):
            for jump in (-1,0,1):
                yield name,i,jump,mode,dict(seed=NEW)
            if i<8:
                for jump in (-16,-4,-2,2,4,16):
                    yield name,i,jump,mode,dict(seed=NEW)
    for name,mode in (("raw",RAW),("blend",BLEND)):
        for i in range(16):
            for jump in (-1,0,1):
                yield name+"_skew",i,jump,mode,dict(seed=NEW,style="late")
            for fault in (1,2,3):
                yield name+"_pressure",i,0,mode,dict(seed=NEW,fault=fault)
    for mode in (RAW,BLEND):
        for i in range(3):
            for jump in (-1,0,1):
                yield "fine",i,jump,mode,dict(seed=NEW,steps=48)


def main(record):
    rows=[]
    logs=[]
    folder=OUT/"crossover"
    folder.mkdir(exist_ok=True,parents=True)
    for n,(tag,i,jump,mode,kw) in enumerate(settings()):
        row,v,h=x.run(i,jump,mode,**kw)
        if not n%48:print(tag,n,flush=True)
        rows.append(dict(case=n,group=tag,seed=kw.get("seed",x.b.SEED),**row))
        logs.append(h)
        if i==1 and not tag in ("develop","fine"):
            np.savez_compressed(folder/f"{n}.npz",**v)
    evidence=dict(bench=digest(Path(__file__)),controller=digest(Path(x.__file__)),
       ruler=digest(Path(x.r.__file__)),sources=x.b.sources(),build=x.rig()[1],cases=logs)
    save(EVIDENCE/"crossover.csv",tab(rows),record)
    save(EVIDENCE/"crossover.json",canonical(evidence),record)
    print(len(rows),"tests")


if __name__=="__main__":
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument("--record",action="store_true")
    main(arg.parse_args().record)
