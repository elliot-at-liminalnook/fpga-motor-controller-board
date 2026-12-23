# A simulated arm does the same work on bought drives as on Revision E

**We built one three-joint arm in simulation and drove it three ways: with moteus drives running the maker's own control code, with the Revision E current loop, and with a perfect drive.** On the same four arms, bought and Revision E gave the same reach, carry and collision results within about 1%. Pressing with load cells matched within 0.1 N. Pressing from motor current alone was slightly better on the bought drive.

**When something breaks, both need the same extra parts.** We gave each a separate supervisor, brakes and a voltage clamp. The arm came to rest in all 936 faults on bought drives and all 876 on Revision E. The largest distance off the path was **83 mm on bought drives and 81 mm on Revision E**. The cause was the same for both: a frozen shoulder sensor that the supervisor noticed late. In 51 of the 936 and 44 of the 876 the supervisor never noticed the fault, and the arm came to rest anyway.

**Do not use 83 mm as a safe distance.** Every one of these runs had a brake that always gripped after 20 ms and a gear that never slipped. Our later [stop board](STOPBOARD.md) expects 24 to 32 ms, so expect more travel. We tried no failed brake, gear or coupling here. In a [later study](VIRTUALJOINT.md) 102 of 112 runs with the only holding part broken were not stopped. *Added on 2026-12-23.*

**Two additions, each tested alone, should bring both down to about 29 mm.** One is a supervisor check that compares each motor's angle with its joint's angle. Both drives need it. The other is a firmware guard, tested so far only in emulation, that Revision E does not need, because we gave it a 0.15 ms watch that opens the transistors. Without the guard, a bought drive frozen at full voltage threw the arm 49 mm off its path, against 20 mm for Revision E.

**Such a supervisor stops a healthy arm too often in its simple form.** A later [count](WATCHER.md) ([code](../../../independent/commercial/studies/watcher)) gave 24 false drops per 500 hours (18.6 to 30.5), and 4.5 (2.3 to 7.9) with a calmer rule. A [better design](GUARD.md) took no torque from 1,400 simulated arms. Those arms had older motors. On the ones we now recommend, one of its checks stops healthy arms and needs [a new limit](FALSESTOP.md). It is not yet shown to be good enough. *Added on 2026-12-22.*

This is our simulation. Nothing was measured, and brake, mass and most stiffness values are estimates. Corrected after an independent review, 2026-12-22 04:18 UTC. The first version gave 44 mm and 22 mm as the worst cases. Those came from breaking things at one moment only.

## Terms

- **Off its path:** the largest distance from the hand to the planned curve. Stopping early on the curve counts as zero.
- **Supervisor:** a separate small computer with its own angle sensor on each joint. It also watches the supply voltage, the drives' replies and the host. It can open one drive's transistors, close the brakes and cut the supply.
- **Host:** the computer that plans the motion. It ran at 500 Hz here.
- **Play:** the small free gap between gear teeth.
- **Load cell:** a torque sensor after the gear.
- **Clamp:** a resistor that burns off energy when the supply voltage climbs too high.

## Normal work

Middle value over **the same four arms** for all three drives, worst arm in brackets. Pressing used four different arms from the other rows. Vendor code ran in the moteus column.

| Task | Perfect drive | Bought (moteus) | Revision E |
|---|---:|---:|---:|
| Fast reach, average hand error | 3.0 mm (3.8) | 2.9 mm (3.9) | 2.9 mm (3.8) |
| The same, constant part removed | 0.3 mm (0.3) | 0.3 mm (0.4) | 0.3 mm (0.4) |
| Carry 1 kg, average hand error | 3.3 mm (5.4) | 3.1 mm (5.5) | 3.1 mm (5.6) |
| Press 5–20 N, motor current only | 6.8 N (9.2) | 2.3 N (3.2) | 2.9 N (3.8) |
| Press, with a friction model added | 1.9 N (4.8) | 4.1 N (6.0) | 4.1 N (5.9) |
| Press, with load cells | **0.8 N (1.6)** | **0.7 N (1.7)** | **0.7 N (1.6)** |
| Hit a stiff wall at 1.35 m/s, peak force | 219 N (222) | 213 N (216) | 212 N (215) |

- **Most of the reach error is constant.** Each joint sits a few thousandths of a radian off because of gear play, friction and homing. Only 0.3 mm is error in the movement itself, and that part is the same on every drive too.
- **Calibrate that out before buying better gears, unless the arm must move hard.** Offsets learned from the reach cut the bought arm's carry error from 3.1 to 0.7 mm. In a swing near the current limits they helped little, 2.6 to 2.2 mm. Removing gear play there gave 0.9 mm.
- **Load cells are what improve pressing.** They cut the bought arm's error about three times. Changing the drive did not help.
- **The friction model made pressing worse** on both real controllers. A likely reason is that current ripple already shakes the gears loose. We did not prove this.
- **No drive can soften the first hit.** Load cells noticed it after 9.6 ms, yet the peak fell only from 214 to 212 N over eight arms. A softer hand or a slower approach is the cure.
- **Host speed hardly mattered.** Reach error was 2.8 to 2.9 mm at 250, 500 and 1,000 Hz. At 1,000 Hz the USB adapter missed every cycle in the bus model, so that row uses a PCIe card.

