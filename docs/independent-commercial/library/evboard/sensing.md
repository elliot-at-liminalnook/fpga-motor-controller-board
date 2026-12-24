# Current sensing for Revision E: noise, drift and input range

*Research page. Where it differs, the [corrected report](REPORT.md) and [second reviews](SECOND.md) replace it.*

Written 2026-12-23. Every milliampere (mA) figure is a hand calculation from data sheets unless it says "measured". We have built and measured nothing.

## Answer

**Random noise is not the limit. Slow error is, and the largest slow errors are not in the amplifier.**

- One reading of the planned heavy channel wobbles by about **107 mA rms** (root mean square, the typical size). The amplifier makes 102 mA of that. The converter makes 31 mA.
- The mean of 75 readings, one control step of 50 µs, wobbles by about **12 mA per phase**, or 10 mA in the torque-making current.
- Below 100 Hz only about **1.2 mA** remains, against a target of 10 mA.
- A 16-bit converter in the same place would lower the noise of one reading by only 4%.
- The amplifier drifts by at most 0.2 mA per °C. The 0.66 divider behind it can drift by **1.7 mA per °C** with the 0.1%, 25 ppm/°C resistors that this project already uses elsewhere.
- The converter's typical offset is 1.3 counts (63 mA) at 25 °C, and 4.2 counts (205 mA) in the wider-temperature table.
- The converter's error sheet warns of "a few" counts of extra error when all converters run together. One count is 49 mA. No Revision E page mentions this.

**Two better candidates, neither tested:**

1. **Remove the divider.** Use a 1 mΩ shunt and an INA296A2 on 3.3 V, centred at 1.65 V. TI has built and measured a similar channel (finding 17). Estimate: 8 mA per control step, 0.15 mA per °C, range ±72 A. It costs twice the shunt heat, and it leaves little room for a trip near 72 A.
2. **Send bits instead of volts.** An isolated modulator (AMC1306M05 or AMC0106M05) needs no divider and no analog converter. Estimate: 3.6 mA per control step with 0.5 mΩ. TI measured this noise level on a switching 48 V bridge. Its own zero drift is worse: up to 2 to 2.4 mA per °C.

## Terms

- **Shunt:** a small resistor in the motor lead. Its voltage shows the current.
- **Count:** the smallest step of the converter. Here it is 48.83 mA on the heavy path and 4.88 mA on the small path.
- **Common mode:** the voltage that both shunt ends share. In a motor lead it jumps by the full supply at every switching edge.
- **Noise density:** noise per square root of bandwidth, in nV/√Hz.
- **Drift:** a slow change of the reading with temperature or age.
- **Modulator:** a chip that turns a voltage into a fast stream of single bits. A digital filter turns the stream into a number.
- **OSR:** how many of those bits go into one number.
- **ppm:** parts per million. 10,000 ppm is 1%.

## What it would change in our design

Revision E stays a written design. These are changes to the page, not purchases.

1. **Add a slow-error budget to [READOUT](../../../rev-e/READOUT.md).** It has columns for the amplifier only. Add the divider, converter, voltage reference, shunt temperature and shunt ageing.
2. **Drop the 0.66 divider, or specify a matched resistor pair with a stated ratio drift.** Two separate 25 ppm/°C resistors are not good enough.
3. **Do not buy a 16-bit converter to lower noise.** Buy a larger shunt voltage or a modulator.
4. **Fix the converter schedule on paper.** One fixed input per converter, all converters set alike, one shared clock, started together. Use "bulb" sampling, as the error sheet advises for a single input.
5. **Prefer INA296A over INA241A for averaging through the whole cycle.** The INA241A freezes its output for 1 µs at an edge. This agrees with our [APERTURE](../../../rev-e/APERTURE.md) page.
6. **Keep a fresh gain check in the service plan.** The shunt may age by 1%, which is more than our 0.5% accuracy target.
7. **For moteus, try a small firmware change:** keep the fraction when it averages its zero reading (finding 12).

## Noise by hand

**One reading, heavy path.** Shunt 0.5 mΩ, amplifier INA296A3 or INA241A3, gain 50.

