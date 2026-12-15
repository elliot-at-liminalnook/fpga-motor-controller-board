# Two command paths still miss small reversals

**Check the exact current request as well as the resulting current.** In the precision joint simulation, a valid 100 mA request on one channel and a reversed 100 mA request on the other produced about −99 mA. The independent monitor never stopped that drive. On the heavy joint, noise and rounding affected whether the same kind of error triggered a stop.

## One missing target can change the path

The [test](../../revc/dual_input.py) sends one [motion point](COMMANDS.md) and one separate [four-motor permission](INTENT.md) every millisecond. Each targets two milliseconds ahead. Motion arrives after 300 µs and the second decoder finishes after 900 µs. The commands rise from zero, pause, reverse and return to zero in 42 ms. The program checks the intermediate values every 50 µs, including across a 32-bit time rollover.

| Fault | Simulated response at the working current |
|---|---|
| Independent stop, clock failure or lost supply permission | All four paths disabled on the affected update |
| Corrupt, late, missing, repeated or wrongly addressed permission | All four disabled at the start of the missing segment |
| One missing or late motion point | Both heavy drives disabled after 1.25 ms. The precision and arm drives continued |
| All later motion points missing | Heavy drives disabled after 1.25 ms. Precision and arm drives disabled after 1.40 ms |
| Wrong sign after the motion queue | All four disabled after 200 µs. All missed the small reversals at 5, 25 and 50 mA |
| Same wrong sign on both inputs | All four followed the reversed request |

The times measure the first disabled frame from the injected change or the first affected segment. Current can continue after the switching command stops. A valid motion point may bridge a lost stationary target. The independent permission needs consecutive points to build each 20-value segment. With different rules the two streams can disagree for two milliseconds even if the next motion point arrives.

The original integration stopped the gates while both queues could still accept targets. The [revised connection](../../revc/m4/paired_input.cpp) feeds the common stop back into both receivers before admitting more traffic. Reintroducing the omission reproduced the defect on all four drives. The [bank tests](../../revc/test/permit.cpp) exercise 2,020 valid updates, a missing generation, bad ticks, a stop during decoding and sequence exhaustion.

## Noise makes a weak direction test unpredictable

The [199 simulations](../../revc/evidence/dual-input.csv) include 48 ordinary commands across the heavy drive with six shunt readings or seven magnetic readings, the precision joint and the arm at rest and with either sign of speed. All stayed enabled. The first 32 reversals of the motion channel alone span eight amplitudes on each of the four drives. **Fourteen ran to the end with the wrong direction.** The central controller could also command the same error on both paths. In that test the six-sample heavy drive followed a nominal +30 A segment at −30.00 A.

For the six-sample heavy drive, 32 noise realizations of a reversed 1 A request gave 29 stops on the compiled monitor. The first disabled update occurred 7.10–29.70 ms after the ramp began. The double-precision calculation detected 31. The two results disagree on stop time or detection in seven trials. Each uses the same pair of simulated secondary signals. They use different arithmetic.

For example, at update 242 with monitor seed 9846722, permission was +1.00098 A. The floating-point estimate of torque-producing current was −1.08116 A. It just crossed the −1.07910 A threshold for a second consecutive warning. The integer estimate and its threshold both rounded to −1.08032 A. Equality cleared that warning. The next pair arrived 350 updates later, **17.5 ms** after the floating-point decision. A more accurate calculation would still miss sign mistakes well below this band. Preserve the independent current and pulse tests for cases where the controller misreports its request.

## What the experiment executes

- The [host motion queue](../../revc/network/route.hpp) converts torque to current using assumed constants of 0.140, 0.320 and 0.576 N·m/A for the three motor sizes. The [permission banks](../../revc/network/permit.hpp) call the emulated Armv6-M decoder. A Python calculation checks the signed interpolated targets separately. The test uses one selected motor per run. Three peer targets stay at zero.
- The [compiled controller](PROCESSOR.md) and [compiled monitor](SENTRY.md) operate on sampled currents. The plant calculates switching and winding response with an imposed speed ramp. Moving tests use a quarter of the profile speed with either sign. These traces show current response. They cannot establish joint torque, holding strength or stopping distance.
- The fixture supplies arrivals, start permission, health flags, known identity and ideal synchronized time. It delivers the main current readings to the monitor without wire faults and uses the earlier ordinary timer resolution. The [pulse capture](PULSE-CAPTURE.md) and [network timing](FLEET.md) tests remain separate. No startup, hardware interlock, loaded communication, spring control or mechanical support is proved here.

Run `python3 -B -m revc.native permit` and `python3 -B -m revc.dual_input` after the [permission tests](INTENT.md). The [build record](../../revc/evidence/dual-input.json) contains hashes for programs, inputs, outputs and deliberate omissions. The [selected traces](../../revc/evidence/dual-points.csv) include the pulse requests in timer counts and the instantaneous bus current in amperes. Do not use those single current samples as average power.
