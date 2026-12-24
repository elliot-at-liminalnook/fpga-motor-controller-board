# Audit: whole-robot, falling, landing and stepping simulations

**Most directions were already known. Most numbers for our own layout were not.** We split nine studies into 21 results. 10 were already known, 9 were a known idea with an unknown number, and 2 look new.

**A page of hand sums should come before the next whole-robot run.** Sums A to C below predict a main result from numbers that were already in the model. Sum D gives only a direction, and sum E a minimum. Our pages held several of these sums already, but used them to check the runs, not to decide whether to run.

**The two new-looking results are both about when and where to cut the supply.** Cutting one joint instead of a whole leg changed our advice. Waiting before the cut is still a proposal. We found nobody who had published either, after a short search.

Written 2026-12-23. "Ours" means our simulation. Nothing of ours was built or measured. The sums here are by hand; no code was run. HOLDARM, GUARD and FALSESTOP belong to [the stop audit](audit-stops.md). [ROBOTS](../../topics/ROBOTS.md) is a survey, not a simulation, so it is left out.

## Terms

- **Weight centre:** the point where the whole mass balances. Its height is *h*, 0.71 m here.
- **Lean time:** √(h/g) = √(0.71/9.81) = 0.27 s. An uncorrected lean of a simple pendulum grows 2.7 times in this time.
- **Capture point:** weight-centre position plus speed × lean time. If it leaves the sole, the ankles alone cannot save the robot.
- **Gravity stiffness:** m·g·h, the torque per radian with which gravity pulls a leaning robot over.
- **Reflected inertia:** the motor's spinning mass as felt after the gears. It grows with the ratio squared.
- **Single support:** only one foot carries the robot.
- **Branch:** one supply cable feeding several drives.

## Verdicts

| # | Study and result (ours) | Verdict | Why |
|---|---|---|---|
| 1 | [ROBOTSTOP](../../topics/ROBOTSTOP.md): put the foot down, then stand. Braking everything in mid step felled 45 of 76 | **Already known** | S1, S2, sum A |
| 2 | ROBOTSTOP: a push of 10 to 15 N·s fells a robot that may not step | **Already known** | S3, capture point |
| 3 | ROBOTSTOP: no safe crouch on a stopped knee or ankle pitch | **Already known** | Geometry: one leg stays long |
| 4 | ROBOTSTOP: news of the stop may take 100 ms | Worth checking | 0.1 s is well under one lean time. The limit was unknown |
| 5 | ROBOTSTOP: cut only the bad joint (2 of 76 fell), not its whole leg (22 of 76) | **Genuinely new** | Nothing found on supply wiring and falls |
| 6 | [WHOLELEG](../../topics/WHOLELEG.md): cut the branch 1 s after braking a knee, not after 10 ms | **Genuinely new**, weak | 0 against 2 of 12 falls can be chance |
| 7 | WHOLELEG: a locked leg cannot hold the full robot on one foot | **Already known** | Sum A |
| 8 | WHOLELEG: healthy landings and swings trip limits copied from one joint | Worth checking | Sum C explains the swings, not the landings |
| 9 | [ROBOTPACK](../../topics/ROBOTPACK.md): the watching board stopped 24 of 24 healthy deep crouches | **Already known** | Sum C: load ÷ gear stiffness passes the limit |
| 10 | ROBOTPACK: holding a crouch overheats, moving does not | **Already known** | Heat follows average current squared |
| 11 | [RECOVER](../../topics/RECOVER.md): stiffer joints plus twist correction cure the crouch | Worth checking | Known idea. Sum D gives only the direction |
| 12 | RECOVER: lean against a one-sided load | **Already known** | 1 kg × 0.27 m ÷ 44.5 kg = 6 mm |
| 13 | RECOVER: the voltage check for a slipped sensor is blind at low speed | **Already known** | S6 |
| 14 | [STEPPING](../../topics/STEPPING.md): the sole must be stiff | **Already known** by hand | Sum A |
| 15 | STEPPING: body sensor within 0.25°, joint zeros within 0.2 to 0.3° | Worth checking | Known need, unknown number |
| 16 | STEPPING: about 60 N·m at the heavy joints; drive timing does not decide | Worth checking | Sum E. S5 trains for delays up to 10 ms |
| 17 | STEPPING: walking on with a limp joint fails | Worth checking | S4 had it first, for another robot |
| 18 | [LANDCATCH](../../topics/LANDCATCH.md): the brake is too late above about 1.2 m/s; a block at the end of travel catches | **Already known** by hand | Sum B |
| 19 | LANDCATCH: tied windings halve the leg force; brake after tying makes the leg bounce | Worth checking | Known effect, unknown size |
| 20 | [BALANCE](../../topics/BALANCE.md) and [LEGRATIO](../../topics/LEGRATIO.md): ankle torque limits the push; 15:1 lands harder than 12:1 | Worth checking | Both principles known (S3, S7). Our margins were not |
| 21 | [DISTURBANCE](../../topics/DISTURBANCE.md): no detector softens a fast bare hit; 0.2 to 6 N of push can be felt | Worth checking | First half known since 2007 (S8). The newtons are ours |

