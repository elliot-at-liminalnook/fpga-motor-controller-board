# Repairs 9 and 10: the finger contest and the what-if study

**Neither repair should change "buy open drives". Both change how sure we may sound.**

- **Fingers:** one table column has no test behind it and must go. The limit of 6 to 8 mA holds only for *slow* noise alone. By hand, a bought drive with 47 mA of fast noise has about no room left for slow noise.
- **What-if study:** with free design time, the bought drive's average lead over changed copies should grow from $1,677 to about $2,900. Its lead over the best *mixed* plan is only $897 today, and should end near $900 to $1,700.
- **Correction by the second reader:** repair 10 also needs one changed line in `params.csv`. Without it an old test will very probably go red (section 10.3).

Status: written 2026-12-23 from reading only, then checked against the code by a second reader, also by reading. **No code was changed or run, so none of the code below has been tried.** All project numbers are our simulation or our estimates. Paths are relative to `independent/commercial/`. Line numbers are those of today.

Sources: [fix list](../code-studies/FIXLIST.md), rows 9 and 10, and [its review](../code-studies/FIXLIST-REVIEW.md); [showdown](../code-studies/showdown.md) and [its review](../code-studies/showdown-REVIEW.md); [shake](../code-studies/shake.md) and [its review](../code-studies/shake-REVIEW.md); then the code itself.

## Words

- **Slow noise:** error in the current reading that wanders, mostly below 100 Hz. **Fast noise:** a new random error at every reading.
- **Code:** one step of the converter that reads current. It is 10.07 mA on moteus and 4.88 mA on Revision E.
- **Damping:** torque that opposes speed.
- **Tie:** the whole 95% interval of "moteus minus Revision E" lies above −5 points (`studies/showdown/rule.json`).
- **Reset line dead:** in the what-if study this means that the reset line *and* its backup failed on the bench. **Fix:** a later, smaller repair of that.
- **Watcher:** the separate board that notices a runaway joint and stops it.

---

# Repair 9: the finger contest

## 9.1 The fault

1. When Revision E's code refuses a command, the simulator returns error −12, and `show.py` scores that as a failed finger. So the mode "damping inside Revision E's drive" never ran.
2. No run ever had slow and fast noise at the same time, although a real board has both.

**Published sentences affected**, all in [SHOWDOWN](../../topics/SHOWDOWN.md) unless noted:

| Sentence or table | What happens to it |
|---|---|
| "moving it into the drive did not help Revision E" | Withdraw. No run supports it |
| Table "same settings", columns "Revision E, in drive" (63, 62) and "both in drive" (+8.0, +7.9) | Withdraw. Do not put +3.3 and +6.2 there: those belong to another column |
| "the tie ends at 6 to 8 mA" | Add "with slow noise alone". It is repeated in FINGERS, BRUSHED, PACKAGE, TASKS, WHERE-CUSTOM, STATUS and CLAIMS |

### Findings

| Claim | Value | Source | Type, confidence |
|---|---|---|---|
| Revision E accepts only stop, current and torque | Any other mode returns −1 | `adapters/reve/reve_adapter.c:98` | Code reading, high |
| The simulator turns that into −12 | `if (api->command(&K) != 0) return -12` | `studies/showdown/loop.cpp:105` | Code reading, high |
| Only −10, −11 and −14 stop a run | −12 becomes `err`, and `score` returns failed, badness 9 | `studies/showdown/show.py:97`, `:98`, `:112` | Code reading, high |
| Two stored runs asked for the refused mode | 3 cells of 45 trials refused. 52 of those 135 trials pass when the simulator does the damping instead (45 + 0 + 7) | `studies/showdown/extra.py:31`; counts from the two reviews | Our simulation, high |
| The locked test asserts the wrong rows | `for w in ('in drive', 'in helper')` | `tests/test_showdown.py:134` | Code reading, high |
| Every search has one kind of noise | `NOISES` is a list of ("fast", c) or ("slow", c) | `studies/showdown/tune.py:14` | Code reading, high |

`loop.cpp` can already mix the two kinds. Both are parameters with their own random streams. **So `loop.cpp` needs no edit.** Leave it alone: a newer date on that file rebuilds the shared library for every replay.

There is one copy of this code. `walk.py`, `corner.py`, `bridge.py`, `final.py`, `tune.py` and `extra.py` all call `show.py`, so one edit covers them. I searched `studies/`, `bench/` and `joint/` for other programs with this error number and found none. One outside caller exists, `studies/starter/play.py`. It runs only moteus and the perfect source, so nothing changes there.

## 9.2 Tests to write first

All go in `tests/test_showdown.py`.

**Test A**, in class `Planted`, after `test_refused_rate_is_not_a_failed_trial`:

