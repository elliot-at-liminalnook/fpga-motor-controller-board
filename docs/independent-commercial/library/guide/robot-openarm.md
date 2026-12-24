# Teardown: OpenArm and other open quasi-direct arms, challenged

*The checks and experiment cards on this page are ideas, not approved bench procedures. Do none with motor power until its procedure is approved.*

**Copy the habits of these arms, not their numbers.** Hold every plug, lock and mark every screw, bring the arm up in stages, and measure friction with a small step. Their homing script, their 0.05 rad step and their stop times do not suit a 10 to 60 N·m joint as written. None of the pages we opened describes a holding brake, and OpenArm warns that a held load falls when a stop cuts power.

**The public fault record names connectors, screws, cables and wrist parts.** We found no report of a failed motor or gearbox. That is weak evidence: these are issue lists, not failure counts, and we read only part of them.

*First written and then challenged on 2026-12-23. Nothing here was measured by us. Web pages, code and issues were read through a tool that summarises, so check a line again before building on it. The Blue paper was read as extracted text. Our own joint is simulation and estimates.*

**Words.** *Quasi-direct drive:* a strong motor with a low gear ratio, so the joint can be pushed backwards by hand. *Kp:* the controller's spring, in N·m per radian. *Kd:* its damper. *Stiction:* friction that must be beaten before a joint starts to move. *Play:* free movement between gear teeth. *CAN:* the two-wire bus the drives share. *Homing:* finding a joint's zero. *RMS:* a kind of average that counts large errors more.

## Verdict in one table

"Our joint" is the simulated one: moteus x1, M8325s motor, 15:1 gear, 37.8 V full, 17.3 N·m load with the hand 0.4 m out.

| Point | Suits 10–60 N·m at 38 V? | Our project |
|---|---|---|
| Copy 1. Hold every plug | Yes. Heavier current makes a loose plug worse | **Part followed:** in [wiring/wear.md](../wiring/wear.md). **Missed** in the build steps of [FIRSTJOINT](../../topics/FIRSTJOINT.md) |
| Copy 2. Lock and mark screws | Yes, except near the brake | **Part followed:** in [upkeep/service.md](../upkeep/service.md). **Missed** in the FIRSTJOINT steps |
| Copy 3. Home on a hard stop | **Not as written.** Gravity alone passes its trip level | **Not applicable** as the main zero, since we plan a sensor after the gear. Useful as a cross-check |
| Copy 4. Bring up in stages | The order, yes. The pass numbers, no | **Followed** for one joint in FIRSTJOINT. **Missed:** a gravity-float stage |
| Copy 5. Small-step friction test | **Only with a larger step** | **Part followed:** friction is measured another way in [gear.md](../procedures/gear.md), a draft not approved for use |
| Avoid 1. Cutting power as the stop | Yes, stronger for us | **Followed:** [ROBOTSTOP](../../topics/ROBOTSTOP.md) and the brake plan |
| Avoid 2. Adding up motor ratings | Yes | **Followed** on paper: branches are sized from simulated jobs in [ROBOTPACK](../../topics/ROBOTPACK.md) |
| Avoid 3. Simulator gains and endless peak torque | Yes | **Part followed:** heat is studied. One shared gain file was not checked |

"Missed" means a text search of the named page found nothing. It does not mean that nobody thought of it.

## The arms

