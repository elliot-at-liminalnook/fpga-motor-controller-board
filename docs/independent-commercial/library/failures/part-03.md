# Gear, shafts, hubs and screws: how the load path fails, and what our fault list misses

**Hardware checks and bench steps on this page are proposals. None is an approved procedure.**

Written 2026-12-23. Reading and hand arithmetic only. Nothing was built, run or measured. All joint numbers are our simulation or estimates unless a maker is named.

## Verdict

1. **The worst gap is one loose clamp in the wrong place.** If the arm's hub slips *beyond* the joint angle sensor, motor and sensor still agree. By hand, none of our stopping rules trips. The arm falls to the bottom in about 0.2 s.
2. **Our list has only two single faults for this part: "gear slips" and "coupling broken".** Both arrive as a step. In both, the simulated sensor still sees the arm.
3. **Six more kinds are missing:** slow loosening, a jam, growing play, a twisted output shaft, rising friction and skipping teeth.
4. **Noticing does not save the arm.** The watcher noticed both faults in 16 of 16 runs each, and 31 of those 32 arms were still not stopped. The brake sits on the wrong side of the break.
5. **Loosening in service is documented.** One robot-arm maker issued a safety notice for an elbow joint that can loosen (finding 1). We found no failure rate for a gear like ours.

**Three things to do on paper now:** put the joint sensor's magnet on the arm itself, past the last clamp. Compare the torque in each order with the torque the drive reports. Measure play, offset and friction at every start and keep the record.

## Words

- **Load path:** every part that carries torque from motor to arm.
- **Hub:** the piece that clamps a wheel, disc or arm to a shaft.
- **Play:** free movement before the teeth touch. **mrad:** a thousandth of a radian, 0.4 mm at our hand.
- **Preload:** the squeeze of a tightened screw. Friction from that squeeze carries the load.
- **Yield:** the stress at which metal stays bent.
- **Feed-forward torque:** torque the robot computer sends in advance to carry the arm's weight.

## Where it breaks decides who can help

The path is: motor, screw ring, 8 mm shaft with the brake hub, 5:1 stage, 3:1 stage, half-inch hexagon shaft, force flange, arm. The motor-side parts are [not drawn yet](../../../../independent/commercial/joint/outside/PARTS.md).

| Break | Motor brake holds the arm? | Today's rules notice? |
|---|---|---|
| Motor's screw ring, with the brake hub on the gear's input shaft | **Yes**, after a drop | Yes |
| Brake hub on its shaft | No, but the motor still can | Only when the brake is needed |
| Input key, gear teeth, planet pins, hexagon shaft | No | Yes, if the joint sensor is on the arm |
| Clamp or flange **beyond** the joint sensor | No | **No** |
| Gear housing's mounting screws, sensor fixed to the housing | No | **No**, for the same reason |
| Gear housing's mounting screws, sensor fixed to the frame | No | Yes |

The simulated sensor reads the true arm angle (`joint/outside/sensors.py`, function `angle`). So the simulation assumes a perfect mounting. The angle study already says two hubs on one gear shaft [both miss a slipping arm clamp](../angle/sensors.md). No simulated fault tests it.

## How it fails

"Seen" means by today's paper design. Likelihood is our judgement, not a rate.

| # | Failure | How it starts | Who notices, how fast | What happens to arm or robot | In the 97 faults? |
|---|---|---|---|---|---|
| A | Path breaks: tooth, key, pin, shaft | Fall, landing, hard brake stop, fatigue | Watcher, 22 ms middle, 55 worst (simulated) | Arm falls. A leg joint goes limp | Yes, "coupling broken" |
| B | Friction joint slides below the load | Screw or clamp has lost its squeeze | Watcher, 47 / 255 ms (simulated) | Arm falls | Yes, "gear slips", 4 to 14 N·m |
| C | Hub or housing slips outside what the sensors see | Same as B | **Nobody** | Arm falls, and the robot thinks it is in place | **No** |
| D | Hub creeps a little at each peak | Lost preload, reversing load, worn key | Watcher at about the third 20 mrad slip | Holds at first. A stop in motion can finish it | **No** |
| E | Jam | Tooth piece, loose screw or seized pin in the mesh | In motion about 10 to 20 ms. At rest nobody, until the next move | Arm stops hard and stays. Opening the brake does not free it | **No** |
| F | Play grows | Wear, hammering, worn hexagon | Nobody up to about 109 mrad | Arm drops through the gap with the brake shut | **No**. Play is fixed, 2 to 30 mrad |
| G | Output shaft twisted for good | Brake stop near 100 N·m | Watcher after about two such stops | Hand is off by 8 mm a stop. Shaft is weakened | **No** |
| H | Friction rises | Lost grease, side load, worn bearing | Nobody | Hot motor. Hides a weak brake. Can come before E | **No**. Friction is fixed for each machine |
| I | Teeth skip | Worn teeth, spread housing | Watcher, probably as in B | Arm drops in jolts | **No**, B stands in for it |
| J | Motor's screw ring lets go | Lost preload under reversing load | Watcher, about 22 ms | Brake catches the arm after about 65 mm | **Only as A**, which is too harsh here |
| K | Brake hub slips | Lost preload at its screws | At a stop, 146 / 209 ms (simulated) | Drive is told to let go, arm falls | Yes, "brake does not grip" |

