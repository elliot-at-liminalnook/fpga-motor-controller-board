# Verifier review of `econ` (economics), 2026-12-16 (17:56 EST)

**Verdict: the price arithmetic stands, and the priced mechanics survive on transfer; the headline still overstates what has been shown at $139.69.** Every dollar figure I re-computed matches the code to the cent, and the vendor prices I re-read (Pololu 3071, Phidgets 3132) match. Econ joined a price for one build to a pass result for another (adversary 17:31 kept the reference cable and face). I ran the gap: econ's priced spring and flexure pivot plus control's creep term on the same 96 transfer devices keep **96.3% [94.2, 98.0] with the plain creep term and 98.3% [96.9, 99.3] with the gated one, every bench family ≥ 84%, 0 exceptions** (simulation). So the spring and pivot do not cost the pass. What remains unshown: the pass with the per-unit cell-gain and friction spread that the priced station exists to remove (no such run passes One gram yet), families 6-9 (F9 0/96 per manip), 128 devices, and the cheap face. "$150 tier met in simulation" should read "met on six bench families with ideal per-unit sensors, pending the station-with-spread run".

All numbers below are labelled: calculation, simulation, or source price (vendor page read today). Nothing is measured.

## One line per claim

| # | Claim (econ) | Verdict | Why |
|---|---|---|---|
| 1 | n20_capstan_cell is $159.14 / $149.17 / $139.69, and passes every floor | **Price reproduced; "passes every floor" overstated** | Hand sum matches all six components. The gain-station share in the JSON report is wrong ($9.59; code gives $13.81). My transfer run closes the spring/pivot gap (96.3% / 98.3%), but no run combines creep with per-unit spread and the priced station, and families 6-9 are not passed (section 2). |
| 2 | Reference $923.23 full; COST.md left out $71.50 + $43.38 + $3.33 | **Reproduced, wording slightly overstated** | Numbers match. COST.md did not hide these: it listed yield (10 starts, $942) as a sensitivity and said the $3,470 station was excluded. The reference also gets the dearest station; with the same dead-weight station it is $883.17. |
| 3 | $25 impossible, $50 impossible with paid labor, $75 only production FIT0483, $100 not at batch 8 | **Reproduced** | Zero-labor floor $54.82, production zero-labor $40.64 / $58.19, production $74.19 / $91.80, micro_lean_enc dead weight $114.54. Conditional on the station being required (calib). |
| 4 | Priced mechanics cost no measurable capability; 2 kN/m best, "worth several points" | **Supported on transfer (my run); dev evidence alone was overstated** | Econ's dev files reproduce, but there One gram had 10 reference successes (protocol needs 24) and 2.0 vs 2.6 vs 4.0 kN/m differed by 1-3 devices. On 96 transfer devices with gated creep: 2 kN/m 98.3% vs 2.6 kN/m 96.8% (Fragile 93/96 vs 87/96), so 2 kN/m is better by about 1.5 points, not "several". |
| 5 | Station required; dead-weight saves $19.46 | **Reproduced (price); evidence partly stale** | $159.14 − $139.69 = $19.45. ECON.md still quotes calib 17:29's 92.1%, which calib withdrew at 17:37 (truth leak in the breakaway test; corrected 90.9%). Calib's with-variation results never passed the One-gram floor (68%) and were run without creep. |
| 6 | FIT0483 route $114-$134, weaker evidence | **Reproduced** | micro_lean 92.8% / 93.5% and hpcb 91.3% match the CSVs; prices match. One gram unresolved (10 ref successes), as econ says. |
| 7 | Sensorless, smart servos, Hall pair, 150:1 N20 fail on physics | **Plausible, not re-run** | Prices reproduce ($95.70 n20_cur, $136.47 n20_cell_direct, $158.27 hall2). Capability numbers are other investigators' and were not re-run here. |
| 8 | Labor dominates: $8.44 per 10 min, batch moves $1.86-$4.13, robot 8 adds $21-$25, motor 10-18% | **Reproduced, ranges cherry-picked** | 10 × 9/8 × $45/60 = $8.44. Batch 1 is +54% to +67% across the surviving designs (micro_lean +54%, n20_lean +53% fall outside the quoted 57-67%); micro_lean moves $1.35 at batch 48. Not material. |
| 9 | DIY pair $539 vs $1,732 | **Reproduced** | cost.diy matches; eight for $837 ($104.63 each). |
| 10 | Search snippets wrong; read vendor pages | **Plausible** | Not re-checked at LCSC. The Pololu and Phidgets pages I re-read match prices.csv exactly. |
| 11 | Wear is the main lifetime risk; motor replacement $19.35/hinge-year | **Reproduced (arithmetic), allowance** | 0.5 × ($27.45 + 15 min × $0.75) = $19.35. Rates are allowances. Re-identification labor priced at zero relies on calib's breakaway test, which (17:37) needs a population correction and has not been run with creep plus wear on the priced stack. |

