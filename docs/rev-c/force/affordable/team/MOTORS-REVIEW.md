# Independent review of the motors investigation (MOTORS.md)

**Reviewer:** independent verifier, 2026-12-16, 17:52–18:20 EST. Every number below is simulation
on the bench or a calculation, unless it is labelled as a source price. Nothing here is a
physical measurement. Scratch scripts and raw results are in
`revc/out/affordable/team/verify-motors/` (`vm.py`, `combine.py`, `*.log`, `res_*.json`).

## Verdict

**The main claim survives. On the reserved transfer population, which the investigator never
used, the leader also matches the GM2804: N20 10:1 + 10:1 capstan + motor-shaft encoder + 4 N
dither + creep term.** Over 96 transfer devices and six families it retains 0.971 (rigid stick)
and 0.949 (presliding). The GM2804 + 0.3 N dither retains 0.968 and 0.918. The paired device
bootstrap of the difference is +0.003 [−0.008, +0.014] under rigid stick and +0.031
[+0.009, +0.053] under presliding.

Several supporting claims are overstated:

- the ranking of the leader above the cheap FIT0483 option;
- the "1.0 × band fails" rule;
- the "≈1.5 µm per count" encoder requirement;
- "per-unit band measurement is required" for the leader;
- "matched the GM2804 in every check".

No information leak was found. The investigator's 15 tests pass.

| # | Claim (short) | Verdict | One-line reason |
|---|---|---|---|
| 1 | Non-servo drives keep Touch/Fragile/Hold/Track 24/24, Squeeze 19/20 | reproduced, minor exception | Leader and GM2804 re-run match exactly. The CSV shows the Pololu 1000:1 under rigid stick at **Fragile 23/24**, not 24/24 |
| 2 | Hobby servos as sold fail (0.52–0.64) | plausible, not re-run | Checked against the CSVs only. The STS3215 also has band/load 2.56, so "the encoder is on the output" is not its only cause |
| 3 | Dither ≈1.3–1.5 × band works; 1.0 × band fails | overstated | The threshold depends on the drive. The N20 capstan passes at 0.98 × band (3 N, 10/10 development) and at 1.006 × band (4 N dither, friction ×1.3: 10/10). It fails at 0.93 × band (×1.4: 2/10) |
| 4 | Under frozen mode 4, One gram is limited by the controller (ideal motor 7/13 on tune) | reproduced | The test log prints 7 of 13. In the detail CSVs, six dithered drives share one pass pattern on tune |
| 5 | Creep term makes the motor matter again; stock FIT0483 fails | reproduced (stock FIT0483 part) | test_creep_term_needs_fine_encoder passes. The N20-drum and 2204 rows were not re-run |
| 6 | Leader matches GM2804 with creep (0.992/0.942 dev); FIT0483+encoder trails by ~2 devices | leader reproduced and **confirmed on transfer**; FIT0483 ranking **overstated** | On transfer 96 the FIT0483 + encoder + 10 N retains 0.969 / 0.933. It ties the leader under rigid stick and beats the GM2804 with presliding |
| 7 | Leader fragile to wear unless dither re-sized; tolerated wear ≈ dither/band = 1.31 | reproduced, tighter | Measured on 10 development references: ×1.3 gives 10/10 and ×1.4 gives 2/10, which brackets the hand prediction of 1.31 more tightly than the investigator's own test. The GM2804 baseline is fragile too (×1.5: 4/10, ×2: 0/10) |
| 8 | Unmeasured gear presliding decides undithered geared drives; rigid stick gives 0/24 | reproduced (CSV) | Also: the bench gives the *direct-drive* GM2804 inherited gear presliding, and on transfer this drops it to One gram 29/50 (0.58 < 0.75 family floor) |
| 9 | Direct drives need ≈1.5 µm per count | overstated | Only 1.46 µm (5/6), 5.8 µm (3/6) and 23 µm (0/6) were tested, on 6 devices. The 2204 at 4.6 µm per count keeps 8/10 dev and 10/13 tune with creep |
| 10 | Cogging stiffness must stay below ~16 kN/m; a 5:1 capstan gives 105 kN/m | reproduced | The hand value 104.7 kN/m is checked, test_cogging_wells passes, and the CSV shows One gram 1 of 10 |
| 11 | ≤5 kg inertia harmless if known; hot winding costs heat only; 239 Hz near the best | plausible | The tests pass, but the inertia result rests on 4 devices and a 23× mass error. The ripple hand model is off by 2.6× inside a ×3 tolerance. The frequency result is 5 frequencies × 6 devices on one drive |
| 12 | Unit friction spread defeats a fixed dither; per-unit band measurement required | overstated for the leader | With nominal constants and a fixed 4 N dither, the leader keeps One gram over friction ×0.7–×1.3: 9–10/10 on development (rigid) and 42–45/50 on transfer (rigid). The claim holds for the FIT0483 at ×1.4 and for the leader beyond about ×1.3 |
| 13 | Contact-referred screen and cited prices | reproduced, minor underpricing | The screen re-run matches. I read the Pololu #3071 page: $27.45, 3300 rpm, 150 mA, 1.5 A, 0.17 kg·cm. The code prices #3061 ($26.45, no rear shaft) |
| H | Headline: "matched the $39 GM2804 in every check" | overstated | Only six of ten families are in the bench, and with presliding the leader is 0.025 below on development. The wear and spread checks were run on the leader only. One-gram support on development is 10 references, below the protocol's 24 |

