# Review: the sources are real, but five claims must change before anyone builds from these pages

*Reading only, 2026-12-23. Nothing was run, built or measured. Our own numbers are simulation or hand sums. This is not a safety assessment.*

Pages reviewed: [which](which.md), [accidents](accidents.md), [numbers](numbers.md). The reviewer did not write them.

## Verdict

**Most quoted figures are on the cited page, with the right units.** I opened about 20 documents as text, most of them by targeted search, and found no invented source. The main errors are in what the pages conclude from the figures.

**Five things to fix, most important first:**

1. **Thread locker (accidents F15).** The page says the brake's manual is silent. The 2023 issue, already in the project, says **not** to use a liquid thread locker on the rotor disk, because it can reach the friction lining. It recommends screws with a coating instead.
2. **Body force limits (numbers 6).** The page says volunteer tests came out close to the public limits. For 10 of the 12 body regions they came out lower, by up to 3 times.
3. **The weak brake supply (accidents, gap 1).** The missing alarm is real. The example is not convincing: 0.67 A in a cold coil is more than a healthy hot coil gets. The blind zone is about 0.40 to 0.54 A, by hand.
4. **The finger limit of 1.4 degrees (numbers 9).** That sum uses distance only. Injury also needs force, and at 0.4 m our own torque figures may not reach it. The same source also warns of serious injury **below 100 N**, which the page leaves out.
5. **The force on a trapped person (numbers 8).** The table is for a joint whose brake is open. With the brake gripping, the brake carries the load, and the force on the person is unknown.

**What still stands:** test the brake at 1.3 times the load, plan how to free a person, keep people out of reach, and settle what the stop button does on a stepping robot. Nothing I found argues for a custom motor drive.

## Claims checked

**Upheld** means I found it in the source. **Corrected** means part of it is wrong or overstated.

### accidents.md

