# Review of the Revision E electronics pages

Written 2026-12-23 by a separate reader who did not write the pages. It covers [power](power.md), [sensing](sensing.md) and [supplies](supplies.md). We opened the cited sources and redid the main sums by hand. Nothing was built, run or measured.

## Verdict

**The data sheet numbers are mostly right. Several conclusions drawn from them are not safe to use yet.** Fix these six things first:

1. **Sensing checks the wrong converter.** Its converter findings use the STM32G474. The priced Revision E drive uses the STM32H743, and so does the supplies page.
2. **Sensing misread the moteus noise report.** The blog says the noise *repeats every* 8 counts. It does not say the noise is 8 counts tall. The "391 mA" has no basis.
3. **The supplies page's main fix has a trap.** If one delay chip both resets the monitor and blocks the gates, the gates are released while the monitor is still loading. That leaves the same gap of up to 140 ms.
4. **The power page's bootstrap sum is wrong as printed.** It should give 4.01 V, not 3.9 V, before ripple.
5. **The two pages disagree about the gate supply.** Power treats 5.15 V as the working value. Supplies treats it as the lowest allowed value. That changes the spare gate voltage from 0.75 V to about 0.5 V.
6. **The power page missed a published measurement.** EPC's own guide shows the gate voltage on a board with the split resistors. It supports the page's main proposal.

**What survives:** the split gate resistors, the driver's slow enable pin, the divider drift, the 34 ms sensor start, the monitor's pull-up pins and the reference supply problem. None of it justifies building Revision E.

## Power stage

| Claim | Finding | Verdict | Our evidence |
|---|---|---|---|
| EPC's motor boards use 10 Ω on and 0.47 Ω off | 1 | **Upheld** | Read on the drawings: [EPC91202][s202] sheet 4, R1–R4. [EPC91124][s124] sheet 6, R1–R4 |
| The general EPC2361 board uses 0 Ω off | 1 | **Corrected** | The data sheet, p. 6, does say 0 Ω. The board's schematic, in our own `docs/rev-c/datasheet-log.md:173`, shows **0.47 Ω**. So three EPC boards share that value |
| The project had not noticed split resistors | 1 | **Corrected** | True for the two motor boards. But Revision C already modelled 1 Ω and 0.47 Ω (`docs/rev-c/TRANSISTOR.md`, step 3). Revision E dropped the split |
| Revision E uses one resistor for both directions | 1 | **Upheld** | `reve/lab/small_edge.py:67` says both pins share one resistor. `GATES.md` says the same |
| 11 Ω uses up nearly all of the pause | 2 | **Upheld, as a strict test** | Sums repeat: 104 ns typical, 159 ns at the extremes. The end point is 1.1 V, where the switch carries only 18 mA. Most load current stops earlier, near 2 V |
| The split lowers the "off" gate bump from 0.9 V to 0.4 V | 3 | **Upheld, now stronger** | [EPC91202 guide][g202] Figure 8, p. 9: a measured bump of 400 mV at most, at 48 V and 50 A. The 0.9 V for 11 Ω is still only an estimate |
| The EPC guides do not show the voltage | Unknowns | **Corrected** | They do not show the driver *pin*. They do show both *gate* voltages (same figure) |
| The LMG1205 lockout may release near 2.3 V | 4 | **Upheld** | [LMG1205][lmg] p. 6: 2.5 V minimum, less 0.2 V typical. EPC2361 Figure 4 reads about 5 mΩ at 2.5 V, hot |
| Bootstrap supply falls to 3.9 V at 92% duty | 5 | **Corrected** | See the sum below |
| All candidate drivers share the −0.3 V pin limit | 6 | **Upheld** for LMG1205, MP8699B and STDRIVEG600 | Pages 4, 3 and 4 of their sheets. We did not open the uP1966E |
| EPC's boards imply tiny wiring, common violations or a harsh model | 6 | **Corrected** | A fourth reason was missed: a stronger driver. See below |
| UCC27282 enable takes 1.5 µs | 7 | **Upheld** | Its sheet, p. 5: typical, no maximum |
| DRV8353 adds 100–200 ns in one current direction | 7 | **Upheld** | [DRV8353][drv] p. 37. Its own word is "approximately" |
| ST driver stops in 119 ns, against 230 ns | 11 | **Corrected** | The sum is right, but the comparison is unequal. See below |
| moteus had gate ringing damage on one revision | 12 | **Upheld** | `drv8323.h:240–252`. The later revision is still held to 100 mA, below the 370 mA of older boards |

**Bootstrap sum.** The diode loses at most 1 V at 100 mA, with a slope of at most 3.6 Ω (p. 6).
At 139 mA that is 1 + 0.039 × 3.6 = 1.14 V, not 1.24 V. Then 5.15 − 1.14 = **4.01 V**.
That just touches the 4 V minimum. The 0.08 V ripple with 2.2 µF takes it to about 3.93 V.
So 92% duty still fails, but by a much thinner margin than printed. The project's own model gives 3.70 V.