## Details

### What I re-ran

All runs were light jobs (`team/run`), single-threaded and one at a time. The test suite went
through `team/q`.

1. **Tests:** `python3 -B -m unittest -v revc.force.affordable.team.motors.test_motors`
   gives **15/15 OK** (rc 0). The log is `verify-motors/tests.log`.
2. **Screen:** `motors.drives screen` gives the same bands, N/A, counts and prices as MOTORS.md
   4.1. The N20 band of 3.055 N is checked by hand: dry = 0.15 A × 19.99 N/A × 0.52 = 1.559 N,
   plus (1/0.75 − 1) × 4.5 = 1.496 N.
3. **Six families with creep on development 24** (`vm.py`, the same configuration as
   `creep_tune.SIX`, on the current control bench build):

   | Drive | rigid | presliding |
   |---|---:|---:|
   | N20 4 N | 0.9917 | 0.9333 |
   | GM2804 0.3 N | 0.9917 | 0.9583 |

   These match the investigator's CSVs exactly. **N20 with a 12-bit (4096-count) motor-shaft
   encoder** gives identical results (0.9917 / 0.9333, and identical on transfer). The "12–14-bit"
   wording is supported.
4. **Transfer population, 96 devices, six families, creep_ki 1600** (new evidence; the
   investigator did not use transfer). The reference has 50 One-gram successes and 81 Squeeze
   successes, so One gram is supported (≥ 24) on this population.

   | Configuration | rigid: mean | rigid: One gram | rigid: Squeeze | presliding: mean | presliding: One gram | presliding: Squeeze |
   |---|---:|---:|---:|---:|---:|---:|
   | N20 capstan, 4 N | **0.971** | 45/50 | 75/81 | **0.949** | 39/50 | 74/81 |
   | N20 capstan, 3 N | 0.961 | 42/50 | 75/81 | 0.949 | 39/50 | 74/81 |
   | N20 capstan, 4 N, 12-bit encoder | 0.971 | 45/50 | 75/81 | 0.949 | 39/50 | 74/81 |
   | GM2804, 0.3 N | 0.968 | 44/50 | 75/81 | 0.918 | **29/50** | 75/81 |
   | FIT0483 + motor-shaft encoder, 10 N | 0.969 | 45/50 | 74/81 | 0.933 | 36/50 | 73/81 |

   Touch, Hold and Track are 96/96 everywhere. Fragile is 96/96 except FIT0483 with presliding
   (94/96). Bootstrap of the difference from the GM2804, resampling 96 whole devices, 95 %
   interval:

   | Configuration | rigid | presliding |
   |---|---|---|
   | N20 4 N | +0.003 [−0.008, +0.014] | +0.031 [+0.009, +0.053] |
   | FIT0483 + encoder | +0.001 [−0.011, +0.014] | +0.016 [−0.008, +0.039] |

   This is a check of the claim, not the protocol's final comparison. It covers 6 of 10
   families, uses one population, and I selected nothing on it.
