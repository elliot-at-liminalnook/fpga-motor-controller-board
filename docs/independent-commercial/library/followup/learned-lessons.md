# Other teams' first joints failed by loose parts, heat and operator slips. Prove the sensor mount under load, with the power off, before the arm goes on

Written 2026-12-23, corrected the same day after [review](learned-lessons-REVIEW.md) ([list](#changed-after-review)). Desk research: nothing here was built, run or measured by us. Sums are ours, by hand. Project figures are simulation or estimates.

**Nobody may be within reach of a powered joint or a raised weight, at any step.**

## The answer

1. **The motor's angle sensor must not move, neither under load nor by slipping.** The maker of moteus lost control of a leg joint after 6 to 7 minutes and blamed a bending bracket. An ODrive user lost most of a motor's torque because a sleeve slipped on its shaft. Our bench day has no check aimed at a bending mount.
2. **Some faults appear at once, others after minutes or an hour.** A forgotten zero broke a knee on the first day on a test jig. A hot drive felled a robot after about an hour. Our bench day "lasts seconds of motion", so it can miss the slow kind.
3. **Mistakes by the person belong on the list beside broken parts.** All six top teams of a large robot contest reported major operator errors.
4. **Simply cutting power breaks robots too.** One 10 kg robot lost a leg when its program cut every motor at once. A brake must close, or the joint must be lowered.
5. **Energy from a turning motor kills electronics, even with the supply off.** One team destroyed two motor drivers by spinning unpowered wheels in a bearing test.
6. **Batteries burn, and hands reach in.** Charging batteries burned, or were suspected, in two cases without injury. One lab fire of unknown cause sent students to hospital. A battery from a school project burned and a firefighter was hurt. One builder's finger was cut when he steadied a moving robot.
7. **We found no count of injuries or failures for student or open robots.** So nobody can say how likely any of this is. These are stories, and teams rarely publish the bad ones.

**None of this argues for a custom drive.** Most failures were mounts, gears, wires, heat, energy and habits. A new drive would share them.

## What changes in our first ten steps

"New" means that neither we nor the reviewer found it in BENCHDAY, FIRSTJOINT, MEASURE or the procedures folder. All of these are proposals.

| # | Step | What the lessons change | Findings | Status |
|---:|---|---|---|---|
| 1 | Mark the arm's full reach; fit the fixed panel | Add one rule: **never steady, catch or free a powered machine by hand.** Let it fall | 11, 12, 14 | New in this wording |
| 2 | Bench supply, series diode, clamp | Join plugs before switching on. No battery. Fuse, leads and clips chosen together | 5, 6, 7 | Mostly there already |
| 3 | Bare drive, no motor | With power cut and the data cable still in, **measure whether the board is really dead** | 8 | New |
| 4 | Bare motor, clamped down | Glue the magnet. Lock sensor board and holder. Tie down the cables. Check direction and angle before any gear | 1, 18, 19 | Agreed in the angle review; the cable rule is new |
| 5 | Brake alone | Ten closings cool, ten warm | – | Agreed in the reality review |
| 6 | **Gear on, power off: load the joint and measure the sensor mount** | Card A. Nothing is powered and nothing is raised | 1, 18 | **New, most important** |
| 7 | Before the first move with the gear | **Refuse to move until the zero has been checked against a mark** | 4 | The boards' start check exists on paper; the bench kit needs its own |
| 8 | Light arm near hanging | Small angle, low speed and low current limits first. Test the stop before each session | 4, 12 | Mostly there |
| 9 | One hour of slow swings, then inspect | Card C. Screws, plugs, gear play, angle. This hour is long, **not warm** | 1, 9 | New |
| 10 | Only now raise the arm | Written list, one person reads, one acts. Stop for the day when tired | 4, 15 | New habit |

**If only one thing is added, add step 6.** It aims at the cause given in finding 1, and the motor cannot run away because it has no power.

**A warm check of the bare motor (card B) is optional.** Only finding 2 supports it, and that has no numbers.

## Words

- **Drive:** the board that runs one motor. **Bus:** the plus and minus wires that feed it.
- **Clamp:** a switch and resistor that burn energy a braking motor sends back.
- **Zero:** the known starting angle from which the program counts.
- **Electrical degrees:** the angle as the magnets see it. Our motor has 20 pole pairs, so 1 degree of shaft is 20 electrical degrees.
- **Sensor mount:** everything that holds the angle sensor in line with the magnet on the motor shaft. On a moteus the sensor sits on the drive board, so the board's bracket is part of it.
- **Dial gauge:** a mechanical pointer that shows movements of about 0.01 mm.

## Hand sums

**1. How far may the sensor turn?** Push falls with the cosine of the electrical error.

| Shaft error | Electrical error | Push left |
|---:|---:|---:|
| 0.5° | 10° | 98 % |
| 1° | 20° | 94 % |
| 3° | 60° | 50 % |
| 4.5° | 90° | none |
| over 4.5° | over 90° | wrong direction |

So 4.5° of shift at the motor sensor is enough to lose the joint. Input: 20 pole pairs, `independent/commercial/joint/outside/PARTS.md` line 10. This ignores small effects from the iron.

**2. Can a painted mark show it?** No.
- At an assumed 40 mm radius, 0.25° is 40 × 0.00436 = **0.17 mm**, and 1° is 0.7 mm.
- A brush line is wider than 0.17 mm. Use a dial gauge. A paint mark shows only a screw that has clearly turned.

**3. How warm does an hour make the motor?** Take 20 A through the resting motor: 1.5 × 20² × 0.024 Ω = 14.4 W.
- Hottest winding: 14.4 × 2.55 K/W = about 37 °C of rise, before hot copper is counted.
- Motor body, where the sensor mount sits: 14.4 × (0.97 to 1.27) = **only 14 to 18 °C**.
- One hour reaches about 95 % of that, with a time constant near 1,214 s.
- The K/W figures are our guesses from [motor-heat](../procedures/motor-heat.md), "Expected readings".

**4. How warm is the hour of slow swings?** Hardly at all.
- At 17° from hanging, even the full arm needs only 17.3 × sin 17° = 5.1 N·m.
- With about 1.2 N·m of assumed friction: 6.3 ÷ 15 ÷ 0.083 = 5 A.
- Heat: 1.5 × 5² × 0.024 = 0.9 W, or about 2 °C at the hottest winding.

**5. What does a clean hour prove?** With no failure in time T, the failure rate is below about 3 ÷ T, with 95 % confidence.
- One clean hour: below 3 an hour. The true average time to failure could still be 20 minutes.
- This holds only if the rate stays constant. Wear and loosening grow with time, so for them it says less.

**6. Can a falling arm destroy a drive that is off?** Not by turning the motor, on our numbers.
- Speed at the hand 3.4 m/s ([BENCHDAY](../../topics/BENCHDAY.md)) ÷ 0.4 m = 8.5 rad/s at the joint.
- × 15 = 128 rad/s at the motor = 1,220 rpm.
- ÷ 100 rpm per volt = **about 12 V**. The x1's absolute limit is 54 V (`vendor/moteus/docs/reference/hardware.md` line 20).
- Even a fall from straight up gives about 21 V (34.6 J instead of 11.4 J, so √3 times the speed).
- 54 V would need 5,400 rpm at the motor. One maker's cordless drills list top speeds of [1,900](https://makitatools.com/products/details/XFD17Z) and [2,100 rpm](https://www.makitatools.com/company/press-releases/2021/makita-releases-new-premium-18v-lxt-brushless-driver-drill), so about 19 to 21 V. We did not check high-speed rotary tools.

**7. But the falling arm may switch the drive on.**
- The x1 is specified from 10 V (same line). The fall passes that: 10 ÷ 12.2 = 82 % of top speed.
- Falling from 70°, the arm is above 82 % between about 38° on each side of the bottom. That is 1.34 rad at roughly 8 rad/s, or **about 0.17 s**.
- Charging 2.4 mF to 12 V takes only ½ × 0.0024 × 12² = 0.17 J, against 11 J in the swing.
- In our runs of the maker's firmware, a drive that boots stays stopped until told to move ([RESETSTOP](../../topics/RESETSTOP.md)). So the likely effect is a live board, not a push.
- Its low-voltage fault cannot warn us: the 4 V check runs only while the drive is active (`fw/bldc_servo_control.h`, near line 1790).
- Left out: diode losses, and the time and lowest voltage at which the board really starts. **Unverified.**

**8. A drive that is on is different.** It can pump braking energy into the bus.
- *Ceiling:* one 11 J stroke into 2.4 mF from 24 V, with no fault and no loss: √(24² + 2 × 11 ÷ 0.0024) = √9,743 = 99 V.
- *Better estimate:* our simulation of one x1 joint with the battery gone gives **66 to 69 V**, or 89 to 110 V without the diode on the board ([REGEN](../../topics/REGEN.md)). That run used 470 µF.
- The drive reports a fault at 56 V (`fw/bldc_servo_structs.h`, `max_voltage`), but in that simulation it is not an instant cut-off.
- Both figures are above 54 V. That is why the clamp comes before motion.

## Findings

### What broke

**1. A moteus joint lost control after 6 to 7 minutes. Its maker blamed a bending bracket.**
- Value: loss of control after about 6 to 7 minutes of jumping. After a new magnet it came back at about 15 minutes. Stiffer brackets, fitted together with forced air, ended it.
- Cause as given: the leg hung out to one side and the test rail put a large torque on the bracket. That is **load, not heat**.
- Source: [maker's blog, 2019-03-07](https://blog.mjbots.com/2019/03/07/controller-r3-and-endurance-testing/), yaw axis part.
- Type: user report by the drive's maker, on an early board and a printed leg. The bending was concluded, not measured.
- Confidence: medium. First-hand, but one leg, and two cures were applied together. Read through a page tool.
- Affects: BENCHDAY, COMMISSIONING.

**2. Drives that stayed hot lost their angle calibration, and it fed on itself.**
- Value: no numbers. A joint slightly out of calibration sags, needs more torque, gets hotter and drifts further.
- Source: [same blog, 2019-05-15](https://blog.mjbots.com/2019/05/15/making-things-walk-and-failing/).
- Type: user report by the maker. Confidence: low to medium. It is a few sentences, no first cause of the drift is given, and today's boards are newer.
- Affects: BENCHDAY, `library/procedures/motor-heat.md`. Its first part uses no drive, so it cannot see this.

**3. One hot drive felled a 10 kg robot, and the fall snapped a leg.**
- Value: about one hour outdoors on a warm day. One drive hit its temperature limit. The robot's program then cut power to all the others.
- The author's cure: heatsink the drive, strengthen the leg, and let healthy joints sink slowly when one fails.
- Source: [same blog, 2019-10-11](https://blog.mjbots.com/2019/10/11/failing-more-gracefully/). Our [field report](../field/reports.md) already has this event.
- Type: user report by the maker. Confidence: high for the event.
- Affects: ROBOTSTOP. It supports stopping one joint and not the whole robot.

**4. A forgotten zero broke a knee on the first day on the test jig.**
- Value: one broken knee, 2019-10-31. The builder says he will have to put the joint's absolute angle sensor back. The log does not say whether he did.
- Source: [build log "Broken Knee"](https://hackaday.io/project/167855-simple-cycloidal-robot-leg-for-quadruped/log/170439-broken-knee).
- Type: user report. Confidence: medium to high. The forgotten zero is the only cause he names; he does not describe the break.
- Affects: BENCHDAY steps 0 and 3, STOPBOARD start check.

**5. Turning wheels destroyed electronics that had no supply.**
- Value: two motor drivers and one battery management board, 2022-03-25. The motors acted as generators, and the energy had nowhere to go.
- Source: [student rover team](https://www.fhnw.ch/plattformen/erc-rover/cooking-recipe-fried-electronics-with-a-sprinkle-of-stupidity/).
- Type: user report. Confidence: medium. No voltage was given.
- Affects: any test that turns our motor from outside. Sum 6 gives the speed limit.

**6. A mains supply is the wrong source for fast or loaded motion.**
- Value: returned current can "sometimes" damage the device. No number, and no event is described.
- Source: [master's thesis, Trento, 2021](https://legged-robot.github.io/resources/Vasilije_Rakcevic.pdf), Appendix C, p. 54. Text read.
- The moteus maker also warns that the voltage can rise without bound when the power has nowhere to go (`vendor/moteus/docs/guides/electrical-setup.md`, "Regenerative braking safety").
- A related event: a nearly full battery probably disconnected itself during a jumping test, the bus voltage shot up and every drive stopped ([maker's blog, 2019-11-04](https://blog.mjbots.com/2019/11/04/flux-braking-with-the-moteus-controller/)). The battery part is the author's theory.
- Type: advice, a maker's warning and a user report. Confidence: medium.
- Affects: BENCHDAY supply list. The diode and clamp are already agreed.

**7. A 7.5 A fuse did not blow while the wiring overheated and smelled of smoke.**
- Value: 7.5 A fuse, hot leads and clips, power cut by hand. Three of five motors were judged bad in the retest. Sensor wires also came out during these tests.
- Source: [student team test log, 2024-05-22 and 23](https://uwaterloo.atlassian.net/wiki/spaces/UWRT/pages/43986812958).
- Type: user report. Confidence: medium. The current was not recorded in what we read.
- Lesson: a fuse protects a wire only if the wire and its clips can carry more than the fuse. No crocodile clips in the motor supply.
- Affects: BENCHDAY, `steps.py`, which says only "24 V with a fuse".

**8. A board with its power plug out can stay half alive through the data wires.**
- Value: boards were "at least partially" powered through the CAN lines when only one board had power. No voltage given.
- Source: the same thesis, Appendix C, pp. 54–55. Text read. The board was a reworked open design, **not a moteus**.
- Type: user report. Confidence: medium for that board. For moteus: unverified.
- Affects: the supply-cutting stop board, and every "power is off" check.

**9. Moving wires and screws came loose, or broke.**
- *Loosened:* a screw terminal in the moving part of a leg kept loosening. Moving it to a still place cured it (source of finding 1).
- *Loosened:* a research humanoid fell 38 times with only two hardware failures, both from loose screws and glue ([2407.21781](https://arxiv.org/html/2407.21781), section 5.3).
- *Broke:* screw terminals broke stranded wires several times. The team wished it had used ferrules, small metal sleeves ([student report, 2017](https://digital.wpi.edu/downloads/ft848s19b?locale=zh), section 8.2, p. 91).
- Type: user reports, and a count by its authors. Confidence: medium. Two teams report loosening and a third a different wire fault.
- Affects: BENCHDAY, wiring pages.

**10. Too little margin, and plastic gears.**
- The same 2017 student team wished for two or three times more actuator strength. Its plastic gears failed under the robot's weight, and two kinds of motor controller shut down (sections 6.1.1 and 8.1–8.2).
- The moteus maker's motor housing could not carry a robot of about 20 lb ([2019-05-23](https://blog.mjbots.com/2019/05/23/working-around-motor-shroud-failures/)).
- A small robot's gearboxes broke when dropped from 75 cm with motors on, and only from 100 cm with motors off. That happened in two of five landing directions, bottom and front. The number of drops is not given ([2508.01149](https://arxiv.org/html/2508.01149v1), Table III).
- Type: user reports; the drop test is measured. Confidence: medium. All were lighter or cheaper machines than ours.
- Affects: gear choice, LEGRATIO.

**18. A slipping sleeve on the motor shaft took away most of a motor's torque.**
- Value: one wheel motor on an ODrive 3.5 reached its current limit with almost no torque, 2022-02-06. A new calibration hid the fault for a while. The user then found a sensor sleeve slipping on the shaft and glued it.
- Source: [ODrive forum thread](https://discourse.odriverobotics.com/t/motor-randomly-stops-producing-torque-until-encoder-offset-calibration/8642).
- Type: user report. Confidence: medium. The cause was found by hand; whether the glue lasted is not said. Read through a page tool.
- Lesson: **if a new calibration cures a weak motor, look for a slipping part.** The moteus maker asks for a rigid, normally glued magnet (`vendor/moteus/docs/guides/mechanical-setup.md` lines 9–10).
- Affects: COMMISSIONING, BENCHDAY, `library/upkeep/service.md`.

**19. Plugging in a debug cable can shift the angle sensor.**
- Value: no number. The sensor sits on the board, so moving the board means calibrating again.
- Source: the Trento thesis, Appendix C, p. 54. Text read.
- Type: user report. Confidence: medium. The same layout, sensor on the board, is used by moteus.
- Rule: tie the cables down, and check the angle after touching any plug.
- Affects: BENCHDAY, COMMISSIONING.

### What hurt people, or nearly

**11. A builder reached out to steady a moving robot, and a joint cut his finger.**
- Value: a grazed, bleeding finger, 2009, a two-legged robot with hobby servos.
- Source: [Boing Boing, 2009-05-01](https://boingboing.net/2009/05/01/hobby-robot-actuator.html). **The page refused us and the reviewer; only search extracts were read.**
- Type: user report. Confidence: low to medium.
- Affects: the rule in step 1. This is a reflex, so a rule alone is weak. Distance and a panel do the work.

**12. Two arms ran away. Protection or the off switch came too late.**
- An angle sensor fault let a home-built arm strike its own body and snap a part, 2022-11-22 ([forum post 302](https://forum.v1e.com/t/madgrizzles-robot/15155?page=16)). The root cause was not found.
- Another arm ran into its stop and burned its motor before the owner could cut power. Its runaway protection was switched on and did not act ([forum, around January 2025](https://synthiam.com/Community/General/Disaster-struck-my-robot-a-few-weeks-ago-22601)). Cause unknown; he had just moved wiring and also suspected interference.
- Type: user reports. No injury is mentioned. Confidence: medium.
- Affects: ROBOTSTOP, VIRTUALJOINT. It supports a stop that does not trust the drive.

**13. Batteries burned, but we found only one injury tied to a named battery.**
- A battery from a student project burned in a New York school on 2024-12-06, and [a firefighter was injured](https://www.aol.com/nyc-high-school-fire-sparked-144033201.html). The article does not say how, whether it was a robot, or whether it was charging.
- A student fell asleep while a robot battery charged, and it exploded. The spare then failed on the same charger, 2022-04-01 ([local news](https://www.wuft.org/education/2022-05-03/uf-electrical-engineering-organization-survives-battery-explosion-wins-first-place-for-ethics-and-community-service)). No injury is mentioned.
- A school robotics store room burned at night in October 2017. A charging battery was suspected, not proven, and nobody was hurt ([school paper](https://harkeraquila.com/37986/news/robotics-room-fire/)).
- One student robot team's lab fire in 2024 sent some students to hospital ([conference abstract](https://techconnectworld.com/World2025/a.php?i=326), **search extract only**). **No cause is stated**, so it does not count as a battery injury.
- Type: reports. Confidence: medium for the events.
- Affects: RECOMMENDATION. It supports "do not buy the battery yet". Later: never charge unattended, and never put a second pack on a charger that has just had a failure.

**14. Workplace records point to fingers and heads at fixed robots, and to legs and feet at moving ones.**
- Value: 77 robot accidents in US severe injury reports, 2015 to 2022.
- Fixed robots: 54 accidents, 66 injuries, mainly finger amputations and fractures of head and torso.
- Mobile robots: 23 accidents, 27 injuries, mainly fractures of legs and feet. That matters once our robot walks.
- Source: according to PubMed, Sanders and others, 2024, abstract ([DOI](https://doi.org/10.1016/j.apergo.2024.104324)). Abstract read.
- Type: measured count. Confidence: high for the count. These are industrial robots, and only severe cases, so it gives no rate for us.
- Affects: the panel and reach line.

### What experienced teams say

**15. Operator errors led the list at a large robot contest.**
- Value: all six top teams had major operator errors that led to a fall, a reset, a long delay or a failed task.
- One team's bought humanoid ran only "hours or, at most, days" between failures. Overheated forearm motors were one cause.
- The authors want a big go button and a much larger stop button, with no typing.
- Source: [What Happened at the DARPA Robotics Challenge, and Why?](http://chenggang-liu.com/publications/jfr-what.pdf), sections on operators, hardware and heat. Text read.
- Type: teams' own reports. Confidence: high for the pattern, medium for us: remote operation under time pressure is not a bench.
- **Clash with our kit:** it asks for a typed sentence before each step. Typing is a good brake on *starting*. It must never be needed for *stopping*.
- Affects: BENCHDAY.

**16. One leg first, then the robot.**
- A student leg project says to prove one leg before building a robot, to test motors oneself and to make parts early. Its printed parts broke three times ([course page](https://cloud.wikis.utexas.edu/wiki/spaces/RMD/pages/1275560536)).
- Another found slipping belts, colliding bolts and slow messages on one leg, and fixed each before building the rest ([project page](https://www.rs-online.com/designspark/project-valor-phase-2)).
- The moteus maker met new faults when 12 drives first shared one bus ([2019-03-27](https://blog.mjbots.com/2019/03/27/first-time-powering-all-the-motors/)). The post does not name them and says they were solved easily.
- Type: user reports. Confidence: high that teams agree.
- Affects: RECOMMENDATION. It supports the present order: one joint, then two.

**17. Some later machines ran for weeks at light load.**
- An open finger robot ran 72 days until a printed shell broke, and 79 days until a belt broke ([2008.03596](https://arxiv.org/pdf/2008.03596), section 5.5). It moved in free air, and the authors say the result is not statistically significant. It limits angle and current in software below the user's program (section 4.6).
- A printed actuator ran 60 hours with growing play and no failure reported ([2504.17249](https://arxiv.org/html/2504.17249v1), section IV-C).
- Type: measured, few units, light loads. Confidence: medium for the runs.
- These runs show that long life is possible. They do **not** show why early machines fail.

## Advice we would not follow

A motor-control forum tells a user to hold a heavy lever and lift it so that the motor can find its angle ([thread, 2020](https://community.simplefoc.com/t/target-error-motor-overun/78)). That puts a hand on a powered joint. We would take the lever off and calibrate the bare motor.

## What would change our mind

- **Change the sensor mount before anything else** if card A shows more than 0.25° under the level load.
- **Drop step 9's angle check** if card A shows no measurable movement on three loadings. Keep the look at screws and plugs.
- **Make the warm check a fixed step** if card B shows more than 0.25° three times.
- **Rank batteries higher** if the 2024 lab fire turns out to have been a battery.
- **Reconsider a custom drive** if several teams traced early failures to a bought drive's design and could not fix them from outside. We found the opposite: mounts, heat paths and habits. One caution: much of our evidence comes from the drive's own maker.

## Experiment cards

**A. Does the sensor mount move under load?**
- Why: this is the cause given in finding 1.
- Method: gear and brake fitted, brake closed by its springs, **all supplies unplugged**. Fit a short lever and pull it towards the bench with a turnbuckle and a hanging scale, so nothing is raised and nothing can fall. Read the sensor board against the motor's shaft end with dial gauges, turning and sideways. Three loadings, both directions.
- Load by hand: 17.3 N·m at 0.4 m is 43 N, about 4.4 kg on the scale. At the motor that is 17.3 ÷ 15 = 1.15 N·m, well below the brake's 3.6.
- Expected by hand: at an assumed 30 mm radius, 0.25° is 0.13 mm and 1° is 0.52 mm. A sound mount should show far less than 0.13 mm.
- Changes our minds: more than 0.13 mm of turning, or any movement that stays after unloading. We have no limit yet for sideways movement; record it.
- Limit: a steady pull, not jumping or shaking. The real case took minutes of jumping.
- Load: hardware, unpowered. Priority: high.

**B. Does warmth alone move the sensor mount?**
- Why: finding 2.
- Method: heat the bare motor from a plain supply through its leads, as [motor-heat](../procedures/motor-heat.md) part A does, with all its limits. That procedure is not yet approved for use, so this card is a proposal only. No drive controls the current, so a wrong angle cannot cause a runaway. Write down the **body** temperature. Supply off and unplugged, then read the sensor board against the motor's fixed face with a dial gauge. Repeat cold.
- **Do not use the drive's `d dq` command for this.** MEASURE rule 8 forbids direct-current mode with a motor: the last current stays on if the computer hangs. And with a 10° electrical error, 20 A gives 20 × 0.083 × sin 10° = 0.29 N·m. The error travels with the rotor, so a free motor could keep speeding up. The test would run away just when it finds something.
- By hand: 14 to 18 °C of body rise at 14.4 W, and no visible movement.
- Changes our minds: more than 0.25° (0.17 mm at 40 mm radius) on three tries.
- Limit: the drive stays cool, so a drift inside the drive stays hidden. A magnet that slips on the shaft is not seen either.
- Load: hardware. Priority: medium.

**C. One hour of slow swings with the light arm, then an inspection.**
- Why: loosening (finding 9) takes time.
- Method: after BENCHDAY step 5, within 17° of hanging. Nobody within reach, one person watching at the switch. Compare angle, play, friction and torque per ampere before and after. Supply off, then look at screws and plugs.
- By hand: a stroke of 34° at 0.5 rad/s takes 1.2 s, so about 3,000 strokes an hour. Heating is about 2 °C (sum 4).
- Changes our minds: any screw moved, or any value outside its own earlier spread.
- Limit: this is neither warm nor heavily loaded. It cannot replace cards A and B.
- Load: hardware. Priority: medium.

**D. Is a "dead" moteus really dead?**
- Why: finding 8 and sum 7. Our supply-cutting board assumes it.
- Method, part 1: bare drive, no motor. Cut the bus, leave data, debug and stop wires connected. Measure bus and 3.3 V, and ask for a reply.
- Method, part 2: behind the panel, a second motor turns the uncoupled one at up to 1,220 rpm, with its drive's supply cut. Record the bus and whether the drive answers. No arm, no gear.
- By hand: part 1 should read near 0 V with no reply. Part 2 should reach about 12 V minus diode losses, so the board may start.
- Changes our minds: part 1, more than 0.5 V on the 3.3 V rail, or any reply. Part 2, any torque without an order.
- Load: hardware. Priority: medium. Part 2 needs its own safety review.

**E. Plant a slowly growing angle error in the virtual joint.**
- Why: our simulated slips are sudden. Finding 1 grew over minutes.
- Method: ramp the motor angle error from 0 to 90 electrical degrees over 60 s, while still, slow and fast. Note where each guard acts.
- By hand, from [failures, part 02](../failures/part-02.md): holding current doubles at 60° (28 A) and triples at 70° (41 A), yet in a **slow or still joint no guard acts until about 72°**. In motion, the winding check should wake above about 2 rad/s at 60°.
- Changes our minds: a guard acts well before 60° in the still joint, which would make the hand sum wrong. Or none acts before 90°, which would make things worse than we think.
- Load: light to heavy, by number of runs. Priority: **high, and no purchase is needed.**

## Sources, and what we could not read

- **Text read directly:** the 2017 student report, the Trento thesis appendix, the contest paper, the finger-robot paper, the workplace abstract, the moteus files named above, our own pages.
- **Read through a page tool, which can err:** the other linked pages. For the correction, findings 1, 2, 4, 10 (drop test), 13, 16 (maker's post) and 18 were opened again.
- **Search extract only:** Boing Boing (refused, error 403), the 2024 lab fire abstract (came back empty), and the two drill speeds, which are quoted from the maker's own pages.
- **Could not open:** the MIT small-cheetah actuator thesis (error 405), the open actuator project's "known issues" and testing pages (410), a Wrocław leg thesis (403), one larger student report (too big). They may hold more failures.
- **Searches tried without result:** student robot injuries by type, university robot-arm accident reports, injuries from open drives losing their angle, failure logs for several current open humanoids, and how often sensor magnets move when hot. A contest organiser's page describes a robot escaping through a barrier with [no injuries](https://www.firstinspires.org/community-blog/2016-rogue-robots).
- **Bias:** people publish funny or solved failures. Serious injuries may be kept quiet, so silence is not safety.

## Changed after review

The [review](learned-lessons-REVIEW.md) was checked at the sources. Its main objections hold.

| Was | Now | Settled by |
|---|---|---|
| A warm hour on the bare motor was the most important new step | An unpowered load check of the sensor mount is. Warmth is optional | The maker's post blames load on the bracket. The warm hour has no load |
| The warm hour used the drive's `d dq` current mode | Plain supply only | **Our own find:** MEASURE rule 8 already forbids that mode with a motor. The reviewer's runaway sum also holds |
| 37 °C of rise, place not named | Winding 37 °C, body 14 to 18 °C | motor-heat, "Expected readings" |
| The hour with the light arm repeated the warm test | It is long, not warm: about 2 °C | Sum 4 |
| A painted mark shows the angle | Dial gauge. 0.25° is 0.17 mm | Sum 2 |
| Finding 1 was "the one reported fault" of its kind | A slipping sleeve did much the same (finding 18). Neither report says the motor pushed the wrong way | ODrive thread, opened again |
| "People were hurt by batteries" | One injury with a named battery; the hospital case has no stated cause | Three articles opened again |
| A drill can pass 5,400 rpm | Two ordinary drills reach 1,900 and 2,100 rpm | Maker's figures |
| 99 V as the expected voltage | 99 V is a ceiling; our simulation gives 66 to 69 V | REGEN |
| Not mentioned | A falling arm may switch a dead drive on for about 0.17 s. We add that it should boot without pushing | hardware.md, firmware, RESETSTOP |
| Not mentioned | A debug cable can shift the sensor (finding 19) | Thesis p. 54, read |
| Three teams with loosening | Two with loosening, one with broken wires | The 2017 report as read by the reviewer |
| Failures come "after minutes, not seconds" | Both kinds happen | Findings 4 and 12 |
| A current check should see a slow angle error by 60° | By hand, nothing acts in a slow joint until about 72° | failures, part 02 |
| Early trouble is "mostly" a first-version matter | Withdrawn | Reviewer's reading of section 5.5 |
| Smaller gaps in findings 4, 6, 7, 8, 10, 12, 14 and 16 | Filled in | Sources as listed |

**Where we differ from the review:** its load test hangs weights on the joint. We pull with a turnbuckle instead, so that nothing can fall.

**Still open:** whether a moteus is fed through its data wires, the voltage at which an x1 really starts, how far a real mount bends, and the cause of the 2024 lab fire.
