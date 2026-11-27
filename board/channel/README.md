# The prototype channel

**What to take away:** this is a first, complete pass at one motor
channel: parts chosen from datasheets, a schematic that passes KiCad's
checks, a board with every part placed and every connection made, a
heat calculation, and a motor model to test a controller against. It is
a proof of concept built quickly, on purpose. It has not been built, and
nobody should build it yet.

A "channel" is everything one motor needs. The robot's board for one
appendage will carry three or four of these.

## What is in it

| Block | Parts | What it does |
|---|---|---|
| Power stage | 6 × CSD19532Q5B MOSFETs, 3 shunts (one in each motor wire), capacitors | Switches the battery onto the motor's three wires |
| Gate driver | DRV8353RS | Drives the MOSFETs, makes 3.3 V, and shuts everything off on overcurrent. Its own current amplifiers are not used (../decisions.md, 25) |
| Sensing | 3 × INA240A1 current amplifiers, 2 × ADS7038 converters, dividers, 6 × SN74LVC1G66 switches | Reads each motor wire's current with its own amplifier (lesson 11), and turns currents, voltages and temperatures into numbers through the switchable filters of lesson 03 |
| Isolation | 2 × ISO776xF, 1 × ISO7761 | Carries every signal between the FPGA and the power side with no electrical connection |

120 parts on 90 nets. Why each was chosen is in
[../decisions.md](../decisions.md). Where each figure was read is in
[../datasheet-log.md](../datasheet-log.md). What is and is not built is
tracked in [../STATUS.md](../STATUS.md).

## How it is made

Nothing here is drawn by hand. Three scripts, run in order, and three
that judge the result:

| Step | Script | Makes |
|---|---|---|
| 1 | [circuit.py](circuit.py) | Nothing: it IS the circuit, a list of parts and the net on every pin |
| 2 | [schematic.py](schematic.py) | `kicad/channel.kicad_sch`, then checks it |
| 3 | [layout.py](layout.py) | `kicad/channel.kicad_pcb`: places, draws the power copper, routes. The signal tracks are laid by the negotiating router in [tools/router](../../tools/router/README.md); `--router=greedy` brings back the old one |
| any time | [check.py](check.py) | Nothing: runs every check on what is there. `make check` runs it. |
| any time | [loop.sh](loop.sh) | Step 3 and then every check, with a short summary. About 45 seconds. |
| before trusting a check | [planted.py](planted.py) | Nothing: damages a copy of the board once for every check and confirms the check says FAIL. About 3.5 minutes. `make check` runs it. |

The schematic is a grid of parts with a name label on every pin. It is
not pleasant to read. It is exactly the circuit in `circuit.py`, KiCad
opens it, and KiCad's netlist from it is what the board is built from.

`layout.py` takes about 70 seconds, 45 of them in the negotiating router,
and `check.py` about 12 (measured on 2026-11-27). Its last lines say how many seconds each step took.

`./loop.sh` runs both and prints a short summary ending in PASS or FAIL.
It runs `check.py` itself, so nothing is checked more lightly than
usual. `./loop.sh place` only places the parts and asks KiCad whether
any overlap, which takes about 4 seconds; the board file is then left
unrouted until the next full run.

## The board

154 by 50 mm, four copper layers, parts on one side.

| Layer | Use |
|---|---|
| Front | The parts, the power copper, and most tracks |
| Inner 1 | Ground, all of it. One piece under the power side, one under the FPGA side. |
| Inner 2 | Supply. Battery voltage under the power stage, 3.3 V under the rest. |
| Back | Ground, tracks that had to cross, and the heat islands under the MOSFETs. This face bolts to the frame. |

Left to right: battery pads and bulk capacitors; three half-bridges, one
per column, each with its motor pad below it; the gate driver; the
sensing parts and converters; the three isolators astride a 3 mm gap
with no copper in it on any layer; the header to the FPGA.

In each half-bridge column the current runs straight down: supply band,
high-side MOSFET, the motor's node, low-side MOSFET, shunt, ground.

**How the routing was done.** The fine-pitch chips first get every pin
led straight out and spread apart, by geometry. Then the grid router
from the reference board's helpers connects the signals, shortest nets
first. Then every pad on a ground or supply net gets a via down to its
plane, in whatever room is left beside it. Whatever the router cannot
connect is listed, not hidden.

## Heat

The owner's decisions: 30 A all day, 60 A for a few seconds, heat out
through the robot's frame. [thermal.py](thermal.py) is the hand
calculation, and `check.py` runs it.

**How much.** The whole channel makes about 14 W at 30 A and about 51 W
at 60 A. Nearly all of it is the MOSFETs' on-resistance, which rises
with temperature: 4.9 mΩ at most when cool, 1.75 times that at 125 °C.

