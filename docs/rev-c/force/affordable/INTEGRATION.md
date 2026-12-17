# Fine adjustments look affordable. Recovering a slip is still an open problem.

**Keep the inexpensive drive as a research candidate. Do not claim a $150 match or authorize a prototype.** The 96.2% result reproduces for six tasks. Connecting both complete finger models to the same object exposed a failure the average concealed. In the later current-limit experiment the low-cost fingers kept holding 82 of 128 objects after friction fell. All 82 had stayed put. Of the 46 that slid, none met every recovery condition. Even the expensive reference managed just one detected rescue, far below the 24 required for comparison.

**Measure the assembled force path before optimizing the software.** Individual gain calibration recovered 44 of 96 fine adjustments in a broad-error scenario and changed zero results with a well-mounted, tightly specified cell. The neural correction did not beat simple calibration in either case.

[Explore the recordings and costs](INTEGRATED.html) · [Frozen protocol](PROTOCOL.md) · [Reproduce](../../../../revc/force/affordable/README.md) · [Machine-readable audit](../../../../revc/force/affordable/evidence/joint/audit.json)

This is a one-time December 17, 2026 review of the [parallel handover](PARALLEL-RESEARCH-HANDOVER.md), through `67ffd57` after `57700e7`. The earlier [reports and reviews](team/README.md) remain historical evidence. All new performance numbers are simulations. All prices include assumptions. No measured robot results or release approvals follow.

## The archived six-task score survives a recount

The archive contains 117 shared successes on the one gram-force task, out of 137 reference successes. A gram-force (gf) is the weight of one gram under standard gravity. The cheaper design actually succeeded 143 times. Dividing 143 by 137 would reward gains on different objects. The correct retention is 85.4%. The other five shared counts are 256/256, 251/256, 256/256, 183/192 and 252/256 in task order.

[The independent scorer](../../../../revc/force/affordable/audit.py) checked the V2 manifest including the decompressed CSV and reconstructed the paired comparisons from rows. It parses numeric trip flags including `0.0`, rejects exceptions, duplicate or missing devices and wins after trips. I also re-executed the frozen V2 code at indices 0, 5 and 17 on seed 211201216 from `93d2ec0`. All 18 results agreed on success and peak force to ten decimal places. This is a full recount with spot replays, not a second physical validation.

The equal-family mean is 96.20% with a 95% interval of 95.04–97.27% from 10,000 whole-pair resamples. These intervals describe sampling within the assumed model. They exclude errors in physics, prices and model selection. The [other four tasks](team/MANIP2.md) used a different gear law, a tilted sensing path and simplified motion. The [review](team/ROUND2-REVIEW.md) found serious changes in lift success and alarm latency between those versions. Combining the two published percentages would describe a device that was never simulated.

## All ten jobs now run on the same drive and controller

The three new batches each contain 128 previously unused device pairs. The two designs see the same case and object for each trial. The same physical profile, calibration constants and control engine follow a unit into all ten jobs. Each job starts independently. Long-term warming across jobs is untested. The reference uses the original powered lifting controller with a common grasp supervisor. Its original $805.02 price excludes some shared costs. The earlier [full estimate](team/ECON.md) was $923.23. The shared sideways force observation here is a simplified substitute for the reference sensing path.

| Experiment and seed | Station and controller | Six-task retention, 95% interval | One gram shared | Detected rescues, reference / cheap |
|---|---|---:|---:|---:|
| Guarded, 725848430 | External force reference, no added hold limit | 96.26% [95.00, 97.40] | 117/136 | 2 / 0 |
| Early, 842915657 | Own sensor, 0.32 A after 200 ms | 88.96% [87.41, 90.51] | 62/140 | 0 / 3 |
| Later, 702591383 | Own sensor, 0.32 A after 800 ms | 94.03% [92.14, 95.82] | 104/138 | 1 / 0 |

The external-reference version raised squeeze at 100 N/s after an alarm. Both static versions used 240 N/s. These comparisons change several things and use distinct draws. Use the paired stress experiment below to isolate the hold limit. The early version removed simulated trips in the ten jobs at the cost of applying the clamp during fine motion. The later version just cleared 75% on the small step. It still tripped. None qualifies across all ten.