Several rows mix a known part and an unknown part. We gave each the verdict of the part that cost the runs.

## What each study changed, and the cheaper route

| Study | Decision it changed | Cheaper route |
|---|---|---|
| ROBOTSTOP | One switch per joint, or two branches per leg. Never close all brakes in mid step | Take the stop rule from S1 and S2. Simulate only the wiring table |
| WHOLELEG | A one-second wait before the cut, still a proposal | Sums A and C first. Then only the knee, with full body weight from the start |
| ROBOTPACK | The board subtracts gear twist before judging | Sum C, two minutes. Then one crouch to confirm |
| RECOVER | 800 N·m/rad, twist correction, lean | Stiffness and lean by hand. Simulate only sensor slips |
| STEPPING | Stiff sole, sensor after the gears, level the body sensor | Sums A and E. Then the sensor scans, which no sum replaces |
| LANDCATCH | Rubber block for catching, brake for holding | Sum B, then ask the block's maker for its curve |
| BALANCE | No need for faster messages. Brake one joint, hold the rest | Capture-point sum for the push. Simulate only the lost drive |
| LEGRATIO | Start at 15:1 | A torque, speed and heat table. The landing runs did not decide it |
| DISTURBANCE | No custom drive for touch. Software before finer sensing | Read S8 and S9 first. Then record one real joint |

**Fair to the simulations:** they also exposed things no sum would show. Examples are a balance program that crashed after a fall, a supply sum that hid returned energy, and healthy legs that fell 1.5 to 2 s after a false stop.

## The five sums

### A. Does a robot with locked joints stand?

It stands only if floor and gears push back harder than gravity pulls.

- These lines are ROBOTSTOP's own hand sum. Gravity: 45.5 kg × 9.81 × 0.71 m = 317 N·m/rad.
- Floor under one foot, forward: 4 corners × 20,000 N/m × (0.09 m)² = 648 N·m/rad.
- Three gears in a row, 1,614 N·m/rad each: 1,614 ÷ 3 = 538.
- Together: 1 ÷ (1/648 + 1/538) = 294. **Less than 317, so it falls.** With two feet it is 588, so it stands.
- Sideways on one foot, with the 35 mm half width of the sole: 87. It falls much faster.

This predicts row 1: everything braked with a foot in the air felled 34 of 39.

It also sorts WHOLELEG's weight table. We assume h = 0.71 m and the same floor for all three rows, and add 7 kg for the leg.

| Above the hip | Gravity, N·m/rad | Against 294 | Ours: frozen knee, cut after 10 ms |
|---|---:|---|---|
| 14.8 kg | 21.8 × 9.81 × 0.71 = 152 | Stands, with room | 1 of 8 stood, 7 rocked, 0 fell |
| 29.6 kg | 36.6 × 9.81 × 0.71 = 255 | Marginal | 7 of 7 fell |
| 36.7 kg | 43.7 × 9.81 × 0.71 = 304 | Falls | 6 of 6 fell |

**Sole stiffness.** For one rigid leg on four corner springs, k must exceed 303 ÷ (4 × 0.09²) = 9.4 kN/m per corner (43.5 kg robot). Ours: 2 of 24 finished at 10 kN/m, 16 at 14 and 23 at 20. So the edge is near 1 times gravity stiffness, and comfort starts near 2 times.

**Where it fails:** sideways the sum gives 98 N·m/rad from the floor at 20 kN/m, yet the robot walks. Active balance does that work. People do the same: S10 measured ankle stiffness at 91% of gravity stiffness.

### B. Can the brake catch a landing leg?

LANDCATCH's leg carries 8 kg, folds 65 mm, and the motor adds 4 kg of reflected inertia. The brake holds 4 N·m × 12 ÷ 0.14 m = 343 N. Weight takes 78 N of that, so 264 N slows 12 kg.

