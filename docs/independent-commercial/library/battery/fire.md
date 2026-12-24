# Battery fires: what our bench plan and robot should do

Written 2026-12-23. Reading only. Nothing was run, built or measured. Project numbers are simulation or estimates.

## The answer

**Our electrical protection does not cover the main fire. A fire starts inside one cell. The fuse, the contactor and the stop board all sit outside it.** Opening the contactor stops the robot. It does not stop a cell that is already heating itself.

*Thermal runaway* means a cell makes heat faster than it can lose it, until it vents gas and usually burns. *Propagation* means it heats the next cell until that one does the same. A *battery management system* (BMS) is the electronics inside a pack that watches the cells and disconnects them.

So protection has four layers, and we have planned only part of the first:

1. **Prevent:** a finished pack with cell-level monitoring, its own matched charger, and no full charge.
2. **Notice:** cell voltages and temperatures reported to the robot, and a smoke alarm in the room.
3. **Let one cell fail without losing the pack:** gaps, heat paths, vents.
4. **Let the pack burn without losing the room or a person:** where it is charged and stored, and what is around it.

**Keep the current rule: no lithium pack for the first steps.** The evidence supports it. **Fix one hole in it now:** our pages allow "a small sealed 12 V battery" for one test and never say *lead-acid*. A lithium battery can be sold to replace a sealed lead-acid one. One of only 60.7 Wh burned in an aircraft cabin ([finding 6](#6-a-small-12-v-lithium-battery-burned-in-a-cabin-cause-never-found)).

## What it would change in our design

### Bench plan

| Change | Why | Finding |
|---|---|---|
| Write "sealed **lead-acid**, not lithium" wherever we allow a small 12 V battery | The present wording lets a beginner buy a lithium one | 6 |
| When a pack is finally bought, buy a finished pack **and the charger sold with it**. Do not build one, and do not mix makers | Mixed purchases go with far more reported trouble | 2, 3 |
| Refuse a pack whose maker will not state in writing that it watches **every cell's voltage, the pack current and cell temperature, in charge and discharge** | The UK guidelines ask for exactly this, and tested packs often lacked it | 1, 3 |
| Charge off the robot, watched, on a non-burning surface, away from the only way out, with a smoke alarm in the room | Charging is a likely contributor, and visible smoke may leave only seconds | 1, 4, 8 |
| Be able to switch the charger off **from outside the room** | Guidance asks for it. Nobody should walk up to a smoking pack | 8 |
| **Do not stop watching when the charger stops** | Some test packs ran away after charging had ended | 1 |
| Give storage the same care as charging. Store part charged and out of the robot | Many fires start with no charger attached | 5, 8 |
| After a hard fall, a crash or water, take the pack out of use | Fire services advise it. Damage can show late | 5, 8 |
| Do not count on a fire bag | Some failed below their rated energy, and a cheap one failed at 375 Wh | 7 |
| If it smokes: leave, close the door, call the fire service. Do not carry it, and do not trust a fire that powder put out | Burning pieces flew more than 3 m. Three packs re-ignited about 2, 2.5 and 15 minutes after powder | 7, 12 |

### Robot

| Change | Why | Finding |
|---|---|---|
| **Give the robot computer a battery input.** The second reviews kept it out of the stop logic, because extra trips cause false stops. Two levels: *warning* (a cell too warm, or cells drifting apart) means finish the step, sit, close the brakes. *Alarm* (fast heating, gas or smoke) means get still within seconds, brakes on, contactor open. **How to do that in mid-step is open:** braking every joint at once felled 45 of 76 simulated robots ([ROBOTSTOP](../../topics/ROBOTSTOP.md)), so see card 2 | None of our main pages reads anything from the battery | 1, 4 |
| **On a smoke alarm, do not walk to a safe place** | In the fast tests gas lit 13 s after first smoke in the open, and within 10 s of sustained gas in a room | 4 |
| **Order: stop braking and close the brakes, then disconnect the battery** | With the battery gone, returned energy has only the clamp to go to | 10 |
| **Treat "the BMS disconnected itself" as a normal event and test it** | It is the same event as our "battery drops out" case, and it is most likely when a full pack is being braked into | 10 |
| Put the pack in its own bay with a gas path outward. Keep it away from brake wiring, stop boards and plastic covers. Make it quick to remove **when healthy** | Heat, gas and conducting debris come out of a failed cell. A plastic robot lid is reported as the first thing to burn at a robot warehouse | 6, 7, 9 |
| Ask the pack maker for a **one-cell runaway test** result | It is the only direct evidence that one bad cell stays one bad cell | 9 |
| Put the main fuse at the pack terminal. A BMS switch does not replace it | In development tests, BMS transistors are often damaged by the very short they open | 10 |

**Cost:** a bay, sensors, a data wire, and time beside the charger. We have not priced or weighed any of it.

**One more fire source is outside the cells:** a clamp transistor stuck on. See [clamp](clamp.md), finding 5.

**What this does not change:** drive choice, gear ratio or brakes. It adds a reason to stop charging at 75 to 80%, which [REGEN](../../topics/REGEN.md) already advises for braking energy.

## How big is the hazard?

The project has not chosen a capacity. By hand, taking 3.6 V as a typical cell average (an assumption):

- 9 cells × 3.6 V = 32.4 V, so **32.4 Wh for each Ah**.
- 10 Ah is 324 Wh. That is a little more than the 281 Wh scooter in the NIST fires, and about twice the largest single battery (154 Wh) in the FAA bag tests.
- 1 kWh ÷ 32.4 V = **31 Ah**. Exponent, an engineering consultancy, says UL 2743 and NFPA 855 treat 1 kWh as the mark of a large battery. We did not open either standard.

**Heat released is more than the stored electrical energy.** NASA slides give 61 and 70 kJ for two versions of a 3.35 Ah cell. At 3.6 V that cell stores 3.35 × 3.6 × 3600 = 43 kJ. So runaway gave roughly 1.4 to 1.6 times the electrical energy.

**Braking energy does not fill the pack.** REGEN's 42 J stop is 42 ÷ (324 × 3600) = 0.004% of a 10 Ah pack. The concern is voltage and current for a moment, not charge.

- PACKAGE's upper bound is 647 W from each heavy joint. Eight give 5.2 kW.
- That power cannot all enter the pack. The clamps start at 40.8 V, which limits the pack to about 67 to 100 A, depending on its assumed resistance ([REVIEW](REVIEW.md)).
- With four cells side by side that is 17 to 25 A each, for a few hundredths of a second. **We found no source that says whether such short pulses harm a cell.** Compare it with the chosen cell's charge limit ([cells](cells.md)).

## Findings

### 1. Tested packs often lacked the protection people assume

- **Claim:** Many BMS did not hold cells within the cell maker's current and temperature limits, even with the intended charger. Some packs had no temperature sensor. In abuse tests some protective parts overheated and failed, and several packs went into runaway. Some did so after charging had stopped, and overcharged cells may show nothing beforehand.
- **Value:** runaway usually starts at about 150 to 180 °C in one cell. No percentage of failing packs is given in the summary.
- **Also:** likelihood and severity rise with charge, and rise much more with overcharge. Once started, cooling almost never halts it. Better-built packs did prevent it.
- **Source:** WMG for the UK Office for Product Safety and Standards (OPSS), 2025, [executive summary and conclusions](https://www.gov.uk/government/publications/personal-light-electric-vehicle-plev-battery-safety-research/plev-battery-safety-research-executive-summary-and-conclusions).
- **Evidence:** measured, plus incident review. **Confidence:** high for the direction. We could not open the 361-page report, so test details are unread.
- **Affects:** `RECOMMENDATION.md`, `topics/PACKAGE.md`.

### 2. A mixed battery and charger goes with more trouble

- **Claim and value:** 41% of owners who bought a separate battery, and 48% who bought a separate charger, reported a safety incident. It was 10% among owners who bought neither separately. Some chargers in use were rated up to twice the battery's voltage.
- **Source:** same summary, quoting an OPSS survey of December 2023.
- **Evidence:** user report. It shows a link, not a cause: separate buyers may ride more or own older bikes. "Safety incident" is wider than fire. **Confidence:** medium.
- **Affects:** `topics/FIRSTJOINT.md`, `topics/PACKAGE.md`.

### 3. Free official requirements give us questions to ask a pack seller

- **Claim:** UK statutory guidelines for e-bike batteries ask for detection of individual cell voltage, pack current and cell temperature, in charge and discharge. The pack must act on over- or under-voltage of any cell, over-current, and over- or under-temperature. It must also prevent runaway when the wrong charger is connected. Heat, water, impact and vibration are covered too.
- **Source:** [OPSS guidelines](https://www.gov.uk/guidance/statutory-guidelines-on-lithium-ion-battery-safety-for-e-bikes), paragraphs 4.1 to 4.7.
- **Evidence:** official requirement for e-bikes in Great Britain. **It does not legally cover our robot.** It is written for makers, importers and distributors. We borrow it as questions to ask a seller. **Confidence:** high.
- **Affects:** `topics/PACKAGE.md`, battery row.

### 4. Visible smoke can leave ten seconds or six minutes, depending on what went wrong

- **Fast case, overcharge:** gas from an e-scooter battery lit 13 s after first visible smoke in the open, and within 10 s of sustained gas in a living room. In a closed bedroom, flashover (the whole room alight) came within 30 s of visible smoke. The battery was sold as 1.2 kWh. The fire peaked at about 1.1 to 1.6 MW. Runaway began 65 minutes to 1 hour 50 minutes into the overcharge.
- **Source:** FSRI (UL Research Institutes), [summary of a 2025 Fire Technology paper](https://fsri.org/research-update/journal-article-quantifies-fire-hazards-lithium-ion-battery-fires-caused-thermal), and [Firehouse article on the same tests](https://www.firehouse.com/home/article/53063930/at-the-core-what-firefighters-should-know-about-e-scooter-battery-fires).
- **Slow case, heating from outside:** packs of 360 Wh and 420 Wh smoked for **more than 6 minutes and for 5.5 minutes** before flames. Source: NIOSH, [suppression tests, 2023](https://stacks.cdc.gov/view/cdc/215648/cdc_215648_DS1.pdf), pages 385 to 387. Our 10 Ah example would be 324 Wh.
- **Smoke alarms:** NIST put a 281 Wh scooter battery into runaway in a small room ten times. **76% of alarm activations came before sustained flaming.** [Abstract](https://www.nist.gov/publications/smoke-production-and-detection-lithium-ion-battery-powered-e-scooter-fires-compartment). We could not open the paper, so the seconds gained are unknown to us.
- **Sound:** NIST also reports that a cell's safety valve broke about **two minutes** before the violent failure, and that a program picked out the sound 94% of the time in tests with 38 cells. It says early smoke may be too little for an ordinary alarm. [News page](https://nist.gov/news-events/news/2024/11/ai-can-hear-when-lithium-battery-about-catch-fire). This is research, not a product.
- **Meaning:** fit the alarm, but plan for the ten-second case. It buys time to leave, not to fix anything.
- **Evidence:** measured. **Confidence:** high for the range, low for any exact time on our pack.
- **Affects:** `topics/ROBOTSTOP.md`, `topics/STOPBOARD.md`.

### 5. Many fires start with no charger attached

- **Claim and value:** New York's fire department said nearly 60% of its lithium-ion battery fires in 2023 involved batteries that were **not** charging. [FDNY statement, August 2024](https://www.nyc.gov/site/fdny/news/Y82924/fdny-commissioner-robert-s-tucker-warns-continued-dangers-lithium-ion-batteries-following).
- **Second source:** the US consumer safety agency linked 31 fire reports to one e-bike battery range. Some happened in storage, with no charger attached. Water and debris raised the risk. [CPSC warning](https://www.cpsc.gov/Warnings/2026/CPSC-Warns-Consumers-to-Immediately-Stop-Using-Batteries-for-E-Bikes-from-Rad-Power-Bikes-Due-to-Fire-Hazard-Risk-of-Serious-Injury-or-Death). The company disputes it, says [a trade report](https://bicycleretailer.com/industry-news/2025/11/24/cpsc-warns-about-fire-hazard-rad-power-lithium-ion-batteries).
- **Limits:** batteries spend most of their life not charging, so this does not make charging safe per hour. By hand, if charging took 4 hours of 24 (our example, not data): 40% of fires in 17% of the time, against 60% in 83%. That is (0.40 ÷ 4) ÷ (0.60 ÷ 20) = 3.3 times riskier per hour.
- **Evidence:** official counts and reports. **Confidence:** medium. The FDNY page gives no method.
- **Affects:** our plans mention charging only. Storage needs rules too.

### 6. A small 12 V lithium battery burned in a cabin, cause never found

- **Claim:** a 12 V lithium iron phosphate battery, fitted in place of a sealed lead-acid one, caught fire in flight. **Switching the battery master off did not stop the smoke.** Seven of its eight cells burst.
- **Value:** 60.7 Wh, 0.85 kg, 1,338 hours in service. Its electronics balanced the cells but **could not disconnect** the battery on over- or under-voltage. In a later test flight with a lead-acid battery fitted, charging mostly ran at 14.2 to 14.4 V with spikes to 14.7 V, against a 14.6 V limit. Investigators thought overcharge unlikely.
- **Second case:** the same battery and aircraft type burned in Germany and the aircraft was destroyed. The aircraft maker went back to lead-acid.
- **Source:** UK AAIB, [G-CICF bulletin](https://assets.publishing.service.gov.uk/media/65d614c5188d77001103883a/Ikarus-C42-FB80-Bravo_G-CICF_04-24.pdf), pages 1 to 11, February 2024.
- **Meaning:** "iron phosphate is the safe kind" is not enough, "small" is not enough, and an off switch is not a fire control.
- **Evidence:** official investigation. **Confidence:** high for events, none for cause.
- **Affects:** `MEASURE.md`, `topics/FIRSTJOINT.md`.

### 7. Fire bags and lids are not a plan

- **Claim:** the US aviation agency tested products from five makers. Some contained the fire. Several struggled near 100 to 160 Wh.
- **Value:** both 100 Wh bags from one maker tore with a 96 Wh power bank inside. About two minutes after the second tore, an explosion threw debris several feet. Inside temperatures passed 1,300 °C. Burning pieces from an uncovered power bank flew more than 10 ft (3 m). Pads knocked flames down but did not stop heat reaching the next cell.
- **Source:** FAA technical report, [containment product tests](https://rosap.ntl.bts.gov/view/dot/79580/dot_79580_DS1.pdf), pages viii, 9, 16, 19 to 24. Batteries were at 100% charge.
- **At our likely size:** the German magazine c't put a full **375 Wh** e-bike battery in a 20-euro bag sold as fireproof. The bag burned about ten seconds after the first cell burst. [heise.de](https://heise.de/-9829542). One bag, one battery.
- **Meaning for the robot:** the FAA bags failed from gas pressure more than from flame. So a sealed battery bay is a bad idea too. It needs a vent.
- **Evidence:** measured. **Confidence:** high for cheap bags and near 100 Wh, low for the best products at our size, which nobody we found has tested.
- **Affects:** any future battery shopping list.

### 8. Official charging and storage rules agree on most points

| Rule | Source |
|---|---|
| A fire there must not block the way out. No other flammable things stored there. No extension leads | [OPSS premises guidance](https://www.gov.uk/government/publications/e-cycle-and-e-scooter-batteries-managing-fire-risk-for-premises/e-cycle-and-e-scooter-batteries-managing-fire-risk-for-premises) |
| Charging packs at least **45 cm** apart, unless fireproof separators are used | same |
| Smoke detection, and a marked power cut-off outside the charging room | same |
| Keep bulging, smelly, leaking or visibly damaged packs out of the building | same |
| Charge only while awake and present. Stop using a dropped or crashed battery | [Scottish Fire and Rescue Service](https://firescotland.gov.uk/at-home/e-bike-and-e-scooters) |
| Correct charger settings. Balance charge packs of two or more cells in series. Take the pack off the charger when done | [MIT guidance](https://ehs.mit.edu/wp-content/uploads/2019/09/Lithium_Battery_Safety_Guidance.pdf), page 5 |
| Store out of the device, at 60 to 70% charge, about 3.8 V a cell | same, page 6 |
| Never use the pack without its electronic management system | same, page 4 |

- For 9 cells, 9 × 3.8 V = **34.2 V in storage**.
- MIT blames its own incidents on long or unattended charging, wrong chargers, cheap copies and wiring shorts (page 2).
- **Evidence:** official and university guidance, mostly without test data. **Confidence:** medium.

**Watching is not a cure.** In a [2018 university alert](http://www.unsw.edu.au/content/dam/pdfs/planning-assurance/safety/alerts/2023-07-safety-alerts/2018-03-LiPo-Battery-Fire-A.pdf) a month-old prototype battery caught fire about **5 minutes** into its second charge, on a desk. So the surface and the surroundings must be right before the charger goes on.

### 9. One bad cell can be kept to one, but not by a gap alone

- **Claim:** NASA gives five rules: support the cell walls, space the cells and give heat a path, fuse parallel cells one by one, shield neighbours from the hot material thrown out, and stop flames leaving the case.
- **Value:** touching cells "nearly assures propagation". Even 4 mm of air with no other heat path left neighbours damaged. With 0.5 mm gaps in an aluminium block, one 3.5 Ah cell was set off in each of two tests and nothing spread. Neighbours peaked at 133 °C in the first and under 83 °C in the second. Over 60% of the heat left with the ejected material, which conducts electricity.
- **Source:** Darcy and others, NASA, 2018, [slides](https://ntrs.nasa.gov/citations/20180004170) 5 to 7, 10, 15, 19 to 21 and 25.
- **Limits:** two of the tests shown, one cell type and an expert team. NASA itself asks for at least three to six tests. **This is not a recipe for a home-built pack.**
- **Evidence:** measured. **Confidence:** high for the rules, low that a bought pack follows them.
- **Affects:** `topics/PACKAGE.md`: ask the seller, do not assume.

### 10. The pack's own disconnect has two side effects for us

- **It may break while doing its job.** A TI note says short-circuit tests often destroy the discharge transistor during pack development. Wiring inductance raises the voltage across it, and slow switching overheats it. [TI SLUAB39](https://www.ti.com/lit/pdf/sluab39), pages 1, 3 to 5, January 2026. A shorted transistor would leave only the fuse. Evidence: maker's application note. Confidence: high.
- **It removes the place where braking energy goes.** An example BMS stops charging above 8 A after 160 ms, and our clamp starts too late to prevent that ([cells](cells.md), finding 11). A long stop can therefore lose the battery before the clamp helps. The drive maker says most BMS sharply reduce charge current on a full pack, and counts a battery as protection only below about 75 to 80% charge (`independent/commercial/vendor/moteus/docs/guides/electrical-setup.md:106`). So the pack protects itself exactly when we lean on it. Evidence: maker's guide, plus our inference. Confidence: medium.
- **Affects:** `topics/REGEN.md`, `topics/STOPBOARD.md`. See [clamp](clamp.md) and [fuses](fuses.md).

### 11. Two real robot fires, and what is known

**RoboSimian, a NASA laboratory robot, 14 June 2016.**

- A spare battery was fitted and left charging while the team went to lunch. It ran away, and ordinary extinguishers did not put it out (search extracts of press reports).
- **Accounts of the cause differ.** [Engadget](https://www.engadget.com/2016-10-28-lithium-battery-failure-wipes-out-darpa-robot-at-nasa.html), which we opened, says engineers forgot to enable a power management system. Extracts of other reports say a damaged cell misled the monitoring. NASA's own safety message is no longer at its old address.
- **Lesson that holds either way:** the charger must be unable to run without a working BMS. A checklist step is too weak.
- Evidence: press reports of an official inquiry. Confidence: medium for events, low for cause.

**Andover robot warehouse, UK, February 2019.**

- The company said a fault with a battery charging unit on the robots' grid set a robot's plastic lid alight. It then removed the plastic covers and fitted local smoke detectors. [Trade report of its letter to investors](https://internetretailing.net/ocado-reveals-robot-battery-charger-caused-andover-warehouse-fire).
- About **60 minutes** passed between ignition and the first call. Automatic detection did not work, and staff switched the sprinklers off for about five minutes. The building was lost. [Trade report on the fire service's provisional findings](https://www.logisticsmatters.co.uk/product/ocado-fire-slow-response-and-sprinklers-switched-off-by-staff/). The fire service's own papers refused access.
- **Lesson:** late detection turned a robot fire into a building fire. Here the charger and the plastic failed first. We found no statement that a cell ran away first.
- Evidence: company statement and press on an official report. Confidence: medium.

A second fire at the same firm in 2021 followed a collision of three robots. **We found nothing that ties it to a battery**, so we do not count it.

### 12. Powder puts the flames out. Only water stopped the fire coming back

- **Value, pack size like ours:** on a 360 Wh pack, dry chemical put the flames out and the pack **re-ignited after 2.5 minutes**. On a 24 V 40 Ah pack (960 Wh) it re-ignited after **15 minutes**, violently. Water mist put them out in 65 s and 172 s with no return. NIOSH paper above, pages 387 to 392. A third pack, lithium iron phosphate, re-ignited after about 2 minutes (page 388).
- **Water needed:** 3.6 US gallons (13.6 L) a minute for 2 to 6 minutes. By hand that is **27 to 82 L**.
- **Value, small:** with five 18650 cells at 50% charge, 500 mL of water stopped the spread. Halon, CO2 and powder extinguishers did not. FAA [TC-13/53](https://www.fire.tc.faa.gov/pdf/TC-13-53.pdf), pages 5, 10 to 12.
- **Seen in a real laboratory:** a battery put out with an extinguisher started popping and burned again. [UC Santa Barbara lessons learned](https://www.ehs.ucsb.edu/sites/default/files/docs/ls/Lithium%20Battery%20Incident.pdf), page 1, 2024.
- **What official advice says:** the Scottish service says do not fight a lithium battery fire at all, get out and call. MIT section 7.5 lists powder, CO2 and foam, then water for cooling. **We choose to leave**, because the pack would hold hundreds of watt-hours. The danger of powder is that the fire looks finished.
- **Evidence:** measured, few repeats. **Confidence:** high that powder does not cool.
- **Affects:** any bench list that says "have an extinguisher". Ours names none today.

## Contradictions with our pages

| File and line | It says | The source says |
|---|---|---|
| `MEASURE.md:75` and `:127`, `topics/FIRSTJOINT.md:188` | Use "a small sealed 12 V battery", never "a bare lithium pack" | A sealed 12 V battery can itself be lithium (finding 6). No page says lead-acid. **Change the words** |
| The same lines, and `topics/REGEN.md:11` | The fire danger is a short: no current limit, wires melt | True but incomplete. Official reports centre on runaway inside a cell from overcharge, defects, heat or water (1, 5, 6). A fuse does not address those |
| `topics/STOPBOARD.md:58`, "Contactor loop" | Drops the whole battery | True for the motors only. The AAIB fire went on after the battery was switched off (6). Do not call the contactor a fire measure |
| `topics/STOPBOARD.md:246-261`, "Test at every start" | A long list | Nothing on the list reads the battery's cell voltages, temperature or fault state |
| `topics/STOPBOARD.md:232`, "diode back to the battery" | Returned energy still reaches the battery with the branch switch open | Good for the drives. But a stopped branch can still **charge** a battery that has just raised an alarm. Only the contactor ends that. An ideal diode at the pack, option B in [cells](cells.md), would end it too |
| `topics/PACKAGE.md:21` | 37.8 V full | Full charge is where fires are likelier and worse (1). REGEN's 75 to 80% limit should appear in this row |

**What agrees:** no lithium on the first bench, "do not buy it yet" (`RECOMMENDATION.md:74`), and charging with a charger made for the battery type (`topics/FIRSTJOINT.md`, rule 7).

## Evidence against our own advice here

- **The fear may be too large for a good pack.** MIT calls the fire risk of a correctly handled battery from a reputable maker very low. We found no fire rate per pack-year, so we cannot say how low.
- **Most of this is about e-bikes.** Over three quarters of London's e-bike incidents with a known type involved conversion kits (WMG summary). A quality pack is a different population.
- **Crash damage may matter less than we fear.** WMG found no clear evidence that mechanical damage caused severe real incidents in scooters and e-bikes. Search extracts report drones that burned at once after high-speed crashes. A falling robot is somewhere between.
- **The delayed fire after a knock is guidance, not data here.** MIT warns of fires hours or days after a fall of 12 inches (30 cm). It cites no test. We found no official report of that exact case.

## What remains unknown

- The capacity, cell and maker of our pack, so no fire load can be fixed.
- Whether any pack on sale at 8 or 9 cells publishes a one-cell runaway test.
- Whether its BMS reports cell data in time for a robot to use it.
- Whether short braking pulses above the charge limit harm cells.
- How early gas or heat sensing would warn on our pack. Search extracts gave from under a minute to over 15 minutes in different set-ups, and we did not open those papers.
- Whether a legged robot should sit or freeze when its battery fails. We found no published answer.
- Official cause reports for walking robots. One search found none for two well-known makers. That is a thin search.
- The rules that apply where the robot is built: insurance, tenancy, local fire code and shipping.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

**No card asks anyone to make a lithium cell fail.** That belongs in a specialist laboratory.

### Card 1. The battery disconnects itself while the robot brakes
- **Question:** does the clamp hold when the BMS opens at the worst moment, on a pack at its charge limit?
- **Why it matters:** the pack is likeliest to open exactly then.
- **Method:** in the existing whole-robot supply model, add a battery that refuses charge above a set cell voltage or current and later reconnects. Sweep the opening time.
- **Expected by hand:** the clamp switches on at 40.8 V. At 1.0 Ω it can take 42.3 V ÷ 1.0 Ω = 42.3 A, or 1.8 kW, for each branch. Two heavy joints return at most 2 × 647 = 1.3 kW. So about 42 V, as in PACKAGE.
- **Would change our minds:** above 47.8 V, or repeated opening and closing.
- **Load:** light to heavy. **Priority:** high.

### Card 2. Battery warning and alarm in the robot computer
- **Question:** which action leaves the robot safest: sit, freeze on the brakes, or cut everything?
- **Why it matters:** smoke may leave 10 s, and a fall can damage the pack.
- **Method:** in the walking model, raise the alarm at random moments. Compare falls, and the time until the battery carries no current.
- **Expected by hand:** sitting takes 1 to 3 s (a guess), inside 10 s. Cutting everything in mid-step will often fell it, as braking everything did for 45 of 76 in ROBOTSTOP.
- **Would change our minds:** sitting takes over 5 s, or falls as often as cutting.
- **Load:** heavy. **Priority:** medium.

### Card 3. Pack questionnaire
- **Question:** does any 8 or 9 cell pack on sale meet the list in finding 3 and publish a one-cell runaway test?
- **Why it matters:** if none does, the pack becomes a design problem, not a purchase.
- **Method:** read manuals and test summaries of at least ten packs. Record: cell-level voltage, temperature sensors, data output, charge current limit, behaviour on a wrong charger, fuse, matched charger.
- **Expected:** most state voltage protection, few state temperature sensing while discharging, almost none a runaway test. This is a guess from finding 1.
- **Would change our minds:** three or more meet everything.
- **Load:** light, reading only. **Priority:** high, before any battery is ordered.

### Card 4. Does the charger refuse without a BMS?
- **Question:** can the chosen charger deliver current when the BMS data link is unplugged?
- **Why it matters:** both accounts of the RoboSimian fire end with charging that nothing supervised.
- **Method:** first from the manuals. Later, with **no battery**, use a resistor load and a meter.
- **Expected by hand:** a safe pair gives 0 A.
- **Would change our minds:** any current at all. Then choose another pair.
- **Load:** hardware, no lithium. **Priority:** high once a pack is chosen.

## Sources

**Web pages opened.** They were read through a tool that summarises, so wording was not checked line by line.

- OPSS and WMG, battery research, executive summary: causes, BMS, chargers, propagation, survey.
- OPSS, [regulatory update](https://www.gov.uk/government/publications/personal-light-electric-vehicle-plev-battery-safety-research/opss-regulatory-activity-update-e-bikes-e-scooters-and-lithium-ion-batteries): almost 200 UK fires and 10 deaths in 2023.
- OPSS, statutory guidelines for e-bike batteries, paragraphs 4.1 to 4.7, and its guidance for premises.
- AAIB, [G-CICF summary](https://www.gov.uk/aaib-reports/aaib-investigation-to-ikarus-c42-fb80-bravo-g-cicf), and its [note on battery risks to investigators](https://www.gov.uk/government/publications/high-voltage-battery-systems-risk-to-accident-investigation-activities/high-voltage-battery-systems-risk-to-accident-investigation-activities): a damaged battery may react later, when disturbed.
- FSRI: summary of the e-scooter fire paper, its project page, and [a sprinkler study](https://fsri.org/research-update/journal-article-examines-impact-residential-fire-sprinklers-e-scooter-fires-caused): home sprinklers prevented flashover. Firehouse: the same tests with numbers.
- NIST: abstract of the smoke alarm paper, and the news page on valve sounds.
- FDNY, CPSC, Scottish Fire and Rescue Service, London Fire Brigade: statements and advice. London's page says many such fires start at home while charging.
- MIT, [battery safety web page](https://ehs.mit.edu/lab-research/lithium-ion-battery-safety/).
- Internet Retailing, Logistics Matters, Engadget, Bicycle Retailer, heise.de: press reports.
- Exponent, [robot readiness article](https://www.exponent.com/article/are-your-robots-ready-real-world): the 1 kWh remark.
- [A 2025 review of gas detection](https://www.frontiersin.org/articles/10.3389/fphy.2025.1615872/full), first two thirds: it favours gas sensing but gives no warning times to compare.

**PDFs opened as text:**

- AAIB G-CICF bulletin, all 11 pages.
- FAA containment report: all but parts of the sections on makers B and C.
- FAA TC-13/53: pages 1 to 7 and 9 to 15. The marks in its results table did not survive as text, so we used its written results.
- NIOSH suppression tests, all but the reference list.
- NASA 2018 slides, to slide 27.
- MIT guidance, pages 1 to 8.
- Michigan Tech, [battery guidelines](https://www.mtu.edu/ehs/policies/lithium-battery-guidelines-june09-2026.pdf), 2026. It repeats much of MIT's text, so it is not counted as a second source.
- University alerts from UNSW and UC Santa Barbara.
- TI SLUAB39, pages 1 to 6.

**Project files:** REGEN, SHORT, the MEASURE safety list, parts of FIRSTJOINT, STOPBOARD, PACKAGE, ARCHITECTURE and RECOMMENDATION, the moteus electrical guide, and parts of the neighbouring [cells](cells.md) and [clamp](clamp.md) pages.

**Could not open:** the full WMG report (too large for the tool), the NIST and FSRI papers, NASA's RoboSimian safety message, and Hampshire fire service's two reports. Web searching ran out part way, so later leads were not followed.
