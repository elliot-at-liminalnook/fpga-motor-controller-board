# Page corrections: WATCHMORE, WATCHER, WATCHDOG, GUARD, GUARDPACK

**The advice to buy drives and add a stop board stands. Five entries are wrong now, nine need new runs, 24 claim more than was shown, and one is stronger than the page says.** The three that matter most:

1. **WATCHDOG:145.** A drive stays locked after a *watchdog* reset only. After a reset by our own stop board, the lock is open.
2. **GUARDPACK:21.** One of the "four tests" in the drive cannot see any slip on the heavy joint. Its limit is wider than the largest possible slip. So part of the page's blind spot at rest is our own setting.
3. **GUARDPACK:7 and GUARD:7.** The 71 to 106 mm for a frozen drive was not taken at the worst moment. By hand the worst moment adds about 20 to 24 mm. The load and the brake in those runs are also not the ones we now plan, and they pull the figure in opposite directions.

First reading and second reading 2026-12-23, by reading code, stored result rows and hand sums. Nothing was run. Every distance and count is our simulation unless marked otherwise. The five pages were not edited.

**Coverage.** All five pages were read in full. Each claim was compared with what a search of the library for these page names and topics found. Library files that never name the page or its topic may have been missed.

**Classes.** WRONG NOW: contradicted by code, data or a source, or advice that must not be followed as written. NEEDS RERUN: the number rests on a known fault or an unsuitable input. WEAKER: true, but it claims more than was shown. STRONGER: new evidence supports it. STALE LINK: none found by the first reader.

Library paths start at `docs/independent-commercial/library/`. Code paths start at `independent/commercial/`.

## WATCHMORE

