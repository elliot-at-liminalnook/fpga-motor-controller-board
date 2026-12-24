# Repair 1: send the slow-down torque in a planned stop

**One line in `joint/host.py` is wrong, and by hand the repair looks safe for the single arm.** It still needs its first run. By hand the healthy stop drops from 62.9 mm to about 48 mm. **Do not copy the same line into the leg study.** There it would ask the ankle for at least 184 N.m, and the drive has about 74.

*Written 2026-12-23 by reading only. Nothing was run and no code was changed. Every project number is our simulation or a hand estimate. Paths start in `independent/commercial/`, unless they start with `docs/`.*

**Words.** *Healthy stop* or *planned stop:* the robot computer slows a working arm while the brake closes. *Slow-down torque:* inertia times deceleration, on top of holding the weight. *Beyond:* how much further a faulty run goes than the healthy stop. *Tick:* the moment every 2 ms when the robot computer sends an order.

Read first: F3 in [FIXLIST](../code-joint/FIXLIST.md) and [its review](../code-joint/FIXLIST-REVIEW.md), [prior-1](../guide/prior-1.md), bug 2 in [drives](../code-joint/drives.md) and [its review](../code-joint/drives-REVIEW.md), bug 3 in [predict](../code-joint/predict.md) and [its review](../code-joint/predict-REVIEW.md), bug 4 in [load](../code-joint/load.md) and [its review](../code-joint/load-REVIEW.md).

## 1. The fault

After a stop, `joint/host.py:40` lowers the ordered speed by 100 rad/s² but reports an acceleration of 0. Line 41 then sends torque for the weight only, so the arm must first run ahead of its order before the drive slows it.

**Sentences it affects** in `docs/independent-commercial/topics/VIRTUALJOINT.md`:

| Sentence or table | What is wrong |
|---|---|
| "In 699 of those the wrong motion stayed within 25 mm" | Measured against a stop that is too long. Up to 45 runs could cross the line (count from FIXLIST) |
| "295 of 320 runs stopped, but only 44 within 25 mm", and the 249 beside it | 44 and 249 wait. 295 stands |
| Every "Beyond a healthy stop" and "Within 25 mm" column | Too kind to a drive that lets go |
| Three joints: 39, 14 and 10 mm | The 39 rises. The other two are healthy joints that also got the wrong orders |
| Prediction: planned stop 58 / 65 / 71 mm, and "further than the planned stop" 24 / 32 / 44 mm | First too long, second too small |

**Not affected:** how far a frozen, crashed or silent joint moves in all. Those drives hear no slow-down order.

**It cuts both ways.** Where the drive still obeys after the fault, the fault run also gets the better order. There "beyond" may rise or fall.

## 2. Every copy and every caller

**Two copies of the line exist.** I searched all Python under `independent/commercial/` for the slow-down constant and for the halted plan.

| Place | What it does | Action |
|---|---|---|
| `joint/host.py:40` | The arm, one or more joints | Repair |
| `studies/wholeleg/rig.py:73` | `LegHost.orders()` replaces the arm's version completely | **Leave it, see section 4** |

**These use the arm's version and change with it:**

- `joint/core.py` and `joint/cases/play.py`, so all fault tables at both levels, the layer study, `joint/leg.py`, `joint/predict.py`, `joint/run.py` and `joint/cases/backups.py`.
- `studies/holdarm`, `reveinjoint`, `landcatch/on_joint.py`, `boardfirmware`, `benchday/rig.py`, `watchmore`, `fresh2`, and the films in `openstack/viewer`.

**HOLDARM was checked for a clash, and there is none.** Its handover freezes the ordered angle but keeps the torque (`hold.py:119`). A slow-down torque still running then would push the arm up. But the handover waits 180 ms (`wait_s`), and the longest slow-down lasts 6.25 / 100 = 63 ms.

**A second, smaller slip:** `host.py:27` compares two times without the 1e-9 s tolerance that line 31 has. `hold.py:111` repeats it. If rounding goes the wrong way, one order comes 2 ms late: 4.69 rad/s x 0.4 m x 2 ms = 3.75 mm. **It does happen, but seldom:** worked out in binary by hand, 14 of the 500 stops in test A that fall on a tick are heard late (list in section 3). Stops at 0.65, 0.70, 0.75 and 0.85 s are not among them, so no number in section 7 depends on it.

