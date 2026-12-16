"""Cross-check of the mech claim (bulletin 16:49): friction on the contact side of the series
spring is far more harmful than motor-side friction. Independent model, LuGre on the finger carrier.
Run: python3 -B -m revc.force.affordable.team.simaudit.output_friction <family>"""
import json, sys
from dataclasses import replace
import numpy as np
from . import indep as I
from .. import common as C

LEVELS = (0., .02, .1, .3)


def main(fam, levels=LEVELS, tag=""):
    plants, laws, keys = [], [], []
    for motor in ("micro", "gm28"):
        m = I.GM28 if motor == "gm28" else {}
        lo = I.GM28_LAW if motor == "gm28" else {}
        for f in levels:
            for o in I.OBJECTS:
                plants.append(replace(I.Plant(**m), **o, out_dry=f))
                laws.append(I.nominal_law(replace(I.Plant(**m), **o), **lo))
                keys.append((motor, f))
    r = I.evaluate(plants, laws, families=(fam,))[fam]
    out = {}
    for k in dict.fromkeys(keys):
        ix = [i for i, kk in enumerate(keys) if kk == k]
        out[f"{k[0]} {k[1]:g}"] = int(np.asarray(r["ok"])[ix].sum())
    print(fam, out, flush=True)
    (C.OUT / "simaudit" / f"output_friction_{fam}{tag}.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    if len(sys.argv) > 2:
        main(sys.argv[1], tuple(float(x) for x in sys.argv[2].split(',')), '_small')
    else:
        main(sys.argv[1])
