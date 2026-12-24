# Second opinion 2: physics and engineering

**Keep the 46 mm block, correct its energy sentence and drop the listed transistor. Delay the brake only on a leg that is landing with working tied windings. The reason given for a different resistor on each joint does not hold.**

Every sum below was redone by hand. Stored simulation results were read, not run again. Nothing was built or measured.

**Words.** *Tie*: joining the motor's three wires through resistors, so the turning motor brakes itself. *Bare short*: a tie with no added resistor. *Gear torque*: what the gear and a force sensor behind it really feel.

## Verdicts

|Finding|Change|Verdict|Own evidence in one line|
|---|---|---|---|
|1|Correct the block's energy claim|**Uphold**|10.5 J at 1.8 m/s and 26 J at 3.0 m/s come out again. A stiff foot at 1.8 m/s gives at most 19 J|
|2|Delay the brake until the leg is still|**Uphold with correction**|Landing leg with a proven tie only. In 300 ms a tied arm drops 155 mm, an untied one falls freely|
|4|Drop the listed normally-on transistor|**Uphold**|One part would reach about 184 °C in a 10 ms worst case, above its 175 °C limit|
|5|Tie circuit with its own stored charge|**Uphold with correction**|The charge is easy. The missing part is a lock against tying a live bridge: about 380 A|
|6|Test the block cold|**Uphold with correction**|Test at room temperature first, then at the lowest temperature the robot will really see|
|7|Choose the resistor per joint|**Not upheld**|The gear cannot feel 130 N·m at that speed: at most about 91 N·m, or 107 with the stiffest gear|
|7, card 1|Test the magnets early|**Uphold with correction**|71 A is too gentle. The worst case at 1.8 m/s is 168 A, 101 A of it against the magnets|
|8|Simulate the bought hydraulic absorber|**Not upheld** as a next step|Our leg looks like 4 to 6 kg to it. Its range starts at 9 kg|
|9|Stress the damper model with a delay|**Uphold with correction**|Simulation only. No damper is in the chosen set|
|10|Stiffer spring with a clutch|**Not upheld** as a next step|The sums are right, but they show a part we cannot use without inventing a clutch|

Finding 3 changes nothing that we build, so it was not judged.

## Details

### 1. The block's energy: upheld

- **Curve, rebuilt from `fail.py`.** Stroke scale 46 / 57 = 0.807. Force scale (34.5 / 92) / 0.807 = 0.465. Points: 12.43 mm / 759 N, 24.86 / 1,472, 31.07 / 1,998, 34.22 / 2,323.
- **1.8 m/s, broken gear.** Squeeze 22.4 mm. Area 4.72 + 10.42 = 15.1 J, height 1,331 N. So at most 927 N × 11.4 mm = **10.5 J**.
- **3.0 m/s, broken gear.** Squeeze 35.9 mm. Area 40.2 J, height 2,496 N. So at most 1,628 N × 16.1 mm = **26 J**.
- **The method is sound.** Area divided by height grows with the squeeze, so the largest force and the deepest squeeze together give a true upper limit, even if they came from different machines.
- **Added: stiff foot on a floor four times harder** (`rough.json`, broken gear, full set).
  - 1.8 m/s: 29.7 mm and 1,329 N give about 1,329 × 14.1 mm = **19 J**. Inside the rating.
  - 3.0 m/s: 41.7 mm and 1,996 N give about 1,996 × 18.2 mm = **36 J**. Just above 34.5 J.
