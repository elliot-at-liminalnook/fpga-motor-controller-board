# Control software rules, collector A: textbooks and papers

**Count the delay first, put the damping inside the drive, and add gravity torque before integral gain. Those three choices settle most of a joint's control quality before any fine tuning.**

Collected 23 December 2026. Every source below was opened, except where a line says otherwise. Nothing here was run or measured by this project. Lines marked "for our joint" are hand arithmetic from [PARTS](../../../../independent/commercial/joint/outside/PARTS.md), whose values are makers' numbers or estimates.

Terms used throughout:

- **Loop:** measure, compare with the request, correct, repeat. A drive nests a current loop inside a speed or position loop.
- **Bandwidth:** roughly the fastest change a loop can follow, in Hz.
- **Crossover:** the frequency where the loop's own gain falls to 1. It is close to the bandwidth.
- **Kp, Ki, Kd:** the gains on error, on summed error (the integral) and on speed.
- **Feed-forward:** torque added from a calculation, without waiting for an error.

| # | Rule | Strength |
|---|---|---|
| 1 | Keep crossover (Hz) below about 0.08 divided by total delay (s) | Strong |
| 2 | Run damping in the drive; stiffness may come from the computer | Strong |
| 3 | Current loop: Kp = L·ω, Ki = R·ω, at least 12 samples per bandwidth cycle | Medium to strong |
| 4 | Tune inside out; make each outer loop 4 to 10 times slower | Strong |
| 5 | Feed gravity torque forward; keep Ki small or zero | Strong |
| 6 | Measure gear play before tuning; lower the gain inside the gap | Medium |
| 7 | Never use raw encoder differences as speed; filter them | Strong |
| 8 | Stop the integral whenever any limit is active | Strong |
| 9 | Compensate less friction than you measured, and expect it to fall by a third when warm | Medium |
| 10 | Give each command a number and a deadline; an old number is not fresh | Strong |

## 1. Keep crossover below about 0.08 divided by the total delay

**Rule.** Add up every delay in the loop, in seconds. Keep crossover in Hz below about 0.08 / delay.

