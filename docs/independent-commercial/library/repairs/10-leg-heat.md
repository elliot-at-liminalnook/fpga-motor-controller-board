# Repair 8: leg heat counts only part of the motor current

**The fault is real, and it is in three files that need a repair. The repair reads a number the motor model already keeps. The advice "brake the knee, cut the supply about a second later" probably survives, but "one second is short" does not: by hand the unseen current can reach about 120 A, and the motor's published pulse then covers only about 0.7 to 1.3 s.**

- Written 2026-12-23, corrected the same evening by a second reader ([what changed](#checked-by-a-second-reader)). Reading and hand sums only. **No code was changed and nothing was run.** Every "expected" number below is an estimate.
- All project numbers are our simulation. Nothing was measured on hardware.
- Paths are relative to `independent/commercial/`. `S/` means `studies/`.
- Read for this: [FIXLIST](../code-studies/FIXLIST.md) and its [review](../code-studies/FIXLIST-REVIEW.md), [wholeleg](../code-studies/wholeleg.md) and its [review](../code-studies/wholeleg-REVIEW.md), [faults](../code-joint/faults.md) item 3, and the code itself.

## 1. The fault

Motor current has a torque part (**q**) and a part that only makes heat (**d**); `S/wholeleg/study.py`, `S/wholeleg/page.py` and `joint/cases/backups.py` square the q part alone. When a broken output stage holds a fixed voltage, the rotor swings into line with it like a stepper motor, so nearly all the current moves into the part nobody counts.

| Published sentence | Where | State |
|---|---|---|
| "with up to 33 A" | `topics/WHOLELEG.md`, third bullet | Wrong: torque part only |
| "None of these 12 legs passed 40 A", "For one second either is short" | same page, "What the branch cut is for" | First is wrong, second is not shown |
| Columns "current" and "heat, W" (42 W at worst) | same page, `current` table | Too low. By hand the heat is 20 times higher or more |
| "with about 27 A" | `topics/VIRTUALJOINT.md:214` | Wrong: about 76 A by hand |

Not affected: falls, "stood" and "rocked", distances. None of them uses these numbers.

### Every place that uses the torque part

| Place | What it does | Action |
|---|---|---|
| `S/wholeleg/study.py:49-50` | `amps_before_cut`, `amps_end`, `heat_j` | Repair |
| `S/wholeleg/page.py:49` | Heat from `amps_end`, with one nominal resistance (26.4 mΩ) for all legs. The page text says 24 mΩ | Repair |
| `joint/cases/backups.py:24` | `late_a` | Repair |
| `S/wholeleg/left_on.py:24,29` | `knee_a`, `knee_heat_w` | Repair for safety. All 24 stored values are 0, because the branch had already tripped. **No rerun needed** |
| `joint/outside/boards.py:135` | The board subtracts 1.5·R·iq² of each drive when it looks for a stuck clamp | **Leave.** This is a rule of the board, not a heat claim. Changing it changes when the board stops |
| `S/legratio/ease.py:59`, `S/starter/play.py:133` | Heat of a healthy, controlled motor | Leave. The drive holds the d part near zero there. I did not check how near |
| `S/faults/matrix.py:59` | Already uses iq² + id² | Right pattern |
| `build/reveinjoint/frozen-*` | Frozen copies | Do not edit |

**When the voltage stands still.** The planted wrong voltage first turns with the rotor, and then its current does make torque. It stands still only after the drive's program says "off" and the output stage ignores that (`joint/image/shim/doors.h:7-10`, `joint/cases/level1.py`, `keep_on`). So a wrong voltage alone does not show this fault. All three faults of the case are needed.

**A second small error goes away too.** `heat_j` multiplies each sample by 1 ms. With the recorder on (`tape=True`) samples come every 0.25 ms, so the sum would be four times too high. The stored tables were made with it off.

## 2. The tests to write first

Tests A and B go into `tests/test_wholeleg.py`, class `Stops`. Test C goes into `tests/test_joint_all.py`.

### Test A: must fail today

I use a wrong voltage of 0.15 of full, not the list's 0.2. The joint test `test_only_the_supply_cut_ends_this_push` already checks total power at 0.15 against the same hand formula, within 10%. And 0.2 comes close to the board's clamp rule.

```python
    def test_the_whole_current_makes_the_heat(self):
        """Seen: only the torque-making part was squared. A deaf stage holds its voltage still, the rotor swings into line with it, and most of the current makes no torque. By hand: volts left after the dead time, over winding and path."""
        def go(r): r.choose('never cut'); [r.strike(Fault('x', .12, 'drive', k, joint=1, value=v)) for k, v in (('wrong_volts', .15), ('stage_ignores_off', 1.), ('reset_broken', 0.))]
        with R.Rig(R.JOBS['stand'], R.machines(), h=1e-4, tape=False) as g:
            while g.t < .12 - 1e-9: g.step()
            x = S.child(g, go, .55); m = g.m[1]['joint']['motor']
        volts = 37.6; left = .15 * .95 * volts / math.sqrt(3) - 4 / math.pi * 875e-9 * 20e3 * volts; amps = left / (m['r_ohm'] + m['path_ohm']); watts = 1.5 * m['r_ohm'] * amps ** 2
        self.assertEqual(x['gates'][1], 1.); self.assertAlmostEqual(x['amps_end'][1] / amps, 1., delta=.1); self.assertAlmostEqual(x['heat_j'][1] / (.43 * watts), 1., delta=.15)
```

**By hand** (nominal machine, winding at 50 °C):

1. Branch: 37.8 V − 0.03 Ω × about 7 A = 37.6 V.
2. Wrong voltage: 0.15 × 0.95 × 37.6 / 1.732 = 3.09 V.
3. Dead time (both transistors off for 875 ns, 20,000 times a second): 4/π × 875 ns × 20 kHz × 37.6 V = 0.84 V. Left: 2.26 V.
4. Resistance: winding 0.024 × (1 + 0.00393 × 25) = 0.02636 Ω, plus path 0.0031 Ω = 0.02946 Ω.
5. **Current: 2.26 / 0.02946 = 76.5 A. Winding heat: 1.5 × 0.02636 × 76.5² = 231 W.** Over 0.43 s: 99 J.

| Value | Today, by hand | After the repair |
|---|---:|---:|
| `amps_end[1]` | about 10 to 35 A | **76 A** (test allows 69 to 84) |
| `heat_j[1]` | about 2 to 21 J | **99 J** (test allows 85 to 114) |

- **Why 10 to 35 A today:** holding this knee takes roughly 27 N·m / 15 / 0.0817 N·m/A = 22 A, and the brake takes over part of it. The stored knees show 3 to 33 A over all jobs, and 14 to 17 A on the four legs that do this test's job, "stand". Anything up to 68 A fails the test, so the exact value does not matter.
- **Why the wider limit on heat:** the first milliseconds, while the rotor swings, are not in the hand sum.
- Cost: 0.55 s of one leg. At the page's "about 6 s of processor time for each simulated second", 3 to 4 s.

### Test B: the turned rotor, a check of the motor model

This one tests the explanation, not the study. **It should pass before and after the repair.** If it fails, stop: the mechanism on this page is then wrong.

```python
    def test_a_voltage_that_stands_still_pulls_the_rotor_round(self):
        """One drive, link held, no brake. After "off" the rotor turns a quarter of an electrical turn, 90 / 20 = 4.5 degrees, and the torque part of the current is nearly gone while the winding goes on burning."""
        j = data.heavy(); d = level1.image(j); m = j['joint']['motor']; h = 5e-5; x = DriveIn(q=0., qd=0., branch_v=37.8); iq = []
        try:
            d.place(0., 0.)
            for k in range(4000):
                if k % 40 == 0 and k < 1000: d.command(k * h, dict(mode='position', pos_rad=0.))
                if k == 1000: was = d.truth()['rotor_rad']; d.inject('wrong_volts', True, .15); d.inject('stage_ignores_off', True, 1.)
                if k == 1010: d.command(k * h, dict(mode='stop'))
                if k == 3000: a = d.energy()['copper']
                d.advance((k + 1) * h, x)
                if k >= 3000: iq.append(d.truth()['iq_a'])
            heat = (d.energy()['copper'] - a) / .05; turned = d.truth()['rotor_rad'] - was; on = d.truth()['gates']
        finally: d.close()
        volts = 37.7; left = .15 * .95 * volts / math.sqrt(3) - 4 / math.pi * 875e-9 * 20e3 * volts; hand = 1.5 * m['r_ohm'] * (left / (m['r_ohm'] + m['path_ohm'])) ** 2
        self.assertEqual(on, 1.); self.assertAlmostEqual(heat / hand, 1., delta=.1); self.assertAlmostEqual(abs(turned), math.pi / 2 / 20, delta=.02); self.assertLess(1.5 * m['r_ohm'] * np.mean(np.square(iq)), .05 * heat)
```

New imports for the test file: `from independent.commercial.joint.cases import level1` and `DriveIn` next to `Fault`.

- **Heat by hand:** left = 3.10 − 0.84 = 2.26 V, 76.8 A, **233 W**.
- **Turn by hand:** 90° / 20 pole pairs = 4.5° = 0.0785 rad at the motor.
- **Old sum by hand:** gear friction and a little gear twist need at most about 0.1 N·m at the motor, so 1.5 A. 1.5 × 0.02636 × 1.5² = **0.09 W**, against 233 W. This is the "near zero" the fix list asks for.
- **Why it has settled by 100 ms:** the magnet acts as a spring of 0.0817 × 77 × 20 = 126 N·m/rad on 5.7e-4 kg·m², a period of about 13 ms. The winding damps it with Kt²/(1.5 R) = 0.15 N·m·s/rad, so the swing fades with about 7.5 ms.
- **Not checked without a run:** that the drive is ready 50 ms after power-up in this bare set-up. `tests/test_joint_image.py:100` sends orders the same way.

### Test C: the joint's own row

Tests A and B never look at `joint/cases/backups.py`. One line in `tests/test_joint_all.py`, at the end of `test_numbers_in_the_text`, covers it. It reads the stored file and runs nothing.

```python
        self.assertAlmostEqual(b['supply cut', True]['late_a'] / 76.5, 1., delta=.1)      # by hand: 2.26 V left after the dead time, over 0.0295 ohm. The torque part alone gave 27 A
```

Today: 27.1 / 76.5 = 0.35, so it fails. After the repair and the rerun of `backups`: about 1. If F8 of the joint list renames the row, this line follows the row without both cuts.

## 3. The repair

**Idea:** the motor model already books winding loss from both parts, at every solver step (`bench/plant.hpp:141` and `:275`). It comes out as `copper` in `joint/drives.py`, `energy()`. Take the difference between two moments. No model file is touched, so no motion changes.

### `joint/cases/backups.py`: the one shared formula

It stands here because `report.py` and `predict.py` leave this file out of their fingerprints.

Old, line 6:
```python
import json, time
```
New:
```python
import json, math, time
import numpy as np
```

Old, in `one()`:
```python
    r = play.run(work.JOBS['lower'], [m], drive=level1.image, faults=[Fault(k, AT, p, k, value=v) for p, k, v in faults + (away if taken else [])], stop_at=AT if asked else None, end=AT + .45); T = r.trace; z = scoring.score(r, t0=AT); k = T['t'] > AT; late = (T['t'] > AT + .2) & (T['t'] < AT + .4)
```
New:
```python
    with Warm(work.JOBS['lower'], [m], drive=level1.image, faults=[Fault(k, AT, p, k, value=v) for p, k, v in faults + (away if taken else [])], stop_at=AT if asked else None) as g: r = g.run(AT + .45)
    T = r.trace; z = scoring.score(r, t0=AT); k = T['t'] > AT; late_w, late_a = winding(T, 0, AT + .2, AT + .4, m['joint']['motor']['r_ohm'])
```

Old, in the `return` of `one()`:
```python
late_a=float((T['j0.iq_a'][late] ** 2).mean() ** .5),
```
New:
```python
late_a=late_a, late_w=late_w,
```

New, above `def one`:
```python
class Warm(play.Rig):
    """play.Rig that also keeps what each winding has turned into heat, J since the start."""
    def row(self): return {**super().row(), **{f'j{i}.copper': d.energy()['copper'] for i, d in enumerate(self.drives)}}


def winding(T, joint, a, b, ohm):
    """Mean heat in one motor's winding between two moments, W, and the steady current that makes it, A. From the plant's own account, which has both parts of the current: the one that makes torque and the one that does not.
    ohm: the winding at the start. The model's winding warms up, so the current reads a little high in a long run."""
    c = T[f'j{joint}.copper']; w = max(0., float(np.interp(b, T['t'], c) - np.interp(a, T['t'], c))) / (b - a); return w, math.sqrt(w / (1.5 * ohm))
```

### `S/wholeleg/rig.py`

Old:
```python
    def row(self): return {**super().row(), **self.link.truth()}
```
New:
```python
    def row(self): return {**super().row(), **self.link.truth(), **{f'j{i}.copper': d.energy()['copper'] for i, d in enumerate(self.drives)}}
```

### `S/wholeleg/study.py`

1. Import. Old: `from ...joint.cases import CASES, play`. New: the same line, then `from ...joint.cases.backups import winding`.

2. In `child()`. Old:
```python
os.close(r); t0 = rig.t; out = dict(error=None)
```
New:
```python
os.close(r); t0 = rig.t; spent = [d.energy()['copper'] for d in rig.drives]; out = dict(error=None)
```

3. Line 49. Old:
```python
ohm = [m['joint']['motor']['r_ohm'] for m in rig.m]; c = 1e3
```
New:
```python
ohm = [m['joint']['motor']['r_ohm'] for m in rig.m]; hot = lambda a, b: [winding(T, i, a, b, ohm[i]) if rig.t >= b - 1e-9 else (None, None) for i in range(3)]; last = hot(rig.t - .25, rig.t); c = 1e3
```

4. Line 50. Old:
```python
amps_before_cut=amps(t0 + .5, t0 + .95), amps_end=amps(rig.t - .25, rig.t), heat_j=[1.5 * r * float((x[k] ** 2).sum() * 1e-3) for r, x in zip(ohm, iq)],
```
New:
```python
amps_before_cut=[a for _, a in hot(t0 + .5, t0 + .95)], amps_end=[a for _, a in last], watts_end=[w for w, _ in last], torque_a_before_cut=amps(t0 + .5, t0 + .95), torque_a_end=amps(rig.t - .25, rig.t), heat_j=[d.energy()['copper'] - x for d, x in zip(rig.drives, spent)],
```

5. In `score()`. Old:
```python
amps_before_cut=x['amps_before_cut'], amps_end=x['amps_end'], heat_j=x['heat_j'],
```
New:
```python
**{n: x[n] for n in ('amps_before_cut', 'amps_end', 'watts_end', 'torque_a_before_cut', 'torque_a_end', 'heat_j')},
```

The old numbers stay under honest names, `torque_a_...`. That gives the check in section 4.

### `S/wholeleg/page.py`, line 49 and the heading above it

| Old | New |
|---|---|
| `'Never cut: legs over 40 A', 'Never cut: heat, W'` | `'Never cut: legs over 40 A', 'Never cut: legs over 80 A', 'Never cut: heat, W'` |
| `sum(v is not None and v > 40 for v in n), mid(1.5 * R.data.heavy()['joint']['motor']['r_ohm'] * v * v for v in n if v is not None)` | `*(sum(v is not None and v > top for v in n) for top in (40, 80)), mid(a('never cut', 'watts_end'))` |

### `S/wholeleg/left_on.py`

1. Import: add `from ...joint.cases.backups import winding`.
2. Old: `sq = [0.] * 3; w = n = 0.; err = None`. New: `w = n = 0.; err = None`.
3. Delete the line `for i, d in enumerate(g.drives): sq[i] += d.truth()['iq_a'] ** 2`.
4. Old: `r = g.m[1]['joint']['motor']['r_ohm']`. New: `r = g.m[1]['joint']['motor']['r_ohm']; till = min(g.t, t0 + READ[1]); heat, amps = winding(T, 1, t0 + READ[0], till, r) if n else (None, None)`.
5. Old: `knee_a=math.sqrt(sq[1] / n) if n else None, knee_heat_w=1.5 * sq[1] / n * r if n else None`. New: `knee_a=amps, knee_heat_w=heat`.

**Limit of the new lines.** They need a drive whose `energy()` has `copper`. Both levels of the bought drive have it (`joint/drives.py:78`, `joint/image/chip.py:108`). The base class returns an empty list of accounts (`joint/parts.py:54`), so another drive without them stops with a `KeyError`. That is better than a silent zero.

### Sentences to change after the run

- **WHOLELEG, "with up to 33 A":** give both numbers. The whole current heats the winding, and the torque part is what pushes against the brake. The old number stays right for the push.
- **WHOLELEG, under the table:** "The current is the torque-making part ... 1.5 × I² × 24 mΩ" becomes "The current is the whole current, worked out from the heat the motor model books in the winding."
- **WHOLELEG, "None of these 12 legs passed 40 A ... either is short":** delete now, before any run. Say that the wait's heat is open.
- **VIRTUALJOINT line 214, "with about 27 A. That needs":** "with about 76 A in its winding, of which about 27 A makes torque. That needs", with the numbers of the new run. `tests/test_joint_all.py:31` looks for "with about N A", N being the stored `late_a`. So page and file must change together.
- **Three library pages repeat the old numbers:** `switch/SECOND-1.md:30` (33 A), `switch/SECOND-2.md:37-38` (33 A, 42 W) and `switch/SECOND-3.md:43`. The last one uses "below the motor's 40 A" as the reason why this case can wait. **That reason falls away.** The torque sum in SECOND-2 (41 against 60 N·m) stands, because it needs the torque part.

## 4. What this retires

| Item | Why | How to handle it |
|---|---|---|
| `S/wholeleg/results/faults.json`, `load.json`, `healthy.json`, `again.json`, `drops.json` | `test_the_results_belong_to_these_files` compares checksums of `rig.py`, `study.py` and `left_on.py` | Run all five again. Do **not** add a second exception like `BEFORE` |
| The exception `BEFORE` in `tests/test_wholeleg.py` | It excuses an older `study.py` | Delete it after the rerun. The check gets stricter |
| `test_numbers_in_the_text`: worst `amps_end` = 33 | Now the whole current | Keep 33 for `torque_a_end`. Add a second line for the new `amps_end` |
| `test_a_stored_run_comes_out_the_same` | It compares `heat_j` | Red until the rerun, then unchanged |
| `test_every_table_comes_from_the_stored_results`, and `wholeleg.page` itself | The new `page.py` reads `watts_end`, which old rows do not have: `KeyError` | Edit `page.py` only when the new `faults.json` is there. Then fill the page |
| `test_a_stage_that_ignores_off_is_really_planted` | It uses `heat_j` as a ratio | Should still pass, with more room. Not run |
| `joint/cases/results/backups.json` and `.md` | Table must come from its numbers | Run again. It has its own fingerprint, `eac6b63c191c`, which leaves out `backups.py` |
| `left_on.json`, `waits-development.json`, `fault-confirmation.json`, `well-confirmation.json` | First-round or development files, not covered by the checksum test | Leave. No published number uses their current or heat |
| Locked prediction `joint/predictions/first-heavy-joint.json` | `predict.py` leaves out `backups.py`, and nothing else in `joint/` changes | **Not touched** |
| Stored fingerprints in `studies/landcatch` (`on_joint.json`), `studies/benchday`, `studies/boardfirmware` (`injoint.json`) and `studies/reveinjoint` (`all`) | They cover every Python file of `joint/`, `backups.py` too | No number changes, because none of them plays `backups.py`. By reading, their tests compare stored values with stored values, or use a frozen copy, so none should turn red. Do not rerun them for this |

**Order matters.** The leg's fingerprint includes `joint/cases/backups.py`. Edit that file before the leg is run, or the page will have to admit "older files of the joint".

**A check that the repair changes only the reading.** Before F3 or any other repair goes in, replay a few stored rows. Every old field must return digit for digit, with `torque_a_end` equal to the old `amps_end`. Only `heat_j`, `amps_end` and `amps_before_cut` may differ. Reading `energy()` does not write to the motor model (`joint/core.cpp`, `jc_energy`), so by reading this should hold.

**Do not merge new current rows into the old file.** `gather` refuses mixed versions, and it should. Give `LEG_BITS` a name that was never used: `parts` skips every piece that is already in the folder, and `gather` then refuses the lot.

**Undo.** `independent/` is not in Git on this branch. Copy the five program files, `test_wholeleg.py`, `test_joint_all.py`, the two pages and both result folders before the first edit.

**Clash with another repair.** F8 of the [joint list](../code-joint/FIXLIST.md) edits the same lines of `backups.py`. Today's "without supply cut" row takes away the main contactor too. After F8 that contactor should end the push at about 43 ms, and `late_a` would then be 0. Keep a row with both taken away, with that name, for the sentence about a push that never ends.

## 5. What to rerun

| Step | Load | Time, and where from |
|---|---|---|
| Tests A and B on today's code, then after the repair | Light | A: 3 to 4 s by the page's own rate. B: less |
| Replay of a few stored rows | Light | Minutes. No stored time for exactly this |
| `joint.cases.backups`, 8 short runs | Light | Its own time limit is 600 s. No stored time |
| Leg faults, 16 legs, 128 parts | **Heavy** | The stored job took 39 min (log: 16:18:11 to 16:56:52), while a second heavy job ran beside it |
| Whole second round with healthy, again, load and drops | **Heavy** | About 55 min (part files from 16:08, last table 17:03) |
| `wholeleg.page`, then the two test files | Light | Seconds for the page |

**Do the heavy run once, after every edit under `joint/`.** That means F3 (the healthy stop), the other leg repairs (swing score, "stood" watched for 2.5 s), and wins [5](../guide/apply/win-05.md), [7](../guide/apply/win-07.md), [14](../guide/apply/win-14.md) and [15](../guide/apply/win-15.md) if they are accepted. They retire the same five files, or make the page admit "older files of the joint". A longer watch makes the run longer.

- **No text clash.** Those wins edit `host.py`, `core.py`, `chip.py`, `parts.py`, `boards.py`, `recorder.py` and a new `arms.py`. This repair edits none of them. [Win 16](../guide/apply/win-16.md) touches neither these files nor their results.
- **One sentence clashes.** Wins 5, 14 and 15 add a line to WHOLELEG saying that its runs used "older files of the joint". After the full rerun that line is false, and no test notices. Delete it by hand.
- **The replay check comes first.** Do the digit-for-digit check before F3 and win 7, because both change healthy motion in `backups`.

## 6. Expected result, and what would change the advice

**Formula:** current = supply × (0.5485 × planted value − 0.0223) / resistance. The 0.0223 is the dead time. For a middle leg (34 V, 0.031 Ω) that is 601 × value − 24.5 A.

| "Never cut", 12 legs each | Current, middle / worst, A | Published | Over 40 A | Over 80 A |
|---|---:|---:|---:|---:|
| Hip | 72 / 143 | 3 / 10 | 7 | about 6 |
| Knee | 83 / 144 | 17 / 33 | 8 | about 7 |
| Ankle | 110 / 155 | 2 / 5 | 11 | about 7 |

- The planted values come from the stored rows. The "over 40 A" counts agree with the [second reading](../code-studies/wholeleg-REVIEW.md).
- Single legs may be off by a quarter, because voltage and winding temperature differ. Counts over 80 A can move by one or two.
- **Heat:** about 290 W for the middle knee and 870 W for the worst (1.5 × 0.028 Ω × I²), not 12 and 42 W.
- **Backups row:** about **76 A and 230 W** in the winding, not 27 A.

**During the one-second wait the worst is lower.** Strong cases trip the board's clamp rule (20 A of unexplained branch current) and are cut at once. By that rule the unseen current is at most 24.3 A / planted value. It meets the formula above at a value of 0.20 for a full battery and a cold winding: **about 120 A**.

**Is one second then short enough for the motor?** The [maker's page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html) gives 80 A for 3 s, as the peak of one phase. It does not say whether the motor turns.

| How the 80 A for 3 s is read | Time allowed at 120 A | At 100 A |
|---|---:|---:|
| Rated standing still: 80² × 3 / I² | 1.33 s | 1.92 s |
| Rated turning. A still motor can put twice the heat in one phase, so half the time | **0.67 s** | 0.96 s |

This assumes that no heat leaves the copper and that the motor starts no hotter than in the maker's test. Both are assumptions.

**What would change our advice:**

1. **Over 98 A for the whole second on any leg.** That is √(9600 / 1 s), the careful reading. Then shorten the wait, or cut early when current flows that nobody ordered. A wait of 0.3 s was tried on four development legs: 3 of 8 knee runs rocked, against 1 of 8 after 1 s.
2. **Over 139 A** (√(19200 / 1 s)) before the cut. One second is then too long in both readings.
3. **No leg over 80 A before the cut.** Then "one second is short" may come back, with this evidence.

The case for having a supply cut gets **stronger** in every outcome: without it the motor makes hundreds of watts, not tens. "Buy moteus" does not depend on this repair.

**Findings in short**

| Claim | Evidence | Confidence |
|---|---|---|
| Only the q part is counted, in the places listed | Code reading | High |
| The model already books both parts as `copper` | Code reading, `bench/plant.hpp:141,275`, `joint/core.cpp:32` | High |
| 76 A and 230 W at a planted 0.15 | Hand estimate. `test_joint_all.py` holds the same formula to 10% of total power; I did not run that test | Medium to high |
| Up to about 120 A unseen during the wait | Hand estimate from the board rule | Medium |
| 80 A for 3 s, phase peak | Maker's specification | High for the number, low for how it applies to a still motor |

### Experiment card

- **Question:** what whole current and winding heat flow while the board waits one second?
- **Why:** it decides whether the wait is safe for the motor.
- **Method:** repairs above, then the leg faults on the same 16 legs.
- **By hand:** at most about 120 A before the cut, about 500 J in one winding (1.5 × 0.024 Ω × 120² × 1 s = 518 J).
- **Would change our minds:** the three limits above.
- **Load:** heavy, about 40 min. **Priority:** high, but after F3.

## 7. What stays unproven

- **None of this code was run.** The replacements were compared with today's files by eye. The new text may still hold a slip.
- **Motor temperature.** The model's winding uses the bench default of 30 J/K, not a value for this motor. Watts and joules are usable, degrees are not.
- **Heat in one phase.** `copper` is the sum of three phases. In a still motor one phase can carry two thirds of it.
- **The broken output stage itself.** At 100 A and more it may fail further, or burn. Its loss is booked under `bridge` and is not in these numbers.
- **The reported current reads slightly high in long runs,** because the winding warms and the formula uses the starting resistance. By hand 3% at 500 J and about 8% at 1,200 J. The watts are not affected.
- **`peak_a` still starts at power-up,** not at the fault. The second reading of the leg study lists that as a separate bug.
- **How often this triple fault happens.** Nobody knows. The study plants it.

## Checked by a second reader

*2026-12-23, by reading the code and by hand. Nothing was run.*

**Verdict: the repair removes the fault and does not hide it.** The heat now comes from the motor model's own account, and the old number stays under an honest name. All 15 old texts I searched for stand in today's files exactly as quoted, once each.

**What was wrong or missing, now corrected above**

| Was | Now |
|---|---|
| "The stored legs show 13 to 33 A at the knee" | 3 to 33 A over all jobs, 14 to 17 A for the job of test A. The test still fails today |
| No test looked at `backups.py` | Test C. It needs no run of its own |
| Not said: the new `page.py` stops with `KeyError` on the old rows | Edit it only together with the new `faults.json` |
| Four other studies store a fingerprint that includes `backups.py` | Listed. Labels only, by reading |
| Three library pages repeat 33 A or 42 W, and one draws a conclusion from it | Listed |
| "About 27 A" was to be replaced | Both numbers are needed: 27 A is right for the push, wrong for the heat |
| Nothing about wins 5, 7, 14, 15 and 16 | No text clash. One added sentence becomes false after the rerun |
| No way back, and old run folders would be reused | Copies first, and a new `LEG_BITS` name |

**Followed line by line**

- **Test A.** The drive's voltage rule and the board act within a few milliseconds, the reset lead is broken, and "never cut" leaves the branch on. The branch current is about 0.82 × 0.15 × 76.5 A = 9 A, under the board's 20 A rule, so nothing ends the push. Today the ratio is about 14 to 22 A over 76.5 A, or 0.2 to 0.3, so it fails at `amps_end`. Afterwards it is about 1.
- **Test B.** The rotor starts in the middle of the gear play. A 4.5° turn is 5.2 mrad at the joint, and half the play is 5 mrad. So the gear pushes back with under 0.03 N·m at the motor. The old sum is then well under the 5% allowed.
- **Dead time.** For a voltage that stands still, the loss depends on its angle: 0.76 to 0.88 V instead of 0.84 V. That moves the current by about 3% and the heat by about 6%, inside the limits of all three tests.
- **The table in section 6.** I worked out all 36 legs again from the stored voltages. Middles, worst values and counts agree. One leg shows the error of the formula: knee 113 should carry 23 A in all, but its torque part alone was 26 A.
- **No motion changes.** `jc_energy` only reads, and the recorder asks at the same moments as before.

**What still needs a run**

1. Tests A and B on today's code. A must fail and B must pass. If B fails, stop.
2. The replay of a few stored rows, to show that only the three heat and current fields differ.
3. `backups`, then test C.
4. The leg faults. Only they can say how much current flows during the one-second wait. The 120 A is a hand limit.

**Not checked:** the maker's page for 80 A and 3 s, and the run times from the log. File dates fit the 16:08 start and the 16:57 end.
