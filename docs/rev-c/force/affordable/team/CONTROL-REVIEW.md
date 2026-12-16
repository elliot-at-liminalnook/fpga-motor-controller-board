# Independent review of the control investigator's report (CONTROL.md)

**Reviewer:** independent verifier, 2026-12-16, 17:58–18:20 EST. All numbers
are simulation on the frozen bench or control's copy of it. There are no
physical measurements. My scratch scripts and outputs are in
`revc/out/affordable/team/verify-control/` (`vt.py`, `va.py`, `vp*.py`, `*.csv`, `*.log`).
I did not edit the investigator's code.

## Verdict

**The gated creep result holds up. Two supporting explanations do not. One
claim about breadth is overstated.**

- The headline development numbers reproduce exactly. The gated type-2
  ("creep") term also holds on 64 fresh **transfer** devices, which I ran as
  verifier. With no hinge friction, retention goes from 0.940 to 0.976
  [0.955, 0.992] and One gram from 23 to 31 of 34, with no losses.
- **Overstated:** the claim of "no losses at every friction level". With a
  5 mN hinge on transfer, gated creep gains 8 one-gram cases but **loses 3**
  (medium devices 7 and 39, hard device 61; p = 0.23). Mean retention goes
  only from 0.935 to 0.953 [0.924, 0.978].
- **Overstated:** nearly all of the gain is one simulated material. Every gain
  on development and transfer is the bench's "delayed" pad (7 of 7) plus one
  wu_b pad. When that pad's middle relaxation time is halved, plain mode 4
  already passes and gated creep **loses 2 of 7**.
- **Refuted:** the "0.3–0.5 gf stick-slip quantum, independent of pulse width".
  The investigator's short pulses had been fired at larger amplitudes, set by
  the controller's own breakaway search.
- **Refuted:** the explanation that dither aliasing causes the Squeeze loss at
  400 Hz. The loss is the same with the dither off.
- **No information leaks found** in the controller or estimator code. There
  are some oracle shortcuts, and they are labelled (listed below).
