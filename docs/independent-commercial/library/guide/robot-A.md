# Whole-robot design: the 10 strongest rules (collector A)

**Weight, heat and connectors deserve attention before control theory.** The best-supported advice is dull: hold a weight reserve, size motors for the longest hold, take all force off the plugs, and test on the real battery. One drive maker and three robot teams describe the connector problem, and four robot teams the heat problem.

*2026-12-23. I opened every source linked under "Evidence" unless it says otherwise. The moteus guide was read in our stored vendor copy, not online. Web pages were read through a summarising tool; the PDFs were read as text. The arithmetic marked "by hand" is mine. Project numbers are simulation or estimates; nothing of ours has been built.*

**How far to trust this.** Most sources are single robots, each described by its own builders. They show that a problem is real, not how often it happens. Where a number is one team's result, the rule says so.

**Words.** *Bus:* one shared cable that several drives talk on. *Regeneration:* a braking motor pushing energy back into the supply. *Precharge:* filling the drives' capacitors slowly through a resistor, to avoid a spark. *Strain relief:* a clamp that takes the pull on a cable, so the plug feels none. *Continuous torque:* what a motor can hold without overheating.

## At a glance

| # | Rule | Strength |
|---|---|---|
| 1 | Size every joint for its longest hold, by heat, not for its peak | Strong |
| 2 | No connector may carry force: clamp the cable on both sides of every moving joint | Strong |
| 3 | Keep a weight table from day one, with growth added per part and 15% spare on top | Strong for the method, medium for robots |
| 4 | Decide where braking energy goes before the first fast move | Strong |
| 5 | Prove one joint, then one limb, then the robot, each on the final battery and wiring | Medium to strong |
| 6 | Plan for a breakdown every few hours: any limb part swapped in under an hour | Medium to strong |
| 7 | Put 3 to 6 drives on a bus, and work out the update rate before drawing the wiring | Medium to strong |
| 8 | Beyond 3 drives, branch the power instead of chaining it, and always precharge | Medium |
| 9 | Check top speed at the sagged battery voltage, not the label voltage | Medium |
| 10 | Put the next kilogram near the body | Strong direction, no known limit |

## The rules

### 1. Size every joint for its longest hold, by heat, not for its peak

