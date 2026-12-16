# Embedded implementation and protection (Investigator 11, slug `embedded`)

Status: last update 17:25 EST 2026-12-16. Every number is labelled:

- **calc**: a hand or script calculation;
- **sim**: this repository's simulation;
- **pub**: a published datasheet, cited;
- **price**: a source price, with URL and date.

There is no physical measurement of any design here. "Retention" is the
protocol's fraction of the reference's successes that the candidate also
completes, averaged over families 1–5 and 10 (the only families in the frozen
bench). Every population below has fewer than 24 reference successes in One
gram (family 3), so that family is **unresolved** in the protocol's sense.

## Conclusion

**The controller computer is not what stops a $150 (or $50) finger.** In the
simulation, the mode 4 force law runs unchanged in single-precision float
(float32) on a lean schedule:

- current loop at 10 kHz;
- encoder position/velocity loop at 5 kHz;
- force-shaping part at 1 kHz;
- force sensor at 1 kSPS;
- an independent supervisor.

On 16 development devices this gave retention 0.964, the same as the
unmodified bench (0.964) (sim). On 16 tune devices it gave 0.907, against 0.889
for the unmodified bench (sim). The schedule needs about 10 million cycles per
second (Mcyc/s) per finger on a Cortex-M4F/M33-class part (calc). That fits
about 10 fingers on one STM32G431 ($3.80 at 1k, price) or about 16 on one
RP2350 ($0.80 reel, price), counting compute only. Compute is **<$0.40 per
finger** and cannot decide a price tier.

**What does constrain hardware (sim):**

1. Only the encoder position/velocity loop is time-critical. It needs ≥2–5 kHz
   and encoder data no older than ~400 µs. At 800 µs retention falls to 0.85;
   at 1.6 ms, to 0.10.
2. The current loop can drop to 5–10 kHz.
3. The force sensor can be slow and late: 0.5–1 kSPS and up to 2 ms latency
   cost nothing measurable.
4. A part without a floating-point unit (FPU), such as the RP2040 or CH32V203,
   needs 135–220 Mcyc/s per finger in software float (calc). That is about one
   finger per RP2040 and none on a CH32V203. A fixed-point rewrite needs
   per-signal scaling. Every single global Q format in SI units failed in
   closed loop: retention 0.0–0.21 (sim).

**Protection works for gross faults, not for precision (sim).** A supervisor
outside any learned code (`Guard`) handled the following faults:

| Fault | Protected result |
|---|---|
| Wrong learned correction (±2 A, 1 A square wave, NaN) | Task success equal to fault-free (7/8). Unprotected: 24/24 electrical trips or crashes. |
| Force-sensor offset ±3 N, frozen converter, dropout | Caught within 0–4 ms (1 kSPS: 0–8 ms) |
| Permission loss | Drive inhibited in the same 50 µs step, zero supply energy afterwards; restart only by explicit reset |

It has two blind spots:

- Sensor offsets below ~0.6–0.9 N are indistinguishable from friction when
  checked against motor current. On geared drives (newton_A ≈ 90 N/A with
  dither) the current check is blind below ~11 N.
- A frozen encoder was caught only after 44–124 ms by the current check. The
  force peak (5.5–5.9 N) stayed under the 6 N cutoff only because of where the
  cutoff was set. **Fixed at 17:20:** an identical-encoder-code check (3 ms)
  now cuts the drive in 2.9 ms. Peak force after the fault stays at the
  commanded 1.0 N (Hold) or 4.0 N (Squeeze), with 0 false alarms in 40
  fault-free runs. This relies on the encoder showing more than 1 LSB of noise,
  as the sim's encoder does (longest fault-free identical run 0.8 ms). A real
  quiet encoder would need verification on the station.

So an affordable finger needs its **force sensor to be trustworthy by
construction or by redundancy**. Current-based checks cannot supply that on
cheap geared drives.

## Terms

- **Inner loop / current loop.** Sets motor voltage so the measured phase
  current follows a requested current. It runs every 50 µs (20 kHz) in the
  bench and includes field-oriented control (FOC) sine/cosine for brushless
  motors.
- **Outer loop / force law.** The mode 4 "shaped" law
  (`revc/force/affordable/sim/motion.inc`). It moves a virtual reference
  position at a rate set by force error, with a speed cap near contact, and
  pulls the encoder position toward it with a 16,000 N/m virtual spring plus
  damping. Default: every 5 inner updates, i.e. 4 kHz.
- **Split rate (new here).** Only the encoder position/velocity part runs at
  the fast outer rate. The expensive force-shaping part, which includes the
  compression-map feedforward, runs every `force_div` outer updates.
- **FPU.** Floating-point hardware. Cortex-M4F and M33 FPUs handle float32
  only. `double` falls back to slow software.
