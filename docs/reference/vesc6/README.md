# Reference: the VESC 6 MK5 schematic

A review of a published, working motor controller of the kind this
project is learning to design. The aim is to see which of the blocks in
our [system map](../../system-map.md) a real design includes, how it
builds them, and what it leaves out.

## The file

| | |
|---|---|
| File | [VESC_6_mk5.pdf](VESC_6_mk5.pdf), 6 sheets |
| Source | <https://vesc-project.com/node/311>, downloaded 2026-11-25 |
| Author | Benjamin Vedder (named in the title block) |
| Made with | KiCad (the PDF's own metadata) |
| Dated | Sheet 1: 2020-12-09. Other sheets: 2019-10-16. Revision c. |
| Licence | Creative Commons Attribution-ShareAlike 4.0, as stated on the source page |
| SHA-256 | `4e59bcbb610b8fcc1bbacc6380fab8409e1b0e43d14ac4b46cd13ab7444dc3bf` |

This is the MK5. The current product is the MkVI, and its schematic is
not on the source page. No MkVI schematic has been found. What we do
hold for the MkVI is Trampa's user manual, reviewed in
[../vesc6_mkvi_manual](../vesc6_mkvi_manual/README.md). The same page
also offers the original VESC 6, the VESC 6 Plus and the VESC 75/300;
those were not downloaded.

## How it was checked

1. **Every sheet was rendered and read**, and each finding below names
   the sheet and the part numbers (R17, U5 and so on) it rests on, so you
   can open the PDF and look.
2. **Part counts are machine-checked.** [verify.py](verify.py) confirms
   the file is the reviewed copy and that 19 part numbers and values
   appear on the stated sheet the stated number of times. It runs as part
   of `make check`.
3. **Numbers are worked out from the values printed on the schematic**,
   with the arithmetic shown.

What this does not establish:

- **Wiring was read by eye.** The script checks that parts are present,
  not how they are connected.
- **A schematic is not a board.** There is no layout and no parts list
  here, so nothing below says the product you can buy matches it.
- **What a chip does internally is not on the schematic.** Where a
  finding depends on that, it says "needs the datasheet". None of the
  datasheets have been read yet.

## What it has, block by block

Block numbers refer to the system map.

### 3. Gate driver (sheet 4)

- **One chip drives all three legs:** a DRV8301 (U3). It takes six PWM
  inputs from the microcontroller, INH and INL for each of A, B and C,
  and produces the six gate signals.
- **Bootstrap capacitors:** 220 nF per phase (C23, C24, C25), each from a
  BST pin to that phase's switch node. This is the floating high-side
  supply described in the system map.
- **Gate resistors:** 4.7 Ω on every MOSFET gate (sheet 6: R25, R26, R30,
  R31, R33, R34). Lesson 02 used 5 Ω for its strong-drive case.
- **Dead time is set by one resistor:** 10 kΩ (R13) on the chip's DTC
  pin. What dead time that gives needs the datasheet.
- **The chip is configured over SPI** (pins nSCS, SDI, SDO, SCLK) and
  reports problems on a FAULT pin, both wired to the microcontroller.
- **Enable defaults to off:** EN_GATE has a 10 kΩ pull-down (R48). The
  six PWM lines have no external pull-downs on the schematic.

### 4. Inverter (sheet 6)

- **Six IRF7749 MOSFETs** (Q1 to Q6), two per leg. Their ratings need the
  datasheet.

### 5. DC bus (sheet 6, sheet 4)

- **Bulk capacitors:** two 680 µF, 63 V (C46, C47): 1360 µF in total.
- **Ceramic capacitors:** two 4.7 µF, 100 V across each leg (C37, C39 to
  C41, C43, C44), plus two more at the driver (C26, C27): 37.6 µF.
- **Not on the schematic:** a fuse, reverse-polarity protection, inrush
  limiting, or anything to absorb braking energy.

### 6. Current sensing (sheet 6)

- **A shunt on every phase, in line with the motor wire.** Three 0.5 mΩ
  four-terminal resistors (R24, R29, R32) sit between each switch node
  and its motor connector. Four-terminal means separate pins for carrying
  the current and for measuring the voltage, so the measurement does not
  include the solder joints.
- **One AD8418 amplifier per shunt** (U5, U6, U7). Its two reference pins
  are tied one to the logic supply and one to ground. Its gain, and what
  that reference arrangement does, need the datasheet.
- **A two-speed filter after each amplifier.** A 1 kΩ resistor and 1 nF
  capacitor are always present. An analog switch (MC74VHC1GT66), driven
  by a microcontroller signal named CURR_FILTER, can add 15 nF.

      Fast: 1 / (2π × 1 kΩ × 1 nF)  = 159 kHz
      Slow: 1 / (2π × 1 kΩ × 16 nF) = 9.9 kHz

- **The driver chip's own current amplifiers are unused.** Their inputs
  (SN1, SP1, SN2, SP2) are grounded and their outputs (SO1, SO2) are not
  connected. The low-side MOSFET sources go straight to ground with no
  shunt.
- **Shunt signal and heat**, from voltage = current × 0.5 mΩ and
  heat = current² × 0.5 mΩ:

  | Current | Signal | Heat in the shunt |
  |---|---|---|
  | 10 A | 5 mV | 0.05 W |
  | 80 A | 40 mV | 3.2 W |
  | 120 A | 60 mV | 7.2 W |

### 7. Bus voltage sensing (sheet 4)

- **Divider:** 39 kΩ (R15) over 2.2 kΩ (R16), read by the microcontroller
  as AN_IN.

      Ratio: 2.2 / (39 + 2.2) = 0.0534, or 18.7 to 1
      60 V in gives 3.20 V out. 24 V in gives 1.28 V out.

- **A small MOSFET (Q7) sits in series**, with its gate on the 5 V rail.
  My reading is that it disconnects the divider when the board is off so
  it does not drain the battery. That is an interpretation.

### 8. Protection

- **No separate overcurrent circuit.** There is no comparator watching
  the current. Any hardware protection has to come from inside the
  DRV8301, through its FAULT pin; what it protects against needs the
  datasheet.
- **The driver's warning output is unused.** Its OCTW pin is not
  connected.
- **Board temperature:** a 10 kΩ thermistor in a divider with 10 kΩ
  (sheet 6: R27, R28), read by the microcontroller.
- **Motor temperature:** an input on the sensor connector with a 10 kΩ
  pull-up (sheet 1: R39).

### 9. Housekeeping supplies (sheet 4)

- **5 V comes from a switching regulator built into the DRV8301**, using
  a 22 µH inductor (L2), a diode (D4) and a feedback divider of 18 kΩ and
  3.3 kΩ (R11, R10). A protection diode (D5, marked "TVS 5V") guards the
  rail.
- **The logic rail comes from a TC2117 linear regulator** (U8) fed from
  5 V.
- **An on/off circuit controls the regulator's enable pin** (sheet 1,
  EN_BUCK). One branch, a 39 kΩ resistor and a diode (R41, D8), runs from
  motor phase A. My reading is that turning the motor by hand can wake
  the board. That is an interpretation. The MkVI manual describes a
  "spin to start" feature, which supports this reading but does not
  prove it for the MK5.

