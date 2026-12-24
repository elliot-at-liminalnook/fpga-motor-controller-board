# Repair 16: the test foundations (S1 to S6)

**Repair the test runner first. A green run today can hide skipped tests, a failed first attempt and results older than the code.** The runner, two page checks and three judges need no new simulation. Only the fingerprint repair asks for a heavy rerun, and it can wait until the other repairs have changed the joint.

**New finding, by reading stored rows:** more simulated robots were still tipping at the end than the test plan says. Under our rule with a whole-leg cut there are two in the published tables, one of them at 1.0 m/s. Under "lower the hands" there are four.

Written on 2026-12-23 by reading only. **Nothing was run, no code was changed and no checksum was recomputed.** "Green today" and "red today" are predictions. The test code below was never executed. All project numbers are **our simulation** or estimates.

Paths start at `independent/commercial/`. Pages start at `docs/independent-commercial/`. The plan is [tests/PLAN.md](../tests/PLAN.md), section 1.

**Words**

- **Suite:** one file of tests.
- **Skip:** a test that says "not today" and is not run.
- **Stamp:** a checksum of the files that decided a result. If a file changes, the stamp no longer fits.
- **Judge:** the code that turns a run into "fell" or "held".
- **Plant:** a mistake put in on purpose, to prove that a test can fail.
- **File test:** reads stored rows and simulates nothing.

## Order of work

| Step | Weakness | Today | Load | Retires results |
|---|---|---|---|---|
| 1 | S2, runner | Red | light | none |
| 2 | S6, limits typed twice | Green; proved by plants | light | none |
| 3 | S4, judges | ROBOTSTOP red, others green | light | none; page counts change |
| 4 | S5, both directions | Green; proved by plants | light | none |
| 5 | S3, wrong sentence and page marks | Red | light | none |
| 6 | S1, stamps | New stamp and ROBOTSTOP red, joint green | light to add, **heavy** to refill | see section 6 |

---

## 1. S2: tests that did not run

**The fault.** `bin/check` prints `pass` for a suite whose tests were all skipped, and it tries each suite three ways, so a later success hides an earlier failure. `studies/fresh/suites.py` names the skips but still ends with "success", and it also retries.

**Published sentence affected.** `STATUS.md` 113: "All 14 test suites pass, run with one command". Every later "tests pass" rests on the same runners.

### Test first

In `tests/test_fresh.py`. Change the import line, then add three methods to class `Runner`.

Old:
```python
import json, math, tempfile, unittest
```
New:
```python
import contextlib, io, json, math, sys, tempfile, types, unittest
from unittest import mock
```

```python
    def ended(self, verdict, *more):
        """Exit code and printed text of the runner when its only suite ends with this verdict."""
        r = dict(ran=3, skipped={'part': 1, 'NOTHING TESTED': 3}.get(verdict, 0), failures=int(verdict == 'FAIL'), errors=0, ok=verdict != 'FAIL', reasons={}, seconds=0., verdict=verdict)
        with mock.patch.object(suites, 'find', lambda: ['a']), mock.patch.object(suites, 'run', lambda n, log: dict(r)), mock.patch.object(sys, 'argv', ['suites.py', *more]), contextlib.redirect_stdout(io.StringIO()) as o:
            return suites.main(), o.getvalue()

    def test_a_skipped_test_is_not_a_success(self):
        V = ('pass', 'part', 'NOTHING TESTED', 'FAIL'); a = [self.ended(v) for v in V]
        self.assertEqual([c for c, _ in a], [0, 1, 1, 1]); self.assertEqual(['INCOMPLETE' in t for _, t in a], [False, True, True, False])
        self.assertEqual([self.ended(v, '--allow-skips')[0] for v in V], [0, 0, 0, 1])

    def test_a_failure_is_not_rescued_by_another_starting_folder(self):
        """The first attempt ends badly, the second would pass. Only a suite that could not be loaded may be cured by the second folder."""
        out = lambda s, c: types.SimpleNamespace(stdout='', stderr=s, returncode=c); good = out('Ran 3 tests in 1s\n\nOK\n', 0)
        bad = dict(assertion=('Ran 3 tests in 1s\n\nFAILED (failures=1)\n', 1, 'FAIL'), exception=('Ran 3 tests in 1s\n\nFAILED (errors=1)\n', 1, 'FAIL'), timeout=('', 124, 'FAIL'),
                   folder=('ImportError: Failed to import test module: x\n\nRan 1 test in 0s\n\nFAILED (errors=1)\n', 1, 'pass'))
        for n, (text, code, want) in bad.items():
            with self.subTest(n), mock.patch.object(suites.sp, 'run', side_effect=[out(text, code), good, good]): self.assertEqual(suites.run('tests.test_fresh', None)['verdict'], want)
```

| Number | Today | After |
|---|---|---|
| Exit codes for pass, part, nothing tested, fail | 0, 0, 0, 1 | 0, 1, 1, 1 |
| The same with `--allow-skips` | the option does not exist: exit 2 | 0, 0, 0, 1 |
| Failed assertion, then success | pass | FAIL |
| Exception inside a test, then success | pass | FAIL |
| Time limit reached, then success | pass | FAIL |
| Suite could not be loaded, then success | pass | pass |

### Repair

`studies/fresh/suites.py`, function `run`. Old:
```python
        if r['ok']: break
    r, text = best
```
New:
```python
        if r['ok'] or not AWAY.search(p.stderr): break      # a failure, an exception or a timeout is an answer. Only a suite that did not load may be tried from another folder
    r, text = best if AWAY.search(p.stderr) else (r, p.stdout + p.stderr)
```
After the line `SKIP = re.compile(...)`, add:
```python
AWAY = re.compile(r'Failed to (?:import test module|access attribute)')      # what unittest prints when a suite cannot be loaded from this folder
```
Both phrases are in Python's own `unittest/loader.py`, lines 39 and 172. The first one also stands in a stored log of ours. A suite with a broken import fails from all three folders, so it stays red.

Function `main`. Old:
```python
    a.add_argument('--out'); a.add_argument('--log', default=str(TOP / 'build/fresh/logs')); a = a.parse_args()
```
New:
```python
    a.add_argument('--out'); a.add_argument('--log', default=str(TOP / 'build/fresh/logs')); a.add_argument('--allow-skips', action='store_true', help='for a copy without the built libraries'); a = a.parse_args()
```

Old:
```python
    return 1 if count['FAIL'] else 0
```
New:
```python
    holes = count['part'] + count['NOTHING TESTED']
    if holes: print(f'INCOMPLETE: {holes} suites skipped {skipped} tests')
    return 1 if count['FAIL'] or (holes and not a.allow_skips) else 0
```

