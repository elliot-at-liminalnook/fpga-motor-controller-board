# The prototype channel

**What to take away:** this is one motor channel with every feature on
it: parts chosen from datasheets, a schematic that passes KiCad's
checks, and a board with every part placed. **Not every connection is
made, and it is not ready to build.** What is and is not done is in
[../STATUS.md](../STATUS.md); what an audit found on 2026-12-06, and
what was done about it, is in
[../reviews/audit-fixes-2026-12-06.md](../reviews/audit-fixes-2026-12-06.md).

A "channel" is everything one motor needs. Since 2026-11-29 this board
also carries things a robot needs only once (the battery entry, the
supplies, USB, a motion sensor). Whether those move to a board of their
own is an open question for the owner ([../questions.md](../questions.md), 28).

## What is in it

| Block | Parts | What it does |
|---|---|---|
| Power stage | 6 × IPB027N10N5 MOSFETs (Infineon, D2PAK), 3 shunts (one in each motor wire), capacitors | Switches the battery onto the motor's three wires |
| Gate driver | DRV8353RS | Drives the MOSFETs. Its own current amplifiers and its regulator are not used |
| Trip gates (since 2026-12-06) | 3 × SN74LVC2G08 | Take the six switch commands low when the hardware trip acts, without waiting for the driver's ENABLE pin |
| Sensing | 3 × INA240A1 current amplifiers, 2 × ADS7038 converters, dividers (to 85 V), 6 × SN74LVC1G66 switches | Reads each motor wire's current and the voltages and temperatures |
| FPGA block | Lattice ECP5 (LFE5U-45F, 256 balls), W25Q32JV flash, 12 MHz oscillator, a watchdog timer, the enable chain in logic chips | Runs the switch timing, the current loop, the protection and CAN FD |
| USB | USB-C socket, FT232HQ bridge chip, protection diodes, a lock-out | One cable, with no battery, powers the logic and writes the FPGA's flash. The motor cannot run while it is in |
| Battery entry (since 2026-11-29) | 50 A fuse, surge diode, shunt, TPS48111 controller and its MOSFET, a reverse-battery MOSFET, the power button's circuit | Switches the board on and off, starts the bus gently, trips at 75 A and 120 A, blocks a battery connected backwards |
| Supplies (since 2026-11-29) | LM5164 (12 V), TPS62933 (5 V), 2 × TLV62569 (3.3 V, 1.1 V), TLV73325P (2.5 V), two TPS2116, TPS2553 | Every rail from the battery or the USB cable, and a switched 5 V or 3.3 V for the sensors |
| Brakes (since 2026-11-29) | 2 × IPB027N10N5, UCC27524, a comparator, CSD19538Q3A | Switches a brake resistor across the bus above 57 V, with no help from the FPGA; drives a holding brake |
| Hardware trip (since 2026-11-29) | 2 × LM339LV, inverters, a latch | Stops the bridge at ±80 A in any phase, and since 2026-12-06 at 60 V on the bus |
| Position, force, motion, identity (since 2026-11-29) | 2 encoder ports (AM26LV32E, AM26LV31E), Hall and limit inputs, ADS1220, ICM-42688-P, 24AA025E48 | The sensors a joint needs |
| Isolation and CAN | 1 × ISO7763, 1 × TCAN1044AV, two keyed 5-pin connectors, a tip connector | Carries CAN and a stop line between the battery side and the cable, with no electrical connection |
| Mechanical (since 2026-12-06) | 6 mounting holes, 3 alignment marks, 23 test points | Bolting it down, placing its parts by machine, probing it |

520 parts on 317 nets. Why each was chosen is in
[../decisions.md](../decisions.md). Where each figure was read is in
[../datasheet-log.md](../datasheet-log.md).

## How it is made

Nothing here is drawn by hand. Three scripts, run in order, and three
that judge the result:

| Step | Script | Makes |
|---|---|---|
| 1 | [circuit.py](circuit.py) | Nothing: it IS the circuit, a list of parts and the net on every pin |
| 2 | [schematic.py](schematic.py) | `kicad/channel.kicad_sch`, then checks it |
| 3 | [layout.py](layout.py) | `kicad/channel.kicad_pcb`: places, draws the power copper, routes. The signal tracks are laid by the negotiating router in [tools/router](../../tools/router/README.md); `--router=greedy` brings back the old one |
| any time | [check.py](check.py) | Nothing: runs every check on what is there. `make check` runs it. |
| any time | [blocks.py](blocks.py), [powerpaths.py](powerpaths.py), [failsafe.py](failsafe.py) and others | Nothing: the hand sums. `check.py` runs them |
| any time | [test_audit.py](test_audit.py) | Nothing: tests the fixes of the 2026-12-06 audit, each undone in a copy and shown to fail. `make check` runs it |
| before trusting a check | [planted.py](planted.py) | Nothing: damages a copy of the board once for every check and confirms the check says FAIL. **Out of date since 2026-11-29** (STATUS.md) |

