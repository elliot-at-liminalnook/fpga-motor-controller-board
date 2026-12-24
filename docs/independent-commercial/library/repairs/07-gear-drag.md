# Repair 4: gear ratios chosen without motor drag and without the 60 A limit

**15:1 stays the ratio to start with, but only with the easing program. Without easing it misses a bad day by about 7%. 12:1 loses its bad day completely at the 60 A setting. PACKAGE's five bad-day passes all go.**

- **Nothing was run and no code was changed.** Every "after" number is a hand estimate. All project numbers are our calculation or simulation, not measurement.
- **One more copy was found.** `studies/gearing/front.py:97-98` has the same fault. The [fix list](../code-studies/FIXLIST.md) does not name it. If only PACKAGE is repaired, the test that compares the two will fail.
- Paths are relative to `independent/commercial/`. Line numbers were read on 2026-12-23.

**Words.** *Drag* is torque lost inside the motor itself. *Easing* is slowly lowering the motor torque after a stop. *`rest`* says how much of the friction the motor pays for at rest: 1 is all, 0 is none. A *bad day* is a motor 10% weak, 30% more winding resistance and twice the gear friction.

## 1. The fault

**The sizing sum adds motor drag while the joint moves, but not while it holds.** It also compares the current with the x1 board's 120 A rating, not with the 60 A our own settings file gives the drive.

| Published sentence | Page | After the repair |
|---|---|---|
| "It passes our example leg without help" (15:1) | LEGRATIO line 3 | Only on expected values, or with easing |
| Easing program at 15:1: "Not needed on paper" | LEGRATIO line 36 | Needed on a bad day |
| 12:1 has "8% to spare on a bad day", eased | LEGRATIO lines 5, 37 | Fails: needs 65.8 A |
| 14:1 to 15:1 pass the bad day | PACKAGE lines 22, 75, 90 | None passes unless eased |
| M8325s at 14:1 on a bad day "passes, 107 °C" | GEARING lines 36, 37 | Fails, about 127 °C |
| "passes a bad day by about 1%" | STATUS line 91 | Only with easing |
| U13II passes a bad day un-eased at 16:1 on 8 cells "by 9%" | LEGRATIO line 125 | Fails by about 5% at 20 kHz. At 15 kHz it keeps about 1.5%, so treat it as zero |
| U15II passes at 10:1 "by 10%" | LEGRATIO line 125 | Fails by about 4%. 11:1 keeps about 4% |
| 8 cells pass at 12:1 with 8%, load only | PACKAGE line 92 | Fails: needs 63.1 A |
| Same ranges repeated | GEARING lines 9, 44, 83, 85; NEEDS line 7; THERMAL line 5; PACKAGE lines 21, 226, 228 | Reword with the tables. **No test reads these numbers** |

RECOMMENDATION line 68 says "15:1 gears". That survives.

### Where the code is

| Place | What it is |
|---|---|
| `studies/package/sweep.py:76` | Fault: holding and the 200 ms peak at rest leave drag out |
| `studies/package/sweep.py:84` | Fault: 120 A from `studies/package/heat.py:18` |
| `studies/gearing/front.py:97-98` | **Same drag fault, not in the fix list** |
| `studies/legratio/sweep.py:32` | `near()` works out how close easing must get, from gear friction alone |
| `studies/package/runs.py:107` | Turns motor torque into joint torque. Must follow the new peak |
| `studies/legratio/sweep.py:54`, `:70`, `checks.py:17`, `studies/package/stretch.py:17`, `:44`, `studies/latest/near.py:38`, `runs.py:99`, `:150` | Callers. They get the repair without an edit |
| `studies/legratio/sweep.py:71` | Already has drag |
| `studies/legratio/ease.py` | The easing bench has no motor drag. Heavy. See section 5 |
| `studies/thermal/drive.py:89`, `firmware.cpp:40-46` | Also 120 A, but a different question: where the drive starts to cut back. Leave it to THERMAL's own repair |
| The virtual joint, `robotpack/pack.py`, `recover/robot.py`, `stepping/` | A word search found no constant motor drag set there either. The shared bench has an input for rotor friction (`mech.friction`), but nothing fills it for this motor. At 15:1 it would be 0.165 × 15 = 2.5 N·m at the joint. Not in this repair: the virtual joint is an input of the locked prediction |