| Landing | Speed after the motor joins in (× 8/12) | Fold in 32 ms before the grip | Speed then | Fold while braking | Total |
|---|---:|---:|---:|---:|---:|
| 1.2 m/s | 0.80 m/s | 29 mm | 1.01 m/s | 23 mm | **52 mm, fits in 65** |
| 1.8 m/s | 1.20 m/s | 42 mm | 1.41 m/s | 45 mm | **87 mm, too much** |

Even with the fastest grip, 24 ms, the second row is 31 + 42 = 73 mm. Ours: 4 of 200 hit the stop at 1.2 m/s and 183 of 200 at 1.8 m/s. **The sum gives the headline.**

**The block:** with a broken gear, 8.4 kg at 1.8 m/s over 111 mm brings at most 13.6 + 9.1 = 22.7 J. The maker allows 34.5 J. So it fits, for 8 kg only. [The blind comparison](../blind/leg-landing-COMPARE.md) finds it too small for 40 kg.

### C. Does a healthy load trip the angle check?

Twist = torque ÷ gear stiffness. The model's gear is 1,614 N·m/rad, plus or minus half.

- Deep crouch, 35 N·m per knee: 35 ÷ 1,614 = 0.022 rad. The limit was 0.020. **A nominal healthy robot already trips.**
- Fast crouch, 54 N·m: 0.033 rad.
- WHOLELEG's swing, 57 to 61 N·m on a gear half as stiff: 0.071 to 0.076 rad against a limit of 0.065. It trips. On a nominal gear, 0.038, it does not. Ours: 5 of 48 swings stopped.

### D. Why did stiffer joints help the crouch?

The drive's spring and the gear act one after the other.

- At 400 N·m/rad: 1 ÷ (1/400 + 1/1,614) = 321 per joint.
- At 800: 535 per joint, **1.7 times stiffer**.
- Two ankles on our floor: 429 rises to 586 N·m/rad, against 303 for gravity.

**This gives the direction only.** Adding knees and hips the way sum A does gives 184 and 280. Both are below gravity, so the sum would predict a fall while standing, which we did not see. The simulation was needed here.

### E. Which gear gives enough torque to walk?

Torque at 60 A = 0.083 N·m/A × 60 A × ratio.

| Ratio | Peak | Ours: finished |
|---|---:|---:|
| 8:1 | 40 N·m | 2 of 12 |
| 10:1 | 50 N·m | 7 of 12 |
| 12:1 | 60 N·m | 12 of 12 |
| 15:1 | 75 N·m | 12 of 12 |

A real 30 kg humanoid needed about 1.7 N·m/kg at the knee, by [our reading of its graph](../legloads/walking.md) (not reread here). For 43.5 kg that is 74 N·m, which points to 15:1 with no simulation. The simulation adds that 60 is just enough in a slow walk, because gear friction helps.

## Rules for the guide

### 1. Stop a walking robot with its foot down first, then hold

- **Why:** on one foot the locked robot of sum A falls. On two it stands.
- **Fails when:** the balance program itself is broken, or the lifted leg has lost its supply.
- **Strength:** strong. S1 showed it on a real robot in 2007, S2 states it for safety design, and our runs agree.
- **Check:** sum A, ten minutes.

### 2. Keep floor-and-joint stiffness at twice m·g·h or more

- **Why:** below 1 times, a passive stance tips over by itself.
- **Fails when:** used as a pass mark for active balance, or for sideways walking.
- **Strength:** medium. The 1 times limit is mechanics and S10 uses it. The factor 2 is only ours.
- **Check:** press a sole on a scale with a ruler. Work out k, then 4·k·a², with *a* half the sole length.

### 3. A push is lost when speed × √(h/g) passes the edge of the sole

- **Why:** ankles can push no further out than the sole.
- **Fails when:** the robot steps, swings its body, or the ankle motor is weaker than the sole.
- **Strength:** strong. S3, equation 3.15.
- **Check:** by hand from mass, height and sole. Expect a real robot to reach less than this sum.

### 4. Subtract load ÷ gear stiffness before comparing two angle sensors

- **Why:** a healthy gear twists. Here 35 N·m gave 0.022 rad.
- **Fails when:** torque is misjudged. S11 warns that one average stiffness can be wrong by more than a factor of two on one gear.
- **Strength:** medium. The sum is textbook, S11 is one industry site, and the cure was tried only in our simulation.
- **Check:** clamp the output, apply a known torque, read both sensors.

