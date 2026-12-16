"""Creep term on stock cheap() brushed drives with the previous dither (112 mA, 239 Hz)."""
import sys, time, csv
from .. import common
from . import scan, bench
n, start, pop, motor = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], sys.argv[4]
fams = tuple(int(x) for x in sys.argv[5].split(",")); kis = [float(x) for x in sys.argv[6].split(",")]; tag = sys.argv[7]
ref = set()
for fn in bench.OUT.glob(f"ref_[0-9]*.csv" if pop == 'development' else f"ref_{pop}_*.csv"):
    for r in csv.DictReader(open(fn)):
        if int(float(r["success"])): ref.add((int(r["device"]), int(r["family"])))
cases = common.devices(pop, n, start); rows = []; t0 = time.time()
for ki in kis:
    r = scan.card(lambda c: bench.wrap(common.cheap(c, motor, dither=True)).modify(law=dict(creep_ki=ki, creep_max=.001)),
                  cases, families=fams, label=f"{motor}+dither:creep{ki}")
    for x in r: x.update(creep_ki=ki)
    rows += r
    ret = {k: "%d/%d" % (sum(1 for x in r if x["family"] == k and x["success"] and (x["device"], k) in ref),
                         sum(1 for x in r if x["family"] == k and (x["device"], k) in ref)) for k in fams}
    print(motor, ki, scan.summary(r), "ret", ret, f"{time.time()-t0:.0f}s", flush=True)
common.save_csv(bench.OUT / f"{tag}.csv", rows)
