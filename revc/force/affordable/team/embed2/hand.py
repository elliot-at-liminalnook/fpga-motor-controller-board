"""Hand calculations for embed2 (calculation only; nothing measured on hardware).

1. Operation count and memory of learn's relaxation predictor exactly as written
   in team/final/sim/motion.inc (relax_ff), and of the MCU form in
   team/embed2/sim/motion.inc (relax_mcu), with cycle costs on Cortex-M4F/M33.
2. The authority bound: steady force error that a clamped feed-forward can hold.
3. The 3 N / 239 Hz dither on the N20 10:1 + 10:1 capstan drive: current, copper
   heat, peak current against Pololu's guidance, gear torque against the gearbox
   rating, load cycles per hour.

Sources (pub = published, read 2026-12-16):
  M4TRM  ARM Cortex-M4 TRM r0p1, Table 7-1 "FPU instruction set" (copy read by
         embedded: revc/out/affordable/team/embedded/datasheets/m4trm.txt l.2921-2973):
         VADD.F32 1, VMUL.F32 1, VCMP.F32 1, VDIV.F32 14, VMLA/VFMA.F32 3 cycles,
         VLDR.32 2, VSTR.32 2.
  RP2350 RP2350 datasheet section 3.7.4.9.10 "Floating-point coprocessor
         operations" (same folder, rp2350-datasheet.txt l.9050-9091): Cortex-M33
         VADD/VSUB/VMUL.F32 1 cycle + 1 result delay; VMLA/VFMA 3; VDIV/VSQRT 14 + 1.
  POLOLU pololu.com/product/3071 (10:1 HPCB 6 V, extended shaft) and
         pololu.com/category/60, fetched 2026-12-16: 3300 rpm and 150 mA no load at
         6 V; 1.5 A extrapolated stall (theoretical); "25% or less of the stall
         current" recommended; gearbox rated "20 kg*mm" (all ratios but 380:1 and
         1000:1); recommended instantaneous torque limit 2 kg*cm; brass plates;
         carbon brushes "long-life"; NO lifetime in hours, NO duty or cycle rating.
ASSUMED (to be measured with DWT_CYCCNT): libm expf 120 and powf 150 cycles with an
FPU (embedded's assumption, EMBEDDED.md); factor 2.5 on simple ops for loads,
stores and branches (embedded's assumption).
"""
from __future__ import annotations
import json, math

SHAPE_HZ = 4000.          # shaped() rate: 20 kHz / law.outer 5 (team/final/sim/control.hpp)
DT = 1. / SHAPE_HZ
RK = 12                   # tau grid points in the frozen code
T_FIT, T0 = .15, .05      # relax_T, relax_t0 (law.def defaults, frozen)

# ---- 1. operation counts ------------------------------------------------------------
def frozen_counts(K=RK):
    """Ops per call of the frozen relax_ff, read off the C++ line by line.
    Fit tick, per tau k: tk=.02*pow(250.,k/(RK-1.)) -> 1 div, 1 pow, 1 mul;
    b=exp(-s/tk) -> 1 div, 1 exp; svb+=move*b -> 1 mul 1 add; sbb+=b*b -> 1 mul 1 add.
    Per tick also: svv+=move*move (1 mul 1 add), s=rx_t-t0 (1 add), rx_t+=dt (1 add),
    reset test (1 sub, 1 abs, 3 cmp), state tests (3 cmp), end test (1 cmp)."""
    fit = dict(div=2 * K, mul=3 * K + 1, add=2 * K + 1 + 1 + 1 + 1, cmp=7, pow=K, exp=K)
    # fit end (once): per k r=svv-sq(svb)/sbb (1 mul 1 div 1 add 1 cmp); on each
    # improvement (worst K times) pow, k/(RK-1.) div, .02* mul, A=svb/sbb div.
    end_worst = dict(div=K + 2 * K, mul=K + K, add=K, cmp=K, pow=K, exp=0)
    pred = dict(div=1, mul=2, add=1 + 1 + 1, cmp=2 + 7, pow=0, exp=1)
    ticks = int(math.floor(T_FIT / DT + 1e-9)) + 1          # s = 0, dt, ..., >= 0.15
    memory_doubles = 5 + 2 * K                               # rx_t, rx_ref, rx_A, rx_tau, rx_svv, svb, sbb
    return dict(fit_tick=fit, fit_ticks=ticks, end_worst=end_worst, predict_tick=pred,
                memory_bytes=8 * memory_doubles + 4, memory_doubles=memory_doubles,
                transcendentals_per_contact=ticks * 2 * K)


