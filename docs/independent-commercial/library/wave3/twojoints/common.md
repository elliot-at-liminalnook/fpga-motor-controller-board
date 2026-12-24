# One cause that stops many joints together

> **Status after the reviews: partly overtaken.** [SECOND](SECOND.md) and [REPORT](REPORT.md) hold where they differ. Fallen for now: a separate "orders gone" state, and calling the present rule wrong. No run shows fewer falls. The 20 ms permission stays. The 128 mm of sum 3 is for the virtual joint, not for a real arm. Spot and Digit do cut power, after a controlled stop.

**When orders or supply fail for many joints at once, no joint should go limp, be reset or lose its supply just because the orders stopped. A healthy drive should slow down on a path agreed beforehand, hold, and hand its load to the brake. Our present rules do the opposite: let go at 20 ms, reset at 23 ms, cut the supply at 33 ms.**

That is enough for a robot that stands, crouches or holds a load. **It does not save a robot in mid step.** There, freezing every joint fells it too. Only something that still balances, or an overhead support, helps.

*2026-12-23. Reading and hand sums only. Nothing was run, built or measured here. "Our simulation" means stored results of this project. Neighbouring pages: one bad joint in an arm (armstop), and the robot hitting itself (selfhit).*

## The answer: what each joint does alone

A joint can judge three things without help: do orders arrive, is my drive healthy, is my supply good?

| What the joint sees | Likely shared cause | What it does alone | What it must not do |
|---|---|---|---|
| Orders missing for less than 20 ms | Computer paused, bus noise | Go on at the last ordered speed (it does today) | Stop |
| Orders gone, drive healthy, supply good | Computer or limb bus dead | Slow down on the stored path, hold, close the brake **while the drive still holds**, then hand over | Go limp, reset, cut the branch |
| Supply under 20 V for less than 3 ms | A short on another branch | Nothing. Record it | Close the brake |
| Supply under the limit for longer | Battery empty, connector out, contactor open | Close the brake at once. The drive holds until its supply is gone | Wait for an order, or let go first |
| Supply far too high | Battery refuses charge **and** all clamps dead | The drives let go, the brakes close. Nothing better exists | Rely on it. Test every clamp at each start |
| Drive unhealthy as well | Not shared, or two faults | As today: brake and reset together | Hold on |
| Settings missing, damaged or outside the board's own limits | One wrong file for all drives | Refuse to open the brake | Start "for now" with defaults |
| Orders or supply come back | Computer or battery restarted | Stay stopped, brake closed, until a person starts the robot | Resume |

**The brake is a parking brake here, not the first reaction.** It needs 24 to 32 ms. In that time a healthy drive can do better than nothing.

**What no joint can do alone:** put a foot down, or notice that all joints got the same wrong order.

## What it would change in our design

1. **Give "orders gone" its own answer.** Today the permission runs out, the drive lets go and the health wire goes quiet. Our drive patch does that on purpose: a time-out is not in its list of healthy states (`joint/image/combined/joint.patch:1130-1134`). The board then sees a dead drive, resets it and cuts the branch. Orders missing while the health wire still pulses should start a planned stop. This needs a change in the drive (hold after the permission ends, keep pulsing) **and** in the board (a state "no orders, drive well").
2. **Choose one time-out for the whole project.** Three pages use 20, 30 and 50 ms. They cannot all be loaded together (contradiction 1).
3. **Store two stopping paths, not one.** Legs need the slow path of RECOVER so that both sides match. A loaded arm needs a hard one. With the leg path the hand of an arm at top speed would run on about 0.7 m (sum 3).
4. **Put an end on the hold.** Proposal: brake ordered by 0.3 s, handover finished by 0.6 s. Design decision, no source. The board ends it at once if the health wire stops or the joint leaves the stored path.
5. **Keep the 3 ms wait for low supply** (B8, B10 and B15 in [NEWFAULTS](../../failures/NEWFAULTS.md)). By hand it costs about 2 mm of drop. A false stop of all joints in mid step costs a robot.
6. **Compare settings with limits that do not come from the same file.** A checksum finds a damaged file. It passes a wrong file 24 times out of 24.
7. **Load new settings or firmware into one joint first,** then one limb, then all. Never into all joints before one has moved a load.
8. **For stepping: overhead support in every test,** and later a second small computer with its own supply and its own way to the leg drives. No joint rule replaces it.

