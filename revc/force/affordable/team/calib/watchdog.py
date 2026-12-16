"""Install self-test: does the stored calibration belong to this unit? (scoring code)

After installation the finger pushes on any rigid surface (no reference
instrument) with a current ramp. Own sensors only: bridge, commanded current,
encoder. The stored constants predict force two ways, from the bridge
(load_scale, tare) and from the motor model (newton_A, Coulomb, load
friction, guide, cogging). Statistic: median of F_bridge / F_motor on the
loading leg above 1 N. Healthy units use their own station file; 'swapped'
units use another unit's whole file (gain, zero is re-tared at run time,
motor model). Threshold chosen on the first half of devices, scored on the
second half (split by whole device).

Run: revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.calib.watchdog 32
"""
from __future__ import annotations
import json, sys
import numpy as np
from .. import common as c
from . import truth as T, run_id as R, station as S, identify as I

OUT = c.OUT / "calib"


def ratio(rec, file, tare):
    mo, fr = file["motor"], file["free"]
    ls = file["sensor"]["load_scale"]
    m = rec["leg"] > 0
    x = rec["pos"]; ph = I.DETENT * x / I.MPR
    fm = (mo["newton_A"] * (rec["i_set"] - mo["zero_A"]) - fr["guide"] * x - mo["coulomb"]
          - mo["cog_s"] * np.sin(ph) - mo["cog_c"] * np.cos(ph)) / (1 + mo["traction"])
    fb = ls * (rec["raw"] - tare)
    m &= fb > 1.
    return float(np.median(fb[m] / fm[m]))


def main(n=32):
    files, plants = [], []
    for a in c.devices("development", n):
        q = T.plant(a, T.draw(a))
        d, _ = R.calibrate(q, ramp_s=1.0, seed=300 + a.index)
        files.append(d); plants.append(q)
    rows = []
    for k, q in enumerate(plants):
        rng = np.random.default_rng(500 + k)
        tare = I.tare(S.idle(q, rng=rng))["tare"]
        rec = S.stop_ramp(q, ramp_s=.5, rng=rng)   # ref_N ignored: own sensors only
        for kind, f in (("healthy", files[k]), ("swapped", files[(k + 1) % n])):
            rows.append(dict(device=k, kind=kind, ratio=ratio(rec, f, tare)))
    c.save_csv(OUT / "watchdog.csv", rows)
    tune = [r for r in rows if r["device"] < n // 2]
    test = [r for r in rows if r["device"] >= n // 2]
    h = np.array([abs(np.log(r["ratio"])) for r in tune if r["kind"] == "healthy"])
    thr = float(h.max() * 1.25)    # 25 % margin above the worst healthy tuning unit
    ht = np.array([abs(np.log(r["ratio"])) for r in test if r["kind"] == "healthy"])
    st = np.array([abs(np.log(r["ratio"])) for r in test if r["kind"] == "swapped"])
    res = dict(threshold_log=thr, healthy_tune_max=float(h.max()),
               false_alarm_test=int((ht > thr).sum()), healthy_test=len(ht),
               detected_test=int((st > thr).sum()), swapped_test=len(st),
               healthy_ratio_sd=float(np.std([r["ratio"] for r in rows if r["kind"] == "healthy"])),
               swapped_ratio_sd=float(np.std([r["ratio"] for r in rows if r["kind"] == "swapped"])))
    (OUT / "watchdog.json").write_text(json.dumps(res, indent=1))
    print(res)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 32)