def mcu_counts(K=12, dec=4):
    """MCU form (team/embed2/sim/motion.inc relax_mcu), float32, per fit SAMPLE:
    per k: svb+=mv*b (1 mul 1 add), sbb+=b*b (1 mul 1 add), b*=d (1 mul); plus svv
    (1 mul 1 add) and counter/tests (~6 cmp/add). Fit end: per k one div, one mul,
    one add, one cmp; then A (1 div) and two expf. Predict: one mul per update,
    clamp (2 cmp), relax* (1 mul)."""
    sample = dict(mul=3 * K + 1, add=2 * K + 1 + 2, cmp=4, div=0, exp=0, pow=0)
    end = dict(div=K + 1, mul=K + 2, add=K, cmp=K, exp=2, pow=0)
    pred = dict(mul=2, cmp=2 + 4, add=1, div=0, exp=0, pow=0)
    samples = int(math.floor(T_FIT / (dec * DT) + 1e-9)) + 1
    ram_words = 3 * K + 9      # svb, sbb, b ; svv, p, pd, A, tau, t, ref, state, cnt
    flash_words = 2 * K        # d_k (for one decimation), tk
    return dict(fit_sample=sample, samples=samples, end=end, predict=pred,
                ram_bytes=4 * ram_words, flash_bytes=4 * flash_words, update_hz=SHAPE_HZ / dec)


COST = dict(add=1, mul=1, cmp=1, div=14, exp=120, pow=150)   # M4TRM/RP2350 (add, mul, cmp, div); exp, pow ASSUMED
SIMPLE = 2.5                                                    # ASSUMED (embedded)


def cycles(ops):
    simple = sum(ops.get(k, 0) for k in ("add", "mul", "cmp")) * SIMPLE * COST["add"]
    return simple + ops.get("div", 0) * COST["div"] + ops.get("exp", 0) * COST["exp"] + \
        ops.get("pow", 0) * COST["pow"]


def budget():
    fz = frozen_counts()
    out = dict(frozen=fz)
    c_fit = cycles(fz["fit_tick"])
    out["frozen_cycles"] = dict(fit_tick=c_fit, fit_Mcyc_s=c_fit * SHAPE_HZ / 1e6,
                                end_worst=cycles(fz["end_worst"]),
                                predict_tick=cycles(fz["predict_tick"]),
                                predict_Mcyc_s=cycles(fz["predict_tick"]) * SHAPE_HZ / 1e6)
    for K, dec in ((12, 1), (12, 4), (6, 4), (4, 4), (3, 8)):
        m = mcu_counts(K, dec)
        c_s = cycles(m["fit_sample"])
        out[f"mcu_K{K}_dec{dec}"] = dict(counts=m, fit_sample=c_s,
                                         fit_Mcyc_s=c_s * m["update_hz"] / 1e6,
                                         end=cycles(m["end"]), predict=cycles(m["predict"]),
                                         predict_Mcyc_s=cycles(m["predict"]) * m["update_hz"] / 1e6)
    return out


# ---- 2. authority bound ----------------------------------------------------------------
def held_error(v_ff, set_N=4.5, omega=78., spring=2000.):
    """Steady force error mode 4 holds against a constant wrong feed-forward v_ff:
    correction = rate*comp*error + v_ff = 0 at steady state -> error = -v_ff/(rate*comp).
    comp(4.5 N) from motion.inc shaped(): 1/sqrt(spring^2+2*curve*f) + .5*model_d/sqrt(f)
    + .014/(1+(f/.012)^2) + 5.5e-5, with spring_curve 0 for the linear spring (P_priced
    cable(q, 2000, 0)) and model_d = .0011 (law.def default). rate = omega above far_newton."""
    f = set_N
    comp = 1. / spring + .5 * .0011 / math.sqrt(f) + .014 / (1 + (f / .012) ** 2) + .000055
    return dict(comp_m_per_N=comp, error_N=v_ff / (omega * comp), error_gf=v_ff / (omega * comp) / .00980665)


# ---- 3. dither -----------------------------------------------------------------------
def dither(force_N=3., newton_A=19.98667554963358, R=4.0, hz=239., hold_N=4.5,
           mpr=7.818269549921507e-05, stall_A=1.5, gearbox_kgmm=20., capstan=10.):
    """newton_A, mpr: P_priced law on development device 0 (evalx dump); R = 6 V / 1.5 A."""
    I = force_N / newton_A
    P = .5 * I * I * R
    I_hold = hold_N / newton_A
    P_hold = I_hold ** 2 * R
    peak_I = I_hold + I
    # gearbox output torque = contact force * mpr * capstan ratio (no efficiency credit)
    kgmm = 9.80665e-3
    tq_peak = (hold_N + force_N) * mpr * capstan / kgmm
    return dict(I_amp_A=I, I_rms_A=I / math.sqrt(2), copper_W=P, energy_J_per_h=P * 3600.,
                hold_dc_A=I_hold, hold_copper_W=P_hold, peak_A=peak_I,
                peak_fraction_of_stall=peak_I / stall_A,
                rms_total_A=math.sqrt(I_hold ** 2 + I * I / 2), min_A=I_hold - I,
                cycles_per_hour=hz * 3600., hours_to_1e7=1e7 / (hz * 3600.), hz=hz,
                gearbox_peak_kgmm=tq_peak, gearbox_fraction=tq_peak / gearbox_kgmm,
                audible="239 Hz lies inside the nominal 20 Hz-20 kHz hearing range; level unknown")


if __name__ == "__main__":
    out = dict(budget=budget(), authority={str(v): held_error(v) for v in (.001, .002, .004)},
               dither=dither())
    from .bench import OUT
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "hand.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
