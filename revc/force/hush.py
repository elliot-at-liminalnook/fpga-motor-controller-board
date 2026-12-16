"""Can a pressure witness reject a bad correction that passes current checks?"""
import argparse
from itertools import product

import numpy as np

from ..baseline import save,tab
from ..held import need
from . import EVIDENCE
from .finger import FS
from .receiver import entry
from .reference import rounded,rms
from .ringing import hold
from .tracking import FIT,TRIM


def detect(force,primary,command,valid,rule,band=.5):
    # 4 N is supplied independently by the stationary hold task. The
    # decision never sees simulated contact, velocity or subsequent motion.
    n=len(force)
    need(primary.shape==command.shape==valid.shape==(n,),"monitor vector")
    if rule=="current":
        event=abs(primary-command)>.05
    elif rule=="force":
        event=(abs(force-4.)>=band)&valid
    else:raise ValueError(rule)
    # Evaluate only after this preload case has had 3 ms to supply the
    # first settled pressure result. It does not cover first contact.
    hit=np.flatnonzero(event & (np.arange(n)>=round(.003*FS)))
    return int(hit[0]) if len(hit) else n


def replay(arm,cfg,kwargs,raw,rule,band=.5,wait_ms=.5,failure="none"):
    force=raw.sensed.copy()
    if failure=="frozen":force[:]=4.
    if failure=="shift":force+=.30
    n=len(raw)
    fired=detect(force,raw.q_adc,raw.amps,raw.witness>0,rule,band)
    cut=min(n,fired+round(wait_ms*FS/1000.))
    y=raw
    if cut<n and cfg.track:
        # Cancel only the extra correction, retaining the original current.
        # The replay shares the complete plant and inner controller. It
        # reproduces every pre-cut sample and pulse without prediction.
        override=raw.amps.copy()
        override[:cut]=raw.sent_A[:cut]
        y=hold(FIT,arm=arm,override=override,**kwargs)
        for key in ("actual","q","q_adc","sensed","pu","pv","pw","sent_A","encoder"):
            need(np.array_equal(raw[key][:cut],y[key][:cut]),"history changed "+key)
        need(np.array_equal(y.sent_A[cut:],raw.amps[cut:]),"motion trim survived cut")
    a=y.actual-4.
    return rounded(dict(axis="C" if arm else "RTL",config=cfg.key,
        support=kwargs["supply"],i=kwargs["i"],corner=int(kwargs["corner"]),
        observer=rule,band_N=band if rule=="force" else None,wait_ms=wait_ms,
        failure=failure,trigger=int(fired<n),start_ms=fired*1.e3/FS if fired<n else None,
        cut_ms=cut*1.e3/FS if cut<n and cfg.track else None,
        before_N=max(raw.peak),original_free=int(min(raw.least)==0.),
        after_N=max(y.peak),min_N=min(y.least),free=int(min(y.least)==0.),
        major_A=max(abs(y.q_adc-y.amps)),trip=int(max(y.current_fault)),
        late_rms_N=rms(a[-800:])),9)


def study(arm,cfg,i,corner,supply):
    kw=dict(i=i,corner=corner,supply=supply)
    y=hold(cfg,arm=arm,**kw)
    yield replay(arm,cfg,kw,y,"current")
    for band in (.25,.5,1.):
        yield replay(arm,cfg,kw,y,"force",band)
    for fault in ("frozen","shift"):
        yield replay(arm,cfg,kw,y,"force",failure=fault)
    for delay in (0.,5.,20.):
        yield replay(arm,cfg,kw,y,"force",wait_ms=delay)


def main(record):
    rows=[]
    for arm in (True,False):
        with entry(arm):
            for cfg,i,corner,supply in product((FIT,TRIM),range(3),(False,True),("fixture","motor")):
                rows.extend(study(arm,cfg,i,corner,supply))
    save(EVIDENCE/"hush.csv",tab(rows),record)
    print(tab([r for r in rows if r["i"]==0 and r["corner"]==1 and r["axis"]=="C" and
               r["config"]=="trim" and r["support"]=="fixture"]))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record",action="store_true")
    main(parser.parse_args().record)
