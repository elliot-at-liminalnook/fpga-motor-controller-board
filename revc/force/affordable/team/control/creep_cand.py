"""Creep term on the adversary's assembled best candidate (read-only imports):
N20 10:1 + 10:1 capstan + MT6701 motor encoder, dither 3 N, rigid gear stick,
Phidgets-3132-like cell (hysteresis +-0.195 gf, gain +0.5 %), free-air tare.
usage: creep_cand N START POP FAMILIES KIS TAG [rigid=1]"""
import sys, time, csv
from .. import common
from ..adversary import attack as A
from . import scan, bench
n, start, pop = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
fams = tuple(int(x) for x in sys.argv[4].split(",")); kis = [float(x) for x in sys.argv[5].split(",")]
tag = sys.argv[6]; rigid = (sys.argv[7] != "0") if len(sys.argv) > 7 else True
extra = eval(sys.argv[8]) if len(sys.argv) > 8 else {}
ref = set()
for fn in bench.OUT.glob(f"ref_[0-9]*.csv" if pop == 'development' else f"ref_{pop}_*.csv"):
    for r in csv.DictReader(open(fn)):
        if int(float(r["success"])): ref.add((int(r["device"]), int(r["family"])))
cases = common.devices(pop, n, start)
rows = []; t0 = time.time()
for ki in kis:
    def make(d):
        q = A.ASSEMBLED["n20cap_rigid" if rigid else "n20cap"](d).modify(rig=A.SENSOR["phidgets3132"] | extra.get("rig", {}))
        q = q.modify(law=dict(tare=A.free_air_tare(q)))
        w = dict(extra.get("world", {}))
        for kk, v in extra.get("world_scale", {}).items():
            w[kk] = q.world[kk] * v
        q = bench.wrap(q).modify(world=w)
        if extra.get("law_scale"):   # re-identified constants (scaled like the plant)
            q = q.modify(law={kk: q.law[kk] * v for kk, v in extra["law_scale"].items()})
        return q.modify(law=dict(creep_ki=ki, creep_max=.001) | extra.get("law", {}))
    r = scan.card(make, cases, families=fams, label=f"cand:creep{ki}")
    for x in r: x.update(creep_ki=ki)
    rows += r
    ret = {k: "%d/%d" % (sum(1 for x in r if x["family"] == k and x["success"] and (x["device"], k) in ref),
                         sum(1 for x in r if x["family"] == k and (x["device"], k) in ref)) for k in fams}
    errs = sum(1 for x in r if x.get("error"))
    print(ki, scan.summary(r), "ret", ret, "errors", errs, f"{time.time()-t0:.0f}s", flush=True)
common.save_csv(bench.OUT / f"{tag}.csv", rows)
