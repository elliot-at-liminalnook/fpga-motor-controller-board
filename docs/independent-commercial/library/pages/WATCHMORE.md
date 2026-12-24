# Proposed edits: WATCHMORE, WATCHER, WATCHDOG, GUARD, GUARDPACK

**Proposal only: needs the owner's yes. Nothing applied.**

**The advice to buy drives and add a stop board stands. 37 numbered edits remain, most important first.** The three that matter most:

1. **WATCHDOG 145.** Our patch keeps a drive off after a *watchdog* reset only. After a reset by our own stop board, a host that is still sending can start it.
2. **GUARDPACK 5 and 21.** On the heavy joint, the drive's angle-jump test cannot see any slip. Its limit is wider than the largest possible slip.
3. **GUARDPACK 32.** The firmware patch smooths the current sum differently from the study. By hand it misses a dead sensor above about 3 rad/s.

*2026-12-23, corrected after [the review](WATCHMORE-REVIEW.md). Reading, stored results and hand sums only; nothing was run. Distances and counts are our simulation unless marked otherwise.*

**How to use this page.**

- Each edit replaces the **Old** text with the **New** text. Where the new text starts with the old, it is an addition.
- Line numbers are only a hint. A search on 2026-12-23 found every old text exactly once across these five pages and SHORT.
- Links in the new texts are written for the folder `topics/`.
- Paths starting with `studies/`, `joint/`, `firmware/` or `vendor/` are under `independent/commercial/`. Other source paths are under `docs/independent-commercial/library/`.
- *Test* marks words that an existing test looks for. The new text keeps them.

## A. Wrong now, or unsafe to follow

### 1. WATCHDOG 145

- **Old:** `It stays off and reports fault 63, even with commands still arriving, until the host sends **stop**. We checked 1.5 s of continued commands.`
- **New:** `**After a watchdog reset** it stays off and reports fault 63, even with commands still arriving, until the host sends **stop**. We checked 1.5 s of continued commands. **After a reset by the stop board, a deep dip in the supply or a normal power-up, the present patch does not hold it off:** the motor starts off, but a host that is still sending can start it. By code reading.`
- **Reason:** the patch looks at two watchdog flags only. A reset through the lead sets another flag.
- **Source:** code reading, `studies/patchreview/combined/first.patch:318` and `joint/image/combined/joint.patch:879`; `patches/SECOND.md`, change 1 (3 votes of 3). Confidence high. Do not also add the text of [conflict 32](../CONFLICTS.md); it says the same.

### 2. WATCHDOG 9

- **Old:** ``use the repaired `first.patch` from the [safety review](PATCHREVIEW.md), which adds the wires to the brakes.``
- **New:** ``use `first.patch` from the [safety review](PATCHREVIEW.md), which adds the wires to the brakes, **but change it first: after every start, not only after a watchdog reset, the motor must stay off until the computer sends stop**.``
- **Reason and source:** as edit 1.

### 3. WATCHDOG 152 and 158

- **Old:** `After a reset it obeyed the still-streaming host and started moving again.`
- **New:** `After a reset it obeyed the still-streaming host and started moving again. Repaired for watchdog resets only. Our emulator labels a reset through the pin as a watchdog reset, so it cannot test the other case until that is corrected.`
- **Old:** `All six now have tests.`
- **New:** `All six now have tests, the second for watchdog resets only.`
- **Reason:** a test of the pin reset would pass falsely today.
- **Source:** code reading, `studies/watchdog/prepare.py:262-266` (an unknown cause gets a watchdog flag) and `joint/image/joint.rs:93`; `patches/SECOND.md`, change 5. Confidence high.

### 4. GUARDPACK 5