- **Fixed point.** Integers with an implied binary point. Q*m*.*n* has *m*
  integer and *n* fractional bits.
- **Supervisor (guard).** Code that can clamp, replace or cut off the
  controller's output and never learns.

## 1. Operation count of the mode 4 control step (sim + calc)

I copied the frozen bench into `team/embedded/sim/` and transcribed the
servo onto a scalar type `N` (`sim/num.hpp`, `sim/embedded.hpp: EServo`). `N`
counts each operation and can round every result to float32 or fixed point.
With rounding off, the transcription reproduces the frozen bench **bit for
bit**: maximum difference 0.0 in contact force, current, estimate and
position. The test `test_embedded.Identity` checks this. The counts are
therefore counts of the real law.

Operations per update, as written. Constant subexpressions are included,
because a compiler would hoist some of them.

| Update | rate | add | mul | div | sqrt | cmp | sin/cos | expm1 | tanh | cbrt |
|---|---|---|---|---|---|---|---|---|---|---|
| Inner (FOC current PI), every call | 20 kHz | 15 | 32 | 2 | 1 | 11 | 2 | 0 | 0 | 0 |
| Outer, family 1 mean | 4 kHz | 47.7 | 41.7 | 10.4 | 2.0 | 28.5 | 0 | 3 | 1 | 0 |
| Outer, family 10 mean | 4 kHz | 78.8 | 82.7 | 18.2 | 5.7 | 33.3 | 0 | 3 | 1 | 1.25 |
| Outer worst case (calc: family-1 base + two `length()` calls) | 4 kHz | 98 | 108 | 23 | 8 | 35 | 0 | 3 | 1 | 2 |
| Outer on the lean schedule, mean per call (sim count) | 5 kHz | 36.5 | 31.9 | 8.4 | 1.1 | 17.6 | 0 | 1.4 | 1.0 | 0.25 |

The inner count matches a line-by-line hand count of `EServo::control`
exactly (`test_embedded.OpCount`). An "optimized" outer budget assumes three
untested rewrites, worth roughly 60 add, 60 mul, 12 div and 3 sqrt:

- precompute the two `expm1` terms whose arguments are constant;
- replace `length()` with a 64-entry table;
- use a rational approximation for `tanh`.

Data: `revc/out/affordable/team/embedded/opcounts.json`,
`lean_development_n16.json`.

## 2. Processor options and cycle budget (calc)

Model (`team/embedded/cycles.py`):

    cycles = 2.5 × (add + mul + cmp) + c_div·div + c_sqrt·sqrt + Σ c_special·special

per update, plus 60 cycles of interrupt overhead per update (assumed) and a
supervisor of ~22 simple operations every 50 µs. The 2.5 factor for loads,
stores and stalls is assumed. Usable capacity is 60% of each core, a design
choice that leaves room for communication and jitter.

Per-operation costs, by source:

- **Cortex-M4 TRM r0p1, Table 7-1** (pub): VADD, VMUL, VCMP 1 cycle; VDIV,
  VSQRT 14.
- **RP2350 datasheet, Cortex-M33 FPU timing section** (pub): VDIV/VSQRT.F32
  occupy the FPU for 14 cycles plus 1 cycle of result delay.
- **RP2040 datasheet, Table 170, bootrom V2/V3 average cycles** (pub): fadd 71,
  fmul 58, fdiv 71, fsqrt 63, fsin 577, fcos 587, fexp 524.
- **Assumed, to be measured with a cycle counter:**
  - CORDIC sin+cos call on the G431: 30 cycles;
  - libm exp, tanh, cbrt with an FPU: 120–150 cycles;
  - ESP32-S3 divide: 30 cycles;
  - CH32V203 soft float: 50–120 cycles per basic operation;
  - RP2040 fixed-point costs.

Core facts:

- **STM32G431** (pub). DS12589 p. 1: Cortex-M4+FPU at 170 MHz, CORDIC, FMAC,
  two 4 Msps 12-bit ADCs, 4 comparators, 3 op-amps, two advanced motor timers
  (TIM1, TIM8).
- **RP2350** (pub). Datasheet: dual Cortex-M33 at 150 MHz with an FPv5
  single-precision FPU, 24 PWM channels, 12 PIO state machines, ADC with 4 (QFN-60)
  or 8 (QFN-80) inputs. I did not check the RP2350 ADC rate; the 500 ksps
  figure below is the RP2040's.
- **RP2040** (pub). Datasheet: dual M0+ at 133 MHz, no FPU, 16 PWM channels,
  8 PIO state machines, 500 ksps ADC.
- **ESP32-S3** (pub). Datasheet: dual LX7 at 240 MHz with a single-precision
  FPU.
