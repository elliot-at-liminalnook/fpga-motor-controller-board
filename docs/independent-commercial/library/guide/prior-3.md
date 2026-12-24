# Prior art 3: does a 15:1 leg gear still pass with motor drag and a 60 A limit?

*The checks and experiment cards on this page are ideas, not approved bench procedures. Do none with motor power until its procedure is approved.*

**Partly known, and the rest is a page of arithmetic. Shrink the computing job to one regression test, and measure one motor instead.** By hand, 15:1 stays the right starting ratio for the example leg. The 60 A setting does not stop it. Motor drag can cost it up to 7% while standing on a bad day. How the motor sheds heat matters more: published motors move the answer from a pass to a 31% failure.

*2026-12-23, corrected after a challenge the same day. Nothing was run. Every margin is our estimate from the project's model inputs. The motor has not been measured.*

## The question

From [the queue](../QUEUE.md), light job 3: "Does 15:1 still pass with motor drag and the drive's 60 A limit?"

- **It decides:** leg gear, motor, and whether legs need an easing motion while they hold.
- **The queue expects:** the bad-day margin at 15:1 falls from +1% to between 0 and −7%, and 14:1 fails with the largest drag.

**Words.** *Motor drag:* torque needed to turn an unpowered motor, from its iron and bearings. *Bad day:* motor 10% weak, 30% more winding resistance, twice the gear friction. *Margin:* how much the demand could grow before a part stops it. *Easing:* slowly lowering the motor torque after a stop, so friction no longer adds to the load. *K/W:* degrees of warming per watt.

## Answer: partly known

