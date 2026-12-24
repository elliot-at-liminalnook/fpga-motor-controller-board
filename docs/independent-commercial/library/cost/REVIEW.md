# Review of the cost pages: the prices hold, but four conclusions need changing

> **Superseded in part.** Read [REPORT.md](REPORT.md) first. The brake sizes below were replaced by the later vote ([count](SECOND.md)): size 80 at the shoulder, size 60 at the elbow. mayr takes off 10% above 60 °C, 20% above 80 °C and 30% above 100 °C.

**Most numbers are on the pages cited, and nearly all the arithmetic is right.** The problems are in what was concluded from them. Four points would change what is bought or built:

1. **The bare moteus c1 does not fit the wrist at 9:1.** The sum needs 7.8 A. The maker rates the bare board at 5 A. Our own heat table gives 3.4 A at 25.2 V in 40 °C air. `cheaper.md` finding 10 says the drive's heat "was not checked", but still counts $116 saved by leaving out the fans.
2. **"No brake price" holds for mayr, not for brakes.** StepperOnline lists a 4 N·m power-off brake at $38.91, and our own price list already uses it. ATO lists 1.3 to 30 N·m at $130 to $150. `prices.md` found neither.
3. **24 brakes of size 80 is the wrong quote to ask for.** The arm joints need about 0.5 N·m at the motor, which is mayr size 50. Only the heavy joints need size 80.
4. **The robot called "very close to our joint" is not shown to be close.** The Robot of Theseus uses older r4 drives, weighs 10 kg, has no brake that we found, and publishes no joint rating. Its $333 a joint is no yardstick for ours.

**The main advice, to buy open moteus drives, is not harmed by anything found here.**

Written 2026-12-23, 17:39 to 17:47 Eastern. Reading only. Web pages were read through a page-reading tool, which can miss things. Project figures are estimates or simulation; nothing was built.

## Claims checked

**Upheld** means the source says it, with those units and conditions. **Corrected** means part of it must change.

### prices.md

