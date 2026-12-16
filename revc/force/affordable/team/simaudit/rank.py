"""Sensitivity table from the independent-model sweep CSVs (touch, hold, gram per motor)."""
import csv, sys
import numpy as np
from .. import common as C

OUT = C.OUT / "simaudit"


def load(motor, fam, dt=250):
    return list(csv.DictReader(open(OUT / f"sweep_{motor}_{fam}_{dt}.csv")))


def table(motors=("micro", "gm28")):
    data = {(m, f): load(m, f) for m in motors for f in ("touch", "hold", "gram", "track")}
    cases = list(dict.fromkeys(r["case"] for r in data[(motors[0], "touch")]))
    head = "| case | " + " | ".join(f"{m} touch | {m} hold | {m} one-gram | {m} track | {m} median one-gram rel gf" for m in motors) + " |"
    lines = [head, "|---|" + "---:|" * (5 * len(motors))]
    score = {}
    for c in cases:
        cells = []
        for m in motors:
            t = [r for r in data[(m, "touch")] if r["case"] == c]
            h = [r for r in data[(m, "hold")] if r["case"] == c]
            g = [r for r in data[(m, "gram")] if r["case"] == c]
            k = [r for r in data[(m, "track")] if r["case"] == c]
            ok = lambda rows, f: int(sum(float(r[f + "_ok"]) for r in rows))
            rel = float(np.median([float(r["gram_relative_gf"]) for r in g]))
            cells += [str(ok(t, "touch")), str(ok(h, "hold")), str(ok(g, "gram")), str(ok(k, "track")), f"{rel:.2f}"]
            score.setdefault(c, 0)
            score[c] += ok(t, "touch") + ok(h, "hold") + ok(g, "gram") + ok(k, "track")
        lines.append(f"| {c} | " + " | ".join(cells) + " |")
    return "\n".join(lines), score


if __name__ == "__main__":
    t, s = table()
    print(t)
    base = s["base"]
    print("\nchange in total passes vs base:")
    for c, v in sorted(s.items(), key=lambda kv: kv[1] - base):
        print(f"{v-base:+d} {c}")
