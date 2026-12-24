# Second opinion 3 on Revision E electronics: does the change help?

**Nothing in the report changes what to build, buy or test first.** Revision E stays a written design. Three edits are worth making to that design, each in a smaller form than proposed. The split gate resistor should not be adopted: on the project's own numbers it moves the driver's worst problem the wrong way.

Written 2026-12-23. This review assumes each finding is true and asks four things. Does the change fix it? What new failure does it bring? Is it handled already? Is there a cheaper change? It rests on reading and hand sums. Nothing was run or measured.

## Verdicts

| Finding | Proposed change | Verdict | Main evidence |
|---|---|---|---|
| 1 | Separate turn-on and turn-off gate resistors in the next study | **Not upheld** as a design change | `RESISTOR.md` stop table: less resistance means less pin margin. 11 Ω is the smallest of four values that passed |
| 2 | Block the gates until a delay ends *and* the loaded monitor proves it is alive | **Uphold with correction** | The needed part is a pull-down of 4.7 kΩ on the "run" pin. The monitor's own logic already needs proof before it permits |
| 3, 4 | Remove the 0.66 divider, or use a matched pair and a buffer | **Uphold with correction** | Keep the divider, use a matched pair, and sample for 8.5 clocks. No buffer is needed |
| 5 | None proposed | No action | The noise estimate changes no part |
| 6 | Allow 230 ns to stop, not 196 ns | **Not upheld** as a change | `SECONDS.md` already ran 246 ns |
| 7, 8 | Draw the supply tree before choosing its parts | **Uphold with correction** | No such drawing was found. Do it only if a Revision E schematic is started |
| 9 | Count about 34 ms of blind sensor | **Not upheld** as a separate change | `INLET.md` already asks for "startup validity". The delay in finding 2 covers the typical time |
| 10 | Store 3.8 µF, or use a comparator | **Not upheld** as a change | `ISLAND.md` already points to a separate falling-rail veto. The parts list already has a TLV3201 |
| Cards A to D | A and B first | **Not upheld** as first tests | See the last section |

## Finding 1: the split makes the blocking problem worse

*The driver's output pin may not go below −0.3 V. That limit, not speed, keeps this driver on hold.*

`RESISTOR.md` lists the worst pin margin during a stop. These are our simulations.

| Gate resistor | Worst margin | Failures of 120 |
|---:|---:|---:|
| 9.1 Ω | −58.21 mV | 8 |
| 10 Ω | −26.38 mV | 8 |
| 11 Ω | 3.56 mV | 0 |
| 12 Ω | 28.99 mV | 0 |

- A stop is a pure turn-off, so the turn-off resistor sets this result.
- Each ohm removed costs about 25 to 35 mV. The step to 0.47 Ω goes far outside the table, so we do not extend the line.
- A steady hand sum shows the direction. Take 1.0 V of shift, 1.0 Ω in the driver and 0.4 Ω in the gate.
  - With 11 Ω: 1.0 × 1.0 ÷ 12.4 = 0.08 V at the pin.
  - With 0.47 Ω: 1.0 × 1.0 ÷ 1.87 = 0.53 V, past the 0.3 V limit.
- The sum ignores inductance and time, so only its direction is useful.

**What the split would gain:** a faster stop, a shorter pause and a firmer "off". The project has no failed test that needs these more than it needs pin margin.

**The report's caution is right, but too quiet.** It belongs in the change itself. The split may be studied with another driver and a real layout. It is not a fix for the LMG1205 design.

## Finding 2: the pull-down does most of the work

- **The hazard is real.** The pin pulls up while the chip loads. 128 µA × 4.7 kΩ = 0.60 V, a sure low. 128 µA × 10 kΩ = 1.28 V, not a sure low.
- **Much of the "alive" proof exists.** In `reve/controller/rtl/rearm.sv`, `permit` needs `running`. That needs 49 good observations, a test that was seen low and then passed, a fresh command and a button released and pressed. A loaded chip cannot permit early.
- **So the gap is electrical.** It is the pin's level before the logic exists. The pull-down closes it.
- **The delay still earns its place.** If the pull-down breaks, the pin floats up. A separate delay chip then covers the loading time. It also covers the sensor's typical 34 ms.
- **A second alive signal adds little.** It needs its own pin, receiver and timer, and each can cause false stops.
- **New failure to avoid:** the report's trap is right. Release the monitor's reset at the start of the delay, not at its end.

**Corrected change:** 4.7 kΩ to ground on every iCE40 pin that means "run". Combine `permit` with one independent delay and the hardwired veto. Feed the delay from the supply that also feeds the current sensor.

**The stop boards need no change for this.** They have no iCE40. `STOPBOARD.md` wakes with brakes closed, drives in reset and the branch off. `BOARDFIRMWARE.md` checked start-up with random memory and late supplies, in emulation only.

## Findings 3 and 4: keep the divider, match it and sample longer

