# Control software rules: challenge to collectors A and B

**Nineteen of the 20 rules survive, about half of them with a new condition or number. One (B5) fails as a design formula. The largest gap: for our joint the first limit is probably the springy gear, not delay, and neither page gives a rule for that.**

Written 23 December 2026 against [control-A](control-A.md) and [control-B](control-B.md). Nothing was run or measured. PDFs were read as extracted text. Web pages marked (reader) were read through an automatic page reader, not line by line. "Our joint" means hand arithmetic on model inputs in `independent/commercial/joint/outside/data.py`; gear stiffness, play, friction and inertia there are estimates.

## What to change first

1. **B5 is not a safe design limit.** For a well-damped joint, instability comes at about one third to one half of the delay it allows.
2. **A7's one-hour check gives a false pass.** A still encoder can show almost no speed noise, while the same encoder in motion shows plenty.
3. **A9 uses a high-speed measurement for a low-speed problem.** The 33% friction drop was reported at high speed; the harm appears at reversal.
4. **A1 is right but is not our first limit.** With 2 ms of delay it allows 42 Hz. Our joint's gains give about 9 Hz, and its gear spring sits near 15 Hz.
5. **A5's "small or zero integral" needs an exception.** The drive maker recommends an integral for slow, precise motion.
6. **A10's fall figure describes the wrong event.** During the timeout the drive still holds; the fall starts afterwards, and may be faster than free fall.
7. **The two pages overlap.** Merged, they make about 12 rules, not 20 (list at the end).

## Numbers used for our joint

Terms: **inertia** (J) is resistance to angular acceleration. **Damping ratio** (ζ) is 1 for no overshoot and near 0 for long ringing. **Crossover** is where the loop's gain falls to 1.

| Quantity | Working | Result |
|---|---|---|
| Rotor inertia seen at the output | 5.68e-4 kg·m² × 15² | 0.128 kg·m² |
| Total inertia J | 0.18 + 0.128 | 0.308 kg·m² |
| Stiffness Kp / damping Kd in the model | 400; 1.4 × √(400 × 0.308) | 400 N·m/rad; 15.5 N·m·s/rad (ζ = 0.7) |
| Natural frequency | √(400 / 0.308) | 36 rad/s = 5.7 Hz |
| Crossover | 1.54 × 36 | 56 rad/s = 8.9 Hz |
| Delay that makes it unstable | 0.737 / 36 | 20 ms |
| Load ringing on the gear spring, rotor held | √(1614 / 0.18) | 95 rad/s = 15 Hz |

The crossover and delay rows assume a rigid joint without friction. The last row shows why that assumption is weak: 9 Hz is already 0.6 of 15 Hz.

## Verdicts on collector A

| Rule | Verdict | Source says it? | Independent? |
|---|---|---|---|
| A1 crossover below 0.08 / delay | Keep with condition | Yes for 0.52 rad; the 0.083 is A's arithmetic | One source, not two |
| A2 damping in the drive | Keep, reword | Yes | One experiment; the other two do not test it |
| A3 current gains L·ω, R·ω | Keep; change the 12 | Yes | Yes, with the drive's code |
| A4 loops 4 to 10 times apart | Keep with condition | Not opened: site timed out twice | One author, citing others |
| A5 gravity first, integral small | Keep with condition | Yes | Yes for gravity |
| A6 measure play first | Keep; move the numbers to a note | Yes | One device |
| A7 filter speed | Keep; replace the check | Yes | Yes |
| A8 stop the integral at a limit | Keep | Yes | Yes |
| A9 compensate less friction | Keep the direction; drop both numbers | Partly | Yes for direction only |
| A10 number and deadline | Keep; merge with B1 and B2 | Yes | Yes |

### A1. Keep with condition: "find which limit comes first"

- **Source check:** Åström and Murray, page 332, give 0.52 rad for 60° of margin and a slope of -1. They also give 1.57 rad for 45° and a gentler slope. So 0.08 is the cautious end of a published range.
- **Not two confirmations:** Hulin measures settling time, not crossover. His best case at 2 samples of added delay settles in 15 ms. Rule A1 with 2.5 ms (his delay plus half a sample) gives crossover 0.52 / 0.0025 = 208 rad/s. A critically damped joint would then settle in about 5.8 / 101 = 58 ms. Hulin's optimum is about four times faster, so it is a different, bolder target. It supports "delay costs speed", not the number 0.08.
- **At our size:** the rule allows 0.083 / 8.9 Hz = 9 ms of delay at our gains. Delay is not our first limit unless we ask for much more stiffness.
- **Confidence:** high in the formula; medium in the joint figures.

