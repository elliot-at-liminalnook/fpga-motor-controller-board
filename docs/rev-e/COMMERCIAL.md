# The feature worth building is a local response you can check

**Compare Revision E with a well-configured drive, including the sensors, cooling and energy handling it needs.** A motor controller can already identify a motor, run position control, record a fault and use two encoders. The opportunity is to measure what happens beyond the gears, react on the actuator's clock and bound that reaction even if a controller or a sensor lies. That claim must survive a direct comparison with a purchased drive and a small sensor adapter.

[Input records](../../reve/reference/drives.csv) · [Source log](../../reve/reference/systems.tsv) · [Dated receipts](../../reve/evidence/systems-sources.json) · [Executable comparisons](../../reve/lab/buy.py) · [Calculated tables](../../reve/evidence/buy.json)

The [n1 EAGLE connection audit and voltage-delay test](INTERLOCK.md) extend the earlier c1 and x1 checks. Keep the published voltage ceiling separate from firmware defaults.

## Controllers already do more than spin motors

- **TRAMPA VESC 6 MkVI** supports brushed and brushless motors, Hall sensors, incremental feedback and the AS5047. Vedder's published VESC firmware includes [motor identification](https://github.com/vedderb/bldc/blob/87253a999e5a1b48315ca1260bdeacd83d8dc847/motor/mcpwm_foc.c#L1783), [configurable command expiry](https://github.com/vedderb/bldc/blob/87253a999e5a1b48315ca1260bdeacd83d8dc847/documentation/comm_can.md#L16) and [triggered data capture](https://github.com/vedderb/bldc/blob/87253a999e5a1b48315ca1260bdeacd83d8dc847/motor/mc_interface.c#L2064). Evaluate the additional value of a recorder that gives a demonstrable timing guarantee during a host flood and preserves synchronized evidence across several joints.
- **ODrive** publishes [calibration of winding resistance and inductance](https://docs.odriverobotics.com/v/latest/articles/motor-parameters.html), [cascaded loops](https://docs.odriverobotics.com/v/latest/manual/control.html), [bus-current estimation and limiting](https://docs.odriverobotics.com/v/latest/manual/hardware-config.html) and [CANSimple](https://docs.odriverobotics.com/v/latest/manual/can-protocol.html#can-fd). The latter permits the faster data phase of Controller Area Network with Flexible Data Rate (CAN FD) from firmware 0.6.10. The documented payload remains eight bytes. Test coordinated execution and direct measurement of signed supply current at a shared battery.
- **mjbots moteus** exposes local [gain and torque commands](https://mjbots.github.io/moteus/protocol/registers/), [dual encoders](https://mjbots.github.io/moteus/guides/dual-encoders/) and [timeout behaviors](https://mjbots.github.io/moteus/reference/configuration/#servotimeout_mode). On the particular published c1 and x1 circuits [reviewed in C](../rev-c/BUYER-INTERFACE.md), neither control connector exposed a dedicated driver veto. A separately commanded supply disconnect leaves energy at the motor. Reopen the comparison if a documented interface can remove switching permission and contain that energy under the same faults.

These are document and source inspections. No vendor firmware or hardware ran. Code on the published branch may differ from delivered units. No failure to find a feature establishes its absence across a product family.

## Current, heat and price describe different configurations

| One axis, Dec 21 snapshot | Input limits, V | Published continuous A, bare / managed | Peak A | Base USD, 1 / 48 units each | Selected extras at list price |
|---|---:|---:|---:|---:|---|
| [ODrive Micro](https://docs.odriverobotics.com/v/latest/hardware/micro-datasheet.html) | 10–31 | 3.5 / — | 7 | [89 / 81](https://shop.odriverobotics.com/products/odrive-micro) | External braking path |
| [ODrive S1](https://docs.odriverobotics.com/v/latest/hardware/s1-datasheet.html) | 12–50.5 | 20 / 40 | 40–80 | [149 / 145](https://shop.odriverobotics.com/products/odrive-s1) | [$12 plate](https://shop.odriverobotics.com/products/heat-spreader-plate-for-odrive-s1), 2 Ω 50 W resistor included |
| [ODrive Pro](https://docs.odriverobotics.com/v/latest/hardware/pro-datasheet.html) | 15–58 | 20 / 70–80 | 100 for 3 s | [229 / 214](https://shop.odriverobotics.com/products/odrive-pro) | [$12 plate](https://shop.odriverobotics.com/products/heat-spreader-plate-for-odrive-pro) and [$28 heatsink with fan](https://shop.odriverobotics.com/products/heatsink-and-fan-for-odrive-pro) |
| [moteus-c1](https://mjbots.com/products/moteus-c1) | 10–51 | 5 / 14 | 20 | 69 / 65 | Cooling and energy disposal to resolve |
| [moteus-n1](https://mjbots.com/products/moteus-n1) | 10–54 | 9 / 26 | 100 | 149 / 139 | [$29 fan](https://mjbots.com/products/moteus-cooling-fan?variant=44989344612513) for comparison |
| [moteus-x1](https://mjbots.com/products/moteus-x1) | 10–54 | 25 / 62 | 120 | 175 / 165 | [$32 fan](https://mjbots.com/products/moteus-cooling-fan?variant=44989344940193) for comparison |
| [TRAMPA VESC 6 MkVI](https://trampaboards.com/vesc-6-mkvi-the-amazing-trampa-vesc-6-mkvi--gives-maximum-power-original-p-27536.html) | 11.1–60 | — / 80 conditional | 120 | £185, approx. $249.75 at one | Airflow, temperature and peak duration unresolved |

These are screen inputs before shipping and tax. A dash means missing evidence. Price breaks assume one purchase of identical items. The catalog quotes per motor, usually phase current. Do not convert a seller's unspecified convention to a phase amplitude, a battery current or a continuous hold rating. Keep the TRAMPA spike ceiling at 60 V and its stated 12-series limit. The [moteus ratings](https://blog.mjbots.com/2025/09/11/updated-moteus-output-specifications/) use 24 V and default switching. The x1 managed number requires stronger cooling than the listed fan. Its 54 V is an [absolute maximum](https://mjbots.github.io/moteus/reference/hardware/). The ODrive cooling numbers use 25 °C ambient where specified. The Pro shop lists 70 A with a fan, the data sheet lists 80 A active and [the comparison chart](https://docs.odriverobotics.com/v/latest/hardware/odrive-comparison.html) even lists a 120 A peak. Carry the lower matching values and require revision-specific data. Do not assume a duration for an unspecified peak.

## Less voltage can buy more current

**Check the overvoltage setting as well as the charged battery.** The [S1 peak graph](https://docs.odriverobotics.com/v/latest/_images/s1-current-vs-voltage.png) falls from about 80 A at 36 V to 40 A at 51 V. The firmware uses the configured trip. Linear readback gives roughly 60 A at 43.5 V. Allow at least a few tenths of a volt for graph-reading uncertainty near the break. A [shared clamp](https://docs.odriverobotics.com/v/latest/hardware/regen-clamp-datasheet.html) can wait until output exceeds input by 2.50 V. Consider that scenario separately from the S1's own resistor driver.

| Cells in series at 4.2 V each | Full | Assumed shared activation | S1 peak at that setting | With another 0.5 V of trip room |
|---|---:|---:|---:|---:|
| 9 | 37.8 V | 40.3 V | 68.5 A | 67.2 A |
| 10 | 42.0 V | 44.5 V | 57.3 A | 56.0 A |
| 12 | 50.4 V | 52.9 V | Beyond input limit | Beyond input limit |

The [window sweep](../../reve/evidence/drive-window.csv) also checks 2.9 V per cell with 5% drop, a local brake placeholder, zero reserve and another 2 V of headroom. Those are sensitivities. A zero-reserve setting offers no transient protection. The S1 itself has a [software-controlled braking ramp](https://docs.odriverobotics.com/v/latest/manual/hardware-config.html#brake-resistors-s1-only). Each S1 needs its own resistor if using that feature. Confirm voltage measurement error, response delay and available resistance under actual heating.

## Peak power can conflict with a hot hold

**A 60 A task can fail on a drive advertised for 120 A.** Use the [synthetic H winding](../../revb/profiles.json), sinusoidal phase amplitude, zero field-weakening current, 8:1 gear and joint speed of 12 rad/s. At 60 A the rotor produces 4.8 N·m at 96 rad/s or 460.8 W. Three windings dissipate 1.5 × 0.039 Ω × (60 A)² = 210.6 W. The drive must supply 671.4 W before leads and 679.06 W with the C short leads. At zero speed the copper still dissipates 210.6 W. This says nothing about the actual motor's ability to survive it.

At 42 V the [x1 transfer ceiling](https://mjbots.github.io/moteus/reference/hardware/#power-limits) is 625 W at the default 15 kHz. The [published controller](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/fw/bldc_servo.cc#L1031) scales the interpolated power using the switching rate divided by 30 kHz. The [rate calculation](../../reve/evidence/drive-rate.csv) compares that implementation's breakpoints to the rounded manual table to within 0.51 W. The n1's 2 kW headline at 36 V also requires a distinction from 1,333 W at the 20 kHz default.

| x1 at 40 °C with 12 V fan | Transfer ceiling | Hottest switch at steady 30 A hold | 60 A request after hold |
|---|---:|---:|---|
| 15 kHz | 625 W | 114.6 °C | Also misses moving power |
| 16.5 kHz | 687.5 W | 119.9 °C | Starts reducing at 30 ms |
| 17 kHz | 708.3 W | 121.6 °C | Starts reducing at 21 ms, ends at 38.8 A after 200 ms |
| 18 kHz | 750 W | 125.2 °C | Already above the 125 °C study screen |

The calculation reconstructs the [C heat and motion screen](../rev-c/BUYER-RATES.md) on the same short leads. Six sampled settings from 16.5 to 17.75 kHz clear separate steady-hold and moving-power checks. The [warm burst cases](../../revc/evidence/buyer-pulse.csv) use a stationary rotor for the burst. The [corrected sensing window](../rev-c/BUYER-MOTION.md) must also fit. All six rates satisfy the [published even-Hz rule](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/fw/bldc_servo_control.h#L148). No assumption about changing the rate during a move is needed.

## Sharing a brake creates a second limit

**Compare the simultaneous energy, the instantaneous power and what happens when the path opens.** The [ODrive Regen Clamp](https://shop.odriverobotics.com/products/odrive-regeneration-clamp) showed $89 with a 2 Ω 50 W resistor and a sold-out purchase control at inspection. It can serve multiple downstream drives. Each clamp requires a separate resistor. Its [data sheet](https://docs.odriverobotics.com/v/latest/hardware/regen-clamp-datasheet.html#brake-resistor-selection) specifies 80 A peak braking for at most three seconds. A 50 W label gives no pulse curve or mounting temperatures.

The [braking calculation](../../reve/evidence/drive-sink.csv) reverses the H current at the same positive shaft speed. One joint returns up to 250.2 W in the fixed-speed example after winding losses, ignoring other losses. Four return 1,000.8 W, or 10.008 J in 10 ms. Even holding 40.3 V across 2 Ω continuously would absorb only 812 W. This example exposes saturation independent of resistor heat capacity. Neither a moving speed change nor release of magnetic energy is in that calculation.

For a deliberately conservative second check, follow the manufacturer's shaft-power method without crediting winding heat. At nine-cell nominal 33.3 V, four such axes require at most 0.602 Ω to sink 1,843.2 W. Staying below 80 A at 40.3 V requires at least 0.504 Ω. At a low 24.795 V the full shaft-power assumption gives at most 0.334 Ω at that voltage. The interval disappears. Test correlated events and directly measured sink capacity before selecting the number of branches. Do not size a real resistor solely by the gross or net example.

Even one joint returning 250.2 W needs only 38 µs to raise a hypothetical 470 µF bank from 40.3 to 40.8 V. Divide half the capacitance times the difference of squared voltages by power. Real input capacitance, resistance, wiring inductance and delay change this result. The separate [C disconnected-branch example](../rev-c/ISLAND.md) also found another 43.6 mJ of mechanical input after gate removal. Retain local energy handling and external support until measurements justify a simpler arrangement.

## Source and reuse limits

The [source receipts](../../reve/evidence/systems-sources.json) distinguish locally hashed public inputs from shop pages inspected online only. The TRAMPA manual returned an access error. Use the listing only for MkVI limits. The [mjbots data](../../revc/reference/mjbots/README.md) retain upstream authors, Apache 2.0 license, pinned commit and extraction method. The VESC links refer to Benjamin Vedder and contributors at the pinned GPL-3.0-or-later firmware revision. The study inspected source and transcribed public limits without copying vendor implementations. Stock, delivered revision and actual system performance remain unverified.
