# True arms: what our stop distances become when the arm is a real body

**With a real weight at the hand, a drive that freezes at top speed lets the hand go about 27 % further: about 125 mm instead of the locked 98.** With the weakest brake it is about 35 %. A planned stop grows from 65 mm to roughly 76 to 87, best estimate 80. Faults while the arm holds still get shorter, about 9 mm instead of 14.

**The error changes sign at about 2 rad/s.** Below that speed our model exaggerates the travel. Above it, our model is too kind. So no single correction factor fits all our tables.

**That arm can overload the 100 N·m force flange.** By hand, a frozen stop at top speed puts 116 to 165 N·m on it, depending on the brake. The flange is safe to 120 and has its last limit at 150.

**The shoulder brake in our parts list is too weak for our own arm held straight out with 1 kg.** It gives about 14 N·m. It needs at least 17 just to hold.

**Our load is close to a standing knee, not to an arm.** A leg that carries half the robot, bent 34 to 38°, has the same 17.28 N·m with about 0.25 kg·m².

Nothing here favours another drive. The arm, the speed and the brake set these distances.

Written 2026-12-23, corrected the same day after a [review](true-arm-REVIEW.md). All sums are by hand. No program was run. Every project number is **our simulation or an estimate**; nothing was built or measured. This page builds on the [guess register](../guesses/REPORT.md) and its [review](../guesses/SECOND-2.md), which found the problem.

## Words

- **Inertia** (kg·m²): how hard a body is to speed up or stop. The motor's rotor adds 0.128 at the joint, seen through the 15:1 gear.
- **Weight moment** (kg·m): mass times distance of its centre from the joint. Times 9.81 it gives the gravity torque of a level arm.
- **Frozen:** the drive's program hangs. A guard switches the motor off, and the brake grips 28 ms later.
- **Planned stop:** the healthy drive slows the arm while the brake closes.
- **Flange:** the bought sensor between gear and arm that measures the joint's torque.
- **Lever:** how far the hand (or hip) moves for each radian of the joint.

## Three real arms

| | Model today | **A. Bench** | **B. Shoulder** | **C1. Knee, foot in the air** | **C2. Knee, standing** |
|---|---:|---:|---:|---:|---:|
| What it is | two free numbers | lever with plates at the hand | our 24-joint robot's arm, straight, 1 kg in the hand | same robot's shin and foot, level | same robot, one leg carries 14.8 kg and folds straight down, bent 34° |
| Moving mass, kg | at least 17.2 | 4.65 | 4.8 | 3.9 | 17.9 above the knee |
| Balance point from the joint, m | at most 0.10 | 0.38 | 0.42 | 0.30 | does not apply |
| Gravity torque G, N·m | 17.28 | 17.28 | 19.8 | 11.4 | 17.28 |
| Inertia J, kg·m² | 0.18 | **0.70** | **0.98** | **0.38** | 0.24, or 0.30 with the hip and ankle rotors |
| Lever, m | 0.40 | 0.40 | 0.61 | 0.39 | 0.103 (hip sinks) |

### Where the numbers come from

**A. Bench.** Our proposal, so all sizes are choices.

- Lever: 0.50 kg, even, 0.40 m long. Moment 0.50 × 0.20 = 0.100 kg·m. Inertia 0.50 × 0.40² ÷ 3 = 0.027.
- Plates: 4.154 kg centred at 0.40 m, 70 mm radius. Moment 1.662. Inertia 4.154 × 0.16 + ½ × 4.154 × 0.07² = 0.665 + 0.010.
- Sum: 1.762 kg·m × 9.81 = **17.28 N·m**. Inertia **0.702**.

**B. Shoulder.** Masses from `studies/robotpack/pack.py` 25 and 53 to 56. The motors there are be8108 with gear, drive and brake, 0.83 kg each.

| Part | kg | Centre, m | Moment | m × d² + own |
|---|---:|---:|---:|---:|
| Upper arm rod | 0.60 | 0.135 | 0.081 | 0.015 |
| Elbow motor | 0.83 | 0.25 | 0.208 | 0.052 |
| Forearm rod | 0.40 | 0.38 | 0.152 | 0.059 |
| Two wrist motors | 1.66 | 0.47, 0.49 | 0.797 | 0.383 |
| Hand | 0.30 | 0.56 | 0.168 | 0.095 |
| Load | 1.00 | 0.61 | 0.610 | 0.372 |
| **Sum** | 4.79 | 0.421 | **2.016** (19.8 N·m) | **0.976** |

Without the 1 kg it is 13.8 N·m and 0.60 kg·m².

**C1. Knee, foot in the air.** Same file, lines 46 to 48: shin rod 0.90 kg at 0.175 m, ankle motor 1.67 at 0.31, second ankle motor 0.83 at 0.35, foot 0.50 at 0.39. Moment 0.158 + 0.518 + 0.291 + 0.195 = 1.161 kg·m. Inertia 0.037 + 0.161 + 0.102 + 0.078 = 0.378.

