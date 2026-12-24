# Page corrections: quiet hands, ripple, contact and fast loops

**Proposal only: needs the owner's yes. Nothing applied.**

**No main conclusion falls. Two sentences are wrong now: the price of a slip-sensing fingertip (1) and the origin of the x1's noise figure (2).** One result needs a rerun before anyone leans on it: the single case where the fast loop wins (3). The most practical change is a buying order, and it is a choice, not a correction (6).

*2026-12-23. Third version, repaired after [a review](QUIETHW-REVIEW.md). Reading and hand sums only. Nothing was run, built or measured. Project numbers are simulation or estimates.*

**How to use this.** Pages are in `docs/independent-commercial/topics/`. "Old" is exact text in that file. "New" replaces it, and nothing else on the line changes. "Insert" adds text and removes nothing. Source paths starting with `library/` are under `docs/independent-commercial/`. Paths starting with `studies/`, `tests/` or `vendor/` are under `independent/commercial/`.

**Terms.** *Torque axis*: the part of the three phase currents that turns the motor. *Flicker*: noise that grows as frequency falls. *Dead time*: the short pause when both switches of a pair are off. *Drag*: the motor's own friction and iron loss when turning. *Code*: one step of the current converter.

**Classes.** WRONG NOW: a source contradicts the sentence. NEEDS RERUN: an input changed, and a hand sum cannot replace the simulation. WEAKER or STRONGER: the substance stays, but its support changed.

## Most important

### 1. DISTURBANCE:137, fingertip price (WRONG NOW)

- **Old:** `5. Where gentle touch or slip matters, put a force sensor in the pad. Our [force sensor study](FORCESENSOR.md) now puts that at $111–130 per small fingertip, or about $45 on a joint with more room.`
- **New:** `5. Where gentle touch matters, put a force sensor in the pad. Our [force sensor study](FORCESENSOR.md) puts one button at $111–130 per small fingertip, or about $45 on a joint with more room. One button feels pressing only. Slip needs a sideways channel: our simulated two-button tip costs $193–230, and its sideways sensing is unproven.`
- **Reason:** the price buys one button, which cannot feel slip. The next sentence, on skins, stays.
- **Source:** `library/sensing/SECOND.md`, change 2 (3 of 3 votes). `studies/forcesensor/prices.csv`: 2 × 82.07 + 3.35 + 17.81 + 8 = $193. With the $100.50 button, $230.

### 2. FASTLOOP:128, x1 noise (WRONG NOW)

- **Old:** `n1 and x1 now carry the noise in the maker's plots: 2.06 and 4.5 converter codes, not 0.6.`
- **New:** `n1 now carries 2.06 converter codes, from the maker's plot. x1 carries 4.5, which the maker worked out from the sum of three phases. Both had 0.6 before.`
- **Reason:** the x1 figure is not from a plot. The maker measured a sum of 0.62 A and divided by √3, which is right only if the phases are independent.
- **Source:** `vendor/moteus/fw/test/simulation_fixture.h:195-201`. `library/sensing/noise.md`, finding 4.

### 3. FASTLOOP:9, the one case that separates the loops (NEEDS RERUN)

- **Old:** `a rotor 1.5 times heavier removes it.`
- **New:** `a rotor 1.5 times heavier removes it. So does a rotor a third lighter. We changed the rotor at one shake level only, 3.4 N·m. Our newer estimate of this rotor is 1.7 times the placeholder used here, and the case has not been rerun with it.`
- **Reason:** the rotor inertia was a placeholder, 3.125e-4 kg·m². Our present rule gives 0.30 × 0.84 kg × (0.046 m)² = 5.33e-4, and 5.33 ÷ 3.125 = 1.7. The failing band may move to another shake level, so neither "the case is gone" nor "it needs a light rotor" is shown.
- **Source:** `studies/fastloop/waves.py:20`; `studies/gearing/catalog.py:12-15, 39`. `studies/fastloop/study.py:128` and `results.json`, joint `dd_light`: the 20 kHz loop does the job with both changed rotors.

