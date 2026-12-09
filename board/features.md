# The new board: feature list

**What to take away:** this is the list of what our own board will do. It
is a proposal. Nothing in it is decided until the owner marks it, and
nothing in it has been designed. It is the specification the schematic
will later be checked against.

## What it is for

A robot whose legs balance on wheels. Two legs or three: the shape is
not settled, and is not meant to be humanoid. What matters more than the
shape, in the owner's words: maximum capability, minimum price, and
parts that are easy to get, off the shelf wherever possible.

The owner calls the limbs **appendages**, because they are meant to do
whatever is needed, not only walk. The picture is closer to an octopus
than to a person, but with appendages that are stiff and move quickly.
"Leg" below means an appendage used as a leg.

What that asks of the motor controller:

- **Several motors, not one.** A leg that balances on a wheel usually
  has three: two to move the leg and one to turn the wheel. Two legs is
  six motors, three legs is nine. That count is a rule of thumb, not a
  design.
- **Two kinds of motor, one kind of channel.** A wheel turns
  continuously. A leg joint pushes hard and slowly, usually through a
  gear or belt. Both are three-phase motors with a position sensor, so
  one channel design should drive either.
- **A "channel"** here means everything one motor needs: six MOSFETs, a
  gate driver, current and voltage sensing, and a sensor connector.
- **The robot has to know which way is up.** Balancing needs a motion
  sensor. One per robot, on its body, not one per motor.
- **The controllers have to talk to each other** and to whatever runs
  the balancing.

## Changed on 2026-11-29: every remaining feature

The owner asked on 2026-11-29 for every feature still open to be added, the board allowed to grow, and more FPGA logic
("we'll decide what to remove later"). Every row that had no decision is marked decided by that request; the choices
inside each are Claude's, in decisions.md, 33, for the owner to confirm. **Reached for each: schematic and board (placed;
routing and checks as STATUS.md says), sums from datasheet figures in channel/blocks.py and failsafe.py, no simulation,
not built.** Not done: spin to start (MkVI 5); the board measuring the motor (row A) needs only code, which is not written.
Row J (which wheel motor) is not a board feature and stays open.

## Changed on 2026-12-06: the audit's fixes

