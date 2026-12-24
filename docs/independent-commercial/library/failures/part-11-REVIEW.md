# Review of part 11: the page asks the right question, but a dead computer does more than close brakes

Written 2026-12-23. Reading and hand sums only. Nothing was run, built or measured. "Simulated" means our own stored results. This reviews [part 11](part-11.md).

## Verdict

**The main message holds: the dangerous failures are the shared ones, and none of the 97 cases plays them.** Four corrections change what to simulate:

1. **A dead computer also ends in a supply cut.** The stored runs show "supply cut" in 32 of 32, before the brake grips. Part 11 says only "all 24 brakes close".
2. **Lost answers stop a joint long before lost orders do.** Part 11's loss table counts only the 20 ms permission. The watcher acts after four unanswered questions, about 8 ms.
3. **The "not a number" torque sum is wrong.** With shorted windings the arm sinks at about 0.5 rad/s, not 3. The watcher then needs about 0.2 s, not 33 ms.
4. **"Let the drives hold for 0.5 to 2 s" is not one setting.** Three separate rules end the hold earlier.

## Words

- **Permission, health wire, watcher:** as in part 11.
- **Supply cut:** the branch board switches off the supply of every drive on that cable.
- **Unanswered question:** the board heard an order, but no answer from that drive followed.
- **NaN:** "not a number", a value that makes every comparison false.

## Corrections: who notices, and what happens next

| Row | Part 11 says | What the code or stored result shows | Weight |
|---|---|---|---|
| 1 | Permission at 19 to 20 ms, then all brakes close | One stored run: permission and brake order 19.9 ms, reset 22.9 ms, **supply cut 33.4 ms**. Cut in 16 of 16 at random moments (30.5 to 34.6 ms) and 16 of 16 at top speed (30.5 ms). A brake ordered at 20 ms grips at about 48 ms | **High** |
| 1, 2, 3 | The watcher is a second line | Its "robot computer silent" rule waits 100 ms (`host_quiet_ms`). Permission always comes first, if it is loaded | Medium |
| 3 | Six joints let go and brake | Each board also resets its drive about 3 ms after the health wire goes quiet. It cuts the branch if the joint still moves. So a dead bus becomes a dead supply for that limb too. Code reading | **High** |
| 5 | Nobody notices until 20 ms are lost in a row | True only when the board hears no order either. If answers are lost, the watcher stops the joint first | **High** |
| 6 | Likelihood "high" | The measured 9.4 ms is under the 20 ms limit. No source on the page shows a pause over 20 ms. "Medium, unmeasured" is fairer | Low |
| 10 | Two drive rules go silent, the watcher acts late | The maker's own position error check still works with a NaN torque, because the position error stays a number. Our model sets it to 0.5 motor turns, or 0.21 rad at the joint. That is a third line, behind the watcher's 0.10 rad | Medium |
| 11 | "The number rule catches it" | **Not as built.** It wants two old numbers in a row, and two senders take turns. An old order in between is skipped, so the jump rule does not see it either. The [orders report](../orders/REPORT.md) already has a repair: a leaky count | **High** |
| 14 | Nobody notices | The computer can count missing answers itself, as part 11's own F2 says | Low |

**Upheld:** rows 4, 7, 8, 9, 12 and 13, as far as our files show. The figures 5 of 16, 11 of 16, 16 of 16, 82 / 99 mm, 169 mm and 399 mm match the stored tables. The list does have 97 cases, nine of them in "messages".

## Corrections: "not covered"

- **"Orders lost" is kinder than part 11 says.** `play.py` drops the order for the drive, all joints and the board together. The board then hears no question, so it cannot count a missing answer. Making the run longer does not repair this.
- **CAN repeats damaged frames by itself.** moteus switches this on for what it sends (`fw/moteus.cc:235`). So noise on the wire first makes frames late. Independent loss fits a full queue or a USB fault better. We did not read whether the adapter also repeats.
- **"Drive answers nothing" is not half of a dead bus.** It is a different path: the watcher acts at 9 to 11 ms. In a dead bus the permission acts at about 20 ms.
- **The "everything brakes" robot result is already F1(a).** ROBOTSTOP played it, with one frozen joint added. A new run of (a) alone would mostly repeat 45 of 76. The alternatives are the new information.

