# Safety rules, collector A: stops, brakes, contact force and people

*The checks and experiment cards on this page are ideas, not approved bench procedures. Do none with motor power until its procedure is approved.*

**Keep people out of reach while a joint has power. Everything else here is the second line of defence.** In the best US count, 78% of robot deaths were a robot hitting someone while moving under its own power. No stop board prevents that.

**Two rules give the best value for an hour of work.** Test each holding brake against 1.3 times its load, at least once per shift (rule 2). Make sure that clearing a fault never starts motion (rule 4).

**One number surprised us.** The official contact limits are not painless. They sit where about three in four volunteers already felt pain (rule 7).

*Written 2026-12-23. Reading and hand sums only. Nothing was built, run or measured. This is not a safety assessment, and meeting these rules does not make a machine safe.*

## Words used here

- **Holding brake:** a brake that keeps a stopped joint still. In ours, a spring closes it and a coil opens it.
- **Controlled stop:** the motor slows the joint, then power goes off. Standards call it stop category 1.
- **Clamping:** a body part is caught and cannot move away. **Impact:** it is hit and can move away.
- **Watchdog:** a timer that resets a computer unless the program keeps proving that it is alive.
- **Safety function:** one job that protects people, such as "close the brake when the drive hangs".

## The rules at a glance

| # | Rule | Strength |
|---|---|---|
| 1 | Nobody within reach of a powered joint. Extra distance = 1.6 m/s × total stopping time | Strong |
| 2 | Test each holding brake at 1.3 × load torque, at least every 8 hours or shift | Strong |
| 3 | Before working on a joint, prop or pin the arm. Power off and brake closed are not enough | Strong |
| 4 | Clearing a fault or releasing a stop button must never start motion | Strong |
| 5 | One fault must not remove the stop, and a test must find it before you need the stop | Strong |
| 6 | Slow with the motor first, then close the brake. Keep the hard stop for a drive that cannot obey | Strong for held loads, medium for walking robots |
| 7 | Clamping: stay below 60 N on the trunk and 50 N at the face, over at least 3 cm² of blunt surface | Medium |
| 8 | Leave 25 mm for a finger, 100 mm for a hand, 300 mm for a head, or close the gap. Plan how to free someone | Strong for the gaps, medium for the plan |
| 9 | Use a watchdog outside the computer it guards. Hardware makes the machine safe | Medium |
| 10 | The stop button is a backup. Put a button of 25 mm or more on the front, beside the other keys | Strong for "backup", medium for the size |

## 1. Keep everyone out of reach of a powered joint

**Rule.** Nobody stands within reach of a joint that has power. If a sensor or gate does the stopping, add a distance of 1.6 m/s × the total stopping time.

