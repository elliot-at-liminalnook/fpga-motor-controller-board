# Motor heat test: held still and moving, with and without airflow

**Not yet approved for use: desk study, never carried out.**

2026-12-23, corrected after a [safety review](motor-heat-REVIEW.md). **A plan. Nothing was built, run, bought or measured.** Expected readings are hand estimates. Buying needs the owner's written yes. [What changed, and what a second person must check](#what-changed-after-the-review) is at the end.

**If this page is ever approved, the held-still part comes first. It needs one bare motor, one bench supply, temperature sensors and an independent cut-off. It needs no drive, gear, brake, arm or load.** It answers the largest open question: how hot the worst winding gets for each watt.

**Plan two days, plus a third for the repeat.** Five runs of about 90 minutes are 7.5 hours before any cooling time. Do not hurry a step because the day is ending.

**The likely answer is "cannot tell".** Our guess of 2.55 K/W, with its ± range, crosses the 2.4 line ([pass table](#pass-fail-cannot-tell)). That is still useful: it shows whether the guess is about right.

**The moving part is not ready.** It waits for a tested stop, a fixed guard and a small command program that nobody has written ([gate](#part-b-moving)).

**Safety in four lines**

- Nobody touches the motor, or opens the guard, unless the supply is off, unplugged from the motor, and the meter reads close to 0 V.
- No arm, gear, lever or weight is ever fitted in this test.
- The motor can burn skin. Wait until every sensor is below 40 °C.
- Someone stays in the room for the whole of every run. Stop at the first smell or smoke.

## Words

- **K/W:** degrees of rise for each watt of heat. Lower is better.
- **Phase:** one of the motor's three windings. **Lead:** one of its three thick wires.
- **Shell:** the outer part that turns. The magnets sit in it.
- **Taper:** the temperature range where the drive lowers its current.
- **Bad day:** our pessimistic case. Weak motor, 30 % more winding resistance, twice the gear friction.
- **Time constant:** the time to finish 63 % of a temperature change.
- **Steady:** no sensor has moved more than 0.5 K in 10 minutes.

## What it decides

| Question | Now | Decision |
|---|---|---|
| Can the leg motor hold the arm for ever at 15:1? | Guess: 2.55 K/W in the worst winding. Published motors, scaled by us: 1.3 to 2.7 ([heat report](../heat/REPORT.md), finding 4) | Keep 15:1, change the taper, or change motor or gear |
| Is a fan on the motor worth a duct? | The weakest published gain is 1.42 times ([similar motors](../heat/similar.md), finding 8) | Duct or no duct |
| Does turning cool the motor by itself? | Unknown for this motor | Whether held still is the case to design for |
| Does the motor's own sensor see the hottest winding? | May read 4 to 18 K low (estimate, same page) | How far below the limit the drive must stop |

It does not decide between a bought and a custom drive. Both would use this motor.

**Why it matters.** The maker prints 40 A in free air and 60 A in forced air. It gives no air temperature, no speed and no figure for holding still ([maker's motor page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html), M8325s table).

## The idea

A steady direct current makes the same heat as a motor holding a load, but no steady torque. The rotor turns by at most 9 degrees, lines up with the current, and stays there. *By hand:* half of one magnetic cycle, 180° ÷ 20 pole pairs = 9°.

**One feed copies the worst standstill.** The current goes in through lead A and out through B and C, joined together.

- If the windings are joined in a star, phase A carries I and the others I/2. The heat splits 4 : 1 : 1.
- That is the worst angle of a held joint at I amperes peak. So 20 A here means 20 A in our other pages.
- Total heat is 1.5 × R × I², with R the resistance of one phase.

**A second feed is needed, because we do not know how the motor is wound.** In a delta, the windings form a triangle, and the feed that splits 4 : 1 : 1 is A in, B out, C open. At equal heat it needs 0.866 times the current: 1.5 I² = 2 × (0.866 I)². Run both and keep the hotter result.

**Two thermometers that share little.** Sensors are glued to the coils. The copper is also its own thermometer: its resistance rises 0.385 % of its 25 °C value per kelvin ([NBS Handbook 100](https://nvlpubs.nist.gov/nistpubs/Legacy/hb/nbshandbook100.pdf), Table 3, 100 % conductivity). The often-quoted 0.393 % belongs to 20 °C. Our model uses 0.393 % from 25 °C (`joint/outside/data.py:27`), which is 2 % too steep. For a 4 : 1 : 1 feed:

> T_copper = 25 + (R_hot ÷ R_25 − 1) ÷ 0.00385
>
> T_worst = 1.5 × T_copper − 0.25 × (T_cool1 + T_cool2)

*Why:* each phase counts in the resistance by its share of the heat: ⅔, ⅙, ⅙. This is our derivation. If the cool coils cannot be reached, the worst phase lies between T_copper and 1.5 × T_copper − 0.5 × T_mount.

**"Worst winding" here is an average along that winding.** Copper deep in a slot can be hotter than this average and hotter than a sensor on the coil end. This test cannot show by how much.

## Parts and instruments

Prices were seen on 2026-12-23, mostly in search results. Check stock and price again. No supplier was contacted.

| Item | Needed | Example and price seen |
|---|---|---|
| Motor, ODrive M8325s | One, bare. 840 g, 92 mm, four M4 holes on a 40 mm circle | [$149, shown as sold out](https://shop.odriverobotics.com/products/m8325s); [€149 in Europe](https://eu.odriverobotics.com/shop/motor-with-encoder-magnet-m8325s-100kv) |
| Bench supply with current limit | 25 A at under 3 V, steady to 0.2 % for hours | Korad KWR102, 0–30 V, 0–30 A, 300 W. Current set to 0.5 % + 5 mA; load regulation 0.1 % + 5 mA ([manual](https://www.welectron.com/mediafiles/manuals/korad/Korad_KWR100_Manual.pdf), "Specifications", printed p. 10). [€250 before tax](https://eleshop.eu/korad-kwr102-power-supply.html), search listing |
| Shunt: a known small resistor that shows the current | 50 A, 75 mV, class 0.5 | Generic, [$7.49](https://www.newegg.com/unique-bargains/p/0HZ-0026-00072). A maker's version: [Accuenergy](https://accuenergy.com/products/dc-current-shunt), price not seen |
| Multimeter | 0.1 mV steps at 1 V, 0.01 mV steps at 30 mV, 0.1 % | No suitable price confirmed. The $20–60 meter in [MEASURE](../../MEASURE.md) may be too coarse. Read its data sheet first |
| Four-channel temperature logger, type K | 0.1 K steps. Channels agree within 0.5 K after the check below | PerfectPrime TC41, [$103](https://www.newegg.com/p/0X6-0F9M-00HX9), search listing. Its accuracy line was garbled: unverified |
| Seven thin sensors, type K, plastic-film insulation | Usable to 150 °C or more. Two five-packs | Five-pack 5TC-KK-KI-30-1M, 260 °C, [$87.62](https://dwyeromega.com/en-us/ready-made-insulated-thermocouples/5TC/p/5TC-KK-KI-30-1M), search listing |
| Fan, 80 mm, 12 V, with finger guard and its own supply | Same model as you would build in | Noctua NF-A8: 55.5 m³/h free flow, 0.96 W at most ([maker](https://noctua.at/en/products/fan/nf-a8-pwm/specification)). Price not seen |
| **Independent heat cut-off** | A ready-made plug-in thermostat that opens the supply's **mains** when its own probe is too hot. Rated for the supply's input. Do not wire mains yourself | Not chosen, price not seen. Choose from a data sheet |
| **Mains timer** | Ready-made, plug-in, 2.5 hours, stays off afterwards | Not chosen, price not seen |
| Test resistor for the supply's trips | 1 Ω, 10 W or more | Not chosen, price not seen |
| Power connector near the supply | 30 A or more, no bare metal when open | Not chosen, price not seen |
| Diode across the motor, if the supply's maker wants one | 30 A or more, 45 V or more | Not chosen, price not seen |
| Mount, guard, cables, smoke alarm, eye protection | See wiring | Not priced |
| *Part B only:* moteus x1 and fan | | $175 and $32, project list prices |

**Two buying traps**

- **Some bench supplies are forbidden for motors by their own manual.** The Manson HCS-3602 manual says not to use it with motors or inductive loads (section 2). It also starts at 1 V. The Korad manual we searched has no such line. That is not a permission. Ask the maker two things: is 20 A into 0.05 Ω with a motor winding allowed, and is a diode needed?
- **A 5 A supply cannot do this test.** At 5 A the heat is 1.5 × 0.024 × 25 = 0.9 W, a rise of about 2 K.

**Sensor tolerance.** An ordinary type K sensor may be 2.5 K off, a class 1 sensor 1.5 K ([WIKA IN 00.23](https://cn.shop.wika.com/upload/DS_IN0023_en_co_51542.pdf), IEC 60584 table, read as a search extract). The common-temperature check in step A3 removes most of the difference between channels.

## Wiring in words

**Mount**

1. Bolt the motor's fixed face to a glass-fibre board, on four metal spacers about 20 mm high. Do not use printed plastic: it may soften. Do not use wood under a hot part.
2. The four M4 × 10 mm screws supplied may not suit your board. A screw that is too long can reach the windings. **The maker's page gives no depth. Ask the maker, or measure the hole and let the screw enter at least 1 mm less.** After tightening, repeat the lead-to-body check.
3. Bolt the board to something heavy that cannot tip or burn.
4. Nothing is fixed to the shell.

This mount carries little heat away, so it is the harsh case. A later run on the real metal bracket shows what the joint gains.

**Guard**

1. Use a fixed cover that needs a tool to open. Put a clear polycarbonate sheet on your side and wire mesh on the other sides and top, so air can pass.
2. Mesh openings up to 6 mm, at least 20 mm from the shell ([bench safety](../bench/safety.md), finding 12, from WorkSafe NZ Table 3).
3. **Use the same guard in every run**, also when nothing turns. The guard changes the air.
4. Meters, supply, computer and stop switch stay outside. You never reach in to read anything.
5. **Closed for every step with power, also the short ones.** At switch-on the shell can kick: 20 A × 0.083 N·m/A is up to about 1.7 N·m for a moment.

**Supply** (Korad KWR102, [manual](https://www.welectron.com/mediafiles/manuals/korad/Korad_KWR100_Manual.pdf), printed pages)

1. **Use the rear terminals only.** They are rated 30 A (p. 4). The front sockets are limited to 10 A (p. 3): cover them.
2. Set the 115/230 V switch on the back to your mains before the first plug-in (p. 4).
3. Leave remote compensation (long press of OCP) and the external trigger (long press of OVP) off (p. 6). With the trigger on, joining two rear terminals starts the output.
4. Fit the 30 A connector in the motor cable close to the supply. Open it only with the mains off.
5. The supply's mains goes through the timer and the thermostat.
6. Another supply has other keys and limits. Read its manual and rewrite this list.

**Thermostat probe.** Glue it beside the coil sensors and set 95 °C. If the coils cannot be reached, put it on the fixed face and set 60 °C. That second place is weak: the winding is hotter by an unknown amount.

**Power, feed 1**

1. Supply plus goes to one end of the shunt. The other end goes to lead A.
2. Leads B and C are bolted together and go to supply minus.
3. Use cable rated for at least 30 A by its maker, as short as practical.
4. **Diode: only if the supply's maker asks for it.** The stored energy is tiny: about ½ × 15 µH × (20 A)² = 3 mJ. If fitted, the stripe (cathode) goes to lead A and the other end to the B–C joint.
5. Cover every joint. A low voltage still melts metal at 25 A.

**Feed 2:** supply plus to A, minus to B. Lead C is insulated and open. Move the diode's other end, if there is one, to B. Then repeat the diode check in step A4.

**A backwards diode is a hidden danger.** It stays closed at 1 A and 5 A, then takes part of the current at 20 A. *By hand, if it holds 0.5 V:* the motor gets 0.5 ÷ 0.036 = 14 A, not 20. K/W then reads about 30 % too low, which can turn a fail into a pass.

**Sense wires.** Solder thin wires to A, B and C as close to the motor body as you can. They carry no load current, so cable loss does not count. In feed 1, read A–B and A–C and average them.

**Temperature sensors**

| Name | Place |
|---|---|
| T1, T2, T3 | On the coil ends of three different phases, with thin film and high-temperature glue |
| T4 | On the fixed mounting face |
| Air | 0.3 m from the motor, level with it, out of the fan's stream |
| Shell | Outside of the shell, taped, with a loose loop for the 9 degree twitch. **Part A only: remove it before anything spins** |
| Diode | On its case, if one is fitted. It should stay near air temperature |

- That is up to seven points for four channels. A second logger is best, because the shell has a stop limit. With one logger, bring all sensor plugs outside the guard. Log T1, T2, T3 and the shell, and swap the others in at each written reading.
- **We could not confirm that the coils can be reached.** The shop pages do not say. If they cannot, do not take the rotor out. Use the copper method and T4.
- Find which coil belongs to which feed in step A5.
- The motor's own sensor is a 10 kΩ NTC, a resistor that falls as it warms, constant 3435 (maker's page). Read it with an ohmmeter, not through a drive.

| Real temperature | 25 °C | 40 °C | 60 °C | 80 °C | 100 °C | 110 °C |
|---|---:|---:|---:|---:|---:|---:|
| Own sensor | 10,000 Ω | 5,760 Ω | 2,980 Ω | 1,660 Ω | 987 Ω | 776 Ω |

*By hand:* 10,000 × e^(3435 × (1/T − 1/298.15)), T in kelvin.

## Check before power

Everything is off and unplugged. Tick each line in writing.

- [ ] No arm, gear, lever, tool or loose screw on or near the shell. The shell turns freely by hand.
- [ ] Each lead to the motor body: no connection, over 1 MΩ.
- [ ] Each temperature sensor to each lead, **and each sensor to every other sensor**, with the logger unplugged: no connection.
- [ ] Diode, if used, tested **before** it is fitted: the meter conducts only towards the stripe. Fitted, the winding hides it. Check by eye that the stripe faces lead A.
- [ ] Every power joint pulled by hand and covered. Rear terminals in use, front sockets covered.
- [ ] Step A0 passed today, and the results are written down.
- [ ] Supply alone, motor not connected: voltage limit 2.5 V, current limit 1 A, over-voltage trip 3.5 V **and switched on**, over-current trip 2 A **and switched on**. Both lamps are lit.
- [ ] Guard closed with its screws. Smoke alarm tested. Nothing that burns within 0.5 m.
- [ ] The switch that kills the supply's mains is in reach from outside, and was tried once.
- [ ] Motor untouched in this room for at least 4 hours. All sensors agree within 1 K.

## Part A: held still

The current is always set with the output off. Never plug or unplug a power wire with the output on.

**An exception to a project rule.** [MEASURE](../../MEASURE.md) rule 8 forbids direct current in a motor, because a drive can keep it on when the computer hangs. Part A uses no drive, arm or lever. The bench supply, its trips and the outside cut-off take that place. The rule stays in force wherever a drive is connected.

**A0. Prove every trip without the motor.** Connect the 1 Ω resistor in its place.

1. **Empty the memory keys.** One short press of M1 to M5 recalls a stored setting (Korad p. 5). Store 0 V and 0 A in all five. *Why:* a stored 30 A gives 32 W, and the project model puts the worst winding near 146 °C.
2. **Over-current trip.** Set 2 V, 2 A and a trip at 1 A. Switch the trip on: that is a separate step from setting it (p. 5). The output must go off.
3. **Over-voltage trip.** Set the over-current trip back to 2 A. Set the over-voltage trip to 1 V and switch it on. Output on at 0.5 V, then turn the voltage up. It must go off near 1 V.
4. **Thermostat and timer.** Warm the probe in hot water and set the thermostat below that temperature. The supply's mains must go off. Try the timer at its shortest setting.
5. **Mains return.** With nothing connected, set 1 V, output on, cut the mains and restore it. The output must stay off. The manual does not say what happens.

If any trip fails, or the output returns by itself, **stop here**.

**Settings for every run from A4 on**

- Over-current trip: 10 % above the run's current. Example: 22 A for 20 A.
- Voltage limit: 1.2 times what the **supply's own display** showed in the cold reading at that current. Over-voltage trip: 0.3 V above that limit, switched on.
- **The lamp must show C.C. (constant current). If it changes to C.V., switch the output off.** The copper is too hot or a joint is bad.
- Lock the keys with a long press of LOCK (p. 6). The mains switch still works.
- Write the motor's stop voltage for this run on a card beside the meter: 1.2 times its cold value.

**A1. First light, 1 A, feed 2.** Output on. Expect about 0.048 V at the motor. Watch for one minute. Any smell, or over 0.1 V: stop.

**A2. Cold resistance.** Use feed 2 at 5 A on the pairs A–B, B–C and C–A. Switch on, read within 10 s, switch off. Turn the mains off before you move a lead, and move the diode with it if there is one. Write down the motor temperature.

**A3. Sensor check.** With the motor still cold, write down all sensors at the same moment. Subtract each one's difference from the average in every later reading.

**A4. Cold readings at full current, both feeds.** Voltage limit 2.5 V for these short steps only.

1. Feed 2, 17.3 A, ten seconds. Then make it safe, change to feed 1 and wait until all sensors are within 0.5 K of the air again, at least 30 minutes.
2. Feed 1, 5 A, ten seconds. Then feed 1, 20 A, ten seconds.
3. Film both meters from before switch-on. **Read every frame of the first ten seconds and extend the line back to the moment of switch-on.** The copper warms at once, so a late reading makes the copper method read too *low*.
4. Write down the supply's own voltage display too. The voltage limit comes from it.
5. Correct R to 25 °C: R_25 = R ÷ (1 + 0.00385 × (T − 25)). The phase resistance is R_25 ÷ 1.5 for feed 1 and R_25 ÷ 2 for feed 2, if the motor is a star.
6. **Diode check, for each feed:** the full-current value must match the 5 A value within 2 %. If it is lower, stop: the diode is probably backwards. If it is higher, look for a poor sense joint or a late reading.

**A5. Who is hot?** Put the settings for every run in place. Leave 20 A on for two minutes. In a star, one of T1 to T3 rises about four times as fast as the others at first. In a delta, two rise alike. If all three rise alike, two sensors are on the same phase or on a poor spot. Let it cool, then move them.

**A6. Run S1.** Feed 1, 20 A, no fan. Log every second for the first 5 minutes, then every 10 s. Write a full row every 10 minutes. End when steady, after about 90 minutes. If it is not steady after 2.5 hours, the timer stops it. Write "not steady".

*If a stop limit ends S1,* let it cool and repeat at **15 A** (13.0 A for feed 2), with new cold readings and settings. Use that current for S2, S4 and S5 too, and skip S3. At 20 A the stop limits cut in at about 3.9 K/W, so a poor motor needs the lower current to get a number.

**A7. Run S2.** Follow [Make it safe](#make-it-safe-before-touching-anything) first. Change to feed 2, repeat the insulation and joint checks, close the guard, set 17.3 A. Run until steady. Take the hotter feed for the next runs.

**A8. Run S3, more heat.** Work out the current first:

- Take the smaller of 55 ÷ (worst winding rise in S1 or S2) and 30 ÷ (shell rise in that run). Call it *h*.
- New current = old current × √h. Never above 25 A for feed 1, or 21.7 A for feed 2.
- If *h* is below 1.2, skip this run.
- Take a cold reading at the new current first, and set the limits from it.
- *Why 55:* hot copper makes more heat than the rule counts. With the project model, 55 leads to a rise of 57 K, not 55. An earlier value of 65 would have led to the 100 °C stop in a warm room.

It shows whether K/W changes with temperature. Still air usually cools a little better when hotter.

**A9. Run S4, fan.** Go back to the current of the hotter feed in S1 or S2. Place the fan outside the mesh, 50 mm from the guard, blowing along the motor's axis at the side with the most openings. Write down side, distance and fan voltage, and take a photo. Run until steady. **If the fan stops, switch the output off.**

**A10. Run S5, fan from the side.** Same as S4, blowing across the shell. It tells whether a duct must go *through* the motor.

**A11. Repeat S1** on another day. The difference is your real repeatability.

**A12. End.** Follow [Make it safe](#make-it-safe-before-touching-anything).

## Part B: moving

**Do not start until all of these are true.**

- [ ] Part A is finished.
- [ ] The reset and stop tests of the [bench report](../bench/REPORT.md) are passed, in its order. A drive with a free motor is its step 7.
- [ ] A command program exists that sends position-mode commands over the data bus and lets the drive time out after 0.1 s. `servo.timeout_mode` is 0. **It is not written yet.**
- [ ] Do not type the commands by hand instead. In moteus, a typed `d pos` command has **no timeout by default** (`vendor/moteus/fw/board_debug.cc:712`). If the computer hangs, the motor keeps turning.
- [ ] The shell sensor and its tape are gone. All sensor wires are tied to the fixed part and cannot reach the shell.
- [ ] With the logger unplugged, no sensor connects to a lead **or to another sensor**. The logger may join its channels inside, so two worn films could link two phases.
- [ ] The supply's trips are set again for this part, switched on and proved: over-current 3 A with the resistor, over-voltage 18 V with **nothing** connected.
- [ ] The thermostat probe stays on the coils or the fixed face, tied down, and the timer is set.
- [ ] The temperature logger runs on its own battery. The windings now carry fast switching at 15 V, which can disturb it. If readings jump when the drive starts, use readings taken just after a stop.

**What turns and how hard.** At 120 rad/s (1,146 rpm) the bare rotor holds ½ × 5.33e-4 × 120² = 3.8 J, and its rim moves at 5.5 m/s. Rotor inertia is a project estimate.

**Supply 15 V, limit 3 A, 5 A fuse, diode and capacitor as in [MEASURE](../../MEASURE.md).** The low voltage is a speed limit that no program can break: about 1,500 rpm and 6.6 J, against 17 J at 24 V. At 1,146 rpm the motor itself makes 11.5 V, so 15 V leaves a little room. Set `servo.max_voltage` to 20 V for this test only.

**No current-only or raw mode**, as MEASURE rule 8 says. So this test cannot copy a *loaded* moving motor. It uses the motor's own drag as the heater.

1. **B1.** Calibrate with the guard closed. The maker warns that the motor spins fast both ways ([calibration guide](https://github.com/mjbots/moteus/blob/main/docs/guides/calibration.md), "Important Safety Warning").
2. **B2.** Pull the data cable at the computer while turning at 10 rad/s. The motor must coast to a stop. If not, end the day.
3. **B3. Run M1, no fan.** 120 rad/s, which is 19.1 rev/s, acceleration 10 rev/s², torque limit 0.5 N·m. Run until steady, about 90 minutes. Log the supply's volts and amps.
4. **B4. Run M2, fan as in S4,** same speed.
5. **B5. Run M3, no fan, 60 rad/s.** Optional. The drive's own loss spoils this one more.
6. **B6.** Stop by letting the motor coast. Do not brake it: the supply cannot take energy back.

**Nobody can see the shell's temperature while it turns.** So the supply current stands in for it, with a stop at **1.9 A**: (1.9 × 15 − 1.8) × 1.27 = 34 K, or 59 °C in 25 °C air. Take off 0.05 A for each degree of air above 25 °C. The high friction guess needs 1.8 A, so this may end M1 early. That is a safe result. A contactless thermometer aimed through the mesh would be better.

120 and 60 rad/s are 8 and 4 rad/s at the joint with a 15:1 gear.

**Heat in the motor** = supply volts × amps − drive loss. The drive loses about 1.8 W here: 1.5 W idle plus 0.3 W at 2 A ([drive page](../heat/drive.md), maker's fit). That fit is for a higher voltage, so allow ±1 W.

**A second answer without any watts.** The motor's heat store does not change between runs. So time constant still ÷ time constant moving = how much better it cools while moving. Fit both from the logs, leaving out the first 5 minutes.

## Expected readings, by hand

Air 25 °C. Winding 24 mΩ per phase (maker's page). Copper heat rises with temperature and is included. These are two guesses, not limits:

- **Project model:** worst winding 2 × 1.27 = 2.55 K/W.
- **Two-part model:** 0.3 K/W from winding to body and 0.97 from body to air. Worst winding 2 × 0.3 + 0.97 = 1.57 K/W.

| Step | Motor volts, cold | Heat, cold | Worst winding, project model | Worst winding, two-part | Cool windings, two-part | Fixed body, two-part |
|---|---:|---:|---:|---:|---:|---:|
| A2, 5 A, two leads | 0.240 V | 1.2 W | – | – | – | – |
| S1, 20 A, feed 1 | 0.720 V | 14.4 W | 68 °C | 50 °C | 42 °C | 40 °C |
| S2, 17.3 A, feed 2 | 0.830 V | 14.4 W | as S1 if delta | 47 °C if star | 40 °C if star | 40 °C |
| S3, 22.6 A, feed 1 | 0.814 V | 18.4 W | 82 °C | 57 °C | 48 °C | 45 °C |
| S4, 20 A, weakest published fan gain | 0.720 V | 14.4 W | 54 °C | 43 °C | – | – |

- *Example, S1, project model:* 14.4 × 2.55 = 36.7 K. Hot copper makes more heat: 36.7 ÷ (1 − 0.00385 × 36.7) = 42.8 K.
- *S3* is the project model's current: 20 × √(55 ÷ 42.8) = 22.6 A. If the motor is cooler, the rule gives more, up to 25 A.
- *Example, S1, two-part:* the copper's average rise is 1.42 K/W. Heat becomes 14.4 ÷ (1 − 0.00385 × 14.4 × 1.42) = 15.6 W. The worst winding rises 15.6 × 1.57 = 24.5 K. The motor then reads about 0.78 V.
- **If the winding is 32 mΩ,** as one user's drive read, A2 shows 0.320 V and S1 starts at 0.960 V. The K/W should stay the same.
- **Time constant:** about 20 minutes. MAD8318 heat store 735.5 J/K, scaled by weight to 956 J/K, × 1.27 K/W = 1,214 s. Four of them are 81 minutes.

| Moving run | Drag heat, student's friction | Drag heat, project's friction | Rise at 1.27 K/W |
|---|---:|---:|---:|
| 120 rad/s | (0.102 + 0.057) × 120 = 19 W | (0.165 + 0.046) × 120 = 25 W | 24 to 32 K, less if turning helps |
| 60 rad/s | 7.8 W | 11.3 W | 10 to 14 K |

The student's friction was measured only up to 10 rad/s ([M8325s page](../heat/m8325s.md), finding 7). At 120 rad/s it is a stretch.

## Table to fill in

One row every 10 minutes, and one at the end.

| Run | Time | Set A | Shunt mV | Volts A–B | Volts A–C | T1 | T2 | T3 | T4 mount | Shell | Air | Own sensor Ω |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | | | | |

Shunt: 75 mV is 50 A, so 20 A is 30.0 mV.

| Result | S1 | S2 | S3 | S4 | S5 | S1 again | M1 | M2 |
|---|---|---|---|---|---|---|---|---|
| Heat, W = V × A | | | | | | | | |
| T_copper, °C | | | | | | | – | – |
| T_worst from copper, °C | | | | | | | – | – |
| Hottest sensor, °C | | | | | | | | |
| **K/W = (higher of the two − air) ÷ W** | | | | | | | | |
| ± K/W | | | | | | | | |
| Time constant, min | | | | | | | | |
| Own sensor minus hottest, K | | | | | | | | |

The T_worst formula holds only for a feed where one winding is much hotter than the other two. Where two are alike, T_copper is already the worst.

## Pass, fail, cannot tell

The [second heat check](../heat/SECOND.md) rejected a single pass line. So the result is a number, and this table says what it allows. All limits are for 15:1, a hold without end, 40 °C air and a 110 °C stop. They are our estimates.

**Write the ± range first, for example "2.39 to 2.71". Look for a verdict second. If the range crosses a line, the verdict is "cannot tell". Never round to the nearer line.**

| Worst winding, still, no fan: whole range | Meaning |
|---:|---|
| below 2.4 K/W | **Pass.** The bad day holds even with the 20 K taper |
| 2.4 to 4.2 | Bad day: the drive cuts current. Change the taper or add cooling. The load alone is still held, if gear friction helps |
| 4.2 to 5.0 | Holds on expected values only. Add motor airflow or more gearing |
| above 5.0 | **Fail.** 15:1 cannot hold for ever, even on expected values |

- **What this needs in practice:** a clear pass needs a reading of about 2.2 or less, and a clear fail about 5.35 or more. Our guess, 2.39 to 2.71, crosses the first line.
- **The taper:** a narrower 5 K taper moves the first line only from 2.4 to 2.6. This test cannot separate the two.
- **Sums:** 60 K ÷ (19.3 W × 1.29) = 2.40. 67.5 K ÷ (19.3 × 1.32) = 2.64. 60 K ÷ (9.33 × 1.29) = 4.99. The 4.2 is from the second heat check.
- **Hidden hot spots are not included.** The K/W is an average along the worst winding.
- **Under 1.8 K/W,** a 13:1 gear deserves another look (heat report, card A).
- If your winding is not 24 mΩ, multiply the 5.0 line by 24 ÷ your value. The bad-day lines already assume 31.2 mΩ.

| Other question | Yes | No | Cannot tell |
|---|---|---|---|
| Is a motor fan worth a duct? S1 ÷ S4 in K/W | Whole range above 1.4 | Whole range below 1.2 | Anything else |
| Does turning cool by itself? Time constant S1 ÷ M1 | Whole range above 1.2 | Whole range below 1.2 | Range crosses 1.2 |
| Can the own sensor guard a hold? | Within 5 K of the hottest | More than 5 K low: lower the drive's stop by that amount | Hottest point not known |

A fan gain of 1.4 allows only √1.4 = 1.18 times the current. The 1.2 and 5 K marks are our choice.

**Always "cannot tell" when:**

- the ± range crosses a line in the first table;
- the run was not steady;
- S1 and its repeat differ by more than 15 %;
- the hottest sensor and T_worst from copper differ by more than 8 K. Then the sensor is probably not on the hot copper. Report the higher one.

**One motor is one motor.** A pass does not cover the next one.

## Uncertainty, by hand

For S1 with the project model (rise 42.8 K). Parts are combined as the square root of the sum of squares. The sizes are our judgement.

| Source | Size | Effect on T_worst |
|---|---|---:|
| Volt and ampere repeatability, 0.2 % together | 0.2 ÷ 0.385 = 0.5 K | × 1.5 = 0.8 K |
| Cold reading, after extending back to switch-on | 1 K | 1.5 K |
| Temperature of the cold motor | 0.5 K | 0.8 K |
| Cool-phase sensors | 2 K each, same direction | 1.0 K |
| Not quite steady | 1 K | 1.0 K |
| Room air changes | 1 K | 1.0 K |
| **Together** | | **2.6 K** |

- **This holds for feed 2 only with its own cold reading at 17.3 A.** From the 5 A reading instead, a 0.4 % meter error alone adds about 1.5 K.
- The cold-reading line is one-sided: a late reading makes the result too low, which is the unsafe direction.
- Heat: 0.5 % for current and 0.5 % for voltage give 0.7 %.
- **Result: ±6 % if the rise is 43 K, ±11 % if it is 25 K.** That is 2.55 ± 0.16 or 1.57 ± 0.17 K/W. This is why S3 is worth doing: a rise of 40 to 57 K brings it to about ±7 to 5 %.
- **Fan gain:** two runs with the same instruments, about ±8 to 15 %.
- **M1:** ±1 W of drive loss in 19 W is 5 %. Drag heat made in the shell or bearings warms the coils less, and this test cannot tell how much. So the time constants count more than M1's K/W.
- **Not in the sum:** differences between motors, the real bracket, a closed cover, 40 °C air instead of 25.

## Stop conditions

Switch the output off at once if:

- **any coil sensor or T_worst reaches 100 °C.** Our working limit is 110 °C; the maker prints none;
- **the shell reaches 60 °C** (Part A; in Part B the 1.9 A limit stands in for it). The magnet grade is not published. The strictest sheet we found, [N52](https://www.arnoldmagnetics.com/wp-content/uploads/2017/11/N52-151021.pdf), shows its data only up to 60 °C ([magnets page](../heat/magnets.md));
- **the own sensor falls below 1,660 Ω, which is 80 °C.** It may read 4 to 18 K low, so the winding can already be at 84 to 98 °C;
- **the motor voltage passes 1.2 times its cold value at the same current.** The copper is then 0.2 ÷ 0.00385 = 52 K warmer *on average*. In our two models the worst winding is at about 82 or 94 °C;
- the voltage jumps by more than 5 % in a minute;
- the supply's lamp changes from C.C. to C.V.;
- any joint, cable, the shunt or the diode passes 60 °C;
- a sensor goes blank or freezes, or the fan stops in a fan run;
- there is smell, smoke, noise, or anyone must leave the room;
- *Part B:* shaking, rubbing, a loose wire, speed above 130 rad/s, supply above 18 V, or supply current above 1.9 A for more than a few seconds after the start.

**These limits need a person watching.** The trips, thermostat and timer are a second line, not a reason to leave.

If a limit stops S1, that is a result, but only an "at least". Divide the worst rise at that moment by the watts at that moment: the true K/W is higher. Then use the 15 A repeat in step A6.

## Make it safe before touching anything

1. Output off. The current reads zero.
2. *Part B:* wait until the shell stands still, seen through the panel.
3. Switch off the supply's mains and pull its plug. Then open the 30 A connector near the supply. Leave the covered rear terminals alone.
4. Meter on the leads: close to 0 V. *Part B:* also across the drive's capacitor.
5. Leave the fan on and the guard closed until every sensor is below 40 °C. Allow about 30 to 60 minutes.
6. Only then remove the guard screws. The coils can be hotter than the sensors show. Keep fingers off them.

**If it smokes:** cut the mains from outside. Do not open the guard. Leave the room if smoke continues, and call the fire service.

An emergency stop button does not replace step 3.

## What this test does not show

- **Heat at full load while moving.** Part B heats by drag only. *Our estimate for a loaded moving motor:* copper heat × (inner + outer K/W, moving) + drag heat × outer K/W, moving.
- **The motor in the joint.** Gearbox, brake coil and covers add heat or block air. Repeat S1 and S4 on the real bracket.
- **Short bursts.** The first minutes of S1 give a hint only.
- **Whether moteus reads the motor sensor correctly.** It expects another constant and reads low. That is card B of the [heat report](../heat/REPORT.md).
- **Magnet damage or long-term ageing of the insulation.**

## Findings made while writing this

| Claim | Source | Type, confidence | Affects |
|---|---|---|---|
| A typed `d pos` has no timeout by default | `vendor/moteus/fw/board_debug.cc:712-713` | Code reading, high | MEASURE rule 9: it covers bus commands, not typed ones |
| At least one 30 A bench supply is not allowed on motors | Manson HCS-3600/3602/3604 [manual](https://www.mikrocontroller.net/attachment/653485/7673-3600-0015.pdf), section 2 | Maker's warning, high | MEASURE shopping list |
| 45 minutes, as in MEASURE test 9, is too short for this motor | 1 − e^(−2,700 ÷ 1,214) = 89 % of the final rise | Estimate, medium | MEASURE test 9 |
| 15 V instead of 24 V cuts the bare rotor's worst runaway from 17 to 6.6 J | ½ × 5.33e-4 × 157² | Estimate, medium | Bench order, step 7 |

**Order of work:** Part A S1 to S4 first. S5 and the repeat next. Part B last. *Load:* hardware. *Priority:* high, before a second motor is bought.

## What changed after the review

| Change | Before | Now |
|---|---|---|
| Voltage stop | 1.3 times cold | 1.2 times cold |
| Own-sensor stop | 987 Ω | 1,660 Ω |
| Supply current stop, Part B | 2.5 A | 1.9 A, less in warm air |
| Heat rule for S3 | 65 | 55, so 22.6 A and 82 °C in the project model |
| Backwards diode | Looked at by eye | Diode only if the maker asks, plus a 5 A against full-current check for each feed |
| Automatic protection | None beyond the supply's limits | Trips switched on and proved, empty memory keys, locked keys, thermostat, timer |
| Supply terminals | Not named | Rear only. Front sockets carry 10 A at most |
| Cold readings | One feed, 2 to 3 s late | Both feeds, extended back to switch-on |
| Pass table | Five bands | Four bands, range before verdict |
| Time | One day | Two days plus the repeat |
| Copper constant | 0.393 % from 25 °C | 0.385 % from 25 °C, now sourced |

**Where this page differs from the review**

- **Voltage limit.** The review asked for 1.25 times the supply's display after ten minutes at 20 A. By then the copper is already warm, so that acts later than the new voltage stop. This page uses 1.2 times the *cold* display.
- **Repeat at 15 A.** The review did not ask for it. The tighter stops would otherwise hide every result above about 3.9 K/W.
- **Thermostat.** Ready-made and plug-in, so that a beginner wires no mains. Its settings, 95 °C and 60 °C, are our choice.

**A second person must check, before any power**

1. The supply maker's written answers: a motor winding as load, and whether a diode is needed.
2. Thermostat and timer, against their data sheets: ratings, probe position, and what happens when the motor cools again. Some switch the mains back on by themselves.
3. Every trip in step A0, seen by both people.
4. The wiring against this page, the diode's direction, the rear terminals and the mains-voltage switch.
5. Screw depth, and no connection from lead to body after tightening.
6. The stop card for each run, worked out again from the cold readings.
7. The sums for the 1.2, 1.9 A and 55 limits. They rest on two guessed heat models. A real motor may fit neither.
8. All of Part B again, once its command program exists.

**Still unverified:** prices and stock, the logger's accuracy, the supplied screws, whether the coils can be reached, and whether the supply's output stays off when the mains returns.
