# Corrections for eight pages: CLAIMS, PROJECT-EVIDENCE, CONTROLLERS, CALIBRATION, FLEET, VETO, USEIT, CAPSTONE

**Proposal only: needs the owner's yes. Nothing applied.**

**The main message of the eight pages stands: buy the open drive, add separate stop parts, and do not build a controller for accuracy alone.** Below are 36 replacements under 29 numbers, most important first. The first six concern stopping a joint. Three numbers also need a new simulation run: the planned stop in USEIT (5), the heat limit at 8:1 (7, 8) and the accuracy of an x1 at 12 A (12).

*2026-12-23, repaired after a [review](CLAIMS-REVIEW.md). Reading and hand sums only. Nothing was run, built or measured. Project numbers are simulation or estimates.*

**How to use it.** "Old" is the exact text on the page. "New" replaces exactly that text. Links in "New" are written for the target page. Library paths in "Source" are relative to `library/`, code paths to `independent/commercial/`. Line numbers are from this date, so search for the text.

**Words.** *Reset*: a wire that turns a drive off. *Branch*: one switched part of the supply. *Slow noise*: a current reading that wanders. *Code*: the smallest step of a reading. *Permission*: our own time limit in each order; when it ends, the drive lets go.

## Stopping a joint

### 1. VETO line 60: older programs did not switch off after a crash (V1)

Old:

```text
moteus does switch off when it detects a crash, but a silent freeze is not a crash.
```

New:

```text
moteus does switch off when it detects a crash, but on boards other than the r4 only from release 0.1-20260505. Load nothing older than 1.2.1, except our own pinned version, which has the fix. Record the Git hash too, because several versions report the same version number. A silent freeze is not a crash.
```

- **Reason:** true for the firmware we advise, false for older programs. A board bought earlier may still carry one.
- **Source:** the maker's [release note](https://github.com/mjbots/moteus/releases/tag/0.1-20260505), read again through a page summary; `field/REPORT.md` finding 2; `field/SECOND.md` row "1, 2, 9" (3 of 3 votes). The old crash code itself is library only. Confidence: high.

### 2. CLAIMS line 170: on a standing robot, do not switch off the whole limb (C8)

Old:

```text
If one pushes wrongly or draws high current, reset at once: the load then drops until the brakes grip.
```

New:

```text
If one pushes wrongly or draws high current, reset at once: the load then drops until the brakes grip. **Exception:** on a robot that stands or steps, brake and reset only the bad drive, and leave its neighbours powered at first. In our simulation 22 of 76 stepping robots fell when the whole leg lost its supply early, and 2 of 76 when only the bad joint was stopped ([robot stop](topics/ROBOTSTOP.md)).
```

- **Reason:** resetting a whole leg takes away the joints that could steady the robot. The runs cut the supply and did not reset the neighbours, so for a reset this is an inference.
- **Not evidence for a switch per joint:** brake and reset stopped the bad joint at 3.5 or 12 ms, before its supply was cut at 13 or 21 ms.
- **Source:** `../topics/ROBOTSTOP.md` lines 3 and 49; `debates/switch-per-FINAL.md`, "Why" 1; `switch/SECOND.md` change 1 (3 votes). Our simulation. Confidence: medium.

### 3. CLAIMS line 171: cut after every reset, but not at once on a standing robot (C7)

Old:

```text
3. **Open the supply branch at least 3 ms after the reset,** never before it or together with it. That could damage a drive ([reset stop](topics/RESETSTOP.md)).
```

New:

```text
3. **Open the supply branch after every reset, at least 3 ms later.** Never order it before the reset or together with it. That could damage a drive ([reset stop](topics/RESETSTOP.md)). On a standing robot, let the healthy joints steady it first, then cut. How long to wait is not settled. A battery short is different: there the branch switch must open by itself at once.
```

- **Reason:** an early cut also takes the healthy joints on that branch. The cut is still needed, because a reset can fail unnoticed.
- **Source:** `switch/SECOND.md` change 2 (3 votes); `debates/switch-per-FINAL.md`, "Conditions" and "Where the judges differ". Confidence: high for "later", none for a time.

