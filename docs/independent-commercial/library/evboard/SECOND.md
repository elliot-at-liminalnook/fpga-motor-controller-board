# Revision E electronics: what three second reviews left standing

**Keep buying drives. Nothing here changes what to buy first.** Six edits to the written design stand, all corrected. Project figures are simulations or hand estimates; nothing was measured.

Counted 2026-12-23 from [review 1](SECOND-1.md), [2](SECOND-2.md) and [3](SECOND-3.md). A change needs two votes of three. Corrected votes count.

## Changes that stand

**1. Gate resistors: study only (2 of 3; finding 1).** Study separate turn-on and turn-off resistors. Do not adopt EPC's 0.47 Ω with the LMG1205 driver.
- Evidence: EPC uses 10 Ω on, 0.47 Ω off. Our simulated stop margin at the driver pin falls from 3.56 mV at 11 Ω to −26.38 mV at 10 Ω.
- Review 3 voted no for that reason. That table never tested a split.
- Affects: `docs/rev-e/RESISTOR.md`, `GATES.md`.

**2. Start-up block (pull-down and delay 3 of 3; "alive" proof 2 of 3; finding 2).** Fit 4.7 kΩ to ground on each monitor pin that means "run". Hold the gates off until a separate delay ends and the loaded monitor proves it is alive. Release the monitor's reset when the delay starts.
- Evidence: 128 µA × 4.7 kΩ = 0.60 V, below the 0.8 V limit. 10 kΩ gives 1.28 V.
- Loading takes up to 140 ms, but only if used memory blocks start as zeros (Lattice table 4.23, note 1).
- Affects: `MONITOR.md`.

**3. Current-sense divider (matching 3 of 3; sampling 2 of 3; findings 3 and 4).** Keep the 0.66 divider for now, with a drift-matched pair. Sample for 8.5 clocks, not 2.5. Sampling then needs no buffer.
- Evidence: worst-corner drift is 1.7 mA/°C. Over 35 °C that is 0.10 N·m, or 0.6% of our joint's load. Removing the divider cuts the range to 58 A, below the 72 A study limit.
- The 8.5 setting is in a [register file for this chip](https://docs.rs/crate/stm32h7/0.15.0/source/src/stm32h743v/adc3/smpr1.rs). It lasts 283 ns; ST's table 175 asks 239 ns at 470 Ω.
- Cost: 48 processor clocks. The busy case already misses its deadline.
- Affects: `READOUT.md`, `SCHEDULING.md`.

**4. Supply drawing first (3 of 3; finding 8).** If a schematic is started, draw the supply tree before choosing parts. Show whether the LMR38020 sits behind the bus capacitors. Give the REF3450 its own rail, between 5.5 and 12 V.
- Evidence: the converter's limit is 85 V; simulated peaks at the inlet switch are 78–102 V. The reference needs up to 0.5 V of headroom at 10 mA.
- Affects: `reve/reference/items.psv`.

**5. Gate supply (2 of 3; finding 7).** Specify 5.15–5.5 V for the LMG1205. Call the dip below 4 V a speed limit, not a normal state.
- Reviewers got 4.01 V and about 3.9 V at 92% duty. The lower is right; `GATES.md` includes a 0.7 Ω charging path.
- Affects: `GATES.md`.

**6. Blind current sensor (2 of 3; finding 9).** Record 34 ms typical start-up, with no published maximum. Run the delay in change 2 from the sensor's own supply.
- Affects: `INLET.md`, `CREST.md`.

## Changes that fell

- **Plan for 230 ns to stop (1 of 3; finding 6).** It adds extremes and stays inside the 249 ns budget. `SECONDS.md` already tested 246 ns.
- **"The SM30T56CAY clamp has no place" (1 of 3; finding 8).** `items.psv` gives it one: surges on the supply lead.
- **Store 3.8 µF or add a comparator (finding 10).** Two reviewers upheld it with different fixes, so no wording has two votes. `ISLAND.md` may note that ordinary watchers take 8–40 µs, not 2 µs.
- **Noise (finding 5).** Upheld, but asks for no change.

## Undecided

| Question | What settles it |
|---|---|
| Does a small turn-off resistor break the −0.3 V pin limit? | Check the model against EPC's figure, then vary that resistor alone (heavy) |
| Must "alive" be a toggling signal? One vote; unloaded pins pull high | Start-up study with a broken pull-down (light) |
| Can the amplifier drive a divider of about 2.1 kΩ? TI specifies 10 kΩ | TI data or a bench test |
| Which logic-supply store or comparator? | The supply drawing, then a shorted-rail case (light) |
