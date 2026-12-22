# A small FPGA can independently withdraw a vote in time

**Speed qualification.** Of the 96 hazard simulations below, [85 are within both shaft sensor screens](RATING.md). The others challenge the logic with data outside a sensor assumption.

**Keep the digital veto on trial.** The simulated monitor withdrew permission before the first reversal or excessive peak in all 96 affected histories. One motor had only a single full switching period left after allowing for the vote. A frozen sensor at rest could still look correct. A second implementation running as processor code reached the same decisions. Neither result establishes that the motor or load will stop safely.

[Actual logic](../../reve/controller/rtl/monitor.sv) · [faults by group](../../reve/evidence/logic-groups.csv) · [all 344 histories](../../reve/evidence/logic-streams.csv) · [wire timing and alternatives](WIRETIME.md) · [test contract](LOGIC-TEST.md)

## Drive a real receiver with the simulated sensors

The FPGA (field-programmable gate array) only withdraws permission. It cannot turn on a switch. A separate hardwired veto must control the driver even when neither processor nor FPGA operates. No part of this test establishes that external function.

We simulated the prepared [current loop](PREPARED.md), changing drive voltage, current sensing, shaft measurement and an [additional pair of current sensors and optical shaft track](DISAGREEMENT.md). On confirmation lot 5510, each of eight machines supplied 43 histories. Software packaged measured values, the controller's own angle and its electrical motion estimate. We drove two data pins of the clocked [Verilator](https://github.com/verilator/verilator) model for **859,976 complete observation periods**. The independent [Python comparison](../../reve/controller/activity.py) and [processor code](../../reve/controller/inspect.h) agreed with every twelve-bit alarm vector, including simultaneous indications. A clipped secondary lead also reports its numerical discrepancy on the wire.

| History | Trials | Trials with a reversal or high peak absent a veto | Late decisions | Other observations |
|---|---:|---:|---:|---|
| Ordinary operation | 88 | 0 | 0 | No false shutdown |
| Primary sensor failure | 96 | 51 | 0 | Drive itself rejected eight invalid reads |
| Shared sensor failure | 24 | 16 | 0 | 11 complete periods of margin or more |
| Other injected disturbances | 48 | 29 | 0 | Eight undetected creeping freezes |
| Secondary sensor failure | 24 | 0 | 0 | Eight failures of unused Hall signals had no effect |
| Changed machine | 64 | 0 | 0 | Three startup refusals, two shifted mounts and one aged sensor |

The other eight undetected faults were primary freezes at rest. Six histories exceeded the modeled optical encoder's operating screen, including two in the last set of injected disturbances. A synthetic sensor still returned plausible data. Actual use must check speed, acceleration, installation and index acquisition first. This lot omits the [slow gain-loss challenge](SCALE.md). Correct transport of wrong measurements can still allow harmful behavior.

## Keep the timing and trust boundaries explicit

Each 60 kHz interval uses 400 monitor clocks at an assumed 24 MHz. The sample window closes after sample 18 of the preceding interval. A delayed 16-bit tag identifies the associated decision period. The controller must preserve the underlying acquisition time. Two data wires share a select and a 12 MHz serial clock. The receiver launches select at count 119, clocks 96 bits between 120 and 311 and accepts the assembled words at 312. Five processing clocks produce the decision. Permission falls after the edge at 318 in the first bad interval. This leaves 81 clocks, or 3.375 µs, before the beginning of the next interval, excluding pin delay. The hazard comparison charges the whole decision period. A timer return must produce exactly one synchronized leading edge in counts 6 through 18. Multiple edges, displaced timing and a missing decision have their own failure indication.

| Bytes in wire order | Drive lane | Witness lane |
|---|---|---|
| 0–1 | Slot tag modulo 65,536 | Same |
| 2–3 | Electrical angle in 1/65,536 turn | Independently indexed angle |
| 4–7 | Two signed 12-sample winding current sums | Corresponding independent sums |
| 8–9 | Third signed sum | Unipolar reference count |
| 10 | 0xA0 plus clip, flat, repeated-position disagreement and step bits | 0x50 plus secondary clip |
| 11 | Error check starting at 0x5A | Error check starting at 0xA5 |

