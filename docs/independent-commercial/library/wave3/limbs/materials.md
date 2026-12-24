# Which limbs open robots use, and what broke

> **Overridden in part.** The [report](REPORT.md) and the [count of second opinions](SECOND.md) replace the design advice and headline figures here where they differ.

**Use a wide aluminium tube or bolted aluminium plates for the 10 to 60 N·m joints. Spend the design effort on the ends.** In the reports we found, breaks sat at studs, brackets, mounts, feet and screws. None describes a tube that snapped in the middle.

**Two warnings about the obvious alternatives:**

- **A common carbon tube is lighter, not stiffer.** One maker's 60 mm tube has a lengthways stiffness figure of 64 GPa. Aluminium has about 68. The same maker says its tubes are not designed for twisting loads.
- **Printed limbs do work, even near 60 N·m,** but only in large closed shapes with metal at the joints. They bend more, keep sagging, and split along their layers.

Nobody has published a count of limb failures per hour for an open robot, in the searches listed below. So this page shows *where* things break, not *how often*.

Written 2026-12-23 by reading only. We built and measured nothing. Our joint's loads are simulation or estimates. † means a web page read through a summarising reader, so check the page before quoting it.

## Words

- **GPa:** how hard a material is to stretch. Higher is stiffer.
- **EI:** stiffness of a whole bar against bending. It grows with the material and, much faster, with the width.
- **Layer line:** the seam between two printed layers.
- **Creep:** slow sagging under a steady load.
- **Heat-set insert:** a brass thread melted into plastic.
- **0/90 tube:** carbon fibres run only along and around the tube, not diagonally.
- **FEA:** a computer calculation of stress and bending. It is not a test.

## What open robots use