`bin/check`, whole file. It becomes a short name for the same runner, so there is one set of rules:
```bash
#!/usr/bin/env bash
# Every test suite, at most eight at once. Fails if one fails or skips a test. SPDX-License-Identifier: MIT
cd "$(dirname "$0")/.." || exit 2
export RTIMEOUT=${RTIMEOUT:-280}
exec python3 -B studies/fresh/suites.py --jobs 8 --log build/check "$@"
```
Each suite still goes through `bin/light`. The log names change from `tests_test_x.log` to `tests.test_x.log`. No script was found that reads them.

**Comments to change with it:** `suites.py` 3 and 39 describe the old `bin/check`.

**Pages to change with it:** `README.md` 64, `topics/FRESH.md` 41 and 72 say that `bin/check` hides skips. `README.md` 61 to 63 needs `--allow-skips` for a clean copy: the last stored clean copy had 35 of 116 suites with skips and 7 failures (`studies/fresh2/results/clean.json`).

**A skip that hides an old result.** `tests/test_package.py` 10 and `tests/test_package_runs.py` 10 skip when their inputs **changed**. That is the moment they matter. After this repair such a skip turns the whole run red. Do not refresh `studies/package/inputs.json` with `--lock` to silence it: `--lock` does not check that the results are newer than the inputs.

**Old programs.** `tests/test_falsestop.py` 12 and `tests/test_guardpack.py` 17 build only when a program is **missing**. After an edit, the old program is tested. Repair 11 gives GUARDPACK a stamp. Use the same pattern for FALSESTOP: `build.sh` writes a checksum of its sources beside the programs, and `setUpModule` builds when it differs.

**Not covered:** a test that is never written, or one that returns early without a skip.

---

## 2. S6: one limit typed in several places

**The fault.** The stop board's C program repeats limits from `studies/stopspec/limits.json` by hand, some without a name. A changed limit in one place would not be noticed.

**Published sentence affected.** None is wrong today. By hand all 25 comparisons in the test, and the grip time, agree. `studies/package/spec.py` 71 and 72 hold other numbers, 20 ms and 3 ms, but that is not a typing error: see "PACKAGE" below.

### Test first

In `tests/test_boardfirmware.py`, after class `Small`. It needs no build.

```python
class Limits(unittest.TestCase):
    """Every limit typed into the C program against the list it came from. One step is 0.5 ms; the joint watcher counts in 1 ms."""
    def differ(self, c, h):
        from independent.commercial.joint.outside import boards, data
        T = {k: v['value'] for k, v in json.loads((board.bm.TOP / 'studies/stopspec/limits.json').read_text())['limits'].items()}; B = boards.LIMITS
        block = c.split('const sb_cfg sb_default = {')[1].split('};')[0]
        def num(pattern, text, times=1):
            x = re.findall(pattern, text)
            if len(x) != times or len(set(x)) != 1: raise AssertionError(f'{pattern}: found {x}, expected {times}')
            return float(x[0])
        D = lambda n: num(rf'\.{n} = \{{?([\d.]+)', block); S = lambda n: .5 * num(rf'#define {n} (\d+)u', h)
        pairs = {
            'volts': (D('volts'), T['drive_check_V']), 'clamp_on_v': (D('clamp_on_v'), T['clamp_on_V']), 'clamp_extra_a': (D('clamp_extra_a'), T['clamp_extra_A']),
            'ratio_low': (D('ratio_low'), T['reset_ratio_low']), 'ratio_high': (D('ratio_high'), T['reset_ratio_high']), 'hot_a': (D('hot_a'), T['brake_hot_A']), 'short_a': (D('short_a'), T['brake_short_A']),
            'lapse_us': (D('lapse_us') / 1e3, T['health_lapse_ms']), 'charge': (.5 * D('charge'), T['precharge_ms']), 'settle': (.5 * D('settle'), T['brake_settle_ms']), 'full': (.5 * D('full'), T['brake_open_ms']),
            'track': (D('track'), B['track']), 'fast': (D('fast'), B['fast']), 'over': (D('over'), B['over']), 'cross': (D('cross'), B['cross']), 'amps': (D('amps'), B['amps']),
            'ratio': (D('ratio'), data.RATIO), 'r_ohm': (D('r_ohm'), data.R_SET),
            'T_ASK': (S('T_ASK'), T['ask_drive_ms']), 'T_MUTE': (S('T_MUTE'), T['bus_quiet_ms']), 'T_HOLD': (S('T_HOLD'), T['brake_to_reset_ms']), 'T_CUT': (S('T_CUT'), T['reset_to_cut_ms']),
            'clamp time': (.5 * num(r's->n_extra > (\d+)', c), T['clamp_time_ms']), 'host quiet': (num(r'w->poll_age > (\d+)\)', c), T['host_quiet_ms']), 'calm': (num(r'w->stop_age < (\d+)', c), T['brake_to_reset_ms'])}
        bad = [k for k, (a, b) in pairs.items() if abs(a - b) > 1e-6 * max(1, abs(b))]
        if num(r'w->stop_age >= (\d+)', c, 2) != math.ceil(T['brake_grip_ms']): bad.append('grip')
        return bad

    def test_the_program_and_the_list_agree(self):
        c, h = ((HERE / 'fw' / n).read_text() for n in ('stopboard.c', 'decide.h')); self.assertEqual(self.differ(c, h), [])
        for old, new, name in (('.cross = .065f', '.cross = .65f', 'cross'), ('.hot_a = 1.45f', '.hot_a = 14.5f', 'hot_a'), ('s->n_extra > 40', 's->n_extra > 80', 'clamp time')):
            with self.subTest(name): self.assertEqual(c.count(old), 1); self.assertEqual(self.differ(c.replace(old, new), h), [name])
```
Add `math` to that file's import line.

| By hand | Program | List |
|---|---|---|
| Reset to cut | 8 steps × 0.5 ms = 4 ms | 4.0 ms |
| Brake to reset | 90 × 0.5 ms = 45 ms | 45.0 ms |
| Clamp time | 40 × 0.5 ms = 20 ms | 20.0 ms |
| Brake opens | 280 × 0.5 ms = 140 ms | 140.0 ms |
| Grip | 32 × 1 ms | 31.85 ms, rounded up |

**Number it must show:** no differences today and after. The three plants must each be named.

**Why the clamp plant matters.** The braking resistor takes 37.8² V² / 1 Ω × 0.020 s = 28.6 J. At 40 ms it takes 57 J, inside the 50 to 72 J range of the plan's rating.

### Repair

**Do not rename the bare numbers now.** The plan expected this test to stay red until they have names. A pattern that must match an exact number of times does the same job without touching the program. Renaming changes the program's checksum and retires seven stored files: `proof`, `mutants`, `unnoticed`, `search`, `flips`, `emulator` and `injoint`. Name them when [repair 05](05-board-false-resets.md) changes the program anyway.

**PACKAGE: do not change the 20 ms and the 3 ms.** An earlier version of this page did, and that would have hidden a fault.

