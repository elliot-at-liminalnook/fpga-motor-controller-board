# Check that the surface can take weight

**A low reading can mean a table, a lost object or a bad sensor.** In one simulation a change of 0.088 N in one channel was enough to make the controller open its fingers while a 10 g object was hanging. A small extra motion helped distinguish these situations. A faster check created a new route to the same failure.

## Waiting for quieter readings did not fix a false zero

I left the original [release conditions](HANDOFF.md) in place. Then I lowered the effective table by 1.5 mm and changed the measured weight at the start of the descent. The fixture subtracts the weight minus 0.010 N, divided between both sensors. This deliberate error imitates an accidental adjustment of zero under load. Sensor noise, gain errors and sample times remain active. The controller never sees the true weight or contact. This is a challenge to the decision rule. It does not predict how often a pair of sensors could fail that way.

Each row reuses ten pairs of drives with guided loads from 10 to 360 g. One test keeps the table and the original readings. Its partner has both faults. The correct decision on the second test is to inhibit the planned release. The 100 ms continuation only demonstrates a grip while power and feedback remain available.

| Readout and check | Added movement | Time after final approach | Completed on table | Opened without support | Largest excess on table, 5 ms average in healthy case |
|---|---:|---:|---:|---:|---:|
| Mixed, weight only | 0 | 280 ms | 10/10 | 8/10 | 0.118 N |
| Mixed, weight only | 0 | 520 ms | 10/10 | 8/10 | 0.118 N |
| Mixed, resistance to motion | 12 µm | 520 ms | 10/10 | 0/10 | 0.183 N |
| Precision, weight only | 0 | 280 ms | 10/10 | 10/10 | 0.042 N |
| Precision, resistance to motion | 12 µm | 520 ms | 10/10 | 0/10 | 0.127 N |
| Precision, resistance to motion | 3 µm | 520 ms | 10/10 | 0/10 | 0.042 N |

The largest loss on impact when opening without support reached 2.10 millijoules in the longer wait case. The rigid inelastic table has no rebound. Read the [results](../../../revc/force/evidence/support_test.csv) and [individual trials](../../../revc/force/evidence/support_cases.csv) together. A negative value for reaction minus weight means the surface carried less than the weight, including zero when the object never touched.

## A free object follows a slow movement

After 180 ms of wrist correction, I pause the velocity command and apply two smooth downward and return movements over 240 ms. The first and last points have zero speed. All motion still counts against the same 4 mm/s and 0.32 mm limits. The controller keeps checking for missing, stuck and excessive readings. At the end it compares just the force variation in time with the requested displacement. An unknown constant sensor offset drops out of that comparison.

I require an apparent stiffness of at least 5,000 N/m, about half of what two unslipped pads would supply. With the mixed readout and the 12 micrometre movement, all supported cases gave **7,524 to 12,627 N/m**. All suspended cases gave **−3,558 to 2,009 N/m**. The 3 micrometre movement would require repeatable motion at that scale at the actual fingertip. The simulation prescribes this motion exactly. Backlash, arm compliance or a poor reference could erase the distinction.

## Inertia can look like support

A heavier object cannot follow a fast hand reversal. Even in the air it will then push back. For a separate check, replace both pads with a single vertical spring of stiffness K and the suspended object with mass m. The spring stretches by the difference between hand and object displacement. Its force equals K times this stretch. The mass times acceleration equals that force after removing gravity. At a repeating angular frequency ω the force per unit hand motion is therefore

```text
                    m ω²
apparent K = K × ─────────
                  m ω² − K
```

The 12% early-slip area deforms 55% as far as the rest before slipping. Before any slip, the pair gives K = 2 × 4,600 × (0.88 + 0.12 / 0.55) = 10,103 N/m. A 360 g free load on this spring resonates at about 26.7 Hz. At 8.33 Hz the ideal response is negative. At 33.33 Hz it is positive and exceeds the response on a rigid table.

In [the full simulation](../../../revc/force/evidence/support_band.csv), case 4 gave −581 and +24,150 N/m at those two rates. The second reading released the hanging object, which hit the surface with 1.84 millijoules of loss. There are just two cycles. The model also includes damping, electronic delays, tilt and nonlinear friction. They matter near resonance. Even at 25 Hz one of four tested grips failed. **Do not shorten the test without finding the mechanical modes of the whole assembly.** A separate set of softer pads also lost the heavy object during the lift. Those cases do not demonstrate correct support detection.

## Optical sensing can use the movement already present

Before the table takes the weight the pads stretch. We can track this displacement optically and look for it to disappear. At 10 g the deflection is only about 10 micrometres, comparable with a single 8 micrometre optical count. The simulation uses 125 readings per second with independent 6 micrometre errors, plus drift in the challenge. Real surfaces may not track at all. See [optical assumptions](PICKUP.md) and [evidence from actual placement experiments](SOURCES.md#contact-with-a-table-needs-its-own-evidence).

I compared the final 40 ms of carried position and the last 40 ms before opening. I required relief of at least half the expected deformation. In the first ten pairs this passive check could reject the bad releases using either readout. With fresh objects, warm errors and a 20 micrometre per second drift, this simple check would still have released three suspended cases with mixed readings and four with precision readings.

I then fitted displacement to time and the commanded vertical acceleration from 430 ms before the descent until 240 ms into it. That lets the controller predict how the optical zero would move while carrying a free load. It compares the last 100 ms against this prediction. The change must exceed both half the expected deformation and 2.5 estimated standard deviations. A steady bias and a constant drift are easier to remove than slip or an abrupt change in lighting. This fit cannot authenticate a measurement.

| Warm readings and added check | Table 60 µm higher | Table 60 µm lower | False releases with zero shift and missing support |
|---|---:|---:|---:|
| Mixed, optical fit | 8/10 | 7/10 | 0/10 |
| Precision, optical fit | 8/10 | 8/10 | 0/10 |
| Mixed, 12 µm movement | Unrun | 8/10 | 0/10 |
| Precision, 3 µm movement | Unrun | 10/10 | 0/10 |

[Challenge results](../../../revc/force/evidence/support_drift.csv) and [individual traces summarized at the decision](../../../revc/force/evidence/support_drift_cases.csv). The optical drift was +20 µm/s for the higher surface and −20 µm/s for the lower one. The two active tests use +20 µm/s during normal placement and ignore the optical indication. All suspended trials use −20 µm/s. These sets reuse objects and sensor histories. They establish specific failures and conditional improvements. They cannot establish a release failure probability.

Require a separate way to support a hazardous load. The table is rigid, the block cannot tip and the wrist has prescribed motion. A real release check still needs a stable contact patch, a bounded additional force on the object, trustworthy position and a response to delayed or absent support. Code and replay instructions are in the [force laboratory](../../../revc/force/README.md#test-the-weight-reading-before-opening).
