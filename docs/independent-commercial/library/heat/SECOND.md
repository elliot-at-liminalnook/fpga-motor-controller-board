# Heat: result of the second check

*2026-12-23. Hand arithmetic only; nothing measured. A change stays if two of three reviewers uphold it: [1](SECOND-1.md), [2](SECOND-2.md), [3](SECOND-3.md).*

**Six changes stand. Most urgent: the motor sensor and the n1 and c1 heat rerun.**

*Taper: the temperature range where the drive lowers its current. K/W: degrees of rise per watt. Bad day: weak motor, 30% more winding resistance, twice the friction.*

## Changes that stand

| # | Final wording | Votes | Evidence | File |
|---|---|---|---|---|
| 1 | On the M8325s only, set `servo.motor_thermistor_ohm` to about 15,800. Prove it with resistors. Or make the constant a firmware setting, never both | 3 of 3 | Maker prints 3435, moteus fixes 4050. A real 110 °C reads about 95 | `topics/PACKAGE.md:153` |
| 2 | **After** change 1, narrow the motor taper from 20 to 5 °C. Start a rest pose at a reported 95 °C | 2 of 3; reviewer 2 objects | A 56.7 A bad-day burst is allowed to 105 °C, not 91 | `topics/PACKAGE.md:153`, `topics/LEGRATIO.md` |
| 3 | Rerun drive heat with 60, 20 and 5 A. Then restore the lost n1 and c1 current without passing the maker's taper | 3 of 3 | n1 holds 9.6 A by hand, not 13.8 | `studies/package/heat.py:18`, `topics/PACKAGE.md:23,136`, `topics/ROBOTPACK.md:181` |
| 4 | Buy one M8325s and test it bare first. Record its K/W; do not judge it by one line | 3 of 3; no single line, 2 of 3 | No cooling figure for it was found | `RECOMMENDATION.md:66`, `topics/LEGRATIO.md` |
| 5 | Treat a stopped arm fan as a timed fault: rest pose, then brake. Detect it from board temperature | 3 of 3; detection 2 of 3 | At 40 °C, about 95 s until 4.5 A is cut | `topics/ROBOTSTOP.md`, `topics/FAULTTREE.md` |
| 6 | n1 firmware 1.2.1 or newer, not 1.1 | 2 of 3 | See below | `topics/PACKAGE.md:24` |

**Also kept:** the four-wire winding test (3 of 3). Write "the maker's general rule would give 18 A", not "the maker says" (2 of 3).

## Clashes settled from the source

- **Can settings alone fix change 3? Yes, on paper.**
  - Reviewer 1 shortens both drive margins to 8.3 °C (n1) and 8.7 °C (c1).
  - The n1 line then falls 40 A over 8.3 °C; the factory line falls 120 A over 25 °C. Both are 4.8 A per °C with the same end point (`bldc_servo_control.h:1021-1029`, `bldc_servo_structs.h:539-559, 673-686`).
  - Reviewer 3's `derate_current_A` of +10 A passes the maker's line late in the taper. Prefer the margins.
  - *Catch:* less burst current just after power-up. The rerun must include this.
- **Does a motor over-temperature fault end all torque?** The drive enters fault mode (`bldc_servo_control.h:1798-1802`). So reviewer 2's objection is real, and the early rest pose belongs to change 2.
- **Firmware 1.2.0 or 1.2.1?** The [change log](https://raw.githubusercontent.com/mjbots/moteus/main/CHANGELOG.md) puts the n1 gate-drive fix in 1.1.2 and the junction guard in 1.2.0. Version 1.2.1 fixes dropped register replies, which a stop board needs.

## Changes that fell

- **A 2.4 K/W pass line** (2 against). Crossing it cuts current by about 3%. The load alone is held to about 4.2 K/W.
- **Airflow through every heavy motor** (1 of 3). Decide after the test; leave duct room.
- **Planning for 32 mΩ** (0 of 3). The bad day already uses 31.2.
- **5% torque loss as a design input** (1 of 3). No source gives it for this motor.

## Undecided

| Point | What would settle it |
|---|---|
| A broken motor sensor reads about −40 °C, so the drive never cuts (reviewer 3) | Bare x1, input open, read register 0x00a |
| Card A misses the hottest winding if the motor is delta wound (reviewer 2) | Run both feeds at equal heat; keep the hotter |
| `topics/THERMAL.md:13`: 115 °C, not 126, at 60 A (reviewer 1) | The rerun in change 3 |
| `topics/PACKAGE.md:111`: is 20% worse cooling the bad case? | Card A |
| Does the arm motor have a sensor? | Its datasheet or a resistance check |