- PACKAGE's stored runs really used them. `studies/package/runs.py` 59 passes `df.QUICK` and `df.HELD`. `studies/faults/defend.py` 26 and 31 set those to a 20 ms brake and a cut 3 ms after the reset.
- So those runs had a faster brake than the 24.28 to 31.85 ms of the shared list. New words beside old runs would claim a brake that was never simulated.
- `topics/PACKAGE.md` 35 already says that its stops are too short for this reason.
- [Win 3](../guide/apply/win-03.md), edit F1, gives line 71 the honest words: "The stored runs used ... closed 20 ms after the order". Leave that line to win 3.
- Line 72 gets the same treatment. Old: `then cut the supply 3 ms later`. New: `then cut the supply. The stored runs cut it 3 ms after the reset, the stop board 4 ms`. Then run the study's own command, which writes `spec.json`.

**With other repairs.** [Repair 06](06-hidden-runaway.md) removes the line with `w->stop_age < 45`. The entry `calm` then stops the test with "found []". Delete that entry in the same change, not before: the 45 ms is then no longer in that rule. `T_HOLD` still checks the other 45 ms. Repair 05 moves the 0.23 ms health limit to 0.5 ms. The test stays green only if the program and `limits.py` change together, which is its purpose. Win 16 adds lines to the same C file. By its text it repeats none of the patterns counted here.

**Not covered:** the second to fourth joint's gear ratio and resistance, because the pattern reads the first of four. Limits without an entry in the list, such as the 60 ms settling time, the 28 V and 14 V rail limits and the 1.5 V below the clamp. GUARDPACK's own copy of settings and LANDCATCH's motor constants were not fully compared. Agreement also does not show that a limit is right.

---

## 3. S4: judges that no test checks

**The fault.** Several judges are never shown a made-up run with a known answer. ROBOTSTOP's judge knows only "fell" and "not fell", so a robot that is still tipping after 4 s counts as standing.

**Published sentences affected.** `topics/ROBOTSTOP.md` 3, 49, 51 and 116, `RECOMMENDATION.md` 72 and `STATUS.md` 143: "22 of 76", "19 of 80" and "23 of 39".

### 3a. ROBOTSTOP: "still moving"

Each stored row already holds the lean at the end (`end`, rad), the largest lean (`tilt`, rad) and the body speed at the end (`v`, m/s). **No rerun is needed.** The limit of 0.10 m/s is the plan's choice.

**Test first**, in `tests/test_robotstop.py`, class `Page`:
```python
    def test_a_robot_that_still_moves_is_not_called_standing(self):
        z = lambda fell, v: T.ending(dict(fell=fell, v=v)); self.assertEqual([z(1.2, 2.), z(None, .54), z(None, .10), z(None, .099)], ['fell', 'still moving', 'still moving', 'standing'])
        n = {}
        for r in T.both('final'):
            if r['rule'] != 'carry on' and T.ending(r) == 'still moving': k = r['task'], r['wiring'], r['rule']; n[k] = n.get(k, 0) + 1
        L, S = 'one per limb', 'a switch per joint'
        self.assertEqual(n, {('step', L, 'settle'): 1, ('step', L, 'settle, lower hands'): 1, ('lift', L, 'settle, lower hands'): 3, ('step', L, 'all brake'): 8, ('step', S, 'all brake'): 8, ('step', S, 'hold still'): 1, ('lift', S, 'hold still'): 2, ('crouch', S, 'hold still'): 1})
        self.assertEqual(sorted(r['u'] for r in T.load('wires', 'wiring') if r['wiring'] == L and T.ending(r) == 'still moving'), [1, 37])
```

**Number it must show.** Today: an error, because `ending` does not exist. After: 25 rows in `final`, which is 7 in the first set and 18 in the repeat, counted by reading.

**Rows behind the changed advice**

| File, robot | Task and rule, whole limb cut | Lean at the end | Speed |
|---|---|---|---|
| `final-repeat` 1 | stepping, our rule | 0.414 rad, its largest | 0.54 m/s |
| `wires-wiring` 1 | stepping, our rule | 0.538 rad, its largest | 1.01 m/s |
| `wires-wiring` 37 | stepping, our rule | 0.085 rad, its largest | 0.103 m/s, may only be rocking |
| `final-repeat` 1 | stepping, lower the hands | 0.336 rad, its largest | 0.376 m/s |
| `final-confirmation` 37 | lifting, lower the hands | 0.495 rad, its largest | 0.918 m/s |
| `final-repeat` 13 | lifting, lower the hands | 0.325 rad, its largest | 0.58 m/s |
| `final-repeat` 21 | lifting, lower the hands | 0.391 rad, its largest | 0.687 m/s |

**This corrects the plan.** Its section 2.5 found "robot 1 only" for both rules in the two final files. The three lifting rows were missed. It also did not count the wiring file. One more such row, robot 11 of `news-news`, has a 20 ms late message: 0.425 rad and 0.621 m/s.

**Repair**, `studies/robotstop/study.py`. Before `def tally`, add:
```python
MOVING = .10      # m/s of the body at the end of a run. OUR CHOICE, fixed before the rows were counted (library/tests/PLAN.md 2.5)
def ending(r): return 'fell' if r['fell'] is not None else 'still moving' if r['v'] >= MOVING else 'standing'
```
In `tally`, old:
```python
falls=sum(r['fell'] is not None for r in v), errors=
```
New:
```python
falls=sum(r['fell'] is not None for r in v), moving=sum(ending(r) == 'still moving' for r in v if 'v' in r), errors=
```
In `tables`, old:
```python
    pc = lambda x: f"{x['falls']} of {x['trials']}"; lim
```
New:
```python
    fell = lambda x: f"{x['falls']} of {x['trials']}"; pc = lambda x: fell(x) + (f", {x['moving']} still moving" if x['moving'] else ''); lim
```
Do not call the first one `old`: this function gives that name to a list further down, and `pc` would then break.

A robot that "carries on" is meant to walk, so its count means nothing. Two edits in the line `o['rules'] = ...` keep the old form there:

| Old | New |
|---|---|
| `' \| '.join(pc(n[t,]) for t in (*T4, 'step'))` | `' \| '.join(fell(n[t,]) for t in (*T4, 'step'))` |
| `' \| '.join(pc(a[t, 'one per limb', r]) for t in T4)` | `' \| '.join((fell if r == 'carry on' else pc)(a[t, 'one per limb', r]) for t in T4)` |
| `{pc(a['step', 'a switch per joint', r])}` | `{(fell if r == 'carry on' else pc)(a['step', 'a switch per joint', r])}` |

(In the file the bars have no backslash.)

**Cells that must change, and no others,** counted from the stored rows:

| Table | Cell | New text |
|---|---|---|
| rules | everything brakes, stepping, both wirings | 45 of 76, 8 still moving |
| rules | other drives hold still, stepping, only the bad joint cut | 61 of 76, 1 still moving |
| rules | foot down then stand, stepping | 22 of 76, 1 still moving |
| rules | lower the hands, lifting and stepping | 19 of 80, 3 still moving; 22 of 76, 1 still moving |
| phases | foot in the air: our rule, whole limb; everything brakes | 17 of 39, 1 still moving; 34 of 39, 1 still moving |
| phases | both feet on the floor: everything brakes | 11 of 37, 7 still moving |
| news | after 20 ms, a branch per limb | one more "still moving" |
| wiring | a branch per limb; both legs on one branch | 23 of 39, 2 still moving; 32 of 39, 2 still moving |

- The eight braked robots end at 0.100 to 0.141 m/s, close to our limit. They may only be rocking.
- One of them is stored as exactly 0.100, a rounded number. A limit of 0.101 would drop it.
- `kinds`, `after` and `crouch` have no such robot under any rule. `bumps` has its own count and does not change. It hides 94 rows at 0.10 m/s or more, not yet read one by one.

After the code change, `test_tables_are_the_saved_results` is red until `study report` has written the page.

**New page text.** Keep the words "22 of 76 fell under the same rule" and "19 of 80 lifting robots fell" as they are. `test_numbers_in_the_text` looks for the first. Add behind them: "One more was still tipping when the run ended, so this is a lower limit." The true share, "19 to 41%", counts falls only and needs the same remark. For wiring: "at least 23 of 39; two more were still moving, one of them clearly falling." For lowering the hands while lifting: "at least 19 of 80; three more were still tipping."

`study.py` is outside ROBOTSTOP's stamp, so no result is retired. That is itself a fault: see section 6.

### 3b. HOLDARM

**Test first**, in `tests/test_holdarm.py`, class `Sums`. The drive is off (`gates` 0), or a still arm would count as "works on".
```python
    def test_the_judge_on_made_up_arms(self):
        """0.4 m from joint to hand: 1 rad is 400 mm. The line is 100 mm."""
        t = np.linspace(0, .7, 701); o = np.zeros(701); base = {'t': t, 'j0.q': o}; ramp = t / .7
        arms = dict(still=(o, 'held', 0), rings=(-.05 * (1 - np.exp(-10 * t) * np.cos(80 * t)), 'held', 33.5), sinks=(-.15 * ramp, 'falls', 60), drops=(-.75 * ramp**2, 'falls', 300), over=(-.2525 * np.minimum(1, t / .4), 'falls', 101), under=(-.2475 * np.minimum(1, t / .4), 'held', 99))
        J = lambda q: study.measure({'t': t, 'j0.q': q, 'j0.gates': o, 'j0.gear': o}, base, base, 0., [])
        for n, (q, how, mm_) in arms.items():
            with self.subTest(n): r = J(q); self.assertEqual(r['outcome'], how); self.assertAlmostEqual(r['beyond_mm'], mm_, delta=.5)
        with unittest.mock.patch.object(study, 'at_rest', lambda *a: True): self.assertEqual(J(arms['sinks'][0])['outcome'], 'held')      # the plant: without the rest check this arm passes
```
**By hand.** Ringing: the first low point is at 80 t = π, so t = 39 ms. There 0.05 × (1 + e^-0.393) = 0.05 × 1.675 = 0.0838 rad, times 400 = 33.5 mm. Sinking: 60 mm in 0.7 s is 8.6 mm in the last 0.1 s, over the 1 mm allowed. **Green today and after.** No repair is needed.

### 3c. REVEINJOINT

**Test first**, in `tests/test_reveinjoint.py`, class `Lists`:
```python
    def test_better_worse_and_luck_by_hand(self):
        R = lambda mm: dict(outcome='stopped', first='x', wrong_mm=mm); V = lambda a, b: table.verdict(R(a), R(b))
        self.assertEqual([V(10, 14.9), V(10, 15.1), V(15.1, 10), V(30, 10), V(10, 30), V(30, 90)], [0, -1, 1, 1, -1, 0])
        for (up, down), p in {(1, 7): 18 / 256, (1, 6): 16 / 128, (3, 3): 1., (0, 0): 1.}.items(): self.assertAlmostEqual(table.sign_test(up, down), p, 9)
        with unittest.mock.patch.object(table, 'TIE_MM', 0.): self.assertEqual(V(10, 14.9), -1)      # the plant
```
Import `unittest.mock` there. **By hand:** 1 up and 7 down gives 2 × (1 + 8) / 2^8 = 0.070. **Green today and after.** No repair is needed.

**An open question, not a proven bug.** `bad()` may use the motion since the notice, but `size()` always uses the whole wrong motion. A pair near 25 mm could be judged by two different measures.

### 3d. LANDCATCH

`studies/landcatch/model.py` 111 has a fifth outcome, "hops", that no test shows. Add to `tests/test_landcatch.py`, class `Honest`:
```python
    def test_a_hop_by_hand(self):
        o = {k: np.array(v) for k, v in dict(O_STOP=[-1.] * 4, O_VSTOP=[0.] * 4, O_DRIFT=[0.] * 4, O_HOP=[.011, .009, 0, 0], O_WANDER=[0, 0, .011, .009]).items()}
        self.assertEqual(M.verdict(o).tolist(), ['hops', 'held', 'hops', 'held'])
```
**Green today.** The plan also wants "one hop, then quiet" to count as still, with the hop named beside it. That changes the meaning of the page's "Held still" column. Decide it by itself. Do not mix it into this repair.

---

## 4. S5: zeros without proof that the check was on

**The fault.** A result of "nothing happened" is also what a switched-off check gives. Several rules were tested in one direction only.

**Published sentence affected.** `topics/VIRTUALJOINT.md` 8: "444 of 464 stops still worked." 96 of the 444 carry a fault that never touched the stop: 6 faults × 16 machines. [Repair 03](03-planted-and-still-on.md) handles that sentence.

### Test first: WATCHMORE

In `tests/test_watchmore.py`, class `Rules`. Today's tests plant only upward errors.
```python
    def test_both_directions(self):
        """A torque or an order may be wrong either way. Limits 60 N.m and 0.004 rad."""
        T = dict(torque=60., torque_n=2); O = dict(jump=.004, same=2)
        for s in (1, -1):
            for size, hit in ((59, False), (61, True)):
                x = still(200); x[100:, K['tau']] = (G + s * size) / N; w = when(x, 'torque far from the plan', T); self.assertTrue(101 <= w <= 104 if hit else w == -1, (s, size, w))
            for size, hit in ((.0039, False), (.0041, True)):
                x = still(200); x[100:, K['order_q']] = s * size; self.assertEqual(when(x, 'order jumps', O), 100 if hit else -1, (s, size))
```
**Green today:** `rules.c` 31 and 42 use the absolute value. **Plant:** in a copy, replace `fabs(s->tau - plan)` by `(s->tau - plan)`. The old tests stay green and the new one must fail at minus 61 N·m.

### Test first: FALSESTOP's angle term

