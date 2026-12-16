# Embedded implementation and protection (Investigator 11, slug `embedded`)

Status: IN PROGRESS, last update 16:55 EST 2026-12-16. Every number is labelled:
**calc** (hand or script calculation), **sim** (this repository's simulation),
**pub** (published datasheet, cited) or **price** (source price, URL and date).
There is no physical measurement of any design in this report.

## Conclusion (provisional)

1. **Compute is not what limits a cheap finger; the loop rate is.** The mode 4
   force law as tuned needs its outer (force) update at about 4 kHz. At 2 kHz it
   already loses tasks and at 1 kHz it collapses (sim, section 4). With that
   rate fixed, one finger costs about 10–25 million CPU cycles per second on a
   part with a single-precision floating-point unit (FPU) (calc, section 2). An
   STM32G431 (about $3.80 at 1k, price) or an RP2350 (about $0.80, price) has
   compute for 4–14 fingers. Timers, ADC channels and encoder inputs limit them
   first.
2. **Parts without an FPU cannot run the law in floating point.** On an RP2040 or
   CH32V203 it would need roughly 170–220 million cycles per second per finger
   (calc), far above one core. They are usable only with a fixed-point rewrite
   in which each signal gets its own scaling. One global Q format in SI units
   is not enough (section 3).
3. **Float32 is enough (pending sim confirmation, section 3).**
4. **Protection.** In the simulator a supervisor, written outside any learned
   code, bounds the learned correction. It also latches cutoff on permission
   loss and needs a manual restart (section 6, results pending).

## Terms

- **Inner loop / current loop.** The fast loop that sets motor voltage so the
  measured phase current follows a requested current. Here it runs every 50 µs
  (20 kHz) and includes field-oriented control (FOC) sine/cosine for a brushless
  motor.
- **Outer loop / force law.** The mode 4 "shaped" law in
  `revc/force/affordable/sim/motion.inc`. It turns force error into a moving
  reference position, with a speed cap near contact. It runs every `outer`
  inner updates (default 5, so 4 kHz).
- **FPU.** Floating-point hardware. A Cortex-M4F or M33 FPU handles 32-bit
  floats only, so `double` arithmetic falls back to slow software.
- **Fixed point.** Integers with an implied binary point. Q*m*.*n* means *m*
  integer bits and *n* fractional bits.
- **Supervisor (guard).** Independent code that can veto, clamp or replace the
  controller's output. It never learns.

## 1. Operation count of the mode 4 control step

Method (sim + calc). I copied the frozen bench into `team/embedded/sim/` and
rewrote the servo (`EServo` in `sim/embedded.hpp`) on a scalar type `N`
(`sim/num.hpp`). `N` counts every operation and can round each result to
float32 or fixed point. With rounding off, the rewritten servo reproduces the
frozen bench **bit for bit**: the maximum difference is 0.0 in contact force,
current, estimate and position. Checked on 2 devices × families 1, 4, 5 and 10,
and kept as the test `Identity`. The counts are therefore counts of the real
law, not of a paraphrase.

Operations per update, as written. Constant subexpressions are included,
because a compiler would hoist some of them.

| Update | rate | add | mul | div | sqrt | cmp | sin/cos | expm1 | tanh | cbrt |
|---|---|---|---|---|---|---|---|---|---|---|
| Inner (FOC current PI), counted, all families | 20 kHz | 15 | 32 | 2 | 1 | 11 | 2 | 0 | 0 | 0 |
| Outer, family 1 Touch mean | 4 kHz | 47.7 | 41.7 | 10.4 | 2.0 | 28.5 | 0 | 3 | 1 | 0 |
| Outer, family 10 Track mean | 4 kHz | 78.8 | 82.7 | 18.2 | 5.7 | 33.3 | 0 | 3 | 1 | 1.25 |
| Outer, worst case (calc: base plus two `length()` calls) | 4 kHz | 98 | 108 | 23 | 8 | 35 | 0 | 3 | 1 | 2 |
| Outer, rewritten for embedded (calc) | 4 kHz | 60 | 60 | 12 | 3 | 33 | 0 | 0 | 0 | 0 |

The inner count was checked by hand against the source, line by line (test
`OpCount`, tolerance exact). The "rewritten" row assumes three changes, none of
them tested in the simulator yet:

- Two of the three `expm1` calls have constant arguments, so they can be
  precomputed.
- `length()`, the nominal compression map with a cube root and Newton steps, is
  a fixed function of force for each device, so a 64-entry table can replace
  it.
- `tanh` gets a rational approximation.

Data: `revc/out/affordable/team/embedded/opcounts.json`.

## 2. Processor options and loop rate

Cycle model (calc, `team/embedded/cycles.py`):

    cycles = 2.5 × (add + mul + cmp) + div·c_div + sqrt·c_sqrt + Σ special·c_special

per update. Add 60 cycles of interrupt overhead per update (assumed), plus a
supervisor of about 22 simple operations per inner update. Usable capacity is
taken as 60% of each core. That figure is a design choice that leaves room for
communications and jitter.

Per-operation costs:

- **STM32G431** (pub). Cortex-M4 TRM r0p1, Table 7-1: VADD, VMUL and VCMP take 1
  cycle; VDIV and VSQRT take 14. Datasheet DS12589 p. 1: 170 MHz, CORDIC
  (hardware trigonometry), FMAC, two 4 Msps 12-bit ADCs. The cost of a CORDIC
  sin+cos call (30 cycles) is assumed.
- **RP2350** (pub). RP2350 datasheet, M33 FPU timing section: VDIV and VSQRT
  occupy the FPU for 14 cycles plus one cycle of result delay. Dual Cortex-M33
  at 150 MHz.
- **RP2040** (pub). RP2040 datasheet Table 170, bootrom float, average cycles:
  fadd 71, fmul 58, fdiv 71, fsqrt 63, fsin 577, fcos 587, fexp 524. Dual M0+ at
  133 MHz, no FPU.
- **ESP32-S3** (pub). Datasheet: dual Xtensa LX7 at 240 MHz with a
  single-precision FPU. The 30-cycle divide is assumed.
- **CH32V203** (secondary source, unverified). QingKe V4B rv32imac with no FPU,
  per the openwch/ch32v20x README. Soft-float costs are assumed.

Libm costs for `exp`, `tanh` and `cbrt` (120–150 cycles with an FPU) are
**assumed** and must be measured with a cycle counter on real parts.

Each row assumes 20 kHz current loop and 4 kHz force law:

| MCU | inner cyc | outer cyc (worst, as written) | Mcyc/s per finger (law only) | fingers/MCU at 60% | price | $/finger compute |
|---|---|---|---|---|---|---|
| STM32G431 | 247 | 1,816 | 14.8 | 6 (10 rewritten) | $3.80 @1040+, $5.63 @1 (LCSC C529356, fetched 2026-12-16) | 0.63 (0.38) |
| RP2350 (2 cores) | 390 | 1,848 | 17.7 | 10 (14) | $0.80 reel, $1.10 single (raspberrypi.com news "RP2350 now available to buy") | 0.08 |
| ESP32-S3 (2 cores) | 435 | 2,312 | 20.5 | 14 (19) | $2.08 @1000+, $3.09 @1 (LCSC C2913194, fetched 2026-12-16) | 0.15 |
| RP2040 float (2 cores) | 5,138 | 22,215 | 215 | **0** | $0.70 reel (raspberrypi.com) | n/a |
| RP2040 fixed point, per-signal scaling (assumed costs) | 445 | 1,972 | 19.7 | 8 | $0.70 | 0.09 |
| CH32V203 soft float | 5,254 | 23,336 | 219 | **0** | $0.47 @1000+, $0.89 @1 (LCSC C3001172, fetched 2026-12-16) | n/a |

Adding a 4-state observer, a slip band-pass detector and a dither lock-in at
4 kHz adds about 1.7 Mcyc/s on the G431 (calc). Adding a 16-32-32-1 ReLU
network (1,568 multiply-accumulates) at 1 kHz adds about 8 Mcyc/s. At 4 kHz it
would add about 31 Mcyc/s, which is still within one G431 per 2–3 fingers.
Small neural estimators are **not** compute-bound on an FPU part at ≤1 kHz.

**What this does not cover.** Peripheral counts usually bind first and are
treated only roughly in section 5. So are memory, flash wait states (the G431
runs from flash with an accelerator), bus contention, cache effects on the
ESP32-S3, radio and RTOS interference, and the real cost of libm. The figures
are a screen, not a firmware measurement.

## 3. Numerical precision: float64 vs float32 vs fixed point (closed loop)

Pending: closed-loop run of `precision.py score 8`. See also the test
`Precision`. The hand calculation: float32 relative rounding is 2^-24 = 6e-8.
At 4 N that is 2.4e-7 N, four decades below the 0.25 gf (2.45 mN) family 3
tolerance. Expected risks are time and angle stored as large floats, and tiny
SI constants in fixed point. One example is `f/9e8` in `length()`, which is
below Q15.16 resolution.

## 4. Sampling, latency and jitter

**Outer-loop rate (sim, frozen bench, gm28 `cheap()` mode 4, 8 development
devices, gains not retuned, current loop at 20 kHz, force sensor at 4 kHz).**
The reference successes per family were 8, 8, 4, 8, 6 and 8 (families 1, 2, 3,
4, 5, 10).

| outer rate | mean retention | successes per family 1/2/3/4/5/10 |
|---|---|---|
| 4 kHz (default) | 0.958 | 8/8/4/8/6/8 |
| 2 kHz | 0.875 | 8/7/4/6/6/7 |
| 1 kHz | 0.29 | 8/6/0/0/0/0 |
| 500 Hz | 0.0 | 0 everywhere |
| 250 Hz | 0.0 | 0 everywhere |

Interpretation. The 16,000 N/m reference stiffness and the damping were tuned
at 4 kHz. Slower updates with the same gains destabilize contact. Whether a
retuned law works at 1 kHz is **not tested**. That question belongs to the
control investigator. Until it is answered, any hardware must sustain a 4 kHz
force update with a fresh force sample. Data:
`revc/out/affordable/team/embedded/rates_gm28_law_n8.json`.

Pending: current-loop rate (10 and 5 kHz), outer jitter (50–200 µs) and force
sample latency (0.1–1 ms) screens (`timing.py`).

## 5. Architecture: one MCU per finger, shared MCU, FPGA

Pending detailed text.

## 6. Protection: permission, cutoff, bounded residual, fallback, restart

Design implemented in `sim/embedded.hpp` (`Guard`, `ECandidate`).

- **Permission.** An enable input independent of the controller. When it is
  absent, the drive is inhibited in the same 50 µs step. Restoring it does
  **not** restart the drive. Only an explicit manual restart event re-creates
  the servo, with fresh state and re-anchored encoder.
- **Power cutoff.** Inhibit latches on any of: sensed force above
  `force_limit` (6 N); current-implied force above 1.5 × `force_limit`; or
  permission loss. The plant's own hardware trips stay in place: over-current
  at 1.08 A for gm28, and the heat budget.
- **Bounded correction authority.** A learned correction is clamped to
  ±`residual_limit` (0.02 A, about 0.23 N at 11.3 N/A) and rate-limited to
  20 A/s. A nonfinite value, or one pinned at the bound for 50 ms, disables the
  learner (latched). Control continues on the conventional law.
- **Sensor plausibility and fallback.** The force sample triggers a fallback in
  four cases:
  - it is stale by more than 4 ms;
  - it jumps by more than 0.8 N between samples, or leaves the range
    [−0.5, 9] N;
  - it shows 8 identical codes in a row (a live bridge always shows noise);
  - it disagrees with the current-implied force by more than 2.5 N for 30 ms.

  The fallback is a plain current hold at the servo request from about 25 ms
  before the fault, bounded to ±0.30 A. It runs outside any learning and is
  latched until manual restart.

Pending: fault injection results (`protect.py`) and regression tests.

## Failed hypotheses

- "A 1 kHz force loop is enough for a cheap MCU" (sim): false for the current
  mode 4 gains (retention 0.29 at 1 kHz).

## Reproduction

Pending full list. See section headers.

## What this does not cover

Pending.
