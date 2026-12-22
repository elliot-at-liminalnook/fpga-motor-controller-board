# A controller can check the actual permission every millisecond

**Use a separate check on what the host authorized.** A single held wire, repeated old message or one altered bit could not keep this FPGA vote alive. Both ends believing the same wrong installation **did** keep it alive. Give each drive an independent record of its identity, configuration and spent startup numbers. Checking a packet cannot establish that a motor moved in the right direction.

[Criteria](RENEWAL-TEST.md) · [Command reader](../../reve/controller/rtl/renewal.sv) · [Whole observer](../../reve/controller/rtl/renewed.sv) · [426 trials](../../reve/evidence/split-trials.csv) · [3,339 epochs](../../reve/evidence/split-dates.csv.gz) · [Startup cases](../../reve/evidence/enrollment-boot.csv.gz)

## One behavior fits alongside the stop and the recorder

This experiment only renews the [installed standing behavior](STANDING.md) for two milliseconds. A new command cannot change torque, mode, calibration or duration. Requiring the real packet removes a shortcut from [pacing](PACING.md). It still requires separately supervised clock quality, sensor and motion agreement, power and an independent electrical veto. The longer balance permissions, general trajectories and extra [wheel observer](RIM.md) are separate experiments.

The monitor starts a dedicated read after 48 of 60 switching periods. A sender must have a stable message by **799 µs**. That is earlier than the end of the prior command reservation. Even the 48-axis, four-per-bridge [two-switch case](REGIONS.md) allows 438 µs between the latest proposed command check and this deadline. A sender needs an independent buffered port. Do not multiplex it with the continuous current evidence.

At a nominal 24 MHz, select starts the first bit. Send the least significant bit first at 6 MHz and capture three internal clocks after selection or a falling transfer edge. The entire transaction occupies 1,537 clocks, including one extra after the last falling edge. The replay finished before 865 µs including 100 parts per million of clock uncertainty. A separately installed reference supplies the first 24 bytes only on the first read. The monitor increments the sequence by one and time by 1,000 µs inside its own memory. It requires a match on all 352 content bits including the zero override, checks the last 32 bits by cyclic redundancy and publishes only at the due boundary.

[Verilator](../../reve/lab/renewal.py) evaluated 160,275,408 clock levels per design. The first permission still required startup evidence and manual acknowledgment. All **384 single-bit changes** removed the next renewal. A stale, premature, altered or missing message could keep only the previous vote. In 14 opposing rate and phase cases it ended after 47,979–47,992 monitor ticks from the last permission, below 2 ms even at 23.9976 MHz. Sensor, stop, qualification and proof withdrawals ended permission earlier. New messages alone could not restore it. Even a correct packet carries no evidence about the energy remaining after a stop.

## The small FPGA needed a different timer

The [first mapping](../../reve/evidence/renewal-fit.csv) missed even 24 MHz on all three small placements. Splitting the 47,992 countdown at the byte boundary preserved every recorded status and clock decision. It added 35 cells. Estimates include the paced sensor voter and recorder. The design uses 28 signals on the small part. A placement uses generic pins and does not validate their actual assignment.

| Candidate | Original minimum MHz | [Split minimum MHz](../../reve/evidence/split-fit.csv) | Logic cells after split |
|---|---:|---:|---:|
| iCE40UP5K | 22.38 | 31.00 | 4,064 / 5,280 |
| ECP5 25K | 91.63 | 88.77 | 3,444 / 24,288 |

The 29 MHz internal screen passes. The generic 25 ns external allowance failed on two small placements. Using [separate timing paths](../../reve/evidence/split-wire.csv), G474 and H743 revision V output specifications and the same 4 ns connection assumption as [the earlier wire study](WIRETIME.md), all 12 setup estimates stayed positive. Minimum margins were 5.958 ns for sensor reads and 18.650 ns for renewals. Pin hold, physical connections, reference delivery, clock quality and actual gate response remain unverified.

[Formal checks](../../reve/evidence/renewal-proof.csv) established the split countdown against a direct counter, permission conditions, sticky failures and serial addition step. Deliberately lengthening the timer one clock or dropping the sticky qualification fault made the checks fail. The proof assumes reset first and excludes restarting a read during a read. Arbitrary overlapping launches broke the unconstrained attempt. A paced 60-period cycle separates launches by far more than the 1,536 shift clocks. This is a local invariant proof. Packet content, scheduling and the reset environment have narrower simulation evidence.

## A correct packet can still belong to the wrong robot

A wrong installation on one side blocked every vote. An old startup on **both** sides and a mutually consistent wrong role each received six renewals. A deliberately late starting date allowed two before timestamp overflow stopped further renewals. The [startup adapter](../../reve/lab/enrollment.cpp) therefore checks the full time horizon before allowing the first reference. It reuses Revision C's actual calibration, binding and reservation checks, then requires agreeing host and observer records, a separate prior local number and a fresh first date. A second call cannot reissue the reference.

For BW, M83 and D63 synthetic installations, **6 valid trials matched and 3,528 conflicting or partial trials refused**. This includes cuts after every byte position before completion of two new 32-byte receipts, one-bit changes across both old and new copies, changed equipment, missing checks, conflicting calibration, wrong clock and replay. The tests compare the first reference bytes with the packet generator and the wheel case with the actual observer fixture. A matching record is a diagnostic outcome only.

Twelve common failures escaped. Rolling back every record together, changing every role, using an old calibration everywhere or mislabeling the actual equipment all left internally consistent bytes. Require a separately retained consumption record across resets, an independent physical identity check, controlled commissioning, and a trusted deployment and update process. The experiment hashes selected **source files**, uses simulated receipt and approval inputs and supplies neither persistent storage nor authenticated origins. Firmware recovery must keep the drive disabled on disagreement or indeterminate persistence. No boot, network, power, restart or release authority follows from this study.

[Reproduce locally](../../reve/README.md) · [What one processor could afford](ENDPOINT.md) · [Independent clock failures](DATES.md) · [Mechanical consequences of loss](AFTER.md)
