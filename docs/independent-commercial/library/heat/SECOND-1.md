# Second check 1 of 3: do the sources say it?

*2026-12-23. Reading and hand arithmetic only. Nothing was measured or run. Checks [REPORT](REPORT.md).*

**Most of the report's main changes stand, but four need a correction.**

1. The drive-taper problem (finding 3) can be fixed with settings alone. No firmware patch is needed.
2. With the sensor fix in place, the cooling pass line is about 2.3 K/W, not 2.4.
3. The maker did not publish "18 A" for this motor. It is our product of a general rule and one rating.
4. The n1's firmware floor should be 1.2.1. Our Package page says "1.1 or newer". The maker calls 1.1.0 and 1.1.1 erroneous.

*K/W: degrees of rise per watt. Taper: the temperature range where the drive lowers its current. Junction: the hot spot inside a power switch.*

"Uphold" means the source says it and the sum is right. It does not mean the figure is true of our motor.

## Verdicts

| Finding | The change | Verdict | My evidence |
|---|---|---|---|
| 1 | Set `servo.motor_thermistor_ohm` to about 15,800 | **Uphold** | Maker's page prints "NTC 10k 3435". A user's drive also holds beta 3435. moteus fixes 4050, also on today's main branch. I repeated the sum |
| 2 | Narrow the motor taper; pass line 2.4 K/W | **Uphold with correction** | Formula confirmed in code. With finding 1's fix the line is about 2.3 K/W |
| 3 | Rerun the heat study with 60, 20, 5 A | **Uphold** | Code, defaults and `heat.py:18` all confirmed. 9.6 A repeated by hand |
| 3 | Fix it by changing our firmware | **Uphold with correction** | Shorter temperature margins do the same job, see below |
| 4 | Buy one M8325s and measure it first | **Uphold with correction** | No thermal figure for it found. "Measured in the hottest winding" is wrong: that step is calculated |
| 5 | Use 18 A and 30 A as the maker's figures | **Uphold with correction** | The factors 0.3 and 0.5 are published for motors in general. 18 and 30 A are our multiplication |
| 5 | Plan airflow through the motor | **Uphold** | Maker's guide, plus a user test where a ducted fan worked and a side fan did not |
| 6 | Treat a stopped arm fan as a fault | **Uphold** | Cooling table confirmed. 1.7 A repeated by hand. The settings fix raises it to about 5.1 A |
| 7 | Allow for 32 mΩ | **Uphold as a reason to measure only** | The value is there. The maker warns that low test current hurts accuracy on such motors |
| 8 | Keep 60 A; magnets probably safe | **Uphold with correction** | N52 inputs confirmed. The 100 °C result stretches data given for 20 to 60 °C |
| 9 | Expect 5% torque loss, not 25% | **Not upheld as a design input** | A fair guess from four other motors. No source gives it for this one. Card F must decide |
| Table | n1 needs firmware 1.2.0 | **Uphold with correction** | Use 1.2.1 or newer |

## Details

### Finding 1: the sensor