**C2. Knee, standing.** The body sinks straight down, thigh and shin are 0.35 m, and each leans by half the knee angle.

- Moment, by the height lost per radian: 5.97 kg·m × sin(half angle). For 1.762 the half angle is 17.2°, so the knee is bent 34°.
- That is the torque of the whole fold, with the ankle's share in it. For 17.28 N·m at the knee alone, sin(half angle) = 17.28 ÷ 53.55 = 0.323, so the knee is bent **38°**. The inertia is then about 0.27, or 0.33 with the rotors. The tables below keep the 34° case.
- Check: at the 74.6° crouch of [WHOLELEG](../../topics/WHOLELEG.md) this gives 35.5 N·m. That page says 32 at the knee and 6 at the ankle. The ankle turns half as far, so 32 + 3 = 35. It agrees.
- Inertia: body 14.8 × (0.70 × 0.295)² = 0.632; thigh and its motor 0.273; shin and its motor 0.039. Sum 0.944, divided by 4 because each half angle moves half as fast: **0.236**. Hip and ankle rotors add 2 × 0.128 ÷ 4 = 0.064.
- **This is the kind case.** If hip and ankle hold their angles instead, the whole body swings about the knee. Then J is at least 14.8 × 0.35² + 0.06 = **1.9 kg·m²**. A real leg lies in between, which is why the whole-leg simulation is the right source for knees.

### Does a published robot look like this?

Yes. The maker's model file of the Unitree H1 gives, for a straight bare arm about the shoulder: 3.6 kg, moment 0.77 kg·m, so **7.5 N·m and 0.30 kg·m²**. Its shin and foot, level, give **7.1 N·m and 0.23 kg·m²**. The same maker's G1, straight arm with its rubber hand, gives 3.5 kg, 0.67 kg·m, so **6.6 N·m and 0.20 kg·m²**.

The useful comparison is inertia divided by weight moment. It is a length: the distance at which one point weight would behave the same.

**No arm with its weight near the hand can reach our model's 0.10 m.** Inertia is never less than mass × (balance distance)². So this length is never shorter than the balance distance itself. A counterweight makes it longer, because it lowers the moment and adds inertia.

| Body | Length, m |
|---|---:|
| **Our model** | **0.10** |
| Standing knee C2 | 0.13 to 0.17 |
| G1 arm with rubber hand | 0.30 |
| H1 shin and foot | 0.31 |
| Our shin and foot C1 | 0.33 |
| Bench A, H1 bare arm | 0.40 |
| Shoulder B | 0.48 |

## The hand sums

**The rule.** Load side: gear torque T = G − J × a. Rotor side: friction takes 0.609 N·m plus 11.9 % of T (`data.py` 22). Together, with c = 0.128 + 0.881 × J:

- Falling freely: a = (0.881 G − 0.609) ÷ c
- Braking: d = (B + 0.609 − 0.881 G) ÷ c, where B is the brake's torque at the joint
- Travel = v × t + ½ a t² + (v + a t)² ÷ 2d, with t = 28 ms and v = 4.7 rad/s

B is 78 N·m for a middling brake (5.2 N·m × 15, our middle draw) and 60 for the weakest the maker calls very likely (4 × 15). These are the leg's brake. **The shoulder in our parts list has only about 14 N·m** (finding 3), so column B shows a shoulder that got the leg's brake. The arm counts as level throughout.

| | c | a, rad/s² | d at 78 / 60 N·m |
|---|---:|---:|---:|
| Model | 0.287 | 51.0 | 221 / 158 |
| A. Bench | 0.746 | 19.6 | 85 / 61 |
| B. Shoulder | 0.989 | 17.0 | 62 / 44 |
| C1. Foot in the air | 0.462 | 20.4 | 148 / 109 |
| C2. Standing | 0.392 | 37.3 | 162 / 116 |

**Worked example, bench A, 78 N·m.** Speed at the grip: 4.7 + 19.6 × 0.028 = 5.25 rad/s. Falling: 0.1316 + 0.0077 = 0.139 rad. Braking: 5.25² ÷ (2 × 85) = 0.162 rad. Total 0.301 rad × 400 mm = **121 mm**. The model's own numbers give 0.152 + 0.085 = 0.236 rad = 95 mm.

**How good is the sum?** For the model's load it gives 95 mm where the locked simulation says 98. With the 60 N·m brake it gives 108 where the simulation says 103. So trust it to about 6 % for the present load. For the new loads it is untested.

