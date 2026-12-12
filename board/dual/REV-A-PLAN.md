# First dual board · 24-hour engineering and review plan

## December 12 checkpoint and owner amendment

Candidate R is routed. [Status](../STATUS.md) records the design hash,
checks, export counts and holds. [Trial comparisons](fields/TRIALS.md)
and [post-layout studies](fields/README.md) cover copper, switching
returns and thermal behavior. Review exports exist. No hardware rating
or fabrication approval follows from those checks.

Use the remaining engineering window first for ordinary PWM and fault
voltage stress, braking and regression failures and final FPGA timing.
Run only studies that can change a decision. Distinguish normal, peak,
fault and unsupported conditions as in [decision 44](../decisions.md#owner-44).
Preserve protections. Review [installed cost](EXTERNAL.md), then defer
substantial changes to the [Revision B backlog](../REV-B-BACKLOG.md).
Reserve 20:08–23:08 UTC for package verification and handoff. Deliver
a clearly held review snapshot even if safety gates remain open.

## Original scope

**Goal for review** — a complete routed PCB and a repeatable demonstration
of the host commanding two simulated motors through the actual FPGA design.
Use the [owner's requirements](../features.md) and the
[December 11 results](../STATUS.md#checks-2026-12-11). Times are budgets,
not predictions. Start the next task as soon as its inputs are ready.

## Hours 0–3 · Identify anything that changes the board

- Save the remaining merge work and datasheet from temporary storage.
  Follow [the tested merge order](../studies/w08-merge-order.md). Keep
  generated files and the datasheet symlink out of the merge. Reproduce
  failures with small tests before fixing them.
- Test the highest-risk connections first. Wire the actual stop input
  through the FPGA top level and reproduce the false conversion completion.
  Resolve register and input conflicts across the host, tests and FPGA.
- Build for the 25K and measure logic usage and timing. Include estimates
  for pending protections. Check actual availability and start a larger
  module comparison if the margin is poor. No late socket substitutions.
- Try a more spacious component placement early. Measure which connections
  cannot escape the FPGA sockets. Use short routing trials to inform placement.

## Hours 3–8 · Settle the schematic before the long routing run

- Test the highest speed with both motors braking, including a full or
  disconnected battery, a load driving the shaft and a failed brake switch.
  Determine the energy and heat the resistor must handle. Provide a separate
  way for the robot to hold loaded joints after power disappears.
- Verify protection from the actual battery through the fuse, wiring and
  board. Include startup, sustained load, regeneration, overload and short
  circuits. Use manufacturer clearing data and a bounded pack model.
  Record any missing input as an open limit.
- Check the 60 A winding target, simultaneous 30 A operation, blocked
  rotors, temperature response and recovery. Compare quarter-cycle switching
  with aligned switching before paying for more capacitors.
- Resolve board-changing hazard findings and critical part availability.
  Compare frame and heatsink cooling, installed cost and supply alternatives.
  Include test points. Check schematic rules, pin assignments, parts list
  and footprints against the selected electronics.

**Decision before routing.** Confirm the FPGA package, brake and battery
connections, sensor interface and mounting. If any remain unresolved,
use trial layouts to test options and keep the release blocked.

## Hours 8–16 · Route the board and finish the controls

- Keep fast power paths short. Use extra area for isolation, cooling,
  accessible connectors and signal routing. Fix the C125 isolation gap,
  driver capacitor paths, fuse copper and socket escape routes first.
  Regenerate both drawings from source and check the six encoder pull-ups
  against the parts list. The saved files agree on the obsolete value.
- Route and check incrementally. Save each improvement. If a difficult
  region stalls, change the placement or route it explicitly before
  retrying the whole board. Record router failures as regression cases.
- During routing, work on code and tests that do not need another heavy
  job. Require the startup stop test, manual restart, software-selectable
  communication responses and independent hardware shutdown. Integrate
  driver settings, temperature limits, speed limits and current reduction.
- Measure fit again with those functions enabled. Optimise duplicated
  logic before changing FPGA. Keep safety behaviour in every build.

## Hours 16–21 · Demonstrate behaviour and break it deliberately

Run the same host commands through the FPGA and both motor models. Emulate
differential encoder pairs through the receiver and counter. Test reverse
motion, noise, lost signals, offset and index errors. Verify torque, speed,
current limiting, braking, heat response and fault reporting. Repeat with
component variation, lost communication, cable removal, stale commands
and restart while turning. Record expected and measured results.

Test for loss of control power separately. A simulation of a brake command
cannot prove a physical joint holds. Keep the mechanical load test on the
bench checklist.

## Hours 21–24 · Independent checks and review package

- Regenerate from source. Require zero missing connections, zero layout
  rule errors and zero schematic differences. Run the project's extra
  placement and power checks, including deliberately planted violations.
- Run the FPGA, host and simulation checks and full `make check`. Start
  long checks earlier as capacity permits. Report pre-existing failures,
  skipped checks and remaining risks separately. Run heavy jobs one at
  a time and checkpoint between them.
- Deliver design files, a board view, test results, costed parts and
  availability, and an updated staged [bench plan](BRINGUP.md).
  If checks pass, prepare fabrication and assembly files for owner review.
  If blocked, give the exact failing case, its impact and the next fix.

No fabrication or order before the owner's review. Hardware operation,
cooling, stopping distance and mechanical holding require physical tests.

## December 12 amendment · post-layout verification

The review deadline remains **December 12, 2026 at 23:08 UTC**. No
fabrication or ordering. Preserve the control, safety, PCB, build and
release checks above. Run one heavy job at a time. Use spare capacity
for preparing models and analytical tests while routing proceeds.

| UTC on December 12 | Priority and stopping condition |
|---|---|
| 02:40–05:00 | Prepare extraction from the KiCad board and its actual filled polygons, tracks, plated holes and terminal pads. Limit optional solver evaluation and installation to 30 minutes. Prefer available, validated open-source numerical methods. |
| 05:00–08:00 | First solve DC drop, copper current density, pad crowding and individual via sharing with supply and return boundaries. Compare against layoutcheck.py. Verify analytical cases, mesh refinement and current conservation before making design decisions. |
| 08:00–11:00 | Extract effective R and L for critical switching loops with explicit returns. Feed them into ngspice, retain original baseline cases and compare ringing, overshoot and limits. |
| 11:00–14:00 | Map local losses into a spatial thermal model of both channels including neighbors, frame and dedicated cooler. Compare candidates and assess coupling to sensitive analog and communication paths if time allows. |
| 14:00 onward | Prioritize integration, routing closure, repeat checks on the final revision and package preparation. Defer optional studies whenever needed. Preserve the last three hours for independent checks and handoff. |

Time windows apply to the additional studies. Ongoing firmware and PCB
work continues throughout. Use an earlier routed trial to develop the
method. Record the revision and geometry hash of each result and repeat
on the review board. Keep trial results separate. Include quantitative
tables, heatmaps where practical, source and return assumptions, numerical
error, limits of the model, omitted cases and any new release blockers.
An unresolved electrical or thermal limit remains a release hold even if
KiCad passes.

The owner authorized additional software for this work on December 12.
Check the official upstream source, release signatures or hashes where
available, dependencies, installation risk and compatibility before
installing anything. Prefer isolated installs and skip unverified sources.

## December 12 completion record · owner review only

- Routed and exported candidate R. [Status](../STATUS.md) identifies
  the PCB digest, design checks and outstanding exceptions. The review
  set includes source, an offline board viewer, Gerbers and drills,
  parts, placements, fixture, process notes and a staged bench plan.
- Compared filled copper, via sharing, switch loops with returns,
  driver and clock coupling and both-channel thermal sensitivity.
  The [rail experiment](../../sim/02_gate_drive/MITIGATION.md#local-rail-damping-on-r)
  shows a possible change for the next layout. R remains unsafe to release.
- At 93bbe87 the implemented host and FPGA exercised both simulated
  motors. Final routing meets the modeled clock targets. The integrated
  run ended at 19:21 UTC with [nine failures](REGRESSION.md). Follow-up
  host, serial timing and brake studies completed by 19:31 UTC.
- [Braking](BRAKING.md#integrated-braking-at-93bbe87), driver stress,
  current sensing, the pack path, load support, thermal performance,
  parts and manufacturing remain open. No approval for production,
  flashing, energized tests or purchase. Use [handover](../HANDOVER.md)
  for the next work and [Revision B](../REV-B-BACKLOG.md) for cost work.

The [mounting sensitivity](../../sim/02_gate_drive/MITIGATION.md#mounting-sensitivity--32-additional-rows)
completed at 19:35 UTC. Three of 32 cases exceeded switch rating.
The on-board and alternative networks remain on hold. Preserve this
evidence with the reviewed source and manufacturing outputs.
