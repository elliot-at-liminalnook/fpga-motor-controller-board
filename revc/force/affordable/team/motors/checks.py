"""Light follow-up checks behind MOTORS.md sections 4.7-4.9 (simulation).

    revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.motors.checks hot|wear|spread

hot    : GM2804 winding resistance x1, x1.4, x1.8, controller at cold R (8 dev devices, all families)
wear   : N20 10:1 + 10:1 capstan, rigid stick, friction x1 and x2, dither 0/3/6 N, controller
         constants NOT re-identified (8 dev devices, all families)
spread : FIT0483 + motor-shaft encoder, rigid / inherited presliding, plant friction x0.6-1.8,
         fixed or band-scaled dither, nominal controller constants (One gram, 6 dev devices)

No hidden truth reaches the controller: law constants are the nominal catalogue values; the
band-scaled dither stands for a per-unit breakaway measurement (calib investigator).
"""
import json
import sys

from .. import common as c
from ...approach import result
from . import drives as D
from . import sweep as S
from .candidates import dith

IDX = (2, 4, 5, 7, 11, 12)
MICRO = dict(dry=2.819, per_load=.667)      # catalogue FIT0483 contact-referred friction


def _sums(o):
    return {k: sum(v) for k, v in o.items()}


def hot(n=8):
    cs = c.devices("development", n)
    ref, _ = c.scorecard(c.reference, cs)
    r = S.make(cs[0]).world["r"]
    for m in (1., 1.4, 1.8):
        o, _ = c.scorecard(lambda k: S.make(k, world=dict(r=r * m), calibrated=False), cs)
        print("R x", m, json.dumps(_sums(o)), round(c.retention(ref, o)[1], 3), flush=True)


def wear(n=8):
    cs = c.devices("development", n)
    ref, _ = c.scorecard(c.reference, cs)
    w0 = D.make(cs[0], "n20_10x10").world
    print("ref", json.dumps(_sums(ref)))
    for s in (1., 2.):
        for f in (0., 3., 6.):
            w = dict(dry=w0["dry"] * s, per_load=w0["per_load"] * s, pre=0., hard_share=0.)
            o, _ = c.scorecard(lambda k: D.make(k, "n20_10x10", world=w, calibrated=False,
                                                after=dith(k, "n20_10x10", f) if f else None), cs)
            print("wear x", s, "dither", f, json.dumps(_sums(o)), round(c.retention(ref, o)[1], 3), flush=True)


def spread():
    cases = [c.devices("development", 1, i)[0] for i in IDX]
    rows = [(1., 8., 0.), (1.4, 8., 0.), (1.8, 8., 0.), (.6, 4.8, 0.), (1.4, 11.2, 0.), (1.8, 14.4, 0.),
            (1., 12., 0.), (1.4, 12., 0.), (.6, 16., 0.), (1.8, 16., 0.),
            (1., 8., None), (1., 12., None), (.6, 16., None), (1.8, 16., None)]
    for s, f, pre in rows:
        w = {k: v * s for k, v in MICRO.items()}
        if pre == 0.:
            w.update(pre=0., hard_share=0.)
        ok = sum(result(D.make(k, "micro", motor_counts=4096, calibrated=False, world=w,
                               after=dith(k, "micro", f)), 3)["success"] for k in cases)
        print("friction x", s, "dither", f, "rigid" if pre == 0. else "inherited", ok, "of 6", flush=True)


def freq():
    """FIT0483 stock encoder, 8 N dither at 60-1000 Hz, rigid and inherited (One gram, 6 devices)."""
    from .probe3 import detail
    cases = [c.devices("development", 1, i)[0] for i in IDX]
    for hz in (60., 120., 239., 500., 1000.):
        for w, lab in ((dict(pre=0., hard_share=0.), "rigid"), (None, "inherited")):
            ds = [detail(D.make(k, "micro", world=w, after=dith(k, "micro", 8., hz))) for k in cases]
            print(hz, "Hz", lab, sum(x[0] for x in ds), "ripple gf", [round(x[3], 2) for x in ds], flush=True)


if __name__ == "__main__":
    {"hot": hot, "wear": wear, "spread": spread, "freq": freq}[sys.argv[1]]()
