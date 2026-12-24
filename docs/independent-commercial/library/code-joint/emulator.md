# Desk review: the emulated drive (level 0) of the virtual joint

**Verdict: the motor, gear and brake equations are right. The time between "the program decides" and "the motor feels it" is wrong: it is zero.** Stopping distances hardly depend on that. Peak currents in electrical faults do, and level 0 shows them too low. Restarted drives are also not a fair copy: they come back without their settings.

No bug found here changes "same outcome in 52 of 52 fault runs". Two weaken what that sentence can be used for (bugs 1 and 5).

Written 2026-12-23 by reading code. **Nothing was run.** Every number from the project is our simulation. Nothing here is measured on hardware.

**Read completely:** `joint.rs`, `motor.rs`, `chip.py`. **Read in part:** `core.py`, `levels.py`, `level1.py`, `contract.py`, `data.py`, the emulator's `soc.rs` and `machine.rs`, `bench/plant.hpp`, the moteus control interrupt, the joint image patch.

## Words

- **Level 0:** the compiled moteus program, run on a model of its processor. **Level 1:** the same source compiled for a PC.
- **PWM period:** the 50 µs in which the transistors switch on and off once, at 20 kHz.
- **Control step:** the piece of program that runs once a period. It reads the currents, then writes the next voltage.
- **Load point:** the moment the timer takes over a newly written voltage. moteus has two in each period, half a period apart.
- **Rig time:** the clock of `core.py`, which moves the arm and the boards.

## Suspected bugs, worst first

### 1. The motor reacts to a decision before the program has made it

- **Where:** `soc.rs`, `tick()` and `step_motor()` (lines 992-1048 and about 1440-1452 of the emulator copy), timed by `joint.rs:44-47`. The motor is ours, the call is the maker's.
- **What it does:** at each current sample, the motor is moved 50 µs in one go, using the voltage and the on/off pin as they are at that moment. What the program decides from sample *n* therefore acts from sample *n* itself.
- **What it should do:** a new voltage acts from the next load point after it is written. The off pin acts when it is written, roughly 19 to 27 µs after the sample (3,196 to 4,560 clock cycles at 170 per µs).
- **Known upstream, not stated here:** the emulator's README, section 3, says its motor model applies the voltage "at the top of the count regardless". `SPEC.md` lists missing ripple and dead time, but not this.
- **By hand, full voltage fault on `short`:** winding 0.02946 ohm at 50 °C, 9.9 µH, so the time constant is 336 µs. Full voltage is 0.95 × 37.8 / 1.732 = 20.7 V, which would end at 704 A. Start near 12 A. After one period: 704 − 692 × e^(−50/336) = 108 A. The stored result is **103 A** (the supply sags a little). So the motor was driven for exactly one period, and off at the very sample that noticed.
- **Corrected by hand:** another 22 µs at full voltage gives 704 − 601 × e^(−22/336) = **about 140 A**.
- **What moves:** `peak_a` in `image/results/levels.json`. "Full voltage" 103 → about 140 A. "Voltage rules off" 240 → about 270 A. Level 1 says 251 and 293 A for the same two. The rest of that gap has another cause, not found here. A likely part is that level 1 starts the fault through the program's output and level 0 at the motor.
- **What does not move:** distances. 25 µs at 1.3 rad/s and 0.4 m is 0.013 mm.
- **Confidence: high** that the delay is missing (code, upstream README and hand sum agree). Medium on the corrected amps.

### 2. The joint image may write its voltage too late for the load point that level 1 assumes

- **Where:** `adapters/moteus/adapter.cc:117-118` fixes the program's time at 3,316 cycles. Level 0 hides the question because of bug 1.
- **What it does:** level 1 uses one half period of delay (4,250 cycles at 20 kHz), because 3,316 is less than 4,250.
- **Why that is doubtful:** the joint image is longer. The middle control step is 4,554 to 4,566 cycles, against 3,363 for stock (`levels.json`). With the "asked" rule switched off it is 3,686. So that rule costs about 870 cycles, and the patch calls it **before** `ISR_DoControl`, which writes the voltage.
- **By hand:** stock n1 at 20 kHz writes 3,196 to 3,809 cycles after the sample (emulator README). Add 870: **4,066 to 4,679**. Our other checks add at most 320 more, partly after the write. The load point is at 4,250. The write lands on either side of it.
- **Effect if late:** mean delay from sample to voltage is 25 µs at level 0, 50 µs at level 1 and 75 µs in truth. At the 600 Hz current loop that is 5.4, 10.8 and 16.2 degrees of lag. The loop has less reserve than either level shows, and the delay may jump between two values from step to step.
- **What moves:** nothing published yet. It bears on "the joint image runs at 20 kHz" and on any claim about current-loop quietness with the "asked" rule on.
- **Confidence: medium.** The cycle counts are the emulator's, and nobody logged the moment of the write in this image. **This is the most useful thing to check.**

### 3. After a restart the drive has factory settings

