# Second look 1: do the sources behind the Revision E electronics report hold up?

**The quoted data-sheet numbers are real and belong to the right parts.** Two page references are one page off (findings 1 and 8). The weak points are how some numbers are used. Most changes stand only with a correction, and one part of finding 8 does not stand.

Written 2026-12-23. Lens: source checking. I opened the sources myself and did not read the other second looks. I did read the report's three research pages, to follow their arithmetic. Nothing was run or measured. All project figures here are simulations or hand estimates.

## Verdicts

"Change" numbers are the four in the report's list "What it changes in the written design".

| Finding | Change it asks for | Verdict | My evidence |
|---|---|---|---|
| 1 | Change 1: study separate on and off gate resistors | **Uphold with correction** | Both EPC schematics show 10 Ω on and 0.47 Ω off. The 0.9 V estimate for 11 Ω is probably too high |
| 2 | Change 2: block the gates until a delay ends and the monitor proves it is alive | **Uphold with correction** | 140 ms, 11–128 µA and 0.8 V confirmed. The 140 ms has a condition the report leaves out. The trap can reach 560 ms, not only 320 ms |
| 2 | 4.7 kΩ pull-down, not 10 kΩ | **Uphold** | 128 µA × 4.7 kΩ = 0.60 V. 128 µA × 10 kΩ = 1.28 V |
| 3 | Change 3: remove the divider, or use a matched pair | **Uphold with correction** | 1.7 mA/°C is the worst corner. Removing the divider has a price that the change does not state |
| 4 | Change 3: add a buffer if the divider stays | **Uphold with correction** | Table 175 confirmed. It is for a 1.6 V supply and a 47 pF board capacitor. The real limit at 3.3 V is not in the table |
| 5 | None directly. It says a better converter will not cut noise | **Uphold** | All inputs confirmed. I get the same 104 mA |
| 6 | Allow for 230 ns, not 196 ns, to stop | **Uphold with correction** | Inputs confirmed. It is a sum of extremes, still inside 249 ns. Treat it as a test case |
| 7 | Change 4: a tight 5.15–5.5 V supply for the LMG1205 | **Uphold with correction** | 4 V, 5.5 V and 6 V limits confirmed. The 92% case is beyond the selected duty |
| 8 | Change 4: LMR38020 needs a stated place | **Uphold** | 85 V absolute, p. 4. Our 78–102 V is at the switch, as the report says |
| 8 | Change 4: REF3450 needs its own rail | **Uphold with correction** | 5.1 V is the no-load minimum only. At 10 mA it is 5.5 V |
| 8 | Change 4: SM30T56CAY has no confirmed place | **Not upheld** | The voltages are right. But our parts list already gives it a place: surges on the supply lead |
| 9 | Keep the drive blocked until the current sensor is valid | **Uphold** | 34 ms typical, p. 9. No maximum is printed |
| 10 | Replace the 2 µs assumption or store 3.8 µF | **Uphold with correction** | Delays confirmed. The parts list already holds a fast comparator |

## Details

### Finding 1: separate gate resistors

