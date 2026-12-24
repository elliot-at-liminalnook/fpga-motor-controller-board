# Corrections for PROTECTION, ARCHITECTURE, FAULTTREE, NEEDS and RECOVER

**The main advice of all five pages stands: a bought drive, something separate that watches it, a stop lead and a brake.** Four corrections matter most:

1. **The heavy-joint distances use a load that is too easy to stop.** With a real weight at the hand, a joint caught while lowering goes about 1.5 to 2 times as far, by hand. From rest it goes less far. All those tables need a rerun.
2. **RECOVER's gentle stop after a lost bus does not work with today's stop board.** The board closes the brake and resets the drive about 3 ms after the drive's time-out.
3. **ARCHITECTURE's landing figure for the 4 N·m brake is too kind.** The page already says not to count on that brake after a hard landing. With the brake time we now expect, it caught 1 of 9 or none at 14:1 even at 1.2 m/s.
4. **The moteus time-out works only in position mode and "stay within bounds".** In current mode the drive does not notice a dead robot computer.

*Written 2026-12-23, corrected by a second reader the same day: 8 rows wrong now, 13 that need a rerun, 25 weaker, 8 stronger, 1 stale. Reading and hand sums only. Nothing was run, built or measured. Every number about our joints is our simulation or an estimate. The five pages were not edited.*

**Classes.** WRONG NOW: the sentence is false or contradicts a source. NEEDS RERUN: only a new run can give the number. WEAKER: true, but with a limit that the page leaves out. STRONGER: the evidence now says more. STALE LINK: it points to work that has since changed.

**Paths.** Library files are relative to `library/`. Code is relative to `independent/commercial/`. "Opened" names what I read myself. "Library only" means I did not reach the first source.

**Words.** *Inertia* (kg·m²): how hard a body is to speed up or stop. *Health wire*: a wire the drive flips at every good control step; quiet means trouble. *Rerun*: the simulation must be repeated.

## The cause behind many rows: the load

The heavy example joint has 17.28 N·m of load but only 0.2 kg·m² of inertia (opened: `studies/faults/joints.py` line 19; `architecture/supervisor.py` line 42; `studies/faulttree/bridge.py` line 14; `studies/needs/physics.py` line 12). That is a weight about 0.10 m from the joint. A weight 0.4 m out has about 0.70 (`followup/true-arm.md`, upheld in its review).

By hand, with 0.70 + 0.02 (rotor) = 0.72 kg·m², 8:1 gears, 0.41 N·m of friction and 6.25 rad/s downward at the start:

- Falling: (17.28 − 0.41) ÷ 0.72 = 23.4 rad/s², not 76.
- **A real arm's load is largest when it is level and shrinks above and below.** The first version of this page kept the full 17.28 N·m all the way. That gave 52° for the first row below and 86° for the last, which is too far.
- So we balance energy. Motion energy ½ × 0.72 × 6.25² = 14.06 J, plus the work of the load, equals friction × travel plus brake torque × travel after the grip. The load's work is 17.28 × sin(travel) if the arm starts level, and 2 × 17.28 × sin(travel ÷ 2) at worst, when it passes level halfway.
- Check, first row, arm starts level, 0.83 rad: 14.06 + 12.75 = 26.8 J against 0.34 + 37.8 × (0.83 − 0.13) = 26.8 J.

| Brake at the joint, grips after | Light load, as on the page | Real arm: starts level / worst start |
|---|---:|---:|
| 37.8 N·m, 20 ms | 26° | **48° / 51°** |
| 37.8 N·m, at once | 12° | 37° / 38° |
| 37.8 N·m, 24 ms | 30° | 50° / 53° |
| 37.8 N·m, 32 ms | 36° | 54° / 58° |
| 28.8 N·m, 20 ms | 40° | **66° / 77°** |

Type: estimate. Confidence: medium. The twist of the gear is left out. The arm example (3.2 N·m, 0.05 kg·m²) has the same fault: 3.2 ÷ 9.81 × 0.4 = 0.13 kg·m² for a weight at the hand.

## PROTECTION.md

