# Embedding the relaxation predictor and the dither (round two, slug `embed2`)

Status: 19:10 EST 2026-12-16, updated as runs finish. Labels: **calc** = hand or
script calculation, **sim** = this repository's simulation, **pub** = published
document (cited), **ASSUMED** = a number nobody has measured or published.
Nothing here is a physical measurement. No microcontroller was programmed and no
cycle count was measured. Populations: development 0–39 (design) and transfer
from index 160 (out-of-sample); the spent final population was not used.

## Conclusion (read this first)

1. **The predictor fits on any FPU microcontroller once it is rewritten, but not
   as written.** Learn's code computes 12 `pow` and 12 `exp` calls on every 4 kHz
   control tick for 601 ticks per contact. That is about 3,760 cycles per tick
   (calc, libm costs ASSUMED), or 15 Mcyc/s during the 150 ms fit on a Cortex-M4F.
   This burst is more than embedded's whole mode-4 budget of about 10 Mcyc/s, and
   it is written in double precision, which the M4F has no hardware for.
   The rewrite stores a table of decay factors d_k = exp(−Δt/τ_k) as constants,
   so each fit sample needs only 3K+1 multiplies and 2K+3 adds in float32. With
   the same 12-value τ grid at 1 kHz it costs about 170 cycles per sample
   (0.17 Mcyc/s), 517 cycles once at the end of the fit, about 23 cycles per
   prediction update, and 180 B of RAM (calc). On 40 development devices it
   reproduced the frozen results exactly (sim). Both forms completed One gram on
   25 devices against the reference's 19, with retention 0.956, and no device
   gained or lost a family. The largest force difference was 0.05 mN.
   **Do not coarsen the grid.** Six τ values lost one One-gram device (24), four
   lost three (22) (sim).
2. **The 2 mm/s clamp is already in the frozen design and does the bounding.**
   No fault produced a new peak-force hazard in any family (sim, 40 dev):
   - a fit wrong by ×20 either way;
   - a sign-flipped fit;
   - τ forced to 5 s;
   - a fit contaminated by ±5 mm/s of slip.
   With the clamp, a ×20 fit raised the worst Hold peak by 1.7 mN, from 1.0244 to
   1.0261 N. With the clamp removed it rose by 86 mN, to 1.1104 N. The clamp limits
   the steady error a wrong prediction can hold to 3.2 gf at 4.5 N and 2.4 gf at
   1 N (calc).
3. **A plausibility guard is still needed, for NaN.** Without it, a NaN fit
   passed straight through `std::clamp` to the motor command and stopped the
   simulation in 160 of 160 runs. The guard switches the predictor off for the
   rest of the contact when its output is not finite, or when the force error
   stays above 0.02 N for 5 ms. With the guard, the NaN case is bit-identical to
   plain mode 4 (test). On clean runs the guard tripped on 2 of 240
   device-family runs and changed no outcome (sim).
4. **The guard restores mode 4 for Hold but not for One gram.** A fit
   contaminated by a −5 mm/s slip failed Hold on 40 of 40 devices. The guard
   brought Hold back to 40 of 40. One gram stays lost (0 of 19) under slip faults
   with or without the guard. The predictor starts only 50 ms before the first
   One-gram window, so the force has already moved by the time the guard acts
   (sim).
5. **The dither does not heat or strain the drive in this model. Turning it
   off during holds costs One gram (calc, sim, gear life unknown).**
   - **Heat.** The dither adds 0.5·I²·R = 45 mW of copper heat (calc). The
     simulated increase in a 4.5 N hold was between −6 and +45 mW, within that
     bound.
   - **Current.** Peak motor current at a 4.5 N hold is 0.375 A. That is 25.0% of
     the 1.5 A stall current, exactly Pololu's recommended ceiling (pub).
   - **Gear.** At 239 Hz the dither puts 0.86 million load cycles per hour through
     the gear. The transmitted force never reverses (minimum 2.3 N during a 4.6 N
     hold, sim), so the gear teeth do not cross the backlash gap. Peak gearbox
     torque is 3% of the 20 kg·mm rating (calc). Pololu publishes no life in hours
     and no cycle rating, so gear life is **unknown**.
   - **Sound.** 239 Hz is in the audible range. The sound level is unknown.
   - **One gram with the dither turned off during holds** (sim): dither always
     on gave 25 devices, as frozen. Turning it off 1.0 s after each request change
     gave 25 too. That gate never closes inside the One-gram job, so it saves
     nothing there. At 0.3 s, One gram fell to 21; at 0.1 s, 23; at 0.05 s, 21. With
     no dither at all it fell to 15, worse than turning the predictor off (16).
     **One gram does not survive the dither being off during holds.** The
     predictor needs the dither. The force loop also moves when the dither stops,
     because friction re-locks the gear. Ramped gates are being tested
     (section 4).

