"""Paired differences and loss attribution for summary_0_96*.json (light)."""
import csv, sys, numpy as np
from .. import common as c
from . import arms as A
OUT = A.OUT
tag = sys.argv[1] if len(sys.argv) > 1 else "0_96"
rows = list(csv.DictReader(open(OUT / f"rows_{tag}.csv")))
info = {int(r["device"]): r for r in csv.DictReader(open(OUT / f"calib_{tag}.csv"))}
idx = sorted({int(r["device"]) for r in rows})
def tab(arm):
    s = {k: np.zeros(len(idx), int) for k in A.FAMILIES}
    for r in rows:
        if r["arm"] == arm:
            s[int(r["family"])][idx.index(int(r["device"]))] = int(r["success"])
    return s
ref = tab("reference"); T = {a: tab(a) for a in A.ARMS}
def mean_ix(alt, ix):
    return c.retention({k: ref[k][ix] for k in ref}, {k: alt[k][ix] for k in alt})[1]
rng = np.random.default_rng(3); n = len(idx)
for a, b in (("unit_oracle", "oracle"), ("gain_bk", "unit_oracle"), ("gain_bk", "oracle"), ("gain", "oracle"), ("gain_bk", "gain"), ("gain_bk", "gain_bk3"), ("tare", "oracle")):
    d0 = mean_ix(T[a], np.arange(n)) - mean_ix(T[b], np.arange(n))
    ds = []
    for _ in range(2000):
        ix = rng.integers(0, n, n); ds.append(mean_ix(T[a], ix) - mean_ix(T[b], ix))
    print(f"{a} - {b}: {100*d0:+.1f} pts, paired 95% CI [{100*np.percentile(ds,2.5):+.1f}, {100*np.percentile(ds,97.5):+.1f}]")
for arm in ("gain", "gain_bk", "unit_oracle"):
    for k in A.FAMILIES:
        lost = [idx[j] for j in range(n) if ref[k][j] and not T[arm][k][j]]
        lost_or = [idx[j] for j in range(n) if ref[k][j] and not T["oracle"][k][j]]
        if lost:
            print(arm, "F", k, "lost", lost, "| oracle lost", lost_or)
print("device  beta  dry_N  per_load  kt  bk_ratio_ctrl  fallback  dither_N  band_true band_id")
for d in sorted(info):
    r = info[d]
    if int(r["bk_fallback"]) or any(ref[k][idx.index(d)] and not T["gain_bk"][k][idx.index(d)] for k in A.FAMILIES):
        print(d, *(round(float(r[x]), 3) for x in ("beta", "dry", "per_load", "kt_ratio", "bk_ratio_ctrl", "bk_fallback", "dither_N", "band_true", "band_id")))
