# Proposed page edits: what to apply, and in what order

**Nothing here is applied. The 17 files hold 658 numbered edits: 632 are ready, 11 wait for your decision, 15 for a program change. The buying advice stands: moteus drives, separate stop parts, no custom drive.**

*2026-12-23, checked by a second reader. By reading only. Project numbers are simulation or hand estimates. No hardware step is approved.*

**Words.** *n1, c1, x1*: three moteus drive boards. *Reset*: a wire that switches a drive off. *Stop wire*: a second wire that makes the drive let go. *Branch*: one switched part of the supply. *By hand*: a sum on paper.

## 1. The edits that matter most

**To people**

1. A moteus that our stop board has reset can move again if the computer is still sending orders. By code reading, our present patch does not prevent it: [WATCHMORE](WATCHMORE.md) 1, 2.
2. On the bench, one stop action must cut motor power and brake coil together. With the coil still on, a raised arm falls: [BENCHDAY](BENCHDAY.md) 2.
3. The bench program's own stop is not ready for a real drive. An error in the brake switch function skips the stop order, and the brake may still be open: [BENCHDAY](BENCHDAY.md) 5.
4. No distance in our tables is safe for padding or people: [VIRTUALJOINT](VIRTUALJOINT.md) 1.
5. The distance advice for a walking robot covers only people who stand still: [ROBOTSTOP](ROBOTSTOP.md) R2.
6. Opening the stop wire 45 ms after the brake order, without looking, dropped 16 of 16 simulated arms with a dead brake: [PATCHREVIEW](PATCHREVIEW.md) 2.
7. In several modes a moteus never notices a dead computer: [BENCHDAY](BENCHDAY.md) 10.
8. A drive can lose its saved settings and start with our guards off, without a fault. Compare every setting at each start: [BENCHDAY](BENCHDAY.md) 17, [PATCHREVIEW](PATCHREVIEW.md) 16.
9. Firmware before 0.1-20260505 does not switch the motor off after a crash on n1, c1 and x1. Before 1.1.2 it also sets a wrong gate current on an n1. Load 1.2.1 or newer, except on drives with our patches: [WATCHMORE](WATCHMORE.md) 10, [EVIDENCE-DRIVES](EVIDENCE-DRIVES.md) 4.
10. On an n1 r1.1 or r1.2 our stop wire probably does not work on the pins we chose: [EVIDENCE-DRIVES](EVIDENCE-DRIVES.md) 1.
11. A counterweight does not hold an arm whose coupling has broken: [PROTECTION](PROTECTION.md) 11.
12. A supply display can show 0 V while the drive is still charged, so wire a meter to the drive first: [BENCHDAY](BENCHDAY.md) 6.

**To parts**

13. The bench needs a series diode, a capacitor and a real clamp (a resistor that burns returned energy) before step 0: [BENCHDAY](BENCHDAY.md) 1.
14. The brake test pushes with up to 4.3 N·m, and the maker allows a slow push only up to 4. The pass mark must change with it: [BENCHDAY](BENCHDAY.md) 4.
15. Waiting one second before the supply cut may put about 100 A through a motor, by hand. No waiting time is settled: [HOLDARM](HOLDARM.md) 1, 2.

**To purchases**

16. The gear kit's aluminium shaft must not take a brake stop, but order no steel one yet: [PACKAGE](PACKAGE.md) P16.
17. With our 20 A setting and a fan, an n1 holds about 8 to 9.6 A by hand, not 13.8. So shoulder pitch and roll joints need the heavy parts. The light elbow cannot hold 1 kg straight out either: [PACKAGE](PACKAGE.md) P10, P11, P4.

**Two dangers that no edit cures.** They need program or circuit work before any arm is raised, and [BENCHDAY](BENCHDAY.md) lists them under "Program repairs still open":

- The brake coil can stay on, and the brake open, when the computer freezes.
- The skipped stop order of item 3. The edit only warns about it.

## 2. The 17 files

"Ready" means that the words can go in after your general yes. Many ready edits only add "needs a rerun" beside a number. "Program" means that a script writes or checks the text and must change with it. Cards are the [edit cards](../guide/apply/README.md).