**Removing the divider has a price.**
- With 0.5 mΩ, gain 50 and a 3.3 V supply, the range is (1.65 − 0.2) V ÷ 25 mV/A = ±58 A. That is below the 60 A motions and the 72 A comparison point.
- Gain 20 restores the range, but raises one reading's noise from about 104 to 138 mA (`sensing.md`).
- A 1 mΩ shunt keeps the noise low, but doubles its heat: 60² × 0.001 = 3.6 W against 1.8 W. Its range of ±72 A leaves nothing above the trip.

**The drift matters less on a heavy joint than the report suggests.**
- 1.7 mA/°C × 35 °C = 60 mA per phase. The worst mix of signs gives 60 × 4 ÷ 3 = 79 mA.
- At a 15:1 M8325s joint that is 0.079 × 0.083 × 15 = 0.10 N·m, or 0.6% of the 17.3 N·m load.
- `WHERE-CUSTOM.md` puts friction at 1.24 N·m.
- On the small path it is ten times less, 7.9 mA. That could matter for a fingertip, where about 1 to 7 mA decides (`RECOMMENDATION.md`).

**A matched pair fixes it.** Drift is 0.34 × 2.5 V ÷ 25 mV/A = 0.034 mA/°C for each ppm/°C of mismatch. With 5 ppm/°C matching over 35 °C that is 6 mA, inside the 15 mA allowance. We did not pick a part.

**The sampling problem has a free answer.**
- One reading may take 20 converter clocks (`SCHEDULING.md`). The plan uses 2.5 + 6.5 = 9.
- The converter also offers 8.5 sampling clocks (ST RM0433, sampling time registers). 8.5 + 6.5 = 15 clocks still fits.
- 8.5 ÷ 30 MHz = 283 ns. For 12 bits on fast inputs, a 470 Ω source needs 239 ns and 680 Ω needs 329 ns ([STM32H743](https://www.st.com/resource/en/datasheet/stm32h743zi.pdf#page=276), table 175, p. 276).
- So the source limit rises from about 47 Ω to 470 Ω. At 470 Ω the divider totals 470 ÷ (0.66 × 0.34) = 2,094 Ω and draws 1.2 mA at 2.5 V, not 12 mA.

**Its cost is delay.**
- The time from the middle of a sample to its result grows from (1.25 + 6.5) × 16 = 124 to (4.25 + 6.5) × 16 = 172 processor clocks.
- That takes at most 48 clocks from each margin. For the 12-reading fixed-gain plan, 676 becomes about 628, and 435 becomes about 387.
- The busy case already misses by 87 and would miss by about 135. The change does not cause that miss, but makes it worse.

**Not checked:** settling between readings with a real filter capacitor, and the effect of the longer sample on switching noise.

## Finding 6: already covered

`SECONDS.md` repeats its fault cases at 246 ns, longer than the report's 230 ns. None of the 384 nominal cases passed 72 A. Its worst-slope bound leaves only 2.6 ns there, so the design stays on hold with or without this finding. Writing "230 ns by hand" beside 196 ns is a fair page note.

## Findings 7 and 8: a drawing, not a parts change

- We found no supply drawing in `docs/rev-e`. The parts list only says "independent supply" for the reference.
- A drawing would settle where the converter connects. That decides whether its 85 V limit matters.
- **A cheaper fix to consider for the reference:** a rail held at 5.15 to 5.5 V suits the LMG1205. It is also above the REF3450's 5.1 V minimum, by only 0.05 V. Sharing it would make the trip level depend on the gate supply, so an independent rail is still better.
- `GATES.md` already states the 4 to 5.5 V limits and the 92% duty failure. Finding 7 confirms that page.
- No part is being bought, so this waits until somebody starts a schematic.

## Findings 9 and 10: true numbers, no new action

- **34 ms:** the delay of at least 180 ms in finding 2 covers the typical figure. TI gives no maximum, so no fixed delay can promise it. A short supply dip can blind the sensor again. That is why the delay must watch the sensor's own supply.
- **8 to 40 µs:** `ISLAND.md` calls its 2 µs an assumption and claims no fail-safe behaviour. A comparator with its own stored supply meets 2 µs on paper. The report should say which part cannot meet it, and leave the design alone.
- **The stop boards work in milliseconds** (reset at about 45 ms, cut 4 ms later). A watcher that takes 40 µs would not hurt them. `STOPBOARD.md` names no part for its power watcher U11, so one must still be chosen.

## The experiment cards should not come first

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

- **A (heavy):** EPC's figure shows gate voltage. The project rejects drivers on *pin* voltage. A match would support the gate model, but not the verdict it is meant to test. Low priority while no custom drive is planned.
- **B (light):** the two voltages are one multiplication each. Only the supply order needs a circuit run, and only with a schematic.
- **C (light):** it tests a resistor pair that nobody has chosen. A matching limit written on the page answers it sooner.
- **D (hardware):** it measures Revision E's amplifier. The recommendation already starts with the noise of a bought c1, which decides whether any custom finger board is needed.

## What this review does not cover

- We did not reopen EPC's schematics or the TMCS1133, REF34, TPS3808 and LMR38020 sheets. Their numbers are taken from the report.
- We opened the H743 table, the LMG1205 pin limits, the iCE40 sheet's tables and the project pages and code named above.
- We did not read the other second opinions.
