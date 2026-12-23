# A weak wrong voltage: Revision E's newest code stops it, and so can moteus with a small firmware change

**Revision E's advantage here is real, but it does not need custom hardware.** The fault: the drive's program runs on, but the motor gets a weak wrong voltage. We put it on a falling joint, 960 times per drive. Revision E's newest control loop with its fault monitor noticed all 960. So did moteus with a small rule added to its firmware. At 12 to 50% of full voltage, neither let the hand end more than 4 mm further **off its planned path** than a healthy emergency stop does. *(our simulation)* Along the path moteus is worse, see the corrections below.

**Without those additions the hole is as bad as we thought.** With only our current check, a moteus hand ended up to 159 mm off its plan.

**The monitor does not rescue Revision E's early loop.** On a moving joint it still missed many faults, and the worst hand still ended 165 mm off its plan. The newest loop makes the difference, because it works out the motor's angle partly from the voltage.

**One kind of this fault beats both.** If the program itself works out the wrong voltage and believes it, the monitor and our voltage rule missed about half. A second moteus rule caught 197 of 240, but often late.

**Neither is ready.** The moteus patch has never run on a real drive. Revision E's committed FPGA logic drops a permission signal at the first alarm, but the circuit that must act on it is not built. We let the alarm open the power stage.

## Corrected after an independent review

Added 18:11 UTC. The reviewer reran the study with other machines and got the same ranking. These corrections come from their runs. Follow-up runs were stopped before they finished, so **no stored test covers this list**, and the samples are small.

- **Extra travel along the path is larger on moteus.** While lowering, a weak fault can hide for a while. At the worst share the reviewer found (15% reversed, 15:1), moteus took 24 ms to notice and the joint went 86 mm further along its path. Revision E's worst was 8 mm. On our own grid it was 26 against 6 mm. So the last column of the first table counts only distance off the path.
- **Hot motors stop healthy machines on both.** With copper resistance 20% above its set value (about 51 °C warmer), moteus stopped 0 of 20 and Revision E's newest loop with monitor 7. With 40%, 8 and 18. Our healthy runs below all start cold.
- **"0 of 240" covers about 0.13 hours of work.** It only shows fewer than about 23 false stops an hour.
- **960 of 960 is for one kind of fault,** a set voltage that replaces the program's own. If the output is half of what the program asks for, moteus took up to 71 ms and ended 56 mm off its plan beyond a healthy stop. Revision E missed 3 of 18 and ended 60 mm off. Revision E also missed one weak fault on the reviewer's new machines, at 7% while lifting.
- **Second sensors do something firmware cannot.** With one current sensor stuck, Revision E's monitor stopped 18 of 18 almost at once. The moteus rules never fired, and 7 of 18 runs were never stopped.
- **The hiding place moves with speed.** The hand calculation below holds only at rest. On a fast joint the best-hidden share can be 12 to 50%.
- **Revision E's monitor tolerates more noise than we said.** It is quiet enough below about 2 converter steps of noise, and not above. Our 9.4-step level is outside its design range.
- **Both results rely on the outside supervisor, brake and fault wire.** Without the wire, and with an output stage that ignores the program's own stop, the hand ended 52 mm further on moteus and 12 mm on Revision E.

The reviewer's scripts are in `studies/weakout/review`.

Written 2026-12-22 16:07 UTC. Nothing was bought, powered or measured. The patch is a proposal, not an owner decision.

## Terms

- **Share:** how strong the wrong voltage is. 100% is all a 42 V supply can give, 23.0 V. **Forward** pushes with the torque that holds the load, **reversed** against it.
- **Healthy stop:** the same drive on the same machine is told to stop at that moment, with no fault.
- **Past the plan:** how far the hand ends from its planned path.
- **Extra:** past the plan, minus the same for a healthy stop.
- **Brake time:** 32 ms in every table, the slow end of [Stop board](STOPBOARD.md)'s 24 to 32 ms. [Current check](CURRENTCHECK.md) used 20 ms, so its distances are not comparable.

## On the heavy joint

60 machines, half with an 8:1 gear and half with 15:1. Each does one motion: lowering, holding or lifting. Each gets all 16 faults: 5 to 100%, forward and reversed.