- **Constants.** The [motor page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html) prints "NTC 10k 3435" without naming the 3435. [Post 8](https://discourse.odriverobotics.com/t/high-torque-quasi-quasi-direct-drive-power-supply-questions/12819/8) removes the doubt: its settings list `r_ref` 10000 and `beta` 3435 at 25 °C.
- **Code.** `fw/thermistor.h` has `B = 4050` and a 10 kΩ partner resistor. `bldc_servo.cc:1437` puts the sensor on the high side for the x1. The [current main branch](https://raw.githubusercontent.com/mjbots/moteus/main/fw/thermistor.h) is the same.
- **As delivered, real 110 °C.** The sensor is 776 Ω. The reading is 4096 × 10000 / 10776 = 3801. That lies between table steps of 84.8 and 99.2 °C, and gives 94.8 °C.
- **As delivered, reading 110 °C.** The sensor is about 525 Ω, which is a real 127 °C.
- **With 15,800 Ω.** A real 110 °C reads 110.8 °C. A real 90 °C reads 93.3 °C. A real 25 °C reads 35 °C.
- **Not covered:** the sensor's tolerance, its place in the motor, and whether it touches the hottest winding.

### Finding 2: the motor taper

- **Code.** `bldc_servo_control.h:1007-1031` gives 60 + f × (−20 − 60). Here f runs from 0 at 90 °C to 1 at 110 °C. The report is right.
- **Correction.** The two changes interact. After the sensor fix, 20.3 A is allowed up to a *reading* of 99.9 °C. That is a real 98.2 °C.
- **By hand:** (98.2 − 40) / (19.28 W × 1.288) = **2.34 K/W**. Our model's 2.55 fails by more.
- **With a 5 °C taper:** 20.3 A lasts to a real 106.2 °C, so about 2.60 K/W, not 2.65.
- **Use 2.3 K/W** as the pass line for card A with the 20 °C taper.

### Finding 3: the drive taper, and a fix without firmware

- **Confirmed.** Delivered limits are 100 A (n1), 20 A (c1) and 120 A (x1), at `bldc_servo_structs.h:673-679`. The heat study used those. `PACKAGE.md:136` sets 20, 5 and 60 A.
- **n1 by hand:** at 9.6 A the board makes 1.603 + 1.027 + 1.405 = 4.04 W. It sits at 40 + 4.1 × 4.04 = 56.5 °C. The firmware allows 20 − 40 × 6.5 / 25 = 9.6 A there.
- **The report's fix** is to change our firmware so our limit acts after the factory taper.
- **A simpler fix.** Both margins are ordinary settings (`bldc_servo_structs.h:539, 556`). Shorten them so the new line lies exactly on the factory line:

  new margin = old margin × (our limit − end current) / (factory limit − end current)

| Board | Our limit | `servo.temperature_margin` | `servo.fet_junction_temperature_margin` |
|---|---:|---:|---:|
| x1 | 60 A | 15 × 80 / 140 = 8.6 °C | 25 × 80 / 140 = 14.3 °C |
| n1 | 20 A | 25 × 40 / 120 = 8.3 °C | 25 × 40 / 120 = 8.3 °C |
| c1 | 5 A | 25 × 8 / 23 = 8.7 °C | 25 × 8 / 23 = 8.7 °C |

- **Check, n1:** the taper starts at 75 − 8.33 = 66.7 °C. The factory line gives 100 − 120 × 16.7 / 25 = 20 A there. The two lines meet, and have the same slope of 4.8 A per °C.
- **So the drive never allows more than the factory does,** and never more than our own limit. The n1's endless hold returns to about 15 A.
- **One catch.** After power-up the junction guess starts at the start of its taper (`CHANGELOG.md`, 1.2.0). A shorter margin starts that guess hotter. Short bursts in the first minute may be cut more. Leaving the junction margin alone avoids that, but keeps part of the problem.
- **This is hand reasoning.** The heat study must run it before anyone uses it.

### Finding 4: other motors

- **Lee and others: values confirmed.** [Table I](https://par.nsf.gov/servlets/purl/10297861) gives 0.5 and 4.2, then 1.1 and 3.5 K/W. The test put 8 A through two leads for 65 minutes.
- **Wording.** They did not publish a hottest-winding resistance. They used a weighted total for the windings. The "1.3 to 2.7 in the hottest winding" is our scaling, times our standstill factor.
- **maxon: newer figures exist.** The report's sheet is the May 2017 edition: 1.91 and 2.6 K/W. The maker's [product page](https://www.maxongroup.com/maxon/view/product/323772) now lists 1.57 and 2.7 K/W, 600 g, and says the motor is discontinued.
- **Effect:** 4.27 K/W in total instead of 4.51. Scaled the report's way: 1.27 × (4.27 / 1.59) × 1.63 = about 5.6, not 5.7. The conclusion does not move.
- **An unread lead.** The report says no outrunner's standstill winding heat is published. One [user test](https://discourse.odriverobotics.com/t/motor-torque-and-temperature-measurements-for-keda-6364-motors-and-mosfet-temperature-rise/356) put a thermocouple in a KEDA 6364 winding, held still, at 30, 40 and 55 A. The numbers are in a picture I could not read. The author warns that the windings heat unevenly.

### Finding 5: the maker's still-air currents

- **Confirmed.** The [guide](https://docs.google.com/spreadsheets/d/12vzz7XVEK6YNIOqH0jAz51F5VUpc-lJEs3mmkWP1H4Y) lists the M8325s at 60 A, 24 mΩ and 841 g. Its note says ratings need "Extremely good forced air cooling". The "Torque derating" tab gives 1, 0.5 and 0.3.
- **Correction.** That tab names no motor and no temperature. Its lowest speed is 0.025 of the scale, so it says nothing about standing still.
- **Do not write "the maker says 18 A".** Write "the maker's general rule would give 18 A".
- **The motor page's 40 A is specific to this motor.** It outranks the general rule as a specification, though it too has no conditions.
- **Airflow must go through the motor.** In a [user test](https://discourse.odriverobotics.com/t/testing-forced-air-cooling-with-a-5060-motor/483) of a 5060 motor held at 40 A, a fan from the side still reached about 85 °C. A ducted fan settled near 60 °C. In the KEDA test above, a fan aimed at the motor helped only a little.

### Finding 6: the dead fan

- **Table confirmed:** 11.7 K/W bare and 4.1 K/W with the 5 V fan (`mpat.html:3039-3045`).
- **By hand at 1.7 A:** 40 + 11.7 × 1.83 = 61.4 °C. The firmware allows 20 − 40 × 11.4 / 25 = 1.8 A. It agrees.
- **With the settings fix** about 5.1 A remains. That covers the expected 4.5 A, but not the bad day's 6.0 A. The fan alarm is still needed.
- **The drive can read fan speed** through registers 0x072 and 0x074 (`registers.md:759-792`).

### Finding 7: 32 mΩ

- **Confirmed:** 0.03200 Ω and 14.34 µH, marked valid, with a 10 A test current.
- **Missed by the report.** The maker's [calibration article](https://docs.odriverobotics.com/v/latest/articles/motor-parameters.html) says low test currents can hurt accuracy, above all on low-resistance motors. It does not say whether cable and switches are included.
- **Result:** keep card E. Do not change `data.py` on this reading.

### Finding 8: magnets

- **Confirmed on the [N52 sheet](https://www.arnoldmagnetics.com/wp-content/uploads/2017/11/N52-151021.pdf):** 1.45 T, at least 875 kA/m, −0.12 and −0.62% per °C.
- **Limit:** the sheet says those two rates were measured between 20 and 60 °C. The report's 100 °C result goes beyond that and should say so.
- **The short:** 9.96 V / 44.7 mΩ = 223 A, of which 177 A opposes the magnets. The sum is right.
- Nothing here changes a purchase or a setting.

### Finding 9: torque at 60 A

- **The comparison is real.** The maker's fit gives the MAD8318 no loss at 57.8 A and the be8108 about 25%. I repeated both from `mpat.html:1893, 2797-2870`.
- **The step to our motor is not sourced.** It rests on four motors and one published inductance.
- **Result:** keep 5% as the model's guess. Do not relax the bad day or the gear ratio on it.

### Firmware version

- The [change log](https://raw.githubusercontent.com/mjbots/moteus/main/CHANGELOG.md) calls 1.1.0 and 1.1.1 erroneous releases. **The n1 gate-drive fix is in 1.1.2.** So "1.1 or newer" in `PACKAGE.md:24` could admit a drive without it.
- 1.2.0 adds the junction guard that our heat figures need.
- 1.2.1, of 2026-12-04, fixes register replies that were dropped or cut short. A stop board that reads the drive depends on those.
- **Still open for the n1:** a fix for a small current-reading step near zero is listed as unreleased. The maker says it showed most on the n1 since 1.1.0.

### Report's table of contradictions

- `PACKAGE.md:153`, `PACKAGE.md:23` and `ROBOTPACK.md:181`: the pages say what the report claims.
- `THERMAL.md:13`: upheld. 140 − 25 = 115 °C at our 60 A limit, and 125.7 °C as delivered.

## Not checked

- The Sandia fan test beyond its two figures, 1.25 and 1.77 W/K. It used a finned housing, so it transfers badly to a bare motor.
- The thermal papers used only in the detailed pages.
- `heat.json` and `passes.csv` as results. I read their inputs and rows, and ran nothing.
- Web pages were read through a tool that extracts text. The PDFs and code were read directly.
