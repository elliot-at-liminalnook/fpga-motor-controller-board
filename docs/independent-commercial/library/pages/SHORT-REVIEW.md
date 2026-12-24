# Review of the drafted corrections for SHORT, REGEN, SUPPLY and FALSESTOP

**Of 30 proposed rows, 14 can go in as written and 16 need the words below. None should be dropped.** Two of the drafts contain links that would break an existing test. One arm-current sum counts one heavy shoulder motor where the newest vote has two.

*2026-12-23. Review of [SHORT.md](SHORT.md). Reading and hand sums only; no test was run. Project numbers are simulation or estimates.*

**How to use this page.** "Keep" means: use the draft's words. "Reword" means: use the words here instead. Find the old text, not the line number. The old texts still stand in the pages, though the draft shortens or paraphrases several of them (SHORT 113, 114, 138; REGEN 35, 41, 96–103; SUPPLY 53, 168), so copy the old words from the page. One is misplaced: FALSESTOP 155 does not hold the sentence quoted for it (line 120 does).

## Three things to fix first

1. **Broken links.** The drafts for SUPPLY 115 and FALSESTOP 25 use paths that work from this folder, not from `topics/`. `test_documents.py` checks every local link in `topics/`. The right paths are `../ARCHITECTURE.md` and `FAULTTREE.md`.
2. **"77 A" must stay on SHORT.** `test_short.py` looks for "77 A", "23 A" and "7.6 kA" in the page. The words below keep all three.
3. **Only one edit card touches these four pages.** [Card 4](../guide/apply/win-04.md), edit F, owns SHORT line 151 (main fuse). Leave that line to it. Card 6 says that REGEN 7, 10 and 11 need no edit; the changes below do not contradict it, because "75 to 80%" and the "not priced" sentence stay.

## SHORT.md

| Line | Verdict | Exact words, or reason |
|---|---|---|
| 138 | **Reword** | The sum is right: 16.2 V × 0.10 ÷ 2.718 = 0.6 V. "Draws" is too strong for what I read: TI's text describes filters there and suggests leaving places for them. Use: "**A small filter, 10 Ω and 0.1 µF, helps the supply pin.** TI also describes filters for the current-sense pins (SLUSEE5E pp. 37–39), but against noise, not for this limit. If the two sense filters differ by 10%, a jump could put about 0.6 V between pins that allow 0.3 V, by hand. So filters are not a proven cure. Simulate another driver chip before this board is drawn." |
| 113 | **Reword** | The draft is not a table row. Use: `\| Heavy, two joints \| 82 A at the 15:1 gear, by hand (77 A at 14:1) \| 140 to 180 A \| JJN-60 \| 3.0 times \|`. Sum repeated: (808 + 151) W × 2 ÷ 0.95 ÷ 24.8 V = 81.4 A; three votes say 82. Leave the eight-cell figure out until the page changes its battery. STOPBOARD line 228 repeats 77 A: change both together |
| 121 | **Keep** | 82² × 0.2 = 1,345 A²s; ÷ 11,574 = 11.6% |
| 114 | **Reword** | The [cost vote](../cost/SECOND.md), change 2, puts the heavy motor at shoulder pitch **and** roll, so two per arm. By hand at 14:1: 2 × 5.85 + 2 × 21.2 = 54 A, not 39. Keep 23 A in the table. Below the table add: "With an x1 and M8325s at both lifting joints of the shoulder, the draw at the same load stays near 23 A. With both at their 60 A limit it could reach about 54 A, by hand. The fuse carries 130 A for 0.1 s, 2.4 times that. Recheck the fuse for longer pushes." |
| 120 | **Reword** | The sums are right, but they are for one resistor at the maker's upper limit. The 0.25 mΩ heavy branch is planned as two side by side, which halves it. Use: "From resistance alone it is 0.20 V, and 0.17 V on the heavy branch. The resistor's own inductance adds to that. The maker promises only less than 2 or 3 nH, by size. At those limits one resistor adds 0.15 to 0.23 V with 0.5 µH of wire, and 0.8 to 1.1 V with 0.1 µH. Two side by side add half. Our model leaves this out, so the 0.3 V limit is not shown to hold." Keep the sentence about the higher trip that follows |
| 109 | **Reword** | "A jumping robot" is not what the [count](../followup/battery-current-COUNT.md) says. Use: "A battery with 45 mΩ of total resistance, our guess, gives 840 A into a short. Cell data suggest about 1,250 A for a small high-power pack (600 to 2,500 A). Eight strings of cells side by side, needed only if eight heavy joints must peak together, could give about 2,850 A. All are estimates." Keep the WATCHER and 7.6 kA sentences |
| 124 | **Keep** | 3,000 A at 400 V, one cycle, and the A1-to-A2 note were opened in the maker's sheet. Keep the GV21 sentence after it |
| 97 | **Reword** | "Still on hold" is older than Revision E's own words. Add: "Its later `[gate page](../../rev-e/GATES.md)` keeps the LMG1205 driver only as a conditional challenger." |
| 93 | **Keep** | Stored runs give 35.3 to 44.0 µs |
| 172 | **Keep** | Three of three votes confirm the 6.1 to 6.8 V lockout ([count](../followup/shorted-drive-COUNT.md), row 6). Better still, end with: "It could switch the x1 off sooner than our 35 µs." |
| 122 | **Keep** | By the curve readings in [fuses](../battery/fuses.md), the lines cross near 10 s and 15 s |

