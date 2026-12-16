"""Cycle budget of the mode 4 force law and candidate estimators (calculation).

Operation counts come from the instrumented C++ servo (precision.py counts,
revc/out/affordable/team/embedded/opcounts.json). Costs per operation are
cited where a datasheet gives them and marked ASSUMED otherwise. Nothing here
was measured on hardware; every result is a calculation to be replaced by a
DWT_CYCCNT (or equivalent) measurement on a real part.

Usage: python3 -B -m revc.force.affordable.team.embedded.cycles
"""
from __future__ import annotations
import json, math

# Operations per update, as written in C++ (constant subexpressions included).
INNER = dict(add=15, mul=32, div=2, sqrt=1, cmp=11, trig=2)                 # BLDC FOC step, counted
INNER_DC = dict(add=9, mul=24, div=2, sqrt=1, cmp=11, trig=0)               # brushed: no sin/cos (ASSUMED: minus axis and d-path, hand estimate)
OUTER_MEAN = dict(add=79, mul=83, div=18, sqrt=6, cmp=33, exp=3, tanh=1, cbrt=1.25)  # family 10 mean, counted
# Worst case: family-1 base plus two calls of length() (per-call cost from the
# family 10 minus family 1 difference divided by 1.25 calls): calculation.
OUTER_WORST = dict(add=98, mul=108, div=23, sqrt=8, cmp=35, exp=3, tanh=1, cbrt=2)
# Same law after obvious embedded rewrites: exp terms with constant arguments
# precomputed, length() replaced by a 64-entry table (interpolation 2 mul 3 add
# 1 cmp per call), tanh by a rational approximation (~4 mul 3 add 1 div).
OUTER_OPT = dict(add=60, mul=60, div=12, sqrt=3, cmp=33, exp=0, tanh=0, cbrt=0)

# Lean schedule (sim-validated, lean.py: 16 dev devices retention 0.964 = native):
# current loop 10 kHz, position/velocity part 5 kHz, force shaping 1 kHz.
# Measured mean ops per 5 kHz outer call (fast part + 1/5 of shaping), and a
# worst-case shaping call budgeted separately at 1 kHz.
OUTER_LEAN_MEAN = dict(add=36.5, mul=31.9, div=8.4, sqrt=1.1, cmp=17.6, exp=1.4, tanh=1.0, cbrt=.25)

# Supervisor per 50 us (Guard in sim/embedded.hpp): ~12 compares, 6 add, 4 mul.
GUARD = dict(add=6, mul=4, cmp=12)

# Candidate estimators (ops per evaluation) - calculations from their structure.
ESTIMATORS = {
    # 2-state Kalman/Luenberger observer for force and its rate: 2x2 matrix ops
    "observer_2state@4k": (dict(add=14, mul=16, cmp=0), 4000),
    # 4-state observer (position, velocity, force, friction): ~ n^2*4 MACs
    "observer_4state@4k": (dict(add=64, mul=72), 4000),
    # MLP 16-32-32-1 with tanh-free ReLU: 16*32+32*32+32 = 1568 MAC
    "mlp_16x32x32_relu@1k": (dict(add=1568, mul=1568, cmp=64), 1000),
    "mlp_16x32x32_relu@4k": (dict(add=1568, mul=1568, cmp=64), 4000),
    # MLP 8-16-1: 8*16+16 = 144 MAC
    "mlp_8x16_relu@4k": (dict(add=144, mul=144, cmp=16), 4000),
    # Slip detector: 2nd-order band-pass (5 MAC) + energy + threshold at 4 kHz
    "slip_bandpass@4k": (dict(add=6, mul=7, cmp=2), 4000),
    # Dither demodulation (lock-in at the dither frequency): 2 MAC + 2 LP filters
    "dither_lockin@4k": (dict(add=6, mul=8, trig=0), 4000),
}

