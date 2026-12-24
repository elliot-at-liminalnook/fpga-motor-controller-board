# Challenge to "Quiet open drive boards"

*The checks and experiment cards on this page are ideas, not approved bench procedures. Do none with motor power until its procedure is approved.*

Written 2026-12-23 by reading only. Nothing was built, simulated or measured by us. It checks [quiet-boards](quiet-boards.md).

## Answer

**The main lesson survives: a larger sense resistor buys quieter current. The arithmetic is right. The ranking is not yet a buying or copying list.** Five things need changing.

1. **A published bench test of nearly the same circuit was missed.** TI tested an INA240 with a 5 mΩ inline resistor at 48 V. For about 2.5 µs after a switching edge, the reading was wrong by about 1.4 A. Away from the edges the trace was flat. So sampling time matters more than any row in the ranking table.
2. **Neither finger power chip can run from our 37.8 V pack.** The TMC6300 is sold for 2 to 11 V. The DRV8316C is specified to 35 V. Every finger board on the page needs its own lower supply rail. The page does not say so.
3. **The "×0.82 on the torque axis" is wrong for boards that read two phases.** There it is ×1.15. This hits the SimpleFOC Shield.
4. **The "9.6 codes" bench came from a processor that no ranked board uses.** Our own library already held two other vendor measurements, at 1.9 to 4.7 codes. "Expect up to ten codes" rests on one unusual case.
5. **Zero current sits at mid-scale, where one common processor was measured to be noisy.** The page calls mid-scale "helpful". For the STM32G4 the evidence points the other way.

**What I would still copy:** 50 mΩ or 20 mΩ inline with an INA240, three phases, sampled at least 2.5 µs after any edge. This stays a paper choice.

## Verdict per finding

| Finding | Verdict | Reason |
|---|---|---|
| Ranking and arithmetic | **Sums confirmed, meaning reduced** | Redone below. Chip noise only, and three corrections |
| 1. Bench shows 9.6 codes | **Number confirmed, use weakened** | Different processor. Not the only measurement |
| 2. uOmodri is the best wrist circuit | **Weakened** | Range is ±25 A, not ±30 A. Zero error up to ±0.6 A is omitted. Bare 5 mΩ failed our short test on a c1 |
| 3. Two small MIT boards | **Values not re-read, one gap** | Supply voltage limit missing. The brenocq page names two different sensor chips |
| 4. Small-hand chips drift less | **INA240 and DRV8353 figures confirmed** | DRV8316C and DRV8311 drift rows not re-read |
| 5. In-transistor sensing mixes phases | **Not checked** | – |
| 6. moco OI401 uses one converter | **Not checked** | – |
| 7. TI recommends inline | **Confirmed as a vendor claim** | 9 to 11 bits and 2 to 3 µs blanking are in the note |
| 8. INA240 needs 9.6 µs after an edge | **Wrong test quoted** | 9.6 µs is for a signal step. After an edge TI measured about 2 µs |
| 9. Layout advice | **Confirmed** | Section numbers and pages match |
| 10. RP2040 is a poor converter | **Confirmed, table inconsistent** | "8.7 bits" and the 3.6 mA beside it use different figures |
| 11. Two unfinished designs | **Not checked** | – |

## Evidence

### A. TI measured the edge error of an INA240 on 5 mΩ

