# Review of the three landing pages

> **Later status.** The advice to delay the brake, supported below, fell in the second reviews. See [SECOND.md](SECOND.md).

**Most quoted numbers that we could open are on the cited page. Five conclusions need correcting before anyone builds from them.** Two of the five can be settled from results the project already has stored.

1. **published.md, finding 8, is refuted as a force prediction.** It says a leg locked at touchdown gets a first hit of 870 N, 1.7 times a limp leg's. Our brake cannot hold that force: it slips at about 340 to 600 N at the foot. Stored runs with faults in flight show about 1.0 to 1.2 times the ground force of a limp leg. Against tied windings it is about 1.4 times.
2. **absorbers.md, finding 2, is right about the error but wrong about how much is unknown.** With a broken gear at 3.0 m/s, the energy into the block is at most about 26 J per hit, not "up to 50 J". That is inside the maker's 34.5 J.
3. **shorting.md compares an arm's 130 N.m with the wrong part.** The 75 N.m figure belongs to a force sensor for the test bench, which the project has already rejected as too small.
4. **published.md, finding 4, joins two different tests of one damper.** The high force and the stop without rebound were not at the same setting.
5. **published.md's stiff spring looks better than it is.** Its 516 N is for one average machine. The block's 930 N is the worst of 200.

**What stands:** keep the end block, do not rely on the brake to catch a landing, do not order the listed normally-on transistor, and test the block cold.

Nothing here was built or measured. Project numbers are simulation or hand estimates. No simulation was run for this review: we read stored results only.

## Words

- **Limp leg:** the motor makes no torque and the brake is open.
- **Tied windings:** the motor's three wires joined, so the turning motor brakes itself.
- **Energy in:** the work done on a block in one squeeze. **Energy kept:** the part that turns into heat.
- **Safe operating area:** a datasheet chart of how much current a transistor survives, at what voltage, for how long.

## The five corrections

### 1. A locked leg: worse than tied windings, hardly worse than a limp leg

**The brake slips first.** It is specified at 4 N.m, up to 75 % more (`joint/outside/PARTS.md`). At the foot that is 4 x 12 / 0.14 = 343 N, and at most 600 N. The hand sum assumes a leg that stays locked at 870 N. The sum also leaves out the gear's own springiness and the end of the foot spring.

**The test asked for in card 3 is partly done.** `studies/landcatch/results/rough.json` holds "fault in the last 160 ms of flight" for 100 machines. The planned brake needs 24 to 32 ms, so it is closed before touchdown at most of the eight moments tried.

| Torque gone in flight | Ground force at 1.2 m/s, middle / largest | Ground force at 1.8 m/s, middle / largest | Largest leg force at 1.8 m/s |
|---|---:|---:|---:|
| Limp, 46 mm block only | 437 / 524 N | 506 / 641 N | 892 N |
| Brake and 25 mm block | 443 / 497 N | 597 / 687 N | 663 N |
| Brake, tied windings and 46 mm block | 443 / 497 N | 606 / 703 N | 675 N |
| Tied windings and 46 mm block | 312 / 361 N | 444 / 518 N | 487 N |

- **Against a limp leg:** 443 / 437 = 1.0 times at 1.2 m/s, and 606 / 506 = 1.2 times at 1.8 m/s.
- **Against tied windings:** 443 / 312 = 1.4 times, and 606 / 444 = 1.4 times.
- **The largest leg force is lower with the brake than limp,** because the limp leg goes on to hit its block.
- **Limit of this evidence:** the table gives the peak of the whole landing, not of the first hit alone.

**The advice survives for another reason.** With torque gone at 1.8 m/s, tied windings with the 46 mm block ended still on 100 of 100 machines, and the full set with the brake on 0 of 100. The reason to delay the brake is bouncing, not a 1.7 times harder hit. The claim that the foot spring reaches its end is supported: the stored plate travel is 22.1 mm.

### 2. The block's energy at 3.0 m/s can be bounded from stored results

**The mistake on our page is real.** `sim.c` line 97 adds force times movement in both directions, so 14.2 J is energy kept, summed over bounces. The lower limit of 20 J is also right.

**The upper limit can be far tighter.** With the gear broken, only the block carries the leg force. Every machine then obeys two stored limits: the largest leg force and the deepest fold. For a block with our curve at any stiffness, energy = force x (area under the curve / height of the curve).

| Speed, gear broken | Largest squeeze | Largest force | Area / height at that squeeze | Energy in, at most | Page said, at most |
|---|---:|---:|---:|---:|---:|
| 1.8 m/s | 22.4 mm | 927 N | 15.1 J / 1,331 N = 11.4 mm | **10.5 J** | 24 J |
| 3.0 m/s | 35.9 mm | 1,628 N | 40.2 J / 2,496 N = 16.1 mm | **26 J** | 50 J |
| 3.6 m/s | 42.8 mm | 2,035 N | 59.9 J / 3,207 N = 18.7 mm | **38 J** | 68 J |

