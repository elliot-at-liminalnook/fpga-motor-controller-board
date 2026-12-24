# Review of the battery pages: the sources mostly hold, but the four pages do not describe one battery

Written 2026-12-23. Reading and hand arithmetic only. Nothing was built, run or measured. Project numbers are simulation or estimates.

**Status, later the same day:** the main corrections below have been made in the four pages. [SECOND](SECOND.md) and the corrected [REPORT](REPORT.md) overrule this page where they differ.

Reviewed: [cells](cells.md) (C), [clamp](clamp.md) (K), [fuses](fuses.md) (F), [fire](fire.md) (R). "C11" means cells, finding 11.

## Verdict

**Most quoted numbers are on the cited page, and most arithmetic is right.** The advice "do not buy a pack yet" and "no lithium on the first bench" stands. Seven objections matter:

1. **The pack all four pages assume is too weak for the robot.** Our own [LATEST](../../topics/LATEST.md) page allows 35 mΩ for two heavy joints peaking together on the bad day, and 8.7 mΩ for eight. Four P42A cells side by side are already 36 mΩ before any wire. None of the four pages uses that budget.
2. **The needed pack and the chosen contactor may not fit together.** 8.7 mΩ gives 37.8 / 0.0087 = 4,340 A into a short. The GV24 is rated to break 3,000 A, which needs at least 12.6 mΩ. No pack satisfies both if all eight heavy joints may peak together.
3. **"The clamp is at 4.53 V per cell" is not a cell voltage.** It is the supply voltage divided by nine. The cells reach a dangerous level only if several branches brake hard together.
4. **"No battery braking" (arrangement B in C) looks simpler than it is.** It removes the battery as a backup. A dead clamp plus one ordinary stop would then reach the diodes.
5. **A series fuse for the clamp was called plausible. The one fuse family we have a curve for does not fit.**
6. **One user report was misread.** Nobody in the cited thread reported a battery cut-out.
7. **The clamp sums use a 14:1 gear.** The project now starts at 15:1, which removes about half of the spare clamp power.

## Objection 1 and 2: one battery cannot meet all the assumptions

Cell resistance: Molicel P42A sheet, 16 mΩ DC (10 A for 1 s). Nine in series are 9 × 16 = 144 mΩ for one string. Pack resistance is 144 mΩ divided by the number of strings side by side. Wiring is left out, which flatters every row.

| Strings side by side | Pack | Two heavy joints, needs 35 mΩ | Eight heavy joints, needs 8.7 mΩ | Short, DC sum | Under the GV24's 3,000 A | Energy at 15.5 Wh a cell | Cells alone, at most 70 g each |
|---:|---:|---|---|---:|---|---:|---:|
| 1 | 144 mΩ | no | no | 263 A | yes | 140 Wh | 0.6 kg |
| 4 | 36 mΩ | **no, just** | no | 1,050 A | yes | 558 Wh | 2.5 kg |
| 5 | 28.8 mΩ | yes, 6 mΩ left for wire | no | 1,313 A | yes | 698 Wh | 3.2 kg |
| 11 | 13.1 mΩ | yes | no | 2,888 A | barely | 1,535 Wh | 6.9 kg |
| 17 | 8.5 mΩ | yes | yes, 0.2 mΩ left for wire | 4,463 A | **no** | 2,372 Wh | 10.7 kg |

- **The 358 A in F6 and the 45 mΩ in F1 and C11 exclude each other.** 358 A × 0.045 Ω = 16.1 V of sag. An empty pack has 9 × 2.9 = 26.1 V, which leaves 10 V. The drives could not run.
- So the main-fuse size in F6 is worked out for a load that the assumed pack cannot deliver. F6 calls 358 A an upper estimate. That is right, but it misses this reason.
- F's Card 2 expects trouble below 12.6 mΩ and above about 70 mΩ. **It needs a third limit: the voltage budget.**
- R sizes the hazard at 10 Ah (324 Wh). Four strings of P42A are 558 Wh. A pack stiff enough for every heavy joint at once passes the 1 kWh mark that R quotes.
- **This is not proof that the robot needs 17 strings.** All eight heavy joints at a bad-day peak together is a harsh bound. The largest battery current in a real motion is unknown (F Card 1). That card should come first, because it decides cells, fuse, contactor and fire load.
- Confidence: high for the arithmetic, medium for the 35 and 8.7 mΩ, which are our own calculation and were not re-derived here.

