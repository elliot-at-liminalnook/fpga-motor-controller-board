# Second review 2 (physics and engineering): the sensor test should come first, but three of the reasons need correcting

*Reading and hand arithmetic only, 2026-12-23. Nothing was built, run or measured. Every project number is a simulation or an estimate. This review was written without reading the other second reviews.*

**The main change stands: test one padded button on a bench before choosing a finger drive.** A force loop divides a drive's error down. It cannot reduce a sensor's error at all, because it steers by the sensor.

**The 5 N button is a worse fit for our strong finger job than the report says.** That job's *continuous* force, 8 N, is already past the button's range. Its peak, 20 N, is past the damage limit.

**The digital FMA button is not ruled out by speed.** Its accuracy is the real doubt.

## Verdicts

| Finding | The change | Verdict | My evidence |
|---|---|---|---|
| 1 | Bench-test one padded FSS005 before choosing a finger drive | **Uphold with correction** | The sheet's figures are right. The 25 mN curve error shrinks to about 3 mN at 0.1 N after zeroing. Warming matters more: 10 °C uses the whole 2% margin at 1 N and 4 N |
| 1 (title) | "Errors may be larger than the difference between the drives" | **Uphold with correction** | By my sums they are the same size, roughly 10 to 20 mN each. "Larger" is not shown |
| 2 | Test the button moving as well as still | **Uphold with correction** | The 0.05 N does not carry over to our button. The pad's own weight does: 2 g reads 20 mN, or 39 mN when turned over. Add a tilt test |
| 3 | Measure one c1; ask whether one-gram steps are needed | **Uphold** | Sums repeat. One-gram steps also need 2.5 mN accuracy from a button whose sheet gives 10 mN |
| 4 | Do not rely on motor current for gentle force | **Uphold, no new change** | Our finger's cable friction alone is about 0.08 N. The advice already includes a sensor |
| 5 | Keep force at the button below 15 N | **Uphold with correction** | 20 N is right. A torque limit alone is not enough: impact at 0.5 m/s adds about 8 to 17 N. Range (5 N) is the tighter limit |
| 6 | Price the simulated tip at $193–230 | **Uphold with correction** | Sum is right. Only the slip job needs the second button. Buy one first |
| 7 | Fingertip feedback cuts error 4 to 8 times | **Uphold, no new change** | 0.46 ÷ 0.12 = 3.8 and 0.46 ÷ 0.06 = 7.7. Direction only |
| 8 | Do not trust motor effort near a straight finger | **Uphold, for a later hand** | sin 60° ÷ sin 15° = 3.3, near the 4.0 seen. It cannot occur in a one-joint rig pressing squarely |
| 9 | Do not count "firmer grip" as proven; test margins | **Uphold with correction** | Margins repeat. The "6.6 N" includes 30% spare; the bare need is 5.0 N |
| 10 | Reject the FMA as too slow | **Not upheld as stated** | Its delay costs 10° to 20° at 66 Hz. Our model already carries a 1 ms sensor lag. Accuracy is the valid objection |

## Details

### 1. The bench test is right; the error list needs sorting by force

I read Table 1 and notes 6 to 10 of the local sheet, `docs/datasheets/library/honeywell_fss.pdf`. The report's figures are correct and typical, at 10 V.

**Repeatability matters at light touch.** 0.2% × 5 N = 10 mN. "Touch" allows ±4.9 mN and "Fragile" ±10 mN (`studies/fingers/model.py`, `score`).

**The curve error mostly does not.** Suppose the curve is a simple bow, k·x·(1 − x), with x from 0 to 1.
- The sheet's line is a least-squares fit. The largest gap from that line is then k ÷ 6, at the ends.
- 0.5% = k ÷ 6, so k = 3%. That is the slope error near zero.
- After zeroing, the error at 0.1 N is 3% × 100 mN = 3 mN. At 10 mN it is 0.3 mN.
- An S-shaped curve could be somewhat worse. The bow is my assumption.
- **So card C should not add a flat 25 mN at light force.** Add about 3 to 4% of gain error there.

**Warming matters at firmer grips.** The sheet gives 5% over 25 °C, so 2% per 10 °C.
- "Hold" needs its average within 2% at 1 N, which is 20 mN. "Squeeze" needs 2% at 4 N, which is 80 mN.
- A 10 °C change therefore uses the whole allowance in both. The model allows only ±0.5%.
- Sensitivity runs from 6.6 to 7.8 mV/V/N, about ±8% between parts. **Each button must be calibrated with weights.**