| Line | Sentence now | What is wrong | Evidence, and what was opened | Replacement | Class |
|---|---|---|---|---|---|
| 5 | "Nobody noticed: 144 → 126 of 304 fault runs" | 13 of the 18 newly noticed runs are one fault, a repeated order, built the way its rule looks for it | code-studies/watchmore-REVIEW, A. Recounted from page lines 71 to 73: supply 3, wrong orders 2, repeated order 13 | **Nobody noticed: 144 → 126 of 304 fault runs** with the four stop rules, on 16 fresh machines and 19 kinds of fault. 13 of these 18 are one fault, "one order repeated for ever". Without it the count is 131 → 126 of 288. The larger gain is in how soon and how far, not in how many. *(Keep the rest of the line.)* | WEAKER |
| 9 | "In 975 simulated hours ... the torque rule ... stopped nobody" | The nearest healthy machine reached 97.8 % of the limit, so no margin is shown | code-studies/watchmore and its review, bug 1. Opened `studies/watchmore/results/hours.json`: nearest 0.9777 | In 975 simulated hours of a small model with 1000 machines the torque rule, the only one of the four it tests, stopped nobody. The nearest machine reached 98 % of the limit, so a margin is not shown. | WEAKER |
| 21, 70 to 73, 176 to 186 | "Wrong distance: how far the hand went beyond a healthy stop" | The healthy stop is ordered without the torque needed to slow the arm. By hand that makes it about 8 to 23 mm too long, most likely 8 to 15. So "wrong distance" is probably too small. "Past the plan" is not touched by this | code-joint/FIXLIST, F3, and its review, which widened the range. Opened `joint/host.py:40`: the last value, the acceleration, is always 0 after a stop | Add after line 21: "**Do not quote these distances yet.** The planned stop they are compared with leaves out the torque that slows the arm. It must be repaired and the runs repeated. 'Past the plan' does not depend on it." | NEEDS RERUN |
| 29 | "a running number in each order. Today there is none" | Our patched drive already takes a 16 bit number with the permission (register 0x180). It uses it only to start again after a trip. The stop board does not read it. It also counts messages, not steps of the plan | orders/SECOND, 1 and 2. Opened `studies/patchreview/patches/0102-permission-latch.patch`, `Arm`; `joint/image/chip.py:25` | **A running number in each order.** The maker's order has none. With our patches, one travels with the permission, but nobody checks that it moves on, and the planner does not write it yet. | WRONG NOW |
| 30 | "An order is more than 0.02 rad from where the last one was heading" | True, but blind to smooth drift. An order that runs off at 1 rad/s, with matching speed, differs by about 0.001 rad at its first step | code-studies/watchmore, bug 3; orders/ours, 7. Opened `rules.c:31`, `joint/cases/faults.py` ("orders drift away"), and `runs.py`: not in the scored list | An order is more than 0.02 rad from where the last one was heading. Orders that drift away smoothly pass this rule and the other three. That fault was not scored here. | WEAKER |
| 54 | "The board stops for the four rules" | Once a brake is ordered to close, the new rules do nothing. They would not catch a torque that goes wild during a planned stop | code-studies/watchmore-REVIEW, B. Opened `fit.py`: acts only `if s.armed and s.closed is None` | The board stops for the four rules, but only while no brake has been ordered to close. During a stop the new rules are silent, and no fault that strikes during a stop was scored. | WEAKER |
| 113 | "0, torque rule only \| 0.3 %" | Each machine worked about one hour, and that hour is missing. The figure is the worst rate the data allow, not an expected one | code-studies/watchmore-REVIEW, C. Opened `hours.json`: `per_hour_at_most` 0.00307. By hand 24 × 0.00307 = 0.074 an hour | 0, torque rule only \| 0.3 % **of machines, in about one hour each**. For 24 such joints these runs cannot rule out one false stop in about 14 hours. | WEAKER |
| 117 | "it came as close to the limits as the full joint did (correlation 0.99 at two tighter limits)" | In the first setting both models hit the cut-off value. The two models also share machines and the friction law | code-studies/watchmore-REVIEW, 8. Opened `agree.json`: 0.998 with both at 2.0; 0.989 with 0.65 and 0.72; 8 machines | On 111 recorded healthy runs of 8 development machines its force rule agreed with the full joint (correlation 0.989 at a tighter limit). Both models share the same machines and friction law, so this checks the program, not the guesses. | WEAKER |
| 119 | "This also caps the torque rule at 98 %: before a push gets stronger, today's board has stopped" | 98 % is the largest value seen. Nothing shows that it is a cap | Same as line 9. `quick.c` ends work only at 0.1 rad off the path | The torque rule came to 98 % of its limit in this work. Whether a harder push can pass the limit before today's board stops the arm is not known. | WEAKER |
| 125 | "two in a row are an alarm" | The rule compares plain numbers. A 16 bit number starts again after 65,536 / 500 = 131 s, and the rule would then stop a healthy arm. The senders in our emulator tests start again even sooner, after 16,384 / 500 = 33 s | orders/SECOND, 2. Opened `rules.c`, `x->order_n <= s->on`; `studies/image/image.rs:56` and `studies/patchreview/review.rs:29`, `& 0x3fff` | Three rules go with it: one old message that turns up late is ignored, two in a row are an alarm, and so is a number that leaps 0.1 s ahead. **On a real bus, compare the difference inside 16 bits, and define what a restart does.** The simulated number never starts again. | WEAKER |
| 160 | "Expect false warnings once it takes more than about 1.4 N·m plus 26 % of the load ... 2.2 times our nominal value" | The small model leaves out the motor's torque loss at high current | code-studies/watchmore-REVIEW, 2. Opened `quick.c`: no loss term. Sum redone for a 37.3 N·m load, 41 A, winding at 110 °C: 9.7 N·m of friction, 1.9 times nominal | **Measure your gear's friction first.** The runs warned from 2.2 times our nominal friction, but they leave out the motor's torque loss at high current. By hand a hot motor under a heavy push warns from about 1.9 times, 1.2 N·m plus 23 % of the load. Our healthy machines go up to 2.4 times nominal, cold grease included, so a stiff healthy gear may warn. | NEEDS RERUN |
| 169, 170 | "One sensor dead ... 8 of 8", "stuck ... 5 of 8" | The formula leaves out each machine's own start angle, so it looks at the wrong point of the current wave. "Drifts" and "all three" do not use the angle and stand | code-studies/watchmore-REVIEW, 4. Opened `offline.py`, `phase_sum`. By hand asin(6 / 13.9) is 28 % of a quarter wave, asin(8 / 13.9) 39 % | Add below the table: "**The dead and stuck columns are not reliable.** The formula used the wrong electrical angle. By hand, for an arm held level and still, a dead sensor stays under 6 A at about 28 % of motor angles and under 8 A at about 39 %." | NEEDS RERUN |
| 188 | "Holding is better, except when an order jumps" | The torque rule also lets go at once, but a wild torque was never tried in this table | tests/watchmore-REVIEW, hole 2. Page lines 180 to 186 list seven faults; `rules.py`, `NOW`, puts the torque rule under "at once" | Holding is better for these faults, except when an order jumps. The torque rule also lets go at once, but that choice was not tested here. | WEAKER |
| 217 | "Longer gaps end the drive's permission to run" | True for a gap. A repeated old order leaves no gap, because the drive renews the permission for any number. A steady delay of up to about 18 ms makes one short gap and then none | orders/ours, table row for this line; orders/SECOND, 1. Opened `0102-permission-latch.patch`: `lease_s_` is set before the number is compared | Longer silence ends the drive's permission to run. Repeated orders, or orders that are all late by the same time, do not. | WEAKER |

