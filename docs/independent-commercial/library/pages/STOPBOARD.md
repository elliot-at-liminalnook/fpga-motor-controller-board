# Page corrections: STOPBOARD and BOARDFIRMWARE

**Proposal only: needs the owner's yes. Nothing applied.**

**37 numbered proposals, most important first. The three that matter most: the supply cut after a reset rests on a sign that a resting joint also gives (1), one planted fault never happened (2), and the check for a stuck clamp can stop a clamp that works (3).**

*2026-12-23. Repaired after a [review](STOPBOARD-REVIEW.md). Reading and hand sums only: nothing was run, built or measured. Joint numbers are our simulation or estimates.*

**How to use this**

- **S** is `topics/STOPBOARD.md`, **B** is `topics/BOARDFIRMWARE.md`. Line numbers are from 2026-12-23. Search for the old text instead.
- Replace only the quoted words. "Add after" keeps them and adds the new text behind them.
- Links in the new texts are written for the topic pages, not for this one.
- *Card* means an edit card in [guide/apply](../guide/apply/README.md). Where a card already changes a sentence, this page leaves it alone.
- **Never edit a table that a script writes.** A test compares it with the page letter by letter. In S these are the wire, part, limits and safeguard tables. In B they stand between `<!-- name -->` marks. Corrections to them are notes beside the table here (2, 13, 35).
- Afterwards run `test_stopspec.py`, `test_boardfirmware.py` and `test_documents.py`. That they will pass is a prediction from reading them.

**Words.** *Step*: one pass of the program, 0.5 ms. *Reset lead*: the wire that switches a drive off. *Clamp*: a resistor that burns braking energy. *Code reading*: seen in the source, not run. Code paths start at `independent/commercial/`; `fw/` is `studies/boardfirmware/fw/`.

## Most important

### 1. S:177, the cut after a reset

- Old: `4. **Still moving 9 ms after a reset, or the reset lead did not go low:** cut the branch. Drop the contactor, which opens 12 ms later, only if current still flows *out of the battery* into that branch 1 ms after the cut.`
- New: `4. **After a reset, today's design and program cut the branch** if the joint still moves 9 ms later, if pulses go on, or if the reset lead did not go low. **Proposed, not built:** drop the first reason, because in the program one step of the angle sensor already counts as motion. Still cut on a short, or when the lead or the pulses show that the reset failed. Whether a late cut follows every reset is **not decided**, and no waiting time is set. In our three-joint runs without the early cut the neighbours moved 0.2 to 3.3 mm farther. Drop the contactor, which opens 12 ms later, only if current still flows *out of the battery* into that branch 1 ms after the cut. The program's limit, 0.5 A in one reading, is too fine: the switch chip's own current output can be off by 0.8 A. Set it higher and ask for several readings.`
- Reason: the program calls more than 0.15 rad/s "turning". One step of the 12-bit angle over 5 ms reads 6.283 ÷ 4,096 ÷ 0.005 s = 0.31 rad/s. The 0.8 A is ±200 µV ÷ 0.25 mΩ. The maker states that error for 6 to 30 mV, which is 24 to 120 A here, so near zero nothing is promised.
- Source: `fw/stopboard.c` (`f.turning`, `b.flow`), `fw/decide.h` (`T_MOVE`); [final verdict](../debates/switch-per-FINAL.md); [CONFLICTS](../CONFLICTS.md) 3; TI SLUSEE5E, V(OS_SET); B:130 to 138. Confidence: high for the code, medium for what should replace it.

### 2. B:117, a fault that never happened

- Add directly below the `<!-- end -->` that closes the table (line 119): `**Ignore the row "output stage ignores off".** The fault was planted with strength 0, so it never happened. The row shows seven healthy planned stops. It must be repeated with strength 1.`
- Reason: `joint/cases/faults.py` 46 gives no value, so 0. `joint/cases/more.cpp` 13 reads 0 as "not broken".
- Source: those two lines; [stopboards/SECOND](../stopboards/SECOND.md) 1, 3 votes. Confidence: high.

### 3. S:108, the check for a stuck clamp

