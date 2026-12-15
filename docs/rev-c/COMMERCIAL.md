# The x1 is the stronger buying alternative for heavy joints

The [corrected voltage check](BUYER-MOTION.md) uses the published amplifier timing. It preserves the normal-load results here and changes the optional speed comparison.

**Compare a custom power drive with a cooled moteus-x1. Use a c1 as the low-power comparison.** The n1 is attractive at $149, but the manufacturer's model does not support 30 A steady on the example 48 V bus with the listed cooling. The x1 can meet the modeled board-temperature and power checks together if we change the switching frequency or supply. The [individual transistor comparison](JUNCTION.md) narrows that result considerably for a stationary joint. There is still no proof of joint precision, switching margin, motor temperature or safe loaded shutdown.

## Current and speed have to occur together

At 12 rad/s on the joint the 8 to 1 gear puts the motor at 96 rad/s. A 0.08 Nm/A motor at 60 A delivers 460.8 W at its shaft and loses 210.6 W in three 39 mΩ windings. This calls for **671.4 W** at the motor before any iron or harness losses. At 30 A the corresponding input is 283.05 W. These are trial loads. The owner has not specified a peak duration or a simultaneous speed requirement.

The [manufacturer's current convention](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/fw/foc.h#L77-L92) preserves the peak amplitude of a balanced three-phase current. Its [copper calculation](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/docs/mpat.html#L1897-L1905) uses the same factor of 1.5. At the default 15 kHz the [x1 power limit](https://mjbots.github.io/moteus/reference/hardware/) is 500 W above 44 V. At 60 A this only leaves power for 7.54 rad/s on the reference joint. Raising the rate to 24 kHz lifts that limit to 800 W and increases switching heat.

## A lower voltage is worth comparing

The [calculator](../../revc/commercial.py) generated [780 board-temperature and power comparisons](../../revc/evidence/commercial.csv). This table uses the x1 at a trial ambient of 40 °C with the manufacturer's 12 V fan model. The last column compares electrical transfer with the 60 A, 12 rad/s case. Temperatures and supply currents use the **30 A** point. Pulse-width modulation (PWM) sets the switching rate.

| Bus | PWM | Controller heat | Supply current including fan | Estimated board temperature | Peak power left |
|---|---:|---:|---:|---:|---:|
| 24 V | 15 kHz | 10.88 W | 12.30 A | 62.9 °C | +329 W |
| 33.6 V | 15 kHz | 12.91 W | 8.85 A | 67.1 °C | +329 W |
| 36 V | 15 kHz | 13.42 W | 8.27 A | 68.2 °C | +329 W |
| 42 V | 15 kHz | 13.95 W | 7.10 A | 69.3 °C | −46 W |
| 42 V | 20 kHz | 16.99 W | 7.17 A | 75.7 °C | +162 W |
| 48 V | 15 kHz | 14.49 W | 6.23 A | 70.4 °C | −171 W |
| 48 V | 24 kHz | 20.93 W | 6.36 A | 83.9 °C | +129 W |
| 50.4 V | 24 kHz | 21.67 W | 6.07 A | 85.5 °C | +129 W |

A nominal pack voltage can hide the binding case. Check the charged pack, the lowest voltage under load and the braking transient separately. The x1 lists 54 V absolute maximum. At 50.4 V only 3.6 V remain before allowing for cable inductance or regeneration. At 33.6 V and 15 kHz the drive loses 8.02 W less than at 48 V and 24 kHz. Higher supply current adds cable heat. With the current estimates above, equal total loss would require about 0.212 Ω of path resistance on each bus. Shared trunks multiply the effect of current, so this single-axis comparison cannot select a robot bus.

The [x1 product page](https://mjbots.com/products/moteus-x1) lists 25 A bare and 62 A with thermal management. The [manufacturer's explanation](https://blog.mjbots.com/2025/09/11/updated-moteus-output-specifications/) specifies 24 V at default switching and cooling stronger than a 12 V fan for the larger number. The [n1 listing](https://mjbots.com/products/moteus-n1) gives 9 and 26 A. At 48 V and 20 kHz its board model predicts 18.23 W at 30 A. Even the strongest tabulated cooling at 3 K/W predicts about 95 °C against a 60 °C model setting at 40 °C ambient. Treat that combination as outside the model's operating envelope.

## The cheapest combination may use fewer drive types

The December 14 [price snapshot](../../revc/reference/catalog.csv) uses published USD prices before tax and delivery unless marked otherwise. An equal split of finger, arm and heavy jobs gives the following partial costs. The arm case is 10 A at 36 V. The [c1](https://mjbots.com/products/moteus-c1) handles the 2 A, 24 V example in the board model without a fan. At 48 V it would exceed the model's temperature setting at 40 °C ambient. The n1 arm case with [5 V fan](https://mjbots.com/products/moteus-cooling-fan?variant=44989344612513) has 3.5 °C of modeled board margin. A bare x1 on the same arm has 33.1 °C. Use a [12 V fan](https://mjbots.com/products/moteus-cooling-fan?variant=44989344940193) on each x1 heavy joint.

| Controller and fan subtotal | 24 axes | 48 axes |
|---|---:|---:|
| c1 on finger, n1 on arm, x1 on heavy | $3,632 | $6,880 |
| c1 on finger, x1 on arm and heavy | $3,448 | $6,832 |

The [calculated kit costs and mass](../../revc/evidence/commercial.json) include controllers and fans. The first comparison uses eight units of each type at 24 axes. The second uses 16 identical x1 drives and reaches the lower price tier. The larger comparison uses 16 of each type or 32 x1 drives. Fans add about 44 g with brackets. The x1 adds 9.1 g over a bare n1. Eliminating the arm fan saves about 35 g per arm in this example. Confirm mounting variants, commissioning, connectors, heat rejection and any cooling power supplied by the drive. These subtotals omit shared power, sensors, safety, cables, test equipment and mounting structures. No purchase is authorized.

## Other serious alternatives need different evidence

- [ODrive S1](https://shop.odriverobotics.com/products/odrive-s1) costs $149 for one and includes brake-resistor control. The [S1 data sheet](https://docs.odriverobotics.com/v/latest/hardware/s1-datasheet.html#s1-derating) shows 20 A bare or 40 A with a spreader at 25 °C. Its peak falls below 60 A above roughly 43.5 V of configured trip voltage. Its 50.5 V maximum leaves little room above a 50.4 V pack. Check at a lower voltage.
- [ODrive Pro](https://shop.odriverobotics.com/products/odrive-pro) costs $229 for one before cooling. There is no onboard resistor driver. Its [data sheet](https://docs.odriverobotics.com/v/latest/hardware/pro-datasheet.html) and [comparison page](https://docs.odriverobotics.com/v/latest/hardware/odrive-comparison.html) disagree on current and bare mass. Carry 20 A free air, 70 A cooled and 100 A for at most 3 s for screening at the printed conditions. Use 34 g bare. The advertised 58 V maximum still needs a transient budget.
- [VESC 6 MkVI](https://trampaboards.com/vesc-6-mkvi-the-amazing-trampa-vesc-6-mkvi--gives-maximum-power-original-p-27536.html) lists £185 before tax, 80 A continuous and 120 A peak, conditional on cooling. The listing prohibits spikes above 60 V. It lists CAN and multiple encoder options. Current convention, cooling and installed mass have not been reconciled to these trials.

## Scope of the numerical comparison

The [pinned public inputs](../../revc/reference/mjbots/README.md) supply quadratic controller loss versus phase current. The calculator interpolates at the stated voltages and rates and applies the listed board-to-air thermal resistance. It uses heat capacity only for an illustrative 200 ms step from steady 30 A. The [manufacturer model](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/docs/mpat.html#L1578-L1642) includes additional checks. This first screen omits peak transistor junction temperature, winding temperature, low-speed junction imbalance, actual current ripple, rotor alignment, independent disable access or motor-control accuracy. Unknown or excessive stress prevents qualification. All figures are published specifications or estimates. No actual controller has been operated.
