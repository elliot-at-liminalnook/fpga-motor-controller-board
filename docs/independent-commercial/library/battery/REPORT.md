# Battery, braking energy and fire: add a main fuse, rate the clamp resistor in joules, and do not buy a pack yet

Written and corrected 2026-12-23. Reading and hand arithmetic only. Nothing was built or measured. Project numbers are simulation or estimates.

## The answer

- **Do not buy a pack.** Nine cells in series stay the provisional choice. The number side by side is open.
- **The voltage budget is tighter than our pages say.** At 15:1, two heavy joints peaking together leave 19 to 20 mΩ for battery and wire, not 35.
- **Put a main fuse at the battery's plus terminal,** before the contactor. Its size stays blank.
- **Rate the clamp resistor in joules:** about 165 J in 0.2 s, 1.8 kW peak. The *clamp* switches it across the supply to burn braking energy.
- **Expect the battery to refuse charge.** Its protection board (*BMS*) can block charging when the pack is full, cold or hot.
- **Keep lithium off the first bench.** No fuse or contactor stops a burning cell.

## What it changes in our design

1. State pack resistance, wire resistance and lowest resting voltage together (finding 1).
2. Order: battery, main fuse, contactor, branch fuses (2).
3. Clamp resistor: 1.0 Ω, about 165 J in 0.2 s (3).
4. Write "sealed **lead-acid**, not lithium" in our pages and programs (8).
5. Put "on smoke, leave" in the pack buying and charging rules (9).

## Findings

**1. At 15:1, battery and wire may have 19 to 20 mΩ for two heavy joints, about 5 for eight.**
- By hand, bad day, empty pack resting at 26.1 V: a 1.0% margin means 24.8 / 1.010 = 24.55 V is needed. That leaves 1.55 V. At 956 W a joint draws 38.9 A, and 1.55 / 77.9 = 19.9 mΩ.
- A *string* is nine cells in series. One of Molicel P42A is 9 × 16 = 144 mΩ. Eight strings are 18 mΩ, which leaves 1 to 2 mΩ for all wiring.
- With an empty limit near 3.1 V a cell, not our 2.9 V, four strings pass.
- Our stored robot runs draw at most 41.6 A and return at most 8.5 A. They cover no running or stumbling.
- Source: `studies/legratio/points.csv:875`, `studies/latest/near.json`, `studies/robotpack/results/`, P42A sheet p. 1. Type: estimate from our simulation. Confidence: medium, because we kept the 14:1 watts.
- Affects: `topics/LATEST.md`, `topics/ROBOTPACK.md`.

**2. A main fuse is missing, and must protect the contactor too.**
- Mersen puts the fuse at the source. The contactor breaks only what the fuse cannot (guide pp. 12, 13).
- The size needs a chosen pack, cable and heating (RMS) current. JJN-200 came from 358 A, a sum of all peaks. Behind a small pack it may not melt.
- Look at JJN, 15 to 600 A, rated 160 V and 20 kA DC (Eaton 1025 p. 1), and "gBat" battery fuses, which clear from twice their rating.
- Type: maker's guidance. Confidence: high for the order, none for a size.
- Affects: `topics/STOPBOARD.md`, `topics/SHORT.md`. Details: [fuses](fuses.md).