- **Why it works:** delay turns correction into late correction. At crossover a delay of τ costs ω·τ radians of safety margin. The textbook allows 0.52 rad (30°) for a robust loop with 60° of phase margin. So f = 0.52 / (2π·τ) = 0.083 / τ.
- **For scale:** 2 ms gives about 42 Hz. 50 µs gives about 1.7 kHz.
- **A second view, measured on a robot arm:** the best possible settling time grows by about five sampling periods for each extra period of delay. At 1 kHz with 2 ms delay, theory and experiment both gave 15 periods (15 ms).
- **When it fails:** it is a ceiling, not a target. Gear flexibility, play or noise often stop you earlier. Accepting less margin allows up to about three times more (1.57 rad).
- **Strength:** strong. Two independent derivations, one with experiments.
- **Sources:** Åström and Murray, *Feedback Systems* (2009 version), section 11.5, equation 11.15, pages 331-332 ([PDF](https://www.uned.es/universidad/facultades/en/dam/jcr:0dd48804-d1fb-4eb8-82f2-a6b15ed71ebe/am08-complete_22Feb09.pdf)). The step from 0.52 rad to 0.083/τ is our arithmetic. Hulin, IEEE Robotics and Automation Letters 2017, abstract, equation 6 and section VI ([PDF](https://elib.dlr.de/112716/1/RuleOfThumbPaper_ra-l_new_note.pdf)).
- **Check in an hour:** write down sensor, computing, bus and output delays and add them. In simulation, add delay until the loop oscillates. With standard "tight" settings that should take about 2.6 to 3.1 times the original delay (Skogestad and Grimholt, page 17, [PDF](https://skoge.folk.ntnu.no/publications/2012/skogestad-improved-simc-pid/old-submitted/simcpid.pdf)).
- **Affects:** [OUTPUTLOOP](../../topics/OUTPUTLOOP.md).

## 2. Run damping in the drive; stiffness may come from the computer

**Rule.** Put the speed feedback in the drive, on the motor's own encoder. Send position, stiffness and torque from the computer.

- **Why it works:** damping needs fresh speed. Late damping pushes instead of resisting. Position error changes more slowly, so it tolerates more delay.
- **Evidence, measured:** on a linear actuator, 15 ms of stiffness delay had a small effect, and 15 ms of damping delay strongly affected stability. On a wheeled base with 22 ms in the outer loop, moving only the damping into the local processors raised the usable stiffness from 30 to 140 N/(m·kg).
- **When to expect it:** when added damping is more than twice the joint's natural damping (B > 2b). The paper found this true of every real actuator it checked.
- **Sensor placement:** closing a loop on a sensor beyond a flexible transmission can be unstable even with perfect electronics. Motor-side damping avoids that.
- **When it fails:** motor damping cannot remove load swing across gear play or a soft gear. Both threshold results assume a particular speed filter (0.0032 s).
- **Strength:** strong. One experimental paper, one theory paper and a working robot agree.
- **Sources:** Zhao, Paine, Kim and Sentis, sections IV-C (equation 34) and V ([arXiv 1501.02854](https://arxiv.org/pdf/1501.02854)). Eppinger and Seering, IEEE Control Systems Magazine, April 1987 ([PDF](https://www.diag.uniroma1.it/deluca/rob2/ForceControl_EppingerSeering.pdf)). The Mini Cheetah paper runs joint control at 40 kHz, 80 times faster than its 500 Hz body control, page 4 ([arXiv 1909.06586](https://arxiv.org/pdf/1909.06586)).
- **Check in an hour:** in simulation, delay only the speed term by 5 ms, then only the position term. Compare the ringing.
- **Affects:** OUTPUTLOOP, which reached the same answer by simulation. This was already published in 2015.

## 3. Calculate the current-loop gains from the motor

**Rule.** With ω = 2π × wanted bandwidth, use Kp = L·ω and Ki = R·ω. Sample at least 12 times faster than the bandwidth.

- **Why it works:** the controller cancels the winding's own slow response, so one number, the bandwidth, sets both gains.
- **The hidden delay:** a digital drive has at least 1.5 sampling periods of delay: one to compute and half for the held output. At 12 samples per cycle that costs 2π × 1.5 / 12 = 0.79 rad (45°). This is looser than rule 1. For rule 1's margin, use about 18 (1.5 / 0.083).
- **For our joint:** L = 9.9 µH, R = 24 mΩ and 1 kHz give Kp = 6283 × 9.9e-6 = 0.062 V/A and Ki = 6283 × 0.024 = 151 V/(A·s). First confirm that L and R are per phase; line-to-line values are twice as large in a star-wound motor.
- **When it fails:** L falls as iron saturates at high current, which makes the loop faster than planned. R rises with heat. High electrical speed adds coupling this formula leaves out.
- **Strength:** the gain formula is strong, because it follows from the winding equation. The factor 12 is medium: it is one 2026 preprint's design limit.
- **Source:** Pozo Fortunić, Yildirim and Haddadin, pages 3 and 5, equations 11-13 and 40 ([arXiv 2608.14937](https://arxiv.org/pdf/2608.14937)). The classic papers (Harnefors and Nee 1998; Holmes and others 2009) could not be opened, so they are not counted.
- **Check in an hour:** compare the drive's stored gains with the hand values. A steady factor between them may only be a phase or scaling convention, so check that before changing gains.
- **Affects:** VIRTUALJOINT model inputs and any Revision E current loop.

## 4. Tune inside out, with each outer loop 4 to 10 times slower

**Rule.** Finish the current loop, then speed, then position. Make each loop's response time at least 4 times that of the loop inside it, and preferably 10.

- **Why it works:** the outer loop can then treat the inner one as instant. The inner loop's response time appears to the outer loop as extra delay.
- **The danger line:** at a ratio of 3 or less, the loops start to fight and resonate.
- **When it fails:** ratios multiply. Three layers at 10 need a factor of 100. A single combined design, such as stiffness plus damping straight to torque, avoids one layer.
- **Strength:** strong. A 2023 review cites minimums of 4 (Shinskey) and 5 (two other textbooks). These come from process control, but the reasoning does not depend on the industry. We opened the review, not the older books.
- **Source:** Skogestad, *Annual Reviews in Control* 56 (2023) 100903, section 2.5, from page 8 ([PDF](https://skoge.folk.ntnu.no/prosessregulering/course-material/Skogestad-Advanced-control-elements-2023.pdf)).
- **Check in an hour:** list each loop's response time in one column. Divide neighbours. Investigate any ratio below 4.
- **Affects:** OUTPUTLOOP and any firmware of our own that wraps the drive's loops.

## 5. Feed gravity torque forward, and keep the integral small or zero

**Rule.** Calculate the torque that holds the arm at its present angle and send it with every command. Add integral gain last, and only if an error remains that matters.

- **Why it works:** without it, the joint must sag to make torque. Sag = load torque / Kp.
- **For our joint:** 17.3 N·m with Kp = 100 N·m/rad (an example value) sags 0.173 rad, about 10°. At 0.4 m that is about 69 mm. A gravity estimate that is 90% right leaves about 7 mm.
- **Integral has a hard ceiling:** for a simple joint, Ki must stay below (b + Kd)·Kp / M, where b is natural damping and M is inertia. The textbook notes that many robot controllers use Ki = 0.
- **When it fails:** an unknown payload makes the estimate wrong. The torque must also come from the measured angle, and it must obey the torque limit. Gravity torque disappears if the drive stops, so it never replaces a brake.
- **Strength:** strong. It is standard textbook control with a stability proof (which assumes no friction and a perfect gravity model).
- **Source:** Lynch and Park, *Modern Robotics*, preprint, pages 424-426 and 432-433, equations 11.27-11.30 and 11.38 ([PDF](https://hades.mech.northwestern.edu/images/archive/7/7f/20170504034625!MR.pdf)).
- **Check in an hour:** in simulation, hold the arm level with Ki = 0, with and without the gravity term. The sag should match load / Kp.
- **Affects:** [HOLDARM](../../topics/HOLDARM.md) and VIRTUALJOINT.

## 6. Measure gear play before tuning, and lower the gain inside the gap

**Rule.** Measure play first. Tune for the motor spinning free inside the gap, not for the loaded joint. If the joint buzzes, cut the gain by about half while crossing the gap.

- **Why it works:** in the gap the motor loses the load's inertia and damping. A gain that is calm under load can be unstable there. The motor then bounces between tooth faces, a steady buzz called a limit cycle.
- **Evidence, measured:** halving the gain across a zone slightly wider than the gap gave up to 70% more buzz-free stiffness on a geared actuator held by a hand.
- **A rough ceiling for slow loops:** stiffness ≈ 4·Fc / (π·δ). Fc is friction torque and δ is the play to one side of centre, both at the same shaft. Example: 1 N·m and 0.01 rad give 127 N·m/rad.
- **When it fails:** the ceiling holds only with long delay and a gear much stiffer than the result. Gain reduction needs sensors on both sides of the gear. A constant load that keeps the teeth pressed together hides the problem until the load reverses.
- **Strength:** medium. The cause is widely accepted, but the 70% and 50% figures come from one actuator.
- **Source:** Dills and Zinn, sections IV and V, equation 12, pages 4-6 ([PDF](https://par.nsf.gov/servlets/purl/10506237)).
- **Check in an hour:** unpowered and unloaded, lock the motor shaft and rock the output gently against a dial gauge. Play angle = movement / radius.
- **Affects:** OUTPUTLOOP and the 2 to 30 mrad play range in PARTS.

## 7. Never use raw encoder differences as speed

**Rule.** Filter speed before multiplying it by a gain. Set the filter time to (Kd/Kp)/N, with N between 2 and 20.

- **Why it works:** an encoder reports steps. Dividing one step by a very short time gives a large false speed. Sampling faster makes this worse, not better.
- **Size of the noise:** typical (RMS) speed error = 2π·F / (2^M·√6), for M encoder bits and F samples per second.
- **For scale:** 14 bits at 30 kHz gives 2π × 30,000 / (16,384 × 2.449) = 4.7 rad/s at the encoder. At 1 kHz it gives 0.16 rad/s.
- **When it fails:** every filter adds delay, which rule 1 charges for. In the source's simulated balancing task, the filter with the least noise did not control best. A shorter one did.
- **Strength:** strong on the cause, which is arithmetic and agrees across two sources. Medium on N, which is a textbook range.
- **Sources:** Åström and Murray, section 10.5, page 308. MERL report TR2024-088, introduction, section IV and tables I-II, simulation only ([PDF](https://merl.com/publications/docs/TR2024-088.pdf)). The report prints the same formula as F·π/(2^(M-1)·√6).
- **Check in an hour:** log reported speed with the shaft still. Compare its spread with the formula and with the filter setting.
- **Affects:** OUTPUTLOOP, which notes that our speed filter differs from the moteus one.

## 8. Stop the integral whenever any limit is active

**Rule.** When voltage, current, torque or speed hits a limit, stop the integral or feed the clipped amount back into it. Do this in every loop that has an integral.

- **Why it works:** at a limit, more request produces no more output. The integral keeps growing anyway. When the limit clears, the stored request causes a large overshoot. This is called windup.
- **When it fails:** the outer loop must be told that an inner loop is limited. Protecting only the inner loop leaves the outer one winding up. Too strong a feedback lets noise reset the integral.
- **Also reset on every change of state:** a joint held by its brake is also "at a limit". Clear the integral before the drive takes the load back. This extension is our reasoning, not the source's.
- **Strength:** strong. Standard in textbooks, with example code.
- **Sources:** Åström and Murray, section 10.4, pages 306-307, and the program in section 10.5. *Modern Robotics*, page 425.
- **Check in an hour:** in simulation, block the joint for 2 s with a low torque limit, then release it. The overshoot should be about the same as after a 0.2 s block.
- **Affects:** [RECOVER](../../topics/RECOVER.md) and the restart steps of the stop board.

## 9. Compensate less friction than you measured

**Rule.** Start friction feed-forward near half the measured value. Measure friction cold and warm. Switch the integral off for very small position errors.

- **Why it works:** too little compensation leaves a smaller version of the old error. Too much pushes the joint as it reverses, giving an error in the opposite direction.
- **Evidence:** in simulation, compensation 50% too high caused large errors after each reversal. On an industrial robot joint, friction fell about 33% at high speed as it warmed up. So a value that is right when cold can be about 1 / 0.67 = 1.5 times too high when warm.
- **Hunting:** with an integral and sticky friction, a joint can jump back and forth across its target forever. A small dead zone on the integral stops this and costs a small position error.
- **When it fails:** near zero speed the sign of friction is uncertain, so a plain sign(speed) term chatters. Load may change friction too. Good speed measurement is needed (rule 7).
- **Strength:** medium. The direction is well supported. "Near half" is our starting suggestion, not a published optimum. The 33% is one joint of one robot.
- **Sources:** Olsson, *Control Systems with Friction*, thesis 1996, example 4.2 (page 77), section 5.2 (page 123), figure 5.22 and section 5.8 ([PDF](https://lup.lub.lu.se/search/files/4768278/8840259.pdf)). Simoni and others, joint friction and temperature, section 3, PDF page 5 ([PDF](https://iris.unibs.it/bitstream/11379/501447/4/MAIN_robotica.pdf)).
- **Check in an hour:** in simulation, set true friction to 0.67 of the compensated value and reverse slowly. Look for a push in the direction of motion.
- **Affects:** the friction range in PARTS. Consider making friction fall with temperature within a run.

## 10. Give each command a number and a deadline

**Rule.** Every command carries a counter. The receiver restarts its timer only for a new number, and goes to a chosen safe action when the timer runs out.

- **Why it works:** a timer alone detects silence. It does not detect a stuck sender that repeats its last command. A counter alone does not detect silence. The two together do both.

| Error | Counter | Timer | Sender ID | Checksum |
|---|---|---|---|---|
| Lost message | yes | yes | | |
| Repeated message | yes | yes | | |
| Wrong order | yes | | | |
| Too late | | yes | | |
| Wrong address | | | yes | |
| Corrupted | | | | yes |

The table is simplified: the source also lists insertion (counter) and masquerade (counter, ID and checksum).

- **Choosing the deadline:** no source opened gives a universal number. Work backwards: allowed fall time, minus brake closing time, minus detection and wiring delays. Our joint's brake alone takes 24 to 32 ms.
- **For scale:** the moteus source we hold defaults to 0.1 s, then commands zero speed. In 0.1 s an unsupported load falls ½ × 9.81 × 0.1² = 49 mm.
- **When it fails:** a counter made by a separate task can keep counting while the control task is frozen. Generate it inside the control calculation. A counter also cannot show that a fresh command is sensible.
- **Strength:** strong. The error list and the behaviour come from a published safety protocol built on IEC 61784-3. In its receiver, a reply whose number has not changed is not accepted, the timer keeps running, and expiry switches to safe values. It can also require a person to acknowledge before normal values return. IEC 61784-3 itself is paid and was not read.
- **Sources:** OPC UA Safety, Part 15, section 5.3, table of measures ([page](https://reference.opcfoundation.org/Safety/docs/5.3)), and section 7.2.2.5, states S14 and S17, transition T18 ([page](https://reference.opcfoundation.org/specs/OPC-10000-15/7.2.2.5)). Both pages were read through an automatic page reader, not line by line. Code reading: `moteus/fw/bldc_servo_structs.h`, `default_timeout_s` and `timeout_mode`, in our vendor copy.
- **Check in an hour:** against a simulated drive, repeat one valid message forever. If the drive never times out, freshness must be checked elsewhere.
- **Affects:** [WATCHDOG](../../topics/WATCHDOG.md) and [STOPBOARD](../../topics/STOPBOARD.md).

## Rules rejected, and why

- **"After a lost message, always hold the last command" and "always go to zero".** Neither wins in general. A peer-reviewed comparison shows cases each way, even for very simple systems ([Schenato 2009, conclusion](https://www.dei.unipd.it/~schenato/PAPERS/TAC_paper_holdVszero_v3.pdf)). Choose per joint: zero torque drops a loaded arm. That paper also assumes random single losses, not a dead sender.
- **"Sample faster and speed control improves."** Faster sampling cuts delay but amplifies encoder steps (rule 7). It helps only with a suitable filter.
- **"Remove all steady error with integral gain."** With sticky friction this can cause endless hunting (rule 9), and gravity is better handled by rule 5.
- **"Keep load inertia within a fixed ratio of motor inertia."** One paper finds that plain speed control works well for load-to-motor inertia ratios of about 1 to 4, for one flexible-shaft model ([Goubej and Schlegel 2014](https://skoge.folk.ntnu.no/prost/proceedings/ifac2014/media/files/1006.pdf)). It is useful background, but our rotor inertia is an estimate and joint play is not in that model.
- **"Damping gain must exceed half of stiffness times sample time."** This well-known touch-device rule was not included. The original paper and the book chapter could not be opened.
- **"Tune by raising the gain until it oscillates, then halve it."** Folklore here: no opened source supported the factor for a geared joint. It also makes a loaded joint oscillate on purpose.
- **"Use full computed-torque control from the start."** The textbook offers gravity compensation plus simple feedback when motion is slow or the model is poor. Start there.

## Gaps

- **State machines:** the only evidence opened is the receiver in rule 10. No general rule with a number was found in the papers. The searches aimed mostly at loops and messages, so this does not prove that none exists.
- **Command deadlines for robot joints:** the searches found no published recommended value.
- **Friction of small planetary gears against temperature:** the 33% figure is from a large industrial robot. None was found for our gear type.

## Experiment cards

**Card 1: warm friction.** Question: does friction compensation tuned cold misbehave when warm? Why: friction fell by a third in one measured robot. Method: in the joint model, lower friction to 0.67 of nominal while compensation stays fixed at 50%, 80% and 100%. Expected by hand: true friction 0.67; 50% still under-compensates, while 80% and 100% push by 0.13 and 0.33 of nominal. Would change our minds: no visible reversal error at 100%. Load: light. Priority: medium.

**Card 2: repeated command.** Question: does the drive's timeout notice a sender that repeats one frame? Why: rule 10. Method: replay one valid frame at the normal rate to the emulated drive. Expected: no timeout, because our partial code reading saw no counter check; this is not confirmed. Would change our minds: a timeout within 0.1 s. Load: light if the existing emulator is used. Priority: high.