The page's first instruction is to know the motor angle to 0.25° (`topics/FALSESTOP.md` 9). `test_the_formula_agrees` sets the angle error to zero, so that term is unchecked. In `tests/test_falsestop.py`, class `Winding`:
```python
    def test_an_angle_error_by_hand(self):
        """0.15 rad wrong at 900 electrical rad/s and 1 A: a gap of 135 rad/s against room of 150 + 0.25 x 0.12 ohm x 1 A / 0.00476 V s = 156.3."""
        with Kit('old'):
            D = dict(hi=np.full((1, 1, 1, 3, 30), -1e9), lo=np.full((1, 1, 1, 3, 30), 1e9)); D['hi'][..., 1, 0] = D['lo'][..., 1, 0] = 900.; o = np.ones((1, 3)); z = np.zeros((1, 1), int)
            m = dict(r=o, psi=o, l=o, dead=o * 0, ang=o * .15, t0=o * 25); f = (Q.share(D, m, np.full((1, 1, 1, 3), 25.), 'own', Q.WIDE, (z, z), 0.)[0, 0, 1] - .06) / 1.05
            self.assertAlmostEqual(f, .864, delta=.03); self.assertAlmostEqual(self.go(1., 900., ang=.15)['top'], .864, delta=.03)
```
**By hand, the formula.** Across: 0.15 × 900 = 135 rad/s. Along: the assumed resistance is 20% high, 0.2 × 0.1 Ω × 1 A / 0.00476 V·s = 4.2 rad/s. Together √(135² + 4.2²) = 135.1. Divided by 156.3 that is **0.864**. With the angle term halved it is 67.6 / 156.3 = **0.433**, so the test fails.

**By hand, the real check** (`winding.c` and `drivecheck.c`, read line by line):
- It turns the vector exactly. Across: 900 × sin 0.15 = 134.5 rad/s. Along: 900 × (1 − cos 0.15) = 10.1, less the 4.2 of the resistance, leaves 5.9. Together 134.6, or 0.861.
- The 14-bit angle is rounded down, on average by half a step: 0.0013 electrical rad, or 1.2 rad/s less. That gives about 0.853.
- The inductance cancels, because check and winding use the same step. The speed filter has no lag at a steady speed.
- Ripple adds a little, since the program keeps the highest value.

So expect about **0.85 to 0.87**, inside the ±0.03. **Green today is likely, but only a run shows it.**

**No repair unless it is red.** If the program and the hand sum differ by more than 0.03, the 0.25° advice needs a new count.

**CURRENTCHECK, 0 of 200.** The second reading refuted part of this: two sister batches from the same runner did stop. Still add one machine that must stop to the same batch. That needs a run: see card B.

---

## 5. S3: a page compared with the code that wrote it

**The fault.** A table test that calls the writer again cannot see the writer's mistake. ROBOTSTOP's version also passes when a page mark is misspelt, because then nothing is replaced and nothing differs.

**Published sentence affected.** `WHERE-CUSTOM.md`: "the joint turned up to 86 mm further along its path, against 8 mm on Revision E". Our stored runs reach 102 and 7 mm. The 86 and 8 come from a reviewer whose runs are not stored. Our own list marks it "does not hold", and no test fails.

### Test first

In `tests/test_fresh2.py`, class `Numbers`:
```python
    def test_no_published_sentence_is_known_to_be_wrong(self):
        self.assertEqual([said for _, said, _, verdict, _ in published.ROWS if verdict == published.NOT], [])
```
**Number:** 1 today, 0 after.

In `tests/test_robotstop.py`, class `Page`:
```python
    def test_a_misspelt_mark_is_an_error(self):
        page = DOC.read_text(); self.assertEqual(page.count('<!-- table rules -->'), 1)
        with self.assertRaises(ValueError): T.fill(page.replace('<!-- table rules -->', '<!-- table ruls -->'))
```
**Red today:** the page comes back unchanged.

### Repair

1. Correct `WHERE-CUSTOM.md` 15. Old: `the joint turned up to 86 mm further along its path, against 8 mm on Revision E`. New: `the joint turned up to 102 mm further along its path with 8:1 gears, against 7 mm on Revision E. A reviewer's runs with 15:1, not stored here, gave 86 and 8 mm`.
   - In the row of `published.py` that holds the old sentence, quote only the stored part: `the joint turned up to 102 mm further along its path with 8:1 gears, against 7 mm on Revision E`. Change `NOT` to `HOLDS` and empty the remark. The stored values are 102.3 and 6.8 (5% reversed, once in 960 runs).
   - Do not write "holds" beside the 86 and 8. No stored run shows them, so that would replace one wrong verdict by another.
   - Then run `published.py` and `tables.py`, because `topics/USEIT.md` 160 and 177 print the count and the row. Line 165 explains a verdict that no row has any more. It may stay.
2. **Trap:** two tests in `test_fresh2.py` use the wrong row as their plant. Both go red with step 1, so change them together:
   - Line 216, old: `if r['verdict'] == published.NOT)`, new: `if r['verdict'] == published.COND)`. Without it the test stops with `StopIteration`. All four plants still change such a row.
   - Line 223, old: `.replace('86 mm further along', '102 mm further along')`, new: `.replace('102 mm further along', '101 mm further along')`. Without it nothing is replaced and no error comes.
3. Page marks. `studies/robotstop/study.py`, old:
```python
    for k, v in tables().items(): text = re.sub(rf'(<!-- table {k} -->\n).*?(\n?<!-- end -->)', lambda m: m[1] + v + '\n<!-- end -->', text, flags=re.S)
    return text
```
New:
```python
    for k, v in tables().items():
        text, n = re.subn(rf'(<!-- table {k} -->\n).*?(\n?<!-- end -->)', lambda m: m[1] + v + '\n<!-- end -->', text, flags=re.S)
        if n != 1: raise ValueError(f'mark {k} found {n} times')
    return text
```

**Copies of the same fault, by reading:**

| File | Today | Repair |
|---|---|---|
| `studies/quietfw/equal.py` 131 | silent | **not the same lines.** Its six tables stand on two pages, four on QUIETFW and two on QUIETHW, and `fill` is called for each page. An error for a missing mark would stop both. Use the test below |
| `studies/quiethw/report.py` 74 | silent | the same |
| `studies/faceoff/report.py` 288 | a missing mark is silent, a misspelt one stops with an error | compare the set of names found with `tables()` |
| `joint/cases/report.py`, `studies/landcatch/page.py`, `studies/reveinjoint/table.py`, `studies/shake/report.py` | already an error | none |
| `studies/recover/report.py` 62 | a missing mark stops with an error | none |

For `equal.py`, in `tests/test_quietfw.py` after `test_tables_in_both_reports_match`. It is green today and red when a mark is misspelt:
```python
    def test_every_mark_stands_once_on_the_two_pages(self):
        from independent.commercial.studies.quietfw import equal as E
        t = ''.join(d.read_text() for d in E.DOCS); self.assertEqual({k: t.count(f'<!-- equal {k} -->') for k in E.tables()}, dict.fromkeys(E.tables(), 1))
```