## WATCHER

| Line | Sentence now | What is wrong | Evidence, and what was opened | Replacement | Class |
|---|---|---|---|---|---|
| 17 | "This twist rule is only in our test program so far, not in the watcher itself" | The guard program has it too, with a torque cap. The watcher still lacks it. The virtual joint's stop board and the written stop board firmware run without it, at a limit of 0.065 rad. Line 10 says not to widen the limit | gears/SECOND, 4; guesses/SECOND-3. Opened `studies/guard/guard.c:37`; `watcher.c`, `cross`; `joint/outside/boards.py:26`; `studies/boardfirmware/fw/stopboard.c:15` | This twist rule is in our [guard](../../topics/GUARD.md) program, with a cap on the torque it believes. The watcher lacks it. The virtual joint's stop board runs that watcher with a limit of 0.065 rad instead. This page advises against widening it. Carry the twist rule over. | WRONG NOW |
| 94 to 142 | Heavy joint tables of travel | The load is 17.6 kg only 0.10 m from the joint, 0.2 kg·m². That is close to a standing knee, not to an arm with a weight at the hand. By hand such an arm falls less from rest and travels further when struck at speed | followup/true-arm and its review. Opened `studies/watcher/sim.py`, `KINDS`: 17.6 × 0.10² + 0.024 = 0.20 | Add under line 92: "The heavy joint's mass sits 0.1 m from the joint, much like a loaded knee. By hand, an arm with a weight at the hand goes further when a fault strikes above about 2 rad/s, and less far from rest. For such an arm these tables need a rerun." | NEEDS RERUN |
| 185 | "We calculate about 930 A from the battery" | It is this page's older 42 V joint with a guessed 45 mΩ. Nine full cells give 37.8 V. The figure lies inside the likely range, but it is an estimate and not the worst case | blind/pack-short-COMPARE. By hand 42 / 0.045 = 933 A, 37.8 / 0.045 = 840 A, 37.8 / 0.030 = 1,260 A, 37.8 / 0.005 = 7,560 A | We estimate about 1.25 kA (0.6 to 2.5) from a small high-power pack of nine cells, and up to about 7.6 kA from a pack stiff enough for a whole robot, until the supply is cut. No pack has been chosen or measured. | WEAKER |
| 194 | "It is one figure of several in the fault tree ... at which the watcher does as much harm as good" | The figure moves with a guess: that 1 brake in 100 fails | [GUARD](../../topics/GUARD.md):206, which reran the tree. Opened `studies/faulttree/params.py:59` and `tree.py:105` | Add: "It assumes that 1 brake in 100 fails when needed. If 1 in 1,000 fails, the 0.632 becomes 6.7. If 1 in 10 fails, it becomes 0.030 ([GUARD](../../topics/GUARD.md))." | WEAKER |

## WATCHDOG

