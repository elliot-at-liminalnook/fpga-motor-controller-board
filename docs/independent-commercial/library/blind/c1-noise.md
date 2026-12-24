# Blind repeat: current-reading noise below 100 Hz

Written 2026-12-23 without opening any project page. Hand calculation and outside sources only. Nothing here was measured by us.

## Answer

**Best value: about 5 mA rms per phase, from 0.1 to 100 Hz, with the motor bridge quiet.**

| Shunt | Best value | Likely range |
|---|---:|---:|
| 1 mΩ | 6 mA rms | 2 to 25 mA rms |
| 2 mΩ | 3 mA rms | 1 to 13 mA rms |

- **Conditions:** amplifier gain 20, 3.3 V converter range, one sample per phase at 30 kHz, offset already removed.
- **Confidence: low to medium.** The converter part is well sourced. The amplifier part is not: TI's DRV8323 datasheet gives no noise figure, so that part is bracketed with two other amplifiers.
- **The order of magnitude is firmer than the digit.** Single milliamps to low tens fits every source opened. Neither 0.1 mA nor 100 mA does.
- **Slow drift is separate and larger.** TI lists 10 µV/°C offset drift. That is 10 mA per °C on 1 mΩ, so one degree of warming exceeds the best noise value.

"rms" is the typical size of the random wobble. Peak to peak is roughly 6 times larger.

## Hand calculation (1 mΩ, gain 20)

**Scale.** One converter step (LSB) is 3.3 V / 4096 = 0.806 mV. The amplifier gives 1 mΩ × 20 = 20 mV per amp. One step is therefore 40 mA. With 2 mΩ it is 20 mA.

**Share of noise below 100 Hz.** Noise spread evenly over frequency ("white") is cut by averaging. At 30 kHz sampling the fraction left below 100 Hz is √(100 / 15,000) = 0.082.

**1. Converter.**
- ST gives a signal-to-noise ratio of 66.9 dB typical, single-ended, at 3 V.
- A full-scale sine is 3 V / 2.828 = 1.061 V rms. Divided by 10^(66.9/20) = 2,213, the noise is 0.48 mV, or 0.65 step.
- With several converters running over the full temperature and supply range ST gives 63.2 dB, or 1.0 step.
- Per sample: 0.65 × 40 = 26 mA, up to 40 mA.
- Below 100 Hz: **2.2 to 3.3 mA**, if the noise is white.

**2. Amplifier noise that grows at low frequency ("1/f noise").** Averaging does not remove it. The DRV8323 value is unpublished, so two amplifiers bracket it.
- Low case, TI TLV9062, also a 10 MHz amplifier: 4.77 µV peak to peak from 0.1 to 10 Hz. That is about 0.72 µV rms. Widened to 0.1 to 100 Hz: 0.72 × √(ln 1000 / ln 100) = 0.89 µV, or **0.9 mA**.
- High case, the amplifier inside the STM32G474: 250 nV/√Hz at 1 kHz and 90 at 10 kHz. That slope is close to pure 1/f. Integrated: 250 nV × √1000 × √(ln 1000) = 20.8 µV, or **21 mA**.
- Middle (geometric mean): **4.3 mA**. This is a judgment, not data.

**3. Amplifier broadband noise, folded down by sampling.**
- Bandwidth at gain 20 is about 10 MHz / 20 = 500 kHz, or 785 kHz as noise bandwidth.
- With 10 to 90 nV/√Hz that is 8.9 to 80 µV per sample, or 9 to 80 mA.
- Below 100 Hz: **0.7 to 6.5 mA**, middle 2.1 mA. A filter ahead of the converter lowers it.

**4. The shunt itself.** Thermal noise of 1 mΩ is 0.004 nV/√Hz. Negligible.

**Sum (root of squares), 1 mΩ:**

| Case | Converter | 1/f | Broadband | Total |
|---|---:|---:|---:|---:|
| Low | 2.2 | 0.9 | 0.7 | **2.4 mA** |
| Middle | 3.3 | 4.3 | 2.1 | **5.8 mA** |
| High (4 converter steps of noise) | 13 | 21 | 6.5 | **25 mA** |

For 2 mΩ, halve every entry. At 15 kHz sampling the converter and broadband columns rise by 1.41.

## Cross-check from built drives

These are developer statements on a forum. None says how the number was obtained. They concern an older ODrive with a different driver chip (DRV8301), not a DRV8323.

