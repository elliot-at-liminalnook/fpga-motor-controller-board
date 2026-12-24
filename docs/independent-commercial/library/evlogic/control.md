# Revision E's control loop source, read against its contract

**The arithmetic is sound. The gaps are at the edges: old current readings, start-up while turning, the voltage limit and the fault record.** We found one coding slip and one place where fault causes get mixed up. Neither changes the advice to buy drives.

This is a desk review of `reve/controller` at commit `7e4dfb57`, done 2026-12-23. No code was run. Every "would" below is code reading plus hand arithmetic, not a test. Nothing here was measured on hardware.

Terms used once and then assumed:

- **q current** makes torque. **d current** only strengthens or weakens the magnets' field. The source calls the second axis `u`, which is minus d.
- **Latch** means a fault stays on until someone resets the drive.
- **Update** means one 50 µs step (20 kHz). It holds three switching periods of 16.67 µs (60 kHz).
- **Integrator** means the part of the loop that adds up past error.

We compare two routes through the source. The **block route** (`regulate.h`) works out three pulses per update. The **prepared route** (`prepared.h`, `advance.h`) works out each pulse separately, and is the newer candidate. An older per-pulse version (`carrier.h`) sits between them.

## What it would change in our design

1. **For our own firmware on bought drives:** give every current reading a sequence number and a sample time, and refuse a repeat. Revision E's main loop does not (finding 1).
2. **For Revision E, small edits before any more tuning:** scale one leftover constant (finding 4), keep encoder faults apart from control faults (finding 3), act on the sum of the three currents (finding 2), and clear the old pulse when a step fails (finding 5).
3. **For Revision E, a design choice:** decide which current is protected first when voltage runs out (finding 7). Bought drives differ on this too.
4. **For start-up:** replace "20 readings seen" with "the speed estimate has settled" (finding 6). Until then, start only at rest.
5. **No change to the buying advice.** These faults cost lines of code, not boards. They do show that a custom drive's loop still needs the edge-case work that a maintained drive has had in use.

## How the loop is built

| Topic | What the source does | Where |
|---|---|---|
| Number format | Single-precision floating point for control. Integers for sensor codes, sums and pulse widths | `vector.h`, `observe.h` |
| Bad numbers | Range checks are written so that "not a number" fails them | `vector.h`, `e_in` |
| Current samples | 75 per phase per update, which is 1.5 million a second | `prepared.h:84`, `cycle.h` |
| Pulse limits | On-time 8% to 92%, so 84% of the supply is usable | `prepared.h:290-296` |
| Speed limit | 0.5 electrical radians per update, then a latch | `track.h`, `regulate.h:88` |
| Angle | Encoder reading, correction table, tracking filter, then a voltage-based estimate that fades out near rest | `track.h`, `motion.h`, `regulate.h` |
| Faults | Nearly every refused input latches. There is no restart function | `current.h`, `prepared.h:66-69` |

### Timing, worked by hand

| From the middle of the current samples to | Block route | Prepared route |
|---|---:|---:|
| The moment the new pulse can start | 5/6 × 50 = 41.7 µs | 1/2 × 16.67 = 8.3 µs |
| The middle of the first pulse | 41.7 + 8.3 = 50.0 µs | 16.7 µs |
| The middle of the third pulse | 50.0 + 33.3 = 83.3 µs | not applicable, each pulse has its own samples |

The proposed gate is "sample to applied duty ≤50 µs" (`REQUIREMENTS.md:339`). The block route passes if "applied" means the start of the first pulse. It fails if it means the middle of the voltage it applies (66.7 µs). The gate should say which.

## Findings

### 1. The main loop cannot tell a new current record from an old one

- **Claim:** the full-window current record holds only sums, a count and a clip flag. It has no time and no sequence number. The same record handed over twice is accepted. The supply voltage has none either.
- **Value:** 0 identity fields on current and supply. The encoder record has 4 (kind, serial, capture time, receive time). The short current window used by the prepared route has 2 (sequence, carrier), but they are filled in by the caller.
- **Source:** `observe.h:14-17`; `dispatch.h:22-24`; `prepared.h:41-43`; compare `angle.h`, `EAngleArrival`.
- **Evidence type:** code reading. Our project's simulations of frozen current agree: 43 of 48 runs finished without a software refusal, and all 48 passed the test current (`docs/rev-e/REGULATION.md`).
- **Confidence:** high for the missing fields. Medium for the effect: a memory-transfer check outside these files could catch a repeat, and `gather.h` says that check must be separate.
- **Affects:** `reve/controller/observe.h`, `docs/rev-e/TRACE.md` (E09).

