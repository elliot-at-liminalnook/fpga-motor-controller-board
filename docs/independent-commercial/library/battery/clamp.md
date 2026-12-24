# The clamp: 1.0 Ω at 40.8 V holds up by hand, but no resistor was ever chosen, and one common 1 Ω, 50 W part is rated for only 17 J

**Name the resistor by its joules at 1 Ω, never by its watts.** Our smallest design stop puts 26.8 J into the resistor. Our worst sharing case puts 154 J into it. Two 50 W, 1 Ω parts differ by about eight times: Vishay's RHA050 is listed at 17.4 J, and TE's HSA50 reads about 140 J on its maker's graph. The first fails every case we have. A 100 W part, TE's HSC100, reads about 360 J and passes every case, by 2.3 times in the worst one. TE's current sheet (1773035 Rev F2, 09/26, p. 3) gives its pulse graphs for 200 ms, but no start temperature or number of pulses, so that pass is provisional. Vishay's figure is for under 100 ms, so the two are not like for like.

This page is reading and hand arithmetic, written 2026-12-23. Nothing was bought, built or run. All project numbers are simulation or estimates.

- **Clamp** (also *brake chopper* or *shunt*): a transistor that switches a resistor across the supply to burn energy that braking motors send back.
- **Pulse energy:** the joules a resistor takes in one short burst. Only the thin wire inside heats up, because the heat has no time to reach the metal case.
- **Stuck on:** the clamp's transistor has failed as a short, so the battery feeds the resistor all the time.

## What this would change in our design

1. **Put a part in the parts list.** First candidate: TE HSC100, 1.0 Ω (listed by TE). Ask TE for the pulse shape, start temperature and pulse count behind its graph before relying on it.
2. **Change the rating line** from "about 50 J, 72 J at 1.5 times job speed" to **"about 165 J in 0.2 s, 1.8 kW peak, at 1.0 Ω, starting hot"**.
3. **Do not accept a thermal cut-out as the only protection against a stuck clamp.** By hand it opens after about 7 s. The resistor's limit is reached after about 1.8 s by TE's overload graph, or 0.25 s by its pulse graph. The stop board's own 20 ms check is the real protection.
4. **Look for a second, independent way to end a stuck clamp:** first a resistor made to fail open. A series fuse is unproven, and Eaton's JJN family does not fit (finding 8).
5. **Refuse to close the branch switch if the pack reads above about 39 V.** A 10-cell pack plugged in by mistake would switch the clamp on at once and keep it on.
6. **Keep 1.0 Ω for now, but call its margin thin.** It has 23% to spare at 14:1, but 14% at 15:1. On the drive makers' more cautious sum it is 3% short at 14:1 and 11% at 15:1 (finding 3).

## The check by hand

**Resistance.** Two heavy and two arm joints return 1,351.6 W (our simulation, `studies/package/supply.json`).

- At switch-on: 40.8² V² / 1.0 Ω = 1,665 W. Margin: 1,665 / 1,352 = 1.23. At 15:1 a branch returns about 1,465 W, and the margin is 1.14 ([REVIEW](REVIEW.md)).
- Worst parts, lowest threshold 40.4 V and resistor 5% high: 40.4² / 1.05 = 1,554 W. Margin 1.15, or 1.06 at 15:1.
- Peak in the resistor: 42.3² / 1.0 = 1,789 W. PACKAGE's "1.8 kW" is right.
- At 1.5 times job speed, 2,231 W come back. The voltage would settle at √(2,231 W × 1.0 Ω) = 47.2 V. This limit is already in PACKAGE.

**Length of the pulse.** If the power falls evenly to zero, 26.8 J at 1,352 W peak lasts 2 × 26.8 / 1,352 = 40 ms. That is inside Vishay's "under 100 ms" table.

**Energy.** Each cell is the maker's joules divided by ours. Below 1 fails.

