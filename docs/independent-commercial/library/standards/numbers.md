# Published part failure rates do not change our fault tree. Published contact limits show its 10-degree mark says nothing about injury

> **Corrected later.** The [report](REPORT.md) wins where it differs. In particular: measured pain limits are *lower* than the public force limits in 10 of 12 regions; the shares in finding 6 are of readings, not people; the table in finding 8 holds for an *open* brake; finger injury needs force as well as distance (1.5° to 2.6°, not 1.4°), and 245 N is not a safe limit; `contactor_ok` is about time, not failure; 5° of rotor turn in a brake test is allowed.

*Reading only, 2026-12-23. Nothing here was built, run or measured by us. Our own numbers are hand calculations or simulation, and marked so.*

## The answer

1. **Random part failures stay a small item.** The transistor and contactor figures we could open sit at or below the values in the tree. Even in field records, a DC breaker refused to switch about 60 times less often than our assumed dead stop path.
2. **The brake figure is the one that matters, and nobody we found publishes it.** We use 1% per demand, a guess. By hand scaling, the false-stop rate a watcher may have moves in step with it: about 0.6 at 1%, about 6 at 0.1%, about 0.06 at 10%.
3. **The tree's runaway mark of 10 degrees is not an injury limit.** At 0.4 m it lets the hand move 70 mm. A 15 mm finger could reach its published crush limit after about 10 mm, or 1.4 degrees.
4. **A gripped brake can still hold someone trapped.** The resting load alone presses with 43 N at the hand and passes 140 N within 12 cm of the axis.
5. **The public force limits do not mean "no pain".** At 140 N on a foam-padded finger or palm, more than half of the volunteers already felt pain. A thin edge hurts at far less.

**Terms.** *FIT* is failures per 1,000,000,000 hours. *B10D* is the number of operations after which 10% of samples have failed dangerously. *MTTF* is the mean time to failure. *Quasi-static* means a slow squeeze. *Transient* means a short hit.

## What it would change in our design

| Change | Why | Size |
|---|---|---|
| Find our own brake failure rate before arguing about false stops | Findings 1 and 11 | Card C |
| Report hand travel in mm and contact force beside the 10-degree count | Finding 9 | Text and one more output |
| Add "person trapped under a closed brake" as its own outcome | Finding 8 | New row in the tree |
| Keep pinch gaps out of the inner 12 cm of the heavy joint, or cover them | Finding 8 | Mechanical drawing |
| Give contact limits as force **and** pressure | Findings 5 and 6 | Text |
| Test the brake at 1.3 times the load, not 1.0 | Finding 2 | 22.5 N·m at the joint, about 18 A |
| Leave transistor, encoder and contactor rates as they are | Findings 3, 4 and 7 | None |

**Nothing here argues for a custom drive over the bought one.** Both use the same kinds of part, so these rates nearly cancel.

## Our values against published ones

| Item | Fault tree (low, likely, high) | Published | Verdict |
|---|---|---|---|
| Transistor | 5, 88, 1,540 FIT | 1.467 FIT (Vishay), 5 or less (Renesas) | Likely value is cautious. No effect on ranking |
| Failed transistor ends shorted | 0.5, 0.75, 0.95 | No open figure read | Still a guess |
| Gate driver | 20, 25, 250 FIT | 20 and 25 FIT (TI, similar part) | Agrees, same source |
| Encoder chip | 10, 25, 250 FIT | 10 and 25 FIT (TI, a simple magnetic switch) | Agrees, same source, wrong kind of part |
| Dead stop path after a start test | 0.02 per demand (0.1 × 0.2) | DC breaker 0.00031 and relay 0.000025 per demand, field records | Our figure is about wiring and design mistakes, so keep it |
| Brake does not hold | 0.001, 0.01, 0.1 per demand | None for our brake | Still a guess |
| Contact with a person | Not in the tree | 65 to 220 N by body part, and more below | Missing |

## Findings

