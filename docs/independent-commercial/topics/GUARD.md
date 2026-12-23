# In simulation an add-on watcher can leave a healthy arm alone, but it misses the 50 mm target for some faults

**The two best add-ons took no torque from any of 1,400 fresh simulated arms, and rarely paused one.** They are "checks in the drive" (b) and "everything together" (f). So fewer than 1 arm in 470 should be one they fail on, if our assumed spread of motors is right. That does not reach the fault tree's mark, because we do not know how often such an arm would fail.

**Two of these limits do not suit the motors we now recommend.** *Added on 2026-12-22.* This arm has motors with 7 pole pairs (pairs of magnets) and 8:1 gears. Our [package](PACKAGE.md) has 20 or 21 pole pairs and gears near 14:1. There the winding limit of 150 electrical rad/s would halt almost every healthy arm, and a current-sum limit set as a share of peak is too tight on the smaller drive. [FALSESTOP](FALSESTOP.md) gives limits that fit: 1.5 V plus a tenth of the speed, and 6 A. **The false-stop counts and fault distances on this page hold for the older arm only.** The fault tests have now been [run again with the new limits and motors](GUARDPACK.md).

**No arrangement keeps every fault within 50 mm.** With f, a frozen or stuck drive while lowering costs about 100 mm on the heavy joint. A cut supply wire on the arm costs 328 mm. These are distances from where the hand was, on this page's 8:1 joint with a 20 ms brake. *Added on 2026-12-22:* on the motors and 15:1 gears we now recommend, a frozen program leaves the hand up to 53 mm past the end of its path with a 20 ms brake, and 71 to 106 mm with the 24 to 32 ms the [stop board](STOPBOARD.md) expects ([GUARDPACK](GUARDPACK.md)).

**These tests no longer favor custom hardware.** Two mistakes of ours had made Revision E look better in some faults and worse in another. With both repaired, it and moteus stop within 20 mm of each other in every fault on the heavy joint. We did not run Revision E on the arm.

Written 2026-12-22 09:33 UTC. Everything here is **our simulation**, except where marked **estimate**. Fault rows run the maker's moteus control code, or this project's Revision E loop. Hours are counted on a simpler model of the same arm. Nothing was measured. Pushes, friction, lost messages, brakes and part spread are estimates.