- The investigator's tests pass: `python3 -B -m unittest ...test_copy
  ...test_handcalc ...test_creep` ran **8 tests OK in 4.2 s**. The report says
  7.

## One line per claim

| # | Claim (short) | Verdict | Basis |
|---|---|---|---|
| 1 | Mode 4 is type-1. The relaxation lag `move/(omega*comp)` shrinks between windows and reads as a 0.4 gf step error. | **Reproduced, but the hand check is circular** | test_creep passes. The "hand" prediction divides the *simulated* `desired_v` by the controller's own gain, so it restates the control law. It does not predict the relaxation rate independently. My perturbations of the relaxation time constants support the mechanism. |
| 2a | Gated creep on the leader, development 0–63: 0.942 → 0.988 [0.971, 1.000]; One gram 20 → 28; 5 mN 0.936 → 0.982 | **Reproduced** | My re-run of creep_cand is bit-identical to `gate_od0._*`. pairs.py gives the same intervals and gains, p = 0.0078. Fragile is 62/64 at 5 mN. 40/64 absolute is confirmed. |
| 2b | (new) Same law on transfer 0–63, no hinge | **Supports the claim** | 0.940 → 0.976 [0.955, 0.992]; One gram 23 → 31/34, 8 gains, 0 losses. Squeeze loses 1 (wu_b device 57, travel 8.006 mm against the 8 mm limit). |
| 2c | "No losses at every friction level"; 0.982 with a 5 mN hinge | **Overstated** | Transfer, 5 mN: 0.935 → 0.953 [0.924, 0.978]; One gram 23 → 28/34, 8 gains and **3 losses** (p = 0.23). Squeeze 52 → 50. Transfer at 2 mN behaves like 0 mN: 0.976, no losses. |
| 2d | The gain shows the one-gram gap is closed | **Overstated** | Every gain is the "delayed" material (one fixed Prony model, `relax.rapid()`, pad ±10 %) plus one wu_b. Halving t2: mode 4 already passes 7/7 and gated creep gives 5/7. Doubling t2 or t3, halving t3, or doubling g3 keeps the gain (6–7 of 7–8). Transfer uses the same eight materials, so it cannot test other relaxation laws. |
| 3 | Ungated creep winds up with hinge friction; the gate is a graceful fallback | **Reproduced, with a caveat** | Tune gate sweep (`cw_*`) and development combination (`combo_*`: 7 / 3 / 9 of 14) recomputed and match. New transfer check of the adversary's combined case (wear ×1.35 with old constants, 4 N dither, 4 mN hinge): 0.910 → 0.953 [0.926, 0.976], One gram 19 → 29/34, **0 one-gram losses**, Squeeze −2. But at a plain 5 mN hinge on transfer the gate is worse than no creep on 3 devices (2c). |
| 4 | Creep helps motor-encoder gearmotors with a band-sized dither, not stock-encoder ones | **Reproduced** | Re-ran creep_geared micro, development 0–31: bit-identical. pairs: Pololu 0.942 → 0.976 (6/0, p = 0.031); FIT0483 0.942 → 0.965 (4/0, p = 0.125, *not* significant). Tune `cd_t_*`: 6 → 5 and 5 → 6 of 18. |
| 5 | Presliding gear and a 4 N dither take One gram below the floor | **Reproduced (statistics)** | `lead_*` recomputed: 3 N presliding 16 → 23/29 (1 loss, device 60); 4 N presliding 12 → 19/29 (0.655). Ungated refinement at ×2 and ×4 agrees within 0.003 gf per device, so the bench has converged. |
| 6 | Retuning mode 4 *cannot* make a stock-encoder gearmotor pass One gram | **Overstated (wording)** | tune4 is confirmed (best 1/4 retained, 8 devices, only 4 reference successes, 12 settings per motor). The direction agrees with the 64-device result (mode 4 retains 3/29 and 6/29). Two parameters on 8 devices do not support "cannot". Observer and model-based designs were not tried, as the report says. The breakaway hand test passes (0.114 A). |
| 7 | Mode 5 impulse is cheaper than dither but not more capable, and needs fast sensing | **Reproduced (counts)** | `fin5_f3_*`: 9/29 and 5/29. `dither_ref_development_*`: dither 11 and 16, mode 4 3 and 6. Heat and reduced-sensing runs not re-run. |
| 8 | A pulse makes a 0.3–0.5 gf quantum regardless of width; the width-squared hand model is falsified for short pulses | **Refuted** | At the hand model's own amplitude (1.05 × half band, adaptation off; Pololu model, devices 5 and 13), 0.5/1/2 ms pulses move a median of 0.003/−0.001/0.002 gf. That agrees with the hand model's 0.003–0.04 gf. 3/5/8 ms move 0.39/1.65/3.9 gf. In the investigator's adaptive run, the short pulses were fired at **1.13–1.60 ×** half band, but `test_pulse_scaling` compares them with the hand model at 1.05 ×. From 2.2 to 2.8 ms the moves range from 0 to 0.3 gf (interquartile range), so there is no fixed minimum step. What does exist: a sharp breakaway threshold, and above it a response about 4 × steeper than the hand model. |
| 9 | Cogging feedforward works with an exact map and degrades with phase error | **Reproduced (counts)** | `cog_k25`: absolute 1/10/0, 4/15/7, 4/15/3, 2/13/1. The "exact map" is the plant's own harmonic and phase, an oracle. It is labelled as one. |
| 10 | 400 Hz force reading loses Squeeze *because* the 239 Hz dither is above Nyquist | **Refuted (cause)** | Candidate, development 0–31, ki 0, Squeeze retained: 400 Hz + 239 Hz dither 17/26 (reproduced); 400 Hz + **no dither 17/26**; 400 Hz + 150 Hz dither 16/26; **800 Hz** + 239 Hz 24/26; nominal 25/26 (no dither also 25/26). The loop needs a faster force reading whether or not it dithers. The integrator request "well above 2 × 239 Hz" has the right direction but the wrong cause. |

## Information-leak audit (code read)

- `motion.inc` creep block: it uses `error_f = set − mean` (`mean` is the
  filtered *sensed* reading, control.hpp:49), the controller's own command `move`, and
  `comp` (nominal law constants). The gate uses a low-pass of `move`. It reads
  no plant state, true force, material or device index. All devices get the
  same constants.
- `impulse.inc` (mode 5): it uses `mean`, its own command history, and the law
  constants `coulomb`, `traction` and `newton_A`. In `motors/drives.configure`
  these come from the catalogue model of each drive. They are nominal values
  for the drive type, not per-device values. Clean.
- Free-air tare (adversary's `free_air_tare`) averages `y.sensed` with zero
  request. It is a declared procedure, so clean.
- The populations were used correctly. Gains, the gate threshold and the
  impulse settings were chosen on tune. Development was used for stress tests
  and design iteration, which the README allows. The development numbers are
  therefore not held out. Transfer, which I ran, is the only held-out evidence.

**Shortcuts, all labelled, but readers should know them:**
- `law_scale`, described as "re-identified ×1.5", sets the controller's
  constants to exactly the scaled plant values. That is an ideal calibration.
- The cogging map is an oracle.
- The leader runs use `cheap()`, which keeps the reference cable and compliant
  face. The price quoted next to it ($149–159, econ) is for a build with a
  2 kN/m catalogue spring and a flexure pivot. The headline puts that price
  next to a retention from different mechanics.
- The sign test (p = 0.008) treats the 8 gains as independent. Seven of them
  are the same material model.

## Fixes I would ask for (not made; the investigator's code was left untouched)

1. Replace the creep "hand calculation" with an independent prediction of the
   motion needed to follow the relaxation. Derive it from the `rapid()` Prony
   constants (g1–g3, t1–t3) and the pad law at 4.5 N, and compare that rate
   with the simulated `desired_v` at the three windows. The present test
   divides simulated `move` by the controller gain.
2. Redo `test_pulse_scaling` at matched amplitude (`imp_adapt=0`, fixed width
   and amplitude), or pass each pulse's actual amplitude to `handcalc.pulse`.
   Remove the "quantum independent of width" sentence. Report the breakaway
   threshold in width and the slope above it.
3. Remove the dither-aliasing explanation of the 400 Hz Squeeze loss. State
   the requirement as a force-loop rate (400 Hz fails, 800 Hz nearly passes),
   whether or not the drive dithers.
4. Qualify the 5 mN claim. On transfer the gate does not prevent windup losses
   on medium and hard objects. Those objects already sit near the 0.25 gf limit
   without creep (hard median 0.22 gf).
5. Add a test with a faster-relaxing material (t2 × 0.5), where gated creep
   loses 2 of 7. It would guard against tuning the term to one relaxation
   spectrum.
6. Correct the report: 8 tests, not 7.

## Reproduction (from the repository root)

```
# tests
revc/force/affordable/team/run python3 -B -m unittest revc.force.affordable.team.control.test_copy \
  revc.force.affordable.team.control.test_handcalc revc.force.affordable.team.control.test_creep