### 4. VETO lines 82 and 98: the same rule, and the 200 V without diodes (V5, V6)

Line 82, old:

```text
- **Cut the supply 3 ms after the reset, never before or together.** Otherwise a stuck drive's motor energy can push the supply over 200 V.
```

Line 82, new:

```text
- **Cut the supply at least 3 ms after the reset, never before or together.** Otherwise a stuck drive's motor energy can push the supply past the drive's limit. Our model gave over 200 V, but it left out the surge diodes on n1, c1 and x1. They lower the peak only while they survive. Another study of ours, with the diodes and a braking drive, still reached 66 to 69 V, above the x1's 54 V ([regen](topics/REGEN.md)).
```

Line 98, old:

```text
Brake, then reset, then the shared supply cut 3 ms after the reset for failed parts.
```

Line 98, new:

```text
Brake, then reset, then cut the shared supply, at least 3 ms after every reset. The cut is there for failed power parts. On a standing robot, cut only after the healthy joints have steadied it. How long to wait is not settled.
```

- **Reason:** "3 ms" reads as an exact time. The rule stands, but its 200 V comes from a model without parts that sit on the boards.
- **Source:** as 3; `../topics/RESETSTOP.md` lines 63 to 69; `../topics/REGEN.md` line 41; `SMBJ51D` and `SMBJ48D` diodes in `vendor/moteus/hw/`; `field/revisions.md`, contradictions table. Our simulation and code reading. Confidence: high that the diodes are missing from the model, low on the true peak.

### 5. USEIT line 67: the planned stop is probably too long (U2)

Old:

```text
Our gear model damps that too little, so a real arm would probably calm down sooner.
```

New:

```text
Our gear model damps that too little, so a real arm would probably calm down sooner.

**The 63 mm is probably too long.** Our computer model leaves out the torque needed to slow the arm. By hand the repair takes off 8 to 23 mm, most likely 8 to 15, which leaves about 40 to 55 mm. It needs a new run. Do not use either distance as clear space.
```

- **Reason:** after a stop order the simulated computer always sends zero acceleration. The planned stops in the table at line 82 have the same fault.
- **Source:** `code-joint/FIXLIST.md` F3; `joint/host.py`, `orders()`. By hand: 63 − 23 = 40 and 63 − 8 = 55 mm. Confidence: medium.
- **Fits with** [card 5](../guide/apply/win-05.md), which adds its own paragraph before line 69.

### 6. FLEET line 105: what the 50 ms hold does not do (F2, F3)

Old:

```text
At 20 ms, healthy arms stopped when the computer paused. Then stop the other limbs, and restart gently.
```

New:

```text
Then stop the other limbs, and restart gently. Why not 20 ms: in our test a planted 20 ms pause stopped healthy arms whose time-out was also 20 ms. We have not measured how often a real computer pauses that long. With our own firmware patch and its 20 ms permission, the drive lets go first and this hold never starts. **On a leg, do not count this hold as a stop.** When the carrying joint went silent, 3 of 24 simulated robots stayed up with a hip roll, 16 of 24 with a hip pitch and 24 of 24 with a knee.
```

- **Reason:** we planted that pause ourselves. For most carrying leg joints the hold does not keep the robot up.
- **Source:** `../topics/CAPSTONE.md` line 103; `joint/image/settings.py` line 9; `followup/permission-time.md` findings 8 and 9; `fall/SECOND.md` line 39 (3 of 3 votes). Our simulation. Confidence: medium.

## Limits a builder might rely on

### 7. CLAIMS line 74: 8:1 passes only at the delivered current limit (C2)

Old:

```text
In the expected case an x1 at 8:1 [passes this burst](topics/THERMAL.md). 8.5:1 clears the drive's heat only.
```

New:

```text
In the expected case an x1 at 8:1 [passes this burst](topics/THERMAL.md) at the delivered 120 A limit. There 8.5:1 clears the drive's heat only. With our own 60 A limit, by hand, 8:1 is cut to about 57 A even in the expected case, and the pessimistic case needs about 8.7:1. So the drive alone needs 9:1 or more.
```