Two pairs also touch this part: "gear slips, joint angle sensor frozen", where 8 of 16 runs were missed, and faults with a brake that does not grip. The first is the nearest thing we have to C, but it needs two broken parts. **C needs one.**

Simulated times come from [every fault on one joint](../../../../independent/commercial/joint/cases/results/level1-confirmation.md).

## In a robot with 24 joints

- **There are 24 of each part.** If one joint breaks with a small chance p per hour, the robot sees about 24 p. We found no p for a gear like ours.
- **Limp is worse than locked.** In one published humanoid simulation a limp knee or hip roll was survived in 0% of walks. Locked leg joints were survived in 81% on average ([one joint](../fall/onejoint.md)). A to D make a joint limp and no motor brake changes that. E makes it locked.
- **One assembly mistake can be in all 24 joints.** The same person, wrench and missing thread lock are a shared cause. A spare joint does not help against it.
- **A second gear helps only on a separate path.** If it bolts to the same hub, C and D defeat both holders. [HOLDARM](../../topics/HOLDARM.md) should say so.

## What the list misses, ranked by harm times likelihood

Constants used below: load G = 17.28 N·m, arm J = 0.18 kg·m², rotor seen at the joint 5.69e-4 × 225 = 0.128 kg·m², gear stiffness k = 1,614 N·m/rad, position gain 400 N·m/rad, hand at 0.4 m. Rules: off its path 100 mrad, faster than ordered 1.5 rad/s, motor and joint apart 65 mrad ([data](../../../../independent/commercial/joint/outside/data.py), [boards](../../../../independent/commercial/joint/outside/boards.py) line 26). Level arm, nominal machine, no gear friction unless stated.

### 1. Hub slips beyond the joint sensor (C). Harm very high, likelihood medium

**Proposed fault `hub_past_sensor`:** the arm gets no gear torque from t0. The joint sensor and force sensor stay on a stub of 0.001 kg·m² (our guess) that still turns with the gear. Second version: the clamp passes 4 to 14 N·m.

**Expected by hand:**
- The arm accelerates at 17.28 ÷ 0.18 = 96 rad/s².
- After 50 ms it is 0.5 × 96 × 0.05² = 0.12 rad down, 48 mm at the hand.
- It passes the bottom after 1.854 × √(0.18 ÷ 17.28) = 0.19 s, at √(2 × 17.28 ÷ 0.18) = 13.9 rad/s. That is 5.5 m/s at the hand and 17.3 J.
- The motor still gets 17.28 N·m of feed-forward and moves up by 17.28 ÷ 400 = 43 mrad. The limit is 100.
- Its highest speed is about 0.9 rad/s: 17.28 ÷ 0.128 ÷ (55.9 × 2.72). The limit is 1.5.
- Motor and stub agree, because the twist in the gear goes away.
- Motor torque and force flange both fall to about zero. So the board's advice "force sensor and motor torque disagree" stays quiet too.
- **Predicted: 16 of 16 missed at rest.** In the fastest jobs the extra feed-forward brings the speed near 1.5 rad/s, so a few may be noticed.

**What would see it:** ordered feed-forward minus reported motor torque. At rest it is under about 3 N·m on a healthy joint, and 17.3 N·m here. A limit of 8 N·m for 100 ms is a first guess. A person lifting the arm with 43 N looks the same, so false stops must be tested. **This alarm does not save the arm.** It only stops the robot from trusting it.

