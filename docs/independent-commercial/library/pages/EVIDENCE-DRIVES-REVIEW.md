# Review of the page corrections in EVIDENCE-DRIVES.md

**Of 43 proposed texts, 17 can go in as written, 25 need other words, and one must be dropped because it breaks a test. No proposal belongs to an edit card.** The advice does not change: buy moteus, copy nothing yet.

Four faults matter most:

1. **MINCUSTOM 59.** Renaming the "42 ms" table row breaks `test_mincustom.py`. Use a note under the table.
2. **MINCUSTOM 7.** The new link `../../topics/FALSESTOP.md` is wrong inside `topics/`. It breaks the link test in `test_documents.py`. The page's present link, `FALSESTOP.md`, is right.
3. **EVIDENCE-DRIVES 112.** The 12 A is tied to the wrong cause, and the figure for a joint that holds still, about 8 A, is missing.
4. **MINCUSTOM 71 and 73.** They describe an unbuilt stop board as if it worked.

*2026-12-23. Desk review: pages, tests, code and library votes were read. Nothing was run, built or measured. Project numbers are simulation or hand sums.*

**How to read this.** "Keep" means: use the draft's words. "Reword" gives the exact words to use instead. Old texts were compared with the pages: all of them still stand, some shortened with "…". Find the text, not the line number.

## EVIDENCE-DRIVES

| Line | Verdict | Exact words, or reason |
|---|---|---|
| 57, version | **Keep** | field/SECOND 1 and 3, open/SECOND 2, CONFLICTS 15 all say 1.2.1 |
| 57, "The tool also corrects" | **Reword** | The draft loses the 20 kHz. Use: "The tool also moves an n1 from 30 to 20 kHz, and corrects the saved gate setting if nobody changed it. It skips both when you restore an old settings file. Afterwards read back `idriven_hs_ma` 200 and `idriven_ls_ma` 100." |
| 56 | **Keep** | Matches field/SECOND, "Fell", and the change log |
| 30 | **Reword** | Keep the source mark. "\| x1 \| about 0.36 A RMS, or 4.5 codes, worked out by the maker from a three-phase sum of 0.62 A. Assumes independent phases \| MV for the sum, estimate per phase [x1-noise] \|" Sum: 0.62 ÷ √3 = 0.36 A |
| 141 | **Keep** | |
| 65 | **Reword** | The new row needs its source. "\| ODrive, version not named \| about 0.25 A RMS at 8,000 readings a second, default gain \| VS, no data ([forum, 2021](https://discourse.odriverobotics.com/t/information-on-the-current-control-loop-structure/6778)). May not conflict with the row above, which gives no bandwidth \|" Use a normal link: a new `[id]` mark that is not in `library.json` breaks `test_drives.py` |
| 112 | **Reword** | See below |
| 116 to 131 | **Reword** | field/SECOND asks for this line. Add the links: "\| Controller lost in three projects, no cause confirmed. Their guesses: braking into a supply that cannot absorb it; no current limit; none given \| moteus, board mostly not named ([arm](https://github.com/rioharper/armature/issues/83), [rover](https://github.com/TrickfireRobotics/viator/issues/52), [garden robot](https://digitalhabitat.github.io/gardenbot/systems/steering-system/steering-motor-controller)) \|" |

**Line 112, exact words to add:** "These are the maker's figures at 24 V, apparently in air of about 25 °C and with the motor turning. By hand, at 37.8 V and in 40 °C air, an n1 with its 5 V fan holds about 9.6 A turning and about 8 A standing still, with the 20 A limit in our settings."

- The draft calls 11.6 A the figure "with the factory current limit". It is not. It is the current that keeps the board at 60 °C: (60 − 40) ÷ 4.1 = 4.9 W.
- With the factory limit the sum gives about 15.2 A, with the board at 68 °C ([drive heat](../heat/drive.md), finding 5).
- The standstill figure is rough. It comes from the [heat review](../followup/drive-heat-again-REVIEW.md) and is adopted in [PARAMETERS](../PARAMETERS.md) row 23.

## MARKET

