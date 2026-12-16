"""Print the hand-vs-simulation gain residual table for SPREAD.md (train 0-7)."""
import numpy as np
from . import test_spread as T, arms as A
from ..final import candidates as K
from ..calib import identify as I
print("dev beta nonlin F_s meas% hand% |diff|% bound%")
for i in range(8):
    a, q0, q, w, r = T.device(i)
    ls, F_s, s, tr = A.station_gain(q, np.random.default_rng(i))
    b, nl = r["beta"], r["nonlin"]
    meas = ls * (b + nl / I.RANGE_N**2) - 1; pred = T.gain_hand(b, nl, F_s)
    print(i, round(b, 4), round(nl, 4), round(F_s, 3), round(100*meas, 3), round(100*pred, 3),
          round(100*abs(meas-pred), 3), round(100*(K.CELL["memory"]/(b*F_s)+5e-4), 3), "tare-only err%", round(100*(b-1), 2))