### 2. Slow loosening (D). Harm high, likelihood medium to high

**Proposed fault `clamp_creeps`:** the slip limit starts at 25 N·m, drawn from 20 to 35. It falls by a tenth for every 20 mrad of slip. All three numbers are our choice.

**Expected by hand:**
- The fast jobs need 17.28 + 0.18 × 64 = 28.8 N·m at their peak, so they slip. Quiet holding at 17.28 does not.
- After three slips the limit is 25 × 0.9³ = 18.2 N·m. After four it is 16.4, and the arm falls.
- Healthy twist and half the play use up about 16 mrad of the 65 limit. So the watcher trips at the third slip, 60 mrad.
- At that moment the clamp has 18.2 - 17.28 = 0.9 N·m left. At rest the arm holds, barely.
- At only 1 rad/s the stop needs 0.5 × 0.18 × 1² ÷ 0.9 = 0.1 rad of slip. That drops the limit below the load, **so the arm falls during the stop that was meant to save it.**

**Consequence:** the present limit warns too late for a joint in motion. A trend from start to start could warn at the first slip. The computer rounds the start angle to whole motor turns (`joint/host.py` line 38), so creep stays visible until somebody calibrates it away.

### 3. Jam (E). Harm medium to high, likelihood low to medium

**Proposed fault `gear_jam`:** from t0 the gear is locked to its housing, with the arm still on its spring k. Second version: it breaks free at 100 N·m and is then "coupling broken".

**Expected by hand, lowering at 6 rad/s:**
- Peak torque is 17.28 + √(17.28² + 1,614 × 0.18 × 6²) = 121 N·m. The kit's aluminium shaft yields near 100.
- With the softer shaft, about 650 N·m/rad for the whole joint, the peak is 84 N·m.
- The arm stops within about 104 ÷ 1,614 = 64 mrad, 26 mm.
- "Faster than ordered" or "off its path" trips after about 10 to 20 ms.
- At rest nothing trips. The next move is caught after the plan has gone 0.1 rad.
- **The arm does not fall. But whoever is pinched stays pinched,** because opening the brake frees nothing. A stuck arm needs a way to unbolt it.

### 4. Play that grows (F). Harm medium, likelihood high

**Proposed fault `play_grown`:** play of 35, 100 and 262 mrad. Brake shut, a person lifts the arm through the play and lets go. The last value is one user's report of about 15° ([play](../gears/play.md)).

| Play | Hand drops | Speed at contact | Torque if nothing slips |
|---:|---:|---:|---:|
| 35 mrad | 14 mm | 2.6 rad/s | 65 N·m |
| 100 mrad | 40 mm | 4.4 rad/s | 94 N·m |
| 262 mrad | 105 mm | 7.1 rad/s | 139 N·m |

- Method: speed = √(2 × 96 × play), then the same peak formula as for the jam.
- The brake slips at 4 × 15 = 60 N·m, or 105 for the strongest one. So the larger peaks turn into brake slip.
- The 65 mrad rule allows 2 × (65 - 10.7) = 109 mrad of play if the two sensors were matched at mid-play. **The hand is then 43 mm loose and nobody has said anything.**
- Each contact is a hammer blow on the next weak part, so F can lead to A, D or G.

### 5. Output shaft stays twisted (G). Harm medium, likelihood medium with the kit's own shaft

**Proposed fault `shaft_twisted`:** every stop above 100 N·m adds 20 mrad for good (our choice).

**Expected by hand:**
- Stress is torque ÷ 402 mm³. The strongest slipping brake reaches 120 N·m, so 299 MPa. The aluminium yields at about 248 to 290 MPa ([kit](../gears/kit.md), [review](../gears/REVIEW.md)).
- One such stop moves the hand 8 mm. Holding twist and half the play already use 28 to 32 mrad, so the second stop reaches the 65 limit.
- The maker's own fix is a steel shaft from elsewhere. **Removing this fault by design is better than detecting it.**

### 6. Friction that rises (H). Harm low at first, likelihood medium

**Proposed fault `gear_drags`:** both friction terms times 3 and times 6.