None of this argues for a custom motor drive. It needs changed drive firmware, which an open drive allows.

## Order of events in our design today

Times from the last good order or the fault, for one heavy joint. Sources: our simulation unless marked "hand".

| Time | Computer dead, all 24 joints | One limb's bus dead, 6 joints | Battery gone, all joints |
|---:|---|---|---|
| 0 | Drives go on at the last speed | The same, 6 joints | Drives live on their capacitors and on falling loads |
| about 8 to 10 ms | Nobody has noticed | The computer can count 4 to 5 missing answers (hand, 500 orders a second) | A holding joint may still look normal |
| 19 to 20 ms | **Permission ends. Every drive lets go.** Brake ordered | The same for 6 joints | |
| 23 ms | Board resets the drive | Same | |
| 27 ms, 331 ms at worst | | | Watcher notices the low supply |
| 31 to 35 ms | **Board cuts the supply branch** | Same, for that limb | |
| about 48 ms | Brakes grip (hand: 20 + 28) | Same | Brakes grip 24 to 32 ms after the notice |
| Afterwards | A statue. Nobody balances. A computer that comes back finds all drives off | A locked limb. The computer balances with the rest | A statue |

Sources: [part 11, review](../../failures/part-11-REVIEW.md) (19.9, 22.9 and 33.4 ms in one stored run; cut in 32 of 32), [fault table](../../../../../independent/commercial/joint/cases/results/level1-confirmation.md) lines 47 and 58.

**One joint cannot show the harm.** On the test joint this counts as 16 good stops out of 16.

## Findings

