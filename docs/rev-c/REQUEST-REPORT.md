# Comparing the requested current catches smaller reversals

**Use a signed request as an extra check in torque mode.** The separate processor can compare the request that entered the motor controller with the one it received independently. Keep the sensor and pulse checks. A controller that reports the right number while using the wrong one can still fool this comparison.

**Keep this comparison specific to torque mode.** The [arm compatibility test](COMMAND-FIT.md) found that the local position controller can request legitimate changes which this monitor must reject. The results below assume matching torque ramps.

## One extra word changes what the monitor can see

The [motor program](../../revc/m4/share_request.h) reports the current it used after limiting. It rounds to one eighth of a converter count. The [receiving program](../../revc/m0/request_stage.c) compares that integer with its own [interpolated reference](INTENT.md). Allow one unit for independent rounding of the endpoints and intermediate values. One unit represents 0.671 mA on the precision joint, 3.05 mA on the arm and 6.10 mA on the heavy drive. This tolerance applies to digital commands. Actual current carries more uncertainty.

The report takes eight 16-bit words. It retains the complete 32-bit update counter, two 12-bit phase readings and three 12-bit pulse widths. A new four-bit format marker distinguishes this version. The signed request precedes a 16-bit error check over the first 14 bytes. The motor program calculates the check one byte at a time. The monitor calculates it two bytes at a time. Python reconstructs it by polynomial division.

## Changes during motion become visible in two updates

The [287 simulations](../../revc/evidence/request-report.csv) repeat all 199 [two-command trials](TWO-COMMANDS.md) and add 88 tests. Each trial runs 840 motor updates. The application still uses a 50 µs period. An update computes the next request. The model sends its report at the next boundary and withholds permission at the following boundary on a discrepancy. That leaves one potentially wrong update. Winding current can persist after switching ends.

| Trial | Sensor comparison alone | Add the signed request |
|---|---|---|
| 48 ordinary jobs | No stops | Identical summary results |
| 63 reversed motion requests, including the repeat with noise | 17 missed | All disabled 150–600 µs from the beginning of the ramp |
| Heavy joint, 1 A reversal, 32 noise seeds | Three missed. Others took 7.10–29.70 ms | All disabled after 150 µs |
| Four small and four normal reversals after the motion queue | Four small errors missed. The others took 200 µs | All eight disabled after 100 µs |
| One missing target during a changing segment | Precision and arm continued. Both heavy variants took 1.25 ms | All four disabled after 150 µs |
| Both sources request the same wrong sign | All four missed | All four missed |

The [extra tests](../../revc/request_report.py) distinguish an absence of information from an actual disagreement.

- A lost point during a constant plateau made no difference to the requested current. The independent receiver accepted 44 targets and the motion receiver 43. All four continued. Keep the delivery counters, expiry timers and per-joint link-loss behavior.
- A wrong sign at 0.4 or 0.5 unit escaped on all four drives. At 0.6 unit, the first difference of two appeared late in the rise. All four disabled after 5.6 ms. A rounded digital request cannot establish arbitrarily small force.
- A deliberately false report copied the permitted number while reversing the local request. Independent current checks caught the four working-current trials after 200 µs. The 5, 25 and 50 mA reversals all escaped. A separate measure of output force remains useful when an incorrect gentle push matters.
- For this 128-bit message, the error code detects every change of one to five bits. The [calculation](../../revc/evidence/request-report.json) compares 8,256 single and double error patterns with 341,376 triples. Any undetected set of at most five flips would give equal remainders for two disjoint subsets. Two six-bit examples pass the code. A larger one changed the first phase reading enough for the sensor check to stop all four drives. Flipping bit 2 of the first current, bit 0 of the second and four check bits escaped on all four. No attacker model or occurrence rate follows from these examples.

## Timing fits only under the stated assumptions

At a 10.5 MHz serial clock the 128 bits take 12.19 µs, an increase of 1.52 µs. The [timing model](../../revc/request_budget.py) predicts 949–963 clocks from selection through receipt with setup, synchronization and status. This version accepts 930–990. A message arriving one clock beyond that range failed. It uses its own format and leaves the earlier [seven-word protocol](PULSE-CAPTURE.md) unchanged.

With the [fixed slots](INTENT.md), the first copy starts at 1,041 clocks. The receiver used up to 608 clocks including an extra wait for each data word. With 64 for the copy, that leaves **47 clocks or 0.61 µs** before the second copy. Another 48 clocks would consume the entire reserve and miss the deadline by one clock. The bus study still allows one retry with a 96-clock switch overhead and 4 µs capture delay. Increasing the delay to 6 µs fails. The [384 timing cases](../../revc/evidence/request-budget.csv) include heavier processor loads.

The motor processor at 168 MHz retained at least 198 clocks, or 1.18 µs, with 64 clocks of additional interruption. Increasing that interruption to 256 clocks leaves just six. The [budget](../../revc/evidence/request-budget.json) combines executed paths from distinct tests. The moving trial uses the ordinary timer and zero digital offsets. Its two processor models execute the report, permission and current calculations. It supplies serial timing and data through a fixture. The pulse comparison, high-resolution timer, sample summation optimization and physical peripherals need a combined test. The result gives a time estimate, with no proof of worst-case execution time.

Run `python3 -B -m revc.request_report` and `python3 -B -m revc.request_budget` after the [two-command test](TWO-COMMANDS.md). The [selected traces](../../revc/evidence/request-traces.csv) label the requested and reported values. A zero report after shutdown means no transfer.
