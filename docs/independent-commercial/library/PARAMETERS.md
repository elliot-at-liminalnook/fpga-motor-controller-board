# Parameters: our numbers beside the published ones

**Change three inputs before trusting another distance: the arm's inertia, the hot brake's torque, and the missing slow-down torque in our planned stop.** By hand, the first two together double the hand's travel after a freeze with a nominal 4 N·m brake: from 103 mm in simulation to about 148 with a real arm, and to about 210 if the brake is also hot. That last one is a bad corner. Our published 98 mm is another machine, the middle case with a stronger brake; it becomes about 125. The third changes the ruler we measure with.

- **Four important numbers about our chosen parts were not found in print:** the gear's friction, its play as a rating, its stiffness, and the motor's cooling. Only a bench can give them.
- **Most electrical timers are good enough.** Errors there move the hand by a few millimetres. Errors in the arm, brake and gear move it by tens.
- **Nothing here favours a custom drive.** The weak numbers are mechanical, and every drive would get the same mechanics.

Written 2026-12-23. Reading and hand sums only: nothing was run, built or measured. **Our own numbers are simulation or estimates.**

## How to read the tables

**Words**
- **Inertia** (kg·m²): how hard something is to speed up or stop. Weight far from the joint counts most.
- **Play:** free movement before gear teeth touch. **Stiffness:** torque needed to twist the gear by one radian.
- **Grip time:** from switching the brake coil off to 90 % of its torque.
- **Clamp:** a switch and resistor that burn returned braking energy.
- **Bad day:** motor 10 % weak, 30 % more winding resistance, double gear friction, battery nearly empty.
- **Planned stop:** a healthy joint slowing down on purpose. We compare every fault with it.

**Paths**
- `joint/` and `studies/` are under `independent/commercial/`. `data.py` is `joint/outside/data.py`.
- Capital names such as STOPBOARD are in [topics](../topics/). Other folders are in this library.

**The action column**
- **Decided** means that at least two of three reviewers agreed. **Every other entry is a proposal.** "Open" marks a live disagreement.
- The order is our judgement: how far the hand moves, how many pages use the number, and how wrong it could be.

## First: inputs that can change a conclusion