- We assume the amplifier behaves like one simple low-pass filter. Its noise bandwidth is then 1.1 MHz × π/2 = 1.728 MHz.
- √1,728,000 = 1,314.5. Then 39 nV × 1,314.5 = 51.3 µV.
- 51.3 µV ÷ 0.5 mΩ = **102.5 mA**.
- One count is 3.3 V ÷ (4,096 × 0.66 × 50 × 0.5 mΩ) = 48.83 mA.
- Converter noise from 67.3 dB: (2,048 ÷ √2) ÷ 10^(67.3/20) = 1,448 ÷ 2,317 = 0.625 count = **30.5 mA**.
- Together: √(102.5² + 30.5²) = **106.9 mA**, or 2.19 counts.

**One control step.** 75 readings in 50 µs are 667 ns apart. The amplifier forgets most of its noise in that time: e^(−2π × 1.1 MHz × 667 ns) = 0.01. So the readings count as independent.

- 106.9 ÷ √75 = **12.3 mA per phase**.
- Torque-making current: × √(2/3) = **10.1 mA**.
- On an M8325s (0.083 N·m/A) with 15:1 gears that is 0.0101 × 1.245 = 0.013 N·m at the joint, before losses.

**Below 100 Hz.** The noise spreads evenly up to 750 kHz. 106.9 × √(100 ÷ 750,000) = **1.2 mA**.

**A filter in front of the amplifier does not reduce this noise.** The amplifier makes it after that filter. A filter behind the amplifier would. A perfect 50 µs average of the amplifier alone would give 39 nV × √10,000 ÷ 0.5 mΩ = 7.8 mA. The 75 readings give 11.8 mA for the same part.

| Option | One reading, mA rms | One 50 µs step, mA rms | Linear range | Zero drift, maximum |
|---|---:|---:|---:|---:|
| Planned: 0.5 mΩ, INA296A3, 5 V, 0.66 divider | 107 | 12.3 | ±92 A | 0.2 mA/°C, plus divider 1.7 |
| 0.5 mΩ, INA296A2, 3.3 V, no divider | 138 | 16.0 | ±145 A | 0.3 mA/°C |
| **1 mΩ, INA296A2, 3.3 V, no divider** | 69 | 8.0 | ±72 A | 0.15 mA/°C |
| 0.5 mΩ, AMC1306M05 modulator | 5.3 at OSR 256 | 3.6 | ±100 A | 2 mA/°C |
| 0.5 mΩ, AMC0106M05 modulator | 5.0 at OSR 256, scaled from a measurement | 3.4 | ±100 A | 2.4 mA/°C |
| TMCS1133A1, magnetic, 5 V, amplifier noise only | 171 | 19.7 | ±92 A | 1.0 mA/°C |
| Small path: 5 mΩ, INA296A3, 0.66 divider | 10.7 | 1.2 | ±9.2 A | 0.02 mA/°C, plus divider 0.17 |

*Drift excludes the converter and the voltage reference. TI specifies the INA296A at 5 V; noise at 3.3 V is unverified.*

Steps for the other rows:

- **INA296A2, 1 mΩ:** 49 nV × 1,314.5 = 64.4 µV = 64.4 mA. One count is 3.3 ÷ (4,096 × 20 × 1 mΩ) = 40.3 mA, so the converter adds 25.2 mA. Together 69.2 mA. Range: (3.3 − 0.2 − 1.65) V ÷ 20 mV/A = 72.5 A.
- **INA296A2, 0.5 mΩ:** 128.8 mA and 50.4 mA give 138 mA. Range: 1.45 V ÷ 10 mV/A = 145 A.
- **AMC1306M05:** a full 50 mV sine is 35.4 mV rms. 82.5 dB below that is 2.65 µV, or 5.3 mA. A new number comes every 12.8 µs, so about four fit in one step. Neighbouring numbers of this filter overlap by 39%. The mean is therefore 5.3 ÷ 2 × 1.35 = 3.6 mA.
- **TMCS1133:** 130 µA/√Hz × 1,314.5 = 171 mA.

