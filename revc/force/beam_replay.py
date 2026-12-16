"""Prescribe one arm motion, switch actual voltage and integrate the moving tip."""
from dataclasses import replace
import argparse
import json
from pathlib import Path
import numpy as np

from ..held import need,digest,canonical,data_hash
from ..baseline import save,tab
from . import EVIDENCE,OUT,GF
from . import optical as o
from . import stylus_panel as panel
from .reference import rounded

c,s=o.c,o.s


def support():
    expected=json.loads((EVIDENCE/"mount_flight.json").read_text())["cases"][11]
    with np.load(OUT/"mount_flight/11.npz") as src:
        housing=[]
        for name in ("base","base_w"):
            need(data_hash(src[name].tobytes())==expected["signals"][name],"changed support")
            housing.append(np.r_[0.,src[name]])
    return housing,expected


def group():
    base=c.f.staged()
    for balance in (True,False):
        t=c.apply(base,weight=False,added=0. if balance else .318)
        for b in (o.Beam(enabled=0),o.Beam(),*(o.Beam(beta=x) for x in (.065,.025,.015,.01))):
            for k in (0,2,3,4):
                yield ("balance" if balance else "return"),0,o.with_beam(
                     replace(t,first_fault=5710 if k else -1,fault=k),b)
    for i in range(36):
        u=np.random.default_rng([226101,i]).uniform
        p=panel.sample(i)
        h=replace(p,skin=u(54.,66.),support=u(.00036,.00044))
        # Compare spread in the guide behind the tip with the narrower
        # spring band. Both use identical manufactured optical variation.
        beam=o.Beam(threshold=u(.00026,.00031),scale=u(.000045,.00007),
                    rise=u(9.,150.)*1.e-6,fall=u(16.,150.)*1.e-6,gain=u(.85,1.15),leak=u(0.,.05))
        for k in (0,2,3,4):
            for tag,tool in (("wide",p),("narrow",h)):
                t=c.apply(c.f.staged(h=tool),added=.318-.01605*9.80665,trim=.318)
                for beta in (0.,.025,.015):
                    yield tag,i,o.with_beam(replace(t,fault=k,first_fault=5710 if k else -1),
                                              replace(beam,beta=beta))


def score(t,z):
    h=t.head
    q=o.evaluate(t,z)
    start=t.segments[0][0]
    r=s.score(h,z|dict(target=np.where(np.arange(t.frames)<start,0.,z["target"])),.018)
    prior=5710
    pre=(0<=r["touch"]<=r["arrived"]<prior and
         max(z["peak"][:prior])/GF<=1.5 and not max(z["peak"][:start]) and
         np.max(abs(z["force"][prior-240:prior]/GF-1.))<=.25 and
         (r["trip"]<0 or r["trip"]>=prior))
    return rounded(dict(**q,**r,skin=h.skin,back_um=h.support*1.e6,
          ahead=int(pre),any_stop=int(r["trip"]>=0),stop_before=int(0<=r["trip"]<prior),
          return_N=t.trim,fault_gf=max(z["peak"][prior:])/GF))


def main(record):
    housing,expected=support()
    log=[]
    rows=[]
    for i,(tag,index,t) in enumerate(group()):
        target,bad=t.path()
        a=s.frames(t.head,target,housing=housing,fault=bad)
        z=o.single(t,a)
        r=score(t,z)
        rows.append(dict(case=i,group=tag,device=index,**r))
        log.append(dict(stimulus=data_hash(t.line().encode()),test=data_hash(a.tobytes()),
                   result=data_hash(np.array(list(z.values())).tobytes())))
        if i%100==0:print("finished",i,flush=True)
    evidence= dict(build=o.fixed()[1],runs=log,source=digest(Path(__file__)),
                    support=expected,**o.hashes(None))
    save(EVIDENCE/"beam_replay.csv",tab(rows),record)
    save(EVIDENCE/"beam_replay.json",canonical(evidence),record)


if __name__=="__main__":
    q=argparse.ArgumentParser(description=__doc__)
    q.add_argument("--record",action="store_true")
    main(q.parse_args().record)
