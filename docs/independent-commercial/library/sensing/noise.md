# Slow current noise of a moteus c1: 6 to 8 mA is plausible, and nobody has published the real figure

Written 2026-12-23 by reading only. No code was run and nothing was measured by us. "Estimate" means hand arithmetic, shown below.

## Answer

**Yes, 6 to 8 mA per phase of slow noise is plausible for a c1. It sits inside our estimate, not at its edge.**

| c1 setting | Slow noise, 0.1 to 300 Hz, per phase, RMS (estimate) | Middle case |
|---|---:|---:|
| Amplifier gain 20, as sold | 3 to 16 mA | 6 to 11 mA |
| Amplifier gain 40 | 2 to 11 mA | 4 to 10 mA |

- **Setting gain 40 probably helps, but does not guarantee a pass.** With an ordinary amplifier the middle case is about 4 mA. With a poor one it is about 10 mA.
- **One missing number causes most of that spread:** how much the c1's amplifier wanders at low frequency. Its datasheet does not say. A Texas Instruments (TI) forum reply reportedly says they do not measure it (finding 3).
- **Slow warming is a separate and larger error.** At the datasheet's typical drift, 6 to 8 mA is what 1.2 to 1.6 °C does to one phase (finding 5).
- **No measured c1 noise was found**, in amps or in codes. Neither our earlier studies nor this search found one.
- **The board can report a first number itself.** The maker's calibration tool measures current noise on every run and prints it (finding 8).

*RMS* is the typical size of a wobble. *Slow* means below 300 changes a second, as in [First joint](../../topics/FIRSTJOINT.md). A *code* is one step of the converter: 20.1 mA on a c1 at gain 20, 10.1 mA at gain 40.

## What it would change in our design

1. **Keep the advice to measure a c1 before drawing any finger board.** The estimate straddles the pass line, so paper cannot settle it.
2. **Read the free number first.** Run the maker's calibration and write down `noise=`. Card 1 says what to expect. It is a rough total, not the slow part.
3. **Study tracking the zero in firmware before larger resistors.** ODrive's open firmware re-measures the zero all the time, while the motor runs. moteus measures it once per start. Tracking would remove slow drift with no new board (findings 6 and 7, card 3). It does not remove even noise.
4. **Stop using 0.36 A as a measured per-phase noise for the x1.** The maker measured the sum of three phases and divided by √3. A motor does not feel that sum (finding 4).
5. **If a finger board is ever drawn, choose an amplifier with a published low-frequency noise and drift.** The INA240 publishes both. The c1's driver chip publishes only a typical drift.

## The arithmetic

**Volts at the resistor.** The c1 has 2 mΩ, so 6 to 8 mA is only 12 to 16 µV. One code at gain 20 is 3.3 V ÷ 4096 ÷ 20 = 40.3 µV, or 20.1 mA. So the question is about 0.3 to 0.4 of a code at gain 20, or 0.6 to 0.8 at gain 40.

**Part 1: the slow share of even noise.** *Even noise* has equal strength at every frequency. A c1 reads each phase 30,000 times a second, so its noise spreads from 0 to 15,000 Hz. The share below 300 Hz is √(300 ÷ 15,000) = 0.141.

| Noise per reading ([QUIETFW](../../topics/QUIETFW.md) estimate) | Gain 20 | Slow share | Gain 40 | Slow share |
|---|---:|---:|---:|---:|
| Low, parts only | 22 mA | 3.1 mA | 14 mA | 2.0 mA |
| Middle | 45 mA | 6.4 mA | 26 mA | 3.7 mA |
| High | 92 mA | 13.0 mA | 48 mA | 6.8 mA |

**Part 2: flicker.** *Flicker noise* grows as frequency falls. Its size in a band is K × √ln(top ÷ bottom), where K is the noise density at 1 Hz. From 0.1 to 300 Hz the root is √8.0 = 2.83.

| Amplifier used as a stand-in | K | 0.1 to 300 Hz | On 2 mΩ |
|---|---:|---:|---:|
| INA240, which corrects itself internally | no rise seen down to 1 Hz | 40 nV × √300 = 0.7 µV | 0.35 mA |
| TLV9062, an ordinary 10 MHz part | 4.77 µV ÷ 6.6 ÷ √ln(100) = 0.34 µV | 0.95 µV | 0.5 mA |
| The amplifier inside the STM32G474 | about 6.5 µV, read from a plot | 18.4 µV | 9.2 mA |