| Arm | Joints, drive, supply | Published performance | Licence |
|---|---|---|---|
| OpenArm 2.0 | 7 + gripper. Damiao units: 9:1, 40:1, 10:1. Rated at 24 V | 4.1 kg for 1 minute, 6.0 kg briefly. **Both include the hand** | Hardware [CERN-OHL-S-2.0](https://api.github.com/repos/enactic/openarm_hardware), software [Apache-2.0](https://github.com/enactic/openarm) |
| Blue (Berkeley, 2019) | 7. One belt stage, 7.125:1. 48 V, 8 A supply | 2 kg. All 133 returns within 3.7 mm | [Core, interface and simulator code MIT](https://api.github.com/orgs/berkeleyopenarms/repos). CAD licence not found |
| ARMADA (2025) | 6 + gripper. Bought units, 10:1. 24 V | 2.5 kg. 2.63 mm average | Paper names none |
| YAM 7-joint (i2rt) | 7 + gripper. Damiao units | Tracking error 7.27 mm RMS | [Software MIT](https://github.com/i2rt-robotics/i2rt). Hardware files not checked |
| reBot B601 (Seeed) | 6 + gripper. Damiao or RobStride | 1.5 or 2.5 kg. "Under 0.2 mm" claimed, method not read | [Hardware CERN-OHL-W-2.0, software Apache-2.0](https://github.com/Seeed-Projects/reBot-DevArm). *Not reopened in this challenge* |

- **OpenArm's payload is smaller than it looks.** With its 1.5 kg example hand, 2.6 kg is left for one minute.
- **These arms are not our size.** OpenArm's shoulder unit is rated 20 N·m and peaks at 40. The middle units are rated 9 N·m, the wrist units 3 N·m. A 60 N·m joint is beyond all of them.
- **Two of the three OpenArm motor types are listed for 24 V only.** Only the shoulder unit is listed for 24 to 48 V. Do not put the others on our 37.8 V supply on the strength of this page.
- **The 40:1 unit is not low-ratio.** "Quasi-direct" describes only part of that arm.
- **CERN-OHL-S is strongly reciprocal.** A changed OpenArm part that is passed on must come with its source files. Learning from the idea is different from copying the file.
- *Sources:* [OpenArm general page](https://github.com/enactic/openarm/blob/main/website/docs/hardware/openarm-2.0/general.mdx) and [motor page](https://github.com/enactic/openarm/blob/main/website/docs/hardware/openarm-2.0/motor.mdx); [Blue](https://arxiv.org/pdf/1904.03815), sections III, IV and V.A; [ARMADA](https://ar5iv.labs.arxiv.org/html/2502.16908); [YAM bring-up](https://github.com/i2rt-robotics/i2rt/blob/main/examples/arm7_osc/README.md), results table.

## Five things to copy, with their limits

### 1. Hold every moving plug, and log faults per hour from the first run

- **Value:** one user of a vendor-built OpenArm 2.0 reports about 2 hours between cable and connector failures as delivered. First fixes gave about 10 hours, further fixes about 20.
- **Fixes:** cable ties at the plug and removable silicone around the housing. The arm's builder names Loctite SI 5910, put on after the plug is fully seated and kept off the contacts.
- **Why it works:** arm motion works an unlatched plug loose. The two shoulder joints use a latched data plug and had no disconnections.
- **Do not over-read the latch.** Those same joints use an XT30 power plug with no latch, which also stayed in. They also sit nearest the base, where cables may move less. One arm cannot separate these causes.
- **When it fails:** 20 hours is still poor. J6, J8, broken cables and bad plugs on the motor side remained.
- **Same pattern:** a J2 cable caught a bolt at the output shaft and broke. The fix moved it away from the rotating part.
- **At our size:** the x1 also takes its power through an XT30 with no latch listed. A flicker there cuts power, so the arm drops until the brake grips.
- **Source:** issues [660](https://github.com/enactic/openarm/issues/660) (November 2026), [309](https://github.com/enactic/openarm/issues/309), [324](https://github.com/enactic/openarm/issues/324).
- **Type and confidence:** user report. High that plugs come loose. Low for the hours: one user, no failure count, and the fixes were still in progress.
- **Rule strength:** strong for "no force on a plug". [robot-A.md](robot-A.md), rule 2, has other teams saying the same.
- **Check in an hour:** power off, arm supported, move each joint by hand and look for any plug that moves.
- **OUR STATUS: part followed.** [wear.md](../wiring/wear.md) already asks for a clamp a few centimetres from each plug. Add it to FIRSTJOINT before the first powered step.

### 2. Lock the screws, mark them, and look before every run

- **Value:** on an early OpenArm, six fasteners at joints 1 and 2 loosened until the arm came apart. One at joints 2 and 3 came fully unscrewed. Four face screws let a wrist motor shake.
- **What they changed:** they planned threadlocker for all arms, and closed the issue once the key places were identified. We found no report of whether it cured the problem.
- **Why it matters to control:** the FAQ says loose elbow screws cause play and unstable motion. Loose screws can look like bad gears or bad tuning.
- **When it fails:** locked M2 screws inside the motor unit sometimes ruined their threads on removal. A Torx T6 driver worked better than a hex key, but not every time.
- **At our size:** the screws on the motor face carry the whole motor torque. **Our brake's maker forbids wet threadlocker on the rotor screws** ([mechanics.md](mechanics.md), rule 4). Use pre-coated screws there.
- **Source:** issues [70](https://github.com/enactic/openarm/issues/70), [72](https://github.com/enactic/openarm/issues/72), [88](https://github.com/enactic/openarm/issues/88); [FAQ](https://github.com/enactic/openarm/blob/main/website/docs/faq/index.md); [safety guide](https://github.com/enactic/openarm/blob/main/website/docs/overview/safety-guide.mdx).
- **Type and confidence:** makers' own failure report. High that screws loosen, medium for the cure. No torque values and no threadlocker grade are given.
- **Check in an hour:** paint a line across each screw head and its part. A broken line after a run is a loose screw.
- **OUR STATUS: part followed.** The service plan has paint marks after 1, 10 and 50 hours. The FIRSTJOINT steps do not mention them.

### 3. Use a hard stop to check the zero. Do not copy this homing script

- **What it does:** it steps the target 0.2° every 5 ms with Kp 45. It calls a stop when speed is low and torque is high: 5 N·m at J1, 2 N·m at the other arm joints, 0.3 N·m at the gripper.
- **By hand, speed:** 0.2° / 0.005 s = 40°/s at most. That is 0.70 rad/s, or 0.28 m/s at a hand 0.4 m out. **That is not gentle.**
- **By hand, wind-up:** the target keeps moving after contact. To reach 2 N·m it runs 2 / 45 = 0.044 rad (2.5°) past the stop, and 6.4° for 5 N·m.
- **Why it cannot work on our loaded joint:** 17.3 N·m of gravity is already above the 2 or 5 N·m trip level. Any slow moment would count as "stop found". With Kp 45 the arm would also sag 17.3 / 45 = 0.38 rad (22°).
- **No limits:** the script has no timeout and no travel limit. A missing stop or a wrong sign would keep it pushing.
- **It is unfinished:** the last correction to the calculated zero is an empty "TODO". The motors are then switched off before zero is written, so the arm may settle in between.
- **What is worth keeping:** each joint is checked against its own stop, so errors in the stand do not enter. OpenArm's FAQ prefers this to a jig for that reason, for arms in its test cell.
- **For us:** an absolute sensor after the gear sets the zero. One motor turn is 360 / 15 = 24° at the joint, so that sensor must be right within 12° to pick the correct turn. Touching a stop once is a good independent check, because a slipped sensor fools both computers ([VIRTUALJOINT](../../topics/VIRTUALJOINT.md)).
- **If we do it:** support the arm, subtract gravity, move at a tenth of that speed, and set a torque, time and travel limit.
- **Source:** [calibration script](https://github.com/enactic/openarm_can/blob/main/setup/openarm-can-zero-position-calibration), `bump_to_limit`, `_hit_thresholds` and `run_calibration`; [issue 81](https://github.com/enactic/openarm/issues/81); FAQ. Script licence: Apache-2.0.
- **Type and confidence:** code reading. High for the numbers. That it would trip falsely on our joint is our estimate.
- **OUR STATUS: not applicable** as the main method. A stop check at set-up is **missed**.

### 4. Bring the arm up in stages, each with a pass number you choose first

i2rt's order for its 7-joint arm is the best test plan we found in this group. Copy the order. Set your own numbers.

| Stage | Their pass number | Their result | For our joint |
|---|---|---|---|
| Read only | All 7 motors answer | About 428 Hz each | Copy. Add: every safety setting matches the file |
| Loop timing | 99% of cycles within 3 ms | 2.059 ms, or 2.831 ms in an older set-up | Copy the test, with our own cycle time |
| Float on gravity support | Tool drifts 10 mm or less in 60 s, three poses | Newest set-up: 0.3 mm in 34 s, one pose | Weak test: friction can hide a wrong gravity model |
| Follow a path | 8 mm RMS or less | 7.27 mm | Set from our own prediction |
| Cut the commands | Stops in 320 ms or less | 281 ms | **Too slow for us.** See below |
| Kill the program | Drives time out alone | Off within 1.7 s | **Far too slow for us** |

- **Why it works:** communication, gravity model, gains and stop are tested apart, so a failure points to one cause.
- **By hand, why their times do not carry:** a point load let go from rest falls ½ × 9.81 × 0.32² = 0.50 m in 320 ms. In our brake's 32 ms it falls 5 mm. This ignores motor inertia and friction, which slow the fall.
- **A killed program is worse than a silent one.** Their guide says each motor keeps its last command until its own timeout.
- **"Disabled" is not "held".** Their guide warns that a released forearm drops and must be supported. Do this with the arm supported and nobody within reach.
- **Gravity support above 1.0 times the true load** pushes the joint away from rest. Their guide calls it positive feedback, yet two joints ship at 1.2 and an [older reply](https://github.com/i2rt-robotics/i2rt/issues/18) uses 1.3 to make up for inaccurate torque. If torque reads wrong, calibrate torque instead.
- **Check the delivered gain.** An earlier interface delivered only about one eighth of the requested Kd.
- **Source:** [YAM bring-up guide](https://github.com/i2rt-robotics/i2rt/blob/main/examples/arm7_osc/README.md), bring-up order, results dated 2026-09-30, and safety section. MIT licence.
- **Type and confidence:** maker's measurement on one arm. Medium: no outside repeat, and the guide does not say what moment ends the 281 ms.
- **OUR STATUS: followed** for one joint. FIRSTJOINT step 10 pulls the data cable and expects torque to end after about 0.1 s. **Missed:** a float stage, and a check of delivered Kp and Kd with a known push.

### 5. Measure friction with small steps, but scale the step to the joint

- **Value:** a DM4310 unit at Kp 10 was asked to move 0.05 rad each way. It stopped 0.023 rad short. The reported torque there was about 0.23 to 0.25 N·m.
- **By hand:** 0.24 N·m / 10 N·m/rad = 0.024 rad. That agrees with 0.023 rad. It is one measurement seen twice, because the drive calculates torque from the same Kp and error.
- **What it really shows:** a moving joint can stop anywhere inside the friction band. So this gives a **lower limit** for stiction. To find stiction itself, raise torque slowly from rest until the joint moves.
- **Why 0.05 rad is too small for us:** our friction guess is about 1.1 N·m without load, and our play guess is 2 to 30 mrad. At Kp 100, friction gives 11 mrad, the same size as play. You could not tell them apart.
- **By hand, a better first try:** Kp 22 N·m/rad gives 1.1 / 22 = 50 mrad of shortfall. A 0.05 rad step would then not move the joint at all. Use about 0.15 rad, which starts with 3.3 N·m.
- **Gravity must be near zero in that pose.** Our 17.3 N·m load would swamp 1.1 N·m.
- **Their own models disagree with the measurement:** OpenArm's joint file uses 0.04 N·m of dry friction for this motor size, about 6 times less. The MuJoCo set-up adds damping of 0.9 N·m·s/rad, which does nothing at rest.
- **Source:** [observed motor behaviour](https://github.com/enactic/openarm_can/blob/main/test/cli/damiao_behavior.md), checked 2026-11-27; [joint_dynamics.yaml](https://github.com/enactic/openarm_description/blob/main/assets/arm/openarm_v2.0/config/joint/joint_dynamics.yaml), same values in [bimanual_common.xml](https://github.com/enactic/openarm_mujoco/blob/master/v2/components/bimanual_common.xml).
- **Second source:** Blue measured 0.89 N·m to push back one belt stage, of which 0.47 N·m was the motor's magnetic cogging (section V.B).
- **Type and confidence:** measured, one motor. Medium for the method, low for other motors.
- **OUR STATUS: part followed.** [gear.md](../procedures/gear.md) plans friction with and without load, using scales. That is the better test for a loaded gear. The step is a quick second opinion. The friction in [PARTS.md](../../../../independent/commercial/joint/outside/PARTS.md) is still an estimate.

## Three things to avoid

### 1. Do not use "cut the power" as the stop for a loaded arm

- **Value:** OpenArm's safety guide says that if a stop cuts power, the held load "will fall rapidly".
- **Also:** its test cell shuts off power by itself when something enters the work space. That page has no warning about a falling arm. The version 1.0 parts list includes an emergency stop. We did not find what it switches.
- **Nobody publishes** the fall distance, the time, or a brake to prevent it.
- **Command loss is a separate trap:** on the OpenArm motor set checked in November 2026, every drive had `TIMEOUT = 0`. i2rt's register notes say 0 means off, with no protection. The setting's effect was not tested, and we do not know what OpenArm kits ship with.
- **Two i2rt pages differ on what a timeout does.** The README says the factory setting is 400 ms and leads to a damped mode. The register notes say the motor disables itself. Test it, do not assume it.
- **For moteus:** `servo.default_timeout_s` set to `nan` also removes the timeout. `servo.timeout_mode` chooses what happens next. Read both back at every start.
- **Source:** [safety guide](https://github.com/enactic/openarm/blob/main/website/docs/overview/safety-guide.mdx); [cell page](https://github.com/enactic/openarm/blob/main/website/docs/hardware/openarm-cell/general.mdx); [1.0 parts list](https://docs.openarm.dev/1.0/hardware/bill-of-materials/procuring-components); [motor behaviour](https://github.com/enactic/openarm_can/blob/main/test/cli/damiao_behavior.md); [i2rt registers](https://github.com/i2rt-robotics/i2rt/blob/main/i2rt/motor_config_tool/dm_motor_registers.md); [i2rt README](https://github.com/i2rt-robotics/i2rt/blob/main/README.md); moteus `docs/reference/configuration.md` in our vendor copy.
- **Type and confidence:** maker's manual and code reading. High for the falling load, medium for the timeout setting.
- **OUR STATUS: followed.** The brake closes before or with the cut. **One thing to settle:** our pages give three timeout values: 0.1 s as delivered (FIRSTJOINT), 0.05 s ([PACKAGE](../../topics/PACKAGE.md)) and 0.03 s ([RECOVER](../../topics/RECOVER.md)). Pick one for each stage and say why.

### 2. Do not size the supply by adding up motor ratings, or trust one wall-meter reading

- **Value, two OpenArm arms:** a user's sum of motor ratings gave 2,520 W. The two supplies give 720 W. Another user's wall meter read about 50 W with no arms attached, 126 W holding a pose, and 239 W at the highest, with the arms pushed down or held.
- **By hand:** the highest reading is 239 / 2,520 = 9.5% of the sum. Taking off the 50 W, which included a PC, leaves about 189 W for the arms.
- **Why the sum misleads:** it multiplies supply voltage by motor current. For the shoulder unit that gives 24 V × 20 A = 480 W. Its rated shaft power is 20 N·m × 10.5 rad/s = 210 W. Motor current can be far above supply current.
- **Holding is cheap for us too.** By hand, 17.3 N·m needs 17.3 / 15 / 0.083 = 13.9 A. Winding heat is 1.5 × 13.9² × 0.024 Ω = 7 W, without gear loss or drive loss.
- **At 60 N·m the limit is the motor, not the supply.** The same sum gives 48 A and 84 W of heat. The maker lists 40 A in still air.
- **When a wall meter fails:** it is slow. It misses short peaks and says nothing about energy coming back during braking. Legs are not arms.
- **Do instead:** log supply voltage and current at the drives, fast, in the worst pose and the hardest stop. Blue expected 250 W peak and 25 W continuous without a load. It also added a circuit to absorb returned current.
- **Source:** [issue 229](https://github.com/enactic/openarm/issues/229), body and the July 2026 measurement; Blue, section IV; our motor values from PARTS.md.
- **Type and confidence:** one user's rough measurement. Medium for steady holding, low for peaks.
- **OUR STATUS: followed** on paper, with a clamp for returned energy ([PACKAGE](../../topics/PACKAGE.md)). Nothing is measured.

### 3. Do not carry simulator gains or torque limits onto the real arm

- **Gains:** OpenArm's file gives J1 a Kp of 70 by default and 230 for the MuJoCo simulator, 3.3 times higher. The entry for the Isaac simulator has a Kd of 20, against 2.75 by default.
- **By hand:** without gravity support, 10 N·m of load sags 10 / 70 = 0.14 rad (8.2°) at Kp 70, but 10 / 230 = 0.043 rad (2.5°) at Kp 230.
- **Torque limits can be wrong either way.** OpenArm's simulated J1 and J2 may use 40 N·m for ever, which is the motor's peak. Its rated torque is 20 N·m. A user reports the opposite for YAM: a 10 N·m limit where joint 2 needs up to 14.8 N·m just to hold still. That report is open and has no reply from the maker.
- **Heat sets the real limit:** 4.1 kg is a one-minute figure. Blue calculated, with a fan, about 2 minutes with 2 kg at full reach for a 10 °C rise, then 7 minutes of rest.
- **Do instead:** keep one gain file for both, and add a heat budget to the simulated motor. If the gains must differ, write down why.
- **Raise gains in this order** (OpenArm FAQ): Kp, Kd, gravity support, friction support, and only then an integrator or a disturbance observer. **For a loaded 10–60 N·m joint, put gravity support first.** At 17.3 N·m, a low starting Kp of 45 would sag 22°. This reordering is our judgement.
- **Source:** [control_gains.yaml](https://github.com/enactic/openarm_description/blob/main/assets/arm/openarm_v2.0/config/control/control_gains.yaml), [position.xml](https://github.com/enactic/openarm_mujoco/blob/master/v2/components/actuators/position.xml), motor page, FAQ; [i2rt issue 122](https://github.com/i2rt-robotics/i2rt/issues/122); Blue, section V.E.
- **Type and confidence:** code reading and maker's specification. High for the numbers. The YAM case is a user report, medium.
- **OUR STATUS: part followed.** For the hold after lost commands, [PACKAGE](../../topics/PACKAGE.md) sets 400 N·m/rad at the joint. By hand, 17.3 N·m then sags 0.043 rad (2.5°) without gravity support. We did not check whether every simulation uses that number.

## Smaller facts worth keeping

- **Send all, then read all.** Asking and waiting for each motor gave about 250 Hz on seven joints. Sending all commands first gave about 450 Hz. A microcontroller later reached 1 kHz with seven motors at 1 Mbps, and about 1.66 kHz with eight at 5 Mbps. ([Issue 34](https://github.com/enactic/openarm/issues/34); makers' measurement; medium.) **Status: not checked** in our host code.
- **A few lost replies are normal.** At 500 Hz, the last of eight motors lost 34 of 45,000 replies in nine runs, 0.076%. No other motor lost any, and none was lost in one run with the order reversed. So the place in the queue matters. One missed reply should not trip a stop. (Motor behaviour file; measured; medium.) **Status: followed:** our supervisor waits for two missed replies ([CAPSTONE](../../topics/CAPSTONE.md)).
- **By hand, two misses are not rare.** At that rate, and if losses were independent, two in a row happen once in 1 / 0.00076² = 1.7 million cycles. At 500 Hz that is about once an hour. Losses often come in groups, so expect worse. Test this before two misses may drop a load.
- **Settings can change back.** On one DM4340, a refused write followed by a save returned ten other settings to old values. The over-temperature trip went from 100 to 115 °C. (i2rt register notes; one case; medium.) **Status: followed** in [PATCHREVIEW](../../topics/PATCHREVIEW.md), which compares all settings before motion.
- **A busy computer can look like a dead motor.** A YAM user saw "loss communication" on two motors. Moving other work to a separate process stopped it. The cause is a guess. ([i2rt issue 27](https://github.com/i2rt-robotics/i2rt/issues/27); user report; low.)
- **Expect millimetres, not tenths.** Blue's returns averaged 2.6 mm from their centre, 3.7 mm at worst. ARMADA averaged 2.63 mm by a stricter method, so the two numbers are not the same measure. Blue's authors say sensors at the joint output would improve it. (Both used motion-capture cameras; high for those arms.) **Status: followed:** we plan a sensor after the gears.
- **Moving motors toward the shoulder** cut gravity torque and swinging inertia by about 30% in Blue's own comparison (section III; calculated; medium).
- **First tests need low limits.** During early joystick work an error moved an OpenArm violently and bent its wrist parts. The cause is not stated. ([Issue 31](https://github.com/enactic/openarm/issues/31); makers' report; high that it happened.) **Status: followed:** FIRSTJOINT starts with a low current limit.

## What they did not publish

The first author searched the web for these arms with "backlash", "repeatability", "brake" and "system identification". For this challenge we also listed OpenArm issues that mention motors, searched them for "broken", "burnt", "smoke", "overheat" and "gear", read all i2rt issue titles, and ran one web search for Damiao motor failures. "Not found" does not prove absence.

| Missing | What we found instead |
|---|---|
| **Gear play in degrees, for any arm here** | Only words such as "low" |
| A failed motor or gearbox | None. One J2 motor [did not respond](https://github.com/enactic/openarm/issues/471); setting its bus speed again cured it |
| OpenArm accuracy and repeatability | Its FAQ says the documents are being prepared |
| OpenArm official power use | Same answer; one user's wall-meter readings |
| Stop time or fall distance after a power cut | i2rt's 281 ms is for lost commands, not lost power |
| A holding brake, or why it was left out | No mention in the pages opened |
| Gear or bearing life | No hours, no wear record |
| Temperature against time under load | OpenArm's one-minute payload; Blue's calculated burst |
| How OpenArm's simulator friction was found | Its v2.0 `friction.yaml` is empty (0 bytes). A method was [promised](https://github.com/enactic/openarm/issues/336); we did not find it |
| Fuse sizes and branch protection | None on the OpenArm electrical pages opened |
| Screw torques and threadlocker grade | Only that key places were identified |

**Not reopened in this challenge:** issue 324, licence pages and reBot. **Not opened at all:** the YAM hardware files, reBot's performance test, CAD files, videos, chat servers, and most OpenArm issues.

**Addition for our own pages:** [ROBOTS](../../topics/ROBOTS.md) calls OpenArm's stop button a work-cell add-on. The 1.0 parts list includes an emergency stop too.

## Experiment cards

**A. Friction from a small step**
- *Question:* how much friction does our geared joint have near standstill?
- *Why:* our friction input is an estimate.
- *Method:* supported joint, gravity near zero, Kp about 22 N·m/rad, low current limit. Step 0.15 rad each way, ten times. Read motor angle and output angle separately. Then raise torque slowly from rest until it moves.
- *Expected by hand:* shortfall up to friction / Kp = 1.1 / 22 = 50 mrad. Play of 2 to 30 mrad shows as the gap between motor and output angle.
- *Would change our minds:* a shortfall that does not halve when Kp doubles. Then the cause is not simple friction.
- *Load:* hardware. *Priority:* high.

**B. Connector hours**
- *Question:* do our plugs survive 20 hours of motion?
- *Why:* plugs and cables come up more than any other hardware fault in the OpenArm issues we read.
- *Method:* one joint's real cable and clamps on a moving test rig, low current, logging every data error and voltage dip.
- *Expected by hand:* at one cycle every 4 s, 20 h × 3,600 / 4 = 18,000 cycles.
- *Limit:* no failure in 20 hours only suggests, at 95% confidence, more than about 20 / 3 = 7 hours between failures. Run several cables, or longer.
- *Would change our minds:* any dropout with clamps fitted. Then use a latched plug or a different cable path.
- *Load:* hardware. *Priority:* high.

**C. Same gains, real and simulated**
- *Question:* how far do stop distance and sag move if the simulator uses the drive's true gains, a rated-torque limit and measured friction?
- *Why:* two of these arms ship simulator settings that do not match their motors.
- *Method:* rerun one existing joint case, changing one input at a time.
- *Expected by hand:* sag grows in proportion to 1 / Kp. A Kp 3.3 times lower gives 3.3 times the sag.
- *Would change our minds:* a change in stop distance larger than the margin we claim.
- *Load:* light. *Priority:* medium.

## Changed after challenge

| First version | Now | Why |
|---|---|---|
| Copy OpenArm's homing, "gently" | Do not copy the script. Use a stop as a check | 40°/s, no limits, unfinished zero step, and gravity on our joint exceeds its trip level |
| Homing method: high confidence | High for the numbers only | The final correction is an empty "TODO" |
| Step 0.05 rad to measure stiction | About 0.15 rad at Kp 22, and call it a lower limit | On our gear, friction and play would look alike |
| "By hand" sum confirms the friction | One measurement seen twice | The drive's torque comes from the same Kp and error |
| Another OpenArm simulator used 0.5 N·m | Removed | We could not find the file. The two we opened both use 0.04 N·m |
| Copy i2rt's stages and pass numbers | Copy the order only | 320 ms allows a free fall of about 0.5 m by hand |
| Latched plugs explain the good shoulder joints | Possible, not shown | Their unlatched power plugs stayed in too |
| Threadlocker was put on all arms | It was planned | The issue does not report the work or its result |
| "First code error did the damage" | Cause not stated | The issue says only that an error occurred |
| Simulator torque is too generous | It can be wrong either way | YAM's limit is reported as too low |
| Payload 4.1 kg | Includes the hand | Maker's own definition |
| Accuracy: "plan on about 3 mm" | Expect millimetres | The two papers use different measures |
| No comparison with our pages | Status added to each point | Two easy gaps: cable clamps and paint marks in the FIRSTJOINT steps |
