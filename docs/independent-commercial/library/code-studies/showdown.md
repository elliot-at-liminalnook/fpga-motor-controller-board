# Code review: the finger showdown (moteus against Revision E)

Written 2026-12-23 by a desk reviewer. Reading, counting stored passes and hand sums only. Nothing was run, built or measured. Every pass count below is our simulation.

Read completely: `independent/commercial/studies/showdown/` (`loop.cpp`, `show.py`, `tune.py`, `final.py`, `extra.py`, `report.py`, `bridge.py`, `walk.py`, `margin.py`, `corner.py`, `delays.py`, `workers.sh`, `rule.json`). Read in part: its stored results, `tests/test_showdown.py`, `adapters/reve/`, `adapters/moteus/adapter.cc`, `bench/runner.cpp`, `bench/bm_api.h`. The page it feeds is [SHOWDOWN](../../topics/SHOWDOWN.md).

## Verdict

**One published result is an artefact and should be withdrawn.** The page says moving damping into the drive did not help Revision E. That test never ran. Revision E's code refused the command, and the refusal was scored as 45 failed fingers per job.

**The headline limit, 6 to 8 mA of slow noise against a 3 mA Revision E, is not overturned.** The motor equations, gear side, signs and pass statistics are right where checked. But the limit was found with no fast noise present, and that is not said.

**Two errors in modelling Revision E pull in opposite directions.** It reads current 33 µs too late, which hurts it. It gets damping its own code does not have, which helps it.

| # | Suspected bug | Published result it moves | Confidence |
|---|---|---|---|
| 1 | A refused command is scored as a failed trial | "Both in drive" +8.0 and +7.9 points: should be near +3 and +6 | high |
| 2 | "Damping in helper" is really damping inside the drive, with no delay | Table labels. All Revision E rows that use the TASKS law, mostly at 1 ms | high for the code, medium for the size |
| 3 | Revision E's current readings are 33 µs too old | Equal-milliamp comparisons, in moteus's favour. Size unknown | high for the code, low for the size |
| 4 | "Same settings for both" were settings chosen on moteus | "The small lead is real" | high for the fact, medium for the effect |
| 5 | Slow noise also freezes into the current zero, and is not counted | "Slower noise hurts more"; the torque-axis limit | medium |
| 6 | The equal-milliamp rows are not equal | +2.5 at 21 / 23 mA: perhaps +1 | medium |
| 7 | Force spikes between scoring windows are ignored | Unknown; peaks were not stored | high for the code, unknown for the effect |
| 8 | Smaller label errors | None of the verdicts | high |

## Words

- **Damping:** a torque that opposes speed. It stops a springy finger from ringing.
- **Helper:** the computer that reads the fingertip and sends commands every 0.25 or 1 ms.
- **FINGERS law / TASKS law:** the two force laws (`law` 0 and 1). Only the TASKS law asks the drive for damping.
- **Torque axis:** the part of the three phase currents that makes torque.
- **Zero:** the converter reading at no current, averaged once at start.
- **Point:** one percentage point of trials passed.

## Suspected bugs

### 1. A refused command is scored as a failed trial

**Where:** `loop.cpp:105` returns −12 if the drive refuses a command. `show.py:97` stops the run for −10, −11 and −14 only. `show.py:98` turns −12 into an ordinary error, and `show.py:112` scores it as a failure.

**What triggers it:** `extra.py:31` runs Revision E with `native=1`, which sends the mode `BM_IMPEDANCE`. `reve_adapter.c`, function `command`, accepts only stop, current and torque, and returns −1. Its README says impedance is refused.

**What it should do:** stop, as for −10. This is the same fault the page already lists as a "mistake worth keeping" for 20 kHz.

**Proof from the stored passes** (`extra.json`, runs "same settings"). Only the TASKS law sends this mode. With moteus's 10 mA settings, that law is used in three cells of 30:

| Revision E cell | law | damping "in helper", of 45 | damping "in drive", of 45 |
|---|---|---|---|
| tendon hold | TASKS | 45 | **0** |
| tendon squeeze | TASKS | 0 | 0 |
| tendon staircase, bare wall | TASKS | 7 | **0** |
| the other 27 cells | FINGERS | identical, unit by unit | identical, unit by unit |