| Drive | Noticed by the drive, of 960 | Worst past the plan, 12–50% | Worst extra | Machines with over 10 mm extra |
|---|---:|---:|---:|---:|
| moteus, current check at 2 times | 539 | 159 mm | 119 mm | 59 of 60 |
| moteus, check and "asked" rule | 806 | 130 mm | 119 mm | 44 of 60 |
| **moteus, check and voltage rule** | **960** | **59 mm** | **4 mm** | **0 of 60** |
| moteus, check and an outside watcher with sensors | 959 | 66 mm | 66 mm | 14 of 60 |
| Revision E, early loop | 624 | 165 mm | 121 mm | 50 of 60 |
| Revision E, early loop and monitor | 753 | 165 mm | 121 mm | 31 of 60 |
| **Revision E, newest loop and monitor** | **960** | **59 mm** | **3 mm** | **0 of 60** |

A healthy stop alone ends up to 57 mm past the plan. That is most of the 59 mm. The outside supervisor ended most runs that the drive missed, but late.

**Revision E is still quicker at its worst.** It noticed every fault within 1.0 ms. The moteus voltage rule needed more than 2 ms in 10 of 960 runs, and 28 ms once, at 5% reversed while lowering. In that run the joint turned 102 mm further than in a healthy stop, measured at the hand, though mostly along its path. Revision E's worst was 7 mm.

**With a 24 ms brake the order is the same.** On 12 machines at 8:1, the worst past the plan was 110 mm with the check, 33 mm with both moteus rules, and 115 mm with Revision E's early loop and monitor. We did not run the newest loop there.

**On the arm,** 18 machines got 10 faults each. moteus with both rules noticed 180 of 180, with at most 1 mm extra. Revision E's newest loop and monitor noticed 170 of 170, with at most 5 mm. It stopped the 18th machine before any fault, a false stop.

## The two moteus rules

Both are in one patch, `studies/weakout/patches/0006-asked-and-voltage.patch`. It needs no new part. It builds for the real chip and adds 1,624 bytes of program and 16 bytes of fast memory. Both rules are off until you set `ext_asked.error_V` and `ext_asked.error_A`. In the simulation the maker's firmware code ran with these rules, compiled for an ordinary computer.

**Do not put it on top of `motor-and-check.patch`.** *Added on 2026-12-23.* It adds a group of settings. That file already holds the 16 groups the maker's library allows, and a 17th stops the board at start-up, before the bus works ([patch review](PATCHREVIEW.md), hazard 7). By count it fits on `first-and-check.patch`, but nobody has built or started that pair. The patch has not had the safety review either.

- **Voltage rule.** The voltage the program believes it puts out must explain the current and its change. Limit on x1: 1.7 V plus 5% of the magnet's voltage, smoothed over 0.3 ms.
- **"Asked" rule.** The maker's current loop is run a second time on a motor model. The measured current must stay within 50 A of it. The limit is wide because fast healthy steps need it: 12 steps in a row, 0.8 ms.

They read the measured current (`status_.d_A`, `q_A`), the current asked for after every limit (`control_.i_d_A`, `i_q_A`) and after the loop's slope limit (`pid_d.desired`, `pid_q.desired`), the voltage put out (`control_.d_V`, `q_V`), the supply (`bus_V`, `filt_bus_V`), the speed, and the motor settings. Low supply, a saturated output, the loop's bandwidth and field weakening are part of the model.

## Which program faults also fool the check

| What goes wrong | Voltage rule | "Asked" rule | Revision E's monitor |
|---|---|---|---|
| Right voltage worked out, wrong one reaches the motor | sees it | sees strong ones | sees it, with the newest loop |
| Wrong voltage worked out and believed | **blind** | sees many, some late | **blind** |
| Wrong current or angle reading | blind | blind | has second sensors for this; not tested here |
| Wrong torque asked for | blind | blind | blind |
| The fast program stops | does not run | does not run | not tested here; the watchdog's job |

The first two rows were run. The others follow from what each rule reads. In the second row, at 12 and 30%, the drives noticed this many of 240: voltage rule 103, newest loop with monitor 118, "asked" rule 197. The rest are the drives' own current limits at work. The worst hand ended 161, 165 and 103 mm past the plan.

## The smallest fault each can see, by hand

At rest, 8:1, level: holding takes 27 A, so 27 A × 0.044 Ω = 1.19 V, or 5% of full voltage. A rule sees the difference between the wrong voltage and the one already there.

| Rule | Limit | As a share, no load |
|---|---:|---:|
| Revision E's RATES rule: 1,408 counts in 0.8 ms | 1.29 V | 5.6% |
| Voltage rule | 1.7 V | 7.4% |
| "Asked" rule: 50 A × 0.044 Ω | 2.2 V | 9.6% |
| Revision E's early loop: 100 A | 4.4 V | 19% |
| Current check at 2 times: 120 A | 5.3 V | 23% |

