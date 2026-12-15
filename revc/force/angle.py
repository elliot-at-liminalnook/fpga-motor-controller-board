"""Separate position noise from guide friction at high force.

Keep each motor, force sensor, guide variation and command history fixed.
Scale the two terms of guide resistance by the measured pooled fits.
Use the analogous grade in each world. The controller never sees the
nominal or realized guide size, the encoder noise or the object stiffness.
"""
import argparse
from dataclasses import dataclass

import numpy as np

from ..baseline import save,tab
from ..held import need
from . import OUT,EVIDENCE
from .delicate import TRIAL
from .grip_panel import change
from .observer import design,read
from .reference import rounded
from .routing import pair


@dataclass(frozen=True)
class Route:
    size: str="small"
    sigma: float=.01
    bits: int=16
    delay: float=30.
    rate: int=20000
    ideal_force_noise: bool=False

    def physical(self,w):
        if self.size=="free":
            w.update(dry=0.,per_load=0.,pre=0.,hard_share=0.)
        elif self.size!="small":
            a,b=pair("small"),pair(self.size)
            for k in ("dry","per_load"):
                w[k]*=b[k]/a[k]
        w.update(bits=self.bits,sigma_deg=self.sigma,read_us=self.delay,rate=self.rate)
        if self.ideal_force_noise: w["noise_uV"]=0.

    def __call__(self,w,u,moves,plan):
        self.physical(w)


def changes():
    # Report both idealizations and constraints. A zero sigma still
    # leaves systematic error, quantization and delay in the encoder.
    for test in ("small","medium","large","free"):
        for sigma,bits in ((.01,16),(.005,16),(.0025,16),(.0025,18),(.001,18),(0.,20)):
            yield "angular",Route(test,sigma,bits),None
    yield "quiet_bridge",Route(ideal_force_noise=True),None
    for bw in (237.,180.,140.,105.,80.,60.,40.,25.):
        yield "bandwidth",Route(),bw


def comparisons():
    for label,route,bw in changes():
        q=design(10.5,"motion")
        if bw: q=change(q,bandwidth=bw)
        rows=[read(i,q,"fixtures",label,inputs=route) for i in range(24)]
        def v(k): return np.array([a[k] for a in rows])
        a,b=v("peak_gf"),abs(v("rise_gf")-1.)
        valid=~v("tripped").astype(bool)
        ids=dict(trial=label,size=route.size,bits=route.bits,noise_deg=route.sigma,
                 observer_hz=q["law"]["bandwidth"],seed=TRIAL)
        pre=pair(route.size) if route.size!="free" else dict(dry=0.,per_load=0.)
        row=rounded(dict(**ids,n=len(rows),valid=sum(valid),
              load_N=10.5,dry_N=pre["dry"],load_factor=pre["per_load"],
              hold=sum((a<=.25)&valid),rise=sum((b<=.25)&valid),
              both=sum((a<=.25)&(b<=.25)&valid),
              peak50_gf=np.median(a),peak95_gf=np.percentile(a,95.),worst_gf=max(a),
              change95_gf=np.percentile(b,95.),least_gf=min(v("rise_gf")),largest_gf=max(v("rise_gf")),
              worst_up_gf=max(v("upper_gf"))),8)
        print(label,route.size,route.sigma,bw,row["both"],row["peak95_gf"],flush=True)
        yield row,[ids|a for a in rows]


def main(record=False):
    OUT.mkdir(parents=True,exist_ok=True)
    cells=list(comparisons())
    need(len(cells)==33,"incomplete comparison")
    (OUT/"angle.csv").write_text(tab([v for _,a in cells for v in a]))
    save(EVIDENCE/"angle.csv",tab([s for s,_ in cells]),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(**vars(p.parse_args()))
