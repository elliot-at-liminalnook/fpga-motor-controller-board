# A stopped clock can leave a transistor on long enough to overdrive the motor

**Monitor a fast signal from the real control clock and keep independent current shutdown.** A low-rate heartbeat can miss a damaging current rise. A fast clock check can miss a frozen output writer. Neither substitutes for directly limiting the phase current or checking what the switches actually do.

The [stop sweep](../../revc/stall.py) uses the current-control logic from the held design and the Revision C simulation harness. It captures every one of the 1,800 possible 36 MHz clock ticks in a 50 µs switching period for four jobs. At each freeze the [electrical simulation](../../revc/tools/stall.cpp) continues with the actual last gate commands. The independent stop logic, winding currents and gate turn-off still evolve. Both motor speeds stay at 12 rad/s at the joint through the 8 to 1 gearbox. The supply voltage is fixed in these trials.

## One microsecond makes a material difference

The [sweep over every tick](../../revc/evidence/stall-phase.csv) compares the existing 147 µs heartbeat model with a candidate additional veto one microsecond after the clock stops. Keep the same individual phase thresholds, modeled driver delays and external stop logic in both. Each row represents 1,800 starting instants for each protection option. The maxima include both motors.

| Trial | Phase command | Existing peak | Above 72 A with existing response | Peak with additional veto |
|---|---:|---:|---:|---:|
| 33.6 V, 16 µH, nominal cutoff | −25 A | 64.47 A | 0 | 26.11 A |
| 33.6 V, 16 µH, late cutoff | 0 A | 72.54 A | 46 | 5.91 A |
| 50.4 V, 8.8 µH, late cutoff | +30 A | 74.38 A | 430 | 38.01 A |
| 50.4 V, 8.8 µH, late cutoff | −30 A | 71.57 A | 0 | 33.01 A |

The phase current can rise from a zero request because a nonzero voltage is still present during part of each switching cycle. A frozen clock can extend that voltage indefinitely. The late case combines the upper analog threshold estimates with 650 ns of response. Nominal uses 320 ns. Winding inductance of 8.8 µH represents a 45% reduction during saturation. None of these parameters is a measured limit. The 72 A marker is an engineering stress comparison. This implementation limits normal requests to 30 A, so the results cannot be extended to initial 60 A operation.

In the most severe positive case the measured simulation peak followed a freeze only 82 ticks into the period. The initial phase current was 21.46 A. The current detector signaled after about 18.8 µs. The last switch turned off by about 19.1 µs. The current detector acted before the heartbeat watchdog. A separate 20 µs timer would still be too slow in this case.

## A running clock can hide a frozen output

The [additional trials](../../revc/evidence/stall.csv) use 1 µs spacing plus samples near actual command transitions. The 12 main jobs have 997 sampled instants for each comparison. Include a stopped clock, a writer that stops changing the gate commands but keeps sending heartbeats, and faults that hide the current detector output. The [worst records](../../revc/evidence/stall-worst.csv) preserve the initial gate and switch patterns.

- With the writer frozen and heartbeat still present, 625 of 997 points retained permission through the observation. The checks span 180 µs and terminate early after shutdown and current decay, or at a 125 A numerical cutoff for an already failed case.
- Adding a 60 µs upper bound on a frozen writer removed permission in all 997 points. It still allowed 74 starts to exceed 72 A. The current detector must catch the dangerous start of a pulse. An ordinary output timeout mainly catches extended unintended torque.
- In negative tests the hidden current detector let some phase currents reach the 125 A stop before the slow heartbeat reacted. The simulated devices have no destructive failure model. Treat those runs as failures. No one should expect real transistors to survive them.

The [active supply test](REJECTION.md) opens the feed at a single relative time. Its 51.22 A peak and the larger numbers above are different experiments. Selecting one convenient interruption time can miss the dangerous state.

## The proposed monitor detected a stopped clock in under 0.4 µs

The [new monitor logic](../../revc/rtl/pulse_guard.sv) uses an independent nominal 48 MHz clock. It watches both the 18 MHz sample clock leaving the drive and the twelve switching commands. It withdraws permission when the clock stops, either axis holds one nonzero pattern for too long or both switches of one leg are requested at once. Power and stop inputs can remove permission asynchronously. A synchronized release alone cannot start the motor. The local sequencer must provide a valid startup test and a fresh restart after the clock is present and both outputs read idle.

The [digital runs](../../revc/evidence/guard.json) include 288 combinations of starting phase and clock frequencies. The main frequency varied by ±2% and the observer by ±5%. The monitor accepted 2,074,368 samples from long valid pulses. It detected a frozen high or low clock in 337–395 ns. A frozen nonzero command pattern took 52.44–57.96 µs. The two delays address different failures.