| Line | Sentence now | What is wrong | Evidence | Exact replacement | Class |
|---|---|---|---|---|---|
| 5 | "After a slipped encoder it turned 25° ... The worst fault turned it 57°." | Light load, see above | `followup/true-arm.md`. Opened: `joints.py` 19 | Add: "The simulated load has 0.20 kg·m². A real weight 0.4 m out has about 0.70. By hand the travel of a clean cut while lowering then grows to 1.5 to 2 times, and the drop from rest shrinks. These runs must be repeated." | NEEDS RERUN |
| 7 | "a brake that grips after 20 ms takes 26° ... at once would take 12° ... 24 to 32 ms, which gives 30 to 36°" | The sums repeat exactly, but for the light load | Sum above | "By hand, for the light load simulated here, a perfect cut takes 26° with a 20 ms brake, 12° with one that grips at once and 30 to 36° with the 24 to 32 ms we expect. With a real weight at the hand it is about 50°, 37° and 50 to 58°." | NEEDS RERUN |
| 7 | "needs 24 to 32 ms" | An expected range, not a limit. Two 4 N·m brakes of one maker differ by 20 ms | `blind/brake-time-COMPARE.md`; `brakes/SECOND.md` 3. Library only | "is expected to need 24 to 32 ms. That is not a limit, so also test 45 ms." | WEAKER |
| 9 | "the same perfect cut takes 40°" | Same load | Table above, last row | "the same perfect cut takes 40° with the light load, and about 65 to 77° with a real weight at the hand, by hand." | NEEDS RERUN |
| 13 | "below about 0.2 false stops per supply branch in 500 hours, or 0.6 with a reset lead" | Rests on our guess that 1 brake in 100 fails. No published figure confirms it | `standards/numbers.md` 11. Opened: `studies/faulttree/params.py` 59, `tree.py` 109 | Add: "Both marks assume that 1 brake in 100 fails when needed. With 1 in 1,000 they are about ten times higher, with 1 in 10 about ten times lower." | WEAKER |
| 29 to 49, 55 to 63, 82 to 87, 111 to 118, 126 to 130, 138 to 140 | All tables of travel or allowed time, loaded joints | Light loads. The finger is not affected | As line 5 | Add under the first table: "The arm and heavy columns on this page wait for a rerun with a real arm." | NEEDS RERUN |
| 65 | "Gear friction is 0.41 N·m against 17.28 N·m of load, so the heavy joint falls at 76 rad/s²." | **The friction is right.** With the motor off, the gear passes only the small torque that spins the rotor, so the part of friction that grows with load almost vanishes. The first version of this page asked for 2.1 N·m, which holds only while the motor carries the load. Only the light load is a problem | Opened: `studies/faults/limits.py` 22 to 25, `free_fall`. By hand: 16.87 ÷ (0.2 + 0.022) = 76. `gears/friction.md` missed this | Keep. Add: "That is for the light load simulated here. With a real weight at the hand it is about 23 rad/s², by hand." | NEEDS RERUN |
| 76 | "wait until the brake grips ... Our stop board does not wait here yet: it resets a silent drive after about 4 ms." | True. RECOVER's path also needs the wait | Opened: `studies/boardfirmware/fw/decide.h` 12 and 71 | Keep. Add: "The two rules are not reconciled. Waiting is right for a frozen drive and wrong for a wild one." | WEAKER |
| 85, 86, 89, 213 | "222 V", "168 V", "137 V" | The model has only the board's own capacitors and no surge diode. n1 and x1 carry an SMBJ51D | `field/revisions.md` 11 and `field/REVIEW.md`: the diode starts at 57.6 to 61.8 V and allows 81.2 V at 7.4 A. Opened: x1 and n1 board files; `studies/resetstop/motor.py` 16 | Add under the table: "These are model values without the drive's own surge diode and without extra capacitors beside it. The real peak should be lower, but the diode does not keep it under the drive's 54 V. The rule stands: reset first." | WEAKER |
| 105, 229 | "In the moteus source we found no such value ... The firmware needs a small addition." and "does not exist in moteus yet" | Still true of the maker's program. Our own patch now has it, tested in the emulator | [IMAGE](../../topics/IMAGE.md) 133, opened | "The maker's program has no such value. Our step counter adds it for 7 more bytes a reply. It noticed stopped control steps within 1.96 ms in the emulator, on 20 of 20 tries per board. It has not run on hardware." In 229: "The control count exists only in our patch." | STALE LINK |
| 143 | "A trip that measures current directly would be tighter. That is the only case here for hardware inside the drive." | A firmware check does this. In the emulator it had the gates off 0.11 to 0.15 ms after a full-voltage fault on c1 and 0.21 to 0.31 ms on n1. It needs the processor, and it can stop small motors in harsh healthy work | [CURRENTCHECK](../../topics/CURRENTCHECK.md) 45 to 49 and 11, opened | "A trip that measures current directly is tighter. Our [current check](../../topics/CURRENTCHECK.md) does it in firmware: 0.11 to 0.31 ms on c1 and n1 in the emulator, at full wrong voltage from 24 V. It has not run on hardware. It misses weak wrong voltages, needs a working processor, and can stop small motors in hard work. A hardware trip remains the case for a processor that fails." | WRONG NOW |
| 156 | `servo.default_timeout_s`: "Notices a silent host" | Acts only in position mode and "stay within bounds". In current mode the last current goes on | `patches/SECOND.md` 6. Opened: `vendor/moteus/fw/bldc_servo_control.h` 1805 to 1809 | "Notices a silent host, **only in position mode and 'stay within bounds'**. Never use current, voltage, PWM or zero-velocity mode on a joint: they have no time-out." | WEAKER |
| 157 | `servo.timeout_mode` 10: "Then stops and holds position" | It goes on from the last *ordered* place, not from where the joint is, and drops the extra torque that carried the load | `pages/ROBOTSTOP.md`, STEPPING rows. Opened: `bldc_servo_control.h` 1583 to 1606, `bldc_servo_position.h` 680 to 690 | "Then slows down and pulls to the last ordered path, without the extra torque that was carrying the load" | WEAKER |
| 198 | "That needs end stops, a counterweight or a brake after the gears." | A counterweight held 287 of 300 slipping gears but only 28 of 300 broken couplings, and those 28 were still in the air when the run ended | `brakes/SECOND.md` (3 of 3); `pages/HOLDARM.md` 146. Library only | "For a broken coupling only a brake after the gears holds the arm. End stops limit the fall. A counterweight helps when a gear slips, but does not hold an arm that has come loose." | WRONG NOW |
| 203, 212 | "apart from the finger and arm current trip above"; "It does not on the finger and arm" | The case is smaller, not gone. Line 143 still leaves a hardware trip for a processor that fails, and small motors near top speed have no limit free of false stops | As line 143 | 203: "**Not by these faults, with one open point.** For the finger and arm, try the firmware current check first. It needs a working processor and can stop small motors near top speed." 212: add "Our firmware current check now covers strong wrong voltages there too, in the emulator." | WEAKER |

