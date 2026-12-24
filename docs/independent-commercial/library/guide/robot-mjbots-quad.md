# mjbots quad robots: what to copy, what to avoid

*The checks and experiment cards on this page are ideas, not approved bench procedures. Do none with motor power until its procedure is approved.*

**Copy five habits: keep healthy joints working after a fault, plan for a battery that refuses energy, zero joints in a fixture, time the torque, and guide moving cables. Do not copy the robot's exact settings.** Its joints peak at 12.5 to 16 N·m, its simulator assumes a 23 V supply, and it has no brake that we could find. Ours need 10 to 60 N·m at up to 37.8 V, with a brake.

**Our design already follows most of this on paper.** Three gaps remain: no zeroing fixture for the robot, no stiffness rule for the motor sensor's mount, and no moving-cable test in the main plan.

**The check also found two things to fix in our own pages:**

1. [PACKAGE](../../topics/PACKAGE.md) leaves the drive's regeneration limit off because it "takes braking torque away". The drive's code says it does not change the braking current (rule 2).
2. The drive's 5 N·m cap after lost commands means 5 N·m at the **motor** with our settings, or 75 N·m at the joint. If somebody sets the gear ratio in the drive, the same number means 5 N·m at the **joint**, too little to hold our arm (rule 1).

Written 2026-12-23 and challenged the same day. Web pages and the quad code were read through a tool that summarises them, so check a number at its link before designing to it. The moteus code was read directly, in our copy at commit dfd74db. Nothing here was measured by us. "By hand" marks our own sums. Our project's figures are simulation or estimates.

**One maker, one robot family.** Almost every fact below comes from the same person's blog and code. It proves that something can happen, not how often.

## Terms

- **A0 and A1:** the 2019 and 2020 versions of the robot.
- **qdd100:** the maker's own joint: motor, 6:1 planetary gear and moteus drive in one housing.
- **Zero-velocity mode (12):** the drive resists motion but holds no position. A loaded joint sinks.
- **Mode 10:** the drive slows to a stop, then holds that position.
- **Regeneration:** a braked motor works as a generator and pushes energy back into the supply.
- **Flux braking:** the drive burns that energy as heat in the motor winding.
- **Play (backlash):** how far the output moves before the gear teeth touch.

## The robots in numbers