**By hand:**

- Five objects: 45 lost of 3 × 7 × 45 = 945 trials is 4.8 points. The page shows 68 falling to 63.
- Bare wall: 7 lost of 3 × 3 × 45 = 405 is 1.7 points. The page shows 64 falling to 62.
- So the refusal explains the whole difference.

**What moves:** "both in drive" falls from +8.0 to about +3.3 on five objects, and from +7.9 to about +6.2 on the bare wall. That assumes Revision E's damping would do as well inside the drive as in the simulator. The sentence "moving it into the drive did not help Revision E" has no evidence behind it. The test `test_corrected_findings` currently locks the wrong rows in.

**Not affected:** every main row uses `native=0` for Revision E (`show.py:77`).

**Test proposal:** ask Revision E for a TASKS-law trial with `native=1`. The run must stop with −12, not return a score. Then read all stored blocks and list any cell with 0 of 45 where the same cell passes under another option.

### 2. "Damping in helper" is damping inside the drive, with no delay

**Where:** `loop.cpp:99` updates a speed estimate every drive period from the newest encoder word. With `native=0`, `loop.cpp:105` recomputes the torque from it every drive period. Line 101 does the same for the perfect source.

**What it should do:** if damping is in the helper, speed must be sampled at the helper's rate and arrive one command delay later. If it is in the drive, the drive's own code must do it.

**By hand, 1 ms loop:** real helper damping acts on speed about 1 ms old, plus half a 1 ms hold: 1.5 ms. The simulator's is about 0.05 ms old, plus half a period. At a 150 Hz ring, 1.5 ms is 360 × 150 × 0.0015 = 81 degrees late, so it hardly damps. The simulator's 0.075 ms is 4 degrees.

**What it affects:** Revision E's TASKS-law settings. At 0.25 ms these are 19 of 150 cells. At 1 ms they are 65 of 150, and 7 of 9 on the bare wall with 4.7 code of fast noise. [CLAIMS](../../CLAIMS.md) says delayed host damping was unstable in 92 of 98 cases, so these rows need a feature that the tested Revision E code refuses.

**Which way:** without it, Revision E would score lower, mostly at 1 ms. The one row where Revision E beat moteus at equal milliamps, −6.4 points, is in that group. If Revision E gains a damping mode, the rows may stand.

**Test proposal:** add a true helper-damping option that uses only sampled, delayed positions. Repeat the 1 ms bare-wall rows for all drives. Rename the present option "damping by the simulator".

### 3. Revision E's current readings are 33 µs too old

**Where:** `loop.cpp:108` builds the 75 readings from the 50 µs that end **at** the control event. The board description in `reve_adapter.c` (`sample_offset_s`) ends them 49 × 50 / 75 + 0.14 = 32.8 µs **after** the event. The full bench honours that (`runner.cpp:225-226`).

**By hand:** the new voltage starts 50 µs after the event.

| | middle of the readings | age when the voltage starts |
|---|---|---|
| Full bench | 8 µs after the event | 42 µs |
| Adapter's own setting, `age` = 1.5 − 49.5/75 = 0.84 of a period | | 42 µs |
| `loop.cpp` | 25 µs before the event | **75 µs** |

Add 25 µs for half a voltage period. At a 1,000 Hz current loop that is 24 degrees of lag in the bench and 36 degrees here.

**Which way:** it makes Revision E's current loop ring more. The published bench check fits: Revision E's current noise is 0.8 mA here against 0.4 mA in the bench on GL30. Slow noise below 100 Hz should hardly change. So this probably explains little of moteus's lead, but it does lean that way.

**Test proposal:** end the readings 32.8 µs after the event, as the bench does. The noise in the bench table should come closer. Then repeat the equal-milliamp rows.

### 4. The "same settings" were chosen on moteus

**Where:** `extra.py:30-31` takes the settings published for moteus at 10 mA slow noise and gives them to both drives. `tune.py:66-70` had picked those by running moteus's code on 15 units.

**Why it matters:** the page uses this run to say the lead "is real" and not search luck. New units remove luck about fingers. They do not remove a choice made to suit one drive.