Lines 93 and 172 are one row in the draft.

## REGEN.md

| Line | Verdict | Exact words, or reason |
|---|---|---|
| 16 | **Keep** | 4.72 × 180 = 850 W, less 146 W = 704 W. Two votes. Keep the next sentence on the 1.0 Ω clamp |
| 5 | **Reword** | The project now has one agreed wording: plan on eight, buy none ([conflicts](../CONFLICTS.md), drafts to correct, item 2). Add: "A later review voted two to one to plan on eight cells at 15:1, held to 10 rad/s. It is about 60% sure, because the leg speed we really need is unknown. Buy no pack yet." |
| 9 | **Reword** | The numbers are right (11.20 ÷ 10.78 = 1.04). The condition is missing. Replace only the last sentence of the line: "At 15:1 with a nearly empty battery, 8 cells have about 4% of voltage to spare on a bad day at 10 rad/s, by hand. At 12 rad/s they fall 10% short. Motor heat at rest is not shown to pass a bad day with either count." Keep "Do not buy a 9-cell pack yet": a test needs it |
| 10 | **Reword** | Three votes add that charging less is not enough. Use: "**On 8 or 9 cells, stop charging at 75 to 80%** if the battery is to count as protection. That is not enough alone: limit braking too. Cold, heat and the pack's own current limit can still block charging, so treat a refusal as normal." |
| 11 | **Reword** | The draft drops the word "estimate" and the link. Use: "**A lithium pack can start a fire.** By estimate a short draws about 600 to 2,500 A from a small pack, and 7.6 kA from a stiff one ([Short](SHORT.md#fuse-and-switch-for-each-branch)). Overcharge, defects, heat and water can start a fire too, and a fuse does not stop those." Keep the "not priced" sentence |
| 96–103 | **Keep** | Rises scaled by 1.088: 80 → 87 °C and 57 → 62 °C. Put it after line 103. It agrees with the battery verdict's advice to plan sixteen diodes per drive |
| 35, 41 | **Keep** | Checked: V × (V − 61.8) ÷ 2.62 Ω = 704 W gives 83.8 V. The diode's 57.6 to 61.8 V and 81.2 V were opened in the Vishay sheet, the transistor's 80 V in the onsemi sheet |
| 72 | **Keep** | 9.96 V ÷ 44.8 mΩ = 222 A. The inductance behind 44.8 mΩ was not reopened |
| 124 | **Keep** | 1.65 J gives 224 V on 68 µF and 63 V on 1.27 mF, starting at 37.8 V |
| 156 | **Keep** | onsemi sheet p. 1: 80 V |

## SUPPLY.md