### 2. The sum of the three currents is worked out and then ignored

- **Claim:** in a three-wire motor the phase currents add to zero. The block route computes that sum (`kcl`) and never acts on it. The prepared route does not compute it, though it has all three currents in hand.
- **Value:** if phase A's sensor reads zero, the loop sees (−b−c)/3 = a/3 along phase A instead of a. With the rotor held so that all current lies along A, the loop then drives **3 times** the requested current. The sum would show an error equal to the whole missing current.
- **Source:** `cycle.h:55-57`, `regulate.h:151-152`, `prepared.h`, `ep_issue`; the transform is `e_clarke` in `vector.h`.
- **Evidence type:** code reading and estimate. A search of `reve/controller/*.h` finds no other use of `kcl`.
- **Confidence:** high. The project already knows of the gap: a test marked as an expected failure asks for it, and the handover lists missing and stuck current readings as open. The separate monitor may catch it; that is another agent's question.
- **Limit:** the sum cannot see all three sensors reading half, or all three frozen together.
- **Affects:** `reve/controller/cycle.h`, `reve/controller/prepared.h`.

### 3. The prepared route files encoder faults under the wrong name

- **Claim:** the block route shifts encoder fault codes into their own bits. The prepared route stores them raw, where they collide with control fault codes.

| What happened at the encoder | Code | What the fault word then says |
|---|---:|---|
| Failed parity or checksum | 2 | sequence error |
| Sensor's own warning flag | 4 | bad sample |
| Lost or repeated message | 16 | supply voltage out of range |
| Late reading | 32 | bad profile |
| Impossible jump | 64 | bad internal state |

- **Value:** 8 of the 8 nonzero control codes (1 to 128) are shared with an encoder code.
- **Source:** `angle.h:9-10`, `current.h:9-10`; stored raw at `advance.h:72-73` and `prepared.h:139-141`; done correctly at `regulate.h:34` and `cycle.h:79`.
- **Evidence type:** code reading.
- **Confidence:** high. The original code survives in the tracker's own fault field, so a recorder that saves both can recover it. We did not find that written down as a requirement.
- **Affects:** `reve/controller/advance.h`, `reve/controller/prepared.h`, `reve/HANDOVER.md:20` (record the cause of the first event).

### 4. One limit was not rescaled for the 480 MHz timer, and can stop a healthy motor

- **Claim:** the prepared route refuses a pulse request below 240 counts. That suits the 5,600-count timer. In the 4,000-count build a legal request can fall below it, and the drive latches instead of trimming the pulse.
- **Value, by hand:**
  - 5,600 counts: smallest legal request = 0.08 × 5,600 − 192 = 256. That is above 240, so it never trips.
  - 4,000 counts: 0.08 × 4,000 − 192 × 4,000/5,600 = 320 − 137 = 183. That is below 240, so it can trip.
  - It needs a switching correction above about 80 counts. With a 35 ns voltage rise, a 0.9 V drop and a 37.8 V supply, that takes a dead time (both switches off) of about **300 ns** or more. The source accepts up to 440/(8 × 168 MHz) = 327 ns.
  - The slowest stage studied uses 180 ns. Its correction is about 50 counts, leaving 270. **So the studied stages do not trip it.**
- **Source:** `prepared.h:9-13`, `prepared.h:300`, `ep_charge`, `ep_delta`; `edge.h:31`; stage values in `reve/lab/learn.py`, `STAGES`.
- **Evidence type:** code reading and estimate.
- **Confidence:** high that the constant is unscaled. Medium on the 300 ns figure, which ignores rounding carried between pulses (under 1 count) and part spread. The lowest pulse usually belongs to the phase with the most negative current when motoring, which is the sign that trips it.
- **Affects:** `reve/controller/prepared.h`.

### 5. When a step fails, the last good pulse still looks valid

