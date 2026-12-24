# Quiet open drive boards: which current-sensing circuits to copy

*The checks and experiment cards on this page are ideas, not approved bench procedures. Do none with motor power until its procedure is approved.*

Written 2026-12-23 by reading only. Nothing was built, simulated or measured by us. Every mA figure marked "estimate" is hand arithmetic, shown below.

## Answer

**The quiet open designs are the ones with large sense resistors. Resistor size matters more than converter bits, up to the point where the amplifier dominates.**

1. **Fingers, up to about 1.4 A peak: copy the sensing circuit of `brenocq/bldc-motor`.** It has 50 mΩ resistors in the motor leads and an INA240A1 amplifier on each phase. Estimate: 0.8 mA per reading, 0.14 mA of it slow. MIT licence. We found no proof that it works.
2. **Fingers, up to about 2.5 A: copy `maruta/Compact-SimpleFOC-Board`.** It has 10 mΩ and an INA240A2. Estimate: 3.6 mA per reading, 0.6 mA slow. MIT licence. Replace its weak converter.
3. **Wrists: copy the sensing circuit of uOmodri v3.3**, from the Open Motor Driver Initiative. It has 5 mΩ, a 16-bit converter and a shared precision reference. Estimate: 8.7 mA per reading, 1.1 to 3.8 mA slow. BSD-3 licence.

*Slow* means below 300 Hz. Our simulations say this is the part a fingertip feels, with a limit near 5 to 7 mA ([comparison](../blind/c1-noise-COMPARE.md)). A moteus c1 at gain 40 is estimated at 2 to 11 mA slow ([noise page](../sensing/noise.md)).

**Three warnings.**

- **These are floors, not predictions.** They count chip noise only. The one open project we found with a published bench value shows 9.6 converter steps of noise (finding 1). Chip noise alone is usually near one step.
- **Copy the circuit, not the whole board.** None of the three has our stop functions or a published noise test.
- **A larger resistor needs a new short-circuit check.** Our simulation found 2 mΩ was the largest bare value that was safe on a c1 ([SHORT](../../topics/SHORT.md)). uOmodri uses 5 mΩ with a related driver chip and no visible clamp at the amplifier pins.

## Terms

- **Sense resistor (shunt):** a small resistor that turns current into a voltage.
- **Low-side:** the resistor sits between the lower transistor and ground. It shows motor current only while that transistor is on.
- **Inline:** the resistor sits in the motor lead. It shows motor current all the time, but its voltage jumps with every switching edge.
- **Code:** one step of the converter.
- **RMS:** the typical size of a wobble.
- **Folding:** noise above half the sampling rate reappears at low frequency when you take single samples. It cannot be filtered out later.

## Ranking

All noise values are estimates, per phase, RMS. "Slow" assumes one reading per cycle at 20 kHz, or 40 kHz where marked \*.

| Rank | Design | Resistor, place | Amplifier | Converter | One code | One reading | Slow | Zero drift per °C | Licence |
|---|---|---|---|---|---:|---:|---:|---:|---|
| 1, finger | brenocq power board v1.0 | 50 mΩ inline, 3 phases | INA240A1, gain 20 | 12-bit, STM32F446 | 0.81 mA | 0.8 mA | 0.14 mA | 0.005 mA max | MIT |
| 2, finger | Compact SimpleFOC Board | 10 mΩ inline, 3 phases | INA240A2, gain 50 | RP2040, 8.7 useful bits | 1.5 mA | 3.6 mA | 0.6 mA | 0.025 mA max | MIT |
| 3, wrist | uOmodri v3.3 | 5 mΩ low-side, 3 phases | inside DRV8353S, gain 10 | 16-bit, single-ended | 0.92 mA | 8.7 mA | 1.1–3.8 mA\* | 2 mA typical | BSD-3 |
| 4, wrist | SimpleFOC Shield v4.1 | 5 mΩ inline, 2 phases | INA240A2, gain 50 | on the host board | 3.2 mA at 12 bits, 3.3 V | 6.7 mA | 1.2 mA | 0.05 mA max | MIT |
| 5, finger | moco OI401 | none: measured in the transistor | inside DRV8316C | 12-bit, STM32G431 | 0.67 mA at top gain | unknown, above 0.4 mA | unknown | 0.16 mA max | CERN-OHL-P-2.0 |
| 6, wrist | moco SC1 | 20 mΩ low-side, 3 phases | inside the STM32G4, gain 6.7 | 12-bit | 6.0 mA | above 3.9 mA | above 1.1 mA | not checked | CERN-OHL-P-2.0 |
| Reference | moteus c1, gain 40 | 2 mΩ low-side, 3 phases | inside DRV8323S | 12-bit, STM32G4 | 10 mA | 14–48 mA | 2–11 mA | 5 mA typical | Apache-2.0 |
| Avoid for this | MIT Mini Cheetah driver | 1 mΩ | gain 40 | 12-bit | 20 mA | about 45 mA | 5.5 mA or more\* | not checked | MIT |
| Avoid for this | phobia REV5 | 0.5 mΩ, 2 sensors | AD8418 | not checked | 81 mA if 12-bit | not worked out | – | – | GPL-3.0 |

