# Revision E electronics: corrected report

**Keep buying drives. Nothing here justifies building Revision E.** Its main parts mostly fit their data sheets. Four areas need work on paper.

Corrected 2026-12-23. Revision E has no schematic, and we measured nothing. Project figures are simulations or hand estimates. Details: [second reviews](SECOND.md), [power](power.md), [sensing](sensing.md), [supplies](supplies.md), [review](REVIEW.md), [sources](SOURCES.md).

## Changes that stand (at least 2 votes of 3)

1. **Gate resistors: study only.** Test separate turn-on and turn-off resistors. Do not adopt 0.47 Ω with the LMG1205 (finding 1).
2. **Start-up block.** Fit 4.7 kΩ to ground on each monitor pin that means "run". Hold the gates off until a separate delay ends and the loaded monitor proves it is alive. Release the monitor's reset when the delay starts (finding 2).
3. **Current-sense divider.** Keep the 0.66 divider for now, with a drift-matched pair. Sample for 8.5 clocks, not 2.5 (findings 3 and 4).
4. **Supply drawing first**, if a schematic is started. Give the reference its own rail of 5.5 to 12 V (finding 8).
5. **Gate supply.** Specify 5.15 to 5.5 V. Treat the dip below 4 V as a speed limit (finding 7).
6. **Blind sensor.** Record 34 ms typical, with no maximum. Run the delay in change 2 from the sensor's own supply (finding 9).

## Changes that fell

- **Fallen: "remove the divider, or add a buffer."** Removal cuts the range to 58 A, below the 72 A study limit.
- **Fallen: "plan for 230 ns to stop"** (finding 6). It fits the 249 ns budget, and `SECONDS.md` already tested 246 ns.
- **Fallen: "the SM30T56CAY clamp has no place."** `items.psv` puts it on the supply lead.
- **Fallen: "store 3.8 µF or add a comparator"** (finding 10). No single wording won two votes.

## Findings

*Gate: a transistor's control pin. Duty: the share of time the upper switch is on.*

**1. EPC's motor boards turn off through 0.47 Ω. Revision E uses 11 Ω.**
- Value: 10 Ω on and 0.47 Ω off, on two boards with the same EPC2361 transistor. EPC measured under 400 mV of unwanted gate voltage at 48 V and 50 A peak. Our hand estimates for 11 Ω disagree: 0.6 to 1.4 V, against a 0.8 V minimum threshold.
- Caution: our simulated stop margin falls from 3.56 mV at 11 Ω to −26.38 mV at 10 Ω. That table never tested a split.
- Source: [EPC91202 schematic][s202] sheet 4; [EPC91124 schematic][s124] sheet 6; [EPC91202 guide][g202] p. 8 (conditions and result) and p. 9 (figure 8). Threshold: [EPC2361][epc] p. 1 (25 °C, 18 mA). Pin limit of −0.3 V: [LMG1205][lmg] p. 4.
- Type: maker's schematic and measurement; estimate and simulation for ours. Confidence: high for EPC, low for 11 Ω. EPC does not credit the resistor.
- Affects: `docs/rev-e/RESISTOR.md`, `GATES.md`.

**2. The monitor chip cannot protect anything while it loads.**
- Value: up to 140 ms at the default clock, if any used memory blocks start as zeros. Meanwhile its pins pull *up* with 11–128 µA. A 4.7 kΩ pull-down holds 0.60 V. 10 kΩ allows 1.28 V, above the 0.8 V limit for a sure "low".
- Trap: if one delay chip (180 to 420 ms) releases monitor and gates together, the gates are free while the monitor loads.
- Source: [Lattice iCE40 UltraPlus][ice] pp. 26, 32 and 38 (table 4.23, note 1). The 0.8 V is the input limit of an [SN74LVC1G08][lvc] at 3 to 3.6 V, p. 5. Delay: [TPS3808][tps] p. 7, delay pin tied to the supply.
- Type: maker's specification and arithmetic. Confidence: high.
- Affects: `MONITOR.md`.

**3. The divider is the largest zero drift we can calculate.**
- Value: 1.7 mA/°C at worst, for two opposed 25 ppm/°C resistors. The amplifier adds at most 0.2 mA/°C. Over 35 °C the divider gives 60 mA per phase, or 0.10 N·m at our joint. That is 0.6% of the 17.3 N·m load.
- Source: arithmetic in [sensing](sensing.md); [INA296A][ina] p. 5.
- Type: estimate. Confidence: medium, because no resistors are chosen.
- Affects: `READOUT.md`.

