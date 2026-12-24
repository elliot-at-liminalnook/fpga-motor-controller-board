# Is the M8325s still the best first motor?

*2026-12-23. Reading and hand arithmetic only. We measured nothing. A second agent reviewed this page and a third corrected it; see "Changed after review".*

## The answer

**Yes: buy one M8325s first, as a motor on test, not as a proven choice.** The joint is as drawn: 9 cells, 15:1, moteus x1 with a fan, 17.28 N·m held.

- **It is the only motor here that passes our bad day on paper, and only by about 1%.** That pass assumes a cooling figure nobody has measured.
- **It wins on torque per ampere, not on heat.** It gives 0.083 N·m/A. The two closest rivals give 0.069 and 0.066, so they ask the x1 for more current than it can hold on a bad day.
- **The strongest rival is the TQ ILM85x23, wired delta-parallel.** By data sheet it makes 17% less heat and has far more speed room. At 15:1 it falls about 4% short on x1 heat on a bad day. At 16:1 it just passes, by about 2%. It needs a housing, and we found no price for that wiring.
- **The MAD 8318 is a comparison motor, not a full backup.** Its cooling was measured. On a bad day it needs about 8% more current than the x1 can hold, however well the motor is cooled.
- **We cannot say which of the M8325s and MAD 8318 runs cooler.** The answer flips anywhere from 1.3 to 3.7 K/W, and our guess for the M8325s lies mostly inside that range.

**Do not buy a set of 24, or a leg's worth, before the two tests under "What would change our mind".**

*K/W: degrees of rise per watt; lower is better. Km: torque per square root of heat; higher is better. Frameless: a bare rotor and stator that you build into your own housing. Star and delta, serial and parallel: ways to connect the same coils; delta-parallel gives the most speed per volt. Bad day: motor 10% weak, 30% more resistance, twice the gear friction, a hotter drive.*

## The motors side by side

| | M8325s | MAD 8318, 120 KV | TQ ILM85x23, delta-parallel | TQ ILM-E85x13, star-parallel | maxon EC 90 flat, 600 W | maxon DT 85 M |
|---|---|---|---|---|---|---|
| Price, one | $149 | $198 + $49 shipping | **not found**; €634 star-serial, no sensors | €244 | €306 | €379, sensor ring €209 |
| Mass | 840 g | 646 g | 620 g, frameless | 356 g, frameless | 988 g | 741 g with steel flange, 517 g without; frameless |
| Thermal resistance | **not published** | 1.52 K/W total; 0.31 with a big fan | **not published** | **not published** | 0.89 + 0.87 K/W | 0.3 + 1.1 to 2.4 K/W |
| Rotor inertia, kg·cm² | **not published**; 5.4 is our estimate | 5.85 | **0.98** | **0.62** | 5.1 | **0.65** |
| Winding temperature sensor | 10 kΩ, constant 3435 | none found | option, no price | PT1000 | none listed | 5 kΩ, constant 3490 |
| Angle sensor | magnet on shaft | none | Hall option, no price | Hall | Hall | sold separately |
| Torque per ampere, N·m/A | **0.083** | 0.069 | 0.066 | 0.071 | 0.071 | 0.116 |
| Km, N·m/√W | 0.44 (0.38 at 32 mΩ) | 0.39 (0.46 at 15 mΩ) | **0.48** | 0.34 | 0.26 | 0.33 |
| Heat to hold 17.28 N·m, cold copper | 9.3 W (12.3) | 11.5 W (8.3) | **7.7 W** | 15.1 W | 25.7 W | 15.9 W |
| Speed room at 15:1, expected | 9% | 19% | **about 34%** | about 8% | 6% short | **fails** |
| Bad day at 15:1 | passes by 1% if cooling is as guessed | fails: x1 heat | fails: x1 heat, by about 4% | fails: speed | fails: heat and speed | fails: speed |
| Verdict | **buy one** | compare | price it, check 16:1 | too weak here | fails | later, with another winding |

Prices exclude tax. Euro and dollar prices are not converted. The first two speed margins and the M8325s bad day come from the project's own calculation. The rest are ours by hand.

