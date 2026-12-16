"""Supervisor false-alarm and cost screen (simulation): protect=1, no faults,
8 development devices x families 1-5,10. Also counts fixed-point saturations.
Usage: python3 -B -m revc.force.affordable.team.embedded.falsealarm [n]
"""
import json, sys
import numpy as np
from ..common import devices, cheap, reference, scorecard, retention, OUT
from .precision import escore
from . import elab


def main(n=8):
    cases = devices("development", n)
    ref, _ = scorecard(reference, cases)
    alt, rows = escore(lambda c: cheap(c, "gm28").modify(law=dict(protect=1)), cases)
    fam, mean = retention(ref, alt)
    alarms = 0
    for c in cases:
        for k in (1, 2, 4, 5, 10):
            y = elab.engine(cheap(c, "gm28").modify(law=dict(protect=1)), k)
            alarms += int(np.max(y.guard) > 0)
    sat = {}
    for fb in (24, 20, 16):
        elab.reset()
        elab.engine(cheap(cases[0], "gm28").modify(law=dict(precision=3, frac_bits=fb)), 4)
        cnt = elab.counts()
        sat[fb] = {ph: cnt[ph]["sat"] / max(1, cnt[ph]["call"]) for ph in cnt}
    out = dict(protect_mean_retention=mean, successes={k: v["alt_successes"] for k, v in fam.items()},
               runs_with_alarm=alarms, runs=5 * n, fixed_saturations_per_update=sat)
    print(json.dumps(out))
    (OUT / "embedded" / f"falsealarm_n{n}.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 8)