5. **Friction spread and wear with nominal controller constants, fixed dither, creep on**
   (One gram). Counts are reference successes kept.

   *Development (10 references):*

   | Friction scale | N20 4 N: rigid | N20 4 N: presliding | GM2804 0.3 N: rigid | GM2804 0.3 N: presliding |
   |---:|---:|---:|---:|---:|
   | ×0.7 | 9 | 6 | 9 | 7 |
   | ×0.85 | 9 | 7 | | |
   | ×1.0 | 10 | 7 | 10 | 8 |
   | ×1.15 | 10 | 7 | | |
   | ×1.3 | 10 | 7 | 8 | 7 |
   | ×1.4 | **2** | 6 | | |
   | ×1.5 | | | **4** | 6 |
   | ×2.0 | | | **0** | 5 |

   *Transfer 96 (50 references):*

   | Friction scale | N20 4 N: rigid | N20 4 N: presliding | GM2804 0.3 N: rigid | GM2804 0.3 N: presliding |
   |---:|---:|---:|---:|---:|
   | ×0.7 | 42 | 31 | 42 | 27 |
   | ×1.0 | 45 | 39 | 44 | 29 |
   | ×1.3 | 45 | 42 | 38 | 30 |

   Reading: within ±30 % the leader's 4 N dither is no more fragile than the GM2804's 0.3 N
   dither. Its cliff sits between ×1.3 and ×1.4, where the hand rule dither/band = 1.31
   predicts it. The GM2804 has a cliff too (its dither is 1.12 × its band), but raising its
   dither costs little.

### Information leaks and protocol use

- **No controller reads hidden truth.** In `drives.configure` and the frozen
  `prototype.configuration`, the law's friction, mass and drag constants equal the catalogue
  plant values. The bench gives every unit of a cheap drive the same motor friction (I checked:
  `dry` and `per_load` are identical on all devices, while the reference's devices vary by about
  ±30 %). So the constants are nominal, not per-device truth. **This is a shared bench
  optimism:** cheap drives get zero unit spread and exactly known nominal constants. Section 5
  above tests ±30 % spread and the leader survives it.
- **Oracles, all labelled by the investigator:**
  - `drives.calibrate()` sets the law to the plant (used in sweeps as "ideal station");
  - `creep_tune.wear` "re-identified" is an oracle;
  - `checks.spread` scales the dither with the true friction scale;
  - `drives.make(dither=True)` and `sweep.make(dither=True)` size the dither from `q.world`. This
    does no harm today because world = nominal, but it becomes a leak if the bench ever adds unit
    spread. Suggested fix: size the dither from law constants (as `candidates.dith` already does).
- **Populations:**
  - dither 4 N was chosen on tune (`creep_margin_tune24.csv`: 11/13 vs 10/13 for 3 N);
  - the FIT0483 10 N and creep_ki 1600 were chosen on tune and evaluated once on development;
  - the creep gains came from the control investigator, tuned on tune;
  - the investigator did not touch transfer.
- **Error handling:** `creep_*` and `six()` count bench errors. All my runs had 0 errors.
  `candidates.run` uses `common.scorecard`, which still swallows exceptions as failures.

### Hand calculations and tests: weaknesses (no test failed)

- `test_dither_margin_sets_wear_tolerance` brackets the predicted 1.31 with ×1.25 / ×1.5. My
  ×1.3 / ×1.4 runs bracket it more tightly and agree with it. Suggest adding ×1.4 ≤ 4 as an
  assertion.
- The "1.0 × band fails" rule in the report conflicts with the N20 at 0.98 × band passing. The
  hand rule really says "about ≥ 1 × band, threshold drive dependent". The ripple and inertia
  terms that move the threshold are not in the hand model.
