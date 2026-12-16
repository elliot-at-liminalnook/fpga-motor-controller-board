"""Outer-rate screen with the velocity filter rescaled to keep its time constant
(simulation, frozen bench). Hypothesis from hand calculation (EMBEDDED.md 4):
the 1-2 kHz collapse is phase lag of the per-update EMA velocity filter
(alpha fixed per update -> time constant grows as the rate falls).
Usage: python3 -B -m revc.force.affordable.team.embedded.rescale [n]
"""
import json, sys
from ..common import devices, cheap, reference, scorecard, retention, save_csv, OUT
from .hand import alpha_for

DIR = OUT / "embedded"


def main(n=8):
    cases = devices("development", n)
    ref, _ = scorecard(reference, cases)
    out, rows = {}, []
    for k in (10, 20, 40):
        def mk(c, k=k):
            q = cheap(c, "gm28")
            return q.modify(law=dict(outer=k, alpha=alpha_for(q.law["alpha"], 5, k)))
        alt, r = scorecard(mk, cases)
        fam, mean = retention(ref, alt)
        out[k] = dict(outer_hz=20000 / k, mean_retention=mean,
                      successes={f: v["alt_successes"] for f, v in fam.items()})
        print(k, json.dumps(out[k]), flush=True)
        rows += [dict(outer=k, **x) for x in r]
    save_csv(DIR / f"rescale_n{n}.csv", rows)
    (DIR / f"rescale_n{n}.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 8)
