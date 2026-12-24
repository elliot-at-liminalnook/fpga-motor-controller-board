# Heat: third independent check, by consequence

*2026-12-23. Reading and hand arithmetic only. Nothing was measured or run. Written without reading the other second checks. All currents are the peak of one motor phase.*

## Verdict

**Change the motor sensor setting, the drive's cut-back settings and the firmware version. Buy one motor and test it first. The other findings do not change what a builder should do now.**

Four corrections matter:

1. **The sensor fix is right but incomplete.** A broken or missing sensor reads about −40 °C, so the drive never cuts. No page of ours handles that.
2. **"Fails the bad day" in finding 2 means a cut of about 3%, not a dropped load.** By hand the joint settles near 19.7 A. The load alone needs 15.5 A.
3. **Finding 3 may need no new firmware.** One existing setting, `servo.derate_current_A`, recovers most of the n1's lost current.
4. **A stopped fan needs no speed sensor.** The drive already reports its board temperature.

*Taper: the temperature range where the drive lowers its current. Bad day: weak motor, 30% more winding resistance, twice the gear friction. K/W: degrees of rise per watt.*

## Table

| Finding | Proposed change | Verdict | Main reason |
|---|---|---|---|
| 1 | `servo.motor_thermistor_ohm` about 15,800 | **Uphold with correction** | Sum repeated. Use it on the M8325s only, and add a check for a dead sensor |
| 2 | 5 °C motor taper in place of 20 °C | **Uphold with correction** | Worth doing, mainly for bursts after a long hold. The hold itself hardly changes |
| 3 | Rerun the drive heat table with 60, 20 and 5 A | **Uphold** | The table used 120, 100 and 20 A |
| 3 | Apply our limit after the factory taper, in our firmware | **Uphold with correction** | Try the existing setting first |
| 4 | Buy one M8325s first and measure its hottest winding | **Uphold with correction** | Our pages already say one joint first. The new part is the test. Record K/W, with two pass lines |
| 5 | Plan airflow through the motor | **Not upheld yet** | Decide after the test. Leave room for a duct |
| 6 | Treat a stopped arm fan as a fault | **Uphold with correction** | No page covers it. Use board temperature, with about 90 s to act |
| 7 | Plan for a 32 mΩ winding | **Not upheld** as a design change | The bad day already uses 31.2 mΩ. Keep the cheap four-wire test |
| 8 | Magnets at 60 A | **Not upheld** as a change | It asks for none |
| 9 | Torque loss nearer 5% | **Not upheld** as a change | 12:1 already waits for this measurement |
| Table row | n1 firmware 1.2.0, not 1.1 | **Uphold** | The junction guard arrived in 1.2.0. The gentler n1 gate drive arrived in 1.1.2, so "1.1" is wrong twice |

## Details

### Finding 1: sensor constant

