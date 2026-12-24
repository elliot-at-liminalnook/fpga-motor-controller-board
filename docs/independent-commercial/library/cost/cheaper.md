# Only the shoulders need the heavy unit in the arm. The wrist can shrink most, but no cheap unit we found is both open and safely stopped

> **Superseded in part.** Read [REPORT.md](REPORT.md) first. Withdrawn here: the bare c1 at the wrist and its savings (finding 10, "Money, roughly"), and "or forbid lifting 1 kg sideways". The n1 holds about 8 A still and 9.6 A turning in 40 °C air, not 13.8 A.

**The heavy unit belongs on two shoulder joints per arm, not one.** With the arm straight out and 1 kg in the hand, the shoulder carries about 20 N·m. That holds for shoulder pitch with the arm in front, and for shoulder roll with the arm out to the side.

| Joint | Hold, worst pose, 1 kg | Unit size that fits on paper | Open choice | Closed but cheaper or lighter |
|---|---:|---|---|---|
| Shoulder pitch, shoulder roll | 19.8 N·m | Heavy | moteus x1 | none shown to fit |
| Elbow, shoulder yaw | 8.0 N·m, or 5.9 with light wrists | Arm | moteus n1 | Damiao J4340P, too slow on an empty battery |
| Wrist pitch, wrist roll | 1.4 N·m | Small | moteus c1 on its own 24 V | RobStride EduLite 05, Damiao J4310 |
| Neck, only in the 48-joint robot | 0.6 N·m | Small | moteus c1 | EduLite 05 |
| Hip yaw | 7.4 peak, 1.1 average (RMS) | Arm, maybe smaller | moteus n1 | not studied |
| Ankle roll | 11.3 peak, 4.2 average (RMS) | Arm, do not shrink | moteus n1 | none advised |
| Fingers | [finger study](../../topics/FINGERS.md) | Servo or c1 | moteus c1 | bus servos |

**The holds are hand sums from our example robot, whose masses are estimates. The leg figures are our simulation. Nothing was built or measured.**

**"Open protocol" is not "open firmware".** For Damiao, RobStride and SteadyWin we found published commands, but no source for the program inside. We found no outside stop for any of them that works without their own processor.

**What they do when commands stop differs, and one kind keeps pushing:**

| Unit | When commands stop | As shipped |
|---|---|---|
| moteus | We choose: with our settings it slows, then holds position | On, but check every setting |
| Damiao | Lets go | Default time not found |
| RobStride EduLite 05 | Lets go | **Off** (value 0) |
| Dynamixel XL330 | Stops, refuses new targets | **Off** (value 0) |
| Feetech ST series | No such setting in the table | Not available |
| SteadyWin GIM3505-9 with its GDK board | **Keeps its last command** | Not available, says a team using it |

Letting go drops a raised arm. Keeping the last command can keep pushing. Neither replaces a brake or a supply cut.

Written 2026-12-23. No program was run. Prices belong to [prices](prices.md).

## Words

- **Hold:** torque needed to stand still against gravity.
- **Rated torque:** what the maker says a unit can give for long, in the maker's own test. **Peak** is for moments.
- **Watchdog:** a timer that acts when commands stop arriving.
- **Backup diodes:** parts that limit the supply voltage if the main clamp fails. Ours let through 52.9 V when warm ([package](../../topics/PACKAGE.md)).

## The sums

Gravity is 9.81 m/s². Lengths and link masses are from [make.py](../../../../independent/commercial/openstack/robot/make.py). Each planned arm unit weighs 0.83 kg: motor 0.23, gear 0.45, drive and fan 0.05, brake 0.10 ([pack.py](../../../../independent/commercial/studies/robotpack/pack.py)). **Gear and brake masses are guesses.** The load sits 0.12 m past the wrist, as in that program.

**Shoulder, arm straight out, kg·m:**
- Upper arm 0.6 × 0.135 = 0.081. Elbow unit 0.83 × 0.25 = 0.208.
- Forearm 0.4 × 0.38 = 0.152. Wrist units 0.83 × 0.47 + 0.83 × 0.49 = 0.797.
- Hand 0.3 × 0.56 = 0.168. Sum 1.405, or **13.8 N·m** with an empty hand.
- With 1 kg at 0.61 m: 2.015 × 9.81 = **19.8 N·m**. The robot study held 1 kg with a bent elbow, where the load is only 12.5 N·m. Another page gives "up to 21 N·m" for this arm ([false stop](../../topics/FALSESTOP.md), line 42) without naming the pose.

