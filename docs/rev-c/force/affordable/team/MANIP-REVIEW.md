# Verifier review of MANIP.md (families 6–9)

**Verdict: the model and its numbers hold up. Two of the headline conclusions
are overstated.** The code reproduces. All 8 hand-calculation tests pass. No
controller reads hidden truth. Every stored number I checked matches its CSV
or summary.

The two overstated conclusions:

1. "Family 9 needs a placement observable" and "the 17:24 leader fails family 9
   as specified" are not true of the hardware. With no placement observable,
   the leader's hardware passes family 9 at 78/96 (retention 0.857, above the
   75% family floor). It needs only a different controller: blind over-travel
   past the deepest possible support. This is a loophole in the protocol and the
   scoring conventions. It does not show that tilt is needed.
2. The family 8 sensor requirement (about 2 mN rms or less, an output period of
   2 ms or less, a delay of 4 ms or less) is what gives about 100% retention. The
   75% floor does not need it. On the leader, 3.6 mN rms (the reference bridge's
   own noise) keeps 0.871. A 4 ms output period keeps 1.000 and a 7 ms delay keeps
   0.984.

Family 7 also never credits a detected and recovered slip in any design. "Sensing
gives no gain in F6/F7" is therefore built into how F7 is implemented. The
simulation did not find it.

All numbers below are **simulation** in the investigator's NEW reduced-order
model on **development** objects. I ran nothing on transfer or choice
populations. I edited none of the investigator's files. Scratch scripts and
outputs are in `revc/out/affordable/team/verify-manip/`.

## One line per claim

| # | Claim (short) | Verdict | Why |
|---|---|---|---|
| 1 | Tested two-finger F6–9 model, priced signals only | **reproduced** | 8/8 tests pass (21 s). No information leak found. Cited constants match `prototype.py` and `world.def`. Minor problems are listed below |
| 2 | F6/F7 test squeeze margin; sensing gives no gain | **overstated** | The numbers reproduce, including the hand budget (97%, 98.4%, 5 infeasible). But **0 F7 successes in any design come from a detected-and-recovered slip**. Every success is a case with no slip. "14–18 lost for every design" is really 12–24 |
| 3 | F9 needs a placement observable; tilt sweep 0/25/79/92/92 | **overstated** | Dead-reckoning failure reproduced (92/92 carried cases dropped; the claim says 96/96). Blind over-travel with no observable gives **78/96** on the leader's hardware |
| 4 | Level detector fails on relaxing surfaces; step detector immune | **reproduced** | Re-run at g = 0.3: level 13/96, step 92/96, the same as `exp_relax_5.csv` |
| 5 | F8 needs at most ~2 mN rms, at most 2 ms period, at most 4 ms delay | **overstated** | The F8 numbers match the CSVs. On the leader: 3.6 mN gives 66/96 (ret 0.871), 4 ms period 96/96, 7 ms delay 93/96. The 4 ms delay was never varied (all runs draw 1–4 ms). Collision p95 is 0.47 N for `hpcb_sl`, not "at most 0.27 N for all designs" |
| 6 | Correction: the soft law is per-device material, so equal-contact results are primary | **reproduced** (defaults) | `world.def` pad 0.00157 / power 0.40 confirmed. I did not check the device-0 draw (0.00201 / 0.483) |
| 7 | Geared drive: ki 30 overshoots (F6 0/96); ki 5 + 0.3 N deadband fixes it (91) | **plausible, not reproduced** | Not re-run. Stored CSVs are consistent. "Halving the gain" is wrong: the sweep went from ki 30 to 10 |
| 8 | The 17:24 leader fails F9 as specified (0.743); tilt gives 0.982, fresh 0.974 | **overstated** | lead_plain F9 = 0 and lead_tilt F9 = 88 reproduced. The 0 comes from the dead-reckoning controller the investigator gave it, not from the hardware (see claim 3). Dither in the leader spec is not modelled and could trip the 36 mN step detector |
| 9 | Sensor gain must be known to ~5%; force-constant error 2–10% is harmless | **plausible, not reproduced** | Not re-run. CSVs are consistent. It was measured on `cand_gimbal` (stiff face), not on the leader. It depends on the 5 N target sitting 1 N below the 6 N limit |

