# Our added stop check would halt almost every arm of the recommended robot. A limit in volts fixes that, if the angle sensor is calibrated

**The winding check as [GUARD](GUARD.md) set it does not work on the motors we recommend.** Its limit is one fixed electrical speed. The recommended motors have three times as many magnets, and more gearing. So the same joint motion fills the limit five times faster, and most simulated arms stop for no reason. Learning does not rescue it.

**With the limit given in volts, plus a tenth of the speed, a careful set-up test is enough.** We saw no false stop in 8,000 simulated arms. That is not proof of a rate, because those arms share only 200 ways of moving.

**That result needs three things you must do:**

- **Know the motor's angle to about 0.25° at the shaft** (1 sigma, two thirds of motors better). At 0.41° the check stops healthy arms again.
- **Do your own set-up test of resistance, magnet strength and inductance.** The maker's calibration alone still misses the mark. Inductance must be right within about 15%.
- **Let the drive set its current sensors to zero again once it is warm.** Otherwise the three-current check can also trip.

**As configured, both drives stop on one badly wrong angle reading.** Revision E stops from 0.2 rad of error at the motor shaft, and on a missing or damaged reading. moteus stops from about 0.82 rad on a heavy joint and 0.35 rad at the elbow. *Corrected on 2026-12-22:* we had said moteus needs ten in a row. That is true of our own jump check, but the maker's speed-error rule, which the [package](PACKAGE.md) switches on, acts first ([GUARDPACK](GUARDPACK.md#bad-angle-readings)). Neither drive should stop on one reading. Revision E would need fewer than 1 bad reading in 228 billion to meet the mark. Its current sensor is clearly better in the three-current check.

