# Corrections for SHORT, REGEN, SUPPLY and FALSESTOP

**Proposal only: needs the owner's yes. Nothing applied.**

**33 proposals, most important first. None changes the advice to buy moteus drives.** The first eight matter most: they remove a cure that is not proven, or raise a number that a part must survive.

*2026-12-23. Third version, after a [review](SHORT-REVIEW.md). Reading and hand sums only: no test, model or script was run. Project numbers are simulation or estimates; nothing has been built.*

**How to use it.** The four pages are in `docs/independent-commercial/topics/`. Find the old text, not the line number. Each old text is copied from the page. The rest of its line stays. Links in the new texts work from `topics/`. "Library" below means `docs/independent-commercial/library/`.

**Kinds.** Wrong: false today. Rerun: right for older inputs, and the new figure is only a hand sum. Too strong: says more than the evidence. Better: we now know more.

## First: numbers and cures that could mislead a design

### 1. SHORT 138: filters are not a proven cure (wrong)

Old:
```text
- **A small filter, 10 Ω and 0.1 µF, helps the supply pin only.** The current-sense pins have the same limit and must follow the sense resistor.
```
New:
```text
- **A small filter, 10 Ω and 0.1 µF, helps the supply pin.** TI also describes filters for the current-sense pins (SLUSEE5E pp. 37–39), but against noise and false trips, not for this limit. If the two sense filters differ by 10%, a jump could put about 0.6 V between pins that allow 0.3 V, by hand. So filters are not a proven cure. Simulate another driver chip before this board is drawn.
```
- **Reason:** "must follow the sense resistor" is false, because filters can go there. The sum: a 16.2 V jump × 0.10 × 0.37 = 0.6 V.
- **Source:** TI SLUSEE5E p. 7 (0.3 V and 60 V/µs) and pp. 37–39, opened. Library `stopboards/SECOND.md`, change 4 (2 votes).

### 2. SHORT 120: the sense resistor's own inductance is missing (too strong)

Old:
```text
With 0.3 mΩ it is 0.20 V, and 0.17 V on the heavy branch.
```
New:
```text
From resistance alone it is 0.20 V with 0.3 mΩ, and 0.17 V on the heavy branch. The resistor's own inductance adds to that. The maker promises only less than 2 or 3 nH, by size. At those limits one resistor adds 0.15 to 0.23 V with 0.5 µH of wire, and 0.8 to 1.1 V with 0.1 µH. Two side by side add half. Our model leaves this out, so the 0.3 V limit is not shown to hold.
```
- **Reason:** 37.8 V ÷ 0.5 µH = 76 A/µs, and × 2 to 3 nH gives 0.15 to 0.23 V. With 0.1 µH it is five times more.
- **Source:** Bourns CSS2H-2512 and CSS2H-3920 sheets, read by the earlier readers. Library `stopboards/SECOND.md`, change 5 (model part: 2 votes).

### 3. REGEN 35: one drive's own diode is not enough for the chosen motor (rerun)

Old:
```text
They are overloaded: about 134 W each for 36 ms, against roughly 105 W that we extrapolate from the datasheet at 25 °C.
```
New:
```text
They are overloaded: about 134 W each for 36 ms, against roughly 105 W that we extrapolate from the datasheet at 25 °C. **These figures are for the old 250 W motor.** At the 704 W of the chosen motor, one x1's own diode would let about 80 to 84 V through, by hand. The x1's transistors are rated 80 V.
```
- **Reason:** the diode starts to conduct at 57.6 to 61.8 V and has about 2.62 Ω beyond that. V × (V − 61.8) ÷ 2.62 = 704 W gives 83.8 V. The table at line 41 has the same limit.
- **Source:** Vishay 87606 p. 2 and onsemi FDMT80080DC p. 1, read by the reviewer. Library `switch/regen.md`, finding 6.

### 4. REGEN 72: shorting the windings may exceed the x1's rating (rerun)

Old:
```text
The supply does not rise, but current peaks at 108 A in a joint limited to 60 A.
```
New:
```text
The supply does not rise, but current peaked at 108 A in a joint limited to 60 A, with the older motor. With the chosen motor at job speed it could pass 200 A by hand, above the x1's 120 A peak rating. Do not use this setting there until it is rerun.
```
- **Reason:** 9.96 V ÷ 44.8 mΩ = 222 A at 12 rad/s and 15:1, before magnetic saturation. The run used the older motor (`studies/regen/bus.py`).
- **Source:** the 120 A is in moteus `docs/reference/hardware.md` line 20, opened. The inductance behind 44.8 mΩ was not checked again.

