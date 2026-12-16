"""Minimum force-sensor sample rate for the mode-4-like law (independent model).
Anti-alias pole at fs/4. Run: python3 -B -m revc.force.affordable.team.simaudit.sensor_rate <family>"""
import json, sys
from dataclasses import replace
import numpy as np
from . import indep as I
from .. import common as C

RATES = (80., 120., 160., 200., 250., 320., 4000.)


def main(fam):
    plants, laws, keys = [], [], []
    for motor in ("micro", "gm28"):
        m = I.GM28 if motor == "gm28" else {}
        lo = I.GM28_LAW if motor == "gm28" else {}
        for fs in RATES:
            for o in I.OBJECTS:
                plants.append(replace(I.Plant(**m), **o, fs_force=fs, f_aa=min(800., fs / 4)))
                laws.append(I.nominal_law(replace(I.Plant(**m), **o), **lo))
                keys.append((motor, fs))
    r = I.evaluate(plants, laws, families=(fam,))[fam]
    out = {}
    for k in dict.fromkeys(keys):
        ix = [i for i, kk in enumerate(keys) if kk == k]
        out[f"{k[0]} {k[1]:g}"] = int(np.asarray(r["ok"])[ix].sum())
    print(fam, out, flush=True)
    (C.OUT / "simaudit" / f"sensor_rate_{fam}.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