- **Claim:** just after a switching edge, an inline reading is wrong by far more than chip noise.
- **Value:** with 5 A flowing, the sampled reading ran from about 3.6 to 6.4 A. It was back near 5 A about 2.5 to 3 µs after the first edge. We read these off the plot, to about ±0.1 A.
- **Conditions:** INA240A1, gain 20, 5 mΩ, 48 V, 40 kHz, no input filter. A 12-bit converter sampled it. The transistors were gallium nitride types with very fast edges, about 48 V in 2 ns.
- **TI's own words in numbers:** output settles in around 2 µs, overshoot below 150 mV (1.5 A). It recommends about 2.5 µs before sampling.
- **Neighbours count too.** The plots label a second disturbance from phase B switching. A reading must avoid the edges of all three phases.
- **Source:** TI [TIDUCE8A](https://www.ti.com/lit/pdf/tiduce8), section 4.2.4, pages 32 to 35, Figures 46 to 50.
- **Type:** measured, by the maker. **Confidence:** high for the board shown, medium for others. Slower edges should disturb less.
- **Hand scaling:** 1.4 A × 5 mΩ = 7 mV at the resistor. If the same 7 mV appeared on 50 mΩ, it would be 0.14 A. That is about 170 times the page's 0.83 mA per reading.
- **What it does not show:** the noise in the quiet part of the trace. TI prints no RMS figure there.
- **Affects:** findings 7 and 8, rules Q5 and Q6, card 3.

**Why sampling in the middle works.** The INA240 rejects switching voltage by 93 dB typical at 50 kHz (sheet page 5). Its curve falls about 20 dB for each tenfold rise in frequency (page 7, Figure 7-12). That shape means the error follows the *speed* of the voltage change. It is large at an edge and dies away after it.

**What it costs in duty.** *Duty* is the share of the cycle a transistor is on. Suppose we sample in the middle of the off time, with 2.5 µs clear on each side. At 20 kHz, 5 µs of a 50 µs cycle is lost, so duty can reach 90%. At 40 kHz, 5 of 25 µs is lost, so 80%.

### B. An earlier study here found inline sensing can reverse a small command

- **Value:** a −50 mA request produced +32 mA of real current.
- **Conditions:** a 0.5 mΩ heavy drive at 60 kHz, seven spread readings per control step, and an INA241 model that holds its output for 1 µs at each edge.
- **Source:** `docs/rev-c/INLINE.md` on branch `codex/rev-d-accessible-precision`, first paragraph and table.
- **Type:** our simulation. **Confidence:** medium that the effect is real, low for its size on a finger. The resistor there is 100 times smaller than 50 mΩ, and the chip is different.
- **Affects:** card 3. "Average several samples per cycle" is not free. Samples near an edge add a steady error, which averaging cannot remove.

### C. The finger chips cannot take the pack voltage

- **TMC6300:** 2 to 11 V and 1.2 A RMS, 2 A peak. This comes from a search extract of the maker's [datasheet](https://www.analog.com/media/en/knowledge-bundles/tmc6300_datasheet_rev1.08.md). The file itself did not load, so treat it as medium confidence.
- **DRV8316C:** 4.5 to 35 V in use, 40 V absolute limit ([datasheet](https://www.ti.com/lit/ds/symlink/drv8316c.pdf), pages 1 and 6). High confidence.
- **Our pack:** 37.8 V full. It is above both working ranges. It is within 2.2 V of the DRV8316C's destruction limit, before any braking energy.
- **Compact SimpleFOC:** the author rates it 2 to 5.5 V ([readme](https://github.com/maruta/Compact-SimpleFOC-Board)).
- **Take away:** add a finger supply rail to the cost and noise budget. Its ripple is one more unlisted error source.
- **Affects:** ranks 1, 2 and 5, and the finger board proposal.

### D. Two-phase reading makes torque noise larger, not smaller

- **Three phases:** independent noise σ in each phase gives σ × √(2/3) = 0.82σ on the torque axis. The page is right here.
- **Two phases:** the missing phase is computed from the other two. The two axes are a, and (a + 2b) ÷ √3. Their variances are σ² and (1 + 4)σ² ÷ 3 = 1.67σ². The average over a turn is 1.33σ², so the noise is **1.15σ**.
- **Source for the formula:** SimpleFOC [CurrentSense.cpp](https://raw.githubusercontent.com/simplefoc/Arduino-FOC/master/src/common/base_classes/CurrentSense.cpp), two-phase case. The noise sum is ours.
- **Effect on ranks 3 and 4:** Shield 1.2 × 1.15 = 1.4 mA slow. uOmodri (1.1 to 3.8) × 0.82 = 0.9 to 3.1 mA slow. They stay close, and the ranges overlap. Correcting this narrows the shield's lead over uOmodri's worst case and widens its gap to the best case.
- **Type:** code reading and arithmetic. **Confidence:** high.
- **Also missed:** a three-phase low-side board falls back to two phases when one window closes at high duty. Then it pays the same penalty.

### E. The 9.6-code bench is a different kind of machine

- **Confirmed:** 38.5 mA, 9.6 counts, 86% above 2 kHz, merged 2026-10-29.
- **New:** the bench processor was an EK-TM4C1294XL board. None of the ranked boards uses that processor. The page says only that resistor, amplifier and revision are not stated.
- **Source:** [pull request 451](https://github.com/embedded-pro/e-foc/pull/451), bench comment, read through a page-reading tool.
- **It is not the only measurement.** Our own [EVIDENCE-DRIVES](../../EVIDENCE-DRIVES.md) lists 1.9 to 2.2 codes for a moteus n1, with one channel at 4.2 to 4.7. It lists 0.36 A, or 4.5 codes, for an x1. These are vendor data. The n1 values were read from a plot.
- **Better wording for Q3:** "Expect 2 to 5 codes, and look for faults above that." Two moteus models support it, and both come from one maker. That is still medium strength.
- **A useful stress test:** suppose one count is 0.806 mV (12 bits over 3.3 V, our assumption). Then 9.6 counts is 7.7 mV. On brenocq's 1 V/A that is 7.7 mA per reading. With the bench's own slow share, 5.6 ÷ 38.5 = 0.145, it is 1.1 mA slow. **The 50 mΩ board would still pass a 5 mA limit even with noise that bad.** This supports the page's main advice.

### F. Hiss does not follow voltage noise alone

- **Claim in Q4:** keep gain × noise below about 0.1 V RMS.
- **Contrary result in the same source:** a second control law had 0.41 V RMS at standstill and was still rated 0 to 1 for hiss. The first law at 0.40 V was rated 3.
- **Type:** measured by the author, one listener, one motor. **Confidence:** medium.
- **Verdict:** keep the method as a starting point. Drop the 0.1 V figure from any strong rule.

### G. Mid-scale is a bad place on at least one processor

- **Claim:** the STM32G4 converter can be noisier near code 2,048, which is where zero current sits.
- **Value:** 4.2 to 4.7 codes on one n1 channel near zero current, against 1.9 to 2.2 elsewhere. That is about twice.
- **Source:** maker's blog, [ADC performance, part 2](https://blog.mjbots.com/2023/07/24/stm32g4-adc-performance-part-2/). One channel stayed worse on both boards shown, even after the fix. The author does not know if the chip or the board causes it.
- **Why it matters:** a finger works near zero current nearly all the time. The page suggests "a processor we already know" for a finger board.
- **Cheap fix to consider:** move the amplifier's zero away from mid-scale by a few hundred codes. It costs range on one side. This is our proposal, untested.
- **Type:** measured by the maker, values read off a plot by us earlier. **Confidence:** medium.

### H. uOmodri: three missing limits

- **Linear range:** the DRV8353 output is linear only from 0.25 V to the reference minus 0.25 V. So (1.5 − 0.25) ÷ (10 × 0.005) = **±25 A**, not ±30 A.
- **Fixed zero error:** up to ±3 mV at the input. On 5 mΩ that is ±0.6 A. It must be measured at every start. The page gives this warning for small chips but not here.
- **Source:** [DRV8353 datasheet](https://www.ti.com/lit/ds/symlink/drv8353.pdf) SLVSDY6A, page 14. High confidence.
- **Short circuit:** the page cites our rule of 2 mΩ bare. The same study tested 5 mΩ bare: **17 of 36 shorted-lead cases broke a pin limit**. With 10 Ω and two small diodes at the pins, none did ([SHORT](../../topics/SHORT.md)). That was a c1 with a DRV8323, in simulation.
- **Does it transfer?** Partly. The DRV8353 allows the same ±1 V continuously. It allows ±5 V for 200 ns, against ±3 V (page 10). The study counts anything over 200 ns as continuous, so many failures would remain.
- **Take away:** do not copy this input without the resistor and diode network, or a passing run of card 2.

### I. The RP2040 row mixes two figures

- **Maker's table:** 61.5 dB counts noise only. 54.0 dB also counts distortion, and it is the one that gives 8.7 bits ([datasheet](https://datasheets.raspberrypi.com/rp2040/rp2040-datasheet.pdf), section 4.9.3, Table 587).
- **Redone with 54.0 dB:** 1.061 V ÷ 501 = 2.1 mV, or 4.2 mA. With the amplifier: √(4.2² + 3.2²) = 5.3 mA, not 3.6 mA.
- **Which is right?** 3.6 mA is fair for random noise at a steady current. 5.3 mA is closer for a changing current. The table should name which it shows.
- **Confidence:** high.

### J. Range numbers without headroom

- The INA240 is guaranteed only to 0.2 V below its supply (sheet page 5). At 3.3 V that leaves 1.45 V.
- brenocq: 1.45 ÷ (20 × 0.05) = **±1.45 A**, not ±1.65 A. The page's advice of 1.4 A peak therefore has 3% to spare. A control overshoot will exceed it.
- For 20 mΩ: 1.45 ÷ 0.4 = 3.6 A. The page's 3.5 A has 3% to spare too.
- **Suggestion:** size for 1.5 times the peak command. That gives 1.0 A on 50 mΩ and 2.4 A on 20 mΩ. The 1.5 is our judgement.

## Sums redone

| Item | Page | Redone | Agree? |
|---|---:|---:|---|
| STM32G4 noise, 66.9 dB, 3.3 V | 0.53 mV | 1.167 ÷ 2,213 = 0.527 mV | yes |
| F28388D noise, 83.5 dB, 3.0 V | 0.071 mV | 1.061 ÷ 14,962 = 0.0709 mV | yes, but the sheet tests at 2.5 V |
| INA240 noise | 31.7 µV | 40 nV × √628,000 = 31.7 µV | yes |
| uOmodri filter | 737 kHz | 1 ÷ (2π × 120 Ω × 1.8 nF) = 737 kHz | yes |
| uOmodri total | 8.7 mA | √(1.4² + 8.6²) = 8.7 mA | yes, with a borrowed amplifier figure |
| Slow share, 20 kHz | 0.173 | √(300 ÷ 10,000) = 0.173 | yes |
| AMC0106 on 5 mΩ | 0.45 mA | 35.4 mV ÷ 15,850 ÷ 5 mΩ = 0.45 mA | yes |
| e-foc voltage noise | 0.079 V | 1.094 mH × 1,875 × 38.5 mA = 0.079 V | yes |

The 83.5 dB row was found in the maker's 16-bit single-ended table (SPRSP14E, page 157). The STM32G4 figure was not re-read here.

## Error sources the page does not price

| Source | Size | Evidence |
|---|---|---|
| Edge disturbance, inline | up to 1.4 A on 5 mΩ for about 2.5 µs | measured, section A |
| Resistor inductance | 3 to 5 nH is typical of low-inductance parts | TI [SBOA202](https://www.ti.com/lit/pdf/SBOA202), page 1 |
| Resistor drift and tolerance | 1% and 50 ppm/°C on TI's board, its main gain error | TIDUCE8A, section 4.2, page 30 |
| Finger supply ripple | unknown | section C |
| Two-phase penalty | ×1.4 against three phases | section D |

**Inductance by hand:** a false reading equals (L ÷ R) × the rate of current change. Take 24 V across 100 µH, an example value: 0.24 A/µs. With 3 nH and 5 mΩ, that is 0.6 µs × 0.24 A/µs = 0.14 A. With 50 mΩ it is 0.014 A. Large resistors win here too. Much of it cancels if the sample sits mid-window, because all phases then see the same voltage.

## Rules: keep, change or drop

| Rule | Verdict | Change |
|---|---|---|
| Q1 largest safe resistor | **Keep, strong** | Add: leave 1.5 times headroom, and check pin limits in a short |
| Q2 compare converter with amplifier noise | **Keep, strong** | Add: use the noise-only figure for both |
| Q3 bridge off, then switching | **Keep the test** | Replace "ten codes" by "2 to 5 codes" |
| Q4 gain × noise below 0.1 V | **Demote to folklore** | Contrary result in the same source |
| Q5 sample mid-window, all phases together | **Strengthen** | Add: at least 2.5 µs after any phase's edge |
| Q6 inline for fingers | **Keep, medium** | Reason should be 50 mΩ and free timing, not averaging |
| Q7 one shared reference | **Keep, medium** | It cancels at zero current. At high current it does not, because the signal itself does not follow the reference |
| Q8 paired sense traces | **Keep, strong** | None |

**One rule for the finished guide:** *Sample current at least 2.5 µs after every phase's switching edge.* Strength: medium to strong. One maker measured it, and a second note from the same maker says 2 to 3 µs ([SDAA488](https://www.ti.com/lit/pdf/SDAA488), section 2.2). Check: move the sample point by 1 µs each way. The mean should not move.

## Experiment card: where is the quiet window?

- **Question:** how long after an edge does an inline finger circuit read true?
- **Why it matters:** it sets the usable duty and decides whether averaging helps.
- **Method:** copy TI's test. Hold a steady current, shift the sample time in small steps over half a cycle, and plot the reading. Use a bare motor with nothing attached to its shaft.
- **Expected by hand:** on 50 mΩ at 11 V or less, under 0.14 A of error, gone within 2.5 µs.
- **Would change our minds:** more than 5 mA of shift beyond 5 µs from an edge.
- **Load:** hardware. **Priority:** high before any inline finger board is drawn.

## Not settled

- **No open board has a published noise figure in quiet conditions.** Six web searches here found forum complaints but no usable value. One SimpleFOC thread gives [up to 100 mA](https://community.simplefoc.com/t/calibrating-inline-current-sense-for-the-esp32s3/6910), for a magnetic sensor. It calls the INA240 version far better, with plots only.
- **Two TI forum threads on INA240 switching noise refused access.** Their search extracts describe large noise with the bridge switching at no load. Unverified.
- **I did not re-open the board schematics.** Resistor and amplifier values of the ranked boards rest on the original page. The brenocq readme names an INA240 in one place and an INA239-Q1 in another, so check the parts list before copying.
- **The finger limit of 5 to 7 mA is itself our simulation.** The ranking inherits that uncertainty.

## Sources opened

TIDUCE8A, TIDUF68A (its noise test covers only the AMC0106), SBOA202, SBOA160, SBOA536, SDAA488 and SLVA959B from TI. Datasheets of the INA240, DRV8353, DRV8316C, F28388D and RP2040. SimpleFOC source and documentation, e-foc pull request 451, moteus blog, uOmodri firmware header, two board readmes and three forum threads. Here: SHORT, EVIDENCE-DRIVES, QUIETFW, sensing/noise, c1-noise-COMPARE, and INLINE, NOISE, PRECISION and rev-d/CURRENT on the older branch.