| Finding | Claim | Verdict | Evidence |
|---|---|---|---|
| F15, proposal 9 | Nothing about thread locker in the brake manual. Ask the maker | **Refuted** | mayr B.8981.EN, issue 23/11/2023, section 9.1, p. 23. The page's author used the 15/11/2022 issue, where I also found no such warning. Both issues warn that lost preload can loosen the screws |
| F1 | Kobe: 56 V for 70 V, pull 1,968 N, spring 2,169 N, 18 years, 11 of 108 sister lifts | **Upheld** | Ministry report, sections 2.4.5, 2.5, 3.3 and 6.3. The 20 to 30% friction is worded there as a possibility |
| F1 hand sum | Pull equals spring at 85% of rated voltage | **Corrected** | The arithmetic is right. The spring force is for a 0.3 mm gap. The report gives no gap for the coil test, so the two may not match |
| Gap 1 | An 80% sag gives 0.67 A, and our board would call that healthy | **Corrected** | See [the sum below](#the-weak-brake-supply) |
| "Why current alone misleads" | A current limit confuses a hot healthy coil with a weak supply | **Refuted as reasoning** | The magnet follows the current. A hot coil really does pull less. The Harumi summary makes the same link: 180 °C means about 40% less magnetism |
| F2 | 0.42 mm measured at one place, inside 0.3 to 0.5 mm | **Upheld** | Harumi summary, lines on the emergency check |
| F3 | Coil at about half its resistance, 35 faults in 38 months on two lifts | **Upheld** | Minato summary, slides 1 and 2 |
| F4 | Backup contactor about 24 years old against a 5-year guide, 0.81 m/s², not fail-safe | **Upheld** | Sendai report, sections 2.5 to 4 |
| F5 | Theatre seats, 2011: the brake left with the motor, three struck, one died | **Upheld** | WorkSafeBC summary, through a page reader |
| F6, F7 | The two robot maker's notices | **Upheld** | Notices and question page. One notice says "earlier than 3.12", the question page 3.12.1 |
| F8 | 41 deaths, 83% fixed robots, 78% moving under own power, 24 with maintenance | **Upheld** | Layne 2023, abstract and results |
| F9 (2012), F10, F16 | Recall records | **Upheld** | Regulator's records. F16 is 1 unit plus 3 units in the twin record |
| F11 | 1.3 times, 8 hours or a shift, again after repair, parts for twice the load | **Upheld** | DGUV FBHM-005, Table 2, points 1.1, 2.2, 2.3 and 2.5 |
| F13 | Exoskeletons: slow collapse or locked knees | **Upheld** | 2017 review, first 100,000 characters |
| F14 | 1984 and 1986 deaths, about 30 minutes to free the first man | **Upheld** | Etherton and Collins 1990 |
| "Evidence against our advice" | The brake accidents needed no clever watcher | **Corrected** | The cases were picked because a brake failed. They cannot show how often a watcher would have helped |

### numbers.md

| Finding | Claim | Verdict | Evidence |
|---|---|---|---|
| 1 | 200 J, 1,000 / 700 / 500 stops, 4 N·m "very likely" | **Upheld** | B.8981.EN, 5.2.1. Missing: braking torque itself falls 15% above 2,500 rpm and 30% above 4,000 rpm |
| 2 | Test at 1.3 times the load | **Upheld** | DGUV Table 2, point 2.3. The brake's maker allows a factor of 1.0 to 1.3 |
| Card C, and which.md card 3 | Any slip means a bad brake | **Corrected** | mayr's static test sheet, p. 1, allows 5 degrees of rotor turn for friction to build up, plus twist and play. That is 0.33 degrees at our joint, or 2.3 mm at the hand. [brakes/detect](../brakes/detect.md) F6 already says so |
| 3 | 1.467 FIT, 820 parts, 620,391,280 hours, 60% | **Upheld** | Vishay 68267 |
| 4 | DC breaker 5 in 17,566, relay 24 in 974,417 | **Upheld, but selective** | INL Tables 94, 95, 137 and 138. The same table gives 0.00159 for all breakers and 0.00264 for medium voltage. Against 0.00159 our 0.02 is 13 times worse, not 64 |
| 4, "Affects" | Bears on `contactor_ok` in the fault tree | **Refuted** | `params.py`: `contactor_ok` is the share of runaways that a 52 ms stop still ends inside 10 degrees. It is about time, not failure. The tree has no contactor failure rate to "leave as is" |
| 4 | ABB: B10D 1,300,000, 73% | **Upheld** | ABB note, section 2.2 table |
| 5 | Table of 12 regions, 65 to 220 N | **Upheld** | DGUV FB HM-080, Table A.2, notes 1 to 4 |
| 6 | Volunteer force limits are close to the public ones | **Refuted** | See [the table below](#body-force-limits) |
| 6 | Hands were tested on 189 to 200 **people** | **Corrected** | Those are counts of readings. FP430 Tables 7 and 8: that test used group 1, with **41 people** |
| Answer 5, title of 6 | "More than half of the volunteers", "three in four people" | **Corrected** | Read as shares of the readings. The direction is right |
| 8 | 43 N at 0.40 m to 247 N at 0.07 m "with the brake closed" | **Corrected** | The division is right. The condition is wrong, as [explained below](#the-trapped-person) |
| 9 | Crush after 10 mm, or 1.4 degrees | **Corrected** | See [the finger sum](#the-finger-limit) |
| 9 | 42 N and 35 N tolerated, lowest fracture 291 N and not 467 N | **Upheld** | Hohendorff, Tables 2 and 3. The source does contradict itself. Volunteers pressed on their own finger |
| 11 | False-stop marks move with the 1% brake guess | **Upheld as hand scaling** | `tree.py` applies `brake_dead` to false stops. FAULTTREE rows 0.052 and 0.012 are there |

### which.md

| Finding | Claim | Verdict | Evidence |
|---|---|---|---|
| Opening | Our stop button fells a stepping robot in 45 of 76 | **Corrected** | In [ROBOTSTOP](../../topics/ROBOTSTOP.md) every one of those robots also had one joint with a frozen program. Nobody simulated the button on a healthy robot. Card 1 knows this, the opening does not say it |
| 1 | ISO 10218-1 excludes robots on mobile platforms | **Corrected** | The AFNOR page excludes the **mobility** of such robots, not the robot. The exclusion of consumer products is right and enough |
| 1 | Class I: 10 kg, 50 N, 250 mm/s. PL b and PL d | **Upheld** | arXiv 2602.17822, robot class section. Second hand |
| 2, and "What remains unknown" | We do not know whether the contact limits changed | **Corrected** | The same paper answers it. Its Table 12, PDF p. 33, says the values were retained. Second hand |
| 4 | ISO 25785-1: industrial sites, committee draft | **Upheld** | Serbian standards body page, through a page reader |
| 5 | IEC 62368-1 excludes robotic equipment | **Upheld** | VDE preview, scope, notes 6 and 7 |
| 6 | STO does not hold a load. The power stage is single | **Upheld** | IFA Report 4/2018e, 5.4.1, 5.4.2 and 5.6 |
| 6 | With **a** fault, one jerk of about 0.9 degrees | **Corrected** | See [the jerk](#the-jerk-after-torque-off) |
| 7 | Which brake suits which case | **Upheld** | DGUV Table 3, viewed as an image. Two more designs suit repair work: V8 and V9, a brake plus a brake valve or a safe clamp |
| 7 | Moving test at least once a year | **Upheld** | IFA Report 4/2018e, 5.4.3 |
| 9 | EU law: own use, research, non-professional changes, part A | **Upheld** | Regulation text, Articles 2, 3, 18 and 25 |
| 9, clause 1.2.4.3 | The emergency stop must create no extra risk | **Upheld, but incomplete** | The same clause lets a machine go without the device where it would not lessen the risk. That matters for a stepping robot |
| 9, clause 1.3.1 | "Not met" by any balancing robot | **Could not settle** | The clause names transport, assembly, dismantling and any other action. "Not met" is our reading, not a ruling |
| 11 | A G1 robot stopped in balance in 0.5 to 1.3 s, 12 trials | **Corrected** | The numbers are right (PDF p. 7). The test was a lost radio link. Tests of the stop button while walking were planned, and their results are left to later work. The paper does not say which foot was down |
| 12 | UR20 emergency stop is category 1, PL d, below 1.8 × 10⁻⁷ | **Upheld** | Manual page, through a page reader |
| 13 | Our runaway figure is about 36 times a PL d example | **Upheld** | 0.010 / 500 h = 2 × 10⁻⁵ per hour. Divided by 5.5 × 10⁻⁷ that is 36. The page rightly says not to compare them |

## The corrections in detail

### Body force limits

**Do not use the public force table as a pain limit for the trunk, neck, arms or head.** It targets injury, and the measured pain limits are much lower.

| Region | Public limit | Measured pain limit, slow squeeze |
|---|---:|---:|
| Skull and forehead | 130 N | 70 to 100 N |
| Face | 65 N | 50 N |
| Neck | 150 N | 50 to 60 N, part estimated |
| Back and shoulders | 210 N | 70 to 100 N |
| Chest | 140 N | 60 to 90 N |
| Abdomen | 110 N | 60 N |
| Pelvis | 180 N | 100 N |
| Upper arm | 150 N | 70 to 100 N |
| Lower arm | 160 N | 90 to 110 N |
| Thigh and knee | 220 N | 160 to 170 N |
| **Hand and fingers** | 140 N | 130 to 190 N |
| **Lower leg** | 130 N | 150 N |

- **Sources:** [DGUV FB HM-080](https://www.dguv.de/medien/fb-holzundmetall/publikationen-dokumente/infoblaetter/infobl_englisch/080_collaborativerobotsystems.pdf), Table A.2. [Fraunhofer FP430](https://www.dguv.de/projektdatenbank/0430/ab_18.12.2019_fp430_englisch.pdf), Table 22, p. 48.
- **Conditions:** foam-padded contact, 75th percentile of the readings.
- **Type:** published guidance against measurement on people. **Confidence:** high for both columns.
- The page's "forearm warning" is therefore the rule, not an exception.
- **Affects:** [DISTURBANCE](../../topics/DISTURBANCE.md) line 109. Its hand and lower-leg figures are the two that hold up.

### The weak brake supply

**The board needs a higher lower limit, and current is the right thing to watch.** All of this is a hand estimate.

- Healthy and cool: 8 V / 9.55 Ω = 0.84 A.
- Coil 100 °C warmer: 0.84 / 1.39 = 0.60 A. The maker designs the brake for 120 °C, so it should still release there.
- The same with the voltage 10% low: 0.54 A. The ±10% in the manual is written for the coil's nominal voltage. Using it for the holding voltage is our assumption.
- Kobe's 80% sag on a cool coil: 0.67 A. That is **above** both hot figures, so the brake should stay open.
- The same sag on a hot coil: 0.80 × 0.60 = 0.48 A. That is below 0.54 A, and our 0.4 A rule stays silent.

**So the unguarded range is about 0.40 to 0.54 A, not 0.67 A.** The bench test E1 in accidents.md should record the drop-out **current**, cold and hot. Wear widens the gap and would raise the needed current.

The cause also differs. At Kobe an aged smoothing capacitor lowered the average voltage. Our board chops a regulated 24 V rail, so that exact fault does not carry over. Other causes, such as a low rail, still could. I confirmed in `walk.py` line 110 and `stopboard.c` line 164 that the running check looks only for a rail above 28 V.

### The finger limit

**Injury needs distance and force together.** The page's own sources put the lowest finger injury at 245 N.

- Distance: a 15 mm finger is squeezed by 9.8 mm at the 35% gap. That gap is where injury becomes possible, not where it is certain.
- Force, with the fault tree's full wrong torque: 34.6 + 17.28 = 51.9 N·m. At 0.4 m that is 130 N, below 245 N.
- 245 N is reached at 51.9 / 245 = 0.21 m. There 9.8 mm is 0.0462 rad, or **2.6 degrees**.
- With the virtual joint's 60 A limit: 60 × 0.083 × 15 = 74.7 N·m, plus 17.28 = 92 N·m. Then 245 N is reached at 0.375 m, or **1.5 degrees**. Lost torque at high current is left out.

**These sums leave out the energy of the moving arm,** which adds force. They do not make the joint safe.

**A lower torque limit protects fingers more than a faster stop.** The page misses this, although it is the useful result.

**Missing warning:** Hohendorff and others say serious finger injuries could occur below 100 N, the closing-force limit for car windows ([paper](https://d-nb.info/1194176852/34), PDF p. 7). So "from about 250 N" is a figure for damage seen in donated hands. It is not a safe limit. They add that children are at particular risk.

### The trapped person

**Two cases are mixed.**

- **Brake open, motor off:** the load rests on the person. The table, 43 to 247 N, fits this case.
- **Brake gripping:** the brake holds the load. The person feels only the squeeze that was locked in when it closed. That may be near zero, or more than the table if the motor was pushing.

The conclusion stays: a closed brake does not free anybody. The number for that case is unknown. Card D in numbers.md should measure both.

### The jerk after torque-off

**The official guide's upper limit is smaller than our estimate.**

- [IFA Report 4/2018e](https://www.dguv.de/medien/ifa/en/pub/rep/pdf/reports2018/report-gesamt.pdf), p. 23, speaks of certain combinations of **two** faults at once. It limits the jerk to 180 degrees per pole pair.
- For our joint: 180 / (20 × 15) = **0.6 degrees**, or 4.2 mm at 0.4 m. The page has 0.9 degrees and 6 mm.
- Section 5.6 of the same report says "a fault", which explains the page's wording.
- Our older simulation gave 4.9 degrees where one electrical turn is 6.4. That is 276 electrical degrees, above the guide's 180. Someone should find out why. Gravity or run-on may explain it.

## Contrary or missing evidence

- **A free rule on freeing people exists.** OSHA's [directive STD 01-12-002](https://www.osha.gov/enforcement/directives/std-01-12-002) says robots should be designed so that each axis can be moved by hand without drive power. It is from 1987 and archived. accidents.md cites this directive only for the falling arm.
- **The German guide prefers a controlled stop.** FBHM-005, Table 2, point 1.6, prefers stop category 1 over stopping with the brakes, also for an emergency stop, if the risk assessment allows it. Its reason is brake wear. This supports option B in card 1 of which.md.
- **The brake's maker has its own test sheet,** in the project's datasheet library. It asks for a brake torque of at least 1.25 times the test torque. By hand: 1.25 × 1.50 = 1.88 N·m, below the 2.8 N·m of a hot brake. So the 1.3 test passes.

## Do the pages contradict each other?

- **which.md against numbers.md, in part.** One says the contact limits may have changed, the other uses the old ones. The paper in finding 2 says they were kept.
- **Both brake-test cards against [brakes/detect](../brakes/detect.md).** They treat any slip as failure. The maker does not.
- **The contradictions with STOPBOARD line 255 are real.** It asks for 1.0 times the load, the insurers for 1.3.
- **The contradiction with ARCHITECTURE line 215 is real.** A single holding brake is not suitable where people must stay under the load.
- **The contradiction between STOPBOARD and ROBOTSTOP is real.** One closes all brakes on the button. The other forbids that while stepping.

## What I did not check

- **No new web search.** The shared search allowance was used up. So the search for contrary evidence covers only the cited sources and project files. In particular I could not look for a published brake failure rate, a robot arm brake accident, or the state of ISO 13482.
- **Refused or not readable:** ISO's page on ISO 13482, and the surgical robot study with 10,624 reports.
- **Finding 8 of which.md,** the 12 entries of a safety function sheet: file fetched, claim not compared.
- **Not opened:** the 2017 and 2026 surgical recalls and the 2025 event in F9, all four recalls in F15, the UR20 and ABB service pages in F12, the Ajin release, Sanders 2024, the Japanese robot manual, Renesas, the TI sheets, the brake monitor sheets, and the Kent and 2012 Hohendorff abstracts.
- **Read through a page reader, not word for word:** AFNOR, the Serbian page, the robot maker's pages, OSHA, HSENI, WorkSafeBC, the recall records and the exoskeleton review.
- **Paid standards:** none read. Every statement about their content stays second hand.
- **The fault tree was not run.** I read parts of its code.
