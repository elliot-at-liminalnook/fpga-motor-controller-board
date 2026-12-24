# Review of the motor heat pages

*Written 2026-12-23. An attack on [m8325s](m8325s.md), [similar](similar.md), [magnets](magnets.md) and [drive](drive.md). Reading and hand arithmetic only. Nothing was measured or run.*

## Verdict

**The code reading and the arithmetic hold up well. The optimistic conclusions about motor cooling do not.**

1. **The M8325s page missed the maker's own cooling rule.** The maker's motor guide cuts current to 50% with "Good airflow" and 30% with "No airflow". For this motor that is **30 A and 18 A**, not 40 A in still air. At 18 A our bad-day hold at 15:1 (20.3 A) fails.
2. **The similar-motors page left its worst motor out of its spread.** The maxon EC 90 flat is in finding 11 but not in the "1.3 to 2.7 K/W" range. Scaled the same way it gives about **5.7 K/W**. Our bad day allows 2.73.
3. **So "published tests support holding our load at 15:1" is too strong.** The honest statement is: likely on expected values, unproven, and open on a bad day. Card A of the similar-motors page must come before buying motors in quantity.
4. **The drive page's main finding is right and should be acted on.** Lowering `servo.max_current_A` does move the heat cut-back. But its summary table ignores that finding.
5. **The sensor error is right, and there is an easier fix than the page offers.** An existing moteus setting can correct it at 110 °C without new firmware.

## Terms

- **Thermal resistance, K/W:** degrees of rise per watt of heat. Lower is better.
- **Taper:** the temperature range over which a drive lowers its current before it stops.
- **d current:** current that makes no torque. Negative d current pushes against the magnets.
- **Bad day:** our pessimistic case, with a weak motor, 30% more winding resistance and twice the gear friction.

## Objections that change a decision

### 1. The maker publishes a much lower still-air figure

