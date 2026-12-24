# Review of the proposed corrections in PACKAGE.md

**Do not apply the draft as it stands. Of its 107 rows, 55 can go in as drafted (some only as a note beside a table), 47 need other words, and 5 belong to edit cards 3 and 12. None is false enough to drop whole.** Three faults matter most: 12 rows ask for changes in tables that a test compares with stored results, one brings back the settled mistake "cut the supply once the robot is steady", and one advises a shaft steel that is too weak for the newest torque.

*2026-12-23. A review of [the draft](PACKAGE.md), which corrects three pages: [PACKAGE](../../topics/PACKAGE.md), [ROBOTPACK](../../topics/ROBOTPACK.md) and [LEGRATIO](../../topics/LEGRATIO.md). Reading and hand sums only. The tests were read, not run. All project numbers are simulation or estimates.*

**How to read this.** *Keep*: apply the draft's words. *Reword*: use the words here instead. *Card N*: leave the line to that [edit card](../guide/apply/README.md). "Row 26" is the line number the draft gives. Search for the old text, never the number. Links inside quoted new text are written for the `topics/` folder, so two of them do not open from here.

## Does the old text still stand?

**Yes.** I searched for about 50 of the quoted sentences, the main ones on each page. Each stands exactly once. But some quotes stop in mid-sentence, so replacing only the quoted part leaves a broken sentence or a doubled one. That is the reason for several rewordings below.

## Faults that would do harm

1. **Tables under test.** `test_legratio.py` compares every cell of the tables marked `conditions`, `cooling`, `ratio`, `stick`, `confirm` and `check` with stored results. `test_robotpack.py` does the same for `cures`, `twist`, `ratio`, `faults` and `gears`. A hand-corrected cell fails the test. **Put the correction in a note directly after `<!-- end -->`** and leave the cells until a rerun.
2. **One sentence under test.** ROBOTPACK 129 must keep the words "with the ankles at 600 and the wide limit, it was 3".
3. **Row 29 repeats a settled mistake.** The [last count](../debates/switch-per-FINAL.md) leaves the wait open, and [CONFLICTS](../CONFLICTS.md) names this very row.
4. **LEGRATIO row "34, 39" trusts 690 MPa steel.** It starts to bend at about 147 to 154 N·m. A real arm stopped from 4.7 rad/s gives up to 165, by hand (conflict 31).
5. **Eight cells cannot be changed on one page alone.** The voltage also sets the clamp, `servo.max_voltage`, the diodes and the locked prediction (conflict 5).

## PACKAGE.md: 43 rows

