# Citation audit, sensing: the figures match their sources; five citations need new wording

*Reading only, 2026-12-23. Nothing was run or measured. Audited: [REPORT](../sensing/REPORT.md) and [SOURCES](../sensing/SOURCES.md).*

**Every published figure I could open is in its source. No data sheet I searched is marked confidential.** Five citations are wrong: two point to a line that does not show the claim, one omits a line and a condition, one adds a claim its paper does not make, and one gives the wrong folder. Eight more are right but leave out a condition that matters.

## Score

| Checked | Right | of which need a condition | Wrong | Could not open |
|---:|---:|---:|---:|---:|
| 80 | 73 | 8 | 5 | 2 |

One row below is one citation. "Wrong" means the source or line given does not support the sentence as written.

**How each was read.** *Text*: I read or searched the document's own text or code. *Extract*: a tool answered questions about the page, so a person should check the figure before building on it.

**What this does not cover.** I did not audit the longer pages (noise, fingers, tactile, reviews) line by line. I did not redo any simulation. "Right" means the source says it, not that it is true for our finger.

## Replace these (wrong)

**W1. Finding 5, source line.** `topics/FINGERS.md:9` gives 0.70 N·m only. The 35 mm finger is on line 26.
> Source: FSS sheet, Table 1, note 10; `topics/FINGERS.md:9` (0.70 N·m) and `topics/FINGERS.md:26` (35 mm).

**W2. Finding 6, source line.** `finger.c:99` shows that the model reads a sideways force. It does not show two buttons. That is in `topics/FINGERS.md:114`, which also says nobody has shown it works.
> **6. The quoted price buys one button; the tip we simulated needs a sideways reading, which we priced as two.** Source: `studies/forcesensor/prices.csv`; `studies/fingers/finger.c:99` (sideways reading); `topics/FINGERS.md:114` (two buttons, a design assumption nobody has shown to work).

**W3. Finding 8, last sentence of the value.** The paper blames geometry: near a straight finger, little of the force reaches the joint torque. It does not say friction error grows there, or that firmware can correct it. Both are our reasoning.
> Value: 12.3 N applied for about 3.1 N wanted, at 15°. A fingertip sensor stayed within ±0.2 N at all angles from 15° to 60°. The authors blame geometry. *Our reasoning, not theirs:* firmware could correct the geometry, but any friction error would be magnified there too.

**W4. Finding 9, source line and the 6.6 N.** The spread of 1.1 to 1.3 that gives 1.43–1.69 is on line 99, not 149–150. The 6.6 N includes the model's own 30% spare. The bare need is 0.36 × 9.81 ÷ 2 ÷ 0.35 = 5.0 N.
> It also raises friction when the first grip would exceed 5 N. Without that, 0.36 kg at friction 0.35 needs 5.0 N just to hold, or 6.6 N with the model's 30% spare. That is at or beyond the button's 5 N range. Source: `studies/fingers/model.py:99,149-150`; `studies/fingers/results.json`.

