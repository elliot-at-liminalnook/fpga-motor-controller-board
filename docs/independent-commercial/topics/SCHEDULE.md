# Buying first still saves about three years, but a tested arm takes nearly three years, not 19 months

**At 15 hours a week, a tested two-joint arm takes about 33 months with bought moteus drives and about 70 with Revision E.** Eight trials in ten fall between 24 and 53 months, and between 52 and 95. Moteus was first in 97% of trials. In the other 3%, the bought drive's stop could not be made to work.

**We first said 19 and 53 months. That was too low for both.** It charged moteus for one of the two stop boards and for none of our firmware work. It charged Revision E for no stop board at all.

**Most of the moteus time is our own board design, not the drive.** Without our two stop boards the arm would take about 13 months. Such an arm has nothing outside the drive to stop it.

**"Tested arm" does not mean safe.** It has brakes and end stops, and its stop passed our fault tests. **Nobody may be under it or within its reach while it has power.**

**Start with moteus, and design a custom motor controller only if a test shows the need.** On time alone, starting custom now makes sense only if you are already about 90% sure you will need it.

Every month, hour and dollar here is an **estimate**. Nothing was bought, built or measured. You have not told us your weekly hours, so 15 is our guess. Every trial assumes Revision E works in the end. Recounted 2026-12-22 14:01 UTC.

## Time

Months from today at 15 hours a week. The first figure is the middle of 4,000 trials. Brackets hold eight trials in ten.

| Route | First moving joint | Tested two-joint arm | 24 joints |
|---|---:|---:|---:|
| Bought closed actuators and our stop boards | 3 (2–4) | 28 (20–44) | 37 (27–54) |
| Bought moteus, our firmware and stop boards | 3 (2–4) | 33 (24–53) | 43 (33–64) |
| Changed copy of open moteus | 10 (7–14) | 46 (34–64) | 68 (54–89) |
| Revision E, all custom | 18 (13–26) | 70 (52–95) | 99 (77–129) |
| moteus first, custom only if tests demand it | 3 (2–4) | 33 (24–53) | 49 (35–112) |
| Certified torque-off drives and our stop boards | 3 (2–4) | 26 (19–40) | – |

- **Changed copy** means our own version of the open moteus x1 board, with a stop input added.
- **24 joints** means built, wired and checked. Walking, robot software and the frame are left out. The certified row stops at the arm, because we did not design a whole robot around those drives.
- **No route here is shown to meet the 7 ms arm limit** in [MARKET.md](../MARKET.md). Our watcher alone needs [about 15 ms](MINCUSTOM.md) by hand, and 9 to 65 ms in [simulation](../PROTECTION.md), to notice a fault. That limit is ours, not yours.

**Your weekly hours matter most.** Middle results in months, as first joint / tested arm / 24 joints:

| Route | 8 hours a week | 15 | 30 |
|---|---:|---:|---:|
| Bought closed actuators and our stop boards | 4 / 49 / 65 | 3 / 28 / 37 | 2 / 16 / 21 |
| Bought moteus, our firmware and stop boards | 5 / 59 / 76 | 3 / 33 / 43 | 2 / 18 / 24 |
| Changed copy of open moteus | 17 / 83 / 122 | 10 / 46 / 68 | 6 / 25 / 38 |
| Revision E, all custom | 33 / 128 / 180 | 18 / 70 / 99 | 10 / 37 / 54 |
| moteus first, custom only if tests demand it | 5 / 59 / 87 | 3 / 33 / 49 | 2 / 18 / 28 |
| Certified torque-off drives and our stop boards | 5 / 46 / – | 3 / 26 / – | 2 / 14 / – |

**Closed drives get there sooner than moteus.** This is the share of trials in which each route finishes first, at 15 hours a week. At 8 and 30 hours no share moves by more than about 5 points.

| Route | Tested arm, all routes | Tested arm, open boards only | 24 joints |
|---|---:|---:|---:|
| Bought closed actuators and our stop boards | 29% | – | 100% |
| Bought moteus, our firmware and stop boards | 0% | 94% | 0% |
| Changed copy of open moteus | 0% | 6% | 0% |
| Revision E, all custom | 0% | 0% | 0% |
| Certified torque-off drives and our stop boards | 71% | – | – |

