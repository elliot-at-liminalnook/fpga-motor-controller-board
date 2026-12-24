# The bought gear kit at 15:1: strong enough on paper, but nobody rates it for our job

> **Corrected later.** [SECOND.md](SECOND.md) and [REPORT.md](REPORT.md) replace this page where they differ. The kit shaft is about 900 to 1,060 N·m/rad over 76 mm, not up to 1,240; with 65 mm free the joint is about 640 to 700, not up to 760. "Steel" needs a stated yield strength, at least 650 MPa. REV does publish one working torque, for its brake cartridge. One forum user, not a test, stands behind both play figures.

**Is 15:1 at our torque inside the maker's ratings? For a still load, yes, by a wide margin. For turning, holding for hours, braking or landing, there is no rating to be inside.**

The kit is the REV MAXPlanetary base kit (REV-25-2109) with a 3:1 and a 5:1 cartridge. A **cartridge** is one drop-in gear stage.

- **What the maker publishes:** the still load that broke each part, or that it held. It publishes no running torque, life, top speed, play, stiffness or efficiency.
- **Our load against those figures:** holding 17.3 N·m is 7% of the lowest breaking load in the output path. Our hardest calculated brake stop, 105 N·m, is 42%.
- **The weakest part is not in the maker's table.** It is the kit's own half-inch output shaft, made of aluminium. REV's representative said in 2021 that the shaft is the main limit. By hand, a 105 N·m stop takes it to about the edge of permanent twist.
- **Our model has that shaft wrong.** It was counted as steel at about 3,100 N·m/rad. In aluminium it is about 900 to 1,240, softer than the whole gear in our model.
- **A user measured about 2° of play on new units.** That is 35 mrad. Our model's worst case is 30. The same user reported about 15° after roughly an hour near 75 N·m, cause unknown.
- **Build order matters, and we never wrote it down.** The maker puts the 5:1 stage next to the motor. Built that way, the 5:1 stage is not the weak point.

Written 2026-12-23. Nothing here was measured by us. Our joint torques are simulation or hand estimates.

## What this would change

1. **Write the order into the plan: motor, 5:1, 3:1, output.** Do the same for 12:1: motor, 4:1, 3:1, output.
2. **Replace the kit's shaft with a steel one.** Keep the free length short, and carry the arm on its own bearings.
3. **Correct the joint model:** aluminium shaft stiffness, and play up to at least 35 mrad.
4. **Stop calling the kit "inside its ratings".** Say "far below the still-load breaking figures; no running rating exists".
5. **Judge the kit and the Neugart gears by the same rule.** We reject the PLE060 on a permitted torque and accept the REV kit on a breaking torque. Those are different kinds of number.
6. **Check for wear by hours under load, not only when new.**
7. **Check stock before planning around it.** The shop pages marked both the 3:1 and the 5:1 cartridge out of stock on 2026-12-23.

The kit can stay as the cheap first bench gear. This page found no evidence that it suits a leg or a heavy arm that must last. Several competition teams do report years without a failure, but none gave torque or hours.

## Page by page: our numbers against theirs

Order assumed: 5:1 at the motor, 3:1 at the output. The 3:1 stage and the output socket then carry the full joint torque. The 5:1 stage's output carries a third of it.

| Joint torque | Where it comes from | Output socket, breaks at 250 | 3:1 stage, held 290 | 5:1 stage's output, breaks at 240 |
|---|---|---:|---:|---:|
| 17.3 N·m | holding for ever, project load | 7% | 6% | 5.8 N·m, 2% |
| 34.6 N·m | project peak | 14% | 12% | 11.5 N·m, 5% |
| 75 N·m | drive limit: 60 A × 0.083 N·m/A × 15, no losses | 30% | 26% | 25 N·m, 10% |
| 84 N·m | brake stop, our simulation | 34% | 29% | 28 N·m, 12% |
| 105 N·m | strongest brake: 4 N·m × 1.75 × 15 | 42% | 36% | 35 N·m, 15% |
| 111 N·m | landing of an 8 kg body, our simulation | 44% | 38% | 37 N·m, 15% |

**The last three rows are shocks.** The maker says shocks can break the gearbox even when steady torque is acceptable. So these percentages do not show that a brake stop or a landing is safe.

**If the 5:1 stage is put at the output instead,** 111 N·m is 46% of its 240. It is not a disaster, but it goes against the assembly guide for no gain.

