"""What must move, and what can a force sensor see? Physical limits in SI.

Device data and exceptions are indexed in docs/rev-c/force/SOURCES.md.
None of the fitted static curves is a dynamic property of an actual robot.
"""
from dataclasses import dataclass
import argparse
import math
from ..baseline import save, tab
from ..held import need
from . import GF, EVIDENCE
from .reference import rounded


@dataclass(frozen=True)
class Cell:
    name: str
    span: float                 # gram-force
    sens: float                 # mV / V, magnitude at span
    sens_minus: float | None    # lower spec deviation (mV/V)
    repeat: float               # gf
    hysteresis: float           # gf
    nonlinearity: float         # gf
    temp_zero: float | None     # gf/degree C
    temp_span: float | None     # gf/degree C, evaluated at span
    usd: float | None
    length_mm: float


# 5 lb uses the mass definition. Data-sheet force equivalent 22.2 N is rounded.
LB = 453.59237
CELLS = (
    Cell("TAL221_500", 500, .7, .15, .25, .25, .25, .05, .05, 15.5, 47),
    Cell("3132_0", 780, .8, .0008, .39, .39, .39, .039, .039, 6., 45),
    Cell("3133_0", 5000, 1., .15, 2.5, 2.5, 2.5, .50, .25, 7., 55),
    Cell("FRC4125_0", 3000, 2., .1, .30, .30, .45, None, None, 35., 130),
    Cell("FSH03874", 5*LB, 2., None, .0005*5*LB, .001*5*LB, .001*5*LB,
         .00018*5*LB, .00036*5*LB, None, 19.1),
)


def sensor_budget(c, ex):
    """ADC errors in isolation. Never add maxima as independent noise."""
    scale = ex*1000*c.sens/c.span  # uV/gf
    voltage_lsb = (2.e6*ex/128)/2**24  # uV, ratiometric
    max_lsb = 10.e-6*2**24
    high_adc = .37  # uV RMS, 7.2k/s sinc1. typical at Vref=5 V
    z = c.temp_zero
    need(.9 <= ex <= 5. and 0. < scale*c.span < 1.e6*ex/128, "ADC range")
    return rounded(dict(cell=c.name, excitation_V=ex, sensor_USD=c.usd, length_mm=c.length_mm,
                        capacity_N=c.span*GF, bridge_uV_per_gf=scale,
                        counts_per_gf=scale/voltage_lsb, adc_rms_gf=high_adc/scale,
                        adc_rms_low_sens_gf=(high_adc/scale*c.sens/(c.sens-c.sens_minus)
                                             if c.sens_minus is not None else None),
                        adc_pp_gf=3/scale, adc_INL_max_gf=max_lsb*voltage_lsb/scale,
                        adc_offset_max_gf_C=.05/scale, adc_gain_max_gf_C_span=c.span*4e-6,
                        adc_offset_typ_gf_C=.01/scale, repeat_gf=c.repeat,
                        hysteresis_gf=c.hysteresis, nonlinearity_gf=c.nonlinearity,
                        zero_gf_C=z, span_gf_C=c.temp_span,
                        zero_shift_2C_gf=z*2 if z is not None else None,
                        single_3sigma_gf=3*high_adc/scale,
                        samples_3sigma_pair_025gf=math.ceil(2*(3*high_adc/(.25*scale))**2)))


@dataclass(frozen=True)
class Elastic:
    name: str
    metres: float  # deflection at one N
    power: float   # displacement exponent

    def __post_init__(self):
        need(0. < self.power <= 1. and self.metres > 0., "non-passive contact")

    def x(self, f):
        need(f >= 0., "negative contact load")
        return self.metres*f**self.power

    def force(self, x):
        return (max(x, 0.)/self.metres)**(1./self.power)

    def compliance(self, f):
        need(f > 0., "tangent evaluated at zero")
        return self.power*self.x(f)/f

    def energy(self, f):
        # Integral F dx. Using F dx + x dF = d(F x) avoids an inverse solve.
        return self.power/(1.+self.power)*f*self.x(f)