## 3. The tests to write first

### Test A: the order itself. No drive, no motor, a few milliseconds

Add to `tests/test_joint_core.py`, above `class Joined`:

```python
def halted(job, stop_t, end):
    """What the robot computer alone orders when a stop comes. No drive and no motor. The stop lies between two ticks, so rounding cannot decide when it is heard."""
    j = JOBS[job]; h = Host(j, [data.heavy()], [data.heavy()]); q = j.q0[0]; out = []
    for k in range(round(end / EVERY) + 1):
        t = k * EVERY; h.hear(t, stop_t if t >= stop_t else None, []); out += [c for _, _, c in h.orders(t, [SimpleNamespace(pos_rad=N * q)], [(t, q)]) if h.at is not None]
    return h, out


class HealthyStop(unittest.TestCase):
    def test_a_halt_sends_the_torque_that_slows_the_arm(self):
        """Seen: the speed order fell by 100 rad/s2 and the torque order knew nothing of it, so every healthy stop was too long. By hand: (0.18 + 5.688e-4 x 15^2) kg m2 x 100 rad/s2 = 30.80 N.m at the joint, against the motion, for 4.687 / 100 s = 46.9 ms: 24 orders, 2 ms apart. Then nothing."""
        for job, sign in (('lower', 1.), ('raise', -1.)):
            with self.subTest(job):
                h, out = halted(job, .7495, .9); self.assertAlmostEqual(h.at, .752, places=9)
                extra = [N * c['ff_nm'] - G * math.cos(c['joint_rad']) for c in out]; v = [c['joint_rad_s'] for c in out]
                self.assertEqual(sum(abs(x) > 1e-6 for x in extra), 24)
                for x in extra[:24]: self.assertAlmostEqual(x, sign * 30.80, delta=.31)
                for x in extra[24:]: self.assertAlmostEqual(x, 0., delta=1e-6)
                for a, b, x in zip(v, v[1:], extra[:22]): self.assertAlmostEqual((J + JR * N * N) * (b - a) / EVERY, x, delta=.01)      # torque and speed order must tell the same story. Only up to 44 ms: repair 3 may order "stop" from 45 ms on

    def test_an_arm_at_rest_gets_no_push(self):
        h, out = halted('hold', .7495, .9); self.assertTrue(out)
        for c in out: self.assertAlmostEqual(N * c['ff_nm'], G * math.cos(c['joint_rad']), delta=1e-6)

    def test_a_stop_on_a_tick_is_heard_on_the_next(self):
        """Without a tolerance the last binary digit may cost 2 ms, up to 3.75 mm at the hand. Clock as in core.py: whole numbers of 50 us steps, for the stop and for the hearing."""
        late = []
        for n in range(50, 550):
            h = Host(JOBS['lower'], [data.heavy()], [data.heavy()]); h.hear((40 * n + 40) * 50e-6, 40 * n * 50e-6, [])
            if h.told is None: late.append(n)
        self.assertEqual(late, [])
```

New imports in that file:

```python
from types import SimpleNamespace
from independent.commercial.joint.host import EVERY, Host
```

**By hand:**

1. The stop at 0.7495 s is known 2 ms later, at 0.7515 s. The next tick is **0.752 s**.
2. Plan at 0.752 s: u = (0.752 - 0.55) / 0.4 = 0.505. Speed = 30 x (0.505 x 0.495)² x 1 rad / 0.4 s = **4.687 rad/s**.
3. Slowing lasts 4.687 / 100 = 46.9 ms. Ticks at 0, 2, ... 46 ms make **24 orders**.
4. Rotor inertia: 5.332e-4 + 0.256e-4 + 0.1e-4 = 5.688e-4 kg m² (`joint/outside/data.py`). Times 15² = 0.1280 kg m² at the joint.
5. Total: 0.18 + 0.1280 = 0.3080 kg m². Times 100 rad/s² = **30.80 N.m** at the joint, or 30.80 / 15 = **2.053 N.m** at the motor.

