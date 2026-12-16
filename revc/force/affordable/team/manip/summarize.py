"""Continuous object-level metrics per design from a merged cases.csv.

python3 -B -m revc.force.affordable.team.manip.summarize [tag]
"""
import csv, sys
import numpy as np
from .score import OUT


def main():
    tag = sys.argv[1] if len(sys.argv) > 1 else "dev96_final"
    rows = list(csv.DictReader(open(OUT / tag / "cases.csv")))
    out = []
    for v in sorted({r["variant"] for r in rows}):
        def col(f, k):
            x = np.array([float(r[k]) for r in rows if r["variant"] == v and r["family"] == f and r.get(k) not in ("", None)])
            return x[np.isfinite(x)]
        d = dict(variant=v)
        p6 = col("6", "peak_N"); d["F6_peak_N_p50"] = np.median(p6); d["F6_peak_N_max"] = p6.max()
        es = col("7", "event_slide_mm"); d["F7_event_slide_mm_p90"] = np.percentile(es, 90)
        d["F7_dropped"] = int((es > 2).sum())
        lat = col("8", "latency_ms"); pk = col("8", "peak_N")
        d["F8_latency_ms_p50"] = np.median(lat) if len(lat) else np.nan
        d["F8_latency_ms_p95"] = np.percentile(lat, 95) if len(lat) else np.nan
        d["F8_peak_N_p95"] = np.percentile(pk, 95) if len(pk) else np.nan
        im = col("9", "impact_delayed"); pr = col("9", "press_N")
        d["F9_delayed_impact_mm_s_p50"] = np.median(im)
        d["F9_press_N_p50"] = np.median(pr) if len(pr) else np.nan
        out.append({k: (round(float(x), 3) if not isinstance(x, str) else x) for k, x in d.items()})
    keys = list(out[0])
    with open(OUT / tag / "continuous.csv", "w") as fh:
        fh.write(",".join(keys) + "\n")
        for r in out: fh.write(",".join(str(r[k]) for k in keys) + "\n")
    for r in out: print(r)


if __name__ == "__main__":
    main()