**W5. SOURCES, INA240 row.** The local copy is not in `docs/datasheets/library/`.
> [TI INA240](https://www.ti.com/lit/ds/symlink/ina240.pdf) SBOS662C, local `docs/datasheets/ina240.pdf` (not in `library/`)

## Add these conditions (right, but incomplete)

**C1. Finding 2.** According to PubMed, the 2016 paper ([DOI](https://doi.org/10.1109/icra.2016.7487605)) says a smoothing filter was applied to the sensor readings. It does not say whether Table I is before or after it. The 2017 paper ([DOI](https://doi.org/10.1109/LRA.2017.2666420)) calls the error spikes that filter out easily.
> Add: "The authors describe the error as spikes that are easily filtered. They do not say whether the table is before or after their own smoothing. So 50 mN is not shown to be steady sensor noise."

**C2. Finding 4, first source.** The authors say their signal should not be treated as a force estimate.
> Add: "The authors of the first paper warn against using the signal as an explicit force estimate."

**C3. Finding 4, third source.** The 4.2 N is a mean error, on a different gripper. The 0.10 and 0.17 N are RMS.
> "On another gripper, a plain straight-line fit missed by 4.2 N on average (three recordings kept out of the fit)."

**C4. Finding 7.** The error is an average over three axes, not the size of the whole force error. The round part was the test plate; the fingertip was curved.
> Value: 0.46 N without it; 0.12 and 0.06 N with it, pressing the same round test plate, 100 updates a second. Each figure is the mean of the errors on three axes.

**C5. Finding 10.** The ±8% holds only from 20% to 80% of range, at 5 V. The ±2% includes hysteresis, so it cannot be compared directly with the FSS's ±0.2%.
> Accuracy ±2% typical is 100 mN and includes hysteresis, unlike the FSS figure. Total error ±8% is 400 mN, stated only from 1 to 4 N, at 5 V.

**C6. SOURCES, TF-Gripper row.** The 19% came from a calibration made only while loading. The authors then calibrated both ways, and the mean came within 7%.
> 0.45 N floor; 19% low on release with loading-only calibration, within 7% after calibrating both ways

**C7. SOURCES, moteus 2023 blog row.** The post shows two boards, the r4.11 and the n1, and gives no RMS figure in words.
> r4.11 and n1 noise shape, from plots only; sampling twice per cycle (2026 post)

**C8. SOURCES, arXiv 2409.05751 row.** The boards were moteus n1.
> 10 mΩ resistors fitted to moteus n1 boards in place of 0.5 mΩ; no noise result

## Better links

Both Honeywell sheets are cited from resellers. Honeywell serves them itself, and both links opened today. Every figure the report uses is the same.

- FSS: [maker's sheet](https://prod-edam.honeywell.com/content/dam/honeywell-edam/sps/siot/en-us/products/sensors/force-sensors/fss-series/documents/sps-siot-force-sensors-fss-product-sheet-080809-2-en-ciid-50137.pdf)
- FMA: [maker's sheet, Issue D](https://prod-edam.honeywell.com/content/dam/honeywell-edam/sps/siot/en-us/products/sensors/force-sensors/microforce-fma-series/documents/hon-ia-hss-force-fma-series-datasheet-32347833-ciid-181799.pdf), newer than the Issue B cited

**One condition for the design page.** The FSS figures hold at 10 V, and the sheet's supply range starts at 3.3 V. `topics/FORCESENSOR.md:127` plans 2.8 V. The report should say so in finding 1.

## Every citation

Paths starting `studies/` or `vendor/` are under `independent/commercial/`.

### In the report

| # | Citation | Claim checked | Read | Result |
|---:|---|---|---|---|
| 1 | Honeywell FSS, Table 1, note 9 (finding 1) | ±0.2%, ±0.5%, ±5%, typical, 10 V, one direction; no hysteresis figure | Text | Right |
| 2 | `studies/fingers/model.py:97,107` (1) | ±2 mN zero error, 2 mN noise | Text | Right |
| 3 | Li and others 2016, Table I, via PubMed, [DOI](https://doi.org/10.1109/icra.2016.7487605) (2) | 0.0501 and 0.0527 N; peaks 0.5058 and 0.6012 N; FSS015 | Text | Right, add C1 |
| 4 | [noise](../sensing/noise.md) (3) | 2–11 mA at gain 40, 3–16 mA at gain 20 | Text | Right |
| 5 | `topics/FIRSTJOINT.md:51-53` (3) | 5.4 and 2.7 mA | Text | Right |
| 6 | `RECOMMENDATION.md:31` (3) | Row on the fingertip drive | Text | Right |
| 7 | [arXiv 2607.03529](https://arxiv.org/html/2607.03529), Figure 3 (4) | 10.09 g = 0.099 N; 17.75 g = 0.174 N; RMS; no range or split | Extract | Right, add C2 |
| 8 | Li and Hannaford 2017, Table II, via PubMed, [DOI](https://doi.org/10.1109/LRA.2017.2666420) (4) | 0.07 N mean, 0.10–0.11 N spread; √(0.07² + 0.10²) = 0.12 N; reference FSS015 | Text | Right |
| 9 | [arXiv 2610.04741](https://arxiv.org/html/2610.04741), Figure 4 (4) | 4.20 N, straight-line fit | Extract | Right, add C3 |
| 10 | Honeywell FSS, Table 1, note 10 (5) | 15 N for the 5 N part | Text | Right |
| 11 | `topics/FINGERS.md:9` (5) | 0.70 N·m and 35 mm | Text | **Wrong**, W1 |
| 12 | `studies/forcesensor/prices.csv` (6) | Sums of $193.30 and $230.16 | Text | Right |
| 13 | `studies/fingers/finger.c:99` (6) | Simulated tip has two buttons | Text | **Wrong**, W2 |
| 14 | `RECOMMENDATION.md:70` (6) | $111–130; one button is $111.23 | Text | Right |
| 15 | [arXiv 2411.13335](https://arxiv.org/html/2411.13335), Table III (7) | 0.46; 0.12 and 0.06 N; 100 Hz | Extract | Right, add C4 |
| 16 | `topics/FINGERS.md:134` (7) | Cites the same paper | Text | Right |
| 17 | [ARISTO](https://arxiv.org/pdf/2605.30508), B.2, Figure 7 (8) | 12.3 N for 3.1 N at 15°, ±0.2 N: right. Friction sentence: not there | Text | **Wrong**, W3 |
| 18 | `studies/fingers/model.py:149-150` (9) | 1.82, 1.43–1.69, 6.6 N | Text | **Wrong**, W4 |
| 19 | `studies/fingers/results.json` (9) | 127 of 128 | Text | Right |
| 20 | Honeywell FMA Issue B, Table 2 (10) | 0.42 and 0.84 ms; ±2%; ±8% | Text | Right, add C5 |
| 21 | `topics/QUIETHW.md:214` | $111 to $130 | Text | Right |
| 22 | `topics/FORCESENSOR.md:84` | Row says 1.0 gf | Text | Right |
| 23 | `topics/FORCESENSOR.md:24` | 5 N button, no 15 N limit | Text | Right |
| 24 | `topics/FORCESENSOR.md:90` | 0.145 gf | Text | Right |
| 25 | `topics/QUIETHW.md:51`, `studies/tasks/tasks.py:22-23` | 22 of 24; 0.1 mN·m peak = 0.07 RMS, the least of four motors | Text | Right |
| 26 | `EVIDENCE-DRIVES.md:30` | 0.36 A listed as measured | Text | Right |
| 27 | `topics/FIRSTJOINT.md:97` | 9.7 and 5; √(15,000 ÷ 300) = 7.1 | Text | Right |
| 28 | `topics/SHOWDOWN.md:157` (not named in the report) | Count what lies below 300 Hz | Text | Right |

### Data sheets and product pages in SOURCES

| # | Citation | Claim checked | Read | Result |
|---:|---|---|---|---|
| 29 | Honeywell line guide, page 1 | FSG 0.0098 N; none for FSS | Text | Right |
| 30 | [Honeywell FSG 50090349](https://docs.rs-online.com/63a5/A700000015857014.pdf), Table 1 | Exists; ±0.2% repeatability | Text | Right |
| 31 | [Mitsumi MMS101 v7.2](https://pr.minebeamitsumi.com/6axisforce/download/MMS101BXXA_DATASHEET_Ver.7.2_EN.pdf) | 0.02 and 0.03 N typical, 0.04 and 0.06 maximum | Text | Right |
| 32 | [TI DRV8323](https://www.ti.com/lit/ds/symlink/drv8323.pdf) SLVSDJ3D, pages 16–17 | 10 µV/°C typical; no amplifier noise figure | Text | Right |
| 33 | [TI INA240](https://www.ti.com/lit/ds/symlink/ina240.pdf) SBOS662C | 40 nV/√Hz and 0.25 µV/°C maximum: right. Folder: wrong | Text | **Wrong**, W5 |
| 34 | [TI TLV9062](https://www.ti.com/lit/ds/symlink/tlv9062.pdf) SBOS839N, 6.10 | 0.53 µV/°C typical; noise rows present | Text | Right |
| 35 | [ST STM32G474](https://www.st.com/resource/en/datasheet/stm32g474re.pdf) DS12288 Rev 6 | Table 80: 250 and 90 nV/√Hz; Figure 34 on page 167. Plot not re-read | Text | Right |
| 36 | [SingleTact S8-1N](https://singletact.com/micro-force-sensors/standard-sensors/p/s8-1n) | 2% in 1 min, 4% in 10 min, at half load | Extract | Right |
| 37 | [Interlink FSR 400](https://interlinkelectronics.com/fsr-400-series) | 0.2–20 N; under 5% per tenfold time | Extract | Right |
| 38 | [XELA brochure](https://www.worldrobotconference.com/profile/robot/download/2026/07/27/20260727141431000025_20260727141431A586.pdf) | 0.1 gf, a claim | Text | Right |

### Papers in SOURCES not already listed

| # | Citation | Claim checked | Read | Result |
|---:|---|---|---|---|
| 39 | Abeywardena and others 2019, 4.1, via PubMed, [DOI](https://doi.org/10.3389/frobt.2019.00056) | 0.12 to 0.39 N mean errors | Text | Right |
| 40 | ARISTO, B.1, Figure 6 | Stiction hides contact at 0.05 rad/s | Text | Right |
| 41 | [TF-Gripper](https://arxiv.org/html/2602.10013), III-A, Table IV | 0.45 N; 19% | Extract | Right, add C6 |
| 42 | [DexHand 021](https://arxiv.org/html/2511.03481), IV-C | 0.15 and 0.192 N; text conflicts with itself | Extract | Right |
| 43 | [arXiv 2603.00913](https://arxiv.org/html/2603.00913), Figure 3 | 0.69 N mean error | Extract | Right |
| 44 | [arXiv 2609.29031](https://arxiv.org/html/2609.29031), Table I | 0.450 against 0.326 N·m/A, 38% above | Extract | Right |
| 45 | [Piccoli and Yim](https://www.modlabupenn.org/wp-content/uploads/piccoli_matthew_anticogging_torque_ripple_suppression_modeling_and_parameter_selection.pdf), Table 1 | 0.10, 0.13, 0.07 and 0.60 mN·m RMS left | Text | Right |
| 46 | [arXiv 2510.10843](https://arxiv.org/html/2510.10843), V-B, Figure 7 | 0.032 against 0.164 N·m RMS | Extract | Right |
| 47 | [JPL comparison](https://www-robotics.jpl.nasa.gov/media/documents/A%20Comparison%20of%20Force%20Sensing%20Techniques%20for%20Planetary%20Manipulation(ver.6).pdf), section 3 | Current stops tracking load on release | Text | Right |
| 48 | [arXiv 2402.06018](https://arxiv.org/html/2402.06018v1), III | 0.08 N steps, no accuracy given | Extract | Right |
| 49 | [DDHand](https://par.nsf.gov//servlets/purl/10105126) | No force error found by text search | Text | Right |
| 50 | [arXiv 2405.18730](https://arxiv.org/html/2405.18730v1) | No force error; a stiffness check only | Extract | Right |
| 51 | [arXiv 2608.09198](https://arxiv.org/pdf/2608.09198) | No force error; estimation left to future work | Text | Right |
| 52 | [Digit 360](https://ar5iv.labs.arxiv.org/html/2411.02479), 5.11, Table 3 | 1.01 to 1.41 mN, to 200 mN, random 70/30 split | Extract | Right |
| 53 | Melexis authors 2023, 3.1, via PubMed, [DOI](https://doi.org/10.3390/s23063031) | 0.75 mN; about 300 mN; 1% from the reference load cell | Text | Right |
| 54 | [FORTE](https://arxiv.org/html/2506.18960v3) | 285 of 310; 0.187 N; 0.25 N; 20 Hz is the arm | Extract | Right |
| 55 | [Slip hand](https://arxiv.org/html/2602.16127v1), V-A, Figure 3 | 185 ms follows a preset grip | Extract | Right |
| 56 | [Berry gripper](https://arxiv.org/abs/2103.04270), abstract | 0.046 N; down to 0.5 N | Extract | Right |
| 57 | [MagOne](https://eprints.whiterose.ac.uk/104227/1/sensors-16-01356-v2.pdf), abstract, page 15 | Up to 20 mN from the Earth's field; 1.42 mN calculated | Text | Right |
| 58 | [Tomo and others](https://pmc.ncbi.nlm.nih.gov/articles/PMC4851005), 5.1 | About 120 g left after heat compensation | Extract | Right |
| 59 | [ReSkin](https://arxiv.org/pdf/2111.00071) | √0.003 = 0.055 N; √0.268 = 0.52 N | Text | Right |
| 60 | [AnySkin](https://arxiv.org/html/2409.08276v2) | 92% slip detection; no force error | Extract | Right |
| 61 | [eFlesh](https://arxiv.org/html/2506.09994v1) | 0.27 and 0.12 N; 95% | Extract | Right |
| 62 | [CoinFT](https://arxiv.org/html/2503.19225v3) | 0.04–0.05 N below 5 N; 20 mN detectable | Extract | Right |
| 63 | [MIT fingertip](https://ar5iv.labs.arxiv.org/html/2209.11368) | 1.72 and 1.43 N RMS | Extract | Right |
| 64 | [arXiv 2510.05382](https://arxiv.org/html/2510.05382) | 0.07 N mean error per axis, 0–5 N | Extract | Right |
| 65 | [arXiv 2612.06487](https://arxiv.org/html/2612.06487) | 0.87 then 0.39 N | Extract | Right |
| 66 | [arXiv 2004.01269](https://ar5iv.labs.arxiv.org/html/2004.01269), IV-a | ±5 g, from a video description | Extract | Right |
| 67 | [Per-finger slip control](https://pmc.ncbi.nlm.nih.gov/articles/PMC12926654/), Table 4 | 0.02 to 0.30 s | Extract | Right |

### Code, forums and blogs in SOURCES

| # | Citation | Claim checked | Read | Result |
|---:|---|---|---|---|
| 68 | `vendor/moteus/fw/test/simulation_fixture.h:195-201` at `dfd74db` | 0.62 A sum ÷ √3 = 0.36 A | Text | Right |
| 69 | `vendor/moteus/fw/bldc_servo.cc:1087-1115` | Zero set from an average | Text | Right |
| 70 | `vendor/moteus/lib/python/moteus/moteus_tool.py:2054-2123` | `noise=` is a spread of current size, from 0.01 V | Text | Right |
| 71 | `vendor/ODrive/Firmware/MotorControl/motor.cpp:667-684` | Zero tracked by a running filter | Text | Right |
| 72 | ODrive forum [6778](https://discourse.odriverobotics.com/t/information-on-the-current-control-loop-structure/6778), posts 2 and 11 | About 0.5 A (post 2); 0.25 A RMS at 8 kHz (post 11) | Extract | Right |
| 73 | ODrive forum [1227](https://discourse.odriverobotics.com/t/low-current-mode/1227) | 50–100 mA RMS | Extract | Right |
| 74 | moteus blog [2023](https://blog.mjbots.com/2023/07/24/stm32g4-adc-performance-part-2/) | Noise shape near code 2048 | Extract | Right, add C7 |
| 75 | moteus blog [2026](https://blog.mjbots.com/2026/01/29/moteus-hardware-adc-triggering/) | Two samples per cycle, then back to one | Extract | Right |
| 76 | [arXiv 2409.05751](https://ar5iv.labs.arxiv.org/html/2409.05751), IV.B | 10 mΩ fitted, no noise result | Extract | Right, add C8 |
| 77 | `studies/tasks/tasks.py:23,192`, `studies/tasks/law.hpp:21,69` | Leftover ripple; slip grip and friction | Text | Right |
| 78 | `studies/showdown/show.py:65` | Stair levels 0.05, 0.1, 0.3 and 1 N | Text | Right |

### Could not open

| # | Citation | What happened | Result |
|---:|---|---|---|
| 79 | Octopart price, $82.07, behind `prices.csv` | Access refused | **Could not open** |
| 80 | DigiKey price, $100.50, behind `prices.csv` | Connection timed out | **Could not open** |

The file itself marks both prices as search summaries, and the report says so. Treat $193–230 as unconfirmed.

SOURCES also lists items its authors could not open. The report uses no figure from them, so I did not score them. The two surgical paper DOIs lead to the publisher, and arXiv 2610.36539 exists and matches its description.

## Other checks

- **Quotes:** none from an outside source is 15 words or longer.
- **Confidential marks:** a text search of the eight local sheets checked and the FSG sheet found none.
- **Private details:** no names of the owner and no home paths in either page.
- **PubMed:** four papers were read through PubMed and carry their DOI links above.