- **At 3.0 m/s the block is inside its 34.5 J rating** in these runs, with 20 to 26 J per hit.
- **At 3.6 m/s it is not shown,** but it stays under the maker's 43 J for an emergency.
- **Limits:** sprung foot, 200 machines, our scaled curve. The page reports that finer time steps moved group forces by up to 4 %, which gives about 27 J.
- **Still open:** a stiff foot on a hard floor at 3.0 m/s. The same sum there gives about 36 J. A motor pulling the wrong way is also not bounded this simply.
- **Consequence:** experiment card A drops from high to low priority. The correction to the sentence in LANDCATCH.md is still needed.

### 3. The arm's bare short: the 75 N.m limit is not the joint's

- PARTS.md says that the **50 N.m force flange** is destroyed at 75 N.m and is too small. The flange chosen there is a 100 N.m type with a last limit of 150 %.
- The same paragraph puts an ordinary brake stop at 84 N.m in simulation and 105 N.m by hand. So 75 N.m is already exceeded without any shorting.
- The gear stages are listed as holding 240 to 290 N.m standing load.
- **What remains true:** 130 N.m is above the chosen flange's 100 N.m rating, and higher than the stop we already have. A resistor is still sensible. The headline "a flange that breaks" should go.
- The arithmetic itself is right: 105 A, 8.7 N.m and 130 N.m. It is a steady-speed sum, so a slowing arm would see less.

### 4. The larger damper did not do both things at once