**4. The planned sampling time is too short for a divider. A longer one fits.**
- Value: 2.5 clocks at 30 MHz is 83 ns. The H743 needs 80.0 ns from a 47 Ω source and 85.0 ns from 68 Ω. At 8.5 clocks it has 283 ns, and 470 Ω needs 239 ns.
- Conditions: 12 bits, fast inputs, 1.6 V supply.
- Cost: 48 processor clocks. The busy case already misses its deadline.
- Source: [STM32H743][h7] table 175, p. 276; [register file][smp] for the 8.5 setting; `SCHEDULING.md`.
- Type: maker's specification and arithmetic. Confidence: medium.
- Affects: `SCHEDULING.md`, `READOUT.md`.

**5. The amplifier, not the converter, sets random noise.** No change follows.
- Value: about 104 mA rms per reading, of which the amplifier makes 102.5 mA. The mean of 75 readings is 12 mA.
- Source: INA296A pp. 6–7; STM32H743 table 176, p. 278.
- Type: estimate from typical figures. Confidence: medium (converter figures are for another package).
- Affects: `READOUT.md`.

**6. Data sheet extremes add up to a 230 ns stop.** That change fell.
- Value: 50 ns driver + 160 ns gate fall + 20 ns logic. Our simulation gives 196 ns. Affects: `RESISTOR.md`, as a note.
- Source: LMG1205 p. 7; EPC2361 pp. 1–2; `RESISTOR.md:33`.
- Type: estimate. Confidence: medium.

**7. The LMG1205 needs a tighter supply than an ordinary 5 V rail.**
- Value: 5.15 V is our calculated floor, and 5.5 V is the maker's ceiling. At 5.5 V the lower gate has 0.5 V left. At 92% duty the upper supply reaches about 3.9 V before ripple, below the 4 V minimum.
- Source: LMG1205 pp. 4 and 6; EPC2361 p. 1 (6 V gate limit); `GATES.md:30–42`.
- Type: maker's specification and estimate. Confidence: medium.
- Affects: `GATES.md`.

**8. Two supply parts have no confirmed place to connect.**
- LMR38020 converter: 85 V absolute limit. `SPILLWAY.md` computes 78–102 V at the inlet switch. Behind the bus capacitors it may fit.
- REF3450 reference: needs 5.1–12 V with no load, or 5.5–12 V at 10 mA. A nominal 12 V rail can reach 12.4 V: 12 × 1.015 (converter reference) × 1.018 (assumed 1% resistors).
- The SM30T56CAY clamp conducts from 53.2–58.8 V (1 mA, 25 °C). It cannot protect 63 V capacitors.
- Source: [LMR38020][lmr] pp. 4 and 5; [REF34][ref] pp. 5 and 7; [ST clamp sheet][st] p. 3, table 2.
- Type: maker's specification and estimate. Confidence: high for limits, low for the real spike.
- Affects: `reve/reference/items.psv`.

**9. The overcurrent sensor is blind for about 34 ms after power-on.**
- Value: typical, no maximum. The output may sit anywhere meanwhile.
- Source: [TMCS1133][tm] pp. 9 and 33.
- Type: maker's specification. Confidence: high.
- Affects: `CREST.md`, `INLET.md`.

**10. Ordinary supply watchers are slower than ISLAND assumes.**
- Value: 8–40 µs typical, against an assumed 2 µs.
- Source: TPS3808 p. 7; [TPS3890][t38] p. 5; LMR38020 p. 6.
- Type: maker's specification. Confidence: high.
- Affects: `ISLAND.md:47`, as a note.

## Contradictions with our pages

| File and line | It says | Evidence |
|---|---|---|
| `docs/rev-e/READOUT.md:25` | Quotes the G474 converter | `PRICE.md:15` prices an H743 |
| `docs/rev-e/GATES.md:17`, `CREST.md:9` | 120 ns to stop | `RESISTOR.md:3` withdraws it |
| `docs/rev-e/GATES.md:23` | UCC27282's enable pin helps | It takes 1.5 µs typical, p. 5 |
| `docs/rev-e/GATES.md:15` and `:20` | DRV8353 pause of 180 ns, varied ±12% | An extra 100–200 ns in one current direction, p. 37 |
| `docs/rev-e/SURFACE.md:18` | Cooling fit uses 3.3 Ω | EPC's boards use 10 and 0.47 Ω |