## When something breaks

Largest distance off the path, in mm. The supervised columns cover five bought arms and four Revision E arms. Two of those arms had each fault at 13 or 26 moments across four motions. The "alone" columns cover three arms at one moment in a move and one while still, so their true worst cases may be larger.

| Fault | Bought, as shipped, alone | Bought, safety settings on, alone | Bought + supervisor and brakes | Revision E + the same |
|---|---:|---:|---:|---:|
| Motor angle sensor frozen | 73 | 1,084 | **83** | **81** |
| Frozen at full voltage (harshest we could plant) | 85 | 85 | **49** | 20 |
| Processor frozen, last voltages stay on | 679 | 679 | 19 | 20 |
| Motor angle sensor slipped 26° | 1,149 | 1,102 | 19 | 19 |
| Supply wire to one drive cut | 1,102 | 1,102 | 14 | 14 |
| Communication cable cut (one moment only) | 224 | 41 | 6 | 7 |

- **The moment matters more than the drive.** A frozen shoulder sensor gave 22 mm at the moment we first tested. It gave 83 mm late in a hard downward swing.
- **Safety settings alone are not enough.** They make a drive switch itself off. Without a brake, the arm then falls.
- **As shipped, a slipped sensor is violent.** The hand reached 28 m/s and the unclamped supply 100 V. The model does not break parts, so real hardware would have failed first.
- **With the supervisor and clamp, the highest voltage** was 45 V on bought drives and 48 V on Revision E.

## Two additions that help

| Addition | Fault it answers | Worst without | Worst with |
|---|---|---:|---:|
| Compare motor angle with joint angle, bought | Sensor frozen | 83 mm | 29 mm |
| The same check, Revision E | Sensor frozen | 81 mm | 29 mm |
| Firmware guard, bought, program stuck (0.2 ms) | Frozen at full voltage | 49 mm | 21 mm |
| Firmware guard, bought, processor clock stopped (1.06 ms) | Frozen at full voltage | 49 mm | 22 mm |

- **The angle check is only code in the supervisor.** It needs the drive to report its motor angle, which moteus does. It gave no false stops in 48 healthy runs on 12 unseen bought arms. The closest reading was 40% of its limit.
- **The guard is the repaired patch in [WATCHDOG.md](WATCHDOG.md).** Its first version would have wiped a drive's settings at every save. The repaired one has run only in emulation, never on a board, and here it is only a delay. On the wrist, where the fault is worst, it cut 49 mm to 9 mm, or 17 mm if the clock stops. Revision E gave 9 mm.
- We tested each addition alone, against the fault it answers.

## Faults that hide

- **A shoulder sensor frozen late in a move can go unnoticed on both drives.** The supervisor's shoulder limit of 0.033 rad is about 25 mm at the hand. In 16 of 36 such runs on each drive, the hand swung up to 32 mm off its path and stopped up to 23 mm from its target with no alarm. The angle check caught all 36 on the bought drive.
- **A sensor that freezes while the arm holds still was never noticed.** The angle check cannot see it either until the joint moves.
- **A cut wrist supply** went unnoticed in several runs because the wrist hung on gear friction.

## Which part of the stop does the work

Bought drives, two arms, fault at one moment. Worst distance off the path:

| Transistors open after the supervisor decides | Brakes hold after | Elbow frozen | Elbow, full voltage | Wrist, full voltage |
|---:|---:|---:|---:|---:|
| 2 µs | 20 ms | 7.9 mm | 9.0 mm | 39.6 mm |
| 20 µs | 20 ms | 7.9 mm | 9.0 mm | 39.7 mm |
| 1 ms | 20 ms | 7.8 mm | 9.7 mm | 33.9 mm |
| 5 ms | 20 ms | 7.8 mm | 8.4 mm | 8.3 mm |
| 20 µs | 50 ms | 14.5 mm | 17.0 mm | **69 mm** |
| 20 µs | never | 1,105 mm | 1,100 mm | 1,121 mm |

- **3 ms is how long the supervisor took to notice that a frozen drive had stopped answering**, after two missed replies. The drive reported nothing, so your supervisor needs this check. A drive that still answers but drives wrongly takes a watcher alone 9 to 65 ms to catch ([Protection](../PROTECTION.md)). There, a 3 ms silence limit stopped healthy runs when replies were lost, so that page allows 8 ms. *Corrected on 2026-12-23:* we had written that the drive reports its own fault.
- **After the supervisor has taken 3 ms to notice, 2 µs or 20 µs makes no difference.** Brake speed does.
- **Opening the transistors within 0.2 ms of the freeze does matter** for a full-voltage freeze. This supervisor cannot be that quick.
- **Opening them at 5 ms beat 20 µs on the wrist.** A likely reason is that the stuck voltage first kicks the motor, then holds it. Opening mid-kick lets it coast. We did not prove this.

## False stops and pauses