### 1. The brake's maker publishes limits, but no failure rate we could find

- **Claim:** the size 80 brake has a stated life in hard stops, and no failure rate in its manual.
- **Value:** at most 200 J per stop. 1,000 such stops at up to 2,500 rpm, 700 at 2,500 to 4,000 rpm, 500 at 4,000 to 5,500 rpm. Service life is 20 years or the B10D-based limit, but the manual gives no B10D value. The 4 N·m torque is a lower limit that is very likely, not guaranteed.
- **Source:** mayr B.8981.EN, 2022-11-15, pages 15 and 16, and section 6.4 ("Duration of Use"). Read from the project's stored text copy.
- **Evidence type:** maker's specification. **Confidence:** high for the limits. Medium for "no failure rate", because mayr's separate validation sheets were not opened.
- **Affects:** `studies/faulttree/params.py` line 59, FAULTTREE.md.

**Hand check, will our stops wear it out?** Joint at 12 rad/s, so the motor turns at 180 rad/s, or 1,719 rpm.

- Rotor: 0.5 × 5.69e-4 kg·m² × 180² = 9.2 J.
- Arm: 0.5 × 0.18 kg·m² × 12² = 13.0 J.
- Load falling through an assumed 0.3 rad: 17.3 × 0.3 = 5.2 J.
- Total about 27 J, or 14% of the 200 J limit.

So a few false stops should not wear out the brake. Oil, heat, poor run-in and wiring are the likelier causes. The manual names the first three as things that change torque, and gives no rates.

**What our 1% guess means.** If the brake closes 1,000 times in 500 hours, a 1% failure share equals a B10D of only 0.1 × 1,000 / 0.01 = 10,000 operations.

A search summary gave B10D values of 250,000 to 16,000,000 for one maker's industrial motor brakes. **We could not open that sheet, so treat it as unverified.** Even its worst value is 25 times better than our guess. That does not prove our guess is too harsh, because B10D covers wear in clean, correct use, not oil or bad fitting.

### 2. German accident insurers advise testing a brake at 1.3 times the load, at least every shift

