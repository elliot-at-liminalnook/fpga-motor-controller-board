# Heat limits of the bought drive boards: moteus x1, n1 and c1

*Written 2026-12-23. Reading and hand arithmetic only. We measured nothing and ran nothing.*

*Corrected on 2026-12-23. Where this page and [REPORT](REPORT.md) differ, use REPORT. The robot rows in the first table ignore our own current limits. With them, by hand and with fans: x1 about 40 A, n1 9.6 A, c1 5 A at most. The n1 needs firmware 1.2.1 or newer.*

## The answer

**The heavy joint's x1 still looks fine on heat with its fan. The n1 on the arm and the c1 in the fingers have far less room than our pages say, because our own current limits make the firmware cut earlier.** Nobody outside the maker has published a heat test of these three boards that we could find. Our search was cut short, so that is weak evidence.

| | x1 | n1 | c1 |
|---|---:|---:|---:|
| Maker's rating, bare / best cooling, 24 V | 25 / 62 A | 9 / 26 A | 5 / 15 A |
| Air and board temperature that reproduce it (our deduction) | 25 / 100 °C | 25 / 60 °C | 25 / 60 °C |
| Same method, our robot's voltage, 40 °C air, turning, with a fan | 43 A | 11.6 A | 10.6 A |
| Same, no fan | 17.5 A | **0.9 A** | 3.0 A |
| Board starts to cut its own current at (thermistor) | 90 °C | **50 °C** | **50 °C** |
| Board stops the motor at (thermistor) | 105 °C | 75 °C | 75 °C |

*Amps are the peak of one motor phase. Robot rows: x1 at 37.8 V and 20 kHz with the 12 V fan, n1 the same with the 5 V fan, c1 at 24 V and 30 kHz with a 5 V fan. The maker lists fan brackets for the x1 and n1, but none for the c1. All are hand estimates from the maker's heat table. A stalled x1 holds less than a turning one, see finding 3.*

**Four things to act on:**

1. **Do not use `servo.max_current_A` as the everyday current limit until the heat study is run again with it.** The heat study used the delivered 100 A on the n1. The settings list says 20 A. By hand, the n1's endless hold falls from about 15 A to about 9.6 A.
2. **On a hot day, a dead fan on an n1 lets the arm drop.** In 40 °C air the bare n1 keeps about 1.7 A with our setting. The arm needs 4.5 A. In a 25 °C room it still holds.
3. **A bare c1 in 40 °C air is already warm enough to start cutting while it does nothing.** Its idle heat alone brings it to about 51 °C.
4. **Watch the fan.** The firmware can report fan speed. We found no page of ours that uses it.

## Terms

- **Thermistor**: the board's one temperature sensor.
- **Junction**: the hot spot inside a power switch. The firmware estimates it.
- **Taper**: the range of temperature over which the drive lowers its current, before it stops.
- **K/W**: degrees of warming per watt of heat. Lower is better.
- **Stalled**: torque without turning. One or two switches then take most of the heat.

## What it would change in our design

- **Keep the delivered `servo.max_current_A` on the n1 and c1, and limit current another way.** One way is the torque limit sent with each command (firmware limit code 102). We did not check that it acts in every mode, including the hold after lost commands. The cost is real: the delivered limits protect the motor's magnets less if a command is wrong.
- **Or change one line in our own firmware.** Compute the taper from the board's factory current, then apply the joint's limit afterwards. That gives both protections. This is the cleaner fix.
- **Do not simply raise `derate_current_A`.** That holds the current up until the fault temperature, where all torque stops at once. It turns a slow fade into a drop.
- **Treat "fan stopped" as a fault with a deadline.** The bare boards warm with a time constant of about 120 s. The joint has tens of seconds to reach a rest pose and close its brake.
- **Give the finger drives moving air, or prove they need none.** The maker's table falls from 11.3 to 2.55 K/W with a 5 V fan. We saw no ready-made bracket for the c1.
- **Compare a fanless x1 with a fan-cooled n1 for the light arm joints.** It costs about the same and removes the fan as a failure point (see "Against").
- **Budget the idle heat.** 24 drives switching with no torque make about 38 W. Their fans take about 21 W more. Together that is about 58 W before anything moves.

