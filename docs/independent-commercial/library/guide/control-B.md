# Control software rules, collector B: what broke in open drive and robot code

*The checks and experiment cards on this page are ideas, not approved bench procedures. Do none with motor power until its procedure is approved.*

**Most published control failures we found were not bad gains. They were a lost link, an old target at switch-on, a wrong zero, or a limit nobody reported. Fix those four first, then tune.**

Collected 23 December 2026. Nothing here was run or measured by this project. "Code reading" means we read the source and did not execute it. Lines marked "our joint" are hand arithmetic on simulated or estimated values. The partner page, [control-A](control-A.md), covers textbooks and papers.

How sources were read: moteus and ODrive files were read directly in our vendor copies (moteus commit `dfd74db`, ODrive commit `3a2e4dd`). The ODrive copy is the older open 0.5 family, not the current closed Pro firmware. The haptics and friction papers were read as text. Other web pages were read through an automatic page reader, not line by line.

Terms: a **drive** is the motor controller board. A **setpoint** is the target sent to it. **kp** is stiffness (torque per position error). **kd** is damping (torque per speed error). A **watchdog** is a timer that acts when commands stop. **Bandwidth** is roughly the fastest change a loop or filter can follow.

| # | Rule | Strength |
|---|---|---|
| 1 | Turn on a deadline inside every drive, and check what it does to a loaded joint | Strong |
| 2 | Only a new, valid setpoint may restart that deadline | Strong |
| 3 | At every enable, set the target to the measured position first | Strong |
| 4 | Prove the zero before enabling: a wrong motor turn is 360° divided by the gear ratio | Strong |
| 5 | Keep kp / kd below 1 / (sample time + delay) | Medium to strong |
| 6 | Treat the speed filter as part of the loop, and check what its "Hz" means | Medium to strong |
| 7 | Set the gear ratio before tuning; changing it changes gains by the ratio squared | Strong |
| 8 | Send only moves the joint can do, then test the stop as well as the move | Medium to strong |
| 9 | Report the active limit, and trip when motion disagrees with the command | Medium |
| 10 | Refit gravity torque whenever the arm model or tool changes | Medium |

## 1. Turn on a deadline inside every drive, and check what it does to a loaded joint

**Rule.** Each drive needs its own command deadline. Check three things: it is on, it covers the mode you use, and its action can hold the load.

- **What failed:** a robot lost its computer link and kept driving at the last commanded speed. The first suggestion was a timer on the computer, which cannot help once the link is gone. A later reply pointed to the drive's own watchdog.
- **Defaults differ:**

| Drive | Default | Action |
|---|---|---|
| ODrive 0.5 source | off | error when enabled and expired |
| moteus | 0.1 s | damp towards zero speed, at most 5 N·m |
| i2rt YAM arm motors | 0.4 s | damping |