| # | Ours, and where | Published range and conditions | Source | Evidence | Do | What it moves |
|---:|---|---|---|---|---|---|
| 1 | **Arm: 17.28 N·m with 0.18 kg·m²**, ±3 % together. `data.py:21, 39` | Geometry forbids it for a normal arm: it needs 17 kg within 0.10 m. A 4.4 kg load at 0.4 m has 0.70. An even 8.8 kg rod has 0.47 | Mechanics; [count](followup/true-arm-COUNT.md) | Our calculation, high confidence | **Change to 0.70** in a new named set. Keep the old set for comparison. Decided | Frozen drive at top speed. Middle brake (78 N·m): 98 mm in simulation → about 125. Nominal 4 N·m brake (60 N·m): 103 in one simulated run → about 148 ([win 20](guide/apply/win-20.md)). Never pair 98 with 148. A planned stop at 100 rad/s² would need about 73 A against our 60 A limit |
| 2 | **Brake torque: 4 N·m × 1 to 1.75**, 10 % less above 60 °C. `data.py:40` | 4 N·m "very likely", not guaranteed. Up to +75 %. Less 10 % above 60 °C, 20 % above 80, 30 % above 100 | mayr B.8981.EN (2023-11), p. 15 | Maker's specification | **Widen down to 2.8 N·m.** Decided. Oil or grease can take more; amount not found in print | Same stop, light arm, 4 → 2.8 N·m: 98 → 129 mm by one hand method. With row 1: **208 mm** (sum below), about 210 |
| 3 | **Planned stop sends no slow-down torque.** `joint/host.py:40`, last value 0 | Not a published quantity | [Load review](code-joint/load-REVIEW.md) | Code reading | **Send it, then rerun.** The true ruler is 8 to 23 mm shorter, by hand | Every "further than a planned stop" figure grows by that much. Also a false alarm on healthy joints |
| 4 | **Brake grip: 24.3 to 31.9 ms.** `data.py:40`, STOPBOARD:295 | 20 ms, or 15 ms before torque starts, switched on the DC side. Means, typically ±20 %. Only with voltage peaks up to 1,200 V; lower limits are slower. 90 ms switched on the AC side | mayr B.8981.EN (2023-11), p. 18 | Maker's specification | **Widen: 19.4 ms at the fast end, and add a 45 ms stress case.** Our upper end is not a guarantee. **Nobody was found publishing a maximum** | 28 → 45 ms with row 1: 145 → 186 mm, both by the hand method below, which reads 3 mm lower than win 20's 148. Also the 45 ms reset timer |
| 5 | **Gear stiffness: 1,614 N·m/rad, × 0.5 to 1.5.** `data.py:22, 38` | Ours was *calculated for a cable-driven leg*. Printed gears: 200 to 1,400, measured. One steel industrial gear: about 27,000 to 36,000 | [arXiv 1806.10632](https://arxiv.org/abs/1806.10632) sec. III; [2510.07197](https://arxiv.org/abs/2510.07197) table II; [2611.24142](https://arxiv.org/abs/2611.24142); [gears](gears/REPORT.md) | Borrowed calculation; others' measurements | **Change.** Kit with its aluminium shaft: 640 to 700, by hand. With a 65 mm steel shaft: 1,060 to 1,120. **Not published by REV** | False stops by the angle check. Peak torque. Ringing after a stop |
| 6 | **Peak torque in a brake stop: 84 N·m.** `joint/outside/PARTS.md`, BENCHDAY:274 | The kit's aluminium shaft starts to yield near 100 to 111 N·m, by hand. REV's still-load tests: the output socket broke at 250. A 5:1 stage broke at 240, but in our gear that stage sits next to the motor, so it means about 720 at the joint | [REV load ratings](https://docs.revrobotics.com/ion-build/motion/maxplanetary-system/load-ratings); [shaft count](followup/steel-shaft-or-other-gear-COUNT.md) | Our simulation; maker's still-load test | **Change: plan for 140 to 165** with a real arm and springy gear. A rigid sum gives only 91 | Shaft, gear and torque sensor. The sensor is safe to 120 N·m, last limit 150. Start brake tests at 1 rad/s |
| 7 | **Motor cooling: 1.27 K/W.** `studies/gearing/catalog.py:27–30` | Similar flat motors: 1.1 to 7.8 K/W, depending on fan and mounting. A bought 600 g motor: 4.5 with no heat sink | [Heat](heat/REPORT.md); maxon EC 90 flat sheet | Scaled estimate; others' measurements | **Widen: test 35 % worse, and once at 4.5.** **Not published for the M8325s** | How long the motor holds. Above about 2.3 K/W the bad-day 20.3 A is trimmed, by about 3 % at first. Above about 4.2 even the plain load is not held |
| 8 | **Angle check: 65 mrad.** `joint/outside/boards.py:26` | Joint sensor: 0.6° before the user's calibration, 0.1° after | MPS MA600 Rev. 1.0, p. 7 | Our simulation; maker's specification | **Keep 65 to start.** Put zero in the middle of the play. While moving, subtract the expected twist. Decided | Healthy work reaches 42 in simulation, but 67 to 71 by hand in the worst corner. So false stops are possible |

**The sum behind row 2.** This is the method from [the guess ranking](guesses/rank.md), with rows 1 and 2 combined.
- Start at 4.7 rad/s downwards. Total inertia 0.833 kg·m². Friction 2.66 N·m. Brake 2.8 × 15 = 42 N·m at the joint. Grip 28 ms.
- Falling for 21 ms: (17.28 − 2.66) ÷ 0.833 = 17.6 rad/s². The arm turns 0.103 rad and reaches 5.07 rad/s.
- Half torque for 7 ms: 0.035 rad, down to 5.02 rad/s.
- Full torque: (42 + 2.66 − 17.28) ÷ 0.833 = 32.9 rad/s². Then 5.02² ÷ 65.8 = 0.383 rad.
- Total 0.521 rad × 0.4 m = **208 mm**. For the old arm and a 4 N·m brake the same method gives 98 mm, where one simulated run gave 103. This 98 only happens to equal our published 98 mm, which belongs to a stronger, middle brake.
- Gravity is held constant, which makes the answer slightly long. Gear play and spring are left out. For the heavy arm no simulation has checked the method.

## Second: inputs that change sizes, limits or margins

| # | Ours, and where | Published range and conditions | Source | Evidence | Do | What it moves |
|---:|---|---|---|---|---|---|
| 9 | **Play: 10 mrad, 2 to 30.** `data.py:22, 38` | One user: about 35 mrad on a new two-stage REV gear, and far more after an hour of heavy use. Research gears: 2 to 45 | Chief Delphi 505971, posts 151 and 154; [play](gears/play.md) | User report; others' measurements | **Widen to at least 35.** Keep 10 as the middle. Decided. **No maker's rating found** | Angle check, shock, finger-level accuracy |
| 10 | **Gear friction: 0.61 N·m + 11.9 % of load.** One factor, 0.5 to 1.5, scales both. `data.py:22, 38` | One-stage actuator: 0.37 N·m + 8.8 %. Two-stage gear in oil: about 1.1 N·m + 5 % | [arXiv 2110.01562](https://arxiv.org/abs/2110.01562) eq. 3; [friction](gears/friction.md) | Others' measurements | **Keep the middle. Draw the parts separately:** 0.3 to 2.4 N·m and 4 to 12 %. **Not published by REV** | Lift current, push sensing, holding current. Stops move only 4 to 9 % |
| 11 | **Motor's own drag: zero.** Missing from `data.py:33` | Same motor type: 0.10 N·m at the motor, worked out from current. That is 1.5 N·m at the joint | Student paper, p. 35, in [reality](reality/SECOND.md) | Others' estimate from current | **Add 0 to 2.5 N·m at the joint.** Spin the bare motor first | Friction pass marks, holding current, bad-day margin. The 15:1 margin goes from +1 % to between 0 and −7 % |
| 12 | **Holding current: 10.8 to 12.9 A.** VIRTUALJOINT:268 | Not a published quantity | [Mechanics](guesses/mechanics.md) | Our simulation and hand sum | **State how the arm arrived.** By hand 11.4 to 15.6 A, highest after a lift | A healthy joint could fail our locked prediction |
| 13 | **Motor: 24 mΩ, 9.9 µH, 0.083 N·m/A.** `data.py:21, 33` | Same values, called approximate, with no temperature. One user read 32 mΩ and 14.3 µH, perhaps with leads included | [ODrive motor page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html); maker's forum 12819, post 8 | Maker's specification; user report | **Widen:** 20 to 28 mΩ, 8 to 13 µH, 0.072 to 0.087. Do not plan on 32: that fell 0 to 3 | Current for every torque, heat, speed limit |
| 14 | **Torque lost at high current: half the magnet strength at 258 A.** `data.py:33` | A smaller motor of another make: −21 % at about 50 A, by our sum | [Heat](heat/m8325s.md) | Our guess; others' data | **Keep, call it a guess.** **Not published for the M8325s** | Bad-day bursts at 40 to 60 A. Nothing at 12 A |
| 15 | **Motor temperature stop: 110 °C.** PACKAGE:153 | The drive assumes a sensor constant of 4050. The motor's maker gives 3435 | moteus source; ODrive motor page | Code reading; maker's specification | **Set the sensor resistor value to about 15,800 Ω.** Decided. As delivered, a true 110 °C reads about 95 | Early power loss. The stop would come near 127 °C |
| 16 | **Battery: 9 cells.** PACKAGE:21 | At most 8 for sharp braking, unless a battery that can charge is always attached | moteus `electrical-setup.md`, line 108 | Vendor advice; our sums | **Plan on 8, up to 10 rad/s. Buy no pack yet.** Decided 2 to 1. Room at 10 rad/s is only 4 % | Clamp, fuse, top speed |
| 17 | **Battery and wire: 30 mΩ to the drive.** `data.py:35`, `joint/outside/supply.py:26` | One good cell: 15 mΩ steady. A jumping robot's sag suggests 90 to 110 mΩ at nine cells | Molicel P45B public sheet 1.2, p. 1; [arXiv 2602.22118](https://arxiv.org/abs/2602.22118) | Maker's specification; our estimate from others' data | **Widen: 20 to 120 mΩ,** until a pack is chosen | At 95 mΩ and nine cells the clamp works in ordinary hard braking |
| 18 | **Clamp energy: 50 to 72 J.** PACKAGE:26 | One candidate resistor: about 360 J in 0.2 s, read from a graph. Starting temperature not given | TE HSC100 sheet 1773035, p. 3 | Our simulation; maker's specification | **Change to about 170 J in 0.2 s.** Keep 1.0 Ω and 1.8 kW | Resistor size. At 12 rad/s with a heavy leg: 245 J |
| 19 | **Stuck-clamp rule: 20 A for 20 ms.** STOPBOARD:288, 289 | Not a published quantity | [Supply review](code-joint/supply-REVIEW.md) | Code reading, hand sum | **Change: count only below about 39 V** | As written it stops a robot whose clamp works normally |
| 20 | **Speed limits: 10 rad/s, and 0.10 rad off the path.** `joint/outside/boards.py:26` | Stairs, scaled to our size: 11.2 and 13.3 rad/s | [Leg loads](legloads/REPORT.md); [arXiv 2509.12858](https://arxiv.org/abs/2509.12858) fig. 9 | Others' data, scaled by us | **Set per joint from recordings.** Walking needs its own path rule. Decided | False stops while walking. With a 0.22 rad drive limit 5 of 12 simulated robots finished, with 0.6 rad 12 of 12 |
| 21 | **Knee load: 35 N·m in a crouch.** ROBOTPACK:44 | Stairs, scaled from people: 58 to 94 N·m | [Leg loads](legloads/SECOND.md) | Others' data, scaled by us | **Change to 40 to 43** with real masses | Motor, gear and brake. On a bad day our joint gives 62 N·m for 3 s |
| 22 | **Shoulder brake: 14 N·m.** PACKAGE:28 | Hot brakes lose 30 % | mayr B.8981.EN, p. 15 | Hand sum | **Change to at least 37 cold:** 19.8 × 1.3 ÷ 0.7. The 28 in one count only breaks even when hot ([conflicts](CONFLICTS.md), 30) | Whether a hot shoulder holds |
| 23 | **Drive n1 holds 13.8 A.** PACKAGE:23 | The drive's maker measured 4.1 K/W with a fan, 11.7 bare | moteus `mpat.html`; [drive heat](followup/drive-heat-again-REVIEW.md) | Vendor measurement; our sum | **Change: 9.6 A turning, about 8 A still.** 5 V fan, 40 °C air | Which arm joints may use the small drive |
| 24 | **Drive x1 must hold 16.1 A.** Same page | Maker measured 2.1 K/W with a 12 V fan, 8.1 bare | Same | Vendor measurement; our sum | **Keep, with the fan.** About 31 A with it. Bare, 16 to 21 A | A stopped fan leaves almost no room |
| 25 | **Regenerated power: 647 W a joint.** PACKAGE:49 | Not published for this drive and motor | [Regen count](followup/regen-limit-COUNT.md) | Our calculation | **Stop calling it a bound.** Variants give 704 to 750 W | Clamp and supply margin |
| 26 | **Supply rises by 2 joints' current: 77 A.** STOPBOARD:228 | Not a published quantity | [Battery current](followup/battery-current-COUNT.md) | Our simulation | **Change to 82 A.** The 85 A board limit is then tight; 95 A is proposed. Open | Fuse, false stops |

## Third: timers and electronics

These matter for correctness. They hardly move the hand.

| # | Ours, and where | Published range and conditions | Source | Evidence | Do | What it moves |
|---:|---|---|---|---|---|---|
| 27 | **Health timer: 0.23 ms (0.17 to 0.29).** STOPBOARD:280 | The timer chip starts on one edge direction only | TI SCES586E, table 7-1 | Maker's specification; maker's code executed | **Change to 0.5 (0.44 to 0.55).** Usable edges are 0.206 ms apart, not 0.103. Not the 24 kΩ of a later vote: its shortest pulse is 0.176 ms ([conflict 2](CONFLICTS.md)) | False stops. Costs under 1 mm |
| 28 | **Permission: 20 ms.** VIRTUALJOINT:22 | Worst Linux delays: 9.4 ms on a reserved core, 13.4 ms with priority alone | [arXiv 2604.19275](https://arxiv.org/abs/2604.19275); [2307.04148](https://arxiv.org/abs/2307.04148) | Others' measurements | **Keep.** Decided. The drive's own 50 ms stays as a backup | A silent computer: 115 to 148 mm |
| 29 | **"Lets go after 18.5 ms".** VIRTUALJOINT:275 | Not a published quantity | [Permission count](followup/permission-time-COUNT.md) | Our simulation | **State a range:** 18.3 to 20.4 | The locked prediction is too narrow |
| 30 | **Brake opening time: 140 ms.** STOPBOARD:300 | Allowed: 140 to 210 ms (2 to 3 × 70 ms). Opening takes twice as long at the largest air gap | mayr B.8981.EN, p. 18 | Maker's specification | **Change to 200.** Decided | Worn brakes that open late |
| 31 | **Reset wait: 45 ms (33.9 to 56).** STOPBOARD:297 | See row 4 | Same | Our calculation | **Set after measuring the brake.** No room for a slow one | A joint let go before the brake grips |
| 32 | **Reset ends torque: 11 to 28 µs.** STOPBOARD:290 | **Nobody was found with a measurement** | [Reset](../topics/RESETSTOP.md) | Our simulation | **Keep the number, test the action** on a real board | Whether supply cuts are needed at all |
| 33 | **Order delay: 0.3 ms.** `joint/host.py:6` | One x1: 0.15 ms typical, 0.37 ms for 99 of 100 | [Encoder age](followup/x1-encoder-age-REVIEW.md) | Vendor data | **Keep for one drive.** Six on one bus: about 0.7 ms average, 1.1 for the last | At most 2 mm |
| 34 | **Capacitor filling: 110 ms.** STOPBOARD:302 | Not a published quantity | [Switch debate](debates/switch-per-FINAL.md) | Hand sum | **End on measured voltage, not time.** Right for two drives; six reach about 64 % | Inrush, start-up faults |
| 35 | **Current noise: none.** `data.py:35`, `sense={}` | The maker's simulator can add 0.36 A to one x1 reading. Off by default | moteus `simulation_fixture.h`, lines 194 to 201 | Vendor claim | **Add 0.36 A, ±3 % gain, and 20 mA per °C of drift.** The last two come from the driver chip's sheet. **This is for the moteus x1 only.** Judge Revision E's monitor with its own circuit's noise, which we [estimate at 0.104 A](debates/drive-bought-or-reve-FINAL.md) | False stops of a check inside the x1. Whether Revision E's monitor is usable hangs on the 0.104 A, not on this row |
| 36 | **Fingertip drive noise: 3 to 10 mA below 300 Hz.** [Sensing](sensing/SECOND.md) | **Nobody was found with a figure for the c1** | Driver sheet gives none | Our estimate | **Measure.** Our limit for steady touch is about 5 to 8 mA; the reviews give slightly different figures | Whether a light touch works. One-gram steps need 2.7 mA |
| 37 | **Dead time: 875 ns.** `openstack/twin`, BOARDS | The maker fitted about 412 ns, then raised it on purpose for heat | moteus `moteus_hw.cc`; [electrical](guesses/electrical.md) | Code reading, hand sum | **Widen: 200 to 450. Keep 875 as a stress case** | How tight the winding check can be |
| 38 | **Capacitor at each heavy drive: 1.2 mF.** `data.py:35` | The x1 carries 169 µF on paper | moteus x1 drawing | Maker's drawing | **Keep, but put it on the parts list** | Supply dips, clamp behaviour |
| 39 | **Drive voltage limit: 47.8 V.** STOPBOARD:274 | The drive starts to burn energy in the motor 3 V below this | moteus source | Code reading | **Keep** | Room above a dead clamp |
| 40 | **Regeneration limit: off.** PACKAGE:139 | Same as delivered | moteus source | Code reading | **Keep off** | A limit removes braking torque when it is needed |
| 41 | **Ground shift that defeats reset: 0.98 V.** STOPBOARD:293 | The real shift is unknown | [Stop boards](stopboards/SECOND.md) | Our calculation | **Measure.** Other checks trip earlier, from 0.09 V | False stops from wiring |
| 42 | **Rotor inertia: 5.3e-4 kg·m²**, 4.4 to 7.6e-4. `data.py:21, 39` | **Not found in print for the M8325s** | Maker's page lists none | Estimate from size | **Keep** | Arm stops by at most 6 mm. Landing shock much more |

## Fourth: people, floor and fault rates

These are mostly our own choices. **No source was found that fits a robot like ours.**

| # | Ours, and where | Published range, conditions, source | Evidence | Do | What it moves |
|---:|---|---|---|---|---|
| 43 | **How often each fault happens:** not modelled | **Nobody was found with rates for robot joints like these** | None | Never read "771 of 992" as a probability | Every count of stopped faults |
| 44 | **False stops: 0.632 per branch in 500 h.** [Stop boards](stopboards/SECOND.md) | Nearest outside guides: about 0.5 to 3.3, in [the blind comparison](blind/false-stops-COMPARE.md) | Estimate | **Keep as break-even. Aim for 1 per robot in 500 h** | How tight the limits may be |
| 45 | **Floor under a foot: 20 kN/m a corner.** `studies/robotstop/hand.py:7` | Not found for our sole | Guess | **Press a real sole.** In simulation 2, 16, 23 and 24 of 24 robots finished at 10, 14, 20 and 30 | Every walking and falling result |
| 46 | **Late orders: 1 in 100, by 2 to 8 ms.** `studies/watchmore/fit.py:56` | Not found for this set-up | Our choice | **Record 8 hours** | Order rules, false stops |
| 47 | **Pushes: up to 20 N·m, 50 N at the hand.** `joint/cases/work.py:16` | Contact limits for a hand: 140 N steady, 280 N brief, in [the injury comparison](blind/human-injury-COMPARE.md). They do not say how people push | Our choice | **Measure on a fixed bar, no robot** | False stops when people touch the arm |
| 48 | **Brake test: 17.3 N·m at the joint.** STOPBOARD:255 | Test at 1 to 1.3 × the load, at least every 8 h. Lowest brake torque above 1.25 × the test | Guidance: [DGUV FBHM-005](https://publikationen.dguv.de/widgets/pdf/download/article/4334), mayr test leaflet p. 1 | **Change to 1.3 ×:** 22.5 N·m, or 1.5 at the brake. Decided | Finds a weak brake before it matters |

## Where our pages disagree with a source

- **Brake timing tolerance.** [The guess ranking](guesses/rank.md) says the maker states no ±20 %. That is true of the 2022 issue it read. The **2023 issue does state ±20 % as typical**, on p. 18. I reopened that page.
- **Warm or cold brake.** The same page calls its times valid for a warm brake in the text, and for a cold brake above the table. Ask the maker.
- **Only our slow end carries the 20 %.** The fast end does not, so a healthy fast brake could fail our bench day.
- **"90 ms with a diode"** appears in some pages. The sheet says *AC-side switching*. A plain diode can be slower: up to 120 to 200 ms by the maker's factor for coil current, in [brake times](brakes/times.md).

## Experiment cards

No card needs a person near a powered joint. Several matching procedures exist, but their [safety reviews](procedures/) say **not to use them as written**.

**Card 1. Old arm against real arm, cold brake against hot**
- *Question:* are the hand sums of 145 and 208 mm right?
- *Why:* rows 1 and 2 touch every distance.
- *Method:* repair row 3 first. Then run the frozen drive at top speed for both arms, at 4 and 2.8 N·m.
- *Expected, in that order:* old arm 98 and 129 mm; real arm 145 and 208 mm.
- *Would change our minds:* more than 15 % away from any of the four.
- *Load:* heavy. *Priority:* 1.

**Card 2. One real brake, alone**
- *Question:* grip time and torque, cold and at 60, 80 and 100 °C?
- *Why:* rows 2, 4, 30 and 31.
- *Method:* brake on a fixture with no hanging load. Record coil current and torque together, 30 closings at each temperature.
- *Expected:* 19 to 32 ms; 4 to 7 N·m cold; at least 2.8 hot.
- *Would change our minds:* any closing over 45 ms, or under 2.8 N·m.
- *Load:* hardware. *Priority:* 2.

**Card 3. One real gear, no motor**
- *Question:* stiffness, play and friction of the 15:1 kit?
- *Why:* rows 5, 6, 8, 9 and 10. Nothing published replaces it.
- *Method:* input locked, spring load on a lever, both directions. Then slow turning under load.
- *Expected at 17.3 N·m:* twist 17.3 ÷ 670 = 26 mrad with the aluminium shaft; friction 2.7 N·m; play 10 to 35 mrad.
- *Would change our minds:* under 480 N·m/rad, over 35 mrad of play, or friction above 5 N·m.
- *Load:* hardware. *Priority:* 3.

**Card 4. Bare motor: resistance, torque constant, drag, heat**
- *Question:* rows 7, 11, 13 and 42?
- *Why:* they decide whether 15:1 survives a bad day.
- *Method:* winding by four-wire measurement. Torque constant from the voltage when turned by hand. Drag from a slow spin. Heat at a fixed current, with the mounting described.
- *Expected:* 24 mΩ to neutral, 0.083 N·m/A, 0.1 N·m of drag, 1.3 K/W.
- *Would change our minds:* above 28 mΩ, below 0.072 N·m/A, or above 4.2 K/W.
- *Load:* hardware. *Priority:* 4.

## What this page does not cover

- **It is a digest.** I reopened `data.py`, `host.py`, `boards.py`, the cited STOPBOARD, PACKAGE and VIRTUALJOINT lines, and mayr pp. 15 and 18. Other sources come from the library's reports and reviews, and I did not reopen them.
- **"Not found" means not found by the library's searches** of makers' pages, papers and forums on 2026-12-23. It does not prove that nobody knows.
- **I did not read every file.** The failure parts, some test reviews and some code studies were not read in full.
- **Combinations are mostly missing.** Only rows 1, 2 and 4 were combined, by hand.
- **Fingers, wrists and prices** are left out, except for the noise row.
- **It is not a safety assessment.** Passing every row would not make a joint safe near people.