| Quantity | Today | After the repair |
|---|---:|---:|
| Extra torque, job "lower" | 0 | +30.80 N.m, 24 times, then 0 |
| Extra torque, job "raise" | 0 | -30.80 N.m, 24 times, then 0 |
| Extra torque, arm at rest | 0 | 0 |
| Stops on a tick that are heard late, of 500 | 14, by hand | 0 |

- **The first test fails today,** because the count is 0 and not 24.
- **The test at rest passes today** and must go on passing. It guards against a push on a still arm.
- **The third test fails today.** The late ones should be n = 53, 61, 74, 90, 107, 123, 148, 181, 214, 247, 297, 363, 429, 495, which are stops at n x 2 ms, for example 0.594 s.

**How the 14 were found.** A computer stores 50 µs as H = 7378697629483821 and 2 ms as 64 x 4611686018427388, both in units of 2^-67 s. So 40 steps of 50 µs are 8 units more than the stored 2 ms. Times between 0.5 and 1 s are rounded to multiples of g = 2^14 units. A stop is then heard late when 248 x n, divided by g, leaves a rest above g/2 - 248 and up to g/2. Below 0.5 s, g halves with each halving of the time. Example n = 297: 248 x 297 = 73656, rest 8120, and 8192 - 248 = 7944, so it is late.

### Test B: the distance. One short simulation

`tests/test_joint_core.py` already plays this stop as `cls.stop`. Add to `class Whole`:

```python
    def test_a_planned_stop_by_hand(self):
        """Nominal arm, 4.69 rad/s. The plan alone takes 4.69 x 2.3 ms + 4.69^2 / 200 = 0.121 rad = 48 mm. The brake shortens that a little and the twist of the gear lengthens it. Without the slow-down torque it was 62.87 mm."""
        mm = score(self.stop)['moved_mm']; self.assertGreater(mm, 39.9); self.assertLess(mm, 54.9)
```

- **Today:** 62.87 mm (`joint/SPEC.md:71-73`), so it fails.
- **After:** about 48 mm, so it passes. The limits are 62.87 - 23 and 62.87 - 8.
- **After the first run,** store the true number in `SPEC.md`. Keep these hand limits. Do not narrow them around the result, because then the test would only repeat the program.

*Unchecked:* the test code was only read against the code it calls. Nobody has executed it.

## 4. The repair

### Copy 1: `joint/host.py`

**Line 40, old:**

```python
            else: q0, v0 = self.halt[i]; s = min(t - self.at, abs(v0) / SLOW); d = math.copysign(SLOW, v0); q, v, a = q0 + v0 * s - .5 * d * s * s, v0 - d * s, 0.
```

**Line 40, new:**

```python
            else: q0, v0 = self.halt[i]; s = min(t - self.at, abs(v0) / SLOW); d = math.copysign(SLOW, v0); q, v, a = q0 + v0 * s - .5 * d * s * s, v0 - d * s, -d if t - self.at < abs(v0) / SLOW else 0.
```

Line 41 already multiplies `a` by the inertia of arm and motor, so nothing else is needed. For an arm at rest, `0 < 0` is false and `a` stays 0.

**Line 27, old:**

```python
        if self.told is None and stop_t is not None and t >= stop_t + TOLD_S: self.told = t
```

**Line 27, new:**

```python
        if self.told is None and stop_t is not None and t >= stop_t + TOLD_S - 1e-9: self.told = t
```

**Play line 40 alone first, then add line 27.** Otherwise a jump of up to 3.75 mm from line 27 could be mistaken for the effect of the torque.

**Do not also switch on the drive's own `servo.inertia_feedforward`.** Then the torque would count twice (prior-1, finding 3).

### Copy 2: `studies/wholeleg/rig.py:73`. Do not land this

**Old, inside the loop:**

```python
x.append((q0 + v0 * s - .5 * d * s * s, v0 - d * s, 0.))
```

**The same change, for a scratch copy only:**

```python
x.append((q0 + v0 * s - .5 * d * s * s, v0 - d * s, -d if t - self.at < abs(v0) / SLOW else 0.))
```

**Why not:** here line 74 turns accelerations into torques with the whole body on the foot (`body.py`, `needed()`). Hip, knee and ankle would each be slowed at 100 rad/s². By hand, for the crouch:

1. Thigh and shin are together 0.7 m (`rig.py`, `LOWEST`), so the knee is 0.35 m above the ankle.
2. The shin's turning slows at 100 rad/s², so the knee is pushed at 0.35 x 100 = 35 m/s².
3. At least 15 kg moves with the knee. The leg's own numbers are 14.8 kg above the hip and 3.1 kg of thigh, 17.9 kg together (`docs/independent-commercial/topics/WHOLELEG.md:28-29`). With those, step 4 gives 219 N.m.
4. Ankle torque: 15 x 35 x 0.35 = **184 N.m or more**.
5. The drive's limit: 60 A x 0.0817 N.m/A x 15 = **74 N.m**.
6. The foot tips first: 21.8 kg x 9.81 x 0.12 m of toe = **26 N.m**.

So the leg's fault is different: **its slow-down itself cannot be done.** The missing torque hides that today. The cure is a gentler stop in which all three joints slow together along one path. See the card at the end. *Confidence: high for the direction, medium for the size (hand sum).*

**How much it matters today: little in the crouch.** The ankle's top speed there is 1.875 x 0.3 rad / 0.8 s = 0.70 rad/s, so its slow-down lasts 7 ms, four orders, and covers 0.70² / 200 = 2.5 mrad. The impossible torque would be a short spike, not a long push.

**Not covered here: the swing.** With the foot in the air the knee reaches 1.875 x 0.5 / 0.2 s = 4.7 rad/s, and the body does not hang on that sum. There the missing torque may matter as it does for the arm. Nobody has worked it out, so copy 2 stays untouched until the card is done.

## 5. Stored results, hashes and locks

**Copy before you overwrite.** Git lists `independent/commercial/joint/` as untracked. An overwritten result is gone for good. Copy the old tables to `joint/cases/results/superseded/` with the prefix `before-slowdown-`, as the older `first-` files were kept.

| What | What happens | How to handle it |
|---|---|---|
| `joint/predictions/first-heavy-joint.json` | Its checksum still holds. `predict check` will list `joint/host.py` as changed | **Never edit it.** Say on the page that two of its ten readings were made with the faulty order. Make a new file under a new name (F21) |
| `joint/results/prediction-replay.json` | `predict replay` overwrites it. "Every digit was the same" becomes false | Keep the old file. Replace the test by the stricter one below |
| `level1-`, `believed-`, `fastest-`, `level0-confirmation`, `layers-moving-selection` | Yardstick of every row changes | Full rerun. `report.patch` refuses, and it should |
| `levels-confirmation`, `joint/results/leg.json`, `backups.json` | Made from the runs above or from planned stops | Make again |
| `layers-selection` (three machines) | Today's program cannot make it again | Mark as old, take it off the page |
| `joint/SPEC.md:71-73` and `:95` | 62.87 mm and four "beyond" values are old | New values from `run steps` and four `run one` calls |
| `studies/wholeleg/results/*.json` | They store the checksum of `joint/host.py`, but the leg never runs line 40. It does inherit line 27, which could shift a stop that falls exactly on a tick by 2 ms | No rerun for line 40. For line 27, `test_a_stored_run_comes_out_the_same` replays one leg. `test_the_results_belong_to_these_files` asks for the words "older files of the joint" on WHOLELEG.md, which I did not find there. Without them this test turns red. Add one line only, shared with [win 14](../guide/apply/win-14.md) (edit Q), [win 5](../guide/apply/win-05.md) and [win 15](../guide/apply/win-15.md): "**Today's joint, file for file.** These runs were made with older files of the joint. Since then `host.py` was repaired for the arm's planned stop. The leg has its own stop orders." Whoever lands next extends it |
| `studies/benchday` | Its healthy joints read 64 and 65 mm, "inside" the locked 58 to 71. About 50 mm would be "OUTSIDE" | Point its judge at the new prediction. Never widen the locked range |
| `studies/reveinjoint` | Rows are filed under a checksum of the joint. Its replay test uses a frozen copy, or skips | Keep, with a note, until rerun |
| The films, `openstack/viewer/recordings` | `test_viewer.py:375-388` compares seven films with fault rows of `level1-confirmation.json`, "beyond a healthy stop" to 0.01 mm, and `:356-370` their place among 16 machines. **A new table with old films is a red test** | Film again in the same step as the big table: `viewer film`, about 6 s a run, then `viewer page`. Film 11 also needs `viewer neighbours` |
| `holdarm`, `landcatch/on_joint`, `boardfirmware/injoint`, `watchmore`, `fresh2` | Yardstick or healthy stop is old. USEIT.md line 3 says "it gets 63 mm further" | Note on each page. Rerun only what a page still quotes |

