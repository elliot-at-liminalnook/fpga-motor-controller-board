"""Summarise the convergence CSV: success counts and metric drift versus base."""
import csv, sys
from collections import defaultdict
import numpy as np

METRICS = ("peak_N", "tail_worst_gf", "hold_peak_N", "relative_gf", "ripple_gf", "track_rms_N", "grip_worst_N", "winding_J",
           "energy_resid_rel")


def load(path):
    return list(csv.DictReader(open(path)))


def table(rows):
    base = {(r["motor"], r["device"], r["family"]): r for r in rows if r["variant"] == "base"}
    out = defaultdict(lambda: defaultdict(list))
    succ = defaultdict(int)
    flips = defaultdict(int)
    for r in rows:
        key = (r["motor"], r["variant"])
        succ[key] += int(r["success"])
        b = base[(r["motor"], r["device"], r["family"])]
        flips[key] += int(r["success"] != b["success"])
        for m in METRICS:
            if r.get(m) not in ("", None) and b.get(m) not in ("", None):
                x, y = float(r[m]), float(b[m])
                out[key][m].append(abs(x - y) if m == "energy_resid_rel" else abs(x - y))
    lines = ["| motor | variant | successes | flips vs base | max abs change: peak N | touch/fragile tail gf | hold peak N | one-gram relative gf | ripple gf | track rms N | max energy residual (rel) |",
             "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for key in sorted(succ):
        d = out[key]
        f = lambda m: ("%.3g" % max(d[m])) if d[m] else "-"
        res = max(float(r["energy_resid_rel"]) for r in rows if (r["motor"], r["variant"]) == key and r.get("energy_resid_rel"))
        lines.append(f"| {key[0]} | {key[1]} | {succ[key]} | {flips[key]} | {f('peak_N')} | {f('tail_worst_gf')} | {f('hold_peak_N')} | {f('relative_gf')} | {f('ripple_gf')} | {f('track_rms_N')} | {res:.2g} |")
    return "\n".join(lines)


if __name__ == "__main__":
    print(table(load(sys.argv[1])))