- **Where:** `joint.rs:32` and `:41` send settings with `conf set` only. `machine.rs:407-436` keeps flash over a restart and builds a new processor.
- **What it does:** `conf set` changes working memory, not flash. After a watchdog restart or a reset pulse, the program starts with no pole count, no health or stop wire, no permission rule and the x1's factory rate.
- **What it should do:** a real drive would have its settings saved.
- **Example:** frozen program, drive alone: the drive answers with code 63 ("restarted by a watchdog") after 8 ms. That part is fair, because the code does not come from a setting. But whether the drive then stays quiet, or runs again after a stop and a new order, cannot be shown: this drive no longer knows its motor.
- **What moves:** no published distance, because the board holds the drive in reset 3.5 ms after a freeze. It would make every future recovery test at level 0 look safer than it is.
- **Confidence: high** for the code path, medium for the exact state after the restart.

### 4. The health wire can never come back after any restart

- **Where:** `joint.rs:103`: `if resets == 0 { edge = ... }`. `resets` counts all restarts since the start.
- **What it does:** after the first restart, no pulse is ever reported again, even from a healthy drive.
- **What it should do:** ignore only the one false edge made by the restart itself.
- **Example:** board pulses reset at 1.000 s, drive boots and pulses at 1.200 s. Level 0 still reports the last edge before 1.000 s, for ever.
- **What moves:** nothing published. A recovery test would fail for a wrong reason. This fails to the safe side.
- **Confidence: high.**

### 5. Level 0 quietly drops some of a machine's hidden differences

- **Where:** `chip.py:50-66` (`ChipDrive.__init__`). Only `r_err`, `kt_err` and `current_bw_hz` are read from `config`.
- **What it does:** `data.heavy(unit=...)` also draws an electrical angle error (`elec_offset_err_rad`, 0.05 rad typical) and a start angle (`theta_e0_rad`). Neither is used, and neither is refused. `seed` is accepted and ignored. Current noise is 0.
- **What it should do:** use them, or raise an error.
- **By hand:** an angle error of 0.15 rad (three times typical) loses 1 − cos 0.15 = 1.1 % of torque. At 13.7 A it also puts 13.7 × sin 0.15 = 2.0 A into the winding where it makes no torque.
- **What moves:** "0 of 14 healthy runs stopped" at level 0 was won by drives with a perfect angle and silent sensors. It is weaker evidence than the same line at level 1. Expected change in distances: well under 1 mm.
- **Confidence: high** that they are dropped, medium that the effect is small.

### 6. "Current limit lost" may change more than the limit

- **Where:** `joint.rs:62-67`; `chip.py`, `inject('limit_lost')`.
- **What it does:** it scans 128 kB of memory and multiplies **every** word equal to the limit (60.0 for the heavy joint) by 100. The caller checks only that at least one was found, and does not store how many. Level 1 changes exactly one setting (`doors.h`, `joint_limit`).
- **What it should do:** change one known address, or record the count and refuse more than the known copies.
- **What moves:** the rows "current limit lost, wild order". In `levels.json` the levels disagree: code 68 after 1.3 ms and 137 A at level 0, code 75 after 0.65 ms and 193 A at level 1. This, or bug 1, may be why.
- **Confidence: medium** for the risk, low that it explains the gap. The count is printed by the program but not in any result I found.

### 7. When a fault falls between two 50 µs marks, the gear torque arrives in one lump

- **Where:** `joint.rs` (motor steps 25 µs after each mark) with `chip.py:80-85`, `advance()` (`s[0] / h`).
- **What it does:** `core.py` cuts a step at the moment of a fault. One part then holds the whole 50 µs of motor motion and the other none.
- **Example:** fault 30 µs after a mark, gear torque 17.3 N.m. First part: 17.3 × 50 / 30 = 28.8 N.m. Second part: 0. The worst case is twice the torque.
- **Why it hardly matters:** the push (torque × time) is right, 865 µN.m.s in both cases. The arm's angle is off by less than 0.1 µrad.
- **What moves:** only a force sensor reading taken in that very part. The force sensor stops nothing in the present board, so no result moves. It would matter as soon as a force rule is added, because the glitch comes exactly at the fault.
- **Confidence: high.**

### 8. Two rules for "the processor is dead"

- **Where:** `joint.rs:79`: under 8 V **on the branch**. Level 1 (`studies/capstone/joint.hpp:96`): under 5 V **on the drive's own capacitor**.
- **What it should do:** both use the drive's own capacitor and one threshold with a source. The 8 V is marked as assumed.
- **Example:** cut the drive's own supply wire. The branch stays at 37.8 V, so level 0 would keep the program alive for ever. Level 0 refuses that fault today, so nothing published moves.
- **Also:** neither the program nor the gate chip draws any current, so a cut-off drive with its motor off never runs down.
- **Confidence: high** for the code, low importance.

## Hidden assumptions

