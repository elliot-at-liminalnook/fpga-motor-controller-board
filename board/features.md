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
| 1 | Three half-bridges: six MOSFETs that switch the motor's three wires | yes | | nothing | Lesson [01](../sim/01_half_bridge); the VESC copy's power stage, simulated | The largest and hottest part of the board |
| 2 | Gate drivers: turn the FPGA's small signals into the push a MOSFET needs | yes | | nothing | Lesson [02](../sim/02_gate_drive) | Part choice sets dead time and protection |
| 3 | Bus capacitors, input connector | yes | | nothing | The VESC copy's capacitor values | Tall parts; they set the board's height |
| 4 | Current sensing on all three phases | yes | | nothing | The VESC copy's shunt, amplifier and filter, simulated | Three amplifiers; careful layout |
| 5 | Bus voltage sensing | yes | | nothing | The VESC copy's divider, checked by hand | Two resistors |
| 6 | Supplies for the gate drivers and the logic | yes | | nothing | Nothing yet | One or two regulators; a noise source |
| 7 | Overcurrent trip that works without the FPGA | yes | | nothing | Nothing yet | A comparator per phase, or one in the gate driver |
| 8 | Defined state while the FPGA is not ready: every switch off | yes | | nothing | Nothing yet | A resistor per signal |
| 9 | Position sensor connector, for both Hall sensors and encoders | yes | | nothing | The MkVI's sensor port takes both, read from its manual. Wheel motors and joint motors may bring different sensors. | One connector |

## Group 2: from the VESC 6 MkVI

The numbers are the MkVI feature numbers in
[mkvi-features.md](../sim/baseline_vesc6/mkvi-features.md), where the
evidence for each is recorded.

| MkVI # | Feature | Proposal | Decided | Got to | Why | Main cost |
|---|---|---|---|---|---|---|
| 1 | Voltage sensing on all three phases | yes | | nothing | Lets the board measure the motor by itself, and test itself at power-on | Three dividers |
| 2 | Switchable current filter | yes | | nothing | Already built and simulated on the VESC copy | A switch and a capacitor per phase |
| 3 | Switchable phase voltage filter | yes | | nothing | Same | Same |
| 4 | Sensor supply of 3.3 V or 5 V, chosen in software | yes | | nothing | Our encoder's supply voltage has not been checked against its datasheet. This covers either answer. | One switch |
| 5 | Power switch, sleep, spin to start | later | | nothing | Makes the board pleasant to live with. Reaches into the supply design, so decide the supplies first. | A few parts; the hardest of these to get right |
| 11 | Motor temperature input on the sensor connector | yes | | nothing | Overheating a motor is easy and silent | One pin, one resistor |
| 12 | 5 V and 3.3 V outputs for outside devices | later | | nothing | Useful for a receiver or display. Sized once the supplies are chosen. | Regulator headroom |
| 13 | Status lights: power, running, fault | yes | | nothing | The cheapest debugging tool there is | Three LEDs |
| 10 | USB | open | | nothing | Depends on who talks to the computer: see question 3 | |
| 10 | CAN, a two-wire network for linking controllers | yes | | nothing | Was "later". A robot with six or nine motors needs its controllers linked from the start. | A transceiver chip and a connector |
| 6, 7, 8 | Serial port for a radio module, general connector, radio-control input | open | | nothing | On the VESC these are spare microcontroller pins. On ours they would be spare FPGA pins brought to a header. See question 3. | Connectors, board edge |
| 9 | Motion sensor (accelerometer and gyroscope) | yes, one per robot | | nothing | Was "no". A motor does not need one. A robot that balances cannot work without one. Where it sits (on a controller board or on the body) follows from question 6. | One small chip. It must sit rigidly on the body. |
| 14 | 80 A and 60 V | no | | nothing | See question 1. A first board at that level is a serious heat and safety design. | |

## Group 3: our own ideas

