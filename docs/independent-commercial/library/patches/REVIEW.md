# Review of the four patch pages: the repair list stands, but five statements must be corrected before anyone builds from it

**Desk review by fresh eyes, 2026-12-23. Source and data sheets were read, sums were done by hand. Nothing was compiled, run or measured.**

Reviewed: [wires](wires.md), [current](current.md), [service](service.md), [whole](whole.md).

## Verdict

**Upheld, and worth acting on:**

- The restart lock covers two reset causes out of seven.
- All guards except the watchdogs are off until set, and nothing checks that they are on.
- Current mode has no command timeout.
- A wrongly typed recorder read stops the drive.
- Saved settings have no checksum over their values.
- The voltage rules probably miss the voltage deadline at 20 kHz.

**To correct, worst first:**

1. **"One NaN switches both rules off" (current, 2) is wrong for the "asked" rule.** By source, a torque order that is not a number makes fault 74 trip after about 13 steps, 0.65 ms at 20 kHz. Only the voltage rule goes blind.
2. **"A cut save can leave a drive that runs with no current limit" (service, 2) is overstated.** The speed limit is stored *after* the current limit, so it is lost too. Its loss sets the driving current to zero. I found no cut that lets the motor drive without a limit.
3. **"Keep the current check at 2 times" (current, headline and finding 8) leaves out our own contrary result.** At that setting the check stopped 90 of 240 healthy simulated machines in field weakening ([WEAKOUT](../../topics/WEAKOUT.md), line 111).
4. **The hot-winding sum (current, 5) has the wrong sign of effect.** Heat makes the rule with room see less, not more: 4.4 V is needed, not 2.8 V.
5. **The recorder fault (service, 1) also exists, in a small form, in the joint image.** The page names only two other files.

None of these removes a repair. Corrections 1 and 2 lower the urgency of two items. Corrections 3, 4 and 5 raise it.

## Terms

- **NaN:** "not a number". Every comparison with it is false.
- **"Asked" rule:** fault 74. **Voltage rule:** fault 75. **Current check:** fault 68.
- **Room:** the setting `ext_asked.error_ohm`, extra tolerance for a hot winding.
- **Field weakening:** extra current that lets the motor turn faster than its supply voltage normally allows.
- **Restart lock:** our rule that a restarted drive stays off until it gets a stop.
- **Upheld** means that I opened the source and it says so. It does not mean "tested".

Paths: `fw/` is `independent/commercial/vendor/moteus/fw/` at `dfd74db`. J:n is a line of `independent/commercial/joint/image/combined/joint.patch`.

## Claims checked

