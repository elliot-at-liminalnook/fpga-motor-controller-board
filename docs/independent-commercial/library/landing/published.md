# How published legged robots and exoskeletons survive losing power while landing

> **Status after the reviews.** [SECOND.md](SECOND.md) and [REPORT.md](REPORT.md) win where this page differs. Fallen: delaying the brake, the stiffer clutched spring as a change, and the 870 N first hit of a locked leg.

**Nobody we found has published a measured landing of a robot leg like ours whose drive died on the way down.** One 220 g robot was dropped with motor torque off, pass or fail only ([arXiv 2508.01149](https://arxiv.org/pdf/2508.01149), table III). The pieces are published separately: passive springs and dampers that catch a dropped leg, shorted windings that slow a dying joint, brakes that lock an exoskeleton knee, and whole robots that fall and survive because of padding.

**The published practice agrees with our main advice, with two corrections.**

1. **Agrees: do not count on a brake to catch a landing leg.** The three exoskeleton sources with knee brakes lock the knee to keep a standing or slowly walking person up. None claims that it absorbs a landing.
2. **Agrees: shorted windings slow a fall, they do not stop it.** Boston Dynamics and ReWalk patented this, and Kawasaki a weaker form. None of the parts we read gives a measured landing.
3. **Agrees: a passive part at the leg works.** Spring and damper legs were measured on small legs at about our landing speeds. The spring-only catch rests mainly on a simulation (finding 1).
4. **Correction: our page judged springs on too weak a spring.** The one it scored cannot hold the energy of a 1.8 m/s landing. A strong enough one can, but then the motor cannot fold the leg in the air without a clutch.
5. **Correction: our always-on damper is too perfect.** One small bought hydraulic damper needed about 24 ms to build its force. Ours acts at once.
6. **Withdrawn: "a locked leg is 1.7 times worse than a limp one".** Our brake slips before it can hold the 870 N of the hand sum. Stored landings with the brake ordered in flight peak at 703 N. A maker's patent does warn about falling with locked joints.

Numbers marked "hand" are our arithmetic. Project numbers are simulations or estimates. Nothing here was built or measured by us.

## Words

- **Parallel spring:** a spring that works beside the motor, so it carries load even when the motor is dead.
- **Series spring:** a spring between motor and leg. It softens hits, but it needs the motor side to hold still.
- **Reflected inertia:** how heavy the spinning rotor feels at the leg. It grows with the square of the gear ratio.
- **Dynamic braking:** the turning motor works as a generator, and its own current slows it. Shorting the windings is the strongest simple form.
- **Body weights (BW):** force divided by the weight carried. It lets us compare small and large legs roughly.
- **MR damper:** a damper whose fluid stiffens when current flows through a coil.
- **Category 0 and category 1 stop:** power off at once, or come to a controlled stop first and then switch off.

## Which published method does what

| Method | Who | Works with no power? | Evidence of a landing | Main limit |
|---|---|---|---|---|
| Parallel knee spring | Small Solo-type leg | Yes | Simulated; hardware drops with the hip motor powered | Bounces. Must be overpowered to fold the leg |
| Spring that engages only in stance | BirdBot | Yes, during stance | Walking measured, no drop test found | Special leg geometry |
| Spring and oil damper | Mo and others | Yes | **Measured**, 0.41 kg | Higher early peak, 24 ms build-up |
| MR damper and springs | Christie and others | Only the springs | **Measured**, up to 4.6 kg | Damping needs current |
| Shorted windings | Boston Dynamics, ReWalk | Yes, from stored charge or normally-on switches | None found | Cannot hold weight |
| Weakened dynamic braking | Kawasaki | Partly unclear | None found | Lets the robot sink on purpose |
| Normally locked knee brake | Indego, Vanderbilt, Ekso | Yes | None found | Holds, not shown to catch |
| Slipping clutch in the gear | Boston Dynamics, Agility | Yes | None found | Limits the hit, does not support |
| Padding on the outside | EngineAI PM01 tests | Yes | **Measured whole-robot falls**, including power loss | Protects the fall, not the leg travel |
| Controlled stop before power-off | Spot, Digit | **No**, needs power | Maker's description | Useless if the supply itself dies |

**We found no published leg with an end-of-travel rubber block that was tested after a power loss.** Our 46 mm block is sensible engineering, but it has no published twin.

## What it would change in our design

1. **Keep the end block as the first choice.** It needs no signal, no power and no working gear, and nothing we read speaks against that.
2. **Fallen: test a stiffer knee spring with a clutch.** It rests on a hand sum. See findings 1 to 3 and card 1.
3. **Give the damper model a build-up time.** See finding 4 and card 2.
4. **Fallen: delay the brake until the leg is at rest.** Keep "brake at once". A 300 ms delay passed our stillness score on 48 of 48 machines with torque lost, but on 28 of 48 with a wrong-way motor.
5. **Add a stop in the other direction.** In a published simulation, a passive leg bounced, its knee bent backwards and it landed with no spring behind it.
6. **Never cut a walking robot's supply on a suspicion.** A public Digit fall was blamed on a safety system that switched off healthy power electronics. Agility later described a stop that keeps the actuators powered until the robot has stopped safely.
7. **Compare the block's force with the gear's rating.** Two robot makers patented slipping clutches because impacts can exceed the gear's strength.
8. **Do not choose a damper that needs current.** Without it, a published leg took 1.6 times the peak force in one loaded case.

## Findings

### Springs and dampers that work without a motor

**1. A dropped leg can be caught by its knee spring alone.**
- Value, simulation (section 3.2): a modified Solo leg, 0.6 kg, two 0.16 m segments, dropped with the hip at 42.5 cm. The knee spring had 1.67 N·m/rad. The fully passive case settled after 0.35 s at 33 cm.
- By hand: the foot fell about 0.425 − 0.32 = 0.105 m, so it landed at √(2 × 9.81 × 0.105) = 1.4 m/s. This assumes an almost straight leg.
- Source: according to PubMed, "Hybrid Parallel Compliance Allows Robots to Operate With Sensorimotor Delays and Low Control Frequencies", 2021, sections 2.3, 3.2 and 3.4, [DOI](https://doi.org/10.3389/frobt.2021.645748).
- Hardware: drops at four spring shares, one of them spring only. The text gives neither the leg's weight nor the drop height there, and does not state the spring-only result separately. The 6 % in the paper is the authors' threshold for good agreement.
- Type: authors' simulation, with hardware tests.
- Confidence: medium for that leg, low for ours. It is 13 times lighter than our 8 kg case. A powered motor still steered its hip.
- Affects: topics/LANDCATCH.md.

**2. A passive leg can bounce into a pose where its spring no longer helps.**
- Value: a simulated 2 kg quadruped with passive knees landed well from 0.7 m. From 1.0 m its knees bent the wrong way after the first bounce, and it failed.
- Source: same paper, section 3.3, table 1, cases 1 and 2.
- Type: simulation by the authors.
- Confidence: medium. The mechanism is plain, the heights are theirs only.
- Affects: topics/LANDCATCH.md. Our leg moves in a straight line and cannot show this.

**3. A permanent knee spring is expensive in the air. A clutched one is not.**
- Value: BirdBot's knee motor needed a peak of 0.31 ± 0.03 N·m to fold the leg. The authors' model of a permanently engaged spring needed 3.7 N·m.
- Source: Badri-Spröwitz and others, "BirdBot", Science Robotics 7, eabg4055 (2022), figure 6E and its text, [DOI](https://doi.org/10.1126/scirobotics.abg4055).
- Type: 0.31 N·m measured, 3.7 N·m modelled.
- Confidence: high for BirdBot, low for transfer to a leg without its bird-like tendons.
- Affects: topics/LANDCATCH.md, walking cost table.

**4. A spring alone gives most of the energy back. A matched damper takes most of it out.**
- Value: 0.408 kg leg, no motor, 14 cm drop, 560 mJ at the start. By hand that is 1.66 m/s.

| Knee fitted with | Lost per drop | Share of 560 mJ (hand) |
|---|---:|---:|
| Spring only | 91 mJ | 16 % |
| Spring and small hydraulic damper | 150 mJ | 27 % |
| Spring and larger hydraulic damper | 401 mJ | 72 % |

- At one opening the larger damper reached a peak ground force of 6.3 BW, almost twice the spring-only case. It stopped the leg without a rebound at other openings, and the paper does not show that data.
- The small damper needed about 24 ms to build its internal flow when tested alone at 0.6 to 0.9 m/s.
- Source: according to PubMed Central, Mo, Izzi, Haeufle and Badri-Spröwitz, 2020, table 4, sections 4.1 to 4.4 and figure 11, [DOI](https://doi.org/10.3389/frobt.2020.00110).
- Type: measured.
- Confidence: high for the test, low for scaling. The paper says 60 % for the larger damper's own share, but its table gives 300 / 560 = 54 %.
- Affects: topics/LANDCATCH.md damper rows, docs/rev-e/RACK-STOP.md.

**5. A damper that needs current loses its help when power goes.**
- Value: 4.60 kg falling, 300 mm drop, 2.43 m/s by hand. Peak force was 151 N with 3 A in the coil and 241 N with none, 1.6 times as much.
- Counter-evidence: at 2.65 kg the unpowered damper was the best of the fixed settings. The loss depends on the load.
- Also: over all drops of 100 to 600 mm with 4.60 kg, a rigid leg gave 206 to 404 N and the controlled leg 108 to 360 N.
- Source: Christie and others, Machines 2023, 11(2), 236, impact force results, [paper](https://www.mdpi.com/2075-1702/11/2/236).
- Type: measured with two load cells.
- Confidence: high for this leg.
- Affects: topics/LANDCATCH.md, "Parts one can buy", where a current-controlled damper was left unjudged.

**6. Softer joints lower the peak, but not by an order of magnitude.**
- Value: a tensegrity leg dropped from 20 cm had a peak body acceleration of 22.43 m/s² at its stiffest setting and 14.65 m/s² at its softest, 34.7 % less.
- Value: a small leg with series springs, dropped 70 mm, drew about 600 mA at the knee instead of 850 mA with the springs blocked, about 30 % less.
- Sources: [arXiv 2504.19685](https://arxiv.org/pdf/2504.19685), section "Shock mitigation after drop"; [arXiv 2409.15791](https://arxiv.org/pdf/2409.15791), section IV-B.
- Type: measured. **Both legs had powered motors,** so neither shows a power loss.
- Confidence: medium. Current is only a stand-in for load.
- Affects: topics/LANDCATCH.md, stiff foot rows.

### The first hit

**7. The rotor's weight behind the gear sets the first hit, before any catch can act.**
- Value: for an unactuated leg the first force peak is the landing speed times √(contact stiffness × effective mass at the foot), plus a small gravity term.
- Value: the MIT Cheetah joint, 5.8:1, has 0.0102 kg·m² of reflected inertia. The HUBO Plus model, 160:1, has 0.0852 kg·m². Cheetah kept 90 % of the impact softening of an ideal spring-isolated version, HUBO 52 %.
- Source: Wensing and others, "Proprioceptive Actuator Design in the MIT Cheetah", equations 12 and 13 and the comparison with StarlETH and HUBO, [open copy](https://fab.cba.mit.edu/classes/865.18/motion/papers/mit-cheetah-actuator.pdf).
- Type: calculated by the authors.
- By hand for us: rotor 5.33 × 10⁻⁴ kg·m² (our estimate) × 12² = 0.077 kg·m² for the landing leg, and × 15² = 0.120 kg·m² for the virtual joint. **That is 7.5 and 12 times the Cheetah joint.** Robot size differs, so this is a warning and not a ranking.
- Confidence: high for the method, medium for our figure because the rotor is not published.
- Affects: topics/LANDCATCH.md, topics/LEGRATIO.md.

**8. Withdrawn as a force prediction: a locked leg takes a harder first hit than a limp one.**
- The sum below assumes a brake that never slips. Ours slips at about 340 to 600 N at the foot ([REVIEW.md](REVIEW.md), correction 1).
- By hand, using finding 7 on our leg with its 28 kN/m foot spring, 8 kg body and 0.35 kg foot, without damping, floor give or gravity:

| Step | Limp leg | Locked leg |
|---|---:|---:|
| Rotor felt at the foot | 5.33 × 10⁻⁴ × (12 / 0.14)² = 3.92 kg | not needed |
| Effective mass | 0.35 + 8 × 3.92 / 11.92 = 2.98 kg | 8 + 0.35 = 8.35 kg |
| √(28,000 × mass) | 289 N·s/m | 484 N·s/m |
| First peak at 1.2 m/s | 347 N | 580 N |
| First peak at 1.8 m/s | 520 N | 870 N |
| Foot spring squeezed at 1.8 m/s | 18.6 mm | 31 mm, more than its 22 mm |

- Type: estimate. The foot's damper would add force at first contact, and a soft floor would lower it.
- Confidence: low. Stored runs give 1.0 to 1.2 times a limp leg's ground force, and 1.4 times that of tied windings.
- Affects: topics/LANDCATCH.md, topics/ROBOTSTOP.md.

### What makers do when power goes

**9. Boston Dynamics patented shorting the windings when a robot loses power.**
- Value: a charge store closes the switches without the main supply, and no brake is needed. One version has the motor at rest after 2 to 6 s. A simulated small motor made at most 0.168 N·m at 202 rad/s.
- Source: [US 11,938,628 B2](https://patents.google.com/patent/US11938628B2/en), description, with figures 4 and 5.
- Type: vendor claim and simulation. The text we read reports no landing test, and does not say that Spot or Atlas uses it.
- Confidence: high that it was patented, low that it is fitted.
- Affects: topics/LANDCATCH.md, "Tying without power". The sibling page shorting.md covers the electrical side.

**10. ReWalk patented the same idea to let an exoskeleton wearer sink slowly.**
- Value: a normally closed, low-resistance path across the motor. Pulsing the switch sets the speed. The patent also asks for a self-test at switch-on. It gives no sinking time and no force.
- Source: [US 10,980,698 B2](https://patents.google.com/patent/US10980698B2/en), summary, detailed description and figure 11.
- Type: vendor claim.
- Confidence: high for the idea. Its use in the product is unverified.
- Affects: topics/LANDCATCH.md, line 247, which already asks for a test at every start.

**11. Kawasaki patented the opposite adjustment: weaker electric braking, so the robot does not fall stiff.**
- Value: its humanoid has no mechanical brake at the joints described. In normal use the motor supply sits near 200 V. In an emergency stop a shared resistor is switched on and off to hold it at a value between 30 and 60 V. The knees then bend and the robot sinks.
- The patent warns that strong braking may leave the robot falling "with the joints of the robot being fixed".
- Source: [US 12,113,469 B2](https://patents.google.com/patent/US12113469B2/en), description of the regenerative circuit and the emergency stop.
- Type: vendor claim. No time, speed or force is given.
- Confidence: high for the concept, low for its benefit.
- Affects: topics/ROBOTSTOP.md, step 6, and topics/LANDCATCH.md. It is **evidence against tying the windings as hard as possible.**

**12. Exoskeletons lock the knee and free the hip when power fails.**
- Value: the FDA summary for Indego lists locked knees and free hips on power failure, like a passive leg brace. The Vanderbilt prototype had normally locked knee brakes behind a 24:1 drive and walked at 0.22 m/s. Ekso's patent uses a normally engaged knee brake for the same reason.
- Sources: [FDA K171334](https://www.accessdata.fda.gov/cdrh_docs/pdf17/K171334.pdf), PDF page 12; according to PubMed, "Control and Implementation of a Powered Lower Limb Orthosis", 2011, sections II and IV-C, [DOI](https://doi.org/10.1109/ICORR.2011.5975481); [US 9,662,261 B2](https://patents.google.com/patent/US9662261B2/en).
- Type: maker's specification, paper description and vendor claim. None gives brake time, brake torque or a landing force.
- Confidence: high for the behaviour, high that no catch was shown in what we read.
- Affects: docs/rev-e/HOLD.md. It supports a brake for holding, and says nothing for catching at 1.2 m/s or more.

**13. Spot sits down first when it can. Its other option is an immediate cut.**
- Value: on lost radio contact it sits after 3 s and switches its motors off after 8 s. The software offers "settle, then cut" and "cut".
- Value: its maker's chief executive put falls at about one per 100 to 200 km.
- Sources: Spot user guide release 2.0, PDF page 17, [copy](https://www.generationrobots.com/media/spot-boston-dynamics/spot-user-guide-r2.0-va.pdf); [emergency stop service](https://dev.bostondynamics.com/docs/concepts/estop_service); [interview](https://techcrunch.com/2024/04/28/humanoid-robots-are-learning-to-fall-well/).
- Type: maker's specification and vendor claim.
- Confidence: high for the sequence. What the legs do after a sudden battery loss is not stated.
- Affects: topics/ROBOTSTOP.md.

**14. Cheaper robots simply drop, or sink in a damped mode.**
- Value: a dealer's guide says that the Go1's emergency stop cuts motor power and the robot drops. The G1 manual says that its damping mode makes it sink slowly to the ground, and lists a separate zero-torque mode with no damping.
- Sources: [Go1 guide](https://westonrobot.github.io/docs-legacy/robot_user_guide/unitree/go1.html); [G1 manual](https://www.docs.mybotshop.de/downloads/G1_User_Manual.pdf), PDF page 14 (stop) and page 26 (mode table).
- Type: dealer's and maker's description. No force or speed is given.
- Confidence: medium. Whether G1's damping mode survives a dead battery is not stated.
- Affects: topics/ROBOTSTOP.md.

**15. A safety system that cuts healthy power can itself cause the fall.**
- Value: Agility's co-founder said a false alarm shut down all power electronics during a public demonstration, and Digit fell. A second article names an encoder in the arm and says there should have been no emergency stop.
- Later, Digit got a category 1 stop that keeps the actuators powered until it can stop without falling.
- Sources: [IMechE interview](https://www.imeche.org/news/news-article/it-s-a-major-inflection-point-for-humanity-agility-robotics-co-founder-jonathan-hurst); [IEEE Spectrum](https://spectrum.ieee.org/falling-robots); [heise](https://www.heise.de/en/news/Agility-Robotics-increases-the-safety-of-its-humanoid-robot-Digit-10337270.html).
- Type: vendor statements. We assume that both articles describe the same fall. We found no source that says the new stop was a reaction to it.
- Confidence: medium.
- Affects: topics/ROBOTSTOP.md, topics/FALSESTOP.md, RECOMMENDATION.md.

**16. Two robot makers patented a gear that slips under a hit.**
- Value: Boston Dynamics says that stopping its motor within about 1 ms could load the gear with about four times its capacity. It adds that after a power loss the controller may not reach electrical protection, while a hit can still load the gear. The clutch is purely mechanical. Agility patented a similar clutch against broken teeth.
- Sources: [US 12,320,400 B2](https://patents.google.com/patent/US12320400B2/en); [US 12,416,334 B1](https://patents.google.com/patent/US12416334B1/en).
- Type: vendor claim. Neither gives a slip torque.
- Confidence: high for the concern, low for the factor of four in our gear type. Both describe thin-walled strain wave gears, and ours is planetary.
- Affects: topics/LANDCATCH.md, topics/GEARING.md. **Trade-off:** while it slips, a brake on the motor side cannot hold the leg either.

### Whole robots that fall

**17. With real power losses, padding decided whether a humanoid survived.**
- Value: PM01, 42 kg, 1.38 m. Tests included power loss, trips and slips. Without pads it failed after one or two hard falls, or within the first three trials by another passage. With pads it passed more than 30.
- Value: a 5 kg mass dropped 1 m, 49 J by hand, gave 86.8 kN bare, 25.8 kN through 6 mm and 11.2 kN through 12 mm of pad.
- Source: "Soft Responsive Materials Enhance Humanoid Safety", [arXiv 2601.02857](https://arxiv.org/pdf/2601.02857), figures 2 and 5 and the full-body test section.
- Type: measured, preprint. The counts mix all fall types, and power-loss falls are not listed separately.
- Confidence: medium.
- Affects: topics/ROBOTSTOP.md. It also shows why travel matters: 49 J over 12 mm needs at least 4.1 kN on average, and over 46 mm about 1.1 kN (hand).

**18. A limp or merely damped fall is harder than a guided one.**
- Value: for a simulated G1 with its motors in damping mode, peak contact force averaged 3,138 ± 2,575 N. The worst joint load was 5.73 times the joint's rated torque. On the real robot, a trained reaction lowered a measured impact figure by 22 % against damping mode.
- Value: another G1 study found the highest forces with zero torque, above 400 N at the body in its plot.
- Sources: SafeFall, [arXiv 2511.18509](https://arxiv.org/html/2511.18509v1), table IV and the real-world section; FIRM, [arXiv 2511.07407](https://arxiv.org/pdf/2511.07407), section on fall damage and figure 4.
- Type: mostly simulation, one hardware comparison with an unstated number of falls.
- Confidence: medium that active beats passive. The two force figures are defined differently and cannot be compared.
- Affects: topics/ROBOTSTOP.md. It supports keeping the healthy joints powered.

**19. A short loss of torque can be survived if power returns.**
- Value: a G1 study shows the robot regaining balance after 0.5 s of zero torque. A study of a 58 kg legged robot with an arm trained with its motors off for 0.04 to 1.5 s before the rescue began.
- Sources: FIRM, figure 7; [arXiv 2303.05486](https://arxiv.org/html/2303.05486v1), sections II-A and III-A.
- Type: the first is a demonstration, and the caption does not say whether it is hardware. The second is a simulation setting.
- Confidence: low to medium. Neither says the robot was landing.
- Affects: topics/ROBOTSTOP.md, topics/RESETSTOP.md. A quick drive reset may be worth more than a perfect cut.

## Our weak spring, checked by hand

**The spring on our page could not have caught a 1.8 m/s landing alone.**

| Step | Sum | Result |
|---|---|---:|
| Speed energy, 8 kg at 1.8 m/s | 0.5 × 8 × 1.8² | 12.96 J |
| Weight sinking through 65 mm | 78.5 N × 0.065 m | 5.10 J |
| To be absorbed | 12.96 + 5.10 | 18.06 J |
| Our spring, 2.5 kN/m and 40 N at rest | 0.5 × 2,500 × 0.065² + 40 × 0.065 | 7.88 J |
| Rate needed with the same 40 N | (18.06 − 2.60) / (0.5 × 0.065²) | 7.3 kN/m |
| Force at 65 mm | 40 + 7,320 × 0.065 | 516 N |
| Force to fold the leg 47 mm in the air | 40 + 7,320 × 0.047 | 384 N |
| Knee torque for that | 384 N × 0.14 m | 54 N·m |
| Motor's best at 42 A and 12:1 | 42 × 0.083 × 12 | 42 N·m |

- **A strong enough spring may need less force than our end block.** The 516 N is for one average machine, and the block's 930 N is the worst of 200. With 8.8 kg and a spring 10 % off, the sum gives about 620 N.
- **But the motor could then not fold the leg fully in the air.** That is the case for a spring that engages only while the foot is loaded.
- The sum ignores friction and rotor inertia, and assumes a straight leg at touchdown. If the leg is already folded 20 to 40 mm, less travel is left and the spring must be stiffer.

## Contradictions with our pages

| Page and line | It says | The source says | Our reading |
|---|---|---|---|
| topics/LANDCATCH.md:52 | A weight-carrying spring is a "helper only" because it gives energy back | A passive knee spring alone settled a small leg (finding 1), though it loses only 16 % per bounce (finding 4) | True for 2.5 kN/m. Too broad as a verdict on springs |
| topics/LANDCATCH.md:53 and 318 | The always-on damper works. Its straight-line force is named as a simplification | A real small damper needed about 24 ms to build flow (finding 4) | The missing delay should be named too. It matters most for a fault close to touchdown |
| docs/rev-e/RACK-STOP.md:42 | An ideal damper can absorb power immediately | Same | The page calls it ideal. Its 2 and 5 ms results should not be read as reachable with an oil damper that starts from rest |
| topics/LANDCATCH.md:73 and 99 | The full set closes the planned brake at once | Kawasaki avoids stiff joints in a fall (finding 11) | Our second reviews kept "brake at once". A delay is only a later test |
| RECOMMENDATION.md:114 | A landing leg needs a mechanical catch, and nobody here has designed one | Not a source conflict | Out of date in part: LANDCATCH.md has since sized one on paper. Nobody has built it |
| topics/ROBOTSTOP.md:32 | Close all brakes only once the robot is still and held | Kawasaki and Digit point the same way (findings 11 and 15) | Supported |
| docs/rev-e/HOLD.md:49 | Support must act where the load acts | A slipping gear decouples the motor side from the leg (finding 16) | Supported |

## What remains unknown

- **The landing force of any robot leg after a real power cut.** We found none.
- **A measured landing on shorted windings.** The three patents and the papers we read do not contain one.
- **How hard published robots hit their joint end stops,** and what those stops are made of. No source we opened gives a number.
- **Which humanoids really have joint brakes.** Makers rarely say.
- **What Spot, Atlas, Digit or G1 do electrically when the battery is lost.** The patents show ideas, not products.
- **How prosthetic knees behave with an empty battery, in numbers.** Search excerpts say that older C-Leg models switch to a preset damping. We could not open a manual, so this is unverified.
- **Whether spring and damper results on legs under 5 kg scale to 8 kg and more.**

**How we searched.** About 28 web searches on power loss, passive landing, shorted windings, knee brakes, latches, end stops, drop tests, exoskeleton collapse and maker manuals, plus two PubMed searches that returned nothing. The shared search allowance then ran out. Hydraulic robots, the Atalante exoskeleton and knee latches were not searched properly. "Not found" is therefore weaker for those.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

**Card 1. Can a stiffer or clutched knee spring replace the end block?**
- Why: it may lower the leg force modestly and needs less extra fold. Not adopted as a change.
- Method: run the existing landing model with springs of 2.5, 4, 6, 7.5 and 9 kN/m, always on and engaged only under load. Use fresh machines and all four fault types.
- Expected by hand: about 7.3 kN/m needed at 1.8 m/s, about 520 N at 65 mm, more bounces than the block.
- Would change our minds: no hits at 1.8 m/s including a broken gear, with less than 700 N.
- Load: light. Priority: high.

**Card 2. Does a damper with a build-up time still pass?**
- Why: our damper row is the calmest of all, and it assumes instant force.
- Method: add delays of 5, 10 and 24 ms after the damper starts to move, for the damper alone and with the block.
- Expected by hand: at 1.8 m/s the leg moves up to 1.8 × 0.024 = 43 mm before full force. The damper alone may then fail, and the block should still catch.
- Would change our minds: the damper with the 46 mm block also hits the stop at 1.8 m/s.
- Load: light. Priority: high.

**Card 3. How bad is a brake that is closed before touchdown?**
- Why: the stop board may close it in flight.
- Method: close the brake 50 ms before touchdown, at touchdown, and 300 ms after it. Record leg force and foot spring travel.
- Expected by hand: first peak about 1.7 times higher when locked, and the foot spring reaches its end at 1.8 m/s. **Largely answered:** stored flight runs show 1.0 to 1.2 times ([REVIEW.md](REVIEW.md)).
- Would change our minds: less than 20 % difference. Then the simpler rule "always close at once" could stay.
- Load: light. Priority: high.

**Card 4. Does the catch overload the gear?**
- Why: two makers added slipping clutches for this.
- Method: list gear torque and block force for every landing in the stored results. Compare them with the gear maker's emergency rating.
- Expected by hand: 930 N × 0.14 m = 130 N·m if the whole force went through the gear. A block between body and leg bypasses the gear, so its share should be far lower.
- Would change our minds: gear torque above the maker's emergency value at 1.8 m/s.
- Load: light. Priority: medium.

**Card 5. What does a dead leg really do?**
- Why: this is the measurement nobody seems to have published.
- Method: a single leg on a vertical rail inside a guard, dropped by remote release with nobody near. Compare motor open, windings tied, block only and both. Start at 0.3 m/s. Measure floor force and fold.
- Expected by hand: with windings tied, slow sinking at about 0.18 m/s under 8 kg. First peak near 350 N at 1.2 m/s before damping.
- Would change our minds: the block's force differs from its scaled curve by more than 25 %, or the leg hits the stop below 1.8 m/s.
- Load: hardware. Priority: high, but only after the owner approves a powered test plan.

**Card 6. How often would a false stop fell a walking robot?**
- Why: finding 15.
- Method: combine the false alarm rates in FALSESTOP.md with the fall shares in ROBOTSTOP.md, by joint cut, whole-leg cut and full cut.
- Expected by hand: falls per false stop of about 2 of 76, 22 of 76 and 45 of 76 for one joint cut, a whole leg cut and every brake closed.
- Would change our minds: false stops cause more falls than the faults they guard against.
- Load: light, mostly arithmetic. Priority: medium.

## Sources opened

| Source | What we read |
|---|---|
| Hybrid parallel compliance, 2021, via PubMed | Full text |
| Mo and others, 2020, on PubMed Central | Full text through a page reader, with table 4 and key sentences quoted back |
| Christie and others, 2023, Machines | Through a page reader: force results and set-up. Figures not read |
| BirdBot, 2022 | Extracted text, searched for clutch, torque and support passages. Read from a university-hosted copy |
| MIT Cheetah actuator paper | Extracted text of the impact analysis and robot comparison |
| arXiv 2504.19685 and 2409.15791 | Drop test sections |
| arXiv 2601.02857 | Impact, joint and full-body test sections |
| arXiv 2511.18509 and 2303.05486 | Through a page reader: baselines, tables, set-up |
| arXiv 2511.07407 | Fall damage section, figures 4 and 7 |
| arXiv 2608.02809, a safety study of a G1 cell | Through a page reader. It says that cutting power to a walking biped causes an uncontrolled fall. It measured no fall |
| Solo, arXiv 1910.00093, and Stanford Doggo, arXiv 1905.04254 | Searched for drop tests and stops. Both describe powered landings. Doggo's emergency stop is a relay that disconnects the battery |
| DLR-hosted survey of humanoid falls, 2023 | Sections on passive and active compliance. No power-loss landing found |
| US 11,938,628, US 10,980,698, US 12,113,469, US 9,662,261, US 12,320,400, US 12,416,334 | Through a page reader. Parts of the longer texts were cut off |
| US 9,114,536, US 12,311,563, US 9,789,920, US 11,892,288 | Checked and not used: arm brake circuit, hydraulic control, series leg springs, sensors |
| Vanderbilt exoskeleton, 2011, via PubMed. FDA K171334 | Full text. Comparison table |
| Spot user guide and developer pages, Go1 guide, G1 manual | Stop, fall and mode passages |
| IEEE Spectrum, IMechE, heise, TechCrunch | Fall and stop passages |
| IEEE Spectrum on airbags for a 65 kg humanoid | Peak accelerations of 82 to 113 g for a stand-in robot. Not used, because the state of the joints is not given |
| humanoid.guide pages on brakes and overload | Used only to find original sources |

**Could not open:** the FDA review of ReWalk (DEN130034), the Indego filing K152416, C-Leg manuals, a review of locking devices from Delft, the CMU thesis on a leg for 3 m drops (file too large, only its abstract read: a simulation with a leaf spring and MR damper), and the paper on an elastic latch brake (only its abstract, through a search result).
