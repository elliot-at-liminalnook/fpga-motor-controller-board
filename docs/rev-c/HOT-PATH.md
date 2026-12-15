# The switch changes when the controller should measure current

**Make sample timing adjustable.** The [fixed-delay proposal](SAMPLE-TIME.md) passed 48 of 48 low-current cases within the voltage range. Using current-dependent switching delays from the hot transistor model left only 21 within target. Two small commands even produced current in the wrong direction. Moving the sample relative to the switch restored 48 of 48 in that model. The correct setting for hardware remains unknown.

## Independent motion cases separated the two timings

The [comparison](../../revc/evidence/hot-path-pairs.csv) keeps the motor, supply, load, random seed, sensor, controller and starting angle fixed. The shoulder has 12 to 1 reduction. It runs at 60 kHz switching and 20 kHz control. Errors refer to winding current averaged over the last 50 ms. The proposed target is 20 mA plus 0.5% of request. No case in the table shut down.

| Test | Fixed-delay plant | Hot switch, previous timing | Hot switch, retimed |
|---|---:|---:|---:|
| Misses, zero and ±50 mA within the voltage range | 0 / 48 | 27 / 48 | 0 / 48 |
| Largest absolute mean error in those cases | 16.16 mA | 56.73 mA | 7.58 mA |
| Largest 1 ms error in those cases | 41.42 mA | 82.27 mA | 33.63 mA |
| Largest mean error, ±20 A in 12 cases | 5.08 mA | 24.31 mA | 11.75 mA |
| Misses, forced to ±24 rad/s at 26.1 V | 12 / 12 | 12 / 12 | 12 / 12 |

The 8.8 µH case at 24 rad/s and zero command illustrates the last row. The retimed hot model produces −39.73 A at 26.1 V with 97.28 W of winding loss and 5.93 W of estimated bridge dissipation. At 37.8 V it produces +6.91 mA with 0.26 W in the winding and 0.78 W in the bridge. Both the mechanical speed and bus voltage are externally maintained.

## A change of 10 ns can undo the result

The [timing scan](../../revc/evidence/hot-path-scan.csv) used 17 relative timings and six zero-current cases on a separate starting angle. Select the smallest worst mean error with all six cases still running and nonnegative timing margin. The hot model favored −4 clocks relative to the original six-group setting. The simpler model favored +2. These positions differ by 35.71 ns. The negative value moves a reading later relative to the programmed switch edge. The last sample moves to processor clock 5,636 with the nominal 14 ns propagation assumption.

Among eight additional [sensitivity trials per change](../../revc/evidence/hot-path-trials.csv), taking 10 ns off that propagation delay caused one miss. Its 24 rad/s, 8.8 µH error reached 25.30 mA. Adding 10 ns caused no misses in the eight cases. This comparison assigns the same propagation on all phases. It does not cover unequal gate paths or the temperature range.

## The processor now sees the effect of transistor switching on the sensed current

The [runner](../../revc/hot_path.py) uses the [battery-voltage grid](RAIL-POWER.md) for the 4.7 Ω, 125 °C switch model. For each phase, interpolate the rising or falling delay using the current at the start of the transition. Each voltage step gives the same time integral as a simulated transistor waveform at fixed current. The [original method](EDGE-CONTROL.md) includes the interval when both switches are off. Remove the separate capacitor and dead interval from this representation. Pass the resulting terminal voltage to the amplifier hold detector. Keep the ideal command propagation, finite sensing response, simulated sensor noise, executed angle check, current arithmetic and fractional pulse counts.

The voltage integral changes the winding current. Estimate heat separately from the tabulated conduction and switching losses. Retain the motor model's 1.23 mΩ switch resistance in its equations. The tabulated losses do not feed back into the supply or temperature. Use the bridge and winding columns separately. Do not add them to the modeled supply column as an installed power total.

Each switched terminal moves the floating motor neutral. A preliminary calculation that split a phase integral only on its own edges missed changes in slope. The recorded integration splits all three phases on every voltage edge. The largest difference between that estimate of the sum of squared currents and the winding calculation is 0.00841 of the latter or 1 A², whichever denominator is larger. The largest change in current during a modeled transition is 0.214 A.

## Check the reduction separately from physical accuracy

- The [delay comparison](../../revc/evidence/hot-path-transfer.csv) checks intermediate current and voltage points from 12 separate ngspice simulations. The largest interpolation error is 0.127 ns or less. At 12 grid points the finer ngspice and Xyce results each differed from the table by less than 0.0005 ns. These comparisons reuse the archived circuit runs. They test consistency of the same model.
- In eight motion probes, reducing the current grid spacing from 0.1 to 0.05 A changed mean current by at most 0.75 mA. Halving the integration step changed it by less than 0.001 mA. Estimating the current halfway through the transition changed it by at most 0.68 mA. Linear interpolation of the coarser source grid changed bridge power by up to 0.022 W.
- The method omits detailed pickup, amplifier saturation, ringing at the actual detector, switching-time variation within a transition and interactions between phases through the supply. It cannot qualify the [transistor voltage limit](DAMPING.md). The small numerical differences do not include device or model uncertainty.

Run `python3 -B -m revc.hot_path`. The [manifest](../../revc/evidence/hot-path.json) records 312 runs and 808,800 emulated calls. Ten fixed-delay runs reproduce the prior winding error, pulse timing, maximum current and stop results. Keep the [source model and attribution](TRANSISTOR.md) with any follow-up comparison.