- **Claim:** in the prepared route only the issue step clears the "valid" mark on the output. If the angle, prepare or retire step fails, the previous pulse record keeps `valid=1`. The caller has to check every return code.
- **Value:** 5 step functions can fail (`ep_heading` or `ea_start`, `ep_prepare`, `ep_issue`, `ep_retire`, `ea_book`). One of them clears the output.
- **Source:** `prepared.h:66-69` (`ep_fail` has no access to the output) and `ep_issue`; compare `e_abort` in `dispatch.h`, which clears it every time.
- **Evidence type:** code reading.
- **Confidence:** high for the source. Medium for the risk: the laboratory wrapper `reve/lab/short_case.h` clears its own answer before every step, so the tests do not show the problem. That wrapper is not part of the controller.
- **Affects:** `reve/controller/prepared.h`, `docs/rev-e/DISPATCH.md:7`.

### 6. The start gate counts readings. It does not check that the speed estimate has settled

- **Claim:** the tracker says "ready" at its 20th reading, 1 ms after starting. If the shaft is already turning, the speed estimate can still be well off.
- **Value, by hand, for constant speed and no noise, starting from zero speed:**

| Filter chosen in the study | Speed error left at reading 20 |
|---|---:|
| Two-pole, rate 0.2 (`OA`) | 0.8¹⁹ × (1 + 19 × 0.2) = 0.0144 × 4.8 = **7%** too low |
| Three-pole, rate 0.125 (`core`, `poll`) | 0.0791 × (1 + 2.068 − 5.842) = −0.219, so **22%** too high |

  At 100 rad/s on the M8325s, 22% is 22 rad/s. The project's own figure is 55 mV per rad/s, so the voltage guess is off by about 1.2 V across a 24 mΩ winding until the loop corrects it.
- **Source:** `track.h:101-124`; rates from `reve/evidence/tracking-selected.csv`; 55 mV from `docs/rev-e/TRACK-TEST.md`.
- **Evidence type:** estimate from the source's own filter equations. A lead term adds a few percent more and is left out.
- **Confidence:** medium. The algebra was done once, by hand. At rest the error is zero.
- **Also:** a drive that calls the control step with a fresh tracker latches at once, because "not ready" is treated as a fault (`regulate.h:34-35`). The 20 warm-up readings must be fed in separately. That start sequence exists only in laboratory code (`reve/lab/dispatch_capture.cpp`, `couple.cpp`). The scheduled prepared route refuses the special moving-start option altogether (`advance.h:63`).
- **Affects:** `reve/controller/track.h`, `docs/rev-e/ORIENT.md`.

### 7. When voltage runs out, both currents lose control together

- **Claim:** at the limit the code shrinks the whole voltage vector and freezes both integrators, whatever the direction of the error. It has no way to ask for d current, so it cannot weaken the field.
- **Value, by hand, M8325s with 37.8 V:**
  - Usable phase voltage = 0.84 × 37.8 / √3 = 18.3 V peak. The motor makes 0.0553 V per rad/s, so the limit arrives at **331 rad/s**, or 22 rad/s at a 15:1 joint.
  - At 400 rad/s the motor makes 22.1 V, 3.8 V too much. Winding impedance is √(0.024² + 0.0792²) = 0.083 Ω. **At least 46 A flows with zero requested**, whatever the software does. A poor choice of voltage direction makes it worse.
  - The code's own speed latch is at 500 rad/s (33 rad/s at the joint), well past that point.
- **Source:** `current.h:69` and `:132`, `regulate.h:131-132`, `prepared.h:308`.
- **Evidence type:** code reading and estimate. The project's simulation at 432 rad/s and 42 V reached 86 to 101 A with zero requested (`docs/rev-e/OVERRUN.md`).
- **What others do, from source:**

| Drive | At the voltage limit | Integrators |
|---|---|---|
| moteus | d first, q gets what is left; optional field weakening | set back to match the voltage actually applied |
| ODrive | shrinks both, like Revision E | shrunk by 1% per step |
| Revision E | shrinks both | frozen |

  moteus: `fw/bldc_servo_control.h:1035-1223`, commit `dfd74db6`. ODrive: `Firmware/MotorControl/foc.cpp:138-154`, commit `3a2e4dd`. MathWorks' controller block offers [d first, q first or equal shrinking](https://www.mathworks.com/help/sps/ref/pmsmcurrentcontroller.html), so all three are normal choices.
- **Confidence:** high on the code, medium on the 46 A (catalogue inductance, no saturation).
- **How much it matters here:** little for our virtual joint. Its worst falling case is about 6 rad/s at the joint, or 90 rad/s at the motor, which needs about 5 V. It matters for wheels, light joints and a sagging battery.
- **Affects:** `reve/controller/regulate.h`, `docs/rev-e/OVERRUN.md`.

