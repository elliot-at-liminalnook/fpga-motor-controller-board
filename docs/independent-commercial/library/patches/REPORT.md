# Our moteus patches: lock the drive after every start before a motor follows a stream of orders

**Desk study, 2026-12-23, corrected after [three second reviews](SECOND.md) and a [citation audit](../audit/patches.md). Nothing was run, built or measured.**

## The answer

`first.patch` may still go on a bare board. This is a review opinion, not approval to program a board. No motor may follow a stream of orders until changes 1, 3 and 6 are in. The patches fail after a restart, with missing settings, and when the computer goes silent in current mode.

A custom drive would need the same rules.

Details: [wires](wires.md), [current](current.md), [service](service.md), [whole](whole.md), [review](REVIEW.md), [sources](SOURCES.md). SECOND and this page overrule them.

**Terms.** *Lock:* a restarted drive stays off until it gets a stop. *Lease:* permission for torque that must be renewed. *NaN:* "not a number"; comparisons with it are false. *Rule 74:* current differs from what was asked. *Rule 75:* the voltage does not explain the current.

## Changes that stand

Numbers and votes: SECOND.

1. **Lock after every start** (3–0). The computer then sends stop, settings, position, and only then motion. A motion order to a locked drive gives fault 63, and the stop board may answer with another reset.
2. **Keep the stop wire open after a reset until the position is set** (2–1). A stop opens the lock even with the position unknown.
3. **Compare settings at every start,** guards and limits included (3–0). Give no joint address 1.
4. **Never answer with more bytes than the type asked for** (3–0). Refuse the read where a smaller type makes no sense.
5. **Repair the emulator before any lock test** (3–0).
6. **Never use a mode that ignores silence** (2–1): current, zero-velocity, PWM, voltage, or a position order without a timeout.
7. **Report a fault if the stop wire, health wire, lease or current check is not set** (2–1).
8. **Keep rules 74 and 75 off for first motor tests** (2–1). Before use on a loaded joint, run them after the voltage write and stop on NaN.

## Changes that fell

| Proposed here before | Why it fell |
|---|---|
| Firmware timeout for current mode | Change 6 is free; a required lease covers it |
| Checksum in saved settings | Change 3 finds the same loss |
| "Room" 0 for a hot winding | Rule 74 acts first, at 50 A × 0.0351 Ω = 1.8 V |
| Reflex direction, limits, retreat | It is off. Repair before first use |
| Health wire redesign | Only our page is wrong |

## Findings

Evidence is code reading unless marked. Vendor files are moteus `dfd74db`. J:n is a line of `joint/image/combined/joint.patch`.

