# How the bus, the robot computer and its software fail

Written 2026-12-23. Reading and hand arithmetic only: nothing was compiled, run or measured. "Simulated" means our own simulation. No joint or board exists.

## Verdict

**For one joint, silence is well covered. For a robot, the dangerous failures are the shared ones: one computer or one bus that takes many joints with it. None of our 97 faults plays that.**

1. **A dead computer probably fells a walking robot, although every joint stops "correctly".** All 24 drives lose their orders at once and all brakes close. In our robot simulation, closing every brake while stepping felled 45 of 76 robots. The joint list counts the same event as 16 good stops out of 16.
2. **A dead bus locks a whole limb.** With a whole limb lost while stepping, 22 of 76 simulated robots fell even under our best rule. With one joint lost it was 2 of 76.
3. **Wrong but regular orders are the worst case for a single joint.** Drifting orders already pass every layer in simulation, 16 of 16. Orders from two senders, or a "not a number" torque, are not in the list and may pass too.
4. **Random message loss was tested for too short a time.** By hand, 30 % loss ends in a false stop about every 20 s on 24 joints. Our runs last about 1 s, so they showed "no effect".

**What to change first:** give the balancing robot an answer to a dead computer that is not "close every brake", and add the robot-level faults F1 and F2 below.

## Words

- **Permission:** a time limit sent with every order. The drive lets go 20 ms after the last one.
- **Health wire:** the drive toggles it while its control loop runs. If it goes quiet, the stop board closes the brake.
- **Watcher:** the program on the stop board. It hears orders and answers on the bus and has its own joint angle sensor.
- **Bus-off:** a CAN chip that counted too many errors takes itself off the bus.
- **NaN:** "not a number", a special value. Every comparison with it is false, so a limit test never trips.
- **Common cause:** one failure that hits many joints at the same moment.

## The table

"Covered" refers to the 97 cases in [faults.py](../../../../independent/commercial/joint/cases/faults.py). Nine of them are in its "messages" group. Times are simulated for one joint unless marked "hand". Likelihood is our judgement, not a rate.

| # | Failure | How it starts | Who notices, how fast | What happens | Covered? | Likelihood |
|---|---|---|---|---|---|---|
| 1 | Computer dead: crash, power lost, kernel hang | Software fault, supply dip, heat | Permission in each drive, 19 to 20 ms | One joint: stops, 82 / 99 mm (middle / worst) beyond a healthy stop at top speed down. Robot: all 24 brakes close | **One joint only** ("robot computer silent") | Medium |
| 2 | USB controller or hub in the computer dies | Power or driver trouble. All four limb adapters hang on it | Same as 1 | Same as 1, but the computer still runs and could act, if it had another path | **No** | Medium |
| 3 | One limb's bus dead | Broken or shorted cable, adapter unplugged, one node holding the line | Permission, about 20 ms (hand). Watcher after about 10 ms if it still hears orders | Six joints let go and brake. The limb locks | **One joint only** ("drive answers nothing"). There the orders still arrive | Medium |
| 4 | Computer's CAN port goes bus-off and stays off | Wiring fault. Linux does not restart the port unless told to | Same as 3 | Same as 3, and stays so after the wiring is good again | No | Medium |
| 5 | Random frame loss | Missing end resistor, poor crimps, motor noise | Nobody, until 20 ms are lost in a row | Then a false stop of a healthy joint | Yes, but runs too short | Medium |
| 6 | Program pauses, then goes on | Ordinary scheduling, memory pressure, logging | Permission if over 20 ms | Under 20 ms: little. Over: **all joints stop together** | "Orders late" is a constant delay, not a pause | High without real-time setup |
| 7 | Old orders arrive in a burst after a pause | Queue in adapter or driver | Nobody | Arm runs a few ms of old plan. Small (hand, F6) | No | Medium |
| 8 | Planner dead, sending loop alive | An exception in one thread or process | Watcher in 5 of 16 with a frozen order. With a counter that runs on, 13 of 16 stay hidden | One joint: stops following, up to 399 mm behind. Robot: all joints hold still, balance is gone | One joint only ("one order repeated for ever") | High |
| 9 | Plan drifts or jumps | Bad estimate, wrong sign, clock step | Drift: nobody, 16 of 16. Jump of 0.05 to 0.3 rad: 11 of 16 | Drift was still growing at the end, 169 mm | Yes, one joint | High |
| 10 | Not-a-number in a torque order | Division by zero, missing sensor value | The drive's two error rules go silent. Watcher only once the arm has moved | Drive output unverified. If the windings are shorted, the arm sinks | **No** | Medium |
| 11 | Two senders on one bus | Service tool or old process left running | Nobody (hand) | Joint settles between the two orders | **No** | Medium while developing |
| 12 | Address wrong, doubled or swapped | Settings lost: the drive falls back to address 1. Drives swapped in repair | Watcher, by comparing motor and joint angle | Motor follows another joint's plan | **No**. "Drive is one motor turn off" is a different size | Medium after repairs |
| 13 | Bus too full | More drives, longer answers, a settings dump | Permission, once orders are 20 ms apart | Late orders, then false stops | Partly ("orders late") | Medium |
| 14 | Computer never hears that a joint stopped | The stop message uses the same dead bus | Nobody | Robot goes on with its plan | **No.** Our model always delivers the message after 2 ms | Low alone, certain with 3 |