### 10. Position sensor (sheet 1)

- **One six-pin connector** (P4) carries three Hall or encoder signals,
  each with a 2.2 kΩ pull-up (R42 to R44), and the motor temperature.
- **Sensor supply is selectable** between 5 V and the logic rail (U11).

### 11. Phase voltage sensing (sheet 4)

- **On all three phases**, with the same 39 kΩ over 2.2 kΩ divider as the
  bus (R17 and R18, R19 and R20, R21 and R22). The 39 kΩ parts are marked
  "60V".
- **The filter can be switched in and out.** Each divider has a 100 nF
  capacitor (C49, C57, C59) whose ground connection passes through an
  analog switch, driven by a microcontroller signal named SENS_FILTERED.

      Resistance the capacitor sees: 39 kΩ and 2.2 kΩ in parallel = 2.08 kΩ
      Filter on: 1 / (2π × 2.08 kΩ × 100 nF) = 764 Hz

### Beyond our map

- **Microcontroller:** an STM32F40x in a 64-pin package with an 8 MHz
  crystal (sheet 3).
- **Communication:** USB, CAN through a TJA1051 transceiver (sheet 2), a
  general connector carrying serial and analog pins, and a servo-style
  input (sheet 1).
- **Bluetooth:** an NRF51822 radio module (sheet 1: U2).
- **Motion sensor:** a BMI160 (sheet 5).

## What it does not have

| In our system map | In the VESC 6 MK5 |
|---|---|
| 2. Isolation barrier | None. The microcontroller connects directly to the gate driver. |
| 8. Independent overcurrent comparator | None. Relies on the driver chip and firmware. |
| 5. Fuse and reverse-polarity protection | None on the schematic. |
| 1. Pull-downs on each PWM line | None external. The driver's enable pin is pulled down instead. |

## Checking the seller's claims

The claims are from Trampa's product pages for the MkVI, the later
revision, so this is a comparison with the MK5 schematic and not a
verification of the product on sale.

| Claim | Found on the MK5 schematic |
|---|---|
| Three phase shunts | Yes: R24, R29, R32. |
| Adjustable current and voltage filters | Yes: both are switchable, as described above. |
| Up to 60 V | Consistent: 63 V bulk capacitors, "60V" divider resistors, and a divider that gives 3.2 V at 60 V. |
| 80 A continuous, 120 A peak | Cannot be checked from a schematic. It depends on the MOSFET datasheet and on cooling. |
| 5 V and 3.3 V outputs | Both rails are brought out on the general connector (P5). The current available needs the datasheets. |

## What this suggests for our board

- **Our self-calibration plan matches what this design does.** Phase
  voltage dividers on all three phases, and a current sensor on each,
  are exactly the hardware block 11 and the self-calibration section
  call for.
- **Make the filters switchable.** The system map lists filter delay as
  the main risk in phase voltage sensing. This design avoids choosing:
  filter on for a clean reading, off for a fast one.
- **In-line shunts with a dedicated amplifier** are the choice here, over
  low-side shunts. That is one of our open decisions.
- **An integrated three-phase driver chip** replaces a good deal of
  discrete circuitry, at the cost of hiding how it works. That is another
  open decision, and for a teaching project it cuts the other way.
- **Our isolation barrier and independent overcurrent trip are additions
  beyond this design.** They cost parts, and they protect the FPGA from
  mistakes in logic that is still being written.