| Line | Sentence now | What is wrong | Evidence, and what was opened | Replacement | Class |
|---|---|---|---|---|---|
| 9 | "use the repaired `first.patch` from the safety review" | That patch still locks after watchdog resets only. Three of three reviewers want it changed first | patches/SECOND, 1. Opened `studies/patchreview/combined/first.patch`, `Boot()` | Use `first.patch` from the [safety review](PATCHREVIEW.md), which adds the wires to the brakes, **but change it first so that the drive locks after every start**. | WRONG NOW |
| 11 | "the hand goes 58 mm further" | 60 machines found a worse case than the 4 behind this number | [CURRENTCHECK](../../topics/CURRENTCHECK.md), line 79, opened | If such a program puts full voltage on the heavy joint, the hand goes up to 74 mm further in the worst of 60 simulated machines (62 mm in a second set of 60). This patch does not change that, because the program still runs. *(Keep the rest of the point.)* | WEAKER |
| 47, 136 | "The drive's own command timeout stops the motion" | The timeout works in position mode and "stay within bounds" only, and only if the order sets one | patches/whole, "Lost bus". Opened `vendor/moteus/fw/bldc_servo_control.h:1805-1808` | Add at both places: "in position mode, if the order carries a timeout. In current, voltage, PWM and zero-velocity mode there is no such timeout." | WEAKER |
| 48 | "Crash the processor detects (hard fault) \| 4 µs" | True for the source we pinned. Before release 0.1-20260505 the crash code switched the wrong pins on n1, c1 and x1 | field/issues, 3, and its review. Opened `fw/moteus_hw.cc:398-399` and `:752`. The release note was not reopened | 4 µs, then silent until power-off. On n1, c1 and x1 this needs firmware 0.1-20260505 or newer. | WEAKER |
| 144 | "with its saved settings, unless the reset fell within a save" | It does not say what a cut save leaves | patches/whole, 7 (code reading, medium confidence); patches/SECOND, 3 | Add: "After a cut save the drive may start with some guards missing and with bus address 1 (code reading, not tried). Compare all settings at every start, and give no joint address 1." | WEAKER |
| 145 | "It stays off and reports fault 63, even with commands still arriving, until the host sends stop" | The patch looks at 2 of 7 reset causes. A reset through the pin, as our stop board does it, sets another flag and leaves the lock open | patches/SECOND, 1; followup/lock-after-reset and its review, which read ST's RM0440 p. 327. Opened `joint/image/combined/joint.patch:879` | **After a watchdog reset** it stays off and reports fault 63 until the host sends **stop**. After a reset by the stop board, a deep dip in the supply or a normal power-up, the present patch does not lock it: the motor starts off, but a host that is still sending can start it. Lock after every start. | WRONG NOW |
| 152, 158 | "After a reset it obeyed the still-streaming host", "All six now have tests" | The repair and its tests cover watchdog resets. The emulator marks a reset through the pin as a watchdog reset, so a test of that case would pass falsely | followup/lock-after-reset, 11; patches/SECOND, 5. Opened `studies/watchdog/prepare.py:262-266` (any unknown cause gets flag 30) and `joint/image/joint.rs`, `system_reset("reset lead")` | Add to point 2: "Repaired for watchdog resets only. Our emulator labels a reset through the pin as a watchdog reset, so it cannot test the other case until that is corrected." | WEAKER |

## GUARD

| Line | Sentence now | What is wrong | Evidence, and what was opened | Replacement | Class |
|---|---|---|---|---|---|
| 5 | "Two of these limits do not suit the motors we now recommend" | A third one does not either: the angle-jump check | See GUARDPACK:21 | Three of these limits do not suit the motors we now recommend. Add: "The angle-jump check allows more than half an electrical turn on the new heavy joint, so it cannot see a slip there." | WRONG NOW |
| 7 | "71 to 106 mm with the 24 to 32 ms the stop board expects" | See GUARDPACK:7 | See GUARDPACK:7 | "... 71 to 106 mm at the two moments we tried, with an older, weaker brake. By hand a freeze slightly later in the move goes about 20 to 24 mm further." | NEEDS RERUN |
| 160 to 174 | Heavy joint table of travel | Same load as in WATCHER, 0.2 kg·m² | followup/true-arm. Opened `studies/guard/sim.py`, `KINDS` | Add below the table: "The heavy joint's mass sits 0.1 m from the joint. An arm with a weight at the hand needs its own runs." | NEEDS RERUN |

## GUARDPACK