- In [Mo and others](https://pmc.ncbi.nlm.nih.gov/articles/PMC7805837/), the peak of 6.3 body weights belongs to one reported opening of the 1210M damper.
- The stop "without rebound" belongs to **other** openings, and the paper says that data is not shown.
- The 24 ms belongs to the **small** 1214H damper, tested alone. No build-up time is given for the larger one, which showed the high early force.
- **Consequence:** 24 ms is a fair stress test for our damper model. It is not a property of oil dampers in general.

### 5. The stiff spring needs a fair comparison

- The 516 N uses 8 kg and a perfect spring. The block's 930 N is the worst of 200 machines. The middle machine's leg force with the full set and a broken gear was 691 N.
- With 8.8 kg and a spring 10 % too soft, both inside our own ranges, by hand:
  - Energy: 0.5 x 8.8 x 1.8² + 8.8 x 9.81 x 0.065 = 14.3 + 5.6 = 19.9 J.
  - Rate needed: (19.9 - 2.6) / (0.5 x 0.065²) = 8.2 kN/m, so 9.1 kN/m must be ordered.
  - A spring 10 % too stiff then gives 40 + 10,000 x 0.065 = **690 N**.
  - Folding the leg in the air needs 40 + 9,100 x 0.047 = 468 N, or 65 N.m at the knee. The motor has 42 N.m.
- **A motor pulling the wrong way was left out.** At 42 A it adds up to 42 x 0.083 x 85.7 = 299 N. Over 65 mm that is 19 J, about as much as the landing itself.
- **The clutched spring is still worth card 1,** but as a modest gain, not as half the force.

## Claims checked

"Upheld" means that we opened the source or the code, or redid the sum.

### published.md

| Finding | Verdict | Evidence |
|---|---|---|
| Lead: no measured landing after a drive died | Could not disprove | One general search and two narrow PubMed searches found none. The search allowance then ran out |
| 1. Knee spring alone catches a small leg | Upheld | [Paper](https://www.frontiersin.org/articles/10.3389/frobt.2021.645748/full), sections 2.3 and 3.4: a fully passive spring was among the hardware settings. The 6 % is the authors' threshold for good agreement, not a measured result |
| 2. Passive quadruped fails from 1.0 m | Upheld | Section 3.3 and table 1 of the same paper. Simulation only |
| 3. BirdBot 0.31 against 3.7 N.m | Could not check | The publisher's link was not followed further |
| 4. Table of damper losses | Upheld | Table 4: 91, 150 and 401 mJ of 560 mJ |
| 4. Larger damper: no rebound at 6.3 body weights | **Corrected** | Two different openings, see correction 4 |
| 5. Damper without current: 241 against 151 N | Upheld | [Paper](https://www.mdpi.com/2075-1702/11/2/236). At 2.65 kg no current was the best fixed setting, as the page says |
| 6. Tensegrity and series spring legs | Not checked | |
| 7. Cheetah and HUBO inertia, 90 % and 52 % | Upheld | Text of the [paper](https://fab.cba.mit.edu/classes/865.18/motion/papers/mit-cheetah-actuator.pdf). Models, not tests |
| 8. Locked leg 1.7 times worse, 870 N | **Refuted as a prediction** | See correction 1. The arithmetic is right |
| 9. Boston Dynamics patent | Upheld | 2 to 6 s, 0.168 N.m at 202 rad/s. It is the same description that shorting.md cites under another number |
| 10. ReWalk patent | Upheld | Normally closed path and self-test are described. No time or force in the part we read |
| 11. Kawasaki patent | Upheld | 200 V in normal use, 30 to 60 V in an emergency stop, no mechanical brake |
| 12. Indego locks the knee, frees the hip | Upheld for Indego | [FDA K171334](https://www.accessdata.fda.gov/cdrh_docs/pdf17/K171334.pdf), comparison table. The table says the same of Ekso. The Vanderbilt paper was not opened |
| 13. Spot sits after 3 s, motors off after 8 s | Upheld | User guide text and [stop service page](https://dev.bostondynamics.com/docs/concepts/estop_service). One fall per 100 to 200 km is the chief executive's spoken estimate |
| 14. Go1 drops | Upheld | [Dealer's guide](https://westonrobot.github.io/docs-legacy/robot_user_guide/unitree/go1.html). The G1 manual was not opened |
| 15. False alarm felled Digit | Upheld | [IMechE](https://www.imeche.org/news/news-article/it-s-a-major-inflection-point-for-humanity-agility-robotics-co-founder-jonathan-hurst) says a software bug, [IEEE Spectrum](https://spectrum.ieee.org/falling-robots) says an arm encoder. The page rightly calls "same fall" an assumption. heise confirms that power stays on |
| 16. Slipping clutches | Upheld | "Four times" is introduced with "may". No slip torque is given. Both are strain wave gears |
| 17. Padding on PM01 | Upheld, with a limit | [Preprint](https://arxiv.org/pdf/2601.02857): 86.8, 25.8 and 11.2 kN, more than 30 falls. Not counted by type of fall, so "decided survival after real power losses" is stronger than the data |
| 18. Damping mode 3,138 N, 5.73 times, 22 % | Upheld | [SafeFall](https://arxiv.org/html/2511.18509v1), table IV. The number of hardware falls is not stated, and zero torque was not compared |
| 19. Balance after 0.5 s without torque | Upheld | [FIRM](https://arxiv.org/pdf/2511.07407), figure 7 caption. The second study was not opened |
| Weak spring sum, 18.06 against 7.88 J | Upheld | Sum redone. The comparison with 930 N is **corrected** above |

### absorbers.md

| Finding | Verdict | Evidence |
|---|---|---|
| 1. TR76-46 data | Upheld | [ACE sheet](https://clcautomation.github.io/documents/pdf/ace/ft_tr.pdf), pp. 100-101: 34.5 and 43 J, 46 mm, A 67, B 46, C 76, D 102 mm |
| 2. Energy kept, not energy in | Upheld | `sim.c` line 97 |
| 2. "20 to 50 J, not shown" at 3.0 m/s | **Corrected** | 20 to 26 J, inside the rating, see correction 2 |
| 3. Reading of the TR93-57 curve | Upheld | The sheet's example gives 50 J at about 31 mm. The scaled points were redone |
| 4. Rebound 55 to 75 % | Upheld | Family figure of 25 to 45 % absorbed. The other families were not checked |
| 5. Cold stiffens the block | Could not check | BASF refused access. The page itself says low confidence. The square root step is right for a straight-line spring |
| 6. Cold foam blocks hit 1.5 to 1.9 times harder | Upheld | [US 3,939,106](https://patents.google.com/patent/US3939106), table 6. Conversions and ratios redone. The material is polyurethane-polyurea foam, not ACE's co-polyester |
| 7. Fast squeezing is twice as stiff | Not checked | Abstract only, as the page says |
| 8. MC225EUM and MC600EUM data | Upheld | [ACE sheet](https://clcautomation.github.io/documents/pdf/ace/ft_mc150-mc600.pdf), pp. 20-21 |
| 8. "Half the force" of the block | Upheld for a stiff foot and hard floor only | With our foot spring and a middling floor sharing the energy, we get about 510 N against 890 N at perfect efficiency, and 625 N at 60 %. The gain is then 30 to 43 % |
| 9. DVC-32 limits | Not checked | |
| 10. Wire rope damping | Upheld for the measured paper | [Leblouba and others](https://pmc.ncbi.nlm.nih.gov/articles/PMC9557911/): 0.13 to 0.23 at 3 mm, 0.07 to 0.13 at 9 mm, vertical direction. The makers' figures were not checked |
| 11, 12. Heat and resting load | Sums upheld | The heat capacity was not checked. ACE does ask to be consulted about preload and heat |

### shorting.md

| Finding | Verdict | Evidence |
|---|---|---|
| Hand check: 994 N, 0.179 m/s, currents at 1.2 m/s | Upheld | All rows redone. The motor constants match the [ODrive page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html), which names no magnet grade |
| 1. Peak where the two currents are equal | Upheld | Patent text on figures 7 and 8 |
| 2. Measured on a car motor, 3.5 % and 2.4 % | Upheld | [Olson and others](https://iris.polito.it/retrieve/handle/11583/2992454/748783), section V. The measured peak also came at about 15 rpm lower speed than predicted |
| 3. 44 % over 200 A, 140 N.m reversal | Upheld | Same paper. A simulation at constant speed that assumes full saturation outside its measured range |
| 4. Overshoot shrinks with the resistor | Upheld | Sums redone |
| 5. 753 A and 1,015 A | Upheld | [Chalmers report](https://publications.lib.chalmers.se/records/fulltext/248962/local_248962.pdf), table 3. At full generating current it was already about 1,015 A at 500 rpm, the lowest speed in that table. So high **current** does not need high speed |
| 6. Hot is worst for rare-earth, cold for ferrite | Upheld | [Torino paper](https://iris.polito.it/bitstream/11583/2985704/1/ECCE2023_safeStateModes.pdf), section II-D |
| 7. Motor with 12 slots and 14 poles | Upheld, **limit missing** | [Paper](https://www.mdpi.com/2032-6653/15/11/536): its magnets are buried like spokes. The page should not let the slot count suggest a motor like ours. No hot rotor was tested |
| 8. Our currents pass 80 A for 3 s | Upheld | `built.json`. The 218 A is at 3.6 m/s, beyond the 1.8 m/s we recommend. There it is 168 A |
| 9. Transistor runs out of current when hot | Upheld, and worse | [onsemi sheet](https://www.onsemi.com/download/data-sheet/pdf/uj3n065025k3s-d.pdf), figures 3 and 8. At 125 °C the curve also ends, near 170 A and 80 mΩ. See the next section for figure 12 |
| 10. Needs steady negative bias | Upheld | Threshold -14 to -6 V, leakage given at -20 V |
| 11. moteus shorts only while healthy | Upheld | `bldc_servo.cc` DoBrake, `bldc_servo_control.h` fault block, TI table: 8.0 to 8.8 V falling |
| 12. 0.81 J in the capacitors | Upheld | Sum redone. The standby draw is an example, as stated |
| 13. Published ways to short without supply | Upheld | US 9,114,536 describes design values only, for a generic robot arm |
| 14, 15. Panasonic and Mitsubishi limits | Not checked | |
| 16. Too strong a brake can cause a fall | Upheld as a maker's concern | No measurement. In our one-leg model tied windings **lower** the force |
| 17, 18. Arm sums | Sums upheld, limit **corrected** | See correction 3 |
| 19. Two thirds of the heat in the resistors | Upheld for a cold winding | A hot winding takes a larger share |

## Evidence the pages missed

- **The transistor's safe operating area.** Figure 12 of the onsemi sheet, read by eye, allows only about 80 to 90 A for 10 ms at 5 to 6 V, with the case at 25 °C. Our 168 A across about 34 mΩ is 5.7 V. **So the part is doubtful at our recommended 1.8 m/s, even cold,** if the current lasts that long. How long it stays above 90 A is not stored.
- **Our own flight runs,** used in correction 1. They already answer much of card 3 in published.md.
- **The stored force limits,** used in correction 2. They answer card A in absorbers.md for a broken gear.

## Do the pages contradict each other or our main pages?

- **One patent family is used as two sources.** published.md cites US 11,938,628 and shorting.md cites US 12,311,543. The passages match. Count them once.
- **Force of tied windings.** published.md reads Kawasaki as evidence against tying as hard as possible. Our model shows tied windings giving the lowest leg force. Both can be true: Kawasaki is concerned with a whole robot falling stiff, and our model has one leg that cannot tip.
- **Claimed contradictions with LANDCATCH.md.** The energy sentence at line 86 is really wrong. The transistor row is really incomplete. The "oil block" and "spring" rows are not wrong for what was tested, only too broad.

## What we did not check

- BirdBot, the two powered-leg preprints, the Vanderbilt paper, the G1 manual and the second study in finding 19.
- BASF, Hytrel, SAE, DVC-32, Enidine, Socitec, NASA/JPL, Panasonic and Mitsubishi pages.
- Patent texts beyond the first 100,000 characters.
- Whether any robot leg has been measured with tied windings. We had one web search before the shared allowance ran out, so this gap is **not** confirmed by us.
- Values from curves were read by eye. Web pages were read through a text reader, and PDFs as extracted text.