- **Old:** `**The price is a blind spot at low speed.**`
- **New:** `**The checks have a blind spot at low speed. Part of it is our own setting:** the angle-jump check allowed too large a step to see any slip on the heavy joint. By hand, a corrected check should see a *sudden* 46° slip even at rest. Slips of 23° or less, or slow ones, would stay hidden. This is untested, and its false stops are not counted.`
- **Reason:** a corrected check needs about 0.025 rad of room. A 46° slip is 0.803 ÷ 20 = 0.040 rad at the motor, and 23° is 0.020 rad.
- **Source:** `studies/guard/drivecheck.c:10-11`: the comment promises to carry the angle on at the last speed, but the code does not. `code-studies/guardpack.md`, 1 and 2, and its review. Confidence high for the code, medium for the cure: 0.025 rad rests on an ideal sensor model.

### 5. GUARDPACK 21

- **Old:** `angle jump, winding voltage, sum of the three currents, and supply voltage.`
- **New:** `angle jump, winding voltage, sum of the three currents, and supply voltage. **On the heavy joint the angle-jump test never acted:** its limit was wider than the largest possible slip.`
- **Reason:** the tenth step allows 10 × 450 rad/s × 50 µs + 0.02 = 0.245 rad. The largest slip, 180°, is 3.14 ÷ 20 = 0.157 rad.
- **Source:** `studies/guard/drivecheck.c:11`, `studies/guardpack/sim.py:59`; stored rows in `code-studies/guardpack-REVIEW.md`, 1. Confidence high.

### 6. GUARD 5, two edits

- **Old:** `**Two of these limits do not suit the motors we now recommend.**`
- **New:** `**Three of these limits do not suit the motors we now recommend.**`
- **Old:** `[FALSESTOP](FALSESTOP.md) gives limits that fit: 1.5 V plus a tenth of the speed, and 6 A.`
- **New:** `The angle-jump check allows more than half an electrical turn on the new heavy joint, so it cannot see a slip there. [FALSESTOP](FALSESTOP.md) gives limits that fit for the first two: 1.5 V plus a tenth of the speed, and 6 A. A better jump check has not been tried.`
- **Reason and source:** as edit 5. 0.245 rad × 20 pole pairs = 4.9 rad, or 281 electrical degrees.

### 7. GUARDPACK 32

- **Old:** `both from [false stops](FALSESTOP.md).`
- **New:** `both from [false stops](FALSESTOP.md). Our firmware patch smooths the current sum differently. By hand it misses a dead sensor when the heavy joint turns faster than about 3 rad/s, until that is repaired.`
- **Reason:** the study ignores the sign of the sum and counts steps in a row. The patch smooths the sum with its sign over 3 ms, so a fast swing averages out.
- **Source:** `firmware/patches/ext_supervisor.patch:46, 131, 138`; hand sum F in `guide/prior-8.md`, 3.1 to 3.7 rad/s. Confidence high for the code, medium for the speed.

### 8. WATCHER 17

- **Old:** `This twist rule is only in our test program so far, not in the watcher itself.`
- **New:** `This twist rule is in our [guard](GUARD.md) program, with a cap on the torque it believes. The watcher lacks it. The virtual joint's stop board uses a limit of 0.065 rad instead, although this page advises against a wider limit. Carry the twist rule over for a joint in motion, and do not judge while a brake is closing. The check before a brake opens is a different one: it subtracts nothing.`
- **Reason:** the old sentence is out of date, and two different checks were being mixed.
- **Source:** `studies/guard/guard.c:37`; `studies/boardfirmware/fw/stopboard.c`, `.cross = .065f`; [conflict 10](../CONFLICTS.md). Confidence high.

### 9. WATCHDOG 47 and 136

- **Old:** `Outputs stay on. The drive's own command timeout stops the motion`
- **New:** `Outputs stay on. In position mode the drive's own command timeout stops the motion, after 0.1 s as delivered. In current, voltage, PWM and zero-velocity mode it does not act`
- **Old:** `The drive's own command timeout, 100 ms as delivered, does not act sooner.`
- **New:** `The drive's own command timeout, 100 ms as delivered, does not act sooner. It works only in position mode and "stay within bounds", and an order can switch it off.`
- **Reason:** in the other modes silence never stops the motor. An order without a timeout gets the default, so it is protected.
- **Source:** `vendor/moteus/fw/bldc_servo_control.h:280-281, 1805-1808`; `bldc_servo_structs.h:644`. Confidence high.