## Details

### Information leaks and population hygiene: none found

- Controllers (`Ctl.update`, `_grip_targets`, `_slip_detector`, `_release`,
  `obstruction`) read only `Sim.sense()` outputs. Those are the quantized
  encoder, noisy current times the **nominal** `k`, the delayed and noisy force
  and shear readings, the controller's own commands (arm trajectory, targets)
  and declared `Finger` fields. The true force constant `sim.kN`, the per-device
  friction `sim.dry`, mass, μ and table height are used only in physics and
  scoring.
- The hidden events (friction fall, lowered table, relaxation, vibration) change
  the plant directly. No controller reads them.
- All tuning used `development` seed 0 (dev96). `fresh128_s1` is a separate
  development draw (`default_rng([741, 100000, 1])`), so it is a fair re-check
  but not a holdout. The investigator says so. `score.py` refuses `transfer` and
  `choice`.
- Bootstrap resamples whole cases (one object plus both finger devices), as the
  protocol requires.

### Claim 1: the model and its tests

- `revc/force/affordable/team/run python3 -B -m unittest revc.force.affordable.team.manip.test_manip`
  gives 8 tests OK in 20.9 s.
- Constants checked: `prototype.py` lines 15–18, 27 and 35 (k_static .52/.28,
  rub .79/.90, current rms .0007/.0014, feed .16/.21). `world.def` pad, power,
  `noise_uV` 0.37, `signal_uV` 5000 and `range_N` 49.03 give 3.63 mN.
- Two undeclared additions: `visc + .5` and `mr = inertia + .003`
  (`model.py:drive_params`). They are small, but they are not in the cited source.
- `test_tilt_coupling_static` mostly restates the fingertip equation
  `af = (S + cT − N)/m` at steady state. It checks the integration, not the tilt
  physics. **No test checks placement detection.** For example, a hand calculation
  of the placement step ΔN against the 36 mN threshold, including the
  series-spring and position-hold compliance, would explain why c = 0.15 gives
  only 25/96. Fix: add that test.
- The `test_slip_family_matches_friction_budget` docstring says ±6%, but the code
  asserts 8%.

### Claim 2: F7 never exercises detection and recovery

From `dev96_final/cases.csv`:

| Design | F7 cases that slid > 0.1 mm | Of those, successes | F7 successes with no slip |
|---|---|---|---|
| ref (shear, adaptive) | 23 | **0** | 72 |
| ref_fixed | 20 | 0 | 76 |
| gm28_skin | 22 | 0 | 73 |
| cand_gimbal_soft2 | 20 | 0 | 76 |
| lead_tilt (no slip detector) | 19 | 0 | 76 |

Hand budget: 77 of 96 objects hold at 5 N after the fall, and 91 are feasible at
7.5 N. So about 14 cases could in principle be recovered by squeezing harder. The
reference's reflex recovers none of them. The F7 score is therefore decided
entirely by grip margin before the event. That is why designs with no slip
detector (`gm28_sl`, `lead_tilt`, `slip="none"`) retain 0.96–0.97.