**The stricter replay test.** In `tests/test_joint_all.py`, `test_numbers_in_the_text`, the old text is:

```python
        z = get('results/prediction-replay.json'); self.assertEqual((z['prediction'], [r['same'] for r in z['rows']]), (json.loads(predict.FILE.read_text())['checksum'], [True] * 3)); has('three of the 40 machines')
```

New text:

```python
        z = get('results/prediction-replay.json'); self.assertEqual((z['prediction'], [r['machine'] for r in z['rows']]), (json.loads(predict.FILE.read_text())['checksum'], [100, 101, 102])); has('three of the 40 machines')
        for r in z['rows']:      # host.py was repaired after the prediction: exactly the planned stop and the distance beyond it may move, by the same amount and by what the hand sum allows
            self.assertEqual(set(r['changed']), {'planned_stop_mm', 'frozen_beyond_mm'}, r['machine']); (a, b), (c, e) = r['changed']['planned_stop_mm'], r['changed']['frozen_beyond_mm']; self.assertTrue(8 <= a - b <= 23, (r['machine'], a - b)); self.assertAlmostEqual(e - c, a - b, delta=1e-6)
```

**Why this does not weaken the check:** all other readings must still match digit for digit. The two that move are tied together, because beyond = frozen distance - planned stop. Machine 101 shows it: 108.23 - 68.89 = 39.34 mm, as stored. **If anything else moves, the repair did more than it should.**

**The 8 to 23 mm come from the nominal arm.** Machines 100 to 102 differ in friction, stiffness and rotor, and their old stops were 68.6, 68.9 and 64.8 mm. If one falls just outside while everything else matches, look at that machine by hand before calling the repair wrong.

**Sentence for the page,** VIRTUALJOINT.md:279. Old: `So we played three of the 40 machines again with today's programs. [Every digit was the same](../../../independent/commercial/joint/results/prediction-replay.json).` New: `So we played three of the 40 machines again after repairing the robot computer's stop orders. [Only the planned stop and the distance beyond it moved](../../../independent/commercial/joint/results/prediction-replay.json).` The words "three of the 40 machines" must stay, because the test looks for them.

### Three live tests that could turn red

These play a run and compare it with a fixed limit. Today's value is not stored, so only a run can tell.

| Test | Limit | Why it is at risk |
|---|---|---|
| `test_joint_repairs.py:23`, battery lost | wrong motion under 40 mm | Measured against a planned stop, so it may rise by 8 to 23 mm. The drive still runs on the falling arm's energy, so the fault run changes too |
| `test_joint_cases.py:116`, frozen program | beyond a healthy stop 5 to 80 mm | Rises by about 15 mm. The nominal arm goes from 40 to 55, so there should be room |
| `test_joint_core.py:32-34`, half the step | healthy stop equal within 0.1 mm | The torque now jumps by 30.8 N.m at the stop. Ringing is harder to step through |

If the first one fails, do not simply raise the 40. Work out the new value by hand, write down why it moved, and say so in the test.

### Landing together with other changes

- **Edit texts do not collide.** Wins 7, 14 and 15 change lines 6, 25, 34, 38, 39 and 43 of `host.py`. Repair 3 changes 6, 34 to 35 and 42. We change 27 and 40. Wins 5 and 16 do not touch the file.
- **The replay does collide with [win 7](../guide/apply/win-07.md).** It lets every run start a little differently, so all readings move and the stricter test fails. Win 7 advises landing with this repair and rerunning once. **Do it in two steps:** line 40 and line 27 first, then `predict replay`, and keep that result file. Only then win 7. Do not replay into the same file again.
- **[Repair 3](03-planted-and-still-on.md) orders "stop" 45 ms after the halt.** The slow-down lasts 47 ms here and 63 ms at top speed. The brake holds from 28 ms, so this should do no harm. Test A leaves out the last pair of orders for this reason.
- **[Win 5](../guide/apply/win-05.md) brings an arm of about 0.70 kg m².** With this repair its stop asks for 82 A (section 8), over the 60 A limit. Give that arm a gentler slow-down in the same change.