| Row | Verdict | Why, and exact words where they change |
|---|---|---|
| 3, bad day at 15:1 | Reword | The old sentence goes on "until the motor is measured", and cooling is missing. Replace from "The heavy joint, at" to "is measured." with: "The heavy joint, at the 15:1 you can buy, has about 9% to spare on expected values and none to rely on for a bad day. With the motor's own drag counted it misses by 0 to 7%, by hand, unless the torque is eased after a stop. If the motor cools worse than we guess, it misses by far more." |
| 3, 14:1 fails by 3% | Keep | Sum repeated: -7% with 0.056 N·m of drag, -12 to -13% with 0.165 |
| 3, "One set of parts" | Reword | The quote skips the parts list, so the new text would cut the sentence in two. Change only two places. After "example arm and leg" insert "on expected values". After "the fingers are not decided." insert, inside the bold: "For a real robot we now plan on 8 cells at 15:1, held to 10 rad/s, and buy no pack yet." |
| 3 and 23, shoulder | Keep, on line 3 only | 19.8 N·m lies between 17.6 and 24.8. Line 23 belongs to card 3 |
| 21, "the only count" | Reword | "The most voltage for speed" is false: 10 to 12 cells have more. Reason cell: "The count with the largest margin at 14:1 and 15:1 in our tables. It is no longer shown to pass the bad day, because the motor's own drag was left out." Drop the old sentence about 8 cells |
| 21 and 226, cell count | Reword | Card 6 must still find `37.8 V full, 24.8 V empty and sagging`. Line 21, choice cell: "**Plan on 8 lithium cells in series, 33.6 V full, at 15:1 and held to 10 rad/s. Buy no pack yet.** Nine only if a real move passes 10 rad/s near peak torque. This page was worked out for 9 cells: 37.8 V full, 24.8 V empty and sagging. Its clamp, diode and voltage settings belong to nine. Change them together, never one alone." Line 226: see below |
| 22 | Reword | Replace the whole reason cell: "With this motor no ratio is shown to pass the bad day when the motor pays for all friction. Of the ratios on sale 15:1 comes closest, and it probably needs easing (`[leg ratio](LEGRATIO.md)`)" |
| 23, n1 hold | Reword | "Passes what it can hold" reads like good news. "Holding 1 kg needs 15.2 A, and an n1 holds only about 8 to 9.6 A with our 20 A setting and a fan, by hand (`[ROBOTPACK](ROBOTPACK.md)`)." Card 3 edits other words of this line |
| 24, firmware | Reword | The draft forgets our patched drives. Replace the whole bold sentence: "**Update the n1 to firmware 1.2.1 or newer with `moteus_tool` before it runs at this voltage. Never run one below 1.1.2.** A drive with our own patches stays on our pinned source; write down its git hash. Release 1.2.1 can still misread small currents on an n1" |
| 24, light | Keep | 3 of 3 votes |
| 26, clamp energy | Reword | Newer pages say 164 J at 15:1 and round up. "Rate it for 1.8 kW and about 170 J in one stop of about 0.2 s, because one clamp may take a whole stop alone. Whether that is enough is still open." ROBOTPACK 147 must follow, see "Missing" |
| 28, shoulder brake | Card 3 | Edit A1. The draft's 17 to 26 N·m leaves out the 30% a hot brake loses |
| 28, "37.8 heavy" | Card 3 | The same edit gives 60 N·m cold and 42 hot |
| 29, supply cut | Reword | "3. Never cut the supply before the reset. Cut the branch at once on a short, or if the reset lead did not go low. Whether a late cut follows every reset is not decided" |
| 35 | Keep | "71 to 106" must stay, `test_guardpack.py` looks for it. Keep the link |
| 36 | Reword | Name the brake, because card 3 changes it: "A 4 N·m brake with the maker's times caught 9 of 9 at 1.28 m/s but 1 of 9 at 1.4 m/s, with 8 kg on the leg. With the 24, 28 and 32 ms we expect, at 1.2 m/s, it caught 1, 0 and 0 of 9 at 14:1, and 5, 0 and 0 at 15:1." |
| 48 | Keep | 1,665 ÷ 1,467 = 1.13 and 1,665 ÷ 2,875 = 0.58 Ω |
| 49 | Reword | Add at the end: "This is not a proven upper limit." The leg-load count carried that, 2 to 1 |
| 62, 75, 90 to 93 | Reword | Say it once, under the paragraph that explains the bad day: "**The motor's own drag is not in any table on this page.** By hand, with the drag this study uses elsewhere, 0.165 N·m, none of the five bad-day passes survives when the motor pays for all friction. With the smallest of three measured motors, scaled to ours, 14.5:1 and 15:1 do." |
| 92, 95, 107 | Keep | Sum repeated: 4.34 N·m asked, 4.25 made. 13:1 just fits, with a one-stage gear |
| 73 to 76 | Keep, as a note under the table | Sums repeated: -6, 2 and 11% |
| 81 | Reword | Add the load: "In our landing study, with 8 kg on the leg, a rigid gear and the lighter rotor, the hardest hit is 698 N at 14:1, ..." The rest as drafted |
| 95 | Keep | |
| 97 | Reword | The quote leaves out "with the 1.0 Ω clamp". "At 9 cells, with the 1.0 Ω clamp, x1 and r4.11 pass on both days. The n1 passes the expected day. On the bad day, with our 20 A setting, it has no margin and may cut the burst by about 4%, by hand." |
| 105 to 111 | Reword | Keep the calculated value beside the hand value: "2%; about 8% short with motor drag, by hand". Under the table: "The bad-day column leaves out motor drag. Rerun needed." |
| 113 | Keep | |
| 136 | Reword | Two counts, 3 votes each, are missing: "Just above the bad-day burst of the example job at 14:1 and 15:1, but too low for our robot's half-second crouch. Braking and heating current are limited separately, so the total can reach 85 A. The heat tables on this page used the delivered 120, 100 and 20 A and must be run again" |
| 139 | Reword | Use the words of the [count](../followup/regen-limit-COUNT.md), 3 votes: "As delivered. A limit leaves the braking order alone and adds winding heat. In a hard stop it saves little or nothing" |
| 140 | Keep, and keep "(CAPSTONE)" | The drive's own limit was also 20 ms in those three runs |
| 141 | Keep | "0 drops a loaded limb, 15 lets it sink" stays behind it |
| 142 | Keep | Review repeated both sums. The row must still show 223 |
| 143, modes without a time limit | Keep | 2 of 3 votes. Card 12 also adds a paragraph below this table; both fit |
| 152 and 153 | Card 12 | Edits 2e to 2g. The program must change with the page |
| 152, be8108 sensor | Card 12 | Its paragraph 2g already says this |
| 213 | Reword | "Wider than any slip" says too much. End with: "because its limit was wider than these slips." |
| 226 | Reword | Joins both rows for this line: "**Plan on 8 cells at 15:1, held to 10 rad/s. Buy no pack yet.** At 12 rad/s eight fall about 3% short on expected values and 10% on the bad day. At 10 rad/s they have 4% of voltage room on the bad day. With loads scaled from real walking the knee has -3 to +13%. All by hand. No cell count cures the winding heat. PROTECTION's 42 V fails the bad day" |
| 228, start at 15:1 | Reword | "**Start at 15:1**, because no 14:1 gear was found and 15:1 comes closest. With this motor no ratio is shown to pass the bad day without easing." |
| 228, "10:1 is the lowest" | Keep | |
| 229 | Reword | The draft mixes two gears. "With the 21 to 25% seen on small motors it fails even on expected values at our 60 A setting, by hand: by 4% at 14:1 with a one-stage gear, and with a two-stage gear by 6% at 14:1 and 3% at 15:1. A higher setting could restore that, but not the bad day." Also begin the sentence before it with "Before motor drag is counted," |
| 240 | Keep | The test needs 24.8 and 17.6 on the page. Both stay. Sums repeated: 22.7 and 15.7 |
| 241 and 243 | Keep | No test reads these two rows |
| 251 | Keep | |
| 276 | Reword | Newer page: [prior 3](../guide/prior-3.md). "If its cooling is 20% worse, the bad day fails. That is not a worst case: our rule misses one measured motor by 34%. If this motor cooled like one maker's flat motor, 15:1 would miss the bad day by 31%, or 38% with motor drag, by hand." |

