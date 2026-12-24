# The moteus regeneration limit: what it really does

**The main claim holds.** `servo.max_regen_power_W` does not lower the braking current we order. It adds a second current that only makes heat. Each current has its own 60 A limit, so the total can reach √(60² + 60²) = **85 A**. That is above the 80 A for 3 s that our records give for this motor.

**The benefit is uncertain.** The drive may work with a motor angle that is up to one control step ahead. We could not settle this for the x1. In our sums it decides whether a setting of 0 keeps energy off the supply:

| Case, setting `0` | Angle exact | Angle one step ahead |
|---|---:|---:|
| Ordinary lowering, 2 rad/s at the joint | draws 7.8 W | draws 5 W |
| Ordinary lowering, 6 rad/s | draws 7.8 W | **returns 24 W** |
| Full 60 A braking, 12 rad/s | returns 604 W | returns 750 W |
| The same with `nan` (feature off) | returns 750 W | returns 736 W |

| Supply | Setting | Why |
|---|---|---|
| Battery that can take charge | `nan`, as delivered | `0` would keep at most 146 W of 750 W off the battery, perhaps nothing. It also heats the motor in ordinary lowering |
| Bench supply that takes nothing back | `0` may help, unproven | **The diode, capacitor, discharge resistor and clamp must do the whole job without it** |

**Two traps on the bench:**
- A low current limit makes the setting almost useless. At 10 A, full braking returns energy above 0.65 rad/s at the joint.
- Do not judge the feature by the drive's own `power_W`. That figure can be tens of watts wrong. Use a meter on the supply wires.

Nothing here was measured or run. All sums are by hand. "Pin" means our saved copy of the maker's source, commit `dfd74db`. "Control" means its `fw/bldc_servo_control.h`.

## Words used

- **Braking current (q):** makes torque. **Heating current (d):** makes almost no torque, only heat. They add like two sides of a right-angled triangle.
- **Bus:** the supply wires at the drive.
- **Regeneration:** a braking motor sending energy back to the bus.
- **Control step:** one round of the drive's calculation, 50 µs at our 20 kHz.
- **Electrical angle:** the rotor angle times the pole pairs, 20 here. The drive needs it to tell q from d.

## Hand sums, with an exact angle

Inputs, from `joint/outside/data.py`: 0.083 N·m/A, 20 pole pairs, 9.9 µH, 15:1. Resistance is 0.0271 Ω: 0.024 Ω of winding and 0.0031 Ω of path, as the drive would measure it cold. So heat = 1.5 × 0.0271 × I² = 0.0407 W/A² × I².

**A. Full braking, 60 A, joint at 12 rad/s (motor at 180 rad/s)**

| Step | Sum | Result |
|---|---|---:|
| Braking power at the motor | 60 × 0.083 × 180 | 896 W |
| Heat of the braking current | 0.0407 × 60² | 146 W |
| Returned with `nan` | 896 − 146 | **750 W** |
| Heating current the code asks for at 0 | √(896 ÷ 0.0407) = 148 A, cut to | 60 A |
| Its heat | 0.0407 × 60² | 146 W |
| Returned with 0 | 750 − 146 | **604 W** |

The heat doubles and the bus still gets 81% of the energy. The part made in the drive itself also doubles, from 1.5 × 0.0031 × 60² = 17 W to 34 W.

**B. Lowering 17.3 N·m, gear friction ignored.** Braking current: 17.28 ÷ 15 ÷ 0.083 = 13.9 A, which makes 7.8 W.

| Joint speed | Braking power | Heating current at 0 | Total | Heat, against 7.8 W |
|---:|---:|---:|---:|---:|
| 2 rad/s | 34.6 W | 29 A | 32 A | 42 W |
| 6 rad/s | 104 W | 51 A | 52 A | 112 W |

- The maker rates this motor at 40 A in still air. 52 A is above that, though a short move is not a steady load.
- With our friction estimate the braking current is about 11.7 A, and the total at 6 rad/s about 48 A.

**C. From what speed does full braking return energy at a setting of 0?** Both currents are at their limit, so braking power equals two lots of heat: speed = 2 × 0.0407 × I ÷ 0.083 = 0.98 × I, in rad/s at the motor.

