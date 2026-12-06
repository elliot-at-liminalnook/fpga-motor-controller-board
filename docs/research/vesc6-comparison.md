# Our board against simply buying a VESC 6

A study, 2026-11-30. It asks: what does our board give that buying
Trampa's VESC 6 MkVI would not? It is not a decision; it is for the owner.

The VESC's figures are from Trampa's product page, read on 2026-11-30.
The lines used are kept in
[vesc6-comparison/trampa-page.txt](vesc6-comparison/trampa-page.txt).
Our board's figures are from the project's own documents, named beside
each.

## What to take away

- **For driving a motor, the VESC 6 is the better buy today.** It is
  cheaper, stronger, finished and proven, and its control software
  already exists. Ours is half laid out, has never been built, and has no
  control code yet.
- **Ours only pays off in two ways:**
  - for features a robot's joints need, which the VESC lacks;
  - as a design that is open and checked throughout, which can be
    changed.
- **A suggestion, for the owner to decide:**
  - Buy one VESC 6 now, to try the motor and the balancing code.
  - Keep it as a yardstick for our board.
  - Consider VESCs for the wheel motors and our board for the leg joints.

## Where the VESC 6 wins

| | VESC 6 MkVI | Our board |
|---|---|---|
| Price | £185 + VAT each; £170 for 10 or more (Trampa's page) | About $321 each for five, before any respin ([price-estimate.md](price-estimate.md)) |
| Current | 80 A continuous, 120 A peak; "values depend on the temperature and air circulation" (Trampa's page) | 30 A all day, 60 A for a few seconds: the owner's figures for the ODrive D5065 (board/features.md, row O) |
| Battery | 11.1 to 48 V, 3S to 12S; spikes must stay under 60 V (Trampa's page) | 12S, 50.4 V full; 100 V MOSFETs and a brake resistor switch for braking spikes (board/decisions.md, 1 and 33) |
| Finished | Sold for years, in a housing | Half routed, not built, not reviewed by the owner (board/STATUS.md) |
| Control software | Motor modes DC, BLDC and FOC (field-oriented control); runs with or without a position sensor; traction control; configurable limits (Trampa's page); open-source firmware | **None yet.** The FPGA design that would run the current loop is not written, and it is the largest piece of work left |

## What ours has that the VESC does not

These are aimed at a robot's leg joints rather than a vehicle. Each is in
board/decisions.md, entry 33, unless named otherwise.

- **An FPGA on each channel** (decisions 30 and 33). The control loops
  run in logic, with room for the owner's own features. The VESC runs a
  microcontroller; its firmware is open source too, but it is an ordinary
  program.
- **Encoders:** two ports for incremental or absolute encoders (SSI and
  BiSS). An absolute encoder knows a joint's angle from the moment of
  power-on.
- **Limit switches:** two inputs, wired so that a broken wire reads "at
  the limit".
- **A holding brake driver**, for a brake that holds a joint still when
  the power is off.
- **A 24-bit force sensor input** (TI ADS1220).
- **An ID chip** with a factory-written number, so the robot can tell its
  boards apart.
- **Protection on the board:**
  - a fuse and a reverse-battery MOSFET (board/features.md, row C,
    records that the VESC leaves both to the user);
  - a battery switch that charges the capacitors gently;
  - a switch for a brake resistor;
  - an overcurrent trip that works without any software.
- **Isolation:** the CAN side, which talks to the rest of the robot, is
  separated from the battery side by an isolator. Whether the MkVI
  isolates anything was not checked, so this is not counted against it.
- **Open and checked throughout.**
  - No MkVI schematic has been published that we could find
    (sim/baseline_vesc6/mkvi-features.md).
  - Every part of ours is written down, with the datasheet page it came
    from, and rechecked by `make check`.

## What the comparison leaves out

- **Measurement:** neither board has been measured here. The VESC's
  ratings are the seller's.
- **Software beyond the page:** the VESC firmware's features were not
  read from its source, only from the seller's list.
- **The other side's costs:**
  - VAT and shipping for the VESC;
  - a respin of ours;
  - the time to write the FPGA's control code.
- **Other controllers,** such as ODrive and Moteus, which were not looked
  at.
- **How many boards the robot needs.** That depends on how many legs it
  has (board/features.md: six motors for two legs, nine for three), and
  it multiplies both columns.

This comparison has no script of its own: the VESC's figures come from a
web page that cannot be rerun offline. Our board's figures come from
documents whose own checks are in `make check` (price_estimate.py,
board/channel/thermal.py and the others).