## ROBOTPACK.md: 23 rows

| Row | Verdict | Why, and exact words where they change |
|---|---|---|
| 43 and 139 | Card 3 | Edits B1 and B3. "With 10 N·m it slips 6 degrees ..." must stay for the test |
| 42 | Keep | |
| 51 | Keep, after `<!-- end -->` | |
| 71, 0.021 rad | Reword | Tested cell. One note for this row and the next, after `<!-- end -->`: "The 0.051 and 0.021 rad come from one robot that fell. Among runs that stayed up the largest were 0.045 and 0.0195 rad." |
| 70, 0.051 rad | Reword | The same note |
| 65 | Reword | The sentence goes on. "Largest reading on 12 robots without a planted fault, in two crouches, three lifts and two pushes each. 9 of the 180 runs ended in a fall:" |
| 77 | Keep | |
| 105 | Keep | The words the test wants, "6 N·s from behind or in front and 9 N·s from the side", survive |
| 133 to 137 | Reword | The list also holds clamp and arm runs, which the draft's sentence would wrongly cover. "The runs of one nominal robot behind the first three points, and the leg-bus runs just above, used the wide 0.08 rad limit, not the recommended one." |
| 114 | Keep, after `<!-- end -->` | |
| 118 and 129 | Reword | Tested cell and tested sentence. After the table: "Two of the six counted as standing after the lost leg bus leaned about 30 degrees, so read 3 to 6 of 12." In line 129 keep "it was 3" and add: ", or as few as 1 if leaning robots count as falls" |
| 119 | Reword | Tested cell. Same note: "One of the nine with the frozen knee sensor leaned 22 degrees, so read 8 or 9." |
| 150 | Keep | 192 ÷ 15,000 = 12.8 ms |
| 161 | Keep | |
| 165 | Keep, with its link to SHORT | 4 × 41 = 164 A. A later sum gives 42 A a joint |
| 181 | Reword | As PACKAGE 23: "It also needs more than its drive can hold, about 8 to 9.6 A with our 20 A setting, by hand." |
| 185, ratios | Keep | |
| 185, bad day | Keep | |
| 190 | Reword | 61.0 A is over the limit, not "within 1 A" of it. After the table: "In the fast crouch the stored peaks were 61.0 A at 14:1 and 59.4 A at 15:1, against a 60 A limit. Both are near misses." |
| 191 and 193 | Keep | The test skips the first cell of each row |
| 216, weak motor | Keep | |
| 216, joint sensor | Keep | |
| 221 | Reword | It is an addition, not a replacement. After "are estimates." add: "Our stop board expects 24 to 32 ms, so 20 ms is too kind." |