## ARCHITECTURE.md

| Line | Sentence now | What is wrong | Evidence | Exact replacement | Class |
|---|---|---|---|---|---|
| 44 | "$197, x1 with fan" | That is the price from ten x1 upward: 165 + 32. One robot has eight heavy joints: 175 + 32 = $207 | `cost/prices.md`; `blind/drive-price-COMPARE.md`. Shop prices from a search index, not a live page. Library only | "$197, x1 with fan, from ten boards. $207 for fewer" | WEAKER |
| 48 | "Its 44 V is an absolute maximum. That is only 1.8 V above our simulated clamp peak" | The r4.11 also has no surge diode on its supply, unlike n1, x1 and c1 | `field/revisions.md` 11, upheld in review. Opened: searched `vendor/moteus/hw`; none in the r4 folder | Add: "The r4.11 also has no surge diode of its own on the supply. The n1, x1 and c1 have one." | STRONGER |
| 85 | "With the motors Package chose, two heavy joints can peak at 77 A" | Right for 14:1. We start at 15:1 | `switch/SECOND.md` change 5 (3 of 3); `pages/SHORT.md` 113 | "With the motors [Package](../../topics/PACKAGE.md) chose and the 15:1 gear we start with, two heavy joints can peak at about 82 A on an empty battery, by hand (77 A at 14:1), above this card's 60 A target." | NEEDS RERUN |
| 93 | "The maker's 20 ms needs up to 1,200 V on the coil" | 1,200 V is mayr's upper limit, not a need. By hand 200 V comes within 2 ms | `brakes/SECOND.md`. Opened: mayr B.8981.EN (2023-11), "smaller than 1200 volts" | "The maker's 20 ms is for a circuit that lets the coil voltage rise, to less than 1,200 V" | WRONG NOW |
| 98 to 113 | Both travel tables | Light load, 0.2 kg·m² | Energy sum as above, without friction, as this page does. Torque lost at 6.25 rad/s, arm starts level / worst start: 24 ms 69 / 82°, 32 ms 73 / 88° | Add below the second table: "Both tables use a load of 0.2 kg·m². With a real weight 0.4 m out, 'torque simply lost' while lowering becomes about 70 to 90° by hand with this 28.8 N·m brake, not 45 to 54°. From rest it becomes shorter. The order of the stops does not change." | NEEDS RERUN |
| 119 | "it caught the leg in 9 of 9 cases at 1.28 m/s and in only 1 of 9 at 1.4 m/s" | The page's warning is right, but its 9 of 9 used the maker's 20 ms. With 24 ms the same brake at 14:1 caught 1 of 9 at only 1.2 m/s, with 28 and 32 ms none. At 15:1: 5, 0, 0. A 9 N·m brake caught 8 or 9 of 9 there | Opened: [REVENEW](../../topics/REVENEW.md) 77 to 84 | "**But do not count on it after a landing:** in our [landing test](../../topics/REVENEW.md) it caught 9 of 9 at 1.28 m/s only with a 20 ms brake. With the 24 to 32 ms we expect it caught 0 or 1 of 9 at 1.2 m/s, and at 15:1 at most 5. A 9 N·m brake caught at least 8 of 9 there." | WEAKER |
| 119 | "Protection assumes 37.8 N·m and gets 26° where we get 40°" | Same load on both sides | Rows above | Add: "Both figures are for the light load. With a real weight at the hand they become about 50° and 65 to 77°, by hand." | NEEDS RERUN |
| 124 | "**Keep the cut anyway.** Reset cannot stop a drive with a shorted transistor" | The cut does not end that drag either: 24 N·m before, 26 after. It ends the feed from the battery | `switch/SECOND.md` 8. Opened: FAULTTREE 78 | "**Keep the cut anyway.** Reset cannot stop a drive with a failed gate driver, or one that shorts the battery. A single shorted transistor goes on dragging the motor after a cut." | WRONG NOW |
| 127 | "the maker's drawings for r4 and n1 call it ground, while the design files call it reset" | True, but the maker's 2024 pin list also says reset | `field/revisions.md`. Library only | Add: "The maker's 2024 pin list also says reset. Still check it with a meter." | STRONGER |
| 129, 145 | "A contactor needs about 10 ms"; "The cut takes about 10 ms" | Plan with the maximum: 12 ms for the GV24, 20 ms for an Omron G9EN-1 | `switch/mechanical.md` F3; [STOPBOARD](../../topics/STOPBOARD.md) 299, opened | "A contactor needs up to 12 ms (Sensata GV24) or 20 ms (Omron G9EN-1)." | WEAKER |
| 139 | "A filter protects only the supply pin" | True of the filter we simulated. TI also shows capacitors on the current-sense pins, against noise and false trips. Nobody has simulated them for this fault, and the reviews dropped filters as a cure | `stopboards/SECOND.md` 4; `pages/SHORT.md` 138. Opened: TI SLUSEE5E pp. 37 to 39 | "The filter we simulated protects only the supply pin. TI also shows capacitors on the current-sense pins against noise (SLUSEE5E pp. 37–39). That is not a cure for this." | WEAKER |
| 155 | "Open the main contactor. Fuse and thermal cut-out on the resistor" | The contactor is the right answer. The cut-out is about four times too slow, and a fuse is unproven. The first version of this page said to open the branch switch first, but in this row that switch is the part that is stuck | `battery/SECOND.md` 7; `battery/clamp.md` 7 and its row on line 155. Opened: STOPBOARD 289, a resistor that stays on is noticed after 20 ms | "Notice it within 20 ms, switch the drain resistor off and open the main contactor. A thermal cut-out on the resistor is too slow to count, and a fuse there is unproven." | WRONG NOW |
| 161 | "The reset lead pays off only below about 0.6 false stops per branch in 500 hours" | See PROTECTION 13 | As there | Add: "if 1 brake in 100 fails when needed" | WEAKER |
| 212 | "update it to firmware 1.1 or newer" | The maker marks 1.1.0 and 1.1.1 as erroneous. The n1 gate fix is listed under 1.1.2 | `field/SECOND.md` 1 and 3 (3 of 3). Opened: `vendor/moteus/CHANGELOG.md`, firmware section | "**load firmware 1.2.1 or newer, never anything older than 1.1.2.** Joints with our stop and health wires need our patched build. Ask for board n1 r1.3, and shade it from light without blocking its fan." | WRONG NOW |
| 215 | "Certified torque-off drive **and** a brake" | One ordinary brake is not enough where people cannot be kept from under the arm in automatic running | `standards/SECOND.md` (3 of 3, as wording). Opened: DGUV FBHM-005, 3.1, asks for redundant holding devices. The same review: one tested brake can do for short set-up stays | "Certified torque-off drive **and** a tested brake. Where people cannot be kept from under the arm in automatic running, two independent ways to hold the load" | WEAKER |