INDEX = Elastic("index", .00157, .40)
THUMB = Elastic("thumb", .00202, .40)
HARD = Elastic("100k", .00001, 1.)
SOFT = Elastic("1k", .001, 1.)
P_J = .0005
P_K = .09*P_J*(math.tau*175.)**2
GEAR = Elastic("P35", .035**2 / P_K, 1.)
HERTZ = Elastic("sphere", .0003, 2./3.)
PATHS = ((INDEX,), (THUMB,), (INDEX, SOFT), (SOFT,), (HARD,), (HERTZ,), (GEAR,))


def ballistic(path, f, mass):
    need(mass > 0. and path, "empty or massless contact")
    return math.sqrt(2*sum(b.energy(f) for b in path)/mass)


def contact_rows():
    # One contacting surface. No compression of the opposing jaw is assumed.
    for path in PATHS:
        for f in (GF, .02, .1, .15, .5, 1., 2., 4., 10., 20.):
            human = INDEX in path or THUMB in path
            if human and f > 4.:
                continue
            area = (122.9*f**.409 if INDEX in path else
                    169.8*f**.436 if THUMB in path else None)
            k = 1/sum(b.compliance(f) for b in path)
            dx = sum(b.x(f+GF)-b.x(f) for b in path)
            yield rounded(dict(path="+".join(b.name for b in path), force_N=f,
                               within_human_fit=(int(.01 <= f <= 4.) if human else None),
                               compression_mm=1.e3*sum(b.x(f) for b in path),
                               stiffness_N_m=k, displacement_for_next_gf_um=dx*1.e6,
                               step_end_inside_fit=(int(.01 <= f and f+GF <= 4.) if human else None),
                               area_mm2=area, mean_kPa=1000*f/area if area else None,
                               stored_uJ=1.e6*sum(b.energy(f) for b in path),
                               v_5g_mm_s=1000*ballistic(path, f, .005),
                               v_50g_mm_s=1000*ballistic(path, f, .05),
                               v_1kg_mm_s=1000*ballistic(path, f, 1.),
                               push_5mm_s_delay_1ms_gf=5e-6*k/GF))


def levers():
    # Fixed point, perpendicular to a lossless 10:1 P. No holding reserve.
    for arm in (.020, .035, .050, .070, .30, .45):
        for load in (.10, 1., 4., 20.):
            one_gf = GF*arm
            rows = dict(lever_mm=arm*1.e3, load_N=load, uNm_per_gf=one_gf*1e6,
                        centre_error_um_per_gf=arm*GF/load*1.e6,
                        inferred_gf_per_mm=load*.001/(arm*GF),
                        angle_error_deg_per_gf=math.degrees(math.acos(1.-GF/load)),
                        gain_error_ppm_per_gf=1e6*GF/load,
                        P_ideal_mA_per_gf=1e3*one_gf/(.020*10.) if arm < .1 else None,
                        P_rotor_reflected_g=.1*P_J/arm**2*1.e3 if arm < .1 else None,
                        P_load_g=.9*P_J/arm**2*1.e3 if arm < .1 else None,
                        P_strain_gf=.37/(3000.*one_gf) if arm < .1 else None)
            yield rounded(rows)


def run(record=False):
    sensors = [sensor_budget(c, v) for v in (5., 4.75) for c in CELLS]
    contacts, geometry = list(contact_rows()), list(levers())
    for label, rows in (("sensors", sensors), ("compliance", contacts), ("levers", geometry)):
        save(EVIDENCE/f"{label}.csv", tab(rows), record)
    for r in sensors[:len(CELLS)]:
        print(r["cell"], "adc", r["adc_rms_gf"], "gf rms", "repeat", r["repeat_gf"], "gf")
    for r in contacts[:8]:
        print(r["force_N"], "N", r["displacement_for_next_gf_um"], "um", r["v_50g_mm_s"], "mm/s")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", action="store_true")
    run(parser.parse_args().record)
