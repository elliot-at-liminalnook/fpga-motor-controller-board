# Review of the drafted corrections for PROTECTION, ARCHITECTURE, FAULTTREE, NEEDS and RECOVER

**Do not apply [the draft](PROTECTION.md) as it stands. Of its 55 rows, 33 can go in, 19 need other words, 2 should be dropped and 1 belongs to [edit card 3](../guide/apply/win-03.md).** By reading, seven rows would make an existing test fail. Four would bring back something that the votes or reviews had rejected.

*2026-12-23. Reading and hand sums only. No test was run and no page was edited. Joint numbers are our simulation or estimates. Nothing was built or measured.*

## What matters most

1. **Three links are wrong.** The texts for PROTECTION 143, ARCHITECTURE 85 and ARCHITECTURE 119 use `../../topics/`. From the main folder the path is `topics/`. The link test in `test_documents.py` would fail.
2. **PROTECTION 7 loses words that a test needs.** `test_faults_report.py` looks for "takes 26°" and "would take 12°". The second is gone in the draft.
3. **NEEDS 146 and 150 are rows of a generated table.** Three drafted rows add words there. `test_needs.py` compares them with `studies/needs/proposed.tsv` and forbids the word "moteus" in that file. The additions must go below the table.
4. **NEEDS 5 brings back "14 ms".** That change fell, 2 votes against ([arm count](../followup/true-arm-COUNT.md)).
5. **RECOVER 399 asks for "at least 17 N·m" at the shoulder.** The votes say 28 only to break even when hot. Card 3 has the text to use.
6. **ARCHITECTURE 155 relies on the 20 ms check for a stuck clamp.** [Conflict 4](../CONFLICTS.md) says that this check also trips on a clamp that works.
7. **The draft misses one contradiction:** PROTECTION 77 orders a supply cut after every reset. See [Missing rows](#missing-rows).

**How to read the tables.** *Keep*: apply the draft's words. *Reword*: use the words given here. *Drop*: leave the page as it is. Every old text checked still stands in its page. Some of the draft's quotes leave out links or join two sentences, so search for a short piece.

## PROTECTION.md

| Line | Verdict | Reason, or exact words |
|---|---|---|
| 5 | Keep | Sums agree: 48 to 51° against 26° is 1.8 to 2 times; 66 to 77° against 40° is 1.6 to 1.9 |
| 7, both rows | **Reword, as one edit** | The two rows change the same sentence, so the second no longer finds its old text. Words below |
| 9 | **Reword** | "the same perfect cut takes 40° with the light load simulated here. With a real weight 0.4 m out it takes about 65 to 77°, by hand." |
| 13 | Keep | "About ten times" follows from the tree for the reset lead. For the card it is rougher, because a card drops several joints at once |
| 29 to 140, tables | Keep | Put the sentence below the table, after an empty line. A test compares every table row |
| 65 | Keep | (17.28 − 0.41) ÷ 0.72 = 23.4 rad/s². "76 rad/s²" must stay, a test needs it |
| 76 | Keep | Agrees with conflict 6 |
| 85, 86, 89, 213 | **Drop** | The surge diode got no vote for a change ([field count](../field/SECOND.md), item 13): "reset first, cut later" already covers it |
| 105, 229 | Keep | [IMAGE](../../topics/IMAGE.md) says 1.96 ms, 20 tries per board, 7 bytes |
| 143 | **Reword** | Only the link: `[current check](topics/CURRENTCHECK.md)`. The times are right |
| 156 | **Reword** | "Notices a silent host, **only in position mode and 'stay within bounds'**. Never use current, voltage, PWM or zero-velocity mode on a joint, nor a position order with its time-out switched off." The last case is in the [patch count](../patches/SECOND.md), item 6 |
| 157 | Keep | Code opened: the time-out passes zero extra torque and goes on from the ordered path |
| 198 | Keep | 3 votes ([brake count](../brakes/SECOND.md)) |
| 203, 212 | Keep | |

**Line 7, whole paragraph:**

> **The brake sets that distance, not the electronics.** By hand, for the light load simulated here, even a perfect cut with a brake that grips after 20 ms takes 26°. A brake that gripped at once would take 12°. We expect the brake on our `[stop board](topics/STOPBOARD.md)` to need 24 to 32 ms, which gives 30 to 36°. That is not a limit, so 45 ms should be simulated too. **With a real weight 0.4 m out, the same three sums give about 50°, 37° and 50 to 58°.** Custom motor electronics would not change this.

## ARCHITECTURE.md

| Line | Verdict | Reason, or exact words |
|---|---|---|
| 44 | Keep | 165 + 32 = 197 and 175 + 32 = 207. The draft's reason is dated: with four x1 at the shoulders a robot needs twelve, so it reaches the ten-board price |
| 48 | Keep | Upheld in the [field review](../field/REVIEW.md), item 11 |
| 85 | **Reword** | "**With the motors `[Package](topics/PACKAGE.md)` chose and the 15:1 gear we start with, two heavy joints can peak at about 82 A on an empty battery, by hand. That is above this card's 60 A target** (`[short circuits](topics/SHORT.md)`)." |
| 93 | Keep | 2 votes |
| 98 to 113 | Keep | Sums repeated: 24 ms gives 69 and 82°, 32 ms gives 73 and 88°. Do not touch the table rows, a test compares them |
| 119, landing | **Reword** | Only the link: `[landing test](topics/REVENEW.md)`. The figures match that page. Leave "4 × 14 × 0.9 = 50.4 N·m" alone, a test needs it |
| 119, Protection | Keep | |
| 124 | Keep | 2 votes ([switch count](../switch/SECOND.md), item 8) |
| 127 | **Drop** | True, but the field count calls the pin check "right, but not a change" |
| 129, 145 | **Reword** | The draft's sentence does not fit line 145. 129: "A contactor needs up to 12 ms (Sensata GV24) or 20 ms (Omron G9EN-1)." 145: "The contactor may take up to 12 or 20 ms to open, depending on the type, instead of 1 µs." |
| 139 | Keep | Put the link to SHORT after the first sentence. TI's sheet does name capacitors on the sense pins |
| 155 | **Reword** | "Open the main contactor and switch the drain resistor off. A thermal cut-out on the resistor is too slow to count, and a fuse there is unproven. The board's 20 ms check is not usable yet, because it also trips on a clamp that works" |
| 161 | Keep | |
| 212 | **Reword** | The draft puts bold inside bold. Replace the whole bold sentence: "**Before an n1 runs at this voltage, use `moteus_tool` to load firmware 1.2.1 or newer, never anything older than 1.1.2.** Joints with our stop and health wires need our patched build instead. Ask for board r1.3, and shade it from light without blocking its fan." |
| 215 | Keep | 3 votes ([standards count](../standards/SECOND.md)) |

## topics/FAULTTREE.md

| Line | Verdict | Reason, or exact words |
|---|---|---|
| 5, 7, 59 | Keep | See PROTECTION 13 |
| 48 | **Reword** | Insert directly after "only when it controls position.": "The same goes for its command time-out: in current mode a moteus as delivered does not notice a dead robot computer." At the end of the line "the same" would point at the wrong thing. Do not split "from 0.054 to 0.052. In current mode it stays at 0.058", a test needs it |
| 74 to 101 | Keep | |
| 84 | Keep | |
| 89 | Keep | |
| 139 | **Reword** | The draft gives a distance without the force. The [standards review](../standards/REVIEW.md) corrected that. Use: "Do not count on any stop path here to protect a finger already in a closing gap. The best row still moves the hand 18 mm. By hand, a 15 mm finger is squeezed into the range where injury becomes possible after about 10 mm, if the force is high enough. No safe force is known." |

18 mm is 2.6° × 0.4 m, on a level joint. 10 mm is 0.65 × 15 mm.

## topics/NEEDS.md

| Line | Verdict | Reason, or exact words |
|---|---|---|
| 5, 146, 151, 172 | **Reword** | Leave out 14 ms. Add at line 5: "Both use a load of 0.2 kg·m². Keep 8.7 ms: a real arm allows more time only from rest." Add at line 172: "R01's time counts until the torque ends. R02 covers the way to standstill." Do not edit rows 146 and 151 |
| 7 | **Reword** | The draft's last sentence repeats the page's next one. Use: "Package's check passed 14:1 to 15:1 on a bad day, but left out the motor's own drag. By hand no ratio has margin to rely on there." |
| 23 | Keep | 4,344 to 4,415 cycles against 4,250, by hand ([patch review](../patches/REVIEW.md)) |
| 33 | Keep | 0.33 µV·s ÷ 0.8 V = 412 ns |
| 55 | Keep | 3 votes for the 16 mm. The 9 and 12 mm are right, because the model's 0.2 already contains the rotor. Card 5 mentions 10 and 13 but edits nothing here |
| 80 | Keep | |
| 138 | Keep | Add "by code reading" after "still obeys streaming orders" |
| 146 | **Reword** | Not in the row. Add at line 172: "**R01 is not met by our present moteus patch:** after a reset through the pin, the drive obeys orders that are still streaming." |
| 150 | **Reword** | Not in the row. Add at line 172: "**R05 on moteus** rules out current, zero-velocity, PWM and voltage mode, and a position order that switches its time-out off." |

## topics/RECOVER.md

| Line | Verdict | Reason, or exact words |
|---|---|---|
| 38, 238 to 243 | **Reword** | True, but the board can act even sooner. Words below |
| 212, 249 to 251, 351 to 364 | **Reword** | The [code review](../code-studies/robotpack-REVIEW.md) says that the direction of the error is unknown. Replace "so the comparison may flatter the path" with "and we do not know which way that moves the counts". Put the text **after** the `<!-- end -->` marks: `report.py fill` rewrites what stands between them |
| 238, 241 | Keep | 24.4 ÷ 400 = 0.061 rad = 3.5° |
| 34, 401 | Keep | The review gives 4% against the package's rule |
| 13 | Keep | |
| 266, 267 | **Reword** | Change one sentence: "Set the zero again when the drive is warm, **with the brake closed**, because that switches the motor off." The sum is right: 10 µV/°C ÷ 0.5 mΩ = 20 mA/°C, and × 40 °C = 0.8 A |
| 399 | **Leave to card 3, edit C1** | Drop the draft's "at least 17 N·m". It is cold, without the 1.3 margin. 19.8 × 1.3 ÷ 0.7 = 37 |
| 409 | Keep | It rightly gives no size for the slip |
| 410 | Keep | |
| after 418 | Keep | `runs.py` opened: 1.5, 1 and 0.3 s |

**Text to add after line 243:**

> **This path does not work with our present stop board,** by code reading. When the drive's time-out acts, its health wire goes quiet. The board then orders the brake closed after about 0.23 ms and resets the drive about 3 ms later. If the board still hears the computer's questions but no answers, it closes the brake sooner, after about 8 ms of silence. A 20 ms permission, if legs use one, would also end the path early. The board, the health wire or the path must change, and the whole must be run again before anyone uses it.

Sources: `fw/decide.h` 13, 71 and 91 to 92; `fw/stopboard.c` 129 and 203; the health wire patch, `kHealthy`; [permission count](../followup/permission-time-COUNT.md). Confidence: high for each rule, medium for the whole chain, which nobody has run.

## Missing rows

**1. PROTECTION 77: "Cut the supply 3 ms after the reset."** The draft lists it as still standing. The *order* stands: never before the reset, never together. A cut after *every* reset does not. [Conflict 3](../CONFLICTS.md) and the [switch verdict](../debates/switch-per-FINAL.md) want no early cut. Add:

> This is the earliest moment, not an order to cut after every reset. On a robot, an early cut also takes power from healthy neighbours. A short opens the branch at once. When to cut otherwise is not decided.

ARCHITECTURE 120 and 156 need the same note.

**2. PROTECTION 150.** The [permission count](../followup/permission-time-COUNT.md) (3 votes) wants the reason named. Replace "because 20 ms stopped healthy arms when the computer paused" with "because with 20 ms, a pause of 20 ms that we planted stopped healthy arms".

**3. ARCHITECTURE 131.** "Use 0.5 Ω or two branches" is settled: two branches, 3 votes. Replace with: "Do not put a leg's four heavy joints on one branch. Give each leg two: the three hip joints, and knee with ankle".

## What this review does not cover

- **No test was run.** I read the tests that open these five pages. A test that finds a page in another way could have been missed.
- **Repeated by hand:** the travel sums and the small sums shown. I did not repeat the 82 A, which rests on three votes.
- **Not opened:** the shop pages, the Vishay sheet, the firmware release notes and the finger studies. For these I rely on the library's reviews.
- **Eight cells instead of nine** would change every 37.8 V figure and raise the currents. Nobody has worked that out for these pages.
- **None of these texts makes a joint safe to stand near.**
