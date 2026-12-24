# Who may move the robot: three positions of one key, and a button that must be held while it hangs

> **Corrected after the citation audit, 2026-12-23.** Where this page differs from [REPORT](REPORT.md) or [SECOND](SECOND.md), those count.

*2026-12-23. Reading and hand sums only. Nothing was built, run or measured for this page. Project numbers are our simulation or estimates. This is a proposal, not a safety assessment.*

† means read through a summarising page reader, not word by word.

## The answer

**Use one key switch with three positions, read only when the robot is off.** It replaces the undecided "stand key". Taking the battery plug out is a fourth state, and the only one for working on the robot.

| State | Set by | What may move | Speed | What ends the motion |
|---|---|---|---|---|
| **SERVICE** | Battery plug out, in the pocket of the person working. Limbs propped, 0 V read | Nothing under motor power | – | – |
| **HANG** | Key 1. Robot carried by the stand | One joint or one limb, only while a wired button is held. Balance program locked out | Hand and foot at most 0.25 m/s | Letting go or pressing stop: brakes close at once, then reset |
| **LINE** | Key 2. Feet loaded, slack line above | Standing, then stepping | The walking plan's own | Pressing stop: the [two-step stop](../../followup/stop-button.md), foot down, stand, lock |
| **FREE** | Key 3 | Only motions that passed LINE | As LINE | As LINE |

**Four rules go with it.**

1. **Nobody is in reach in HANG, LINE or FREE.** No mode, speed or button changes that.
2. **The wired held button belongs to HANG only.** On a stepping robot, letting go would be a stop in mid step. Nobody has shown that to be harmless, not even in our simulation. **For walking, a held "go" button may ask for steps:** let go, and the robot finishes the step and stands, still balancing. That is a convenience in software, not a stop.
3. **In HANG the held button is a wire into the stop boards.** A gamepad button read by the robot computer does not count.
4. **"Slow" must be checked outside the program that is being tested.** Our stop board has a speed limit, but at 4 m/s at the hand (sum 3).

**The strongest evidence against us:** two published programs that walk a robot need no held button. One uses a start press, the other a radio switch that stays where it is put. Other walking robots do have a held button, but only for the walking order (findings 6 and 16). We found nobody who wires one into the motor stop of a legged robot. So this key and button are our choice, taken from factory practice. They are not proven for legs.

## Terms

- **Enabling button:** a button that allows motion while held. It starts nothing by itself.
- **Three-position enabling button:** off when loose, on when half pressed, off again when squeezed hard.
- **Hold-to-run:** the motion itself lasts only while the button is held.
- **Stop chain:** the two wires that must stay closed for the robot to run (S1 and S2 in the [stop button page](../../followup/stop-button.md)).
- **Stop board:** our planned board that closes a joint's brake and resets its drive. See [STOPBOARD](../../../topics/STOPBOARD.md).
- **Balance program:** the part of the robot computer that keeps the robot upright.

## Before the first whole-robot run

**Must be there**

1. **A battery plug that a person can pull and keep.** A key or stop button does not isolate.
2. **The three-position key,** with one contact per position. Exactly one contact closed is valid. No contact or two contacts: no start.
3. **A held button on a cable,** long enough to stay outside the marked area. Its two contacts sit in S1 and S2, in HANG only.
4. **A red stop button that works in every position.** A second person has a hand on it and no other job.
5. **One source of motion orders.** In HANG that is the hand control. The walking program and any network source are refused, not merely unused.
6. **A slow limit that the stop board checks,** or, until that exists, nothing in the way over the limb's full travel.
7. **A balance lock-out in HANG,** and a "both feet loaded" check in LINE ([sequence](../../support/sequence.md)).
8. **A lamp that shows "motors can move",** visible from every side, and a spoken warning before each start.
9. **Tested that day, robot hanging:** let go, squeeze (if the button has three positions), press stop, turn the key while running, pull the button's plug. Each must stop the robot or refuse the start.

**Not needed yet:** passwords, a full-speed hand mode, a radio enabling button, a separate slow/fast switch.