**Hand count:** with damping by the simulator on both, moteus leads by 2.6 points, about 25 of 945 trials. The one-gram job alone gives 24: GL30 15 against 3, cable 28 against 24, tendon 26 against 18. So the "lead" is one job, mostly on one finger.

**Test proposal:** run the mirror image, with Revision E's 10 mA settings on both drives. If the lead changes sign, it belongs to the settings.

### 5. Slow noise also freezes into the zero

**Where:** `loop.cpp:90` averages Revision E's zero over 17 ms while the slow noise is running. moteus's own code averages 256 readings (`fw/bldc_servo.cc:57`, function `ISR_DoCalibrating`), which is 8.5 ms at 30 kHz. The comment "as moteus takes its own" is therefore wrong by two.

**What happens:** noise that wanders slowly does not average out in 8.5 ms. What is left becomes a fixed error for the whole trial. A real drive would suffer this too, so the physics is fair. The reported size is not: the page counts only the wandering part.

**By hand:** noise with corner f has a memory of τ = 1 / (2πf). The share of its power left in an average over time T is 2(τ/T)² × (T/τ − 1 + e^(−T/τ)).

| corner | moteus: power left, 8.5 ms | total error over the quoted value | Revision E, 17 ms |
|---|---|---|---|
| 10 Hz | 0.84 | × 1.36 | × 1.31 |
| 100 Hz | 0.30 | × 1.14 | × 1.08 |
| 1,000 Hz | 0.04 | × 1.02 | × 1.01 |

So 10 mA at 10 Hz is worth 10 × 1.36 / 1.14 = 12 mA at 100 Hz. Reading the page's 100 Hz row at 12 mA gives about 64 %. The 10 Hz row shows 65 %. At 6 mA the same sum gives 83 %, and the page shows 83 %. At 15 mA it does not fit: under 50 % expected, 54 % shown.

**What moves:** "slower noise hurts somewhat more" may be mostly this frozen zero, not the finger. The limit of "5 to 6.5 mA on the torque axis" is about 14 % higher once the frozen part is counted. The per-phase limit does not move, because a builder records the same quantity.

**Test proposal:** repeat the 10 Hz rows with the zero taken before the noise starts. If 10 Hz then matches 100 Hz, the frozen zero was the cause. The existing hand test cannot see it, because it uses the spread around the mean.

### 6. The equal-milliamp rows are not equal

**Where:** `report.py`, table `equal mA`. It pairs 2.1 code on moteus (21.1 mA) with 4.7 code on Revision E (22.9 mA).

**By hand, five objects, slow, 0.25 ms:** moteus goes from +2.5 points at 21 mA to −5 at 30 mA, about 0.85 point per mA. The 1.8 mA gap is worth about 1.5 points, so +2.5 becomes about +1. The 10 / 10 rows differ by only 0.2 mA and are fine.

**Test proposal:** run Revision E at 4.33 code, which is 21.1 mA.

### 7. Force spikes between the scoring windows are ignored

**Where:** `show.py:110-124`. The true peak force is measured, but only touch, fragile and squeeze use it. Gram, hold, wave and staircase look only at chosen windows.

**Hand example:** in the hold job the target is 1 N and only 0.9 to 1.7 s is judged. A 3 N spike at 0.5 s passes. In the staircase, a 0.5 N spike at 0.2 s, 100 times the 5 mN target, passes if the force is right from 0.355 s.

**What moves:** unknown. The stored files keep only pass and badness, so this cannot be checked without a rerun.

**Test proposal:** plant such a spike in a made-up force trace and confirm that the score passes it. Then store the peak for each trial and count.

### 8. Smaller points

- **"2 mN pad" at 0.25 ms is 4 mN per reading** (`show.py:77`: 2 / √0.25). The noise per unit of time is equal, which is fair. The label is not.
- **The "perfect source" is not perfect.** The page defines it as delivering exactly the current asked for. It has one period of delay, a 3 % torque error and a 200 or 1,000 Hz lag (`loop.cpp:101-103`, `tune.py:42`). 16 of its 60 settings use 200 Hz. That is one reason a drive can beat it: 44 against 39 in squeeze.
- **Late commands at 25 kHz ran at a 30 kHz control rate** (`extra.py:33`). Only 20 kHz got its own rate.
- **`report.py`, table `reference`, uses `abs()` on the limit.** A "below 6" would print as "6". No present row is affected.