- **Ranks 3 and 4 are close.** The shield has far less drift. uOmodri has three phases, a wider range and a finer code. The shield is an Arduino add-on, so its converter and wiring depend on the host.
- **The last two are not bad boards.** They were designed for tens of amperes.
- **Ranks 1, 2 and 4 use an amplifier with published noise.** Ranks 3, 5 and the c1 use amplifiers with no published noise. Their figures are weaker.

**Current limits that go with the noise.**

| Design | Range of the current reading, by hand | Other limit |
|---|---:|---|
| brenocq | ±1.65 V ÷ (20 × 0.05 Ω) = ±1.65 A, less near the ends | Its TMC6300 is sold as a 2 A part, so peaks above 1.65 A would be unseen |
| Compact SimpleFOC | ±1.5 V ÷ (50 × 0.01 Ω) = ±3.0 A | Author's rating: 2 A, 2 to 5.5 V |
| uOmodri v3.3 | ±1.5 V ÷ (10 × 0.005 Ω) = ±30 A | Current rating of v3.3 not found |
| SimpleFOC Shield v4.1 | ±6.6 A at 3.3 V | Schematic note |
| DRV8316C, top gain | (1.65 − 0.25) ÷ 1.2 = ±1.17 A | ±2.3 A at the next gain down |

## The arithmetic

**Step 1, converter.** Noise in volts = full scale ÷ 2√2 ÷ 10^(SNR ÷ 20). SNR is the ratio of signal to noise in decibels.

| Converter | Sum | Noise |
|---|---|---:|
| STM32G4, 12-bit single-ended, 66.9 dB, 3.3 V | 1.167 V ÷ 2,213 | 0.53 mV |
| RP2040, 61.5 dB, 3.0 V | 1.061 V ÷ 1,189 | 0.89 mV |
| F28388D, 16-bit single-ended, 83.5 dB, 3.0 V | 1.061 V ÷ 14,962 | 0.071 mV |

The STM32G4 value stands in for the STM32F446 and for the shield's host. We did not read the F446 sheet.

**Step 2, amplifier.** The INA240 has 40 nV/√Hz and 400 kHz bandwidth. A simple roll-off passes noise as if it were 1.57 times wider. So 40 nV × √628,000 = **31.7 µV** at the resistor. For uOmodri we borrow 40 nV/√Hz, because TI publishes nothing for that chip. Its output filter is 120 Ω and 1.8 nF, so 737 kHz. That gives 40 nV × √1,157,000 = **43 µV**.

**Step 3, divide.** Converter volts ÷ (gain × resistor), and amplifier volts ÷ resistor. Then add as squares.

| Design | Converter part | Amplifier part | Together |
|---|---:|---:|---:|
| brenocq | 0.53 mV ÷ 1.0 = 0.53 mA | 31.7 µV ÷ 50 mΩ = 0.63 mA | 0.83 mA |
| Compact SimpleFOC | 0.89 ÷ 0.5 = 1.8 mA | 31.7 ÷ 10 = 3.2 mA | 3.6 mA |
| uOmodri v3.3 | 0.071 ÷ 0.05 = 1.4 mA | 43 ÷ 5 = 8.6 mA | 8.7 mA |
| SimpleFOC Shield | 0.53 ÷ 0.25 = 2.1 mA | 31.7 ÷ 5 = 6.3 mA | 6.7 mA |
| moco SC1 | 0.53 ÷ 0.135 = 3.9 mA | not known | above 3.9 mA |
| Mini Cheetah | 0.53 ÷ 0.04 = 13 mA | 43 ÷ 1 = 43 mA, assumed the same bandwidth | 45 mA |