- **CH32V203** (secondary source, unverified). QingKe V4B rv32imac, no FPU
  (openwch/ch32v20x README). I did not open the WCH datasheet.

Prices (price, fetched 2026-12-16):

| Part | Source | Price |
|---|---|---|
| STM32G431CBU6 | LCSC C529356 | $5.63 @1, $4.05 @260, $3.80 @1040 |
| RP2350A | raspberrypi.com news "RP2350 now available to buy" | $0.80 reel, $1.10 single |
| RP2040 | same source | $0.70 reel, $1.00 single |
| ESP32-S3R8 | LCSC C2913194 | $3.09 @1, $2.08 @1000 |
| CH32V203C8T6 | LCSC C3001172 | $0.89 @1, $0.47 @1000 |
| iCE40UP5K-SG48I | LCSC C2678152, search snapshot, not re-fetched | about $4.79 at reel quantity |

Two search snippets disagreed with the live LCSC pages. G431 snippets showed
about $2.13; the live page shows $5.63. I used the live pages.

| MCU | schedule | inner cyc | outer cyc | Mcyc/s per finger | fingers/MCU (compute) | $/finger compute @1k |
|---|---|---|---|---|---|---|
| STM32G431 | bench 20k/4k, worst as written | 247 | 1,816 | 14.8 | 6 | 0.63 |
| STM32G431 | lean 10k/5k/1k | 247 | 674 | 9.7 | 10 | 0.38 |
| RP2350 (2 cores) | lean | 390 | 683 | 11.2 | 16 | 0.05 |
| ESP32-S3 (2 cores) | lean | 435 | 826 | 12.8 | 22 | 0.09 |
| RP2040 soft float | bench | 5,138 | 22,215 | 215 | **0** | n/a |
| RP2040 soft float | lean | 5,138 | 7,902 | 136 | 1 | 0.70 |
| RP2040 fixed point (assumed costs) | lean | 445 | 614 | 11.9 | 13 | 0.05 |
| CH32V203 soft float | lean | 5,254 | 8,282 | 137 | **0** | n/a |

**Estimators** (calc, from their structure, `cycles.ESTIMATORS`):

- A 4-state observer, a slip band-pass detector and a dither lock-in at 4 kHz
  add ~1.7 Mcyc/s on the G431.
- A 16-32-32-1 ReLU network (1,568 multiply-accumulates) adds ~8 Mcyc/s at
  1 kHz and ~31 Mcyc/s at 4 kHz.
- With observer, slip detector and network at 1 kHz, the lean G431 load is
  19 Mcyc/s: 5 fingers per G431, or 8 per RP2350.

Small learned estimators are not compute-bound on an FPU part at ≤1 kHz.

**Not covered:** flash wait states, bus contention, cache misses (ESP32-S3),
radio or RTOS interference, the real libm costs, and peripheral limits (see
section 5). This is a screen, not a firmware measurement.

## 3. Numerical precision in closed loop (sim)

The servo arithmetic was emulated per operation (`precision.py`, 8
development devices, gm28 `cheap()` mode 4, frozen plant). Deviation is RMS
and maximum difference in **true** contact force against the double-precision
run, on 4 devices.

| Arithmetic | retention | successes 1/2/3/4/5/10 | RMS diff (Hold / Squeeze / Track) | max diff |
|---|---|---|---|---|
| double (native) | 0.958 | 8/8/4/8/6/8 | – | – |
| float32 | 0.958 | 8/8/4/8/6/8 | 0.10 / 0.24 / 0.25 mN | 3.6 mN |
| float32 with absolute angle in float | 0.958 | 8/8/4/8/6/8 | 0.10 / 0.22 / 0.24 mN | 3.7 mN |
| global Q7.24 | 0.17 | 7/1/0/0/0/0 | 316 / 280 / 318 mN | 1.26 N |
| global Q11.20 | 0.21 | 8/2/0/0/0/0 | 202 / 137 / 202 mN | 0.74 N |
| global Q15.16 | 0.00 | 0/0/0/0/0/0 | 208 / 374 / 219 mN | 2.16 N |

Hand calculation (`test_hand.GlobalFixedPoint`, `test_embedded.Precision`).
Float32 relative rounding is 2^-24 ≈ 6e-8, i.e. 2.4e-7 N at 4 N. That is
four decades below the 2.45 mN (0.25 gf) family 3 tolerance, so float32 should
be invisible, and it is: the observed 0.25 mN RMS is closed-loop amplification
of rounding, still 10× below tolerance.

The fixed formats fail for range or resolution:

- Q7.24 cannot hold reference_k = 16,000 N/m or the 9e8 and 2.7e9 constants
  in `length()`. It saturated 10.5 times per outer update (sim count).