| File, finding | Claim | Verdict | My evidence |
|---|---|---|---|
| wires 1, whole 2 | Lock only after a watchdog reset | **Upheld** | J:879 tests two flags. RM0440 Rev 9, 7.4.28 lists seven |
| wires 1 | Only the robot program stands between a released drive and an old order | **Upheld** | In the stop board's "ready" state the reset is released and the stop wire already says "run" (`studies/boardfirmware/fw/stopboard.c:141-146`) |
| wires 2 | The second reset *likely* comes after the flags were cleared | **Corrected: open** | See A |
| whole 3 | The same, "depends on timing" | **Upheld** | See A |
| wires 3 | VESC reports only watchdog restarts, and keeps the flags | **Upheld** | `vendor/bldc/timeout.c`, `timeout_had_IWDG_reset`; `mcpwm_foc.c:580-585` |
| wires 4 | Stop wire dead for about 1 ms after an AUX change | **Upheld** | `fw/aux_port.h`, end of the reset block; J:1070-1107. The "refuse" state is cleared in the same call |
| wires 5, service 9 and 10 | Retreat direction has no setting. Unreachable limits are accepted | **Upheld** | J:733-740 and J:804. Largest force shown: 0.5 × 100 N = 50 N |
| wires 6 | A retreat pushes against the brake | **Upheld** | J:127. 50 − 32 = 18 ms, 50 − 24 = 26 ms |
| wires 7 | Health wire means "mode", not "torque" | **Upheld** | J:1122-1134 |
| wires 8, whole 10 | Any stop clears the lock | **Upheld** | J:65 and J:892 |
| wires 9 | Lease up to 65.5 s. Floats lose small values | **Upheld** | J:746-751. Floats near 2^29 are 64 apart, so 20 becomes 0 and 40 becomes 64 |
| wires 10 | A fault can be overwritten at start, and the brakes then open | **Upheld, conflicts with whole** | See F |
| wires 14 | Brown-out level "probably" the lowest. Factory setting unknown | **Corrected: stronger** | See B |
| current 1 | The rules push the new voltage past the 20 kHz deadline | **Upheld as an estimate, stronger** | See C |
| current 2 | One NaN silences both rules, no fault | **Refuted for rule 74**, upheld for rule 75 | See D |
| current 3 | Both rules off in `kStayWithinBounds` | **Upheld** | J:176 lists four modes, not this one. `fw/bldc_servo_control.h`, `current_control()` includes it |
| current 4 | Rule 74 can end the shorted-winding brake above about 2 rad/s | **Corrected: about 2.3 rad/s** | See E |
| current 5 | Room costs sight: 3.4 V cold, 2.8 V hot | **Cold upheld, hot refuted: 4.4 V** | See E |
| current 6 | A changed settings group is skipped without a word | **Upheld** | `mjlib/micro/persistent_config.cc`, `DoLoad`, layout checksum |
| current 8 | A healthy drive may carry 1.41 times its limit | **Upheld for braking energy, corrected for field weakening** | See G |
| current 9 | A trip during a stop leaves no fault | **Upheld** | `ISR_MaybeChangeMode` goes to "stopped", then the fault is cleared because the mode is no longer "fault" |
| current 10 | Fault 75 on x1 at 15 kHz, not at 20 | **Upheld** | `joint/image/results/timing.json`: faults 0, 75, 102 at 15 kHz; 0, 102, 105 at 20 kHz |
| service 1 | 16 mistyped words overrun the reply and stop the program | **Upheld, list of files too short** | `mjlib/multiplex/micro_server.cc`, `ProcessSubframeRead`: the check uses the size asked for. 1 + 1 + 2 + 16 × 4 = 68 > 64. See H |
| service 2 | No checksum over values. The limit can become NaN | **Upheld** | `persistent_config.cc`, `Write` and `DoLoad`. `std::min(NaN, x)` returns NaN |
| service 2 | The limiter then "passes any current" | **Refuted for driving torque** | See I |
| service 3, whole 7 | Guards and address are saved last and are lost first | **Upheld** | Order of `Register` calls; `micro_server.h`: default address 1 |
| service 6 | Commands sent faster than their lead time never run | **Upheld** | `studies/image/patches/0005-sync.patch:52-77`: each accepted command cancels the waiting one |
| service 7 | The clock never expires. Odd behaviour near 12.6 s | **Upheld** | 2^31 / 170 MHz = 12.63 s. `ToCycles` checks no age |
| service 12 | The self-check stops a healthy motor after 40 to 80 h | **Upheld in code, too prominent** | The counter does wrap. But that patch is in none of the images we recommend, and the page's opening does not say so |
| whole 1 | Five guards off by default, torque does not depend on them | **Upheld** | Defaults in the patch; no test in `ISR_MaybeChangeMode` |
| whole 4 | Timeout only in two modes | **Upheld, also in today's main branch** | `fw/bldc_servo_control.h`, `ISR_DoControl`; I read the maker's current file through a page reader. Our own `emulator/README.md`, section 4, already said it |
| whole 5 and 6 | Health pulse in current mode with a dead host. No lease in voltage modes | **Upheld** | J:1132; J:278 tests `current_control()` |
| whole, walk 3 | After most faults the current loop still runs for 12.8 ms on x1 | **Corrected for our settings: 0 ms** | See F |
| whole, walk 5 | Driver supply lockout 8.0 to 8.8 V (x1), 5.4 to 5.8 V (c1) | **Upheld** | TI DRV8353 and DRV8323 tables, VM falling. The x1 drawing names DRV8353SRTAR |
| whole, card A | Our watchdog emulator labels a pin reset as a watchdog reset | **Upheld, important** | `studies/watchdog/prepare.py`, `system_reset`: every unknown cause sets the window-watchdog flag |

## The objections in detail

### A. A watchdog restart is slower on the real board than the pages assume