## LEGRATIO.md: 41 rows

| Row | Verdict | Why, and exact words where they change |
|---|---|---|
| 3 | Reword | The sentence goes on after the quote. "It passes our example leg on expected values. On a bad day it has no margin we can rely on, and it probably needs easing. Of the ratios we could find for sale it suits our 43.5 kg simulated robot better than 12:1." |
| 5 | Keep | 4.25 ÷ 4.63 = 8% short |
| 36 | Keep | |
| 37, both margins | Keep | This table is not under test |
| 35 and 46 | Reword | Line 35 as drafted. Line 46 lost the 10 cells: "Run on 8 cells at 12 rad/s, or on 10 cells, on a bad day. At 10 rad/s eight have about 4% of voltage room, by hand." |
| 37 and 109, rotor | Keep, after `<!-- end -->` | |
| 38, 102 to 110 | Keep, after `<!-- end -->` | |
| 47 | Keep | 3 of 3 votes |
| 34 and 39, shaft | Reword | See fault 4. "The kit's aluminium output shaft may stay twisted from about 100 N·m, so do no brake stop on it. It needs a short steel bar, but order none yet: choose the test speed first. By hand a stop puts about 100 N·m on the shaft at 2 rad/s and up to 165 at 4.7. Steel certified to 690 MPa starts to bend at about 147 to 154. Also check the small input key." |
| 51 | Keep | About 11% short, sum repeated |
| 55 | Keep | |
| 59 | Reword | The line takes 10% off for the gear, the draft does not. "From 100 to 120 °C the maker takes 30% off: 42 N·m at 15:1 and 34 at 12:1, before the 10% for the gear used above. So 12:1 no longer covers 37.8." |
| 68 to 70 | Reword | Tested cells. One note for the five rows down to 74, after `<!-- end -->`, is given below |
| 71 | Reword | Same note |
| 73 | Reword | Same note |
| 74 | Reword | Same note |
| 85 to 90 | Keep, after `<!-- end -->` | |
| 82 to 90 | Reword | Add the sentence now: "Our cooling rule misses one measured motor by 34%." The 35% row must wait for the rerun, because the test wants exactly four rows |
| 104 to 107 | Reword | Tested cells. As a note: "With 0.165 N·m of motor drag, by hand, the first column becomes about 0% at 11:1, 8% at 12:1 and 16% at 13:1." |
| 103 and 104 | Reword | Tested cells. As a note: "9:1 and 10:1 need 66 and 60.5 A in the second column, so both fail at our 60 A setting." |
| 107 and 118 | Keep line 118 only | Line 107 is a tested cell. The new sentence already names the 62 A |
| 117 | Keep | |
| 121 | Keep | |
| 125, U13II | Reword | The draft leaves "The U15II passes at 10:1 by 10%" standing further on. Replace the first four sentences: "the T-Motor U13II seemed to pass a bad day at 16:1 and 8 cells, by 9%, and the U15II at 10:1, by 10%. With their own drag, by hand, they miss by about 5 and 4%. They also ask 78 and 87 A of the drive, more than our 60 A setting. The U13II costs $380 and lands harder: 929 N already at 15:1. The U15II costs $690 and lands at 1,036 N, and only 12 of its 20 landings settled." |
| 125, U15II landings | Reword | Included in the text above |
| 129 | Keep | |
| 145 | Keep | √(17.28² + 7.31²) ÷ 17.28 = 1.09 |
| 155 | Keep | |
| 162 | Keep, after `<!-- end -->` | |
| 167 | Keep | 3 ÷ 60 = 5%, and 12 clean runs allow 22% |
| 175 and 181 | Keep, after `<!-- end -->` | |
| 177 and 189 | Reword | Leave the tested 0.71 in the table. Line 189: "**Searching for the slip runs coolest, but we do not advise it.** Its 0.71 is too good, because the joints stuck too hard by mistake; about 0.87 is likely, by hand." The rest of the line stays |
| 182 | Keep | 0.024 ÷ 0.0271 of the heat is in the winding |
| 183 | Reword | The draft has a gap in it. "With normal friction, no motor drag and an estimate up to 50% wrong the motor ended at 0.87 to 1.07 times the load. With drag it could reach about 1.17, by hand, over the limit." |
| 199 and 202 | Keep | 2 votes |
| 199, play | Keep | |
| 202 and 203 | Keep | |
| 205 | Keep | [Gears, review 1](../gears/SECOND-1.md) gives the same 22.9 mrad. Paper not opened |
| 210 | Reword | "If a new kit has more than 60 mrad of play, or gains more than 10 mrad in 30 hours, use the Neugart PLE080. These limits are our judgement; one reviewer would reject a gear above 45." The rest of the line stays |
| 220 | Keep | 132 W at 50 A with a 32 mΩ winding |
| 229 to 238 | Keep, outside the code block | |