**The missed reason in finding 6.** The page tests only the ST driver, at 1.2 Ω.
EPC91124 uses the MP8699B, whose pull-down is 0.2 Ω typical (p. 4).
It reaches −0.3 V at 0.3 ÷ 0.2 = 1.5 A. That needs 1.5 × (0.2 + 0.47 + 0.4) = **1.6 V** of shift.
Revision E's model computes shifts of 0.98 to 1.79 V. So that board could survive most of them by driver strength alone.
This makes experiment P1 more useful with the MPS driver than with the ST one.

**The unequal comparison in finding 11.**
- The ST limits of 60 ns are for a 25 °C chip and a 6 V supply ([STDRIVEG600][st] pp. 6–8). The LMG1205's 50 ns covers −40 to 125 °C.
- The ST output resistance is also given at 6 V, not 5.15 V. It will probably be higher at 5.15 V.
- Treat 119 ns as a hopeful estimate, not a limit. The direction of the result probably holds, because most of the gain comes from the smaller resistor.

## Current sensing

| Claim | Finding | Verdict | Our evidence |
|---|---|---|---|
| Amplifier noise is 39 and 49 nV/√Hz, bandwidth 1.1 MHz | 1 | **Upheld** | INA296A pp. 6–7. The 102.5 mA repeats |
| Converter noise and offset: 67.3 dB, 1.3 and 4.2 counts | 2, 3 | **Right numbers, wrong part** | [STM32G474][g4] tables 71–72 agree. See below |
| Converters disturb each other by "a few" counts | 4 | **Right text, wrong part** | [ES0430][es] p. 16. "A few" is the worst case, with *every* converter on the chip in step. Revision E needs three |
| "No Revision E page mentions this" | Answer | **Corrected** | `SCHEDULING.md:43` cites section 2.7.11. READOUT and DYNAMOMETER link the sheet. Section 2.7.8 is indeed not discussed |
| moteus saw noise of about 8 counts, or 391 mA for us | 5 | **Refuted** | The [blog][mj] describes noise periodic at an 8-count *interval*. It gives no size in counts |
| About 2% of moteus boards failed a noise test. One channel stayed bad near 2,048 | 5 | **Upheld** | Same blog, read through a summariser |
| INA241A holds its output 1 µs, up to 125 kHz | 7 | **Upheld** | Its data sheet, p. 16 |
| Source resistance limits are 100 Ω and 680 Ω | 14 | **Right numbers, wrong part** | G474 p. 141. The H743 has its own limits, which we did not read |
| Modulator noise: 18.4 to 2.51 mA | 8 | **Upheld** | [SBAA666][sb] p. 10, table 4-1. Measured in 1 mΩ at 3 A |
| Modulator zero drift is 1 and 1.2 µV/°C | 9 | **Upheld** | Both data sheet tables |
| Shunt may change 1% in 2,000 h | 10 | **Upheld** | Bourns sheet p. 1. It is a maximum at full load and 130 °C |
| moteus cuts the fraction off its zero | 12 | **Upheld, but not new** | The code agrees. `docs/rev-c/ZERO-CODES.md` already reports it, with the same 53.71 mA, and proposes the same fix |
| The x1's driver chip drifts 10 µV/°C | 13 | **Upheld** | DRV8353 p. 14, typical. The "100 times" compares a typical value with a maximum |
| TI held 0.1% without a divider | 17 | **Upheld with a limit** | [TIDUCE8A][td] tested only up to ±10 A, one phase at a time |
| Divider can drift 1.7 mA/°C | Slow error | **Upheld** | 0.34 × 50 ppm × 2.5 V ÷ 25 mV/A = 1.7 mA. It assumes resistors that Revision E has not chosen |

**Which converter?** `docs/rev-e/PRICE.md:15` prices the drive with an H743.
`docs/rev-e/SCHEDULING.md` finds that the G474 misses its deadline by 460 to 1,925 clocks. It then plans three H743 converters at 12 bits.
READOUT itself still quotes the G474, so the researcher followed a stale page. That page needs correcting too.

What the H743 sheet gives ([DS12110][h7] table 176, p. 278):

- Conditions: 16 bits, 25 MHz, ball-grid package. Its note says flat packages may differ. Revision E plans 12 bits, 30 MHz and a flat package.
- One 16-bit count is 48.83 ÷ 16 = 3.05 mA on the heavy path.
- Offset is ±10 counts typical, or about **31 mA**. The page says 63 to 205 mA.
- Noise from 77.0 dB: 23,170 ÷ 7,079 = 3.27 counts, or 10 mA. Rounding to 12 bits adds 48.83 ÷ √12 = 14 mA. Together: 17 mA, not 31 mA.
- One reading is then √(102.5² + 17²) = 104 mA, not 107 mA.