### The later controller failed ten lift trials and nineteen placements

| Job | Trials | Reference wins | Low-cost wins | Shared | Retained | Low-cost trips |
|---|---:|---:|---:|---:|---:|---:|
| Touch | 256 | 256 | 256 | 256 | 100% | 0 |
| Fragile | 256 | 255 | 253 | 252 | 98.8% | 0 |
| ±1 gf at 4.5 N | 256 | 138 | 141 | 104 | 75.4% | 1 |
| Maintain pressure | 256 | 256 | 256 | 256 | 100% | 0 |
| Change strength | 256 | 202 | 189 | 185 | 91.6% | 0 |
| Lift | 128 | 120 | 118 | 118 | 98.3% | 1 |
| Detect and recover | 128 | 1 | 0 | 0 | Unresolved | 2 |
| Obstruction and free path | 256 | 256 | 255 | 255 | 99.6% | 0 |
| Place and release | 128 | 120 | 109 | 109 | 90.8% | 1 |
| Track | 256 | 256 | 252 | 252 | 98.4% | 0 |

The 95th percentile error in the small adjustment was 0.252 gf. The corresponding absolute error was 0.0178 N, or about 1.82 gf. A precise change can start from the wrong pressure. Eight unsuccessful lifts ended back on the table. Eight pairs lost contact or opened early in at least one placement. One finger retreated on an open path. The worst obstacle peak was 0.051 N. Trips recur on some devices, particularly pair 23. Stored individual [trials](../../../../revc/force/affordable/evidence/joint/late.jsonl) include gains, contact forces, travel, opening and delayed placement results.

If uneventful holds count as recovered slips, the later version appears to keep 95.18% [93.83, 96.41] of the ten equally weighted families, or 96.24% pooling successes. **Neither score answers the protocol.** Require a timely alarm, including an alarm just before motion, and exclude success from the undisturbed control if it alarms. All three comparisons lack 24 reference rescues. Do not delete this family, loosen travel or select new settings on these cases.

## A fast slip alarm helps, but movement uses up the available stroke

The later system detected 40 of 46 slides with no false alarms in the matched controls. Eight objects could not be held statically at the permitted 7.5 N per side after the friction change. Sixteen lacked enough force to arrest sliding under the assumed moving friction. These are simple capacity bounds for equal loading. They do not guarantee dynamic recovery. A second stress test put the nominal static requirement near 5.5 N per side. The reference succeeded 9 times, the alternative 5 times and the intersection was empty. This test also lacks support.

[Replaying the same 46 slides](../../../../revc/force/affordable/evidence/joint/slides.jsonl) with sideways force feedback disconnected left every object on the table. With feedback, 11 limited sliding to 2 mm. But 36 of 46 exceeded 8 mm of travel and 35 exceeded 2 mm of sliding, with overlap. Two cases cleared both limits and kept height. Pairs 64 and 102 still moved vertically at peak speeds of 1.50 and 1.98 mm/s after the recovery deadline. Neither accumulated further gross slip in that interval. Counting only stopped interface slip would change these borderline outcomes. Object speed below 1 mm/s was our operational settling convention, not an owner specification.

Pair 1 illustrates the problem. The 256 g load triggered a response after 4 ms. Squeeze reached 6.94 N and sliding was just 0.97 mm. Driven travel reached 8.88 mm. Additional squeeze takes up the gap and compresses the spring and pad. Recovering stroke and arresting the load deserve priority over shaving another millisecond from detection.

### What the solver can establish