## Hand sums

**1. Torque the motor must hold.** Two-stage gear friction from `studies/legratio/parts.py`: 11.9% of load plus 0.609 N·m.
- Expected: (17.28 × 1.119 + 0.609) / 15 = **1.33 N·m**. At 0.083 N·m/A that is 16.0 A.
- Bad day: (17.28 × 1.238 + 1.217) / 15 = 1.507 N·m. A 10% weak motor needs the current of 1.507 / 0.9 = **1.67 N·m**, or 20.2 A.

**2. Heat.** Km = Kt / √(1.5 R), with peak amps and one-phase resistance. Heat = (torque / Km)².
- M8325s: 0.083 / √(1.5 × 0.024) = 0.437, so 9.3 W. At 32 mΩ: 12.3 W.
- MAD 8318: 0.0692 / √(1.5 × 0.0208) = 0.392, so 11.5 W. At 15 mΩ: 8.3 W, or 7.7 W with the 115 rpm/V printed beside that 15 mΩ.
- ILM85x23: 0.066 / √(1.5 × 0.0125) = 0.482, matching the printed 0.48. So 7.7 W.
- ILM-E85x13: Km 0.342 is printed, so 15.1 W.
- EC 90: 0.0707 N·m/A and 0.0484 Ω give 0.262, so 25.7 W.
- DT 85 M: 0.1158 N·m/A and 0.080 Ω give 0.334, so 15.9 W.

**3. How bad may the cooling be?** Air 40 °C, winding limit 110 °C, so 70 °C of rise. Copper at 110 °C resists 1.33 times more than at 25 °C.

| Motor | Allowed, expected | Allowed, bad day | Known or likely, hottest winding held still |
|---|---:|---:|---|
| M8325s, 24 mΩ | 5.7 K/W | 2.8 K/W (2.4 with our 20 °C taper) | 1.3 to 2.7 scaled from others; 5.5 if the 18 A guide is literal |
| M8325s, 32 mΩ | 4.3 | 2.1 | the same |
| MAD 8318, 20.8 mΩ | 4.6 | 2.2 | 1.5 to 3.0 |
| MAD 8318, 15 mΩ | 6.3 | 3.1 | the same |
| ILM85x23 | 6.8 | 3.3 | unknown; depends on the housing you build |
| EC 90 flat, 600 W | 2.0 | 1.0 | 1.76 counted once, 2.65 counted twice |

- Example: 70 / (9.3 × 1.33) = 5.7. Bad day: (1.67 / 0.437)² × 1.3 = 19 W, so 70 / (19 × 1.33) = 2.8.
- "Counted twice" is our caution. Held still at the worst angle, one phase carries the full peak and makes twice its average heat. We therefore count the winding-to-case part twice, as the heat report does.

**4. What the 18 A guide means as cooling.** 1.5 × 0.024 × 18² = 11.7 W cold, 15.5 W hot. From 25 to 110 °C that is 85 / 15.5 = **5.5 K/W**. The maker's 40 A free-air figure means about 1.1 K/W the same way. The two cannot describe the same test.

**5. When does the MAD 8318 run cooler than the M8325s?** When the M8325s's hottest winding is above these values:

| MAD resistance | If the MAD's 1.516 is counted twice | If counted once |
|---|---:|---:|
| 20.8 mΩ, 11.5 W | 3.7 K/W | 1.9 K/W |
| 15 mΩ, 8.3 W | 2.7 | 1.35 |
| 15 mΩ and 115 rpm/V, 7.7 W | 2.5 | 1.25 |

Example: 11.5 × 1.516 / 9.3 = 1.9. This uses 24 mΩ for the M8325s. At 32 mΩ every value drops by a quarter.