**Two corrections to the fix list:**

- Its drag row says to multiply the peak by `rest` too. The code charges the peak full gear friction whatever `rest` is, because a push upward always works against friction. Drag should follow the same rule. Only the holding term is multiplied by `rest`.
- It says 12:1 is 8% short. In the page's own margin, 60 / 65.8 − 1 = −8.8%, so print 9%.

## 2. The test to write first

**New file `tests/test_geardrag.py`.** Do not put it in `test_package.py`. The classes there skip themselves when an input file changes, and this repair changes one. A skipped test looks green.

```python
"""Motor drag at rest, and the current the project sets in the drive. SPDX-License-Identifier: MIT"""
import csv, sys, unittest
from pathlib import Path
from unittest import mock
TOP = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(TOP))
from studies.legratio import sweep as L
from studies.package import spec, sweep as P
M = P.MOTORS['M8325s']; X = next(d for d in P.DRIVES if d[:3] == ('x1', 'fan_12v', 20000)); TWO = L.gear('two-stage planetary')


def leg(n, c=P.NOMINAL, g=None, m=M): return P.joint('heavy', m, n, 9, X, c, gear=g)
def smooth(rest, what='hold_A'): return P.gf.torque(M, leg(15., {**P.NOMINAL, 'friction': 0., 'rest': rest})[what])      # motor N.m, no gear friction


class Drag(unittest.TestCase):
    def test_drag_figure(self): self.assertAlmostEqual(M['d0'], .1272 * .84 / .646, places=6)          # 0.1654 N.m

    def test_holding(self):
        # 17.28 / 15 = 1.1520 N.m. The motor's own drag, 0.1654, comes on top as far as `rest` says: 1.3174, 1.2347, 1.1520, 0.9866
        for rest, want in ((1., 1.3174), (.5, 1.2347), (0., 1.1520), (-1., .9866)): self.assertAlmostEqual(smooth(rest), want, delta=.001, msg=rest)

    def test_peak_from_rest(self): self.assertAlmostEqual(smooth(0., 'burst_A'), 34.56 / 15 + .1654, delta=.001)      # 2.4694 N.m

    def test_gearing_has_it_too(self):
        r = P.gf.joint('leg', M, {**P.FRAME, 'load': 0., 'fix': 0.}, 15., 9, P.gf.IDEAL)
        self.assertAlmostEqual(P.gf.torque(M, r['hold_A']), 1.3174, delta=.001); self.assertAlmostEqual(P.gf.torque(M, r['pulse_A']), 2.4694, delta=.001)

    def test_the_recommended_leg(self):
        # Bad day, two stages: 22.605 / 15 + .1654 = 1.6724 N.m = 22.56 A. The winding may carry 21.01 A: -6.9 %. Eased, speed is the limit: +1 %
        a, b = (leg(15., {**P.BAD, 'rest': s}, TWO) for s in (1., 0.))
        self.assertAlmostEqual(a['margins']['motor heat, standing'], -.069, delta=.004); self.assertEqual(a['limit'], 'motor heat, standing')
        self.assertTrue(b['ok']); self.assertAlmostEqual(b['least'], .010, delta=.003)


class Setting(unittest.TestCase):
    def test_12_to_1_needs_more_than_the_setting(self):
        r = leg(12., {**P.BAD, 'rest': 0.}, TWO); self.assertFalse(r['ok']); self.assertEqual(r['limit'], 'drive current limit'); self.assertAlmostEqual(r['least'], 60 / 65.8 - 1, delta=.002)

    def test_the_limit_is_read_from_the_settings(self):
        # Expected day, one stage: 12:1 needs 51.8 A, 14:1 needs 47.1 A
        with mock.patch.dict(spec.JOINT['heavy'], i_max=50.): self.assertFalse(leg(12.)['ok']); self.assertTrue(leg(14.)['ok'])

    def test_a_motor_without_a_setting_keeps_the_rating(self):
        r = leg(14., m=P.MOTORS['MAD8318']); self.assertAlmostEqual(r['margins']['drive current limit'], 120 / max(r['burst_A'], r['move_A']) - 1, places=9)

    def test_no_stored_pass_needs_more(self):
        top = spec.JOINT['heavy']['i_max']
        a = [r for r in csv.DictReader((TOP / 'studies/package/passes.csv').read_text().splitlines()) if (r['joint'], r['motor']) == ('heavy', 'M8325s') and float(r['burst_A']) > top]
        b = [r for r in csv.DictReader((TOP / 'studies/legratio/points.csv').read_text().splitlines()) if r['motor'] == 'M8325s' and float(r['peak_A']) > top]
        self.assertEqual((len(a), len(b)), (0, 0))


if __name__ == '__main__': unittest.main()
```

