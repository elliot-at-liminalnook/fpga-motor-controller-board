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
