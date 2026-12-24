# Corrections for SHORT, REGEN, SUPPLY and FALSESTOP

**Four rows are wrong now, seven need a new run, fourteen say too much and five can say more. The rest of what we checked stands. None changes the advice to buy moteus drives.** The most useful corrections: do not offer filters as a cure for the branch switch, size a heavy pair for 82 A, plan braking energy for 704 W a joint, and stop leaning on nine cells.

Written 2026-12-23, corrected the same day by a second reader. Reading and hand sums only; nothing was run or measured. Project numbers are simulation or estimates. Paths: "library" is `docs/independent-commercial/library/`, "studies" is `independent/commercial/studies/`.

**Classes.** WRONG NOW: false as it stands. NEEDS RERUN: true for older inputs, no new run exists. WEAKER: says more than the evidence, or leaves out something that matters. STRONGER: the evidence now says more. STALE LINK: none found.

"Checked" names what a reader of this page opened, beyond the library page.

## SHORT.md

| Line | Sentence now | What is wrong | Evidence | Replacement | Class |
|---|---|---|---|---|---|
| 138 | "A small filter … helps the supply pin only. The current-sense pins have the same limit and must follow the sense resistor." | "Must follow" is false: the maker draws filters on those pins too. But they are no proven cure | library `stopboards/SECOND.md` change 4 (2 votes: correct the sentence, **drop the filter repair**). Checked: TI SLUSEE5E p. 7 and pp. 37–39. By hand: two filters that differ by 10% turn a 16.2 V jump into 16.2 × 0.10 × 0.37 = 0.6 V between pins that allow 0.3 V | "A small filter, 10 Ω and 0.1 µF, helps the supply pin. TI also draws filters on the current-sense pins (SLUSEE5E pp. 37–39), but against noise, not for this limit. If the two sense filters differ by 10%, a jump could put about 0.6 V between pins that allow 0.3 V, by hand. So filters are not a proven cure. Simulate another driver chip before this board is drawn." | WRONG NOW |
| 113 | "Heavy, two joints, 77 A … 3.2 times" | 77 A is the 14:1 gear. We now start at 15:1 | library `switch/SECOND.md` change 5 (3 votes). Checked: `short/branch.py` line 14 has gear 14. By hand at 15:1 and 56.7 A: (808 + 151) W × 2 ÷ 0.95 ÷ 24.8 V = 81 A; the reviews give 82 | "Heavy, two joints: 82 A at the 15:1 gear (77 A at 14:1), hand sum. Trips at 140 to 180 A. JJN-60. 3.0 times." If the page moves to eight cells held to 10 rad/s, the same sum gives about 79 A | NEEDS RERUN |
| 121 | "A 200 ms heavy burst uses about 10% of its melting energy." | Follows from line 113 | By hand: 82² × 0.2 = 1,345 A²s, against about 11,600 A²s | "At 82 A, a 200 ms heavy burst uses about 12% of its melting energy." | NEEDS RERUN |
| 114 | "Arm, four joints: 23 A" | Counts four be8108 motors. PACKAGE line 23 now puts an M8325s and an x1 on a loaded shoulder | Checked: `branch.py` line 14. By hand, 5 rad/s and 14:1: the shoulder at 21 N·m draws about 5 A, like the motor it replaces (5.9 A). At its 60 A limit it draws about 21 A: 17.5 + 21 = 39 A | Keep 23 A. Add: "An M8325s shoulder changes this little at the same load. At its 60 A limit the branch could reach about 39 A, by hand." 130 ÷ 39 = 3.3, so the fuse stays | WEAKER |
| 120 | "With 0.3 mΩ it is 0.20 V, and 0.17 V on the heavy branch." | Counts resistance only. The resistor's own inductance adds voltage | `stopboards/cutting.md` finding 5; `stopboards/SECOND.md` change 5. Checked: `branch.py` has no such term; Bourns CSS2H-2512 below 2 nH, CSS2H-3920 (our parts list) below 3 nH; pin limit 0.3 V, SLUSEE5E p. 7. By hand, 37.8 V ÷ wire inductance × 2 to 3 nH | "From resistance alone it is 0.20 V, and 0.17 V on the heavy branch. The resistor's inductance, up to 2 or 3 nH by size, can add 0.15 to 0.23 V with 0.5 µH of wire and 0.8 to 1.1 V with 0.1 µH. Switching off can add a pulse the other way. Our model leaves this out, so the 0.3 V limit is not shown to hold." | WEAKER |
| 109 | "A battery with 45 mΩ of total resistance gives 840 A into a short." | The sum is right. 45 mΩ has no source and is not cautious | `blind/pack-short-COMPARE.md`; `followup/battery-current.md`. Checked: `branch.py` line 11 says ESTIMATE. By hand, 8 strings of P42A at 10 mΩ plus 2 mΩ of wiring: 37.8 ÷ 13.25 mΩ = 2,850 A | "A battery with 45 mΩ of total resistance, our guess, gives 840 A into a short. Cell data suggest about 1,250 A for a small high-power pack (600 to 2,500 A), and about 2,850 A for the eight strings a jumping robot may need." Keep the 7.6 kA sentence | WEAKER |
| 124 | "The Sensata GV24 is rated to break 3000 A, enough only if battery and wiring exceed 12.6 mΩ." | True for one opening, in one current direction. Braking reverses the current | `battery/fuses.md` finding 7; `followup/battery-current-REVIEW.md` C. Checked: GV24 sheet, "1 cycle" at 400 V; the maker asks to be consulted for current from A2 to A1 | "The Sensata GV24 is rated to break 3000 A once, at 400 V. That is enough only if battery and wiring exceed 12.6 mΩ. Eight strings of cells come close, about 13 mΩ, so it needs the main fuse in front of it. Ask the maker about current in the other direction, which braking causes." | WEAKER |
| 97 | "Revision E (pin e77d0b5) has chosen no gate driver" | True at that commit, and the line already has one later note | `evboard/power.md`, contradictions. Checked: `docs/rev-e/GATES.md` line 3 | Add: "Its later pages also test the LMG1205 gate driver, still on hold." Low priority | WEAKER |
| 93, 172 | "Expect to lose the board." and the lockout sentence for the c1 | True, but the x1's slow switch-off and its own lockout are missing | `blind/fet-short-COMPARE.md`. Checked: `runs_x1_dead.json`, 35.3 and 41.5 µs; TI SLVSDY6A, drain supply lockout 6.1 to 6.8 V, 10 µs typical | Line 93, add: "As delivered, the x1 took 35 to 44 µs to switch off here, because its capacitors empty first. We do not know whether the second transistor survives." Line 172, add: "The x1's chip has a similar lockout at 6.1 to 6.8 V, also not modelled." | STRONGER |
| 122 | "We did not check steady heating in a bundle." | The point where the check ends is now estimated | `battery/fuses.md` finding 12, fuse curve read by eye. Checked by hand: 57,200 A²s for 14 AWG is reached near 10 s, 366,000 for 10 AWG near 15 s | "This covers short circuits only. In a slow overload our sum holds for about 10 s on the thin wire and 15 s on the thick one. After that the wire survives only if it sheds heat, which we did not check in a bundle." | STRONGER |