| Item | Value | Evidence |
|---|---|---|
| A0 mass | 9.5 kg without battery | Maker, [September 2019 log](https://hackaday.io/project/167845/log/169413-september-2019-update) |
| A0 leg | about 1.9 kg with its servos; mostly printed PETG; belt of 6 mm pitch, 15 mm wide | Same log |
| Top speed | A0 about 0.3 m/s; A1 2.5 m/s | Same log; [A1, 2020-11-05](https://hackaday.io/project/167845/log/185777-more-speed-25ms). Test method not given |
| qdd100 peak torque | 12.5 to 15 N·m, varying by unit. Beta 2 is listed at 16 N·m | Measured by the maker, number of units not given, [2020-03-25](https://blog.mjbots.com/2020/03/25/ground-truth-torque-testing-for-qdd100/); specification, [2021-02-04](https://blog.mjbots.com/2021/02/04/qdd100-beta-2/) |
| qdd100 play | ±0.2° (beta 1), ±0.1° (beta 2) | Maker's specification, load not stated, same 2021 post |
| Control rate on the robot | 400 Hz (0.0025 s) | Code, [`quadruped_config.h`](https://github.com/mjbots/quad/blob/main/mech/quadruped_config.h), `period_s` |
| Command and read 12 drives, plus the motion sensor | about 740 µs | Measured with an oscilloscope, [2020-06-26](https://blog.mjbots.com/2020/06/26/measuring-the-pi3hat-r4-2-performance/) |

By hand, ±0.1° of play is 0.2° in total. At a hand 0.4 m out that is 0.4 × 0.2 × π/180 = 1.4 mm.

By hand, 24 drives on the same interface would need roughly 2 × 740 = 1,480 µs. That fits a 400 Hz loop (2,500 µs) but not a 1 kHz one. It is a scaling guess, not a measurement.

## Five habits to copy

### 1. When one drive fails, never switch off the healthy joints by reflex

- **What happened.** After about an hour outdoors on a warm day, one servo reached its temperature limit. The gait program cut the other servos within a few milliseconds. The 10 kg robot fell hard and a leg snapped ([2019-10-11](https://blog.mjbots.com/2019/10/11/failing-more-gracefully/)).
- **What they changed.** A drive that stops hearing commands goes to zero-velocity mode. A fault in one drive also sends the healthy ones there.
- **In the later code.** `DoControl_Fault()` sends zero-velocity mode to all 12 joints, with 1.5 times the normal damping. Four things trigger it: a servo fault, a tilt above 45°, a supply below 16 V, or standing up for more than 10 s ([`quadruped_control.cc`](https://github.com/mjbots/quad/blob/main/mech/quadruped_control.cc)).
- **When it fails.** The faulted drive itself lets go: in fault, moteus runs its stopped routine (`fw/bldc_servo_control.h`, `case kFault`). Only a brake or the neighbours can help that joint.

**Does it suit our joints? The habit does, the mode does not.**

- **It sinks too fast.** By hand, with [PACKAGE](../../topics/PACKAGE.md)'s damping at 15:1 (0.417 N·m per motor turn/s), the joint feels 0.417 / 2π × 15² = 14.9 N·m per rad/s. A 17.3 N·m load then sinks at 17.3 / 14.9 = 1.16 rad/s, or 0.46 m/s at the hand. Gear friction would slow it.
- **With the delivered damping it is close to a drop.** That setting is 0.05, about 8 times weaker (`fw/bldc_servo_structs.h` line 714). By hand the steady speed would be 3.9 m/s, more than the arm can reach in a 0.4 m fall.
- **The 5 N·m cap depends on one setting.** The drive multiplies torque by `rotor_to_output_ratio` before turning it into current. PACKAGE leaves that at 1, so the cap is 5 N·m at the motor: 5 × 15 = 75 N·m at the joint, and it never limits this load. With the ratio set to 1/15 the cap is 5 N·m at the joint, and 17.3 − 5 = 12.3 N·m still pulls the arm down.
- **Mode 12 copies the last command's damping scale.** `ISR_DoZeroVelocity` uses `data->kd_scale`. If the last command set it to 0, as a torque-only controller may, there is no damping at all. Mode 10 starts from the normal scales.
- **A commanded zero-velocity mode has no time limit.** The timeout check covers only position and stay-within-bounds modes. If the computer dies after ordering it, the drive stays there.

**Against our project: followed, and taken further.**

- PACKAGE chooses mode 10 after 50 ms of silence, not the delivered mode 12 after 100 ms.
- In our simulated step with one silent drive, the best rule survived 229 of 288 trials in mode 10 and 139 of 288 in mode 12 ([STEPPING](../../topics/STEPPING.md)).
- [ROBOTSTOP](../../topics/ROBOTSTOP.md) moves the healthy joints on purpose: foot down, then stand. When a whole limb was cut in mid step it fell in 22 of 76 runs, against 56 of 76 when the other drives just held still.

**Strength:** strong for "do not cut everything": one real failure, plus our own simulation. Weak for zero-velocity mode as the answer: no drop speed was published.
**Check in an hour:** on an unloaded bench motor, stop the commands and record the mode, the delay and the torque. Repeat with the last damping scale at 0.
**Affects:** PACKAGE, ROBOTSTOP. PACKAGE should warn that the cap changes meaning with the ratio.

### 2. Assume a full battery will refuse braking energy

- **What happened.** On a nearly full battery, jumping pushed energy back into the supply. Raising the voltage limit did not help. The maker's working theory is that the battery's protection disconnected it. The voltage then spiked, every servo faulted and the supply died ([2019-11-04](https://blog.mjbots.com/2019/11/04/flux-braking-with-the-moteus-controller/)).
- **What they changed.** They added flux braking to moteus. Afterwards the robot jumped "for a while" without a fault ([2019-11-07](https://blog.mjbots.com/2019/11/07/successful-pronking/)). No voltage trace was given.
- **The maker's numbers.** A battery helps only if it is never charged above about 75 to 80%. Set the voltage limit at least 5 V above the highest expected supply. Stay at 8 cells or fewer (33.6 V) for sharp braking without an always-attached battery that can take charge ([electrical setup guide](https://mjbots.github.io/moteus/guides/electrical-setup)).
- **When flux braking fails.** It follows a filtered voltage, so a fast rise can beat it. The maker now recommends `servo.max_regen_power_W` as a second defence, without test data ([2026-06-11](https://blog.mjbots.com/2026/06/11/limiting-the-maximum-regen-power-in-moteus/)).

**Does it suit our joints? As a backup only.** Burning energy in the motor needs winding resistance, and our motor has little.

- By hand, the M8325s has 0.024 Ω per phase. At PACKAGE's 60 A limit the extra heating current burns at most 1.5 × 60² × 0.024 = 130 W.
- PACKAGE's worst case is 647 W returned by one heavy joint. So about 517 W would still reach the supply. We need the separate clamp, a resistor that burns the energy.
- For an ordinary lowering it is plenty: 17.3 N·m at 2 rad/s is only 35 W.

**A reason in our pages looks wrong.** PACKAGE says a regeneration limit takes braking torque away. The code comment says the braking current is not modified (`fw/bldc_servo_structs.h` lines 663 to 669). The two currents are also limited separately (`ISR_DoCurrent`). Torque can still fall indirectly: extra heat can make the drive cut its current, and the power and voltage limits act on both currents together. **So the setting deserves a test instead of a flat "off".** Confidence: high for the code, medium for a real joint, since nobody has shown a loaded test.

**Against our project: followed, with one known departure.**

- [ROBOTPACK](../../topics/ROBOTPACK.md) has clamps and backup diodes, and simulates the battery cut off: at most 41.0 V with working clamps.
- PACKAGE's voltage limit is the full battery plus 10 V, more than the 5 V asked.
- **Departure:** 9 cells, not 8. ROBOTPACK and [REGEN](../../topics/REGEN.md) already say so openly.

**Strength:** strong that a battery can refuse charge: the maker's guide says it too. Medium on this robot's cause, which is a theory.
**Check in an hour:** on paper, add up the braking energy of all joints on one branch, and assume the battery takes none.
**Affects:** PACKAGE (reason for `servo.max_regen_power_W`), REGEN, ROBOTPACK.

### 3. Zero every joint in a fixture, and refuse to start in a wrong pose

- **What they did.** Zeroing by eye with foam and bubble wrap sometimes took several tries. Two fixtures brought repeatability under half a degree ([2020-05-06](https://blog.mjbots.com/2020/05/06/leg-zeroing-fixture/)). That is the spread between tries, not the error against a true angle.
- **What that is worth.** By hand, 0.5° at 0.4 m is 0.4 × 0.5 × π/180 = 3.5 mm.
- **The hidden trap.** A sensor on the motor side cannot tell which motor turn it is on. With 6:1 gearing the output repeats every 360/6 = 60°, so the start pose must be right within ±30°. At 15:1 it repeats every 24°, so the margin is only ±12° (by hand).
- **Their check.** The program faults if a joint reads more than 15° away from the start pose. The code comment says this catches only some errors ([`quadruped_config.h`](https://github.com/mjbots/quad/blob/main/mech/quadruped_config.h), `rezero_threshold_deg`). By hand, a joint that is 55° off reads as 5° off and passes.
- **Redo it** after taking a leg apart or after a belt skips. Centre the leg in its remaining play first ([A1 manual](https://github.com/mjbots/quad/blob/main/docs/quada1/README.md)).

**Does it suit our joints? The fixture does. The 15° threshold does not.** At 15:1 a wrong reading never exceeds 12°, so a 15° check could never fire. The same half-way choice would be 6° for us. A second sensor on the output is better, because it finds the right turn ([dual encoders](https://mjbots.github.io/moteus/guides/dual-encoders)). That guide's settings use a gear ratio below 1, which triggers the cap change in rule 1.

**Against our project: half followed.**

- **Followed:** [RECOMMENDATION](../../RECOMMENDATION.md) puts a second sensor after the gears on every loaded joint. The paper [start check](../procedures/start-angle.md) compares both sensors with a stored angle.
- **Known holes:** a joint sensor that slips near 24° while off fools the fit check ([VIRTUALJOINT](../../topics/VIRTUALJOINT.md)). A slipped *motor* magnet passes both start checks.
- **Missed:** we found no zeroing fixture, or allowed zero error, in the procedures, bench and test folders.

**Strength:** strong for the geometry, medium for the 0.5°.
**Check in an hour:** zero one unpowered joint ten times in the fixture and record the spread.
**Affects:** VIRTUALJOINT, the calibration rules, the start check.

### 4. Measure torque with a bar and a scale, then time how long it lasts

- **Method.** Bolt the joint down, press a 1 m bar on a digital scale and log current against force ([2020-03-25](https://blog.mjbots.com/2020/03/25/ground-truth-torque-testing-for-qdd100/)). Force in newtons times 1 m gives the torque.
- **What it found.** Torque per amp was slightly below the estimate from the motor's speed rating. It also fell off sooner at high current than expected.
- **How long it lasted.** Started at 20 °C, in still air, with no added cooling ([2020-08-07](https://blog.mjbots.com/2020/08/07/up-rating-the-qdd100-beta-thermal-bounds/)). The post does not say whether the joint was turning:

| Torque | Time until the drive limits itself |
|---|---|
| 12.5 N·m | under 5 s |
| 10 N·m | 30 s |
| 8 N·m | 120 s |
| 6 N·m | 300 s |
| 4 N·m | 800 s |
| 2.5 N·m | no limit reached |

- **The rule.** Never size a holding joint from the peak figure. Here the torque that lasted was 2.5 / 12.5 = 20% of peak.
- **When it fails.** The 20% belongs to this joint and this cooling. A fan, a bigger motor or a warm room changes it.

**Does it suit our joints? Yes, with a stronger rig.** By hand, our heavy joint's peak is about 60 A × 0.083 N·m/A × 15 = 75 N·m before losses. That is 75 N, or 7.6 kg, on a scale 1 m out. The maker held his pipe with set screws, which we would not trust at five times the torque. Keep people clear of the bar: a joint that slips or restarts swings it.

**Against our project: followed on paper.**

- By hand, holding 17.3 N·m needs 17.3 / 15 / 0.083 = 13.9 A before gear friction, or 23% of the 60 A peak. That is close to the maker's 20%.
- The motor's maker allows 40 A in still air. Our simulated drive with its fan holds 30 A at standstill ([THERMAL](../../topics/THERMAL.md)). Neither has been measured by us.
- [FIRSTJOINT](../../topics/FIRSTJOINT.md) checks torque with known weights and holds a current until the heat levels off.
- **Small gap:** neither page asks for a table of torque against time like the one above. It would be the most useful single result of the bench day.

**Strength:** strong for the method and this joint. The maker measured it and stated most conditions.
**Affects:** THERMAL, FIRSTJOINT.

### 5. Guide every moving cable, then cycle it

- **What happened.** The harness was replaced repeatedly as the robot wore through its loose routing.
- **What they changed.** Split nylon conduit, held by a printed form at each joint, keeps the bend wide. It ran about 100,000 leg cycles with no degradation seen ([2020-10-22](https://blog.mjbots.com/2020/10/22/new-leg-cable-management/)). The rig, the inspection method and the bend radius are not given.
- **What that is worth.** By hand, at 2 cycles a second it is 100,000 / 2 / 3,600 = 14 hours of walking. That is an entry test, not a lifetime.
- **Power wiring.** For more than 3 drives on one cable, the maker advises T branches spliced into the cable instead of passing power through each drive's connector. XT30 plugs need strain relief. Genuine ones are rated for 1,000 insertions ([electrical setup guide](https://mjbots.github.io/moteus/guides/electrical-setup)).

**Does it suit our joints? The guide does. The count is too low.** Our own [wear page](../wiring/wear.md) puts 500 hours of stepping at 1.8 million bends, 18 times more. It also cites robot cable guaranteed for 5 to 10 million twists, with a moving bend radius of at least 8 cable diameters.

**Against our project: followed in the library, missed in the main plan.** The wear page and its bend-test card cover this. We found no conduit, bend radius or strain-relief rule in the topic pages or RECOMMENDATION.

**Strength:** medium. One rig, one harness, no failure point found.
**Affects:** [the wiring report](../wiring/REPORT.md), ROBOTPACK, FIRSTJOINT.

## Three things to avoid

### 1. Printed plastic in the path that carries a fall

| Part | What happened | Change |
|---|---|---|
| First feet | Snapped after about an hour of walking | New foot; its weak area was later made 4 times thicker ([2020-06-10](https://blog.mjbots.com/2020/06/10/another-foot-failure/)) |
| First body | Judged close to failing after a few hours of walking; about 35 hours to print; only 4 of 6 shoulder bolts fitted | Bolted plates ([2019-10-25](https://blog.mjbots.com/2019/10/25/quad-a0-chassis-v2-design/)). The old one broke off at a corner after a fall ([2019-11-06](https://blog.mjbots.com/2019/11/06/quad-a0-chassis-v2-final-assembly/)) |
| Knee stud | Sometimes sheared between print layers | Machined 6061 aluminium ([2020-02-10](https://blog.mjbots.com/2020/02/10/mk2-leg-knee-stud/)) |
| Motor housing | 1.5 mm PETG split between its layers under a walking robot of about 20 lb (9 kg) ([2019-05-22](https://blog.mjbots.com/2019/05/22/results-from-maker-faire-2019/)) | 3 mm glued ring as a stopgap ([2019-05-23](https://blog.mjbots.com/2019/05/23/working-around-motor-shroud-failures/)), then aluminium in the next design ([2019-11-15](https://blog.mjbots.com/2019/11/15/moteus-servo-mk2/)) |

- **The rule.** Print guides, covers and fixtures. Machine whatever carries a landing or a brake stop.
- **Why it matters more for us.** Our simulated brake stop puts 84 N·m on the gear, 105 N·m by hand with the strongest brake ([PARTS](../../../../independent/commercial/joint/outside/PARTS.md)). That is 7 to 8 times the qdd100's 12.5 N·m peak.
- **Plan for repeats.** The A1 foot and lower leg took about six versions ([2020-11-09](https://hackaday.io/project/167845/log/185938-november-2020-update)).
- **When it fails.** Printing is right for the first fit check. A printed part can also carry load if it is thick and its layers run the right way: the A1 still had printed upper legs.
- **Against our project: followed.** Our [brake study](../openmech/brake.md) allows plastic for covers and brackets only. **One correction:** a bracket that holds an angle sensor is not a harmless bracket. See the next point.
- **Strength:** strong. Four different printed parts failed on this maker's robots.
- **Affects:** [BUILDOPEN](../../topics/BUILDOPEN.md), [SCHEDULE](../../topics/SCHEDULE.md) (time for repeats).

### 2. A motor sensor or gear mounted on something that can move

- **Bending bracket.** After 6 to 7 minutes of jumping, one motor's angle offset had grown until control was lost. A new magnet did not cure it. The final diagnosis was that the bracket bent and moved the magnet against the sensor. A long run succeeded after stiffer brackets, new leg hardware and forced air were fitted **together**, so the bracket was never proved alone ([2019-03-07](https://blog.mjbots.com/2019/03/07/controller-r3-and-endurance-testing/)).
- **Heat makes it worse.** Hot servos lost their angle calibration, needed more torque and got hotter still ([2019-05-15](https://blog.mjbots.com/2019/05/15/making-things-walk-and-failing/)).
- **Set screw.** A small gear held by a set screw kept loosening at about 1 N·m, with or without thread locker. The replacement was retaining compound on a 4 mm shaft, with a calculated margin of about 5 ([2019-01-11](https://blog.mjbots.com/2019/01/11/pinions-set-screws-and-glue/)). No long-term result was given.
- **The rule.** Glue the magnet, keep the gap near 2 mm, and use a mount that neither bends nor softens. The maker accepts PETG or polycarbonate and warns against PLA ([mechanical setup guide](https://mjbots.github.io/moteus/guides/mechanical-setup)).

**Does it suit our joints? The mount rule matters more. The glue does not carry over.**

- Our motor has 20 pole pairs. By hand, 90° / 20 = 4.5° of slip between magnet and rotor removes all useful torque, and 9° reverses it.
- By hand, a 105 N·m brake stop is 105 / 15 = 7 N·m on the motor shaft, 7 times the load that beat the set screw. Use the 8 mm keyed shaft in PARTS, not a set screw or glue alone.

**Against our project: shaft followed, sensor mount missed.** FIRSTJOINT has no line on the magnet's glue, gap or bracket. [BENCHDAY](../../topics/BENCHDAY.md) does look for a loose magnet, and [STARTER](../../topics/STARTER.md) admits that bent brackets were never simulated.

**Strength:** medium for the bracket, strong for the set screw at this load.
**Check in an hour:** on an unpowered joint, compare the angle reading unloaded and then side-loaded. Repeat warm.
**Affects:** FIRSTJOINT, [FAULTTREE](../../topics/FAULTTREE.md).

### 3. A simulator that never fails

- **What it contains.** A rigid-body model with 0.1 ms steps, foot friction of 0.70, and torque and speed limits per joint: 12.5 N·m at 2,400°/s, or 22.2 N·m at 1,350°/s ([`simulator_window.cc`](https://github.com/mjbots/quad/blob/main/simulator/simulator_window.cc), [`make_robot.cc`](https://github.com/mjbots/quad/blob/main/simulator/make_robot.cc)).
- **What it leaves out.** Supply voltage is always 23 V and temperature always 20 °C. No drive ever reports a fault. Command timeouts are stored but never acted on. We found no gear play, delay or sensor noise in those two files.
- **Why that matters.** Heat, supply voltage and faults caused the fall and the supply failure above. This model could not have shown either.
- **Its masses do not match its settings.** By hand, the simulated parts add up to 5.0 + 4 × (0.5 + 0.7 + 0.3 + 0.1) = 11.4 kg. The A1 settings file says 8.0 kg ([`quada1.cfg`](https://github.com/mjbots/quad/blob/main/configs/quada1.cfg)). The code also multiplies the shapes' inertia by 4 or 5, and we saw no reason given.
- **The rule.** Use such a model to debug gaits and program logic. Add heat, voltage and faults before using it to judge safety.
- **A better pattern from the same maker.** Since 2026 the real moteus control code also runs against a simulated motor in automatic tests. Iron losses, uneven magnet pull and sensor noise are left out, and the maker says so ([2026-06-18](https://blog.mjbots.com/2026/06/18/host-side-spmsm-simulation-for-regression-tests/)).
- **Against our project: followed.** VIRTUALJOINT runs with planted faults, a sagging supply, gear play and varied machines. What it lacks is what this simulator lacks too: a comparison with real hardware ([REALITY](../../topics/REALITY.md)).
- **Strength:** strong for what the two files contain. Medium that nothing is hidden in files we did not open.

## Their test order

Pieced together from post dates. The maker never published it as a plan.

1. One leg jumping on a rail, with controller temperature held to 60 °C or less ([2019-03-07](https://blog.mjbots.com/2019/03/07/controller-r3-and-endurance-testing/)).
2. All 12 motors powered from a lab supply. Several bus problems appeared only then ([2019-03-27](https://blog.mjbots.com/2019/03/27/first-time-powering-all-the-motors/)).
3. Walking, then an hour outdoors, then the fault rules.
4. Jumping, then the supply failure, then flux braking.
5. A new joint, run 8 hours a day juggling a ball ([2020-01-22](https://blog.mjbots.com/2020/01/22/moteus-servo-mk2-reduced-weight-test/)).
6. True torque measured, then walking on the new robot.

**Do better than this order.** Test faults and a supply that refuses energy on one joint before the whole robot moves. They found both on the complete robot. **Against our project: followed on paper.** FIRSTJOINT and BENCHDAY start with one joint, and pull the data cable before any real load.

## Licences of reusable parts

| Part | Licence | Fits our robot? |
|---|---|---|
| [quad](https://github.com/mjbots/quad): robot code, simulator, printed leg and body files | Apache 2.0 for "most files". Check each file | Ideas only: it is written for 12 joints and four legs |
| [moteus](https://github.com/mjbots/moteus): firmware, boards, motor simulator | Apache 2.0 | Yes, already our choice. Simulator: `fw/test/spmsm_motor_simulator.h` |
| [pi3hat](https://github.com/mjbots/pi3hat): computer interface with 4 fast CAN ports | Apache 2.0 unless noted | Possible. See the timing sum above |
| [power_dist and mjpower-ss](https://github.com/mjbots/power_dist): supply switches with slow charging, 45 A continuous, 90 A peak, 4,000 µF at most | Apache 2.0 | **Not as the main switch.** See below |

- **Voltage.** power_dist takes 10 to 44 V, mjpower-ss 10 to 54 V. Our backup diodes hold 52.9 V when warm (PACKAGE). That is over the first board's limit and only 1.1 V under the second's.
- **Capacitance.** By hand, 8 heavy drives with 1.2 mF each are 9,600 µF, over the 4,000 µF limit. One branch of two heavy drives, 2,400 µF, would fit.

## Followed, missed, not applicable

| Point | Our project | What to do |
|---|---|---|
| Keep healthy joints on after a fault | Followed, taken further | Note in PACKAGE that the 5 N·m cap changes meaning with the gear ratio |
| Zero-velocity mode as the safe state | Not applicable: we use mode 10 and brakes | Nothing |
| Battery that refuses energy | Followed: clamps, diodes, battery-cut runs | Correct the reason given for `servo.max_regen_power_W` |
| At most 8 cells | Knowingly not followed: 9 cells | Keep the warning until a bench test |
| Second sensor on the output | Followed in the design | Nothing |
| Zeroing fixture and start-pose limit | **Missed:** no fixture, no allowed error | Add a fixture and a limit well under 12° |
| Torque against time table | Partly: hold test planned, no table | Add the table to the bench day |
| Guided cables and a bend test | **Missed** in the main pages | Bring the wear page's rule and test forward |
| No printed load path | Followed | Do not treat sensor brackets as harmless |
| Stiff, glued motor sensor mount | **Missed** | Add one line and one check to FIRSTJOINT |
| Simulator with faults in it | Followed | Compare with hardware when it exists |
| Test faults on one joint first | Followed on paper | Nothing |

## What they did not publish

The first author read the blog's robot, gearbox, supply and simulation tag pages, about 40 posts, the project log and the main robot code files. The challenge reopened nearly every page and file cited here, 39 in all. Nobody watched the videos. In those pages we found no:

- **brake**, or any plan for holding a joint without power;
- measured drop speed or impact in zero-velocity mode;
- voltage or current trace of the supply failure;
- play measured under a stated load, or after wear. The gear fixture repeats to about 10 µm, but its [post](https://blog.mjbots.com/2021/07/15/gear-testing-fixtures/) gives no play figure or reject rate;
- cable type, wire size or bend radius for the 100,000-cycle test;
- comparison of the simulator with the real robot;
- weighed mass, running time or total cost of the A1;
- count of failures per hour, or total hours run;
- written result for the 2021 leg redesign. Its posts mainly point to videos.

**One figure we could not confirm.** A reseller page seen only in search results gives the later qdd100 beta 3 a play of ±0.25°. The maker's shop refused our requests, so treat that as unverified.

The quad code is still kept alive. Its last change was on 17 June 2026, to the build tools ([commit list](https://github.com/mjbots/quad/commits/main)).

## Experiment cards

**A. How fast does a loaded joint sink after lost commands?**

- **Why it matters:** the maker never published it. STEPPING compares the modes for a whole robot, but we found no page that gives the sinking speed of one arm joint.
- **Method:** in the existing joint simulation, stop the commands with 17.3 N·m of load. Compare modes 10, 12 and 15. For mode 12 try the ratio at 1 and at 1/15, and a last damping scale of 1 and of 0.
- **Expected by hand:** mode 12 at ratio 1 sinks at up to 0.46 m/s at the hand. At ratio 1/15 it keeps speeding up with 12.3 N·m left over. With a damping scale of 0 it falls. Mode 10 stops and holds.
- **Would change our minds:** mode 10 failing to hold, or mode 12 sinking slower than 0.1 m/s.
- **Load:** light. **Priority:** medium, since PACKAGE already avoids mode 12.

**B. Does the regeneration limit cost braking torque?**

- **Why it matters:** PACKAGE switches it off for a reason the code does not support.
- **Method:** in the same simulation, lower the load at 2 rad/s and then at top speed. Try no limit, 10 W and 100 W, with the clamp working and dead. Record torque, supply voltage, winding heat and drive heat.
- **Expected by hand:** no torque lost at 2 rad/s, where only 35 W comes back. In the 647 W worst case about 517 W still reaches the supply.
- **Would change our minds:** torque falling by more than 5% in ordinary lowering, or the drive cutting its current sooner from the extra heat.
- **Load:** light. **Priority:** medium. It could add a free second defence if a clamp dies.

## Changed after challenge

- **Corrected:** "the delivered 5 N·m cap is too small for our arm" was wrong for our settings. The gear ratio is left at 1, so the cap acts at the motor. It holds only if the ratio is set in the drive.
- **Corrected:** the regeneration limit was called an open disagreement. The code sides with the maker: it leaves the braking current alone. Heat and other limits can still cost torque.
- **Corrected:** the motor housing's cause and material are now sourced: 1.5 mm PETG, split between layers.
- **Weakened:** "stiffer brackets fixed it". Several changes were made at once.
- **Weakened:** copying zero-velocity mode itself. Only the habit of keeping healthy joints on carries over.
- **Weakened:** the 15° start check. At 15:1 it could never fire.
- **Raised:** "do not cut everything", from medium to strong, because our own simulation agrees.
- **Added:** hand sums at our load, voltage and gearing. Mode 12's copied damping scale and its missing time limit when commanded. Limits of the two supply switches. The followed or missed table. Card B.
- **Settled:** the date of the quad code's last change, listed before as unverified.
- **Not rechecked:** the pi3hat and moteus licence lines, the leg files' format and the ±0.25° reseller figure.