- **Reason:** the drive starts to lower its current from the limit we set, and our settings list says 60 A. Keep the rest of the bullet: a test needs `14:1` and `PACKAGE.md` there.
- **Source:** `vendor/moteus/fw/bldc_servo_control.h`, `derate_current_A`; `code-studies/thermal-REVIEW.md` point 5: 60 − 80 × 0.032 = 57.4 A. Confidence: high for the formula, medium for 8.7:1. **Needs a new run.**

### 8. PROJECT-EVIDENCE line 42: the same condition (P2)

Old:

```text
Our [later model](topics/THERMAL.md) passes the burst at 8:1 in the expected case |
```

New:

```text
Our [later model](topics/THERMAL.md) passes the burst at 8:1 in the expected case, at the delivered 120 A limit. With our own 60 A limit it is cut to about 57 A, by hand |
```

- **Reason and source:** as 7.

### 9. CLAIMS line 81: 62 A is not a rating for a stalled joint (C3)

Old:

```text
I did not recheck those ratings. The project's thermal model is harsher than the x1 rating, and nobody has measured which is right for this load.
```

New:

```text
The maker gives the 62 A for its best cooling at 24 V, and does not say whether the motor turns. A comment in its code gives 36 A for a locked motor with a fan, or 32 A with a more cautious setting, without voltage or air temperature. By hand, we plan on about 31 A for an x1 that holds still in 40 °C air with our settings. So do not use 62 A for a stalled joint. Nobody has measured it for this load. I did not recheck the S1 and Pro ratings.
```

- **Reason:** the rating is now traced, and it does not describe our case.
- **Source:** the maker's [post of 2025-09-11](https://blog.mjbots.com/2025/09/11/updated-moteus-output-specifications/), read again through a page summary; `vendor/moteus/fw/moteus_hw.cc` lines 623 to 626; `followup/drive-heat-again.md` lines 13 and 133 to 138. Confidence: high for the maker's figures, low to medium for 31 A.

### 10. VETO line 28: how long a watcher needs (V2)

Old:

```text
about 1 to 3 ms if the drive reports it, and 9 to 65 ms if a watcher must find it alone ([Protection](PROTECTION.md)).
```

New:

```text
about 1 to 3 ms if the drive reports it. A watcher alone took 9 to 65 ms for a slipped angle sensor ([Protection](PROTECTION.md)), and up to 86 ms for a weak wrong voltage ([list](topics/USEIT.md)).
```

- **Reason:** the range belongs to one fault, and another fault took longer. Keep `9 to 65 ms`: a test looks for it.
- **Source:** `../topics/USEIT.md` line 184. The stored runs were not traced. Our simulation. Confidence: medium.

### 11. CLAIMS line 169 and USEIT line 14: 24 to 32 ms is an expectation, not a limit (C6, U4)

CLAIMS, old:

```text
The ones we chose need 24 to 32 ms to grip.
```

CLAIMS, new:

```text
We expect the ones we chose to grip in 24 to 32 ms. That is not a guaranteed limit, so measure it. Also simulate a lowering job with 45 ms, as a stress case.
```

USEIT, old:

```text
It takes time to **grip**, 28 ms here.
```

USEIT, new:

```text
It takes time to **grip**, 28 ms here. We expect 24 to 32 ms from the real one, and nobody has measured it.
```

- **Reason:** the range is worked out from the maker's mean values. The 45 ms is our own stress case, not a maker's limit.
- **Source:** `blind/brake-time-COMPARE.md` point 3; `brakes/SECOND.md` change 3 (2 of 3 votes). Confidence: high that it is no limit.

## Accuracy and noise

### 12. CONTROLLERS line 9: the x1 was simulated with an encoder it does not carry (N7)

Old:

```text
At 12 A, moteus n1 and x1 stayed under 30 mA even at twice the speed.
```

New:

```text
At 12 A, moteus n1 stayed under 30 mA even at twice the speed. The x1 did too, but with an encoder it does not carry. With its own chip the error may grow by up to about 25 mA at 96 rad/s and 100 mA at twice that, by hand. It needs a new run.
```

- **Reason:** the firmware turns its angle one update ahead. That suits a late angle, and the x1's chip should answer with a fresh one.
- **Hand sum, 30 kHz, 20 pole pairs:** 96 × 20 ÷ 30,000 = 0.064 rad; 12 A × 0.064² ÷ 2 = 25 mA. At twice the speed, 12 × 0.128² ÷ 2 = 98 mA. These are upper values, because errors may partly cancel.
- **Source:** `studies/faceoff/setups.py` gives c1, n1 and x1 the same late angle; `followup/x1-encoder-age.md` and its [review](../followup/x1-encoder-age-REVIEW.md), which upholds the claim. Confidence: medium. **Needs a new run.**

### 13. CONTROLLERS lines 207, 295 and 323: the same encoder, three more sentences (N2, N8, N3)

Line 207, old:

```text
Its usual encoder, the AS5047P, answers each request with the angle from the *previous* request (datasheet, figure 15).
```

Line 207, new:

```text
The encoder on the n1 and c1 drawings, the AS5047P, answers each request with the angle from the *previous* request (datasheet, figure 15).
```

Line 207, second change, old:

```text
By hand that costs 12 A x 0.096² / 2 = 55 mA.
```

Line 207, second change, new:

```text
By hand that costs 12 A x 0.096² / 2 = 55 mA. The x1 drawing has another chip, the MA600, whose answer should be fresh. A real x1 may therefore behave more like the row "moteus, angle not late". Nobody has measured it.
```

Line 295, old:

```text
The moteus gap was our encoder timing, not its algorithm |
```

Line 295, new:

```text
The moteus gap was our encoder timing, not its algorithm. That holds for n1 and c1. The x1 has another encoder and may really show the gap |
```

Line 323, old:

```text
- **The moteus boards may carry another encoder.** The maker also fits an MA600. We did not check how old its angle is.
```

Line 323, new:

```text
- **The x1 carries another encoder.** Its published drawing shows an MA600, and on paper that angle is fresh. All x1 rows here used the older angle of an AS5047P. So they may be too kind at 12 A while turning.
```

- **Reason:** what the page calls "our mistake" may be what a real x1 does. The effect appears only while turning under load. Do not rename table rows by hand: a program writes them.
- **Source:** `vendor/moteus/hw/x1/r1/aux1.kicad_sch` lines 4551 and 4587; `vendor/moteus/hw/c1/r1.2/aux1.kicad_sch` line 213; MA600 data sheet Rev. 1.0, pages 7 and 16, read by the two follow-up pages in 12. Confidence: high for the drawing, medium for the effect. A later x1 may carry another chip, so read its marking.

### 14. CONTROLLERS line 161: the x1 noise figure is not from a forum (N1)

Old:

```text
Its forum figure for x1 is 0.36 A, or 4.5 codes. Those are at amplifier gain 20.
```

New:

```text
Its test code gives 0.36 A per phase for an x1, or 4.5 codes. That is worked out from the sum of the three phases, and no raw data are published. All these figures are at amplifier gain 20.
```

- **Reason:** the source is wrong, the size is right: 0.62 ÷ √3 = 0.36 A. This is the only plainly wrong sentence in the list.
- **Source:** `vendor/moteus/fw/test/simulation_fixture.h` lines 195 to 201; `simulation_test.cc` lines 1312 and 1313, which name an x1 rig. Confidence: high.

### 15. CLAIMS line 40: Revision E's monitor and noise (C4)

Old:

```text
The newest stopped 8 of 704 healthy runs, all at start-up † |
```

New:

```text
The newest stopped 8 of 704 healthy runs, all at start-up †. In our [later joint simulation](topics/REVEINJOINT.md) the project's monitor stopped 98 of 98 healthy runs with 0.36 A of noise per reading, and 96 of 98 with 0.145 A. The 0.36 A belongs to a moteus x1. Revision E's own circuit is estimated at about 0.104 A. That was not simulated, and nobody has measured it |
```