**How we carry it over to the simulation.** The sum leaves out the twist of the gear. By energy, the twist adds about 6 mm for the model and 7 for bench A (the review's sum). So the gap between sum and simulation is added, not multiplied: 121 + (98 − 95) + 1 = **125 mm**. The weakest brake gives about 140 mm, but that is not the middle machine.

### Headline stops for each arm

Middling brake / weakest brake. The joint turns at 4.7 rad/s in every column, so that only the arm differs.

| | Model | A. Bench | B. Shoulder, **if it had the leg's brake** | C1. Foot in the air | C2. Standing |
|---|---:|---:|---:|---:|---:|
| Frozen at top speed, degrees | 13.5 / 15.5 | 17.3 / 21.0 | 20.3 / 25.5 | 13.4 / 15.3 | 14.2 / 16.5 |
| Same, mm | 95 / 108 | **121 / 146** | **216 / 271** | 91 / 104 | 26 / 30 (hip) |
| Against the model, in angle | – | +27 / +35 % | +50 / +65 % | −1 % | +5 / +7 % |
| Computer silent, mm (18.5 ms more at full speed) | 129 / 143 | 155 / 181 | 269 / 324 | 125 / 138 | 35 / 39 |
| Planned stop, stiff gear, mm | 45 / 47 | 53 / 54 | 96 / – | 46 / – | 12 / – |
| Frozen while holding still, stiff gear, mm | 10 / 11 | 4 / 4 | 5 / 6 | 4 / 4 | 2 / 2 |
| Same, with the swing on the gear, mm (middling brake) | 14 | **9** | 14 | 7 | 3 |
| Coupling breaks: first acceleration, rad/s² | 96 | 25 | 20 | 30 | 58 |

- **At rest, the arm swings through after the brake grips.** The gear is a spring, and the arm still moves when the rotor stops. This is an overshoot, not a lower resting place.
  - Swing past the rotor = √(((G − T) ÷ K)² + (v ÷ ω)²), with K = 1614 N·m/rad, ω = √(K ÷ J), and T the gear torque during the fall.
  - Model: T 8.1 N·m, v 1.43 rad/s, ω 94.7 per second. Swing √(0.0057² + 0.0151²) = 0.016 rad. With 0.020 rad of falling: 0.036 rad, or 14.4 mm. The simulation says 14.3.
  - Bench A: T 3.5, v 0.55, ω 48. Swing √(0.0085² + 0.0114²) = 0.014 rad. With 0.008 of falling: 0.022 rad, or **about 9 mm**. Damping is left out.
- **C2 at 4.7 rad/s is an extreme.** Folding 1.4 rad in 1 s peaks at 1.875 × 1.4 = 2.6 rad/s.
- **C2's distances are lower values.** A folding knee is loaded more as it sinks. Over a 14° stop its load grows by 39 % (sin 24.3° against sin 17.2°).

### The planned stop is the least certain

- **The path asks for more than the motor has.** It slows the joint at 100 rad/s² (`host.py`, `SLOW`). Following it exactly takes 43 N·m, or 35 A, for the model. For bench A it takes 89 N·m. Our 60 A limit gives about 70. So the best A can do is **74 rad/s²**, and shoulder B **54**.
- **But the robot computer never orders those 89 N·m.** After a halt, `orders()` in `host.py` sends an acceleration of zero. The torque sent ahead then covers only gravity. The motor brakes because the arm runs ahead of its path, and that error has to build up first.
- **Following the code, by hand (the review's sum, which we repeated):** the brake grips 30 ms after the stop. By then A has turned 0.129 rad and still moves at 3.5 rad/s. The drive then wants 77 N·m and is at its limit. The stop ends after about 66 to 68 mm, against 54 for the model. Carried over to the simulated 65 mm: **about 79 to 82**.
- **Two cruder sums bracket it.** Perfect following with a stiff gear gives 53 mm against 45, scaled 76. A springy gear gives about 82 against 61, scaled 87.
- **The drive's damping must be retuned for the new arm.** `data.py` computes it from a fixed `J_LINK`. Changing only the load drops the damping ratio from 0.7 to 0.7 × √(0.308 ÷ 0.83) = 0.43, and the arm swings more.
- **The gear is loaded to about 110 to 130 N·m here.** With the rotor held still the peak is 17.3 + √(52² + 0.702 × 1614 × 2.87²) = 127 N·m. The model's arm gives 59. If only the brake holds, it slips at 89. That does not cap the torque: the rotor needs time to follow, and the sum in finding 7 then gives about 113.

### Where the sign changes

Bench A against the model, middling brake, stiff gear, frozen at different speeds. The swing on the gear adds about 5 to 6 mm to the model and 5 to 7 to A, so the crossing stays near 2:

| Speed when it freezes, rad/s | Model, mm | Bench A, mm | Change |
|---:|---:|---:|---:|
| 0 | 10 | 4 | −62 % |
| 0.5 | 17 | 11 | −33 % |
| **2.0** | **41** | **41** | **0** |
| 2.5 | 50 | 53 | +6 % |
| 4.7 | 95 | 121 | +27 % |
| 6.0 | 125 | 171 | +37 % |

A heavier arm gains less speed while nothing holds it, but takes longer to stop. At low speed the first effect wins.

## Published numbers that would move

"New" is for **bench A**, unless the row says otherwise. These are estimates to be replaced by a run, not corrections to paste in.

### The locked prediction ([VIRTUALJOINT](../../topics/VIRTUALJOINT.md) 266 to 277)

| Reading | Published, middle | New | Why |
|---|---:|---:|---|
| Holding current | 11.7 A | same | Same torque. Shoulder B: about 13.4 A |
| Furthest behind the plan | 7.4 mm | about the same **if the robot computer is told the new inertia** | If not: 0.52 × 36 rad/s² = 19 N·m missing, about 19 mm more at 400 N·m/rad |
| Planned stop | 65 mm | **76 to 87**, best 80 | Above. Only with the damping retuned |
| Brake coil off, brake grips | 0.20, 28 ms | same | Electronics and brake |
| Frozen | 98 mm | **about 125** | 121 by hand, plus the 3 to 4 mm gap to the simulation |
| Frozen, further than planned | 32 mm | **about 40 to 50** | Difference of the two rows |
| Computer silent, drive lets go | 18.5 ms | same | Timer |
| Computer silent, hand moves | 131 mm | **157 to 160** | 18.5 ms × 4.7 rad/s adds 35 mm to either arm |
| Highest voltage | 40.8 V | same while the clamp works | The clamp sets it. The arm's motion energy rises from 3.4 to 9.2 J |

New middle values for "frozen" and "silent" lie outside the locked ranges of 81 to 114 and 115 to 148. **A healthy bench with a weight at the hand would count as a failed prediction.**

### Other pages

| Page, line | Published | New, by hand |
|---|---|---|
| VIRTUALJOINT, top-speed table; its result file | Plain frozen program, beyond a healthy stop: 39 mm middle at about 6 rad/s | About 50 to 60 |
| VIRTUALJOINT, first points; RECOMMENDATION 116; STATUS 141 | 44 of 320 within 25 mm at top speed | Fewer. No count possible by hand |
| VIRTUALJOINT, same places | 249 of 320 within 25 mm at random moments | Direction unknown: slow moments improve, fast ones worsen |
| VIRTUALJOINT, "brake minus switch stuck", frozen | 258 / 324 mm | About the same or up to 10 % **less**. With 100 ms of falling, the slower fall wins |
| [USEIT](../../topics/USEIT.md) 3, 60 to 69 | 102 mm frozen, 63 planned | About 138 and 74 to 85 (weakest brake) |
| USEIT, table of moments | 13 mm at rest | About 8 to 9 |
| `joint/SPEC.md`, first result | 14.3 mm at rest, 102.9 at top speed | About 9 and 140 (weakest brake) |
| [REVEINJOINT](../../topics/REVEINJOINT.md) 53, 145 | A stop at rest drops the hand 13 mm | About 8 to 9. This makes a stop for safety cheaper |
| [RECOMMENDATION](../../RECOMMENDATION.md) 113, [PACKAGE](../../topics/PACKAGE.md) 35, [GUARDPACK](../../topics/GUARDPACK.md) 7 | 71 to 106 mm past the path | See finding 5: about 110 to 140 mm more with the brake used there. With the brake we now choose, about 60 by hand, but that is not shown to be inside the range |
| [NEEDS](../../topics/NEEDS.md) 55 | A held load drops 32 mm (28 ms) or 42 mm (32 ms) | About 10 and 13. This sum goes with 1 ÷ J: 0.22 ÷ 0.72 = 0.31 |
| NEEDS 5, 146 and 172 | With the load pushing, from rest: 9.8 ms allowed at 8:1, 8.7 ms at the 15:1 we now suggest | At 15:1 **about 14 ms**: 8.7 × √(0.83 ÷ 0.308). At 8:1 about 18. Looser from rest only |
| [PROTECTION](../../PROTECTION.md) 65 | The joint falls at 76 rad/s² | About 20 at 15:1, 23 at 8:1 |
| [RESETSTOP](../../topics/RESETSTOP.md) 134 | 75 to 87° more from 12 rad/s; 2.3 to 4.0° from rest | Roughly double; about a third |
| [WATCHER](../../topics/WATCHER.md) 130 to 142, [FAULTWIRE](../../topics/FAULTWIRE.md) heavy rows, [HOLDARM](../../topics/HOLDARM.md) table of ways, STATUS 25 | Heavy joint, same kind of load | Up when struck at speed, down when struck at rest. No figure by hand |
| VIRTUALJOINT, healthy work | "Fast up" in 0.3 s is healthy | With the motor's loss of torque at high current (an estimate) it needs about 67 A for A and 91 A for B. Both pass our 60 A limit, so it becomes an overload. In 0.4 s they need about 43 and 56 A |
| [PACKAGE](../../topics/PACKAGE.md) 28, [ROBOTPACK](../../topics/ROBOTPACK.md) 43 and 139 | Shoulder brake about 14 N·m | At least 17 to hold arm B level, more to stop it (finding 3) |
| `PARTS.md` 13 and 20 | 100 N·m flange; 84 N·m in a frozen stop | About 116 to 165 N·m with bench A (finding 7) |

### Numbers that do not move

- **Times of electronics, permission and brake.** The arm is not in them.
- **[CAPSTONE](../../topics/CAPSTONE.md).** Its three-joint arm is a real one: 2.1, 1.2 and 0.3 kg. With 1 kg in the hand the shoulder has 20.5 N·m and 1.2 kg·m².
- **[WHOLELEG](../../topics/WHOLELEG.md), [ROBOTPACK](../../topics/ROBOTPACK.md), [ROBOTSTOP](../../topics/ROBOTSTOP.md).** They use whole bodies with masses.
- **Which layers and which drive are better.** The arm is the same for every drive. A changed count near the 25 mm line is still possible.

## Findings

**1. A weight at the hand makes a frozen stop at top speed about 27 % longer.**
- Value: 121 mm against 95 (middling brake), at 4.7 rad/s, 28 ms, 0.4 m. Carried over to the simulation: about 125 mm against 98. With the weakest brake 146 against 108, or 35 %.
- Source: `joint/outside/data.py` 21, 22, 36; the sum above. The register gave 31 to 48 %, its review 26 to 36 %. We agree with the review.
- Type: estimate. Confidence: medium. The sum fits the one simulated load within 6 %.
- Affects: VIRTUALJOINT, USEIT, the locked prediction.

**2. Below about 2 rad/s the correction has the opposite sign.**
- Value: equal travel at 2.0 rad/s with a middling brake, about 1.7 with the weakest. At rest, about 9 mm against 14, swing on the gear included.
- Source: table "Where the sign changes". Type: estimate. Confidence: high for the direction, medium for the speed.
- Affects: every table struck at random moments.

**3. Our own robot's shoulder is a harder case than the bench, and its listed brake cannot hold it.**
- Value: 19.8 N·m, 0.98 kg·m², hand 0.61 m out, arm straight and level with 1 kg.
- **The brake in the parts list gives about 14 N·m.** Gear friction helps it, so it holds a load of (14 + 0.609) ÷ 0.881 = 16.6 N·m. That is less than 19.8. The arm slides at least to 33° below level, where cos = 16.6 ÷ 19.8. A moving arm goes past that point.
- To hold at all, the brake must give 0.881 × 19.8 − 0.6 = 16.8 N·m. Without counting on friction it is 19.8. To stop a moving arm it must give clearly more.
- With the leg's brake (60 to 78 N·m) a frozen drive at 4.7 rad/s moves the hand 216 to 271 mm. Then B may turn at about **2.6 rad/s** to keep the model's 95 mm, and A at about 3.9.
- The 14 N·m was chosen in one posture, for a load of 12.5 N·m. PACKAGE 23 itself says the shoulder needs up to 21 N·m, and picks a larger motor for it. The brake was not raised with it.
- Source: `studies/robotpack/pack.py` 25, 53 to 56; [PACKAGE](../../topics/PACKAGE.md) 23 and 28; [ROBOTPACK](../../topics/ROBOTPACK.md) 43 and 139; friction from `data.py` 22. Type: code and page reading, then estimate. Confidence: high for the holding sum with the drawn masses, low for the masses, which that file calls estimates.
- Affects: the shoulder brake and speed limits in PACKAGE, ROBOTPACK.

**4. The present load resembles a standing knee.**
- Value: 0.236 kg·m² of leg and body at 17.28 N·m, knee bent 34°, 14.8 kg above the hip. If the 17.28 is counted at the knee alone, 38° and about 0.27. With hip and ankle held stiff it is at least 1.9.
- Source: `pack.py` 45 to 48; WHOLELEG 28 and 36. Type: estimate. Confidence: high for the geometry, low that a failing leg folds so neatly.
- This is a likeness at one instant. The knee's load grows as it folds, so it is no reason to keep the old tables for knees.
- So "0.4 m to the hand" is wrong for that reading. The hip sinks only 0.10 m per radian.
- Affects: VIRTUALJOINT 34, NEEDS.

**5. The advice "71 to 106 mm past its path" mixes an unreal arm with a brake we no longer choose.**
- Value: that study uses 17.6 kg centred at 0.10 m (0.20 kg·m²) and a 37.8 N·m brake. By hand, struck at 6.2 rad/s with 32 ms: 69 mm for its own load, about 180 to 205 for bench A. With our 60 N·m brake, bench A gives about 60.
- Source: `studies/guardpack/sim.py` 19, 26 and 28; `again.py` 91 to 95. Type: code reading, estimate. Confidence: high for the inputs, low for the millimetres: the sum gives 69 where the worst of six simulated machines gave 106.
- The two errors pull in opposite directions. Whether they cancel is not shown: the same gap between sum and simulation could apply to the 60 mm. The published range should be rerun, not trusted.
- Affects: RECOMMENDATION 113, PACKAGE 35, GUARDPACK 7.

**6. A planned stop at 100 rad/s² cannot be followed by a real arm, and the robot computer does not send the torque for it.**
- Value: following the path takes 89 N·m for A, against about 70 at 60 A. The most A can do is 74 rad/s², B 54.
- After a halt the order carries an acceleration of zero, so the torque sent ahead covers gravity only. For A the drive reaches its limit about 30 ms after the stop, through position and speed error.
- **A possible cure in software:** send the slowing torque ahead after a halt. Untried. For A the gain is probably small, because the motor soon reaches its limit anyway.
- Source: `joint/host.py`, `SLOW` and `orders()`; `studies/package/spec.py` 21; `data.py` 34 and `heavy()`. Type: code reading, estimate. Confidence: high for the code, medium for the torques; the torque lost at high current is itself a guess.
- Affects: PACKAGE 142, `servo.default_accel_limit` 223.

**7. Bench A can overload the 100 N·m force flange in a frozen stop at top speed.**

When the brake grips, the arm swings on the springy gear, and the torque overshoots to about twice its steady change. The flange is rated 100 N·m, safe to 120, at most 150.

| Bench A, frozen at 4.7 rad/s: brake at the joint | Steady torque, N·m | Peak, N·m |
|---:|---:|---:|
| 60 (weakest the maker calls very likely) | 60 | **about 116** |
| 78 (middling) | 77 | **about 150** |
| 105 (strongest the maker allows) | 102 | **about 165** |

- The sum: peak = free-fall torque + 2 × (steady − free-fall). For 78 N·m: 3.5 + 2 × (77 − 3.5) = 150.
- For 105 N·m the rotor stops after about 7 ms, before the peak. It holds until the gear torque passes (105 + 0.6) ÷ 0.881 = 120, then slips. From there: 102 + √(18² + 59²) = 164.
- **Check on the one simulated case:** the model with 60 N·m gives 8.1 + 2 × (45.7 − 8.1) = 83. `PARTS.md` 20 reports 84.
- **Speed that stays inside the flange, by hand:** about 2 rad/s for 100 N·m, about 2.5 to 3 for 120. The locked prediction is made at 4.7.
- A planned stop reaches about 110 to 130 N·m. That is less certain.
- The gear kit's 5:1 stage broke at 240 N·m in the maker's standing test (`PARTS.md` 11). So the flange is the weak part.
- The same product page lists sizes up to 200 N·m (`studies/torquecell/sources.csv` 30). A larger one is less precise, because its error is a share of full scale.
- Source: `joint/outside/sensors.py` header; `PARTS.md` 11, 13 and 20; [guess register, mechanics](../guesses/mechanics.md) finding 13, which reached 180 N·m by another way. Type: estimate; the flange limits are a vendor's. Confidence: medium that 100 is passed, low on the exact peaks. Gear stiffness is itself an estimate, and play and damping are left out.
- Affects: `PARTS.md` 13 and 20, [BENCHDAY](../../topics/BENCHDAY.md), the choice of arm A.

**8. The scoring rule for "stopped" copes with a real arm, except perhaps after a broken coupling.**
- Bench A swings on its gear in 2π√(0.702 ÷ 1614) = 131 ms. That is longer than the 100 ms window `RING`.
- But `_still()` asks first whether the arm hangs on a quiet motor shaft, no further away than play and gear twist allow. If so, it answers "still" at once, even while the arm rings.
- A swinging arm A passes that test. The gear's damping leaves an error of about 0.95 × 2 ÷ 1614 = 0.001 rad, against 0.005 allowed.
- The 100 ms rule is reached only when the first test fails, for example with a broken coupling. A falling arm should fail there anyway.
- Longer runs are still sensible, because the shaft must be quiet for 50 ms.
- Source: `joint/cases/scoring.py`, `RING` and `_still()`; damping in `openstack/twin/__init__.py` 82. Type: code reading and sum. Confidence: high.
- Affects: any rerun.

**9. Two published robot arms agree with our real arms, not with the model.**
- Value: Unitree H1, straight bare arm: 0.765 kg·m and 0.305 kg·m². Ratio 0.40 m, against 0.10 in our model. Unitree G1 with rubber hand: 0.67 kg·m and 0.20 kg·m². Ratio 0.30 m.
- Second source: [g1_29dof.urdf](https://raw.githubusercontent.com/unitreerobotics/unitree_ros/master/robots/g1_description/g1_29dof.urdf), links `left_shoulder_pitch` to `left_rubber_hand`. We repeated the review's sum, with the shoulder axis taken as level although the file tilts it by 16°.
- Source: [h1.urdf](https://raw.githubusercontent.com/unitreerobotics/unitree_ros/master/robots/h1_description/urdf/h1.urdf), links `left_shoulder_pitch` to `left_elbow`, `left_knee`, `left_ankle`. Sums are ours. We took the shoulder axis as level, although the file tilts it by 25°.
- Type: maker's model files. Confidence: medium. Both come from one maker, both files were read through a page summary, and we do not know how the maker got the masses.
- Affects: the choice of arms on this page.

## What it would change in our design

1. **Replace "17.3 N·m with the hand 0.4 m out" by arm A,** with mass, balance point and inertia. Retune the drive's damping for it. Make the second prediction for it before ordering.
2. **Do not pair arm A with the 100 N·m flange at top speed.** Choose a larger flange, or stay at about 2 rad/s, or add a soft stop on the bench.
3. **Choose a stronger shoulder brake.** 14 N·m does not hold 1 kg straight out. 17 is the bare minimum, and 20 holds it without help from friction. How much more a moving arm needs is card 6.
4. **Quote stops as degrees and speed first,** then millimetres for a named arm.
5. **Set the planned slowing to what the arm allows:** about 70 rad/s² for A and 50 for B, not 100. Try sending the slowing torque ahead.
6. **Limit speed by arm.** About 2.6 rad/s keeps shoulder B inside the distance we publish today, but only with the leg's brake.
7. **Use WHOLELEG for knees,** not the virtual joint.
8. **Do not build a 17 kg lump to save the old prediction.** A steel bar across the axis could do it: 18.5 kg, 77 mm thick, 0.5 m long, centred at 95 mm. It would test an arm nobody will use.

## What would change our mind

- A simulated frozen stop for arm A under 108 mm (less than 10 % more). Then the hand sum misses something, most likely damping in the gear.
- A weighed bench arm with less than about 0.35 kg·m². Then the locked prediction could stand with a small note.
- A real robot arm whose inertia divided by weight moment is under 0.2 m. We looked at two published robots, both from one maker.
- A simulated gear peak under 100 N·m for arm A with a 78 N·m brake. Then the flange can stay.
- A 14 N·m brake that holds arm B level in simulation. Then the friction or the masses are not what we read.
- A brake that grips in under 15 ms. Then falling hardly matters and only the braking part differs.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

| | 1. Real arms in the simulation | 2. The speed where the sign changes | 3. Planned stop at the limit | 4. Weigh and swing the bench arm |
|---|---|---|---|---|
| Question | Do our stop tables hold for A, B and C1? | Is it near 2 rad/s? | Which slowing gives the shortest stop without passing 60 A or 100 N·m on the gear? | What are its real torque and inertia? |
| Why | Almost every distance depends on it | It decides which published rows are too kind | The plan asks for more than the drive has | The prediction is worthless without it |
| Method | Set G, J and lever in `heavy()`, tell the robot computer, recompute the damping for the new J, lengthen the runs by 0.3 s. Frozen, planned, silent, broken coupling, all healthy jobs, 8 development machines | Freeze at eight speeds from 0 to 6 rad/s, model and A, nominal machine | Arm A and B, 40 to 100 rad/s² in steps of 10, each with and without the slowing torque sent ahead (`a` in `orders()`), log gear torque | No motor and no power. Weigh, find the balance point, let it swing gently by hand on a free pivot, time 20 swings |
| Expected by hand | Frozen, middling brake: A about 125 mm, B about 220 with the leg's brake, C1 about 95. "Fast up" hits 60 A for A and B | Equal at 1.7 to 2.0 rad/s | Best near 70 for A, 50 for B | 4.65 kg, 0.38 m, 0.70 kg·m²; one full small swing takes 2π√(0.702 ÷ 17.28) = 1.27 s |
| Would change our minds | A within 10 % of the model | No crossing, or above 4 | 100 is still best | Swing under 0.9 s, which means under 0.35 kg·m² |
| Load, priority | heavy, 1 | light, 1 | light, 2 | hardware, 1 once parts exist |

A fifth, heavy, priority 2: rerun the GUARDPACK brake table with arm A and brakes of 37.8, 60 and 78 N·m. By hand at 32 ms: about 180 to 205 mm, about 60, and less. It would change our minds if 60 N·m gave over 106 mm, because then the published range is too kind.

**Two more cards, both light and priority 1:**

| | 6. Shoulder brake, arm straight out | 7. Does the flange survive arm A? |
|---|---|---|
| Question | Does a 14 N·m brake hold 1 kg with the arm level and straight? | What is the peak gear torque in a frozen stop with 0.70 kg·m²? |
| Why | The parts list may be too weak there | The bench arm could break the sensor it is meant to use |
| Method | Arm B, drive frozen while holding still and at 2 rad/s, brakes of 14, 20, 25 and 60 N·m | Arm A, brakes of 60, 78 and 105 N·m, at 2, 3 and 4.7 rad/s, log `j0.gear` |
| Expected by hand | 14 slips to at least 33° below level; 20 holds at rest | At 4.7 rad/s: 116, 150 and 165 N·m. At 2 rad/s: about 100 or less |
| Would change our minds | 14 holds | Under 100 N·m with the 78 N·m brake at 4.7 rad/s |

## What remains unknown

- **The angle.** The sums keep the arm level. For arms, long stops end well below level, where gravity pulls less. So the largest arm distances here are upper values. The standing knee C2 is the opposite: its distances are lower values.
- **Two moving joints.** Arm B counts as one stiff body. A real elbow would move too.
- **The masses.** The robot is a drawing, and the bench arm is a proposal.
- **Counts.** How many of 320 or 992 runs change sides at 25 mm needs a run.

## Sources opened

| Source | What was read |
|---|---|
| [Guess register](../guesses/REPORT.md), its [mechanics](../guesses/mechanics.md) page, parts of [REVIEW](../guesses/REVIEW.md), [SECOND-2](../guesses/SECOND-2.md), [SECOND-3](../guesses/SECOND-3.md) | The problem, earlier sums, objections |
| [Load desk review](../code-joint/load.md), part | An independent sum: 108, 127 and 146 mm for 0.18, 0.47 and 0.70 kg·m² with the 60 N·m brake. Ours agree |
| `joint/outside/data.py`, `load.py`, `host.py` (part), `predict.py`, `cases/work.py`, `cases/scoring.py` (part), `outside/brake.py` (part), `outside/sensors.py` (header), `SPEC.md` (part), `cases/results/fastest-confirmation.md` | Inputs, plans, scoring, results |
| `studies/robotpack/pack.py` (part), `openstack/robot/make.py`, `studies/guardpack/sim.py` and `again.py` (parts), `studies/faults/joints.py`, `studies/package/spec.py` (lines found by search) | Masses, lengths, brakes, plans of older studies |
| VIRTUALJOINT in full; parts of USEIT, GUARDPACK, NEEDS, HOLDARM, WHOLELEG, ROBOTPACK, ROBOTSTOP, CAPSTONE, RECOMMENDATION, STATUS; lines found by search in RESETSTOP, WATCHER, FAULTWIRE, PROTECTION, PACKAGE, REVEINJOINT, BENCHDAY | Published distances |
| [Unitree H1 model file](https://raw.githubusercontent.com/unitreerobotics/unitree_ros/master/robots/h1_description/urdf/h1.urdf) | Masses, centres, inertias of arm and shin, through a page summary |
| [Unitree G1 model file](https://raw.githubusercontent.com/unitreerobotics/unitree_ros/master/robots/g1_description/g1_29dof.urdf) | Masses, centres, inertias of the left arm, through a page summary |
| [Review of this page](true-arm-REVIEW.md) | Objections and second sums |
| For the corrections: `host.py`, `data.py` and `scoring.py` in full; `PARTS.md` 1 to 45; `openstack/twin/__init__.py` (gear damping); `stopspec/limits.json` (`brake_to_reset_ms`); `torquecell/sources.csv` (flange); PACKAGE 23 and 28, ROBOTPACK 43 and 139, NEEDS 5, 55, 146 and 172 | Each disputed point |

**Not opened:** model files from other makers, and the stored traces of single runs.

## Changed after review

**Accepted, after checking at the source:**

| Point | Before | Now |
|---|---|---|
| Frozen stop, bench A | 125 to 133 mm | About 125. The upper end mixed in the weakest brake |
| Computer silent, bench A | 157 to 166 mm | 157 to 160 |
| Fault at rest | About 8 mm, "the twist unwinds" | About 9 mm. It is an overshoot on the gear, and the sum now gives 14.4 for the model against 14.3 simulated |
| Shoulder brake | 60 to 78 N·m, without a warning | The parts list says about 14, which cannot hold arm B level |
| Standing knee | 34°, distances called upper values | 34° for the whole fold, 38° for the knee alone. Distances are lower values |
| Published 71 to 106 mm | "The two errors cancel" | Not shown |
| Planned stop | The computer orders 89 N·m | It orders gravity only and brakes through the error. The range of 76 to 87 stays, now with a third sum inside it |
| "Fast up" | 63 and 81 A | About 67 and 91 A |
| Flange | 90 to 130 N·m in a planned stop | Frozen stop is worse: 116 to 165 N·m |
| Scoring rule | "Too short", lengthen `RING` | Withdrawn. An earlier test in the same function answers first |
| Time allowed in NEEDS | About 18 ms | 14 ms at 15:1; 18 belongs to 8:1 |
| Published arms | One robot | Two, plus the reason why 0.10 m is impossible for such an arm |

**Where we differ from the review:**

- **At rest, bench A:** the review says 9 to 10 mm. Our sum gives 8.8 without damping, so we write about 9.
- **Strongest brake:** the review says "over 150, sum not valid". We followed the rotor through its stop and got about 165.
- **NEEDS 9.8 ms:** the first version was not wrong for 8:1, the gear that row states. Both gears are now given.

**Our own correction:** the first version said a slipping brake caps the gear torque near 89 N·m. It does not, because the rotor needs time to follow.

**Not checked by either of us:** the rows for WATCHER, FAULTWIRE, HOLDARM and STATUS give directions only, and no one has repeated them.