The schematic is a grid of parts with a name label on every pin. It is
not pleasant to read. It is exactly the circuit in `circuit.py`, KiCad
opens it, and KiCad's netlist from it is what the board is built from.

`layout.py` takes about four hours since 2026-11-29, nearly all of it in
the negotiating router. Its earlier stages take seconds and can be run
alone: `python3 layout.py --stop-after=place` (11 s), `=power` (13 s),
`=planes` (2 minutes), `=safety` (15 minutes: the first two routing
passes). Placement mistakes show up there, without the wait.

- **While it runs, `kicad/channel.kicad_pcb` is an empty board.** Do not
  run `check.py` until it has finished.
- **It needs several gigabytes of memory.** The first run of 2026-12-06
  used 2.3 GB and was killed under a 2.4 GB cap when its repair step
  started KiCad on top of that. The second reached 4 GB in its last
  routing pass and was killed there; the router was changed for that
  (`tools/router/README.md`), and no full run has been made since.
  `python3 layout.py --resume` picks up from a board the script had
  saved: repair, stitching and the final pour, 15 minutes.
- `out/negotiate-rounds.log` has one line per routing round, and at the
  end of each pass says where any nets still clash.

## The board

180 by 150 mm, four copper layers, parts on one side. (164 by 65 mm
until the full-feature blocks came on, on 2026-11-29: decisions.md, 33.)

| Layer | Use |
|---|---|
| Front | The parts, the power copper, and most tracks |
| Inner 1 | Ground, all of it. One piece under the battery side, one under the CAN side. |
| Inner 2 | Supply. Battery voltage under the power stage and the battery entry, 3.3 V under the rest, 5 V from the cable under the CAN side. |
| Back | Ground, tracks that had to cross, the heat islands under the MOSFETs, and the FPGA's 1.1 V. This face bolts to the frame. |

The top 65 mm is the board as it was before 2026-11-29. Left to right:
bulk capacitors; three half-bridges, one per column, each with its
motor pad at the top; the gate driver; the trip gates; the sensing
parts and converters; the trip comparators; one isolator astride a 3 mm
gap with no copper in it on any layer; the CAN side. Under it, left to
right: the battery entry in a column at the left edge (pads at the
bottom, then fuse, shunt and switch going up); the brake resistor's
switch; the regulators; the FPGA; the sensors' chips and connectors
along the bottom; the USB bridge and socket on the bottom edge.

Six mounting holes: four near the corners and two beside the power
stage. No copper on any layer comes within 3.6 mm of a hole's centre.

Copper at battery voltage keeps 0.6 mm from every logic signal
(../decisions.md, 16a). KiCad's rule check knows the rule from
`kicad/channel.kicad_dru`, which `layout.py` writes.

In each half-bridge column the current runs straight up: supply band
along the bottom, high-side MOSFET, the motor's node, low-side MOSFET,
then the shunt in the motor wire and the motor pad at the top edge. The
low-side MOSFET's source goes down to the ground layer through 20 vias
just under the shunt. Both MOSFETs lie leads-up, so that each gate pin
faces the gate driver on the right.

**How the routing is done.** The fine-pitch chips first get every pin
led straight out and spread apart, by geometry. Then every pad on a
ground or supply net gets a via down to its plane. Then the negotiating
router ([tools/router](../../tools/router/README.md)) joins the signals
in three passes: the nets at battery voltage, then the nets every
hardware stop runs on, then the rest. Whatever it cannot connect is
listed, not hidden.

## Writing the flash through USB

**What to take away:** one USB-C cable is enough to power the board's
logic and load a design, and while it is plugged in the motor cannot run.

The socket is on the bottom edge, on the battery side of the board. Its
ground is the battery's negative.

1. **Unplug the battery first if you can.** With both connected, the
   battery's negative is joined to the computer's ground through the
   cable. The lock-out below holds the motor off, but a fault in the
   battery's wiring could still send current through the cable.
2. Plug in the cable. Since 2026-11-29 the cable's 5 V feeds the board's 5 V rail, and from it the 3.3, 1.1 and
   2.5 V rails: the FPGA, its flash, the converters and the sensors all run. The gate driver and the 12 V rail are fed
   from the battery only and stay off.