## Findings

### 1. The maker's ratings assume cool air, 24 V and a turning motor

- **Value:** bare / best cooling, peak phase amps: c1 5 / 15, n1 9 / 26, x1 25 / 62.
- **Conditions:** 24 V, default switching rate. The post does not state air temperature, or whether the motor turns.
- **Source:** maker's blog, 2025-09-11, [Updated moteus output specifications](https://blog.mjbots.com/2025/09/11/updated-moteus-output-specifications/). Default air temperature in the maker's calculator is 25 °C (`vendor/moteus/docs/mpat.html:611-613`).
- **Hand check:** heat = k0 + k1·I + k2·I², from the calculator's table, which has no separate stalled case. n1, best cooling: (60 − 25) K / 3.0 K/W = 11.7 W. At 24 V and 20 kHz the table gives 1.049 + 0.103·I + 0.011·I², so I = 26.7 A. The rating is 26 A. The same sum gives n1 bare 9.4 A, c1 5.5 and 14.8 A, x1 bare 27 A and x1 best 64 A.
- **Evidence:** maker's specification. The 25 °C air and the turning motor are our deduction.
- **Confidence:** high for the ratings, medium for the deduction. All six agree within 10%.
- **Affects:** `EVIDENCE-DRIVES.md:112`, `CLAIMS.md:81`.

### 2. At our voltage and air temperature the ratings fall by a third to nine tenths

- **Value:** the third and fourth rows of the table above.
- **Hand check, n1 with the 5 V fan:** (60 − 40) / 4.1 = 4.88 W. At 37.8 V and 20 kHz, between table columns, heat is 1.603 + 0.107·I + 0.01525·I². So I = 11.6 A.
- **Hand check, n1 bare:** (60 − 40) / 11.7 = 1.71 W. Switching alone uses 1.60 W of it. So I = 0.9 A.
- **Hand check, x1 with the 12 V fan:** (100 − 40) / 2.1 = 28.6 W, against 1.522 + 0.136·I + 0.01145·I². So I = 43 A.
- **Hand check, c1 bare, 24 V:** (60 − 40) / 11.3 = 1.77 W, against 0.986 + 0.107·I + 0.051·I². So I = 3.0 A.
- **Note:** the maker's "best cooling" for the n1 is 3.0 K/W. The 5 V fan in the same table is 4.1 K/W. With that fan the 24 V, 25 °C figure is about 22 A, not 26.
- **Source:** `vendor/moteus/docs/mpat.html:2566-2586` (c1), `3019-3045` (n1), `3108-3137` (x1).
- **Evidence:** estimate from the maker's measured table. The maker describes the method in [Measuring thermal parameters empirically](https://blog.mjbots.com/2025/06/26/measuring-thermal-parameters-empirically/). It states no spread and no number of boards.
- **Confidence:** medium. The table is one maker's data, and we interpolate in voltage.
- **Affects:** `topics/PACKAGE.md`, `topics/THERMAL.md`.

### 3. A stalled x1 holds little more than half its rating

- **Value:** 36 A held with a locked rotor and a fan, against the 62 A rating. With a more cautious constant it would be 32 A.
- **Conditions:** the comment gives no voltage, switching rate or air temperature.
- **Source:** maker's code comment, `vendor/moteus/fw/moteus_hw.cc`, lines 624-627.
- **Evidence:** maker's closed-loop check of its own estimator. The wording does not say whether a real board was held at 36 A.
- **Confidence:** medium.
- **Affects:** `topics/THERMAL.md:31`, which already quotes it. Our own simulation gives 42 A expected and 34 A pessimistic, at 37.8 V and 15 kHz.

### 4. The maker measured pulses on real boards, but only simulated the fan in the junction fit

