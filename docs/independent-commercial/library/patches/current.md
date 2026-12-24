# The current check is sound at 2 times. The two voltage-type rules need five repairs before a motor runs with them

> **Corrected 2026-12-23** after [the review](REVIEW.md), [SECOND](SECOND.md) and the [citation audit](../audit/patches.md). One NaN blinds only the voltage rule. The hot-winding figure is 4.4 V. Room matters only with the "asked" rule off. [REPORT](REPORT.md) counts where the pages differ.

**Keep the current check, set to 2 times, on x1 with a 60 A limit.** Line by line, its units, signs, overflow and start values are right. We found one reporting gap, and nothing that makes it blind in silence at that setting.

**Do not run the voltage rule or the "asked" rule on a motor yet.** The arithmetic is right. The code around it is not finished:

1. **They probably make the drive slower to act at 20 kHz.** They cost about 870 processor cycles before the new voltage is written. By our estimate the write then misses its deadline by about 100 cycles, and the voltage acts 25 µs later. None of our joint simulations at 20 kHz contains that delay.
2. **One "not a number" blinds the voltage rule without a word.** A single bad torque order can cause it. The "asked" rule should still trip after about 13 steps.
3. **They do nothing in the mode `kStayWithinBounds`,** and they judge a loop that is not running in two of the four timeout modes.
4. **"Room for a hot winding" can halve what the voltage rule sees at rest,** and the recommended motor does not need it for heat alone.
5. **Loading the hot-winding patch over the earlier one switches both rules off,** because the saved settings are thrown away.

**A ratio of 1.5 is wrong for a reason our pages do not give.** The maker limits two parts of the current one by one. Together they may reach 1.41 times the limit in a healthy drive.

Everything here is reading and hand arithmetic, done on 2026-12-23. Nothing was compiled, run or measured. Our simulation numbers are quoted from stored results.

## Terms

- **d and q:** the drive splits the motor current into two parts. q makes torque. d strengthens or weakens the magnet's field.
- **Current check:** fault 68, `ext_current`. It compares raw converter numbers with a limit.
- **"Asked" rule:** fault 74, `ext_asked.error_A`. It compares the current with a model of the maker's current loop.
- **Voltage rule:** fault 75, `ext_asked.error_V`. The voltage the program believes it puts out must explain the current.
- **Room:** `ext_asked.error_ohm`, the hot-winding addition. The limit of the voltage rule grows with current times resistance.
- **Unexplained voltage:** what the voltage rule compares with its limit.
- **NaN:** "not a number", a special value. Every comparison with it is false.
- **Half period:** half of one switching cycle. At 20 kHz it is 25 µs, or 4,250 processor cycles. New voltages take effect only at its ends.
- **Magnet's voltage:** what the turning motor makes by itself.

Short names for files: **check** is `studies/currentcheck/patches/0004-current-check.patch`. **weak** is `studies/weakout/patches/0006-asked-and-voltage.patch`. **hot** is `joint/image/patches/0007-room-for-a-hot-winding.patch`. **control** is the maker's `fw/bldc_servo_control.h` and **servo** is `fw/bldc_servo.cc`, both at `dfd74db`. All are under `independent/commercial/`. A number after a name is a line in that file.

## What it would change in our design

| Change | Why | Size |
|---|---|---|
| Work out rules 74 and 75 **after** the new voltage is written | Finding 1 | Small. It needs a copy of last step's values, and a trip must then open the gates itself |
| Until then, run the joint image at 15 kHz, or leave 74 and 75 off | Finding 1 | A setting |
| Turn each comparison round: stop **unless** the error is proven small | Finding 2 | Two lines |
| Ask "is the current loop running?" with the maker's own `current_control()` | Findings 3 and 4 | One line, plus the fixed-voltage cases |
| Start with room 0 on the M8325s joint. Choose limit and room together later | Finding 5 | A setting |
| Refuse to arm on inductance 0, negative or non-finite settings | Finding 7 | A few lines |
| Read all `ext_` settings back at every start | Finding 6 | Robot computer |
| Write "2 times, because d and q add up" next to the setting | Finding 8 | Text |

The first change has a price. A trip would act up to one voltage update later, 50 µs at 20 kHz.

## Findings

### 1. At 20 kHz the rules probably push the new voltage past its deadline