The c1's amplifier is inside its DRV8323 driver chip. Nobody says which of the last two it resembles.

**Together**, as √(part 1² + part 2²), with 0.5 and 9.2 mA of flicker:

| | Low | Middle | High |
|---|---:|---:|---:|
| Gain 20 | 3.1 to 9.7 mA | 6.4 to 11.2 mA | 13.0 to 15.9 mA |
| Gain 40 | 2.1 to 9.4 mA | 3.7 to 9.9 mA | 6.8 to 11.4 mA |

[First joint](../../topics/FIRSTJOINT.md) calls a board fine below 5.4 mA and asks for a change above 8.0 mA. **At gain 40 with ordinary flicker, low and middle pass and high is unclear. With heavy flicker all three fail.**

**On the torque axis** these figures shrink by √(2/3) = 0.82 if the phases are independent. Anything all three phases share cancels there.

**What this leaves out:** pickup from switching, steady tones, bad solder and warming.

## Findings

### 1. ODrive's creator put its older board's noise at 0.25 A per reading

- **Value:** about 0.25 A RMS at 8,000 readings a second and default gain, summarised as 3 mA/√Hz. The post names no board version.
- **Source:** ODrive forum, ["Information on the current control loop structure"](https://discourse.odriverobotics.com/t/information-on-the-current-control-loop-structure/6778), post 11, April 2021.
- **Hand check:** 0.25 A ÷ √4,000 Hz = 4.0 mA/√Hz. Dividing by √8,000 gives 2.8, so he probably used the full rate. The slow share is then 3 to 4 × √300 = 52 to 69 mA.
- **For a c1:** open ODrive v3.4 and later boards use 0.5 mΩ (`ODrive/Firmware/Board/v3/Inc/board.h:25-29`). If this was one of them, the noise is 26 to 34 µV at the resistor. The same volts on 2 mΩ are **13 to 17 mA**. That is a different chip and layout, so it is a warning, not a prediction.
- **Type:** vendor claim, no data shown. **Confidence:** medium for ODrive, low for a c1.
- **Affects:** [EVIDENCE-DRIVES](../../EVIDENCE-DRIVES.md) line 65.

### 2. Other ODrive figures agree only roughly

| Drive | Value | Source | Type |
|---|---|---|---|
| Shunts "that ship with ODrive" | 50 to 100 mA RMS | [topic 1227](https://discourse.odriverobotics.com/t/low-current-mode/1227), 2018, the creator, quoting an earlier post | Vendor claim |
| ODrive, version not given | `Iq_measured` moves 100 to 300 mA around a zero request | [topic 5242](https://discourse.odriverobotics.com/t/improving-the-precision-of-current-control-output-for-torque-control/5242), August 2020 | User report |
| ODrive v3.6 | One axis much noisier than the other. No figure | [topic 7149](https://discourse.odriverobotics.com/t/higher-current-shunt-noise-on-axis-0/7149), May 2021 | User report. A reply blames the board design |
| ODrive S1 | About 100 mA at three sigma, so 33 mA RMS | [topic 13354](https://discourse.odriverobotics.com/t/torque-control-performance-tuning/13354) | Forum reply, apparently staff |
| ODrive Micro | 10 to 100 times quieter than S1 or Pro. No figure in amps | Same topic | Same |

- **Take away:** 50 to 100 mA and 250 mA are both from ODrive's creator. No bandwidth goes with the first, so they need not conflict.
- **The S1 figure has no bandwidth either.** ODrive also filters the current it reports, so a plot from its app looks quieter than the loop is.
- **S1 with the M8325s motor buzzes at zero torque.** Staff blame current-sensing noise ([topic 13934](https://discourse.odriverobotics.com/t/buzzing-whenever-motor-is-enabled-odrive-s1-m8325s-motor-kit/13934), February 2026).
- **Confidence:** low to medium. No thread gives raw data. **Affects:** EVIDENCE-DRIVES lines 61 to 69.

### 3. The c1's amplifier has no published noise figure

- **Value:** the DRV8323 datasheet lists gain, offset, drift, settling and bandwidth, and no noise. Offset is up to ±4 mV. Bandwidth at gain 1 is 10 MHz, typical.
- **Source:** [DRV8323 datasheet](https://www.ti.com/lit/ds/symlink/drv8323.pdf) SLVSDJ3D, section 7.5, pages 16 and 17. The c1 fits a DRV8323S (`hw/c1/gate_driver.kicad_sch`).
- **TI's position:** a [forum reply](https://e2e.ti.com/support/motor-drivers-group/motor-drivers/f/motor-drivers-forum/948041/drv8323-built-in-current-sense-amplifier-noise-parameters) reportedly says noise is not measured when the part is characterised. The user there saw over 30 mV peak to peak at idle. **We read only a search extract. The page refused automated access.**
- **Hand check:** 30 mV ÷ 6.6 is about 4.5 mV RMS, or 5.6 codes. A scope sees more bandwidth than the converter, and may add its own noise.
- **Type:** maker's specification for the datasheet, user report for the 30 mV. **Confidence:** high that the datasheet is silent, low for the 30 mV.
- **Affects:** [QUIETFW](../../topics/QUIETFW.md) line 35.

### 4. The x1's 0.36 A is worked out from a sum, not measured per phase

- **Value:** the sum of the three phase readings wobbled by about 0.62 A RMS. The maker divided by √3 to get 0.36 A per phase. Gain 20, sample time 1.5 µs or more.
- **Source:** `vendor/moteus/fw/test/simulation_fixture.h:195-201` at `dfd74db`. The rig is named in `simulation_test.cc:1310-1317`.
- **Why it matters:** dividing by √3 is right only if the phases are independent. If the noise is fully shared, each phase has 0.62 ÷ 3 = 0.21 A and **the torque axis has none**. If independent, the torque axis has 0.36 × 0.82 = 0.29 A.
- **The sum is exactly the part a motor does not feel.** So this figure cannot tell us the x1's torque noise.
- **Type:** code reading of a maker's measurement. **Confidence:** high for what the file says.
- **Affects:** EVIDENCE-DRIVES line 30, [FINGERS](../../topics/FINGERS.md) line 69.

### 5. Warming moves the c1's zero by about 5 mA per °C

- **Value:** 10 µV/°C typical, with no maximum. On 2 mΩ that is 5 mA/°C. So 6 to 8 mA is 1.2 to 1.6 °C.
- **Source:** DRV8323 datasheet, page 17, "Drift offset". Its footnote says the row comes from design and characterisation data. It is not a guaranteed limit.
- **For comparison:** the TLV9062 drifts 0.53 µV/°C, typical ([datasheet](https://www.ti.com/lit/ds/symlink/tlv9062.pdf) SBOS839N, section 6.10). The INA240 drifts at most 0.25 µV/°C ([datasheet](https://www.ti.com/lit/ds/symlink/ina240.pdf) SBOS662C, electrical characteristics).
- **What softens it:** the three amplifiers share one chip and warm together. Any equal drift cancels on the torque axis. Nobody publishes how well they match.
- **A fingertip force sensor also corrects it.** Our simulated cable finger took over 80 mA of steady error with one ([QUIETHW](../../topics/QUIETHW.md)).
- **Type:** maker's specification, typical only. **Confidence:** medium.
- **Affects:** QUIETHW line 63, [BRUSHED](../../topics/BRUSHED.md) line 25. The 5 mA figure was already known. The comparison with the 6 to 8 mA limit is new.

### 6. moteus sets its zero once per start, with the power stage off

- **Value:** it averages 256 readings, 8.5 ms at 30 kHz. It then drops the fraction of a code.
- **Source:** `vendor/moteus/fw/bldc_servo.cc:1087-1115` (`ISR_DoCalibrating`) and `StartCalibrating`, which calls `PowerOff()`.
- **Error from dropping the fraction:** each phase is off by 0 to 1 code. The random part is 0.29 code, or 5.8 mA at gain 20. On the torque axis that is 4.7 mA, or 2.4 mA at gain 40. It stays fixed until the next start.
- **A second gap:** the zero is taken with nothing switching. Any shift caused by switching is not in it. We found no figure for that shift.
- **Type:** code reading, and estimate. **Confidence:** high for the code, medium for the size.
- **Affects:** QUIETFW line 121.

### 7. ODrive's open firmware tracks the zero while running

- **Value:** once per cycle it also reads the current when all low-side transistors are off, so the resistors carry none. It averages that with a 0.2 s time constant and subtracts it.
- **Source:** `vendor/ODrive/Firmware/MotorControl/motor.cpp:667-684`, `motor.hpp:50` (`dc_calib_tau = 0.2f`), and `Board/v3/board.cpp:484-485`. This is the open v3 firmware. S1 and Micro firmware was not read.
- **Effect:** errors slower than about 1 ÷ (2π × 0.2 s) = 0.8 Hz are removed, including warming.
- **Limit:** with heavy flicker this barely helps the 0.1 to 300 Hz band. The band above 0.8 Hz still holds 6.5 µV × √ln(375) = 15.8 µV, or 7.9 mA instead of 9.2.
- **A faster average would do more.** With 5 ms (32 Hz), flicker falls to 6.5 µV × √ln(9.4) = 9.7 µV, or 4.9 mA. The average adds 26 mA × √(50 ÷ 15,000) = 1.5 mA of its own.
- **Is it possible on a c1?** Firmware of 2026-01-16 did sample at both points of the cycle. The maker saw ["slightly more noise and scale errors"](https://blog.mjbots.com/2026/01/29/moteus-hardware-adc-triggering/) and went back to one sample. So the timing exists, with a cost he did not quantify.
- **Type:** code reading, and estimate. **Confidence:** high for ODrive's method, low for the gain on a c1.
- **Affects:** QUIETFW, "The firmware change". It is a different change from averaging.

### 8. The maker's calibration tool already measures noise on each board

- **What it does:** it takes 20 readings of current at a fixed voltage and prints their spread as `noise=…A`. The saved report holds `current_quality_factor`, which is calibration current ÷ noise.
- **Source:** `vendor/moteus/lib/python/moteus/moteus_tool.py`, `find_current` (line 2054), the print at 2118, and the ratio at 1952. The maker describes it in a [blog post](https://blog.mjbots.com/2025/07/10/automatic-selection-of-voltage-mode-control/) with no figures.
- **Expected on a c1:** the spread of one current axis is 0.82 × the noise per reading. At gain 20 that is **0.018 A (low), 0.037 A (middle) or 0.075 A (high)**. At gain 40 it is 0.011, 0.021 or 0.039 A.
- **Limits:** 20 readings give the spread to about ±16%. It needs a motor connected. It shows total noise, not the slow part.
- **Did anyone publish one?** Not that we found. We searched the web for the tool's exact output strings, and the moteus issue tracker for "noise" and for "c1 current". The maker's user chat is on Discord and was not searched.
- **Type:** code reading. **Confidence:** high for the method.
- **Affects:** [MEASURE](../../MEASURE.md) test 4 and First joint, part A.

### 9. If a c1 is as noisy in codes as an n1, gain 20 gives 5 to 6 mA

- **Value:** the maker's plot of one n1 shows 1.9 to 2.2 codes on normal channels. It shows 4.2 to 4.7 on one channel near zero current. We take these readings from [EVIDENCE-DRIVES](../../EVIDENCE-DRIVES.md) and did not re-read the plot.
- **Slow share on a c1:** gain 20 gives 5.4 to 6.3 mA normally and 12 to 13 mA on the bad channel. At gain 40, if the noise enters after the amplifier, it is 2.7 to 3.1 and 6.0 to 6.7 mA.
- **Why the bad channel counts:** the noise peaks near code 2048, which is zero current. A gentle finger works there.
- **Source:** ["STM32G4 ADC performance, part 2"](https://blog.mjbots.com/2023/07/24/stm32g4-adc-performance-part-2/), July 2023. The post says one channel stayed noisier near 2048 after the fix, on both boards shown.
- **Type:** maker's measurement for the n1, estimate for the c1. **Confidence:** medium. The n1 has another driver chip and resistor, and noise is assumed even.
- **Affects:** [SHOWDOWN](../../topics/SHOWDOWN.md), [STATUS](../../STATUS.md) item 2.

### 10. An amplifier inside a processor can be ten times worse at low frequency

- **Value:** the STM32G474's own amplifier has 250 nV/√Hz at 1 kHz and 90 at 10 kHz, typical. The plot reads about 1,000 at 40 Hz.
- **Source:** [STM32G474 datasheet](https://www.st.com/resource/en/datasheet/stm32g474re.pdf) DS12288 Rev 6, table 80 (page 166) and figure 34 (page 167).
- **Why it matters:** the B-G431B-ESC1 board uses its processor's amplifiers with 3 mΩ resistors, by SimpleFOC's own example code. If its STM32G431 amplifier matches this one, flicker alone is at least 18.4 µV ÷ 3 mΩ = 6 mA.
- **The c1 does not use this amplifier.** It is our upper stand-in only.
- **Type:** maker's specification, then estimate. We extended the curve below 40 Hz ourselves. **Confidence:** high for the table, medium for the sum.
- **Affects:** any plan to use processor amplifiers for a finger.

### 11. One group fitted 20 times larger resistors to sense small torque

- **Value:** 0.5 mΩ replaced by 10 mΩ on the motor controllers of a cable-driven robot. **They report no noise before or after.**
- **Source:** [arXiv 2409.05751](https://ar5iv.labs.arxiv.org/html/2409.05751), section IV.B.
- **Type:** independent paper, a design choice and not a measurement. **Confidence:** high that it was done. They do not discuss shorted motor leads, which is our reason not to copy it ([SHORT](../../topics/SHORT.md)).
- **Affects:** QUIETHW.

## Contradictions with our pages

| Page and line | It says | What we found |
|---|---|---|
| EVIDENCE-DRIVES.md:30 | x1 noise is 0.36 A per phase, listed as measured | Only the three-phase sum was measured. Per phase is an assumption, and the sum makes no torque (finding 4) |
| EVIDENCE-DRIVES.md:65 | ODrive v3: 50 to 100 mA RMS | The same person later gave 0.25 A RMS at 8 kHz, without naming the version. List both (finding 1) |
| FINGERS.md:69 | x1 at 0.36 A is "about 4.5 codes" | Same problem as the first row |
| topics/QUIETFW.md:35 | Amplifier noise borrowed from the INA240, 40 nV/√Hz | That part corrects its own flicker, so it hides the risk. An ordinary amplifier adds 0.5 mA and a poor one about 9 mA |
| topics/QUIETFW.md:36 | Slow drift is "not predictable from paper" | Partly. It can be bracketed: 0.5 to 9 mA of flicker, plus 5 mA/°C typical |
| topics/FIRSTJOINT.md:11 | Nobody knows how much of 14 to 48 mA is slow | Still true in full. But at least 14% is slow if the noise is even: 2.0 to 6.8 mA |
| topics/FIRSTJOINT.md:97 | Fast noise counts 9.7 or 5 times less, not settled | For even noise the share of the band gives 1 ÷ 0.141 = **7.1** at 30 kHz, and 5.8 at 20 kHz. That lies between the two |

**A check on that last row.** SHOWDOWN's limits on five objects are 8 mA slow and 43 mA fast. Its slow noise has 0.89 of its size below 300 Hz, so 7.1 mA. The slow share of 43 mA is 6.1 mA. The two limits agree within about 15%. **So they look like one limit, on noise below 300 Hz.** This assumes the force loop ignores everything faster.

**Do not count even noise twice.** First joint's program takes "slow" as only what rises above the even floor. The tables on this page include the floor. Compare our totals with its 5.4 and 8.0 mA, not with its separate "slow" column.

## What remains unknown

- Any measured noise of a real c1, at either gain.
- The DRV8323 amplifier's noise at low frequency.
- How alike its three amplifiers drift.
- Whether c1 noise enters before or after the amplifier. Before it, gain 40 does not help.
- How much switching shifts the zero.
- Noise of ODrive S1, Pro and Micro with a stated bandwidth.
- Robotics papers with a measured current-noise spectrum. Three general searches found none. The search budget then ran out, so this is a weak "not found".

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

### Card 1. What does the maker's own tool print?

- **Question:** what `noise=` value does one c1 show?
- **Why it matters:** it is the first real c1 number, from a step every owner does anyway.
- **Method:** run the maker's calibration with a small motor, clamped and out of reach. Note `noise=` and keep the saved report. Repeat five times at gain 20 and at gain 40.
- **Expected by hand:** 0.037 A at gain 20 and 0.021 A at gain 40, from 0.82 × 45 and 0.82 × 26 mA.
- **Would change our minds:** above 0.075 A at gain 20, plan for a quieter board. Below 0.02 A, the finger worry is mostly flicker. If gain 40 does not lower it, the noise enters before the amplifier.
- **Load:** hardware. **Priority:** high.

### Card 2. How does the noise rise at low frequency?

- **Question:** what is K, the amplifier's flicker at 1 Hz?
- **Why it matters:** it decides between about 4 and 10 mA at gain 40.
- **Method:** use the recordings of [First joint, part A](../../topics/FIRSTJOINT.md), no motor connected. Plot noise density from 0.1 Hz to 15 kHz on the torque axis. Fit an even floor plus flicker. Compare the first minute with the fifteenth.
- **Expected by hand:** a floor of 26 mA ÷ √15,000 = 0.21 mA/√Hz per phase at gain 40. An ordinary amplifier adds 0.17 mA/√Hz at 1 Hz, so its rise starts near 1 Hz. A poor one adds 3.3 mA/√Hz, so its rise starts near 240 Hz.
- **Would change our minds:** a rise that starts above about 100 Hz means averaging readings will not save the c1.
- **Load:** hardware. **Priority:** high.

### Card 3. Would tracking the zero rescue a drifting c1?

- **Question:** does reading the zero every cycle, as ODrive does, cut slow noise enough?
- **Why it matters:** it is free, and it could replace a revised board if flicker or drift is the problem.
- **Method:** first in simulation. Add flicker with K of 0.34 and 6.5 µV to the c1 model. Compare no tracking with 200 ms and 5 ms averages. Then check on the processor model that a second sample per cycle fits.
- **Expected by hand:** with K = 6.5 µV, flicker falls from 9.2 to 7.9 mA (200 ms) or to about 5.1 mA (5 ms, with its own 1.5 mA). With K = 0.34 µV nothing changes, apart from drift.
- **Would change our minds:** if the second sample disturbs the first by more than about 3 mA, drop the idea.
- **Load:** heavy for the simulation, then hardware. **Priority:** medium. Do card 2 first.

### Card 4. How large is the c1's drift between phases?

- **Question:** do the three zeros move together as the board warms?
- **Why it matters:** equal drift makes no torque.
- **Method:** log the three raw zeros for 30 minutes from a cold start, no motor, with the board's temperature reading.
- **Expected by hand:** about 5 mA/°C per phase, so 100 mA over 20 °C. We cannot predict the difference between phases.
- **Would change our minds:** a difference above 1 mA/°C means a finger without a force sensor needs zero tracking.
- **Load:** hardware. **Priority:** medium.

## Sources

**Opened and read**

| Source | What was read |
|---|---|
| DRV8323 datasheet, SLVSDJ3D | Amplifier table (pages 16 and 17), auto offset calibration (section 8.3.4.3) |
| STM32G474 datasheet, DS12288 Rev 6 | Converter tables 71 and others, amplifier table 80, figure 34 |
| INA240 datasheet, SBOS662C | Noise and drift rows, figures 7-18 and 7-19 |
| TLV9062 datasheet, SBOS839N | Section 6.10. Saved in the local datasheet library |
| moteus source at `dfd74db` | Current reading, zero setting, driver settings, noise model in the tests, calibration tool, changelog, c1 schematic part values |
| ODrive open firmware | Zero tracking, sampling order, resistor values |
| VESC (`bldc`) firmware | Start-up zeroing only. Not used for a claim |
| ODrive forum topics 1227, 5242, 6778, 7149, 13354, 13934 | Posts on current noise, through a page-reading tool. Plots in them were not readable |
| ODrive forum topics 7128 and 8432 | Read, not used. They describe a faulty axis and an unstable loop, not sensor noise |
| moteus blog, posts of 2020-08-24, 2023-07-24, 2025-04-10, 2025-07-10 and 2026-01-29 | Text only, on a mirror of the blog. The 2023 post gives no RMS value in words |
| moteus issue tracker | Two searches. No noise figures |
| arXiv 2409.05751 | Section IV.B |
| SimpleFOC forum topic 6757 | A user's noisy current reading on another STM32G4 board. No numbers |
| TI TIDA-00913, TIDUCY7, TIDA-060019 guides and note SDAA048 | Searched for noise results. They give accuracy, gain error or a design target, not measured noise in amps |

**Could not be opened, or only seen as a search extract**

- TI forum threads 948041 (noise) and 1378175 (offset changes from run to run): access refused or limited. Only the first is used, and marked.
- moteus blog post of 2026-08-20 on the n1 gate drive: connection failed.
- SimpleFOC threads on the B-G431B-ESC1: access limited. A search extract mentions ±0.1 A of jitter. Not used for any claim.
- TI note SBOA161 on low-drift, low-side sensing: connection failed.
- arXiv 2202.12395: a text search for noise figures found none. Not read in full.