- **Claim:** a single motor brake that holds a load near people needs a regular forced test.
- **Value:** test torque 1.3 times the load torque. Run it automatically, after 8 hours or one shift at the latest.
- **Conditions:** vertical machine axes in industry. The sheet says wear or oil may drop the torque below its nominal value. It gives no failure rate.
- **Source:** [DGUV FBHM-005, "Gravity-loaded axes"](https://publikationen.dguv.de/widgets/pdf/download/article/4334), 2021, section 1 and the measures list, points 2.2 and 2.3.
- **Evidence type:** published guidance. **Confidence:** high for what it says. Medium for how well it fits a robot arm.
- **Affects:** STOPBOARD.md line 255, FAULTTREE.md.
- **Hand check:** 1.3 × 17.28 = 22.5 N·m at the joint. Divided by 15 that is 1.50 N·m at the motor. At 0.083 N·m/A that is about 18 A, before friction.

The neighbouring page [brakes/torque.md](../brakes/torque.md) covers brake torque in depth.

### 3. Transistor makers claim very low random failure rates, and these leave out abuse

- **Claim:** makers' life tests support 1.5 to 5 FIT per transistor.
- **Value:** 1.467 FIT from 820 parts and 620,391,280 equivalent hours. Renesas gives 5 FIT or less.
- **Conditions:** 55 °C junction, 60% confidence, 0.7 eV activation energy, constant failure rate. Hours are scaled up from hot tests, not lived in the field.
- **Source:** [Vishay document 68267](https://www.vishay.com/docs/68267/reliability.pdf), page 1; Renesas APR-22-H0282, page 3 (project copy).
- **Evidence type:** maker's specification. **Confidence:** medium. The Vishay sheet names no part number, and neither is the transistor in the moteus x1.
- **Affects:** `params.py` line 13.

**Hand check, zero failures?** At 60% confidence, zero failures give 0.916 / 620,391,280 h = 1.48 FIT. The sheet's 1.467 fits that. So it is a ceiling set by test time, not a count of failures.

**Effect on one joint in 500 hours, six transistors:**

- Our likely value: 6 × 88e-9 × 500 = 0.00026.
- Vishay: 6 × 1.467e-9 × 500 = 0.0000044.
- Our guess for damage by the builder or the load: 0.01.

Damage by abuse is about 38 times our likely random rate. Changing the transistor figure cannot change a ranking.

### 4. Switches fail to open far less often than our "stop path is dead" figure

- **Claim:** both wear tests and field records put a switch's refusal well below 0.02 per demand.
- **Value, field records:** DC circuit breakers failed 5 times in 17,566 demands, a mean of 0.000313. Relays failed 24 times in 974,417 demands, a mean of 0.0000248.
- **Conditions:** US nuclear plants, maintained and tested by trained staff. Breaker data from 2006 to 2020, relay data from 1984 to 1995. Failing to open and failing to close are counted together.
- **Source:** [INL/EXT-21-65055](https://nrcoe.inl.gov/publicdocs/AvgPerf/AvgPara2020.pdf), Tables 94 and 95 (pages A-66 to A-68), Tables 137 and 138 (page A-88).
- **Value, wear:** B10D of 1,300,000 operations when switching motors, for contactors up to 370 A. Of all failures, 73% are failures to open.
- **Conditions:** ABB AFS contactors, AC motor loads (AC-3), at 50% of rated current. The values are targets based on testing.
- **Source:** [ABB 1SBC100226M0201](https://library.e.abb.com/public/466ae44ef6574d4da08c1b6dc8e0fd9e/1SBC100226M0201%20_%20Application%20Note%20Functional%20safety%20and%20reliability%2006%202021_edited.pdf), section 2.2, page 17.
- **Evidence type:** measured in the field (INL); maker's specification (ABB). **Confidence:** high for their parts. Low for our 37.8 V DC contactor, which is another make and another job.
- **Affects:** `card_dead` and `contactor_ok` in `params.py`, FAULTTREE.md.

**Hand check:**

- Field: 0.02 / 0.000313 = 64. Our figure is 64 times worse than a nuclear plant's DC breaker.
- Wear: 0.1 / 1,300,000 = 7.7e-8 per operation, or 0.000077 over 1,000 operations.

**This does not clear the contactor.** Neither source covers closing onto empty capacitors, which can weld contacts. We found no open field rate for welded DC contactors. ABB's 73% means that a contactor that fails usually fails closed. That supports testing it at every start.

### 5. The public force limits run from 65 to 220 N, and aim below minor injury, not below pain

- **Claim:** German accident insurers publish free of charge the limit table that ISO/TS 15066 took over.
- **Value, slow squeeze:**

| Body region | Force | Peak pressure, by spot |
|---|---:|---:|
| Skull and forehead | 130 N | 110 to 130 N/cm² |
| Face | 65 N | 110 |
| Neck | 150 N | 140 to 210 |
| Back and shoulders | 210 N | 160 to 210 |
| Chest | 140 N | 120 to 170 |
| Abdomen | 110 N | 140 |
| Pelvis | 180 N | 210 |
| Upper arm and elbow | 150 N | 190 to 220 |
| Lower arm and wrist | 160 N | 180 to 190 |
| Hand and fingers | 140 N | 190 to 300 |
| Thigh and knee | 220 N | 220 to 250 |
| Lower leg | 130 N | 210 to 220 |

- **Short hits:** multiply by 2, so 280 N for the hand. The table gives **no** allowed hit for the skull, forehead and, as we read its layout, the face.
- **Conditions:** the forces come from a review of 180 papers and target harm below the lowest injury grade (AIS 1). The pressures come from 100 volunteers and target the start of pain. **So the two columns do not promise the same thing.** The sheet covers industrial robots and leaves out household and service robots.
- **Source:** [DGUV FB HM-080](https://www.dguv.de/medien/fb-holzundmetall/publikationen-dokumente/infoblaetter/infobl_englisch/080_collaborativerobotsystems.pdf), issue 08/2017, page 8, Table A.2 and notes 1 to 4. The forces match [arXiv 2311.13814](https://arxiv.org/pdf/2311.13814), Table 1.
- **Evidence type:** published guidance. **Confidence:** high for the table. We did not read the ISO document or its newer replacement.
- **Affects:** DISTURBANCE.md line 109, which uses 140 and 130 N correctly.

### 6. Three in four people already feel pain at the measured "limits"

- **Claim:** volunteer tests give force limits close to the public ones. These limits are upper-quartile values, so most people feel pain earlier. The pressure values are in dispute.
- **Conditions:** start of pain. The limit is the 75th percentile of people's pain points, so **about three in four people have already felt pain when it is reached.** The force tests used a foam-padded body. Hands were tested on 189 to 200 people. The control group for slow pressure had only 10.
- **Source:** [Fraunhofer IFF final report FP430](https://www.dguv.de/projektdatenbank/0430/ab_18.12.2019_fp430_englisch.pdf), Table 14 (page 31), Table 21 (page 47), Table 22 (page 48). Control group size from [the group's slides](https://www.nist.gov/document/head-toe-biomechanical-thresholds-protect-robot-operators-against-injuries), slides 10 and 15.
- **Evidence type:** measured on people. **Confidence:** high for force. Low for slow pressure.
- **Affects:** DISTURBANCE.md lines 109 and 172.

| Body part | Half feel pain by | Slow force limit | Slow pressure, guide | Slow pressure, control group | Hit force | Hit pressure |
|---|---:|---:|---:|---:|---:|---:|
| Forefinger pad, main hand | 115 N | 170 N | 300 N/cm² | 100 N/cm² | 450 N | 240 N/cm² |
| Palm, main hand | 120 N | 190 N | 260 | 70 | 480 N | 330 |
| Back of hand, main hand | 116 N | 150 N | 200 | 170 | 320 N | 700 |
| Forearm muscle | 76 N | 100 N | 190 | 60 | 170 N | 140 |
| Shin | 111 N | 150 N | 220 | 210 | 270 N | 410 |
| Temple | 36 N | 70 N | 110 | 60 | 80 N | 70 |

The report's authors recommend the control group's lower pressure values for future standards. **Use the lower ones until this is settled.** For the finger pad they differ by 3 times.

**Forearm warning:** the public limit is 160 N, but the measured pain limit is 100 N.

A [later paper by the same group](https://www.frontiersin.org/articles/10.3389/frobt.2021.667818/full) (Table 8) gives slightly different values: 150 N for the forefinger pad, 60 N for the temple and 100 N for the forearm.

### 7. No open failure rate was found for the encoder chips we would use

- **Claim:** the tree's encoder rate comes from a simple magnetic switch, not an angle sensor.
- **Value:** 10 FIT by one method and 25 by another for the TI TMAG5123-Q1. Its failures split into 45% shifted threshold, 25% stuck low, 25% no output and 5% stuck high.
- **Conditions:** estimates from handbooks and engineering judgment. They leave out misuse and overstress.
- **Source:** TI SFFS363, Table 3-1 and page 3 (project copy).
- **Evidence type:** maker's estimate for another part. **Confidence:** low for our use.
- **Affects:** `params.py` line 16.
- **How we searched:** one web search for failure rates of the AS5047, AS5147U, MA730 and similar chips. It returned only TI switches. The search allowance then ran out, so this is a weak negative.
- **Hand check:** 25e-9 × 500 h = 0.0000125 per joint. Even at 250 FIT it is 0.000125, or 1/80 of our 0.01 for wiring.

**The useful hint is the split.** Nearly half of that part's failures give a wrong but believable output. A check that only looks for a dead sensor would miss them.

### 8. Stopping the joint does not free a trapped person

- **Claim:** with the brake closed, or the motor off, the load itself can hold a hand near or above the published limits.
- **Value, our hand calculation for 17.28 N·m:**

| Distance from the axis | Force from the load alone | Compared with |
|---:|---:|---|
| 0.40 m | 43 N | Above the 35 to 42 N average that volunteers tolerated on one finger |
| 0.27 m | 64 N | Face limit, 65 N |
| 0.12 m | 144 N | Hand limit, 140 N |
| 0.07 m | 247 N | Lowest finger injury value in one study, 245 N |

- **Conditions:** arm level, load at rest, no brake sliding. Motor torque or motion adds to this.
- **Evidence type:** estimate from the project's model inputs (`joint/outside/data.py`, line 21). **Confidence:** high for the arithmetic. Medium for the comparison, because contact shapes differ.
- **Affects:** FAULTTREE.md lines 17 and 139, ROBOTSTOP.md, DISTURBANCE.md.

DISTURBANCE.md already says detection frees nobody. The fault tree does not count it.

### 9. A closing gap injures a finger within millimetres, from about 250 N

- **Claim:** finger tests on volunteers and on donated bodies give a pain limit near 40 N and an injury range that starts near 250 to 300 N.
- **Values:**
  - Volunteers, highest pain they would accept, 109 people: average 42 N on the index finger and 35 N on the little finger.
  - Donated hands from 8 adults, thin 3.1 mm edges closing at 54 mm/s: injury at 245 N (little fingertip) to 1,155 N (index, middle bone).
  - Ten donated hands in a car window at 10 cm/s: skin damage and unstable joints at 300 N. Open crush injuries and fractures at 500 N.
  - Gap rule from the 8-adult study: no injury expected if the gap stays above 35% of the finger's thickness.
- **Sources:** [Hohendorff and others, jamming of fingers](https://d-nb.info/1194176852/34), Tables 2 and 3 and the discussion. According to PubMed: Kent and others 2008, abstract, [DOI](https://doi.org/10.1080/15389580701697112); Hohendorff and others 2012, abstract, [DOI](https://doi.org/10.1016/j.injury.2011.12.013).
- **Evidence type:** measured. **Confidence:** medium. The donors were old, with a median age of 81 in one study, and the edges differ from a robot's.
- **Affects:** FAULTTREE.md lines 17 and 89.

**Hand check of our 10-degree mark:**

- 10 degrees is 0.1745 rad. At 0.4 m that is 70 mm.
- A 15 mm finger (our assumption) reaches the 35% gap after 0.65 × 15 = 9.8 mm.
- 9.8 / 400 = 0.0244 rad, or 1.4 degrees.
- The page's best stop with the real brake, 13 to 17 degrees, is 91 to 119 mm.

**So no stop path in our table protects a finger already in a closing gap.** Even its best case, a level joint at 2.6 degrees, is 18 mm at the hand. Only distance, gap design, low force or low speed protects a finger. This is evidence against calling a faster stop a safety feature for people. It still protects the robot.

### 10. A sold brake monitor gives a check on our stop board

- **Claim:** random failures of a small brake-control box are rare beside design and wiring mistakes.
- **Value:** MTTF 110 years at 60 °C and 180 years at 40 °C for one mayr brake monitor. A sister model gives 160 years at 60 °C.
- **Conditions:** parts count using SN 29500, with a stated 20-year use.
- **Source:** mayr B.0287002.EN, issue 2026-09, page 9; mayr B.0286002.EN, issue 2026-09, page 9 (project copies).
- **Evidence type:** maker's calculation. **Confidence:** medium.
- **Affects:** FAULTTREE.md, STOPBOARD.md.
- **Hand check:** 110 × 8,760 h = 963,600 h, or 1,038 FIT. Over 500 hours that is 0.00052 per box. The tree uses 0.02 for a dead home-made path, 38 times more. The tree's choice to leave random failures out of the stop path is reasonable.

### 11. The allowed false-stop rate moves in step with the brake figure

- **Claim:** the marks of 0.632 (reset lead) and 0.221 (supply-cut card) false stops per branch in 500 hours rest on the 1% brake guess.
- **Why:** in `tree.py` line 105, each false stop becomes a drop only if the brake fails. So harm from false stops is false stops × joints unloaded × brake failure chance.
- **Value, our hand scaling for 24 joints with the cheap steps done:**

| Brake fails per demand | Reset lead pays off below | Card pays off below |
|---:|---:|---:|
| 10% | about 0.06 | about 0.02 |
| 1% (used now) | 0.632 | 0.221 |
| 0.1% | about 6 | about 2 |

- **Hand check:** the reset lead cuts runaways from 0.052 to 0.012, a gain of 0.040. The cost is 6 branches × 1 joint × 0.01 = 0.060 per false stop. 0.040 / 0.060 = 0.67, close to the model's 0.632.
- **Evidence type:** estimate, from code reading and hand scaling. The tree was not run again. **Confidence:** medium. Drops that are not false stops are left out.
- **Affects:** FAULTTREE.md's opening lines, WATCHER.md line 194.

**What this means.** WATCHER.md's calmer rule wrongly took torque away 4.5 times (2.3 to 7.9) per 500 hours in simulation, on one three-joint arm. That fails the mark at 1%. It might pass with a reset lead if the brake were proven at 0.1%, and if that arm counts as one branch. A false stop is still a nuisance, and this sum ignores that.

## Contradictions with our pages

| File and line | It says | The source says |
|---|---|---|
| FAULTTREE.md line 17 | A runaway is more than 10 degrees | That is 70 mm at the hand. Finger injury needs about 10 mm in a closing gap (finding 9) |
| FAULTTREE.md line 139 | Injury is not covered | True, and data to start on it is free (findings 5, 6, 8 and 9) |
| FAULTTREE.md, opening | The mark is 0.6 false stops | Only for a 1% brake. The page does not say so there (finding 11) |
| `params.py` line 59 | Brake fails 1% of the time, "ours" | No published figure confirms or refutes it (finding 1) |
| `params.py` line 13 | Transistor likely 88 FIT | Two makers claim 5 or less. The 88 is a midpoint between methods. Harmless |
| STOPBOARD.md line 255 | Test the brake at 17.3 N·m at least, 1.0 times the load | DGUV: 1.3 times, so 22.5 N·m (finding 2) |
| DISTURBANCE.md line 109 | Force limits only, from reprints | A free official table exists. It also sets pressure limits (finding 5). Line 172 admits pressure is missing |

**The sources also contradict each other.**

- Hohendorff's text gives 467 N as the lowest fracture force. Its own Table 3 lists one at 291 N. Use the lower value.
- Volunteers clamped at one point of a finger stopped near 40 N. Fraunhofer's foam pad gave a median near 115 N. Shape matters that much.
- Fraunhofer's slide 22 says pain values lie above those for injury. The later paper (section 4.1) says bruising starts at about three times the pain limit. **So do not assume pain limits always leave a margin before bruising.**

## What remains unknown

- The failure rate of our brake, or of any robot joint brake in the field. One search found no figures.
- How often a DC contactor welds on a robot's capacitors.
- Failure rates for the AS5047P, MA600 and moteus transistors.
- The share of failed transistors that end shorted. A search summary says Infineon will not confirm a mode.
- ISO 13849-1 Table C.1 first hand. Search summaries gave conflicting contactor values (1,300,000 and 2,000,000), so we cite ABB instead.
- Standard minimum gaps for fingers, hands and arms. The shared search allowance ran out before we could look.
- Limits for children. The adult figures must not be used for them.

## Experiment cards

*Proposals only. No hardware step here is approved for use. Each needs the owner's written yes first.*

**A. Does counting contact change the ranking?**
- *Why:* the tree treats a drop and a runaway as equal and ignores trapping.
- *Method:* add hand travel in mm, and force at 0.07, 0.12 and 0.4 m, to each stop path. Count events above 140 N and above 10 mm.
- *Expected by hand:* every stop path passes 10 mm with gravity helping, so all tie on fingers. They still differ in energy at contact.
- *Would change our minds:* one stop path staying under 10 mm.
- *Load:* light. *Priority:* high.

**B. How weak must the brake guess be to matter?**
- *Why:* 1% is our largest unsupported part figure.
- *Method:* sweep `brake_dead` from 0.00003 to 0.1 and find where the order of options changes on runaways plus drops.
- *Expected by hand:* the false-stop marks scale inversely with it, as in finding 11: about 6 for the reset lead at 0.001 and 0.06 at 0.1.
- *Would change our minds:* the bare drive still winning at 0.001.
- *Load:* light. *Priority:* high.

**C. Repeated brake test at 1.3 times the load.**
- *Why:* nobody publishes the rate, so we have to count.
- *Method:* on a guarded stand with hard stops and nobody within reach, close the brake, push with 1.50 N·m at the motor and log slip. Repeat cold, warm and after run-in.
- *Expected by hand:* no slip. Rated 4 N·m, less 30% above 100 °C, leaves 2.8 N·m, 1.9 times the test.
- *Would change our minds:* any slip. Zero slips in 300 tests only shows a rate below about 1% at 95% confidence (3 / 300).
- *Load:* hardware. *Priority:* high once a brake is bought.

**D. Force and pressure in a pinch gap, measured with a gauge and no person.**
- *Why:* our force figures are arithmetic, and pressure depends on the edge.
- *Method:* a force gauge and pressure film at 0.07, 0.12 and 0.4 m, joint unpowered with the load resting.
- *Expected by hand:* 247, 144 and 43 N.
- *Would change our minds:* more than 20% above these at rest.
- *Load:* hardware. *Priority:* medium.

## Sources opened

| Source | What we read |
|---|---|
| DGUV FB HM-080 | Scope note and Annex A, Tables A.1 and A.2 with notes |
| Fraunhofer FP430 report | Tables 7, 14, 21 and 22, and section 6.2 |
| Fraunhofer slides at NIST | Most of the slide text. Marked preliminary |
| Frontiers paper 10.3389/frobt.2021.667818 | Table 8, section 4.1 and discussion, through a page-reading tool |
| arXiv 2311.13814 | Table 1 |
| arXiv 2203.02706 | Table II and parts of the text |
| Hohendorff and others, d-nb.info 1194176852 | Tables 2 and 3 and parts of the discussion |
| Kent 2008 and Hohendorff 2012 | PubMed abstracts only |
| DGUV FBHM-005 | Brake and test passages, by keyword |
| INL/EXT-21-65055 | Circuit breaker and relay entries |
| ABB 1SBC100226M0201 | Section 2, pages 16 to 18 |
| Vishay 68267 | Whole page |
| mayr B.8981.EN, B.0286002.EN, B.0287002.EN | Limits, use and reliability passages |
| TI SFFS363, SLVAEV7; Renesas APR-22-H0282 | Failure rate parts, project copies |

## Could not open

| Source | Reason |
|---|---|
| SEW brake B10D sheet 17062810 | Timed out twice. Values seen only in a search summary |
| INTORQ B10D article, machinebuilding.net | Timed out |
| Kollmorgen vertical-axis paper | Refused (403) |
| IFA Report 2/2017e | Over our tool's 10 MB limit |
| NRC component data handbook ML20092B544 | Over our tool's 10 MB limit |
| WIPP hoist brake report, core.ac.uk | Refused (403). It may hold a brake failure probability |
| INEL-95-0035 | Not found (404) |
| Mewes paper on crushing | Tool limit on new sites |
| ISO/TS 15066, ISO 13849-1 | Not free |
