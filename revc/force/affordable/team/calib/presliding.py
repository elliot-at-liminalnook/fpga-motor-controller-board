"""Can the station identify gear presliding compliance? (re simaudit 16:51/16:55)

Free air. Current loop below breakaway: 0 -> +A -> 0 -> -A -> 0 -> +A -> 0 with
A = 0.8 x (breakaway current from identify.breakaway, own sensors). The
displacement between the +A and -A turning points is read two ways:
  own   the unit's own encoder (geared motors: ~16-17 um per count at the tip)
  fine  a station displacement sensor at the output, 0.1 um steps (assumed
        instrument, not priced)
Estimator: presliding COMPLIANCE, the slope dx/dF on the rising leg after the
-A reversal (force 0.4A..A), which needs no friction value. Hand: there only
the main element is elastic, so dx/dF = pre/(0.83*dry). A = 0.6 x breakaway
estimate keeps the loop below gross sliding even when breakaway reads 30 % high.
Older hand note (p2p at A = 0.8 dry) kept: Maxwell-slip elements (bench/tendon.hpp, Boegli et al. shape): the three
small elements yield within 0.063*pre and carry 0.17*dry; the main element
(0.83*dry cap, stiffness 0.83*dry/pre) takes the rest of a 1.6*dry reversal:
p2p = (1.6 - 2*0.17)/0.83 * pre = 1.52 * pre.
Run: revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.calib.presliding [n]
"""
from __future__ import annotations
import json, sys
import numpy as np
from .. import common as c
from ... import prototype as p, lab
from .... import finger
from ...jobs import HZ
from . import station as S, identify as I

OUT = c.OUT / "calib"
HAND = (1.6 - 2 * .17) / .83
PRES = (.5e-6, 2e-6, 5e-6, 20e-6, 50e-6)


def loop(q, A, leg_s=.3, rng=None):
    n = int(leg_s * HZ); up = np.linspace(0, A, n)
    cur = np.r_[up, up[::-1], -up, -up[::-1], up, up[::-1]]
    u = finger.schedule(len(cur) / HZ, surface=.05)
    u[:, list(finger.INPUT).index("current")] = cur
    y = lab.run(q.modify(law=S.INERT), u)
    k = len(cur) // 6
    fine = np.round(y.x / 1e-7) * 1e-7
    # compliance slope on the rising leg after the -A reversal, force 0.4A..A
    seg = slice(4 * k + int(.4 * k), 5 * k)
    slope = np.polyfit(cur[seg], fine[seg], 1)[0]
    own = np.polyfit(cur[seg], y.encoder[seg], 1)[0]
    return dict(own=float(y.encoder[k] - y.encoder[3 * k]), fine=float(fine[k] - fine[3 * k]),
                slope_m_per_A=float(slope), own_slope_m_per_A=float(own), seconds=len(cur) / HZ)


def main(n=4):
    rows = []
    for name in ("hpcb", "micro"):
        for a in c.devices("development", n):
            q = p.configuration(a, name)
            na = q.law["newton_A"]
            step = q.rig["resolution"] * q.world["ratio"] * q.law["mpr"]
            for pre in PRES:
                qq = q.modify(world=dict(pre=pre, hard_share=0.))
                b = I.breakaway(S.breakaway(qq, peak_A=3 * q.law["coulomb"] / na), na,
                                counts=max(3, int(100e-6 / step) + 1), step=step)
                r = loop(qq, .6 * b["static_N"] / na)
                dry = q.world["dry"]
                comp_true = pre / (.83 * dry)              # m/N, main Maxwell element
                comp_est = r["slope_m_per_A"] / na
                rows.append(dict(motor=name, device=a.index, pre_um=pre * 1e6, own_count_um=step * 1e6,
                                 breakaway_N=b["static_N"], own_p2p_um=r["own"] * 1e6,
                                 fine_p2p_um=r["fine"] * 1e6, pre_est_um=r["fine"] / HAND * 1e6,
                                 amp_over_dry=.6 * b["static_N"] / dry,
                                 compliance_true_um_N=comp_true * 1e6, compliance_est_um_N=comp_est * 1e6,
                                 compliance_own_um_N=r["own_slope_m_per_A"] / na * 1e6,
                                 comp_ratio=comp_est / comp_true,
                                 seconds=r["seconds"] + 1.6))
                print(rows[-1], flush=True)
    c.save_csv(OUT / "presliding.csv", rows)
    e = np.array([r["comp_ratio"] for r in rows])
    res = dict(compliance_ratio_median=float(np.median(e)), lo=float(e.min()), hi=float(e.max()),
               own_encoder_sees_under_count=int(sum(abs(r["own_p2p_um"]) < r["own_count_um"] for r in rows
                                                     if r["pre_um"] < 10)))
    (OUT / "presliding.json").write_text(json.dumps(res, indent=1))
    print(res)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 4)