**Step 4, slow share.** Even noise spreads from zero to half the reading rate. At 20 kHz the share below 300 Hz is √(300 ÷ 10,000) = 0.173. At 40 kHz it is √(300 ÷ 20,000) = 0.122.

- brenocq 0.83 × 0.173 = 0.14 mA. Compact 3.6 × 0.173 = 0.63 mA. Shield 6.7 × 0.173 = 1.2 mA.
- uOmodri 8.7 × 0.122 = 1.07 mA. Add *flicker*, which is noise that grows as frequency falls. Our earlier bracket is 0.95 to 18.4 µV, or 0.19 to 3.7 mA on 5 mΩ. Total √(1.07² + 0.19²) = 1.1 to √(1.07² + 3.7²) = 3.8 mA.
- moco SC1 converter 3.9 × 0.173 = 0.67 mA. Flicker 18.4 µV ÷ 20 mΩ = 0.92 mA. Together at least 1.1 mA.

**What is missing:** switching pickup, ground bounce, reference noise, warming and solder faults. These often dominate on real boards.

**On the torque axis** all values shrink by √(2/3) = 0.82 if the phases are independent.

### What the sums teach

**More bits did not make uOmodri quiet.** Its converter adds 1.4 mA and its amplifier 8.6 mA. With 12 bits, the converter part would be 0.48 mV ÷ 0.05 = 9.6 mA and the total 12.9 mA. So 16 bits bought a factor of 1.5.

**Raising its gain to 40 would gain almost nothing.** The converter part falls to 0.35 mA. The total stays at 8.6 mA. On a c1 the converter is a larger share, so gain does help there.

**Folding is the hidden cost.** The amplifier's own noise below 300 Hz is only 40 nV × √300 = 0.69 µV, or 0.14 mA on 5 mΩ. One sample per cycle turns that into 1.07 mA, nearly eight times more. Averaging several spaced samples per cycle recovers part of it. Inline sensing allows that at any motor voltage. Low-side sensing allows it only while the lower transistors are on.

## Findings

### 1. A real bench showed 9.6 codes of noise, not one