## Objection 3: what the cells really see

C compares 40.8 V / 9 = 4.53 V with a 4.30 V cut-off. While current flows into the pack, part of the 40.8 V is lost in wires and cells. If the pack has disconnected, the cells see nothing at all. C11 does this properly and gets 4.45 V, but only for 67 A. The headline, C10, C12 and R10 use 4.53 V.

By hand with C's own pack (45 mΩ in total, four strings, 15 mΩ a cell), from full:

| Current returned | Where it comes from | Rail | Cell |
|---:|---|---:|---:|
| 10 A | the milder run C17 quotes from ENGINE | 38.3 V | 4.24 V |
| 33 A | one branch at its limit (K10) | 39.3 V | **4.32 V** |
| 67 A | the most before the clamp starts | 40.8 V | 4.45 V |

- One branch at its limit only just passes 4.30 V, and TI's example waits 500 ms before acting. A stop of about 40 ms (K) is over long before that.
- **The charge-current trip is the real one.** TI's example trips at 8 A after 160 ms. C11 says this too. It belongs in the headline in place of 4.53 V.
- Consequence: lowering the clamp does not prevent that trip. At 38.5 V the pack still takes 64 A (C18).
- **R's "137 A pushed into the pack" cannot happen with working clamps.** It divides all returned power by 37.8 V. The clamps start at 40.8 V, so the pack takes at most 3.0 / 0.045 = 67 A, or 100 A with the 30 mΩ that our supply model uses (`studies/regen/bus.py`). R's 46 A a cell becomes 17 A with C's four strings.
- C uses 45 mΩ and K10 uses 30 mΩ for the same battery. Neither is measured. Use one value on both pages.

## Objection 4: what arrangement B leaves out

B puts a one-way switch at the pack, so returned energy always goes to the resistor. C calls the cost "the lost energy and one more part that can fail". Four costs are missing.

- **A single fault becomes serious.** Today a dead clamp matters only if the battery also refuses current. With B a dead clamp matters at every strong stop. Our stored result for that case is 52.9 V with warm diodes, 1.1 V under the drives' limit.
- **Every stop heats the resistor.** K's repeat sum (one 26.8 J stop each second) becomes normal work. By K's sum an HSA50 without a heatsink fails it.
- **The supply rises further.** The clamp has a fixed 40.8 V threshold. On an empty battery each strong stop lifts the supply by about 16 V.
- **The bought part is too small for the whole robot.** ODrive lists 40 A of brake current with a heat plate and 80 A for 3 s. At 40.8 V that is 1.6 kW and 3.3 kW. Our four-branch bound is 5.4 kW. It needs one per branch.

The article C cites for this choice also lists the resistor's heat and waste as drawbacks. **Treat A against B as open.** B needs a test that finds a dead clamp before every session, and a stop if the clamp dies.

## Objection 5: the clamp fuse

K8 says a fuse must survive pulses of 154 A²s and open within 1.75 s at 37.8 A, and that one is "plausible". Eaton's JJN curve (1025, p. 3, read by eye) says otherwise for this family:

- JJN-15 melts at about 120 A in 10 ms. That is 120² × 0.01 = 144 A²s. The worst clamp pulse is about the same size, so it may melt in healthy use.
- At 37.8 A the same fuse takes roughly 15 s, about nine times too long.
- A larger JJN is slower still. A smaller one melts in healthy pulses.