- Both sides run the [same engine](../../../../revc/force/affordable/team/embed2/sim/pair.hpp) used for the six jobs, with the [translating block](../../../../revc/force/bench/object.hpp), gravity, elastic shear, dry sliding, table reaction and independent left and right normal dynamics. The object can shift sideways. A guide prevents rotation. Normal motion drives the shear calculation. Side loading does not bend the load cell or affect its gain. This favors the proposal.
- Draws span 100–360 g, nominal friction 0.28–0.96 with side variation, moving friction 0.74–1 times static, nominal normal stiffness 2.2–8.8 kN/m and initial gaps 1–2 mm. The wrist lifts 20 mm from 0.9 s. Friction falls by 45% at 2.2 s. The other placement waits 160 ms before descending. This tests uncertain timing with a rigid table, not arbitrary support depth or a tilting surface.
- The supervisor sees a noisy sum of two sideways forces sampled at 1 kHz with 2 ms delay, 10 mN assumed combined noise and 1 mN codes. It requests more grip after two readings below 88% of the learned level. During commanded descent it opens below 50%. The controller never receives true mass, friction, arrival, height, future samples or slip. The normal controller uses delayed shaft and current readings and filtered bridge samples. The paired alarm and release path still assumes well-isolated sideways sensing. The older tilt result cannot justify that assumption.
- A slide means over 20 µm change in irreversible displacement on either side after the event. Total sliding sums absolute increments. Recovery checks object speed 250 ms after onset through the end, rejects a lost 18 mm clearance at any time after the event and checks the unchanged control. These are conservative conventions. The obstruction detector uses two 4 kHz readings above 10 mN after a 20 ms acceleration mask, with the same mask on the open path. Earlier contact during that mask remains untested. Prefix equality checks guard against access to future events.
- The 20 kHz integration gives a maximum vertical impulse residual below 3×10⁻¹⁶ N·s on the 46 slides. The largest reported vertical energy imbalance in the later ordinary slip trials was below 2×10⁻¹² J. This checks bookkeeping, not full lateral energy transfer, contact accuracy or voltage limits. Four vertical substeps instead of one changed no alarm or 2 mm classification in those 46. **Pair 85 did not converge at the base step.** At 1, 2, 4, 8 and 16 substeps its slide was 0.878, 0.678, 0.232, 0.211 and 0.203 mm. Travel still reached 11.13 mm. Retain this counterexample before optimizing small distances.

## Keep the spring, fingertip measurement and a guarded predictor

The most promising inexpensive mechanism remains the brushed N20 with a nominal 10:1 gear train, printed 10:1 cable capstan, rear magnetic encoder, 2 kN/m spring, steel flexure pivot, soft silicone first contact and a firmer backing. Deliberate vibration helps overcome gear friction. Fade it after 300 ms over one second. A [single-stage pad](team/FACE.md) performed worse in the earlier comparisons. The two-stage pad is a candidate among the tested designs. Fabrication yield, fatigue, cable tension and creep are unknown.

