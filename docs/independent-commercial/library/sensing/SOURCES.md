# Sources for current sensing and gentle fingers

All sources were read on 2026-12-23. This page supports [REPORT](REPORT.md).

**How to read "opened":**
- **Repair**: the author of the report opened it again. **Review**: the reviewer opened it. **Research**: only the first researchers did.
- *Text* means the document's own text was searched or read. *Extract* means a tool answered questions about the page, so check a number before building on it.
- *Abstract* means nothing more was read.

Local sheets are in `docs/datasheets/library/`, outside Git, unless a row says otherwise.

## Data sheets

| Source | Where | Supports | Opened | Evidence type |
|---|---|---|---|---|
| [Honeywell FSS Series](https://prod-edam.honeywell.com/content/dam/honeywell-edam/sps/siot/en-us/products/sensors/force-sensors/fss-series/documents/sps-siot-force-sensors-fss-product-sheet-080809-2-en-ciid-50137.pdf), 080809-2-EN, local `honeywell_fss_current_2025.pdf` | Page 2, Table 1, notes 4 to 10 | Repeatability, linearity, gain shift, 15 N overforce (report 1, 5) | Repair, text | Maker's specification, typical values |
| Honeywell force sensor line guide, local `honeywell_fss_line_guide.pdf` | Page 1 | FSG resolution 0.0098 N; none given for FSS | Repair, text search | Maker's specification |
| [Honeywell FSG sheet 50090349](https://docs.rs-online.com/63a5/A700000015857014.pdf) | Table 1 | Comparison only | Research | Maker's specification |
| [Honeywell FMA Series, Issue D](https://prod-edam.honeywell.com/content/dam/honeywell-edam/sps/siot/en-us/products/sensors/force-sensors/microforce-fma-series/documents/hon-ia-hss-force-fma-series-datasheet-32347833-ciid-181799.pdf), local `honeywell_fma_current_2025.pdf` | Page 2, Table 2, notes 6 to 8 | Response time, accuracy, total error (report 10) | Repair, text | Maker's specification |
| [Mitsumi MMS101 v7.2](https://pr.minebeamitsumi.com/6axisforce/download/MMS101BXXA_DATASHEET_Ver.7.2_EN.pdf), local `minebea_mms101.pdf` | Characteristics table | 0.02 to 0.03 N RMS typical, 0.04 to 0.06 maximum | Repair, text search | Maker's specification |
| [TI DRV8323](https://www.ti.com/lit/ds/symlink/drv8323.pdf) SLVSDJ3D, local `drv8323.pdf` | Section 7.5, pages 16 and 17 | Drift 10 µV/°C typical; no amplifier noise figure (report 3) | Repair, text search; review | Maker's specification |
| [TI INA240](https://www.ti.com/lit/ds/symlink/ina240.pdf) SBOS662C, local `docs/datasheets/ina240.pdf` (not in `library/`) | Noise and drift rows, figures 7-18 and 7-19 | Quiet stand-in amplifier | Research | Maker's specification |
| [TI TLV9062](https://www.ti.com/lit/ds/symlink/tlv9062.pdf) SBOS839N, local `tlv9062.pdf` | Section 6.10 | Ordinary stand-in amplifier | Research | Maker's specification |
| [ST STM32G474](https://www.st.com/resource/en/datasheet/stm32g474re.pdf) DS12288 Rev 6 | Table 80, figure 34 | Noisy stand-in amplifier; read from a plot | Review and research | Maker's specification |
| [SingleTact S8-1N](https://singletact.com/micro-force-sensors/standard-sensors/p/s8-1n) | Product page | Drift under load | Research | Maker's specification |
| [Interlink FSR 400](https://interlinkelectronics.com/fsr-400-series) | Product page | Range and drift | Research | Maker's specification |
| [XELA brochure](https://www.worldrobotconference.com/profile/robot/download/2026/07/27/20260727141431000025_20260727141431A586.pdf) | Feature pages | Claimed resolution | Research | Vendor claim |

## Papers on force from motor current

| Source | Where | Supports | Opened | Evidence type |
|---|---|---|---|---|
| Current as Touch, [arXiv 2607.03529](https://arxiv.org/html/2607.03529) | Figure 3, Table 1 | 10.09 g and 17.75 g; "Deformed" cups (report 4) | Repair, extract | Measured |
| Li and Hannaford 2017, via PubMed, [DOI](https://doi.org/10.1109/LRA.2017.2666420) | Tables I and II, section IV | 0.07 N mean error; reference was the FSS015 (report 4) | Repair, text | Measured |
| Li and others 2016, via PubMed, [DOI](https://doi.org/10.1109/icra.2016.7487605) | Section IV, Tables I and II | Button scatter in free air; smoothing not clearly stated (report 2). The 2017 paper's Table I repeats these figures, so they count once | Repair, text | Measured |
| Abeywardena and others 2019, via PubMed, [DOI](https://doi.org/10.3389/frobt.2019.00056) | Section 4.1 | 0.12 to 0.39 N mean errors, surgical forceps | Review; repair saw the abstract only | Measured |
| [arXiv 2610.04741](https://arxiv.org/html/2610.04741) | Sections IV-B and V-A, Figure 4 | 4.20 N mean error with a straight-line fit (report 4) | Review and research, extract | Measured |
| ARISTO Hand, [arXiv 2605.30508](https://arxiv.org/pdf/2605.30508) | Sections B.1 and B.2, Figures 4, 6 and 7 | Hidden light contact; straight-finger error (report 8) | Review and research, text | Measured |
| TF-Gripper, [arXiv 2602.10013](https://arxiv.org/html/2602.10013) | Section III-A, Table IV | 0.45 N floor; 19% low on release with loading-only calibration, within 7% after calibrating both ways | Review and research, extract | Measured |
| DexHand 021, [arXiv 2511.03481](https://arxiv.org/html/2511.03481) | Sections III-A and IV-C | 0.15 to 0.19 N mean error; figures conflict | Review and research, extract | Measured |
| [arXiv 2603.00913](https://arxiv.org/html/2603.00913) | Section IV-B, Figure 3 | 0.69 N error on a small robot | Review and research, extract | Measured |
| [arXiv 2609.29031](https://arxiv.org/html/2609.29031) | Section II-B, Table I | Gimbal motor constants; causes offered | Repair, extract | Measured |
| Piccoli and Yim, [author copy](https://www.modlabupenn.org/wp-content/uploads/piccoli_matthew_anticogging_torque_ripple_suppression_modeling_and_parameter_selection.pdf) | Table 1 | Ripple left in four motors | Review and research, text | Measured |
| [arXiv 2510.10843](https://arxiv.org/html/2510.10843) | Section V-B, Figure 7 | Strain gauge against current at a joint | Review and research, extract | Measured |
| [JPL force sensing comparison](https://www-robotics.jpl.nasa.gov/media/documents/A%20Comparison%20of%20Force%20Sensing%20Techniques%20for%20Planetary%20Manipulation(ver.6).pdf) | Section 3 | Current misleads when load is released | Research, text | Measured |
| [arXiv 2402.06018](https://arxiv.org/html/2402.06018v1) | Section III | Command steps are not accuracy | Research, extract | Measured |
| [DDHand](https://par.nsf.gov//servlets/purl/10105126), [2405.18730](https://arxiv.org/html/2405.18730v1), [2608.09198](https://arxiv.org/pdf/2608.09198) | Searched for force error | None given | Research | Author's specification |

## Papers on fingertip sensors and grasping

| Source | Where | Supports | Opened | Evidence type |
|---|---|---|---|---|
| Allegro hand force control, [arXiv 2411.13335](https://arxiv.org/html/2411.13335) | Table III | 0.46 against 0.12 and 0.06 N, mean over three axes (report 7) | Repair, extract; research, text | Measured |
| Digit 360, [arXiv 2411.02479](https://ar5iv.labs.arxiv.org/html/2411.02479) | Section 3, section 5.11, Table 3 | 1.01 to 1.41 mN median error up to 200 mN, on an indenter; random 70/30 split | Repair, extract | Measured |
| Melexis authors 2023, via PubMed, [DOI](https://doi.org/10.3390/s23063031) | Section 3.1, Figure 9, Table 1 | 0.75 mN noise; about 300 mN shared-calibration error; the 1% figure comes from a reference load cell | Repair, text | Measured by the maker's staff |
| FORTE, [arXiv 2506.18960v3](https://arxiv.org/html/2506.18960v3) | Sensing, slip and grasp sections | 285 of 310 grasps; 0.187 N RMS. The 0.25 N is the first grip after contact; 20 Hz is the arm's command rate | Repair, extract | Measured |
| Slip hand, [arXiv 2602.16127](https://arxiv.org/html/2602.16127v1) | Sections IV-D, V-A and V-B, Figure 3 | Grip in the controlled trials was preset, so 185 ms is not a reaction time | Repair, extract | Measured |
| Berry gripper, [arXiv 2103.04270](https://arxiv.org/abs/2103.04270) | Abstract | 0.046 N mean error; forces down to 0.5 N | Repair, abstract | Measured |
| MagOne 2016, [paper](https://eprints.whiterose.ac.uk/104227/1/sensors-16-01356-v2.pdf) | Abstract, page 15 | 20 mN from turning over; calculated resolution | Review and research, text | Authors' estimate |
| [Tomo and others 2016](https://pmc.ncbi.nlm.nih.gov/articles/PMC4851005) | Section 5.1 | Leftover error of a magnetic skin | Research | Measured |
| [ReSkin](https://arxiv.org/pdf/2111.00071) | Accuracy sections | 0.055 N on shuffled data; about 0.5 N on a harder test | Review, text | Measured |
| [AnySkin](https://arxiv.org/html/2409.08276v2), [eFlesh](https://arxiv.org/html/2506.09994v1), [CoinFT](https://arxiv.org/html/2503.19225v3) | See [tactile](tactile.md) | Slip detection, open sensor errors | Research, extract | Measured |
| [MIT pressure fingertip](https://ar5iv.labs.arxiv.org/html/2209.11368) | Tables I and II | 1.4 to 1.7 N RMS | Review and research, extract | Measured |
| [2510.05382](https://arxiv.org/html/2510.05382), [2612.06487](https://arxiv.org/html/2612.06487) | Section IV | 0.07 N; 0.87 then 0.39 N | Review and research, extract | Measured |
| [2004.01269](https://ar5iv.labs.arxiv.org/html/2004.01269) | Section IV-a | ±5 g push-back, from a video description | Review and research, extract | Low-grade report |
| [Per-finger slip control](https://pmc.ncbi.nlm.nih.gov/articles/PMC12926654/) | Reaction times | 0.02 to 0.30 s | Research | Measured |

## Drive noise: forums, blogs and source code

| Source | Where | Supports | Opened | Evidence type |
|---|---|---|---|---|
| moteus at `dfd74db` | `fw/test/simulation_fixture.h:195-201` | x1 noise: 0.62 A sum, 0.36 A per phase | Repair, text | Code reading of a maker's measurement |
| moteus at `dfd74db` | `fw/bldc_servo.cc:1087-1115` | Zero set once, from an average of samples | Repair, text | Code reading |
| moteus at `dfd74db` | `lib/python/moteus/moteus_tool.py:2054-2123` | `noise=` is the spread of current magnitude, from 0.01 V up | Repair, text | Code reading |
| ODrive open firmware | `Firmware/MotorControl/motor.cpp:667-684` | Zero tracked while running | Repair, text | Code reading |
| ODrive forum [6778](https://discourse.odriverobotics.com/t/information-on-the-current-control-loop-structure/6778), [1227](https://discourse.odriverobotics.com/t/low-current-mode/1227) and others in [noise](noise.md) | Posts | 0.25 A; 50 to 100 mA; about 0.5 A from another poster | Review and research, extract | Vendor claim, user report |
| moteus blog, [2023](https://blog.mjbots.com/2023/07/24/stm32g4-adc-performance-part-2/) and [2026](https://blog.mjbots.com/2026/01/29/moteus-hardware-adc-triggering/) | Text | r4.11 and n1 noise shape, from plots only (2023 post); sampling twice per cycle (2026 post) | Research; review read the 2026 post | Maker's measurement |
| [arXiv 2409.05751](https://ar5iv.labs.arxiv.org/html/2409.05751) | Section IV.B | 10 mΩ resistors fitted to moteus n1 boards in place of 0.5 mΩ; no noise result | Review and research | Design choice |

## Our own files

| File, from `independent/commercial/` | Supports | Opened | Evidence type |
|---|---|---|---|
| `studies/fingers/model.py:97,107` | Sensor errors used in the finger model | Repair | Code reading |
| `studies/fingers/model.py:99,149-150`, `studies/fingers/results.json` | Firm grip exceeds the need by design; 127 of 128 | Repair | Code reading, our simulation |
| `studies/fingers/finger.c:96-103` | Slip reflex reads sideways force and caps grip at 7 N | Repair | Code reading |
| `studies/tasks/tasks.py:23,192`, `studies/tasks/law.hpp:21,69` | Leftover ripple; slip test grip and friction | Repair | Code reading |
| `studies/showdown/show.py:65` | Stair levels and tolerances | Repair | Code reading |
| `studies/forcesensor/prices.csv` | Fingertip price | Repair | Shop pages, search summaries, one guess |

Project pages checked again before the contradictions were written: `RECOMMENDATION.md`, `EVIDENCE-DRIVES.md`, and `topics/` SHOWDOWN, QUIETHW, FINGERS, FORCESENSOR, FIRSTJOINT, TORQUECELL and ROBOTS.

## Not opened

- TI forum thread on DRV8323 amplifier noise: access refused. What TI says there is **unverified**.
- Melexis MLX90900 pages: access refused. Its figures are **unverified**.
- A 2026 paper on tactile retargeting for hands, [arXiv 2610.36539](https://arxiv.org/pdf/2610.36539): too large to fetch. It may hold a fingertip force error.
- Two surgical grasper papers without open full text: [DOI](https://doi.org/10.1115/1.4032591), [DOI](https://doi.org/10.1115/1.4031282).
- Subscription papers were not tried.