**So the fuse idea is refuted for JJN and unproven for any other type.** KEB names a better route: a resistor built to open by itself when overloaded ([article](https://www.kebamerica.com/blog/3-ways-to-protect-a-vfd-braking-resistor-from-short-circuit-failure/)). K mentions it in four words. It deserves the first search. The board's 20 ms check stays the main protection.

## Objection 7: the clamp sums at 15:1

`studies/package/supply.py` uses 14:1 for the heavy joint. [PACKAGE](../../topics/PACKAGE.md) now says start at 15:1. The motor then turns 180 rad/s, not 168, at the same joint speed.

| | 14:1, as K has it | 15:1, by hand |
|---|---:|---:|
| Returned by one heavy joint | 647 W | about 704 W |
| Returned by one branch | 1,352 W | about 1,465 W |
| Spare power at 40.8 V, 1.0 Ω | 23% | **14%** |
| Spare with the worst parts (1,554 W) | 15% | **6%** |
| Drive makers' cautious sum, one branch | 1,725 W, so at most 0.97 Ω | 1,843 W, so at most **0.90 Ω** |

- By hand: winding loss at 60 A is 1.5 × 60² × 0.0271 Ω = 146 W. Shaft power is 647 + 146 = 793 W at 14:1, and × 15/14 = 850 W at 15:1. 850 − 146 = 704 W. A branch adds 57 W for two arm joints.
- At 1.0 Ω the cautious sum settles at √1,843 = 42.9 V. That is still under the diodes' 44.4 V, so 1.0 Ω survives. "Thin" is the right word for it, and 0.82 Ω deserves the rerun in K's Card E.

## Claims checked

| File | Claim | Verdict | Evidence we opened |
|---|---|---|---|
| C1 | x1 and n1: 54 V, "<= 12S" | Upheld | moteus `hardware.md`, electrical limits table |
| C2, C3 | Eight-cell advice is conditional. Battery helps only below about 75 to 80% | Upheld | `electrical-setup.md:106-108` |
| C4 | DRV8353 80 V supply pin, 102 V drain pin | Upheld | TI sheet p. 10. The 75 V, the MOSFET and the capacitor marks were not rechecked |
| C5, C6 | 1.20 and 1.31 ratios. 6.5 V and 1.1 V of room | Upheld as our simulation | `supply.json`: 47.453 V and 52.93 V |
| C7 | ODrive S1 maximum 50.5 V | Upheld | ODrive S1 page, through a summary |
| C8 | VESC defaults 1,000 and 1,100 V. BMS voltage fade needs bit 3 | Upheld | `mcconf_default.h`, `mc_interface.c`, `bms.c` |
| C9 | The regeneration limit adds heating current and leaves braking current alone | Upheld | `bldc_servo_control.h:1434-1494`, header comment. Each current is limited separately, so 85 A in total is right |
| C9 | So PACKAGE.md:139 is wrong | Upheld, a real contradiction | The maker's comment says the braking current is not modified |
| C10 | TI example: 4.30 V, 500 ms, 8 A, 160 ms, 0 and 45 °C | Upheld as numbers | SLUSE13B p. 68. It is a 16-cell example charged to 68 V, or 4.25 V a cell |
| C10, headline | Clamp "too high to protect the cells", 4.53 V a cell | **Corrected** | Objection 3 |
| C12 | A user's pack "tripped at 42.5 V" while braking | **Refuted** | [Thread 3519](https://forum.vesc-project.com/node/3519): he gives 42.5 V as an example of where his BMS will trip, and wants to avoid it |
| C12 | 45.5 V logged on ten cells | Upheld, meaning corrected | That is the controller's supply reading. It is not proof of 4.55 V in the cells |
| C12 | One user blames cut-outs for three dead drives | Upheld | [Thread 803](https://forum.vesc-project.com/node/803), October 2023 |
| C13 | Pack terminals can damage the BMS chip above 85 V | Upheld | SLUAAN9 section 3.2 |
| C14 | The charge switch turns back on in strong discharge | Upheld | SLUSE13B p. 45. The threshold is programmable |
| C15 | Charge limits of P42A, P42B, P45B | Upheld | Three Molicel sheets |
| C16 | 3.93 V at 75%, 3.97 V at 80% | Upheld as arithmetic | We re-ran the polynomial by hand: 74.8% and 79.7%. The source says it is fitted to a Samsung 30Q |
| C17, C18 | Pack sums with four strings | Arithmetic upheld, **pack corrected** | Objection 1 |
| C19 | Regen Clamp 2.35 V typical, 2.50 V maximum, 10 to 58 V | Upheld, **current limits missing** | ODrive page, through a summary |
| K1 | RHA050: 17.4 J at 1 Ω, 67.6 J at 10 Ω | Upheld | Vishay 30406 p. 4, "< 100 ms" |
| K2 | The part also fails by the general guide, by 8 to 33% | **Corrected** for the design stop | See below |
| K table | HSA50 about 140 J, HSC100 about 360 J | Upheld as eye readings | TE 1773035 (2011), pp. 2 and 3. The 2011 graph has no pulse length. Rev F2 (09/26) says 200 ms |
| K3 | 1.0 Ω is 3% too large by the makers' sum | **Corrected** | 11% at 15:1, objection 7 |
| K5 | Elevator resistor fire after a shorted transistor, 16 returns | Upheld | Technical Safety BC report. It is a 680 V drive and the maker traced it to one bad part |
| K6 | ODrive resistor exploded, cause unconfirmed | Upheld | [Forum 10348](https://discourse.odriverobotics.com/t/brake-resistor-overheated-with-battery/10348) |
| K7 | 1.75 s until the overload limit | Upheld as a rating | TE overload graph, 25 times at 1 s. It is a rating at 20 °C, not a failure time |
| K8 | A suitable fuse is plausible | **Refuted for JJN** | Objection 5 |
| K9 | RealMan 5 Ω, 52 V, 70 V, 300 W | Upheld | Maker's page, through a summary |
| K10 | Full pack peaks at 42.6 V with no clamp | Upheld | `supply.json` 42.635 V, model battery 30 mΩ |
| K, contradictions | ARCHITECTURE.md:155, STOPBOARD.md:289 and PACKAGE.md:26 | Upheld | Lines read. The two parts lists were not rechecked |
| F1 | Cell and pack short currents | Upheld | P42A sheet. Arithmetic redone |
| F1, F9 | P45B resistance | **Source changed** to the public sheet | See "Publication" below |
| F2 | Peaks 1.37 to 1.57 times the sum | **Corrected** | See below |
| F4 | JJN 160 V, 20 kA DC | Upheld | Eaton 1025 p. 1 |
| F5 | Bel 0ACH "63 to 80 V" | Corrected | The table also has a 32 V rating. 80 V is for the 60 A size by internal test. The 50 µs condition is right |
| F6 | JJN melting times | Upheld, one cell off | JJN-60 at 300 A reads nearer 20 to 30 ms than 40 ms. No conclusion changes |
| F6 | 358 A load | **Corrected** | Objection 1 |
| F7 | GV24 3,000 A, 4,000 A for 20 ms, 12 ms, direction, 27 µH | Upheld | Sensata sheet. Our integral gives the same 185 µs and 4.6 kA |
| F8 | Fuse and contactor must cover each other | Upheld | Mersen guide pp. 6, 11, 12, 13 |
| F9 | Arc gap table | Arithmetic upheld | The paper's constants 8.52 V and 1.3 per mm, 188 mm/s and 18 mm are there. It is a resistor load, not a drive |
| F10 | 80 µF let the arc go on, 320 µF ended it. NASA found arcs hard to sustain | Upheld, **the best part missed** | Dortmund 2018, figures 13 and 14. NASA 20250003153 p. 2. See "missed" below |
| F11 | XT90PW: 45 A, 1.2 mΩ, never pull live | Upheld | Amass sheet p. 1 |
| F12 | Wire limit (115 × area)² | Arithmetic upheld | Constants have no opened source, as F says |
| F13 | 16-cell module, trips after about 12 s, sum works | Upheld. The 280 A peak was not read again | NREL 44617 pp. 7, 14, 17, 18 |
| F14 | 150, 525 and 595 °C for shorts inside the pack | Upheld | NREL 49864 p. 30. Its summary puts the danger band at 10 to 60 mΩ |
| F, contradictions | No main fuse at the pack. STOPBOARD.md:34 has the contactor first | Upheld, a real gap | `STOPBOARD.md`, `SHORT.md` item 5 |
| R1, R2 | Weak BMS, 150 to 180 °C, 41, 48 and 10% | Upheld | OPSS summary, through a summary |
| R4 | Flames 10 to 13 s after smoke | Upheld, **conditions missing** | See below |
| R4 | 76% of alarms before flames, 281 Wh, ten tests | Upheld | NIST abstract |
| R5 | Nearly 60% not charging | Upheld | FDNY page. No method given |
| R6 | 60.7 Wh aircraft battery fire, 14.7 V spikes | Upheld, **one view missing** | AAIB bulletin. The battery maker thought jump starting or deep discharge most likely. Neither aircraft had the over-voltage device |
| R3, R5, R8 | E-bike checklist, 31 fire reports, 45 cm between packs on charge | Upheld | OPSS guidelines 4.1 to 4.7, CPSC page, OPSS premises guidance, all through a summary |
| R7 | FAA bags, more than ten feet | Upheld | FAA report. The heise test could not be opened |
| R9 | NASA: 4 mm, 133 °C, under 83 °C, over 60% | Upheld | NASA slides 6, 7, 15, 19, 25 |
| R10 | BMS switch often damaged in short tests | Upheld | SLUAB39 p. 1. It is about development tests, as R says |
| R10, "How big" | 137 A into the pack | **Corrected** | Objection 3 |
| R12 | Powder: 2.5 and 15 minutes. Water: 65 and 172 s, no return | Upheld for two packs, **one result missing** | NIOSH. On the third pack flames came back after half a minute while water still ran, then went out |
| R12 | MIT "allows a water or ABC powder extinguisher" | **Corrected** | MIT section 7.5 lists powder, CO2 and foam. Water is for cooling afterwards |
| R, contradictions | "Sealed 12 V battery" never says lead-acid | Upheld, a real gap | No match for "lead-acid" in the main pages or topics |
| R, contradictions | Nothing reads the battery | Upheld | No match for "BMS" in the main pages or topics |

### Notes on four corrections

- **K2, Vishay's guide.** K compares the first instant of a falling pulse (1,352 W) with a limit for the pulse as a whole. A design stop averages 26.8 J / 0.040 s = 670 W, about half the guide's 1,250 W. In the first 14 ms it delivers about 1,352 × 0.014 × 0.825 = 15.6 J, under 17.4 J. So the design stop may pass by the guide. A stuck clamp (1,429 W, steady) still fails. **Still reject this part:** the maker's own table says 17.4 J, and the worst case is 154 J.
- **F2, the 1.6 factor.** The 44 mΩ is the average of fresh cells at half charge. Both quoted peaks, 61 and 70 A, came from aged cells, which the paper only says were below 70 mΩ. So the ratio mixes two sets of cells. With 70 mΩ, 70 A would be 2.0 times the sum. The paper does not say how it measured resistance. Use the 1 kHz resistance for the first instant, and treat 1.6 as a rough allowance, not a measured factor.
- **R4, the ten-second case.** The fast tests charged a 60 V, 1.2 kWh pack from 157 V at up to 10 A, with the BMS bypassed. That is a harsh abuse case at about four times R's example energy. [FSRI](https://fsri.org/research-update/journal-article-quantifies-fire-hazards-lithium-ion-battery-fires-caused-thermal) gives 13 s from first smoke. [Firehouse](https://www.firehouse.com/home/article/53063930/at-the-core-what-firefighters-should-know-about-e-scooter-battery-fires) gives 13 s from first flame to peak heat. Two accounts of the same work differ. Planning for ten seconds is still the safe choice.
- **C12.** Drop the first report. The claim "users report this" then rests on one logged voltage and one user's opinion.

## Contradictions between the four pages

| Subject | Values | Use |
|---|---|---|
| Battery resistance | C and F 45 mΩ, K 30 mΩ | One value, with the voltage budget beside it |
| Pack size | C four strings, R 10 Ah, F one to six strings | State strings and energy together |
| Current into the pack | C 67 A, K 100 A, R 137 A | 67 to 100 A with working clamps |
| Stuck clamp | K rejects the thermal cut-out. KEB's manual (pp. 20 to 22) uses a temperature switch that drops the supply | Both can be right. KEB's resistors are not loaded at 14 times their rating. Keep K's 20 ms check |

## Contrary or useful evidence the pages missed

- **Fuses made for batteries exist as a class.** Mersen's guide, p. 13, describes "gBat" fuse-links that clear any current from twice their rating, tested at rated voltage. That answers F4's hole about small DC overloads. Look there before settling on JJN.
- **The sub-zero charge paper opens now.** [DOI 10.1149/1945-7111/ae2839](https://iopscience.iop.org/article/10.1149/1945-7111/ae2839) uses fixed 225 mAh pulses from −40 to −20 °C. Those are long pulses. In the part we read it says nothing about pulses of a fraction of a second near 0 °C, so C's gap stays open.
- **NASA's arc test is close to a branch of ours.** F10 says the constant-power case was not worked out. NASA's circuit had a constant-power load of 420 W, 1,300 µF and 20 µH at 28 V, and arcs were hard to sustain. Ours has 1 to 2 mF at 37.8 V. That supports F10 over F9 for a branch plug. It is not proof at 37.8 V.
- **Ideal-diode blocking has a stated cost.** The [Electronic Design article](https://www.electronicdesign.com/55421003) that C cites calls resistor braking inherently inefficient.

## Publication

One Molicel P45B specification is marked confidential, so nothing from it may appear here. Molicel's public one-page sheet gives 7 mΩ typical (AC, 30% charge). One string is then 37.8 / 0.063 = 600 A. F1 now uses that sheet.

## What to change first

1. Work out the battery current over time in real motions (F Card 1). It decides everything else.
2. Add the voltage budget (35 and 8.7 mΩ) to C, F and F's Card 2.
3. Replace "4.53 V per cell" in C and R with the current-trip reasoning.
4. Move arrangement B from "looks simpler" to "open, needs a dead-clamp test".
5. Search for a fail-open resistor. Drop the JJN idea for the clamp.
6. Rerun the clamp case at 15:1.
7. Fix the forum report, the MIT line and R's 137 A.
8. Keep without delay: main fuse at the pack terminal, "sealed lead-acid", and the correction to PACKAGE.md:139.

## What we did not check

- **No web search was possible.** The shared search limit had run out. "Missed evidence" above comes only from pages the four files cite and files we hold. A proper hunt for contrary papers has not been done.
- Not opened: heise.de (timed out), the full WMG report, the Scottish guidance, the warehouse fire reports in R11, the TC-13/53 report (server error), the Santa Barbara and UNSW alerts, and the two abstracts in F3.
- Read only through a summary tool: ODrive pages, both forums, FSRI, Firehouse, NIST, FDNY, OPSS, RealMan, Novanta, Electronic Design, KEB's article.
- Read by eye: every TE and Eaton graph. Expect 10 to 15% error.
- Our 35 and 8.7 mΩ, 647 W, 26.8 J and 154 J were taken from our pages and stored results. We did not rerun them.
- C4's MOSFET and capacitor details, C's 0.024 Ω conditions, K's Arcol, Ohmite and Novanta details beyond the formula, and K's list of BOM contradictions.