- Add after `as branch current that no drive reports.`: ` **Not usable yet:** a clamp doing its job looks the same. By hand, more than about 800 W of braking for 20 ms, with a battery that takes nothing, would reset the joints and cut the branch. Proposed, not tested: count the excess only while the branch is below 39 V, where the clamp must be off.`
- Reason: braking drives report negative power, so the difference grows. 20 A × 40.3 V = 806 W.
- Source: `fw/stopboard.c` (`extra`, `n_extra > 40`); [CONFLICTS](../CONFLICTS.md) 4. Confidence: high for the code; the 39 V cure is untested.

### 4. B:176, "still turns"

- Old: `**A loaded joint nearly always does**, so most resets take the branch down;`
- New: `**One step of the angle sensor already counts as turning**, and the test goes on as long as the branch is on. So probably nearly every reset takes the branch down, loaded or not (code reading and hand sum, not run);`
- Reason and source: as 1.

### 5. B:146, what the proof covers

- Old: `- **Each bad reading leads to its stop**: brake, reset, supply cut or main contactor, within the time we set. A healthy joint keeps running.`
- New: `- **Each bad fact leads to its stop**: brake, reset, supply cut or main contactor, within the time we set. A healthy joint keeps running **as long as the facts are right**. A *fact* is a yes or no that the program works out from readings; that step is not proved. **Two suspected gaps** (code reading, not run): a drive that only reports "I am at a limit" counts as faulty, so a hard-working joint can be stopped. And for up to 45 ms after some stops, a drive that runs away can be missed.`
- Reason: any code but 0 counts as a fault, while the maker's codes 96 to 106 are "not hard faults". After a stop that the watcher did not order, "too fast" and "off its path" are dropped.
- Source: `fw/stopboard.c` (`rep_fault`), `fw/decide.h` (`ours`), `vendor/moteus/fw/error.h` 58 to 71; [desk review](../code-studies/boardfirmware-REVIEW.md) 1, 2 and C. Confidence: high for the code, medium for how often.

### 6. B, a new bullet in "What this does not show"

- Add as a new line before `- **A bus that shuts itself off**`: `- **A pause of a healthy joint probably ends in a reset**, and with the turning test in a branch cut. The drive's own message "stop wire open" counts as fresh bad news, because the program keeps only the first reason of a stop. Code reading, not run.`
- Source: `fw/stopboard.c` (`stop`, `W_DRIVE`), `fw/decide.h` (`ours`); [desk review](../code-studies/boardfirmware-REVIEW.md) A. Confidence: medium, because nobody has run the chain.

### 7. S:3 and S:261, the start test is only designed

- S:3, add after `None of those 6 weakens the stop by itself.`: ` The test at the next start is only designed. The present program does not have it, so today nothing finds those 30.`
- S:261, add after `8 breaks rested on checks we had only listed.`: ` The board's program does not contain this test yet.`
- Source: B:222 says that it is missing; [tests/stopboard-REVIEW](../tests/stopboard-REVIEW.md) D. Confidence: high. Cards 2 and 14 change another sentence of S:261.

### 8. B:222, what the missing test costs

- Old: `- **The test at every start is missing.** STOPBOARD asks for one:`
- New: `- **The test at every start is missing**, so today's program finds neither the 30 breaks that STOPBOARD leaves to it nor the 12 hidden pairs. STOPBOARD asks for one:`
- Source: as 7; S:355. Card 2, edit 8, still fits at the end of the line.

### 9. S:110 and S:365, how often the branch is cut

- S:110, old: `With a loaded joint that happens in every fault stop, and the branch's other joints drop onto their brakes too.`
- S:110, new: `With a loaded joint that happens in every fault stop, and the branch's other joints drop onto their brakes too. In the program it probably happens after nearly every reset, loaded or not, because one step of the angle sensor counts as motion (not run).`
- S:365, add after `With loaded joints every fault stop now does this.`: ` In the program probably nearly every reset does (not run).`
- Reason and source: as 1.

### 10. S:234, where the board gets its power