| Test | Today | After |
|---|---|---|
| Holding, `rest` = 1 | **1.152 N·m: fails** | **1.317 N·m** (13.9 A becomes 15.9 A) |
| Holding, `rest` = 0.5 | 1.152: fails | 1.235 N·m |
| Holding, `rest` = 0 | 1.152 | **1.152, unchanged** |
| Holding, `rest` = −1 | 1.152: fails | 0.987 N·m |
| Peak from rest | 2.304: fails | 2.469 N·m |
| GEARING's own sum | 1.152 and 2.304: fails | 1.317 and 2.469 N·m |
| 15:1, bad day, no easing | Passes by 1%: fails the test | −6.9%, motor heat |
| 12:1, bad day, eased | Passes by 8%: fails the test | −8.8%, current setting |
| Setting lowered to 50 A | 12:1 still passes: fails the test | 12:1 fails, 14:1 passes |
| Stored rows above 60 A | 0 in `passes.csv`; about 334 of 973 M8325s rows in `points.csv`: fails | 0 and 0, after the rerun |

- **Green on both sides, by design:** the drag figure and the motor without a setting. They guard against a repair that goes too far.
- **The 334** is a text count of rows that print 60.0 A or more.

**The sums behind the numbers.** Drag is 0.1272 × 0.840 kg / 0.646 kg = 0.1654 N·m. The winding may carry √(52.57 / (1.5 × 0.0312 Ω × 2 × 1.2725 K/W)) = 21.01 A on a bad day. That is 0.0747 N·m/A × 21.01 A / 1.0066 = 1.559 N·m. On an expected day it is 23.95 A or 1.971 N·m.

## 3. The repair

Edits A to E go in one change. F and G print what the pages need.

**A. `studies/package/sweep.py:76`, drag at rest.** Replace only this part of the line:

```python
# old
hold, burst, move = amp(max(0., j['hold'] * (1 + s * fl) + s * f0) / n), amp(need(j['peak'])), amp(
# new
hold, burst, move = amp(max(0., (j['hold'] * (1 + s * fl) + s * f0) / n + s * m['d0'])), amp(need(j['peak']) + m['d0']), amp(
```

`m['d0']` is the part of the drag that does not depend on speed. The moving terms already use `iron`, which includes it. The bad day does not double it, as in the moving terms.

**B. `studies/package/sweep.py:84` and `:19`, one limit read from the settings.**

```python
# old, line 19
from studies.package import heat, supply
# new
from studies.package import heat, spec, supply
```

```python
# old, line 84
    M['drive current limit'] = heat.LIMITS[board][0] / top - 1
# new
    M['drive current limit'] = allowed_A(cls, m, board) / top - 1
```

Add above `def joint(`:

```python
def allowed_A(cls, m, board):
    """The drive's rating, or the lower current the project sets for its chosen motor (spec.py i_max, servo.max_current_A). Another motor has no setting yet, so only the rating counts."""
    c = spec.JOINT.get(cls, {}); top = heat.LIMITS[board][0]; return min(top, c['i_max']) if c.get('motor') == m['name'] else top


```