**Note for the `conditions` table, in place of four sets of cell changes:**

"These cells leave out motor drag and our 60 A setting. By hand, with 0.165 N·m of drag and 60 A: the example leg on expected values keeps about 8% at 12:1. On the bad day 12:1 fails even when eased, and 15:1 without easing is up to 7% short. With torque loss like the small U8, 14:1 and 15:1 fail. For the robot's 54 N·m peak 12:1 fails, 14:1 keeps about 3%, 15:1 6% and 16:1 1%. Standing in a half crouch, 15:1 fails and 16:1 keeps about 1%."

## Missing from the draft

| Place | What | Exact words |
|---|---|---|
| ROBOTPACK 147 | Goes stale with row 26 | "PACKAGE first sized each for about 50 J. It now asks for about 170, because one clamp may take a whole stop." |
| PACKAGE 25 | The draft's end note promises a c1 correction, but no row has it | "By hand, a c1 without a fan has no margin in 40 °C air: the 13:1 example finger asks 3.6 A in a burst, and with our 5 A setting the drive allows 3.64." Source: [drive heat](../heat/drive.md), finding 7 |
| PACKAGE 46 | Conflict 7: a whole leg on one branch may trip the switch | "Two branches: the three hip joints on one, knee and ankle on the other" |
| PACKAGE 29, step 2 | Conflict 6: waiting for the brake is right for a frozen drive and wrong for a wild one | Not decided. No text until it is simulated |
| Card 3, below edit A5 | Its clamp sum uses the 14:1 figure | At 15:1: 2 × 704 + 4 × 29 = 1,524 W, so below 1.09 Ω, not 1.18. The 1.0 Ω still fits, with less room |
| [STATUS](../../STATUS.md) 91 | Still says that 15:1 passes a bad day by about 1% | Change it with PACKAGE line 3 |

## Order

1. Apply cards 3, 6, 10, 12, 13 and 15 in the order of [their index](../guide/apply/README.md). Then add the texts here that do not touch their lines.
2. Card 6 must find its old words in PACKAGE 21. The text above keeps them, so either order works.
3. Then run `test_package`, `test_robotpack`, `test_legratio`, `test_guardpack`, `test_first_steps` and `test_documents`.

## What this review does not cover

- **No test was run.** "Would break" and "would pass" come from reading the test code.
- **Hand sums are not reruns.** I repeated the drag, 60 A, clamp and brake sums. For the landing, easing and twist rows I rely on the earlier code reviews.
- **I opened no maker's data sheet and no outside page.** Brake, gear and firmware facts rest on the library's counts.
- **Votes are advice.** Three readers who agree on a hand sum have still measured nothing.
- **One slip against the working rules:** a shell line of mine contained `python3 --version`. No script ran and nothing depends on it.