**The values are right.** I viewed both drawings.
- EPC91202 Rev 1.1, sheet 4: R1 and R2 are 10 Ω, R3 and R4 are 0.47 Ω. The transistors are EPC2361. ([schematic](https://epc-co.com/epc/Portals/0/epc/documents/schematics/EPC91202_Schematic.pdf))
- EPC91124 Rev 1.0, sheet 6: the same values, with the MP8699B driver. ([schematic](https://epc-co.com/epc/Portals/0/epc/documents/schematics/EPC91124_Schematic.pdf))
- The LMG1205 has separate on and off output pins (p. 3), so the change is possible. `GATES.md` ties them together.

**The 400 mV is right, with a better page.** The test conditions are in the text on p. 8 of the [guide](https://epc-co.com/epc/portals/0/epc/documents/guides/EPC91202_qsg.pdf): 48 V, 35 A RMS, 50 A peak. The picture is on p. 9. EPC credits the low-inductance layout and the transistor. It does not mention the resistor.

**The 0.9 V estimate is doubtful.** The gate cannot rise further than it would with no driver connected at all.
- The [EPC2361 sheet](https://epc-co.com/epc/Portals/0/epc/documents/datasheets/EPC2361_datasheet.pdf), p. 2, gives 3.8 nC of gate-to-drain charge and 6 nC to reach the typical 1.1 V threshold.
- Open-gate rise: 3.8 ÷ 6 × 1.1 V = 0.70 V. That is already less than 0.9 V.
- The research page used 3.6 nF for the gate. The charge figures imply 6 nC ÷ 1.1 V = 5.45 nF.
- With 5.45 nF and 12 Ω, the time constant is 65 ns. The rise is 0.23 A × 12 Ω × (1 − e^(−17/65)) = 0.64 V.
- So a fair range is 0.6 to 0.9 V, against a 0.8 V minimum threshold. Shared wiring inductance is left out of both sums.
- Confidence: medium. All charges are typical values.

**What stands:** put the split network in the next study. **What does not:** saying that 11 Ω probably turns the transistor on.

### Finding 2: the start-up block

**The Lattice numbers are right.** I compared the local copy with a fresh download. Both are FPGA-DS-02008-2.4, February 2025. ([sheet](https://www.latticesemi.com/view_document?document_id=51968))
- p. 26: pins float with a weak pull-up before loading.
- p. 32, table 4.5: 11 to 128 µA at 3.3 V.
- p. 38, table 4.23: 140 ms maximum at the default clock.

**Correction 1: 140 ms is not an unconditional maximum.** Note 1 of table 4.23 assumes that any memory blocks used start as all zeros. The sheet gives no figure for other contents. Our monitor uses 2 of 30 memory blocks (`WIRETIME.md`), so the note applies to it. The timer should therefore not be the only guard. This strengthens the "prove it is alive" half of the change.

**Correction 2: the trap is worse than stated.** The TPS3808 delay is 180, 300 or 420 ms (minimum, typical, maximum; [p. 7](https://www.ti.com/lit/ds/symlink/tps3808.pdf#page=7)). If one chip releases both the monitor and the gates, the monitor may be ready at 180 + 140 = 320 ms or as late as 420 + 140 = 560 ms.

**The pull-down holds.** Another ±10 µA of pin leakage (p. 32) would add 47 mV, giving 0.65 V. The 0.8 V limit is for a receiver on 3 to 3.6 V (SN74LVC1G08 sheet, recommended conditions). That same sheet calls 10 kΩ a common choice, so a designer could easily pick the wrong value.

**Not new:** `MONITOR.md` already asks for a separate path around loading. New are the time, the current and the resistor value.

### Finding 3: divider drift

**The inputs are right.** The INA296A3 drifts at most 100 nV/°C ([p. 5](https://www.ti.com/lit/ds/symlink/ina296a.pdf#page=5)). In 0.5 mΩ that is 0.2 mA/°C. The Yageo resistor page says ±25 ppm/°C.

**The sum is right for the worst corner.** 0.34 × 50 ppm/°C × 2.5 V ÷ 25 mV/A = 1.7 mA/°C.

**Correction 1: say "worst corner".** If each resistor's drift is spread evenly between its limits, the typical size is 0.34 × 25 ÷ √3 × √2 = 6.9 ppm/°C, or 0.7 mA/°C. The even spread is my assumption. That still uses the 15 mA allowance in about 22 °C.

**Correction 2: removing the divider is not free.** On a 3.3 V supply centred at 1.65 V, the amplifier reaches 0.2 V below its supply at worst (p. 6).
- Same gain of 50: (3.3 − 0.2 − 1.65) V ÷ 25 mV/A = 58 A. That is below the 72 A research limit.
- Gain of 20: 145 A, but one count grows to 80.6 mA. The page's target step is 50 mA.
- Gain of 20 and 1 mΩ: 72.5 A, but the shunt makes 3.6 W at 60 A instead of 1.8 W.

**What stands:** add the divider to the error budget and choose between the options. "Remove it" is not yet shown to be the better choice.

### Finding 4: sampling time

**The table is right.** [DS12110 Rev 11](https://www.st.com/resource/en/datasheet/stm32h743zi.pdf#page=276), table 175, 12 bits, fast inputs: 80.0 ns at 47 Ω and 85.0 ns at 68 Ω. The planned pins PF9, PF11 and PF13 are fast inputs (note 4). 2.5 clocks at 30 MHz is 83.3 ns. Between the two rows that allows about 61 Ω.

**Correction: the limit at our supply is unknown.** Note 2 states 1.6 V and a 47 pF board capacitor. Table 174, p. 273, lists 2.5 clocks at 39 MHz for the same resolution and input type. That is only 64 ns. Its note 4 limits it to another package with one converter running. The two tables do not settle the case of three converters at 3.3 V in our package.

**The divider sum is right.** 47 ÷ (0.66 × 0.34) = 209 Ω and 2.5 V ÷ 209 Ω = 12 mA. TI specifies the amplifier's output swing with a 10 kΩ load (p. 6), so 209 Ω is far outside that condition. This supports a buffer if a low-resistance divider stays.

### Finding 5: noise

- Amplifier: 39 nV/√Hz typical (p. 7) and 1.1 MHz typical (p. 6) give 102.5 mA.
- Converter: 77.0 dB typical (table 176, p. 278) is 0.205 count, or 10 mA. Rounding to 12 bits adds 0.289 count, or 14 mA.
- Together: √(102.5² + 10² + 14²) = 104 mA. The report agrees.
- Table 176 is for 16 bits at 25 MHz in ball-grid packages. The report says so.

### Finding 6: stopping time

- 50 ns maximum driver delay: LMG1205 p. 7. Confirmed.
- 34 nC maximum charge, 0.4 Ω gate resistance and 0.8 V minimum threshold: EPC2361 pp. 1–2. Confirmed.
- Gate fall: 12.4 Ω × 6.8 nF × ln(5.25 ÷ 0.8) = 159 ns. I get the same result.
- **Correction:** the threshold is defined at 18 mA, so waiting for 0.8 V charges almost the whole fall. The 230 ns joins several extremes and still leaves 19 ns. Use it as a challenge case beside 196 ns. It does not prove that 196 ns is wrong.

### Finding 7: LMG1205 supply

- Upper supply 4 to 5.5 V and lower supply 4.5 to 5.5 V: p. 4. Gate limit 6 V: EPC2361 p. 1. Confirmed.
- 4.01 V: 5.15 − (1.0 + 0.039 A × 3.6 Ω) = 4.01 V, from the diode limits on p. 6. TI specifies that diode only at 100 mA, so 139 mA is an extension.
- **Correction:** the 92% case comes from 36 rad/s. `GATES.md:32` calls such jobs beyond the selected duty. In ordinary jobs its table keeps at least 4.055 V at 5.15 V. The tight supply is needed either way. The dip below 4 V is a speed limit, not a normal condition.
- TI's product page listed the LMG1205 as active in a web search summary. I did not open the page itself.

### Finding 8: three supply parts

- **LMR38020:** 80 V in use and 85 V absolute, p. 4. `SPILLWAY.md` gives 78.05 to 101.68 V at the switch. Upheld, with the report's own caution about position.
- **REF3450:** 12 V maximum, p. 5. The dropout is 100 mV maximum with no load and 500 mV maximum at 10 mA, p. 7. So the lower limit is 5.1 to 5.5 V, depending on load. An ordinary 5 V rail is even less suitable than the report says. The 12.4 V upper figure assumes 1% feedback resistors that nobody has chosen. With perfect resistors it is 12 × 1.015 = 12.18 V, which is still too high.
- **SM30T56CAY:** 53.2 to 58.8 V at 1 mA and 25 °C, [table 2, p. 3](https://www.st.com/resource/en/datasheet/sm30t56ay.pdf#page=3). Confirmed. But `items.psv:22` names its job as "Lead positive surge", and `SPILLWAY.md` studies exactly that. I searched SHOCK, SPILLWAY, REPLACEMENT and FIFTH and found no line that asks it to protect the 63 V capacitors. Keep the voltage fact. Drop the claim that it has no place.

### Finding 9: sensor start-up

[TMCS1133](https://www.ti.com/lit/ds/symlink/tmcs1133.pdf#page=9) p. 9 gives 34 ms typical from 3 V to a valid output. Page 33 says the output may move between ground and supply meanwhile. The text covers the analog output, which is what `CREST.md` compares. A 180 ms hold-off covers the typical value 5 times over. No maximum exists to prove it.

### Finding 10: supply watchers

- TPS3808: 20 µs typical, p. 7. [TPS3890](https://www.ti.com/lit/ds/symlink/tps3890.pdf#page=5): 18 µs at 3.3 V and 8 µs at 5.5 V, p. 5. LMR38020 power-good: 40 µs, p. 6. TLV3201: 55 ns maximum over temperature, p. 5. All confirmed.
- 90 mA × 21.3 µs ÷ 0.5 V = 3.8 µF. Confirmed.
- **Correction:** `ISLAND.md:47` assumes an "independent low-voltage warning". It does not name a supervisor chip. `items.psv:13` already lists a TLV3201 for branch voltage. The useful change is to write down that a comparator watches the logic supply, and to give it a reference that outlives that supply.

## The contradictions table

I checked these rows and they are right:
- `READOUT.md:25` quotes the G474, while `PRICE.md:15` prices an H743.
- `GATES.md:17` and `CREST.md` still use 120 ns, which `RESISTOR.md:3` withdraws.
- UCC27282 needs 1.5 µs typical to disable (p. 5).
- DRV8353 adds about 100 to 200 ns in one current direction (p. 37).
- `SURFACE.md:18` uses 3.3 Ω.

The MP8699B limits (−0.3 V steady, −5 V for 25 ns, p. 3) are also right. That copy comes from a distributor, not from the maker's site.

## What I did not check

- Real behaviour of any part. This is a paper check.
- Findings that appear only in the three research pages.
- Prices, stock and connector ratings.
- The claim that Revision C already modelled split resistors.
