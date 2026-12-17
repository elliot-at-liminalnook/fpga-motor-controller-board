"""Merge indep2 chunk outputs and print paired summaries (light; reads JSON only).

python3 -B -m revc.force.affordable.team.indep2.tabulate
Writes revc/out/affordable/team/indep2/summary.json
"""
import glob, json, os
from collections import defaultdict
from math import comb
from .study import OUT


def sign_p(gains, losses):
    """Two-sided exact sign test on discordant pairs."""
    n = gains + losses
    if n == 0:
        return 1.
    k = min(gains, losses)
    return min(1., 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n)


def load(job):
    """All rows of a job (chunks merged), keyed by sub-condition ('' if none)."""
    out = defaultdict(list)
    for f in sorted(glob.glob(str(OUT / f"{job}*.json"))):
        base = os.path.basename(f)[:-5]
        if not (base == job or base.startswith(job + "_part") or base.startswith(job + "_slip")):
            continue
        r = json.load(open(f))["rows"]
        if isinstance(r, dict):
            for k, v in r.items():
                out[k] += v
        else:
            out[""] += r
    return out


def paired(rows, fam="gram_ok", base_arm="none", laws=None):
    arms = list(dict.fromkeys(r["arm"] for r in rows))
    res = {}
    for law in (laws or sorted(set(r["law"] for r in rows))) + ["relaxing", "all"]:
        def sel(a):
            return [r for r in rows if r["arm"] == a and fam in r and
                    (law == "all" or (law == "relaxing" and r["law"] != "none") or r["law"] == law)]
        base = {r["k"]: r[fam] for r in sel(base_arm)}
        d = {}
        for a in arms:
            rs = sel(a)
            if not rs:
                continue
            g = sum(1 for r in rs if r[fam] and not base[r["k"]])
            l = sum(1 for r in rs if base[r["k"]] and not r[fam])
            d[a] = dict(passed=sum(r[fam] for r in rs), n=len(rs), gains=g, losses=l, p=round(sign_p(g, l), 4))
        res[law] = d
    return res


def fmt(d):
    return {law: {a: f"{v['passed']}/{v['n']} (+{v['gains']} -{v['losses']}, p={v['p']})" for a, v in arms.items()}
            for law, arms in d.items()}


JOBS = ["dev_n20", "dev_gm28", "main_n20", "main_gm28", "wear_n20", "hinge_n20", "wear_gm28",
        "wrongsign_n20", "wrongsign_gm28", "stiff_n20", "stiff_gm28", "slip_n20", "slip_gm28",
        "timingdev_n20", "timing_n20", "timing_gm28", "mild_n20", "mild_gm28",
        "guarddev_n20", "guard_n20", "guard_gm28", "guardmain_n20", "guardmain_gm28",
        "guardmild_n20", "guardmild_gm28", "guardstiff_n20"]


def main():
    summary = {}
    for job in JOBS:
        for sub, rows in load(job).items():
            if not rows:
                continue
            key = job + (f"[{sub}]" if sub else "")
            summary[key] = dict(gram=fmt(paired(rows)))
            if any("hold_ok" in r for r in rows):
                summary[key]["hold"] = fmt(paired(rows, "hold_ok"))["all"]
    (OUT / "summary.json").write_text(json.dumps(summary, indent=1))
    for k, v in summary.items():
        print(k)
        for law, arms in v["gram"].items():
            print(f"   {law:9s}", "  ".join(f"{a}: {s}" for a, s in arms.items()))
        if "hold" in v:
            print("   hold     ", "  ".join(f"{a}: {s}" for a, s in v["hold"].items()))


if __name__ == "__main__":
    main()