## What remains unknown

- The voltage at any driver pin on a real EPC2361 board.
- Whether the amplifier can drive a divider of about 2.1 kΩ. TI specifies 10 kΩ.
- Whether the "alive" proof must be a toggling signal.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

| Question and why | Method | Expected by hand | Would change our minds | Load, priority |
|---|---|---|---|---|
| **A.** Does a small turn-off resistor break the pin limit? | Match `small_edge.py` to EPC's figure 8, then vary that resistor alone | Bump near 0.4 V; pin past −0.3 V at 0.47 Ω | Pin inside −0.3 V | Heavy, 2 |
| **B.** Can anything switch on during start-up? | Simulate both supply orders, 140 ms loading and a broken pull-down | 0.60 V with 4.7 kΩ | Over 0.8 V with 4.7 kΩ | Light, 1 |
| **C.** Do channels pass with divider drift? | Add 17 ppm/°C to `relative.py`, without the G474 term | 60 mA over 35 °C, so most fail | More than half pass | Light, 2 |
| **D.** Is one channel's slow noise 1 or 10 mA? | Maker's sensor board, shorted input, no power stage | 1.2 mA below 100 Hz, heavy scale | Over 3 mA on the small path | Hardware, 3 |

## Corrected after the citation audit

We checked all twelve [audit](../audit/evboard.md) corrections at the source and rejected none.

- **Finding 1:** guide p. 8 added; threshold and pin limit now have sources.
- **Finding 2:** the memory condition, the 0.8 V source and the delay source added.
- **Finding 7:** the 6 V gate limit now cites the transistor.
- **Finding 8:** dropout page, load condition, the 12.4 V sum and the clamp link added.
- **DRV8353 row:** line 20 added.
- **−2.2 V at 56 A:** the audit found its source (EPC2361 p. 3, figure 8, typical, read by eye). We removed the remark with its MP8699B paragraph, because no finding uses it.
- **SOURCES.md:** five rows corrected; links and paths added where we had them.
- **After the second reviews:** four changes marked as fallen. Bootstrap figure now includes the 0.7 Ω charging path. The 0.9 V estimate became a range.
- **Confidential sources:** a text search of this folder found none.

### Withdrawn before the audit

- "moteus saw noise 8 counts tall, 391 mA for us." The blog says the pattern repeats *every* 8 counts.
- The 2.9-count converter drift, which came from the G474.
- "Do not buy a 16-bit converter." The H743 already has them.
- "`ISLAND.md` uses 0.5 µF." That is its stress case.
- Contradictions claimed against `system-map.md:111`, `board/datasheet-log.md:421`, `PERMISSION.md:27`, `SHOCK.md:32` and `SHORT.md:97`.

[s202]: https://epc-co.com/epc/Portals/0/epc/documents/schematics/EPC91202_Schematic.pdf
[s124]: https://epc-co.com/epc/Portals/0/epc/documents/schematics/EPC91124_Schematic.pdf
[g202]: https://epc-co.com/epc/portals/0/epc/documents/guides/EPC91202_qsg.pdf#page=8
[ice]: https://www.latticesemi.com/view_document?document_id=51968
[lvc]: https://www.ti.com/lit/ds/symlink/sn74lvc1g08.pdf#page=5
[ina]: https://www.ti.com/lit/ds/symlink/ina296a.pdf#page=5
[h7]: https://www.st.com/resource/en/datasheet/stm32h743zi.pdf#page=276
[smp]: https://docs.rs/crate/stm32h7/0.15.0/source/src/stm32h743v/adc3/smpr1.rs
[epc]: https://epc-co.com/epc/Portals/0/epc/documents/datasheets/EPC2361_datasheet.pdf
[lmg]: https://www.ti.com/lit/ds/symlink/lmg1205.pdf#page=4
[lmr]: https://www.ti.com/lit/ds/symlink/lmr38020.pdf#page=4
[ref]: https://www.ti.com/lit/ds/symlink/ref34.pdf#page=5
[st]: https://www.st.com/resource/en/datasheet/sm30t56ay.pdf#page=3
[tm]: https://www.ti.com/lit/ds/symlink/tmcs1133.pdf#page=9
[tps]: https://www.ti.com/lit/ds/symlink/tps3808.pdf#page=7
[t38]: https://www.ti.com/lit/ds/symlink/tps3890.pdf#page=5
