# Independent review of EMBEDDED (embedded implementation and protection)

Verifier: independent session, 2026-12-16, 17:26–17:40 EST. I tried to refute
the report. I re-ran the cheapest reproductions under `team/run`, one at a
time; no heavy jobs were queued. I read the new C++ and Python for information
leaks and checked the hand calculations and cited datasheet figures. Scratch
scripts and outputs are in `revc/out/affordable/team/verify-embedded/`. I did
not edit the investigator's code.

## Verdict

**Mostly supported. Every simulation number I re-ran came out the same. I
found no information leak in the new code.** The main conclusion survives: in
this model, float32 on an FPU microcontroller is not what limits an affordable
finger. The encoder position/velocity loop is the only time-critical loop.

Five points are **overstated**:

- The frozen-encoder fix is cited to the wrong evidence, and the recommended
  configuration as coded leaves it switched off.
- The per-finger compute price ignores the report's own peripheral limits.
- Geared-drive blindness is blamed on dither. After the supervisor's own filter
  it comes mostly from gear friction.
- Every family, not just One gram, is unresolved at 16 devices.
- The damping hand calculation leaves out a term that accounts for part of the
  "unexplained" encoder-age collapse.

None of these reverses the headline.

| # | Claim | Verdict | One line |
|---|---|---|---|
| 1 | Op counts exact; N-type servo bit-identical to frozen bench | reproduced (counted parts); worst case overstated | Identity and inner count tests pass. The "worst case" outer count is extrapolated, not counted. |
| 2 | Compute per finger small on FPU parts, infeasible on soft float | reproduced as a calculation; framing overstated | Cycle arithmetic and the TRM/datasheet costs check out. "10–16 fingers per MCU, under $0.40 per finger" counts cycles only. |
| 3 | float32 invisible; global fixed point fails | reproduced | f32 0.958 = native; Q7.24 0.167; Q15.16 0.0 (re-run, 8 dev). Deviation was measured on 4 devices and not on family 3. |
| 4 | Only the encoder position/velocity loop is time-critical | reproduced | 1 kHz outer 0.292; encoder age 800 µs 0.847, 1.6 ms 0.104 (re-run, frozen bench). |
| 5 | Lean float32 + supervisor matches native (dev, tune, geared, N20) | reproduced; "match" is weak evidence | dev16 0.964 = 0.964; tune16 0.907 vs 0.889 (re-run). The differences are single cases. All families are unresolved by PROTOCOL. |
| 6 | Supervisor bounds wrong or excessive learned corrections | reproduced, and survived an extra attack | CSVs confirm 7/8 vs 0/8. In-bound ±0.0199 A residuals (never latched off) cost no task on gm28 or hpcb. |
| 7 | Gross sensor faults caught fast; frozen encoder caught in 2.9 ms | reproduced only when `enc_stuck_s` is set; evidence citation wrong | Both cited CSVs show 44–141 ms. The 3 ms check is off by default and absent from LEAN/LEAN10K/guard_for. With it on, I get 2.8–2.9 ms and 0/48 false alarms. |
| 8 | Current-vs-force check misses small offsets and is blind on geared drives | conclusion supported; cause overstated | Blindness is real. On hpcb it is mostly gear friction (7.7 N band). The 239 Hz dither is attenuated to ~1.4 N by the guard's 5 ms filter, not 10.6 N. |

## Tests

`python3 -B -m unittest revc.force.affordable.team.embedded.test_embedded
revc.force.affordable.team.embedded.test_hand`: **22 tests, all pass (2.2 s,
17:27 EST)**.

What the tests do not cover:

- `test_hand` (9 tests) reads saved JSON files. It does not re-simulate, so it
  checks consistency with old outputs, not reproduction.
- The encoder-age cases, which the hand model gets wrong, are not in
  `RateVsDamping`. The failing case is left out of the test instead of being
  stated as a known gap.
- The frozen-encoder test uses one device and Hold only.

## Information leaks: none found in the new code