| `servo.max_current_A` | Returns energy above, at the joint |
|---:|---:|
| 5 A | 0.33 rad/s |
| 10 A | 0.65 rad/s |
| 20 A | 1.3 rad/s |
| 60 A | 3.9 rad/s |

If only the 13.9 A load is braked, the 20 A row becomes 1.4 rad/s and the 60 A row 8.9 rad/s. With the angle one step ahead, that 8.9 falls to about 3 rad/s (sum F).

**D. Voltage needed in case A, both currents at 60 A.** Speed voltage 0.0553 × 180 = 9.96 V. Resistance drop 1.63 V. Inductance: 180 × 20 × 9.9 µH × 60 A = 2.14 V.
- Braking axis: 9.96 − 1.63 − 2.14 = 6.2 V. Heating axis: −1.63 + 2.14 = 0.5 V. Together 6.2 V.
- Available at 37.8 V and 20 kHz: 0.88 × 37.8 ÷ √3 = 19.2 V. **So voltage does not prevent 85 A.**
- Check: 1.5 × 60 × (6.2 + 0.5) = 603 W, which agrees with sum A.

**E. Drive power limit at 37.8 V and 20 kHz.** 2000 − 1000 × 1.8 ÷ 8 = 1,775 W, times 20 ÷ 30 = 1,183 W. Case A uses 604 W. **So the power limit does not prevent 85 A either.**

## The angle question

**Take-away: the code moves the angle one step forward. Whether that is right depends on the age of the encoder's answer.**

- **Code.** The filter compares its angle with the encoder, then adds one step of motion (pin, `fw/motor_position.h:1300-1359`). At steady speed the drive uses the encoder's answer plus one step. We found no other correction for age.
- **On a c1, that cancels.** Its board drawing has an AS5047P encoder. That chip takes its reading at the end of one request and sends it with the next (datasheet v2-00, p. 13, figure 15). So the answer is about one step old.
- **On an x1, we do not know.** Its board drawing has an MA600 instead (`hw/x1/r1/aux1.kicad_sch:4551`), and the firmware selects that chip for the x1 (`fw/moteus_controller.cc:512-517`, `fw/moteus_hw.cc:574`). The maker's encoder page still names only the AS5047P as built in.
- **MA600 answer age: unverified.** Our copy of its sheet is marked proprietary, so we use nothing from it. The maker's product page did not load.
- **In the maker's simulated drive, the lead is real.** It feeds a fresh angle (`fw/test/simulation_fixture.h:480-492`).

So the review's figures apply to the simulation. For a real x1, the truth lies somewhere from "exact" to "one step ahead".

**F. One step ahead, setting 0, our joint.** One step is motor speed × 20 ÷ 20,000 Hz. The angle error turns part of the heating current into braking current, so the loop orders less of both.

| Joint | One step | Real braking / heating current | Heat | Braking power | At the bus |
|---:|---:|---:|---:|---:|---:|
| 2 rad/s | 0.03 rad | 13.9 / 27.9 A | 39.5 W | 34.6 W | draws 5 W |
| 3 rad/s | 0.045 rad | 13.9 / 33.1 A | 52.5 W | 51.9 W | about zero |
| 6 rad/s | 0.09 rad | 13.9 / 42 A | 80 W | 104 W | **returns 24 W** |
| 12 rad/s, 60 A order | 0.18 rad | 69.8 / 48.3 A | 293 W | 1,043 W | returns 750 W |

- **Below about 3 rad/s, ordinary lowering returns nothing in either case.** Above it, do not count on the setting.
- In the last row the real braking torque is 16% above the order.
- 24 W lifts 2.2 mF from 24 to 30 V in 0.36 J ÷ 24 W = 15 ms.
- Type: code reading and estimate. Confidence: medium for the simulated drive, low for a real x1.

**G. Why `power_W` misleads.** The drive multiplies the voltage it has just ordered by the current it has just measured (control 1225-1227). The motor gets that voltage later, when the rotor has moved on.
- In the simulated drive, voltage and current are 1.5 steps apart in angle. In the 6 rad/s row the drive would show about 11 W *drawn* while 24 W is *returned*.
- This error does not need an angle lead. On real hardware the delay exists, but we did not establish its size.
- Type: code reading and estimate. Confidence: high for the simulation, medium that a real drive shows the same kind of error.