| Finding | Claim | Verdict | Evidence |
|---|---|---|---|
| Sums | One joint $480; 24 joints $11,186 to $12,683 | **Upheld** as arithmetic | We added every row again. But see "Wrong robot" below |
| 3 | The STM32G474 and DRV8353S are at zero stock | **Upheld** | DigiKey UK, opened again: 0 and 0; 52 and 26 weeks; £7.71 and £4.06; 2,000 gate drivers due 28 October 2027 |
| 4 | M8325s is €149 in Europe | **Upheld**, one condition missing | The [page](https://eu.odriverobotics.com/shop/motor-with-encoder-magnet-m8325s-100kv) does not say whether tax is included. `prices.md` says prices are before tax unless marked |
| 5 | No public price for the mayr brake | **Upheld** | One more search found only a used unit of another mayr series |
| 5 | Other makers hide prices too | **Refuted** | StepperOnline [SWB-05](https://www.omc-stepperonline.com/dc-electromagnetic-brake-24v-4-0nm-566oz-in-for-nema-34-stepper-motor-swb-05): 4 N·m, 24 V, power-off, $38.91, $35.83 from 10 (search index only; the shop did not answer). ATO, pages opened: [1.3 N·m $129.99](https://ato.com/1-nm-electromagnetic-power-off-brake); [8 N·m $148.76](https://www.ato.com/8-nm-electromagnetic-power-off-brake), which also lists 3, 6, 12 and 30 N·m at $133 to $150 |
| 6 | The Teknic brake is $327, 1.68 N·m, 10 ms, 1.13 kg | **Upheld** | [Page](https://teknic.com/products/spring-applied-power-off-brakes/NEMA-34-brake/) opened again |
| 6 | It gives 1.46 times the load, so it is a yardstick | **Corrected** | 1.68 × 15 = 25.2 N·m. Our package asks for 37.8 N·m at a heavy joint (`topics/PACKAGE.md`, Brake row). It gives 67% of that |
| 6 | 24 × $327 against 24 × $60: a $6,408 gap | **Corrected** | It prices one large brake for every joint. See "Brakes by joint" below |
| 6, card A | Our price list "guesses" $33 to $160 | **Corrected** | `architecture/prices.csv`, row `brake_motor`: the low end is a listed price plus a fitting allowance, not a guess |
| 7 | 5:1 stage out in the US, in stock in Europe | **Upheld** | Both pages opened again. The US page's hidden data says out of stock, yet it shows a cart button. Europe: €32.03 before tax, in stock |
| 8 | The be8108 is hard to buy | **Upheld** | Our search also found no live source. One stored copy shows the 135 KV version at $145.18, discontinued, so "near $180" is not the only old price |
| 9 | GV241CAB can be bought, with one warning | **Upheld, warning too mild** | [OnlineComponents](https://www.onlinecomponents.com/en/sensata-gigavac/gv241cab-57064364.html) shows an end-of-life notice asking for final orders, with the date blank. DigiKey UK says "Active", 50 in stock, £140.46 |
| 10 | JJN-60 is $65.32 | **Upheld** | Elliott: each, 30 in stock, rated 160 V DC |
| 11 | P42A cell is $9.45 from 30 | **Upheld** | Page opened again |
| 12 | ATO-DYJN-103 is $134.92; amplifier adds $109.85 | **Upheld** | Page opened again. The model number is in its specification table |

### compare.md

| Finding | Claim | Verdict | Evidence |
|---|---|---|---|
| 1 | 2 or 3 person-days for each first-version actuator | **Upheld** | Both [the post](https://blog-575.pages.dev/2019/11/15/moteus-servo-mk2/) and [the comment](https://hackaday.io/project/167845/discussion-139393) say so. The comment calls that version very labour intensive because of machining |
| 1 | So our 7 hours may be 13 hours short per joint | **Corrected** | The comparison is loose. Our 7 h is for fitting bought parts. The schedule already charges 120 h (60 to 300) for the first two geared joints, or 60 h each (`params.csv`, row `h_arm`). The page does not mention it |
| 1 | (missed) | **New contradiction** | Our cost study allows **26 minutes** a joint (`architecture/prices.csv`, row `minutes`: 625 min for 24). The schedule allows 7 h. That is a factor of 16 between two of our own files |
| 2 | Development at most 3 times parts | **Upheld** | [Asimov](https://asimov.inc/blog/humanoid-legs-100-days): under $30,000 in total, legs just over $10,000. One company, no wages mentioned |
| 3 | 20 hours against 50 to 100 hours | **Upheld** | Order page and news report opened again |
| 5 | "The same drives" as ours | **Refuted** | The [paper](https://arxiv.org/html/2505.12649v1) names moteus r4.5 and r4.8. We plan x1 and n1. One x1 is $175; the current r4.11 is $94 in our list |
| 5 | The paper gives no torque rating | **Upheld**, but it does print torques | Table 2 gives a peak of 21.6 to 27.7 N·m, "the sum of all motors", while trotting. The same table prints about 9.6 kW peak for a 10 kg robot, which looks wrong. Do not build on this table |
| 5 | (missed) | **Useful** | The [project page](https://www.embirlab.com/trot) links a parts spreadsheet. Experiment card C can start there |
| 6 | Rest of robot $800 to $3,061, or 15 to 31% | **Upheld** | All three tables opened again and added |
| 6 | So allow $3,000 to $8,500 | **Corrected** | It scales a share to our dearer joints. The sources' own dollars are $800 to $3,061. AGILOped's $930 also leaves out an optional computer of $200 to $2,000. Use $1,000 to $8,500 and call it a guess |
| 7 | About six versions of the lower leg | **Upheld** | [Update](https://hackaday.io/project/167845/log/185938-november-2020-update) opened again |
| 9 | iCub: about 5 faults a year | **Could not check** | The site timed out twice |
| 11 | ToddlerBot repair: 21 minutes printing, 14 minutes assembly | **Upheld** | [Paper](https://arxiv.org/html/2502.00893v4) opened again. Its cost, build times and seven falls also match |
| 13 | K-Bot prototypes over $100,000 each | **Upheld** as reported | The article says it. We did not trace where it got the figure |
| Table | TOPS $3,300 in 4 months, one builder; Doggo under $3,000 | **Upheld** | Project page and paper. Doggo's figure includes outsourced machining |

### cheaper.md

| Finding | Claim | Verdict | Evidence |
|---|---|---|---|
| Sums | Shoulder 19.8, elbow 8.0, wrist 1.4 N·m | **Upheld** as arithmetic, low as an estimate | Lengths and masses match `make.py` and `pack.py`. Real parts are heavier. See "Heavier parts" below |
| Headline | Shoulder roll needs the heavy unit too | **Upheld**, and only partly new | `RECOMMENDATION.md` already gives the heavy parts to "the two joints that lift the arm", and `PACKAGE.md` has an "Arm shoulder" row. Neither says roll. The page should say it makes them precise |
| Text | A be8108 gives about 17 N·m "at its peak" | **Corrected** | That is our own 20 A setting: 20 × 0.0615 × 14 = 17.2 (`studies/package/spec.py`, `i_max=20`). It is not the motor's peak. The conclusion stands, because the lasting limit is 10.5 N·m |
| 2, 3 | EduLite 05 watchdog off as shipped; 1.8 N·m on a 70 mm plate | **Upheld** | [Manual page](https://wiki.aifitlab.com/robstride-docs/edulite-05-instruction-manual) opened again. The test air was 25 °C, not our 40 °C |
| 5 | Damiao default time not published | **Upheld** for Seeed's page | It gives the 50 µs unit and no default |
| 7 | A held load falls when power goes | **Upheld** | Reseller's safety page |
| 8 | GEAR neck drives have no watchdog and hold the last command | **Upheld** | NVIDIA page opened again |
| 9 | GIM6010-8 brake output closes on lost power; N32G455 processor | **Upheld** | Manual text, section 2.4.7 and parts list. The word "watchdog" does not appear in it |
| 9 | A builder could not run it on a moteus c1 | **Upheld** | He gave up after a short try. One attempt is weak evidence |
| 10 | A c1 and mj5208 at 9:1 make a plausible wrist | **Refuted for a bare c1** | See "The c1 at the wrist" |
| 11 | The planned elbow fits | **Corrected** | It fits with almost no heat margin once real masses are used |
| Money | $500 to $820 saved on four wrists | **Corrected** | Take off the $116 for fans: **$384 to $704**, before a 24 V converter ($20 to $80 in our list) |
| Money | Shoulder roll costs $16 to $176 more | **Upheld** | 2 × 356 − 2 × (268 to 348) |

## The sums behind the corrections

### The c1 at the wrist

- **Needed at 9:1:** 7.8 A of peak phase current, for ever (their sum, checked).
- **Maker:** 5 A uncooled, 14 A cooled, 20 A peak ([comparison table](https://github.com/mjbots/moteus)). The table does not say what cooling 14 A needs.
- **Our simulation, 40 °C air, standing still:** 3.37 A bare and 3.40 A with the heat spreader, at 25.2 V. The condition includes a short burst of 2.5 times that current. Source: `studies/package/heat.json`.
- **Ratio that would fit our figure:** (1.38 × 1.0965 + 0.41) ÷ (0.0273 × 3.4) = **about 21:1**. At the maker's 5 A it is 14:1.
- **Speed is not the obstacle.** 5 rad/s at 21:1 is about 1,000 rpm at the motor. At 304 rpm per volt, 24 V allows about 7,300 rpm unloaded.
- **So the idea survives in another form:** a c1 with roughly 21:1, or a c1 with proven cooling. No gear for it has been named, weighed or priced.

### Heavier parts

`cheaper.md` uses 0.83 kg for each arm unit and says that the gear and brake masses are guesses. Better figures exist:

| Part | Guess | Better figure | Source |
|---|---:|---:|---|
| Gear | 0.45 kg | 0.58 kg | The two-stage kit that `prices.md` prices for every joint: 261 + 155 + 138 + 27 g (search copy of the maker's pages; the same total is in `library/gears/failure.md`) |
| Brake, 0.5 N·m | 0.10 kg | 0.17 kg | mayr B.8981.EN, section 5.2.1, size 50 |

- One arm unit is then 0.23 + 0.58 + 0.05 + 0.17 = **1.03 kg**, or 0.20 kg more.
- **Shoulder:** 0.20 × (0.25 + 0.47 + 0.49) × 9.81 = 2.4 N·m more, so 19.8 becomes **22.1 N·m**.
- **Elbow:** 0.20 × (0.20 + 0.22) × 9.81 = 0.8 N·m more, so 8.0 becomes **8.9 N·m**.
- **Elbow current at 14:1:** (8.86 × 1.0965 + 0.41) ÷ (14 × 0.0615) = 11.8 A. The drive's limit is 13.8 A.
- **Elbow winding:** 1.5 × 11.8² × 0.091 = 18.9 W. With 2.74 K/W and hotter copper, that is about **109 °C** in 40 °C air. The limit is 110 °C.
- At the kit's real 15:1 it is 11.0 A and about 98 °C.
- **So "the elbow fits" has no margin at 14:1 and a small one at 15:1.** This makes the case for light wrists stronger.

### Brakes by joint

Our package assumes 37.8 N·m of brake torque at a heavy joint, about 14 at the shoulder and 7.0 at an arm joint. Divide by the gear ratio:

| Joint | At the motor | mayr size that states it | Public price of a similar brake |
|---|---:|---|---:|
| Heavy, 15:1 | 2.5 N·m | 70 (2.7) or 80 (4) | SWB-05, 4 N·m: $38.91 |
| Shoulder, 14:1 | 1.0 N·m | 60 (1.4) | ATO 1.3 N·m: $129.99 |
| Arm, 14:1 | 0.5 N·m | 50 (0.5), no margin | [Teknic NEMA 23](https://teknic.com/products/spring-applied-power-off-brakes/NEMA-23-brake/), 0.5 N·m, 10 ms: $245 |

- mayr takes 10% off when warm, so size 50 falls just short at an arm joint. Size 60 weighs 0.26 kg.
- **A low price does not make these brakes suitable.** ATO prints closing "50 m/s" and "80 m/s", probably milliseconds. That would be slower than the 24 to 32 ms we plan on.
- We could not read the SWB-05's closing time, or whether it may stop a turning shaft.
- **What to ask mayr:** size 80 for the heavy joints, and sizes 50 and 60 for the arms. `prices.md` card A asks for 24 of size 80.

### Wrong robot

**The three pages price three different robots.**

- **`compare.md`:** the $19,000, or $792 a joint, is an older robot with **eight finger joints**, eight arm and eight heavy. Its arms use r4.11 drives (`ARCHITECTURE.md`, "How to read the numbers"). That total also includes assembly time, 10% spares and 10% shipping. The page defines parts cost as having no labour. So its row is not like the rows beside it.
- **`prices.md`:** eight heavy and sixteen arm joints, with no heavy shoulders.
- **`cheaper.md`:** twelve heavy joints, with shoulder pitch and roll on both sides.
- **Moving `prices.md` to twelve heavy joints changes little.** Drives and fans: 12 × 165 + 12 × 139 + 12 × 32 + 12 × 29 = $4,380, or $36 more. Heavy motors: 4 × 149 = $596 more. Arm motors: 4 × ($100 to $180) = $400 to $720 less. **Net: from $88 less to $232 more**, before larger brakes.

## Do the files contradict each other?

| Files | Point | Result |
|---|---|---|
| `prices.md` and `cheaper.md` | Number of heavy joints: 8 or 12 | Real. The cost effect is small, as above |
| `prices.md` and `compare.md` | About $11,200 to $12,700, or $19,000 | Not a contradiction, but nothing joins them. The first leaves out brakes, force sensors, wiring, stop boards, spares and shipping. The second has a different joint mix |
| `prices.md` finding 5 and `architecture/prices.csv` | Is there a public brake price? | Real. The project file is right |
| `compare.md` and `architecture/prices.csv` | 7 hours or 26 minutes a joint | Real, and not noticed. The cost study's labour line is probably far too low: 24 × 7 h × $45 = $7,560, against 10.4 h × $45 = $469 |
| `compare.md` and `library/open/robots.md` | Berkeley Humanoid has 12 motors | Real. The paper's table adds to 12, so $830 each is right |

## Contrary evidence the pages missed

- **For lower cost:** the public brake prices above.
- **For higher cost:** the labour gap above. It applies equally to bought and custom drives, so it does not change their order.
- **Against copying cheap robots:** in the four papers opened again (Theseus, AGILOped and both Berkeley robots), the page reader found no joint brake. AGILOped was pushed over on purpose. A robot that is allowed to fall can skip parts that we need.
- **On total spending:** one more search for builders who published total spending with spares found none. This agrees with `compare.md`.

## What we did not check

- The mjbots and ODrive US shop pages. They had refused the researcher, and we did not retry them. All moteus prices remain index only.
- The iCub log, the SWB-05 page and StepperOnline's brake guide. All timed out.
- Contactor and fuse suitability. We checked price and stock only.
- `compare.md` findings 4, 8, 10 and 12, and the parts of finding 7 about the body, housings and Upkie.
- `cheaper.md` findings 1 (joint numbers), 4, 6 and 12 to 17, and the leg figures in its first table.
- `prices.md` finding 13, the TPS48111 row, and the JJN-30, JJN-100 and JJN-200 prices.

## What should change, in order

1. `cheaper.md` finding 10 and its money section: say that a bare c1 fails at 9:1, and give the 21:1 figure.
2. `prices.md` finding 5 and card A: add the public prices, and ask mayr for the right sizes.
3. `compare.md` point 3 and finding 5: replace "the same drives" with "older drives of the same family".
4. `cheaper.md` sums: use 0.58 kg and 0.17 kg, or show both results.
5. One owner decision for all pages: how many joints are heavy, 8, 10 or 12.
6. The labour line in `architecture/prices.csv`: explain 26 minutes, or replace it.
