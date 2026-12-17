# Startup can check direction without proving grip accuracy

**Keep independent evidence of output motion and at least one known force.** A reversed motor and a reversed encoder can tell a consistent story. So can two identical fingers wired to each other's sockets. A station needs a physical observation tied to the actual location.

[Signal model and decision logic](../../revd/diagnosis.py) · [repair policy](../../revd/repair.py) · [fault regressions](../../revd/tests/test_diagnosis.py)

## Test what a station could know

These are synthetic readings with explicit error allowances. They are an information study. They do not establish that a real test can acquire every signal as accurately, quickly or safely. The controller in the manipulation benchmark runs the numerical motor and electronics. This diagnostic screen uses algebraic approximations of the separately proposed checks. No physical operation is authorized.

| Procedure | Added observation | What can still fool it |
|---|---|---|
| Internal | Resistance, connector continuity, magnetic field strength, free direction, inferred motion per current, motor voltage per speed, reversal distance, coupon contact and approximate line tension | Both direction signs reversed, swapped complete channels, correlated conversion errors |
| Weight | Settled zero and nominal 200 g load through the fingertip | Wrong mass, a bypass engaging only above the first force |
| Witness | Independent indexed output direction, six-millimeter interval, clearance, seating, clamp and take-up indicators, lateral response | Same registration error on the fixture, wrong strip stock |
| Lever | Second load from the same weight through a nominal three-to-one mechanical advantage | Wrong weight biases both readings equally |
| Strip | Additional independent 20 g equivalent deflection test on an uncoupled linear guide | Twisting, poor edges, abnormal end restraint and errors in inferred free length |

The witness station assumes a shared fixture. The clamp indication is a proxy for a load-indicating washer with 15% log variation. The six-millimeter interval has 32 µm scatter plus common tool error. The 20 g test assumes 60 µm displacement noise and a free guide before engagement. The initial allowances for elapsed time include passive checks, one weight reading, lever and strip tests where used, brief motion and coupon checks and storage. Allow separate human handling and a retest. A passive scale jig, readable latch and guided fixture are proposals. Internal checks alone require no external mass but assume meaningful motor and force readouts.

## Repair only the suspected module

The decision function receives synthetic observations and nominal test mode. Physical truth remains private until scoring. Apply the first action from the test sequence. Replace or reseat the indicated module, draw new assembly errors for those operations and retest once. A first pass, even a false pass, receives no repair. A failed action can preserve a defect or create a new one. A nonfinite result remains held. Assume 94% compliance with the requested action, then vary it. No measured builder compliance is available.

In addition to the [mechanical checks](BUILD.md), require the fitted gain to leave at most 0.08 N error at 4.5 N. This leaves 0.02 N of the 0.10 N absolute task allowance for other errors. The separate high-consequence subset includes reversed drive, inverted or crossed channels, load bypass, shorted or weak drives, frozen shear, especially short travel, axial instability and gain error exceeding 0.25 N at 4.5 N. It is an incomplete hazard screen. A held socket, thermal budget, independent shutdown authority, stale command handling and unpowered load support remain separate requirements.

## One repair helps, but the dashboard can be wrong

The [first comparison](../../revd/evidence/repair.json) covers 1,500 simulated robots with 48 axes each (seed 788150197). Outcomes below use the wider cassette. Base error rates remain hypothetical. An apparent zero for one category only applies to these draws and to the high-consequence subset above.

| Procedure | Correct ready at start | False ready at start | High-consequence false ready | Correct ready after one action | Fully ready 48-axis systems after action |
|---|---:|---:|---:|---:|---:|
| Internal | 68,948 | 841 | 165 | 70,644 | 688 |
| Weight | 68,981 | 706 | 60 | 70,776 | 728 |
| Witness | 68,909 | 119 | 0 | 71,346 | 1,001 |
| Lever | 68,909 | 119 | 0 | 71,468 | 1,080 |
| Strip | 68,909 | 119 | 0 | 71,468 | 1,080 |

With the lever, 119 of 2,946 bad starts passed undetected. The test also rejected 145 of 69,054 usable starts. After the one allowed action the display showed all axes ready on 1,160 systems. Only 1,080 really cleared this screen. Independent arithmetic gives 70.05% (99.261% raised to 48) against the 72% system simulation. For 24 axes the corresponding observed count was 1,254 of 1,500 systems. Shared problems concentrate failures in some builds.

Station budget excluding human handling was 69 s at the median and 111 s at the 99th percentile for the lever. The strip procedure adds 15 s per attempt and brought the 99th percentile including retests to 141 s. It adds no value for the wide support in this particular baseline. Substituting the thin guide makes it valuable. The lever missed 22,000 high-consequence starts with the thin guide. The strip procedure missed 30. A free deflection test cannot certify buckling or detect fatigue.

For each separate fault injection use 4,800 new starts. The lever procedure missed all or part of several problems, including 386 passes with a bad pad and seven with the weak-motor substitution. In the original scorer a weak substitution is flagged separately as high-consequence even when the motor constant happens to meet the functional envelope. Keep both columns. The correction rule also misclassifies a shorted winding as a plug issue. Preserve this comparison when testing better decisions.

