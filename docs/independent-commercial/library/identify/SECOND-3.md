# Second review 3 of area "identify": consequence

**Three of eight findings should change what a builder does, all three with corrections. None changes what to buy.** Save the orders with their times. Judge a motor against its own bare-motor reading, not only its label. Repeat the strokes on another day.

2026-12-23. I read pages and code, and did sums by hand. Nothing was run or measured. Project numbers are simulation or estimates. I did not open the other SECOND files of this area, and I did not reopen the outside papers. My question was: *if the finding is true, does the change help?*

**Words.** *Kt:* torque per ampere. *Rotor inertia:* how hard the spinning rotor is to speed up. *Kit:* the bench-day program in `independent/commercial/studies/benchday/`. *Mark:* the limits a value must lie within. *Flange:* the torque sensor between gear and arm.

## Verdicts

| # | Proposed change | Verdict | Main reason |
|---:|---|---|---|
| 1 | Measure delay first, as its own bench step | **Not upheld** | The kit fits measured current, so delay does not enter. Its step 1 already sends 12 current steps against the closed brake. With finding 3 fixed, delay can be read there |
| 2 | Order the bench so that whole-robot fits are not trusted alone | **Not upheld** as a change | No whole robot is being fitted. The bare motor and the arm read both ways were already decided |
| 3 | Save orders, send times, settings and temperatures | **Uphold with correction** | Lost data cannot be recovered. But the clock reading belongs in `hardware.py`, not in the recorder |
| 4 | A Kt miss means "check with the weighed arm", not "weak magnets" | **Uphold with correction** | The mark is wrong as the report says. The kit already does the weighed-arm check in the same step, and it cannot tell a weak motor from an ordinary one |
| 5 | Add a gentle sweep, keep the quick strokes | **Not upheld** | It replaces nothing, avoids no raised arm, and cannot narrow the range the kit states |
| 6 | Fit on one day, score on another | **Uphold with correction** | The rule exists and the kit ignores it. Repeating steps 6 and 7 in a second folder needs no new recording code |
| 7 | "Good enough" is 1 N·m RMS; "changed" is 3 times the spread, twice | **Not upheld** | A limit we expect to miss decides nothing |
| 8 | Push against a clamped output to find play | **Not upheld** | The kit already has a sensor on each side of the gear. A gear test with a clamped lever is already written |
| Table | Correct the MD-300 reading and the text about `compare.py` | **Uphold as text only** | Both misreadings are real. Neither changes a part, a wire or a test |

## Details

### 3. Save the orders. Uphold with correction

**True.** `kit.py` line 11 lists 16 columns: answers, sensors and the coil. No order is among them.

**It matters more than the report says.**
- The report says that the two stroke steps can be rebuilt from `steps.py`. The brake steps cannot: `kit.py`, `chain`, plans each return from the angle where the arm stopped.
- After a limit trips, `player.py` sends its own damping orders. Those are not in `steps.py` either. That is the recording one most wants to understand.

**The obvious repair breaks something.**
- Adding a time inside `Recorder.send` would disturb the existing program replay. `Replay.send` (`live.py` 116 to 120) expects the next line to be the sent frame, with exactly the recorded fields. An extra clock line, or an extra field, raises `Differs`.
- **Cheaper:** read `link.now()` in `hardware.py`, `play`, just before `link.send`. Store that time and the eight numbers of the frame.
- Store them in a **separate table**. Answer rows exist only when the drive answered, so orders do not fit beside them.
- Also store the orders that were withheld on purpose (the silent 25 ms), marked as not sent.

**Settings and temperature.**
- `steps.py` asks that the settings be loaded and read back. Nothing keeps them. Save that read-back in the day's folder.
- The drive can report motor temperature in register 0x00a, but only with a sensor connected and enabled (`vendor/moteus/docs/protocol/registers.md`, lines 154 to 161). The kit does not ask for it. Finding 4 needs it.