| Line | Verdict | Exact words, or reason |
|---|---|---|
| 89 | **Keep** | Opened the manual, pp. 34 to 37: open or grounded means off, 200 µs is a minimum. The words go in the last cell. `market.csv` and `market.json` still say "None mentioned", so page and data then differ until someone corrects the data |
| 5 | **Reword** | Put between the two sentences, the draft makes "Five of those" unclear. Add at the end of the item instead: "By its maker's word the SOLO Pico is a thirteenth with a cut-off, but its manual does not show the circuit." |
| 10, 62 to 64, 69, 122, 155 | **Reword** | Sums right: 3.2 ÷ (9.81 × 0.4) = 0.815 kg, × 0.4² = 0.13 kg·m²; 15.2 ÷ 0.13 = 117 rad/s²; 2.07 ÷ 117 = 18 ms. Keep the note under line 72. Line 10 is read first, so add there: "The arm figure is for a compact load ([limits](#what-the-reaction-time-means))." Do not change the printed 6.9: `market/check.py` recomputes it |
| 58 | **Keep** | Agrees with the [arm count](../followup/true-arm-COUNT.md): the sign changes near 2 rad/s |
| 80 | **Reword** | "Our geared joint" is not the example joint of this page. Use: "A German accident insurers' guide also warns of one short jerk, and that a load needs a brake. At today's joint (20 pole pairs, 15:1) 180 electrical degrees is about 0.6°, by hand: 180 ÷ 20 ÷ 15." |
| 97 | **Keep** | Place it after "connect it to reset". Cards 7 and 14 only say that this line is still right |

## OPEN-HARDWARE

| Line | Verdict | Exact words, or reason |
|---|---|---|
| 74 | **Keep** | patches/SECOND 1, three votes |
| 109 | **Keep** | Replace only the second sentence. Do not count ROMOMO as an open part (openmech/SECOND) |
| 56 and 85 | **Reword** | Three files checked: all carry the GPL notice. The draft has no words for line 85. *56:* "\| VESC6_OPEN_HARDWARE board \| MIT. Three firmware files in its folder are GPL-3.0-or-later \| Keep the notice, and treat those files as GPL \|" *85, last sentence:* "The board design is MIT, in KiCad, with factory files; three firmware files beside it are GPL." |
| 55 | **Reword** | The draft drops the duty to share source. "\| VESC firmware \| GPL-3.0-or-later, plus ST driver files under ST's own terms \| If you hand out drives or firmware built from it, share the source too. We read ST's terms as in conflict with the GPL, so hand out no compiled program until that is settled. Not legal advice \|" |
| 59 | **Reword** | open/SECOND 6 leaves two ways: "Before a public fork, replace the four connector drawings with KiCad's own, checked against the data sheets, or ask SnapEDA. Publish one board version only." |
| 102 | **Keep** | 0.25 mrad × 57 h = 14 mrad, near the 13 reported. `test_openstack_path.py` needs the first four cells and "4.4 N·m". Both stay |
| 82 | **Keep** | One shop, one day, and the text says so |

## BUILDOPEN

| Line | Verdict | Exact words, or reason |
|---|---|---|
| 117 | **Keep** | 456 is in `shortages.csv`, line 364 |
| 81 | **Reword** | Keep the other cells: "\| VESC6 open hardware \| MIT; three firmware files are GPL \| Yes \| Little field history \|" |
| 143 | **Reword** | The draft drops the link, and a bought drive has no lock to repair. "None on the board. Hold reset low (`[Veto](../VETO.md)`). After release, a motion order can restart the motor in about 32 to 59 ms, by hand, unless our repaired lock is loaded" |

## FORK

| Line | Verdict | Exact words, or reason |
|---|---|---|
| 138 | **Reword** | The final verdict on bought or copied drives says "probably", medium confidence. "Stays off. Without the latch it drove again. **Not tested: a drive that has restarted. By code reading, the next motion order can start it once RUN is back, so the copy probably needs our repaired lock too**" |
| 8 | **Reword** | Added after "firmware", the draft cuts a sentence in two. Add at the end of the bullet: "A lock after a restart is probably still needed, and that is firmware." |
| 5 and 163 | **Reword** | See below |
| 104 | **Reword** | "We checked every state …" introduces the list, so the sentence cannot stand between them. Add after the list: "**Do not use a timer break as the stop.** It shorts the motor windings, and a short does not hold a load. This circuit leaves the joint limp, so close the brake too." (open/SECOND 1) |
| 207 | **Reword** | "Simplest: replace the four SnapEDA connector drawings with KiCad's own, or ask SnapEDA, and publish one board version." |

**Lines 5 and 163.** I opened the three n1 board files. On r1.1 and r1.2, R33 and R34 (2 kΩ each) share one net between pins D and E. On r1.3 they do not. So the warning is right. The c1 advice is incomplete: its AUX2 pin A may already serve an angle sensor (field/SECOND 10).

- *Line 5, add after "waits for a fresh command.":* "**Do not use AUX1 pins D and E for it on an n1 r1.1 or r1.2.** Two resistors join those pins there, so on paper neither a stop order nor an opened wire stops the motor. The start test should show it, and the reset wire still works. Ask for r1.3. On a c1 the AUX1 connector is not fitted: solder it, or use AUX2 pins A and D if no output sensor needs pin A."
- *Line 163, add at the end:* "Not on an n1 r1.1 or r1.2 (see the top)."

