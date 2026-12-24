# Review: the stories are real, but the "warm hour" would not catch the failure it is built on

Written 2026-12-23, by an attacker. Reviews [learned-lessons.md](learned-lessons.md). Reading and hand sums only: nothing was run or measured. Project figures are simulation or estimates.

## Verdict

**Keep the collection of cases. Do not adopt "step 5, most important" as written.**

1. **The warm hour misses its own target.** Finding 1 was a bracket bending under *load*. Step 5 uses a bare motor with no load. Step 9 has a load, but it stays almost cold and light (sums A and B).
2. **"People were hurt by batteries" is not supported.** None of its three battery cases shows an injury with a battery as the stated cause.
3. **"A drill can pass 5,400 rpm" is wrong for ordinary drills.** Makers list about 1,900 to 2,100 rpm.
4. **The 99 V sum is a ceiling, not a forecast.** It leaves out the drive's own fault. Our simulation of one joint gives 66 to 69 V. The clamp is still needed.
5. **A missed danger:** the page's own 12 V is enough to switch a "dead" drive back on.
6. **Finding 1 is not "the one reported fault" of its kind.** An ODrive user reported the same effect from a slipping sleeve.

The page's main conclusion stands: nothing here argues for a custom drive.

## Hand sums, redone

| Page's sum | Verdict |
|---|---|
| 1. Bracket angle against push | Right: cos 10°, 20°, 60° = 0.985, 0.940, 0.500 |
| 2. Three divided by time | Right, if the failure rate is constant. Wear and loosening are not constant |
| 3. Falling arm | Right: 3.4 / 0.4 × 15 = 128 rad/s = 1,220 rpm = 12.2 V. From the top, 17.3 × 2 = 34.6 J gives 21 V. **The drill sentence is wrong** |
| 4. 99 V | Arithmetic right, √(576 + 9,167) = 98.7. **Use is misleading,** sum D |
| 5. 37 °C of rise | Right for the *worst winding* only. It is the wrong place, sum A |
| Card B, 3,000 strokes an hour | Right: 0.593 rad / 0.5 = 1.19 s |

**A. What does the sensor mount feel in the warm hour?**
- Heat is 1.5 × 20² × 0.024 Ω = 14.4 W.
- The page multiplies by 2.55 K/W, which is winding to air at the hottest winding ([motor-heat](../procedures/motor-heat.md), lines 279–280).
- From motor body to air that page uses 0.97 to 1.27 K/W. So the body, where a sensor mount sits, rises only **14 to 18 °C**.
- The time constant there is about 1,214 s. One hour reaches 1 − e^(−2.97) = 95 % of that.
- The page's rule "drop the test if a motor heated by at least 30 °C stays put" does not say which place must reach 30 °C. At 20 A the body never does.

**B. Is step 9 warm or loaded?**
- At 17° the full arm needs 17.3 × sin 17° = 5.1 N·m. That is 29 % of the level load, and a light arm needs less.
- Adding friction of about 1.2 N·m: 6.3 / 15 / 0.083 = 5 A.
- Heat is 1.5 × 5² × 0.024 = 0.9 W, so about **2 °C** in the hottest winding. The hour is long, not warm.

**C. Can a painted mark show 0.25°?**
- At an assumed 40 mm radius, 0.25° is 40 × 0.00436 = **0.17 mm**. 1° is 0.7 mm.
- A brush line is wider than that. The pass limit cannot be read this way.

**D. How high does the voltage really go?**
- The x1 ships with a 56 V fault limit and starts burning energy in the motor 3 V below it (`vendor/moteus/fw/bldc_servo_structs.h`, `max_voltage` and `flux_brake_margin_voltage`).
- [REGEN](../../topics/REGEN.md) simulates one x1 joint with the battery gone: **66 to 69 V**, or 89 to 110 V if the diode on the board is ignored. That run used 470 µF, not 2.4 mF.
- Both exceed the 54 V limit, so "clamp before motion" survives.
- In fairness, the maker itself warns that voltage can rise "without bound" (`docs/guides/electrical-setup.md`, line 86).

