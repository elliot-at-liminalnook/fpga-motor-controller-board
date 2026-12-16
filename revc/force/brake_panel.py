"""Challenge the negative current envelope after unexpected contact."""
from dataclasses import replace
import argparse
from .brake_path import choose,Shape,evaluate


def cases():
    for name,shape in (
        ("hard20",Shape(20.)),("hard14",Shape(14.)),
        ("soft",Shape(40.,30.,2.,30.)),("slow",Shape(40.,30.,1.,30.)),
        ("both",Shape(40.,30.,1.,2.)),
        ("hybrid",Shape(20.,30.,3.,30.)),
        ("early",Shape(16.,30.,8.,30.))):
        for height in (12.,18.,24.,30.,36.):
            yield name,choose(shape,height=height)

    # Deliberate disagreements between the position task and the second
    # calculation. Keep drive and monitor histories physically separate.
    fast,guarded=Shape(),Shape(16.,30.,8.,30.)
    for name,t in (
        ("unbounded",replace(choose(),allowed=guarded)),
        ("tighter",replace(choose(guarded),allowed=fast)),
        ("rate",replace(choose(replace(guarded,rate_h=9.)),allowed=guarded)),
        ("elbow",replace(choose(replace(guarded,elbow=25.)),allowed=guarded)),
        ("tolerated",replace(choose(replace(guarded,rate_h=8.0001)),allowed=guarded)),
        ("old",replace(choose(guarded),kind="stale",when=1470)),
        ("blind",choose(guarded,multiplier=0.)),
        ("uncaught",replace(choose(),allowed=guarded,kind="copy",when=0))):
        yield name,t


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    evaluate(cases(),"brake_panel",p.parse_args().record)
