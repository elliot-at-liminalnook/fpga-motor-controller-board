# Fix list: what the code reviews change

**Hardware checks and bench steps on this page are proposals. None is an approved procedure, also after the listed repairs.**

**"Buy open moteus drives" survives every review. "Build two stop boards" and "15:1 gears" are the parts of the advice that could move.** Ten repairs decide that. They are on this first page. Do the small tests first: most cost minutes, and each has a hand answer.

- **Sources:** the 16 study reviews in this folder, their 16 second readings, and the 12 second readings of the tests in [tests](../tests/). Where two readers differ, the second one is used. This list was itself [read again](FIXLIST-REVIEW.md), and each point of that reading was checked in the code. See [Changed after review](#changed-after-review).
- **Nothing was run for this page.** Every "by hand" number is an estimate. All project numbers are our simulation. Nothing was measured on hardware.
- **No repair to the code has been made** (2026-12-23, 17:40 local time). One page, REVEINJOINT, was rewritten at 17:39 from new runs. A star (*) marks a line I opened for this page. Other line numbers come from the reviews and may move when files are edited.
- **Rule for every test below:** run it on the unrepaired code first. It must fail there. A test that passes with the bug in place proves nothing.
- **The joint simulation itself has its own list:** [code-joint/FIXLIST](../code-joint/FIXLIST.md), with [seven corrections to it](../code-joint/FIXLIST-REVIEW.md). Its shorter healthy stop (its F3) shifts "beyond a healthy stop" in every study that runs on that joint. Do F3 before any heavy rerun here.

Paths are relative to `independent/commercial/`. `S/` means `studies/`, and `fw/` means `studies/boardfirmware/fw/`. **Light** is a run of minutes. **Heavy** is a full table.

## The ten repairs that could change the advice

| # | Repair | Advice at stake | Small test first, with its hand answer | Rerun |
|---|---|---|---|---|
| 1 | **The plain relay gets help from the board it replaces.** `joint/cases/layers.py`* takes the boards away, but `joint/outside/boards.py:106-108`* still closes the brake for a planned stop | Whether to build stop boards at all. The main page has paused them because of this row | Relay row, "health wire stuck healthy": must be **not stopped**. Today it is stopped. By hand the relay fails at least 8 of 154, not 1 (see [below](#two-counts-for-the-relay)) | Heavy, with a relay delay of 0, 5 and 10 ms |
| 2 | **The board program turns a harmless pause into a reset and a branch cut.** `fw/decide.h:94`*, `:131`*, `:51`*, `:71`*; `fw/stopboard.c:121`*, `:163`*, `:204`* | "Build the two stop boards": neighbours would lose their hold | Joint 0.12 rad off for 3 ms, then the drive answers "stopped, code 66": must stay let go for 1 s. Today it resets at 46 to 49 ms. **Then let the angle flip by one count:** today it cuts at about 56 to 59 ms. With a perfectly still angle the test shows the reset but not the cut | Light, then one heavy check against false resets |
| 3 | **A runaway just after an ordinary stop stays hidden for up to 45 ms.** Two separate gates do this: `fw/decide.h:94`* after a planned stop, and `fw/stopboard.c:101`* after a pause by the watcher. Copies: `S/watcher/watcher.c:19`*, `S/watchmore/fit.py:28`* | Trust in the watcher | **Two tests.** (a) Planned stop at 0 ms, runaway from there: reset near 10 ms, hand about **54 mm**. As written, about 260 mm. (b) Pause for "off its path", then 5 ms later the drive pushes away at 3 rad/s: reset within 10 ms. Today none before 45 ms. Repairing one gate must leave the other test red | Heavy: 60 machines, planned stops while lifting |
| 4 | **The 15:1 gear was chosen without motor drag and without the drive's own 60 A limit.** `S/package/sweep.py:76`*, `:84`*, `S/legratio/sweep.py:54`*, `:70`* | "15:1 gears" for the legs, and PACKAGE's bad day at 14:1 | Friction 0, drag 0.165 N·m, 15:1, 17.28 N·m. With `rest` = 1: **1.317 N·m** at the motor, today 1.152. With `rest` = 0: still 1.152 | Light, PACKAGE and LEGRATIO together |
| 5 | **Revision E's alarm leaks onto the bus.** `S/reveinjoint/drive.py:40`*, `:47`*, `:52`*. The newest runs still have it | What custom hardware adds over a firmware rule | "Wired" drive, dead current sensor, health wire held healthy: no answer may carry a fault that the loop did not raise, **before or after the stop wire opens**. Today it carries code 400 | Heavy: the "wired" runs |
| 6 | **The weak-voltage fix is scored blind along the path,** and the outside watcher it is compared with reads speed 6.7% high. `S/watcher/study.py:213-220`*, `outside()` in `monitor.hpp` | "Both drives fix the weak wrong voltage" | Steady turn, called every 66.7 µs: speed ratio **1.000**. Today 1.067 | Distances: none, the rows are stored. Watcher: heavy |
| 7 | **The jump check misses slips of the angle sensor.** It saw 0 of 60 fair cases on the heavy joint. `S/guardpack/snap/guard/drivecheck.c:11`*, `S/guardpack/sim.py:59`* | Which additions to put in the drive | Step of 0.157 rad on a still motor: fault at step 10. A step of 0.020 rad: no fault | Heavy recount |
| 8 | **Leg heat counts only part of the motor current.** `S/wholeleg/study.py:49`*, `S/wholeleg/page.py:49`, `S/wholeleg/left_on.py:24` | "Wait a second before cutting the supply" | Wrong voltage of 0.2 of full, output stage ignores "off", reset broken. After the program says "off", turn the rotor on by 4.5° and lock it. Heat must equal the model's winding loss within 5%. **The old sum must come out near zero** (see [below](#why-the-leg-heat-test-needs-a-turned-rotor)) | Heavy |
| 9 | **The finger contest never mixed slow and fast current noise,** and one Revision E mode never ran. `S/showdown/tune.py:14`, `S/showdown/loop.cpp:105`* | Bought or custom finger drive | Revision E task with damping in the drive: must stop with error −12, not give a score | Light for the error, heavy for the noise |
| 10 | **The what-if study charges 28 mm that belongs to another failure, and credits a watcher whose stop is dead.** The watcher counts as 97.6% working even when neither the reset line nor its fix works. `S/shake/model.py:139`*, `:153`*, `:158`*; `S/shake/by_hand.py:47`*, `:50`* | "With free time it is close to a toss-up" | (a) Reset line dead, fix works: the added distance is **0 mm**. Today 28 mm, or 15 mm for an arm. (b) Reset line dead and fix dead: the runaway rate with a watcher **equals** the rate without one. Today it is lower | Light, about a minute |

**What I expect, by hand:**

1. **Relay:** still far better than nothing, and clearly worse than both boards. That would support building at least the watching board.
2. **Gear:** 15:1 stays, but with no margin on a bad day (−7% to about 0%, from +1%). The slow "easing" motion becomes probably needed. 12:1 on a bad day fails at 60 A. PACKAGE's own bad day at 14:1 goes too (table below).
3. **Free time:** the bought drive's lead grows from $1,677 to about $2,900 after repair 10. Two more upheld repairs come after that: a watcher that is switched off keeps its shorter distance, and finger points are not jobs. The first shrinks the lead, the second grows it. Nobody has worked out by how much. The paid-time answer stays near 94%.
4. **Fingers:** still open. The bought drive's noise limit falls from 6–8 mA to perhaps 4–6 mA.

### PACKAGE's bad day has no margin either

`S/package/passes.csv`* holds five bad-day passes for the heavy joint, all with M8325s and 9 cells. **With the largest drag, all five fail on motor heat.** The winding may carry 1.559 N·m on a bad day.

| Ratio | Rows | Torque now, N·m | Heat margin now | With 0.056 N·m of drag | With 0.165 N·m | Fails above, N·m |
|---|---:|---:|---:|---:|---:|---:|
| 14:1 | 2 | 1.530 | +2% | −2% | **−8%** | 0.03 |
| 14.5:1 | 2 | 1.478 | +6% | +2% | **−5%** | 0.08 |
| 15:1 | 1 | 1.428 | +9% | +5% | **−2%** | 0.13 |

- **The sum, for 14:1:** (17.28 × 1.193 + 0.811) / 14 = 1.530 N·m. With drag: 1.530 + 0.165 = 1.695. Then 1.559 / 1.695 = 0.92.
- **Why 15:1 differs from the −7% above:** PACKAGE assumes the friction of a one-stage gear. LEGRATIO uses a real two-stage gear, which rubs more.
- **`rest`** says how much of the friction the motor pays for at rest: 1 is all, 0 is none. Drag must be multiplied by it, like gear friction. Otherwise every eased row is charged wrongly.
- **Consequence:** 15:1 is still the better of the two ratios. Neither has a bad-day margin to rely on.
- **Confidence:** high for the code and the sums. Low for the true drag, which nobody has measured on this motor.

### Two counts for the relay

"8 or 15" and "8 to 29" answer different questions. Do not mix them.

- **8 or 15: who orders a planned stop?** 8 if the robot computer can make a healthy drive silence its health wire. 15 if nobody can.
- **8 to 29: did the motor really let go?** Up to 28 runs may be called "stopped" while the motor still pushes, plus the one already counted.
- **Nobody has combined the two.** The runs may overlap, so do not add them.
- **Decide first:** if `boards.py:107` is simply deleted, nobody carries out a planned stop. Let the robot computer order it, with the last angle in the order. An order without an angle crashes the recorder ([joint list](../code-joint/FIXLIST-REVIEW.md), point 2).

### Why the leg-heat test needs a turned rotor

Motor current has two parts. The **torque part** turns the motor. The **other part** only makes heat. The old code counts the torque part alone.

- **The first version of this list** asked for an angle error of 0.2. Taken as radians, the old code would pass: cos²(0.2) = 0.961, a miss of 3.9%.
- **The second reading** asked for a wrong voltage on a locked rotor. That can pass too. The fault puts its voltage fully on the torque part (`joint/cases/level1.py`*, `spoil`). If the rotor never moves, the current stays there and the old sum is right.
- **The bug shows when the rotor turns** while the voltage stands still. A quarter of an electrical turn is 90° / 20 pole pairs = 4.5° at the motor, or 0.3° at the joint. Then almost all the current is in the uncounted part.
- **Size to expect:** 0.2 × 0.95 × 37.8 V / 1.732 = 4.15 V. Dead time takes at most 0.84 V. That leaves 3.3 V, and 3.3 V / 0.027 to 0.035 Ω is about 95 to 120 A.
- **Confidence:** high, by reading. Not run.

### Just missed the ten

- **A healthy stop that cuts the supply.** With both brakes closed at the order, machine 1017 was reset at 96.4 ms and cut at 105.4 ms (`joint/outside/boards.py:127-129`). That is 1 of 20 machines, so up to 22% of machines cannot be ruled out. HOLDARM does not say so.
- **Time-out "hold where it is"** really pulls to the last order at full stiffness. PACKAGE recommends that setting.
- **Robot stop:** the 76 robots are now 23 falls, not 22, and lifting mixes arms with legs.
- **Leg gear and drive heat:** 8.5:1 fails the pessimistic case at the 60 A setting. Use 9:1 or more. 15:1 is safe here.
- **REVEINJOINT was scored again** while this list was being checked. The leak of repair 5 is in the new runs too.
- **Hardware day:** the bench script needs a guard around every action before anyone connects a motor. If the brake call itself fails, the stop is never sent.

## Correct now, no run needed

These come from stored rows or from reading. Each is a page edit.

| Page | Printed | Should say |
|---|---|---|
| WHERE-CUSTOM, WEAKOUT | worst 86 mm; within 4 mm | Worst 102.3 mm. "Within 4 mm" holds only from 12 to 50% of full voltage and only sideways from the path |
| WEAKOUT | 0 of 60 passed 10 mm (moteus rule) | 7 of 60 along the path; 3 of 60 between 12 and 50%. Revision E's newest: 0 of 60 |
| WEAKOUT line 111 | the current check at 2 times stopped 90 of 240 healthy machines in field weakening | 90 of 160 (56%). Alone at the higher setting 63 of 80. The leg motor has no result there |
| WHERE-CUSTOM line 16 | a firmware rule cannot see a dead current sensor | WATCHMORE estimates 8 of 8, but only with a 6 to 8 A limit. Say "not settled" |
| VIRTUALJOINT, STATUS | a relay does "nearly as well" as both boards | Withdraw. Its test got help |
| REVEINJOINT | "What the monitor and its sensors add": 35 better, 12 worse. "Who acts first" for the monitor without a cutoff: 185 and 331 | Mark both, and the cutoff rows that use the same runs, as **waiting for repair 5**. In 72 of the 776 stored "wired" rows the leaked code 400 is the first thing noticed. Do not print 159 and 361: they belong to the first scoring |
| WHOLELEG | none of 12 legs passed 40 A; up to 33 A; one second is short | Withdraw all three. By hand 7 hips, 8 knees and 11 ankles of 12 pass 40 A |
| WHOLELEG line 183 | a slipping gear or a brake that does not grip lets the foot travel up to 0.7 m too far | Withdraw. The score counted the healthy swing. Legs 103, 107 and 115 were 0.0 mm off the plan |
| SHOWDOWN lines 212–213 | the column with +8.0 and +7.9 | Withdraw it and its sentence. Those Revision E runs ended at their first step with error −12 and were scored as failures. Do not fill in +3.3 and +6.2: that only repeats another column |
| SHOWDOWN | limit 6 to 8 mA | Add "slow noise alone" |
| LEGRATIO | 0 of 240 joints stuck, about 1% | 0 of 60 that were at risk, so up to 5%. For 15:1: 0 of 12, up to 22% |
| LEGRATIO, PACKAGE | passes that need more than 60 A | Mark as failed: see the list under legratio |
| GUARDPACK | the list of what the old limit caught; "four tests we add" | The list comes from holding runs only. The heavy joint has three tests. Say that the false-stop count leaves out the maker's own rules |
| GUARDPACK | worst freeze distances | Print the stored `extra_mm` beside them. One run went 116 mm further |
| ROBOTSTOP | first falls 1.1 s and 1.3 s | 0.745 s (robot 19), 0.949 s and 0.958 s |
| ROBOTSTOP, main page | 22 of 76; 94 of 173; lifting 19 of 80 | 23 of 76; 96 of 173. Lifting mixes arms and legs: with a leg cut it is 19 of 44, with an arm cut 0 of 36 |
| ROBOTSTOP | falling robot 101 J | That describes fallen robots. Standing ones stay at or below 16.1 J |
| STEPPING | Revision E, one drive lets go: 8 of 24 | 12 cases, two robots each. Each joint was tried at one moment per side |
| STEPPING, PACKAGE | on time-out the drive holds where it is | It pulls to the last order |
| WATCHMORE | 18 newly noticed | 13 of the 18 are one planted fault. Without it: 131 falls to 126 of 288 |
| WATCHMORE | false drops at or below 0.3% | Per machine-hour. For 24 joints that allows one in about 14 h |
| LANDCATCH line 182 | the motor folds the leg another 35 to 76 mm before the brake grips | About 4 to 45 mm, and up to about 10 mm more while it stops |
| THERMAL line 3 | at 37.8 V, pessimistic, the drive cuts to 55 A | "55 to 60 A, undecided": the guess is 126.4 °C and cutting starts at 125.7 °C |
| THERMAL | hottest part within 1% | That is switch 5. Switch 0 is 30% high. Also print the hidden junctions, up to 176 °C |
| HOLDARM line 9 | bad runs 132 of 180, software alone 98 | The rule for arms that hang still is mixed: one fixed rule gives 138 and 102. Use a third label, "not held, came to rest by itself". 9 of 180 stands |
| HOLDARM | machines not used before | False for the healthy-work rows |
| BOARDFIRMWARE | a loaded joint nearly always resets; a shorted coil is seen at once | Practically every let-go resets; a short is seen after 0.6 s |
| STOPBOARD | 30 of 128 breaks found at the next start | These rest on a start test that the program does not have |

## Bugs copied into several studies

Repair every copy in the same change. Otherwise two pages will disagree and both will look tested.

| Bug | Copies | Right pattern |
|---|---|---|
| **End of a run judged badly** ("still", "stood", "up"). A slowly falling robot counts as standing | `S/robotstop/study.py:12` and `S/stepping/step.cpp:68`*; `S/robotpack/pack.cpp:86`* and `runs.py:44`; `S/stepping/__init__.py:223`; `S/wholeleg/study.py:66`; `S/holdarm/study.py:79-81` and `compare.py`; `S/landcatch/sim.c:100`, `model.py:113` | `S/recover/runs.py:49` also checks a lean of 10° |
| **Distance blind along the path** | `S/watcher/study.py:213-220`* (used by weakout); `S/guard/study.py:162` (used by guardpack); `S/holdarm/study.py:87` | Print both: off the path, and beyond a healthy stop |
| The opposite: healthy travel counted as error | `S/wholeleg/study.py:61-63` | `joint/cases/play.py:224-228` |
| **Freeze sends the measured angle without the gear twist** | `S/stepping/walk.hpp:73`*, `:112`*; `S/robotstop/plant.cpp:37`* calls it | The normal path, `walk.hpp:105` |
| **"Turning" from one count** | `fw/stopboard.c:204`*, `joint/outside/boards.py:139`* | Distance since the reset, not speed |
| **Our own stop wire counted as fresh bad news** | `fw/decide.h:94`*, `joint/outside/boards.py:120`* | Forgive code 66 after we opened the wire |
| **New alarms ignored for 45 ms, or for good** | `fw/stopboard.c:101`*, `S/watcher/watcher.c:19`*, `S/recover/card.c:21`*, `S/watchmore/fit.py:28`*, `boards.py:120`*. Frozen copies: `S/guard/snap/watcher.c:19`* and the `snap` folders of guardpack and falsestop* | Ignore only what the stop explains. The frozen copies are held by checksums: do not edit them quietly. Take a new copy and rerun, or say on the page that the old one is used |
| **Any fault code read as "drive stopped"** | `joint/drives.py:25` is repaired; `fw/stopboard.c:91`* and `S/boardfirmware/board.py:54` are not | Codes 96 to 106 are limits, not faults |
| **Torque current only** | `S/wholeleg/study.py:49`*, `page.py:49`, `left_on.py:24,29`; `joint/cases/backups.py:24`* | The winding loss the model already books (`copper` in `joint/drives.py:79`*), or the phase peak |
| **The drive's own 60 A setting ignored** | `S/package/sweep.py:84`*, which uses the board's 120 A from `S/package/heat.py:18`*; all of legratio, which calls it; `S/thermal/drive.py:89`* and `firmware.cpp:40-46` | One limit read from the settings file |
| **Motor drag missing** | `S/package/sweep.py:76`*; `S/legratio/sweep.py:54`*, `:70`*; the easing bench. Back-drive at `:71`* already has it, and so does the moving peak | Add it to holding and to the peak at rest, multiplied by `rest` |
| Torque lost at high current missing | `S/watchmore/quick.c:28`, `S/benchday/fits.py:101,109` | `half` in `S/gearing/catalog.py:39`* |
| Damping scaled by the root, not the ratio | `S/robotpack/pack.py:79`*, `S/recover/robot.py:78`* | |
| Feed-forward torque left on after a halt | `S/robotpack/pack.cpp:58`, `S/recover/plant.cpp:59` | |
| Cost study repeated by its own hand check | `S/shake/model.py` and `by_hand.py` share bugs 2, 3, 4, 5, 8 and A | A hand check must not copy the formula |
| **A version stamp that misses files** | robotstop `__init__.py:154`*, reveinjoint `run.py:22`, holdarm `study.py:34-52`, thermal `run.py:42-46,73-74`, watchmore `study.py:16`, landcatch `on_joint.py:47`, joint `report.py:43`, weakout and falsestop libraries; shake has none | `inputs()` in `joint/predict.py:26` |
| **Skipped tests look green.** `bin/check` prints only "Ran" | guards, holdarm, watchmore, weakout, virtualjoint, package | Print skips, and fail when a needed library is missing |
| Limits copied by hand | bare numbers in `fw/stopboard.c`, `decide.h`, `S/stopspec/walk.py`, `limits.json`; guardpack 15 against 20 kHz and 20 against 50 ms; motor constants in `S/landcatch/model.py:23` | One file, read by all |
| Shared random numbers | `S/shake/study.py:68`*, `S/guardpack/study.py:21`, `again.py:35,57`, robotpack noise and messages, `S/stepping/study.py:105` | One seed for each quantity |

## Order of work

1. **Page edits** in the table above. No run.
2. **Light tests of the ten,** in this order: 4, 10, 2, 9 (the error), 7 (the counter first), 6, 5. Run repair 4 over PACKAGE and LEGRATIO together, and print the margin for drag from 0.05 to 0.17 N·m. Commit each test while it still fails.
3. **The joint list's F3 and F7.** They change the yardstick and the relay.
4. **Then one heavy batch:** 1, 3, 5, 8, holdarm and watchmore together, on fresh machines. A rule that was changed must never be scored on the machines that showed the bug. REVEINJOINT's newest machines (47100 to 47107 for faults) are spent as well.
5. **Guardpack and weakout heavy counts.** They use their own older joint, so they can wait.
6. **Showdown and landcatch last.** Both need a full new search or scoring. Landcatch's inputs are frozen by a hash, so make all its changes at once.

## Study by study

"Correct now" items are in the table above and are not repeated. **Stands** means no reader found a reason to doubt it. It does not mean measured.

### boardfirmware (pages BOARDFIRMWARE, STOPBOARD) and the stop-board tests

- **Stands:** nobody but a person can restart the joint; the logic for start, stop and cut; the units; the checksum in 27 ms. No printed table is wrong, because no table tests a pause.
- **Wait:** "same stops as the model". It hardly tests the motion rules, because the drive's own errors 75 and 67 or a timer act first.

| Order | Repair | Test and hand answer | Run |
|---|---|---|---|
| 1 | Pause becomes reset (repair 2 above). Copy in `joint/outside/boards.py:120`* | Stays let go for 1 s | Light |
| 2 | One count reads as "turning": 0.00153 rad in 5 ms is 0.31 rad/s, limit 0.15. `fw/stopboard.c:204`*, `fw/decide.h:131`* | One-count flip in reset: no cut. 0.5 rad/s: cut | Light |
| 3 | A joint left unopened is reset after 10 s and cuts its neighbours. `fw/decide.h:51`* | 4 joints, open 3: no cut at 11 s | Light |
| 4 | Limit notes 96 to 106 taken for faults. `fw/stopboard.c:91`*, `:121`*, `S/boardfirmware/board.py:54` | Codes 96 to 106 in mode 10: no stop. Code 33: stop. Stored cost today: 382 mm instead of 36 mm on one machine at 43 A | Light |
| 5 | Hidden runaway (repair 3 above). `S/boardfirmware/prove.py:178` proves the bug as intended, so change it too | Reset near 10 ms | Heavy |
| 6 | One lost answer within 3 ms turns a let-go into a reset. `fw/decide.h:71`*, `fw/stopboard.c:203` | Drop one frame: still let go | Light |
| 7 | One sample over 0.5 A drops the main contactor. `fw/stopboard.c:163`*, `fw/decide.h:179` | One sample of 0.6 A: no drop. 5 ms: drop | Light |
| 8 | A forgotten joint is reset after 32.8 s (65,535 steps of 0.5 ms) | No reset at 33 s | Light |
| 9 | Unreadable orders switch rules off (`fw/stopboard.c:85`); clamp check has 0.1 V of room (`:164`); a coil short is not judged for 0.6 s (`:206`) | One planted case each | Light |

- **The risk in repair 5:** a healthy pause can need 23.3 N·m against 17.3 N·m of gravity, so only 6 N·m of room is left. Check it on planned stops while lifting.
- **Low priority:** poll counts shared by all joints (`fw/stopboard.c:83`, `:117`), `:133`, `:205`, and `fw/board_g474.c:83-93`.

### virtualjoint tests

- **Stands:** the comparison of drives, the 169 and 187 mm rows, 44 of 320.
- **Wait:** the relay row (1 of 154), and "both boards gone" (106, by hand up to about 120 to 127).
- **Three planted faults have no proof that they bite:** watcher limits far too large, force sensor frozen, force sensor dead. Add one test each that fails without the fault.
- **Repairs:** the relay, as item F7 of the joint list with its correction. The live tests skip when `build/joint/image/joint_x1.so` is missing: make that a failure.

### legratio and package

- **Stands:** 15:1 on an expected day; buying one real gear and testing it.
- **Stands as a current only:** the bad day at 15:1 needs 56.7 A, under the limit. That peak already includes drag. The pass itself does not stand, because of the heat at rest (repair 4).
- **Stands as a current only:** all 150 heavy-joint rows in PACKAGE's list are below 60 A. But 96 of the 150 have less than 10% margin, so they belong under "wait".
- **Wait:** every margin under about 10%, and all five bad-day passes of PACKAGE. By hand: U13II at 16:1 goes from 9% to −5%, U15II at 10:1 from 10% to −4%.
- **These printed passes need more than 60 A:**
  - 12:1 bad day, eased: 65.8 A, 8% short. 13:1 bad day, eased: 62.1 A, 3% short.
  - 10:1 and 9:1 on an expected load: 60.5 and 66.1 A.
  - 12:1 at a 54 N·m peak: 10% short. 15:1 and 14:1 with the lossy motor: about 64 and 70 A.
  - PACKAGE: 14:1 with the lossy motor (about 67 A), 12.5:1 at rest on a bad day (2% short), three 12:1 cooling rows. Its peak of 67.4 and 56.0 N·m becomes about 57 and 46.5 N·m.

| Order | Repair | Test and hand answer | Run |
|---|---|---|---|
| 1 | Motor drag (repair 4 above) | 1.317 N·m | Light |
| 2 | The 60 A setting, in `S/package/sweep.py` | Every printed pass needs at most `servo.max_current_A`. Set it to 50 A: passes must fail | Light |
| 3 | Rotor inertia is a guess: factor 0.30, makers show 0.25 to 0.43. `j_rule` in `S/gearing/catalog.py` | At 0.43: margin about −1%, 62 A | Light, print a range |
| 4 | Sticking friction added on top of friction. `S/legratio/ease.py:43`*, `bench/runner.cpp:97` | Factors 1.0, 1.3, 1.6: breakaway equals the factor times friction, within 5% | Heavy, new seeds |
| 5 | Sag after landing not reported. `S/legratio/ease.py:58-60`, `:78`, `:113` | 15:1 worst sag 10.7 mrad is printed | None |
| 6 | Landing gear too stiff, foot damping. `S/legratio/plant.py:26`, `:57` | 12:1: 450 to 600 N, not 746 N | Light |

- **PACKAGE only:** `settings.csv` does not say which gear ratio it is for. The 14:1 gains on a 15:1 joint give 459 N·m/rad. `spec.json` says 20 ms and one stop order where the page says otherwise. `--lock` renews the inputs without a rerun.
- **Not worth fixing alone:** second-stage loss of 2 against 1% (the true value is unknown, 1 to 10%), and `ease.c:37,48`.

### reveinjoint

**The page has a second scoring now** (`results/faults-confirmation.json`*, saved 17:35; page rewritten 17:39). The reviews describe the first one, kept in `results/earlier-joint/`. Our simulation, both times.

- **Stands, first scoring only:** the count of bad runs, and "52 better, 25 worse" as a count. The page itself now says that this lead did not come back: 23 better, 24 worse on new machines. No reviewer has checked the new tables yet.
- **Stands:** units and reading order.
- **Wait:** everything in "wired", the monitor without a cutoff. That includes "60 better, 12 worse" (first) and "35 better, 12 worse" (new), and the two rows on what the cutoff adds. In the first scoring about 86 of 640 runs were reset at about 3.5 ms instead of about 45 ms. The direction of the change is unknown.
- **The leak is still there:** code 400 is the first thing noticed in 72 "wired" rows of each scoring, out of 704 and 776. `drive.py` has not changed.
- **Second sensors were over-credited in the first scoring.** Of 52 wins, 24 came from Revision E's own sensors, 17 needed the second one, 9 came from the bare loop, and 2 were unexplained. Nobody has sorted the 23 new wins this way.
- **Repairs in order:** the leak, in `code()` itself (`S/reveinjoint/drive.py:40`*), because `:47`* reports it and `:52`* stores it when the stop wire opens. Return 400 only when the cutoff is fitted. Then: false alarm counted as notice (`run.py`, `joint/cases/play.py:223`); labels (`joint/cases/scoring.py:53,60`), a recount; the version stamp; alarms with no delay (`monitor.hpp:19,23`).
- **Not worth fixing:** `why.py:31` and `S/weakout/reve_now.c:84,89` are harmless. The tie rule in `table.py:33` is a wording point.

### weakout and watcher

- **Stands:** the ranking; both new rules notice a weak wrong voltage quickly.
- **Wait:** all outside-watcher numbers (41 of 960, 66 mm, 14 of 60). They are probably too harsh. Also the share of the credit given to Revision E: its hot case reads 134.3 mm, so its 53% lead "if only its fix works" may fall towards 21%.

| Order | Repair | Test and hand answer | Run |
|---|---|---|---|
| 1 | Print both distances. `S/weakout/joint.py:83`* | Machine 31025 at −5%: 102 mm | None |
| 2 | The live libraries were built from another draft | Library hash equals `build.json` | Light |
| 3 | Watcher speed 6.7% high: error up to 8.8 A of a 12 A limit | Ratio 1.000 | Light, then heavy |
| 4 | The falling joint uses another motor (`S/watcher/sim.py`), hiding 39 A where the leg motor would show 59 A | Planted fault on M8325s: about 59 A | Heavy |
| 5 | The believed-fault study has no healthy rows. The voltage rule did fire in 57 of its runs, by elimination | Healthy rows: 0 stops | Heavy |

- **Low priority:** `S/watcher/study.py:122` uses one acceleration for both gears; the voltage rule cannot be stacked on the combined patch, because its settings group is full at 16.

### guardpack and the guard tests

- **Stands:** buy the drives, the sum-of-currents card, the fault wire and the brake; the winding check sees a 46° slip above 2.8 rad/s; wire noise costs about 2.5 false stops per branch in 500 hours at the noise we made up.
- **Wait:** every row for the angle jump. It saw 0 of 60 fair cases on the heavy joint. One Revision E elbow run did stop on it, so "never" is too strong. Caught at once, the hand would be off by about the first half millisecond, not 15 to 37 mm.
- **Wait:** the worst freeze distances on the main page. By hand 53 mm becomes about 75 to 80, and 106 becomes about 125.
- **Repairs in order:**
  1. The false-stop counter takes a shortcut and believes 225 to 300 rad/s. `S/guardpack/snap/duty.cpp`. Without this, the next repair cannot be counted fairly. Light.
  2. The jump check: compare with the last good angle plus speed times time, with 0.025 rad of room. A 0.040 rad step (46°) is caught within 0.5 ms. A 0.020 rad step (23°) is still missed. `tests/test_guardpack.py` lines 70 and 86 demand the old behaviour and must change. Heavy recount.
  3. "Dry" runs were not dry: 47 of 460. `S/guardpack/tables.py:35`. Light.
- **Tests:** CURRENTCHECK's 30% claim (machine 2416, 137 mm, 88 A) has no live test. FALSESTOP's stop reason 31 cannot tell a pause from lost torque.
- **Not worth fixing alone:** `again.py:35`, `:69`.

### watchmore

- **Stands:** 58 to 11 mm and 56 to 20 ms for the faults it was built for.
- **Wait:** the friction warning. Its threshold of 2.2 times falls to about 1.9 with a hot motor. Also the "dead" and "stuck" columns of `S/watchmore/offline.py:33`, which lack the start angle.
- **Repairs in order:** deaf after the brake order (`S/watchmore/fit.py:28`*; wild torque 15 ms into a planned stop must be noticed; heavy). Torque lost at high current (`quick.c:28`; light, then heavy). Electrical angle (`offline.py:33`; light). No test covers the sign of the torque rule: 61 N·m below the plan must fire, 59 N·m never (light).
- **Low priority:** `runs.py:59` (8 ms at most), `fit.py:43-44`, and missing values in `rules.c:31,42`.

### wholeleg

- **Stands:** close the brake at the knee, keep balancing, cut later; the falls; the distances after a drive fault.
- **Wait:** "stood" against "rocked" for hip and ankle; every current and heat row. The real current may reach about 97 to 120 A, and heat 420 W instead of 42 W.
- **Repairs in order:** both current parts, also in `joint/cases/backups.py` (heavy). Swing score from the planned stop (`S/wholeleg/study.py:61-63`; light). "Stood" watched for 2.5 s (`study.py:66-68`; a rocking of ±1.1° every 2.2 s must never count as "stood"; light). Two more distances (`study.py:90,94`): 580 becomes about 480 mm.
- **Add one row now:** a healthy knee under full weight needs 50 to 60 A. The still-air limit is 40 A.

### showdown

- **Stands:** motor equations, signs, statistics; slow noise alone, 6 to 8 mA against a 3 mA Revision E; bought and custom tie on the other tasks.
- **Wait:** the limit for a real board; the 1 ms rows (−6.4); the size of the lead at 21 and 23 mA (+2.5, perhaps +1).
- **Repairs in order:** stop on error −12 (`loop.cpp:105`*, `show.py:97,98,112`, `extra.py:31`; light; `test_corrected_findings` locks the wrong value). Slow and fast noise together, with a new search for each drive (heavy). Damping set for the bought drive but lent to both, and readings 33 µs old (`loop.cpp:99-108`; heavy).
- **Refuted, do not do it:** raising the torque-axis limit by 14%.

### shake

- **Stands:** with paid time, "buy the open drive" wins about 94%. A full custom drive takes over only when our guesses are pushed about halfway to their worst for the bought drive.
- **Wait:** the free-time table (59, 21, 14, 6%) and the two "plus everything measurable" columns at 25 and 50% (15 and 10%, 13 and 78%).
- **Repairs, all light and in one change:** 28 mm (`model.py:139`*, `by_hand.py:47`*); no watcher credit when the stop is dead (`model.py:153,158`*, `by_hand.py:50`*); no shorter distance for a watcher that is switched off (`model.py:180-181`*, which leans toward the bought drive today); shared random numbers (`study.py:68`*); finger points times 0.817, so 13.1 becomes 10.7 (`model.py:71,85-86,165`); mixed plans (`model.py:235,248-249`); a wrong sign on the leg (`model.py:125-131`: 133.9 against 128.1 mm).
- **Do the first two together.** One alone tilts the result by $870 to $2,050, which is as large as the lead.
- **Tests:** the share tolerance of ±1.2 points would let a full custom drive's 0.7% vanish unseen.

### stepping

- **Stands:** moteus and Revision E tie; stiff soles matter most; put the foot down, then stand.
- **Wait:** "freeze every joint, 8 of 192"; walks with 5% message loss (23 of 24, by hand about 13 and 8).
- **Repairs in order:** gear twist in the freeze (`walk.hpp:73`*, `:112`*; 30 N·m on one joint must sag less than 2 mrad, today 21.5; light, then heavy with robotstop). The alarm that is used up before 2.5 s (`walk.hpp:72,113`). Rule 0 used for the loss row (`study.py:43`). "Finished" must check distance and heading (`__init__.py:223`).
- **Not worth fixing:** `tune.py:19`; the 73 against 70.1 wording needs only an edit.

### robotstop

- **Stands:** foot down, keep balancing, cut only the bad joint: 2 of 76. The 7.4 m/s head speed. Braking everything while stepping stays wrong (45 of 76, up to 47).
- **Wait:** the hold-still rows (gear twist); impact energy; the fastest-hand rows, which show the speed before the stop.
- **Repairs in order:** a falling robot counted as up: lean over 0.25 rad and faster than 0.3 m/s means "falling" (`study.py:12`, `:28-34`). Run it on the saved rows first: 22 becomes 23, 94 becomes 96. Then about 25 heavy runs of 8 s. Split arms and legs (`study.py:23`). Impact speed at most 5.65 m/s (`plant.cpp:53`). Hand time "about 0.2 s" becomes 0.06 to 0.08 s (`hand.py:36,44`).

### robotpack

- **Stands:** 12:1 fails the fast crouch on current.
- **Wait:** falls after a lost leg bus (6 of 12 becomes 3 to 6) and a frozen knee (8 to 9 of 12). The twist limit: 0.051 and 0.021 rad came from a fallen robot. Standing gives 0.045 and 0.0195, so say "no margin", not "over the limit".
- **Repairs in order:** judge falls with a lean of 10° (`pack.cpp:86`*, `runs.py:44`; light, on saved rows). Feed-forward left on after a halt, about 11 N·m or 1.6° (`pack.cpp:58`). Damping (`pack.py:79`*). A drive that knows its motor is weak (`pack.py:77`).
- **Do not reuse** robots 36 to 41 as fresh ones.

### holdarm

- **Stands:** a second gear with its own brake, both closed at the order; 9 of 180 bad runs with a broken part.
- **Wait:** "both brakes, no handover" is free of false trouble. Machine 1017 says otherwise. We do not know whether the old arrangement does the same.
- **Repairs in order:**
  1. The joint that is "still moving after the stop" (`joint/outside/boards.py:127-129`*). Keep machine 1017 as a small case: no reset and no cut. Light, then heavy with the joint's F3.
  2. A false "the arm sinks, the drive keeps it" in 15 runs, 5 of them with a broken coupling (`S/holdarm/hold.py:78`*, `:93`*). Replay the 15. Light.
  3. Labels (`study.py:79-89`) and the 50 ms yardstick (`compare.py:45`). Springs and counterweights that seem to hold 9 and 28 of 300 arms should hold 0. Light.
  4. A dead brake of 3.3 to 4.8 N·m can pass the test (`hold.py:71-89`). Heavy.
- **Edits:** "peak" is a 95% value (`compare.py:57`). "Saves the arm" is the drive holding on in 17 of 20.

### landcatch

- **Stands:** a 46 mm stop block, tied windings, and a brake only for holding.
- **Wait:** end forces with the bought TS35-19 block: it pushes 1,545 and 2,209 N, more than the bare stop at 1,286 and 1,721 N. Rows that ended while still moving.
- **Repairs in one change, then one full scoring:** folding distance (`gait.py:14-17,32`, and the test at line 140 that asserts 35 and 76); one force column hides faults (`page.py:23,58`); "ended still" (`sim.c:100`, `model.py:113`); energy taken in against energy kept (`sim.c:97`); "either" instead of "worst" (`page.py:17`: 183 becomes 185, 4 becomes 5, 133 becomes 137).
- **Low priority:** speed labels, `sim.c:53`, `:78`.

### thermal

- **Stands:** 15:1 is safe, about 98 °C against a cut at 121.8 °C. 30 A at standstill with the fan in the expected case.
- **Wait:** 8.5:1, and any hold on a drive whose thermistor reads cold. An error of 2.3 K/W would cut the pessimistic 30 A hold to about 12 A.
- **Repairs in order:** the limit moves with the 60 A setting (`S/thermal/drive.py:89`*, `firmware.cpp:40-46`; 57.4 A at 115.8 °C; light). Print junctions in every row and mark any above 150 °C (`run.py:132-133`; none). Our switch 0 is 30% off the maker's fit; decide first whether our junction is too hot or the thermistor too cold (light). A rerun test for the cooling and gear tables (light).
- **Not worth fixing alone:** a 4.7% copper error (`parts.py:67-80`), `firmware.cpp:43`.

### benchday

- **Stands:** every published count. These bugs matter on the day someone connects real hardware.
- **Repairs before any hardware, all light:**
  1. Guard every action on its own (`hardware.py:54-57`*). An error in the middle of a step is already caught: the code closes the brake, sends the stop and keeps the readings. **The gap is line 56:** if the brake call fails, the stop is never sent and the readings are lost. Test: make `coil(False)` raise, first once, then always. The drive must first be told to damp the arm, then to stop. The readings must come back, with a warning that the brake may be open. Sending the stop at once is not enough: with an open brake a raised arm would swing.
  2. The bench sends "no limit" where the rehearsal sends −1 (`hardware.py:40`). Test: both send the same bytes.
  3. An old "silence" result survives a new run, and lifting is still allowed (`kit.py:57-79`). Test: a new kit has no permission.
  4. Trips and missing readings still print "advice stands" (`judge.py:131-159`). Test: an empty file says "no answer".
  5. The rest angle is ignored: 0.116 rad reads 5.5% low (`fits.py:80`).
- **Low priority:** `fits.py:101,109` (4%), `inductance.py:19`. A changed rule needs new hidden machines.

### The main page's own test

- **21 of 25 guarded sentences can go stale** without a red test. The stop advice (2, 22 and 45 of 76), the reach warning, and four safety warnings have no guard at all: no loaded joint is cleared, a helper is needed for the debug probe, do not buy the battery yet, and 840 A in a short.
- **The leg sentence gives one cause for two misses.** The 3% miss is battery voltage at speed. The 28% miss is motor heat.

## Bugs not worth fixing

- **Harmless today:** `S/reveinjoint/why.py:31`, `S/weakout/reve_now.c:84,89`, `S/legratio/ease.c:37,48`, `S/stepping/tune.py:19`.
- **Smaller than our guesses:** 2 against 1% gear loss, 4.7% copper, 4% brake torque, 8 ms in watchmore.
- **Only for a study that is run again anyway:** speed labels in landcatch, empty moves in shake (6 of 110), poll counts in the board program.

## Four experiments that need code

| Question | Why it matters | Method | By hand | Would change our minds | Load | Priority |
|---|---|---|---|---|---|---|
| Is a plain relay enough? | Whether to build any stop board | Relay row without board help, the robot computer orders the planned stop, delay 0, 5, 10 ms, 154 runs, fresh machines | 8 to 29 bad; six or more extra at 10 ms | 3 or fewer bad at 10 ms | Heavy | 1 |
| What does an unpowered leg motor's drag cost? | 15:1 margin | On hardware: turn one bare motor slowly by hand with a small force gauge, leads open, nothing connected | 0.06 to 0.17 N·m | Below 0.05: 15:1 keeps its thin pass, because only 0.052 N·m fits | Hardware | 1 |
| Does "wired" still help without the leak? | Custom hardware against a firmware rule | Repair the leak, rerun the wired rows on fresh machines | Resets at about 45 ms, not 3.5 | The gain over the bare loop is gone: no longer better on most machines (today 6 of 7 better, none worse) | Heavy | 2 |
| How much slow noise can a finger bear when fast noise is there too? | Bought or custom finger drive | Slow 2 to 8 mA with fast 14 to 47 mA, a new search for each drive | Limit 4 to 6 mA | Limit stays at 6 or more | Heavy | 2 |

## What this page does not cover

- **I did not check the studies again.** I merged reviews and opened the starred lines. The rest rests on two readers who only read code.
- **Most "stands" lines were not tested a third time.** The second reading of this list counted rows for robotstop, holdarm, weakout, shake, boardfirmware, legratio, package and reveinjoint. It did not check virtualjoint, guardpack, watchmore, wholeleg, showdown, stepping, robotpack, landcatch, thermal or benchday's counts.
- **No repair is proven.** A repair can break something else. That is why each starts with a small test.
- **Studies without a review** (among them watcher, guard, falsestop, currentcheck, faultwire, recover, smoothfinger and schedule) may hold the same copied bugs. Search them for the patterns in the copy table first.

## Changed after review

The [second reading](FIXLIST-REVIEW.md) confirmed all ten faults and asked for corrections. I opened the code for each disputed point (2026-12-23, 17:39 to 17:43 local time). Reading, text counts and hand sums only. Nothing was run.

| Point | Ruling | What changed here |
|---|---|---|
| Repair 8: the test cannot see the bug | **Right, but its own replacement can miss it too.** The planted voltage lies on the counted part of the current | New test with a turned rotor, and a section that explains it |
| Repair 10: the watcher bug was written backwards | **Right** (`model.py:158`, `by_hand.py:50`) | Sentence turned round, second test, one missing repair added |
| Repair 4 also takes PACKAGE's bad day | **Right.** All five rows found and worked out again. I get −2% for 15:1, not −3% | New table; `rest` = 1 in the test; line 84 instead of 73-82 |
| Repair 3: two gates, one test | **Right** | Two tests. One more copy found: `S/recover/card.c:21` |
| Repair 2: the cut needs a movement of one count | **Right** (`fw/stopboard.c:204`) | Added to the test |
| Repair 1: two counts answer two questions | **Right** | Own section. The stop order goes to the robot computer |
| Repair 5: `drive.py:52` keeps the code as well | **Right** | Repair `code()` itself |
| Repair 7: "never" is too strong | **Right** | "0 of 60 fair cases" |
| REVEINJOINT has newer data | **Right, and it moved again.** The page was rewritten at 17:39 with the new rows, so this list's two edits for it no longer apply | Both edits withdrawn. New row: mark "wired" as waiting |
| Found while checking: the drag card said "below 0.06" | Only 0.052 N·m fits on a bad day ([legratio-REVIEW](legratio-REVIEW.md)) | Now "below 0.05" |
| PACKAGE's 150 passes | **Right.** I count 96 of 150 under 10% too | Reworded |
| Benchday's first test would pass today | **Right.** But "the stop must still go out" is not enough with an open brake | Test asks for damping first, then the stop |
| "Run each test on the unrepaired code first" | **Accepted** | Now a rule at the top |

**Still open:** the true motor drag, the size of the free-time lead after all repairs, the relay's combined count, and the direction in which the leak moves the "wired" results. Only a measurement or a run can settle them.
