"""Tabulate attack2 results (reads cached CSVs only; no simulation).

Run: PYTHONPATH=. revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.attack2.analyze
Writes revc/out/affordable/team/attack2/table.md and summary_all.json.
"""
from __future__ import annotations
import json
from . import attack as A

FAM = A.FAMILIES
SHORT = {1: "Touch", 2: "Fragile", 3: "1 gram", 4: "Hold", 5: "Squeeze", 10: "Track"}


def main():
    ref = A.read(A.OUT / f"ref_{A.START}_{A.N}.csv")
    res = {}
    for name, S in A.sets().items():
        for lbl in S:
            p = A.OUT / f"{lbl}_{A.START}_{A.N}.csv"
            if p.is_file():
                cache = A.OUT / f"sum_{lbl}.json"
                if cache.is_file() and cache.stat().st_mtime > p.stat().st_mtime:
                    res[lbl] = json.loads(cache.read_text())
                else:
                    res[lbl] = A.summary(ref, A.read(p), lbl)
                    cache.write_text(json.dumps(res[lbl], default=str))
    base = res.get("baseline")
    lines = ["| Impairment | Mean retention [95% CI] | Verdict | " +
             " | ".join(SHORT[k] for k in FAM) + " | Family that drops most | Trips/exc/new hazards |",
             "|---" * (len(FAM) + 5) + "|"]
    for lbl, d in res.items():
        f = d["families"]
        drop = {k: (base["families"][str(k)]["alt_successes"] - f[str(k)]["alt_successes"]) if base else 0
                for k in FAM}
        worst = max(drop, key=drop.get)
        first = f"{SHORT[worst]} (-{drop[worst]})" if drop[worst] > 0 else "none"
        cells = [f"{f[str(k)]['retained']*100:.0f}% ({f[str(k)]['alt_successes']}/{f[str(k)]['ref_successes']})"
                 for k in FAM]
        lines.append(f"| {lbl} | {d['mean']*100:.1f}% [{d['ci95'][0]*100:.1f}, {d['ci95'][1]*100:.1f}] | "
                     f"{d['verdict'].split(' ')[0]} | " + " | ".join(cells) +
                     f" | {first} | {d['trips']}/{d['exceptions']}/{d['new_peak_hazards']} |")
        d["drop_vs_baseline"] = {SHORT[k]: v for k, v in drop.items()}
    txt = "\n".join(lines)
    (A.OUT / "table.md").write_text(txt + "\n")
    (A.OUT / "summary_all.json").write_text(json.dumps(res, indent=1, default=str))
    print(txt)


if __name__ == "__main__":
    main()