- `spec.py` imports nothing from the project, so there is no import loop.
- **This also gives the arm's be8108 its 20 A limit.** By a text count, 123 of its 744 expected rows need more, all at 8:1 to 9:1. None of its 422 bad-day rows do. So PACKAGE's 5,971 arm passes fall by at least 123. The chosen 14:1 arm is not affected: it needs 16.5 A.
- **The finger is left out.** Its 5 A setting equals the motor's own 5 A limit in the table, so nothing would change.
- **The comparison between motors is now uneven.** Only a motor with a setting is held to it. The MAD8318 at 15:1, eased, still shows 7.7% on a bad day, against 1% for the M8325s. But it draws 65.6 A, and at 60 A it would fail. So LEGRATIO's "best" rows may name another motor. Print the peak current beside every motor, and do not read those rows as advice to change.

**C. `studies/gearing/front.py:97-98`.**

```python
# old
    ih = amps(m, need(j['hold']), c['kt'])
    ip = amps(m, need(j['peak']), c['kt'])
# new
    ih = amps(m, need(j['hold']) + m['d0'], c['kt'])      # the motor's own drag, also at rest
    ip = amps(m, need(j['peak']) + m['d0'], c['kt'])
```

GEARING compares many drives, so it gets no 60 A limit.

**D. `studies/legratio/sweep.py:32`, in `near()`.**

```python
# old
F = P.BAD['friction'] * (g['load'] * L + g['fix'])
# new
F = P.BAD['friction'] * (g['load'] * L + g['fix']) + P.MOTORS[motor]['d0'] * n      # gear friction and the motor's own drag, at the joint
```

After edit B, `near()` returns `None` for 12:1. That is right: easing cannot lower a peak current.

**E. `studies/package/runs.py:107`.**

```python
# old
joint_nm=(motor * c['ratio'] - g['fix'] * k['friction'])
# new
joint_nm=((motor - m['d0']) * c['ratio'] - g['fix'] * k['friction'])
```

The bench motor has no drag of its own, so it must be taken off by hand here.

**F. Print the range.** Add to `studies/legratio/checks.py`, before the line that writes `checks.json`:

```python
    o['motor drag, N.m'] = {f'{x:g}': {nm: least(n, c, m={**M, 'd0': x}) for nm, n, c in (('15:1 not eased', 15., 'bad day, pays all'), ('15:1 eased', 15., 'bad day, load only'), ('16:1 not eased', 16., 'bad day, pays all'))} for x in (0., .056, .11, M['d0'])}
```

**G. `studies/package/stretch.py:33`, an eased column.** Without it the bad-day column prints zeros.

```python
# old
        for name, c in (('expected', sw.NOMINAL), ('bad day', sw.BAD)):
# new
        for name, c in (('expected', sw.NOMINAL), ('bad day', sw.BAD), ('bad day, eased', {**sw.BAD, 'rest': 0.})):
```

In `test_package.py:179`, change `r['heavy | bad day | w']` to `r['heavy | bad day, eased | w']`. **Left as it is, that check would pass on nothing.** It looks for the text "0.0" anywhere on the page, and "0.05" contains it.

## 4. What this retires

**No locked prediction is touched.** `joint/predictions/first-heavy-joint.json` lists its input files, and none of these is among them.

| Stored thing | Why | What to do |
|---|---|---|
| `studies/package/sweep.json`, `passes.csv`, `stretch.json` | Made by the faulty line | Rerun |
| `studies/legratio/sweep.json`, `points.csv`, `checks.json` | Same | Rerun |
| `studies/gearing/front.json`, `front.csv`, `sensitivity.json`, `fronts.svg` | Edit C | Rerun. `landing.csv` and `tracking.csv` do not use these lines |
| `studies/package/inputs.json` | Holds the hash of `front.py` | Do not just run `--lock`: it renews hashes without a rerun. First rerun `supply.py`. It uses only the torque curve, so `supply.json` must come back unchanged. Then sweep, stretch and the burst part. Lock last |
| `studies/package/runs.json`, part `burst` | Asks for the old peak and holding currents | Rerun that part. The other parts use only the moving current or the 60 A setting |
| `studies/latest/near.json` | Holds the hash of `sweep.py`. Its document test **skips** when the hash moves | Rerun. Only the hash should change |
| `studies/legratio/ease.json` | The bench has no motor drag | Keep, and say so on the page |

