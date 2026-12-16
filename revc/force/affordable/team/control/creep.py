"""Type-2 (creep) action on mode 4: sweep creep_ki on a population, chosen families."""
import sys, time, csv
from .. import common
from . import scan, bench
n, start, pop = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
motors = sys.argv[4].split(","); fams = tuple(int(x) for x in sys.argv[5].split(","))
kis = [float(x) for x in sys.argv[6].split(",")]; tag = sys.argv[7]
extra = eval(sys.argv[8]) if len(sys.argv) > 8 else {}
ref = set()
for fn in bench.OUT.glob(f"ref_[0-9]*.csv" if pop == 'development' else f"ref_{pop}_*.csv"):
    for r in csv.DictReader(open(fn)):
        if int(float(r["success"])): ref.add((int(r["device"]), int(r["family"])))
cases = common.devices(pop, n, start)
rows = []; t0 = time.time()
for m in motors:
    for ki in kis:
        r = scan.card(lambda c: bench.wrap(common.cheap(c, m)).modify(law=dict(creep_ki=ki) | extra),
                      cases, families=fams, label=f"{m}:creep{ki}")
        for x in r: x.update(motor=m, creep_ki=ki)
        rows += r
        ret = {k: "%d/%d" % (sum(1 for x in r if x["family"] == k and x["success"] and (x["device"], k) in ref),
                             sum(1 for x in r if x["family"] == k and (x["device"], k) in ref)) for k in fams}
        print(m, ki, scan.summary(r), "ret", ret, f"{time.time()-t0:.0f}s", flush=True)
common.save_csv(bench.OUT / f"{tag}.csv", rows)
