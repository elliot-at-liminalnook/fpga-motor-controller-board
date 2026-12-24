# Second review 2: physics and engineering

**Most findings are real, but only on paper for Revision E. None changes what we buy, wire or build first.** The largest correction is to finding 4: reading noise trips the tightest current rule before sensor gain error does, and it can do so with no current flowing. Written 2026-12-23. Reading and hand sums only. Nothing was run or measured. "Simulation" below means the project's own.

Terms. *RMS* is the typical size of noise. *Sigma* is the same thing for a calculated sum. A *one-shot* is a timer chip that keeps its output on for a set time after each input edge. A *count* is one step of the current converter.

| No. | The change | Verdict | My evidence, short |
|---|---|---|---|
| 1 | Make permit a toggling signal with an outside timer | **Uphold with correction** | The logic does hold permit with no clock. Size the timer for the slowest edge spacing. A 40 µs timer on a plain toggle is too short. Our stop board already has this feature |
| 2 | Add 4.7 kΩ from permit to ground | **Uphold** | 138 µA × 4.747 kΩ = 0.655 V, under 0.8 V. Matters only at power-up, and is a second barrier |
| 3 | Design the reset source. Read the fault record before using it | **Uphold** | One missed message does latch. The arm drops only about 4 mm, so the harm is a lost joint, not a fall |
| 4 | Test the current rules at 20 to 60 A | **Uphold with correction** | Test at 0 A with real noise first. Noise alone trips the rule |
| 5 | Number and time-stamp current readings, also in our own firmware | **Uphold with correction** | Right for Revision E. In moteus the reading is taken inside the same interrupt, so check the converters' "finished" flags. Do not stop on one repeat |
| 6 | Correct the wrong fault name | **Uphold** | Code numbers do collide. It misleads a person. It moves nothing |
| 7 | Lost stop reason (no change proposed) | **Uphold** as a minor point | 1 ns ÷ 41.67 ns = 2.4%. The stop itself is not affected |
| 8 | Commit the generated logic | **Uphold** | 6.5 ticks ÷ 0.04 ticks per period = 163 periods = 2.7 ms at 100 ppm |
| 9 | Plant each fault first on our stop boards | **Uphold** the change. The 1, 6, 8 count: **could not check** | Good practice whatever the count is |
| 10 | Rescale the 240-count limit | **Uphold with correction** | The slip is real. It cannot occur at any dead time we use. Tidy it, do not schedule it |

## 1. Permit without a clock

- `rearm.sv` clears `running` only on a clock edge. So a stopped clock leaves permit high while the veto is good. Upheld.
- **How dangerous?** A stopped monitor moves nothing by itself. A second fault must follow. The fault is hidden, so that second fault can come much later. That justifies the timer.
- **Timer size.** If permit flips once per 16.67 µs period, rising edges are 33.3 µs apart. The project allows 25% spread on this one-shot (`topics/STOPBOARD.md`, `health_lapse`).
  - A 40 µs timer can then be as short as 40 × 0.75 = 30 µs. That is under 33.3 µs, so it would stop a healthy drive. `monitor.md` card 1 uses 40 µs.
  - Shortest safe nominal value: 33.3 ÷ 0.75 = 44.4 µs. Choose about 50 µs, which gives 37.5 to 62.5 µs.
  - Or send one full pulse every period. Then 25 µs nominal is enough.
- **Is 62.5 µs quick enough?** For the arm, yes: the brake takes 24 to 32 ms, about 400 times longer. For a short circuit, no. The separate analog cutoff must do that.
- **For what we build:** nothing new. The stop board already drops "run" when its processor stops toggling (`STOPBOARD.md`, U1).

## 2. The pull-down

- Lattice FPGA-DS-02008 2.4 gives a pull-up of 11 to 128 µA at 3.3 V, leakage of ±10 µA, a 0.8 V low limit, and 140 ms loading time. I read all four.
- 4.7 kΩ + 1% = 4.747 kΩ. (128 + 10) µA × 4.747 kΩ = 0.655 V. Upheld.
- Cost when high: 3.3 V ÷ 4.7 kΩ = 0.70 mA. Harmless.
- With change 1 in place a steady high already means "off". The resistor then mainly stops one false edge at power-up. It costs almost nothing, so keep both.
- The receiver's own low limit is not chosen, so 0.8 V is an assumption.