| File | Edits | Ready | Your decision | Program | Cards first |
|---|---:|---:|---|---|---|
| [BENCHDAY](BENCHDAY.md) | 33 | 32 | 1: item 30 | 0 | 1, 5, 6, 8, 11, 13, 14, 15, 17 |
| [CLAIMS](CLAIMS.md) | 29 | 29, two only in the words below | 0 | 0 | none |
| [EVIDENCE-DRIVES](EVIDENCE-DRIVES.md) | 41 | 41 | 0 | 0 | none |
| [HOLDARM](HOLDARM.md) | 48 | 34 | 0, but see question 6 | 14: 5–14, 22, 23, 28, 30 | 2, before item 41 |
| [PACKAGE](PACKAGE.md) | 59 | 57 | 2: P5, P7 | 0 | 3, 6, 10, 12, 13, 15 |
| [PATCHREVIEW](PATCHREVIEW.md) | 57 | 56 | 1: item 2 | 0 | none |
| [PROTECTION](PROTECTION.md) | 51 | 51 | 0 | 0 | none |
| [QUIETHW](QUIETHW.md) | 28 | 27 | 1: item 6 | 0 | none |
| [RECOMMENDATION](RECOMMENDATION.md) | 29 | 25 | 3: R1, R6, R17 | 1: R12 | 2, 4, 5, 6 |
| [REVEINJOINT](REVEINJOINT.md) | 29 | 29 | 0 | 0 | none |
| [ROBOTSTOP](ROBOTSTOP.md) | 45 | 45 | 0 | 0 | none |
| [SHORT](SHORT.md) | 33 | 33 | 0 | 0 | none |
| [SHOWDOWN](SHOWDOWN.md) | 47 | 46 | 1: item 42 | 0 | none |
| [STOPBOARD](STOPBOARD.md) | 37 | 35 | 2: 10, 23 | 0 | none, but see question 4 |
| [THERMAL](THERMAL.md) | 23 | 23 | 0 | 0 | none |
| [VIRTUALJOINT](VIRTUALJOINT.md) | 32 | 32 | 0 | 0 | 5 |
| [WATCHMORE](WATCHMORE.md) | 37 | 37 | 0 | 0 | none |
| **Total** | **658** | **632** | **11** | **15** | |

## 3. A safe order

1. Copy every page first. Git cannot undo edits on this branch.
2. Apply the accepted cards in their own order. If a card is refused, the files should still fit, by their authors' reading.
3. **Stopping:** WATCHMORE, PATCHREVIEW, EVIDENCE-DRIVES, PROTECTION, CLAIMS, STOPBOARD, ROBOTSTOP, VIRTUALJOINT, and HOLDARM 1 and 2.
4. **Bench:** BENCHDAY.
5. **Sizes, in one sitting:** PACKAGE, THERMAL, SHORT. Do it the same day as step 3, which shares the 82 A and "no bad-day margin" figures.
6. **The rest:** SHOWDOWN, QUIETHW, REVEINJOINT, HOLDARM's other ready items.
7. **Program changes:** HOLDARM's 14 and R12. HOLDARM 4 is only a stopgap, so take it out again in this step.
8. **RECOMMENDATION last,** because it quotes the others.

Search for the old text, never the line number. Run the tests that each file names after each step.

### Where files clash: use these words

**Same line, two files**