- **Value:** locked-rotor pulses up to 111 A on the x1, 57 A on the n1 (at 36 V) and 20 A on the c1 (at 36 V). Other voltages, up to 54 V on the x1, were kept back as a check of the fit.
- **Conditions:** 15 and 60 kHz, with 30 and 45 kHz kept back. Automated fixture, late September to mid October 2026. The comments refer to a camera.
- **What it does not cover:** the comments say the fit must read above "every measured cooling and simulated fans". So the junction estimate under a fan rests on simulated fans. The fan's effect on the whole board is a separate figure in the calculator.
- **Source:** `vendor/moteus/fw/moteus_hw.cc:433-661`.
- **Evidence:** measured by the maker, reported in code comments. No raw data was found.
- **Confidence:** high that the text says this. Medium on what it implies for a fan-cooled board.
- **Affects:** `topics/THERMAL.md:158`.

### 5. Our current limit moves the taper, and our heat study did not include that

- **Claim:** the firmware's allowed current is `max + f × (derate_current − max)`. Here f runs from 0 at the start of the taper to 1 at the fault temperature. `max` is `servo.max_current_A`. Lowering it therefore lowers the allowed current at every temperature inside the taper.
- **Source:** `vendor/moteus/fw/bldc_servo_control.h:1021-1029`. Delivered values: `bldc_servo_structs.h:539-546` and `673-686`. The heat study's values: `independent/commercial/studies/package/heat.py:18`, with n1 at 100 A and −20 A. Our settings: `topics/PACKAGE.md:136`, with 60, 20 and 5 A.
- **Hand check, n1 with fan, 37.8 V, 40 °C air, holding for ever:**

| Setting | Allowed current meets board heat at | Board |
|---|---:|---:|
| Delivered 100 A | about 15.2 A | 67.6 °C |
| Our 20 A | **about 9.6 A** | 56.5 °C |

- **Hold followed by a double burst:** the study gives 13.8 A. By hand, the delivered setting reproduces it: the board sits at 64.5 °C and a 27.6 A burst is allowed up to 65.1 °C. With 20 A the same rule gives about 7.4 A.
- **What it does to the chosen arm joint (n1, be8108, 14:1):**

| | Expected | Bad day |
|---|---:|---:|
| Hold / burst (`passes.csv`) | 4.5 / 13.3 A | 6.0 / 16.5 A |
| Board while holding | 49.8 °C | 51.5 °C |
| Burst allowed up to, our 20 A | 54.2 °C | 52.2 °C |
| Room left | 4.4 K | **0.7 K** |
| Drive-heat margin on file | 185% | 98% |

- With 10% more heat, as the bad day assumes, the board reaches 52.6 °C and the burst is cut slightly, to about 15.8 A.
- **Heavy joint (x1, 60 A):** a 60 A pulse is now cut from an estimated 115 °C instead of 125.7 °C. At 15:1 the standing burst is about 38 A on a bad day (twice the 19.2 A hold). Its limit drops by about 8 K. We expect it still to pass. We did not prove it.
- **Evidence:** code reading plus estimate.
- **Confidence:** high on the formula. Medium on the amps, which use one thermistor temperature for the whole board, as the study did.
- **Affects:** `topics/PACKAGE.md`, `topics/ROBOTPACK.md`, `topics/THERMAL.md`.

### 6. A stopped fan takes the arm below its load

- **Value:** at 37.8 V, 20 kHz and 40 °C air, a bare n1 settles near **1.7 A** with our 20 A setting. With the delivered 100 A it settles near 5.1 A.
- **Need:** 4.5 A expected, 6.0 A on a bad day. So the delivered setting survives a dead fan on the expected day only.
- **In a 25 °C room** the bare board holds 4.5 A at 53 °C, where our setting still allows about 15 A.
- **Hand check:** 40 + 11.7 × (1.603 + 0.107·1.7 + 0.01525·1.7²) = 61.4 °C. The firmware allows 1.7 A at 50 + 0.625 × (20 − 1.7) = 61.4 °C.
- **Speed of it:** 11.7 K/W × 10.3 J/K = 120 s time constant.
- **x1 for comparison:** bare, at 15:1 and 15.6 A, the board reaches about 92 °C. The taper allows that. On the bad day it needs 19.2 A and gets about 17 A. The junction limit may cut earlier while stalled.
- **Evidence:** estimate from maker's tables and firmware code.
- **Confidence:** medium.
- **Affects:** `topics/PACKAGE.md`, `topics/ROBOTSTOP.md`, `topics/FAULTTREE.md`.