**The total is still unknown.** Nobody has published how often robot joints get bad angle readings. The [stages below](#what-you-may-run-and-when) say how to count them.

Written 2026-12-22 11:56 UTC. Nothing here was measured by us. Every number carries its label.

**Withdrawn:** the first version said learning brings this check to 0.06 false stops per branch, under the mark. That was counted on an arm with 8:1 gears and 7 pole pairs, which nobody recommends. [What the review changed](#what-the-review-changed) lists the rest.

## Terms

- **False stop:** a check takes torque from a healthy joint.
- **Arm, branch:** our simulated arm has three joints. A supply branch feeds four, so branch rates are arm rates times 1.33.
- **The mark:** 0.632 false stops per branch in 500 hours, from the [fault tree](FAULTTREE.md).
- **Winding check:** the drive compares the voltage it applied with what the motor's resistance, current and speed predict. A large gap means a fault, or wrong motor values.
- **Pole pairs:** pairs of magnets around the motor. **Electrical speed** is motor speed times pole pairs.
- **Share of the limit:** how full a check is. At 100% it stops the joint.
- **Learning:** the drive slowly corrects its stored resistance, magnet strength and switching loss. Our code, `studies/falsestop/learn.h`.

## The arm we simulate now

The motors, gear and current limits are those of the [package](PACKAGE.md). The links, load, motion and pushes are GUARD's.

| | First version | Now |
|---|---|---|
| Shoulder | made-up motor, 7 pole pairs, 60 A | M8325s, 20 pole pairs, 60 A |
| Elbow, wrist | made-up motor, 7 pole pairs, 30 A and 20 A | be8108, 21 pole pairs, 20 A |
| Gear | 8:1 | 14:1 |
| Electrical speed when the elbow turns at 1 rad/s | 56 rad/s | 294 rad/s |

The shoulder gets the heavy joint's motor because this arm needs up to 21 N·m there and a be8108 gives 17. That is our choice.

## False stops from wrong motor values

Our simulation: 8,000 arms, ten hours each, over 200 arms with two simulated hours. False stops per branch in 500 hours, with a 95% range.

| Motor values come from | GUARD's limit, 150 electrical rad/s | 1.5 V plus a tenth of the speed | The same, pessimistic | Closest arm, share of limit |
|---|---:|---:|---:|---:|
| The data sheet | 664 (637 to 693) | 0 | 0 | 72% |
| The maker's calibration, once | 665 (637 to 693) | 2.0 (0.55 to 4.3) | 11.9 | 132% |
| Own careful set-up test, once | 604 (575 to 634) | 0 | 0 | 71% |
| The same, corrected by a temperature sensor | 540 (513 to 568) | 0 | 0 | 71% |
| The same, then slow learning | 350 (326 to 375) | 0 | 0 | 71% |
| The maker's calibration, then slow learning | 403 (377 to 428) | 0 | 0 | 76% |

- **The pessimistic column** adds 16 points of the limit to every arm. That is how far our formula once read too low.
- **The maker's calibration** leaves 1 in 250 arms bad.
- **"0" is weak evidence.** With 200 ways of moving and none bad, up to 1 in 67 could still be. The margin says more: the closest arm stayed well under the limit.
- **How the limit was chosen:** on 60 other arms, the smallest limit at which learning met the mark with the pessimistic points added, plus one step. We had to do this twice. The first try gave 1.0 V, before we saw how badly learning measures a lightly loaded joint.
- **1.5 V is** 542 electrical rad/s on the M8325s and 769 on the be8108.

**Real recordings agree that the old limit is too tight.** On a healthy 21-pole-pair motor it was passed at 1,000 rpm and 20 A, at 131%. The new limit was filled to 46% at most (published measurement, our analysis).

## What the result depends on

**The angle.** One motor turn holds 20 or 21 electrical turns, so a small shaft error is a large electrical one. False stops per branch in 500 hours, as computed, then pessimistic:

| Angle error, electrical rad, 1 sigma | At the be8108's shaft | Own test | Own test, then learning |
|---:|---:|---:|---:|
| 0.05 | 0.14° | 0, 0 | 0, 0 |
| 0.1 | 0.27° | 0, 0.68 | 0, 0.62 |
| 0.15 | 0.41° | 4.3, 25 | 4.1, 23 |
| 0.2 | 0.55° | 48, 121 | 46, 114 |
| 0.3 | 0.82° | 235, 338 | 230, 332 |

A common magnetic sensor, the AS5047P, may be 0.8° crooked at best magnet placement and 25 °C (data sheet p. 9). So it needs a correction table made on the motor. moteus stores such a table (`motor.offset`, `fw/motor_position.h:544`). We found no figure for what is left after it. **Measure that first.**

**Resistance is forgiving now.** Error left in the stored value, 1 sigma:

| Left over | Own test | Then learning |
|---:|---:|---:|
| 4% | 0, 0 | 0, 0 |
| 16% | 0, 0 | 0, 0 |
| 25% | 0, 2.4 | 0.10, 1.32 |
| 40% | 16.9, 44 | 9.6, 28 |

**Inductance matters too,** because current times electrical speed is large. Error in the stored value, 1 sigma:

| Error | Own test | Then learning |
|---:|---:|---:|
| 10% | 0, 0 | 0, 0 |
| 20% | 1.12, 1.82 | 1.12, 2.1 |
| 30% | 19.2, 26 | 19.2, 26 |

We assume 17%, with a mean error of 7%, from the maker's published test. So the result above has little to spare.

## Does the wider limit still see real faults?

**Sudden ones, yes. Slow ones, often not.** The unchanged check ran at 15,000 times a second on 15 new joints for half an hour each, with a planted fault.

- **An angle sensor that slips by 0.8 electrical rad** (2.2° at the shaft) was noticed in 15 of 15 runs with learning, at worst after 40 s, once the joint moved fast enough. By hand, that needs 3.9 rad/s at the elbow. A joint that hardly moves hides it.
- **Resistance that rises to 2.5 times normal in ten minutes** was noticed in 5 of 15 runs without learning and 0 of 15 with it. The wider limit misses most of it, and learning adapts to it. The first limit on the first arm caught 15 of 15 and 10 of 15. Watch the winding temperature for this fault.
- **One current sensor reading half** was noticed in 0 of 15 by this check. The three-current check must catch it.
- **Learning's own warning is no help.** It reported reaching its edge in 15 of 15 runs with that fault, but also in 4 of 15 healthy ones.

**So we no longer recommend learning for this check.** After a careful set-up test it adds nothing here, and it hides slow faults. It would only rescue a motor left on the maker's calibration. A winding temperature sensor does not adapt to a fault in this way. Learning also misses badly on a lightly loaded joint: resistance was wrong by up to 36%.

**Check of the formula:** we compared it with the unchanged check on 15 joints for half an hour each. The formula read at most 7 points of the limit too low. In the same direct runs, 4 of 15 healthy joints stopped within half an hour at GUARD's limit, and 0 at the new one.

## Every check, on both drives

| Check | moteus with our checks | Revision E with the same checks |
|---|---|---|
| Winding voltage | see above | **Unknown.** The maker's calibration errors were measured on moteus boards with moteus's routine |
| Three currents add to zero | needs 6 A and a warm zero, see below | No trip in 400,000 draws, even at 3 A |
| Supply 8 V over battery, battery takes current | 0 of 200 arms, highest +0.0 V | The same |
| the same, battery refuses, package's 1 Ω clamp | 0 of 200 arms, highest +4.2 V | The same, if its own voltage limit is also higher |
| the same, no clamp | **Every arm, every hour** | The same |
| Angle jumps | Our check needs 10 bad readings in a row. **The maker's speed-error rule needs 1,** if it is wrong by about 0.82 rad or more (0.35 at the elbow) | **Needs 1,** wrong by 0.2 rad or more |
| Lost messages | None: the checks in the drive do not use messages | The same |
| Card's rules (GUARD's f) | 0 removals on 95 arms of the first kind, 190 h. On the new arm: 0 removals and 3 pauses in 400 arms, 800 h, all from noise we assumed on the fault wire ([GUARDPACK](GUARDPACK.md#false-stops-of-everything-together)) | Not run |

Our simulation. A clean 200 arms only shows that fewer than 1 in 67 is bad.

### Three currents

**Set the limit in amps, not as a share of peak current.** The sensor's error is in amps. By hand, with every error at its data-sheet value, the sum can reach 7.5 A on the shoulder and 4.6 A on the elbow. The elbow's drive peaks at 20 A, so 20% is only 4 A.

Share of arms that can trip, 400,000 draws. "None" means none of them:

| | 15% of peak | 20% of peak | 6 A | 8 A |
|---|---:|---:|---:|---:|
| moteus, zeroed once, then up to 50 °C warmer | 1 in 15 | 1 in 72 | 1 in 313 | 1 in 20,000 |
| the same, twice the typical drift | 1 in 3 | 1 in 6 | 1 in 11 | 1 in 50 |
| moteus, zeroed again when warm (15 °C) | 1 in 400,000 | none | none | none |
| the same, twice the typical drift | 1 in 188 | 1 in 5,000 | 1 in 17,391 | none |
| Revision E | none | none | none | none |

- **Our first advice, 20%, was wrong for the package.** It was worked out for a 30 A elbow.
- **Use 6 A and zero the sensors again when warm.** moteus does that each time it starts from "stopped" (`fw/bldc_servo.cc:1087-1112`). A robot that never stops never does it.
- **Revision E has a real advantage here.** Its sensor chip drifts at most 0.25 µV/°C (INA240, p. 5). The moteus chip's 10 µV/°C is a typical value with no maximum (DRV8353, p. 14).
- **What 6 A misses:** a dead sensor on a joint that never draws more than 6 A.

### One bad reading

We ran Revision E's own reader (commit `e77d0b5`). One reading that is missing, damaged or flagged latches a stop at once. So does one that is 0.25 rad wrong. That last limit, 0.2 rad, is our adapter's setting. The reader allows 0.002 to 0.6.

| Chance that a reading is bad | Revision E, stops per joint in 500 h | Our jump check alone |
|---|---:|---:|
| 1 in a trillion | 0.04 | 0 |
| 1 in a billion | 36 | 0 |
| 1 in 10 million | 3,600 | 0 |

This is arithmetic, for 20,000 readings a second that go wrong one at a time. **The last column leaves out the maker's speed-error rule.** With the package's setting, one valid-looking reading that is wrong by 0.82 rad or more stops a heavy moteus joint, so its rate is not 0. **If they come in bursts, the jump check stops too:** with bursts averaging 10 readings, 39% reach ten.

**The comparison is not complete.** Our jump check ran alone, with the winding check switched off. A moteus keeps steering on up to nine wrong angles, about 0.6 ms. The wrong torque that makes is now in [GUARDPACK](GUARDPACK.md#bad-angle-readings).

Revision E's rule is a small firmware change: carry the last good angle over a few bad readings. It also stops on one sample of supply voltage, current or speed outside its limits. We did not count those.

## What would settle it

**Wrong motor values: many joints, few hours.** One warm working hour of each arm says most of it. Arms that stayed under 70% of the new limit in their first hour, and stopped in the next nine:

| Motor values | Passed the first hour | Stopped later |
|---|---:|---:|
| The maker's calibration | 7,380 | 0 |
| Own set-up test | 7,999 | 0 |
| Own test, then learning | 7,999 | 0 |

**Zero here is weak too, because nearly every arm passed and hardly any was bad.** On the first arm, 1 of 7,415 on their own test stopped later. With learning, both bad arms among 8,000 passed the gate. So the gate does not find rare stops.

**Outside causes, such as glitches and lost messages: hours.** If every joint is alike, the mark needs 9,480 clean joint-hours. That is 24 joints for 395 hours each.

**How honest are the ranges?** They now redraw the shared ways of moving and warmth first. On made-up data where 3 or 30 in 100 ways of moving carry the risk, they held the truth 96% and 100% of the time, where 95% is promised. The first version's method held it 89% and 90%, and 77% of the time in its own, harder test.

## What you may run, and when

The clean hours are our calculation. The gates are our judgement. **No stage allows a person under or within reach of a powered joint.** This page counts false stops, not danger.

| Stage | What runs | Move on when | Even then, per branch in 500 h |
|---|---|---|---|
| 0. No hardware | Checks on recorded logs and in simulation | Healthy logs never trip, planted faults always do | Nothing known |
| 1. One motor, bare shaft, low current limit | Checks count but cannot stop anything. Measure the angle error over a full turn | Angle error under 0.25°, 1 sigma. Each planted fault is noticed, and nothing else is | Nothing known |
| 2. Each joint alone, pushing on a spring, nothing that can fall | Checks still only count. Cold to fully warm at working current, about 3 hours | Every check stays below 70% of its limit. No more than 3 bad angle readings in a row | below 1,997 for one joint, 666 for three |
| 3. Arm, tested brakes, a load that may drop onto a soft stop | Checks armed. 3 joints, 100 hours each | No unexplained stop | below 20 |
| 4. Whole robot on a tether | 24 joints, 100 hours each | No unexplained stop | below 2.5 |
| 5. The same, untethered in an empty area | 24 joints, 395 hours each | No unexplained stop | below 0.63, the mark |

- **Until stage 5, plan as if any run may drop its load.**
- **Start the count again** if the program, a limit or the wiring changes. A new motor repeats stages 1 and 2.
- **For Revision E, change the angle reader before stage 2.** Otherwise the count measures its cables.
- **Always log** the share of each limit, bad readings by run length, message errors, and coil temperature.

## Where the numbers come from

| Quantity | Used | Source and label |
|---|---|---|
| Resistance against the stored value | maker's calibration: mean error 2%, spread (one standard deviation) 18%, worst 53% | [mjbots, 2025-04-24](https://blog.mjbots.com/2025/04/24/improving-motor-constant-calibration-in-moteus/), five motors, published measurement. Two of the five, a 7 g motor and a gimbal motor, are not of a kind an arm uses |
| Magnet strength | speed constant: mean 7%, spread 10%, worst 40% | same |
| Spread between motors of one type | ±12% resistance, ±12% no-load speed | Faulhaber Technical Information, PDF p. 29, documented by vendor. Not a drone motor |
| Heating | joints start at 24–33 °C and reach up to 86 °C, about +23% resistance | [Go2 robot data](https://doi.org/10.5281/zenodo.24274994), 48 h, two robots, published measurement |
| Current sensor gain | moteus chip ±3%, Revision E chip ±0.2% | TI DRV8353 (SLVSDY6A) p. 14; INA240 (SBOS662C) p. 5, documented by vendor |
| CAN errors | 0.01 to 100 errors an hour, at most 1 frame in 100,000 | [Mälardalen paper](https://www.es.mdu.se/pdf_publications/2078.pdf), second-hand, published measurement |
| Bad angle readings | **unknown** | One ODrive user saw about 1 in 10 million at rest, and nearly every reading once the motor was driven |
| What learning leaves in resistance | 4% on the shoulder, 16% on elbow and wrist | Our own development runs |

Our guesses: switching loss 0.15 V, angle error 0.05 electrical rad (0.14° at the shaft), and 4% resistance left after a careful set-up test.

## The mistake in the watcher study

**It is real, and it does not change the answer.** `studies/watcher/life.cpp`, line 66, keeps one order age for all three joints. When one joint's order is lost, the age is still set to zero. That joint then replays its old order as if it were new. We gave each joint its own age in our copy and reran the lost-message rows. With 1 message in 100 lost, the original dropped the arm 36 in 200 hours and the repaired one 37 in 200. At 1 in 10,000 they are the same. We did not repeat the 1,000-hour headline.

## What the review changed

An independent reviewer attacked the first version on 2026-12-22. **We accept every objection.**

| Objection | What we found | Now |
|---|---|---|
| The arm was not the recommended one | Right, and worse than the reviewer's estimate. A real rerun stops most arms at GUARD's limit | Rerun with the package's parts. Limit in volts |
| Two guesses decided the result | Right for the angle. Our 4% for learning was also wrong on this arm | Tables above |
| Ranges treated arms as independent | Right | Shared motion and warmth redrawn first. Coverage printed |
| "0 of 7,415" was 1, and the learning row was missing | Right. No test compared that number with the file | Table built from the file and tested |
| 20% does not cover the package's arm drive | Right | Limit in amps, warm zero |
| Revision E was charged with moteus's calibration errors | Right | Marked unknown |
| Revision E reads 20,000 times a second, not 10,000 | Right (`track.h`, line 3) | Its rates doubled |

The first arm's results are kept in `results/old_arm`.

## Reproduce

From the repository root. Results are in `independent/commercial/studies/falsestop/results`.

```
S=independent/commercial/studies/falsestop; $S/build.sh
AT=3 $S/recount.sh sweep; AT=3 $S/duty.sh 41 0 60 2 pack; AT=3 $S/duty.sh 43 0 200 2 pack
AT=3 $S/windings.sh development; AT=3 $S/windings.sh confirmation
P="independent/commercial/bin/heavy python3 -B -m independent.commercial.studies.falsestop"
for x in choose windings winding sensitive currents supply onebad glitch coverage settle evidence; do $P.rates $x; done
$P.recorded; $P.recount
independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_falsestop
```

Copies of the watcher and guard programs were taken 2026-12-22 09:39:17 UTC, with hashes in `studies/falsestop/snap/SHA256SUMS`. Motor, gear and package numbers were read 2026-12-22 and a test compares them. Revision E files are from commit `e77d0b5`.

## What this does not show

- **No measurement of ours.** The spreads come from five motors, one motor maker, two robots and data sheets. None is the motor you would buy.
- **No total rate.** Bad angle readings are unknown, and they could outweigh everything else here.
- **No proof of the mark, even for this one check.** 200 simulated ways of moving cannot show it.
- **What the new limit misses** is not on this page. GUARD's fault tests have since been rerun with it, in the maker's code ([GUARDPACK](GUARDPACK.md)). Slips and weak magnets often go unnoticed in slow or still joints.
- **The motor model has one inductance.** The be8108's differs by half between its two directions. We used the larger one, which matters here.
- **Resistance of the drive's own transistors is left out.** It is a sizeable share on the 24 mΩ M8325s.
- **Learning has only run in simulation.**
- **No legs, ground impacts or fingers.**
- **At most one stop an hour is counted,** because we assume someone looks after a stop.
- **The card's rules on the new arm** are counted in [GUARDPACK](GUARDPACK.md#false-stops-of-everything-together), not here.
- **moteus has its own fault checks.** We read them but did not count them.
- **A newer Revision E commit was not examined.**
- **The stages do not make a robot safe for people.**
