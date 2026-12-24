# Review of excite.md, replay.md and spread.md

**Verdict: the three pages are mostly sound, and nearly every quoted number is on the page it cites. Four points must be corrected before anybody builds on them.** None of them changes the advice to buy moteus drives.

1. **The delay warning in `excite.md` has the wrong sign for the delay it is about.** A late *command* makes the rotor look too **heavy**, not too light. Only a late speed signal *inside* the drive's own loop makes it look light. The kit's present fits use neither path.
2. **One row in `spread.md` rests on a misread number.** A fitted friction of 1.4 × 10⁻⁹ N·m was read as 1.4 N·m. The knees then agree within about 1%, not 5%.
3. **`spread.md` missed the first thing its own ±10% would break.** The bench kit accepts only 0.0755 to 0.0865 N·m/A. By hand, about a third of motors spread evenly over ±10% fall outside. The kit would turn them away before the locked prediction is ever read.
4. **"Swap quick strokes for a gentle sweep" is not supported yet.** The sweep never passes 1.9 rad/s, while our stops start at 4.7 to 6 rad/s. The slow strokes would still lift the arm to 70 degrees.

Written 2026-12-23. **We measured nothing and ran nothing.** Sums are by hand. "Upheld" means that we opened the source ourselves and found the number there.

**The test steps and limits here are proposals, not approved procedures** ([status](../procedures/README.md)).

## Words

- **Kt:** torque per ampere.
- **Rotor inertia at the joint:** how hard the spinning rotor is to speed up, seen after the gear. Ours is estimated at 0.128 kg·m².
- **Command delay:** the order reaches the drive late. **Loop delay:** the drive's own speed reading is late.
- **Replay:** recorded orders go into the simulator, and its answers are compared with the real ones.

## Claims checked

### excite.md

