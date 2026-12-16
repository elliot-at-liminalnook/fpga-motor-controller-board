"""Summarize evalx CSVs: per-arm retention, One gram, hazards, guard trips.

Usage: python3 -B -m revc.force.affordable.team.embed2.summarize TAG POP
Reads revc/out/affordable/team/embed2/runs/<TAG>_<POP>_*.csv, writes
summary_<TAG>_<POP>.json. Retention uses team/common.retention (protocol rule:
fraction of reference successes the arm also completes, mean of six families).
"""
from __future__ import annotations
import csv, glob, json, sys
from collections import defaultdict
import numpy as np
from .. import common as c
from . import bench as B

PEAK_LIMIT = {1: 2 * 0.00980665, 2: .15, 5: 4.4}   # PROTOCOL / jobs.grade limits


def load(tag, pop):
    rows = []
    for p in sorted(glob.glob(str(B.OUT / "runs" / f"{tag}_{pop}_*.csv"))):
        rows += list(csv.DictReader(open(p)))
    return rows


def summarize(rows):
    by = defaultdict(dict)       # arm -> (device, family) -> row
    for r in rows:
        by[r["arm"]][(int(r["device"]), int(r["family"]))] = r
    keys = sorted(by["reference"])
    devs = sorted({d for d, _ in keys})
    fams = sorted({k for _, k in keys})

    def vec(arm, k):
        return np.array([int(by[arm][(d, k)]["success"]) for d in devs])

    ref = {k: vec("reference", k) for k in fams}
    out = dict(devices=len(devs), arms={})
    for arm in by:
        if arm == "reference":
            continue
        alt = {k: vec(arm, k) for k in fams}
        fam, mean = c.retention(ref, alt)
        rr = list(by[arm].values())
        peaks = defaultdict(float)
        haz = 0
        for (d, k), r in by[arm].items():
            if r["peak_N"] not in ("", None):
                pk = float(r["peak_N"])
                peaks[k] = max(peaks[k], pk)
                if k in PEAK_LIMIT and pk >= PEAK_LIMIT[k]:
                    rp = by["reference"][(d, k)]["peak_N"]
                    if rp == "" or float(rp) < PEAK_LIMIT[k]:
                        haz += 1
        same_as_off = None
        if "off" in by:
            same_as_off = sum(int(by[arm][x]["success"]) == int(by["off"][x]["success"]) for x in keys) / len(keys)
        out["arms"][arm] = dict(
            retention=mean, one_gram=f"{fam[3]['alt_successes']} alt / {fam[3]['ref_successes']} ref, kept {fam[3]['retained']:.3f}",
            successes={k: int(alt[k].sum()) for k in fams},
            exceptions=sum(1 for r in rr if r["exception"]),
            guard_trips=sum(1 for r in rr if r["rx_off"] in ("1",)),
            nonfinite=sum(1 for r in rr if r["nonfinite"] in ("1",)),
            ff_max_mm_s=max([float(r["ff_max_mm_s"]) for r in rr if r["ff_max_mm_s"] not in ("",)] or [0.]),
            peak_max_N={k: round(v, 4) for k, v in peaks.items()},
            new_peak_hazards=haz, success_rows_equal_to_off=same_as_off,
            dither_on_mean={k: round(float(np.mean([float(by[arm][(d, k)]["dither_on"]) for d in devs
                                                    if by[arm][(d, k)]["dither_on"] != ""] or [np.nan])), 3) for k in fams},
            dither_W_mean={k: round(float(np.mean([float(by[arm][(d, k)]["dither_W"]) for d in devs
                                                   if by[arm][(d, k)]["dither_W"] != ""] or [np.nan])), 4) for k in fams})
    out["reference_successes"] = {k: int(ref[k].sum()) for k in fams}
    return out


if __name__ == "__main__":
    tag, pop = sys.argv[1], sys.argv[2]
    s = summarize(load(tag, pop))
    (B.OUT / f"summary_{tag}_{pop}.json").write_text(json.dumps(s, indent=1))
    print("devices", s["devices"], "reference", s["reference_successes"])
    for a, v in s["arms"].items():
        print(f"{a:18s} ret {v['retention']:.3f} OG {v['one_gram']:28s} succ {v['successes']} exc {v['exceptions']} "
              f"trips {v['guard_trips']} ffmax {v['ff_max_mm_s']:.2f} haz {v['new_peak_hazards']} "
              f"=off {v['success_rows_equal_to_off'] and round(v['success_rows_equal_to_off'],3)} peaks {v['peak_max_N']}")
