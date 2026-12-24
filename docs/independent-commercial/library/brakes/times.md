# Brake times: 24 to 32 ms is a fair estimate for our circuit, but not a proven upper limit

> **Corrected on 2026-12-23.** Where this page and the [report](REPORT.md) differ, use the report.

Written 2026-12-23. Reading and hand sums only. **Nothing here was built, simulated or measured by us.**

## Answer

**Is 24 to 32 ms right?** It is a reasonable expected range for the mayr size 80 brake with our 68 V clamp. It is not a worst case.

- The maker's 20 ms is a mean value, not a limit. He calls ±20 % "typical".
- We added 4 to 7 ms because our clamp allows only 68 V. That sum rests on a coil inductance we guessed.
- The maker's own 70 V clamp unit is said to be 2 to 4 times faster than a diode. Applied to his 90 ms, that is 23 to 45 ms. Our figure sits inside it, near the fast end.
- In the one independent measurement we found, a small brake let go in 15 ms where the authors' model said 9 ms. Our model is of the same kind and simpler.

**Use three numbers until a brake is measured:** 25 ms expected, 32 ms slow, and **45 ms as the stress case**.

**What is the fastest realistic?**

| Brake at the motor | Time to grip | Standing of the number |
|---|---:|---|
| mayr size 80, 4 N·m, 68 V clamp (ours) | 24 to 32 ms | our estimate |
| Same brake, 200 V clamp | about 22 ms, 17 to 27 | our hand sum |
| Kendrion High Torque 05, 5 N·m, varistor | 25 ms, *mechanically closed* | maximum, −15 to 120 °C. Time to 90 % torque not published |
| Kendrion High Torque 04, 2.5 N·m, varistor | 20 ms, *mechanically closed* | same |
| Beckhoff motor brakes, 2 / 3.5 / 9 N·m | 8 / 15 / 20 ms | maker's figure. Circuit and tolerance not stated |

So **20 to 25 ms may be reachable for 2.5 to 5 N·m, but nobody guarantees it**. We found no brake of this size with a stated maximum grip time. Ten milliseconds, which a landing leg needs, is not supported.

## Words

- **Grip time (t1):** from switching the coil off to 90 % of the braking torque. Its first part, **t11**, ends at 10 % of the torque.
- **Spring-applied brake:** springs press it shut and a coil holds it open. Ours is this kind.
- **Permanent-magnet brake:** a magnet pulls it shut and a coil cancels the magnet.
- **Clamp:** a part that lets the coil voltage rise to a set limit at switch-off. The higher the limit, the faster the current dies. A zener diode, a surge diode and a **varistor** all do this.
- **Freewheeling diode:** lets the current circle at under 1 V, so it dies slowly.
- **DC-side switching:** the switch is between supply and coil. **AC-side switching:** the switch is before the rectifier, which then acts as a freewheeling diode.
- **Over-excitation:** a higher voltage for a short time to open the brake, then a lower holding voltage.

## What it would change in our design

1. **Add 45 ms to the brake times we test,** as our own stress case, on lowering jobs. By hand our 60 N·m brake drops a held load 16 mm in 32 ms and 32 mm in 45 ms. The 42 mm in NEEDS is for a 30 N·m brake.
2. **Do not trust the 45 ms reset timer as "after the brake grips".** Its own spread is 34 to 56 ms. A 45 ms brake would leave the joint free for up to 11 ms.
3. **Consider a 200 V clamp.** It saves 3 to 4 ms by hand and cuts the free fall by about a quarter: (21.9/25.4)² = 0.74. It needs switches and wiring rated above 200 V. Ask mayr first.
4. **Kendrion High Torque 04 and 05 are not proven faster.** Their maxima end at mechanical closing, not at torque. Ask the maker for the torque time (tc2). Costs: 9 to 12 W to hold open instead of 6.7 W, probably no low holding voltage (finding 8), and closing gets slower as they wear.
5. **Never fall back to a diode with a spring brake.** mayr, Lenze and Kendrion INTORQ all say diode or AC-side switching is several times slower.
6. **Measure the brake before setting any timer.** See card 1.

## Findings

### 1. The maker's 20 ms is a mean, with a typical ±20 %