**Result:** the main conclusion, that the amplifier sets the noise, gets stronger. The converter's share of slow error probably shrinks. The divider's share does not change.

**The H743 has its own warning, but not for the planned chip version.** [ES0392][es7] section 2.9.7 says overlapping conversions might reduce accuracy. Its table marks this for versions Y and W, and as not applicable to version V, which the project names. Buying the right version matters.

**Effect on the advice:**
- "Do not buy a 16-bit converter" is moot. The priced processor already has them.
- "Use bulb sampling" and experiment C are G474 advice. Do not copy them to the H743 without checking.
- The warnings still matter for moteus and for any G474 version.

## Supplies and start-up

| Claim | Finding | Verdict | Our evidence |
|---|---|---|---|
| iCE40 pins pull up before loading, 11 to 128 µA | 1 | **Upheld** | [Lattice sheet][ice] pp. 26 and 32. 4.7 kΩ gives 0.60 V |
| The monitor is "meant to block the motor" | Headline | **Corrected** | `MONITOR.md` says a separate hardwired veto must work without the FPGA. It also asks for a path around FPGA loading. The page fills in numbers. It does not reveal a forgotten hazard |
| Loading takes up to 140 ms | 2 | **Upheld** | p. 38, table 4.23. Counted from power-on reset *or from release of the reset pin* |
| Core supply should come first | 3 | **Upheld** | pp. 29–30. The rule is only that each supply passes 0.5 V before the next starts |
| Lattice describes harm from the wrong order | 3 | **Upheld** | [Answer 5411][l5411]. It concerns the pin supplies VCCIO0 and VCCIO2 coming before the core, and names only "iCE40" |
| Sensor needs 34 ms after power-on | 4 | **Upheld** | [TMCS1133][tm] p. 9, typical only, and p. 33 |
| No supply watcher is chosen | Summary | **Corrected** | `items.psv` lists a TLV3201 for "Branch voltage supervision". Nothing is named for the logic supply |
| Ordinary supervisors take 8 to 40 µs | 5 | **Upheld** | TPS3808 p. 7, TPS3890, LMR38020 p. 6. All typical |
| `ISLAND.md` "uses 0.5 µF" | 5 | **Corrected** | 0.5 µF is that page's halved stress case. The page already says a 4 V circuit runs out in 2.78 µs, short of its own 3.3 µs |
| LMR38020 allows 80 V, 85 V absolute | 6 | **Upheld** | p. 4. `SPILLWAY.md` gives 78 to 102 V, but at the input switch |
| REF3450 fits neither rail | 7 | **Upheld** | [REF34][ref] pp. 5–6: 12 V limit in use. 12 × 1.015 × 1.018 = 12.4 V |
| The clamp cannot protect 63 V parts | 8 | **Upheld** | ST table 2: 53.2 to 58.8 V at 1 mA, 0.468 Ω |
| Isolated gate supply fits | 9 | **Upheld in part** | We confirmed 10–18 V, 28.4 ms and the 7.3 V cutoff. We did not check the fault behaviour |
| Old stop input draws 0.62 mA | 10 | **Upheld** | `docs/rev-c/PERMISSION.md:27`. Schlegel asks for 5 V and 1 mA |
| XT60W-M is 35 A at up to 85 K rise | 11 | **Upheld** | Maker's sheet p. 1. The page omits its lower limit of **−20 °C** |
| Fuse limit of 10 kA is unclear | 12 | **Upheld** | JJN p. 2. The wording is as ambiguous as the page says |
| H743 draws 226 mA typical, 550 mA at most | 13 | **Upheld** | DS12110 p. 215 |
| `docs/system-map.md:111` contradicts the iCE40 | Contradictions | **Refuted** | That page describes the first board, which has another FPGA. It warns that pins are undefined while loading. It is only a trap if copied |

**The trap in proposal 1.** The page suggests a TPS3808 with a delay of 180 to 420 ms. It says the output should block the gates "not only reset the monitor".
- If that one output also holds the monitor's reset pin, loading *starts* when it lets go.
- The gates are then free at 180 ms, and the monitor may be ready only at 180 + 140 = **320 ms**.
- Better: release the monitor's reset early. Keep the gates blocked until the delay ends *and* the loaded monitor proves it is alive.
- With the reset released early, 180 ms leaves at least 40 ms over the loading time. The margin over the sensor's 34 ms cannot be guaranteed, because no maximum is published.

