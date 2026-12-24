# Review of "contactor-choice"

Written 2026-12-23. An attack on [contactor-choice](contactor-choice.md). Reading and hand arithmetic only. Nothing was built, run or measured.

## The verdict

**The ratings are copied correctly, but the first choice does not follow from them.**

1. **SGX250 fails one of the page's own duties.** The page asks for a break of 1,230 A, up to 1,420 A, for a stop order during a fault. SGX250 prints 1,200 A. The margins are 0.98 and 0.85, and the page says a margin below 1 is a fail. The candidate table compares only with the easier 1,040 A.
2. **For the pack we actually describe, GV24 covers more than SGX250.** Eight P42A strings give about 2,850 A. GV24 survives that closed (4,000 A) and can break it in its good direction (3,000 A at 400 V). SGX250 survives it closed but breaks only 1,200 A.
3. **The price may belong to a different version from the ratings.** One distributor page names the 94 EUR part number "750V/250A". It gives the word "bidirectional" only to another number, SGX251CAB. The coil figures differ too.
4. **"More margin: GTM400" contradicts the page's table.** GTM400 gets 0.87 on breaking there, a fail. Only GTM500 passes, and it fails the 1,420 A duty as well.

**Change the advice to:** choose the pack first. Keep GV24 as the candidate for eight P42A strings, mounted so that battery current flows A1 to A2. Study SGX250 only if the pack can exceed 4,000 A, and only after the maker confirms the exact part number. Buy nothing yet.

## Sums redone

| Sum | Our result | Verdict |
|---|---|---|
| A, 5 mΩ and 1 µH | 15,100 / 11,431 = 1.321. At x = 2.69 the bracket is 1.324. 0.54 ms, 7.05 kA | Correct |
| A, 3.5 µH | 15,100 / 40,007 = 0.377, x = 1.425. 1.0 ms, 5.74 kA | Correct |
| A, JJN-100 | 3,844 / 11,431 = 0.336, x = 1.35. 0.27 ms, 5.6 kA | Correct |
| B, curve reading | We read 1,230 A at 10 ms, about 900 A at 30 ms, about 780 A at 100 ms | Agrees |
| B, applied to SGX250 | 1,200 / 1,230 = 0.98 and 1,200 / 1,420 = 0.85 | **Missing from the table** |
| C, driving voltage | 3.4, 16.7 and 29.5 V | Correct |
| D, capacitor surge | 31 J, 4.5 kA, 0.3 ms, 3,100 A²s | Correct, but 10 mΩ is a guess |
| E, electronic switch | 640 A and 0.2 J at 1 µH. 450 + 1,890 = 2,340 A at 0.1 µH | Correct |
| Energy check | 320,000 / 45,300 = 7.1 | Correct |

**An independent check of sum A.** Eaton 1025 p. 4 prints a let-through chart, which the page did not use. We read about 5 kA peak for a 200 A fuse at 7,560 A RMS of alternating current. That current rises at about 7,560 × 1.414 × 377 = 4.0 A/µs. For a straight ramp, I²t = I³ / (3 × slope) = 5,000³ / 12.1 million = about 10,000 A²s. Putting 10,000 into sum A still gives about 6.7 kA. So the 7 kA result holds, slightly on the cautious side. The chart is for AC and was read by eye.

## Where the 7.6 kA comes from

- 7.6 kA needs a 5 mΩ loop. That is an assumed "stiff pack", not a pack we have chosen.
- With the project's own formula, 90 mΩ / strings + 2 mΩ = 5 mΩ gives **30 strings of P42A**, or 270 cells. At 70 g a cell, as in battery-current (460 cells, 32 kg), that is about 19 kg.
- Another cell type could be stiffer at a lower weight. We did not check one.
- So the page's title leads with a case that the current pack cannot reach.

**The real comparison, eight strings, 2,850 A:**

| Part | Closed | Break, if contacts open during the short |
|---|---:|---:|
| GV24, A1 to A2 | 4,000 / 2,850 = 1.40 | 3,000 / 2,850 = **1.05** |
| GXV611, A1 to A2 | 1.75 | 3,200 / 2,850 = **1.12** |
| GVB35, either way | 1.40 | 2,000 / 2,850 = 0.70 |
| SGX250, either way | 2.81 | 1,200 / 2,850 = **0.42** |
| GTM500, either way | 2.81 | 0.42 |

The page says one hole "remains with every part". That is true at 7.6 kA. At eight strings GV24 and GXV611 close it on paper, with thin margins. Ten strings (3,440 A) are over GV24's break rating.

## Verdict per finding

