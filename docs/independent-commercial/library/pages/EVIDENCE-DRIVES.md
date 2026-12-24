# Page corrections: EVIDENCE-DRIVES, MARKET, OPEN-HARDWARE, BUILDOPEN, FORK, MINCUSTOM, SECONDDRIVE

**The advice on these seven pages stands: buy moteus, copy nothing yet, keep VESC as a fallback.** The four corrections that matter most:

1. **FORK:5.** It offers our stop wire on bought boards without an exception. On an n1 r1.1 or r1.2, on the pins we chose, even an ordinary stop order through that wire should fail. This is a reading of circuit and code, not a test.
2. **OPEN-HARDWARE:74.** It sends the reader to our "repaired, combined" patches as if they were finished. In all of them the restart lock ignores a reset by our own stop board.
3. **EVIDENCE-DRIVES:57.** "Firmware 1.1 or newer" is the wrong instruction for an n1. The maker marks 1.1.0 and 1.1.1 as erroneous. The gate-drive repair starts at 1.1.2. Our rule is 1.2.1 or newer, because that release also repairs lost replies.
4. **FORK:138 and FORK:97.** The copy's stop latch blocks a frozen program that wakes up. By code reading it does not block a drive that has restarted and receives a motion order.

Checked 2026-12-23 by reading pages, code, data sheets and web pages, with hand sums. Nothing was run, built or measured. The seven pages were not edited. A second reader then corrected this page; the changes are listed at the end.

**Coverage.** All seven pages were read in full. The library was searched for their names and main topics. A finding that names neither may have been missed.

**Classes.** WRONG NOW: contradicted by code, data or a source. NEEDS RERUN: rests on an unsuitable input. WEAKER: a limit is missing. STRONGER: more is known now. STALE LINK: none found, but link targets were not tested one by one.

**Evidence column.** "Opened" means I read the source myself. "Page tool" means a web page read through a summarising tool. "Library only" means I did not reopen the source. Library paths start at `docs/independent-commercial/library/`, code paths at `independent/commercial/`.

## EVIDENCE-DRIVES

