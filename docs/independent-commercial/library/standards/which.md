# Which safety standards touch a home-built 24-joint robot?

> **Corrected later.** The [report](REPORT.md) wins where it differs. In particular: the 45 of 76 robots each also had a frozen joint; the G1 lost its *safety communication*, by cable and safety controller too, and its button was not tested; EU 2023/1230 applies from 20 January 2027; the contact limits were kept in ISO 10218-2:2025; the jerk is at most 0.6° at our joint, with two power-stage faults at once; one tested brake is accepted for short set-up stays.

**None of the standards we checked is written for a walking robot in a home, and none makes ours safe.** The industrial robot standard excludes consumer products and mobile platforms. The electronics standard excludes robots by name. The standard for robots that fall over without power is still a draft, and it is for industrial sites only.

**The free guides are still worth using, and they point at one hole in our design.** Our stop button closes every brake at once. Our own simulation says that fells a stepping robot in 45 of 76 cases. Classic machine safety expects a stop button to end with the power off. A walking robot needs power to stay up. No published standard we found settles this. Until it is settled, a stepping robot should hang from an overhead support that can catch it.

**This page claims no compliance with anything.** We read free official guides, free previews and the EU law. We did not read the paid standards, and this is not legal advice. Our own numbers are simulation or hand sums. Nothing has been built or measured. Written 2026-12-23.

## Words

- **Stop category 0:** power is removed at once, and the machine coasts.
- **Stop category 1:** the machine is braked under control, then power is removed.
- **Stop category 2:** the machine is braked under control and power stays on.
- **Performance Level (PL):** a grade from a to e for how reliable a safety function is. PL e is the best.
- **Category (B, 1 to 4):** how the safety circuit is built. In category 2 it is tested regularly. In category 3 it is doubled, so one fault does not lose it.
- **PFH:** the average chance per hour that the safety function fails dangerously.
- **STO, SS1, SBC:** torque off, controlled stop followed by torque off, and safe brake output. These are drive functions named in IEC 61800-5-2.
- **Harmonised standard:** a standard the EU accepts as one way to show that a product meets the law.

## The answer, standard by standard

| Standard | Does it fit our robot? | What is useful to us | Free to read? |
|---|---|---|---|
| ISO 10218-1:2025, industrial robots | **No.** Excludes consumer products, service robots open to the public, and robots on mobile platforms (finding 1) | PL d for all but the smallest, slowest robots | Scope only |
| ISO/TS 15066, contact with people | Same limits. Its content is now in ISO 10218-2:2025 (finding 2) | Contact limits, covered in [numbers](numbers.md) | No. A free review paper maps it |
| ISO 13482, service robots | **Nearest for a home.** Hard to meet: it expects stability at all times (finding 3) | A list of hazards | No |
| ISO 25785-1, robots that need power to balance | **Nearest for legs, wrong place.** Industrial sites only, committee draft (finding 4) | It names our problem | Scope only |
| ISO 13849-1, safety parts of controls | The method fits any machine | Categories, test rates, how to write down a safety function | Free official guides |
| IEC 61800-5-2, safe drive functions | Fits a drive that claims STO. moteus makes no such claim in our pages | STO does not hold a load (finding 6) | Free official guide |
| IEC 62368-1, electronics | **No.** Robots are excluded by name (finding 5) | Nothing for the robot itself | Yes, a preview with the full scope |
| EU Regulation 2023/1230, machinery | **It can reach a home builder in the EU** (finding 9) | Free text, plain duties, good checklist | Yes, all of it |
| OSHA, United States | Workplace rules. OSHA says it has none specific to robots (finding 10) | Free manual on robot hazards | Yes |

## What it would change in our design

1. **Decide what the stop button does on a stepping robot.** Today two of our pages disagree. Until a rule is tested, use the all-brakes button only on a robot that is not stepping or that hangs from an overhead support.
2. **Test each load-holding brake at 1.3 times its load,** at every start and at least every 8 hours of use. For the heavy joint that is 22.5 N·m, not 17.3.
3. **Add a moving brake test, at least once a year.** The start test shows that the brake holds. It does not show that it still stops a moving joint in the same distance.
4. **Do not treat a certified drive as an answer for a raised load.** It switches off. The brake holds.
5. **One ordinary holding brake is not enough above a person.** The free guide asks for a second holding device, or a brake built and rated as safe by itself, where staying under a working load cannot be avoided. Our rule, nobody within reach, stays.
6. **Write one short sheet per safety function.** The list is in finding 8. It costs an evening and no hardware.
7. **Keep learned software out of any safety claim.** Under EU law, machine learning that ensures a safety function always needs an outside assessor (finding 9). Balance is a safety function on a walking robot, so this can reach a learned walking program.