4. `studies/reveinjoint/table.py blocks()` leaves a table out when its result file is missing. Make the missing file an error in the test.
5. When a test looks for a number in a page, "2 of 76" is also found inside "12 of 76". Use this helper:
```python
def said(number, page): return re.search(r'(?<![\d.,])' + re.escape(number) + r'(?!\d)', page) is not None
```
Hand check: `said('2 of 76', '12 of 76')` is False and `said('2 of 76', 'so 2 of 76 fell')` is True.

**Not covered:** the meaning of a sentence. A right number under a wrong heading still passes.

---

## 6. S1: old results beside new code

**The fault.** Results carry no stamp, or a stamp that leaves out deciding files, or one that no test reads. Tables can then be older than the program beside them.

**Published sentences affected.** None is proven wrong. Every table of VIRTUALJOINT, HOLDARM, ROBOTSTOP, REVEINJOINT, WATCHMORE, SHAKE, FALSESTOP and CURRENTCHECK lacks the proof.

**What reading showed**

| Study | Finding |
|---|---|
| Virtual joint | The stamp skips `limits.json`, `watcher.c`, `walk.py` and the machine lists in `bench/`. **The store of finished pieces uses the same stamp (`report.py` 137), so a changed limit brings back old pieces** |
| HOLDARM | All seven row files carry one stamp, and `test_holdarm.py` 215 compares it with today's `hold.py` and `parts.py`. It leaves out the judge, `study.py`, last edited after most rows were written. A stored row is never run again, whatever its stamp |
| ROBOTSTOP | Two programs stand on one page: `3112b0178901` for after, choose, kinds and wires; `0b1d640bdf7d` for the rest. The stamp leaves out `study.py`, which plays the robot |
| REVEINJOINT | Eight files agree. `why.json` has another stamp and the test does not look at it |
| Stop board | `injoint.json` stores a checksum for each joint file. No test reads them |
| LANDCATCH | The stamp is taken when the pieces are joined, not when they ran |
| SHAKE, FALSESTOP, CURRENTCHECK | No stamp |

### Tests first

**A. Two that need no new stamp.** In `tests/test_joint_all.py`:
```python
    def test_a_table_of_an_older_joint_says_so(self):
        """Made with today's joint, or named on the page as older. Never both."""
        now, page = report.state_of(), report.PAGE.read_text()
        for n in ('level1-confirmation', 'believed-confirmation', 'fastest-confirmation', 'layers-moving-selection', 'layers-selection', 'level0-confirmation', 'backups'):
            d = json.loads((report.OUT / f'{n}.json').read_text()); m = d.get('made', d); old = (m.get('patched') or m)['files'] != now
            with self.subTest(n): self.assertEqual(f'`{n}` was made with an older joint' in page, old, 'joint/ has changed: score again, or say so on the page')
```
All seven files end with `eac6b63c191c`. By file dates no counted joint file changed later, so this should be **green today**.

It turns red with the first joint edit (wins 5, 7, 14 and 15, or repairs 01 and 03). There are two cures:
- Score the table again.
- Add a sentence to `VIRTUALJOINT.md`, outside the table marks: "`level1-confirmation` was made with an older joint." After the rerun the test demands that the sentence goes.

An earlier version accepted only the rerun. That contradicted section 7, which puts one rerun after all repairs. The whole suite would have stayed red until then and hidden other failures.

**Weak spot:** the short stamp skips `limits.json` and `watcher.c`. Only the new stamp in part B sees those.

In `tests/test_robotstop.py`, class `Page`:
```python
    def test_results_of_an_earlier_program_are_named(self):
        code = {p.stem: json.loads(p.read_text())['code'] for p in T.OUT.glob('*.json')}; page = DOC.read_text()
        self.assertEqual([n for n, c in sorted(code.items()) if c != code['final-repeat'] and f'`{n}`' not in page], [], 'run again, or name it on the page')
```
**Number:** four names today (`after-extra`, `choose-selection`, `kinds-extra`, `wires-wiring`), none after the repair. The repair is a sentence in `ROBOTSTOP.md`: "The files `wires-wiring`, `kinds-extra`, `after-extra` and `choose-selection` were made with an earlier version of our program." The rerun can follow later. It will change published counts such as 23 of 39.

**B. The new stamp.** New file `tests/test_fresh_results.py`:
```python
"""Do the stored results belong to today's files? SPDX-License-Identifier: MIT"""
import json, shutil, tempfile, unittest
from pathlib import Path
from independent.commercial.studies.fresh import stamp


class Stamps(unittest.TestCase):
    def test_the_list_holds_what_the_locked_prediction_listed(self):
        """The prediction's own list is the longest we had. Compiled files are not compared here."""
        old = json.loads((stamp.TOP / 'joint/predictions/first-heavy-joint.json').read_text())['inputs']; now = stamp.of('joint')
        self.assertEqual([f for f in old if not f.startswith('build/') and f not in now], [])
        for f in ('bench/seeds.json', 'bench/bm.py', 'studies/stopspec/circuits.json', 'openstack/twin/__init__.py'): self.assertIn(f, now)

    def test_one_changed_character_is_named(self):
        with tempfile.TemporaryDirectory() as d:
            for f in stamp.of('joint'): q = Path(d, f); q.parent.mkdir(parents=True, exist_ok=True); shutil.copy(stamp.TOP / f, q)
            a = stamp.of('joint', Path(d))
            for f in ('studies/stopspec/limits.json', 'studies/watcher/watcher.c', 'joint/host.py'):
                q = Path(d, f); t = q.read_bytes(); q.write_bytes(t + b' '); self.assertEqual(stamp.changed(a, stamp.of('joint', Path(d))), [f]); q.write_bytes(t)

    def test_stored_results_are_not_older_than_the_files(self):
        for path, study in stamp.RESULTS.items():
            with self.subTest(path):
                made = json.loads((stamp.TOP / path).read_text())['made']; self.assertIn('inputs', made, 'no stamp: score again')
                self.assertEqual(stamp.changed(made['inputs'], stamp.of(study)), [], 'score again, these files changed')

    def test_the_list_of_old_results_only_shrinks(self):
        self.assertLessEqual(len(stamp.OLD), 8); self.assertFalse(set(stamp.OLD) & set(stamp.RESULTS)); self.assertTrue(all(stamp.OLD.values()))
```
**Number today:** the module does not exist, so an error. After step 1 of the repair: the first, second and fourth test green, and the third has nothing to compare yet. After the reruns: entries move from `OLD` to `RESULTS`.

### Repair