### 5. REGEN 16: 647 W is one joint, at the old gear (wrong)

Old:
```text
The motor Package chose returns **647 W** a leg.
```
New:
```text
The motor Package chose returns **647 W** a heavy joint at 14:1, and about 704 W at the 15:1 gear we now start with (hand sum).
```
- **Reason:** 4.72 N·m × 180 rad/s = 850 W, less 146 W of winding heat = 704 W.
- **Source:** library `switch/SECOND.md`, change 8; PACKAGE line 49.

### 6. REGEN 103: the diode table is for 14:1 (rerun)

Old:
```text
This is `hot_diodes` in `studies/regen/bus.py`
```
New:
```text
**These rows are for 14:1.** At 15:1 expect up to 9% more heating. From an 85 °C start that is about 172 °C with eight and 147 °C with sixteen, by hand. The limit is 150 °C. Not rerun.

This is `hot_diodes` in `studies/regen/bus.py`
```
- **Reason:** 704 ÷ 647 = 1.088. The rise of 80 °C becomes 87, and 57 becomes 62.

### 7. SHORT 113: the heavy branch at the 15:1 gear (rerun)

Old:
```text
| Heavy, two joints | 77 A | 140 to 180 A | JJN-60 | 3.2 times |
```
New:
```text
| Heavy, two joints | 82 A at the 15:1 gear, by hand (77 A at 14:1) | 140 to 180 A | JJN-60 | 3.0 times |
```
- **Reason:** two joints × (808 + 151) W ÷ 0.95 ÷ 24.8 V = 81 to 82 A, depending on rounding. Fuse and trip stay.
- **Source:** `studies/short/branch.py` line 14 uses 14:1. Library `switch/SECOND.md`, change 5 (3 votes).
- **Together with:** STOPBOARD 228, which repeats 77 A. Its own [proposal](STOPBOARD.md) covers it. `test_short.py` needs "77 A" to stay on this page.

### 8. SHORT 121: the same, for the fuse (rerun)

Old:
```text
A 200 ms heavy burst uses about 10% of its melting energy.
```
New:
```text
At 82 A, a 200 ms heavy burst uses about 12% of its melting energy.
```
- **Reason:** 82² × 0.2 s = 1,345 A²s, of about 11,600.

## Second: statements that are wrong or could cost money

### 9. SUPPLY 38: the n1 fault (wrong)