## 6. What to rerun

**Light, in this order. Stop if a number is far from section 7.**

| Step | Runs | Estimate |
|---|---:|---|
| Test A | none | seconds |
| Nominal arm at 0.75 s: old, line 40 alone, both lines | 3 | about 4 s |
| The same at 0.65 and 0.85 s | 4 | about 5 s |
| `run steps`, three step sizes | 6 | under 1 minute |
| Machines 11 and 14 at their stored moments, old and new | 4 | about 5 s |
| `predict replay 100 101 102` | 18 | about 25 s |
| `joint/leg.py` | 21 | 80 s stored |

Basis: level 1 needs about 1 s for a simulated second (`SPEC.md:87`), and "lower" lasts 1.15 s.

**Heavy, only after repairs 1 to 3 of the list have landed.** Otherwise the same tables are played again for F4 to F7.

| Table | Stored time |
|---|---:|
| All faults, 16 machines | 862 s, later 950 s with its repair |
| Top speed list | 904 s |
| Believed-faults list | 423 s |
| Level 0 | 2,471 s |
| Layers, 7 moving machines | 1,380 s |
| **Sum, with 950 s for the first** | **6,128 s = 1.7 hours** |

This agrees with "two hours or more" in `joint/run.py`. A new prediction adds a few minutes (40 machines x 6 runs of about 1.15 s, four at a time).

## 7. Expected by hand, and what would change our minds

| Planned stop, nominal arm, "lower" | Today | Expected | Basis |
|---|---:|---:|---|
| 0.65 s, 2.7 rad/s, speeding up | 34.2 mm | 17 to 23 mm | Plan 17.1 mm, gear twist up to 6 mm |
| **0.75 s, 4.7 rad/s** | **62.9 mm** | **48 mm, accept 40 to 55** | prior-1, with twist |
| 0.85 s, 2.6 rad/s, slowing down | 28.1 mm | 15 to 19 mm | Plan 15.5 mm, gear twist up to 3 mm |

- **How the two side rows were made:** speed x 2.3 ms + speed² / 200, times 0.4 m. Twist is the change of gear torque / 1,614 N.m/rad. Ringing and friction are left out, so allow 4 mm either way.
- **At 0.85 s today's code is worse than "missing".** The normal plan was already sending slow-down torque, and the stop takes it away.
- **Current at 0.75 s:** (17.3 + 30.8) / 15 / 0.0817 = **39 A**. Gear friction of about 2.7 N.m helps, which gives 37 A. The limit is 60 A.
- **Frozen joint at 0.75 s:** still moves 102.9 mm. "Beyond" goes from 40.0 to about 55 mm.
- **Top speed, 6.25 rad/s:** the healthy stop shortens by about 16 to 19 mm. Before the brake grips 8.4 mm, under the brake (4.93² - 3.68²) / 580 = 18.6 mrad = 7.4 mm, and a little twist.
- **Three joints:** the false alarm "joint moves faster than ordered" on the healthy joints should vanish from `leg.json`.

**What would change our minds:**

| Result | Meaning |
|---|---|
| Less than 3 mm shorter | Our explanation is wrong. The old distances may stay, with a note |
| More than 23 mm shorter, or over 45 A | A mistake in the sum or the model. Stop and look |
| A frozen or silent joint moves differently | The repair touched something else. Do not land it |
| The false alarm stays | The board's speed limit is too tight for a healthy stop. That is a design question |

**Our advice to buy drives and add stop boards does not hang on this.** It rests on runs that stopped, not on millimetres beyond. What can change is **how much space and padding a stop needs**: fewer runs will count as "within 25 mm". The advice would need another look only if the drive could not deliver the torque, or if the boards braked healthy joints in a planned stop.

## 8. What stays unproven