Sources for rows 1, 3, 5, 8 and 9: [all faults](../../../../independent/commercial/joint/cases/results/level1-confirmation.md), [top speed](../../../../independent/commercial/joint/cases/results/fastest-confirmation.md), [WATCHMORE](../../topics/WATCHMORE.md). For robots: [ROBOTSTOP](../../topics/ROBOTSTOP.md).

**Three limits of our own model, found by reading it:**

- The simulated computer hears of a stop 2 ms later over a path that cannot fail (`joint/host.py`, `hear`).
- "Drive answers nothing" removes the answers but lets the orders through (`joint/cases/play.py`, `Drive.report`). A cut cable removes both.
- The permission is not in `first.patch`, the set we advise loading first ([whole-patch review](../patches/whole.md)). There a silent computer is met by the drive's own time-out instead, 50 ms in our settings.

## Published failures behind the table

| Finding | Value and conditions | Source | Type | Confidence | Affects |
|---|---|---|---|---|---|
| Well-tested robot software still caused falls | Three teams had bugs that long testing missed and that caused falls or poor performance. One helped cause a fall on stairs | Atkeson and others, "What Happened at the DARPA Robotics Challenge, and Why?", [section 2.4](http://chenggang-liu.com/publications/jfr-what.pdf) | User report by the teams | High that it happened. No rate | ROBOTSTOP |
| The top six teams all had major operator errors that led to a fall, reset, delay or failed task | Same contest | Same paper, section 2.1 | User report | High | ROBOTSTOP |
| A robot kept its last speed after its controller failed | An uncaught exception ended the job without sending "zero speed". It moved until somebody killed the process | [Navigation2 issue 3361](https://github.com/ros-navigation/navigation2/issues/3361) | User report, confirmed by a fix | High | VIRTUALJOINT, row 8 |
| Crashes are the most common known effect of bugs between robot software parts | 27 of 86 bugs with a known effect, from ten ROS projects. Seven were failures to end a job, which can leave a robot moving | [Study of ROS interaction bugs](https://arxiv.org/html/2507.10235v1), section 4.3 | Measured, from bug reports | Medium: read through a summariser | Row 1, 8 |
| Ordinary Linux wakes a control loop late | Worst 9.4 ms, normal scheduling, Raspberry Pi 5 under heavy load, 10,000 turns per test. Real-time kernel and priority 99: 0.224 ms | [Flight control on PREEMPT_RT](https://arxiv.org/pdf/2604.19275), table 4 and section 6.1 | Measured | High for that computer. 10,000 turns at 250 Hz is only 40 s | Row 6 |
| Linux leaves a CAN port off after bus-off | Automatic restart is off by default. It must be set with `restart-ms` | [Linux SocketCAN page](https://docs.kernel.org/networking/can.html) | Maker's documentation | High. Applies only if the adapter runs as a Linux network port | Row 4 |
| Even with a restart set, one port did not come back | Jetson AGX Orin, data line shorted to ground on purpose. Needed a driver reload or a reboot | [NVIDIA forum](https://forums.developer.nvidia.com/t/orin-can-h-can-l-short-circuit-bus-off-and-cannot-recover/246789) | User report | Medium: one user, one driver | Row 4 |
| One sick node can block everybody on CAN | Called the "babbling idiot" failure. Harder to detect on event-driven buses such as CAN, so the authors propose a separate guard circuit | [Broster and Burns, York](https://www.cs.york.ac.uk/rts/static/papers/R:Broster:2001a.pdf) | Analysis | High for the principle. No rate given | Row 3 |
| moteus puts itself back on the bus after bus-off, without a limit | The main loop clears the state on every pass and counts it | `fw/fdcan_micro_server.h`, `Poll`, and `fw/fdcan.cc`, `RecoverBusOff` | Code reading | High. So a sick drive returns again and again | Row 3 |
| moteus has no end resistors | The maker wants 120 Ω at both ends when a run is over 0.5 m | `docs/reference/pinouts.md`, "CAN Termination" | Maker's specification | High | Row 5, FIRSTJOINT |
| A moteus with lost settings has address 1 | Default `id` is 1 | `mjlib/multiplex/micro_server.h`, lines 83 and 126 | Code reading | High | Row 12 |
| A USB controller in a Raspberry Pi 5 was reported dead by the kernel | During disk trouble. Cause not settled | [Raspberry Pi Linux issue 6055](https://github.com/raspberrypi/linux/issues/6055) | User report | Low for our case: disks, not CAN adapters | Row 2 |
| Removing power from a walking biped is itself a hazard | The authors let the robot stand still actively when messages stop | [Humanoid safety study](https://arxiv.org/pdf/2608.02809), introduction and reaction section | Analysis | High for the principle | F1 |

**Not found:** a published count of falls caused by a dead computer or bus, or a published case of a legged robot losing one limb's CAN bus. Two web searches gave only general pages. That is a thin search.

## What our list misses, ranked by harm times likelihood

Each proposal names a part and kind in the style of `faults.py`. F1, F2 and F4 belong in the robot simulation, because one joint cannot show the harm.

Shared numbers: hand 0.4 m from the joint; permission 20 ms; brake 28 ms (24 to 32); fastest job 1 rad in 0.3 s.

- Top speed: 1.875 × 1 rad / 0.3 s = 6.25 rad/s, so 2.5 m/s at the hand.
- Top acceleration: 5.77 × 1 rad / (0.3 s)² = 64 rad/s².

### F1. The whole computer goes silent on a stepping robot

- **Fault:** all 24 joints, `host silent` at one random moment of a step. No program runs afterwards. Tasks: standing, crouching, lifting, stepping.
- **Compare:** (a) every brake closes, today's design. (b) Drives hold their last angle for 0.5 to 2 s and only then brake. (c) A second small computer puts the foot down.
- **By hand:** brakes grip after 20 + 28 = 48 ms. ROBOTSTOP's lean grows by e every 0.36 s, so this delay alone adds a factor of e^(0.048/0.36) = 1.14. The result should therefore be close to "everything brakes at once": **45 of 76 stepping, 3 of 80 crouching, 2 of 80 lifting, 0 of 80 standing.** For (b), "the other drives hold still" gave 56 of 76, so holding is no cure.
- **Would change our minds:** fewer than 10 of 76 falls for (a).
- **Load:** heavy. **Priority:** first.

### F2. One limb's bus dies

- **Fault:** `bus dead` for the six joints of one limb: no orders, no answers and no stop message. Lasting for ever, and also for 30 ms only.
- **By hand:** all six let go at 20 ms and are held at 48 ms. A locked limb is what a whole-limb cut leaves behind, so expect about **22 of 76** falls under the rule "foot down, then stand". The computer must notice by itself: 100 ms was soon enough in ROBOTSTOP, which is 25 missed answers at 250 a second.
- **30 ms case:** the same, because the stop does not undo itself. A short dropout costs as much as a cut cable.
- **Would change our minds:** falls near 2 of 76, as with one joint.
- **Load:** heavy. **Priority:** first.

### F3. Torque order is not a number

- **Fault:** `host nan`: the torque in every order is NaN from one moment on. Angle and speed stay right. Second version: the angle is NaN.
- **Why it passes:** moteus's limiter tests "smaller than" and "larger than", and NaN passes both (`bldc_servo_control.h`, `LimitCode`). The [check of our current rules](../patches/current.md) found that two of our rules fall silent too. The watcher's "off its path" test is also a "larger than" test, so a NaN **angle** blinds it (`studies/watcher/watcher.c`, lines 40 and 58).
- **By hand, torque version:** we do not know what duty the chip makes of NaN. If it is 0, the windings are shorted and the arm sinks at about 3 rad/s, our simulated figure for a frozen drive. The watcher trips at 0.10 rad, after about 0.10 / 3 = 33 ms. The brake grips 28 ms later: 0.10 + 3 × 0.028 = 0.18 rad, or **74 mm** at the hand. A drive that refuses the order would lose only the 48 ms of a silent computer.
- **Would change our minds:** the drive stops itself within 1 ms.
- **Load:** light. **Priority:** first, with the repair (refuse any order that is not finite, in the computer and in the drive).

### F4. Planner dead, all joints hold still

- **Fault:** `host frozen plan`: angle stands still, speed 0, number runs on, for all 24 joints.
- **By hand:** joints standing near their plan look perfect to every watcher. A walking robot stops balancing. ROBOTSTOP's nearest row, "the other drives hold still", gave 56 of 76 falls, but one joint was broken there as well. Expect **about 50 of 76**, and no notice before the fall.
- **What would catch it:** the planner itself must write the number in each order, as [the protocol page](../orders/protocols.md) already asks.
- **Load:** heavy for the robot. One joint is already in WATCHMORE. **Priority:** second.

### F5. Loss that lasts longer than our runs

- **Fault:** `bus lost` at 5, 10, 30 and 50 %, for 10 minutes, at 250 and 500 orders a second. Add `bus burst`: nothing for 5, 15, 25 and 50 ms.
- **By hand:** a false stop needs 20 ms without an order: 10 lost in a row at 500 a second, 5 at 250. Rate = orders per second × (1 − p) × p^n.

| Loss p | Orders per second | One joint | 24 joints, if independent |
|---:|---:|---:|---:|
| 50 % | 500 | 500 × 0.5 × 0.5¹⁰ = 0.24 per s, one in 4 s | one in 0.2 s |
| 30 % | 500 | 500 × 0.7 × 5.9×10⁻⁶ = 0.0021 per s, one in 8 min | one in 20 s |
| 5 % | 500 | 5×10⁻¹¹ per s, never | never |
| 5 % | 250 | 250 × 0.95 × 3.1×10⁻⁷ = 7.4×10⁻⁵ per s, one in 3.7 h | **one in 9 min** |

- **Reading:** at 250 orders a second, the rate [FLEET](../../FLEET.md) advises for arms, the 20 ms permission is five times less forgiving in lost frames than it looks. Real loss comes in bursts, which is worse than this table.
- **Would change our minds:** simulated rates more than three times away from the table.
- **Load:** light. **Priority:** second.

### F6. Pause, then a burst of old orders

- **Fault:** `host pause` of 5, 10, 15, 25 and 50 ms, for all joints. Two versions afterwards: the plan goes on where it stopped, or it jumps to the clock. The missed orders arrive all at once.
- **By hand, under 20 ms:** the drive moves its target on with the last ordered speed. Error after 15 ms: ½ × 64 × 0.015² = 0.0072 rad, or **3 mm**. Expect no effect.
- **By hand, over 20 ms:** every joint stops together, which is F1 for a walking robot. The measured 9.4 ms plus one 2 ms period is 11.4 ms, so the margin is only **8.6 ms**. At 250 orders a second it is 6.6 ms.
- **By hand, with a 50 ms time-out instead:** a plan that follows the clock jumps by 6.25 × 0.05 = 0.31 rad, or **125 mm**. CAPSTONE already saw a restart whip the arm to 2.85 m/s.
- **Known already:** CAPSTONE stopped three of three healthy arms with a 20 ms pause and a 20 ms time-out.
- **Load:** light. **Priority:** second.

### F7. Two senders

- **Fault:** `bus second sender`: every other order comes from a stale program that asks for an angle 0.05 to 0.3 rad away, with its own valid permission.
- **By hand:** the drive settles halfway. At 0.2 rad that is 0.1 rad, or **40 mm**. The watcher compares with the newest order only, so its error jumps between +0.1 and −0.1 rad and sits right at its 0.10 rad limit. Below 0.2 rad expect **nobody to notice**.
- **What would catch it:** the number rule of WATCHMORE, because two counters interleave.
- **Load:** light. **Priority:** third. Until then: one program owns the bus, and service tools stay unplugged while power is on.

### F8. Two addresses swapped

- **Fault:** `drive wrong address`: two drives on a limb obey each other's orders from the start. Second version: one drive has fallen back to address 1.
- **By hand:** the computer and the watcher both round to the nearest motor turn at the start. One turn is 360° / 15 = 24° at the joint, so the rounding hides up to 12°, or 0.21 rad. The left-over is random between 0 and 0.21 rad, and the watcher trips above 0.065 rad. It should therefore catch about 1 − 0.065 / 0.21 = **69 %** as soon as it is armed, and the rest once the joints move.
- **Better:** check every drive's serial number against a list before any brake opens. That costs nothing and needs no simulation.
- **Doubled address:** two drives answer at the same moment with different content. We expect bus errors and F2, unverified.
- **Load:** light. **Priority:** third.

## What this page does not cover

- Likelihoods are judgement. No failure rate for any computer, adapter or cable was found.
- Hostile messages, radio links and the operator's own mistakes.
- Whether the robot simulation's falls match a real robot.
- The behaviour of the USB adapter when its own program hangs: we did not read its firmware.