## Hidden assumptions

1. **Slow and fast noise were never run together.** A noise setting is one kind or the other (`tune.py:14`, `extra.py`). The page expects a real c1 to have 14 to 48 mA per reading in total. By hand, 47 mA fast leaves 47 × 0.816 × √(1571 / 15000) = 12.5 mA on the torque axis. The slow limit of 6 to 8 mA is only 5 to 6.5 mA there. Fast noise alone already costs about 4 points of the 5 allowed. **So the real limit with both is probably lower. This is the most useful missing run.**
2. **The helper knows each finger's friction to about 10 %** (`show.py:56`). That means every finger was measured first. It is equal for all drives, so it lifts scores more than it changes the ranking.
3. **Revision E's 75 readings have independent noise**, 0.67 µs apart. That divides fast noise by √75 = 8.7. An amplifier of limited speed makes neighbours alike and the gain smaller. This favours Revision E.
4. **No switching or dead time in the cheap simulator**, as the page says. But it was compared with the full bench at 1 N only. The 4 % agreement is up to 32 mN there, while the staircase allows 5 mN at 5 mN. That step needs only 0.9 mA on the tendon finger, where dead time matters most. The force loop removes steady errors, but this region is unchecked. Revision E's adapter also declares zero dead time.
5. **Slow noise was never compared with the full bench.** `bridge.py` runs fast noise only.
6. **A force request is assumed to act when the drive's reply appears** (`delays.py`). The usual 132 µs of a stock c1 is taken as already inside the 250 µs.
7. **Bus voltage never sags, and there is no gear play.**

## What is right and checked

- **Current scale.** 3.3 / 4096 / (0.002 × 40) = 10.07 mA and 5 / 4096 / (0.005 × 50) = 4.88 mA per code. A wrong scale is now refused.
- **Gear side.** Force per ampere on GL30 = 0.0329 × 8 / 0.035 = 7.52 N/A. Damping divides by ratio squared in the drive and by ratio in the simulator. Both are correct.
- **Motor equations.** Signs of the cross terms, 2/3 scaling, magnet voltage and torque agree with `bm_api.h`. Voltage acts one period after it is computed, as intended.
- **Encoder offset.** Mounting angle cancels: pole pairs × (angle + mount) + offset gives the true electrical angle.
- **Time step.** For a plain spring the step in `loop.cpp:48-52` neither creates nor loses energy: its matrix has determinant (1 − s²/2)² + s²(1 − s²/4) = 1, with s = frequency × step. The stiffest joint, the cable at about 8,000 rad/s, has s = 0.13.
- **Fingertip.** The closed form for skin and object in series solves d = d1·F + skin·√F correctly.
- **Order of reading.** The helper sees the filtered pad and the motor encoder, never the true force or fingertip position.
- **Random numbers.** Phases, pad, slow noise and shared noise have separate streams. Consecutive seeds do not give shifted copies. Development, selection and final fingers are separate.
- **Statistics.** Whole fingers are resampled, not single jobs. The interval formula and the crossing point are correct. The pass rule was fixed first.
- **Drive library.** The frozen Revision E file is byte for byte the present build.

## What to change first

1. Withdraw the "both in drive" column and its sentence. Make −12 stop a run.
2. Add to the page that slow and fast noise were never combined.
3. Correct the 33 µs, then repeat the equal-milliamp rows.

**Experiment card.**

- **Question:** where does the tie end with both kinds of noise?
- **Why:** a real c1 has both, and the fingertip decision rests on this limit.
- **Method:** moteus at 0.25 ms, slow 4, 6 and 8 mA, each with 20 and 40 mA fast, new settings for each, 45 new units per finger, bugs 1 and 3 fixed.
- **Expected by hand:** noise powers add. At 6 mA slow and 40 mA fast the torque axis carries √(4.9² + 10.6²) = 11.7 mA, but the fast part does less harm per mA. We expect the tie to end near 4 to 6 mA.
- **Would change our minds:** still a tie at 8 mA slow with 40 mA fast.
- **Load:** heavy, a new search. **Priority:** high.
