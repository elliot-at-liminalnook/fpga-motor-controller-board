# Audit: which sensing, calibration and precision simulations told us something new?

*The checks and experiment cards on this page are ideas, not approved bench procedures. Do none with motor power until its procedure is approved.*

**Of 29 studies, 15 had a main result that was already known or fits in a short hand sum. 13 were worth checking on our design. One was genuinely new, and it is about our own test program.**

- **What the simulations did well:** they put numbers on our own parts and caught mistakes in our own rules.
- **What they did badly:** they rediscovered textbook limits. Several pages contain the hand sum that would have settled the question, but it was done after the simulation.
- **The biggest saving:** do a two-line error sum with the *recommended* motor before any large run. That alone would have exposed the bad limit in FALSESTOP and the noisy monitor in REVEINJOINT.
- **What no simulation can settle:** the current noise of a real moteus c1. The finger drive choice waits for it.

Written 2026-12-23. All project results are **our simulation** unless marked. Nothing was built or measured by us.

**How far this audit goes.** I read the main parts of each topic page and the opening and key tables of each Revision E page, not every line. I ran nothing. Brake, stop, fault, landing-force, cost and power-stage studies are mostly left to the other audits. "Known" means that the *principle* was available. It does not mean our number was.

## Words

- **Already known:** a source we opened, or a hand sum shown here, gives the main result.
- **Worth checking:** the principle is known, but our design needed its own number.
- **Genuinely new:** we found neither a source nor a sum. Our search was short, so this is a weak claim.
- **Electrical angle:** shaft angle times the motor's pairs of magnets.
- **Backlash (play):** how far the output turns before gear teeth touch.
- **RMS:** a typical size of something that wobbles.
- **ppm:** parts per million. 1,000 ppm is 0.1%.

## Topic studies

| Study | Main result | Verdict | Decision it changed | Cheaper route |
|---|---|---|---|---|
| [REALITY](../../topics/REALITY.md) | Our joint model beat a straight line 3 to 5 times on a real walking robot, but only tied a regression with 0.2 s of memory | **Worth checking** | We may not claim that our friction and gear equations are proven | This was the cheap route: public recordings. Include the regression rival from the start |
| [TORQUECELL](../../topics/TORQUECELL.md) | A load cell beats motor current 2 to 17 times, if its mount hardly sticks | **Already known** (sum 1) | Load cell advice for geared joints | One published test plus "sticking torque = error" |
| [FIRSTJOINT](../../topics/FIRSTJOINT.md) | Our first noise rule gave a firm wrong answer in 48 of 105 disturbed sessions | **Genuinely new**, about our own program | "Change resistors" now needs a second recording elsewhere | Record a real board with the motor still. Made-up noise only tests noise we thought of |
| [TELEMETRY](../../topics/TELEMETRY.md) | A longer recording helped, faster sampling did not | **Worth checking** (sum 2) | Recording is no reason to build a board | Log at 500 to 1,000 per second for 0.7 s and move on |
| [FALSESTOP](../../topics/FALSESTOP.md) | The winding check stopped almost every healthy arm with the recommended motors | **Worth checking**, but the failure itself fits in a sum (sum 3) | Limit is now 1.5 V plus a tenth of the speed. Calibrate the angle | Redo the error sum whenever motor or gear changes |
| [FORCESENSOR](../../topics/FORCESENSOR.md) | A stock moteus can close a force loop. The cheap cell does not fit a fingertip | **Worth checking** | Helper board, split damping, lost-contact check | Read the cell's length first: 47 mm against a 35 mm finger. Running the real firmware was worthwhile |
| [DISTURBANCE](../../topics/DISTURBANCE.md) | Software and friction limit touch sensing by motor current, not finer electronics | **Already known** (sum 4) | No custom drive for touch | Divide the torque error by the lever length |
| [OUTPUTLOOP](../../topics/OUTPUTLOOP.md) | Backlash decides first, then where damping runs | **Already known** (sum 5) | Keep damping in the drive | The maker's manual and a gap-crossing sum |
| [FASTLOOP](../../topics/FASTLOOP.md) | 60 kHz control rarely matters at the joint | **Already known** in principle | Loop rate no longer argues for custom hardware | Compare the loop with the joint's own resonance. The one exception, a 417 Hz shake, needed the run |
| [SMOOTHFINGER](../../topics/SMOOTHFINGER.md) | Coarse current steps cause wobble. A little noise or one more bit removes it | **Already known** (sum 6) | No FPGA needed for a smooth finger | The published rule, and our own earlier note. Why the FPGA path tolerates coarse steps is still unexplained |
| [FINGERS](../../topics/FINGERS.md), [SHOWDOWN](../../topics/SHOWDOWN.md) | moteus ties with Revision E while its slow current noise stays below about 6 to 8 mA | **Worth checking** | The choice now waits for one measurement | Measure one c1 before the second and third finger study |
| [QUIETFW](../../topics/QUIETFW.md), [QUIETHW](../../topics/QUIETHW.md) | Tune the force loop first. Then larger sense resistors help more than averaging | **Already known** (sum 7) | Averaging became optional. Resistors need a revised board | Noise in amps falls in step with resistance. The short-circuit trap did need its own study |
| [RIPPLE](../../topics/RIPPLE.md) | Heat is least at 11 to 50 kHz. Stock drives cover most of that | **Already known** (sum 8) | Faster switching is not a reason for custom hardware | Four loss figures and one square root |
| [REVEINJOINT](../../topics/REVEINJOINT.md) | Revision E's loop is no better than the repaired moteus. Its monitor alarms at real-board noise | **Worth checking** for the loop. The alarm fits in a sum (sum 9) | No case for building the cutoff | Do the noise sum before choosing the limit |