## topics/FAULTTREE.md

| Line | Sentence now | What is wrong | Evidence | Exact replacement | Class |
|---|---|---|---|---|---|
| 5, 7, 59 | "below about 0.6 false stops per branch ... and the card below 0.2" | Only for a brake that fails 1 time in 100, our guess | `standards/numbers.md` 11. Opened: `params.py` 59, `tree.py` 109. By hand: 0.040 ÷ (6 × 0.01) = 0.67 | Add at line 5: "These marks assume that 1 brake in 100 fails when needed, which is our guess. They move in step with it: about ten times higher at 1 in 1,000, ten times lower at 1 in 10. They count harm only, not lost work." | WEAKER |
| 48 | "moteus checks those limits only when it controls position." | The same is true of its command time-out | Opened: `bldc_servo_control.h` 1805 to 1809 | Add: "The same goes for its command time-out. In current mode the drive does not notice a dead robot computer." | STRONGER |
| 74 to 82, 91 to 101 | Travel tables; "From 4 rad/s downward, the reset lead takes 39° and the card 50°." | Load of 0.2 kg·m² | Opened: `studies/faulttree/bridge.py` 14 | Add under the table: "All distances use a load of 0.2 kg·m². With a real weight at the hand they will be longer for a joint already moving and shorter from rest. To be rerun." | NEEDS RERUN |
| 84 | "**No stop path removes the drag of a shorted transistor.** The robot must tolerate it." | True of the paths on this page. Switches in the motor wires would remove it. We advise against them | `switch/REPORT.md`, contradictions; `switch/mechanical.md` F10 | "**None of the stop paths here removes the drag of a shorted transistor.** Switches in the motor wires could, but we advise against them. The robot must tolerate it." | WEAKER |
| 89 | "needs 24 to 32 ms. The first column then becomes 13–17° ..." | The range is expected, not guaranteed | As PROTECTION 7 | Add: "A slower brake is possible, so 45 ms should be tried too." | WEAKER |
| 139 | "Injury. A drop and a runaway count the same" | More can be said: even the best row is far too long for a finger in a closing gap | `standards/numbers.md` 9. By hand: 2.6° × 0.4 m = 18 mm, against about 10 mm of gap for a 15 mm finger | Add: "No stop path in the table protects a finger already in a closing gap. After full wrong torque the best row is 18 mm at the hand, and injury can start after about 10 mm (tests on donated hands). Only distance, gap design, low force or low speed does that." | STRONGER |

