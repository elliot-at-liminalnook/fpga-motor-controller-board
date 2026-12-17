"""Probe: does a softer/other station load expose the marginal-ripple One-gram failures? (train)"""
from ... import jobs as J
from . import recipes as R
for pad in (2e-4, 5e-5, 6e-4):  # pad=0 raised "transmission needs shorter integration" (kept in CALIB2.md)
    R.STATION_WORLD = dict(pad=pad, load_mass=.015)
    out = []
    for d, ok in ((29, 0), (37, 0), (13, 0), (2, 1), (10, 1), (58, 1), (83, 1), (91, 1), (97, 1)):
        arms, _ = R.build(J.sample(J.POP["train"], d), ["e"])
        out.append(f"{d}{'+' if ok else '-'}:{R.selftest(arms['e'])['ripple_gf']:.2f}")
    print("pad", pad, " ".join(out), flush=True)
