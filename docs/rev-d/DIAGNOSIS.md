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