**E. What if the angle is wrong during the warm hour?**
- With a 10° electrical error, 20 A gives 20 × 0.083 × sin 10° = 0.29 N·m of push.
- With an assumed 6 × 10⁻⁴ kg·m², that is about 480 rad/s². The error turns with the rotor, so the push does not stop.
- A bare motor could then run towards 24 V × 100 = 2,400 rpm. Cogging may hold it at small errors; unknown.
- **So the test turns into a runaway exactly when it finds something.** The page says only that this current "does push".

## Verdict per finding

"Opened" means I read the source text. "Page tool" means a tool read the page for me and can err.

| # | Verdict | My evidence |
|---:|---|---|
| 1. Bent bracket | **Upheld, wrongly used** | Page tool. The author blamed the hanging leg and the torque of the rail fixture, not warmth. He did not measure the bend |
| 2. Hot drives drift | **Upheld, thin** | Page tool. Three sentences, no numbers, no cause. This is the only support for a *warm* test |
| 3. Hot drive felled a robot | **Upheld** | Page tool. "An hour or so", then all power cut, then a leg snapped |
| 4. Forgotten zero | **Upheld** | Page tool. Cause and "first day" in the builder's words. He says he *will have to* add the sensor back, not that he did |
| 5. Wheels killed electronics | **Upheld** | Page tool. Two motor drivers and one battery board, with no supply connected |
| 6. Mains supply | **Upheld, softer** | Opened, p. 54. The text says "sometimes". It names no event |
| 7. Fuse did not blow | **Upheld** | Page tool. No current was recorded. Encoder wires also came out, which the page omits |
| 8. Power through CAN | **Upheld for that board** | Opened, pp. 54–55. The text says "at least partially". The board was a redesign of an existing open one, not wholly the author's |
| 9. Loose screws | **Upheld, count too high** | Two teams report *loosening*. The 2017 team (opened) reports terminals *breaking* wires. That is a different fault |
| 10. Thin margins | **Upheld** | Opened, section 8.1: "two or three times". Drop test: gearboxes failed only in two of five landing directions. The number of drops is not given |
| 11. Cut finger | **Still only a search extract** | Refused for me too, error 403. The extract says he "grazed" a finger and drew blood |
| 12. Two runaways | **Upheld** | Page tool, both. The second owner had just moved wires and also suspected interference |
| 13. Batteries | **Events upheld, headline refuted** | See below |
| 14. Workplace count | **Upheld, half told** | Search extract of the abstract. Also 23 accidents and 27 injuries with *mobile* robots, mainly legs and feet. That matters for a walking robot |
| 15. Operator errors | **Upheld** | Opened. All six top teams; "no typing"; large stop button |
| 16. One leg first | **Upheld, one gap** | Page tool. The maker's faults with 12 drives were "resolved pretty easily", which the page leaves out |
| 17. Mature machines last | **Upheld, overread** | Opened, section 5.5. One finger moving in free air. The authors say the result is not statistically significant. It cannot show that early trouble is "mostly" a first-version matter |

## Points that need changing

