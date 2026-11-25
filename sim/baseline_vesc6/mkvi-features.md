# The VESC 6 MkVI's features, and where our copy stands

The goal: bring our working copy in `kicad/` up to the hardware features
of Trampa's current VESC 6, the MkVI.

**The difficulty:** no MkVI schematic has been published that we could
find. So each feature is established from three sources that *are*
available, and then built from the nearest published circuit.

| Source | What it gives |
|---|---|
| Trampa's product page, <https://trampa.co.uk/product/vesc6-mk6/>, read 2026-11-25 | The seller's feature list |
| Trampa's manual, [reviewed here](../../docs/reference/vesc6_mkvi_manual/README.md) | Connectors and ratings |
| The official firmware, open source: <https://github.com/vedderb/bldc>, commit `8264240`, file `hwconf/trampa/vesc6/hw_60_core.h` | Which microcontroller pin does what, for each hardware revision. Line numbers below refer to this file. |
| The official MK5 schematic, [reviewed here](../../docs/reference/vesc6/README.md) | Real circuits for most of these features |

The firmware is the strongest of these. It is the software that runs on
the MkVI, so where it says "on the MK6, pin PA4 selects the sensor
voltage", that pin exists on the board. What it cannot say is which parts
sit between the pin and the outside world.

## Feature by feature

"Our copy" means the upstream community design as we received it, read
from its netlist.

| # | MkVI feature | Evidence | Our copy as received | Now |
|---|---|---|---|---|
| 1 | Current and voltage sensing on all three phases | Product page. Firmware lines 48 to 49. | Present | Present |
| 2 | Adjustable current filter | Product page. Firmware lines 71 to 72: pin PD2. | Absent. Fixed filter; pin PD2 unused. | **Added, change 01** |
| 3 | Adjustable phase voltage filter | Product page. Firmware lines 74 to 79: pin PC13, MK5 and MK6. | Absent. No filter at all. | **Added, change 01** |
| 4 | Sensor supply set to 3.3 V or 5 V in software | Product page ("new in the MkVI"). Firmware lines 83 to 92: pin PA4, high = 5 V. | Absent. Sensor connector P4 is wired to 5 V. | Not done |
| 5 | Power switch, sleep, auto power-off, spin to start | Product page, manual. Firmware lines 95 to 109: pin PC5 holds the power on and also reads the button. | Partial. A switch input reaches the gate driver chip's regulator-enable pin. Nothing lets the microcontroller hold power on or turn it off; PC5 is an unused label. | Not done |
| 6 | Second serial port (for a radio module) | Product page ("new in the MkVI"). Firmware lines 256 to 265: pins PC11 and PC12. To free them, the gate driver's data lines moved to PB3 and PB4 (lines 349 to 357). | Absent. The gate driver still uses PC11 and PC12. | Not done |
| 7 | General connector: serial port, I2C, SPI, two analog inputs | Manual page 3. Firmware lines 242 to 254, 278 to 284, 326 to 336. | Mostly absent. One analog input is on connector P6. The serial pins are named on the microcontroller sheet and go nowhere. | Not done |
| 8 | Radio-control (PPM) input | Manual page 3. Firmware lines 268 to 276: pin PB6. | Absent. Named on the microcontroller sheet, no connector. | Not done |
| 9 | Motion sensor wired by SPI | Product page ("new in the MkVI"). Firmware lines 369 to 381: a BMI160 on pins PA15, PC15, PB2, PB12. | Different. An LSM6DS3TR-C on a two-wire (I2C) link. | Not done |
| 10 | USB, CAN, debug port | Product page, manual | Present | Present |
| 11 | Position sensor port with motor temperature | Manual page 3. Firmware lines 286 to 300. | Present (P4) | Present |
| 12 | 5 V at 1 A and 3.3 V at 0.5 A for external devices | Product page, manual | Regulators are present. What they can supply needs their datasheets. | Not assessed |
| 13 | Three status lights: power, running, fault | Manual page 3 | Two lights, no power light | Not done |
| 14 | 80 A continuous, up to 60 V | Product page, manual | Depends on the MOSFETs, the board's copper and cooling. Not something a schematic can show. | Not assessed |

Terms: **I2C** and **SPI** are two common ways for chips to exchange
data over a few wires. **PPM** is the pulse signal a radio-control
receiver puts out. **CAN** is a two-wire network.

There is also an "HP" variant of the MkVI. In the firmware its only
hardware difference is a 0.3 mΩ shunt in place of 0.5 mΩ (lines 210 to
214) and higher current limits.

## What "added" means, and does not

Change 01 added features 2 and 3 **to the schematic, the simulation and
the board**. See the [baseline notes](README.md#change-01-switchable-filters)
and [the board half](README.md#change-01-on-the-board).

- **The board passes KiCad's checks, and no more than that.** The 18
  parts are placed and connected, on the back. Whether the layout is
  electrically good has not been judged. One via has a 0.02 mm margin.
- **The upstream firmware does not know about the phase filter.** It
  already drives PD2 for the current filter. It has no line for PC13.
- **The circuits are the MK5's, not the MkVI's.** The firmware shows the
  MkVI uses the same two pins, which suggests the same arrangement. It
  does not prove the same part values.

## Suggested order for the rest

One block at a time, each with its datasheets read first.

1. **Feature 4, sensor supply select.** Small, and it matters for our
   encoder plan. Needs a load-switch or regulator datasheet.
2. **Features 6, 7 and 8, connectors.** Mostly wiring: move two gate
   driver lines, add three connectors.
3. **Feature 5, power switch.** The most intricate. The MK5 schematic
   has a circuit to study, on sheet 1.
4. **Feature 9, motion sensor.** Needs the sensor's datasheet; least
   relevant to driving a motor.

For our own FPGA board, features 2, 3 and 4 are the ones that carry
over. The rest belong to the VESC as a product.
