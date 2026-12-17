"""Family 9 loophole check (sim): the verifier's blind over-travel controller
(revc/out/affordable/team/verify-manip/fam_blind.py, imported read-only, its
best setting 34 mm/s, 9.5 mm floor, 400 N/s) against the tilt step detector,
on the same fresh development draw (seed 2, 128). Reports placement press
(max table force minus weight) so a press-force limit can be judged."""
import json, os, pickle, sys
from dataclasses import replace
import numpy as np
from pathlib import Path
HERE = Path(__file__).resolve()
VM = HERE.parents[5] / "revc/out/affordable/team/verify-manip"
sys.path.insert(0, str(VM))
import fam_blind as FB   # noqa: E402  (verifier scratch, read-only)
from ..manip.model import objects
from ..manip.fingers import VARIANTS
from .score2 import OUT

o = objects(128, seed=2)
FB.VD, FB.FLOOR, FB.RAMP = .034, .0095, 400.
r = FB.score9(replace(VARIANTS["lead_plain"], release="blind"), o)
p = r["press_N"]; s = r["success"]
tilt = pickle.loads((OUT / "dev128_s2" / "pp_tilt_gl.pkl").read_bytes())[9]
out = {}
for name, pr, sc in (("blind_lead_plain", p, s), ("pp_tilt_gl", tilt["press_N"], tilt["success"])):
    out[name] = dict(F9=int(sc.sum()), press_median=float(np.median(pr)), press_p95=float(np.percentile(pr, 95)),
                     **{f"F9_with_press_le_{L}N": int((sc & (pr <= L)).sum()) for L in (4, 5, 6)})
(OUT / "blind_press.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
