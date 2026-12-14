# Revision C compares ways to drive the same robot

**This is a local simulation and architecture study.** Use the [study plan](../REV-C-PLAN.md), [requirements](../REQUIREMENTS.md) and [test contract](../docs/rev-c/TRIALS.md). The [held dual controller](../board/rev-b/HANDOVER.md) supplies one test article. No new PCB, purchase or hardware operation is authorized. All power limits remain open.

## Evidence rules

- The held board, its design records and the existing FPGA source are read-only inputs. The reference map in `reference/held-locations.cst.txt` is a byte copy of the proposed pin list from the engineering workspace. Its hash is in the sealed manufacturer's mapping audit. That list assigns locations only. Clock and timing closure require separate evidence.
- Store Revision C source, tests, fixed inputs and small reproducible results here. Use `out/` for scratch files. Run heavy programs one at a time. Never load a design onto hardware.
- Distinguish an executed block, an analog or mechanical model, an idealized interface, a public specification and a physical measurement. A simulator that reproduces a failure should retain the failure in its engineering results even if the regression itself passes.
- The integrated simulation is under development. The [roadmap](../ROADMAP.md#test-the-actual-fpga-and-board-as-one-machine) defines the final demonstration. A control algorithm run with ideal measurements cannot qualify the interface.
