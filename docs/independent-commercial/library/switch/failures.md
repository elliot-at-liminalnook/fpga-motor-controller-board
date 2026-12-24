# One supply switch per joint, one per leg, or reset only: what fails and what the robot then does

**Later corrections.** Do not order the cut by current alone (change 2), and keep a late cut after every reset. The charge sum in finding 5 does not prove a supply collapse. The false-cut ratios in finding 11 are not results. The WHOLELEG sentence about a trip for each drive is now line 217. See [REPORT](REPORT.md) and [SECOND](SECOND.md).

**Do not fit 24 switches because of [ROBOTSTOP](../../topics/ROBOTSTOP.md). Its good "switch per joint" result needs no switch.** In the program, cutting the supply of a joint that is already reset changes nothing. The 2 falls in 76 are really the result of "brake and reset the bad joint, and leave its neighbours powered". The 22 in 76 are the price of cutting the whole leg as well.

**So the first change is free: stop cutting the leg because a joint still moves after its reset.** Cut only when current still flows into that drive, or once the robot is held.

**A switch per joint has one job that reset and a leg switch cannot do: a drive that shorts the battery.** A leg switch opens in microseconds and takes six joints. A fuse alone takes about 2 ms, and by our hand sum that can drain the capacitors of the whole robot. Only a fast switch at that drive loses one joint. How often this happens is not known. If it is worth paying for, it is worth it on the 12 leg joints first.

**More switches also mean more false cuts.** Twelve switches that each open wrongly now and then are not clearly better than two. The estimate favours them about three to one, but our small samples cannot prove it.

Written 2026-12-23. Nothing was built, measured or run for this page. Fall counts are **our simulation**. Sums marked *by hand* are **estimates**.

## Words

- **Reset only:** a wire pulls the drive's reset pin, so all six motor transistors turn off. The supply stays on. The brake closes.
- **Leg switch, joint switch:** an electronic supply switch, made of power transistors and a driver chip, for one leg or for one drive.
- **Stuck on, stuck off:** the switch cannot open, or opens by itself.
- **False cut:** a healthy joint or leg loses its supply.
- **Selective:** only the faulty part is disconnected.
- **Precharge:** filling the drives' capacitors slowly through a resistor before the main switch closes. Without it the first rush of current, the **inrush**, is hundreds of amperes.
- **FIT:** failures in a billion hours.

## What each failure does to a stepping robot

"Falls" are ROBOTSTOP's counts with a foot in the air and the rule "foot down, then stand".

| Failure | Reset only, fuse per leg | Switch per leg | Switch per joint |
|---|---|---|---|
| Drive program frozen | Joint brakes. 0 of 36 fell | If the leg is also cut: 16 of 36 | Same as reset only |
| Drive goes limp unseen | 1 of 36 | If cut: 18 of 36 | Same as reset only |
| One motor transistor shorted | Motor drags. Nothing electrical removes that | Same drag. A cut adds five locked joints | Same drag |
| Two shorted: battery short | Fuse, about 2 ms. Other drives may lose supply (finding 5) | Opens in microseconds. **Whole leg lost** | **Only that joint lost**, if its trip acts first |
| Reset lead dead and program bad | No stop except the brake | Leg cut ends the push | Joint cut ends the push |
| Switch stuck on | No switch | Nothing happens now. The backup is gone, for six drives | Nothing happens now. The backup is gone, for one drive |
| Switch opens by itself | Cannot happen | Whole leg locks. About half fell | One joint goes limp, then brakes. Nearest case: 1 of 36 |
| Precharge path stuck on | None | A cut may not end the push (finding 7) | Same, in up to 24 places |
| Closed too early at restart | Main contactor only | Trips, or stresses the switch (finding 6) | Small inrush each |
| Short in the leg's shared cable | Fuse | Leg switch | **Joint switches do not help.** The leg still needs its fuse |
| One board runs all switches and fails | No switches | One leg, if there is a board per leg | Up to the whole robot, if one board runs them all |

## What it would change in our design

