"""Is the network's failure under the sensor-gain shift extrapolation or a prior?
Bin contact-force error by true force for nn_pop and lin_dev (plant inputs).
Usage: LEARN_BASE=plant python3 -B -m revc.force.affordable.team.learn.shortcut"""
import numpy as np
from . import est as E
from .. import common as c

BINS = [(.005, .5), (.5, 2.), (2., 4.), (4., 9.)]
m = E.fit_population(E.load("train"), False, *E.SELECTED)
cals = E.cal_of(E.load("development", "none"))
rows = []
for sh in ("none", "scale"):
    _, agg = E.evaluate(m, E.load("development", sh), cals=cals)
    for name in ("nn_pop", "nn_dev", "lin_dev", "lin_pop"):
        F = np.concatenate([t["force"] for t, _ in agg[name]])
        e = np.concatenate([est - t["force"] for t, est in agg[name]])
        for lo, hi in BINS:
            k = (F > lo) & (F <= hi)
            rows.append(dict(shift=sh, model=name, lo=lo, hi=hi, n=int(k.sum()),
                             rms=float(np.sqrt(np.mean(e[k] ** 2))) if k.any() else np.nan,
                             bias=float(np.mean(e[k])) if k.any() else np.nan))
            print(rows[-1])
c.save_csv(E.RES / "shortcut_bins.csv", rows)
