"""Diagnose the physics baseline: decompose motor force at standstill (truth signals)."""
import numpy as np
from .. import common as c
from ... import lab
from . import gen
case = c.devices("development", 1)[0]
q = gen.profile(case)
k = q.law["newton_A"]
for job in (4, 5):
    y = lab.engine(q, job)
    n = len(y)
    sl = slice(n - 8000, n - 400) if job == 4 else slice(0, n)
    Fm = k * np.asarray(y.q)          # plant q-axis current (true mean)
    print("job", job, "w", {kk: round(q.world[kk], 4) for kk in ("dry", "per_load", "viscous", "kt")})
    for f in ("actual", "joint", "resistance", "x", "carrier", "finger", "v"):
        a = np.asarray(getattr(y, f))[sl]
        print(f"  {f:10s} mean {a.mean():.5f} std {a.std():.5f}")
    print("  NA*q mean", Fm[sl].mean(), "NA*q_adc", (k*np.asarray(y.q_adc))[sl].mean(),
          " torque/radius?", (np.asarray(y.torque)[sl]/q.world['radius']).mean())
    a = np.asarray(y.actual); j = np.asarray(y.joint); r = np.asarray(y.resistance)
    X = np.column_stack((Fm, np.asarray(y.x), np.ones(n)))
    w, *_ = np.linalg.lstsq(X[sl], a[sl], rcond=None)
    print("  fit actual~NA*q,x,1:", w, "rms", np.sqrt(np.mean((X[sl] @ w - a[sl])**2)))
    print("  joint-actual mean", (j - a)[sl].mean(), " NA*q - joint mean", (Fm - j)[sl].mean())