### 8. The prepared route keeps integrating while a pulse is being trimmed

- **Claim:** there are two ways to hit a limit: the voltage is too large, or the switching correction pushes one pulse past its guard. Only the first freezes the integrator.
- **Value:** the trimmed amount is at most the correction, about 50 of 4,000 counts for the 180 ns stage. That is 1.2% of the supply, or 0.5 V at 37.8 V. The integrator can drift only until the first limit catches it, so the error is bounded.
- **Source:** `prepared.h:302-308`: the test is on the local `limited`, not on `y->limited`.
- **Evidence type:** code reading and estimate.
- **Confidence:** high on the code, medium on the size. It may be deliberate; no comment says so.
- **Affects:** `reve/controller/prepared.h`.

### 9. One bad encoder message is fatal, and holding the last angle would take several changes

- **Claim:** the known advice to "hold the last good angle" cannot be done by changing one line. The bad message latches at once. If that were removed, the next good message would fail three more exact checks.
- **Value:** after a one-message gap, capture must still be exactly 50 µs after the last accepted one (`track.h:84`); the serial must rise by exactly 1 (`angle.h:102`); and the gap may not exceed 50 µs (`angle.h:103`). A gap makes these 100 µs, 2 and 100 µs.
- **Evidence type:** code reading.
- **Confidence:** high. [FALSESTOP.md](../../topics/FALSESTOP.md) already gives the cost: at one bad reading in a billion, about 36 stops per joint in 500 hours, by arithmetic.
- **Affects:** `reve/controller/track.h`, `docs/independent-commercial/REV-E-ADVICE.md` item 5.

### 10. A profile with unstable gains passes the checks

- **Claim:** gains are checked only against fixed ranges, never against the motor values stored beside them.
- **Value, by hand:** the per-pulse route sees the average current of one period and acts in the next. For a pure inductance L, gain K and period T, that loop obeys z² − (1 − κ/2)z + κ/2 = 0 with κ = KT/L. It is stable only below κ = 2, so K < 2L/T = 2 × 9.9 µH / 16.67 µs = **1.19 V/A**. The check allows up to **200 V/A**. The tuned gain at 3,150 Hz is about 2π × 3,150 × 9.9 µH = 0.20 V/A, a factor of 6 below the bound.
- **Source:** `current.h:44`, `regulate.h`, `e_regulator_ok`, `carrier.h`, `e_carrier_ok`, `prepared.h`, `ep_plan`.
- **Evidence type:** code reading and estimate. The bound ignores resistance, the integrator and the speed estimate. The last two make the true bound lower.
- **Confidence:** high that no cross-check exists in the C source. Medium on the exact bound. A check in the setup tool may exist, but the drive would still trust a damaged profile.
- **Affects:** `reve/controller/prepared.h`, `ep_plan`.

### 11. A request a hair over the limit stops the drive

- **Claim:** a request beyond the ceiling is refused and latched, not limited.
- **Value:** with the torque-smoothing option on, the edge is at ceiling/1.2, or 83% of the ceiling.
- **Source:** `regulate.h:90`, `carrier.h:108`, `prepared.h:128`, `advance.h:67`.
- **Evidence type:** code reading.
- **Confidence:** high. This is safe if the stage above always limits first, and `regulate.h` says it must. It is a trap for a builder who sends 100%.
- **Affects:** `docs/rev-e/DISPATCH.md:7`, `docs/rev-e/BUILDER.md`.

### 12. The outer torque loop stops itself after 24.9 days

- **Claim:** the torque loop refuses to run past step 4,294,967,295.
- **Value:** 2³² × 500 µs = 2,147,484 s = **24.9 days** of unbroken running. A wheel-slip check that counts at 20 kHz ends at 59.7 hours.
- **Source:** `effort.h:49`, `rolling.h:27`.
- **Evidence type:** code reading and estimate.
- **Confidence:** high on the numbers. It looks deliberate, since the counters are never allowed to wrap. Neither limit is stated on the pages we read.
- **Affects:** `docs/rev-e/BUILDER.md` or wherever running time is promised.

### 13. Published work backs the move away from three pulses per reading