- **Added: the maker allows 43 J for an emergency stop.** A failed drive is an emergency, not a duty cycle. The 34.5 J figure is for every cycle of continuous use ([ACE sheet](https://clcautomation.github.io/documents/pdf/ace/ft_tr.pdf), p. 101).
- **Result:** correct the sentence. No part changes.

### 2. Delaying the brake: right for one case, harmful in others

**The stored numbers are as reported.** Torque lost in flight at 1.8 m/s: 100 of 100 against 0 of 100, and 444 against 606 N.

**But "ended still" is too strong.** `model.verdict()` fails a machine if its foot ever rises more than 10 mm after the fault, or if the fold still swings by 10 mm at the end. One early hop is enough.

- By hand, a locked leg on its foot spring: damping share 240 / (2 × √(28,000 × 8.35)) = 0.25.
- Rebound speed is then at most about 0.45 of the arrival speed: 0.80 m/s, a hop of 33 mm.
- The next hop is about 0.36 m/s, or 7 mm. That passes the test.
- So by this sum the brake causes **about one hop of up to 3 cm**, not endless bouncing. A slipping brake makes it smaller.
- The extra force does not size the leg either. The same runs reach 891 N with a broken gear, against 703 N for the brake.

**The delay is dangerous where no tie works.**

|Loaded part, 300 ms without a brake|Sum|Movement|
|---|---|---:|
|Leg, 8 kg, tied|0.179 m/s × 0.3 s|54 mm|
|Arm, 17.3 N·m, tied, 50 mΩ|1.29 rad/s × 0.3 s × 0.4 m|155 mm|
|Arm, no tie|17.3 / 0.308 kg·m² = 56 rad/s², then ½ × 56 × 0.3²|2.5 rad, so it falls to its stop|

- **A knee that is carrying the robot must not wait.** It would sink 54 mm or more. topics/ROBOTSTOP.md assumes that a stopped joint locks, so its fall counts would no longer apply.
- **The tie does not exist yet.** Finding 4 removes its only listed switch. Without a tie, only 25 of 100 machines passed the calm test in flight, so the delay loses most of its benefit.
- **Corrected change:** keep the immediate brake order everywhere. Add a delay as an option for a landing leg, only after the tie is seen to conduct. Test it on fresh machines and in the whole-robot simulation first.

### 4. The transistor: upheld

Read from the maker's figures 3, 8, 12 and 15, by eye.

- The 168 A is the peak of a rotating current. Average heat in one part is 168² / 2 × 0.034 Ω = 480 W.
- Heat path at 10 ms is about 0.3 °C/W, so the chip warms by 480 × 0.3 = 144 °C. From a 40 °C case that is **184 °C**. The limit is 175 °C.
- It is worse in truth, because resistance rises as the chip warms.
- **How long does it last?** 90 A needs 1.55 m/s of fold, and 168 A about 3.4 m/s. At about 850 N on 4 kg of rotor, falling between them takes about 9 ms. So 10 ms is a fair pulse length.
- **Limit of the objection:** with torque simply gone the peak is about 70 A, and one part is then fine. Two in parallel would pass the worst case on heat: 84² / 2 × 0.05 × 0.3 = 53 °C.
- It still needs about -20 V on its gate all the time the robot works. That alone is a good reason to look elsewhere.

### 5. The drive is not a power-loss brake: upheld, but the change is incomplete

- **Code checked.** The fault state runs the stopped routine, which ends in `DoHardStop` and `PowerOff`. The brake state needs `PowerOn`.
- **The stored charge is small.** Three gates of about 240 nC need 0.72 µC. A 10 µF capacitor loses 0.07 V for that, and 1 V per second at 10 µA of leakage. A second is enough for a landing.
- **The hard part is the order of events.** If the tie closes while the drive still switches, current runs from supply to ground through two tie resistors: 37.8 V / 0.1 Ω = **about 380 A**.
- **So our reset lead helps here.** It turns the drive off first, and the separate tie may close after that. It conflicts only with using the drive's own brake state.
- **Corrected change:** stored charge, plus a check that the drive's transistors are off before the tie closes.

### 6. Cold: a fair test, less alarming than stated

- The 1.5 to 1.9 times belongs to foam at -29 °C. We did not open that patent again.
- ACE rates this block from -40 to +90 °C. A plastic of the same family and similar hardness, Hytrel 4069, turns glassy only at -50 °C (maker's sheet). It is not known to be ACE's plastic.
- For a fixed energy, force grows with about the square root of stiffness. At 1.7 times the stiffness that is 1.3 times the force, or about 1,200 N instead of 927 N. The foot spring makes it less.
- **A stiffer block does not miss the catch.** It stops the leg in less travel with more force. Heat is the direction that uses up travel.
- **Corrected change:** test at 20 °C first, then at the lowest temperature written into the robot's requirements. For an indoor robot, cold is not a first-order question.

### 7. One resistor per joint: not upheld

**What is right.** 17.3 N·m / 15 / 0.083 = 13.9 A. That gives 1.29 rad/s with 77.1 mΩ and 0.45 rad/s with 27.1 mΩ. At 4.2 rad/s a bare short makes about 106 A of braking current and 8.8 N·m at the motor.

**What is wrong.** 8.8 × 15 = 132 N·m is the braking torque on the rotor. It is not what the gear or the sensor feels.

- The gear is a spring of 1,614 N·m/rad between the rotor and an arm of 0.18 kg·m² (`joint/outside/data.py`).
- The worst any motor brake can do is stop the rotor at once. The arm then winds up the gear by 4.2 × √(1,614 × 0.18) = 71.6 N·m.
- With the 17.3 N·m load that swings to √(71.6² + 17.3²) + 17.3 = **91 N·m**. With the stiffest gear in our range it is about 107 N·m.
- Check on the method: the brake-only runs let the arm fall for about 30 ms, to about 5.9 rad/s. The same sum gives 119 N·m. The simulation shows 76 to 114 N·m.
- So a bare short is about as hard as the brake stop we already accept. The sensor is rated 100 N·m with a last limit of 150 %.
- **Limit of this sum:** 0.18 kg·m² looks low for 17.3 N·m with a hand at 0.4 m. A heavier arm would raise every number here, including those of the brake.

**The slow sinking does not matter on an arm with a brake.** It lasts until the brake grips: 1.29 rad/s × 32 ms × 0.4 m = 17 mm. In the stored joint runs, 50 mΩ already halved the movement, 98 to 50 mm, at 58 N·m.

**Result:** use 50 mΩ for the first test on both joints with this motor. Work it out again only for a different motor.

**The magnet test stays, but must go further.** 168 A with 77.1 mΩ means 293 rad/s of rotor speed and 101 A directly against the magnets. The card expects 71 A, where that part is only 18 A. A pass there would not cover our own worst case.

### 8. Hydraulic absorber: not a next step

- **It is outside its range.** With the sprung foot, about 9.5 to 13 J reaches the absorber at up to 2.12 m/s. Effective weight = 2 × energy / speed² = 4.2 to 5.8 kg. The sheet starts at 9 kg.
- Below that weight the maker does not promise a soft stop. The 510 to 625 N therefore rests on nothing.
- The next smaller model accepts 2.3 to 25 kg but has 12.7 mm of stroke. By hand it gives about 740 N if perfect and 920 N at 60 % efficiency. The block gives 890 N by the same kind of sum.
- Frost and side load come on top: 0 °C and 2° are its limits.
- Look again only if the leg grows heavier or the block fails its test.

### 9 and 10. Damper and stiff spring

- **Damper.** The paper does give about 24 ms, for a small damper hit at roughly 0.6 to 0.9 m/s. That is also how long the impact itself lasted, so it may not be a property of the damper. In 24 ms our leg folds up to 43 mm, so a delay row is worth running if a damper is ever chosen.
- **Spring.** 40 × 0.058 + ½ × 10,000 × 0.058² = 19.1 J stops 8.8 kg at 1.8 m/s, at 620 N. Folding needs 468 N × 0.14 m = 65 N·m, and the motor has 42. Both sums hold. They argue against the spring, not for it.

## What was not checked

- No simulation was run. The hop, the 9 ms pulse and the gear sum are simple hand models.
- The magnets' real limit is unknown. No source gives it.
- Curves of the transistor were read by eye.
- The cold-foam patent and the ODrive page were not opened again.