A 4% heavy common weight caused 68,994 first passes to use the wrong gain in the strip procedure. None met the gain screen. A common error can survive a precisely repeated test and correct ratios. An independent reference, a bounded factory span or a held result is necessary. Greater spread (1.35×) produced two high-consequence false ready outcomes after repair even with the wider guide.

## The revised check is near the target only under favorable assumptions

**Keep the physical checks and require an independent scale.** The revised [station](../../revd/coach.py) achieves 45,729 correct first acceptances in 48,000 starts (95.27%). After at most one guided correction and retest it reaches 47,769 (99.52%). A 95% interval resampling the 1,000 simulated robots spans **99.45–99.59%**. This is too close to establish 99.5% even within this assumed population. A hidden defect still passes in 13 starts. Six involve fit, six the pad and one the drive. A wider manufacturing spread drops corrected acceptance to 98.61%. Triple the error opportunities, apply the partial wear scenario and increase log friction spread from 0.27 to 0.38, and only 336 simulated 48-axis robots out of 1,000 clear every screen.

[Recorded comparison](../../revd/evidence/coach.json) · [Learned coefficients](../../revd/evidence/coach_weights.json) · [Independent checks](../../revd/tests/test_coach.py)

| Station policy on fresh wider cassettes | First good | False ready | Good after action | False ready after | Fully good after, 24 / 48 axes |
|---|---:|---:|---:|---:|---:|
| Original lever logic | 45,747 | 72 | 47,621 | 75 | 846 / 715 |
| Correct motor repair and add 100 g comparison | 45,747 | 72 | 47,719 | 75 | 877 / 779 |
| Also check friction, second coast and compression by formula | 45,729 | 13 | 47,769 | 13 | 890 / 809 |
| Same extra readings with a fitted classifier | 45,746 | 24 | 47,761 | 24 | 888 / 802 |

Seed 67785509. Compare every method on the same 48,000 starts. Disallow every flagged high-consequence substitution even if its motor constant is in range. A shorted winding needs a motor replacement. Correct-ready and hazardous acceptance are now mutually exclusive. The readiness display still overstates fully good systems, 819 reported versus 809 actual for the 48-axis formula case. Simulated median and 95th percentile station time are both 90 seconds including retests. The 99th percentile is 139 seconds and the maximum is 180. Human handling and the separate motor tuning trial take additional time. With only 65% successful adherence the corrected count drops to 47,163. These screens do not yet include blocked screw holes, a duty cycle or all ten functional tasks.

The formula uses nominal motion per motor turn, an output mark and two electrical coasting measurements to convert breakaway current back to an estimate of friction. At about 5.88 N on a marked coupon, compare the measured compression to 0.25 mm plus a fraction of the available pad thickness. Assume 40 and 50 µm standard deviations on compression and thickness readings. This requires a registered optical view or an equivalent gauge. Do not charge this time as a purely software operation. The alternative fits three regularized logistic regressions on a deliberately difficult simulated mixture of four architectures. The 47,202 surviving training examples contain just 289 bad drives, 216 bad pads and 12 bad clamps. At inference the classifier can request work on a part that would have passed. It cannot override any veto. The combined version offered no additional corrected starts here. On shifted lots the formula missed 78 corrected starts and learning missed 314. This only compares these particular models. A deliberate wrong-axis challenge passed **one of 4,800** starts with all methods. A single status bit is inadequate proof of wiring. The physics screen rejected every forced weak drive and bad pad in these 4,800 starts each.

### Two references can agree and still be wrong

The [current 3132 listing](https://phidgets.com/?prodid=223) implies a raw span tolerance of ±0.1%. The [2011 3132_0 sheet, page 2](https://cdn.robotshop.com/media/p/phi/rb-phi-117/pdf/datasheet-3132.pdf#page=2) lists 0.8 ± 0.1 mV/V, or ±12.5%. These describe different documents for the same product code. They do not establish the delivered lot's distribution. With uniformly distributed ±12.5% spread, the unchanged 6% acceptance limit rejects many otherwise compensable parts. Only 32,609 of 48,000 clear after one action with the formula. Obtain exact lot evidence before relying on a factory value.

A second, independently sourced 100 g check (0.2% assumed shared standard deviation and 0.08% placement variation) catches all false ready cases when the 200 g weight is 4% heavy. Hold if its inferred reading differs by over 1.2%. A narrower 2.2% prior on nominal span alone still lets 16 initial errors through. Adding the same 4% bias to both weights lets **47,782 wrong calibrations** through after one action. Weighing both objects with the same miscalibrated scale can create this failure. A shared electrical reference cannot establish the mechanical transfer.

For the quoted uncertainty, repeat each integer 0–48 by the corresponding number of robots in `final.needs48` under `baseline.physics`. With NumPy generator seed 37 sample 5,000 rows of 1,000 with replacement. Subtract each row's mean divided by 48 from one and take the 2.5th and 97.5th percentiles. That excludes model bias, uncertainty in assembly rates and hardware defects absent from the model.