## 3. One lost message

- `renewal.sv`: a miss sets `waiting`. At the next due time `waiting` blocks the good message and sets `expired`. Only reset clears `expired`. Upheld.
- **What the arm does.** Load mass = 17.3 ÷ (9.81 × 0.4) = 4.41 kg. Its inertia = 4.41 × 0.4² = 0.705 kg·m². Rotor inertia is estimated at 5.7 × 10⁻⁴ kg·m², so 0.128 kg·m² after the 15:1 gear.
  - Acceleration = 17.3 ÷ 0.833 = 20.8 rad/s².
  - In 32 ms: ½ × 20.8 × 0.032² = 0.0106 rad, or 4.3 mm at the hand. Friction is ignored.
- So the drop is small. The cost is a joint that stays dead until somebody resets it. On a stepping robot that matters.
- The recorder's index does clear on reset (`capture.sv`). Reading first is right.

## 4. The current-sum rule

**The limit is right.** 72 ÷ 12 = 6 counts. One count is 100 A ÷ 2,048 = 0.0488 A. So the limit is 0.293 A.

**The gain sum is right, as a worst case.** The false sum at the worst rotor angle is g(I + I/2 + I/2) = 2gI.

| Gain error, all in the worst direction | First trip |
|---|---:|
| 0.3% | 48.8 A |
| 0.6% | 24.4 A |
| 0.9% (TMCS1133, headline figure with calibration) | 16.3 A |
| 1.4% (same part, without) | 10.5 A |

A typical set is kinder. For three independent errors spread evenly over ±0.6%, the typical false sum is about 0.6% of I. That trips near 49 A, not 24 A.

**Noise was left out, and it bites first.** The rule adds 3 × 12 = 36 readings. Independent noise of n counts per reading therefore gives a sum with sigma 6n.

