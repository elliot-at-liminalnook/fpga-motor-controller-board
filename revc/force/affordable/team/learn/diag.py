"""Diagnostics for the hand calculations (stiction+cogging band; cheap sensor at hold)."""
import numpy as np
from .. import common as c
from ... import lab
from . import gen
for case in c.devices("development", 6):
    q = gen.profile(case)
    y = lab.engine(q, 4)
    sl = slice(len(y) - 8000, len(y))
    w = q.world
    ratio = w["ratio"] / w["radius"]
    ang = w["theta"] if "theta" in w else case.world["theta"]
    pole = ang + ratio * np.asarray(y.x)[sl]
    cog = q.rig["harmonic"] * np.sin(q.rig["detent"] * pole + q.rig["cog_phase"])
    fm = q.law["newton_A"] * np.asarray(y.q)[sl]
    j = np.asarray(y.joint)[sl]
    band = w["dry"] + w["per_load"] * j.mean()
    print(case.index, "fm-j %.4f" % (fm - j).mean(), "fm+cog-j %.4f" % (fm + cog - j).mean(), "band %.4f" % band, "harm %.3f" % q.rig["harmonic"])
    qs = gen.profile(case, "gm28s"); r = gen.sensor(case)
    y = lab.engine(qs, 4)
    f = np.asarray(y.bridge); s = np.asarray(y.sensed)
    sl = slice(len(y) - 1000, len(y))
    print("   sensed %.4f bridge %.4f  hand(+mem) %.4f hand(-mem) %.4f  min f last 0.8s %.4f max %.4f" % (
        s[sl].mean(), f[sl].mean(), r["beta"]*f[sl].mean()+r["bias"]+r["nonlin"]*(f[sl].mean()/7.649)**2+r["memory"],
        r["beta"]*f[sl].mean()+r["bias"]+r["nonlin"]*(f[sl].mean()/7.649)**2-r["memory"], f[-16000:].min(), f[-16000:].max()), r)