| Line | Sentence now | What is wrong | Evidence, and what was opened | Replacement | Class |
|---|---|---|---|---|---|
| 5 | "The price is a blind spot at low speed" | Part of it comes from our jump check, not from the new limits. A 46° slip is 0.040 rad. By hand, a check that carries the angle on at the last speed needs about 0.025 rad of room | code-studies/guardpack, 1 and 2, and its review. Opened `studies/guard/drivecheck.c`: the comment promises that prediction, the code does not do it | **The checks have a blind spot at low speed. Part of it is our own setting:** the angle-jump check allowed too large a step to see any slip on the heavy joint. By hand, a corrected check should see a *sudden* 46° slip even at rest. Slips of 23° or less, or slow ones, would stay hidden. This is untested, and its false stops are not counted. | NEEDS RERUN |
| 7, first sentence | "A frozen drive is the worst case" | Only on the heavy joint. On the arm, line 5 of the same page gives 133 mm for half-strength magnets, against 48 mm for a frozen program | Page lines 5, 47 to 65 and the arm table | A frozen drive is the worst case **on the heavy joint**, and the brake decides it. On the arm, half-strength magnets and slipped angles took the hand further. | WEAKER |
| 7, 69 to 74 | "53 mm ... 71 to 106 mm" | Only two moments were tried. By hand a freeze 25 to 35 ms later goes about 28 mm further with a 20 ms brake, 24 with 24 ms and 20 with 32 ms. The runs also use the older 37.8 N·m brake, which makes the figure too long, and a load near the joint, which makes it too short for an arm | code-studies/guardpack-REVIEW, 4; followup/true-arm-REVIEW, 5. Opened `sim.py`, `WHEN` and `KINDS`. Sum redone at 0.366, 0.39 and 0.40 s: 28, 52 and 55 mm at 20 ms; 83, 103 and 102 at 32 ms | The hand of a lowering joint goes 53 mm past the end of its path with a brake that grips in 20 ms, and 71 to 106 mm with 24 to 32 ms, **at the two moments we tried**. By hand the worst moment adds about 20 to 28 mm. These runs used an older, weaker brake and a load close to the joint. Rerun them with the brake and the arm we now plan. | NEEDS RERUN |
| 9 | "3 of 400 healthy arms were stopped" | That card waits 3 ms before it believes a silent fault wire. Today's stop board closes the brake after 0.23 ms | Opened `studies/guardpack/snap/duty.cpp:67`, `wire_n = 3`, and [STOPBOARD](../../topics/STOPBOARD.md):280 | Add: "This count used a card that waits 3 ms. Today's stop board closes the brake after 0.23 ms without pulses, so its rate of pauses is unknown." | WEAKER |
| 21 | "four tests we add to the drive's firmware: angle jump, ..." | On the heavy joint the jump test cannot act on a slip. The tenth step needs 10 × 450 rad/s × 50 µs + 0.02 = 0.245 rad. The largest slip, 180°, is 3.14 / 20 = 0.157 rad | code-studies/guardpack, 1, and its review. Opened `sim.py:59` and `drivecheck.c`. In the 2,300 stored heavy-joint rows the jump test never acts. The fair part of that is 0 of 60 large slips | Four tests we add to the drive's firmware: angle jump, winding voltage, sum of the three currents, and supply voltage. **On the heavy joint the angle-jump test never acted:** its limit was wider than the largest possible slip. | WEAKER |
| 47, 48 | "Motor angle slips 90° ... 4.7 / 49" | The counts stand. At rest these slips took 16 to 49 ms (90°) and 7.7 to 14 ms (180°), with the hand 28 to 37 mm and 15 to 18 mm off | Read again from the 12 stored `heavy_con` rows, six machines | Add below the table: "At rest, a 90° slip was stopped after 16 to 49 ms and a 180° slip after 8 to 14 ms. By hand, a working jump check would need about 0.5 ms." | NEEDS RERUN |
| 92 | "sees a 46° slip only above 2.8 rad/s at the joint" | That is for 14 A. The threshold rises with current | tests/guards, claim 2. By hand (1.5 + 0.3 × 0.024 × A) / 0.564: 2.8 at 14 A, 3.2 at 40 A, 3.4 at 60 A | By hand: at a holding current of 14 A the winding check sees a 46° slip only above 2.8 rad/s at the joint. At 40 A it needs about 3.2, at 60 A about 3.4. | WEAKER |
| 124 | "6 with moteus and 11 with Revision E" | All six moteus runs are holding runs. At rest the old limit answered to a false speed that the slip itself makes, not to the slip's voltage | code-studies/guardpack-REVIEW, 3. The first reader counted the rows; not recounted | We counted only runs where it stayed quiet on the same joint without a fault: 6 with moteus, **all of them holding**, and 11 with Revision E. | WEAKER |
| 239 | "Nobody knows the x1's dead time" | Still not measured, as far as we found. But the maker's fit points to 412 ns, and 875 ns is that fit raised on purpose. Both rest on 0.8 V across the transistor's diode, which onsemi's sheet gives as typical | guesses/electrical, 6; bench/unknowns, 8. Opened `fw/moteus_hw.cc:604`: "raised from the fitted 0.33". With 412 ns the x1 stopped 187 of 384 faulted runs without the 3 A fault, Revision E 171 | We found no published measurement of the x1's dead time. The maker's own fit points to about 412 ns, with 0.8 V across the diode. The 875 ns comes from a figure that the maker raised on purpose, to stay safe on heat. | STRONGER, for the bought drive |
| 275 | "all checks and the card at once" | "All" means our own checks. The count leaves out the maker's speed and position error rules, and any bad reading of the motor's angle sensor. Line 265 says one such reading can stop the drive | code-studies/guardpack-REVIEW, B. Searched `duty.cpp` and `counting.py`: neither rule is there | 400 simulated arms, two working hours each, one set of motors per arm, with **our** checks and the card at once. The maker's own error rules and bad readings of the motor's angle sensor are not in this count. | WEAKER |
| 310 | "Repeat the motor set-up test regularly to find slow wear" | One builder's loose motor wire raised the resistance by only 6 to 7 %. Warming copper by about 17 °C does the same | field/reports; field/SECOND-1, 11. By hand 54.32 and 54.70 / 51.27 mΩ, and 0.39 % per °C × 17 = 6.6 %. The builder's log was not reopened | Repeat the motor set-up test regularly to find slow wear, and correct the resistance for temperature. In one builder's log a loose wire showed only 6 to 7 % more, about what 17 °C of warming gives. | WEAKER |

