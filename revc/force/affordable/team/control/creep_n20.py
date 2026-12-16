"""Type-2 creep term on the motors investigator's leading geared drive
(N20 10:1 + 10:1 capstan + MT6701 motor encoder, dither 3 N; team/motors/drives.py,
read-only import). Family list and creep gains on the command line."""
import sys, time, csv
from .. import common
from ..motors import drives as D
from ..motors.candidates import dith
from . import scan, bench
n, start, pop = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
fams = tuple(int(x) for x in sys.argv[4].split(",")); kis = [float(x) for x in sys.argv[5].split(",")]
tag = sys.argv[6]; cmax = float(sys.argv[7]) if len(sys.argv) > 7 else .001
extra = eval(sys.argv[8]) if len(sys.argv) > 8 else {}
ref = set()
for fn in bench.OUT.glob(f"ref_[0-9]*.csv" if pop == 'development' else f"ref_{pop}_*.csv"):
    for r in csv.DictReader(open(fn)):
        if int(float(r["success"])): ref.add((int(r["device"]), int(r["family"])))
cases = common.devices(pop, n, start)
rows = []; t0 = time.time()
for ki in kis:
    def make(k):
        q = D.make(k, "n20_10x10", after=dith(k, "n20_10x10", 3.))
        q = bench.wrap(q)
        w = {kk: (q.world.get(kk, k.world.get(kk, 1.)) * v) for kk, v in extra.get("world_scale", {}).items()}
        return q.modify(law=dict(creep_ki=ki, creep_max=cmax), world=w, rig=extra.get("rig", {}))
    r = scan.card(make, cases, families=fams, label=f"n20_10x10_d3:creep{ki}")
    for x in r: x.update(creep_ki=ki)
    rows += r
    ret = {k: "%d/%d" % (sum(1 for x in r if x["family"] == k and x["success"] and (x["device"], k) in ref),
                         sum(1 for x in r if x["family"] == k and (x["device"], k) in ref)) for k in fams}
    print(ki, scan.summary(r), "ret", ret, f"{time.time()-t0:.0f}s", flush=True)
common.save_csv(bench.OUT / f"{tag}.csv", rows)