| Friction | Current while raising, near level | Copper heat | Lag behind the plan |
|---|---:|---:|---:|
| as modelled | 16 A | 1 | 7 mrad |
| × 3 | 20 A | 1.6 times | 20 mrad |
| × 6 | 27 A | 2.8 times | 40 mrad |

- Method: (17.28 × (1 + 0.119 × f) + 0.61 × f) ÷ 15 ÷ 0.083.
- No limit is reached: 60 A and 100 mrad. **Predicted: missed in all runs.**
- A dragging gear also carries part of the arm, so a weak brake can pass its test.
- Real grease or bearing damage may give any factor. The two factors are only test sizes.

### 7. Motor's screw ring lets go (J). Harm medium, likelihood medium

**Proposed fault `motor_ring_loose`:** the motor turns alone, but the brake still acts on the gear's input shaft.

**Expected by hand:** noticed after about 22 ms, as in the simulated "coupling broken". The brake grips 28 ms later. The arm has fallen 0.12 rad and moves at 4.6 rad/s. The weakest brake, 60 N·m, stops it in another 0.05 rad. Total about 65 mm, then **held**. This shows what the place of the brake hub is worth.

### 8. Skipping teeth (I). Harm high, likelihood low

**Proposed fault `teeth_skip`:** torque jumps between zero and a peak at every tooth. We have no source for tooth pitch or peak in this gear, so both are **unverified**. By hand the arm falls if the average is under 17.28 N·m. Do this one last: "gear slips" gives nearly the same answer.

## Findings from outside

