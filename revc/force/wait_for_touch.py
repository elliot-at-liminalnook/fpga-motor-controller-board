"""Compare a fixed pressure schedule with observed readiness on the moving arm."""
from dataclasses import replace
from pathlib import Path
import argparse

from ..held import digest
from . import appointment as a
from . import stylus_panel as panel


def check():
    yield "control",a.settle()
    yield "control",a.settle(quiet=0)
    for key in (0,1837,51162):
        yield "continuation",a.settle(delivered=key)
    for error in ("expired","other","epoch","plus_one","stale","stale_joint","no_grant"):
        yield "handoff",a.settle(kind=error,when=8000)
    yield "late",a.settle(kind="expired",when=10000)
    yield "before",a.settle(kind="expired",when=7980)
    for gap in (.06,.1,.2,.25,.3,.35,.45,.55,.65,.85):
        # Use equal grant, force target and total time. First give the
        # original 118 ms pressure interval a chance on the new mechanics.
        yield "timed",a.settle(gap=gap,deadline=434.,quiet=0)
        yield "observed",a.settle(gap=gap)
    for j in (1,2,7,13,19,31):
        yield "tool"+str(j),a.settle(example=panel.sample(j,panel.FRESH))
    for settings in (dict(arm=dict(steps=2)),dict(arm=dict(supply=22.)),
            dict(arm=dict(load=.10,model_load=.07)),dict(arm=dict(clearance=.10)),
            dict(arm=dict(clearance=.12)),dict(visc=1.4),dict(clear_rate=.025),
            dict(example=panel.s.Head(onset=0.)),dict(example=panel.s.Head(outboard=.00175))):
        yield "challenge",a.settle(**settings)


def source(wd):
    return a.dependencies(wd)|dict(sequence=digest(Path(__file__)))


def batches():
    # Keep the grant, paired timing and sensitivity tests separately
    # reproducible if a long-running emulator process is interrupted.
    trials=list(check())
    return dict(touch_boundary=trials[:14],touch_trigger=trials[14:34],touch_spread=trials[34:])


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record",action="store_true")
    parser.add_argument("--only",choices=list(batches()))
    opt=parser.parse_args()
    for name,group in batches().items():
        if opt.only and opt.only!=name:continue
        print(name,flush=True)
        a.c.evaluate(group,name,opt.record,a.install,a.answer,source)
