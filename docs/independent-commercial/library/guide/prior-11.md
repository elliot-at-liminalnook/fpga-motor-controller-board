# Prior art 11: do our moves need a ninth battery cell?

**Partly known. Shrink the experiment.** Eight cells cover slow walking, stairs and crouching at the knee. The evidence for that is hand sums, human data and one slow robot. A mild catching step passes on eight only if the pack does not sag much. A hard one, about 14 rad/s, is out of reach on eight near empty. Nine just reach it, but not if speed is also raised 13% for our shorter leg.

**The string count matters more than the ninth cell.** Eight cells in four strings give only about 1.9 kW near empty before a cell falls to its 2.5 V limit. Our hardest stored motion already draws about 1.9 kW.

*2026-12-23. Reading and hand arithmetic only. Project numbers are simulation or estimates. Nothing was built or measured. Challenged and corrected the same day; see the end.*

## The question, from the queue

> **11. Do our moves need a ninth battery cell?**
> Decides: 8 or 9 cells, and with them the clamp and the voltage limits.
> Method: log torque and speed together in every simulated move, rotor included. Save battery current every 1 ms in the same runs.
> By hand: crouches near 4 rad/s and under 2 kW from the battery. Fast steps are unknown.
> Changes our mind: a needed move passes 10 rad/s near 35 N·m: take nine. Over 4 kW: a larger pack.

**Words.** *Back-EMF:* the voltage a turning motor makes against its supply. *Sag:* the voltage a battery loses under load. *Field weakening:* extra current that lets a motor turn faster than its supply voltage normally allows. *String:* one row of cells in series; a pack has several in parallel. *Bad day:* weak motor, hot winding, double gear friction.

## Is the answer already known?

| Part of the question | Status | Answer |
|---|---|---|
| How to decide it | **Known** | Voltage needed = resistance drop + back-EMF. Test every torque and speed pair against it |
| Slow walking, stairs, crouch | **Known well enough** | Knee at 2 to 7 rad/s. Eight cells pass |
| Mild catching step | Partly | 9.6 to 10.9 rad/s at about 24 N·m. Eight pass at 5% sag. At 15% sag the upper figure fails |
| Hard catching step | Partly | About 14 rad/s, almost no torque. Eight cannot reach it near empty. Nine can, but the drive resists above 13.2 |
| Our own fast steps | **Not known** | We have not designed any |
| Battery power in our moves | Partly | Highest stored motion: 56 A at mid charge, about 1.9 kW |

## Findings

