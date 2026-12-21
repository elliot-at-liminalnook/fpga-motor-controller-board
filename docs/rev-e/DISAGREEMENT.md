# Compare shaft travel before two sensors disagree by a large angle

**Compare how far each sensor says the motor moved in the last 200 microseconds.** A second position sensor can have a mounting offset. Subtracting two readings from the same sensor cancels a fixed offset. In a [fresh simulation](../../reve/evidence/alarm_held-modes.csv) that change eliminated the last 11 late primary-hazard detections of an absolute-angle check. The comparison still needs a current witness and fails when both signals go bad together.

## A disagreement can prevent a pulse and still allow the wrong effort

The [declared test](VETO-TEST.md) counts the first switching period with reversed mean physical torque or excessive peak current. For this screen a stop request ready before that period suppresses it. A second diagnostic counts three consecutive periods with more than 25% torque error against the actual motor constant times the unchanged command. That is 50 µs of large error. The second threshold is a research diagnostic. Neither test establishes a safe force limit.

The [device-side rules](../../reve/controller/checks.py) examine a claimed electrical angle, the unfiltered movement estimate from voltage and current, and the 12 central current codes in each phase from the **previous** period. The [instrument](../../reve/lab/sidecar.hpp) adds a distinct amplifier model on the simulated plant. The new observations cannot change the controller, gate commands or winding equations. The score records the first potential stop and what happened before it, then lets the unprotected experiment continue for comparison. It assumes the check can complete before the next pulse. One extra period of delay is tabulated separately. A physical disconnection, the current after it and the resulting joint movement require further evidence.

## Trial counts include every device

Selection used 241 choices on 736 trials (4600–4603). The [ranking](../../reve/evidence/alarm_fit-ranking.csv) first rejects unwanted stops, then penalizes late or missing alarms, then response delays. Fresh IDs 4800–4805 provided eight motors per device across three switch types and four primary reader types. Each selected configuration saw 528 ordinary cases and 576 primary faults. Of those faults 315 led to at least one reversed pulse or excessive peak without a stop. Another 471 reached the large-error criterion, with overlap. All were simulations on imposed movements. The 59,856 strategy evaluations share 2,064 trajectories or signal variants.

| Check | Unwanted /528 | Late or missed /315 | Unobserved faults /576 | Large error delivered /471 |
|---|---:|---:|---:|---:|
| Primary clipping and current sum | 0 | 275 | 426 | 384 |
| Also estimate movement from motor voltage | 0 | 52 | 138 | 177 |
| Estimate movement and add two current channels | 0 | 3 | 51 | 3 |
| Three magnetic switches and two current channels | 0 | 58 | 48 | 117 |
| Optical angle and two current channels | 0 | 11 | 48 | 24 |
| Optical travel and one current channel | 0 | 0 | 48 | 12 |
| Optical travel and two current channels | 0 | 0 | 48 | 1 |
| Optical travel and three current channels | 0 | 0 | 48 | 1 |

An encoder can send a perfectly valid position again with a fresh timestamp. At zero speed a frozen position escaped the travel comparison on all 48 tests. The development lot had up to 99 consecutive unchanged pulse observations on a healthy creeping axis. The slowest response in the two-channel travel test took 189 switching periods, **3.15 ms**. Example 4804 on the wheel at 0.3 A crossed the large-error criterion after 167 periods and reversed after 508. The position check beat reversal by 319 periods but allowed a large error.

## Quantify the work that a second sensor must do

- The three-wire motor's phase currents should sum to zero. Reject a magnitude above 48 summed codes over 12 samples. The two-channel travel design also rejects differences above 144 summed codes between its two independent copies of each of the first two leads. At ±100 A and 12 bits those thresholds equal 0.195 A and 0.586 A on the corresponding averages. Each modeled secondary has its own gain (±0.6%), bias (±0.15% of one-sided range), noise (0.68 count RMS) and filter poles (1.05–1.35 and 0.10–0.23 µs) with 0.85–1.15 µs lead. The assumed second converter samples in sync. Both streams can share an error. No specific shunt, clock or power supply has demonstrated independence.
- The [angle comparison](../../reve/lab/second_angle.py) samples the second shaft signal half a period before the boundary. [Three magnetic switches](https://onlinedocs.microchip.com/oxy/GUID-D6315DA4-4399-4D39-80F4-F1F66A173640-en-US-4/GUID-A1DD3CA4-D59F-45CF-AA9F-EBBCB9EF37BA.html) provide six sectors per electrical turn. Model [DRV5013ADQDBZR](https://www.ti.com/lit/ds/symlink/drv5013.pdf#page=5) switch thresholds at 1–5 mT of either polarity. Assume a starting polarity, 21–39 mT field, ±6% strength spread, 3.5% third harmonic, ±2° placement and 6–25 µs delay. The 25 µs data sheet limit applies to a specified field step. Actual slow crossings require testing.
- The [HEDS-5540#A06](https://www.broadcom.com/products/motion-control-encoders/incremental-encoders/transmissive-encoders/heds-5540a06) gives 500 cycles or 2,000 edges per shaft turn. Use [the 40 arcminute maximum position error](https://docs.broadcom.com/doc/AV02-1046EN#page=5) as the ceiling for a 4–40 arcminute sinusoidal placement term. Add ±6 arcminutes of index error, ±0.16 edge pitch for transition position and 0.4–2 µs delay. This assumes an independently established shaft index, pole count and correct orientation. A quarter-inch bore and second shaft access are real integration requirements. The 250,000 rad/s² absolute limit is exceeded on 12 ordinary, 12 additional fault and 12 changed-condition comparisons. Those simulation rows remain visible and cannot qualify this part.
- The two-channel travel design rejects a discrepancy over 1,280 units of 65,536 per electrical turn (7.03°) over 12 pulses, or an absolute difference of roughly 21.1°. The single angle test uses 18.3°. The electrical check integrates the [short winding estimate](PREPARED.md) over those same 12 pulses. Its three primary misses with two extra currents were all on wheel 4803. This estimate depends on the primary controller. It earns no independent hardware credit.

## Test the cases hidden by the ordinary comparison

The two-channel travel rule caught all 187 additional hazards from 288 slower, lighter or reversing injections. It missed every frozen angle at creep in the observation window. The rule never reads the magnetic switches, so the 48 deliberately stopped magnetic signals in the secondary comparison remain undetected by construction. It caught all 96 losses on its optical counter and first current copy.

Among 384 changed cases it inhibited 14 noisy, one aged and 20 misaligned assemblies. Those are refusals without an explicit stopped or scaled channel. The experiment cannot decide whether the builder should accept an assembly with a displaced counter. It should explain the disagreement and require a separate reference.

**A shared error changes the outcome.** Holding both angles, holding both currents or halving both current scales gave 144 trials. The travel rule was late or silent for 17 of 96 hazards. It allowed a large error on 98 trials. The electrical cross-check missed six hazards and allowed 55 large errors. Holding two unlike channels at the same time is a deliberate adversary. Its frequency in the field is unknown. Check a longer movement history, raw electrical continuity and independent permission before relying on either.

[Per event](../../reve/evidence/alarm_held-events.csv) · [Every result](../../reve/evidence/alarm_held-trials.csv.gz) · [Component references](../../reve/reference/disagreement.tsv) · [Input hashes](../../reve/evidence/alarm_held.json) · [Rebuild](../../reve/README.md#check-fault-detection-before-interruption)