# Cycle cost per operation. 'simple' factor multiplies add/mul/cmp to cover
# loads, stores, branches and dependency stalls in compiled code (ASSUMED 2.5).
MCU = {
    "stm32g431": dict(
        clock=170e6, cores=1, price_1k=3.80, price_1=5.63,
        add=1, mul=1, cmp=1, div=14, sqrt=14, simple=2.5,
        trig=30,       # CORDIC sin+cos per call incl. register access: ASSUMED, check RM0440
        exp=120, tanh=120, cbrt=150,   # newlib float: ASSUMED
        cite="Datasheet DS12589 (stm32g431cb.pdf) p.1: Cortex-M4+FPU 170 MHz, CORDIC, FMAC, 2x 4 Msps ADC; "
             "Cortex-M4 TRM r0p1 Table 7-1: VADD/VMUL/VCMP 1, VDIV/VSQRT 14 cycles; "
             "price LCSC C529356 fetched 2026-12-16: $5.63 (1+), $4.05 (260+), $3.80 (1040+)"),
    "rp2350": dict(
        clock=150e6, cores=2, price_1k=0.80, price_1=1.10,
        add=1, mul=1, cmp=1, div=15, sqrt=15, simple=2.5,
        trig=100, exp=120, tanh=120, cbrt=150,   # no CORDIC; libm float: ASSUMED
        cite="RP2350 datasheet: dual Cortex-M33 150 MHz with FPv5 single-precision FPU; "
             "VDIV/VSQRT.F32 occupy FPU 14 cycles + 1 result delay (M33 FPU timing section); "
             "price raspberrypi.com news 'RP2350 now available to buy': $0.80 (3,400 reel), $1.10 single"),
    "rp2040_float": dict(
        clock=133e6, cores=2, price_1k=0.70, price_1=1.00,
        add=71, mul=58, cmp=20, div=71, sqrt=63, simple=1.2,
        trig=582, exp=524, tanh=600, cbrt=600,
        cite="RP2040 datasheet Table 170 (bootrom V2/V3 average cycles): fadd 71, fmul 58, fdiv 71, "
             "fsqrt 63, fsin 577, fcos 587, fexp 524; cmp/tanh/cbrt ASSUMED; dual Cortex-M0+ 133 MHz; "
             "price raspberrypi.com: $0.70 (3,400 reel), $1.00 single"),
    "rp2040_fixed": dict(
        clock=133e6, cores=2, price_1k=0.70, price_1=1.00,
        add=1, mul=3, cmp=1, div=10, sqrt=40, simple=2.5,
        trig=40, exp=40, tanh=40, cbrt=60,
        cite="Per-signal scaled int32 fixed point: ASSUMED costs (32x32->64 needs ~3 M0+ multiplies; "
             "SIO hardware divider ~8 cycles - verify); tables for trig/exp/tanh/cbrt"),
    "esp32s3": dict(
        clock=240e6, cores=2, price_1k=2.08, price_1=3.09,
        add=1, mul=1, cmp=1, div=30, sqrt=30, simple=2.5,
        trig=100, exp=120, tanh=120, cbrt=150,
        cite="ESP32-S3 datasheet v1.x p.1-2: dual Xtensa LX7 up to 240 MHz, single-precision FPU; "
             "div/sqrt are software sequences on LX7 FPU: 30 cycles ASSUMED; "
             "price LCSC C2913194 (ESP32-S3R8) fetched 2026-12-16: $3.09 (1+), $2.08 (1000+)"),
    "ch32v203_soft": dict(
        clock=144e6, cores=1, price_1k=0.47, price_1=0.89,
        add=60, mul=50, cmp=20, div=120, sqrt=150, simple=1.2,
        trig=800, exp=800, tanh=800, cbrt=900,
        cite="QingKe V4B rv32imac, no FPU (openwch/ch32v20x README; datasheet core table, not opened); "
             "soft-float costs ASSUMED; price LCSC C3001172 fetched 2026-12-16: $0.89 (1+), $0.47 (1000+)"),
}


def step_cycles(ops, m):
    simple = (ops.get("add", 0) * m["add"] + ops.get("mul", 0) * m["mul"] +
              ops.get("cmp", 0) * m["cmp"]) * m["simple"]
    return (simple + ops.get("div", 0) * m["div"] + ops.get("sqrt", 0) * m["sqrt"] +
            ops.get("trig", 0) * m["trig"] + ops.get("exp", 0) * m["exp"] +
            ops.get("tanh", 0) * m["tanh"] + ops.get("cbrt", 0) * m["cbrt"])


ISR = 60          # cycles of interrupt entry/exit + ADC/timer register access per update: ASSUMED
UTIL = 0.6        # usable fraction of each core for hard real-time work: design choice


def finger_load(m, outer=OUTER_WORST, inner=INNER, f_in=20e3, f_out=4e3, extra=()):
    """Cycles per second for one finger."""
    c = (step_cycles(inner, m) + step_cycles(GUARD, m) + ISR) * f_in
    c += (step_cycles(outer, m) + ISR) * f_out
    for name in extra:
        ops, f = ESTIMATORS[name]
        c += step_cycles(ops, m) * f
    return c


def lean_load(m, extra=()):
    """Cycles/s per finger on the lean schedule (supervisor stays at 20 kHz)."""
    c = (step_cycles(INNER, m) + ISR) * 10e3 + (step_cycles(GUARD, m)) * 20e3
    c += (step_cycles(OUTER_LEAN_MEAN, m) + ISR) * 5e3 + step_cycles(OUTER_WORST, m) * 1e3  # conservative: worst shaping call on top of the mean
    for name in extra:
        ops, f = ESTIMATORS[name]
        c += step_cycles(ops, m) * f
    return c


def table():
    rows = []
    for name, m in MCU.items():
        for label, outer in (("as_written_worst", OUTER_WORST), ("optimized", OUTER_OPT)):
            for est in ((), ("observer_4state@4k", "slip_bandpass@4k", "dither_lockin@4k"),
                        ("observer_4state@4k", "slip_bandpass@4k", "mlp_16x32x32_relu@1k")):
                load = finger_load(m, outer, extra=est)
                cap = m["cores"] * m["clock"] * UTIL
                rows.append(dict(mcu=name, law=label, estimators="+".join(est) or "none",
                                 inner_cyc=round(step_cycles(INNER, m)),
                                 outer_cyc=round(step_cycles(outer, m)),
                                 load_Mcyc_s=round(load / 1e6, 2),
                                 fingers_per_mcu=math.floor(cap / load),
                                 usd_per_finger_1k=round(m["price_1k"] / max(1, math.floor(cap / load)), 2)
                                 if cap >= load else None))
    for name, m in MCU.items():
        for est in ((), ("observer_4state@4k", "slip_bandpass@4k", "mlp_16x32x32_relu@1k")):
            load = lean_load(m, est)
            cap = m["cores"] * m["clock"] * UTIL
            rows.append(dict(mcu=name, law="lean_10k_5k_1k", estimators="+".join(est) or "none",
                             inner_cyc=round(step_cycles(INNER, m)), outer_cyc=round(step_cycles(OUTER_LEAN_MEAN, m)),
                             load_Mcyc_s=round(load / 1e6, 2), fingers_per_mcu=math.floor(cap / load),
                             usd_per_finger_1k=round(m["price_1k"] / max(1, math.floor(cap / load)), 2)
                             if cap >= load else None))
    return rows


if __name__ == "__main__":
    from .elab import OUT
    rows = table()
    for r in rows:
        print(r)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "cycles.json").write_text(json.dumps(dict(rows=rows, cites={k: v["cite"] for k, v in MCU.items()}), indent=1))
