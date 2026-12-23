# The current check for moteus stops a hard runaway, not a weak one

**It closes the gap to Revision E when the wrong output is strong.** The case: the drive's program runs but puts out the wrong voltage. At 70% of full voltage or more, moteus with the check moves the heavy joint's hand at most 10 mm further than a healthy stop. Revision E moves it 7 mm. Without the check it is 62 mm. *(our simulation, worst of 60 machines)*

**It does not remove the hazard. A weaker wrong output does more harm.** At 30% of full voltage the worst hand moves 137 mm further, with the check or without it. Revision E's early control loop, without its fault monitor, does the same: 139 mm. It stops more of the machines itself, 54 of 60 against 44, because its fixed limit is lower. Only the outside watcher ends the rest, and late.

**Corrected: this page said that both drives share that hole. They need not.** [Weak wrong voltage](WEAKOUT.md) ran newer rules on the same 60 machines. At 30%, the worst extra travel fell to 5 mm on Revision E's newest loop with its monitor, and to 5 mm on moteus with a new firmware rule beside this check. Neither has run on hardware, and each has gaps of its own: hot motors, a wrong voltage that the program believes, and wrong sensor readings. Revision E's second sensors cover some wrong readings that no firmware rule can.

**Set the limit at 2 times the current limit on the heavy joints (x1), not 1.5.** At 1.5 times, harsh but healthy work stopped 99 of 200 simulated machines. At 2 times it stopped 1. We chose 2 after seeing those scores, so we ran 200 fresh machines: none stopped. That does not cover field weakening, a jumping supply, or top speed with the recommended kind of motor. **Nor does it cover x1 at 20 kHz, the rate in our [parts list](PACKAGE.md).** Every x1 number here is at the delivered 15 kHz. At 20 kHz two control steps last 0.10 ms instead of 0.13, and we have not counted false stops or tested the top-speed limit there.

**The motor decides whether the check stops healthy work, not the board.** On small arm and finger motors near top speed, no limit we tried is free of false stops, on any moteus. The heavy motor nearest to the recommended one is fine up to 79% of its top speed. From about 86% the drive itself can lose control in our simulation, check or not.

**Do not simply lower the driver chip's own trip as well.** At its lowest level some parts trip at 81 A. In harsh healthy work 173 of 200 machines passed that.

Written 2026-12-22 11:17 UTC. Corrected 2026-12-22 12:17 UTC after an independent review, and 18:11 after the falling-joint test of newer rules. The 20 kHz gap was added on 2026-12-23. Nothing was bought, powered or measured. The patch is a proposal, not an owner decision.

## Terms

- **Peak phase current:** the highest current in one motor wire. All amperes here are that.
- **Current limit:** `servo.max_current_A`, the most the drive should ask for.
- **Control step:** one round of the drive's fast program. 30,000 a second on c1, 20,000 on n1, 15,000 on x1. These are the delivered rates.
- **Gates off:** all six power transistors are told to stay open, so the motor has no torque.
- **Health pulse:** a pin that changes at every good control step ([Fault wire](FAULTWIRE.md)).
- **False stop:** the check stops a drive that has no fault.
- **Share of full voltage:** how strong the wrong output is. 100% is all the supply can give.
- **Outside watcher:** a separate small computer with its own joint sensor. It cuts the supply and closes the brake ([Guard](GUARD.md)).
- **Emulator:** a program that runs the real firmware file, instruction by instruction, on an ordinary computer.

## What it does

Two control steps in a row above the limit turn everything off. The drive stays off, reports fault 68 and ends its health pulse, until the computer sends a stop.

