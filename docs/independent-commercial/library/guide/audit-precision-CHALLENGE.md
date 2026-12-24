# Challenge: were the precision audit's labels right?

**Mostly. Of its 29 rows I agree with 23, change 4 and split 2. Nothing is left under "genuinely new".** After splitting there are 31 entries: 14 already known and 17 worth checking.

- **The labels are better than their proofs.** Five labels I keep rest on a wrong or circular proof. I replace each one below.
- **One proposed rule is unsafe to copy.** An alarm limit of 5 times the noise still false-alarms about every 29 seconds if it is tested 60,000 times a second.
- **One row states the wrong cause.** In VOLTAGE, a fresh zero did *not* repair the hot and cold failures. The gains had drifted.
- **The audit skipped two studies that use real measured data.** They deserve more weight than most of the simulations it covers.

Written 2026-12-23 by a second auditor, from [audit-precision](audit-precision.md). Project results are **our simulation** unless marked. I ran nothing. I read the main tables of most topic pages, but only the opening parts of FINGERS, SHOWDOWN, FORCESENSOR, QUIETHW, TELEMETRY and the Revision E pages.

**Words.** *Known*: a source or a short hand sum gives the main result. *Worth checking*: the principle is known, but our design needed its own number. *Sigma*: the typical size (RMS) of random noise. *Electrical speed*: shaft speed times the motor's pairs of magnets.

## Every row

| Study | Audit | Mine | Why |
|---|---|---|---|
| [REALITY](../../topics/REALITY.md) | Worth checking | Agree | The gain from memory was published in 2019. That our equations only tie with a regression is our own result |
| [TORQUECELL](../../topics/TORQUECELL.md) | Known | Agree, weaker proof | See note 1 |
| [FIRSTJOINT](../../topics/FIRSTJOINT.md) | Genuinely new | **Worth checking** | See note 2 |
| [TELEMETRY](../../topics/TELEMETRY.md) | Worth checking | Agree | The outside study is misdescribed, note 3 |
| [FALSESTOP](../../topics/FALSESTOP.md) | Worth checking | Agree, proof replaced | The audit's sum explains a different failure, note 4 |
| [FORCESENSOR](../../topics/FORCESENSOR.md) | Worth checking | Agree | It ran the maker's real firmware. 47 mm against 35 mm needed no run |
| [DISTURBANCE](../../topics/DISTURBANCE.md) | Known | **Worth checking** | The audit's own sum fails on two of three joints, note 5 |
| [OUTPUTLOOP](../../topics/OUTPUTLOOP.md) | Known | Agree, stronger source | A 2015 paper has the damping result, note 6 |
| [FASTLOOP](../../topics/FASTLOOP.md) | Known | Agree, proof supplied | The audit gave no sum, note 7 |
| [SMOOTHFINGER](../../topics/SMOOTHFINGER.md) | Known | Agree, proof replaced | The cited rule is about the other side of the loop, note 8 |
| [FINGERS](../../topics/FINGERS.md), [SHOWDOWN](../../topics/SHOWDOWN.md) | Worth checking | Agree | The limit of 6 to 8 mA comes from our own jobs and noise |
| [QUIETFW](../../topics/QUIETFW.md), [QUIETHW](../../topics/QUIETHW.md) | Known | **Split** | QUIETHW known. QUIETFW worth checking, note 9 |
| [RIPPLE](../../topics/RIPPLE.md) | Known | **Split** | Ordinary motors known. The ironless motor worth checking, note 10 |
| [REVEINJOINT](../../topics/REVEINJOINT.md) | Worth checking | Agree | The noise sum is right. The rule drawn from it is not, note 11 |
| [READOUT](../../../rev-e/READOUT.md) | Known | Agree | 3.3 ÷ (4,096 × 50 × 0.66 × 0.0005) = 48.83 mA, redone |
| [CALIBRATION](../../../rev-e/CALIBRATION.md) | Worth checking | Agree | 49 and 59 of 64 are the development group. New units gave 40 and 53. Quote those |
| [TRIM](../../../rev-e/TRIM.md) | Known | Agree | 707 ppm ÷ 100 ppm/°C = 7.07 °C, redone. The audit left out its best warning, note 12 |
| [MATCHED](../../../rev-e/MATCHED.md) | Known | Agree | The score stops at 100 Hz, so an error at 120 Hz drops out |
| [SHAPE](../../../rev-e/SHAPE.md), [VOLTAGE](../../../rev-e/VOLTAGE.md) | Known | Agree, **wrong cause for VOLTAGE** | Note 13 |
| [RESOLUTION](../../../rev-e/RESOLUTION.md), [CLOCK](../../../rev-e/CLOCK.md) | Known | Agree | Here the published rule does fit, note 8 |
| [DYNAMICS](../../../rev-e/DYNAMICS.md), [SPIN](../../../rev-e/SPIN.md) | Known | Agree, low confidence | The principle is a stock moteus setting. Neither of us opened a measured size for the gain |
| [DELIVERED](../../../rev-e/DELIVERED.md) | Worth checking | Agree | The audit omits that the same correction stopped the geared finger on its displacement check |
| [LOADED-SCALE](../../../rev-e/LOADED-SCALE.md) | Worth checking | Agree | 67 to 71 of 140, and a perfect calibration also gave 71 |
| [HEIGHT](../../../rev-e/HEIGHT.md) | Worth checking | Agree, claim too strong | Note 14 |
| [PORT-HAND](../../../rev-e/PORT-HAND.md) | Worth checking | **Known** | A one-line sum predicts total failure, note 15 |
| [INTAKE](../../../rev-e/INTAKE.md), [QUIET](../../../rev-e/QUIET.md) | Worth checking | Agree | The useful number is QUIET's: 42 of 96 moving shafts passed the travel limit before the refusal |
| [SETTLING](../../../rev-e/SETTLING.md) | Known | Agree, proof improved | The audit took its frequency from the simulation. Note 16 does not |
| [LAND-CHECK](../../../rev-e/LAND-CHECK.md) | Known | **Worth checking** | The audit judged a side result, note 17 |
| [RACK-STOP](../../../rev-e/RACK-STOP.md) | Worth checking | Agree | Its sum has only 0.6 mm of margin, note 18 |