```python
    def test_refused_command_is_not_a_failed_trial(self):
        """Revision E's code takes torque commands only. Damping inside the drive is another mode, which it refuses (-12).
        That refusal was scored as a failed finger in 135 stored trials."""
        x = S.unit('tendon', 'development', 4)
        def ask(d, native, law=1):
            p = S.params(d, x, dict(OPEN, law=law, tD=.02), 1., {}, 'gram', **{**SLACK, 'native': native}); return S.sim(d, p, .05, [(0, 1.)])
        with self.assertRaisesRegex(ValueError, '-12'): ask('reve', 1)
        self.assertEqual([ask('reve', 0)['err'], ask('moteus', 1)['err'], ask('reve', 1, law=0)['err']], [0, 0, 0])      # these three must keep running
```

- **Today:** fails with "ValueError not raised". `S.sim` returns `{'err': -12}`, which `S.score` turns into (False, 9.0).
- **After:** passes. The refusal comes at the first step, because the first command is sent before anything moves.

**Test B**, in class `Records`:

```python
    def test_no_stored_run_asked_revision_e_for_a_mode_it_lacks(self):
        rows = json.loads(X.OUT.read_text())['runs']; self.assertEqual([n for n, r in rows.items() if r['drive'] == 'reve' and r['other'].get('native')], [])
```

- **Today:** lists two names, "five …" and "bare same settings reve damping in drive".
- **After:** an empty list.

**Test C**, in class `Hand`. It checks the mixture against a sum:

```python
    def test_slow_and_fast_noise_add_as_powers(self):
        """0.6 code slow: 0.6 x 10.07 x 0.8165 = 4.9 mA on the torque axis. 4.7 codes fast: 47.3 x 0.8165 x sqrt(1571/15000) = 12.5 mA. Together 13.4 mA."""
        axis = lambda **n: np.mean([hold('moteus', 'gl30', n, T=1.5, i=k)[2].var() for k in (4, 9, 14)]); none = axis()
        both, slow, fast = (axis(**n) - none for n in (dict(slow=.6, fast=4.7), dict(slow=.6), dict(fast=4.7)))
        self.assertAlmostEqual((both / (slow + fast)) ** .5, 1, delta=.1); self.assertAlmostEqual(1e3 * both ** .5 / 13.4, 1, delta=.45)
```

- **Today and after:** should pass at about 1.00. It is not a bug test. It guards the new runs. The 45% is the tolerance the existing fast-noise test uses.

**Test D**, in class `Records`. It is the red test for the missing runs:

```python
    def test_both_kinds_of_noise_were_run_together(self):
        rows = json.loads((S.HERE / 'mixed.json').read_text())['runs']; both = [n for n, r in rows.items() if r['drive'] == 'moteus' and r['noise'].get('slow') and r['noise'].get('fast')]
        self.assertEqual(len(both), 18); self.assertEqual({len(v) for r in rows.values() for v in r['ok'].values()}, {45})
```

- **Today:** fails, no such file. Zero stored runs have both kinds.
- **After the heavy run:** 18, which is 9 noise pairs on 2 test sets. Add this test together with the new file, or `make check` stays red until then.

## 9.3 The repair

**Part 1: stop on a refusal.** `studies/showdown/show.py:97`

Old:
```python
    if n in (-10, -11, -14): raise ValueError(
```
New:
```python
    if n in (-10, -11, -12, -14): raise ValueError(
```

Error −13 (speed above 10⁶ rad/s) stays a failed trial. That is a real loss of control, not a refusal.

**Can −12 also mean a real failure in mid-run? No, by reading.** Revision E's adapter also refuses a command after a fault, but only while it is not running (`reve_adapter.c:100-102`). Only a stop command ends "running", and `loop.cpp` never sends one. So a drive that trips still returns a fault and still scores as failed. moteus' adapter refuses only an unknown mode or a missing set-up (`adapters/moteus/adapter.cc:172-185`).

**Part 2: stop asking for it.** `studies/showdown/extra.py:31`

Old (second half of the line):
```python
add(f'{b} same settings reve damping {"in drive" if n else "in helper"}', 'reve', J, dict(slow=S.APC["moteus"] / S.APC["reve"]), L, native=n)
```
New:
```python
n or add(f'{b} same settings reve damping in helper', 'reve', J, dict(slow=S.APC["moteus"] / S.APC["reve"]), L, native=0)      # Revision E's code refuses damping in the drive
```

The run name must stay "in helper". It is part of the hash that names each stored block. The words are wrong, though: the *simulator* does this damping, not a helper computer. So correct the table heading instead.

**Part 3: the table.** `studies/showdown/report.py:132-133`

Old:
```python
        n = [f'{b} same settings {d} damping {w}' for d in ('moteus', 'reve') for w in ('in drive', 'in helper')]; rows.append([name[b], *[pct(e[k]) for k in n], span(pair(n[0], n[3])), span(pair(n[0], n[2])), span(pair(n[1], n[3]))])
    out['same settings'] = md(['test set, both at 10 mA slow, same settings', 'moteus, damping in drive, %', 'moteus, in helper', 'Revision E, in drive', 'Revision E, in helper', 'as first run, points', 'both in drive', 'both in helper'], rows)
```
New:
```python
        n = [f'{b} same settings {k}' for k in ('moteus damping in drive', 'moteus damping in helper', 'reve damping in helper')]; rows.append([name[b], *[pct(e[k]) for k in n], span(pair(n[0], n[2])), span(pair(n[1], n[2]))])
    out['same settings'] = md(['test set, both at 10 mA slow, same settings', 'moteus, damping in its drive, %', 'moteus, damping by the simulator', 'Revision E, damping by the simulator', 'as first run, points', 'both by the simulator'], rows)
```

