# The new limits leave healthy joints alone, but a slipped motor angle can hide in a joint that is slow or still

**The new limits leave healthy joints alone.** They stopped none of 30 healthy test runs on six simulated heavy joints, and none of 12 on three arms. The old winding limit stopped 24 of the 30, and 6 of the 12.

**The price is a blind spot at low speed.** A slip of 46 electrical degrees was stopped in 92 of 92 runs above 2.8 rad/s at the heavy joint, and in 24 of 263 below 2 rad/s. In the slower arm the checks missed 14 of 24 such slips, holding included. The hand ended up to 97 mm off its path. Magnets at half strength were missed in 17 of 24 arm runs, and the hand went up to 133 mm off.

**A frozen drive is the worst case, and the brake decides it.** The hand of a lowering joint goes 53 mm past the end of its path with a brake that grips in 20 ms. With the 24 to 32 ms that our own [stop board](STOPBOARD.md) expects, it goes 71 to 106 mm.

**Whether all checks together meet our false-stop mark is not known.** In two hours each, 3 of 400 healthy arms were stopped. *Corrected on 2026-12-23:* all three were **pauses**. The brake closed and the drive kept its torque. No arm lost its torque. That fits anything from 0.5 to 7.3 pauses per branch in 500 hours. The mark, 0.632, counts stops that take torque. So these count against it only if the board lets the drive go after a pause, as our [stop board](STOPBOARD.md) does today after 45 ms. All three came from noise on the fault wire, and we made up how much noise there is. Our guess alone predicts three. So the count mostly tells us about our guess. [Details](#false-stops-of-everything-together)

**moteus, set up as we recommend, also stops on one badly wrong angle reading.** We had said it needs ten. A maker's rule that we switched on ourselves gets there first. [Details](#bad-angle-readings)

**We withdraw "both drives have the same gaps".** They tie only when both get the limits sized for moteus. With limits fitted to each drive, on eight fresh heavy joints, Revision E stopped 219 of 432 faulted runs and moteus x1 147. Most of that lead is one fault: a current sensor that reads 3 A wrong. The rest depends on how long the x1's dead time really is, which nobody has published. [Details](#with-limits-fitted-to-each-drive)

**This is still no reason to build a drive.** The 3 A error left the hand no further off than in a healthy run, 8 mm, and either drive needs the card, the fault wire and the brake for the faults that move it far.

Written 2026-12-22 13:17 UTC, corrected after an independent review at 14:21 UTC. [What changed](#what-the-review-changed). Nothing here was measured on hardware. Every number is our simulation unless it says otherwise. In the moteus runs the maker's real control code executes. In the Revision E runs this project's own control files execute; they are identical at `b4a9646` and `e77d0b5`.

## Terms

- **Checks in the drive:** four tests we add to the drive's firmware: angle jump, winding voltage, sum of the three currents, and supply voltage.
- **Winding check:** compares the voltage applied with what the motor should need. A gap means a fault or wrong motor values.
- **Card, or stop board:** a separate small computer with its own angle sensor after the gears. It can brake a joint and cut its drive.
- **Fault wire:** a wire on which a drive tells the card it has quit. A **watchdog** pulls it if the drive's program freezes.
- **Electrical degrees:** the M8325s has 20 pairs of magnets, so 180 electrical degrees is only 9 degrees at its shaft.
- **Off its path:** how far the hand leaves the path it was told to follow. For the heavy joint this is the distance past the end of the path. The healthy heavy joint is already up to 8 mm off. The healthy arm is up to 39 mm off while lowering and 15 mm otherwise.
- **The mark:** 0.632 false stops per supply branch in 500 hours, from the [fault tree](FAULTTREE.md).

## What was tested

- **Parts:** those of the [package](PACKAGE.md) and [leg gears](LEGRATIO.md). M8325s with moteus x1 for the heavy joint and the arm's shoulder, be8108 with moteus n1 for elbow and wrist, 15:1 gears, 9 cells, brakes, 1.0 Ω clamp. The maker's settings are the package's, not the factory's, with two exceptions. `servo.fet_junction_hot_start` is 0 here and 1 in the package; 24 healthy runs with 1 came out the same. All joints use the standing position-error limit, 0.22 rad; for walking see [below](#the-wider-limit-for-walking). LEGRATIO chose 15:1 for the legs; we used it on the arm too. **This is not quite the arm the package first listed.** That one had n1, be8108 and a 14 N·m brake at the shoulder too. Ours has x1, M8325s and 37.8 N·m there, because the be8108 is too weak for this load ([FALSESTOP](FALSESTOP.md)). No fault or false-stop test has run on an arm with n1 and be8108 at the shoulder. The package now asks for `servo.max_voltage` 47.8; we ran the earlier 46. That differs only above 43 V, and no run in the fault tables passed 41.4 V.
- **Limits:** winding check 1.5 V plus a tenth of the electrical speed, three-current sum 6 A, both from [false stops](FALSESTOP.md). The card subtracts each gear's own twist, as [the whole robot](ROBOTPACK.md) needs. We changed no limit after seeing results.
- **Calibration assumed:** motor angle known to 0.05 electrical radian (0.14° at the shaft), resistance to 4%, magnet strength to 0.6%, each 1 sigma. Current sensors zeroed again when warm. Motors start up to 60 °C warmer than at set-up.
- **Faults:** 22, each started while holding, moving sideways, lifting, and lowering (twice). The moves are fast, 1 rad in 0.3 s, and the fault strikes near top speed. **We watched for half a second after the fault,** so "missed" means not noticed within that time. On the arm we ran ten of them, with one start while lowering.
- **Machines:** six simulated heavy joints and three arms with moteus, four and one with Revision E. Five runs on one machine are not five independent trials, so read "30 runs" as six machines.

## What the checks catch

moteus on the heavy joint, everything acting together. "Usual" is the middle of the runs that stopped.

| Fault, struck at 4 to 6 rad/s or while holding | Stopped, of 30 (6 holding) | Missed while | Usual / worst time, ms | Hand off its path, stopped / missed, mm |
|---|---:|---|---:|---:|
| Motor angle freezes | 26 | hold 4/6 | 5.4 / 297 | 49 / 6 |
| Motor angle slips 11° (electrical) | 0 | all | – / – | – / 8 |
| Motor angle slips 23° (electrical) | 19 | hold 6/6, lift 1/6, lower 4/12 | 8.1 / 66 | 0 / 9 |
| Motor angle slips 46° (electrical) | 24 | hold 6/6 | 5.0 / 6.0 | 0 / 17 |
| Motor angle slips 90° (electrical) | 30 |  | 4.7 / 49 | 37 / – |
| Motor angle slips 180° (electrical) | 30 |  | 4.7 / 14 | 18 / – |
| Motor angle jumps to and fro by 46° | 29 | hold 1/6 | 5.5 / 288 | 12 / 8 |
| Motor angle jumps to and fro by 180° | 30 |  | 4.7 / 16 | 20 / – |
| One current reads zero | 29 | hold 1/6 | 3.4 / 45 | 9 / 3 |
| One current stuck at its last value | 26 | hold 4/6 | 4.0 / 364 | 10 / 4 |
| One current reads half | 23 | hold 4/6, move 3/6 | 3.6 / 73 | 9 / 4 |
| One current reads 3 A off | 0 | all | – / – | – / 6 |
| One current reads 6 A off | 23 | hold 3/6, move 2/6, lift 1/6, lower 1/12 | 3.2 / 160 | 9 / 6 |
| One current reads 12 A off | 30 |  | 2.8 / 3.4 | 10 / – |
| Resistance 1.5 times | 0 | all | – / – | – / 7 |
| Resistance 2.5 times | 0 | all | – / – | – / 7 |
| Resistance 4 times | 12 | hold 6/6, move 6/6, lift 6/6 | 79 / 167 | 14 / 4 |
| Magnets 10% weaker | 0 | all | – / – | – / 10 |
| Magnets 25% weaker | 2 | hold 6/6, move 4/6, lift 6/6, lower 12/12 | 7.4 / 8.2 | 0 / 18 |
| Magnets 50% weaker | 24 | hold 6/6 | 6.0 / 22 | 0 / 23 |
| One motor wire open | 30 |  | 13 / 76 | 12 / – |
| Drive's program freezes | 30 |  | 2.7 / 3.2 | 53 / – |

- **These scores hold for fast moves.** In moves that take 1 s instead of 0.3 s, 0 of 96 slips of 46° were stopped, with the hand up to 15 mm off. Freezes, slips of 46° or more, open motor wires, and a current that reads zero, stuck or 12 A off were stopped in every fast run.
- **Holding is the weak spot.** Most of what was missed was missed there. Two of six freezes at rest let the hand drift up to 49 mm before the checks acted, 297 ms later at worst. The other four were never noticed, and the joint simply held.
- **Slow wear is not seen.** Resistance up to 2.5 times and magnets 10% weaker never tripped anything. These need a set-up test repeated from time to time, not a stop.
- **The worst distance is the frozen program while lowering.** The checks notice in 3 ms, but the load falls until the brake grips. The table assumes 20 ms. A faster brake helps here. A better drive does not:

| Brake grips after | 20 ms | 24 ms | 28 ms | 32 ms |
|---|---:|---:|---:|---:|
| moteus, 6 machines, hand past the end of its path, mm | 53 | 71 | 88 | 106 |
| Revision E, 4 machines, hand past the end of its path, mm | 53 | 70 | 88 | 106 |

By hand, 4 ms more brake time costs 13 to 24 mm. The runs give 17 to 18.

- **The stop itself is rough.** Shorting the motor's windings pulls about 130 A for a moment. We did not check the gears against that.

**Speed decides.** 46° slips at random moments of fast, slow and random moves, 384 runs on 12 fresh machines, both directions, moteus:

| Joint speed when the slip strikes | Stopped | Worst missed, hand off its path, mm |
|---|---:|---:|
| 0 to 1 rad/s | 15 of 131 | 15 |
| 1 to 2 rad/s | 9 of 132 | 14 |
| 2 to 2.8 rad/s | 9 of 29 | 13 |
| 2.8 to 4 rad/s | 25 of 25 | – |
| 4 to 9 rad/s | 67 of 67 | – |

The stops below 2.8 rad/s all came in fast or random moves, where the joint could still speed up. None came in the slow ones.

By hand: the winding check sees a 46° slip only above 2.8 rad/s at the joint, a 90° slip above 1.5 and a 180° slip above 1.0. With the old limit those were 0.8, 0.4 and 0.3. A second sensor after the gears cannot see the slip itself: 46° is 0.04 rad at the motor and 0.0027 rad after the gears, and the card's limit is 0.018 to 0.020. It sees only what the slip does later. At rest, the heavy motor's resistance must rise about 6-fold before the new limit notices, against 2.7-fold before (`hand.py`).

**Does it show up later?** We put the fault in at 0.75 s and kept lifting and lowering for about three seconds, on six heavy joints and two arms, moteus only. Nothing was allowed to act; the checks only took notes.

| Fault, then three seconds of lifting and lowering | Heavy joint: noticed, usual / worst s | Arm shoulder | Arm elbow |
|---|---:|---:|---:|
| Motor angle slips 11° (electrical) | 0/6 | 0/2 | 0/2 |
| Motor angle slips 23° (electrical) | 6/6, 0.00 / 0.85 | 0/2 | 0/2 |
| One current reads zero | 6/6, 0.00 / 0.00 | 2/2, 0.03 / 0.05 | 2/2, 0.00 / 0.00 |
| One current stuck at its last value | 6/6, 0.00 / 0.00 | 2/2, 0.03 / 0.05 | 2/2, 0.01 / 0.01 |
| One current reads half | 6/6, 0.00 / 0.00 | 2/2, 0.16 / 0.16 | 2/2, 0.28 / 0.31 |
| One current reads 3 A off | 0/6 | 0/2 | 0/2 |
| One current reads 6 A off | 6/6, 0.00 / 0.47 | 2/2, 0.06 / 0.12 | 2/2, 0.00 / 0.00 |
| One current reads 12 A off | 6/6, 0.00 / 0.00 | 2/2, 0.00 / 0.00 | 2/2, 0.00 / 0.00 |
| Resistance 1.5 times | 0/6 | 0/2 | 0/2 |
| Resistance 2.5 times | 0/6 | 0/2 | 2/2, 0.44 / 0.60 |
| Resistance 4 times | 6/6, 0.45 / 0.67 | 1/2, 0.24 / 0.24 | 2/2, 0.12 / 0.24 |
| Magnets 10% weaker | 0/6 | 0/2 | 0/2 |
| Magnets 25% weaker | 2/6, 0.54 / 0.72 | 0/2 | 1/2, 0.73 / 0.73 |
| Magnets 50% weaker | 6/6, 0.00 / 0.00 | 1/2, 0.27 / 0.27 | 2/2, 0.27 / 0.34 |
| One motor wire open | 6/6, 0.01 / 0.02 | 2/2, 0.01 / 0.01 | 2/2, 0.00 / 0.00 |

Slips of 11° and 23° on the arm stayed hidden the whole time.

**The two main angle faults over the same three seconds,** on 9 fresh arms, with everything acting:

- **Slip of 46° in the shoulder:** noticed in 1 of 18 runs. The hand went up to 48 mm off, against 15 without a fault.
- **The same in the elbow:** 18 of 18, after 120 to 148 ms.
- **Frozen shoulder angle:** 9 of 9, but only after 120 to 460 ms, with the hand up to 99 mm off. In the reviewer's three arms it took up to 1,040 ms and 85 mm.

## What the old limit caught and the new one does not

The old limit already stops most healthy joints, so its alarms mostly mean nothing. We counted only runs where it stayed quiet on the same joint without a fault: 6 with moteus and 11 with Revision E. "New" is every new check together, on those the old limit caught.

| Fault | moteus: old / new, of 6 | Revision E: old / new, of 11 |
|---|---:|---:|
| Motor angle freezes | 3 / 2 | 9 / 9 |
| Motor angle slips 11° (electrical) | 0 / 0 | 7 / 0 |
| Motor angle slips 23° (electrical) | 1 / 0 | 7 / 0 |
| Motor angle slips 46° (electrical) | 5 / 0 | 10 / 7 |
| Motor angle jumps to and fro by 46° | 5 / 4 | 11 / 11 |
| One current reads zero | 6 / 5 | 9 / 9 |
| One current reads 3 A off | 1 / 0 | 2 / 0 |
| One current reads 6 A off | 2 / 1 | 3 / 3 |
| Resistance 1.5 times | 1 / 0 | 0 / 0 |
| Resistance 2.5 times | 4 / 0 | 9 / 0 |
| Resistance 4 times | 6 / 0 | 11 / 2 |
| Magnets 10% weaker | 0 / 0 | 6 / 0 |
| Magnets 25% weaker | 0 / 0 | 7 / 0 |

**What is lost:** small slips, 2.5 to 4 times the resistance, and magnets a quarter weaker. The arm shows the same: among the quiet runs, the old limit caught 10 slips of 46°, 16 cases of fourfold resistance and 10 of half-strength magnets. The new checks missed 5, 6 and 6 of those.

## On the whole arm

moteus, three simulated arms, twelve runs per fault. The last number is the worst distance off the path, stopped or not. The shoulder moves at 1 to 3 rad/s here, about the speed a 46° slip needs to be seen.

| Fault | Shoulder: stopped, worst ms, hand off path mm | Elbow: the same |
|---|---:|---:|
| Motor angle freezes | 9/12, 19, 23 | 9/12, 17, 42 |
| Motor angle slips 46° (electrical) | 3/12, 14, 31 | 7/12, 168, 97 |
| Motor angle slips 180° (electrical) | 12/12, 3.4, 29 | 12/12, 3.1, 40 |
| One current reads zero | 11/12, 9.0, 29 | 12/12, 37, 36 |
| One current reads half | 9/12, 53, 26 | 7/12, 95, 46 |
| One current reads 12 A off | 12/12, 3.4, 29 | 12/12, 3.4, 40 |
| Resistance 4 times | 3/12, 77, 36 | 12/12, 56, 49 |
| Magnets 50% weaker | 2/12, 273, 122 | 5/12, 155, 133 |
| One motor wire open | 12/12, 34, 21 | 12/12, 142, 41 |
| Drive's program freezes | 12/12, 3.2, 35 | 12/12, 3.2, 48 |

The worst cases came while lowering: half-strength magnets in the elbow, noticed after up to 155 ms, and a 46° slip after 168 ms. One shoulder with half-strength magnets was never stopped, 122 mm off its path.

## Who notices what

- **Only the watchdog and fault wire, or the card, catch a frozen program.** No check inside a frozen drive can run. All 50 runs on the heavy joint, and all 24 on the arm with moteus, were caught this way.
- **Only the card caught a small to-and-fro jump while holding,** in 6 of 30 heavy-joint runs with moteus.
- **On the arm's elbow the maker's own error rules noticed first in 23 runs.** 18 were the speed-error rule. *Corrected:* we had said that nothing else acted in those runs. With that rule out of reach our checks still stopped all 18, at most 10 ms later. The position-error rule is different: with it gone too, its 5 cases were not stopped within half a second. **Keep the position-error rule.**
- **The checks in the drive, alone, caught most current-sensor faults.** The card's own sensor and rules saw few of them.
- **Nobody catches** a slip of 11°, a current 3 A off, or slow wear.
- **Not tested here:** a program that runs but commands the wrong torque. The [current check study](CURRENTCHECK.md) covers that.

## The wider limit for walking

**With all checks acting, the walking limit lost nothing here.** The package says to walk with 0.6 rad of position error instead of 0.22. On 6 fresh heavy joints, all 96 runs ended the same way at the same moment: 24 healthy ones, freezes, and slips of 90° and 180°. moteus alone lost every freeze while lifting or moving sideways: 0 of 12 instead of 12. The joint swings freely here. A foot on the ground was not tested.

## Revision E with the same faults

"Own program" is what each drive notices with none of our additions: for moteus with the package's settings, for Revision E with its committed checks. The last two columns compare the same 20 runs on four machines. **Both drives have the same limits here,** and those were sized for moteus.

| Fault | Revision E's own program | moteus's own program | With our checks and card: moteus / Revision E, of 20 | Hand off its path, moteus / Revision E, mm |
|---|---:|---:|---:|---:|
| Motor angle freezes | 0/20 | 24/30 | 18 / 18 | 49 / 47 |
| Motor angle slips 11° (electrical) | 0/20 | 0/30 | 0 / 0 | 8 / 8 |
| Motor angle slips 23° (electrical) | 0/20 | 0/30 | 12 / 8 | 9 / 8 |
| Motor angle slips 46° (electrical) | 0/20 | 0/30 | 16 / 16 | 17 / 17 |
| Motor angle slips 90° (electrical) | 6/20 | 30/30 | 20 / 20 | 37 / 38 |
| Motor angle slips 180° (electrical) | 20/20 | 30/30 | 20 / 20 | 18 / 11 |
| Motor angle jumps to and fro by 46° | 0/20 | 0/30 | 19 / 20 | 12 / 9 |
| Motor angle jumps to and fro by 180° | 20/20 | 30/30 | 20 / 20 | 20 / 11 |
| One current reads zero | 0/20 | 0/30 | 19 / 20 | 9 / 10 |
| One current stuck at its last value | 0/20 | 0/30 | 18 / 17 | 10 / 9 |
| One current reads half | 0/20 | 0/30 | 15 / 16 | 9 / 8 |
| One current reads 3 A off | 0/20 | 0/30 | 0 / 0 | 6 / 6 |
| One current reads 6 A off | 0/20 | 0/30 | 17 / 18 | 9 / 10 |
| One current reads 12 A off | 0/20 | 0/30 | 20 / 20 | 10 / 10 |
| Resistance 1.5 times | 0/20 | 0/30 | 0 / 0 | 6 / 6 |
| Resistance 2.5 times | 0/20 | 0/30 | 0 / 0 | 6 / 6 |
| Resistance 4 times | 0/20 | 0/30 | 8 / 6 | 7 / 5 |
| Magnets 10% weaker | 0/20 | 0/30 | 0 / 0 | 10 / 9 |
| Magnets 25% weaker | 0/20 | 0/30 | 1 / 0 | 18 / 17 |
| Magnets 50% weaker | 0/20 | 0/30 | 16 / 16 | 23 / 24 |
| One motor wire open | 1/20 | 0/30 | 20 / 20 | 12 / 12 |
| Drive's program freezes | 0/20 | 0/30 | 20 / 20 | 53 / 53 |

**Alone, neither drive is enough.** moteus's own error limits catch a freeze and large slips. Revision E's committed checks catch only large jumps. With our additions and one shared set of limits the two are level: 279 and 275 of 440. On one arm it was 64 and 61 of 80.

### With limits fitted to each drive

**Revision E then catches more, and the reason is mostly its current sensor.** An independent reviewer found that one shared limit hides a difference. We checked it with new runs: limits set on 16 development machines, scored on 8 others.

**Dead time** is the short pause when both switches of a pair are off. Each phase loses some voltage to it, and the winding check must leave room for that.

| Drive in the simulation | Volts a phase loses to dead time | Healthy joints, share of the shared winding limit: middle / worst of 16 | Its own limits: winding, current sum |
|---|---:|---:|---:|
| moteus x1, dead time 875 ns | 0.66 | 51% / 66% | 100% of shared, 6.0 A |
| moteus x1, 412 ns | 0.31 | 30% / 51% | 77% of shared, 6.0 A |
| Revision E, 100 ns | 0.23 | 26% / 55% | 82% of shared, 2.0 A |
| Revision E, 180 ns | 0.41 | 35% / 55% | 82% of shared, 1.9 A |
| Revision E, 400 ns | 0.91 | 70% / 88% | 133% of shared, 2.0 A |

The rule: each drive's worst healthy machine sits at the same share of its limit as the x1's does. None of the healthy runs on the eight scoring machines was stopped, with any of the five.

| Fault, struck at a random moment | x1, 875 ns, shared limits (its own) | x1, 412 ns, own limits | Revision E, 100 ns, shared limits | Revision E, 100 ns, own limits | Revision E, 180 ns, own limits |
|---|---:|---:|---:|---:|---:|
| Motor angle slips 23° | 9/48 | 19/48 | 5/48 | 14/48 | 14/48 |
| Motor angle slips 46° | 23/48 | 27/48 | 23/48 | 23/48 | 25/48 |
| Resistance 2.5 times | 0/48 | 2/48 | 0/48 | 2/48 | 2/48 |
| Resistance 4 times | 9/48 | 23/48 | 8/48 | 20/48 | 20/48 |
| Magnets 25% weaker | 2/48 | 7/48 | 0/48 | 3/48 | 3/48 |
| Magnets 50% weaker | 18/48 | 23/48 | 19/48 | 22/48 | 22/48 |
| One current reads half | 44/48 | 44/48 | 45/48 | 46/48 | 46/48 |
| One current reads 3 A off | 0/48 | 0/48 | 0/48 | 48/48 | 48/48 |
| Motor angle freezes | 42/48 | 42/48 | 41/48 | 41/48 | 42/48 |
| **All** | **147/432** | **187/432** | **141/432** | **219/432** | **222/432** |
| Healthy runs stopped | 0/48 | 0/48 | 0/48 | 0/48 | 0/48 |

- **A current sensor 3 A wrong** is caught by Revision E every time and by moteus never. Its sensors add up to within 0.8 A when healthy, against 2.3 A. This depends on our rule, which leaves moteus's limit at 6 A. A limit near 3 A might see some of these errors, with little room above healthy joints. We did not try it.
- **Leave that fault out, and the x1's dead time decides.** Revision E stops 171 of 384. The x1 stops 147 with 875 ns and 187 with 412 ns. Both orders hold on all eight machines.
- **Nobody knows the x1's dead time.** The maker's heat model holds 0.7 µV·s of loss, "raised from the fitted 0.33" (`fw/moteus_hw.cc:600`). With 0.8 V across the diode, our estimate, that means 875 or 412 ns. **Shortening it is not a setting you can use:** the board already asks for 50 ns, the least its driver chip offers (`fw/drv8323.h:295-304`, `fw/drv8323.cc:339`).
- **Revision E's dead time is not fixed either.** 100 ns is our guess. The project's placeholder for silicon switches is 180 ns. At 400 ns its healthy joints would fill the limit more than the x1's do.
- **The angle calibration sets the worst case on every drive.** The middle Revision E machine fills 26% of the limit, half of the x1's 51%. The worst fills 55%. That machine's angle was calibrated 0.146 electrical radian wrong, three times the usual error. The reviewer's tighter limit, 0.565 of the shared one, would have left it 3% from a false stop.
- **Measuring each board's dead-time loss did not help the x1's worst machine,** and neither did a softer correction in our check. 149 faults were stopped instead of 147.
- **Missed faults left the hand at most 26 mm past the end of its path,** the same on every drive.

These tighter limits were never counted over hours, so their false-stop rate is unknown. We did not repeat this on the arm.

Revision E's newer monitor is not in these runs. It uses extra current sensors and a second angle track, and it is newer than `e77d0b5`. The project reports good results for it; see [what changed](REVENEW.md).

## Bad angle readings

One to nine readings in a row are wrong, then the sensor is right again. Heavy joint, 30 runs on six machines. The wrong torque is the largest difference from the same run without the fault, using the motor's constant torque per amp, so the largest values are overstated.

| Wrong readings in a row | Error at the shaft, rad (electrical) | moteus | Wrong torque at the joint, N·m | Hand moves, mm |
|---:|---:|---|---:|---:|
| 1 | 0.157 (180°) | carries on | 9 | 0.1 |
| 1 | 0.5 (573°) | carries on | 54 | 0.6 |
| 1 | 1.415 (1621°) | **stops itself, 30 of 30** | | |
| 3 | 0.0785 (90°) | carries on | 13 | 0.2 |
| 3 | 0.157 (180°) | carries on | 44 | 0.5 |
| 3 | 0.5 (573°) | **stops itself, 30 of 30** | | |
| 9 | 0.04 (46°) | carries on | 15 | 0.3 |
| 9 | 0.0785 (90°) | carries on | 60 | 1.0 |
| 9 | 0.157 (180°) | carries on | 181 | 2.9 |

- **The maker's speed-error limit decides, not our jump check.** `servo.fault_velocity_error` is 14 turns/s in the package, 15 at this gear. moteus turns one wrong reading into a false speed: 115.5 rad/s for each radian of error. So by hand one reading 0.82 rad wrong stops it, and the simulation agrees. For the elbow motor it is 0.35 rad.
- **If wrong readings can have any value,** about three in four would stop the heavy joint at once.
- **Revision E stops on one reading more than 0.2 rad wrong.** Below that it carries on too: one reading 0.157 rad wrong made up to 58 N·m of wrong torque and moved the hand 0.3 mm.
- **Raising the maker's limit out of reach is possible, but it has a price.** moteus then rides through one reading of any size we tried. The hand moves up to 2.4 mm, and up to 3.6 mm for nine. In 7 of 30 runs with nine bad readings the card stopped the joint anyway. On 6 fresh arms with freezes and large slips, 134 of 144 runs were stopped without the rule and 134 with it. But all 6 slips of 90° in an elbow at rest were caught much later: at worst after 68 ms instead of 3, with the hand 64 mm off instead of 11. **We would not raise it for that reason,** not because our checks fail to follow.
- **The better fix is firmware:** use the last good angle for a few steps when a reading is impossible. Nobody has tested it. It would help both drives.

For comparison, a stop of this kind lets the hand run up to 5.8 mm further than a planned pause. So stopping on one bad reading is not the safer choice, only the simpler one.

## False stops of everything together

400 simulated arms, two working hours each, one set of motors per arm, all checks and the card at once.

| | Result |
|---|---:|
| Arms paused | 3 of 400 |
| Arms that lost torque | 0 of 400 |
| Pauses per branch in 500 hours | 2.5. The true value may be 0.5 to 7.3, 95% range |
| The mark | 0.632 |
| Expected here if pauses counted and the mark were just met | 0.8, with a 4% chance of this many or more |
| Stops from the winding, current and supply checks | 0 |
| Closest any arm came to those limits | 56%, 3.3 A of 6 A, 5.1 V of 8 V |

**So these runs do not settle it.** If the board lets the drive go after a pause, they lean towards missing the mark, but the next point explains why that is weak evidence. If it keeps the drive holding, they say little about the mark.

- **All 3 stops came from noise on the fault wire, and we made up how much noise there is.** Our model guesses one burst an hour on each wire. Most last 1 ms, and about 1 in 800 lasts the 3 ms after which the card pauses. By hand that guess alone gives 3.1 stops in these 2,400 joint-hours, and we counted 3. It means 2.5 stops per branch in 500 hours, four times the mark. Waiting 4 ms gives 0.09. We did not test that. When we made the same bursts shorter, none of the three arms stopped. The guess matters more than the simulation, so the real wire must be measured.
- **We repaired a flaw in our fast model and counted again.** It let a gear untwist in 1 ms, which would need about 300 N·m from a motor that makes 5. The jump check saw that and stopped one of the first 200 arms. The motor now turns no faster than its own inertia allows. The count above is those 200 arms again plus 200 new ones.

**Angle calibration decides the winding check.** Here with 40 sets of motors on each arm, so 16,000 sets that share 400 ways of moving:

| Angle known to, at the shaft, 1 sigma | Winding stops in 32,000 arm-hours | Per branch in 500 hours |
|---|---:|---:|
| 0.14° | 0 | 0 |
| 0.29° | 3 | 0.1 |
| 0.43° | 465 | 10 |
| 0.57° | 3,008 | 63 |
| 0.86° | 12,664 | 264 |

**With the old limit,** 372 of the 400 arms were stopped.

## What to do

- **Keep buying drives, but not because the gaps are equal.** No fault here needs a custom drive. Revision E's one clear gain, seeing a current sensor 3 A wrong, is worth asking of any drive.
- **Measure the x1's dead time** on the first real board. It decides how tight the winding check can be.
- **Every loaded joint still needs the card, the fault wire and a brake.** The drive's own checks cannot cover a frozen program.
- **Move each joint before trusting it.** A short motion above about 3 rad/s would show a 46° slip that is invisible at rest. That is too fast for a start-up test, so a slower test would need its own, tighter limit. Untested.
- **Repeat the motor set-up test regularly** to find slow wear.
- **An open question for the arm:** the card could also watch how far a joint strays from its plan. In GUARD's early trials that rule only added false pauses, so it was left out. Half-strength magnets on the arm are a reason to look again.

## What the review changed

An independent reviewer attacked the first version on 2026-12-22. We checked each point against new runs.

| Objection | What we did |
|---|---|
| The tie between the drives comes from one limit sized for moteus | Accepted. "Same gaps" is withdrawn. The reviewer's lead of 200 against 131 of 360 used a limit chosen on the machines it was scored on. With separate machines it is 219 against 147 of 432, and 171 against 147 of 384 without the 3 A fault |
| Shorten the x1's dead time, or measure its loss on each board | Tried. The setting is already at its shortest. Measuring the loss did not help the worst machine |
| The speed-error rule did not act alone | Accepted. Our checks followed in 18 of 18 |
| So loosening that rule is a candidate cure | Tried on 6 fresh arms, and not adopted. All 6 slips of 90° in a resting elbow moved the hand over 20 mm further |
| Two stops cannot show that the mark is missed, and "up to 15" is wrong | Accepted. Exact range given, flaw repaired, 200 more arms counted |
| 53 mm assumes a 20 ms brake | Accepted. 71 to 106 mm |
| The scores hold for fast moves and half a second only | Accepted. Speed table and long runs added |
| Two differences from the package were not stated | Accepted |
| The walking limit was not covered | Accepted. New section |
| No quick test reran a headline fault | Accepted. Three added |

## Rerun it

```
independent/commercial/bin/light python3 -B -m independent.commercial.studies.guardpack.prepare
independent/commercial/studies/guardpack/run.sh go heavy_con 12      # then arm_con 9, work_con 6, armwork_con 6
independent/commercial/studies/guardpack/run.sh bad bad_con 6
independent/commercial/bin/light python3 -B -m independent.commercial.studies.guardpack.counting run 71 0 200 2      # and the same with 72
independent/commercial/bin/light python3 -B -m independent.commercial.studies.guardpack.counting total
independent/commercial/studies/guardpack/again.sh margins 29      # first; then loose 9, long 12, walk 6, speed 12, brake 5, score 48
independent/commercial/bin/light python3 -B -m independent.commercial.studies.guardpack.tables
independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_guardpack
```

The two counting runs take about 25 minutes of processor time, so split them: `run 71 0 20 2`, `run 71 20 20 2` and so on. The card and check code are GUARD's, unchanged and hash-checked. Our changes to the simulated machine around them are listed line by line in [`prepare.py`](../../../independent/commercial/studies/guardpack/prepare.py). The numbers above are in [`results/`](../../../independent/commercial/studies/guardpack/results).

## What this does not show

- **Any real drive, motor, gear or brake.** Friction, motor spread, noise and brake time are estimates or data-sheet values.
- **A false-stop rate.** With 400 arms, up to 1.9% could be bad and we could have seen this. The noise and bad-reading rates are guesses.
- **Many machines.** Six heavy joints, three arms, and four and one with Revision E in the main tables. Later runs used 3 to 16 more. A fault missed on 1 machine in 20 would probably not appear.
- **Legs and walking.** No joint here hits the ground, also not in the test of the walking limit. FALSESTOP and ROBOTPACK cover healthy motion, not these faults.
- **Faults that grow slowly.** Resistance and magnet strength changed in one step. Two faults at once were not tried.
- **Damaged or missing readings on moteus.** We tested only readings that look valid and are wrong.
- **The three-second runs with Revision E.** We dropped them for lack of time.