### A2. Keep, reworded: "run both stiffness and damping in the drive; if you must split them, keep damping there"

- **Source check:** Zhao and others support the split. The 15 ms comparison was made on a real actuator (section V-A). The 30 to 140 gain result is also hardware, but it used a wheeled base with 15 ms of delay added on purpose.
- **Not independent support:** Mini Cheetah runs joint position and speed feedback together at 40 kHz. That supports keeping both in the drive, not splitting them. Eppinger and Seering analyse force control through a flexible arm. That is a sensor-placement result.
- **Limit of the 2b threshold:** the paper solved it numerically for one filter time (0.0032 s). Its table covers seven actuators from one laboratory's projects, with ratios of 3.6 to 23.
- **At our size:** moteus already runs both, and its maker advises putting as much of the control law as possible in the drive ([control modes](https://github.com/mjbots/moteus/blob/main/docs/guides/control-modes.md), torque caveat). Splitting would be a step backwards.

### A3. Keep, but use 15 to 30 samples per bandwidth cycle

- **Independent confirmation:** moteus computes exactly these gains: `kp = w × L`, `ki = w × R` (`fw/bldc_servo_control.h`, lines 484-489, code reading). A real product using it is better support than one preprint.
- **The 12 is an edge:** the preprint's equation 40 is a minimum for a chosen 45° lag. Two teaching sources ask for more. MIT says delay effects are small at about 15 times ([lecture 20, page 20-8](https://ocw.mit.edu/courses/16-30-feedback-control-systems-fall-2010/25129dabd19249e15c1df8034335aafa_MIT16_30F10_lec20.pdf)). A University of Alberta tutorial asks for 30 times ([page](https://www.ece.ualberta.ca/~tchen/ctm/digital/digital.html), reader). moteus calibration caps its bandwidth at 1/30 of the control rate ([maker's post, mirror](https://blog-575.pages.dev/2024/01/16/default-bandwidths-for-moteus), reader).
- **At our size:** our model uses 20 kHz and 600 Hz, a factor of 33. That passes every version.

### A4. Keep with condition: "only where loops are really nested"

- **Source check:** the review could not be opened. A search summary of the same author's slides repeats "4 to 10". Treat the exact wording as unverified here.
- **Counter-example:** stiffness plus damping straight to torque has only one outer loop. moteus works that way. Setting a separate speed loop 4 to 10 times faster would solve a problem we do not have.
- **At our size:** current bandwidth 600 Hz against crossover 8.9 Hz is a ratio of 67. Nothing to fix.
- **Strength:** medium for robots. The figure comes from process plants, though the reasoning transfers.

### A5. Keep the gravity half; add an exception for the integral

- **Source check:** *Modern Robotics*, pages 424-425 and 432, supports the sag, the Ki ceiling and "Ki = 0 for many robot controllers".
- **Counter-example from our own drive's maker:** moteus recommends a non-zero integral for very slow or precise motion, to fight cogging (control modes guide, "Low Speed or Precise Positioning"). Its tuning guide agrees that many systems use none.
- **Better number:** A used Kp = 100. The model's joint uses 400, so the motor-side sag is 17.28 / 400 = 0.043 rad, or 17 mm at 0.4 m.
- **What gravity torque cannot remove:** the gear also twists: 17.28 / 1614 = 0.011 rad, or 4 mm at the hand. A motor-side encoder does not see it.

### A6. Keep "measure play first"; do not promise 70%

- **Source check:** Dills and Zinn report "as much as" 70%, with a person firmly gripping one 28:1 geared handle. A person adds damping that an arm in free air lacks.
- **The cause is sound:** in the gap, the motor loses the load's inertia and damping.
- **The ceiling formula is narrow:** it needs long delay and a gear much stiffer than the result. Our gear is only 1614 / 400 = 4 times stiffer than Kp.
- **At our size:** a horizontal arm is preloaded by 17 N·m, so play may stay hidden. Test near the vertical, where gravity torque changes sign.

### A7. Keep the rule; replace the check

- **Source check:** the formula in MERL TR2024-088 is copied correctly. It assumes each reading's rounding error is random and independent.
- **Why the check fails:** with the shaft still, an ideal encoder repeats the same number, so speed noise is zero. A real one shows sensor noise or flicker between two counts. Neither tests the formula.
- **Better check:** turn the shaft slowly and steadily, crossing at least several counts per sample, and compare the spread. In simulation this takes minutes.
- **At our size:** 14 bits at 20 kHz gives 2π × 20,000 / (16,384 × 2.449) = 3.1 rad/s at the motor. Motor-side damping is 15.5 / 225 = 0.069 N·m·s/rad. That is 0.22 N·m at the motor, or 3.2 N·m at the output, if left unfiltered. This is a strong reason to keep the rule.
- **Condition:** N between 2 and 20 is a wide textbook range (Åström and Murray, section 10.5), not a setting.

### A8. Keep

- **Independent support:** two textbooks, plus a field failure. VESC firmware 3.66 lost braking, and the maintainer blamed its new windup protection ([issue 125](https://github.com/vedderb/bldc/issues/125), reader).
- **Correction to B:** B says the issue gives no mechanism. It does name the new windup protection in the current controller as the cause; it does not explain it further.
- **Trap in our drive:** the moteus position integral is clamped to a fixed `ilimit` (`fw/pid.h`, lines 145-151). In that function we saw no feedback from a torque or voltage limit. So it can fill to `ilimit` while the joint is blocked. With `ki = 0`, as in our model, this does not arise.

### A9. Keep the direction; reject "near half" and "33%" as design numbers

- **Source check:** Simoni and others report about 33% less friction **at high speed**, on the second joint of one industrial robot. They state that the paper covers dynamic friction and fast tasks, not static friction.
- **Why it matters:** too much compensation hurts at reversal, near zero speed. The 33% does not show what happens there.
- **"Near half" has no source.** A says so. It should not become a rule.
- **At our size:** our model's friction is partly proportional to load: 0.61 N·m fixed plus 0.12 × 17.3 = 2.1 N·m at full load. One fixed value would be wrong in most poses.
- **Replacement:** "Compensate less friction than the lowest you measured, across temperature and load."
- **Support for the integral warning:** the DLR paper B cites shows the same hunting with a PID-type observer at low gain, and hardly any at high gain. So hunting is a risk, not a certainty.

### A10. Keep; correct the fall figure

- **Source check:** the OPC UA Safety state machine does what A says. An unchanged number does not restart the timer, and expiry leads to safe values (reader). Deployed car code does something similar (see B2).
- **Correction 1:** the drive holds its last command during the 0.1 s. The arm starts to fall only when the timeout action begins, if that action cannot hold it.
- **Correction 2:** 49 mm assumes free fall. Our model's joint would accelerate at 17.28 / 0.308 = 56 rad/s². At 0.4 m that is ½ × 56 × 0.4 × 0.1² = 112 mm in 0.1 s, before friction. A hand can fall faster than gravity when the arm's mass sits nearer the joint.
- **Check that input:** 17.28 N·m and 0.18 kg·m² together imply about 17 kg at 0.10 m. That is an unusual arm. If the mass were 4.4 kg at 0.4 m, link inertia would be 0.70 kg·m² and the fall about 42 mm. The model's inertia deserves a second look.

## Verdicts on collector B

| Rule | Verdict | Source says it? | Independent? |
|---|---|---|---|
| B1 a deadline in every drive | Keep, add a trap | Yes | Yes |
| B2 only a new setpoint restarts it | Keep | Yes, by code reading | Yes |
| B3 target = measured position at enable | Keep | Yes for ODrive | Mostly one project |
| B4 prove the zero | Keep | Yes | Geometry is exact |
| B5 kp/kd below 1/(sample + delay) | Reject as a design limit | Yes, with a condition B understates | One family of papers |
| B6 speed filter is part of the loop | Keep; "equal" is one maker's default | Yes | Partly |
| B7 gear ratio first, squared | Keep | Yes | Arithmetic |
| B8 feasible moves, test the stop | Keep | Yes | Yes |
| B9 report limits, trip on contradiction | Keep with condition | Yes | Two drives |
| B10 refit gravity torque | Keep, merge into A5 | Yes | One project |

### B1. Keep, and add "test the deadline through the interface the robot will use"

- **Source check:** the moteus code matches. Expiry is tested only in position and stay-within-bounds modes (`bldc_servo_control.h`, lines 1804-1809). The 12.3 N·m figure is right.
- **Trap both pages missed:** moteus uses an **infinite** deadline for commands typed in its diagnostic console ([timeout guide](https://github.com/mjbots/moteus/blob/main/docs/troubleshooting/timeout-mode-11.md)). A bench test through that console proves nothing about the robot's link.
- **Condition:** the forum case is one user with one drive. The strength comes from three makers shipping the feature.

### B2. Keep; the evidence is stronger than B claims

- **Code confirmed:** ODrive 0.5 feeds its watchdog at the top of `do_command`, before reading the message type (`can_simple.cpp`, lines 58-60).
- **moteus by design:** its guide tells users they can keep sending the same command to stay alive. So a stuck sender is accepted on purpose. Freshness must be checked somewhere else.
- **Do not copy the car's number:** opendbc's age limit is 1 s, and its own comments put worst-case detection near 2 s (reader).

### B3. Keep

- **Source check:** ODrive changelog 0.5.2, 0.5.3 and also 0.5.5, which added the same reset when changing into position mode. Three fixes in one project make the point well.
- **Weak support:** the robot-hand report is a 2012 user bug, never explained or closed.
- **At our size:** Kp = 400 and an old target 20° (0.35 rad) away would ask for 140 N·m, limited only by the torque cap.
- **Built in on moteus:** a position of NaN ("not a number") means "where you are now" (control modes guide). Prefer it for the first command.

### B4. Keep

- **Source check:** the Solo guide gives the 40° error and the 9:1 cause (reader). LeRobot pull request 2223 is a sign-bit error, a different fault from a wrong turn.
- **At our size:** half a step is 12°. Play of 30 mrad is 1.7° and gear twist under load is 0.6°, so the margin is large. The likely error is a wrong sign or offset, which moteus leaves to manual setting ([dual encoder guide](https://github.com/mjbots/moteus/blob/main/docs/guides/dual-encoders.md)).

### B5. Reject as a design limit; replace it

- **What the source says:** equation 5 holds only when programmed damping is small. Robot joints use large damping.
- **Internal mismatch:** the paper's no-delay formula uses half a sample (T/2), but equation 5 uses a full T. It is quoted from earlier work and is approximate.
- **Counter-example by hand:** take a pure inertia with stiffness and damping, and delay τ on both. Its loop is (Kd·s + Kp)·e^(-sτ) / (J·s²). Find crossover, then the phase left there, then the delay that uses it up.

| Damping ratio ζ | Unstable when kp/kd reaches | For 30° of margin lost to delay |
|---|---|---|
| 0.1 | 0.99 / τ | no such margin exists |
| 0.3 | 0.88 / τ | almost all the margin |
| 0.7 | 0.53 / τ | 0.24 / τ |
| 1.0 | 0.32 / τ | 0.13 / τ |

- **Worked line for ζ = 1:** crossover is 2.06·ωn, with 76° (1.33 rad) of phase left. So τ = 1.33 / (2.06·ωn) = 0.65 / ωn. Since kp/kd = ωn / 2, the limit is 0.32 / τ.
- **At our size:** kp/kd = 400 / 15.5 = 26 per second. B5 allows 39 ms. The table's 0.53 allows only 20 ms.
- **The 1/100 starting ratio:** moteus suggests it as a first try, then raising kd. At Kp = 400 it gives kd = 4 and ζ = 4 / (2 × 11.1) = 0.18, which rings. It is a start, not a target.
- **Replacement rule:** "Keep kp/kd below about 1 / (8 × total delay) for a critically damped joint, or 1 / (4 × total delay) at ζ = 0.7." This is our derivation for a rigid joint. It is rule A1 written in gains, so keep only one of them.
- **Confidence:** high for the rigid model; unproven with gear play and flexibility.

### B6. Keep

- **Source check:** the 2.48 factor and the July 2025 correction are as stated (mirror, reader). The current configuration reference also says "3dB cutoff".
- **"Equal" is weak:** the maker says the older 2:1 setting was a quick heuristic, and calls equal a reasonable default. That is not evidence that equal is best.
- **PX4 numbers:** the delays are copied correctly, but the page does not name the filter's order. Use them only to show that delay falls as bandwidth rises.

### B7. Keep

- **Source check:** exact. It applies because moteus gains are defined at the output. 15² = 225 is right.
- **Condition:** the same squared factor applies to rotor inertia. In our joint, 0.128 of 0.308 kg·m² (42%) is the rotor. Tuning with the gear off, or from link inertia alone, gives the wrong damping.

### B8. Keep

- **Source check:** the forum thread confirms the unequal-limit trigger, and an ODrive staff member acknowledged an issue. The thread does not tie the 0.2 Hz figure to a mechanism, and shows no final fix (reader).
- **Condition:** feasible limits must include gravity. Gravity takes 17.3 N·m from the torque left for speeding up when the arm rises, and adds 17.3 N·m when it falls.

### B9. Keep with condition: "a power check does not detect a slow fall"

- **Source check:** the thresholds and the static-load fix are as stated in code and changelog.
- **At our size:** -10 W of mechanical power at 17.3 N·m needs 0.58 rad/s (33° per second). Slower wrong motion passes unnoticed. Use position error as the first trip and power as the second.
- **Condition:** set the position-error trip above normal sag, or gravity error will cause false stops.

### B10. Keep, merged into A5

- **Source check:** the README wording matches B's reading, including that "each or total" is unclear.
- **Scale is right:** 0.536 kg at 0.4 m is 2.1 N·m. At Kp = 400 that is 5 mrad, or 2 mm at the hand. This matters for force estimates more than for position.

## Strong rules both pages missed

### M1. Find the gear-spring resonance first, and keep crossover well below it

- **Why it works:** past that frequency the motor and load stop moving together. More gain then shakes the gear instead of moving the load.
- **Number:** no opened source gives a universal fraction. Beckhoff says a bandwidth above the load resonance makes no sense, and that the lowest resonance limits tuning ([page](https://infosys.beckhoff.com/content/1033/te5960_tc3_autotuning/16806690315.html), reader). Eppinger and Seering conclude that performance may be achievable when bandwidth is low compared with the first mode ([PDF](https://www.diag.uniroma1.it/deluca/rob2/ForceControl_EppingerSeering.pdf), conclusion). *Modern Robotics*, page 423, lists joint flexibility among the practical limits on Kp.
- **For our joint:** 15 Hz with the nominal gear. With half the stiffness it is 10.7 Hz, close to our 8.9 Hz crossover.
- **When it fails:** motor-side damping and notch filters can push past it. Beckhoff's example went from 33 Hz to over 100 Hz with a notch.
- **Strength:** strong for the direction, weak for any fixed ratio.
- **Check in an hour:** calculate √(gear stiffness / link inertia) for each joint and compare it with crossover.
- **Affects:** [VIRTUALJOINT](../../topics/VIRTUALJOINT.md), [OUTPUTLOOP](../../topics/OUTPUTLOOP.md).

### M2. The hand never feels stiffer than the gear

- **Why it works:** the controller's spring and the gear's spring are in series: 1/K = 1/Kp + 1/Kgear.
- **For our joint:** 1 / (1/400 + 1/1614) = 321 N·m/rad, 20% softer than commanded. Doubling Kp to 800 gives only 535.
- **Independent support:** for drives that measure torque through a spring, one paper proves that safe contact in its control scheme needs a commanded stiffness below the physical spring ([Tosun and Patoglu](https://arxiv.org/pdf/1902.10607v1), equation 24, crediting earlier work).
- **When it fails:** a sensor on the output can correct slow errors beyond this, at the price of A2's sensor-placement problem. The proof covers one control scheme.
- **Strength:** strong. The series formula is statics.
- **Check in an hour:** one line of arithmetic per joint.
- **Affects:** [GEARING](../../topics/GEARING.md), OUTPUTLOOP.

### M3. Calculate damping from inertia: Kd = 2·ζ·√(Kp·J), with rotor inertia × ratio² included

- **Why it works:** it replaces a search by hand with one formula. ζ = 1 gives no overshoot in a rigid joint.
- **Source:** *Modern Robotics*, page 423, damping ratio formula; section 8.9.2 on the rotor's apparent inertia ([PDF](https://hades.mech.northwestern.edu/images/archive/7/7f/20170504034625!MR.pdf)).
- **For our joint:** ζ = 0.7 needs 15.5 N·m·s/rad. Leaving out the rotor gives 11.9, which is 23% too low.
- **When it fails:** J changes with arm pose and payload, so use the largest J. Natural friction adds damping. Encoder noise and delay cap Kd (A7, B5).
- **Strength:** strong.
- **Check in an hour:** compare the formula with the gains in the joint model. The model already uses it, with ζ = 0.7.

### M4. Bring up in a fixed order: read only, signs, zero, limits, small move, then the full controller

- **Why it works:** a wrong sign turns stiffness into a push away from the target. No gain fixes that.
- **Sources:** a community humanoid guide forbids the full controller before sign, offset and limit checks ([calibration guide](https://raw.githubusercontent.com/Virgileboat/lerobot-humanoid-runtime/main/CALIBRATION.md), reader). Quad-SDK asks for simulation first, joint readings and zero torque through the maker's software first, and a hoist ([bring-up page](https://robomechanics.github.io/quad-sdk/ros2/getting-started/hardware-bringup/), reader).
- **When it fails:** signs can pass on one joint and be swapped on another, so check every joint and every sensor.
- **Strength:** medium. Two teams' practice, no failure statistics.
- **Check in an hour:** in simulation, flip one sign at a time and confirm that the sequence stops before the controller is enabled.
- **Affects:** [FIRSTJOINT](../../topics/FIRSTJOINT.md).

## Suggested merged list

1. Deadline in every drive, tested through the real link and under load (A10, B1).
2. Only a new, valid setpoint restarts it (A10, B2).
3. First target = measured position; clear old sums (B3, A8).
4. Prove signs, zero and correct motor turn, in a fixed order (B4, M4).
5. Set units and gear ratio before gains; the factor is the ratio squared (B7).
6. Find the gear resonance and play before tuning (M1, A6).
7. Calculate Kd from inertia, rotor included (M3).
8. Keep stiffness and damping in the drive, and check crossover × delay (A1, A2, corrected B5).
9. Gravity torque first, refitted after any change; integral only for slow precision (A5, B10).
10. Filter speed, and know the filter's delay and definition (A7, B6).
11. Send only possible moves; stop integrals at limits; report the limit (A8, B8, B9).
12. The output cannot be stiffer than the gear (M2).

Current-loop gains (A3) are already automatic in moteus, so keep them as a note for Revision E. Loop spacing (A4) and friction compensation (A9) also fit better as notes.

## What this challenge could not check

- **A4's review** and A's reference for delay before oscillation: the site timed out.
- **Three classics** on touch-device stability, backlash and spring-based drives were found only through later papers. Search summaries were not counted as evidence.
- **One published counter-claim to M2:** a search result described passive stiffness above the spring's, using motor-position feedback. That paper was not opened.
- **A resonance fraction such as one half or one third:** one search found no source for it. That is a thin search, not proof.

## Experiment cards

**Card 1: which limit comes first?** Question: does our joint ring because of delay or because of the gear? Why: it decides between A1 and M1 as the main rule. Method: in the joint model, raise Kp from 200 to 1600 with ζ fixed at 0.7, once with a rigid gear and once with 1614 N·m/rad, both with near-zero delay. Expected by hand: the rigid case stays calm; the flexible case shows ringing between about 15 Hz (rotor held) and 23 Hz (rotor free). Would change our minds: no difference up to Kp = 1600. Load: light. Priority: high.

**Card 2: corrected delay limit.** Question: is the limit 0.53 / τ or 1 / τ at ζ = 0.7? Why: B5 against this page. Method: at Kp = 400, Kd = 15.5, play off and gear rigid, raise the delay on both terms from 5 to 45 ms. Expected: growing oscillation near 20 ms. Would change our minds: stable at 35 ms. Load: light. Priority: high. This replaces collector B's card 3.

**Card 3: speed noise, still and moving.** Question: does the A7 formula fail at standstill? Method: feed the speed filter ideal 14-bit readings at zero speed, then at 20 rad/s with a non-repeating step. Expected: zero, then about 3.1 rad/s RMS before filtering at 20 kHz. At 20 rad/s only 2.6 counts pass per sample, so a repeating pattern may shift the result. Would change our minds: noise at zero speed with an ideal encoder. Load: light. Priority: medium.
