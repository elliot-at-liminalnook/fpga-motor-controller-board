# Second look 3: would each change help the builder?

**Six findings should change what a builder does, five of them with a correction. One proposed fix would not work as written: buying the MA600 does not give angle pulses, because every such chip must be programmed first.** Four findings are fair remarks about the simulation, but ask for no different part, wire, program or first test.

Written 2026-12-23 from reading and hand sums. I assumed each finding true and asked four things. Does the change fix it? What does it break? Does the project already do it? Is there something cheaper? Nothing was run or measured. Joint numbers are our simulation or estimates. I did not read the other second looks at this area.

**Words.** *Play*: free movement before gear teeth touch. *Twist*: how far a loaded gear bends like a spring. *Flange*: the torque sensor between gear and arm. *Permission*: the time limit in each order.

## Verdicts

| Finding | The change | Verdict | Why, in short |
|---|---|---|---|
| 1. Arm | Give mass, balance point and inertia. Predict again before ordering | **Uphold with correction** | A new prediction was already planned, but only for the gear. Also set the drive's damping again |
| 2. Gear kit | Model aluminium and more play, or fit a short steel shaft | **Uphold with correction** | Fit steel **and** allow for the play. Also change the bench-day marks, or a normal kit is stopped |
| 3. Push | Subtract expected twist in the path and angle rules. State the push allowed | **Uphold with correction** | It gains only 8 to 17 N on the path rule. Use the *ordered* torque there, and cap the correction |
| 4. Brake test | 1.3 times the load | **Uphold with correction** | Proves holding, not stopping. Push to about 2.8 N·m at the motor instead |
| 5. Angle chip | "Order MA600, not MA600A" | **Not upheld as written** | The MA600 sends no pulses as delivered. Program and read back every chip |
| 6. Perfect current sensors | None proposed | **Not upheld** | A gap in one simulation. Another study already covers gain errors |
| 7. Gear load in a brake stop | None in the list of changes | **Uphold with correction** | Raise the speed in steps and read the flange peak. The 180 N·m looks too high |
| 8. Permission 20 ms | Left open | **Not upheld** as a change | Two different settings were compared. Measure first |
| 9. Battery | None proposed | **Not upheld** | Our advice is already "do not buy it yet" |
| 10. Friction | None in the list of changes | **Not upheld** alone | Joins the bench-day correction under 2 |
| 11. Holding current | None in the list of changes | **Uphold** | One sentence in the bench procedure fixes it |

## Details

### 1. The arm: uphold with correction

- **Does it fix it?** Yes, and it costs nothing. The distances belong to an arm nobody will build.
- **Already handled?** In part. [RECOMMENDATION](../../RECOMMENDATION.md) step 3 already says the prediction must be redone, but because of the gear. [BENCHDAY](../../topics/BENCHDAY.md) measures the arm's weight and inertia, but does not compare them with the model.
- **What the report leaves out: the drive's damping.** `data.py` works out the damping setting from the inertia. With 0.70 kg·m² and the old setting, the damping ratio falls from 0.70 to 0.70 × √(0.308 ÷ 0.828) = 0.43. The arm would swing more. For 0.70 again, multiply the setting by √(0.828 ÷ 0.308) = 1.64.
- **What it brings:** the quick lift in our healthy list then needs more than the drive's 60 A setting ([mechanics](mechanics.md), finding 4). So the list of healthy jobs must change with the arm.
- **Do not** build an odd compact 17 kg weight to save the old prediction. Change the model, not the arm.
- Confidence: high for the geometry, medium for the damping sum.

### 2. The gear kit: uphold with correction

**The two halves of "or" fix different things.** A steel shaft cures the softness. It does not cure the play.

| | Stiffness by hand | Twist at 27.5 N·m | With half of 35 mrad play | Limit |
|---|---:|---:|---:|---:|
| Kit shaft | 640 N·m/rad | 43 mrad | 60 mrad | 65 mrad |
| Steel, 40 mm free | 1,267 N·m/rad | 22 mrad | 39 mrad | 65 mrad |

- Steel sum: 3,100 × 76 ÷ 40 = 5,890. In a row with 1,614: 1,267 N·m/rad. The 1,614 itself was borrowed from a cable drive, so both rows are rough.
- **The bench day would reject a normal kit.** `studies/benchday/marks.json` allows play up to 32 mrad, stiffness from 650 and fixed friction up to 1.05 N·m. The report expects 35, 640 and up to 3. The first is then called "wide play", and any STOP verdict blocks the lift (`judge.py`, `may_lift`).
- **Cheaper than guessing better:** test the gear unpowered as soon as it arrives. Outside the old mark but turning smoothly means "not as assumed: predict again with the measured value", not "bad part".
- **New failure:** simply widening the marks would hide a really loose gear. Keep a hard upper limit, set before the test.
- **Already handled?** The [gears](../gears/REPORT.md) page asks for the steel shaft and asks what a failed play mark means. The stiffness and friction marks still need the same care.
- Confidence: high for the marks, low for the play (one user).

