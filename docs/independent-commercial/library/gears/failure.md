# How small gears, shafts and couplings fail in robots

> **Corrected later.** [SECOND.md](SECOND.md) and [REPORT.md](REPORT.md) replace this page where they differ. The kit shaft, not the 250 N·m socket, gives way first. The strength is about 6 times the holding load to first permanent twist, not 14. The four-way split fell: only slow loosening and a jam are new cases.

Written 2026-12-23. Reading and hand arithmetic only. We measured nothing. Figures for our own joint are simulation or estimates unless marked otherwise.

## The answer

**A lost gear path is a realistic fault. "The gear slips at one steady torque" is only one form of it, and not the likely one for the gear kit we chose.**

- **Teeth do break.** One published robot programme names broken knee gears, caused by impacts, as a reason to change its control (finding 1).
- **Joints come loose more quietly.** The same programme blames loose hips, or angle sensors out of calibration, for robots that got worse quickly (finding 2).
- **A clean slip needs a friction joint:** a clamp, a set screw, glue or a slip clutch. Toothed, keyed and hexagonal parts do not slide at a constant torque while they are whole. Some robot joints do contain a slip clutch on purpose (finding 4).
- **Nobody we found has published a failure rate** for small metal planetary gears in legged robots.
- **Static strength is not our main worry.** By hand, our planned brake stop is about a third of the kit maker's still-load breaking figure. The worry is that the maker gives no shock, fatigue or life figure at all.

**Keep the fault, but split it in four:** broken path, ratcheting teeth, slowly loosening joint, and jam. The jam is missing from our fault list.

## Words

- **Planetary stage:** a centre wheel (sun), small wheels around it (planets) and a toothed outer ring. The planets sit on pins in a plate called the **carrier**.
- **Key:** a small bar in a slot that stops a wheel turning on its shaft.
- **Set screw:** a small screw that presses on the shaft. It holds mostly by friction and by biting into the metal.
- **D-shaft:** a round shaft with one flat side.
- **Ratcheting:** teeth jump over each other again and again under load.
- **Static rating:** what a part carried, or broke at, while standing still.
- **Emergency stop torque:** a catalogue figure a gearbox may see a limited number of times.

## What this would change in our design

1. **Put the 5:1 stage next to the motor and the 3:1 stage at the output.** The kit maker's assembly guide says the highest reduction goes nearest the motor (finding 6). The 5:1 stage then carries a third of the joint torque.
2. **No set screw anywhere in the load path, and no D-shaft that relies on one.** The set screw has evidence behind it (finding 3). For D-shafts we found none, so that half is a design choice. Use a tight key, or a clamped or splined joint. For the hand-made flanged shaft, make the flange and shaft one piece.
3. **Compare motor angle and joint angle all the time, and keep a record.** A joint that starts to slip at peaks leaves a permanent offset before it drops the arm. Today's limit of 0.065 rad would notice only the bigger slips (hand arithmetic below).
4. **Check that offset and the play at every start,** with the arm resting on its support. Play grew in the published endurance tests, so it is worth watching (finding 8).
5. **Mark every screw in the load path with paint, and state its tightening torque.** We found no tightening figure in the kit pages we read, only "snug".
6. **Limit hard brake stops.** Let the drive slow the arm first and close the brake at low speed whenever the drive is healthy. A catalogue gearbox allows its emergency torque only 1,000 times. Our kit has no such number.
7. **For a joint above a person, a brake on the motor side is not enough,** however good the gear is. That supports [HOLDARM](../../topics/HOLDARM.md). A second path helps only if it does not share the same shaft, hub or screws.

## Our numbers against the ratings, by hand

Loads at the joint: 17.28 N·m holding, 34.56 N·m peak, 84 N·m in a simulated brake stop, 105 N·m by hand with the strongest brake ([PARTS](../../../../independent/commercial/joint/outside/PARTS.md)), 111 N·m in our hardest simulated 8 kg landing at 15:1 ([LEGRATIO](../../topics/LEGRATIO.md)).

**Which part of the kit is weakest at 15:1?** Ratings are for the output of each stage.