## REGEN.md

| Line | Sentence now | What is wrong | Evidence | Replacement | Class |
|---|---|---|---|---|---|
| 16 | "The motor Package chose returns **647 W** a leg." | It is one heavy joint, not a leg, and at 14:1. At 15:1 it is 704 W | `switch/SECOND.md` change 8; PACKAGE line 49. By hand: 60 A gives 4.72 N·m; × 180 rad/s = 850 W, less 146 W of winding heat | "The motor Package chose returns 647 W a heavy joint at 14:1, and about 704 W at the 15:1 gear we now start with (hand sum)." | WRONG NOW |
| 5 | "With speed and heat included, Package picks 9 cells (37.8 V)" | True of Package. A later debate voted two to one for planning on eight | `debates/battery-FINAL.md`, about 60% sure. Nine wins only at 12 rad/s, a leg speed we invented | Add: "A later review prefers eight cells at 15:1, held to 10 rad/s, two votes to one. The leg speed we really need is unknown. Buy no pack yet." | WEAKER |
| 9 | "8 cells also passed Package's bad day if the motor carries only the load at rest." | True only at lower gears, best at 12:1. At 15:1 it depends on speed. The motor's own drag was left out | PACKAGE lines 74 and 92; `debates/battery-VERDICT2.md`. By hand on a bad day at 10 rad/s: 11.20 V available, 10.78 V needed. At 12 rad/s eight fall 10% short | "At 15:1, 8 cells have about 4% of voltage to spare on a bad day at 10 rad/s, by hand, but fall 10% short at 12 rad/s. Motor heat at rest is not shown to pass a bad day with either count." | WEAKER |
| 10 | "On 9 cells, stop charging at 75 to 80%" | Right, but charge level is not the only block, and 8 cells need it too | `battery/SECOND.md` finding 5; `battery/cells.md` finding 15. Checked: moteus `electrical-setup.md` line 106 names no cell count | "On 8 or 9 cells, stop charging at 75 to 80% if the battery is to count as protection. Cold, heat and the pack's own current limit can still block charging, so treat a refusal as normal." | WEAKER |
| 11 | "By our estimate a short draws about 840 A, and 7.6 kA from a stiff pack" | The current is a guess. A short is not the only cause of fire | SHORT line 109 above; `battery/fire.md`, contradictions | "A lithium pack can start a fire. A short may draw about 600 to 2,500 A from a small pack, and 7.6 kA from a stiff one. Overcharge, defects, heat and water can start one too, and a fuse does not stop those." | WEAKER |
| 96–103 | Eight diodes reach 165 °C from 85 °C, sixteen 142 °C | Computed at 647 W | Same as line 16. 704 ÷ 647 = 1.09. By hand, scaling the rise: eight about 172 °C, sixteen about 147 °C; eight from 60 °C about 146 °C. The limit is 150 °C | Add: "These rows are for 14:1. At 15:1 expect up to 9% more heating: by hand about 172 °C and 147 °C from an 85 °C start. Not rerun." | NEEDS RERUN |
| 35, 41 | The x1's own diodes hold the supply at 66 to 69 V | True for the older 250 W motor only | `switch/regen.md` finding 6: Vishay 87606, SMBJ51D, 61.8 V at 1 mA and 81.2 V at 7.4 A. By hand at 704 W: about 80 to 84 V | Add under the table: "With the chosen motor at 704 W, one x1's own diode would let about 80 to 84 V through, by hand. Its transistors are rated 80 V." | NEEDS RERUN |
| 72 | "The supply does not rise, but current peaks at 108 A in a joint limited to 60 A." | Run with the older motor | Checked: `regen/bus.py` line 13. By hand for the M8325s at 12 rad/s and 15:1: 9.96 V ÷ 44.8 mΩ = about 220 A before magnetic saturation. The x1 is rated 120 A peak | "The supply does not rise. Current peaked at 108 A with the older motor. With the chosen motor at job speed it could pass 200 A by hand, above the x1's 120 A rating. Do not use this setting there until it is rerun." | NEEDS RERUN |
| 124 | "Cut together, a stuck drive's motor energy can push the supply over 200 V." | Holds for the drive's own small capacitors, with its diode left out | `field/revisions.md`, contradictions; `switch/regen.md`. Checked: `resetstop/motor.py` line 16 has board capacitors only. By hand, 1.65 J gives about 224 V on 68 µF and 63 V on 1.27 mF | "Cut together, a stuck drive's motor energy can push the supply over 200 V if only the drive's own small capacitors catch it, or to about 63 V by hand with 1.2 mF beside the drive. Both exceed the 54 V limit. The model left out the drive's own diode." | WEAKER |
| 156 | "Voltage ratings of the drives' transistors. We used only the makers' overall limits." | The x1's are now read | `battery/cells.md` finding 4. Checked: onsemi FDMT80080DC p. 1 | "Voltage ratings of the other drives' transistors. The x1's are 80 V (onsemi FDMT80080DC p. 1). That is no permission to exceed the maker's 54 V." | STRONGER |