- **Why it works:** distance needs no electronics, so no fault can remove it.
- **Evidence, deaths:** 41 US robot deaths from 1992 to 2017. A robot moving under its own power struck the person in 78%, many during maintenance. 83% involved robots fixed in place. [NIOSH study, abstract](https://stacks.cdc.gov/view/cdc/230667). Counted from records; we read the abstract only.
- **Evidence, distance:** US press law uses a hand speed of 63 inches per second (1.6 m/s) times the stopping time. [29 CFR 1910.217(c)(3)(iii)(e)](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.217).
- **Hand sum:** sensing 100 ms (assumed) + brake 32 ms = 0.132 s. 1.6 m/s × 0.132 s = **0.21 m**, added to the arm's reach.
- **When it fails:** the formula is for a hand reaching towards a press. It leaves out a walking or falling robot, whose reach moves with it.
- **Check:** measure full reach with the power off, including the tool. Mark it on the floor. About 20 minutes.

## 2. Test each holding brake under load, once per shift

**Rule.** Push against the closed brake with 1.3 times the largest load torque. Do it automatically, at the latest after 8 hours or one shift. Repeat it after any brake repair.

- **Why it works:** wear or oil weakens a brake without any signal. The joint looks normal until the motor lets go.
- **Source:** German accident insurers, [FBHM-005, English](https://publikationen.dguv.de/widgets/pdf/download/article/4334), page 9, items 2.2, 2.3 and 2.5. Safety guidance, based on accident history and expert agreement.
- **Hand sum for our virtual joint:** 1.3 × 17.3 N·m = **22.5 N·m** at the joint. Divided by 15, that is 1.5 N·m at the motor, ignoring gear losses.
- **When it fails:** a passed holding test does not prove stopping distance. The same paper says so on page 3. Test the stopping distance separately if the brake must catch a moving joint.
- **Also weak when:** the test pulse is too short. Item 2.4 asks for enough time but gives no number.
- **Check:** support the arm so that it cannot fall, stand clear, push, and log the slip angle. Under an hour per joint once hardware exists.

## 3. Prop the arm before you work on it

**Rule.** Before touching a motor, gear or brake that carries weight, rest the arm on a stand or lock it with a pin. Then remove the power and check that it is gone.

- **Why it works:** gravity is stored energy. Switching off the supply does not remove it.
- **Source 1:** FBHM-005, page 8, asks for a support, the lowest position or a locking device, plus a locked main switch.
- **Source 2:** US law requires stored energy to be released or restrained, and says push buttons do not count as isolation. [29 CFR 1910.147(b), (d)(5), (d)(6)](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.147).
- **Source 3:** the UK regulator also says emergency stops are not a means of isolation. [HSE L22](https://www.hse.gov.uk/pubns/priced/l22.pdf), paragraph 195, page 50.
- **Working under a held arm:** if people must be beneath it, the insurers ask for two independent ways of holding (page 6, row A3).
- **When it fails:** a stand sized for the arm alone may not hold the arm plus a load. The insurers ask for twice the weight in the load path and safety devices (page 9, item 1.1).
- **Check:** for each joint, write down what holds it when the motor is unscrewed. If the answer is "the brake on that motor", you need a pin. About 30 minutes on paper.

## 4. Clearing a stop must not start motion

**Rule.** Resetting a fault, closing a gate or releasing a stop button only *allows* a start. A separate, deliberate start command must follow.

- **Why it works:** the person clearing the fault is often inside the danger zone.
- **Source:** [HSE L22](https://www.hse.gov.uk/pubns/priced/l22.pdf), paragraph 165, page 43. Regulator guidance.
- **Accident behind it:** a sensor signal restarted a robot while a worker was cleaning that sensor. [OSHA Technical Manual](https://www.osha.gov/otm/section-4-safety-hazards/chapter-4), section V.4, example 4.
- **When it fails:** a start button does not prove that nobody is inside. The person pressing it must see the whole area.
- **Exception:** some shared-space robots may resume by themselves after a monitored stop, once sensors confirm that the space is empty (same manual, section VI.6). We have no such sensors.
- **Check:** list every way to leave a stop: power returns, cable replugged, computer reboots, watchdog reset. Follow each through the code. None may reach "motor on" alone. Under an hour.

## 5. No single fault may remove the stop, and tests must find hidden faults

**Rule.** Break each part on paper, one at a time. The joint must still stop, and the fault must show before the next start. If one channel relies on testing, test it at least 100 times as often as you need it, or detect the fault faster than harm can happen.

- **Why it works:** a hidden first fault turns your two layers into one. You learn this only when the second fails.
- **Source 1:** US press law asks that a control failure does not prevent stopping, blocks the next stroke and can be found by a simple test. [29 CFR 1910.217(b)(13)](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.217).
- **Source 2:** the German insurers' institute explains the 100-to-1 ratio. It may fall to 25-to-1 with a 10% penalty on the calculated failure rate. [SISTEMA Cookbook 4](https://dguv.de/medien/ifa/en/pra/softwa/sistema/kochbuch/sistema_cookbook4_v2_en.pdf), chapter 4, from page 16.
- **When it fails:** two channels can die from one cause, such as a shared supply, connector or program. Check shared parts separately.
- **Known exception:** for brakes on vertical axes the insurers drop the 100-to-1 ratio and accept once per shift (rule 2).
- **Check:** make a table with one row per part: stuck on, stuck off, wire open, wire shorted. Columns: does it still stop, and who notices? About an hour per board.

## 6. Slow with the motor, then close the brake

**Rule.** For a normal or emergency stop, let the drive slow the joint first. Then close the brake and remove power. If the drive does not slow down in time, close the brake and cut power at once.

- **Why it works:** holding brakes wear when they stop motion. The motor does not.
- **Source:** [FBHM-005](https://publikationen.dguv.de/widgets/pdf/download/article/4334), page 3 and page 9, item 1.6. It adds the condition that the risk assessment allows it. HSE also wants stops kept under control so that they add no new danger ([L22](https://www.hse.gov.uk/pubns/priced/l22.pdf), paragraph 176, page 46).
- **When it fails:** a frozen or faulty drive cannot perform a controlled stop. An independent timer must then force the hard stop.
- **Walking robots:** these sources cover machines that stand still by themselves. Our own simulation, in [ROBOTSTOP](../../topics/ROBOTSTOP.md), found that braking every joint while stepping made 45 of 76 robots fall.
- **Check:** compare the motor's slowing time with the forced-stop timer. The timer must be longer than a healthy stop and shorter than the time to harm.

## 7. Limit both force and pressure

**Rule.** For a first design, keep clamping force below 60 N wherever the trunk can be caught, and below 50 N where the face can. Spread it over at least 3 cm² of blunt surface. Look up the exact body part before relying on it.

- **Why it works:** force harms deep tissue and pressure harms skin. A small edge can break the pressure limit at a harmless-looking force.
- **Source:** volunteer tests paid for by the German insurers, [Fraunhofer IFF report FP-0430](https://www.dguv.de/projektdatenbank/0430/ab_18.12.2019_fp430_englisch.pdf), tables 21 and 22, pages 47 and 48. Measured.

| Body part (table 22) | Clamping force | Clamping pressure | Impact force |
|---|---:|---:|---:|
| Jaw muscle | 50 N | 30 N/cm² | 70 N |
| Forehead | 100 N | 110 N/cm² | 130 N |
| Belly | 60 N | 40 N/cm² | 80 N |
| Chest muscle | 60 N | 60 N/cm² | 120 N |
| Back of the weaker hand | 140 N | 180 N/cm² | 250 N |
| Palm of the stronger hand | 190 N | 70 N/cm² | 480 N |

**Why 60 N:** it is the lowest trunk value in the table (belly and chest muscle). Hands tolerate more force, so a gap that only a hand can enter may use the hand rows.

- **Not painless:** each limit is the third quartile of the pain thresholds (page 46). By definition, about 75% of the volunteers felt pain at or below it.
- **Hand sum, area:** palm 190 N / 70 N/cm² = 2.7 cm², the largest ratio in table 22. Hence 3 cm², if the pressure is even.
- **Hand sum, torque:** 60 N at 0.4 m is **24 N·m** beyond the torque that carries the load. At 0.1 m from the axis, the same torque presses with 240 N.
- **Hand sum, speed:** force ≈ speed × √(stiffness × mass). An older insurer guide gives a hand stiffness of 75 N/mm ([BG/BGIA U 001/2009e](https://publikationen.dguv.de/widgets/pdf/download/article/4387), table 2, page 15). Our load equals 17.3 N·m / (9.81 m/s² × 0.4 m) = 4.4 kg at the hand. At 0.25 m/s: 0.25 × √(75,000 N/m × 4.4 kg) = **144 N**. The rotor's inertia, seen through the gear, would add to this. We left it out.
- **So 250 mm/s is not automatically gentle.** That common teaching speed gives people time to react. It does not limit force.
- **When it fails:** the volunteers were few, 10 to 40 per group. The limits do not cover eyes, throat, children or sharp tools.
- **Sources disagree:** the 2019 authors reject the older pressure values and recommend table 22. We did not open the 2025 edition of the robot standard.
- **Check:** divide the spare joint torque by the distance to each pinch point. About 30 minutes on paper. A real check needs a force gauge with the right spring, never a person.

## 8. Remove pinch gaps, and plan how to free someone

**Rule.** At every joint angle, leave at least 25 mm where a finger can enter, 100 mm for a hand, 120 mm for an arm, 300 mm for a head and 500 mm for a body. Otherwise cover the gap. For each gap that remains, write down how to open it without the computer.

- **Why it works:** a body part cannot be crushed in a gap that never becomes smaller than the part.
- **Source for the gaps:** ISO 13854:1996, table 1, page 3, in the [public sample](https://cdn.standards.iteh.ai/samples/22598/44d1054ccf4f41e1adefb8020dbaaa13/ISO-13854-1996.pdf). A 2017 edition replaces it; we did not compare the tables ourselves.
- **Why the plan matters:** in one US death the robot stalled but kept pressing on the man. Freeing him took about 30 minutes and a second hand control. [Etherton and Collins 1990](https://stacks.cdc.gov/view/cdc/205908/cdc_205908_DS1.pdf), pages 15 and 16.
- **The pinch point was a safety device.** He was caught between the back of the robot and a steel safety pole.
- **When it fails:** the gaps cover crushing only, not impact, shearing or being drawn in. Use the largest body part that can enter. Children need their own check.
- **A closed brake can keep someone trapped.** Opening it may drop the arm. The plan must support the arm first.
- **Check:** move each joint through its range in CAD, or by hand with the power off. Use a 25 mm rod as a finger gauge. Under an hour per limb.

## 9. Put the watchdog outside the computer it guards

**Rule.** Use a separate watchdog with its own clock. When it expires, hardware makes the machine safe *and* resets the computer. Feed it only after every important task has reported in.

- **Why it works:** a crashed program cannot be trusted to shut itself down.
- **Accident behind it:** the Clementine spacecraft's software froze in 1994 with thrusters firing. A thruster timeout existed, but it was in the same software. Hardware reset stopped the thrusters, after nearly all the fuel was gone.
- **Source 1:** Ganssle, *Building a Great Watchdog*, 2004, pages 2, 9, 11 and 12 ([mirror copy](https://madness.tmok.com/~sukovic/old_site/repair/www.ganssle.com/watchdogs.pdf); the author's own page did not load). Expert advice and a second-hand accident account.
- **Source 2:** [a firmware guide](https://interrupt.nordicsemi.com/blog/firmware-watchdog-best-practices) shows a hung task going unnoticed because another task kept feeding the timer (section "Adding a 'Task' Watchdog").
- **When it fails:** a watchdog sees a *stopped* program. It does not see a program that runs well and commands the wrong angle. That needs a second sensor.
- **Never feed it from a timer interrupt alone.** Interrupts can keep running after the main program has died.
- **Check:** on an unpowered-motor bench, make each task hang in turn. Measure the time until the motor-enable line goes off. Under an hour for a few tasks.

## 10. Treat the stop button as a backup, and make it easy to hit

**Rule.** Never count the stop button as the protection. Fit one at every control position. On a hand control, put it on the front face with the other keys, at least 25 mm across.

- **Why it works:** a person must first notice, decide and move. That often takes longer than the accident.
- **Source for "backup":** [HSE L22](https://www.hse.gov.uk/pubns/priced/l22.pdf), paragraph 175, page 45: it "should not be considered as a substitute for safeguarding".
- **Source for size and place:** a NIOSH test with 12 men and a real robot making sudden wrong moves. [Collins 1989](https://stacks.cdc.gov/view/cdc/204720/cdc_204720_DS1.pdf), table 1, page 953. Measured.
- **Values:** mean hand travel time was 0.110 to 0.121 s for a 1-inch button on the front. A half-inch button on the side or top took up to 0.169 s.
- **What the times leave out:** noticing the fault, and the machine's own stopping time. The subjects were young, watching and expecting a fault. Real times will be longer.
- **Hand sum:** a robot hand moving at 1 m/s travels 0.11 m during the best button time alone.
- **When it fails:** the size effect is small, about 7%. Position matters more. Only two sizes were tested, so 25 mm is not a proven best size.
- **Check:** press the button from each working position, without looking. Then confirm that it works with the main computer unplugged. About 15 minutes.

## Rules we rejected

| Rejected rule | Why |
|---|---|
| "Below 250 mm/s contact is safe" | The speed is real [OSHA guidance](https://www.osha.gov/otm/section-4-safety-hazards/chapter-4) for teaching (section VI.4). It is not a force limit. Our sum in rule 7 gives 144 N at that speed |
| "Below 150 N contact is safe" | One number hides a wide range: 50 N at the jaw, 190 N at the palm. It also ignores pressure |
| "Cut all power, that is always safest" | True for a drill. A held arm falls if its brake is weak, and a walking robot may fall too |
| "Two brakes, so no test needed" | A hidden dead brake leaves one. The insurers still ask that each is tested alone (FBHM-005, page 9, item 2.3) |
| "44% of control failures come from the specification" | Probably true and useful, but we could not open the HSE original (HSG238). A [trade article](https://www.fmlink.com/?p=18122) gives 34 incidents. The sample is small and old |
| "Guards are bypassed on a quarter of machines" | The insurers call it an [expert estimate](https://dguv.de/ifa/stopp-manipulation/index-2.jsp), not a count. The lesson is still good: a guard that gets in the way will be removed |
| "Use a three-position hold-to-run switch" | Good practice: motion stops on release and on a hard squeeze ([OSHA manual](https://www.osha.gov/otm/section-4-safety-hazards/chapter-4), section VIII.1). Left out because rule 1 keeps people out of reach. **Add it before anyone teaches the robot by hand** |
| "Discharge capacitors to 60 V within 5 seconds" | We found only second-hand versions of this. Our 37.8 V pack is already below 60 V. The likelier dangers are sparks, burns and brief motion, which this rule does not address |

## What we could not find or open

- **Accidents with home-built or open-source robots.** Our searches covered regulators, insurers and US accident records, and showed industrial cases only. We did not search for home-built robots by name, so this is not proof that nothing exists.
- **Reaction time of someone surprised by a robot.** Two searches found none. The NIOSH test timed only the hand movement.
- **Not opened:** HSE report RR906 on collision limits (page missing), HSG238 (timed out), and the insurers' large report 2/2017 on machine controls (too big for our reader).
- **Purchased standards not read:** ISO 10218, ISO 13849-1, ISO 13850 and IEC 60204-1. We cite only public documents that describe them.

## Project pages these rules touch

- **Rules 2, 5, 9:** [STOPBOARD](../../topics/STOPBOARD.md). Compare its start test with 1.3 × load, once per shift.
- **Rule 6:** [ROBOTSTOP](../../topics/ROBOTSTOP.md).
- **Rules 7 and 8:** [VIRTUALJOINT](../../topics/VIRTUALJOINT.md). It could report the clamping force at the hand as well as the distance moved.

## Experiment card: how hard does a stopping joint press?

- **Question:** what force does the hand apply to a fixed object before, during and after a stop?
- **Why it matters:** our pages score stops mostly by distance. People are hurt by force and pressure.
- **Method:** add a spring of 75 N/mm at the hand in the existing joint model. Touch it at 0.1 and 0.25 m/s, with a healthy drive and with a frozen one.
- **Expected by hand:** about 144 N at 0.25 m/s and 57 N at 0.1 m/s (144 × 0.1 / 0.25), without rotor inertia. A frozen drive that keeps pushing adds its torque divided by 0.4 m.
- **Would change our minds:** more than 140 N at 0.1 m/s. Then slow motion alone does not protect a clamped hand.
- **Load:** light. **Priority:** medium.