## topics/NEEDS.md

| Line | Sentence now | What is wrong | Evidence | Exact replacement | Class |
|---|---|---|---|---|---|
| 5, 146, 151, 172 | "With a 17.3 N·m load pushing the same way it is 9.8 ms"; "At 15:1 ... about 9.8 and 8.7 ms"; R01 "at any speed up to its rated one" | These use 0.2 kg·m². With a real weight at the hand about 14 ms at 15:1, by hand. **"At any speed" is right and stays:** the start speed adds the same travel to the faulty and the healthy joint, so the extra 5 mm takes equally long. It counts only until the torque ends. The way to the brake's grip does grow with speed, and R02 allows 90 mm for that | `followup/true-arm.md`, corrected in its review: 8.7 × √(0.83 ÷ 0.308) = 14. Opened: `physics.py` 12 and 257 to 261; `acceptance.py` 111 | Line 5: add "Both use a load of 0.2 kg·m². With a real weight 0.4 m out the loaded limit at 15:1 is about 14 ms, by hand. Keep 8.7 ms as the design figure until this is rerun." R01: keep "at any speed", and add "counted until the torque ends, see R02 for the way to standstill" | NEEDS RERUN |
| 7 | "It passes at 14:1 to 15:1 on a bad day, or 11.5:1 to 16:1 if the motor carries only the load at rest." | The motor's own drag is missing from that check. By hand 15:1 misses by 0 to 7%, depending on the drag, which nobody has measured on this motor. Below 14:1 the bad day also needs more than our 60 A setting | `pages/PACKAGE.md` causes A and B; `code-studies/legratio.md` 1, upheld | "Package's check passed 14:1 to 15:1 on a bad day, but left out the motor's own drag. By hand no ratio has margin to rely on there. Start at 15:1 and measure." | NEEDS RERUN |
| 23 | "Package now sets 20 kHz, which meets 17.3, so A09 is not a miss with those settings." | True without our extra firmware. With rules 74 and 75 a step takes about 4,560 cycles and the deadline is 4,250, so the voltage is probably 25 µs late | `patches/SECOND.md` 8; `patches/REPORT.md` 4. Library only | Add: "That holds without our weak-voltage rules. With them the new voltage probably comes 25 µs late at 20 kHz." | WEAKER |
| 33 | "The maker's loss data suggests up to 875 ns on x1" | That comes from a figure the maker raised on purpose, to stay safe on heat. His own fit gives 0.33 µV·s ÷ 0.8 V = 412 ns | `guesses/electrical.md` 6. Opened: `vendor/moteus/fw/moteus_hw.cc` 600 to 602 | "50 ns. The maker's own loss fit points to about 412 ns on x1; his 875 ns is raised as a margin for heat. Nobody has published a measurement" | STRONGER, for the bought drive |
| 55 | "A held 17.3 N·m load still drops about 32 mm (4.6°) before a brake that closes in 28 ms stops it, or about 42 mm if the brake takes 32 ms." | Right for its own 30 N·m brake and light load. The brake we chose gives about 60 N·m at 15:1 | `brakes/SECOND.md` (3 of 3); `followup/true-arm.md`. Opened: `physics.py` 306 to 309. By hand the drop goes with 1 ÷ inertia: 32 × 0.2 ÷ 0.70 = 9, 42 × 0.2 ÷ 0.70 = 12 | Add: "Both use a 30 N·m brake and a load of 0.2 kg·m². At 15:1 with 60 N·m it is about 16 mm at 32 ms. With the 30 N·m brake and a real weight at the hand (0.70 kg·m²) it is about 9 and 12 mm. All by hand, without the arm's swing on its gear." | WEAKER |
| 80 | "moteus does switch its driver off after a crash its processor detects" | Only from release 0.1-20260505. Older code switched the wrong pins on n1, c1, x1 and r5 | `field/issues.md` 3. Opened: `moteus_hw.cc` 740 to 762 in our copy. Release note not opened | Add: "Boards other than r4 need firmware 0.1-20260505 or newer for this." | WEAKER |
| 138 | "The separate watchdog patch is not in that build. A later combined image holds both, and works on all three." | It works in the emulator. After a reset through the pin, the drive obeys orders that are still streaming | `patches/SECOND.md` 1; `followup/lock-after-reset.md`. Library only | Add: "It works in the emulator only. After a reset by the stop board the drive still obeys streaming orders, so the lock must be repaired first." | WEAKER |
| 146 | R01: "Torque stays off until a person restarts it" | Not met by today's patches, see line 138 | As line 138 | Add: "Our present moteus patch does not meet this after a pin reset." | WEAKER |
| 150 | R05: "Never use a mode with no timeout" | It does not name them, and stock moteus has several | Opened: `bldc_servo_control.h` 1805 to 1809 | "Never use a mode with no timeout. On moteus that rules out current, zero-velocity, PWM and voltage mode, and a position order that switches its timeout off" | STRONGER |