## SUPPLY.md

| Line | Sentence now | What is wrong | Evidence | Replacement | Class |
|---|---|---|---|---|---|
| 22 | "Firmware is GPL and there is a hardware folder. We did not check that it builds" | The firmware is MIT, frozen at 3.0.0. Newer versions are closed | `open/REPORT.md` finding 9; `open/drives.md` line 138. Checked by both readers: [Tinymovr README](https://raw.githubusercontent.com/tinymovr/Tinymovr/master/README.md), through a page tool. The project as a whole is GPLv3 | "**Weak for new versions.** Open firmware (MIT) stops at 3.0.0. From 3.1 it is closed. The hardware folder lists mechanical files, not board source" | WRONG NOW |
| 38 | "It published the cause and invited owners to ask about refunds or replacements." | The post invites nobody to ask. It says buyers had already been emailed | `field/reports.md` finding 10; `studies/supply/facts.csv` line 6. Checked by both readers: [maker's post](https://blog.mjbots.com/2026/08/20/moteus-n1-gate-drive-strength-fix/), through a page tool | "It published the cause and says it emailed n1 buyers of the past year about refunds or replacements for boards with that damage. The damage was mostly at 36 V or more with poor motor-wire solder. Firmware 1.1 or newer fixes the setting." | WRONG NOW |
| 5, 53, 168 | "We do not know how many chips or finished boards mjbots holds." and no 2026 reading for the c1 or x1 | Undated shop copies now give counts, but they conflict | `cost/prices.md` findings 2 and 3; `blind/drive-price.md`. Not opened again. The processor still showed 0 in stock and 52 weeks at DigiKey UK on 2026-12-23 | "We do not know its chip stock. Undated copies of its shop listed 220 or 486 x1, 137 n1 and 2,530 c1, but the same pages also said 'Sold out'. Look at the live page before ordering." | STRONGER |
| 3, 115 | "Against the project's card as costed it stays cheaper at any volume." and "so it never pays on price" | That card protects every motor. The bought drive in the sum does not | Checked: ARCHITECTURE line 9, its robot table and its repayment table. With protection on every motor, custom costs $22,758 and moteus $23,320 | Line 3: "Against the project's card as costed it stays cheaper at any volume, unless every motor needs its own protection." Line 115: "…so it never pays on price against moteus with less protection. If both protect every motor, custom is about $560 cheaper for one robot, and needs roughly 460 robots to repay its extra engineering ([architecture study](../../ARCHITECTURE.md))." | WEAKER |

## FALSESTOP.md

| Line | Sentence now | What is wrong | Evidence | Replacement | Class |
|---|---|---|---|---|---|
| 9 | "Know the motor's angle to about 0.25° at the shaft" | The angle part of the formula was never tested against the real check | `tests/guards.md`, hole 1. Checked: `falsestop/rates.py`, `share()`: the angle term looks right by hand. An error of half would make the need about 0.13° | Add: "This number comes from our formula. No test has compared its angle part with the real check." | WEAKER |
| 77 | "A common magnetic sensor, the AS5047P, may be 0.8° crooked … We found no figure for what is left after it." | The x1 carries another chip, and its maker prints figures | `failures/part-02.md`. Checked: x1 `aux1.kicad_sch` (MA600), n1 r1.3 schematic (AS5047P), MPS MA600 Rev. 1.0 p. 7 | "The n1's sensor, the AS5047P, may be 0.8° crooked at best magnet placement and 25 °C (data sheet p. 9). The x1's MA600 is rated 0.6° at most, and 0.1° at most after calibration with its own 32-point table, both at 25 °C (Rev. 1.0 p. 7). Warming can add up to 0.0045° per °C, or about 0.2° over 50 °C. moteus stores its own table (`motor.offset`, `fw/motor_position.h:544`). What is left on a real motor is unknown. **Measure that first, cold and warm.**" | STRONGER |
| 120, 155 | "Our check needs 10 bad readings in a row" | Necessary, not sufficient. It was tried with the older motor and an error of 0.5 rad. Its allowance grows with each refused reading | `code-studies/guardpack-REVIEW.md`, bug 1. Checked: `onebad.c` line 18; `guard/drivecheck.c`, `dc_judge`; `guardpack/sim.py` line 59. By hand with the heavy joint's 450 rad/s: 10 × 450 × 50 µs + 0.02 = 0.245 rad | Add: "On the heavy joint, ten bad readings trip it only if they are wrong by more than about 0.25 rad at the motor shaft. Smaller errors are left to other checks." | NEEDS RERUN |
| 122 | "0 removals and 3 pauses in 400 arms, 800 h" | Counted with a card that waits 3 ms. The present stop board closes the brake after 0.23 ms without pulses | `blind/false-stops-COMPARE.md`, section 4; `stopboards/SECOND.md` change 3 proposes 0.44 to 0.55 ms. Checked: `boardfirmware/fw/stopboard.c` line 17, `lapse_us = 230` | Add: "This card waits 3 ms. The present [stop board](STOPBOARD.md) acts after 0.23 ms without pulses, with about 0.5 ms proposed, so its pauses are not counted." | NEEDS RERUN |
| 25 | "The mark: 0.632 false stops per branch in 500 hours" | It counts only stops that remove torque, and equals 3.8 per robot | `blind/false-stops-COMPARE.md`. By hand: 0.632 × 6 branches | "**The mark:** 0.632 false stops per branch in 500 hours, from the [fault tree](../../topics/FAULTTREE.md). It is where dropped loads cancel the harm a watcher prevents, and equals 3.8 per 24-joint robot. It is not a comfort target." | WEAKER |
| 142 | "Its sensor chip drifts at most 0.25 µV/°C (INA240, p. 5)." | True for the chip. The planned channel adds a voltage divider that drifts more | `evboard/sensing.md`, divider arithmetic. Checked: INA240 p. 5. By hand with 0.5 mΩ: moteus 20 mA/°C typical, INA240 alone 0.5 at most, divider up to 1.7 | Add: "The planned divider behind the sensor can add up to 1.7 mA/°C. In that worst case the whole channel is about 9 times better than moteus's typical value, not 40." | WEAKER |

"No trip in 400,000 draws, even at 3 A" (line 116) survives the last row: 50 °C × 2.2 mA/°C is only 0.11 A per sensor, or 0.33 A for three.

## Runs these corrections ask for

| Question | Expected by hand | Would change our minds | Load, priority |
|---|---|---|---|
| Diode heat and supply peak at 704 W | From 85 °C: about 172 °C with eight, 147 °C with sixteen | Sixteen above 150 °C | light, 1 |
| Formula against the real check with 0.15 rad of angle error | 300 ÷ 968.5 = 31% of the limit at the elbow, 2,000 electrical rad/s | More than 3 points apart: recount the 0.25° rule | light, 1 |
| Branch short with sense-resistor inductance, today's driver against another chip | Today's breaks 60 V/µs. 0.8 to 1.1 V between sense pins with 0.1 µH of wire | Today's driver inside all its limits | light, 2 |
| False stops with a health timer of 0.23 and 0.5 ms | Up to 2,000 a branch in 500 h if every guessed burst blocks pulses | Under 0.6 | light, 2 |
| Shorted windings with the M8325s at 12 rad/s | About 200 A | Under 120 A | light, 3 |

## Checked claims that still stand

**SHORT**
- Lines 3, 21, 22: c1 pin limits. The −5 V holds because the supply is below 60 V (TI SLVSDJ3D pp. 12–13, note 2).
- Line 91: the x1 chip allows −10 V for 200 ns (SLVSDY6A p. 10).
- Line 119: the switch opens at most 1.6 µs after its trip, and is unproven.
- Lines 121, 125: JJN is rated 160 V and 20 kA DC. Rejecting MIDI 498 and Bel 0ACH holds.
- Lines 129–137: the 60 V/µs limit is real, and every simulated row breaks it. TI added it in April 2026.
- Line 149: leave the transistor trip as delivered until measured.
- Lines 150, 171: the c1 transistor's pulsed rating is still unread. Toshiba refused the download, its product page lists only 34 A DC, and a distributor's copy failed.
- Line 151: the main fuse is still open. The library adds its place: at the pack, before the contactor.

**REGEN**
- Line 7: the maker's 8-cell and 75–80% advice (`electrical-setup.md:106-108`).
- Line 24: a cheap lab supply is the most dangerous choice (line 110 there).
- Line 49: braking continues for 192 control periods. The code has 256 and 64 cycles, and 192 ÷ 15 kHz = 12.8 ms.
- Line 61: 64 cooldown cycles, and at least 5 V above the supply.
- Line 70: 47.8 V for the 9-cell robot. Eight cells would need their own list.
- Line 109: the r5's 34 V limit.
- Line 120: the ODrive clamp needs its input, and no reaction time is published.
- Line 155: the clamp was listed as sold out.

**SUPPLY**
- Line 71: 52 weeks and no stock. The library's price page read the same on 2026-12-23.
- Line 23: ODrive's public firmware covers v3 only.
- Line 83: first commit 25 November 2026.
- Line 113: $369 and $427 agree with ARCHITECTURE.
- Line 131: spares remain the cure for a chip shortage.
- Line 139: the r5 has a 34 V limit and is no drop-in for the r4.

**FALSESTOP**
- Lines 13, 120: one reading about 0.82 rad wrong stops a heavy moteus joint; 0.35 rad at the elbow.
- Lines 15, 205: nobody has published a rate of bad angle readings. A separate blind search found no false-stop rate for robot joints either.
- Line 141: 6 A and a warm zero.
- Line 151: one bad reading in a billion gives about 36 stops per joint in 500 h.
- Line 187: first whole-robot hours on a tether.

## What this page does not cover

- We did not re-run or re-derive any simulation table.
- Not checked again: SUPPLY's maker sizes, price history, tariffs, sanctions and cost model; FALSESTOP's calibration and robot-heat sources; REGEN's VESC and ODrive rows.
- The Vishay 87606 values in the REGEN 35 row come from the library page and the first reader. The second reader opened only an older SMBJ sheet, whose SMBJ51A figures are close (62.7 V and 82.4 V).
- The first reader found that all local links and heading anchors on the four pages resolve. Web links were not tested.

## Changed by the second reader

- **SHORT 138 was wrong the other way.** The first replacement said 1 µs filters on every pin stay under the limit. Two of three reviews had already dropped that repair, and a hand sum shows why.
- **REGEN 9 relied on an overruled verdict.** It cited the first battery judge, who chose nine cells. The final vote is two to one for eight at 15:1. REGEN 5 is new for the same reason.
- **SHORT 113, 121:** moved from WRONG NOW to NEEDS RERUN, because 77 A is right for 14:1. Added the eight-cell figure.
- **SHORT 114:** moved to WEAKER. Normal draw hardly changes; only the limit case does. The sum is 39 A, not 38.
- **SHORT 120:** added the 3 nH of the resistor size on our parts list.
- **SHORT 109, 124:** added the 2,850 A of an eight-string pack, which leaves the contactor only 5% of room.
- **SHORT 122:** "stops protecting the wire" was too strong. Only our sum ends there.
- **SHORT 93, 172 and SUPPLY 5, 53, 168:** new rows.
- **REGEN 96–103:** hand figures added.
- **SUPPLY 38:** moved to WRONG NOW, since the post contains no invitation. **SUPPLY 3, 115:** added the 460 robots, so that $560 does not sound like a reason to build.
- **FALSESTOP 77:** added drift with warmth, which is nearly as large as the 0.25° we can afford. **FALSESTOP 142:** "10 times" is now 9, as a worst case. **FALSESTOP 120:** its second line is 155, not 147.