**Batteries (finding 13 and answer 5).**
- 2024 lab fire: students went to hospital, but no cause is given. Search extract only; the page came back empty for me too.
- 2017 store room: the paper says [no one was injured](https://harkeraquila.com/37986/news/robotics-room-fire/). The page does not mention this.
- 2022 hotel room: the [article](https://www.wuft.org/education/2022-05-03/uf-electrical-engineering-organization-survives-battery-explosion-wins-first-place-for-ethics-and-community-service) reports no injury.
- **Say instead:** "Charging batteries burned twice or were suspected; one lab fire with unknown cause hurt students."
- One case the page missed does show harm: a battery from a student project burned in a New York school on 2024-12-06 and [a firefighter was injured](https://www.aol.com/nyc-high-school-fire-sparked-144033201.html) (page tool). The article does not say it was a robot, or charging.
- "Never charge unattended" stays right without any injury.

**"Minutes, not seconds" (answer 1).** It rests on two cases from one author. Findings 4 and 12 went wrong within a move. Both kinds happen.

**"The one reported fault".** An [ODrive user, 2022-02-06](https://discourse.odriverobotics.com/t/motor-randomly-stops-producing-torque-until-encoder-offset-calibration/8642), lost most torque suddenly because a sleeve slipped on the motor shaft. A new calibration hid it; glue was the repair. This is better evidence for checking the *fastening* than for checking warmth. Type: user report, page tool. Confidence: medium.

**The drill (sum 3).** Two makers list top speeds of [0–1,900](https://makitatools.com/products/details/XFD17S1) and [0–2,100 rpm](https://www.makita.co.nz/products/model/DDF486). At 100 rpm per volt that is about 20 V. The fastest found in search extracts was 4,200 rpm, or 42 V. A high-speed rotary tool might pass 5,400; I did not check one.

## What the page missed

**1. A falling arm can wake a drive that is switched off.**
- The arm makes about 12 V by the page's own sum. The x1 runs from 10 V (`hardware.md` line 20). Its firmware reports low voltage only below 4 V (`bldc_servo_control.h`, near line 1790).
- Charging 2.4 mF to 12 V takes 0.17 J, against 11 J in the swing.
- So the board may start in mid-fall, with no torque ordered. Type: estimate. Confidence: medium; diode drops and start-up time are not included.
- Affects: STOPBOARD, ROBOTSTOP, and card C. Card C should add a run in which a second motor, behind the panel, turns the uncoupled one while the bus is recorded.

**2. The Trento thesis supports finding 1, and the page overlooked it.** Page 54 warns that moving the debug cable can shift the board that carries the angle sensor, and then calibration must be repeated. Rule: tie the cables down, and never plug a debug lead without checking the angle afterwards. Opened; user report; confidence medium.

## Better experiments

**A. Does the sensor mount move under load? Do this first.**
- Why: this is the real cause given in finding 1.
- Method: no power at all. Hang known weights on the assembled, clamped joint. Read the movement of the sensor board against the shaft end with a dial gauge.
- By hand: 1° of board rotation at an assumed 30 mm screw radius is 0.52 mm. A sound mount should show far less.
- Changes our minds: more than 0.13 mm (0.25°).
- Load: hardware, unpowered. Priority: high.

**B. Does warmth alone move the angle?**
- Method: heat the bare motor from a plain supply through its leads, as [motor-heat](../procedures/motor-heat.md) does. That procedure is not yet approved for use. No drive controls it, so an angle error cannot cause a runaway. Hold the *body* at a stated temperature. Then read the angle against a pin or a gauge, not a paint line.
- By hand: about 14 to 18 °C of body rise at 14.4 W.
- Changes our minds: more than 0.25° that repeats three times.
- Limit: the drive itself stays cool, so finding 2 is only partly tested.
- Load: hardware. Priority: medium.

**Card D of the page (slow angle error in the virtual joint) is its best card.** It needs no purchase. [Failures, part 02](../failures/part-02.md) already predicts by hand that errors up to about 70° stay hidden in a slow joint. So "a current check should see it by 60°" is doubtful, and worth running.

## What I could not check

- The Boing Boing page (403) and the 2024 fire abstract (empty).
- Whether a moteus is partly powered through CAN. I did not search for it. Card C of the page would show it.
- How often sensor magnets or mounts move when hot. Two searches gave no rate.
- Whether "new" steps are new everywhere. I searched BENCHDAY, FIRSTJOINT, [MEASURE](../../MEASURE.md), the procedures and the angle folder. I found no check of the motor angle cold and then warm.