## MINCUSTOM

| Line | Verdict | Exact words, or reason |
|---|---|---|
| 71 | **Reword** | Add under the table: "The later [stop board](STOPBOARD.md), not built yet, is designed to see an unplugged lead while running and to close the brake. It still cannot stop that motor through the lead, and it does not see an open ground." STOPBOARD 109 says that no pin sees it |
| 73 | **Reword** | "In this design, a fault that appears during running stays hidden until the next start. The later stop board is designed to notice a broken lead at once; that is untested." |
| 7, limits | **Reword** | "Both limits assume that 1 brake in 100 fails when needed. With 1 in 1,000 the limit of 0.6 becomes 6.7. With 1 in 10 it becomes 0.03 (`[Guard](GUARD.md)`). No joint brake has been tested." |
| 7, "one of its checks" | **Reword** | Link repaired: "On the ones we now recommend, one of its checks stops healthy arms and needs `[a new limit](FALSESTOP.md)`, and two others need new limits as well." |
| 39 | **Reword** | Keep the open point about the 48-pin processor. "One seller's listing showed six pins and no pulse pin, so check the board before buying; you may have to solder to the chip. The chip must also be programmed first: as delivered, no pin carries the pulse. We have not checked that everything fits the watcher's 48-pin processor." (angle/sensors 3) |
| 41 | **Keep** | Replaces the last sentence only. The meter check stays |
| 50, 54 to 59 | **Keep** | Sums repeated: 55.7 ÷ 0.715 = 78 rad/s²; 1.9 ÷ 78 + 4 ms = 28 ms; speeds 2.2, 2.7, 2.8, 5.5 rad/s. Put it under the table and leave the rows alone: the test recomputes them |
| 59 | **Drop** | `test_mincustom.py` looks for the row "Main contactor (a large relay) alone, 42 ms" and its two numbers. Add under the table instead: "The contactor row assumes 10 ms to open. The GV24's stated maximum is 12 ms, which gives 44 ms, and 15.3 and 11.9 rad/s by hand." Sum: 259.2 × (0.015 + 0.044) = 15.3 |
| 75 | **Reword** | "Pass the limit" can be read as "are fine". "Cut together, a stuck drive can push the supply over 200 V if only its own small capacitors catch the energy, or to about 63 V by hand with 1.2 mF beside it. Both are above the 54 V limit (`[RESETSTOP.md](RESETSTOP.md)`)." |
| 112 | **Reword** | 81 A is where the *earliest* parts trip, not every part. "The lowest setting may trip falsely in hard healthy work: 173 of 200 simulated x1 machines drew more than 81 A, where the earliest parts trip (`[current check](CURRENTCHECK.md)`). So measure where the board trips first." |

## SECONDDRIVE

| Line | Verdict | Exact words, or reason |
|---|---|---|
| 140 | **Keep** | Matches OPEN-HARDWARE 85 and BUILDOPEN 52 |
| 142 | **Keep** | open/SECOND 6. `NOTICE.md:14` still allows handing it out and needs the same change |
| 81 to 87 | **Keep** | Checked: `timeout.c` names 12 and 33.17 ms. A search of `vendor/moteus/fw` for the chip's two watchdogs finds nothing |
| 115 | **Keep** | Agrees with orders/SECOND 1 and with card 16 |

## Tests that read these pages

Read, not run.

| Page | What a test needs | Effect of the texts above |
|---|---|---|
| EVIDENCE-DRIVES | Every `[id]` mark is in `library.json`, and every id is on the page | None, with normal links |
| MARKET | The product and "unknown" counts, "about 15 µs, or 61 µs with the worst leakage", no "18 µs" | None. "18 ms" is another string |
| OPEN-HARDWARE | Price ladder rows, the first cells of the gearbox rows, working links | None |
| BUILDOPEN | Price rows and "not a confidence range" | None |
| FORK | Some voltages and "of 48" counts | None |
| MINCUSTOM | The speed table, scores, `studies/watcher` before the first section heading, "9 to 65 ms" | **Two drafts would fail:** lines 59 and 7 |
| SECONDDRIVE | No test found that names it, except the link test | None |

`test_documents.py` also checks every local link in all seven pages.

## Edit cards

**No card in [guide/apply](../guide/apply/README.md) edits any of these seven pages.** Cards 7 and 14 mention MARKET 97 only to say that it is still right.

## Not checked

- Web pages, shop stock, the insurers' guide, the ROMOMO report and ST's licence text. For these I compared the draft with the library only.
- The draft's list of "claims that still stand".
- Whether the tests pass today.
