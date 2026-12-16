"""How tight can the current-vs-force plausibility check be? (simulation)

Fault-free runs, 16 development devices, families 1,2,4,5,10. For each run,
the worst 30 ms-sustained |newton_A * iq_filtered - force_reading| (the
supervisor's statistic). The smallest threshold with no false alarm sets the
smallest sensor offset the check can catch.
Usage: python3 -B -m revc.force.affordable.team.embedded.agree [n]
"""
import json, sys
import numpy as np
from ..common import devices, cheap, OUT
from . import elab


def sustained_worst(y, nA, win=600):
    iq = np.asarray(y.q_adc, float); raw = np.asarray(y.sensed, float)
    f = np.empty_like(iq); acc = 0.
    for i, v in enumerate(iq):          # same 5 ms filter as Guard.current
        acc += 50e-6 / .005 * (v - acc); f[i] = acc
    d = np.abs(nA * f - raw)
    # minimum over a sliding 30 ms window, then maximum: what a 30 ms persistence test sees
    from numpy.lib.stride_tricks import sliding_window_view
    return float(np.max(np.min(sliding_window_view(d, win), axis=1)))


def main(n=16):
    rows = []
    for c in devices("development", n):
        q = cheap(c, "gm28")
        for k in (1, 2, 4, 5, 10):
            y = elab.engine(q.modify(law=dict(protect=1, agree_N=1e3)), k)
            rows.append(dict(device=c.index, family=k, worst_N=sustained_worst(y, q.law["newton_A"])))
    w = np.array([r["worst_N"] for r in rows])
    out = dict(max_N=float(w.max()), p95_N=float(np.percentile(w, 95)), median_N=float(np.median(w)),
               by_family={k: float(max(r["worst_N"] for r in rows if r["family"] == k)) for k in (1, 2, 4, 5, 10)})
    print(json.dumps(out))
    (OUT / "embedded" / f"agree_n{n}.json").write_text(json.dumps(dict(summary=out, rows=rows), indent=1))


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 16)