## Slow error by hand, heavy path

| Source | Size | Does it make false torque? |
|---|---:|---|
| Amplifier zero drift, maximum | 0.1 µV/°C ÷ 0.5 mΩ = 0.2 mA/°C | Yes |
| Divider, two 25 ppm/°C resistors moving in opposite directions | 1.7 mA/°C | Yes, where the phases differ |
| Voltage reference, 6 ppm/°C on 2.5 V | 15 µV/°C ÷ 25 mV/A = 0.6 mA/°C | No, if all three phases share it |
| Converter offset, typical, 25 °C | 1.3 counts = 63 mA | Yes, until zeroed |
| Converter offset, typical, wider temperature and supply | 4.2 counts = 205 mA | Yes. How it moves with temperature is not given |
| Shunt temperature, up to 100 ppm/°C | 1 mA/°C at 10 A, 6 mA/°C at 60 A | Yes, grows with current |
| Shunt ageing, 2,000 h at full load | up to 1%: 100 mA at 10 A, 600 mA at 60 A | Yes, grows with current |

**Divider arithmetic.** A share of 1 − 0.66 = 0.34 of any mismatch reaches the ratio. 0.34 × 50 ppm/°C = 17 ppm/°C. On the 2.5 V centre that is 42.5 µV/°C. Divided by 25 mV/A it is 1.7 mA/°C. Over 35 °C it reaches 60 mA. The worst case needs both resistors at opposite limits; typical pairs will be better.

READOUT allows 15 mA per channel for all zero errors together. The divider alone could use that in 9 °C.

## Findings