- **All transistors off means zero current at once.** By hand, 103 A in 9.9 µH dies in very roughly 40 µs through the diodes. The missed push changes rotor speed by about 0.3 rad/s, or 0.02 rad/s at the joint. Harmless.
- **The transistors stay at 30 °C** (`joint.rs:36`, fixed reading). The drive never throttles for heat at level 0.
- **No voltage loss in the bridge, no ripple, no dead time.** Stated in `SPEC.md`.
- **The drive has been awake 0.1 s** (2,000 control steps) before rig time zero, with its zero-current reading already taken at a perfect zero.
- **The magnet angle is perfect** and is read at the same instant as the current.
- **The wrong-voltage fault still obeys "all off".** A shorted transistor would not. This fault says nothing about shorts.
- **Friction, brake law and motor data are shared with level 1.** The file says so. Agreement between levels cannot test them.
- **Could a real controller know what this one knows?** I found no leak. The program sees only its pins, converters, encoder and bus. `truth()` is used by the trace. One caution: the drive is told inductance and pole count exactly, resistance and torque constant with an error.

## Checked and right

| Item | How checked |
|---|---|
| Three-phase to rotor-frame conversion, signs and the factor 2/3 | Put id, iq through the current formula and back. Power is 1.5 (vd id + vq iq), copper 1.5 R i², stored 0.75 L i² |
| Torque and back-voltage use the same magnet strength | 1.5 × pole pairs × speed × flux × iq = kt × iq × speed, also with the high-current loss of torque |
| Gear side | Spring twist is rotor / 15 − joint. Torque on the rotor is gear / 15. Positive lifts at both ends |
| Friction side | Gear friction is divided by 15, the brake is not. The brake is on the motor shaft, so 4 N.m there is 60 N.m at the joint |
| Friction law | Same formula and constants as `bench/plant.hpp`, line by line |
| Brake release at the start | The settling brake (1,000 N.m) drops to 4 N.m. The rotor then slips 1.15 / 2000 = 0.6 mrad, or 0.015 mm at the hand |
| Capacitor behind its wire | Exact for a steady current. Its time constant is 0.01 ohm × 1.2 mF = 12 µs, and the step is 2 µs |
| Off energy | 60 A holds 0.027 J, which lifts 1.2 mF from 37.8 to 38.4 V. Booked once, in the right place |
| Energy accounts | Positions in the answer line match `chip.py` (12 values, 7 sums, 4 stores). Unexplained energy is at most 0.004 % in the rows I read |
| Bus messages | Register numbers and widths agree with the maker's list. Turns and radians are converted once each way |
| No diodes conducting while off | They would need a motor speed of 37.8 / (1.155 × 0.083) = 394 rad/s, or 26 rad/s at the joint. Not true once the supply is gone, but then the voltage is tiny too |
| Random numbers | Level 0 draws none, so nothing is shared by mistake |

## A test for each bug

1. **Delay.** Clamp the rotor and order a current step. Log sample time, write time and the first change of current. Pass: the change starts at the next load point after the write. Second case: full voltage, with a peak within 10 % of the hand sum.
2. **Load point.** See the card below.
3. **Restart.** Pulse the reset, wait 0.5 s, read back pole count and wire settings. Pass: same as before.
4. **Health wire.** After that pulse, send stop, then a normal order. Pass: new edges are reported within a few ms of the motor starting.
5. **Dropped values.** Give `ChipDrive` a machine with a 0.2 rad angle error. Pass: more current for the same load, or a clear refusal.
6. **Memory.** Print the number of words changed. Pass: it equals the number of known copies.
7. **Lump.** Place a harmless event 30 µs after a mark. Pass: reported gear torque stays within 5 % of its neighbours.
8. **Dead processor.** Let only the drive's own capacitor fall. Pass: both levels die at the same voltage.

## Experiment card: when does the joint image write its voltage?

- **Question:** how many clock cycles after the current sample does the joint image write its three voltages, at 20 kHz?
- **Why:** past 4,250 cycles the loop has 25 µs more delay than level 1 assumes. The image could need a slower rate, or its new rule moved behind the write.
- **Method:** the emulator can already log these writes (`ccr_log` in `soc.rs`). Log 2,000 control steps while holding and while moving, with the "asked" rule on and off.
- **Expected by hand:** 4,066 to 4,679 with the rule on, 3,200 to 4,160 with it off.
- **Would change our minds:** all writes under about 4,150 with the rule on. Then bug 2 is closed.
- **Load:** light, one short emulator run. **Priority: high.**

## Findings for other pages

| Claim | Value | Source | Type | Confidence | Affects |
|---|---|---|---|---|---|
| Level 0 has no delay from decision to motor | 0 µs, should be about 19 to 50 | `soc.rs` `step_motor`; emulator README section 3 | code reading | high | `joint/SPEC.md`, "Known limits" |
| Level 0 peak current in a full-voltage fault is too low | 103 A stored, about 140 A by hand, 251 A at level 1 | `image/results/levels.json` | our simulation and estimate | medium | `levels.json` |
| The joint image's voltage write is close to the load point | 4,066 to 4,679 against 4,250 cycles | `levels.json` `cycles`; `joint.patch`; emulator README | estimate | medium | `image/settings.py`, 20 kHz choice |
| Level 0 machines have no angle error and no noise | 0 instead of 0.05 rad typical | `chip.py` | code reading | high | [VIRTUALJOINT.md](../../topics/VIRTUALJOINT.md), "Does the fast version tell the truth?" |

I searched the topic pages for the level 0 peak currents and found none quoted, so no published sentence needs an amps correction today.