- Q15.16 resolves 1.5e-5. That is coarser than the 1.46e-6 m encoder step
  (0.0038 m/rad × 3.83e-4 rad).

The law spans ~1e-6 m positions to ~1e9 constants, about 50 bits of dynamic
range. **Use float32, or fixed point with per-signal scaling.** The latter
means µm, mN, tables for `length()`, and integer encoder counts. I did not
build or test it.

**Not covered.** Long runs where the absolute angle grows. Each run is under
2 s. At 1e5 rad, a float32 angle has 6e-3 rad ulp, i.e. 23 µm of position
(calc), so keep encoder counts as integers. Also not covered: compiler
reassociation, FMA contraction and libm differences.

## 4. Sampling, latency and jitter (sim)

All rows use gm28 `cheap()` mode 4 on 8 development devices. Reference
successes per family 1/2/3/4/5/10 are 8/8/4/8/6/8. The baseline is 0.958 with
the same per-family counts.

| Change (everything else default) | retention | successes 1/2/3/4/5/10 | file |
|---|---|---|---|
| whole outer law at 2 kHz (gains unchanged) | 0.875 | 8/7/4/6/6/7 | rates_gm28_law_n8 |
| whole outer law at 1 kHz | 0.29 | 8/6/0/0/0/0 | " |
| whole outer law at 500 Hz, 250 Hz | 0.0 | 0 | " |
| same, velocity filter rescaled: 2 kHz | 0.917 | 8/8/3/8/6/8 | rescale_n8 |
| same, rescaled: 1 kHz | 0.81 | 8/7/1/7/5/8 | " |
| same, rescaled: 500 Hz | 0.55 | 8/7/1/4/1/4 | " |
| current loop 10 kHz (outer 5 kHz) | 0.958 | 8/8/3/8/6/8 | timing_inner_n8 |
| current loop 5 kHz (outer 5 kHz) | 0.958 | 8/8/4/8/6/8 | " |
| outer update jitter 0–50 / 0–100 / 0–200 µs | 0.958 each | One gram 3, 4, 3 | timing_jitter_n8 |
| force shaping at 2 kHz / 1 kHz / 500 Hz / 250 Hz (position loop 4 kHz) | 0.958 each | One gram 4, 4, 3, 3 | timing_split_n8 |
| force shaping 1 kHz + sensor 1 kSPS; 500 Hz + 500 SPS | 0.958 each | One gram 3 | " |
| force shaping at 200 Hz / 100 Hz (position loop 4 kHz) | 0.958 / 0.931 | One gram 3 / 3, Squeeze 6 / 5 | timing_slow_n8 |
| force sample 0.1 / 0.25 / 0.5 / 1 / 2 ms late | 0.958 each | One gram 4, 4, 3, 3, 3 | latency_n8 |
| force sensor output 2 kSPS / 1 kSPS (law 4 kHz) | 0.958 | One gram 3 | " |
| encoder data age 200 / 400 µs (default 100) | 0.958 | One gram 3 / 4 | " |
| encoder data age 800 µs | 0.847 | 8/7/3/6/5/7 | " |
| encoder data age 1.6 ms | 0.10 | 0/3/0/1/0/1 | " |
| encoder sampled at 5 kHz / 2 kHz (default 10 kHz) | 0.958 / 0.917 | One gram 3 / 3 | " |
| outer update dropped (deadline miss) 1% / 5% of periods | 0.958 / 0.958 | One gram 4 / 3 | timing_skip_n8 |
| outer update dropped 20% / 50% | 0.875 / 0.33 | 8/8/1/8/6/8; 4/3/0/5/0/4 | " |
| lean10k with 5% / 20% dropped | 0.958 / 0.917 | One gram 3 / 2 | " |

**Lean schedules confirmed on more devices** (sim, `lean.py`).
"lean10k" means:

- float32 arithmetic;
- current loop 10 kHz;
- position loop 5 kHz;
- force shaping 1 kHz;
- force sensor 1 kSPS;
- supervisor on.

