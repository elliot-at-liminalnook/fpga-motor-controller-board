# Gentle fingers: low sensor noise is easy to buy, trustworthy absolute force is not

*Desk research, 2026-12-23. Nothing was bought or measured. Project numbers are simulation or estimates.*

## The answer

**1. No custom motor drive is needed to start on gentle grasping. A fingertip sensor test is.** Published servo grippers with soft fingertip sensors already handle raspberries, crisps and tofu (findings 1 and 2). One reports a force error near 0.2 N.

**2. For the fast force loop we simulated, the Honeywell FSS005 button is still the best-documented part we found.** It answers in 0.1 ms typically. Most of the soft skins below deliver 50 to 500 readings a second, too slow for a 0.25 ms loop.

**3. But its maker does not promise the finest forces our tests ask for.** Its repeatability is ±0.2% of span, which is 10 mN, or about 1 gram-force. Our "Touch" test allows ±4.9 mN and our "Fragile" test ±10 mN. Our finger simulation gave the sensor smaller errors than that (finding 5).

**4. Low noise is not accuracy.** Melexis measured 0.75 mN of noise on its own fingertip sensor, and about 300 mN of calibration error on the same design (finding 6). A better drive cannot remove an error that is in the sensor.

**What would settle it:**

- Test the padded sensor on a bench with weights and no motor (card 1). It needs one sensor and its converter, not a drive.
- Decide whether one-gram force steps are a real need. They are the first job a noisy drive loses in our own table. Without them the limit on the bought drive's noise looks looser (finding 12).

## What it would change in our design

| Now | Suggested | Why |
|---|---|---|
| One FSS005 per fingertip, about $111–130 | Say which one is meant: one button (normal force only), or the two-button, two-direction tip that was simulated, $194 plus a $26 helper | Finding 7 |
| No limit on fingertip force stated beside the sensor | Add a mechanical stop, or cap the torque, below 15 N at the sensor | Finding 4 |
| Zero the sensor before each touch | Keep that, and also treat long holds as unproven | Findings 5, 8 |
| Slip caught by the fast loop | First try a firmer grip on objects that can take it. Add a slip skin only for those that cannot | Findings 10, 11 |
| Drive noise first, sensor later | Sensor bench test first. It is cheaper, and a bad result there makes the drive question less urgent | Findings 5, 12 |

**A two-layer fingertip is worth sketching:** a stiff, fast button under a soft pad for force, and a slower magnetic skin for slip. This is our proposal. We found no published test of that pair.

## Terms

- **mN**: one thousandth of a newton. One gram-force (gf) is 9.81 mN.
- **Noise**: fast random jitter in the reading. **Drift**: slow wandering, mostly from heat.
- **Hysteresis**: reading differently on the way up and on the way down.
- **Creep**: a reading that keeps moving under a steady load, because rubber relaxes.
- **Span**: the whole output range. A percentage of span hurts small forces most.
- **RMSE**: the typical size of the error against a reference sensor.
- **Shear**: sideways force. Slip shows up there first.
- **Magnetic skin**: rubber with magnets or magnetic powder in it, above chips that read the field.
- **Helper**: the small processor board that reads the fingertip and commands the drive.

## The sensors compared

Maker's figures unless marked. "Not stated" means not in what we read.

