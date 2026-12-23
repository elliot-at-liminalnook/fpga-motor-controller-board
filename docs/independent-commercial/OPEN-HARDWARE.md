# You can open the hardware one layer at a time, but the best-measured printed gearbox has no licence

**Start with a stock moteus drive, then take over the firmware, a stop board and finally the drive.** Each step has a gate, and a program refuses to skip one. The first real joint with its test bench costs about $1,490 and 97 hours from nothing. The cheapest start is one bare moteus c1, $298 and 12 hours, with no motor ([first joint, part A](topics/FIRSTJOINT.md#checklist-for-a-beginner-in-order)).

**For an open gearbox, begin with Berkeley Humanoid Lite.** It ranks first of the 11 designs you may reuse. Its makers loaded it to 20 N·m standing still. That is about twice the 9.6 N·m peak of our light arm joint, **but below the 21 N·m our example arm needs at the shoulder** ([parts](topics/PACKAGE.md)). So consider it for an elbow or wrist only. We found no continuous rating, so we cannot say it fits there either. **No design here is shown to fit the leg.**

**The University of Michigan actuators have the best motor, heat and wear data for us, and run on moteus. Do not copy them yet.** Their repository has no licence and only print files, so ask the authors first.

**Nobody may be under or within reach of a powered joint, at any step. That includes you.** Before a hand goes in: supply off, and the meter reads close to 0 V. No stop described here is certified, and none protects people.

Nothing was bought, built, powered or measured. Prices and hours are **estimates**. Written 2026-12-22 02:52 UTC, corrected 04:18 UTC after an independent review. Corrected again 2026-12-23: the warning on our patches, the VESC advice, the shoulder and the total cost.

## The stages

| Stage | What becomes yours | What stays closed | Cash: likely (range) | Hours: likely (range) |
|---|---|---|---:|---:|
| 0. Test environment | Robot files, scripts, simulator | – | $0 | 60 (20–200) |
| 1. Stock moteus joint | Settings, limits, measured numbers | Motor, gears, bearings, chips | $1,488 (843–2,645) | 97 (48–193) |
| 2. Own firmware | All code in the drive's processor | Chips and their boot code | $194 (159–265) | 150 (60–400) |
| 3. Own stop and sensing board | A stop that does not trust the drive | Its chips, magnets | $900 (400–2,000) | 260 (123–577) |
| 4. Own fork of the drive | Board, connectors, part choice | Chips, transistors | $1,500 (900–3,000) | 610 (240–1,500) |
| 5. Own full design | Every circuit decision | Chips, magnets, copper, bearings | $1,900 (1,000–4,000) | 1,110 (410–2,850) |
| Side branch: printed gearbox | Ratio, size, repairs | Motor, bearings, magnets | $660 (390–1,400) | 100 (40–250) |

- **All five hardware stages come to about $7,300 to $8,400 and 2,600 to 2,700 hours** at likely values. We said $6,000 and 2,200 hours. **The row for stage 3 is an older count of one stop board.** For both boards, use $2,200 to $3,400 and 607 to 747 hours; the higher figures include expected replacements ([stop board](topics/STOPBOARD.md), [what-if study](topics/SHAKE.md)). Replacements in stages 4 and 5 are extra. Our guess is that stage 3 needs a second try half the time, stage 4 45% and stage 5 70%.
- **This buys one joint, not an arm.** A two-joint arm whose brakes and stop were tested takes about 1,900 hours and $8,700 in [SCHEDULE.md](topics/SCHEDULE.md), in its middle trial. That now counts practice, our firmware, both stop boards and boards that must be made again. If nothing goes wrong it is about 1,130 hours and $5,200. "Tested" does not mean safe near people. *Corrected on 2026-12-22:* we said 1,000 hours.
- **Stage 2 firmware is for a bare board, then an unloaded motor.** Nothing is cleared for a loaded joint ([safety review](topics/PATCHREVIEW.md)).
- **You can stop at any stage.** Stages 4 and 5 open only if a recording shows a need that settings, firmware or a plug-in board cannot meet.
- **Other documents give other hours for other work.** Here, 1,110 is one new drive for your own use. [MINCUSTOM.md](topics/MINCUSTOM.md) counts a changed x1 with its watchers and clamp. [SCHEDULE.md](topics/SCHEDULE.md) counts about 4,000 for finishing Revision E's protected card with failed rounds and a beginner's pace.
- Requiring a fork before a full design is our choice. It costs 610 hours, and you may drop it.

## The gates

| To leave stage | You need |
|---|---|
| 0 | Simulator gates G0–G6 and G8 of [SPEC.md](../../independent/commercial/openstack/SPEC.md) |
| 1 | R1–R4: the real joint matches a prediction saved **before** the test. Also the supply-cut and frozen-drive tests |
| 2 | Patch applies and builds, timing fits in the emulator, freezes are caught there and then on hardware |
| 3 | KiCad checks, simulated fault list, your written yes, then measured stop time with the drive frozen |
| 4 | Every part in stock, your written yes, then R1–R3, supply cut, freeze and heat |
| 5 | The same, plus R4 and a second drive with different chips running the same tests |

- **A simulation never opens a hardware gate.** Those gates accept only a file marked as a measurement.
- **Money needs your own words.** Every stage that costs money is refused until your yes is on file.
- The program trusts what is written in the files. It cannot detect a false entry.

## Licences, read from the files

| Source | Terms found | What you must do |
|---|---|---|
| moteus repository | Apache-2.0 | Keep notices, include the licence, mark changed files (`LICENSE` section 4) |
| moteus c1, x1, r5 board files | Apache-2.0 notes, and parts from SnapEDA, a part-drawing library, in 35 files | Still the best base for a fork, and KiCad files. Credit SnapEDA |
| moteus n1 and r4 board files | SnapEDA parts, and "All rights reserved" part drawings (Ultra Librarian on n1, Accelerated Designs on r4) | Credit the first. Redraw the second before publishing a fork |
| moteus and mjbots names | [Trademark policy](https://mjbots.com/trademark-policy) | Choose another name. "Compatible with moteus" is allowed if true |
| VESC firmware | GPL-3.0-or-later | If you hand out drives or firmware built from it, share the source too |
| VESC6_OPEN_HARDWARE board | MIT, no other notes found | Keep the notice |
| Mini Cheetah drive | MIT on top, CC BY-SA notes in its Eagle files | Settle the library parts first |

- **SnapEDA parts do not stop a fork.** They are CC BY-SA 4.0 with a "Design Exception": a board that contains them may carry any licence. Sharing the part files themselves needs credit, and its terms limit sharing to 10 files without permission ([FAQ](https://www.snapeda.com/about/FAQ/), [terms](https://www.snapeda.com/about/terms/), read 2026-12-22 UTC). The two CC BY-SA files on n1 carry the same exception.
- **"Non-commercial" is not open hardware.** The [open hardware definition](https://www.oshwa.org/definition/) does not allow a ban on business use. That rules out SiPDrive (CC BY-NC).
- A file without a note is not proof of permission. This is a reading of files, not legal advice.

## What to publish, so others can build on it

| Item | Files | Licence we suggest |
|---|---|---|
| Firmware features | One patch per feature, against a named moteus commit | Apache-2.0, so the maker can take them |
| Own boards | KiCad source, Gerbers, parts list, placement file, test results | CERN-OHL-S-2.0 if changes must be shared, CERN-OHL-P-2.0 if not |
| Fork of moteus | The same, plus a list of changes | Apache-2.0 |
| Gearbox | Editable CAD and STEP, print settings, measurements | CERN-OHL-S-2.0, or CC BY-SA 4.0 if derived from Berkeley |
| Simulator and scripts | Source and scenarios | MIT |
| Recordings and documents | Raw data, including failures | CC BY 4.0 |

**Do not load or pass on our eight patches as first written.** A [safety review](topics/PATCHREVIEW.md) found four faults in them that could hurt someone on a loaded joint. Use only its repaired, combined files.

**Offer repaired patches to the maker first.** GitHub shows 13 merged moteus requests from people other than the maintainer, robots included, and 22 not merged.

**Tools, all open:** KiCad for boards, the GNU Arm compiler, our copy of the maker's emulator, FreeCAD for mechanics. Several gearbox projects use SolidWorks or Onshape, so for those you would edit the STEP files.

## Parts at risk, and a second source

**The processor in every moteus board was out of stock at DigiKey, with a 52-week wait.** That is the STM32G474.

- **The near-twin did not help.** The STM32G473 has the same 48 pins and lacks one timer that we found no use of in the moteus code. It also showed 0 in stock and 52 weeks. The firmware is untested on it.
- **Second source: [VESC6_OPEN_HARDWARE](https://github.com/craigg96/VESC6_OPEN_HARDWARE).** This is a community board, not one from VESC's author. It uses different main chips, an STM32F405 and a DRV8301. DigiKey UK showed 37,996 of that processor in stock on 2026-12-22, **but the maker's lead time was also 52 weeks**. So it helps while that stock lasts. The design is MIT, in KiCad, with factory files.
- **Do not count on it for a leg as delivered.** In simulation VESC's own firmware failed to hold back the leg after a lost bus in 4 of 4 trials, and it cannot change stiffness while running. With our stiffness law added inside it passed, but that has never run on a board ([second drive](topics/SECONDDRIVE.md)).
- **It does not suit fine finger force either:** 0 of 12 through a cable finger ([task study](TASKS.md)).
- **It costs about $84 a board at 100** ([BUILDOPEN.md](topics/BUILDOPEN.md)). Its designer claims 70 A; we have not checked that. VESC 6 control code already runs in our bench, but not yet with this board's settings.
- Each stock figure is one reading of one shop. [All readings](../../independent/commercial/openstack/path/parts.csv)

## Open gearboxes, ranked

Scores run from 0 to 1. **Open** covers licence, editable CAD, STEP or print files, and parts list. **Measured** covers efficiency, play, stiffness, heat, wear and more than one unit. **Simulate** covers the numbers a simulator needs. Play is how far the output moves before the gears touch.

| Design | Open | Measured | Simulate | Published measurements |
|---|---:|---:|---:|---|
| Berkeley Humanoid Lite, large | 0.92 | 0.83 | 0.58 | 90% efficient, up to 23 mrad play, 319 N·m/rad, 60 h, six units, $157–188. Loaded to 20 N·m standing still. Play grew with wear |
| COMPAct 7.2:1 | 0.83 | 0.50 | 0.75 | 60–80%, 10 mrad, 243 N·m/rad |
| COMPAct 14:1 | 0.83 | 0.50 | 0.75 | About 60%, 45 mrad, 202 N·m/rad |
| Anti-backlash cycloidal | 1.00 | 0.25 | 0.25 | Claims 2–3 times less play. We did not get the numbers |
| ODRI / Solo belt drive | 1.00 | 0.08 | 0.33 | 2.7 N·m, 150 g. Too weak for the arm |
| **No licence:** Michigan 7.5:1 | 0.33 | 0.83 | 0.83 | 4.4 N·m continuous, 57 h, under $200 |
| **No licence:** Michigan 15:1 | 0.33 | 0.33 | 0.67 | 8.8 N·m continuous, 11 rad/s |
| **Files not found:** C-QDD | 0.00 | 0.42 | 0.50 | 37.5 N·m continuous, 82%, 2 mrad play |

- **The order depends on what you value.** Berkeley comes first in 70% of the weightings we tried, COMPAct 7.2:1 in 24%.
- **Check Berkeley's files first.** Its editable CAD is on Onshape, which we did not open. Its low-level code repository has no licence.
- **A light arm joint, not the shoulder, must hold 3.2 N·m and reach 9.6 N·m at 5 rad/s.** In our 40 °C room the Michigan 15:1 would hold about 8.2 N·m (our estimate, with its fan). It fits such a joint on paper. The 7.5:1 holds 4.1 N·m but misses the peak for longer than a few seconds.
- **The leg must hold 17.28 N·m.** Only C-QDD publishes that much, and we found neither its files nor its top speed.
- Six more designs scored lower, mostly because they publish no measurements: OpenTorque, SpryDrive, KRC-Actuator, RO80, Stanford Doggo and the small Berkeley drive.

**In our simulation, a printed gearbox still follows a slow swing.** With the same small motor and settings, the error was 0.9 mrad with the bench gear, 2.1 with COMPAct 7.2:1 and 1.6 with 14:1. Hand calculations agree within 35%. Fixed friction of the printed gears was our guess.

**A gearbox that turns freely will drop the arm at switch-on.** With no fixed friction the arm fell before the drive took hold, and the script stopped itself. Rest the arm on a padded stop until the drive is on. Do not hold it by hand.

## The tools

All are in [`openstack/path/`](../../independent/commercial/openstack/path/). None has touched hardware.

| File | What it does | How it was tested |
|---|---|---|
| `ladder.py` | Says which stage may start, and why not | Each needed stage removed in turn: refused |
| `conf.py` | Writes drive settings and reads them back | Against the maker's real firmware in an emulator |
| `live.py` | Connects through the maker's own adapter code | A simulated robot at the far end of a fake cable. Same motion as the simulator |
| `realtime.py` | Runs that code against the wall clock | One knee and a three-joint leg, robot in another process: no lost or bad message |
| `fit.py` | Turns a bench recording into numbers with ranges | Wrong ratio, play, friction and stiffness planted, 15 runs: all caught and named |
| `compare.py` | Scores a real run against an earlier prediction | Each limit crossed on purpose |

**What building them taught us:**

- **An outside angle sensor and a known weight are required.** The drive cannot see its own wrong gear ratio.
- **A stiff gearbox needs a harder push.** With a 0.5 mrad sensor and 2.4 N·m, a 1,614 N·m/rad gear reads "cannot tell".
- **Do not compare runs by the clock.** Two good runs once looked 25 mrad apart. The cause was a start-up mistake in our short model, now fixed. A real recording can still begin at another moment, so we line runs up by the first movement of the target.
- **The simulator's link needed a fix for real adapters.** The maker's serial code must be created while its event loop is running. `live.py` does that.

## What this does not show

- That any gearbox survives your loads. Print quality, heat and wear are yours to test.
- That the real adapter works. The usual serial library, USB and a real drive's timing were not tested.
- That settings survive a power cut. `conf.py` does not save them, on purpose.
- That the ladder reads the other bench tests. Supply-cut, freeze and heat results still need converting to its format.

## Your next step

1. Finish stage 0. It costs nothing.
2. If you want gentle fingers, measure one c1's noise first, for $298 ([first joint, part A](topics/FIRSTJOINT.md#checklist-for-a-beginner-in-order)).
3. Ask the Michigan team for a licence, and open the Berkeley CAD to check it is complete.
4. Name the exact motor and gear for stage 1, make their prediction and save it in Git.
5. Ask mjbots how many processors or boards it holds. Then order.

## Reproduce

From the repository root:

```
independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_openstack_path     # 30 s
independent/commercial/bin/light python3 -B -m independent.commercial.openstack.path.ladder                  # stages and what is allowed
independent/commercial/bin/light python3 -B -m independent.commercial.openstack.path.actuators               # ranking
```

Sources for each design are in [actuators.toml](../../independent/commercial/openstack/path/actuators.toml). Requirements for arm and leg are from pin `b4a9646`, through [GEARING.md](topics/GEARING.md).
