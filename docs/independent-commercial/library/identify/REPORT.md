# Keeping the simulation true to the real robot

**Measure one thing at a time, save every order with its send time, and replay each recording into the virtual joint. A good match alone proves little:** published fits copied the motion well and still got single numbers badly wrong.

The advice to buy moteus drives stands. Written 2026-12-23. We measured and ran nothing. Project numbers are estimates or simulation.

Details: [motions](excite.md), [replay](replay.md), [spread](spread.md), [review](REVIEW.md), [sources](SOURCES.md). Where they differ, this page wins.

**Words.** *Kt:* torque per ampere. *Rotor inertia:* how hard the spinning rotor is to speed up, felt after the gear; ours is estimated at 0.128 kg·m². *Replay:* recorded orders go into the simulator, and its answers are compared with the real ones.

## What it changes in our design

1. **Bench order:** delay on a resting joint, bare motor, weighed arm both ways, strokes, then a push against a clamped output (findings 1, 2, 8).
2. **The kit must save orders, send times, drive settings and temperatures** (3).
3. **Settle the Kt clash before the next prediction is locked** (4).
4. **Add a gentle sweep** (a back-and-forth motion that gets faster), **keep the quick strokes** (5). Fit on one day, score on another (6, 7).

## Findings

**1. A late order makes the rotor look too heavy. A late speed signal inside the drive makes it look too light.**
- Value: 3 ms of late orders adds 15.5 × 0.003 + 400 × 0.003² ÷ 2 = 0.048 kg·m², so the rotor reads about 38% high. It adds 1.2 N·m·s/rad of false speed friction. Speed 1.5 ms late inside the loop takes away 0.023, or 18%.
- Conditions: slow motion, stiffness 400 N·m/rad, speed gain 15.5 N·m·s/rad.
- Source: our sum. [PACE](https://arxiv.org/html/2509.06342v1), Eq. 1, puts its 7.5 ms on the order. [ActuatorTwin](https://arxiv.org/pdf/2612.10060), III-B, measures delay first.
- Type: estimate. Confidence: high for the sign, medium for the size.
- Affects: [robots.md](../reality/robots.md) card 1. Today's kit is not affected: it fits measured current (`fits.py`).

**2. Whole-robot fits can get single numbers badly wrong.**
- Value: PACE fitted 76, 77, 51 and 39 × 10⁻³ for the rotors of four like hips. Elsewhere, a 4.7 kg load raised the fitted mass by only 2.44 kg.
- Source: PACE, Table 5; [2505.14266](https://arxiv.org/html/2505.14266), results.
- Type: fits to measurements. Confidence: medium; read through a page tool. That like motors do not differ twofold is our judgment.
- Affects: later whole-robot fits.

**3. The bench kit saves answers but not orders.**
- Value: 16 stored columns, no order among them. The two stroke steps can be rebuilt from `steps.py`, without their start time.
- **New:** the existing recorder is not enough either. It writes orders without their own time. Read the clock before each send.
- Source: `studies/benchday/kit.py` line 11; `hardware.py`, `play`; `openstack/interface/live.py`, `Recorder.send`.
- Type: code reading. Confidence: high. Affects: those three files.

**4. Our Kt gate and our planned Kt range disagree.**
- Value: the kit passes 0.0755 to 0.0865 N·m/A, and only if the whole error range fits. With its typical simulated error of ±1.7%, a motor at 25 °C passes from 7.5% below its label to 2.5% above. If motors spread evenly over ±10%, **about half would not pass**, and the arm stays down.
- Source: `marks.json`, `kt`; `judge.py` line 124; [BENCHDAY](../../topics/BENCHDAY.md) line 198; [SECOND](../reality/SECOND.md) change 4. The ±10% is [maxon's limit](https://support.maxongroup.com/hc/de/article_attachments/360009568900) on no-load speed, line 2. Our leg fits differ by 1 to 3%.
- Type: estimate, maker's specification. Confidence: high for the clash, low for the true spread.
- Affects: `marks.json`, `data.py`. **Proposal:** keep the gate, but let a miss mean "check with the weighed arm", not "weak magnets".

**5. A gentle sweep is an extra, not a replacement.**
- Value: ±0.1 rad up to 3 Hz gives 67% of the quick strokes' acceleration with 9% of their energy. But it peaks at 1.9 rad/s, while our stops start at 4.7 to 6. The slow strokes still lift the arm by 11 J.
- Source: sums in the detailed files, redone; `steps.py`.
- Type: estimate. Confidence: high for the sums, low for a real gear.
- Affects: BENCHDAY steps 6 and 7.

**6. Where the evidence is best, friction differs little between legs.**
- Value: one ANYmal, five walks, knees at 29 N·m: legs average 3.93, 3.90, 3.83 and 3.87 N·m, about 1% apart. Single knee fits span ×0.85 to 1.20, lightly loaded hips ×0.48 to 1.50.
- Source: `studies/reality/frozen/own-*.json`, `law`, entries 3 and 4.
- Type: our simulation fitted to published measurements. Confidence: medium. Day, heat and fit error are mixed; not planetary gears.
- Affects: `data.py`. ×0.5 to 1.5 is wide enough for a warm gear **if its middle value is right**. Cold can add about 70% ([industrial arm](https://www.mdpi.com/2218-6581/10/1/49/html)).

**7. Nobody we found has a general pass limit for replay.**
- Value: one [humanoid team](https://github.com/ETHRoboticsClub/humanoid-sim/pull/151) calls its limits provisional and could not score its standing cases.
- Our untested proposal: "changed" is outside 3 times the joint's own repeat spread, twice. "Good enough" is 1 N·m RMS from current to flange torque. **Expect to miss it:** on the walking robot our model's RMS error was 2.4 to 4.1 (`studies/reality/report.txt`).
- Type: user report, estimate. Confidence: medium. Affects: a new replay command.

**8. Play needs both encoders or a clamped output.**
- Value: against 19.05 mrad with two encoders, a newer motor-side method read 19.3 and 23.6, an older one 31.0 and 42.6.
- Source: [1802.06246](https://arxiv.org/pdf/1802.06246), sections 4.4 and 4.5, Table 2.
- Type: measured. Confidence: high for that rig. Affects: BENCHDAY step 6. Our brake sits before the gear and cannot hold the output.

## Contradictions with our existing pages

| File, line | It says | Found |
|---|---|---|
| `EVIDENCE-MECHANICS.md` 126 | "Three MD-300 units" differ 1.5 times | Three different outputs of one module (`vendor/bam/bam/mangdang/README.md`) |
| `studies/firstjoint/predict.py` 17 | Same 1.5 | Same misreading. Fix it in the next prediction |
| `marks.json`, `kt` | 3% spread allowed | SECOND change 4 draws ±10% |
| `openstack/SPEC.md` 340 | `compare.py` plays a hardware run's commands | It runs the scenario script |
| `openstack/SPEC.md` 360 | Fit on one recording, score on another | The kit fits both strokes and has no second recording |

## What remains unknown

- The repeat spread of our joint.
- Kt and friction spread between equal M8325s motors or planetary gears. Over 20 searches found no table.
- Any published fit of a moteus joint with a planetary gear (short searches).
- Whether better numbers improve stop predictions.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

**A. Which way does delay push?** Why: our warning sign. Method: delay orders by 3 and 14 ms, then speed by 1.5 ms; fit from replayed orders. By hand: rotor +38% at 3 ms, −18% for speed. Changes our minds: same sign in both. Load: light. Priority: high.

**B. Would replay notice?** Why: a check must be able to fail. Method: plant friction × 1.5, Kt −7%, 2 ms delay, a wrong setting; add ten healthy joints. By hand: the friction adds 1.3 N·m at full load. Changes our minds: one error stays unseen. Load: light to heavy. Priority: high.

**C. How many ordinary motors does the Kt gate refuse?** Why: a good joint may never be lifted. Method: blind kit, Kt drawn ±10%. By hand: about half do not pass. Changes our minds: under a fifth. Load: heavy. Priority: high.

**D. What does a 60 s sweep add?** Why: a gentler first test. Method: blind kit, 20 healthy machines, play 2 to 30 mrad. By hand: rotor within 10% up to 15 mrad. Changes our minds: over 15%. Load: heavy. Priority: medium.

**E. What are the bare motor and bare arm?** Why: other fits need them. Method: [Clamp and supply](../procedures/clamp-and-supply.md) (not yet approved for use) step C6; swing the arm unpowered. By hand: 5.3e-4 kg·m² and 1.56 Hz. Changes our minds: outside 4.4 to 7.6e-4, or arm 5% off. Load: hardware. Priority: high.

## What changed after review

**Fixed**
- Hind right knee: 3.87 N·m, not 4.15. A value of 1.4 × 10⁻⁹ had been read as 1.4.
- "The kit cannot replay": too strong for the two stroke steps.
- Replaying current also needs the measured angle.
- The 1 N·m limit is a choice, not a result.

**Withdrawn**
1. "3 ms of delay makes the rotor look 36% too light", for replayed orders.
2. "Swap the quick strokes for a sweep."
3. "At least a minute" as a proven need, and the clash with `CALIBRATION.md` 122, which is about servos.
4. The clash with the 2 mrad gate, `openstack/SPEC.md` 354. 1.5 ms uses it up, not 0.3.
5. 4.2 mrad as play spread between units. The paper does not say so.

**Objections rejected, wholly or in part**
- *"About a third of motors fall outside the gate."* With the kit's own error, about half do not pass.
- *"Widen the gate, or ±10% is too generous."* SECOND rejected widening, which hides weak magnets. Change what a miss means.
- *"One of two tries" was wrong.* It was right for the newer method (finding 8).