- **Reason:** "8 of 704" holds only for quiet readings. But another board's noise does not condemn Revision E either.
- **By hand:** at 0.104 A the checked sum flickers by 0.104 × √3 ÷ √12 = 0.052 A, and the limit is 0.293 A, 5.6 times that. So this noise alone should rarely trip it. Differences between the sensors come on top.
- **Source:** `../topics/REVEINJOINT.md` lines 8, 262 to 282; `studies/reveinjoint/results/x1-confirmation.json` (98 entries `RETURN`) and `n1-confirmation.json` (96); `evboard/REPORT.md` finding 5, repeated in `evboard/SECOND-1.md` and `SECOND-2.md`. Confidence: high for the counts, medium for 0.104 A.

### 16. CLAIMS line 7 and PROJECT-EVIDENCE line 11: how firm the fingertip tie is (C1, P1)

CLAIMS, old:

```text
That compares it with a Revision E assumed to have 3 mA ([showdown](topics/SHOWDOWN.md)). Neither noise has been measured.
```

CLAIMS, new:

```text
That compares it with a Revision E assumed to have 3 mA ([showdown](topics/SHOWDOWN.md)). Neither noise has been measured. Below 300 Hz the limit is about 5 to 7 mA, and our estimate for a moteus c1 at gain 40 is about 3 to 10 mA. So it could go either way. Fast and slow noise were never tested together, so the real limit is probably lower.
```

PROJECT-EVIDENCE, old:

```text
and tied in a later one, if its slow current noise is low ([showdown](topics/SHOWDOWN.md)).
```

PROJECT-EVIDENCE, new:

```text
and tied in a later one, if its slow current noise is low ([showdown](topics/SHOWDOWN.md)). Fast and slow noise were never tested together, and nobody has published the slow noise of a real moteus c1.
```

- **Reason:** there is now an estimate to set beside the limit, and it straddles it.
- **Source:** `blind/c1-noise-COMPARE.md`, first and third tables; `studies/showdown/extra.py`, where slow noise is set by itself. Estimates and our simulation. Confidence: medium.

### 17. CONTROLLERS line 232: an estimate for the c1 (N4)

Old:

```text
For c1, VESC and G431 there is no usable figure.
```

New:

```text
For VESC and G431 there is no usable figure. For the c1 we have only our own estimate, 14 to 48 mA per reading at gain 40. On motor P that means a miss without averaging, and probably a pass with it.
```

- **Reason:** the page's own table puts the c1's limit on motor P at 13 mA, or 47 mA averaged. Leave line 111 alone: "the c1 has no figure" means the maker's figure, and a test needs those words.
- **Source:** `blind/c1-noise-COMPARE.md`, first table; CONTROLLERS line 219. Estimate. Confidence: medium.

### 18. CONTROLLERS line 317: a known step near zero current (N5)

Old:

```text
Vendor code is real. The motor, transistors, amplifiers and encoder are our simulation.
```

New:

```text
Vendor code is real. The motor, transistors, amplifiers and encoder are our simulation. The maker reports a step near zero current on some n1, x1, r5 and later r4 boards. Our source copy has the fix, but no release had it on 23 December 2026. A bought board may therefore do worse at 50 mA than these tables.
```

- **Reason:** our simulated boards leave this fault out.
- **Source:** `vendor/moteus/CHANGELOG.md`, "Unreleased"; the maker's [release list](https://github.com/mjbots/moteus/releases), read again through a page summary: 1.2.1 is the newest and does not mention it. The size of the step is not published. Confidence: high.

### 19. CAPSTONE lines 141 and 7: favourable noise, and the brake time (S2, S1)

Line 141, old:

```text
- Heating was not studied.
```

Line 141, new:

```text
- Heating was not studied.
- **Current noise was a favourable guess, 0.6 code on every drive.** The maker's figures for the n1 and x1 are about three to eight times larger. Run the test of pressing by motor current, and the false-stop count, again with them.
```