The new rows can be read off today's page: 71, 71, 68, +3.3, +2.6 and 70, 71, 64, +6.2, +6.9.

**Part 4: the locked test.** `tests/test_showdown.py:134`

Old:
```python
f'{b} same settings reve damping {w}')[1], 0)
```
New:
```python
f'{b} same settings reve damping in helper')[1], 0)
```

This keeps both claims. The four lower ends are +1.8, +1.2, +3.5 and +4.0, all above 0. Test B replaces what was removed.

**Part 5: the sentence in SHOWDOWN.**

Old: "Part of it is where damping is calculated: moving it into the drive did not help Revision E. **I did not find the rest.** So "milliamps decide, not the drive" was too strong."

New: "**I did not find the cause.** Revision E's code cannot do damping inside the drive, so that was not tested. An earlier version of this page said it did not help: those runs were refused commands, scored as failures. So "milliamps decide, not the drive" was too strong."

**Part 6: the missing noise runs.** Do not add them to `extra.py` or `tune.py`:

- A change to `tune.py` would retire all of `settings.json` for no gain.
- In `extra.py`, `law_of` gives the bare-wall wave job the settings for 6 mA *fast* noise whenever the noise has a fast part. A mixture would use the wrong settings without a word.

Add one stream in `studies/showdown/show.py`, so that the final fingers are new.

Old: `retune=5505, check=5404)`
New: `retune=5505, check=5404, mixed=5606)`

Then a new file `studies/showdown/mixed.py`:

```python
"""Slow and fast current noise together. Every drive and noise gets its own search, as in extra.py. SPDX-License-Identifier: MIT
From the repository root, PYTHONPATH=. :
  RTIMEOUT=300 studies/showdown/workers.sh N independent.commercial.studies.showdown.mixed work 45     until "nothing left"
  bin/light python3 -B -m independent.commercial.studies.showdown.mixed save                           writes mixed.json"""
import hashlib, json, sys, time
from independent.commercial.studies.showdown import extra as X, final as F, show as S, tune as U

DIR = S.OUT / 'mixed'; OUT = S.HERE / 'mixed.json'; UNITS, CHUNK, LOOP = 45, 15, .25
PAIRS = [(s, f) for f in (1.4, 2.8) for s in (.2, .4, .6, .8)] + [(.2, 4.7)]          # codes on moteus: slow 2 to 8 mA, fast 14, 28 and 47 mA per reading
JOBS = dict(five=list(S.JOBS), bare=[j + '@bare' for j in U.BARE])
RUNS = {f'{b} reve': ('reve', dict(slow=.6, fast=.6), J) for b, J in JOBS.items()} | {f'{b} moteus slow {s:g} fast {f:g}': ('moteus', dict(slow=s, fast=f), J) for b, J in JOBS.items() for s, f in PAIRS}


def cell(n, f, j): return [*RUNS[n][:2], LOOP, f, j]
def searches(): return [cell(n, f, j) for n, r in RUNS.items() for f in S.FINGERS for j in r[2]]
def scores(): return [[n, f, j, k] for n, r in RUNS.items() for f in S.FINGERS for j in r[2] for k in range(0, UNITS, CHUNK)]
def spot(c): return DIR / (hashlib.sha256(json.dumps(c).encode()).hexdigest()[:16] + '.json')
def law(n, f, j): return json.loads(spot(cell(n, f, j)).read_text())['law']          # a missing search stops the run


def score(z):
    n, f, j, k = z; d, noise, _ = RUNS[n]; x = law(n, f, j)
    return dict(cell=z, law=x, ok=[int(S.trial(d, f, 'mixed', i, job, x, LOOP, noise)[0]) for q in range(k, k + CHUNK) for job, i in [U.bare(j, q)]])


def save():
    rows = {n: dict(drive=r[0], loop=LOOP, noise=r[1], other={}, ok={}) for n, r in RUNS.items()}
    for n, f, j, k in scores():
        q = json.loads(spot([n, f, j, k]).read_text()); assert q['law'] == law(n, f, j), (n, f, j); o = rows[n]['ok']; o[f'{f} {j}'] = o.get(f'{f} {j}', '') + ''.join(map(str, q['ok']))
    OUT.write_text(json.dumps(dict(label='our simulated fingers. moteus: vendor code executed. Revision E: project code executed', units=UNITS, runs=rows, searches=[json.loads(spot(c).read_text()) for c in searches()]), indent=1) + '\n')


if __name__ == '__main__':
    DIR.mkdir(parents=True, exist_ok=True); X.PUB.update(U.load()); a = sys.argv[1:] or ['show']
    if a[0] == 'work': B = float(a[1]) if len(a) > 1 else 50.; t = time.time(); print('nothing left' if U.share(searches(), spot, X.search, B) and U.share(scores(), spot, score, B - time.time() + t) else 'more left')
    elif a[0] == 'save': save()
    else:
        e = X.table(json.loads(OUT.read_text())['runs'])
        for n in e:
            if 'moteus' in n: d = F.paired(e[n], e[n.split()[0] + ' reve']); print(n, [round(v, 1) for v in d], F.verdict(*d))
```

