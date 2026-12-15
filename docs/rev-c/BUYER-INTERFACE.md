# A plug-in adapter has no direct gate stop on the published x1 or c1

**Keep the bought drive as a performance and cost comparison. Give it no independent stop credit from its control connectors.** An adapter can request a stop over the network. If the processor freezes, that request may never reach the switches. The two published boards give an external supervisor no dedicated contact directly on either driver control line. A supply cut still leaves local stored energy, a turning motor and the load to manage.

This is a [pad and source audit](../../revc/evidence/buyer-interface.json) of one published revision. A pad assignment tells us the intended electrical connection. It cannot establish a manufactured trace, a loaded configuration, a shutdown time or the behavior of a product supplied today.

## The processor owns both controls on the two published boards

The driver turns the small processor signals into commands for the six power transistors. In the reset configuration of the reviewed software, three signals request motor voltage and three tied inputs can turn off all six gates. The driver also has its own fault responses.

| Published board | Processor → driver | Enable from PC14 | Run permission from PC15 | Fault returns to PB13 |
|---|---|---|---|---|
| [x1 r1](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/hw/x1/r1/moteus_x1.kicad_pcb) | U4 → U5 DRV8353SRTAR | U5 pad 31 | U5 pads 33, 35, 37 | U5 pad 26 and R13 |
| [c1 r1.2](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/hw/c1/r1.2/moteus_c1.kicad_pcb) | U3 → U4 DRV8323SRTAR | U4 pad 30 | U4 pads 35, 37, 39 | U4 pad 25 and R3 |
| [n1 notes](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/hw/n1/DESIGN.md) | Processor pin list only | PC14 | PC15 | PB13 |

The checker compares every pad on the command, enable, run and fault nets. A hidden test point on any of these nets would change the result. The x1 net labels still say DRV8323. Its ordering code and the manufacturer's pin table identify the DRV8353. The tree has no n1 board file. Do not infer its connections from another model.

The [configuration](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/fw/drv8323.h#L227-L234) selects three-input pulse width modulation (PWM). A low on each INL pin then commands both switches off, independent of the corresponding INH input. The driver reports a fault through an output. Pulling the report low is no substitute for a power veto. See [Texas Instruments DRV8353, table 2](https://www.ti.com/lit/ds/symlink/drv8353.pdf#page=30) and [DRV8323, table 8-3](https://www.ti.com/lit/ds/symlink/drv8323.pdf#page=32). A different mode changes the meaning of the inputs.

The [driver settings](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/fw/drv8323.h#L305-L332) request latched overcurrent faults, 4 µs filtering and a 500 mV sense threshold. Even 72 A through 0.5 mΩ gives just 36 mV. This comparison concerns the raw sense input. The separate drain voltage detector, associated tolerance and complete short-circuit response need their own evaluation. A driver with protection can still accept a plausible but dangerous motor command.

## The current readings reverse the physical channel order

Both boards use processor pins PA0, PA1 and PA2 for phases A, B and C. The paths lead through Q1/Q2, Q3/Q4 and Q5/Q6 to X1, X2 and X3. On both boards, the driver returns amplified currents through 22 Ω and 1 nF filters to PB1, PA6 and PA3 respectively. That is converter order 3, 2, 1. The [input assignment](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/fw/moteus_hw.cc#L394-L414) and [converter reads](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/fw/bldc_servo.cc#L910-L922) agree. The checker also follows both sides of each sensing resistor through the named copper ties.

The [current transform call](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/fw/bldc_servo.cc#L1027-L1029) and [default output path](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/fw/bldc_servo.cc#L1287-L1304) both exchange the last two channels. A model that connects converter one straight to output one would miss this. Rotor phasing, wiring polarity and operation in the optional inverted mode remain untested.

## Amplifier settling reduces the available voltage

**Replace the earlier 0.60 µs allowance when evaluating the reviewed firmware.** The [timing calculation](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/fw/bldc_servo.cc#L284-L292) uses the slower of that floor and the [amplifier allowance](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/fw/drv8323.h#L34-L67). Gain 20 gives 1.50 µs. These are software settings. TI's typical 1% settling times for a 0.5 V step at that gain differ between the two parts, 1.0 µs on the x1 driver and 0.6 µs on the c1 driver. Neither value guarantees a complete reading at a large transient.

| Default family | Switching rate | Fraction of ideal voltage | Current per digital step | First current ceiling from sensing |
|---|---:|---:|---:|---:|
| x1 | 15 kHz | 91% | 80.57 mA | 133 A |
| n1 | 20 kHz | 88% | 80.57 mA | 133 A |
| c1 | 30 kHz | 82% | 20.14 mA | 33.25 A |

These figures use the [family settings](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/fw/bldc_servo_structs.h#L504-L515), [driver range](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/fw/drv8323.cc#L240-L253) and [conversion](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/fw/bldc_servo.cc#L307-L328). The configured current limits of 120, 100 and 20 A are lower. A digital step describes a single converter reading. Averaging may resolve smaller changes. Offset, timing and drift can instead make the error much larger.

- **Voltage.** At 15 kHz the half cycle lasts 33.33 µs. Reserving 1.50 µs at each end leaves 91%. In general the [usable fraction](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/fw/bldc_servo_control.h#L151-L175) is one minus four times switching frequency times the allowance. The [current controller](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/fw/bldc_servo_control.h#L1133-L1149) limits the voltage vector to that fraction times the filtered supply times [1.1547](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/fw/math.h#L30) divided by two. Above 30 kHz it updates every second switching period.
- **Current.** The x1's 0.5 mΩ resistor and gain 20 produce 10 mV per ampere. Divide 3.3 V by 4,096 steps and by 0.010 V/A to obtain 80.57 mA. The sense ceiling leaves 95% of 1.4 V. At gain 40 the step halves, but the x1 ceiling drops to 66.5 A and its 15 kHz voltage fraction to 85%. The c1 uses 2 mΩ.

## Recheck original files before relying on an interface

Run `python3 -B -m revc.buyer_interface --local` and `python3 -B -m unittest revc.test.test_buyer_interface`. See [the local source map](../../revc/reference/mjbots/README.md) and [driver documents](datasheet-log.md). The tests change the gate contact, phase request, amplifier order, resistor and timing assumptions separately. All five changes have to be detected. The evidence uses source text and hand calculations. It does not execute or install vendor firmware.

An implementation needs an independent stop path and verified support during the stop. Ask for an exposed, specified independent inhibit or demonstrate the complete alternative with a failed processor and live local energy. Keep the [adapter allowance](ECONOMICS.md) provisional until one of those paths works.
