# Reality: second look 3, by consequence

**Four changes survive, all with corrections. The most useful one is to lift the arm past the angle and come back down before reading the holding current.** Writing down how the arm arrived, as the report asks, does not repair a test that a healthy joint is likely to fail. Nothing here changes what to buy, and nothing argues for a custom drive.

Written 2026-12-23. Question asked of each change: if the finding is true, does the change fix it, what does it break, is it already done, and is there a cheaper way? Reading and hand sums only. Project numbers are our simulation or estimates. The other second looks were not read.

**Words.** *Drag*: torque lost in the motor just by turning. *Flange*: the torque sensor between gear and arm. *Arrival*: whether the arm was lifted or lowered to the angle where it now rests.

| Finding | Proposed change | Verdict | My evidence in one line |
|---|---|---|---|
| 1 | Empty the arm's whole reach for every test | **Not upheld as a change** | True, but already near the top of BENCHDAY and in the kit's steps |
| 1, 4 to 6 | Second virtual joint: load at the hand, drag, torque error, delay | **Uphold with correction** | Load first. It also breaks our planned stop: about 80 A wanted, 60 A allowed |
| 1, 2 | Close the turning brake ten times cool and ten times warm | **Uphold with correction** | Stops do not warm the brake. With a load at the hand, use the slow step |
| 3 | Write down how the arm arrived | **Uphold with correction** | A note does not fix it. Prescribe the arrival, and read both ways |
| 4 | Pass mark for torque per ampere is too narrow | **Not upheld** | Widening it hides weak magnets. The 12% came from a standstill test |
| 5 | Pass mark for fixed friction is too narrow | **Uphold with correction** | Do not widen. Measure the bare motor's drag and subtract it |
| 6 | Add delay | **Not upheld for the bench** | Fine as a late simulation case. It changes no part, wire or limit today |
| Table | "Two or more outside mean the model is wrong" | **Not upheld separately** | BENCHDAY already says it is "no proof". Fixing arrival removes the main cause |
| 7, 8, 9 | None proposed | Nothing to judge | They support what we do |

## Details

### Finding 3: prescribe the arrival

- **The problem is real and worse than stated.** The kit says "The arm is lifted by the drive, never by hand" (`studies/benchday/steps.py`, step `locked`). So a real arm comes from below. That is the 15.6 A end, outside the locked 10.8 to 12.9 A.
- **Our rehearsal could not show it.** The simulated job starts at 0.3 rad and never lifts there (`joint/cases/work.py`, job `hold`).
- **A note alone leaves the test failing.** One reading may fall outside; two mean "prediction wrong" (`marks.json`, `outside_allowed`). A lifted arm uses up that one allowance.
- **Better:**
  1. Lift to 0.3 rad and read.
  2. Lift to 0.4 rad, lower to 0.3 rad, read again.
  3. Compare only the second reading with the locked range.
- **What the pair gives for free, by hand:** middle (11.4 + 15.6) / 2 = 13.5 A, which is the load. Half the gap, (15.6 − 11.4) / 2 = 2.1 A, times 1.225 N·m/A = 2.6 N·m, which is the friction.
- **Is 0.1 rad enough?** Reversing 2 × 2.57 N·m of friction twists a 1614 N·m/rad gear by 3.2 mrad. Even with 30 mrad of play, yes.
- **New risk:** small. The arm goes 0.1 rad higher, with the same empty space.
- Real readings will probably lie inside the two ends, because friction is rarely used fully.
- Confidence: high for the procedure, medium for the exact currents.

### Finding 5: subtract the motor's drag, do not widen the mark

- **The consequence is real.** Friction outside its mark becomes a suspect, any suspect makes the answer STOP, and STOP forbids the last step (`judge.py`, `suspects` and `may_lift`). With 0.8 to 2.5 N·m of drag added to 0.61, a healthy joint reads 1.4 to 3.1 N·m.
- The mark is now 0.17 to 1.05 N·m. The report quotes the older 0.2 to 1. The conclusion is the same.
- **Widening to 3.1 N·m is the wrong repair.** A gear that rubs with 2 N·m would then pass.
- **Cheaper:** the bare motor already has to spin for the maker's set-up ([MEASURE](../../MEASURE.md) step 6). Note its steady current at two or three speeds then, before gear and brake are fitted. Torque per ampere times current is the drag. Subtract it and keep the gear's mark.
- **Expected by hand:** 0.8 / 15 = 0.053 and 2.5 / 15 = 0.167 N·m at the motor, so 0.6 to 2.0 A at 0.083 N·m/A.
- **Limit:** drag of the brake's own rotor is not in it.
- Confidence: high for the kit's behaviour, low for the size of the drag.

### Findings 1 and 2: more brake closings, but gentler ones