The search steps, the fingers' spread, the intervals and the verdict are the existing ones. Write the forecast of section 9.6 into SHOWDOWN **before** the first `work` run.

## 9.4 Stored results, hashes and locks

| Item | What happens | How, without weakening a check |
|---|---|---|
| `studies/showdown/extra.json` | Loses 2 runs. Everything else stays | Run `extra save`. It only gathers blocks from `build/showdown/extra`. Compare old and new: exactly two entries may differ, both removals. If that folder is gone, delete the two entries by a small script |
| `settings.json`, `results.json`, `walk.json`, `bridge.json`, `corner.json`, `delays.json`, `margin.json`, `rule.json` | Stay valid | None ran the refused mode |
| `studies/shake/data.json` | Stays valid. It keeps a hash of `showdown/results.json`, which does not change | None |
| Table "same settings" | Two columns go | `report write`. `test_report_numbers` then holds it |
| `test_corrected_findings` | Changed as in part 4 | Nothing is loosened, and test B is added |

These folders are not tracked on the branch checked out today. The branch `independent-commercial` holds the same files, byte for byte, for every program and result edited here. **Still copy `extra.json` aside before saving.**

## 9.5 What to rerun

| Run | Load | Time |
|---|---|---|
| Tests A to C, `extra save`, `report write`, the test file | Light | Minutes. No stored time for the test file |
| `mixed work` | **Heavy** | About 45 to 60 minutes |

**How I got 45 to 60 minutes:** `extra.json` holds 219 searches. By file dates, about 150 of them were finished in 24 minutes with twelve workers, or 6 a minute. The new run needs 10 noise settings × 3 fingers × 10 jobs = 300 searches, so 300 / 6 = 50 minutes. Its 900 score blocks add about 2 to 3 minutes, at the stored 400 or so a minute.

## 9.6 Expected by hand

**On the torque axis** (the part of the phase currents that makes torque), slow noise counts × 0.8165. Fast noise counts × 0.8165 × √(1571 / 15000) = 0.264.

| Slow \ fast, mA per phase | 14.1 | 28.2 | 47.3 |
|---:|---:|---:|---:|
| 0 | 3.7 | 7.5 | 12.5 |
| 2 | 4.1 | 7.6 | 12.6 |
| 4 | 5.0 | 8.1 | 12.9 |
| 6 | 6.2 | 8.9 | 13.4 |
| 8 | 7.6 | 9.9 | 14.1 |

**A milliamp of fast noise does less harm than a milliamp of slow noise, so these totals are not enough.** I therefore ask how much slow noise costs the same points as 47.3 mA of fast noise. All inputs are on the SHOWDOWN page.

- **Five objects:** fast 47.3 mA costs 4.1 points. Slow 6.0 mA costs 0.3 and 10.1 mA costs 4.9. So it equals 6.0 + (3.8 / 4.6) × 4.0 = **9.4 mA slow**, a ratio of 5.0.
- **Bare wall:** fast 47.3 mA costs 3.5 points. Slow 6.0 mA costs 1.5 and 10.1 mA costs 18.0. So it equals 6.0 + (2.0 / 16.5) × 4.0 = **6.5 mA slow**, a ratio of 7.3.

If powers add, the slow limit that is left is √(limit² − equal²):

| Fast noise per reading | Five objects (8 mA alone) | Bare wall (6 mA alone) |
|---:|---:|---:|
| 14 mA | √(64 − 7.9) = **7.5 mA** | √(36 − 3.7) = **5.7 mA** |
| 28 mA | √(64 − 31.8) = **5.7 mA** | √(36 − 14.9) = **4.6 mA** |
| 47 mA | 9.4 > 8: **none** | 6.5 > 6: **about none** |

The bare-wall "none" is too harsh as a sum: with 47 mA of fast noise alone, the stored verdict there is still a tie. So the true limit lies a little above zero, or the 6 mA is a little low. Only the run can say.

- **This corrects the fix list's single "4 to 6 mA".** That fits only the middle of the range. The page expects 14 to 48 mA per reading for a real c1, so the answer runs from "hardly changed" to "no room at all".
- **The page already hints at it.** At 47 mA of fast noise alone, the pooled verdict on five objects is "unresolved", not a tie. On the bare wall the interval ends at −4.6, 0.4 points inside the limit.
- **Confidence:** medium for the direction, low for each figure. The limits are good to a few milliamps, and "powers add" is an assumption.

**It also touches the what-if study.** That study divides fast noise by 9.7 before adding it to slow noise. My ratios are 5.0 and 7.3, so it may be too kind to a noisy c1. Its own what-if row "fast noise hurts twice as much" makes a mixed plan the cheapest with free time.