| Robot | Limb construction | Joint torque | Reported damage |
|---|---|---|---|
| Berkeley Humanoid Lite, 16 kg† | Printed PLA, aluminium extrusion in the torso | not given per joint | None reported |
| AGILOped, 14.5 kg† | Prototype in PLA; authors advise nylon. Aluminium rods and torso | 18 rated, 40 peak per motor; knee up to 80 | None reported, after pushes and falls |
| PANDORA, 49 kg | Printed PLA+ shells, aluminium at the joints | about 60 at the knee, simulated walk | **Pelvis split along its layers** |
| NimbRo-OP2X, about 19 kg† | Laser-sintered PA12 nylon | motors of 12.9 stall, eight at the knee | Team says none |
| ToddlerBot, 3.4 kg† | Fully printed | under 3 | Breaks after up to 7 falls |
| MEVIUS, 15.5 kg† | Aluminium, welded sheet and machined; nylon lower leg | 25 maximum | Only printed camera mounts |
| MEVIUS2, 22.9 kg† | Machined 7075, sheet 5052 | 20 steady, 60 peak | None reported |
| Duke Humanoid, 30 kg† | Machined 6061 legs, extrusion body | 72 to 80 rated | None reported |
| OpenArm, arm | Aluminium and stainless steel (reseller's page†) | 20 rated, 40 peak at the shoulder | None in 9 issue titles |
| Chain-driven quadruped, 25 kg† | Two aluminium sheets with a printed core, glued and screwed; steel plates at the knee | not given | **Torso bent at the hip mounts** |
| Stoch, 3 to 4 kg | Carbon tubes in printed PLA connectors | not read | None found |

"None reported" is weak evidence. Papers rarely list repairs.

**The pattern:** from about 25 N·m up, most of these builders choose metal. AGILOped, PANDORA and NimbRo-OP2X are the exceptions.

## Bending, weight and price of a plain bar

All hand sums. Deflection is force × length³ ÷ (3 × EI), with 43.25 N at 0.4 m, which is our 17.3 N·m.

| Bar | EI, 10⁹ N·mm² | kg per m | Bend at the hand | Price found |
|---|---:|---:|---:|---|
| Aluminium tube 40 × 2 mm | 2.98 | 0.64 | 0.31 mm | not looked up |
| Aluminium tube 60 × 2 mm | 10.6 | 0.98 | 0.09 mm | not found. A 50.8 × 1.65 mm tube is about $20 per m† |
| Carbon tube 60 × 1.5 mm, 0/90 | 7.6 | 0.41 | 0.12 mm | £77.55 per m, before tax† |
| Short-fibre nylon, solid 60 mm | 1.5 | 3.4 | 0.60 mm | – |
| Short-fibre nylon shell, 100 × 4 mm | 3.3 | 1.45 | 0.28 mm | – |

- **All of these bend far less than our gear twists.** The gear alone gives about 5.5 mm at the hand ([precision](../../guide/precision.md)).
- **Carbon saves 0.58 kg per metre,** or 0.20 kg on a 0.35 m limb. It gives up 29 % of the bending stiffness.
- **A printed limb must be much wider.** The 100 mm shell weighs 1.5 times the 60 mm aluminium tube and has a third of its stiffness.
- **These sums leave out the ends, holes and motors.** PANDORA's printed thigh bends 8.9 mm in its own FEA. That is the better warning for a real printed limb.
- Inputs: 68.9 GPa and 2.7 g/cm³ for aluminium, 64 GPa and 408.5 g/m from the tube maker, 2.4 GPa and 1.2 g/cm³ for the nylon (finding 6, Table II).

## What it would change in our design

| Now | Proposed | Why |
|---|---|---|
| Limb material not chosen | **Aluminium tube, 50 to 60 mm wide, for upper arm, thigh and shin.** Plates where a motor must sit inside | Findings 1, 4, 8 |
| Joining not chosen | **Metal end fittings, bolted through both walls or clamped and pinned.** No thread in plastic on the load path | Findings 2, 3, 7 |
| Printed parts allowed anywhere | Printed parts for covers, cable guides and light wrists. Not where the brake's peak passes | Findings 1, 6, 7 |
| No inspection after a fall | **Check the limb's straightness after a fall or a hard stop.** Bent aluminium can look fine | Finding 5 |
| – | If weight later forces carbon: tubes with diagonal fibres, glued *and* pinned | Findings 8, 9, 10 |

The robot model gives each upper arm 0.6 kg of structure over 0.27 m (`openstack/robot/make.py`, line 61). A 60 × 2 mm tube of that length weighs 0.27 kg. That leaves 0.33 kg for two end fittings. This is possible but not generous.

## Findings

**1. Printed studs and mounts split along their layers.**
- Value: three separate robots. An mjbots knee stud sheared "occasionally". PANDORA's pelvis failed at peak actuator force. A student biped's hip mount cracked under small loads.
- Conditions: mjbots robot about 10 kg. PANDORA's peak in the FEA is 2,225 N per actuator mount. No load was published for the student robot.
- Fixes: the stud became 6061 aluminium. The pelvis got a steel plate and more screws. The hip mount got thicker walls.
- Source: [mjbots, 2020-02-10](https://blog-575.pages.dev/2020/02/10/mk2-leg-knee-stud/)†; [PANDORA paper](https://doi.org/10.1017/S0263574723000395), section 6.1 and Fig. 20; [Jumbot-B](https://chrisliang33.github.io/jumbot/)†.
- Type: user reports, plus one paper. Confidence: high that it happens, none on how often.
- Affects: RECOMMENDATION, any printed bracket.

**2. Screws at the joint are a weak point too.**
- Value: an older walking hexapod had screws shear at its joints. The new leg removed them and glued carbon tubes to 7075 parts. In another quadruped, screws through carbon tubes wore the holes wide. The builder changed to clamps.
- Conditions: no loads published for either.
- Source: [hexapod](https://ryanp543.github.io/portfolio/hex)†; [TOPS build log, 2023-10-06](https://hackaday.io/project/192122-tops/log/223929-full-robot-build)†.
- Type: user reports. Confidence: medium; two builders, no numbers.
- Affects: [joint mechanics](../../specs/joint-mechanics.md), rows 3 and 21.

**3. Printed clamps crack from their own screw.**
- Value: a printed tube clamp with an M5 screw cracked after some time in use. Its inserts had started to stand out.
- Conditions: carbon-filled PETG, on a drone, not a robot arm. The team suspects too much tightening and did not confirm it.
- Source: [university drone team, 2024](https://uwarg-docs.atlassian.net/wiki/spaces/MEC/pages/2322890939/Clamping+Leg+Blocks)†. Type: user report. Confidence: low for the cause.
- Affects: any plan to clamp a tube in a printed part.

**4. Metal limbs came through falls that broke printed parts.**
- Value: MEVIUS fell in outdoor tests. Only its printed PLA camera mounts broke. By contrast, an mjbots leg snapped when that 10 kg robot dropped, and its first printed feet lasted "maybe an hour".
- Conditions: number and height of falls not given.
- Source: [MEVIUS](https://arxiv.org/html/2409.14721v1)†, Fig. 10; [mjbots, 2019-10-11](https://blog.mjbots.com/2019/10/11/failing-more-gracefully/)†; [mjbots, 2020-06-10](https://blog-575.pages.dev/2020/06/10/another-foot-failure/)†.
- Type: user reports. Confidence: medium. These robots differ in more than material.
- The mjbots post on the snapped leg does not name the broken part or its material. The robot was mostly printed.
- The MEVIUS authors argue for metal, so read their general claims about fragile printed robots with care.
- Affects: RECOMMENDATION.

**5. Thin aluminium plate bends a little and stays bent.**
- Value: a RoboCup team found that milled aluminium plates took small permanent bends. The robot looked intact but performed worse. They changed to milled carbon plate and added support bearings at each limb.
- Conditions: child-size football robot, many falls. No plate thickness read.
- Source: [Starkit team paper](https://arxiv.org/pdf/2110.08377), hardware section. Type: user report. Confidence: medium.
- **This is evidence against our advice.** It concerns flat plates. A closed tube resists bending and twisting better, but we found no such test on a robot.
- Affects: BENCHDAY and any fall procedure.

**6. Printed nylon keeps sagging under a steady load.**
- Value: 0.7 mm with continuous carbon fibre, 1.7 mm and 3.8 mm for two short-fibre nylons, after 1,600 h. Aluminium: almost none.
- Conditions: 42.08 kg at 292 mm, which is 42.08 × 9.81 × 0.292 = 120 N·m, at 25 °C and 37 % infill.
- Mass of the same beam: 3.53 kg in aluminium, 0.61 to 0.66 kg printed.
- Source: [Tsukamoto and others, 2024](https://t2r2.star.titech.ac.jp/rrws/file/CTT100910166/ATD100000413/), section VI for the sag; Table I for the weights. Type: measured. Confidence: high.
- **In fairness to printing:** our steady load is 17.3 N·m, a seventh of that. If sag follows load in a straight line (an assumption), 3.8 mm becomes about 0.5 mm for that beam.
- Affects: [printed gears](../../openmech/printed.md), finding 8, which already uses this test.

**7. A plain M4 insert in printed plastic is too weak for our bending loads.**
- Value: plain inserts pulled out at 428 N, flanged ones at 1,080 N, embedded nuts at 957 N.
- Conditions: PLA+, 40 % infill. The article does not state the bolt size of the pull tests.
- Source: [Applied Sciences 2024, 14, 5172](https://mdpi.com/2076-3417/14/12/5172)†. Type: measured. Confidence: medium.
- Hand sum: bending of 60 N·m on two pairs of screws 50 mm apart is 60 ÷ 0.05 = 1,200 N per pair, so 600 N per screw. At the 118 N·m limit of our bench stub it is 1,180 N. The plain insert fails the first case. The flanged one fails the second.
- One lab puts a thin steel sleeve around each screw, so that tightening does not crush the plastic (Tsukamoto, section III-B).
- Affects: joint mechanics, row 3.

**8. A common roll-wrapped carbon tube is about as stiff as aluminium, and poor in twist.**
- Value: 64 GPa lengthways, 408.5 g/m, 60 mm outside, 57 mm inside, fibres at 0 and 90°.
- The maker says these tubes "aren't really designed for torsional load applications" and gives no twist figure. It suggests adding diagonal braid.
- Heat limits: 80 °C for the tubes, about 50 °C for this one's lacquer.
- Source: [Easy Composites, 60 mm tube](https://easycomposites.co.uk/60mm-woven-finish-carbon-fibre-tube)†, table and questions. Type: maker's specification. Confidence: high for this tube, low for others.
- An upper arm twists whenever the elbow is bent sideways to gravity. So this limit matters for us.
- Affects: [precision](../../guide/precision.md), "wide metal links".

**9. Glued carbon joints are strong enough on paper and uneven in practice.**
- Value: three plain glue joints held 0, 0.37 and 1.27 kN. Three with silica powder in the glue held 3.60, 3.87 and 3.88 kN. The team expected about 12 kN.
- Conditions: 9.5 mm inside diameter, 12.7 mm glued length, both sides sanded and degreased, straight pull.
- Source: [university solar car team](https://cloud.wikis.utexas.edu/wiki/spaces/LHRSOLAR/pages/220234798)†. Type: measured, three samples each. Confidence: medium.
- A second test agrees. In three frames of 30 mm tubes the glue first cracked at about 9, 7.1 and 7.8 kN, below the 14.33 kN design load. It let go mainly at the aluminium surface. Two frames were loaded on to about 31 and 40 kN and still held together. The damage to the glue showed only when they were cut open.
- Source: [AUT thesis](https://openrepository.aut.ac.nz/server/api/core/bitstreams/4ea316eb-bbbc-4f83-a5fe-ce790f39912d/content), abstract and test chapters. Type: measured. Confidence: medium.
- Hand sum: the glued area is π × 9.5 × 12.7 = 380 mm². So plain glue averaged 1.4 MPa and filled glue 10 MPa. A 57 mm bore glued over 40 mm would carry 2π × 28.5² × 40 = 204,000 mm³ times that: **290 or 2,000 N·m** in twist. The area is ample. The worst sample held nothing.
- So add a pin or bolt that holds alone, and proof-load each joint. Bending and peeling at the end of the glue are not in this sum.
- Affects: any carbon limb.

**10. Metal limbs cost machining, not material.**
- Value: one hip part cost about $400 machined and $100 as welded sheet. All metal parts of MEVIUS2 cost about $6,150. All printed parts of a Berkeley Humanoid Lite cost about $200, plus $39 of extrusion.
- Source: [MEVIUS](https://arxiv.org/html/2409.14721v1)†; [MEVIUS2](https://arxiv.org/html/2603.22031v1)†, supplement IV-B; [Berkeley](https://arxiv.org/html/2504.17249v1)†, parts list.
- Type: builders' figures. Confidence: medium. The robots differ in size.
- A stock tube with two simple end fittings avoids most of this. That is our inference; we have no quote.
- Affects: the cost pages.

**11. The best printed robots chose their process and shape, not only their plastic.**
- Value: the NimbRo team says "no part ever broke", even after hits from robots twice as heavy. An earlier version had legs prone to bending and was made rounder and stiffer.
- Conditions: laser-sintered PA12, which has no weak layer seams of the desktop kind, according to the authors.
- Source: [RoboCup 2018 paper](https://arxiv.org/pdf/1909.02385); [2020 paper](https://ar5iv.labs.arxiv.org/html/2010.09308)†. Type: the builders' own claim. Confidence: medium.
- **This is evidence against "metal only".** Ordered sintered nylon is a fair option for the light arm joints.
- Affects: RECOMMENDATION, arm.

**12. Copying a metal arm in plastic makes it much softer.**
- Value: at the second joint, side to side, 1.04 mm/N printed against 0.210 in metal. Up and down, 3.96 against 0.894. That is 4 to 5 times.
- Conditions: a small three-joint arm copied without redesign. The figures include the joints, not only the links.
- Source: [Kanazawa and others, 2022](https://t2r2.star.titech.ac.jp/rrws/file/CTT100865363/ATD100000413/), Table I. Type: measured. Confidence: high for that arm.
- Affects: any plan to print a part first drawn in metal.

**13. Impact parts want tough plastic or a bumper.**
- Value: a PETG crank broke across its layers in sideways falls. Polycarbonate with a soft bumper had not broken by the time of the log.
- Source: [Stanley log, 2022-05-19](https://hackaday.io/project/176726/log/206334)†. Type: user report. Confidence: low; one robot, short test.
- Affects: feet and elbow covers.

**14. Plastic also wears where a load goes back and forth.**
- Value: the PANDORA team says the push and pull of its actuators deforms the printed plastic. It therefore uses small replaceable plastic pieces at those points, held in a larger part. No wear rate is given.
- Cost of that choice: about $220 of PLA+ and 1,500 h of printing for the lower body. Its longest single print takes 336 h.
- Source: [PANDORA paper](https://doi.org/10.1017/S0263574723000395), the printing section and the thigh section. Type: user report. Confidence: medium.
- Affects: any printed part that carries a motor or an end stop.

## Against our current pages

| File and line | It says | The sources say |
|---|---|---|
| [precision.md](../../guide/precision.md), "What each level takes" | 1 mm needs "wide metal links" | **Agrees on stiffness.** Carbon would do as well. Plain printed links would add sag that changes over weeks |
| [precision.md](../../guide/precision.md), line 31 | Link bending 0.31 mm, 40 mm tube | **Right for the bare tube.** End fittings are left out. PANDORA's 8.9 mm shows how large a real, soft part can be |
| [printed.md](../../openmech/printed.md), finding 8 | Printed beams sag | **Agrees.** The test load was seven times ours |
| [MISSED.md](../../MISSED.md), line 11 | No page checks a limb's strength | Still true for materials and joints until this folder is finished |

We found no page that names a limb material for the robot. That is a gap, not a contradiction.

## Still unknown

- **How often limbs fail.** No open project we read gives hours, falls and breaks together, except ToddlerBot's "up to 7 falls".
- **A printed limb held at 17 N·m for months, warm.** The one long test was at 25 °C.
- **A clamped tube's slip torque.** One search found no measured value.
- **OpenArm's plate thickness, alloy and part weights.** They sit in a shared drive folder we did not open.
- **The wall of MEVIUS sheet parts.** Not given in the papers.
- **Fatigue of a welded or drilled aluminium limb** at our stop loads. The strength page covers this.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

**A. Does a clamped aluminium tube slip before our brake's peak?**
- Why: a slipped clamp looks like a broken gear to the joint sensor.
- Method: 60 × 2 mm tube, metal clamp, no motor. Hang weights on a lever and mark the seam. Then repeat with a pin.
- By hand: no sound estimate. It depends on friction and screw force, and both are unverified.
- Would change our minds: slip below 118 N·m without a pin means a pin is a must.
- Load: hardware, unpowered. Priority: high.

**B. How much does our real limb bend, ends included?**
- Why: the bare tube is 0.09 to 0.31 mm. The ends may add more than the tube.
- Method: fix one end, hang 4.4 kg at 0.4 m, read a dial gauge at the tip and at each fitting.
- By hand: 0.09 mm for the 60 mm tube alone.
- Would change our minds: over 1 mm in total. Then the ends need redesign before a better sensor does.
- Load: hardware, unpowered. Priority: high.

**C. Does a printed arm link sag at our load?**
- Why: it decides whether the light arm joints may be printed.
- Method: one sintered nylon and one desktop-printed link, 17.3 N·m, 40 °C, 500 h, dial gauge daily.
- By hand: about 0.5 mm at 25 °C for a beam like the one in finding 6. That beam was shorter and thicker than a limb. No basis at 40 °C.
- Would change our minds: more than 1 mm, or sag that does not slow down.
- Load: hardware, unpowered. Priority: medium.

**D. Which limb is lightest for a set bend and brake peak?**
- Why: the arm budget leaves about 0.33 kg for two fittings.
- Method: a small table of tube widths and walls for aluminium and carbon, with the strength page's peak loads.
- By hand: going from 40 to 60 mm at the same wall gives 3.5 times the stiffness for 1.5 times the weight.
- Would change our minds: a fitting set over 0.33 kg makes the model's arm too light.
- Load: light. Priority: medium.

## Sources

**Opened as text and read in part**

| Source | What was read |
|---|---|
| [PANDORA lower body, Robotica 2023](https://doi.org/10.1017/S0263574723000395) | Mass split, print settings, joints, FEA, failed pelvis |
| [Tsukamoto 2024](https://t2r2.star.titech.ac.jp/rrws/file/CTT100910166/ATD100000413/) | Beams, tables, results |
| [Kanazawa 2022](https://t2r2.star.titech.ac.jp/rrws/file/CTT100865363/ATD100000413/) | Stiffness tables |
| [AUT thesis on glued carbon frames](https://openrepository.aut.ac.nz/server/api/core/bitstreams/4ea316eb-bbbc-4f83-a5fe-ce790f39912d/content) | Abstract, tube sizes, load tests |
| [Starkit 2021](https://arxiv.org/pdf/2110.08377), [NimbRo 2018](https://arxiv.org/pdf/1909.02385), [Stoch](https://arxiv.org/pdf/1901.00697) | Passages on structure only |
| [Solo](https://arxiv.org/pdf/1910.00093), [Stanford Doggo](https://arxiv.org/pdf/1905.04254) | Searched for breakage. Nothing found |

**Opened through a summarising reader (†)**

- Robots: Berkeley Humanoid Lite, [AGILOped](https://arxiv.org/html/2509.09364v1), [PANDORA 2024](https://arxiv.org/html/2407.18558v1), NimbRo-OP2X 2020, [ToddlerBot](https://arxiv.org/html/2502.00893v4), MEVIUS, MEVIUS2, [MEVITA](https://arxiv.org/html/2508.17684v1), [Duke Humanoid](https://arxiv.org/html/2409.19795v2), [chain-driven quadruped](https://arxiv.org/html/2503.14255v1), [Robot of Theseus](https://arxiv.org/html/2505.12649v1), [bimanual PLA arm](https://arxiv.org/html/2502.16908).
- Builders: five mjbots posts, Jumbot-B, the hexapod, TOPS, Stanley, [Upkie logs](https://hackaday.io/project/185729/logs), [ODRI leg](https://github.com/open-dynamic-robot-initiative/open_robot_actuator_hardware/blob/master/mechanics/leg_3dof_v1/README.md), [Asimov legs](https://asimov.inc/blog/humanoid-legs-100-days), [OpenArm issues](https://github.com/enactic/openarm_hardware/issues?q=is%3Aissue), [OpenArm reseller page](https://roboticscenter.ai/wiki/openarm/hardware).
- Parts and tests: Easy Composites, [Speedy Metals](https://speedymetals.com/p-4604-2-od-x-065-wall-tube-6061-t6-aluminum.aspx), the insert study, the solar car glue test, the drone clamp.

**Could not open:** the "novel robot arm" carbon tube paper (De Gruyter, refused), an MIT thesis with pull tests on glued tubes (refused), Sculpteo's insert tests (refused), a second insert study (expired certificate), OpenArm's price list (empty page).

**Searches that found no answer:** a carbon robot limb that broke; a slip torque for a tube clamp in N·m; issue reports of broken limbs on Berkeley Humanoid Lite, K-Bot, ToddlerBot or Roboto Origin.