**6. Speed on an empty 9-cell battery.** Usable phase voltage at our chosen 20 kHz switching: 9 × 2.9 × 0.95 × 0.88 / √3 = **12.6 V**. The motor needs ⅔ Kt × speed, plus current × resistance, combined at right angles with the inductance voltage. The burst must also spin up the rotor, so a light rotor needs less current.
- **ILM85x23 at 15:1:** torque 2.67 for the load + 0.17 drag (scaled guess) + 0.16 for the rotor = 3.0 N·m, about 46 A. 8.8 V and 3.3 V combine to 9.4 V. Bad day: 58 A and 10.1 V.
- **ILM-E85x13 at 15:1:** about 44 A, 11.6 V. Bad day: about 56 A and 13.3 V. Fails.
- **EC 90 at 15:1:** about 50 A. 11.6 V and 6.6 V combine to 13.4 V. Fails by 6%. At 12:1 it needs 12.0 V and passes, but holds with 40 W and overheats.
- **DT 85 M at 15:1:** ⅔ × 0.1158 × 180 = 13.9 V. Over the limit before any current flows. At 12:1 it needs 16.9 V, and at 10:1 and 8:1 about 16 to 17 V.

**7. Can the x1 hold the current on a bad day?** Our x1 simulation (`studies/package/heat.json`, pessimistic x1, fan, 20 kHz, full 9 cells) allows 25.6 A if the burst is 2 times the hold, and 20.9 A if it is 3 times. We read between them.

| Motor and gear | Hold | Burst / hold | x1 allows | Result |
|---|---:|---:|---:|---|
| M8325s, 15:1 | 20.3 A | 2.8 | 21.9 A | passes, 8% spare |
| MAD 8318, 15:1 | 24.2 A | 2.7 | 22.2 A | **8% short** |
| ILM85x23, 15:1 | 25.4 A | 2.3 | 24.3 A | **4% short** |
| ILM85x23, 16:1 | 23.8 A | 2.3 | 24.2 A | passes, 2% spare |

The MAD passes this check if a brake or easing move leaves the motor carrying the load alone: 18.5 A.

**8. What resistance can the M8325s have before speed fails?** The bad day at 15:1 needs 12.47 of 12.6 V, which leaves 1.0%.
- Our bad day already uses 24 × 1.3 = 31.2 mΩ. The spare voltage allows about 1.9 mΩ more, so the limit is a true **33 mΩ** cold.
- If the motor is really 32 mΩ and we still add 30% on top, it needs 0.008 × 1.3 × 1.21 × 56.7 A = 0.72 V more. It then fails by about 4%, at any cooling.
- In the expected case 32 mΩ still passes, with about 5% spare.

**9. Rotor inertia felt at the joint, 15:1, motor alone.** M8325s 5.4 × 225 = 0.12 kg·m². ILM85x23 0.98 × 225 = 0.022. DT 85 M 0.65 × 225 = 0.015. This decides how hard a leg lands.

## Findings