The [Pololu 3071](https://www.pololu.com/product/3071) lists a 9.96:1 ratio, 6 V, 3,300 rpm and 150 mA at no load. Its stall figure of 1.5 A is extrapolated. The simulation uses nominal 4 Ω, 250 µH, 100:1 overall ratio and variable mechanical losses. The 1.35 A trip, 0.375 A sustained heating reference and 0.6075 J excess winding budget are simulation assumptions. The model quantizes pulse commands and samples current and angle at 20 kHz. It approximates recirculation, conduction loss and encoder angle. It does not resolve switching spikes, current acquisition around switching edges or brush life.

Use the floating-point version of the existing exponential fit to predict how much motion will maintain pressure as a surface relaxes. It reuses the controller's own commanded speed, updates twelve candidate decay times at 1 kHz and requires no test-object identifier. I added a consistency check on the **actual parameters used**, including after fault injection. Reject nonfinite or excessive predictions, an unexplained fraction over 10% of squared speed, or sustained 0.02 N disagreement for 5 ms. Fall back to ordinary force feedback. The tests reject an injected invalid amplitude and a forced five-second decay on a previously active fit. [The independent contact study](team/INDEP2.md) found that an unexpected 100 µm shift during fitting could defeat an unchecked fit. The new checks do not independently prove contact stability or protect against a plausible bad estimate.

One engine now supplies all new production-like simulation paths. The old [frozen station](../../../../revc/force/affordable/team/final2/candidates.py), [motor snapshots](../../../../revc/force/affordable/team/final/bench.py), simplified manipulation models and earlier independent solvers remain available for replay. New work calls [integrate](../../../../revc/force/affordable/integrate.py) and [pairs](../../../../revc/force/affordable/pairs.py). The embedded-model changes are optional, default off. No microcontroller or FPGA timing claim follows from executing C++ on a workstation.

### The time of the current limit changes how the pad behaves

These are absolute successes out of the same 96 units on stress seed 491205188. The fixture, surfaces and unit draws are paired. The baseline reference scored 48 on adjustments and 70 on squeeze. All 96 touched successfully in each tested condition. The predictor ablation ran only on adjustments.

| Change from static calibration | One gram, 200 ms | One gram, 800 ms | Squeeze, 800 ms |
|---|---:|---:|---:|
| Baseline | 33 | 51 | 63 |
| Predictor off | 33 | 38 | — |
| Unit gain removed after commissioning | 8 | 9 | 9 |
| Hysteresis amplitude doubled to 3.9 mN | 33 | 51 | 49 |
| Zero shifted by −0.195 gf after calibration | 33 | 51 | 49 |
| Loaded backing loses 20% stiffness | 1 | 52 | 64 |
| Gear sticks elastically over 5 µm with 25% hard friction | 35 | 52 | 68 |
| Gear wear assumption ×1.35 | 30 | 46 | 66 |
| 0.471 gf readout noise | 30 | 49 | 60 |
| Hysteresis, drift, backing, presliding and wear | 0 | 52 | 8 |

A softening pad looked catastrophic with an early current limit. Delaying it removed that particular interaction. The combined stress still destroyed the ability to return to gentle pressure and produced one trip across the three jobs. The backing model relaxes in 150 ms above the knee and recovers over one second. These are sensitivity probes, with no material data to assign probabilities. The [independent friction review](team/SIMAUDIT-REVIEW.md) found that damping did not explain a discrepancy at 2–5 µm. The two models still disagree on how much friction vibration can overcome. Preserve both.

The [Phidgets 3132](https://www.phidgets.com/?prodid=223) has a 780 g capacity, maximum hysteresis of 0.390 gf and a listed zero effect of 0.039 gf/°C. Five degrees can therefore use most of a quarter-gram tolerance. The data do not specify a complete reversal loop. The 1.95 and 3.9 mN amplitudes bracket two interpretations approximately. Neither is a measured loop. The [temperature and pose review](team/ATTACK2.md) makes zeroing in the working pose just before contact necessary for this proposal. With 2 g of sensing-side mass, a 5° rotation near horizontal alone changes the projection by 0.174 gf. Real wrist motion, cable strain and off-axis sensitivity still need a separate challenge.

## Individual scale calibration beats the trained correction on the broad population

A private calibration need not teach a model the quirks of every object. Measure the unloaded zero and a known weight, identify breakaway friction from initial encoder motion and fit relaxation during contact. A shared network can then be tested as a bounded correction. Keep it outside all protective decisions.

[Training](../../../../revc/force/affordable/personalize.py) generated 61,952 labeled observations from 512 synthetic fixtures on seed 69754218. It varied gain, zero, curvature and reversal memory. The evaluation used 96 other devices on seed 815203904, the full closed loop and previously stored [weights](../../../../revc/force/affordable/evidence/joint/trained.json). Both regressions saw raw force, its square, three reversal states, three lag states and a personal estimate. The network used 16 hidden units and a ±12 mN correction limit. Training truth never reaches the deployed correction.

| Controller | One gram / 96 | Squeeze / 96 |
|---|---:|---:|
| Remove personal gain after selection | 9 | 13 |
| Personal gain and predictor | 54 | 71 |
| Add linear regression | 53 | 72 |
| Add fixed reversal correction | 53 | 72 |
| Add neural correction | 48 | 72 |

The neural model lost six adjustment cases and gained none compared with the personal baseline. The 95% paired resampling interval for that change is −11.5 to −2.1 percentage points. It gained one squeeze success and lost none. This does not rule out improved learning on measured multi-axis histories. The synthetic teaching fixture is simpler than the deployment plant. Its generalization failure matters more than its training loss. The independent 96-device stress ablation above isolates the relaxation predictor from the gain correction.

### The case for calibration depends on the assembly

**Measure installed gain spread before investing in a calibration station.** The broad model assumes 10% standard deviation in gain and 20 mN in full-scale curvature. The [3132 specification](https://www.phidgets.com/?prodid=223) gives 800 µV/V with maximum rated output error ±800 nV/V, or ±0.1%, and maximum nonlinearity equivalent to 0.390 gf. Bare-cell limits cannot establish what the finished finger does. In particular, flexure geometry, preload and electronics may multiply the apparent sensitivity.

I reran [the comparison](../../../../revc/force/affordable/span.py) on another 96 devices, seed 819286791. The no-gain arm never sees a calibration weight, even during setting selection. All arms still zero the sensor, identify friction and use feedback. The tight case draws the bare-cell errors uniformly within their stated limits. The mounted case adds 1% standard deviation in gain. The broad case restores both original assumptions. These are alternative hypotheses. The same previously trained network ran unchanged.

| Assumed installed variation | One gram without scale / with scale / neural | Squeeze without scale / with scale / neural |
|---|---:|---:|
| Ideal mount, tight cell | 53 / 53 / 48 | 73 / 73 / 73 |
| Extra mounting scatter | 52 / 53 / 48 | 70 / 73 / 73 |
| Original broad model | 8 / 52 / 46 | 9 / 73 / 73 |

Under tight limits the same devices passed with and without the weight. With 1% extra scatter the net gains of one and three cases have paired 95% intervals spanning zero. The broad comparison recovered 44 and 64 cases without losing any. No arm in this probe tripped. The network never improved either count over plain calibration. This supports making the weight a diagnostic before treating it as a necessary adjustment. It does not remove the need to verify the installed sensor under real loads.

## The dead weight cannot perform the old self-test

The archived [station recipe](../../../../revc/force/affordable/team/final2/v_recipes.py) presses against a stop and checks force variation during the last 300 ms of a 4.5 N hold. It uses the **actual external contact reaction** plus 0.5 mN assumed noise per 20 kHz sample and averages into 1 kHz records. It tries full, zero and half load-dependent friction assistance until peak-to-peak force is at most 5 gf, otherwise keeping the smallest ripple. It also sets the station moving load to 15 g. Reproducing that result requires an independent instrumented stop with enough range, characterized bandwidth, noise, mounting stiffness and synchronized acquisition. A 200 g mass supplies a static scale point only.

The [alternative station](../../../../revc/force/affordable/station.py) models a settled 200 g load with 0.15% standard deviation for fixture error, a fresh unloaded reading, the unit's own moving mass and a fixed coupon. The same selection rule uses onboard force readings averaged to 1 kHz. The estimator never sees the true applied weight, true gain or object. A regression changes the future gap and surface and requires identical calibration constants. The original V2 station reuses noise streams by device index across populations. Its face and manufacturing draws include the population seed. The static alternative also changes the weight-error draw with the population. A self-reading sensor can miss its own distortion. Keep an independent reference for development and production sampling.

### The installed estimate exceeds $150 before qualifying the hardware

All prices below are US dollars per accepted hinge. Assume nine starts for eight working units, 24 shared axes, 80 station uses and $45/hour. [Installed arithmetic](../../../../revc/force/affordable/installed.py) retains the [original bill](../../../../revc/force/affordable/team/econ/bom.csv), [price breaks](../../../../revc/force/affordable/team/econ/prices.csv) and [amplifier pricing](../../../../revc/force/affordable/prices.csv). It charges for the extra observables. These are sensitivity estimates, not supplier quotes or an optimized minimum.

| Item | Static and onboard sensing | External reference |
|---|---:|---:|
| Original local parts | 53.32 | 53.32 |
| Board, robot and integration shares | 18.76 | 18.76 |
| Added sideways cell, converter channel and mount | 10.00 | 10.00 |
| Two preamplifiers and passives | 6.32 | 6.32 |
| Supply conversion and current sensing allowance | 16.48 | 16.48 |
| Labor including pad, second mount and calibration | 75.26 | 78.47 |
| Station | 3.31 | 83.13 |
| **Total from unrounded inputs** | **183.45** | **266.46** |
| Two hinges | 366.89 | 532.93 |

- The original $139.69 static calculation excludes several items above. The same uncorrected bill using the dynamic allowance costs $222.70. The [station model](../../../../revc/force/affordable/team/econ/cost.py) gives $60.06 plus $25 and four hours for the static fixture, or $265.06. The dynamic allowance uses $2,430 of weights, $500 of fixtures, $3,000 instrumentation and 16 hours, or $6,650. A leaner reference setup may cost much less. The intermediate gain fixture is $1,105 / 80 = $13.81 per hinge. It still lacks the dynamic signal.
- The shared supply was budgeted at 12 V. The [DRV8833](https://www.ti.com/product/DRV8833) operates at 2.7–10.8 V. Charge half of a $27.95 [6 V converter](https://www.pololu.com/product/2859) per axis as an allowance. Its typical 2.5 A figure applies at 24 V input. Verify operation at 12 V, simultaneous demand, thermal limits and returned energy. The present model assumes a stiff 6 V rail and cannot establish shared-power compliance. The $2.50 current sensing and limit allowance does not establish independent protection.
- At 2.5 V excitation the cell gives 2 mV at full scale. [TI's ADS131M08 data sheet](https://www.ti.com/lit/ds/symlink/ads131m08.pdf), revision B, page 18, table 7-1, gives 1.20 µV root mean square noise at 4 kHz and gain 128. That alone corresponds to 0.468 gf versus the assumed 0.106 gf. Charge for amplification unless the noisier path is qualified. The [related bridge calculation](BRIDGE.md) cannot establish actual noise after wiring or switching interference. The archived magnetic encoder price also carried an out-of-stock flag.
- A squeeze-only estimate without sideways sensing is $163.77. It loses the tested detection and placement observation. Eight axes sharing just eight station uses cost $237.18 each. An 80-unit batch with 800 station uses costs $173.51. Reaching $150 at the default assumptions needs about 39.6 fewer paid minutes per start from 89.2, or equivalent parts savings. The $19.35 annual motor replacement allowance excludes unknown pad, cable and recalibration costs.
- Shared parts and capital with unpaid labor allocate $102.18 per accepted finger. A standalone DIY estimate with one failed build, a laptop already owned, full eight-channel boards, minimum board buys, one added shipping allowance and the static fixture is $698.27 for a pair plus 8.46 personal hours. Eight cost $1,133.68 plus 17.38 hours. See `personal(2)` and `personal(8)`. These exclude taxes, rework surprises and tooling beyond the station.
- Across the $25, $50, $75, $100 and $150 commercial tiers there is no demonstrated qualifying design. The [cheaper FIT0483 alternative](team/TIER100.md) and [other architectures](team/README.md) remain useful counterexamples. $250 admits the static candidate on cost. $500 admits both. Neither has a supported ten-task result. The reference also lacks adequate rescue performance.

## What must change before any prototype decision

1. **Recover enough stroke without losing gentle control.** Compare a stiffer second stage, a different opening gap and a travel-aware grip strategy. Verify true detected rescues and placement on new populations with independent vertical contact refinement, free rotation, changing slip direction and uncertain table depth. Retain the 8 mm limit, peak forces, failures and 24-reference-win minimum.
2. **Establish the installed sensing errors.** A future separately authorized fixture should measure both axes independently through loading, unloading, changing angle, off-center touch and side loads. Capture the first 10 ms as well as minute-scale drift. Compare actual weight calibration, the onboard self-test, known applied loads and the external dynamic record. Reject a sensor or assembly that can silently validate its own error.
3. **Identify the moving mechanism.** Independently measure motor-side angle, output travel, current and contact under load and reversal. Determine presliding, capstan stretch, backlash, silicone relaxation, temperature and wear before choosing dither amplitude. Repeat after disassembly. Determine how often the finger needs to unload for a new zero.
4. **Prove the independent protection path.** Keep the manual restart and startup test, command age and communication-loss policy, independent current cutoff and mechanical support after a stop. The simulated processor can request a bounded local grip increase. An independent monitor must check the authorized force, motion, time and energy limits and be able to veto it. An ordinary host-command comparison can also veto a legitimate rescue. Neither that conflict, a stuck sensor, common power loss, regeneration nor simultaneous multi-axis loading is closed here. Recheck actual timing, failure responses and component protection before any energized work. [Release gates](../../../../VERIFICATION.md) remain open.

This review moved the [three parallel-study datasheet entries](DATASHEETS.md) intact out of the archived board log and checked the local PDF hashes. The restored log matches the pre-study version. The original C receipt covers 268 outcomes and 1,647 repository files. Checking the receipt does not rerun the historical hardware simulations.
