# Setup should measure a change in voltage before trusting the motor label

**Use a short differential estimate first and check another setting before offering a wider range.** On seven [published mjbots test datasets](../../reve/reference/magnetics.tsv), assuming zero unwanted voltage at zero direct current changed the inferred magnetic strength by 1.3–15.0%. Accounting for that offset and fitting a simple curve brought the median error at withheld current levels down to 0.57%. Two errors still exceeded 5%, including a 15.61% miss. Keep advanced modes disabled outside validated conditions.

The first sentence compares two calculations on the same data. We have no independent measurement of absolute magnetic strength on these motors. The test does not establish real-world setup accuracy.

## A moving motor partly acts as a generator

A spinning rotor induces voltage even without useful torque. Its change with speed tells us about the rotor magnets. In sinusoidal operation that same magnetic field produces torque from a particular component of winding current. Technically this is the quadrature current, written *Iq*. Another component, *Id*, changes the field along the magnet axis. Negative *Id* can reduce the voltage needed at speed. This is **field weakening**. It consumes current and can make a drive unstable or damage the motor. The [vendor guide](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/docs/guides/field-weakening.md) explains why it requires separate calibration.

**Take a difference.** Suppose the voltage estimate is always 160 mV high. At one speed we cannot tell that extra voltage from stronger magnets. With several speeds, a common offset falls out of the change. In a controlled test, forcing the line through zero gave 3.181 milliwebers instead of 2.500. Allowing the offset recovered 2.500. A second test added 8% gain error and returned 2.700 with a perfect fit. Only an independent scale reference can detect that error. A weber is a volt-second. Here the result is volts per electrical radian per second.

The calibration data contain processed samples of electrical speed and a voltage with an estimated resistive drop already removed. [The documented method](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/lib/python/moteus/ld_measure.py) groups medians by *target* direct current. We lack time traces of achieved current and an independently calibrated reference for these fixtures. They are external software test inputs.

## Labels, model inputs and test values differ

| Motor | Data to retain separately | What the discrepancy changes |
|---|---|---|
| [mj5208](https://mjbots.com/products/mj5208) | Listing 330 rpm/V. [Earlier maker experiment](https://blog.mjbots.com/2025/04/24/improving-motor-constant-calibration-in-moteus/) and model 304. Test fit equivalent 308.65. | A nominal torque constant calculated from the retail label alone is about 6.5% lower than the fit implies. |
| [MAD 8318](https://mad-motor.com/products/mad-components-8318-ipe-for-agriculture-drone-motor) | Listed option and model 120 rpm/V. Earlier experiment 115. Test fit equivalent 117.4. | The model uses 20.8 mΩ per phase. The earlier study reports 15 mΩ. Keep device and lead differences visible. |
| [GBM5208-75T](https://www.rctimer.com/rctimer-gimbal-motor-gbm5208-75t-p0448.html) | Current page 80 rpm/V and 15 Ω without terminal definition. Earlier experiment and simulation 25.5 rpm/V and 7.545 Ω per phase in the model. | If 15 Ω is lead-to-lead, halving it gives good agreement in resistance despite a factor of 3.14 between speed constants. This motor has no matching saturation fixture here. Verify winding identity separately. |
| Small HT1105 | The [calibration study](https://blog.mjbots.com/2025/04/24/improving-motor-constant-calibration-in-moteus/) reports 298.5 µH with the meter across two phases. The simulator uses 698 µH per phase. | Avoid assuming equal terminals, matching frequency or a particular sample. The author explicitly excludes this motor from aggregate inductance errors. |

We converted the fitted intercept in magnetic flux to *Kv* using 60 divided by 2π, the number of pole pairs, √3 and that flux. The units are mechanical rpm per volt of line-to-line sinusoidal peak voltage. The corresponding small-signal motor torque per ampere of peak phase current is 1.5 times pole pairs times flux at *Id* = 0. Measurements at the gearbox output still require another sensor. Retail, model and test units can differ.

## A small model beats a shortcut on typical samples

The [comparison rules](MAGNETICS-TEST.md) hold out three whole direct-current levels per motor. Fitting data include 10–26 speed points per motor depending on the method. Compare change in voltage divided by change in speed, estimated by the straight-line slope within each hidden group. Count all 21 groups per method. The last column compares predicted voltage change with the observed two endpoints. It includes noise in those endpoints.

| Method | Median absolute slope error | Above 5% | Worst | Largest endpoint miss |
|---|---:|---:|---:|---:|
| Assume no voltage offset | 1.85% | 3 | 18.86% | 198 mV |
| Constant inductance | 1.26% | 2 | 15.21% | 123 mV |
| Current-dependent inductance | 0.57% | 2 | 15.61% | 132 mV |
| Same curve with limited range | 0.90% | 2 | 8.26% | 104 mV |
| Short two-level fit | 2.85% | 5 | 26.89% | 363 mV |
| Straight interpolation between neighbors | 0.72% | 2 | 14.63% | 112 mV |

**Inspect the misses.** The curved fit misses the hoverboard group at −2.28 A by −6.20%. It misses the spindle group at −14.53 A by +15.61%. The latter group has the weakest individual speed fit, with a coefficient of determination of 0.968. Such a regression can look convincing on screen. The measured slope even rises again at a more negative current. Repeat those levels, check for saturation and log actual direct current and terminal voltage. No data justify declaring a particular sensor faulty. The apparently better worst result of the limited fit extrapolates into that range. It has no guarantee on another motor. See [all predictions](../../reve/evidence/magnetic-hidden.csv).

## Keep small-signal and average inductance separate

For direct current *d*, the fitted flux curve is a constant plus *B d + C d²*. The ratio of the added flux to current is *B + C d*. The local slope governing a small, fast change is *B + 2 C d*. These quantities coincide at zero. On the mj5208 fit, the intercept gives 28.46 µH. Near −24.79 A the ratio reaches 57.42 µH while the derivative reaches 86.38 µH. Choosing one constant for steady voltage and fast current transients may miss both. The derivative depends on the quadratic assumption and requires independent dynamic validation.

Our [independent solver](../../reve/lab/magnetic.py) removes one intercept per group by centering observations and solves for flux by singular value decomposition. It matches all seven [published full-data comparisons](../../reve/evidence/magnetic-comparison.csv) within 1 nanoweber and 0.001 µH at both ends after matching rejection and fallback rules. The [public solver](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/lib/python/moteus/ld_saturation.py#L164-L187) uses unit weights in the implementation despite its opening description suggesting a preference for fast points. Centering naturally gives more influence to groups spanning more speeds. The hoverboard reference discards level 1 and falls back to constant inductance. Our withheld-level comparison retains every test case.

## Evidence and attribution

**260 processed values in 49 groups underpin this result.** [Reproduce locally](../../reve/README.md#test-magnetic-identification-on-public-data). Source by [mjbots Robotic Systems, LLC and contributors](https://github.com/mjbots/moteus/tree/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5), © 2026 where marked, under [Apache License 2.0](../../revc/reference/mjbots/LICENSE). Commit `dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5`. We verified the [pinned files](../../reve/evidence/magnetics-sources.json) against the stored Git tree, independently calculated statistics for each current level and extracted numerical inputs from [MPAT](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/docs/mpat.html#L2764-L2952), the manufacturer's motor performance tool. [Derived inputs](../../reve/evidence/motor-levels.json) retain source and license information. No upstream script runs. No hardware was accessed.