1. **Make reset plus brake the normal joint stop.** Keep the leg powered. This costs nothing and earns the whole ROBOTSTOP gain.
2. **Rewrite stop rule 4 in [STOPBOARD](../../topics/STOPBOARD.md).** "Still moving 9 ms after a reset" is normal for a loaded joint before its brake grips. The test should be current into that drive.
3. **Measure each drive's supply current before switching it.** A leg-level sensor cannot say which drive draws. A sensor per joint can, and it cannot cause a false cut. The drive's own power report does not count as independent.
4. **Keep a fuse per leg in every layout.**
5. **If joint switches are built: legs first.** Each needs a fast trip that latches, its own voltage reading, a precharge path and a test at start. Do not put a fast leg switch in front of them.
6. **End precharge by measured voltage, not by a timer.**
7. **Arms and fingers: no joint switches on this evidence.** ROBOTSTOP tested sharing on the legs only. It did not score an arm branch cut apart from a leg cut.

## Findings

### 1. The "switch per joint" column is reset without a cut

- **Claim:** in the simulation, a joint's own cut has no effect on its motion.
- **Value:** the frozen drive is let go at 3.5 ms and the cut comes at 13 ms. For a limp drive, 12 and 21 ms. The cut acts only on *other* joints of the branch.
- **Source:** `independent/commercial/studies/robotstop/plant.cpp`, `cutbranch` (line 18), `strike` (lines 21–22) and the off step in `protect` (lines 31–32). `WIRING` in `__init__.py` gives each joint its own branch.
- **Type and confidence:** code reading. High: the lines are short. We did not rerun it.
- **Affects:** `topics/ROBOTSTOP.md`, `topics/STOPBOARD.md`, `RECOMMENDATION.md`.

### 2. We still know no single fault where the cut helped a standing leg

- **Claim:** reset ended every drive fault tried. The cut hurt when the knee had failed.
- **Value:** failed knee, 10 legs: 10 stood without the cut. With it 1 stood, 7 rocked and 2 fell. With reset lead and watchdog both dead, the overcurrent trip opened in under 1 ms, before the board could order a cut.
- **Source:** [WHOLELEG](../../topics/WHOLELEG.md), "Which stop should a loaded leg use?"
- **Type and confidence:** our simulation. Medium: ten legs, one foot, one plane.
- **Against this finding:** the study did not include a drive on fire, a chafed cable or a wrong reset pin. Those are reasons to keep *some* cut.
- **Affects:** `topics/STOPBOARD.md`.

### 3. A cut does nothing for the commonest transistor failure

- **Claim:** one shorted motor transistor makes the motor brake itself through that transistor. The supply is not needed for that.
- **Value:** 24 N·m of drag at 12 rad/s on the example heavy joint (8:1 gear), and still 26 N·m after the cut.
- **Source:** [FAULTTREE](../../topics/FAULTTREE.md), "Shorted transistors and frozen processors".
- **Type and confidence:** our simulation. Medium: the motor is older than the one we recommend, and magnetic saturation is left out.
- **What this means:** only a *second* short, across the battery, needs the switch. FAULTTREE guesses 0.3 for the chance that one short spreads to a second.
- **Affects:** `WHERE-CUSTOM.md` line 17.

### 4. A fuse per drive behind a fast leg switch protects nothing extra

- **Claim:** the leg switch always opens first, so the healthy joints are lost anyway.
- **Value:** the switch opens at most 1.6 µs after its trip level. The JJN fuse melts in about 2 ms at 840 A. That is over 1,000 times slower.
- **Source:** [SHORT](../../topics/SHORT.md), "Fuse and switch for each branch", citing TI SLUSEE5E p. 10 and Eaton 1025.
- **Type and confidence:** estimate from makers' data. High for the order, since the gap is so large.
- **What this means:** fast trips belong at the joints *or* at the leg. Having both fast is not selective. Then the leg gets only the fuse.
- **Affects:** the open idea in `topics/WHOLELEG.md` line 217 ("a fuse or trip for each drive"). It must be a trip.

