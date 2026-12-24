# Citation audit: battery

**64 of 74 citations are right. Ten need new wording. None is invented, and none removes the main advice.** The most useful error: TE's current resistor sheet does state a pulse length, 200 ms. The report says it states none.

Written 2026-12-23. Reading and hand arithmetic only. Audited: [REPORT](../battery/REPORT.md) and [SOURCES](../battery/SOURCES.md).

## Score

| Part | Checked | Right | Wrong | Could not open |
|---|---:|---:|---:|---:|
| REPORT, each cited number or behaviour | 34 | 29 | 5 | 0 |
| SOURCES, each table row | 40 | 35 | 5 | 0 |
| **Total** | **74** | **64** | **10** | **0** |

- "Wrong" means the source does not say it, a needed condition is missing, or the cited source is not where the number comes from.
- The ten rows hold eight separate errors. The TE and AAIB errors appear in both files.
- One SOURCES row may hold two links. It counts as one row.

## Replacement wording

**1. REPORT finding 3, TE pulse length. Wrong: an old issue was read.**
- The report uses the 10/2011 issue. The current one is Rev F2, 09/26. Its p. 3 titles both pulse graphs "PULSE LENGTH 200MS".
- Replace "HSC100 is the first candidate, but TE states no pulse length or start temperature." with:
> HSC100 is the first candidate. TE's current sheet (1773035 Rev F2, 09/26, p. 3) gives its pulse graphs for 200 ms. It states no start temperature or number of pulses beside them. Vishay's 17.4 J is for under 100 ms, so the eightfold ratio is not like for like.
- Link: [TE 1773035 Rev F2](https://www.te.com/commerce/DocumentDelivery/DDEController?Action=showdoc&DocId=Data+Sheet%7F1773035%7FF%7Fpdf%7FEnglish%7FENG_DS_1773035_F.pdf). The curves look the same as in 2011, so 140 J and 360 J stand as readings by eye.
- In the last experiment card, replace "Graph lacks conditions" with "Graph lacks start temperature and pulse count".

**2. SOURCES, TE row.** Replace the row's source and support cells with:
> TE 1773035, 10/2011, `lib/te_hs_1773035_2011.pdf`, and the current Rev F2, 09/26 | HSA50 and HSC100 joules, overload curve. Rev F2 p. 3 gives a 200 ms pulse length. No start temperature or pulse count beside the pulse graphs

**3. REPORT finding 4, clamp margin. Condition missing.**
- 14% holds only at job speed. The same `supply.json` holds a 14:1 case with the arms at their 7.5 rad/s speed limit: 1,437.6 W a branch.
- By hand at 15:1: 1,437.6 + 2 × (704 − 647.4) = 1,551 W. Then 1,665 / 1,551 = 1.07.
- Replace "The clamp takes 40.8² / 1.0 = 1,665 W. Worst parts leave 6%." with:
> The clamp takes 40.8² / 1.0 = 1,665 W. That leaves 14% at job speed, or 6% with the worst parts. With the arms at their speed limit of 7.5 rad/s, about 7% is left with normal parts.

**4. REPORT finding 7, the 7 s case time. Source missing.**
- TE 1773035 p. 3 supports the 1.75 s. It gives no weight, so it cannot support the 7 s.
- The 7 s uses 115 g, the weight of a different maker's 100 W part (Arcol HS100F), and a textbook heat capacity for aluminium.
- Replace "Source: TE 1773035 p. 3." with:
> Source: TE 1773035 p. 3 for the 1.75 s. The 7 s is our estimate from the 115 g weight of a similar Arcol HS100F (HSF sheet, p. 1), 0.9 J per gram and kelvin, and a 25 °C start.

**5. REPORT finding 8, "sealed". The source does not say it.**
- The AAIB report uses "sealed" for the lead-acid battery that was replaced. It describes the lithium one as eight cells in a plastic pack.
- Replace "A sealed 60.7 Wh one burned in an aircraft, and switching it off did not stop the smoke" with:
> A 60.7 Wh lithium battery, fitted in place of a sealed lead-acid one, burned in an aircraft. Switching it off did not stop the smoke. The cause was not found.
- The advice to write "lead-acid" stands. Replace the finding's title with: "A 12 V battery sold to replace a sealed lead-acid one can be lithium."

**6. SOURCES, AAIB row.** Replace "60.7 Wh sealed lithium battery fire, cause not found" with:
> Fire in a 60.7 Wh lithium battery that had replaced a sealed lead-acid one. Cause not found

**7. REPORT finding 10, "at most about 130 W". The cited lines hold no wattage, and 130 W is not a maximum.**
- 1.5 × 60² × 0.024 Ω = 130 W is for a cold winding alone.
- [REVIEW](../battery/REVIEW.md) uses 0.0271 Ω, which adds the drive's transistors and current sensor: 146 W. A warm winding burns more.
- Replace "It burns at most about 130 W of our heavy motor's 647 W. Leave it off." with:
> At our 60 A limit it burns about 130 W in a cold winding, or 146 W with the drive's own resistance, out of 647 W. A warm winding burns somewhat more. Leave it off.
- Replace its type with: "code reading for the behaviour, estimate for the watts".

**8. SOURCES, FSRI and Firehouse row. The two accounts measure different things.**
- FSRI: 13 s from first visible smoke to ignition. Firehouse: 13 s from first flame to peak heat. Both give about 10 s of sustained smoke in the room test.
- Replace "10 to 13 s from smoke to flame. The two accounts differ slightly" with:
> FSRI: 13 s from first visible smoke to ignition in the open, and within 10 s of sustained gas in a room. Firehouse gives 13 s for a different interval, first flame to peak heat. Only Firehouse gives 1.2 kWh and the bypassed BMS

**9. SOURCES, Bel 0ACH and Littelfuse MIDI 498 row. Wrong reason for the MIDI fuse.**
- Both are rated to break 1,000 A. The MIDI fuse fails first on voltage: 32 V DC against our 37.8 V.
- Replace "Breaking ratings too low" with:
> MIDI 498: 32 V DC, too low for 37.8 V. Bel 0ACH: 1,000 A, enough for 840 A but not for a 20 mΩ pack's 1,890 A

**10. SOURCES, OPSS row. The e-bike page is not a buying checklist.**
- It sets legal requirements for firms that make, import or distribute these batteries.
- Replace "A buying checklist" with:
> Requirements for makers, importers and distributors. We borrow them as questions to ask a seller

## Every citation in REPORT

| Finding | Claim | Source opened | Result |
|---|---|---|---|
| 1 | 1.0% margin, 15:1, bad day | `points.csv:875` | Right |
| 1 | 26.1 V at rest, 956 W a joint | `near.json`: 41.12 A × 23.25 V = 956 W | Right. See note A |
| 1 | 16 mΩ, 15.5 Wh, 70 g | P42A sheet p. 1 | Right |
| 2 | Fuse at the source. Contactor breaks what the fuse cannot | Mersen guide pp. 12, 13 | Right |
| 2 | JJN 15 to 600 A: 160 V, 20 kA DC. No DC rating for 1 to 10 A | Eaton 1025 p. 1 | Right |
| 2 | JJN-200 needs about 15,100 A²s | Eaton 1025 p. 3: about 1,230 A at 10 ms, by eye | Right. Average melting, not clearing |
| 2 | GV24: 12 ms release, 4,000 A for 20 ms | Sensata sheet pp. 1, 2 | Right |
| 2 | gBat clears from twice its rating | Mersen guide p. 13 | Right |
| 3 | RHA050: 17.4 J at 1 Ω, under 100 ms | Vishay 30406 p. 4 | Right |
| 3 | HSA50 about 140 J, HSC100 about 360 J | TE 1773035 pp. 2, 3, by eye | Right |
| 3 | TE states no pulse length | TE Rev F2 p. 3 | **Wrong**, item 1 |
| 3 | 27 J and 154 J | `supply.json` 26.8 J. `LATEST.md:107` and `rail.json` 154.4 J | Right |
| 4 | 1,465 W a branch, 14% to spare | `supply.json`, REVIEW arithmetic redone | **Wrong**, item 3 |
| 5 | 4.30 V, 500 ms, 8 A, 160 ms, 0 °C | TI SLUSE13B p. 68, Table 16-1 | Right. A 16-cell example |
| 5 | Charge only from 0 to 45 °C | P42A sheet p. 1 | Right |
| 6 | 52.9 V, 1.1 V under the limit | `supply.json` 52.93 V. moteus `hardware.md`: 54 V | Right |
| 7 | HSC100 overload rating reached in 1.75 s | TE 1773035 p. 3, by eye: 25 times rating for 1 s | Right |
| 7 | Case takes about 7 s to 120 °C | Not in TE. Arcol HSF p. 1 gives the 115 g | **Wrong**, item 4 |
| 8 | Sealed 60.7 Wh battery burned | AAIB pp. 3 to 6, 10 | **Wrong**, item 5 |
| 9 | 1.2 kWh, BMS bypassed, lit 10 to 13 s after smoke | FSRI and Firehouse, by summary | Right |
| 9 | Heated from outside: over 5 minutes | NIOSH p. 386: over 6, and 5.5 minutes | Right |
| 9 | Re-ignited 2.5 and 15 minutes after powder | NIOSH pp. 388, 390 | Right. See note B |
| 10 | The limit adds heating current, leaves braking current | `bldc_servo_structs.h:663-669` | Right |
| 10 | At most about 130 W | Not in the cited lines | **Wrong**, item 7 |
| Table | `LATEST.md:112`: 35 and 8.7 mΩ | Line read | Right. See note A |
| Table | `STOPBOARD.md:34`: contactor before fuse | Line read | Right |
| Table | `PACKAGE.md:26`: 50 to 72 J | Line read | Right |
| Table | `PACKAGE.md:139`: limit takes torque away | Line read | Right |
| Table | `ARCHITECTURE.md:155`: thermal cut-out | Line read | Right |
| Table | `MEASURE.md:127`, `FIRSTJOINT.md:188`: sealed 12 V | Lines read | Right |
| Table | `REGEN.md:10`: 75 to 80% | Line read | Right |
| Withdrawn 2 | Nobody reported a trip at 42.5 V | VESC thread 3519, by summary | Right |
| Withdrawn 7 | P45B: 7 mΩ typical, 600 A a string | Public sheet 1.2, p. 1. 37.8 / 0.063 = 600 A | Right |
| Withdrawn 8 | MIT 7.5: powder, CO2, foam, then water | MIT guidance p. 9 | Right |

**Note A.** Two things differ between 35 and 20 mΩ, not one. `near.py` calls the package sweep at 14:1 and finds 6.7% margin. `points.csv` at 14:1 with two-stage gear friction has 5.7%. Better wording for the table: "That is 14:1 with less gear friction. About 20 and 5 at 15:1 with a two-stage gear."

**Note B.** The same paper has a shorter time that the report leaves out: a lithium iron phosphate pack re-ignited after roughly 2 minutes (p. 388). Better wording: "After powder, three packs re-ignited in about 2, 2.5 and 15 minutes."

## Every row in SOURCES

"Summary" means a web tool read the page for us, so wording was not checked line by line.

| Source | Opened how | Result |
|---|---|---|
| Molicel P42A | Local PDF | Right |
| Molicel P45B, public 1.2 | Local PDF and maker's link | Right. No confidential mark |
| Eaton 1025 | Local PDF, graph by eye | Right |
| Sensata GV24 | Local PDF, pp. 1, 2, 5, 6 | Right: 3,000 A is at 400 V, one cycle |
| Mersen guide | Local PDF pp. 11 to 13 | Right. The online file was too large for our tool |
| Vishay RHA 30406 | Local PDF and link | Right, revision 09-Feb-2026 |
| Vishay pulse guide | PDF from link, pp. 2, 5, 6 | Right |
| TE 1773035 | 2011 PDF and Rev F2 | **Wrong**, item 2 |
| TI BQ76952 | Local PDF and link | Right, same revision |
| moteus electrical guide | Lines 104 to 110 | Right |
| moteus firmware | Both line ranges | Right |
| KEB resistor manual | Local PDF pp. 20 to 22 | Right |
| KEB article | Summary | Right |
| AAIB G-CICF | PDF from link | **Wrong**, item 6 |
| FSRI, Firehouse | Summary | **Wrong**, item 8 |
| NIOSH tests | PDF from link, pp. 384 to 392 | Right |
| MIT guidance | PDF from link, section 7.5 | Right |
| VESC thread 3519 | Summary | Right |
| `near.json`, `near.py` | Read | Right |
| `points.csv:875` | Read | Right |
| `supply.json` | Read | Right |
| Six project pages | Cited lines read | Right for the lines the report lists |
| TI SLUAAN9 | PDF from link, section 3.2 | Right |
| TI SLUAB39 | Local PDF and link, p. 1 | Right |
| Molicel P42B | Local PDF | Right |
| ODrive S1 and Regen Clamp | Summary | Right: 50.5 V. 2.35 V typical, 2.50 V maximum |
| VESC firmware | `mcconf_default.h:71-75` | Right: 1,000 and 1,100 V |
| VESC 803, ODrive 10348 | Summary | Right |
| Technical Safety BC | PDF from link | Right: 16 returned drives |
| Novanta paper | Summary | Right |
| RealMan manual | Summary | Right: 5 Ω for every listed joint |
| Amass XT90PW-M | Local PDF p. 1 | Right |
| Bel 0ACH, MIDI 498 | Local PDFs p. 1 | **Wrong**, item 9 |
| Juarez-Robles 2021 | PDF from link | Right. Add "into a 50 mΩ load" |
| TU Dortmund, two papers | PDFs from links | Right: 80 µF let the arc go on, 320 µF ended it |
| NASA 20250003153 | PDF from link | Right. Add "with 1,300 µF at the load" |
| NREL 44617, 49864 | PDFs from links, pp. 14, 17, 18 and 30 | Right. 49864 p. 30 is a model result |
| NASA 2018 slides | PDF from link, text searched | Right |
| OPSS, two pages | Summary | **Wrong**, item 10 |
| FAA bag tests | PDF from link, pp. 19, 20 | Right: both 100 Wh bags of one maker tore |

## Other checks

- **Confidential sources:** none is cited for a number. The marked P45B sheet is only named as excluded. We found no confidential mark in the Molicel, TE, TI, Eaton, Sensata, Amass, Bel, Littelfuse and Arcol text we searched.
- **Private details:** we found no owner's name, email or home path in the battery folder.
- **Links:** every external link listed in SOURCES answered. The OPSS summary and NREL 49864 each needed a second try.

## Old claims still standing in the detailed pages

The report withdrew these, but the pages it links to still say them. A reader who follows a link meets the wrong version.

| File and line | Still says | Report's position |
|---|---|---|
| `cells.md:12`, `:205`, `fire.md:166` | 4.53 V per cell at the clamp | Withdrawn 1 |
| `cells.md:124` | A pack "tripped" at 42.5 V | Withdrawn 2 |
| `fire.md:68` | 137 A into the pack | Withdrawn 3 |
| `cells.md:22` | Arrangement B looks simpler | Withdrawn 5 |
| `fire.md:193` | MIT allows a water extinguisher | Withdrawn 8 |
| `fire.md:117` | The burned lithium battery was sealed | Item 5 above |
| `clamp.md:3`, `:82` | TE gives no pulse length | Item 1 above |

## What this audit does not cover

- It checks sources, not whether the engineering choice is right.
- We did not rerun any simulation. Stored results were read as they stand.
- Graph readings are by eye. Expect 10 to 15% error.
- Sources cited only inside `cells.md`, `clamp.md`, `fuses.md` or `fire.md`, and not in SOURCES, were not audited. The Arcol weight is the one exception.
