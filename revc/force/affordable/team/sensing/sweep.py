"""One-at-a-time sensor-parameter sweeps on the frozen single-finger bench.

Question: how bad may the contact-force reading get before each family fails?
The plant, motor (gm28), mechanics and mode-4 controller are those of
common.cheap(); only the rig sensor fields in sim/rig.def / measure.hpp change.

Information honesty: the controller still sees only the (degraded) sensor
reading, its encoder and phase currents. Sensor fields are plant-side truth
about the instrument; the controller's calibration constants (law.tare,
law.load_scale) stay at their nominal values, i.e. an *uncorrected* error.

Usage:
  python3 -B -m revc.force.affordable.team.sensing.sweep PARAM [PARAM...] [--n 24]
  python3 -B -m revc.force.affordable.team.sensing.sweep --reference --n 24
Writes revc/out/affordable/team/sensing/sweep_<param>.csv
"""
from __future__ import annotations
import argparse, json, time
from pathlib import Path
import numpy as np
from .. import common as c

OUT = c.OUT / "sensing"
GF = 0.00980665

# Grids. Units: N for force-like fields, ticks of 50 us for period/latency.
GRID = {
    "baseline": [None],
    "force_rms": [.003, .01, .03, .1],            # N per output sample
    "force_period": [10, 20, 50, 100],            # 2 kHz .. 200 Hz output
    "latency": [10, 20, 40, 100],                 # 0.5 .. 5 ms extra delay
    "force_code": [.001, .003, .01],              # N quantization step
    "bias": [.002, .005, .01, .02, -.01, .05],    # N zero error
    "beta": [.97, .9, .8, 1.1],                   # gain error
    "memory": [.002, .005, .01, .03, .1],         # hysteresis half width N
    "relax": [.01, .03, .1, .3],                  # creep/relaxation fraction
    "relax_fine": [.001, .003],                   # added after relax=.01 failed
    "memory_fine": [.0035],
    "nonlin": [.01, .03, .1],                     # N at full scale (x^2)
    "sensor_mass": [.005, .01, .02],              # kg moving on sensing side
}

METRICS = ("peak_N", "tail_worst_gf", "tail_bias_gf", "hold_peak_N", "hold_mean_N",
           "grip_worst_N", "first_top_gf", "track_rms_N", "track_peak_N",
           "relative_gf", "absolute_N", "ripple_gf", "read_rms_gf", "trip")


def profile(case, param=None, value=None, motor="gm28", extra=None):
    q = c.cheap(case, motor)
    rig = dict(extra or {})
    if param is not None:
        rig[param] = value
    return q.modify(rig=rig) if rig else q


def score(make, cases, tag):
    rows = []
    for cs in cases:
        q = make(cs)
        for k in c.FAMILIES:
            try:
                d = c.family(q, k); s = int(d["success"])
            except Exception as e:  # invalid parameter set counts as failure
                d, s = {"error": str(e)[:100]}, 0
            row = dict(tag=tag, device=cs.index, family=k, success=s)
            row.update({m: d.get(m, "") for m in METRICS})
            if "error" in d:
                row["error"] = d["error"]
            rows.append(row)
    return rows


def run_param(param, n, pop="development"):
    cases = c.devices(pop, n)
    rows = []
    for v in GRID[param]:
        tag = f"{param}={v}"
        t = time.time()
        field = param.replace("_fine", "")
        rows += score(lambda cs: profile(cs, None if v is None else field, v), cases, tag)
        ok = {k: sum(r["success"] for r in rows if r["tag"] == tag and r["family"] == k)
              for k in c.FAMILIES}
        print(tag, ok, f"{time.time()-t:.1f}s", flush=True)
    c.save_csv(OUT / f"sweep_{param}.csv", rows)


def run_reference(n, pop="development"):
    cases = c.devices(pop, n)
    rows = score(c.reference, cases, "reference")
    c.save_csv(OUT / "reference.csv", rows)
    print({k: sum(r["success"] for r in rows if r["family"] == k) for k in c.FAMILIES})


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("params", nargs="*")
    a.add_argument("--n", type=int, default=24)
    a.add_argument("--reference", action="store_true")
    o = a.parse_args()
    if o.reference:
        run_reference(o.n)
    for p in o.params:
        run_param(p, o.n)