**Step 1.** New file `studies/fresh/stamp.py`. It must **not** stand inside `joint/`: a new Python file there changes three existing stamps.
```python
"""Which files decided a stored result. SPDX-License-Identifier: MIT

of(study) gives {file: checksum}. changed(stored, now) names what differs. Take the stamp before a run, compare it after the run, store it with the result."""
import hashlib
from pathlib import Path

TOP = Path(__file__).resolve().parents[2]
CODE = {'.py', '.c', '.cpp', '.h', '.hpp', '.rs', '.patch'}
QUIET = {'run.py', 'predict.py', 'report.py', 'backups.py', 'leg.py'}      # start runs, check or print. backups.py and leg.py decide only their own results
FAR = ('bench/bm.py', 'bench/seeds.json', 'bench/motors.json', 'bench/stages.json', 'bench/joints.json', 'bench/plant.hpp', 'bench/json.hpp', 'bench/bm_api.h', 'bench/bm_ext.h',
       'openstack/built.py', 'openstack/twin/__init__.py', 'openstack/twin/fit.json', 'openstack/twin/twin.cpp', 'openstack/twin/joint.hpp', 'studies/capstone/joint.hpp',
       'studies/watcher/watcher.c', 'studies/watcher/watcher.h', 'studies/stopspec/walk.py', 'studies/stopspec/circuits.py', 'studies/stopspec/circuits.json', 'studies/stopspec/limits.json', 'studies/weakout/results/limits.json')
RESULTS = {}      # result file: study. Filled as each one is scored again
T = 'joint/cases/results/'
OLD = {T + n + '.json': 'scored before stamps listed the settings; carries only the short stamp' for n in ('level1-confirmation', 'believed-confirmation', 'level0-confirmation', 'layers-selection', 'layers-moving-selection', 'levels-confirmation', 'fastest-confirmation', 'backups')}


def files(study, top=TOP):
    if study != 'joint': raise KeyError(study)
    own = [p for p in (top / 'joint').rglob('*') if p.suffix in CODE and p.name not in QUIET and not {'results', 'predictions', 'superseded', '__pycache__'} & set(p.relative_to(top).parts)]
    return sorted({str(p.relative_to(top)) for p in own} | set(FAR))


def of(study, top=TOP): return {f: hashlib.sha256((top / f).read_bytes()).hexdigest()[:16] for f in files(study, top)}
def changed(stored, now): return sorted(f for f in {*stored, *now} if stored.get(f) != now.get(f))
```
The eight names in `OLD` were checked against the folder. `backups.json` keeps its stamp at the top, not under `made`, so move it when its writer is changed. `joint/results/leg.json` needs the same treatment ([repair 10](10-leg-heat.md)).

**Step 2.** `joint/cases/report.py`. This file is outside every joint stamp, so the edit retires nothing.

- Import: `from ...studies.fresh import stamp`.
- Lines 153 and 180: old `before = state_of()`, new `before = state_of(); inputs = stamp.of('joint')`.
- Lines 155 and 185: old `files=before + (`, new `inputs=inputs if stamp.of('joint') == inputs else {}, files=before + (`. An empty stamp then fails the test.
- Line 137, the store of pieces: old `(state_of() + drives() + j)`, new `(json.dumps(stamp.of('joint'), sort_keys=True) + drives() + j)`. **All stored pieces get new names, so nothing old comes back.**
- Line 224, `twin()`: its table `levels-...` keeps a list of two short stamps and no `made`. It gets no new stamp here, so it stays on `OLD` until it does.
- Line 205, `patch()`: a patched table holds rows from two programs. Store `inputs` only when every row was run anew. Otherwise keep the table on `OLD`.

**Step 3.** The same three moves in the other studies: stamp before, compare after, refuse parts that differ.

| Study | Change |
|---|---|
| HOLDARM | **Only together with a rerun:** add `study.py` and `compare.py` to `mine()`. `tests/test_holdarm.py` 215 demands that every stored row carries today's `mine()`, so the edit alone turns it red. Never loosen line 215 or restamp the rows. Safe now: at line 152, refuse to add rows to a file whose stamp differs |
| ROBOTSTOP | Add `study.py` to `version()`, but first move the tables and `ending` into a file of their own. Otherwise a word on the page retires every run |
| REVEINJOINT | In the test, read `why.json` too. Its files entry is at the top, not under `made`. Number: 2 stamps today, 1 after |
| LANDCATCH | Write the joint stamp into each part when it runs. `join()` refuses parts that differ |
| Stop board | Compare `joint_sha256` with today, without the `QUIET` files. It still lacks the C sources |
| SHAKE, FALSESTOP, CURRENTCHECK | Add a list for each to `stamp.files` and the stamp to the writer |

**A change from the plan.** The plan wants the program that **counts** in the stamp too. Then every change of page text would retire hours of runs. Instead, a file test counts again from the stored rows. Such a test must compare `summary(rows)` with the stored summary for each table.

### What it retires, and how

| Stored thing | Treatment |
|---|---|
| Joint tables | Keep them. Put them on `OLD` with a reason, and let the page name them. **Never write a new stamp on an old result** |
| Pieces in `build/joint/pieces` | Leave them. The new names do not find them |
| `joint/predictions/first-heavy-joint.json` | **Never edit, stamp or replace.** About eleven of its listed files changed since. The stored replay of machines 100, 101 and 102 was the same digit for digit. After a joint repair, run the replay again. If it differs, keep the old file as history and make a second prediction under a new name |
| `prediction-replay.json` | Retired by any joint repair. Run it again |
| ROBOTSTOP's four older files | Run them again, or say on the page that they are older |
| HOLDARM rows | Keep. If a rerun of a sample is the same digit for digit, say so. That does not turn the old rows into new ones |
| `test_boardfirmware` results | Not touched by this repair |

**No check becomes weaker.** `OLD` is a list of known holes, not a pass. A test stops it from growing, and the page names each entry.

---

## 7. What to run

Times are stored times of earlier runs, not measurements of the new work.

| Run | Load | Estimate | Basis |
|---|---|---|---|
| Changed suites only: `suites.py --jobs 3 fresh boardfirmware holdarm reveinjoint robotstop watchmore falsestop landcatch joint_all` | light | minutes | `test_fresh` 6 s and `test_falsestop` 4 to 6 s in stored logs; no time was found for the others |
| Every suite | light queue | about 16 minutes with 4 jobs | `studies/fresh2/results/clean.json` |
| ROBOTSTOP, four older files | heavy | not known; the confirmation script took 325 s | stored start and end |
| REVEINJOINT `why.json` | unknown | no stored time found | |
| Joint, level 1 confirmation | heavy | 862 + 950 s, about 30 minutes | `made.seconds` |
| Joint, layers and layers moving | heavy | 441 + 268 + 1,380 s, about 35 minutes | the same |
| Joint, level 0 | heavy | 2,471 + 347 s, about 47 minutes | the same |
| HOLDARM, one arrangement, 8 machines | heavy | 709 s | stored start and end |

**Do not run the joint tables for this repair alone.** [Repair 01](01-healthy-stop.md) and others change the joint. One rerun after them serves all. Until then the tables stay on `OLD`.

## 8. Experiment cards