- **It reads the raw converter numbers.** A wrong scale, zero point or current limit elsewhere in the program does not blind it.
- **It checks itself.** It adds up the five numbers it works with in every step. One wrong bit in any of them stops the motor until the power is switched off and on. *The first version missed this for the number of steps and the limit: damage there could blind it in silence.*
- **Fault 68 is its own number.** It was 67 at first, which our permission patch also uses.
- **It skips the maker's gentle stop.** Stock moteus first spends 192 steps, 6 to 13 ms, bringing the current to zero. That needs the part that may be broken.
- **It is off unless you set it.** If settings are lost, so is the check. Read it back at every start.

**A plain "1.5 times" rule could never fire at the maker's limits on x1.** Its limit is 120 A, so the check would sit at 180 A. The converter ends at 165 A and is accurate only to 140 A. The patch holds the limit at 140 A. For a true 2 times, set the current limit to 70 A or less on x1 and n1, and 17 A or less on c1. *(hand calculation from the maker's source)*

## Time from fault to gates off

*Vendor code executed with our patch, in the emulator, on the maker's own simulated motor at 24 V. 40 runs per row: full voltage either way, at different moments in the step.*

| Drive | Current limit | Off after, check at 1.5 | Highest current | Off after, check at 2 | Highest current |
|---|---:|---:|---:|---:|---:|
| c1 | 20 A | 0.11–0.15 ms | 54 A | 0.11–0.14 ms* | 54 A |
| n1 | 40 A | 0.21–0.26 ms | 92 A | 0.26–0.31 ms | 106 A |
| x1 | 60 A | 0.28–0.34 ms | 114 A | 0.41–0.48 ms | 144 A |

*\*On c1, 2 times is 40 A, but the patch holds it at 35 A.*

Without the check nothing stopped it in 30 ms, and the current passed 230 A. Lowering the current limit to 5 A changed nothing, because the output no longer obeys it. The maker's position and speed error limits, once set, did turn it off, but only after 11 to 17 ms at full current.

Hand calculation for x1: 90 A takes 0.24 to 0.28 ms, then one to two steps of 0.067 ms. That gives 0.30 to 0.42 ms. The emulator can start a planted output up to one step early, which explains 0.28 ms. **So add up to one step to every time in the table.**

**Cost: about 65 processor cycles, 0.4 µs, in every control step.** Across eight kinds of work it was 40 to 77 cycles. That is about 1% of a c1 step. The wider self-test costs 16 of them.

**Load it from one file.** `studies/patchreview/combined/first-and-check.patch` holds it together with the watchdogs and the two wires. It leaves 1,872 bytes of fast memory. In the emulator it turned off at the same times as in the table. [Patch review](PATCHREVIEW.md) says what may be loaded where.

**With every patch in one image the program first refused to start.** The maker's library holds 16 groups of settings and all our patches make 17. A second, one-line patch raises that to 20. The sets that Patch review clears have 16 or fewer and do not need it.

## On a falling joint, full voltage

*Our simulation, with the patched firmware itself in the loop. 60 fresh machines, one fault each, 20 ms brake, 8:1 gear. Extra hand travel compared with a healthy stop.*

| Heavy joint, x1, 60 A limit | Full voltage, worst | Reversed, worst | Reversed, typical | Highest current |
|---|---:|---:|---:|---:|
| moteus, our usual settings | 33 mm | **74 mm** | 33 mm | 305 A |
| Its speed and position error limits cut to a third | 17 mm | 32 mm | 17 mm | 299 A |
| Its current limit halved | cannot hold the joint | cannot hold the joint | | |
| Driver chip's own trip at 208 A | 9 mm | 15 mm | 5 mm | 245 A |
| Driver chip's own trip at 81 A | 4 mm | 6 mm | 1 mm | 151 A |
| **Current check at 1.5** | 4 mm | **8 mm** | 3 mm | 231 A |
| **Current check at 2** | 4 mm | **8 mm** | 4 mm | 238 A |
| Revision E, its own check | 4 mm | **7 mm** | 1 mm | 165 A |

