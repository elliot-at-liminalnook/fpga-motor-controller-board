# Stand for one joint: the arm rests on a bolted stop, so a dead brake costs a few degrees. A panel keeps people out

*2026-12-23. Reading and hand sums only. Nothing was built or measured. Not a safety assessment.*

*Superseded in part.* [SECOND.md](SECOND.md) and [REPORT.md](REPORT.md) rule where they differ:
- The TR76-46 is **not** a pad for a 60 A runaway. The pad table below leaves out the push during the squeeze.
- The forces in finding 3 are averages. Peaks are about 3 times higher. The torque sensor, safe to 120 N·m, is weaker than the gear.
- The strap with 10 mm of slack is withdrawn. It goes tight before the arm reaches its stop.
- 5° is for holding and lowering tests only.

## The answer

**Assume the brake fails every time, and build the stand so that this is dull.** Six parts do it.

1. **A lower stop that moves with the test.** For every holding test, bolt it 5 degrees below the arm. A dead brake then drops the hand 35 mm and puts 1.5 J into the pad. From level to hanging it would be 17.3 J.
2. **An upper stop too.** A drive that runs away can push the arm up. A narrow window also limits how much energy the motor can add.
3. **Both stops touch the arm itself.** Not the motor, gear, brake or torque flange. A broken coupling then changes nothing, because arm, bearings and stop still belong together.
4. **Long, soft pads.** A short, hard stop catches the arm but can break the gear, because the motor's rotor wants to keep turning (finding 3).
5. **A fixed polycarbonate panel around the whole swing, with people outside it.** 6 mm is well above our energies in published tests. Acrylic is not a substitute (findings 5 and 6).
6. **A pin for hands-on work.** With the supply off, it locks the arm to the frame before anybody loosens anything.

**No counterweight for the first joint.** Use a lighter test weight instead. It gives the same small torque with less mass, one pinch point fewer, and nothing extra to come loose.

**A strap is only a last retainer.** It keeps a broken-off arm or weight inside the panel. With slack, ordinary lifting webbing stops the arm so abruptly that it can break the gear (finding 7).

**The brake is not what protects people on this stand.** It is one of the things being tested. That is evidence *against* treating a brake or a stop board as a condition for safe first tests. The stand, the panel and the distance come first.

### Words

- **Stop:** a solid part that the arm runs into. **Pad** or **damper:** the soft piece on it.
- **Window:** the angle between the lower and the upper stop.
- **Runaway:** the motor drives on although nobody asked.
- **Rotor:** the turning part of the motor. Through 15:1 gears it feels 15² = 225 times heavier.
- **Polycarbonate / acrylic (PMMA):** two clear plastics that look alike. The first bends, the second shatters.

## A layout for our joint (proposal, not drawn)

| Part | What we suggest | Why |
|---|---|---|
| Frame | Two side plates on one base, bolted to a heavy bench or the floor | The stop's blow goes into the frame. At 225 N·m and a 0.4 m wide base the bolts see about 560 N |
| Arm's own bearings | Two, in the side plates | The gear's maker warns against side loads ([PARTS](../../../../independent/commercial/joint/outside/PARTS.md)). The arm must stay in place if the gear shaft breaks |
| Arm | 0.4 m, 4.40 kg at the end for the full 17.28 N·m | Start with 1.1 kg, a quarter of the load: 4.3 N·m |
| Weight | One screw through it and a second, separate retainer | A single loose screw must not free it |
| Stop holes | A row in **both** side plates, every 5 degrees, on a 0.3 m radius | Stop carried at both ends |
| Pads | About 35 J each for falls. Larger if the window is wide, see the table below | |
| Service pin | Through both plates and the arm, at 0.15 m radius, rated for 105 N·m | 105 ÷ 0.15 = 700 N |
| Panel | 6 mm polycarbonate on all sides that face people, clamped at all edges in a metal frame | Findings 5 and 6 |
| Strap | From the arm, outside the coupling, to the frame. Slack measured with the arm on the fully squeezed pad, and set again each time the stop moves | Finding 7, [REVIEW](REVIEW.md) |

**The arm should rest on the lower stop whenever the drive is off.** The order below is a proposal, not approved for use, and still undecided ([SECOND](SECOND.md)). To start near level, do not lift the loaded arm. With the supply unplugged and the bus near 0 V, raise the bare arm by hand, set the stop and the pin, and only then fit the weight. Then let the arm rest on the stop, take the pin out, and leave the panel closed before the supply goes on. Reverse the order to take it down.

