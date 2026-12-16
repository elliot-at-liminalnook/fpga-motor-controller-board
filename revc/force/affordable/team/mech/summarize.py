"""Bootstrap 95% intervals (whole devices) for every mech sweep row file.

Reads revc/out/affordable/team/mech/*_rows.csv (development, n16) and the
matching reference card. Writes summary_ci.csv. Light job.
Run: revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.mech.summarize
"""
import csv, json
from collections import defaultdict
from .. import common as c
from .sweep import OUT


def main():
    ref = {int(k): v for k, v in json.loads((OUT / "reference_dev16.json").read_text()).items()}
    out = []
    for path in sorted(OUT.glob("*_gm28_n16_rows.csv")) + sorted(OUT.glob("*_micro_n16_rows.csv")):
        rows = list(csv.DictReader(open(path)))
        by = defaultdict(lambda: {k: [None] * 16 for k in c.FAMILIES})
        devs = sorted({int(r["device"]) for r in rows})
        pos = {d: i for i, d in enumerate(devs)}
        for r in rows:
            by[r["variant"]][int(r["family"])][pos[int(r["device"])]] = int(r["success"])
        for var, alt in by.items():
            fam, mean = c.retention(ref, alt)
            lo, hi = c.bootstrap(ref, alt, reps=1000)
            out.append(dict(file=path.name.replace("_rows.csv", ""), variant=var, retention=round(mean, 3),
                            lo=round(float(lo), 3), hi=round(float(hi), 3),
                            min_family=round(min(v["retained"] for v in fam.values() if v["ref_successes"]), 3)))
    c.save_csv(OUT / "summary_ci.csv", out)
    for r in out:
        print(r)


if __name__ == "__main__":
    main()