- **The real distance.** Gear stiffness, friction and rotor inertia are estimates. Only a bench can settle them.
- **A heavier arm.** The order uses the nominal inertia. With 0.705 instead of 0.18 kg m², slowing plus weight needs (0.833 x 100 + 17.3) / 15 / 0.0817 = 82 A. That is over the limit, so the slow-down of 100 rad/s² must then come down.
- **A load that the robot computer does not know,** such as something picked up. Then the torque is wrong again.
- **Ringing.** A sudden torque step can shake a springy gear. The hand sum leaves that out.
- **The healthy stop as a yardstick.** Its starting moment and place are wrong in other ways (F4). See [repair 2](02-yardstick.md).
- **The leg.** Its planned stop has never been checked against what its motors and foot can do.

### Experiment card: a stop the leg can do

- **Question:** which common slow-down can the leg follow within 60 A and without lifting heel or toe?
- **Why it matters:** WHOLELEG measures falls against a planned stop that no drive could follow exactly.
- **Method:** first without simulation, print `needed()` for the crouch at its fastest moment, for slow-downs of 5 to 100 rad/s². Then slow the three joints along one shared path and play one healthy leg.
- **Expected by hand:** at 100 rad/s² the ankle needs over 184 N.m, against 74 from the drive and 26 from the foot. The foot alone allows about 26 / 2.19 = 12 rad/s² with 17.9 kg, less what balance already uses. Do the swing as well: there the knee slows for 47 ms in the air.
- **Would change our minds:** under 26 N.m at 100 rad/s². Then copy 2 may take the same line.
- **Load:** light. **Priority:** medium, after the arm.

## How this was checked

- **Read in full:** `host.py`, `core.py`, `drives.py`, `load.py`, `leg.py`, `predict.py`, `run.py`, `cases/play.py`, `cases/work.py`, `outside/data.py`, `studies/wholeleg/rig.py`.
- **Read in part:** `cases/scoring.py`, `cases/report.py`, `studies/holdarm/hold.py`, `studies/wholeleg/body.py` and `study.py`, and the tests named above.
- **Taken from the reports, not recounted:** the 45 runs near the 25 mm line.
- **Not possible without running:** the tests, and whether any test is already red today.

## Checked by a second reader

*2026-12-23, again by reading only.*

**Held up**

- All four old texts are in their files, letter for letter and once each: `host.py:27` and `:40`, `rig.py:73`, and the replay line in `test_joint_all.py`.
- The sign is right. Lowering gives a negative speed, so `-d` is +100 rad/s² and the torque lifts. Raising gives the opposite.
- Test A traced line by line: heard at 0.752 s, 24 orders from 0 to 46 ms, 30.80 N.m. It fails today and passes afterwards.
- There are only two copies of the slow-down. `benchday/rig.py` also has a stand-in for the robot computer, but it orders no planned stop. Its "stop" reading uses the arm's own version.
- The 48 mm was summed a second way, with motor and arm as two masses that ring on the gear. That gives about 46 mm, inside the 40 to 55 mm of test B.
- The repair removes the fault and does not hide it: speed order and torque order now describe the same motion. For the leg it would only move the fault, so leaving copy 2 alone is right.

**Was wrong or missing, now corrected above**

| What | Correction |
|---|---|
| "Whether that ever happens needs a run" (line 27) | Worked out by hand: 14 of 500, so the third test does fail today |
| Test A would have broken when repair 3 lands | Speed is now compared only up to 44 ms |
| The films were listed as "note on the page" | A new big table with old films is a red test. Film again in the same step |
| Clash with win 7 was not mentioned | Two steps, replay in between |
| Three live tests with fixed limits were not mentioned | New table in section 5 |
| Leg mass was called a guess | The page gives 17.9 kg above the knee, so 219 N.m |
| The leg section covered the crouch only | Duration added, swing named as open |
| The page sentence had no old text | Added, with the words a test looks for |
| Four pages each proposed their own "older files" line | One shared line |

**Still needs a run**

1. Tests A and B, and the list of 14.
2. The nominal stop with line 40 alone: 40 to 55 mm, under 45 A.
3. The three live tests at risk.
4. The replay of machines 100 to 102, before win 7 goes in.