**1. The amplifier, not the converter, sets the random noise.**
- Value: 39 nV/√Hz typical for gain 50, 49 for gain 20, 28 for gain 200; bandwidth 1.1 MHz typical. Conditions: 25 °C, 5 V supply, 48 V common mode.
- Source: [INA296A SBOSA04D](https://www.ti.com/lit/ds/symlink/ina296a.pdf#page=7), pages 6 and 7. [INA241A SBOSA30D](https://www.ti.com/lit/ds/symlink/ina241a.pdf#page=7) prints the same figures.
- Type: maker's specification, then estimate. Confidence: high for the density, medium for the mA, because the noise bandwidth is our assumption.
- Affects: [READOUT](../../../rev-e/READOUT.md), [CALIBRATION](../../../rev-e/CALIBRATION.md).

**2. Converter noise is 0.62 count at best conditions and nearer 1 count over temperature.**
- Value: signal-to-noise ratio 67.3 dB typical (0.625 count) at 25 °C and 3.3 V; 63.6 dB typical (0.96 count) from −40 to 125 °C. Single-ended, several converters running, 100-pin package.
- Source: [STM32G474 DS12288 Rev 6](https://www.st.com/resource/en/datasheet/stm32g474re.pdf#page=149), tables 71 and 72, pages 149 and 150.
- Type: maker's characterization, not tested in production. Confidence: high for the number, low that a real board reaches it (findings 4 and 5).
- Affects: READOUT, `reve/lab/relative.py`.

**3. Converter offset is larger than amplifier offset.**
- Value: 1.3 counts typical at 25 °C and 4.2 counts typical in the wide table. In mA: 63 and 205. The amplifier's maximum is 10 µV, or 20 mA.
- Source: DS12288 tables 71 and 72; INA296A page 5.
- Type: maker's specification. Confidence: high that it matters. Low for the drift itself, because the two tables also differ in supply voltage.
- Affects: READOUT. `reve/lab/relative.py` draws 1.30 counts of offset but only 0.7 count of drift over 35 °C. The tables do not support the 0.7.

**4. The converters disturb each other, and the error sheet says so.**
- Value: "a few LSBs" (counts) of uneven step size when all converters work together. Three counts would be 146 mA on the heavy path and 15 mA on the small path.
- Conditions: caused by switching the input selector during another converter's conversion. Continuous and bulb sampling are exempt.
- Source: [ES0430 Rev 10](https://www.st.com/resource/en/errata_sheet/dm00500968-stm32g471xx473xx474xx483xx484xx-device-errata-stmicroelectronics.pdf#page=16), section 2.7.8, pages 16 and 17. Section 2.7.11, page 17, lists the safe clock settings.
- Type: maker's specification. Confidence: high. The size on our board is unknown.
- Affects: READOUT and [DYNAMOMETER](../../../rev-e/DYNAMOMETER.md), which uses one shared trigger for all three channels.

**5. A maker who ships this converter family saw much more noise than the data sheet suggests.**
- Value: repeating noise of about 8 counts, and wide noise from about code 2,030 to 2,048. About 2% of production boards failed a noise test. 8 counts would be 391 mA on our heavy path.
- Conditions: moteus r4.11 and n1, a smaller 48-pin package without its own analog ground pin.
- Cure: one shared synchronous clock, equal settings and simultaneous starts removed the repeating noise. One channel per board still misbehaved near 2,048, cause unknown.
- Source: [mjbots, STM32G4 ADC performance part 2, 2023-07-24](https://blog.mjbots.com/2023/07/24/stm32g4-adc-performance-part-2/).
- Type: measured by the vendor, on a few boards. Confidence: medium. The 100-pin package may do better.
- Affects: READOUT. **Zero current sits at code 2,048, the troubled spot.** Moving the zero point by 100 counts would avoid it and cost 5% of the range.

**6. Common-mode error is far larger than the noise, but it repeats with the switching.**
- Value: rejection of 105 dB typical at 50 kHz. At 37.8 V and half duty, the first harmonic of the lead voltage is (2/π) × 37.8 = 24 V. 24 V ÷ 177,800 = 135 µV, or **270 mA** of ripple at the switching rate.
- Source: INA296A page 5; INA241A page 5. The INA240 has 93 dB ([SBOS662C](https://www.ti.com/lit/ds/symlink/ina240.pdf#page=5), page 5).
- Type: estimate from a typical figure at 50 kHz, not our 60 kHz. Confidence: medium.
- A full-cycle average cancels an ideal repeating ripple. One reading per cycle keeps whatever part falls on it.
- Affects: [APERTURE](../../../rev-e/APERTURE.md).

**7. The INA241A freezes its output at every edge.**
- Value: holds for 1 µs. A second edge within the next 3 µs is not held. Rated to 125 kHz switching.
- At 60 kHz, two edges per 16.7 µs mean that 12% of the cycle is held. Edges closer than 3 µs occur below 18% and above 82% duty.
- Source: INA241A page 16. The INA296A data sheet describes no such hold.
- Type: maker's specification, then arithmetic. Confidence: high.
- A search excerpt of a TI forum thread reports a user who saw a 1.5 µs lag at 48 V and lost use below about 15% duty. We could not open the thread, so treat it as low confidence.
- Affects: APERTURE. It supports that page's preference for a sensor that never stops tracking.

**8. A modulator reached 2.5 to 6 mA of noise on a switching 48 V bridge.**

| OSR | Noise, mA rms | Delay, µs |
|---:|---:|---:|
| 32 | 18.4 | 2.4 |
| 64 | 5.93 | 4.8 |
| 128 | 3.46 | 9.6 |
| 256 | 2.51 | 19.2 |

- Conditions: AMC0106M05, 1 mΩ shunt in the motor lead, 3 A, 20 MHz clock, 1,200 readings at the centre of a 10 kHz cycle, gallium nitride transistors.
- At zero current TI saw no visible disturbance from edges of 13 V/ns.
- Source: [TI SBAA666](https://www.ti.com/lit/pdf/sbaa666), table 4-1 on page 10, sections 4.3 and 4.4 on pages 9 to 12.
- Type: measured, by the chip's maker, on one board. Confidence: medium to high.
- Cross-check: the AMC1306M05 data sheet predicts 2.65 µV. TI's 2.51 mA in 1 mΩ is 2.51 µV. They agree within 6%.
- With our 0.5 mΩ shunt, double the mA values.
- Affects: READOUT, which leaves this noise blank as "filter dependent".

**9. The modulators drift more at zero than the INA296A.**

| Part | Offset at 25 °C, maximum | Drift, maximum | Gain drift, maximum |
|---|---:|---:|---:|
| INA296A3 | 10 µV | 0.1 µV/°C | 1 ppm/°C |
| AMC1306M05 | 50 µV | 1 µV/°C | 40 ppm/°C |
| AMC0106M05 | 200 µV | 1.2 µV/°C | 50 ppm/°C |

- Source: INA296A pages 5 and 6; [AMC1306M05 SBAS734D](https://www.ti.com/lit/ds/symlink/amc1306m05.pdf#page=8), page 8; [AMC0106M05 SBASAS7A](https://www.ti.com/lit/ds/symlink/amc0106m05.pdf#page=7), page 7.
- Type: maker's specification. Confidence: high.
- The comparison is closer than it looks. The modulators have no divider and no analog converter behind them. The AMC1306's typical drift, 0.25 µV/°C, is 0.5 mA/°C.
- Both accept ±50 mV linearly and clip at ±64 mV. That is ±100 A and ±128 A in 0.5 mΩ.
- Affects: READOUT.

**10. The shunt can use up the accuracy target by itself.**
- Value: up to 1.00% change after 2,000 h at full load, up to 0.50% from soldering, ±100 ppm/°C for the 0.5 mΩ part, below 3 nH.
- Conditions: load life at a terminal temperature of 130 °C. Our cooler use should age it less, but no figure is given.
- Source: [Bourns CSS4J-4026](https://bourns.com/docs/product-datasheets/css4j-4026.pdf), page 1.
- Type: maker's specification. Confidence: high.
- The target in [EVALUATION](../../../rev-e/EVALUATION.md) is 0.5% of reading.
- The sheet says "low thermal EMF" without a number. A voltage of 1 µV from uneven heating would read as 2 mA.
- Inductance: 3 nH ÷ 0.5 mΩ = 6 µs. The simulation covers 0.35 to 1.6 µs. The installed value depends on how the sense wires are routed.

**11. Copper and solder can add many percent if the sense pads are wrong.**
- Value: a 2.00 mΩ part read as 2.36 mΩ (18% high) with poor sense routing, and 2.04 mΩ (2% high) with better routing.
- Source: [ROHM 68AN100E Rev.001](https://fscdn.rohm.com/en/products/databook/applinote/common/pcb_layout_guide_for_sensing_circuits_using_shunt_resistors_an-e.pdf), pages 3 and 4.
- Type: measured by a shunt maker. Confidence: medium. The same stray resistance on 0.5 mΩ would be four times larger in percent.
- Our chosen shunt has four terminals, which helps. Each board still needs its own gain calibration.
- Affects: READOUT, [CALIBRATION](../../../rev-e/CALIBRATION.md).

**12. moteus throws away the fraction of its zero reading.**
- It averages 256 readings, then stores a whole number (`uint16_t`). The rest is cut off.
- Each phase is then wrong by 0 to 1 count. The part common to all phases makes no torque. The worst difference makes 2/3 count of false torque-making current.

| Board and gain | One count | Worst fixed error |
|---|---:|---:|
| x1, gain 20 | 80.6 mA | 54 mA, about 0.07 N·m at a 15:1 joint |
| c1, gain 20 | 20.1 mA | 13 mA |
| c1, gain 40 | 10.1 mA | 7 mA |

- Source: `fw/bldc_servo.cc` lines 1087 to 1113 and 1019, `fw/bldc_servo_structs.h` line 157, moteus commit dfd74db.
- Type: code reading, then arithmetic. Confidence: high for the code, medium for its effect.
- It is a fixed error until the next start, so a force loop can correct it. Open-loop torque cannot.
- Affects: [QUIETFW](../../topics/QUIETFW.md), [FALSESTOP](../../topics/FALSESTOP.md).

**13. The moteus x1's driver chip drifts about 100 times faster than the INA296A's limit.**
- Value: 10 µV/°C typical, no maximum. In 0.5 mΩ that is 20 mA/°C. Offset ±3 mV, or ±6 A, before zeroing.
- 10 °C of warming could make 200 mA per phase. The worst mix of signs makes 4/3 of that: 267 mA, or 0.33 N·m at a 15:1 M8325s joint. That is 2% of the 17.3 N·m load.
- Source: [DRV8353 SLVSDY6A](https://www.ti.com/lit/ds/symlink/drv8353.pdf#page=14), page 14. The x1 schematic lists DRV8353S. The c1's DRV8323 has the same drift ([SLVSDJ3D](https://www.ti.com/lit/ds/symlink/drv8323.pdf#page=17), page 17), which is 5 mA/°C in its 2 mΩ.
- Type: maker's typical value, then estimate. Confidence: medium.
- Neither sheet gives a noise figure. We found none elsewhere either.
- This counts against the current advice for joints that hold for hours without a restart. It does not overturn it: 2% matters little next to gear friction.

**14. The divider also slows the converter's input.**
- Value: the converter allows at most 100 Ω of source resistance at its shortest sampling time, and 680 Ω at 12.5 cycles (208 ns at 60 MHz, fast input).
- Source: DS12288 table 67, page 141.
- 75 readings in 2,100 clocks leave 28 clocks each. 12.5 for sampling and 12.5 for conversion use 25. It fits, with 3 to spare.
- Type: maker's specification, then arithmetic. Confidence: high. Our divider values are not written down, so we cannot check them.
- The amplifier drives at most 1 nF without a series resistor (INA296A, page 6).

**15. The INA240 is quieter per reading only because it is slower.**
- Value: 40 nV/√Hz, 400 kHz, and 9.6 µs to settle within 0.5%. The INA296A takes 1.5 µs.
- Source: INA240 pages 5 and 6; INA296A page 6.
- Type: maker's specification. Confidence: high.
- One reading in 0.5 mΩ: 40 nV × √628,000 ÷ 0.5 mΩ = 63 mA. At 60 kHz one cycle lasts 16.7 µs, so 9.6 µs is too slow for this method.

**16. The input voltage range is comfortable for all candidates.**
- INA296A and INA241A work from −5 to 110 V and survive −20 to 120 V (pages 4 and 5). Our supply is 37.8 to 50.4 V.
- The moteus driver chips accept only ±0.15 V of common mode. That is why those boards sense at the low side and read only while the low switch is on.
- Type: maker's specification. Confidence: high. Ringing on a real board is unknown.

**17. TI built a channel without a divider, and its average reading held up well while switching.**
- Design: 5 mΩ shunt in the motor lead, INA240A1 on 3.3 V centred at 1.65 V, 48 V, gallium nitride transistors.
- Average error stayed within 0.1% from −25 to 85 °C after one calibration at 25 °C. The design's full range is 33 A, so 0.1% is at most 33 mA, or 165 µV at the shunt.
- Edges still left a mark: up to 150 mV at the output, equal to **1.5 A**, settling in about 2 µs. TI advises ignoring readings for about 2.5 µs.
- Another phase's switching also showed up on the measured phase, through ground.
- Source: [TI TIDUCE8A](https://www.ti.com/lit/ug/tiduce8a/tiduce8a.pdf), pages 28 to 31, 34 and 35.
- Type: measured by the chip's maker, on one board, with multimeters and an oscilloscope. The converter was not part of the accuracy test. Confidence: medium to high.
- In a 0.5 mΩ shunt the same voltages would read ten times larger. So this does not prove our heavy path.
- Affects: [APERTURE](../../../rev-e/APERTURE.md) and READOUT. It supports removing the divider. It also shows that an edge on one phase can disturb a "quiet" reading on another.

## Contradictions with our pages

| Page and line | It says | The source says |
|---|---|---|
| `docs/rev-e/READOUT.md`:11 | Projected drift of the heavy option is 9.33 mA over 35 °C | Correct for the amplifier alone. The divider can add 60 mA per phase, or up to 79 mA in the three-phase worst case. The converter adds an unknown amount |
| `docs/rev-e/READOUT.md`:15 | Modulator noise is "filter dependent" | 5.3 mA in 0.5 mΩ at OSR 256, from the data sheet's 82.5 dB. TI's measurement of a sister part agrees |
| `docs/rev-e/READOUT.md`:25 | Quotes converter curvature and noise, then says to check the error sheet | The error sheet's sections 2.7.8 and 2.7.11 apply directly to the planned shared trigger |
| `reve/lab/relative.py`, `draw` | Converter drift is at most 0.7 count over 35 °C. No divider drift | DS12288 gives no such limit. Its wide table has a typical offset 2.9 counts higher. One divider at its limits moves 60 mA, or 1.2 counts |
| `docs/independent-commercial/topics/FALSESTOP.md`:142 | Revision E's sensor drifts at most 0.25 µV/°C against moteus's 10 | True for the INA240 chip. The whole channel includes a divider and a converter, so the lead is smaller than the 40 to 100 times between chips |

READOUT's own amplifier numbers (20 mA offset, 0.78 mA below 100 Hz, ±92 A) match the data sheets. So does its warning about the INA241A hold.

## Evidence against the current advice

- **For the custom board:** its amplifier is much steadier than the chip inside moteus. A modulator board could also be quieter.
- **Against it:** the planned channel gives away most of that steadiness in its divider and converter. It uses the same converter family that troubled the moteus maker. Fingertip studies assume a slow noise of about 3 mA for Revision E ([SHOWDOWN](../../topics/SHOWDOWN.md)). One to three counts of converter disturbance on the small path is 5 to 15 mA.
- **Net:** nothing here justifies building Revision E for a heavy geared joint. It strengthens the case for measuring one c1 and one bare sensing channel before choosing for fingers.

## What remains unknown

- Noise of the DRV8323 and DRV8353 amplifiers. Nobody seems to have published it. We read both data sheets and ran one web search, which found only a forum user's complaint.
- Noise and offset of the INA296A at 3.3 V.
- How the STM32G474 offset moves with temperature on one chip.
- Size of the converter disturbance in the 100-pin package with our schedule.
- Noise of any of these channels below 10 Hz. TI plots it for the INA296A (figures 6-27 and 6-28, page 12), but we could not read the plots as text.
- How the INA296A recovers after an edge at our voltage. Its figure 6-33 does not name the gain.
- Real shunt inductance as seen by the sense wires.
- Thermal voltage of the chosen shunt.
- Price, stock and board area of the modulators. We did not look.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

**A. Noise of one sensing channel with no motor**
- Question: is the slow noise 1 mA or 10 mA?
- Why: it decides whether Revision E beats a c1 for gentle fingers.
- Method: a maker's evaluation board for the amplifier or modulator, shorted input, no power stage. Record 10 minutes at the planned rate. Repeat with one converter and with three.
- Expected by hand: 2.2 counts per reading. 12 mA per 50 µs mean and 1.2 mA below 100 Hz on the heavy scale.
- Would change our minds: more than 3 mA below 100 Hz on the small path, or steps that repeat with the converter schedule.
- Load: hardware. Priority: high.

**B. Zero drift with temperature**
- Question: which part drifts most?
- Method: the same channel, input shorted, warmed slowly by 35 °C. Record the amplifier output, the divider output and the converter code separately.
- Expected: amplifier up to 7 mA, divider up to 60 mA, converter unknown.
- Would change our minds: a divider below 10 mA on several samples. Then keep it.
- Load: hardware. Priority: high.

**C. Zero point away from the middle code**
- Question: does noise fall if zero current sits at code 1,948 instead of 2,048?
- Why: the moteus maker saw trouble just below 2,048.
- Method: feed a quiet, slowly changing voltage through codes 1,900 to 2,200. Plot the noise at each code, for each converter pin.
- Expected: flat at about 0.6 to 1 count.
- Would change our minds: any code region above 2 counts.
- Load: hardware. Priority: medium.

**D. Put the missing slow errors into the simulation**
- Question: how many simulated heavy channels still pass with divider drift and larger converter drift?
- Method: add 17 ppm/°C of ratio drift and 2.9 counts of converter drift to `relative.py`. Rerun the 60 °C cases without a fresh zero.
- Expected: most channels fail the 20 mA screen. 60 mA alone is three times the limit.
- Would change our minds: more than half passing.
- Load: light. Priority: high.

**E. Modulator against sampled amplifier in the current loop**
- Question: does less noise make up for more delay?
- Method: in the closed-loop simulation, replace 75 readings by a third-order filter at OSR 64, then 128. Use 12 and 7 mA rms per number at 0.5 mΩ, with delays of 4.8 and 9.6 µs.
- Expected: less current noise at rest. Slightly less margin at 1,100 Hz: 360° × 1,100 × 4.8 µs = 1.9°.
- Would change our minds: worse error while turning at 96 rad/s.
- Load: heavy. Priority: medium.

**F. Keep the fraction in the moteus zero**
- Question: does it remove a fixed torque error?
- Method: change the stored zero to a decimal number in a copy of the firmware. Compare 1,000 simulated starts.
- Expected: worst fixed error on a c1 at gain 20 falls from 13 mA to about 3 mA. At 2 counts per reading, 256 readings leave 0.13 count.
- Would change our minds: no change in held force without a force sensor.
- Load: light. Priority: medium.

## Sources opened

| Source | What we read |
|---|---|
| TI INA296A, SBOSA04D (Dec 2024) | Pages 4 to 7 and 17 to 22; figure titles on pages 9 to 13 |
| TI INA241A, SBOSA30D (Dec 2024) | Pages 1, 5, 6, 7, 15, 16 |
| TI INA240, SBOS662C (Dec 2021) | Selected lines of the tables on pages 5 and 6 |
| TI DRV8323, SLVSDJ3D (Mar 2022) | Pages 16 and 17; searched the whole text for "noise" |
| TI DRV8353, SLVSDY6A (Jun 2019) | Pages 14 and 15 |
| TI AMC1306M05, SBAS734D (Aug 2026) | Pages 7 and 8 |
| TI AMC0106M05, SBASAS7A (Jun 2025) | Page 1; selected table lines on pages 5, 7 and 8 |
| TI SBAA666 (Feb 2025) | Pages 9 to 12; selected lines of pages 1 to 8 |
| TI TIDUCE8A (Apr 2017) | Pages 28, 30, 31, 34, 35; selected lines of the rest |
| TI TMCS1133, SBOSAG0E (May 2026) | Selected lines of the tables on pages 7 to 9 |
| TI REF34, SBAS804G (Apr 2026) | Pages 6 and 7 |
| ST STM32G474, DS12288 Rev 6 | Tables 67, 68, 71, 72 (pages 141, 143, 144, 149, 150); part of table 66 |
| ST ES0430 Rev 10 (Nov 2026) | Sections 2.7.7, 2.7.8, 2.7.11 (pages 16 and 17) |
| Bourns CSS4J-4026, rev. 01/26 | Page 1; labels of the temperature curves |
| Yageo RT0603BRD0710KL, supplier page | Tolerance and temperature coefficient |
| ROHM 68AN100E Rev.001 | Lines with percentages, pages 2 to 5 |
| mjbots blog: 2023-07-24, 2020-08-24, 2026-01-29 | Read through an automated summary, not word for word |
| moteus source, commit dfd74db | `bldc_servo.cc`, `bldc_servo_structs.h`, `drv8323.h`, x1 and c1 schematics (part names) |
| Project pages and code | READOUT, APERTURE, CLOSED, CALIBRATION, MATCHED, DYNAMOMETER; `relative.py`, `instrument.py`; parts of REFERENCE, TRIM, QUIETFW, QUIETHW, FALSESTOP, SHOWDOWN |

**Could not open:**

- TI forum threads on the INA241A hold, the INA296A rejection and DRV8323 noise. The site timed out, then refused access. Only search excerpts were seen.
- Analog Devices, "Optimize High-Current Sensing Accuracy". Refused by a rate limit. Its results are not used here.
- Analog Devices AD8410A data sheet. The server reset the connection. We make no claim about that part.
- mjbots' first post on this converter, August 2022. The address we tried returned "not found".
- Further web searches. The shared search allowance ran out.