**This page was corrected after an outside review on 2026-12-22.** The first version said we were 95% confident of fewer than 0.60 false stops per 500 hours. That was wrong. [What changed](#what-the-review-changed) lists every correction.

## Terms

- **Card:** a small separate computer with its own angle sensor on each joint. It can close the brakes and reset a drive.
- **Removal:** a false stop that takes torque from a healthy joint.
- **Pause:** a false stop where the brakes close and the drive keeps holding.
- **Fault wire:** a wire from the drive that drops when the drive has a fault, stops running or loses its cable.
- **Shorted windings:** the drive ties the motor's wires together. A turning motor then brakes itself.
- **Electrical rad/s (el. rad/s):** motor speed times its number of magnet pole pairs. We state winding voltage this way, because voltage divided by magnet strength is a speed.
- **Upper limit:** we are 95% confident the true value is below it, if the model is right.

## The idea

**Ask whether the drive did as it was told, not whether the joint is where it should be.** A push moves a healthy joint away from its command. It does not change what the drive does. In the maker's code, a 30 N push raised the elbow's position error from 0.001 to 0.150 rad. The gap between ordered and delivered torque stayed at 0.2 N·m, against a limit of 4 (`results/healthy_moteus_dev0.txt`).

- **a. The first watcher, mistakes fixed.**
- **b. Checks in the drive.** Our added code looks for an angle that jumps, a winding voltage that does not fit the speed, three currents that do not add up to zero, and a supply 8 V above the battery. The card acts on the fault wire, a silent drive or a cut cable.
- **c. A second angle sensor after the gears**, compared with the motor's.
- **d. Graded card.** Hold first, then brake. It removes torque once the brake has gripped, or at once if a proven fault makes the joint speed up.
- **f. b, c and d together.** If only the two angles disagree, it blames neither and pauses.
- **e. f on Revision E**, with its fault wire connected.

The checks in b, e and f are our code. They are not in anything you can buy. moteus would need changed firmware and a pin for the wire. We did not run them inside its firmware.

## False stops on a healthy arm

Each machine is a new three-joint arm, watched for one hour. Pushes arrive 20 times an hour.

**All arrangements, 300 fresh machines.** Pauses show the count per 500 hours and its upper limit.

| | Removals | Share of machines that remove torque, upper limit | Removals per 500 h | Pauses per 500 h | Load falls if every brake were dead, per 500 h |
|---|---:|---:|---:|---:|---:|
| Watcher as first tested | 10 on 10 | 1 in 18 | 17 | 447 (531) | 395 |
| a. Watcher, mistakes fixed | 0 on 0 | 1 in 100 | 0.0 | 463 (549) | 102 |
| b. Checks in the drive, card on wires | 0 on 0 | 1 in 100 | 0.0 | 1.7 (7.9) | 0.0 |
| c. Output angle sensor only | 0 on 0 | 1 in 100 | 0.0 | 37 (52) | 0.0 |
| d. Graded card, every rule | 0 on 0 | 1 in 100 | 0.0 | 470 (560) | 0.0 |
| f. b, c and d combined | 0 on 0 | 1 in 100 | 0.0 | 3.3 (10) | 0.0 |

**b and f on 1,400 fresh machines**, those 300 included:

| | Removals | Share of machines, upper limit | Removals per 500 h | Pauses per 500 h | Load falls if every brake were dead, per 500 h |
|---|---:|---:|---:|---:|---:|
| b. Checks in the drive, card on wires | 0 on 0 | 1 in 470 | 0.0 | 0.7 (2.2) | 0.0 |
| f. b, c and d combined | 0 on 0 | 1 in 470 | 0.0 | 3.9 (6.5) | 0.0 |

**What 1,400 clean machines prove is a share of machines, not a rate.** Our first count showed why: 10 removals came from 3 of 320 machines, and one badly matched motor caused 8. So the limit on the rate depends on how often a bad machine fails:

| A bad machine removes torque | Rate could still be, per 500 arm-hours |
|---|---:|
| once an hour | 1.1 |
| 3.3 times an hour, as in the first count | 3.5 |
| 8 times an hour, as the worst one did | 8.6 |

The mark from the fault tree is 0.632 per *supply branch*. A branch has four joints here and our arm has three. So multiply by 1.33 if every watched joint can cause a stop, or by 0.89 if only loaded joints can. **b and f do not meet the mark on this evidence.** Nor do they fail it.

**One heavy joint, 200 machines:** no arrangement removed torque. That limits bad joints to 1 in 67. Pauses per 500 hours were 55 for a, 42 for c, 55 for d, 0 for b and 0 for f.

### What was counted, and what was not

| Check | In the hours above? | Other evidence |
|---|---|---|
| Angle jump, at 15,000 times a second | Yes | |
| Winding voltage | Yes, from a formula for motor mismatch | Table below |
| Three currents add to zero | **No** | Table below |
| Supply 8 V above battery | **No** | Depends on the supply, see below |
| Glitches of the motor's own sensor | **No** | By hand: our jump check takes 10 bad readings, 0.67 ms. The maker's speed-error rule, if switched on, can act on one ([GUARDPACK](GUARDPACK.md#bad-angle-readings)) |

**How near the healthy maker's code comes to each limit.** 30 other arms, f switched on, full payload, all three motions:

| Condition | Runs | Stops | Winding voltage, highest share of its limit | Current sum, share | Fastest joint, rad/s |
|---|---:|---:|---:|---:|---:|
| calm | 90 | 0 | 56% | 15% | 8 |
| push 40 N | 90 | 0 | 56% | 17% | 8 |
| push 110 N | 90 | 0 | 57% | 15% | 11 |
| 1 in 100 lost | 90 | 0 | 56% | 17% | 8 |
| hot motor | 90 | 0 | 56% | 15% | 8 |

Nothing stopped. "Hot motor" means copper with 1.4 times the resistance measured at set-up, about 100 °C warmer. These runs last 0.9 s each, so they show margins and not rates.

**The margin is not large.** In the 1,400 counted hours, the closest healthy motor reached 91% of its winding-voltage limit. The middle motor reached 30%.

### Harsher conditions

50 arm machines each, the same ones in every row, removals / pauses in 50 hours. Read large differences only.

| | a | b | f |
|---|---:|---:|---:|
| Pushes twice as hard | 2 / 94 | 0 / 0 | 0 / 8 |
| 1 message in 100 lost | 0 / 174 | 0 / 0 | 0 / 1 |
| 3 messages in 100 lost | 27 / 3341 | 0 / 0 | 1 / 0 |
| 1 message in 10 lost | 5945 / 25535 | 0 / 1 | 57 / 1 |
| Bus blocked 20 ms at a time | 10 / 52 | 0 / 5 | 0 / 5 |
| Friction starts 3 times nominal, not 1.5 | 0 / 431 | 0 / 0 | 0 / 0 |
| Brake takes 40 ms | 0 / 37 | 0 / 0 | 0 / 0 |
| Fault wire opens for 5 ms, once an hour | 0 / 37 | 0 / 88 | 0 / 88 |
| Fault wire opens for 20 ms, once an hour | 0 / 37 | 0 / 116 | 0 / 116 |
| Winding resistance up to 60% too high | 0 / 37 | 0 / 0 | 0 / 0 |
| Winding resistance up to 100% too high | 0 / 37 | 2332 / 0 | 2332 / 0 |

- **f needs a clean bus.** At 3 messages lost in 100 it took torque once in 50 hours, and at 1 in 10 it did so 57 times on 34 of 50 arms. At 1 in 100 it did not, which limits the rate only to 30 per 500 hours. Our normal case, 1 in 10,000, is a guess. Measure your bus.
- **b does not depend on messages in this way.**
- **A winding far off its set-up value defeats both.** With up to 100% error, b and f took torque 2,332 times, all on 13 of 50 arms. Failures come in clusters.
- **A bad contact in the fault wire costs pauses**, not torque.

## The supply check needs the right supply

**On a robot whose supply refuses returned current, this check would short every healthy drive at once.** In the [engine study](ENGINE.md), six arm joints brake together on one 33.6 V supply. With factory settings all 24 drives pass 41.6 V, which is battery + 8 V.

- **Use a resistor on the common supply** that switches in below the check. 0.5 Ω from 36 V kept every drive under 40.1 V there.
- **Do not lower the drive's own voltage setting to 40 V if you rely on this check.** The falling load then feeds the drive at a voltage under the limit. On the heavy joint a cut supply wire was noticed after 161 ms instead of 22 (three development machines).

The fault runs here assume a resistor from battery + 5 V, and `servo.max_voltage` at battery + 10 V. ENGINE has the shared voltage list. [PACKAGE](PACKAGE.md#why-478-v) now uses the same setting, 47.8 V on nine cells.

## Time to notice

Heavy joint, three fresh machines, 18 runs per box. Worst case in ms. "Missed" means nothing fired in half a second.

| Fault | a | b | c | d | f | e |
|---|---:|---:|---:|---:|---:|---:|
| Motor angle sensor slips | 8.3 | 3.5 | 8.3 | 8.3 | 3.5 | 2.9 |
| Motor angle sensor freezes | 14 (3/18 missed) | 18 (3/18 missed) | 13 (3/18 missed) | 13 (3/18 missed) | 11 (3/18 missed) | 12 (3/18 missed) |
| Processor freezes | 14 | 3.3 | 14 | 14 | 3.3 | 3.1 |
| Stuck at full voltage, lifting | 14 | 3.3 | 14 | 14 | 3.3 | 3.1 |
| Stuck at full voltage, lowering | 14 | 3.3 | 14 | 14 | 3.3 | 3.1 |
| Program runs, wrong torque | never (18/18 missed) | never (18/18 missed) | never (18/18 missed) | 12 | 12 | 8.3 |
| One current reading dead | never (18/18 missed) | 12 | never (18/18 missed) | 256 (9/18 missed) | 12 | 6.8 |
| Drive supply wire cut | 170 | 17 | 170 | 170 | 17 | 14 |
| Bus cable cut | 16 | 2.9 | 16 | 16 | 2.9 | 2.9 |
| Host stops | 252 | never (18/18 missed) | never (18/18 missed) | 252 | 102 | 102 |
| Card's own sensor slips | 2.9 | never (18/18 missed) | 9.8 | 2.9 | 2.9 | 2.9 |
| Card's own sensor freezes | 3.8 (3/18 missed) | never (18/18 missed) | 16 (3/18 missed) | 3.5 (3/18 missed) | 16 (3/18 missed) | 16 (3/18 missed) |
| Fault wire breaks, drive healthy | never (18/18 missed) | 2.9 | never (18/18 missed) | never (18/18 missed) | 2.9 | 2.9 |

- **A sensor that freezes while the joint stands still** is missed by every arrangement here. Nothing disagrees until the joint moves. On the motors we now recommend it usually goes unnoticed too: 2 of 6 were noticed, late ([GUARDPACK](GUARDPACK.md)).
- **A running program that adds wrong torque** is invisible to a, b and c. d, e and f catch it only if the drive reports its torque honestly.
- **b cannot tell that the host or the card's own sensor has failed.**

## Extra travel

Hand travel beyond a planned pause at the same moment, worst case, in mm: **holding / lifting / lowering**. [NEEDS](NEEDS.md) allows 50 mm with this load. The brake grips after 20 ms.

**0.0 means "no further than a planned pause".** It does not mean the hand stopped in the same place. In f's lifting rows that show 0.0, it stopped up to 46 mm away from the planned place, on the near side. In d, up to 88 mm. For a fault that was missed, the figure is the distance off the planned path.

**Most of the large figures run along the planned path.** *Added on 2026-12-22:* measured from the path itself, f leaves the hand at most 43 mm away on the heavy joint and 25 mm on the arm, over every fault here (`off_path_mm` in the stored runs). The frozen drive's 104 mm becomes 40, and the arm's cut supply wire 15 instead of 328. Which figure matters depends on what stands in the way. Never add this table to the distance of a healthy stop: the two start from different places.

| Heavy joint | a | b | c | d | f | e |
|---|---:|---:|---:|---:|---:|---:|
| Motor angle sensor slips | 21 / 0.0 / 116 | 9.7 / 0.0 / 7.7 | 21 / 0.0 / 116 | 33 / 0.8 / 139 | 9.7 / 0.0 / 7.7 | 9.0 / 0.0 / 5.9 |
| Motor angle sensor freezes | 1.1 / 0.0 / 110 | 1.1 / 0.0 / 13 | 1.1 / 0.0 / 110 | 1.1 / 0.0 / 91 | 1.1 / 0.0 / 13 | 1.2 / 0.0 / 19 |
| Processor freezes | 0.3 / 0.0 / 41 | 15 / 0.0 / 104 | 0.3 / 0.0 / 33 | 0.3 / 0.0 / 33 | 15 / 0.0 / 104 | 15 / 0.0 / 101 |
| Stuck at full voltage, lifting | 35 / 0.0 / 0.0 | 16 / 0.0 / 98 | 22 / 0.0 / 0.0 | 22 / 0.0 / 0.0 | 16 / 0.0 / 98 | 14 / 0.0 / 97 |
| Stuck at full voltage, lowering | 90 / 54 / 87 | 18 / 0.0 / 108 | 21 / 0.0 / 0.0 | 21 / 0.0 / 0.0 | 18 / 0.0 / 108 | 15 / 0.0 / 104 |
| Program runs, wrong torque | 21 / 0.0 / 22 | 21 / 0.0 / 22 | 21 / 0.0 / 22 | 16 / 0.0 / 97 | 16 / 0.0 / 97 | 19 / 0.0 / 82 |
| One current reading dead | 2.4 / 3.7 / 0.0 | 9.0 / 0.0 / 19 | 2.4 / 3.7 / 0.0 | 2.4 / 247 / 290 | 9.0 / 0.0 / 19 | 9.0 / 0.0 / 8.4 |
| Drive supply wire cut | 31 / 16 / 365 | 16 / 8.2 / 45 | 31 / 16 / 365 | 31 / 16 / 365 | 16 / 8.2 / 45 | 9.4 / 0.0 / 27 |
| Bus cable cut | 4.0 / 15 / 54 | 1.5 / 3.5 / 23 | 3.9 / 12 / 33 | 3.9 / 12 / 33 | 1.5 / 3.5 / 23 | 0.3 / 4.6 / 19 |
| Host stops | 17 / 15 / 54 | 18 / 0.0 / 6.7 | 18 / 0.0 / 6.7 | 17 / 15 / 54 | 17 / 15 / 54 | 0.1 / 14 / 48 |
| Card's own sensor slips | 12 / 0.0 / 94 | 1.2 / 0.0 / 2.0 | 12 / 4.8 / 111 | 0.3 / 4.6 / 10 | 0.0 / 5.4 / 5.4 | 0.0 / 5.0 / 6.4 |
| Card's own sensor freezes | 1.2 / 0.0 / 94 | 1.2 / 0.0 / 2.0 | 1.2 / 7.5 / 115 | 1.2 / 4.6 / 10 | 1.2 / 22 / 30 | 1.5 / 24 / 30 |
| Fault wire breaks, drive healthy | 1.2 / 0.0 / 2.0 | 0.0 / 7.2 / 5.4 | 1.2 / 0.0 / 2.0 | 1.2 / 0.0 / 2.0 | 0.0 / 5.4 / 5.4 | 0.0 / 5.0 / 6.4 |

**Lowering is the hard case, and no arrangement stays inside 50 mm for every fault.** When the drive's processor freezes, a watchdog turns the motor off within 0.2 ms. The load then falls freely until the brake grips. A frozen moteus without the watchdog brakes itself, so d does better there. It pays with heat: [WATCHDOG](WATCHDOG.md) and [PROTECTION](../PROTECTION.md) discuss that.

**Revision E and moteus are close here** (e against f): 18 mm apart at most, usually in Revision E's favor. The earlier gaps came from a setting and from our wrapper. With the factory's 50 turns/s² for `servo.default_accel_limit`, a stopped host while lifting costs 122 mm. With 2,000 it costs 18 mm (two development machines, `results/accel.json`).

**Two things would help most:** a brake faster than 20 ms, or a watchdog circuit that shorts the windings instead of opening them. We tested neither.

Arm, one fresh machine, 8 runs per box (4 for the host):

| Fault | d, worst notice ms | d, travel mm | f, worst notice ms | f, travel mm |
|---|---:|---:|---:|---:|
| Motor angle sensor slips | 8.2 | 4.4 / 28 / 70 | 3.2 | 4.2 / 1.7 / 17 |
| Motor angle sensor freezes | 17 (2/8 missed) | 3.8 / 16 / 67 | 17 (2/8 missed) | 3.8 / 16 / 66 |
| Processor freezes | 14 | 0.0 / 18 / 39 | 3.2 | 4.9 / 1.0 / 44 |
| Stuck at full voltage, lifting | 11 | 13 / 29 / 14 | 3.2 | 7.6 / 1.1 / 44 |
| Stuck at full voltage, lowering | 8.2 | 11 / 7.4 / 63 | 3.2 | 6.0 / 0.2 / 47 |
| Program runs, wrong torque | 13 | 9.2 / 15 / 53 | 13 | 9.2 / 15 / 53 |
| One current reading dead | 328 (1/8 missed) | 12 / 138 / 346 | 58 (1/8 missed) | 3.7 / 1.7 / 150 |
| Drive supply wire cut | 158 | 10 / 58 / 358 | 146 | 4.8 / 39 / 328 |
| Bus cable cut | 15 | 2.5 / 8.6 / 36 | 3.0 | 1.2 / 1.4 / 20 |
| Host stops | 249 | 21 / 17 / 54 | 101 | 21 / 17 / 57 |
| Card's own sensor slips | 3.0 | 0.1 / 3.8 / 6.5 | 3.0 | 0.0 / 3.9 / 2.5 |
| Card's own sensor freezes | 33 (2/8 missed) | 3.9 / 51 / 36 | 33 (2/8 missed) | 3.9 / 51 / 32 |
| Fault wire breaks, drive healthy | never (4/4 missed) | 3.9 / 4.8 / 4.3 | 3.0 | 0.0 / 3.9 / 2.5 |

**On the arm, f still has two bad faults:** a cut supply wire while lowering (328 mm) and a dead current reading (150 mm). The falling arm feeds the drive so gently that the voltage check, set 8 V above the battery, fires late.

## Is 0.632 the right mark?

**Only as a rough guide.** We reran the [fault tree](FAULTTREE.md) unchanged (**estimate**). It gives 0.632 per 500 hours with a reset lead and 0.221 with a supply-cut card. By hand: watching saves 0.0063 harms per branch, and a brake fails 1 time in 100, so 0.0063 / 0.01 = 0.63.

- **It is mostly a guess about brakes.** If 1 brake in 1,000 fails the mark is 6.7. If 1 in 10 fails it is 0.030. No joint brake has been chosen or tested.
- **It counts the wrong thing.** A removal harms only if the load then falls. d and f keep the drive holding when a brake is dead, so a pause costs almost nothing there. **Our [stop board](STOPBOARD.md) does not pause this way today.** It lets the drive go after 45 ms, so with a dead brake each pause would drop the load. The column "Load falls if every brake were dead" holds only for a board that keeps the drive holding. *Added on 2026-12-23.* Arrangement a is worse even here: 102 of its stops per 500 hours would end in a fall if every brake were dead.
- **It charges nothing for pauses.** One an hour would make a robot useless long before it became unsafe.

## What would prove it

**Hours on one robot are not enough, because its motors are always the same ones.** If every machine were alike, 2,369 clean hours would support 0.632, or 6,780 for 0.221 (**our calculation**, 3.0 × 500 / mark). If instead a few machines are badly matched, you need this many *different* machines without one bad one:

| A bad machine removes torque | Clean machines needed for 0.632 |
|---|---:|
| once an hour | 2,369 |
| 3.3 times an hour | 7,818 |
| 8 times an hour | 18,954 |

Nobody building one robot can do that. What you can do:

1. **Measure each motor's resistance at set-up,** and record how close each check comes to its limit. This is what would have caught our bad limit.
2. **Warm the motors up** while recording. Hot copper moves the winding-voltage check most.
3. **Run the card with its outputs disconnected** and count what it would have done.
4. **Push on purpose, and count lost messages.**
5. **Replay every recorded log** through each new version of the program.

## What the review changed

| Objection | What we found | Now |
|---|---|---|
| The 0.60 limit assumed independent stops | Right. By machine, the first count allows up to 62 per 500 h, not 27 | Limits by machine everywhere |
| The second count could not have failed | Right. Its formula could not reach the new limit | New limit, wider spread, and a test that does fail |
| Hot copper trips the voltage check | Right for the old fixed limit | The limit grows with current. It always allows −10% to +50% resistance |
| The shoulder's margin is thinner in the maker's code | Right. The board's switching dead time looked like a motor error: 79 el. rad/s by hand | The check allows for dead time |
| Hard pushes trip b | A mistake in our counter, as the reviewer traced | Jump check counted at the drive's rate |
| Lost messages defeat f | **Mostly a second mistake in our counter.** One lost order made it replay an old one to every joint | Fixed. See the harsher conditions |
| A broken fault wire removes torque | Right: 20 removals in 20 hours with 20 ms contact faults | The card pauses if the drive still answers and says it is fine |
| Revision E is worse when a sensor slips | Wrong claim. Our wrapper forgot to short its windings | Withdrawn |
| Revision E stops shorter after a cut cable or dead host | Wrong claim. moteus was left at a gentle factory setting | `servo.default_accel_limit` is now 2,000. Withdrawn |
| The supply check conflicts with the engine study | Right | Section above |
| Arm-hours are not branch-hours | Right | Both factors given |
| 0.0 in the travel table misleads | Right | Explained above |

**No objection was rejected.** We only disagree on the cause of the lost-message result. The old card program with the repaired counter also had no removals at 3 lost in 100 (20 development hours, `results/development.json`). At 1 in 10 lost, f does fail, as the reviewer expected. The same mistake is in `studies/watcher/life.cpp`, line 66, which belongs to another study.

**The history is kept.** Design 1 failed its fault runs. Design 2 failed the first count with 10 removals and passed the second. `results/history.json` holds both, by machine. The tables above are design 3. Result files whose names do not start with `third` and that this page does not name belong to the earlier designs. We froze it before opening its machines (`results/frozen.sha256`).

## Reproduce

From the repository root:

```
independent/commercial/studies/guard/build.sh
for x in faults hours margins stress; do independent/commercial/studies/guard/confirm.sh $x; done      # about 30 minutes
L="independent/commercial/bin/light python3 -B -m independent.commercial.studies.guard"
FRESH=fresh4 $L.study joinfaults third_heavy; FRESH=fresh4 $L.study joinfaults third_arm
for x in jointhird joinstress joinmargins; do FRESH=fresh4 $L.study $x; done
$L.study history; $L.study voltage; $L.study accel; $L.risk; $L.report
independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_guard
```

We copied the watcher program from `studies/watcher` at 2026-12-22 06:57:48 UTC. Hashes are in `studies/guard/snap`.

## What this does not show

- **The recommended motors.** Every run used the older 7-pole-pair arm. See the note at the top.
- **Nothing here is a measurement.** Real pushes, brakes, friction and noise may differ.
- **We do not know how often a bad machine fails.** That is why there is no single rate here.
- **The false-stop hours do not run the maker's code,** and they leave out two of the four checks in the drive.
- **The assumed motor spread is ours:** resistance −5% to +45% against set-up. A motor outside −10% to +50% can stop a healthy arm.
- **The checks inside the drive have never run on a real drive processor.** Their cost in processor time is unknown.
- **`servo.default_accel_limit` 2,000 was tried on simulated joints only.** Its load on real gears was not studied. The highest motor current rose from 63 to 68 A on the heavy joint.
- **False stops were not counted for Revision E.** We assume the same rate as f.
- **Fault runs are few:** three heavy joints and one arm. One fault at a time, no dead brakes, no legs or ground impacts.
- **A dead brake while the drive is off is still fatal to the load.** No arrangement changes that.
