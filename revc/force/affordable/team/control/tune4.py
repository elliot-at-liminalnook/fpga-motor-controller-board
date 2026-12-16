"""Experiment A: can tuning the existing mode 4 loop fix the one-gram family on
brushed gearmotors without dither? Sweeps friction-compensation constants
(coulomb, traction) and the force-correction rate (omega) on the frozen bench.
Development devices only.
"""
import sys, time
from .. import common
from . import scan
from ... import prototype as p

scan.frozen()
n = int(sys.argv[1]) if len(sys.argv) > 1 else 8
cases = common.devices("development", n)
rows = []
t0 = time.time()
for motor in ("micro", "hpcb"):
    for fs in (0., .5, 1., 1.5):
        for om in (.5, 1., 2.):
            def make(c):
                q = common.cheap(c, motor)
                law = dict(coulomb=q.law["coulomb"] * fs, traction=q.law["traction"] * fs,
                           omega=q.law["omega"] * om)
                return q.modify(law=law)
            r = scan.card(make, cases, families=(3,), label=f"{motor}:fric{fs}:omega{om}")
            ok = [x for x in r if x["device"] in (2, 4, 5, 7)]
            print(motor, fs, om, scan.summary(r), "refpass-set", sum(int(x["success"]) for x in ok),
                  "ripple_med", sorted(x.get("ripple_gf", 99) for x in r)[len(r)//2],
                  "rel_med", sorted(x.get("relative_gf", 99) for x in r)[len(r)//2],
                  "holdW_med", sorted(x.get("hold_heat_W", 0) for x in r)[len(r)//2],
                  f"{time.time()-t0:.0f}s", flush=True)
            rows += r
common.save_csv(scan.bench.OUT / "tune4.csv", rows)
