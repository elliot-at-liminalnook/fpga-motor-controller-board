"""Score frozen candidates against the reference on an unseen population.

The final population seed is derived from the git commit that froze the
candidates, so it cannot have been tuned on before that commit existed.
Device pairs: devices 2i and 2i+1 form pair i. Single-finger families are
graded per device; the bootstrap resamples whole pairs (PROTOCOL.md).

Usage (heavy; through the queue):
  revc/force/affordable/team/q python3 -B -m revc.force.affordable.team.final.evaluate \
      --freeze <commit> --pairs 128 --candidate module:function [...]
A candidate is a function case -> Profile on the frozen bench.
"""
from __future__ import annotations
import argparse, hashlib, importlib, json, subprocess
import numpy as np
from .. import common as c
from ... import jobs as j


def seed_from(commit):
    out = subprocess.check_output(["git", "rev-parse", commit], text=True).strip()
    h = int(hashlib.sha256(("final-" + out).encode()).hexdigest(), 16)
    s = 1 + h % (2**30 - 2)
    for v in j.POP.values():
        if s == v:
            raise SystemExit("final seed collides with a working population")
    return out, s


def load(spec):
    mod, fn = spec.split(":")
    return getattr(importlib.import_module(mod), fn)


def hazards(rows):
    return dict(trips=sum(1 for r in rows if r.get("trip") == 1),
                errors=sum(1 for r in rows if r.get("success") == 0 and r.get("peak_N") == ""))


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("--freeze", required=True)
    a.add_argument("--pairs", type=int, default=128)
    a.add_argument("--candidate", action="append", default=[])
    a.add_argument("--families", default="1,2,3,4,5,10")
    x = a.parse_args()
    fams = tuple(int(k) for k in x.families.split(","))
    commit, seed = seed_from(x.freeze)
    cases = [j.sample(seed, i) for i in range(2 * x.pairs)]
    ref, rows = c.scorecard(c.reference, cases, fams)
    report = dict(commit=commit, seed=seed, pairs=x.pairs, families=fams,
                  reference={k: int(sum(v)) for k, v in ref.items()}, candidates={})
    c.save_csv(c.OUT / "final" / "reference.csv", rows)
    pair = lambda d: {k: np.asarray(v).reshape(-1, 2) for k, v in d.items()}
    for spec in x.candidate:
        alt, arows = c.scorecard(load(spec), cases, fams)
        c.save_csv(c.OUT / "final" / (spec.replace(":", "_") + ".csv"), arows)
        fam, mean = c.retention(ref, alt)
        # Bootstrap over pairs: flatten each resampled pair back to devices.
        rp, ap = pair(ref), pair(alt)
        rng = np.random.default_rng(7)
        boots = []
        for _ in range(2000):
            ix = rng.integers(0, x.pairs, x.pairs)
            _, m = c.retention({k: rp[k][ix].ravel() for k in rp}, {k: ap[k][ix].ravel() for k in ap})
            boots.append(m)
        lo, hi = np.nanpercentile(boots, [2.5, 97.5])
        report["candidates"][spec] = dict(mean=mean, ci95=[float(lo), float(hi)], families=fam,
            hazards=hazards(arows), meets=bool(mean >= .9 and lo >= .9 and
            all(v["retained"] >= .75 and v["supported"] for v in fam.values())))
    (c.OUT / "final").mkdir(parents=True, exist_ok=True)
    (c.OUT / "final" / "report.json").write_text(json.dumps(report, indent=1, default=float))
    print(json.dumps(report, indent=1, default=float))


if __name__ == "__main__":
    main()
