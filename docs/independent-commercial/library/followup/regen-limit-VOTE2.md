# Independent vote 2: the moteus regeneration limit

**The core claims hold: the limit adds heating current, leaves the braking order alone, and can reach 85 A in total.** `nan` stays right for a battery.

**One correction matters most. The page leaves the angle question open for the x1, and it need not.** The code and the released MA600 sheet both point to "one step ahead". So the page's better column ("angle exact") should not be used for our joint. In hard braking, `0` then returns slightly *more* energy than `nan`.

Everything here is code reading and hand sums. Nothing was run or measured. "Pin" is the saved maker's source, commit `dfd74db`; "control" is its `fw/bldc_servo_control.h`. I did not open the other review of this page.

Words: **q** is braking current, **d** is heating current, and **lead** is how far the drive's angle runs ahead of the rotor.

## Votes

| # | Finding | Change it asks for | Verdict | My evidence |
|---|---|---|---|---|
| 1 | The braking order is not reduced | Correct the reason in `topics/PACKAGE.md:139` and `studies/package/spec.py:40`. Keep `nan` | **Uphold** | Control 1431-1493: `q_A` goes unchanged into the current loop beside the new `d_A`. Both project lines do say it takes torque away |
| 2 | Each current has its own limit, so the total can be 1.41 times the setting | Allow for 85 A at our 60 A | **Uphold with correction** | Control 1053-1055 and 1094-1104 clip q and d separately. √(60² + 60²) = 84.9 A. The maker's current main branch does the same. [ODrive](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html) gives 40 A in free air, 60 A with forced air and 80 A for 3 s, all as phase amplitude, the unit moteus uses. **Add the duration, see sum 1** |
| 3 | Leave the setting at `nan` on a battery | No change to the setting | **Uphold, more strongly** | Sum 2: with the lead, a hard stop returns 750 W with `0` and 736 W with `nan`. There is nothing to gain there |
| 4 | `0` may help on a bench supply. Size the diode, capacitor, resistor and clamp as if it did nothing | Bench setting and bench parts | **Uphold with correction** | It cuts ordinary lowering at 6 rad/s from about 96 W to 24 W (sum 3). It does nothing for a hard stop. The clamp rule is right |
| 5 | The x1's encoder age is "unverified", so the truth lies between two columns | Card 3; which column to use | **Not upheld** | Use the "one step ahead" column for an x1. See "The angle" |
| 6 | Stay below 3 rad/s at the joint, and below the sum C speed, until the clamp is proven | Bench speed limit | **Uphold with correction** | I get the crossover at 3 rad/s: braking 51.9 W, heat 52.5 W. This is for a cold winding and the 17.3 N.m load only. It does not cover a harder brake |
| 7 | A low current limit makes the setting weak | Do not expect help at 10 A | **Uphold** | 2 × 0.0407 × 10 ÷ 0.083 = 9.8 rad/s at the motor, 0.65 rad/s at the joint |
| 8 | Do not judge it by `power_W` | Put a meter on the supply wires | **Uphold** | Control 1225-1227 multiplies measured current by the voltage just ordered. At 6 rad/s I get +10.6 W shown (drawing) while 24.5 W is returned. The delay on a real drive is not known |
| 9 | Code 99 replaces 104 when the heating current hits its limit | Log both currents, not only code 104 | **Uphold** | 104 is set at control 1486-1488. The clipped d then returns 99 (1032, 1053-1055, 1102-1104), and 1186-1189 writes it over 104. `fw/error.h` agrees on both numbers |
| 10 | Our current check must allow for 1.41 | Keep the ratio at 2; never 1.4 or less with this feature on | **Uphold** | `joint/image/settings.py` has ratio 2, so it trips at 120 A. One phase can peak at 85 A. A ratio of 1.4 trips at 84 A |
| 11 | When voltage runs out in braking, torque rises, not falls | Correct `library/battery/cells.md`, finding 9 | **Uphold with correction** | Right direction, but outside our range, see sum 4. It is inference from code, not a measurement |
| 12 | The setting acts late | Size the bench capacitor for up to 0.25 J | **Uphold with correction** | I get 0.24 J with an exact angle, or 28.2 V from 24 V on 2.2 mF. With the lead there is no end point at 6 rad/s, because 24 W keeps coming. So it cannot size the capacitor |
| 13 | `CONTROLLERS.md:207` is right for the c1, not the x1 | Correct that line | **Uphold with correction** | The c1 drawing has an AS5047P and the x1 drawing an MA600. Write "fresh answer" for the x1, not "unverified" |
| 14 | `MEASURE.md:69`: keep "near 0", call it unproven | Wording | **Uphold with correction** | Also say: only for slow lowering, never as protection for a hard stop |

## The angle: why I do not accept "unverified"