## The sums, done again

Joint inertia: 0.18 + 5.69×10⁻⁴ × 15² = 0.308 kg·m² (`outside/data.py`; the rotor part is an estimate).

### Lost answers

The watcher stops at the fifth question if the four before it had no answer. Rate = orders per second × (1 − x) × x⁴, where x is the share of questions without an answer. This assumes independent losses.

| x | Orders per second | One joint | 24 joints |
|---:|---:|---:|---:|
| 1 % | 500 | 500 × 0.99 × 10⁻⁸ = 5.0×10⁻⁶ per s, one in 56 h | **one in 2.3 h** |
| 5 % | 500 | 500 × 0.95 × 6.25×10⁻⁶ = 0.0030 per s, one in 5.6 min | **one in 14 s** |
| 5 % | 250 | half of that, one in 11 min | one in 28 s |

- **Part 11 gives "never" for 5 % at 500 orders a second.** That is right for the permission and wrong for the joint.
- **The harm is mild for one joint.** If answers return before the brake grips, the watcher does not reset the drive. It is a false stop, not a drop.
- **At 250 a second the watcher study chose 3, not 4.** `boards.py` keeps 4 at every rate. With 3, false stops come about 20 times as often at 5 %.

### Torque order is not a number

This applies only if the chip turns NaN into zero duty, which is unverified.

- **Braking of shorted windings:** at 2 rad/s the shorted current is 55 A ([current rules](../patches/current.md)). 55 A × 0.083 N·m/A × 15 = 68 N·m, so 34 N·m per rad/s.
- **Sinking speed:** 17.28 / 34 = **0.50 rad/s**, less with friction. The watcher's speed limit of 1.5 rad/s never trips.
- **Noticed:** 0.10 / 0.50 = 0.2 s when holding still. Then 0.028 s × 0.50 = 0.014 rad more. Total 0.114 rad, or **46 mm**, not 74 mm.
- **In a fast move:** the plan runs on at 6.25 rad/s while the joint nearly stops. The gap reaches 0.10 rad in about 0.10 / 5.75 = 17 ms, plus about 9 ms of slowing down.
- **Part 11 took 3 rad/s from a frozen drive.** We did not find the source of that number. A frozen drive keeps its last voltage, which is a different case.

### Angle order is not a number

**This is milder than part 11 suggests.** The maker defines a NaN position as "use the current position" (`registers.md`, 0x020). In the code the running target is kept and moves on with the ordered speed (`bldc_servo_position.h`). With a good speed the joint therefore stays near its plan. If the speed is NaN too, it counts as zero, and the joint holds still. The watcher's path and speed rules are blind in both cases. Its checks for top speed, joint range and motor against joint angle still work.

### Holding instead of braking, F1(b)

Three things end the hold, so all three must change together:

1. Permission ends after 20 ms.
2. The drive's own time-out is 50 ms. In that state the health wire stops by design, so the brake closes (`kHealthy` in the joint patch).
3. The board closes all brakes after 100 ms without the computer.

Longer times weaken the answer to a truly runaway program. That cost belongs in the result.

## Failures part 11 missed

| # | Failure | Who would notice | By hand | Covered? |
|---|---|---|---|---|
| M1 | **Answers get lost, orders arrive** | Watcher, 8 ms | Table above | No. Only "for ever" is |
| M2 | **Every branch loses its supply after the computer dies** | Nobody has to: our own rule does it | All 24 drives are off after about 31 ms. A computer that comes back cannot use them | One joint only |
| M3 | **The order carries too long a time limit** | Board at 100 ms, if the computer then dies | A NaN in moteus register 0x027 means no time-out. Our permission takes any value up to 65,535 ms from the order. At top speed: (0.100 + 0.028) s × 6.25 rad/s = 0.8 rad, or **320 mm** | No |
| M4 | **A jammed bus that works now and then** | Depends on the gaps | [FLEET](../../FLEET.md) estimates that a sick moteus jams its bus two thirds of the time. If orders slip through every 20 ms, permission never ends | No |
| M5 | **The computer orders "stop" to a loaded joint** | Health wire, under 1 ms | Drop until the grip, from rest: ½ × 56 × 0.028² = 0.022 rad, 9 mm | No, but the effect is like "drive crashes" |
| M6 | **Wrong but finite torque in the order** | Almost nobody | Way 9 in [ours](../orders/ours.md): up to about 36 mm. The new torque rule compares with the order's own torque | No |

