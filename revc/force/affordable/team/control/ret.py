"""Retention of a result csv against the reference csvs (ref_0_32_*, ref_32_32_*)."""
import csv, sys, collections
from . import bench


def refset():
    ok = {}
    for f in ("ref_0_32_1-2-3-4-5-10.csv", "ref_32_32_1-2-3-4-5-10.csv"):
        for r in csv.DictReader(open(bench.OUT / f)):
            ok[int(r["device"]), int(r["family"])] = int(float(r["success"]))
    return ok


def table(path, key="label"):
    ref = refset()
    res = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0, 0]))
    for r in csv.DictReader(open(path)):
        d, k = int(float(r["device"])), int(float(r["family"]))
        s = int(float(r["success"]))
        e = res[r[key]][k]
        e[0] += ref[d, k] and s; e[1] += ref[d, k]; e[2] += s; e[3] += 1
    out = {}
    for lab, fam in res.items():
        out[lab] = {k: f"ret {v[0]}/{v[1]} abs {v[2]}/{v[3]}" for k, v in sorted(fam.items())}
    return out


if __name__ == "__main__":
    for lab, v in table(bench.OUT / sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "label").items():
        print(lab, v)
