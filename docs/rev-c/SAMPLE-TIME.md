# Six sample groups buy time to check a command

**Move the elbow to six sample groups and test a two-clock change in the heavy drive's pulse timing.** The elbow gained 550 processor clocks and its worst average error fell from 11.01 to 1.51 mA. The heavy drive still applied up to 38.9 A against forced motion at low voltage with a zero-current command. Timing cannot recover voltage the drive does not have.

## The schedule trades samples for time

Each drive has a 168 MHz processor, a 42 MHz converter clock and 8,400 processor clocks per 50 µs control update. A group measures three phases and two backup channels. The [trial](../../revc/sample_time.py) executes the capture and current functions from the [coupled arm](ARM-CAPTURE.md) with the same angle-change check and fractional pulse accumulator. A separate fixture forces speed. A timing overrun would be reported here. This particular experiment leaves deadline enforcement off.

| Motor | Before | Proposal | Fewest spare clocks, before → proposed | Worst 50 ms mean error, before → proposed |
|---|---|---|---:|---:|
| Finger | 7 groups, last at 6,120 | 6 groups, last at 5,636 | 27 → 577 | 0.57 → 0.64 mA |
| Elbow | 7 groups, last at 6,120 | 6 groups, last at 5,636 | 27 → 577 | 11.01 → 1.51 mA |
| Heavy, up to 12 rad/s | 6 groups, last at 5,632 | Shift bridge pulses later by 11.90 ns | 581 → 581 | 14.40 → 8.62 mA |
| Heavy, 24 rad/s at 37.8 V | Same | Same | 581 → 581 | 20.71 → 16.16 mA |
| Heavy, 24 rad/s at 26.1 V | Same | Same | 570 → 570 | 38.92 → 38.92 A |

The heavy rows include either direction. The elbow and finger rows also include twice their reference speeds. With six groups each light drive sampled its held amplifier output in about 0.01% of readings, down from 13.0% on the elbow and 9.4% on the finger. The finger gives up a little accuracy on this test. Its 1 ms average error still reaches 4.25 mA. Keep the seven-group option available. The elbow has no accepted small-current threshold.

This [matched comparison](../../revc/evidence/sample-time-matched.csv) uses the same supply, noise seed, motor, initial angle and command on both schedules. Choose the schedule from 55 preliminary tests. Reserve the 120 low-current pairs and 24 working pairs for comparison. At 20 A on the heavy motor with 26.1 V available, the worst absolute mean error decreased from 13.50 to 5.08 mA. At 10 A on the elbow it decreased from 8.08 to 1.23 mA. All working cases completed. The [summary](../../revc/evidence/sample-time-summary.csv) includes the entire low-voltage failure set.

## A moving joint can become an uncommanded brake

The 12 to 1 motor spinning at 24 rad/s at the joint generates a sinusoidal line-to-line voltage of about 26.60 V peak in the synthetic model. A 26.1 V source with 8% pulse reserves at each end gives a maximum commanded difference of 21.92 V. The controller cannot cancel that induced voltage at every angle.

All 12 low-current cases at ±24 rad/s and 26.1 V missed their targets on both schedules. Four nonzero commands per schedule produced current of the opposite sign. The largest mean error exceeds 38 A. On the proposed schedule at +24 rad/s and zero request, the 8.8 µH winding averaged −38.85 A and the controller reported −38.43 A. It stayed active. Treat an externally driven joint and a commanded speed as separate risks. The fixture enforces speed even when the motor pushes back. Its source accepts returned energy without a voltage rise.

At the other 48 heavy operating points the candidate met every proposed 50 ms mean target. The original missed one. The worst 1 ms average error at 37.8 V and double speed remained 41.42 mA. These are winding-current estimates. The comparison supplies no measured joint force.

## A small error in the sensing path can erase the gain

Each of four heavy reference cases uses a zero request at 37.8 V. Change one assumption at a time. The table counts misses against 20 mA only while running. The [trial records](../../revc/evidence/sample-time-trials.csv) preserve stopped cases.

| Change | Missed means | Stops | Worst absolute mean error while active |
|---|---:|---:|---:|
| Reference | 0 | 0 | 15.95 mA |
| Amplifier lag 20% shorter | 2 | 0 | 49.44 mA |
| Amplifier lag 20% longer | 4 | 0 | 51.80 mA |
| 10 ns more propagation delay | 1 | 0 | 25.61 mA |
| Hold the internal amplifier state | 2 | 0 | 33.20 mA |
| 0.1 nH of uncompensated shunt transfer inductance | 3 | 1 | 176.26 mA |
| 0.4 nH of uncompensated shunt transfer inductance | 1 | 3 | 377.23 mA |
| Exact correction of 0.4 nH in the model | 0 | 0 | 15.95 mA |

Transfer inductance makes a rapid change in current appear as an added voltage across the measurement terminals. Exact cancellation assumes knowledge of the assembled shunt, circuit and temperature. Measure the transfer function and both switch edges before fixing the trigger. Halving the numerical step changes the mean in these four reference cases by less than 0.52 mA. That small numerical difference says little about the actual electronics.

## Reproduce the timing and motion cases

Run `python3 -B -m revc.sample_time`. The [manifest](../../revc/evidence/sample-time.json) covers 447 trials with 1,364,400 processor calls. The [readout](../../revc/m4/sample_time.cpp) uses the switched winding, finite hold, current noise and a 4,096-count rotor. The proposed heavy change adds two processor ticks to the switching events while the converter stays on its original clock. This emulates relative timer phase, subject to hardware feasibility. Both paths use the same fixed switch delay before this adjustment.

The proposal uses 12, 8 and 10 to 1 reductions on heavy, elbow and finger drives. Reference speeds are 12, 8 and 2 rad/s. Small commands are zero and both signs of 50, 25 and 5 mA respectively. The 50 ms scoring interval follows 30 ms of settling. The preliminary scan instead scores 40 ms after 10 ms. Current targets use the [trial definitions](TRIALS.md). Motor tuning uses the simulated inductance for each case. Unknown motor parameters need their own test.