### 10. WATCHDOG 48

- **Old:** `| Crash the processor detects (hard fault) | 4 µs, then silent until power-off |`
- **New:** `| Crash the processor detects (hard fault) | 4 µs, then silent until power-off. On n1, c1 and x1, firmware before 0.1-20260505 did not switch off. Load 1.2.1 or newer on a drive as sold |`
- **Reason:** the older crash code pulled down the pins of another board.
- **Source:** [maker's release note](https://github.com/mjbots/moteus/releases/tag/0.1-20260505), read by the field reviewers and not reopened here; `field/SECOND.md` (3 votes of 3). Our pinned source has the fix, so our patched drives stay on the pin ([conflict 15](../CONFLICTS.md)). Confidence high.

## B. Distances and numbers that must not be quoted as they stand

### 11. GUARDPACK 7

- **Old:** `**A frozen drive is the worst case, and the brake decides it.** The hand of a lowering joint goes 53 mm past the end of its path with a brake that grips in 20 ms. With the 24 to 32 ms that our own [stop board](STOPBOARD.md) expects, it goes 71 to 106 mm.`
- **New:** `**On the heavy joint a frozen drive is the worst case, and the brake decides it.** The hand of a lowering joint goes 53 mm past the end of its path with a brake that grips in 20 ms. With the 24 to 32 ms that our own [stop board](STOPBOARD.md) expects, it goes 71 to 106 mm. **These figures are due for a rerun.** They come from two moments, an older and weaker brake, and a load close to the joint. By hand, a slightly later freeze goes further. On the arm, half-strength magnets and slipped angles took the hand further than a freeze did.`
- **Reason:** the brake makes the figure too long and the load makes it too short, so no new number can be given. On the arm the page's own table has up to 48 mm for a freeze, and line 5 has 97 mm for slips and 133 mm for magnets.
- **Source:** `followup/true-arm-COUNT.md`, change 6; `code-studies/guardpack-REVIEW.md`, 4. Confidence high for the label. *Test:* "it goes 71 to 106 mm".

### 12. GUARD 7

- **Old:** `expects ([GUARDPACK](GUARDPACK.md)).`
- **New:** `expects ([GUARDPACK](GUARDPACK.md)). Those runs used an older, weaker brake and a load close to the joint, and did not try the worst moment. They are due for a rerun.`
- **Reason and source:** as edit 11. *Test:* "71 to 106 mm" stays in the sentence before.

### 13. WATCHMORE 21

- **Old:** `if the hand was on its plan until then.`
- **New:** `if the hand was on its plan until then. **Do not quote "wrong distance" yet.** By hand the healthy stop it is compared with is 8 to 23 mm too long, because the order leaves out the torque that slows the arm. So where the drive lets go, these distances are probably too small. "Past the plan" does not use that stop. Both come from an arm that is [lighter than a real one](../library/followup/true-arm-COUNT.md), so neither is clear space.`
- **Reason:** the yardstick is wrong by a known cause. The repair is planned, not done.
- **Source:** `joint/host.py`, where the planned acceleration is 0 after a stop; `code-joint/FIXLIST.md`, F3. Confidence high for the cause, medium for the size.

### 14. WATCHMORE 169 and 170, placed under the table

- **Old:** `The limit must be 6 to 8 A, because`
- **New:** `**The dead and stuck columns are not reliable.** The formula used the wrong electrical angle. By hand, for a level arm held still, a dead sensor stays under 6 A at about 10 % of motor angles and under 8 A at about 13 %. A small movement then exposes it.` then an empty line, then `The limit must be 6 to 8 A, because`
- **Reason:** the formula leaves out each machine's own start angle. The drive also uses all three readings, so a dead one makes it push more real current.
- **Hand sum, repeated here:** with c the share of 13.9 A that falls on the dead wire, the sum is 13.9 × 3c ÷ (1 + 2c²). It is 6 A at c = 0.150, or 8.6° of each 90°. It is 8 A at c = 0.209, or 12.0°.
- **Source:** `studies/watchmore/offline.py:31-37`; `vendor/moteus/fw/foc.h:78-87`; `guide/prior-8.md`, sum B. Confidence medium: a steady hand sum.

### 15. WATCHER 185, together with SHORT 109

- **Old:** `We calculate about 930 A from the battery until the supply is cut.`
- **New:** `We estimate about 1,250 A (600 to 2,500 A) from a small high-power pack of nine cells in series, until the supply is cut. Eight such strings side by side could give about 2,850 A. No pack has been chosen or measured.`
- **In the same step, in SHORT, old:** `[WATCHER](WATCHER.md) says about 930 A because it starts from 42 V. `
- **New:** (delete)
- **Reason:** 930 A belongs to the older 42 V joint and a guessed 45 mΩ. Nine full cells give 37.8 V. The sentence in SHORT would become false.
- **Source:** `blind/pack-short-COMPARE.md`; `followup/battery-current-COUNT.md`, row 4. By hand 37.8 V ÷ 30 mΩ = 1,260 A and 37.8 V ÷ 13.25 mΩ = 2,850 A. Confidence medium: an estimate from cell data.

### 16. WATCHDOG 11

- **Old:** `If such a program puts full voltage on the heavy joint, the hand goes 58 mm further, with or without this patch ([simulation](FAULTWIRE.md#two-faults-that-a-pulse-does-not-report)).`
- **New:** `If such a program puts full voltage on the heavy joint, the hand goes up to 74 mm further in the worst of 60 simulated machines (62 mm in a second set of 60), with or without this patch ([simulation](CURRENTCHECK.md)).`
- **Reason:** 60 machines found a worse case than the 4 behind the old number.
- **Source:** topics/CURRENTCHECK.md:79. Confidence high for the simulation.

### 17. WATCHER 92, before the tables

- **Old:** `The heavy joint's hand is 0.4 m out.`
- **New:** `The heavy joint's hand is 0.4 m out. **Its mass sits 0.1 m from the joint,** much like a loaded knee. By hand, an arm with its weight at the hand goes further when a fault strikes above about 2 rad/s, and less far from rest. These tables were not rerun for such an arm. Do not shorten any distance because of this.`
- **Reason:** the load is 17.6 kg at 0.10 m, about 0.2 kg·m².
- **Source:** `studies/watcher/sim.py`, `KINDS`; `followup/true-arm.md`. Confidence medium: no vote checked these tables.

### 18. GUARD, under the heavy-joint table (line 160 on)

- **Old:** `**Lowering is the hard case, and no arrangement stays inside 50 mm for every fault.**`
- **New:** `The heavy joint's mass sits 0.1 m from the joint. An arm with a weight at the hand needs its own runs.` then an empty line, then the old text
- **Reason and source:** as edit 17; `studies/guard/sim.py`, `KINDS`.

## C. True, but claims more than was shown

### 19. WATCHMORE 54

- **Old:** `The board stops for the four rules; the force rule only writes a warning.`
- **New:** `The board stops for the four rules, but only until a brake has been ordered to close. From then on it ignores them, and no fault that strikes during a stop was scored. The force rule only writes a warning.`
- **Reason:** a torque that goes wild during a planned stop would not be caught by the new rules.
- **Source:** `studies/watchmore/fit.py:28`, `s.closed is None`. Confidence high.

### 20. WATCHMORE 30

- **Old:** `An order is more than 0.02 rad from where the last one was heading`
- **New:** `An order is more than 0.02 rad from where the last one was heading. Orders that drift away smoothly pass this rule and the other three. That fault was not scored here`
- **Reason:** a smooth drift keeps counting, keeps its own torque and leaves the voltage alone.
- **Source:** `studies/watchmore/rules.c`, jump rule; `orders/ours.md`, row 6. Confidence high. The full stop is left out at the end because this is a table cell.

### 21. WATCHMORE 217

- **Old:** `Longer gaps end the drive's permission to run, a rule that is already there.`
- **New:** `Longer silence ends the drive's permission to run, a rule that is already there. Old orders sent again do not end it today. Nor do orders that all become late by the same time, up to about 18 ms.`
- **Reason:** the drive renews the permission for any order number.
- **Source:** `studies/patchreview/patches/0102-permission-latch.patch`, `Arm`; `orders/ours.md`, rows 1 and 3. Confidence high. When the code of [card 16](../guide/apply/win-16.md) is in, delete the second sentence.

### 22. WATCHMORE 5

- **Old:** `We watched each run for 0.45 s after the fault.`
- **New:** `We watched each run for 0.45 s after the fault. 13 of the 18 newly noticed runs are one fault, "one order repeated for ever", which its rule was built to find. Without that fault the count is 131 → 126 of 288. The larger gain is in how soon and how far.`
- **Reason:** one fault carries most of the headline. By hand 16 − 3 = 13; 144 − 13 = 131; 304 − 16 = 288.
- **Source:** the page's own table, lines 71 to 73; `code-studies/watchmore-REVIEW.md`, A. Confidence high.

### 23. WATCHMORE 9

- **Old:** `the only one of the four it tests, stopped nobody.`
- **New:** `the only one of the four it tests, stopped nobody. The nearest machine reached 98 % of the limit, so a margin is not shown.`
- **Source:** `studies/watchmore/results/hours.json`, nearest 0.978. Confidence high.

### 24. WATCHMORE 119

- **Old:** `This also caps the torque rule at 98 %: before a push gets stronger, today's board has stopped.`
- **New:** `The torque rule came to 98 % of its limit in this work. Whether a harder push can pass the limit before today's board stops the arm is not known.`
- **Reason:** 98 % is the largest value seen, not a proven cap.
- **Source:** as edit 23. Confidence high.

### 25. WATCHMORE 113, as a new bullet; the table row stays

- **Old:** `- **Replaying a recording with new sensor errors**`
- **New:** `- **The 0.3 % is for about one hour of work each.** For 24 joints like this one, these runs cannot rule out one false stop in about 14 hours. That is the worst the data allow, not what we expect.` then, on the next line, the old text
- **Reason:** the hour is missing. By hand 24 × 0.00307 = 0.074 an hour, and 1 ÷ 0.074 = 13.6 hours.
- **Source:** `hours.json`, 975 hours over 1000 machines. Confidence high. *Test:* the table row must stay letter for letter.

### 26. WATCHMORE 117

- **Old:** `On 111 recorded healthy runs it came as close to the limits as the full joint did (correlation 0.99 at two tighter limits). It has no supply, no message delays and no drive program.`
- **New:** `On 111 recorded healthy runs of 8 development machines its force rule agreed with the full joint (correlation 0.99 at two tighter limits; at the first, both models hit the cut-off value). Both models share the same machines and friction law, so this checks the program, not our guesses. The small model has no supply, no message delays and no drive program.`
- **Source:** `studies/watchmore/results/agree.json`; `code-studies/watchmore-REVIEW.md`, 8. Confidence high.

### 27. WATCHMORE 160

- **Old:** `- **Measure your gear's friction first.** Expect false warnings once it takes more than about 1.4 N·m plus 26 % of the load. That was the lowest friction that caused one here, 2.2 times our nominal value. Our healthy machines already go up to 2.4 times nominal, cold grease included.`
- **New:** `- **Measure your gear's friction first.** The runs warned from 2.2 times our nominal friction, but they leave out the motor's torque loss at high current. By hand a hot motor under a heavy push warns from about 1.9 times, 1.2 N·m plus 23 % of the load. Our healthy machines go up to 2.4 times nominal, cold grease included, so a stiff healthy gear may warn.`
- **Reason:** by hand 1.9 × 0.61 = 1.2 N·m and 1.9 × 11.9 % = 23 %.
- **Source:** `code-studies/watchmore-REVIEW.md`, 2 (winding at 110 °C, 41 A). Confidence medium: one steady hand case.

### 28. WATCHMORE 188

- **Old:** `**Holding is better, except when an order jumps.** Then the drive would chase the wrong order until the brake grips.`
- **New:** `**Holding is better for these faults, except when an order jumps.** Then the drive would chase the wrong order until the brake grips. The torque rule also lets go at once. That choice was not tested here.`
- **Source:** the page's table, lines 180 to 186, has no wild torque; `tests/watchmore-REVIEW.md`, hole 2. Confidence high.

### 29. GUARDPACK 9

- **Old:** `In two hours each, 3 of 400 healthy arms were stopped.`
- **New:** `In two hours each, 3 of 400 healthy arms were stopped. This count used a card that waits 3 ms. Our written stop board closes the brake after 0.23 ms without pulses, and that limit is under review. So its rate of pauses is unknown.`
- **Source:** `studies/guardpack/snap/duty.cpp:67`, `wire_n = 3`; `stopboard.c`, `.lapse_us = 230`; [conflict 2](../CONFLICTS.md). Confidence high. *Test:* "3 of 400 healthy arms were stopped".

### 30. GUARDPACK 239

- **Old:** ``**Nobody knows the x1's dead time.** The maker's heat model holds 0.7 µV·s of loss, "raised from the fitted 0.33" (`fw/moteus_hw.cc:600`). With 0.8 V across the diode, our estimate, that means 875 or 412 ns.``
- **New:** ``**We found no published measurement of the x1's dead time, but the maker's own fit points to the shorter value.** The maker fitted 0.33 µV·s of loss to heat measurements, then raised it to 0.7 to stay on the safe side (`fw/moteus_hw.cc:600`). With 0.8 V across the diode, typical in its data sheet, that means 412 or 875 ns.``
- **Reason:** the evidence now favours the bought drive: with 412 ns the x1 stopped 187 of 384, against 171 for Revision E.
- **Source:** code comment opened; [onsemi FDMT80080DC](https://www.onsemi.com/pdf/datasheet/fdmt80080dc-d.pdf), diode forward voltage 0.8 V typical and 1.2 V at most, at 36 A, opened. Confidence medium: a heat fit is not a time measurement.

### 31. WATCHER 194, placed under the table

- **Old:** `| Supply-cut card | 1.15 to 1.88 | 0.744 | **0.221** |`
- **New:** the old row, then an empty line, then `The 0.632 assumes that 1 brake in 100 fails when needed. If 1 in 1,000 fails it becomes 6.7. If 1 in 10 fails it becomes 0.030 ([GUARD](GUARD.md)).`
- **Reason:** the mark depends mostly on a guess about brakes.
- **Source:** topics/GUARD.md:206; `studies/faulttree/params.py:59`. Confidence high for the sum.

### 32. WATCHDOG 144

- **Old:** `with its saved settings, unless the reset fell within a save.`
- **New:** `with its saved settings, unless the reset fell within a save. After a cut save the drive may start with some guards missing and with bus address 1 (code reading, not tried). Compare all settings at every start, and give no joint address 1.`
- **Source:** `patches/whole.md`, 7; `patches/SECOND.md`, change 3. Confidence medium.

### 33. GUARDPACK 47 and 48, as the first bullet after the table

- **Old:** `- **These scores hold for fast moves.**`
- **New:** `- **At rest, large slips take longer.** A 90° slip was stopped after 16 to 49 ms and a 180° slip after 8 to 14 ms. By hand, a working jump check would need about 0.5 ms.` then, on the next line, the old text
- **Source:** 12 stored rows on six machines, read by two reviewers (`code-studies/guardpack-REVIEW.md`, 1). Confidence high for the rows, medium for 0.5 ms.

### 34. GUARDPACK 92

- **Old:** `With the old limit those were 0.8, 0.4 and 0.3.`
- **New:** `With the old limit those were 0.8, 0.4 and 0.3. All six are for a holding current of 14 A. With the new limit a 46° slip needs about 3.2 rad/s at 40 A and 3.4 at 60 A.`
- **Reason:** the limit grows with current. By hand (1.5 + 0.3 × 0.024 × 40) ÷ 0.564 = 3.17, and with 60 A it is 3.43.
- **Source:** `tests/guards.md`, claim 2. Confidence high. *Test:* the sentence before must not be split.

### 35. GUARDPACK 124

- **Old:** `6 with moteus and 11 with Revision E.`
- **New:** `6 with moteus, **all of them holding**, and 11 with Revision E.`
- **Source:** `code-studies/guardpack-REVIEW.md`, 3; not recounted here. Confidence high.

### 36. GUARDPACK 275

- **Old:** `400 simulated arms, two working hours each, one set of motors per arm, all checks and the card at once.`
- **New:** `400 simulated arms, two working hours each, one set of motors per arm, with **our** checks and the card at once. The maker's own error rules and bad readings of the motor's angle sensor are not in this count.`
- **Reason:** line 265 of the same page says that one such reading can stop the drive.
- **Source:** `code-studies/guardpack-REVIEW.md`, B. Confidence high.

### 37. GUARDPACK 310

- **Old:** `- **Repeat the motor set-up test regularly** to find slow wear.`
- **New:** `- **Repeat the motor set-up test regularly** to find slow wear, and correct the resistance for temperature. In one builder's log a loose wire showed only 6 to 7 % more, about what 17 °C of warming gives.`
- **Reason:** by hand 54.32 and 54.70 ÷ 51.27 mΩ = 5.9 and 6.7 % more; 17 × 0.39 % = 6.6 %.
- **Source:** user report, `field/SECOND-1.md`, finding 11; the log was not reopened. Confidence medium.

## Dropped or moved

- **WATCHMORE 29 and 125** (order numbers): moved to [card 16](../guide/apply/win-16.md), step D, which has its own ready text for both lines.
- **WATCHMORE 113, table row:** a test compares it letter for letter. Edit 25 adds a bullet instead.
- **"28 %" and "39 %" of motor angles:** replaced by 10 % and 13 % in edit 14.
- **"20 to 28 mm" and "20 to 24 mm" more for a later freeze:** the errors pull in opposite directions, so no new number.
- **"Up to 7.6 kA" in WATCHER:** only a sizing figure for a stiff pack; the newest count gives 2,850 A.
- **"The timeout works if the order carries one":** wrong, because the default is 0.1 s.
- **WATCHMORE 161** (joint angle before the force sensor's zero): one vote of three.
- **WATCHER 12 to 15** (subtract the twist): the page's advice stays for a moving joint.
- **WATCHDOG 144, "15 to 18 ms":** a possible 8 ms more from the reset lead's capacitor was not checked.
- **The list of claims that still stand:** removed, because the review did not check it again.

## Experiment cards

| Question | Why | Method | By hand | Would change our minds | Load | Priority |
|---|---|---|---|---|---|---|
| Does a repaired jump check see a 46° slip at rest without stopping healthy joints? | Decides whether GUARDPACK's main weakness is physics or our setting | Predict the angle from the last speed, 0.025 rad of room. Plant 23°, 46°, 90° and 180° while holding. Repair the counter's time step, then recount healthy hours with sensor noise of 0.0001, 0.0005 and 0.002 rad | 46° and more in 0.5 ms, 23° missed, no healthy stop | A healthy stop at 0.0005 rad of noise | light, then heavy | high |
| When is the worst moment for a frozen drive? | 71 to 106 mm is quoted as clearance | Freeze every 10 ms from 0.22 to 0.50 s, brakes that grip in 20 and 32 ms. First today's load and brake, then an arm with a weight at the hand and the size 80 brake | A peak near 0.40 s, later than the moments tried | A peak at the tested 0.36 s | light | high |
| Does a wild torque during a planned stop go unanswered? | The new rules are silent then (edit 19) | Lose the current limit 15 ms after a planned stop, 8 machines, with and without the torque rule allowed to act | Only the changed board acts | Today's other rules end it as soon | heavy | high |

## What this page does not cover

- No program or test was run. *Test* notes come from reading the tests.
- Hand sums are estimates, and stored results were spot-checked only.
- Not reopened: ST's manual, the maker's release notes and the builder's log.
- Library files that never name these pages may have been missed.