### 5. Add delay × speed to braking distance before choosing a brake

- **Why:** a 24 to 32 ms brake lets a 1.8 m/s landing fold 31 to 42 mm before it does anything.
- **Fails when:** the motor pushes the wrong way, or the gear breaks. Then the leg folds further.
- **Strength:** medium. Plain mechanics, matched by our simulation at two speeds.
- **Check:** sum B, ten minutes.

### 6. Pad for fast hits. Do not count on detection

- **Why:** a bare hand hit peaks in about 3 ms. By hand: 150 N at 1 m/s on 75,000 N/m means 0.30 kg, and (π/2)·√(0.30/75,000) = 3.1 ms. Our robot computer needs 2 to 3 ms after the alarm alone.
- **Fails when:** the contact is slow or soft. There an early alarm helps.
- **Strength:** strong for fast rigid hits. S8 measured them.
- **Check:** compare the time to peak with your alarm time plus reaction time.

### 7. Watch a stopped robot for at least 3 s before you score "stood"

- **Why:** a lean of 0.2 mm needs 0.27 s × ln(60 ÷ 0.2) = 1.5 s to reach a heel 60 mm away. Our first leg study watched for 0.15 s and missed four falls.
- **Fails when:** the robot still steps. Then watch far longer: S4 uses 20 s.
- **Strength:** medium. Our sum and our own mistake.
- **Check:** ask whether any "stood" run was still moving at the end.

### 8. No failures in n trials still allows about 3/n

- **Why:** 0 of 12 still allows 22% to fall, so it cannot be told from 2 of 12.
- **Fails when:** n is under about 30. Then use the exact limit: 22% for 0 of 12.
- **Strength:** strong. S12.
- **Check:** at once, by hand.

## Outside sources

"Text" means we searched the paper's own text. "Tool" means a page reader answered questions, so we did not see the page.

