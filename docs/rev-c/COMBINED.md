# Two controllers keep their shutdown timing with faster arithmetic

**Keep both 60 and 100 kHz available for the comparison.** The new digital logic gave the same gate commands, shutdown states and recorded signals on every one of 24,444,000 simulated clocks. Neither switching rate fixes wrong motor leads or a shared measurement error. A 15 A request still produced nearly 30 A with two agreeing but incorrect sensors.

## The two protection checks work together in these trials

I combined the [speed correction and encoder watchdog](ROTORS.md), [two backup phase readings per motor](WITNESS.md), [period current filter](ROTATION.md), [widened signed calculation](ARITHMETIC.md) and [pulse allocation](CARRIER.md). Verilator ran the actual register-transfer logic for both motors at 36 MHz. The controller accepted simultaneous requests at 20 kHz. A simulated dynamometer imposed opposite joint speeds. Phase current, torque and the sensor signals came from the simulated motor and electronics.

| Heavy motor at 48 V and 12 rad/s | 60 kHz | 100 kHz | Interpretation |
|---|---:|---:|---|
| +30 A request, final mean torque-producing current | 29.943 A | 29.896 A | Last 750 µs, short test |
| +60 A request, final mean using four electrical subdivisions per tick | 59.927 A | 59.888 A | Peak use only |
| +60 A request, largest winding magnitude, four subdivisions | 62.323 A | 61.672 A | Check the [analog cutoff tradeoff](WATCH.md) separately |
| +15 A, both current measurements at half gain, final mean | 29.901 A | 29.842 A | **Both drives keep running** |
| +15 A, motor leads exchanged during motion, peak winding magnitude | 64.187 A | 64.198 A | Four subdivisions. Shared protection stops both late |
| +15 A, output pins exchanged, peak winding magnitude | 64.634 A | 64.869 A | Four subdivisions. Correct inputs cannot fix the output path |

The heavy drive ramps current over 2.75 ms and speed over 3 ms. This forces rapid motion. It does not predict the acceleration of a loaded robot. For the three refined peak rows above, shortening the maximum electrical integration interval from 27.78 ns to 6.94 ns changed peaks by at most 0.035 A. Power switch transitions subdivide both steps again. The fourfold run changes the last switching time by up to 0.48 µs. The reported winding currents remain simulated. No part has a new current or temperature rating.

The light and arm trials add 5 mA, 2 A, 5 A and 25 mA, 10 A, 30 A respectively at their own bus voltage and joint speed. No nominal case stopped. These short means do not establish [low-force performance](FORCE.md). See the [60 kHz results](../../revc/evidence/integrated.csv) and [100 kHz results](../../revc/evidence/integrated100.csv).

## A fault on one axis can still affect the other

A fault starts 817 controller clocks after a frame boundary. Values below give the last tick with a nonzero transistor command or a conducting switch on axis A, relative to injection. The two rates gave identical times for these examples. Current continues to flow after the commands end. Gate inactivity does not imply zero torque.

| Fault injected into a running test | Last active A | Result on B |
|---|---:|---|
| Reverse the encoder at zero requested current | 11.89 µs | Continues |
| Freeze both angles at zero requested current | 27.94 µs | Continues |
| Invert A current, lose the backup word or repeat its tag | 23.97 µs | Continues |
| Halve A primary current gain only | 73.97 µs | Continues |
| Freeze the backup reading while its tag changes | 173.97 µs | Continues for this motion |
| Delay all primary streams by 120 µs | 123.97 µs | Also stops |
| Remove new commands from A | 4,977.28 µs | Continues |
| Open the shared stop input | 4.89 µs | Also stops |
| Remove the modeled power-good signal | 0.028 µs | Also stops |

The 5 ms command timer starts at the last accepted write. The expected remaining time is (180,000 − 817) / 36 = 4,977.306 µs. The regression allows one additional clock for the digital stop. At zero speed the ideal regulated current is ±30 A in the unsaturated constant-load case. The test checks each final mean within 20 mA. The largest error was 2.14 mA. A shorter test can miss this behavior. Loss of power-good here changes a digital input. It cannot establish that the robot remains supported when power fails. See the separate [brake handoff](TRANSFER.md). A frozen backup channel can remain plausible at constant current. The [encoder tests](ROTORS.md) preserve missed low-speed and startup faults.

## The arithmetic proof and motion replay answer different questions

The [speedmath proofs](../../revc/evidence/formal-speedmath.json) establish three exact identities using SymbiYosys, Yosys and Z3. The overrange flag compares the 22-bit filter result directly with 393,226 and 1,703,926 once the filter is full. The two inclusive thresholds implement the original rounding rule, including the halfway values. This check is distinct from an analog overcurrent trip.

For each carrier cycle, split a ten-bit total into hexadecimal digits. Both 16 and 256 leave remainder one when divided by three or five. The [three-cycle](../../revc/rtl/scale3.sv) and [five-cycle](../../revc/rtl/scale5.sv) versions add precomputed whole parts, then carry the combined remainders. The [formal test](../../revc/formal/digits.sv) checks every ten-bit value and separately the actual pulse clamp for all 11-bit demands and all three-bit residues. Six damaged examples produced counterexamples. The proof has no assumptions about the motor.

The [integrated replay](../../revc/integrated.py) performs a byte comparison of 40 bytes per tick for the regular and optimized variants. It covers output pins, requested correction, actuator commands, status and checks, plus modeled switch states. It also compares the independently integrated motor summaries. Each run begins after an idealized stopped preamble. The [source](../../revc/tools/integrated.cpp) and the [60 kHz](../../revc/evidence/integrated.json) and [100 kHz](../../revc/evidence/integrated100.json) input and trace hashes identify the exact evidence. A mismatch fails before recording a replacement result.

The fixture writes commands and calibration directly. It supplies two backup channels from an ideal timed converter model with a 500 ns input time constant, twelve samples per 50 µs and a valid tag. It models the fresh power stage, permission path, bus, sensors and the selected [logic connections](BOUNDARY.md). The generated controller uses the portable multiply, with a real-time schedule and ideal initialization. The communication decoder, physical converter interface, processor, mapped multiplier behavior, final pins, fast independent short-circuit stop and powered brake are outside this test. A matching output trace cannot validate those interfaces.

Run `python3 -B -m revc.formal_run speedmath` and `python3 -B -m revc.integrated` from the repository root. The latter uses roughly 1 GB of temporary storage for comparisons and removes both traces on completion.