3. Write the flash with openFPGALoader (in Ubuntu's package `openfpgaloader`), through the FPGA's JTAG port:
   `openFPGALoader -c ft232 -f design.bit` writes the flash; without `-f` the design is loaded into the FPGA only
   until the power goes. (Its documentation, doc/vendors/lattice.rst at v0.13.1, lines 76 to 104.) Until 2026-11-29 the
   FPGA was an iCE40 and IceStorm's `iceprog` wrote the flash directly.

**The lock-out.** While the cable brings 5 V, the gate driver's ENABLE
pin is held low by a logic gate, whatever the FPGA asks
(`failsafe.py`, case 6).

**Which supply feeds the rail.** A TPS2116 passes on the cable's 5 V when it is there, and the 5 V regulator's
otherwise. It lets no current flow back into the one not in use.

Not covered: none of this has been tried, because no board exists. `fpga/board/` builds and times the design for the
ECP5 on the board's balls, but does not yet write the `.bit` file. The checks behind this section are `usbpower.py`,
`blocks.py`, `failsafe.py` and section 6 of `check.py`; what they do not cover is at the end of each.

## Heat

The owner's decisions: 30 A all day, 60 A for a few seconds, heat out
through the robot's frame. [thermal.py](thermal.py) is the hand
calculation, and `check.py` runs it.

**How much.** The whole channel makes about 11 W at 30 A and about 34 W
at 60 A. Most of it is the MOSFETs' on-resistance, which rises with
temperature: 2.7 mΩ at most when cool, about 1.65 times that at 125 °C
(Infineon IPB027N10N5, data sheet Rev. 2.4 pages 4 and 8; since
2026-11-30, decisions.md 34).

**The path.** Each MOSFET's heat leaves through its tab, down 90
copper-plated holes to a copper island on the back, through a soft
insulating pad, into the frame. The islands are not at ground voltage
(they are the battery supply or a motor wire), which is why the pad must
insulate.

| Link | °C per watt | Rests on |
|---|---|---|
| Inside the MOSFET to its tab | 0.6 | Datasheet, maximum (0.4 for TI's part until 2026-11-30) |
| The 90 holes through the board | 2.1 | Hand calculation; 25 µm plating is assumed |
| The insulating pad, high side | 1.0 | Assumed pad: 0.5 mm thick, 3 W/m·K, over 12 × 13.5 mm |
| Total, high side | 3.7 | |

**The result,** with the frame at 50 °C:

| Case | Heat per MOSFET | Inside temperature |
|---|---|---|
| 30 A, motor turning | 1.7 W | 57 °C |
| 30 A, motor held still, one MOSFET takes it all | 4.0 W | 65 °C |
| 60 A, motor turning | 5.5 W | 71 °C |
| 60 A, held still, shared by a pair | 8.0 W | 80 °C |
| 60 A, held still, one MOSFET takes it all | 16.0 W | 110 °C, against our 125 °C limit (102 °C with TI's part until 2026-11-30) |

What that says:

- **60 A may last as long as the frame stays at 50 °C.** None of the
  cases reaches 125 °C, even if it lasted for ever. Until the D2PAKs it
  was about 1.3 seconds turning and a third of a second or less held
  still ([lesson 06](../../sim/06_heat_path/README.md) has both).
- **The frame's temperature, the via plating and the insulating pad are
  what could undo that.** Lesson 06's sensitivity table: a frame at
  100 °C, half the assumed plating, or a pad twice as thick or half as
  conductive, pushes the one-MOSFET case past 125 °C (the pad by 1 °C). The
  controller should still watch the board's temperature sensor.
- **The holes are still the largest link** in the path, which is why
  decisions.md entry 28 (filled holes) matters.

**The gate driver's own heat.** The D2PAK's gates take about 2.5 times
the charge of the old 5 × 6 mm part's, and the gate driver draws it from
the battery supply. By TI's own method its silicon reaches about 114 °C
at 20 kHz with 60 °C round it (117 °C with TI's D2PAK until 2026-11-30),
under its 130 °C warning point ([gatedrive.py](gatedrive.py), run by
`check.py`).

**The battery entry's two MOSFETs.** The battery switch and the
reverse-battery MOSFET carry the whole battery current.
[switchheat.py](switchheat.py) works out their heat the same way, with the
vias and back copper `check.py` measures under them. Since 2026-11-30
each has 90 filled vias under its tab. They reach 88 °C and 109 °C at
60 A; without the vias it would have been about 200 °C at 30 A.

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
- **Footprints.** Most are the project's own, written by
  `footprints.py` into `channel.pretty/` from the makers' drawings
  ([landpatterns.md](landpatterns.md)); `check.py` section 6 measures
  them on the board. The connectors, the small passives, the mounting
  holes and the test points are KiCad's.
- **The regulators.** Their values are checked as sums in `blocks.py`.
  None is simulated. (Lesson 07 studies the gate driver's own
  regulator, which is switched off since 2026-11-29.)
- **Passive parts and connectors.** [bom.md](../bom.md) proposes part
  numbers for most. Stock was not read for any, and the wire pads are
  not shown good for 60 A.
- **Firmware.** A trial exists in [../../fpga](../../fpga/README.md); since 2026-11-28 `fpga/board/` holds it on this board's pins. What it must do for this board to be safe
  is collected in [firmware-notes.md](firmware-notes.md) (section 2 of which describes the old header).
- **Settings the driver needs.** Its power-on settings are wrong for
  these MOSFETs; see lesson 08.
- **The schematic's readability.**
- **The copper's thickness.** Assumed: 35 µm outside, 17.5 µm inside.
  No fabricator's stack-up has been chosen ([../questions.md](../questions.md), 28 c).
- **The FPGA's supply capacitors** stand about 20 mm from its balls,
  because nothing may go on the back. That is too far to work as
  intended (STATUS.md; questions.md, 28 b).