Line 7, old:

```text
Our later [stop board](STOPBOARD.md) expects 24 to 32 ms, so expect more travel.
```

Line 7, new:

```text
Our later [stop board](STOPBOARD.md) expects 24 to 32 ms, and that is not a guaranteed limit, so expect more travel.
```

- **Reason:** "2.3 N" against "2.9 N" and "no false stops in 144 runs" rest on that guess. By hand: 2.06 ÷ 0.6 = 3.4 and 4.47 ÷ 0.6 = 7.5.
- **Source:** `bench/bm.py` line 83 (`noise_codes: .6`); CONTROLLERS lines 111 and 161. For the brake, as 11. Confidence: high for the input, unknown for the effect. **Needs a new run.**

## Smaller conditions

### 20. FLEET line 125: how late a computer can be (F5)

Old:

```text
- Computer delays beyond a few tens of µs, and several USB adapters sharing one hub, are not modelled.
```

New:

```text
- Computer delays beyond a few tens of µs are not modelled. A published test under heavy load reached 9.4 ms without real-time priority, on a processor core set apart and at fixed clock speed. An older system reached 13.4 ms with priority but without a real-time kernel. Set the priority first, then add the kernel. Several USB adapters sharing one hub are not modelled either.
```

- **Reason:** published delays are hundreds of times larger than the modelled ones.
- **Source:** [arXiv 2604.19275](https://arxiv.org/abs/2604.19275) table 4 and [arXiv 2307.04148](https://arxiv.org/abs/2307.04148), both library only: `followup/permission-time-COUNT.md` and `followup/permission-time-REVIEW.md`. Confidence: medium.

### 21. FLEET line 76: name the board (F1)

Old:

```text
It takes 179 to 432 µs (fastest to 99th percentile) to act on a frame.
```

New:

```text
In our emulator a c1 takes 179 to 432 µs (fastest to 99th percentile) to act on a frame, an n1 130 to 325 µs and an x1 119 to 367 µs, each at its default switching rate.
```

- **Reason:** the figure is the c1's, and the heavy joints use the x1.
- **Source:** `emulator/README.md` lines 104 to 108. Our emulation. Confidence: high.

### 22. FLEET line 124: where the bus model fits worst (F4)

Old:

```text
It then came within 8% for the eight sizes between, up to 7% too fast.
```

New:

```text
It then came within 8% for the eight sizes between, up to 7% too fast. The fit is worst at ten drives, 7.9% too fast. No published test covers orders sent without replies.
```

- **Reason:** the fitted point itself is off by more than the points between: 442 against 410 a second.
- **Source:** `studies/fleet/results/arch.json` lines 73 and 74; `blind/can-latency-COMPARE.md` line 89. Confidence: high.

### 23. USEIT line 118: one fault is not planted (U3)

Old:

```text
**A fault that nobody notices is not harmless.**
```

New:

```text
One of the 17, "output stage ignores off", is not really planted yet, so ignore its result.

**A fault that nobody notices is not harmless.**
```

- **Reason:** the list gives that fault the value 0, and the code reads 0 as "healthy". The new line stands below the table and outside its markers, because a test compares what is inside.
- **Source:** `joint/cases/faults.py` line 46; `joint/cases/more.cpp`; `stopboards/SECOND.md` change 1 (3 votes). Code reading. Confidence: high. **Needs a new run.**

### 24. VETO line 77: a third source for pin 2 (V4)

Old:

```text
The c1 drawing agrees with the files.
```

New:

```text
The c1 drawing agrees with the files. The maker's written pin list from 2024 also says reset. So the drawing is probably wrong, but nobody has published a meter reading.
```

- **Reason:** the case for reset is stronger than the page says. The advice to check with a meter stays.
- **Source:** the maker's [reference text of 2024-04-30](https://raw.githubusercontent.com/mjbots/moteus/0.1-20240430/docs/reference.md), library only: `field/revisions.md` finding 2. Confidence: high.

### 25. VETO line 56: "none possible" holds for boards on sale (V3)

Old:

```text
None possible. The pins that switch the motor's transistors on and off (PWM, very fast on-off pulses) share only general-purpose timers. Those have no input that can force the pins off without the program |
```

New:

```text
None possible on boards sold today. The pins that switch the motor's transistors on and off (PWM, very fast on-off pulses) share only general-purpose timers. Those have no input that can force the pins off without the program. A changed board could use timer 1, but its stop input alone brakes the motor instead of freeing it, and a braked motor does not hold a load |
```

- **Reason:** the maker's firmware now also accepts timer 1, which has such an input. It does not set that input up.
- **Source:** `open/drives.md` lines 81, 82 and 199; `open/SECOND.md` change 1. Library only. Confidence: medium.

### 26. CLAIMS line 151: ODrive describes two encoders (C5)

Old:

```text
VESC and S1 support for two simultaneous encoders is **unknown** here.
```

New:

```text
ODrive's manual describes a set-up with one encoder on the load and one on the motor. It does not name the S1 there, and it does not mention a one-turn error at startup. VESC support for two simultaneous encoders is **unknown** here.
```

- **Reason:** half of the "unknown" can be answered.
- **Source:** [ODrive manual, Dual-Encoder](https://docs.odriverobotics.com/v/latest/manual/hardware-config.html#dual-encoder), read again through a page summary. Confidence: high for the text, unknown for the S1.

### 27. CONTROLLERS line 281: ODrive's licence (N6)

Old:

```text
MIT, but the maker no longer develops the board.
```

New:

```text
MIT for ODrive's own files. Its firmware also contains ST's USB library, under a licence that is not open source. The maker no longer develops the board.
```

- **Reason:** nine files carry ST's licence SLA0044.
- **Source:** `vendor/ODrive/Firmware/ThirdParty/STM32_USB_Device_Library/`, nine of nine source files name it. Its terms are library only: `open/licences.md` line 92 and `open/SECOND.md` change 6 (3 of 3 votes). Confidence: high.

### 28. CALIBRATION line 157: play can grow (K1)

Old:

```text
| Gear wear, play | **Not tested** | No suitable open data found |
```

New:

```text
| Gear wear, play | **Not tested** | We found no open recordings. Play can grow: one published robot joint reached about 50 arcmin after long use, against about 5 on average for that actuator type. Its hours and load are not given, so do not apply the factor to our gear. Repeat the play and friction measurements together |
```

- **Reason:** still no data set, but there is a published warning.
- **Source:** [arXiv 2604.21541](https://arxiv.org/html/2604.21541), supplement 5.4.2, read again through a page summary. The paper does not say how either figure was measured. Confidence: medium that play grows, low for the size.

### 29. CALIBRATION line 155: load from motor current is poor (K2)

Old:

```text
| 1.10–1.46 N·m band at one current |
```

New:

```text
| 1.10–1.46 N·m band at one current. A published test with known weights on a low-ratio motor unit points the same way: 0.164 N·m error from motor current, 0.032 from a joint sensor, with loads up to about 2 N·m |
```

- **Reason:** outside support. It shows "poor", not "unobservable".
- **Source:** [arXiv 2510.10843](https://arxiv.org/html/2510.10843), section V-B, read again through a page summary. The paper calls the unit a "QDD motor" (a motor with a low gear ratio) and names no model. It does not say that the weights were at rest, or whether friction was corrected. Confidence: medium.

## Dropped

- **U1,** the hand travels further with the weight at the hand (USEIT): [card 5](../guide/apply/win-05.md) already places nearly the same sentence with the same numbers.
- **K3,** CALIBRATION 37: its paper supports the page.
- **S3,** CAPSTONE 103 and 114: the page already says that the equal 20 ms was our own setting.

## Where this page departs from the review

- **K2:** the review calls "low-ratio" a guess. The paper says "QDD motor", so the word stays. The review's "at rest" is left out, because the paper does not say it.
- **C7:** a battery short is named as the exception, as the third judge asks.
- **C4:** the review's wording could suggest that 0.104 A was tested or is harmless. The new text says that it was not simulated.
- **V1:** the Git hash is now in the sentence itself.

## Checked claims that still stand

- **CLAIMS 3, 5; PROJECT-EVIDENCE 3:** no project note shows an open bought drive losing a task to a custom one. Nothing in the library contradicts it.
- **CLAIMS 15, 157, 159; VETO 3, 21; PROJECT-EVIDENCE 7:** no moteus connector reaches the gate controls, and pin 2 is reset. A separate estimate gave 15.5 µs against our 14.9, so "about 15 µs" stands. The 61 µs stays our worst case, not a guaranteed maximum (`blind/stm32-reset-COMPARE.md`).
- **CLAIMS 78:** the maker's advice of at most eight cells for sharp braking. Checked in `electrical-setup.md`: 8S, 33.6 V peak.
- **CLAIMS 79:** landing forces of 466, 549, 627 and 698 N. They match `topics/REVENEW.md:32-35`.
- **CLAIMS 164:** the moteus time-out acts in position mode and in "stay within bounds" mode only. Checked in `bldc_servo_control.h`, near line 1805.
- **CLAIMS 173:** after a reset only the brake holds the load. `brakes/SECOND.md` and `gears/SECOND.md` agree.
- **PROJECT-EVIDENCE 131:** first a bare board, then an unloaded motor, never a raised load. `bench/SECOND.md` agrees.
- **CONTROLLERS 7, 11:** n1 and x1 can miss the wander limit at the maker's noise. The source of the x1 figure changes (N1), not its size.
- **CONTROLLERS 279:** current mode has no command time-out. `patches/SECOND.md` 6 agrees, and adds four more modes to avoid.
- **CALIBRATION 3, 91:** a steady zero matters more than fine steps. No library source contradicts it, and none tested finer steps.
- **CALIBRATION 37:** physics first, plus a learned correction, is the safe choice. A learned model alone beat the physics model alone by 10 to 22% on one harmonic arm. That is no exception. On joint 2, the only joint where all three were compared, physics plus a network did best: 2.33 and 2.42 N·m, against 2.40 and 2.51 for the network and 2.68 and 2.89 for physics ([arXiv 2310.16688](https://arxiv.org/html/2310.16688), through a page summary).
- **CALIBRATION 122:** about one minute of new data repairs an old fit. Another arm needed 43 s (`reality/actuators.md` F7).
- **FLEET 3, 15–45:** ordinary CAN FD is enough when each drive holds its own stiffness. The force and tilt tables already contain the queue and the drive's delay (`blind/can-latency-COMPARE.md`).
- **VETO 57:** VESC's watchdog times match `topics/WATCHDOG.md:166`.
- **VETO 75, 79, 81, 83:** filter, hold until restart, test at each start, and position loss after a reset. The library adds a lock after every start (`patches/SECOND.md` 1).
- **USEIT 63, 64, 69:** 102, 63 and 109 mm match the stored run. The wait is for the model, not for the copying.
- **USEIT 71:** the brake decides most of the distance. All later work agrees.
- **CAPSTONE 5:** the travel distances of its three-joint arm do not have the inertia fault of U1. That arm has real link masses (`followup/true-arm.md`; its review did not check this row).
- **CAPSTONE 11:** 24 and 4.5 false drops per 500 hours match `topics/WATCHER.md:44-45`.
- **Links:** every link from these eight pages to a file in the repository leads to an existing file. I did not test section anchors or every web link.

## What this page does not cover

- **No test was run.** By reading, `test_documents.py`, `test_corpus.py`, `test_claims.py`, `test_fresh2.py`, `test_faceoff.py`, `test_ripple.py` and `test_capstone.py` should still pass. Run them after pasting.
- The 21 recomputed sums in CLAIMS and the tables in CONTROLLERS were not worked out again. A sentence missing here is not proof that it is right.
- The list of claims that still stand was not checked again in this repair.
- Outside pages were read through a tool that summarises, so their wording may differ.
- Prices were not refreshed. No drive was looked at or measured.
