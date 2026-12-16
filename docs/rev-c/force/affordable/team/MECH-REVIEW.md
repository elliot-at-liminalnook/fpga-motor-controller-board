# Independent review of the `mech` report (Mechanical architecture)

**Reviewer:** independent verifier, 2026-12-16, 17:45–18:10 EST. Scratch files: `revc/out/affordable/team/verify-mech/`.
No investigator code was edited. Nothing was committed.

## Verdict

**Mostly supported in direction. Several magnitudes and two design rules are overstated.** The bench
facts reproduce: the output-hinge idealization, the harm from contact-side friction, the cost of low
efficiency, and the side-load bias. All 15 tests pass. I found no information leak: no controller reads
hidden plant state, true force, object identity or the device seed, and no transfer or choice devices
were used. The weak points are these:

- the headline tune numbers (0.926–0.935, and lin2000 at 0.954) are in-sample choices made on the tune population;
- the One-gram family is **unresolved** (fewer than 24 reference successes) on every population used, and this is not stated;
- the printed-flexure rejection uses a Coulomb proxy that probably overstates hysteresis for small motions;
- the "η ≥ 0.9" threshold is not measured;
- M1's benefit holds only inside a narrow friction window: on tune, 8 mN scores 0.898 and 30 mN 0.852, against 0.935 at the chosen 14 mN;
- every retention number keeps the reference's bridge sensor and compliant face. Neither is in the $8–14.

On 32 **transfer** devices (out of sample, run by me), the mechanisms hold up but by smaller margins:
progressive baseline 0.919, linear 2 kN/m 0.941, M1 (14 mN hinge + dither) 0.941, M2 (steel flexure) 0.931.

## One line per claim

| # | Claim (short) | Verdict | Why |
|---|---|---|---|
| 1 | Output-hinge (contact-side) friction is the dominant mechanical failure. The bench sets it to zero for every design. | **Supported** (direction); thresholds medium | I confirmed `output_dry` is unset (0) for both `reference()` and `cheap()`. The output sweep CSVs match the report. The ReferenceHinge and OutputFriction tests pass. The adversary (17:21) and simaudit (17:12) agree independently. The Koyo hand calc is arithmetically correct: 41.15 N × μ × 3 mm / 35 mm = 3.5–5.3 mN. |
| 2 | Choose hinge friction together with dither: 14–20 mN helps a dithered gm28, 4 mN gets neither benefit. | **Reproduced at the chosen point; overstated as a design** | 14 mN reproduces (tune 0.935; transfer 0.941). But on tune, 8 mN scores 0.898 and 30 mN 0.852 (One-gram 7 and 2 of 18). The benefit exists only inside about a factor of 2 around a value chosen on dev and tune, and no hinge specification holds friction there. Hand calc J only computes the ripple amplitude. It does not predict retention, and the test's hand check compares the formula with its own constant. |
| 3 | A steel crossed-strip flexure of 60–100 N/m keeps non-dithered One-gram. A printed-plastic flexure fails from hysteresis. | **Steel part: supported only as "a frictionless hinge works", which the bench assumes anyway. Printed part: overstated.** | M2 is modelled as `guide_k` 60 with no friction. `cheap()` already has `guide_k` 50 with no friction, so M2 is the bench ideal. The printed flexure is modelled as a 14 mN Coulomb dead band equal to the full-stroke hysteresis loop. Material hysteresis scales with the local motion amplitude, and that is tiny in One-gram. Strip buckling is marginal (below). |
| 4 | A linear 2–3 kN/m spring beats the progressive cable on all populations. A ±10% spring needs no rate calibration. | **Supported in sign; tune magnitude overstated** | Transfer: lin2000 +0.022, lin3000 +0.003. Uncalibrated ±10% spring 0.931–0.941, so "no rate calibration" holds; the report's own mismatch evidence came from the *progressive* spring. The tune One-gram gain (7 → 13, p = 0.03) was the best of 4 stiffnesses on tune and does not replicate on transfer (10 → 11; lin3000 10 → 9). The robust gain is Squeeze, through travel. |
| 5 | The transmission must be backdrivable with η ≥ about 0.9. Worm drives lose Squeeze and One-gram. | **Supported for η ≤ 0.5. The "≥ 0.9" threshold is overstated.** | No run at η 0.9. Calibrated η 0.8 **and η 0.6 both** score 0.917, inside the baseline dev CI [0.906, 1.0]. The report omits η 0.6. The drop at η ≤ 0.5 is clear. On tune, η 0.5 scores 0.831. |
| 6 | Motor dry friction, stick-slip and small backlash are nearly invisible; preload hurts. | **Supported, with a scope note** | The CSVs match. Small imprecision: dry friction 0.3 N *nominal* scores 0.940, not 0.964. The stick-slip result covers only the gm28 at 0.079 N base friction. It is not shown for high-friction gear motors. |
| 7 | A folded double-parallelogram guide is needed wherever force is read from a flexure under side load. | **Supported as a beam calculation. The simulation part is near-tautological. "Needed" is too strong.** | The beam model agrees with the exact solution within 3% and with the elastica, and the test passes. But `sideload.py` injects the hand-calculated coupling as `rig.shear`, so sim matching hand mainly shows that a closed loop holds a biased reading. Other remedies are not compared: longer blades, a lower operating deflection, or reading the force away from the guided face. |
| 8 | The mechanism costs $8–14 in parts plus about 1 h; labour dominates. | **Partly supported; low confidence is appropriate** | The shop.csv reference lines are correct ($76, 55 min), but 4 of the 5 are "budget", not listed prices. Starrett 667-6 is $4.50 in prices.csv, but 0.004 in stock is not priced. Every M1/M2 retention number uses the reference's compliant face (shop.csv `guide` $19, 16 min) and bridge sensor. The face is not separately priced inside the $14. |