**How far, how hard** (17.28 N·m level, our sums, friction ignored):

| Gap to the lower stop, arm near level | Hand drops | Energy at the stop, from rest |
|---:|---:|---:|
| 5° | 35 mm | 17.28 × 0.087 = 1.5 J |
| 10° | 69 mm | 3.0 J |
| 20° | 137 mm | 5.9 J |
| 90°, no stop | 0.4 m down, 0.4 m across | 17.3 J |

An arm that is already moving brings more. At 4.7 rad/s that is 0.5 × J × 4.7² = 3.4 J with the model's inertia, or 9.2 J with the weight at the hand. J is the inertia of everything that turns: 0.308 or 0.83 kg·m² ([bench safety](../bench/safety.md)).

**Which pad for which window.** At the 60 A setting the motor gives 60 × 0.083 × 15 = 74.7 N·m. Energy added is at most torque times angle. Gravity is included where it helps.

| Case | Most energy | A pad that is listed for it |
|---|---:|---|
| Holding test, 5° gap, no runaway | 1.5 J | Any below |
| Fall from level | 17.3 J | ACE TR67-40: 23 J, 40 mm stroke |
| Runaway from hanging to a stop at 30° | 74.7 × 0.524 − 2.3 = 37 J, or 47 J with the squeeze | Not the TR76-46: 34.5 J, 43 J as an emergency stop, 46 mm |
| Runaway through a 20° window, downwards | (74.7 + 17.3) × 0.349 = 32 J, or 46 J with the squeeze | Not the TR76-46. Narrow the window and lower the current |
| Runaway at full 24 V speed | 43 to 117 J | TR100-60: 115 J, 146 J as an emergency stop, 60 mm |

These rows assume that the 60 A limit still works. If it does not, only the supply's limit and the motor's top speed bound the energy. **So use the last row's pad on the outermost fixed stops.** At 0.3 m radius the arm then arrives at 16.8 × 0.3 = 5.0 m/s, exactly the pad's listed limit. That leaves no margin at 24 V. At 37.8 V it would be 7.9 m/s, far over the limit.

## What it would change in our design

| Change | Where |
|---|---|
| Say in the page that padded stops below **and** above are needed from step 0. Only the program says it today | `topics/BENCHDAY.md` |
| Use the program's "within 10 degrees below" rule for every test that holds a raised arm. Prefer 5 degrees | `studies/benchday/steps.py` 103 |
| Prove stop, pad and panel with the drive disconnected before step 0 (card 1) | `topics/BENCHDAY.md` |
| Replace "guard" by "6 mm polycarbonate, clamped frame, not acrylic" | `MEASURE.md` shopping list |
| Put the first brake-timing stops on a stand with the axis upright, where nothing can fall (finding 8) | brake procedures |
| Inspect stops, screws and gear play after every hard hit | `topics/BENCHDAY.md` |
| Draw the frame with stop holes, own bearings and a service pin. It is still on the "to make" list | `joint/outside/PARTS.md` |

None of this needs a custom drive.

## Findings

