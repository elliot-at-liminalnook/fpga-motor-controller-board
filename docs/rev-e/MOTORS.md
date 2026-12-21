# Universal control needs more than one kind of motor connection

**Share the command, measurement and diagnostic interface. Change the output circuit to suit the motor.** The [22 entries](../../reve/reference/motors.psv) include 15 three-phase motors, three brushed motors, two steppers and two complete servos. Six have sufficiently specific electrical conventions for the first [matched workload experiment](MOTOR-SCREEN.md). All need further evidence. Neither a catalog entry nor a successful calculation grants permission to move.

## Which output belongs on which motor

A half bridge switches one wire between the supply rails. A full bridge uses two such outputs to reverse a winding's voltage.

| Connection | Example | Controller responsibility | Compatibility limit |
|---|---|---|---|
| Three half bridges | [ODrive D6374](https://shop.odriverobotics.com/products/odrive-custom-motor-d6374-150kv), [M8325s](https://shop.odriverobotics.com/products/m8325s), [NEMA 34 servo motor](https://shop.odriverobotics.com/collections/all/products/nema-34-brushless-motor-w-16384-cpr-rs485-encoder) | Rotate the winding currents with the magnetic field. Read the rotor, temperature and currents. | Confirm waveform, available voltage and electrical frequency. The NEMA 34 example has an encoder but requires an external drive. Its name alone says nothing about stepper compatibility. |
| One full bridge | [Pololu 5191](https://www.pololu.com/product/5191), [3075](https://www.pololu.com/product/3075), [maxon 118746](https://www.maxongroup.com/maxon/view/product/motor/dcmotor/re/re25/118746) | Regulate signed armature current. Add motor and output encoders as needed. | Two legs of a compatible stage may work if the third can stay independently off and sensing, duty limits and protection still work. A 6 V hand motor needs suitable low-voltage electronics. |
| Two full bridges | SOYO [NEMA 8](https://www.pololu.com/product/1204) and [NEMA 17](https://www.pololu.com/product/2267) | Set each coil current with a controlled phase relationship. Measure position when missed steps matter. | Four separate outputs. One three-phase stage lacks the fourth. Coil voltage is the resistive voltage at rated current. A higher supply requires current regulation, appropriate insulation and protection. |
| Digital network | [ROBOTIS XM430-W350-T](https://emanual.robotis.com/docs/en/dxl/x/xm430-w350/) and [CubeMars AK10-9](https://store.cubemars.com/products/ak10-9-v3-0-kv60) | Use a protocol adapter at the host, validate timestamps and supervise what the device can actually report. | TTL half duplex for this XM, CAN or UART for this AK. No access to individual switching transistors. Count unknown latency, vendor calibration and shutdown authority explicitly. |

A motor sold as brushless DC can have a voltage waveform that departs substantially from a sinusoid. Test induced voltage versus angle before assuming sinusoidal control. If only six Hall transitions per electrical turn are available, count their angle uncertainty during startup and reversals. Add absolute angle feedback for low-speed precision. Keep nonsinusoidal waveforms, Hall-only starting torque, open-loop steppers and servos with opaque protection outside the demonstrated envelope.

## The 8:1 leg requires a particular motor constant

[The ODrive guide](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html) gives phase-to-neutral resistance and inductance, current in peak phase amperes and voltage as line-to-line amplitude. We read all six tables independently, including the wheel's different units. The table below uses phase current. The peak is the manufacturer's 3 s figure. Continued hold at one rotor angle under real cooling is unverified.

| Catalog motor | Pole pairs | mΩ / µH | Free / forced / peak A | N·m per A | Calculated A for 34.56 N·m at 8:1 and 90% | Listed USD |
|---|---:|---:|---:|---:|---:|---:|
| [M8325s 100KV](https://shop.odriverobotics.com/products/m8325s) | 20 | 24 / 9.9 | 40 / 60 / 80 | .083 | 57.83 | 149 |
| [D6374 150KV](https://shop.odriverobotics.com/products/odrive-custom-motor-d6374-150kv) | 7 | 39 / 24 | 50 / 70 / 90 | .055 | 87.27 | 119 |
| [D5065 270KV](https://shop.odriverobotics.com/products/odrive-custom-motor-d5065) | 7 | 39 / 16 | 45 / 65 / 85 | .031 | 154.84 | 89 |
| [D5312s 330KV](https://shop.odriverobotics.com/products/dual-shaft-motor-d5212s-300kv) | 7 | 37 / 23 | 30 / 50 / 60 | .025 | 192.00 | 59, sold out |
| [N3401-AMT21](https://shop.odriverobotics.com/collections/all/products/nema-34-brushless-motor-w-16384-cpr-rs485-encoder) | 4 | 59 / 140 | 20 / — / 40 | .095 | 50.53 | 249, sold out |
| [BW0124 wheel](https://shop.odriverobotics.com/products/botwheels) | 15 | 800 / 1700 | 5 / — / 15 | .951 | Direct only, 36.34 A | 269 per pair |

**Keep the D5065 counterexample.** It matches the synthetic H winding's 39 mΩ, 16 µH and seven pole pairs. Their torque constants differ by a factor of 2.58. Identifying just resistance, inductance and pole count could misconfigure a limb. A builder also needs back voltage, shaft speed, gear ratio and a calibrated independent check of the load path.

On the 20 kHz, nine-cell example the first eligible nominal gear is 8:1 for the M8325s, 12:1 for D6374, 24:1 for D5065 and 11:1 for N3401. Under the [combined challenge](MOTOR-SCREEN.md) these become 10:1, 16:1, none and 14:1. The D5312s and the wheel fail the H task in both cases. The heavy 4 kg N3401 and the 840 g M8325s have different consequences when placed on a moving link. Demand a gearbox, support, thermal and installed-weight check before recommending any of them.

## Sampling can reverse the sign even when the change is right

**Do not infer gentle contact from two instantaneous phase readings.** In the M8325s model at 8:1 and 12 rad/s the field rotates 5.50 electrical degrees every 50 µs. Centered pulses applying the usual sinusoidal voltage give the following results at 37.8 V. The 48.193 mA request is a 0.0288 N·m joint increment with the assumed transmission. The two ideal samples lie at the start and middle of the switching period. We average them over electrical angle.

| Switching | True mean at zero request | True mean at +48.193 mA request | Reported from two samples | Reported difference from zero | Ripple about the true mean |
|---|---:|---:|---:|---:|---:|
| 15 kHz | −66.73 mA | −18.57 mA | −87.52 mA | +48.16 mA | 3.99 A RMS |
| 20 kHz | −37.54 mA | +10.64 mA | −28.15 mA | +48.17 mA | 2.99 A RMS |
| 40 kHz | −9.39 mA | +38.80 mA | +29.10 mA | +48.19 mA | 1.50 A RMS |
| 60 kHz | −4.17 mA | +44.02 mA | +39.71 mA | +48.19 mA | 1.00 A RMS |
| 100 kHz | −1.50 mA | +46.69 mA | +45.14 mA | +48.19 mA | 0.60 A RMS |

RMS means root mean square. The motor turns while the voltage command stays fixed. This affects actual mean current. The two samples can also miss part of the repeating waveform. Current feedback could correct the first effect while reinforcing the second. Test both in the closed loop. Keep [voltage correction](../rev-c/TURN-VOLTAGE.md), [retaining timer fractions](../rev-c/PULSE-CARRY.md) and [current reconstruction](../rev-c/CYCLE-MEAN.md) as distinct changes.

At 20 kHz the [sign count](../../reve/evidence/match-sign.csv) shows **17 of 95** H settings report the opposite sign from the actual mean. **49 of 95** already delivered a nonpositive mean for the small positive prescription. Even so, the largest relative error in the *difference* of sampled responses between this request and zero was just 0.237%. A step test alone would miss the error. These counts represent a grid of voltage, motor, reduction and stress hypotheses, with some extreme combinations. They are not probabilities.

## Keep the fast current trip

The [electrical sweep](../../reve/evidence/motor-screen.json) covers 1,584 steady combinations and 24,175 waveforms. Five of 475 amplitude-eligible heavy cases exceeded the 72 A example during a burst. The 10:1 stressed M8325s, 50.4 V, 57.83 A request reached **76.86 A at 15 kHz**. At 20 kHz it was just above 72 A. The 72 A line is an earlier research threshold. Hardware needs a validated independent response and a credible margin to component limits. The trial does not model trip delay or behavior after inhibition.

[The independent calculation](../../reve/lab/chronological.cpp) starts from zero, integrates the three winding equations chronologically for at least 29 time constants, splits at every switch edge and samples another complete period. It uses a fourth-order numerical method at 303 and 1,299 starting angles. [The prior Fourier solver](../../revc/winding_cycle.py) instead solves the periodic response at 243 and 987 angles. Both assume ideal centered pulses, floating neutral, constant speed, sinusoidal induced voltage and linear, equal inductances. No device firmware, dead time, sensor or supply disturbance runs in this comparison.

Across [69 paired waveforms](../../reve/evidence/orbits.csv), the refined solutions differed by at most 0.00081 mA in mean current and 0.00590 A in peak magnitude. Changing angle and time grids moved a peak as much as 0.036 A. The 20 kHz marginal point reached 72.009 A in both fine models. That is too close to use as operating room. Repeatability checks allow 0.05 mA on mean, sampled or ripple current, 0.05 A on peak and 0.1 mW on power agreement and balance. These post-run numerical tolerances keep mean discrepancies well below the 2 mA small-stage screen and retain the observed grid sensitivity. They measure consistency of arithmetic. Validate real inductance under load and pulse shape before using the result to set limits.

## Every unresolved terminal convention gets a separate test

- **Frameless motors.** The [RI80](https://img.cubemars.com/products/cubemars-product-parameter/RI80-KV75.pdf) and [RI100](https://img.cubemars.com/products/cubemars-product-parameter/RI100-KV105.pdf) drawings show delta windings and values measured between leads. Divide those values by two for a balanced three-terminal equivalent star model. At the same measured current, a mistaken factor of two doubles copper heat. The maker's current convention still needs confirmation. The [RI85-PH](https://img.cubemars.com/products/cubemars-product-parameter/RI85-PH-KV85.pdf) and [RI115-PH](https://img.cubemars.com/products/cubemars-product-parameter/RI115-PH-KV40.pdf) predict electrical time constants of 1.73 and 1.83 ms from inductance divided by resistance, roughly 1,000 times the printed values. Retain both terminal interpretations.
- **High speed and low inductance.** The [iFlight XING2 2207 listing](https://shop.iflight.com/index.php?product_id=2590&route=product%2Fproduct) gives 56.3 mΩ between phases for 2050KV and repeats 2750KV for two different peak currents. We have no supported transfer of either number to the requested option. At 25.2 V multiplying by the advertised constant suggests 51,660 rpm and about 6.03 kHz electrical frequency. This is a warning about the speed of the electrical cycle. It establishes no safe mechanical speed.
- **Gimbals.** A [linked GBM5208](MAGNETICS.md) listing and test differ threefold in speed constant. The [GB54-1](https://store.tmotor.com/product/gb54-1-gimbal-type.html) lists 15.6 Ω without terminal definition and 0.33 N·m without a current-duration envelope. Keep the [mj5208](https://mjbots.com/products/mj5208) and [MAD 8318](https://mad-motor.com/products/mad-components-8318-ipe-for-agriculture-drone-motor) test values separate from store claims as well.
- **Brushed.** The [6 V HPCB](https://www.pololu.com/product/3075) lists 1.5 A extrapolated stall. The supplier's general 25% advice implies 0.375 A for perspective. It leaves D's 0.75 A search hypothesis unqualified. Brush voltage invalidates a naive resistance inferred from the stall table. No inductance is specified. Treat both as unknowns.

[Source index](../../reve/reference/motor_docs.tsv) · [Dated seals and missing local copies](../../reve/evidence/motor_docs-sources.json) · [Interface table](../../reve/evidence/motor-interface.csv) · [Matched tasks](../../reve/evidence/match-motion.csv) · [Pulse examples](../../reve/evidence/match-pulse.csv) · [Options](../../reve/evidence/match-options.csv) · [Replay](../../reve/README.md#match-commercial-motors-to-output-tasks). Prices refer to the displayed options on December 21 before shipping, assembly or tax. A listed item can be unavailable or superseded. Keep the drive, transmission, enclosure, motor and safety parts in the installed estimate.