## Main Revision E studies

| Study | Main result | Verdict | Decision it changed | Cheaper route |
|---|---|---|---|---|
| [READOUT](../../../rev-e/READOUT.md) | One 12-bit step is 48.83 mA, almost a whole 50 mA command | **Already known** (sum 10). It is a calculation, not a simulation | Two current ranges | None cheaper |
| [CALIBRATION](../../../rev-e/CALIBRATION.md) | "Three currents add to zero" lifted passing drives from 0 to 49 of 64. Two reference readings gave 59 | **Worth checking**. That a common scale error stays invisible is plain algebra | Keep an outside current reference | State the algebra first, then test only the reference |
| [TRIM](../../../rev-e/TRIM.md) | 3.5 °C more on one shunt can spoil precision at 60 A | **Already known** (sum 11) | Watch each shunt's temperature | The page's own formula |
| [MATCHED](../../../rev-e/MATCHED.md) | Compare sensors at equal electrical speed. One motor only looked better | **Already known** (sum 12) | Corrected an unfair comparison | Work out the error's frequency first |
| [SHAPE](../../../rev-e/SHAPE.md), [VOLTAGE](../../../rev-e/VOLTAGE.md) | A calibration made at room temperature fails hot or cold. A fresh zero repairs most of it | **Already known** (sum 13) | Never reuse an old zero blindly | Drift per degree from the amplifier's data sheet |
| [RESOLUTION](../../../rev-e/RESOLUTION.md), [CLOCK](../../../rev-e/CLOCK.md) | Finer pulse timing helps steady holds before a finer converter does | **Already known** (sum 6) | Fine timer required for low-inductance motors | The published rule plus one multiplication |
| [DYNAMICS](../../../rev-e/DYNAMICS.md), [SPIN](../../../rev-e/SPIN.md) | Learned inertia and friction cut position error from 4.61° to 0.34° | **Already known** (note 14) | Learn the load before refining the motor model | Use the setting that moteus already has |
| [DELIVERED](../../../rev-e/DELIVERED.md) | Friction compensation cut error from 47% to 17% on a gear, and spoiled a direct drive | **Worth checking** | Switch compensation on per mechanism only | Expect it: adding a friction push where there is no friction *is* the error |
| [LOADED-SCALE](../../../rev-e/LOADED-SCALE.md) | A better torque calibration rescued only 4 more of 140 small changes | **Worth checking**, a useful negative result | Work on friction, not on the reference | Start with a perfect calibration. If that fails too, stop |
| [HEIGHT](../../../rev-e/HEIGHT.md) | A slow tilt correction recovers as well as a measured mounting height, 383 of 384 | **Worth checking**. The error itself is height × angular acceleration | One setup step became optional | Try the slow setting before writing an estimator |
| [PORT-HAND](../../../rev-e/PORT-HAND.md) | A zero error of 0.39 gram-force took obstacle passes from 95 of 96 to none | **Worth checking**. The size was not obvious | A visible zero check | Sweep the offset first. It outweighed sensor speed |
| [INTAKE](../../../rev-e/INTAKE.md), [QUIET](../../../rev-e/QUIET.md) | Self-checks find single faults. Six shared mistakes each fooled 84 reviews | **Worth checking**. That two copies of one mistake agree is plain logic | Independent check of direction and scale | List shared inputs on paper, then simulate only the rest |
| [SETTLING](../../../rev-e/SETTLING.md) | 2 ms of delay was stable, 3 ms was not | **Already known** (sum 15) | Local response with a maximum age | Phase sum at the known resonance |
| [LAND-CHECK](../../../rev-e/LAND-CHECK.md) | One prediction must miss one of two legs by 9.088 A | **Already known**: half of the 18.176 A gap | The checker needs local measurements | The sum is the proof. The runs only supplied the gap |
| [RACK-STOP](../../../rev-e/RACK-STOP.md) | Unsupported legs always run out of travel. A catch at 2 ms saved 148 of 160, at 30 ms 4 | **Worth checking**. The first half is just gravity | Support is part of the job | 8 kg × 9.81 ÷ 4,000 N/m = 19.6 mm. With 46 mm used, that passes the 65 mm limit |

