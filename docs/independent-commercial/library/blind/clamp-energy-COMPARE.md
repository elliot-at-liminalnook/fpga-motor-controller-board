# Comparison: the blind braking energy against our clamp

**The power agrees. The energy does not: the blind page gets 100 J per stop and our model gets 27 J.** The difference is the inertia, not the method. We gave each leg joint 0.18 kg·m² of load. The blind page was given 1.7 kg·m² in all. With equal inputs the two methods agree within about 7 %.

**Our 1.0 Ω and 1.8 kW can stay. Our rating of "about 50 J, 72 J at 1.5 times job speed" is too low for a real hip and should rise to at least 170 J.** Our own robot study already says 0.18 is too light for a hip.

All values are our simulation or hand estimates. Nothing was measured, and no code was run for this page.

## The two values

A *clamp* is a resistor switched across the supply to burn the energy braking motors send back. A *branch* is one fused part of the supply.

| | Blind page | Ours |
|---|---|---|
| Case | Two leg joints stop, battery takes nothing | Two leg and two arm joints on one branch stop, battery opens |
| Inertia at each leg joint | 1.7 kg·m² (given) | 0.29 kg·m²: load 0.18, rotor through 14:1 gear 0.107 |
| Start speed of the leg joints | 10 rad/s (its own choice) | 12 rad/s (job speed) |
| Peak power returned | 1.3 kW (1.0 to 1.3) | 1,352 W, of which 647 W per leg joint |
| **Energy into the resistor, one stop** | **100 J (65 to 300)** | **26.8 J** |
| Harder cases | 296 J at 15 rad/s, 565 J at 20 rad/s | 48.9 J hard landing, 71.8 J at 1.5 times job speed |
| Energy to design for | 170 J, no losses assumed | "About 50 J", 72 J at 1.5 times job speed |
| Resistor | At most 1.36 Ω at 42 V | 1.0 Ω, on at 40.8 V, peak 42.3 V |

Our sources:

- [STOPBOARD](../../topics/STOPBOARD.md), limits table: `clamp_on`, `clamp_peak`, `clamp_time`. It quotes the rating and does not derive it.
- [PACKAGE](../../topics/PACKAGE.md), parts table, "Clamp" row: the 1.8 kW, 50 J and 72 J.
- `independent/commercial/studies/package/supply.json`, nine cells and "cases": 26.8, 48.9 and 71.8 J.
- `independent/commercial/studies/gearing/catalog.py`, `JOBS`: 0.18 kg·m² and 12 rad/s.

## Do they agree?

**Peak power: yes, but this is not independent proof.** The blind page was handed 0.65 kW per joint. It did add one useful check: this motor cannot return 0.65 kW below about 8.8 rad/s.

**Energy: no, by a factor of 3.7.** Motion energy is ½ × J × w². Per leg joint:

- Ours: ½ × 0.2865 × 12² = 20.6 J.
- Blind: ½ × 1.7 × 10² = 85 J, which is 4.1 times more.

**The methods agree when the inputs match.** Both checks are by hand, for two leg joints:

| Inputs | Blind method | Our method |
|---|---:|---:|
| 0.2865 kg·m², 12 rad/s | 28.8 J | 26.8 J (stored result, with two arms) |
| 1.7 kg·m², 10 rad/s | 100 J | 103 J |
| 1.7 kg·m², 12 rad/s | not worked out | 163 J |

How the 103 J was found, at our 60 A limit and 14:1:

- Motor torque: 0.0787 N·m/A × 60 A = 4.72 N·m. Motor speed: 10 × 14 = 140 rad/s.
- Returned at first: 4.72 × 140 − 146 W of winding heat = 515 W.
- Inertia at the motor: 1.7 / 14² = 0.00867 kg·m². It slows by 4.72 / 0.00867 = 545 rad/s².
- Power returned reaches zero at 146 / 4.72 = 31 rad/s, after (140 − 31) / 545 = 0.20 s.
- Energy: ½ × 515 × 0.20 = 51.5 J per joint, 103 J for two.

The two methods treat losses differently. Ours leaves gear friction out and lets the motor weaken at high current. The blind page takes 10 % off for the gear and keeps the motor constant.

**Voltage without a clamp: consistent.** The blind page reaches 54 V in 0.57 ms at 1 mF. Our model has only about 0.37 mF at a branch's drives (four x1 at 169 µF, 55 % kept at voltage). By the same formula that takes about 0.2 ms. Our clamp is allowed 5 µs, so both leave room.