- **Why closed drives lead:** we cannot add checks to their firmware, so we charge no hours for it. That also means fewer faults are noticed. A certified drive has its own stop input, which saves part of the logic board.
- **Why we still suggest moteus:** you asked for open hardware and a drive you can simulate. By this count that choice costs about 5 to 7 months to the arm.
- **The first moving joint** comes first with a closed actuator in 78% of trials. Moteus and the certified route share the rest, because both start on the same bought drive.

## What every route now pays for

| Work | Hours, likely (range) | Who pays |
|---|---:|---|
| Practice in the free test environment, before buying | 60 (20–200) | Every route |
| Logic board: watches the joints, holds the brakes and drives off | 445 (233–1,004) | Actuators and moteus in full. **60% for a drive with its own stop input:** Revision E, a changed copy, certified drives |
| Branch board: fuse, supply switch and clamp | 162 (84–383) | Every route, in full |
| Our own checks in the drive's firmware | 150 (60–400) | Moteus and a changed copy. Revision E's own 600 hours of firmware already hold them. Closed drives cannot take them |

Sources: [stop board](STOPBOARD.md) for both boards, [what-if study](SHAKE.md) for the 60%, and [open hardware](../OPEN-HARDWARE.md) for practice and firmware. All four are judgment. A replaced stop board costs 45% of its hours again. With replacements and unlucky draws, the middle trial charges about 790 hours for a full logic board and 310 for the branch board.

**What each correction does,** in middle months to a tested arm at 15 hours a week:

| Count | Moteus | Revision E |
|---|---:|---:|
| As first published | 18.7 | 53.4 |
| Both stop boards, counted alike | 28.2 | 68.9 |
| And our firmware | 31.2 | 68.9 |
| And practice first (**now**) | **32.8** | **70.3** |
| A reviewer's sum: this study's older board hours, firmware, no practice | 31.3 | 71.6 |

The reviewer reported 32.8 and 73. Our rebuild of that sum gives 31 and 72. We did not see the reviewer's script, so we cannot say which job order made the difference.

## What runs in parallel

- **You do one job at a time.** That sets the date: about 30 of the 33 moteus months are your own work.
- **Deliveries run beside your work.** While the logic board is being made, you design the branch board or build the arm.
- **Only about 2 months are pure waiting,** on either route. A cleverer order of jobs could save no more than that in the middle trial.
- **Revision E's stop boards start once its own board turns a motor.** Starting them earlier could delay that first motion.
- **Practice comes first and nothing is ordered until it is done.** Practising while the first parcel is on its way would save a few weeks.
- **A helper or paid design work** would shorten this. We did not count either.

**Fast design helps Revision E's first motion more than its arm.** If software cut design work to a tenth, its first motion would drop from 18 months to about 8. Its arm would still take about 44, against 23 for moteus. Delivery, soldering, bring-up and fault tests remain.

**These months include trouble.** If every input took its likely value and no board needed replacing, the arm would take about 18 months and 1,130 hours with moteus, and 40 months and 2,560 hours with Revision E. A sum of likely hours by hand, as on our first pages, lands near that lower figure.

## Money, work and board replacements

Middle of 4,000 trials, from today.

| Route | Work to tested arm | Cash to tested arm | Work to 24 joints | Cash to 24 joints | Any board replaced | Motor board replaced |
|---|---:|---:|---:|---:|---:|---:|
| Bought closed actuators and our stop boards | 1,600 h | $7,900 | 2,100 h | $28,000 | 80% | 0% |
| Bought moteus, our firmware and stop boards | 1,900 h | $8,700 | 2,500 h | $31,000 | 80% | 0% |
| Changed copy of open moteus | 2,800 h | $12,000 | 4,000 h | $41,000 | 92% | 57% |
| Revision E, all custom | 4,400 h | $15,000 | 6,000 h | $48,000 | 96% | 78% |
| moteus first, custom only if tests demand it | 2,000 h | $8,800 | 2,800 h | $33,000 | 84% | 20% |
| Certified torque-off drives and our stop boards | 1,500 h | $9,900 | – | – | 80% | 0% |

