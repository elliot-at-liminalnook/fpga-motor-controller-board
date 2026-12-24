# Second look 2: does the physics of the "identify" report hold for our joint?

**Mostly yes. The delay sums, the call to save orders with their send times, and the clash over torque per ampere all stand. Three things need correcting before anybody acts:**

1. **The proposed bench order leaves out the silence and brake tests.** They must stay before the arm is raised.
2. **Three of its five steps are already in the kit.** Delay can be read from the first current steps, the arm is already moved both ways, and play is already measured with two encoders.
3. **Several figures belong to an arm that a load at the hand does not match.** They use 0.18 kg·m². A weight 0.4 m out gives about 0.70.

The sweep and the clamped push are not upheld as things to do now.

Written 2026-12-23 by reviewer 2 of 3, without reading the other two. **We measured nothing and ran nothing.** Project numbers are estimates or simulation. All sums are by hand.

**Words.** *Kt:* torque per ampere. *Rotor inertia:* how hard the spinning rotor is to speed up, 0.128 kg·m² after our gear (estimate). *Flange:* the torque sensor between gear and arm. *Kit:* the bench program in `studies/benchday/`.

**The test steps and limits here are proposals, not approved procedures** ([status](../procedures/README.md)).

## Verdicts

| Finding | Change | Verdict | Main reason |
|---|---|---|---|
| 1 | Expect a late order to make the rotor read heavy, a late speed signal light | **Uphold with correction** | Sum right. With the load at the hand it is 61%, not 38%, at 3 ms. At our likely 0.5 to 1 ms it is 6 to 12% |
| 1, design 1 | Measure delay first, on a resting joint | **Uphold with correction** | Use the kit's current steps against the closed brake. No new step is needed |
| 2, card E | Bare motor early | **Uphold** | Hung-leg fits mix rotor and leg. Our rotor estimate is open by −17 to +43% |
| 1, 2, 8, design 1 | The five-step bench order | **Uphold with correction** | As written it drops the silence and brake tests |
| 2 | Distrust single numbers from whole-robot fits | **Uphold with correction** | True, but the report quotes the worst row of the table |
| 3 | Save orders, send times, settings, temperatures | **Uphold** | 1 ms of unknown start time is 12% of the rotor. 20 °C is 8% of the resistance |
| 4 | A Kt miss means "check with the weighed arm" | **Uphold with correction** | The kit already makes that check in the same step. Add a hard floor |
| 4, card C | "About half would not pass" | **Uphold with correction** | Right for an even ±10%. More likely 10 to 25% |
| 5, design 4 | Add a gentle sweep | **Not upheld for now** | No number we lack comes from it, and the 3 Hz figure is for the light arm |
| 5 | Keep the quick strokes | **Uphold** | Only they reach the speed at which our stops start |
| 6, design 4 | Fit on one day, score on another | **Uphold** | Cheap, and it catches heat and wear |
| 6 | Friction range ×0.5 to 1.5 stays; cold can add 70% | **Uphold** | No change to build or buy |
| 7 | "Changed" is 3 times the repeat spread, twice | **Uphold with correction** | Only true with at least five repeats |
| 7 | "Good enough" is 1 N·m RMS | **Uphold with correction** | Fair for holding. It says almost nothing about brake stops |
| 8 | Play needs both encoders or a clamp | **Uphold** | Source opened, numbers match |
| 8, design 1 | End with a push against a clamped output | **Not upheld as a required step** | We have both encoders. The push also cannot prove the coupling |
| Card E | Bare arm swings at 1.56 Hz | **Uphold with correction** | Not for a load at the hand: that swings at 0.79 Hz |

## Details

### Finding 1. Delay

**The sum is right.** Let the drive push with stiffness K and speed gain D, and let the order come T late. A simulator without the delay matches slow motion only if it adds D × T + K × T² ÷ 2 of inertia and K × T of speed friction.

- 15.5 × 0.003 = 0.0465, and 400 × 0.003² ÷ 2 = 0.0018. Together 0.048 kg·m², which is 0.048 ÷ 0.128 = **38%**.
- False speed friction: 400 × 0.003 = 1.2 N·m·s/rad.
- Speed 1.5 ms late inside the loop: 15.5 × 0.0015 = 0.023, or 18% light.

**Correction 1: the gain grows with the load.** The kit's rule is D = 1.4 × √(K × total inertia) (`data.py`, `heavy`).