- **Only if the owner accepts this cure.** Otherwise card 4, edit D, which just names the fault. Never both.
- Old: `- Feed the board's own power after the fuse and before Q7.`
- New: `- Feed the logic and the contactor's coil ahead of the contactor, through a small fuse of their own. Feed the brakes behind the contactor and before Q7, so that a dropped contactor closes them. The drawing above and the break tables still show the old feed; the breaks must be walked again.`
- Reason: as drawn, the logic that must close the contactor sits behind it, so the board cannot start.
- Source: S:34 to 37; [stopboards/SECOND](../stopboards/SECOND.md) 7, 3 votes. `architecture/supervisor_bom.csv` 16 feeds the brakes "after the cut", a third version to settle. Confidence: high.

## Wrong or out of date now

### 11. S:174, the board does not ask

- Old: `The board asks the drive on the bus for 3 ms. If it answers that it is well, only the wire is broken: the joint pauses. If not, reset.`
- New: `The board listens for 3 ms for the drive's answer to the robot computer. If the drive says that it is running, only the wire is broken: the joint pauses. If it says anything else or nothing, reset.`
- Source: `fw/board_g474.c` 117, the board's only frame goes to the robot computer; `fw/decide.h` (`T_ASK`). Confidence: high.

### 12. S:357, a broken angle wire

- Old: `A pause now opens the stop wire and resets the drive if it does not obey.`
- New: `Without an angle, the model now closes the brake and resets the drive 45 ms later. In other pauses it opens the stop wire and resets the drive if its pulses go on. The compiled program resets a drive without an angle about 40 ms after the signal ends. In other pauses it probably resets a drive that obeys as well (code reading, not run).`
- Reason: by hand 2.5 + 5 + 32 = 39.5 ms in the program.
- Source: `studies/stopspec/walk.py` 117 to 120; `fw/stopboard.c` (`ang_age < 5`, `bad >= 5`, `stop_age >= 32`). Confidence: high for the no-angle case.

### 13. S, notes below the limits table

Add as a new block directly above `**The drive's voltage limit is settled at 47.8 V.**`:

~~~text
**Read the table above with care.** A script writes it, so corrections stand here. None is simulated.

1. **health_lapse is too tight.** The timer chip restarts on one edge direction only. A healthy drive then leaves up to 0.206 ms between usable edges, and the timer may end after 0.17. Proposed: 47 kΩ and 10 nF, about 0.44 to 0.55 ms, and about 0.5 ms in the program.
2. **brake_grip is an expected range, not a guaranteed limit.** Try 45 ms as a stress case. The early end of brake_to_reset leaves only 2 ms after it. Set that time again after timing a real brake.
3. **brake_open should be 200 ms.** 140 ms is the maker's guideline and the lower end of his range, 140 to 210 ms. The program still uses 140.
4. **brake_short** is not checked in the first 0.6 s after opening in the present program. It could be: even straight from the battery a healthy coil takes only 4.0 A.
5. **clamp_time:** the 29 J stand, the rating of 50 to 72 J does not. One stop of a real hip can bring about 170 J by hand.
6. **reset_acts** ends when the drive's processor accepts the reset. The transistors are off at about 0.014 ms, or 0.073 ms in our slow case (hand sums, not proven limits).
7. **reset_ratio:** the program divides by a fixed 3.3 V, not by the drive's own supply. A drive supply a little off can look like a broken lead.
8. **precharge:** 110 ms fits two heavy drives. Four reach about 78% by hand. End it by the measured voltage, with a time limit. Then switch the path off: the present program leaves it on, so a shorted branch would heat the 15 Ω resistor with 95 W until the cut.
9. **Not in this file:** brake current under 0.4 A while holding means coil or wire open; off its path 0.10 rad; faster than ordered by 1.5 rad/s; over speed 10 rad/s; motor and joint angle disagree by 0.065 rad; branch current 85 A, close to the 82 A of healthy heavy work. The path and over-speed limits are for arms and standing. They probably stop a walking leg.
~~~