- **What wires says:** the flags are read early after the restart, so the stop board's reset about 3 ms later "likely" finds them cleared.
- **What it misses:** at delivery the chip also drives its reset pin low when it restarts itself (RM0440 7.1.2, p. 270). The option value at production, 0xFFEF F8AA, also switches on a "reset holder", which keeps the pin low until it is really low.
- **By hand:** the board has 0.1 µF on that pin. The chip's own pull-up is 25 to 55 kΩ. The pin needs 25 kΩ × 0.1 µF × ln(1/0.7) = 0.9 ms to reach 0.3 of the supply, and up to 55 kΩ × 0.1 µF × ln(1/0.3) = 6.6 ms to reach 0.7.
- **Result:** the program may start 1 to 7 ms after the freeze. Our stop board resets at 3.5 to 4 ms. Either order is possible, so the lock may survive or not.
- **Useful side effect:** the pin would stay low for a millisecond or so, not 20 µs. That speaks to wires' open question whether the stop board can notice a restart.
- **Confidence:** medium. The option value is ST's, the delivered board's was not read. The emulator does not model this capacitor.
- **The repair is unchanged:** lock after every start.

### B. The factory brown-out level can be looked up

RM0440 gives the production value of the option word as 0xFFEF F8AA. Bits 10 to 8 are 000. That is level 0, about 1.7 V. The maker's `fw/program_option_bytes.sh` changes bit 26 only. So the lowest level is very likely, unless the maker's production line sets it elsewhere. Confidence: high for the chip, medium for a delivered board.

### C. The 20 kHz deadline is missed by more than the page says

- The page takes 210 cycles between the voltage write and the end of the step, from an image that has the recorder.
- In the maker's own program on x1 the gap is 3,327 − 3,188 = 139 cycles (`studies/image/results/timing.json`). The joint image has no recorder, so its gap lies between the two.
- The write is then at 4,554 − 210 = 4,344 to 4,554 − 139 = 4,415 cycles. The deadline is 4,250. The miss is **94 to 165 cycles**.
- Without the two rules it is at most 3,686 − 139 = 3,547. That is in time.
- **One caution:** finding 10 does not support finding 1. The false stop came at 15 kHz, where the write is in time. The maker's motor model ignores this delay anyway.
- Confidence: medium, as the page says. Card A there is the right test.

### D. A NaN torque order should trip fault 74

- **Path:** both current orders become NaN in the power limit (`ISR_DoCurrent`). The loop's "desired" value becomes NaN with them (`fw/simple_pi.h`).
- **In rule 74** the model loop computes `Between(NaN, low, high)`. That is `max(low, min(high, NaN))`. In C++ `min(high, NaN)` returns `high`. So the model voltage is not NaN. It sits at its upper limit.
- **By hand:** 19.2 V across 9.9 µH for 50 µs adds 19.2 × 50 / 9.9 = 97 A to the model in each step. The limit is 50 A for 12 steps in a row. The real motor cannot follow, so the rule trips after about 13 steps.
- **Rule 75** does go blind: its smoothed values keep the NaN.
- **What is still true:** the comparison should be turned round as the page asks. A NaN *speed* or a zero inductance does silence both rules. For about 0.65 ms the output is undefined.
- **Card C there** expects "no fault". It should expect fault 74 with the rules on, and no fault with `error_A` at 0.
- **Limits of my reading:** I read the C++, not the compiled program. The maker's own compiler options in `fw/BUILD` contain no "fast math", which would change this. I did not see the toolchain's hidden options.

### E. Two sums on the current page

**Hot winding.** Take a wrong voltage V at rest, with a real winding at 0.0351 Ω and a setting of 0.0271 Ω.

- The current is V / 0.0351. The program explains 0.0271 / 0.0351 = 0.77 of V. That 0.77 V is what the rule sees (J: `x.ohm * id`, with the *set* resistance).
- The page compares the full V with the limit. Correct is 0.77 V > 1.7 + 0.5 × 0.77 V, so V > 1.7 / 0.386 = **4.4 V, 23% of full output**.
- Without room it is 1.7 / 0.77 = 2.2 V, or 11%.
- So room hides more on a hot motor than on a cold one. This strengthens the advice to start with room 0.

**Shorted windings (timeout mode 15).** The rule compares the measured current with the *last order*, not with zero.

