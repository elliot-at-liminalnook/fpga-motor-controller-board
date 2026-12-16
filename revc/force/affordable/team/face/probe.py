"""Find which stiff faces the snapshot integrator accepts (fixed-point j<48)."""
from .. import common as c
from . import faces as F, run as R
case = c.devices("development", 1)[0]
for k in (2e4, 5e4, 1e5, 1.65e5, 3e5):
    for m in (3e-5, 3e-4, 1e-3):
        for eta in (0., .1):
            F.FACES["P"] = F.linear_face(k, m, eta)
            r = R.score(lambda cs: F.P_face("P", cs), case)
            print(k, m, eta, [x["success"] for x in r], set(x["error"][:30] for x in r), flush=True)