**What it does not change:** moteus plus our own stop boards remains a reasonable plan. The guides support monitoring apart from the motor control, and a brake wherever a load can fall. They give no reason to build Revision E for safety.

## Findings

### 1. The industrial robot standard excludes us, but shows what level industry expects

- **Claim:** ISO 10218-1:2025 excludes consumer products, service robots open to the public, and robots fixed to mobile platforms. Inside its scope, a robot is Class I only if its arm weighs 10 kg or less, pushes with 50 N or less and moves at 250 mm/s or less. Class I needs PL b. Everything else is Class II and needs PL d.
- **Our joint, by hand:** 17.3 N·m ÷ 0.4 m = 43 N, under 50 N. The simulated healthy hand moves at up to 1.1 m/s, over four times 250 mm/s. So by speed alone it would compare with Class II.
- **Source:** [AFNOR shop page](https://www.boutique.afnor.org/en-gb/standard/iso-1021812025/robotics-safety-requirements-part-1-industrial-robots/xs136276/440317), scope. [Hartmann and others, arXiv 2602.17822](https://www.arxiv.org/pdf/2602.17822), sections on scope (pp. 5–6), robot class (p. 11) and the summary of chapters 4 and 5.
- **Type:** standard's scope as printed by a national standards body; review paper for the classes. **Confidence:** high for the scope, medium for the classes (second hand). **Affects:** [ROBOTSTOP](../../topics/ROBOTSTOP.md), [RECOMMENDATION](../../RECOMMENDATION.md).

### 2. ISO/TS 15066 is no longer the place to look

- **Claim:** its content moved into ISO 10218-2:2025. The table of pain limits for 29 body regions is now Annex M there. It stays informative, but the main text refers to it.
- **Source:** arXiv 2602.17822, section 4.7, pp. 31–32.
- **Type:** review paper. **Confidence:** medium, second hand. **Affects:** [DISTURBANCE](../../topics/DISTURBANCE.md) line 109.

### 3. ISO 13482 is the nearest home standard, and a walking robot fits it badly

- **Claim:** Fraunhofer IPA lists ISO 13482 as covering humanoids only outside industry. It says one part is hard to carry over: the design must be stable under all circumstances.
- **Source:** [Fraunhofer IPA guide on humanoid safety](https://www.ipa.fraunhofer.de/content/dam/ipa/Leitfaden_Safety_final.pdf), slide 5, dated 2025-10-25, in German.
- **Type:** research institute's reading of the standard. **Confidence:** medium. **Affects:** [ROBOTS](../../topics/ROBOTS.md).
- **Unverified:** a search result showed a second edition, renamed for service robots, at final draft. ISO's site refused us, so we do not know whether it is out.

### 4. The legged-robot standard is a draft and leaves homes out

- **Claim:** ISO 25785-1 covers industrial mobile robots whose balance needs active control, on legs, wheels or otherwise. It covers workplaces where the public is kept out. It points to standards such as ISO 13482 for other places. Part 2, on applications, will come separately.
- **Status:** committee draft. Serbia's standards body lists its project as taken from ISO/CD 25785-1, opened 2026-01-09.
- **Date expected:** sources disagree. Fraunhofer said 2028. A trade article said late 2026 or 2027.
- **Source:** [ISS project page](https://iss.rs/en/project/show/iss:proj:112175); Fraunhofer slide 5; [i-SCOOP](https://www.i-scoop.eu/iso-25785-1-explained-and-what-it-means-for-humanoid-robot-safety/).
- **Type:** scope from a national standards body; dates are forecasts. **Confidence:** high for the scope, low for the date. **Affects:** [ROBOTSTOP](../../topics/ROBOTSTOP.md).
- **Not usable yet:** the trade article says the draft asks for fall detection and a controlled way down. We could not check that against the draft.

### 5. The electronics standard excludes robots by name

- **Claim:** IEC 62368-1:2023 does not apply to "equipment with non-self-contained hazardous moving parts, such as robotic equipment". Personal care robots are excluded too. Its notes point to IEC 60204-1, ISO 10218 and ISO 13482 instead.
- **So:** a power supply or computer inside the robot may carry this mark. That says nothing about the robot.
- **Source:** [free preview from VDE Verlag](https://assets.vde-verlag.de/iec-normen/preview-pdf/info_iec62368-1%7Bed4.0.RLV%7Den.pdf), clause 1, Scope, notes 6 and 7.
- **Type:** the standard's own text. **Confidence:** high. **Affects:** none. It closes a question.

### 6. A certified drive does not hold a load. The brake does

- **Claim:** STO is a category 0 stop, and extra measures may be needed where gravity acts. After a drive fault, even a certified drive usually just switches off. The guide's authors say the power stage is single in all inverter drives they know. So the mechanical brake must both stop and hold the load.
- **It can also twitch.** With a fault in the power stage, STO cannot prevent one short jerk. The size depends on pole pairs and gearing.
- **By hand for our joint:** one electrical turn is 360° ÷ (20 pole pairs × 15) = 1.2° at the joint. Our older simulation gave up to 4.9° where one electrical turn was 360° ÷ (7 × 8) = 6.4°. The same share here is 4.9 ÷ 6.4 × 1.2 ≈ 0.9°, or 6 mm at 0.4 m. **Estimate.** The scaling is ours.
- **Source:** [IFA Report 4/2018e](https://www.dguv.de/medien/ifa/en/pub/rep/pdf/reports2018/report-gesamt.pdf), 3.1.1.1 (p. 13), 5.4.1 and 5.4.2 (pp. 30–32), 5.6 (pp. 34–35).
- **Type:** official guide from a German accident insurers' institute. **Confidence:** high. It is written for mains inverters, but the reasoning does not depend on voltage. **Affects:** [MARKET](../../MARKET.md), [ARCHITECTURE](../../ARCHITECTURE.md), [FAULTTREE](../../topics/FAULTTREE.md).

### 7. How many brakes, and how to test them

- **Claim:** the free guide on gravity-loaded axes sorts by where a person can be.

| Where a person can be | One brake, untested | One brake, tested regularly | Brake plus second brake, or mechanical counterweight |
|---|---|---|---|
| Kept in a safe place | Suitable | Suitable | Suitable |
| Arms can reach in, body cannot get under | **Not suitable** | Suitable | Suitable |
| Staying under it cannot be avoided | **Not suitable** | **Not suitable** | Suitable |
| Repair work | **Not suitable** | **Not suitable** | **Not suitable.** Prop or lock it |

- **Two details the table leaves out.** The first three rows are for normal running. For set-up at reduced speed the guide accepts a short stay under one tested brake. Our own rule does not. A "safe brake", rated as such by itself, suits every row.
- **Static test:** 1.3 times the load torque, automatically, after 8 hours or one shift at the latest, in a position that is safe for people. Two parallel brakes are tested one after the other at 1.0 times the load.
- **Moving test:** at least once a year. Switch off the motor torque, brake, then measure the distance and time.
- **Strength:** the mechanical parts should stand the loads that come with twice the weight.
- **Our joint, by hand:** 1.3 × 17.3 = 22.5 N·m at the joint, or 22.5 ÷ 15 = 1.50 N·m at the motor, gear friction left out. The warm brake holds at least 4 × 0.9 = 3.6 N·m there, so the margin over the test is 2.4 times. Above 100 °C the maker takes off 30%: 2.8 N·m, and 1.9 times.
- **Motor current for the test:** if gravity already gives 17.3 ÷ 15 = 1.15 N·m, the motor adds 0.35 N·m, about 0.35 ÷ 0.083 = 4 A. With no help from gravity it needs 1.50 ÷ 0.083 = 18 A. Both are under the 40 A our parts list gives for still air.
- **Source:** [DGUV FBHM-005](https://publikationen.dguv.de/widgets/pdf/download/article/4334), tables 1 to 3 (pp. 6–12, points 1.1 and 2.2 to 2.4). Moving test: IFA Report 4/2018e, 5.4.3 (p. 32). Our part values: [PARTS](../../../../independent/commercial/joint/outside/PARTS.md).
- **Type:** official guides; our figures are estimates from makers' data. **Confidence:** high for the guides, medium for our figures. **Affects:** [STOPBOARD](../../topics/STOPBOARD.md), [HOLDARM](../../topics/HOLDARM.md). More on testing is in [brakes](../brakes/detect.md).
- **The guide itself makes an exception.** It says the usual test rate for category 2, 100 tests per demand, is not needed for these axes. The price is that no PL can then be calculated the simple way.

### 8. What a safety function sheet should say

- **Claim:** the 2023 edition of ISO 13849-1 asks for each safety function: name, trigger, reaction, needed PL, allowed time, operating modes, interfaces, what happens after a fault, what happens when power is lost, how often it is needed, which function wins in a conflict, and when a restart is allowed. That is 12 entries. A thirteenth covers extra demands from a product standard, and none applies to us.
- **Gap in our pages:** three entries have no agreed value: allowed time, behaviour on power loss for a stepping robot, and which function wins. The last one is the stop button question.
- **Source:** [DGUV, Fourth edition of EN ISO 13849-1](https://publikationen.dguv.de/widgets/pdf/download/article/4894), pp. 2–3.
- **Type:** official summary. **Confidence:** high. **Affects:** [NEEDS](../../topics/NEEDS.md), [STOPBOARD](../../topics/STOPBOARD.md).

### 9. In the EU, building it for yourself does not clearly put you outside the law

- **Claim:** Regulation 2023/1230 applies from 20 January 2027. Its definition of a manufacturer includes anyone who makes machinery and "puts those products into service for its own use". The duties include a technical file with a risk assessment, a conformity check and the CE mark. For machinery not listed in Annex I the maker does that check alone, with no outside body.
- **The other side:** the law leaves out machinery specially made for research and used temporarily in laboratories. A non-professional who heavily modifies a machine for own use is not treated as its manufacturer. That exception is written for modifying, not for building.
- **We found no text that settles a hobby build.** A UK regulator's page (Northern Ireland, under the older rules) says people who build for their own use carry the maker's full duties.
- **Clauses that read like our own rules** (Annex III):

| Clause | What it asks | Where we stand, on paper |
|---|---|---|
| 1.2.1 | One fault in hardware or logic must not lead to danger | Partly. This is what the separate stop board is for |
| 1.2.4.3 | The emergency stop must create no extra risk, may trigger protective movements, and only backs up other measures | **Open** for a stepping robot |
| 1.2.6 | Losing power or the network must not cause danger, and no part may fall | Brakes help the joints. **The whole robot still falls** |
| 1.3.1 | Stable enough not to fall over, or anchored | **Not met** by any robot that must balance. An overhead support is an anchor |
| 1.3.9 | A stopped part must not drift dangerously | Needs the brake test |

- **Learned software:** machine-learning systems that ensure safety functions are in Annex I, part A. Every route allowed for part A involves an outside body.
- **Source:** [consolidated text, 2026-05-29](https://www.certifico.com/component/attachments/download/60146) (a copy; the official page is [EUR-Lex](https://eur-lex.europa.eu/eli/reg/2023/1230/eng)): Articles 2(2)(m), 3(18), 10, 18, 25 and 54, Annex I part A items 5 and 6, Annex III, Annex IV. [HSENI](https://www.hseni.gov.uk/node/1454).
- **Type:** legal text. **Confidence:** high for the words, low for how a court or authority would treat a hobby robot. **Affects:** [RECOMMENDATION](../../RECOMMENDATION.md), if boards or robots are ever sold or given away.

### 10. In the United States the rules we found are for workplaces

- **Claim:** OSHA says it has no standards specific to the robotics industry. It lists industry standards as guidance and says they are not OSHA rules.
- **Source:** [OSHA robotics standards page](https://www.osha.gov/robotics/standards).
- **Type:** regulator's statement. **Confidence:** high. We did not study product liability or state law. **Affects:** none.

### 11. For a walking robot, "power off" is not the safe state

- **Claim:** a 2026 paper calls this the fail-passive gap. The classic standards assume a machine is safe once its power is off. A walking robot then falls. Its safe state, standing in balance, depends on software nobody has certified.
- **Measured:** a Unitree G1 came to a balanced stop in 0.5–1.3 s after its safety link was broken, in every trial: four methods, three trials each.
- **Its limit:** if one foot is in the air, freezing at once is generally not possible. The robot must place the foot first. **Our simulation found the same** ([ROBOTSTOP](../../topics/ROBOTSTOP.md)).
- **Evidence against leaning on our boards:** the authors put the main protection outside the robot, with a light curtain and a laid-out work space. They treat the stop button as an extra. Only that outside part could be assessed with today's methods. A better stop board does not replace distance.
- **Source:** [Ding and others, arXiv 2608.02809](https://arxiv.org/pdf/2608.02809), sections IV, V-D, VII and VIII-A.
- **Type:** measured on one robot with 12 trials; the rest is argument. **Confidence:** medium. The version we read is a preprint. **Affects:** [ROBOTSTOP](../../topics/ROBOTSTOP.md), [STOPBOARD](../../topics/STOPBOARD.md).

### 12. Classic emergency stops must end with the power off

- **Claim:** under IEC 60204-1 an emergency stop is category 0 or 1. Power is always removed in the end, so a raised load needs a mechanical brake.
- **In practice:** a UR20 robot arm uses category 1 for its emergency stop and rates its safety functions PL d, category 3, each under 1.8 × 10⁻⁷ dangerous failures per hour. That arm is bolted down.
- **Source:** IFA Report 4/2018e, 5.4.2 (p. 32). [UR20 safety functions table](https://www.universal-robots.com/manuals/EN/HTML/SW10_12/Content/prod-usr-man/complianceUR20/safetyFunctionsAndinterfaces/safety_functions_table1.htm).
- **Type:** official guide; maker's specification. **Confidence:** high. **Affects:** [STOPBOARD](../../topics/STOPBOARD.md).

### 13. Our fault tree is not a PL calculation and must not be read as one

- **By hand:** our model gives 0.010 runaways in 500 hours for one joint with a watcher and reset lead. That is 2 × 10⁻⁵ per hour. Worked examples in the IFA report reach PL d at 5.5 × 10⁻⁷ and only PL c at 1.1 × 10⁻⁶. Our figure is about 36 times the first.
- **The two do not measure the same thing.** Ours includes wrong settings and operator mistakes, and 45 of its 53 inputs are judgement. PFH counts dangerous failures of the safety function itself.
- **Use:** nobody should quote our figure as a safety level, good or bad.
- **Source:** [FAULTTREE](../../topics/FAULTTREE.md), comparison table. IFA Report 4/2018e, worked examples in the circuit chapter.
- **Type:** our simulation against an official guide. **Confidence:** high that they differ, low for the ratio. **Affects:** [FAULTTREE](../../topics/FAULTTREE.md).

## Contradictions with our pages

| Page and line | It says | The source, or our other page, says |
|---|---|---|
| [STOPBOARD](../../topics/STOPBOARD.md) 40–41 and 49 | The stop button closes the brakes and resets every drive | [ROBOTSTOP](../../topics/ROBOTSTOP.md) 7: braking everything while stepping felled 45 of 76. EU Annex III 1.2.4.3: an emergency stop must not create extra risk. **ROBOTSTOP never mentions the button** |
| [STOPBOARD](../../topics/STOPBOARD.md) 255 | Test the brake at the largest load, 17.3 N·m, at every start | DGUV: 1.3 times the load, so 22.5 N·m, and again after 8 hours at the latest |
| [STOPBOARD](../../topics/STOPBOARD.md) 246–259 | The start test checks that the brake holds | IFA: also test stopping from motion, at least yearly |
| [ARCHITECTURE](../../ARCHITECTURE.md) 215 | Over people, closed option: a certified torque-off drive **and** a brake | DGUV table 3: a single holding brake is not suitable there, even when tested. It needs a second holding device, or a holding brake with safety-rated control and drives **plus** cover for power loss. The row's own warning that this is not enough is right |
| [FAULTTREE](../../topics/FAULTTREE.md), "Some of this is built in" | STO's real value is keeping a motor still while someone works on the robot | True against unexpected starts. IFA: STO does not hold a load, and can jerk once. DGUV: for repair work, prop the load and lock the main switch |
| [DISTURBANCE](../../topics/DISTURBANCE.md) 109 | ISO/TS 15066 is the guide for contact | Its content is now in ISO 10218-2:2025. We have not compared the numbers |

**No contradiction:** the rule that nobody may be within reach of a powered joint is stricter than the guides, and right for uncertified parts.

## What can be read legally and free

- **IFA and DGUV guides, in English.** The best free source we found. IFA Report 4/2018e covers drives. FBHM-005 covers raised loads. The 2023 overview covers ISO 13849-1. IFA Report 2/2017e covers ISO 13849 in 324 pages, but it was too large for our reader.
- **SISTEMA,** the same institute's calculation program, with step-by-step cookbooks. We read its page only.
- **EU law,** complete.
- **Previews.** The VDE preview of IEC 62368-1 shows the full scope clause. Shop pages show scope texts.
- **Harmonised standards may become free in the EU.** The top EU court annulled a refusal of access in 2024 (C-588/21 P). A Commission proposal of 2026-10-06, COM(2026) 780, would make such standards free to people in the EU. It is a proposal, not law. We found no working portal.
- **Avoid** copies on file-sharing sites. We used none.

## What remains unknown

- What the draft of ISO 25785-1 asks for when power is lost or the stop button is pressed.
- Whether the new ISO 13482 is out, and what it says about robots that balance.
- Whether an EU authority would treat a hobby robot at home as "put into service".
- Whether the contact limits changed between ISO/TS 15066 and ISO 10218-2:2025.
- Which rules cover the battery. We did not reach that.
- UL 3300, a North American standard for consumer and service robots, looks relevant. Its scope appeared only in search results, so it is unverified here.
- How other makers of legged robots justify their stop button. The [fall page](../fall/falling.md) has what the library found.

## Experiment cards

*Proposals only. No hardware step here is approved for use. Each needs the owner's written yes first.*

### Card 1. What should the stop button do on a stepping robot?

- **Question:** does a two-step button fell fewer robots than closing all brakes at once?
- **Why it matters:** the button will be pressed when something already looks wrong.
- **Method:** in the ROBOTSTOP simulation, press the button at random moments with no joint broken. Compare three rules. A: all brakes and resets at once, as STOPBOARD has it. B: foot down and stand, then brakes after a fixed time set by a separate timer chip. C: as B, but the robot computer ignores the button, so only the timer acts. Try 1, 1.5 and 2 s.
- **Expected by hand:** A near 45 of 76, or 59%. B near 2 of 76, or 3%, if the timer outlasts the settling. The G1 needed up to 1.3 s, so 1 s may be too short. C about as bad as A, only later.
- **Would change our minds:** B falls in more than 10% of cases, or the hands do more harm in the added time than the fall would. Then keep A and require the overhead support for all stepping.
- **Load:** heavy. **Priority:** high.

### Card 2. One sheet per safety function

- **Question:** can we fill in all the entries of finding 8 for our stop functions?
- **Why it matters:** blanks show undecided design, before any board is ordered.
- **Method:** on paper, for five functions: joint runaway stop, branch cut, stop button, brake hold, and prevention of an unexpected start.
- **Expected by hand:** 5 functions × 12 entries = 60. At least three blanks for the stop button: time, power loss and priority.
- **Would change our minds:** two functions that demand opposite actions at the same moment. We already know one pair: stop button and balance.
- **Load:** light. **Priority:** high.

### Card 3. Brake test at 1.3 times the load

- **Question:** can the drive load its own brake to 22.5 N·m at the joint without heating the motor or moving the arm?
- **Why it matters:** today's start test proves 17.3 N·m, with no margin.
- **Method:** on the bench joint, arm on its lower stop, nobody within reach. Close the brake, raise the motor torque slowly, hold, and watch both angle sensors.
- **Expected by hand:** 18 A without help from gravity, and no brake slip, since 1.50 N·m is well under 3.6 N·m. Gear friction will shift the current.
- **Would change our minds:** slip below 1.50 N·m at the motor, or a drive that cannot hold 18 A at standstill for the test time.
- **Load:** hardware. **Priority:** medium.

### Card 4. Does the brake still stop as well after many stops?

- **Question:** does the stopping distance grow while the static test still passes?
- **Why it matters:** the guides say it can, and our fault distances depend on the brake.
- **Method:** on the bench joint with a light load, brake from one fixed speed. Record the distance for the first stop and then after every 100 stops.
- **Expected by hand:** no number. We have no wear data for this brake, so any figure would be a guess.
- **Would change our minds:** a rise of more than 10% while the static test still passes. Then a yearly test is not enough.
- **Load:** hardware. **Priority:** medium.

## Sources we opened

| Source | What we read |
|---|---|
| [DGUV FBHM-005, 2021](https://publikationen.dguv.de/widgets/pdf/download/article/4334) | Full text |
| [IFA Report 4/2018e](https://www.dguv.de/medien/ifa/en/pub/rep/pdf/reports2018/report-gesamt.pdf) | Pages 13, 20, 27 and 30–35, and results of the worked examples |
| [DGUV, Fourth edition of EN ISO 13849-1](https://publikationen.dguv.de/widgets/pdf/download/article/4894) | The safety function list and the category 2 changes |
| [IFA page on ISO 13849](https://www.dguv.de/ifa/13849e) | List of free guides and tools |
| [EU Regulation 2023/1230, consolidated copy](https://www.certifico.com/component/attachments/download/60146) and [EUR-Lex](https://eur-lex.europa.eu/eli/reg/2023/1230/eng) | The articles and annex sections named in finding 9 |
| [IEC 62368-1:2023 preview](https://assets.vde-verlag.de/iec-normen/preview-pdf/info_iec62368-1%7Bed4.0.RLV%7Den.pdf) | Clause 1 |
| [AFNOR page on ISO 10218-1:2025](https://www.boutique.afnor.org/en-gb/standard/iso-1021812025/robotics-safety-requirements-part-1-industrial-robots/xs136276/440317) | Scope and exclusions |
| [arXiv 2602.17822](https://www.arxiv.org/pdf/2602.17822) | Scope, robot classes, needed levels, section 4.7 |
| [arXiv 2608.02809](https://arxiv.org/pdf/2608.02809) | Abstract, sections IV to IX, by text search and extracts |
| [ISS page on ISO 25785-1](https://iss.rs/en/project/show/iss:proj:112175) | Scope and status |
| [Fraunhofer IPA guide](https://www.ipa.fraunhofer.de/content/dam/ipa/Leitfaden_Safety_final.pdf) | Standards table, risks, summary, advice (German) |
| [i-SCOOP on ISO 25785-1](https://www.i-scoop.eu/iso-25785-1-explained-and-what-it-means-for-humanoid-robot-safety/) | Status and forecasts. Second hand |
| [UR20 manual page](https://www.universal-robots.com/manuals/EN/HTML/SW10_12/Content/prod-usr-man/complianceUR20/safetyFunctionsAndinterfaces/safety_functions_table1.htm) | Safety functions table |
| [OSHA standards page](https://www.osha.gov/robotics/standards) and [technical manual chapter](https://osha.gov/otm/section-4-safety-hazards/chapter-4) | Its statement on robot standards. In the manual, a search for gravity, brakes and stop categories found little |
| [HSENI page](https://www.hseni.gov.uk/node/1454) | The sentence on building for own use |
| [Judgment notice C-588/21 P](https://eur-lex.europa.eu/eli/C/2024/2900/oj/eng) and [COM(2026) 780](https://data.consilium.europa.eu/doc/document/ST-14141-2026-INIT/en/pdf) | The ruling's outcome. In the proposal, the passages on free access |

**Read through a page-reading tool, not word for word:** AFNOR, ISS, i-SCOOP, UR, OSHA and HSENI.

**Could not open:** ISO's own pages, the ANSI preview of ISO 10218-1, the Pilz lexicon and the UL 3300 shop page refused us. The IEEE humanoid study group report and the EU guide to the older directive could not be reached. IFA Report 2/2017e was too large.

**Not opened because they are paid:** the full text of ISO 10218, ISO 13482, ISO/TS 15066, ISO 13849-1, ISO 25785-1, IEC 61800-5-2 and IEC 60204-1. Every statement about them here is second hand, except their published scope texts.

**Search limit:** the shared web search allowance ran out during the work. Later checks used pages already found.