- **Cash rose** because every route now orders two stop boards, and most trials replace at least one. If nothing needs replacing, the moteus arm costs about $5,200 and Revision E's about $6,600.
- **Time is the real stake.** Before the first result from real hardware you spend about $430 and 100 hours with moteus, most of it practice. With Revision E it is about $3,200 and 1,000 hours.
- **24 joints** includes the [architecture study](../ARCHITECTURE.md)'s robot parts.
- These figures leave out emissions testing, certification and years of support.

## If you turn out to need custom anyway

| | Effect of starting with moteus on 24 joints |
|---|---|
| Custom proves necessary | About 6 months later (from level to 15 later) |
| Custom proves unnecessary | About 55 months sooner (38–79) |

- **Our model puts the chance of needing custom at 20–25%,** mostly from judgment.
- **The bought stop can fail too.** We allow a 16% chance that both ways of stopping a drive fail on the bench. The time to try a smaller fix is included. In about 3% of trials that fix fails as well, and the moteus arm has no working stop. We count those as losses.
- **Check pin 2 first.** The arm drive we priced, moteus-r4.11, has a maker's drawing that [labels the reset pin ground](MINCUSTOM.md). The board files say reset. A meter settles it.

## What certified drives buy you

A certified torque-off input still works when the drive's program has frozen. It does not notice the fault.

- **With our stop boards,** the arm takes about 26 months and $9,900. That may be too much: a simpler detector could be quicker, but nobody has designed one.
- **With nothing watching,** two joints could move after about 11 months and $4,800. That is not a tested arm.
- **Only the Novanta Everest** is shown to have both the speed and the current for this arm, of the certified drives with a public price. We priced the ready-to-use version at $798. The $645 version needs a carrier board. We have not checked that either fits the motor.

## Will the first board work?

**Plan to replace it.** We counted public design histories:

| Kind of board | First version replaced |
|---|---:|
| New open designs | 4 of 4 |
| Boards developed from an earlier working one | at least 2 of 4 |

