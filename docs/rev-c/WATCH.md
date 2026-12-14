# The winding and the trip circuit both influence switching frequency

**Evaluate 60 kHz alongside 40 and 100 kHz for a low-inductance heavy joint.** In the synthetic 50.4 V, 8.8 µH drive the middle frequency kept a 60 A command running at the nominal cutoff. It saved 2.97 W per motor versus 100 kHz. The 100 kHz option has more room for switching disturbances. None of these results qualify a detector. A lost sensor still allows uncontrolled current in this test.

## Switching faster has a real cost

The [power comparison](../../revc/evidence/duty.csv) uses both motors, opposite directions and the [corrected controller](ARITHMETIC.md). Keep the 20 kHz current loop, EPC2361 model and winding unchanged. Rotate at 12 rad/s at the joint. The table shows axis A in the 50.4 V comparison.

| Carrier | Bridge loss at 30 A | Bridge loss at 60 A | Extra winding heat from ripple at 60 A | Peak phase current at 60 A | Nominal detector at 60 A |
|---|---:|---:|---:|---:|---|
| 40 kHz | 3.37 W | 9.54 W | 0.37 W | 64.33 A | Trips |
| 60 kHz | 4.26 W | 11.02 W | 0.18 W | 62.99 A | Continues |
| 100 kHz | 6.05 W | 13.99 W | 0.11 W | 61.84 A | Continues |

The 60 A columns use the late detector corner to observe the complete waveform. All three early corners still stop the 55 and 60 A ramps on both axes. At 40 kHz and 55 A the nominal detector allows operation at 8.28 W of bridge loss per motor. At 33.6 V with 16 µH and 60 A, 40 kHz also works at the nominal corner and costs 8.91 W. See the [original carrier comparison](CARRIER.md) for the loss model and exclusions. These are short runs. The added copper loss in the table is on top of 210.6 W in the windings at 60 A.

For a hand check, approximate a phase transition by charging 3.6 nF across the bus plus the 2.5 V reverse drop, followed by discharging the remaining 2.5 V. Multiply half the capacitance by the sum of the squared voltage changes, three phases and the switching frequency. At 50.4 V and 60 kHz the result is 0.91 W. Measured in the simulation, this contribution is about 0.90 W for the 60 A plateau. The [script](../../revc/duty.py) permits 20% difference for incomplete charging near current zero. The largest observed difference was 3.9% across the complete cases. Both calculations assume constant capacitance.

## Test a proposed detector independently of feedback

The [bench](../../revc/tools/watch.cpp) keeps the existing control sensor for feedback. It feeds winding current and switch voltage from the simulated motor to the [proposed analog path](../../revc/plant/hall.hpp). Both use the same plant. No Hall signal goes into the current controller. The original overcurrent detector remains an observation. Its early and nominal stops still count in the power comparison.

1. Drive each motor with the generated C logic in Verilator. Send a new command every 50 µs. Ramp to speed, then ramp current over 2.5 ms. Check both windings throughout 38.7 ms. Match both commands and the largest physical phase peak of the corresponding power test within 2 µA of serialization error. This tolerance checks bookkeeping only.
2. For nuisance stops, push offset, gain and reference errors toward the earliest crossing, using the [TMCS1133 analog and TLV3202 assumptions](CURRENT.md). Add an adversarial rectangular error when the estimated switch voltage crosses half the supply. Either polarity can push the reading outward. Count even a momentary sampled threshold violation as a possible conflict. A negative result cannot exclude an excursion between simulation samples.
3. For a writer fault, copy the running electrical state. After three ticks with all gates commanded off, force one of six fixed voltage directions on one axis and leave its partner off. Keep the heartbeat alive. Test either motor. Apply errors in the direction that delays the trip. The analog path alone gets the opportunity to withdraw both permissions through the [wired logic model](PERMISSION.md).
4. Require 20 mV beyond threshold for at least 55 ns. Add 60 ns for the modeled veto network, the time to the next logic evaluation and the 14 ns driver model. Record the last tick containing conduction and continue observing current for another 4 µs. The solver stops the missing-detector test near 125 A or at 180 µs. This numerical cutoff predicts no physical survival.

The assumed sensor and filter are two buffered first-order responses. A 200 mV pulse lasting 50 ns applied to the 200 ns filter peaks at 200 × (1 − exp(−50/200)) = 44.24 mV. Doubling the duration gives 78.69 mV. A persistent offset passes through. The [2,597 numerical checks](../../revc/evidence/hall-test.json) include unequal and equal time constants, ramps, overlapping pulses and threshold timing. They agree with analytic cases within 2 × 10⁻¹¹ in the modeled units.

