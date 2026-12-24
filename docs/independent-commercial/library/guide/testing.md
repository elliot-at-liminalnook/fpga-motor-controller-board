# Testing: eight rules

**Our test plans are mostly sound. Three gaps are cheap to close: start the stop board through its real switch, time 20 brake closings instead of 10, and hold-test the brake at 1.3 times the load.**

*2026-12-23. Desk study; we have measured nothing. "Followed" means in a plan or simulation. Costs are estimates.*

## 1. Cause every fault once, plus one wrong setting, and check the end state

- **Why:** fault code rarely runs, so its bugs hide. Mishandled errors caused 92 % of 48 catastrophic server failures.
- **Fails when:** nobody thought of the fault. Never plant one on a loaded joint.
- **Strength:** strong; the percentage is for servers.
- **Source:** [Yuan 2014](https://www.eecg.utoronto.ca/~stumm/Papers/Yuan-OSDI-14.pdf), Finding 10. ODrive `closed_loop_test.py`, lines 120-193.
- **Check:** list each fault, its end state and the date last tried.
- **OUR STATUS: followed, on paper.** 128 broken wires and parts, 26 wrong stored numbers ([STOPBOARD](../../topics/STOPBOARD.md)). Gap: its model never tried a weak brake.

## 2. Add one new layer at a time, low voltage first, then repeat at full voltage

- **Why:** a failure then lies in the newest layer.
- **Fails when:** a tight current limit makes the supply sag.
- **Strength:** strong for the order, medium for voltages (one maker).
- **Source:** [TI TIDUCL0](https://ti.com/document-viewer/lit/html/TIDUCL0/procedure-for-board-bring-up-and-testing-t4673238-86), 8.1.3: at least 6 V without the motor, then 8 V, current-limited.
- **Check:** for each stage write what is new, the pass number, and where braking energy goes.
- **OUR STATUS: followed.** [BENCHDAY](../../topics/BENCHDAY.md) uses 24 V for steps 0 to 8, a gate per step, and a clamp (a resistor that burns returned energy) before step 5.

## 3. Test switch-on and switch-off through the real switch, cold: 10 of each

- **Why:** a bench supply rising in 150-200 ms hid a 2 ms false pulse. That pulse ended a NASA mission.
- **Fails when:** ten clean starts miss a rare case. Use dummy loads first.
- **Strength:** strong for the mechanism, medium for robots (one accident).
- **Source:** [WIRE report](https://llis.nasa.gov/llis_lib/pdf/1009462main1_0637-mr.pdf), pp. 19-21. Ten is our choice.
- **Check:** use resistors as brake coil and reset input. On an oscilloscope, no output may leave its safe state.
- **OUR STATUS: missed.** STOPBOARD's start test lacks it. [BOARDFIRMWARE](../../topics/BOARDFIRMWARE.md) saw no bad pin at power-up, but only in an emulator without real brown-out (sagging supply).
- **Smallest fix:** add it to the board's first tests. About 1 hour once a board exists, with an oscilloscope (about $459).

## 4. Check every sign from command to joint before closing a loop

- **Why:** one reversed sign drives a loop away from its target.
- **Fails when:** two wrong signs cancel; check each link.
- **Strength:** strong.
- **Source:** [NASA GSFC-STD-1000 Rev I](https://standards.nasa.gov/system/files/tmp/GSFC-STD-1000RevI_Approved_0.pdf), rule 1.07, p. 11.
- **Check:** motor output off, sensors powered, arm removed. Turn the output by hand; compare each angle's sign and ratio with the drawing.
- **OUR STATUS: partly missed.** BENCHDAY step 3 and [start-angle](../procedures/start-angle.md) part B check direction and ratio. But start-angle says the motor direction test, brake closed, is not written. A magnet slipped 9° pushes backwards.
- **Smallest fix:** write that test; require it before the brake opens. No parts, about half a day.

## 5. Time 20 stops and use their spread; for yes-or-no events claim only 3/n

- **In numbers:** mean + 3.3 standard deviations must be inside the limit. That covers 99 % of stops at 95 % confidence. Otherwise n clean tries show a failure rate below 3/n, so 1 % needs 300.
- **Why:** a time tells more than a pass.
- **Fails when:** times are not bell-shaped or conditions change. It misses a brake that never closes.
- **Strength:** strong as statistics, medium for brakes.
- **Source:** NIST [7.2.6.3](https://www.itl.nist.gov/div898/handbook/prc/section2/prc263.htm) (our hand sum: 3.27) and [8.3.1.1](https://www.itl.nist.gov/div898/handbook/apr/section3/apr311.htm).
- **Check:** write 3/N beside every "0 of N".
- **OUR STATUS: partly missed.** [brake-time](../procedures/brake-time.md) times ten closings and judges the longest. It admits up to 26 % could be late.
- **Smallest fix:** 20 fast closings, cold and warm, with the spread rule on the 23 ms click limit. At the expected 19 ms, the standard deviation may be at most (23 - 19) / 3.3 = 1.2 ms. Free; about 20 minutes more.

## 6. Prove the brake holds 1.3 times the load, every 8 hours or shift

- **Why:** a worn or oily brake can still click on time.
- **Fails when:** a fast push wears the brake. Holding is not stopping.
- **Strength:** strong for factory axes; for us a choice, not a shown duty.
- **Source:** [DGUV FBHM-005](https://publikationen.dguv.de/widgets/pdf/download/article/4334), items 2.2 and 2.3.
- **Check:** 1.3 × 17.3 = 22.5 N·m at the joint, or 1.5 N·m at the brake through 15:1. Push slowly, nobody in reach. Near level, push down, never up ([joint-mechanics](../specs/joint-mechanics.md), row 28).
- **OUR STATUS: missed on the main page.** STOPBOARD asks for at least 17.3 N·m, only at start.
- **Smallest fix:** write 22.5 N·m and the 8-hour repeat there. Free; minutes to edit, about 4 s per joint. Keep the separate 2.8 N·m stopping test.

## 7. Tighten the pass limit by the measurement error, and keep the signal larger than that error

- **Why:** a reading on the limit has a 50 % chance of being a wrong pass. Moving in by the 95 % error cuts that to 2.5 %.
- **Fails when:** the error is unknown. It does not cover part-to-part spread.
- **Strength:** strong.
- **Source:** [UKAS LAB 48](https://ukas.com/wp-content/uploads/2023/05/LAB-48-Decision-rules-and-statements-of-conformity.pdf), pp. 7-8. Counter-example: moteus `dynamometer_drive.cc`, lines 1227-1252, expects 0.1 N·m but allows 0.15 N·m of error. Zero torque passes.
- **Check:** write the error beside every limit.
- **OUR STATUS: followed; broken once for a good reason.** BENCHDAY passes a value only if its whole range is inside. It moved five marks *outwards* because healthy parts failed. Those marks are guesses; never do that with a brake limit.

## 8. Compare with an answer that does not share your formula

- **Why:** code and test can copy one mistake. A moteus filter set to 100 Hz really cut off at 248 Hz.
- **Fails when:** the "independent" answer uses the same model.
- **Strength:** medium to strong: one clear case.
- **Source:** [mjbots, July 2025](https://blog.mjbots.com/2025/07/24/correcting-the-encoder-filter-frequency/).
- **Check:** before running, write the definition, an outside value and a tolerance.
- **OUR STATUS: followed for the gear model.** [REALITY](../../topics/REALITY.md) tested it on two real robots; it met none of six marks on every joint. **Whole joint: cannot tell.** BENCHDAY's prediction and test machines share one simulation.

## Next in line

- **Life test** to twice the expected cycles (GSFC rule 4.23, p. 74). I found no plan.
- **Keep odd results open** until explained.

## Rejected

- **"Burn in for 24 or 48 hours":** no source supports one number.
- **"Three good stops prove it":** up to 63 % could still fail.
- **"A current-limited supply is safe":** it does not absorb braking energy.
- **"All tests pass, so ship":** a moteus gate-drive fault passed them.
- **"Life-test for 10 hours":** from printed plastic gears.
- **"Weak, hot motor means a slipped magnet":** a diagnosis, not a test.
- **"Loose connectors cause most failures":** no counts found.