**Card A. Does the tipping robot fall?**
- **Question:** do the clearly tipping robots of section 3a fall if the run lasts longer than 4 s?
- **Why it matters:** "at least 22" could become 23 of 76, and "at least 23" could become 24 of 39.
- **Method:** the same robots, moments and rules, with 8 s after the stop. Add two robots that stood quietly, as a control.
- **Expected by hand:** an untouched statue tips as e^(2.8 t), so its lean doubles in ln 2 / 2.8 = 0.25 s. From 0.414 rad and rising, a fall within about 1 s. The balancing program may still save it.
- **Would change our mind:** it comes to rest below 0.10 m/s. Then "still moving" was right and "falling" was wrong.
- **Load:** light, by estimate. **Priority:** 1.

**Card B. Was the current check on?**
- **Question:** does the same batch that gave 0 of 200 also catch a fault that must be caught?
- **Why it matters:** a dead check also gives 0.
- **Method:** add machine 2416 at 8:1 with 30% of the drive's readings reversed, as the second reading proposes.
- **Expected:** that machine stops, the 200 do not.
- **Would change our mind:** no stop. Then the zero says nothing.
- **Load:** light for one machine, heavy for the batch. **Priority:** 2.

## 9. Expected result, and what would change our advice

- **Expected:** the first full run after step 1 is **red**, because of skips that were always there. That is a finding, not a break.
- **Expected:** no limit differs on the stop board, and the judges of HOLDARM, REVEINJOINT and LANDCATCH pass.
- **Our wiring advice gets stronger, not weaker.** The robots still tipping had lost a whole limb. In the two final files, no robot under our rule with a switch per joint was still moving.
- **"Lower the hands" looks worse while lifting:** at least 19, perhaps 22 of 80.
- **Would change our advice:** a made-up arm that HOLDARM judges wrongly, since 9 of 180 then needs a new count. Or an angle share off by more than 0.03, since 0.25° then needs a new count. Or a joint table that changes when it is scored again with the same settings.

## 10. What stays unproven

- **Nothing here was run.** The test code may contain slips. Some suites may load from one folder but only pass in another. The repaired runner would show those as red, and each needs a look.
- **Stamps were not recomputed.** "Belongs to today's joint" rests on file dates.
- **Compiled libraries are not compared.** A clean copy may build other bytes from the same source. An old library beside new source is caught only by the build's own check, which was not reviewed.
- **The stamp list is typed by hand.** A new file outside `joint/` that decides a number would be missed until somebody adds it.
- **What the late edit of HOLDARM's `study.py` changed is unknown.** These files are not in Git.
- **The tuning file `choose-selection` also holds tipping robots.** At least two rows were seen. It chose the rule, so its counts should be read again. The bumped robots were not counted.
- **Green tests show that the program does what we wrote down.** They do not show that a real joint behaves so.

## Sources

All are project files, opened on 2026-12-23. Evidence type: reading of code and stored simulation rows. Confidence is **high** for quoted code and rows, **medium** for red or green predictions, **low** for run times.

- Plan and second readings: `library/tests/PLAN.md` sections 1 and 2.5, `PLAN-REVIEW.md`, `guards.md` proposal A, `holdarm-REVIEW.md`.
- Runners: `bin/check`, `studies/fresh/suites.py`, `studies/fresh/runs.json`, `studies/fresh2/results/clean.json`.
- Limits: `studies/stopspec/limits.json`, `studies/boardfirmware/fw/stopboard.c`, `fw/decide.h`, `joint/outside/boards.py` 26, `joint/outside/data.py` 21.
- Judges: `studies/holdarm/study.py` 79 to 90, `studies/reveinjoint/table.py` 22 to 53, `studies/robotstop/study.py`, `studies/landcatch/model.py` 111.
- Rows: `studies/robotstop/results/` `final-confirmation`, `final-repeat`, `wires-wiring`, `news-news`, `choose-selection`.
- Stamps: `joint/cases/report.py` 43, 129 to 155, 180 to 206, `joint/predict.py`, `studies/reveinjoint/run.py` 21.

## Checked by a second reader

*2026-12-23, by reading and hand sums only. Nothing was run.* All quoted old texts were searched in the real files and found, except where this list says otherwise.

**What was wrong, now corrected above**

1. **The PACKAGE edit would have hidden a fault.** It changed "20 ms" to "24 to 32 ms" and "3 ms" to "4 ms". But the stored runs really used 20 ms and 3 ms. The new words would have described runs that nobody made. It also clashed with win 3, which edits the same line.
2. **The runner still rescued two kinds of failure.** The first repair looked only at failed assertions. An exception inside a test, or a run stopped by the time limit, could still become "pass" on the second try. Now only a suite that could not be loaded gets another try, and the test covers all four cases.
3. **The page-mark repair would have broken `equal.py`.** Its tables are spread over two pages. An error for each missing mark would have stopped both.
4. **The page text for ROBOTSTOP would have broken a test.** `test_numbers_in_the_text` wants the words "22 of 76 fell under the same rule". The table code was only described, and a natural name for its helper, `old`, is used again further down. Now the code and each changed cell are given. Two robots with both legs on one branch were missing from the list.
5. **"Holds" for the 86 and 8 mm was not true.** No stored run shows them. The checked sentence now holds only 102 and 7. The two tests that use that row as their plant now have exact new text.
6. **Two stamp tests would have stayed red until heavy reruns.** That contradicted the page's own advice to rerun once, at the end. Now an old table must be scored again or be named as old on its page.
7. **HOLDARM's wider stamp would have turned `test_holdarm.py` 215 red at once.** That test was not mentioned. The edit now waits for a rerun.
8. **The hand sum for the angle error left out a part.** The exact turn also adds 10.1 rad/s along the current. The result moves from 0.864 to about 0.85 to 0.87, so the test's limits still fit.

**Checked and found right**

- The 25 stop-board limits and the grip time, both sides, and how often each pattern occurs.
- The 25 "still moving" rows in the two final files, the two in the wiring file under our rule, and their lean and speed. None was unsound before the stop.
- The made-up arms, the sign test, the hop and the WATCHMORE sizes, traced through the code.
- Every file in the locked prediction's list, except the two compiled ones, is in the new stamp list.
- Wins 5, 7, 14 and 15 change files under `joint/`. They touch none of the old texts quoted here. They do turn the joint stamp test red, as intended.

**Found while checking:** repair 06 removes one line that the limits test looks for. Section 2 now says what to do.

**What still needs a run**

- All new tests, first on today's files and then after the repair. Every colour here is a prediction.
- The whole suite once with the new runner. Suites that worked only on the second or third try, for another reason than loading, will show up red.
- The checksum of today's joint against `eac6b63c191c`. Only file dates were compared.
- The angle test of FALSESTOP: expected 0.85 to 0.87.
- `study report` for ROBOTSTOP, then a look at every changed cell.

**Not checked by this reader:** the LANDCATCH and stop-board rows in section 6, the edits for SHAKE and CURRENTCHECK, the count of 35 suites with skips, and the run times in section 7.
