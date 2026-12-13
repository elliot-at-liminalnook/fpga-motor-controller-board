# What happens when power or control fails?

**December 13 follow-up to 89c8a07. Engineering hold.** Three different problems need three different remedies. A voltage spike can damage a switch before software responds. Removing permission to drive stops new commands but leaves energy in the motor. A joint can then fall even if every electrical protection works. All results here are offline examples. The [single-leg drawing](BRIDGE.md) has no implemented external protection or brake.

## Switching spikes

[Gate return study](RETURNS.md) found unintended idle conduction with 5 nH added to each shared source despite the clamp. The original values below assume zero shared source inductance.

**Keep local damping and evaluate 10 Ω and 22 Ω with a clamp.** In all eight matched 22 Ω cases, damping reduced peak switch voltage and adding the clamp reduced the unwanted idle gate voltage. The clamp alone cannot be credited with fixing rail ringing. At 10 Ω the largest modeled channel energy was about half that at 22 Ω, with higher voltage stress. A real clamp must remain effective while the other switch changes state.

| Candidate | Worst switch V | Highest idle gate V | Largest channel µJ | Largest damping µJ |
|---|---|---|---|---|
| 22 Ω bare | 112.01 | 3.01 | 384 | 0 |
| 22 Ω damped | 78.76 | 2.94 | 388 | 39.9 |
| 22 Ω damped and clamped | 78.74 | 1.84 | 388 | 39.9 |
| 10 Ω damped and clamped | 84.23 | 2.10 | 207 | 45.3 |
| 4.7 Ω damped and clamped | 96.04 | 2.27 | 126 | 48.1 |

Column maxima can come from different runs. All 40 groups had three numerical methods or step combinations. The primary normalized and undamped reference sets completed all 120 runs. The native form failed 35 times, the 10 nF form failed four times and its bare counterpart failed once. Across completed results the largest voltage spread was 0.043 V rounded up and the largest energy spread under 0.055 µJ. This is numerical agreement within one model.

