# Three switching cycles can still carry one old command

**Compare the update interval as well as the switching rate.** At 12 rad/s a custom 60 kHz drive repeats a voltage command for 50 µs. This gives 35.09 mA for an ideal +50 mA prescription. Updating every 16.67 µs in the [earlier calculation](WINDING-CYCLE.md) gave 48.7 mA. Repeating the same command can reduce the ripple inside each cycle while leaving error from rotor motion across all three.

## Winding current and reported current answer different questions

Use 37.8 V at the drive and the [installed leads](INSTALLED-SUPPORT.md). The finger has a 10 to 1 reduction and moves at 2 rad/s. The heavy joint uses 12 to 1, 16 µH and 12 rad/s. A steady sinusoidal motor model sets the voltage that would produce +5 or +50 mA with continuous control. Compare the current that actually results with two ways to read it. Use centered converter codes, no noise and the default gain. All table entries represent averages across electrical angle.

| Reader model | Switch / update, kHz | Requested | Winding | Available readings averaged | Reconstructed |
|---|---:|---:|---:|---:|---:|
| c1 | 30 / 30 | 5 mA | 5.00 mA | 0.00 mA | 0.001 mA |
| Custom finger | 60 / 20 | 5 mA | 5.00 mA | 5.59 mA | 5.75 mA |
| x1 | 15 / 15 | 50 mA | 27.50 mA | −26.99 mA | 27.71 mA |
| n1 | 20 / 20 | 50 mA | 37.34 mA | 6.22 mA | 36.84 mA |
| Custom heavy | 60 / 20 | 50 mA | 35.09 mA | 33.07 mA | 36.18 mA |

These use the [published timing and scale](BUYER-INTERFACE.md) with a common ideal modulator and a new estimator. The n1 borrows the x1 winding, cable and series resistance to isolate the reading schedule. These are calculated signals. The actual firmware could correct some errors or react to them. A control loop needs a separate demonstration. See the [executed processor trials](JOINED.md) and [FPGA measurements in simulation](ROTATION.md).

The c1 trial has a real current in the model, yet all three converter readings can stay unchanged. In the x1 trial the pulse observer predicts a positive current. After correcting the reading, the 22.5 mA delivery error remains. Tests must score both.

## Timing still decides whether the estimate helps

Each row uses both travel directions, three requests, two heavy reductions and 16 or 8.8 µH. The limit is [20 mA plus 0.5% of request](TRIALS.md). Count a miss when the indicated mean differs from the simulated mean by more than the limit. Charge delivery errors separately. A sign disagreement can fall within this limit near zero.

| Heavy reader, 24 cases per column | Simple reading | Reconstruction | Reconstruction 24 ns late | Reconstruction with combined errors |
|---|---:|---:|---:|---:|
| x1 | 24 | 0 | 4 | 22 |
| n1 | 24 | 0 | 6 | 20 |
| Custom | 0 | 0 | 2 | 10 |

The combined case adds estimates of resistance 20% low, inductance 10% high and supply 2% low to the late sample. At 24 ns **early**, the simple custom reading had zero misses and reconstruction had four. Keep the estimator as a diagnostic. A direct fast trip must not wait for its results. The [full sweep](../../revc/evidence/sample-window-sweep.csv) and [groups](../../revc/evidence/sample-window-groups.csv) include exact analog samples and gain changes. The [stationary comparison](ZERO-CODES.md) isolates another error from the learned reference.

## Recover the mean with the readings already scheduled

The [published trigger](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/fw/bldc_servo.cc#L506-L524) starts a transfer when the count reaches its maximum, in the interval with low switches on. Use the center of that interval for the commercial baseline. Use the next reading to close the preceding interval for reconstruction. Physical transfer and amplifier delays relative to the center remain unknown.

The [custom scheduler](../../revc/m4/live.cpp) sets seven evenly spread samples on the finger and six near alternating timer extremes on the heavy joint. The last sample occurs at clock 6,120 or 5,632 out of 8,400. Some earlier readings belong to the preceding command. For this analytical comparison subtract the nominal single-pole delay, the modeled bridge delay of 35 or 14 ns and half the 59.52 ns switching gap. Apply the same effective timing to the angle. The [analog tests](EXTREMA.md) show why this approximation cannot qualify a sensor.

The [observer](../../revc/sample_window.py) uses the current and previous pulse widths, sample times, rotation, winding parameters and voltage. It never receives the command, starting current or magnet strength. It can extend a partial set of samples to the end of the scheduled frame under the following model.

1. Normalize time to one control interval. Let z equal resistance divided by inductance and update rate, plus the imaginary unit times electrical rotation in the interval. Express current as a complex pair aligned with the rotating shaft.
2. Calculate the part of each reading caused by applied voltage since time zero. For an earlier reading integrate backward using the preceding command. Subtract this part. The remaining signal has the form A exp(−zt) + B. A and B are unknown complex numbers.
3. Weight the readings so the weights sum to one and their weighted exponential equals (1 − exp(−z)) / z. Choose the minimum sum of squared weight magnitudes. Add the exact mean response to the rectangular voltage pulses.
4. Compare with a separate steady mean. Integrate the rotating voltage, subtract the voltage generated by the motor and divide by its complex impedance. The average derivative vanishes over the periodic ensemble.

The [regression](../../revc/test/test_sample_window.py) also integrates each switched interval directly with a deliberately changed initial current. It requires agreement within 1 nA for ideal inputs. In [46 angular refinements](../../revc/evidence/sample-window-mesh.csv) from 729 to 6,561 starting angles the mean reading changed by at most 0.362 mA and the estimate by 0.284 mA. None changed the recorded error or sign decisions. The [record](../../revc/evidence/sample-window.json) identifies the schedules and inputs.

The model uses linear symmetrical windings, constant speed, exact applied widths and a stiff supply. It omits timer rounding, driver distortion, switching noise, changing inductance within a cycle, saturation, friction, digital execution costs and feedback. Run `python3 -B -m revc.sample_window` from the repository root.