**What would change our advice:**

- A tie at 8 mA slow with 28 mA fast: the fast part hardly matters, and the 6 to 8 mA may stand as written.
- No tie at 2 mA slow with 14 mA fast: then a c1 at the quiet end of our estimate also fails. A finger board with larger sense resistors would move from "maybe" to the default plan for gentle fingertips.

## 9.7 What stays unproven

- Whether Revision E gains from damping in its drive. It needs that mode first.
- Revision E still borrows fresh damping from the simulator, and its readings are still 33 µs too old. Those are separate repairs, and they work in opposite directions. If they land first, the "reve" reference rows must be run after them.
- The noise of a real c1. Nobody has measured it, or how much of it is slow.
- I could not check that the vendor and Revision E libraries behave the same in one process under `mixed.py`. The existing `extra.py` mixes them in the same way.

---

# Repair 10: the what-if study

## 10.1 The fault

1. When the reset line is dead but its fix works, the study still adds 28 mm to the leg and 15 mm to the arm, although it has already charged the fix.
2. When the line *and* the fix are dead, nothing can stop the drive, but the watcher is still credited with catching runaways.

**Published sentences affected:**

| Sentence | Page |
|---|---|
| "If it is free, the bought drive has only a thin lead" and every table | [SHAKE](../../topics/SHAKE.md) |
| "it is close to a toss-up", the 59 / 21 / 14 / 6% column, "only $900 behind", "83 to 85%" | [RECOMMENDATION](../../RECOMMENDATION.md) |
| The table "Which fix works" (58, 53, 34 and 59%) | SHAKE, [WEAKOUT](../../topics/WEAKOUT.md) |

The headline for paid time, 94%, is expected to stand.

### Findings

| Claim | Value | Source | Type, confidence |
|---|---|---|---|
| The added distance ignores the fix | 28 × 1 = 28.0 mm on the leg; 28 × 16.4 / 30.5 = 15.06 mm on the arm | `studies/shake/model.py:139` | Code reading, high |
| The hand check repeats it | `28 * near if reset_fails` | `studies/shake/by_hand.py:47` | Code reading, high |
| The 28 mm comes from another failure | 92.0 − 64.3 = 27.7 mm, with a dead reset lead but a working supply cut, one fault, no fix | `studies/watcher/results/summary.json`, read by the [second reviewer](../code-studies/shake-REVIEW.md) | Our simulation, high |
| The watcher counts as 97.6% working in every draw | `1 - p * (1 - DEAD) * watched`, with no look at `reset_ok` or `fix_ok` | `model.py:153`, `:158`; `by_hand.py:50-51` | Code reading, high |

**Every copy:** `model.py` and `by_hand.py`. Three programs call the model and need no edit: `studies/shake/study.py`, `studies/weakout/credit.py` and `studies/fresh2/again.py`.

**Leave the closed actuator alone.** Line 139 always charges it 28 mm. That is the case the number was measured for: no reset lead, working supply cut.

## 10.2 Tests to write first

All go in `tests/test_shake.py`, class `Hand`.

```python
    def test_a_repaired_reset_line_costs_no_distance(self):
        """The 28 mm was measured with a dead reset lead, no repair and a working supply cut. Once the fix works, the drive stops as with a good line."""
        for c in ('arm', 'leg'):
            for r in ('stock', 'sense'):
                f = lambda **k: float(M.travel(M.likely(brake_ms=28., notice=1., inertia=.00031, **k), c, r)[0])
                self.assertAlmostEqual(f(reset_ok=0, fix_ok=1) - f(), 0, places=9, msg=(c, r)); self.assertGreater(f(reset_ok=0, fix_ok=0) - f(), 15)

    def test_a_stop_that_cannot_work_catches_nothing(self):
        """Without a watcher: (0.0384 + 0.0060 + 0.00285 + 0.013 + 0.00075) x 0.9 = 0.0549 runaways in 500 h. With one that works: 0.0124."""
        dead = M.likely(reset_ok=0, fix_ok=0); rate = lambda v, r, w: float(np.ravel(M.runaways(v, r, w))[0])
        for r in ('stock', 'sense'): self.assertAlmostEqual(rate(dead, r, True), rate(dead, r, False), places=12, msg=r)
        self.assertAlmostEqual(rate(dead, 'stock', True), .0549, delta=.0001); self.assertAlmostEqual(rate(M.likely(reset_ok=0), 'stock', True), .0124, delta=.0001)
        for r in ('fork', 'custom'): self.assertEqual(rate(dead, r, True), rate(M.likely(), r, True))      # they do not use this line

    def test_dead_and_repaired_reset_lines_by_hand(self):
        """Four draws of each kind against by_hand.py, to the dollar. The eight draws of the test above need not hold a dead fix."""
        v = M.draw(4000); x = M.losses(v)['robot'][M.PLANS.index(('stock',) * 3)]
        for fix in (1., 0.):
            at = np.flatnonzero((v['reset_ok'] < .5) & (v['fix_ok'] == fix))[:4]; self.assertEqual(len(at), 4)
            for i in at: self.assertLess(abs(B.robot({k: float(a[i]) for k, a in v.items()}, 'stock', M.FIT, M.BRAKE, M.ARM_SLOW) - float(x[i])), 1, (fix, i))
```