| Sensor | Small-force figure | Larger errors | Speed | Shear | Wiring | Price seen |
|---|---|---|---|---|---|---|
| Honeywell FSS005, 5 N | noise not stated | repeatability 10 mN; gain up to 5% over 25 °C | 0.1 ms typical, 0.5 ms max rise | no | 4 wires, millivolts | $82–100 (project price list) |
| Honeywell FMA, 5 N, digital | 12-bit output | accuracy ±2% of span typical, total ±8% ([sheet](SOURCES.md), read later) | 0.42 ms typical, 0.84 ms max | no | I2C or SPI | about $25 (s) |
| SingleTact S8-1N, 1 N | below 2 mN | hysteresis below 4%; drift 2% in 1 min, 4% in 10 min | above 120 Hz | no | I2C or analog | $37.50, electronics not priced |
| Interlink FSR 400 | starts at 0.2 N | drift below 5% per tenfold time | not stated | no | 2 wires | not checked |
| Mitsumi MMS101, 40 N | 20–30 mN RMS typical | accuracy ±2 N; hysteresis ±0.4 N | 0.78 ms, up to 2 ms late | yes, six axes | digital | about $1,205 (s) |
| Melexis research sensor, 5 N | 0.75 mN RMS (measured) | about 300 mN RMS calibration error (measured) | 50 Hz over I2C; 5 kHz in a test mode | yes | I2C | research part |
| Melexis MLX90900, 5 N | 10 mN (s) | accuracy 10%, precision 1% of full scale (s) | not stated | yes, 2 N | I2C or SPI (s) | none found |
| CoinFT, open design | 20 mN detectable (measured) | 0.04–0.05 N RMSE below 5 N; below 0.4 N left after heat compensation | 360 Hz | yes, six axes | I2C, serial or USB | $10.93 of parts |
| ReSkin, open design | below 0.1 N is the stated aim | 0.055 N RMSE on shuffled data (our root) | 400 Hz | yes | I2C chips | under $30 |
| eFlesh, open design | 0.04 N for the depth-graded version | 0.27 N normal, 0.12 N shear RMSE | 100 Hz | yes | as AnySkin | magnets under $5; boards extra |
| AnySkin kit | no force error published | skins vary by 10–12% | 100 Hz | yes | small USB board (s) | about $210 (s) |
| XELA uSkin | 0.1 gf resolution (claim) | not stated | 500 Hz on one model | yes | few digital wires | quote only (s) |
| Digit 360, camera | 1.0–1.4 mN median error up to 200 mN (measured) | drift not covered | 240 frames/s; other channels faster | yes | USB 3 | no confirmed price |

(s) = seen only in a search summary. The page itself was not opened, so treat it as unverified.

## Findings

