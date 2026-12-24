# Test one padded fingertip button first: it decides whether gentle fingers are worth pursuing

*Reading only, 2026-12-23. Nothing was built or measured. Project numbers are simulation or estimates.*

**Test a force button on a bench, then one moteus c1's current noise.** The button test does not choose between drives. Motor current plus joint position gave force to 0.1–0.2 N at best. Our gentle tests allow 0.005–0.02 N, which no paper we opened shows in a working grasp.

Details: [noise](noise.md), [fingers](fingers.md), [tactile](tactile.md), [review](REVIEW.md), [sources](SOURCES.md). Three second reviews voted on each change ([count](SECOND.md)). Where pages differ, use SECOND, then this page. Code paths start at `independent/commercial/`.

## What it changes in our design

**These stand** (two of three votes or more):

1. **Bench-test one padded FSS005 button first**, still and moving. Weigh the pad and read zero at several tilts (findings 1, 2). The written [procedure](../procedures/fingertip.md) is not yet approved for use.
2. **State both prices, and buy one button.** $111–130 senses pressing only. $193–230 is the simulated two-button tip, whose sideways sensing is unproven (6).
3. **Keep the button below 15 N with a torque limit and a speed limit.** It reads only to 5 N (5).
4. **Ask whether one-gram steps are needed.** Dropping them does not loosen the default 5.4 mA noise limit (3).
5. **For a later hand: near a straight finger, trust the fingertip sensor, not motor effort** (8).
6. **Do not count the firm grip as proven against slip** (9).

**These fell:**

- *"Sensor errors may be larger than the difference between the drives."* One reviewer's sum found them about equal.
- *"The digital FMA is too slow"* (10). Our model already has a 1 ms sensor lag. Accuracy is the real doubt.
- *"Fast noise counts 7.1 times less."* It loosens a safeguard.
- *Card C as a priority 1 heavy run.* It should wait for card A.

**Undecided, and it matters most:** our planned circuit feeds the button about 2.8 V, but its sheet starts at 3.3 V (1).

## Findings

