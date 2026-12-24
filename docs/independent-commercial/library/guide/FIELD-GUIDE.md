# Field guide: 52 rules for building a robot joint

**We follow 12 of these 52 rules on paper, partly follow, only plan or cannot yet judge 24, and miss 16. Most misses are a line of text, a hand sum or a cheap part. Often one of our pages knows the trap, and the page a builder follows does not.**

Written 2026-12-23 by merging ten chapters, then corrected after two checks: [sources](CHECK-SOURCES.md) and [use](CHECK-USE.md). Nothing has been built or measured. Figures for "our joint" are simulation or hand estimates.

**Rules 6, 12 and 42 were merged into 5, 8 and 49. Rules 53 to 55 are new.** Old numbers were kept so that links from other pages still work.

## How to use this

1. Before a design step, read only its group: [paper](#a-paper-and-simulation), [mechanics](#b-mechanics), [motor and brake](#c-motor-gear-and-brake), [boards](#d-boards), [control](#e-control), [calibration](#f-calibration-and-precision), [robot](#g-whole-robot), [safety](#h-safety), [testing](#i-testing).
2. Do the sum or check with your own numbers. Ours are examples.
3. Read "Fails when" before relying on a rule.
4. Trust "strong" rules first. "Medium" means one good source, or a number that is partly judgement.
5. Open the chapter named at the end of each rule for the check, the workings and the fix.

**Marks.** † = the chapter's author read the source through a summarising page reader, not the original text. ‡ = read by an earlier agent and not reopened.

**Our joint.** 15:1 gear, 17.3 N·m load, hand 0.4 m out, nine lithium cells (37.8 V full), and a brake on the motor side of the gear.

**Words.** *Play*: free movement before gear teeth touch. *mrad*: a thousandth of a radian, 0.057°. *Inertia*: resistance to starting or stopping a turn. *Shunt*: a small current-measuring resistor. *Kp, Kd, Ki*: the controller's stiffness, damping and summed-error gains. *Kv*: motor speed per volt. **The card below is a design checklist, not a test instruction.** Our [bench procedures](../procedures/README.md) are not approved for use, and nothing here clears a powered test.

## Card for the first joint: ten rules, in order

| When | Do this | Rule |
|---|---|---|
| Before touching | Prop the arm, isolate, check 0 V | 44 |
| Always | Nobody within reach while powered | 43 |
| While building | Glue the encoder magnet at every join | 13 |
| While building | Fit an end stop sized for the fastest possible swing | 10 |
| Before power | Name the part that takes the braking energy | 17 |
| Power on | One new layer at a time, at low voltage | 49 |
| Before tuning | Measure gear play | 14 |
| Before the brake opens | Prove sign, zero and whole motor turn | 29 |
| At every enable | Aim at the measured angle first | 28 |
| Before raising a load | Make the brake carry 1.3 times that load | 18 |

## Fix these seven first

These are the most important gaps. [EASY-WINS](EASY-WINS.md) ranks the cheapest ones instead.

| Do this | Rule | Effort (estimate) |
|---|---|---|
| Correct the simulated arm: 0.705 kg·m² or more, not 0.18 | 2 | Several steps: [repair the scoring first](../specs/virtual-joint-two.md) |
| Raise the start test of the brake from 1.0 to 1.3 times the load, every shift | 18 | Minutes on the page, plus code |
| Compare each joint's angle with a saved one before its brake opens | 29 | About a day |
| Accept only *new* orders as proof that the computer is alive | 27 | 1 to 2 days |
| Size and add a damped end stop | 10 | Half a day |
| Correct the motor temperature setting; it reads about 15 °C low | 16 | About an hour |
| Add shunt sense wires, a surge diode and gate resistors to the stop boards | 21, 22, 23 | About 7 hours |

# A. Paper and simulation

**1. Before a run, write what is already known, the answer you expect, and the decision it could change.**
- **Why:** it catches wrong units and wasted runs. Take the expected answer from outside your own code, because code and test can copy one mistake.
- **Fails when:** several effects interact, or real firmware decides.
- **Strength:** medium; the benefit is unmeasured.
- **Source:** [Machine Design](https://www.machinedesign.com/archive/article/21813426/estimating-fea-results)†, about stress and heat models, not control. [mjbots](https://blog.mjbots.com/2025/07/24/correcting-the-encoder-filter-frequency/): a 100 Hz filter really cut off at 248 Hz.
- **Our status: partly followed.** Expected answers are a project rule. Asking "is it already known?" is not, and 54 of 116 results were. Use [the three questions](SIMULATIONS.md#the-gate-three-questions-before-any-run). *([simulation](simulation.md) 1, [testing](testing.md) 8)*

**2. Check that a load can exist: inertia ≥ (level weight torque ÷ 9.81)² ÷ mass.**
- **Why:** no body has less inertia than its mass packed at its centre.
- **Fails when:** the load is possible but still wrong.
- **Strength:** strong; mechanics.
- **Source:** [Wensing 2017](https://arxiv.org/abs/1701.04395), sections III–IV. The one-joint form is our sum.
- **Our status: missed.** 4.4 kg at 0.4 m needs 0.705 kg·m². Our model used 0.18, so its stopping distances are too short: 98 mm, by hand about 125. One page had noticed that 0.18 is too small for a hip, but nobody carried it over. *([simulation](simulation.md) 2)*

**3. Fit the model to your own actuator: weigh the arm, then friction, then rotor inertia × ratio², then delays.**
- **How:** friction from slow strokes both ways, inertia from fast ones.
- **Why:** on one walking robot, an ideal motor model missed torque by 5.74 N·m and a fitted one by 0.97, on runs neither had seen.
- **Fails when:** you leave the recorded speeds and loads.
- **Strength:** strong for legs, medium for our arm.
- **Source:** [Hwangbo 2019](https://arxiv.org/abs/1901.08652), actuator modelling. [Tan 2018](https://arxiv.org/abs/1804.10332), section V.
- **Our status: cannot tell** until a joint exists. Tests are planned in [BENCHDAY](../../topics/BENCHDAY.md). *([simulation](simulation.md) 3)*

**4. Judge a fit on whole runs it never saw, with the pass mark written first.**
- **Why:** enough free numbers match any one recording. A humanoid's height error was 2.88 mm on fitted poses but 4.54 mm on new ones.
- **Fails when:** the hidden data shares the old blind spot. Add one outside measurement.
- **Strength:** strong.
- **Source:** [Duclusaud 2024](https://arxiv.org/abs/2410.08650), sections V–VI. [Calibration paper](https://arxiv.org/pdf/2507.16369), V-C and V-D.
- **Our status: partly followed.** Data was hidden, but our pass mark rejects a correct model 26% of the time if readings are independent. *([simulation](simulation.md) 4, [calibration](calibration.md) 1)*

**5. Run the three inputs that move your result most at their bad values together, then repeat that run at half the physics step.**
- **How:** single changes give only a quick first ranking. They can miss inputs that act together. Include the weakest brake (long stop) and the strongest (gear load).
- **Why:** single changes never combine two bad values. Halving the step exposes a step that is too coarse.
- **Fails when:** the inputs are wrong. Skip the combining only if the model is proven linear.
- **Strength:** strong for combining, folklore for the ranking, medium for the halving test.
- **Source:** [Saltelli](https://arxiv.org/abs/1711.11359), Figure 4 and the text before it, which argues against single changes. [US 8583285](https://patents.google.com/patent/US8583285B2/en)†: weakest braking profile only; the strong-brake case is ours. [MuJoCo manual](https://mujoco.readthedocs.io/en/stable/computation/index.html)†: a smaller step improves accuracy. The halving test itself is common practice, with no source opened.
- **Our status: partly followed.** The simulated brake never falls below 3.6 N·m; hot, it may give 2.8. The step test passes: 103.01, 102.86 and 102.86 mm at 100, 50 and 25 µs. *([simulation](simulation.md) 5 and 6)*

**6.** *Merged into rule 5.*

**7. Quote a stopping distance with its speed, load, reach and direction.**
- **Why:** without them, two numbers cannot be compared. Example: 0.60 rad and 500 ms for a stretched arm, full 6 kg load, full speed, moving down.
- **Fails when:** the machine is a leg, whose worst case differs.
- **Strength:** strong for the conditions, medium as a yardstick.
- **Source:** [Elite EC66 manual, p. 63](https://www.manualslib.com/manual/1835562/Elite-Ec66.html?page=63)†. [Epson](https://download.epson.biz/robots/us/data/html/VT-B/en/040/040-020/040-020-010.html)†.
- **Our status: partly followed.** Speed is given, but the load fails rule 2. *([simulation](simulation.md) 7)*

# B. Mechanics

**8. Size every part for the largest torque that reaches it, not the motor's torque, and let bearings carry the side load.**
- **Why:** brakes and impacts exceed the motor. By hand, ours are 17 N·m load, 50 motor, and up to 165 when the strongest brake stops the real arm from 4.7 rad/s, without damping.
- **Also:** rate a gear three ways: steady, repeated and emergency. One 5:1 gear lists 50, 70 and 170 N·m.
- **Side load:** a load hanging sideways on the shaft lowers the torque a gearbox can take.
- **Fails when:** a still-load rating is used for shocks, or two bearing sets are out of line.
- **Strength:** strong; medium for side load (one gear maker) and low for our 165.
- **Source:** [REV load ratings](https://docs.revrobotics.com/ion-build/motion/maxplanetary-system/load-ratings)†. GAM catalogue, PDF p. 5 (`docs/datasheets/library/gam-gear-catalog.pdf`).
- **Our status: missed.** The parts list stops at 105 N·m, and one page compares breaking loads with permitted loads. No arm bearing is chosen or drawn.
- **Use 165, not 120, for the output shaft.** At 120 the strongest brake only *begins* to slip; the arm's swing on the gear spring then carries the peak on ([true arm](../followup/true-arm.md), finding 7). The advised 650 MPa steel would bend, so do not order it yet. *([mechanics](mechanics.md) 1 and 6, [motors](motors.md) 5)*

**9. Let screw friction carry the joint, counting 35% less preload, 5% settling and friction of 0.10.**
- **Why:** screws loosen when parts slip sideways. *Preload* is the squeeze a tightened screw keeps.
- **Fails when:** faces are oily or painted. Use 0.20 only for bare metal cleaned by a proven process. Both friction figures are upper limits unless you test.
- **Strength:** strong for the method. The 35% is for dry screws; oiled ones use 25%.
- **Source:** [NASA-STD-5020B](https://standards.nasa.gov/sites/default/files/standards/NASA/B/0/2021-08-06-nasa-std-5020b_final.pdf), pp. 22, 25, 35, 36, 48, 51.
- **Our status: partly followed.** Seven M6 screws give 138 N·m at 0.10, below 165. Add a pin sized for the full load. *([mechanics](mechanics.md) 2)*

**10. Size an end stop for the fastest possible swing plus motor push, then multiply by 1.2.**
- **Sum:** 1.2 × (½ × inertia × speed² + torque × stopping angle) ÷ stopping angle.
- **Why:** a runaway motor keeps pushing, all the way to the stop.
- **Fails when:** the stop is rubber or bare metal, whose peak can be higher.
- **Strength:** strong for energy; medium for 1.2, from one supplier. That supplier calls its results approximate and asks for a safety margin on top.
- **Source:** [HPC shock absorber formulae](https://shop.hpceurope.com/docTech/an/TechAmortisseurDeChocs%2Epdf), PDF p. 2, case 8.
- **Our status: partly followed.** [HOLDARM](../../topics/HOLDARM.md) advises damped stops; none is sized or on the parts list. By hand, with 0.1 rad to stop, the real bench arm needs about 190 N·m **at 4.7 rad/s only**.
- **A runaway is far worse.** 50 N·m pushing over 1 rad gives 50 J, so about 680 N·m, ignoring gravity, friction and the drive's speed limit. Lower the possible speed or give the stop more travel. *([mechanics](mechanics.md) 3)*

**11. No bare set screws and no split washers; use a torque wrench, locked threads and paint marks.**
- **Why:** a set screw bears on one spot. One kept loosening at about 1 N·m.
- **Fails when:** wet threadlocker reaches a brake. Our brake's maker asks for pre-coated screws.
- **Strength:** strong on washers, medium on set screws (one builder).
- **Source:** NASA-STD-5020B (rule 9), p. 84. mayr B.8981.EN, section 9.1, p. 23 (`docs/datasheets/library/`). [Build log](https://blog-575.pages.dev/2019/01/11/pinions-set-screws-and-glue).
- **Our status: followed on paper.** The coated rotor screws are not yet named. *([mechanics](mechanics.md) 4)*

**12.** *Merged into rule 8.*

**13. Glue the encoder magnet at every join.**
- **Why:** the drive steers current by it. With 20 pole pairs, a 4.5° slip leaves no torque; further slip pushes backwards.
- **Fails when:** heat softens the glue.
- **Strength:** medium to strong; the drive maker requires it.
- **Source:** [moteus calibration troubleshooting](https://mjbots.github.io/moteus/troubleshooting/calibration), "Sense magnet issues" (`docs/troubleshooting/calibration.md:25`).
- **Our status: missed** on the build pages. *([mechanics](mechanics.md) 7)*

**14. Measure play at the output before tuning the controller or buying a finer sensor.**
- **How:** lock the input and push both ways at two torques. What grows with torque is twist; the rest is play.
- **Why:** motor-side control cannot remove play. 10 mrad is 4 mm at 0.4 m.
- **Fails when:** gravity holds the teeth on one side and hides it. For moves, that helps: finish from the side gravity loads.
- **Strength:** strong. The worst of six new printed actuators had 23 mrad.
- **Source:** [Berkeley Humanoid Lite](https://arxiv.org/html/2504.17249v1)†, IV-E. [Four-arm calibration](https://arxiv.org/html/2503.12584v1)†, Table I: the arm with play kept 2.7 mm of error on new poses. [KR30 study](https://arxiv.org/pdf/2601.16638v1), section IV, approached from one side to avoid play, so it backs only the "Fails when" line.
- **Our status: partly followed.** A test is written, but bench day passes 32 mrad (13 mm) and lets a joint lift even if play fails. *([mechanics](mechanics.md) 5, [calibration](calibration.md) 4, [precision](precision.md) 2)*

# C. Motor, gear and brake

**15. Hold at no more than 0.7 of continuous current, and bolt the motor to a metal limb.**
- **Why:** at the worst standstill angle one phase carries the sine's peak. By our arithmetic it then makes twice its average heat, and 1/√2 is 0.71. On one quadruped, a heatsink tied to the leg raised running time from 10 to 30 minutes.
- **Fails when:** the joint moves only briefly, the limb is plastic, or the maker gives a locked-rotor rating.
- **Strength:** strong for heat; medium for 0.7, our arithmetic.
- **Source:** [SEW](https://download.sew-eurodrive.com/download/html/33348626/en-EN/55360635147.html)† gives the peak current, but about the drive's transistors. [Overheated knee](https://arxiv.org/html/2603.01631v1)†, IV-B, shows only that a walking robot's knee can overheat in 7 minutes with 3 kg on board. [Quadruped](https://arxiv.org/html/2503.14255v1)†.
- **Our status: partly followed.** 13.9 A against 28 A passes on paper. Metal mounting is on no main page. *([motors](motors.md) 1, [robot](robot.md) 5)*

**16. Above twice the continuous current, limit by time; do not trust the case sensor alone.**
- **Why:** copper heats faster than the case. In one model, 4 times the torque (16 times the heat) took the winding to 130 °C in 25 s, with the case near 30 °C. At twice the torque it took about 140 s.
- **Fails when:** current stays below continuous; a correct sensor is then enough.
- **Strength:** strong for the lag, medium for "twice". Tested: a small motor failed in 27 s at 40 A but survived 220 s at 20 A.
- **Source:** [Machine Design](https://www.machinedesign.com/sensors/recognizing-motor-temperature-sensor-limitations)†. [REV locked-rotor test](https://docs.revrobotics.com/brushless/neo/locked-rotor-testing)†.
- **Our status: missed.** A real 110 °C would read about 95 °C. Set `servo.motor_thermistor_ohm` to about 15,800 and prove it with three resistors. *([motors](motors.md) 2)*

**17. Name the part that absorbs braking energy when the battery is full or disconnected.**
- **Sum:** compare ½ × inertia × speed² with ½ × C × (V_limit² − V_full²).
- **Why:** a braking motor is a generator. By hand, 1,000 µF from 37.8 to 54 V takes 0.74 J; our corrected arm and rotor at 10 rad/s hold about 42 J (½ × 0.833 × 10²).
- **Fails when:** motion is slow enough for the windings to burn it.
- **Strength:** strong.
- **Source:** [TI SSZTCH8](https://www.ti.com/document-viewer/lit/html/SSZTCH8/GUID-DE5BCF99-20E7-4AEE-9B5E-6868089AF0F8), figure 1. moteus `docs/guides/electrical-setup.md:104-108`: at most 8 cells for sharp braking, unless a battery that can charge is always attached.
- **Our status: partly followed; the 8-cell advice is broken for a reason.** Nine cells give speed on an empty battery. The clamp is untested and its resistor not finally chosen, so do not buy the pack yet. *([motors](motors.md) 3, [boards](boards.md) 5)*

**18. Make the brake feel 1.3 times its load, gravity included, at least every 8 hours or shift.**
- **Why:** a worn or greasy brake still clicks on time.
- **Fails when:** the gear breaks. The test proves holding, not stopping. Stop with the motor when it works.
- **Strength:** strong for vertical factory axes; for us a choice.
- **Source:** [DGUV FBHM-005](https://publikationen.dguv.de/widgets/pdf/download/article/4334), table 2, items 2.2 and 2.3.
- **Check:** 22.5 N·m at the joint, or 1.5 N·m at the brake, arm hanging, nobody in reach.
- **Our status: partly followed.** [Bench day](../../topics/BENCHDAY.md) asks 3.6 N·m at the motor, about 3 times the load. The start test in [STOPBOARD](../../topics/STOPBOARD.md) asks for only 1.0 times.
- **The robot's knee has no margin.** By hand a deep crouch needs 40 to 43 N·m, and the size 80 brake above 100 °C gives 42. Keep that brake below 80 °C or fit size 90 ([brake sizes](../followup/brake-sizes.md)). *([motors](motors.md) 4, [safety](safety.md) 3, [testing](testing.md) 6)*

**19. Use the smallest gear ratio that passes holding heat.**
- **Why:** doubling the ratio quarters holding heat but makes the rotor feel four times heavier.
- **Fails when:** an extra gear stage adds friction and play.
- **Strength:** strong for the squares (our arithmetic), medium as a recipe.
- **Source:** [MIT Cheetah actuator paper](https://fab.cba.mit.edu/classes/865.18/motion/papers/mit-cheetah-actuator.pdf): II-B for the trade between heat and inertia, III-C for choosing the smallest ratio that gives the torque.
- **Our status: followed.** 15:1 passes our bad day by only 1%. *([motors](motors.md) 6)*

**20. Measure torque per ampere against known weights, near zero and near full load, and average the up and down currents.**
- **Why:** friction adds current going up and saves it going down. Iron also fills with magnetic field: one actuator fell from 0.147 to 0.125 N·m/A at 20 A.
- **Fails when:** the gear wastes much power. By hand, the average reads 13% high at 60% efficiency.
- **Strength:** strong to measure; the loss varies by motor.
- **Source:** [Actuator paper](https://arxiv.org/pdf/2110.01562), III-C.
- **Our status: followed as a plan.** Report both directions and both loads separately. *([motors](motors.md) 7, [calibration](calibration.md) 3, [precision](precision.md) 6)*

# D. Boards

**21. Take shunt sense wires from inside its own pads.**
- **Why:** solder and copper added 18 to 35% to shunts of 0.5 to 2 mΩ. One maker's better layout cut its error from 18% to 2%.
- **Fails when:** the error is amplifier offset or shunt tolerance. Follow the shunt maker's drawing.
- **Strength:** strong; three independent measurements.
- **Source:** [ROHM](https://fscdn.rohm.com/en/products/databook/applinote/common/pcb_layout_guide_for_sensing_circuits_using_shunt_resistors_an-e.pdf), pp. 3–4: 18% at 2 mΩ. [ODrive](https://discourse.odriverobotics.com/t/current-sense-scale-error/321)†: 35% at 0.5 mΩ. [Analog Devices reprint](https://www.radiolocman.com/review/article.html?di=655891)†, table 1: 22.8% at 0.5 mΩ.
- **Our status: missed.** STOPBOARD gives no sense layout for 0.25 mΩ, where the same copper would matter more. *([boards](boards.md) 1)*

**22. Protect both sides of any switch that cuts current.**
- **Why:** wire current cannot stop at once. The battery side jumps up; the load side swings below ground. By hand, 0.5 µH at 293 A holds 21 mJ.
- **Fails when:** speed of change is the limit; diodes limit height only.
- **Strength:** strong physics; guidance from one maker.
- **Source:** [TI TPS4811-Q1](https://www.ti.com/lit/ds/symlink/tps4811-q1.pdf), PDF pp. 38 and 40.
- **Our status: half missed.** The output has diodes; the input has no surge diode. *([boards](boards.md) 2)*

**23. Keep every power switch off when its controller is dead: 5.1 to 20 kΩ from gate to source.**
- **Why:** unpowered outputs float, and stray charge can turn a transistor on.
- **Fails when:** the transistor is already shorted. "Off" also drops a loaded joint until its brake grips.
- **Strength:** strong physics; both sources are one maker.
- **Source:** [UCC21330](https://www.ti.com/document-viewer/UCC21330/datasheet/GUID-18D74DA0-8727-4BAE-A55E-4595F522973B). [SLVAF66](https://www.ti.com/lit/pdf/slvaf66), section 6.2, PDF p. 18.
- **Our status: partly followed.** Logic is covered; Q6–Q9 have no gate resistor in either parts list. *([boards](boards.md) 3)*

**24. Never connect a live supply without pre-charge, and size the pre-charge resistor for a short.**
- **Why:** cable and low-loss capacitors ring. 24 V peaked at 57 V with 10 µF and 1 µH.
- **Fails when:** a joint is plugged in later, beyond the pre-charge.
- **Strength:** strong.
- **Source:** [Linear Technology AN88 reprint](https://www.radiolocman.com/review/article.html?di=665593), table 1.
- **Our status: partly followed.** [Leg power](../specs/leg-power.md) ends by measured voltage. STOPBOARD still uses a fixed 110 ms. *([boards](boards.md) 4)*

**25. Keep supply ceramic capacitors about 5 mm from board edges, and clear of screws and connectors.**
- **Also:** ask for routed board edges, not scored and snapped ones, and turn the capacitor parallel to the edge.
- **Why:** bending cracks them, and a cracked one can short the battery.
- **Fails when:** the board is too small; use flexible-ended parts there.
- **Strength:** strong on placement. The distance is a guide, not a proven limit.
- **Source:** [Vishay 49088](https://www.vishay.com/docs/49088/49088_technicalpaper.pdf), PDF p. 2. [moteus maker](https://blog-575.pages.dev/2020/05/15/more-mlcc-learning/)†: 8 of the first 40 boards failed, most likely cracked when separated from their panel.
- **Our status: missed** in STOPBOARD. *([boards](boards.md) 6)*

**53. Put a fuse first after battery plus, with a direct-current rating above the full pack voltage.**
- **Why:** branch fuses cannot clear a short ahead of them. Many car-type fuses are rated 32 V, below our 37.8 V, and may not stop the current.
- **Fails when:** the short current exceeds the fuse's breaking rating, or an arc keeps the current below the melting level.
- **Strength:** strong. Makers' specifications; the guide is written for large battery stores.
- **Source:** Mersen, Application Guide for Energy Storage, PDF p. 13, a summary of American code (`docs/datasheets/library/mersen_bess_guide.pdf`). Littelfuse MIDI 498 sheet: 32 V DC, 1,000 A (`docs/datasheets/littelfuse_midi_498.pdf`).
- **Check:** read the DC voltage and breaking current on the fuse's sheet. A minute.
- **Our status: partly followed.** [SHORT](../../topics/SHORT.md) rejects the 32 V part and asks for a main fuse. The board drawing has none, and no size is supported yet.

**54. Put 120 Ω at both ends of the data bus, and nowhere else.**
- **Why:** an open end reflects the signal, and the errors look like random drive faults. The *bus* is the shared pair of data wires.
- **Fails when:** side branches are long. The standard advises at most 0.3 m at 1 Mbit/s; moteus data runs faster.
- **Strength:** strong; the chip maker and the drive maker agree.
- **Source:** [TI SLLA270](https://www.ti.com/lit/an/slla270/slla270.pdf), sections 4.5 and 4.8. moteus `docs/reference/pinouts.md:25-36`: its drives contain no resistor, and a run over 0.5 m likely needs both ends.
- **Check:** power off, high to low should read about 60 Ω, because two 120 Ω resistors sit in parallel. A minute.
- **Our status: missed.** We found no mention on any main page.

# E. Control

**26. Put a deadline in every drive, and choose hold, damp or off for each joint.**
- **Sum:** time limit = acceptable travel ÷ speed. That covers only the travel before the drive reacts; then add the slowing distance.
- **Why:** a timer in the computer cannot help once the link is dead.
- **Fails when:** the drive is dead, or the limit is shorter than normal computer pauses.
- **Strength:** strong; no source gives a universal time.
- **Source:** moteus `fw/bldc_servo_structs.h:644-654`: 0.1 s, then damping. [Runaway report](https://discourse.odriverobotics.com/t/last-input-vel-command-issue/10145)‡. [DARPA teams' paper](http://chenggang-liu.com/publications/jfr-what.pdf), p. 11.
- **Our status: followed on paper.** 50 ms, then slow and hold: about 50 mm at 1 m/s. 20 ms stopped healthy simulated arms. *([control](control.md) 1, [safety](safety.md) 6)*

**27. Let only a new order restart the deadline.**
- **Why:** a timer notices silence, not a stuck sender repeating one old order.
- **Fails when:** the order number counts on while the planner hangs, or a new order is wrong.
- **Strength:** strong.
- **Source:** [OPC UA Safety, 7.2.2.5](https://reference.opcfoundation.org/specs/OPC-10000-15/7.2.2.5)†.
- **Our status: missed.** One old order, repeated for ever, keeps our drive running. A [new order format](../specs/order-format.md) is written but not adopted. *([control](control.md) 2)*

**28. At every enable, aim at the measured angle first.**
- **How:** target = measured angle, speed 0, old sums cleared, gravity torque on before the brake opens.
- **Why:** no error, no jump. At 400 N·m/rad, a target 20° away asks for 140 N·m.
- **Fails when:** the measured angle is wrong (rule 29).
- **Strength:** strong for the target, though mostly from one project. Clearing old sums and adding gravity torque first are our additions.
- **Source:** [ODrive changelog](https://github.com/odriverobotics/ODrive/blob/master/CHANGELOG.md)†, 0.4.7, 0.5.2, 0.5.3 and 0.5.5, for resetting the target only. moteus `docs/guides/control-modes.md:20`.
- **Our status: partly followed.** The restart list sets the motor turn again before any order, but names no first target. *([control](control.md) 3)*

**29. Prove sign, zero and whole motor turn before the brake opens.**
- **Why:** a motor sensor reads the same every turn, so one wrong turn moves the zero by 360° ÷ ratio. One reversed sign drives a loop away from its target.
- **How:** compare an output sensor with a saved angle or known pose. The saved angle may refuse a start, never set the angle.
- **Fails when:** two wrong signs cancel, or error plus play exceeds half a step (12° at 15:1).
- **Strength:** strong; exact geometry.
- **Source:** [Solo robot homing](https://open-dynamic-robot-initiative.github.io/robot_interfaces_solo/doc/homing.html)† for the wrong turn. [NASA GSFC-STD-1000 Rev I](https://standards.nasa.gov/system/files/tmp/GSFC-STD-1000RevI_Approved_0.pdf), rule 1.07, p. 11, for the sign.
- **Our status: partly followed.** Bench day tests the sign, and two pages describe the one-turn trap. The saved-angle check is not built. A one-turn slip, 24° or 168 mm at the hand, passed on 16 of 16 simulated machines. *([control](control.md) 4, [calibration](calibration.md) 8, [testing](testing.md) 4)*

**30. Keep the loop slower than the gear spring: crossover below √(gear stiffness ÷ arm inertia) ÷ 2π.**
- **How:** print both frequencies for each joint. If they are within a factor of 2, stop and measure the stiffness. The factor 2 is our judgement.
- **Why:** above the spring's frequency, the arm stops following the motor. *Crossover* is roughly the fastest change the loop corrects.
- **Fails when:** a notch filter removes the resonance.
- **Strength:** strong for direction. No opened source gives a safe fraction.
- **Source:** [Beckhoff](https://infosys.beckhoff.com/content/1033/te5960_tc3_autotuning/16806690315.html)†.
- **Our status: missed.** By hand with the real 0.705 kg·m² arm, crossover is 4.2 Hz. The spring sits at 7.6 Hz, or 4.8 Hz with the kit's aluminium shaft. Both are inside the factor 2, so measure stiffness first. The older 8.9 against 15 Hz used the impossible arm. *([control](control.md) 5)*

**31. Calculate damping from total inertia, and run it in the drive: Kd = 2ζ√(Kp × J).**
- **Where:** J is the arm plus rotor × ratio², and ζ, the damping ratio, is 0.7 to 1. At 0.7, keep Kp ÷ Kd below about 1 ÷ (4 × delay).
- **Why:** late damping pushes instead of resisting.
- **Fails when:** pose or payload changes J, or sensor noise limits Kd.
- **Strength:** strong; medium for the delay limit, our derivation.
- **Source:** *Modern Robotics*, p. 423 ([PDF](https://hades.mech.northwestern.edu/images/archive/7/7f/20170504034625!MR.pdf)). [Zhao](https://arxiv.org/abs/1501.02854)†, abstract.
- **Our status: partly followed.** The method is used, but with a 0.70 kg·m² arm today's Kd gives only ζ = 0.43. **Do not simply raise it:** the right Kd, 25.5 instead of 15.5 N·m·s/rad, also lifts crossover from 4.2 to 5.4 Hz, above the aluminium shaft's 4.8. Settle rule 30 first, then choose Kp and Kd together. *([control](control.md) 6)*

**32. Send gravity torque first and add an integral last: sag = leftover torque ÷ Kp.**
- **Why:** with Kp and Kd alone, only error makes correcting torque. 1 N·m at 400 N·m/rad is 1 mm at 0.4 m.
- **Fails when:** the payload is unknown. Slow, precise moves may need a small, capped integral, which can hunt inside the play.
- **Strength:** strong.
- **Source:** *Modern Robotics*, pp. 425 and 432. moteus `docs/guides/control-modes.md:243-250`.
- **Our status: followed for gravity.** Ki is 0 on purpose, so friction can leave about 2.7 mm. A small capped Ki is untested. *([control](control.md) 7, [precision](precision.md) 4)*

# F. Calibration and precision

**33. Calibrate the motor angle unloaded, and question a Kv more than 10% off its label.**
- **Why:** load drags the rotor off the commanded angle. moteus derives torque per ampere from Kv, so the error carries over.
- **Fails when:** Kv is typed in by hand.
- **Strength:** strong for unloaded; the 10% is our choice.
- **Source:** moteus `docs/troubleshooting/calibration.md` and `fw/bldc_servo.cc:318-323`. [Maker's Kv tests](https://blog.mjbots.com/2025/04/24/improving-motor-constant-calibration-in-moteus/)†: often within 5%, worst 40%.
- **Our status: half missed.** The motor is bare, but the pass sign is only "spins both ways". *([calibration](calibration.md) 2)*

**34. Correct joint zeros first; free link lengths only if new poses improve.**
- **Why:** lengths can trade against each other unseen. In one test, freeing all geometry from touch alone gave 224 mm.
- **Fails when:** printed links have real length errors. A full fit can then win. With a 6 kg load, one factory arm's 0.979 mm fell to 0.849 with base, tool and zeros, and to 0.329 with a 34-number model.
- **Strength:** strong as an order of work, not as a claim that zeros are enough.
- **Source:** [Humanoid calibration](https://ar5iv.labs.arxiv.org/html/2012.07548)†, 5.4 and 5.6. [Thesis](https://espace.etsmtl.ca/909/2/NUBIOLA_Albert-web.pdf), abstract, Tables 5.4 and 7.7.
- **Our status: partly followed.** [CAPSTONE](../../topics/CAPSTONE.md) advises learning joint offsets first: in simulation, carry error fell from 3.1 to 0.7 mm. No bench step exists. *([calibration](calibration.md) 5, [precision](precision.md) "Disagreements settled")*

**35. After zeros, correct for twist: torque ÷ measured stiffness.**
- **Why:** a motor-side sensor cannot see the gear wind up. With 5 or 10 kg on each arm, flex moved a humanoid's hands by 5.1 to 8.1 mm. Its waist alone gave 2.2 to 5.1 of that.
- **Fails when:** the payload is unknown. Output sensors still miss link bending.
- **Strength:** strong that it matters; medium for our size.
- **Source:** [Loaded humanoid paper](https://arxiv.org/pdf/2611.07560), section G.
- **Our status: missed for hand position.** Estimates run from 4 to 11 mm, because the stiffness is unmeasured. *([calibration](calibration.md) 6)*

**36. Warm a strain-gauge force sensor for 30 to 45 minutes, and never zero it in contact.**
- **Why:** readings drift with temperature. Zeroing removes past drift only.
- **Fails when:** something touches it: zeroing hides that load.
- **Strength:** strong for zeroing; the time is one maker's.
- **Source:** [ATI](https://www.ati-ia.com/Library/Documents/DriftExplanation.pdf), p. 1.
- **Our status: partly followed.** Bench day checks zero but lacks the wait. *([calibration](calibration.md) 7)*

**37. Never quote repeatability as accuracy; 1 mrad is 1 mm at 1 m.**
- **Why:** an error that repeats stays hidden. One printed arm repeats to 0.87 mm on average but misses by 8.4 mm.
- **Fails when:** the arm is well calibrated; the gap then shrinks. State the approach direction too.
- **Strength:** strong.
- **Source:** [HELENE arm](https://mdpi.com/2813-6640/3/3/7)†, Tables 4 and 5.
- **Our status: missed.** We have a simulated reach error but no hand-position test on hardware. *([precision](precision.md) 1 and 3)*

**38. Without a sensor beyond the gear, never claim force finer than the friction band.**
- **Why:** a stuck gear gives one current for many outside forces.
- **Fails when:** motion is steady and friction is fitted.
- **Strength:** strong.
- **Source:** [Sensor against current](https://arxiv.org/html/2510.10843v1)†, V-B: 0.032 against 0.164 N·m error. [Friction model](https://arxiv.org/html/2606.15997)†, Table II.
- **Our status: planned.** We estimate ±1.5 to ±6.7 N at the hand; write it beside every force taken from current. *([precision](precision.md) 5)*

**39. Never write a noise figure without its bandwidth and RMS or peak.**
- **Why:** even noise grows with the square root of bandwidth. From 300 Hz to 10 kHz is 5.8 times.
- **Fails when:** the disturbance is hum or drift.
- **Strength:** strong; arithmetic.
- **Source:** arithmetic, worked in [our comparison](../blind/c1-noise-COMPARE.md); no outside source is needed.
- **Our status: missed once.** [SHOWDOWN](../../topics/SHOWDOWN.md) sets 14 mA per reading beside a slow limit. *([precision](precision.md) 8)*

# G. Whole robot

**40. Keep one weight table with a growth allowance on each guessed part, plus 15% spare on the total early, 10% at preliminary design and 5% at final design.**
- **Also:** redo the torque sums whenever weight grows 5%. Winding heat follows torque squared, so 5% more weight makes 10% more heat.
- **Why:** guesses grow. The spare covers what nobody thought of, so it comes on top of the allowance.
- **Fails when:** the design is only a sketch. Ours grew 45%.
- **Strength:** strong for the table; medium for the percentages (spacecraft); the 5% trigger is judgement.
- **Source:** NASA GSFC-STD-1000 (rule 29), Table 1.06-1 and its notes, p. 10.
- **Our status: partly followed.** Added weight was counted, from 30 to 43.5 kg, but in no single table. By hand, guessed gear and brake weights hide about 2.8 kg in eight heavy joints. *([robot](robot.md) 1)*

**41. Clamp the cable on both sides of every moving joint; no plug may carry force.**
- **Why:** a momentary break causes voltage spikes that can destroy the drive.
- **Fails when:** the clamp forces a sharp bend.
- **Strength:** strong: the drive maker and one 25 kg robot.
- **Source:** moteus `docs/guides/electrical-setup.md:46-50`. Quadruped paper (rule 15)†, II-C and IV-A3.
- **Our status: missed** on the build pages. *([robot](robot.md) 3)*

**42.** *Merged into rule 49.*

# H. Safety

These rules do not make a machine safe, and this is not a safety assessment.

**43. Keep everyone out of reach of a powered joint.**
- **If a sensor does the stopping:** distance = 1.6 m/s × total stopping time, plus 0.85 m if an arm can go unseen, plus the sensor's own error and detection size.
- **Example from the source:** 1.6 × 0.3 s = 0.48 m, plus 0.85, 0.05 and 0.07, gives 1.45 m.
- **Why:** distance has no electronics to fail.
- **Fails when:** the robot walks or falls.
- **Strength:** strong.
- **Source:** [NIOSH](https://stacks.cdc.gov/view/cdc/230667)†: in 78% of 41 US deaths (1992 to 2017), a self-powered move struck someone. [FBHM-072](https://publikationen.dguv.de/widgets/pdf/download/article/5235), 2.3. [29 CFR 1910.217](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.217)† uses the same 1.6 m/s, for mechanical power presses.
- **Our status: followed.** *([safety](safety.md) 1)*

**44. Prop the arm, then isolate the supply, then touch.**
- **Why:** gravity stays when power goes. A stop button does not isolate; check for 0 V.
- **Fails when:** the stand cannot carry the load.
- **Strength:** strong; three authorities.
- **Source:** [HSE L22](https://www.hse.gov.uk/pubns/priced/l22.pdf), paragraphs 195 and 198. [29 CFR 1910.147](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.147)†. DGUV FBHM-005 (rule 18), table 1.
- **Our status: followed, one gap.** Removing a motor also removes its brake; BENCHDAY does not say so. *([safety](safety.md) 2)*

**45. On our robot, clearing a stop never starts motion.**
- **Why:** whoever clears the fault may be in danger. A reset only allows a start; a person commands it separately.
- **Fails when:** that person cannot see the whole area.
- **Strength:** strong as the normal rule. "Never" is our choice and stricter than the sources: factory robots may resume by themselves after a monitored stop, once the space is proven empty.
- **Source:** HSE L22 (rule 44), paragraph 165: a reset should not normally restart the machine. [OSHA manual](https://www.osha.gov/otm/section-4-safety-hazards/chapter-4)†, VI.6 for the exception, and V.4, example 4, for a worker struck when a sensor restarted a robot.
- **Our status: followed in the program.** The board design still lacks the start button. *([safety](safety.md) 4)*

**46. Put the watchdog on another chip, feed it only when every task has reported, and close the brake before the reset.**
- **Why:** a crashed program cannot rescue itself, and a reset drops motor torque at once. A *watchdog* is a timer that acts unless a program proves it is alive.
- **Fails when:** the program runs but is wrong.
- **Strength:** strong for checking tasks, medium for a separate chip. Brake-first is our inference.
- **Source:** Ganssle, 2004 ([mirror](https://madness.tmok.com/~sukovic/old_site/repair/www.ganssle.com/watchdogs.pdf)).
- **Our status: followed, one hole.** If the board loses power, both happen at once and the arm falls until the brake grips. No fix is designed. *([safety](safety.md) 5)*

**47. Leave 25 mm for a finger, 100 mm for a hand and 300 mm for a head, or cover the gap.**
- **Why:** a trapped body cannot move away. Also write how to free someone without the computer.
- **Fails when:** the danger is impact or shearing. Opening a brake may drop the arm.
- **Strength:** strong for gaps, medium for the plan.
- **Source:** [ISO 13854:1996 sample](https://cdn.standards.iteh.ai/samples/22598/44d1054ccf4f41e1adefb8020dbaaa13/ISO-13854-1996.pdf), table 1, a replaced edition. [Etherton and Collins](https://stacks.cdc.gov/view/cdc/205908/cdc_205908_DS1.pdf), pp. 15-16.
- **Also in that table:** 120 mm for an arm and 500 mm for a body.
- **Our status: missed.** No gap list and no plan for freeing someone. *([safety](safety.md) 7)*

**55. Balance-charge a lithium pack, stay with it, and keep every cell between 3 and 4.2 V.**
- **Why:** the pack's total voltage hides one bad cell. *Balancing* evens out the cells while charging.
- **Fails when:** a cell is already damaged; watching does not prevent a fire. The cell maker's own limits come first.
- **Strength:** medium; one university's guidance.
- **Source:** [MIT guidance](https://ehs.mit.edu/wp-content/uploads/2019/09/Lithium_Battery_Safety_Guidance.pdf), section 4.3, printed pp. 4-5.
- **Check:** read every cell's voltage before and after a charge. Ten minutes.
- **Our status: missed** on the main pages. [Battery fires](../battery/fire.md) covers it: a finished pack with its own matched charger, charged off the robot and watched.

# I. Testing

**48. Cause every fault once, plus one wrong setting, and check the end state.**
- **Why:** fault code rarely runs, so its bugs hide. Mishandled errors caused 92% of 48 catastrophic server failures.
- **Fails when:** nobody thought of the fault. Never plant one on a loaded joint.
- **Strength:** strong; the percentage is for servers.
- **Source:** [Yuan 2014](https://www.eecg.utoronto.ca/~stumm/Papers/Yuan-OSDI-14.pdf), Finding 10.
- **Our status: followed on paper.** 128 faults and 26 wrong numbers, but never a weak brake. *([testing](testing.md) 1)*

**49. Add one new layer at a time: board, motor, joint, limb, robot. Start each at low voltage and end it on the real supply.**
- **Why:** a failure then most likely lies in the newest layer.
- **Fails when:** a tight current limit makes the supply sag, or the fault needs the whole robot.
- **Strength:** medium. The order is common practice, with no source opened that compares it with another.
- **Source:** [TI TIDUCL0](https://ti.com/document-viewer/lit/html/TIDUCL0/procedure-for-board-bring-up-and-testing-t4673238-86)†, 8.1.3: no motor at 6 V, then the motor at 8 V with a current limit. Repeating at full voltage is our addition. NASA GSFC-STD-1000 (rule 29), rule 1.08, p. 12, asks for the last stage only: a test of the complete system in its final form.
- **Our status: followed on paper.** 24 V for the first nine bench steps. The first battery run needs its own stage. *([testing](testing.md) 2, [robot](robot.md) 4)*

**50. Test switch-on and switch-off through the real switch, cold, 10 times each.**
- **Why:** a bench supply rising in 150-200 ms hid a 2 ms false pulse that ended a NASA mission.
- **Fails when:** ten clean starts miss a rare case. Use dummy loads first.
- **Strength:** strong for the mechanism, medium for robots. Ten is our choice.
- **Source:** [WIRE report](https://llis.nasa.gov/llis_lib/pdf/1009462main1_0637-mr.pdf), pp. 19-21.
- **Our status: missed.** *([testing](testing.md) 3)*

**51. Time at least ten stops and use the spread: mean + 4.0 standard deviations (ten stops) or + 3.3 (twenty) must fit the limit.**
- **Why:** either covers 99% of stops at 95% confidence. For yes-or-no tests, n clean tries show only a failure rate below 3/n, so 1% needs 300.
- **Fails when:** times are not bell-shaped or conditions change. It misses a brake that never closes.
- **Strength:** strong as statistics, medium for brakes. NIST's formula gives 3.94 and 3.27 by hand; NIST warns that it is rough at ten or fewer.
- **Source:** NIST [7.2.6.3](https://www.itl.nist.gov/div898/handbook/prc/section2/prc263.htm)† and [8.3.1.1](https://www.itl.nist.gov/div898/handbook/apr/section3/apr311.htm).
- **Our status: partly followed.** We time ten closings but do not use their spread. Ten passes alone still admit up to 26% late. *([testing](testing.md) 5)*

**52. Tighten each pass limit by the measurement error.**
- **Why:** a reading on the limit has a 50% chance of being a wrong pass. Moving in by the 95% error cuts that to 2.5%.
- **Fails when:** the error is unknown, or larger than the signal. Then zero can pass.
- **Strength:** strong.
- **Source:** [UKAS LAB 48](https://ukas.com/wp-content/uploads/2023/05/LAB-48-Decision-rules-and-statements-of-conformity.pdf), p. 8 (50%) and p. 9 (2.5%).
- **Our status: followed, broken once for a reason.** Five guessed marks moved outwards. Never do that with a brake limit. *([testing](testing.md) 7)*

# What was dropped, and what is missing

**No chapter is missing.** All ten rule chapters and [SIMULATIONS](SIMULATIONS.md) were read in full.

**The chapters held 75 numbered rules. 19 are now merged into others and 7 were dropped, which leaves 49. The checks added three, so there are 52.** SIMULATIONS has no numbered rules; its three questions became rule 1.

| Dropped | Reason |
|---|---|
| [Simulation](simulation.md) 8: distrust contact models for peak force | Medium; real force was not measured |
| [Boards](boards.md) 7: measure ground shift under load | Medium; one board. Still a planned check |
| [Boards](boards.md) 8: read a connector's temperature rise | Medium; the scaling is our estimate |
| [Robot](robot.md) 2: separate torque margins per load | One spacecraft standard. Its brake warning moved to rule 18 |
| [Robot](robot.md) 6: one bus per limb, six drives at most | The number six is medium. Good practice, and already followed |
| [Robot](robot.md) 7: expect a stop every 6 to 20 hours | Old field vehicles, abstract only. Keep the fault log |
| [Precision](precision.md) 7: largest safe sense resistor, late sample | Matters only for a finger board of our own |

Each chapter also lists rules it had already rejected. Those are not counted here.

# Limits of this page

- **Rules marked † deserve a direct reading** before money or safety depends on them.
- **"Followed" means on paper or in simulation.**
- **Several sources share one origin.** The moteus guides and the mjbots blog count as one voice.
- These rules do not make a machine safe, and this is not a safety assessment.

# Changed after checking

Two checkers raised these points. I settled each at the source or by repeating the sum.

| Rule | What changed | Settled by |
|---|---|---|
| 1, 3, 4, 9, 13, 14, 16, 25, 35, 47, 52 | A missing condition or an exact page added | Sources reopened for 3, 4, 13, 14, 16, 25 and 52. The rest follow the source check |
| 5, 6 | The source argues *against* single changes, so they are now only a first ranking. The energy check had no source and is gone | Saltelli, text around Figure 4; MuJoCo manual |
| 8, 12 | One source for side load, not two. **165 N·m replaces 120 for the shaft** | REV page, build log, and our true-arm sum: 120 is where slipping starts, not the peak |
| 10 | 190 N·m holds at 4.7 rad/s only; a runaway needs about 680 | Sum repeated |
| 15 | The knee paper says nothing about standstill | Paper and SEW page |
| 17 | Arm energy 42 J, not 15, because the old sum used the arm that rule 2 rejects | Sum repeated |
| 18 | Status, and the knee's missing margin | Brake-sizes page |
| 19 | Turned round: use the *smallest* ratio that passes | MIT paper, II-B and III-C |
| 21 | "About as much as the shunt" was wrong | ROHM p. 3–4 and ODrive thread |
| 28 | The source covers resetting the target only | ODrive changelog |
| 30, 31 | Frequencies redone for the real arm; a warning against simply raising Kd | Sums repeated: 4.2 and 5.4 Hz |
| 34 | The 0.849 mm fit also freed base and tool | Thesis, Tables 5.4 and 7.7 |
| 40 | 15% comes on top of an allowance per part | NASA Table 1.06-1, notes |
| 42, 49 | Neither source gives the full order, so both are now one medium rule | NASA rule 1.08; TI page |
| 43 | Full distance formula with its example | FBHM-072, 2.3 |
| 45 | "Never" is our choice, stricter than the sources | OSHA manual, VI.6 |
| 51 | Ten stops are enough if the spread is used | NIST formula |
| 53, 54, 55 | New: battery fuse, bus ends, battery charging | Mersen, Littelfuse, TI, moteus and MIT texts opened |

**Statuses.** Seven "missed" rules (1, 10, 18, 28, 29, 34, 40) became "partly followed", and rule 31 fell from "followed" to "partly". I opened the project lines behind each.

# Not checked

- **Sources I did not reopen.** For HSE L22, Wensing, NASA-STD-5020B, HPC, GAM, *Modern Robotics*, Zhao, Ganssle, ISO 13854, Yuan, WIRE, NIOSH, ATI, the KR30 study (rule 14), REV's locked-rotor test (rule 16), the Analog Devices reprint (rule 21) and several others I rely on the [source check](CHECK-SOURCES.md).
- **Pages marked †** were read through a summarising reader, not in the original.
- **The 165 and 680 N·m, 4.2 to 7.6 Hz and 42 J** are hand sums on unmeasured inputs. Gear stiffness is borrowed from another machine.
- **Other pages still carry old values.** [motors](motors.md) line 35 says 15 J, [control](control.md) rule 5 says 8.9 against 15 Hz, and [gears](../gears/SECOND.md) says 120 N·m and 650 MPa. I may not edit them.
- **The "missed" statuses** rest on the use checker's targeted searches. A rule written in unusual words could have escaped.