**1. A real humanoid turns its knee at about 2 to 3 rad/s in slow walking.**
- Value: 0.3 m/s ordered, robot 30 kg, knee torque up to roughly 50 N·m. Read by eye, so ± 0.5 rad/s.
- Source: Duke Humanoid, [arXiv 2409.19795](https://arxiv.org/pdf/2409.19795), Figs. 4 and 5 (PDF p. 5) and Fig. 9 (p. 7).
- Type: speed measured on hardware. How torque was obtained is not stated where it is plotted.
- Confidence: medium. One robot, slow, on a tether, with torque and speed in separate graphs.
- Affects: `library/legloads/choice.md`, `library/debates/battery-FINAL.md`.

**2. Our own stepping plan asks for only 1.4 to 2.1 rad/s at the knee.**
- Rule used: **knee speed = hip-to-ankle speed ÷ (link length × sin(half the knee bend))**, for two equal links.
- Plan: foot lifted 40 mm in 0.4 × 0.959 = 0.384 s, links 0.35 m, hip 0.66 m above the ankle (`studies/stepping/__init__.py`, `STEPS` and `_plan`).
- Peak lift speed: 1.875 × 0.040 / 0.384 = 0.195 m/s. The 1.875 comes from the plan's smooth curve.
- Half bend at mid-lift, foot 20 mm up: cos = 0.64 / 0.70, so 23.9° and sin = 0.405.
- Knee: 0.195 / (0.35 × 0.405) = 1.4 rad/s. Adding at most 0.10 m/s for the forward swing gives 2.1.
- **It is sensitive to style.** With the hip 30 mm higher the half bend is 16.8° and the knee needs 1.9. Lifting in 0.16 s as well makes it 4.6. Eight cells still pass.
- Type: code reading and estimate. Confidence: high for the plan, medium for the robot, which adds corrections and gear play.
- Affects: `topics/STEPPING.md`.

**3. Everyday human knee speeds, scaled to us, also fit eight cells.**
- Value: 5.7 to 7.2 rad/s for walking and stairs. At least 53% speed to spare on a bad day, or about 35% if speed is also raised 13% for our shorter leg.
- Source: our earlier reading of Grimmer 2020 in [leg loads](../legloads/choice.md), finding 1a. That paper was not reopened here.
- Type: measured on people, scaled by us. Confidence: medium.

**4. A real robot has failed to lift its foot because its supply voltage was too low.** This is the best evidence against a thin voltage margin.
- Value: COMAN, about 30 kg and 0.9 m tall, was run at a reduced 15 V. That capped its joints at about 2.43 rad/s in theory. At 2.5 steps a second the knee could not fully make a 2 to 3 cm lift.
- The authors warn that a foot not lifted in time may lead to a fall. They changed the gait, lifting partly with the hip.
- Source: Faraji and others, [arXiv 1801.02151](https://arxiv.org/pdf/1801.02151), PDF p. 9 and Fig. 6.
- Type: hardware experiment; the cap is the authors' calculation. Confidence: high that it happens.
- **Our case differs:** our cap near empty is about 11.7 rad/s, nearly five times theirs. So it does not argue for nine by itself.
- Affects: `library/debates/battery-FINAL.md`.

**5. The drive trims speed orders before the voltage runs out, but this is a brake, not a wall.**
- In position mode moteus cuts the ordered speed to `motor_max_velocity`. With field weakening off, that is 0.5 × duty limit × supply ÷ (volts per turn/s). It leaves out a factor of 1.155 that the voltage limit itself includes.
- Source: `vendor/moteus/fw/bldc_servo_control.h` lines 422-448, 658-676; `bldc_servo_position.h` lines 665-667 and 712-717, pin `dfd74db6`. The maker says such trimming raises no fault (`docs/troubleshooting/limited-torque.md`).
- Volts per turn/s: 0.57735 × 60 / 100 KV = 0.346.
- Duty limit: 1 − 4 × 1.5 µs × 20 kHz = 0.88. The 1.5 µs is the drive's current-sensing time at its delivered gain of 20 (`drv8323.h`, `CsaSettlingTime`).

| Nearly empty, 5% sag, 15:1 | 8 cells, 22.04 V | 9 cells, 24.80 V |
|---|---:|---:|
| Speed-order cap: 0.44 × V / 0.346 / 15 | **11.7 rad/s** | **13.2 rad/s** |
| Voltage limit, no joint torque, bad day | 13.3 | 14.9 |
| Voltage limit at 60 A, bad day | 10.3 | 12.0 |

- **What the cap costs at 14 rad/s depends on how the computer sends the path.**
  - *Drive's own path limits switched off:* the position target still follows the computer. Only the speed target is trimmed, so the damping term pulls back. The extra steady lag is (kd / kp) × (speed − cap). Our package has kd / kp = 0.4787 / 12.823 = 0.037 s. That gives 0.037 × 2.3 = 0.085 rad, or 5°, on eight cells, and 0.03 rad, under 2°, on nine.
  - *Limits left on, as delivered:* the position target itself falls behind. In 60 ms that is about 2.3 × 0.06 = 0.14 rad, or 8°, on eight.
- These lags ignore the voltage limit, which stops eight cells at 13.3 anyway.
- Under heavy load the voltage limit is lower than the cap, so the cap does not matter there.
- Type: code reading and estimate. Confidence: high for the cap, medium for the lag.
- Affects: `library/legloads/choice.md` findings 1a and 1b, `topics/PACKAGE.md`.

**6. Field weakening, as delivered, does not replace the ninth cell.**
- The firmware starts it 15% early and allows half the current limit (`bldc_servo_structs.h`, `FieldWeakeningConfig`).
- By hand, eight cells, no torque current: the cap becomes 11.7 × 0.85 / (1 − 30/278) = **11.2 rad/s, lower than with it off**. The 278 A is magnet strength ÷ inductance: 0.00276 Wb / 9.9 µH.
- With no early start and the full 60 A allowed: 11.7 / (1 − 60/278) = 14.9 rad/s. That would cover the hard catching step on paper, with extra heat.
- Our [package page](../../topics/PACKAGE.md) says to leave it off with our present current check. That must be solved first.
- Type: code reading and estimate. Confidence: medium. It assumes the listed inductance is per phase and does not fall with current. The maker asks for a longer calibration because it can ([guide](https://github.com/mjbots/moteus/blob/main/docs/guides/field-weakening.md)).

**7. Sag can cost as much as the ninth cell gives, and a small pack runs out of power first.**
- Formula: V = ½ (V₀ + √(V₀² − 4·P·R)). Source: MIT Humanoid, [arXiv 2104.09025](https://arxiv.org/pdf/2104.09025v1), eq. 5, PDF p. 3. The authors had seen simulation and hardware differ because of the battery.
- Our earlier sums assume 5% sag. At 2.9 V a cell at rest, by hand:

| Pack | Resistance | Voltage at 2 kW | Sag | Power when a cell reaches 2.5 V |
|---|---:|---:|---:|---:|
| 8 cells, 4 strings | 34 mΩ | 19.8 V | **15%** | **1.9 kW** |
| 8 cells, 8 strings | 17 mΩ | 21.6 V | 7% | 3.8 kW |
| 9 cells, 4 strings | 38 mΩ | 22.8 V | **13%** | **2.1 kW** |

- Sag example: √(23.2² − 4 × 2,000 × 0.034) = √266 = 16.3. Half of 23.2 + 16.3 is 19.8 V.
- Power example: (23.2 − 20.0) / 0.034 = 94 A, and 94 × 20.0 = 1.9 kW.
- The formula's own peak, V₀² / 4R = 4.0 kW, is **not usable**. It halves the voltage, to 1.45 V a cell. A common cell, the Molicel P42A, lists 2.5 V as its discharge voltage and 16 mΩ (maker's product data sheet, model INR-21700-P42A, p. 1; stored copy `docs/datasheets/library/molicel_inr21700-p42a.pdf`). A brief dip may do no harm, but a battery protection board may switch off.
- At 19.8 V the speed-order cap falls to 10.5 rad/s. The voltage limit at 24 N·m on a bad day falls to about 10.6. So a mild catching step scaled for our leg, 10.9 rad/s, fails on eight cells in four strings.
- **Calling the pack empty at 3.1 V at rest helps more than a ninth cell.** Eight cells in four strings then give (24.8 − 20.0) / 0.034 × 20.0 = 2.8 kW. The cost is some unused charge.
- So the queue's 4 kW mark calls for **more strings, not a ninth cell**. One more cell adds about 12% power. Doubling the strings adds 100%.
- Type: published formula with our estimated resistance (38 mΩ, scaled by cell count). Confidence: medium. No cell has been chosen.
- Affects: `library/followup/battery-current-COUNT.md`, `library/battery/REPORT.md`.

**8. Others put the voltage limit inside the simulator instead of checking it afterwards.**
- KAIST Hound, a 45 kg quadruped with 20 cells in series, kept simulated torque inside the motor's voltage limit. With the limit in training it ran at 6.5 m/s. Without it, 4.5, and it fell at 5.
- Commands stayed inside the limit below 3 m/s, so slow gaits did not feel it. That speed is for their robot, not ours.
- Source: [arXiv 2312.17507](https://arxiv.org/pdf/2312.17507), Section III, PDF pp. 5 and 6. Type: measured speeds; the 3 m/s remark is simulation. Confidence: high for the method.
- The MIT paper does the same for a humanoid, in simulation only.

**9. Comparable robots have more knee speed than ours, but that shows choice, not need.**

| Robot | Mass | Listed knee speed | Source |
|---|---:|---:|---|
| Duke Humanoid | 30 kg | 20 rad/s | [arXiv 2409.19795](https://arxiv.org/pdf/2409.19795), Section III-A |
| ARTEMIS | 37 kg | 23 rad/s | [paper](https://artemis.romela.org/static/pdfs/artemis_final.pdf), Table I |
| MIT Humanoid | 21 kg | 22.5 rad/s at 60 V | [arXiv 2104.09025](https://arxiv.org/pdf/2104.09025v1), actuator table |
| Ours, 8 or 9 cells, near empty | 43.5 kg | 13.3 or 14.9 | estimate above |

- Listed top speeds are for a fresh supply and no load, so the gap is partly unfair to us.
- ARTEMIS walks at 2.1 m/s and also runs. MIT planned flips.
- A ninth cell closes little of this gap. A lower gear ratio or a faster motor would close more, and cost torque.
- Type: makers' figures. Confidence: high for the figures, low as a requirement.

**Not found:** torque and speed logged together at the knee of a walking robot of 35 to 45 kg. Eleven web searches in all, and parts of eight robot papers. ARTEMIS is the right size but gives ratings, not logged knee speeds. A 40 kg robot thesis (Munich) could not be opened, because the library blocks automated readers.

## A rule for the guide

**Choose cells from torque and speed pairs at the emptiest, most sagged battery, never from peak torque and peak speed.**
- *With a number:* no cell below its listed discharge voltage, often 2.5 V, at peak robot power.
- *Why it works:* current sets torque and voltage sets speed. The two peaks seldom come together.
- *When it fails:* when the drive has its own lower cap, as in finding 5, or a power limit. The moteus x1 limits power, so at high charge nine cells can be slower than eight ([leg loads](../legloads/choice.md), finding 2).
- *Strength:* strong for checking pairs: Hound and MIT both use it, and it follows from the motor equation. Medium for the 2.5 V line, which is one maker's figure.
- *Check in an hour:* mark each planned move on the drive's torque and speed curve by hand, at the sagged voltage.

## What an experiment would still add

1. Whether corrections and gear play push real speeds far above the plan.
2. Speeds of a catching step, once we have a program that makes one. Today we do not, so today's runs cannot show it.
3. How far the speed cap makes a fast swing lag, on one joint.

Seven stored result files (whole leg, stepping, robot pack, recovery, robot stop) keep peaks, not torque and speed pairs. So the queue's method would be **heavy**, not light.

## Recommendation: shrink

**Drop the full rerun with 1 ms logs. Replace it with two cards.**

**Card A. How much does the speed cap cost?**
- *Question:* how far does one unloaded joint lag when ordered to swing at 14 rad/s for 60 ms?
- *Why:* the hard catching step is the clearest published move that separates eight cells from nine.
- *Method:* vendor code on the simulated joint, 22.0 and 24.8 V, the drive's path limits off. Then repeat with field weakening on, no early start and the full current.
- *By hand, field weakening off:* eight cells top out near 13.3 to 13.5 rad/s, set by voltage. Nine reach 14 and lag about 0.03 rad extra.
- *Changes our mind:* eight cells finish the swing within 0.05 rad of nine. Then the ninth cell buys nothing here. If nine lag more than 0.1 rad, the cap needs a firmware change at either count.
- *Load:* light. *Priority:* low until a catching step is a requirement.

**Card B. Extra numbers in every later run.**
- *Question:* how close does any joint come to its voltage limit, and the pack to its cell limit?
- *Method:* keep running maxima: voltage needed ÷ voltage available, and speed ÷ speed cap, for each joint. Add peak battery power and lowest cell voltage. No logs and no special run.
- *By hand:* under 0.6 for stepping and the 1 s crouch, at 22 V.
- *Changes our mind:* over 0.9, or a cell under 2.5 V, in a move we need.
- *Load:* none beyond runs already planned. *Priority:* high, because it is nearly free.

## The decision it can change

- **Now:** keep eight cells as the provisional number, for a robot that walks slowly, takes stairs and crouches, as far as knee speed goes. This agrees with the [battery verdict](../debates/battery-FINAL.md), but shares its leg data, so it is not an independent vote.
- **Do not pair eight cells with four strings and a 2.9 V empty point.** That leaves no power to spare. Use more strings, or call the pack empty at 3.1 V.
- **Reconsider nine, or field weakening, only if** catching steps or fast walking become a requirement. That is the owner's choice, not a simulation result.
- **Buy nothing on this page alone.**

## What this page does not show

- The sag sums use an estimated pack resistance. A cold or old pack is worse.
- The caps assume a 100 KV motor. Real motors vary, and the drive uses its own calibrated figure.
- Hips and ankles were not checked here. Leg loads finds them short of torque, which no cell count fixes.
- Landings were not checked. The knee rule in finding 2 gives 11 rad/s for a 0.2 m drop met at 60° of bend: 1.98 / (0.35 × 0.5). That is braking, where winding resistance helps.

## Changed after challenge

**Verdict: the main advice stands, with less comfort.** Shrinking the experiment and staying on eight cells both survive. The sums for the cap, field weakening and sag were redone and agree.

1. **Usable battery power was overstated.** The page gave 4.0 and 4.5 kW near empty. Those need cells at 1.45 V. At 2.5 V the figures are 1.9 and 2.1 kW.
2. **The mild catching step no longer simply "passes".** It fails at the upper speed when the pack sags 15%. Its torque is about 24 N·m, not "low".
3. **The speed cap was given too much weight.** The code trims the speed target, not always the position target. The unknown effect now has a hand estimate: about 5° of lag on eight cells, under 2° on nine.
4. **Card A could never have changed our mind.** It waited for eight cells to reach 14 rad/s at 22 V with field weakening off, which the voltage forbids. It now measures lag, at lower priority.
5. **Evidence against us was added.** COMAN could not lift its foot on a low supply (finding 4). Similar robots list 20 to 23 rad/s at the knee (finding 9).
6. **The 0.88 duty limit is now traced to the drive's code,** not to our earlier page.
7. **The stepping sum was tested** with straighter legs and a quicker lift. It rises to 4.6 rad/s and still passes.

**Not rechecked:** the human data (Grimmer, Madigan), the simulated Unitree G1 figures and the 56 A stored peak. They are carried over from our own pages.