### 7. The bare c1 is at its limit in warm air

- **Value:** idle, torque on, 24 V, 30 kHz, 40 °C air: 40 + 11.3 × 0.986 = **51 °C**. The taper starts at 50 °C.
- **Example finger at 13:1 (1.5 A hold, 3.6 A burst):** the board sits at 54.3 °C. With our 5 A limit the drive allows 3.64 A there. That is no margin. The file lists 128%.
- **At 9.5:1 (2.0 / 4.9 A):** the board sits at 55.9 °C and only 3.1 A is allowed. The file lists this row as passing.
- **In a 25 °C room** the 13:1 finger's board is near 39 °C and nothing is cut.
- **Evidence:** estimate. The finger settings were never run, and the finger is still undecided.
- **Confidence:** medium.
- **Affects:** `topics/PACKAGE.md:136`, `RECOMMENDATION.md:70`, `studies/package/passes.csv`.

### 8. The flat metal plate does almost nothing. The fan does the work

| K/W, whole board | Bare | Plate | Plate and 40×40×30 mm sink | 5 V fan | 12 V fan |
|---|---:|---:|---:|---:|---:|
| c1 | 11.3 | 11.2 | – | 2.55 | – |
| n1 | 11.7 | 9.8 | 7.2 | 4.1 | – |
| x1 | 8.1 | 8.6 | 6.0 | 2.8 | 2.1 |

- **Fan power:** 0.67 W for the 5 V fan and 1.25 W for the 12 V fan.
- **Source:** `mpat.html:2582-2586`, `3039-3045`, `3130-3137`. The maker's own claim is that a 5 V fan gives "typically around double" the current of still air: [moteus cooling fans](https://blog.mjbots.com/2025/07/22/moteus-cooling-fans/).
- **Evidence:** maker's measurement (table) and vendor claim (sentence).
- **Confidence:** high that the maker reports it. The table supports the claim: the n1 goes from 9.4 to about 22 A at 24 V and 25 °C.
- **What it does not cover:** a fan inside a closed joint housing. The fan then blows the housing's own warm air, and "ambient" is the housing air. We found no figure for that.
- **Affects:** `topics/PACKAGE.md:83`, `topics/THERMAL.md:100`.

### 9. The gate driver can be hotter than the switches, and the thermistor does not sit on it