- Holding 17.3 N·m takes 17.3 / (15 × 0.083) = 13.9 A, gear friction ignored. A sinking joint's brake current has the same sign.
- At 2 rad/s the shorted current is about 54 A along q and 11 A along d. The error is √(40² + 11²) = 41 A, under the 50 A limit.
- At 2.35 rad/s it is √(49² + 15²) = 51 A. The speed is therefore about 2.3 rad/s, not 2.
- The finding stands. Only the number moves.

### F. Files that disagree with each other or with our settings

- **Cooldown.** whole uses the delivered value: 256 − 64 = 192 steps. Our settings use `servo.cooldown_cycles` 64 (`joint/outside/data.py`; [PACKAGE](../../topics/PACKAGE.md), line 144). Then 64 is not more than 64, and the outputs go off at once (`ISR_DoStopped`). The 12.8 ms applies only to a drive without our settings. current uses 64.
- **Time to torque after a reset.** whole uses 15 kHz for zeroing the sensors: 17 ms. At our 20 kHz it is 256 / 20,000 = 12.8 ms. The sum becomes 32 to 45 ms, not 36 to 49. The brake grips after 24 to 32 ms, so the reserve at the short end is close to zero.
- **Overwritten fault at start.** whole lists it as closed, because no torque can follow. wires finds that the program can still reach a running mode and pulse. Then the brakes open with the driver chip off, and a load falls. For a loaded joint wires is right. "No torque" is not the safe end here.
- **How soon the second reset comes.** wires calls it likely late enough, whole calls it open. whole is right (A).

### G. "1.41 times" needs two conditions

- **Braking energy:** upheld. The d current may reach the full limit (`fw/bldc_servo_control.h`, voltage-feedback flux braking). It starts at 47.8 − 3 = 44.8 V, and 1.5 V more asks for 1.5 / 0.025 = 60 A.
- **Field weakening:** as delivered it is off, and `fw.max_current_ratio` is 0.5. The most is √(1 + 0.25) = **1.12 times**. 1.41 needs that setting at 1.
- **The missing contrary evidence:** [WEAKOUT](../../topics/WEAKOUT.md) line 111 says not to use the check at 2 times with field weakening, because it stopped 90 of 240 healthy machines (our simulation). The page gives a margin of 41% there and lists WEAKOUT as read whole. The peaks must come from overshoot, not from the limits alone.
- **What to write:** "2 times, with field weakening off".

### H. The joint image has the recorder fault in small

- `joint.patch` has no recorder. But registers 0x180 to 0x182 return 4 bytes whatever type was asked for (J:1255-1262).
- Asked as three 8-bit numbers, the check allows 1 + 2 + 3 = 6 bytes. The program writes 1 + 2 + 12 = 15.
- It fits only if the rest of the reply holds at most 49 bytes. With 50 to 58 bytes already in the frame, the check passes and the program stops.
- `first.patch` is clear: its one register answers in the type asked for.
- **Repair:** use the maker's `IntMapping` and scaled forms for every register of ours. Confidence: high, code reading.

### I. What a torn `servo` group really does

The values are stored in a fixed order (`fw/bldc_servo_structs.h`, `Serialize`). Near the end come: field weakening, `max_current_A`, `derate_current_A`, `max_velocity`.

| The save stops | Result by source |
|---|---|
| Before the field-weakening filter value | That filter becomes NaN even with field weakening off. Both currents and the voltage become NaN. No controlled torque |
| Between that and `max_current_A` | The current limit is NaN, but so is `max_velocity`. `limit_q_velocity` then computes `max(0, NaN)`, which is 0. Current that drives the motion is cut to **0 A**. Current that opposes the motion passes without a limit |
| After `max_current_A`, before `max_velocity` | Normal limit, still no driving torque |

- So the drive does not run away. It goes weak, or it brakes hard, and it may report no fault. A loaded joint can still fall.
- The position range is lost as well, so position mode usually refuses to start.
- What a NaN voltage does to the outputs is unverified. I found no Arm text on it either.
- **The better reason for a checksum** is finding 3 of the same page: a save cut *after* `servo` leaves a normally working motor, no guards and address 1. That one is upheld.

## Evidence nobody used

