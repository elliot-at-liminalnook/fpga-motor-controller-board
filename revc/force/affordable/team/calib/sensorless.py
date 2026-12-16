"""Can calibrated current replace the force bridge? (scoring code: uses truth only to build plants)

Identify newton_A, Coulomb, load friction and guide spring at the station
(1 s ramps), then predict contact force from commanded current and own
encoder on a DIFFERENT validation ramp (2 s, other noise seed), using the
best case for the estimator: the motion direction (leg) is given. Compare
with the station load cell. Also report the per-device error when the
nameplate constants are used instead.

Run: revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.calib.sensorless [n]
"""
from __future__ import annotations
import sys, json
import numpy as np
from .. import common as c
from . import truth as T, run_id as R, station as S, identify as I

OUT = c.OUT / "calib"


def predict(rec, na, coul, tr, guide, k0=0., cog=(0., 0.)):
    i = rec["i_set"] - k0; x = rec["pos"]; s = rec["leg"]
    ph = I.DETENT * x / I.MPR
    # NA*(i - k0) = F + g x + s(c + tr F) + cogging -> solve for F
    return (na * i - guide * x - s * coul - cog[0] * np.sin(ph) - cog[1] * np.cos(ph)) / (1. + s * tr)


def main(n=12):
    rows = []
    for a in c.devices("development", n):
        q = T.plant(a, T.draw(a))
        d, _ = R.calibrate(q, ramp_s=1.0, seed=50 + a.index)
        val = S.stop_ramp(q, ramp_s=2.0, rng=np.random.default_rng(900 + a.index))
        m = (val["leg"] != 0) & (val["ref_N"] > .3)
        mo, fr = d["motor"], d["free"]
        est = predict(val, mo["newton_A"], mo["coulomb"], mo["traction"], fr["guide"], mo["zero_A"])
        estc = predict(val, mo["newton_A"], mo["coulomb"], mo["traction"], fr["guide"], mo["zero_A"],
                       (mo["cog_s"], mo["cog_c"]))
        ec = (estc - val["ref_N"])[m]
        nom = predict(val, R.NAMEPLATE_NA, .0792, .0417, 50.)
        e = (est - val["ref_N"])[m]; en = (nom - val["ref_N"])[m]
        # error at the 1 N level only (Hold/Track operating point)
        near = m & (np.abs(val["ref_N"] - 1.) < .15)
        rows.append(dict(device=a.index, rms_cal_N=float(np.sqrt(np.mean(e ** 2))),
                         rms_cal_cog_N=float(np.sqrt(np.mean(ec ** 2))),
                         p95_cal_N=float(np.percentile(abs(e), 95)),
                         rms_nameplate_N=float(np.sqrt(np.mean(en ** 2))),
                         at1N_rms_cal_N=float(np.sqrt(np.mean((est - val["ref_N"])[near] ** 2))) if near.any() else float("nan")))
        print(rows[-1], flush=True)
    c.save_csv(OUT / "sensorless.csv", rows)
    agg = {k: float(np.nanmedian([r[k] for r in rows])) for k in rows[0] if k != "device"}
    (OUT / "sensorless.json").write_text(json.dumps(agg, indent=1))
    print("median", agg)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 12)