**1. A servo gripper with 0.19 N of force error handled fragile things.**
- Value: 91.9% success over 310 grasps. Fragile rigid objects 97.1%, fragile soft objects 100%. Force error 0.187 N RMS over 0–8 N. First contact set at 0.25 N. Force updated at 100 Hz, gripper commanded at 20 Hz.
- Source: FORTE, [arXiv 2506.18960v3](https://arxiv.org/html/2506.18960v3), characterisation and grasp sections.
- Type: measured by its authors. Confidence: high for their gripper, medium for ours.
- Limits: it failed to lift boiled eggs. Heat adds noise to its air channels.
- Affects: `topics/FINGERS.md`, `WHERE-CUSTOM.md`.

**2. Another servo gripper could not go below 0.45 N, because of friction, not sensing.**
- Value: 0.45 to 45 N, two Dynamixel XL430-W250-T motors and a belt, about $150. Mean force error within 7% after two-way calibration. Calibrating only while loading left up to 1.0 N (19%) of hysteresis error at 5 N.
- Source: [arXiv 2602.10013](https://arxiv.org/html/2602.10013).
- Type: measured by its authors. Confidence: medium, one paper.
- Affects: `topics/FINGERS.md`. It supports a low-friction finger for lighter touches. It does not show that the drive must be custom.

**3. A tendon gripper held 0.5 N with 0.046 N mean error and picked berries.**
- Value: 95% harvesting reliability in the field.
- Source: [arXiv 2103.04270](https://arxiv.org/abs/2103.04270), abstract only. The full paper was too large to open.
- Type: measured by its authors. Confidence: medium, because we did not see the method.
- Affects: `topics/FINGERS.md`.

**4. A strong finger can break the recommended sensor.**
- Value: the 5 N FSS005 allows 15 N of overforce. Beyond that, permanent damage is possible.
- By hand: the project's 0.70 N·m peak finger job at 35 mm gives 0.70 / 0.035 = **20 N**. That is 1.3 times the limit. The simulated GL30 finger is also allowed 20 N of effort (`studies/fingers/model.py` line 73).
- Source: Honeywell FSS Series sheet, Table 1 and note 10 ([maker's copy](https://prod-edam.honeywell.com/content/dam/honeywell-edam/sps/siot/en-us/products/sensors/force-sensors/fss-series/documents/sps-siot-force-sensors-fss-product-sheet-080809-2-en-ciid-50137.pdf)).
- Type: maker's specification plus our sum. Confidence: high for the rating. Medium for the risk, since a pad may share the load.
- Affects: `topics/FORCESENSOR.md`, which does not mention this limit.

**5. Our simulated fingertip sensor is better than the sheet promises.**

| Error | In our finger model | FSS005 sheet, turned into force by us |
|---|---:|---:|
| Zero | fixed, within ±2 mN | repeatability ±10 mN; zero shift about 2.8 mN per 10 °C |
| Gain | within ±0.5% | about 2% per 10 °C |
| Hysteresis, creep, warming during a trial | none in the sensor | creep and a figure for pad hysteresis are not in the sheet |

- By hand: 0.2% × 5 N = 10 mN. At 10 V the sheet's 0.5 mV zero shift is 0.5 / 72 mV per N = 6.9 mN over 25 °C, so 2.8 mN per 10 °C.
- Our own stress test already shows what this size costs. With the zero wrong by up to 10 mN, "Fragile" fell from 100% to 79% (`topics/FINGERS.md` line 125).
- Repeatability is not the same as a fixed zero error, so this is a warning, not a new score. Zeroing before contact removes part of it. A step made within half a second suffers less, because slow errors cancel.
- Source: same sheet, Table 1; `studies/fingers/model.py` lines 97 and 107; `finger.c` line 96.
- Type: maker's specification and code reading. Confidence: high for the figures, medium for the effect.
- Affects: `topics/FINGERS.md`, `topics/SHOWDOWN.md`.

**6. On one good sensor, calibration error was about 400 times the noise.**
- Value: 0.75 mN RMS noise at rest. About 300 mN RMS normal and 100 mN RMS shear error with one calibration for all parts. No systematic shift over 300,000 presses of 0–5 N.
- By hand: 300 / 0.75 = 400.
- Source: Melexis authors, Sensors 2023, 23(6):3031, [section 3.1 and Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC10054322/).
- Type: measured, by the maker's own staff. Confidence: high for the contrast. Calibrating each part would shrink the larger number; the paper blames mostly the rubber for hysteresis of the same order.
- Affects: how every "resolution" figure in our pages should be read.

**7. The price we quote and the fingertip we simulated are different things.**
- Value: `RECOMMENDATION.md` line 70 gives $111–130, which is one button with its helper. The 96% score used a sensor with a sideways channel. `FINGERS.md` line 114 prices that at $194 without the helper.
- By hand: 194 + 26 = **$220 per fingertip**, against $111–130.
- The slip test in the model reads the sideways channel (`finger.c` line 99). One FSS005 has a single bridge and cannot supply it.
- Type: code and page reading. Confidence: high.
- Affects: `RECOMMENDATION.md`, `topics/QUIETHW.md`.

**8. Small sensors drift while they warm up or stay loaded.**
- Mitsumi MMS101: output drifts after start because its own electronics heat it. The maker advises waiting about 5 minutes. Bolting on the fingertip can shift the zero by about ±20 N, to be cancelled in software. Its headline 0.001 N is "theoretical"; the effective figure is 0.02–0.03 N RMS typical, 20 to 30 times larger. ([Sheet v7.2](https://pr.minebeamitsumi.com/6axisforce/download/MMS101BXXA_DATASHEET_Ver.7.2_EN.pdf), characteristics table, operating conditions note 2, and Fig. 13.)
- SingleTact 1 N: about 2% drift after 1 minute and 4% after 10 minutes at half load. If that is a share of the reading it is 10 and 20 mN; the page does not say. ([Maker's page](https://singletact.com/micro-force-sensors/standard-sensors/p/s8-1n).)
- CoinFT: raw baseline moves 1–3% per 10 °C. After compensation up to 0.4 N can remain with no load. ([arXiv 2503.19225v3](https://arxiv.org/html/2503.19225v3), section III-D5.)
- An early magnetic skin kept an error of about 120 gf after compensation. ([Sensors 2016, 16(4):491](https://pmc.ncbi.nlm.nih.gov/articles/PMC4851005), section 5.1.)
- Type: maker's specification for the first two, measured for the others. Confidence: high.
- Affects: any long hold. "Hold" in our simulation runs 1.7 s, so it does not test this.

**9. A magnetic skin can mistake turning the hand for touching something.**
- Value: the MagOne authors estimate up to 20 mN of error when an arm turns the sensor over in the Earth's field. Its 1.42 mN "resolution" is calculated from 0.1 gauss of stray field in a still laboratory.
- By hand: 20 / 1.42 = 14 times the headline figure.
- eFlesh reports that nearby magnetic objects distort its signal too ([arXiv 2506.09994](https://arxiv.org/html/2506.09994v1)). Melexis avoids this by comparing two points in the field (finding 6 source, section 2.3).
- Source: [Sensors 2016, 16, 1356](https://eprints.whiterose.ac.uk/104227/1/sensors-16-01356-v2.pdf), abstract and discussion, page 15.
- Type: authors' estimate. Confidence: medium. Motor magnets in the finger are a further source we could not size.
- Affects: `topics/FORCESENSOR.md` line 90.

**10. Slip skins detect slip well. Stopping it within 2 mm is still not shown.**
- Detection: AnySkin 92% on unseen objects at 100 Hz ([arXiv 2409.08276](https://arxiv.org/html/2409.08276v2), section V-B). eFlesh 95% on 20 unseen objects. FORTE 93% within 100 ms.
- Reaction: a five-finger hand with fingertip force sensors read at 50 Hz took about 0.02 to 0.30 s to respond, with no slip distance given ([PMC12926654](https://pmc.ncbi.nlm.nih.gov/articles/PMC12926654/)). Another hand detected slip in 20 ms but took 185 ms more to stop it, sliding 2.8 mm on average in its controlled trials ([arXiv 2602.16127](https://arxiv.org/html/2602.16127v1), results section).
- That second paper blames the data path, not the motor drive.
- Type: measured. Confidence: high for detection, medium for reaction.
- Affects: `topics/ROBOTS.md` line 29. It supports that page.

**11. A firmer grip removes the slip in our own test, without any slip sensor.**
- By hand: the TASKS slip test cuts friction by 45%. Assume the grip starts with 1.3 times the force it needs. After the drop it carries 1.3 × 0.55 = 0.715 of the weight. The object then falls at 0.285 g = 2.8 m/s² and slides 2 mm in √(2 × 0.002 / 2.8) = **38 ms**.
- With a margin of 1 / 0.55 = **1.82** it never slides. For 150 g and friction of 0.5, that is 2.7 N per finger instead of 1.9 N.
- A sensor at 100 Hz that needs two readings uses 20 of those 38 ms before anything moves.
- Type: our estimate; the 1.3 margin is our assumption for TASKS, borrowed from the FINGERS model. Confidence: medium.
- Limit: this fails for objects that cannot take the extra force. Those are the real case for a slip skin.
- Affects: `TASKS.md`, `topics/FINGERS.md`.

**12. The strictest drive-noise limit comes from jobs that may not be needed.**
- Value: slow noise at which moteus loses 5 points against Revision E, from `topics/SHOWDOWN.md` lines 91–97:

| Job | Limit, mA per phase |
|---|---:|
| One-gram steps on a 4.5 N grip | below 6 |
| Stair | 6 |
| Touch | 11 |
| Fragile | 13 |
| Hold | 14 |
| Wave, squeeze | 16, 18 |

- Reading: without the one-gram and stair jobs, the first loss is near 11 mA instead of 6 to 7. The formal tie limit has not been recomputed.
- One gram on 4.5 N is a change of 0.2%. We found no published robot finger shown to do that. We searched for gentle grasping, millinewton force control and tactile force regulation, and read the papers listed below.
- Type: our simulation, re-read. Confidence: medium.
- Affects: `RECOMMENDATION.md` line 31, `WHERE-CUSTOM.md` line 29.

**13. Even a good low-friction drive needs a sensor at the tip.**
- Value: with the finger nearly straight, a hand told to press at 3.1 N from motor effort pressed at 12.3 N. A sensor under its nail stayed within ±0.2 N at every angle.
- In bent poses motor effort followed force well, with 4.4% error.
- Source: ARISTO Hand, [arXiv 2605.30508](https://arxiv.org/pdf/2605.30508), geometry-invariance test and Fig. 7.
- Type: measured by its authors. Confidence: high. The cause is the finger's geometry, so a quieter custom drive would not fix it.
- Affects: `topics/FINGERS.md`. It supports "the fingertip sensor matters most".

**14. Tactile feedback at only 100 Hz cut force error by about four times.**
- Value: 0.46 N without the sensor, 0.12 N or 0.06 N with it, on a plate. On household objects 0.13 to 0.25 N.
- Source: Allegro hand with XELA skins, [arXiv 2411.13335](https://arxiv.org/html/2411.13335), Table III.
- Type: measured, five repeats. Confidence: high.
- Affects: the need for a 4 kHz helper. Our model gains 6 points from the faster loop, mostly in "Squeeze". Everyday grasping has been done at 20 to 100 Hz.

**15. Barometer fingertips are cheap and quick but coarse at this scale.**
- Value: eight Bosch BMP384 chips in rubber. 1.4–1.7 N RMSE over 25 N, 200 Hz, about 7 ms from touch to signal. No significant drift noticed in over 40 hours.
- Source: [arXiv 2209.11368](https://ar5iv.labs.arxiv.org/html/2209.11368), Tables I and II.
- Type: measured. Confidence: high for that fingertip. A softer design for light forces may do better; an MIT thesis from 2025 aims at that, but we read only its abstract, which gives no numbers.
- Affects: rules this version out for gentle force. It remains an option for contact detection.

## Evidence against our current advice

- **The helper and c1 may be more than a first gentle hand needs.** Findings 1 and 2 used servos, and force updates of 30 to 100 Hz. Our cheap-start advice, one XL330, fits this evidence better than the "finger we would keep".
- **The drive tie may be the wrong first question.** Sensor errors of 10 mN and up are as large as the tolerances where the drives differ.
- **For our advice:** friction set the floor in finding 2, and geometry defeated motor current in finding 13. Both support a low-friction finger with a tip sensor.

## Contradictions with existing pages

| File and line | It says | The source or code says |
|---|---|---|
| `RECOMMENDATION.md` 70 | A force sensor in each fingertip costs about $111–130 | The simulated two-direction tip is about $220 with its helper (finding 7) |
| `topics/QUIETHW.md` 214 | The FSS005 button with a helper is the sensor that fits, $111–130 | True for size. It has no sideways channel, so it cannot run the simulated slip reflex |
| `topics/FORCESENSOR.md` 90 | One magnetic pad reached 0.145 gf | That is calculated for a still sensor. The same paper estimates up to 20 mN, about 2 gf, when the sensor turns over (finding 9) |
| `topics/FORCESENSOR.md` 24 | FSS005, 5 N | No mention of the 15 N damage limit, which the project's own peak finger torque can exceed (finding 4) |
| `topics/FINGERS.md` 3 and 39 | 96% with a fingertip sensor | The sensor model leaves out creep, hysteresis and heat (finding 5). The page warns that 96% is not a success rate, but does not give this reason |

No contradiction was found with `topics/ROBOTS.md` on FORTE's 91.9% or on slip distance.

## What remains unknown

- The FSS005's own low-frequency noise, its creep, and its behaviour under a rubber pad or side load. The sheet gives none of these.
- Whether a Melexis MLX90900 can be bought, its price, and its real noise. The maker's pages refused access.
- Whether Honeywell's digital FMA is fast enough for a 1 ms loop. Its sheet could not be opened. If it is, about $25 against $82–100 would matter.
- How much motor magnets and phase currents disturb a magnetic skin a few centimetres away.
- How much force real household objects tolerate. We found strawberry stem limits near 10 N in a search summary, but no measured limit for eggs, crisps or raspberries.
- Prices for XELA, Contactile and Digit 360. Sellers ask for a quote, or we found only an unofficial figure.
- Life of any soft skin in newton-cycles on a working hand. FORTE's 200 hours over six months is the best figure we read.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

**Card 1. Does the padded button hold its zero and its reading?**
- Why: every fine-force score rests on it.
- Method: sensor under the intended pad, on a bench, no motor. Known weights of 1 to 100 g. Record zero for 30 minutes, then 100 presses, then a 10-minute hold, then the same after warming the pad by 10 °C.
- Expected by hand: zero moves about 3 mN per 10 °C; gain about 2% per 10 °C, so 20 mN at 1 N; repeat presses within 10 mN.
- Would change our minds: more than 10 mN wander within one minute at steady temperature. Then "Fragile" and "Touch" cannot be claimed with any drive.
- Load: hardware, no powered joint. Priority: **1**.

**Card 2. Do the finger scores survive realistic sensor errors?**
- Why: the model's sensor is better than its sheet.
- Method: rerun the 0.25 ms rows with ±10 mN repeatability per touch, ±2% gain, pad hysteresis of 1–4% and slow creep. Repeat with the sideways channel removed.
- Expected: "Fragile" near the 79% already seen with a 10 mN zero error; "Touch" lower; "Slip" fails without the sideways channel unless the grip is firmer.
- Would change our minds: a gap of more than 5 points between the drives that appears only with these errors.
- Load: heavy. Priority: **1**.

**Card 3. What is the drive-noise limit without the one-gram and stair jobs?**
- Why: it may take the fingertip off the list of reasons for a custom drive.
- Method: recompute the tie limit from stored SHOWDOWN results, if each job's trials were kept.
- Expected by hand: first loss near 11 mA instead of 6 to 8.
- Would change our minds: a limit still below 8 mA.
- Load: light. Priority: **1**. The owner should first say whether one-gram steps matter.

**Card 4. How slow may the fingertip sensor be?**
- Why: most skins run at 50 to 500 Hz.
- Method: fingertip readings at 100, 200, 500, 1,000 and 4,000 Hz, with the drive's own loop unchanged, for each job.
- Expected: "Squeeze" and "Track" fail first; "Hold" and "Fragile" survive 100 Hz.
- Would change our minds: all everyday jobs pass at 200 Hz. Then a $11 open sensor could replace the button and helper.
- Load: heavy. Priority: 2.

**Card 5. Firmer grip or slip sensing?**
- Method: rerun Slip with grip margins of 1.3, 1.5, 1.8 and 2.0, with and without slip sensing at 100 Hz.
- Expected by hand: no slide at 1.82 and above.
- Would change our minds: slides over 2 mm at a margin of 2.
- Load: light. Priority: 2.

**Card 6. Does a finger motor disturb a magnetic skin?**
- Method: one skin fixed beside an unpowered motor. Turn the rotor by hand, then turn the whole assembly over. Record with nothing touching the pad.
- Expected: up to about 20 mN from turning over (finding 9). The rotor's share is unknown.
- Would change our minds: under 5 mN in total. Then a magnetic skin could also serve as the light-touch sensor.
- Load: hardware, unpowered. Priority: 3.

## Sources opened

| Source | What we read |
|---|---|
| [Honeywell FSS Series sheet](https://prod-edam.honeywell.com/content/dam/honeywell-edam/sps/siot/en-us/products/sensors/force-sensors/fss-series/documents/sps-siot-force-sensors-fss-product-sheet-080809-2-en-ciid-50137.pdf) | Table 1, its notes, Table 2 |
| [Honeywell FSG instruction sheet 50090349](https://docs.rs-online.com/63a5/A700000015857014.pdf) | Table 1, to compare with the FSS |
| [Mitsumi MMS101BXXA sheet v7.2](https://pr.minebeamitsumi.com/6axisforce/download/MMS101BXXA_DATASHEET_Ver.7.2_EN.pdf) | Ratings, characteristics, start-up drift |
| [XELA brochure, 2026](https://www.worldrobotconference.com/profile/robot/download/2026/07/27/20260727141431000025_20260727141431A586.pdf) | Feature pages only; it is marketing |
| [SingleTact S8-1N page](https://singletact.com/micro-force-sensors/standard-sensors/p/s8-1n) | Performance and price |
| [Interlink FSR 400 page](https://interlinkelectronics.com/fsr-400-series) | Range and drift |
| [Melexis authors, Sensors 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10054322/) | Sections 2 to 4, Table 1 |
| [Tomo and others, Sensors 2016](https://pmc.ncbi.nlm.nih.gov/articles/PMC4851005) | Sections 4 and 5 |
| [MagOne, Sensors 2016](https://eprints.whiterose.ac.uk/104227/1/sensors-16-01356-v2.pdf) | Abstract, resolution sums, page 15 |
| [ReSkin](https://arxiv.org/pdf/2111.00071) | Accuracy and drift sections |
| [AnySkin](https://arxiv.org/html/2409.08276v2) | Tables I and II, section V |
| [eFlesh](https://arxiv.org/html/2506.09994v1) | Characterisation, slip, limits |
| [CoinFT](https://arxiv.org/html/2503.19225v3) | Sections III and IV, Tables I to IV |
| [Digit 360](https://ar5iv.labs.arxiv.org/html/2411.02479) | Force tests, Tables 3 and 5 |
| [MIT barometer fingertip](https://ar5iv.labs.arxiv.org/html/2209.11368) | Tables I and II, latency |
| [FORTE](https://arxiv.org/html/2506.18960v3) | Sensing, slip and grasp results |
| [TF-Gripper](https://arxiv.org/html/2602.10013) | Force range, calibration, motors |
| [Allegro hand force control](https://arxiv.org/html/2411.13335) | Table III, rates |
| [ARISTO Hand](https://arxiv.org/pdf/2605.30508) | Sensing experiments |
| [Slip-reflex hand](https://arxiv.org/html/2602.16127v1) | Latency and slip results |
| [Per-finger slip control](https://pmc.ncbi.nlm.nih.gov/articles/PMC12926654/) | Sensor, rate, reaction times |
| [Berry gripper](https://arxiv.org/abs/2103.04270) | Abstract only |
| [MIT barometer thesis, 2025](https://dspace.mit.edu/handle/1721.1/163574) | Abstract only |

Several web papers were read through a tool that extracts answers from the page, not line by line. Check a number against the source before building on it.

**Could not be opened:** Honeywell's FMA pages and sheet (time-out, or a web page instead of a PDF); Melexis's MLX90900 pages (access refused); the MLX90900 flyer at a distributor (blocked); the Harvard TakkTile paper (time-out); a 2024 barometer paper for an open hand (not found); a study of piezoresistive slip latency (time-out); AnySkin kit and FMA shop pages. The shared web search allowance ran out before we could look up human grip margins and the heat sensitivity of magnetic rubber.