## Details

### Reproductions run

- `RTIMEOUT=118 team/run python3 -B -m unittest revc.force.affordable.team.mech.test_mech`: **15 tests, OK, 20.0 s** (`verify-mech/tests.log`).
- `verify-mech/vcheck.py transfer 32 transfer` (heavy queue, 2.3 min) writes to my scratch folder and imports
  `sweep.variants`/`evaluate` unchanged. The reference on 32 transfer devices passes One-gram 17, Squeeze 27, and all 32 elsewhere.

| Transfer 32 (out of sample) | Retention [95% CI] | One-gram retained / 17 | Squeeze retained / 27 |
|---|---|---|---|
| cheap baseline, progressive 600 | 0.919 [0.874, 0.961] | 10 | 25 |
| linear 2 kN/m | 0.941 [0.904, 0.979] | 11 | 27 |
| linear 3 kN/m | 0.922 [0.881, 0.962] | 9 | 27 |
| linear 2 kN/m, plant ×0.9, controller nominal | 0.941 [0.905, 0.978] | 11 | 27 |
| linear 2 kN/m, plant ×1.1, controller nominal | 0.931 [0.892, 0.971] | 10 | 27 |
| M2 steel flexure 60 N/m (arch2) | 0.931 [0.892, 0.971] | 10 | 27 |
| M1 bearings 14 mN + dither (arch2) | 0.941 [0.902, 0.977] | 11 | 27 |

On transfer, paired against the baseline, no variant's One-gram change is significant (exact McNemar p = 1.0 for all).
Squeeze gains 2 devices for all of them (p = 0.5). On tune, from the investigator's own rows, lin2000 One-gram
gained 6 with 0 losses (p = 0.031), but lin2000 was the best of four stiffnesses on that same population. On train it
gained 2 with 0 losses (p = 0.5); on dev, 0 and 0. `verify-mech/paired.py` has the computation.

### Information-leak and population audit

- `sweep.run` asserts that the population is train, tune or development. All `mech` CSVs are dev, tune or train.
- `spring.cable` gives the controller the **nominal** rate and keeps per-device variation in the plant. Correct.
- The "cal" variants give the controller the exact plant value (`coulomb=dry`, `traction`, `takeup`, `guide`), and `mc` gives exact per-device draws.
  This is a station that measures without error. It is not a runtime leak, but it is optimistic. The "whole mechanism, calibrated" numbers (arch, arch2)
  include no calibration error. The report should say so.
- **Selection on tune.** The queue log shows the order linear-tune (17:33), then arch at 3 kN/m on tune (17:34), then arch2 at 2 kN/m on tune (17:40).
  The 2 kN/m stiffness in M1/M2 was therefore chosen after seeing tune, so the headline tune scores 0.926 and 0.935 are in-sample.
  At 3 kN/m the same mechanisms scored 0.907 and 0.907 on tune. Tune is an optimization population, so this is allowed,
  but the numbers should be labelled as selection scores. The transfer numbers above are the fair ones.

### Points the report should add or fix (suggested, not applied)

1. **One-gram is unresolved everywhere.** The reference has 7 (dev16), 18 (tune32), 16 (train32) and 17 (transfer32) One-gram successes, all below the protocol's 24.
   On transfer, One-gram retention for every mechanism is 0.53–0.65, well under the 75% family floor.
   No mechanism in this report is a protocol-level 90% match. The report should state this next to every headline number.