| Note | Reason and source |
|---|---|
| 1 | TI SCES586E table 7-1: A falling, B rising. 2 × 0.103 = 0.206 ms. [stopboards/SECOND](../stopboards/SECOND.md) 3, 3 votes. The program itself counts both directions (`fw/board_g474.c` 50), so its 0.23 ms is not wrong today; the reviewers want both raised together. A later count wants 24 kΩ [studied](../wave3/emissions/SECOND.md), but its shortest pulse, 0.176 ms, is still under 0.206 |
| 2 | S:295 and 297: 33.9 − 31.9 = 2 ms. [brake-time-COMPARE](../blind/brake-time-COMPARE.md) |
| 3 | mayr B.8981.EN p. 18: 2 × t2 ≤ tO ≤ 3 × t2, t2 = 70 ms. [Count](../followup/brake-low-supply-COUNT.md) 2, 3 votes |
| 4 | `fw/stopboard.c` (`settle = 1200`), 1,200 × 0.5 ms. 37.8 ÷ 9.55 = 4.0 A |
| 5 | [clamp-energy-COMPARE](../blind/clamp-energy-COMPARE.md); CONFLICTS 13 |
| 6 | [stm32-reset-COMPARE](../blind/stm32-reset-COMPARE.md), sums not redone here |
| 7 | `fw/stopboard.c` (`ratio_low * 3.3f`) |
| 8 | 15 Ω × 4.8 mF = 72 ms, 1 − e^(−110/72) = 78%. 37.8² ÷ 15 = 95 W. `fw/stopboard.c` (`out->precharge`) |
| 9 | `fw/stopboard.c` (`sb_default`, `a < .4f`); CONFLICTS 33 |

### 14. S:312, the timer chip

- Old: `restarts on every edge. Pulse`
- New: `restarts on one edge direction per input, falling on A or rising on B. Pulse`
- Source: TI SCES586E p. 13, table 7-1, opened. Confidence: high.

### 15. S:228 and S:224, the heavy branch

- S:228, old: `| Heavy, 2 joints | 77 A |` New: `| Heavy, 2 joints | 82 A |`
- S:224, old: `Unchanged from [SHORT](SHORT.md) and [PACKAGE](PACKAGE.md).`
- S:224, new: `Unchanged from [SHORT](SHORT.md) and [PACKAGE](PACKAGE.md), except the heavy peak: 82 A by hand at the 15:1 gear, with both joints at full torque and 12 rad/s on a nearly empty battery (24.8 V).`
- Reason: 77 A belongs to a 14:1 gear. (4.504 × 180 + 151.5) W ÷ 0.95 ÷ 24.8 V = 40.8 A a joint. Fuse and trip stay.
- Source: [switch/SECOND](../switch/SECOND.md) 5, 3 votes. Change SHORT line 113 the same day ([its review](SHORT-REVIEW.md)). Confidence: high for the sum.

### 16. S:186, 190 and 321, what the brake maker says

- S:186, old: `Mayr's 20 ms holds only if the coil may rise to as much as 1,200 V while its current dies (B.8981.EN p. 18). With a plain diode the maker gives 90 ms at nominal torque.`
- S:186, new: `Mayr measured 20 ms with a circuit that keeps the voltage peaks below 1,200 V. He does not give the voltage he used, and says that other voltage limiters make it slower (B.8981.EN p. 18). His table gives 90 ms for AC-side switching, which we took for a plain diode. His text says a diode takes about 6 to 10 times longer than fast switching (p. 21): 120 to 200 ms by hand.`
- S:190, old: `| Diode only |` New: `| Diode only, if 90 ms is right |`
- S:321, old: `20 ms at up to 1200 V across the coil, 90 ms with a diode`
- S:321, new: `20 ms with peaks below 1200 V, 90 ms with AC-side switching`
- Source: mayr B.8981.EN (23/11/2023) p. 18 and p. 21, opened. Confidence: high.

### 17. S:194, times that rest on the 90 ms

- Add after `with a wide guess for the current at which the brake lets go.`: ` **These are expected times, not limits.** If the maker's slower diode figure is right, the times on this page that use this coil are too short as well. By hand the chosen clamp would then give up to 41 ms. Only a bench can tell.`
- Source: [brake-time-COMPARE](../blind/brake-time-COMPARE.md), "The diode case". Confidence: medium.

### 18. S:180, where the current rule ran