**The path.** Each MOSFET's heat leaves through its large pad, down 25
copper-plated holes to a copper island on the back, through a soft
insulating pad, into the frame. The islands are not at ground voltage
(they are the battery supply or a motor wire), which is why the pad must
insulate.

| Link | °C per watt | Rests on |
|---|---|---|
| Inside the MOSFET to its pad | 0.8 | Datasheet, maximum |
| The 25 holes through the board | 7.6 | Hand calculation; 25 µm plating is assumed |
| The insulating pad, high side | 4.1 | Assumed pad: 0.5 mm thick, 3 W/m·K |
| Total, high side | 12.5 | |

**The result,** with the frame at 50 °C:

| Case | Heat per MOSFET | Inside temperature |
|---|---|---|
| 30 A, motor turning | 2.2 W | 78 °C |
| 30 A, motor held still, shared by a pair | 3.9 W | 98 °C |
| 30 A, motor held still, one MOSFET takes it all | 7.7 W | 147 °C, against a 150 °C limit |
| 60 A, if it lasted for ever | 8.3 W | 154 °C: it must not last |

What that says:

- **Turning, 30 A is comfortable.**
- **Holding still at 30 A is the hard case,** and a robot holding a pose
  does exactly that. With the heat shared it is fine. In the worst
  alignment it is at the limit. The controller should watch the board's
  temperature sensor, which sits between two half-bridges.
- **60 A is a matter of about one second, and much less with the motor
  held still.** The rough estimate in `thermal.py` says three seconds
  to 125 °C. [Lesson 06](../../sim/06_heat_path/README.md) models the
  path in more detail and says about 1.3 seconds with the motor turning,
  and between a tenth and a third of a second held still, where one
  pair of MOSFETs takes all the heat. Use lesson 06's figures. Every one
  of them rests on assumed heat capacities; a measurement on a built
  board should replace them.
- **The holes and the pad are four fifths of the path.** Those are the
  places to improve: more or filled holes, a thinner or better pad, a
  larger island. The MOSFET itself is a small part of it.

The figures marked "assumed" have no datasheet behind them. They are the
weakest part of this.

## The motor model

[sim/05_motor_plant](../../sim/05_motor_plant/README.md) is a
physics-based model of the D5065, with a current controller closed
around it through a model of this board's measurement chain: shunt,
amplifier, filter, 12-bit converter. Its results are checked against
hand calculations there.

## State of the board

See [../STATUS.md](../STATUS.md) for the current counts: connections
made, rule-check findings, and what each factory would say.

## What is not covered

- **It has never been built or powered.**
- **Route quality.** The router keeps clearances. It does not think
  about noise. The reference board's layout checks
  ([board_quality.py](../../sim/baseline_vesc6/board_quality.py)) now
  run on this board: plane under signal tracks, decoupling distance,
  isolation gap. What they still find is in STATUS.md.
- **Current in the copper.** Now calculated, by
  [powerpaths.py](powerpaths.py) (section 5 of `check.py`). For every
  link of the loop from the battery pads through a half-bridge to the
  motor pad and back, it measures the copper the zone filler really
  left, cut by cut, and works out resistance, watts at 30 A and 60 A,
  current per via, and a rough temperature rise. A hand calculation
  sits beside the worst link. What it found: the phase islands on the
  back were down to 2.4 mm of their 7.2 mm beside the shunts' ground
  vias (about 77 C of warming at 60 A by its estimate). They are now
  4.8, 4.8 and 3.8 mm (17, 17 and 26 C). Still not covered: current
  crowding at pads and vias, the wire pads and solder joints, the real
  copper and plating thickness (assumed, no fabricator's page read),
  and the board run on a bench without the frame behind it, where the
  copper has nothing to cool it and the estimate does not apply. One
  ground via of the 20 or 21 at each shunt has its front copper cut
  away by a passing track; this is recorded, not fixed.
- **Footprints.** The MOSFET's and the gate driver's are the project's own,
  written by `footprints.py` into `channel.pretty/` from TI's drawings, and
  `check.py` section 6 measures them on the board. The rest are KiCad's;
  the shunt's is known to be wrong for any real 0.5 mΩ part (none is chosen).
- **The 3.3 V regulator.** Simulated in
  [lesson 07](../../sim/07_buck_regulator/README.md) with a model
  written for that lesson, not the maker's. Overload and start-up are
  not simulated.
- **Passive parts and connectors.** [bom.md](../bom.md) proposes part
  numbers for most. Two have none, stock was not read for any, and the
  wire pads are not shown good for 60 A.
- **Firmware.** None exists. What it must do for this board to be safe
  is collected in [firmware-notes.md](firmware-notes.md).
- **Settings the driver needs.** Its power-on settings are wrong for
  these MOSFETs; see lesson 08.
- **The schematic's readability.**
- **Board-level parts:** fuse, reverse-polarity protection, brake
  resistor, CAN, FPGA socket, encoder connectors, identity chip.
