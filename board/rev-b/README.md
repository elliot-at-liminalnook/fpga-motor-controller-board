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


### Switching copper · December 13

```sh
python3 -B tests_routing.py
python3 -B leg_routes.py
PYTHONHASHSEED=0 python3 -B leg_routes.py --search
python3 -B layout.py --stage legs --fill
```

[Power copper](copper.py) is explicit. Each half bridge has direct front copper from the local link to both switches, multiple copper layers at the power terminals and thermal via arrays beside the drain pads. The gate return leaves the opposite end of source land 2. The current sense traces go to the shunt's inner fingers. The switching and thermal results from older revisions do not apply.

The [leg test](leg_routes.py) uses twelve disposable terminals beyond the edge of the 76 mm cell. The isolated fixture is in `out/leg`. KiCad checks connectivity after filling all zones. The real board has no terminal pads there. Use [the selected paths](routes/leg.json) for replay. Optional search writes `out/leg-candidate.json`, leaves the twelve signal ends for the next stage and never replaces the chosen wires. It uses the repository's CPU router with its [layer inventory and via constraints](paths.py) set for this board. The first-party compiled engine was byte-compared against a fresh build of `tools/router/astar.c` with GCC.

| Phase signal trial | New paths in mm | New vias | Upper command in mm | Upper inhibit in mm |
|---|---:|---:|---:|---:|
| Shortest of three | 879.3 | 31 | 91.5 | 81.6 |
| Wider barrier reservation | 947.7 | 40 | 90.5 | 124.3 |
| Selected | 886.3 | 34 | 91.2 | 85.6 |

These are centerline sums for the searched connections only. The shortest trial took an inhibit close to the floating supply. The longest crossed the sensor area. The selected one takes both paths around the eastern side of the converter, above a ground reference. This costs three vias and 7 mm per leg compared with the shortest trial. Propagation and coupling still need verification. UCC14141-Q1 layout guidance on pages 40–44 favors heavier outer copper, small bypass packages, extensive thermal stitching and a full isolation gap. Here the 0603 bypass capacitors connect directly to their pins, feedback senses the driver capacitor separately, and the 35 µm stack and via counts are provisional. The floating domains provide functional separation only.

The [spacing rules](spacing.py) use 0.60 mm between traction and low-voltage circuits and 3.0 mm from the CAN cable side to other connected nets. Check the rule expressions against the [KiCad 10 PCB manual](https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html). The two DDA regulator exposed pads have 0.45 mm to adjacent high-potential pads inside the package. The PW current sensor has a 0.65 mm pin pitch, with its negative input beside ground. Only these specified pad relationships use the local footprint limits. Both retain the global 0.15 mm manufacturing minimum. [Tests](tests_pcb.py) move a regulator land and insert unrelated traces to prove the checks are active. These are engineering selections, with no claim of certified isolation.

KiCad can merge touching loose tracks when saving. A trial sampling clock crossing a supply via was able to change the apparent net of the via before the ordinary check. The generator now compares every saved trace and via by identifier against the assigned net, including after the final fill. The [regression set](tests_routing.py) includes both this fault and a pair of loose traces.


## Low battery operation changed two resistor values

Both converters now use a 316 kΩ resistor to feed a small signal back to the regulator. The signal tells the chip when to start the next pulse. Too little can cause irregular switching. [TI’s sizing equations](datasheet-log.md#primary-power-feedback) call for at least 12 mV at the lowest input. For the main converter at 24 V, multiplying the 8.61 V step by 2.167 µs and dividing by 536 kΩ × 3.3 nF gives only 10.55 mV.

| Regulator | First value | Lowest modeled feedback before | Lowest after | Highest modeled output after |
| --- | ---: | ---: | ---: | ---: |
| Drive and logic | 536 kΩ | 8.01 mV | 13.59 mV | 15.94 V |
| Automatic braking | 453 kΩ | 10.21 mV | 14.64 mV | 12.49 V |

Run `python3 -B buck.py` here. [The filter calculation](buck.py) solves for the repeatable voltage across both capacitors. It tests 24, 36, 48 and 50.4 V plus a separate 60.3 V stress point. The table excludes stress. The model varies pulse time and 3.3 nF capacitance by ±10%, 56 pF by ±5%, resistance by ±1% and output bias by ±2%. These are study assumptions. The script rejects discrepancies above 5.5% from the hand estimate. The largest was 4.91%.

The extra signal raises the predicted average output slightly. The model assumes a continuous inductor current, a fixed output during each cycle and ideal switching. Check startup, light loads, capacitance under bias, noise on the board and full load before claiming stable operation.

## The two drives and the power bay share the same board

The [power bay](power_copper.py) routes 211 parts. Four soldered leads feed one current sensor. The gate-drive supply and the independent braking supply draw directly from the local link. Two brake switches still need their external loads. Hardware comparators check supply voltage, signed branch current and six temperature sensors. A correct connection alone cannot establish their limits or response time.

```sh
python3 -B tests_bay.py
python3 -B supply_trial.py 5
python3 -B layout.py --stage power --fill
python3 -B solder.py board
```

The [standalone check](supply_trial.py) terminates the three status lines that go to the shared controls. KiCad reports no open connection or design-rule violation in that fixture. The integrated power stage leaves these three and 72 motor signals for the controller. The [hole check](solder.py) also checks vias on the same net as the pad. It requires a nominal 0.15 mm from each via hole to an exposed surface-mount land, including a 0.025 mm opening allowance. Confirm actual registration with the board process.