- Old: `The current rule ran only in [VIRTUALJOINT](VIRTUALJOINT.md).`
- New: `The current rule ran only in [VIRTUALJOINT](VIRTUALJOINT.md) and in [our program](BOARDFIRMWARE.md).`
- Source: `fw/stopboard.c` (`b.flow`), `fw/decide.h` (`B_DROP`). Confidence: high.

### 19. S:414, the program exists

- Old: `The real program is not written.`
- New: `The real program is written and runs in an emulator ([BOARDFIRMWARE](BOARDFIRMWARE.md)). It has not run on a processor, and a desk review suspects faults in it.`

### 20. S:79 and S:374, the pins

- S:79, old: `We have not assigned pin numbers.`
- S:79, new: `The start button adds two pins, 70 in all. The pins of the 100-pin part are assigned in [pins.csv](../../../independent/commercial/studies/boardfirmware/pins.csv). Six signals still have none: the test outputs for clamp and power watcher, two temperatures, the switch's fault line and the voltage before the switch.`
- S:374, old: `Processor pin numbers and package.`
- S:374, new: `Processor pins for six signals, named under [the wire table](#wires-pins-and-levels).`
- Reason: the words "68 pins" must stay on the page, because a test looks for them. They do.
- Source: `signals.csv` against `pins.csv`, compared line by line. Confidence: high.

### 21. S:244 and S:74, the start button

- S:244, old: `**Nothing restarts by itself.**`
- S:244, new: `**Nothing restarts by itself.** Letting go of the stop button is not enough, because a loose wire looks the same. A person also holds a separate start button for 100 ms and lets go ([BOARDFIRMWARE](BOARDFIRMWARE.md)).`
- S:74, add a table row below the row that starts `| Emergency loop |`: `| Start button | Two inputs. Pressed means "one high, the other low" | One changeover contact. Not among the 128 breaks |`
- Reason: the next sentence stays, because card 14, edit K, searches for it.
- Source: B:57 to 69; `fw/decide.h` (`sb_branch`). Confidence: high.

### 22. S:176 and S:361, the careful planned stop

- S:176, old: `**Not built yet:** our simulated board opens the stop wire after 45 ms without looking. With a brake that did not grip, the arm fell on 16 of 16 simulated machines ([VIRTUALJOINT](VIRTUALJOINT.md)).`
- S:176, new: `**Simulated, not in the program yet.** The old board opens the stop wire after 45 ms without looking. With a brake that did not grip, 18 of 20 arms fell. With the careful handover 5 of 20 did. It does not help when the brake lets go 0.3 to 0.5 s after the order: 20 of 20 fell ([HOLDARM](HOLDARM.md)). **Proposed:** a healthy drive first brings the arm to rest, if the risk assessment allows it.`
- S:361, old: `The careful planned stop in rule 3 is not built.`
- S:361, new: `The careful planned stop in rule 3 is simulated ([HOLDARM](HOLDARM.md)) but not in the program, and 5 of 20 arms with a dead brake still fell.`
- Source: HOLDARM lines 6 and 8; [brakes/SECOND](../brakes/SECOND.md) 6, 3 votes. Confidence: high that the page is out of date.

### 23. S:393, what to draw first

- Old: `**Draw the logic board first.** With a current-limited bench supply and a contactor it can guard a first joint without the branch board.`
- New: `**Proposed: draw nothing yet.** The first candidate for a loaded bench joint is a small guard without a processor, if a repaired comparison agrees. The logic board comes before a joint works unwatched, once its false stops are repaired.`
- Reason: a change of plan, so it needs the owner's yes most of all.
- Source: [final verdict](../debates/relay-or-boards-FINAL.md), 3 votes. Confidence: medium; the small guard was never simulated.

### 24. B:174, a shorted coil

- Old: `- at once: a shorted brake coil, a clamp fault;`
- New: `- at once: a clamp fault, and a shorted brake coil **once the brake has been open for 0.6 s**. Before that a short is not looked at;`
- Source: `fw/stopboard.c` (`f.coil`, `settle = 1200`). Confidence: high.

### 25. B:226 and B:6, the joint tables are older than the joint