## topics/RECOVER.md

No library study has reviewed RECOVER's own code. I read only the lines named here.

| Line | Sentence now | What is wrong | Evidence | Exact replacement | Class |
|---|---|---|---|---|---|
| 38, 238 to 243 | "both legs take one agreed stopping path ... The brakes close when all is still, after 0.25 s." | **Today's stop board does not allow this.** When the drive's time-out acts, it leaves the healthy modes and its health wire goes quiet. The board then closes the brake after 0.23 ms, and resets the drive after 3 ms unless it answers "running" in mode 10. A drive in time-out counts as stopped | Same chain as `followup/permission-time-REVIEW.md`. Opened: `first.patch` 569 to 573; `fw/decide.h` 12 and 71; `fw/stopboard.c` 17 and 203 | Add after line 243: "**This path does not work with our present stop board.** The board closes the brake and resets the drive about 3 ms after the drive's time-out starts. The board, the health wire or the path must change, and the whole must be run again before anyone uses it." | WRONG NOW |
| 212, 249 to 251, 351 to 364 | Lost leg bus, stayed up | (a) The stop board above is not in these runs. (b) When the host halts a plan in mid motion it shrinks the speed but keeps the extra torque planned for full speed. This touches the rows without the agreed path ("present rules", "twist added", "without the path"). On the agreed path keeping the torque is the design | `code-studies/robotpack-REVIEW.md`. Opened: `studies/recover/plant.cpp`, `tick()`: `o[1] * rate`, but `o[2]` as it stands; with `ride` set, `o[2] = p.f[j]` on purpose | Add under both tables: "Our stop board's own rules are not in these runs. In the rows without the agreed path, the halted host also goes on sending the torque meant for full speed, so the comparison may flatter the path. To be repaired and rerun." | NEEDS RERUN |
| 238, 241 | "The last extra torque stays on." "**One firmware line:** keep the last extra torque after a time-out." | The kept torque is right only while the load stays the same. If the other foot lands and takes the weight, the joint is pushed the other way: 24.4 N·m ÷ 400 N·m/rad = 3.5° | `fall/REVIEW.md`, sum C. Library only; sum repeated | Add: "Tried only in crouches with both feet down. If the load changes after the bus is lost, for example when a foot lands, the kept torque pushes the joint the wrong way. Let it fade out, or test this before using it on a robot that steps." | WEAKER |
| 34, 401 | "Hold the eight heavy joints at 800 N·m/rad" | The damping at 15:1 came out slightly high: 7% above equal joint damping, or about 4% above the package's own rule. The effect is probably small | `code-studies/robotpack.md` 2 and its review. Opened: `studies/recover/robot.py`, `at()` and the `kp` line; `runs.py` 6 and 10 | Add at line 401: "Our runs had about 4% more damping than the package's rule gives. Copy the damping from the code to repeat them." | WEAKER |
| 13 | "The sensor and lost-bus rules need changed drive firmware, which only an open drive allows." | They also need a changed stop board | Row 38 | "The sensor and lost-bus rules need changed drive firmware, which only an open drive allows. The lost-bus rule also needs a changed stop board." | WEAKER |
| 266, 267 | "So only later drift counts. **We have not found how far a real x1 drifts.**" | The chip's data sheet gives a typical value: 10 µV/°C. Over the x1's 0.5 mΩ that is 20 mA/°C, so 0.8 A for a board 40 °C warmer. That is above the 0.5 A tested without fault, and near the 1 A where one false correction came | `guesses/electrical.md` 7. Opened: TI DRV8353 sheet, "Drift offset", 10 µV/°C typical. Opened: `vendor/moteus/fw/bldc_servo_structs.h` 513 to 515, 0.5 mΩ | "So only later drift counts. The driver chip drifts 10 µV/°C, typical, with no maximum given. By hand that is about 0.8 A on an x1 that warms by 40 °C while it holds. **That is more than the 0.5 A this check was scored with**, and up to 1 A gave one false correction in 40 runs. Set the zero again when the drive is warm, and measure the real drift, before trusting this check." | STRONGER |
| 399 | "Keep 15:1, the shared brake wire, and brakes of 54 and 14 N·m." | 14 N·m cannot hold our own arm held straight out with 1 kg: that is 19.8 N·m, and the brake holds about 16.6 with friction. It was tested at 12.5 N·m only | `followup/true-arm-REVIEW.md` 3. By hand: (14 + 0.609) ÷ 0.881 = 16.6. Opened: ROBOTPACK 43, 139 | "Keep 15:1 and brakes of 54 N·m at the heavy joints. **A 14 N·m shoulder brake was tried only in the arm poses used here.** Straight out with 1 kg it needs at least 17 N·m." Keep the added sentence about the brake wire | WRONG NOW |
| 409 | "We do not know how real sensor magnets slip." | At least one real slip is now documented, size not certain | `field/REVIEW.md`: do not quote 17.6° as its size. Library only | "At least one real magnet slip has been reported, on a robot arm whose magnet was not glued. How far and how fast magnets slip is still unknown. All sizes and speeds here are our guess." | STRONGER |
| 410 | "Every run here used a 20 ms brake. Our stop board now expects 24 to 32 ms." | True. 32 ms is not a limit | As PROTECTION 7 | Add: "It could be slower still. The scored tables must be run again with 32 ms, and once with 45." | NEEDS RERUN |
| after 418 | The page does not say when a run ends | **Most runs end sooner than the 2 s that the first version of this page gave.** The 2 s is only the default. Fault runs use 1.5 s, random slips 1 s, random healthy motion 0.3 s. A slow fall after that is missed. The rule itself is good: more than 10° of lean at the end counts as a fall | Opened: `studies/recover/runs.py`, `run()` with `after=2.`, and `after=1.5`, `1.` and `.3` in the lists of runs, lines 62 to 83 | Add: "Most fault runs end 1.5 s after the plan, random slips 1 s, random healthy motion 0.3 s. A robot that leans more than 10° then counts as fallen, but a slower fall could be missed." | WEAKER |