A strict reading of PROTOCOL F7 ("Detect the slide or impending slip … and
recover") would treat these designs differently. Under the investigator's reading
(detection required only if the event slide exceeds 0.1 mm), they pass. The
conclusion is honest within that convention, but it needs saying up front.

Fix: (a) report this count. (b) Check whether the reference reflex is
under-designed or recovery is physically impossible within 2 mm, by a hand
calculation of slide during detection plus ramp. (c) Ask the integrator to freeze
the F7 detection rule.

### Claims 3 and 8: family 9 without any placement observable

Scratch copy `verify-manip/fam_blind.py` changes only three things: the descent
speed, the descent floor and the release ramp. A new `release="blind"` never
fires a detector, so the finger releases when the arm reaches the floor. The
hardware is `lead_plain`: no tilt, no shear sensor.

| Descent speed | Floor below nominal | Release ramp | F9 (96 dev) | Nominal | Delayed |
|---|---|---|---|---|---|
| 20 mm/s | 12 mm | 60 N/s (investigator's values) | 0 (32-case run) | 0 | 8/32 |
| 34 mm/s | 9.5 mm | 400 N/s | **78/96, retention 0.857** | 78 | 92 |
| 25 mm/s | 9.0 mm | 400 N/s | 0/96 | 0 | 92 |

The same script reproduces lead_plain F9 = 0 and lead_tilt F9 = 88 under the
investigator's settings (`blind_ret.txt`). Blind over-travel passes because:

- the delayed support is never more than 8 mm deep;
- the protocol has no limit on how hard the object is pressed into the table or
  how far the pads slide after placement (median press is 7.2 N above the
  object's weight);
- the descent stays just under the investigator's own 35 mm/s "early drop" impact
  convention.

This is a protocol loophole, not a design I recommend. Pressing 7 N into the
table and dragging the pads would be unacceptable for a fragile object. It does
show that the F9 result depends on conventions, not on hardware. "The leader
fails F9 as specified" is true only of the dead-reckoning controller the
investigator chose. With a different controller, the leader's mean 6–9 retention
is about 0.957, not 0.743.

Fix in the protocol, not the design: draw the delayed-support depth from an
unbounded or much wider range (for example up to 20 mm). Or add a placement
press-force limit or a pad-slide limit. Then rerun lead_plain blind. Once one of
these is in place, tilt or another observable really is needed, and the tilt
sweep is the right evidence.

Also not modelled for `lead_tilt`: the leader's dither (about 1.2–1.5× the
measured band, bulletin 17:24). A ripple above 36 mN in the 30 ms window would
release the object early. The investigator lists this as next experiment 6. It
should come before tilt is frozen.

### Claim 5: what family 8 actually needs

Re-run on the leader (`lead_plain`, soft contact, 96 dev), `f8_checks.txt`:

| Sensor change | F8 | Retention |
|---|---|---|
| 1 mN, 1 kHz, 1–4 ms delay (as given) | 96 | 1.000 |
| 3.6 mN rms (reference bridge noise) | 66 | **0.871** |
| 5 mN rms | 22 | 0.339 |
| 1 mN, 4 ms output period | 96 | 1.000 |
| 1 mN, 7 ms delay on every device | 93 | 0.984 |

The 75% family floor is crossed somewhere between 3.6 and 5 mN rms. "About 2 mN
or less, 2 ms or less, 4 ms or less" is a target for full retention, not a
requirement. The delay limit is just the range that was drawn. The investigator
is right that F8 depends strongly on the convention (onset 1/2/5/10 mN gives the
reference 30/62/94/96). The reference itself passes only 62/96 with a median
latency of 15 ms, which equals the limit.

### Minor discrepancies

- Bulletin 17:21 gave relaxation counts of 41 and 17. The report gives 37 and
  13. The CSVs and my re-run give 37 and 13, so the report is right.
- The `gimbal_lean` price is cited as $154.81–$164.78 from bulletin 16:46.
  ECON.md now lists $160.28. Use the current figure.
- "96 cases take about 20 s per design": the families together took longer in my
  runs (F9 alone is about 10 s for 96 cases). This does not matter.

## Reproduction (verifier)

```
revc/force/affordable/team/run python3 -B -m unittest revc.force.affordable.team.manip.test_manip
RTIMEOUT=300 revc/force/affordable/team/run python3 -B revc/out/affordable/team/verify-manip/run_blind.py 96
RTIMEOUT=300 revc/force/affordable/team/run python3 -B revc/out/affordable/team/verify-manip/run_blind_ret.py
RTIMEOUT=200 revc/force/affordable/team/run python3 -B revc/out/affordable/team/verify-manip/run_checks.py f8
RTIMEOUT=200 revc/force/affordable/team/run python3 -B revc/out/affordable/team/verify-manip/run_checks.py relax
```

All runs were light, one at a time. I did not use the heavy queue.
