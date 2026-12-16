# Changing current processors did not rescue a slipping grip

**Keep the force reading close to the object. Choose the processor on timing, protection and installed cost.** I replaced the current controller in both simulated fingers with Revision C’s clocked FPGA calculation. None of the 48 [lift verdicts](TAKE_WEIGHT.md) changed. Both controllers produced a 1 gram-force (gf) change on both sides in every trial. Both lost ten grips by the carry test.

## The same adjustment can accompany different forces

The main result is a [paired comparison](../../../revc/force/evidence/clock_pairs.csv) against the earlier C-language controller. Each cell uses the same 12 simulated devices and the same 360 g object. Each controller calibrates its own probe. Each commanded run has a separate run that omits only the 1 gf change. Both must carry the object. The last two columns count a carry plus staying within 0.25 gf of the desired absolute pressure in each evaluation window.

| Per finger | Friction | Biggest difference between controllers in the mean change | Carried | Average of two fingers accurate | Each finger accurate |
|---|---:|---:|---:|---:|---:|
| 4 N | 0.55 | 0.022 gf | 11 | 10 | 1 |
| 4 N | 0.50 | 0.008 gf | 3 | 3 | 0 |
| 4.5 N | 0.50 | 0.008 gf | 12 | 11 | 1 |
| 5 N | 0.50 | 0.020 gf | 12 | 8 | 0 |

This test resolves the pressure loop, load, delayed measurements and motion at the same rates for each controller. It averages voltage over each current update and approximates the effect of switching dead time. The 5 N motion uses the shorter transfer from the original comparison. See [each FPGA trial](../../../revc/force/evidence/clock_lift_cases.csv).

## The tests execute two distinct current calculations

The [simulation adapter](../../../revc/force/logic/unit.hpp) executes the field-programmable gate array (FPGA) datapath on every 50 µs update. It uses the [17-bit difference](../../../revc/clarke.py) studied in Revision C. Verilator clocks the logic through reset, multiplier self-test and each start. It checks completion after 66 more clocks. The host program supplies the full conversion group, measured angle and current target each time. It omits the idle clock ticks. Each axis has its own instance.

The original processor code checks availability, freshness, measurement range, phase agreement, witness channels and angle jumps in both runs. The FPGA calculation supplies all three motor pulse demands in its test. Both use six simultaneous groups of five 12-bit current readings per update. Three are phase currents, and two repeat measurements. One count on the ±8 A calibrated range at 80% scale corresponds to 4.88 mA. The FPGA receives the group mean expressed as a signed 16-bit word. It uses 1,024 electrical angles per turn. The processor uses 4,096. Both use a nominal 12 V supply and a 6 A command ceiling. The motor model may differ from the nominal 0.79 Ω, 165 µH settings.

A [separate integer implementation](../../../revc/force/core_oracle.py) reproduced nine outputs, including fault flags, for [98,304 updates](../../../revc/force/evidence/core_oracle.csv). It generates trigonometric values from angles. It shares no tables or pipeline implementation with the clocked logic. The random inputs include saturation. The repeated turns are a signal test where the applied voltage cannot change the prescribed input current. Counts of clipped pulses in that test do not describe the load capacity.

### A common error can enter one transform

Both calculations turn three measured currents into two perpendicular components. One produces useful torque. For a three-wire motor the three true currents should sum to zero. The FPGA takes the first phase directly. The processor subtracts the mean of all three from that phase. The other component in both cases depends on the difference between the other two currents.

For a true 0.5 A torque component the FPGA’s root mean square error over angle was 0.155 mA before the simulated converter. Adding 5 mA to all phases raised it to 3.54 mA. This error projects differently as the rotor turns. It can survive the fault thresholds. An independent local force reading can correct slowly varying errors of this kind. Using current as the sole estimate would give the robot no such check.

### The carrier spends two clocks with both commands off