**3. The label "50 W, 1 Ω" hides a large difference in joules.**
- Vishay RHA050: 17.4 J under 100 ms ([30406](https://www.vishay.com/docs/30406/rha.pdf) p. 4). TE HSA50: about 140 J. TE HSC100: about 360 J (1773035 pp. 2, 3, read by eye).
- We need 27 J for the design stop. One clamp taking everything gets 154 J at 14:1, and 6 to 8% more at 15:1.
- HSC100 is the first candidate, unproven. TE's current sheet ([Rev F2, 09/26](https://www.te.com/commerce/DocumentDelivery/DDEController?Action=showdoc&DocId=Data+Sheet%7F1773035%7FF%7Fpdf%7FEnglish%7FENG_DS_1773035_F.pdf), p. 3) gives its pulse graphs for 200 ms. It states no start temperature or number of pulses beside them.
- Vishay's figure is for under 100 ms, so the comparison is not like for like.
- Type: maker's specification. Confidence: medium. Affects: `topics/PACKAGE.md`. Details: [clamp](clamp.md).

**4. At 15:1 the 1.0 Ω clamp has 14% to spare, not 23%.**
- By hand, a branch returns 2 × 704 + 57 = 1,465 W. The clamp takes 40.8² / 1.0 = 1,665 W. That leaves 14% at job speed, or 6% with the worst parts.
- With the arms at their speed limit of 7.5 rad/s, about 7% is left with normal parts and nothing with the worst.
- A stored run with 1,593 W a branch peaks at 42.3 V, so keep 1.0 Ω and correct the text.
- Source: `studies/package/supply.json`, scaled in [REVIEW](REVIEW.md). Type: estimate. Confidence: medium. Affects: `topics/PACKAGE.md`.

**5. A battery that refuses charge is a normal state.**
- TI's example BMS stops charging above 4.30 V after 500 ms, above 8 A after 160 ms, and below 0 °C (SLUSE13B p. 68). P42A may be charged only from 0 to 45 °C.
- A 40 ms stop ends before either delay. A slow one may not.
- The robot computer, not the stop logic, should read cell voltage and temperature and limit work. Ask for this when buying.
- Type: maker's example. Confidence: high for the numbers, medium for a bought pack. Affects: `topics/REGEN.md`. Details: [cells](cells.md).

**6. Both ways of handling returned energy stay open.**
- A: the battery takes it. Stop charging near 3.95 V a cell. Its current limit still applies.
- B: a one-way switch sends it all to the resistor. A dead clamp then matters at every strong stop: 52.9 V in our stored result, 1.1 V under the drives' limit.
- Type: estimate. Confidence: medium, no pack chosen. Affects: `ARCHITECTURE.md`.

**7. A thermal cut-out is no protection for a stuck clamp.**
- Stuck on, 1.0 Ω burns 1,429 W. An HSC100 reaches its limit in 1.75 s by TE's overload graph, or 0.25 s by its pulse graph. The case takes about 7 s to reach 120 °C.
- The board's 20 ms check stops it at 29 J, with the branch switch and contactor behind it.
- Source: TE 1773035 p. 3 for the 1.75 s. The 7 s is our estimate from the 115 g weight of a similar Arcol HS100F (HSF sheet, p. 1), 0.9 J per gram and kelvin, and a 25 °C start.
- Type: estimate. Confidence: medium, curves read by eye. Affects: `ARCHITECTURE.md`.

**8. A 12 V battery sold to replace a sealed lead-acid one can be lithium.**
- A 60.7 Wh lithium battery, fitted in place of a sealed lead-acid one, burned in an aircraft. Switching it off did not stop the smoke. The cause was not found ([AAIB](https://assets.publishing.service.gov.uk/media/65d614c5188d77001103883a/Ikarus-C42-FB80-Bravo_G-CICF_04-24.pdf)).
- Type: official investigation. Confidence: high. Affects: `MEASURE.md`, `topics/FIRSTJOINT.md`, `firstjoint/record.py`, `noise.py`.

**9. Smoke may leave ten seconds.**
- An overcharged 1.2 kWh scooter pack lit 13 s after first smoke in the open, and within 10 s of sustained gas in a room. Its BMS had been bypassed. Packs heated from outside smoked for over 5 minutes.
- Leave the room. Do not walk the robot to safety. After dry chemical powder, three packs re-ignited in about 2, 2.5 and 15 minutes.
- Type: measured, few tests. Confidence: high for the range. Affects: `topics/ROBOTSTOP.md`. Sources: [fire](fire.md).

**10. The moteus regeneration limit adds heating current and leaves the braking request alone.**
- At our 60 A limit it burns about 130 W in a cold winding, or 146 W with the drive's own resistance, out of 647 W. A warm winding burns somewhat more. Leave it off, as now.
- Source: `bldc_servo_structs.h:663-669`. Type: code reading for the behaviour, estimate for the watts. Confidence: high. Affects: `topics/PACKAGE.md`.

## Contradictions with our pages

| File and line | It says | We found |
|---|---|---|
| `topics/LATEST.md:112` | 35 and 8.7 mΩ | That is 14:1 with less gear friction. About 20 and 5 at 15:1 with a two-stage gear |
| `topics/STOPBOARD.md:34` | Battery, contactor, fuse | Contactor and cable unprotected |
| `topics/PACKAGE.md:26` | About 50 J, 72 J | `LATEST.md:107` finds 154 J |
| `topics/PACKAGE.md:139` | The limit takes braking torque away | Finding 10 |
| `ARCHITECTURE.md:155` | Thermal cut-out for a stuck transistor | Too slow. The contactor works |
| `MEASURE.md:127`, `topics/FIRSTJOINT.md:188` | "Small sealed 12 V battery" | Must say lead-acid |

## What remains unknown

- Heating (RMS) battery current, and any motion harder than our stored runs.
- How a real BMS acts when current reverses. Web search ran out.
- GV24 breaking current in reverse, and any 9-cell pack with a one-cell fire test.
- Start temperature, pulse shape and pulse count behind TE's graphs.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

| Question | Why | Method | By hand | Changes our minds | Load, priority |
|---|---|---|---|---|---|
| RMS battery current? | Sets pack and fuse | Read stored peaks, then log RMS and one harder motion | Peak near 42 A | A peak far above that | Light to heavy, first |
| BMS opens while braking? | Likely case | Add a charge switch to the model | 42 V, or 53 V with a dead clamp | Over 54 V, clamp working | Light, high |
| Is 165 J enough? | A hard landing puts 196 J into four clamps | Rerun with one low threshold | About 104 J in one | Over 165 J | Light, medium |
| Does the resistor survive? | Graph lacks start temperature and pulse count | Ask TE, then shielded pulses, no motor | Under 1% drift | Over 5% | Hardware, before any pack |

## What changed after review

**Fell in the second reviews** (votes in [SECOND](SECOND.md))
- "Two joints need 8 strings; four fail." Four pass with a higher empty limit.
- JJN-200 as the main fuse size.
- Battery signals into the stop logic. They go to the robot computer.
- 0.82 Ω, and an urgent 15:1 rerun.

**Withdrawn earlier**
- "4.53 V per cell" at the clamp. That is supply voltage over nine. Cells reach about 4.45 V.
- A user's pack "tripped at 42.5 V". He feared it. Nobody reported it.
- 137 A into the pack. Working clamps limit it to 67 to 100 A.
- A clamp fuse is "plausible", and arrangement B "looks simpler".
- MIT "allows water". Section 7.5 lists powder, CO2 and foam, then water for cooling.

## Corrected after the citation audit

- TE's pulse length: 200 ms is stated in the current sheet. Two earlier checkers read it there. TE's site refused this pass, so we rely on them.
- Clamp margin: the condition "at job speed" and the 7.5 rad/s case were added.
- The 7 s case time now names its real source, an Arcol part.
- "Sealed" describes the lead-acid battery that was replaced, not the lithium one.
- 130 W is for a cold winding, not a maximum.
- `LATEST.md:112` differs by gear friction as well as ratio.
- A third pack re-ignited, after about 2 minutes.
- The smoke times now name their start points.
- In SOURCES: the TE, AAIB, FSRI and Firehouse, MIDI and Bel, and OPSS rows.
- In the detailed pages: withdrawn claims and words about a marked battery specification were removed.
- Rejected: none. All ten corrections were applied.