- **Value:** 73 °C on the gate driver against 64 °C on the switches at 24 V, and 86 against 74 °C at 32 V. After the maker's tuning: 69 against 56 °C, and 78 against 61 °C.
- **Conditions:** 8 A, motor turning slowly, no heatsink, thermal camera, an older moteus board (2020). Air temperature and switching rate are not given.
- **Source:** [Optimizing moteus FET drive strength](https://blog.mjbots.com/2020/09/16/optimizing-moteus-fet-drive-strength/).
- **Why it matters:** that driver was a DRV8323, which the c1 uses too. The n1 and x1 use a DRV8353 ([maker, 2026-08-20](https://blog.mjbots.com/2026/08/20/moteus-n1-gate-drive-strength-fix/)). Our boards run at a higher voltage, where the gap was larger.
- **Its own protection:** the DRV8353 warns at 130 to 170 °C and shuts off at 150 to 190 °C, chip temperature. Its rated operating limit is 150 °C. Source: DRV8353 data sheet, PDF page 16. The firmware reads both flags (`drv8323.cc:208, 221`), but a warning is not reported as a fault by default (`drv8323.h:231`).
- **Evidence:** measured by the maker on another board.
- **Confidence:** high for that board, low for x1, n1 and c1.
- **Affects:** `topics/THERMAL.md`, which models only the six switches.

### 10. The maker gives no temperature rating for the board as a whole

- **Value:** parts rated at least −40 to 85 °C, and no rated bounds for the board (maintainer, 2024-08-15). The x1 came later and is described as rated for a board temperature up to 100 °C.
- **Sources:** [moteus issue 68](https://github.com/mjbots/moteus/issues/68); [moteus x1](https://blog.mjbots.com/2025/05/01/moteus-x1/).
- **Side effect of 100 °C:** the maker warns about the older 70 °C sense magnets and about printed plastic near 60 to 65 °C. It suggests a fault setting of 65 °C for printed mounts. With the delivered 15 °C taper the x1 would then start cutting at 50 °C, like an n1.
- **Evidence:** maker's statement.
- **Confidence:** high.
- **Affects:** `topics/PACKAGE.md`, `topics/STARTER.md`. Magnets belong to another page.

### 11. The junction guard exists only from firmware 1.2.0

- **Value:** released 2026-11-09. Older firmware watches only the thermistor, which reads late and at one place.
- **After every power-up** the guess starts at the start of the taper and settles in about a minute, so short pulses are weaker.
- **Source:** `vendor/moteus/CHANGELOG.md`, firmware 1.2.0; [releases](https://github.com/mjbots/moteus/releases).
- **Consequence:** our heat numbers apply only to a drive with 1.2.0 or newer. The package page asks for 1.1 or newer on the n1. The stop board resets drives, so the weaker minute follows every stop. The package already keeps this setting on.
- **Evidence:** maker's documentation.
- **Confidence:** high.
- **Affects:** `topics/PACKAGE.md:24`, `topics/THERMAL.md:163`.

### 12. The drive can report fan speed

- **Value:** registers 0x072 and 0x074 give the period of a pulse input. The maker documents them for fan speed, down to about 460 rpm.
- **Conflict:** the 5 V GH7 fan and the 12 V fan use pins C and D of the second connector (aux2). A second encoder there may want the same pins. We did not check our wiring.
- **Source:** `vendor/moteus/docs/protocol/registers.md`, 0x072 to 0x074; the fan post above. That 2025 post says speed was not yet read. The registers came later.
- **Evidence:** maker's documentation.
- **Confidence:** high that the register exists. We found no example of anyone using it.
- **Affects:** `topics/TELEMETRY.md`, `topics/FAULTTREE.md`.

### 13. Idle heat adds up over 24 joints

- **Value:** x1 1.52 W and n1 1.60 W each at 37.8 V and 20 kHz with zero current.
- **Hand check:** 8 × 1.52 + 16 × 1.60 = 37.8 W. Fans: 8 × 1.25 + 16 × 0.67 = 20.7 W. Total 58.5 W.
- **Conditions:** every drive switching, every fan at full speed. A slower rate cuts it: the x1 idles at 1.30 W at 15 kHz.
- **Evidence:** estimate from the maker's table.
- **Confidence:** medium.
- **Affects:** `topics/ROBOTPACK.md`, `topics/PACKAGE.md`.

## Evidence for and against the current advice

**For:**

- The x1 with its 12 V fan has about 43 A of board capacity, turning, at our voltage. The heavy joint holds 15.6 to 19.2 A at 15:1.
- The maker now measures heat on a fixture and guards the junction in firmware.

**Against:**

- The n1's thermistor taper starts at 50 °C. In 40 °C air that leaves 10 K for everything.
- The whole cooling plan leans on one small moving part per joint. The maker lists lower reliability among the costs of cooling (`docs/troubleshooting/limited-torque.md`, Cooling).
- **An x1 without a fan may suit the light arm joints better than an n1 with one.** At the bad-day hold of 6 A, 37.8 V, 20 kHz and 40 °C air, a bare x1 board reaches 40 + 8.1 × (1.522 + 0.136·6 + 0.01145·6²) = 62 °C. Its taper starts at 90 °C, so there is no fan to fail. On our price list it is $175, against $149 + $29 for an n1 with fan (`studies/package/sweep.py`). We did not check its size, its weight, its stalled junction by hand, or its low-current noise.

## Contradictions with our pages

| File and line | It says | The source says |
|---|---|---|
| `topics/ROBOTPACK.md:181` | The arm's drive can hold 13.8 A | True only with the delivered 100 A limit. With the 20 A on our settings list, about 9.6 A for ever, or 7.4 A before a double burst (finding 5) |
| `topics/PACKAGE.md:23` | An n1 can hold 13.8 A | The same |
| `topics/PACKAGE.md:136` | Sets 60, 20 and 5 A, "just above the bad-day burst" | The heat table behind the page used 120, 100 and 20 A (`heat.py:18`) |
| `studies/package/passes.csv`, arm n1 14:1 bad day | Drive heat margin 0.98 | About 0.7 K of room with our setting |
| `studies/package/passes.csv`, finger c1 9.5:1 | Passes, drive heat margin 0.67 | Burst cut from 4.9 to about 3.1 A with our setting |
| `topics/THERMAL.md:13` | The x1 starts cutting 60 A at about 126 °C | True at the delivered 120 A. At our 60 A it starts at 115 °C |
| `topics/PACKAGE.md:24` | Update the n1 to 1.1 or newer | The heat figures need 1.2.0 or newer |
| `topics/THERMAL.md:158` | No outside heat test of the x1 | Right for third parties. The maker did pulse a real x1 to 111 A (finding 4) |

We changed none of these pages.

## What remains unknown

- **Any user's measurement.** We found none for x1, n1 or c1. We read the maker's issue list filtered by "temperature" (five closed issues, no heat data) and its blog's thermal posts. The shared web search ran out after three searches, so forums, videos and papers were not covered.
- **The product pages.** The shop refused us every time (error 429). Any rating or footnote there is unread.
- **Fan life, noise, airflow and part number.** The fan post gives none.
- **Performance in a closed housing**, with dust, or with the fan facing a wall.
- **Spread between boards.** The maker mentions a 10% allowance for unit variation in copper. It gives no sample size.
- **Whether the bench runs of the package noticed the taper.** We did not check if they model board temperature.
- **The gate driver's temperature** on x1, n1 and c1 at 37.8 V.

## Experiment cards

Cards are proposals. None approves a bench test: hardware work needs the owner's decision first.

**1. Run the heat study with our own current limits**
- *Question:* how much do x1, n1 and c1 hold when `max_current_A` is 60, 20 and 5 A?
- *Why:* every drive-heat margin in the package depends on it.
- *Method:* change the first number of each entry in `LIMITS`, `studies/package/heat.py:18`. Run again and compare. Keep the old table.
- *Expected by hand:* n1 with fan at 37.8 V, double burst: about 7.4 A instead of 13.8. Finger at 13:1: about zero margin.
- *Would change our minds:* n1 above 12 A.
- *Load:* light, 20 to 60 s per board by the file's own note. *Priority:* **first**.

**2. Separate the joint's limit from the heat taper in firmware**
- *Question:* does a cap applied after the factory taper restore the hold, without letting the junction get hotter?
- *Why:* it keeps both motor protection and heat room.
- *Method:* small patch near `bldc_servo_control.h:1021-1029`, then the maker's host tests and the heat study.
- *Expected by hand:* the n1 holds about 15 A for ever, and never more than 20 A.
- *Would change our minds:* any case where the junction estimate passes the delivered design's peak.
- *Load:* light. *Priority:* high.

**3. Dead fan on an arm joint**
- *Question:* how long until an n1 can no longer hold 4.5 A?
- *Why:* it sets the deadline for closing the brake.
- *Method:* in simulation, step the cooling from 4.1 to 11.7 K/W at 40 °C air. Later, unplug a real fan with the motor clamped, no load to fall and nobody near.
- *Expected by hand:* the board starts at 49.8 °C and heads for 68 °C. Cutting below 4.5 A starts at 59.7 °C. Time = 120 s × ln(18.2 / 8.3) ≈ 94 s.
- *Would change our minds:* under 30 s, or never.
- *Load:* light, then hardware. *Priority:* high.

**4. One n1 and one x1, stalled, with a separate thermometer**
- *Question:* are the maker's K/W figures right for a board we buy?
- *Why:* everything here rests on one maker's table.
- *Method:* clamped motor, delivered limits, constant current for 10 minutes, fan on and then off. Log the drive's temperature and a thermocouple on the gate driver.
- *Expected by hand, 24 V, 25 °C air:* n1 at 9 A bare settles near 59 °C. At 9 A with the fan, near 37 °C.
- *Would change our minds:* more than 20% off, or a gate driver over 100 °C.
- *Load:* hardware. *Priority:* high, on the first bench day.

**5. Fan in a closed joint**
- *Question:* how warm is the air inside a joint housing?
- *Why:* our 40 °C is room air. The board sees housing air.
- *Method:* a heater of known watts in a printed housing, with and without a vent.
- *Expected:* unknown. No hand figure is honest without a housing design.
- *Would change our minds:* inside air above 45 °C at normal load. By hand the expected arm burst is cut from about 44 °C.
- *Load:* hardware. *Priority:* medium.

## Sources

**Opened, web** (read through a fetch tool that returns a summary, so exact wording may differ)

- [Updated moteus output specifications](https://blog.mjbots.com/2025/09/11/updated-moteus-output-specifications/): ratings, old and new.
- [moteus x1](https://blog.mjbots.com/2025/05/01/moteus-x1/): first ratings, 100 °C board, magnet and plastic warnings.
- [moteus cooling fans](https://blog.mjbots.com/2025/07/22/moteus-cooling-fans/): fan types, pins, the "double" claim. Its chart is an image we did not read.
- [Measuring thermal parameters empirically](https://blog.mjbots.com/2025/06/26/measuring-thermal-parameters-empirically/): method.
- [Thermal modeling, a beginning](https://blog.mjbots.com/2025/06/19/thermal-modeling-for-moteus-and-motors-a-beginning/): what "continuous" means to the maker.
- [Analysis tool](https://blog.mjbots.com/2025/07/03/moteus-performance-analysis-tool/), [version 2](https://blog.mjbots.com/2025/07/17/moteus-performance-analysis-tool-v2/), [command line](https://blog.mjbots.com/2026/03/05/moteus-performance-analysis-tool-cli-mode/): no air temperature stated.
- [FET drive strength](https://blog.mjbots.com/2020/09/16/optimizing-moteus-fet-drive-strength/): camera readings.
- [n1 gate drive fix](https://blog.mjbots.com/2026/08/20/moteus-n1-gate-drive-strength-fix/): the n1's heat table was measured again afterwards.
- [Heat spreader](https://blog.mjbots.com/2020/12/21/new-product-day-moteus-heat-spreader/), [phase current](https://blog.mjbots.com/2020/08/28/up-rating-the-moteus-phase-current/), [limit reporting](https://blog.mjbots.com/2025/08/07/output-limit-reason-reporting/): no heat figures.
- [qdd100 heat test](https://blog.mjbots.com/2020/08/07/up-rating-the-qdd100-beta-thermal-bounds/): time to cut-back on an older actuator in 20 °C air. It does not say whether motor or drive was the limit, so we did not use it.
- [Issue 68](https://github.com/mjbots/moteus/issues/68), [issue 74](https://github.com/mjbots/moteus/issues/74) (stall torque on an r4, no temperatures), [releases](https://github.com/mjbots/moteus/releases), [hardware page](https://mjbots.github.io/moteus/reference/hardware) (peak and power limits only).

**Opened, local**

- `vendor/moteus` at `dfd74db6`: `fw/moteus_hw.cc:430-680`, `fw/bldc_servo_structs.h:530-575` and `668-686`, `fw/bldc_servo_control.h:226-270` and `1000-1035`, `docs/mpat.html` (tables and junction code), `docs/reference/configuration.md:190-262`, `docs/reference/hardware.md`, `docs/protocol/registers.md`, `docs/troubleshooting/limited-torque.md`, `CHANGELOG.md`.
- `docs/datasheets/drv8353.pdf`, PDF page 16, and the thermal text. `library/drv8323.pdf`, thermal lines. `library/fdmt80080dc.pdf`, maximum ratings table: junction limit 150 °C.
- Our pages THERMAL and PACKAGE in part, and `studies/package/heat.py`, `heat.json`, `passes.csv`, `settings.csv`.

**Could not open**

- Shop pages for x1, n1 and c1: error 429 on every try.
- The change history of `moteus_hw.cc`: error 429. So we do not know if release 1.2.0 carries the same heat constants as our copy.
- The switch data sheets for n1 (TPH2R408QM) and c1 (TPN19008QM) were not opened. Their 175 °C limit comes from the maker's comments.