## Terms

- **Relaxation predictor.** Learn's per-contact feed-forward (law `relax=1`). After
  a steady request of at least 0.5 N it fits v(t) = A·exp(−t/τ) to the controller's
  own commanded reference velocity (`move`) between 50 and 200 ms, then adds the
  prediction to the velocity command, clamped to ±2 mm/s (`relax_max`).
- **Mode 4.** The previous agent's force law. The force error, multiplied by a
  compliance schedule, sets the velocity of a reference point, and a position
  loop follows that point. "Plain mode 4" below means the same law with
  `relax=0`.
- **Grid fit.** τ is not solved for. It is chosen from a fixed list (the grid)
  of 12 values from 0.02 to 5 s. For each τ the best A has a closed form.
- **Dither.** A 239 Hz sinusoidal current added to the motor command (0.150 A,
  equal to 3 N at the contact for P_priced) to keep the gear out of static
  friction.
- **Guard.** A plausibility check added here. If the predictor's output is not
  finite, or the force error stays above 0.02 N for 5 ms while it predicts, the
  predictor switches off until the next request change and the law is plain
  mode 4.
- **Retention.** The protocol figure: the fraction of the reference's successes
  that the design also completes, averaged over the six bench families.

## Method

- `team/embed2/sim/` is a byte copy of `team/final/sim/` (learn's snapshot, used
  by the frozen P_priced) with new law fields, all off by default:
  - `rx_impl`, `rx_grid`, `rx_dec`: the MCU form of the fit;
  - `rx_fault*`: fault injection;
  - `rx_guard`, `rx_gerr`, `rx_gtime`: the guard;
  - `dg_on`, `dg_hold`, `dg_eps`, `dg_ramp`: the dither gate.

  It also adds three readouts: `rx_ff`, `rx_off` and `dgate`. With the new fields
  off it is bit-identical to the final snapshot, readout for readout (test).
- P_priced is built by `team/final/candidates.P_priced`, imported read-only, then
  moved onto the copy (`embed2/bench.from_final`). Grading uses the frozen
  `jobs.grade` / `jobs.adjustments`.
- 40 development devices × 37 arms × 6 families, plus the reference, were run as
  light single-thread jobs (`evalx.py`, `rundev.sh`). Evidence:
  `revc/out/affordable/team/embed2/runs/all_development_*.csv`, summary
  `summary_all_development.json`.

## 1. Operation count and the MCU form

**Takeaway.** The fit is cheap in operation count but expensive as written,
because it recomputes constants with `pow` and `exp` every tick. Precomputing
them makes the predictor about 1% of the mode-4 budget.

**As implemented** (`team/final/sim/motion.inc`, `relax_ff`; counted line by line in
`embed2/hand.py`; shaped() runs at 20 kHz / `outer`=5 = 4 kHz):

| Phase | Per call | Calls per contact | Cycles per call on M4F (calc) |
|---|---|---|---|
| Fit tick | 12 pow, 12 exp, 24 div, 37 mul, 31 add, 7 cmp | 601 (150 ms at 4 kHz) | ≈3,756 (15.0 Mcyc/s) |
| Fit end | ≤ 36 div, 24 mul, 12 pow, 12 add, 12 cmp | 1 | ≤ 2,424 |
| Prediction | 1 exp, 1 div, 2 mul, 3 add, 9 cmp | every tick after the fit | ≈169 (0.68 Mcyc/s) |

Memory: 29 doubles + 1 int = 236 B. Learn's report says 26 doubles; the code has
5 scalars + 2×12 arrays = 29.

**Proposed MCU form** (`embed2/sim/motion.inc`, `relax_mcu`, float32):
1. Constant tables: τ_k and d_k = exp(−Δt_fit/τ_k) (flash, 2K words).
2. Per fit sample (every `rx_dec` control ticks):
   S_vb,k += v·b_k, S_bb,k += b_k², b_k *= d_k; S_vv += v². This is the
   recursive form of the same least-squares sums, with no exp in the loop. S_bb
   could also be a flash constant, since it does not depend on the data.