**New failure:** little. The file grows, and one more clock reading runs each millisecond. **When:** before the first bench day.
Confidence: high, code reading.

### 4. The Kt mark. Uphold with correction

**The clash is real, and lopsided.** With the kit's typical ±1.7% and a motor at 25 °C (label 0.083 N·m/A):

| True Kt against the label | The kit says | By hand |
|---|---|---|
| −10.6% to −7.5% | cannot tell | 0.0755 ÷ 1.017 = 0.0742; 0.0755 ÷ 0.983 = 0.0768 |
| −7.5% to +2.5% | pass | 0.0865 ÷ 1.017 = 0.0851 |
| +2.5% to +6.0% | cannot tell | 0.0865 ÷ 0.983 = 0.0880 |
| above +6.0% | **STOP, "weak magnets"** | `judge.py`: any `OUTSIDE` gives that name |

**So within ±10%, every STOP goes to a motor that is stronger than its label, and it is called weak.** The report does not mention this.

**Why "check with the weighed arm" does not settle it.**
- The kit already does it. `judge.py`, `instruments`, compares motor torque with the weighed arm. It uses the Kt just *measured*, not the label.
- If that check passes, the measured Kt is confirmed. It still does not say *why* Kt is low. Ordinary spread and damaged magnets look the same.
- What separates them is the same motor's earlier value. [The winding procedure](../procedures/winding-and-kt.md), part 3, already measures it with no drive and no arm. That page is not yet approved for use.
- Its marks clash with the kit's too. It passes 0.079 to 0.087; the kit answers "cannot tell" above about 0.0851.

**Corrected change:**
1. Measure Kt on the bare motor and write down the motor's temperature.
2. In the kit, compare Kt with **that value**, corrected for temperature. Our model takes off 0.064% per kelvin (`data.py`, `hot`: an estimate).
3. Agreement: use the measured Kt in the drive settings and the next prediction. A clear fall since the bare-motor test: suspect magnets.
4. Rename the message to "Kt differs from the label", with its direction.
5. **Keep a limit on need.** A weak motor needs more current. A strong one loses top speed, and the bad-day speed margin is only 1% ([motor choice](../followup/motor-choice-COUNT.md), change 2). So rerun both sums before lifting.

**New failure to avoid:** the report's wording alone could let a damaged motor through, because the weighed arm agrees with its low Kt. Steps 1 and 3 close that.

**When:** before the next prediction is locked. It blocks nobody today, because the kit refuses step 9 on hardware anyway (BENCHDAY line 61).
Confidence: high for the marks and code. Low for the true spread: the ±10% comes from another motor maker.

### 6. A second day. Uphold with correction

**True.** `openstack/SPEC.md` line 360 already says to fit on one recording and score on another. The kit fits the slow and quick strokes together (`judge.py`, `numbers`) and has no second recording.

**Cheaper than a new system:** run steps 0 to 7 again on another day with another `folder`. `hardware.py`, `session`, already takes that name. Compare the two lists of values first. Scoring by replay can come later and needs finding 3.

- Note gear and motor temperature on both days. Otherwise a cold gear looks like a changed gear.
- **Cost:** one more session with a raised arm, under the same rules: nobody within reach.
- **Limit:** two days show a gross change, not a spread.

Confidence: high that it is missing, medium that it will change a decision.

### 1. Delay first. Not upheld

- **The sum is right.** 15.5 × 0.003 + 400 × 0.003² ÷ 2 = 0.0465 + 0.0018 = 0.048 kg·m². That is 38% of 0.128.
- **It has no victim today.** `fits.py`, `mechanics`, uses measured current, angle and flange torque. The report says so itself.
- **The data will exist anyway.** `steps.py`, `winding`, sends 12 pushes of 40 ms against the closed brake, one row a millisecond. A 3 ms delay would show as about three rows. Today it is invisible, because the order is not stored.
- **Limit of that reading:** about 1 ms. By the same sum, 1 ms still means 0.0155 + 0.0002 = 0.016 kg·m², or 12%.
- A latency test also exists already ([MEASURE](../../MEASURE.md), test 1; SPEC gate R1).
- **Do instead:** let the replay command print the delay it assumed. Never fit rotor inertia from replayed orders alone.