### 3. The push: uphold with correction

**Subtracting the twist helps the path rule only a little.** Most of the give comes from the position control itself, 400 N·m/rad. My sums, hand at 0.4 m, arm level:

| Gear | Trips today | After subtracting the ordered load's twist |
|---|---:|---:|
| Nominal: 1,614 N·m/rad, 10 mrad play | 68 N | 76 N |
| Softest drawn: 807, 30 mrad | 42 N | 57 N |
| Kit: 640, 35 mrad | 34 N | 51 N |

Example, kit: gear and control in a row give 246 N·m/rad. Today (0.100 − 0.027 − 0.0175) × 246 = 13.7 N·m, or 34 N. Afterwards 0.0825 × 246 = 20.3 N·m, or 51 N.

- **So the useful part is "state the largest push allowed".** It is free.
- **For the angle rule the subtraction is needed.** [ROBOTPACK](../../topics/ROBOTPACK.md) and [WATCHER](../../topics/WATCHER.md) decided this earlier, and [GUARDPACK](../../topics/GUARDPACK.md) uses it. The virtual joint's board does not: its limit is 65 mrad instead of 20. This is a decision to carry over, not a new idea.
- **New failure if done carelessly.** A drive with wrong current readings also reports a wrong torque. At 60 A that is about 73 N·m. Divided by 640 it excuses 115 mrad, more than either limit. The bad drive would talk its way past the rule.
- **Correction:** in the path rule, use the torque in the *order*, which the board already overhears. In the angle rule, use the reported torque, but cap it at the largest healthy load.
- **How bad is a trip?** The path rule closes the brake while the drive holds (`watcher.c`, `WT_HOLD`). That is an unwanted stop, not a dropped arm. On a standing leg it could still cause a fall.
- Confidence: medium.

### 4. The brake test: uphold with correction

**A brake that just passes 1.3 times the load is still a bad brake for a moving arm.** Same hand sum as in [mechanics](mechanics.md), drive frozen at 4.7 rad/s, brake after 28 ms:

| Brake torque at the motor | Hand moves, today's arm | Hand moves, 0.70 kg·m² |
|---|---:|---:|
| 1.5 N·m (1.3 times the load) | 345 mm | 620 mm |
| 2.8 N·m (4 N·m less 30 % for heat) | 142 mm | 218 mm |