## Left out, because the library itself is not settled

- **WATCHMORE:161, prove the joint angle before the force sensor's zero.** One vote of three in angle/SECOND. It is free, so the owner of the page may add it.
- **WATCHER:12 to 15, subtract the gear's twist.** angle/SECOND dropped this for the check *before* the brake opens. gears/SECOND and guesses/SECOND keep it for a *running* joint, which is what WATCHER means. The advice stays; see the row for line 17.
- **WATCHDOG:144, "15 to 18 ms".** followup/lock-after-reset adds up to about 8 ms for the reset lead's own capacitor. Those part values were not checked here.

## Checked claims that still stand

Checked by the first reader. The second reader redid only the sums and rows named above.

**WATCHMORE**
- The rules act as described: 60 N·m on one answer, 2.5 V on three answers, two old numbers (`rules.c`, `score.json`).
- 0 of 28 healthy machines stopped by the four rules, and 4 of 28 by today's board. The new rules are only watched until today's board acts.
- 11 of 64 current-sensor faults noticed, 27 more warned, 26 unnoticed. The table rows add up.
- A version that timed orders by arrival would have stopped 20 of 28 (`score.json`).
- A hung planner behind a running number stays hidden in 13 of 16 runs.
- Force sensor zero: 0.1 + 0.3 + 0.3 = 0.7 N·m adds up from the figures on the page. The seller's page was not reopened.

**WATCHER**
- 48 drops in 1,000 hours is 24.0 per 500 hours, and 9 is 4.5.
- The lost-order correction at line 82 agrees with [FALSESTOP](../../topics/FALSESTOP.md):212.
- Voltage limits of 54 V (x1, n1), 51 V (c1) and 44 V (r4), from the maker's hardware page.
- Position error limits of 0.5 and 0.2 turns agree with [PACKAGE](../../topics/PACKAGE.md):150.
- 92 mm with a dead reset lead against 64 mm. It holds for this table only and must not be added to other faults (code-studies/shake-REVIEW).
- 0.632 and 0.744 match `studies/faulttree/results.json`.

