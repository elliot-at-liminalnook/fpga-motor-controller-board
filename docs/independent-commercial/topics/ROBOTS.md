# What real robots already do with bought drives

**Robots built on bought drives, or bought bare boards, already grip delicate things, make slow arm contact, balance and land small jumps. No published test we found meets Revision E's own limits.** Catching a slipping object is only partly shown. For most jobs the evidence is weaker than the job itself: it shows that the robot worked, not how accurately.

This is a survey of published work on 54 robots, arms and hands. We measured nothing. A drive is the electronics that power and control one motor. "Bought" means a finished drive, a motor with its drive inside, or a complete bought arm or gripper. A bare board is a cheap power stage or evaluation board running the team's own code.

| Drive | Robots |
|---|---:|
| Bought drive | 28 |
| Bought bare board | 5 |
| Own board | 7 |
| Made by the robot's maker | 3 |
| Not found | 11 |

## Which jobs have been shown

| Job | Best evidence | What it does not show | What Revision E asks |
|---|---|---|---|
| Hold weak objects | [FORTE](https://arxiv.org/pdf/2506.18960), Dynamixel servos: 91.9% of 310 grasps succeeded, including raspberries and crisps | Accuracy of the applied force. Its 0.187 N RMS error is for the finger's force *sensing* | 0.01 to 0.02 N |
| Catch a slip | FORTE notices slip within 100 ms. The [Chalmers gripper](https://arxiv.org/pdf/2410.19660), a bare board, raises force in 8.6 to 34.5 ms | How far the object slid, in either paper | At most 2 mm, in 20 to 30 ms |
| Arm contact | [Minimalist Compliance Control](https://arxiv.org/pdf/2603.00913), two bought drives: force *estimated from motor signals* was off by 0.69 ± 0.73 N and 1.05 ± 1.60 N in slow contact | How closely the arm held a target force, or a fast impact | React in 1.7 ms at a stiff wall |
| Balance | [WPI biped](https://digital.wpi.edu/downloads/zs25xc93c), VESC-based: about one fall per 14 minutes. [Ascento](https://arxiv.org/pdf/2005.11431), maxon and ANYdrive: about 1 s to recover from a swinging 2 kg weight | A tested start angle. WPI lists 3.5 degrees with no method | Recover from 3 degrees |
| Leg landing | [Solo](https://arxiv.org/pdf/1910.00093), bare boards: ten 0.24 m drops onto a force sensor, and a 0.65 m jump without damage | A full-size leg. Solo's joint gives at most 2.7 N·m | 34.56 N·m bursts |

Revision E's limits are estimates from [CLAIMS.md](../CLAIMS.md), not measurements.

## Slip is the clearest gap

- **The best published slip catches miss 2 mm.** A [tactile hand](https://arxiv.org/html/2602.16127v1) stopped slips after about 3, 19 and 20 mm. Grip rose about 220, 130 and 500 ms after the slip began or was noticed. We could not identify its drive.
- **That delay was not blamed on the drive.** The authors blame slow data streaming, which took 100 to 400 ms. They expect 35 to 40 ms from a tightly built version, but did not show it.
- **Chalmers is fast after the command.** The times are for 10% to 90% of a 5 to 25 N step. Settling took 69 to 100 ms, with 1.4 to 1.9 N of overshoot. Its slip controller ran at about 120 Hz.
- **Time matters because objects fall fast.** By our sum, an unsupported object falls 2 mm in 20 ms and 49 mm in 100 ms.

## Landing: useful, but small

- **Tello** is a leg on finished bought drives. It hopped 171 mm by the paper's figure, which means landing at 1.83 m/s. The same paper gives 275 ms in the air (printed as "275 s"), which means only 93 mm and 1.35 m/s. Folding the leg or the boom that guided it may explain the gap. Its controller used the laboratory force plate to know when it had landed. [Paper](https://arxiv.org/pdf/2203.00644)
- **AGILOped** is a 14.5 kg humanoid on bought MyActuator motors rated for 40 N·m peak. It jumps only about 10 cm. The authors say they cannot use full torque without a dedicated force controller, which is software. [Paper](https://arxiv.org/pdf/2509.09364)
- **The hardest landing we found** is a [1.8 m jump](https://pmc.ncbi.nlm.nih.gov/articles/PMC8540637/) on a rail, peaking near 3,000 N. The motor is custom. The paper does not name the drive.
- **A touch sensor helped Solo a lot.** In its drop tests, a foot switch felt the ground within 3 ms, against about 31 ms from motor current. At 2.17 m/s, the speed from a 0.24 m fall, 28 ms is about 61 mm of travel. Solo did not test a faster drive, so this does not rank sensors against drives.

## How fast bought drives follow a torque command

Torque bandwidth is the fastest change a joint can follow. Published figures on bought drives run from 10 to 150 Hz.

| Robot | Bandwidth | How it was tested |
|---|---:|---|
| [Doggo](https://arxiv.org/pdf/1905.04254), ODrive | 150 Hz | Sine wave from 4 to 12 N·m, load cell |
| [Pupper](https://arxiv.org/pdf/2110.00736), DJI C610 | 17 Hz | Sine wave of current, output torque measured. No cause given for the limit |
| [DexWrist](https://arxiv.org/pdf/2507.01008), moteus-n1 | 10.15 Hz | Worked out from a rise of about 34 ms to the full 3.75 N·m. The authors' target was 10 Hz |

Doggo's authors compare theirs with 104 Hz for MIT Cheetah 2. The tests differ, so the figures cannot be ranked, and none separates the drive from the gears and leg. Pupper's torque is also wrong by up to 28% at standstill, which its authors blame on friction. [TROT](https://arxiv.org/pdf/2505.12649) misjudges vertical foot force by 5.49 to 11.15 N RMS, which its authors blame on a simplified leg model.

## Why teams made their own boards

We found reasons for only 3 of the 7 own-board robots, plus Solo's later boards and their successors. Two more reasons come from teams that bought their power boards.

| Team | Reason given | Today |
|---|---|---|
| [Blue](https://arxiv.org/pdf/1904.03815) | Less wiring, fewer failures, lower cost | Weaker. Damiao sells a motor, drive and two encoders for $120. We did not match its torque |
| [Berkeley Humanoid](https://arxiv.org/pdf/2407.21781) | Compact, with low delay over EtherCAT, a fast wired network | Partly holds. Novanta sells small EtherCAT drives at $479 to $645 |
| [mjbots quad](https://hackaday.com/tag/mjbots-quad-a0) | ODrive did not suit it (a reporter's account) | Gone. Its board, moteus, is now sold |
| [Solo's later boards](https://arxiv.org/pdf/1910.00093) | Smaller and lighter | Weaker. A moteus-r5 is $89. We did not compare sizes |
| [ODRI's newer boards](https://raw.githubusercontent.com/open-dynamic-robot-initiative/open-motor-driver-initiative/master/README.md) | Closed industrial drives block custom low-level control. Cheap open ones limit performance | Holds for those needs. Its own page says bought is often easier and cheaper |
| [Berkeley Humanoid Lite](https://arxiv.org/pdf/2504.17249) (bare board) | Cost, openness, easy to source | Holds on cost. Its board is $19 |
| [Chalmers gripper](https://arxiv.org/pdf/2410.19660) (bare board) | Bought grippers lack fast force control | Holds for complete grippers |

Prices come from [MARKET.md](../MARKET.md). None of these reasons mentions finer current sensing or an independent motor cut-off. With so few teams, that silence is weak evidence.

## Safety cut-offs

We found a stop method for 9 of the 54. Four cut motor power: Doggo, MEVIUS, MEVITA and ToddlerBot. Three stop in software: Upkie, Reachy 2 and DIABLO. OpenArm lists a stop button as a work-cell add-on. AR4 has a stop button, but its page does not say what it cuts. We found no separate cut-off on each drive and no published stop timing.

## What this means for Revision E

Bought drives are a sound starting point for balance, slow contact and general gripping. Test two things before deciding on custom boards: stopping a slip within 2 mm, and a hard landing at full torque. For slip, start with a fingertip sensor, a short data path, and a fast bought drive or bare board.

## Review corrections

A reviewer raised eleven objections. We checked each against the stored papers and accepted all of them, with three limits:

- **Doggo.** Its 150 Hz is now included. We did not adopt the reviewer's view that mechanism and test size mostly set these bandwidths, because no paper separates them from the drive.
- **Slip bench test.** The old report quoted 185 ms and 2.8 mm. Those came from a scripted force ramp, so they are gone. The paper does not say whether 2.8 mm leaves out the earlier slide, so we do not claim it.
- **MAGPIE.** Its 0.08 N is a command step, not an accuracy, so the "8 times too coarse" ratio is gone. So is the matching ratio for FORTE.

We also found that DIABLO's motor comes from the robot's own maker, and moved it out of "not found". TriFinger moved into it, because its paper does not say which version of Solo's boards it uses.

## All 54 robots

"Unknown" means we did not find it in the pages we stored. Rates, bus, sensors, stop method and the snippet behind each cell are in [robots.json](../../../independent/commercial/studies/robots/robots.json).

| Robot | Drive type | Drive | Published result | Sources |
|---|---|---|---|---|
| FORTE gripper | bought | Dynamixel XM430 servos, current-based position mode | force sensing off by 0.2 N RMS over 0-8 N; 91.9% of 310 grasps succeed; slip noticed within 100 ms | [1](https://arxiv.org/pdf/2506.18960v1) [2](https://arxiv.org/pdf/2506.18960) |
| MAGPIE gripper | bought | Dynamixel AX-12 servos | commanded steps of 0.08 N, from a line fitted to force gauge readings; not an accuracy | [1](https://arxiv.org/pdf/2403.07832) [2](https://arxiv.org/pdf/2402.06018) |
| LEAP Hand | bought | Dynamixel servos with U2D2 adapter | finger holds 19.5 N before slipping or bending | [1](https://arxiv.org/pdf/2309.06440) |
| RUKA hand | bought | Dynamixel servos and tendons | unknown | [1](https://arxiv.org/pdf/2504.13165) |
| ORCA hand | bought | Dynamixel or Feetech servos, named in its software | over 10,000 cycles, about 20 h | [1](https://raw.githubusercontent.com/orcahand/orca_core/main/README.md) [2](https://arxiv.org/pdf/2504.04259) |
| MIDAS Hand | bought | Dynamixel XM335 servos | motor settles at 49 C under load | [1](https://arxiv.org/pdf/2607.14487) |
| EyeSight Hand | bought | moteus-n1 for main joints; TI DRV8876 chips on small brushed motors | unknown | [1](https://arxiv.org/pdf/2408.06265) |
| Berkeley QUAD Hand | unknown | SteadyWin and CubeMars geared motor units (drive electronics not stated in what we read) | unknown | [1](https://arxiv.org/pdf/2609.27240) |
| ROBEL D'Claw and D'Kitty | bought | Dynamixel servos | unknown | [1](https://arxiv.org/pdf/1909.11639) |
| Allegro Hand | unknown | unknown | finger holds 8.5 N (tested by the LEAP team) | [1](https://arxiv.org/pdf/2309.06440) |
| MIT reflex gripper | own | Mini Cheetah style arm; bought Dynamixel XM430 fingers | unknown | [1](https://arxiv.org/pdf/2209.11367) |
| Chalmers slip-aware gripper | bare board | DRV8302 board, ESP32 | force rise 8.6-34.5 ms (10-90% of a 5 to 25 N step), settled in 69-100 ms, 1.4-1.9 N overshoot | [1](https://arxiv.org/pdf/2410.19660) |
| Best and Fakhari two-finger hand | bare board | DRV8302 boards | unknown | [1](https://arxiv.org/pdf/2405.18730) |
| Tactile slip-reflex hand | unknown | unknown | closed loop: slips stopped after about 3, 19 and 20 mm | [1](https://arxiv.org/html/2602.16127v1) |
| DDHand | bare board | TI LaunchPad and DRV8301 booster boards | unknown | [1](https://roboticsproceedings.org/rss15/p53.pdf) |
| TriFinger | unknown | electronics based on Solo's; which board version is not stated | unknown | [1](https://arxiv.org/pdf/2008.03596) |
| Weiss WSG-50 with gel tactile finger | bought | complete bought gripper | slip detected correctly 86.25% of 240 tests | [1](https://arxiv.org/pdf/1810.13381) |
| York per-finger slip hand | unknown | unknown | motor responds 0.02-0.30 s after a slip; slide distance not given | [1](https://pmc.ncbi.nlm.nih.gov/articles/PMC12926654/) |
| ALOHA | bought | ViperX arms with Dynamixel servos | maker's accuracy 5-8 mm, payload 750 g | [1](https://arxiv.org/pdf/2304.13705) |
| OpenArm 2.0 | bought | Damiao motors with built-in drives | unknown | [1](https://www.cnx-software.com/2026/09/30/openarm-2-0-an-open-source-7-dof-robot-arm-with-qdd-joints-bilateral-force-feedback-in-hand-camera/) |
| DexWrist | bought | moteus-n1 | torque bandwidth 10.15 Hz, worked out from rise time at the full 3.75 N m; 0.33 N m to backdrive | [1](https://arxiv.org/pdf/2507.01008) |
| ARX arm, Minimalist Compliance Control | bought | bought arm with roughly 10:1 motors | force estimate off by 1.05 +/- 1.60 N against an ATI Mini45, slow contact | [1](https://arxiv.org/pdf/2603.00913) |
| TinyARM-X | bought | Dynamixel XL330 | unknown | [1](https://arxiv.org/pdf/2611.24554) |
| FACTR leader arm | bought | Dynamixel XM430 and XC330 | unknown | [1](https://arxiv.org/pdf/2502.17432) |
| Blue | own | own board per servo | position bandwidth 7.5 Hz, repeats within 4 mm | [1](https://arxiv.org/pdf/1904.03815) |
| Reachy 2 | own | own Poulpe boards; early version used bought TMC4671 boards | unknown | [1](https://raw.githubusercontent.com/pollen-robotics/firmware_Poulpe/develop/README.md) |
| AR4 | unknown | Teensy and Arduino Nano controllers; power stage not found | unknown | [1](https://raw.githubusercontent.com/ycheng517/ar4_ros_driver/main/README.md) |
| Upkie | bought | moteus | unknown | [1](https://raw.githubusercontent.com/upkie/upkie/main/README.md) |
| Ascento | bought | maxon EPOS4 wheels, ANYdrive hips | recovers in about 1 s after a swinging 2 kg weight hits it (newer controller) | [1](https://arxiv.org/pdf/2005.11435) [2](https://arxiv.org/pdf/2005.11431) |
| WPI wheeled biped | bought | VESC-based controller, special firmware build | 3.5 degrees listed as the largest recovered angle, no method given; one fall per 14 min | [1](https://digital.wpi.edu/downloads/zs25xc93c) |
| DIABLO | maker | M1502D direct-drive motor, from the company that makes the robot | unknown | [1](https://arxiv.org/pdf/2407.21500) |
| Six-joint wheeled biped (2511.06397) | unknown | unknown | pushed 0.41 m, pitched 7.34 degrees, recovered | [1](https://arxiv.org/pdf/2511.06397) |
| Stanford Doggo | bought | ODrive | torque bandwidth 150 Hz (4-12 N m sine, load cell); leg force error 2.8% and 5.3%; jumps 1.14 m | [1](https://arxiv.org/pdf/1905.04254) |
| Stanford Pupper | bought | DJI C610 with M2006 motor | torque bandwidth 17 Hz; torque off by up to 28% at standstill | [1](https://arxiv.org/pdf/2110.00736) |
| TROT | bought | moteus r4.5/r4.8 | vertical foot force error 5.49-11.15 N RMS against a force plate | [1](https://arxiv.org/pdf/2505.12649) |
| Tello leg | bought | Advanced Motion Controls FM060-CM-25, analog command | hopped 171 mm (275 ms in the air) and landed on a force plate, which also told the controller when it touched down | [1](https://arxiv.org/pdf/2203.00644) |
| Barkour | bought | Elmo G-SOLTWIR drives | unknown | [1](https://arxiv.org/pdf/2305.14654) |
| MEVIUS | bought | T-Motor AK70-10 | unknown | [1](https://arxiv.org/pdf/2409.14721) |
| MEVITA | bought | T-Motor AK10-9 and AK70-10 | unknown | [1](https://arxiv.org/pdf/2508.17684) |
| HASTA hopper | bought | moteus | unknown | [1](https://arxiv.org/pdf/2508.02873) |
| ToddlerBot | bought | Dynamixel servos | arm force estimate off by 0.69 +/- 0.73 N against an ATI Mini45, slow contact | [1](https://arxiv.org/pdf/2502.00893) [2](https://arxiv.org/pdf/2603.00913) |
| Berkeley Humanoid Lite | bare board | ST B-G431B-ESC1 boards, $19 | torque within 0.5 N m of a load cell | [1](https://arxiv.org/pdf/2504.17249) |
| Berkeley Humanoid | own | own boards | unknown | [1](https://arxiv.org/pdf/2407.21781) |
| Duke Humanoid | unknown | Motorevo geared motors (drive electronics not stated) | unknown | [1](https://arxiv.org/pdf/2409.19795) |
| MIT Humanoid | own | stronger version of the Mini Cheetah board | unknown | [1](https://arxiv.org/pdf/2104.09025) |
| Solo | bare board | TI evaluation boards with booster cards in the paper's tests; the team later shrank them | ten 0.24 m drops onto a force sensor; leg jumps 0.65 m; touch seen in 3 ms by switch, 31 ms by motor current | [1](https://arxiv.org/pdf/1910.00093) |
| Mini Cheetah | own | own boards | ran 3.7 m/s on a treadmill, speed from its own sensors | [1](https://raw.githubusercontent.com/bgkatz/3phase_integrated/master/README.md) [2](https://arxiv.org/pdf/1909.06586) |
| AGILOped | bought | MyActuator RMD X6-40 with built-in drive | 14.5 kg robot jumps about 10 cm and lands; contact force worked out from joint torque | [1](https://arxiv.org/pdf/2509.09364) |
| Symmetric jumping leg | unknown | custom motor and 17.4:1 gear; drive maker not stated | 1.8 m jump on a rail; landing peak about 3000 N | [1](https://pmc.ncbi.nlm.nih.gov/articles/PMC8540637/) |
| mjbots quad A0 | own | moteus, designed for this robot | unknown | [1](https://hackaday.com/tag/mjbots-quad-a0) |
| Raibo | unknown | robot built in-house; drive not stated | unknown | [1](https://arxiv.org/pdf/2506.02835) |
| Unitree Go1 | maker | maker's own motor unit | outside force estimate off by 3.1 N at 49 N and 5.1 N at 45 N | [1](https://www.unitree.com/go1/motor) [2](https://arxiv.org/pdf/2609.34222) |
| Unitree A1 landing study | maker | unknown | 0.8 m jumps onto uneven ground | [1](https://arxiv.org/pdf/2509.12776) |
| HECTOR | unknown | unknown | unknown | [1](https://arxiv.org/pdf/2312.11868) |

## Reproduce

Run from the repository root. All sources were read on 2026-12-21.

```
independent/commercial/bin/light python3 -I independent/commercial/studies/robots/fetch.py
independent/commercial/bin/light python3 -B independent/commercial/studies/robots/check.py
independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_robots
```

## What this does not show

- **That custom drives do no better.** We hardly searched the custom side. Only 7 rows use own boards, and none reports an instrumented result for one of the five jobs.
- **That a missing result cannot be done.** Our searches were short. 184 of 324 cells are unknown, which reflects our search as much as the robots.
- **How often bought drives fail.** Successes get published. Burnt drives and abandoned designs mostly do not.
- **The state of the field.** We chose the robots by hand, and their tests differ in load, speed and instruments.
- **That we read every source correctly.** The checker only confirms that each snippet is in our stored copy.
- **That every source can be fetched again unchanged.** We re-downloaded the 12 main papers and all 41 snippets taken from them were found. The rest were not re-tested.
- **Three sources we could not get.** The Katz thesis on the Mini Cheetah drive, a CMU thesis on direct-drive hands, and K-Scale's documentation did not download.
