"""Online adaptation without learning: free-air re-tare at the start of each run.

Every scored run starts clear of the object (protocol: approach from clear). The
deployed estimator takes the mean cheap-sensor reading over 2-10 ms after start
(blocks 4-19, after the CIC start-up), compares it with the same window of the
station run, and subtracts the difference from every later reading. Then the
per-device bank (and bank + learned residual) are applied unchanged. Uses only
the sensor reading and the run's own start time.
Usage: python3 -B -m revc.force.affordable.team.learn.adapt"""
import numpy as np
from . import est as E, est2 as E2
from .. import common as c

W = slice(4, 20)


def retared(t, cal):
    u = dict(t)
    u["sensed"] = t["sensed"] - (np.mean(t["sensed"][W]) - np.mean(cal["sensed"][W]))
    return u


def run():
    m = E2.fit_population(E.load("train", motor="gm28s"), *E2.SELECTED)
    cals = E.cal_of(E.load("development", "none", motor="gm28s"))
    rows = []
    for sh in ("none", "temp", "aged", "stiff"):
        E2._cache.clear()
        tr = E.load("development", sh, motor="gm28s")
        for tare in (False, True):
            agg = {}
            for dev in sorted({t["dev"] for t in tr}):
                cal = cals[dev]
                test = [retared(t, cal) if tare else t for t in tr if t["dev"] == dev and t["kind"] != "cal"]
                out = E2.deploy(m, cal, test)
                for n in ("static_dev", "bank_dev", "bank_dev+nn"):
                    agg.setdefault(n, []).extend(out[n])
            for n, r in agg.items():
                s = E.summarize(r)
                rows.append(dict(shift=sh, retare=int(tare), model=n, rms_contact=s["rms_contact"],
                                 hold_pass=s["hold_pass"], touch_pass=s["touch_pass"],
                                 touch_worst_med_gf=s["touch_worst_med_gf"]))
                print(rows[-1], flush=True)
    c.save_csv(E.RES / "adapt.csv", rows)


if __name__ == "__main__":
    run()