- **81 to 208 A is one setting.** That is how far apart real parts may trip at 200 mV ([Reset](RESETSTOP.md)). The maker's own setting, 284 to 726 A, may never act.
- **The earlier 58 mm became 74 mm** because 60 machines find a worse case than 4. A second set of 60 gave 62 mm, 10 mm with the check at 2, and 7 mm for Revision E.
- **Revision E stops because its current reading leaves the 100 A range, not because of its angle check.** We saw that in all 24 runs we looked into. An early version of [Fault wire](FAULTWIRE.md) credited the angle check; that page is corrected. So its limit is fixed by its converter, at 1.7 times this joint's limit.

**On the three-joint arm the check at 1.5 did as well as Revision E.** Worst extra travel over 15 fresh arms, each with one fault in each joint: 41 mm without the check, 5 mm with it, 11 mm for Revision E. *(our simulation)*

## On a falling joint, weaker wrong output

**This is the bigger hazard for these drives as tested here:** moteus with the current check only, and Revision E's early loop without its monitor. [Newer rules](WEAKOUT.md) close most of it on both. *Our simulation, 60 other fresh machines, reversed, 20 ms brake, 8:1. Extra hand travel compared with a healthy stop, worst / typical.*

| Share of full voltage | Our usual settings | Check at 1.5 | **Check at 2** | Revision E | Stopped by the drive itself: check at 2, Revision E |
|---:|---:|---:|---:|---:|---:|
| 12% | 262 / 42 mm | 262 / 42 mm | **262 / 42 mm** | 227 / 42 mm | 0 and 20 of 60 |
| 20% | 141 / 48 mm | 141 / 47 mm | **141 / 48 mm** | 140 / 45 mm | 20 and 28 of 60 |
| 25% | 139 / 56 mm | 139 / 21 mm | **139 / 55 mm** | 132 / 22 mm | 23 and 47 of 60 |
| 30% | 137 / 46 mm | 137 / 5 mm | **137 / 26 mm** | 139 / 4 mm | 44 and 54 of 60 |
| 40% | 116 / 23 mm | 10 / 3 mm | **76 / 6 mm** | 33 / 3 mm | 47 and 60 of 60 |
| 50% | 46 / 24 mm | 9 / 2 mm | **38 / 4 mm** | 8 / 2 mm | 59 and 60 of 60 |
| 70% | 55 / 30 mm | 9 / 2 mm | **10 / 3 mm** | 7 / 2 mm | 60 and 60 of 60 |
| 100% | 62 / 33 mm | 8 / 2 mm | **10 / 3 mm** | 7 / 1 mm | 60 and 60 of 60 |

- **"Extra" includes planned lowering** that went on until something noticed. Past the plan, the worst was 128 mm at 30% and 36 mm at full voltage with the check at 2.
- **Between a quarter and a half, Revision E is better in the typical case:** 4 mm against 26 mm at 30%. The check at 1.5 matches it there, but stops healthy work.
- **The outside watcher ended the rest,** because the joint moved too fast for its command or the supply current was too high. At 20% that took up to 20 ms, at 12% up to 60 ms. Then the brake needs its 20 ms.
- **By hand, at standstill:** 120 A through 0.044 Ω needs 5.3 V, and full output is 23.0 V. So below about **23%** the check at 2 can never act. For 1.5 it is 17%, for Revision E 19%. A moving motor can shift this either way.
- **At half voltage one machine of 60 still moved 38 mm** with the check at 2. The other 59 were stopped by the drive. At 15:1 the gap at half voltage is as wide: 46 mm against 12.

**The newer 15:1 gear shows the same picture.** *Same joint, brake scaled by hand to 54 N·m, 30 fresh machines, worst.*

| Share | Our usual settings | Check at 2 | Revision E |
|---:|---:|---:|---:|
| 20% | 313 mm | 313 mm | 274 mm |
| 30% | 109 mm | 109 mm | 107 mm |
| 50% | 46 mm | 46 mm | 12 mm |
| 100% | 55 mm | 9 mm | 6 mm |