| Test | Today | After |
|---|---|---|
| Repaired line, added distance | **15.06 mm (arm), 28.00 mm (leg)**: red | 0.00 mm |
| Dead stop, runaways with a watcher | **0.0124 per 500 h**: red | 0.0549, the same as without |
| Working fix, runaways with a watcher | 0.0124 | 0.0124 |
| Against `by_hand.py` | Green, because both share the bug | Green. **Red if only one file is repaired** |

**The sum for 0.0124:** set-up 0.0384 × (1 − 0.81 × 0.976) = 0.00804. Operator 0.0060 × (1 − 0.4 × 0.976) = 0.00366. Wiring 0.00285 × (1 − 0.9 × 0.976) = 0.00035. Bugs 0.013 × 0.1216 = 0.00158. Board flaws 0.00075 × (1 − 0.855 × 0.976) = 0.00012. Total 0.01375 × 0.9 = 0.0124.

**One more, in class `Report`.** It checks the stored results:

```python
    def test_a_changed_copy_never_wins_by_distance_alone(self):
        """A bought drive and a changed copy have the same faults and distances unless neither the line nor its fix works."""
        for c in ('arm', 'leg'): self.assertEqual(OUT['why_fork'][c]['only_too_far'], 0, c)
```

Today `results.json` holds 0.396 on the arm and about 0.61 on the leg. After the rerun it must be exactly 0.

## 10.3 The repair

Both faults in one change. One alone tilts the result by $870 to $2,050.

**`studies/shake/model.py:22`**, a new step, so that the older versions can still be replayed.

Old:
```python
boards='Both stop boards, and their slower brake')
```
New:
```python
boards='Both stop boards, and their slower brake', stop='A repaired reset line costs no distance, and a stop that cannot work catches no runaway')
```

**`model.py:139`**

Old:
```python
    late = (ARM_SHARE if c == 'arm' else 1.) * NO_RESET * ((v['reset_ok'] < .5) if r in ('stock', 'sense') else 1. if r == 'closed' else 0.)
```
New:
```python
    dead = (v['reset_ok'] < .5) & ((v['fix_ok'] < .5) | ('stop' in OLD))      # before step 11 a repaired line was charged too
    late = (ARM_SHARE if c == 'arm' else 1.) * NO_RESET * (dead if r in ('stock', 'sense') else 1. if r == 'closed' else 0.)
```

With both dead the 28 mm stays. The joint already counts as worthless there, so it costs nothing, and a failed protection never shortens a distance.

**`model.py:158`**

Old:
```python
    f, own = v['common_faults'], r == 'custom'; seen = lambda p: 1 - p * (1 - DEAD) * watched
```
New:
```python
    f, own = v['common_faults'], r == 'custom'; works = 1. if 'stop' in OLD or r not in ('stock', 'sense') else 1. - ((v['reset_ok'] < .5) & (v['fix_ok'] < .5))      # nothing can end a runaway, so the watcher catches none
    seen = lambda p: 1 - p * (1 - DEAD) * watched * works
```

**`studies/shake/by_hand.py`**, four edits. The hand check should state the rule in its own way, not copy the formula.

| Line | Old | New |
|---|---|---|
| 43 | `reset_fails = not own and not v['reset_ok']` | `reset_fails = not own and not v['reset_ok']; stops = 0. if reset_fails and not v['fix_ok'] else 1.      # can anything outside still stop this drive?` |
| 47 | ` + (28 * near if reset_fails else 0.)` | delete. Where nothing stops the drive the joint is worthless at any distance |
| 48 | `or reset_fails and not v['fix_ok'];` | `or not stops;` |
| 51 | `miss(1)` | `miss(stops)` |

On line 50 the last factor concerns own boards only. There `stops` is 1, so it does not change.

**`studies/shake/params.csv`, the line `allow_mm`** (added by the second reader)

Old:
```
allow_mm|40|100|250|log|owner|70|judged
```
New:
```
allow_mm|40|100|250|log|owner|high|judged
```

**Why.** The column "toward" names the value that hurts our conclusion most. `test_every_push_goes_against_us` checks it against both ends and the likely value, with $60 of slack. 70 mm was worst *because of the fault*: there the wrongly added 15 mm pushed many bought arms over the limit. Once that is gone, a wide allowance hurts most. A copy or Revision E is then usable in the draws where the bought drive cannot be stopped.

Hand sums, change in "copy lead plus Revision E lead" against a robot on which every joint fails:

| All draws set to | Added distance, today only | Bought drive cannot be stopped | Revision E goes less far (arm) or further (leg) | Today | After |
|---|---:|---:|---:|---:|---:|
| Allowance 70 mm | −$6,100 | −$2,600 | −$3,900 | −$12,600 | **−$6,500** |
| Allowance 250 mm | −$1,000 | −$8,500 | +$300 | −$9,200 | **−$8,200** |
| Brake 18 ms | −$5,000 | −$5,500 | +$300 | −$10,200 | **−$5,200** |
| Brake 28 ms | −$4,100 | −$4,100 | −$1,300 | −$9,500 | **−$5,300** |

