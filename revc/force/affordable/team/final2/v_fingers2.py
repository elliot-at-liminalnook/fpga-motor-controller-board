"""Finger variants for manip2 (families 6-9 on the reduced model).

lead_tilt is manip's variant, rebuilt as Finger2 with identical fields (check
that the copy reproduces manip). pp_tilt adds the frozen P_priced features
that lead_tilt lacks (team/final/candidates.py):
  * 2 kN/m linear series spring (SPRING_K), not the 20 kN/m default
  * 3 N dither at 239 Hz, scaled by target as in the frozen law
  * Phidgets-like cell hysteresis memory 1.95 mN half width (CELL)
  * 60 N/m flexure return stiffness at the pad (PIVOT_K)
Noise 1 mN rms, zero 1 mN after tare and 0.5 % gain residual are manip's
LEAD_SENSOR values (the frozen comparison used bench bridge noise
.00104 N per sample and a fixed +0.5 % gain: comparable, not identical).
Not representable here: learn's relaxation predictor (a families 1-5 law
feature) and the bench's per-device presliding gear model.
"""
from dataclasses import replace, fields
from ..manip.fingers import VARIANTS as M
from .v_model2 import Finger2


def lift(f, **kw):
    """manip Finger -> Finger2 with the same field values, plus changes."""
    d = {fl.name: getattr(f, fl.name) for fl in fields(f)}
    d.update(kw)
    return Finger2(**d)


PP = dict(k_series=2000., dither=3.0, dither_hz=239., hyst=.00195, k_pivot=60.)
V = {
    "ref": lift(M["ref"]),
    "ref_fixed": lift(M["ref_fixed"]),
    "lead_tilt": lift(M["lead_tilt"]),
    "lead_plain": lift(M["lead_plain"]),
}
V["pp_tilt"] = lift(M["lead_tilt"], name="pp_tilt", **PP)
# one feature at a time (attribution)
V["pp_spring"] = lift(M["lead_tilt"], name="pp_spring", k_series=2000.)
V["pp_dither20k"] = lift(M["lead_tilt"], name="pp_dither20k", dither=3.0)
V["pp_nodither"] = replace(V["pp_tilt"], name="pp_nodither", dither=0.)
# slip-detecting versions (family 7b): step detector on the contact reading,
# own-signal only; reflex as manip's (to 7.3 N at 400 N/s)
V["pp_tilt_det"] = replace(V["pp_tilt"], name="pp_tilt_det", slip="step")
V["lead_tilt_det"] = replace(V["lead_tilt"], name="lead_tilt_det", slip="step")
V["pp_tilt_ff"] = replace(V["pp_tilt_det"], name="pp_tilt_ff", reflex_ff=True)
V["ref_fixed_det"] = V["ref_fixed"]          # shear reflex already (slip='shear')
# tuned on development seed 3 (16 cases): reflex_to 7.0 N, 80 % of estimated travel
V["pp_tilt_pos"] = replace(V["pp_tilt_det"], name="pp_tilt_pos", reflex="pos", reflex_to=7.0, reflex_gain=.8)
V["pp_tilt_pos73"] = replace(V["pp_tilt_det"], name="pp_tilt_pos73", reflex="pos", reflex_to=7.3)
# manip's existing development-tuned geared-drive law (manip/fingers.py GEAR_LAW:
# ki 5, carry ramp 10 N/s, 0.3 N integrator deadband). Selected on development
# seed 3 (64 cases) because the 2 kN/m spring overshoots 6 N in F6 with the
# default law (pp_tilt F6 32/64 -> 62/64; tilt is not the cause: tilt 0 also 32/64).
from ..manip.fingers import GEAR_LAW
V["pp_tilt_gl"] = replace(V["pp_tilt"], name="pp_tilt_gl", **GEAR_LAW)
V["pp_tilt_gl_det"] = replace(V["pp_tilt_gl"], name="pp_tilt_gl_det", slip="step")
V["pp_tilt_gl_pos"] = replace(V["pp_tilt_gl_det"], name="pp_tilt_gl_pos", reflex="pos", reflex_to=7.0, reflex_gain=.8)
V["lead_tilt_gl"] = replace(V["lead_tilt"], name="lead_tilt_gl", **GEAR_LAW)
# fairness controls for family 7b: the reference with the same position-step reflex,
# and the candidate without tilt (no tangential coupling into its one sensor)
V["ref_pos"] = replace(V["ref"], name="ref_pos", reflex="pos", reflex_to=7.0, reflex_gain=.8)
V["ref_fixed_pos"] = replace(V["ref_fixed"], name="ref_fixed_pos", reflex="pos", reflex_to=7.0, reflex_gain=.8)
V["pp_gl_notilt_pos"] = replace(V["pp_tilt_gl_pos"], name="pp_gl_notilt_pos", tilt=0.)