## Which is better supported?

| Question | Better supported | Confidence and reason |
|---|---|---|
| Peak power, resistor value | Ours | Medium. It uses the chosen motor and current limit. The motor data are the maker's, not measured |
| Inertia of a hip | Blind | Medium. [ROBOTPACK](../../topics/ROBOTPACK.md) estimates 1.2 to 1.5 kg·m² for the leg. Our rotor adds about 0.1, so 1.3 to 1.6. I did not find where the 1.7 comes from |
| Inertia of a lighter joint | Neither | 0.18 is an assumption. 1.7 is a hip value and may be far too much for a knee or ankle |
| Start speed | Neither | Ours is a job target. The blind 10 rad/s is a choice based on human joints |
| Energy in ordinary moves | ROBOTPACK | Medium to low, simulation. All four clamps together burned at most 24 J when both legs folded and kicked and the battery was cut |

**So 100 J is a hard stop, not a normal one.** ROBOTPACK says a leg this heavy does not reach 12 rad/s in a normal move. A fault could still ask for more.

## Should our value change?

**Keep:** 1.0 Ω for two heavy joints, 0.5 Ω for a whole leg, 40.8 V, 1.8 kW. They follow from peak power, which inertia does not change.

**Change:** the energy rating.

| Condition, two hip-like joints per branch | Rate the resistor for at least |
|---|---:|
| Hip speed held to 10 rad/s | 170 J in one stop |
| Hip at 12 rad/s, our job speed | 245 J in one stop |
| Four such joints on one branch | Twice these |

These are full motion energy, ½ × J × w², with no credit for losses. Expected heat in the resistor is lower: about 100 and 163 J. Falling weight is not included.

**Our own results already pass 50 J without the heavier hip:**

- Unequal clamps: 57 J in one resistor, and up to 154 J in a slow stop ([LATEST](../../topics/LATEST.md), third gap).
- Every heavy joint returning 647 W for 40 ms: 52 to 67 J with all clamps working, up to 102 J with two dead (`independent/commercial/studies/robotpack/results/supply.json`).

## What the change would move

- **The resistor's size.** The stop lasts about 0.2 s, not 0.05 s. The blind page cites one maker's series that allows 10 times rated power for 1 s. There a 100 W part gives 1.0 kW, too little, and a 200 W part gives 2.0 kW. I did not reopen that sheet. No resistor is named in STOPBOARD's parts table, so nothing has to be replaced.
- **PACKAGE**, "Clamp" row: the 50 J and 72 J. Say that they belong to a 0.18 kg·m² joint.
- **STOPBOARD**, `clamp_time`: the text "against the 50 to 72 J it is rated for". The 29 J by hand stays right (37.8² / 1.0 Ω × 20 ms). A bigger resistor adds margin.
- **LATEST**, second and third gaps: the same rating. If uneven sharing doubles the energy as it did there (57 against 27 J), one resistor could take about 210 J. This is an estimate.
- **REGEN**: the backup diodes. With a dead clamp they would also face about four times the energy per hip. REGEN already puts eight per drive over their limit from an 85 °C start. The drives' own trip at 47.8 V should act first and drop the limb.
- **Possible false alarm, not simulated.** The board calls a clamp "stuck on" when a branch draws 20 A more than its drives report for 20 ms. A clamp that burns its neighbours' energy could look the same. Longer stops make that more likely.
- **RECOMMENDATION and the order of purchase:** no change.

## Limits of this comparison

- The blind page and our model both assume that the battery takes nothing. A connected battery that can charge absorbs most of this.
- Both use the same maker's motor data, so they share any error in it.
- Repeated stops were not compared. Average heat may size the resistor.

## Experiment card

- **Question:** how much energy reaches one clamp when a hip of real inertia stops hard?
- **Why it matters:** it sets the resistor's rating, now 50 J on paper.
- **Method:** rerun `studies/package/supply.py` with a leg load of 1.2, 1.5 and 1.6 kg·m² at 8, 10 and 12 rad/s. Lengthen the run from 0.12 s to at least 0.4 s, or the stop is cut short. Repeat with one clamp 0.8 V low.
- **Expected by hand:** 103 J at 1.6 kg·m² load (1.7 in all) and 10 rad/s; 163 J at 12 rad/s.
- **Would change our minds:** under 60 J or over 170 J at 10 rad/s.
- **Load:** light. **Priority:** high, before a resistor is chosen.