## 1. Price reproduction (calculation)

Ran `python3 -B -m unittest revc.force.affordable.team.econ.test_cost revc.force.affordable.team.econ.test_priced_sim`: **23 tests, OK.** I did not run `cost.main()` because it rewrites econ's output folder. I recomputed the numbers in-process (`revc/out/affordable/team/verify-econ/recompute.py`).

Independent hand sum for the leader, which has **no test of its own** (the tests cover hall2 and micro_lean, not n20_capstan_cell):

- Parts per start: Pololu 3071 $25.25 (5+ break, 9 starts) + MT6701 1.6427 + magnet 1 + sensor PCB 1.5 + print 1.5 + capstan 1 + tendon 0.5 + pivot 1.5 + pad 1 + fasteners 1 + harness 4 + Phidgets 3132 6 + spring 1.5 = $47.39; × 9/8 = **$53.32**.
- Labor (70 + 10) min × 9/8 × $0.75 = **$67.50**. Board: (12 × 1.3752 + 3 × 5.6308 + 36 + 36 + 3 × 2.22 + 3 × 4.4135)/24 = **$5.22**. Robot $235/24 = **$9.79**. Infra (20 × 3 + 60)/24 × 0.75 = **$3.75**. Basic station $1,565/80 = **$19.56**. Total **$159.14**.
- Dead weight: station $265.06/80 = $3.31, calibration 6.2 min: **$139.69**. Gain set: station $1,105/80 = **$13.81** (not $9.59 as the JSON report says; ECON.md and scenarios.csv use $13.81), 5 min: **$149.17**.
- Monte Carlo: P(≤$150) 0.356 dead weight, 0.174 basic; median $161.90 / $188.45. Matches.

Fix suggested: add a hand-calc test for n20_capstan_cell itself, since it is the headline number. Correct "$9.59" in the report.

**Small omission (source price, TI product page read 2026-12-16):** the DRV8833 operates from 2.7 to 10.8 V (11.8 V absolute maximum). The priced robot supply is 12 V. A regulator (or a lower-voltage supply) is needed and is only implicitly inside the $1.50/channel passives allowance. Pololu 3071 is a 6 V motor, stall 1.5 A "extrapolated, theoretical" (pololu.com, read today); the DRV8833 PWP is rated 1.5 A RMS, 2 A peak per bridge at 5 V, 25 °C, so current limiting is required. Cost effect under about $1 per hinge; worth a line in the BOM.

**Station asymmetry (calculation):** the reference is charged the $3,470 station and the candidates the $1,565 or $265 one. With the same dead-weight station the reference is $883.17, ratio 6.3 instead of 6.6. Not material, but "the same boundary" should say the stations differ.

## 2. Capability behind the price (simulation)

What econ cites (adversary 17:31, 96 transfer, 96.05%) used `attack.ASSEMBLED['n20cap_rigid']`: the frozen bench's **reference progressive cable and face**, Phidgets-like cell with **one gain (beta 1.005) for every device**, and the drive's friction **identical on every device** (I confirmed `q.world` dry, per_load, viscous are the same nominal values on development devices 0-3). So:

- The priced spring and pivot were never run with the creep term on transfer. Econ's own priced run was on 24 development devices without creep.
- The station econ prices exists to remove per-unit gain and friction spread, which the passing run does not contain. Calib's runs that do contain it (17:29, corrected 17:37: 90.9% [86.8, 94.4] dev, One gram 68%; 17:40 at 1% spread: 91.6%) were without the creep term and did not pass the One-gram floor.
- Families 6-9 are not in the bench; manip 17:32 found F9 Put-down 0/96 for this candidate without a placement observable. The protocol averages ten families with a 75% floor on each, so "passes every protocol floor" is true only for six families.
- 96 devices < the 128 pairs the protocol requires for a final comparison, and One gram is 40/50 retained (binomial roughly 66-90%), close to the floor (adversary's own caveat).
- Adversary 17:39: with the plain creep term, 4 mN output-hinge friction drops One gram to 36% and wear ×1.2 removes it. Econ's flexure pivot (zero friction in the model) is the right answer to the first; the gated creep (control 17:44) was not in the cited run.

**My run (simulation, transfer devices 0-95, same devices and reference as adversary 17:31; control bench build 590fea37; exceptions counted: 0).** Econ's priced stack `priced_sim.assembled` (N20 10:1 + 10:1 capstan, MT6701, 3 N dither, Phidgets-like cell, free-air tare, linear series spring, flexure pivot 150 N/m, no output friction) with control's creep term. Nothing tuned; one evaluation.

| Config | Retention [95%] | Touch | Fragile | One gram (alt/ref, kept) | Hold | Squeeze | Track |
|---|---|---|---|---|---|---|---|
| Adversary 17:31 (reference cable and face, plain creep) | 96.05 [94.0, 97.9] | 100 | 100 | 55/50, 80% | 100 | 96.3 | 100 |
| Priced, 2 kN/m, plain creep | 96.26 [94.2, 98.0] | 100 | 96.9 | 55/50, 84% | 100 | 98.8 | 97.9 |
| Priced, 2 kN/m, gated creep (control 17:44) | 98.26 [96.9, 99.3] | 100 | 96.9 | 64/50, 96% | 100 | 98.8 | 97.9 |
| Priced, 2.6 kN/m, gated creep | 96.84 [95.2, 98.3] | 100 | 90.6 | 81/50, 96% | 100 | 97.5 | 96.9 |

Check: retention recomputed by hand from the per-case detail (reference-and-candidate over reference, per family, then the mean) equals the summary to 1e-4 for all three. Reference successes per family 96/96/50/96/81/96, identical to adversary's run, so the devices match. The priced mechanics cost about 3 points in Fragile and Track and nothing in the mean; the gated creep term lifts One gram from 84% to 96%.

What this run still does not include: per-unit cell gain and drive friction spread (so the station's job is absent), output-hinge friction, wear, the priced pad (the face is the reference's), families 6-9, and 128 devices. Files: `revc/out/affordable/team/verify-econ/priced_creep_transfer_96_0.csv` and `_detail.csv`, script `priced_creep_transfer.py` in the same folder.

**Next run that would settle claim 1:** the same stack with calib's hidden per-unit variation (`team/calib/candidate.py`), the dead-weight station's gain point and the corrected breakaway test, plus gated creep, on transfer. If One gram stays ≥ 75% there, the $139.69 headline is supported on six families.

## 3. Information leaks (code read)

None found in econ's code.

- `free_air_tare` (adversary, used read-only) runs the device with zero request and withdraw, and averages the **sensed** reading. It is a declared procedure using a priced sensor.
- `D.make(..., world=RIGID)` calls `calibrate()`, which copies plant friction, drag, backlash and inertia into the law. That would be an oracle if the plant varied per device, but in this drive model it does not (checked on four devices): it sets nominal values. The consequence is not a leak but a realism gap: no per-unit drive spread (calib's point).
- `dith()` converts dither with the law's nominal N/A. No device truth.
- Development devices only; nothing tuned (spring rate chosen after looking at 24 dev devices, which is selection on development, allowed).
- Econ detail CSVs have no empty `peak_N` rows, so no silently swallowed exceptions in the 24-device runs.

## 4. What I did not check

LCSC prices, the Kern weight GBP conversion, labor minutes (allowances, unverifiable), other investigators' capability numbers in claim 7, and whether an MT6701 magnet fits the 3071 back shaft.
