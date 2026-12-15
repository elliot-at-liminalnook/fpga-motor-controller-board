# An intermediate x1 switching rate restores a 30 A hold under narrow conditions

The [corrected voltage check](BUYER-MOTION.md) uses the published amplifier timing. It preserves the normal-load results here and changes the optional speed comparison.

**Keep the commercial drive as a serious alternative.** With a full ten-cell pack, changing the modeled moteus-x1 from 20 to 17 kHz recovers the steady 30 A hold and enough power for motion at speed. At that setting the current limit cuts a 60 A stationary request after 21 ms. A heavier reduction that needs 20 A to hold and 40 A to boost changes the result much more. Whether that gear can meet the [interaction requirements](EFFORT.md) remains open.

## The same drive has to carry weight and move quickly

A lower switching rate cuts heat. It also reduces the controller's allowed electrical power. The [mjbots hardware table](https://mjbots.github.io/moteus/reference/hardware/) gives this dependence on voltage and switching rate. The [rate selection](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/fw/bldc_servo_control.h#L151-L173) and [board checks](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/fw/bldc_servo.cc#L45-L52) in the reviewed source allow intermediate even frequencies.

The example holds a heavy joint on the original 8 to 1 gear, starts at the warm 30 A steady condition and asks for 60 A for 200 ms. The board has a 12 V fan in 40 °C air. Each lead from the controller at the motor adds 1.419 mΩ including contacts. The separate power column tests whether the requested current at 12 rad/s fits while moving. It includes 460.8 W at the shaft, 210.6 W winding heat and 7.66 W in the three motor wires and terminals.

| Supply and rate | Extra peak power at speed | Margin to 125 °C in starting hold | First thermal trim | Current after 200 ms at rest |
|---|---:|---:|---:|---:|
| 33.6 V, 15 kHz | 321 W | 17.67 °C | 155 ms | 53.48 A |
| 42 V, 15 kHz | −54 W | 10.36 °C | 67 ms | 45.59 A |
| 42 V, 16.5 kHz | 8 W | 5.12 °C | 30 ms | 40.48 A |
| 42 V, 17 kHz | 29 W | 3.37 °C | 21 ms | 38.81 A |
| 42 V, 17.5 kHz | 50 W | 1.61 °C | 12 ms | 37.15 A |
| 42 V, 18 kHz | 71 W | −0.15 °C | 4 ms | 35.49 A |
| 42 V, 20 kHz | 154 W | −7.22 °C | Starting hold unavailable | — |

Use 17 kHz as the **comparison** for the ten-cell, 8 to 1 case. This split prioritizes more thermal margin than 17.5 kHz with more electrical margin than 16.5 kHz. Neither margin has been demonstrated on hardware. The [earlier 20 kHz reference](RAIL-POWER.md) remains useful for comparison. The modeled 17 kHz pulse loses 28% of the requested current integral and reaches 129.5 °C despite current limiting. It fails this pulse screen. A returned current value does not imply a permitted rating.

## The answer changes with heat, gearing and the length of wire

The [5,490 cases](../../revc/evidence/buyer-windows.csv) use 250 Hz spacing from 15 to 30 kHz. Each of 90 combinations gets its own range. They check the moving peak at full pack against the transfer limit and at a 5% loss from low pack against available voltage. The stationary check separately requires the [manufacturer model](../../revc/reference/mjbots/README.md) board and junction temperature ceilings plus sufficient current under its gradual reduction rule. Interpolation between published loss grid points remains an estimate.

- For the heavy 8 to 1 drive at 42 V, six tested rates fit with 0.10 m leads at 40 °C. The first is 16.5 kHz and the last is 17.75 kHz. At 1.20 m the first moves to 17 kHz. None fit at 50 °C. Check the [heavy range](../../revc/evidence/buyer-heavy.csv).
- At 12 to 1, 20 A steady and 40 A peak give the same ideal joint torque. The 42 V and 15 kHz case with 0.10 m leads ends the full 200 ms pulse at 40 A and below 93 °C. It has 66 W of moving power margin. Its higher motor speed and changed inertia still need a real gearbox comparison. This is a lower-current job.
- At 42 V and 40 °C, the uncooled c1 on the finger has 1.71 °C board margin at 15 kHz and exceeds the board limit by 2.67 °C at 30 kHz. The intermediate arm has 4.45 °C margin on the 5 V fan-cooled n1 and 31.05 °C on a bare x1 at 15 kHz. Retain the slower setting for the price and energy comparison. Low-speed ripple and force precision still need testing.

## The operating window remains conditional

The [model](../../revc/buyer_rates.py) uses the [coupled temperature calculation](JUNCTION.md) with a resistance-dependent hold duty, a 10,000 A/s request ramp and a 1 ms update. All [120 pulse comparisons](../../revc/evidence/buyer-pulse.csv) retain the alternative instantaneous heat-transfer result or an unavailable starting state. With [22 refined comparisons](../../revc/evidence/buyer-refine.csv), doubling the angular count to 720 and changing to exact thermal propagation at 0.25 ms left the classifications unchanged. The maximum differences were 0.034 A at 200 ms, 0.5 ms in trim onset and 0.047 °C in peak junction temperature.

The 125 °C screen is the x1 calculation's junction limit. A firmware thermal estimate and a physical junction temperature can differ. These are proposals based on published data from mjbots Robotic Systems, LLC and contributors, with [license and source notes](../../revc/reference/mjbots/README.md). No commercial firmware ran. Voltage excursions on [an isolated branch](ISLAND.md), independent stop access, external encoder and torque feedback, accuracy, clock behavior and mounting remain unverified. A ten-cell 55 V local budget is higher than the commercial voltage limits. A thermal result cannot clear that conflict.
