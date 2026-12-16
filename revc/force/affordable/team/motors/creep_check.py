"""Does the cheapest dithered gearmotor still match the leader once the control
investigator's creep term (team/control/bench.py, read-only import) lifts the
mode 4 One-gram ceiling?  One gram only; simulation.

    revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.motors.creep_check N POP [rigid]

Configurations: GM2804 + 0.3 N dither, N20 10:1 + 10:1 capstan + 3 N dither,
FIT0483 stock encoder + 8 N dither, each with creep_ki 0 and 1600 (creep_max 1 mm,
the control investigator's tune-chosen values). The reference is the frozen
reference profile.
"""
import sys

from .. import common as c
from ..control import bench, scan
from . import drives as D
from .candidates import dith

CONFIGS = {
    "GM2804 dither 0.3 N": lambda k: D.make(k, "gm28", after=dith(k, "gm28", .3)),
    "N20 capstan dither 3 N": lambda k: D.make(k, "n20_10x10", after=dith(k, "n20_10x10", 3.)),
    "FIT0483 stock dither 8 N": lambda k: D.make(k, "micro", after=dith(k, "micro", 8.)),
    "FIT0483 + motor-shaft enc dither 8 N": lambda k: D.make(k, "micro", motor_counts=4096,
                                                            after=dith(k, "micro", 8.)),
    "N20 drum dither 1 N": lambda k: D.make(k, "n20_10", after=dith(k, "n20_10", 1.)),
    "Pololu 150:1 + motor-shaft enc dither 10 N": lambda k: D.make(k, "hpcb", motor_counts=4096,
                                                                  after=dith(k, "hpcb", 10.)),
    "2204 + AS5600 dither 0.3 N": lambda k: D.make(k, "gm22", after=dith(k, "gm22", .3)),
    "2204 + MT6701 14-bit dither 0.3 N": lambda k: D.make(k, "gm22", motor_counts=16384,
                                                         after=dith(k, "gm22", .3)),
}


def run(n=24, pop="development", rigid=False, start=0, only=None):
    cases = c.devices(pop, n, start)
    ref, _ = c.scorecard(c.reference, cases, families=(3,))
    ok = {k.index for k, s in zip(cases, ref[3]) if s}
    rows = []
    for name, mk in CONFIGS.items():
        if only and name not in only:
            continue
        for ki in (0., 1600.):
            def make(k, mk=mk, ki=ki):
                q = mk(k)
                if rigid:
                    q = q.modify(world=dict(pre=0., hard_share=0.))
                return bench.wrap(q).modify(law=dict(creep_ki=ki, creep_max=.001))
            r = scan.card(make, cases, families=(3,), label=name)
            kept = sum(1 for x in r if x["success"] and x["device"] in ok)
            gains = sum(1 for x in r if x["success"] and x["device"] not in ok)
            errors = sum(1 for x in r if "error" in x)
            row = dict(config=name, creep_ki=ki, rigid=int(rigid), pop=pop, n=n, ref=len(ok),
                       kept=kept, gains=gains, errors=errors)
            rows.append(row)
            print(row, flush=True)
    tag = "" if not only else "_" + "_".join("".join(ch for ch in n.split()[0] + n.split()[-3] if ch.isalnum())
                                             for n in only)
    c.save_csv(D.OUT / f"creep_{pop}{n}{'_rigid' if rigid else ''}{tag}.csv", rows)
    return rows


if __name__ == "__main__":
    a = sys.argv[1:]
    run(int(a[0]) if a else 24, a[1] if len(a) > 1 else "development", len(a) > 2 and a[2] == "rigid")
