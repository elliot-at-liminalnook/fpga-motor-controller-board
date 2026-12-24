# The supply-cutting board, part by part

**The unproven switch can probably be repaired on paper. Our pages are wrong that only the chip's supply pin can be filtered.** The maker's own newest datasheet draws filters on the current-sense pins too. By hand, a filter of about 1 µs on all four fast pins brings our case under the 60 V/µs limit, if a ceramic capacitor also sits at the switch. The price is a higher peak current in a short. Nobody has simulated or built this.

**Do not order this board yet.** Four other things on it are also open:

1. The current-sense resistor has inductance that our simulation left out. That can break a second limit of the same chip.
2. A short does not switch off the precharge transistor.
3. As drawn, the board gets its own power through the contactor that it must close.
4. No clamp resistor is chosen, and the obvious type is run far beyond its printed overload table.

**A newer chip fits better on paper: TPS4816-Q1.** It has no printed speed limit, reports the direction of the current, and also protects the precharge path. It is slower: 5 µs at most instead of 1.6. The missing speed limit proves little. The present chip was sold for four years before its limit was printed.

Written 2026-12-23, Eastern time. Reading and hand sums only. **Nothing was built, measured or simulated for this page.** Numbers marked "our simulation" come from older project pages.

## Terms

- **Driver:** the chip that switches the big transistors on and off and watches the current.
- **Shunt:** the small resistor that turns branch current into a voltage.
- **Slew rate:** how fast a voltage changes, in volts per microsecond (V/µs).
- **Precharge:** filling the drives' capacitors slowly through a resistor before the main switch closes.
- **Clamp:** a switch and resistor that burn returned braking energy.
- **Hot short:** shorting the output while the switch is on.
- **Absolute maximum:** a limit that must never be passed, not even briefly, unless the maker prints a time.

## Verdict for each part

| Part | Verdict | Why (finding) |
|---|---|---|
| Driver TPS48111-Q1 | **Hold.** Filter all four pins and simulate, or change to TPS4816-Q1 | 1 to 4, 6 to 8 |
| Four CSD19532Q5B transistors | Keep, with a ceramic capacitor at the switch and a limit on how short the wires may be | 3, 4 |
| Shunt, 0.25 or 0.3 mΩ | Value is fine. **Choose the part by inductance too.** The parts list still says 0.5 mΩ | 5, 9 |
| Precharge transistor and 15 Ω | Keep. The program must switch it off itself | 6 |
| Output diodes, 2 x V10P10 | Keep two, not one. Their printed rating does not cover the shortest wire | 10 |
| Clamp comparator TLV3202, driver UCC27517 | Keep | 11 |
| Clamp resistor, 1.0 Ω | **Not chosen.** Ask the maker for a pulse curve | 12 |
| Fuse JJN | Keep. The ratings we quote are right | 13 |
| Contactor GV24, 24 V coil | Keep, but give its coil a supply of its own and a 100 V switch | 14, 15 |

## What it would change in our design

1. **Correct SHORT, LATEST and ARCHITECTURE:** all four pins can be filtered. The maker shows how.
2. **Put a starting point on paper, then simulate it.** Values by hand, all about 1 µs:

   | Pin | Resistor | Capacitor to ground | Note |
   |---|---:|---:|---|
   | VS (supply) | 100 Ω | 0.1 µF | Maker's value, 10 µs |
   | CS+ | 100 Ω (already needed) | 10 nF | Effect on the current reading unknown |
   | CS− | 10 Ω | 100 nF | Pin current of 183 µA shifts the trip by 1.8 mV |
   | ISCP (sets the trip) | 2.2 kΩ (already needed) | 470 pF | Includes the correction for CS− |

3. **Compare with TPS4816-Q1 in the same simulation.** Do not change chips on the datasheet alone.
4. **Put the shunt's inductance in the simulation.** Try 0.2, 0.5 and 3 nH.
5. **Program rule:** when the driver reports a fault, also switch off the precharge at once.
6. **Feed the contactor coil and the board's logic from a small, separately fused supply ahead of the contactor,** or add a start button that bridges it. Otherwise the board cannot start.
7. **Put two of the listed 0.5 mΩ shunts in parallel on the heavy branch.** That gives the 0.25 mΩ of the design page and halves the inductance.
8. **State a minimum wire inductance, about 0.5 µH per heavy branch,** or add a small inductor. Every chip that opens in 4 to 5 µs needs it.