### Old tests that must change

Each keeps its purpose. None gets a wider tolerance.

| Test | Today | Change to |
|---|---|---|
| `test_package`: hold current | 16.655 A | (17.28 × 1.0965 + 0.4057) / 14 + 0.1654 = 1.5478 N·m, 18.75 A |
| motor heat | 0.432 | 23.95 / 18.75 − 1 = 0.278 |
| friction at rest, `rest` = 1 | 20.6 A | 22.88 A. `rest` = 0 stays 16.52 A. Cells for "pays for all": `[]`. Cells for "load alone" stay `[8, 9]`: by hand 13:1 and 13.5:1 keep under 1% at 15 kHz |
| tracked result | cells {9}, 5 passed, three ratios, `n` = 3 | none, 0, no ratios, 0. Add the eased count from the new file, so the test still proves that something can pass |
| `test_package_runs`: burst torque | 2.736 N·m | 2.901 N·m. The joint torque stays 34.56 N·m |
| `test_legratio`: hold by hand | torque / 12 | add 0.1654 N·m to the two "motor pays all" rows |
| how close easing must get | 12:1, friction 5.33, 1.083 | 14:1: friction 5.325 + 0.1654 × 14 = 7.64 N·m, 1.263 times the load, sway 1.093. Assert that 12:1 is `None` |
| verdicts | 12:1 expected above 15%; 12:1 eased and 15:1 un-eased pass | 12:1 expected 8%; 12:1 eased fails; 15:1 un-eased fails; **15:1 eased passes** |
| planted worse friction | `rest` 1 | `rest` 0, or it fails before the fault is planted |
| the robot's knee | half crouch passes at 15:1 | half crouch passes at 16:1 only. **Leave the "motor torque" line alone:** at 12:1 the motor cannot make 5.84 N·m at all (it can make 5.45), so the sum stops before it reaches the current limit |
| torque lost at high current | 15:1 passes, expected | all ratios fail |
| cooling | uses "12:1 eased" | use "15:1 not eased", where heat is the limit |
| `test_gearing`: hand current at 12:1 | 19.43 × 1.0057 | 21.42 × 1.0070 = 21.57 A, 16.75 W cold |
| planted power limit | 10:1 on 12 cells | 12:1: needs about 729 W (595 W of motion, 135 W of winding and drive loss), limit 500 W |
| 8:1 with cooling | `rth=.6` | `.55`: 106 °C. At 0.6 it is 114 °C |
| heat factor changes the verdict | 12:1 with ODrive S1 | 13:1 with ODrive Pro: 24.5 A against 24.98 A allowed, and 21.01 A at factor 2 |
| own voltage limit, bad day | 14:1 | 15.5:1. S1: 11.17 V there, 12.7 V needed, fails on voltage. Pro: 12.88 V, passes by 1.3%. Thin: 0.7% on heat |

**The page tests in `test_legratio.py` and `test_package.py` stay red until LEGRATIO and PACKAGE are edited.** That is what they are for. The LEGRATIO tables are checked cell by cell. In PACKAGE only about 20 numbers are, and GEARING has no page test for its numbers, so edit those by hand.

## 5. What to rerun

| Step | Load | Time, from the file headers |
|---|---|---|
| New test on today's code, must be red | Light | Seconds |
| `studies.package.supply` | Light | No stored time |
| `studies.package.sweep`, then `stretch`, `spec` | Light | About 60 s, a few s, a few s |
| `studies.package.runs burst heavy` and `burst arm` | Four 0.3 s bench runs each | No stored time |
| `studies.legratio.sweep`, then `checks` | Light | About 60 s, a few s |
| `studies/gearing/run.sh` | Light, six short jobs | About 4 min |
| `studies.latest.near` | Light | About 20 s |
| Page edits, then the lock, then `make check` | Light | – |

**Total: about 7 minutes of light work,** plus the steps with no stored time.

**Not in this change:** the easing bench. It needs motor drag and the sticking repair (legratio order 4) together, on new seeds, as one heavy job.

