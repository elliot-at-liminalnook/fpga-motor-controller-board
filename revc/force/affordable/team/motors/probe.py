"""Light probe (<60 s): a few drives on a few devices. Prints pass counts.

python3 -B -m revc.force.affordable.team.motors.probe n dither name [name...]
"""
import sys, json
from .. import common as c
from . import drives as D

n, dither, names = int(sys.argv[1]), bool(int(sys.argv[2])), sys.argv[3:]
cases = c.devices("development", n)
for name in names:
    alt, rows = c.scorecard(lambda k: D.make(k, name, dither), cases)
    print(name, int(dither), json.dumps({k: sum(v) for k, v in alt.items()}),
          [(r["device"], r["family"], r["trip"], round(float(r["peak_N"] or 0), 3))
           for r in rows if not r["success"]][:12], flush=True)