Old:
```text
It published the cause and invited owners to ask about refunds or replacements.
```
New:
```text
It published the cause and says it emailed n1 buyers of the past year about refunds or replacements for boards with that damage. The damage was mostly at 36 V or more with poor motor-wire solder. Newer firmware fixes the setting: load 1.2.1 or later.
```
- **Reason:** the post invites nobody to ask. The maker says 1.1 or newer; our own count asks for 1.2.1 for other reasons.
- **Source:** [maker's post](https://blog.mjbots.com/2026/08/20/moteus-n1-gate-drive-strength-fix/), read again through a page tool. Library `field/SECOND.md`, rows 1 and 3 (3 votes each).

### 10. SUPPLY 22: Tinymovr is closed from 3.1 (wrong)

Old:
```text
Firmware is GPL and there is a hardware folder. We did not check that it builds
```
New:
```text
**Weak for new versions.** Open firmware (MIT) stops at 3.0.0; from 3.1 it is closed. The hardware folder holds mechanical files, not board source
```
- **Source:** [README](https://raw.githubusercontent.com/tinymovr/Tinymovr/master/README.md), read again through a page tool. The missing board source rests on library `open/drives.md`, finding 12.

### 11. SHORT 114: a heavier shoulder (too strong)

Old:
```text
Peaks are our calculation at an empty battery,
```
New:
```text
**The arm row counts four light motors.** With an x1 and M8325s at both lifting joints of the shoulder, the draw at the same load stays near 23 A. With both at their 60 A limit it could reach about 54 A, by hand. The fuse carries 130 A for 0.1 s, 2.4 times that, but would melt after a minute or two at 54 A.

Peaks are our calculation at an empty battery,
```
- **Reason:** at 14:1 and 5 rad/s, 2 × 5.85 A + 2 × 21.2 A = 54 A. The first draft counted one heavy shoulder joint; the newest vote has two per arm.
- **Source:** library `cost/SECOND.md`, change 2 (3 votes). Fuse curve points in `branch.py`, read by eye from Eaton 1025: 100 A for 1 s, 45 A for 300 s.
- **Keep 23 A in the table:** `test_short.py` looks for it.

### 12. SHORT 124: the contactor (too strong)

Old:
```text
the Sensata GV24 is rated to break 3000 A, enough only if battery and wiring exceed 12.6 mΩ.
```
New:
```text
the Sensata GV24 is rated to break 3000 A once, at 400 V. That is enough only if battery and wiring exceed 12.6 mΩ. Eight strings of cells come close, about 13 mΩ, so it needs the main fuse in front of it. Ask the maker about current in the other direction, which braking causes, and whether the version we listed, GV241CAB, can be ordered.
```
- **Source:** Sensata GV24 sheet ("1 cycle", and a request to consult the maker for current from A2 to A1), opened. Library `battery/fuses.md`, finding 7; `cost/SECOND.md`, change 7 (3 votes).

### 13. SHORT 109: 45 mΩ is a guess (too strong)

Old:
```text
A battery with 45 mΩ of total resistance gives 840 A into a short.
```
New:
```text
A battery with 45 mΩ of total resistance, our guess, gives 840 A into a short. Cell data suggest about 1,250 A for a small high-power pack (600 to 2,500 A). Eight strings of cells side by side, needed only if eight heavy joints must peak together, could give about 2,850 A. All are estimates.
```
- **Reason:** 37.8 V ÷ 13.25 mΩ = 2,850 A. The branch fuses break 20 kA, so they stay.
- **Source:** library `blind/pack-short-COMPARE.md`; `followup/battery-current-COUNT.md`, change 4.

### 14. SHORT 125: a fuse not to pair with a small pack (better)

Old:
```text
- **Rejected:** Littelfuse MIDI 498 (32 V) and Bel 0ACH (breaks 1000 A).
```
New:
```text
- **Rejected:** Littelfuse MIDI 498 (32 V) and Bel 0ACH (breaks 1000 A).
- **Do not pair a pack of four strings with a JJN-200 main fuse.** A nearly empty pack gives only about 687 A into a short, by hand. The fuse would need about 0.5 to 1 s to melt.
```
- **Source:** library `followup/battery-current-COUNT.md`, change 3 (3 votes). Not summed again here.

### 15. FALSESTOP 122: the count used a slower card (rerun)

Old:
```text
all from noise we assumed on the fault wire ([GUARDPACK](GUARDPACK.md#false-stops-of-everything-together))
```
New:
```text
all from noise we assumed on the fault wire ([GUARDPACK](GUARDPACK.md#false-stops-of-everything-together)). This card waits 3 ms. The present [stop board](STOPBOARD.md) acts after 0.23 ms without pulses, with about 0.5 ms proposed, so its false stops are not counted
```
- **Source:** `studies/boardfirmware/fw/stopboard.c` line 17 (`lapse_us = 230`), opened. Library `blind/false-stops-COMPARE.md`, section 4; `stopboards/SECOND.md`, change 3 (3 votes for 0.44 to 0.55 ms).

### 16. FALSESTOP 120: ten bad readings are not enough by themselves (too strong)

Old:
```text
Our check needs 10 bad readings in a row.
```
New:
```text
Our check needs 10 bad readings in a row, the last still wrong by more than about 0.25 rad at the heavy joint's motor shaft.
```
- **Reason:** its allowance grows with each refused reading: 10 × 450 rad/s × 50 µs + 0.02 = 0.245 rad.
- **Source:** `studies/guard/drivecheck.c`, `dc_judge`, and `studies/guardpack/sim.py` line 59, opened. Library `code-studies/guardpack-REVIEW.md`, bug 1.

### 17. FALSESTOP 155: the same (too strong)

Old:
```text
with bursts averaging 10 readings, 39% reach ten.
```
New:
```text
with bursts averaging 10 readings, 39% reach ten. On the heavy joint they count only if the error is above about 0.25 rad. Smaller errors are left to other checks.
```

### 18. FALSESTOP 77: the x1 has another angle chip (better)

Old:
```text
A common magnetic sensor, the AS5047P, may be 0.8° crooked at best magnet placement and 25 °C (data sheet p. 9). So it needs a correction table made on the motor. moteus stores such a table (`motor.offset`, `fw/motor_position.h:544`). We found no figure for what is left after it. **Measure that first.**
```
New:
```text
The n1's magnetic sensor, the AS5047P, may be 0.8° crooked at best magnet placement and 25 °C (data sheet p. 9). The x1's MA600 is rated 0.6° at most, at 25 °C and a 45 mT magnet field. After calibration with its own 32-point table it is rated 0.1° at most (Rev. 1.0 p. 7). Warming can add up to 0.0045° per °C, or about 0.2° over 50 °C. So either chip needs a correction table made on the motor. moteus stores its own table (`motor.offset`, `fw/motor_position.h:544`). What is left on a real motor is unknown. **Measure that first, cold and warm.**
```
- **Reason:** 0.0045 × 50 = 0.23°, nearly the whole 0.25° we can afford.
- **Source:** MPS MA600 Rev. 1.0 p. 7 and moteus `hw/x1/aux1.kicad_sch` (MA600), opened. The n1's chip rests on an earlier reader. The confidential MA600A sheet was not used.

### 19. FALSESTOP 9: the 0.25° rule is half tested (too strong)

Old:
```text
At 0.41° the check stops healthy arms again.
```
New:
```text
At 0.41° the check stops healthy arms again. This number comes from our formula. No test has compared its angle part with the real check.
```
- **Reason:** if that part were half its true size, the need would be about 0.13°.
- **Source:** library `tests/guards.md`, row 8, and its review.

## Third: battery wording

### 20. REGEN 5: eight or nine cells (too strong)

Old:
```text
Hand drives then need their own 24 V converter.
```
New:
```text
Hand drives then need their own 24 V converter. A later review voted two to one to plan on eight cells at 15:1, held to 10 rad/s. It is about 60% sure, because the leg speed we really need is unknown. Buy no pack yet.
```
- **Source:** library `debates/battery-FINAL.md`; `CONFLICTS.md`, section 5.

### 21. REGEN 9: when eight cells are enough (too strong)

Old:
```text
8 cells also passed Package's bad day if the motor carries only the load at rest.
```
New:
```text
At 15:1 with a nearly empty battery, 8 cells have about 4% of voltage to spare on a bad day at 10 rad/s, by hand. At 12 rad/s they fall 10% short. Motor heat at rest is not shown to pass a bad day with either count.
```
- **Reason:** 11.20 V available ÷ 10.78 V needed = 1.04.
- **Source:** library `debates/battery-FINAL.md` and `battery-VERDICT2.md`.
- **Keep** "Do not buy a 9-cell pack yet" in front: `test_first_steps.py` looks for it.

### 22. REGEN 10: a lower charge is not enough (too strong)

Old:
```text
- **On 9 cells, stop charging at 75 to 80%** if the battery is to count as protection.
```
New:
```text
- **On 8 or 9 cells, stop charging at 75 to 80%** if the battery is to count as protection. That is not enough alone: limit braking too. Cold, heat and the pack's own current limit can still block charging, so treat a refusal as normal.
```
- **Source:** moteus `electrical-setup.md` lines 104–108. Library `battery/SECOND.md`, finding 5; `followup/battery-current-COUNT.md`, change 6 (3 votes).

### 23. REGEN 11: a short is not the only cause of fire (too strong)

Old:
```text
By our estimate a short draws about 840 A, and 7.6 kA from a stiff pack ([Short](SHORT.md#fuse-and-switch-for-each-branch)).
```
New:
```text
By estimate a short draws about 600 to 2,500 A from a small pack, and 7.6 kA from a stiff one ([Short](SHORT.md#fuse-and-switch-for-each-branch)). Overcharge, defects, heat and water can start a fire too, and a fuse does not stop those.
```
- **Source:** proposal 13; library `battery/fire.md`.

### 24. REGEN 124: how high the supply goes (too strong)

Old:
```text
Cut together, a stuck drive's motor energy can push the supply over 200 V ([reset stop](RESETSTOP.md)).
```
New:
```text
Cut together, a stuck drive's motor energy can push the supply over 200 V if only the drive's own small capacitors catch it, or to about 63 V by hand with 1.2 mF beside the drive ([reset stop](RESETSTOP.md)). Both exceed the 54 V limit. The model left out the drive's own diode.
```
- **Reason:** 1.65 J from 37.8 V gives 224 V on 68 µF and 63 V on 1.27 mF.
- **Source:** `studies/resetstop/motor.py` line 16. Library `field/revisions.md`.

## Fourth: useful additions

### 25. SUPPLY 115: when our own card pays (too strong)

Old:
```text
The project's card as costed is about $2,500 dearer per robot than moteus, so it never pays on price. Only an imagined lean version saves money:
```
New:
```text
The project's card as costed is about $2,500 dearer per robot than moteus with less protection, so there it never pays on price. If both protect every motor, custom is about $560 cheaper for one robot, and needs roughly 460 robots to repay its extra engineering ([architecture study](../ARCHITECTURE.md)). Without that protection, only an imagined lean version saves money:
```
- **Reason:** $23,320 − $22,758 = $562. The 460 uses a saving of $856 a robot at 100 robots, and $390,000 of extra cost.
- **Source:** ARCHITECTURE lines 9, 66, 67 and 178, opened.

### 26. SUPPLY 3: the same, in the summary (too strong)

Old:
```text
Against the project's card as costed it stays cheaper at any volume.
```
New:
```text
Against the project's card as costed it stays cheaper at any volume, unless every motor needs its own protection. Even then our card needs roughly 460 robots to repay its engineering.
```

### 27. SUPPLY 5: shop stock (better)

Old:
```text
We do not know how many chips or finished boards mjbots holds.
```
New:
```text
We do not know its chip stock. Undated copies of its shop listed 220 or 486 x1, 137 n1 and 2,530 c1, but some of the same pages also said "Sold out".
```
- **Source:** library `cost/prices.md`, findings 2 and 3; `blind/drive-price.md`. The shop was not opened again.

### 28. SUPPLY 53: the same (better)

Old:
```text
We have no 2026 reading for the c1 or x1, and none at all for the new r5.
```
New:
```text
For the c1 and x1 we have only undated copies, which conflict. We have none for the new r5.
```

### 29. SUPPLY 168: the same (better)

Old:
```text
We read no live mjbots stock page and do not know its chip stock.
```
New:
```text
We read no live mjbots stock page, the undated copies conflict, and we do not know its chip stock. Look at the live page before ordering.
```

### 30. SHORT 93 and 172: how slowly the x1 switches off (better)

Line 93, old:
```text
Expect to lose the board.
```
Line 93, new:
```text
Expect to lose the board. As delivered, the x1 took 35 to 44 µs to switch off here, because its capacitors empty first. We do not know whether the second transistor survives.
```
Line 172, old:
```text
The chip switches off near 5.6 V. Our model does not include that.
```
Line 172, new:
```text
The chip switches off near 5.6 V. Our model does not include that. The x1's chip has a similar lockout at 6.1 to 6.8 V, also not modelled. It could switch the x1 off sooner than our 35 µs.
```
- **Source:** stored runs, through library `blind/fet-short-COMPARE.md`. TI SLVSDY6A, through `followup/shorted-drive-COUNT.md`, row 6 (3 votes).

### 31. SHORT 122: where the wire check ends (better)

Old:
```text
We did not check steady heating in a bundle.
```
New:
```text
In a slow overload our sum holds for about 10 s on the thin wire and 15 s on the thick one. After that the wire survives only if it sheds heat, which we did not check in a bundle.
```
- **Source:** library `battery/fuses.md`, finding 12. The fuse curve was read by eye.

### 32. FALSESTOP 25 and 142: two figures that flatter us (too strong)

Line 25, old:
```text
- **The mark:** 0.632 false stops per branch in 500 hours, from the [fault tree](FAULTTREE.md).
```
Line 25, new:
```text
- **The mark:** 0.632 false stops per branch in 500 hours, from the [fault tree](FAULTTREE.md). There, dropped loads cancel the harm that a watcher prevents. It equals 3.8 per 24-joint robot, so it is not a comfort target.
```
Line 142, old:
```text
The moteus chip's 10 µV/°C is a typical value with no maximum (DRV8353, p. 14).
```
Line 142, new:
```text
The moteus chip's 10 µV/°C is a typical value with no maximum (DRV8353, p. 14). The channel now planned uses another chip with a voltage divider behind it. With two unmatched resistors the divider could add up to 1.7 mA/°C, by hand. The lead over moteus is then about 10 times. Reviewers ask for a drift-matched pair.
```
- **Reason:** 0.632 × 6 branches = 3.8. On 0.5 mΩ, 10 µV/°C is 20 mA/°C, against 0.2 + 1.7 = 1.9. This compares moteus's typical value with our worst case.
- **Source:** library `blind/false-stops-COMPARE.md`; `evboard/SECOND.md`, change 3 (3 votes for matching).

### 33. REGEN 156 and SHORT 97: small updates (better)

REGEN 156, old:
```text
- **Voltage ratings of the drives' transistors.** We used only the makers' overall limits.
```
REGEN 156, new:
```text
- **Voltage ratings of the other drives' transistors.** We used only the makers' overall limits. The x1's are rated 80 V (onsemi FDMT80080DC p. 1). That is no permission to exceed the maker's 54 V.
```
SHORT 97, old:
```text
We did not run the shorted-lead cases on those.
```
SHORT 97, new:
```text
We did not run the shorted-lead cases on those. Its later [gate page](../../rev-e/GATES.md) keeps the LMG1205 driver only as a conditional challenger.
```
- **Source:** `docs/rev-e/GATES.md` line 3, opened.

## The same filter sentence on two other pages

Apply these together with proposal 1.

**`topics/LATEST.md` 103.** Old:
```text
It does not protect the current-sense pins, which have the same limit and must follow the sense resistor.
```
New:
```text
It does not protect the current-sense pins, which have the same limit. Filters there are not a proven cure ([short circuits](SHORT.md#the-branch-switch-may-damage-its-own-driver)).
```
**`ARCHITECTURE.md` 139.** Old:
```text
A filter protects only the supply pin (
```
New:
```text
A filter helps the supply pin, and is not a proven cure for the current-sense pins (
```

## Dropped

- **Filters on all four pins as a repair (SHORT 138):** two of three votes dropped it, and the hand sum shows why.
- **An eight-cell figure of 79 A in the table (SHORT 113):** wait until the page changes its battery.
- **39 A for the arm branch (SHORT 114):** counted one heavy shoulder joint; replaced by 54 A.
- **"A jumping robot" as the reason for eight strings (SHORT 109):** not what the count says.
- **LMG1205 "still on hold" (SHORT 97):** older than Revision E's own words.
- **"Firmware 1.1 or newer" (SUPPLY 38):** true, but below our own minimum.
- **"40 times" better drift (FALSESTOP 142):** the page never says it, so there is nothing to correct.
- **SHORT 151, main fuse:** [card 4](../guide/apply/win-04.md), edit F, owns that line.
- **"Check the wiring between joints on one branch" (3 votes, for SHORT):** no wording is proposed, because the page has no matching sentence. It needs a decision on where it goes.

## Runs these corrections ask for

| Question and why | Method | Expected by hand | Would change our minds | Load, priority |
|---|---|---|---|---|
| Do the diodes survive 704 W? Proposals 3 and 6 | `hot_diodes` with the 15:1 gear | From 85 °C: 172 °C with eight, 147 °C with sixteen | Sixteen above 150 °C | light, 1 |
| Is the 0.25° rule right? Proposal 19 | Real check with 0.15 rad of electrical angle error | 300 ÷ 968.5 = 31% of the limit at the elbow, 2,000 electrical rad/s | More than 3 points apart | light, 1 |
| Does any driver chip survive a branch short? Proposals 1 and 2 | Branch model with resistor inductance, two chips | Today's breaks 60 V/µs, with 0.8 to 1.1 V between sense pins at 0.1 µH | Today's driver inside all its limits | light, 2 |
| How often does the present stop board stop falsely? Proposal 15 | GUARDPACK's count with 0.23 and 0.5 ms | Up to 2,000 a branch in 500 h if every guessed burst blocks pulses | Under 0.6 | light, 2 |
| Is shorting the windings safe for the x1? Proposal 4 | Same run with the M8325s at 12 rad/s | About 200 A | Under 120 A | light, 3 |

## What this page does not cover

- **No test was run.** That the new texts keep the page tests passing comes from reading `test_short`, `test_supply`, `test_regen`, `test_falsestop`, `test_guardpack`, `test_first_steps` and `test_documents`. Run them after any edit.
- **Opened for this version:** the four pages, both web pages, TI SLUSEE5E, MA600 Rev. 1.0, the GV24 sheet, and the project code and tables marked "opened". Other sources rest on the library pages or earlier readers.
- **Not checked again:** any simulation table; SUPPLY's maker sizes, tariffs and cost model; REGEN's VESC and ODrive rows.