### 4. FASTLOOP:141, same rotor (WEAKER)

- **Old:** `A common mass rule gives 1.5 times our M83 value, which removes the failure at 3.4 N·m.`
- **New:** `Our present mass rule gives 1.7 times our M83 value (1.4 to 2.4). We tried 1.5 times, at 3.4 N·m only, and the failure went away. Other shake levels are untested.`
- **Reason:** the project's rule changed. By hand, 4.44 ÷ 3.125 = 1.4 and 7.64 ÷ 3.125 = 2.4.
- **Source:** as 3, and `library/guesses/mechanics.md`, row M1.

### 5. QUIETHW:65, slow noise of the c1 (STRONGER)

- **Old:** `We found no published figure for the c1. It must be measured.`
- **New:** `We found no published figure for the c1. Our paper estimate at setting 40 is 3 to 10 mA per phase below 300 Hz, with a full range of 1 to 13. On the torque axis, which this table uses, that is about 2.5 to 8 mA if the phases are independent. Most limits here are 1.25 to 5 mA, so it could go either way. It must be measured.`
- **Reason:** we now have an estimate, and it straddles this page's limits. The factor from phase to torque axis is √(2 ÷ 3) = 0.82, so 3 to 10 becomes 2.5 to 8.2.
- **Limit:** the page's wobble is filtered at 100 Hz, so about 0.89 of its size lies below 300 Hz. The limits are then 1.1 to 4.5 mA in the same band. "Either way" still holds.
- **Source:** `library/blind/c1-noise-COMPARE.md:65`; `studies/quiethw/sim.cpp:12`. The drafts for SHOWDOWN and BENCHDAY use the same range.

## 6. One decision for the owner: the button before the c1?

All three library reviewers want one padded force button tested on a bench. Two of the three want it before the c1 noise test. **This is a vote on advice, not a false fact.** The reason is cost: $111–130 against $298, and it shows whether gentle fingers are worth pursuing.

Apply 6a to 6d together with the matching rows for RECOMMENDATION 41, SHOWDOWN 142 and STARTER 317, or apply none. Otherwise the pages disagree. The button test's [procedure](../procedures/fingertip.md) is not yet approved for use, so the new words say to wait.

- **6a. QUIETHW:254**
  - **Old:** `The motor and sensor now come after the noise test.`
  - **New:** `The motor now comes after the noise test; one force button comes before it.`
- **6b. QUIETHW:256**
  - **Old:** `1. Buy one c1 and the noise-test kit ($298 in all), nothing else.`
  - **New:** `1. Bench-test one padded FSS005 button first, still and moving, with no motor ($111–130 in parts). Wait until its procedure is approved. If gentle fingers still look worthwhile, buy one c1 and the noise-test kit ($298 in all), nothing else.`
- **6c. QUIETHW:257**
  - **Old:** `Buy the finger motor and the force sensor after that.`
  - **New:** `Buy the finger motor after that.`
- **6d. DISTURBANCE:139**
  - **Old:** `7. First bench job: record the c1's current noise at rest.`
  - **New:** `7. First bench jobs, if gentle fingers matter: test one padded force button, once its procedure is approved. Then record the c1's current noise at rest, with no motor connected.`
- **Source:** `library/sensing/SECOND.md`, change 1.

## Corrections that change how a reader acts

### 7. DISTURBANCE:102, brake time (WEAKER)

- **Old:** `A raised arm or leg would fall until a brake grips, which takes 24 to 32 ms with the brakes we chose ([stop board](STOPBOARD.md)).`
- **New:** `A raised arm or leg would fall until a brake grips. We estimate 24 to 32 ms for that, with the brakes and clamp we chose ([stop board](STOPBOARD.md)). Nobody has measured it, and it could take longer.`
- **Reason:** it is an estimate from the maker's table and a coil model, not a limit. The last sentence, about reach, must stay.
- **Source:** `library/blind/brake-time-COMPARE.md`; `library/brakes/SECOND.md`, finding 3.