**1. A humanoid maker had this fault, and changed its stop because of it.**
- Value: with the earlier external safety controller, communication trouble could make the robot fall. The maker then added a "Category 1" stop: first a controlled stop, then power off. It also acts when communication is lost.
- Source: Agility Robotics, [Built for the Real World](https://agilityrobotics.com/content/built-for-the-real-world).
- Type: vendor claim. No count, no times. Confidence: high that the maker says it, medium for how well it works.
- Affects: `topics/STOPBOARD.md`, `topics/VIRTUALJOINT.md`.

**2. A real walking robot reached a balanced standstill in all 12 trials after its safety link was cut.**
- Value: four ways of cutting the link, three trials each, 0.5 to 1.3 s to a stable stand, no fall. By hand, 12 of 12 still allows about 26 % failures (95 % limits: 0.025^(1/12) = 0.74).
- **The balancing program stayed alive.** This is a lost stop signal, not a dead computer. The authors say that freezing at once on one foot is generally not feasible.
- Source: [arXiv 2608.02809](https://arxiv.org/pdf/2608.02809), experiment section, scenario S6, and the passage on mid-step demands. Robot: Unitree G1 EDU.
- Type: measured, few trials. Confidence: medium.
- Affects: `topics/ROBOTSTOP.md`. It supports a second balancing computer, not a joint rule.

**3. In our own runs, holding beats braking and letting go when a drive loses its orders.**
- Value: one leg drive loses the bus in mid step. With the best body rule 229 of 288 trials stayed up when the drive slowed down and held (mode 10), 139 when it only braked the motion (mode 12), 111 when it went limp (mode 0).
- Source: [STEPPING](../../../topics/STEPPING.md) lines 274 to 283. Six robots, so the trials are not independent.
- Type: our simulation. Confidence: medium. **The mechanical brake was not part of this comparison.**
- Affects: `topics/VIRTUALJOINT.md`, permission of 20 ms, which makes the drive let go.

**4. The nearest thing to a dead computer has been simulated, in a crouch. An agreed path did best.**
- Value: all four limbs lose the bus while the robot crouches fast. 9 of 12 stayed up without an agreed path, 12 of 12 with it. One leg lost while rising: 5 of 12 against 12 of 12. Braking everything at once in the fast crouch: 8 of 8 fell.
- The path: go on 30 ms at the last speed, slow the knee by 25 rad/s² and all others by 12.5, keep the last torque, close the brakes once still, after 0.25 s.
- Source: [RECOVER](../../../topics/RECOVER.md) lines 236 to 250 and 379.
- Type: our simulation. Confidence: medium for one leg. Low for four limbs, since 9 against 12 of 12 may be chance. The 8 of 8 used older settings and was not stored.
- Affects: `library/failures/NEWFAULTS.md` card N26, which does not test this path.

**5. In mid step no rule for the joints alone works.**
- Value: all brakes at once: 45 of 76 fell. The other drives hold still: 56 of 76 fell, or 61 with only the bad joint cut. An older controller: 8 of 192 stayed up when every joint froze.
- Source: [ROBOTSTOP](../../../topics/ROBOTSTOP.md), table "rules"; [STEPPING](../../../topics/STEPPING.md) line 264.
- Type: our simulation, with one joint broken as well. A dead computer alone in mid step was never run. Confidence: high for the direction, low for the exact share.
- Affects: `RECOMMENDATION.md`. Overhead support is a requirement, not a comfort.

**6. Shared supply dips have stopped legged robots.**
- Value, first case: on the small open quadruped Solo12, motors stopped after fast moves until the power was switched off and on. A reply names a supply drop: the driver boards reset under 8 V. For high jumps that group fed front and hind legs from two supplies.
- Value, second case: another Solo12 lost its internal data link at high current. More supply voltage (32 V) helped, and the author blamed wire resistance.
- Source: ODRI forum, [thread 335](https://odri.discourse.group/t/motors-stop-working-after-a-fast-movement/335) and [thread 632](https://odri.discourse.group/t/spi-failure-when-commanding-large-currents/632). **Seen only as search extracts. The site did not open.**
- Type: user reports. Confidence: medium that it happened, low for the causes.
- Affects: `topics/PACKAGE.md`, and the wiring rule "keep each leg on its own branch".

**7. A jumping robot measured how deep a dip can be.**
- Value: a 1 m table jump drew 4.5 kW at peak for about 0.25 s. The 58.8 V battery sagged by up to 20 V. The team also raised the limits in the battery's protection board, from 4,640 W for 23 ms to 7,356 W for 80 ms.
- Source: [arXiv 2602.22118](https://arxiv.org/html/2602.22118), "Electronics". The paper reports no reset.
- Type: measured. Confidence: medium, read through a page summary.
- Affects: `library/battery/`. Our pack has no protection board chosen yet. One that trips is a shared cause that stops all 24 joints.

**8. Our battery cannot feed all heavy joints at their peak. The dip would collapse.**
- Value: with 45 mΩ and an empty pack resting at 26.1 V, at most 3.8 kW can be drawn, about four heavy joints at 956 W. The 20 V rule of every board would trip at 2.7 kW, under three joints (sum 1).
- **Against this worry:** the hardest stored motion drew 41.6 A, a dip of only 1.9 V ([battery count](../../battery/SECOND.md)). The joints peak together only if something makes them, such as catching a fall or chasing a plan that jumped after a pause.
- Type: estimate by hand. 45 mΩ is itself an estimate. Confidence: medium.
- Affects: `topics/PACKAGE.md`. It sets no total power limit. The maker's `servo.max_power_W` could give one.

**9. The stop board gives up long before the drive does.**
- Value: the board's rule is 20 V. The maker's minimum for the x1 is 10 V. The gate driver chip of this family reports low supply at 8.0 to 8.8 V, after 10 µs. The program's own limit is 4 V.
- Source: [stopboard.c](../../../../../independent/commercial/studies/boardfirmware/fw/stopboard.c), `b.live`; `vendor/moteus/docs/reference/hardware.md`, "Electrical Limits"; TI SLVSDY6A p. 15 (DRV8353 family); `vendor/moteus/fw/bldc_servo_control.h`, `bus_V < 4.0f`.
- Type: code reading and maker's specification. Confidence: high for each number. Which chip version the x1 carries was not checked again here.
- Meaning: the order is right for a dying battery, because the brake must close while the drive still holds. It is wrong for a dip of 1 or 2 ms, because every board acts at once on one reading.
- Affects: `library/failures/NEWFAULTS.md` B8, B10, B15.

**10. After a real dip, the drives do not come back by themselves.**
- Value: a gate driver fault puts the drive in the fault state (code 33). A new motion order is ignored there. A stop order must come first. The time-out state is locked in the same way.
- Source: `vendor/moteus/fw/bldc_servo_control.h`, `ISR_MaybeChangeMode`; `docs/troubleshooting/gate-driver-faults.md`; `docs/troubleshooting/timeout-mode-11.md`.
- Type: code reading. Confidence: high.
- Meaning: good for safety. But 24 joints then wait for one computer, which may have restarted too.
- Affects: `topics/RESETSTOP.md`.

**11. One wrong setting brought down aircraft that carried two batteries.**
- Value: four UK accidents with one drone type between 9 July and 26 October 2018. One bit in the battery's settings switched off a correction. Batteries at 22.5 V reported 100 % charge, which normally means 26.3 V. In the case described, the low-voltage warning came 9 s before the end and landing began 3 s later. All motors stopped at 20 m height.
- The first repair did not reach every battery, because a flag was not set. The lasting repair added a **second estimate, made in the aircraft,** that acts when the two differ by more than 10 %.
- Source: UK AAIB, [Bulletin 11/2019, EW/G2018/09/04](https://assets.publishing.service.gov.uk/media/5f46290fd3bf7f699e93e8e3/DJI_Matrice_210_UAS_040918_11-19.pdf), pp. 69 to 73.
- Type: measured, from accident records. Confidence: high.
- Meaning: two equal parts with equal settings are one part. The cure was a different witness, not another copy.
- Affects: `library/patches/service.md`, `library/battery/`.

**12. Equal programs started together can fail together.**
- Value: a counter in the generator controllers of the Boeing 787 overflows after 248 days of power. Four units switched on together would all shut down at the same moment. Boeing found it in the laboratory. The interim cure was to switch power off at least every 120 days.
- Source: FAA [AD 2015-09-07](https://ad.easa.europa.eu/blob/2015-09-07_superseded.pdf/AD_US-2015-09-07_1), "Discussion" and paragraph (g).
- Type: regulator's finding. Confidence: high. No flight was lost to it according to this text.
- For us: the stop board's microsecond counter turns over every 2³² µs = 71.6 minutes, on all boards switched on together. The draft program has code for this (`stopboard.c`, health wire age and `old_edge`), and `SB_PLANT_EDGE` removes a part of that code on purpose for a test in `tests/test_boardfirmware.py`. We did not run it. The moteus millisecond counter turns over after about 50 days (`millisecond_timer.h`).
- Affects: `topics/BOARDFIRMWARE.md`. Keep that test.

**13. Well-tested settings had to be changed at a contest, perhaps because of the battery.**
- Value: one team had to change several long-stable parameters slightly at the DARPA finals. It suspects its first run on battery power. Three teams had bugs that long testing had missed and that caused falls or poor results.
- The same team lost communication for at least six minutes. Its lesson: program a behaviour that starts by itself when the link is gone.
- Source: Atkeson and others, [What Happened at the DARPA Robotics Challenge](http://chenggang-liu.com/publications/jfr-what.pdf), section 2.2 (PDF p. 2), "Software engineering" (p. 4), "Be ready for the worst case" (p. 11).
- Type: user report. Confidence: high that it happened, low for the battery as cause.
- Affects: `library/support/sequence.md`. Repeat the first tests on the battery, not only on a bench supply.

**14. Makers do not agree on what a joint does when orders stop.**

| Robot or drive | When orders stop | Source |
|---|---|---|
| moteus, as delivered | After 0.1 s: mode 12, damps the motion with limited torque | `bldc_servo_structs.h:644, 654`; `configuration.md` |
| moteus, mode 10 | Slows to zero, then holds its position | `configuration.md`, `servo.timeout_mode` |
| Deep Robotics Lite3, four legs | After 1 s the robot's own controller takes over and damps | [maker's page](https://github.com/DeepRoboticsLab/Lite3_MotionSDK) |
| AgiBot X2, humanoid | **No time-out.** The last command stays | [maker's manual, 5.1.9](https://x2-aimdk.agibot.com/en/latest/Interface/control_mod/joint_control.html) |
| Honda patent | Each joint predicts the next order from its past orders | [US 6377013](https://patents.google.com/patent/US6377013B2/en) |
| UBTech patent, supply lost | Widen the stance, lower the body, stop after for example 3 s | [US 10059393](https://patents.google.com/patent/US10059393B2/en) |
| KUKA patent, supply lost | Brake along the path, on stored and returned energy | [US 6356806](https://patents.google.com/patent/US6356806B1/en) |

- Type: maker's documentation, code reading, patents. A patent shows an idea, not that it works. Confidence: high for the wording.
- Meaning: **in what we read, none of the seven resets a healthy drive or cuts its supply because orders stopped.** The two supply-loss patents both use the drives to slow or lower the robot. This is a small, hand-picked list.
- Affects: `topics/STOPBOARD.md`, rules 1 and 4.

**15. A jump after the link returns is a hazard of its own.**
- Value: when the link returns, the ordered angle can jump. One patent softens the joint for a time that grows with the size of the jump.
- Source: [US 7148645](https://patents.google.com/patent/US7148645B2/en). Our own [part 11](../../failures/part-11.md) sums the same effect to 125 mm after 50 ms.
- Type: patent, and our estimate. Confidence: high for the mechanism.
- Affects: the restart rule. After a stop, the plan must start from the measured angles.

**16. Dead clamps are one more cause that switches everything off.**
- Value: with the battery cut off and all four clamps dead, all 24 simulated drives let go. With one dead clamp the voltage stayed at 41.0 V, because the others help.
- Source: [ROBOTPACK](../../../topics/ROBOTPACK.md) lines 143 to 155.
- Type: our simulation. Confidence: medium.
- Meaning: the clamps back each other up only through the shared line. A dead one stays hidden until the last one dies.
- Affects: the start test in `topics/STOPBOARD.md`.

## Hand sums

**1. Largest power from the battery.** A source with voltage E and resistance R gives at most E² / 4R.
- Empty: 26.1² / (4 × 0.045) = 681 / 0.18 = **3,784 W**. Divided by 956 W: 4.0 joints.
- At the 20 V rule: (26.1 − 20) / 0.045 = 136 A. 136 A × 20 V = **2,711 W**, or 2.8 joints.
- Full: 37.8² / 0.18 = 7,938 W, or 8.3 joints. There are eight heavy joints.
- Stored worst motion: 41.6 A × 0.045 Ω = 1.9 V.
- 26.1 V and 956 W are from the [battery report](../../battery/REPORT.md), finding 1. 45 mΩ is from [SHORT](../../../topics/SHORT.md).

**2. Is 20 V early enough for the brake?** A holding joint with 1.2 mF beside it (assumed in `ARCHITECTURE.md:224`) that draws 12 W (our guess):
- From 20 V down to 10 V: ½ × 0.0012 × (400 − 100) = 0.18 J. 0.18 / 12 = **15 ms**.
- From 24.8 V: 0.31 J, or **26 ms**.
- The brake needs up to 32 ms. So a 20 V trip leaves 32 − 15 = 17 ms without hold.
- Drop: gravity gives 56 rad/s². ½ × 56 × 0.017² = 0.008 rad. Speed 0.95 rad/s. Stopping at 139 rad/s² adds 0.003 rad. 0.011 rad × 0.4 m = **about 5 mm**.
- With a 3 ms wait: 20 ms without hold, 0.0112 + 0.0045 = 0.016 rad, **about 6 mm**.
- A joint drawing 300 W empties the same capacitor in 0.6 ms. Then the whole brake time counts, about 16 mm from rest, more when moving.

**3. Which stopping path suits an arm?** Top speed 6.25 rad/s, hand 0.4 m out.

| Path | Before slowing | While slowing | Hand moves in all |
|---|---:|---:|---:|
| Leg path of RECOVER: 30 ms, then 12.5 rad/s² | 0.19 rad | 6.25² / 25 = 1.56 rad | **700 mm** |
| PACKAGE setting: 50 ms, then 100 rad/s² | 0.31 rad | 6.25² / 200 = 0.195 rad | **203 mm** |
| 20 ms, then 100 rad/s² | 0.125 rad | 0.195 rad | **128 mm** |
| Today: 20 ms, limp, brake | - | - | 115 to 148 mm (our simulation) |

- Torque for 100 rad/s² while lowering: 0.308 × 100 + 17.3 = 48 N·m. At 0.083 × 15 = 1.245 N·m/A that is 39 A, under the 60 A limit.
- **So the hard path gains no distance on one arm.** It removes the 28 ms without hold, the reset and the cut.
- Slowing part alone with the leg path: 1.56 × 0.4 = 625 mm.

## Evidence against this proposal

- **For a single arm the present rule is as good** (sum 3), and it needs nothing from a drive that may be the culprit.
- **A drive that holds without orders is a drive nobody commands.** If its program is subtly wrong, it now pushes for 0.3 s instead of 20 ms. The board's motion rules are then the only guard, and they need the stored path to compare with.
- **More states mean more mistakes.** A rule that acts only when the computer dies is hardly ever exercised.
- **The path must be the same in drive, board and computer.** That is a new shared setting, and so a new shared cause.
- **The best evidence for the path comes from crouching,** and 12 against 9 of 12 is thin.
- **A 50 ms time-out already exists in PACKAGE.** Loading only the maker's settings, without our permission, comes close to this proposal and costs nothing. That was not compared.

## Contradictions with our pages

| No. | File and line | It says | What the source says |
|---|---|---|---|
| 1 | `topics/VIRTUALJOINT.md:22`; `topics/PACKAGE.md:140-141`; `topics/RECOVER.md:238` | Let go after 20 ms. Hold after 50 ms, because 20 ms stopped healthy arms. Go on for 30 ms, then slow down | They exclude each other. With the permission loaded, neither of the other two ever acts |
| 2 | `library/failures/part-11.md:7` | None of our 97 faults plays a shared failure | True for that list. But RECOVER line 250 ran "the host has died" on 12 robots, and [WHOLELEG](../../../topics/WHOLELEG.md) line 111 ran a silent computer and a lost battery on 12 legs |
| 3 | `library/failures/part-11.md:86`, NEWFAULTS N26 | Compares braking, holding and a second computer | The agreed path of RECOVER is missing. It is the only joint-level answer with support |
| 4 | `library/debates/stop-near-people-FINAL.md:18` | Balance program silent: close the brakes. "Not simulated" | In a fast crouch, braking everything at once felled 8 of 8 (RECOVER line 379). Close them after slowing down |
| 5 | `topics/STEPPING.md:283` against `topics/VIRTUALJOINT.md:22` | Keep the time-out on "hold"; limp loses far more | The permission makes the drive go limp |
| 6 | `topics/VIRTUALJOINT.md`, first table | "Messages" and "Supply" are mostly good stops | Right for one joint. The page should say that a shared cause turns 24 good stops into a statue |

We changed none of these files.

## What remains unknown

- **How often any shared fault happens.** No rate was found for a robot's computer, bus or battery.
- **A published fall of a legged robot after one limb's bus or all orders were lost,** with times. Six web searches on this found makers' statements and forum posts, not a record.
- **A published case of one wrong settings file loaded into all joints of a legged robot.** One search. Drones and aircraft were the nearest.
- What a dead computer does to our robot in mid step, without a broken joint.
- Whether the stored leg path is safe from every pose, or only in the crouch where it was tried.
- The true battery resistance, and the low-voltage and over-current limits of its protection board.
- Whether the computer survives the dip that the drives survive. No page we searched names its supply.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

**C1. Dead computer: four answers.** Extends N26.
- Question: which joint rule keeps the robot up when all orders stop?
- Why: it decides whether the drive or the brake acts first.
- Method: robot model, all 24 joints lose orders at one random moment. Standing, slow crouch, fast crouch, lifting, stepping. (a) today's rule with the cut; (b) brake at once, no cut; (c) agreed path, then brake; (d) maker's mode 10 at 50 ms, then brake.
- By hand: standing 0 falls for all. Fast crouch: (a) and (b) mostly fall, (c) 0 to 3 of 12. Stepping: 45 or more of 76 for all.
- Would change our minds: (a) as good as (c) in the fast crouch, or (d) as good as (c).
- Load: heavy. Priority: 1.

**C2. "Orders gone" as a planned stop, one joint.**
- Question: does the new state hurt the single joint?
- Method: virtual joint, computer silent, random moment and top speed. Drive slows at 100 rad/s², brake closes when still, then handover. Repeat with a frozen motor sensor, a frozen program and a weak brake during the hold.
- By hand: 128 mm at top speed against 131 today. No reset, no cut. With a second fault inside the hold, up to 0.3 s longer push.
- Would change our minds: any second fault that moves the hand over 25 mm further than today.
- Load: light. Priority: 1.

**C3. Dip on every joint at once.** Extends N31.
- Question: how long and how deep a dip stops nobody?
- Method: battery model with 45 mΩ. Dips to 19, 15 and 11 V for 0.3, 1, 2, 5 and 10 ms, for all boards together, with rules B8, B10 and B15 on and off.
- By hand: with the rules no stop up to 2 ms. At 5 ms all brakes close. The drives work on down to 10 V.
- Would change our minds: any drive that trips above 10 V.
- Load: light. Priority: 2.

**C4. Many joints peak together.**
- Question: can a common event make the dip of finding 8?
- Method: robot model with a constant-power battery model. A computer pause of 15 ms, then a plan that jumps to the clock. Also a 10 N·s push. Log total battery current at 26.1 V rest.
- By hand: collapse needs over 3.8 kW. We expect well under 2 kW, since stored motions peak at 41.6 A, about 1 kW.
- Would change our minds: over 2.7 kW. Then a total power limit is needed.
- Load: heavy. Priority: 2.

**C5. The same wrong settings in all drives.**
- Question: which wrong values pass every check?
- Method: paper first. For each setting in PACKAGE list: wrong by 10 times, wrong sign, factory value. Mark who would notice: drive, board, computer or nobody. Then run only the "nobody" rows on one joint.
- By hand: factory values pass every checksum if the file itself is wrong. A time-out of "never" shows only when the computer dies.
- Would change our minds: no row says "nobody". Then separate limits in the board are not needed.
- Load: light. Priority: 2.

**C6. Dip test on the bench.**
- Question: at what voltage and time do a real drive, board and computer give up?
- Method: motor without load, no arm, brake coil on a fixture. A programmable supply makes the dips of C3. Nobody touches the joint while power is on. The owner decides whether and when.
- By hand: drive fault near 8.3 V, board at 20 V, computer unknown.
- Would change our minds: the computer restarts before the drives stop. Then it needs its own supply first.
- Load: hardware. Priority: 3.

## Sources opened

| Source | What we read |
|---|---|
| [Agility Robotics article](https://agilityrobotics.com/content/built-for-the-real-world) | Stop category, safety controller, lost communication. Through a page summary |
| [arXiv 2608.02809](https://arxiv.org/pdf/2608.02809) | Extracts of the text: stop architecture, experiments, mid-step limits |
| [arXiv 2602.22118](https://arxiv.org/html/2602.22118) | Electronics section, through a page summary. The last sixth of the page was not read |
| [AAIB Bulletin 11/2019](https://assets.publishing.service.gov.uk/media/5f46290fd3bf7f699e93e8e3/DJI_Matrice_210_UAS_040918_11-19.pdf) | pp. 69 to 73, text |
| [FAA AD 2015-09-07](https://ad.easa.europa.eu/blob/2015-09-07_superseded.pdf/AD_US-2015-09-07_1) | The passages on the counter, the four units and the 120 days |
| [Atkeson and others](http://chenggang-liu.com/publications/jfr-what.pdf) | Passages on settings, bugs, error detection and lost communication |
| Patents [US 6377013](https://patents.google.com/patent/US6377013B2/en), [US 7148645](https://patents.google.com/patent/US7148645B2/en), [US 10059393](https://patents.google.com/patent/US10059393B2/en), [US 6356806](https://patents.google.com/patent/US6356806B1/en) | Page summaries of the descriptions |
| [AgiBot X2 manual](https://x2-aimdk.agibot.com/en/latest/Interface/control_mod/joint_control.html), [Lite3 page](https://github.com/DeepRoboticsLab/Lite3_MotionSDK) | The passages on lost commands, through page summaries |
| [Boston Dynamics E-Stop page](https://dev.bostondynamics.com/docs/concepts/estop_service) | It offers "sit, then cut power" beside "cut". It does not say which one a missed check-in causes, so we did not use it |
| TI SLVSDY6A (`docs/datasheets/drv8353.pdf`) | p. 15, low-supply limits |
| moteus source and manual, pinned copy | Files named in findings 9, 10, 12 and 14 |
| Project pages | VIRTUALJOINT and ROBOTSTOP in full. Parts of HOLDARM, NEWFAULTS, part 11 and its review, RECOVER, STEPPING, WHOLELEG, ROBOTPACK, PACKAGE, STOPBOARD, SHORT, the battery pages, the debate verdict and the small stop board specification |

**Could not be opened:** both ODRI forum threads (search extracts only), the Skydio notice on a power-board fault (refused; a news page says motor drivers failed, rarely in flight, so it was not used as a finding), the SINTEF report A26922 on common causes (not found at its address), a heise article on the same Agility robot, and the Rainbow Robotics and Fourier stop pages.