- **ARCHITECTURE 139** (PROTECTION 48, SHORT's extra edit): "The filter we simulated helps the supply pin only. TI also shows capacitors on the current-sense pins, against noise (SLUSEE5E pp. 37–39). That is no proven cure for this." Keep the link to SHORT after the first sentence.
- **WEAKOUT 136** (REVEINJOINT 12, SHOWDOWN 8): use REVEINJOINT's text. Use SHOWDOWN's only on RECOMMENDATION 105.
- **SHORT 109** (SHORT 13, WATCHMORE 15): both fit. Replace the first sentence, delete the WATCHER sentence, keep the last two.

**Different rules or numbers**

- **Supply cut after a reset.** CLAIMS 3 and 4 say after every reset; seven other files say undecided. So those two are ready only in these words:
  - CLAIMS 171: "3. **On a short, open the supply branch at once. Otherwise never open it before the reset or together with it:** that could damage a drive (keep the RESETSTOP link). Wait at least 3 ms. Whether every reset needs a cut is not decided."
  - VETO 82, first sentence: "**Except on a short, never cut the supply before the reset or together with it. 3 ms later is the earliest.**" The rest of CLAIMS 4 for this line stays.
  - VETO 98: "Brake, then reset. Cut the shared supply at once on a short, otherwise at least 3 ms after the reset. Whether every reset needs a cut is not decided."
- **First stop board.** RECOMMENDATION R1 and STOPBOARD 23 call the small guard the first candidate. The [newer page](../specs/combined-board.md) finds no clear winner. In both, write: "The first candidate for a loaded bench joint is a small guard or one combined board; a repaired comparison decides".
- **STOPBOARD line 176** also changes with [repair 18](../repairs/18-quiet-and-ignoring.md), in another sentence than STOPBOARD 22. Both fit.
- **The bench stop** (BENCHDAY 2) cuts power without a reset, against the rule above. No file settles this. As I read it, the capacitor and the clamp must therefore stay on the drive's side of the switch.
- **Dead brake.** STOPBOARD 22 and VIRTUALJOINT 22 say 18 of 20 arms fell; HOLDARM 6 says 20. After step 7, write in both: "nothing held the arm on 20 of 20 machines, or on 5 of 20 with the careful handover".
- **Battery short.** RECOMMENDATION R7 and SHORT 23 give about 7,600 A for a stiff pack, WATCHMORE 15 and SHORT 13 give 2,850 A for eight strings. Use these figures in R7 and SHORT 23: "600 to 2,500 A for a small pack, about 2,850 A for eight strings; we sized for 7,600 A". All are estimates for nine cells.
- **Current-sum check.** REVEINJOINT 14 quotes "5 of 8" from a table that WATCHMORE 14 calls unreliable. End it: "Adding up the three currents may find some; our hand count is not reliable."
- **Robot crouch at 15:1.** RECOMMENDATION R2 says 10% short, PACKAGE P49 says 6% to spare. Both are right: R2 is a bad day (weak motor, more resistance, more friction), P49 expected values.
  - In R2 write: "On such a bad day, by hand, a half-second crouch is about 10% short".
  - In P49 write: "On expected values, for the robot's 54 N·m peak".
- **Kit shaft.** ROBOTSTOP S5 gives 177 to 225 N·m, PACKAGE P16 about 100. In S5 write: "stays twisted from about 100 N·m, breaks at 177 to 225, by hand".

### Two old sentences that no file covers

They are not in the 658. The words are mine, from the sources named.

- **STATUS 91.** Old: "Our example leg passes a bad day by about 1%, which counts as zero." New: "Our example leg has no margin to rely on for a bad day." (PACKAGE P1)
- **CAPSTONE 7.** Old: "102 of 112 runs with the only holding part broken were not stopped." New: "94 of 96 runs with nothing left to hold the arm were not stopped or not even noticed." (PATCHREVIEW 54)

## 4. Your decisions, beyond [D1 to D8](../guide/apply/README.md#the-owners-decisions)

1. Draw no stop board yet, and compare the four stop designs first? (R1, STOPBOARD 23, in the words of section 3)
2. Plan on eight cells, 15:1 and 10 rad/s, and buy no pack yet? The vote was two to one, about 60% sure. (R6, P5, P7, P20 row 3. If no, P6 still goes in.)
3. In a planned stop, shall a healthy drive bring the arm to rest before the brake closes? (PATCHREVIEW 2, and the last sentence of STOPBOARD 22. If no, keep "close the brakes first" and still apply the rest of PATCHREVIEW 2: look before the stop wire opens.)
4. Feed the stop board's logic ahead of the contactor (the main power relay), through its own fuse? As drawn, the board cannot start. (STOPBOARD 10; a no means card 4, edit D)
5. Test one force button before buying the c1? (BENCHDAY 30, the first half of R17, SHOWDOWN 42, QUIETHW 6: all or none. The second half of R17 corrects prices and can go in anyway.)
6. Count a hanging arm that nothing holds as fallen? (HOLDARM 5–12, 14, which also need the program change)

## 5. What this index does not show

- No edit was tried and no test was run. "Ready" is a judgement from reading.
- The second reader opened the edits behind section 1, the clashes and the decisions, and spot-checked old texts on the pages. The other edits and most first sources were not reopened.
- One numbered edit can hold several replacements.
- No edit makes a powered joint safe to stand near.
