"""Challenge the return weight with force from a real support path."""
import argparse

from .guide import Leaf
from .mirror import DRIVE,SPLIT,PAIR,ADVANCE
from .motion import report,result


def choices():
    for um in (50,100,150):
        k=Leaf(t=1.e-6*um).k
        for name,policy,share in (("plain",PAIR,0.),("drive",DRIVE,0.),
                                  ("split",SPLIT,.45),("bypass",SPLIT,0.)):
            yield name+"_"+str(um),policy,dict(guide_k=k,guide_read=share)
    for f in (.001,.005,.010):
        for name,share in (("drive",0.),("read",1.)):
            yield name+"_"+str(int(f*1000.))+"mN",DRIVE,dict(output_dry=f,guide_read=share)


def trials():
    for name,s,changes in choices():
        for i in range(12):
            yield result(i,"quick",name,s,opts=ADVANCE,changes=changes)
        print(name,flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    report(trials(),"guided",p.parse_args().record)