### 8. QUIETHW:214, what one button senses (WEAKER)

- **Old:** `The sensor that fits is the FSS005 button with a helper, about $111 to $130 per fingertip ([FORCESENSOR](FORCESENSOR.md)).`
- **New:** `The sensor that fits is the FSS005 button with a helper, about $111 to $130 per fingertip for one button, which senses pressing only ([FORCESENSOR](FORCESENSOR.md)). A two-button tip is $193 to $230, and its sideways sensing is unproven.`
- **Reason and source:** as 1.

### 9. RIPPLE:51, what reaches the shaft (WEAKER)

- **Old:** `so 60 to 100 kHz adds 57% to the little that is left.`
- **New:** `so 60 to 100 kHz adds 57% to the winding torque that is left, and roughly doubles what reaches the shaft.`
- **Reason:** the table counts the heat of drag but does not subtract the drag torque. By hand: (0.68 − 0.17) ÷ (0.43 − 0.17) = 2.0.
- **Source:** `studies/ripple/run.py`, function `point`; `studies/ripple/motors.json`. The sum is under 10.

### 10. RIPPLE:42–49, the "Drag included" column (WEAKER)

- **Insert** as a new paragraph directly before the line that starts `With drag ignored, going from 60 to 100 kHz`:
- **New:** `"Drag included" counts drag as heat only. The shaft gets less by the drag torque itself: about 0.17 N·m on the MAD 8318, 0.05 on the be8108 and 0.02 on the mj5208.`
- **Reason, by hand:** MAD 8318 at 25 turns a second: 0.1272 + 0.001829 × 25 = 0.173 N·m, or 27 W. be8108 at 25: 0.0300 + 0.000691 × 25 = 0.047. mj5208 at 33.3: 0.01289 + 0.0001469 × 33.3 = 0.018.
- **Source:** as 9.

### 11. QUIETFW:140, the noise recording (WEAKER)

- **Old:** `**Record raw current codes from one c1 for ten seconds, switching at zero volts, with no motor connected.**`
- **New:** `**Record raw current codes from one c1, five runs of 20 seconds at gain 20 and then five at gain 40, switching at zero volts, with no motor connected.** A pass does not cover noise with a motor.`
- **Reason:** our present procedure is longer. Real current and long wires can add pickup that this test cannot see.
- **Source:** `topics/FIRSTJOINT.md:40`; `library/procedures/current-noise.md`, decision table.

### 12. QUIETFW:138, its heading (WEAKER)

- **Old:** `## The one measurement that would settle it`
- **New:** `## The noise measurement to make on a c1`
- **Reason:** a pass without a motor is needed, but does not settle it.
- **Source:** as 11.

### 13. QUIETFW:36, slow drift (STRONGER)

- **Old:** `| Pickup from switching, slow drift | Not predictable from paper | |`
- **New,** two rows:
  - `| Pickup from switching | Not predictable from paper | |`
  - `| Amplifier flicker, 0.1 to 300 Hz, and drift | About 0.5 to 9 mA of flicker, judged from other parts. Drift 5 mA per °C and phase, typical | [noise page](../library/sensing/noise.md); DRV8323 p. 17 |`
- **Reason:** pickup is still unknown, but the other two can be bracketed. If the library is not published beside the pages, drop the link.
- **Source:** `library/sensing/noise.md`, part 2 of the arithmetic and finding 5.

### 14. QUIETFW:35, the borrowed figure (WEAKER)

- **Old:** `40 is the INA240's, borrowed |`
- **New:** `40 is the INA240's, borrowed. That part corrects its own slow noise; the DRV8323 sheet does not say how its amplifier behaves |`
- **Reason:** the borrowed figure hides the main risk, which is slow noise.
- **Source:** `library/sensing/noise.md`, part 2 and the contradictions table. The INA240 sheet was not reopened here.