## The proofs

### 1. Load cell against motor current

A public test compared both on one geared motor with a lever arm. RMS error was 0.0317 N·m for the torque sensor and 0.1638 N·m from current, **5.2 times** worse ([arXiv 2510.10843](https://arxiv.org/html/2510.10843), section V-B, measured).

The mount result is a sum as well. The sensor cannot see torque held by a sticking bearing, so the error is about the sticking torque:

| Sticking torque | Our simulated error |
|---:|---:|
| 0.35 N·m | 0.31 N·m |
| 0.52 N·m | 0.44 N·m |
| 0.69 N·m | 0.58 N·m |
| 1.4 N·m | 1.11 N·m |

The ratio is 0.79 to 0.89 throughout. **Still useful:** the page's quick bench check, 90 g hung 200 mm out.

### 2. Longer recording or faster sampling

A machine vibration study compared both for one classifier ([arXiv 2108.07017](https://ar5iv.labs.arxiv.org/html/2108.07017), sections 3, 4.1 and 4.2, measured data):

- Shortening the window from 5 s to 0.1 s raised its error from 0.0041 to 0.044.
- Slowing sampling from 50 kHz to 1 kHz raised it from 0.0041 to 0.0084.

So the window mattered more there, but **rate was not free**. Those are rotating machines, not robot joints. That is why this study stays "worth checking". Part of our own gain came from pressing the button late, as the page says.

### 3. Why the winding check stopped healthy arms

A crooked angle sensor makes a voltage error of about (angle error in radians) × (electrical speed). Take the 0.8° the page quotes for an uncorrected AS5047P. The old limit was 150 electrical rad/s.

| | First arm | Recommended arm |
|---|---:|---:|
| Pole pairs × gear | 7 × 8 = 56 | 21 × 14 = 294 |
| Electrical angle error | 0.8° × 7 = 5.6° = 0.098 rad | 0.8° × 21 = 16.8° = 0.293 rad |
| Electrical speed that fills the limit | 150 ÷ 0.098 = 1,530 rad/s | 150 ÷ 0.293 = 512 rad/s |
| Joint speed that fills it | 1,530 ÷ 56 = **27 rad/s** | 512 ÷ 294 = **1.7 rad/s** |

The margin shrinks 16 times: 3 times from the angle, 5.25 times from the speed. **No simulation is needed to reject the old limit.** Choosing the new one, with resistance, inductance and learning all wrong at once, did deserve a run.

### 4. Feeling a push through motor current

A UR10e study found model identification the most important step and the choice of observer secondary ([PMC7805958](https://pmc.ncbi.nlm.nih.gov/articles/PMC7805958), sections 3.3, 3.4 and 4, measured). Its torque prediction still erred by about 0.46 to 4.16 N·m RMS per joint (section 3.2).

Our own sum: smallest push = torque error from current ÷ lever length. The errors are TORQUECELL's, moving where given.

| Joint | Sum | DISTURBANCE simulated |
|---|---:|---:|
| Geared arm | 0.54 N·m ÷ 0.4 m = 1.35 N | 1.4 N |
| Geared finger | 0.075 N·m ÷ 0.035 m = 2.1 N | 1.0 N |
| Heavy leg | 0.44 N·m ÷ 0.4 m = 1.1 N | 5.7 N |

**The sum works for the arm, is 2 times off for the finger and fails for the leg.** There gear springiness rules, which the sum leaves out. The two studies also use different motions, so the close match on the arm is partly luck.

### 5. Backlash, delay and where damping runs

- **Maker's manual.** The moteus guide says torque control from outside has roughly 15 times less bandwidth than the controller inside the drive (`docs/guides/control-modes.md`, lines 229–234, [vendor source](https://github.com/mjbots/moteus/blob/main/docs/guides/control-modes.md)). That is the page's second result.
- **Paper, 1987.** Eppinger and Seering show that a force sensor placed beyond a flexible part limits the stable gain ([IEEE Control Systems Magazine](https://www.diag.uniroma1.it/deluca/rob2/ForceControl_EppingerSeering.pdf), "Include Robot Dynamics" and "Conclusion"). They also name joint backlash as a possible cause of limit cycles, meaning steady self-made shaking.
- **Gap sum.** Time to cross the play from rest is √(2 × gap × inertia ÷ torque). TORQUECELL's heavy joint gives a rotor inertia of about 0.02 kg·m² seen at the output (0.25 N·m ÷ 100 rad/s² × 8). We assume the same joint here.
  - 0.33° is 0.00576 rad. At 1.9 N·m: √(2 × 0.00576 × 0.02 ÷ 1.9) = **11 ms**.
  - Half a cycle at 20 Hz is 25 ms. So 44% of it is lost in the gap, before any braking on the far side.
  - A tenth of the play takes √10 = 3.2 times less. Our simulated error fell 4.3 times, from 47% to 11%.

### 6. Current steps and pulse steps

A digital loop can shake between two steps when its output moves in coarser steps than its sensor. The published condition is that the output step must be finer than the sensor step. One extra bit is usually enough. Small deliberate changes, called dither, also work ([Peterchev, UC Berkeley EECS-2006-22](https://www2.eecs.berkeley.edu/Pubs/TechRpts/2006/EECS-2006-22.pdf), printed pages 63–66, equation 3.3 and section 3.6). It was derived for voltage converters, so for a motor it guides rather than proves.

- **RESOLUTION:** two edges × 5.95 ns × 37.8 V ÷ 9.9 µH = **45 mA** per timer step, against an allowed band of ±20 mA. Four times finer gives 11 mA. The sum predicts the winner.
- **CLOCK:** 42 V × 20 ns ÷ 10 µH = **84 mA**. Coarse timing must fail on such motors.
- **SMOOTHFINGER:** one sensor step is 4.883 mA, and 1 gram-force needs 1.716 mA. So one step is 2.85 gram-force. One more bit, or noise that spreads readings over two steps, is the textbook cure. The page admits that our own earlier note already had this.

### 7. Larger sense resistors

A resistor 10 times larger gives 10 times the signal per ampere. The same amplifier noise is then 10 times fewer milliamps. The page's own estimate follows this exactly: 14–21 mA becomes 1.4–2.1 mA.

The maker says it too. For high-resistance motors, the default resistors are "too small for accurate current sensing" (`docs/reference/configuration.md`, lines 113–122, [vendor source](https://github.com/mjbots/moteus/blob/main/docs/reference/configuration.md)).

**What the simulations added:** a stronger force loop can make the change unnecessary on soft objects, and bare larger resistors are unsafe in a short circuit.

### 8. Best switching rate

Ripple heat falls roughly with rate. Switching heat rises with it. From two rows of the page's own M8325s table:

- Motor: 11.5 W at 15 kHz and 5.3 W at 60 kHz fit 3.2 + 124 ÷ rate.
- Drive: 6.8 W and 30.2 W give 0.52 W per kHz.
- Best rate = √(124 ÷ 0.52) = **15 kHz**. The study found 14 kHz.

The curve is flat near its lowest point, so exact optimisation buys little. The small ironless motor was worth its own runs, because control delay decides there.

### 9. The monitor that cried wolf

One rule allows the three currents to add up to 0.293 A, averaged over 12 readings. Noise in that sum is √3 ÷ √12 = **half** the noise of one reading.

| Noise of one reading | Noise in the sum | Limit ÷ noise |
|---:|---:|---:|
| 0.04 A, assumed | 0.02 A | 14.6 |
| 0.36 A, the maker's figure for x1 | 0.18 A | **1.6** |

A limit only 1.6 times the noise trips constantly. The page shows this sum, but as a check after the runs.

### 10. One converter step

3.3 V ÷ (4,096 × 50 × 0.66 × 0.0005 Ω) = **48.83 mA**. This matches the page.

### 11. Shunt temperature

The page's formula gives error = gain difference × current ÷ (3√2). For 10 mA at 60 A: 0.010 × 4.243 ÷ 60 = 707 ppm. A 100 ppm/°C shunt gets there after **7.1 °C**, with no other error present. With other errors using half the budget, 3.5 °C is enough. The simulation found failures at 3.5 °C.

That a gain mismatch makes a disturbance at twice the electrical frequency, and a zero error one at the same frequency, is long published ([motor drive paper abstract](https://koreascience.kr/article/JAKO200516610480188.page?lang=ko); [2025 paper abstract](https://koreascience.kr/article/JAKO202505039656233.page)). We read abstracts only.

### 12. The motor that only looked better

A zero error repeats once per electrical turn. The score counted errors up to 100 Hz. So the error should be counted at 100 electrical Hz and vanish at 120. The page shows **17.31 mA at 100 Hz and 1.03 mA at 120 Hz**.

### 13. Old zeros

READOUT lists 9.33 mA of worst-case drift for a 35 °C change, from the amplifier's data sheet. The precision target is 10 mA. Drift alone nearly fills it, so an old zero cannot be trusted.

### 14. Learned inertia

moteus already has `servo.inertia_feedforward`: extra torque equal to planned acceleration times inertia (`docs/reference/configuration.md`, lines 100–110, link above). The principle is standard. Our 13.6 times gain (4.61° ÷ 0.34°) belongs to our simulated motors. We opened no measured figure that supports a gain that large.

### 15. Two or three milliseconds

Shaking grows when total lag reaches about a quarter turn (90°) at the resonance. The page gives about 73 Hz and a 1.5 ms response.

- The 1.5 ms response uses atan(2π × 73 × 0.0015) = 34.5°.
- The remaining 55.5° equals 55.5 ÷ (360 × 73) = **2.1 ms** of delay.

The simulation was stable at 2 ms and unstable at 3 ms. The sum ignores natural damping, which helps, and the 1 ms update step, which hurts.

### REALITY: the memory result was published in 2019

The ANYmal actuator network predicts torque from the current state plus states 0.01 and 0.02 s earlier. Its error was 0.740 N·m, against 3.55 for an ideal actuator model, **4.8 times** less. On test data it was 0.966 against 5.74 N·m ([arXiv 1901.08652](https://arxiv.org/pdf/1901.08652), "Modeling the actuation", measured). A later cycloidal-gear study found the same direction. A network with 30 past steps erred by 0.97 N·m and a baseline with 3 steps by 2.46, although the two networks also differ in type ([arXiv 2410.16591](https://arxiv.org/html/2410.16591v2), Table III).

Our 3 to 5 times is the same story on a later robot of the same family. The new part is the honest negative: our equations did no better than plain memory.

## What to do differently

1. **Write the hand sum before the run.** State the expected answer and what would change your mind. If the sum has a margin over 3 times either way, skip the run.
2. **Redo error sums when a part changes.** Limits set for one motor do not carry over to another.
3. **Give every model a dumb rival** that has the same inputs and the same memory.
4. **Test "perfect" first.** If a perfect sensor does not help, stop improving the sensor. LOADED-SCALE and DISTURBANCE both show this.
5. **Read the vendor manual first.** Three answers here were in moteus's own documents.
6. **Stop simulating at an unmeasured input.** Several finger studies turn on one number nobody has measured.

## Candidate rules for the guide

| # | Rule | Why it works | When it fails | Strength | Source | Check in under an hour |
|---|---|---|---|---|---|---|
| P1 | Make one output step finer than one sensor step, by at least one bit | Otherwise the loop hunts between two steps | Noise or ripple may already hide the steps | Medium for motors, strong for converters | Peterchev, eq. 3.3, printed p. 65 | Multiply supply × timer step ÷ inductance and compare with one current step |
| P2 | Multiply angle error by pole pairs before judging an angle sensor. 0.8° on 21 pole pairs is 17° | The motor sees electrical angle | A correction table removes the repeating part | Strong, it is geometry | Sum 3 | One multiplication |
| P3 | Do not trust motor current for small output torque behind gears. Expect about 5 times the error of a torque sensor | Gear friction hides in the current | Low-friction drives, large steady loads | Medium: one direct test, and our simulation agrees | arXiv 2510.10843, V-B | Hang known weights on a lever, approach from both directions |
| P4 | Keep damping inside the drive. Torque control over the bus has about 15 times less bandwidth | Delay turns damping into shaking | Slow, soft or steadily loaded jobs | Medium: maker's statement, theory agrees | moteus control-modes guide | Compare a step with damping inside and outside, unloaded and guarded |
| P5 | Fit about 20 ms or more of history when predicting joint torque from motor signals | The rotor and gear store motion | Drives with a torque sensor in the loop follow their command | Strong: two robot studies and our test | arXiv 1901.08652; arXiv 2410.16591 | Fit a regression with and without past samples on any public log |
| P6 | Set an alarm at least 5 times above the *measured* noise of the quantity it tests | Near 1.6 times, chance trips it many times a second | Slow drift and wrong motor values need extra room | Medium: standard statistics, factor 5 is our choice | Sum 9 | Record at rest, take RMS, divide |
| P7 | Improve the collision model before the detector or sensor | Model error, mainly friction, sets the alarm limit | Low-friction cable joints, where current noise counts | Strong: measured on a UR10e, and our simulation agrees | PMC7805958, sections 3.4 and 4 | Compare predicted and recorded torque on one free motion |

## Experiment cards

**Card 1. How noisy is a real c1?**
- *Why:* it settles the finger drive choice and whether larger resistors matter.
- *Method:* the recording in [FIRSTJOINT](../../topics/FIRSTJOINT.md), motor still, two places.
- *Expected by hand:* 14 to 48 mA per reading. The slow part is unknown.
- *Would change our minds:* slow noise clearly above 8 mA favours a revised board. Clearly below 5.4 mA ends the question for the default job mix.
- *Load:* hardware. *Priority:* high.

**Card 2. How much angle error is left after moteus's correction table?**
- *Why:* FALSESTOP needs about 0.25° at the shaft, and we found no published figure.
- *Method:* turn an unloaded, guarded motor slowly in both directions against a better reference encoder.
- *Expected by hand:* below 0.8°, the uncorrected figure. How far below is unknown.
- *Would change our minds:* 0.4° or more. In simulation the check then stops healthy arms.
- *Load:* hardware. *Priority:* high.

**Card 3. Does the monitor work with limits scaled to real noise?**
- *Why:* it is the only part of Revision E that helped its own loop.
- *Method:* set the current-sum limit to 5 × 0.18 = 0.9 A, then replay the stored faults at 0.36 A noise.
- *Expected by hand:* the noise alarms from this rule nearly vanish. Current faults below about 0.9 A go unseen. Other rules may still alarm.
- *Would change our minds:* it still catches the wrong-reading faults without stopping healthy runs.
- *Load:* heavy. *Priority:* low, unless Revision E goes on.

## What we could not verify

- The original 1998 paper on current measurement errors and the 2002 survey on backlash control did not open. We cite neither as proof.
- For lost contact in force control we found no source that states the runaway directly.
- For HEIGHT and DELIVERED the "expected" part is our own reasoning, not a source.
- We found no published current noise for the c1. We searched the maker's documents on this computer and ran one web search.
