# One precise voltage measures grip. Six others explain why it changed.

**The simulated scale could resolve a one gram-force change even when its absolute reading was badly wrong.** With short leads and stable electronics, 95% of the errors in the change were below 0.040 gram-force (gf) after 10 milliseconds. A single precise voltage by itself missed absolute force by 7.34 gf at the 95th percentile. Use the additional signals to correct contact location and side load. Keep a separate slip sensor in contention.

These are static measurement tests on the [four-strip spring](HUB.md). They do not include the motor loop or prove that a finger applied the requested force. See the [results](../../../revc/force/evidence/fingertip.csv), [source data](SOURCES.md#measuring-force-at-a-small-flexure) and [rerun instructions](../../../revc/force/README.md#sensing-grip-and-side-load).

## Reorder the same eight gauges to get a quieter grip signal

Each strip carries a resistor on each face. Bending lengthens one and shortens the other. Tension stretches both. Connect opposite strips in two series strings. From the low end to the high end, use these orders.

| String | First | Second | Third | Fourth |
|---|---|---|---|---|
| X | Top +X | Top −X | Bottom +X | Bottom −X |
| Y | Bottom +Y | Bottom −Y | Top +Y | Top −Y |

Measure between the two halfway points. **The four bending signals add before the first amplifier.** Subtracting the two halves of a single strip would throw away most of its tension signal. I also read all three junctions of each string relative to one quarter, one half and three quarters of the excitation voltage. Differences between junctions separate bending on one side from pulling on a pair. These channels help correct the main reading even though they are individually noisier.

I compared one TI ADS131M06 six-channel converter, the same device plus one precision ADS1235 across the midpoints, and six separate precision channels. The mixed pair costs roughly $25 in single-quantity converters or $17 at 100 each before reference, power, filtering, cabling, filtering software and assembly. The gauges and calibration could easily cost more.

| Simulated readout | Absolute error | Change error | Sideways error |
|---|---:|---:|---:|
| Six-channel alone, one sample | 1.224 gf | 1.733 gf | 47.53 gf |
| Mixed, one sample | 0.215 gf | 0.276 gf | 47.57 gf |
| Six-channel alone, 10 ms | 0.159 gf | 0.194 gf | 5.72 gf |
| Six precision channels, 10 ms | 0.082 gf | 0.045 gf | 1.71 gf |
| Mixed, 10 ms | 0.078 gf | 0.033 gf | 5.73 gf |
| Mixed, 10 ms with filter overlap | 0.079 gf | 0.040 gf | 7.62 gf |

All entries are 95th percentiles. Sideways error is the magnitude of the two-component error. The first five rows assume white noise at the output sample rate. The last treats the input noise as white and accounts for overlapping windows in the digital filters. The calculations keep the single-sample noise fixed. Neither includes aliasing from the power stage, timing skew or measured low-frequency drift. The 10 ms window assumes steady loads throughout.

With filter overlap all 6,912 changes fell within ±0.25 gf. **33 of 6,912 starting readings missed that band.** At 10.5 N the 95th percentile starting error was 0.178 gf. The largest error anywhere was 0.554 gf. Repeated cases share a simulated mechanical structure. The fractions do not estimate production yield.

## Stable offsets disappear when taking differences

The body sees the same lateral force and contact point before and after the extra gram-force. That cancels much of a slowly changing calibration error. A rolling, warming or slipping object can defeat the cancellation.

| Change after calibration | 95th percentile absolute grip error | Sideways error |
|---|---:|---:|
| Independent ±0.1 °C lead changes, 1 m pairs | 0.831 gf | 17.62 gf |
| Uniform +0.1 °C, same pairs | 0.078 gf | 5.75 gf |
| Independent ±0.1 °C, 20 mm pairs | 0.080 gf | 5.72 gf |
| Independent residual strain up to 1 part per million | 1.217 gf | 24.85 gf |
| Auxiliary scale error +1%, with filter overlap | 0.511 gf | 311.49 gf |
| Residual ratio within ±50 parts per million, with overlap | 0.079 gf | 7.67 gf |
| Combined short leads, 1 °C converter change, tracked ratio, strain up to 0.25 part per million | 0.261 gf | 10.55 gf |
| Same, residual strain up to 0.05 part per million | 0.098 gf | 8.72 gf |

The first four rows use independent output noise. The last four include overlap. A 1% change multiplies the built-in mismatch of the resistors, which the electronics had subtracted only at the original excitation. A supply change can imitate a very large tangential force. Both converter references need to follow the excitation, with a separate validity check. The ±50 parts per million case specifies an assumed residual. It raises a hardware question for a future review.

**Do not substitute these sideways figures into the lifting study without checking the result.** Even 7.62 gf is 75 millinewtons. Measuring the small stretch of a wide blade is a poor way to track incipient slip. If the pad touches something, never reset the zero just because force looks steady.

## How I tried to break the fit

I trained each virtual assembly with 96 known loads at six levels and tested 144 fresh configurations plus a one gram-force increment on each. The test pressures were 1 gf, 0.12, 1.4, 4, 7.4 and 10.5 N. The radius reaches 3 mm, sideways force reaches 60% of grip and height varies by ±0.8 mm about 3 mm. The 48 placements have independent gauge position offsets up to 75 micrometres, resistances within ±0.3%, gauge factors within ±0.5% and channel gain errors. The new mesh uses two cells per millimetre and one layer per strip with stiffness factors 0.986, 0.978, 1.025 and 1.007. These factors and offsets are experimental choices.

The calibration uses a 100 ms unloaded zero and 40 ms per reference point. Reference uncertainty is 0.02 gf standard deviation per axis. Raising it to 0.2 gf increased the stable mixed absolute error to 0.204 gf. A traceable three-axis reference that good across the range would itself need qualification. I fitted normal load using a cubic of the main voltage, linear tilt and tension terms and the lengths and dot product of those two vectors squared or multiplied by grip. A second fit adds load-dependent terms for the side readings. The fit never sees test positions or angles. The nonlinear solver generates the strain. A separate code path applies registration, circuit and noise models and reconstructs load from voltages.

## The readout still needs engineering

The two 480 ohm strings draw 10 mA each at 4.8 V, **96 mW on the flexure**. Gauge heating, glue, backing, leads and a cap could undo the thermal and stiffness assumptions. A 4.8 mm backing centred 1.15 mm from the clamp would extend 1.25 mm onto the rim. The rim needs a flat bonding surface on each face or a different grid. Check the actual alignment marks and lead exit. The mechanical solver includes only the bare metal.

I used 0.37 microvolt root mean square at gain 128 and 7,200 samples per second on the main channel and 1.69 microvolts at gain 64 and 8,000 samples per second on each secondary channel. A nominal check gives at most 10.32 millivolts differential in the simulated cases. An auxiliary 1.2 V external reference allows ±18 millivolts. The main channel with a centred 4.8 V supply allows about ±32.8 millivolts. The outer taps sit within 1.206 V of the midpoint. With the midpoint 0.1 V above auxiliary ground, they fit the nominal −1.3 to +1.5 V range at 3.3 V. This would require a split supply or another interface. Offsets, loading, wire faults, conversion delays, power sequencing and common-mode excursions remain unverified. These range checks cover only the tested loads.