[TI’s motor drive layout guide](https://www.ti.com/lit/an/slva959b/slva959b.pdf) motivates reducing the loop area and keeping high-frequency current local. The series resistor and capacitor here sit across the local supply. The separate gate clamp gives current coupled into the idle switch a short return path. [TI’s UCC21750](https://www.ti.com/product/UCC21750) illustrates an active clamp and controlled fault shutdown. Its minimum 13 V output supply exceeds this 12 V example. No replacement driver has been selected.

[Simulation](commutation.py) uses the inherited 150 V device approximation with a smooth symmetric square-law channel, idealized body diode and charge curves with a 30 V knee. At 5.4 V gate bias in saturation the channel approximation gives about 50 A. A 4 ns command edge drives a 667 ns pulse through the trial resistor plus 2 Ω. The idle side uses the same trial resistor plus 0.55 Ω, optionally bypassed at the pad by a permanently active 0.4 Ω, 1 nH path on that side only. No real clamp timing is modeled. Each candidate covers 50.4 V at +30 and +60 A and 60.3 V at ±60 A. Negative load drives the lower switch. These are imposed currents, with no paired pulse, driver interlock, real dynamic drive limits, source bounce, hot threshold, reverse recovery, hard short or extracted B copper. Channel energy integrates positive channel power over one 3.5 µs record. It excludes diode and driver losses.

The tight hypothesis uses 10 nH, 1 mΩ, 220 nF, 0.33 Ω and 3 nH mounting inductance. The mount hypothesis uses 18 nH, 1.5 mΩ, 110 nF, 0.33 Ω, 7 nH and 75% modeled charge. Compare paired changes within each hypothesis. Their difference cannot be attributed to inductance alone.

A preliminary reverse case started with −61 V on a gate. We discarded that run. The corrected simulation initializes the floating gate from the diode operating point and rejects initial gate bias over 10 mV or loop current error over 10 mA. [Native charge](evidence/native-charge.csv) is compared with two equivalent representations of dQ/dt using a voltage source proportional to charge, a [1 nF](evidence/commutation.csv) or [10 nF](evidence/scale10.csv) integrator and a mirrored current. The [bare](evidence/bare.csv) and [reference](evidence/reference.csv) traces remove only local damping from the 22 Ω unclamped case. Each comparison needs trapezoidal 0.2 and 0.1 ns and Gear 0.1 ns coverage across equivalent formulations. Maximum spreads are 0.2 V for recorded voltage extrema and end gate, 2 µJ for energy, 0.5% integral residual for loop flux and local charge, and 0.5 V absolute end gate. Repeated solver formulations do not independently validate device physics. Earlier [failures](BRIDGE.md) remain open.

## Independent shutdown

**Keep a passive default and investigate a fast active disable.** [TI’s UCC21520](https://www.ti.com/lit/ds/symlink/ucc21520.pdf#page=4) allows operation with DIS floating. An open pull-up or a short to ground can therefore defeat this path. [TI’s two-channel example](https://www.ti.com/tool/TIDA-01599) cuts separate driver supplies. Our proposal masks PWM inputs on path A and asserts DIS on path B. Both still depend on a common driver. A stuck driver output, a shorted switch or a common sensing fault needs separate containment. No safety rating is claimed.

[Clock-free latch simulation](veto.py) assumes separate magnitude detectors at 66 and 69 A, 20 and 40 ns filters and 15 ns latch time constants. A start pulse ends before each fault. The [30 cases](evidence/veto.csv) include positive and negative ramps from 60 to 90 A magnitude in 1 µs, plus stop, supply and watchdog events. Those last three use identical logic after detection. Their actual detectors, undervoltage behavior and watchdog clocks remain unmodeled. Both time steps agree within 1 ns. All five intact and twenty single-failure cases inhibited and stayed inhibited to 4 µs. All five deliberately stuck output pairs failed. A single broken sensor or contact is modeled as stuck healthy. Test pulse widths, fault priority during reset, brownout, disconnected supplies and diagnostic coverage remain open.

| Remaining time in a 30 A/µs example | Result |
|---|---|
| From 60 A to 80 A sensor span | 667 ns |
| A alone, after 231 ns to mask and 45 ns input propagation | 391 ns |
| B alone, after 351 ns to logic and 2.2 kΩ charging 100 pF | 51 ns |
| B alone, same load with hypothetical 50 Ω active drive | 310 ns |
| B alone, 2.2 kΩ charging 1 nF | Already late by 2.33 µs |

This is a visibility budget. **80 A is the provisional measurement span. It says nothing about switch survival.** The [driver input timing](https://www.ti.com/lit/ds/symlink/ucc21520.pdf#page=9) applies under the stated test conditions only. B uses −RC ln(0.3) to a trial 70% threshold with no internal loading. Both capacitances and the active resistance are sensitivities. B still owes DIS propagation. Both owe real comparator and wiring delays, gate discharge and current transfer. A faster shutdown can increase voltage stress. Next combine fault turn-off with the actual loop, energy absorption, diode recovery, device limits and measured worst-case delay.

A reproduced [controller](control.py) bug allowed restart during an asserted stop. The model now requires stop assertion, observed release, a low then rising manual clear, and separate arm. [Permission tests](protection.py) cover held and coincident reset. The earlier FPGA fixture saw only aggregate permission. See the [separate contact fix](#startup-contact-proof) below. The external latch must enforce the sequence independently of software.

## Support without electrical power

**A loaded axis needs support already available when torque disappears.** [Mayr explains spring-applied brakes](https://www.mayr.com/en/blog/where-precision-is-key~58717) and why switching time, inertia, friction work and permitted stop count matter. A holding-only brake cannot be assumed capable of emergency stopping. Consider continuous counterbalance alongside an emergency-stop-rated brake for gravity-loaded joints. A gear or coupling failure downstream of a motor brake could still drop the load.

[Support model](support.py) tests 72 combinations of speed, gravity load, delay and braking torque. It assumes constant downward load, 0.2 kg·m² joint inertia, zero powered support, free acceleration until full brake engagement and constant braking thereafter. With acceleration a = load / inertia, free travel is speed × delay + a × delay² / 2. Stopping travel adds inertia × contact speed² / (2 × net braking torque). Brake work equals initial kinetic energy plus gravity work. Holding margin is checked separately. A 40 J example budget, one-degree travel and 18 N·m brake are exploratory. No joint geometry, end stops, compliance, temperature, wear, impact forces or repeated-stop limits are established.

| Gravity load | Maximum delay from rest for 1° | Starting at 1 rad/s | Starting at 12 rad/s |
|---|---|---|---|
| 3 N·m | 44.04 ms | 8.45 ms | Impossible even instantly |
| 9 N·m | 19.69 ms | 2.97 ms | Impossible even instantly |

For a 9 N·m load and 20 ms delay, a brake alone gives 1.031° from rest. A continuous 6 N·m counterbalance reduces that to 0.206°. Perfect balance at this posture yields zero travel from rest but still 1.464° at 1 rad/s. If no drop is allowed, a delayed brake alone fails. A real counterbalance also needs an overbalance check through the full joint range.

The release interlock requires observed application, permission, power, independent torque proof and a new release request. Motion waits for released feedback. Contradictory or lost feedback, timeout, torque loss or rail loss withdraw release. The integration test exercises actual model lease expiry and common trip. The interlock remains a simulated interface. Its torque proof and expiry are external inputs. A release request does not prove mechanical support. Before selection obtain worst joint load, speed, inertia, allowed travel, application time including coil decay, guaranteed hot holding and dynamic torque, stopping work and duty, support feedback and an independent load path.

[Rebuild and verify](README.md) · [Machine-readable comparisons](evidence/recovery.json)

## Restart and diagnostic regression

The old FPGA fixture failed the added sensor-dropout test. It retained permission to arm after feedback failed between clear and arm. Both profiles now discard the clearance on this failure, and the reference controller trips on a failed arm verification. The [bench](rtl/bench.cpp) checks the old sequence. A low aggregate permit remains insufficient physical proof of a stop test.

[Seed 2 placement after the restart fix](evidence/restart-timing.json) meets the 43.2 MHz fixture screen for P and H. The independent multiplier checks found worst delays of 7.798 and 8.282 ns and 22 and 10 calibrated wire segments respectively. Each log retains eight warnings. This evidence covers the correction-disabled resource fixture with an arbitrary pin assignment. External timing, asynchronous input qualification, the optional correction build and actual board integration remain open.

An invalid sensor previously caused telemetry encoding to throw, and the next valid sample concealed the local trip. [State capture](trace.py) now zeros the invalid sample fields together, marks bit 6, preserves the local fault on bit 1 until rearm and leaves the other axis intact. [Regressions](integration.py) cover NaN, infinities, both signed overflow boundaries and recovery. This is a diagnostic convention for the offline model. Consumers must reject invalid samples.

## Invalid inputs and coordinated motion

Additional offline counterexamples found after b357b01 now have regressions.

- An invalid velocity hid a half-turn encoder disagreement because comparisons with NaN returned false. [Encoder checks](feedback.py) latch nonfinite angle predictions and invalid differential inputs. The receiver is a behavioral model. Physical line-fault coverage remains unknown.
- Corrupt calibration containing NaN could interrupt fallback. The [two-slot store](control.py) rejects malformed pages, checks the version and types, and isolates read results from the stored data. The tests still require the old record to survive a torn write.
- A nonfinite draw limit granted the full requested draw in the [allocation model](energy.py). The [supervisor](protection.py) now returns zero grants for invalid limits or branch requests. This model cannot disconnect a real supply.
- The [coordination model](epochs.py) accepted two commands scheduled 500 µs apart as one synchronized group. It now rejects mismatched execution timestamps and duplicate node IDs before enqueueing. Loss after the last common acknowledgment can still cause asymmetric motion.

## Gate sensitivity at elevated voltage

The [expanded trials](evidence/gate-corners.csv) hold the supply at 60.3 V and compare both mounting hypotheses, ±60 A, three resistors, three paired bias and drive resistance settings (10 V and 5 Ω, 12 V and 2 Ω, 14 V and 0.55 Ω), and two clamp paths (0.4 Ω and 1 nH, 1.5 Ω and 4 nH). All 216 runs finished and all 72 groups met the same numerical criteria. The paired settings are scenarios. Their effects cannot be independently separated.

| Gate | Peak switch V | Peak idle gate V with short path | With weaker path | Worst channel µJ | Worst damper µJ |
|---|---|---|---|---|---|
| 10 Ω | 86.32 | 2.25 | 2.59 | 302 | 46.8 |
| 15 Ω | 81.67 | 2.13 | 2.51 | 391 | 44.6 |
| 22 Ω | 79.20 | 1.99 | 2.42 | 515 | 41.6 |

The 10 Ω trial cuts worst channel energy by about 41% compared with 22 Ω at a cost of 7.1 V higher peak switch stress. Prefer 10 Ω as the next loss candidate and retain 22 Ω as the voltage comparison. The clamp return still matters with either. No idle channel conduction appeared with this nominal threshold model. That cannot exclude temperature-dependent false turn-on. A full repetitive thermal estimate needs actual dwell, diode losses, recovery, fault shutdown and switching rate.

## Preserve the first fault

A [recorder regression](rtl/event_test.cpp) reproduced silent loss of the first fault when clear stayed high as the drive became inhibited. [Event memory](rtl/event.sv) now requires a fresh rising clear after an inhibited, fault-free low with the writer idle. A triggered record must finish its post-trigger history first. Invalid clear no longer hides the read port. Reset still destroys volatile history, and this cannot preserve records across total power loss.

The event test and both pair benches passed. The [revised seed 2 fixture](evidence/recorder-clear-timing.json) yielded 11 calibration segments per variant and maximum multiplier delays of 8.008 ns P and 7.548 ns H. Each retained eight dedicated routing warnings. The external timing and hardware holds above still apply.

## Stale support feedback

The original release model accepted delayed feedback indefinitely if the caller forgot to set its expiry flag. [The interlock](support.py) now checks a coherent acquisition timestamp against a monotonic local clock. It rejects duplicate, stale, future and pre-request release data, backward time, excessive sample gaps, invalid logic levels and a missing release confirmation. A fresh applied proof and a new request are required after failure. The examples use a strict 1 ms sample window and 20 ms transfer timeout. Both are test inputs pending a real support interface. These are separate from the mechanical stopping delay. A stopped host cannot execute this check, so a physical independent watchdog remains essential.

## Can shutdown beat the sensor range?

**Do not rely on the 2.2 kΩ default pull-up as the only fast backup.** In the modeled fault all 36 passive cases crossed the 80 A measurement span before the conducting channel fell below 10% of load. The active backup with a 10 Ω gate resistor stayed inside that timing window in 12 of 12 cases, with only 63 ns left at worst. The 15 Ω option had less than 2 ns left. With 22 Ω, ten of twelve missed. Favor investigating active disable with 10 Ω and a short clamp path. Do not change the schematic values or trip policy on this model alone.

[Coupled screen](shutdown.py) takes the measured simulation times from the [latch cases](evidence/veto.csv) and schedules the falling command on a conducting switch. A signed load ramps from 60 A to 90 A magnitude in 1 µs starting at 1.5 µs and holds at 90 A. The imposed ramp continues after commutation. Thus the reported interval measures transfer out of the driven channel, not time to stop winding current. The load crosses the provisional sensor span after 666.7 ns. A different fault inductance, supply or return path could give a radically different result.

| Only available path | Gate Ω | Groups below 667 ns | Latest transfer ns | Highest switch V after fault | Largest channel µJ after fault |
|---|---|---|---|---|---|
| PWM mask | 10 | 12/12 | 479 | 91.6 | 162 |
| PWM mask | 15 | 12/12 | 541 | 85.2 | 219 |
| PWM mask | 22 | 12/12 | 643 | 81.8 | 301 |
| Active DIS | 10 | 12/12 | 604 | 93.1 | 177 |
| Active DIS | 15 | 12/12 | 665 | 86.1 | 236 |
| Active DIS | 22 | 2/12 | 767 | 82.3 | 322 |
| Passive DIS | 10 | 0/12 | 860 | 96.0 | 207 |
| Passive DIS | 15 | 0/12 | 920 | 88.0 | 273 |
| Passive DIS | 22 | 0/12 | 1022 | 83.5 | 369 |

[All 324 traces summarized by run](evidence/shutdown.csv) and [108 comparisons](evidence/shutdown-summary.csv) cover both signs and mounting cases, the three paired drive settings above, and the short clamp. The delay includes 45 ns for the mask path after detection. Both DIS examples assume 45 ns of **unverified** propagation after charging 100 pF to 70% through 50 Ω or 2.2 kΩ. A starts falling at 276 ns, active B at 402 ns and passive B at 660 ns. The additional gate discharge is solved in ngspice. Integrated channel energy includes conduction from fault onset through the remainder of the record. Each maximum may come from a different run.

All comparison groups met the same numerical tolerances with additional 1 ns transfer and 0.2 A channel peak spread checks. These numerical results cannot establish independent cutoff or peak survival. Detector saturation, reverse recovery, nonlinear driver sink capability, actual DIS response, fault energy recirculation, hard shorts and shared failures remain open. Verify device stress and interruption separately from the sensor range.

## Clock and malformed input checks

The previous [control model](control.py) continued issuing both currents when the local timestamp was NaN. A missing stop state could be interpreted as a release. The shared path now requires a monotonic unsigned 64-bit integer timestamp and explicit Boolean safety inputs. A bad clock trips both axes. A malformed local sample or overflowing impedance calculation trips the affected axis and retains its invalid-data flag in telemetry. [Injection checks](integration.py) verify loss of authority and continued operation of the unaffected axis. A clock that stops delivering updates altogether still requires a separate hardware watchdog.

## When the fault changes the current ramp

**The fastest branch still defeats the measurement range.** The [coupled model](fault_loop.py) connects a 10 mΩ branch to the opposite rail at 1.5 µs, ramping the connection over 1 ns with an ideal power-preserving ratio. It starts with 60 A of imposed signed load and zero branch current. Branch voltage now determines the extra current. Detector filters and independent latches consume the resulting total current, and the gate command responds through a matched 45 ns delay and a 1.82 ns output time constant. Either the PWM mask or DIS is deliberately defeated. The surviving DIS path uses the same 100 pF and 70% threshold assumptions as above. The driver operates at 12 V with 2 Ω modeled output impedance plus the external resistor. All delays and fault inductances remain hypotheses.

| Gate and surviving path | Worst A at 0.5 µH | At 2 µH | At 4 µH | Worst V across switch during fault |
|---|---|---|---|---|
| 10 Ω PWM mask | 90.87 | 72.58 | 69.32 | 92.71 |
| 10 Ω active DIS | 96.43 | 76.29 | 72.68 | 94.65 |
| 10 Ω passive DIS | 125.30 | 83.88 | 76.51 | 103.15 |
| 22 Ω PWM mask | 103.75 | 76.24 | 71.21 | 83.16 |
| 22 Ω active DIS | 109.17 | 79.93 | 74.55 | 83.79 |
| 22 Ω passive DIS | 137.27 | 87.44 | 78.36 | 88.78 |

Each current entry takes the maximum over two polarities, two mounting cases, 50.4 and 60.3 V, and converged methods. Every 0.5 µH case crossed the 80 A span. At 2 µH only the passive backup crossed, though 79.93 A leaves effectively no margin. At 4 µH none crossed. The imposed-ramp screen and this model ask different questions. Current here slows as voltage commutates. The 80 A crossing is a measurement warning, not a switch rating or a permitted operating current. Even the faster 10 Ω mask left up to 26.84 A of additional branch current after two microseconds at 0.5 µH. No evidence here verifies interruption, thermal survival or clearing the stored energy.

[432 runs](evidence/loop.csv) had one failed reverse-polarity, 0.5 µH passive case. A [10 nF equivalent](evidence/loop-extra.csv) also failed that step. [2 nF normalization](evidence/loop-two.csv) completed the missing waveform. [All 144 groups](evidence/loop-combined.csv) then met the prior voltage, energy, time and current tolerances with full method coverage. Initial ramp must be within 12% of supply divided by branch inductance, integrated branch flux within 0.5%, and the modeled propagation plus output RC within 1 ns. A rail short through both transistors, sensing saturation, response of a real driver, gate loop parasitics, post-fault cooling and physical common causes remain outside this test.

## Faster turn-off tradeoff

**Reject the strongest tested pull-down as a general solution.** [Asymmetric drive](fast_trip.py) keeps the 10 Ω turn-on resistor and smoothly enables extra conductance during turn-off, leaving 2.2, 4.7 or 10 Ω plus a modeled 0.55 Ω driver sink. The baseline comparison above assumed 2 Ω of driver impedance in both directions. The 0.5 µH active DIS example with 2.2 Ω still reached 85.88 A, and the highest simulated switch voltage rose to 141.31 V on the nominal 150 V model. At 10 Ω the same path reached 94.82 A and 97.71 V. Every active DIS group exceeded sensor span. Changing turn-off speed alone trades current stress for voltage stress.

[Individual attempts](evidence/fast.csv) and [group comparisons](evidence/fast-summary.csv) retain two incomplete mask groups at 2.2 and 10 Ω. All 24 active groups and 22 of 24 mask groups met numerical checks. Do not use the missing groups to justify a selection. Next evaluate detector delay, the fast measurement range, and whether actual wiring and fault geometry support the assumed low inductance.

## Startup and total installed cost

**Delay nonessential loads during precharge.** The earlier shared 4.7 Ω example would initially draw 10.72 A from 50.4 V, conflicting with the provisional 2 A startup check. The 900 ms result is a charging calculation only. It cannot be used as evidence of an accepted start. The [supervisor model](protection.py) also used to permit precharge into a higher-voltage link, accept an invalid confirmation flag, and allow reverse current. It now locks on each. The [timing calculation](energy.py) no longer returns negative wait times for an already charged link.

[45 comparisons](evidence/startup.csv) use 1.73 mF per node, 50.4 V and a 0.5 V final gap. The single shared 27 Ω trial at 24 nodes draws 1.87 A initially and reaches the voltage window in 5.17 s unloaded. The ±5% resistance cases give 1.78–1.96 A and 4.91–5.43 s. At 0.5 mA per node the slow case needs 6.76 s. At 75 mA per node all these passive trials fail to reach the window. An ideal 1.9 A linear pass regulator needs 1.09 s unloaded, dissipating 52.73 J, but with those 75 mA loads it needs 20.72 s and dissipates 1,002 J. These assume simultaneous connection and constant load from zero volts. They exclude regulator dropout and short-circuit endurance. A switching converter would need its own loss model.

Keep the shared passive option for price comparison if startup delay and standby current permit. A real resistor needs pulse energy, overload and repeat-start verification. Preserve branch isolation. Neither 27 Ω nor 2 A is an approved rating. Even 0.5 V across a hypothetical 30 mΩ closing path can give 16.7 A. Voltage uncertainty, closing current, fuse curves, welded contact feedback, cooling, supply tolerance and recovery after brownout remain unresolved.

[Qualification model](startup.py) requires an explicit new attempt, observed match before completion, increasing timestamps and a bounded wait. Loss of proof or voltage match cancels qualification. It models the startup window only. Its manual input is a separate test stimulus, not motor arm authority. The 2 A screen does not apply to a running drive. The energy check independently integrates resistor loss and balances source, auxiliary and capacitor energy. An unreachable match or failed initial check disqualifies the whole scenario.

## Separate detection speed from measurement range

**Reject a direct fast comparator as an established solution.** The H shunt at 0.5 mΩ produces 30 mV at the 60 A request and 33 mV at the provisional 66 A threshold. [TI TLV3601](https://www.ti.com/product/TLV3601) lists a 5 mV maximum offset at 25 °C. That alone is equivalent to 10 A. Its quoted 2.5 ns delay cannot fix the false-trip risk. This illustration ignores common-mode limits and does not propose connecting the device directly to a switching node.

[Threshold budget](sense_budget.py) assumes an independent 10× front end, 0.25 mV input error beyond the comparator, ±2% total gain error, and 10 ns additional transport delay. This gives possible trips of 63.24–68.88 A on A and 66.18–71.94 A on B. All values except the comparator example are engineering targets. The slower threshold extreme feeds the [branch simulations](evidence/sense.csv) with 25 and 40 ns filter time constants, plus the prior latch and 45 ns delay. Bias, gate clamp and turn-on stay fixed. The supply is 60.3 V and sink resistance is 4.7 or 10 Ω plus 0.55 Ω.

[47 of 48 comparisons](evidence/sense-summary.csv) completed. The 4 µH, 10 Ω, reverse mask case with the longer mounting path is missing. Worst modeled total current on active DIS at 2 µH reached 79.04 A with the 10 Ω sink. At 0.5 µH it reached 98.88 A. A 4.7 Ω sink lowered the latter to 92.92 A but increased worst fault voltage from 99.18 to 121.87 V. Keep the independent detector, active disable and passive default requirements. Require evidence for real input range, temperature, common-mode transients, sense error, saturation and recovery.

## Wider acquisition without raising a current limit

The [original estimate](../docs/rev-b/TORQUE.md) centers the current amplifier at 2.5 V and allows 3 V differential driver swing. The old ADC simulation rounded overrange samples into unbounded integers. The [conversion model](measurement.py) now bounds the codes and flags clipped or nonfinite inputs. The original precision cases still pass for 16 bits. This change does not prove overrange recovery.

[TI INA241A data sheet, pages 5–7](https://www.ti.com/lit/ds/symlink/ina241a.pdf#page=5) gives the 50× A3 and 20× A2 options. The A2 sensitivity uses 15 µV input offset, 150 nV/K drift and typical 49 nV/√Hz noise in place of 10 µV, 100 nV/K and 39 nV/√Hz. A symmetric ±2.3 V output window is a screen derived from high-side headroom at 5 V. Different loading and common-mode behavior remain unverified. The listed 1.5 µs typical settling to 0.5% under the stated conditions is too slow to credit this path as the independent fast detector.

[Range comparison](evidence/range.csv) uses signed 16-bit conversion with ±3.3 V differential input. It evaluates ±80 A precision tests and separately checks static swing against recorded fault peaks with 2% gain and 0.25 mV shunt error. The second precision screen changes assumed SNR from 92 to 89 dB and sinusoidal nonlinearity from two to three codes. A sinusoid does not span all possible converter errors.

| Front gain × conditioning | Practical swing screen | mA per code | Branch peaks outside / 144 | Late detector peaks outside / 47 |
|---|---|---|---|---|
| 50 × 1.5 | ±80 A | 2.69 | 72 | 20 |
| 50 × 0.9 | ±92 A | 4.48 | 40 | 12 |
| 20 × 2.5 | ±120 A | 4.03 | 12 | 0 |
| 20 × 2 | ±150 A | 5.04 | 0 | 0 |

The 20 × 2 trial passed 648 bias and noise cases and 144 paired tests in each precision screen. This is a candidate for extra diagnostic range with one channel per phase. Real dynamic capture at 20 kHz can miss a sub-microsecond fault entirely. Include a separate fast peak latch or overrange indication in the physical design review. No 150 A operating permission follows.

### Preserving controller units

The [H conversion candidate](rtl/range_h.sv) scales a signed centered raw ADC code by 33/16, the ratio between ±165 A nominal ADC endpoints and the existing ±80 A control scale. It rounds ties to even and withdraws validity on an invalid acquisition or unrepresentable value. Its [exhaustive test](rtl/range_test.cpp) checks all 65,536 codes twice, with and without sample validity. Exactly 31,775 codes were accepted. The [simulation wrapper](rtl/wide_pair.sv) converts only phase words. The bench injects the most negative raw code in each of the ten register positions and checks that only a phase word revokes the affected axis. A disabled axis still requires restart. Raw overrange storage and real ADC receiver behavior remain open.

The [864 H rows](evidence/wide.csv) use the experimental correction, fixed gains and 48 V. Both the original and extended acquisition scored 574/576 on sampled means and 576/576 on full-cycle means. Both peaked at 248.664 mA. Individual full-cycle means changed by up to 2.901 mA. This tests quantization alone. Analog noise, aperture, calibration, clipping recovery, drift and sensing latency have not been combined with the closed-loop plant.

The first wide placement routed at seed 2 but failed the independent timing evidence requirement with seven critical routing segments against ten required. A detailed timing rerun reproduced the placed netlist but its endpoint timing does not supply the missing per-segment evidence. The [placement comparison](wide_routes.sh) repeats the unchanged netlist at additional seeds. Keep both experimental wide acquisition and correction out of the reference build pending review.

Of [five placements](evidence/wide-routes.csv), [seed 3](evidence/wide-seed3.json) and [seed 4](evidence/wide-seed4.json) passed with 11 calibrated segments each and maximum multiplier paths of 8.076 and 7.674 ns. Both retained five dedicated routing warnings. Seeds 1, 2 and 5 had 9, 7 and 7 segments respectively and remain rejected. The default two-profile fixture rerun reproduced its prior timing JSON byte for byte. No device programming, external I/O timing or combined wide-plus-correction timing qualification is implied.

## Block motion until transfer is confirmed

Previously a loaded H channel accepted a queued 1 A movement and executed it while its passive support request was still asserted. [Node](control.py) now requires a coherent observation of applied support, independent load transfer proof, a new release request and subsequent release confirmation before it accepts a motion packet for that axis. Its peer can receive an independent packet. A combined packet fails as a unit when one axis is unavailable. A missing sample, stale data, lost support proof, local fault or expired lease clears the affected queue and requests support. A shared veto drops both.

[Regression cases](integration.py) exercise this path separately from the original scheduler-only contact and networking fixtures. Historical fixtures use the internal scheduler directly to preserve the previous comparison. They cannot demonstrate support safety. The complete Node starts with a 5 ms lease and rejects pre-release movement. Consequently a release taking that long cannot finish in this fixture, even though the standalone support timeout is 20 ms. Keep the shorter deadline until a separate supervised transfer session is demonstrated. No numeric application time or mechanical travel is guaranteed.

The [standalone RTL candidate](rtl/support_guard.sv) requires a new verified session and fresh sample IDs. The [bench](rtl/support_test.cpp) covers ID wrap, duplicate and ambiguous IDs, held request, dropped torque or permission, lost lease, feedback conflicts, stale observations, an overdue release and continuing motion with fresh updates. At 36 MHz the counters withdraw permission one clock before 1 ms without fresh data or 20 ms without release. The device must receive qualified observations. A new sequence number alone cannot prove recency or actual torque. This block is separate from the routed pair and cannot react to a stopped clock by itself. It assumes an independently latched veto, a verified transfer mechanism that already supports the load, and separate control over a safe engagement. It neither supplies holding torque nor demonstrates the brake's ability to arrest a falling joint.

## Losing the battery while braking

**A working dump resistor does not guarantee a powered stop.** The previous [80% recovery model](energy.py) credited positive regeneration all the way to zero speed. At 30 A phase amplitude the H fixture loses 52.65 W per motor in winding copper alone. With falling speed the motor can draw power even while braking. In the revised example two 3 N·m loads depleted a 1.73 mF isolated link to 24 V while still moving at 0.94 rad/s. Without a sink the same example instead reached 58 V in 3.11 ms.

[New study](ride_through.py) reproduces that distinction for a battery branch opening while the controller is still permitted and powered. A real stop veto withdraws powered authority immediately. No trajectory here may delay a veto. Starting at 12 rad/s and 50.4 V, the offline model stages current up to 30 A in 12 control epochs. It credits 90% of joint braking work before subtracting winding loss, modeled bridge, shunt and switching losses, and 2 W per board. The effort scale is the same 0.576 N·m/A used in the other H tests. Actual backdrive efficiency, winding heat, bias supplies and DC limits are unmeasured. The 24–58 V window and 6 Ω sink switching at 54/52 V are hypothetical.

| Two shafts, 20 ms transfer, nominal winding | Powered result | Travel before cutoff or wait completion | Additional modeled travel after veto |
|---|---|---|---|
| 3 N·m, fixed current | 24 V after 155 ms | 1.006 rad | 1.84° |
| 3 N·m, tapered | Wait completed after 302 ms | 1.197 rad | 0° in the ideal transfer |
| 9 N·m, fixed current | 24 V after 251 ms | 1.713 rad | 6.52° |
| 9 N·m, tapered | 24 V after 267 ms | 1.747 rad | 5.94° |

Tapering caps current at the estimated static requirement plus 4 A plus 3 A per rad/s. It reduces late copper loss but lengthens travel and assumes a known load. At zero speed the model immediately switches to ideal holding current and requests brake engagement. On early rail exit it credits no further motor torque and uses the remaining application delay and the [spring brake example](support.py). Additional travel excludes the preceding powered motion. No case establishes compliance with a real travel requirement.

[96 trials](evidence/isolated.csv) include one or two axes, 3 or 9 N·m, 1× or 1.4× winding resistance and 5, 20 or 50 ms application time. Of 24 cases per policy with one sink, only 3 fixed and 9 tapered cases reached rest and sustained the modeled wait. All 48 open-sink cases hit the high boundary. Both policies needed 40.02 J per brake for the same two-shaft high-load, nominal-resistance, 50 ms open-sink case. This exceeds the illustrative 40 J budget by less than model uncertainty. Preserve the failed example. Event timing matters. An initial fixed-step switch model disagreed at 10 and 5 µs. The final version integrates constant acceleration and affine electrical power analytically and locates hysteresis and rail crossings within each step. Refinement must agree on the outcome, minimum and maximum voltage within 10 µV, travel within 0.1 µrad and elapsed time within 10 ns. Energy balance must close to 0.1 µJ. These are numerical tolerances only.

**Do not multiply the installed capacitor bank solely to obtain holding.** A [storage sweep](evidence/hold.csv) repeats 48 two-axis cases per size at 30, 36 and 50.4 V with 80% of nominal capacitance, one sink and 20 or 50 ms engagement. Ten times the original capacitance passed those 48 moving cases but supported only 47.9 ms in the worst already-stationary example. The stationary example needs 14.46 mF effective for 50 ms at 30 V. Even a large capacitor cannot help after a hard veto. At 24 nodes tenfold capacitance increases nominal energy at 50.4 V from 52.7 J to 527 J. That affects precharge, fault energy, mass and cost. Prioritize an independent supporting load path and a qualified mechanical stopping envelope.

## Thermal budgeting with two loaded axes

**Reserve capacity for holding before offering extra current.** An exploratory [allocator](thermal_policy.py) shares the remaining thermal budget in proportion to the two requests above their declared holding floors. It declines a request if even the floors are infeasible. The example floor is 15.625 A for 9 N·m at the assumed transmission ratio. This is projected current capability. It cannot guarantee torque, hold a joint after power loss or override a veto.

The [216 scenarios](evidence/thermal-policy.csv) compare three policies over 10 s. The primary requests 60 A for 240 ms each second and 30 A otherwise. Its peer repeats the request, stays at the example hold or idles. The 240 ms interval is a stress input. This test has no 58 s recovery rule and does not revise A. Temperatures use the same steady estimates as the earlier model, with separate exponential responses for common plate temperature and local rise. Trial time constants are 2/0.1 or 8/0.5 seconds. The plate starts at 45 or 105 °C in 45 °C ambient with zero local rise. MOSFET resistance is tested at 1× and 1.4×. The model assumes full knowledge of temperature and cooling throughout, ideal current tracking and the worst rotor alignment.

- Unrestricted repetition exceeded the provisional 110 °C boundary in 59 of 72 cases.
- A reactive limiter conservatively added independent local and plate maxima. It declined even the holding floor in nine cases. Its result can be pessimistic when the local hot spot is cooling as the plate warms.
- The reserve policy checks the actual extrema of the modeled sum over the next step and then projects indefinite holding. It completed 72 of 72 cases in the model. Those two algorithm changes were evaluated together. A comparison with 5 ms and 2.5 ms updates retained the same outcomes with less than 0.01 °C peak and 0.05 A completed-run mean differences.

| Both axes pulse, 45 °C start, nominal resistance, 2/0.1 s | Mean per axis | Time per axis at full 60 A in 10 s | Minimum current |
|---|---|---|---|
| 1 K/W common sink | 37.08 A | 2.12 s | 30.00 A |
| 2 K/W frame | 34.60 A | 0.84 s | 30.00 A |
| 5 K/W lost cooling | 25.11 A | 0.22 s | 23.35 A |

The frame case averaged 36.59 A when its peer only held. Mean current is not a continuous rating. The algorithm approaches the model boundary with essentially zero margin. A physical implementation needs identified thermal impedance and losses, sensor error and latency, hot restart state retention, winding and connector limits and a verified fallback before any floor is lost. The example shared sink case still deposits about 1.79 kJ in the two windings over 10 s. No extra authority has been granted.

## Startup contact proof

At 49454c9 a drop of the shared enable could count as the required stop test. With no contact touched, the [new bench](rtl/bench.cpp) failed its zero-live assertion after clear and arm. A power or watchdog fault could therefore substitute for operator action.

The [pair fixture](rtl/pair.sv) now requires both contact signals asserted together with permission withdrawn and separate safety health present. It tolerates staggered release while inhibited. Either asserted contact or loss of safety health directly masks both channels even when the clock is stopped. A healthy release must precede a fresh manual clear and separate arm. Tests cover each single contact, permission stuck high, loss of safety health, repeated inhibition and successful staggered release.

These are synchronous proof inputs plus combinational output masks. The external supervisor must still latch short trips independently, qualify the contacts and detect wiring faults, enforce stop and restart, and remove drive with no FPGA clock. Synchronization, bounce, common failures and physical shutdown remain open. The software scheduler's stop_test input abstracts an already qualified test.

At 75977f3, before adding the optional loaded pair, with arbitrary fixture pins at seed 2, the [default](evidence/proof-default.json) P/H placements provided 31/16 calibrated segments, 137.67/176.68 MHz logic estimates and worst multiplier delays of 8.004/7.571 ns. [Correction](evidence/proof-correction.json) provided 17/13 segments and 7.826/8.062 ns worst delays. [Wide H](evidence/proof-wide.json) and [wide H with correction](evidence/proof-combined.json) provided 19 and 16 segments and 8.092 and 8.245 ns worst delays. All six cleared the 43.2 MHz screen. External timing remains untested.

## Invalid battery grants

The [budget model](protection.py) granted 1 A draw and 2 A return for a negative timestamp. A Boolean draw limit acted as 1 A and a missing branch value raised an exception. It now checks unsigned microsecond clocks and finite numeric budgets and requests before redistributing. Invalid data returns zero for every branch, with an empty result for a missing vector. Injections cover all six fields of a two-branch transaction and preserve the 5 ms expiry. Callers must discard prior grants on any invalid vector. This is offline arbitration, with no pack-current enforcement hardware.

## Feedback validity before motion

A P-axis feedback position of +2147.483648 rad produced a saturated −2 A request while the state packet marked that same sample invalid. [Control](control.py) and [telemetry](trace.py) now share one signed 32-bit micro-unit conversion. Invalid position or velocity disables the affected axis before computing effort. [Boundary tests](integration.py) check the last representable values and one count beyond both ends for both signals, with the peer active. This is a representation check. Joint travel and speed plausibility still require commissioning. Follow the [origin rules](../docs/rev-b/NETWORK.md) for continuously rotating joints.

The [absolute reference model](feedback.py) accepted duplicate and backwards stamps and a complete predicted turn during 100 µs with identical endpoint readings. Each verification now consumes one new acquisition. It rejects pre-epoch samples, backwards receipt time, repeated or reordered acquisition, gaps of at least half the timestamp modulus and advances of half a turn or more. The latter is a prediction ambiguity check, not an rpm rating. The 9,000-step forward and reverse trials now cross a real 32-bit timestamp wrap. A frozen stamp with changing angle fails on the first repeat. A separate injection supplies a 101 µs old frame to retain the age test. Epoch authentication and detection of silent whole-turn slips still need independent evidence.

## Fresh commands across support release

At 00ff9f4 the same 1 A command rejected before release was accepted at 200 µs after release and executed at 500 µs. A packet can wait in transport. The [Node model](control.py) now blocks the loaded channel until a local supervisor confirms fresh physical release feedback and rotates the shared session handle. Old packets stay rejected, even with a valid future execution time. The peer keeps previously queued work and its original expiry. New commands for either axis must use the new handle and continue the sequence. The [two-load test](integration.py) staggers releases and checks that no queued peer work is lost.

The trusted issuer must withhold the new handle until confirmation. The 16-bit field alone cannot authenticate a sender or prevent guessing. Issuance, boot separation, exhaustion, synchronization with the host and safe behavior under communication loss still require a real protocol. No new wire format or physical proof is claimed.

**Keep the 5 ms command deadline.** A separate TransferTrial model permits supervised waiting only while a release is pending. The independent supervisor supplies a fresh session-bound authorization, valid for 5 ms from its timestamp. It cannot extend waiting after physical release, renew motion, override missing local proof or change the 20 ms release timeout. No ordinary heartbeat renews anything. Independent holding is assumed throughout handoff and command latency.

The [800-case sweep](transfer.py) checks [outcomes](evidence/transfer.csv) against strict deadline arithmetic. It observes the support every 500 µs, requests release at 500 µs and varies release delay from 0.5 to 20 ms. A fresh command is due 2 ms after receipt. With 2 ms from observed release to packet arrival, the unextended reference completed 4 of 40 delay cases. The trial completed 39 with supervision every 1 or 2 ms, 24 at 4 ms and 4 at 5 ms. Exactly 20 ms always fails. At 4 ms host latency even 1 ms supervision completed only 19 cases. These are deterministic phase-aligned tests. They do not establish reliability, physical transfer time or permission to rely on powered holding. The candidate remains outside default Node and the FPGA.

The [group model](epochs.py) also accepted the string “missing” as a receipt and False as zero clock uncertainty. A missing packet or confidence value could throw while queued motion remained. Malformed inputs now trip every simulated participant and clear queued movement. Losing the final message after a valid check remains a separate distributed failure.

## Faults before the first transfer

At addf0c4, contradictory support contacts or an unknown torque proof on the initial observation could be followed by normal-looking samples and an accepted release without a new session. The loaded axis now latches off in the [Node model](control.py) when the [support check](support.py) fails, including an unexpected released indication before a request. [Regressions](integration.py) include subsequent valid samples, attempted confirmation and the unaffected peer. This requires qualified holding evidence when the session starts. The standalone support model exposes the failure to its caller. It has no physical authority.

## Acquisition age in the support guard

A new sample number could carry an old observation. In the [updated bench](rtl/support_test.cpp), the addf0c4 guard with an unused age port failed the duplicate-acquisition assertion even though the ID advanced. The [revised guard](rtl/support_guard.sv) tracks elapsed clocks from acquisition. It rejects observations before session start, non-advancing capture time, confirmation acquired at or before the release request, and release already present before a request. A 500-clock transport delay now consumes 500 clocks of the freshness window. The new bench passed, including the original timeout and veto cases.

The upstream ingress must supply a coherent, saturating 32-bit age at the sampling edge and detect future timestamps. The guard cannot verify that ingress, prove mechanical holding or remove energy on loss of clock. It remains standalone. The 75977f3 control fixture passed the serial [replay](replay.sh), including byte comparisons of all eight plant tables. The revised standalone support bench ran separately afterward.

## Resolving incomplete switching simulations

The two fast pull-down groups and one late-detector group that lacked solver coverage now have consistent results for both time steps and integration methods. [Retry code](resolve_trip.py) repeats each affected three-run group using equivalent 2, 10 and 5 nF charge representations. These are internal solver units. They do not change physical capacitance. Both 2 and 5 nF completed all nine waveforms. The 10 nF formulation failed three attempts. Original failures remain in the record. The comparison uses every successful result and the same spread and residual limits as before.

| Recovered reverse mask case at 60.3 V | Peak current | Peak switch voltage |
|---|---|---|
| [Fast](evidence/fast-combined.csv), 0.5 µH, 2.2 Ω | 78.71 A | 135.38 V |
| Fast, 0.5 µH, 10 Ω | 85.46 A | 95.47 V |
| [Late detector](evidence/sense-combined.csv), 4 µH, 10 Ω | 71.70 A | 91.42 V |

All 48 groups in each updated table passed the numerical screen. The [updated sensing table](evidence/range-complete.csv) covers all 48 late-detector groups. The extra case changes none of the overrange counts. Retain the original electrical holds. These numerical results still use an ideal source return, omit diode recovery and provide no evidence of hardware survival.

## Independent latch and a stuck clear input

**A held clear could turn the original latch back on.** The earlier analog test supplied a single clean pulse. [Fault injection](manual_veto.py) held clear high at power-up, across a trip, from inside the fault and coincident with recovery. It also applied a 5 ns low bounce after recovery. The original level-sensitive input enabled on startup in three cases and restarted in twelve. These are latch outputs. The downstream command and arm checks are separate.

The candidate adds local memory on each path. The memory charges only with its own healthy input and clear low, discharges while clear is high and discharges faster during a trip. This limits how long a clear can set the latch. In [132 comparisons](evidence/manual-veto.csv), 30, 40 and 60 ns memory time constants prevented all tested unintended resets. They accepted nine intentionally fresh clears. Intact logic and either output stuck permissive were tested at 0.5 and 0.25 ns steps.

Both versions **missed the short pulses** with 2 and 5 ns plateaus. Both latched trips with 12 and 25 ns plateaus. A 15 ns RC crossing half scale takes about 10.4 ns after detection. The simulated event adds 1 ns rise and fall times. There is no physical minimum pulse guarantee. The trial assumes an ideal comparator, normalized logic, no input noise and a functioning supply. A low interval longer than the memory window can still look like a fresh command. Mechanical debounce, startup contact proof, arm separation, stuck output diagnostics and actual trip timing remain mandatory. This candidate is separate from the earlier switching decks and the schematic.

## Capturing short trips

**Speed up the trip path separately from the reset path.** A [second candidate](short_veto.py) leaves the 40 ns clear qualification and normal latch charging path alone. An ideal switch drains each run latch on its own detector assertion. Hypothetical 100, 150 and 250 Ω discharge paths act in parallel with the previous 1 kΩ across 15 pF. This is an electrical target, without a selected device or physical qualification.

In [90 paired trials](evidence/short-veto.csv), all 27 pulse cases with 2, 5 or 12 ns plateaus inhibited and stayed off, including either output stuck permissive. The pulses had 1 ns edges, so even the shortest exceeded the modeled detector threshold for 3 ns. Refined delays from the start of the edge were 1.56, 1.94 and 2.69 ns respectively for the three discharge resistances. The analytical estimate is 0.5 ns plus the parallel RC time constant times ln(2). All nine deliberately narrower pulses (0.4 ns plateau, 0.1 ns edges) still escaped. The tested held-clear, bounce and startup cases remained inhibited. Fresh clear still worked.

This measures latch behavior **after detection**. It does not show that a current sensor or contact front end can see such a pulse. The trial assumes ideal switching, no delay in enabling discharge, no parasitic coupling, a live supply and no common failure. The faster latch has not been credited in branch fault results. Startup contact proof and separate arm still apply.

## Loaded-pair FPGA trial

The [H integration fixture](rtl/loaded_pair.sv) puts one support guard on each channel of the existing current-control pair. This option is selected only in the loaded builds. A live channel can await transfer with all six switches inhibited. Even valid current words cannot turn on a channel until independent release is observed, the decoder indicates an invalid then valid post-release handle, and all five channel words are written and committed after that handshake. Waiting still requires coherent transactions each control epoch. The peer can start independently. A lost handle, torque proof or sensor health inhibits the affected channel. A shared trip inhibits both.

The [bench](rtl/loaded_test.cpp) passed two loaded channels, held handles, a transaction straddling confirmation, independent loss of nine prerequisites, no automatic re-entry, stale support, a malformed commit and a stop with no clock. The [seed 2 timing fixture](evidence/loaded-timing.json) with the recorder reported 130.74 MHz logic timing and a worst multiplier path of 7.911 ns with 12 calibrated segments. It uses 5,226 lookup tables, eight block memories and all 43 synthetic fixture pins. Four dedicated routing warnings remain. The [resource wrapper](rtl/fit.sv) shifts a separate 108-bit observation and trusts external framing. The bench drives the parallel internal interface. Serial transport integrity, input age calculation, actual pinout, clock crossings and external timing are unverified.

An external mechanism must **already be supporting the load**. This trial cannot generate the torque that establishes proof, so an installation relying solely on this same controller to unload a brake cannot use that sequence. The external supervisor owns session issuance, independent inhibition, support application and lease enforcement. The trial has no independent physical power path, no qualified motion after loss of power, and no wider acquisition or feedforward correction.


## Timing after integrating support

After ef9f33e, the unchanged default behavior was resynthesized because the selectable support path changed the source. [Seed 2 default](evidence/handoff-default.json) passed the independent timing checks with 13 calibrated segments per profile. P and H logic estimates were 156.32 and 155.69 MHz, with longest multiplier delays of 7.645 and 7.742 ns. Thirty dedicated routing warnings remained per profile. With optional correction enabled, both nominal-range placements failed independent wire calibration at seed 2. Keep the prior reports as historical results. The separate loaded H trial passed with correction disabled.

Repeating nominal-range correction with seeds 1 through 5 yielded only 7–8 calibration segments on [P](evidence/handoff-P-routes.csv) and 8–9 on [H](evidence/handoff-H-routes.csv). **None of the ten placements qualified.** Each had 30 dedicated routing warnings. The seed 2 reported critical path on each profile traverses the multiplier error detector. A short path can provide too little calibration evidence even when the reported frequency exceeds 43.2 MHz. Preserve the ten-segment threshold and do not carry the earlier successful placements forward.

The H-only [wide acquisition](evidence/handoff-wide.json) and [wide with correction](evidence/handoff-combined.json) passed seed 2 with 20 and 14 calibration segments. Logic estimates were 141.38 and 193.16 MHz. Longest multiplier delays were 7.936 and 7.814 ns. These are separate placement trials. Neither includes the support handshake. A higher logic estimate on one placement does not establish a speed benefit from correction.

A serial [rebuild](replay.sh) passed lint, the two default pair benches, support, loaded pair, event and range tests, and byte comparisons of all eight plant tables. This covers the RTL integrated at ef9f33e. It does not test the Python motion scheduler against live hardware.

## Late motion commands and index reversals

At 244751f the precision scheduler accepted an 8,000 µrad change one microsecond before execution. It counted the entire 4 ms since the last knot, despite holding still through the last control tick. The resulting 16 rad/s setpoint step averaged over one tick exceeded the fixture's 2 rad/s limit eightfold. Even a legal smaller change was interpolated as though it had arrived earlier. [The scheduler](control.py) now uses the later of receipt and the previous knot for both slope checks and interpolation. [Tests](integration.py) cover both signs of position and velocity, exact bounds and one count over, atomic rejection without lease renewal, and a legal late segment starting between ticks. This bounds commanded slopes after the initial setpoint. It does not prove actual joint speed, torque slew or trajectory feasibility.

With the [differential encoder model](feedback.py), 50 consecutive returns to zero with the index absent passed in each direction. The old check measured net displacement from the previous index, which can stay small throughout repeated reversals. A transition into the expected count now requires the index on that acquisition. Both directions pass with the index present and latch a fault on the first omission even with matching absolute angle and a later good pulse. The fixture assumes known phase and a one-count index. Real pulse width, direction-dependent alignment, initial homing and propagation skew remain open.

## Commissioned motion limits

At c44f67b a caller editing its precision profile after packet acceptance changed the resulting request from the 2 A limit to 60 A. Changing the loaded peer's policy in the same way could suppress its support request on loss of feedback. [Axis initialization](control.py) now takes a read-only snapshot of the scalar settings and checks the node and profile addresses, positive finite conversion and rate parameters, current ordering and the representable limit field. [Regressions](integration.py) retain 2 A, report 1,000 counts of 2 mA and request peer support after the external edits. Invalid profiles fail before arming. These checks do not authenticate commissioning or prove that a selected profile matches the installed motor.

## Backlash and overbalance after power loss

A counterbalance sized to support the entire load at one posture can pull the joint **upward** just as hard when gravity torque falls to zero. The [96-case extension](evidence/engagement.csv) tests net torque in both directions, with the initial speed aligned with the unopposed torque. It assumes no electrical assistance. At 20 ms delay, 0.25° additional free play and a 10 ms linear increase to 18 N·m, the following are worst magnitudes across 0, 3 and 9 N·m gravity examples.

| Constant counterbalance | Travel from rest | Travel at 1 rad/s | Direction of largest excursion |
|---|---|---|---|
| 0 N·m | 2.203° | 5.649° | Down |
| 4.5 N·m | 0.918° | 3.209° | Both |
| 6 N·m | 1.240° | 3.820° | Up |
| 9 N·m | 2.203° | 5.649° | Up |

Centering the residual torque with 4.5 N·m helps at rest. Even then the example 1° screen allows just 0.045 rad/s initial speed at either torque extreme. Shortening delay to 5 ms raises that result to 0.552 rad/s. With perfect balance at 12 rad/s, the 20 ms case still travels 63.25°. Neither a delayed brake nor static balance meets a requirement of zero movement after power loss. Prioritize a continuously supported mechanism and characterize both directions before relying on a loaded joint.

[Calculation](engagement.py) assumes 0.2 kg·m², constant net torque at a posture and no friction before engagement. It adds free play **after** the delay, then integrates linearly increasing brake torque until rest or full torque. The remainder uses constant braking. Energy and impulse are checked independently, and zero rise and zero play reproduce the previous model. A blank speed means failure even from rest. This is a sensitivity study. Torque varies with posture over large travels. Contact impact, compliance, reversal, wear, holding capacity and actual safe travel remain unverified.

## Additional timing report check

Repeating nominal correction seed 2 with nextpnr's --detailed-timing-report at 4d2e7e4 produced the same cell, net and critical path data for both profiles. Only the constraints filename setting differed in the placed module. The additional 518 P and 521 H net timing entries give endpoint delays. They cannot simply be counted as individual routed segments. Both calibration failures stand.

## Reset and trip arriving together

**The short-pulse latch could switch itself back on.** A second manual clear rising near a short fault can leave enough stored authorization to recharge the run latch after it has already tripped. This does not require a second rising edge after the fault. In the 100 Ω trip example the run latch drops below half scale after 0.945 ns, yet a 40 pF ready memory with a 50 Ω drain takes 1.320 ns. A 1.12 ns event fits between them.

[Simulated timing sweep](evidence/reset-race.csv) covers a new clear rising 1 ns before, simultaneously with or 0.25 ns after the fault. Both edges take 0.1 ns. The test includes either inhibit output stuck permissive and intact logic. Across 36 original 50 Ω cases, 18 restarted, nine stayed off and nine missed the 0.6 ns pulse. Reducing the ready drain to 15 Ω prevented the 18 restarts but asks for more current.

[Another candidate](manual_veto.py) uses eight times the ready charging resistance and one eighth the capacitance. The nominal qualification interval stays unchanged while the 50 Ω drain clears the smaller memory sooner. [All 27 captured cases](evidence/reset-race8.csv) stayed off, nine narrow pulses still escaped, and [90 earlier short-trip scenarios](evidence/short-veto8.csv) passed their original classifications, including intentional fresh clears. Steps of 40 and 20 ps in the overlap trials agreed with the [two RC calculations](reset_race.py).

This is a timing requirement for an independent latch, not a physical component selection. For the 40 ns candidate, assume ±10% on each resistance and capacitance, thresholds from 0.4 to 0.6 and a 100 Ω trip discharge. Time from latest removal of ready to earliest loss of run is only 0.289 ns with 8 kΩ and 5 pF. Adding 2 pF leaves 0.189 ns. At 7 pF added, ordering reverses. This is insufficient evidence for a physical race-free circuit. Prefer a trip-dominant latch that requires a new low and rising clear after the fault, with specified minimum pulse capture and propagation skew. Retain the independent arm check and manual restart requirement.

## Deadlines between motion ticks

At be89c22, a loaded axis applied a command at 500 µs with a 650 µs expiry. A valid packet for its peer at 650 µs advanced the node clock, yet the expired channel still reported enabled and kept requesting release. Only a later control tick enforced the deadline. The enabled flag also appeared before the support transfer finished.

The [reference scheduler](control.py) now checks each axis on every timed event, including rejected frames, peer traffic and authorization attempts. The timer entry point is poll(now). A missed execution instant, stale support sample, transfer timeout or expired command revokes only that channel and clears its queue and release proof. A clock rollback trips both. Deadlines cannot wrap out of the 64-bit local clock. The [state packet](trace.py) reports motion permission only after transfer confirmation. Diagnostics can read the current epoch without moving the clock or extending a lease.

[Boundary regressions](integration.py) exercise the final valid microsecond and expiry through seven event paths, a missed execution, clock reversal and end-of-range handling. The existing transfer sweep remained identical. A physical implementation still needs a timer independent of incoming traffic and motion updates. This model cannot de-energize a drive if its clock stops.

## Sensor dropout during stop proof

On the earlier pair, a missing sensor invalidated proof after leaving inhibit. The stop memory could still accumulate while either feedback input was invalid. A dropout during contact release followed by simultaneous recovery of feedback and permission allowed a subsequent clear and arm without a new healthy contact test. The [bench](rtl/bench.cpp) reproduced this on the P build at fe3ad8a. The assertion that both axes remain inactive failed.

The [pair](rtl/pair.sv) now requires both feedback inputs to accumulate or retain proof inside the inhibited interval. Six injected failures cover each feedback input during joint contact assertion, skewed release and the last inhibited cycle. Reasserting both contacts with healthy feedback still permits normal manual startup. This concerns startup authorization. A single channel feedback failure in operation still stops that axis independently. Lint, P and H pair benches, loaded pair, and wide H with all 864 recorded plant rows passed. Physical sensor diagnostics and independent inhibition remain open.

[Rebuilt fixtures](evidence/sensor-routes.json) at d85362d used seed 2 and the same 43.2 MHz internal check. Six passed both logic and multiplier checks. Frequencies are router estimates for logic alone. Each passed multiplier path also had to fit the 23.15 ns budget independently.

| Fixture | Logic MHz | Calibrated segments | Slower multiplier ns | Warnings |
|---|---|---|---|---|
| P default | 122.47 | 18 | 7.674 | 27 |
| H default | 132.84 | 20 | 7.909 | 27 |
| H support | 126.02 | 13 | 8.105 | 4 |
| H wide | 126.28 | 20 | 7.841 | 25 |
| H wide with correction | 189.72 | 20 | 7.629 | 25 |
| P with correction | 197.24 | 18 | 7.965 | 27 |
| H with correction | 181.16 | 7 | unverified | 27 |

The last row fails the ten-segment calibration floor. Retain dedicated routing warnings, prior failures and all external timing holds. Correction stays disabled.

[Full replay](evidence/sensor-replay.json) with the interlock and the 0792b9f test sources passed all 15 serial steps. All eight plant tables and the separate first-40-cycle run matched 24,816 saved rows byte for byte. This checks that valid startup still admits the same motion. It also reproduces the old correction overshoot.

## Preserve fault data across invalid samples

At 06c8a5a the Python recorder raised a packing exception on an out-of-range position and lost the first cause. A second test asked for one record, then pushed another before reading the first chunk. That read silently grew to two records. A mutable diagnostic buffer could also change between fragments, and the receiver accepted an earlier timestamp after timeout.

[Recorder](trace.py) now retains the first valid timestamp and cause independently of invalid payloads, counts rejected observations as gaps and pins the next 50 valid post-trigger records. Time must increase. A malformed cause or timestamp counts as a gap without claiming an event time. The [integration tests](integration.py) verify the original 6,400-byte capture, 350 gaps, seven gaps in a shorter fault case, overflow and duplicate captures. Readback bounds total records and checks strictly increasing timestamps. This model counts rejected submissions. It cannot detect every absent acquisition.

[Service](service.py) and event chunks snapshot their bytes when requested. A backward clock, expired read, excessive retries or completed request now closes that read. These changes concern the offline software. They do not provide physical nonvolatile storage, transport authentication or control authority.

## Calibration recovery across slot order

A torn update at 241220d erased the only usable record when the two simulated flash pages had been restored in reverse order. The writer chose the target by version parity. It now writes opposite the actual current page. Two different valid records with the same generation previously selected one by list order. [Store](control.py) now returns no calibration and rejects updates until that ambiguity is resolved. Identical duplicates can still advance.

[Regression cases](integration.py) cover the swapped-page interruption, matching and conflicting replicas, immutable provisioning identity, Boolean versus integer identities and an invalid commit indicator. These checks model atomic page selection and recovery. They cannot establish real flash behavior during power loss or authenticate records.

## Holding an already detected fault

A [clock-free simulation](trip_hold.py) keeps the immediate raw trip in each path. A separate local capacitor charges during that path's trip and discharges more slowly. It can delay release of the inhibit. This gives the manual clear memory time to drain. No new pulse is issued to the power stage.

The 1.12 ns detected event with a 0.5 ns charge and 50 ns discharge time constant kept the inhibit active for about 30.15 ns. The nine second-clear collisions stayed off, including either output stuck permissive. All nine restarted without extension. All nine also restarted with a 2 ns charge time constant because the capacitor never reached threshold. With 47 pF ready memory the 0.5 ns example caught the 0.4 and 0.6 ns tests. A 1 ns charge time missed both. Startup with clear held stayed off, and fresh clears worked in the tested cases.

The [initial 78 comparisons](evidence/hold-initial.csv) missed the 0.18 ns duration tolerance by reporting up to 1.378 ns error. The [repeat](evidence/hold-refined.csv) pins integration points 0.1 ps on either side of each detector crossing and tightens relative tolerance to 10⁻⁵. The 40 and 20 ps maximum steps now agree with the analytical outcomes, with worst duration error 0.033 ns or less. The derivation adds the time for the peak voltage to decay to half scale only if the trip charged the memory above half.

This illustrates a pulse-capture requirement. There is no evidence a physical detector sees such a short event. Switch, comparator and parasitic delays, threshold spread, power failure and independent implementation remain unresolved. No faster physical protection is credited.

## Rejected group commands still consume clock time

At 07dca8f a simulated group command failed at 1,000 µs because a receipt was missing. Both queues stopped, but the software clock could stay at zero. After a manual test the node accepted an arm timestamp of 1 µs. The [group barrier](epochs.py) now polls every known member before any validation can short-circuit. Cases with a missing receipt, an invalid member, one clock ahead of its peers and a stale packet reject rearming in the past. This fixes the local clock invariant. It cannot guarantee simultaneous motion if the last packet is lost on a real network.

## Detector skew and added capacitance

**The pulse extension can still restart.** The [timing envelope](evidence/hold-budget.csv) includes ±10% resistance and capacitance, normalized thresholds of 0.4–0.6, 7 pF additional ready memory loading, and up to 5 pF loading of the 1 pF extension capacitor. Starting at full charge requires 1.512 ns for run and 2.448 ns for ready to fall to the low threshold in the slowest examples. The calculation charges the extension at the slowest rate and discharges at the fastest, allowing for 0 or 0.2 ns lost at the leading edge. This yields a sufficient pulse width under those assumptions.

[36 paired simulations](evidence/hold-loaded.csv) use the actual 2.1 pF extension, a 0.6 threshold, 0.2 ns lost at onset, 45 kΩ discharge, 51 pF ready and nominal latch resistors. A 1.12 ns fault restarted all three 500 Ω cases at the high resistance corner, including each single stuck output. The 250 Ω examples stayed off there but missed 0.4 and 0.6 ns events. Even 100 Ω missed 0.4 ns. Analytical and simulated durations differed by at most 0.069 ns. Lower charging resistance demands higher peak drive. No assumption here establishes physical speed or acceptable driver loading. Keep the independent protection hold.

## Consume a manual clear before exposing permission

[This trial](consume.py) changes both independent paths. Charge the authorization memory only while the internal run latch is low. Discharge it once the latch sets, even if no fault is present. Allow the output only when run is high and remaining authorization is below one quarter of full scale. With the 500 Ω extension example under load, this removes the stored clear that previously restarted the circuit when a second clear rose near the 1.12 ns trip.

In [66 cases](evidence/consume.csv), 39 stayed off, six required and accepted the intentional fresh clear, and 21 missed short trips. The first check predicted that a 0.6 ns pulse would be missed in every active state. At 218 ns, only 17.55 ns after the initial clear crossed threshold, the run memory had reached about 69% of full charge. That pulse drove it below half. The revised analytical test calculates the charge at arrival. A fully charged latch still misses the same pulse.

**Test the first clear separately.** Before the output becomes active, stored authorization can still start it after a pulse. Inject a fault 0, 1, 5, 9, 11 or 12 ns after the clear threshold, without another edge. Count any later enable as a failure. In the [initial comparison](evidence/entry-initial.csv) the 40 and 20 ps runs disagreed on three 0.4 ns cases at 11 ns. Moving the fault by only 10 ps changes the predicted ordering there. Retain that sensitivity as an open physical limit.

The [10 and 5 ps repeat](evidence/entry-fine.csv) matched the charge calculation in all 72 cases. In 21 cases permission appeared after the event without another clear. The 500 Ω alternative still failed at 1.12 ns when the fault and first clear coincided. The 250 Ω alternative caught all six 1.12 ns cases but failed four at 0.6 ns. Even 100 Ω failed four at 0.4 ns. These are normalized events at detector output. A real implementation must define and validate the shortest credible event, including what happens before the driver is enabled. Keep an independent arm and inhibit requirement.

## Measure and retain overrange during loaded operation

A [combined H candidate](rtl/wide_loaded.sv) joins wider acquisition to the two load-transfer guards, with experimental voltage correction off. The ±165 A converter scale remains provisional. Only the six phase-current slots change scale. A value outside the controller's ±80 A domain immediately withdraws that channel's feedback permission and release request. Its peer retains its own permission. No extra current is authorized.

The fixture stores the first excessive raw code, input address and whether the proposed ±3 V amplifier swing was exceeded. Only reset erases this volatile record. Clearing the separate event history or overwriting the slot cannot replace it. [Parallel tests](rtl/loaded_test.cpp) check phase mapping, input boundaries, active faults and dropped support. [Serial tests](rtl/wide_fit_test.cpp) exercise 24 injected readings and a full simulated transfer with both motors switching. A −18,000 count input on the second axis, about −90.64 A at the assumed scale, inhibited that axis while leaving its peer live. The event code 0x48 recorded loss of the second axis and a support trip. After the 50 post-trigger records completed, clearing the frozen event history left the raw code readable and both motors off. Removing shared permission without a clock suppressed both gate vectors and both release requests.

In this [separate generated fixture](wide_fit.py), bit 14 of the diagnostic address selects the raw capture. Bit 0 selects raw code when clear and status when set. Status bits 0–3 hold the input address, bit 4 marks capture, and bit 5 flags amplifier overrange. The [seed 2 placement](evidence/wide-loaded-seed2.json) used 5,412 lookup tables, eight block memories and 43 synthetic pins. It reported 126.36 MHz logic timing, 16 calibrated segments and a 7.725 ns slowest multiplier path. [Four of five placements](evidence/wide-loaded-routes.csv) passed the internal timing screen at 43.2 MHz. Seed 5 had only eight calibrated routes against a minimum of ten. All five had six dedicated routing warnings. A shell edit interrupted the first build script after routing. A full rerun with the finished script reproduced the timing report byte for byte.

This reports a sample only if acquired and submitted while the channel is live. A fast fault may never reach the recorder. No result establishes real ADC timing, asynchronous fault capture, serial framing, physical isolation or power-loss support. The external mechanism must still carry the load before transfer.

## Receiver threshold and the shortest trip

**The time above the receiver threshold matters.** A 1.125 ns trip at half amplitude can leave only 0.750 ns at a 70% threshold. In the [loaded latch simulations](evidence/receiver.csv), even 100 Ω with 5 pF of added loading missed that event while running and allowed startup when it coincided with the first clear. Moving the threshold back to 60% caught it in both cases. The apparent margin depends on edge shape.

The [TI TLV3603 data sheet, Rev E, pp. 7–9](https://www.ti.com/lit/ds/symlink/tlv3603.pdf#page=8) lists a 1.25 ns input example with output width at 90% of input width, at 50 mV overdrive and underdrive. It also lists 0.75 ns rise and fall times between 10% and 90%. Combine these for a sensitivity test only. Use linear 0.9375 ns full edges, a 1.125 ns width at half amplitude, and a receiver at 50%, 60% or 70% of amplitude. Retain the 0.2 ns leading-edge loss before extension starts. The 10× detector example gives 5 mV/A, so the 50 mV condition corresponds to 10 A of overdrive. A barely crossed threshold may produce a much shorter event or none. The device's own latch has a listed 7.2 ns hold time. Simply feeding the output back to that input cannot establish capture.

[The trial](receiver.py) starts from 65e5f2c with the clear consumption interlock. It compares a simultaneous first clear and a trip while running, varying nominal charging resistance and additional capacitance. Both 20 and 10 ps maximum steps matched the analytical classifications in 72 comparisons. The largest duration discrepancy was under 0.033 ns. Of 18 per resistance, 75 Ω inhibited in 18, 100 Ω in 16, 250 Ω in nine and 500 Ω in three. Changing resistance drives current cost. A full 3.3 V step across 75 Ω at −10% would initially demand 48.9 mA from an ideal source. The normalized switch assumes an independent buffer and ignores supply droop.

**Prefer limiting the load on the pulse memory first.** For a concrete timing comparison, [TI SN74LVC1G74 Rev G, §6.6–6.7](https://www.ti.com/lit/ds/symlink/sn74lvc1g74.pdf#page=7) requires at least 2.7 ns of low clear at 3.3 V, with up to 7.9 ns from clear to output over the wider temperature range. Its asynchronous clear would correspond to a **trip**, the opposite of the operator's clear. The [drive calculation](evidence/receiver-drive.csv) tests these as separate pulse targets. The longer target explores keeping a direct veto until the stored one takes over, with zero path mismatch. At the 70% threshold and 1.125 ns width, reducing added loading from 5 to 2 pF increases the maximum nominal charge resistance for 7.9 ns from 85.6 to 160.6 Ω. The corresponding initial current estimates fall from 42.9 to 22.8 mA. Keep the logic input off the memory capacitor. Its own listed typical input capacitance is 5 pF.

[Try 100 Ω and 2 pF added loading](evidence/receiver-guard.csv) on the extension path in simulation. Shorten the half-amplitude pulse to 1.0 ns, retain the 70% receiver threshold and leave 0.625 ns above threshold. The hold calculation gives at least 23.04 ns within the assumed bounds. The loaded simulation gives about 24.6 ns. Across 33 paired cases including either output stuck permissive, all 18 first-clear injections remained off, nine later trips inhibited, three startup-high tests stayed off and three fresh manual resets succeeded. The 100 Ω example could demand 36.7 mA at the low resistance corner.

Keep this as a **design target only**. No flip-flop, buffer or comparator is implemented by this simulation. Real qualification requires pulse shape at the receiving pin, minimum overdrive, detector common-mode recovery, relative path delay, power sequencing, reset recovery before the next edge and loading across temperature. The test says nothing about pulses the comparator fails to emit, a common failure of both paths or survival of the original switching fault.

## Receive buffers during coordinated motion

At 9050990 a two-node barrier reported success with the first command queued for 500 µs and the second for 1,000 µs. Both packets initially agreed. During dispatch to the first node, the test reused the second receive buffer for a later valid command. In a separate [fault injection](integration.py), changing the effort field immediately after reading the checksum let a 5,000 µN·m command enter the queue as zero.

The [barrier](epochs.py) now snapshots membership and all packet bytes before comparing execution times and dispatching. The [node](control.py) and [host](host.py) parse only owned immutable bytes from plain byte buffers. A replaced buffer and a replaced list entry both leave the group at 500 µs. The encoder also rejects absolute times outside the unsigned 64-bit clock before reducing them to wire time. The ordinary 32-bit rollover case still passes. A hardware producer must finish writing each packet before handing it over. There is no claim of distributed atomic delivery or authentication.
