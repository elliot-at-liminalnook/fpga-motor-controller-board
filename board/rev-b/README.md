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

