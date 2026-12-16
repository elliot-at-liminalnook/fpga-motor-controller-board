"""Finger designs compared at equal information in the manip model.

Drive constants come from motors.drives() (DRIVES.md). Sensor noise for the
reference bridge is world.def (0.37 uV noise / 5000 uV span * 49 N = 3.6 mN).
Cheap-sensor noise, bias and gain residuals are ASSUMPTIONS (marked), to be
replaced by the sensing investigator's numbers. Prices are not assigned here.
"""
from dataclasses import replace
from .model import Finger

REF = Finger(name="ref")                                     # GL30 8:1, bridge, shear flexure
CHEAP_FORCE = dict(force_rms=.020, force_bias=.030, force_gain=.03)   # assumption
VARIANTS = {
    "ref": REF,
    "ref_fixed": replace(REF, name="ref_fixed", policy="fixed", grip=5.0),
    "gm28_sl": Finger(name="gm28_sl", drive="gm28", force="none", shear=False,
                      policy="fixed", grip=5.0, release="nominal", slip="none"),
    "gm28_pad": Finger(name="gm28_pad", drive="gm28", force="pad", shear=False,
                       policy="fixed", grip=5.0, release="nominal", slip="none", **CHEAP_FORCE),
    "gm28_skin": Finger(name="gm28_skin", drive="gm28", force="pad", shear=True, shear_rms=.020,
                        policy="adaptive", release="shear", slip="shear", **CHEAP_FORCE),
    "gm28_tilt": Finger(name="gm28_tilt", drive="gm28", force="pad", shear=False, tilt=.27,
                        policy="fixed", grip=5.0, release="reading", slip="reading", **CHEAP_FORCE),
    "hpcb_sl": Finger(name="hpcb_sl", drive="hpcb", force="none", shear=False, current_rms=.0007,
                      policy="fixed", grip=5.0, release="nominal", slip="none"),
    "hpcb_gear": Finger(name="hpcb_gear", drive="hpcb", force="gear", shear=False, current_rms=.0007,
                        policy="fixed", grip=5.0, release="nominal", slip="none", **CHEAP_FORCE),
    "hpcb_sea": Finger(name="hpcb_sea", drive="hpcb", force="gear", shear=False, current_rms=.0007,
                       k_series=2000., policy="fixed", grip=5.0, release="nominal", slip="none",
                       **CHEAP_FORCE),
}