- **Value:** size 80, 4 N·m: t11 15 ms, t1 20 ms, DC side. AC side: 60 and 90 ms. Opening 70 ms. Sizes 40 to 60 (0.23 to 1.4 N·m): t1 15 ms. Sizes 90 and 100 (6 and 9 N·m): 30 ms.
- **Conditions:** nominal air gap, nominal torque, 1 m/s sliding speed, coil voltage limited to "smaller than 1200 volts". Other voltage limiters make t11 and t1 longer.
- **A flaw in the source:** the 2023-11 issue says "warm brake" in the text and "cold brake" beside the table.
- **Source:** mayr B.8981.EN, issue 2023-11, pp. 15 and 18. Local copy `docs/datasheets/revc/mayr-8981.pdf`. The 2022 issue has the same times but not the ±20 % or 1200 V text.
- **Type:** maker's specification. **Confidence:** high that he says this. Medium that one brake will do it, because no limit is given.
- **Affects:** `independent/commercial/joint/outside/brake.py`, `topics/STOPBOARD.md`.

### 2. mayr's own 24 V electronics clamp at 60 to 70 V, like ours

- **Value:** spark quenching unit 070.000.6 limits to 70 V and shortens grip times "by a factor of 2-4" against a diode. ROBA-switch 24 V limits to about 70 V. ROBA-brake-checker limits to about 60 V.
- **By hand for size 80:** 90 ms / 4 = 22.5 ms. 90 ms / 2 = 45 ms. Our model gives 90 / 25.4 = 3.5 times.
- **What it means:** a customer using these modules probably does not get the 20 ms either. That is our inference. mayr does not say it.
- **Limit:** the factor covers many brakes and coils up to 300 V. It is not a size 80 figure.
- **Source:** [mayr DC voltage modules](https://hvhindustrial.com/pdfs/Mayr-DC-voltage-modules.pdf), K.001.V03.EN, PDF p. 11. [ROBA-switch 24 V](https://hvhindustrial.com/pdfs/Mayr-ROBA-switch-24.pdf), B.0181002.EN, p. 4. ROBA-brake-checker B.0286002.EN, p. 8, local copy.
- **Type:** maker's specification, then our estimate. **Confidence:** high for the voltages, medium for the range.
- **Affects:** `topics/STOPBOARD.md`, brake drive table.

### 3. Our 24 to 32 ms, checked by hand

- **Coil, middle case:** 9.55 Ω and 8 V give 0.84 A. The brake is assumed to start gripping at half that current. t11 is 45 ms longer with a diode, so the time constant is 45 / ln(8.8/4.8) = 74 ms, and the inductance 0.71 H.
- **Current at 90 % torque:** t1 is 70 ms longer, so 8.8 × e^(−70/74.2) − 0.8 = 2.63 V, or 0.28 A.
- **Added time:** 74.2 ms × ln((8 + V)/(2.63 + V)), where V is the clamp voltage.

| Clamp | Added | Mean grip time |
|---|---:|---:|
| 36 V | 9.7 ms | 29.7 ms |
| **68 V, ours** | **5.4 ms** | **25.4 ms** |
| 150 V | 2.6 ms | 22.6 ms |
| 200 V | 1.9 ms | 21.9 ms |
| 400 V | 1.0 ms | 21.0 ms |
| 1200 V | 0.3 ms | 20.3 ms |

- **With the other guesses** (grip starts at 30 % or 70 % of the holding current) 68 V adds 4.3 or 6.5 ms, and 200 V adds 1.5 or 2.4 ms.
- **The published range is lopsided.** It adds 20 % at the slow end but takes nothing off at the fast end. With −20 % the fast end is 0.8 × 24.3 = 19.4 ms. This matters where a brake that grips early is the danger.
- **Above about 200 V there is little left to win.** At 1200 V the coil current is gone in under 1 ms, yet the maker's torque starts only after 15 ms. The rest must be in the iron and the moving plate. Our model has neither.
- **Type:** our estimate from maker's numbers. **Confidence:** medium.
- **Affects:** `independent/commercial/studies/stopspec/circuits.py`.

### 4. A measured small brake was 1.7 times slower than its model

- **Value:** the plate let go after 15 ± 1 ms (14 to 16 ms). The model said 9 ms with a 27 V clamp and 55 ms with a diode. Opening: 32 ± 1 ms measured, 26 ms predicted.
- **Conditions:** 0.92 N·m spring-applied brake, 13.5 V, 20 °C, 27 V clamp, three samples, ten runs each. Torque build-up after contact is **not** included. The diode case was not measured.
- **Why:** the authors blame a higher real threshold current. They do not discuss eddy currents (currents in the iron that keep the magnetism alive).
- **For us, by hand:** 5.4 ms × 1.67 = 9.1 ms added, so 29 ms mean and 35 ms with +20 %.
- **Source:** Baek et al., *Machines* 2026, 14(12), 1392, sections 4.5, 5.2, 5.3 and table 8: [article](https://www.mdpi.com/2075-1702/14/12/1392).
- **Type:** measured, by others. **Confidence:** high for their brake. Low for carrying the ratio over to ours: another size, voltage and design.
- **Affects:** `brake.py`, its slow end.

### 5. Other makers: a normal 4 N·m spring brake is not faster than ours

| Brake | Torque | t11 | t1 | Conditions |
|---|---:|---:|---:|---|
| Kendrion INTORQ BFK458 size 06 | 4 N·m | 15 ms | 28 ms | spark suppressor, warm coil, mean |
| Kendrion INTORQ BFK458 size 08 | 8 N·m | 15 ms | 31 ms | same |
| Kendrion INTORQ BFK457 size 04 | 1 N·m | 9 ms | 18 ms | same |
| Kendrion INTORQ BFK457 size 05 | 2 N·m | 10 ms | 26 ms | same |
| Kendrion INTORQ BFK457 size 06 | 4 N·m | 29 ms | 48 ms | same |

- Both tables are for **205 V** coils, so a 24 V coil may differ. AC-side switching is given as 8 to 10 times longer.
- The two 4 N·m brakes differ by 20 ms, so **torque alone does not predict the time**.
- Setting the BFK458 to a lower torque makes it grip later. A weaker spring waits longer for the magnet to fade.
- **Source:** [BFK458](https://kendrion.com/fileadmin/user_upload/Downloads/Datasheets_Operating_instructions/Industrial_Brakes_INTORQ/operating-instructions-spring-applied-brake-BFK458.pdf), BA 14.0168, table 10, pp. 29 and 30. [BFK457](https://kendrion.com/fileadmin/user_upload/Downloads/Datasheets_Operating_instructions/Industrial_Brakes_INTORQ/operating-instructions-spring-applied-brake-BFK457-2022.06.pdf), BA 14.0164, table 5, p. 19.
- **Type:** maker's specification. **Confidence:** high.
- **Affects:** `independent/commercial/studies/holdarm/parts.py`, brake choices.

### 6. Kendrion states maximum times with a varistor fitted

- **Value:** High Torque sizes 03 / 04 / 05 / 06, at least 0.4 / 2.5 / 5 / 9 N·m: closing 13 / 20 / 25 / 25 ms, opening 24 / 35 / 50 / 60 ms, power 6 / 9 / 12 / 15 W.
- **Conditions:** *maximum* values, coil −15 to 120 °C, whole permitted air gap, DC side, varistor such as S10K30 on a 24 V coil.
- **Slim PM line, same maker:** sizes 05 / 06 / 07 (2.7 / 5 / 6.5 N·m): 25 / 25 / 30 ms, varistor.
- **Older PM line:** 2.2 / 3.2 / 11 N·m: 14 / 19 / 20 ms, mean values, warm.
- **Catch:** the High Torque manual (p. 45) ends this time when the brake has closed mechanically. It defines a later torque time, tc2, and prints no value. So these are not comparable with mayr's t1.
- **Source:** High Torque instructions 86 611..P00, pp. 45, 46 and 48, local copy `brake_kendrion_htl_ba.pdf`. [High Torque brochure 2024-07](https://www.kendrion.com/fileadmin/user_upload/Downloads/Brochures_and_Flyers/Industrial_Brakes/202407_kendrion_ib_broschu__re_high_torque_line_englisch_low.pdf), p. 8. [Slim PM brochure 2025-11](https://www.kendrion.com/fileadmin/user_upload/Downloads/Brochures_and_Flyers/Industrial_Brakes/202511_kendrion_ib_broschuere_slim_pm_line_englisch_low.pdf), p. 12. [PM line instructions](https://kendrion.com/fileadmin/user_upload/Downloads/Datasheets_Operating_instructions/Industrial_Brakes/Operating-Instructions-permanent-magnet-brake-pm-line-BA-86-611..H00-2022.07.pdf), pp. 37 and 38.
- **Type:** maker's specification. **Confidence:** high for the text, medium for comparing with mayr.
- **Affects:** `RECOMMENDATION.md` ("buy a fast one"), `PARTS.md`.

### 7. The fastest claim is 8 ms at 2 N·m, without conditions

- **Value:** Beckhoff AM8000 motor brakes. Holding torque 0.6 / 2 / 3.5 / 9 N·m at 120 °C: application delay 8 / 8 / 15 / 20 ms. All are permanent-magnet brakes on 24 V.
- **Missing:** clamp voltage, tolerance, and whether the time ends at 10 % or 90 % of the torque. The manual says only "at nominal voltage".
- **Against it:** an industrial motor of similar size (Nidec Digitax SF) states at most 50 ms for 1.27 N·m and at most 70 ms for 2.39 N·m. It does not name the circuit either.
- **Source:** [Beckhoff AM8000 manual](https://download.beckhoff.com/download/document/motion/am8000_am8500_ba_en.pdf), version 4.9.1, PDF pp. 22, 27, 31, 34, 38 and 42. [Digitax SF data sheet](https://acim.nidec.com/drives/control-techniques/-/media/controltechniques/documents/datasheets/digitax-sf-datasheet.ashx?la=en-us), brake table.
- **Type:** maker's specification. **Confidence:** low as a design number, high that it is printed.
- **Affects:** the search for a leg catch, `topics/LANDCATCH.md`.

### 8. A diode costs a spring brake far more than a permanent-magnet brake

- **Value:** Lenze gives 6 to 10 times longer closing for a spring brake with a diode instead of a spark suppressor. mayr gives the same factor, but his size 80 table shows only 90 / 20 = 4.5.
- **Why:** a spring brake closes at about 3 V, a permanent-magnet brake at about 16 V. The current has much further to fall in the first. Lenze says the difference is hardly noticeable for the permanent-magnet kind.
- **Side effect, our inference:** a permanent-magnet brake that closes at 16 V cannot be held open at 8 V. It then needs its full 9 to 12 W all the time.
- **A contradiction:** Kendrion says a diode does lengthen the closing of its permanent-magnet brakes, and gives a factor of 5 or more for one AC-side arrangement on a turning motor.
- **Source:** [Lenze knowledge base 20033476](https://www.lenze.com/en-de/go/akb/20033476/1). mayr B.8981.EN p. 21. Kendrion High Torque instructions, p. 27, and PM line, p. 21.
- **Type:** maker's specification. **Confidence:** high for spring brakes, medium for permanent-magnet brakes.
- **Affects:** `topics/STOPBOARD.md`, D6 and any change of brake type.

### 9. A zener instead of a diode: 28 ms became 8 ms

- **Value:** plate engage time 0.028 s with a silicon diode, 0.008 s with a zener added. That is 3.5 times, the same ratio our model gives.
- **Missing:** brake size, zener voltage and method. Plate time is not torque time.
- **Source:** J. Mendolia of API Deltran, [Machine Design, 2000](https://www.machinedesign.com/automation-iiot/article/21826149/choosing-servomotor-brakes).
- **Type:** vendor claim. **Confidence:** low for the numbers, high for the direction.
- **Affects:** supports the clamp in `topics/STOPBOARD.md`.

### 10. Heat makes a spring brake close slightly sooner

- **Value:** no milliseconds readable from the text. Over 600 stops in about 7 hours the closing time fell as the brake warmed. The release current hardly changed.
- **Why:** a warm coil has more resistance and starts from less current.
- **By hand for ours, coil 80 °C warmer:** 12.6 Ω, time constant 56.5 ms, added time 56.5 × ln(76/71.5) = 3.5 ms instead of 5.4 ms. **A gain of 2 ms.** It does not make up for the 10 to 30 % torque lost to heat.
- **Conditions:** 80 N·m, 24 V spring brake on a test bench, measured and simulated.
- **Source:** Blumenthal, Zimmer and Stieren, *Konstruktion* 2022, no. 11-12, pp. 78 onward, section 6.2, [DOI 10.37544/0720-5953-2022-11-12-78](https://doi.org/10.37544/0720-5953-2022-11-12-78).
- **Type:** measured, by others, plus our estimate. **Confidence:** high for the direction, low for our 2 ms.
- **Affects:** `brake.py`, which leaves heat out. Leaving it out is on the safe side for time.

### 11. Wear: opening gets slower for certain, closing depends on the type

- **mayr:** opening time doubles at the end of the wear distance. He gives no number for closing, only that the air gap influences it.
- **Kendrion permanent-magnet:** a larger gap makes opening faster and **closing slower**. His maximum times already include this.
- **Source:** mayr B.8981.EN 2023-11, p. 18. Kendrion High Torque instructions, p. 48.
- **Type:** maker's specification. **Confidence:** high.
- **Affects:** `brake.py`: `worn` slows only the opening. No source here gives a closing figure to add.

### 12. Over-excitation speeds opening, and slows a stop that comes too soon

- **Value:** mayr says doubling the voltage halves the opening time. He asks for the high voltage for 2 to 3 times t2, 140 ms for size 80.
- **By hand, stop at full 24 V current:** added time 74.2 × ln(92/70.6) = 19.6 ms, so 40 ms, or 48 ms with +20 %. That lies inside the 33 to 64 ms in STOPBOARD.
- **In support:** a lift-brake patent says high coil current saturates the iron and lengthens the drop time.
- **Source:** mayr B.8981.EN, pp. 18, 20 and 21. [US 11975944 B2](https://patents.google.com/patent/US11975944B2/en).
- **Type:** maker's specification and our estimate. **Confidence:** medium.
- **Affects:** `topics/STOPBOARD.md`, the 0.6 s wait after opening. The wait is justified.

## Contradictions with our pages

| File and line | It says | The source says |
|---|---|---|
| `topics/STOPBOARD.md` 186 | 20 ms holds "only if the coil may rise to as much as 1,200 V" | The peaks were kept *below* 1200 V. The real test voltage is not given. By hand, 200 V already comes within 2 ms |
| `ARCHITECTURE.md` 93 | "The maker's 20 ms needs up to 1,200 V on the coil" | Same point |
| `topics/STOPBOARD.md` 192 | 24 to 32 ms | Fair as an estimate. The fast end omits the maker's −20 % (19.4 ms). The slow end is not a limit: 45 ms is our own stress case |
| `studies/holdarm/parts.py` 16 | The size 80 factor (1.21 to 1.59) is used for other sizes | The added time does not scale with t1. The file marks it as an estimate |
| `RECOMMENDATION.md` 113 | 20 ms brake, "so buy a fast one" | No maker we found guarantees that grip time. Fit the clamp and measure |
| `replication/cutoff/README.md` 65 | Published time plus 20 % is "pessimistic" | It is not, for a 60 to 70 V clamp. That adds about 5 ms before the 20 % |

**Confirmed:** 15, 20, 60, 90 and 70 ms for size 80, the ±20 %, and the doubled opening time when worn. The advice that these brakes are too slow for a landing leg also stands.

## What remains unknown

- **No independent grip time for our brake, or for any 2 to 10 N·m brake, was found.** We ran about a dozen searches in English and German: brake time with varistor, zener or diode, robot joint brake, dissertations. The shared search budget then ran out, so this is a thin search.
- The coil inductance and the current at which size 80 lets go. mayr publishes neither.
- What voltage mayr used in his test, and how far a single brake strays from the mean.
- How wear changes the closing time of a mayr brake.
- How long torque takes to build up after the plate lands, at our speed and with a new lining.
- What circuit is behind Beckhoff's 8 ms.
- Whether the coil insulation and our wiring accept 200 V pulses for life.

## Experiment cards

Cards are proposals. None approves a bench test: hardware work needs the owner's decision first.

### Card 1. How fast does our brake really grip?

- **Why:** every fall distance in the project depends on it.
- **Method:** brake on a bench with a small flywheel and a torque sensor, no arm. Record coil current, coil voltage and torque. Switch off from 8 V with a diode, the 68 V clamp and a 200 V clamp. At least 3 brakes, 30 stops each, cold and warm.
- **Expected by hand:** 90, 25 and 22 ms.
- **Would change our minds:** any stop above 32 ms with the 68 V clamp, or less than 2 ms between 68 and 200 V.
- **Load:** hardware. **Priority:** 1.

### Card 2. What does a 45 ms brake do to the joint?

- **Why:** 45 ms is our own stress case. Brakes of 90 to 108 ms were already simulated, so this is not urgent.
- **Method:** the finished virtual joint with `grip_s` at 19, 25, 32 and 45 ms. Same machines, same faults, 45 ms reset timer with its 34 to 56 ms spread.
- **Expected by hand:** a held load drops about 6, 10, 16 and 32 mm.
- **Would change our minds:** falls or hits on the end stop that do not appear at 32 ms.
- **Load:** heavy. **Priority:** 3.

### Card 3. Is a 200 V clamp worth it?

- **Why:** it may be the cheapest way to shorten every fall.
- **Method:** redo the coil circuit with 100, 150, 200 and 300 V clamps. Add a second coupled winding for eddy currents. Check voltage and energy in both switches.
- **Expected by hand:** 3 to 4 ms saved at 200 V, and less if the iron dominates.
- **Would change our minds:** under 2 ms saved, or no small switch that takes the pulse.
- **Load:** light. **Priority:** 2.

### Card 4. Kendrion High Torque 05 in place of mayr size 80

- **Why:** its closing time is a stated maximum with a clamp. Its torque time is not published.
- **Method:** put 5 N·m, 25 ms, 39 × 10⁻⁶ kg·m² and 12 W into the joint model. Compare falls, shock on the gear and heat.
- **Expected by hand:** a held load drops about 10 mm at 25 ms, against 16 mm at our slow end (60 N·m, 39.5 × t²). Holding power rises by 5.3 W per joint.
- **Would change our minds:** gear shock above its limit, or a time that excludes the torque rise. Ask the maker about that.
- **Load:** heavy. **Priority:** 2.

### Card 5. Does the closing time drift with wear and heat?

- **Why:** the board could watch the time at every start and warn early.
- **Method:** on the bench of card 1, repeat with shims that copy the worn gap and with the coil at 20, 60 and 100 °C.
- **Expected by hand:** about 2 ms faster with a coil 80 °C warmer. Wear: unknown.
- **Would change our minds:** more than 5 ms slower at the worn gap.
- **Load:** hardware. **Priority:** 3.

## Sources opened

**Read directly as text from the PDF**

- mayr B.8981.EN, issues 2022-11 and 2023-11: technical data, switching times, wiring, wear.
- mayr B.8980.EN, 2023-11: switching table only. The Classic series is slower, 55 ms for sizes 50 to 80.
- mayr DC voltage modules K.001.V03.EN: spark quenching unit. ROBA-switch 24 V: switch-off. ROBA-brake-checker B.0286002.EN: switch-off modes.
- Kendrion: High Torque brochure and instructions, Slim PM brochure, PM line instructions. Torque, time tables and their conditions.
- Kendrion INTORQ BFK457 and BFK458 instructions: switching times.
- Beckhoff AM8000 manual: brake tables and definitions. Nidec Digitax SF data sheet: brake table.
- Blumenthal, Zimmer and Stieren 2022: test bench and section 6.2. Its graphs were not readable as text.
- KEB COMBITRON 91 sheet: explains AC-side and DC-side switching, no times by size.
- Liu and Sun 2024, dual-winding brake: 0.50 to 0.62 s, simulation of a much larger brake. Not used.

**Read through a web page reader, not word by word**

- Baek et al. 2026 in *Machines*. Check table 8 before quoting it further.
- Lenze knowledge base article. Machine Design article. US 11975944 B2.
- US 10016895 B2 (robot axis brakes): defines response time and gives no milliseconds.
- Tech Briefs article by a SEPAC engineer, 2018: about 10 ms for permanent-magnet brakes, 60 to 100 ms for a 3 inch spring brake. A general remark, not used.
- A humanoid supplier's article on joint brakes: general ranges only, not used.

**Could not be used**

- Refused, missing or rate-limited: Fuji Electric, Siemens, Schneider, Kollmorgen and Miki Pulley pages, and the maxon brake sheets. Search summaries gave times for some of them. They are left out because we did not see the originals.
- KEB COMBISTOP and Yaskawa tables came through scrambled, so no value is quoted.