- `sim/` is a copy of the frozen bench. Plant, measurement, pulse and readout
  are byte-identical (diffed). The only changes are an include path, new
  `law.def` fields, `num.hpp`, `embedded.hpp` and the `main.cpp` dispatch.
- `EServo` reads only `Readings` (encoder code, phase currents, bridge raw,
  temperature, side and accelerometer channels, bus voltage), the intent and
  law constants. It is bit-identical to the frozen servo, so it adds no new
  observations. It does inherit whatever the bench's `cheap()` profile puts in
  law constants (tare, load_scale, model_d). The README caution about the
  reference mechanics and well-zeroed bridge applies to every retention number
  here.
- `Guard` sees the same `Readings`, the servo's own requested current and
  `q_adc`, and law constants. It never sees `actual`. `guard_for()` uses only
  declared law constants (coulomb, traction, dither, newton_A).
- Population use: all sweeps were selected on development devices and also
  scored on development devices, an overlapping set. The tune population
  (16 devices) gives a semi-independent check, and it reproduces. Transfer and
  choice populations were not touched.

## Details by claim

### 1. Op counts

- The `Identity` and `OpCount` tests pass.
- Inner hand count 15/32/2/1/11/2 → 247 cycles. I checked the arithmetic:
  (15+32+11)×2.5 + 3×14 + 60 = 247.
- `cycles.py` itself says `OUTER_WORST` (98/108/23/8/35) is a
  calculation: the family-1 base plus two extrapolated `length()` calls. It is
  not a count. "Op counts are exact for the real law" holds for the inner step
  and the means, not for the worst case.

### 2. Cycle budget and price per finger

- Cited costs verified in the text copies:
  - Cortex-M4 TRM Table 7-1: VDIV.F32 and VSQRT.F32 take 14 cycles.
  - RP2350 datasheet: "VDIV.F32 and VSQRT.F32 occupy the FPU for 14 cycles,
    plus one cycle of result delay".
  - RP2040 Table 170: fadd 71, fmul 58 (V2/V3), fdiv 71, fsqrt 63.
- Hand re-calculation for the G431 lean schedule:
  - inner (247+60)×10 kHz = 3.07 M
  - guard 55×20 kHz = 1.10 M
  - lean outer mean (674+60)×5 kHz = 3.67 M
  - worst shaping call 1816×1 kHz = 1.82 M
  - total **9.66 Mcyc/s**, matching the report's 9.7.

  102/9.66 gives 10 fingers. $3.80/10 = $0.38.
- The 2.5× "simple-op" overhead, the CORDIC 30 cycles, the libm costs and the
  60-cycle ISR are all assumed. The conclusion that there is about 10× headroom
  on an FPU part survives a 2–3× error in them. The exact fingers-per-MCU
  figures do not.
- **Overstated framing.** The headline gives "about 10–16 fingers per part"
  and "under $0.40 of compute per finger". The report's own architecture list
  disagrees:
  - A shared G431 is limited to about 5 three-phase motors by its timers.
  - An RP2350B cannot sample 16 phase currents with 8 ADC inputs.
  - The recommended per-finger or per-pair MCU costs $0.80–3.80 or
    $0.40–1.90 of MCU per finger.

  "Under $0.40 in every viable option" is true of cycles used, not of parts
  bought. Econ should take $0.4–3.8 per finger, plus support parts, not
  "under $0.40".
- **"Parts without an FPU fail" is too broad.** The report's own table runs
  the lean schedule at 136 Mcyc/s on a soft-float RP2040: 1 finger per chip,
  $0.70. That fits, if only barely. A per-signal fixed-point version is untested.
- The CH32V203 "no FPU" statement is sourced from a README, not the datasheet
  (the report says so). Under the CLAUDE.md "always" rule it should be logged
  as unverified.
- LCSC and raspberrypi.com prices are cited by part number and date. No page
  snapshot is archived, and I did not re-check them.

### 3. Precision

I re-ran the closed-loop scores on 8 development devices
(`precision_repro_n8.json`): f32 0.958, Q7.24 0.167, Q15.16 0.000, all equal to
the report.

Caveats:

- The RMS and max deviation were computed on `cases[:4]` (4 devices), and only
  for families 1, 4, 5 and 10. Family 3 (±0.25 gf) is the most
  precision-sensitive and has no deviation figure. Its success count is
  unchanged (4/8).
- The 3.6 mN maximum difference is above the 2.45 mN family-3 tolerance, and
  four decades above the hand-calculated ulp. The report attributes the gap to
  closed-loop amplification. That is plausible, but there is no check script
  for it.
- In f32 mode, transcendentals are computed in double and rounded once, and the
  encoder difference and electrical angle are computed exactly. Both choices are
  disclosed and slightly optimistic. `f32_naive_angle` also gives 0.958.

### 4. Rates and latency

Re-run on the frozen bench, 8 development devices (`rates_repro_n8.json`):

| Case | Retention |
|---|---|
| outer 1 kHz | 0.292 |
| encoder age 800 µs | 0.847 |
| encoder age 1.6 ms | 0.104 |

All equal the report.

**The hand calculation leaves out a term.** `hand.effective_damping` lowers
only the damping term (kd cos φ). The delayed **stiffness** term also removes
damping, by roughly k·sin(ωn·d)/ωn, where d = 1.5T plus the encoder age. My
calculation (`damping_delay.py`) adds that term:

| Case | Sim retention | ζ, report's model | ζ, with delayed stiffness |
|---|---|---|---|
| encoder age 1.6 ms | 0.10 | 0.49 | **0.24** |
| outer 1 kHz | 0.29 | 0.17 | −0.03 |

So the "unexplained" collapse is partly explained. It is not fully explained:
the rescaled 500 Hz case would then be predicted unstable (−0.05) yet keeps
0.55. One linear damping model does not rank every screen.

A further untested contributor: the encoder age also delays the commutation
angle used by the current loop. Next test: delay the position-loop angle and
the commutation angle separately.

### 5. Lean schedule retention

Reproduced (`leanrepro_*_n16.json`):

| Population | Native | LEAN10K + guard_for + 3 ms encoder check |
|---|---|---|
| development, 16 devices | 0.964 | 0.964 |
| tune, 16 devices | 0.889 | 0.907 |

Limits of the evidence:

- Families 1, 2, 4 and 10 are saturated, so these numbers move only through
  families 3 and 5. The tune gain is one family-3 case (4/9 vs 3/9).
- With 16 devices **no family reaches the 24 reference successes PROTOCOL
  requires**. Every family is unresolved, not only One gram.
- On tune, family 3 retention is 0.33 (native) and 0.44 (lean). Both are far
  below the 75% per-family floor. "Matches native" is right; "adequate" would
  not be.
- "Equal" means no loss was detected. With 8–16 devices that is weak
  evidence. A continuous measure, such as family 10 RMS error or family 3
  window error, would be more sensitive.
- **N20.** The successes are identical to gm28 native, which looked
  suspicious. I checked that the drive really differs: N20 and gm28 Track
  traces differ by up to 27 mN, and elab N20 native is bit-identical to the
  frozen `lab`. The equality comes from a coarse metric, not a wiring bug.

### 6. Bounded learned corrections

The CSVs confirm the result:

- Protected: 7/8 (fault-free is 7/8), peak 4.01 N, on both the default and
  lean10k schedules.
- Unprotected: +2 A, −2 A and the square wave give 8 electrical trips each;
  NaN crashes all 8 runs. That is **32/32** failed runs (24 trips and 8
  crashes), not the "24" in the headline.

I tried to break the bound with residuals just inside it, which are never
latched off (`inbound_n4.json`, 4 dev × families 4, 5, 10). On gm28 and on hpcb
with dither and guard_for, constant ±0.0199 A and a 200 Hz ±0.0199 A square
wave **lost no task**. The peak rose by at most 0.013 N.

Not tested: a residual at the position-loop resonance (~43 Hz). The fault
model fixes the square wave at 200 Hz.

### 7. Sensor and encoder faults

- Force-sensor jump, frozen-converter, dropout and permission results match the
  CSVs.
