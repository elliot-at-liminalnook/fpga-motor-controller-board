# Light load can stress the switch during braking

**A 60 V branch disturbance can produce the highest modeled voltage near 1 A.** At +1 A and 0 °C, both simulators predict 100.65 V across an EPC2361 with 3.3 Ω gate resistance and 1.6 nH loop inductance. At +60 A the first estimate is 93.93 V. These tests hold current steady during a switching event. They do not establish a safe operating voltage for the robot.

## How serious is a 0.65 V excursion?

The +1 A result spends 0.44 ns above 100 V. If it repeated at 60 kHz the fraction above that level would be 0.0026%. The [manufacturer's first page](https://epc-co.com/epc/Portals/0/epc/documents/datasheets/EPC2361_datasheet.pdf#page=1) specifies 100 V continuous and a distinct 120 V repetitive transient maximum for duty up to 1%. The computed excursion alone falls within those numerical limits under that interpretation of duty. It still warrants investigation. The [waveform model](TRANSISTOR.md) missed published spikes by more than 0.65 V. Unknown layout and protection delays could change the waveform further. Check actual device-pin waveforms and confirm how the repetitive transient definition applies before taking credit.

The [first survey](GATE-RANGE.md) used −60, −30, 0, +30 and +60 A. Its longest loop combined fast drive and a 125 °C transistor model. Switching slowed at high temperature. The follow-up adds 0 °C under the same assumed drive strength, capacitance and geometry. The gate driver and board need not see the same temperature in a robot. This deliberately separates an adverse combination from a normal job. It does not cover every combination of component and temperature limits.

## Gate drive and current return paths change the result

The [input definitions](../../revc/edge_map.py) describe the following 516 pairs. Every pair includes one rising and one falling phase voltage at the same signed winding current.

- Five 48 V profiles scan 57 levels from −80 to +80 A. The points outside ±60 A allow ripple in the control tests. The first four use a driver matched to the data sheet's loaded times with 5 V lower and 4.6 V upper bias. The fifth combines a weaker driver and a low floating supply. It tests sensitivity to the [recharge problem](REFRESH.md).
- Seven profiles scan 33 levels from −60 to +60 A. The 0 °C test uses a fast turn-on, weaker turn-off, 5.25 V bias, 10 pF driver output load, −1% resistance and 3.4 ns less gap. The largest original loop has 1.6 nH total with 0.15 nH of shared source path per switch, 2 nH additional gate inductance and a 12 Ω high-frequency loss path. The shorter comparison changes several of these together. The [electrical model](GATES.md) identifies the remaining assumptions.

## Preserve the boundary cases and the warnings

A disagreement of a few millivolts matters to a strict 100 V comparison. At −5 A and 60 V, both simulators give 100.002 V at 25 ps maximum step and 99.998 V at 12.5 ps. Keep this point separate from clear crossings at −4 A and +1 A. A [time-step investigation](TIMESTEP.md) also found two artificial slope alarms at 50 ps. It keeps the original traces and the negative driver pin warning.

The [first sweep](../../revc/evidence/edge-map.csv) retained every solver warning. The [numerical check](../../revc/edge_check.py) selected 65 points covering controls, errors, largest stresses, step anomalies and results near a limit. Each selected point requested four additional runs, at 25 and 12.5 ps in ngspice and Xyce. Twenty-five picoseconds is 0.025 ns. The comparison tests time resolution within each solver and differences between solvers. Both use the same device equations and assumed wiring.

The [second starting-point calculation](../../revc/edge_dc.py) independently balances both transistor channels, driver output currents, gate leakage, device resistance and feed current. It uses the same nonlinear transistor characteristics. A pilot supplying this estimate as a solver guess made several runs less stable. We instead check the steady solution against that independent calculation and retry with the original starting guesses and an alternative search. The [solver notes](datasheet-log.md#a-solver-warning-triggers-a-separate-check-of-the-initial-voltage) describe the different search procedure. Preserve each numerical failure and require a complete comparison on the retry. The [decision code](../../revc/edge_settle.py) blocks unresolved points from use in the motor and thermal calculations.

## What the motor model takes from each edge

The [reader](../../revc/edge_map.py) integrates the simulated motor terminal voltage from the steady starting state through the entire transition and ringing tail. It finds the time of an instantaneous step that would deliver the same voltage integral between the same two states. Delay is measured from the command to open the outgoing switch. Positive current flows into the motor. For each switching pair, subtract the rising delay from the falling delay. Multiplying by the phase voltage swing gives the difference in volt-nanoseconds. At 48 V and 60 kHz a 1 ns mismatch changes the average phase voltage by 2.88 mV. A common change on all three phases cancels at an isolated motor neutral.

This representation keeps the time integral that changes winding current. It drops the detailed edge shape. It assumes current stays constant through each short transition. It cannot establish input interference, timing of a short, noise at the sample instant, capacitive current through a cable or radiation. Those questions need the raw waveform and a physical signal path.

## All thermal points have usable solutions

The [case review](../../revc/evidence/edge-recovery.csv) retained 451 original results. Of the 65 selected cases, 39 agreed immediately. The two slope investigations resolved the artificial spikes. Twenty cases had a warning during the additional comparison and three stopped in the initial fraction of a picosecond. All 43 [replacement runs](../../revc/evidence/edge-retry.csv) completed cleanly. The largest difference between the original terminal readings and the [independent steady-state calculation](../../revc/evidence/edge-coupled.csv) was 0.62 µV. Every one of the 285 thermal points has an accepted solution. See the [heat comparison](HEAT-MAP.md).

The remaining case is the −5 A boundary. At [6.25 and 3.125 ps](../../revc/evidence/edge-boundary.csv), all four reruns are below 100 V. The two finest values agree at [99.9973 V](../../revc/evidence/edge-fence.csv). The difference from 100 V is much smaller than physical model error. We keep the original mixed classification in the review and count this point as borderline.

| Condition at 0 °C | Resolved / tested | Highest transistor voltage | Lowest driver output | Driver output violations | Events above 100 V |
|---|---:|---:|---:|---:|---:|
| 50.4 V, 2.2 Ω | 33 / 33 | 97.35 V | −0.761 V | 33 | 0 |
| 50.4 V, 3.3 Ω | 33 / 33 | 89.49 V | −0.427 V | 0 | 0 |
| 50.4 V, 3.3 Ω, shorter loop | 33 / 33 | 81.71 V | −0.247 V | 0 | 0 |
| 60 V disturbance, 3.3 Ω | 32 / 33 | 100.67 V | −0.450 V | 0 | 10 |
| 60 V disturbance, 4.7 Ω | 33 / 33 | 92.22 V | −0.258 V | 0 | 0 |

The [full results](../../revc/evidence/edge-outcomes.csv) include the eight-clock alternative and the low-resistance feed. The resolved count measures numerical coverage. A resolved result can violate a component limit. All 33 cold 2.2 Ω events demonstrate the difference.

## Reproduce the evidence in order

1. Run `python3 -B -m revc.edge_map --local` then `python3 -B -m revc.edge_probe --local` for the raw sweep and slope challenge.
2. Run `python3 -B -m revc.edge_check --local` for the [257 completed refinements](../../revc/evidence/edge-refined.csv) and [three failed executions](../../revc/evidence/edge-check.json). Their [original comparison](../../revc/evidence/edge-compare.csv) is retained.
3. Run `python3 -B -m revc.edge_start --local` for [16 diagnostic prefixes](../../revc/evidence/edge-start.csv). These short runs reproduce the startup differences. The [full retries](../../revc/evidence/edge-settle.json) use the original guesses. They select the SPICE3 alternative when the initial sweep also warned. Run `python3 -B -m revc.edge_settle --local` then `python3 -B -m revc.edge_final`.
4. Run `python3 -B -m revc.edge_boundary --local` to confirm the remaining threshold case. The [input manifest](../../revc/evidence/edge-map.json) pins source files, tools and conditions.

The time-resolution tolerances are 0.25 V for transistor and upper supply peaks, 0.01 V for gate and driver extremes, 0.15 A for simultaneous current, 0.04 µJ for pair energy, 0.08 ns per equivalent edge, 0.35 mV at 60 kHz for average voltage shift and 0.5 V/ns over 500 ps. They separate numerical sensitivity from changes of several volts or nanoseconds when comparing the design options. A changed component-limit flag requires its own review even when the numbers are within tolerance.