| Line | Verdict | Exact words, or reason |
|---|---|---|
| 22 | **Keep** | The maker's README, read again through a page tool: MIT, 3.0.0 is the last open version, later ones are closed. That the hardware folder has no board source rests on [drives](../open/drives.md) |
| 38 | **Reword** | "1.1 or newer" is the maker's wording, but our [field count](../field/SECOND.md) voted 3 of 3 for nothing below 1.1.2 on an n1, and nothing older than 1.2.1 in general. Use: "It published the cause and says it emailed n1 buyers of the past year about refunds or replacements for boards with that damage. The damage was mostly at 36 V or more with poor motor-wire solder. Newer firmware fixes the setting: load 1.2.1 or later." |
| 5, 53, 168 | **Reword** | One text cannot fit three places. **Line 5**, last sentence: "We do not know its chip stock. Undated copies of its shop listed 220 or 486 x1, 137 n1 and 2,530 c1, but some of the same pages also said 'Sold out'." **Line 53**, replace "We have no 2026 reading for the c1 or x1, and none at all for the new r5.": "For the c1 and x1 we have only undated copies, which conflict. We have none for the new r5." **Line 168**: "We read no live mjbots stock page, and the undated copies conflict. Look at the live page before ordering." |
| 3 | **Reword** | Right, but without the repayment it sounds like a reason to build. Use: "Against the project's card as costed it stays cheaper at any volume, unless every motor needs its own protection. Even then our card needs roughly 460 robots to repay its engineering." |
| 115 | **Reword** | Broken link, and the next sentence would contradict it. Replace the first sentence and the start of the second: "The project's card as costed is about $2,500 dearer per robot than moteus with less protection, so there it never pays on price. If both protect every motor, custom is about $560 cheaper for one robot, and needs roughly 460 robots to repay its extra engineering (`[architecture study](../ARCHITECTURE.md)`). Without that protection, only an imagined lean version saves money:". Leave the rest of the line alone: `test_supply.py` reads the $369 sentence |

Lines 3 and 115 are one row in the draft.

## FALSESTOP.md

| Line | Verdict | Exact words, or reason |
|---|---|---|
| 9 | **Keep** | The [test review](../tests/guards-REVIEW.md) agrees |
| 77 | **Keep**, one addition | Opened: MA600 Rev. 1.0 p. 7 gives 0.6° and 0.1° at most and 0.0045° per °C at most, from −40 to +85 °C; AS5047P p. 9 gives 0.8°. The MA600 sheet says "proprietary", not confidential. Add "at a 45 mT magnet field" after "0.6° at most" |
| 120, 155 | **Reword** | The sum is right: 10 × 450 × 50 µs + 0.02 = 0.245 rad. **Line 120**, after "in a row": ", each wrong by more than about 0.25 rad at the heavy joint's motor shaft". **Line 155**, after "39% reach ten": ". On the heavy joint they count only if each is wrong by more than about 0.25 rad. Smaller errors are left to other checks". Do not write "needs ten in a row": `test_guardpack.py` guards against that old claim |
| 122 | **Keep** | Program: 230 µs. Three votes: 0.44 to 0.55 ms |
| 25 | **Reword** | Broken link. 0.632 × 6 = 3.8. Use: "**The mark:** 0.632 false stops per branch in 500 hours, from the `[fault tree](FAULTTREE.md)`. There, dropped loads cancel the harm that a watcher prevents. It equals 3.8 per 24-joint robot, so it is not a comfort target." |
| 142 | **Reword** | The planned channel no longer uses the INA240, and three votes now ask for a matched divider pair ([count](../evboard/SECOND.md), change 3). Add: "The channel now planned has a voltage divider behind the sensor. With two unmatched resistors it could add up to 1.7 mA/°C, by hand. Then the lead over moteus's typical value is about 10 times, not 40. Reviewers ask for a drift-matched pair." Sum: 10 µV ÷ 0.5 mΩ = 20 mA/°C, against 0.2 + 1.7 = 1.9 |

## Voted changes that the draft leaves out

| Vote | Page it names | Missing words |
|---|---|---|
| [Battery current](../followup/battery-current-COUNT.md), change 3 (3 votes) | SHORT | Never pair a pack of four strings with a JJN-200 fuse |
| [Shorted drive](../followup/shorted-drive-COUNT.md), row 5 (3 votes) | SHORT | Check the real wiring between joints on one branch |
| [Cost](../cost/SECOND.md), change 7 (3 votes) | SHORT | Ask Sensata about the GV241CAB contactor before relying on it |
| [Stop boards](../stopboards/SECOND.md), change 4 (2 votes) | LATEST 103, ARCHITECTURE 139 | The same filter sentence stands there and needs the same correction |

## What this review does not cover

- **No test was run.** "Would break" and "is safe" come from reading `test_documents`, `test_short`, `test_supply`, `test_falsestop`, `test_guardpack`, `test_first_steps` and `test_regen`.
- **Not reopened:** Bourns, Molicel, Eaton and TI DRV8353 sheets, the shop copies, and the schematics that name the angle chips. For those I rely on the library pages.
- **The draft's list of "checked claims that still stand"** was not checked again, except line 151.
- **Rule slip:** one of my commands also started `python3 --version` in the background. It read no file and ran no script. The rules forbid it, so it is recorded here.
