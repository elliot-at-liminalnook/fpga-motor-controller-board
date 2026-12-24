# Keeping the simulation true to the real robot

**Save every order with its send time, measure one thing at a time, and check the fit on another day. A good match alone proves little:** published fits copied the motion well and still got single numbers badly wrong.

The advice to buy moteus drives stands. Written 2026-12-23, corrected after [second opinions](SECOND.md) and a [citation audit](../audit/identify.md). We measured and ran nothing. Project numbers are estimates or simulation.

Details: [motions](excite.md), [replay](replay.md), [spread](spread.md), [review](REVIEW.md), [sources](SOURCES.md). This page and SECOND win where they differ.

**Words.** *Kt:* torque per ampere. *Rotor inertia:* how hard the spinning rotor is to speed up, felt after the gear; ours is estimated at 0.128 kg·m². *Replay:* recorded orders go into the simulator, and its answers are compared with the real ones. *Kit:* the program in `studies/benchday/`.

## What stands after the second opinions

1. **Save orders, send times, drive settings and temperatures** before the first bench day (finding 3).
2. **Settle the Kt clash before the next prediction is locked** (4).
3. **Fit on one day, score on another** (6).
4. **Read order delay from kit step 1,** the pushes against the closed brake (1). Silence and brake tests stay before any raised arm.
5. **Trial rule for "changed"** (7).
6. **Correct two texts** (contradictions below).

**Fallen:** the gentle sweep (5; the quick strokes stay), the clamped push to find play (8), "good enough is 1 N·m RMS" (7), and delay as its own first step (1). Bare motor first was [already decided](../reality/SECOND.md).

## Findings