- B:226, old: `- **The virtual joint was not final** when we compared the boards, so the joint tables are provisional.`
- B:226, new: `- **The joint tables are older than the finished virtual joint.** They must be run again. Until then they are provisional.`
- B:6, old: `- **Same stops as the modelled board, and the same misses**, on 7 fresh machines and 10 faults.`
- B:6, new: `- **Same stops as the modelled board, and the same misses**, on 7 fresh machines and 9 faults. In three of the nine the drive's own check spoke first whenever anybody did, so they say little about our rules.`
- B:6, old: `Provisional: the virtual joint is not final.` New: `Provisional: these runs are older than the finished virtual joint.`
- Reason: the comparison is from 20:33 UTC with `joint_final: false`; the joint was marked final at 21:12 UTC. Nine faults, because the tenth never happened (2).
- Source: `studies/boardfirmware/results/injoint.json`; `build/JOINT_READY`; [tests/stopboard-REVIEW](../tests/stopboard-REVIEW.md) A. Confidence: high.

## Limits that are missing

### 26. S:205, a ground shift

- Add after `It fails if the board's ground sits 0.98 V above the drive's.`: ` The check of the reset lead trips earlier, at 0.09 to 0.23 V of shift by hand, so hard work may stop a healthy joint. Not simulated.`
- Source: [wiring/SECOND](../wiring/SECOND.md); CONFLICTS 34. Confidence: medium.

### 27. S:198, the 24 V converter

- Add after `one coil takes 2.5 A.`: ` On a four-joint board, with three more brakes held open, that is about 3.4 A on average and 5 A if the pulses coincide. Shift the pulses against each other or use a stronger converter. Not settled.`
- Reason: 2.5 + 3 × 0.84 ÷ 3 = 3.3 A; the count has 3.4. 2.5 + 3 × 0.84 = 5.0 A.
- Source: [count](../followup/brake-low-supply-COUNT.md) 9; TI SNVSCB3 p. 6. Confidence: medium.

### 28. S:322, the switch driver

- Old: `3.5 to 80 V, precharge output, trips in under 1.6 us`
- New: `3.5 to 80 V, precharge output, trips in under 1.6 us. Needs about 100 kohm across its timer capacitor, or it switches on again by itself after an overcurrent trip`
- Source: TI SLUSEE5E 8.3.3.1 and 8.3.3.2, opened. Confidence: high.

### 29. S:77, drives other than the x1

- Add after `The board files say reset.`: ` The two AUX1 wires above are for the x1. On an n1 r1.2 the stop wire may not work there: ask for r1.3. A c1 comes without that connector fitted.`
- Source: [field/SECOND](../field/SECOND.md) 8 (3 votes) and 10 (2 votes). The maker's files were not reopened here. Confidence: medium.

### 30. S:71, the angle chip's pulses

- Old: `| MA600, 1 kHz pulses whose width is the angle |`
- New: `| MA600, 1 kHz pulses whose width is the angle. Not as delivered: write the pin setting and the pulse rate into each chip, read them back and measure before the first start |`
- Source: MPS MA600 Rev 1.0, table 29 (the default setting has no pulse pin) and table 24. The MA600A is **unverified**. Confidence: high.

### 31. S:366, false stops

- Old: `False stops: no rate is known.`
- New: `False stops: no rate is known. In simulation today's board stopped 4 of 28 healthy machines, three of them while a person pushed or lifted ([WATCHMORE](WATCHMORE.md)). Another set gave 1 of 28 ([VIRTUALJOINT](VIRTUALJOINT.md)).`
- Source: WATCHMORE 118; VIRTUALJOINT 13. Confidence: high for the counts.

### 32. S:5, what the checksum was tried on

- Old: `A checksum finds all 26.`
- New: `A checksum finds all 26. They are the 13 limits for wires, brake and clamp, each spoiled two ways. In this model the limits of the motion watcher are not covered; in the program they are.`
- Source: `STORED` in `studies/stopspec/walk.py` 23; `sb_default` in `fw/stopboard.c`. Confidence: high.

### 33. S:11, a wrong answer to the robot computer

- Add after `nobody stops some bad drives.`: ` How the robot computer then closes the brake is not designed. If the drive still obeys, it can stop sending orders. If not, a person must press stop.`
- Reason: both simulations simply switch "run" off. No wire in `pins.csv` does that.
- Source: `joint/outside/boards.py` 76; `studies/boardfirmware/board.py` 116. Confidence: high.