**WATCHDOG**
- Stock moteus has no hardware watchdog in the pinned source (field/issues, 35).
- Flash: a read of the bank being erased or written waits (RM0440 p. 103). The clock alarm watches the external crystal only (p. 280). ST's manual was not reopened by the second reader.
- The distances at line 76 match [FAULTWIRE](../../topics/FAULTWIRE.md): 67, 6, 5, 9 and 27 mm.
- VESC's nominal 17.6 ms: 4 × 141 / 32 kHz.
- "Do not fit this patch to a loaded joint without that wire."

**GUARD**
- The jump check works on this page's own 8:1 joint, as line 80 says. By hand it needs 0.107 rad there.
- The hand sums: 1.1, 3.5 and 8.6 per 500 hours; 2,369 and 6,780 clean hours; 0.0063 / 0.01 = 0.63.
- "Our stop board ... lets the drive go after 45 ms" (line 207). The firmware does it too (`decide.h`, `T_HOLD`).

**GUARDPACK**
- 0 of 30 and 0 of 12 healthy runs stopped, against 24 and 6 with the old limit. The 24 were counted again in the stored rows.
- The three stopped arms were pauses. No test guards this yet (tests/guards, 2).
- The wire-noise sums: 3.1 stops expected at 3 ms, and 0.09 per branch at 4 ms.
- One reading 0.82 rad wrong stops moteus: 94.2 / 115.5.
- 219, 147 and 187 of 432, and "no reason to build a drive".
- "Every loaded joint still needs the card, the fault wire and a brake."

## Experiment cards

| Question | Why | Method | By hand | Would change our minds | Load | Priority |
|---|---|---|---|---|---|---|
| Does a repaired jump check see a 46° slip at rest without stopping healthy joints? | Decides whether GUARDPACK's main weakness is physics or our setting | Predict the angle from the last speed, 0.025 rad of room. Plant 23°, 46°, 90° and 180° while holding. Repair the counter's time step, then recount healthy hours | 46° and more in 0.5 ms, 23° missed, no healthy stop | A healthy stop at 0.0005 rad of sensor noise | light, then heavy | high |
| When is the worst moment for a frozen drive? | 71 to 106 mm is quoted as clearance | Freeze every 10 ms from 0.22 to 0.50 s, brakes that grip in 20 and 32 ms. First today's load and brake, then an arm with a weight at the hand and the size 80 brake | Peak near 0.40 s, 28 mm (20 ms) and 20 mm (32 ms) above the tested moment, with today's load and brake | A peak at the tested 0.36 s | light | high |
| Does a wild torque during a planned stop go unanswered? | The new rules are silent then | *Current limit lost* 15 ms after a planned stop, 8 machines, with and without the torque rule allowed to act | Only the changed board acts | Today's other rules end it as soon | heavy | high |

## What this check does not cover

- No program or test was run. Hand sums are estimates.
- The stored results were spot-checked, not recomputed.
- Not reopened: ST's RM0440, DS12288 and ES0430, the maker's release notes, the builder's log, onsemi's transistor sheet, the brake and force-sensor sheets.

## Changed by the second reader

- **Four rows moved from WRONG NOW to WEAKER,** because the sentence is true as far as it goes: WATCHMORE:217 (it speaks of gaps), WATCHER:185 (930 A is right for that page's 42 V joint and inside the likely range), GUARDPACK:21 (the four tests exist, one cannot act on one joint), GUARDPACK:275 ("all checks" are ours by the page's own definition).
- **Two rows added:** WATCHDOG:152 and 158 (the reset repair is tested only for watchdog resets, and the emulator hides the other case), and GUARDPACK:7, first sentence (a frozen drive is not the worst case on the arm).
- **WATCHER:17 widened:** the virtual joint's stop board and the written firmware use a limit of 0.065 rad, although the page advises against widening it.
- **Numbers corrected:** healthy stop too long by 8 to 23 mm, not 8 to 15 only; worst freeze moment 20 to 28 mm, by brake time; brake-failure marks 6.7 and 0.030 taken from GUARD's own rerun instead of "about ten times"; loose wire 6 to 7 %.
- **Overstatements removed:** r5 taken out of the crash-code row (it was not supported before 1.2.0); "our own sender" is only the sender of our emulator tests; "nobody has published" is now "we found none"; the frozen-drive row now says that the older brake and the load near the joint pull in opposite directions; the 1.9 times friction figure is marked as a hand sum for one hot, heavily loaded case.
