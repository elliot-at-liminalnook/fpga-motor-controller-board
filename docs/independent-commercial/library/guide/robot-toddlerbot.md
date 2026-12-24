# ToddlerBot: five things to copy, three to avoid

**Copy the methods, not the numbers. ToddlerBot weighs 3.4 kg and runs on 12 V servos. Its largest braking torque, 3.7 N·m, is about a fifth of our joint's standing load.**

**We already follow most of it on paper. Three gaps remain: no zeroing fixture or measured zero error, a model range for gear play that is too small for our kit gear, and no main fuse at the pack in the drawn design.**

*2026-12-23. Read from the paper (v4), the project's documentation and its source code, then challenged the same day by a second reader. Nothing was run. Pages were read through a fetching tool that summarises, so check a number at its link before building on it.*

ToddlerBot is 0.56 m tall and has 30 powered joints. It costs under $6,000, about 90% of it motors and computer ([paper, abstract, 1 and 3.1](https://arxiv.org/html/2502.00893v4)). It uses bought Dynamixel servos: motor, gearbox, angle sensor and drive in one case.

Open Duck Mini, a small walking robot, is used below as a second opinion on gear play.

## Does it suit our joints?

Our joint is a simulation: 15:1 gear, 37.8 V, 17.3 N·m standing load. "Followed" means written in our pages. Nothing is built.

| Item | Suits 10–60 N·m at 38 V? | Our project |
|---|---|---|
| 1. Zeroing jig | The idea, yes. A printed jig must never face a live motor | **Missed**, in part: a zero mark is named, no fixture or allowed error |
| 2. Friction differs by direction | Yes. Their value of 3, no | **Followed in the model**, not measured |
| 3. Gear play in simulation | Yes. Their range, no | **Followed**, but the range is too small for a kit gear |
| 4. Timed repair | The method, yes. Their minutes, no | **Followed in part**: a repair log is planned, no timed trial |
| 5. Motor power off, computer on | Yes, with a brake and a supply clamp | **Followed in part**: the computer lives, the drives on a cut branch do not |
| Avoid 1. Stop without a brake | Must be avoided | **Followed**: spring brake |
| Avoid 2. Missing run-time guards | Must be avoided | **Followed on paper**: settings are chosen, not tested |
| Avoid 3. Pack with no fuse | Must be avoided | **Missed**, in part: branch fuses yes, main pack fuse no |

## Five things to copy

### 1. Set every joint's zero against a fixed shape, not by eye

- **Rule:** zero each joint on a jig or on its own hard stop, ten times, and record the spread.
- **Number:** about one minute for the whole robot ([paper 3.3](https://arxiv.org/html/2502.00893v4)). Authors' claim. Their [calibration page](https://hshi74.github.io/toddlerbot/tools/01_zero_point_calibration.html) gives no time and says the first try is tricky.
- **How:** the jig snaps in and locks the joint, and a script saves the angle. The knees use their own end stop.
- **Second step:** the robot may still lean, which the page blames on gear play. A slow loop then uses forward tilt to trim hips, knees and ankles. It does not correct sideways lean.
- **When it fails:** a cable under the jig stops it seating. The script saves one reading, with no averaging or plausibility check ([calibrate_zero.py](https://github.com/hshi74/toddlerbot/blob/main/toddlerbot/tools/calibrate_zero.py)).
- **The trim is hardly limited.** Only its integral part is clipped, at ±10, with a gain of 0.2 ([calibrate.py](https://github.com/hshi74/toddlerbot/blob/main/toddlerbot/policies/calibrate.py)). By hand that allows 0.2 × 10 = 2 rad. Ours should refuse a large trim.
- **At our size:** 1° of zero error moves the hand 0.4 m × 0.0175 = 7 mm.
- **At our size, the jig is the weak part.** By hand, 60 A × 0.083 N·m/A × 15 = 75 N·m before losses. Use the jig with the drive unpowered, the load supported and a check that it has been removed.
- **It sets the joint's zero only.** It does not set the motor's electrical angle, which needs its own check.
- **Another way:** OpenArm drives each joint gently onto its own stop ([our note](robot-openarm.md)). That needs a travel limit and a time limit.
- **Strength:** medium. The method is clear, but its accuracy was never published.
- **Check in an hour:** seat the jig ten times on an unpowered joint. Record the spread.
- **Our project: missed, in part.** [COMMISSIONING](../../COMMISSIONING.md) says to use the "zero mark". It names no fixture and no allowed error.

### 2. Model friction by direction, and measure it

- **Rule:** never use one torque number for both lifting a load and holding it back.
- **Why:** gear friction works against the motor when it drives, and helps it when the load drives.
- **Their number:** a "passive-active ratio" of 3, found by trial. The paper equates it to about 58% gear efficiency ([8.10](https://arxiv.org/html/2502.00893v4)). Check: 1 / 0.577² = 3.0.
- **What their 3 is:** the paper links it to the servo's higher apparent *stiffness* when pushed back. It is not a measured torque ratio. The motor it came from is not named.
- **A separate number:** their braking torque limit is 1.5 to 2.3 times the driving limit (Table 3). Examples: 1.40 / 0.94 = 1.5 and 3.70 / 1.61 = 2.3. Do not mix this with the 3.
- **For our joint, from our own friction estimate:**
  - Friction = 0.61 N·m fixed + 0.119 × 17.3 N·m = 2.7 N·m at the joint.
  - Lifting slowly needs 17.3 + 2.7 = 20.0 N·m. Lowering slowly needs 17.3 − 2.7 = 14.6 N·m.
  - The ratio is 1.4. Our model draws friction from half to one and a half times this, which gives 1.2 to 1.6.
- **Do not copy their 3.** At our load it would mean 8.6 N·m of friction, 3.2 times our estimate.
- **Do not count on friction to hold the arm.** It changes with wear, grease and temperature.
- **Tests, in order** ([paper 8.9 and 8.10](https://arxiv.org/html/2502.00893v4)):
  1. Turn the unpowered joint at several steady speeds and measure torque. A straight-line fit gives fixed friction and drag.
  2. Let it spin down. The energy lost gives the inertia.
  3. Follow a chirp, a wave that speeds up, and fit the remaining limits.
- **What those tests miss for us:** test 1 has no load, so it cannot find friction that grows with load. Add a known load in both directions.
- **Result:** 1.3° average tracking error. The paper does not give the load or the motion.
- **When it fails:** the model ignores motor heat (section 7). The fitting script scores itself on the data it was fitted to ([run_sysID.py](https://github.com/hshi74/toddlerbot/blob/main/toddlerbot/tools/run_sysID.py)). Keep one recording back as a test.
- **Strength:** strong for the direction effect, which follows from physics. Low for the value 3 outside their servos.
- **Our project: followed in the model.** `data.py` has fixed and load-dependent friction, both estimates. The [gear bench test](../procedures/gear.md) would measure them.

### 3. Put gear play in the simulation, and vary it

- **Rule:** simulate the play you measured, plus wear, and vary it from run to run.
- **Their number:** about 0.25° for the motors ([8.6](https://arxiv.org/html/2502.00893v4)). This is the maker's figure for the XM430: 15 arcmin ([manual](https://emanual.robotis.com/docs/en/dxl/x/xm430-w210/)).
- **What they simulate:** the training code's default is 0.02 to 0.1 ([mjx_config.py](https://github.com/hshi74/toddlerbot/blob/main/toddlerbot/locomotion/mjx_config.py)). No unit is stated. It is added to joint angles, so radians is the likely reading: 1.1° to 5.7°, or 5 to 23 times the stated play.
- **Do not read that as measured play.** The authors give no reason for the range. It may also cover zero errors and bending.
- **How:** the code shifts the *measured* angle by up to half the play, in the direction of the torque ([mjx_env.py](https://github.com/hshi74/toddlerbot/blob/main/toddlerbot/locomotion/mjx_env.py)). Nothing really rattles or strikes. That is not enough for a brake stop.
- **Second robot:** Open Duck Mini adds a small free joint with ±0.5° of travel to each of its ten leg joints ([model file](https://github.com/apirrone/Open_Duck_Playground/blob/main/playground/open_duck_mini_v2/xmls/open_duck_mini_v2_backlash.xml)). The gap can then open and close.
- **Play grows:** another team ran two printed 7.5:1 actuators for 57 hours, about 420,000 strides. Play grew by 26 mrad across the pair, or **13 mrad (0.74°) each** ([4.5](https://arxiv.org/pdf/2202.12395)). Measured, on plastic gears.
- **Strength:** medium. Two robots do it. Neither published a test with and without it.
- **Check in an hour:** lock the input of an unpowered gear and read a dial gauge at the output, pushed lightly both ways.
- **Our project: followed, but the range is too small for the kit gear.**
  - Our joint model has a real gap and draws 2 to 30 mrad (0.11° to 1.7°).
  - [FIRSTJOINT](../../topics/FIRSTJOINT.md) quotes a published spread of 2 to 45 mrad.
  - Our [play page](../gears/play.md) suggests 10 to 80 mrad for a kit gear, plus one worn case at 260. Those upper values are our judgement.

### 4. Design for the repair, then time one

- **Rule:** time one real repair, including zeroing, before building more joints.
- **Number:** up to 7 falls before breaking, then 21 minutes of printing and 14 minutes of assembly with zeroing ([paper 5](https://arxiv.org/html/2502.00893v4)). One reported repair.
- **How:** few screw types, clear tool access, and modules that come off alone (8.2).
- **Second build:** a student new to hardware took three days, printing included. Outside groups took about a week. A grasping program scored 90% over 20 trials on the second robot.
- **What they learned to check** ([tips page](https://hshi74.github.io/toddlerbot/sections/05_tips_and_tricks.html)):
  - For faults that come and go, check the wiring first. A loose cable near the ankle hid every motor on the line.
  - They find loose screws by holding the running robot and feeling for play. **Do not copy this.** Use a fixture and a dial gauge, power off.
  - Waist gears wear out and are replaced.
- **At our size:** their minutes do not transfer. Our joint has a metal gear, a brake and a load that must be supported first. The seven falls do not transfer either.
- **Strength:** medium. Measured by the authors, in small numbers.
- **Our project: followed in part.** The [service page](../upkeep/service.md) plans spares, a spare joint and a repair log with minutes. It has no timed trial before more joints are built.

### 5. Cut motor power without killing the computer

- **Rule:** the stop button removes motor power, while the computer stays on and keeps the record.
- **What they do:** an emergency-stop terminal controls motor power. The computer stays on with the battery, to prevent data loss ([paper 8.7](https://arxiv.org/html/2502.00893v4)). Two 12 V converters feed the motors. The text does not say where the button sits in that circuit.
- **What is ours, not theirs:** the log of the last second can explain the fault.
- **When it fails:** cutting motor power makes a robot without brakes limp.
- **At our size, two more parts are needed:**
  - A brake that closes when power goes.
  - A clamp, a circuit that burns returned energy. A moving joint can push current back into a supply that has just been cut off.
- **Strength:** medium. A sound design choice, with no stop time published.
- **Our project: followed in part.** [TELEMETRY](../../topics/TELEMETRY.md) already notes that a log on the computer survives and one in the drive does not. A cut branch still silences its drives ([ROBOTSTOP](../../topics/ROBOTSTOP.md)). Another robot, MEVIUS, has the same weakness ([robots page](../open/robots.md)).

## Three things to avoid

### 1. A stop that leaves nothing holding the load

- **What they do:** neither the paper nor the pages read mention a holding brake. When a program ends normally, the code turns motor torque off ([client code](https://github.com/hshi74/toddlerbot/blob/main/toddlerbot/actuation/src/dynamixel_control/dynamixel_client.cpp)). The guide tells the user to hold the robot first.
- **A crash is different.** Torque is turned off only if that clean-up runs. The servo has its own timer for lost commands, the Bus Watchdog, but the maker ships it **off** ([manual, address 98](https://emanual.robotis.com/docs/en/dxl/x/xm430-w210/)). We found nothing in the two motor files that turns it on. A servo could then keep driving to its last target. This is our reading, not a test.
- **Why they survive a limp stop:** the centre of mass sits about 0.29 m up ([robot file](https://github.com/hshi74/toddlerbot/blob/main/toddlerbot/descriptions/toddlerbot_2xm/robot.yml)). By hand, 3.4 kg × 9.81 × 0.29 m = 9.7 J at most.
- **Why we cannot:** one level arm of ours holds 17.3 N·m, or 43 N at the hand. Falling from level to straight down releases about 17 J from that joint alone.
- **Our project: followed.** The spring brake stays. It sits on the motor side, so it cannot hold the arm if the gear or a coupling breaks ([VIRTUALJOINT](../../topics/VIRTUALJOINT.md)).
- **Confidence:** high that normal exit is limp. Medium for "no brake", which rests on silence in the text.

### 2. Leaving heat, battery and lost-message guards to chance

- **Heat:** the longest run without a fall was 19 minutes, stepping in place. Warm motors behaved unlike the simulation and falls grew more frequent ([paper 5](https://arxiv.org/html/2502.00893v4)). No motor temperature was given.
- **The servo does guard itself, by going limp.** The XM430 manual gives a limit of 80 °C. Overheating, overload and electrical shock then switch torque off until a reboot ([manual, addresses 31 and 63](https://emanual.robotis.com/docs/en/dxl/x/xm430-w210/)). These are factory settings. We did not check the other servos or the robot's own settings.
- **The gap:** the robot's motor code does not read temperature, so the program gets no early warning.
- **Battery:** the voltage check runs at start-up and only warns, below 10 V ([control code](https://github.com/hshi74/toddlerbot/blob/main/toddlerbot/actuation/src/dynamixel_control/dynamixel_control.cpp)). The motors sit behind 12 V converters, so that check may miss a tired battery (our inference).
- **Lost messages:** the zeroing script passes −1 retries to the read loop. As that loop is written, it never gives up. A user met an endless warning loop during zeroing in an older version. The maintainer suspected a wrong robot name, and the right name cured it ([issue 2](https://github.com/hshi74/toddlerbot/issues/2)).
- **Joint limits:** targets are clipped to limits in the simulation. The [real-robot file](https://github.com/hshi74/toddlerbot/blob/main/toddlerbot/sim/real_world.py) has no such clip.
- **Rule:** every read has a finite time limit, and every drive acts alone when commands stop. Reduce torque on winding temperature before the cut-off is reached.
- **moteus has the same trap.** As delivered, its motor temperature reading is off and its limit is empty. Its command timeout is 0.1 s (`vendor/moteus/fw/bldc_servo_structs.h`, lines 569–572 and 644).
- **Our project: followed on paper.** [PACKAGE](../../topics/PACKAGE.md) sets a 50 ms timeout, then slow down and hold. It turns the winding sensor on, starts cutting current at 90 °C and stops at 110 °C. A cut-off under load still needs the brake.
- **Confidence:** medium. Code reading of selected files.

### 3. A home-made battery with no fuse in the instructions

- **What they publish:** four 21700 cells in holders, 14.8 V nominal and 16.8 V full, with an XT30 plug ([battery page](https://hshi74.github.io/toddlerbot/features/03_diy_battery.html)).
- **What is missing:** the page mentions no fuse and no battery management board, the circuit that cuts off an over-drained or shorted pack. It does warn about shorts, polarity and fire.
- **Number:** the paper gives a peak of 14.8 V × 25 A = 370 W (8.7). 25 A is also the page's rating for the plug. A short circuit is limited only by the cells and wire.
- **At our size:** a 38 V pack can keep an arc alive where a 15 V pack is less likely to. A fuse does not stop such an arc ([fuse page](../battery/fuses.md)).
- **Our project: missed, in part.** [STOPBOARD](../../topics/STOPBOARD.md) draws battery, contactor, fuse, then branch switch. Nothing protects the pack plug, the contactor or the cable before that fuse. The fuse page already asks for a main fuse at the pack terminal. Its size waits for a chosen pack.
- **Runtime:** plan from measured power. The paper's own sum is about one hour of steady walking: 75 Wh / (50 + 15 W) = 1.15 h. Its 3 to 5 hours is for stop-and-go use, and it also says about 2 hours.
- **Confidence:** high that the page is silent. The parts spreadsheet was not opened.

## What they changed in version 2

From the [changelog](https://github.com/hshi74/toddlerbot/blob/main/CHANGELOG.md). It gives few reasons and no before-and-after tests. The right-hand column is our inference unless marked.

| Change | What it suggests |
|---|---|
| Legs 30 mm shorter | Stability (stated) |
| Knee linkage removed | Fewer parts between motor and joint |
| Hip-yaw link now resists heat | Heat reached printed parts |
| Bearings on the free side of the motors; support against pelvis flex | Flex and side load mattered |
| Arms hammer-tested, less gear friction | Impact resistance (stated); friction mattered |
| Screws with thread locker already applied | Screws came loose |
| Message and power boards combined | Fewer cables |
| Motor loop from 50 to 200 times a second | Motor control was rewritten in C++ |

The walking program itself runs at 50 Hz (8.12). For our joint the fast loops run inside the drive, so neither rate is a target for us.

## Can we reuse it?

| Part | Licence | Use for us |
|---|---|---|
| ToddlerBot code and documentation | [MIT](https://github.com/hshi74/toddlerbot/blob/main/LICENSE) | Yes, keep the notice |
| ToddlerBot CAD and print files | CC BY-NC-SA 4.0 ([front page](https://github.com/hshi74/toddlerbot)) | Not in anything sold. Changed versions carry the same licence. Copy the idea of a jig, not the file |
| Its power board | Not stated on the [board page](https://hshi74.github.io/toddlerbot/hardware/02_pcb8ch.html) | Treat as non-commercial until asked |
| Open Duck Mini main repository | [Apache 2.0](https://github.com/apirrone/Open_Duck_Mini) (not rechecked in the challenge) | Yes, keep the notices |
| [Open Duck Playground](https://github.com/apirrone/Open_Duck_Playground), source of the play model | None detected by GitHub | Copy the idea, not the file |

## What they did not publish

"Not found" means absent from the paper, the documentation pages and the code files linked here.

- **Accuracy of the zero jigs.** Only the time is given. One wider web search also found no published figure in degrees for jigs against hard stops.
- **Why the simulated play is so much larger than the stated play,** or how play grows with use.
- **Motor temperatures** in the 19-minute run.
- **Stop time or drop distance** after the button.
- **What broke at the seventh fall,** and how high the falls were.
- **Any count of failures by part** or hours run.
- **The motor test bed.** The changelog offers it if there is interest. In October 2025 a maintainer said the files needed tidying first. [Issue 16](https://github.com/hshi74/toddlerbot/issues/16) shows no release after a reminder in November.
- **Why motor values differ between paper and code.** For the small XC330 servo, friction is 0.036 N·m in Table 3 and 0.006 in [default.yml](https://github.com/hshi74/toddlerbot/blob/main/toddlerbot/descriptions/default.yml), six times less. For the XM430-W210, the braking limit is 3.70 against 2.2 N·m. Store the date and test file beside every fitted value.
- **The speed of the walking test.** The path was a square with a set speed profile, averaged over ten runs. Position error was 0.133 m on the robot and 0.082 m in simulation (section 5, Table 7).

**Not opened:** the assembly manual, the build videos, the CAD and the parts spreadsheet. Wire sizes, connector choices or a fuse may be there.

## Where this touches our pages

| Finding | Evidence | Confidence | Page |
|---|---|---|---|
| Kit-gear play may exceed our 2 to 30 mrad draw | Our play page and FIRSTJOINT; upper values partly judgement | Medium | `independent/commercial/joint/outside/data.py`, `backlash_rad` |
| Lifting and lowering differ by about 1.4 on our joint | Hand sum from our estimate | High for the rule, low for the value | same file, `FRIC` |
| No fixture or allowed error for joint zero | Text search of our pages | Medium | `COMMISSIONING.md`, extra step 1 |
| No fuse before the contactor | Our own drawing | High | `topics/STOPBOARD.md`, `topics/SHORT.md` |
| Drives on a cut branch go silent | Our design description | High | `topics/ROBOTSTOP.md` |
| Falls grew as motors warmed, best run 19 minutes | Measured, one robot | Medium | `topics/PACKAGE.md`, winding limits |

## Experiment card: does gear friction change our stop?

- **Question:** how much do lifting margin and arm drop change with 1, 2 and 3.2 times our friction estimate?
- **Why it matters:** friction shortens a stop but steals lifting torque. One averaged number hides both.
- **Method:** rerun the existing joint stop at the three values. Report lifting margin and drop distance side by side.
- **Expected by hand:** friction of 2.7, 5.3 and 8.5 N·m. Slow lifting then needs 20.0, 22.6 and 25.8 N·m. The lift-to-lower ratios are 1.4, 1.9 and 2.9. More friction should drop less and lift less.
- **Would change our minds:** a drop that grows with friction. That would point to a wrong friction sign or a late fault detection.
- **Load:** light to heavy, depending on the number of runs. **Priority:** medium, after the gear bench test.

## Changed after challenge

- **Corrected: gear wear.** 26 mrad was the growth across two actuators together. Each gained 13 mrad.
- **Corrected: "a stop that only goes limp".** That is true for a normal exit or a power cut. After a crash, the servos may keep driving to the last target.
- **Corrected: "missing guards".** The servo manual was opened. The XM430 has factory heat and overload cut-offs. Its lost-command timer exists but is off.
- **Corrected: the walking test.** The first version said no path was given. It was a square, over ten runs.
- **Corrected: the trim loop.** It has a limit, but one so wide (about 2 rad) that it protects nothing.
- **Corrected: runtime.** The paper itself gives about one hour of steady walking, so this was not a contradiction we found.
- **Added: the cause of issue 2.** It was probably a wrong robot name, not a lost cable or a dead servo.
- **Narrowed: the ratio of 3.** It describes apparent stiffness in their servos, not a torque limit.
- **Replaced: our friction example.** The guessed 90% efficiency gave way to our model's own friction, which gives a ratio of 1.4.
- **Weakened: "simulate more play than the parts list".** Their range has no stated reason. The rule now starts from measured play plus wear.
- **Added:** the fit to our joints, and followed or missed for each item. No item was wholly "not applicable", but none of their numbers should be copied.
- **Checked and kept:** Table 3 ratios, the repair times, the start-up voltage check, the unlimited retry, the paper-against-code differences and the CAD licence.
