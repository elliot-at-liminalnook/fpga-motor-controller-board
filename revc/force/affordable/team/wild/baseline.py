"""Baseline: reference vs cheapest brushed motor with and without dither.

Light job. Usage: team/run python3 -B -m revc.force.affordable.team.wild.baseline N
"""
import sys, time, json
from ..common import devices, reference, cheap, scorecard, retention, save_csv, OUT

def main(n=8, motor="micro"):
    cases = devices("development", n)
    t = time.time()
    res = {}
    for name, make in (("reference", reference),
                       (motor, lambda c: cheap(c, motor)),
                       (motor + "_dither", lambda c: cheap(c, motor, True))):
        sc, rows = scorecard(make, cases)
        res[name] = sc
        save_csv(OUT / "wild" / f"baseline_{name}.csv", rows)
        print(name, {k: sum(v) for k, v in sc.items()}, round(time.time() - t, 1), flush=True)
    for name in res:
        if name != "reference":
            fam, mean = retention(res["reference"], res[name])
            print(name, round(mean, 3), {k: (v["ref_successes"], v["alt_successes"], round(v["retained"], 2)) for k, v in fam.items()})
    (OUT / "wild" / "baseline.json").write_text(json.dumps(res))

if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 8, sys.argv[2] if len(sys.argv) > 2 else "micro")