| | Arm 0.18 | Load at the hand, 0.705 |
|---|---:|---:|
| Total inertia, kg·m² | 0.308 | 0.833 |
| D, N·m·s/rad | 15.5 | 1.4 × √(400 × 0.833) = 25.6 |
| 3 ms late order | +38% | (0.0767 + 0.0018) ÷ 0.128 = **+61%** |
| 1.5 ms late speed | −18% | 0.0383 ÷ 0.128 = **−30%** |

[SECOND](../reality/SECOND.md) change 4 already wants the second virtual joint to have its load at the hand. So the larger column is the one to plan for.

**Correction 2: our bench delay is probably smaller than 3 ms.** The kit sends one order a millisecond. `fits.py` line 17 puts the wire at about 0.3 ms. At 0.5 ms the rotor reads 6% heavy, at 1 ms 12%. This is an estimate, because nobody has timed our computer.

**Correction 3: the 18% does not apply to our own virtual joint.** It runs the maker's drive program (BENCHDAY), so the speed filter is already in it. It does apply to a simple simulator.

**Where to read the delay.** `steps.py`, `winding`, already sends 12 current steps against the closed brake. Nothing turns. With send times saved, the lag from order to current is in that recording. One answer a millisecond limits a single step to about ±0.5 ms.

### Design change 1. The bench order

**The report's list goes from "bare motor" to "weighed arm both ways" and names no brake or silence test.** BENCHDAY puts silence, brake torque and brake delay before any raised arm, because its first order raised the arm on a bad brake. The slow strokes store 17.28 × (1 − cos 1.2) = 11 J. That order must not change.

**Corrected order:**
1. Bare motor: drag and rotor inertia.
2. Kit steps 0 to 5 unchanged. Read the delay from step 1.
3. Slow strokes. They already move the weighed arm both ways, at two speeds.
4. Quick strokes, then the rest of the kit.

**Only the bare motor and the delay reading are new.**

### Finding 2. Whole-robot fits

