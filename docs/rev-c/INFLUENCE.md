# Measure shutdown, joint load and cooling before choosing a drive

**The nine-cell, 12 to 1 option has less room during a supply disconnect and more room during a powered hold.** For the first case, measure the late voltage trip and the capacitance that remains under load. For the second, measure temperature at the drive and torque at the load. If another joint can force the motor past the planned speed, bound that speed first. No tested option has demonstrated safe operation on hardware.

## The largest uncertainty depends on the task

The table shows the share of variation in a computed margin associated with each input, including interactions. Higher percentages make an input a better measurement target **within the ranges tested**. They say nothing about the likelihood of a failure. A positive margin means room below the study limit or above the required effort or voltage.

| Task | Reference margin | Lowest margin at tested endpoints | Largest contribution | Second |
|---|---:|---:|---|---|
| Nine cells, 12 to 1, supply cut at 6–12 rad/s | +0.88 V | −0.49 V | Late trip voltage 40% | Remaining capacitance 28% |
| Same drive forced to 12–24 rad/s | +0.88 V | −3.95 V | Joint speed 31% | Remaining capacitance 25% |
| Ten cells, 8 to 1, supply cut at 6–12 rad/s | +2.60 V | +1.14 V | Late trip voltage 49% | Remaining capacitance 24% |
| Same drive forced to 12–24 rad/s | +2.60 V | −0.05 V | Late trip voltage 40% | Remaining capacitance 27% |
| Nine cells, 12 to 1, powered x1 hold | +45.4 K | +20.5 K | Ambient temperature 78% | Local thermal response 11% |
| Ten cells, 8 to 1, powered x1 hold | +3.4 K | −38.8 K | Ambient temperature 46% | Local thermal response 29% |
| 12 to 1, loaded acceleration at 100 rad/s² | −5.22 N·m | −24.84 N·m | Output inertia 37% | Gravity load 22% |
| 12 to 1, same load at 49 rad/s² | +6.26 N·m | −10.50 N·m | Gravity load 32% | Motor torque constant 27% |
| Nine cells, 12 to 1, P50B source near three quarters used | +1.19 V | −1.31 V | Charge already used 62% | Additional sag 17% |

The [complete results](../../revc/evidence/influence.csv) include the same nine-cell x1 at 8 to 1. That combination has 13.7 K reference margin and loses 24.9 K at its unfavorable endpoint. The [ranked inputs](../../revc/evidence/influence-ranks.csv) contain the ranges, estimates and numerical uncertainty. Endpoint minima are evaluations of all combinations of upper and lower limits. A nonlinear model may have an interior extreme.

## Separate four different physics questions

- **Disconnect.** The [energy bound](ISLAND.md) uses six active 150 µF parts at 64–100% of nominal capacitance, 15–30 mΩ each. The assumed late trip shifts by ±1 V around 42.5 or 47 V. Delay spans 1–10 µs and phase current 62–72 A. Per-phase inductance spans 13.6–18.4 µH plus 1 µH of wiring. The motor constant spans 0.072–0.088 N·m/A. The comparison uses 50 and 55 V study budgets respectively. A 55 V budget exceeds the commercial controller limits. Terminal voltage and individual switch spikes need separate evidence.
- **Powered hold.** At 37.8 V and 15 kHz compare the 20 and 30 A stationary demands. At 42 V and 17 kHz use 30 A. The [x1 estimate](JUNCTION.md) uses the nominal hottest rotor orientation and a 125 °C junction screen. Air temperature spans 25–50 °C and board cooling resistance 1.9–3 K/W. Change the board loss fit by ±10%, local temperature rise by ±20%, transistor resistance by ±10% and phase resistance between 35 and 60 mΩ. These vary the board and local temperature estimates separately. Actual errors could be correlated. This test does not simulate a current reduction or a warm pulse.
- **Loaded acceleration.** The [joint budget](GEARBOX.md) preserves the same moving body and rotor across both transmissions. Change each inertia by ±25%, the 17.28 N·m gravity load by ±20%, and extra drag by 0–5% of the reference load. Vary the motor constant by ±10%, efficiency from 80 to 95% and available current from 90 to 100% of 60 or 40 A. This is a torque balance at the acceleration limit. It omits feedback transients and backlash.
- **Source voltage.** The [discharge calculation](SOURCE-WINDOW.md) uses five parallel paths, 70–80% of typical charge removed, and current between the ordinary and two-urgent reservations. Allow 0–6 mΩ extra, 0–0.10 V per cell additional sag and ±0.03 V of graph error. Both P50B examples cross the required voltage in the tested range. The P45B cases retain 0.18 and 0.23 V at the worst endpoints. Different nominal capacities prevent a direct comparison at equal remaining energy.

## Reproduce and challenge the rankings

[The adapter](../../revc/influence.py) verifies the pinned source and dependencies and runs [the vectorized equations](../../revc/tools/uncertain.py) offline. It uses a scrambled Sobol sequence with independent uniform ranges, seed 26742 and base sizes 1,024 and 4,096. The smaller design reuses the prefix. The 15 engineering cases contain 524,288 evaluations. An additional 20,480 evaluations exercise the analytical Ishigami model. The [SALib guide](https://salib.readthedocs.io/en/latest/user_guide/basics.html) explains the main and total contributions. Total contributions can overlap.

- All 15 reference margins reproduced the earlier tables within 0.00001 in the listed units. All 1,024 disconnect endpoints agree with the original scalar equations within 10⁻¹⁰ V. At 192 thermal endpoints, a full sweep of 360 orientations shifted the worst temperature by at most 0.0056 K.
- The maximum change of an index under fourfold refinement was 0.0149 or less. The largest approximate 95% half width from 64 bootstrap resamples was 0.0413 or less. Flag changes above 0.03 or half widths above 0.10. Keep overlapping leading intervals unresolved. These checks assess numerical stability under the stated model.
- For the analytical control, the third factor has no first-order effect. Its total share is 0.24368. The estimate was 0.242. The test rejects any control index more than 0.04 from its exact value. Source, equation, package and input hashes are in the [run record](../../revc/evidence/influence.json).

Use `python3 -B -m revc.influence` with the [local dependency cache](../../revc/README.md). [SALib v1.6.0](https://github.com/SALib/SALib/tree/c8b2be52a136d861caf4b1e53a4dae2e036ee390) by Takuya Iwanaga, Will Usher, Jon Herman and contributors ran unmodified under the MIT license. The commit is unsigned. The offline check matches the approved commit, tree, file digest and notices. The signed package extraction is temporary and the worker has no network access. See [Iwanaga et al. 2022](https://doi.org/10.18174/sesmo.18155), [Herman and Usher 2017](https://doi.org/10.21105/joss.00097) and the [mjbots numerical reference and license](../../revc/reference/mjbots/README.md).
