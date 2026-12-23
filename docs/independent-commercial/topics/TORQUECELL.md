# A $7–15 load cell beats motor current on a geared joint, if its mount hardly sticks

**Let the motor and gearbox turn slightly on a bearing, and stop them with a bought load cell on a short lever.** In our simulation of slow motion this cut torque error, compared with the best estimate from motor current, by:

- about 17 times on a geared finger;
- 10 to 12 times on the arm;
- **2.3 times on the heavy joint while moving**, or 4 times counting time at rest.

**The cell and lever then hold the whole load. If either breaks, the gearbox turns freely, the load falls, and a brake on the motor cannot stop it.** Add [two solid stops](#the-mount-needs-stops). Nobody may be under the load or within reach.

Parts are about $40–77 per joint, without those stops. The gain depends on the bearing. On the heavy joint, current is just as good while moving once the bearing sticks by more than about 0.5 N·m.

Nothing here was measured by us. Corrected 2026-12-21 23:59 UTC after an outside review; the changes are listed below. Project joints are from commit `b4a9646`.

## What to use

"Error" is the size that 95% of errors stay under, for the middle unit of 32 simulated ones. Each was calibrated at 25 °C, then used for an hour while warming to 50–60 °C, with moves lasting 2–8 s.

| Joint, rated load | Use this | Parts per joint | Error with it | Error from motor current |
|---|---|---:|---:|---:|
| Finger, 0.14 N·m, geared servo | Miniature load cell (TAL221 type) at the motor, outside the finger | $40 | 0.005 N·m | 0.075 N·m |
| Finger, 0.14 N·m, 10:1 low-friction cable drive | Probably no sensor. **Measure cable drag first** | $0 | – | 0.006–0.008 N·m |
| Arm, 1.6 N·m | 20 kg straight-bar cell on a 50 mm lever | $52 | 0.046 N·m | 0.54 N·m |
| Heavy, 8.64 N·m, small sideways loads | Bought torque flange, 50 N·m, with no extra bearing | $180 | 0.065 N·m | 0.74 N·m, 0.44 moving |
| Heavy, if a support bearing is needed anyway | 50 kg straight-bar cell on a 75 mm lever | $77 | 0.18 N·m | 0.74 N·m, 0.44 moving |

- **Better current sensing does not close the gap.** Going from 200 mA of error to 2 mA took the heavy joint from 0.76 to 0.74 N·m overall, and from 0.50 to 0.44 while moving. Below 20 mA nothing changed.
- **The figure at rest rests on an assumption.** We let friction sit anywhere in its range when the joint stops. If it keeps its last direction instead, heavy current error falls from 0.74 to 0.43 N·m, and the gain from 4 to 2.4 times. Recordings of three real servos support a larger error at rest: 0.86–1.47 N·m nearly still, against 0.31–0.57 moving ([our analysis](../../../independent/commercial/external/mechanics/dxl_result.json)).
- **The project sets no accuracy target for output torque.** We compare methods; we cannot say "pass".

## The mount matters more than the sensor

**Stiction** is the small torque needed to start a bearing moving. The sensor cannot see it. Our base case, at most 0.5% of the sensor's range, is an estimate.

| Heavy joint, stiction in the mount | Error, all | Error, moving |
|---|---:|---:|
| Up to 0.17 N·m, 0.5% of range (our estimate) | 0.18 | 0.19 |
| Up to 0.35 N·m, 1% | 0.31 | 0.32 |
| Up to 0.52 N·m, 1.5% | 0.44 | 0.46 |
| Up to 0.69 N·m, 2% | 0.58 | 0.60 |
| Up to 1.4 N·m, 4%, as [one published spring joint](https://pmc.ncbi.nlm.nih.gov/articles/PMC13861608) saw with a sealed bearing | 1.11 | 1.16 |
| *Motor current, for comparison* | *0.74* | *0.44* |

**The lever stops winning at 1.4% while moving and 2.6% overall.** The arm still wins at 4%, though by only 1.4 times while moving.

Test the bearing before trusting it. On the heavy joint, 90 g hung 200 mm out makes 0.18 N·m. The reading must move. If it takes more than 250 g, do not use this mount.

**A flange avoids the bearing only if it carries every sideways load itself.** The vendor rates the 50 N·m size for 50 kg (490 N) sideways and 120 kg along its axis, and says accuracy is unaffected within that ([customer question on the product page](https://www.ato.com/reaction-torque-sensor-flange-to-square-drive-2-to-200-nm)). It gives no bending limit. The [gearing study](GEARING.md) simulates 371–626 N at the foot of an 8:1 leg landing from 5 cm, highest with a hard foot. A leg may therefore need a support bearing. With one, the flange gives 0.19 N·m, no better than the lever.

## The mount needs stops

*Added on 2026-12-23.* Fit two solid metal stops, one each way. They must catch the housing before the cell reaches its safe limit, and carry the hardest brake stop. **We have not designed, priced or tested them.**

| Sensor | Reads to | Safe limit, 120% | May break, 150% |
|---|---:|---:|---:|
| Arm, 20 kg cell on 50 mm | 9.8 N·m | 11.8 N·m | 14.7 N·m |
| Heavy, 50 kg cell on 75 mm | 37 N·m | 44 N·m | 55 N·m |
| Heavy, 50 N·m flange | 50 N·m | 60 N·m | 75 N·m |

Percentages are the makers' ([TAL220 data sheet, p. 1](../../../independent/commercial/studies/torquecell/sources.csv); flange product page). The torques are ours, by hand.

- **A brake stop can pass all of these.** In our simulation of another heavy joint, with a 15:1 gear, one at full speed put 84 N·m on gear and flange ([parts](../../../independent/commercial/joint/outside/PARTS.md)). We did not work it out for this page's joint.
- **The flange has the same weakness**, and carries the load in line. A larger one, 100 N·m, was chosen for that other joint.
- **Our simulation did not test a stop.** It tried a smaller cell, sized for a stop at 1.5 times rated load, and lost no accuracy. A stop that rubs in normal use would spoil the reading.

## Fast motion adds an error

A floating housing also feels the rotor speeding up. That torque is rotor inertia × gear ratio × joint acceleration. At the project's 100 rad/s² on the heavy joint it is **0.25 N·m**, or 0.42 N·m with the likelier rotor inertia from the gearing study.

- Subtract it using measured acceleration. If 20% is left (our estimate), 0.05–0.08 N·m remains.
- An estimate from motor current has the same problem eight times larger, 2.0–3.4 N·m, because the gear multiplies it.
- A flange on the output side does not feel it.

## Keep the cell cool

Our simulated session ends hotter than the recommended cells are specified for.

| Cell | Works to | Drift specified to |
|---|---:|---:|
| TAL220, Phidgets 3133 | 55 °C | 40 °C |
| TAL221 | 40 °C | 60 °C, though its sheet may have swapped the two |

Put the lever between the cell and the motor's heat, and keep the cell below 40 °C. In simulation, drift three times steeper above 40 °C changed nothing that matters (0.185 against 0.184 N·m). That is because we re-zero every 10 minutes. It is not evidence about a real hot cell.

## All options

Same 95% error, in N·m. Costs include our estimates for brackets and wiring, but not labour.

| Method | Finger | Arm | Heavy | Parts, heavy | Verdict |
|---|---:|---:|---:|---:|---|
| Load cell on a lever | 0.005 | 0.046 | 0.18 | $77 | Best value if the bearing is free |
| Bought torque flange, $135 | 0.005 | 0.016 | 0.065 | $180 | Most accurate if it needs no extra bearing |
| Premium sensor, $1,470 | 0.006 | 0.014 | not sold above 20 N·m in this range | – | No gain worth the price |
| Home-made strain gauges on an aluminium spoke | 0.005 | 0.090 | 0.36 | $85 | Works, but gluing decides the result |
| One angle sensor directly across a spring | 0.006 | 0.081 | 0.30 | $84 | Works. Softens the joint |
| Two calibrated encoders (MA600), one each side of a spring | 0.023 | 0.28 | 1.1 | $113 | Poor |
| Two ordinary encoders (AS5047P), uncalibrated | 0.14 | 1.9 | 8.7 | – | Worse than current |
| Same, after an unloaded sweep that leaves 10% of the angle error | 0.035 | 0.49 | 1.7 | – | Poor. Slightly better than current on the arm, worse on heavy |
| Magnetic disk, research | – | – | 1.3, budget only | not sold | Earth's field alone could add 1.1 N·m |
| Optical, research | – | – | 0.42, budget only | not sold | Watch this one |
| Capacitive | – | – | unknown | price on request | No published drift for a joint sensor |

- **On the heavy joint the lever, home-made gauges and one-encoder spring cost about the same.** The $8 spread is smaller than the uncertainty in our bracket prices. Choose by accuracy.
- **Why two encoders do badly.** Each angle error counts as twist. Two 0.8° errors are 57% of a spring that twists 2° at peak torque. Most of that repeats every turn, so a sweep can remove it. Noise and drift remain: with no angle error left at all, heavy is still 1.1 N·m. The 2° spring and the 10% are our choices. A softer spring would read better and respond more slowly.
- **Why compliance costs control speed.** That spring would drop the heavy joint's resonance from the project's assumed 175 Hz to about 37 Hz, below its 50 Hz torque goal. A lever and cell bend too. To stay above 100 Hz, they may give no more than about 0.26 mm in total at the cell's full 50 kg (hand calculation). The cell sheets do not state deflection.
- **A cable-driven finger depends on drag we have not measured.** The 0.006–0.008 N·m assumes 0.005 N·m of drag, projected from Raven robot data. **That is probably low.** A real tendon finger ([PACT](https://arxiv.org/abs/2611.05302)) lost 14% at its first joint, about 0.023 N·m here, or five times as much. At three times our drag the error is 0.018 N·m, and at six times 0.033, so expect something near the upper figure. Then use the load cell, but at the finger end: one at the motor cannot see cable drag.
- **Home-made gauges vary.** One published pair showed 3.5–4.6% hysteresis, meaning the reading depends on the previous load ([paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC6021961)). Another measured 0.032 N·m RMS on a geared motor, against 0.164 from its current ([paper](https://arxiv.org/abs/2510.10843)).
- **Avoid printed plastic.** One printed resin load cell had 4.4% hysteresis and 1.7% creep, which is slow drift under constant load ([paper](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8197815/)).

## Connecting it to a drive you can buy

| Drive | Connection | Who closes the torque loop |
|---|---|---|
| moteus | Bridge amplifier into an analog pin on the AUX2 connector. 12-bit, readable over CAN | Your computer, though a 2 ms delay is too slow for 50 Hz ([output loop study](OUTPUTLOOP.md)). The [force sensor study](FORCESENSOR.md) shows ways to close it in or beside the drive |
| VESC | Amplifier into ADC1 or ADC2 | A script on the drive can read it (`get-adc`) |
| Novanta Everest | Two 16-bit ±3.3 V inputs meant for load cells or torque sensors | Your computer |
| Any | ADS1220 converter on a small microcontroller, up to 2,000 readings/s | Your computer |

Avoid the common HX711 board for control. It takes 50 ms to settle, too slow for a 50 Hz torque loop. It is fine for calibration.

**Bought motors have closed a torque loop, but at 30 Hz at best in what we found.** On a geared GIM8108, an outside 1 kHz loop followed a 10 N·m, 0.2 Hz sine with 0.15 N·m RMS error using a torque sensor. The motor's own current sensor gave 1.20 N·m. For a 0.2 N·m step the errors were 0.0025 and 0.069 N·m. The sensor was a research part, not one of those priced here ([paper, Tables VI and VII](https://arxiv.org/abs/2603.16040)). Those tests ran at 0.2–1 Hz. An RMD-X8 with its built-in drive, an added spring and an outside Python loop reached 30 Hz at most and 16 Hz on average ([paper, section on closed-loop bandwidth](https://arxiv.org/abs/2605.24127)). Research joints reached 70 Hz ([list](OUTPUTLOOP.md)). **We found no published 50 Hz result on a bought drive.** A separate study here closed a contact-force loop with stock moteus firmware in an emulator ([force sensor study](FORCESENSOR.md)).

## Calibrating with a known weight

1. Clamp a light arm of measured length to the joint. Weigh the weight on a 0.1 g scale.
2. Record zero, then half and full rated load on each side, going up and coming down. Wait 15 s each time.
3. Remove the load and warm the joint for 30 min. Fit zero against a temperature sensor on the cell.
4. In use, every 10 min swing evenly through the pose that carries no torque and reset the average to zero.

Steps 1–2 with only one weight came close for load cells: 0.122 against 0.108 N·m RMS on the heavy joint. **Step 3 is essential for springs**, where it cut arm error from 0.10 to 0.04 N·m RMS. Weight and arm-length errors add about 0.25%.

## Cost for a whole robot

Includes one $120 calibration kit (estimate). Prices seen 2026-12-21, without shipping, tax or labour.

| Joint, method | 1 | 24 | 48 |
|---|---:|---:|---:|
| Finger, load cell | $160 | $1,068 | $2,016 |
| Arm, load cell | $172 | $1,368 | $2,616 |
| Heavy, load cell | $197 | $1,968 | $3,816 |
| Heavy, torque flange | $300 | $4,438 | $8,756 |

Only 9–37% of each load cell price is a quoted part. **The bracket and bearing are our estimate, and they dominate.** Phidgets lists its 20 and 50 kg cells at [$7 each](https://www.phidgets.com/?prodid=224). We saw the finger cell only in its 100 g size and assumed the 1.5 kg one costs the same. Get one real quote for a bracket before budgeting.

## Does this need custom controller hardware?

**No.** Every option connects to a stock drive or a small add-on board. If Revision E goes ahead anyway, the useful feature is an amplified strain-gauge input per axis, not finer current sensing.

## What the review changed

| Objection | Our check | Result |
|---|---|---|
| "4.5–16 times" hid the weaker moving figure and the stiction estimate | Right | New headline, stiction table and break-even |
| We said the flange's side-load rating was missing | Right. It was on a page we had saved | Rating added, recommendation changed |
| So the flange should be the default for the heavy joint | Partly rejected | Only without a support bearing. With one it loses its advantage |
| Cells used above their rated temperature | Right for the TAL220. The TAL221 sheet does list compensation to 60 °C | Limits stated |
| Creep figure came from another maker's cell | Right | TAL figure used, 1.9 times larger. No visible effect |
| Finger advice hid the 10:1 stage and the drag estimate | Right | Conditions stated, two more drag cases |
| Ordinary encoders were compared uncalibrated | Right | Two swept rows. "Unusable" withdrawn |
| Rotor reaction was named but not sized | Right, but it hurts the current estimate eight times more | Section added |
| Published closed-loop test left out | Right | Added |
| Cost ranking on the heavy joint not resolved | Right | Said so. $7 cells used |

**We also found an error the review missed.** We had claimed that a hard stop and a smaller cell cut heavy error to 0.070 N·m. The model had shrunk the bearing's stiction along with the cell. With the bearing unchanged, there is no gain: 0.19 against 0.18 N·m. That advice is withdrawn.

**Added on 2026-12-23:** a later reader noted that the page never said what happens if the cell or lever breaks. Right. See [stops](#the-mount-needs-stops).

All figures come from 32 fresh units (seed 75001) run after these corrections. The earlier set is retired. Fresh units alone moved the heavy lever figure from 0.16 to 0.18 N·m, so treat second digits as soft.

## Reproduce

```
cd independent/commercial/studies/torquecell
../../bin/light python3 budget.py                    # budget.json: error terms, cost, rotor torque, lever travel
for j in finger arm heavy; do for p in table stress; do ../../bin/light python3 simulate.py $j $p; done; done   # simulation.json, about 4 min
cd ../../../.. && independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_torquecell
```

[Every input with its source and label](../../../independent/commercial/studies/torquecell/sources.csv) · [Error terms and cost](../../../independent/commercial/studies/torquecell/budget.json) · [Simulation results](../../../independent/commercial/studies/torquecell/simulation.json) · [Tests](../../../independent/commercial/tests/test_torquecell.py). `fetch.sh` downloads most of the sources.

## What this does not show

- **No hardware was measured**, and we found no independent test of these cells in a robot joint. Whether a real unsealed bearing carrying a joint stays under 0.5% stiction is unknown.
- **Two published tests set the sensor model, so they do not validate it.** It gives 0.042 N·m where home-made gauges measured 0.032, and 0.033 N·m of hourly drift where a bought flange showed 0.031–0.044.
- **Other estimates:** zero drift of home-made gauges, sideways load at 30% of joint torque, how friction falls with heat, encoder error left after a sweep, and rotor torque left after subtraction. Five times more side-load error raised the heavy result from 0.18 to 0.21 N·m.
- **Not modelled:** closed-loop control, fast motion (sized by hand above), shock, vibration, cable pull, electrical noise from the motor drive, fatigue, overload damage, and bending of the cell and lever.
- **The torque flange may still not fit.** One end is a 12.5 mm square drive, which needs a clamped adapter to avoid play. Its bending limit is unknown and its listed shipping weight is 1.5 kg.
- **The magnetic and optical rows are error budgets**, not simulations.