All fields send the most significant bit first. The eight-bit cyclic redundancy check uses polynomial x⁸ + x² + x + 1. All 192 possible single-bit changes across both lanes were rejected. A packet from exactly **65,536 periods earlier** has the same tag after 1.0923 s. The [test](../../reve/lab/monitor.cpp) deliberately accepts an identical older word. Bound every queue's age independently, flush and align both ends on reset, verify a new acquisition and include session identity before relying on a link. A checksum cannot detect a sensor producing plausible but stale values under new tags.

An external synchronized command checker supplies a one-cycle approval pulse. A held signal cannot renew the allowance. The study allows at most 120 period ends including a partial interval. It is an illustrative cap of 2 ms. It does not decide what a leg or hand should do on loss of communication. Independent authorization must come from a validated, current request or an explicitly bounded local fallback.

## Require action after a fault

The first version could treat a low proof signal after failure as the start of another test. It reached eligibility despite the missing test request. We kept the button depressed and found no motor permission in that test. We added a separate one-clock test request during a low proof, a positive proof, a subsequent fresh command and a button release followed by a press once 49 good observations have arrived. These conditions are necessary even after a momentary external inhibit. The stored indication survives loss of permission while powered until an authorized restart or reset. Capture the reason in a separate recorder before clearing it.

The [bench](../../reve/evidence/logic_transport.json) exercises 15 stop and restart sequences, short electrical vetoes at all 400 clock positions, veto coincident with enabling, missing and held renewals, wire swaps, phase errors and tag rollover. External clock supervision is modeled by removing the electrical permissive with no rising clock. No actual clock detector, input conditioning, proof mechanism, timer return or enable circuit has been exercised.

The simulation shadows the plant. The first 50 observations unfold on the unmodified driven trajectory during an artificial startup sequence. The monitor never supplies torque or alters those trajectories. It sees an ideal 3,103 count pilot here. It does not calculate the drive's own evidence bits independently and two lane senders still need independent physical design. The model contains neither rail discharge nor mechanical follow-through. No hardware release follows.

## What the proofs cover

The [record of 22 jobs](../../reve/evidence/logic-proof.csv) includes four proofs, three reachability checks and **15 deliberately broken** implementations with actual counterexamples. A failed assertion on a broken copy is the expected test outcome. The [proof sources](../../reve/lab/monitor_proof.py) and [tool identities](../../reve/evidence/logic_proof.json) use [SymbiYosys](https://github.com/YosysHQ/sby), Yosys, ABC and Z3 through the existing isolated C runners.

- At their original widths, the elapsed-period comparison checks the 120-period countdown, held renewal and expiration. A second check requires the preceding observation count, test, grant, button and period boundary for a rising permission. It checks veto precedence and stored reason persistence. Both assume reset at the first clock. Inputs after that can occur in arbitrary combinations at the clock edge. The proof assumes the meaning of each input. It cannot establish freshness of the underlying host message.
- A reset followed by one accepted arbitrary word must yield the correct response after five clocks. The specification uses an independent 32-bit sum and circular range. The initial ABC proof timed out at 100 seconds. Z3 induction completed the same obligation. This proof does not cover the circular history memory over repeated packets. The serial histories and software comparisons test that case.
- Shortened countdown and eligibility tests retain four and three observations respectively for bounded negative examples. Missing expiry, stuck renewal, omitted proof and premature enabling are among the failures. The arithmetic negatives change sign extension, thresholds or phase identity.
- Deleting only the proof prerequisite at grant capture survived the negative test. A separate full-length comparison proved that the original and modified circuits produce identical visible outputs for any common input trace after reset. Eligibility still checks that prerequisite. Deleting both checks fails. This distinction prevents an equivalent change from inflating a mutation count.

The proofs assume ideal synchronous semantics. The external veto needs a separate path around FPGA configuration, processor stalls, the clock and these input assumptions. Memory upsets, simultaneous erroneous sensor claims, output shorts, field wiring and repeated packet age remain open.
