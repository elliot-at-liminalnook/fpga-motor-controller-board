"""Pool calib2 chunk outputs: retention with device-bootstrap CI, per-family, paired
difference, station seconds, picks. Usage: python3 -B -m revc.force.affordable.team.calib2.analyse PREFIX"""
from __future__ import annotations
import csv, glob, json, sys
import numpy as np
from .. import common as c

OUT = c.OUT / "calib2"
FAM = (1, 2, 3, 4, 5, 10)
LABOR_PER_S = 45 / 3600 * 9 / 8     # $/s per accepted hinge (econ: $45/h, 9 starts per 8)


def load(prefix):
    rows, info = [], []
    for f in sorted(glob.glob(str(OUT / f"rows_{prefix}*.csv"))):
        rows += list(csv.DictReader(open(f)))
    for f in sorted(glob.glob(str(OUT / f"info_{prefix}*.csv"))):
        info += list(csv.DictReader(open(f)))
    return rows, info


def table(rows, arm, idx):
    pos = {d: j for j, d in enumerate(idx)}
    s = {k: np.zeros(len(idx), int) for k in FAM}
    x = 0
    for r in rows:
        if r["arm"] == arm:
            s[int(r["family"])][pos[int(r["device"])]] = int(r["success"])
            x += bool(r["exception"])
    return s, x


def paired(ref, a, b, reps=2000, seed=1):
    g = np.random.default_rng(seed); n = len(ref[FAM[0]]); out = []
    for _ in range(reps):
        k = g.integers(0, n, n)
        r = {f: ref[f][k] for f in FAM}
        out.append(c.retention(r, {f: a[f][k] for f in FAM})[1] - c.retention(r, {f: b[f][k] for f in FAM})[1])
    return [float(v) for v in np.percentile(out, [2.5, 97.5])]


def main(prefix):
    rows, info = load(prefix)
    idx = sorted({int(r["device"]) for r in rows})
    ref, rx = table(rows, "reference", idx)
    arms = sorted({r["arm"] for r in rows} - {"reference"})
    res = dict(devices=len(idx), first=idx[0], last=idx[-1], reference_exceptions=rx,
               reference_unconditioned={k: int(ref[k].sum()) for k in FAM}, arms={})
    T = {}
    for a in arms:
        alt, ax = table(rows, a, idx); T[a] = alt
        fam, mean = c.retention(ref, alt)
        lo, hi = c.bootstrap(ref, alt, reps=2000, seed=1)
        res["arms"][a] = dict(mean=mean, ci95=[float(lo), float(hi)], exceptions=ax,
                              families={k: dict(kept=int((ref[k] & alt[k]).sum()), ref=int(ref[k].sum()),
                                                retained=v["retained"], unconditioned=int(alt[k].sum()))
                                        for k, v in fam.items()})
    if "sel" in T and "e" in T:
        d = c.retention(ref, T["sel"])[1] - c.retention(ref, T["e"])[1]
        res["sel_minus_e"] = dict(points=100 * d, ci95=[100 * v for v in paired(ref, T["sel"], T["e"])])
        og = {k: int(((ref[3] == 1) & (T["sel"][3] == a_) & (T["e"][3] == b_)).sum())
              for k, (a_, b_) in dict(gained=(1, 0), lost=(0, 1)).items()}
        res["one_gram_sel_vs_e"] = og
    if info and "sel_pick" in info[0]:
        picks = [r["sel_pick"] for r in info]
        st = np.array([float(r["station_gain_s"]) for r in info])
        ss = np.array([float(r["sel_station_s"]) for r in info])
        res["calibration"] = dict(
            picks={k: picks.count(k) for k in sorted(set(picks))},
            station_gain_s_mean=float(st.mean()), selftest_s_mean=float(ss.mean()), selftest_s_max=float(ss.max()),
            station_total_s_mean=float((st + ss).mean()),
            added_labor_usd_per_accepted=float(ss.mean() * LABOR_PER_S),
            bk_fallbacks=int(sum(int(r["bk_fallback"]) for r in info)),
            fallback_devices=[int(r["device"]) for r in info if r["bk_fallback"] == "1"])
    (OUT / f"pooled_{prefix}.json").write_text(json.dumps(res, indent=1, default=float))
    for a, v in res["arms"].items():
        print(f"{a:5s} {v['mean']:.3f} [{v['ci95'][0]:.3f},{v['ci95'][1]:.3f}] exc={v['exceptions']} " +
              " ".join(f"F{k}:{f['retained']:.2f}({f['kept']}/{f['ref']};u{f['unconditioned']})" for k, f in v["families"].items()))
    for k in ("sel_minus_e", "one_gram_sel_vs_e", "calibration", "reference_unconditioned"):
        if k in res:
            print(k, json.dumps(res[k], default=float))
    return res


if __name__ == "__main__":
    main(sys.argv[1])
