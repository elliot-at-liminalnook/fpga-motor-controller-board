# Revision B · dual H physical design

**Engineering hold.** The December 13 owner request prioritizes a complete dual-motor PCB and a local manufacturing review package. The high-power variant is first because it exercises all six switching legs, high-current conductors, independent trips, support interfaces and cooling. Reference input is [c7ab9fd](../../revb/RESULT.md). The earlier single-leg drawing in the ignored coupon directory is a different design study.

Use the [plan](../../REV-B-PLAN.md#physical-board-run), [requirements](../../REQUIREMENTS.md), [audit](../../docs/rev-b/AUDIT.md) and [release gates](../../VERIFICATION.md). Measured current, temperature, stopping and isolation claims require real evidence. Do not submit files to any supplier, order, fabricate, program or energize.

## Scope and boundaries

- Two sensored three-phase permanent-magnet motors on one 12-series battery branch. Use the 24 to 50.4 V input study, 30 A continuous objective and 60 A burst objective per motor as design inputs. No current, duty, voltage or cooling rating is granted.
- The system needs battery-level protection, coordinated precharge, charge control and isolation. Independent mechanical support must carry any load that cannot coast on loss of motor power. Neither the copper nor the control logic can guarantee an unpowered hold.
- Keep B sources, KiCad files and results separate from A. Use read-only component references and tools with independent checks. The new [datasheet register](datasheet-log.md) is an extension of the frozen [A register](../datasheet-log.md).
- Use reproducible offline generation and independent readback. Keep documented limitations in every review archive. A fabrication export describes geometry only.

## Circuit generation

Run these commands in `board/rev-b` with the system KiCad 10 CLI and Python module. Rebuilding does not fetch any software.

```sh
python3 -B tests_circuit.py
python3 -B schematic.py --leg
python3 -B schematic.py --partial
```

The two partial targets write only to `out/partial`. Each exports the KiCad netlist and compares every connected signal, value and footprint to [the source model](design.py). Both print **all** electrical rule check findings, including pins waiting for the rest of the system. They cannot qualify the final design. The final generator uses a separate path and fails on any ERC finding. The master schematic is the index and its sub-sheets are part of the design.

- [Switching sections](bridge.py) share geometry and have separate analog returns. A nominal 200 V device exchanges higher channel losses for greater voltage margin than the earlier 150 V study. Device models, gate bias and wiring have changed. No earlier voltage result transfers directly.
- [Power](supply.py) supplies the control chain and the automatic brake on two converters. [Link protection](link.py) includes a signed branch sensor, voltage and temperature windows, a resistor bleed and two external resistor switches. A shared return, supply and battery remain common failures.
- [Wired permissions](safety.py) test the stop contacts and sample a manual button before permitting a new host-independent arm edge. Chain A masks commands, chain B inhibits both inputs. [Component pins](gates.py) and [mounting lands](lands.py) are traceable to the [source register](datasheet-log.md). A dry contact is an isolated switch with no external drive voltage. Actuator support and its proof are external.

- [Feedback](feedback.py) includes two differential motor and two joint sensor inputs, six simultaneous phase data streams and two auxiliary converters. The external load sensors and calibration matter. Motor current alone cannot measure joint torque.
- [Network](network.py) adds one 100BASE-TX interface and isolated CAN with an external regulated cable supply. [FPGA connections](module.py) use all 64 unrestricted contacts and a five-device scan chain for status. The baseboard has two connectors. The separately installed Tang Primer 25K module must be counted once in addition to the two sockets.

### Full schematic

Run `python3 -B board/dual/compare_module.py` at repository root for the original pin source and socket dimensions. Then in this directory run

```sh
python3 -B schematic.py
python3 -B permission.py
```

`schematic.py --read-only` checks the retained files. Full output goes to `out/electrical/`. The 73-page circuit includes the index and power declarations. The checks compare every net, value and footprint with an independently parsed KiCad export. `module-locations.cst` constrains locations only. It does not finish the FPGA design or prove board timing.

The first implementation left one restart latch active when its peer lost its watchdog or supervisor and the peer's mask was stuck permissive. Reapplying the lost signal could restart the bridge. Both paths now monitor both inputs through separate packages. The [pin-level logic test](permission.py) reintroduces four cases of that failure on a test copy, and compares 108 sequences with the intended response. This tests digital states and edge order. It does not qualify real delays, partial supply, actuator motion or the response of the external monitor.

## Board

Open [RevB-H](kicad/RevB-H.kicad_pro) in KiCad 10. The [PCB](kicad/RevB-H.kicad_pcb) and [schematic](kicad/RevB-H.kicad_sch) share the same hierarchy. The [layout generator](layout.py) uses the actual checked netlist. Rebuild the electrical files first. The retained version is a design checkpoint.

```sh
python3 -B tests_pcb.py
python3 -B layout.py --leg
python3 -B layout.py
```

The trial runs use `out/leg` or `out/board`. The initial placement stage deliberately has open electrical connections. It tests footprints, collisions, drill availability and shape. KiCad limits the number of reported open items on an unfinished board. Use the final connectivity and parity reports for the completed routing. Do not infer completion from an empty list of clearance violations.

### Placement checkpoint · December 13

- Both axes use [one power section](place_leg.py) six times. Opposing drain tabs and source rows bring the four local link ceramics against the current loop. The inline shunt faces the motor lead. The driver sides face their respective power switch. This arrangement puts long logic runs on the outside of the switching circuits. The twelve 33 Ω command resistors are provisional line damping.
- The [left bay](place_supply.py) holds paired branch inputs and return, signed current sense, separate control and clamp supplies and two automatic switches for **external** resistor banks. [Two logic paths](place_control.py) share feedback, support contacts and an FPGA. [Sensor interfaces and communication](place_ports.py) use the right end of the center strip. The service lead shares traction ground. Cable exit and access still require system review.
- The outline is 294 × 242 mm, approximately 711 cm². All mounted electrical parts are on the front, leaving the rear for insulated thermal contact. Six copper layers, 35 µm nominal each. The 1.6 mm study stack uses 0.10, 0.40, 0.39, 0.40 and 0.10 mm FR-4 intervals between layers. These are design inputs. Confirm a production stack, tolerances and impedance before release. The extra layers cost more and allow ground under surface signals while carrying DC power separately. There are 16 chassis clearance holes and four module registration holes.
- At placement the 73 schematic pages describe 1,091 parts, 3,901 symbol pins and 642 named nets. All pin assignments agree with the exported KiCad model. Electrical and schematic parity checks are clean. There are no placement violations. The [defect fixtures](tests_pcb.py) exercise the initial gate-driver bypass short, voltage reference short, timing-part collisions, Ethernet shield and edge conflict and missing mechanical library.