### 34. S:182, when to wait

- Add after `The two are not reconciled yet.`: ` By hand, waiting suits a frozen drive and is wrong for one that pushes wildly. Not simulated for a small guard.`
- Source: CONFLICTS 6. Confidence: medium.

### 35. S:155, a sagging 24 V rail

- Add a new paragraph after the one that ends `and mistakes in the board's own program.`: `**24 V brake rail, "low"** was tried only at 0 V. A rail that only sags was not tried. Proposed: under 21.6 V open no brake and ask for a planned stop; under 14 V close this board's brakes. The delay is open.`
- Source: `studies/stopspec/walk.py` 201; [count](../followup/brake-low-supply-COUNT.md) 4, 5 and 8. Confidence: high for what was tried.

### 36. B:121, B:5 and B:219, what the comparison shows

- B:121, old: `Both boards follow the same rules, so equal results show that the translation into a real program is right.`
- B:121, new: `Both boards follow the same rules, and the results agree. That tests the rules for silence, a missing angle and the health wire. No motion rule spoke first in any of these runs, so the table does not show their translation.`
- B:5, add after `its memory was the same bit for bit.`: ` The joint and emulator runs set the wait before judging the brake current to 0. The program's own wait is 0.6 s.`
- B:219, old: `The proof shows that the program keeps them.`
- B:219, new: `The proof shows that the two deciding functions keep them, not the code that turns readings into facts.`
- Source: `studies/boardfirmware/board.py` 73 and `emulate.py` 66 (`settle=0`); [tests/stopboard-REVIEW](../tests/stopboard-REVIEW.md) A; `fw/decide.h` line 1. Confidence: high.

### 37. B:7, 29, 147 and 148, smaller limits

- B:7, add after `four of them only by a second person's review.`: ` Later desk reviews suspect 17 more. None has been tested yet.`
- B:29, old: `- **Its own limits are checked against a checksum** all the time.`
- B:29, new: `- **The limits in its table are checked against a checksum** all the time. More than ten others, such as the lowest brake current, are plain numbers in the code and are not.`
- B:147, add after `with the watcher warm and the angle seen.`: ` It does not check that a readable position order has come. Without one, two motion rules stay off.`
- B:148, add after `and after 10 s in any case.`: ` That reset can then cut the branch under working neighbours, because of the turning test below (code reading, not run).`
- Source: [first desk review](../code-studies/boardfirmware.md), ten, and [the second](../code-studies/boardfirmware-REVIEW.md), seven; `fw/stopboard.c` (`f.warm`, `ref_ok`, `.4f`); `fw/decide.h` (`T_READY`). Confidence: high for the code.

## Dropped

- **S:9, 239, 255:** card 2 changes these sentences and is better worked out.
- **S:241:** cards 14, 15 and 7, in that order.
- **S:34, the drawing:** card 4, edits A to C.
- **S:240, precharge left on:** moved into 13, note 8, because card 2 searches for that sentence.
- **S:149, 280, 286 to 302:** direct edits would break a test. Now 13 and 35.
- **S:177, "cut about one second later":** the final verdict sets no time.
- **S:177, "clamp on without cause, cut at once":** a working clamp looks the same (3).
- **S:192, "24–32 ms":** the figure stays; 17 says that it is no limit.
- **S:159, 191, 296, one by one:** covered by 17.
- **S:328, the pulses again:** 30 says it once, at the wire.
- **S:68, 69, inside the cells:** one sentence in 29 instead.
- **S:265, "Most limits and times":** the heading stays; 13, note 9, lists what is missing.
- **S:366, "0 of 28":** an earlier scoring of the same machines, not another set.
- **B:1, a longer title:** the ten holes are closed, so it is true. B:7 carries the rest.

## Not checked

- The edits were not tried on the pages, and nobody ran the tests.
- Program faults here are code reading. Each needs its light test before a page calls it more than suspected.
- Vote counts are taken from the count pages. The three votes behind each were not read again.
- Reports, field files and sums marked "not redone" or "not reopened" above.