### What the maker does not say

| Question | Answer in the maker's pages we opened |
|---|---|
| Running (continuous) torque | not published |
| Peak or emergency torque, and how often | not published |
| Life in hours or turns | not published |
| Top input speed | not published; see finding 6 |
| Play | not published |
| Stiffness | not published |
| Efficiency, back-drive torque | not published |
| Permitted sideways load | a warning, no number |
| Temperature range, grease type | not published |

## Findings

**1. The strength figures come from still-load tests, most of them to breaking.**
- Value: 3:1 held 290 N·m; 4:1 failed at 270; 5:1 at 240; 9:1 at 180; 2:1 at 185; half-inch hex socket at 250. All at the output of that stage.
- Source: [REV load ratings](https://docs.revrobotics.com/ion-build/motion/maxplanetary-system/load-ratings), "Static Load Ratings".
- Type: maker's specification. No sample count, spread or test method is given.
- Confidence: high that this is what the maker says; low as a design limit.
- Affects: `topics/LEGRATIO.md`, `independent/commercial/joint/outside/PARTS.md`.

**2. The maker wants the highest reduction next to the motor.**
- Value: for 15:1 that is 5:1 first, 3:1 last. The maker's chart lists 15:1 only that way.
- Source: [assembly guide, NEO and other 500 motors](https://docs.revrobotics.com/ion-build/build-guides/maxplanetary-gearbox-assembly/neo-and-other-500-motors); both chart images on the load-ratings page.
- Type: maker's specification.
- Confidence: high; the guide and the charts agree.
- Affects: `topics/LEGRATIO.md` line 47, `studies/legratio/parts.py` line 22 (`fail=240`).

**3. 15:1 is a "green" combination for all six motors on the maker's charts. That does not make it a running rating.**
- Value: green for NEO, NEO Vortex, NEO 550, Falcon 500, Kraken X60 and 775pro/Redline. The largest combinations, such as 225:1, are red for the big motors.
- Condition: the motor controller's default current limit. The maker warns that a higher limit may overload the gearbox.
- Our motor is not on the chart, so the chart does not approve our joint.
- Source: the two chart images on the load-ratings page, read by eye.
- Type: maker's specification.
- Confidence: high for the cells.
- Affects: `topics/LEGRATIO.md`.

**4. "Green" leaves little reserve at high ratios, so green is not a safety margin.**
- Value: a NEO at 144:1 is green. By hand: 3.0 N·m ÷ 160 A = 0.0188 N·m/A. Times 80 A is 1.5 N·m. Times 144 is 216 N·m, without losses. The 250 N·m socket is only 1.16 times that.
- Value: the NEO is red at 180:1, where the same sum gives 270 N·m, above the socket's breaking load.
- A rival maker of the same style of gearbox is open about this. It states a safety factor below 1.1 above 125:1 ([WCP load ratings](https://docs.wcproducts.com/welcome/gearboxes/planetaryx/general-info/load-ratings)).
- Source: motor figures from [REV's comparison page](https://docs.revrobotics.com/brushless/neo/compare); the 80 A default from [REV's FAQ](https://docs.revrobotics.com/brushless/faq).
- Type: estimate from makers' figures. We do not know how REV drew the chart.
- Confidence: medium.
- Affects: any page that would lean on the chart.

**5. Our motor side asks more of the input coupler than the motors it was made for.**
- Value: the 8 mm keyed coupler (REV-21-2108) has no torque rating. A NEO at its default 80 A limit gives it about 1.5 N·m.
- Ours, by hand with the project's friction model:

| Case | Torque in the coupler | Against 1.5 N·m |
|---|---:|---:|
| Holding: (17.3 × 1.119 + 0.61) ÷ 15 | 1.3 N·m | 0.9 times |
| Peak: (34.6 × 1.119 + 0.61) ÷ 15 | 2.6 N·m | 1.8 times |
| Drive limit: 60 A × 0.083 | 5.0 N·m | 3.3 times |
| Strongest brake stop: 105 ÷ 15 | 7.0 N·m | 4.7 times |

- Rough check of a 2 mm key, assuming 10 mm of engaged length: 7.0 N·m ÷ 0.004 m = 1,750 N. Over 2 × 10 mm² that is 88 MPa of shear.
- That is not alarming for a steel key. The key material, engaged length and fit are all unknown, so it is only a first look.
- Source: [coupler drawing REV-21-2108-DR](https://revrobotics.com/content/docs/REV-21-2108-DR.pdf); our motor constant from `joint/outside/data.py`.
- Type: estimate.
- Confidence: medium that the coupler is unrated and loaded beyond its usual motors; low on the stress.
- Affects: `joint/outside/PARTS.md` line 18 (the shaft we must make).

**6. Input speed does not look like the problem.**
- Value: our joint at 12 rad/s turns the motor at 12 × 15 = 180 rad/s, or 1,720 rpm. The motor's no-load speed on a full battery is about 100 × 37.8 = 3,780 rpm.
- The maker's chart allows motors that spin faster: NEO 5,820 rpm and NEO Vortex 6,784 rpm.
- REV's representative wrote that cartridges ran to about 30,000 rpm before trouble, when hot pins seized to the gears. He gave no load or duration.
- Source: [REV comparison page](https://docs.revrobotics.com/brushless/neo/compare); [REV product thread, page 13, post 265](https://www.chiefdelphi.com/t/rev-robotics-2023-24-product-releases-updates/442216?page=13).
- Type: maker's specification for the motors; vendor claim for 30,000 rpm; our arithmetic.
- Confidence: medium-high, though no input speed limit is published.
- Affects: `joint/outside/PARTS.md` line 11, which lists top input speed as unknown.

**7. The kit's own aluminium output shaft is its weakest part.**
- Value: REV-21-2813 is aluminium 7075, 12.7 mm across flats and 13.75 mm across the rounded corners.
- REV's representative wrote in the launch thread: "the limiting factor of this gearbox is mainly the hex shaft" ([page 3, post 47](https://www.chiefdelphi.com/t/look-new-rev-product-max-planetary-gearbox/397835?page=3)). He pointed to steel shafts from other suppliers.
- Hand check, treating the hexagon as a 12.7 mm round bar. Stress = 16 × torque ÷ (π × diameter³):

| Joint torque | Shear stress |
|---:|---:|
| 17.3 N·m | 43 MPa |
| 34.6 N·m | 86 MPa |
| 84 N·m | 209 MPa |
| 105 N·m | 261 MPa |

- Permanent twist would begin near 248 to 277 MPa. That is 0.577 × the 430 to 480 MPa yield strength that an [encyclopedia](https://en.wikipedia.org/wiki/7075_aluminium_alloy) gives for temper T6. The temper is our assumption; the shop does not state it.
- A shaft twisted right through would break near 177 N·m as a 12.7 mm bar, or 225 as a 13.75 mm bar, at 331 MPa. Both are below the socket's 250.
- So this shaft could hardly have carried the maker's 250 N·m socket test. The maker does not say which shaft was used.
- Source: [REV shaft page](https://revrobotics.com/.5in-Rounded-Hex-Shafts); [stock drawing REV-21-1135-DR](https://www.revrobotics.com/content/docs/REV-21-1135-DR.pdf). The 331 MPa comes from a search extract only: unverified.
- Type: maker's specification for material and size; vendor claim for the limit; our estimate for the stresses.
- Confidence: high that the shaft is the weak part; medium on the exact torque.
- Affects: `topics/LEGRATIO.md` line 199, `joint/outside/PARTS.md` line 11, `topics/BENCHDAY.md` (coupling check).

**8. The same shaft is softer than the whole gear in our model, and the model says it is steel.**
- Value: 902 to 1,239 N·m/rad for the full 76 mm, and 1,055 to 1,450 for the 65 mm outside the socket. Our model uses 1,614 for the entire gear.
- `joint/outside/data.py` line 14 says the kit's "76 mm steel hex shaft alone gives about 3,100". The maker says aluminium.
- Hand sum: stiffness = shear modulus × section ÷ length, with 26.9 GPa. The section lies between a 12.7 mm round bar (2,554 mm⁴) and a 13.75 mm one (3,509 mm⁴).
- In series with a 1,614 gear, a 65 mm free length leaves about 640 to 760 N·m/rad.
- The bench page accepts 650 to 2,900 (`topics/BENCHDAY.md` 82, read again after the audit). In the robot study, the six simulated robots that finished a deep crouch had both knees above 1,270; the six that failed had one below 1,140.
- To keep 1,270 overall, the free aluminium length must stay under about 12 to 16 mm: 1 ÷ (1/1,270 − 1/1,614) = 5,960 N·m/rad needed from the shaft.
- The 1,614 is itself borrowed from a cable-driven leg, so the real gear may be softer too.
- Type: maker's specification for the material; our estimate for the stiffness.
- Confidence: high that the shaft is soft, none on the gear. The upper bar is too stiff; see the correction at the top.
- Affects: `joint/outside/data.py` lines 14 and 22, `topics/BENCHDAY.md` line 82, `topics/ROBOTPACK.md` line 127.

**9. A user measured about 2° of play on new units, and reported about 15° after an hour near 75 N·m.**
- Value, new: about 2.0° (35 mrad) with two 5:1 stages. The user puts half in the gears and splines, mostly the last stage, and half in the fit of the output hexagon.
- Value, used: about 15° (262 mrad) after about an hour near 75 N·m. Ratio, motor and shaft are not stated.
- Our model draws 2 to 30 mrad, with 10 as its middle value. So a new unit may already be outside it.
- Our drive's 60 A limit allows the same 75 N·m at the joint.
- **Nobody knows what moved in the 15° case.** REV's representative asked whether it was the gears or the output cup, called it excessive, and offered to take the unit apart. The user suspected something about a wide part mounted directly on the output. We found no result.
- Our stack is 5:1 then 3:1, so its play may differ.
- Source: [Thrifty Bot thread, page 8](https://www.chiefdelphi.com/t/the-thrifty-bot-2025-2026-product-releases-updates/505971?page=8), posts 151 to 155. The thread belongs to a competing seller. The 1° and 1.2° figures there are for that seller's cycloidal gear, not this one.
- Type: user report.
- Confidence: medium for new units, low for the 15° case. Both come from one person.
- Affects: `joint/outside/data.py` lines 14 and 22; `topics/LEGRATIO.md` lines 55 and 210. [play.md](play.md) covers play in depth.

**10. Reported breakages cluster at the output, not in the gear teeth.**
- Two teams saw the output casting or its ears break at the mounting bolts. One shattered the hexagon socket ([2025 thread](https://www.chiefdelphi.com/t/maxplanetary-hex-output-stage-failure-question/494107), [2026 thread](https://www.chiefdelphi.com/t/maxplanetary-durability/522225)).
- Users in the 2026 thread support the output shaft separately, or add plates between the side screws.
- Users report half-inch hexagon shafts twisted at hard stops, in aluminium and in steel ([thread](https://www.chiefdelphi.com/t/to-those-who-have-twisted-their-hex-shafts-before-what-caused-it/518014)). Most do not name the gearbox.
- An overloaded 125:1 arm showed 15° to 20° of play that came and went, cause not found ([thread](https://www.chiefdelphi.com/t/excessive-backlash-maxplanetary-intermittent/496363)).
- **Evidence the other way:** several users in a [comparison thread](https://www.chiefdelphi.com/t/maxplanatary-vs-versaplanatary/475673) report years without a failure. One says a large, heavy arm was too much for it.
- Type: user reports, none with a measured torque.
- Confidence: medium on the pattern, low on each case.
- Affects: the joint frame, which is not drawn yet. [failure.md](failure.md) covers failure in depth.

**11. An industrial gear of similar width is rated far lower than REV's breaking loads.**
- Value: Neugart PLE at 15:1, two stages:

| Rating at 15:1 | PLE060 | PLE080 | We need |
|---|---:|---:|---:|
| Continuous torque | 35 N·m | 93 N·m | 17.3 |
| Cyclic torque | 44 N·m | 110 N·m | 34.6 |
| Maximum torque | 70 N·m | 176 N·m | 75 (drive limit) |
| Emergency stop, 1,000 times | 88 N·m | 220 N·m | 84 to 105 |
| Continuous input speed | 4,500 rpm | 4,000 rpm | 1,720 |
| Mass | 1.0 to 1.1 kg | 2.6 to 2.7 kg | – |

- The REV housing is 61.9 × 50.8 mm. **If** its gears were rated as cautiously as the PLE060's, holding and peak would pass, and the brake stop and landing would not.
- That is a comparison of size only. Tooth size, steel, heat treatment and bearings differ.
- Source: Neugart PLE catalogue, pp. 20–23 (`docs/datasheets/revc/ple.pdf`).
- Type: maker's specification for the Neugart; estimate for the comparison.
- Confidence: high for the table, low-medium for the comparison.
- Affects: `topics/LEGRATIO.md` lines 199–210.

**12. Mass, size, price and stock.**
- Mass: 261 g kit + 155 g (3:1) + 138 g (5:1) + 27 g shaft = 581 g. This matches the project's figure.
- Size: 61.9 × 50.8 mm, and 63.5 mm long with two stages, without motor or shaft.
- Price: $36 + $32 + $32 = $100 before shipping and tax.
- Stock on 2026-12-23: base kit available; **3:1 and 5:1 cartridges marked out of stock**; 4:1 available.
- Gears: 0.65 module, 20° pressure angle, 72-tooth ring. Cartridges are listed as 4140 steel and aluminium.
- Source: [kit](https://www.revrobotics.com/rev-25-2109/), [3:1](https://www.revrobotics.com/rev-21-2101/), [5:1](https://www.revrobotics.com/rev-21-2103/), [system drawing](https://revrobotics.com/content/docs/REV-21-2100-DR.pdf).
- Type: maker's specification. Confidence: high; stock changes daily.
- Affects: `topics/LEGRATIO.md` "What to do first", step 2.

**13. The nearest rival publishes better breaking figures, but no running rating either.**
- Value: WCP PlanetaryX 3:1, 4:1 and hex output held 320 N·m; 5:1 failed at 310.
- Its base product was listed at $34.99 and in stock in a search extract. We found no mass, play or 15:1 kit price.
- Source: [WCP load ratings](https://docs.wcproducts.com/welcome/gearboxes/planetaryx/general-info/load-ratings).
- Type: maker's specification; price from a search extract.
- Confidence: high for torque, low for price.
- Affects: `topics/LEGRATIO.md` line 200.

## Contradictions with our pages

| File, line | It says | The source says |
|---|---|---|
| `joint/outside/data.py` 14 | The kit's 76 mm shaft is steel, about 3,100 N·m/rad | Aluminium 7075 on the maker's shaft page. By hand about 900 to 1,240 |
| `joint/outside/data.py` 14, 22 | Play 10 mrad, drawn from 2 to 30 | A user measured about 35 mrad on new units with two 5:1 stages |
| `topics/LEGRATIO.md` 47 | 15:1's "5:1 stage is also weaker", 240 against 270 N·m | In the maker's order the 5:1 stage's output carries a third of the joint torque. At both 12:1 and 15:1 the lowest listed limit is the 250 N·m socket. **This argument against 15:1 falls away** |
| `topics/LEGRATIO.md` 34 | "3:1 and 5:1 stages", no order | Highest reduction next to the motor |
| `studies/legratio/parts.py` 22 | 15:1 unit fails at 240 | 250 at the socket in the maker's order; perhaps 177 to 225 at the kit's shaft, by our estimate |
| `topics/LEGRATIO.md` 199, 202 | REV kit usable, PLE060 "too weak" for the landing | One is judged by a breaking load, the other by a permitted load |
| `topics/LEGRATIO.md` 55 | Neither ratio has published play | Still true of the maker; one user has now published a figure |
| `topics/STEPPING.md` 237 | "Far below breaking" | True for the listed parts. The kit's shaft is not listed and is much closer |
| `topics/LEGRATIO.md` 201 | PLE080 quoted at 12:1: 102 / 192 / 240 N·m | Correct, but 15:1 is lower: 93 / 176 / 220 |

## What remains unknown

- Any running torque, life, stiffness or efficiency for this gear. We searched the maker's product, feature, load, assembly and tips pages, its drawings, and forum and web searches for backlash, efficiency, wear and robot-joint use.
- How the maker tested: sample count, shaft used, how fast the load rose, and which part broke.
- Whether the gear tolerates being driven backwards by a brake shock. The maker's charts consider only a motor driving forwards.
- Permitted sideways load on the output, as a number.
- What moved in the 15° report, and at which ratio.
- The temper of the shaft's aluminium, and so its exact strength.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

**A. Where is the play, and can the hexagon fit be fixed?**
- Why: one user puts half of 2° in the hexagon fit. That half may be removable.
- Method: lock the input. Rock the output by hand torque and read the angle at the socket and on the shaft. Repeat with the shaft shimmed or bonded.
- Expected: about 17 mrad in the gears and 17 in the hexagon. A good shim removes most of the second.
- Would change our minds: more than 25 mrad in the gears alone.
- Load: hardware. Priority: high.

**B. Play against hours under load.**
- Why: the only loaded-hours report we have is alarming.
- Method: enclosed bench, no person in reach. Swing the joint at 35 N·m, then at 75, with a steel shaft. Measure play after 0, 0.25, 0.5, 1, 2, 5 and 10 hours.
- Expected: about 35 mrad when new. Growth is unknown.
- Would change our minds: growth of more than 15 mrad within 10 hours at 35 N·m rules the kit out for a leg. Growth under 5 mrad after 10 hours at 75 N·m would discredit the 15° report for our use.
- Load: hardware. Priority: high.

**C. Twist stiffness, aluminium against steel shaft.**
- Why: findings 7 and 8.
- Method: lock the input, load the output in steps to 35 N·m both ways, and read the angle at the socket and at the shaft end.
- Expected: the aluminium shaft adds 35 ÷ 1,055 = 0.033 rad at 65 mm free length by the soft estimate, or 0.024 by the stiff one.
- Would change our minds: under 0.015 rad across the aluminium shaft.
- Load: hardware. Priority: high.

**D. Rerun the joint model with a softer, looser output.**
- Why: watcher limits and crouch results assume 1,614 N·m/rad and at most 30 mrad of play.
- Method: set gear stiffness to 640, 760 and 1,020, and play to 35 mrad. Repeat healthy work and the brake stops.
- Expected: twist at 35 N·m rises from 0.022 to about 0.055 rad at 640. Play adds to that. The limit on motor-to-joint angle is 0.065 rad.
- Would change our minds: no new false stops.
- Load: heavy. Priority: high, because it needs no parts.

**E. Brake stops on the bench gear.**
- Why: shock is the maker's own named risk, and we have no number for it.
- Method: enclosed rig, inertia load, end stop fitted. Do 100 brake stops at 40 N·m, then 60, then 84. Inspect the shaft, key and output casting after each set.
- Expected: no damage at 40. At 84 an aluminium shaft reaches about 209 MPa.
- Would change our minds: any permanent twist, or a crack at the mounting bolts.
- Load: hardware. Priority: medium, after A to C.

## Sources

**Opened and read.** Web pages were read through a tool that returns extracts, not the full page.
- [REV load ratings](https://docs.revrobotics.com/ion-build/motion/maxplanetary-system/load-ratings): table and warnings, checked against the project's saved copy. Both chart images were viewed.
- [REV base kit page](https://www.revrobotics.com/rev-25-2109/): mass, price, ratios, gear data.
- [REV 3:1](https://www.revrobotics.com/rev-21-2101/), [5:1](https://www.revrobotics.com/rev-21-2103/) and [9:1](https://www.revrobotics.com/rev-21-2129/) pages: materials, stock, placement advice.
- [REV rounded hexagon shafts](https://revrobotics.com/.5in-Rounded-Hex-Shafts): the kit shaft's material and size.
- [REV features](https://docs.revrobotics.com/ion-build/motion/maxplanetary-system/system-features) and [tips](https://docs.revrobotics.com/ion-build/motion/maxplanetary-system/assembly-tips-and-tricks): no speed, play or efficiency given.
- [REV assembly guide](https://docs.revrobotics.com/ion-build/build-guides/maxplanetary-gearbox-assembly/neo-and-other-500-motors): stage order, key, screws.
- [REV motor comparison](https://docs.revrobotics.com/brushless/neo/compare): stall torque, current, speed. [REV FAQ](https://docs.revrobotics.com/brushless/faq): 80 A default limit.
- REV drawings 21-2100, 21-2101, 21-2104, 21-2106, 21-2108 and 21-1135: text of the PDFs.
- [WCP load ratings](https://docs.wcproducts.com/welcome/gearboxes/planetaryx/general-info/load-ratings): table and safety-factor note.
- Neugart PLE catalogue, pp. 20–23, in the project's text copy.
- Chief Delphi forum threads linked in findings 6, 7, 9 and 10: posts on failures, play, speed and the shaft. Of the longer threads, only the linked pages were read.

**Seen only as search extracts**
- Shear strength and shear modulus of 7075-T6 aluminium, and the WCP shop price.

**Could not be opened**
- The REV-21-2813 product page and drawing: not found (404). The failed drawing download left an HTML error page named `REV-21-2813-DR.pdf` in the untracked datasheet library. It is not a drawing and can be deleted.
- MakeItFrom refused access, and ASM/MatWeb did not answer. The Phoenix 6 manual, for the Kraken's current limit, was not read, so we give no Kraken sum.