| Claim | Verdict | Evidence |
|---|---|---|
| Headline 3 and the delay sum: 3 ms makes the rotor look 36% too light | **Corrected: the sign depends on where the delay is** | [Sum below](#the-delay-sum). The 7.5 ms that card 3 borrows is a delay on the *command* ([PACE](https://arxiv.org/html/2509.06342v1), Eq. 1), so it would push the rotor **up** |
| Card 3: with commands replayed, rotor low by 12, 36 and 91% | **Refuted for a command delay** | Same sum: about 12, 36 and 91% **high**, plus false speed friction |
| "Measure delay on its own first" | **Upheld as advice** | [ActuatorTwin](https://arxiv.org/pdf/2612.10060), section III-B: delay and rotor inertia are coupled in motion, so delay is measured first from a resting joint |
| Delay matters for our bench plan | **Corrected** | `fits.py` lines 76 to 80 fit measured current, motor acceleration and flange torque. No command is replayed, so this error does not enter. The page says so in its sums, but not in its headline |
| Sweep gives 67% of the acceleration with 9% of the motion energy | **Arithmetic upheld, conclusion not** | See [the sweep](#the-sweep) |
| "Record for at least a minute", because our calibration page says 5 s was not enough | **Corrected** | `CALIBRATION.md` 122 is about *repairing an old calibration* on servos without a torque sensor. Our kit has one. In our simulation its 6 s already give the rotor within 5.1% at worst (`BENCHDAY.md` 199). F11 of the same page reports a leg fitted from 10 s. A minute is cheap, but the need is not shown |
| F1: 10.3 to 7.3%, 3.7 to 1.3%, and 14.4, 11.9, 10.0% on the real robot | **Upheld** | [2610.10905](https://arxiv.org/pdf/2610.10905), Tables I and IV, conclusion |
| F3: 49 unknowns, 20 s of data, 10 to 24 h of search, 2, 6 and 15% on the bench | **Upheld** | PACE, page tool. The fitted hip is 0.106 against about 0.025 kg·m² |
| F3: about 70% of the gap is the thigh | **Upheld, weak** | 0.0786 ± 0.0318 against 0.0228 kg·m². The error alone lets the share run from about 30 to 108%. The authors also name the drive's own compensation |
| F4: drive gains 0.92, 0.95, 1.10, 0.87; second load read as 4.34 kg | **Upheld, with a limit** | [CDC 2011](https://skoge.folk.ntnu.no/prost/proceedings/cdc-ecc-2011/data/papers/0663.pdf), Table 4. The two-sigma values divide to 8.7, 3.7, 3.3 and 5.5%. These are whole **drive gains** (amplifier, motor and gear together), not motor Kt alone |
| F5: one inertia term came out as 0.0292 and 0.0204, with stated deviations of 0.37 and 2.4% | **Upheld, wording corrected** | [Panda supplement](https://panda-safe-hrc.readthedocs.io/en/latest/_downloads/af8082ee8504cc070ab037e7f5ef0641/PandaDynamicIdentification_SupplementaryMaterial.pdf), Table III. The first set comes from what its authors call a reverse engineering approach, not from the classical fit to moving-arm torques. So these are not two like-for-like fits. The lesson still holds: 30% apart against 2.4% stated. A third column in the same row gives 0.0132 |
| F6: 10.8 to 0.86 mm and 9.0 to 0.75 mm, runs of 46 to 147 s | **Upheld** | ActuatorTwin, Table II and text |
| F7: 1.5 to 2.9 times better, richest model lost on one arm | **Upheld** | [BAM](https://arxiv.org/html/2410.08650v4), page tool |
| F8: rotors at 0.93, 0.74, 0.93, 0.76 of the maker's value | **Upheld** | [MABEL](https://grizzle.robotics.umich.edu/files/SysIDMABEL_TRO_2010.pdf), Table IV |
| F9: from the motor side alone, "one of two tries was 24% high" | **Corrected: the paper has four tries** | [1802.06246](https://arxiv.org/pdf/1802.06246), Table 2: 19.3, 23.6, 31.0 and 42.6 mrad against 19.05. The last two used the older motor-side method and read 63 and 124% high. This strengthens the advice to lock the output |
| F9: 0.213 ± 0.014° and 0.311 ± 0.004° | **Upheld** | [2611.24142](https://arxiv.org/pdf/2611.24142), backlash section: nine measurements for each gearbox |
| F10: six rounds, 10 × 5 repeats, warning about damage | **Upheld** | [DLR preprint](https://elib.dlr.de/91416/1/MSSP_FRF_Estimate.pdf) |
| F11: 1.48, 1.69, 1.16 N·m and friction 3.12, 1.25, 0.95 | **Upheld** | [1701.04395](https://arxiv.org/pdf/1701.04395), section VI |
| F13: fitted body inertia rose too much, errors fell 27 to 63% | **Upheld, and stronger than stated** | [2505.14266](https://arxiv.org/html/2505.14266), page tool. The fitted **mass** rose by only 2.44 kg for a 4.7 kg load |

### replay.md

| Claim | Verdict | Evidence |
|---|---|---|
| "Today our bench kit cannot do this" | **Corrected: too strong for the two steps it recommends** | True: `kit.py` line 11 stores answers only. But `slow()` and `fast()` are fixed lists, one order a millisecond (`steps.py`), and the zero angle is saved. Those orders can be rebuilt. What is lost is the send time: `hardware.py` never stores its start time `t0`. The recorder is still worth adding |
| Steps last 4.24 and 2.61 s | **Upheld** | Hand sum of `path()` and `quick()`: 3.89 + 0.35 and 2.16 + 0.45 s. This agrees with the 6 s of motion in `excite.md` |
| Limit 1: 3 times the spread, 46% false alarms, 3% if repeated | **Upheld** | 2.776 × √1.2 = 3.04, and 1 − 0.95¹² = 0.46 |
| Stop table: 158.6, 163.2, 172.9, 162.9 mm | **Upheld** | Recomputed, all four |
| "1 N·m RMS from current to flange torque", tied to that table | **Corrected: the link is loose** | The table changes a *constant load* for the whole stop. A replay error swings and partly averages out. In the braking phase the motor is off, so current to torque plays no part there. The brake matters more: 10% less brake (54 N·m) gives 172 mm, or +14 mm. Keep 1 N·m as a working limit, not as a derived one |
| "On two real robots our model was wrong by 1.1 to 4.2 N·m" | **Upheld, wrong unit for the comparison** | Those are *average absolute* errors. RMS is larger: 2.4, 3.4 and 4.1 N·m on the walking robot (`report.txt` lines 23 to 25) |
| Replay B: "measured current in, compare flange torque only" | **Corrected** | `studies/reality/model.py` `forward()` takes current **and measured angle**. With current alone nothing holds the simulated arm in place, and it drifts away |
| 2 mrad gate: "at 6.25 rad/s, 0.3 ms uses that up" | **Corrected** | The gate belongs to the `swing` scenario: 0.3 rad at 1 Hz, so at most 0.3 × 6.28 = 1.9 rad/s. By RMS it takes 2 ÷ 1.33 = 1.5 ms. The kit's 1 ms clock uses two thirds of it, not all |
| Finding 4: bands provisional, three cases not scored, falls in 1.4 to 2.3 s | **Upheld** | [Pull request 151](https://github.com/ETHRoboticsClub/humanoid-sim/pull/151) and [guide](https://raw.githubusercontent.com/ETHRoboticsClub/humanoid-sim/master/docs/replay-and-sysid.md), page tool. The guide calls the *tolerances* provisional |
| Finding 5: 463/278, 438/240, 347/150 N·m/rad | **Upheld** | Same page. It also says that a prescribed base misrepresents these cases, so they are poor evidence about torque in general |
| Finding 6: median 14.3 ms, step test about 13 ms | **Upheld** | [2612.03747](https://arxiv.org/html/2612.03747v1), page tool. The step test has only 5 steps, each good to ±2.5 ms |
| Finding 9: Theil limits of 0.25 and 0.3, too loose for us | **Upheld** | [Dorobantu 2013](https://dept.aem.umn.edu/~SeilerControl/Papers/2013/DorobantuEtAl_13AFM_ValidatingUncertainAircraftSimulationModels.pdf), text below Eq. 1; [Nadell 2022](https://www.sjsu.edu/researchfoundation/docs/VFS_2022_Nadell.PDF), section on Figure 11. Nadell pairs it with a second limit on RMS error, which `replay.md` leaves out |
| Finding 11: no suggested tolerance for repeat tests | **Upheld** | [Part 60, Appendix A](https://www.law.cornell.edu/cfr/text/14/appendix-A_to_part_60), Attachment 2, paragraph 16.b, page tool |
| `marks.json` 47: 11% false alarms | **Upheld** | 1 − 0.531 − 0.354 = 0.114 |

### spread.md

| Claim | Verdict | Evidence |
|---|---|---|
| Headline: 60 fits span ×0.48 to 1.50 | **Upheld** | Recomputed from the five `own-*.json` files: 0.750 ÷ 1.564 and 2.948 ÷ 1.968 |
| Finding 1, knee row: hind right 4.15 N·m, legs 0.97 to 1.05, single fits up to 1.40 | **Refuted** | [Sum below](#the-knee-row). Correct: 3.87 N·m, 0.99 to 1.01, and 0.85 to 1.20 |
| Finding 2: hind right knee 3.72 to 5.53 between days | **Refuted** | Correct: 3.73 to 4.12 N·m. The sideways-hip and front-left-knee ranges are right |
| Finding 3: Kt between legs differs by 1.3, 3.3 and 2.7% | **Upheld** | Leg averages recomputed for all three joints. The spread of the forward hips comes out at 3.2 to 3.3% |
| Finding 4: maxon ±10% speed, ±50% no-load current | **Upheld** | [Catalogue lines](https://support.maxongroup.com/hc/de/article_attachments/360009568900) 2 and 3. The [standard specification](https://support.maxongroup.com/hc/de/article_attachments/360009580979) repeats ±10% and checks current only against a maximum, as the page says |
| Finding 5: 116 to 150 V, 41 to 62 V | **Upheld** | [Taran 2019](https://sparklab.engr.uky.edu/sites/spark/files/2019%20IEEE%20TransOnIAS%20UKSpark%20Manufacturing%20Tolerances.pdf), Table III |
| Finding 6: six gearboxes, SD 4.2 mrad *between units*, average 17.6 | **Corrected** | [2504.17249](https://arxiv.org/html/2504.17249v1), page tool: the text does not say whether the SD is between units or between readings. The 17.6 is a guess on a guess. The 60 h wear run used one unit |
| Finding 7: the MD-300 outputs are not three copies | **Upheld. A real misreading in our page** | `vendor/bam/bam/mangdang/README.md`: side, outer and inner output of one module. Kt of 0.536 (m4) and 0.713 (m6) confirmed. The README does link raw logs |
| Finding 8: PACE friction and damping by leg | **Upheld, but the most useful column is missing** | Table 5 also gives **rotor inertia**: ANYmal's four forward hips fitted 76, 77, 51 and 39 × 10⁻³. Equal motors do not differ twofold, so this method carries large fit error |
| Finding 9: 70% higher cold, UR3 and UR5 averages of 20 and 17% | **Upheld** | [Robotics 10, 49](https://www.mdpi.com/2218-6581/10/1/49/html); [10, 83](https://www.mdpi.com/2218-6581/10/3/83), Table 4 |
| Finding 12: ×0.9 to 1.1 friction, ×1.0 to 1.05 rotor | **Upheld** | [2407.21781](https://arxiv.org/html/2407.21781), Table 6 |
| Holding current widens to 10.2 to 13.3 A | **Upheld as a sum** | Recomputed. It treats the locked range as bell-shaped, which is an assumption |
| Stop at 60 rad/s²: about 60 A with a motor 10% weak | **Upheld** | 63.0 ÷ 1.225 ÷ 0.9 × 1.049 = 59.9 A |
| "Our torque-per-ampere range draws no difference between motors" | **Upheld, with a consequence it missed** | `data.py` `hot()`. See [the kit's gate](#the-kits-own-gate) |

## The delay sum

Drive stiffness 400 N·m/rad, speed gain 15.5 N·m·s/rad, inertia 0.308 kg·m², delay T.

- **Late speed signal inside the loop:** the drive pushes −15.5 × (speed − T × acceleration). The inertia looks **smaller** by 15.5 × T. This is the sum in `excite.md`.
- **Late command, or answers stamped late:** the whole curve shifts. A simulator without the delay can only copy that shift with more damping. That extra damping then has to be balanced by *more* inertia. For slow motion the false speed friction is 400 × T and the false inertia is **+15.5 × T**.
- **Checked at 3 Hz with T = 3 ms,** by matching size and phase: the fitted total is 0.356 instead of 0.308 kg·m². That is +0.048, or the rotor **37% too heavy**, with 0.9 N·m·s/rad of friction that does not exist.

**Both kinds exist in our system.** The drive's speed filter is a loop delay. `fits.py` line 17 puts a speed answer at about 1.8 ms old, of which about 1.5 ms is that filter. By hand it takes 15.5 × 0.0015 = 0.023 kg·m², or 18% of the rotor, if a simulator leaves it out. It is a known setting, so it can be modelled. The unknown delays, bus and computer, are command delays.

**So the sign is a clue.** A rotor that reads too heavy together with too much speed friction points to a missing command delay.

## The knee row

Hind right knee, 3 November, is stored as `1.406739e-09` fixed friction and `0.14205` load friction (`own-2024-11-03-08-17-23.json`, `RH_KFE`, `law`, entries 3 and 4).

- Right: 0.000 + 0.14205 × 29 = **4.12 N·m**. As printed on the page: 1.407 + 4.119 = 5.53.
- Five walks: (3.77 + 4.12 + 3.73 + 4.00 + 3.73) ÷ 5 = **3.87 N·m**.
- Legs: 3.93, 3.90, 3.83, 3.87. Their mean is 3.88 and their SD about 1.2%. Card A's "4% on knees" should be about 1%.
- One fit still stands out: front left on 1 October, 4.65 N·m, or ×1.20.

**The correction supports the page's own caution.** The best-loaded joint shows almost no difference between legs, while the lightly loaded hips show a lot. That is what fit error looks like. So the headline "about wide enough" rests on the hips, which are the weaker evidence.

## The kit's own gate

- `marks.json` line 5 passes 0.0755 to 0.0865 N·m/A and names "weak magnets" outside that. The reason given is a **3% spread allowed: estimate**.
- Kt is one of the seven parts that must pass before step 9, where the arm is lifted to level and the locked prediction is read (`marks.json`, `before_lifting`).
- At 50 °C our label value is 0.0817 N·m/A. The gate therefore allows about −7.6% to +5.9%.
- With motors spread evenly over ±10%: (2.4 + 4.1) ÷ 20 = **about a third fall outside**, before any measuring error.

**So the two pages disagree about what an ordinary motor is.** Either the gate widens, or the ±10% is too generous. Finding 3 (1 to 3%) speaks for the gate, and maxon's limit speaks against it. Nobody has a figure for our motor. Do not widen the prediction alone.

**A cheaper check than card C exists.** The maker's calibration can measure the motor's speed per volt (`moteus_tool.py` line 2610, `calibrate_kv_rating`). Our procedure step C4 skips it with `--cal-force-kv 100`. That is deliberate, because the measurement spins the motor. If it is ever run, it belongs on the bare, guarded motor. It uses the drive's own voltage reading, so it is not independent.

## The sweep

**What the comparison leaves out:**

- **Speed.** The sweep peaks at 1.9 rad/s, the quick strokes at 6.25. The planned stop starts at 4.7 rad/s and the hand sum in `replay.md` at 6. Friction from the sweep would be stretched about threefold.
- **Load.** At ±0.1 rad the arm asks for at most 17.28 × sin 0.1 = 1.7 N·m, so load friction is nearly invisible.
- **The lift stays.** The slow strokes go to 1.2 rad: 17.28 × (1 − cos 1.2) = 11 J. They remain in the plan, so the largest stored energy of the day does not fall.
- **The plan is not the motion.** With the gains above, a 3 Hz order comes out about 17% larger: √(400² + 292²) ÷ √(308² + 292²) = 1.17. Expect about ±0.12 rad and 0.75 J, not ±0.1 rad and 0.55 J.
- **Its own finding F10** says that small sweeps are spoiled by friction unless they ride on a steady speed.

**Better: add the sweep, keep the quick strokes,** and let card 1 decide. In our simulation the quick strokes already give the rotor within 5.1% at worst.

## Do the files contradict each other?

- **Recording length.** `excite.md` asks for at least 60 s. `replay.md` builds its smallest loop on 6.9 s. Both can hold: the short loop checks for change, the long recording fits numbers. Neither page says so.
- **Held-out data.** `excite.md` keeps a quick stroke as the test. `replay.md` keeps another day. The second is stricter, and finding 2 of `spread.md` supports it.
- **Delay.** `excite.md` works with 1 to 7.5 ms. `replay.md` reports 14.3 ms on a real robot. By the sum above, 14 ms would add more false inertia than our whole rotor, so card 3 should go that far.
- **Kt.** `spread.md` draws ±10%. `excite.md` calls ±1.7% optimistic, and the kit's gate allows about −8 to +6%. One shared figure is needed.

## Contrary evidence and gaps

- **Unit spread:** three more searches (planetary actuators, drone motors, strain-wave gears) found no table for equal units either. The claim "almost nobody publishes this" stands, on short searches.
- **moteus:** one more search found no published identification of a moteus joint with a planetary gear.
- **Not in the pages:** the twofold rotor spread in PACE Table 5 and the 2.44 kg for a 4.7 kg load. Both say the same: **whole-robot fits copy the motion well and still get single numbers badly wrong.** They support the bare-motor and weighed-arm tests.

## One card we would add

**Which way does a delay push the rotor?**
- Why: two pages plan to use the rotor reading as a warning sign.
- Method: in the simulator, delay the command by 3 and 14 ms, then separately the drive's speed signal by 1.5 ms. Fit inertia and speed friction from replayed commands.
- Expected by hand: command delay +37% rotor at 3 ms, with about 0.9 to 1.2 N·m·s/rad of false friction. Speed-signal delay −18% rotor.
- Would change our minds: the same sign in both cases.
- Load: light. Priority: high, before card 3 of `excite.md`.

## What we did not check

- **excite.md:** F2's second source, F10's torque figures, F11's Spot numbers for each joint (the page tool returned only overall errors), F12, F14, the UR10 and servo-arm cases, the COMPAct play figures and the safety table.
- **replay.md:** findings 3, 7, 12, 14 and 15; the flange's 0.2 N·m and 0.5% are the project's own estimates.
- **spread.md:** the ergoCub case, the delay reading in PACE, Tytan's damping beyond one look at Table 5, and whether the 30 minutes of warming applies to every row of the UR table.
- **"Page tool"** means that a summarising tool read the page for us. Those rows carry a little more risk than the ones read as text.
- **Our delay and sweep sums** use a simple model: no play, no friction, no current limit, and a drive that follows its gains exactly.