- **"Not twice" is out of date.** The kit now closes the brake four times: twice in `tap` at 1.5 rad/s, twice in `close` at 3 rad/s. The report describes an older page. BENCHDAY was rewritten today, and I read the 17:13 version.
- **Ten stops do not warm this brake.** One stop from 3 rad/s holds ½ × 0.308 × 3² = 1.4 J, so ten hold 14 J. The holding coil gives 6.7 W and makes that much heat in about 2 seconds. The railcar's warm shoes are therefore no guide to our spread.
- **So "warm" needs a method:** hold the brake open on its coil, note the brake's temperature, then test. The report gives none. Whether the coil alone reaches 60 °C, where the maker's reductions begin, is unverified.
- **Wear is no obstacle.** The maker allows 200 J per stop and 1000 such stops (mayr B.8981.EN p. 16).
- **New failure: gear and flange.** If the brake locks the rotor at once, the arm's swing gives a peak of speed × √(stiffness × arm inertia):

| Speed | Example arm, 0.18 kg·m² | 4.4 kg at the hand, 0.705 kg·m² |
|---|---:|---:|
| 3 rad/s (`close`) | 51 N·m | **101 N·m** |
| 1.5 rad/s (`tap`) | 26 N·m | 51 N·m |

- The sum leaves out play and slipping. A nominal brake slips at 60 N·m and so limits the peak; the strongest slips at 105. The flange is rated 100 N·m and the kit stops at 95.
- **Better:** do the repeats on the brake alone (card A). If they must be on the joint, use `tap`. Keep `close` at two.
- **What the joint repeats do not show:** the kit reads delay, not stopping distance from top speed.
- Confidence: high for the energy, medium for the torque peaks.

### Findings 1, 4, 5 and 6: the second virtual joint

- **Already decided once.** The [guess register](../guesses/REPORT.md), change 1, asks for a real arm description and a second prediction before ordering. This is one job, not two.
- **Order by effect on the frozen stop:** load at the hand (98 to 145 mm), hot brake (145 to 208 mm), then the rest. Drag shortens the stop. A torque error or an order delay does nothing once the drive is frozen.
- **Missing from the report: our planned stop no longer fits the drive.** The robot computer slows at 100 rad/s² (`joint/host.py` line 6).
  - Wanted: 0.833 × 100 + 17.3 − 2.7 = 98 N·m, or 98 / 1.225 = **80 A**. The limit is 60 A.
  - At 60 A: (73.5 + 2.7 − 17.3) / 0.833 = 71 rad/s². The braking part grows from 44 to 62 mm at the hand.
  - So ask for about 60 rad/s² with that load, or accept a lower top speed. Put this in card D.
- **Choose the bench arm first.** A prediction for 4.4 kg at the hand says nothing about a compact 17 kg weight, and the other way round.
- **Padded stops still work.** They sit within 10° below the lowest point. For a fall the energy depends on weight and height, not on inertia.
- Confidence: high for the sums, medium for the use.

### Finding 4: keep the mark

- **The 12% is not a motor that differs from its label.** The paper compared torque **held at standstill** with voltage while a drill turned the motor. Its authors blame a voltage that is not a clean sine ([2202.12395](https://arxiv.org/abs/2202.12395), sections 3 and 4.1).
- **Our kit measures differently.** It takes torque per ampere from electrical power while the arm moves, then checks it against the weighed arm. So the paper's gap does not show that a healthy motor would fail our mark.
- **Widening does harm.** ±12% is 0.073 to 0.093 N·m/A. Our slightly weak magnets make 0.88 to 0.97 of the rating (`hidden.py`), or 0.073 to 0.081, so all would pass. With today's mark the rehearsal named 4 of 5 such joints and passed none (BENCHDAY, "Troubles just outside the healthy range").
- **Cheaper, wording only:** if this mark fails but ratio, drive and flange pass, say "differs from the label: repeat, then use the measured value". Do not accuse the magnets.
- The report's warning about RMS and peak amperes stands. It belongs beside every listing.
- Confidence: medium. I read the paper's text, not its raw data.

### Finding 6: leave delay for later

- A constant delay shifts the whole motion. It does not widen the gaps between orders, so it does not use up the 20 ms permission.
- The stop board compares the joint with orders it overhears, so delay inside the robot computer does not count. The team's own file says so ([robots.md](robots.md), "What would a hidden delay do?").
- Its worst case is 92 of 100 mrad: close, but not a false stop. No limit should move on a figure from two other robots.
- Order timing on a real bus is already card 5 in [rank.md](../guesses/rank.md). Do that first.

### Finding 1, clear space: already done

- BENCHDAY (line 12 in the 17:13 version) bars everybody from reach at every step, and each moving step repeats it. My search of the topic pages found no place that uses 81 to 114 mm as clear space.
- One sentence under VIRTUALJOINT's prediction table would help: "These are not clear distances."

## What I did not check

- The railcar, Rainbow, Elite and legged-robot sources. I assumed those findings true.
- Whether the kit's program runs with a changed number of closings. Its rules were frozen, so a change needs a new rehearsal.
- Brake temperature against holding time: I found no figure in the pages I searched.
