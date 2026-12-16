"""Re-solve adhesive equilibrium on each mesh before integrating pressure."""
from dataclasses import replace
from pathlib import Path
import argparse
import numpy as np
from . import EVIDENCE,GF,tack as base
from .reference import rounded
from ..baseline import save,tab
from ..held import canonical,digest

j=base.j


def values(p,n):
    t=replace(p,n=n)
    radius=t.invert(.025*GF)
    load=t.stress(radius,n)
    d,a,b=t.endpoints()
    z=t.state(radius)[0]
    gap=t.h*radius
    ref=None
    if not t.adhesion:
        v=j.layer.parabola(np.sqrt(z),j.NU,512)
        ref=4./3.*v[0]*z**1.5*t.load/GF
    return rounded(dict(mm=p.radius*1.e3,W_mJ_m2=p.adhesion*1.e3,n=n,
         goal_gf=.025,patch_um=gap*1.e6,indent_um=z*t.length*1.e6,alternative_gf=ref,
         detach_um=t.state(d)[0]*t.length*1.e6,join_gf=t.state(a)[1]*t.load/GF,
         pull_gf=-t.state(b)[1]*t.load/GF,**load))


def sensitivities():
    for n in (128,256,512,1024):
        for mm,E in base.TIPS:
            for work in base.LOADS:
                yield values(j.Joint(mm*.001,.0002,E*1.e3,work*.001),n)


def inputs():
    return dict(mesh=digest(Path(__file__)),physical=digest(Path(j.__file__)),
                solver=digest(Path(j.layer.__file__)),cases=digest(Path(base.__file__)))


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--record",action="store_true")
    write=cli.parse_args().record
    save(EVIDENCE/"tack_mesh.csv",tab(list(sensitivities())),write)
    save(EVIDENCE/"tack_mesh.json",canonical(inputs()),write)
