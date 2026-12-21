# Check whether an unfamiliar motor needs a long calibration

**A short fit must predict new settings before the controller can offer advanced modes.** This auxiliary experiment compares changes in voltage as motor speed changes. It does not identify torque under load, prove magnet safety or authorize any motion. The [E1 terms](EVALUATION.md) still apply.

## Hold back complete current levels

We inspected the seven public motor fixtures and saw offsets as large as 176 mV near zero direct current. Use levels 0, 2, 4 and 6 for fitting, ordered by increasing magnitude. Withhold 1, 3 and 5 for comparing models. The split is an internal diagnostic on already public data. A separate untouched test is needed to claim generalization.

At fixed direct current the torque-producing axis sees a voltage induced by rotation. Subtracting the estimated winding drop leaves the product of electrical speed and a magnetic term called flux linkage, plus an unknown voltage offset. The published data provide the already processed voltage. Compare the slope against the change in that voltage per change of speed. Keep the largest error. Also report disagreement in millivolts over the actual speed span. Exclude all three withheld levels from fitting and choosing complexity. Do not score the ability to predict the offset from the test itself.

| Fit | Levels | Claim under test |
|---|---|---|
| Origin | 0, 2, 4, 6 | Ignore voltage offset. Use a curved magnetic response. |
| Constant inductance | 0, 2, 4, 6 | Separate voltage offset at each level. Fit magnetic response as a line. |
| Current-dependent inductance | 0, 2, 4, 6 | Fit a parabola instead. |
| Limited range | 0, 2, 4 | Fit the parabola without reaching the strongest represented current. Level 5 then requires extrapolation. |
| Short span | 0, 2 | Fit a line. This is deliberately weak at high currents. |
| Bracketed table | 0, 2, 4, 6 | Interpolate adjacent flux slopes directly. |

Use ordinary regression with one offset per fitted current for the line and parabola, giving each voltage sample the same weight. Keep any poor local regression or nonmonotonic point. Report separately whether the fitted curve can support positive incremental inductance over the range. As a new diagnostic, flag any test slope error over 5%. This threshold is for analysis. A real drive must budget the resulting voltage and current error against its available control authority, phase margin and independent limits.

## Compare to the published software independently

Read [the frozen fixtures](../../reve/reference/magnetics.tsv) as data. Recompute all-sample estimates using centered data and singular value decomposition. Check the upstream median rejection and straight-line fallback separately. Compare flux linkage within 1 nanoweber and inductance at the two ends within 0.001 microhenry. Keep the source implementation and any disagreement visible. This part is an arithmetic cross-check only.

Test a second ambiguity by adding a constant 160 mV offset, then a speed-dependent 8% scale error to every observation. An estimator can reject the first using voltage differences. A perfectly consistent gain error is indistinguishable from another motor without an independent reference.