- **What we found:** the tab named "Torque derating" in the [maker's motor guide](https://docs.google.com/spreadsheets/d/12vzz7XVEK6YNIOqH0jAz51F5VUpc-lJEs3mmkWP1H4Y). Its columns are forced air 1, good airflow 0.5, no airflow 0.3. The values are flat from 0.025 to 0.7 of the speed scale.
- **For this motor:** the guide lists 60 A, with a note that ratings need "Extremely good forced air cooling". So 0.3 × 60 = 18 A and 0.5 × 60 = 30 A.
- **It was also in a source the page opened.** [Forum topic 6219](https://discourse.odriverobotics.com/t/tip-importance-of-motor-torque-current-derating-to-avoid-overheating/6219) gives the same 70% and 50% cuts. The page took only the burned-out D6374 from it.
- **What it implies:** 18 A makes 1.5 × 0.032 Ω × 18² = 15.6 W in a 110 °C winding. An 85 °C rise is then 5.5 K/W. From 40 A the page gets 1.11 K/W. **The maker's two still-air figures disagree about five times in heat.**
- **Against 15:1:**

| Case, motor paying all friction | Needs | 18 A allows? |
|---|---:|---|
| Expected | 16.1 A | yes, 12% spare |
| Bad day | 20.3 A | **no, 11% short** |
| Bad day, motor carries the load only | 15.5 A | yes, 16% spare |

- **How sure:** high that the tab says this. Low that it was measured on an M8325s: one curve serves all 11 motors in the guide, and it gives no temperatures.
- **What to change:** the page should not say that our cooling guess "survives a rough check". It survives one of two maker figures and fails the other.

### 2. The published spread is wider than the page says

- **Claim attacked:** [similar.md](similar.md), "The published spread, scaled by us, gives 1.3 to 2.7", and "the harshest of them leaves no room".
- **What was left out:** the [maxon sheet](https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/38/EC-90-BLDC-MOTOR-SPEC.pdf), lines 17, 18 and 31: 1.91 and 2.6 K/W, 600 g.
- **The page's own weight rule:** 1.516 × (0.646 / 0.600)^(2/3) = 1.59 K/W. The sheet totals 4.51. That is **2.8 times worse than the rule**. The worst motor in the page's table is 1.6 times worse.
- **Scaled to 840 g:** 1.27 × 2.83 × the page's own factor 1.58 = **5.7 K/W**. That fails the bad day (2.73). It also just misses the expected limit (5.63).
- **Fair counterpoint:** a maker's rating may be cautious, and the sheet does not state the mounting. That is a reason to label the row, not to leave it out. At 600 g it is also closer in weight than any U8.
- **What to change:** give the spread as 1.3 to 5.7 K/W. Say plainly that the top end is a maker's rating.

### 3. The drive page's summary table shows currents our settings forbid

- **Claim attacked:** [drive.md](drive.md), the row "Same method, our robot's voltage, 40 °C air".
- **Problem:** the row assumes boards at 100 °C (x1) and 60 °C (n1, c1). Those temperatures lie inside the taper. With our limits the firmware does not allow the listed currents there.
- **By hand, with the page's own formula and our 60, 20 and 5 A:**

| Board, cooling | Table says | Our settings allow |
|---|---:|---:|
| x1, 12 V fan | 43 A | about 40 A |
| n1, 5 V fan | 11.6 A | about 9.6 A (the page's finding 5) |
| c1, 5 V fan | 10.6 A | at most 5 A, by the setting itself |
| c1, no fan | 3.0 A | about 2.5 A |

- **Check, x1 at 40.3 A:** heat = 1.522 + 0.136 × 40.3 + 0.01145 × 40.3² = 25.6 W. Board = 40 + 2.1 × 25.6 = 93.8 °C. Allowed = 60 − 80 × 3.8 / 15 = 39.9 A.
- **Meaning:** the heavy joint still has room. The table should carry a fifth row, because it is what a hurried reader will copy.

### 4. There is a simpler fix for the temperature sensor

- **Claim attacked:** [m8325s.md](m8325s.md), "Set the moteus motor limit to about 95 °C" or change the firmware.
- **The misreading is real.** We repeated the sum through the 32-step table in `fw/thermistor.h`. A real 110 °C reads 94.8 °C. A reading of 110 °C means 127 °C.
- **Missed option:** `servo.motor_thermistor_ohm` can be set (`bldc_servo_structs.h:570`). At a real 110 °C the sensor is 776 Ω. The value that makes moteus read 110 °C there is 776 × e^(4050 × 0.000744) = **about 15,800 Ω**.
- **Result by hand:** a stop at a real 110 °C, within about 1 °C, and a cut from about 87 °C.
- **Its cost:** the drive reads high when cool, about 35 °C at a real 25 °C. That error is on the safe side.
- **Check either fix with resistors first,** as card B on that page describes. Do not apply both.

### 5. The 85 A total is not a separate magnet danger

- **Claim attacked:** [magnets.md](magnets.md), "The real magnet risk", item 3.
- **The code reading is right.** d and q are limited separately, at 60 A each (`bldc_servo_control.h:1094-1104`).
- **The conclusion is overstated.** The d part, which opposes the magnets, still stops at 60 A. That is the page's own 21% case. The q part adds local stress at a magnet's edge, so the total matters somewhat. But 85 A is only 6% above the maker's 80 A.
- **It also needs a failed clamp:** the supply must reach 46.3 V, and our clamp starts below 42 V.
- **What to change:** rank it well below a winding short or a drive fault.

### 6. The "60 A passes for every grade" result depends on one inductance

- **Claim attacked:** [magnets.md](magnets.md), hand calculation table.
- **What it omits:** the page quotes a user's 14.3 µH and says 60 A would then cancel 31%. It does not carry that into the table.
- **By hand, N52 at 100 °C:** 1 − 0.8 × 0.69 = 0.448. Field = 1.311 × 0.448 / (1.332 × 10⁻⁶) = 441 kA/m. The strength left is 441 kA/m. **That is 100%, not 82%.**
- **Fair counterpoint:** the maker allows 80 A for 3 s. That makes a hot, plain N52 magnet unlikely, but it does not exclude one.
- **What to change:** the answer "unlikely to hurt" can stay. Add that the worst grade has no room if the user's reading is right.

## Claims checked

*"Upheld" means the source says it and the sum is right. It does not mean the figure is true of our motor.*

| File | Finding | Verdict | Our evidence |
|---|---|---|---|
| m8325s | 1, 2: maker's electrical data and currents | Upheld | [Motor page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html), M8325s table. "NTC 10k 3435" is printed there without labels |
| m8325s | 2: still-air rating | **Corrected** | Objection 1 |
| m8325s | 3: 32.0 mΩ and 14.3 µH | Upheld, low weight | [Post 8](https://discourse.odriverobotics.com/t/high-torque-quasi-quasi-direct-drive-power-supply-questions/12819/8). The maker's [calibration article](https://docs.odriverobotics.com/v/latest/articles/motor-parameters.html) does not say whether switches and cable are included |
| m8325s | 4: users cut from 110 to 130 °C | Upheld | Post 8. In post 4 staff call 50 A the default for this motor. That supports the page's guess that these are profile values |
| m8325s | 5: sensor constant | Upheld, better fix exists | `fw/thermistor.h`, `bldc_servo.cc:333`. Objection 4 |
| m8325s | 6: 82 N·m at "around 40A" | Upheld as a weak user report | Posts 1, 3 and 10: 25:1, a fish scale on a 2 foot pole, 32 A at stall. We could not confirm 54 N·m; it may be in a picture |
| m8325s | 7: friction 0.102 N·m | Upheld | [Student research paper](https://www.mm.bme.hu/sci/tet-i-2021-00012/pdfs/2023/11.pdf), Table 4.3. Torque comes from current, as stated |
| m8325s | 8: 44 mΩ | Upheld | Same paper, Table 4.1 |
| m8325s | 10: 6.6 N·m holding advice | Upheld | [Topic 13205](https://discourse.odriverobotics.com/t/position-hold-torque/13205), post 4. The same post asks for air through the motor for 5 N·m without a belt |
| m8325s | "Cooling guess survives" | **Refuted as worded** | Objection 1 |
| m8325s | `THERMAL.md:101`, 53 W at 30 A | Arithmetic upheld, cause unknown | 1.5 × 0.039 × 900 = 53 W. We did not trace which motor that page meant |
| similar | 1, 2: U8 at 0.5 / 4.2 and 1.1 / 3.5 K/W | Upheld | [Lee and others](https://par.nsf.gov/servlets/purl/10297861), section II-C and Table I. One picture a minute, weighted winding average |
| similar | 3: 3.9 K/W in the knee | Upheld | [Azocar and others](https://pmc.ncbi.nlm.nih.gov/articles/PMC7581510): 83 and 64 °C, 92 °C without the plate |
| similar | 4: standstill factor 1.1 to 1.4 | Arithmetic upheld, **scope corrected** | The page's own maxon row gives 1.58. The factor is a model result. Nobody measured it |
| similar | 5: 17.5 N·m held for 15 minutes | Upheld with one correction | [Paper](https://arxiv.org/pdf/2004.00467), section VI-A, Fig. 10. The authors base torque on a calibrated constant, so it is not a direct torque reading |
| similar | 6: moteus maker's three motors | Upheld | `mpat.html:2764-2870` |
| similar | 7: plastic actuator, 7.77 and 2.27 K/W | Upheld | [Urs and others](https://arxiv.org/pdf/2202.12395), Table 3 |
| similar | 8: fans gave 1.42 times | Upheld, **incomplete** | [Sandia paper](https://www.osti.gov/servlets/purl/1369514), "Forced Air Convection". The same paper gives 1.20 times on a lighter housing. Both 1.42 cases already had a finned housing, so transfer to a bare motor is weak |
| similar | 9: 1.09 to 2.96 K/W in one arm | Upheld, **wrong section** | [RAIPAL](https://arxiv.org/pdf/2611.04334): the test is in section III-B, not III-A |
| similar | 11: maxon figures | Values upheld, **date wrong** | The sheet is the May 2017 edition, not 2012. Objection 2 for its use |
| similar | 12: 142% for 56 s | Upheld from the abstract | The printed "550 C" could be 55 °C with a misread degree sign. That is our guess |
| magnets | Hand sums: 21%, 223 A, 177 A | Upheld | Repeated by hand |
| magnets | Table for magnet grades | N52 and N48H inputs upheld, result **incomplete** | [N52](https://www.arnoldmagnetics.com/wp-content/uploads/2017/11/N52-151021.pdf) and [N48H](https://www.arnoldmagnetics.com/wp-content/uploads/2017/11/N48H-151021.pdf) sheets. Objection 6 |
| magnets | 2, 3: saturation nearer 5% than 25% | Upheld as an estimate | The maker's fit gives the MAD8318 100% at 57.83 A. How far that fit was tested is unknown |
| magnets | 7: seller limits by grade | supermagnete upheld | [Table](https://www.supermagnete.de/eng/physical-magnet-data). The second seller was not opened |
| magnets | 8: 85 A | Code upheld, risk **corrected** | Objection 5 |
| magnets | 10: hot magnets are the weak case | Upheld | [Torino paper](https://iris.polito.it/bitstream/11583/2985704/1/ECCE2023_safeStateModes.pdf), section II-D. Simulated car motors |
| magnets | 11: damage can feed itself | Upheld as a stated possibility | [Chalmers report](https://publications.lib.chalmers.se/records/fulltext/248962/local_248962.pdf), introduction. Not a measurement |
| magnets | 12: 80 °C in the maker's tool | Upheld | `mpat.html`, all motors we read there use 80 |
| drive | 1: ratings and the 25 °C deduction | Upheld | [Maker's post](https://blog.mjbots.com/2025/09/11/updated-moteus-output-specifications/). We repeated n1 best (26.7 A), x1 bare (27 A) and x1 best (64 A) |
| drive | 2: summary currents | **Corrected** | Objection 3 |
| drive | 3, 4: 36 A or 32 A stalled; simulated fans | Upheld | `moteus_hw.cc:590-627` |
| drive | 5: our limit moves the taper | **Upheld, important** | `bldc_servo_control.h:1021-1029`, `heat.py:18`. We repeated 15.2, 9.6 and 7.4 A |
| drive | 6: dead fan on an n1 | Upheld as an estimate | 1.7 A gives 61.4 °C, and the taper allows about 1.7 A there. Even without friction the arm needs 3.2 / (14 × 0.0615) = 3.7 A |
| drive | 7: bare c1 starts cutting at idle | Upheld as an estimate | 40 + 11.3 × 0.986 = 51 °C |
| drive | 8: plate against fan | Upheld | `mpat.html` cooling tables |
| drive | 9: hot gate driver | Upheld for the 2020 board | [Maker's post](https://blog.mjbots.com/2020/09/16/optimizing-moteus-fet-drive-strength/). DRV8353 sheet, PDF page 16: warning 130 to 170 °C, shutdown 150 to 190 °C |
| drive | 10: no board rating; x1 to 100 °C | Upheld | [Issue 68](https://github.com/mjbots/moteus/issues/68), [x1 post](https://blog.mjbots.com/2025/05/01/moteus-x1/) |
| drive | 11: junction guard from 1.2.0 | Upheld | `CHANGELOG.md`, 1.2.0, 2026-11-09 |
| drive | 12: fan speed register | Upheld | `registers.md`, 0x072 and 0x074. The pin must be set to `pwm_in` |

## Where the four pages disagree

| Topic | Page A | Page B | Which to use |
|---|---|---|---|
| Heavy joint hold at 15:1 | drive.md: 15.6 and 19.2 A | m8325s.md and similar.md: 16.1 and 20.3 A | **16.1 and 20.3 A.** The lower pair is for one-stage gears (`passes.csv`). The real gear has two stages (`points.csv`) |
| Standstill factor | m8325s.md: 2, or 1.414 | similar.md: 1.1 to 1.6 | Neither alone. Use two resistances, as card C of similar.md says |
| Magnet temperature | magnets.md: 82 °C, from a 110 °C winding | m8325s.md: the stop really acts at 127 °C | Until the sensor is fixed, use 40 + 0.6 × 87 = **92 °C**. The 0.6 is still a guess |
| Winding sensor | m8325s.md: reads about 15 °C low at 110 °C | similar.md: may sit on a cool winding, 4 to 18 °C low | **They add.** A winding could be about 19 to 33 °C hotter than the drive reports. similar.md names both errors but does not total them |

## What to do, in order

1. Re-run the drive heat table with 60, 20 and 5 A. It is a light job, and drive.md card 1 describes it.
2. Add the maker's 18 A and 30 A to the M8325s page and to the 15:1 decision.
3. Plan airflow through the **motor**. The maker's own guide makes it worth 1.7 times the current (30 against 18 A).
4. Measure the hottest winding of one M8325s, held still, before buying more. The pass line is 2.7 K/W.
5. Correct the sensor by the resistance setting or by a lower limit. Prove it with resistors.

## What we did not check

- **Contrary evidence is under-searched.** One web search ran, for tests of this motor, and found none. The shared search budget then ran out before we could look for per-phase stall tests and measured magnet damage.
- **The US shop page** refused us (error 429), as it refused the researchers.
- **The derating tab's origin.** It names no motor, temperature or test.
- **m8325s:** the July 2025 user configuration and the 15 forum topics listed as "nothing new". We did not repeat finding 9.
- **similar:** finding 10, the project poster, and the sources listed as read but unused. Our graph reading for finding 5 is by eye, like theirs.
- **magnets:** findings 4 and 5, the N42 and N42SH sheets, and the 80% working point, which is a guess.
- **drive:** finding 13's fan count, the claim that a command torque limit would act in every mode, and any behaviour of real boards.
- **The heat study itself.** We read its inputs and stored results. We did not run it.