- **Allowance:** 250 mm becomes worse for us than 70 mm by about $1,700. The test would go red.
- **Brake time:** 18 and 28 ms come out within about $100. My sums cannot decide that one. If the test names `brake_ms`, set its "toward" to the value the test finds worst.
- **How good these sums are:** against the stored single-input runs they were within $200 for the copy between 40 and 250 mm ($4,780 against $4,611) and within about $700 elsewhere. Medium confidence for the allowance, low for the brake.
- **This is not loosening.** The test and its $60 stay. Only the claimed worst value moves, and it moves against us.
- Also correct the two sentences that name the allowance as a middle value: the docstring of `toward` in `study.py:63-64` and that of the test (`test_shake.py:184-185`).
- **The push tables in SHAKE then change for two reasons.** Say both in the STATUS entry.

**`tests/test_shake.py`:** no old test needs loosening, given that line. `test_travel_against_watcher` and `test_the_published_shares_come_back_under_the_old_rules` keep working. The first uses a good reset line. The second replays with every step old, including the new one.

## 10.4 Stored results, hashes and locks

| Item | What happens | How |
|---|---|---|
| `studies/shake/results.json` | Retired | Rerun. The rows "published" to "boards" under `changes` must come back **identical**. If not, the replay is broken |
| `studies/shake/published.json`, `data.json`, `arm_weak.json` | Stay | They are the old version and the inputs |
| SHAKE tables | Retired. Both "changes" tables gain a row 11 | `report write` |
| SHAKE text | Retired in part. Tests hold the eight average costs. Other sentences are not tested | Read lines 1 to 11, 202 to 211, 284, 341 and 434 by eye |
| `studies/weakout/results/credit.json` | Retired. `test_neither_is_shake` compares it with `results.json` to 9 decimals and will go red | Rerun, then edit the small tables in SHAKE and WEAKOUT |
| `studies/fresh2/again.py`, dictionary `PUBLISHED`, `results/again.json`, `results/numbers.json`, `published.py` | Hold 94, 59, 1, 21, 53, 28, 83 and 85 | First correct the pages, then `PUBLISHED`, then rerun. **Do not widen `allowed()`** |
| STATUS log | Gets a new entry | Say what was wrong, old number, new number |

I found no hash or version stamp on this study. So nothing warns a reader that a stored result is older than the code. Copy `results.json` aside first: the branch checked out today does not track the folder, though `independent-commercial` holds the same file.

## 10.5 What to rerun

All light, one after another.

| Command | Time |
|---|---|
| `bin/light python3 -B -m studies.shake.model` | About 55 s, by the study's note |
| `bin/light python3 -B -m studies.shake.report write` | Seconds |
| `bin/light python3 -B -m studies.weakout.credit` | About 30 s, by its note |
| `bin/light python3 -B studies/fresh2/again.py`, then `published.py` and `tables.py` | About 10 s for the first |
| `tests.test_shake`, `tests.test_weakout_credit`, `tests.test_fresh2` | No stored time |

No simulation of a joint is needed.

## 10.6 Expected by hand

**Distance.** Today a dead line happens in 20.33% of draws. After the repair only both-dead draws count, a share of 0.1933 of those.

| Beyond the allowance, bought drive | Copy, stored | Today, stored | After, by hand |
|---|---:|---:|---:|
| Arm | 19.55% | 22.32% | 19.55 + 2.77 × 0.1933 = **20.1%** |
| Leg | 82.73% | 84.50% | 82.73 + 1.77 × 0.1933 = **83.1%** |

So "83 to 85%" becomes 83 to 84%.

**Money, with free time:**

- Distance: (2.24 + 1.43)% of draws × about $55,600 = **$2,040** less for the bought drive. Arm $1,240, leg $800.
- Watcher: 0.2033 × 0.1933 = 3.9% of draws × 5.19 periods of 500 h × $85,700 × 0.050 more runaways = about **$870** more. This is an upper figure, half on each joint class.
- Net: about **$1,170** less.

| Bought drive leads, on average, free time | Today, stored | After, by hand |
|---|---:|---:|
| Changed copies everywhere | $1,677 | about **$2,850** |
| Revision E everywhere | $7,790 | about $8,960 |
| Revised finger board everywhere | $6,110 | about the same: it uses the same reset line |
| **The best mixed plan** | **$897** | **$900 to $1,700** |