**Elbow:** 0.4 × 0.11 + 0.83 × 0.20 + 0.83 × 0.22 + 0.3 × 0.29 = 0.480 kg·m. With 1 kg at 0.34 m: 0.820 × 9.81 = **8.0 N·m**. Shoulder yaw sees the same in its worst pose.

**Wrist:** (0.3 × 0.07 + 1 × 0.12) × 9.81 = **1.4 N·m**. This is the worst direction for either wrist joint.

**Neck:** a 1 kg head at 0.10 m, tipped to the 0.7 rad limit: 9.81 × 0.10 × sin 0.7 = **0.63 N·m**.

**Light units pay twice.** Put 0.30 kg units at the wrist and 0.375 kg at the elbow:
- Shoulder: 1.393 × 9.81 = 13.7 N·m, **31% less**.
- With a 0.10 kg brake added to each: 14.9 N·m, 25% less.
- Elbow, without brakes: 0.597 × 9.81 = 5.9 N·m.
- Robot mass: 4 × 0.53 + 2 × 0.455 = 3.0 kg less, before brakes.

**The shoulder still needs the heavy unit.** An n1 with a be8108 can hold 13.8 A ([robot study](../../topics/ROBOTPACK.md)). At 14:1 that is (13.8 × 0.0615 × 14 − 0.41) ÷ 1.0965 = 10.5 N·m, below 13.7.

## What it would change in our design

1. **Give shoulder roll the heavy unit too, or forbid lifting 1 kg sideways.** The robot study put heavy parts only at shoulder pitch. An arm held out sideways puts the same 19.8 N·m on shoulder roll. A be8108 gives about 17 N·m at its peak.
2. **Split "other arm joints" into elbow and wrist.** One size for both gives the wrist about 10.5 N·m of hold where 1.4 is needed, and its weight loads the shoulder.
3. **Try a c1 with a small motor at the wrist as the open choice.** By hand it fits from about 9:1 (finding 10). It saves money. It saves weight only if the gear is also smaller.
4. **Give the c1 its own 24 V supply.** Its limit is 51 V, below the 52.9 V the diodes let through.
5. **If a closed unit is used, set its watchdog, read it back after every power-up, and test it by pulling the bus.** Zero means off on two of these makes.
6. **Give closed units their own supply branch.** A supply cut is the only outside stop we know for them, and it stops everything on that branch.
7. **Do not take ankle roll down a size.** It is small in mass but not in torque.
8. **Decide brakes by the energy of a fall, not by the unit's price.** From straight out to hanging, with 1 kg: shoulder 19.8 J, elbow 8.0 J, wrist 1.4 J. A wrist may do without a brake if a dropped load can hurt nothing. This is a proposal for the owner, not a rule.

## Findings

