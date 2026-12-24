# Motor heat: can the leg joint hold its load?

*2026-12-23. Reading and hand arithmetic only. Nothing was measured. Corrected after a [second check](SECOND.md) and citation audit.*

**Holding our load for ever at 15:1 is likely on expected values and open on a bad day.** There, with our modelled cooling, the drive cuts current by about 3% and the load stays up. Test one M8325s before buying more.

**Two drive settings need changing.** The motor sensor would read about 15 °C low at 110 °C. Our lower arm and finger limits cut current early.

*K/W: degrees of rise per watt; lower is better. Taper: the temperature range where the drive lowers its current. Bad day: weak motor, 30% more winding resistance, twice the gear friction.*

[M8325s](m8325s.md), [similar motors](similar.md), [magnets](magnets.md), [drives](drive.md), [review](REVIEW.md), [sources](SOURCES.md).

## What it changes in our design

These six stand, with second-check votes.

| # | Change | Votes |
|---|---|---|
| 1 | On the M8325s only, set `servo.motor_thermistor_ohm` to about 15,800. Prove it with resistors. Or make the constant a firmware setting, never both | 3 of 3 |
| 2 | **After** change 1, narrow the motor taper from 20 to 5 °C. Start a rest pose at a reported 95 °C | 2 of 3 |
| 3 | Rerun drive heat with 60, 20 and 5 A. Then restore the lost n1 and c1 current without passing the maker's taper | 3 of 3 |
| 4 | Buy one M8325s and test it bare first. Record its K/W | 3 of 3 |
| 5 | Treat a stopped arm fan as a timed fault: rest pose, then brake. Detect it from board temperature | 3 of 3; detection 2 of 3 |
| 6 | Use n1 firmware 1.2.1 or newer | 2 of 3 |

**Fallen, do not use:**

- *A 2.4 K/W pass line for the motor test.* Crossing it cuts current by about 3%.
- *Airflow through every heavy motor.* Decide after the test. Leave room for a duct.
- *Planning for a 32 mΩ winding.* The bad day already uses 31.2 mΩ.
- *5% torque loss as a design input.* No source gives it for this motor.

## Findings