**1. A late order makes the rotor look too heavy. A late speed signal inside the drive makes it look too light.**
- Value: 3 ms of late orders adds 15.5 × 0.003 + 400 × 0.003² ÷ 2 = 0.048 kg·m², so the rotor reads about 38% high. Speed 1.5 ms late inside the loop takes away 0.023, or 18%.
- Conditions: slow motion, stiffness 400 N·m/rad, speed gain 15.5 N·m·s/rad. Only fits from replayed orders suffer.
- Source: our sum. [PACE](https://arxiv.org/html/2509.06342v1), Eq. 1, puts the delay on the order. Its Table 5 gives 7.5 ms for two robots and 0.0 ms for the third. [ActuatorTwin](https://arxiv.org/pdf/2612.10060), III-B, measures it at rest.
- Type: estimate. Confidence: high for the sign, medium for the size.
- Affects: [robots.md](../reality/robots.md) card 1. The kit fits measured current (`fits.py`), so it is not affected.

**2. Whole-robot fits can get single numbers badly wrong.**
- Value: PACE fitted 76, 77, 51 and 39 × 10⁻³ for the rotors of ANYmal's four forward hips. This is its worst row; the sideways hips gave 74 to 89. Elsewhere, a 4.7 kg load raised the fitted mass by only 2.44 kg.
- Source: PACE, Table 5; [2505.14266](https://arxiv.org/html/2505.14266), appendix A.5 and Table 9, base of a Unitree Go2.
- Type: fits to measurements. Confidence: medium; read through a page tool. Affects: later fits.

**3. The bench kit saves answers but not orders.**
- Value: 16 stored columns, no order among them. The two stroke steps can be rebuilt from `steps.py`, but not after a limit trips, and never with their start time.
- **Where the clock goes:** read it in `play`, just before each send. An extra clock line inside `Recorder.send` would make the program replay stop with `Differs`.
- Source: `kit.py` line 11; `hardware.py`; `player.py`; `openstack/interface/live.py`, `Recorder` and `Replay`.
- Type: code reading. Confidence: high. Affects: both kit files.

**4. Our Kt gate and our planned Kt range disagree.**
- Value: the kit passes 0.0755 to 0.0865 N·m/A, and only if the whole error range fits. With its typical simulated error of ±1.7%, a motor at 25 °C passes from 7.5% below its label to 2.5% above. The next prediction draws ±10%. If motors spread evenly over that, about half would not pass; otherwise perhaps 10 to 25%.
- **The mark accuses the wrong motors:** one more than about 6% *stronger* than its label gets STOP and "weak magnets".
- Source: `marks.json`, `kt`; `judge.py` line 124; [BENCHDAY](../../topics/BENCHDAY.md) line 198; [SECOND](../reality/SECOND.md) change 4. The ±10% is [maxon's limit](https://support.maxongroup.com/hc/de/article_attachments/360009568900) on no-load speed, line 2, for maxon's motors. Our fits of one published robot differ by 1 to 3% (standard deviation) between legs.
- Type: estimate, maker's specification. Confidence: high for the clash, low for the true spread.
- **Agreed change:** a miss means "Kt differs from the label". Use the measured Kt only if the weighed-arm checks pass and the stop fits the current limit. A clear fall since that motor's earlier reading suggests damaged magnets.
- Affects: `marks.json`, `judge.py`, the next prediction.

**5. Fallen: add a gentle sweep** (a back-and-forth motion that gets faster).
- Value: ±0.1 rad up to 3 Hz gives 67% of the quick strokes' acceleration with 9% of their energy. But it peaks at 1.9 rad/s, while our stops start at 4.7 to 6 ([VIRTUALJOINT](../../topics/VIRTUALJOINT.md) line 75; `joint/cases/work.py` line 13).
- It fills no known gap, and the slow strokes lift the arm by 11 J anyway.
- Type: estimate (`steps.py`). Confidence: high.

**6. Where the evidence is best, friction differs little between legs.**
- Value: one ANYmal, five walks, knees at 29 N·m: legs average 3.93, 3.90, 3.83 and 3.87 N·m, about 1% apart. Single knee fits span ×0.85 to 1.20, lightly loaded hips ×0.48 to 1.50.
- Another day matters: 7 of 36 joints erred over 25% more with numbers from an earlier walk (`studies/reality/report.txt`, C6).
- Source: `studies/reality/frozen/own-*.json`, `law`, entries 3 and 4.
- Type: our simulation fitted to published measurements. Confidence: medium. Day, heat and fit error are mixed; no planetary gears.
- Affects: `data.py`. ×0.5 to 1.5 is wide enough for a warm gear **if its middle value is right**. Cold can add about 70% ([industrial arm](https://www.mdpi.com/2218-6581/10/1/49/html)).

**7. Nobody we found has a general pass limit for replay.**
- Value: one humanoid team calls its limits provisional ([guide](https://raw.githubusercontent.com/ETHRoboticsClub/humanoid-sim/master/docs/replay-and-sysid.md)) and could not score its three standing cases ([pull request 151](https://github.com/ETHRoboticsClub/humanoid-sim/pull/151)).
- **Trial rule, untested:** "changed" is outside 3 times the joint's own spread, twice, after at least five repeats.
- **Fallen:** 1 N·m RMS as "good enough". No source sets it; our model missed by 2.4 to 4.1 on the walking robot (`report.txt`).
- Type: user report, estimate. Confidence: medium. Affects: a future replay command.

**8. Play needs an encoder on each side of the gear, and the kit has both.**
- Value: against 19.05 mrad with two encoders, a newer motor-side method read 19.3 and 23.6, an older one 31.0 and 42.6.
- Source: [1802.06246](https://arxiv.org/pdf/1802.06246), sections 4.4 and 4.5, Table 2.
- Type: measured. Confidence: high for that rig, two coupled motors without a gearbox.
- **Fallen:** the clamped push, except as an optional stiffness check.

## Contradictions with our existing pages

| File, line | It says | Found |
|---|---|---|
| `EVIDENCE-MECHANICS.md` 126; `studies/firstjoint/predict.py` 17 | "Three MD-300 units" differ 1.5 times | Three outputs of one module (`vendor/bam/bam/mangdang/README.md`) |
| `EVIDENCE-MECHANICS.md` 126 | Raw logs are not published | The MD-300 README, line 97, links them. Not opened |
| `openstack/SPEC.md` 340 | `compare.py` plays a hardware run's commands | It runs the scenario script |
| `openstack/SPEC.md` 360 | Fit on one recording, score on another | The kit fits both strokes and has no second recording |

## What remains unknown

- Our joint's repeat spread and order delay.
- Kt and friction spread between equal M8325s motors or planetary gears (over 20 searches).
- Any published fit of a moteus joint with planetary gear.
- Whether better numbers improve stop predictions.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

**A. Which way does delay push?** Why: our warning sign. Method: delay orders by 3 and 14 ms, then speed by 1.5 ms; fit replayed orders. By hand: rotor +38% at 3 ms, −18% for speed. Changes our minds: same sign. Load: light. Priority: medium.

**B. Would replay notice?** Why: a check must be able to fail. Method: plant friction × 1.5, Kt −7%, 2 ms delay, a wrong setting; add ten healthy joints. By hand: the friction adds 1.3 N·m at full load. Changes our minds: one stays unseen. Load: light to heavy. Priority: high, before relying on replay.

**C. How far apart are equal motors?** Why: it sets how many miss the Kt mark. Method: [Kt of several bare motors](../procedures/winding-and-kt.md) (not yet approved for use). By hand: 1 to 3%. Changes our minds: over 10%. Load: hardware. Priority: high.

**D. Does a sweep show a fault the strokes miss?** Why: only that revives it. Method: blind kit, load at the hand. By hand: no estimate. Changes our minds: one such fault. Load: heavy. Priority: low.

**E. What are the bare motor and bare arm?** Why: other fits need them. Method: [Clamp and supply](../procedures/clamp-and-supply.md) (not yet approved for use) step C6; swing the arm unpowered. By hand: 5.3e-4 kg·m². Swing: 1.56 Hz for the model arm, 0.79 Hz with the load at the hand; calculate it for the arm built. Changes our minds: outside 4.4 to 7.6e-4, or arm 5% off. Load: hardware. Priority: high.

## Corrected after the citation audit

**All six audit corrections were checked at the source and applied. None was rejected.**
- Finding 1: the 7.5 ms is in PACE Table 5, and the third robot has 0.0 ms.
- Finding 2: right appendix and table; the robot and the calmer row are named.
- Finding 7: "provisional" is in the guide, not in the pull request.
- SOURCES: 14 CFR Part 60 is Attachment 2, paragraph 16.b; printed-gearbox play is in IV-E; the ergoCub row no longer claims one shared friction model.
- Two optional ones: whose legs differ by 1 to 3%, and the MD-300 raw logs.

**Changed to agree with SECOND:** the four fallen changes are marked, finding 3 says where the clock goes, finding 4 has the agreed wording, and cards C and D were rewritten.

**Withdrawn earlier:** "3 ms makes the rotor look 36% too light" for replayed orders; a one-minute recording as a proven need; the clash with the 2 mrad gate in `openstack/SPEC.md` 354; 4.2 mrad as play spread between units; a hind right knee of 4.15 N·m.

**Confidential sources:** none of the known cases is used in this folder, so nothing had to be deleted. Three further PDFs opened here (maxon key information, Arnold N42H, the ISO 18571 draft sample) carry no such mark. The audit had searched five others. The remaining papers were not searched for marks.