**First steps, in order:** SERVICE checks. HANG, read only. HANG, one joint by 1 to 3°. HANG, one limb slowly. LINE, feet loaded, stand. LINE, one step on the spot. Each new program goes back to HANG.

## What it would change in our design

| Change | Page | Cost |
|---|---|---|
| Stand key becomes a three-position key. HANG = direct lock, LINE and FREE = two-step stop | `library/followup/stop-button.md` | One key switch, one more input than K1 and K2 |
| Held button in S1 and S2. In LINE and FREE the key bridges it | same, `topics/STOPBOARD.md` | One button, a cable, two more key contacts. **New hidden faults:** a stuck bridge makes the button useless, and only the daily test finds it. Turning the key in mid-run does the same, because the board reads the mode only when off |
| The speed limit `over` becomes one number per joint and per key position, apart from the bad-reading filter | `topics/BOARDFIRMWARE.md` | Code, stored values, new proofs. Risk of false stops (sum 3) |
| The robot library refuses orders over the slow limit in HANG | `independent/commercial/openstack/SPEC.md` | Code. Not independent of the computer |
| Our build sheet names SERVICE as "plug out", not as a program state | `COMMISSIONING.md` | A paragraph |

- **Prices and free processor pins for this were not checked.**
- **Letting go is a full stop in the first build.** The person must then use the start button again. That keeps the proof in [BOARDFIRMWARE](../../../topics/BOARDFIRMWARE.md), "Who may start the robot again".
- **That is tiresome, and tiresome protection gets bypassed** (finding 8). If it proves so, allow a return to READY instead: brakes closed, drives awake. That needs a new proof.

## Hand sums

**1. What is 0.25 m/s at our joint?**
- 0.25 m/s ÷ 0.4 m = 0.625 rad/s. That is 0.0995 turns/s at the joint, times 15 = **1.5 turns/s at the motor**.
- The arm then holds ½ × 0.83 kg·m² × 0.625² = 0.16 J. At the simulated 1.1 m/s (2.75 rad/s) it is 3.1 J, 19 times more.
- 0.83 kg·m² is our highest arm estimate.
- On a whole limb the joints add up. The limit belongs to the hand or foot, not to each joint.

**2. Can the drive's own speed setting do it?** No.
- moteus `servo.max_velocity` = 1.5 with the default fade of 2.0 turns/s. The push is certain to be gone only at 3.5 turns/s.
- 3.5 ÷ 15 × 6.283 = 1.47 rad/s, or **0.59 m/s** at the hand.
- It also never brakes (finding 9). A load that falls is not held back by it.

**3. Can the stop board's speed limit do it?** Not by changing one number.
- Today `over` is 10 rad/s, or 4 m/s at the hand. It is one number for all joints of the board.
- A slow value might be 0.9 rad/s (0.36 m/s), which leaves 0.625 some room.
- The same number also sets the filter for bad angle readings: a step of more than 3 × `over` × 1 ms *and* a raw jump of more than 1.5 × `over` × 1 ms.
- At 10 rad/s those are 30 and 15 mrad. At 0.9 rad/s they are **2.7 and 1.35 mrad** (0.15° and 0.08°).
- So real angle noise, or a gear crossing its play, could count as bad readings. Split the two limits first.

**4. Does our slow walk stay under 0.25 m/s?** No.
- A passing foot moves 0.2 m in 0.6 × 0.959 s = 0.575 s. The plan's smooth curve peaks at 1.875 times its average.
- 1.875 × 0.2 ÷ 0.575 = **0.65 m/s**, 2.6 times the limit. The first forward step, 0.1 m, peaks at 0.33 m/s.
- So a 0.25 m/s limit would forbid the walk we simulated. A catching step needs more speed, not less.

**5. How far does a slow hand go before it stops?**
- Brake alone: 0.25 m/s × 32 ms = 8 mm before it grips.
- A person who needs 1 s (assumed): 0.25 m.
- In one study the operator pressed 4.68 s after a push (finding 7). A slow hand would travel 1.2 m in that time. **The limb's reach is the real limit, not the person.**