**1. moteus misreads this motor's sensor, in the unsafe direction.**
- *Value:* a real 110 °C reads about 95 °C. Our 110 °C stop acts at about 127 °C.
- *Why:* the sensor constant is 3435; moteus fixes 4050.
- *Fix:* with 15,800 Ω it stops within about 1 °C of a real 110 °C, but reads 35 °C at a real 25 °C.
- *Limit:* the sensor may touch a cooler winding.
- *Source:* [maker's motor page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html), M8325s table; `vendor/moteus/fw/thermistor.h`; `bldc_servo_structs.h:570`.
- *Type:* code reading and estimate. *Confidence:* high on the constants, medium on degrees: the sensor is untested.
- *Affects:* `topics/PACKAGE.md:153`.

**2. The 20 °C taper mainly limits bursts after a long hold.**
- *Value:* allowed current is 60 − 80 × (T − 90) / 20. A 56.7 A bad-day burst is allowed only to 91 °C, or to 105 °C with a 5 °C taper.
- *Holding:* the full 20.3 A is never cut below about 2.3 to 2.4 K/W. Our model says 2.55, so the drive settles near 19.7 A. The load alone needs 15.5 A, which is held to about 4.2 K/W.
- *Objection kept:* one reviewer would keep 20 °C, because a motor over-temperature fault ends all torque.
- *Source:* `bldc_servo_control.h:1007-1031, 1798-1802`; `studies/legratio/points.csv:872-877`.
- *Type:* code reading and estimate. *Confidence:* high on the formula, medium on the result.
- *Affects:* `topics/PACKAGE.md:153`, `topics/LEGRATIO.md`.

**3. Lowering `servo.max_current_A` also moves the drive's own taper.**
- *Value:* n1 with 5 V fan, 37.8 V, 40 °C air: our 20 A limit cuts the endless hold from about 15 to **9.6 A**. Before a double burst it is 7.4 A, not 13.8.
- *Effect:* the 14:1 arm keeps about 0.7 °C of room on a bad day. A fanless c1 finger at 13:1 has none.
- *Paper fix:* shorten both drive margins to 8.3 °C (n1) and 8.7 °C (c1). The catch is less burst current just after power-up. Or, in our firmware, apply our limit after the factory taper.
- *Source:* `bldc_servo_control.h:1021-1029`; `bldc_servo_structs.h:539-559, 673-686`; `studies/package/heat.py:18` used 120, 100 and 20 A.
- *Type:* code reading and estimate. *Confidence:* high on the formula, medium on amps.
- *Affects:* `topics/PACKAGE.md:23, 136`, `topics/ROBOTPACK.md:181`.

**4. Other motors do not prove that ours can hold.**
- *Value:* tests of small outrunners, scaled by us to 840 g and to the hottest winding, give 1.3 to 2.7 K/W. A maker's rating for a 600 g maxon motor scales to about 5.7. No paper published a hottest-winding figure.
- *Source:* [Lee and others](https://par.nsf.gov/servlets/purl/10297861), Table I; [maxon sheet, May 2017](https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/38/EC-90-BLDC-MOTOR-SPEC.pdf), lines 17, 18 and 31; `vendor/moteus/docs/mpat.html:2764-2870`.
- *Type:* measured, maker's specification, then our scaling. *Confidence:* low for our motor: weight alone predicts cooling badly.
- *Affects:* `studies/gearing/catalog.py:27`, `RECOMMENDATION.md:66`.

**5. The maker's still-air figures disagree.**
- *Value:* the motor page says 40 A in free air for this motor. The maker's general rule would give **18 A** without airflow and 30 A with good airflow. Both are our sums: 60 A times 0.3 and 0.5.
- *Limit:* the rule names no motor, air temperature or standstill. In 40 °C air, 18 A becomes about 16.3 A. The expected hold needs 16.1 A.
- *Source:* motor page; [motor guide](https://docs.google.com/spreadsheets/d/12vzz7XVEK6YNIOqH0jAz51F5VUpc-lJEs3mmkWP1H4Y), first tab and "Torque derating" tab.
- *Type:* maker's specification, then our arithmetic. *Confidence:* high that both are published. Low that the rule was tested on this motor.
- *Affects:* `topics/LEGRATIO.md`, `topics/PACKAGE.md`.

**6. A dead fan leaves the arm's n1 too weak on a hot day.**
- *Value:* 40 °C air, 37.8 V, our 20 A setting: about 1.7 A remains. The arm needs 4.5 A. The first cut below 4.5 A comes after about 95 s.
- *With finding 3 fixed:* about 5.1 A remains, short of the bad day's 6.0 A.
- *Source:* `mpat.html:3019-3045` with the taper formula. *Type:* estimate. *Confidence:* medium.
- *Affects:* `topics/ROBOTSTOP.md`, `topics/FAULTTREE.md`.

**7. One user's drive read 32.0 mΩ, a third above the maker's 24.**
- *Meaning:* measure, do not redesign. It may include switches and cable.
- *Source:* [forum post 8](https://discourse.odriverobotics.com/t/high-torque-quasi-quasi-direct-drive-power-supply-questions/12819/8).
- *Type:* user report. *Confidence:* low for the winding alone.
- *Affects:* card E.

**8. A true 60 A is unlikely to harm the magnets. A short or drive fault might.**
- *Value:* by the maker's inductance, 60 A cancels at most about 21% of the magnets' field, and only at a wrong angle. A bare short at 12 rad/s and 15:1 gives about 177 A against them.
- *Limit:* the grade is unpublished. Plain N52 has little room at 100 °C, but its sheet gives heat rates only from 20 to 60 °C.
- *Source:* motor page; [N52 sheet](https://www.arnoldmagnetics.com/wp-content/uploads/2017/11/N52-151021.pdf). *Type:* estimate. *Confidence:* medium. *Affects:* no setting.

**9. Torque lost at 60 A is probably nearer 5% than 25%, but only a test can say.**
- *Source:* [magnets page](magnets.md), finding 3. *Type:* estimate from four other motors. *Confidence:* low to medium.
- *Affects:* card F. Do not relax the gear ratio on it.

## Contradictions with our pages

| Page and line | It says | We find |
|---|---|---|
| `topics/PACKAGE.md:153` | Motor stop at 110 °C, cutting 20 °C earlier | Stop near 127 °C, cut from about 104 °C |
| `topics/PACKAGE.md:23`, `ROBOTPACK.md:181` | n1 can hold 13.8 A | Only with the delivered 100 A limit |
| `topics/PACKAGE.md:24` | n1 needs firmware 1.1 or newer | 1.2.1: gate-drive fix in 1.1.2, junction guard in 1.2.0, register-reply fix in 1.2.1 ([change log](https://raw.githubusercontent.com/mjbots/moteus/main/CHANGELOG.md)) |

**Undecided:** `topics/THERMAL.md:13` (115 °C, not 126, at 60 A) waits for the rerun. `topics/PACKAGE.md:111` waits for card A.

## What remains unknown

- The M8325s's thermal resistance, winding limit, magnet grade, winding type (star or delta) and sensor position.
- Whether the arm motor has a sensor, and whether a broken one is noticed. By hand an open wire reads about −40 °C, so the drive never cuts.
- Torque above 40 A, and drive cooling inside a closed joint. Web search ran out, so papers may be missing.

## Experiment cards

Cards are proposals. None approves a bench test: hardware work needs the owner's decision first.

| Question | Method | By hand | Would change our minds | Load, priority |
|---|---|---|---|---|
| **A. How hot does the worst winding get?** | Bare clamped motor, sensor on each phase, 90 minutes. Feed one lead in, two out; then one in, one out at equal heat. Keep the hotter | 20 A in 25 °C air: 43 °C rise | Over 4.2 K/W the load itself is cut; under 1.8 reopens 13:1 | Hardware, first |
| **B. Does the sensor fix work, and does a dead sensor show?** | 1,272, 776 and 525 Ω on the x1 input, then open | 79, 95, 110 °C as delivered; 776 Ω reads 110 °C after the fix; open reads about −40 °C | Over 3 °C off | Small hardware, high |
| **C. What do our limits do to drive heat?** | Heat study with 60, 20, 5 A, then with shorter margins | n1: 7.4 A before a double burst | Over 12 A before any fix | Light, first |
| **D. Which ratios pass with the motor taper?** | Add finding 2 to the ratio check. | 15:1 bad day cut about 3% | The load alone is cut | Light, high |
| **E. Is the winding 24 or 32 mΩ?** | Four-wire test at the motor leads | 48 mΩ between leads | Over 56 mΩ | Hardware, high |
| **F. Torque to 60 A?** | Clamped motor, torque sensor, short pulses | 4.7 N·m | Under 4.2 N·m | Hardware, high |

Keep people out of reach of a powered or loaded joint.

## Corrected after the citation audit

- **Fan gain.** The [Sandia paper](https://www.osti.gov/servlets/purl/1369514) measured 1.42 times better cooling on a finned housing and 1.20 times on a lighter one without the large fins. That is only about 1.2 and 1.1 times the current. This page had called 1.42 the weakest gain.
- **Agreement with the second check.** Four changes are marked as fallen. Findings 2, 5, 7 and 9, the firmware version and card A are reworded.
- **"The maker says 18 A"** is now "the maker's general rule would give 18 A".
- **[SOURCES](SOURCES.md).** Six rows corrected and six made clearer. One audit phrase was adjusted: Sandia's lighter housing still has small fin-like surfaces.
- **Detailed pages.** Fixed the magnet sellers' limits, the fan gain, the RAIPAL section, the maxon date and the label of the Budapest paper.
- **Confidential sources.** None was found in this folder, so nothing was deleted.