- Example: 1.5 × 15 = 22.5 N·m. Slowing: (22.5 + 2.66 − 17.28) ÷ 0.308 = 25.6 rad/s². Braking: 6.04² ÷ (2 × 25.6) = 0.71 rad. With 0.15 rad before the grip: 0.86 rad × 0.4 m = 345 mm.
- **Better at the same cost:** push to about 2.8 N·m at each start, and keep 1.5 N·m as the point below which nothing may move. This is a program setting, not a part.
- **Is it allowed?** mayr's test leaflet wants the brake's lowest torque to be over 1.25 times the test torque. 4 ÷ 1.25 = 3.2 N·m cold, and 3.6 ÷ 1.25 = 2.9 N·m between 60 and 80 °C. So 2.8 fits. Above 80 °C the leaflet says to ask the maker: test cooler.
- **Can the motor do it?** 2.8 ÷ 0.0817 = 34 A with the arm hanging. The motor maker allows 40 A in still air. The brake sits on the motor shaft, so the gear does not carry this push.
- **What it brings:** a weak brake slips during the test, so the arm must hang or be supported. STOPBOARD line 255 already says so.
- **Already handled?** [BENCHDAY](../../topics/BENCHDAY.md) pushes to about 4 N·m once. The daily start test does not.
- "Every 8 hours or shift" is worth adopting: it costs seconds. The guidance is for industrial machines and does not bind us.
- Source: [mayr static test leaflet](https://www.mayr.com/produkte/zusaetzliche-informationen/hinweise-und-empfehlungen-zum-statischen-bremsentest_en-rotation.pdf), 04/26/2022, p. 1 (saved copy); [DGUV FBHM-005](https://publikationen.dguv.de/widgets/pdf/download/article/4334), items 2.2 and 2.3. Maker's guidance; estimate for the distances. Confidence: high for the texts, medium for the sums.

### 5. The angle chip: not upheld as written

- **The proposed order does not give a working sensor.** MA600 Rev. 1.0, table 10: register 14 is 0 as delivered. Table 29: with that value the six pins carry U, V, W, A, B and Z. None carries the pulse signal.
- So "sends 1 kHz pulses as delivered" is wrong. 1 kHz is only the rate it would use once the pulse output is switched on.
- **The failure is loud.** The board calls the sensor dead after 3.5 ms without a pulse. The joint stops at its first start. It is a lost afternoon, not a hidden danger.
- **What to do instead:** write the exact type in the parts list. Program the pin setting **and** the rate, read both back, and measure the pulse period at every start. That rule fits any chip.
- **Already handled?** [stopboards](../stopboards/REPORT.md) finding 8 says this correctly. This report should agree with it.
- That page also met a search result calling the MA600 "not for new designs". Unverified, but one more reason not to forbid the MA600A.
- Confidence: high for the MA600. The MA600A is unverified: its only sheet found is confidential.

### 6. Perfect current sensors: not upheld

- The finding is fair: `data.py` leaves the sensor entry empty.
- It changes no part or rule. The current-check limits come from [FALSESTOP](../../topics/FALSESTOP.md), which already counts ±3 % gain error for this drive.
- Worth doing when the joint is run again anyway: switch the noise on, and correct SPEC line 109.

### 7. Gear load in a brake stop: uphold with correction

**The builder should act, although the report lists no action.** A stop from full speed is planned on a flange rated 100 N·m, safe to 120, with 150 as its last limit.

- **My sum is lower than 180 N·m.** The brake slips above its own torque, so it limits the bounce. I let the motor stop first and the arm then swing against the slipping brake, without damping:

| Brake at the joint | Arm | Gear | Peak by hand |
|---|---|---|---:|
| 60 N·m | 0.18 kg·m² | 1,614 N·m/rad | 106 N·m (our simulation: 84) |
| 60 N·m | 0.70 | 1,614 | 121 N·m |
| 105 N·m | 0.70 | 1,614 | 152 N·m |
| 105 N·m | 0.70 | 640 | 122 N·m |

- In the first row the sum reads about 26 % higher than the simulation. Scaled down by that, a real arm gives roughly 95 to 120 N·m. That is about the flange's rating **even with an ordinary brake**, and over it with a strong one.
- **Cheapest change:** do the first stops at a third of full speed, read the flange peak, and go faster only while the next step stays under 100 N·m. No new part.
- **A 200 N·m flange** is the other way. The project's price note covers sizes up to 200 N·m at $135. But its errors in N·m double, which hurts the check against the weighed arm. I would not start there.
- Confidence: medium that the rating is reached, low on each peak.

### 8. Permission: not upheld as a change

- **The contradiction is not one.** [PACKAGE](../../topics/PACKAGE.md) line 140 sets the maker's own time limit to 50 ms, after which the drive slows down and holds. VIRTUALJOINT's 20 ms is our added permission, after which the drive lets go. Both can be right together.
- **Lengthening it has a price.** At 4.7 rad/s, 30 ms more is 4.7 × 0.030 × 0.4 m = 56 mm more for a silent computer.
- Keep 20 ms and do card D first. If it is ever changed, BENCHDAY's 25 ms mark must move too, or a good drive gets "advice overturned".

### 9. Battery: not upheld

RECOMMENDATION already says not to buy one, and the first steps use a bench supply. The [battery](../battery/REPORT.md) page sets the resistance limits. Nothing changes today.

### 10. Friction: not upheld alone

Stop distances hardly move, as the report says. The only effect is on the bench-day mark, which is covered under 2. Do not raise the simulated friction on this evidence: more friction makes stops look shorter.

### 11. Holding current: uphold

- The locked reading comes from a job where the brake opens under a resting arm (`predict.py`, job "hold"). The bench plan says the drive lifts the arm (`steps.py`, step "locked"). So the bench may read up to 15.6 A against a locked 12.9 A, with nothing wrong.
- Repeating the reading, as BENCHDAY advises, would give the same wrong answer.
- **Fix:** lift to 0.3 rad, close the brake, let the drive go, open the brake again, wait half a second, read. No new risk beyond a normal planned stop, since the kit requires a passed brake before any lift.
- Confidence: high for the mismatch, medium for the size.

## In what order

1. Choose the arm. Correct the bench-day marks, the brake test and the holding procedure on paper.
2. Predict again with the new arm, gear and damping, before ordering.
3. When parts arrive: program the angle chips, then test the gear unpowered.
4. Make brake stops at rising speed with the flange peak in view.

**Nobody may be within reach of a powered or raised joint at any of these steps.**

## What I did not check

- Whether a steel shaft of the right length can be bought and held in the kit.
- The user report on play, the push study and the lateness paper. I assumed them true.
- Whether 2.8 N·m wears the brake if repeated for years. mayr leaves the test torque to the machine's maker.
- Any of the distances or peaks in simulation. The report's cards A and B would do that.