The [gate test](../../../revc/force/checks/pwm.cpp) clocks the existing carrier separately and records all 901 legal input words at three different phase patterns. All [32,436 changes](../../../revc/force/evidence/clock_pwm.csv) match the independent edge rules. Each of the three 600-clock cycles per update has two gaps of 2 clocks, or 55.56 ns at 36 MHz. Measured from the low point of the timer, the upper switch command falls at compare plus 2 ticks. The lower switch command falls at 603 minus compare. A common one-clock difference per cycle cancels between phases in the ideal voltage integral. The current can still move during each gap. Dropping the run permission cut both commands at every one of 600 offsets in this simulation.

The pressure model reconstructs those times from the checked rule and models the driver delay separately. It does not clock every carrier tick in the moving grip. The 60 kHz rate, phase grouping, sensor clocks and scheduling are proposals. Force feedback, safety supervision, encoder delivery, current conversion, motor, transmission and contact remain software models here. These comparisons cannot establish physical timing or prove a safe stop.

## Emulated Arm instructions produced the same motor commands

The [offline Arm run](../../../revc/force/thumb_grip.py) executed the current function with [fractional pulse carry](CURRENT.md) as Thumb instructions for a Cortex-M4F using Unicorn. The simulated plant used the returned pulse counts. The program checked all output bytes and all controller history against the C function compiled for the workstation after each of **1,012,000 calls**. They agreed in all [four cases](../../../revc/force/evidence/thumb_grip.csv). An agreement includes a 4 N test with an accurate increase of 0.995 gf and a failed absolute hold of 0.655 gf error. The two-finger run lifted the 360 g object by at least 19.40 mm during the loaded check.

The longest call took 693 emulated instructions. With the earlier assumption of two clocks per instruction plus 352 clocks per update for conversion and service, one motor needs 1,738 clocks. At 168 MHz with the chosen six-sample window and a trigger on the timer reversal, there are 2,800 clocks from the last sample to the pulse deadline. Two calls in sequence and one overhead allowance would need 3,124. Later sampling reduces that budget. One processor per motor remains a candidate. The [encoder work](../SERVICE.md), force calculation, communication, actual converter support and target runtime remain open. An instruction count alone cannot demonstrate that a device will meet the deadline.

## A changed verdict at the numerical boundary is weak evidence

I tested 12 new mechanisms at 4 N on varied contacts and 12 at 10.5 N on three spring fixtures. Each uses the progressively engaged shield profile. Each 0.25 gf move around 1 gf precedes or follows the firm grip. The loaded move is 1 gf. Each lasts 200 ms and returns to the previous target. Each gets the [separate no-change comparison](ADJUSTMENT.md). I repeated each trial using both controllers and four electrical conditions. The 192 sequences repeat the same mechanical cases and cannot estimate yield.

| Pressure test across all 192 sequences | Correct observed increase and decrease | Also passed the comparison with no command change | Also held within 0.25 gf |
|---|---:|---:|---:|
| Before squeezing | 192 | 192 | 192 |
| While squeezing | 165 | 150 | 100 |
| After squeezing | 184 | 184 | 184 |

With [actual phase transitions in the model](../../../revc/force/evidence/clock_currents.csv), a 0.8 nF equivalent per switching node and 55.56 ns gaps, the closest sample on the timer reversals was 3.07 µs from switching. Moving halfway to the next reversal put at least 71% of samples within 100 ns of switching in each test. That experiment has no switching interference model. I would reject that timing even though the count of good pressure changes looked favorable.

Only four of [288 paired adjustments](../../../revc/force/evidence/clock_delta.csv) changed their verdict between controllers. All four initially favored the FPGA. All involved firm pressure. Three included a shared 5 mA measurement error. Repeating every discrepancy with [two and three subdivisions](../../../revc/force/evidence/clock_limits.csv) of both physical motion and switching intervals kept only one advantage at both refinements.

In the case without an imposed offset, device 3 returned by 0.745 gf with processor code and 0.760 gf with FPGA logic after removing the baseline motion. The acceptance boundary is 0.750 gf. At the shortest intervals those results became 0.751 gf and 0.742 gf. I would treat both results as marginal. Across all four electrical conditions, the largest difference between the two controllers in the force increase reached 0.215 gf. The near-tie on loaded lifts does not extend to every response.

The [timing and offset tests](TIMING.md) isolate an important exception at very small motor currents. Keep absolute force sensing independent of that calculation.
