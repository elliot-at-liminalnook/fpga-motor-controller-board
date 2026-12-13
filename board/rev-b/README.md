# Revision B · dual H physical design

**Engineering hold.** The December 13 owner request prioritizes a complete dual-motor PCB and a local manufacturing review package. The high-power variant is first because it exercises all six switching legs, high-current conductors, independent trips, support interfaces and cooling. Reference input is [c7ab9fd](../../revb/RESULT.md). The earlier single-leg drawing in the ignored coupon directory is a different design study.

Use the [plan](../../REV-B-PLAN.md#physical-board-run), [requirements](../../REQUIREMENTS.md), [audit](../../docs/rev-b/AUDIT.md) and [release gates](../../VERIFICATION.md). Measured current, temperature, stopping and isolation claims require real evidence. Do not submit files to any supplier, order, fabricate, program or energize.

## Scope and boundaries

- Two sensored three-phase permanent-magnet motors on one 12-series battery branch. Use the 24 to 50.4 V input study, 30 A continuous objective and 60 A burst objective per motor as design inputs. No current, duty, voltage or cooling rating is granted.
- The system needs battery-level protection, coordinated precharge, charge control and isolation. Independent mechanical support must carry any load that cannot coast on loss of motor power. Neither the copper nor the control logic can guarantee an unpowered hold.
- Keep B sources, KiCad files and results separate from A. Use read-only component references and tools with independent checks. The new [datasheet register](datasheet-log.md) is an extension of the frozen [A register](../datasheet-log.md).
- Use reproducible offline generation and independent readback. Keep documented limitations in every review archive. A fabrication export describes geometry only.