1. **The code adds one step.** At steady speed the filter's error settles to zero, then `filtered_value += dt * velocity` runs (pin, `fw/motor_position.h:1300-1359`). The angle used for q and d comes from that value (`:847-859`).
2. **The current and the angle are read at almost the same moment.** The encoder read starts right after the current sampling, in the same interrupt (`fw/bldc_servo.cc:891-894, 979-984`).
3. **The MA600 gives a fresh angle.** Its data refreshes at about 800 kHz, so every 1.25 µs, and pulling its select line low holds the newest value. (MA600 Rev. 1.0, 28 June 2023, General Characteristics and "SPI Read Angle".)
4. **Its filter does not add age at steady speed.** The drive's default of 64 µs selects filter setting 6 (`fw/aux_common.h:52`, `fw/ma732.h`). The sheet lists settings 5 to 12 with latency cancelled, within ±0.5 µs.
5. **So the lead is about 48 to 50 µs of the 50 µs step.** At 6 rad/s at the joint that is 90 × 20 × 50 µs = 0.09 rad.

- **About the source.** Rev. 1.0 is a released sheet. Its footer says "proprietary", but it is not marked confidential or preliminary. It is a different document from the MA600A preliminary sheet, which I did not open. The maker's product page failed to load, so I could not confirm that the maker posts it. [Distributor's copy](https://atta.szlcsc.com/upload/public/pdf/source/20250306/86DAD15CBC233476E6C868647F94541D.pdf), found by search; I read our saved copy.
- **Support from the maker's own test.** With the lead I get 30.8 W reported for the saturated test. The maker expects 31.6 W. An exact angle gives 49 W.
- Confidence: medium to high. A measurement on an x1 would settle it.

## My sums

Inputs: 0.083 N.m/A, 15:1, 20 pole pairs, 9.9 µH, 0.0271 Ω cold with path. Heat = 1.5 × 0.0271 × I² = 0.0407 × I².

**1. How long does 85 A last?**
- Moving inertia at the joint: 0.18 + 5.69e-4 × 15² = 0.308 kg.m².
- Braking torque 60 × 0.083 × 15 = 74.7 N.m. Minus the 17.3 N.m load leaves 57.4 N.m.
- Slowing: 57.4 ÷ 0.308 = 186 rad/s². From 12 rad/s that takes **about 64 ms**.
- So 85 A is above the 80 A figure, but for far less than 3 s. In one stop, heat is not the problem. ODrive does not say whether 80 A is a heat limit or a magnet limit, so the peak itself stays open.
- **Long lowering is the heat problem.** At 6 rad/s the total is about 44 A with the lead, against 40 A in free air.

**2. Hard stop, 12 rad/s, 60 A order, lead 0.18 rad.**

| Setting | True q | True d | Braking power | Heat | Returned |
|---|---:|---:|---:|---:|---:|
| `nan` | 59.0 A | 10.7 A | 882 W | 146 W | **736 W** |
| `0` | 69.8 A | 48.3 A | 1,043 W | 293 W | **750 W** |

`0` also brakes 18% harder than `nan` for the same order, because part of the heating current becomes torque.

**3. Lowering 17.3 N.m at 6 rad/s, lead 0.09 rad.** True q must be 13.9 A. Braking power is 104 W.
- `nan`: heat about 8 W, so about 96 W returns.
- `0`: the drive orders 10.1 A and 43 A. The true currents are 13.9 A and 41.9 A, heat 79 W, so **24 W returns**.
- **Winding temperature moves this.** At 110 °C the real resistance is about 0.0351 Ω, but the drive still uses its cold value. The same currents then burn about 103 W, so almost nothing returns. The page gives only the cold case. Weaker warm magnets are left out here.

**4. When does voltage run out in braking?**
- On 37.8 V the limit is 0.88 × 37.8 ÷ √3 = 19.2 V. At 24 rad/s at the joint, 60 A needs about 18.8 V. On 24 V the limit is 12.2 V, needed near 16 rad/s.
- Our joint's top speed is 12 rad/s. So this is a runaway or wrong-supply case, not normal work.
- There, inductance matters more than resistance (0.071 Ω against 0.027 Ω at 24 rad/s). Extra q uses up more voltage, which can push q up further. How far it goes needs a run.

**5. Can a capacitor alone take one hard stop?**
- Motion energy: 0.5 × 0.308 × 12² = 22 J. The load adds about 17.3 × 12 ÷ 2 × 0.064 = 7 J. Heat at 146 W takes about 9 J. Some 19 J is left, before gear friction.
- 2.2 mF from 24 to 30 V holds 0.36 J. **The clamp must do the work, whatever this setting is.**

## Changes I would make to the page

- Drop the "angle exact" column for the x1, or label it "AS5047P boards such as the c1 only".
- Say plainly that `0` does not reduce the energy from a hard stop on an x1.
- Correct finding 4 and its top table: "draws 7.8 W" does not apply to an x1.
- Bench card 4: use the fresh-answer case, where the voltage keeps climbing.

## Not checked

- Findings about our computer software and the maker's 60 turns/s test. They change nothing that is built.
- The factory 120 A case (170 A). We do not use that setting.
- The n1's encoder. I checked only the c1 and x1 drawings.
- Which encoder a shop-bought x1 really carries. I read only the published r1 drawing and the firmware's default.