# headline, bit-identical to gate_od0._*
for s in 0 32; do for k in 0 1600; do RTIMEOUT=118 revc/force/affordable/team/run python3 -B -m \
  revc.force.affordable.team.control.creep_cand 32 $s development 1,2,3,4,5,10 $k ../verify-control/v_gate0_${s}_$k 1 \
  "{'world':{'output_dry':0.},'law':{'creep_vfc':1.5,'creep_vmin':.0002}}"; done; done
# transfer (reference + ki 0 + gated), hinge 0 / 2 / 5 mN
V=revc/out/affordable/team/verify-control
for h in 0 0.002 0.005; do for s in 0 32; do HINGE=$h revc/force/affordable/team/run python3 -B $V/vt.py transfer $s 32 tr_h${h}_$s; done; done
python3 -B $V/va.py tr_h0.005_0.csv,tr_h0.005_32.csv
# relaxation perturbation on development delayed + wu_b devices
DEVS=2,10,18,26,34,42,50,58,1,9,17,25,33,41,49,57 revc/force/affordable/team/run python3 -B $V/vt.py development 0 0 rx_t2x0.5 '{"t2":["x",0.5]}'
# fixed-amplitude pulses; amplitude of adaptive pulses
revc/force/affordable/team/run python3 -B $V/vp.py hpcb 5,13; revc/force/affordable/team/run python3 -B $V/vp2.py
# 400 Hz without dither
revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.control.creep_cand 32 0 development 5 0 \
  ../verify-control/ny_p50_nodith 1 "{'rig':{'force_period':50},'law':{'creep_vfc':1.5,'creep_vmin':.0002,'dither':0.}}"
```

## What this review does not cover

- Families 6–9, the choice population, and any hardware.
- Heat and motion proxies for mode 5, and its reduced-sensing table (not re-run).
- Relaxation laws outside the bench's eight materials, beyond the five
  single-parameter changes listed above.
- The priced mechanics (spring and flexure) combined with gated creep.