## 6. Results expected by hand

**M8325s, 9 cells, 20 kHz, two-stage gear.** Smallest margin of any part.

| Ratio | Expected, pays all | Expected, load only | Bad day, pays all | Bad day, eased |
|---|---|---|---|---|
| 9:1 | fails | 3% → **fails**, 66.1 A | fails | fails |
| 10:1 | fails | 14% → **fails**, 60.5 A | fails | fails |
| 11:1 | 9% → **fails, −0.4%** | 26% → 7% | fails | fails |
| 12:1 | 19% → 8% | 28% → 13% | −18% → −24% | 8% → **fails, −9%** |
| 13:1 | 21% → 16% | 21% → 20% | fails | 11% → **fails, −3%** |
| 14:1 | 15% | 15% | −3% → −13% | 6% → 1.5% |
| **15:1** | 9% | 9% | 1% → **−7%** | **1%** |
| 16:1 | 3% | 3% | fails | fails |

**How drag moves 15:1 on a bad day, un-eased.** Heat margin only.

| Drag, N·m | Source, scaled by weight to 0.84 kg | Margin |
|---:|---|---:|
| 0.052 | Break-even | 0% |
| 0.056 | mj5208 | about −0.3% |
| 0.110 | be8108 | −4% |
| 0.165 | MAD8318, used by the study | −7% |

**PACKAGE, one-stage gear:**

- **Heavy, bad day:** 5 passes become 0. By hand −8% at 14:1, −5% at 14.5:1, −2% at 15:1.
- **Heavy, expected:** 145 passes become about 103. By row: M8325s 85 → 63, MAD8318 60 → 40. Rows on a metal plate go on drive heat.
- **Best margin on 9 cells:** 10:1 fails, 11:1 2%, 12:1 11%, 13:1 about 19%. 14:1 stays at 19%, 15:1 at 13%.
- **Longest hold at 14:1:** 24.8 → 22.7 N·m expected, 17.6 → 15.7 N·m on a bad day.
- **Highest peak at 60 A:** 67.4 → 57.0 and 56.0 → 46.5 N·m. **Acceleration:** 181 → about 143 and 144 → about 109 rad/s².
- **Trap:** on a bad day `stretch.py` will print 0 for peak, speed and acceleration, because the example hold itself fails. Edit G prints an eased column. The bad-day peak and acceleration above are eased values.
- **"Stopped by"** for peak and acceleration (PACKAGE lines 241, 243) changes from drive power to the 60 A setting.
- **Arm, bad day:** 23% → about 13%. It still passes.

**GEARING:** the lowest ratio with the M8325s goes from 10:1 to 11:1 on expected values, and from 14:1 to about 15.5:1 on a bad day. With heat factor 1.414: 8.5:1 → 9:1 and 12:1 → 13:1.

**Our 43.5 kg robot:** the half crouch at 15:1 goes from 3% to −5% on an expected day. Only 16:1 is left, with about 1%.

**Good news for easing at 15:1.** The motor may carry up to 1.35 times the load there (1.559 × 15 / 17.28). At 12:1 it was 1.083. So easing need not be exact at 15:1.

### What would change our advice

- **15:1 eased fails on a bad day.** Then only 14:1 to 14.5:1 are left at 60 A, by 1.5 to 3%, and we found no such gear on sale. The leg would need another motor or less load.
- **15:1 un-eased passes with 0.11 N·m of drag.** Then these sums are wrong. Stop and find out why.
- **A different motor passes un-eased and lands softly enough.** By hand the U15II passes near 11:1 on 8 cells by about 4%. It costs $690 and needs about 86 A, so it needs its own current setting.
- **The bought drives no longer match the perfect stage in GEARING.** Drag is the same for both, so this is not expected.

## 7. What stays unproven