**1. A robot-arm maker found that an elbow joint can loosen in service.**
- Value: serial numbers 2017303741 to 2019301678. No count of failures. Causes named: certain programs and missing yearly inspection.
- Thousands of protective stops had been reset within milliseconds, which hid the warning. The fix is a mechanical lock and yearly tightening with a torque wrench.
- Source: Universal Robots, [notice of 24 September 2019](https://universal-robots.com/articles/ur/safety/product-alert-safety-notice-for-cb3-ur10) and its [questions page](https://www.universal-robots.com/articles/ur/safety/faq-for-product-alert-safety-notice-for-cb3-ur10/).
- Type: maker's safety notice. Confidence: high for the event. The page does not say that an arm fell.
- Affects: `topics/STOPBOARD.md` (never restart by itself after repeated stops), `topics/HOLDARM.md`.

**2. Loose screws inside a robot joint have disabled its brake.**
- Value: one user, one brake. Screws fell out of the brake's coil, and other small joint screws came loose too. The first was noticed on a new robot.
- Source: [user forum, 1 September 2021](https://forum.universal-robots.com/t/loose-screws-in-joints/16234). Type: user report. Confidence: medium.
- Affects: `joint/outside/PARTS.md`. One loose screw can cause B, E or K.

**3. Our own brake's maker warns about the same thing.**
- Value: size 80 fixes the brake disc to the shaft with M4 screws at 2.6 N·m, supplied by the customer. The clamped length should be at least 3 to 5 screw diameters, or lost preload can loosen the joint.
- Source: mayr B.8981.EN, pages 16 (table 5.2.2) and 23, `docs/datasheets/rev-e/mayr8981.pdf`. Type: maker's specification. Confidence: high.
- Meaning by hand: 12 to 20 mm of clamped length for M4. The hub drawing must leave room for it.
- Affects: the hand-made hub in `joint/outside/PARTS.md`.

**4. Surgical robot arms were recalled for a drive screw that can break and let the carriage move freely.**
- Value: 9 units in the 2023 recall. Affected arms were picked out from friction data. In 2025 a second recall followed, because the check did not tell technicians whether an arm had passed.
- Source: US regulator, [Z-1262-2023](https://api.fda.gov/device/recall.json?search=product_res_number:%22Z-1262-2023%22&limit=1) and [Z-1232-2026](https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfRes/res.cfm?id=217501). Type: official record. Confidence: high.
- Limits: a ball screw, not a planetary gear.
- Meaning: a friction trend can find a load path before it breaks. A check whose result nobody sees is worthless.
- Affects: `topics/BENCHDAY.md`, the start test in `topics/STOPBOARD.md`.

**5. Gear-fixing screws also come loose in hospital machines.**
- Value: 172 and 98 units in the two records we opened. The named signs are noise, a sensor error and no more sideways movement.
- Source: US regulator, [Z-1176-2026 and Z-1177-2026](https://api.fda.gov/device/recall.json?search=reason_for_recall:%22ceiling+movement+gear%22&limit=2). Type: official record. Confidence: high. It is a slow ceiling rail, not a robot joint.

**6. In a small robot's drop test, gears broke before the body did.**
- Value: gearbox failures began at 75 cm with the motors on and at 100 cm with them off. A spur gear in the gearbox was the usual broken part.
- Source: [arXiv 2508.01149](https://arxiv.org/pdf/2508.01149), Table III and the text below it. Type: measured, few drops. Confidence: medium.
- Limits: tiny hobby servos, not our gear. Meaning: a motor that holds on during a fall may load the gear more.
- Affects: `topics/LANDCATCH.md`.

**7. The aluminium shaft has little fatigue margin at our peak load.**
- Value: 159 MPa for 500 million fully reversed bending cycles, smooth sample, typical value.
- Source: [7075-T6 data sheet copy](https://quickparts.com/wp-content/uploads/2024/05/Aluminum-7075.pdf). Type: published typical value.
- By hand: in shear about 0.577 × 159 = 92 MPa. Our 34.56 N·m peak gives 86 MPa, before any notch.
- Confidence: medium. The kit's temper is not stated, and our load seldom reverses fully.
- Affects: the shaft choice in `joint/outside/PARTS.md`.

Earlier library findings used here, not repeated: broken knee gears and loose hips in robot soccer, a set screw that kept backing out, and a gear patent that describes lock-up after tooth loss ([failure](../gears/failure.md)). Users also report broken output castings on this exact kit ([kit](../gears/kit.md)).

## Evidence against our current advice

- **"The watcher notices a broken gear" depends on a bracket nobody has drawn.** VIRTUALJOINT's numbers hold only if the sensor is on the arm.
- **A hard brake stop is itself a cause of D and G.** Closing the brake is still right when the drive is faulty. With a healthy drive, slow down first.
- **Our boards do not reduce the harm of A to D.** Good screws, a steel shaft and a separate second holder do.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

**Card 1. Four new faults in the virtual joint.**
- Question: do `hub_past_sensor`, `clamp_creeps`, `gear_jam` and `gear_drags` pass every rule, as predicted?
- Why: these are the ranked gaps that need no new physics.
- Method: plant each on 16 new machines, at random moments and at top speed downwards.
- Expected: first and last missed; creep caught at 60 mrad but dropped in motion; jam caught in 10 to 20 ms when moving.
- Would change our minds: `hub_past_sensor` noticed in more than half the runs at rest.
- Load: heavy. Priority: 1.

**Card 2. Ordered against reported torque.**
- Question: can this rule run without false stops?
- Method: read the stored healthy runs. Take the largest difference that lasts 100 ms, at rest and in motion, with and without pushes.
- Expected: under 3 N·m at rest without pushes, up to about 20 N·m when a person lifts.
- Would change our minds: over 8 N·m at rest without a push. Then use it only in the start test.
- Load: light. Priority: 1.

**Card 3. Start test for the load path.**
- Question: can one small push each way measure play, creep and friction?
- Method: arm on its support, brake open, guarded, people clear. Turn the motor slowly both ways at low torque and record both angles and the current.
- Expected: play within 5 mrad, friction within 20%.
- Would change our minds: scatter above 15 mrad between starts.
- Load: hardware. Priority: 2.

**Card 4. Do the hubs hold?**
- Question: does a clamped hub creep under reversing load?
- Method: guarded rig, no hanging arm. ±35 N·m for 10,000 cycles, paint marks on every screw, sensors before and after each clamp.
- Expected: no movement above 1 mrad.
- Would change our minds: any mark that moves.
- Load: hardware. Priority: 2.

## Not known

- **A failure rate** for small steel planetary gears, hubs or screws in robots. Our searches for legged-robot gear failures, loosened joint screws, planetary failure reviews and arm-drop recalls gave events, no rate.
- **A published case of exactly C,** a slip past the joint sensor. We did not find one. The mechanism is our reasoning.
- **Whether the UR elbow ever came apart.** The maker's pages do not say.
- **How this gear really breaks:** open, skipping or jammed.
- **Number and strength of the motor's M3 screws.** Not checked here.