M3 needs both limits to be long, because either one ends the hold. It also assumes that the order format carries them. Refusing any limit over 50 ms in the drive removes the case without a simulation.

## Sources checked

- **PREEMPT_RT paper:** 9.4 ms and 224 µs confirmed in the text.
- **Humanoid safety paper:** confirmed, and stronger than part 11 uses it. When links were cut on a real robot, it reached a balanced standstill in 0.5 to 1.3 s, three trials each, with no fall ([section on results](https://arxiv.org/pdf/2608.02809)). The authors add that freezing at once on one foot is generally not possible. Measured, but few trials, and the balancing computer stayed alive. That supports F1(c), not F1(b).
- **NVIDIA forum:** the site did not answer. The claim stays unchecked, including which wires were shorted.
- **Not rechecked:** the DARPA paper, the ROS bug study, the York paper, and the Navigation2, Linux and Raspberry Pi pages.

## Final short list worth simulating

Correct the sums first. Then run these, in this order.

| Order | Card | Method | Expected by hand | Would change our minds | Load |
|---:|---|---|---|---|---|
| 1 | **Answers lost** (new F5) | One joint, 500 and 250 orders a second. Drop answers only: 1, 5 and 10 % at random, then gaps of 5, 10, 15 and 25 ms. Healthy work | 500 a second: 5 ms no stop, 10 ms and more a stop after about 8 ms. 250 a second: only the 25 ms gap stops it, after about 16 ms. Random rates as in the table | Rates more than three times off, or any reset of the drive | Light |
| 2 | **NaN in torque, angle and speed** (F3) | One joint, holding and at top speed. First settle by reading what the chip makes of a NaN duty | Torque, holding: noticed after about 0.2 s, 46 mm. Angle alone: a few mm | The drive stops itself within 1 ms, or the arm falls faster than 1 rad/s | Light |
| 3 | **One limb's bus dead** (F2) | Robot, stepping. For ever, for 30 ms, and jammed two thirds of the time (M4). With and without the supply cut | About 22 of 76 for the first two. Jammed: unknown | Near 2 of 76 | Heavy |
| 4 | **Computer dead: compare answers** (F1) | Robot. (a) today, as the control. (b) hold 0.5 to 2 s, with all three limits changed. (c) a second computer puts the foot down and the supply stays on | (a) about 45 of 76. (b) 56 to 61 of 76, so no cure. (c) near the 1 of 36 of a planned stop in ROBOTSTOP | (c) above 10 of 76, that is one in eight. Then a second computer is not worth its cost | Heavy |
| 5 | **Two senders** (F7) | One joint, offsets of 0.05 to 0.3 rad. Today's rule against the leaky count | Below 0.2 rad: today's rule sees nothing. Leaky count: third old order, about 12 ms | The leaky count stops a healthy joint with late orders | Light |
| 6 | **Pause, then a burst** (F6) | As in part 11 | 3 mm for 15 ms. Over 20 ms: a stop and a supply cut | Any stop below 15 ms | Light |

**Drop from the list:**

- **F4, planner dead:** ROBOTSTOP's "hold still" rows already give 56 to 61 of 76. Build the repair instead: the planner writes the order number.
- **F8, swapped addresses:** the 69 % sum is right. Checking serial numbers before the brakes open is cheaper than a study.
- **M3 and M5:** a limit check in the drive, and the existing crash cases, cover them.

## What this review does not cover

- Whether today's robot simulation can keep a limb powered while its bus is dead. We did not read its code.
- The adapter's own program, and whether it repeats damaged frames.
- What the real chip does with a NaN duty.
- How often any of these failures happens. Nobody here has a rate.