**So a weak forward fault hides best, because it is nearly the right voltage.** By hand the best hiding place for moteus is 5.5 to 8.5%. The upper end counts dead time, the short pause when both transistors of a pair are off. In the simulation it was 8%. The voltage rule still noticed it after 2.3 ms, because the current drifts and the program's own voltage moves away.

## Healthy work

Limits were chosen on 40 development machines, frozen, and scored once on fresh ones: hard current steps, half supply, supply jumps, high speed, the voltage limit and field weakening, with three levels of reading noise from [Showdown](SHOWDOWN.md).

| Heavy joint, machines stopped | Bench, no field weakening | Fast moves |
|---|---:|---:|
| moteus, check and both rules | 0 of 240 | 0 of 240 |
| Outside watcher with sensors | not run | 0 of 240 |
| Revision E, early loop and monitor, lowest noise | 0 of 74 | 0 of 80 |
| Revision E, newest loop and monitor, lowest noise | 7 of 74 | 10 of 80 |
| Either Revision E loop with monitor, higher noise | 166 of 166 | 160 of 160 |

0 of 240 means below 1.2% with 95% confidence.

- **Do not use the current check at 2 times with field weakening.** It stopped 90 of 240 healthy machines there. The new rules added none.
- **On small motors near top speed, no moteus setting we tried works.** Every one of 60 n1 and 60 c1 machines was stopped at the voltage limit or in field weakening, already with the check alone. On n1 the new rules made it worse: at high speed 45 of 60 stopped instead of 37. [Current check](CURRENTCHECK.md) has the same warning for the check.
- **Revision E's monitor expects very quiet current readings.** Its RETURN rule wants the three phase currents to add up to less than 0.29 A. Our two higher noise levels break that at once. With that rule and CURRENT off, the newest loop was still stopped on 45 of 240 bench machines and 32 of 240 in moves.
- **The newest loop's other false stops may be ours.** All 7 on the bench went away with exact motor values, but only 1 of 10 in moves. We fitted their loop to this motor. Their own fit could do better.

## An outside watcher with its own sensors

It hears the same commands, has its own current and shaft sensors, and works out the right current itself, 4,000 times a second. It stops at 12 A of error for 1 ms.

**It covers what no rule inside the drive can:** a wrong voltage the program believes, a wrong torque and a dead program. That follows from its design. We ran only the first table's faults. It is slower at weak faults: 41 of 960 took more than 2 ms, and one was never noticed. It needs extra parts at every joint, which a firmware rule does not.

## What we changed to put the monitor on a joint

Their reporting code and rules ran unchanged, from commit `af219cc`. The newest loop is also their code. The early loop is the one from Current check.

- **Its alarm opens the power stage at once.** Their file says it must only observe and report. This favours Revision E.
- **No delay on the link between the two chips,** and no scale or zero error in the drive's own current sensors, as on their bench. Both favour Revision E.
- **The angle.** The newest loop reports its own estimate. The early loop has only the magnet sensor, so the angle rules compare two healthy sensors. The rule that remains, RATES, waits until the sensor stands still.
- **For the early loop we worked out the motion number** that RATES needs, with their arithmetic.
- **The second current and shaft sensors are our copy** of the ones in their simulation.

The full list is in `studies/weakout/README.md`.

## What it means for custom hardware

**This fault should not decide for or against Revision E.** [Shake](SHAKE.md) gives Revision E 79% of draws if it alone had no fault travel. For the main kind of this fault, that is nearly true of its newest loop with the monitor. But a bought moteus gets nearly the same from firmware. With both credited and free design time, bought drives win 53% and Revision E 28%. If only Revision E's fix works, it wins 53% ([Shake](SHAKE.md)).

**Next step:** run the patch in the emulator, then on one unloaded motor. For the fault that the program believes, look at the outside watcher.

## What this does not show

- **No hardware.** Every number is simulated, with our motor and gear models.
- **x1 at 20 kHz.** Every x1 run used the delivered 15 kHz. Our [parts list](PACKAGE.md) sets 20 kHz, where a limit counted in control steps lasts a quarter less time.
- **How often this fault happens,** or which of the two kinds is more common.
- **The patch on the real chip.** We compiled it for the chip but did not run it, even in the emulator. Its time per control step is unknown.
- **The monitor's own chip, wiring and link,** or a fault in them.
- **Independent runs.** The 960 come from 60 machines with one motion each. Faults on one machine are related.
- **Faults together with high reading noise.** All fault runs used the lowest noise. At higher noise the monitor would already have stopped the healthy drive.
- **A better limit for either side.** The moteus limits are ours, the monitor's are theirs, as committed.