- **The source holds.** The [maker's motor page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html) prints "NTC 10k 3435" for the M8325s. We opened it today. `vendor/moteus/fw/thermistor.h` fixes 4050.
- **The sum holds.** At a real 110 °C: 10 kΩ × e^(−3435 × 0.000744) = 776 Ω. Then 776 × e^(4050 × 0.000744) = 15,800 Ω. Through the 32-step table this reads about 110.8 °C.
- **New failure: a dead sensor is invisible.**
  - The sensor sits on the high side of its divider on x1, n1 and c1 (`bldc_servo.cc:1436-1438`). An open wire gives an input near zero.
  - By hand through the table, that reads about −40 °C with 15,800 Ω, or −46 °C as delivered.
  - The code only tests for too hot (`bldc_servo_control.h:1798-1802`). So the winding has no protection and no warning.
  - *Fix:* the computer refuses to start, and stops the joint, if register 0x00a reads below about −10 °C. Our firmware could do the same.
- **Do not copy 15,800 to the arm.** It fits one constant. We could not confirm that the be8108 has a sensor at all: the seller's page refused us. `topics/PACKAGE.md` switches motor sensing on for the arm too. If nothing is connected, that setting protects nothing.
- **The fix corrects the sensor, not its position.** [similar.md](similar.md) estimates 4 to 18 °C between a cool and a hot winding at standstill. A true 110 °C at the sensor could then be 114 to 128 °C in the copper. The report leaves this out of its change list. Its card D there should run together with card A.
- **Do not also change the constant in our firmware.** Doing both would correct twice.

### Finding 2: the motor taper

- **The formula holds** (`bldc_servo_control.h:1007-1031`): allowed = 60 − 80 × (T − 90) / 20.
- **But the drive settles instead of dropping the load.** With our model's 2.55 K/W on the bad day:
  - At 19.7 A, heat is 19.3 W × (19.7 / 20.3)² × 1.29 = 23.4 W. The winding reaches 40 + 23.4 × 2.55 = 99.8 °C.
  - The taper there allows 20.8 A. At 100.2 °C it allows 19.2 A. So it settles near 19.7 A and 100 °C.
  - That is 3% under the 20.3 A asked, and 27% above the 15.5 A for the load alone.
- **When does the load itself go short?** At 101.1 °C the taper allows 15.5 A. Heat is 19.3 × (15.5 / 20.3)² × 1.30 = 14.6 W. So the limit is 61.1 / 14.6 = **about 4.2 K/W**, not 2.4.
- **The stronger reason for the change is moving again.** A bad-day burst asks for 56.7 A (`studies/legratio/points.csv`). The 20 °C taper allows that only below 90.8 °C, so a hot joint can hold but not lift hard. With 5 °C it is allowed to 105.2 °C.
- **New failure:** only 5 °C then separates full current from a fault, and a motor fault stops all torque. The computer should start a rest pose at a reported 95 °C, before any cut.
- **Order:** never narrow the taper before the sensor is corrected. With today's sensor it would allow full current up to a real 120 °C or so.

### Finding 3: our limit moves the drive's taper

- **The cause holds.** `studies/package/heat.py:18` lists 120, 100 and 20 A. Our settings list says 60, 20 and 5 A.
- **It does not change what to buy.** The arm's n1 still passes, with 0.7 °C of room on a bad day. The loaded shoulder already uses an x1.
- **A cheaper change to try first:** raise `servo.derate_current_A` on the n1 from −20 to about +10 A. This is the current allowed at the end of the taper (`bldc_servo_structs.h:680`).

| n1, 5 V fan, 37.8 V, 40 °C air | Limit 20, end −20 (ours now) | Limit 20, end +10 |
|---|---:|---:|
| Endless hold | 9.6 A | about 14.0 A |
| Hold before a double burst | 7.4 A | about 8.9 A |
| Bad-day 16.5 A burst allowed up to | 52.2 °C | 58.7 °C |
| Room above the 51.5 °C bad-day hold | 0.7 °C | about 7 °C |

- *Check at 14 A:* 40 + 4.1 × (1.603 + 0.107 × 14 + 0.01525 × 14²) = 65.0 °C. The taper is 60% through, so it allows 20 − 10 × 0.60 = 14.0 A.
- **What it costs:**
  - The current no longer falls to zero before the 75 °C fault. A too-hot board then stops suddenly instead of fading.
  - The same setting shapes the guard on the switches' own temperature. Late in the taper it allows more than the maker's delivered line, above 73% of the way through. The maker tuned that guard with the delivered line. So this needs the rerun before use.
- **Our own firmware limit after the taper stays inside the maker's line.** It is the better final answer if we are changing firmware anyway.
- **Simply raising the limit back to 100 A is worse.** A wrong command could then ask far more than the arm motor's 20 A.
- **Leave the x1 as delivered here.** With its fan and 20.3 A its board sits near 59 °C. Its taper starts at 90 °C.

### Finding 4: one motor first

- **Mostly handled already.** `RECOMMENDATION.md:66` says not to buy motors for a limb until the bench joint has checked the heat. `topics/LEGRATIO.md` already asks for an hour's hold.
- **What is new and worth adding:** the bare-motor test, with a sensor on each winding. It is cheaper and comes before the gear and drive.
- **Correct the pass line.** 2.4 K/W depends on a setting we are about to change. Record the number and compare it with two lines:

| Hottest winding, bad day at 15:1 | 20 °C taper | 5 °C taper |
|---|---:|---:|
| Full 20.3 A never cut | 2.4 K/W | 2.65 K/W |
| Load alone still held | about 4.2 K/W | about 4.6 K/W |

- **A bare motor is a harsh test.** Repeat it on the real metal mount before rejecting 15:1.

### Finding 5: airflow through the motor

- **Not yet.** The maker's 18 A without airflow covers the expected 16.1 A. The bad day is what card A decides.
- **It brings its own failure:** one more fan per heavy joint, and dust drawn into an open motor.
- **Cheaper now:** keep the motor out of a closed plastic case, bolt it to metal, and leave space for a duct.

### Finding 6: a stopped arm fan

- **A real gap.** `topics/ROBOTSTOP.md` and `topics/FAULTTREE.md` do not mention fans. `topics/THERMAL.md:159` lists a dead fan as not covered.
- **There is time.** At 4.5 A without a fan the board heads for 68 °C. From 49.8 °C, with the report's 120 s time constant, it passes 59.7 °C after about 94 s. Only then does our setting allow less than 4.5 A.
- **Cheaper than a fan-speed wire:** read board temperature, register 0x00e. With a working fan the bad-day hold reaches about 52.6 °C. A warning near 56 °C should separate the two cases. It also catches a blocked duct.
- **On that warning:** move to a rest pose, then close the brake.
- **The setting under finding 3 also helps.** With +10 A the bare n1 holds 4.5 A at 68 °C. At the bad-day 6.0 A it reaches 72.7 °C, too close to the 75 °C fault, so the warning is still needed.

### Findings 7, 8 and 9

- **7:** a 32 mΩ winding equals our bad day's 31.2 mΩ. It does not call for new parts. Only 30% on top of it would. The four-wire test takes minutes on the motor we buy first.
- **8:** the 60 A setting stays. The short-circuit figure is an estimate with an unknown magnet grade, and no change is proposed for it.
- **9:** `topics/LEGRATIO.md` already says to measure torque against current before choosing 12:1. An estimate from four other motors should not replace that.

## Experiment cards

Cards are proposals. None approves a bench test: hardware work needs the owner's decision first.

| Question | Why it matters | Method | By hand | Would change our minds | Load, priority |
|---|---|---|---|---|---|
| Which cut-back setting is best on n1 and c1? | It may save a firmware change | In the heat rerun, compare end currents of −20, 0 and +10 A (c1: −3, 0, +1 A), and our limit after the taper. Record the estimated junction | n1 endless hold 9.6 A against 14.0 A | Under 12 A, or a junction fault in a burst | Light, first |
| Does a broken motor sensor show? | It removes the winding's only guard | Bare x1, no motor. Leave the input open, then short it. Read register 0x00a | Open: about −40 °C. Short: far above 110 °C | Any fault raised with the input open | Small hardware, high |
| Is a dead fan visible in time? | An arm could sag | Same model, n1 at 4.5 and 6.0 A, fan removed at steady heat | 94 s before 4.5 A is cut | Under 30 s | Light, medium |

## What we could not check

- Whether the be8108 or the finger motor has a temperature sensor, and its constant.
- Whether the arm holds with friction helping, which would relax finding 6.
- The fans' own failure rate. We did not search for one.
- The outside papers behind findings 4 and 5. We took the report's figures as true, as this check asks.