An audit on 2026-12-06 ([reviews/full-audit-2026-12-06.md](reviews/full-audit-2026-12-06.md)) found faults in several
of these features as drawn, and the owner asked for all of them to be fixed
([reviews/audit-fixes-2026-12-06.md](reviews/audit-fixes-2026-12-06.md); the choices are Claude's, in decisions.md, 35).
**No feature was added or taken away.** What changed in how far each has got:

- **Power button (MkVI 5):** now also simulated (lesson [12](../sim/12_power_on)). As drawn before, it could not
  switch the board on.
- **Overcurrent trip (row 7), brake resistor:** a hardware over-voltage trip was added to the same latch, and the
  trip now takes the switch commands low directly. Simulated in lesson [13](../sim/13_overvoltage_ladder).
- **Bus and phase voltage sensing (row 5):** reads to 85.7 V, was 59.3 V.
- **Hall sensor input (row 9):** safe with a 5 V sensor. The FPGA's three Hall nets are now inverted.
- **CAN (row R):** keyed connectors.

What the fixes cost: 57 parts (520, were 463); six mounting holes, each a 7.2 mm hole in the copper of all four
layers; no board area. Reached: schematic (passes), sums and tests (pass), board placed. Routing and the board's
checks are as STATUS.md says.

## Where the build stands

A prototype of one channel exists as a schematic and a board: see
[STATUS.md](STATUS.md) for what is in it and
[channel/README.md](channel/README.md) for how it was made. The "Got to"
columns below have not been filled in from it yet; STATUS.md is the
tracker until they are.

## What is fixed already

- **The control algorithm runs on an FPGA.** This board is everything
  between the FPGA's pins and the motor's wires.
- **The first motor is the ODrive D5065 270KV.** See the
  [system map](../docs/system-map.md).
- **Only open-source tools,** and every claim has a check.
- **FPGA control and an open design, even where that costs more.**
  Decided by the owner on 2026-11-25. Buying ready-made actuators with a
  controller built in may be the cheapest way to a working robot. It was
  considered and turned down: the open design and the reusable modules
  are worth more in the long run.
- **The copy of the VESC 6 stays** in [sim/baseline_vesc6](../sim/baseline_vesc6/README.md)
  as a reference and as the place the tools were proven. It is not being
  extended further.

## How to read the tables

- **Proposal** is Claude's suggestion: *yes* (in the first version),
  *later* (leave room for it, do not build it yet) or *no*.
- **Decided** is the owner's column. Empty means not decided.
- **Got to** says how far the feature has got on this board: nothing,
  schematic, simulation, board. Lessons and the VESC copy do not count,
  and are noted under "What we already have".
- **Main cost** is what the feature takes: area, parts, risk.

## Group 1: what a motor controller cannot do without

These are the blocks of the [system map](../docs/system-map.md). None is
optional. The choices inside each one are still open.

| # | Feature | Proposal | Decided | Got to | What we already have | Main cost |
|---|---|---|---|---|---|---|
| 1 | Three half-bridges: six MOSFETs that switch the motor's three wires | yes | yes, 2026-11-29: "add all remaining features" (decisions.md, 33) | nothing | Lesson [01](../sim/01_half_bridge); the VESC copy's power stage, simulated | The largest and hottest part of the board |
| 2 | Gate drivers: turn the FPGA's small signals into the push a MOSFET needs | yes | yes, 2026-11-29: "add all remaining features" (decisions.md, 33) | nothing | Lesson [02](../sim/02_gate_drive) | Part choice sets dead time and protection |
| 3 | Bus capacitors, input connector | yes | yes, 2026-11-29: "add all remaining features" (decisions.md, 33) | nothing | The VESC copy's capacitor values | Tall parts; they set the board's height |
| 4 | Current sensing on all three phases | yes | Method only: in the motor wire, by the owner on 2026-11-27 (decisions.md, 25) | schematic and board of the prototype channel; simulation in lesson [11](../sim/11_inline_current_sensing). Not built | The VESC copy's shunt, amplifier and filter, simulated; lessons [10](../sim/10_current_sensing) and [11](../sim/11_inline_current_sensing) | Three INA240 amplifiers and their capacitors; the current changes layer twice more at each shunt; the amplifiers' 80 V input rating against the 75 V ceiling |
| 5 | Bus voltage sensing | yes | yes, 2026-11-29: "add all remaining features" (decisions.md, 33) | nothing | The VESC copy's divider, checked by hand | Two resistors |
| 6 | Supplies for the gate drivers and the logic | yes | yes, 2026-11-29: "add all remaining features" (decisions.md, 33) | nothing | Nothing yet | One or two regulators; a noise source |
| 7 | Overcurrent trip that works without the FPGA | yes | yes, 2026-11-29: "add all remaining features" (decisions.md, 33) | nothing | Nothing yet | A comparator per phase, or one in the gate driver |
| 8 | Defined state while the FPGA is not ready: every switch off | yes | yes, 2026-11-29: "add all remaining features" (decisions.md, 33) | nothing | Nothing yet | A resistor per signal |
| 9 | Position sensor connector, for both Hall sensors and encoders | yes | yes, 2026-11-29: "add all remaining features" (decisions.md, 33) | nothing | The MkVI's sensor port takes both, read from its manual. Wheel motors and joint motors may bring different sensors. | One connector |

## Group 2: from the VESC 6 MkVI

The numbers are the MkVI feature numbers in
[mkvi-features.md](../sim/baseline_vesc6/mkvi-features.md), where the
evidence for each is recorded.

| MkVI # | Feature | Proposal | Decided | Got to | Why | Main cost |
|---|---|---|---|---|---|---|
| 1 | Voltage sensing on all three phases | yes | yes, 2026-11-29: "add all remaining features" (decisions.md, 33) | nothing | Lets the board measure the motor by itself, and test itself at power-on | Three dividers |
| 2 | Switchable current filter | yes | yes, 2026-11-25 | nothing | Already built and simulated on the VESC copy | A switch and a capacitor per phase |
| 3 | Switchable phase voltage filter | yes | yes, 2026-11-25 | nothing | Same | Same |
| 4 | Sensor supply of 3.3 V or 5 V, chosen in software | yes | yes, 2026-11-29: "add all remaining features" (decisions.md, 33) | nothing | Our encoder's supply voltage has not been checked against its datasheet. This covers either answer. | One switch |
| 5 | Power switch, sleep, spin to start | later | yes, 2026-11-25: the robot can turn itself off, and there is also a plain switch on the battery | nothing | Makes the board pleasant to live with. Reaches into the supply design, so decide the supplies first. | A few parts; the hardest of these to get right |
| 11 | Motor temperature input on the sensor connector | yes | yes, 2026-11-25 | nothing | Overheating a motor is easy and silent | One pin, one resistor |
| 12 | 5 V and 3.3 V outputs for outside devices | later | no, 2026-11-25: other devices are powered separately and join over CAN | nothing | Useful for a receiver or display. Sized once the supplies are chosen. | Regulator headroom |
| 13 | Status lights: power, running, fault | yes | yes, 2026-11-29: "add all remaining features" (decisions.md, 33) | nothing | The cheapest debugging tool there is | Three LEDs |
| 10 | USB | yes, for programming and bench power only | no, 2026-11-25: debugging goes through the FPGA, see row X. Changed 2026-11-28: a USB-C socket for writing the flash and powering the logic, row AG | nothing | Depends on who talks to the computer: see question 3 | |
| 10 | CAN, a two-wire network for linking controllers | yes | yes, 2026-11-25 | nothing | Was "later". A robot with six or nine motors needs its controllers linked from the start. | A transceiver chip and a connector |
| 6, 7, 8 | Serial port for a radio module, general connector, radio-control input | open | yes, 2026-11-29: "add all remaining features" (decisions.md, 33) | nothing | On the VESC these are spare microcontroller pins. On ours they would be spare FPGA pins brought to a header. See question 3. | Connectors, board edge |
| 9 | Motion sensor (accelerometer and gyroscope) | yes, one per robot | yes, 2026-11-29: "add all remaining features" (decisions.md, 33) | nothing | Was "no". A motor does not need one. A robot that balances cannot work without one. Where it sits (on a controller board or on the body) follows from question 6. | One small chip. It must sit rigidly on the body. |
| 14 | Voltage and current | no | 2026-11-25: 48 V and 60 A per channel | nothing | See question 1. A first board at that level is a serious heat and safety design. | |

## Group 3: our own ideas

| # | Feature | Proposal | Decided | Got to | Where it came from | Main cost |
|---|---|---|---|---|---|---|
| A | The board measures all four motor values itself: resistance, inductance, pole pairs, and the constant linking speed to voltage | yes | yes, 2026-11-29: "add all remaining features" (decisions.md, 33) | nothing | Asked for early in this project. Needs phase voltage sensing (Group 2, MkVI 1). Whether it needs anything more in hardware has not been worked out. | Not known yet |
| B | Isolation between the FPGA and the power side | open | yes, 2026-11-25 | nothing | Open in the system map. Trampa's manual warns that ground loops damage controllers. | An isolator chip per group of signals; added delay |
| C | Fuse and reverse-polarity protection on the board | yes | yes, 2026-11-25 | nothing | The VESC leaves both to the user. For a board on a bench, on the board is safer. | A fuse holder, one MOSFET or diode |
| D | Room around every part: nothing forced onto the back, no via with a 0.02 mm margin | yes | yes, 2026-11-29: "add all remaining features" (decisions.md, 33) | nothing | What extending the VESC copy cost | A larger board |
| E | The layout checks from the VESC copy apply from the first track | yes | yes, 2026-11-29: "add all remaining features" (decisions.md, 33) | nothing | [board_quality.py](../sim/baseline_vesc6/board_quality.py) | None |
| H | One channel is designed once, as a module, and copied | yes | yes, 2026-11-25 | nothing | The owner: modules will help in the long run. Placement is already a table in a script, so copying a channel is cheap. | The channel must be laid out to tile: its own edges, its own supply entry |
| I | One channel design drives both wheel motors and joint motors | yes | yes, 2026-11-25: one channel size | nothing | Follows from the purpose above | Its current range must cover the larger of the two. Neither motor is chosen yet. |
| AF | An FPGA on each channel, on the battery side, taking commands over CAN | yes | Battery side: yes, 2026-11-28 (decisions.md, 30). CAN only for commands: 2026-11-28, so row X stands. (USB-C came back the same day for programming and bench power only: row AG) | schematic and board (placed and routed, 2026-11-28); simulation only for the trial code in `fpga/`; not built | The owner, 2026-11-27: commands handled "almost instantaneously" on the board, higher-level commands from a Pi. Plan: [channel/fpga-plan.md](channel/fpga-plan.md) | As built on the board: 61 more parts; the board 10 mm longer (650 mm² more); seven supply pins further from their capacitor than the 4 mm limit; a programming header at battery potential (replaced by the USB-C socket of row AG). (The study's estimate was about 40 parts and 300 to 500 mm².) Also the FPGA's load on the driver's regulator |
| AG | A USB-C socket that powers the logic and writes the FPGA's flash, with no battery connected | yes | yes, 2026-11-28: "I sorta want the usb c to provide programming and power for the fpga + flash", and the plain (not isolated) way with a motor lock-out: "yes, go ahead with A" (decisions.md, 32). For programming only: commands stay on CAN | schematic and board (placed and routed, 2026-11-28); sums from datasheet figures (`channel/usbpower.py`, `channel/failsafe.py`), **no simulation**; not built | Replaces the programming header, which sat at battery potential and needed an isolated programmer. One cable on a desk is enough to load and try a design | 43 more parts (Claude's estimate before reading the datasheets was 10 to 12). No more board area: it fills the strip along the bottom edge. Four slots through the board for the socket's shell. With a cable and a battery both connected, the battery's negative is joined to the computer's ground; a logic gate holds the motor off meanwhile. The programming header is gone, so there is no second way to write the flash. More in STATUS.md |
| J | Wheel motors that are cheap and easy to get | open | | nothing | Hoverboard wheel motors are the obvious candidate: tyre, bearings and sensors built in. Their prices and electrical figures have not been checked. | Sets the channel's voltage and current |
| F | Stays within the limits of at least two assembly companies, checked on every run | yes | yes, 2026-11-29: "add all remaining features" (decisions.md, 33) | nothing | [docs/reference/fabricators](../docs/reference/fabricators/README.md); already checked on the VESC copy | Rules out the very smallest features |
| G | Every part carries a supplier part number, so stock can be checked | yes | yes, 2026-11-29: "add all remaining features" (decisions.md, 33) | nothing | The gap the fabricator check cannot cover | A column in the part list |

## Group 4: decided on 2026-11-25

The owner's answers to a list of 27 questions. "Yes" in the Decided
column of the other groups comes from the same answers.

| # | Decision | What it means for the board | Main cost |
|---|---|---|---|
| K | Three appendages for now: two with 3 motors, one with 4. More can be added later. | 10 channels in all. Nothing may assume exactly three appendages. | |
| L | One board per appendage, carrying 3 or 4 channels | One board design with four channel positions, one left empty where only three are needed. To be confirmed once a channel's size is known. | A large board |
| M | Each appendage is its own unit in software. Other units, such as a camera, join as equals. | Every board is complete by itself: its own FPGA, its own link to the network, no board is "the master". | An FPGA board per appendage |
| N | "48 V" supply: a battery of 12 cells in series | 12 × 3.7 V = 44.4 V on the label, 12 × 4.2 V = 50.4 V fully charged. (3.7 and 4.2 V per lithium-ion cell are general figures, not from a battery datasheet.) Every part on the power side must survive 50.4 V plus switching spikes. Claude's proposal, not yet decided: parts rated for 80 V or more, so the full battery is 63% of the rating. | Higher-voltage MOSFETs and capacitors |
| O | 60 A per channel, one channel size | Matches the D5065: ODrive gives 45 A continuous in free air, 65 A with forced air, 85 A for 3 seconds (see the [system map](../docs/system-map.md)). Decided 2026-11-25: **30 A all day, 60 A peak for a few seconds.** | Heat. The largest design problem on the board. |
| P | An encoder on the motor and a second one on the joint | Two position sensor inputs per channel. The D5065's rear shaft is meant for an encoder. | A second connector and more FPGA pins per channel |
| Q | Swappable tips | A standard connector at the end of an appendage. What it carries is not decided. | A connector that survives being a wrist |
| R | Plug-in FPGA board: the owner's Sipeed "Tang 25K" | Our board has a socket for it. Taken to be Sipeed's Tang Primer 25K. That is Claude's guess from the name and has not been checked against the board or Sipeed's documents. Its pin count and connector have not been read, and they decide how four channels share it. | The socket fixes the board to one FPGA board's shape |
| S | A small microcontroller as well. Balancing runs on an ESP32 or a Raspberry Pi for now, perhaps on the FPGA later. | The FPGA runs the motors. Something else decides where they should go, and reaches the board over CAN. | |
| T | A stop signal the motor driver obeys by itself | One input that switches every MOSFET off in hardware, without waiting for the FPGA's logic. Software elsewhere decides when to pull it. This is Claude's reading of "software-only emergency stop, plus a quick signal that shuts the driver off safely". | A few gates per channel |
| U | Brake resistor on the board | When an appendage stops quickly its motor pushes energy back into the supply. A switch dumps the excess into a resistor as heat. | A power resistor, a MOSFET, and more heat |
| V | Limit switch input, per channel | A hard stop for a joint | One pin |
| W | Force or torque sensor input, per channel | Lets an appendage feel what it touches. The kind of sensor is not chosen, and it decides the circuit. | An amplifier and a converter per channel |
| X | Board status and debugging go to the FPGA over the isolated link | No USB on our board. Claude's proposal: one shared serial bus (SPI) across the isolation barrier carries the measurements, the fault flags, temperatures and the appendage's identity. The FPGA board's own USB serves the laptop. | Isolator channels |
| Y | Holding brake output, per channel | A holding brake clamps a joint by a spring and is released by powering a coil. With the power off, the appendage stays where it is. The board provides the switched output. The brake is a mechanical part bought separately. | A transistor and a diode per channel, and a supply for the coil |
| Z | An identity chip on each appendage, readable by the central computer | The robot learns what is plugged in, and where | One small memory chip |
| AE | Heat leaves through the robot's metal frame: the board bolts to it | The hot parts sit where they can press against the frame, and the board needs mounting holes and a flat face there. With parts on one side (row AA), the other side is free to be that face. How the heat crosses from part to frame is the thing to design. | The frame becomes part of the electrical design: it must be there, and be metal |
| AA | Factory assembly, parts on one side | Cheapest to have made, and the larger board is accepted | Board area |
| AB | A plain rectangle that stacks and fits along an appendage | | |
| AC | Cost is not a limit for now: design the board we want first | | |
| AD | A very permissive licence: anyone may use it | Which licence is not chosen | |

## Lessons asked for

- **The switchable filters:** what a filter does to a measurement, and
  why one would want to turn it off.
- **The brake resistor:** where braking energy goes, and how much of it
  there is.

## Questions only the owner can answer

Each one changes several rows above.

Answered on 2026-11-25 and moved to Group 4: voltage and current, the
plug-in FPGA, who talks to the outside world, isolation, assembly,
where the controllers live, and the kind of licence.

Still open:

1. **Answered 2026-11-25: bolted to the robot's metal frame** (row AE).
2. **Answered 2026-11-25: 30 A all day, 60 A peak.** The owner first
   said 45 A, then settled on 30 A. The table is kept as the reasoning.
   From the D5065's recorded figures (0.031 Nm/A, 39 mΩ per phase), with
   motor heat worked out as 1.5 × current² × resistance:

   | Current | Torque | Heat in the motor |
   |---|---|---|
   | 20 A | 0.62 Nm | 23 W |
   | 30 A | 0.93 Nm | 53 W |
   | 45 A | 1.40 Nm | 118 W |
   | 60 A (the peak) | 1.86 Nm | 211 W |

   45 A is the most ODrive allows continuously in free air. The board's
   own heat is not in this table: it depends on MOSFETs not yet chosen.
3. **Answered 2026-11-25: the "Tang 25K"** (row R). The exact product
   is still to be checked against the board itself.
4. **Answered 2026-11-25: 12 cells** (row N).
5. **What does the tip connector carry?** Power only, power and CAN, or
   also a motor's three wires?
6. **Does row T say what you meant** about the stop signal?
7. **Not yet answered from the first list:** the board measuring the
   motor by itself (row A), the sensor supply select (MkVI 4), status
   lights (MkVI 13), where the motion sensor sits (MkVI 9), spare pins
   on a header (MkVI 6 to 8), and rows F and G.
8. **Which permissive licence?** To be chosen after reading the
   candidates.

## What this list does not cover

- **Part choices.** No part is named, because no datasheet has been read
  for this board.
- **Whether the proposals fit together.** Board size, cost and heat have
  not been estimated.
- **The FPGA's side.** What the algorithm needs from the hardware (sample
  timing, resolution) is not written down here yet.