We did not try pushing the other way here. [Weak wrong voltage](WEAKOUT.md) did. *Added on 2026-12-22:* the [what-if study](SHAKE.md#what-changed-one-step-at-a-time) ran weak outputs on 60 simulated arm joints. Worst distance off the plan at 30%: 56 mm on moteus with or without the check, 42 mm on Revision E. At 50% it was 19 mm with the check and 47 mm on Revision E.

## What it sees, and what it cannot

*Emulator, all three drives, two runs each. "With a wild output" means full reversed voltage at the same moment.*

| Fault | Alone | With a wild output |
|---|---|---|
| Output at half voltage (emulator, 24 V; for the falling joint see above) | **Stopped**, 0.2–0.8 ms | |
| **Output below about a quarter of full voltage** | **Not seen** (falling joint) | |
| One current channel dead or stuck | Not seen. Little happened at light load | **Stopped**, up to 0.47 ms |
| Two channels dead | Not seen | **Stopped late**, 0.4–2.9 ms and up to 235 A |
| **All three channels dead or stuck** | **Not seen** | **Never stopped** |
| **All three read a tenth** | **Not seen** | **Never stopped** |
| All three read half | Not seen | **Stopped late**, 0.2–0.8 ms, at twice the current |
| One channel stuck at the top, or shifted past the limit | **Stopped**, within 0.14 ms | **Stopped** |
| One channel shifted by a quarter of the limit | Not seen | **Stopped**, a little early |
| Wrong sign, one channel | **Stopped**, after 9–15 ms | **Stopped** |
| Wrong sign, all three | **Stopped**, 2–4 ms | **Stopped** |
| Wrong scale, zero point or current limit in memory | Only the wrong sign was stopped; the others stayed below the limit | **Stopped, not delayed** |
| One number of the check itself damaged, the number of steps included | **Stopped** | **Stopped** |
| Two of its numbers damaged, with the sum still right | Not seen | **Never stopped** |
| **Position control pushing the wrong way** | **Not seen**, the current stayed normal | |
| Angle sensor slips | Not seen here | |
| **Driver chip ignores "off"** | | **Noticed, but the motor stays on** |

## False stops

**Ordinary robot moves: none.** 450 hard random moves on 90 fresh simulated machines, check at 1.5. No drive stopped. Highest current: 58 A of 60. That only shows that fewer than 5% of heavy joints and 10% of arms like ours would stop, with 95% confidence. *(our simulation)*

**Deliberately harsh electrical work: many.** Full current to full reversed current, again and again, on a motor held at one speed. Noise ran up to 9.4 converter steps, the pessimistic c1 figure of [Showdown](SHOWDOWN.md). We tried five limits and one to three steps on 24 machines, checked four on 40, and scored two on 200 fresh ones.

| Machines stopped, of 200 | c1 at 1.5 | c1 at 1.75† | n1 at 1.5 | n1 at 2 | x1 at 1.5 | **x1 at 2** | Revision E |
|---|---:|---:|---:|---:|---:|---:|---:|
| Reversal spread over 4 ms, slow | 0 | 0 | 0 | 0 | 0 | **0** | 0 |
| Same, supply at half | 0 | 0 | 0 | 0 | 0 | **0** | 0 |
| Same, 60–80% of top speed | 0 | 0 | 17 | 17 | 0 | **0** | 0 |
| Same, 85–98% of top speed | 164 | 143 | 100 | 94 | 0 | **0** | 0 |
| Same, slow, factory current loop | 44 | 25 | 4 | 0 | 8 | **0** | 0 |
| Reversal in one jump, slow | 0 | 0 | 3 | 0 | 26 | **0** | 62 |
| Same, supply at half | 0 | 0 | 0 | 0 | 25 | **0** | 5 |
| Same, 60–80% of top speed | 7 | 0 | 135 | 114 | 0 | **0** | 71 |
| Same, 85–98% of top speed | 194 | 183 | 193 | 188 | 0 | **0** | 33 |
| Same, slow, factory current loop | 53 | 29 | 40 | 5 | 94 | **1** | 0 |

*†Set to 2, held at 35 A by the converter's range.*

- **"Top speed" was capped** at 1,000 electrical turns a second. So M83, a third of the x1 machines, never passed 72% of its top speed. The 0 in the 85–98% row rests on 134 machines, which means fewer than 2.2%. The next section goes higher.
- **The n1 counts are lower limits.** In 22 of its runs with the check the simulator gave up, most likely just after a stop. We had counted them as "not stopped". Without the check no run gave up.
- **These are real overcurrents, not noise.** The simulated motor carried up to 5.2 times the limit on c1 and 3.6 times on n1. On c1 the maker's own transistor temperature estimate also stopped 135 of the 200.
- **Waiting three steps instead of two hardly helped.** The overshoot lasts longer than that.
- **Revision E is not free of this either.** It stopped 77 of 200 on jumps, and none when the reversal was spread out. It ran the x1 motors only, so do not compare it with the c1 and n1 columns.
- **The factory current loop makes it worse.** Tune it for the motor first. That is the setting a bought drive arrives with.

### It is the motor, not the board

*Our simulation, 60 fresh machines a row, check at 2 times, limit 40 A, all ten kinds of work.*

| Drive and motors | Stopped | Stopped, or the simulator gave up | Highest current, reversal spread out, 85–98% of top speed |
|---|---:|---:|---:|
| n1, small motors | 59 | 60 | 89 A |
| x1, small motors | 43 | 60 | 92 A |
| n1, heavy motors (H, H-low) | 2 | 2 | 76 A |
| x1, heavy motors (H, H-low) | 0 | 0 | 61 A |
| Revision E, small motors | 0 | 1 | 55 A |

The speed cap applies here too: one of the two small motors, mj5208, reached 79% of its top speed at most.

- **Revision E really does better on small motors near top speed.** Its limit there is 100 A, 2.5 times and not 2, but its current also stays lower. That comes from how its control program behaves when the voltage runs out. It is program code. It does not show that custom hardware is needed.
- **The 2 stops on heavy motors with n1** all came with the factory current loop.

### The heavy motor nearest to the recommended one

M83 stands in for the M8325s. We took the speed cap away. *Our simulation, 60 fresh machines, x1, 60 A, 42 V.*

| Held to | Stopped by the check at 2 | Stopped, or the simulator gave up | Highest current without the check |
|---|---:|---:|---:|
| 72% of top speed | 0 | 0 | 75 A |
| 79% | 0 | 0 | 80 A |
| 86% | 0 | 2 | **457 A** |
| 85–98%, spread | 16 | 50 | **472 A** |

**At the top this is loss of control, not a false stop.** Without the check the maker's own temperature estimate stopped 79 of 120 runs, and the simulator gave up in 20 more. Revision E stopped 55 of its 60 machines there too. The motor makes 1,200 or more electrical turns a second, and x1 corrects it 15,000 times a second. **Keep this motor below about 79% of its top speed until a real one has been measured.**

### The maker's own firmware and motor model

**They show the same.** In the emulator, two runs for each case, the check at 1.5 stopped healthy drives in three kinds of work out of eight:

| Healthy work | Highest current, no check | Stopped at 1.5 | Stopped at 2 |
|---|---:|---|---|
| Speeding past the normal top speed by weakening the magnet's effect (field weakening) | 1.8–3.7 times the limit | All 12 runs | 10 of 12 |
| Supply jumping between 10 and 40 V at full torque | 1.2–2.5 times | 8 of 12 | 4 of 12 |
| Full torque to top speed, then reversed | up to 2.2 times | x1 only, 2 of 12 | x1 only, 2 of 12 |

Nothing stopped falsely in the other work: 40 torque reversals from standstill, the same at 10 V, sudden loads, and set-up of resistance, inductance and angle. The 13 everyday activities of [Fault wire](FAULTWIRE.md), such as saving settings, listing them and encoder calibration, did not trip it either.

**Lower the current limit only with the motor stopped.** Lowering it to a third under load stopped the drive every time. The check moves with the limit at once and the current does not.

## What we suggest

*Proposals for the owner.*

1. **Load it on a bare board first, then run an unloaded motor.** It is not cleared for a loaded joint, like every other addition in [Patch review](PATCHREVIEW.md).
2. **For the heavy joints, x1, plan 2 times and two steps.** Leave field weakening off. Keep an M8325s below about 79% of top speed.
3. **Keep the outside watcher.** Below about a quarter of full voltage it is often the only thing that sees a wrong output. A second check in the drive is now written and tried in simulation: the voltage the program believes it puts out must explain the current ([weak wrong voltage](WEAKOUT.md)). Bench-test it together with this one.
4. **Do not set the driver chip's trip to its lowest level yet** (`drv8323_conf.vds_lvl_mv`, 200 mV). First measure where that board really trips. See the table below.
5. **On small motors, start at 2 times (c1 reaches only 1.75), with torque changes spread over 4 ms and speed below about a third of top speed.** We did not test between a third and 60%.
6. **Log before you trust.** First run each real joint with a high limit and record the highest current it reaches.

**How often healthy work passed the driver chip's trip range.** *Our simulation, no check, 200 machines a row. The chip acts within microseconds, so one short peak is enough.*

| True current passed | All ten kinds of work | Without the factory current loop | Same, and reversals spread out |
|---|---:|---:|---:|
| x1: 81 A, earliest trip at 200 mV | **173** | 99 | 0 |
| x1: 100 A | 74 | 21 | 0 |
| x1: 144 A | 0 | 0 | 0 |
| n1: 48 A, earliest trip at 200 mV | **200** | 200 | 187 |
| n1: 116 A, latest trip at 200 mV | 52 | 52 | 0 |

In ordinary robot moves the highest x1 current was 58 A. So the lowest level conflicts with hard work, not with every move. It also did better than anything else here against a weak output: 61 mm at 30%. At 20% its worst case was no better.

## What only hardware can catch

- **All current channels wrong together.** They share a supply and a reference. The chip's own trip does not use them.
- **A transistor or driver chip that will not turn off.** Only cutting the supply and closing the brake ends that.
- **A program that has stopped.** The watchdog and the health pulse cover that, not this check.
- **Wrong torque at a normal current,** such as control in the wrong direction. The outside watcher and the joint sensor must see it.
- **A short inside the bridge.** It is over in microseconds, long before two control steps.

## What this does not show

- That it works on a real board. Real switching noise near a high current may be worse than anything here.
- That the transistors survive 114 to 238 A for a fraction of a millisecond.
- How a real motor overshoots. Our motor models leave out much that happens near top speed.
- That 0 of 200 means never. It means fewer than about 1.5% of machines like ours.
- The 15:1 joint in earnest. We changed the gear and the brake and kept friction, stiffness and settings from 8:1.
- Wrong outputs that push against the load. [Weak wrong voltage](WEAKOUT.md) has them.
- How a real M8325s behaves near top speed. M83 is a table of numbers, and its rotor weight is a guess.
- That every number here comes from the repaired patch. The table of falling joints at full voltage and the counts of 200 machines used the first version. In 252 runs with both, every number but the fault number was the same.
- Where a real driver chip trips. We modelled it as a plain current level, looked at once per control step.
- Stock moteus at its very worst. On the falling joint we let the planted output end as soon as the maker's own error limits acted. In the emulator it went on for another 6 to 13 ms.
- How well Revision E's check survives damage to its own memory. We did not test that.
- Every way the check's own memory can go wrong. We flipped every single bit of all its numbers, and one pair.

Programs, settings and results: `independent/commercial/studies/currentcheck/`.