| Resistor at 1.0 Ω in total | Maker's joules | Design stop, 26.8 J | Stuck 20 ms, 29 J | PACKAGE, 50 J | 1.5 × speed, 72 J | Worst sharing, 154 J |
|---|---:|---:|---:|---:|---:|---:|
| One Vishay RHA050, 50 W, 28 g | 17.4 (table) | **0.65** | **0.60** | **0.35** | **0.24** | **0.11** |
| Four RHA050 of 1 Ω, two by two, 112 g | 69.6 | 2.6 | 2.4 | 1.4 | **0.97** | **0.45** |
| Ten Vishay RHA025 of 10 Ω in parallel, 120 g | 170 | 6.3 | 5.9 | 3.4 | 2.4 | 1.1 |
| One TE HSA50, 50 W | about 140 (graph) | 5.2 | 4.8 | 2.8 | 1.9 | **0.9** |
| **One TE HSC100, 100 W** | about 360 (graph) | 13 | 12 | 7.2 | 5.0 | 2.3 |
| One TE HSC150, 150 W | about 700 (graph) | 26 | 24 | 14 | 9.7 | 4.5 |

- We read the TE graph by eye: HSA50 130 to 150 J, HSC100 330 to 390 J, HSC150 650 to 720 J.
- The rows with several parts assume equal sharing. Parts of 1 to 5% tolerance share almost equally.
- These are single pulses. The start temperature is not stated beside either maker's numbers.

**Repeated stops.** Vishay's rule: average power over rated power, plus pulse energy over pulse rating, must stay under 100% (pulse guide p. 5). We apply it to the TE parts too, which is our choice. One 26.8 J stop every second is 26.8 W on average.

| Part | No heatsink | On its maker's heatsink |
|---|---:|---:|
| HSA50 | 26.8/20 + 26.8/140 = **153%, fails** | 26.8/50 + 26.8/140 = 73% |
| HSC100 | 26.8/50 + 26.8/360 = 61% | 26.8/100 + 26.8/360 = 34% |

## Findings