**Claim.** With the joint image, the new voltage is written after the middle of the switching cycle. It then acts at the next end, 25 µs later than with the maker's program.

**Numbers.**

| Image, x1, 20 kHz, stored result | Cycles in a control step, middle value |
|---|---:|
| Maker's program | 3,363 |
| Joint image, rules 74 and 75 off (one run, planted fault) | 3,686 |
| Joint image, all rules on, healthy | 4,561 |

- The two rules cost 4,561 − 3,686 = **875 cycles, or 5.1 µs** at 170 MHz.
- The write comes before the end of the step. In the earlier full image on x1 the gap was 4,285 − 4,075 = 210 cycles (15 kHz, holding position).
- So the write is near 4,561 − 210 = **4,351 cycles**. The deadline is **4,250**.
- Without the two rules it is near 3,476, which is in time.

**Source.** `joint/image/results/levels.json` (`cycles`, job `short`); `studies/image/results/timing.json` (`duty_write_after_sample`, x1, position hold); call before `ISR_DoControl` at weak 36; loading at both ends in `emulator/README.md:122-142`.

**Type.** Our simulation of processor time, then an estimate. **Confidence: medium.** The 210 cycles come from another image, and the margin is only about 100 cycles. The write itself was not logged for this image.

**Why the simulations miss it.** The level 1 adapter always uses 3,316 cycles (`adapters/moteus/adapter.cc:117-118`). That gives one half period at 20 kHz. The emulator README says the maker's motor model does not show the difference either.

**Affects:** [virtual joint](../../topics/VIRTUALJOINT.md), [weak wrong voltage](../../topics/WEAKOUT.md), [package](../../topics/PACKAGE.md).

**What the delay does to the voltage rule.** The rule assumes that the last two voltages share the time between two readings equally (weak 185-190). With the later write only the older one acts. A turning motor then shows an unexplained voltage of about: voltage × electrical speed × half a step.

- Joint at its design speed of 12 rad/s: 12 × 15 × 20 pole pairs = 3,600 electrical rad/s.
- Magnet's voltage: 3,600 × 0.083 / (1.5 × 20) = 9.96 V. With 27 A through a hot winding (0.0351 Ω) the total is about 10.9 V.
- Unexplained: 10.9 × 3,600 × 25 µs = **0.98 V**.
- Limit there: 1.7 + 0.05 × 9.96 = **2.20 V**. So 45% of it is gone in a healthy drive.

At c1's 30 kHz the later write is normal already with the maker's program, so there the rule's picture of time is always half a step wrong.

### 2. One NaN blinds rule 75 until the motor is stopped

**Claim.** After a NaN torque order rule 75 stays silent. Rule 74 should trip after about 13 steps, 0.65 ms at 20 kHz, because its model runs to the voltage limit ([REVIEW](REVIEW.md), D). A NaN speed or a zero inductance silences both.

- The smoothed values are fed from themselves (weak 192), so a NaN stays in them. Only `Reset()` clears it, and that runs only outside the four listed modes.
- The tests are written "error greater than limit" (weak 183, 197). With NaN that is false, which means "fine".
- The room patch adds one more value that can hold a NaN (hot, `amps_`).

**How a NaN gets in.** The maker reads the most negative integer, or a float NaN, as NaN in a torque order (`fw/moteus_controller.cc`, `ValueScaler`, and the case `kCommandFeedforwardTorque`). His register list gives no meaning to NaN for that register (`docs/protocol/registers.md`, 0x022). We found no test for it on the way: the limits pass NaN through (control 64-81), then the power limit makes both current orders NaN (control 1108-1129).

**It also keeps itself alive in the maker's code.** The next step uses the last voltage for its power limit (control 1108, 1765). That voltage is NaN, so a later good order gives NaN again. A step that puts out no voltage, such as a stop, ends it. The drive shows only the notes 97 or 98, "a limit is in use".

**What the motor gets is unverified.** The duty is a NaN turned into a whole number (servo, `DoPwmControl`). C++ does not define that result. If the processor gives 0, all three windings are shorted. We could not open Arm's text.

**What still works.** The current check uses whole numbers only and cannot be hit by this.

**Type:** code reading. **Confidence:** high that rule 75 goes silent, medium for the whole path from a torque order. **Affects:** weak, hot, [patch review](../../topics/PATCHREVIEW.md).