**Missing maker's advice on the sensor.** TI recommends an extra 10 µF on both the supply and the threshold pin in noisy circuits (TMCS1133, section 9.3).
It says fast edges can cause wrong states on the trip output.
- A blocked 10 µF on the supply would exceed the 3.8 µF that finding 5 asks for, before losses from voltage and age.
- On the threshold pin it slows start-up. With 1.05 kΩ and 200 Ω, the source is 168 Ω. 168 Ω × 10 µF = 1.7 ms, so about 8 ms to settle.

## Where the three pages disagree

| Topic | One page | Another page | Our reading |
|---|---|---|---|
| Processor | Sensing: G474 | Supplies: H743 | H743 is the priced part |
| Gate supply | Power: 5.15 V "fits", 0.75 V spare | Supplies: 5.15 to 5.5 V | `GATES.md` fails at 5.05 V and passes at 5.15 V, so 5.15 V is a floor. The clamp covers only the upper switch. The lower gate can see 5.5 V, which leaves 0.5 V before ringing |
| Amplifier supply | Sensing option 1: 3.3 V | Supplies: 5 V rails | No clash, but nobody has budgeted a quiet 3.3 V analog supply |

## Evidence the pages missed

- **EPC91202 guide, Figure 8, p. 9.** This is a measurement by the maker at 48 V, 100 kHz, 50 ns pause and 50 A. By eye, the lower gate falls in roughly 25 to 30 ns. The page's hand estimate was 18 ns to the threshold. EPC credits its layout and the transistor's low Miller ratio, not the resistor.
- **MP8699B's 0.2 Ω pull-down**, as explained above.
- **H743 converter table and error sheet**, as explained above.
- **TI's 10 µF advice** for the TMCS1133.
- **Our own earlier pages:** ZERO-CODES for the moteus zero, and TRANSISTOR for split resistors.

## Suggested changes to the experiment cards

- **P1:** run the MP8699B case first. It is the EPC board most likely to pass.
- **P1, extra check:** compare the model with Figure 8 before trusting its pin voltages. A model that cannot reproduce a 400 mV bump should not reject a driver.
- **Sensing C:** redo the plan for the H743, or label it as a G474 and moteus test.
- **Sensing D:** keep the 17 ppm/°C divider term. Drop the 2.9-count converter term, which comes from the G474.
- **Supplies S1:** add the monitor's loading time and both ways of wiring its reset pin.

## What we did not check

- **No web search was possible.** The shared search allowance had run out. We could open known addresses only. So "no contrary evidence found" means little here, above all for short dips below −0.3 V and for damage from a wrong supply order.
- **Power:** the Nexperia snubber rule, the uP1966E, the Panasonic vibration table, the bus capacitor count on EPC91202 and all prices. For the LMG1210 we checked only its limits.
- **Sensing:** the ROHM layout results, the INA240 pages, and the ripple estimate in finding 6.
- **Supplies:** the ECP5 columns, the Omron and EAO contacts, the JST connector, the flash memory, the TLV62569 and the forum threads.
- **The moteus blog and Lattice answer** were read through a page summariser. We asked twice about the "8" and got the same answer both times.
- **Graph values** were read by eye.

[s202]: https://epc-co.com/epc/Portals/0/epc/documents/schematics/EPC91202_Schematic.pdf
[s124]: https://epc-co.com/epc/Portals/0/epc/documents/schematics/EPC91124_Schematic.pdf
[g202]: https://epc-co.com/epc/portals/0/epc/documents/guides/EPC91202_qsg.pdf#page=9
[lmg]: https://www.ti.com/lit/ds/symlink/lmg1205.pdf#page=6
[drv]: https://www.ti.com/lit/ds/symlink/drv8353.pdf#page=37
[st]: https://www.st.com/resource/en/datasheet/stdriveg600.pdf#page=6
[g4]: https://www.st.com/resource/en/datasheet/stm32g474re.pdf#page=149
[es]: https://www.st.com/resource/en/errata_sheet/dm00500968-stm32g471xx473xx474xx483xx484xx-device-errata-stmicroelectronics.pdf#page=16
[es7]: https://www.st.com/resource/en/errata_sheet/es0392-stm32h742x743xig-st32h750xb-and-stm32h753xi-device-errata-stmicroelectronics.pdf#page=29
[h7]: https://www.st.com/resource/en/datasheet/stm32h743zi.pdf#page=278
[mj]: https://blog.mjbots.com/2023/07/24/stm32g4-adc-performance-part-2/
[sb]: https://www.ti.com/lit/pdf/sbaa666
[td]: https://www.ti.com/lit/ug/tiduce8a/tiduce8a.pdf#page=28
[ice]: https://www.latticesemi.com/view_document?document_id=51968
[l5411]: https://www.latticesemi.com/support/answerdatabase/5/4/1/5411
[tm]: https://www.ti.com/lit/ds/symlink/tmcs1133.pdf#page=9
[ref]: https://www.ti.com/lit/ds/symlink/ref34.pdf#page=5