These are separate tests. The motor sweep inserts a fixed response after 1 µs. The digital experiment runs the actual proposed observer logic. That leaves roughly 605 ns for launch uncertainty, propagation, the external veto circuit and margin before the modeled veto. The [switch model](../../revc/plant/bridge.hpp) adds its own turn-off delay. No board timing has been established. Stopping the observer itself can leave permission asserted. An independent hardware veto must remain effective. A sampling clock that still runs says little about a stalled computation. Late overlap detection cannot replace a hardware interlock.

[Formal checks](../../revc/evidence/formal-guard.json) verify sampled digital behavior. With shortened counters a proof covers arbitrary input sequences. Six reachable cases include restart after a trip and four fault causes. Five deliberately damaged copies failed their respective checks. A separate proof with real counter lengths checks bounded counts, progress while enabled and the prior sampled conditions for a new grant. See the [short](../../revc/formal/guard.sv) and [full-width](../../revc/formal/guard_width.sv) assertions. No proof establishes external circuit behavior, startup-test quality or correct sampling in the presence of metastability.

## The smallest programmable device passed the internal timing screen

The [pin wrapper](../../revc/rtl/guard_pins.sv) uses 24 signals. The monitor occupies 155 logic cells after packing. I ran the same synthesized circuit with 20 placement seeds on each device at a rounded-up 51 MHz target. The [routing results](../../revc/evidence/placement.csv) preserve each internal frequency estimate, failed seeds and separate input and output delays. Each chip uses automatic pin assignments and an external clock. Logic density alone is a poor speed predictor.

| Device | Internal maximum range | Reached 51 MHz | Indicative USD for one bare device |
|---|---:|---:|---:|
| [iCE40LP384-CM49](https://www.mouser.com/en/c/semiconductors/programmable-logic-ics/fpga-field-programmable-gate-array/?m=Lattice&series=iCE40LP) | 75.68–99.86 MHz | 20/20 | 4.05 |
| [iCE40HX1K-VQ100](https://www.digikey.com/en/products/detail/lattice-semiconductor-corporation/ICE40HX1K-VQ100/3083577) | 111.82–141.20 MHz | 20/20 | 8.09 |
| [iCE40UP5K-SG48I](https://www.digikey.com/en/products/detail/lattice-semiconductor-corporation/ICE40UP5K-SG48I/9563352) | 46.41–53.06 MHz | 4/20 | 11.11 |

Distributor listings inspected December 14, 2026. The small ball-grid package may cost more to assemble and inspect. Include the clock, rails, configuration, independent stop path, supervision of the monitor, routing, programming and test before comparing installed cost. No chip is chosen. The frequency estimates exclude final pin constraints, asynchronous input setup, reset recovery, clock drift outside the assumed range, package selection and external propagation. Those are required before granting timing credit.

## Reproduce the timing and current results separately

[The run instructions](../../revc/README.md#compare-clock-loss-and-output-stalls) cover all four checks. The [sweep inputs](../../revc/evidence/stall.json) record source hashes and job definitions. Across shared starting instants the largest change from two to four electrical steps per clock was 0.080 A in the base and positive stress cases. The threshold can move by a full sampling tick, so a smaller integration step need not reduce every peak. Use the 0.12 A numerical check only for reproducing this experiment. Do not add it to the device rating.

The [tool record](../../revc/evidence/placement.json) pins the mapped circuit, source and tool versions. [YosysHQ nextpnr 0.11.1](https://github.com/YosysHQ/nextpnr/releases/tag/nextpnr-0.11.1) by Claire Wolf, David Shah and contributors uses [Project IceStorm](https://github.com/YosysHQ/icestorm) for iCE40 support. Both are open source under the ISC license. No upstream code was changed or redistributed. The headless [Nixpkgs build](https://github.com/NixOS/nixpkgs/blob/a349d4b3ce42/pkgs/by-name/ne/nextpnr/package.nix) identifies the tagged source, source hash and device databases. The [runtime manifest](../../revc/reference/pnr.json) pins 11 objects needed for this executable. The verifier checks [the NixOS cache signing key](https://nix.dev/manual/nix/latest/command-ref/conf-file.html#conf-trusted-public-keys), Ed25519 signatures, package bytes and installed contents. The 64-bit Linux executable uses the signed Python, Boost, compiler libraries, C runtime, Unicode and compression dependencies. Only the verified paths are mounted in the offline tool namespace alongside system utilities. No global installation, setup hooks, bitstream or hardware operations.
