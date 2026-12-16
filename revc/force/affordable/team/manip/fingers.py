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

# Development-tuned gear law (exp_f6_gear: ki 30 overshoots to 6.9 N; ki 5 + 0.3 N
# deadband holds 5 N). Kept separately so the failed default stays on record.
GEAR_LAW = dict(ki=5., ramp=10., deadband=.3)
VARIANTS["hpcb_gear_t"] = replace(VARIANTS["hpcb_gear"], name="hpcb_gear_t", **GEAR_LAW)
VARIANTS["hpcb_sea_t"] = replace(VARIANTS["hpcb_sea"], name="hpcb_sea_t", **GEAR_LAW)

# Candidate architectures (mechanics + sensing changed together). Sensor
# numbers are ASSUMPTIONS pending SENSING.md: 5 mN rms after a 24-bit ADC,
# 2 mN zero residual after a runtime tare, 1% gain after a station gain check.
CAND_SENSOR = dict(force_rms=.005, force_bias=.002, force_gain=.01)
STIFF_FACE = dict(pad=.0008)          # 2x stiffer face than the reference (F8 sweep)
VARIANTS["cand_gimbal"] = Finger(name="cand_gimbal", drive="gm28", force="pad", shear=False,
    tilt=.40, policy="fixed", grip=5.0, release="reading", slip="reading",
    **CAND_SENSOR, **STIFF_FACE)
VARIANTS["cand_n20_flex"] = Finger(name="cand_n20_flex", drive="hpcb", force="gear", shear=False,
    current_rms=.0007, k_series=2750., tilt=.40, policy="fixed", grip=5.0, release="reading",
    slip="none", **CAND_SENSOR, **STIFF_FACE, **GEAR_LAW)
VARIANTS["cand_gm28_sl"] = Finger(name="cand_gm28_sl", drive="gm28", force="none", shear=False,
    tilt=.27, policy="fixed", grip=5.0, release="current", slip="none", **STIFF_FACE)
VARIANTS["ref_stiff"] = replace(REF, name="ref_stiff", **STIFF_FACE)
VARIANTS["cand_gimbal_rate"] = replace(VARIANTS["cand_gimbal"], name="cand_gimbal_rate", release="rate")
VARIANTS["cand_n20_rate"] = replace(VARIANTS["cand_n20_flex"], name="cand_n20_rate", release="rate")
# Equal-contact versions: the soft power-law term may belong to the OBJECT (in the
# frozen bench world.def 'pad'/'power' are per-device material values), so the
# candidate may not be allowed a stiffer contact than the reference.
VARIANTS["cand_gimbal_soft"] = replace(VARIANTS["cand_gimbal_rate"], name="cand_gimbal_soft", pad=REF.pad)
VARIANTS["cand_gimbal_soft2"] = replace(VARIANTS["cand_gimbal_soft"], name="cand_gimbal_soft2", force_rms=.002)
VARIANTS["cand_n20_soft"] = replace(VARIANTS["cand_n20_rate"], name="cand_n20_soft", pad=REF.pad)

# Integrator's 17:24 leading candidate, as far as this model can represent it:
# N20 10:1 + 10:1 capstan (team/motors catalogue 'n20_10x10'), Phidgets-class bar cell
# (sensing bridge_cal: 0.106 gf rms at 4 kHz ~ 1.0 mN; taken as 1 mN at 1 kHz,
# 1 mN zero after free-air tare, 0.5% gain), no shear sensor. Dither is not modelled.
LEAD_SENSOR = dict(force_rms=.001, force_bias=.001, force_gain=.005)
VARIANTS["lead_plain"] = Finger(name="lead_plain", drive="n20_10x10", force="pad", shear=False,
    current_rms=.0007, policy="fixed", grip=5.0, release="nominal", slip="none", **LEAD_SENSOR)
VARIANTS["lead_plain_slow"] = replace(VARIANTS["lead_plain"], name="lead_plain_slow", **GEAR_LAW)
VARIANTS["lead_tilt"] = replace(VARIANTS["lead_plain"], name="lead_tilt", tilt=.40, release="rate")
VARIANTS["lead_tilt_slow"] = replace(VARIANTS["lead_tilt"], name="lead_tilt_slow", **GEAR_LAW)