| Part of the question | Status | Answer |
|---|---|---|
| Size of the drag, similar motors | Known, but scattered | 0.03 to 0.17 N·m near standstill, scaled to our motor's weight |
| Drag of the M8325s itself | **Not found** | The [maker's table](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html) has no no-load current, drag or cogging row. Three web searches and a [forum thread on its specifications](https://discourse.odriverobotics.com/t/m8325s-specifications/11435) gave none |
| Effect of drag and 60 A on the margin | Hand sum | See the tables below |
| Does the motor pay for friction while still? | Partly | After lifting, mostly yes. After lowering, friction helps |
| How hot a standing motor gets | **Not found** for this motor | Similar motors disagree by 2.5 times. This is the largest unknown |

## How large is the drag?

Our motor weighs 0.84 kg. Scaling by weight is a rough rule, not a law: the table shows it missing by more than ten times between motor types.

| Motor | Evidence | Drag, N·m | Scaled to 0.84 kg |
|---|---|---:|---:|
| MAD 8318, 0.646 kg | measured by a drive maker | 0.127 | 0.165 |
| be8108, 0.230 kg | same | 0.030 | 0.110 |
| mj5208, 0.192 kg | same | 0.0129 | 0.056 |
| gbm5208, 0.193 kg | same | 0.0082 | 0.036 |
| Hoverboard hub, 4.26 kg | same | 0.089 | 0.018 |
| dcws500 spindle, 1.302 kg | same | 0.0189 | 0.012 |
| T-Motor U8, 0.238 kg | measured in a paper | 0.0091 | 0.032 |

- The first six are the constant part `d0` in `vendor/moteus/docs/mpat.html` (lines 2770 to 2960), dated 2025-07-10 to 07-14. The maker calls it iron loss. Whether bearings are included is not stated.
- The U8 figure is the offset of a no-load line: 65 mA, or 9.1 mN·m ([Lee, Pan and Rouse, 2019](https://par.nsf.gov/servlets/purl/10297861), sections III-B and IV). The authors warn that a straight line may not fit near zero speed. The weight is the project's catalogue figure.
- The hub and the spindle are different kinds of motor, so the range below leaves them out.

**A second check, while turning.** A no-load ("idle") current gives an upper bound, because it includes the drive's own losses.

- The U13II KV130 (0.99 kg) idles at 1.5 A and 18 V ([maker's page](https://www.ligpower.com/product/U13-v2-KV130-Power-Type-UAV-Motor.html)). That is 27 W at about 2,340 turns a minute (245 rad/s), so at most 27 / 245 = 0.11 N·m. Scaled to our weight: 0.093.
- Its KV65 sister idles at 1.7 A ([same maker](https://store.tmotor.com/goods-1069-U13.html)). The same sum gives 30.6 / 122.5 = 0.25 N·m at half the speed. This is a looser ceiling, not a contradiction.
- At the same 245 rad/s (39 turns a second) the MAD 8318 fit gives 0.127 + 0.00183 × 39 = 0.20 N·m. Scaled, that is 0.26. **So two motors near ours in size differ by at least 2.8 times.**

**Range to use: 0.03 to 0.17 N·m.** The top comes from one motor, and the U13II argues against it. The study already uses this top value while the joint moves. Confidence: medium for the class, low for the M8325s.

## What drag does while the joint stands still

Inputs: load 17.28 N·m, bad-day gear friction 23.8% of load plus 1.22 N·m, 0.083 N·m/A less 10%. The study's heat model allows 21.0 A standing on a bad day.

*Worked example, 15:1, drag 0.165, motor pays all:* (17.28 × 1.238 + 1.22) / 15 = 1.507 N·m. Add 0.165 to get 1.672. Divide by 0.0747 and add 0.7% for lost torque: **22.5 A**. Margin 21.0 / 22.5 = **−7%**.

| 15:1, bad day, standing | No drag | 0.05 N·m | 0.165 N·m |
|---|---:|---:|---:|
| Motor pays all friction and drag | +3.5% | about 0% | **−7%** |
| Motor pays 80% of both | | | about 0% |
| Eased, or load only | +36% | +36% | +36% |

- The stored study agrees on the first column: 20.3 A and +3.5% (`studies/legratio/sweep.json`).
- **On an expected day drag does not matter.** The worst drag raises 16.1 A to about 18.1 A, against 24.0 A allowed: 32% to spare.
- **Break-even drag is about 0.05 N·m** on the bad day if the motor pays for everything.
- **Speed still limits 15:1 at +1%** on the bad day. The study already counts 0.23 N·m of drag there.
- The bad day doubles gear friction but not drag. If drag doubled too, standing would be −15%. The extra 2.4 A or so would also use nearly all of the 1% on speed.
- The queue's 15:1 estimate holds. Its line on 14:1 is too kind: 14:1 already fails by 3% with no drag, and by about 13% with 0.165.

**Does the motor really pay for all of it?** Usually not quite. Iron and bearing drag resists motion in both directions, so at rest it acts like friction. It can help as well as hurt. The project's analysis of public servo logs ([dataset](https://zenodo.org/records/25367741), [LEGRATIO](../../topics/LEGRATIO.md)) found the motor paid 67 to 79% of the friction after lifting. After lowering, friction carried part of the load. Those are small servos with another gear type, so confidence is medium.

**Part of the drag may be counted twice.** The gear friction was fitted on a complete actuator, motor included. If all its constant part were really motor drag, the worst case would be 21.4 A, or −2% instead of −7%.

## What the 60 A setting does

The hardest moment is speeding up the leg while it carries the load. Drag is already inside these figures. All come from the stored study (`points.csv`), and the hand method gives the same.

| Ratio | Bad-day peak | Margin to 60 A |
|---|---:|---:|
| 12:1 | 65.8 A | **−9%** |
| 13:1 | 62.1 A | −3% |
| 14:1 | 59.1 A | +2% |
| 15:1 | 56.7 A | +6% |

*Check at 15:1:* (35.28 × 1.238 + 1.22) / 15 = 2.99, plus 0.23 drag, plus 0.82 to spin the rotor, is 4.04 N·m. Divided by 0.0747 and corrected for lost torque, that is 56.7 A.

**Missing this limit makes the leg slower. It does not drop the load.**

- At 12:1 and 60 A the motor gives about 4.25 N·m, and the job asks 4.61.
- Each 1 rad/s² costs 0.025 N·m at the motor. The leg therefore reaches about 86 rad/s², not 100.
- The 34.56 N·m peak load without that acceleration needs about 54 A, which fits.
- 13:1 reaches about 95 rad/s².
- On an expected day 12:1 needs 53 A and passes in full.

LEGRATIO gives 12:1 a bad-day pass of 8% when eased, but it used the drive's 120 A limit. At 60 A that pass holds only if a slower bad-day start is acceptable.

**The 43.5 kg robot is another matter.** Its fast crouch asks 54 N·m. At 60 A on a bad day we get about 48 N·m by hand, 10% short. At 70 A we get about 56. [legloads/choice.md](../legloads/choice.md) reached the same view. Standing at 25 N·m on an expected day has 3% of room without drag, and none above about 0.065 N·m of drag.

## The heat path matters more than drag

A standing motor can stop at an angle where one phase carries the full peak. That phase makes twice its average heat. The study doubles the whole heat path, 1.27 K/W, to get 2.54.

**That is too harsh for part of the path.** Only the step from winding to case is private to one phase. All phases share the step from case to air. The hot winding therefore sees 2 × inner + outer. This assumes the case is at one temperature.

The table puts three published splits into that sum and scales them to 0.84 kg. At 15:1 on a bad day:

| Split taken from | Inner / outer, K/W | Hot path, scaled | Current allowed | No drag | 0.165 N·m | Eased |
|---|---|---:|---:|---:|---:|---:|
| The study's rule | not split | 2.54 | 21.0 A | +3.5% | −7% | +36% |
| U8, bare | 0.5 / 4.2 | 2.24 | 22.4 A | +10% | about 0% | +44% |
| U8 parts in a thin aluminium housing | 1.1 / 3.5 | 2.46 | 21.4 A | +5% | −5% | +38% |
| maxon EC 90 flat, 0.6 kg | 2.6 / 1.91 | 5.68 | 14.1 A | **−31%** | **−38%** | **−9%** |

- *Worked example, bare U8:* 2 × 0.5 + 4.2 = 5.2 K/W. Times (0.238 / 0.84)^(2/3) = 0.431 gives 2.24. Then 21.0 × √(2.54 / 2.24) = 22.4 A.
- Sources: Lee and others, Table I, opened again. The maxon figures are a maker's rating as read by [heat/similar.md](../heat/similar.md), finding 11. We did not reopen that sheet.
- **The U8's total misses our weight rule by 1.6 times, yet it does not sink 15:1.** Most of its resistance is in the shared step.
- **A motor that sheds heat like the maxon would fail even when eased.** Easing is no cure for a poor heat path.
- **The rule was checked against more than one motor.** Measured over rule is 0.91 for the be8108, 1.34 for the mj5208 and 1.6 for the U8. The hoverboard hub misses by about 5.6 times, but its shape is very different.

**The maker's rating is mildly good news.** ODrive gives 40 A in still air. With the harsh doubling that becomes 40 / √2 = 28 A, and 25 A with bad-day resistance. That covers 22.5 A by 10%. The page gives neither the winding temperature nor the air temperature, and does not say whether the motor was turning. The study assumes 40 °C air and 110 °C copper.

## What an experiment would still add

| | |
|---|---|
| **Computing** | Almost nothing. On a bad day speed rules out 16:1. Standing heat rules out 12:1, 13:1 and 14:1 unless eased. 60 A also slows 12:1 and 13:1 |
| **Hardware** | The two unknown inputs: this motor's heating at standstill, then its drag |

**Shrunk computing job (light).** Add drag to the holding sum and set the limit to 60 A. Keep one test: 17.28 N·m, 15:1, no friction, 0.165 N·m must give 1.317 N·m (17.28 / 15 + 0.165). Then rerun the table once for the record. No sweep over drag is needed. *Changes our mind:* a result more than 2 points from the tables above, which would mean a mistake here or in the code.

**Hardware card (needs the owner's yes to buy one motor).**

- *Question:* what is the drag of a bare, unpowered M8325s, and how much does it vary with angle?
- *Method:* no supply is connected. Wind thread round the rotor and pull it slowly with a small spring scale. Average the pull over whole turns, in both directions.
- *Why not hanging weights:* cogging (the magnets' notchy pull) sets the weight that starts the motor. The weight then speeds up, so neither reading is the drag.
- *By hand:* rotor radius 46 mm, so 0.05 N·m is 111 g of pull and 0.165 N·m is 366 g.
- *Changes our mind:* under 0.05 N·m, drag no longer matters for this choice. Over 0.17, easing becomes a requirement at 15:1.
- *Load:* hardware, under an hour. Priority: second. The heating run in queue test 14 decides more.
- *Heating target:* at 15:1 the hot path must stay below about 2.7 K/W without drag, or 2.2 with 0.165 N·m. Eased, 4.7.

## Recommendation: shrink

| Decision | What this page says |
|---|---|
| Leg gear | Keep 15:1. Drag and 60 A give no reason to change ratio |
| The $32 stage that makes 12:1 | At 60 A it needs easing and a slower bad-day start. Accept both, or raise the limit after checking heat |
| Easing | Plan for it on any leg that stands for minutes. It removes the failure drag can cause, not a poor heat path |
| Motor | Do not reject the M8325s on drag. Measure its standing heat before buying more than one |

## Findings

| # | Claim | Evidence type | Confidence | Affects |
|---:|---|---|---|---|
| 1 | Drag of similar motors scales to 0.03 to 0.17 N·m | measured, then our estimate | medium for the class, low for ours: weight scaling is crude | `studies/gearing/catalog.py` |
| 2 | Drag costs 15:1 up to 7% standing, bad day; nothing that matters on an expected day | estimate | medium: matches the stored study without drag | `topics/LEGRATIO.md` |
| 3 | 60 A leaves 15:1 about 6% on a bad day | our simulation inputs, checked by hand | medium | `studies/package/heat.py` limits |
| 4 | 12:1 at 60 A loses about 14% of its bad-day acceleration, not its load | estimate | medium: same formula reproduces the stored 65.8 A | `topics/LEGRATIO.md`, 12:1 columns |
| 5 | The split of the heat path moves 15:1 between +10% and −31% | measured and maker's ratings, then our estimate | medium for the direction, low for the size: scaled by weight | `studies/gearing/catalog.py`, `rth_rule`; `studies/package/sweep.py`, `stall` |

## What this page does not show

- **No program was run.** The hand sums use the project's own formulas, so they share its mistakes.
- **Gear friction comes from another gear**, a 9:1 actuator: 0.37 N·m plus 8.8% of torque ([Nesler and others](https://arxiv.org/abs/2110.01562), end of section III-C). The second stage's share is our guess.
- **Lost torque at high current is a guess** for the M8325s. If it loses torque like the U8, LEGRATIO finds that none of 12:1, 14:1, 15:1 and 16:1 passes a bad day.
- **The heat split assumes an even case.** Hot spots inside a coil would make it worse.
- **Some sources refused us.** Kollmorgen's papers on standstill heating, the MIT small-robot actuator thesis and a maxon support page could not be read, so nothing here rests on them.

## Changed after challenge

Sums redone by hand, and the U8 paper, the friction paper, the motor makers' pages and the project's formulas opened again. The dataset page was opened, but its logs were not re-analysed.

1. **Withdrawn: "15:1 would fail by 18 to 26% if our motor cooled like the U8."** That doubled the whole heat path. With the U8's own published split, 15:1 passes without drag and breaks even with the worst drag.
2. **Added: the opposite case.** A maxon-like split fails by 31%, and by 9% even when eased. "Easing removes the failure" now covers drag only.
3. **Corrected: "12:1 fails at 60 A."** It starts about 14% slower on a bad day. It still holds and lifts the load.
4. **Corrected: 12:1 and 13:1 peaks were labelled hand sums.** They are in the stored study, as 65.8 and 62.1 A.
5. **Corrected: 14:1 with the worst drag** fails by 13%, not 12%.
6. **Corrected: the two U13II idle currents do not conflict.** Both are ceilings, at different speeds. The tighter one argues against the top of our drag range.
7. **Added:** the expected-day result, the size of the possible double count (5 points), and drag's cost on the speed margin.
8. **Removed:** an unopened Kollmorgen excerpt and the margin built on it.
9. **Changed the drag test** from hanging weights to a slow, averaged pull, and ranked the heating test first.
10. **Survived:** 15:1 as the start, the −7% figure, the +6% at 60 A, the 48 N·m crouch figure, and the advice to shrink.