- **Claim:** sampling once and updating several pulses, with a delay that is a fraction of the sample period, makes the q and d currents disturb each other. Ordinary feedback gains cannot remove it. The block route is this kind of scheme. Its delay after the window closes is one third of an update.
- **Source:** Hu, Liu, Niu, Yuan and Chau, IEEE Transactions on Transportation Electrification 12(1), 641–651, 2026, sections I and II ([accepted copy](https://ira.lib.polyu.edu.hk/bitstream/10397/116302/1/Hu_Digital_Current_Control.pdf), [DOI](https://doi.org/10.1109/TTE.2025.3619989)).
- **Evidence type:** peer-reviewed paper with bench measurements. Its motor has 3.75 mH, about 380 times our 9.9 µH.
- **Confidence:** medium. The structure matches. The paper samples at a point, while Revision E averages a window, and we did not carry its equations over.
- **Affects:** `docs/rev-e/LOOP.md`, which grades each axis alone and says that it cannot clear a coupled rotating drive.

## Checked and found sound

- **Counter wrap.** Update numbers and microsecond times use unsigned differences, so they survive wrapping (the clock wraps every 71.6 minutes).
- **Angle range.** The largest electrical angle is π × 63 + π = 201 rad, inside the ±256 rad the rotation code allows.
- **Integer sums.** 128 samples weighted by position reach 8,192 × 65,536 = 2²⁹, inside a signed 32-bit number.
- **Rotation series.** It is meant for angles within ±1 rad. Every angle we traced stays inside, except one corner of the unselected `EP_COMBINE` option: 1.33 × 0.5 + 0.35 = 1.02 rad. A length check follows it, so this is harmless.
- **Lost pulses.** Rounding left over from one pulse carries into the next, and is dropped when a limit is hit, so no debt builds up.
- **Phase order.** The swap for a reversed motor is applied once on the way in and once on the way out in both routes.

**One condition on the "not a number" checks:** they work only if the compiler respects such values. The project builds with `-fno-fast-math` (`reve/lab/compile.py:10`). Clang's manual says that `-ffast-math` [assumes such values never occur](https://clang.llvm.org/docs/UsersManual.html). The controller headers do not refuse that setting, so another person's build could lose the checks silently. Two lines testing `__FAST_MATH__` and `__FINITE_MATH_ONLY__` would close it.

## Contradictions with existing pages

| Page and line | What it says | What the source does |
|---|---|---|
| `docs/rev-e/DISPATCH.md:7` | Each entry "limits the requested current" | It refuses and latches (finding 11) |
| `docs/rev-e/DISPATCH.md:7` | Invalid output must withdraw permission | True in `dispatch.h`. In `prepared.h` the old output stays marked valid when any step but the issue step fails (finding 5) |
| `reve/HANDOVER.md:12` | The controller sees timestamped measurements | True for the encoder. Current and supply carry no time (finding 1) |
| `docs/rev-e/TRACE.md:79-80` (E09) | Carry age, sequence and uncertainty; reject stale data by deadline | Current age is a fixed number in the profile, not measured (finding 1) |
| `reve/HANDOVER.md:20` | Record the cause of the first event | The prepared route's fault word can name the wrong cause (finding 3) |
| `docs/rev-e/TRACK-TEST.md:11` | Tracking was graded after a 10 ms warm-up | The start gate opens at 1 ms (finding 6) |
| `REQUIREMENTS.md:339` | Jitter ≤0.5 µs | The profile may declare an age up to 0.65 µs from nominal (0.013 × 50 µs), and nothing measures jitter |
| `docs/independent-commercial/REV-E-ADVICE.md` item 5 | Hold the last good angle briefly | Still good advice, but it needs four checks changed, not one (finding 9) |

`docs/independent-commercial/STATUS.md` quotes a result for the older Revision E controller with 400 ns dead time. The current edge correction refuses any dead time above 327 ns (`edge.h:31`), so that case cannot be repeated on the prepared route without a change.

## What remains unknown

- Whether anything outside `reve/controller/*.h` rejects a repeated current buffer. We looked at the headers and the laboratory wrappers, not the logic files.
- Whether the monitor catches a dead current sensor fast enough. Another agent has this question.
- How long any route takes on a real chip. The project has instruction counts only.
- How far finding 7 matters with a real M8325s, whose inductance falls at high current.
- Whether the missing sum check, stale-current check and fault-code split are deliberate. We found no note either way in the pages listed below.

## Experiment cards

**Card 1. Hand the same current record over twice.**
Question: does any part of the loop notice? Why: finding 1. Method: replay a healthy trace, repeat one full-window record for 1, 3 and 20 updates while the update number advances, on both routes. Expected by hand: no refusal on either route; a one-update repeat costs one update of extra delay. Would change our minds: a refusal within one update. Load: light. Priority: high.

**Card 2. Plant the unscaled limit.**
Question: does the 480 MHz build latch where the 5,600-count build trims? Why: finding 4. Method: one call of `ep_issue` at full voltage with the dead time at 290, 310 and 325 ns and large negative current in the lowest phase, on both builds. Expected by hand: only the 4,000-count build stops, from about 300 ns. Would change our minds: no stop at 325 ns. Load: light. Priority: high, because it is a small test with a known answer.

**Card 3. Check fault names.**
Question: does each encoder fault keep its own name in the final fault word? Method: feed one of each encoder fault to every route and compare the words. Expected: the block route is unique; the prepared route collides as in finding 3. Would change our minds: unique words everywhere. Load: light. Priority: medium.

**Card 4. Start while turning.**
Question: how large is the first current spike as warm-up grows? Method: M8325s at 0, 50, 100 and 200 rad/s, zero request, with 20, 40, 80 and 200 warm-up readings and each of the three filter settings. Expected by hand: at 20 readings, a speed error of about 7% (two-pole) or 22% (three-pole); under 1% by 200. Would change our minds: a spike under 1 A at 20 readings. Load: light. Priority: medium.

**Card 5. Which current to protect first.**
Question: does d-first limiting, with or without field weakening, lower the overspeed current? Method: repeat the project's 36 rad/s, 12:1, 42 V case with three rules: equal shrinking, d first, and d first with field weakening. Expected by hand: the floor at 432 rad/s is (23.9 − 20.4) V / 0.089 Ω, about 40 A; equal shrinking gave 86 to 101 A before. Would change our minds: all three within 10%. Load: heavy. Priority: medium for wheels, low for the virtual joint.

**Card 6. Sum check on healthy motors.**
Question: what limit on the current sum gives no false stops? Method: apply the sum to saved healthy traces with gain and offset spread, then to one dead sensor. Expected by hand: a 0.5% gain mismatch at 60 A gives about 0.3 A, while a dead phase at 6 A gives up to 6 A, so a limit of 1 to 2 A should separate them. Would change our minds: healthy sums above 2 A. Load: light. Priority: high.

## Sources opened

**Project source, read in full unless noted:** `common.h`, `vector.h`, `observe.h`, `current.h`, `field.h`, `cycle.h`, `track.h`, `angle.h`, `motion.h`, `forecast.h`, `orient.h`, `regulate.h`, `carrier.h`, `commutation.h`, `edge.h`, `substep.h`, `dispatch.h`, `prepared.h`, `advance.h`, `linearize.h`, `gather.h`, `effort.h`, `rolling.h`, `speed_window.h`, all in `reve/controller/`. Read in part: `reve/lab/short_case.h`, `prepared_driver.hpp`, `dispatch_capture.cpp`, `short_unit.c`, `terminal.py`, `learn.py`, `compile.py`; `reve/tests/test_live.py` (uncommitted).

**Project pages:** `reve/HANDOVER.md`; in `docs/rev-e/`: VERIFICATION, FINDINGS (first half), REGULATION, PREPARED, SCHEDULING, LOOP, ORIENT, ANGLE, DISPATCH, CLOCK, CARRIER, EDGE, OVERRUN, TRACK-TEST, SPLIT-TEST, CLOCK-TEST, CARRIER-TEST, TRACE (E01 to E10, E21, E08). `REQUIREMENTS.md`: the trace register and proposed numbers. `docs/independent-commercial/`: REV-E-ADVICE, STATUS (part), topics FALSESTOP and REVENEW (part).

**Outside sources:**

- moteus firmware, local copy at `dfd74db6`: voltage limit, field weakening and integrator reset.
- ODrive firmware, local copy at `3a2e4dd`: voltage limit and integrator decay.
- Hu and others, 2026: introduction, timing section and test setup. The control design was skimmed.
- MathWorks PMSM Current Controller page: the three ways to share a limited voltage. Read through an automatic summary.
- Clang User's Manual: fast-math flags. Read through an automatic summary of the first part.

**Could not open:** the GCC optimisation page (connection timed out), so GCC's behaviour is unverified here. One web search on voltage priority found no paper comparing d-first with equal shrinking; we did not search further.