## Checked, and still standing

**PROTECTION**
- 7 and 9: the hand sums 26, 12, 30 to 36 and 40° are right for their own load.
- 13: 24 and 4.5 false drops, and the warning about newer motors, agree with WATCHER, GUARD and FALSESTOP.
- 15 and 142: a lowered trip does not close the hazard. 81 to 208 A and 173 of 200 agree with CURRENTCHECK.
- 76: "about 4 ms" agrees with STOPBOARD's 4.0 ms.
- 77 and 89: reset first, cut 3 ms later.
- 97: 1 to 3 ms with the drive's report, 9 to 65 ms without, are quoted the same everywhere.
- 150: the table belongs to 8:1 joints. The 0.02 s in line 156 is therefore not a contradiction.
- 176: 0 of 16 allows 17%: 1 − 0.05^(1/16) = 0.171.
- 189: fit the clamp on the drive side of the switch.

**ARCHITECTURE**
- 97 to 113: the arithmetic repeats, for example 3.6 and 6.3° for lost torque from rest.
- 90: the switch opens 1.6 µs after its trip on a short, and is unproven.
- 119: 4 × 14 × 0.9 = 50.4 N·m.
- 131: 1.0 Ω holds 42.3 V. A leg branch with four heavy joints needs 0.5 Ω or two branches.
- 140: the branch chip must be set to latch. This is right, and STOPBOARD's parts list lacks it.
- 155: 37.8² ÷ 1.0 = 1,429 W.
- The cost totals were not checked against `cost/prices.md`. The drive prices agree, apart from line 44.

