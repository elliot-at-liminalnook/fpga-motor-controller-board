"""Choose each bought cooler's two film numbers from the maker's idle test, not from hope. Writes coolers.json.
  bin/light python3 -m studies.thermal.coolers      SPDX-License-Identifier: Apache-2.0
A plate taped over the switches also covers the front of the board, so that face loses no heat of its own."""
import json
from scipy.optimize import brentq
from . import conduct, parts

SEALED = .01
if __name__ == "__main__":
    geo = parts.load("x1"); out = {}
    R = lambda **k: parts.r_lab(parts.build(cell=.5, geo=geo, **k))
    top = lambda g: dict(g=.30, plate_G=g, plate_C=10.)
    out["plate_predicted"] = dict(plate_W_per_K=.05, ours_K_per_W=round(R(h_front=SEALED, h_back=21.65, top=top(.05)), 2), maker_K_per_W=8.6)
    print(out)
    # Cell size changes these by about 1%, so the search runs on 1 mm cells.
    Q = lambda **k: parts.r_lab(parts.build(cell=1., geo=geo, **k))
    for name, h, want in (("finned sink", 21.65, 6.0), ("finned sink with fan", 96.3, 1.9)):
        f = lambda g: Q(h_front=SEALED, h_back=h, top=top(g)) - want; print(name, f(.02) + want, f(20.) + want, flush=True)
        out[name] = dict(back_h=h, maker_K_per_W=want, plate_W_per_K=round(brentq(f, .02, 20., xtol=1e-3), 3) if f(20.) < 0 < f(.02) else None)
    json.dump(out, open(conduct.HERE / "coolers.json", "w"), indent=1); print(out)