## Findings

**1. EU law describes the mode switch almost completely.**
- *Value:* the chosen mode beats all others except the emergency stop. The switch can be locked in each position, and each position means one mode. If a guard is off, the same switch must do four things together: shut out other modes, allow dangerous motion only while a control is held, only at reduced risk, and never from a sensor.
- *Also:* with several control places, using one blocks the others, except for stops (1.2.2).
- *Source:* [Regulation (EU) 2023/1230](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32023R1230)†, Annex III, 1.2.2, 1.2.3, 1.2.5. The older [Directive 2006/42/EC](https://www.legislation.gov.uk/eudr/2006/42/annex/I)†, Annex I, says the same.
- *Type:* legal text. *Confidence:* high that this is the content. Whether it covers a hobby robot is open.
- *Affects:* `library/followup/stop-button.md`. One key for stop action, speed and order source fits "one position, one mode".

**2. US guidance pairs slow hand control with a three-position button, and one source of orders.**
- *Value:* at most 250 mm/s (10 in/s) in manual mode. The enabling button must sit in its middle position. The robot obeys one source, and another cannot override it.
- *Conditions:* factory arms, trained person possibly inside the area.
- *Source:* [OSHA Technical Manual, chapter 4](https://www.osha.gov/otm/section-4-safety-hazards/chapter-4)†, VI.4.4, VIII.1 and glossary.
- *Type:* official guidance. *Confidence:* high for the text. We found no published reason for the number.
- *Affects:* `library/guide/safety-A.md`, `safety-B.md`.

**3. Industrial robots drop out when the button is released, and treat it as unused in automatic.**
- *Value, Universal Robots:* in manual the arm moves only at the middle position. Release or full squeeze causes a stop. After automatic, the button must be let go and pressed again. In automatic it has no effect. An outside mode switch must sit outside the guarded area.
- *Value, ABB:* half pressed gives motors on, released or fully pressed gives motors off. Whoever goes in takes the hand control along, so nobody else can take over.
- *Source:* [UR manual, Operational Mode](https://www.universal-robots.com/manuals/EN/HTML/SW10_15/Content/prod-usr-man/complianceG5/PolyX_SW/psx_ops_mode.htm)†; [ABB IRB 6620 manual](https://www.manualslib.com/manual/2126904/Abb-Irb-6620.html?page=29)†, 1.3.5, and [ABB safety manual](https://www.manualslib.com/manual/2133741/Abb-Irc5.html?page=16)†, 3.3 (copies on a manual site).
- *Type:* makers' specification. *Confidence:* high.
- *Affects:* our split: held button in HANG, none in LINE and FREE.

**4. Three positions exist because a frightened hand may open or clench.**
- *Value:* the maker says which one happens cannot be predicted, so both must stop. It gives no test numbers. We found no measurement in two searches.
- *Source:* [IDEC safety guide](https://www.idec.com/en-us/solutions/safety/guide/safety05)†.
- *Type:* vendor claim. *Confidence:* medium: plausible, repeated widely, no data seen.
- *Affects:* for us letting go is what matters, because nobody is in reach. A three-position button is a bonus, **not a permit to go near**.

**5. A suitable button exists as a small part, but it is a signal switch.**
- *Value, IDEC HE5B:* two separate contacts, 16 mm hole, IP65. It does not switch on again on the way back from the squeezed position. Rated 1 A resistive and 0.7 A inductive at 30 V DC. Life at least 100,000 full squeezes, at most 1,200 operations an hour.
- *Source:* IDEC catalogue pages 400 to 402, [reseller's copy](https://www.farnell.com/datasheets/2621836.pdf).
- *Type:* maker's specification. *Confidence:* high.
- *Affects:* `topics/STOPBOARD.md`. Two contacts match S1 and S2. Do not put the contactor coil's current through it without checking that coil. Price not found.

**6. Two published walking programs need no held button.**
- *Unitree's deployment guide:* robot on a hoist, joints free, then one press for the standing pose, lower the feet, one press to step, then slacken the hoist. One key ends it, and the robot then falls. No held button and no speed stage is described. It calls the demo not a stable control program.
- *Its program:* the end key is read once per cycle. Neither the program nor its remote-control file checks how old the last message is.
- *MIT's Cheetah:* one three-way switch on the radio, which stays where it is put: off, stand up, run. No start press. No lost-radio check in that file.
- *Source:* [deploy README](https://raw.githubusercontent.com/unitreerobotics/unitree_rl_gym/main/deploy/deploy_real/README.md)†, [deploy_real.py](https://raw.githubusercontent.com/unitreerobotics/unitree_rl_gym/main/deploy/deploy_real/deploy_real.py)†, [remote_controller.py](https://raw.githubusercontent.com/unitreerobotics/unitree_rl_gym/main/deploy/deploy_real/common/remote_controller.py)†, [rt_rc_interface.cpp](https://raw.githubusercontent.com/mit-biomimetics/Cheetah-Software/master/robot/src/rt/rt_rc_interface.cpp)†.
- *Type:* maker's instructions, code reading. *Confidence:* medium. A check may sit in another file.
- *Affects:* evidence against needing a held button for legs. Also a warning about copying these programs.

**7. On a 70 kg humanoid, the stop button itself made the robot fall.**
- *Value:* pressing it removes all motor torque. The robot was standing, not stepping. With one balance program the operator had to press in 15 of 15 push trials, 4.68 ± 2.86 s after the push. A line caught the robot. The authors want power cut only when the robot is held or on the ground.
- *Also:* they widened freedom in steps: on a hoist, free standing, standing after walking to the job. Success at grasping fell from 97 to 87 to 37%.
- *A limit can hurt:* their elbow torque cap, meant for handling, is exceeded by footsteps and would stop the whole robot in mid step.
- *Source:* [arXiv 2611.15928v1](https://arxiv.org/pdf/2611.15928v1), sections IV (push trials), VI (limits), III (elbow cap) and V-C.
- *Type:* measured, user report. *Confidence:* high for the trials, one robot. The library already cites this paper for other points.
- *Affects:* no held button for legs, and no tight slow limit on a walking robot.

**8. Protection that gets in the way is bypassed.**
- *Value:* about a third of protective devices on fixed machines are bypassed for a time or for good. A main reason: no safe way to do set-up work or clear a fault.
- *Conditions:* German industry. The 2006 study asked about 1,000 experts and looked at about 200 machines. The share is an estimate by experts.
- *Source:* [IFA sheet 0395](https://dguv.de/medien/ifa/en/pub/ada/pdf_en/aifa0395e.pdf), page 1; [HVBG report summary](https://www.dguv.de/medien/ifa/en/pra/manipulation/report_summary.pdf).
- *Type:* survey. *Confidence:* medium for the share, high for the direction.
- *Affects:* HANG must be comfortable to use. Count how often people want to tape the button.

**9. Our own drive library switches the drive's speed limit off.**
- *Value:* it sends `velocity_limit = -1` with every order. moteus reads a negative number as "no limit", which also overrides a stored `default_velocity_limit`. The remaining setting, `servo.max_velocity`, only fades out current that speeds the motor up.
- *Known already:* our specification says so and asks the robot library to clamp instead. That library runs in the same computer as the program under test.
- *Source:* `independent/commercial/openstack/interface/drive.py:71`, `openstack/SPEC.md:173`; `vendor/moteus/fw/bldc_servo_control.h:283-287` and `:984-1000`.
- *Type:* code reading. *Confidence:* high.
- *Affects:* `library/guide/safety-B.md:84`, which wants 1.5 turns/s written into a settings file. **That alone would not limit the hand to 0.25 m/s.**

**10. A held gamepad button in software can fail towards "go".**
- *Value:* in the common ROS 2 joystick node the held button is on by default. If joystick messages stop arriving, the node sends no stop. The separate "turbo" button works without the held button.
- *Source:* [teleop_twist_joy README](https://raw.githubusercontent.com/ros2/teleop_twist_joy/rolling/README.md)† and [source](https://raw.githubusercontent.com/ros2/teleop_twist_joy/rolling/src/teleop_twist_joy.cpp)†.
- *Type:* code reading through a page reader. *Confidence:* medium. A receiver with its own time limit would still stop.
- *Affects:* rule 3 above.

**11. Spot separates "cannot move" from "stopped".**
- *Value:* a button on the robot mechanically cuts motor power, and software cannot turn the motors on while it is in. The guide allows handling only then, or with power off. Otherwise stay 2 m away. Before power-on: check that nobody is within 2 m, and say it aloud.
- *Control:* only one program may own the robot. A person can take it over by force.
- *Source:* [Spot User Guide 2.0](https://www.generationrobots.com/media/spot-boston-dynamics/spot-user-guide-r2.0-va.pdf), pp. 6, 12, 14, 24 (reseller's copy, older edition); [Lease page](https://dev.bostondynamics.com/docs/concepts/lease_service)†.
- *Type:* maker's specification. *Confidence:* high.
- *Affects:* SERVICE and the lamp. We use the battery plug, because our contactor can weld shut.

**12. Hobby robot fighting has the simplest key: a link you remove.**
- *Value:* robots may be switched on only in the arena, a test area or with consent. Power must go by hand within 15 s for dangerous robots, by a switch or a removable link. A relay alone is not enough. A light shows that main power is on. Outside the arena the wheels or legs must be raised.
- *Source:* [SPARC construction rules 1.6](https://sparc.tools/SPARC_Robot_Construction_Specifications_v1.6.pdf), 3.4.2 to 3.4.4, 8.3 and 8.6.
- *Type:* event rules. *Confidence:* high for the text.
- *Affects:* items 1 and 8 of the list. Raised legs are our HANG.

**13. A student contest separates "powered" from "enabled".**
- *Value:* a robot that is powered but not enabled needs few precautions. Before enabling, keep clear the full travel of every mechanism. Three keys together enable, one key stops, and that stop needs a computer restart. The organiser wants everybody to know the stop key and to be allowed to press it.
- *Trap:* its practice mode can switch a stopped robot on again by itself when the next phase begins.
- *Source:* [FIRST Safety Manual](https://www.firstinspires.org/hubfs/web/program/all/safety-manual.pdf), 5.1; [WPILib Driver Station page, 2025](https://docs.wpilib.org/en/2025/docs/software/driverstation/driver-station.html)†; [Rogue Robots, 2016](https://www.firstinspires.org/community-blog/2016-rogue-robots)†.
- *Type:* organiser's rules. *Confidence:* high.
- *Affects:* list items 4 and 6. Never restart by phase or timer.

**14. A small open humanoid starts read-only, then moves 1 to 3°.**
- *Value:* motors are not enabled at start. One person stays on the power cut-off. The full program waits until signs, zeros and limits are checked. No speed or torque number is given.
- *Source:* [LeRobot humanoid CALIBRATION.md](https://raw.githubusercontent.com/Virgileboat/lerobot-humanoid-runtime/main/CALIBRATION.md)†.
- *Type:* project instructions. *Confidence:* medium: they say what to do, not what happened.
- *Affects:* the order of steps in HANG. Already in `library/support/sequence.md`, finding 2.

**15. There is no finished standard for robots that balance.**
- *Value:* ISO 25785-1 is a committee draft. Its scope is said to leave out robots driven only by a person's remote control.
- *Source:* search extracts of the [ISO project page](https://www.iso.org/standard/91469.html). The page refused us, so **unverified**.
- *Type:* official listing. *Confidence:* low to medium.
- *Affects:* nobody can tell us from a standard what a held button should do on a walking robot.

**16. Some walking robots have a held button, but it gates the walking order.**
- *Value:* one integrator's Go2 page lists one shoulder button as the held switch for slow speed and another for high speed. Its H1 humanoid page pairs the same kind of button with the walking stick. The motor stop is a separate key combination. A small open four-legged robot also requires a held button for all control.
- *Not stated on any of the three:* what the robot does when the button is let go.
- *Source:* [Go2 controller page](https://www.docs.quadruped.de/projects/go2/html/controller.html)†, [H1 page](https://www.docs.quadruped.de/projects/h1/html/ros.html)†, [TrotBot README](https://raw.githubusercontent.com/mvipin/trotbot/main/README.md)†.
- *Type:* integrator's and builder's instructions. *Confidence:* high that the buttons exist, low on their effect.
- *Affects:* the held "go" button of rule 2. Two buttons, slow and fast, are a cheap way to choose walking speed without another mode.

## Contradictions with our pages

| File and line | It says | What we found | Proposed |
|---|---|---|---|
| `library/followup/stop-button.md:12`, `:100` | The stand key has two values | Law wants one position per mode. Stepping under a line is a third case, as `library/support/sequence.md:44` already says | Three positions, one contact each |
| `library/guide/safety-B.md:84` | Write 1.5 turns/s into the first-run settings file | The setting fades push up to 3.5 turns/s, or 0.59 m/s, and never brakes (sum 2) | Add: lower the fade too, and let the stop board check |
| `library/guide/safety-A.md:176` | Three-position button left out because nobody is in reach. Add it before teaching by hand | Right for teaching. But a held button also helps outside, while a limb hangs | Add a held button for HANG |
| `library/specs/joint-mechanics.md:87` | Board limit `over` 2.3 rad/s | The same number shrinks the bad-reading filter to 6.9 and 3.45 mrad (3 and 1.5 × 2.3 × 1 ms) | Split the limits before lowering it |
| `library/guide/safety-B.md:76` | New code at 250 mm/s or less | Our simulated walk peaks at about 0.65 m/s at the foot (sum 4) | Limit the rule to HANG. For walking use the line and distance |
| `topics/STOPBOARD.md`, `topics/ROBOTSTOP.md` | No modes at all | Hanging, stepping under a line and free need different stops | Link this page once it is reviewed |

**In agreement:** nobody in reach, a separate start button, stop beats every order, the key is read only in OFF.

**Vote still open:** the stand key stood at one yes, one no, one no vote (`library/followup/stop-button-COUNT.md:34`). The cheaper rival is a stand button wired straight into LOCK, with no stored mode. It gives the direct lock, but neither a slow limit nor a locked-out balance program.

## What remains unknown

- **What letting go does to a healthy stepping robot.** Same gap as card A of the stop button page.
- **Any legged robot whose held button acts on the motors by wire.** We ran four searches with "enabling", "deadman", "hold", "humanoid" and "quadruped". We found held buttons only for walking orders (finding 16). That is weak evidence that none exists.
- **How noisy our joint angle is at 1 ms.** It decides whether a slow limit is possible.
- **How often people let go by accident,** and how long they can hold comfortably.
- **Accidents with a wrong mode on a legged robot.** One search found factory cases only.
- **Price of button and key, free pins, and the contactor coil's current.**

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

**A. Letting go while stepping.** *Priority: high.*
- *Question:* how many healthy robots fall if a held button is released at a random moment?
- *Why:* it decides whether LINE may use a held button.
- *Method:* card A of the [stop button page](../../followup/stop-button.md), plus a release that comes back after 0.2 s.
- *By hand:* nearest case, one bad joint and only that joint cut: 2 of 76 fell.
- *Would change our minds:* no fall in 59 trials (under 5%, 95% one-sided). Then a held button in LINE is worth having.
- *Load:* heavy.

**B. Slow limit against false stops.** *Priority: high.*
- *Question:* can the stop board use 0.9 rad/s without false stops?
- *Method:* replay recorded healthy slow moves through the board's program with the limits split and not split. Add angle noise of 0.5, 1 and 2 mrad and one crossing of the gear's play.
- *By hand:* speed comes from two angles 5 ms apart. A 1 mrad error shifts it by 0.2 rad/s. From 0.625 to 0.9 there is room for 0.275 rad/s, or 1.4 mrad.
- *Would change our minds:* false stops at 1 mrad. Then use a longer average, or drop the board's slow limit.
- *Load:* light.

**C. Runaway in HANG.** *Priority: medium.*
- *Question:* how far does the hand go when a program orders full speed in HANG?
- *Method:* virtual joint, wrong order, with today's 10 rad/s, 2.3 and 0.9.
- *By hand:* at 0.9 rad/s the hand has 0.36 m/s when noticed. Two further readings and 32 ms until grip give about 12 mm, plus any speed gained and the braking distance.
- *Would change our minds:* the same distance with every limit. Then the joint-does-not-follow rule already does the job.
- *Load:* light to heavy.

**D. Key and bridge faults on paper.** *Priority: medium.*
- *Question:* does any single broken wire or stuck contact select a looser mode?
- *Method:* list every open, short and stuck contact of key, button and plugs. Write what each start check sees.
- *By hand:* one contact per position: open gives none, short gives two, both refused. The bridge over the held button is the exception.
- *Would change our minds:* a second hidden fault. Then use the rival with no stored mode.
- *Load:* light, paper only.

**E. Is the held button bearable?** *Priority: low, before HANG is first used.*
- *Question:* does a person hold it for a normal set-up session?
- *Method:* button wired to a lamp and a counter only. No robot. Work through the HANG steps on paper and count releases.
- *By hand:* 24 joints, three small moves each: 72 grips.
- *Would change our minds:* over one accidental release in 20 grips, or a wish to tape it. Then allow the return to READY.
- *Load:* hardware, no motor.

## Sources

**Opened and used**

| Source | What was read |
|---|---|
| Regulation (EU) 2023/1230† | Annex III, 1.2.1 to 1.2.6 and 3.x, as summarised |
| Directive 2006/42/EC† | Annex I, 1.2.2 and 1.2.5 |
| OSHA Technical Manual, chapter 4† | Whole page in two parts |
| OSHA STD 01-12-002, archived 1987† | Appendix A. Slow teaching, no restart after power returns. No word on enabling buttons |
| UR and ABB pages† | One UR page; ABB IRB 6620 p. 29; ABB safety manual pp. 16 to 18 |
| IDEC guide† and HE5B catalogue pages | Guide page; pp. 400 to 402, text. The force figures were unclear, so not used |
| HSE press control definitions† | [Page](https://www.hse.gov.uk/printing/machine/control-definitions.htm) for printing presses: held button plus slow crawl. Not used for a number |
| arXiv 2611.15928v1 | Sections I to VII, text |
| Unitree README and program, MIT file, ROS 2 node† | The files named above |
| LeRobot G1 page and CALIBRATION.md† | First has nothing on modes. Second as finding 14 |
| Spot guide 2.0; Spot E-Stop† and Lease† pages | Text around lights, lockout, stop, power-on |
| [UBTECH Walker Tienkung guide](https://docs.ubtrobot.com/walker-tienkung/en/docs/V2.0.4.x/user-guide/3)† | Stand, zero and joint-off keys; frame advised. No mode key described |
| [A university's Spot page](https://uwrobotlearning.github.io/Protocols/spot.html)† | Two people outdoors. No first-run rule |
| Go2 and H1 pages of an integrator†, TrotBot README† | The three pages of finding 16 |
| SPARC 1.6, FIRST Safety Manual | Matching passages, by word search |
| WPILib page†, FIRST blog† | Whole pages |
| IFA sheet 0395, HVBG summary | Whole texts |
| Project files | ROBOTSTOP, orders and upkeep SECOND, stop-button (most) and its COUNT, sequence (most), safety guides (parts), BOARDFIRMWARE (part), `stopboard.c`, `drive.py`, `stepping/__init__.py`, moteus `bldc_servo_control.h` (parts) |

**Opened, nothing used:** a robot maker's safety handbook on another company's site. It is marked for customer use only.

**Could not be opened:** ISO 10218-1:2025 (sold; the standards blog refused us), Unitree's own G1 developer pages (a mirror failed), Franka's manuals (too large, or page missing), an article on robot accidents and one on new robot standards (refused), a forum thread on a lost joystick (refused), the ISO 25785-1 project page (refused), Fourier's and Rainbow Robotics' stop pages and a Malaysian rule book (missing).
