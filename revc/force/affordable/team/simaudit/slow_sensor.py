"""Can a retuned law make an 80 SPS force sensor work? (independent model)
Detunes the force-correction rates and the estimate filter for slow samples. Development objects only.
Run: python3 -B -m revc.force.affordable.team.simaudit.slow_sensor <family>"""
import json, sys
from dataclasses import replace
import numpy as np
from . import indep as I
from .. import common as C

TUNES = {"nominal": {}, "rates/3": dict(omega=26., near_rate=20.), "rates/6": dict(omega=13., near_rate=10.),
         "rates/6 fc 20": dict(omega=13., near_rate=10., fc=20.), "rates/12 fc 20": dict(omega=6.5, near_rate=5., fc=20.)}


def main(fam, fs=80.):
    plants, laws, keys = [], [], []
    for motor in ("micro", "gm28"):
        m = I.GM28 if motor == "gm28" else {}
        lo = I.GM28_LAW if motor == "gm28" else {}
        for name, t in TUNES.items():
            for o in I.OBJECTS:
                plants.append(replace(I.Plant(**m), **o, fs_force=fs, f_aa=fs / 4))
                laws.append(I.nominal_law(replace(I.Plant(**m), **o), **(lo | t)))
                keys.append(f"{motor} {name}")
    r = I.evaluate(plants, laws, families=(fam,))[fam]
    out = {k: int(np.asarray(r["ok"])[[i for i, kk in enumerate(keys) if kk == k]].sum()) for k in dict.fromkeys(keys)}
    print(fam, fs, out, flush=True)
    (C.OUT / "simaudit" / f"slow_sensor_{fam}_{int(fs)}.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 80.)
