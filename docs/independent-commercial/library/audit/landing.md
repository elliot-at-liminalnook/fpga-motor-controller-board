# Citation audit: landing

**The sources are real and nearly all numbers are on the cited page. Seven of 72 citations need new wording.** None is invented and none is marked confidential. The most important fix is finding 3: its "measured" catch takes the leg's weight and drop height from a simulation, and the hip motor was powered.

Audited: [REPORT.md](../landing/REPORT.md) and [SOURCES.md](../landing/SOURCES.md), on 2026-12-23. The detailed pages were read only to find which claim a source supports.

## Score

|Checked|Right|Wrong or incomplete|Could not open or confirm|
|---:|---:|---:|---:|
|72|62|7|3|

"Wrong" includes a right number with a wrong page, a missing condition or a source that does not say it.

**What this audit does not cover.** Web pages and patents were read through a text tool, not seen as pages. PDFs were read as extracted text; only the onsemi pages 3 to 6 were viewed as pictures. Simulation results were compared with stored files. Nothing was run, so a mistake in the model itself would not show here.

## Replacement wording

**1. REPORT.md finding 1, headline (row 5).** Stored results also bound two other faults at 3.0 m/s, and a stiff foot breaks the claim for a broken gear. Replace the headline with:

> **1. With a sprung foot, the block stays inside its 34.5 J rating at 3.0 m/s if torque is lost, torque sticks or the gear breaks. It is not shown if the motor pulls the wrong way, or if the foot is stiff.**

Add under "Value":

> At 3.0 m/s, torque lost or stuck: at most about 16 J. Gear broken with a stiff foot on a floor four times harder: at most 36 J. The maker allows 43 J for an emergency stop.

Hand check, torque lost: fold 85.5 mm less 65 mm of travel is 20.5 mm of squeeze. Area 4.7 + 8.0 = 12.7 J. The stiffest block in the model gives 1.25 × 12.7 = 15.9 J.

**2. REPORT.md finding 2, last sentence of "Value" (row 7).** No source is given, and the bad half of the result is left out. Replace with:

> A 300 ms delay ended calm on 48 of 48 other machines with torque lost, but on only 28 of 48 with the motor pulling the wrong way (`results/bounce.json`). Neither was repeated on fresh machines.

In the same finding, "ended still" should read "passed our stillness score, which fails a leg for one hop above 10 mm" (`model.py` line 112). The [second review](../landing/SECOND.md) already withdrew the advice to delay the brake. REPORT.md still gives it as change 1.

**3. REPORT.md finding 3, value, source and type (row 8).** The 0.6 kg and the 42.5 cm drop are in section 3.2, the simulation. The hardware sections give neither. A position controller held the hip during the hardware drops. Replace with:

> - Value: in simulation, a 0.6 kg leg dropped from 42.5 cm settled on its knee spring alone. It landed at about 1.4 m/s (hand). The authors also dropped a real leg with the knee spring carrying all the load, but its hip motor stayed under control. Their text does not state the result of that drop separately.
> - Source: [parallel compliance paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC8302765/), sections 2.3, 3.2 and 3.4, figure 9.
> - Type: authors' simulation, with hardware tests. Confidence: medium for that leg, low for ours, medium for the gap.

SOURCES.md, same paper, "What it supports":

> In simulation, a knee spring alone catches a 0.6 kg leg, and a passive four-legged robot fails from 1.0 m. Hardware drops included the spring-only knee, with the hip motor powered

**4. REPORT.md finding 4, source (row 10).** Page 3 is the table. Replace with:

> - Source: [onsemi UJ3N065025K3S/D rev. 4](https://www.onsemi.com/download/data-sheet/pdf/uj3n065025k3s-d.pdf), p. 4, figure 3, and p. 5, figure 8, read by eye. The table on p. 3 gives 43 mΩ at 20 A and 175 °C.

**5. REPORT.md finding 5, source (row 13).** The cited lines set the fault state. They do not turn anything off. Replace the two file references with:

> `fw/bldc_servo_control.h` lines 1781 to 1800 (enter the fault state), 1830 to 1833 and 1565 to 1580 (stop the output); `fw/bldc_servo.cc` lines 1307 to 1314 and 1327 to 1332 (gate driver off). Vendor copy dfd74db.

**6. REPORT.md finding 8, value (row 19).** The maker's weight limit is missing, and it decides whether the part fits. Replace with:

> - Value: ACE MC600EUM takes 136 J in 25.4 mm and returns with 5 to 10 N. It is made for an effective weight of 9 to 136 kg, and our leg carries about 8 kg. By hand it gives 510 to 625 N, against 890 N for the block, but the maker does not cover that weight. It works only from 0 to 66 °C.

The headline should read "A bought hydraulic absorber is not shown to fit". The second review reached the same result.

**7. SOURCES.md, Digit row (row 66).** The heise article is about a gentler emergency stop. It does not report the false alarm. Split the row:

> | [IMechE](https://www.imeche.org/news/news-article/it-s-a-major-inflection-point-for-humanity-agility-robotics-co-founder-jonathan-hurst), [IEEE Spectrum](https://spectrum.ieee.org/falling-robots) | Fall passages | A false alarm felled Digit | R, V | Vendor statements |
> | [heise](https://www.heise.de/en/news/Agility-Robotics-increases-the-safety-of-its-humanoid-robot-Digit-10337270.html) | Stop passage | A later Digit keeps power during an emergency stop, so that it can stop without falling | R, V | Vendor statement |

## Every citation: REPORT.md

|#|Finding|Citation|What we found there|Verdict|
|---:|---|---|---|---|
|1|1|`sim.c` line 97|Adds force times movement in both directions, so it is energy kept|Right|
|2|1|`results/built.json`|Gear broken: fold 87.4 mm and 927 N at 1.8 m/s; 100.9 mm and 1,628 N at 3.0 m/s. Both sums redone: 10.5 J and 26 J|Right|
|3|1|`results/rough.json`|Noticed after 60 ms: fold 102.7 mm, so 22 J at the softest. 140 A wrong pull: fold 95.6 mm, so at most 36 J. These are 100 machines, not 200|Right|
|4|1|ACE TR sheet, p. 101|TR76-46: 34.5 J per cycle, 43.0 J emergency, 46 mm|Right|
|5|1|Headline, "only for a broken gear"|Stored results bound torque lost and stuck too. A stiff foot is not covered|**Wrong**|
|6|2|`results/rough.json`, fault in flight|100 of 100 against 0 of 100; 443.5 against 606 N|Right|
|7|2|300 ms delay, 48 machines|`bounce.json`: 48 of 48, but 28 of 48 with a wrong-way motor. File not cited|**Incomplete**|
|8|3|Parallel compliance paper, 2.3 and 3.4|Weight and drop height are in 3.2, a simulation. Hip was controlled|**Wrong**|
|9|3|"About 31 searches"|No search log to check|Could not confirm|
|10|4|onsemi sheet, p. 3, figures 3 and 8|Figure 8 ends near 150 A and 90 mΩ at 175 °C, as stated. Figures are on pp. 4 and 5|**Wrong page**|
|11|4|168 A at 1.8 m/s|`built.json`, wrong-way motor|Right|
|12|5|`bldc_servo.cc` line 1320|`DoBrake()`: zero duty with the driver on|Right|
|13|5|`bldc_servo_control.h` 1776 to 1800|Driver fault, bus too high, bus under 4 V. The switch-off is elsewhere|**Incomplete**|
|14|5|FAULTWIRE.md line 123|Reset lead: transistors off after 0.36 ms|Right|
|15|6|US 3,939,106, table 6|4.0 mph: 18,500 / 10,000, 13,500 / 8,750 and 15,500 / 9,500 lb at -20 and 75 °F, so 1.85, 1.54 and 1.63 times|Right|
|16|6|`fail.py`, 1.25 times|Line 11, spread 0.5 to 1.25|Right|
|17|7|ODrive motor page|M8325s: 24 mΩ, 0.083 N·m/A, 80 A for 3 s. No magnet data|Right|
|18|7|PARTS.md line 13|Force flange, 100 N·m. Sinking speeds redone: 13.9 A × 77.1 or 27.1 mΩ gives 1.29 or 0.45 rad/s|Right|
|19|8|ACE MC150 to MC600 sheet, pp. 20-21|136 J, 25.4 mm, 5 to 10 N, 0 to 66 °C. Effective weight 9 to 136 kg is left out|**Incomplete**|
|20|9|Mo and others, section 4.1|About 24 ms, small 1214H damper, medium opening, tested alone|Right|
|21|Table|LANDCATCH.md line 86|"took at most", 14.2 J|Right|
|22|Table|LANDCATCH.md lines 255 and 273|25 mΩ, 250 A pulsed|Right|
|23|Table|LANDCATCH.md line 57|Oil block out, one fixed hole|Right|
|24|Table|LANDCATCH.md line 52|Spring, helper only|Right|
|25|Table|RECOMMENDATION.md line 114|Says nobody here has designed a catch|Right|
|26|Review|Mo and others, section 4.4|6.3 body weights at one opening; no rebound at others, data not shown|Right|
|27|Review|PARTS.md line 20|The 50 N·m flange breaks at 75 N·m and was rejected|Right|
|28|Review|703 N, brake ordered in flight|`rough.json`, 1.8 m/s, torque lost|Right|
|29|Review|onsemi figure 12, about 450 W|About 80 A at 5.7 V for 10 ms, case at 25 °C, read by eye|Right|

## Every further citation: SOURCES.md

|#|Source|What we found there|Verdict|
|---:|---|---|---|
|30|TI DRV8353, SLVSDY6A, 8.3.6.1 and table|Supply falling: 8.0, 8.3, 8.8 V. All transistors disabled|Right|
|31|ACE profile damper catalogue, 04.2018|TR family 25 to 45 %. Long life is the maker's claim|Right|
|32|ACE DVC-32 and MA30 to MA900 pages|No link and no local copy|Could not open|
|33|BASF Elastollan|Specific heat 1.7 to 2.3 J/(g·K). Glass transition on p. 9|Right|
|34|Hytrel 4069, p. 2|Glass transition -50 °C|Right|
|35|SAE 1999-01-0035|Abstract: moving stiffness about twice the static one|Right|
|36|Leblouba and others|0.13 to 0.23 at 3 mm, about 0.07 to 0.13 at 9 mm|Right|
|37|Enidine|Damping typically 5 to 15 %|Right|
|38|Prost and Abdelnour, p. 7|15 to 25 %. Page 7 is the printed number; it is the first PDF page|Right|
|39|NASA/JPL study|Abstract: very little change up to about 500 Hz|Right|
|40|Christie and others|241 N without current, 151 N at 3 A|Right|
|41|BirdBot, figure 6E|Publisher refused access. The abstract says a tenth of the torque, which agrees with 0.31 against 3.7 N·m|Could not open|
|42|MIT Cheetah actuator|Equations 12 and 13, 0.0102 and 0.0852 kg·m², 90 % and 52 %|Right|
|43|arXiv 2504.19685|22.43 and 14.65 m/s², 20 cm, motors holding|Right|
|44|arXiv 2409.15791|About 850 to 600 mA at the knee, 70 mm|Right|
|45|Olson and others, section V|2.9 N·m or 3.5 % low; 148.6 A; simulated 44 % and 140 N·m in 6 ms|Right|
|46|Chalmers 2016:1, tables 3 and 4|753 A at 4,000 rpm, 1,015 A at 500 rpm, lowest 0.5 T|Right|
|47|Torino, section II-D|Ferrite is weakest cold, rare-earth magnets hot|Right|
|48|World Electric Vehicle Journal 15(11), 536, section 3.7|Within 5 %, except the linear model. Cold rotor. Spoke rotor, 12 slots|Right|
|49|US 11,938,628|0.168 N·m at 202 rad/s, simulated; rest in 2 to 6 s|Right|
|50|US 12,311,543|Same 0.168 N·m passage|Right|
|51|US 9,114,536|Shorts the windings after the bridge is off|Right|
|52|US 12,113,469|About 200 V in use, 30 to 60 V in an emergency stop, no mechanical brake|Right|
|53|US 10,980,698|Path conducts without power; self-test at switch-on|Right|
|54|US 9,662,261|Knee brake engaged when powered off|Right|
|55|US 12,320,400|1 ms stop, four times the gear's capacity, clutch slips|Right|
|56|US 12,416,334|Clutch protects the gear from too much torque|Right|
|57|FDA K171334, PDF p. 12|Knees lock and hips go free when power fails|Right|
|58|Vanderbilt orthosis|Section II: normally locked knee brakes. Section IV-C: 0.22 m/s|Right|
|59|Spot guide, PDF p. 17|Sits after 3 s, motors off after 8 s|Right|
|60|Spot stop service|Two modes: cut, and settle then cut|Right|
|61|TechCrunch interview|One fall per 100 to 200 km, spoken estimate|Right|
|62|Go1 guide|Stop cuts motor power and the robot drops|Right|
|63|G1 manual|Slow fall in damping mode, p. 14. Zero torque mode without damping, p. 26|Right|
|64|IMechE|False alarm shut down the power electronics|Right|
|65|IEEE Spectrum|Arm encoder; there should have been no emergency stop|Right|
|66|heise|About a gentler stop, not the false alarm|**Wrong**|
|67|arXiv 2601.02857|86.8, 25.8 and 11.2 kN; 5 kg from 1 m; 42 kg robot|Right|
|68|arXiv 2511.18509, table IV|3,138 ± 2,575 N; torque ratio 5.73. The 22 % is impulse over 100 ms|Right|
|69|arXiv 2511.07407, figures 4 and 7|Above 400 N; 0.5 s of zero torque|Right|
|70|arXiv 2303.05486|58 kg; motors off for 0.04 to 1.5 s|Right|
|71|Panasonic A6B|Emergency use only; about 10 minutes of rest|Right|
|72|Mitsubishi MR-J4, section 15.4.3|Emergency use; about 1,000 stops, one every 10 minutes|Right|

## Links, marks and privacy

- **Links.** The ACE sheets (rows 4 and 19) and the onsemi sheet download and match our local copies byte for byte. The DOI link of the parallel compliance paper timed out here, so the wording above uses the open copy.
- **Confidential marks.** A text search for "confidential" and "not for distribution" found nothing in the six ACE, onsemi, BASF and Hytrel sheets, the TI sheet, or the Spot, G1, Olson, Chalmers, Enidine and FDA files. A mark inside a picture would be missed.
- **Private details.** A search of the landing pages found no home path, email address or owner's name.
- **One page number outside this audit's two files:** published.md cites the G1 manual, pages 14 and 19. The zero-torque mode is on page 26.

Rows 8, 20, 26, 36, 41 and 58 use articles found through PubMed and PubMed Central: [10.3389/frobt.2021.645748](https://doi.org/10.3389/frobt.2021.645748), [10.3389/frobt.2020.00110](https://doi.org/10.3389/frobt.2020.00110), [PMC9557911](https://pmc.ncbi.nlm.nih.gov/articles/PMC9557911/), [10.1126/scirobotics.abg4055](https://doi.org/10.1126/scirobotics.abg4055), [10.1109/ICORR.2011.5975481](https://doi.org/10.1109/ICORR.2011.5975481).
