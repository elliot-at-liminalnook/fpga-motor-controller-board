# moteus is still the best open drive to buy, but use firmware 1.2.1 or newer, and expect open drives to close

> Corrected 2026-12-23 after the [review](REVIEW.md), the [second review](SECOND.md) and the [citation audit](../audit/open.md). Where a page differs from [REPORT.md](REPORT.md), use the report.

**No drive we found beats moteus on openness.** It is the only one here whose maker sells the board and publishes both the current firmware source and the board source. That supports our advice.

**Four things weaken the advice around it:**

1. **"Firmware 1.1 or newer" is the wrong instruction for an n1.** The maker marks 1.1.0 and 1.1.1 as erroneous releases. The low-current fix we rely on is not in any numbered release, not even 1.2.1 (findings 1 and 2).
2. **A cheap drive with a torque-off input exists, and our market page says it does not.** The SOLO PICO, listed at €89 on our own market table, has one, which the maker calls hardware level. How it works inside is not shown. The larger SOLO MEGA has two isolated ones. We found no public firmware source and no functional-safety certificate for either (findings 6 and 7).
3. **Being open today is no promise.** Tinymovr went private in 2026. ODrive and MESC also moved their newer work out of public view. Save the moteus source and board files now (findings 12 to 14).
4. **moteus lacks two self-checks that VESC has: a watchdog and a current-trip fault code.** Its gate driver has its own latched trip. ODrive v3 has the current trip, but we found no watchdog for a frozen program there either (findings 3, 4 and 8). moteus is better on a lost link: it reacts after 0.1 s by default, VESC after 1 s.

Nothing here was measured by us. "Code reading" means we read the program and did not run it. Written 2026-12-23.

## Words used here

- **Drive:** the board that runs one motor.
- **Torque-off input (STO, Safe Torque Off):** a wire that removes motor power without the drive's program. It can exist without being certified.
- **Watchdog:** a timer that resets a frozen processor.
- **Break input:** a timer pin on the processor that forces the motor outputs off in hardware.
- **Gate driver:** the chip that switches the power transistors.
- **Code:** one step of the current reading.

## What it would change in our design

| Change | Why | Cost |
|---|---|---|
| Replace "1.1 or newer" with "1.2.1 or newer". For fine current work, build from source that contains commit `3881a71` | Findings 1, 2 | Small |
| Correct the SOLO row in MARKET.md, and note "maker says hardware; not shown" | Findings 6, 7 | One edit |
| Use SOLO's input as the pattern for our stop board: **an open wire means stop**, and pulses under 100 µs are ignored | Our stop-board design already reads a broken reset lead while running (topics/STOPBOARD.md:204), so this row fell in the second review | A small powered circuit at the drive. Not designed |
| Do not use a timer break as the stop in a moteus fork. Use the two-line circuit in topics/FORK.md and close the brake | Finding 5. A timer break alone shorts the windings | One warning line |
| Keep our own watchdog and current check high on the firmware list. Offer both to the maker | VESC and ODrive v3 show they are ordinary features | Already planned |
| Archive the moteus source, board files and release binaries with checksums | Findings 12 to 14 | Small |

**It does not change which drive to buy first.** We found no public source for SOLO's firmware, and firmware of our own is part of the plan.

## Comparison

| Drive | Board files | Current firmware | Watchdog for a frozen program | Current trip in firmware | Stop input |
|---|---|---|---|---|---|
| moteus | Source, Apache-2.0 | Open | **None** | **No fault code for it.** The gate driver has its own | None documented. Reset pin, untested |
| VESC | Old boards only. Layouts of newer official boards withheld (search summary, not opened) | Open, GPL | Yes, 17.6 ms nominal | Yes, plus current balance on some boards | Software kill switch, off by default |
| ODrive v3 | v3.4 source, per BUILDOPEN.md | Open, no longer developed | None found (VETO.md). A command watchdog exists, off by default | Yes | Software end-stop pins |
| ODrive S1, Pro, Micro | None found | **Closed** | Yes, since 0.6.7 | Yes, details closed | ENABLE pin, "not intended as an E-Stop" |
| SOLO PICO, MEGA | None found | No source found | Unknown | Yes, details closed | Torque-off input. "Hardware" is the maker's word, not shown |
| Tinymovr | Mechanical files and drawings only | **Closed from 3.1** | Command timeout | Yes | None found |
| ODRI micro driver | Open, per BUILDOPEN.md | Open | None in the main file | None in the main file | None found |
| Recoil (Berkeley Humanoid Lite) | Uses a bought ST board | Open, MIT | Software timer only | None in the files we read | None found |
| Banana Pi BPI-JC10 | **None in the repository** | Partly: one closed library | Not checked | Yes, some in hardware | Polled by software, optional |