1. **Field-weakening stops at 2 times,** already in our own pages (G).
2. **RM0440's production option value,** for the brown-out level and the reset pin (A, B).
3. **The stop board's "ready" state.** Its program closes the stop wire at the same moment as it releases the reset. whole asks to keep the wire open until the position is set. That needs a change in `stopboard.c`, not only a rule for people.
4. **A tool trap.** Until `studies/watchdog/prepare.py` knows a pin reset, any emulator test of the lock will pass falsely. Fix this before wires' cards A and B.

## Order I would give the repairs

1. Lock after every start.
2. "Not armed" is a fault.
3. A current-mode timeout, or never use current mode. It affects `first.patch`, which has no permission.
4. Every register of ours answers in the type asked for.
5. A checksum over saved values, and a read-back at every start.
6. Move rules 74 and 75 after the voltage write. Turn their comparisons round.

Items 1 to 3 come before any motor that receives a stream of orders.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

**A. NaN order, both rules.** *Priority 1, light.*
- Question: does fault 74 trip?
- Why: two pages of advice depend on it.
- Method: feed `fw/ext_asked.h` on a computer with good inputs, then one step of NaN orders, then good ones. Repeat with `error_A` at 0.
- Expected by hand: 74 about 13 steps after the NaN at 20 kHz. Silence with `error_A` at 0.
- Would change our minds: no fault with both rules on.

**B. Restart order on a bare board.** *Priority 2, hardware, no motor.*
- Question: how long after a watchdog restart does the program reach its first line?
- Why: it decides whether the lock survives the stop board's reset.
- Method: raise a spare pin at the first line. Watch it and the reset pin with an oscilloscope. Read the option word as well.
- Expected by hand: 1 to 7 ms, set by the 0.1 µF.
- Would change our minds: under 0.5 ms on every try.

## What I did not check

- Line by line: the recorder, torque, friction and dead-time patches, and service findings 5, 8, 11 and 13 to 17.
- current findings 7 and 11 beyond a few rows, and its list of things "found right".
- wires findings 11 to 13, and its table of sound items, except the start order.
- The sizes in service's count of 3,467 bytes.
- The counts of maker's examples that send a stop.
- ODrive's timeout, the DRV pages on enable and sleep, and ST's list of chip errors.
- Any compiled program. All my NaN results rest on C++ rules for `min` and `max`.
- **Reports by other users.** One search on NaN conversion found no Arm source. A second, on current mode and the timeout, was refused because the shared search budget was used up. So "nobody has reported it" is still a weak statement.

## Sources opened

- The four pages; `joint.patch` lines 1 to 330 and 640 to 1290; patches `0006-asked-and-voltage`, `0007-room-for-a-hot-winding`; parts of `0005-sync`, `0008-supervisor`, `0101` and `0103`. In `first.patch` and `motor.patch` only the register lines were searched.
- [moteus](https://github.com/mjbots/moteus) `dfd74db`: `bldc_servo_control.h`, `bldc_servo.cc`, `bldc_servo_structs.h`, `simple_pi.h`, `pid.h`, `aux_port.h`, `moteus.cc`, `moteus_hw.cc`, `moteus_assert.cc`, `stm32g4_flash.h`, `program_option_bytes.sh`, in part. The maker's [current control file](https://raw.githubusercontent.com/mjbots/moteus/main/fw/bldc_servo_control.h), through a page reader.
- [mjlib](https://github.com/mjbots/mjlib): `micro_server.cc`, `stream.h`, `buffer_stream.h`, `persistent_config.cc`, in part. VESC `timeout.c`, `mcpwm_foc.c`, in part.
- ST [RM0440](https://www.st.com/resource/en/reference_manual/rm0440-stm32g4-series-advanced-armbased-32bit-mcus-stmicroelectronics.pdf) Rev 9: reset section, `RCC_CSR`, option bytes. ST STM32G474 data sheet: Table 19. The pull-up of 25 to 55 kΩ is quoted from our STOPBOARD page.
- TI DRV8353 and DRV8323 data sheets: supply lockout rows.
- Stored results: `levels.json`, `timing.json` (two studies), `limits.json`. Our pages PATCHREVIEW, WEAKOUT, STOPBOARD, RESETSTOP, WATCHDOG, FAULTWIRE, CURRENTCHECK, PACKAGE, in part.
