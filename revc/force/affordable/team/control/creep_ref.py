"""Gated creep on the $805 reference design itself (information only: the
protocol compares against the frozen reference, which this does not change).
usage: creep_ref N START POP FAMILIES TAG"""
import sys, time
from .. import common
from . import scan, bench
n, start, pop = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
fams = tuple(int(x) for x in sys.argv[4].split(",")); tag = sys.argv[5]
cases = common.devices(pop, n, start); rows = []
for ki in (0., 1600.):
    r = scan.card(lambda c: bench.wrap(common.reference(c)).modify(law=dict(
        creep_ki=ki, creep_max=.001, creep_vfc=1.5, creep_vmin=.0002)), cases, families=fams, label=f"ref:gated{ki}")
    for x in r: x.update(creep_ki=ki)
    rows += r
    print(ki, scan.summary(r), flush=True)
common.save_csv(bench.OUT / f"{tag}.csv", rows)
