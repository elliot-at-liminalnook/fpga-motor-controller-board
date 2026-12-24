# Second opinion 1 on "identify": are the sources right?

**The numbers are where the report says they are. Three uses of them go too far: the rotor spread in finding 2, the clamped push in finding 8, and the 1 N·m limit in finding 7.** The bench order, saving the orders, settling the Kt clash and adding a sweep all stand, some with corrections. Nothing here changes what to buy.

Written 2026-12-23 by reviewer 1 of 3. The other second opinions were not read. We measured and ran nothing; sums are by hand. **"Text"** means that I read the paper's own words. **"Page tool"** means that a summarising tool read the page for me, which is weaker.

**Words.** *Kt:* torque per ampere. *Rotor inertia:* how hard the spinning rotor is to speed up. *Play:* free movement before the gear teeth touch. *Kit:* the bench-day program in `independent/commercial/studies/benchday/`.

**The test steps and limits here are proposals, not approved procedures** ([status](../procedures/README.md)).

## Verdicts

| Finding | Change to the project | Verdict | Main evidence |
|---:|---|---|---|
| 1 | Measure delay first, on a resting joint | **Uphold** | [ActuatorTwin](https://arxiv.org/pdf/2612.10060) III-B says exactly this (text). The delay sum is right |
| 2 | Bare motor and weighed arm before any whole-robot fit | **Uphold with correction** | Numbers are right. PACE's own text reads them differently, and its other two robots agree far better |
| 3 | Kit saves orders, send times, settings, temperatures | **Uphold with correction** | Code confirms it. With the existing recorder, the planned send times can still be rebuilt |
| 4a | Settle the Kt clash before the next prediction is locked | **Uphold** | Gate, error range and "about half" all check. The ±10% is not from our motor's maker |
| 4b | A miss means "check with the weighed arm" | **Uphold with correction** | The kit already makes that comparison. It proves the number, not healthy magnets |
| 5 | Add a gentle sweep, keep the quick strokes | **Uphold** | All sums redone |
| 6, 7 | Fit on one day, score on another | **Uphold** | In our own replay, 7 of 36 joints failed when numbers moved to a later day |
| 7 | "Changed" is outside 3 times the joint's own spread, twice | **Uphold as a trial rule** | It is our sum. No source sets it |
| 7 | "Good enough" is 1 N·m RMS | **Not upheld as a limit** | No source gives it. The report expects to miss it |
| 8 | Add a push against a clamped output, because play needs it | **Not upheld for play. Optional for stiffness** | The kit already reads play from both encoders, which is the paper's reference method |
| – | Correct the "three MD-300 units" and the 1.5 in the next prediction | **Uphold** | The maker's README: one module, three outputs |
| – | Correct `openstack/SPEC.md` 340 | **Uphold** | `compare.py` runs the scenario script |

## Details

### 1. Delay: upheld

- **Source.** ActuatorTwin says that latency is "coupled with armature during motion". It estimates latency once, from a resting joint's answer to a step (text, III-B).
- **PACE.** Eq. 1 multiplies the whole answer to the order by the delay, and section 2.2 calls it a command delay. Both ANYmal and Tytan fitted 7.5 ms (page tool). The third robot fitted 0.0 ms (Table 5), which the report leaves out.
- **Sum.** Dividing by a delay of T adds D × T + K × T² ÷ 2 to the inertia and K × T to the damping. With K = 400 N·m/rad, D = 15.5 N·m·s/rad and T = 3 ms: 0.0465 + 0.0018 = 0.048 kg·m², and 1.2 N·m·s/rad. Against 0.128 that is 38%.
- **Gains.** `data.py` line 31 gives 1.4 × √(400 × 0.308) = 15.5. Correct.
- **Our kit also sends a speed order.** The result stays the same, because the simulator knows that part of the order.

### 2. Whole-robot fits: right numbers, one-sided reading

- **Values confirmed** (page tool): PACE Table 5, ANYmal forward hips 76, 77, 51 and 39 × 10⁻³. The table prints the unit as kg·m³, surely a slip for kg·m².
- **The authors say the opposite in general:** "same-type joints fit to similar armature" (section 4).
- **The other two robots support the authors.** The same joint on Tytan fitted 106, 120, 110 and 110. On the small robot it fitted 0.025, 0.025, 0.023 and 0.028.
- **ANYmal is the weakest case.** Its hung-up test reached only 2 Hz, against 8 and 10 Hz for the others. Its joints contain springs, which PACE does not model.
- **The split is front against rear:** 76 and 77, then 51 and 39. That looks more like a leg-model error than motor scatter. This is my reading, not the paper's.
- **The fitted number is not the rotor alone.** The paper says that it also takes up drive compensation and errors in the leg model.
- **The mass case holds.** A 4.7 kg load raised the fitted mass from 6.921 to 9.363 kg, or 2.44 kg ([2505.14266](https://arxiv.org/html/2505.14266), appendix A.5 and Table 9, page tool). The load sat low at the rear of the body.
- **Correct wording:** a whole-robot fit can move error from one number to another, most of all when the test motion is slow. The change stands.
- **A warning for our sweep:** it stops at 3 Hz, close to ANYmal's 2 Hz.

### 3. Saving the orders: upheld, one correction

- `kit.py` line 11 lists 16 columns and no order. `save` adds the zero, the arm, the reasons and the link's name. No settings and no temperatures (code).
- `hardware.py`, `play`, never returns its start time `t0`. Correct.
- **Stronger than the report says:** when a limit trips, `player.py` replaces the planned orders with damping and stop orders. After an early stop the list in `steps.py` is no longer what was sent.
- **Weaker than the report says:** `Recorder.send` does write no time. But `play` reads the clock through the same link just before its first order, so `t0` is written as a `T` line. Each later order is planned at `t0` + k × 1 ms. What is lost is proof that an order left on time.
- Reading the clock before each send is still right, and cheap.

### 4. Kt: the clash is real, the remedy needs one more line

- **Gate:** 0.0755 to 0.0865 N·m/A (`marks.json`). The whole error range must fit (`kit.py`, `mark`). The arm stays down without a pass (`judge.py` line 124).
- **Sum:** 0.0755 ÷ 0.983 = 0.0768, or 7.5% below 0.083. 0.0865 ÷ 1.017 = 0.0851, or 2.5% above. An even spread over ±10% passes 10.0 of 20 points, so half.
- **The ±10%:** maxon's sheet prints "±10%" for no-load speed, line 2 (text). That is maxon's limit for maxon's motors.
- **Our motor:** [ODrive's page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html) gives 100 RPM/V and 0.083 N·m/A **with no tolerance** (page tool). Two short searches found no measured spread between equal motors of this kind.
- So "about half" depends on an assumed spread. The clash between our own pages does not: `library/reality/SECOND.md` change 4 and `firstjoint/predict.py` both draw ±10%.
- **The remedy partly exists.** `judge.py`, `instruments`, already compares motor torque, using the *measured* Kt, with the weighed arm. That mark is called `drive`.
- **What it cannot do.** A motor with damaged, weaker magnets also agrees with the weighed arm once its true Kt is used. The check proves the number, not the cause.
- **Correct wording:** if Kt is outside the gate but `drive` and `flange` pass, use the measured Kt, recompute the current needed for the stop, and compare with a later reading of the same motor. A falling Kt is the sign of damage.

### 5. Sweep: upheld

- Sweep: 0.1 × (2π × 3)² = 35.5 rad/s², peak speed 1.88 rad/s.
- Quick strokes, 1.2 rad in 0.36 s: 5.77 × 1.2 ÷ 0.1296 = 53.4 rad/s², peak speed 1.875 × 1.2 ÷ 0.36 = 6.25 rad/s.
- Ratios: 66 to 67% of the acceleration and (1.88 ÷ 6.25)² = 9% of the energy.
- Lift in the slow strokes: 17.28 × (1 − cos 1.2) = 11.0 J.
- PACE also uses sweeps, of 20 to 60 s, so the method has a source.

### 6. Friction between legs: upheld

- I recomputed all 20 knee fits at 29 N·m from the five frozen files: 3.93, 3.90, 3.83 and 3.87 N·m. Single fits run from 3.31 to 4.65, or ×0.85 to 1.20.
- The 70% cold figure is on the [cited page](https://www.mdpi.com/2218-6581/10/1/49/html) (page tool): an EFORT ER3A-C60 arm, from about 15 °C to 50 or 60 °C. The gear type is not named, so it does not speak for a planetary gear.
- I did not recompute the hips.

### 7. Replay limits

- **Citation to fix:** the word "provisional" is not in pull request 151, as far as the page tool shows. It is in the team's [guide](https://raw.githubusercontent.com/ETHRoboticsClub/humanoid-sim/master/docs/replay-and-sysid.md). Both say that the three standing cases are not scored.
- **1 N·m:** our model missed by 2.4, 3.4 and 4.1 N·m RMS on ANYmal (`studies/reality/report.txt`, lines 23 to 25). Those joints carried 7.7 to 28.6 N·m on average, so the comparison with ours is loose.
- A limit that nobody expects to meet should not be a gate. **Record the RMS error, and set the limit after the first real joint.**
- **Two days:** the same file, line C6, moved one walk's numbers to later days. Only 29 of 36 joints stayed within 25% of a fresh fit. That supports scoring on another day.

### 8. Play: the source does not ask for a clamp

- **Values confirmed** (text, section 4.5 and Table 2): 19.3, 23.6, 31.0 and 42.6 mrad, against 19.05.
- **How the 19.05 was found:** with encoders on both sides (section 4.2.3). Nothing was clamped. The rig was two motors joined by a toothed coupling, not a gearbox.
- **Our kit already does this.** `fits.py`, `gear`, takes motor angle minus joint angle, with the flange telling which side of the teeth carries. In our simulation play reads within 3.8% at worst (`BENCHDAY.md` 202).
- **Where a clamp does have a source:** [2611.24142](https://arxiv.org/pdf/2611.24142), section on backlash and stiffness, fixed the output with a steel plate for ±2 and ±20 N·m (text). The report's finding 8 does not cite it.
- **So:** keep the clamped push as an optional check of *stiffness*. The strokes read stiffness within 2.9% in simulation, though typically stated only to ±15%. It should not delay the first bench day.

### Contradictions listed by the report

- **MD-300:** the README calls it a "three-output leg module" with side, outer and inner outputs. `EVIDENCE-MECHANICS.md` 126 and `firstjoint/predict.py` 17 both call them three units. Upheld. Leave the locked prediction alone and fix the next one.
- **`openstack/SPEC.md` 340:** `path/compare.py`, `predict`, runs the scenario; `score` then compares the traces. It never plays recorded orders. Upheld.
- **`SPEC.md` 360:** the kit's friction and inertia fit joins the slow and quick strokes (`judge.py`, `moving`). Upheld.

### Experiment card E

- 0.05 ÷ (5.33 × 10⁻⁴ × 2π) = 14.9 turns/s², as step C6 expects. The band 10.5 to 18 gives 7.6 to 4.4 × 10⁻⁴ kg·m². Correct.
- √(17.28 ÷ 0.18) ÷ 2π = 1.56 Hz. Correct.
- **Missing:** C6 sets torque through the drive's Kt, so a Kt 10% off makes the inertia 10% off. Do not use it to settle finding 4.
- The procedure itself says that nobody has tried the C6 command.

## What I could not check

- PACE, 2505.14266, the friction paper, the ODrive page and the pull request were read through a page tool, not as text.
- I did not open the sources used only in the detailed files, except 2611.24142.
- "Nobody has a general pass limit" and "over 20 searches found no table" are claims about absence. My two searches agree, but they are few.