- [PACE](https://arxiv.org/html/2509.06342v1), Table 5, read through a page tool: forward hips 76, 77, 51, 39. This matches the report.
- **The other rows are calmer:** sideways hips 76, 74, 89, 79 and knees 67, 67, 64, 51, all × 10⁻³. The report quotes the worst row.
- The mechanism is real. A leg that is modelled too light leaves its missing inertia in the rotor number.
- We did not check the 2.44 kg figure.
- **Why the bare motor matters to us:** motor inertia is estimated at 4.4 to 7.6 × 10⁻⁴ around 5.33. After the gear the whole rotor is 0.108 to 0.180 kg·m².

### Finding 3. Orders and send times

- `kit.py` line 11 has 16 columns: no order, no temperature. `hardware.py` never stores `t0`. `Recorder.send` writes no time. All three confirmed.
- **Size:** an unknown 1 ms start offset is 15.5 × 0.001 ÷ 0.128 = 12% of the rotor.
- **Temperature:** copper gains 0.39% per °C, so 20 °C is 8% in resistance. That is as large as the method's own error of about 7%.
- **Addition:** a send time is the computer's time, not the arrival. The drive has its own millisecond counter (`registers.md`, 0x070) and motor temperature (0x00a). Ask for both. The second needs the motor's sensor wired.

### Finding 4. Torque per ampere

**The clash is real.**
- With ±1.7% error, a reading passes from 0.0755 ÷ 0.983 = 0.0768 to 0.0865 ÷ 1.017 = 0.0851. Against 0.083 that is −7.5% to +2.5%, a window 9.9% wide.
- An even ±10% is 20% wide, so 9.9 ÷ 20 = **half pass**. At 50 °C the window shifts to −6.0 to +4.1%, and the share stays half.

**But an even ±10% is probably too wide.** The 10% is another maker's limit on no-load speed.
- One common magnet grade is sold at 12,800 to 13,200 gauss, or ±1.5% ([Arnold N42H](https://www.arnoldmagnetics.com/wp-content/uploads/2017/11/N42H-151021.pdf)). Our motor's grade is unknown.
- The number of turns does not vary. The air gap adds a few percent (our judgment).

| Assumed spread, motor at 25 °C | Refused |
|---|---:|
| Even ±10% | 50% |
| Even ±5% | 2.5 ÷ 10 = 25% |
| Bell-shaped, 3% typical | about 21% |
| Bell-shaped, 2% typical | about 11% |

**So the gate needs changing even with good motors.** Most of the refused ones are too *strong*: "cannot tell" near the mark, and "weak magnets" as the suspect once clearly above it. A strong motor needs less current.

**The check already exists.** `judge.py`, `instruments`, compares the drive's torque with the weighed arm, using the measured Kt. The slow strokes reach 1.2 rad, where the arm asks for sin 1.2 = 93% of its level load. No new test is needed, only a new rule.

**Proposed rule (ours, untested):** if Kt misses its mark, lift only when "drive", "flange" and "beta" all pass, and Kt is above a floor.

**A floor from the job, not from the label.** Load at the hand, stop at 60 rad/s²:
- Arm: 0.705 × 60 + 17.28 = 59.6 N·m. Rotor: 0.128 × 60 = 7.7 N·m.
- Friction helps: 0.61 + 0.119 × 59.6 = 7.7 N·m. Needed: 59.6 N·m.
- At the 60 A limit that takes 59.6 ÷ (15 × 60) = 0.066 N·m/A. With 10% spare: **0.073**.
- The kit's planted "weak magnets" are 0.70 to 0.88 of a warm motor, so at most about 0.073. Such a floor should still refuse them.

### Finding 5. The sweep

**The sums are right.** Acceleration 0.1 × 18.85² = 35.5 against 5.77 × 1.2 ÷ 0.36² = 53.5 rad/s², or 67%. Speed 1.89 against 6.25 rad/s. Energy (1.89 ÷ 6.25)² = 9%.

**We still would not add it now.**
- **It fills no gap.** In our simulation the strokes give the rotor within 5.1% at worst. The bare motor is a second, separate check.
- **It makes nothing safer.** It would come after the 11 J slow strokes.
- **3 Hz was chosen for the light arm.** With 0.705 kg·m² and half the assumed stiffness, resonance is √(807 ÷ 0.705) ÷ 2π = 5.4 Hz. At 3 Hz the arm then swings 1 ÷ (1 − (3 ÷ 5.4)²) = 1.45 times too far.
- **It pulls more current there:** 0.833 × 35.5 ÷ (15 × 0.0817) = 24 A, not 9 A.

Card D can settle it in simulation, with the load at the hand. Until then the kit stays as it is.

### Finding 6. Friction

- We recomputed the knees from the five files at 29 N·m: 3.93, 3.90, 3.83, 3.87 N·m. All four match.
- **Limit:** the agreement holds near that load. The load share alone runs from 0.103 to 0.142 between fits, because it trades against fixed friction.
- **Cold, worst case:** 2.66 N·m at full load × 1.5 × 1.7 = 6.8 N·m. The extra 4.1 N·m costs 3.4 A. That is easily affordable, and friction shortens a stop.

### Finding 7. Pass limits

- **"3 times the spread" needs five repeats.** The 95% factor is 2.776 × √(1 + 1/5) = 3.0 for five. For three it is 4.303 × √(1 + 1/3) = 5.0. For two it is 12.7 × √1.5 = 15.6.
- **1 N·m in terms we can feel:** 1 ÷ (15 × 0.0817) = 0.8 A, or 38% of our full-load friction.
- **For a brake stop it is small:** the brake gives 4 × 15 = 60 N·m, so 1 N·m is under 2%. A 10% weaker brake is 6 N·m. Passing this limit is no evidence for stop distances.

### Finding 8. Play

- We opened [1802.06246](https://arxiv.org/pdf/1802.06246): 19.05 mrad with the load-side encoder, then 19.3, 23.6, 31.0 and 42.6 mrad (Table 2). The report is right.
- **The kit has both encoders** and fits play to about ±9% in simulation. A clamp adds little for play.
- **The clamp cannot do the job we do need.** BENCHDAY wants the coupling proven to 84 N·m. After friction that takes (84 × 1.119 + 0.61) ÷ (15 × 0.0817) = 77 A. The drive stops at 60 A, which gives about 65 N·m. Prove the coupling with an outside load, as BENCHDAY says.

### Card E. The swinging arm

- 1.56 Hz follows from 17.28 N·m and 0.18 kg·m². But that pair means all the mass sits within 9.81 × 0.18 ÷ 17.28 = 0.10 m of the axis, so at least 17 kg.
- With the load at 0.4 m: √(17.28 ÷ 0.705) ÷ 2π = **0.79 Hz**.
- As written, "arm 5% off" would fire on a correct arm. Work out the expected value from the arm that is really built.

## What we did not check

- The 2.44 kg result, the maxon sheet, ActuatorTwin, the cold industrial arm, and the humanoid team's page.
- The real delay of any computer and adapter. Nobody here has one connected.
- `openstack/SPEC.md` 340 and 360. They are not physics questions.
- The "1.5 times between units" row: the README does describe three outputs of one module, so the correction looks right. We did not trace the 1.5 itself.