## The notes

### 1. TORQUECELL: right label, less independent proof

- The paper does report 0.0317 and 0.1638 N·m ([arXiv 2510.10843](https://arxiv.org/html/2510.10843), section V-B, measured). That is 5.2 times.
- The test hung weights of 0.1 to 1 kg on a lever. It appears to be static, and covers roughly 0 to 2 N·m. It does not show the moving case.
- TORQUECELL already cites this paper, and says that two published tests set its sensor model. So the match is partly built in.
- The bearing sum stands. With error about 0.85 × sticking torque, the sensor loses to 0.44 N·m from current at 0.44 ÷ 0.85 = **0.52 N·m**. The page found about 0.5.

### 2. FIRSTJOINT: a bug in our program is not new knowledge

The study found that our noise rule gave a firm wrong answer in 48 of 105 disturbed sessions. That is a useful test of our own code. The lesson, that a test written by the rule's author misses what the author did not think of, is general testing practice. I did not open a source for it, so this is my judgement. "Worth checking" fits better, because the numbers describe only our program.

### 3. TELEMETRY: the outside numbers are not classification errors

The audit quotes 0.0041, 0.0084 and 0.044 as error. They are **mean absolute errors** for one classifier, CatBoost ([arXiv 2108.07017](https://ar5iv.labs.arxiv.org/html/2108.07017), Table 7, measured data). One minus the accuracy in Table 6 gives:

| Recording | CatBoost | Logistic regression |
|---|---:|---:|
| 5 s at 50 kHz | 0.01 | 0.00 |
| 5 s at 1 kHz | 0.00 | 0.01 |
| 0.1 s at 50 kHz | 0.10 | 0.07 |

So by accuracy, slower sampling cost almost nothing, and a short window cost 7 to 9 points. This supports our result *more* than the audit said. The authors base their own conclusions on the absolute errors. The machines are still not robot joints.

### 4. FALSESTOP: resistance fills the old limit before the angle does

The audit used 0.8° of angle error. The study's main table assumed **0.05 electrical radians**, about 0.14° at the shaft. At that value the old limit fills only at 150 ÷ 0.05 = 3,000 electrical rad/s, or 3,000 ÷ 294 = 10 rad/s at the elbow. So the audit's sum does not explain the 604 to 665 false stops in that table.

This sum does. Magnet strength is torque per ampere ÷ (1.5 × pole pairs). The motor values are those in the study's code.

| | First arm, elbow | Recommended arm, elbow (be8108) |
|---|---:|---:|
| Magnet strength | 0.05 ÷ 10.5 = 4.76 mV·s | 0.0615 ÷ 31.5 = 1.95 mV·s |
| Old limit in volts, 150 × that | 0.71 V | **0.29 V** |
| Resistance × peak current | 0.100 Ω × 30 A = 3.0 V | 0.091 Ω × 20 A = 1.82 V |
| Voltage error at the maker's 18% spread in resistance | 0.54 V, 76% of the limit | **0.33 V, 112% of the limit** |

An ordinary resistance error alone uses the whole limit at peak current. A winding 23% more resistive when hot adds 0.42 V. The new limit of 1.5 V leaves room for both. The label stays, because choosing the new limit needed several errors at once.

The 0.8° case is still a real danger. At 0.3 electrical radians the study counts 235 false stops per branch even with the *new* limit.

### 5. DISTURBANCE: the sum does not give the result

The audit's sum is 2 times off on the geared finger and 5 times off on the leg. By its own definition that is not "known".

- On the leg, gear springiness set the limit. Allowing for it moved the result from 14 to 5.7 N.
- "Finer electronics do not matter" is also not general. On the cable finger, three times more noise raised the smallest push from 0.19 to 0.30 N.
- The principle is published: on a UR10e, identifying the model mattered more than the choice of observer ([PMC7805958](https://pmc.ncbi.nlm.nih.gov/articles/PMC7805958), section 4, measured). It gives no smallest push in newtons.

### 6. OUTPUTLOOP: the audit missed the best source

**The "damping belongs in the drive" result was published, with hardware, by 2015.** Zhao and others show that delay in damping feedback hurts stability far more than delay in stiffness feedback ([arXiv 1501.02854](https://ar5iv.labs.arxiv.org/html/1501.02854), sections III-C, IV and V-A).

- They compared 1 ms and 15 ms of delay on a real linear actuator.
- Late stiffness feedback was tolerated. With late damping the actuator became uncontrollable at their 12 Hz setting.
- With damping delay held at 2 ms, raising stiffness delay from 2 to 30 ms only doubled the position error, 0.0182 to 0.0360 rad (section V-B).

The audit's gap sum mixes two test rows. The 47% and 11% errors belong to ±1.9 N·m at **10 Hz**, not 20 Hz. Half a cycle is then 50 ms. Torque also starts from zero at each reversal, so the crossing time is the cube root of 6 × inertia × gap ÷ (peak torque × 2π × frequency):

∛(6 × 0.02 × 0.00576 ÷ (1.9 × 62.8)) = **18 ms, or 36% of the half cycle**.

A tenth of the play gives ∛10 = 2.2 times less. The simulation gave 4.3 times. So the sum gets the direction and rough size, not the ratio.

### 7. FASTLOOP: the missing sum

Above its contact frequency, a joint passes on a share of about 1 ÷ ((f ÷ f₀)² − 1) of a torque error. For the 417 Hz shake on a hard wall:

- Finger at 196 Hz: 1 ÷ (4.53 − 1) = **28%**. The loop can matter.
- Planetary joint at 24 Hz: 1 ÷ (302 − 1) = **0.3%**. It cannot.

Both match the page's own table. The label stands.

### 8. SMOOTHFINGER: the cited rule points at the wrong part

The published rule says the *output* step must be finer than the *sensor* step ([Peterchev, EECS-2006-22](https://www2.eecs.berkeley.edu/Pubs/TechRpts/2006/EECS-2006-22.pdf), equation 3.3). Its extra bit goes to the pulse timer.

- **SMOOTHFINGER had the opposite fault.** The current *reading* was too coarse. The page tried finer pulses, and the score stayed within the 0.77 to 1.19 gf group. One more bit in the reading fixed it.
- **The right source is about averaging readings.** ST says averaging adds resolution only if the input carries roughly white noise of at least 1 step. Otherwise every sample gives the same code ([AN5537 Rev 2](https://www.st.com/resource/en/application_note/an5537-how-to-use-adc-oversampling-techniques-to-improve-signaltonoise-ratio-on-stm32-mcus-stmicroelectronics.pdf), section 3.1, printed page 7).
- That is this study's mechanism: seven noiseless readings all rounded the same way. Our run already improved with 0.5 step of noise.
- **RESOLUTION fits the published rule well.** The timer step was 45.5 mA against a sensor step of 48.8 mA, so almost equal. One bit finer raised passes from 25 to 38 of 48. An ideal 16-bit sensor gave 26.

### 9. QUIET: two studies, two labels

- **QUIETHW is known.** Ten times the resistance gives ten times the signal, so the same amplifier noise is a tenth of the current.
- **QUIETFW is not.** Its headline is "retune the force loop first". The audit gives no source or sum for that. The study withdrew two of its own claims after a better search. A result that turned on the tuning could not have been read off a sum.

### 10. RIPPLE: a circular proof, and an exception that is not known

The audit fitted two rows of the study's output, then "predicted" the study's answer. A fairer test is a row it did not fit. At 100 kHz the fit gives 3.2 + 1.24 = 4.4 W for the motor, where the study has 4.1. For the drive it gives about 51 W, where the study has 54.9. So the shape holds, but it is not independent.

Outside support exists. A 2025 paper finds the least-loss rate of a car-sized silicon-carbide drive spread over 10 to 50 kHz, depending on torque and speed ([Chalmers](https://research.chalmers.se/publication/546713/file/546713_Fulltext.pdf), abstract and conclusion, mainly a calculated map). Our range is 11 to 50 kHz. The machines are very different, so the match is encouraging, not proof.

**The small ironless motor is worth checking.** There moteus lost control and the VESC gave about half torque because of control delay. No heat sum shows that.

### 11. An alarm at 5 sigma is not enough

The audit's rule P6 says "at least 5 times" the noise. Its Card 3 expects noise alarms to "nearly vanish" at that limit. The check runs once per switching period, 60,000 times a second. For bell-curve noise that is new at each check:

| Limit ÷ noise | Chance per check | Time between false alarms, one joint |
|---:|---:|---:|
| 4 | 6.3 × 10⁻⁵ | 0.3 s |
| 5 | 5.7 × 10⁻⁷ | **29 s** |
| 6 | 2.0 × 10⁻⁹ | 2.3 hours |
| 7 | 2.6 × 10⁻¹² | 1,800 hours |
| 8 | 1.2 × 10⁻¹⁵ | centuries |

The first row agrees with REVEINJOINT, which gives about 3 a second at 4 times.

For 24 joints over 500 hours, 12,000 joint-hours, even 7 sigma gives about 7 false alarms. **Better: 5 sigma, twice in a row.** That is (5.7 × 10⁻⁷)² × 60,000 = 2 × 10⁻⁸ a second, or one in about 1.5 years per joint, for 17 µs of extra delay. It works only if the noise really is new each time. Slow noise, hum and spikes break it.

### 12. TRIM: the omitted warning

Using the three currents to correct themselves cut misses from 724 to 87 of 5,832 when readings were clean. When all channels shared a disturbance, it raised them to **1,324**. The page proves this with a two-line example. For a builder this matters more than the temperature figure.

### 13. VOLTAGE: gain drift, not zero drift

The audit says a fresh zero repairs most of the damage. That holds for SHAPE: 1,658 misses fell to 40. It is wrong for VOLTAGE. **Every method there already renewed its zero**, and 2,479 of 23,328 still missed. Renewing the voltage map alone left 2,317. Renewing map and scale left 1.

The right sum is TRIM's, not READOUT's. A 35 °C change at up to 100 ppm/°C moves a channel's gain by up to 3,500 ppm. The budget at 60 A is 707 ppm of *difference* between channels. If a fifth of the drift differs between channels, the budget is gone. So the label "known" stays, for another reason.

**Rule for a builder:** a fresh zero fixes small currents. Large currents also need the channels' gains to match at temperature.

### 14. HEIGHT: a test that could not separate the rivals

The slow correction scored 383 of 384. So did the ruler, and so did the **gyro with no correction at all**. The pass count therefore shows little. The tilt error under gyro bias does separate them: 6.29° for the gyro alone, 1.22° for the slow correction, 1.09° for the ruler. Quote those.

### 15. PORT-HAND: the sum predicts zero passes

- The finger searches with a request of 20 mN. A zero error of 0.39 gf is 3.8 mN, so it loses 3.8 ÷ 20 = **19%** of its push.
- With a correct zero it travels 4.34 mm. The task needs 4 mm, so the spare margin is only 8%.
- 4.34 × 0.81 = **3.5 mm, below 4 mm**. Nearly every finger must fail.

The study found 0 of 96 and a median of 3.32 mm. The sum needs the healthy travel, which any single good run gives.

### 16. SETTLING without borrowing the answer

The audit used about 73 Hz, which is the simulation's own output. The passive bounce comes from the inputs: √(15,770 N/m ÷ 0.1 kg) = 397 rad/s = 63 Hz.

- The 1.5 ms response uses atan(397 × 0.0015) = 31°.
- The other 59° is 59 ÷ (360 × 63.2) = 2.6 ms.
- Holding each command for 1 ms costs about 0.5 ms, which leaves **2.1 ms**.

Stable at 2 ms and unstable at 3 ms is what this predicts.

### 17. LAND-CHECK: the main result is the checker

Half of 18.176 A is 9.088 A, and that part is arithmetic. But the page's headline is that a second, integer program agreed within 1 mA on 256,000 healthy updates and rejected a 2 A error on 32 of 32 landings. No sum gives that. That both copies missed a frozen shared sensor is plain logic.

### 18. RACK-STOP: a sum with no margin

46 + 19.6 = 65.6 mm against 65 mm. That is one leg position, 0.6 mm over. The page says 7 of the 12 travel failures lacked static room and 5 ran out while moving. So the sum explains some failures, not all.

## Studies the audit skipped

It lists "main" Revision E studies but does not say what it left out. I read only the opening of these, so the labels are provisional.

| Study | Main result | Provisional label |
|---|---|---|
| [MAGNETICS](../../../rev-e/MAGNETICS.md) | On seven **published measured** data sets, ignoring a voltage offset shifted magnet strength by 1.3 to 15%. With a curve fit, median error on held-out points was 0.57%, and the worst 15.6% | **Worth checking.** Real data |
| [SURFACE](../../../rev-e/SURFACE.md) | On **a chip maker's measured** temperatures, a cooling calibration moved to another frequency with 2.4 °C average error, but to another board with 7.2 °C | **Worth checking.** Real data |
| [EXCITATION](../../../rev-e/EXCITATION.md) | Injecting a test voltage at the right place cut a controller's apparent stability margin to 20.7° | Worth checking. It rejected a bad controller |
| [MOTION](../../../rev-e/MOTION.md) | Estimating speed from current raised passes from 317 to 553 of 768. With inductance at 52% of the set value, 38 of 64 pushed the wrong way | Worth checking |
| [FIELD](../../../rev-e/FIELD.md) | Correcting for magnet shape raised passes from 15 to 190 of 432, with a 171% transient | Worth checking |
| [REGULATION](../../../rev-e/REGULATION.md) | Reweighting the angle estimate raised holds from 124 to 144 of 144 | Worth checking |
| [PRESLIDE](../../../rev-e/PRESLIDE.md) | A short sweep predicted large changes, but 75 of 164 tiny ones were no better than doing nothing | Worth checking. Supports LOADED-SCALE |
| [APERTURE](../../../rev-e/APERTURE.md) | A filter that does not match the sense resistor's inductance can reverse a tiny torque | Principle is simple circuit theory. Size worth checking |
| [PORT](../../../rev-e/PORT.md) | An amplifier at the sensor cut averaging time from 40 to 2 ms | Known: averaging time grows with noise squared, so 20 times less time means 4.5 times less noise |
| [SCALE](../../../rev-e/SCALE.md), [REFERENCE](../../../rev-e/REFERENCE.md), [POLARITY](../../../rev-e/POLARITY.md) | Two readings that share a fault agree with each other | Known: plain logic |

Several topic pages with a bearing on drive choice also appear in none of the four audits' link lists: BRUSHED, MULTIAXIS, SECONDDRIVE, REVENEW and NEEDS. I did not judge them.

## Corrections to the proposed rules

| Rule | Verdict | Better wording |
|---|---|---|
| P1, output step finer than sensor step | Keep, narrower | Applies when the *output* is the coarse side. If the sensor is coarse, add resolution, or average readings that carry about 1 step of noise |
| P2, multiply angle error by pole pairs | Keep, strong | 0.8° × 21 = 16.8°, redone |
| P3, about 5 times worse from current | Keep, medium | Say "one apparently static test up to about 2 N·m". Our simulation is not independent support |
| P4, damping inside the drive | **Upgrade to strong** | Add arXiv 1501.02854, which tested hardware. The maker's "15 times" compares torque control over the bus with its position controller, at the fastest bus rate |
| P5, 20 ms or more of history | **Change the number** | Try 20 ms, then 100 to 200 ms, and keep what works on held-out data |
| P6, alarm at 5 times the noise | **Replace** | Count checks per second first. At 60,000 a second use 8 times the noise, or 5 times on two checks in a row |
| P7, model before detector | Keep, medium | One arm measured. Our simulation agrees, except for low-friction cable joints |

**Why P5 changes.** In the cycloidal-gear study, readings came 200 times a second. The *losing* network saw 3 of them, about 15 ms. The same network type, retuned to 24 readings or 120 ms, cut the error from 2.46 to 1.71 N·m ([arXiv 2410.16591](https://arxiv.org/html/2410.16591v2), Table III and section IV-B, measured). Other settings changed too. In REALITY the longest memory tried, 0.2 s, was also the one chosen. The 20 ms figure comes from one robot, whose error fell from 3.55 to 0.740 N·m, or from 5.74 to 0.966 on test data ([arXiv 1901.08652](https://arxiv.org/pdf/1901.08652)). I confirmed those numbers in the paper's text.

## One experiment card

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

**How often does a noise alarm really trip?**
- *Question:* does "5 sigma, twice in a row" hold on real current noise?
- *Why it matters:* the table in note 11 assumes noise that is new at each check. Real boards have slow noise and spikes.
- *Method:* reuse the still-motor recording planned in [FIRSTJOINT](../../topics/FIRSTJOINT.md). Add the three phase readings, average as the monitor does, and count crossings at 4, 5 and 6 sigma, singly and in pairs.
- *Expected by hand:* the recording runs 30,000 times a second. With no averaging, 100 s holds 3 million checks: about 190 crossings at 4 sigma, 2 at 5 sigma, and no pairs at 5 sigma.
- *Would change our minds:* any pair at 5 sigma, or over 10 times the expected single count. The noise is then not a bell curve, and the limit must come from the recording.
- *Load:* hardware for the recording, light for the count. *Priority:* medium. It adds no bench time to a recording already planned.

## What I could not verify

- **Learned inertia.** I looked for a measured size of the gain on a real arm. The report I tried refused access, so 13.6 times remains our simulation only.
- **"Tune the force loop first."** I did not search for an outside source.
- **Sources I did not reopen:** Eppinger and Seering, and the two Korean abstracts on current-sensor errors.
- **The false-alarm table** uses standard bell-curve tail values, not a cited page.
- I did not check simulation code, apart from the motor values used in note 4.