### 2. Whole-robot fits. Not upheld as a change

The warning is sound, and I did not recheck the papers. But it acts on a robot that does not exist. The useful parts of the proposed bench order stand already: bare motor first and holding both ways are changes 2 and 1 of [the reality count](../reality/SECOND.md). Keep the finding as a note for later.

### 5. The gentle sweep. Not upheld

- **It avoids no risk.** The slow strokes still raise the arm to 70 degrees, as the report admits. The first move is already gentle: 0.12 rad each way at 0.4 rad/s.
- **It cannot tighten the answer.** In simulation the kit finds rotor inertia with a middle error of 2.8% and a worst of 5.1%. It *states* ±10.6%, because a fixed floor of 10% is built in (`fits.py`, `FLOOR`). More motion does not lower a floor.
- **Part of it would be thrown away.** The fit drops speeds under 0.25 rad/s. At ±0.1 rad that is everything below 0.25 ÷ (0.1 × 2π) = 0.40 Hz.
- **It adds about a minute of reversals** through the play.
- **What would change my mind:** card D, run blind, showing a fault that the present strokes miss.

### 7. Pass limits for replay. Not upheld

- **The 1 N·m limit gives no order.** The report expects to miss it, and names nothing to do then.
- **It is far stricter than its own reason.** I repeated the project's stop sum with 5 N·m of wrong torque:
  - Load 22.28 N·m on 0.308 kg·m² gives 72.3 rad/s². After 28 ms the speed is 8.03 rad/s and the angle 0.196 rad.
  - Braking at (60 − 22.28) ÷ 0.308 = 122.5 rad/s² adds 0.263 rad. Together 0.459 rad, or 184 mm.
  - Without the error it is 159 mm. So 5 N·m uses up the 25 mm counting limit, and 1 N·m a fifth of it.
- **Do instead:** print the error in N·m and what it does to the stop, in millimetres. Set a limit after the repeat spread is known.
- **"3 times the spread, twice"** is reasonable, but it needs about five repeats and several days. Finding 6 has to come first.

### 8. The clamped output. Not upheld

- The finding says that play needs both encoders **or** a clamp. The kit has both: motor angle and joint angle, plus the flange (`fits.py`, `gear`).
- In simulation it finds play with a middle error of 1.9%, worst 3.8% (BENCHDAY line 202).
- [The gear procedure](../procedures/gear.md) already loads the gear by hand with a clamped lever, before any motor is fitted. It also separates play in the teeth from play in the hexagon, which a powered push would not.
- **New failure it brings:** at the 60 A limit the motor could put 60 × 0.083 × 15 = 75 N·m into the clamp. The unpowered test avoids that.

### The table of contradictions. Text only

- **MD-300:** confirmed. `vendor/bam/bam/mangdang/README.md` describes one module with a side, an outer and an inner output. EVIDENCE-MECHANICS line 126 and the reason in `predict.py` line 17 are wrong. The low limit there may stay as a guess. Do not edit the locked prediction.
- **`compare.py`:** confirmed. `predict` runs the scenario, and `score` compares its result with the stored run. No recorded order goes in.

### The experiment cards

- **B** is worth doing before anyone relies on a replay command: a check must be able to fail.
- **C** is settled by the table under finding 4. A heavy run would only confirm the arithmetic.
- **D** decides finding 5, and is not urgent.
- **E:** the bare motor is already decided. Swinging the arm is optional, because the flange already separates arm from rotor.

## What I did not check

- The outside papers, maxon's tolerance sheet and the walking-robot fits.
- Whether a real adapter's clock is good enough. `live.py` says a frame's time is when the program read it.
- The two bench procedures I point to are desk studies, **not approved for use**.