- **0.25 A rms at 8 kHz** (2021). Spread over 4 kHz this is 0.25 / √4000 = 4.0 mA/√Hz. The same post guesses about 3. Below 100 Hz: 30 to 40 mA. If the shunt is 0.5 mΩ and the noise is a fixed voltage, 1 mΩ gives 15 to 20 mA.
- **50 to 100 mA rms with 0.5 mΩ shunts** (2018). No bandwidth is stated. Assuming 8 kHz sampling, below 100 Hz it is 8 to 16 mA, or 4 to 8 mA scaled to 1 mΩ.

Both land inside the range above. The second sits on the best value and the first near the top. Both assume white noise, so neither tests the 1/f part.

## Findings

| Claim | Value | Source | Type | Confidence |
|---|---|---|---|---|
| DRV8323 amplifier table has no noise entry | none given; offset ±4 mV, drift 10 µV/°C, 10 MHz unity-gain bandwidth | [TI SLVSDJ3D](https://www.ti.com/lit/ds/symlink/drv8323.pdf), section 7.5, pp. 16-17 | maker's specification | high; text searched for "noise" |
| STM32G4 converter noise | SNR 66.9 dB typical (one converter), 63.2 dB (several, wide conditions) | [ST DS12288 Rev 6](https://www.st.com/resource/en/datasheet/stm32g474cb.pdf), Tables 68 and 73, pp. 143, 151 | maker's specification | high |
| STM32G4 internal amplifier noise | 250 nV/√Hz at 1 kHz, 90 at 10 kHz | same, Table 80, p. 166 | maker's specification | high for that part; only a stand-in here |
| TLV9062 low-frequency noise | 4.77 µV peak to peak, 0.1-10 Hz; 16 nV/√Hz at 1 kHz | [TI TLV9062](https://www.ti.com/lit/ds/symlink/tlv9062.pdf), p. 13 | maker's specification | high for that part; only a stand-in here |
| moteus converter noise depends on code and timing | 3-5 steps near mid-scale after a fix; 10 or more before | [commit 4db3610](https://github.com/mjbots/moteus/commit/4db361035ac5adc999769b530727a5067b6d457b) | developer statement; rms or peak not stated | medium |
| Older ODrive noise | 0.25 A rms at 8 kHz; about 3 mA/√Hz | [forum 6778](https://discourse.odriverobotics.com/t/information-on-the-current-control-loop-structure/6778) | developer statement | low to medium |
| Older ODrive noise | 50-100 mA rms, 0.5 mΩ | [forum 1227](https://discourse.odriverobotics.com/t/low-current-mode/1227) | developer statement | low |
| A layout fault can swamp all of this | spikes of about 15 A with a DRV8323 and 1 mΩ, from sense traces carrying ground current | [build log, 2018](https://build-its-inprogress.blogspot.com/2018/06/integrated-motor-controllers-v2.html) | measured by the builder | medium |

Mid-scale matters because zero current sits there. A joint holding a light load lives in the converter's worst region.

## What this does not cover

- **A switching bridge.** Pickup locked to the switching can look like a steady offset or a slow beat. It is not in the sum.
- **Gain error and drift.** These are errors, not noise.
- **Torque.** With three equal, independent phases, the torque-producing current has √(2/3) = 0.82 times the per-phase noise.
- **Other gains.** At gain 10 the converter column doubles. At gain 40 it halves.

## Not found or not readable

- No published low-frequency noise measurement for a DRV8323-class amplifier turned up in about a dozen searches (noise density, 1/f, shorted input, output mV rms, mA rms).
- A TI forum thread asks for exactly this number. The site refused access, so its replies are **unverified** and unused.
- A search extract claims a drive improved from 300 mA to 30 mA. The page could not be found, so it is **unverified** and unused.

## Experiment card

Cards are proposals. None approves a bench test: hardware work needs the owner's decision first.

- **Question:** what is the reading noise from 0.1 to 100 Hz at zero current?
- **Why it matters:** the amplifier's 1/f noise sets the answer and nobody publishes it.
- **Method:** motor disconnected. Log raw converter counts for all three phases at full rate for 100 s, first with the bridge off, then switching at 50 % on every phase. Plot noise against frequency. Record board temperature.
- **Expected by hand:** 6 mA rms at 1 mΩ or 3 mA at 2 mΩ. Per sample, 0.7 to 2 converter steps.
- **Would change our minds:** above 25 mA at 1 mΩ, or a flat spectrum down to 1 Hz (then 1/f noise is not the limit and faster sampling helps).
- **Load:** hardware. **Priority:** high if light contact is to be sensed from current; otherwise medium.