## Faster switching makes room for normal peaks

The [waveforms and fault table](../../revc/evidence/watch.csv) compare each candidate on both sides of the same decision. For the first screen assume a 0.5 µs sensor lag, 100 ns filter, 25 mV error pulse lasting 100 ns and a nominal 65 A trip. The minimum setting must be exceeded to avoid the modeled nuisance crossing. The fault peak comes from 528 corrupt writer cases for each rotating trial.

| Job | Carrier | Largest normal phase current | Minimum setting | Highest fault current |
|---|---:|---:|---:|---:|
| 33.6 V, 16 µH, 60 A | 40 kHz | 61.99 A | 63.70 A | 68.68 A |
| 50.4 V, 8.8 µH, 55 A | 40 kHz | 59.24 A | 60.15 A | 70.66 A |
| 50.4 V, 8.8 µH, 60 A | 40 kHz | 64.33 A | 65.35 A | 70.65 A |
| Same | 60 kHz | 62.99 A | 63.95 A | 70.64 A |
| Same | 100 kHz | 61.84 A | 62.81 A | 70.65 A |

When the output writer fails, a fixed voltage drives the winding. Increasing the carrier frequency helps normal ripple but hardly changes this fault. Reducing demand alone cannot solve a slow detector either. At 100 kHz in the 50.4 V trial, increasing sensor lag from 0.5 µs to 1.2 µs took 225 of 528 faults over 72 A. The maximum reached 73.50 A.

A 200 ns filter and 64.5 A setting tell a different story. A 200 mV, 50 ns disturbance leaves only 0.05 A before nuisance crossing at 60 kHz. At 100 kHz it leaves 0.99 A. If the disturbance lasts 100 ns, both conflict. A continuous 25 mV residual alone requires 64.92 A at 60 kHz and 63.78 A at 100 kHz. A sustained 50 mV residual takes 217 of 528 cases above 72 A even at 100 kHz. These error shapes are challenges. The actual residual waveform requires measurement.

## The smallest margin is numerically unresolved

Doubling the speed to 23.87 rad/s at the joint tests sensitivity to external motion. At 100 kHz with a sustained 25 mV residual, the 27.78 ns grid reported 28 of 528 cases above 72 A. At four and eight subdivisions of each tick this dropped to zero. The worst peak changed from 72.069 A to 71.960 A to 71.977 A. A 23 mA nominal margin cannot settle the decision. Raising the residual to 50 mV leaves 251 cases above 72 A at the finest setting.

The [refinement results](../../revc/evidence/watch-step.csv) separate changes in prior motion from the fault replay. The worst-case envelope alone can conceal a change in which phase trips. At 60 kHz with a 25 mV residual, one event varied by 1.84 A across the two fine grids even though the maximum across all events shifted by less than 0.01 A. The change coincided with a 0.68 µs difference in trip time and a different starting current.

Holding the entire four-subdivision history constant and refining only the fault to eight subdivisions changed individual peaks by at most 0.0032 A across 2,112 paired replays. This isolates the preceding motion as the main source of variation. Keep a range of starting states in any acceptance test. The finest grid is still a simulation.

## A second failure can defeat the model

There are 62,544 injections across 133 waveform and detector combinations, including repeated resolutions. The [worst event for each](../../revc/evidence/watch-worst.csv) records where the injection fell within the ramp, the voltage vector, active axis, comparator and withdrawal times. Phase and period here identify the clock tick in the 1,800-tick frame and the frame relative to the injection window. All 2,160 deliberately missing-detector trials failed to withdraw permission. Without a second response, the solver reached its 125 A stop in these fixed-voltage trials.

The largest reported interval from comparator event to the end of the last conducting tick was 114.6 ns. This includes rounding to a simulation boundary. The [analytical comparison](CURRENT.md) assumed 100 ns. Do not transfer either figure to a circuit without the actual latch, supplies, driver and load.

Continue to require a second independent response to lost phase sensing, protection for a short that bypasses winding inductance, and mechanical support when drive disappears. The fault fixture takes the other motor off at injection. It cannot establish that a shared stop handles simultaneous faults, that the rail accepts both motors' braking energy, or that a falling joint stays in place. See the [source and run identities](../../revc/evidence/watch.json) and [commands](../../revc/README.md#check-late-trips-and-unnecessary-stops-on-actual-switching-patterns).