| Noise per reading | n, counts | Sigma of the sum | 72 is how many sigma | False trips by hand at 0 A |
|---|---:|---:|---:|---|
| 0.04 A | 0.82 | 4.9 | 14.6 | none |
| 0.09 A | 1.84 | 11.1 | 6.5 | about one in days |
| 0.145 A (quietest moteus n1 channel) | 2.97 | 17.8 | 4.0 | about 3 a second |
| 0.17 A (TMCS1133, estimate below) | 3.5 | 21 | 3.4 | about 35 a second |
| 0.36 A (moteus x1, maker's figure) | 7.4 | 44 | 1.6 | about 1 period in 10 |

- TMCS1133 estimate: 130 µA/√Hz, typical (p. 8). Bandwidth 1.1 MHz × 1.57 = 1.73 MHz. √(1.73 × 10⁶) = 1,314. Product 0.171 A RMS. A slower filter would lower it and delay the reading.
- **Simulation agrees.** In `reveinjoint/results/x1-confirmation.json`, 0.36 A noise and **no gain error** stopped 98 of 98 healthy runs. All 98 named this rule, at 2.3 to 2.6 ms.
- **The report's support needs a correction.** Its "5 of 7 machines at 0.09 A noise" also had 0.3% error between phases (`topics/REVEINJOINT.md:177`). By hand, 0.09 A alone would almost never trip. In that older set, 64 of 66 recorded alarms named this rule.
- The table assumes independent readings. The rates are hand estimates.
- moteus noise figures are for its own board. Revision E's stage has never been measured.

**Is it large enough to matter in our joint?** Yes, if this monitor were used. Holding needs 17.3 ÷ 15 ÷ 0.083 = 13.9 A before gear loss. In the healthy simulated runs, 440 of 784 peak above 24.4 A (all four drive versions, `healthy-confirmation.json`).

**Corrected change.** Measure noise at 0 A first. Then set the limit as a noise part plus a part that grows with current. Example only: with 0.145 A noise and 1.4% gain error at 60 A, 6 sigma is 107 counts ÷ 12 × 0.0488 = 0.43 A, and gain adds 2 × 0.014 × 60 = 1.68 A. That makes about 2.1 A. Whether 2.1 A still catches the faults is untested.

**For the bought drive:** this limit has no effect there. Our own proposed sum check uses 6 A (`topics/FALSESTOP.md`). At 0.36 A noise the sum of three single readings has a sigma of 0.36 × √3 = 0.62 A, so 6 A is 9.6 sigma. That is safe against noise.

## 5. Repeated current readings

- `EIntegral` in `observe.h` has sums, a count and a clip flag. No time, no number. Upheld for Revision E.
- **moteus is different.** Its interrupt waits for this cycle's conversion and reads it at once (`bldc_servo.cc`, `ISR_DoSense`). There is no queue from which an old record could come. If the converter it waits for stops, the interrupt hangs, and a watchdog must act.
- **One real gap there:** it waits for ADC3, ADC4 and ADC5. It does not check ADC1 and ADC2, which carry two of the three phase currents on every board family. If one of those stopped, the old value could be read again. This is code reading, and needs a chip fault to happen. Checking their "finished" flags is simpler than a time stamp.
- **One repeat is harmless.** Estimate for a 5 A error, 600 Hz loop, 9.9 µH and 24 mΩ:
  - Proportional gain = 2π × 600 × 9.9 µH = 0.037 V/A. Integral gain = 2π × 600 × 0.024 = 90 V/(A·s).
  - After 0.15 ms the extra voltage is 0.19 + 0.07 = 0.26 V. The winding's time constant is 9.9 µH ÷ 24 mΩ = 0.41 ms, so the current reaches at most 31% of 0.26 ÷ 0.024 = 10.7 A. That is 3.3 A, or about 4 N·m at the joint, briefly.
  - After 1 ms the extra voltage is 0.64 V, which heads for 27 A.
- **Corrected change:** count repeats. Stop after about 3 in a row, not after one. The report's card expects "refusal within one update", which would add false stops for no gain.

## 6 to 10

- **6.** `EA_INTEGRITY` = 2 and `E_SEQUENCE` = 2. `advance.h` and `prepared.h` store the first where the second belongs. `regulate.h` shifts it. Upheld.
- **7.** One 24 MHz period is 41.67 ns. The loss needs the reason path to be slower than the path that clears `running`. The report gives no measured difference, so the real rate is unknown.
- **8.** At 100 ppm the marker moves 400 × 0.0001 = 0.04 ticks per period. From tick 12 it leaves the 6 to 18 window after about 6.5 ÷ 0.04 = 163 periods, 2.72 ms. Ordinary oscillators can differ by that much. No committed logic file defines `e_indexed`. Upheld.
- **9.** I did not open the tests behind the 15 claims. For the stop boards, plant the faults with the full 17.3 N·m load in the simulated joint. A fault without load can look harmless.
- **10.** Smallest request is 0.08 × 4,000 = 320 counts, so the correction must exceed 80.
  - At 300 ns dead time, one count is 0.744 ns. Dead time = 403, voltage rise of 35 ns = 47, drop ratio b = 0.9 ÷ 37.8 = 0.024.
  - (1 + 2b)(403 + 23.5) ÷ 4 = 111.7. Times 4,000 ÷ 5,600 = 79.8. So the trip point is about 300 ns. Upheld.
  - At 180 ns the same sum gives 49.7, leaving 270. The joint simulation uses 100 ns.
  - It also needs large current and full voltage at once. It never occurs in our joint as designed.
  - The upper limit, 5,360, was not rescaled either. It is above every possible request, so it checks nothing. The later clamp still protects the pulse.

## What I did not check

- The 15-claim table behind finding 9, and the ECP5 page beyond its pull-down statement.
- The permit circuit, reset circuit and phase-current sensor of Revision E. None is chosen.
- Noise that is shared between readings. Shared noise in all three phases would make the table in finding 4 worse.