**1. A 1 Ω, 50 W Vishay RHA050 is listed for 17.4 J in under 100 ms.**
- Value: 17.4 J at 1 Ω, 67.6 J at 10 Ω, both RHA050. RHA025 is 14.5 J and 17 J. Maximum working voltage is √(P × R).
- Source: [Vishay 30406, 09-Feb-2026](https://www.vishay.com/docs/30406/rha.pdf), p. 4 table; weights p. 1.
- Type: maker's specification. Confidence: high for the number, medium for how it applies, because of finding 2.
- Affects: `topics/PACKAGE.md` clamp row, `studies/mincustom/bom.csv`.

**2. Vishay's general guide is kinder than its table, and the part still fails.**
- The guide says that past a *cross-over time* the case helps, and up to 1 s the resistor may take its 1 s overload power (p. 2). For a 50 W part rated 5 times power for 5 s: 5 × 50 W × 5 s = 1,250 J, so 1,250 W for 1 s. Cross-over: 17.4 J / 1,250 W = 14 ms.
- Our pulse is longer than 14 ms, so the guide would allow 1,250 W. We ask for 1,352 W at the start of a stop, 1,429 W when stuck and 1,665 W or more while the switch is on. **It fails there too, by 8% to 33%.** That compares the first instant with a limit for the whole pulse. A design stop averages 670 W, so it may pass the guide. A stuck clamp still fails, and the maker's table still rules the part out.
- Source: [Vishay VMN-PL0396-1604](https://www.vishay.com/docs/49076/_wirewound_resistors_pulse_handling_capabilities_vmn_pl0396_1604.pdf), p. 2; overload rating in 30406, p. 4.
- The same guide limits the voltage in long pulses to √10 times the working voltage (p. 6). For 50 W at 1 Ω that is √10 × 7.07 = 22 V, against our 41 to 42 V.
- Type: maker's specification plus our estimate. Confidence: medium. The two documents give different answers for 14 to 100 ms, and only Vishay can say which rules.
- Affects: any use of the "5 times for 5 s" rule. That rule alone suggests 1,250 J and hides the problem.

**3. 1.0 Ω passes only because we count the heat lost in the motor windings.**
- Drive makers size the resistor for the full shaft power. ODrive: motor current × 8.27 / KV × speed. Novanta: assume 100% of the braking energy reaches the resistor.
- By hand for our heavy joint: 60 A × 0.0827 N·m/A × (12 rad/s × 14) = 834 W, against the 647 W we use.
- One branch: 2 × 834 + 57 W for the two arm joints = 1,725 W. The largest resistor is 40.8² / 1,725 = 0.97 Ω. **1.0 Ω is 3% too large by that sum.**
- Novanta's own formula, 1.1 × supply voltage / braking current, gives 1.1 × 37.8 / (1,725 / 40.8) = 0.98 Ω.
- Both sums ignore gear friction and winding loss, which are real. So 1.0 Ω is reasonable, not generous. 0.82 Ω and 0.68 Ω are also in TE's list; 0.68 Ω sinks 2,448 W and would cover 1.5 times job speed, but draws 62 A and burns 2,101 W when stuck.
- Source: [ODrive Regen Clamp data sheet](https://docs.odriverobotics.com/v/latest/hardware/regen-clamp-datasheet.html), resistor selection; [Novanta/Ingenia sizing paper](https://novanta.com/robotics-automation/?p=4129).
- Type: maker's guidance and our estimate. Confidence: medium. Affects: `topics/PACKAGE.md` lines 26 and 48.

**4. The same watt label hides an eightfold difference in joules.**
- TE HSA50 at 1 Ω reads about 140 J. At 10 Ω it reads about 20 to 25 J. Vishay's RHA050 goes the other way: 17.4 J at 1 Ω, 67.6 J at 10 Ω.
- So a pulse rating cannot be carried to another ohm value, another maker or another size.
- Source: [TE/Tyco 1773035, issue 11-05](https://www.farnell.com/datasheets/463742.pdf), p. 3, and [the 10/2011 issue](https://static.chipdip.ru/lib/434/DOC012434695.pdf), p. 3.
- Type: maker's graph read by eye. Confidence: medium. **These two old issues state no pulse length.** The current Rev F2 (09/26, p. 3) says 200 ms. None gives a start temperature or number of pulses beside the graph.
- Affects: `topics/REGEN.md` line 118. Its price source, `studies/regen/costs.csv` line 12, uses a neighbouring Arcol value and gives no pulse data.

**5. Industry treats a chopper that fails shorted as the normal bad case, and it has caused a fire.**
- An elevator's brake transistor shorted on 3 October 2022. The resistor bank took continuous power and burned the cabinet, wires and switches. Nobody was hurt. The investigators say a thermal monitoring circuit would most likely have prevented it. The drive maker had 16 returned drives with the same failure.
- Source: [Technical Safety BC, II-1447197-2022](https://assets.contentstack.io/v3/assets/bltdec2ded849740f4d/blt4854c9ff25dcabff/646e95f15d71fc0afc3cd33a/II-1447197-2022-(30043).pdf), pp. 1 to 4.
- KEB, the drive maker, says choppers mostly fail shorted ([KEB article](https://www.kebamerica.com/blog/3-ways-to-protect-a-vfd-braking-resistor-from-short-circuit-failure/)). Its [resistor manual 20116737](https://www.kebamerica.com/wp-content/uploads/2020/07/ma_dr_braking-resistors-20116737_en.pdf), pp. 20 to 22, says only disconnecting the supply protects against a shorted transistor.
- Type: accident investigation and maker's guidance. Confidence: high that it happens, low on how often for our low-voltage transistor.
- Affects: `ARCHITECTURE.md` line 155. Our design already opens the branch switch and then the contactor, which is the right kind of answer.

**6. A resistor exploded because the battery sat above the switch-on voltage.**
- 49 V battery, 4 Ω 500 W resistor, ODrive 3.6. Nothing had been commanded. The forum helper's likely cause: the voltage ramp was not adjusted for that battery, so the resistor ran at 95% duty.
- ODrive's code agrees: duty rises with voltage above the ramp start and is capped at 95% (`vendor/ODrive/Firmware/MotorControl/low_level.cpp`, `update_brake_current`, commit 3a2e4dd).
- Source: [ODrive forum 10348](https://discourse.odriverobotics.com/t/brake-resistor-overheated-with-battery/10348).
- For us: a 10-cell pack is 42 V full. 42² / 1.0 = 1,764 W, continuously. An RHA050 reaches 17.4 J in 10 ms, and an HSC100 reaches 360 J in 0.2 s. A full 9-cell pack is 37.8 V, 2.6 V under our lowest threshold, so the correct pack is safe.
- Type: user report plus code reading; our numbers are estimates. Confidence: medium. The cause in the report was not confirmed.
- Affects: `topics/STOPBOARD.md`, power-up steps.

**7. A thermal cut-out on the case is too slow for a stuck clamp.**
- Stuck on a full battery: 37.8² / 1.0 = 1,429 W, or 14.3 times an HSC100's rating. TE's overload graph allows 25 times for 1 s, which is 2,500 J. So the limit comes after 2,500 / 1,429 = 1.75 s. TE's pulse graph is stricter: 360 / 1,429 = 0.25 s. TE does not explain the difference.
- The case of a same-size part weighs about 115 g ([Arcol HSF](https://www.farnell.com/datasheets/2832093.pdf), HS100F, p. 1). At 0.9 J per gram and kelvin (textbook aluminium) it warms 1,429 / 104 = 14 K/s. From 25 to 120 °C takes 6.9 s, and longer if heat reaches the case late.
- The branch fuse does not help: 37.8 A is below the 60 A fuse's rating.
- The board's 20 ms check stops it after 28.6 J, plus 0.7 J from 1 mF of drive capacitors. **That is safe for an HSC100 or HSA50, and too late for an RHA050**, which reaches 17.4 J after 12 ms.
- Type: estimate from makers' data. Confidence: medium. Affects: `ARCHITECTURE.md` line 155, `topics/STOPBOARD.md` line 289.

**8. A series fuse is unproven, and it would turn into a dead clamp.**
- With exactly 1 Ω, joules equal the fuse's *I²t* (current squared times time, in A²s). Healthy worst case: 154 A²s. HSC100 limit when stuck: about 2,500 A²s.
- So the fuse must survive many pulses of 154 A²s and still open within 1.75 s at 37.8 A. Eaton's JJN-15 melts at about 144 A²s, so healthy pulses may open it, yet at 37.8 A it takes roughly 15 s ([REVIEW](REVIEW.md)). No other type was checked.
- Novanta warns that a blown shunt fuse can cause an overvoltage worse than an overheated resistor. For us that means the start test must find an open clamp, and the diodes must cover the rest of that run.
- Source: the Novanta paper above. Type: maker's guidance and estimate. Confidence: medium. Affects: the branch board's parts list.

**9. A robot-joint maker ships the same circuit, also without pulse data.**
- RealMan's bleeder uses 5 Ω, on from 52 V in 48 V mode, with overvoltage at 70 V. Its 720 W joint gets a 300 W resistor. By hand: 52² / 5 = 541 W at switch-on, and 720 W needs √(720 × 5) = 60 V. It lets the voltage float up 8 V.
- We cannot copy that: our backup diodes start to conduct at 44.4 V at the lowest.
- Source: [RealMan module manual](https://develop.realman-robotics.com/en/joints/usermanualforpowerdischargemodule/); [Vishay SMCJ](https://www.vishay.com/docs/88394/smcj.pdf), p. 2, for the diodes.
- Type: vendor claim. Confidence: high for the values, none for joules, which the page does not give. Affects: nothing directly; it supports having a clamp.

**10. The clamp can fire even with a healthy, full battery.**
- With the battery connected and every joint braking at its limit, our stored run peaks at 42.6 V without a clamp (`supply.json`, 9 cells). That is above 40.8 V.
- By hand with the model's 30 mΩ battery: at 40.8 V it accepts (40.8 − 37.8) / 0.03 = 100 A, or 4,080 W. Four branches return 5,406 W.
- One branch alone returns 33 A and lifts the supply by only 1 V, so ordinary moves should not reach it.
- Type: our simulation, checked by hand. Confidence: medium; battery resistance is an assumption. Affects: the repeat-rate check above, and the comment on `CLAMP_ON` in `studies/package/supply.py`.

**11. Solid ceramic resistors avoid the thin-wire problem, at the cost of a loose tolerance.**
- Ohmite 506SP: 0.8 to 450 Ω, 90 W average at 40 °C, 800 J peak, 45 g. The whole body absorbs the pulse.
- Standard tolerance is 10 or 20%. At +20%, 40.8² / 1.2 = 1,387 W, only 3% above what we need. Ask for a tighter part or a lower value.
- Source: [Ohmite 500 series](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/8672/500-series.pdf), pp. 1 to 2. The joules are for pulses under 10 ms, and the maker says longer pulses can take more.
- Type: maker's specification. Confidence: medium. Affects: an alternative for the parts list.

## Contradictions with our existing pages

| File and line | It says | The source or sum says |
|---|---|---|
| `topics/PACKAGE.md` 26 | Rate the resistor for about 50 J, 72 J at 1.5 times job speed | Our own `LATEST.md` 107 finds 154 J in one clamp when thresholds differ. PACKAGE line 50 says to allow for neighbours but gives no number |
| `studies/mincustom/bom.csv` 30 and 44 | "1.5 ohm wound resistor with thermal cut-out", $18 to $30, estimate | The value has been 1.0 Ω since 2026-12-22. No maker, part or pulse rating is named |
| `architecture/supervisor_bom.csv` | Lists the clamp's comparator, driver, transistor and diode | The resistor is missing from this list |
| `ARCHITECTURE.md` 155 | Answer to a stuck cut transistor: contactor, plus "fuse and thermal cut-out on the resistor" | The contactor can work. A fuse is unproven. The cut-out alone is at least four times too slow (finding 7) |
| `topics/STOPBOARD.md` 289 | A stuck clamp burns 29 J in 20 ms, "against the 50 to 72 J it is rated for" | The sum is right. No part has that rating yet, and an RHA050 would already be past its 17.4 J |
| `studies/package/supply.py`, `CLAMP_ON` | 3 V above a full battery is "just over" what hard braking gives with the battery present | At 9 cells the stored result is 4.8 V above, not under 3 V (finding 10) |

**What holds up:** 1.8 kW peak, the 1.23 Ω and 0.63 Ω hand limits, the flyback diode across the resistor, and the rule of one resistor per clamp, which ODrive also requires.

## What remains unknown

- **Pulse shape, start temperature and pulse count behind TE's graph.** Only TE can answer.
- **Which Vishay rule applies between 14 and 100 ms** (finding 2).
- **How many pulses wear the resistor out.** Neither data sheet we read gives a life in pulses.
- **Real returned energy.** Our whole-robot simulation burned at most 24 J in all four clamps together; the single-branch bound is far harsher. Nobody has measured either.
- **Real threshold spread.** The 154 J case assumes about ±1%, which is a guess.
- **The leg branch's 0.5 Ω resistor.** We did not work out its energy. It takes four heavy joints, so expect at least double. TE's graph at 0.5 Ω reads about 350 J for an HSC100 and 560 to 600 J for an HSC150.
- **Inductance of a 1 Ω housed resistor.** Not given in the sheets we read. By hand it matters little: 33 A into 1 mF for an extra 10 µs adds 0.33 V.
- **Price, stock and vibration behaviour** of the HSC100 on a moving robot were not checked.
- **Published pulse sizing for legged robots.** One web search for papers on clamps in legged robots returned patents, forums and maker pages, no paper with joules per stop. Later searches were cut off by a shared limit, so this is weak evidence of a gap.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

**A. Ask the makers (do first).**
- Question: how many joules may a 1 Ω HSC100, HSA50 and RHA050 take in 40 ms, starting at 25 and 100 °C, for 10,000 pulses?
- Why: it decides the part. Method: a technical question to TE and Vishay, sent by a person.
- Expected: HSC100 above 154 J, RHA050 near 17 to 50 J. Would change our minds: HSC100 below 154 J at 100 °C.
- Load: none, one message each. Priority: high.

**B. Resistor pulse test on a bench supply, no motor.**
- Question: does the chosen resistor survive our stop pulses without drifting?
- Why: our 154 J case rests on a graph without start temperature or pulse count.
- Method: charge a capacitor bank through a current-limited supply and discharge it into the resistor behind a shield, unattended. Raise from 5 to 154 J. Measure cold resistance after every 100 pulses. At 40 V, 154 J needs 2 × 154 / 40² = 0.19 F.
- Expected: under 1% drift for an HSC100. Would change our minds: more than 5% drift, or any open part.
- Load: hardware. Priority: high, before any 9-cell pack is bought.

**C. Stuck-clamp drill in the virtual joint.**
- Question: does the 20 ms check still catch a stuck clamp when the drives report their power late or wrongly?
- Why: it is the only fast protection. Method: rerun the `clamp_stuck` fault with report delays of 0 to 50 ms and errors of 0 to 20 A; record joules in the resistor.
- Expected: joules = 1,429 W × detection time: 29 J at 20 ms, 71 J at 50 ms. Would change our minds: any run above 154 J, or false stops during hard braking.
- Load: light. Priority: medium.

**D. Wrong-pack start.**
- Question: does the board refuse a 42 V pack before the clamp heats up?
- Method: add a start rule, "above 39 V, do not close the branch switch", to the stop-board model and start it at 37.8, 39, 41 and 42 V.
- Expected: 37.8 V starts, the others refuse, 0 J in the resistor. Would change our minds: a healthy full pack refused because of measurement error above 1.2 V.
- Load: light. Priority: medium.

**E. Resistance against margin.**
- Question: is 0.82 or 0.68 Ω a better single value than 1.0 Ω?
- Method: rerun `studies/latest/rail.py` with shaft power that ignores winding loss, at job speed and 1.5 times.
- Expected: 1.0 Ω settles near √(1,725) = 41.5 V, still under 44 V; 0.68 Ω holds 1.5 times job speed. Would change our minds: 1.0 Ω above 44 V with one dead clamp.
- Load: light. Priority: low until A is answered.

## Sources opened

| Source | What we read |
|---|---|
| Vishay 30406 RHA, 09-Feb-2026 | All tables; p. 4 pulse table checked as an image |
| Vishay RHA infographic, 2022 | Chart titles only. It says "under 50 ms" where the 2026 sheet says "under 100 ms" |
| Vishay 30201 RH/NH, 02-Sep-2026 | Power, overload and heatsink notes. **It gives no pulse energy**, so an RH050 is unverified |
| Vishay VMN-PL0396-1604 pulse guide | pp. 1 to 6 |
| TE/Tyco 1773035, 2005 and 2011 issues | Ratings, pulse and overload graphs, read as images |
| TE 1773035 Rev F2, 09/26 | Pulse length of 200 ms on p. 3. Read by the source checker and the citation audit, not by this page's author |
| TE HSC product sheet, 2024 ([TTI copy](https://www.tti.com/content/dam/tti-commons/supplier/te-connectivity/doc/te-connectivity-hsc-aluminum-housed-power-resistors-datasheet-specifications.pdf)) | Values on offer; HSC100 1R0 is listed |
| TE rail resistor brochure, 2011 ([copy](https://www.farnell.com/datasheets/2585459.pdf)) | CFH table only; too large for one branch |
| Arcol HSF and HS400–600 sheets | Weights. The HS400–600 pulse chart was not read; those parts start at 3.6 Ω |
| Ohmite 500 series | Ratings table and notes |
| Vishay SMCJ sheet, local copy | SMCJ40A row, p. 2 |
| ODrive Regen Clamp data sheet | Through a page summary: limits, thresholds, sizing |
| ODrive source, commit 3a2e4dd | `update_brake_current` |
| ODrive forum 10348, 8459, 8564, 11907, 3722 | Through page summaries. User reports; only 10348 is used above |
| Novanta/Ingenia sizing paper | Through a page summary. Its worked example did not appear |
| RealMan bleeder manual | Through a page summary |
| KEB article; KEB manual 20116737 | Article through a summary; manual pp. 20 to 22 |
| Technical Safety BC II-1447197-2022 | Full text |
| Project files | PACKAGE, LATEST, STOPBOARD, ROBOTPACK (parts), REGEN and SHORT (clamp lines), ARCHITECTURE (parts), HUB, `supply.py`, `supply.json`, `rail.json`, both parts lists |

**Could not open:** maxon DSR 70/30 manual (access denied), Rockwell PFLEX-AT001, Danfoss brake resistor guide and Aerotech shunt page (blocked or rate-limited), Kollmorgen shunt note (403), Arcol HS50/HS100 sheet (not found). The industrial sizing practice above therefore rests on ODrive, Novanta and KEB.