- **Claim and value:** 38.5 mA RMS with the bridge off, equal to 9.6 converter counts. 86% of it was above 2 kHz. Forty later runs gave 36 to 41 mA.
- **Source:** `embedded-pro/e-foc`, [pull request 451](https://github.com/embedded-pro/e-foc/pull/451), description, merged 2026-10-29.
- **Hand check:** 38.5 ÷ 9.6 = 4.0 mA per count. If 86% means power, 14% is left below 2 kHz. Even noise at 20 kHz would leave 2 ÷ 10 = 20%. So the noise is roughly even. The part below 300 Hz would be 38.5 × √(0.14 × 300 ÷ 2,000) = 5.6 mA.
- **Second lesson:** that noise times the controller gain made 0.40 V RMS of command and an audible hiss. The author now limits loop speed from measured noise. The hiss was gone at 0.08 V.
- **Type:** measured, by the project's author. **Confidence:** medium. The resistor, amplifier and board revision are not stated. We inferred the 20 kHz rate.
- **Licence:** non-commercial. Do not copy its code.
- **Affects:** [SHOWDOWN](../../topics/SHOWDOWN.md), [sensing/noise](../sensing/noise.md) ("no measured spectrum found").

### 2. uOmodri v3.3 is the best-finished open wrist circuit

- **Value:** 5 mΩ four-terminal resistors, DRV8353S at gain 10, 120 Ω and 1.8 nF at each output, 1.8 nF across each resistor. One LT6654 3.0 V reference feeds both the driver's amplifier and the converter net. Analog ground is separate.
- **Source:** [schematic v3.3](https://github.com/open-dynamic-robot-initiative/open-motor-driver-initiative/blob/master/hardware/udriver3/uOmodri_Schematics_v3_3.pdf), page 12, and `OMODRI_Alim_REF.kicad_sch`. Firmware [uomodri_3_hal_defines.h](https://github.com/open-dynamic-robot-initiative/open-motor-driver-initiative/blob/master/firmware/uomodri_c28/inc/config/uomodri_3/uomodri_3_hal_defines.h): 16-bit, single-ended, gain 10, 0.005 Ω, 40 kHz.
- **Hand check:** 3.0 V ÷ 65,536 ÷ 10 ÷ 0.005 Ω = 0.92 mA per code.
- **Why the shared reference matters:** the amplifier's zero sits at half the reference. If the reference moves, zero and scale move together, and most of the error cancels.
- **Type:** schematic and code reading. **Confidence:** high for the parts, low for our noise estimate. The amplifier noise is borrowed. We did not trace the sampling trigger.
- **Affects:** [WHERE-CUSTOM](../../WHERE-CUSTOM.md), [QUIETHW](../../topics/QUIETHW.md).

### 3. Two small MIT boards already use finger-sized sensing

- **brenocq:** three INA240A1PWR, three KRL1220 50 mΩ resistors in the motor leads, TMC6300 power chip. [Power board schematic v1.0](https://github.com/brenocq/bldc-motor/blob/HEAD/electronics/BLDCM-Power/BLDCM-Power.pdf), dated 2025-07-19.
- **Compact SimpleFOC:** three INA240A2PWR, three 10 mΩ resistors, TMC6300, and an LM4040 3 V reference for the converter supply. [Schematic](https://github.com/maruta/Compact-SimpleFOC-Board/blob/HEAD/schematic.pdf) and [parts list](https://github.com/maruta/Compact-SimpleFOC-Board/blob/HEAD/production/bom.csv).
- **Neither has a filter between amplifier and converter.** The Compact board's example firmware filters the current with a 5 ms time constant instead. That is about 32 Hz, too slow for a fast current loop.
- **Heat check at 50 mΩ:** (1.4 A)² × 0.05 = 0.10 W per resistor.
- **Type:** schematic reading. **Confidence:** high for values. Low that brenocq works: its page says "in active development" and reports no current measurement.
- **Affects:** [fingers](../sensing/fingers.md).

### 4. The small-hand chips drift far less than a c1

- **Value:** DRV8316C ±160 µA/°C and DRV8311 ±150 µA/°C, both limits. INA240 at most 0.25 µV/°C, so 5 µA/°C on 50 mΩ. The c1's amplifier is 10 µV/°C typical, so 5,000 µA/°C on 2 mΩ.
- **Fixed zero error is still large:** up to ±50 mA for both DRV chips. It must be measured at each start.
- **Source:** [DRV8316C](https://www.ti.com/lit/ds/symlink/drv8316c.pdf) SLVSH07 page 13. [DRV8311](https://www.ti.com/lit/ds/symlink/drv8311.pdf) SLVSFN2B page 12. [INA240](https://www.ti.com/lit/ds/symlink/ina240.pdf) page 5.
- **Type:** maker's specification. **Confidence:** high. The DRV rows are named "drift offset" with units of µA/°C.
- **Affects:** QUIETHW, [BRUSHED](../../topics/BRUSHED.md).

### 5. Chips that sense in the transistor mix the phases

- **Value:** in the DRV8311, 1.9% of phase C's reading appears in phase B. TI prints correction equations and says uncorrected use can add distortion and noise in field-oriented control.
- **Source:** DRV8311 datasheet, section 8.3.10.2, pages 39 and 40.
- **Neither datasheet gives an amplifier noise figure.** We searched both texts for "noise".
- **A TI forum extract mentions 4 to 5 mV of noise on a DRV8316.** At 1.2 V/A that would be 3 to 4 mA. The page refused access, so this is unverified.
- **Type:** maker's specification. **Confidence:** high for the equations. Whether the DRV8316C needs the same fix was not checked.
- **Affects:** any finger built on these chips.

### 6. moco OI401 puts all three phases on one converter

- **Value:** phases A, B and C go to channels 13, 3 and 4 of converter 2. One converter reads one channel at a time. The three readings are therefore not from the same instant.
- **Source:** [board readme](https://github.com/ziteh/moco/blob/HEAD/hardware/moco-oi401/readme.md).
- **Why it matters:** current ripple between readings looks like noise on the torque axis. The size depends on the motor's inductance.
- **Type:** document reading. **Confidence:** medium. We did not check for other converter pins.
- **Fix when copying:** spread phases over both converters.

### 7. TI recommends inline sensing for low noise, but sells the parts

- **Claim:** inline sensing allows several samples per cycle and lower noise, most of all at small duty cycles.
- **Value:** 9 to 11 useful bits for an INA241 chain, above 12 for the AMC0106 digital converter at the resistor.
- **Source:** TI [SDAA488](https://www.ti.com/lit/pdf/SDAA488), August 2026, section 1 (page 2) and the summary table (page 9).
- **By hand for the AMC0106M05:** ±50 mV range and 84 dB typical (datasheet page 7). Noise is 35.4 mV ÷ 15,850 = 2.2 µV, or **0.45 mA on 5 mΩ**, over ±10 A. That is about 19 times below uOmodri's single reading. That sheet value uses heavy filtering (256 samples per result), so the comparison flatters it.
- **Cost:** a floating supply per phase, a processor with matching digital filters, and 2.4 to 9.6 µs of delay (same table).
- **Open boards using it:** none found. We ran one web search for its family and similar converters with "FOC" and "KiCad". That is weak evidence of absence.
- **Type:** vendor claim, then estimate. **Confidence:** medium.
- **Affects:** [Revision E pages](../../../rev-e/VERIFICATION.md), as an option only.

### 8. Inline is not free: the amplifier must recover after each edge

- **Value:** the INA240A1 takes 9.6 µs to settle to 0.5%. At 40 kHz a cycle is 25 µs.
- **Source:** INA240 datasheet, page 5. SDAA488 page 5 gives 2 to 3 µs of blanking as usual for analog inline parts.
- **Take away:** sample far from the edges. Do not assume that ten samples in a cycle are ten independent readings.
- **Type:** maker's specification. **Confidence:** high for the number. The settling test is not a switching-edge test.

### 9. Layout advice agrees, but nobody gives milliamps

- **Advice:** connect the amplifier with two dedicated traces from the resistor's pads (a *Kelvin* connection). Run them side by side, away from switching traces. Use a net tie so the layout tool cannot merge them with ground. Put filters at the amplifier.
- **Sources:** TI [SLVA959B](https://www.ti.com/lit/pdf/SLVA959), sections 7.5 to 7.8, pages 32 to 34. INA240 datasheet, section 9.3.2, page 23.
- **Who does it:** the c1 and x1 schematics and moco SC1 contain net ties. uOmodri draws four-terminal resistors. We did not inspect copper on any board.
- **Conflict:** TI advises against input filters on the INA240 (page 18). For driver chips it shows them (SLVA959B page 34). Follow the sheet of the chip in use.
- **Type:** maker's guidance. **Confidence:** high that it is standard advice. Its effect on noise is unmeasured here.

### 10. The RP2040 is a poor converter for this job

- **Value:** 8.7 useful bits measured by its maker. Linearity errors peak at codes 512, 1,536, 2,560 and 3,584.
- **Source:** [RP2040 datasheet](https://datasheets.raspberrypi.com/rp2040/rp2040-datasheet.pdf), section 4.9.3 (PDF page 538) and the converter erratum (PDF page 606).
- **Helpful detail:** zero current sits near code 2,048, away from those peaks.
- **Type:** maker's measurement. **Confidence:** high.

### 11. Two designs that look attractive but are unfinished

- **osrf/slow_bldc** (Apache-2.0) has 50 mΩ inline and INA240s ([schematic](https://github.com/osrf/slow_bldc/blob/HEAD/hw/circle.sch)). Its current-reading function is only a "TODO" that returns zero (`fw/common/current.c`). The amplifier gain is not stated.
- **A DRV8311 three-axis gimbal board** (`gridinwork`, CERN-OHL-P-2.0) says nothing has been made or tested.
- **SparkFun's IoT driver** uses INA240s at gain 20 with a TMC6300. We could not confirm its inline resistor or licence, so it is not ranked.
- **Type:** code and document reading. **Confidence:** high.

## What to build if a finger board is ever drawn

This is a proposal for the coordinator, not a decision.

- 50 mΩ inline for motors below 1.4 A peak. 20 mΩ for up to 3.5 A. The INA240A1 range at 3.3 V is 82 mV ÷ resistor.
- INA240 on all three phases. All three on converters that sample together.
- One reference for amplifier midpoint and converter, as uOmodri does.
- Amplifier and converter on a processor we already know, not the RP2040.
- Expected at 20 mΩ: √((0.53 ÷ 0.4)² + (31.7 ÷ 20)²) = √(1.3² + 1.6²) = **2.1 mA per reading, 0.36 mA slow** at 20 kHz. Even if real noise is ten times higher, slow noise is 3.6 mA. That still passes 5 mA.

**Licences.** MIT, BSD-3, Apache-2.0 and CERN-OHL-P-2.0 are permissive: keep the notices. GPL-3.0 needs derived work to stay GPL. The non-commercial licence of e-foc does not fit an open project. This is a summary, not legal advice.

## Rules worth adding to the guide

**Q1. Choose the sense resistor first: use the largest that keeps peak current inside the amplifier's range and its heat below about 0.1 to 0.3 W.**
- **Why:** noise in mA is noise in volts divided by resistance. From 5 to 50 mΩ gives ten times less.
- **Fails when:** a shorted lead drives the amplifier pins past their limits, or heat warms the sensor.
- **Strength:** strong for the principle (SLVA959B section 7.4, page 32, and our arithmetic). The watt range is our judgement.
- **Check:** compute I²R and I × R × gain at peak current. Ten minutes.

**Q2. Before paying for more bits, compare converter noise with amplifier noise in mA. If the amplifier is over twice as large, bits and gain will not help.**
- **Why:** they add as squares. At two to one, a perfect converter improves the total by only 11%.
- **Fails when:** many readings are averaged and code steps become the limit.
- **Strength:** strong. It is arithmetic. Example: uOmodri above.
- **Check:** steps 1 to 3 on this page. Fifteen minutes.

**Q3. Measure noise with the bridge off, then switching at zero current. Expect up to ten codes until shown otherwise.**
- **Why:** the first number is chips and wiring. The difference is switching pickup.
- **Fails when:** slow drift is the problem. That needs a 30-minute record.
- **Strength:** medium. One published bench value of 9.6 codes (finding 1).
- **Check:** log 10,000 readings and take the RMS. Under an hour with no motor.

**Q4. Set current-loop speed from measured noise: keep gain × noise below about 0.1 V RMS.**
- **Why:** the controller turns current noise into voltage and sound.
- **Fails when:** the motor or supply differs greatly. The threshold comes from one 1.09 mH motor.
- **Strength:** medium for the method, folklore for the number ([e-foc 451](https://github.com/embedded-pro/e-foc/pull/451)).
- **Check:** inductance × loop speed × noise. There: 1.094 mH × 1,875 rad/s × 38.5 mA = 0.079 V.

**Q5. Sample low-side resistors in the middle of the time when all lower transistors are on. Sample all phases at once.**
- **Why:** that is farthest from the edges, and ripple is near its average there.
- **Fails when:** duty is near 100% and the window closes.
- **Strength:** strong. moteus triggers all converters at that point (`vendor/moteus/fw/bldc_servo.cc`, `ConfigurePwmTimer`). [SimpleFOC](https://docs.simplefoc.com/low_side_current_sense) calls the timing "very very important".
- **Check:** move the sample point by 1 µs each way. The mean should not move.

**Q6. Use inline sensing for fingers, low-side for high-current joints.**
- **Why:** fingers work near zero voltage and need averaging. Large joints need low loss and tough inputs.
- **Fails when:** the amplifier has poor rejection of switching edges.
- **Strength:** medium. TI argues it (SDAA488 page 2), and three small open boards do it. No side-by-side measurement was found.
- **Check:** at zero current, compare noise with the bridge off and on.

**Q7. Feed the amplifier's midpoint and the converter from the same reference.**
- **Why:** reference movement then mostly cancels.
- **Fails when:** the two are far apart and ground differs between them.
- **Strength:** medium. uOmodri v3.3 and moco OI401 do it. We found no measured benefit.
- **Check:** trace two nets on the schematic. Five minutes.

**Q8. Route two dedicated traces from the resistor pads to the amplifier, as a pair, with net ties.**
- **Why:** shared copper adds resistance and picks up switching current. At 1 mΩ, a stray 0.1 mΩ is a 10% error.
- **Fails when:** the resistor footprint itself has no separate sense pads.
- **Strength:** strong. TI's driver guide and amplifier sheet agree, and three open schematics (c1, x1, moco SC1) draw it.
- **Check:** highlight both nets in the layout. Ten minutes.

## Experiment cards

### Card 1. How far is a real board from this arithmetic?

- **Question:** what is the ratio of measured to calculated noise on an open board?
- **Why it matters:** the ranking uses chip noise only.
- **Method:** with no motor, record each phase for 60 s with the bridge off, then switching at zero volts. Use a c1 first, then any INA240 board on the bench.
- **Expected by hand:** c1 at gain 40 from chips only, 14 to 21 mA per reading. SimpleFOC Shield 6.7 mA, about 2 codes.
- **Would change our minds:** a ratio above ten on the INA240 board. Layout would then matter more than parts.
- **Load:** hardware. **Priority:** high for the c1, medium for the other.

### Card 2. Does a 5 mΩ low-side board survive a shorted motor lead?

- **Question:** do uOmodri's amplifier pins stay inside their limits?
- **Why it matters:** it is our first choice for wrists.
- **Method:** repeat the [SHORT](../../topics/SHORT.md) simulation with 5 mΩ, 1.8 nF across the resistor and the DRV8353S limits. No hardware.
- **Expected by hand:** pin voltage scales with resistance. At 100 A, 5 mΩ gives 0.5 V before inductance, against 0.2 V on a c1.
- **Would change our minds:** any pin limit exceeded. The circuit would then need clamps or inline amplifiers.
- **Load:** heavy. **Priority:** high before any wrist board.

### Card 3. How much does averaging within a cycle recover?

- **Question:** do four spaced inline samples halve slow noise?
- **Why it matters:** it is free in firmware.
- **Method:** simulate 40 nV/√Hz through a 400 kHz roll-off, one against four samples per 50 µs, avoiding 10 µs after each edge.
- **Expected by hand:** samples 5 µs apart are nearly independent, because the filter's time constant is 0.4 µs. So noise should fall by √4 = 2.
- **Would change our minds:** less than 1.4 times better.
- **Load:** light. **Priority:** medium.

## What remains unknown

- Any measured noise for the six ranked designs. Eight web searches and the project pages gave none. We did not search issue trackers or chat groups.
- Amplifier noise of the DRV8353, DRV8316C and DRV8311.
- Copper layout quality of every board here.
- Whether brenocq's board has run closed-loop current control.
- The older ODRI micro driver v2 lists 7 mΩ resistors ([readme](https://github.com/open-dynamic-robot-initiative/open_robot_actuator_hardware/blob/master/electronics/micro_driver_electronics/README.md)). We could not read its amplifier gain, so it is not ranked.

## Sources read

| Source | Read |
|---|---|
| Open Motor Driver Initiative repository | Schematic pages 12 to 16, reference sheet, two firmware files |
| brenocq/bldc-motor, maruta/Compact-SimpleFOC-Board, SimpleFOC Shield v4.1 | Schematics as images, parts data, readmes |
| ziteh/moco | OI401 readme and driver sheet, SC1 power sheet (parts and notes, not wiring) |
| osrf/slow_bldc, rbldc/phobia, bgkatz/motorcontrol | Schematic parts or code constants. Mini Cheetah resistor worked out from `I_SCALE` = 0.0201416 A per count at gain 40: 1.0 mΩ |
| embedded-pro/e-foc | Pull request 451, readme |
| moteus source in `independent/commercial/vendor/` | c1 and x1 schematics, sampling code |
| Datasheets | TMS320F28388D SPRSP14E page 157, STM32G474 DS12288 Rev 6 page 143, INA240, DRV8353, DRV8316C, DRV8311, AMC0106M05, RP2040 |
| TI notes | SLVA959B, SDAA488, SBOA160 |

GitHub pages were read through a page-reading tool that summarises long files. The three schematics marked "as images" and uOmodri page 12 were viewed directly.
