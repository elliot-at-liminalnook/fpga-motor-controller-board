"""Reference (805 USD hinge) successes per device and family on development devices."""
import sys, json
from .. import common
from . import scan, bench
n, start = int(sys.argv[1]), int(sys.argv[2])
pop = sys.argv[4] if len(sys.argv) > 4 else "development"
fams = tuple(int(x) for x in sys.argv[3].split(",")) if len(sys.argv) > 3 else common.FAMILIES
rows = scan.reference_rows(common.devices(pop, n, start), fams)
common.save_csv(bench.OUT / f"ref{'' if pop=='development' else '_'+pop}_{start}_{n}_{'-'.join(map(str,fams))}.csv", rows)
for k in fams:
    print(k, [r["device"] for r in rows if r["family"] == k and r["success"]])