**1. The recommended button promises less than our model assumes.**
- Value: repeatability ±10 mN, straight-line error ±25 mN, gain shift ±5% over 25 °C. All are *typical*, at 10 V.. Our model uses ±2 mN of zero error and 2 mN of noise.
- Repeatability covers one direction of approach only. The sheet gives no figure for hysteresis (up and down readings differing).
- The supply range starts at 3.3 V. `topics/FORCESENSOR.md:127` plans 2.8 V, where the maker promises nothing.
- Source: [Honeywell FSS sheet](https://prod-edam.honeywell.com/content/dam/honeywell-edam/sps/siot/en-us/products/sensors/force-sensors/fss-series/documents/sps-siot-force-sensors-fss-product-sheet-080809-2-en-ciid-50137.pdf), Table 1, notes 2 and 9; `studies/fingers/model.py:97,107`.
- Specification, code reading. Confidence: high. Affects: `topics/FINGERS.md`, `topics/FORCESENSOR.md`.

**2. A sister button was noisy in a moving gripper.**
- Value: 0.050 and 0.053 N scatter, peaks 0.51 and 0.60 N, touching nothing (15 N FSS015).
- The authors describe the error as spikes that filter out easily. Whether the table is before or after their smoothing is not stated. So 50 mN is not shown to be steady noise.
- Source: according to PubMed, Li and others 2016, Table I ([DOI](https://doi.org/10.1109/icra.2016.7487605)), and Li and Hannaford 2017, section IV-A ([DOI](https://doi.org/10.1109/LRA.2017.2666420)).
- Measured. Confidence: high there, low for us: swinging levers pressed on those buttons. Affects: `topics/FORCESENSOR.md`.

**3. A c1's slow noise could fall on either side of the limit.**
- Value: 2–11 mA per phase at gain 40, 3–16 mA at gain 20, from 0.1 to 300 Hz. "Fine" is below 5.4 mA for mixed jobs and 2.7 mA for one-gram steps.
- No input is a c1 measurement.
- Source: [noise](noise.md), arithmetic; `topics/FIRSTJOINT.md:51-53`.
- Estimate. Confidence: low. Affects: `RECOMMENDATION.md:31`.

**4. The best current-based force lands near 0.1–0.2 N.**
- Value: 0.10 N (Dex3) and 0.17 N (LEAP) RMS (an average that weights large misses). A cable gripper had 0.07 N mean error, about 0.12 N RMS by our sum. On another gripper, a plain straight-line fit missed by 4.2 N on average (three recordings kept out of the fit).
- The authors of the first paper warn against using the signal as an explicit force estimate. The cable gripper's reference was the button of finding 2.
- Source: [arXiv 2607.03529](https://arxiv.org/html/2607.03529), Figure 3; according to PubMed, Li and Hannaford 2017, Table II ([DOI](https://doi.org/10.1109/LRA.2017.2666420)); [arXiv 2610.04741](https://arxiv.org/html/2610.04741), Figure 4.
- Measured. Confidence: medium; the first gives no force range or data split. Affects: `topics/FINGERS.md`.

**5. Our strongest finger job can damage the button.**
- Value: 0.70 N·m ÷ 0.035 m = 20 N, against 15 N allowed.
- Source: FSS sheet, Table 1, note 10; `topics/FINGERS.md:9` (0.70 N·m) and `topics/FINGERS.md:26` (35 mm).
- Specification plus our sum. Confidence: high for the rating, medium for the risk (a pad may share load). Affects: `topics/FORCESENSOR.md`.

**6. The quoted price buys one button; the tip we simulated needs a sideways reading, which we priced as two.**
- Value: 2 × $82.07 + 3.35 + 17.81 + 8 = $193, or $230 with $100.50 buttons. Both totals are unconfirmed: some prices are search summaries.
- Source: `studies/forcesensor/prices.csv`; `studies/fingers/finger.c:99` (sideways reading); `topics/FINGERS.md:114` (two buttons, unproven).
- Code reading. Confidence: high for the mismatch. Affects: `RECOMMENDATION.md:70`.

**7. Fingertip feedback cut force error 4 to 8 times on one hand.**
- Value: 0.46 N without it; 0.12 and 0.06 N with it, pressing the same round test plate, 100 updates a second. Each figure is the mean of the errors on three axes.
- Source: [arXiv 2411.13335](https://arxiv.org/html/2411.13335), Table III.
- Measured. Confidence: high for direction. Affects: `topics/FINGERS.md:134`.

**8. A nearly straight finger fools motor effort.**
- Value: 12.3 N applied for about 3.1 N wanted, at 15°. A fingertip sensor stayed within ±0.2 N from 15° to 60°. The authors blame geometry.
- *Our reasoning, not theirs:* firmware could correct geometry, but friction error would be magnified there.
- Source: [ARISTO](https://arxiv.org/pdf/2605.30508), section B.2, Figure 7.
- Measured. Confidence: high. Affects: `topics/FINGERS.md`.

**9. Our firmer-grip result was nearly certain in advance.**
- Value: 127 of 128 passed. The model needs 1.43–1.69 times the bare grip after friction drops. The firm grip gives 1.82.
- It also raises friction when the first grip would exceed 5 N. Without that, 0.36 kg at friction 0.35 needs 5.0 N just to hold, or 6.6 N with the model's 30% spare. That is at or beyond the button's range.
- Source: `studies/fingers/model.py:99,149-150`; `studies/fingers/results.json`.
- Our simulation, code reading. Confidence: high. Affects: `studies/fingers/`.

**10. Honeywell's cheaper digital FMA has loose accuracy.** (*"Too slow" fell.*)
- Value: accuracy ±2% typical is 100 mN and includes hysteresis, unlike the FSS figure. Total error ±8% is 400 mN, stated only from 1 to 4 N, at 5 V. Response is 0.42 ms typical, 0.84 ms maximum.
- Source: [FMA sheet, Issue D](https://prod-edam.honeywell.com/content/dam/honeywell-edam/sps/siot/en-us/products/sensors/force-sensors/microforce-fma-series/documents/hon-ia-hss-force-fma-series-datasheet-32347833-ciid-181799.pdf), page 2, Table 2.
- Maker's specification. Confidence: high. Affects: no page today.

## Contradictions with our pages

| File and line | It says | We found |
|---|---|---|
| `RECOMMENDATION.md:70`, `topics/QUIETHW.md:214` | Sensor $111–130 | One button, pressing only (6) |
| `topics/FORCESENSOR.md:84` | "Hysteresis or repeatability" 1.0 gf | Repeatability only (1) |
| `topics/FORCESENSOR.md:24` | 5 N button | Omits the 15 N limit (5) |
| `topics/FORCESENSOR.md:90` | Magnetic pad reached 0.145 gf | *Not reopened:* calculated for a still sensor; turning it over may add 20 mN |
| `topics/QUIETHW.md:51` | Gearless, no sensor: 22 of 24 | *Not reopened:* it assumes the least ripple of four published motors |
| `EVIDENCE-DRIVES.md:30` | x1 noise 0.36 A per phase | Derived from a published three-phase sum |

## What remains unknown

- Real c1 noise.
- The button's slow noise, creep and hysteresis, padded and moving, and its behaviour at 2.8 V.
- The smallest force a finger holds in a real grasp.

## Experiment cards

| Question and why | Method | Expected by hand | Would change our minds | Load, priority |
|---|---|---|---|---|
| **A. Does the padded button hold still?** Every fine score rests on it | At 2.8 V, then 3.3–6 V: weights of 1–100 g, up and down; 10-minute hold; warm by 10 °C; tilt; then move it in free air, unpowered | Repeats within 10 mN; zero moves 3 mN; a 1 g pad turned over shifts 20 mN | 10 mN of wander is a warning; about 50 mN ends the light-touch plan | Hardware, 1 |
| **B. How noisy is a c1?** It decides the finger board | First joint part A, gains 20 and 40, no motor | 2–11 mA below 300 Hz at gain 40 | Above 8 mA: plan a quieter board | Hardware, 2 |
| **C. Do finger scores survive real sensor errors?** The model is kind | Use card A's measured errors | "Fragile" at or below 79% | Drives differ by over 5 points | Heavy, after A |
| **D. What margin stops slip?** The old test could hardly fail | Margins 1.2–2.0, 45% friction drop, no friction adjustment | No slide from 1.82 | Slides over 2 mm at 2.0 | Light, 2 |

## Corrected after the citation audit

Each point was checked again at its source. No correction was rejected.

- **Wrong citations fixed:** source lines in findings 5, 6 and 9; the friction sentence in 8, now marked as our reasoning; the INA240 folder in [SOURCES](SOURCES.md).
- **Conditions added:** findings 1, 2, 4, 7 and 10, and three rows of SOURCES.
- **Links:** both Honeywell sheets now point to the maker, not resellers.
- **Second reviews applied:** new title, six standing changes, four fallen ones, cards A and C.
- **Removed for length:** the row on fast noise, and the list of changes after the first review. That review is in [REVIEW](REVIEW.md).
- **Confidential sources:** a search of this folder and of the local sheets it cites found none.
