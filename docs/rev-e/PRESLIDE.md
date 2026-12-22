# A short sweep predicts the broad response, then misses small changes

**Make the controller check the actual pressure change before recommending a precision mode.** On 168 simulated installations a 384 ms restrained sweep recommended 164 settings. Four of those hit the existing displacement guard on the large command. On the tiny command **75 of 164** had at least 100% tracking error, as much error as simply holding the correct mean. Most of those same installations tracked the larger change well.

[Research basis](MESH-TEST.md) · [Unchanged comparison](DELIVERED.md) · [All 168 sweeps](../../reve/evidence/mesh_lab-sweeps.csv) · [Conditions](../../reve/evidence/mesh_lab-conditions.csv) · [Signals](../../reve/evidence/mesh_lab-signals.csv.gz) · [1,664 trials](../../reve/evidence/mesh_lab-trials.csv.gz)

## The same load can be held by many different currents

When a gear sticks, increasing motor torque slightly may leave the output torque unchanged. A regression that insists on one current for each output can reject a good dry-friction model. Instead find the upper and lower edges of the observed range and check them **in the forward direction**. Predict pressure from a new measured current. Keep the previous pressure until a moving boundary pushes it. This gave a 0.0034 bias-normalized error on the last part of the heavy dry sweep for development device 8600. The direct fit gave 0.0213. For the 220 Hz small dry mechanism the corresponding errors were about 0.0026 and 0.109. The estimates use different dependent variables. The distinction matters most while stationary.

The [host procedure](../../reve/controller/condition.py) requires trusted restraint and independent scaling. It subtracts a nominal inertial contribution from a filtered geared motor estimate and compares it with synchronous internal strain. A set of 12 changing requests moves between zero and 92% of the standing load. The device follows without friction compensation. Eight segments supply the friction fit. Four check new reversals with filter margins at the split. This exercise uses the calibrated, current-derived estimate for identification. Only the independent model scores true reaction.

- **Preview** for little detectable loss. Compensate known request delay and curvature.
- **Interval** for two consistent sliding limits. Use the 5th and 95th percentiles of normalized torque difference during appreciable load. The inferred coefficient is half their separation. The center tests offset. The C task chooses the direction-dependent correction from the signed change, and clips within the original envelope.
- **Memory** for distributed elastic deformation before sliding. Fit nonnegative weights for nine motion scales with a fixed friction ceiling and nine with a pressure-dependent ceiling. The [local C task](../../reve/controller/material.h) updates 18 bounded states once per 500 µs. Deflection comes from the request trajectory and nominal time constant. Realized force enters separately through feedback. There is no general motion observer in this comparison.

## Moving to a different microscopic friction law can reverse the answer

Use the [same fixtures](JOINT-TEST.md) with an additional 220 Hz small mechanism. Increasing the small gear's assumed stiffness from 54.41 to 85.98 N m/rad left the displacement rule unchanged. At 0.196 N m static pressure the required deflection fell from about 0.00360 to 0.00228 rad. Both are design assumptions for a loaded joint. No physical change to a wheel or gearbox is implied.

| Mechanism, positive pressure | Old feedback | Chosen correction | Error after correction | Tiny error after correction |
|---|---:|---|---:|---:|
| Small, 175 Hz dry | 101.0% | Interval | Four stops | 145.0% |
| Small, 220 Hz dry | 98.0% | Interval | 14.9% | 149.2% |
| Small, elastic friction | 70.5% | Memory | 8.9% | 179.5% |
| Small, smooth friction | 67.6% | Memory | 14.0% | 883.0% |
| Heavy, elastic friction | 29.5% | Memory | 9.7% | 70.4% |
| Heavy, smooth friction | 29.7% | Memory | 7.1% | 502.7% |
| D63 arm, elastic friction | 50.4% | Memory | 6.4% | 22.1% |
| GBM direct finger, low loss | 16.2% | Preview | 3.3% | 32.1% |

Median normalized error on the registered 50 Hz task, four development devices 8600–8603 for each row. Elastic and smooth examples use central yield travel 0.10 of nominal static displacement. Regular command magnitude and tiny signals are defined in the [earlier study](DELIVERED.md). The full set contains 42 matched conditions, including repeated ideal limits. There are only four independent electrical draws per motor. This is a development comparison.

The proposed settings completed 160 large tests. Their median error was 6.55%. For the 164 completed small changes the median was 69.82%. Four stations with additional pressure-independent friction on the small gear stopped at 13.1 ms during calibration. Four previously admitted original small gears hit the absolute twist check during the large task. The simulation also exercised unselected methods as separate counterfactual experiments. No trip can cause an automatic retry.

## Check the simulated material independently

[The fixture](../../reve/lab/preslip.hpp) models three friction contacts with shares of 20%, 50% and 30%. Each stores energy like a spring. The first law caps stress when a contact starts sliding. The second law approaches the cap smoothly with displacement using a Dahl equation. Both integrate work along a displacement step. A scalar solve balances rotor inertia, elastic effort, damping and average friction. A drop in available traction can dissipate stored energy. This is an engaged, fixed-output model. A loose gear, unknown tool or moving base requires separate evidence.

An [independent continuous solver](../../reve/lab/check_preslip.py) calculated the motion of six cases with constant friction ceilings, including reversals at 12.5, 50 and 95 Hz. The largest reaction discrepancy at three substeps was under 0.0076% of nominal standing load. Tightening the independent integrator changed the result by under 0.0000004% of that load. The [1,200 path integrals](../../reve/evidence/preslip-path.csv) also matched numerical quadrature within 0.000006% of traction cap. Those checks constrain implementation error. They cannot select the real contact law or prove accuracy under variable pressure.

Reproduce by running `python3 -Bm reve.lab.check_preslip` and `python3 -Bm reve.lab.mesh_cases --workers 4` under the shared queue. [Regression tests](../../reve/tests/test_material.py) exercise the C implementation, command envelope, invalid configuration, missing reference, calibration split, integrator accuracy and all recorded dispositions. Each run starts in a relaxed condition. Misleading initial history, worn bearings, biased scale and new sample timing require separate challenges.