**Repair.** Write `!(error² <= limit²)`. A NaN then stops the motor. Separately, the robot computer and the drive should refuse a torque order that is not finite.

### 3. In `kStayWithinBounds` both rules are off

**Claim.** That mode runs the maker's current loop, but the patch does not list it (weak 47). The rules reset themselves in every step.

**Source.** The maker's own list of modes with a current loop has it (control 517-521). `ISR_DoStayWithinBounds` ends in the same current control (control 1496-1548).

**Type:** code reading. **Confidence:** high. **Affects:** weak; the table "Which program faults also fool the check" in [weak wrong voltage](../../topics/WEAKOUT.md). Our joint uses position mode, so its results stand.

### 4. In two timeout modes the rules judge a loop that is not running

When orders stop, `servo.timeout_mode` decides what follows. The patch treats all choices alike. The maker's list counts only two of them as current control (control 522-524).

| `timeout_mode` | What happens | What the rules do |
|---|---|---|
| 10, hold (**our choice**) and 12, zero speed | Current loop runs | Right |
| 15, windings shorted | Loop stopped, model still expects the last order | The "asked" rule can report 74 and **turn the brake effect off** |
| 0, motor off | No voltage and no current | The voltage rule reports 75 if the motor still turns |

- **Mode 15 by hand.** At 2 rad/s of the joint: 2 × 300 = 600 electrical rad/s, 1.66 V. Winding at 50 °C with its path 0.0295 Ω, coil part 600 × 9.9 µH = 0.0059 Ω, together 0.0301 Ω. The shorted current is about 55 A. The rule compares it with the last holding order of about 14 A, so the 50 A limit is passed at about **2.3 rad/s** ([REVIEW](REVIEW.md), E). A joint sinking faster than that could lose its electric brake after 0.6 ms.
- **Mode 0 by hand.** All of the magnet's voltage is unexplained. It passes 1.7 V + 5% at 1.79 V, or 647 electrical rad/s. That is **2.2 rad/s** at the joint. The motor is off by then, so the harm is a wrong fault number.

**Source.** weak 47-48; control 1582-1611; servo, `DoBrake` and `DoHardStop`. **Type:** code reading and estimate. **Confidence:** high for the logic, medium for the speeds. **Affects:** weak; [first joint](../../topics/FIRSTJOINT.md) line 201, which sets mode 0 for early tests.

The fixed-voltage options of position mode have the same problem (control 1304-1328). The maker's calibration uses one of them (`moteus_tool.py:2184`, `d pos nan 0 nan o…`). **Calibrate with both rules off.**

### 5. The room for a hot winding costs up to half the rule's sight, and this motor hardly needs it

**What heat really does, M8325s at 110 °C.** The drive was told 0.0271 Ω at 25 °C: 0.024 Ω of winding and 0.0031 Ω of path.

- Real: 0.024 × (1 + 0.00393 × 85) + 0.0031 = 0.0351 Ω. That is 30% more, not 33%, because the path stays cool.
- At 27 A the unexplained voltage is 0.0080 × 27 = **0.22 V**. At 60 A it is **0.48 V**.
- The fixed limit is 1.7 V. So heat alone uses 13 to 28% of it.

**What the room costs.** The limit also grows with the current that the fault itself makes. Take a motor at rest and a wrong voltage that has settled, with the program's loop not reacting:

- Without room and with a cold winding, the rule sees 1.7 V, or 9% of full output. At 110 °C it sees 1.7 / 0.772 = 2.2 V. Full output is (0.94 − 0.06) × 0.577 × 37.8 V = 19.2 V, with a largest duty of 0.94 at 20 kHz.
- With room 0.5 and a cold winding: V > 1.7 + 0.5 × V, so V > **3.4 V**, or 18%.
- With room 0.5 and a winding at 110 °C, the rule sees only 0.0271 / 0.0351 = 0.772 of V. So 0.772 × V > 1.7 + 0.5 × 0.772 × V, and V > **4.4 V**, or 23%.
- Rule 74 acts first, at 50 A × 0.0351 Ω = 1.8 V at rest. So room costs sight only when rule 74 is off.

This is a bound, not a forecast. The current needs about 0.4 ms to build up, and the program's own voltage moves away, so the rule often sees more.