**1. Accident insurers ask for a support or the lowest position, not for a better brake, when people work on the machine.**
- Value: for maintenance they list "support", or moving the axis to its lowest end position. A brake alone is judged unsuitable there. Mechanical wear and oil can weaken a motor brake.
- Source: [DGUV FBHM-005](https://publikationen.dguv.de/widgets/pdf/download/article/4334), 2021, Table 1, case W1, and section 1.
- Type: official guidance. Confidence: high. It covers vertical machine axes, not test stands.
- Affects: BENCHDAY, MEASURE safety steps.

**2. A robot maker does the same before opening a brake.**
- Value: opening the axis-2 brake moves the arm's weight onto a lock screw or onto lifting gear. Chains and roundslings must be tight *before* the brake opens.
- Source: ABB IRB 6730 product manual, [page 511](https://www.manualslib.com/manual/3225165/Abb-Irb-6730.html?page=511). [IRB 6700, page 410](https://www.manualslib.com/manual/1305903/Abb-Irb-6700.html?page=410) says the arm may fall once the brake is open and must be secured.
- Type: maker's instruction, read through a page reader. Confidence: high.
- Affects: the service pin, and "no slack" in any strap.

**3. A stop that is too stiff saves the arm and breaks the gear.**
- Value: when the stop slows the arm, the rotor's 0.128 kg·m² must be slowed through the gear. The gear carries the rotor's share of the stop torque: 0.128 ÷ 0.308 = 42 % for the model's light arm, 0.128 ÷ 0.83 = 15 % with the weight at the hand.
- At 0.3 m radius, average values:

| Pad, used over its full stroke | Force | Stop torque | Through the gear, light arm / weight at the hand |
|---|---:|---:|---:|
| TR67-40, 23 J | 23 ÷ 0.040 = 575 N | 173 N·m | 72 / 27 N·m |
| TR76-46, 34.5 J | 750 N | 225 N·m | 94 / 35 N·m |
| TA21-9, a short hard pad, 10 J in 9 mm | 1,110 N | 333 N·m | 139 / 51 N·m |

- The 5:1 stage failed at 240 N·m in its maker's test. Peaks are higher than averages, and a motor that still pushes adds up to 75 N·m.
- Source: ACE catalogue sheets, issue 08.2016: [TR](https://clcautomation.github.io/documents/pdf/ace/ft_tr.pdf), pp. 100–101 (a reseller's copy of the public sheet), and TA, pp. 96–97 (project copies `ace_ft_tr.pdf`, `ace_ft_ta.pdf`). PARTS for the gear.
- Type: maker's specification for pads and gear, the rest is our estimate. Confidence: medium. The pad's real force curve is not flat.
- Affects: PARTS, HOLDARM, the stand.

**4. Pads give energy back.**
- Value: the TR type absorbs 25 to 45 %, the TA type 58 to 73 %. The rest returns as a bounce. Both are listed to 5 m/s and −40 to 90 °C.
- Meaning: after a 17.3 J fall on a TR pad the arm can rebound with 9.5 to 13 J. Upper stop and panel matter in a plain fall too.
- Source: the same ACE sheets, "Technical Data".
- Type: maker's specification, bounce is our estimate. Confidence: high for the values.
- Affects: the upper stop. TR is gentler on the gear, TA bounces less. Hydraulic dampers bounce least but need care, see "Contradictions".

**5. 6 mm polycarbonate stopped far more than our arm can throw, in one published test series.**
- Value: 6, 8, 10 and 12 mm sheets all passed 0.625 kg at 50 m/s (781 J) and 1.25 kg at 50 m/s (1,562 J). 6 mm failed the class with 2.5 kg at 50 m/s (3,124 J).
- Conditions: blunt steel cylinders. New sheets of 500 × 500 mm in a rigid frame, held 25 mm deep on every side.
- Source: Mewes and Trapp, 2000, Tables 1 and 2, pp. 509–513: [free PDF](https://portal.ciop.pl/CIOPPortalWAR/file/72548/2013121202733&R2000-V6-N4-str507-520.pdf).
- Compare, our sums: 4.40 kg at 10.6 m/s, the worst 37.8 V runaway, is 247 J and 47 kg·m/s. The 1.25 kg shot is 1,562 J and 63 kg·m/s. We are below it in both.
- Type: measured. Confidence: high for the tests, medium for our case. A sharp corner, a bigger sheet or a weak frame was not tested.
- Affects: bench/safety.md, which calls the panel "unknown".

**6. Acrylic failed, and the mounting decides whether good plastic works.**
- Value: 12 mm acrylic failed every class of the same test. With a 100 g shot it was good to 1,500 m/min, 25 m/s, only 31 J. 4 mm polycarbonate reached 5,100 m/min, 85 m/s, 361 J (Table 3, p. 515).
- Mounting: hold the edge 12.5 to 37.5 mm deep, clamped or glued. Bolts through the sheet are less suitable, because the sheet cannot bend. With too little depth the whole sheet flies out.
- Ageing: old sheets exposed to cooling fluid lost strength and broke brittly (pp. 517–519). Keep oil off and replace scratched or cloudy panels (the second half is our judgement).
- Source: as finding 5, and [DGUV project 6057](https://dguv.de/ifa/%3B/forschung/projektverzeichnis/bia_6057-2.jsp).
- Type: measured, and an institute's summary. Confidence: high.
- Affects: MEASURE shopping list. **Check the label: "plexiglass" is acrylic.**

**7. Lifting webbing is a poor shock absorber.**
- Value: polyester slings stretch about 3 % at rated load, nylon 8 to 10 %. The seller says shock loading should be avoided.
- Source: [Mazzella, synthetic slings](https://www.mazzellacompanies.com/learning-center/nylon-and-polyester-synthetic-slings-general-information/).
- Our sum: take a 0.5 m polyester strap rated for 1,000 kg. 9,810 N ÷ 15 mm = 654 kN/m. Catching 17.3 J needs √(2 × 654,000 × 17.3) = **4,760 N**. At 0.35 m that is 1,660 N·m, with 260 to 690 N·m through the gear.
- With only 10 mm of slack the energy is 0.49 J and the force 800 N. That puts 43 to 117 N·m through the gear.
- Type: vendor's figure, the rest is estimate and assumes an even stretch. Confidence: medium.
- Affects: any idea of a "catch strap". Tight or not at all. A thicker strap makes the jerk worse, not better.

**8. With the joint's axis upright, nothing can fall.**
- Value: gravity torque is 17.28 × sin(tilt), with tilt measured from the upright axis. 0° gives none, 10° gives 3.0, 30° gives 8.6 N·m. A tilting base sets the load without touching the weight.
- What it allows: brake closing time, stops from speed, direction and gear ratio, with a dead brake doing no more than letting the arm coast into a stop.
- What it costs: the arm's weight now bends the output: 4.40 × 9.81 × 0.4 = 17.3 N·m, so the arm needs its own bearings. The arm also sweeps level, so the panel must go all round. **Runaway is as dangerous as before.**
- What it cannot show: that the brake holds the load.
- Source: our geometry. A review of gear test rigs lists both horizontal and vertical layouts, the vertical ones to reduce the effect of misalignment, not for safety ([University of Bologna, 2021](https://cris.unibo.it/retrieve/bbc0fdca-a788-4232-b759-52135a2c5e7c/ProcediaMan_TestRig.pdf)).
- Type: estimate. Confidence: high for the sum. We found nobody who describes it as a safety step.
- Affects: brake-time and brake-torque procedures, BENCHDAY order.

**9. A counterweight makes a fall smaller and a runaway worse.**
- Value: 80 % balance leaves 3.46 N·m and 3.5 J from level. At 0.15 m it takes 9.4 kg and adds 0.21 kg·m². At 16.8 rad/s that is 30 J more in a runaway.
- It also hides what we want to know: a motor brake that holds only 3.46 ÷ 15 = 0.23 N·m would look good.
- A 0.88 kg weight at 0.4 m gives the same 3.46 N·m without the 9.4 kg.
- Source: our sums. HOLDARM's simulation has the same 9.4 kg.
- Type: estimate. Confidence: high. Affects: HOLDARM, PROTECTION.

**10. Published pendulum stands rely on distance, a cage and limits. We found none with a brake or a movable catch.**
- DFKI's open double pendulum asks for a cage in case parts come loose, for staying out of the swing plane, for an emergency stop, and for limits in software, supply and mechanics ([safety notes](https://dfki-ric-underactuated-lab.github.io/double_pendulum/hardware.experiments.html)). Its end weight is 0.5 kg ([paper](https://www-live.dfki.de/fileadmin/user_upload/import/15121_Open_Source_Dual-Purpose_Acrobot_Pendubot_Platform_Benchmarking_Control_Algorithms_for_Underactuated_Robotics.pdf)). Ours is 4.40 kg.
- The BAM motor-identification guide wants free swing of 90 degrees each way, a firm bracket, and a set of arms and weights ([set-up page](https://raw.githubusercontent.com/Rhoban/bam/main/docs/identification/setup.rst)). **This speaks against narrow stops:** a friction and weight fit wants a wide swing.
- Type: makers' instructions. Confidence: high for the text. "None found" rests on about ten searches.
- Affects: BENCHDAY steps 6 to 8. They need wide stops, with pads for the full energy.

**11. A stop that was hit hard is a used part.**
- Value: ABB says to replace a stop pin, stops and screws that were deformed by a hard collision, and that hitting a stop can shorten gearbox life.
- Source: ABB [IRB 6640, page 103](https://www.manualslib.com/manual/2072466/Abb-Irb-6640.html?page=103) and [IRB 1200, page 128](https://www.manualslib.com/manual/2532790/Abb-Irb-1200.html?page=128).
- Type: maker's instruction. Confidence: high. Affects: COMMISSIONING, which pushes on the end stop on purpose. A slow push is not a collision, but check the gear's play after a hard hit.

**12. The stop itself is a place to be crushed.**
- Value: at 0.3 m radius the load alone presses with 17.28 ÷ 0.3 = 58 N. With the motor at 60 A it is 92 ÷ 0.3 = 307 N. One study's lowest finger injury was 245 N ([standards/numbers](../standards/numbers.md), findings 8 and 9).
- Type: estimate from project inputs. Confidence: high for the sum. Affects: stops belong behind the panel, and are moved only with supply off and the pin in.

### One leg on a rail

**13. The open stand most people copy is made for a leg 30 times lighter in energy.**
- Value: ODRI's Leg Test Stand v2 has two 14 mm steel rods, 85 cm of travel, a 713 g carriage with its leg, and printed stop parts. An optional motor pulls the carriage up again, so no hand needs to.
- Our sum: 0.713 × 9.81 × 0.24 m = 1.7 J, using the paper's drop height. Our simulated leg with its half of the robot is 14.8 + 3.1 + 2.6 + 1.3 = 21.8 kg ([WHOLELEG](../../topics/WHOLELEG.md)). The same drop is 51 J.
- Source: [ODRI README](https://raw.githubusercontent.com/open-dynamic-robot-initiative/open_robot_actuator_hardware/master/mechanics/leg_test_stand_v2/README.md); [paper](https://arxiv.org/pdf/1910.00093), section on drop experiments.
- Type: maker's files, estimate. Confidence: high. Affects: any later leg stand. Copy the idea, not the printed parts.

**14. On a leg stand the lower stop goes under the carriage, not under the foot.**
- Value: Capler-Leg's base often crashed onto its own foot when landing from high jumps ([paper](https://ar5iv.labs.arxiv.org/html/1806.10632)). The authors describe no stop.
- Our sum: collars 20 mm below the deepest planned crouch take at most 21.8 × 9.81 × 0.02 = 4.3 J. At 100 mm it is 21 J.
- The strap warning is stronger here. The same strap catching 21.8 kg after 50 mm of slack: 10.7 J, about 3,700 N, 17 times the weight.
- Type: report by the authors, estimate. Confidence: medium. Affects: leg tests. **The shin can still swing with the carriage on its collars,** so the panel stays.

**15. Counterweights on legs change the experiment.**
- HOPPY's authors: too heavy a counterweight reduces grip at the foot, and it slips ([paper](https://par.nsf.gov/servlets/purl/10286891), mechanical section).
- SpaceHopper hung 3.9 kg over a pulley against a 5.2 kg robot. Rope swing was the main failure, and fast moves made the rope slack ([paper](https://arxiv.org/html/2403.02831)).
- One hopping study blames rail friction for two odd results ([paper](https://arxiv.org/html/2508.02873v2)).
- Type: authors' reports. Confidence: high. Affects: leg tests. Start with less mass on the carriage, not with a counterweight.

## Contradictions with our pages

| File and line | It says | The source or sum says |
|---|---|---|
| `topics/BENCHDAY.md` 43 | If the brake fails, the arm swings back with 11 J | True only without a stop. The page never mentions stops. The program does: `steps.py` 94 asks for bolted padded stops below and above, 103 for one within 10 degrees |
| `steps.py` 100, step "slow" | "Nothing in the way over 80 degrees up and 30 degrees the other way" | Fine for the swing, but it must add: stops with full-energy pads just outside it |
| `library/bench/safety.md`, "Panel" and "What remains unknown" | Panel for a thrown 4 kg weight unknown | Finding 5 answers most of it. Frame strength and sharp corners stay open |
| `steps.py` 103 | The arm is lifted by the drive, never by hand | Right for a loaded arm. For a bare arm with the supply unplugged we suggest the hand, so that the arm never needs the motor to reach its stop. This is our judgement and needs a second opinion |
| `topics/HOLDARM.md` 148 | End stops with ACE MC600 dampers | The simulated stroke is 0.25 rad. With the damper's 25.4 mm that means a 0.10 m radius and a swing of ±7° at the rod. ACE allows 2° for this size and offers a side-load adaptor (MC150–MC600 sheet, p. 21). The radius is our inference |
| `topics/HOLDARM.md` 148 and 158 | Held within 100 mm in only 173 of 300 cases | Not wrong, but it describes a stop 0.12 rad below the *lowest* point of the work. A stop that follows the test would do much better on a bench |
| `topics/FAULTTREE.md` 46 | A $60 stand with hard stops | The cheap stand is right in spirit. "Hard" is not (finding 3). The price has no frame, dampers or panel for 17 N·m that we could trace |

**Agreement:** nobody within reach, a pin or stand before service, two retainers on the weight, 24 V first. We found nothing against these.

## What remains unknown

- **The frame.** It is not drawn, and its bolts and welds are not calculated.
- **The pad's true force at our small energies.** ACE offers curves for each type on request and wants to approve the choice.
- **Which arm we build.** 0.18 kg·m² and a weight at 0.4 m cannot both be true. The gear's share at the stop is 42 % for one and 15 % for the other.
- **What happens when the arm itself hits the panel.** Stops must prevent it. We have no test for a panel hit by a bolted arm.
- **Prices** for panel, pads and frame. None was looked up.
- **Injury reports from test stands of this size.** One search found factory robots and a hanging humanoid, not a joint bench.

## Experiment cards

*Proposals only. No hardware step here is approved for use. Each needs the owner's written yes first.*

Nobody inside the panel or within reach in any of these.

**1. Does the stand catch the arm with no drive at all?**
- Why: it is the claim this page rests on.
- Method: motor and gear not fitted, arm on its own bearings. Release from behind the panel by a cord, first with 1.1 kg, then 4.40 kg. Gaps of 5, 10, 20 and 90 degrees. Film it. Measure pad travel with a slider or putty.
- Expected by hand: 1.5, 3.0, 5.9 and 17.3 J at full load. The TR67-40 stays inside its 40 mm.
- Would change our minds: a pad at full stroke, a stop or bolt that moved, or a rebound over half the fall height.
- Load: hardware. Priority: highest, before any motor is fitted.

**2. How much torque goes through the gear at a stop?**
- Why: it decides the pad and may rule out hard stops.
- Method: virtual joint with a stop on the arm at 0.3 m. Three pads as springs with loss, 0.18 and 0.70 kg·m² arms, motor off and motor still pushing.
- Expected: 27 to 94 N·m average with TR pads, perhaps twice that at the peak.
- Would change our minds: over 200 N·m with a TR pad, or under 100 with a plain steel stop.
- Load: heavy. Priority: high.

**3. How narrow may the window be before the measurements suffer?**
- Why: safety wants a narrow window, the fits want a wide one (finding 10).
- Method: replay the bench-day kit on its simulated machines with strokes of 20, 40 and 70 degrees.
- Expected: play, ratio and brake readings hardly change. Arm weight and friction get less certain, because the load varies less.
- Would change our minds: 40 degrees passes and fails the same machines as 70. Then never go above 40.
- Load: heavy. Priority: medium.

**4. Does an upright axis give the same brake time as a loaded arm?**
- Why: if yes, the brake can be timed before anything can fall.
- Method: virtual joint first, gravity zero against full. Later the same on hardware.
- Expected: the same delay until the brake grips. A shorter stop, because gravity no longer works against it: 4 × 15 = 60 N·m against 60 − 17 = 43.
- Would change our minds: delays that differ by more than 2 ms.
- Load: light to heavy. Priority: medium.

## Sources opened

| Source | What we read |
|---|---|
| [Mewes and Trapp, 2000](https://portal.ciop.pl/CIOPPortalWAR/file/72548/2013121202733&R2000-V6-N4-str507-520.pdf) | Whole text, Tables 1 to 3 as page images |
| DGUV projects [6054](https://dguv.de/ifa/%3B/forschung/projektverzeichnis/bia_6054-2.jsp) and [6057](https://dguv.de/ifa/%3B/forschung/projektverzeichnis/bia_6057-2.jsp) | Result summaries, through a page reader |
| DGUV FBHM-005, project copy | Passages on support, maintenance and counterweights, by keyword |
| ACE sheets TR, TA, MC150–MC600, project copies | Technical data and size tables |
| ABB manual pages named above | Single pages, through a page reader |
| Mazzella on slings | Whole page, through a page reader |
| ODRI stand README and paper | README through a page reader. In the paper, the test-stand and drop passages |
| DFKI double pendulum | Safety notes, README. In the paper, hardware passages by keyword |
| BAM set-up page | Whole page, through a page reader |
| Bologna gear test rig, 2021 | Layout table and passages by keyword |
| Capler-Leg, SpaceHopper, variable-leg hopper | Test set-ups, through a page reader |
| HOPPY | Passages on gantry, counterweight and safety, by keyword |
| Project files | ROBOTSTOP, standards/SECOND and numbers (part), bench/safety, HOLDARM (part), BENCHDAY (part), `steps.py`, PARTS, `holdarm/parts.py` and `compare.py` (part) |

**Could not be opened:** a humanoid group's "leg test stand" wiki (connection timed out, its file list refused). The Mewes copy at a Polish library (refused; another copy worked). arXiv 2308.14636 on a leg stand (file too large). The ISO and EN guard standards were not tried: they are sold, and no figure here comes from them directly.
