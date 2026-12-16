"""Cogging map from the station stop ramp (gm28). Kept as a PARTIAL FAILURE.

identify.cogging fits wave*sin(84*theta + wave_phase) in absolute encoder
angle. Truth (scoring only): rig harmonic and cog_phase, shifted by the
encoder's own distortion averaged over the swept angles. Residual fraction =
|identified phasor - true phasor| / true amplitude = share of cogging a
feedforward with this map would leave.
Run: revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.calib.cogmap [n]
"""
from __future__ import annotations
import json, sys
import numpy as np
from .. import common as c
from . import truth as T, station as S, identify as I

OUT = c.OUT / "calib"


def main(n=8):
    rows = []
    for a in c.devices("development", n):
        q = T.plant(a, T.draw(a))
        w = q.device.world | q.world
        for rs in (.5, 1., 2.):
            r = S.stop_ramp(q, ramp_s=rs, rng=np.random.default_rng(a.index))
            g = I.cogging(r)
            th = r["angle"]
            dist = np.deg2rad(w["angle_bias"] + w["shape_deg"] * np.sin(th) + w.get("third_deg", 0) * np.sin(3 * th))
            ph = float(np.angle(np.mean(np.exp(1j * (q.rig["cog_phase"] - 84 * dist)))))
            amp = q.rig["harmonic"]
            resid = abs(g["wave"] * np.exp(1j * g["wave_phase"]) - amp * np.exp(1j * ph)) / amp
            rows.append(dict(device=a.index, ramp_s=rs, wave=g["wave"], true=amp, phase=g["wave_phase"],
                             true_phase=ph, residual=resid, span_rad=g["span_rad"]))
    c.save_csv(OUT / "cogmap.csv", rows)
    res = {str(rs): dict(amp_ratio_median=float(np.median([r["wave"] / r["true"] for r in rows if r["ramp_s"] == rs])),
                         residual_median=float(np.median([r["residual"] for r in rows if r["ramp_s"] == rs])))
           for rs in (.5, 1., 2.)}
    (OUT / "cogmap.json").write_text(json.dumps(res, indent=1))
    print(res)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 8)