| | Source | What it supports | Type, how read |
|---|---|---|---|
| S1 | [Takubo and others 2007, ICRA, pp. 2676-2681](https://pure.bit.edu.cn/en/publications/emergent-walking-stop-using-3-d-zmp-modification-criteria-map-for/), abstract | HRP-2 stops at any time with both feet down. On one foot, the next landing depends on when the order comes | Measured, no numbers in the abstract. Tool, paper not read |
| S2 | [arXiv 2608.02809](https://arxiv.org/pdf/2608.02809), section VIII-A | Freezing on one foot is "generally infeasible"; place the step first. Too hard a stop can itself cause a fall | Safety analysis by its authors. Text |
| S3 | [Stephens thesis 2011](https://www.cs.cmu.edu/~bstephe1/papers/thesis.pdf), section 3.3.1, eq. 3.15, p. 31 | The capture point must stay inside the sole, or ankle torque is not enough | Theory. Text |
| S4 | [TOLEBI, arXiv 2602.05596v2](https://arxiv.org/pdf/2602.05596v2), Table II | Ordinary controller with a limp joint: 0% success for hip roll, hip pitch, knee and ankle pitch; 22% over all six. Success means 20 s | Others' simulation, 100 kg robot. Text |
| S5 | [arXiv 2504.00614](https://arxiv.org/pdf/2504.00614), Table IV | A small real humanoid was trained for joint-zero errors of ±0.01 rad and delays of 0 to 10 ms | Training ranges, not proven limits. Text |
| S6 | [Koteich and others, arXiv 1601.06130](https://arxiv.org/pdf/1601.06130v1), abstract | Estimating rotor angle without a sensor works poorly at standstill | Theory and simulation. Text, in part |
| S7 | [Wensing and others, MIT Cheetah actuator](https://fab.cba.mit.edu/classes/865.18/motion/papers/mit-cheetah-actuator.pdf), eq. 28 and impact model | Reflected inertia grows with ratio squared and raises the effective mass at impact | Theory. Text, in part |
| S8 | [Haddadin and others 2007](https://elib.dlr.de/53004/1/HaddadinSafePhyscalHumanRobotbook_isrr2007.pdf), p. 3 of the file | No detection is fast enough for fast rigid impacts. Soft covering works | Measured impact tests. Text |
| S9 | [UR10e collision study](https://pmc.ncbi.nlm.nih.gov/articles/PMC7805958), abstract, sections 3.4 and 4 | A good joint model matters more than the choice of detector | Measured. Tool |
| S10 | [Loram and Lakie 2002](https://pmc.ncbi.nlm.nih.gov/articles/PMC2290720), abstract | People's ankle stiffness is 91 ± 23% of gravity stiffness, just too little | Measured. Tool |
| S11 | [Humanoid.guide on gear twist](https://humanoid.guide/backlash-torsional-stiffness-humanoid-joints/) | Twist = torque ÷ stiffness, with a worked harmonic-drive example. A second sensor makes it visible | Industry site, secondary. Tool |
| S12 | [Surgical note on zero events](https://pmc.ncbi.nlm.nih.gov/articles/PMC2550668) | Upper 95% limit is about 3/n for n above 30 | Statistics. Tool |

**The landing gear trade by hand (row 20).** Reflected inertia is 5.33 × 10⁻⁴ × 12² = 0.077 kg·m² at 12:1 and 0.120 at 15:1. At a 0.14 m lever that acts like 3.9 and 6.1 kg beside the 8 kg body. If the first peak grows with the square root of mass, 15:1 lands √(14.1/11.9) = 1.09 times harder. Ours: 853 ÷ 746 = 1.14 times.

## Findings for the project

| Claim | Value and conditions | Source | Type | Confidence | File affected |
|---|---|---|---|---|---|
| "Foot down, then stand" has outside support for healthy robots | HRP-2, 2007. No failed joint in the abstract | S1, S2 | Measured; analysis | High for the principle, low with a dead joint | `topics/ROBOTSTOP.md` could cite it |
| The false stop in the crouch was predictable | 0.022 rad of twist against a 0.020 limit | Sum C; ROBOTPACK | Estimate | High: both inputs are the model's own | `topics/ROBOTPACK.md` |
| The brake's failure at 1.8 m/s was predictable | 73 to 87 mm needed, 65 mm there | Sum B; `studies/landcatch/model.py`, `hand.py` | Estimate | High for the 8 kg model, none for a full robot | `topics/LANDCATCH.md` |
| The one-second wait rests on few legs | 0 of 12 against 2 of 12 falls; more distance to the sole edge on 12 of 12 | WHOLELEG | Our simulation | Low for falls, medium for direction | `topics/WHOLELEG.md`, `topics/STOPBOARD.md` |
| WHOLELEG and ROBOTPACK disagree on closing all brakes | One leg against two feet, and different drive models | Both pages | Our simulation | Open, as WHOLELEG says itself | Both pages |

## How we looked for the "new" ones

- **Wiring and falls (row 5):** one search for per-limb against per-joint supply isolation, and one for stopped joints in walking robots. Results covered controllers for failed joints, not supply wiring. This is weak evidence of a gap.
- **Waiting before the cut (row 6):** no search of its own. S2 says that too hard a stop can cause a fall, which is close. Delayed power removal after a controlled stop is an ordinary idea in machine safety (Stop Category 1, named in S2, section IV-C). So only the benefit for a loaded knee may be new.

## Experiment cards

| Question | Why it matters | Method | Expected by hand | Would change our minds | Load, priority |
|---|---|---|---|---|---|
| Does the per-joint cut still win on a firm floor and a longer watch? | It is our one costly new wiring rule | Repeat the wiring table at 4 times the floor stiffness, watched for 20 s | One-foot stiffness rises from 294 to 445 N·m/rad forward, above 317. The whole-leg cut should fell fewer | Falls within 5 points of each other | Heavy, high |
| Is the one-second wait real? | It changes the stop board's timing | 60 fresh legs, frozen knee, full body weight, 10 ms against 1 s | Sum A: marginal, so many falls either way | Difference under 10 points | Heavy, high |
| How stiff is a real sole? | Sum A and walking both rest on a guess | Load a sole sample on a scale, read the squash | 20 kN/m means 5.3 mm under 107 N, a quarter of the robot | Under 10 kN/m per corner | Hardware, no powered joint, high |
| How stiff is the bought gear? | Sums C and D | Clamp it unpowered, hang a known weight on a lever, read both ends | 0.011 rad at 17.3 N·m | Under 1,130 N·m/rad | Hardware, no powered joint, high |

## What this page does not show

- **That the sums could replace the studies.** We knew the answers before doing the sums. That makes agreement easier.
- **That "already known" means proven for our robot.** Most sources use other robots, and several are simulations.
- **A full literature search.** We read 12 sources, some only in part. We could not open the first capture-point paper (Pratt and others, 2006) or a shock-absorber sizing guide.
- **What the runs cost.** We did not add up computer or working time.
