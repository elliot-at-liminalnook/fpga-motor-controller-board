"""Unexpected contact: object gaps outside the protocol's 0.21-1.70 mm range.

Touch (1) and Fragile (2) on reference vs cheap gm28, gap replaced on the
same development devices. Run:
  python3 -B -m revc.force.affordable.team.adversary.surprise
"""
import json
from dataclasses import replace
from .. import common as c
from .attack import OUT

GAPS_MM = (0.02, 0.1, 1.7, 2.5, 3.5)


def main(n=8):
    rows = []
    for g in GAPS_MM:
        tally = {}
        for d in c.devices("development", n):
            dd = replace(d, gap=g * 1e-3)
            for name, make in (("reference", c.reference), ("cheap", c.cheap)):
                for k in (1, 2):
                    r = c.family(make(dd), k)
                    rows.append(dict(gap_mm=g, device=d.index, design=name, family=k,
                                     success=r["success"], peak_N=round(r["peak_N"], 4),
                                     tail_gf=round(r["tail_worst_gf"], 3)))
                    tally[name, k] = tally.get((name, k), 0) + r["success"]
        print(json.dumps(dict(gap_mm=g, **{f"{a}_{k}": v for (a, k), v in tally.items()})))
    c.save_csv(OUT / "surprise_gap.csv", rows)


if __name__ == "__main__":
    main()
