# Revision B remains on engineering hold

**Finish the review of PCB `e631886711e3` by December 14 at 19:48 UTC.** Use the [component guide](qualification/REPORT.md), [manufacturing checks](manufacturing/README.md) and [owner's scope](../../REV-B-PLAN.md). The owner closed the design exploration on December 14 at 13:25 UTC. Complete existing studies and correct errors that affect the checkpoint. Keep earlier revisions and [dated notes](WORKLOG.md) for comparison only.

## What must agree before the checkpoint

1. Freeze the editable design. Preserve the KiCad sources, 145 complete order codes, 1,130 fitted parts, one omitted resistor and 46 non-orderable positions. Match every reference to its circuit and its location.
2. Reserve **15:48–19:48 UTC** for stabilization, retests, final exports, independent readback and documentation. Repeat all [13 secondary checks](independent/README.md). Keep solver failures, disagreements and unsupported cases in the evidence.
3. Run the [serial package workflow](qualification/REPORT.md#recheck-a-specific-zip). Keep the exact manufacturing ZIP inside the outer checkpoint with its corresponding independent result and searchable component audit. Check both archives against the live evidence before reporting their paths and hashes. The previous `bffa57f7` exports are rehearsals.

## What could prevent this board from working

| Risk to the robot | Evidence to retain |
|---|---|
| A supply fault reaches the logic even when motor commands stop | [U902 short](qualification/CUTOFF.md), [sensor supplies](qualification/SUPPLIES.md), [reset margin](qualification/STARTUP.md) |
| An overload escapes detection or a healthy joint trips early | [Coupled fault detector](fields/DETECTOR.md), [independent circuit simulation](independent/XYCE.md), [shunt contacts](qualification/SHUNTS.md), [calibration](qualification/TRIM.md) |
| Switching damages a transistor or heats a local part | [Missing gate capacitor](qualification/SWITCHING.md), [brake capacitor bank](qualification/BANK.md), [frame and heatsink](fields/COOLING.md) |
| A small signal is corrupted or feedback stops changing | [Temperature input](fields/TEMP-NOISE.md), [encoder faults](qualification/ENCODERS.md), [motor delay](independent/MOTOR.md) |
| A module cannot seat or a placement misses solder | [Mating sockets](qualification/SOCKETS.md), [socket current](qualification/SOCKET-POWER.md), [lead sizes](qualification/LEADS.md), [potential bridges](qualification/NEIGHBORS.md), [shield cleaning](qualification/SHIELD.md), [changes by lot](qualification/CHANGES.md) |
| Power loss removes load support | [Power and support assumptions](../../revb/RECOVERY.md). Logic tests cannot establish mechanical capture. |

Keep the [logic and coupon studies](../../revb/RESULT.md) separate from the [routed board](README.md). The studies do not establish timing on the selected module or operation of an integrated machine. Keep the fuse, braking, insulation, mechanical support, thermal and assembly holds. Leave Revision A untouched. No purchases, distribution, fabrication, programming or powered work.

## Revision C follows the checkpoint

Continue [the 24-hour architecture comparison](../../REV-C-PLAN.md) in the same main thread. Use the [integrated motor simulation](../../ROADMAP.md#test-the-actual-fpga-and-board-as-one-machine) as shared evidence for the alternatives. No C layout has been chosen. The December 14 runtime refresh covers work through December 15 at 13:48:09 UTC, about 18 hours of C if B closes at its deadline. Check the actual limit at handoff.