| # | Feature | Proposal | Decided | Got to | Where it came from | Main cost |
|---|---|---|---|---|---|---|
| A | The board measures all four motor values itself: resistance, inductance, pole pairs, and the constant linking speed to voltage | yes | | nothing | Asked for early in this project. Needs phase voltage sensing (Group 2, MkVI 1). Whether it needs anything more in hardware has not been worked out. | Not known yet |
| B | Isolation between the FPGA and the power side | open | | nothing | Open in the system map. Trampa's manual warns that ground loops damage controllers. | An isolator chip per group of signals; added delay |
| C | Fuse and reverse-polarity protection on the board | yes | | nothing | The VESC leaves both to the user. For a board on a bench, on the board is safer. | A fuse holder, one MOSFET or diode |
| D | Room around every part: nothing forced onto the back, no via with a 0.02 mm margin | yes | | nothing | What extending the VESC copy cost | A larger board |
| E | The layout checks from the VESC copy apply from the first track | yes | | nothing | [board_quality.py](../sim/baseline_vesc6/board_quality.py) | None |
| H | One channel is designed once, as a module, and copied | yes | yes, 2026-11-25 | nothing | The owner: modules will help in the long run. Placement is already a table in a script, so copying a channel is cheap. | The channel must be laid out to tile: its own edges, its own supply entry |
| I | One channel design drives both wheel motors and joint motors | yes | | nothing | Follows from the purpose above | Its current range must cover the larger of the two. Neither motor is chosen yet. |
| J | Wheel motors that are cheap and easy to get | open | | nothing | Hoverboard wheel motors are the obvious candidate: tyre, bearings and sensors built in. Their prices and electrical figures have not been checked. | Sets the channel's voltage and current |
| F | Stays within the limits of at least two assembly companies, checked on every run | yes | | nothing | [docs/reference/fabricators](../docs/reference/fabricators/README.md); already checked on the VESC copy | Rules out the very smallest features |
| G | Every part carries a supplier part number, so stock can be checked | yes | | nothing | The gap the fabricator check cannot cover | A column in the part list |

## Questions only the owner can answer

Each one changes several rows above.

1. **How much voltage and current should version 1 handle?** This now
   depends on the wheel and joint motors, which are not chosen (row J).
   The system map's placeholder is 24 V and 10 A peak. This sets the MOSFETs, the
   capacitors, the connectors and how much heat has to leave the board.
2. **Is the FPGA on this board, or on a board of its own that plugs in?**
   Plugging in an existing FPGA board is far less work and lets the FPGA
   be swapped. On-board is tidier. If it plugs in: which FPGA board?
3. **Who talks to the outside world?** USB, CAN and a radio link need
   something to run them. Either the FPGA does it, or a small
   microcontroller sits beside the FPGA for that job alone.
4. **Isolation: yes or no?** (Row B.)
5. **How will it be assembled?** By hand, or by a factory? One side or
   two? This sets the smallest part size worth using.
6. **Where do the controllers live?** All three answers are built from
   the same channel (row H), so this can wait until one channel works.
   - *One board in the body, six or nine channels.* One FPGA runs every
     motor. But three thick motor wires and a sensor cable per motor run
     down a leg that bends, all the way to the wheel.
   - *One small board at each motor.* Only power and the two CAN wires
     run down the leg. More boards, each needing its own controller.
   - *One board per leg, three channels, at the hip.* Short wires to the
     leg motors, one cable run to the wheel, and a third leg is a third
     identical board. Claude's proposal.
7. **Which open hardware licence?** Not chosen. The VESC copy's own files
   stay under the licence they came with.

## What this list does not cover

- **Part choices.** No part is named, because no datasheet has been read
  for this board.
- **Whether the proposals fit together.** Board size, cost and heat have
  not been estimated.
- **The FPGA's side.** What the algorithm needs from the hardware (sample
  timing, resolution) is not written down here yet.