**1. The lock covers 2 of 7 reset causes.** After the reset pin, a supply dip or a software reset, the drive obeys old orders. It has lost every whole motor turn. One turn is 360° / 15 = 24° at the joint.
- Source: J:879; [RM0440](https://www.st.com/resource/en/reference_manual/rm0440-stm32g4-series-advanced-armbased-32bit-mcus-stmicroelectronics.pdf) Rev 9, 7.4.28, p. 327.
- Confidence: high, one line.
- Affects: `first.patch`, WATCHDOG, STOPBOARD.

**2. Five guards start switched off, and nothing checks them:** stop wire, health wire, lease, reflex limits, current check.
- Source: [whole](whole.md) finding 1; `ISR_MaybeChangeMode`.
- Confidence: high, defaults are plain.
- Affects: PATCHREVIEW, FAULTWIRE.

**3. Current mode never times out.** After the computer dies, the last current continues and the health wire still pulses. `first.patch` has no lease to end it.
- Source: `bldc_servo_control.h:1805-1808`; J:1132.
- Confidence: high, one plain condition.
- Affects: PACKAGE, PROTECTION, FAULTWIRE.

**4. On x1 at 20 kHz, rules 74 and 75 probably delay the voltage by 25 µs.** A healthy step takes 4,561 to 4,566 cycles (median); the deadline is 4,250. The write is in time only if it comes over 311 to 316 cycles before the step ends. Without the rules one run, which had a planted fault, shows 3,686 cycles. Other images show 139 (maker's program: 3,327 − 3,188) and 210 (our full image: 4,285 − 4,075). Both are medians, holding position at 15 kHz, not 20 kHz.
- Source: `joint/image/results/levels.json`; `studies/image/results/timing.json`.
- Type: our simulation, then an estimate. Confidence: medium, this image's write was not logged.
- Affects: VIRTUALJOINT, WEAKOUT.

**5. A wrongly typed read can stop the drive.** All our registers except 0x1e0 answer with 4 bytes whatever was asked. `first.patch` has only 0x1e0, so it is not affected. Sixteen recorder words asked as 8-bit need 68 bytes; the frame holds 64. In the joint image, registers 0x180 to 0x182 do it when the reply already holds 50 to 58 bytes.
- Source: `mjlib/multiplex/micro_server.cc:751-782` (size check), `:798-806` (write); `stream.h`, `WriteScalar`; J:1255-1264; `motor.patch:1694-1695`.
- Confidence: high for the overrun, medium for the stop.
- Affects: `motor.patch`, `motor-and-check.patch`, `joint.patch`.

**6. A save cut short can keep the motor and lose the guards.** Values have no checksum. The bus address is written last and becomes 1, so the drive may obey another joint's orders.
- Source: `mjlib/micro/persistent_config.cc:338-436` (layout checksum only); `pool_map.h:72-86` (keeps the order); `moteus.cc:354-356` (`id`, `can` last); `micro_server.h:126` (default address); [service](service.md) finding 3.
- Confidence: high for the order, low for how often.
- Affects: PATCHREVIEW, WATCHDOG.

**7. Rules 74 and 75 have blind and false cases.**
- One NaN torque order blinds rule 75. Rule 74 should still trip after about 13 steps, 0.65 ms.
- Both are off in stay-within mode.
- In timeout mode 15, rule 74 can end the shorted-winding brake above about 2.3 rad/s. We use mode 10.
- Room 0.5 raises the smallest wrong voltage that rule 75 sees from 1.7 / 0.772 = 2.2 V to 1.7 / (0.772 − 0.386) = 4.4 V (at rest, 110 °C). This matters only with rule 74 off.
- Source: J:173-190, J:484-539; `studies/weakout/results/limits.json` (1.7 V; 50 A, 12 steps); `joint/image/settings.py` (room); `joint/outside/data.py:21-27` (0.024 Ω winding, 0.0031 Ω path; copper 0.00393 per °C rests on a search summary).
- Type: code reading, estimate. Confidence: high for the logic, medium for the numbers.
- Affects: `joint/image/settings.py`, WEAKOUT.

**8. The current check stays at 2 times the limit, with field weakening off.** Braking energy alone may reach √(1² + 1²) = 1.41 times, so 1.5 leaves 6%. With field weakening, 2 times stopped 90 of 240 healthy machines. The factor was tested at 15 kHz only.
- Source: `bldc_servo_control.h:1093-1099` (separate limits), `:1437-1484` (braking energy asks for the second current); [WEAKOUT](../../topics/WEAKOUT.md) line 111; [CURRENTCHECK](../../topics/CURRENTCHECK.md) line 9.
- Type: code reading, our simulation. Confidence: high for the code, medium for a real joint.
- Affects: nothing new.

**9. The reflex can push into the contact.** Direction follows the sensor's sign, and no setting reverses it. A 60 N limit on a sensor that shows at most 50 N never trips. A 50 ms retreat fights the brake for its last 18 to 26 ms.
- Source: J:733-740, J:804, J:127; hand sum. Confidence: high, plain code.
- Affects: PATCHREVIEW.

**10. The health wire reports the mode, not torque.** A 0 A order still pulses. A rare start-up race can also erase a one-time fault. Then the brakes may open with the driver chip off.
- Source: J:1122-1134; `bldc_servo.cc:340-366` (race), `:1307-1314` (a fault disables the chip); `drv8323.cc:483-488` (no fault reported while disabled).
- Confidence: high for the mode, low that the race occurs.
- Affects: FAULTWIRE.

**11. Our emulator would hide finding 1.** It labels a pin reset as a watchdog reset, so the lock would falsely pass.
- Source: `studies/watchdog/prepare.py:262-266`. Confidence: high, plain code.
- Affects: lock tests that use the reset pin.

## Contradictions with our pages

Files are in `topics/` unless marked *.

| Line | It says | Source says |
|---|---|---|
| WATCHDOG:145 | Off after a reset until a stop | Watchdog resets only (1) |
| PATCHREVIEW:87 | Watchdogs: go for an unloaded motor | Not with streamed orders (1) |
| PATCHREVIEW:91 | Recorder: no hazard | Finding 5 |
| PATCHREVIEW:47 | Force limits fixed | Unreachable ones pass (9) |
| PATCHREVIEW:35 | Dead stop wire answered | Still dead about 1 ms |
| FAULTWIRE:45 | Pulses only with commanded torque | Pulses by mode (10) |
| FAULTWIRE:65, PACKAGE:140, PROTECTION*:156 | Timeout acts on silence | Not in current mode (3) |
| IMAGE:128, FIRMWARE*:63 | No timed command lost | Lost if sent faster than their lead time ([service](service.md) 6) |
| WEAKOUT:145 | Rules never ran in the emulator | They since did |

## What remains unknown

- **Whether a lock survives the stop board's reset.** The reset pin may need 1 to 7 ms to rise before the program starts (estimate: 25 to 55 kΩ, DS12288 Rev 6 Table 58, p. 133, with 0.1 µF, RESETSTOP line 21). The board resets at 3.5 to 4 ms.
- What a NaN voltage does to real outputs.
- Whether others have met these faults. A few searches found none: weak evidence.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

| Question | Method | Expected by hand | Would change our minds | Load, priority |
|---|---|---|---|---|
| Does the lock hold after each reset? (Change 1) | Emulator with a pin cause added; stream positions | Only watchdog resets stay off | Pin reset gives fault 63 | light to medium, 1 |
| Which modes push on after silence? (Change 6) | One order per mode, then 1 s silence | Current mode never stops | It stops | heavy, 1 |
| When is the voltage written? (Finding 4) | Log the write, rules on and off | 4,350 to 4,430 and 3,480 to 3,550 cycles | Under 4,250 with rules on | light, 1 |
| What does a cut save leave? (Finding 6) | Reset at 40 moments | Address 1 in nearly all | Unlimited driving torque | light, 2 |
| How long does the reset pin take to rise? (Lock) | Bare board, oscilloscope | 1 to 7 ms | Always under 0.5 ms | hardware, 2 |

## Corrected after the citation audit

All 13 replacements in the audit were checked at the source. None was rejected. In SOURCES, `motor_position.h:1359` got its own row, because it supports no finding here.

- **Finding 4:** healthy step length, and the 15 kHz condition of both gaps.
- **Finding 5:** register 0x1e0 is the exception.
- **Findings 6, 7, 8, 10:** sources that show the whole claim.
- **1 to 7 ms:** the reset pin's rise, not a whole restart.
- **From SECOND:** eight changes that stand, five that fell. All whole turns are lost, not one. Room matters only with rule 74 off. The emulator's wrong label covers pin resets, not every lock test.
- **Withdrawn earlier, still withdrawn:** one NaN silences both rules; a cut save lets a drive run with no limit on driving current; 2 times leaves 41% in field weakening; the fault erased at start is a closed path.
- **Removed:** the sum giving a 4 ms reserve between brake grip and returning torque. A motor at 60 A can overcome a brake at its rated value, so that time is not the protection.
- **Confidential sources:** a search of this folder found no figure, statement or link from one, so nothing was deleted.
- **Detail pages:** [current](current.md), [service](service.md), [whole](whole.md) and [wires](wires.md) open with a correction note. Statements that the reviews refuted were repaired in the first three. The review and vote pages keep their original numbers, apart from one line on 0x1e0 in SECOND-3.