**The case for the room.** Errors add up at speed. At 12 rad/s, 27 A and 110 °C, with a drive angle error of 0.1 rad (two standard deviations of our machines):

| Part | Along d | Along q |
|---|---:|---:|
| Angle error, 0.1 × 9.96 V | 1.00 V | |
| Later voltage write, finding 1 | 0.98 V | |
| Hot winding | | 0.22 V |
| Magnet 5.5% weaker | | 0.55 V |

If the parts all add, that is √(1.98² + 0.77²) = **2.1 V against a limit of 2.2 V**. Without the later write it is 1.3 V. So finding 1 matters more than heat does.

**Sources.** hot 46-52; motor, path, angle spread and magnet figures in `joint/outside/data.py` (maker's data and our estimates, labelled there); limits in `studies/weakout/results/limits.json`. The copper figure 0.00393 per °C at 20 °C came to us through a search summary of the Copper Development Association's fact sheet, which refused to open. **Type:** estimate. **Confidence:** high for the heat sum, medium for the lost sight.

**Our stored runs agree.** One nominal machine, 100 °C warmer, reached 72% of the limit without room and 61% with it (`joint/image/results/hot.json`). It never stopped falsely. Only an invented winding with six times the resistance needed the room.

**On other motors it may be needed.** A reviewer's hot runs at 40% extra resistance stopped 8 of 20 healthy machines ([weak wrong voltage](../../topics/WEAKOUT.md), line 18). Those motors have about 0.044 Ω.

**Affects:** hot; `joint/image/settings.py`, which sets 0.5.

### 6. Loading the hot-winding patch over the earlier one switches both rules off

**Claim.** The patch adds a setting to the group `ext_asked`. The maker's library compares a fingerprint of each group's layout and skips a saved group that does not match. It gives no warning. The delivered values are 0, which means off.

**Source.** `vendor/mjlib/mjlib/micro/persistent_config.cc:381-387`; hot 20-29; weak 123-127. **Type:** code reading. **Confidence:** high. It is the same fault as hazard 5 in [patch review](../../topics/PATCHREVIEW.md). The maker's normal update tool writes settings back as text, which hides it. **Affects:** hot, and any later change to the group.

### 7. Settings that make no sense are accepted, and most of them mean "off"

| Setting | What the code does |
|---|---|
| `ext_current.ratio` or `servo.max_current_A` is NaN or negative | Check off, no message (check 180-183). A NaN limit also defeats the maker's own limit (control 74-81) |
| `ext_current.ratio` tiny | Limit rounds to 0 codes and the motor stops at once. Safe |
| `ext_current.steps` 0 | Taken as 1. Safe |
| Inductance 0, before set-up | "Asked" rule works out infinity × 0, a NaN, and goes blind (weak 167-174) |
| `filter_s` 0 or NaN | No smoothing. Safe |
| `filter_s` negative | The filter runs away and stops the motor. Safe, but a false stop |
| `error_ratio` or `error_ohm` NaN | Voltage rule off, no message |
| `error_ratio` or `error_ohm` negative | The limit can go below zero, and its square grows again (weak 196-197) |

**Type:** code reading. **Confidence:** high. Two notes. The current check protects its working numbers with a sum (check 204). The other rules have no such guard on limits or smoothed values. **Affects:** check, weak, hot.

### 8. A healthy drive may carry 1.41 times its current limit

**Claim.** The maker limits q and d separately, each to the full limit (control 1032-1099). No line limits the two together, apart from the power limit. So the phase current may reach √(1² + 1²) = **1.41 times** `servo.max_current_A`.

**When.** With field weakening, 2 times stopped 90 of 240 healthy machines ([WEAKOUT](../../topics/WEAKOUT.md) line 111), so keep it off. d is not zero in field weakening, and when the drive burns braking energy in the motor (control 1437-1484). That second case starts 3 V below `servo.max_voltage` (`bldc_servo_structs.h`) and asks for 1 A per 0.025 V, so 1.5 V more asks for 60 A.

| x1 setting | Healthy worst, by hand | Check acts at | Left over |
|---|---:|---:|---:|
| Limit 60 A, ratio 1.5 | 85 A | 90 A | 6% |
| **Limit 60 A, ratio 2**, field weakening off | 85 A | **120 A** | **41%** |
| Limit 70 A, ratio 2 | 99 A | 140 A | 41% |
| Delivered limit 120 A, any ratio | 170 A | 140 A, held by the converter's range | **none** |

**Against the maker's own words.** His troubleshooting page calls the setting the "system wide maximum output phase current" ([limited torque](https://mjbots.github.io/moteus/troubleshooting/limited-torque)). The code does not hold the phase current to that.

**Type:** code reading and hand arithmetic. **Confidence:** high for the code. Medium that it happens on our joint: the clamp should act at about 41 V, below the 44.8 V where this starts. **Affects:** [current check](../../topics/CURRENTCHECK.md), which supports 2 but explains it only by overshoot. The comment "more current than the current loop would ever ask for" (check 149-150) is wrong too.

### 9. A trip during a commanded stop turns the motor off but leaves no fault

**Claim.** If the robot computer's last order is "stop" and the current check trips while the drive is still letting go, fault 68 is wiped in the same step. The next motion order starts the motor again.

**Steps.** The check sets the fault mode (check 61-68). The control step then sees that the order, "stop", differs from the mode and goes to "stopped" (control 1676-1678, 1776-1778). Then it clears the fault number (control 1814-1816).

**Why it matters.** Current after "off" is the sign of a driver chip that ignores its off pin. That is the case where somebody must be told. With our `cooldown_cycles` of 64 the window is 64 steps, 3.2 ms.

**Type:** code reading. **Confidence:** high. **Affects:** check. **Repair:** keep a counter of trips that a stop does not clear, and send it with the replies.

### 10. The voltage rule stopped the maker's simulated motor in field weakening at 15 kHz

**Claim.** In the timing runs of the joint image, x1 at 15 kHz reported fault 75 and did not reach field weakening. At 20 kHz it did, as did n1 and c1.

**Source.** `joint/image/results/timing.json`, rows `joint`, x1: `faults` 0, 75, 102 and `all_modes_reached` false. **Type:** our simulation, healthy motor, the maker's small motor model with limits chosen for heavy motors. **Confidence:** high that it is in the file, low for the cause. A longer step makes every timing error larger, which would fit. **Affects:** [weak wrong voltage](../../topics/WEAKOUT.md) line 111, which says the new rules added no false stops there. That was for heavy motors.

### 11. The speed must come from the motor's own sensor

**Claim.** The rule turns the output speed into motor speed by the gear ratio (weak 52). If `motor_position.output.source` is a sensor behind the gear, the motor can cross the gear's play while that sensor stands still.

**By hand.** The rule then misses the magnet's whole voltage. It reaches the 1.7 V limit at 1.7 / 0.00277 = 614 electrical rad/s, which is 2.0 rad/s measured at the joint.

**Type:** code reading and estimate. **Confidence:** medium. A play crossing may be too short to pass the 0.3 ms smoothing. **Affects:** weak; any plan to give moteus the joint sensor as its output source.

## What we checked and found right

- **Units of the current check.** `adc_scale_` is amperes per code (servo, `UpdateConfig`). On x1: 3.3 / (4096 × 0.0005 × 20) = 0.0806 A. 120 A is 1,489 codes. The ceiling of 1,737 codes is 140 A.
- **Phase current and d/q current use the same scale.** The transform has the factor 2/3 (`fw/foc.h`), so a phase peak equals the length of the d/q arrow.
- **Overflow in the comparison.** Differences wrap round on purpose and compare correctly. The "off" value cannot trip with 12-bit readings. The counter would wrap after 2³² steps, 60 hours at 20 kHz with the motor off, and lose at most two steps.
- **Zero points.** The maker accepts ±200 codes. At 120 A the worst reading is 2,048 + 200 + 1,489 = 3,737 codes, still below the amplifier's straight range, which ends at 3,785. **At the 140 A ceiling it is not:** 3,985 codes needs 3.21 V from a 3.3 V supply. TI promises straight behaviour only to 0.25 V below the supply (DRV8353 datasheet, p. 14, VLINEAR; the exact chip on x1 was not checked).
- **Amplifier gain changed.** That calls `UpdateConfig` again, so the limit follows (servo 195-200).
- **Interrupts.** The main loop changes the numbers with interrupts off. The zero points are set inside the interrupt.
- **Signs in the voltage rule.** They match the usual motor equations, also with a reversed output sign, because q and the speed both turn round.
- **Supply jumps.** The rule corrects for the difference between the true and the smoothed supply (weak 49-50).
- **Start of the smoothing.** Both the error and the room start at 0 and grow together, so the start is fair. The rules are blind for four steps, then weak for about 0.3 ms.
- **A suspicion that failed.** We expected healthy false stops at high speed, because the motor turns between reading and output. The maker moves the angle forward by one step (`fw/motor_position.h:1359`), which cancels that when the voltage is written in time. This fits our 0 of 240 false stops. It needs a sensor that is read at every step without delay. Each extra 10 µs costs 10.9 × 3,600 × 10 µs = 0.39 V at 12 rad/s.
- **Different d and q inductance.** The rule uses the q value for both (weak 52). Our motor data gives one value. With 20% difference, 30 A of d current and 3,600 rad/s, the error is 0.2 × 9.9 µH × 30 × 3,600 = 0.21 V. Small.

## Contradictions with our pages

| Page, line | It says | The source says |
|---|---|---|
| `topics/WEAKOUT.md:145` | The patch did not run even in the emulator, and its time is unknown | It has since run in the joint image. The two rules cost about 868 cycles (`levels.json`) |
| `emulator/README.md:131` | At 20 kHz the voltage acts after 1 half period | True for the maker's program. Probably 2 for the joint image (finding 1) |
| `topics/WEAKOUT.md:69` | Field weakening is part of the model | Yes for the limits. But one inductance serves both axes, and x1 at 15 kHz stopped there (finding 10) |
| `topics/CURRENTCHECK.md:20` | The current limit is the most the drive should ask for | It may ask for 1.41 times that (finding 8) |
| `topics/CURRENTCHECK.md:31` | The drive stays off and reports 68 until a stop is sent | Not if the stop was already sent (finding 9) |
| hot, header | 100 °C more misses the sum by 39% of current times resistance | Only for the winding. With the drive's own path it is about 35% on this motor |
| check, header | Less headroom when the limit is above "about 63%" of the range | It depends on the ratio: 67% at 1.5 and 50% at 2 |

By hand for the 35%: 0.024 × 0.393 / 0.0271 = 0.348.

## What remains unknown

- **When the joint image really writes its voltage.** The tool that logs it exists. It was not used on this image.
- **What a NaN duty does on the real chip.**
- **How late the x1's own angle sensor is.** We did not look up its delay.
- **How fast a real M8325s fault shows.** Its inductance under load, dead time and noise are not measured here.
- **Whether anyone has published false-stop rates for a rule like ours on a small robot drive.** Two short searches found papers on broken switches in motor inverters. We could open none of them, so we claim nothing from them.
- **The other patches in the image.** Wires, permission and the image as a whole are reviewed in other files in this folder.

## Experiment cards

### Card A. When is the voltage written?

- **Question:** does the joint image miss the half period at 20 kHz?
- **Why:** it changes the delay in every joint simulation.
- **Method:** run the emulator's timing probe on the joint image, x1 and n1, 15 and 20 kHz, with rules 74 and 75 on and off. Read `duty_write_after_sample`.
- **Expected by hand:** about 4,340 cycles with the rules and 3,480 without. The deadline is 4,250.
- **Would change our mind:** every write below 4,200 with all rules on.
- **Load:** light. **Priority:** 1.

### Card B. The joint with the later voltage

- **Question:** do healthy moves and fault results survive one more half period?
- **Why:** the level 1 joint assumes the shorter delay.
- **Method:** set `latch_halves` to 2 at 20 kHz. Repeat the healthy moves and the wrong-voltage faults on the same machines. Record the largest share of the voltage limit that healthy work uses.
- **Expected by hand:** about 1.0 V more unexplained voltage at 12 rad/s, so up to 45% more of the limit used.
- **Would change our mind:** less than 0.2 V of change.
- **Load:** heavy. **Priority:** 1, after card A.

### Card C. Send a NaN

- **Question:** what does the drive do after one torque order that is not a number, and after good orders that follow?
- **Why:** it may leave the motor without control and with no fault.
- **Method:** in the emulator, hold a load and send one such order, then normal ones. Record duty, fault number, rules, health pulse. Repeat with the repaired comparison.
- **Expected by hand:** with the rules on, fault 74 after about 13 steps. With `error_A` at 0: no fault, only note 97 or 98, and no recovery until a stop. With the repair: fault 75 within a step or two.
- **Would change our mind:** the maker's code recovers by itself, or refuses the order.
- **Load:** light. **Priority:** 1.

### Card D. Timeout and bounds modes

- **Question:** do the rules act only where a current loop runs?
- **Why:** a false 74 can remove the shorted-winding brake.
- **Method:** compiled for this computer, turn a joint at 1, 2 and 4 rad/s. Let orders stop with `timeout_mode` 0, 10, 12 and 15. Then plant a wrong voltage in `kStayWithinBounds`.
- **Expected by hand:** fault 75 in mode 0 above 2.2 rad/s, fault 74 in mode 15 above about 2.3 rad/s, nothing seen in the bounds mode.
- **Would change our mind:** no false fault at 4 rad/s.
- **Load:** light. **Priority:** 2.

### Card E. Limit and room together

- **Question:** which pair of `error_V` and `error_ohm` sees the weakest fault without stopping hot, healthy machines?
- **Why:** 1.7 V was chosen without room, on other motors, at 15 kHz.
- **Method:** M8325s machines at 20 to 110 °C, 20 kHz, with the delay from card A. Try 1.0, 1.3 and 1.7 V with room 0, 0.25 and 0.5. Choose on development machines and score once on fresh ones.
- **Expected by hand:** room 0 is enough at low speed. At 12 rad/s angle and delay errors decide, not heat.
- **Would change our mind:** healthy hot machines stop at 1.7 V and room 0 below 6 rad/s.
- **Load:** heavy. **Priority:** 2.

### Card F. Braking energy and the current check

- **Question:** does a healthy joint pass 1.5 times its limit when the supply rises?
- **Why:** it tests the 1.41 of finding 8.
- **Method:** simulated joint, clamp disconnected, hard braking at 60 A, supply above 44.8 V. Record the largest phase current.
- **Expected by hand:** up to 85 A plus overshoot. A check at 1.5 stops it, a check at 2 does not.
- **Would change our mind:** the peak stays below 65 A.
- **Load:** light. **Priority:** 3.

## Sources

**Opened, our own files**

- The three patches, plus 0005 (settings groups): every line.
- `joint/image/combined/joint.patch`: only searched, to see that the same rules are in it.
- `topics/CURRENTCHECK.md`, `WEAKOUT.md`, `IMAGE.md` and `PATCHREVIEW.md`: whole. `VIRTUALJOINT.md`: first 60 lines. `PACKAGE.md`, `FIRSTJOINT.md` and `FIRMWARE.md`: only single lines.
- `joint/outside/data.py`, `joint/image/settings.py`, `hot.py`, and parts of the adapter and emulator READMEs.
- Stored results: `levels.json`, `hot.json`, `timing.json` (three studies), `limits.json`.

**Opened, the maker's source at `dfd74db`** (Apache-2.0, [repository](https://github.com/mjbots/moteus))

- `fw/bldc_servo_control.h`: lines 50 to 1951. The basis for findings 2, 3, 4, 8 and 9.
- `fw/bldc_servo.cc`: set-up, interrupts, zero points, outputs.
- `fw/bldc_servo_structs.h`: modes and delivered settings. `fw/simple_pi.h`: the current loop. `fw/foc.h`: the transform. `fw/motor_position.h`: angle and speed. `fw/torque_model.h`. `fw/drv8323.cc`: amplifier range only. `fw/moteus_controller.cc`: how orders are read.
- `docs/protocol/registers.md`: searched for NaN. `moteus_tool.py`: calibration commands only.
- `mjlib/micro/persistent_config.cc`: how saved settings are loaded.

**Opened, other**

- TI DRV8353 datasheet SLVSDY6A, amplifier table on p. 14.
- moteus troubleshooting page [limited torque](https://mjbots.github.io/moteus/troubleshooting/limited-torque).

**Could not open**

- Copper Development Association fact sheet: refused (403). NBS Handbook 100: blocked by a rate limit. The copper figure rests on a search summary.
- Two papers on finding faults in motor inverters (MDPI Energies 16, 5722, and a 2025 IEEE paper on the White Rose server): timeout and rate limit.
- Arm's architecture manual on turning NaN into a whole number: not found by search.
- ST's RM0440 was not opened here. When compare values load is taken from our emulator README.