**1. Two published open arms already use big units near the shoulder and small ones at the wrist.**
- Value: OpenArm 2.0 lists 20, 9 and 3 N·m rated units. A parts list gives the 20 N·m unit to joints 1 and 2, the 9 to joints 3 and 4, the 3 to joints 5 to 8. Seeed's reBot B601-DM uses three J4340P, then four J4310.
- Source: [OpenArm motor page](https://abetomo.github.io/openarm/hardware/openarm-2.0/motor) (a copy of the project's pages). Joint numbers come from a search summary of its [parts page](https://abetomo.github.io/openarm/hardware/bill-of-materials/procuring-components), not opened. [reBot guide](https://wiki.seeedstudio.com/rebot_b601_dm_getting_started/), motor table.
- Type: maker's specification. Confidence: high for the pattern, medium for OpenArm's joint numbers.
- Affects: `topics/PACKAGE.md`. Their 20 N·m shoulder agrees with our 19.8 sum, though their arm is a different one.

**2. RobStride's small unit ships with its watchdog off.**
- Value: `canTimeout`, default 0, which means disabled. 20,000 means 1 s. After that the motor goes to reset mode.
- Source: [EduLite 05 manual](https://wiki.aifitlab.com/robstride-docs/edulite-05-instruction-manual), parameter 0x7028. A separate [ROS 2 driver](https://raw.githubusercontent.com/s2015-turtle/robstride_ros2/main/README.md) says the official manuals list 0, and refuses to run with 0.
- Type: maker's specification on a reseller's page, and a driver's documentation. Confidence: high for this model, medium for the others.
- Affects: `MARKET.md`, which says "unknown" for the RobStride 01.

**3. The EduLite 05 fits the wrist on paper, with little room.**
- Value: 1.8 N·m rated at 100 rpm, 6 N·m peak, 242 g, 15 to 60 V, 9:1. Our hold is 1.4, so 1.4 ÷ 1.8 = 77%.
- Condition: the rating assumes a 70 × 70 mm aluminium plate, and motion, not standstill.
- Source: the manual above; plate size from [a reseller's sizing guide](https://openelab.io/blogs/learn/robstride-joint-torque-thermal-sizing-can-setup).
- Type: maker's specification and vendor claim. Confidence: medium. Nobody independent measured it, as far as we found.
- Affects: `ARCHITECTURE.md`.

**4. Bigger ratings also depend on bigger cooling plates.**
- Value: RobStride 04 gives 40 N·m with a 345 × 345 mm plate and 35 N·m with 220 × 200 mm, both at 50 rpm.
- Source: the same sizing guide. Type: vendor claim. Confidence: medium.
- Affects: every "rated" figure we compare. A robot limb has no such plate.

**5. Damiao units let go when commands stop.**
- Value: with no command in the set time the motor leaves "enabled" mode. Too high or low a voltage, too much heat or too much current does the same. The time is register 0x09, in steps of 50 µs.
- Source: [J4340P manual](https://doc.switch-science.com/media/files/5e033168-99f1-4d2d-b758-e03192a1f071.pdf), pages 12 and 13 (Chinese, our reading). Step size: [Seeed's Damiao page](https://wiki.seeedstudio.com/damiao_series/).
- **The value as shipped is in neither.** The manual allows 0 and does not say what 0 does.
- Type: maker's specification. Confidence: high for letting go.
- Affects: `MARKET.md` ("Stops if commands cease? Yes").

**6. The J4340P is strong enough for the elbow but probably too slow.**
- Value: 9 N·m rated, 27 peak, 40:1, about 375 g. The 48 V version turns 100 rpm unloaded.
- Our sum: speed scales with voltage. On an empty 24.8 V battery, 100 × 24.8 ÷ 48 = 52 rpm = 5.4 rad/s, unloaded. The project asks for 9.6 N·m at 5 rad/s. Almost no voltage is left to make torque.
- The 24 V version cannot join our 37.8 V supply. Its recommended limit is 32 V.
- The 48 V version should stay below 52 V. Our backup diodes let through 52.9 V.
- Source: the same manual, page 11 for speeds and page 12 for limits. Type: maker's specification plus our estimate. Confidence: medium.
- Affects: `ARCHITECTURE.md`, `topics/PACKAGE.md`.

**7. An arm of this kind drops its load when power goes.**
- Value: the operator's safety page warns that a held load falls quickly if power is lost in an emergency stop. It mentions no brake.
- Source: [OpenArm safety page](https://roboticscenter.ai/hardware/openarm/safety), by a reseller, not the project.
- Type: vendor claim. Confidence: medium. The project pages we opened do not mention brakes.
- Affects: `topics/ROBOTSTOP.md`. It supports our brake advice.

**8. One small SteadyWin unit holds its last command after the program dies.**
- Value: NVIDIA's open neck uses three GIM3505-9 on one CAN bus. Its page says the drives have no watchdog. Killing the program leaves the neck holding.
- Source: [GEAR Neck software page](https://research.nvidia.com/labs/gear/hardware-prototypes/GEAR_Neck/software.html).
- Type: user report by the team that built it. Confidence: high for this drive board, low for other SteadyWin boards.
- Affects: any plan for a neck. For a neck, holding is mild. For an arm with a torque command it is not.

**9. SteadyWin's GIM6010-8 has a brake output, but its firmware is not shown to be open.**
- Value: 5 N·m rated, 11 N·m stall, 388 g, 8:1, 12 to 72 V limits. The output holds a brake open while the drive has power. Without power the brake closes.
- An independent builder measured 55 N on a 200 mm arm: 55 × 0.2 = 11 N·m, as the maker says.
- The manual calls it compatible with ODrive. Its processor is an N32G455. Open ODrive 3.x builds for an STM32F405 (`vendor/ODrive/Firmware/Tupfile.lua:265`). So the open code will not run on it unchanged.
- **The brake output is not an outside stop.** The manual describes it closing on lost power, not when the program freezes.
- Source: [manual rev 1.2](https://sdalal1.github.io/assets/pdf/SteadyWin_GIM6010-8_Manual_rev1.pdf), sections 1.2, 1.3, 2.3, 2.4.7, 2.5, 3.1.2. [Builder's test](https://hackaday.io/project/202366-the-unnamed-spider-bot/log/239789-steadywin-gim6010-8-stock-controller-vs-odrive-vs-tinymovr).
- Type: maker's specification, one user's measurement, code reading. Confidence: medium.
- **Against us:** the same builder could not make this motor turn on a moteus c1 and gave up. Swapping an open drive into a cheap geared motor is not proven.
- Affects: `OPEN-HARDWARE.md`.

**10. A fully open wrist is plausible: moteus c1 with an mj5208 motor.**
- Our sums, with the friction and motor figures of [catalog.py](../../../../independent/commercial/studies/gearing/catalog.py):
  - At 9:1, hold: (1.38 × 1.0965 + 0.41) ÷ 9 = 0.213 N·m. Divided by 0.0273 N·m/A: 7.8 A.
  - Heat: 1.5 × 7.8² × 0.047 = 4.3 W. Times 4.55 K/W, with hotter copper: about 62 °C in 40 °C air.
  - At 5:1: 14 A and about 128 °C. That fails our 110 °C limit.
  - Three times the hold, at 14:1: (4.1 × 1.0965 + 0.41) ÷ 14 ÷ 0.0273 = 12.9 A. The c1 allows 20 A peak.
- Source for the c1: `vendor/moteus/docs/reference/hardware.md`, electrical limits.
- Type: estimate. Confidence: low to medium. **The c1's own heat at 7.8 A was not checked.** A 9:1 from two 3:1 stages is an idea, not a tested joint.
- Weight: with the same 0.45 kg gear guess it saves only about 0.07 kg. The gear, not the drive, decides.
- Affects: `topics/PACKAGE.md`, which rules the c1 out for "arm joints" as one class.

**11. The planned elbow fits, but holding 1 kg straight out runs it hot.**
- Our sum: (8.04 × 1.0965 + 0.41) ÷ 14 ÷ 0.0615 = 10.7 A, under 13.8. Heat 15.7 W, winding about 95 °C in 40 °C air, limit 110.
- With light wrists: 5.9 N·m, 7.9 A, about 67 °C.
- Type: estimate. Confidence: medium. Friction may help or hinder at rest.
- Affects: `topics/PACKAGE.md`, `topics/ROBOTPACK.md`.

**12. Bus servos suit light hands and small robots, not this wrist.**
- Value: STS3215, 7.4 V: 5 kg·cm rated = 0.49 N·m. Stall 19.5 kg·cm = 1.9 N·m. The wrist hold is 1.4.
- Life test: over 100,000 moves at one fifth of stall. At one move each way every 1.5 s that is about 100,000 × 1.5 ÷ 3,600 = 42 h.
- Source: [data sheet, machine translated](https://core-electronics.com.au/attachments/uploads/sts3215-smart-servo-datasheet-translated.pdf), pages 3 to 6.
- Type: maker's specification. Confidence: medium. The 12 V version is stronger and was not opened.
- Affects: `topics/MULTIAXIS.md`.

**13. Feetech's table has no watchdog. After an overload the servo weakens itself.**
- Value: over 80% of full torque for 2 s, it drops to 20%.
- Source: [Waveshare's ST memory table](https://docs.waveshare.com/Memory_Map_Explanation/ST_Servo_Memory_Map_Explanation), addresses 34 to 36.
- Type: vendor documentation. Confidence: high that the table lacks it. What a servo does with a dead bus is unverified.
- Affects: `topics/BRUSHED.md`, which already says so.

**14. The Dynamixel XL330 has a watchdog, off as shipped.**
- Value: address 98, default 0, steps of 20 ms. When it trips the motor stops and refuses new targets until cleared. On an error it switches torque off, and only a reboot brings it back.
- Stall 0.52 N·m at 5 V. Too weak to hold our 0.63 N·m neck.
- Source: [maker's page](https://emanual.robotis.com/docs/en/dxl/x/xl330-m288/), sections Bus Watchdog and Shutdown.
- Type: maker's specification. Confidence: high. Whether "stops" means it holds torque in position mode is not stated there.
- Affects: `topics/BRUSHED.md`.

**15. Servo hands have the best published endurance here. Servo bodies run hot.**
- ORCA hand: over 10,000 cycles, about 20 h, without hardware failure ([paper](https://arxiv.org/html/2504.04259v2)). Its fingertip sensors did fail.
- LEAP Hand: 2 kg on one finger for an hour, motors cool ([paper](https://ar5iv.labs.arxiv.org/html/2309.06440)).
- ToddlerBot, 3.4 kg, all Dynamixel: up to 7 falls before breaking. Rising motor heat caused more falls ([paper](https://arxiv.org/html/2502.00893v4)). A 1.0 N·m servo moves its neck.
- Counter-evidence: one user burned out three STS3215 on a small arm, another "a number" of servos after software drove them into stops ([forum](https://groups.google.com/g/hbrobotics/c/wMPp7it97i4)).
- Type: measured by the makers, and user reports. Confidence: medium. Hours, not months.
- Affects: `topics/FINGERS.md`.

**16. A servo with a built-in spring brake exists, but not at a useful size here.**
- Value: Dynamixel YM070-210-B001: 0.32 N·m continuous, 530 g, 24 V, spring-applied brake. The page gives no brake torque.
- Source: [maker's page](https://emanual.robotis.com/docs/en/dxl/y/ym070-210-b001-rh). It is the bare motor version without a joint gear.
- Type: maker's specification. Confidence: high. Geared versions were not opened.

**17. We found no open replacement firmware for these finished units.**
- Searched for RobStride, Xiaomi CyberGear, Feetech STS3215, Dynamixel XL330 and SteadyWin. We found only programs that talk to them.
- [OpenServoCore](https://github.com/OpenServoCore/open-servo-core) is open hardware and firmware for small servos (MIT or Apache-2.0, boards CERN-OHL-P). Its page names no supported servo and shows no results.
- RobStride's [release page](https://gitee.com/robstride/rob-stride_release) declares no licence.
- Type: absence after one or two searches each. Confidence: medium.

## Money, roughly

From the listed and estimated prices in [prices](prices.md) and `catalog.py`, for four wrist joints:
- Drive: 4 × ($139 − $69) = $280. Fans no longer needed: 4 × $29 = $116.
- Motor: 4 × ($100 − $74) to 4 × ($180 − $74) = $104 to $424.
- **Together about $500 to $820 less**, before a 24 V converter for the c1. Its heat without a fan is unproven.

Two more x1 with heavy motors for shoulder roll cost 2 × ($175 + $32 + $149) − 2 × ($139 + $29 + $100 to $180) = **$16 to $176 more**. So the two changes together probably save a little. **The larger gain is a lighter arm.**

## Contradictions with our pages

| File | It says | What we found |
|---|---|---|
| `topics/ROBOTPACK.md`:181 | The smallest cure is heavy parts at the two shoulder pitch joints | True for an arm in front. Sideways, shoulder roll carries the same load |
| `OPEN-HARDWARE.md`:108 | A light arm joint, not the shoulder, must hold 3.2 N·m | The elbow holds about 8 N·m with 1 kg straight out, 4.7 empty. The wrist holds 1.4. The Michigan 15:1 at about 8.2 N·m has no room at the elbow |
| `topics/PACKAGE.md`:24 | One unit for all "other arm joints" | Elbow and wrist differ by 8.0 ÷ 1.4 = 5.8 times |
| `MARKET.md`:108 to 110 | Damiao stops if commands cease: yes. RobStride 01: unknown | "Stops" means lets go, so a raised arm falls. The time as shipped is not published. RobStride's EduLite 05 ships with it off |
| `MARKET.md`:116 | No hardware stop documented for any of these | Still true. SteadyWin, not in that table, has a brake output that acts on lost power only |
| `ARCHITECTURE.md`:7 | RobStride gives the clear saving | Still possible. The ratings behind it assume metal plates a limb does not have |

**Our main advice survives.** Nothing here is an open unit with a better stop than moteus. The evidence against us is about size: we planned one arm unit where two sizes fit better.

## What remains unknown

- Damiao's watchdog time as shipped, and what 0 does.
- Whether any of these units has a reset pin a stop board could reach. We found no RobStride teardown.
- Real gear play, friction and life of every unit here. We found makers' figures only.
- Heat at standstill. Makers rate them turning.
- What a unit does with its own braking energy when its supply branch opens.
- Whether a moteus c1 can run the bare motor of a cheap geared unit. One person tried and failed.
- The real gear and brake mass. If our 0.45 kg guess is wrong, so are the elbow and shoulder sums.
- MyActuator units: the protocol file refused us, so nothing about them is stated here.

## Experiment cards

*Proposals only. No hardware step here is approved for use. Each needs the owner's written yes first.*

**A. Shoulder roll with the arm out sideways**
- Question: does the planned shoulder roll hold 1 kg sideways?
- Why: the robot study tested only the arm in front.
- Method: the existing robot model, arm at 90° to the side, 1 kg, hold and slow lift.
- By hand: 19.8 N·m, above the 17 N·m peak. It should sink or hit its limit.
- Would change our minds: a hold below 10.5 N·m.
- Load: light. Priority: **high**.

**B. The arm with light wrists**
- Question: how much shoulder heat and speed do light wrists buy?
- Why: it decides whether a second unit size is worth the trouble.
- Method: same model, wrist units 0.83, 0.55 and 0.30 kg.
- By hand: shoulder hold 19.8, about 17.1 and 14.8 N·m, with the elbow unit unchanged.
- Would change our minds: under 10% less winding heat at the shoulder.
- Load: light. Priority: high.

**C. The c1 at the wrist**
- Question: can a c1 without a fan hold 7.8 A?
- Why: finding 10 checked only the motor.
- Method: the existing drive heat program with the c1, 24 V, 40 °C, then one bench hold with a weight on a padded stop.
- By hand: motor winding 62 °C. Drive: no sum yet.
- Would change our minds: the c1 cuts its current within ten minutes.
- Load: light, then hardware. Priority: medium.

**D. Pull the bus on every candidate**
- Question: what does each unit really do when commands stop, as shipped and with the watchdog set?
- Why: the documents disagree in kind: let go, stop, or keep pushing.
- Method: unit clamped, bare shaft, no arm. Send a small speed command, unplug the bus, record shaft angle and supply current. Repeat after a power cycle.
- By hand: Damiao and RobStride coast after the set time. With 0, RobStride keeps turning.
- Would change our minds: a setting that does not survive a power cycle.
- Load: hardware. Priority: high before buying more than one.

**E. Standstill heat of one small unit**
- Question: how much torque can it hold still, on a printed bracket?
- Why: ratings assume a metal plate and turning.
- Method: known weight on a short arm resting just above a padded stop, winding temperature for one hour.
- By hand: 1.4 N·m on an EduLite 05 is 77% of its rating, so (0.77)² = 60% of rated winding heat.
- Would change our minds: it reaches its limit within an hour.
- Load: hardware. Priority: medium.

## Sources opened

**Read in full or in the part named**
- Project: `topics/ROBOTPACK.md`, `topics/PACKAGE.md` (first half), `topics/STARTER.md` (first half), `OPEN-HARDWARE.md`, parts of `MARKET.md`, `ARCHITECTURE.md`, `topics/FINGERS.md`, `topics/HOLDARM.md`, `topics/STEPPING.md`, `make.py`, `pack.py`, `catalog.py`, moteus `hardware.md`. `BUY-OR-BUILD.md` does not exist.
- Damiao J4340P manual 1.0, Chinese: limits, protections, registers. Saved outside Git as `docs/datasheets/library/act_damiao_j4340p_switchscience.pdf`.
- Damiao J4310 V1.1 manual: modes and fault codes. Its key-parameter table is a picture and was not read. Values come from Seeed's page.
- SteadyWin GIM6010-8 manual rev 1.2: specification, connectors, parts list.
- STS3215 7.4 V data sheet: pages 1 to 6, as pictures.

**Read through a page-reading tool, which answers questions and can miss things**
- EduLite 05 manual; RobStride ROS 2 driver README; RobStride release page; reseller's sizing guide; reseller's page on the reBot RS arm.
- OpenArm repository page, motor page, FAQ and register list; reseller's OpenArm safety page.
- Seeed: Damiao page, reBot B601-DM guide, course chapter 4.
- GEAR Neck: front page and software page.
- XL330 and YM070 pages (first 100,000 characters each); Waveshare ST table.
- ORCA, LEAP Hand, ToddlerBot and Berkeley Humanoid Lite papers; builder's log on the GIM6010-8; forum thread on STS3215; OpenServoCore page.

**Could not open**
- MyActuator protocol 4.01 (refused). Pollen Robotics' safety page (not found). A Damiao Python driver's register page (no address). LeRobot's Damiao page (gone). A RobStride issue on a motor ignoring stop (no address).