## Findings

### moteus

**1. The latest numbered moteus firmware still lacks the low-current fix.**
- Value: on some units, one phase's reading had a step at zero current. It affects r4.8 and later, n1, x1 and r5, and is most visible on n1 since 1.1.0. The fix is listed under "Unreleased". Release 1.2.1 (2026-12-04) lists one change, a bus fix.
- Source: [moteus changelog](https://raw.githubusercontent.com/mjbots/moteus/main/CHANGELOG.md), firmware section, and [releases](https://github.com/mjbots/moteus/releases). Read 2026-12-23.
- Type: maker's statement. Confidence: high, because two maker pages agree. The size of the step is not published.
- Affects: EVIDENCE-DRIVES.md, ARCHITECTURE.md, topics/PACKAGE.md. The c1 is not in the maker's list.

**2. Firmware from 1.0.0 to 1.2.0 can lose part of a reply without warning.**
- Value: replies that start in the last 22 bytes of a 64-byte bus frame were dropped or cut short. Fixed in 1.2.1.
- Source: [issue 124](https://api.github.com/repos/mjbots/moteus/issues/124) and the changelog above.
- Type: user report confirmed by the maker's fix. Confidence: high.
- Affects: any status message that fills the frame, so topics/TELEMETRY.md and the robot's bus code. Our emulator uses commit `dfd74db`, which has the fix, so our tests would not show the fault an older bought drive has.

**3. moteus has no hardware watchdog in its source.**
- Value: a search of `fw/` for the two STM32 watchdogs finds nothing. Position-command timeout is 0.1 s by default, but the program itself must run to apply it.
- Source: `independent/commercial/vendor/moteus/fw/` at `dfd74db`; `bldc_servo_structs.h:644`.
- Type: code reading. Confidence: high. It agrees with VETO.md and WATCHDOG.md.

**4. moteus has no over-current fault code.**
- Value: `fw/error.h` lists 21 faults from code 32 to 52. None is over-current. An over-current trip can only arrive as code 33, from the gate driver. Code 99 only reports that the current limit is active.
- By contrast, VESC stops when measured current passes a set maximum (`motor/mc_interface.c:2003-2012`). On boards with three current sensors it also checks that the three currents add up to about zero (lines 2741-2763). ODrive v3 stops when current passes its limit plus a margin (`MotorControl/motor.cpp:635-643`).
- Type: code reading of all three. Confidence: high for the lists, medium for "no check anywhere", because we searched by name.
- Affects: topics/CURRENTCHECK.md. A balance check would not help against a wrong output voltage, and it needs all three phases measured.

**5. A timer break alone would not free the motor in a moteus fork. It would short it.**
- moteus runs its gate driver in "3x" mode. Timer outputs forced low, with the all-off line high, turn the three low transistors on (DRV8323 Table 8-3; DRV8353 p. 30, Table 2). The all-off line must go low too, as in topics/FORK.md.
- Value: the maker merged support for running the motor from timer 1 on 2026-04-14. Timer 1 has break inputs. The firmware does not set them up: a search for the break register in `fw/` finds nothing.
- ST's STSPIN32G4 chip shows the pattern. Its gate-driver fault line can feed the timer 1 break input, marked "optional". Its own short-circuit check forces all six gate outputs low and stays latched, after a filter of 2 to 6 µs. That chip has six gate signals, moteus uses three, so the pattern does not carry over.
- Source: [pull request 112](https://github.com/mjbots/moteus/pull/112); `fw/bldc_servo.cc:62-75`; [STSPIN32G4 data sheet](https://www.st.com/resource/en/datasheet/stspin32g4.pdf) DS13630 Rev 3, p. 23-24 and Table 13 on p. 28.
- Type: code reading and maker's specification. Confidence: high for each fact, **low that a fork is easy**. That chip has 128 kB of program memory, and we did not check whether moteus fits. The pull request does not say which board it was for.
- Affects: VETO.md, OPEN-HARDWARE.md stage 4.

### Drives with a torque-off input

**6. The SOLO PICO has a torque-off input, and an open wire means off.**
- Value: 8 to 58 V, 16 A continuous. The motor is off when the pin is open or grounded. Pulses under 100 µs are ignored. "Activation time" is more than 200 µs, given as a **minimum**. No maximum is given.
- Source: [SOLO PICO manual](https://shop.mev-elektronik.com/wp-content/uploads/SOLO_PICO_UserManual.pdf) V1.0.1, May 2024, p. 14, 26 and 34-37, read from a distributor's copy.
- Type: maker's specification. Confidence: high that the input exists, medium on speed.
- **Limits:** one input, not isolated. The conformity table lists UL 61800-5-1 and interference tests, and no functional-safety rating. Our market table records one incremental encoder plus Hall sensors.
- **The current rating is unclear.** The manual says 16 A. Our market table records 11.5 A rms, which is 16 A divided by 1.41, so the 16 A is probably a peak-phase figure (our inference).

**7. The SOLO MEGA has two isolated torque-off inputs, but is close to our time limits.**
- Value: 8 to 60 V, 92 A rms continuous. Activation time over 7 ms, again a minimum. Pulses under 1 ms are ignored.
- By hand: the arm limit in MARKET.md is 6.9 ms, so nothing is left for noticing the fault. The leg limit is 11.2 ms, which leaves at most 11.2 - 7 = 4.2 ms.
- Source: [SOLO MEGA manual](https://shop.mev-elektronik.com/wp-content/uploads/SOLO_MEGA_UserManual.pdf) V1.0.1, p. 14, 33, 41-45.
- Type: maker's specification. Confidence: medium. Page 44 mixes up "activation" and "deactivation", so ask the maker which figure is the stop time.
- Price: our market table notes €539. We could not reopen the maker's shop.

### VESC and ODrive

**8. VESC's watchdog is real but has weak spots its author is now fixing.**
- Value: the hardware window is 4 × 141 / 32 kHz = 17.6 ms nominal, 12 ms at the fastest clock and 33 ms at the slowest. It is fed every 10 ms, and only if the motor-control and bus threads have run.
- A new proposal says higher-priority work could starve the feed and cause a false reset. It also says a stuck flag during a mode change could hang instead of resetting. The proposal moves to a 1 ms supervisor.
- Source: `vendor/bldc/timeout.c:58-83` and its thread; [pull request 1041](https://api.github.com/repos/vedderb/bldc/pulls/1041) of 2026-12-22 and [1038](https://api.github.com/repos/vedderb/bldc/issues/1038).
- Type: code reading, and the author's own analysis. **Not tested on hardware**, by his statement. Confidence: high for the code, medium for the weakness.
- Lesson for our patch: feed the watchdog from the motor interrupt, as ours does, and never inside a waiting loop.

**9. VESC's kill switch is software, slow, and off by default.**
- Value: a 10 ms loop reads the pin, then asks for braking current. The defaults are kill switch disabled, timeout 1,000 ms and braking current 0 A. So by default a lost link lets a loaded joint fall.
- Source: `vendor/bldc/timeout.c`, thread; `applications/appconf_default.h:27-31, 51-52`.
- Type: code reading. Confidence: high. A board's own settings can differ.
- VESC firmware can use the hardware break input, but only a few boards from other makers switch it on. Examples are the Luna M600 and BBSHD (`motor/mcpwm_foc.c:246-262`, `hwconf/luna/`).

**10. ODrive staff tell users not to rely on a pin for emergency stop.**
- Value: a staff engineer called the end-stop pin not "a true STO method", and suggested a contactor on the supply. The manual says ENABLE cannot abort calibration, even when the motor moves.
- Source: [forum thread, 2025-04-23](https://discourse.odriverobotics.com/t/e-stops-and-odrive/12963.json); [ENABLE page](https://docs.odriverobotics.com/v/latest/manual/error-enable.html).
- Type: maker's statement. Confidence: high.
- Note: a supply contactor alone conflicts with our finding that the drive must be stopped first (topics/RESETSTOP.md, rule 2).

**11. ODrive's own change list shows motion faults that would matter on a joint.** All are fixed.

| Version | What it did before the fix |
|---|---|
| 0.6.3 (2022-08) | Joint snapped to position 0 when switched on, in two input modes |
| 0.6.7 (2023-07) | No internal watchdog on the main control loop is mentioned before this version. A "not a number" speed or torque input did not stop the motor |
| 0.6.8 (2023-09) | Imprecise current zeroing could add false torque, mainly on S1 |
| 0.6.9 (2024-01) | A missing pulse input could drive the motor at full reverse speed |
| 0.6.11-1 (2025-06) | Large calibration currents could damage the drive |

- Source: [ODrive changelog](https://docs.odriverobotics.com/v/latest/changelog.html). Type: maker's statement. Confidence: high.
- Use: turn each row into a test for our own firmware. The switch-on snap is close to our rule about forgotten turns.

### Which drives are truly open

**12. Tinymovr is no longer open.**
- Value: development moved to a private repository after 3.0.0, the last open version, released on 4 May (the page shows no year; we infer 2026). Public source stays frozen there. Versions 3.2.0 and 3.2.1 ship as binaries only.
- Its hardware folder's own list names mechanical files, not board source.
- Source: [README](https://raw.githubusercontent.com/tinymovr/Tinymovr/master/README.md), [releases](https://github.com/tinymovr/Tinymovr/releases), [hardware README](https://raw.githubusercontent.com/tinymovr/Tinymovr/master/hardware/README.md).
- Type: maker's statement. Confidence: high.

**13. ODrive and MESC took the same path.**
- ODrive's public firmware covers v3 only and "is no longer under active development". Newer source is not public.
- MESC's author paused the public repository and moved further work to private ones, blaming automated copying of his techniques.
- Source: `vendor/ODrive/README.md`; [MESC README](https://raw.githubusercontent.com/davidmolony/MESC_Firmware/master/README.md).
- Type: makers' statements. Confidence: high.
- **What we conclude (our judgment):** three of the independent open drive projects we looked at closed their newer work. moteus also depends mainly on one person (topics/SUPPLY.md). Its licence keeps published versions usable, but does not promise future ones.

**14. The new "open" BPI-JC10 joint drive is not fully open yet.**
- Value: announced 2026-12-02 at 48 V, 6 A rms rated and 28 A rms peak, with two angle sensors. The article promises schematics. The repository we listed has firmware source, but no schematic, no board file and no licence file. It also contains a compiled library, `libServoControl_Lib.a`.
- At least one source file carries a BSD-3-Clause notice from the chip maker.
- Its "STO" is a pin read by the program. It is compiled in only by option, so it does not protect against a frozen program.
- Source: [article](https://www.opensourceforu.com/2026/12/bpi-jc10-brings-open-source-motor-control-to-robotic-joints/); [file list](https://api.github.com/repos/BPI-SINOVOIP/BPI-JC10/git/trees/HEAD?recursive=1); [PROTECT.c](https://raw.githubusercontent.com/BPI-SINOVOIP/BPI-JC10/main/User/03_Source/PROTECT.c).
- Type: code and file reading. Confidence: medium. The documentation site gave us no content, so the schematic may be there.

### Research boards

**15. An open robot was stopped every 17 minutes by its own safety timer.**
- Value: in the ODRI micro driver firmware, a time counter overflows and looks like a lost link. By hand: the counter is multiplied by 1,000 in 32 bits, so it wraps after 2³² / 1,000 = 4.29 million ticks. At 4,000 ticks a second (the page summary's figure, not checked in the code) that is 1,074 s, or 17.9 minutes. A project member had seen stops at about 17 minutes. The issue is still open.
- Source: [issue 13](https://github.com/open-dynamic-robot-initiative/udriver_firmware/issues/13), 2022-10-07.
- Type: user report with a cause found in code. Confidence: high.
- Use: our watcher and stop boards need a test that starts their clocks just before overflow. Short simulations would miss this.

**16. The Berkeley humanoid's drive firmware relies on a software timer.**
- Value: after 1,000 ms without a message it goes to a damping mode. The hardware break inputs are switched off. Voltage limits are loaded, but we found no comparison in the three files that would do it.
- Source: Recoil firmware, MIT: [`app.c`](https://raw.githubusercontent.com/T-K-233/Recoil-Motor-Controller-BESC/main/Recoil-Motor-Controller-B-G431B-ESC1/Core/Src/app.c), `main.c`, `motor_controller.c`, `powerstage.c`.
- Type: code reading through a page-reading tool. Confidence: medium. We did not read `current_controller.c`.
- Use: do not treat "it runs on a published humanoid" as proof that a drive is protected.

### Current sensing

**17. Most of these drives see current in steps of about 80 mA. The c1 is four times finer.**

One code = 3.3 V / 4,096 / (sense resistor × amplifier gain). For 0.5 mΩ and gain 20: 0.806 mV / 0.010 Ω = 80.6 mA.

| Drive | Resistor and gain | One code | Source |
|---|---|---:|---|
| moteus n1, x1, r4, r5 | 0.5 mΩ, 20 | 80.6 mA | `bldc_servo_structs.h:513-515`, `drv8323.h:328` |
| moteus c1 | 2 mΩ, 20 | 20.1 mA | same |
| VESC 60/75 | 0.5 mΩ, 20 | 80.6 mA | `hwconf/trampa/60_75/hw_60_75_core.h:131-135` |
| SOLO PICO | not published | "accuracy" 16 mA | manual, p. 18 |
| SOLO MEGA | not published | "accuracy" 80 mA | manual, p. 18 |

- Type: code reading plus hand sum (12-bit, 3.3 V assumed for all). SOLO is the maker's claim. Confidence: high for the settings, low for SOLO: its "accuracy" is probably one step, not a true error.
- **None publishes noise as a specification.** The S1 data sheet page we opened gives no sensor noise or accuracy.

## Contradictions with our pages

| Page and line | It says | The source says |
|---|---|---|
| EVIDENCE-DRIVES.md:57, ARCHITECTURE.md:212, topics/PACKAGE.md:24 | Update the n1 to "firmware 1.1 or newer" | 1.1.0 and 1.1.1 are marked erroneous. The gate fix is listed under 1.1.2. The bus fix needs 1.2.1. The low-current fix is unreleased |
| MARKET.md:89 | SOLO Pico: "No stop input mentioned" | The manual gives it a torque-off input, with timing |
| MARKET.md:5 | 12 of 64 entries have a hardware torque cut-off | At least 13, with the PICO. The MEGA is only a note in that table |
| `independent/commercial/market/market.csv:197-208` | Files SOLO under "without a documented hardware torque-off" | Same manual |
| topics/SUPPLY.md:22 | "Firmware is GPL" | Frozen at 3.0.0. Closed from 3.1. The README now gives MIT for the old firmware |
| VETO.md:56, watchdog table, moteus row | Timer stop input: "None possible" | True for boards on sale. For a fork, the firmware accepts timer 1, but a break there shorts the windings |

**Evidence for our current advice:** the maker answered and fixed issue 124 on the day it was filed (2026-12-04). Optional limits for position and speed error (codes 49 and 50) are in the stock firmware since 2026-03-29. No rival we read is both open and better protected in hardware.

## What remains unknown

- **How often any of these drives fails.** One web search for burned moteus boards found no user report. We did not search Discord, and most of the older issue list was cut off. This is not evidence of reliability.
- **SOLO's true stop time,** its behaviour with a frozen program, and whether an outside body checked the input.
- **Whether moteus works on timer 1.** The change only maps the interrupt.
- **ODrive S1 and Pro reset access.** Still no schematic.
- **How moteus's latest unreleased code behaves on hardware.** Our emulator cannot show the amplifier step.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

**A. Does the low-current fix matter on our n1?**
- Why: small torque steps depend on it, and no release has it.
- Method: motor off, then enabled at zero current. Log raw phase readings over 50 enables, first with 1.2.1, then with a build that has `3881a71`.
- By hand: a step of one code is 80.6 mA. Average 1,000 readings with 2 codes of noise: 2 / √1,000 = 0.06 code, so a one-code step is clear. This assumes independent readings.
- Would change our minds: no step above 0.2 code on either build. Then the release is good enough.
- Load: hardware, bench supply, no loaded joint. Priority: high, as part of the first noise test.

**B. Clock overflow in our watcher, stop board and firmware patches.**
- Why: finding 15 stopped a real robot for no reason.
- Method: list every time counter, its width and rate. Start each one 1 s before it wraps and run the healthy case.
- By hand: a 32-bit millisecond counter wraps after 49.7 days, a microsecond one after 71.6 minutes.
- Would change our minds: any false stop or missed stop across the wrap.
- Load: light. Priority: medium. The stop board already passed in emulation, so test the three other counters named in [SECOND-3.md](SECOND-3.md).

**C. A fail-safe reset lead for moteus.**
- Why: on SOLO an open wire stops the motor. **Fell in the second review:** our stop-board design already reads a broken or shorted lead while running. No board has shown it.
- Method: design a small circuit at the drive that pulls reset low unless it receives a live signal. Simulate wire open, wire shorted, lost ground, lost supply and motor noise.
- By hand: the 0.1 µF capacitor on reset with a 100 Ω switch gives a time constant of 10 µs, so the added parts should not set the stop time.
- Would change our minds: the circuit trips on motor noise, or it cannot get power at the debug connector.
- Load: light simulation, then hardware. Priority: none, fallen. FAULTWIRE.md already makes the firmware stop wire fail safe. This does the same for the reset path.

**D. A moteus fork with a hardware break input.**
- Why: it would close the "proper stop input" gap without a full custom drive.
- **Fell:** a timer break shorts the windings, so the all-off line comes first. Kept as a record.
- Method: on paper, check whether the present processor's timer 1 pins are free for six gate signals, and what they are used for now. Then run the vendor code on timer 1 in the emulator.
- Expected: possible in principle, since the firmware accepts the timer. Pin conflicts are the likely obstacle.
- Would change our minds: the pins cannot be freed. Then a revised board gains only a header to the all-off line.
- Load: light, then heavy. Priority: none, fallen.

**E. Ask SOLO's maker three questions.** Not sent; it needs the owner's yes. What is the maximum time from input low to transistors off? Does it work with the processor stopped? Who tested it? Priority: low, unless a closed drive becomes acceptable.

## Sources opened

| Source | What we read |
|---|---|
| Local moteus source, `dfd74db` | Fault list, timer code, sense settings, timeout, watchdog search, changelog, gate-fault and wiring guides |
| Local VESC source, `87253a9` | `timeout.c`, break-input code, current trips, defaults, board settings |
| Local ODrive source, `3a2e4dd` | README, changelog top, current trip, watchdog, end-stop page |
| moteus on GitHub | Live changelog, releases, issue 124, pulls 109, 112, 121, commit `16af9a2`, part of the issue list |
| VESC on GitHub | Issues 995, 1009, 1038, pull 1041, first part of the open list |
| ODrive documents and forum | ENABLE page, changelog, S1 data sheet page, one thread |
| SOLO PICO and MEGA manuals | Text of ratings, connector, torque-off and conformity pages. Saved in `docs/datasheets/library/` |
| STSPIN32G4 data sheet, DS13630 Rev 3 | Short-circuit check, fault output, timer pin table. Saved in the same folder |
| Tinymovr | README, `SAFETY.md`, hardware README, releases |
| Recoil firmware | `app.c`, `main.c`, `motor_controller.c`, `powerstage.c`, licence record |
| ODRI micro driver firmware | Main control file, file list, issue list, issue 13 |
| BPI-JC10 | One article, file list, `PROTECT.c` |
| MESC, RoboMotor | READMEs only. RoboMotor is MIT, 24 V, so below our supply voltage |

GitHub and web pages were read through a tool that summarises them, so exact wording may differ. Local files and PDFs were read directly.

**Could not open:** SOLO's own shop (checks were rate-limited), Banana Pi's product page (same) and documentation page (title only), DeepWiki's MESC page (error 429), the ODrive homing page (error 404), ODRI's board issue list (error 403).

**Search summaries only, not opened:** the VESC statement that newer board layouts are not released, and reseller prices for SOLO. Treat both as unverified.