- **The true drag of the M8325s.** Nobody has measured it here. All three figures come from the drive maker's fits of other motors (`vendor/moteus/docs/mpat.html:2786, 2814, 2870`), scaled by weight. That scaling is ours. One bare-motor measurement settles it.
- **Possible double counting.** The gear friction was measured on a whole actuator, motor included. If all its fixed part was motor drag, 15:1 un-eased misses by about 2%, not 7% ([second review](../code-studies/legratio-REVIEW.md)).
- **Drag at standstill.** We use the maker's constant term. Real breakaway may be higher.
- **Rotor weight.** At the heavy end of the guess, 15:1 fails a bad day by 1% on speed and needs about 62 A. Easing does not help there. This repair does not touch it.
- **60 A is our setting, not the x1's limit.** 12:1 could pass at about 70 A. The supply clamp and braking power were worked out at 60 A, so those would have to be redone first.
- **Easing itself.** It has only been simulated, on joints without motor drag and with too much sticking.

**Could not be checked without running:**

- the exact pass counts of PACKAGE, and the eased and half-eased counts;
- whether drive heat shifts a little where the peak-to-hold ratio changes;
- the exact speed the eased leg reaches in edit G;
- whether `supply.json` and the numbers in `near.json` come back unchanged;
- the time of the burst runs.

| Finding | Evidence type | Confidence |
|---|---|---|
| Drag missing at rest in two files; 120 A used for a 60 A drive | Code reading | High |
| 12:1 needs 65.8 A on a bad day | Our calculation, stored in `points.csv` | High for the sum, medium for the real motor |
| 15:1 un-eased misses by 7% | Hand estimate | High that there is no margin, low on the size |
| 15:1 eased passes by 1% | Our calculation | Low: a guessed rotor weight can remove it |

## Checked by a second reader

**The repair stands: it adds the missing torque and the missing limit, and hides nothing.** This was reading and hand sums on 2026-12-23. No code was run.

**Held:**

- Every old text in edits A to E and G exists once, exactly as quoted.
- Of the nine new tests, seven fail today by hand. Six pass after the edits, and the stored-rows test passes after the reruns. The other two are green on both sides, as the page says.
- Redone by hand: 0.1654 N·m, 21.01 A, 22.56 A, −6.9%, +1.0%, 65.8 A, 51.8 A, 47.1 A, the M8325s cells I tried in the ratio table, and the new values for the old tests.
- Cards 5, 7, 14, 15 and 16 change none of these code files. Card 15 adds text to PACKAGE, away from these tables. Cards 3 and 12 also edit `spec.py` and `test_package.py`, in other lines. None changes the 60 A.
- In card 5's new arm file, `drag=0.` means drag that grows with the arm's speed. Do not put 0.165 there.

**Was wrong, now corrected:**

1. **The robot's knee test.** The page said the 12:1 limit changes to "drive current limit". It stays "motor torque".
2. **A missing edit.** The page asked for an eased column but gave no code. Edit G is new, with a test line that would have passed on nothing.
3. **The planted power fault** needs about 729 W, not 595 W. The winding and drive loss was left out. The verdict is the same.
4. **Missing published sentences:** U13II, U15II, 8 cells at 12:1, and copies in GEARING, NEEDS and THERMAL.
5. **The U13II does not fail everywhere.** The [second review](../code-studies/legratio-REVIEW.md) looked at 20 kHz only. At 15 kHz the heat margin is about 7%, and drive power leaves 1.5%.
6. **The uneven motor comparison** was not mentioned.
7. **Two items on the "needs a run" list could be done by hand.** The 15.5:1 voltage case passes. GEARING's "no missing ratio" test should stay green: the VESC may hold 71 A, more than any motor in that test can stand, and the voltage sums do not move.

**A near miss to know about:** with one-stage friction, 15.5:1 un-eased passes on heat by 0.7% and fails on speed by 0.6%. At 15 kHz it fails on drive power by 0.8%. So PACKAGE's "0 passes" is right by hand but thin. A small change of input could bring one back. That would not be a real margin.

**Still needs a run:**

- the new test on today's code, to see it red;
- all pass counts, and the eased and half-eased rows of PACKAGE;
- `supply.py` before the lock, then the burst runs;
- whether the package tests already skip today. I could not compare the stored hashes;
- `make check` after the page edits. Most table cells in PACKAGE, and all of GEARING, have no test, so a stale number there stays green.