2. **Headline.** Replace "0.926–0.935 on 32 tune devices" with the transfer values (0.931–0.941 vs 0.919 baseline), or label the tune values as in-sample.
3. **Linear spring.** Attribute the robust gain to Squeeze (less driven travel: about 2.25 mm vs 2.74 mm of spring stretch at 4.5 N, by calculation).
   On transfer the One-gram gain is +1 (2 kN/m) or −1 (3 kN/m). `why_linear` shows the controller's constants alone add 2 One-gram successes.
   That points to retuning the mode-4 law rather than to the mechanism.
4. **Efficiency threshold.** Say "η ≥ 0.6 not resolved from 0.96 on 16 dev devices; η ≤ 0.5 clearly harmful". Report the η 0.6 row (0.917 calibrated).
   Running η 0.9, 0.8 and 0.7 on tune32 would settle it.
5. **Printed flexure.** A loss-factor material dissipates in proportion to the local cycle amplitude. A fixed 14 mN Coulomb band equal to the full 6 mm loop overstates the dead band
   for the micro-motions of One-gram. Creep and stress relaxation of a polymer flexure carrying a 60 N/m × 6 mm ≈ 0.36 N preload are more credible reasons to prefer steel.
   They are not modelled. Downgrade "fails because of hysteresis" to "not shown; the proxy is pessimistic".
6. **Crossed-strip loading (calculation, mine).** 0.004 in × 6 × 10 mm spring steel: EI = 1.05e-4 N·m², clamped-clamped Euler load 41.4 N per strip.
   The hinge radial load is 41.2 N (handcalc H). Split at ±45°, that is about 29 N per strip, 0.71 of the Euler load before any imperfection.
   Unless the load stays in one direction with both strips in tension, the design is marginal. An axial load of that size also changes each strip's
   rotational stiffness by an amount comparable to its elastic stiffness: geometric term ≈ P·L/6 ≈ 0.05 N·m/rad vs 4EI/L ≈ 0.04 N·m/rad (order-of-magnitude estimate).
   The pad stiffness would then vary with grip force across the 60–200 N/m range that the hingeflex sweep shows matters.
   Bending stress at 8 mm pad travel is about 230 MPa (calculation), which is acceptable for spring steel.
7. **Dither and hinge window.** The M1 design depends on holding the hinge friction inside a band (5 mN: 0.893; 20 mN: 0.964; 100 mN: 0.801, dev16).
   No bearing preload or seal is specified that sets 14 mN ±50%, and the friction will drift with grease and temperature. The window run below maps the band.
8. **Cost.** Separate the reference face (cover and backing, shop.csv `guide` $19 + 16 min, budget) from the "≈ $14 parts". State that every retention value assumes the reference bridge sensor.
9. **Tests.** `DitherHinge`'s hand assertion checks `dither_ripple(...)` against the value it was hard-coded from, and its simulation thresholds were set on the same dev16 devices.
   `SideLoad` feeds the hand coupling into the simulation. Both are consistency checks, not independent confirmations. Say so in the test docstrings.

### Hinge-friction window for M1 (tune32, dither, arch2 mechanics)

`verify-mech/vcheck.py tune 32 window` (heavy queue, 1.4 min). Reference: One-gram 18, Squeeze 25. The 14 mN value reproduces the investigator's 0.935 exactly.

| Hinge friction (with dither) | Retention [95% CI] | One-gram retained / 18 |
|---|---|---|
| 8 mN | 0.898 [0.860, 0.939] | 7 |
| **14 mN** (report) | **0.935 [0.896, 0.971]** | 11 |
| 30 mN | 0.852 [0.833, 0.881] | 2 |
| 50 mN | 0.847 [0.823, 0.877] | 2 (Track 31/32) |

**M1 sits on a knife edge.** Below 0.6× or above 2× the chosen friction, the whole gain over the 0.898 baseline disappears,
and at 30 mN the result is worse than the baseline. A real ball-bearing hinge cannot be held inside a factor of about 2 by
preload or seal without measurement, and grease, temperature and wear will move it. The 14 mN point was also picked using
these tune devices. Treat M1 as **not robust** until a per-unit friction measurement, or dither co-tuning to the measured
friction, is part of the design and has been tested.

### What this review does not cover

I did not re-run the dev16 sweeps (friction, backlash, efficiency, preload, sliding, mc). I checked those against the saved CSVs and the bulletin only.
I did not open the Koyo, Lee Spring or McMaster sources; their numbers are cited as search snippets and remain unverified. I did not check
`candidate_hinge.py`'s econ import. Families 6–9 are outside this bench.