- **Frozen-encoder evidence.** The cited evidence (`protect_n4.csv`,
  `protect_n4_lean10k.csv`) shows only the old current-agreement detection:
  44–124 ms (peak 5.47 N) and 45–141 ms (peak 5.86 N). Both runs predate the
  fix.
- **The check is off where it matters.** `enc_stuck_s` defaults to 0 in
  `sim/law.def`. It is not set by `LEAN`, `LEAN10K`, `guard_for()` or
  `protect.py`. The lean retention runs therefore had the 3 ms check **off**.
  The "0/40 false alarms" has no saved artifact: `falsealarm_n8.json` was made
  without the check, and the test uses one device.
- **Reproduced once switched on** (`encstuck_development_n8.json`, LEAN10K +
  guard_for + `enc_stuck_s` 0.003):
  - detection 2.8–2.9 ms on 4 devices × Hold/Squeeze
  - peak after the fault ≤ 4.013 N
  - 0/48 false alarms over 8 devices × all six families, including the
    stationary family 3
  - retention 0.958, the same as with the check off
  - longest fault-free identical code run **0.95 ms** (family 2), not the 0.8 ms
    stated, still about 3× below the threshold

  The sim encoder adds Gaussian noise (`sigma_deg`) to every sample. Whether a
  real MT6701 or AS5600 shows that much noise at rest is the stated open
  question.
- Fix to describe: set `enc_stuck_s=0.003` in `LEAN`/`LEAN10K` (or in
  `guard_for`), re-run `protect.py 4 lean` and `falsealarm.py`, and cite those
  outputs.
- The fallback after a force-sensor fault holds about 3 N in Squeeze
  indefinitely (final 2.9–3.2 N). That is protection against a drop, not safe
  continued operation. The report lists it as an owner trade-off, which is
  right.

### 8. Current-vs-force agreement

The conclusion stands: motor current cannot independently bound force on a
geared drive. The reason given is partly wrong, and the thresholds are looser
than they need to be.

| Drive | Friction band, coulomb + traction × 6 N | Dither swing, raw | Dither swing after the guard's 5 ms filter |
|---|---|---|---|
| hpcb | 3.25 + 0.738×6 = **7.7 N** | 0.112 A × 94.7 N/A = 10.6 N | ~1.4 N (attenuation ≈7.5 at 239 Hz) |
| micro | 2.82 + 0.667×6 = 6.8 N | 10.1 N | 1.3 N |

- On hpcb and micro the blindness comes mostly from gear friction, not dither.
- `guard_for` adds the unfiltered swing, so its thresholds are looser than
  needed. On hpcb it sets agree_N **18.9 N** (the report says "exceeds 10 N")
  and implied_limit **27.3 N**. The only force bound independent of the force
  sensor is then 4.5× the 6 N cutoff.
- On N20, agree_N is 7.15 N, as reported.
- `tighten.json` confirms that a −0.5 N offset is missed at agree_N 2.5. With
  agree_N 2.5 a −1.0 N step is caught at 0 ms, but by the jump check, not the
  agreement check. A slowly drifting offset would pass both. That supports the
  report's call for a release-time zero check.

## Fixes to describe to the investigator (not applied)

1. Enable `enc_stuck_s` in the lean configs or `guard_for`. Re-run the protect,
   lean and false-alarm scripts. Point the 2.9 ms and 0/40 claims at the new
   outputs.
2. Restate the price as "$0.4–3.8 MCU per finger depending on sharing, limited
   by timers and ADCs before cycles". Drop "under $0.40 in every viable
   option".
3. Restate the geared-drive cause as friction band plus filtered dither.
   Filter the dither swing in `guard_for`, or derive thresholds from measured
   fault-free mismatch on each drive.
4. Mark every family unresolved at n=16. Report the tune family-3 retention
   (0.33/0.44). Add a continuous-error comparison.
5. Add the delayed-stiffness term to `hand.effective_damping`, put the
   encoder-age cases into `RateVsDamping` as a stated known gap, and test
   commutation delay separately.
6. Correct "24 trips or crashes" to 32/32. Label `OUTER_WORST` as extrapolated.
   Log the CH32V203 FPU absence as unverified.