## Findings

### 1. The speed limit is new: it was added in April 2026

- **Claim:** TI added the 60 V/µs line only in revision E. Revisions before it, from January 2022, did not have it.
- **Value:** 60 V/µs maximum on VS, CS+, CS− and ISCP. No test condition and no shortest duration are printed.
- **Source:** [TI SLUSEE5E](https://www.ti.com/lit/ds/symlink/tps4811-q1.pdf), limit p. 7, change list p. 42.
- **Type:** maker's specification. **Confidence:** high, read directly.
- **Affects:** `topics/SHORT.md`, `topics/LATEST.md`, `ARCHITECTURE.md`.
- **What it means:** the maker does not say why it was added. A forum thread whose title reports a chip failing during short-circuit protection exists (see sources). We could not open it, so the link between the two is a guess.

### 2. The maker shows filters on the sense pins

- **Claim:** The same revision adds a section on capacitors and ferrite beads at CS+ and CS−. It gives formulas that correct the trip for the added resistance.
- **Value:** capacitors between the pins and from each pin to ground, 10 pF to 100 nF. Supply filter 100 Ω with 0.1 to 10 µF.
- **Source:** SLUSEE5E sections 9.4 and 9.5, pp. 37–39, equation 31, figure 9-18, table 9-3.
- **Type:** maker's specification for the parts. **Confidence:** high that the filters are allowed. Medium that they cure our case: TI offers them against radio noise and false trips, not against the 60 V/µs limit.
- **Affects:** `topics/SHORT.md:138`, `topics/LATEST.md:103`, `ARCHITECTURE.md:139`.

### 3. By hand, 1 µs on every pin is enough, but only together with the ceramic capacitor

- **Claim:** After a simple filter the voltage can never move faster than the step divided by the filter time.
- **Value, with a 1 µs filter:**
  - Step from 37.8 to 54 V: 16.2 V ÷ 1 µs = **16 V/µs**. Passes.
  - Worst step, from 0 to 54 V: **54 V/µs**. Passes with little room.
  - Without the ceramic capacitor, 0 to 104 V: **104 V/µs**. Fails.
- **Trip shift:** 10 Ω x 183 µA = 1.8 mV of 40 mV. Over the printed 160 to 200 µA it is 1.6 to 2.0 mV, so most of it can be corrected. New trip resistor: (40 mV + 1.83 mV) ÷ 15.6 µA − 464 Ω = 2,217 Ω.
- **Source:** voltages from our simulation in `topics/SHORT.md:131-135`. Pin currents SLUSEE5E p. 9, equation 31 p. 38.
- **Type:** estimate. **Confidence:** medium. The formula is exact for one resistor and one capacitor. Real pins, tolerances and ground noise are not in it.
- **Affects:** the branch board design.

### 4. The filter costs current, still inside the printed pulse rating

- **Claim:** One more microsecond raises the peak by about 70 A with 0.5 µH of wire and by about 270 A with 0.1 µH.
- **How:** the project's own formula, I = 3024 − (3024 − trip) x e^(−time x 12.5 mΩ ÷ L). It gives 292 and 696 A for today's design. Our simulation gave 293 and 698 A, so the formula holds.

| Driver, slowest opening | Highest trip | Peak, 0.5 µH | Peak, 0.1 µH |
|---|---:|---:|---:|
| TPS48111, as now, 1.6 µs | 180 A | 292 A | 696 A |
| **TPS48111 with 1 µs filter, 2.6 µs** | 180 A | **359 A** | **969 A** |
| TPS4813, 4 µs | 192 A | 462 A | 1,306 A |
| TPS4816, 5 µs | 168 A | 504 A | 1,495 A |

- **Limit:** four transistors, 400 A each for at most 100 µs, so 1,600 A if they share perfectly and stay cool (TI SLPS414B p. 1).
- **Type:** estimate. **Confidence:** medium for the ranking, low for the last column. All rows use a 0.25 mΩ shunt. A filter adds roughly its own time constant only while the current rises steadily.
- **Affects:** `topics/SHORT.md`. **With 4 or 5 µs, do not accept wire of 0.1 µH.**

### 5. The shunt's inductance can break a second limit: ±0.3 V between the sense pins

- **Claim:** Our branch simulation treats the shunt as a pure resistor. A real one adds a voltage equal to its inductance times the rate of current change.
- **Value:** the Bourns shunt in our parts list, size 3920, is only promised to be **below 3 nH**. We use 3 nH here. (The smaller 2512 size is promised below 2 nH.)
  - Rising short, 0.1 µH wire: 37.8 V ÷ 0.1 µH = 378 A/µs. Times 3 nH = **1.13 V**. The pins allow 0.3 V.
  - Rising short, 0.5 µH: 76 A/µs, so 0.23 V. Passes, but is far above the 40 mV trip.
  - Opening 293 A in an assumed 0.1 µs: 2,930 A/µs. Even 0.2 nH then makes **0.59 V**, in the negative direction.
- **Source:** Bourns CSS2H-2512 and CSS2H-3920 datasheets, p. 1 (material R). Pin limit SLUSEE5E p. 7. Missing from our model: `independent/commercial/studies/short/branch.py`, function `switch`.
- **Type:** maker's specification for the parts, code reading for our model, estimate for the voltages. **Confidence:** high that it is missing, medium for the size.
- **Softening it:** the chip also allows 100 mA between the two pins for 1 ms (p. 7). The 100 Ω at CS+ limits the current. TI does not say whether that excuses the voltage. The filter of finding 3 also slows this pulse.
- **Affects:** `topics/SHORT.md:120`, which counts only resistance (0.17 and 0.20 V).

### 6. A short does not switch off the precharge transistor

- **Claim:** On overcurrent or short circuit the TPS48111 opens the main switch only. The precharge output stays as it was.
- **Value:** 37.8 V ÷ 15 Ω = 2.5 A keeps flowing, and the resistor burns 37.8² ÷ 15 = **95 W** until the program acts.
- **Second effect:** in the maker's board the precharge path starts ahead of the shunt. Wired that way, our current reading does not see it.
- **Source:** SLUSEE5E p. 23, note. Evaluation board SLUUCK8A p. 3, schematic.
- **Type:** maker's specification. **Confidence:** high.
- **Affects:** `topics/STOPBOARD.md:240`, which does not say when precharge ends, and the program in `topics/BOARDFIRMWARE.md`.

### 7. TPS4816-Q1 answers three of our problems, at the cost of speed

| | TPS48111-Q1 | TPS4816-Q1 | TPS4813-Q1 |
|---|---|---|---|
| Printed speed limit on supply-side pins | 60 V/µs | none printed | none printed |
| Working supply | 3.5–80 V | 3.5–95 V | 3.5–95 V |
| Pins to ground | −1 to 100 V | −65 to 100 V | −65 to 100 V |
| Between sense pins | −0.3 to 0.3 V | −0.3 to 0.4 V | **−1 to 100 V** |
| Opens on a short, at most | **1.6 µs** | 5 µs | 4 µs |
| Current reading | yes, direction not described | **yes, both directions, with a direction pin** | none |
| Precharge path has its own short trip | no | **yes** | not checked |
| Self-test of the short-circuit trip | none found | not found | **yes, one pin** (TPS48130) |
| Can stay off after a trip | yes, with a resistor | yes | yes |

- **Why direction matters:** our rule for the contactor needs current *out of* the battery only. `topics/VIRTUALJOINT.md:224` records a simulated robot that lost all power because the direction was not known.
- **Why the self-test matters:** our start test never checks that the short-circuit trip works.
- **Sources:** SLUSEE5E pp. 7–10. [TPS4816-Q1, SLUSFM0](https://www.ti.com/lit/ds/symlink/tps4816-q1.pdf), May 2025, pp. 7, 11, 25, 37. [TPS4813-Q1, SLUSF07](https://www.ti.com/lit/ds/symlink/tps4813-q1.pdf), December 2024, pp. 5–8, 22.
- **Type:** maker's specification. **Confidence:** high for the numbers. **Low that they are immune to fast edges.** TPS4811 had no printed limit either until April 2026 (finding 1). We found no such line in TPS1200, TPS1210, TPS1211 or TPS1213.
- **Affects:** `topics/STOPBOARD.md` parts table, U9.

### 8. TI measured this chip opening a hot short, at about a fifth of our current

- **Claim:** The evaluation board opened a shorted output cleanly. The test does not cover our case.
- **Value, read by eye from the plot:** about 48 V, peak about 53 A, rising about 100 A/µs for 0.5 µs. That means about 0.5 µH in the path. The output fell about 48 V in roughly 0.1 µs.
- **What is missing:** the plot shows neither supply-side pins nor their speed. Our calculated peak is 292 A at the same inductance.
- **A clue for finding 5:** the fault signal fell after about 0.13 µs, at roughly 13 A. The board is set for 60 A. Inductive voltage at the shunt is the likeliest reason, but we cannot prove it.
- **What the board has:** 100 Ω at CS+, 1 nF between ISCP and CS−, nothing in line with CS−, and 10 µF ceramic at the input. VS is fed through diodes from both input and output.
- **Source:** [TI SLUUCK8A](https://ti.com/lit/pdf/sluuck8), p. 3 schematic, p. 10 figure 5-9, parts list.
- **Type:** measured, by the maker. **Confidence:** high that the test exists, medium for values read by eye, low for the clue.
- **Affects:** `MARKET.md:124`, which is right to say "unproven on a hard short".

### 9. The parts list and the design page disagree on the shunt

- **Claim:** The list has 0.5 mΩ, the design has 0.25 mΩ. With the design's trip setting the listed part stops a healthy robot.
- **Value:** 35 mV ÷ 0.5 mΩ = **70 A**. The heavy branch can draw 77 A in normal work.
- **Source:** `independent/commercial/architecture/supervisor_bom.csv:4`; `topics/STOPBOARD.md:228`; trip range SLUSEE5E p. 9.
- **Cure:** the listed family (Bourns CSS2H-3920) shows no 0.25 mΩ value. Two 0.5 mΩ parts in parallel give it. Another trip resistor would also stop the false trip.
- **Type:** code reading and estimate. **Confidence:** high.

### 10. The output diodes are used beyond their printed surge rating with very short wires

- **Claim:** After the switch opens, the short's current runs on through these diodes.
- **Value:** V10P10 is rated 180 A for one 10 ms half wave. Two diodes sharing 292 A carry 146 A each, which is inside. Sharing 696 A they carry 348 A each, which is not.
- **Heat check:** 348 A falling to zero in at most about 0.12 ms gives 348² x 0.00012 ÷ 3 = 4.8 A²s. The printed rating equals 180² x 0.01 ÷ 2 = 162 A²s. So the heat is small. The peak itself is not covered by any printed curve we found.
- **Source:** Vishay V10P10, document 89006, p. 1. The 0.12 ms is our estimate.
- **Type:** maker's specification and estimate. **Confidence:** medium.
- **Affects:** `topics/STOPBOARD.md:233`, which says "an output diode". The parts list has two.

### 11. The clamp's comparator and gate driver hold up

- **Claim:** Both parts do what our pages assume, and both fail towards "clamp off".
- **Value:** the comparator's offset is at most 5 mV at 25 °C. At a 2.5 V reference and 40.8 V that is 5 mV x 16.3 = 82 mV. Our allowed band is ±0.4 V. The gate driver holds its output low when its supply is too low or its inputs float.
- **Source:** TI SBOS561C (TLV3201, TLV3202), electrical table. TI UCC27517 datasheet, pp. 1–5.
- **Type:** maker's specification, and an estimate for the 82 mV. **Confidence:** high. The reference and divider errors are extra, and no part is chosen for them.
- **Affects:** `topics/STOPBOARD.md`, limit `clamp_on`.

### 12. No clamp resistor is chosen, and a common type is not specified for this job

- **Claim:** Every normal clamp pulse is beyond the overload table of the 50 W aluminium-cased resistor in our files.
- **Value:** 40.8² ÷ 1.0 Ω = 1,665 W, or **33 times** the rated 50 W, for 30 to 43 ms (50 to 72 J). Stuck on, 37.8² = 1,429 W, or 29 times. The table ends at 12 times for 2 s. For shorter pulses the maker writes to ask him.
- **Against alarm:** 12 x 50 W x 2 s = 1,200 J is allowed. At 1,429 W our stuck clamp reaches that energy after 0.84 s. The board cuts after 20 ms, or 29 J. So it probably survives, but that is an inference.
- **Source:** Vishay Sfernice RH series, document 50013, December 2026, pp. 1–3.
- **Type:** maker's specification and estimate. **Confidence:** high for the table, medium for the inference.
- **Affects:** `topics/STOPBOARD.md:289`, which speaks of the energy "it is rated for", 50 to 72 J. That is a requirement in PACKAGE, not the rating of a part.
- **Also:** the resistor is wound wire, and its inductance is not printed. Keep the diode across it. A low-inductance version (RHNI) is offered.

### 13. The fuse numbers are right

- **Claim:** JJN fuses of 15 to 600 A are rated 160 V and break 20 kA of direct current.
- **Source:** Eaton Bussmann technical data 1025, December 2016, p. 1.
- **Type:** maker's specification. **Confidence:** high for the rating. The sheet is ten years old, and we did not find out whether a newer one exists.
- **Affects:** `topics/SHORT.md`, confirmed.

### 14. The contactor's 12 ms is right, but its coil switch needs a 100 V rating

- **Claim:** The 24 V coil has a built-in voltage limiter. While it switches off, the coil pushes back with 55 V.
- **Value:** the switch in our contactor loop sees up to about 24 + 55 = **79 V**. The brake switch type on the same board, TPS1H200A, is limited to 40 V and must not be reused here.
- **Release:** 12 ms at most for every coil type, at 25 °C.
- **Extra diode:** do not add one across the coil. A maker's note is reported to show 9–11 ms growing to 39–44 ms on a sister type. We saw only a search summary of it.
- **Break limit:** 3,000 A at 400 V, for **one** operation. Replace the contactor after it has opened a full short.
- **Source:** Sensata GV24 datasheet, pp. 1–2.
- **Type:** maker's specification. The diode effect is unverified. **Confidence:** high, except the diode times: low.
- **Affects:** `topics/STOPBOARD.md:75`, where the switch has no part or rating.

### 15. As drawn, the board cannot start itself

- **Claim:** The drawing puts the 24 V supply, and the logic behind it, after the contactor. The contactor coil needs the board's order to close. No page we read names another supply.
- **Second effect:** the start test "contactor drops when asked" would switch the board off in the middle of its test.
- **Current:** the 24 V coil needs up to 1.6 A for 75 ms, then 0.1 A. One brake coil takes 2.5 A. Together that is 4.1 A, above the 3 A that the 24 V converter gives for sure. Never do both at once.
- **Source:** `topics/STOPBOARD.md:34` to `:36` and `:234` for the supply, `:249` for the start test; Sensata GV24 p. 2.
- **Type:** reading of our own drawing. **Confidence:** medium. The author may have meant a separate supply and not written it down.

### 16. TI's own supply protection for servo drives does not prove a short either

- **Claim:** TI published a tested 48 V input board for small servo drives with an LM5069. Its report lists tests for overvoltage, undervoltage, reversed supply, reverse current and heat. It lists **no short-circuit test.**
- **Value:** the text gives 23 A as the limit and 27 A in the equation, with a 2 mΩ shunt.
- **Why not copy it:** LM5069 opens a short in 1.2 µs at most, which is good. But its output pin allows only −1 V for 1 ms, and it first tries to *limit* the current at 48.5 to 61.5 mV. That holds the transistors half on, where parallel ones share badly.
- **Source:** [TIDUES3](https://ti.com/lit/pdf/tidues3), pp. 13–14 and section 3.2. TI SNVS452G, pp. 4–6.
- **Type:** maker's specification and measured. **Confidence:** high.

### 17. An open robot supply board exists, and its maker gave up on a hot-swap chip

- **Claim:** The maker of moteus sells an open supply board with soft start. His first new version used a TI LM5066. He dropped it because its current reading was too noisy.
- **Value:** the current boards are listed for 45 A continuous and 90 A peak. One accepts 10–44 V, the other 10–54 V. Its overcurrent breaker is reported at 100 A.
- **Source:** [mjbots/power_dist](https://github.com/mjbots/power_dist), front page, Apache-2.0. Blog index, April 2021 and September 2024.
- **Type:** vendor claim. **Confidence:** medium. We did not read its schematic, and found no short-circuit measurement.
- **Affects:** our heavy branch peaks at 77 A, so this board is worth a proper reading before we draw our own.

## Contradictions with our pages

| File and line | It says | The source says |
|---|---|---|
| `topics/SHORT.md:138` | The filter helps the supply pin only. Sense pins must follow the shunt | TI draws filters on the sense pins and gives the correction (SLUSEE5E pp. 37–39) |
| `topics/LATEST.md:103` | Same | Same |
| `ARCHITECTURE.md:139` | "A filter protects only the supply pin" | Same |
| `topics/SHORT.md:120` | 0.17 and 0.20 V between the sense pins in a short | Resistance only. A 3 nH shunt can add 1.13 V |
| `supervisor_bom.csv:4` | One 0.5 mΩ shunt | STOPBOARD uses 0.25 and 0.3 mΩ |
| `supervisor_bom.csv:16` | 24 V converter fed *after* the cut | `topics/STOPBOARD.md` feeds it *before* Q7 |
| `topics/STOPBOARD.md:289` | 50 to 72 J is what the clamp resistor "is rated for" | No part is chosen. The RH50 table does not cover the pulse |
| `topics/STOPBOARD.md:34`, `:249` | Board power comes after the contactor, and the board tests the contactor | The two cannot both work without another supply |
| `topics/STOPBOARD.md:233` | One output diode | The parts list has two, and two are needed |

## Evidence against this page's own advice

- **The whole board may be premature.** The page [against the boards](against.md) argues for fuses and a contactor first. Nothing here refutes that.
- **A filter can hide a real short for longer.** It delays the trip exactly when the current rises fastest.
- **Slower chips lose the main advantage of an electronic switch.** With 0.1 µH, TPS4816 comes within 7% of the transistors' ideal rating.
- **TPS4816 is young.** Its only datasheet we found is from May 2025. A limit could be added later, as happened to TPS4811.
- **TI's own evaluation board leaves CS− unfiltered** and opened a short. So the limit may be cautious. The test current was only about 53 A.

## What remains unknown

1. Why TI added the limit, how long an edge must last to count, and what breaks.
2. Whether a capacitor at CS+ upsets the chip's current reading. TI draws one but gives no stability rule.
3. The real inductance of a 0.25 mΩ shunt with its sense tracks.
4. Whether TPS4816 or TPS4813 tolerate thousands of V/µs. **Nobody seems to have published this.** We searched the web for the chip names with "slew rate", "60 V/µs" and "hot short", and searched six datasheets. The web search quota then ran out.
5. How evenly four transistors share 300 to 1,000 A while opening.
6. Which supply starts the board.
7. Whether switching the 40 A clamp can trip the branch switch through the shunt's inductance.

## Experiment cards

*Proposals only. No hardware step here is approved for use. Each needs the owner's written yes first.*

### Card A. Do four filters keep the driver inside every pin limit?

- **Why:** it decides whether the branch switch survives on paper.
- **Method:** repeat the hard-short simulation of `studies/latest` with the four filters of this page, 10 µF ceramic, and a shunt with 0.2, 0.5 and 3 nH. Record speed at VS, CS+, CS− and ISCP, voltage between CS+ and CS−, and peak current.
- **Expected by hand:** 16 to 54 V/µs, and 359 A (0.5 µH) or 969 A (0.1 µH).
- **Would change our minds:** over 60 V/µs or over 0.3 V in any case with 0.5 µH.
- **Load:** light. **Priority:** 1.

### Card B. TPS4816 against the filtered TPS48111

- **Why:** the newer chip solves the direction and precharge problems.
- **Method:** same circuit, opening after 5 µs, wire of 0.1, 0.2, 0.5 and 1 µH.
- **Expected by hand:** 1,495 A, 935 A, 504 A and about 340 A.
- **Would change our minds:** over 800 A at 0.5 µH, half the ideal rating.
- **Load:** light. **Priority:** 2.

### Card C. Can the clamp trip the branch switch by mistake?

- **Why:** a false trip drops loaded joints onto their brakes.
- **Method:** simulate the clamp switching 41 A in 0.1, 0.3 and 1 µs, with 1 mF at the drives and the shunt's inductance.
- **Expected by hand:** if all of it reached the shunt in 0.1 µs, 410 A/µs x 0.2 nH = 82 mV, above the 35 mV trip. The drives' capacitors should supply most of it.
- **Would change our minds:** any trip with a 1 µs filter.
- **Load:** light. **Priority:** 3.

### Card D. A hot short on the maker's board

- **Why:** only hardware settles the pin limit.
- **Method:** a current-limited supply with a charged capacitor, no motor and no joint, remote operation behind a cover. Start at 50 A peak. Probe VS, CS+, CS− and ISCP. Repeat with the filters.
- **Expected by hand:** unfiltered CS− above 60 V/µs. Filtered below 54 V/µs.
- **Would change our minds:** unfiltered pins already below 60 V/µs, or a chip that drifts after 100 shorts.
- **Load:** hardware, and only after the owner approves it. **Priority:** 4.

### Card E. Does the clamp resistor survive its real pulse?

- **Why:** no printed rating covers it.
- **Method:** first read pulse curves of thick-film and wound resistors. Then 1,000 pulses of 72 J in 43 ms, spaced for cooling. Record the resistance.
- **Expected by hand:** 72 J per pulse against 1,200 J allowed in 2 s: survives.
- **Would change our minds:** a drift above 1%.
- **Load:** hardware. **Priority:** 5.

## Sources opened

| Source | What we read |
|---|---|
| TI SLUSEE5E, TPS4811-Q1, April 2026 | Limits, timing, trip, precharge note, noise section, layout, change list |
| TI SLUUCK8A, TPS48111 evaluation board, December 2022 | Schematic, parts list, hot-short figure |
| TI SLUSFM0, TPS4816-Q1, May 2025 | Limits, timing, current direction, supply advice |
| TI SLUSF07, TPS4813-Q1, December 2024 | Limits, timing, trip table, self-test |
| TI TPS1200-, TPS1210-, TPS1211-, TPS1213-Q1 datasheets | Searched for a speed limit only: none printed |
| TI SNVS452G, LM5069, January 2020 | Limits, breaker and current-limit timing |
| TI SLVSHO1B, TPS1689, October 2026 | Limits. This integrated switch prints 100 V/µs on its input pins (p. 7), so such limits are not unique |
| TI SLPS414B, CSD19532Q5B, May 2017 | Ratings, charge, safe area and avalanche charts |
| TI SLUAB39, January 2026 | Why high-side switches overheat when opening a short: a slow gate against a negative output |
| TI TIDUES3, December 2019 | Supply protection design and list of tests |
| TI SBOS561C, TLV3202; TI UCC27517 datasheet | Offset; output state without supply |
| Bourns CSS2H-2512 and CSS2H-3920 datasheets | Inductance limits |
| Vishay 89006, V10P10 | Surge rating |
| Vishay 50013, RH resistors | Power and overload table |
| Eaton 1025, JJN | Voltage and breaking ratings |
| Sensata GV24 datasheet | Coil table, break current |
| mjbots blog, part 3 and post index; project front page | Read through a page summariser, not word for word |
| Our own `branch.py`, `sources.tsv`, `supervisor_bom.csv`, and the pages named above | Model contents and values |

**Could not open:**

- TI forum thread "tps4811 q1 short circuit protection caused device failure" (number 1541268), and two related threads. The site refused access. We know the titles and a search summary only. It mentions a suggested diode in the ground pin.
- Sensata/Gigavac note AN-003 on coil suppression. The site refused access. Its times above come from a search summary. The saved file `gigavac-an003.pdf` in the local datasheet folder is an error page, not the note.
- mjbots blog part 4 on the failed designs. The fetch limit was reached. Its content comes from the index page.