### 15. DISTURBANCE:129, slip detection (WEAKER)

- **Old:** `A published soft gripper with sensing in the fingers found slip within 100 ms [5].`
- **New:** `A published soft gripper with sensing in the fingers typically found slip within 100 ms, but missed about one slip in six [5].`
- **Reason:** its recall, the share of real slips it caught, was 0.84. The 100 ms counts from the sensor's first change.
- **Source:** [arXiv 2506.18960v3](https://arxiv.org/html/2506.18960v3), Table II, sections IV-B and V-A. Reopened through a page-reading tool.

### 16. DISTURBANCE:109, contact limits (WEAKER)

- **Old:** `ISO/TS 15066 is a guide for robots working near people. We read reprints of its table [3][4], not the standard.`
- **New:** `ISO/TS 15066 is a guide for industrial robots working near people. Most of it is now in ISO 10218-2:2025, and one comparison paper says the limits were kept. We read neither standard. We used reprints of the older table [3][4]; a free German insurers' sheet gives the same two forces.`
- **Reason:** the page names only the older document. The numbers in the next sentence, 140 N and 130 N, stay.
- **Source:** [comparison paper](https://arxiv.org/pdf/2602.17822), Table 12, "Biomechanical Limits" row: values retained. It is second hand. [Insurers' sheet FB HM-080](https://www.dguv.de/medien/fb-holzundmetall/publikationen-dokumente/infoblaetter/infobl_englisch/080_collaborativerobotsystems.pdf), Table A.2: 140 N hands, 130 N lower legs. Both reopened.

### 17. QUIETHW:63, zero drift (STRONGER)

- **Old:** `This matters because the c1's amplifier drifts by about 5 mA per °C (typical data-sheet value; no maximum is given).`
- **New:** `This matters because each c1 amplifier drifts by about 5 mA per °C (typical; no maximum is given). Only drift shared by all three phases cancels. The firmware's rounding of the zero adds a steady error of up to about 13 mA at setting 20, or 7 mA at setting 40, until the next start.`
- **Reason, by hand:** the firmware drops the fraction of a code on each phase. The worst case on the torque axis is ⅔ of a code: 13.4 mA at setting 20 and 6.7 mA at setting 40.
- **Source:** `vendor/moteus/fw/bldc_servo.cc:1087-1115`. DRV8323 sheet p. 17: 10 µV/°C ÷ 2 mΩ = 5 mA, as upheld in `library/sensing/REVIEW.md`.

## Smaller wording

### 18. QUIETHW:19, hands without a force sensor (WEAKER)

- **Old:** `With friction in the joint and no force sensor, even perfect current passed 0 of 24. No drive can fix that.`
- **New:** `With friction in the joint and no force sensor, even perfect current passed 0 of 24 at our limits of 5 to 20 mN. No drive can fix that. The best published hands we found without such a sensor judge force to about 0.1 to 0.2 N, from motor current and joint position.`
- **Reason:** 0 of 24 depends on our strict limits. The published figures are errors in judging force, not proof of gentle control.
- **Source:** `library/sensing/fingers.md`, finding 1. The papers were not reopened.

### 19. QUIETHW:51, the gearless row (WEAKER)

- **Insert** as a new paragraph after the `<!-- end -->` line that closes the `need` table, with an empty line between:
- **New:** `The gearless row is a best case. It assumes the least leftover magnet ripple of four motors in one published study.`
- **Reason:** the model leaves 0.1 mN·m peak. The best of the four motors had 0.07 RMS × 1.41 = 0.10 peak. The worst had 0.60 RMS, or 17 mN at the tip.
- **Place matters:** a program rebuilds everything between the table marks. A sentence inside them fails `tests/test_quiethw.py`, and the next report run deletes it.
- **Source:** `library/sensing/fingers.md`, finding 6 and its page table.

### 20. RIPPLE:141, "noisy sensor" (WEAKER)

- **Old:** `"Noisy sensor" is 4.5 converter steps, close to the maker's own figure for x1.`
- **New:** `"Noisy sensor" is 4.5 converter steps. That is close to a per-phase figure for the x1, which the maker worked out from the sum of three phases.`
- **Reason and source:** as 2.

### 21. DISTURBANCE:63, same figure (WEAKER)

- **Old:** `For the x1 the maker states 0.36 A, about 4.5 steps, with no raw data ([drive evidence](../EVIDENCE-DRIVES.md)).`
- **New:** `For the x1 the maker works out 0.36 A per phase, about 4.5 steps, from the sum of three phases, with no raw data ([drive evidence](../EVIDENCE-DRIVES.md)). Any part that the phases share makes no torque.`
- **Reason and source:** as 2.

### 22. RIPPLE:25–27, drive heat (WEAKER)

- **Insert** as a new paragraph directly before the line that starts `The best rate moves with load`:
- **New:** `Drive heat uses the maker's deliberately high dead-time figure. With the value he fitted it would be 10 to 15% lower by hand: M8325s 6.0 / 26.9 / 49.2 W, MAD 8318 5.1 / 22.8 / 41.8 W, mj5208 1.6 / 6.9 / 12.4 W.`
- **Reason, by hand:** the term is 12 × rate × constant × (peak current ÷ π). Going from 0.7 to 0.33 µV·s at 40 A removes 12 × 15,000 × 0.37e-6 × 12.73 = 0.85 W at 15 kHz, 3.4 W at 60 and 5.65 W at 100.
- **Source:** `vendor/moteus/fw/moteus_hw.cc:600-603, 653`; `studies/ripple/ripple.py`, function `drive_loss`.

### 23. RIPPLE:33–36, best rate (WEAKER)

- **Insert** as a new paragraph directly before the line that starts `The minimum is shallow.`:
- **New:** `On an x1, the maker's fitted dead-time figure would move the best rate up. By hand it is about 15 kHz, not 14, for the M8325s at rated current.`
- **Reason, by hand:** the change takes 0.057 W per kHz off the drive's slope. Near 15 kHz the drive then gains about 0.41 W per kHz, and the motor sheds about the same. Repeated here from the stored points at 10, 15 and 20 kHz: 15.2 to 15.4 kHz. Confidence medium; other motors were not worked out.
- **Source:** `studies/ripple/grid.csv`, M8325s "work" rows.

### 24. RIPPLE:46, "no drag data" (WEAKER)

- **Old:** `| M8325s | 2.97 / 3.16 / 3.20 | no drag data |`
- **New:** `| M8325s | 2.97 / 3.16 / 3.20 | no drag data at this speed; one unit in a student thesis showed about 0.10 N·m below 10 rad/s, worked out from current |`
- **Reason:** one low-speed figure exists. This row is at 96 rad/s, so it must not be stretched to fit.
- **Source:** [thesis](https://www.mm.bme.hu/sci/tet-i-2021-00012/pdfs/2023/11.pdf), Table 4.3, upheld in `library/heat/REVIEW.md`. Not reopened here.

### 25. RIPPLE:46, what the torque rests on (WEAKER)

- **Insert** directly after the paragraph from 10:
- **New:** `The M8325s row rests on the maker's 40 A in still air. He gives no temperatures with it.`
- **Reason:** the winding heat budget is 1.5 × resistance × 40², so the maker's current sets the row.
- **Source:** `studies/ripple/ripple.py`, function `budget`; `library/blind/m8325s-COMPARE.md`, edit 3.

### 26. RIPPLE:82, the 54 V limit (WEAKER)

- **Old:** `Even at gain 5 and 54 V, its absolute maximum, ripple heat is 20 W against 5 W.`
- **New:** `Even at gain 5 and 54 V, the absolute maximum of the n1 and x1 (the c1 stops at 51 V), ripple heat is 20 W against 5 W.`
- **Reason:** 54 V is not the limit of every moteus board.
- **Source:** `vendor/moteus/docs/reference/hardware.md:17-21`.

### 27. QUIETHW:250, connector drawings (WEAKER)

- **Old:** `A changed copy of the c1 is allowed by its Apache-2.0 licence, under another name.`
- **New:** `A changed copy of the c1 is allowed by its Apache-2.0 licence, under another name. Its files hold four SnapEDA connector drawings, whose own terms limit public copies. Our advice is to replace them, or ask SnapEDA, before publishing.`
- **Reason:** the licence sentence alone hides a second set of terms. Our reading is that a small number of public part files is allowed, so this is caution, not a ban. Legal effect not judged.
- **Source:** `library/open/SECOND.md`, change 6 (3 of 3); `library/open/licences.md`, finding 8, medium confidence.

### 28. QUIETHW:212, a faster motor (WEAKER)

- **Old:** `It did not fix the tendon finger, and it needs four times the wire current.`
- **New:** `It did not fix the tendon finger, and it needs four times the wire current. With the fast fingertip sensor it showed no gain: 16 passes of 24, against 17.`
- **Reason:** the 24 of 36 used the slow sensor. A difference of one pass means nothing.
- **Source:** the page's own options table, lines 119 and 123: 9 + 7 = 16 and 11 + 6 = 17.

## Dropped

- **RIPPLE:46, "cooling is scaled, and the rule missed by 34%":** the torque row does not use our cooling guess. Item 25 replaces it.
- **FASTLOOP:6, new opening sentence:** it put the limits before the case was described. Item 3 does the job at line 9.
- **RIPPLE:33–36, "best rate 4 to 5% higher":** wrong slope for iron heat. Item 23 replaces it.
- **DISTURBANCE:109, "whether the limits changed is unknown":** a paper says they were kept, second hand. Item 16 replaces it.
- **QUIETHW:65, "2 to 11 mA":** replaced by the later comparison's 3 to 10 mA, full range 1 to 13.
- **QUIETHW:256, "and its supply voltage is settled"** (from the review): the current procedure already feeds the button 3.3 V, and lists that choice for its second check. Approval covers it.
- **QUIETHW:212, "one drone motor makes about 20% more heat"** (from the review): that compares it with the GL30, not with our simulated motor. Against ours it is about equal by hand: 0.275 ÷ 0.0127² = 1,700 against 0.70 ÷ 0.02² = 1,750. It also needs only 1.6 times our current, not 4. So it does not test the page's "4 times more heat", for which I found no source.

## Experiment cards

| | A. Fast loop with the newer rotor | B. x1 drive heat with the fitted term |
|---|---|---|
| Question | Does the 20 kHz loop still fail anywhere with a rotor of 5.33e-4 kg·m²? | Does the best rate move as little as the hand sum says? |
| Why it matters | It is the only case that favours the fast loop | It confirms a small correction |
| Method | Repeat the shake sweep on the light finger at 4.4, 5.33 and 7.6e-4, at every shake level | Change one constant for the x1 and rerun `studies.ripple.run` |
| Expected by hand | No failure at 3.4 N·m for 4.4e-4 and close to it. A failing band may appear at other levels | 6.0 / 26.9 / 49.2 W for the M8325s; best rate 15 kHz (the program steps in whole kHz) |
| Would change our minds | Failures over a band as wide as today's four levels | A best rate above 20 kHz at rated current |
| Load, priority | Light to heavy, medium | Light, low |

## Not checked

- Pass counts from our own runs, beyond the rows named above.
- The student thesis, the INA240 sheet, the finger papers, SnapEDA's terms and shop prices were not reopened for this version.
- Claims about VESC, ODrive S1, Novanta, SimpleFOC and inductor parts.
- Tests were read, not run. `tests/test_documents.py` needs "4.7" and a sentence on the c1's missing noise figure on DISTURBANCE and FASTLOOP. Items 2, 4 and 21 leave both in place.