- **Why it works.** Heat in the winding grows with torque squared. A robot that stands, crouches or carries holds torque for minutes, while a peak lasts a fraction of a second.
- **Evidence.**
  - NASA's Valkyrie, balancing on one leg, heated its stance leg in under two minutes. The warning level was 75 °C. (Measured. [Jorgensen and others](https://arxiv.org/pdf/1902.00187), p. 7.)
  - Atlas forearm motors overheated and shut down at the DARPA Robotics Challenge. The team wrote that planning for heat could have avoided it. (User report. [Atkeson and others](http://chenggang-liu.com/publications/jfr-what.pdf), p. 4 of the PDF.)
  - ToddlerBot walked in place for at most 19 minutes without falling. Warming motors pushed it outside what its controller had learned. (Measured. [Paper](https://arxiv.org/html/2502.00893v4), section 5.)
  - A 25 kg quadruped **using moteus drives** overheated its knee driver. Bolting the knee actuator to the link as a heat path raised run time from 10 to 30 minutes. (Measured, one robot. [Singh and others](https://arxiv.org/pdf/2503.14255), p. 5.)
- **When it fails.** Jumping and landing legs can be limited by peak torque or gear strength instead. Check both.
- **Strength: strong.** Four separate robots.
- **Check in under an hour.** For each joint, write the worst hold in N·m and in seconds. Compare it with the continuous torque measured *in its real mounting*. By hand: a hold at 1.4 times continuous torque makes 1.4² = 1.96 times the heat.
- **Affects:** `topics/LEGRATIO.md`, `RECOMMENDATION.md` (crouch and shoulder heat). Our simulation already found this. The new part is the cheap cure: make the link the heatsink.

### 2. No connector may carry force: clamp the cable on both sides of every moving joint

- **Why it works.** A plug is an electrical part, not a mechanical one. If it wiggles, power drops out for an instant. The maker warns that such breaks cause voltage spikes that destroy drive parts.
- **Evidence.**
  - moteus documentation: the XT30 power plug is not rated for significant force when mated, and strain relief is needed wherever cables flex. (Maker's guidance. [Electrical setup](https://github.com/mjbots/moteus/blob/main/docs/guides/electrical-setup.md), "Power Connectorization"; read in our vendor copy.)
  - The same 25 kg moteus quadruped had early disconnections while walking. Strain reliefs cured them. (User report. [Singh and others](https://arxiv.org/pdf/2503.14255), pp. 3 and 5.)
  - A biped builder found an XT30 on an mjbots drive shaken loose by leg motion. ([Blog](https://lupusorina.github.io/blog/2024/connectors).) A drive also failed on that robot, but the author does not say the plug caused it.
  - Berkeley Humanoid runs its cables through the hollow centre of each joint, to reduce tearing. ([Paper](https://arxiv.org/html/2407.21781v1), section 3.3.)
- **When it fails.** Strain relief does not stop the wire itself from fatiguing. A clamp that forces a sharp bend beside the plug makes that worse.
- **Strength: strong.** One maker and three robots agree.
- **Check in under an hour.** Supply off: move each joint through its full travel by hand. No plug may move, and no cable may go tight.
- **Affects:** `topics/PACKAGE.md`, `library/wiring/`. Our models have no loose-plug fault on the power lead of a moving joint that I found in the pages I read.

### 3. Keep a weight table from day one, with growth added per part and 15% spare on top

- **Why it works.** Weight feeds itself. Heavier actuators need more ground force, and so more torque, and so heavier actuators.
- **Evidence.**
  - The MIT Cheetah actuator paper describes this loop and concludes that simply fitting larger motors is not viable. (Analysis. [Wensing and others](https://fab.cba.mit.edu/classes/865.18/motion/papers/mit-cheetah-actuator.pdf), p. 2.)
  - Across simulated bipeds, walking torque followed weight times leg length. (Simulation. [Oke and others](https://arxiv.org/pdf/2603.22560), abstract.)
  - NASA Goddard asks for spare mass of more than 15% early, more than 10% at preliminary design and more than 5% at critical design. **This comes on top of** a growth allowance added to each part. (Standard. [GSFC-STD-1000 Rev I](https://standards.nasa.gov/system/files/tmp/GSFC-STD-1000RevI_Approved_0.pdf), 2025, Table 1.06-1, p. 10.)
- **By hand, for us.** Our simulated robot was drawn at 30 kg and came to 43.5 kg with real parts. That is 45% growth. Holding torque rises about 1.45 times and winding heat about 1.45² = 2.1 times.
- **When it fails.** The percentages are for spacecraft. I found no published growth history for hobby or research robots. Our own 45% suggests 15% alone is far too little at the sketch stage.
- **Strength:** strong for the loop, medium for the numbers.
- **Check in under an hour.** List every part as *guessed*, *from a datasheet* or *weighed*. Include wires, screws, brakes and brackets. If more than half the weight is guessed, do not order motors.
- **Affects:** `topics/ROBOTPACK.md`, `topics/LEGRATIO.md`.

### 4. Decide where braking energy goes before the first fast move

- **Why it works.** A braking drive raises the supply voltage unless something absorbs the energy. A bench supply usually cannot, and a full battery may refuse.
- **Evidence.** All from the maker's [electrical setup guide](https://github.com/mjbots/moteus/blob/main/docs/guides/electrical-setup.md), "Regenerative braking safety":
  - Mild cases kill the communication chips on every drive on the bus. Severe cases can explode the power transistors.
  - A battery helps only if it is never charged above about 75 to 80%.
  - Without a battery that can always take charge, stay at 8 cells or fewer (33.6 V full).
  - An ordinary lab supply is named as the most dangerous source.
- **By hand.** Lowering 43.5 kg by 0.2 m frees 43.5 × 9.81 × 0.2 = 85 J, before losses. Capacitors of 4,000 µF rising from 37.8 V to 54 V absorb ½ × 0.004 × (54² − 37.8²) = 3.0 J. **Capacitors alone are not a plan.**
- **When it fails.** Slow joints with high friction may return almost nothing. Measure before adding parts.
- **Strength: strong** for the physics. The 8-cell and 80% figures are one maker's advice.
- **Check in under an hour.** List each source you will use (bench supply, full battery, battery cut off by its own protection). Beside each, write what absorbs the energy. A blank is a fault.
- **Affects:** `RECOMMENDATION.md`: our 9 cells reach 37.8 V, above the advised limit. The page already says so. The 80% charge limit deserves the same place.

### 5. Prove one joint, then one limb, then the robot, each on the final battery and wiring

- **Why it works.** Each step adds a few new unknowns, so a fault has few places to hide. Changing the supply late adds an unknown at the worst time.
- **Evidence.**
  - At the DARPA challenge, one team had to change settings that had long been stable. They suspected the cause was running on a battery for the first time. (User report, and the cause is their guess. [Atkeson and others](http://chenggang-liu.com/publications/jfr-what.pdf), p. 2 of the PDF.)
  - Solo's builders reported a two-joint leg first and then the quadruped, from the same modules. ([Grimminger and others](https://arxiv.org/pdf/1910.00093), section III.)
  - A 2026 control paper tested one loaded servo, then a 7-joint arm, then a wheeled-legged robot and a humanoid. ([Abstract](https://arxiv.org/abs/2607.02205) only.)
  - NASA Goddard makes "test as you fly" a rule and requires a written reason for each exception. ([Rev G](https://standards.nasa.gov/sites/default/files/standards/GSFC/G/0/GSFC-STD-1000Revg_signature.pdf), rule 1.09, p. 17.)
- **When it fails.** A current-limited bench supply is still right for first power-up. Move to the battery as a planned step, after rule 4 is answered.
- **Strength:** medium to strong. Widely practised, but nobody I found has compared it with another order.
- **Check in under an hour.** Write the differences between today's bench and the final robot: supply, cable length, bus load, mounting, temperature. Each line needs a test or a reason.
- **Affects:** `COMMISSIONING.md`, and steps 2 to 6 in `RECOMMENDATION.md`.

### 6. Plan for a breakdown every few hours: any limb part swapped in under an hour

- **Why it works.** A robot has many parts in series, and any one can stop it. Failure rates add. By hand: if each of 24 joints failed once per 1,000 hours, the robot would fail about every 1,000 / 24 = 42 hours. (The 1,000 is only an example.)
- **Evidence.**
  - Ground robots in the field averaged 6 to 20 hours between failures. About two thirds of the failures in two of the studies could be repaired in the field. (Measured on older unmanned ground vehicles. [Carlson thesis](https://digitalcommons.usf.edu/etd/980), abstract only.)
  - One Atlas ran hours, or at most days, between failures. Its team could not repair it, so they often ran it with parts not working. ([Atkeson and others](http://chenggang-liu.com/publications/jfr-what.pdf), p. 3 of the PDF.)
  - ToddlerBot survived up to 7 falls before breaking. Repair took 21 minutes of printing and 14 of assembly, 35 in all. ([Paper](https://arxiv.org/html/2502.00893v4), section 5.) It weighs only 3.4 kg.
  - The counterexample: Berkeley Humanoid (16 kg) logged 38 falls and only two hardware failures. The cause was loose screws and glue. ([Paper](https://arxiv.org/html/2407.21781v1), section 5.3.)
- **When it fails.** Quick-release joints add weight and can come loose themselves. The one-hour target is my judgement, not a published number.
- **Strength:** medium to strong for the failure rate, medium for the target.
- **Check in under an hour.** Time yourself replacing one actuator, including the angle reset. Then paint-mark every screw and look again after the first runs.
- **Affects:** `RECOMMENDATION.md` (whole-robot cost): spares for each joint type belong in the parts list.

### 7. Put 3 to 6 drives on a bus, and work out the update rate before drawing the wiring

- **Why it works.** Drives on one bus take turns, so the rate per drive falls roughly in proportion to their number.
- **Evidence.**
  - AGILOped has two 1 Mbit/s buses with five motors each. The limit is about 4,000 exchanges a second, so 4,000 / 5 = 800 Hz per motor. ([Paper](https://arxiv.org/html/2509.09364v1), section IV-B.)
  - The 25 kg moteus quadruped uses four buses with three drives each. ([Singh and others](https://arxiv.org/pdf/2503.14255), p. 5.)
  - The moteus maker measured 1 to 6 drives per bus. One drive reached about 2,200 Hz through a pi3hat and 800 Hz through a USB adapter. He says to divide such figures by 2 or more for real use. ([Post](https://blog-575.pages.dev/2024/05/16/optimizing-moteus-command-rate).) The values for 6 drives are only in a chart I could not read: **unverified**.
- **When it fails.** If the drive closes the fast loop itself, 10 to 100 Hz is often enough, by the same post, and more drives can share. One broken bus also loses every joint on it, which argues for one bus per limb.
- **Strength:** medium to strong.
- **Check in under an hour.** Count messages per cycle, multiply by the time of one, and halve the resulting rate. Then set what a drive does when messages stop. AGILOped's motors stop after 100 ms of silence.
- **Affects:** `topics/ROBOTPACK.md`. Our plan of one six-drive bus per limb is at the edge of what the maker measured.

### 8. Beyond 3 drives, branch the power instead of chaining it, and always precharge

- **Why it works.** In a chain, the first plug carries everybody's current, and one poor contact disturbs every drive after it. Plugging in live makes a very large current surge into the empty capacitors.
- **Evidence.**
  - moteus documentation advises spliced branches for chains of more than 3 units, and never hot-plugging an XT30. (Maker's guidance. [Electrical setup](https://github.com/mjbots/moteus/blob/main/docs/guides/electrical-setup.md), "Long daisy chains" and "Inrush current management".)
  - The maker's own power switches precharge at most 4,000 µF in total. (Maker's specification. [power_dist](https://github.com/mjbots/power_dist).)
- **When it fails.** The 25 kg quadruped above does use a daisy chain, with three drives per leg. That fits the limit of 3.
- **Strength:** medium. Clear physics, but the number 3 comes from one maker.
- **Check in under an hour.** Add up the capacitance of every drive behind one switch and compare it with the switch's limit. I did not find the capacitance of the moteus boards in the maker's hardware page: read it from the board files.
- **Affects:** `topics/STOPBOARD.md`. Every reconnection by a branch switch is a precharge event.

### 9. Check top speed at the sagged battery voltage, not the label voltage

- **Why it works.** A motor's top speed follows its supply voltage. Hard moves pull the voltage down exactly when speed is needed.
- **Evidence.** The MIT Humanoid team saw real robots fall short of simulation for this reason. They added battery droop to every simulation step. ([Chignoli and others](https://arxiv.org/pdf/2104.09025), p. 3, equation 5.)
- **The formula.** V = ½ × (V₀ + √(V₀² − 4PR)). V₀ is the resting voltage, P the total power drawn, and R the battery and wiring resistance.
- **By hand.** Nearly empty 9-cell pack, 26.1 V, giving 2,000 W. With 20 mΩ: √(681 − 160) = 22.8, so V = 24.5 V. With 70 mΩ: √(681 − 560) = 11.0, so V = 18.6 V. Same battery label, 24% less speed.
- **When it fails.** It ignores the slower voltage loss over seconds, and cold cells. Both make things worse.
- **Strength:** medium. Sound physics, one robot paper opened.
- **Check in under an hour.** Put the worst total power and the lowest resting voltage into the formula. If the term under the root is negative, the battery cannot deliver that power at all.
- **Affects:** `library/battery/REPORT.md`, which already limits battery and wiring to about 20 mΩ for two heavy joints.

### 10. Put the next kilogram near the body

- **Why it works.** Weight far down a limb must be swung on every step, and it loads every joint above it. Simple balance controllers also assume that the limbs weigh little.
- **Evidence.**
  - MIT Humanoid: 22.5% of 21 kg is in the legs and 1.9% in the arms. (Design values. [Paper](https://arxiv.org/pdf/2104.09025), p. 2.)
  - The 25 kg quadruped: 1.5 kg per leg. By hand, 4 × 1.5 / 25 = 24%. ([Paper](https://arxiv.org/pdf/2503.14255), p. 5.)
  - AGILOped works with far heavier legs: 3.51 kg each. By hand, 2 × 3.51 / 14.5 = 48%. ([Paper](https://arxiv.org/html/2509.09364v1), section III-B.)
- **When it fails.** The teams count "leg" differently, so do not compare the percentages closely. The Tello leg authors say it is hard to draw a line for how much is enough. ([Paper](https://ar5iv.labs.arxiv.org/html/2203.00644), section III.) Moving motors inward also adds belts or rods, with their own play and stretch.
- **Strength:** strong for the direction. **No limit is established**, so do not quote 25% as a rule.
- **Check in under an hour.** For each limb, add up mass × distance from the hip or shoulder, squared. Move the largest term first.
- **Affects:** `topics/ROBOTPACK.md`, which estimates 1.2 to 1.5 kg·m² at our hip.

## Rules I rejected, and why

| Rule | Why it is out |
|---|---|
| "Keep 25 to 30% mass margin" | Out of date as usually quoted. Goddard's 2016 Rev G said more than 25%. The 2025 Rev I says more than 15%, but adds growth per part first and divides by a different mass. Rule 3 uses the new form |
| "Use one actuator type everywhere" | The sources disagree. Solo uses one module for 8 joints, Berkeley Humanoid Lite two types for 22, Berkeley Humanoid four types for 12, and Sprout sizes each joint. Fewer types mean fewer spares, but more weight. Two or three sizes looks sensible, on weak evidence |
| "Motors should be 40% of robot weight" | A [design paper](https://arxiv.org/html/2307.11573) says motors *may take up to* 40%, citing another paper I did not open. It is an observation, not a target |
| "Use a safety factor of 2 on torque" | Found only in hobby tutorials, in search summaries. It hides which risk it covers. Rules 1 and 3 replace it |
| "Double the size, eight times the torque" | Too tidy. The scaling survey finds exponents of about 3 or 4 depending on how weight grows, and its robots scatter widely |
| "EtherCAT is needed for a legged robot" | Berkeley Humanoid chose it for bandwidth. Several robots here walk on CAN, one of them at 250 Hz |
| "Swap batteries live using two diodes" | AGILOped does it. Its paper does not discuss braking energy. Diodes can block the way back into the battery, so this needs its own study first |
| "Cables are the number one cause of robot failure" | Widely repeated, mostly by cable sellers. I found no failure counts that support the ranking |

## What nobody seems to have published

- **Weight growth of a research robot,** from first sketch to finished machine. Searched: mass growth, margin, sizing loop, legged and humanoid design papers.
- **Failure counts by part** for modern electric legged robots. Searched: mean time between failures, cable failure, lessons learned, maintenance. The best figures are from 2005 or earlier.
- **A legged-robot report of drives destroyed by braking energy** after a battery cut-off. The warning comes from drive makers.

These come from about 20 general web searches in one short session, not a full literature review.

## Two experiment cards

**A. Weight sensitivity.** *Question:* how much does each extra kilogram cost in crouch time? *Why:* it decides whether cutting weight beats buying a bigger motor. *Method:* run the half-crouch at 30, 35, 40 and 43.5 kg with nothing else changed. *By hand:* heat follows weight squared, so 35 kg makes (35 / 43.5)² = 65% of the heat. *Would change our minds:* heat falling much less than that, which would mean friction or posture dominates. *Load:* light. *Priority:* high.

**B. The link as a heatsink.** *Question:* how much longer does our knee last if the drive and motor are bolted to an aluminium link? *Why:* one team went from 10 to 30 minutes with this. *Method:* repeat the heat model with a lower resistance to air, then test one bench joint with and without the link, watching from outside its reach. *By hand:* with steady heating, halving the resistance to air halves the final temperature rise. *Would change our minds:* less than 20% longer, meaning the bottleneck is inside the motor. *Load:* light in simulation, then hardware. *Priority:* high.

## Sources that would not open

The original MIT Cheetah efficiency paper, the Cheetah 3 paper and the Mini Cheetah actuator thesis (server refused), the full Carlson and Murphy paper, and the LLAMA quadruped lessons-learned paper (only its abstract was found, in search results). LLAMA is the best next read. I used nothing from any of these except the Carlson thesis abstract, as marked.