- **The last row is the one that matters, and the reviews did not work it out.** The stored file does not name that mixed plan. If it has copied arms, the bought drive gains 1,240 − 435 = $805 on it. If its arms and legs are bought drives, it gains nothing.
- **Shares:** wins of a changed copy should fall. The first reviewer's hand figures, which leave out the watcher part, are from 4.0% towards 2.4% on the arm and from 1.6% towards 0.6% on the leg. I have no hand figure for the free-time 59%, except that it should rise a little.
- **Watcher not worth its false stops** (`watcher_left_off`, in the stored file but in no table): 5.8% of draws on the arm should become 5.8 + 3.9 × 0.942 = 9.5%, and 11.0% on the leg about 14.5%. In the dead draws the watcher saves nothing, so any false stop is too dear. A cheap check that the second edit works.
- **"Reset line and its fix"** should become worth more than its stored $1,962, because a dead stop now also costs runaways.
- **Paid time:** the lead is about $59,000 over changed copies and $31,200 over the best other plan. A shift of about $1,200 cannot turn that round.

**What would change our advice:**

- Any other plan cheapest on average with paid time. That would also suggest an error in the repair.
- A mixed plan cheapest with free time. Then "buying still leads" must go, and the page should name that plan.
- The free-time lead moving by more than $2,050 in either direction. Then something else changed as well.

**"Close to a toss-up" should stay.** A lead of $900 to $1,700 on $88,000 is 1 to 2%, and it rests on our guesses.

## 10.7 What stays unproven

- **Four more upheld faults remain in this study:** the shorter distance for a watcher that is switched off, shared random numbers in the push table, finger points that are not jobs, and mixed plans counted as "custom". Do not publish a final free-time figure before those.
- **This repair makes the second of them matter more.** With shared numbers, a full push fails the line and its fix together in 40% of draws instead of 16%. Those draws now also cost runaways. So the last two columns of the push table will look worse than they should until that fault is repaired too.
- **How far a joint goes when both stops fail.** Nobody ran it. The study calls such a joint worthless.
- **Whether a fix is as quick as the reset line.** The repair assumes it. If the fix is slower, `params.csv` should say by how much.
- **The brake alone might end some runaways** even with a dead stop. So 0.0549 may be too harsh on the bought drive.
- **Own boards can never fail their bench stop test** in this model. That is kind to them, and is an assumption to state, not a bug.
- **The distances are for 8:1 gears.** The leg we recommend has 15:1.
- All prices and chances are our judgement.

---

## Experiment card

- **Question:** how much slow noise can a bought finger drive bear when fast noise is there too?
- **Why it matters:** it decides between a stock c1 and a revised finger board.
- **Method:** `mixed.py` above, with the forecast written down first.
- **Expected by hand:** 7.5 and 5.7 mA at 14 mA fast; 5.7 and 4.6 mA at 28; none at 47. Five objects first, bare wall second.
- **Would change our minds:** a tie at 8 mA slow with 28 mA fast, or no tie at 2 mA slow with 14 mA fast.
- **Load:** heavy, about 50 minutes. **Priority:** after repair 10 and the light half of repair 9.

**Order of work:** repair 10 with its `params.csv` line, then repair 9 parts 1 to 5, then the −12 sentence and "slow noise alone" on the pages, then the heavy run.

---

## Checked by a second reader

*2026-12-23, by reading and hand sums only. Nothing was run.*

**What was wrong, now corrected above**

1. **"No old test needs loosening" missed a test that will probably go red.** `test_every_push_goes_against_us` holds the worst allowance at 70 mm. That value was worst only because of the fault. The `allow_mm` line in section 10.3 is new.
2. **"Not tracked by Git"** was only true for the branch checked out today.
3. **"None" at 47 mA on the bare wall** was too strong. The stored verdict for that noise alone is a tie.
4. **One page was missing** from the list for "6 to 8 mA": CLAIMS.

**What holds**

- **Old texts:** every quoted old text exists and occurs once, at the line given. That covers `show.py`, `extra.py`, `report.py`, `model.py`, `by_hand.py`, both test files and the SHOWDOWN sentence.
- **Red today, green after:** tests A and B, the two new `Hand` tests for distance and runaways, and the `why_fork` test, each followed line by line. In the last one, both routes get exactly the same distance, so 0 is exact.
- **Test D and test C** are what the page says: one waits for the heavy run, the other guards it.
- **Sums:** 0.0549 and 0.0124, the noise table, the equal-noise ratios, 20.1% and 83.1% all come out again.
- **Run names and hashes:** dropping the two runs leaves the other names and hash inputs unchanged. `mixed.py` counts right: 300 searches, 900 score blocks, 18 mixed runs.
- **The faults are removed, not hidden.** A refusal now stops the program. In repair 10 the bought drive gets better in one place and worse in the other.
- **Cards 5, 7, 14, 15 and 16:** no clash found. They change the joint programs, the drive firmware and the rig. None names a file edited here. The finger study also loads its own frozen copy of the moteus library, so a firmware card cannot change these replays. If a card also edits STATUS, merge that page by hand.

**What still needs a run**

- `test_every_push_goes_against_us` after repair 10, for the allowance and above all for the brake time.
- The replay rows "published" to "boards", which must come back identical.
- `extra save`: it needs all its blocks in `build/showdown/extra`. The folder exists, but I did not check that it is complete.
- `mixed.py`, which has never been started.
- All dollar figures. They are hand sums from stored averages.