**FAULTTREE**
- 11 and 111: no custom motor drive is needed to prevent runaways.
- 40: a branch cut drops more loads than a reset of one joint.
- 78: 24 N·m of drag before the cut, 26 after.
- 102: a supply cut may not work while lowering.

**NEEDS**
- 57: 0.04 ms for the reset wire. The blind repeat of the inner steps agrees within a microsecond.
- 149: 175 µs is half of the 353 µs that the energy sum gives, on purpose (`acceptance.py` 112). "Four times longer" with nine cells is right.
- 173: the c1's limit is 51 V and 12 full cells are 50.4 V.

**RECOVER**
- 236: after a time-out moteus passes zero extra torque (opened, `bldc_servo_control.h` 1583 to 1604).
- 266: 256 readings are averaged at each enable. Opened: `bldc_servo.cc` from 1087, and line 57, `kCalibrateCount = 256`.
- 43: 0.03 and 0.05 s differ from PACKAGE, and the page says so.
- 3 to 9 and 82 to 115: I found no library evidence against these counts, but nobody has reviewed the code behind them.

**Links.** Every linked file exists for all five pages. The section links to PACKAGE, ENGINE, SHORT and PROTECTION's stop sequence have their headings.

## Experiment cards

| | 1. The five stops with a real arm | 2. RECOVER's path with the real stop board |
|---|---|---|
| Question | How far does the heavy joint go with 0.70 kg·m² instead of 0.20? | Does the leg stay up if the board acts by its own rules? |
| Why | Every loaded distance on three pages depends on it | Today the two designs contradict each other |
| Method | Repeat the "everything fitted" table with 0.70, brakes of 20, 32 and 45 ms | Lost leg bus in a fast crouch, 40 fresh robots, with the board's rules in the loop and the halted torque repaired |
| Expected by hand | Slipped encoder, lowering: about 50° instead of 25° | Fewer than 40 of 40, because the lost leg brakes about 30 ms after the time-out while the other goes on |
| Would change our minds | Under 35° | 40 of 40 also with the board |
| Load, priority | light to heavy, 1 | heavy, 1 |

## What this page does not cover

- I did not repeat any simulation or recount stored result rows.
- The hand sums for the real arm leave out the twist of the gear.
- Sentences without a row and not in the list above were read by the first reader, who found nothing on them in the library. The second reader read PROTECTION in full, ARCHITECTURE from line 40, and only parts of the other three.
- The library now leans to eight battery cells instead of nine (`pages/PACKAGE.md`). What that does to the 37.8 V figures on these pages was not worked out.

## Changed by the second reader

- **PROTECTION 65 was a wrong correction.** The page's 0.41 N·m and 76 rad/s² are right for a motor that is off. Moved from WRONG NOW to NEEDS RERUN, for the load only.
- **Travel with a real arm was overstated.** The first sums kept the full load at every angle. With a load that shrinks away from level, 86° becomes 66 to 77°, and 90 to 100° becomes about 70 to 90°.
- **ARCHITECTURE 155:** the first replacement opened the branch switch, which is the stuck part in that row.
- **ARCHITECTURE 119 and top point 3:** the page already warns about landings. Moved to WEAKER, and the 9 N·m brake added.
- **NEEDS 146:** "at any speed" is right and stays. The code gives the reason.
- **NEEDS 55:** 10 and 13 mm became 9 and 12.
- **RECOVER, end of a run:** 1.5, 1 or 0.3 s in most cases, not 2 s.
- **RECOVER 212 and following:** the halted torque touches only the rows without the agreed path. Damping: about 4% against the package's rule, not 7%.
- **ARCHITECTURE 85** moved to NEEDS RERUN, **ARCHITECTURE 139** and **PROTECTION 203, 212** to WEAKER. TI's pages 37 to 39 are now opened.
- **ARCHITECTURE 215:** two ways to hold the load only where people cannot be kept out.
- **PROTECTION 85:** the surge diode does not keep the rail under 54 V.
- **FAULTTREE 5:** removed a design target for false stops, because the row cited no source for it.
- **New rows:** ARCHITECTURE 44 (price), RECOVER 238 and 241 (kept torque).