**1. SGX250: ratings confirmed, recommendation rejected, part number unsettled.**
- *Confirmed* in the maker's sheet, pp. 1 and 2: 8,000 A for up to 5 ms once, 1,200 A at 1,000 V once, 10 ms release, 3 W, 370 g.
- *Part number problem.* That sheet is for the "SGX250 Aux series". Its order code allows "X = None" for the auxiliary contact, so SGX251CXX is a valid code there.
- *But* a [distributor's series page](https://www.digikey.com.au/en/product-highlight/s/sensata-gigavac/sgx-series-square-ceramic-sealed-contactors) calls SGX251CXX a "750V/250A" contactor. It calls SGX251CAB "Bidirectional" and shows none in stock.
- The page noticed the coil conflict (6 W against 3 W) but treated it as a power-supply question. It may be a sign of two versions. We could not open the other sheet, so this is **unresolved, not proven**.
- *Conflicting break figure.* Sensata's [2026 portfolio brochure](https://www.tti.com/content/dam/tti-commons/supplier/sensata/doc/sensata-contactor-portfolio-brochure-ap.pdf) gives SGX250 2.5 kA at 400 V and 2 kA at 800 V. It also says there are "fully bi-directional versions", which implies that others are not. If 2.5 kA applies to the bidirectional part, objection 1 falls. Ask.
- *Confidence:* high for the sheet, low that the 94 EUR part carries all those ratings.

**2. GTM400 and GTM500: figures confirmed, headline wrong.**
- Both sheets print 8 kA for 5 ms and 10 kA for 1 ms. Both release in 12 ms at most, not the 10 ms used in sum B. The effect on takeover is small.
- GTM400 breaks 900 A at 1,000 V ten times. Against 1,040 A it fails. Remove it from the "more margin" line.

**3. GV family: confirmed.**
- GV24: 4,000 A for 20 ms, 3,000 A at 400 V once, 900 A at 800 V, 12 ms.
- GVB35: 4,000 A for 20 ms, ±2,000 A at 400 V, ±500 A at 1,000 V.
- The headline "does not cover 7.6 kA" is right. It should add that GV24 fits the eight-string pack better than the new first choice.

**4. Polarity: confirmed.**
- The GXV611 and GV24 notes say A1 to A2. The GX14, GX16 and GX110 notes say A2 to A1. The marking trap is real.
- We did not reopen the Littelfuse paper or the distributor's note.

**5. Mild backwards break: accepted as an estimate, and it weakens the page's own choice.**
- If the backwards break is only 139 A at 3 to 17 V, a bidirectional part is a comfort, not a need. The strong duty is forward, where GV24 is best.
- GV24's sheet gives no reverse figure and says to ask the maker. That question stays open.

**6. Levitation: plausible, no number.** We found no threshold either.

**7. "Only two open-type contactors print a rating near our voltage": wrong.**
- The page's own source list has a third, Schaltbau C110B, at 1,300 A and 48 V.
- The SW200 sheet also lists SW200N, 1,500 A at 48 V.
- *Missed:* the C310 catalogue says 3,000 A can flow for one second without the contacts welding. That is a stronger promise than SGX250's "no smoke, no fire". Against 2,850 A the margin is 1.05. Its 800 A break limit still rules it out as proposed.

**8. Pyrotechnic switch: confirmed.** PSS-1: 110 V, 8,500 A, 3.5 µH, under 3 ms, 120 J. STPS500: not used, because its sheet is marked confidential. The energy sums are right (29 J and 100 J).

**9. Electronic switch: the most useful evidence was missed.**
- The Infineon guide, section 4.3, p. 42, shows a **real short-circuit test**. The trip was set to 413 A, turn-off took roughly 4 µs, and the current peaked at 440 A.
- The page says it only searched that guide, and it reports the 389 A trip but not this test.
- *Limits:* it is one evaluation board, with the cable of that test. It is not a rating. A lower inductance would give a higher peak.
- It supports sum E's method and its 5 µs assumption. "No buyable module with a published rating" still stands as "not found".

**10. Prices: first one confirmed, 94.03 EUR, 8 in stock, 12 weeks.** See finding 1 for what that part is. We did not open the others.

**MX15 direction:** the page says "Not clear". The sheet, p. 1, says "Installation: Not direction sensitive". That may mean mounting angle or current direction, so "not clear" is fair, but the wording should be quoted.

## What to fix

| Place | Fix |
|---|---|
| Title and first lines | Lead with the pack choice. 7.6 kA is an assumed 5 mΩ |
| "First choice" | GV24 for eight strings. SGX250 only above 4,000 A |
| Candidate table | Add a column against 1,420 A |
| "More margin" line | Delete GTM400 |
| Fault table | Add 1,230 to 1,420 A, where SGX250 is over its limit |
| Finding 7 | Three or more parts, not two. Add the no-weld statement |
| Finding 9 | Add the 440 A test |
| MX15 row | Quote the sheet's wording |

**Two questions to add for the maker:**
1. Is SGX251CXX bidirectional, and which sheet covers it?
2. Which SGX250 version breaks 2.5 kA at 400 V?

## Experiment card

| Question | Why it matters | Method | Expected by hand | Would change our minds | Load | Priority |
|---|---|---|---|---|---|---|
| Which contactor covers every opening moment for 4 to 12 strings? | A stop order can come at any time in a fault | Circuit model with the fuse's I²t. Open the contacts at every instant from 0 to 30 ms. Compare the current with each printed break limit | GV24 covers up to about 8 strings, SGX250 only up to about 3 | GV24 over 3,000 A at eight strings | Light | 1 |

*Hand figure for the card:* 1,200 A needs 37.8 / 1,200 = 31.5 mΩ, so 90 / 29.5 = 3 strings. 3,000 A needs 12.6 mΩ, so 90 / 10.6 = 8.5 strings.

## What we could not check

- Sensata's own site and one shop refused us, and two sites did not answer. The separate SGX250 sheet stays unread.
- We found no published measurement of a short on a 9 or 10 cell pack, in one search.
- No sheet we opened gives a break figure at 40 to 60 V for SGX250, GTM or GV24. Using their higher-voltage figures is reasoning, not a rating.
- Average fuse curves have a spread that Eaton does not print here. The page's 15% covers reading error only.