- **The second row is a lower limit.** Makers often publish files only at release, so earlier versions can be hidden.
- **A simple board is not a safe bet.** The nearest open match to our stop board is the mjbots power_dist. Its [error list](https://github.com/mjbots/power_dist/blob/main/hw/power_dist/ERRATA) says version 1 had a reversed input connector, a wrong processor pinout and wrong resistors.
- **Experts are fast, but still repeat.** The first moteus board turned a motor 16 days after it was ordered. Version r4.3 went to the factory 16 months and six versions later.
- **Each round takes time.** The middle gap between versions was 8.4 weeks. For a beginner at 15 hours a week, we estimate 14.
- A [2021 trade article](https://iconnect007.com/article/125926/cutting-respins-journey-to-the-singlespin-pcb/125929/design) quotes an average of 2.9 replacements for circuit-board projects of all kinds. We did not find the original study.

Eight boards are few, and seven came from one maker. This is not a failure rate for beginners.

## What this project's own history says

Counted at `e77d0b5`:

- **Design work goes very fast here.** There were 801 commits on 15 days, within 27 calendar days.
- **Both routed boards were stopped by our own review.** Each showed voltages above a transistor's rating in some simulated stress or fault cases.
- **All ten release gates are still open.** By our reading, seven need real hardware. An eighth, V9, is mostly design checks plus a factory's sign-off.

## What you lose by buying

| Value | moteus | Closed actuators | Can you get it back? |
|---|---|---|---|
| Openness | Little. Firmware and board files are open | Most of it. We found no firmware source for RobStride | Publish your stop board, joints, tests and data |
| Knowledge | Power-stage and current-sensing design | The same, plus motor and gear integration | Partly. The stop board teaches layout, protection and fault testing |
| Something different to sell | The motor drive itself | The drive and the actuator | We found no product that offers [an outside stop for cheap drives or fault records matched across joints](../MARKET.md) |
| Control of supply | You depend on a company that leans on one developer | You depend on a closed one | Hold spares. The project's older custom card [uses the same scarce chips](SUPPLY.md). Revision E now plans another processor (`docs/rev-e/SOURCING.md` at `0eab4fde`) |
| Profit at volume | **None for Revision E's card as costed** | None found at likely prices | See below |

**Only an imagined leaner card could pay.** The [supply study](SUPPLY.md) gives it a likely saving of $369 a robot, from a $661 loss to a $1,236 gain. Our studies put the break-even at roughly 900 to 1,250 robots, or never. Two special cases come sooner: about 340 robots with the larger x1 drive on every arm joint, and about 525 if only the drive buyer holds spares.

## Why a reasonable owner might still choose custom

1. **Learning power electronics is the goal,** not the robot. Then the extra hours are the point.
2. **The controller is the product.** A robot builder can buy a drive. A controller company cannot build its name on someone else's.
3. **A test shows a need that no bought drive or small fix meets.**
4. **Someone experienced joins, or you can work full time.** With every custom task at its shortest and only 30% of boards replaced, Revision E's arm takes about 35 months against 32. Moteus is still first in 73% of trials.
5. **You expect about a thousand robots,** with a leaner card than the one planned, and can pay for support.

If the reason is 1 or 2, still buy one drive first. It gives you a working reference, and most of the bench kit carries over.

## A staged plan

Test names and limits come from [MEASURE.md](../MEASURE.md). Follow its safety steps. Each stage needs your decision, and nothing has been ordered.

| Gate | What you do | Added cash | Added work | Go on if |
|---|---|---:|---:|---|
| 0 | Practise in the test environment. Write down how fast a joint must stop, how far it may move and what it lifts | $0 | about 60 h | You have three numbers |
| 1 | Buy one moteus **c1** and basic supplies. Run **noise**, with no motor | $298 | 12 h | You can command it, read it and switch it off |
| 2 | Add a small motor and an oscilloscope. Run **latency**, **cut**, **freeze** and **touch**. **Do not run freeze alone** | $790 | 57 h, plus a helper | Each reason for custom is dropped, or has a small fix to try |
| 3 | Add our repaired checks to the drive's firmware, on a bare board and then an unloaded motor. **They are not cleared for a loaded joint** ([safety review](PATCHREVIEW.md)). Then build the logic board, then the branch board. If the reset line failed, or you need certification, add certified drives | $194 for a spare drive and probe, about $900 and $1,300 per board order, plus about $1,600 for two certified drives | about 150 h of firmware, 445 to 545 h for the logic board and 162 to 202 h for the [branch board](STOPBOARD.md) | It stops a frozen drive within your gate 0 limit, every time |
| 4 | **Not before the firmware is cleared for a loaded joint.** Build the two-joint arm. Repeat **cut** and **freeze** on it | rest of about $8,700 | rest of about 1,900 h | It holds and stops a load, with nobody in reach |
| 5 | Build one limb of about eight joints | not priced | not priced | A month of use brings no unexplained stop |
| 6 | Build all 24 | rest of about $31,000 | rest of about 2,500 h | – |

- **Freeze needs someone who has used a debug probe on a motor drive.** MEASURE.md says so. You have not named such a person. Finding or paying one is not in our time or cost.
- **Gate 1 buys a c1, not an n1.** *Corrected on 2026-12-22*. The fingertip question turns on the c1's current noise, and an n1 does not tell you that ([decision study](SHAKE.md)). With the c1, gates 1 and 2 come to $1,088. For later tests on larger motors, plan on an n1. The tables above were not rerun.
- **Gates 3 and 4 were corrected on 2026-12-23.** They did not say that our firmware may not yet run on a loaded joint. Our hours do not include clearing it.
- **Gate 1 cannot settle buy or build.** Gate 2 is the first that can, and only for one small joint.
- MEASURE.md stays at or below 24 V. **Gate 4 needs its own safety review** before any higher voltage.

**Start custom work only if all four are true:**

1. A named reason failed its test.
2. The smaller fix in MEASURE.md also failed.
3. The failure repeats on an arm-size joint.
4. No drive on sale meets that one number.

Then build the least hardware that meets it, not all of Revision E.

## Replaced numbers

These were published before the recount. Do not use them. `counts=OLD` in the model gives them back exactly, and a test checks it.

| Route | First moving joint | "Safe" arm, now "tested" | 24 joints | Work to arm | Cash to arm |
|---|---:|---:|---:|---:|---:|
| Actuators, branch card only | 1.2 | 17 (11–31) | 26 (19–40) | 950 h | $5,300 |
| moteus, logic board only | 1.6 | 19 (13–35) | 29 (22–46) | 1,000 h | $5,000 |
| Changed copy, logic board only | 8.4 | 37 (27–58) | 60 (46–84) | 2,200 h | $8,200 |
| Revision E, no stop board | 17 | 53 (38–77) | 83 (63–110) | 3,300 h | $8,700 |
| moteus first, then custom if needed | 1.6 | 19 (13–34) | 34 (24–96) | 1,100 h | $5,100 |
| Certified drives, logic board only | 1.6 | 19 (14–32) | – | 1,100 h | $6,400 |

## What the first review changed

An independent reviewer raised nine objections on 2026-12-21. We checked each against its source. Months in this table are the replaced ones.

| Objection | Result |
|---|---|
| The certified arm at 9 months had nothing to notice a fault, and drives too slow for the arm | Accepted. It became 19 months, with Everest drives, and is now 26 |
| "15 hours a week" sat above results for about 17 | Accepted. All headline results now use exactly 15 |
| Hours charged were far above the earlier estimates, and replacements were counted differently for the two boards | Accepted. Both boards now count replacements inside the estimate. The hours charged are shown below |
| $650 a robot belongs to an imagined card | Accepted. Corrected prices have since cut it to $369 |
| The moteus route could not fail | Accepted for the stop. **Not applied to sensing and reaction speed,** because those affect how well the arm works, not whether it stops. Their fixes stay after the arm |
| The count of first boards included later versions and a six-week-old one | Accepted. ODrive v3.0 is left out because its first commit already holds a v2 design |
| Fast design work was not shown for first motion | Accepted. Shown above |
| The stop board's share was understated | Partly. It was 60%, then 55%. With both boards it is now 62% |
| The freeze test needs a helper | Accepted |

## Reproduce

From `independent/commercial`:

```
bin/light python3 -B -m studies.schedule.history --verify
bin/light python3 -B -m studies.schedule.model
bin/light python3 -B -m unittest tests.test_schedule
```

Results are in [results.json](../../../independent/commercial/studies/schedule/results.json) and [history.json](../../../independent/commercial/studies/schedule/history.json). Inputs are in [params.csv](../../../independent/commercial/studies/schedule/params.csv). Board dates, with commit numbers, are in [revisions.csv](../../../independent/commercial/studies/schedule/revisions.csv) and [lines.csv](../../../independent/commercial/studies/schedule/lines.csv).

## What this does not show

- **That the absolute months are right.** Most inputs are our judgment. The order is firmer: moteus beat Revision E to the arm in at least 96% of trials in every single change we tried.
- **That the hours match the earlier estimates.** Middle trials charge about 4,000 hours for Revision E's card, against the project's 2,500. They charge about 790 and 310 for the two stop boards, against STOPBOARD's 545 and 202. Skewed ranges and a beginner's pace add the rest. Both grow about 1.5 to 1.6 times, so this moves the months more than the order.
- **That a custom controller would meet a need that moteus fails.** We assume it does, which favours custom.
- **That the 60% is right.** At 30% Revision E's arm takes 66 months, and at 100% it takes 76.
- **That no work is counted twice.** The stop board's fault tests and the arm's own stop checks may overlap by a few dozen hours, on every route.
- **That a certified drive fits.** That row is quickest to the arm only if the Everest suits the motor. We have not checked. An actuator can only be cut off by its branch, not one joint at a time.
- **The quickest possible stop.** The board hours assume a finished design. A hand-wired version for one arm could take less.
- **An exact work plan.** The model finishes each job before starting another, which can add a few weeks. See [what runs in parallel](#what-runs-in-parallel).
- **Anything about** illness, lost interest, injury, rework of the arm's mechanics, future tariffs or paid help.