### 5. Fuses alone may let one shorted drive starve the whole robot

- **Claim:** a 2 ms short takes more charge than all drive capacitors hold.
- **By hand:** 840 A × 0.002 s = 1.7 C. One drive holds 1.2 mF × 37.8 V = 0.045 C. Six hold 0.27 C and 24 hold 1.09 C.
- **What follows:** if the battery's own resistance limits the current, the shared supply collapses until the fuse opens. moteus latches a fault when it sees under 4 V.
- **With a fast switch:** 698 A at most, for about 3 µs, is roughly 0.001 C. Spread over five neighbours (6 mF) that is 0.2 V. They should not notice.
- **Source:** currents from SHORT, capacitors from `joint/outside/data.py`, 4 V from `vendor/moteus/fw/bldc_servo_control.h` lines 1791–1792.
- **Type and confidence:** estimate and code reading. Medium. A stiffer pack melts the fuse sooner, and wire resistance decides who starves. **This is the best argument for fast switches**, per leg or per joint.
- **Affects:** `topics/SHORT.md`, `topics/SUPPLY.md`.

### 6. Our precharge time fits two drives, not a whole leg

- **Claim:** 110 ms through 15 Ω leaves six drives far from full, and the main switch would then trip.

| Drives on the switch | Capacitors | Time constant | Full after 110 ms | Still missing | Inrush peak, 30 mΩ and 2 µH |
|---:|---:|---:|---:|---:|---:|
| 1 | 1.2 mF | 18 ms | 99.8% | 0.1 V | under 5 A |
| 2 | 2.4 mF | 36 ms | 95% | 1.8 V | about 33 A |
| 3 | 3.6 mF | 54 ms | 87% | 4.9 V | about 100 A |
| 6 | 7.2 mF | 108 ms | 64% | 13.7 V | **about 320 A** |

- **By hand:** missing voltage = 37.8 V × e^(–110 ms / time constant). The peak is that of a coil, resistor and capacitor in series. The heavy switch trips at 140 to 180 A. A joint needs only 54 ms, a whole leg about 330 ms.
- **The resistor's energy** is ½ × 1.2 mF × (37.8 V)² = 0.86 J for each drive, whatever the layout.
- **Outside evidence:** moteus's guide warns that inrush can damage the drive, and more so with several on one supply. The maker's own switch allows at most 4,000 µF, or three heavy drives with our capacitors.
- **Source:** [STOPBOARD](../../topics/STOPBOARD.md) line 302, `vendor/moteus/docs/guides/electrical-setup.md` ("Inrush current management"), `troubleshooting/overvoltage-fault-34.md` line 58.
- **Type and confidence:** estimate, and maker's guidance. High for the charge level. Medium for the peaks, because resistance and inductance are guesses.
- **Affects:** `topics/STOPBOARD.md`, `RECOMMENDATION.md` line 73, which allows a whole leg on one branch.

### 7. A stuck precharge path can defeat the cut

- **Claim:** through 15 Ω a drive can still get enough power to hold a load.
- **By hand:** the most a load can take is (37.8 V)² / (4 × 15 Ω) = 24 W, at 18.9 V. That is above moteus's 10 V minimum. Holding 17.3 N·m needs about 14 A in the M8325s, which is 9 W of winding heat.
- **The cure exists on the leg branch:** the 1 Ω clamp, when switched on, pulls 37.8 V down to 37.8 × 1/16 = 2.4 V. The clamp must sit on the drive side of the switch. With joint switches that means a drain resistor per joint.
- **One more trap:** after a trip, the TPS48111 leaves its precharge output as it was (SLUSEE5E p. 23). The board must switch it off itself.
- **Type and confidence:** estimate, and maker's specification for the trap. High for the 24 W. Medium for the 9 W, which leaves out the board's own use and friction.
- **Affects:** `topics/STOPBOARD.md`, row "precharge transistor Q9".

### 8. The driver chip restarts by itself unless told not to