- **No false stops in 144 healthy runs on 24 unseen arms,** without the angle check. The largest reading was 36% of its limit. With only 24 arms, up to 12% of arms could still have the problem (95% confidence).
- **A host pause of 10 ms does nothing.** At 20 ms, the bought drive was stopped on three of three arms and Revision E on none. That was our setting: the bought drive's time-out was also 20 ms. At 25 ms it carried on too, on all three.
- **From 50 ms the supervisor stopped the bought arm** within 10 mm of its path. It needs a deliberate restart. As shipped, a 100 ms pause let the arm sag 270 mm off its path.

## Mistakes we made and kept as tests

1. **Limits learned from two arms were too tight.** They stopped one of three healthy arms. We now use six arms and three times their largest reading.
2. **Our first load-cell method let the hand slide 9 mm along the wall.** It corrected every joint, not just the push. The supervisor stopped the arm on 3 of 20 pressing runs, which is how we found it. We fixed it and reported on new arms.
3. **Revision E first looked too good and too touchy.** Our code asked it for exactly its largest current, and rounding made it refuse. That looked like it had noticed a frozen sensor. After the fix, it noticed no sooner than the bought drive.
4. **Restarting after a pause whipped the arm** to 2.85 m/s, because the plan resumed behind the moving arm.
5. **We broke things at one moment and called the result a limit.** A reviewer moved the fault by 30 ms and doubled the distance. We now use up to 26 moments across four motions.
6. **We left out the worst rows of our own stop table.** A test now checks that this page quotes the largest supervised result.
7. **Our 20 ms time-out equalled the 20 ms pause,** which made the bought drive look worse than it is.

## What we did not accept from the review

- **"The arm then stays more than 20 mm off its path"** after a hidden sensor fault. The hand swings that far, but it comes to rest anywhere from 0.6 to 23 mm from its target.
- **"Calibrate first, then decide" on gears** is right for normal moves only. In the hard swing, calibration removed little and gear play set the error.

All other objections were right and are fixed above.

## Can the simulation be trusted?

- The arm's equations match the textbook two-link formula to 1 part in 10 billion, and a separately written three-link calculation to 1 part in a million.
- Energy books close to 2 parts in a billion on the 144 healthy runs. Leaving out one force term on purpose is caught.
- Hand calculations agree on joint torque at rest (2%), a free-swinging rod, the first 8 ms after a stop (20%) and the force range of a hit.
- Each joint had its own copy of the maker's code. Running two in turns gave exactly the same result as running one alone.

## What this does not show

- **Two inputs have moved or may move.** The later [parts study](PACKAGE.md) picks 9 battery cells (37.8 V full) and sized the heavy joints at 14:1. No such gear was found for sale, so [the leg starts at 15:1](LEGRATIO.md). We used 36 V and 8:1. How fast a watcher notices each fault was simulated later ([watcher](WATCHER.md)). The [needs study](NEEDS.md) assumes a 28 ms brake where we used 20.
- **Estimates, not data:** masses, brakes (20 ms, 2.2 times the resting load), elbow and wrist stiffness, and how much arms differ. Friction was assumed known within about 15%. The calibration study finished later and we did not rerun with it.
- **The worst cases are the worst we found, not limits.** Two fresh arms had the full set of moments. Other shapes, loads and moments could be worse.
- **The supervisor trusts the host.** It compares the arm with the motion the host just sent. We sent three arms smoothly to a place 0.5 m from the intended one and nothing tripped. Joint limits, workspace limits or a separately checked plan are needed as well.
- **Revision E here is only its pinned current loop** (commit `b4a9646`). The joint stiffness law, its time-out, 100 ns dead time and the 0.15 ms watch around it are ours. Its later features are missing, so it may do better.
- **The supervisor itself never failed,** and neither did a brake, the clamp or a transistor. The arm has no end stops, so fall distances are upper limits for this shape.
- **The firmware guard is a delay in this model.** The patch itself was tested separately, in emulation.
- **The angle check was not tried for false stops on Revision E,** at other host speeds, or together with the guard.
- **The arm moves in one vertical plane,** at 36 V, with 8:1 gears. Small fingers and harmonic gears are not covered.
- Heating was not studied.

## Reproduce

From the repository root, after building the adapters (`independent/commercial/adapters/*/build*`). The first set took about 45 minutes on four threads and the stages added after the review about 50. We ran them separately, never as one clean run. `all` skips stages that already have a result, so move `results/` aside for a fresh run.

```
QTIMEOUT=9000 independent/commercial/bin/heavy python3 -B -m independent.commercial.studies.capstone.study all
independent/commercial/bin/light python3 -B -m independent.commercial.studies.capstone.report
independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_capstone
```

Every number above is in `independent/commercial/studies/capstone/results/`. `summary.json` holds the tables. `pilot_first.json` and `before_fixes.json` hold the failures. `pilot/` is an early short run on other arms and is not quoted.

Gains, limits and thresholds were set on development arms 0–5 and checked on selection arms 0–3. Final numbers use confirmation arms. Arms 0–3 were seen before the Revision E fix and were run again after it. The sweep of moments used confirmation arms 24 and 25, used before only for healthy runs with the angle check. Its moments were fixed before it ran.