- **Mode trap:** in the moteus code, expiry is tested only in position mode and "stay within bounds" mode. We found no such test for direct current mode.
- **Load trap, our joint:** the default 5 N·m cap is below the 17.3 N·m load. At least 12.3 N·m is left to accelerate the arm downward. Pure damping cannot hold a load still at any cap. Our joint model already selects mode 10 (slow down, then hold) instead.
- **When it fails:** a tight deadline trips on a slow computer or bad wiring. Upkie robots dropped into moteus timeout mode, and the accepted cause was a missing or broken cable terminator. Fix the cause; do not switch the deadline off. i2rt warns that without it a failed gravity loop "can produce uncontrolled torque".
- **It is not a brake:** the action needs a working drive and supply.
- **Strength:** strong for having one: three independent makers plus a user failure. No universal time was found.
- **Sources:** [ODrive forum 10145](https://discourse.odriverobotics.com/t/last-input-vel-command-issue/10145) (user report). ODrive `Firmware/MotorControl/axis.hpp` lines 86-87 and `axis.cpp`, `watchdog_check`. moteus [timeout guide](https://github.com/mjbots/moteus/blob/main/docs/troubleshooting/timeout-mode-11.md); `fw/bldc_servo_structs.h` lines 644-654; `fw/bldc_servo_control.h` lines 1263-1280 and 1804-1809 (code reading). [i2rt README](https://github.com/i2rt-robotics/i2rt). [Upkie discussion 68](https://github.com/upkie/upkie/discussions/68).
- **Check in an hour:** in simulation, stop commands in each mode you use, with the load applied. Plot angle for one second.
- **Affects:** [ROBOTSTOP](../../topics/ROBOTSTOP.md), [WATCHDOG](../../topics/WATCHDOG.md).

## 2. Only a new, valid setpoint may restart that deadline

**Rule.** Number each setpoint inside the control calculation. Restart the timer only when the number advances and the checksum is right. Status requests and heartbeats must not count.

- **The hole, by code reading:** the ODrive 0.5 CAN handler restarts the watchdog before it looks at the message type. So a data request or heartbeat addressed to that axis keeps an old setpoint alive.
- **moteus is narrower, not immune:** a frame must write the mode register to become a command. A read-only frame does not. But we found no check that the command is new, so a stuck sender repeating one frame would keep it alive.
- **A working example:** the opendbc car safety code checks counter, checksum and age. A wrong counter adds to a score and a right one subtracts. At 5 the message is invalid. An age over 1 s also removes permission to control.
- **When it fails:** a counter made by the bus driver keeps rising while the control task is frozen. The car's 1 s is not a robot value.
- **Strength:** strong. One counterexample in code, one deployed design, and the safety protocol in control-A rule 10.
- **Sources:** ODrive `Firmware/communication/can/can_simple.cpp`, `do_command`, lines 58-60. moteus `fw/moteus_controller.cc`, `Poll` and `Write`, from line 600. [opendbc safety.h](https://github.com/commaai/opendbc/blob/master/opendbc/safety/safety.h), `update_counter`, `is_msg_valid`, `tick_copy`.
- **Check in an hour:** send one setpoint, then only status requests. Repeat with one setpoint copied forever. Both must time out.
- **Affects:** [WATCHDOG](../../topics/WATCHDOG.md), [STOPBOARD](../../topics/STOPBOARD.md).

## 3. At every enable, set the target to the measured position first

**Rule.** On every change into a controlling state, copy measured position into the target, set target speed to zero and clear old sums. Leave a fault only by an explicit stop, then enable.

- **What failed:** ODrive 0.5.3 fixed an axis that snapped to position 0 when entering closed loop in one trajectory mode. Version 0.5.2 had fixed the same kind of omission in step-and-direction mode. A separate robot-hand bug report describes joints moving up to 20° when a controller started; an old demand was suspected, not proved.
- **Why it works:** the first position error is then zero, so kp asks for no sudden torque.
- **Good pattern:** moteus leaves its timeout state only after a stop command, so late traffic cannot restart motion.
- **When it fails:** zero error also means zero holding torque. A loaded joint sags unless gravity torque is added before the brake opens. It also cannot help if the measured position is wrong (rule 4).
- **Strength:** strong. Repeated in one project and reported in another.
- **Sources:** [ODrive changelog](https://github.com/odriverobotics/ODrive/blob/master/CHANGELOG.md), 0.5.2 and 0.5.3 "Fixed"; the later pattern is `controller.cpp`, `control_mode_updated`. [Launchpad bug 936908](https://bugs.launchpad.net/bugs/936908) (user report, still open). moteus timeout guide, as in rule 1.
- **Check in an hour:** in simulation, leave an old target 20° away, then enable from every state. The first torque request should equal gravity torque only.
- **Affects:** [RECOVER](../../topics/RECOVER.md), [VIRTUALJOINT](../../topics/VIRTUALJOINT.md).

## 4. Prove the zero before enabling

**Rule.** A sensor on the motor side repeats every motor turn. Starting on the wrong turn gives an output error of 360° divided by the gear ratio. Check against an output sensor or a known pose before enabling.

- **What failed:** the Solo robot guide lists a zero wrong by exactly 40° as a known fault. Its gear is 9:1, and 360 / 9 = 40.
- **Our joint:** 360 / 15 = 24° per wrong turn. At 0.4 m that is 0.4 × 0.419 rad = 0.17 m at the hand.
- **A second kind of wrong angle:** LeRobot decoded the sign bit of some servo positions wrongly. Moving just below zero made the reading jump to about 32,700 counts. The fix was merged in October 2025.
- **Good pattern:** moteus can use an output encoder only to choose the correct turn, then use the finer motor encoder for control.
- **When it fails:** the output sensor's error plus gear play must stay under half a step: 12° for 15:1. The signs and zeros of both sensors must match. Slip is caught only if you keep comparing them.
- **Strength:** strong. The geometry is exact and the fault is documented.
- **Sources:** [Solo homing guide](https://open-dynamic-robot-initiative.github.io/robot_interfaces_solo/doc/homing.html). [LeRobot pull request 2223](https://github.com/huggingface/lerobot/pull/2223). moteus [dual encoder guide](https://github.com/mjbots/moteus/blob/main/docs/guides/dual-encoders.md).
- **Check in an hour:** unpowered, compare both sensors across the travel and across zero. In simulation, start on each neighbouring turn; the software must refuse to enable.
- **Affects:** [OUTPUTLOOP](../../topics/OUTPUTLOOP.md), [FIRSTJOINT](../../topics/FIRSTJOINT.md).

## 5. Keep kp / kd below 1 / (sample time + delay)

**Rule.** Use matching units, so kp / kd is in 1/s. Add sample time and all other delay. If kp / kd exceeds the inverse of that sum, expect ringing. If you need more stiffness, move the loop into the drive.

- **Where it comes from:** haptics research (touch devices that imitate walls) gives K < (B + b) / (T + td). K is stiffness, B is programmed damping, b is real friction damping, T is sample time and td is delay. Dropping b makes our version stricter.
- **For scale:** T = 1 ms and td = 4 ms gives kp / kd below 200 per second. T = 1 ms and td = 10 ms gives 91 per second.
- **Cross-check:** moteus suggests starting with kd at 1/100 of kp, a ratio of 100 per second. By this rule that suits a total delay below 10 ms, so it is easy in the drive and doubtful over a slow computer link.
- **The drive wins on speed:** moteus says torque control over its bus has about 15 times lower bandwidth than its own position loop.
- **When it fails:** the formula assumes small programmed damping and a rigid device. More kd is not a free cure: noise, delay and gear flexibility limit kd too. Use control-A rule 1 as well.
- **Strength:** medium to strong. A tested device stayed stable somewhat beyond the paper's own delayed limit, so that limit was cautious. It was one light device, not a geared joint, and the simple formula here is quoted from earlier work.
- **Sources:** Miandashti and Tavakoli, [stability with delay](https://www.ece.ualberta.ca/~tbs/pmwiki/pdf/IET-CTA-Miandashti-2014.pdf), equation 5, page 2; experiments in section 5, page 14 of the PDF. moteus [tuning guide](https://github.com/mjbots/moteus/blob/main/docs/guides/pid-tuning.md), step 3, and [control modes](https://github.com/mjbots/moteus/blob/main/docs/guides/control-modes.md), torque control caveat (maker's statement).
- **Check in an hour:** calculate the ratio. In simulation, add delay until the joint rings, and compare that delay with kd / kp.
- **Affects:** [FASTLOOP](../../topics/FASTLOOP.md), [VIRTUALJOINT](../../topics/VIRTUALJOINT.md).

## 6. Treat the speed filter as part of the loop, and check what its "Hz" means

**Rule.** Start with encoder and torque bandwidth equal. Change one at a time. Before copying a filter number between tools or firmware versions, check its definition.

- **What failed:** moteus used the filter's natural frequency where users expected its -3 dB frequency (where output falls to 71%). A setting of 100 Hz really passed about 248 Hz, 2.48 times more. The July 2025 firmware fixed it and converts saved settings.
- **Why it matters:** filtering less gives noise. Filtering more gives late speed, and late speed is late damping. The maker says too low a bandwidth can cause vibration and overshoot.
- **For scale:** PX4 drone software lists about 8 ms of delay for a 30 Hz filter, 3.8 ms at 60 Hz and 1.9 ms at 120 Hz. These belong to its filter type, not to moteus.
- **Starting point:** moteus now defaults both to 200 Hz.
- **When it fails:** coarse sensors such as Hall switches need a lower speed filter. Then lower kd and kp too.
- **Strength:** strong for the trade and the definition error; medium for "equal", which is one maker's choice.
- **Sources:** moteus maker's posts on [the filter correction](https://blog-575.pages.dev/2025/07/24/correcting-the-encoder-filter-frequency) and [default bandwidths](https://blog-575.pages.dev/2024/01/16/default-bandwidths-for-moteus), both opened on a mirror site. [PX4 filter guide](https://docs.px4.io/main/en/config_mc/filter_tuning.html), latency table.
- **Check in an hour:** feed the filter code a sine at its set frequency. A -3 dB definition gives 0.71 of the input. Record the delay too.
- **Affects:** [QUIETFW](../../topics/QUIETFW.md), [ENGINE](../../topics/ENGINE.md).

## 7. Set the gear ratio before tuning

**Rule.** Fix units, signs and gear ratio first. If gains are given at the output, the same motor-side feel needs them multiplied by the ratio squared.

- **What fails:** a user tunes without the gear setting, adds it later, and the joint becomes weak. moteus documents this as a common case.
- **Why squared:** the gear divides the angle error and also multiplies the torque.
- **For scale:** the maker's 8:1 example turns kp 4 into 256 (64 times). For our 15:1 joint the factor is 225.
- **Then tune in order:** ODrive sets the integral to zero, raises speed gain about 30% at a time until vibration, halves it, then raises position gain. moteus sets kp first, then kd. Follow the guide for your own loop structure. Do this in simulation or on an unloaded, guarded motor, not a loaded arm.
- **When it fails:** on drives whose gains stay in motor units, no conversion is needed. The conversion also ignores gear play and flexibility.
- **Strength:** strong for the arithmetic, with two makers stating the order. The 50% back-off is maker's advice, not a proven margin.
- **Sources:** moteus [limited torque guide](https://github.com/mjbots/moteus/blob/main/docs/troubleshooting/limited-torque.md), "Not stiff enough PID tuning". [ODrive tuning guide](https://docs.odriverobotics.com/v/latest/guides/tuning.html).
- **Check in an hour:** command a 0.01-turn output error with kd and integral at zero. Output torque must equal kp × 0.01.
- **Affects:** [GEARING](../../topics/GEARING.md), [FIRSTJOINT](../../topics/FIRSTJOINT.md).

## 8. Send only moves the joint can do, then test the stop

**Rule.** Always set speed and acceleration limits the loaded joint can meet. Test moves with unequal acceleration and braking, tiny moves, and targets changed mid-move.

- **Why it works:** an impossible target builds error, which later appears as overshoot. moteus warns that this also makes tuning difficult.
- **What failed at the end of moves:** an ODrive Pro motor hunted at about 0.2 Hz after arriving. The planner was at fault, not the gains. It happened when the acceleration limit was below the braking limit, and equal limits avoided it. moteus 1.0.0 separately fixed an oscillation near zero target speed. ODrive 0.4.12 fixed sudden jumps in planned position.
- **Useful diagnosis:** plot the target as well as the motion. If the target itself wobbles, stop changing gains.
- **When it fails:** limits tested on an empty arm can be impossible with a load or a low battery. An emergency stop must not wait for a gentle planned move.
- **Strength:** strong that planners fail this way (two projects, three faults); medium for the tuning benefit, which is maker's advice.
- **Sources:** [ODrive forum 10001](https://discourse.odriverobotics.com/t/setpoint-oscillations-in-trap-traj/10001). moteus tuning guide, "Acceleration limited trajectories", and [changelog 1.0.0](https://github.com/mjbots/moteus/blob/main/CHANGELOG.md). ODrive changelog 0.4.12.
- **Check in an hour:** run the planner alone over a grid of limits and move sizes. It must arrive, stop, and never exceed a limit.
- **Affects:** [MULTIAXIS](../../topics/MULTIAXIS.md), [ENGINE](../../topics/ENGINE.md).

## 9. Report the active limit, and trip when motion disagrees with the command

**Rule.** Log which limit is active in every sample. Add a trip for motion that contradicts the command.

- **Why it works:** a limited joint looks like a badly tuned one. moteus now reports separate codes for limits such as speed, power, voltage, current, temperature, torque and position.
- **A physical check:** ODrive trips when filtered mechanical power is below -10 W while electrical power is above +10 W. The motor should be braking, yet the drive is feeding it. Its code comment names a wrong encoder offset as the usual cause.
- **A simpler check:** moteus can trip on position or speed error, but both are off by default. Our joint model sets them (0.5 turn and 14 turns/s).
- **What failed:** the first ODrive version tripped on a motionless loaded motor, because winding heat counted as power. Subtract heating loss, and test a static hold.
- **When it fails:** a trip that only switches the motor off drops a loaded arm. It must also close the brake. A drive's self-check also cannot catch every fault in its own sensor.
- **Strength:** medium. Two drives do it, but we found no published false-trip or miss rate.
- **Sources:** moteus limited torque guide, "Output Limit Reasons"; [configuration reference](https://github.com/mjbots/moteus/blob/main/docs/reference/configuration.md), `servo.fault_position_error`. ODrive `controller.cpp` lines 434-441, `controller.hpp` lines 52-55, and changelog 0.5.2.
- **Check in an hour:** in simulation, add an encoder offset, block the joint, and hold a static load. The first two should be reported; the last must not trip.
- **Affects:** [GUARD](../../topics/GUARD.md), [FALSESTOP](../../topics/FALSESTOP.md).

## 10. Refit gravity torque whenever the arm model or tool changes

**Rule.** Store the gravity scale together with the exact model and tool it was fitted to. After any change, compare predicted and measured holding torque at several angles.

- **What failed:** links 2 to 5 of an earlier i2rt 7-joint arm model were 0.536 kg lighter than in the current one. The note does not say whether that is each or in total. The maker replaced the correction factors that had been fitted to that model.
- **For scale, our joint:** 0.536 kg at 0.4 m needs 0.536 × 9.81 × 0.4 = 2.1 N·m, about 12% of 17.3 N·m. This is only an illustration of size.
- **Why it works:** a scale factor can hide a wrong mass in the poses you tested, then be wrong in others.
- **When it fails:** sticky friction hides small errors. Approach each angle from both directions and average the two torques. Motor current gives estimated torque, not directly sensed output torque.
- **Strength:** medium. The physics is certain, but the failure is one project's record.
- **Sources:** [i2rt README](https://github.com/i2rt-robotics/i2rt), `gravity_comp_factor` note. Control-A rule 5 has the textbook case for gravity feed-forward.
- **Check in an hour:** in simulation, add 0.5 kg to the arm but not to the model. Record sag at five angles.
- **Affects:** [HOLDARM](../../topics/HOLDARM.md), [IMAGE](../../topics/IMAGE.md).

## Rules rejected, and why

- **"Add integral gain or a friction estimator until the last error disappears."** A German Aerospace Center (DLR) paper shows why this can hunt: correction builds while the joint sticks, then releases it. Its integral-type estimator oscillated in simulation at low gain, hardly at all at high gain. The version without an integral settled with a small error. So integral action is a choice, not a rule ([Kim and others](https://elib.dlr.de/132333/1/[final]TRO_friction_obs.pdf), section II-A and the simulation section, figure 4).
- **"Raise a gain until it vibrates, then use exactly 50%."** ODrive recommends it, but moteus only calls half the vibrating value roughly the stable maximum. The sources give no margin for a geared, loaded joint. It stays inside rule 7 as a start.
- **"Use one standard timeout, such as 100 ms."** We found 100 ms (moteus), 400 ms (i2rt), 1 s (opendbc) and 20 missed 1 ms commands ([Polymetis guide](https://facebookresearch.github.io/fairo/polymetis/troubleshooting.html), Franka arm). These protect different machines. Calculate yours from allowed fall.
- **"Higher bandwidth is always better."** It mainly adds noise once the loop is no longer limited by it. moteus also caps bandwidth at 1/30 of its control rate.
- **"Encoder bandwidth must be twice the outer loop."** One forum user's rule, seen only in search results and disputed there.
- **"Anti-windup code is always safe."** Anti-windup stops the integral growing at a limit. It is needed, but VESC firmware 3.66 broke braking through a new version of it, fixed in 4.00 ([issue 125](https://github.com/vedderb/bldc/issues/125)). The issue gives no mechanism, so the lesson is only: retest braking after changing it.
- **"Put every loop on the output encoder."** We found no drive maintainer's guide that supports this for geared joints. See control-A rule 6 on gear play.

## Gaps

- **Deadline for a loaded robot joint:** no recommended value was found. We searched ODrive, moteus, Upkie, i2rt and Franka-related pages.
- **State machines:** no measured comparison of designs was found. Rules 1 to 3 come from failures and code.
- **Backlash in open-drive forums:** one search returned only academic papers. That is a thin search, not proof of absence.
- **Mini Cheetah loop rates:** the thesis PDF refused automated access, so its figures are not used.

## Experiment cards

**Card 1: which messages keep a drive alive?**
Question: do status reads or repeated setpoints hold off the timeout? Why: rule 2 rests on code reading. Method: on the existing drive emulator, send one setpoint, then (a) nothing, (b) reads only, (c) the same setpoint repeatedly. Expected for moteus by hand: (a) and (b) time out at 0.1 s; (c) never does. Would change our minds: (b) stays alive or (c) times out. Load: light. Priority: high.

**Card 2: timeout under load, by mode.**
Question: what happens to the 17.3 N·m joint after command loss? Why: rule 1's mode and load traps. Method: in the joint model, stop commands in position mode with timeout modes 10 and 12, and in current mode. Expected: mode 10 holds if current and supply allow; mode 12 falls, with at least 12.3 N·m unopposed; current mode keeps its last command. Would change our minds: mode 12 holds, or current mode times out. Load: light. Priority: high.

**Card 3: delay against the kp / kd rule.**
Question: does rule 5 predict ringing for a geared joint? Why: its evidence is one light touch device. Method: fix kp / kd at 100 per second and raise total delay from 1 to 20 ms, with gear play off, then on. Expected: trouble near or somewhat above 10 ms, possibly earlier with play. Would change our minds: ringing below 5 ms without play. Load: light. Priority: medium.