- **Claim:** after an overcurrent, TPS4811-Q1 turns the switch on again unless a resistor of about 100 kΩ sits on its timer pin.
- **Value:** retry time = 22.7 million × timer capacitor. With 22 nF that is 0.5 s, by hand.
- **On a robot:** the supply returns half a second after the fault, perhaps into the same short. With 24 joint switches this is one resistor in 24 places. A solder bridge from that timer pin to the pin beside it (IWRN) also changes the trip level (SFFS364 p. 8).
- **Source:** TI SLUSEE5E Rev. E, sections 8.3.3.1 and 8.3.3.2, pp. 23–24.
- **Type and confidence:** maker's specification. High.
- **Affects:** [ARCHITECTURE](../../ARCHITECTURE.md) line 140 already says it must latch. STOPBOARD's parts list does not.

### 9. The driver chip is three times more likely to fail off than on

- **Claim:** by the maker's estimate, a failed driver more often drops the load than loses the cut.
- **Value:** 9 FIT in all: 3 for the chip and 6 for the package. Of the *chip's* failures, 40% are gate stuck low, 13% stuck high and 33% out of specification. The short-circuit trip failing or acting falsely is 2%.
- **By hand:** stuck low 1.2 FIT, stuck high 0.4 FIT. For 24 chips in 500 hours, all 9 FIT counted: 24 × 9 × 500 / 1,000,000,000 = 0.0001 failures. That is tiny beside our mark of 0.632 false stops per branch in 500 hours.
- **Source:** TI SFFS364 (May 2022), pp. 4–5. It uses IEC TR 62380 and the maker's engineering judgement, and leaves out misuse and overstress.
- **Type and confidence:** maker's estimate. High that the page says this. **Low as a forecast for a home-made robot.** Wiring, noise and wrong trip levels will dominate, and nobody has published those rates.
- **Affects:** `topics/FAULTTREE.md` inputs.

### 10. A switch that is stuck on is invisible until it is needed

- **Claim:** a shorted switch transistor changes nothing in normal running, and testing it means cutting a working joint.
- **Value:** a leg switch has four transistors side by side, and any one shorted keeps it on. With FAULTTREE's likely 88 FIT and 0.75 share of shorts: 4 × 66 = 264 FIT for a leg switch, 66 for a one-transistor joint switch.
- **More switches do not make this worse for a given drive.** Its backup is one switch either way. A joint switch puts one drive at risk, a leg switch six.
- **What finds it:** the test at every start. Some chips help. The LM5066I flags a shorted transistor if over 4 mV stays across the sense resistor while the gate should be off (section 8.3.9). We saw no such flag in the TPS4811-Q1 pages we read.
- **Type and confidence:** estimate, and maker's specification for the LM5066I. Medium. The 88 FIT is the middle of a range from 5 to 1,540.
- **Affects:** `topics/STOPBOARD.md`, start test.

### 11. False cuts: more switches eat much of the gain

- **Claim:** if each switch opens by itself equally often, twelve joint switches are better than two leg switches by the middle estimate, but not provably.
- **By hand,** expected falls for each false opening per switch, legs only, foot in the air:

| Layout | Switches on the legs | Share that falls | Falls, relative |
|---|---:|---:|---:|
| Reset only | 0 | – | 0 |
| Per joint | 12 | 1 of 36 (limp drive) | 0.33 |
| Two per leg | 4 | 9 of 39 | 0.92 |
| Per leg | 2 | 16 to 18 of 36 | 0.89 to 1.0 |
| Both legs on one | 1 | 32 of 39 | 0.82 |

- **Why it is not proven:** 1 of 36 allows a true share up to about 15%. Then the joint row becomes 12 × 0.15 = 1.7, the worst of all.
- **False stops ordered by a watcher are different.** There is one watcher per joint in every layout, so the number of events stays the same. There, cutting one joint instead of six wins by about 17 to 1.
- **Every false cut also ends the walk,** even without a fall. Twelve switches do that six times as often as two.
- **Source:** ROBOTSTOP, tables "wiring" and "kinds". The shares come from runs with a failed drive, which stand in for a false cut.
- **Type and confidence:** estimate on our simulation. Low.
- **Affects:** `topics/ROBOTSTOP.md`, "Which joints should share a branch".