3. At the end: r_k = S_vv − S_vb,k²/S_bb,k, pick the smallest, A = S_vb/S_bb,
   p = A·exp(−T/τ) (2 expf, once).
4. Prediction: p *= exp(−Δt/τ) (one multiply), clamp to ±`relax_max`.

| Form | Fit cycles/sample | Fit load | End (once) | Predict | RAM |
|---|---|---|---|---|---|
| K=12 at 4 kHz | 170 | 0.68 Mcyc/s | 517 | 22.5 | 180 B |
| **K=12 at 1 kHz** | 170 | **0.17 Mcyc/s** | 517 | 22.5 | 180 B |
| K=6 at 1 kHz | 95 | 0.095 Mcyc/s | 388 | 22.5 | 108 B |
| K=4 at 1 kHz | 70 | 0.07 Mcyc/s | 345 | 22.5 | 84 B |

Cycle costs (pub): Cortex-M4 TRM r0p1 Table 7-1: VADD/VMUL/VCMP.F32 1 cycle,
VDIV.F32 14, VMLA/VFMA.F32 3, VLDR/VSTR.32 2. RP2350 datasheet §3.7.4.9.10
(Cortex-M33 FPU): VADD/VSUB/VMUL.F32 1 cycle + 1 result delay, VDIV 14 + 1,
VFMA 3. Both are read from embedded's copies in
`revc/out/affordable/team/embedded/datasheets/`. **ASSUMED:** expf 120 cycles,
powf 150 cycles, a factor of 2.5 on simple operations for loads, stores and
branches (embedded's assumptions), and the cost of double-precision software
emulation on the M4F (not estimated). A DWT_CYCCNT measurement on the chosen
part would replace all of these.

**Simulation check** (40 dev devices, all six families, paired against frozen):

| Arm | Retention | One gram (alt / ref) | Paired vs frozen (rows gained / lost) |
|---|---|---|---|
| frozen (double, K=12, 4 kHz) | 0.956 | 25 / 19 | — |
| float32 K=12, 4 kHz | 0.956 | 25 / 19 | +0 −0 |
| **float32 K=12, 1 kHz** | **0.956** | **25 / 19** | **+0 −0** |
| float32 K=6, 1 kHz | 0.947 | 24 / 19 | +0 −1 |
| float32 K=4, 1 kHz | 0.938 | 22 / 19 | +0 −3 |
| float32 K=3, 500 Hz | 0.956 | 24 / 19 | +0 −1 |
| predictor off (plain mode 4) | 0.903 | 16 / 19 | +0 −9 |

Largest force deviation from the frozen trace (dev 0, One gram +1 gf, Hold,
Squeeze; `identity.py`): float32 K=12 at 4 kHz 0.017–0.033 mN; at 1 kHz
0.024–0.051 mN; K=6 at 1 kHz 0.8–1.9 mN; K=3 at 500 Hz 2.8–6.9 mN (sim).

Hand check: float32 has a relative rounding of about 6e-8. Sampling the fit 4×
more coarsely on a smooth exponential changes the least-squares A by much less
than 1%. Both should move the force by far less than 1 gf (9.8 mN). The test
`test_float32_forms_reproduce` fails if K=12 deviates by more than 0.5 mN, or K=6
by more than 5 mN.

What this does not cover:
- No code ran on a microcontroller.
- Interrupt jitter and fixed-point forms are untested.
- One gram is a supported family only at ≥24 reference successes. Here it has
  19, so the One-gram comparisons are unresolved by the protocol.
  The paired "+0 −0" is the stronger evidence.

## 2. Authority: clamp, guard and injected faults

**Takeaway.** The clamp bounds the force; the guard catches what the clamp
cannot (NaN) and returns to plain mode 4. Neither rescues a task whose
precision window the fault has already hit.

Hand bound (calc, `hand.held_error`): at steady state mode 4 gives
correction = rate·comp·error + v_ff = 0. With rate = ω = 78 /s and
comp(4.5 N) = 8.14e-4 m/N, a feed-forward held at the 2 mm/s clamp holds an error
of 0.0315 N = **3.21 gf**. At 1 N, comp = 1.107e-3 m/N and the error is
0.0232 N = 2.36 gf. The guard threshold of 0.02 N sits below both, so a saturated
wrong prediction trips it.

Fault results (sim, 40 dev devices, 240 device-family runs per arm). "Hazard" is
a peak above a protocol limit (Touch 2 gf, Fragile 0.15 N, Squeeze 4.4 N) where
the reference did not exceed it.

| Fault | No guard: One gram / Hold / hazards / exceptions | Guard: One gram / Hold / trips | Worst peak, Hold / One gram (no guard → guard) |
|---|---|---|---|
| none (frozen) | 25 / 40 / 0 / 0 | 25 / 40 / 2 | 1.0244 / 4.665 N |
| A × −1 (sign flip) | 16 / 40 / 0 / 0 | 16 / 40 / 12 | 1.0244 / 4.663 |
| A × 20 | 16 / 40 / 0 / 0 | 16 / 40 / 37 | 1.0261 / 4.681 → 4.665 |
| A × −20 | 16 / 36 / 0 / 0 | 16 / 39 / 49 | 1.0244 / 4.655 |
| A = NaN | **0 / 0 / – / 160** | **16 / 40 / 160 (= plain mode 4, bit-identical)** | – |
| slip +5 mm/s in the fit | 1 / 40 / 0 / 0 | 0 / 40 / 109 | 1.0261 / 4.695 → 4.671 |
| slip −5 mm/s in the fit | 2 / **0** / 0 / 0 | 0 / **40** / 119 | 1.0244 / 4.655 |
| τ = 5 s, A × 5 | 10 / 40 / 0 / 0 | 9 / 40 / 58 | 1.0261 / 4.668 |
| A × 20, **no clamp** | 16 / 40 / 0 / 0 | 16 / 40 / 49 | **1.1104** / 4.742 → 1.1056 / 4.702 |
| A × −20, no clamp | 16 / 34 / 0 / 0 | 16 / 39 / 49 | 1.0244 / 4.655 |
| slip +5, no clamp | 0 / **0** / 0 / 0 | 0 / 40 / 121 | 1.0725 / 4.738 → 1.0724 / 4.704 |
| plain mode 4 (relax off) | 16 / 40 / 0 / 0 | – | 1.0244 / 4.664 |

Reading the table:
- Every wrong fit with the clamp lands at or near plain mode 4's 16 One-gram
  successes. None goes below it except the slip and long-τ cases, where the fit
  drives the force during the scored windows.
- Without the clamp, the ×20 fit pushes the Hold peak up by 86 mN. Hold
  tolerates a worst error of 0.05 N. With the clamp the rise is 1.7 mN.
- The guard does not lower Hold peaks much. The peak comes in the first
  milliseconds of prediction, before 5 ms of excess error has accumulated. The
  clamp bounds it.
- Slip faults: the guard turns a Hold that failed everywhere (0/40) back into
  40/40. One gram is lost either way.

What this does not cover:
- The slip is injected into the fit input, not produced by the plant.
- Adversary's 18:08 external-push test covers physical disturbances during the
  fit at ±0.05–0.2 N. It found the fit not fooled.
- Families 6–9 were not run.
- The guard thresholds (0.02 N, 5 ms) were chosen from the hand bound, not tuned.
  At 0.03 N the clean runs were identical (frozen+g3).

## 3. Dither: heat, sound, gear cycles

**Takeaway.** The 3 N dither is small electrically and mechanically. Its
long-term effect on the N20 gear is unknown because nothing is published.

Hand calculation (`hand.dither`; N/A and mpr from the P_priced law; R = 6 V /
1.5 A = 4 Ω from the Pololu table):

| Quantity | Value | Basis |
|---|---|---|
| Dither current amplitude | 3 N / 19.99 N/A = **0.150 A** (0.106 A rms) | calc |
| Dither copper heat | 0.5 × 0.150² × 4 Ω = **45 mW** (162 J per hour) | calc |
| DC current, 4.5 N hold | 0.225 A, 203 mW | calc (no friction credit) |
| Peak current, 4.5 N hold + dither | **0.375 A = 25.0% of the 1.5 A stall** | calc; Pololu recommends "25% or less of the stall current" (pub) |
| Minimum current | 0.075 A: no sign reversal at 4.5 N | calc |
| Load cycles | 239 × 3600 = **860,400 per dithered hour**; 10⁷ in 11.6 h | calc |
| Gearbox torque peak (7.5 N at the contact) | 0.60 kg·mm = 3.0% of the 20 kg·mm rating | calc; rating Pololu product 3071 (pub) |
| Sound | 239 Hz fundamental, inside the audible band; level **unknown** | — |
| N20 gearbox life | **unknown**: Pololu gives no hours, cycles or duty rating; only "stalls … can greatly decrease their lifetimes", brass plates, carbon brushes "long-life" | pub (pololu.com/product/3071, /category/60, fetched 2026-12-16) |

The dither ramps in from 0 at 0.1 N to full at 3 N (`dither_start`,
`dither_end`, law.def defaults). At a 1 N hold it is 0.047 A and 4.3 mW.

Simulation (`dithermech.py`, dev 0–3; 0.3 s before the first One-gram pulse at
4.5 N, and the last 0.5 s of Hold at 1 N):
- **Copper.** Frozen minus no-dither copper rate at 4.5 N was +5.5, +1.2, −6.2
  and +45 mW. That is at or below the 45 mW hand value, as expected when the
  loop partly cancels the dither. At 1 N the dithered hold used *less* copper
  than the undithered one on 3 of 4 devices (65 vs 101 mW on dev 0). Without
  dither, the controller winds up current against static friction.
- **Gear.** The minimum force through the transmission (readout `joint`) stayed
  positive: 2.3–2.6 N during a 4.6 N mean hold, and 1.14–1.21 N at 1 N. The
  teeth carry a fluctuating one-sided load (about ±2.2 N on 4.6 N at the
  contact) and never cross backlash. Motor-side oscillation was 4.6–5.7 µm
  peak to peak at the contact (3.4–4.2° at the motor shaft) with dither, against
  2.5–3.3 µm without it.
- **Not covered.** The gear's presliding compliance is unmeasured, and the
  simulated brush, commutator and gear wear are absent. So "no reversal" and the
  copper figures are model statements.

## 4. Dither duty cycling: does One gram survive?

**Takeaway: no, not with a simple on/off gate.** Every gate that switches the
dither off within the One-gram job cost One-gram devices. Turning the dither
off moves the force, because friction re-locks the gear. The relaxation
predictor also loses the motion it needs.

Gate rule (`dg_on`): dither runs only while the request moved by more than
0.5 mN within the last `dg_hold` seconds. This uses only the controller's own
command history.

| Arm | One gram (alt / ref 19) | Retention | Paired vs frozen rows | Mean dither-on fraction, One gram / Hold |
|---|---|---|---|---|
| always on (frozen) | 25 | 0.956 | — | 0.62 / 0.73 |
| off 1.0 s after a change | 25 | 0.956 | +0 −0 | 0.62 / 0.60 |
| off 0.3 s after | 21 | 0.929 | +0 −4 | 0.52 / 0.22 |
| off 0.1 s after | 23 | 0.947 | +3 −5 | 0.28 / 0.11 |
| off 0.05 s after | 21 | 0.947 | +3 −7 | 0.19 / 0.08 |
| no dither | 15 | 0.943 | +4 −13 | 0 / 0 |

Ramped gates are being run (section updated when finished).

What this does not cover: the One-gram job is 1.4 s long, so a gate longer than
about 0.6 s never closes inside it. Its saving applies only to longer holds than
the bench contains.

## Failed hypotheses

- "A 4-value τ grid is enough": failed, One gram 22 vs 25.
- "The guard returns every fault to plain mode 4": failed for slip-contaminated
  fits in One gram (0 vs 16).
- "Dither only during requested changes keeps One gram": failed for gates of
  0.05–0.3 s.
- "Dither costs copper in a hold": not at 1 N, where the dithered hold used less
  copper than the undithered one in 3 of 4 devices.

## Reproduce

```
revc/force/affordable/team/q   python3 -B -m revc.force.affordable.team.embed2.bench      # build (once)
revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.embed2.hand
revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.embed2.identity development 0 1
revc/out/affordable/team/embed2/rundev.sh                                                  # 8 light jobs, ~11 min
revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.embed2.summarize all development
revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.embed2.dithermech 4
revc/force/affordable/team/run python3 -B -m unittest revc.force.affordable.team.embed2.test_embed2
```

## Files

- Code: `revc/force/affordable/team/embed2/` (`sim/`, `bench.py`, `evalx.py`,
  `summarize.py`, `identity.py`, `hand.py`, `dithermech.py`, `probe.py`,
  `test_embed2.py`).
- Outputs: `revc/out/affordable/team/embed2/` (`runs/*.csv`, `summary_*.json`,
  `hand.json`, `dithermech.json`, `identity_*.json`).