| Line | Sentence now | What is wrong | Evidence | Replacement | Class |
|---|---|---|---|---|---|
| 57 | "Before using an n1, update it with `moteus_tool` to firmware 1.1 or newer." | 1.1.0 and 1.1.1 are "erroneous" releases. The gate fix is listed under 1.1.2, so that is the floor for this fault. Version 1.2.1 also repairs lost replies | open/SECOND 2; field/SECOND 1 and 3. Opened: `vendor/moteus/CHANGELOG.md`. Page tool: [releases](https://github.com/mjbots/moteus/releases), 1.2.1 is the latest | **Before using an n1, update it with `moteus_tool` to firmware 1.2.1 or newer, and record the git hash.** Joints that carry our patches need our pinned source. | WRONG NOW |
| 57 | "The tool also corrects the saved setting" | Only if the n1's gate settings were never changed by hand | field/issues 2 and field/SECOND (library). Opened: `moteus_tool.py:185-187` gives 200 and 100 | The tool also corrects the saved setting if nobody changed it. It skips this when you restore an old settings file. Afterwards read back `idriven_hs_ma` 200 and `idriven_ls_ma` 100. | WEAKER |
| 56 | "Our pinned source has the fix, but boards with older firmware may not." | True, but it suggests that a newer release would help. The newest release lacks the fix too. On an n1 the fault began with 1.1.0; older n1 firmware lacks it but has the gate fault | field/issues 1; field/SECOND-1, finding 1; audit/field W5. Opened: CHANGELOG lists it under "Unreleased"; pin `fw/drv8323.cc:422` sets `reg7 = 0`. Page tool: no release note names it | Our pinned source has the fix. The newest release, 1.2.1, does not. An n1 has this fault only from firmware 1.1.0 on, but older firmware has the gate fault below. The maker gives no size for the step. | WEAKER |
| 30 | "x1 \| 0.36 A RMS, or 4.5 codes \| MV, no raw data" | The maker looked at each phase, but published only the sum of the three, 0.62 A, and divided it by √3. That assumes independent phases. A motor does not feel that sum, so its torque noise stays unknown | sensing/noise 4; sensing/REVIEW 4; sensing/SECOND-1. Opened: `vendor/moteus/fw/test/simulation_fixture.h:195-201` | x1 \| about 0.36 A RMS, or 4.5 codes, **worked out by the maker** from a three-phase sum of 0.62 A. It assumes that the phases are independent \| MV for the sum, estimate per phase | WEAKER |
| 141 | "x1 noise of 4.5 codes \| The vendor's own bench figure, now tied to x1" | Same as line 30 | Same | x1 noise of 4.5 codes \| Derived by the vendor from a three-phase sum on an x1 rig. No direct phase figure is published | WEAKER |
| 65 | "ODrive v3 \| 50 to 100 mA RMS" | The same person later gave a higher figure | sensing/noise 1. Page tool: [topic 6778](https://discourse.odriverobotics.com/t/information-on-the-current-control-loop-structure/6778), post 11, 2021-04-04 | Add a row: ODrive, version not named \| about 0.25 A RMS at 8,000 readings a second and default gain \| VS, no data. It may not conflict, because the first figure has no bandwidth. | WEAKER |
| 112 | "Continuous current, bare board then best cooling: c1 5 and 15 A, n1 9 and 26 A, x1 25 and 62 A" | The maker's conditions are missing. Our joints are hotter and run at a higher voltage | heat/drive 1 and 2; heat/SECOND 3. Library only for the post. By hand: n1 with the 5 V fan at 40 °C air, 37.8 V and 20 kHz holds about 11.6 A with the factory current limit, and 9.6 A with our 20 A limit | Add: "at 24 V, with the air apparently at 25 °C. At 37.8 V and 40 °C the n1 with its 5 V fan holds only about 12 A by hand, and about 9.6 A with the 20 A limit in our own settings." | WEAKER |
| 116 to 131 | The failure table names no moteus case | A reader could conclude that there are none. Three projects say they lost one | field/REPORT 12. Page tool: [arm](https://github.com/rioharper/armature/issues/83), [rover](https://github.com/TrickfireRobotics/viator/issues/52), [garden robot](https://digitalhabitat.github.io/gardenbot/systems/steering-system/steering-motor-controller) | Add a row: Controller lost, three projects, no cause confirmed. Their own guesses: braking into a supply that cannot absorb it; "most likely" no current limit; none \| moteus, mostly without a board name. | WEAKER |

## MARKET

| Line | Sentence now | What is wrong | Evidence | Replacement | Class |
|---|---|---|---|---|---|
| 89 | "SOLO Pico 16A … No stop input mentioned" | Its manual describes a torque-off input | open/SECOND, text repair; open/drives 6. Opened: SOLO PICO manual V1.0.1, pp. 34 to 37 | **Has a torque-off input.** Open or grounded means off. The input must be low for at least 200 µs, which the manual calls the activation time. It gives no guaranteed longest time. The maker calls it "hardware level"; the circuit is not shown, and we found no safety certificate | WRONG NOW |
| 5 | "Twelve of the 64 entries have a hardware torque cut-off." | The Pico is a thirteenth, on the maker's word | Same. Opened: `market/market.csv`, 12 products in that class, the Pico outside it | Twelve of the 64 entries have a hardware torque cut-off. **By its maker's word the SOLO Pico is a thirteenth;** its manual does not show the circuit. | WRONG NOW |
| 10, 62 to 64, 69, 122, 155 | "Arm \| 6.9 ms", "about 2 ms (arm)", and the arm's degrees | The example arm has 0.05 kg·m² with a 3.2 N·m load. By hand, a weight 0.4 m out with that load has 3.2 ÷ (9.81 × 0.4) × 0.4² = 0.13 kg·m² | The same fault as in followup/true-arm, applied here by me. Opened: `market/check.py:51`, `revb/profiles.json`. By hand: (12 + 3.2) ÷ 0.13 = 117 rad/s², so 0.414 × 5 ÷ 117 = 18 ms | Add under line 72: "The arm limit is for a compact load, 0.05 kg·m². With the weight at the hand it is about 18 ms by hand. That does not make the whole stop shorter: a watcher that waits for a speed error notices a heavier arm later, and once the motor lets go the arm falls until the brake grips. Not rerun." | NEEDS RERUN |
| 58 | "it travels about 59° … 64 to 76°", and "about 9°" from rest | The heavy joint has 0.2 kg·m². An arm with the weight at the hand has about 0.70. At speed it goes further, from rest less far | followup/true-arm: the sign changes near 2 rad/s. Opened: `studies/faults/joints.py:19`, `market/check.py:51`. By hand, with the brake torque that the page's own 9° and 59° imply (about 29 N·m): about 2.5° from rest, and very roughly 100° from 6.25 rad/s. The second is too high, because the load shrinks as the arm leaves level. A standing knee, 0.24, is close to the model | Add: "These figures suit a standing knee. An arm with its weight at the hand goes further from this speed, and less far from rest. Not rerun." | NEEDS RERUN |
| 80 | "a power-stage failure can still turn the motor by up to 180 electrical degrees" | An independent guide says the same in general, and adds that certified torque-off does not hold a load | standards/which 6 and its correction note: [IFA Report 4/2018e](https://www.dguv.de/medien/ifa/en/pub/rep/pdf/reports2018/report-gesamt.pdf). Library only | Add: "A German accident insurers' guide also warns of one short jerk, and that a load needs a brake. At our geared joint 180 electrical degrees is only about 0.6°, by hand: 180 ÷ 20 pole pairs ÷ 15." | STRONGER |
| 97 | "The moteus pinout drawings for r4 and n1 label pin 2 as ground, while the design files connect it to reset" | A third source exists: the maker's written pin list says reset | field/revisions 1 and 2. Library only | Add: "The maker's 2024 written pin list also says reset." Keep the meter check. | STRONGER |

## OPEN-HARDWARE

| Line | Sentence now | What is wrong | Evidence | Replacement | Class |
|---|---|---|---|---|---|
| 74 | "Use only its repaired, combined files." | Those files still have known faults. The lock closes only after a watchdog reset | patches/SECOND 1 and 4; pages/PATCHREVIEW 15 and 91. Opened: `studies/patchreview/combined/first.patch:318`, which tests two flags | Do not use the first versions at all. The repaired, combined files are for a bare board, and **still need a lock that closes after every restart** before a motor is connected. | WRONG NOW |
| 109 | "Only C-QDD publishes that much" | Another open module reports 44 N·m for 60 minutes | open/robots 11; SECOND-1. Opened: [ROMOMO test report](https://raw.githubusercontent.com/Roboparty/ROMOMO/master/modules/RMM10062/test/en/RMM10062-2E-Test-Report-V1.0.en.pdf): 80 rpm, 24 °C, motor 107 °C, temperature protection off | C-QDD publishes that much, but we found neither its files nor its top speed. ROMOMO reports 44 N·m for 60 minutes, turning at 80 rpm in a limit test. A standing hold is not shown, and its files are incomplete. | WRONG NOW |
| 56 and 85 | "VESC6_OPEN_HARDWARE board \| MIT, no other notes found" | Three firmware files in that folder carry VESC's GPL notice | open/licences 7. Opened: `docs/reference/vesc6_open_hardware/Software/hwconf/`, headers of `hw_V6OHW.h`, `_core.h`, `_no_limits.h` | MIT for the board. Three firmware files in its folder are GPL-3.0-or-later \| Keep the notice, and treat those files as GPL | WRONG NOW |
| 55 | "VESC firmware \| GPL-3.0-or-later" | The tree also holds ST driver files under ST's own terms, which conflict with the GPL as we read them | open/licences 4; open/SECOND 6. Opened: 40 files name "Liberty SW License" (20 files stored twice, per the library). The clauses: library only | GPL-3.0-or-later, plus ST driver files under ST's own terms \| Do not hand out a compiled program until that is settled. Not legal advice | WEAKER |
| 59 | "its terms limit sharing to 10 files without permission" | True, but no action follows. All four SnapEDA parts on these boards are connectors | open/SECOND 6; SECOND-3. Opened: my search finds the name in 35 files under c1, x1 and r5, as line 52 says | Add: "Before a public fork, replace the four connector drawings with KiCad's own, checked against the data sheets, and publish one board version only." | STRONGER |
| 102 | "Michigan 7.5:1 … 4.4 N·m continuous, 57 h" | The growth in play is missing | gears/play 7, sections 3.5 and 4.5 of [2202.12395](https://arxiv.org/pdf/2202.12395). Page tool: the abstract says only that play rose modestly | 4.4 N·m continuous, under $200. In 57 h play grew by about 13 mrad per actuator, 0.25 mrad an hour | STRONGER |
| 82 | "The processor in every moteus board was out of stock at DigiKey, with a 52-week wait." | Still so on 2026-12-23. The x1's gate driver was also at 0 there | cost/prices 3. Library only | Add: "On 2026-12-23 the x1's gate driver, DRV8353S, was also at 0 at DigiKey UK, with 2,000 expected in October 2027." | STRONGER |

## BUILDOPEN

| Line | Sentence now | What is wrong | Evidence | Replacement | Class |
|---|---|---|---|---|---|
| 117 | "Three kinds of part may be real shortages." | The x1's gate driver has since run out at DigiKey | cost/prices 3. Library only. Opened: `studies/buildopen/shortages.csv:364`, 456 of DRV8353SRTAT at JLCPCB in our earlier reading. That covers the 112 needed for 100 x1 boards, if the last letter marks only the packing, which we did not check | Keep "three". Add at the end: "On 2026-12-23 DigiKey UK also had no DRV8353S, the x1's gate driver. JLCPCB had 456 of a near-identical part number earlier, so check both on the day." | WEAKER |
| 81 | "VESC6 open hardware \| MIT" | See OPEN-HARDWARE:56 | Same | VESC6 open hardware \| MIT; three firmware files are GPL | WEAKER |
| 143 | "Stop without trusting the processor \| None. Hold reset low" | The reset lead is enough to stop. To stay stopped, the firmware needs a repair | followup/lock-after-reset; drive-bought-or-copy-VERDICT2, fact 3. Library only for the 32 to 59 ms | None on the board. Hold reset low. After release, a motion order can restart the motor in about 32 to 59 ms unless our firmware lock is repaired | WEAKER |

## FORK

| Line | Sentence now | What is wrong | Evidence | Replacement | Class |
|---|---|---|---|---|---|
| 138 | "Program frozen, RUN removed, RUN returns \| Stays off." | True for a frozen program. After a processor restart, a motion order raises the enable pin and sets the latch again | drive-bought-or-copy-VERDICT2, fact 1. Opened: FORK:97; `vendor/moteus/fw/bldc_servo.cc:346-347`. Not simulated | Stays off. Without the latch it drove again. **Not tested: a drive that has restarted. By code reading, the next motion order starts it once RUN is back, so the copy needs our repaired firmware lock too.** | WEAKER |
| 8 | "the same kind of stop without about 170 added lines of firmware" | The lines go, but a restart lock is still needed | Same | Add after "firmware": "A lock after a restart is still needed, and that is firmware." Keep the rest of the line: it already says that this stop works when the program is wrong, and that the reset wire loses the position count. | WEAKER |
| 5 and 163 | "our stop wire on two spare pins … makes the motor let go when it falls out"; "does most of what the stop circuit does" | Not on an n1 r1.1 or r1.2: two resistors join the two pins, so the stop pin follows the health pulse. Our board stops by letting go of the wire, so **an ordinary stop order fails as well as a broken wire**. On a c1 the AUX1 connector is not fitted | field/SECOND 8 and 10 (clash settled there); field/SECOND-2, 8; pages/PATCHREVIEW, FAULTWIRE 39. Opened: `hw/n1/r1.1` and `r1.2/moteus_n1.brd`, R33 and R34, 2 kΩ, share a net. The missed stop is a hand estimate and code reading | Add: "**Do not use AUX1 pins D and E for it on an n1 r1.1 or r1.2.** Two resistors join those pins there, so on paper neither a stop order nor an opened wire stops the motor. The start test should show it, and the reset wire still works. Buy r1.3. On a c1, solder the AUX1 connector first or use AUX2." | WRONG NOW |
| 104 | "Both lines must be cut." | Right. One wrong shortcut is worth naming | open/SECOND 1. Opened: `bldc_servo.cc:1320-1332`: `DoBrake` and `DoHiz` differ only in the driver line | Add: "Do not use a timer break as the stop. It shorts the motor windings, and a short does not hold a load." | STRONGER |
| 207 | "Sharing the drawings themselves needs credit and has limits" | See OPEN-HARDWARE:59 | Same | Add: "Simplest: replace the four SnapEDA connector drawings with KiCad's own before publishing." | STRONGER |

## MINCUSTOM

| Line | Sentence now | What is wrong | Evidence | Replacement | Class |
|---|---|---|---|---|---|
| 71 | "Lead unplugged, its 3.3 V lost … \| Can run \| Can run" | True for this page's watcher. The later stop board reads the lead while running and closes the brake | open/SECOND, card B. Opened: [STOPBOARD](../../topics/STOPBOARD.md) 204 | Add under the table: "The later [stop board](STOPBOARD.md) sees an unplugged lead while running and closes the brake. It still cannot stop that motor through the lead. An open ground may go unseen." | WEAKER |
| 73 | "A fault that appears during running stays hidden until the next start." | Still true for the watcher on this page. The later stop board removes one case, a broken lead | Same | In this design, a fault that appears during running stays hidden until the next start. The later stop board finds a broken lead at once, on paper. | WEAKER |
| 7 | "the plan pays off below about 0.6 false stops per branch in 500 hours" | The mark rests on a guess that 1 brake in 100 fails | standards/numbers 11. Opened: `studies/faulttree/params.py:59`, `tree.py:105`; [GUARD](../../topics/GUARD.md) 206, which reran it | Add: "Both limits assume that 1 brake in 100 fails when needed. With 1 in 1,000 the first becomes 6.7. With 1 in 10 it becomes 0.03. No joint brake has been tested." | WEAKER |
| 7 | "one of its checks stops healthy arms" | GUARD names two limits that do not suit the new motors, and a third was found | pages/WATCHMORE, GUARD 5. Opened: GUARD:5 | On the ones we now recommend, one of its checks stops healthy arms and needs [a new limit](../../topics/FALSESTOP.md), and two others need new limits as well. | WEAKER |
| 39 | "We have not checked that a ready-made sensor board exposes that pin" | One seller's listing shows six pins and no pulse pin | angle/sensors, contradictions. Library only: a search extract, the page is gone | One seller's listing showed six pins and no pulse pin. Check the board before buying; you may have to solder to the chip. | STRONGER |
| 41 | "Treat n1 and r4 as unconfirmed." | The maker's 2024 pin list agrees with the board files | field/revisions 1 and 2. Library only | The maker's 2024 written pin list and every board file say reset. Only the drawings of n1 and r4 differ, so a meter reading is all that is missing. | STRONGER |
| 50, 54 to 59 | Speed gained: 3.9, 5.5, 6.0 and 14.8 rad/s, after "15 ms" to notice | The load has 0.2 kg·m². A weight 0.4 m out has about 0.70. It gains speed more slowly, **but the watcher then also notices later**, because it waits for 1.9 rad/s | followup/true-arm. Opened: `joints.py:19`, `studies/mincustom/spice.json`, MINCUSTOM:50. By hand, gravity helping: 55.7 N·m ÷ 0.715 kg·m² = 78 rad/s² instead of 260. Noticing takes 1.9 ÷ 78 + 4 ms = 28 ms, not 11. Speeds: 1.9 + 78 × (4 ms + 0, 6.3, 8 and 42 ms) = 2.2, 2.7, 2.8 and 5.5 rad/s. The same rule for the present load gives 2.9, 4.6, 5.0 and 13.9 | Add: "These suit a compact load. With the weight 0.4 m out and the same watcher limit, we get about 2.2, 2.7, 2.8 and 5.5 rad/s by hand. The watcher then needs about 28 ms, and its limit sets most of the speed. The order does not change. Not rerun." | NEEDS RERUN |
| 59 | "Main contactor (a large relay) alone, 42 ms" | It assumes 10 ms to open. The chosen contactor's stated maximum is 12 ms | switch/mechanical F3 and F4. Opened: `spice.json`, "10 ms release plus 32 ms drain" | Main contactor (a large relay) alone, 44 ms with the GV24's 12 ms maximum. By hand 15.3 and 11.9 rad/s. A small change. | WEAKER |
| 75 | "Cut together, a stuck drive can push the supply over 200 V" | That run holds only the drive's own small capacitors and leaves out its diode | pages/SHORT, REGEN 124. Opened: `studies/resetstop/motor.py`, `CAP` and `KEEP` | Cut together, a stuck drive can push the supply over 200 V if only its own small capacitors catch the energy, or to about 63 V by hand with 1.2 mF beside it. Both pass the 54 V limit. | WEAKER |
| 112 | "The low settings may trip falsely in hard work" | It has since been counted | Opened: [CURRENTCHECK](../../topics/CURRENTCHECK.md): 173 of 200 machines passed 81 A | The lowest setting would probably trip in hard healthy work: 173 of 200 simulated x1 machines passed 81 A, where some parts trip. | STRONGER |

## SECONDDRIVE

| Line | Sentence now | What is wrong | Evidence | Replacement | Class |
|---|---|---|---|---|---|
| 140 | "We did not check whether VESC boards or their processor can be bought. This does not yet solve the 52-week lead time." | Two of our pages did check | Opened: OPEN-HARDWARE:85, BUILDOPEN:46 and 52 | On 2026-12-22 DigiKey UK showed 37,996 of the VESC processor, with a 52-week maker's lead time, and similar boards were listed at $74 to $136 in a search index. So VESC helps while stock lasts. It does not remove the risk. | WRONG NOW |
| 142 | "Our code compiled with VESC firmware … is in `second/vesc/` under GPL-3.0-or-later." | The compiled library also contains eight ST files under ST's own terms | open/licences 4; open/SECOND 6. Opened: `adapters/vesc/build.sh:41` | Add: "Do not hand out the compiled library for now. It contains eight ST driver files whose terms conflict with the GPL, as we read them." | WEAKER |
| 81 to 87 | The list of what VESC cannot do | It leaves out what VESC does better: a hardware watchdog, a timer that resets the processor when the program stops feeding it. Stock moteus has none | open/drives 3 and 8, REVIEW. Opened: `vendor/bldc/timeout.c:54-84`; a search of `vendor/moteus/fw` finds no watchdog set up. By hand: 4 × 141 ÷ 32 kHz = 17.6 ms, and 12 to 33 ms over the clock's range | Add below the list: "VESC also has something stock moteus lacks: a hardware watchdog, about 18 ms nominal and 12 to 33 ms over the chip's range. It does not hold a load. Our own patch adds a faster one to moteus." | STRONGER |
| 115 | "Answer each command, with its mark." | An answer does not reject an old order. VESC restarts its time-out on every accepted set command, new or repeated | orders/protocols F2; orders/SECOND, change 1. Opened: `vendor/bldc/comm/comm_can.c`, set commands call `timeout_reset()` | Answer each command, with its mark. Refuse a command whose number is not newer than the last, **and let a stop order clear the stored number. Without that rule a restarted computer stays locked out.** | WEAKER |

## Checked claims that still stand

**EVIDENCE-DRIVES**
- The source count, 11, 3, 14 and 14, matches its own table (recounted).
- Lines 33 and 200: the noise model names an x1 rig at 18 V with an mj5208 motor (`simulation_test.cc:1310-1317`).
- Line 57: the damage was mostly at 36 V and up, with poorly soldered motor wires (library).
- Lines 63, 64, 69 and 71 agree with sensing/noise 2 and 11 (library).
- Line 91: 95% of errors under 0.39 N·m, upheld by the gears and guesses reviews (library).
- Line 114: 57 hours without failure (library).
- Line 162: nobody has published a c1 noise figure that we could find. Two separate library searches agree.

**MARKET**
- About 15 µs, or 61 µs with leakage. A blind estimate gave 15.5 µs for the typical case (blind/stm32-reset-COMPARE). Neither is a measurement.
- Line 58 already uses the 24 to 32 ms brake.
- Line 70: the leg's 11.2 ms. The model's 0.2 kg·m² is close to a standing knee.
- Lines 75, 137 and 159: 353 µs, 87 V, 374 mA, 0.24 N·m and seven times the price (sums reread in `market/check.py`).
- Line 99: ODrive's ENABLE pin is not an emergency stop (library).
- Line 124: "unproven on a hard short". TI's own test ran at about a fifth of our current (stopboards/cutting 8, library).

**OPEN-HARDWARE**
- Totals in lines 3, 25 and 26 match FIRSTJOINT, STOPBOARD and SCHEDULE today.
- Lines 97 to 99: Berkeley's 23 mrad and 319 N·m/rad, and COMPAct's 10 and 45 mrad, agree with gears/play 8 (library).
- Line 52: 35 files name SnapEDA (recounted).
- Line 86 agrees with SECONDDRIVE.

**BUILDOPEN**
- Line 158: $155 − $15,500 ÷ 500 = $124.
- Line 109: DigiKey still had no processors on 2026-12-23 (library).
- Line 88: no board source for Tinymovr, ODrive S1 or Pro (open/drives 12 and 13, library).

**FORK**
- "Do not start either copy yet." Both verdicts on bought or copied drives agree.
- Line 91: a stop lets go and does not hold. The brake needs 24 to 32 ms (STOPBOARD 192).
- Line 179: "about 55%" fits OPEN-HARDWARE:25, which guesses that a copy needs a second try 45% of the time. SCHEDULE.md no longer prints the 55% itself. It is our guess, not data.

**MINCUSTOM**
- The warning in line 5 that the watcher is too small and too cheap. STOPBOARD 79 gives 42 pins at most, against 48 needed for two joints.
- Line 7: 24 and 4.5 false drops in 500 hours match WATCHER as corrected.
- Line 153: B is not proven for a hard short.

**SECONDDRIVE**
- Line 68: VESC shorts the windings until the braking current reaches the set value (`mcpwm_foc.c:3330-3350`, opened).
- Line 75: the position message carries an angle only (`comm_can.c`, opened).
- Line 87: the time-out is 1 s and the brake current 0 A as delivered (`appconf_default.h:27-31`, opened).

## Not checked

- Shop prices and stock. Library price readings are one shop on one day.
- The certificates, and the Novanta, maxon and Nanotec pages.
- The simulation results behind BUILDOPEN, FORK and SECONDDRIVE. No stored rows were recounted.
- The legal effect of any licence.

## Changed by the second reader

I opened the page line for every WRONG NOW and WEAKER row, and the code or data behind most of them. **No advice changed. One replacement was unsafe as written, several went too far, and five classes were too harsh.** Nothing was run.

**Replacements repaired**

- **FORK 5 (now 5 and 163):** the first version said that an opened stop wire "may go unseen" on an n1 r1.2. The evidence is worse: a normal stop order should fail too. The r1.1 board has the same two resistors. This now leads the page.
- **SECONDDRIVE 115:** "refuse an old number" alone locks out a restarted computer. The library had already rejected that bare rule. The restart rule is added.
- **MINCUSTOM 54 to 59:** "about 3.3 times smaller" was wrong. It kept 15 ms to notice the fault, but a heavier arm is noticed later. The gain is 1.3 to 2.5 times, by hand.
- **MARKET 62 to 155:** "the arm is easier to protect" did not follow from a longer limit. Line 10 repeats the 7 ms and was missing.
- **MARKET 58:** from rest, a real arm goes less far, not further. Both directions are now given.
- **EVIDENCE-DRIVES 56:** "no release has it" was too broad. n1 firmware before 1.1.0 never had this fault.
- **EVIDENCE-DRIVES 30:** the maker did look at single phases. Only the sum was published.
- **EVIDENCE-DRIVES 112:** 12 A holds with the factory current limit. With our own 20 A limit it is 9.6 A.
- **BUILDOPEN 117:** a fourth shortage was not shown. JLCPCB had enough of a near-identical part number for 100 boards.
- **Smaller wording:** EVIDENCE-DRIVES 57 and 116, MARKET 5, 80 and 89, FORK 8, MINCUSTOM 7, SECONDDRIVE 81, and OPEN-HARDWARE 85 beside 56.

**Moved from WRONG NOW to WEAKER,** because the sentence is true as far as it goes: EVIDENCE-DRIVES 30, 56 and 116, MINCUSTOM 59 and 73.

**Not reopened by me:** the web pages, shop stock, the ST licence clauses, the IFA guide, the ROMOMO report and the seller's sensor listing. For these I compared the row with the library page only.