**Is the sensor error larger than the drive difference?** An upper estimate for the simulated GL30 finger:
- Force per ampere: 0.0329 N·m/A × 8 ÷ 0.035 m = 7.5 N/A.
- 8 mA of independent slow noise per phase is 8 × 0.82 = 6.5 mA on the torque axis, or 49 mN before the loop acts.
- For flicker noise from 0.1 to 300 Hz, the part between 30 and 100 Hz is √(ln 3.3 ÷ ln 3,000) = 0.39 of the total. A 50 Hz loop removes most of what lies below. That leaves about 19 mN.
- A 3 mA Revision E leaves about 7 mN by the same sum.
- Friction of about 80 mN would hide part of this, so both are upper figures.
- The button's 10 mN is not reduced by the loop. **Same size, not clearly larger.** Confidence: low, since the band is a rough cut.

**Order of the two tests.** The button test costs about $111–130 in parts, against $298 for the c1 test (`RECOMMENDATION.md:41`). Neither needs the other. Doing the cheaper one first is sound.

### 2. The moving-gripper noise is a warning about loose mass

According to PubMed, Li and others 2016 ([DOI](https://doi.org/10.1109/icra.2016.7487605)), Table I, gives 0.0501 and 0.0527 N of scatter, with maxima of 0.506 and 0.601 N. The report quotes it correctly.

- The buttons were pressed by hinged "aprons". The authors also say the *still* calibration was repeatable. That points to moving parts, not electronics.
- **In our finger the matching effect is the pad's weight and acceleration.** For an assumed 2 g pad: weight 0.002 × 9.81 = 20 mN. Turned over, the change is 39 mN. At 5 m/s² the inertia adds 10 mN.
- 39 mN is eight times the "Touch" limit. It applies to any button behind a loose pad.
- **Change to card A:** weigh the pad, then record the zero at several tilts. Zero again after any change of tilt. Keep the mass in front of the button below about 0.5 g if one-gram touch matters (0.5 g weighs 4.9 mN).
- Keep 50 mN out of the finger score as a default. It belongs to another mechanism.

### 3. The c1 noise range repeats

- Even noise below 300 Hz: √(300 ÷ 15,000) = 0.141. Then 26 mA gives 3.7 mA, 14 gives 2.0 and 48 gives 6.8.
- Heavy flicker: 6.5 µV × 2.83 = 18.4 µV. On 2 mΩ that is 9.2 mA.
- Together at gain 40: √(3.7² + 9.2²) = 9.9 mA. The report's 2 to 11 mA is right as arithmetic. Its inputs are stand-ins, as it says.
- **One-gram steps look doubtful on the sensor side too.** The job asks for a 9.8 mN step, right to within 2.45 mN, on top of 4.5 N. That is 0.05% of the button's 5 N, four times finer than its repeatability. A step made within half a second hides slow errors, so this is a warning, not proof of failure.
- So asking whether that job is needed is the cheapest decision here. It relaxes the drive *and* the sensor.

### 4 and 7. Both agree with our model, so neither changes the build

- Friction in the simulated cable finger hides about 0.08 N at a 0.1 N load (`topics/FINGERS.md`, "Why stronger servos did worse"). Published 0.10 to 0.17 N errors fit that.
- Our model already fails without a sensor: 5% for the bought drive and 16% for the custom one.
- I checked Table III of [arXiv 2411.13335](https://arxiv.org/html/2411.13335) through a page-reading tool. The figures match. The force levels are not given, so the ratio should not be used in a sum. I did not reopen the sources of finding 4.

### 5. The button is the wrong range for the strong finger job

- Peak: 0.70 N·m ÷ 0.035 m = 20 N. Limit: 15 N. Correct.
- **Continuous: 0.28 N·m ÷ 0.035 m = 8 N.** The sensing range ends at 5 N, which is 0.175 N·m. The report does not mention this.
- The 0.70 N·m comes from a generic finger example with a 10:1 gearbox (`docs/rev-c/ACTUATOR.md` and `FORCE.md` at `b4a9646`). It was not written for this 35 mm fingertip. A longer finger gives less force. So the clash is real only if one finger must do both jobs.
- The simulated GL30 can reach it: 15 N needs 15 ÷ 7.5 = 2.0 A, before friction.
- **A torque limit does not cover impact.** Our lost-contact case reached about 0.5 m/s. The fingertip, 0.015 kg on a hard 20 kN/m object, gives √(20,000 × 0.015) × 0.5 = 8.7 N. The motor's 0.13 kg behind a 2,000 N/m spring gives √(2,000 × 0.13) × 0.5 = 8.1 N. Together that is about 8 to 17 N before the motor pushes. A soft pad lowers it.
- **Corrected change:** a hard stop that takes the load past about 5 to 10 N, plus a torque limit *and* a speed limit. If the finger must also grip hard, compare the 20 N version, which allows 60 N. Its repeatability figure is four times larger, 40 mN.
- The model never clips the reading at 5 N, and lets the slip reflex ask for 7 N (`finger.c`, `Fslip`). Card C is right to add the range.

### 6. The price is right, but it is not the first purchase

- 2 × 82.07 + 3.35 + 17.81 + 8 = $193.30. With $100.50 buttons it is $230.16.
- `topics/FINGERS.md` also says $194, but that figure leaves out the processor and uses the middle button price. The two match by chance. With its $26 helper it is $220, inside the report's range.
- Only the slip job reads the sideways channel. It is one of eight in FINGERS, and [Showdown](../../topics/SHOWDOWN.md) has no slip job. So the drive comparison does not need the second button.
- Nobody has shown that two such buttons sense sideways force in a fingertip. FINGERS says so itself.
- **Corrected change:** state both prices, $111–130 for press force only and $193–230 for the simulated tip. Buy one button first.

### 8. Straight-finger error is geometry, and it waits for a hand

If joint torque = force × length × sin(angle), friction error grows by the same factor. Our 0.08 N of hidden friction becomes 0.08 ÷ sin 15° = 0.31 N. The rule "trust only the fingertip sensor there" is right. A one-joint rig that presses squarely will never show it, so it does not change the first test.

### 9. The grip test could hardly fail

From `studies/fingers/model.py`, `score`:
- Before the slip, friction is set so the grip has a margin of 1.3. After it, the needed grip is 1.1 to 1.3 times the first one. The firm grip is 1.4 times. **1.4 always beats 1.3.** As margins over the bare grip: 1.43 to 1.69 needed, 1.82 given.
- The heaviest, slipperiest case: 0.36 kg × 9.81 ÷ 2 ÷ 0.35 = **5.04 N** bare, or 6.6 N with the 1.3 margin. The report's "needs 6.6 N before any slip" should say so.
- The friction drop tested is 1 − 1 ÷ (1.3 × 1.1 to 1.3) = 30 to 41%.
- **Card D sits exactly on the edge.** A 45% drop needs 1 ÷ 0.55 = 1.82, the same as the firm grip. Its expected result should read "slides below 1.82, too close to call at 1.82".
- With a 5 N button and friction 0.35, a margin of 1.82 holds only 2 × 0.35 × 5 ÷ 9.81 ÷ 1.82 = 0.20 kg. That limit on what the finger can lift matters more than the score.

### 10. The FMA is slower, but not too slow

I read page 2 of the local sheet, `docs/datasheets/library/honeywell_fma_rgb.pdf`. Response is 0.42 ms typical and 0.84 ms maximum, as reported.

- At the helper's 66 Hz, a delay of 0.42 ms costs 360 × 66 × 0.00042 = 10° of phase. 0.84 ms costs 20°.
- The finger model already gives its sensor a 1 ms lag (`stau=1e-3`) and still passes 96%.
- Making the loop 0.25 ms later cost 3 points and 0.5 ms cost 10, without retuning (`topics/FINGERS.md`, "What breaks it"). That is a loss, not a failure.
- **The valid objection is accuracy:** ±2% typical is 100 mN, long-term change ±1.6% is 80 mN, and total error ±8% is 400 mN.
- Even that comparison is uneven. The FMA's 2% *includes* hysteresis. The FSS sheet gives no hysteresis at all. The FMA's error at 0.1 N after zeroing is unknown.
- **Corrected change:** keep the FSS005 as first choice, and drop "too slow" as the reason. The FMA could join card A as a second sample. Its price of about $25 comes from a search summary and is unverified.

## What I would change in the report

1. Say the sensor and drive errors look the same size, not that the sensor's may be larger.
2. Card A: add tilt, pad mass and calibration of each button with weights.
3. Card C: replace the flat 25 mN with 3 to 4% of gain error near zero, and add 2% of gain drift.
4. Finding 5: add the 5 N range against the 8 N continuous job, and a speed limit.
5. Finding 10: change the reason from speed to accuracy.

## What I could not check

- Any real c1 noise, button hysteresis or pad behaviour. No source gives them.
- The papers behind findings 4 and 8. I checked only that their sizes fit our own friction and geometry.
- Pad mass, pad acceleration and the 50 Hz loop cut are my assumptions.