| Population | arm | retention | successes 1/2/3/4/5/10 (ref) |
|---|---|---|---|
| 16 development | native bench | 0.964 | 16/16/8/16/13/16 (16/16/7/16/14/16) |
| 16 development | lean10k | **0.964** | 16/16/7/16/13/16 |
| 16 development | lean10k with 4 kSPS sensor | 0.988 | 16/16/8/16/13/16 |
| 16 development | lean5k (current 5 kHz) | 0.940 | 16/16/6/16/13/16 |
| 16 tune | native bench | 0.889 | 16/16/5/16/13/16 (16/16/9/16/13/16) |
| 16 tune | lean10k | **0.907** | 16/16/5/16/13/16 |
| 8 development, hpcb gearmotor with dither | native / lean10k | 0.958 / 0.958 | identical |
| 8 development, micro gearmotor with dither | native / lean10k | 0.958 / 0.958 | identical |
| 16 development, N20 10:1 + 10:1 capstan, dither 3 N, rigid stick (motors' model, `n20.py`) | native / lean10k / lean5k | 0.964 / 0.964 / 0.964 | 16/16/8/16/13/16 for all three |

**Hand calculations and what they explain** (`hand.py`, `test_hand.py`).

**Outer-rate collapse.** The velocity estimate is an exponential average with
alpha = 0.18 fixed *per update*. Its time constant is τ = −T/ln(1−alpha):
1.39 ms at 4 kHz, 5.6 ms at 1 kHz. At ω_n = √(16,000/0.218) = 271 rad/s, the
damping lags by φ = atan(ω_n τ) + 1.5 ω_n T, and the effective damping ratio is
ζ cos φ:

| outer rate | ζ_eff, alpha fixed | ζ_eff, alpha rescaled |
|---|---|---|
| 4 kHz | 0.68 | 0.68 |
| 2 kHz | 0.52 | 0.64 |
| 1 kHz | 0.18 | 0.56 |
| 500 Hz | −0.31 | 0.33 |

The test fails if ζ_eff ≥ 0.5 ever goes with simulated retention < 0.8, or
ζ_eff < 0.2 with retention > 0.3. All 8 points pass. Rescaling alpha alone
recovers 1 kHz to 0.81. The remaining loss (One gram, Squeeze) would need a
retune, which is not attempted here.

**Current-loop rate.** The PI gain is min(0.36/h, 2π·3500) rad/s, giving
7,200, 3,600 and 1,800 rad/s at 20, 10 and 5 kHz. That is 26.6×, 13.3× and 6.6×
the position loop's 271 rad/s. The ≥5× cascade rule predicts no loss, and the
sim agrees (`test_hand.CurrentLoopSeparation`).

**Split-rate margin.** The force-shaping loop behaves like an integrator
with gain ≈ omega = 95 rad/s, because comp ≈ 1/stiffness. Holding its output
for T adds ~1.5 T of delay. Phase margin = 90° − 95 · 1.5 T:

| shaping rate | 2 kHz | 1 kHz | 500 Hz | 250 Hz | 200 Hz | 100 Hz |
|---|---|---|---|---|---|---|
| margin | 86° | 82° | 74° | 57° | 49° | 8° |

Every rate with margin ≥ 45° kept retention ≥ 0.9 in sim
(`test_hand.SplitRate`). At 100 Hz the calc predicts near-instability, but sim
kept 0.93 and lost only one Squeeze. The calc is conservative there,
plausibly because of the lower near-contact rate (60 rad/s) and the comp
clamp. (A 50 Hz attempt was rejected as an invalid parameter, force_div > 64,
and is not a result.)

**Gap: encoder delay.** The same damping model predicts only a 25° extra lag at
1.6 ms (ζ_eff ≈ 0.48), yet the sim collapses to 0.10. A contact-loaded mode
above 271 rad/s is the suspected cause (the face and cable stiffen the loop).
It is not verified. **Treat encoder age ≤400 µs as an empirical limit without a
hand-calculation explanation.**

Dropped updates were emulated naively: the next update still assumes the
nominal period, so its velocity estimate doubles. Firmware that timestamps its
updates should do better. That was not tested.

**Not covered:** family 8 obstruction, where the manip investigator found
detection latency binds; long-term clock drift; bus errors and lost packets.

## 5. Architecture: one MCU per finger, shared MCU, FPGA (calc + pub)

The sim says a finger needs:

- encoder ≥5 kHz with ≤400 µs age;
- current sensing and PWM update at ≥10 kHz (5 kHz loses One gram);
- a force channel at ≥0.5–1 kSPS with ≤2 ms latency;
- about 10 Mcyc/s of FPU compute.

| Option | Compute (calc) | What binds first (pub/calc) | Cost per finger (price + assumed) | Fault containment |
|---|---|---|---|---|
| One MCU per finger, RP2350A + QSPI flash | 11 of ~180 usable Mcyc/s | nothing in compute; ADC has 4 inputs, enough for one motor | $0.80 MCU + ~$0.6 flash, crystal, regulator (assumed) ≈ $1.5–2 | best: a crash loses one finger; local short current-sense wiring |
| One MCU per finger, STM32G431 | 10 of 102 | – | $3.80–5.63 + ~$0.4 ≈ $4.2–6 | best; comparators and timer break inputs allow a hardware over-current cutoff (feature listed on DS12589 p. 1; break wiring per RM0440 **not verified**) |
| Shared G431 per 4 fingers | 39 of 102 | timers: TIM1, TIM8 + 3 general-purpose 4-channel timers ≈ 5 three-phase motors; ADC channels 2 per BLDC; motors' carriers must be aligned for synchronous sampling | ~$1–1.5 | one MCU fault stops 4 fingers. Needs per-bridge hardware enable and watchdog |
| Shared RP2350B per 8 fingers | 89 of 180 | 24 PWM = 8 BLDC; only 8 ADC inputs, sequential (RP2350 rate not checked; RP2040 is 500 ksps), so 2 currents × 8 motors does not fit. Needs single-shunt, driver-side sensing or an external ADC | ~$0.15 + external ADC | as above, over 8 fingers |
| FPGA (iCE40UP5K or the project's ECP5) | current loops in parallel logic: ARCHITECTURE.md budgets 8 µs per axis at 72 MHz | div, sqrt, cbrt and tanh in the force law need a soft CPU (no FPU → RP2040 problem) or scaled fixed point; 5.3k LUTs and 8 multipliers on iCE40UP5K (board/decisions.md) | ~$4.8 FPGA + MCU for the law | deterministic timing, hardware veto independent of software |

**Recommendation for an affordable finger (calc, not a commitment):**

- Use a Cortex-M33/M4F MCU per finger, or per pair of fingers on one link
  board, for current, position and force-law loops.
- Use a shared 1–4 kSPS multichannel bridge ADC over SPI for force.
- Put permission and over-current cutoff in hardware (a gate-driver enable
  chain plus a comparator or driver fault pin), outside the MCU.
- Keep the FPGA where it already exists (Rev A/B). For the cheap finger it adds
  cost without solving the divide and square-root problem.

Compute cost is <$0.40 per finger in every viable option. Connectors, wiring
and current sensing dominate the electronics delta. Those are econ's numbers,
not mine.

**Observability budget (calc).** A diagnostic trace per finger holds eight
float32 channels: force reading, request, phase current, position, velocity,
learned correction, supervisor state and temperature. That is 32 bytes per
sample:

| Rate | Per finger | 8 fingers |
|---|---|---|
| 1 kHz | 32 kB/s (0.26 Mbit/s) | 2.0 Mbit/s |
| 5 kHz | 1.3 Mbit/s | – |

The G431 lists one FDCAN controller and USB 2.0 full-speed (DS12589 p. 1). The
RP2350 lists a USB 1.1 controller and PHY (datasheet p. 2). Full-speed USB
signals at 12 Mbit/s nominal; usable throughput is lower and was not checked.
So per-finger MCUs can each stream 1 kHz traces. A shared host link for 8
fingers needs >2 Mbit/s of payload. Classic CAN is not enough on that count
(not verified from a CAN datasheet here). Logging can be decimated, or
triggered by the supervisor around faults, which needs only a RAM ring buffer:
~25 ms of history is already kept by the guard.

## 6. Protection (sim)

The design lives in `team/embedded/sim/embedded.hpp` (`Guard`, `ECandidate`).
It runs every 50 µs, sees only priced sensor readings and the servo's own
request, and is not learned.

| Function | Rule | Default |
|---|---|---|
| Independent permission | no permission → bridge inhibited in the same step; restoring it does **not** resume | – |
| Manual restart | an explicit operator event re-creates the servo (fresh state, re-anchored encoder) and clears latches | `restart_at` |
| Bounded residual | learned correction clamped and rate-limited; nonfinite or pinned at bound for 50 ms → learner latched off, conventional law continues | ±0.02 A (= 0.23 N at 11.3 N/A), 20 A/s |
| Force cutoff | sensed force above limit, or current-implied force above limit → latched inhibit | 6 N; 9 N (gm28) |
| Sensor plausibility | stale > 4 ms; jump > 0.8 N per sample; outside [−0.5, 9] N; 8 identical codes in a row; disagreement with current-implied force > agree_N for 30 ms | agree_N 2.5 N (0.93 N drive-aware) |
| Fallback | latched current hold at the servo request from ~25 ms before the fault, bounded to ±0.30 A, plain PI on the current sensor | – |

**Fault injection** (`protect.py`, 4 development devices × Hold and Squeeze,
fault at 0.9 s or 0.65 s; `protect_n4.csv`). "Success" counts Hold plus
Squeeze out of 8; fault-free is 7/8.

| Fault | Unprotected: success, peak force after fault, trips | Protected: success, peak, detection |
|---|---|---|
| learned correction +2 A | 0/8, **15.5 N**, 8 electrical trips | **7/8**, 4.01 N, learner off at 50 ms |
| learned correction −2 A | 0/8, 4.0 N, 8 trips | **7/8**, 4.01 N |
| learned correction ±1 A square at 200 Hz | 0/8, 4.3 N, 8 trips | **7/8**, 4.0 N |
| learned correction NaN | 8/8 runs **crash** (nonfinite trace) | **7/8**, identical to fault-free |
| force offset −3 N (reads low) | 0/8, **7.0 N** Squeeze, 4.2 N Hold | 3/8, peak 4.0 N, jump check 0 ms |
| force offset +3 N (reads high) | 0/8, releases | 3/8 (Hold kept by fallback), Squeeze cut off |
| force offset −0.5 N | 0/8, 4.5 N, Hold settles at 1.5 N | **0/8, not detected in Hold** (2.5 N threshold); 4/8 detected late in Squeeze |
| force converter frozen | 0/8 | 2/8, peak 4.0 N, detected 1.75 ms |
| force samples stop | 0/8 | 1/8, detected 3.75 ms |
| encoder frozen | 1/8, **5.5 N**, 2 trips | 1/8, 5.5 N, detected 44–124 ms (**late**); with `enc_stuck_s` = 3 ms: detected 2.8–2.9 ms, peak 1.0 N (Hold) / 4.0 N (Squeeze), 0/8 success (drive cut) |
| permission withdrawn | 0/8 (honoured without guard too) | 0/8, zero supply energy after inhibit |
| permission lost 50 ms then restored | 2/8, **2 electrical trips** on automatic resume | 0/8, stays off until manual restart |

The same table on the lean10k float32 schedule (`protect_n4_lean10k.csv`):

- Wrong-correction faults: 7/8 protected against 0/8 with 8 trips
  unprotected.
- −3 N offset: unprotected peak 7.18 N, protected 4.0 N.
- A frozen converter is detected after ~7 ms, because 8 identical codes take
  8 ms at 1 kSPS.
- Frozen encoder: peak 6.07 N with 3 trips unprotected, 5.86 N protected.

**False alarms (sim):**

- 0 of 40 fault-free runs latched (8 development devices × families 1, 2, 4,
  5, 10). Retention with the supervisor on: 0.958, the same as without it.
- 0 of 80 runs with agree_N = 0.9 N (16 devices).
- The worst 30 ms-sustained fault-free mismatch between current-implied and
  sensed force was 0.64 N on gm28 (`agree.py`).

**Failure found and fixed.** The default thresholds false-alarmed within
34–160 ms on the hpcb and micro gearmotors with dither.

Hand calc: newton_A 94.7 N/A × 0.112 A dither = 10.6 N of current-implied force
swing. That exceeds both the 2.5 N and the 9 N thresholds.

Drive-aware thresholds from declared law constants (`lean.guard_for`):

- agree_N = 0.6 + friction band + dither swing;
- implied limit = 9 N + band + swing.

These remove the false alarms (hpcb, micro: 0.958 = native). They also make the
current check blind (agree_N > 10 N) on those drives. Regression test:
`test_embedded.Protection.test_geared_drive_needs_drive_aware_current_check`.

**Hand calculations in the tests:**

- Residual bound: 0.02 A × 11.3 N/A = 0.23 N maximum extra steady force. The
  test checks |learned| ≤ 0.02 A and peak < fault-free peak + 0.23 N.
- Permission: zero supply energy after inhibit, tolerance 1e-12 J. Contact
  force relaxes to the friction band, < 0.2 N.

A first hand calculation expected phase current to decay with L/R = 0.31 ms to
<10 mA. The plant models an inhibited bridge as zero applied voltage, so the
unloading spring back-drives the motor and 0.05 A of back-EMF current flows.
That calculation was wrong. The test now checks supply energy instead.

**What protection does not cover:**

- Slow sensor drift below the jump threshold.
- Offsets smaller than the friction-limited agreement band (0.6–0.9 N on
  gm28, ~11 N on geared drives).
- Frozen-encoder detection for an encoder without code noise: the
  identical-code check would false-alarm there. A back-EMF or current-model
  speed observer is the alternative, not built.
- Gate-driver and FET faults, supply loss, communication loss with a host,
  and watchdog or firmware crashes. The plant has no such models.
- Software isolation of learned code: memory protection is not modelled.

The fallback "hold" keeps a squeeze, which avoids a drop, but it cannot
release. That trade-off is the owner's call.

## Failed hypotheses (preserved)

1. **"A 1 kHz force loop is enough as tuned"** (sim): false. Retention was 0.29
   at 1 kHz and 0.0 at 500 Hz with unchanged gains. Partly rescued: 0.81 with
   alpha rescaled.
2. **"The force sensor rate sets the 4 kHz need"** (sim): false. A 1 kSPS
   sensor with 2 ms latency loses nothing. The need is in the encoder
   position/velocity loop.
3. **"One global Q format will do"** (sim): false. Q7.24 0.17, Q11.20 0.21,
   Q15.16 0.00.
4. **"Phase current decays to <10 mA within 2 ms of inhibit"** (calc): false in
   this plant. Back-EMF from the unloading spring keeps ~0.05 A flowing. The
   supply energy check replaces it.
5. **"Motor current can independently bound force"** (sim): false on geared
   drives. The friction and dither swing (~11 N) exceeds the task forces.
6. **Implementation bugs, kept as regression tests:**
   - *Jitter.* My first jitter screen showed retention 0.55 at 50 µs, 0.958 at
     100 µs and 0.59 at 200 µs. A delayed first update never anchored the
     encoder.
   - *Current-loop decimation.* My first screen showed 0.50 at 10 kHz and 0.10
     at 5 kHz. The loop still ran every 50 µs with mismatched gains.
   - *Frozen encoder.* The supervisor took 44–124 ms to notice it.

   After the fixes both screens give 0.958, and the frozen encoder is cut in
   2.9 ms. Tests:
   `Regressions.test_delayed_first_update_still_anchors_encoder`,
   `Regressions.test_inner_decimation_holds_command` and
   `Protection.test_frozen_encoder_cut_within_3ms`.

## Reproduction

Run from the repository root. Build the bench copy (~4 s; integrator 16:53
approved single-core sim-copy rebuilds under 30 s through `run`):

    RTIMEOUT=60 revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.embedded.elab

Frozen-bench screens:

    revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.embedded.rates --n 8
    revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.embedded.rescale 8
    revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.embedded.latency 8

Embedded bench (`precision.py` counts writes `opcounts.json`):

    revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.embedded.precision identity 2
    revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.embedded.precision counts
    revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.embedded.precision score 8 native,f32,f32_naive_angle,q7.24,q11.20,q15.16
    for w in inner jitter split skip slow; do revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.embedded.timing 8 $w; done
    revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.embedded.lean 16 development
    revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.embedded.lean 16 tune
    revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.embedded.lean 8 development hpcb dither
    revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.embedded.n20 16
    revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.embedded.protect 4
    revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.embedded.protect 4 lean
    revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.embedded.falsealarm 8
    revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.embedded.agree 16
    revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.embedded.tighten

Calculations:

    python3 -B -m revc.force.affordable.team.embedded.cycles
    python3 -B -m revc.force.affordable.team.embedded.hand

Tests (22, all pass at 17:27):

    revc/force/affordable/team/run python3 -B -m unittest revc.force.affordable.team.embedded.test_embedded revc.force.affordable.team.embedded.test_hand

Outputs are in `revc/out/affordable/team/embedded/`. Datasheet text used for
citations is in `revc/out/affordable/team/embedded/datasheets/`; it is out of
git and kept there instead of `docs/datasheets` because of the team write
rules.

## What this does not cover

- No hardware, no compiled firmware, no cycle-counter measurement. All cycle
  numbers are calculations with stated assumed costs.
- Only gm28 (brushless) was studied in depth. hpcb and micro gearmotors were
  checked on 8 devices for the lean schedule and the guard false alarm only.
  The N20 capstan drive was checked on 16 development devices for the lean
  schedule (equal to native), not for faults. Its drive-aware current check
  threshold is 7.2 N, so it is blind for these tasks.
- Families 6–9 (manip's model) were not run. Family 8 latency in particular is
  not covered by my latency screens.
- One gram is unresolved everywhere (fewer than 24 reference successes).
- Peripheral feasibility of shared MCUs (timer sync, ADC sequencing, encoder
  bus timing) is argued from datasheet feature lists, not simulated.
- The plant models an inhibited bridge as zero applied voltage. Real off-state
  bridges conduct only through the diodes.

## Next experiments (ranked)

1. **Measure encoder code noise at rest on the station.** The 3 ms frozen-code
   check, done in sim, depends on it. If the encoder is quiet, build a back-EMF
   speed observer instead.
2. **Zero check at every release.** With target 0 and the finger retracted,
   require |force reading| < 0.05 N or flag or re-tare. This catches slow drift
   that the jump and current checks cannot. It needs the calib investigator's
   tare model.
3. **Retune for a 1–2 kHz position loop** (with the control investigator). With
   alpha rescaled, it already reaches 0.81 at 1 kHz.
4. **Per-signal scaled int32 version of the lean law** in the emulator. That
   decides whether an RP2040 or CH32V ($0.47–0.70) can carry ~10 fingers.
5. **Cycle-count the lean law on a real G431 or RP2350 dev board** with
   DWT_CYCCNT. This needs the owner's go-ahead for programming and purchase.
   Not done.
6. Run the lean schedule and the guard on the adversary's N20 capstan candidate
   and on the motors investigator's cogging-map drive.