### 12. A joint cut alone has less stored energy to wait for its brake

- **Claim:** six joints on a cut leg share their capacitors. A single cut joint has only its own.
- **By hand:** one drive gives ½ × 1.2 mF × (37.8² – 10²) V² = 0.80 J before moteus's 10 V minimum. A knee holding 32 N·m at a 15:1 gear needs about 26 A and 30 W of winding heat: **about 26 ms**. At 17.3 N·m, 9 W: about 90 ms.
- **The brake needs 24 to 32 ms after somebody orders it.** So a loaded knee may go limp shortly before the brake grips. Lifting the body at the same time makes it shorter.
- **How bad:** probably small. ROBOTSTOP gives 4 mm of free fall in 29 ms. A single supply wire cut on the virtual joint moved the hand 14 mm in the middle and 244 mm at worst beyond a healthy stop ([VIRTUALJOINT](../../topics/VIRTUALJOINT.md) line 85).
- **What it asks for:** the board must read the voltage behind *each* switch and close that brake within a few ms.
- **Type and confidence:** estimate. Medium: friction would help, the board's own use would hurt.
- **Affects:** any joint-switch design, `topics/VIRTUALJOINT.md`.

### 13. Outside evidence supports braking a failed joint, not leaving it free

- **Claim:** a trained humanoid policy survived far more often with a locked joint than with a powerless one.
- **Value:** average success 0.81 locked and 0.53 powerless. For the knee 0.81 and 0. For hip roll 0.80 and 0. The policy trained without faults mostly failed at the knee: 0.15 and 0. Simulated TOCABI, 4,096 trials, success = 20 s without ending.
- **Source:** TOLEBI, [arXiv 2602.05596v1](https://arxiv.org/html/2602.05596v1), Table II.
- **Type and confidence:** simulation by others. Medium. The robot kept walking, while ours stops. It says nothing about how to cut a supply.
- **What this means:** the brake matters more than the switch. A joint switch without a brake is a powerless joint.
- **Affects:** supports `topics/ROBOTSTOP.md`.

### 14. Makers' patents treat a hard cut as something to delay or soften

- **Honda** ([US 7,262,574](https://patents.google.com/patent/US7262574B2/en), 2004): warns that cutting current on overcurrent can upset the robot's posture. Its switch waits 10 to 20 ms, then chops for 100 to 200 ms, and only then latches off.
- **Sony** ([US 7,023,164](https://patents.google.com/patent/US7023164B2/en), 2003): softens each overloaded joint, but adds up all currents and shuts down the whole machine on a serious overcurrent.
- **Kawasaki** ([US 12,113,469](https://patents.google.com/patent/US12113469B2/en)): cuts common power and lets one shared resistor brake all motors, so the robot folds slowly.
- **Type and confidence:** patents, so vendor claims. High that they say this, low that products do it.
- **What this means:** a joint trip that ignores short surges is as important as the switch. Honda's 100 ms is far too slow for a battery short, so two trip levels are needed.
- **Affects:** trip settings in `topics/STOPBOARD.md`.

### 15. We found no published robot with a tested supply switch per joint

- **Closest:** the [Switch quadruped](https://cp-legged-robots.github.io/cplrg-docs/Learn/Hardware/Power-Distribution-Board) has a gate driver and soft start per leg. Its own page lists driver fault monitoring and the "shut off motors" message as not implemented.
- **Barkour** splits the battery into one plug per leg and uses a separate stop line to the drives ([overview](https://github.com/google-deepmind/barkour_robot/blob/main/docs/hardware_overview.md)). [**RB-Y1**](https://rainbowrobotics.github.io/rby1-dev/hardware/electrical_part.html) cuts all modules together, by its maker's page.
- **How we searched:** five web searches on robot power boards, e-fuses, joint faults and trips, plus our own list of 54 projects in [ROBOTS](../../topics/ROBOTS.md). Four of those cut motor power, and it names none that does so per joint.
- **Type and confidence:** search result. Medium. Commercial humanoids rarely publish this.
- **Affects:** cost and risk of being first.

### 16. How often humanoids break is known only roughly

- **Value:** one DRC team put its Atlas robot's mean time between failures at "hours or, at most, days".
- **Source:** Atkeson et al., [What Happened at the DRC](http://chenggang-liu.com/publications/jfr-what.pdf), section on hardware failure.
- **Type and confidence:** user report. High as a quote. It covers all causes and gives no share for power electronics.
- **What this means:** expect to need the stop. Do not use chip FIT figures to argue it away.
- **Affects:** `topics/FAULTTREE.md`.

## Contradictions with our pages

| Page and line | It says | We find |
|---|---|---|
| ROBOTSTOP 111, 122, 128 | Best is "a switch per joint" | The same runs describe reset plus brake with *no* switch (finding 1) |
| ROBOTSTOP 201 | A cut leg's drives live about 0.2 s on their capacitors | Its own formula in `hand.py` line 36, with the 60 W on line 44, gives 6 × 0.5 × 1.2 mF × (37.8² – 8²) / 60 W = 0.08 s. Still longer than 45 ms |
| STOPBOARD 177, rule 4 | Cut the branch if the joint still moves 9 ms after reset | A loaded joint always does. WHOLELEG and ROBOTSTOP show the cut hurts. STOPBOARD lists this as unsolved (point 5) but keeps the rule |
| STOPBOARD 302 against RECOMMENDATION 73 | Precharge 110 ms. A whole leg may share a branch | 110 ms fills six drives to 64% (finding 6) |
| STOPBOARD parts list, U9 | No latch setting | The chip retries by default (finding 8). ARCHITECTURE 140 has it right |
| STOPBOARD 21 against ROBOTSTOP and WHOLELEG | A heavy branch feeds 2 joints | The fall counts are for 6 joints on a leg, and 3 in WHOLELEG. Two-joint leg branches were not scored |
| WHERE-CUSTOM 17 | A hard short needs a fuse and a branch cut-off | True for a battery short. For one shorted transistor neither helps (finding 3) |
| WHOLELEG 217 | A fuse or trip for each drive might save the neighbours | A fuse cannot, behind a fast leg switch (finding 4) |

## What remains unknown

- **How often a drive shorts the battery** on a robot like ours. This decides whether joint switches pay. We found no field figure.
- **How often an electronic switch trips falsely** near motor drives. We found no published rate.
- **Whether a short at one drive disturbs its neighbours** before its switch opens. Finding 5 is a hand sum.
- **Whether a switch and a reset may act together.** [RESETSTOP](../../topics/RESETSTOP.md) asks for 3 ms between them, or the rail may pass 200 V. STOPBOARD says the open switch still conducts backwards to the battery. If so, that spike may not occur with this kind of switch. Keep the 3 ms until it is simulated.
- **Falls with two joints per branch,** the layout STOPBOARD really draws.
- **The driver chip itself.** Its supply pins are over their speed limit in our simulation (SHORT). Joint switches would copy that problem.

## Experiment cards

*Proposals only. No hardware step here is approved for use. Each needs the owner's written yes first.*

| # | Question | Why it matters | Method | Expected, by hand | Would change our minds | Load | Priority |
|---|---|---|---|---|---|---|---|
| 1 | Does "no cut at all" equal "switch per joint"? | Confirms finding 1, and so the free fix | Repeat ROBOTSTOP's `wires` part with the cut off | Same 5 falls in 39, same robots | Any robot that differs | heavy | **1** |
| 2 | What does a false cut of one healthy joint do? | Finding 11 uses a stand-in | Cut one healthy leg joint at a random moment. Own capacitors only. Brake ordered 5 ms after the voltage drops. 200 robots | 1 to 5% fall | Over 8%: joint switches lose to leg switches | heavy | **2** |
| 3 | How far does the shared supply fall when one drive shorts? | The case for fast switches | Circuit model: pack 5 to 45 mΩ, 24 drives, one shorted. Compare fuse, leg switch and joint switch | Fuse: below 10 V for 1 to 2 ms. Switch: under 1 V dip | Fuse case stays above 10 V: joint switches lose their main argument | light | **3** |
| 4 | Can current replace "still moving" as the reason to cut? | Rule 4 | Replay the virtual joint's faults with the new rule | No cut in reset-curable faults. A cut in every stuck-output fault | One stuck output missed for over 5 ms | heavy | 4 |
| 5 | Does precharge by voltage work for 1, 2, 3 and 6 drives? | Finding 6 | Circuit model, then a bench supply with a current limit and bare capacitors, no motor | 54, 108, 162 and 324 ms | Drives draw so much while waking that the voltage stalls | light, then hardware | 5 |
| 6 | Reset and cut at the same instant, with the switch's reverse path | Could remove the 3 ms delay | RESETSTOP's stuck-drive case plus the switch's body diode and 2 µH | Rail stays near battery + a few volts | Over 54 V | light | 6 |
| 7 | How often does a trip fire on healthy work? | False cuts | Log supply current of one drive on the bench for hours, with the switch's output unconnected | None above twice the 39 A peak | One in 100 hours | hardware | 7 |

## Sources opened

| Source | What was read |
|---|---|
| TI SLUSEE5E Rev. E, TPS4811-Q1 (stored) | Pins pp. 5–6, inrush and precharge pp. 19–21, overcurrent, retry and latch pp. 23–25 |
| [TI SFFS364](https://www.ti.com/lit/pdf/SFFS364), TPS4811-Q1 failure rates | Whole document: rates, failure shares and pin faults, pp. 4–9 |
| TI LM5066I data sheet (stored) | Section 8.3.9 only |
| [TI SLVA673](https://www.ti.com/lit/pdf/SLVA673), hot swap design | Section 2.2, start-up and start into a short. Large capacitors make a slow, limited start necessary |
| [TI SLVAE07](https://www.ti.com/lit/pdf/slvae07), parallel transistors | Pp. 3–5. At start-up each parallel transistor must survive as if alone, which supports a separate precharge transistor |
| moteus docs and firmware (stored) | Electrical setup, fault 34, hardware limits, undervoltage fault |
| Power board posts from the maker's blog, through a mirror | Capacitance limits of 400 and 4,000 µF, limits of a simple precharge resistor |
| TOLEBI, arXiv 2602.05596v1 | Fault model and Table II |
| [arXiv 2402.08996](https://arxiv.org/pdf/2402.08996), Solo8 leg faults | Survival method. Its rates are only in a plot, so none are quoted |
| Atkeson et al., What Happened at the DRC | Passages on hardware failure |
| Honda US 7,262,574 and US 7,148,645, Sony US 7,023,164, Samsung US 8,896,254 and US 8,549,950, Kawasaki US 12,113,469 | Descriptions, read through a page-to-text tool, the longer ones not to the end. The first Samsung patent offers coast, brake and hold modes after losing the battery. The second has no switch. US 7,148,645 is about lost messages |
| Switch quadruped, Barkour and RB-Y1 hardware pages | Power boards |
| Our pages and code | ROBOTSTOP, STOPBOARD, WHOLELEG, SHORT, RESETSTOP, FAULTTREE. Parts of ARCHITECTURE, VIRTUALJOINT, FALSESTOP, RECOMMENDATION, WHERE-CUSTOM and ROBOTS. `robotstop/plant.cpp`, `__init__.py`, `hand.py`, `joint/outside/data.py`, `faulttree/params.py` |

**Could not open:** MIL-HDBK-338B's table of transistor failure shares (a copy on a software maker's site timed out, and the handbook itself was not tried), so the often-quoted share of shorts stays unverified. The power board page of the Open Dynamic Robot Initiative was not at the address we tried.