**1. maxon's 600 W flat motor has full data and still fails our joint.**
- *Value:* 0.89 K/W winding to housing, 0.87 housing to air, 125 °C winding limit, 5,100 g·cm², 988 g, 1.62 N·m continuous.
- *Heat:* counted twice, the winding settles near **138 °C** in 40 °C air. Counted once, it settles near 98 °C and would pass. Speed at 15:1 fails either way, without field weakening (extra current that buys speed), which our project leaves off.
- *Conditions:* maker's data at 25 °C air and 1,620 rpm; the sheet says "ventilated". We found no standstill rating.
- *Source:* [maxon catalogue page 329, February 2025](https://www.maxongroup.com/medias/sys_master/root/9406693408798/Cataloge-Page-EN-329.pdf), lines 5, 10, 13, 16 to 22, 31; [product page 607937](https://www.maxongroup.com/maxon/view/product/607937), €306.41. The product page prints 0.849 K/W, not 0.89.
- *Type:* maker's specification, then estimate. *Confidence:* high on data, medium on the heat failure, medium-high on speed.
- *Affects:* `studies/gearing/catalog.py` (not listed there).

**2. The TQ ILM85x23 in delta-parallel is the strongest rival we found.**
- *Value:* 66 mN·m/A, 25 mΩ and 78 µH between terminals, Km 0.48, 0.98 kg·cm², 620 g, 10 pole pairs, 8.31 N·m peak at 20% torque loss, 2.57 N·m rated. The rated torque's mounting is not stated.
- *Source:* [servo-kit sheet Rev 0414](https://www.tq-group.com/filedownloads/files/products/robodrive/data-sheets/en/DRVA_DB_Servo-Kits_ILM_EN_Rev0414_Web.pdf), "Basic data" and "Delta-parallel"; [ILM85x23 data sheet Rev 201](https://www.tq-group.com/filedownloads/files/products/robodrive/extended_data-sheets/DRVA_DB-ILM-Kits_ILM85x23_Rev201.pdf), page 2, lists delta-parallel as an available variant. Price: [TQ shop](https://robodriveshop.tq-group.com/en/ILM85x23-VSS/311567-286841), €633.94 star-serial, no sensors, 7 to 9 weeks.
- *Against it:* no published thermal resistance, more x1 current (sum 7), and your own housing, shaft and bearings.
- *Type:* maker's specification, then estimate. *Confidence:* high on data; medium on the 15:1 and 16:1 results, which rest on 2 to 4%.
- *Affects:* `studies/legratio`, `studies/gearing/catalog.py`, `topics/LEGRATIO.md`. None of them lists this motor.

**3. TQ's cheaper ILM-E line has temperature sensors, but no winding that fits this joint.**
- *Value:* the ILM-E85x13 star-parallel costs €244.38 with Hall sensors and a PT1000. It fails the bad day on speed.
- *Value:* the ILM-E85x23 costs €257.01 with the same sensors and Km 0.503. Its fastest winding gives 124 mN·m/A, which needs 14.9 V at 15:1 before any current flows. We have 12.6 V. No delta-parallel version is listed.
- *Source:* [ILM-E sheet Rev 0107](https://www.tq-group.com/filedownloads/files/products/robodrive/data-sheets/en/DRVA_DB_Servo-Kits_ILM-E_EN_Rev0107_Web.pdf); shop pages [ILM-E85x13 VSP](https://robodriveshop.tq-group.com/en/ILM-E85x13-VSP/332806-332539) and [ILM-E85x23 VDS](https://robodriveshop.tq-group.com/en/ILM-E85x23-VDS/332813-332545), both 6 to 8 weeks.
- *Type:* maker's specification, then estimate. *Confidence:* high.
- *Affects:* a delta-parallel ILM-E85x23 would be worth asking about. So would a 12-cell robot.

**4. The maxon DT 85 M is the best-documented motor, but does not fit 9 cells.**
- *Value:* 0.3 K/W winding to housing; 1.1 K/W to air in an aluminium housing on a 210 × 210 × 10 mm plate, 2.4 with only its flange; 650 g·cm²; 155 °C winding limit; 2.19 N·m continuous at 1.1 K/W.
- *Source:* [maxon catalogue page 251, June 2026](https://www.maxongroup.com/medias/sys_master/root/9569224228894/Catalog-Page-EC-Frameless-DT-85-M-2026-EN.pdf), lines 5 to 31 and note 1; [product page 740953](https://www.maxongroup.com/maxon/view/product/740953), €378.62.
- *Way out:* the sheet offers other windings on request. One near 110 rpm/V would scale 16.9 V down to about 11 V at 12:1. Its price is unknown.
- *With such a winding at 12:1:* 24.8 W cold. In a metal housing (2 × 0.3 + 1.1 = 1.7 K/W) it reaches about 93 °C. On its flange alone it reaches about 150 °C. On a bad day it passes our 110 °C in neither.
- *Type:* maker's specification; the speed failure is our estimate. *Confidence:* high on data and on 15:1, medium on lower ratios.
- *Affects:* `topics/LEGRATIO.md`, `topics/GEARING.md`.

**5. The MAD 8318 is the only cheap rival with measured heat data, and that data has gaps.**
- *Value:* 1.516 K/W in still air, 0.311 with a large desk fan, heat store 735.5 J/K, 5.85 × 10⁻⁴ kg·m².
- *What 1.516 means:* the tool multiplies the whole motor's heat by it and calls the result winding temperature. It does not treat one hot phase separately. The file does not say where the temperature was measured.
- *Its 80 °C limit:* the tool stops this motor at 80 °C, not our 110. It uses 80 for many motors, so this looks like a default, not a MAD rating. At 80 °C the allowance falls to 2.9 K/W expected and 1.4 K/W on a bad day.
- *Source:* `vendor/moteus/docs/mpat.html:2792-2816` and `1794-1860`. Price: [reseller page](https://ozrobotics.com/shop/mad-components-8318-ipe-120kv-efficient-drone-motor/).
- *Type:* measured by a drive maker; code reading. *Confidence:* medium.
- *On our joint:* 15:1 passes the expected case with about 19% spare. On a bad day it passes only if the motor carries the load alone, by about 8% (`studies/legratio/points.csv`, our calculation).
- *Affects:* `topics/PACKAGE.md:82`, `topics/LEGRATIO.md`.

**6. The MAD 8318 has a resistance doubt as large as the M8325s's.**
- *Value:* the drive maker's article gives **15 mΩ** and 115 rpm/V, from a lab supply and voltmeter. Its performance tool uses **20.8 mΩ** and 120 rpm/V. The M8325s doubt is 24 against 32 mΩ.
- *Source:* [moteus calibration article, April 2025](https://blog-575.pages.dev/2025/04/24/improving-motor-constant-calibration-in-moteus), motor table, "line to center" (read on a mirror address); `mpat.html`, class `MAD8318`.
- *Type:* measured, two values. *Confidence:* high that both are printed, low on why they differ. The article states its method, so 15 mΩ is the better supported. The review saw 29 mΩ in a search extract, which would fit 14.5 mΩ per phase. The page refused both of us, so that is unverified.
- *Meaning:* switching motors would not remove the doubt. A four-wire test would.
- *Affects:* `studies/gearing/catalog.py`, MAD8318 row.

**7. A drive's own resistance reading is not proof at this size.**
- *Value:* the article's new method had 2% average error, 18% spread and 53% worst case, leaving out one bad pair.
- *Limit:* the often-quoted 55% error belongs to that pair: the small moteus c1 on the MAD 8318. The article blames a change special to that drive and does not state the direction in its text. It tells us nothing about the ODrive S1 that read 32 mΩ on an M8325s.
- *Source:* as finding 6. *Type:* measured by a drive maker. *Confidence:* medium for the errors. We have no evidence on the S1's error.
- *Affects:* `library/heat/m8325s.md` finding 3, `joint/outside/data.py`.

**8. The 18 A guide covers the expected hold and not the bad day.**
- *Value:* 16.1 A needed, 18 A allowed; 20.3 A on a bad day.
- *Conditions:* the guide applies one general 30% rule to a 60 A figure that assumes extremely good forced air. We did not find that it was tested on this motor. No air temperature is given.
- *Meaning:* for **heat**, a limit in amps already includes the true resistance. For **speed**, 24 or 32 mΩ still matters (sum 8).
- *Source:* [ODrive motor guide](https://docs.google.com/spreadsheets/d/12vzz7XVEK6YNIOqH0jAz51F5VUpc-lJEs3mmkWP1H4Y), first tab; the 30% curve is as quoted in the [heat report](../heat/REPORT.md), finding 5.
- *Type:* maker's specification. *Confidence:* high on the comparison, low on what 18 A represents.
- *Affects:* `topics/LEGRATIO.md`, `topics/PACKAGE.md`.

**9. Scaling cooling by mass does not settle anything.**
- *Value:* three maxon flat motors, scaled to 840 g by the same rule, give 2.1, 2.9 and 5.7 K/W.
- *Arithmetic:* 2.65 × (988/840)^⅔ = 2.95. (2 × 0.923 + 0.675) × (638/840)^⅔ = 2.10.
- *Meaning:* a rule that gives a spread of 2.7 times cannot decide a 2.4 K/W pass line. Only the test can.
- *Source:* finding 1; [product page 607950](https://www.maxongroup.com/maxon/view/product/607950); heat report for the third.
- *Type:* maker's specification, our scaling. *Confidence:* low.
- *Affects:* `library/heat/REPORT.md` finding 4.

**10. Tecnotion's motor is too slow.**
- *Value:* QTR-A-105-34: 0.25 K/W winding to mounting face, 964 g. The fastest winding reaches 1,028 rpm at 48 V and continuous torque. We need 1,719 rpm at 15:1.
- *Source:* [data sheet](https://inelso.ru/upload/specs/QTR-A-105.pdf), version 1.2, page 17, reseller copy. No public price found. Not rechecked in review.
- *Type:* maker's specification. *Confidence:* medium-high. *Affects:* nothing now.

**11. The M8325s maker still publishes no thermal resistance and no rotor inertia.**
- *Value:* the motor page lists 24 mΩ, 9.9 µH, 0.083 N·m/A, 40 A free air, 60 A forced air, 80 A for 3 s, and neither of those two.
- *Source:* [ODrive motor page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html), M8325s table and footnotes.
- *Type:* maker's specification. *Confidence:* high for that page.
- *Affects:* `joint/outside/PARTS.md`.

## Something on our side to fix

- `studies/gearing/catalog.py` uses 20.8 mΩ for the MAD 8318 without noting the 15 mΩ measurement.
- The ratio study does not include the ILM85x23 (finding 2).
- The bad day adds 30% to resistance. The project does not say how much of that covers "we have not measured it". After a four-wire reading, the measured part should come out. This decides whether a 32 mΩ motor passes (sum 8).
- The DT 85 M's sensor constant is 3490. moteus fixes 4050, so it would misread this motor too ([heat report](../heat/REPORT.md), finding 1).

## What would change our mind

| Result on one M8325s | Then |
|---|---|
| Hottest winding held still under 2.4 K/W, and true resistance up to 31 mΩ | Keep it |
| 31 to 33 mΩ | Passes the bad day on speed only if the reading replaces the 30% allowance. Rerun the ratio study first |
| Over 33 mΩ | Fails the bad day on speed at 15:1, at any cooling. Look at 14:1 with the brake or an easing move carrying the friction |
| Over 2.4 K/W | Fails the bad day on heat. Try airflow through the motor, and test a MAD 8318 on the same plate |
| A delta-parallel ILM85x23 with a temperature sensor at an acceptable price, and the full check passes at 16:1 | Build one beside the M8325s, most of all for legs |
| The robot moves to 12 cells | Recheck the ILM-E85x23 and the DT 85 M. Both were stopped by speed |

**Why not buy the MAD now?** The M8325s has its own pass line, so its first test needs no rival. Buying both at once saves waiting and costs about $247 more. That is the owner's choice.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

| Question | Why it matters | Method | By hand | Would change our minds | Load, priority |
|---|---|---|---|---|---|
| **A. 24 or 32 mΩ?** | Decides hold heat and top speed | Unpowered bench motor. Four-wire test on all three lead pairs, at room temperature. Then compare with the x1's own reading | 48 mΩ between leads | Over 62 mΩ between leads | Hardware, first |
| **B. Hottest winding, held still?** | Decides keep or change | Heat report's card A: clamped motor, 16 and 20 A, sensor on each phase, 90 minutes. Repeat with a fan | 20 A in 25 °C air: about 43 °C rise | Over 2.4 K/W | Hardware, first |
| **C. Does the ILM85x23 pass the full check?** | It may beat the M8325s | Add the delta-parallel winding to the ratio study, 14:1 to 18:1, with x1 heat and a guessed housing mass | 15:1 fails x1 heat by 4%; 16:1 passes by 2% | Passes 16:1 or 17:1 with over 5% spare | Light, first |
| **D. Does 32 mΩ fail on speed?** | Sets card A's pass line | Rerun 15:1, 20 kHz with 32 mΩ, with and without the extra 30% | 4% short with it, under 1% spare without | A different sign in either case | Light, first |
| **E. Which motor runs cooler?** | Hand sums cannot tell | M8325s and MAD 8318 on the same plate, same torque, a sensor on each phase, 90 minutes | Too close to call | Over 20% difference in rise | Hardware, only if B exceeds 2.4 |
| **F. Rotor inertia?** | Landing force and stopping | Hang the free rotor on a two-wire pendulum and time the swings | 5.4 kg·cm² | Under 4 or over 7 | Hardware, medium |

Keep everyone out of reach of a powered or loaded joint.

## Limits of this page

- Margins of 1 to 4% are smaller than the errors in our inputs. Read them as "too close to call", not as pass or fail.
- Sum 7 rests on our own x1 heat simulation. No x1 was measured.
- Our model keeps full motor voltage on the bad day although the motor is 10% weak. That is slightly harsh on speed.
- Drag for the TQ motors is scaled by mass from the MAD 8318. TQ does not publish it.
- Gear friction is the project's estimate, the same for every motor.
- The M8325s price and mass ($149, 841 g) are in the maker's guide sheet. The shop refused us, so stock is unknown.
- We did not price housing, shaft and bearings for frameless motors. They add mass and cost.
- Kollmorgen's TBM2G guide refused access. maxon's installation manual was not reachable.
- We looked for thermal resistance on T-Motor, CubeMars, MyActuator and SteadyWin bare motors with one general search and found none. That is not proof that none exists.

## Sources opened

- maxon: catalogue pages 329 (2025) and 251 (2026), DT brochure, product pages 607937, 607940, 607950, 740953 and 759875. Sensor ring price: search extract of product page 805434 only.
- TQ: servo-kit sheets Rev 0414 and ILM-E Rev 0107; data sheets ILM85x13, ILM85x23 and ILM-E85x23; five shop pages.
- Tecnotion: QTR-A 105 data sheet, reseller copy.
- ODrive: motor page, motor guide sheet.
- moteus maker: calibration article (mirror address), `mpat.html` in our vendor folder.
- MAD 8318: two reseller pages; neither prints electrical data as text.
- Project: heat `REPORT.md`, `similar.md`, `m8325s.md`; `studies/gearing/catalog.py` and `front.py`; `studies/legratio/parts.py`, `sweep.py` and `points.csv`; `studies/package/sweep.py`, `supply.py` and `heat.json`; `joint/outside/PARTS.md`; `topics/LEGRATIO.md`.

## Changed after review

**Accepted from the [review](motor-choice-REVIEW.md), each checked at its source:**
- Added the ILM85x23, which the first version missed. TQ's own sheet confirms the delta-parallel version exists.
- Withdrew the single 3.7 K/W switching rule. The answer flips anywhere from 1.3 to 3.7.
- Added that 32 mΩ is a speed problem as well as a heat problem.
- Added the tool's 80 °C limit for the MAD 8318.
- Corrected the EC 90 to 138 °C, and said that its heat failure depends on counting the winding twice.
- Corrected the DT 85 M mass: 741 g includes the steel flange.
- Withdrew the guess that a 33% error on the ODrive S1 "would not be surprising".

**Changed from what the review said:**
- *ILM85x23 burst.* The review used 3.84 N·m and 58 A. That figure includes the M8325s's heavy rotor. With TQ's own rotor it is about 3.0 N·m and 46 A expected, and 58 A on a bad day.
- *ILM85x23 as "stronger".* True for heat and speed. The review did not check the drive. At 15:1 on a bad day our x1 model falls 4% short.
- *32 mΩ "fails at any cooling".* True only if 30% is still added on top of a measured 32 mΩ. Without that it passes by under 1%.
- *Test the MAD 8318 side by side from the start.* We keep the M8325s first, because its pass line needs no rival and the MAD fails the bad day on x1 current anyway.

**New in this version:** the x1 current check (sum 7), the resistance limit of 33 mΩ (sum 8), and TQ's cheaper ILM-E line with prices (finding 3). It replaces the dearer ILM85x13 in the table. Speed sums now use our 20 kHz switching (12.6 V, not 12.9 V).

**Still open:** the M8325s's cooling, resistance and inertia; what the MAD's 1.516 K/W measured; a price for the delta-parallel ILM85x23.