| Order | Torque on the 5:1 stage in an 84 N·m stop | Rating ÷ load, 5:1 | Weakest part |
|---|---:|---:|---|
| 5:1 at the motor, 3:1 at the output (maker's order) | 84 ÷ 3 = 28 N·m | 240 ÷ 28 = 8.6 | hexagonal output socket, 250 ÷ 84 = 3.0 |
| 3:1 at the motor, 5:1 at the output | 84 N·m | 240 ÷ 84 = 2.9 | 5:1 stage |

Against 105 N·m the socket has 250 ÷ 105 = 2.4. Against the 111 N·m landing it has 2.3. These are ratios to a **breaking** figure for a still load. They are not safety factors for shocks.

**The same loads on a catalogue gearbox at 15:1** (Neugart PLE, finding 7):

| | Cyclic | Maximum | Emergency stop, 1,000 times | Our 84 N·m stop | Our 105 N·m stop |
|---|---:|---:|---:|---|---|
| PLE060, about 1.05 kg | 44 | 70 | 88 | only as an emergency | too much |
| PLE080, 2.6 kg | 110 | 176 | 220 | inside the cyclic figure | inside the cyclic figure |

So a maker who does publish shock limits would send us to the 2.6 kg size. Our kit weighs 0.58 kg.

**Output hexagon, 12.7 mm across the flats.** We treat it as a round bar of that diameter. Shear stress = 16 T ÷ (π d³). With d³ = 2,048 mm³, the divisor is 402 mm³.

- 17.28 N·m gives 43 MPa. 34.56 N·m gives 86 MPa.
- 84 N·m gives 209 MPa. 105 N·m gives 261 MPa.

That is reasonable for a hard steel shaft and poor for soft steel or aluminium. The steel of the shaft must therefore be chosen, not assumed. Corner pressure in the socket is not included.

**8 mm motor-side shaft.** An 84 N·m stop is 84 ÷ 15 = 5.6 N·m there, without friction. At a 4 mm radius that is 5.6 ÷ 0.004 = 1,400 N on the key. Shear in the shaft is 16 × 5.6 ÷ (π × 0.008³) = 56 MPa, before allowing for the key slot. The key's size is **unverified**: we could not open the maker's drawing.

**Why a set screw is out.** A published robot joint lost its set screw at about 1 N·m on a 4 mm shaft (finding 3). That is 1 ÷ 0.002 = 500 N at the surface. Ours would see 1,400 N, 2.8 times as much.

**The motor's ring of M3 screws.** The strongest brake makes 4 × 1.75 = 7 N·m. On a 31 mm circle that is 7 ÷ 0.0155 = 452 N in total. If friction alone carries it, at an assumed friction value of 0.1, the screws together must press with 4,520 N. We have no source for the number of screws or their allowed load, so this is a requirement, not a pass.

**What does today's angle limit notice?** 0.065 rad at the joint is 0.065 × 0.4 m = 26 mm at the hand. A 0.02 rad slip at each peak load would pass three times unnoticed (0.06 rad) and trip on the fourth. A slow trend check would see it earlier. The maker of the gear publishes no play or stiffness, so the healthy band must be measured first.

## Is our "gear slips" fault realistic?

**What the model does.** In `joint/cases/faults.py`, line 85, the gear suddenly passes no more than a fixed torque, drawn from 4 to 14 N·m at the joint. `play.py`, line 58, holds exactly that torque while it slides, equally in both directions. `gear_broken` passes nothing.

**What that corresponds to.** 4 to 14 N·m at the joint is 0.27 to 0.93 N·m on the motor side. All of it is under the 17.3 N·m load, so the arm always falls. The two stages we use held 290 and broke at 240 N·m. So the range does not describe an overloaded healthy gear. It describes a friction joint that has almost let go, or a clutch set far too low.

| Way of failing | Published for robots? | Our model | Judgement |
|---|---|---|---|
| Path broken: teeth sheared off, key or shaft sheared, planet pin out | Yes, findings 1, 5 | `gear_broken` | Realistic. Keep |
| Friction joint slides: set screw, clamp, glue, slip clutch | Yes, findings 3, 4 | `gear_slip` | Realistic only if such a joint exists. It would normally begin at peaks, above 17.3 N·m, and get worse |
| Teeth ratchet: torque comes and goes in jolts | Known for strain-wave gears. No planetary measurement found | none | Our steady torque is a stand-in. Direction and energy loss are guesses |
| Joint loosens: play grows over hours | Yes, findings 2, 8 | play is fixed for each machine | Missing. We expect it to be a common early sign, but have no rate |
| Broken piece jams the gear | Described in a gear patent, finding 9 | none | Missing. The arm would be held, not dropped, but the motor stalls and a leg cannot fold |

**The safety conclusion survives.** For each of the first two rows a motor-side brake holds nothing.

**One exception to check in the drawing.** If the *motor's* screw ring slips but the brake sits on the gear's input shaft, the brake still holds the arm. If the brake sits on the motor, it does not. The place of the brake hub decides which faults it covers.

## Findings

**1. Impacts broke knee gears in a published robot study.**
- Value: no count. A control penalty on knee torque peaks above 5 N·m was added. Afterwards the policies "rarely broke knee gears".
- Source: Haarnoja and others, robot soccer with small humanoids, [arXiv 2304.13653](https://ar5iv.labs.arxiv.org/html/2304.13653), section "Regularization for Safe Behaviors".
- Type: user report in a research paper. Confidence: high that it happened, low for any rate.
- Limits: small robots with servo gears, not metal planetaries of our size.
- Affects: `topics/LEGRATIO.md`, `joint/cases/faults.py`.

**2. The same robots got worse mainly because hips became loose or angle sensors lost calibration.**
- Value: the decline was fast, but no hours are given. Regular maintenance was needed. The hip joints had also been changed to reduce fatigue breakages.
- Source: same paper, "Limitations" and "Robot Hardware and Motion Capture".
- Type: user report. Confidence: medium. The paper does not separate the two causes.
- Affects: `topics/WATCHMORE.md`, `topics/BENCHDAY.md`.

**3. A set screw kept working loose in a jumping robot joint, even with thread lock.**
- Value: 4 mm motor shaft, 5:1 planetary, about 1 N·m at the gear. The builder changed to a retaining glue, with a hand estimate of 5 MPa needed against about 25 MPa claimed.
- Source: [builder's log, 2019-01-11](https://blog-575.pages.dev/2019/01/11/pinions-set-screws-and-glue).
- Type: user report plus the builder's estimate. Confidence: medium. One builder, no count, and the later life of the glue is not reported.
- Affects: the hand-made shaft in `joint/outside/PARTS.md`.

**4. Some robot joints are designed to slip.**
- Value: a spring presses the gear's outer ring against the motor housing. Above the friction torque the ring turns. No torque figure is given.
- Source: patent [CN109591045A](https://patents.google.com/patent/CN109591045A/en), assigned to Unitree. A harmonic gear with a similar clutch is in [US10337561B2](https://patents.google.com/patent/US10337561B2/en). The Unitree patent [US12228201B2](https://patents.google.com/patent/US12228201B2/en) says falls and hits can damage joint gears.
- Type: maker's claim in patents. Confidence: high that the idea exists, low that any given product uses it.
- Meaning: if we ever buy a closed joint, ask whether it has a slip clutch. It would protect the gear and drop the load.
- Affects: `topics/GEARING.md` (closed actuators), `joint/cases/faults.py`.

**5. A planet's axle slid out and the gearbox collapsed.**
- Value: printed shoulder gearbox of a hobby arm, after two days of running at a show.
- Source: [builder's log, 2023](https://hackaday.io/project/185958/log/220730-gearbox-replacment-after-a-crash-at-maker-faire-prague-2023).
- Type: user report. Confidence: medium for the event, low for steel gears.
- Meaning: how planet pins are held matters as much as tooth strength.
- Affects: `topics/LEGRATIO.md`, gear choice.

**6. The kit's ratings are for still loads, for each stage's output, and the maker warns about shocks.**
- Value: 3:1 held 290 N·m; 4:1 failed at 270; 5:1 at 240; 9:1 at 180; 2:1 at 185; half-inch hexagonal socket at 250. Shock can break it inside these limits. Sideways load lowers them. The page does not say which part broke.
- Source: [REV load ratings](https://docs.revrobotics.com/ion-build/motion/maxplanetary-system/load-ratings). Stage order: [REV assembly guide for one motor](https://docs.revrobotics.com/ion-build-system/build-guides/maxplanetary-gearbox-assembly/neo-vortex), highest reduction nearest the motor.
- Type: maker's specification. Confidence: high for the figures. Medium for the order, because the guide is for another motor.
- A rival kit lists 320 N·m held for 3:1, 4:1 and the output, and failure at 310 for 5:1, with the same shock warning ([WCP](https://docs.wcproducts.com/welcome/gearboxes/planetaryx/general-info/load-ratings)).
- Affects: `topics/LEGRATIO.md`, `studies/legratio/parts.py`.

**7. An industrial maker separates daily, maximum and emergency torque.**
- Value at 15:1, as cyclic, maximum and emergency torque: PLE060 44, 70 and 88 N·m; PLE080 110, 176 and 220 N·m. The last figure is allowed 1,000 times. Continuous torque is lower: 35 and 93 N·m.
- Source: Neugart PLE catalogue, printed pages 21 to 23, in the repository as `docs/datasheets/revc/ple.pdf`.
- Type: maker's specification. Confidence: high.
- Affects: `topics/LEGRATIO.md`, `topics/GEARING.md`, stop planning in `topics/STOPBOARD.md`.

**8. Printed gears can survive days of leg-like load, with play that grows.**
- Value: two 7.5:1 printed actuators ran 57 hours, about 420,000 strides, with no failure. Another printed joint ran 60 hours lifting 0.5 kg on a 0.5 m arm, and its play rose slightly.
- Sources: [arXiv 2202.12395](https://arxiv.org/pdf/2202.12395), sections 3.5 and 4.5; [arXiv 2504.17249](https://arxiv.org/html/2504.17249v1), durability test.
- Type: measured. Confidence: high for these tests. They had no falls or brake stops.
- What it proves by hand: no failure in 2 × 57 = 114 unit-hours still allows 3.0 ÷ 114 = 2.6% per hour (95% confidence). That is only "better than one failure in 38 hours".
- This counts against exaggerated fear of gears: a third group reports no broken or loose gear since June 2018 on its printed-gear robot, without giving hours ([arXiv 2010.09308](https://ar5iv.labs.arxiv.org/html/2010.09308)).
- Affects: `EVIDENCE-MECHANICS.md`, `topics/LEGRATIO.md` (open designs).

**9. A broken tooth can jam a planetary gear.**
- Value: none. The text describes tooth pieces caught between planet and sun, and lock-up.
- Source: patent [US10969001B2](https://patents.google.com/patent/US10969001B2/en), background section. It concerns aircraft gears.
- Type: maker's claim in a patent. Confidence: medium that it can happen, low for how often in our size.
- Affects: `joint/cases/faults.py`, `topics/WHOLELEG.md`.

**10. A slightly loose hub destroys its key when torque reverses.**
- Value: none. Each reversal hammers the key, the gap grows and the key finally shears. Advice: tight in the shaft slot, sliding without clearance in the hub.
- Source: [Machine Design, 2000-05-01](https://machinedesign.com/motors-drives/article/21834636/shaft-keys-revisited).
- Type: expert article, not a test. Confidence: medium.
- Meaning: a robot joint reverses all the time, so "keyed" alone is not enough.
- Affects: the hand-made shaft and brake hub in `joint/outside/PARTS.md`.

**11. Whole field robots of about 2004 failed every 6 to 20 hours.**
- Value: mean time between failures of the whole vehicle, 13 studies. Effectors (wheels, tracks, arms) and control systems led the list.
- Source: Carlson thesis, [abstract page](https://digitalcommons.usf.edu/etd/980). The full text refused us.
- Type: measured, collected from field studies. Confidence: high for the abstract, low for our use. They were tracked vehicles, and we could not read a share for gears.
- Affects: `STATUS.md`, any claim about reliability.

**12. Accident insurers ask for twice the load, and for a second holding device where people must be underneath.**
- Value: mechanical transmission parts and safety devices must stand static and dynamic stress at double the weight load. For us that is 2 × 17.3 = 34.6 N·m.
- Source: DGUV FBHM-005, 2021, [Table 1 row A3 and Table 2 item 1.1](https://publikationen.dguv.de/widgets/pdf/download/article/4334).
- Type: official guidance for machines, not for legged robots. Confidence: high for the text.
- Meaning: our brake stop, 84 N·m, is the harder requirement. The guidance does not promise that a motor brake covers a broken gear.
- Affects: `topics/HOLDARM.md`, `PROTECTION.md`.

**13. A drive-safety manual treats a loosened sensor coupling as a fault that must be considered.**
- Value: it must be ruled out by design if the control cannot detect it.
- Source: [Kübler encoder manual, page 47](https://www.manualslib.fr/manual/9212/K%C3%BCbler-Sendix-58-Fs2.html?page=47), citing EN 61800-5-2. We did not read the standard.
- Type: maker's reading of a standard. Confidence: medium.
- Meaning: the same choice, detect it or design it out, is a good rule for our load couplings.
- Affects: `topics/WATCHER.md`, `topics/VIRTUALJOINT.md`.

## Contradictions with our pages

| File, line | It says | The source or arithmetic says |
|---|---|---|
| `topics/LEGRATIO.md`, 47 | 15:1's 5:1 stage is weaker, 240 against 270 N·m for the 4:1 | True only if that stage is at the output. In the maker's order both choices end in the 3:1 stage and are limited by the 250 N·m socket |
| `independent/commercial/studies/legratio/parts.py`, 22 | 3:1 + 5:1 fails at 240 | 250 in the maker's order. The effect on the margins is small |
| `joint/cases/faults.py`, 85 | A slip torque of 4 to 14 N·m, source "new here" | No source supports the range. It is far below any tooth strength and fits only a loose friction joint |
| `topics/HOLDARM.md`, second gear | The same kind of gear as the first, so one design flaw could hit both | Not contradicted, but incomplete. Shared hubs, shafts and screws are common causes too |

**Evidence against our current advice.** We advise a $100 kit whose maker gives no shock, fatigue or life figure, for a joint that will see 84 N·m stops. A maker who does publish such figures needs a gearbox 4.5 times as heavy (2.6 ÷ 0.58 kg) to put that stop inside its cyclic figure. The kit is fine for a guarded bench. We have no evidence that it is fine for a walking robot.

**Evidence for it.** The still-load strength is 14 times the holding load (250 ÷ 17.3 = 14.5), printed gears survived 57 hours, and a cheap gear is easy to replace.

## What remains unknown

- **Failure rate of small steel planetary gears in robots.** We searched for legged-robot gear failures, durability tests, forum reports on common actuators, robot falls, reliability handbooks and field statistics. We found events but no rate. The web search allowance then ran out, so this is not a complete search.
- **D-shafts and torque couplings in robots.** We found no published failure with figures for either. Our advice on them is reasoning.
- **Which part of the kit breaks first,** and whether it lets go, ratchets or jams.
- **Shock strength of the kit,** including being driven backwards by a brake.
- **How many stops of 84 N·m it survives.**
- **The kit's key size, shaft steel and screw torque.** The drawing address we tried did not open.
- **Forum evidence on this exact kit.** The main competition forum timed out. Teams may well have reported failures there.
- **Whether a slip shows up first as a growing offset** in a real joint. We think so, but it is reasoning.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

**Card 1. Break one gear on purpose.**
- Question: what breaks first, and does it let go, ratchet or jam?
- Why: it decides which of four fault models is right.
- Method: unpowered. Fix the input of one spare kit. Load the output slowly with a lever behind a closed guard, people clear, and record torque against angle until well after the break. Open it and photograph.
- Expected by hand: about 250 N·m, at the output socket. With a 1 m lever that is 250 N.
- Would change our minds: a break below 170 N·m (twice the stop), or a steady slip.
- Load: hardware. Priority: high.

**Card 2. Repeated brake stops.**
- Question: does play grow after many 84 N·m stops?
- Why: the kit has no shock or life figure.
- Method: guarded rig with an inertia wheel instead of a hanging arm, so nothing can fall. Measure play, hub offset and screw marks after 1, 10, 100 and 1,000 stops.
- Expected by hand: 84 ÷ 250 = 34% of breaking load, so no break in 1,000. Play may grow.
- Would change our minds: play doubled, a moved screw mark or a cracked tooth. Then use the PLE080 or softer stops.
- Load: hardware. Priority: high.

**Card 3. Four fault models instead of one.**
- Question: do the stop board's conclusions change with ratcheting, loosening and jamming?
- Method: add three cases: torque that jumps between zero and a peak at each tooth; a slip limit that starts at 35 N·m and falls with every slip; a joint that locks. Use new machines.
- Expected by hand: ratcheting still drops the arm, because its average is under 17.3 N·m. Loosening should show 0.02 to 0.06 rad of offset before the drop. The jam holds the arm and stalls the motor.
- Would change our minds: loosening is noticed in time in most runs. A warning would then be worth more than a second brake on light joints.
- Load: heavy. Priority: high.

**Card 4. A slow offset check.**
- Question: can the difference between motor angle and joint angle warn before the drop, without false alarms?
- Method: on stored healthy runs, compare the offset at rest and under equal load from one start to the next.
- Expected by hand: healthy change below the play, at most 30 mrad in our draws. With 5.8 mrad of play, a 15 mrad limit should work.
- Would change our minds: healthy scatter above 30 mrad.
- Load: light. Priority: medium.

**Card 5. Screws and hubs.**
- Question: do the made parts loosen?
- Method: paint marks on every load-path screw. Cycle ±35 N·m for 10,000 cycles on a guarded rig. Compare a key alone with a key plus clamp.
- Expected by hand: ±35 ÷ 15 = ±2.3 N·m at the 8 mm shaft, 580 N on the key. The clamped one should not move.
- Would change our minds: a clamped hub that moves.
- Load: hardware. Priority: medium.

## Sources opened

| Source | What we read |
|---|---|
| [arXiv 2304.13653](https://ar5iv.labs.arxiv.org/html/2304.13653) | About the first 100,000 of 137,000 characters, through an automatic page reader: gear, hardware and limitation passages |
| [arXiv 2202.12395](https://arxiv.org/pdf/2202.12395) | Text search of the PDF: lifecycle test and results |
| [arXiv 2504.17249](https://arxiv.org/html/2504.17249v1) | Durability test, through the page reader |
| [arXiv 2010.09308](https://ar5iv.labs.arxiv.org/html/2010.09308) | Gear passages, through the page reader |
| [arXiv 2011.03085](https://arxiv.org/pdf/2011.03085) | Text search. It warns that hard floor impacts can strip servo gears, without a count |
| [arXiv 2410.16591](https://arxiv.org/pdf/2410.16591) | Text search. For its 120 N·m peak the authors calculate that a compound planetary would need six planets. A calculation, not a failure |
| [arXiv 1905.05626](https://arxiv.org/pdf/1905.05626) | Repairs section. It says strengthening the broken part often moves the failure elsewhere |
| [arXiv 2510.07197](https://arxiv.org/pdf/2510.07197v1) | Text search. Teeth sized with the Lewis formula, tested to 18 N·m, no break test found |
| [MIT Cheetah actuator paper](https://fab.cba.mit.edu/classes/865.18/motion/papers/mit-cheetah-actuator.pdf) | Text search only. No gear failure passage found |
| [REV load ratings](https://docs.revrobotics.com/ion-build/motion/maxplanetary-system/load-ratings), [assembly guide](https://docs.revrobotics.com/ion-build-system/build-guides/maxplanetary-gearbox-assembly/neo-vortex), [tips](https://docs.revrobotics.com/ion-build-system/motion/maxplanetary-system/assembly-tips-and-tricks), [kit page](https://www.revrobotics.com/rev-25-2109/) | Ratings, stage order, "snug" screws, keyed input without set screws |
| [WCP load ratings](https://docs.wcproducts.com/welcome/gearboxes/planetaryx/general-info/load-ratings) | Whole page, through the page reader. Its charts are images we could not read |
| Neugart PLE catalogue, in the repository | Printed pages 20 to 24 |
| [DGUV FBHM-005](https://publikationen.dguv.de/widgets/pdf/download/article/4334) | Pages 1 to 6 and a search of Table 2 |
| Patents [CN109591045A](https://patents.google.com/patent/CN109591045A/en), [US12228201B2](https://patents.google.com/patent/US12228201B2/en), [US10337561B2](https://patents.google.com/patent/US10337561B2/en), [US10969001B2](https://patents.google.com/patent/US10969001B2/en) | Background and mechanism, through the page reader. The third only in part |
| [Set screw log](https://blog-575.pages.dev/2019/01/11/pinions-set-screws-and-glue), [collapsed gearbox log](https://hackaday.io/project/185958/log/220730-gearbox-replacment-after-a-crash-at-maker-faire-prague-2023) | Whole pages, through the page reader |
| [Machine Design on keys](https://machinedesign.com/motors-drives/article/21834636/shaft-keys-revisited) | Whole article, through the page reader |
| [Kübler manual, page 47](https://www.manualslib.fr/manual/9212/K%C3%BCbler-Sendix-58-Fs2.html?page=47) | That page only |
| [Carlson thesis](https://digitalcommons.usf.edu/etd/980) | Abstract page only |
| [Unitree G1 forum report](https://forum.mybotshop.de/t/unitree-g1-edu-g1s-hardware-malfunctioning-mostly-on-arms/1323) | Whole thread. The owner suspects a broken wrist gear, unconfirmed, so it is not a finding |

**Could not open:** Chief Delphi forum (timed out); Katz's 2018 actuator thesis, the Carlson thesis text and a US Navy mechanical reliability handbook (refused); a RoboCup team paper on servo gears (timed out); the kit's coupler drawing and an ODrive motor page (address not found); a Kollmorgen paper on vertical axes (not checked, access limit).