- `test_creep_term_needs_fine_encoder` has no quantitative hand prediction. "≥ 3 more devices"
  is an empirical margin, not a calculation.
- `test_dither_frequency_ripple` accepts a factor of 3. The simulation sits at 2.6× the hand
  value, near the edge.
- `test_n20_capstan_reaches_ideal_motor_on_tune` allows ideal − 1, which is loose with 13
  references.

### Prices and specifications

- **Verified by me** (pololu.com/product/3071 and the category 60 table, read 2026-12-16):
  - #3071 10:1 HPCB 6 V with extended motor shaft: $27.45 at 1;
  - 3300 rpm, 150 mA no load, 1.5 A and 0.17 kg·cm stall (extrapolated);
  - 1 mm rear shaft, 4.5 mm long.

  The model's kt (from the no-load point) reproduces the 0.17 kg·cm stall torque.
- **Gaps in the cost:**
  - The code and the ranked table price #3061 ($26.45, no rear shaft). The leader needs #3071,
    so its motor-side cost is **$32.95**, not $31.95.
  - The diametric magnet and the encoder PCB are not priced.
  - The $4 capstan is ASSUMED.
- **MT6701:** cited from an LCSC listing (C2856764). The econ investigator lists C3003196 as out
  of stock. Its 14-bit resolution and its readout rate against the 20 kHz encoder model were not
  read from a datasheet. Under the project's **always** rule this is unverified and should be
  logged as such. The 12-bit result above lowers the stakes: 4096 counts on the motor shaft gives
  identical scores.
- **Other items:**
  - The FIT0483 encoder retrofit and its torque disagreement are disclosed.
  - The 2204's R, kt, J and cogging are ASSUMED, as disclosed.
  - The STS3215 and XL330 rotor inertias are ASSUMED, as disclosed.
- **Driver cost is not counted.** It is outside the "motor-side" boundary, but a brushed
  H-bridge is cheaper than a three-phase gimbal driver, which favours the N20 and the FIT0483.

### Suggested corrections to MOTORS.md (for the investigator; I edited nothing)

1. Replace "matched the GM2804 in every check" with "matched the GM2804 within one or two
   One-gram devices on development and on 96 transfer devices (six bench families)".
2. Rank the FIT0483 + motor-shaft encoder as tied with the leader in simulation. On transfer it
   ties under rigid stick and is 3/50 behind with presliding. It stays behind on evidence only
   because its encoder retrofit is unverified and its torque disagrees with the model.
3. State the dither rule as "≥ about 1 × band, threshold drive-dependent (N20 capstan cliff
   between 0.93 and 1.0 × band)". Keep 1.3 × band as a wear and spread margin, not a pass
   condition.
4. State the encoder rule as "1.5 µm passes, 5.8 µm loses half (GM2804, 6 devices); 4.6 µm
   (2204) is nearly enough with creep". Drop "need about 1.5 µm".
5. Note that the leader tolerates ±30 % unit spread with a fixed 4 N dither. Per-unit
   measurement is needed only if spread or wear exceeds about +30 %. Real spread is unknown.
6. Price the leader at $32.95 plus magnet and encoder PCB, and log MT6701 as unverified.
7. Flag that the bench applies inherited gear presliding to direct drives. On transfer it costs
   the GM2804 baseline One gram 29/50, below the 75 % family floor.

## What this review does not cover

- Families 6–9 (Lift, Slip, Obstruction, Let go). The N20 capstan's peak force is 9 N, and the
  2204's at 0.6 A is 6.6 N. These matter there and were not checked.
- The servo, Pololu 150:1/1000:1, N20-drum, 2204 and gm28_cap5 rows were not re-simulated. I
  checked them against the CSVs only.
- I did not combine spread × wear × realistic (±10 %) re-identification, and I did not model
  thermal, acoustic or brush wear from continuous dither.
- I did not test the creep law's sensitivity to the control investigator's ongoing changes. My
  runs used the bench build present at 17:55–18:08 EST and reproduced the investigator's
  development numbers exactly.