## Findings

**1. The braking current order is left alone.**
- Value: the code computes the heating current, then passes the braking current on unchanged. The real torque can still rise if the angle is ahead (sum F).
- Source: pin, control 1431-1493. The maker's comment says the same (`fw/bldc_servo_structs.h:663-669`).
- Type: code reading. Confidence: high, both agree.
- Affects: `topics/PACKAGE.md:139` and `studies/package/spec.py:40`. Both say it takes braking torque away.

**2. Units and signs are right.**
- Joint speed in turns/s is converted to motor speed, then to rad/s. Power = current × N·m/A × rad/s = W. Heating current = √(W ÷ (1.5 × Ω)) = A, always negative.
- It acts only when speed and braking current have opposite signs.
- Source: control 1442-1461; torque constant, `fw/bldc_servo.cc:318-324`. By hand 8.27 ÷ 100 rpm/V = 0.083 N·m/A.
- Type: code reading. Confidence: high.
- Affects: none. No unit error to patch.

**3. Each current is limited alone, so the total can be 1.41 times the setting.**
- Value: 85 A at our 60 A. At the x1's factory 120 A it would be 170 A.
- 85 A exceeds the motor's 80 A for 3 s (maker's figure as recorded in `joint/outside/data.py`; we did not reopen the maker's page).
- The current sensing is trusted to 0.07 V ÷ 0.0005 Ω = 140 A. So with factory settings, this feature could ask for more than the drive can measure.
- The maker's reference says phase current is "never" above `servo.max_current_A`. The code does not enforce that.
- Source: control 1053-1055 and 1094-1104; `fw/drv8323.cc:240-245`; `docs/reference/configuration.md:308`; [online copy](https://mjbots.github.io/moteus/reference/configuration/). The review found the same limits in the maker's current main branch.
- Type: code reading, estimate. Confidence: high for the limits, medium for 170 A, which needs a motor and speed that allow it.
- Affects: `topics/PACKAGE.md:136`, `library/heat/magnets.md`.

**4. The code ignores the heat that the braking current already makes.**
- Value: with an exact angle and a setting of 0, it burns the whole braking power a second time. Below its limit the drive would then *draw* 7.8 W when lowering our load, up to 146 W at 60 A.
- **Do not rely on that above about 3 rad/s at the joint.** An angle one step ahead uses up this margin.
- At 60 A and below 2 rad/s at the joint nothing would come back anyway, yet the extra current still flows.
- Source: control 1446-1461; sums A, B and F. The maker's test comment mentions the missing term (`fw/test/simulation_regen_test.cc:137-140`).
- Type: code reading, estimate. Confidence: high for the code, low for the bus power of a real x1.
- Affects: battery setting; bench supply current.

**5. Three things can still change braking.**
- **Power limit:** scales both currents. It looks at net power, so the heating current makes it act later: near 20 rad/s at the joint instead of 18. It uses the drive's own voltage figures, which carry the error of sum G. (Control 1107-1126.)
- **Heat:** both currents share one limit that falls as the drive or motor warms. Extra heat brings that cut sooner. (Control 1001-1032.)
- **Voltage:** see finding 6.
- Type: code reading, estimate. Confidence: high for the code, low to medium for the speeds.
- Affects: `library/battery/cells.md`, finding 9.

**6. When voltage runs out, the heating current is served first.**
- The limit is the largest smooth voltage circle, 0.88 × bus ÷ √3 here. This path has no overmodulation (pushing past that circle for more voltage).
- Without heating current, we reach the circle near 24 rad/s at the joint on 37.8 V, and near 16 rad/s on 24 V. On 37.8 V the power limit acts first, from 18 rad/s.
- **In braking, too little voltage should mean more braking current, not less.** The drive can no longer hold back the motor's own voltage. `cells.md` says torque can fall; that fits driving, not braking.
- Our negative heating current lowers the voltage needed, so it helps here.
- Source: control 1135-1149, 171-173 and 447-448; sum D.
- Type: code reading; the effect on braking is our inference. Confidence: high for the order, medium for the effect.
- Affects: `library/battery/cells.md`, finding 9.

**7. The setting is late, and it is off after a fault.**
- Each current order may rise by 10 A per ms. For a sudden 13.9 A order at 6 rad/s, the heating current needs about 5 ms to catch up. By hand up to 0.25 J reaches the bus first. That lifts 2.2 mF from 24 to 28.3 V.
- The voltage feedforward should shorten this, so 0.25 J is an upper estimate for the start alone, with an exact angle.
- After a fault, both current orders go to zero and this code no longer runs.
- It works in position-type modes, including our timeout mode 10. It does not work in direct current mode.
- Source: `fw/bldc_servo_structs.h:597, 603`; `fw/pid.h:115-122`; control 1565-1579, 1590-1604, 1830-1833 and 1860-1864.
- Type: code reading, estimate. Confidence: high for the code, low for 0.25 J.
- Affects: `MEASURE.md`, `topics/BENCHDAY.md`.

**8. It does not add to flux braking.**
- Flux braking is the drive's other heater. It starts 3 V below `servo.max_voltage` and adds 1 A per 0.025 V. The code uses the larger of the two, under the same 60 A limit.
- So flux braking alone can also reach 85 A, but only with the bus above 46.3 V at our 47.8 V setting. A working clamp prevents that.
- Source: control 1464-1484; `fw/bldc_servo_structs.h:657-661`.
- Type: code reading. Confidence: high.
- Affects: `library/heat/magnets.md`.

**9. The drive reports code 104 while heating, but code 99 once the heating current hits its limit.**
- 104 is written first. If a limiter then cuts a current, its code replaces 104. For the plain current limit that is 99. A temperature, power or voltage limit gives its own code.
- **So a log that looks only for 104 misses the worst case, 85 A.** Log both currents.
- Neither code is a fault. The mode stays normal, and our health wire looks at the mode, so it keeps pulsing. Computer software that treats every non-zero code as a fault would stop the joint.
- Source: control 74-80, 1032-1034, 1094-1105, 1186-1192 and 1486-1488; `fw/error.h`, limit codes 96 to 106; `joint/image/combined/joint.patch:1118-1134`.
- Type: code reading. Confidence: high for the drive. We did not check our computer software.
- Affects: `topics/TELEMETRY.md`.

**10. Our own current check must allow for 1.41.**
- Its comment says it trips above what the current loop "would ever ask for". The loop can ask for 1.41 times the setting.
- Our ratio of 2 trips at 120 A, so 85 A passes. A ratio of 1.4 or less would trip in healthy work with this feature on.
- Source: `joint/image/combined/joint.patch:578-593`; `joint/image/settings.py:11`.
- Type: code reading. Confidence: high.
- Affects: `library/patches/current.md`.

**11. The maker tests the same behaviour in simulation, and the angle lead explains its result.**
- With heating current stuck at its 40 A limit, returned power goes past the 20 W setting. The test expects a *reported* 31.6 W.
- With an exact angle we get 188.5 − 4.3 (drag) − 22.6 − 112.8 = 49 W, which is 17 W off.
- With the simulation's timing, one step is 377 × 7 ÷ 30,000 = 0.088 rad. The real currents are 17.9 A and 38.6 A, and their heat is 128 W. **Truly returned: 188.5 − 4.3 − 128 = 57 W (rounded up from 56.6).** The reading error of sum G is 25 W, so the drive reports 31 W.
- **Only this one test supports the explanation.** The review also cited the 60 turns/s, 0.15 N·m, 20 W case: 15.9 W by this method. But an exact angle gives 18.1 W there, and the test accepts 15 to 24 W. It cannot tell the two apart.
- Source: `fw/test/simulation_regen_test.cc:129-284`; `fw/test/spmsm_motor_simulator.h:28-50`; `fw/test/simulation_fixture.h:591-609`.
- Type: maker's simulation, read and not run; estimate. Confidence: high that power exceeds the setting, medium on the explanation.
- Affects: the first card below.

**12. We found no published measurement of this feature.**
- Two web searches, one by us and one by the reviewer, gave only the maker's pages and unrelated products. We did not search Discord or videos.
- Type: search result. Confidence: low, two searches.

## Which setting

**Battery: `nan`.**
- The maker suggests bus voltage × allowed charge current ([guide](https://mjbots.github.io/moteus/troubleshooting/overvoltage-fault-34/)). That works for one drive. **Each drive knows only its own power, so a robot must share the figure out.**
- Example: four P42B cells side by side may take 4 × 12.6 A = 50 A, or 1.9 kW at 37.8 V. Shared by eight heavy joints: about 240 W each.
- At 240 W, ordinary lowering (104 W) stays free of extra heat. Hard braking still returns 604 to 750 W. The gain is small or nothing.
- A full, cold or disconnected battery cannot take the energy. This setting does not solve that. Use the charge limit and clamp.

**Bench supply: `0` may help, with these conditions.** This is a proposal, not permission to test. The [clamp procedure](../procedures/clamp-and-supply.md) is not yet approved for use.
- Fit the diode, capacitor, discharge resistor and clamp first. Size them as if this setting did nothing.
- Use sum C with your own current limit, and stay below both that speed and 3 rad/s until the clamp is proven.
- Do not raise the current limit just to make this setting work. That also raises the force.
- The maker allows 0 or 10 W. With an exact angle, 10 W lets up to 10 − 7.8 = 2.2 W back while lowering our load, and nearly 10 W with a light load. 10 W fills 2.2 mF from 24 to 30 V in 0.36 J ÷ 10 W = 36 ms. So start at 0.
- At 0 the motor may buzz when holding still. By hand, 0.1 turns/s of speed noise asks for √(0.72 W ÷ 0.0407) = 4.2 A. The noise figure is only an example. If it buzzes, try 10 W with the clamp working.
- Set it back to `nan` before using a battery.

## Pages to correct

| Place | Now | Should say |
|---|---|---|
| `topics/PACKAGE.md:139`, `studies/package/spec.py:40` | The limit takes braking torque away | The braking order stays. It adds heat, up to 85 A in total. `nan` is still right |
| `library/battery/cells.md`, finding 9 | Torque can fall when voltage runs out | In braking it should rise |
| `library/field/REPORT.md`, finding 4 | 85 A, no conditions | Add: 60 A order, 2 rad/s or more at the joint |
| `MEASURE.md:69` | Near 0 for a supply that cannot absorb | Keep, but call it unproven. Add that a low current limit weakens it |
| `CONTROLLERS.md:207` | moteus's usual encoder is the AS5047P, one request old | True for the c1 drawing. The x1 drawing has an MA600, whose age we have not verified |

## What would change our mind

- A run or measurement where the total stays near 60 A with both orders at their limit.
- A public source for the age of the MA600's answer, or a measurement of it. This decides between the two columns at the top.
- A battery that must take less charge, where up to 146 W a joint decides whether it trips.
- A motor with much higher resistance. The heating current then burns more, and the setting becomes useful.

## Experiment cards

| Question | Why it matters | Method | Expected by hand | Would change our minds | Load | Priority |
|---|---|---|---|---|---|---|
| 1. Does the angle lead explain the maker's 31.6 W? | Decides whether to trust sums F and G | Run the maker's saturated test. Log the simulated motor's own currents and voltage × current beside `power_W` | True 57 W, reported 31 W | True power within 5 W of reported | Light | High, first |
| 2. What happens with our motor? | Settles 85 A and the benefit | Same drive with M8325s values, 20 kHz, 60 A, 37.8 V. Run 60 A braking at 180 rad/s and 13.9 A lowering at 30, 45 and 90 rad/s. Settings `nan` and 0. Repeat with the encoder answer fresh and one step old. Log true currents and power | Total 85 A in braking. Fresh: 736, then 750 W; lowering at 90 rad/s returns 24 W. One step old: 750, then 604 W; lowering draws 7.8 W | Total under 65 A, or encoder age makes no difference | Light | High |
| 3. How old is the x1's encoder answer? | Picks the column for real hardware | Find a public MA600 source. Check the timing of the read in the pin | Fresh, or one step old | An age between the two | Reading | High |
| 4. How much energy slips out at the start? | Sizes the bench capacitor | As card 2, with 2.2 mF and no path back; sudden 13.9 A order at 90 rad/s, setting 0 | One step old: up to 0.25 J, peak up to 28.3 V. Fresh: the voltage keeps climbing | Peak above 30 V with the old answer | Light | High |
| 5. What happens when voltage runs out while braking? | Finding 6 is inference | As card 2 at 24 V, speed raised through 243 rad/s, `nan` and 0 | Braking current grows past its order above that speed; later with 0 | Braking current falls | Light | Medium |
| 6. Does the setting work on a real drive? | No measurement found | Unloaded motor with a flywheel, no arm, guarded, clamp fitted, 24 V, 10 A limit. Slow it down with `nan` and 0. Record both currents, bus voltage and supply-wire power from a meter | Heating current 10 A with code **99** at the limit; 104 only below it. Little change above about 10 rad/s at the motor. `power_W` drifts from the meter as speed rises | Heating current absent, or meter and `power_W` agree within 5% at speed | Hardware | Low, after the clamp is proven |

## Sources opened

- Pin `dfd74db`: `fw/bldc_servo_control.h`, `fw/bldc_servo.cc`, `fw/bldc_servo_structs.h`, `fw/motor_position.h`, `fw/moteus_controller.cc`, `fw/aux_port.h`, `fw/as5047.h`, `fw/ma732.h`, `fw/drv8323.cc`, `fw/drv8323.h`, `fw/moteus_hw.cc`, `fw/pid.h`, `fw/torque_model.h`, `fw/error.h`, `fw/test/simulation_regen_test.cc`, `fw/test/simulation_fixture.h`, `fw/test/spmsm_motor_simulator.h` (parts of each). Board drawings: `hw/x1/r1/aux1.kicad_sch`, `hw/c1/aux1.kicad_sch` (part names only).
- Pin documents: `docs/reference/configuration.md`, `docs/reference/encoders.md`, `docs/reference/hardware.md`, `docs/troubleshooting/overvoltage-fault-34.md`, `docs/guides/electrical-setup.md`.
- AS5047P datasheet v2-00, 2021-07-22, pp. 11-13 (saved text of the maker's sheet).
- Online: [configuration reference](https://mjbots.github.io/moteus/reference/configuration/), read through a page-summary tool. The [fault 34 guide](https://mjbots.github.io/moteus/troubleshooting/overvoltage-fault-34/) was read in the pin; online we saw only a search extract. The [MA600 product page](https://www.monolithicpower.com/en/products/ma600.html) did not load.
- Project: `independent/commercial/joint/outside/data.py` and `PARTS.md`, `joint/image/combined/joint.patch`, `joint/image/settings.py`, `studies/package/spec.py` (one line), `MEASURE.md`, `CONTROLLERS.md`, `topics/PACKAGE.md`, `topics/REGEN.md`, and in `library/`: `field/REPORT.md`, `battery/cells.md`, `battery/REPORT.md`, `heat/magnets.md`, `heat/REVIEW.md`, `bench/safety.md`.
- Cell charge currents and the motor's 40 A and 80 A ratings come from those project pages. We did not reopen the makers' sheets.

## Changed after review

The review is [regen-limit-REVIEW.md](regen-limit-REVIEW.md).

| Review point | Settled as | Change |
|---|---|---|
| The angle runs one step ahead | **Upheld for the maker's simulation. Open for a real x1** | New section and sums F and G. The c1's AS5047P answer is one request old, which cancels the lead. The x1 drawing has an MA600, age unverified |
| `0` may not keep lowering off a bench supply | **Upheld, with a speed** | Lowering returns nothing below about 3 rad/s in either case. Above that, unproven |
| Do not check with `power_W` | **Upheld** | Added at the top, in sum G and in the hardware card |
| Code 99 replaces 104 at the limit | **Upheld** | Finding 9 and the hardware card corrected |
| The 17 W gap is explained | **Upheld, on one test instead of two** | Finding 11. The review's second case also passes with an exact angle, so it proves nothing |
| 85 A exceeds the motor's 80 A for 3 s | **Upheld** | Added at the top and in finding 3 |
| Drive path heat doubles, 17 to 34 W | **Upheld** | Added to sum A |
| "Saves 146 W" sat in the wrong row | **Upheld** | First tables rewritten |
| Friction lowers 52 A to about 48 A | **Upheld** | Added to sum B |
| Run the review's card first | **Upheld** | Cards reordered. Card 2 now tests both encoder ages |
