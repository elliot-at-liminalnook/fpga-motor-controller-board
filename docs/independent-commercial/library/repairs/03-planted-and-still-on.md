# Repair 3: plant the deaf stage, and do not call a pushing motor "stopped"

**Do not quote "a plain relay turned 1 run bad" any more. Counted strictly, the stored rows give 29 of 154, not 1.** After both repairs I expect, by hand, about 20 bad runs of 154 with both boards and 35 to 49 with the relay (rows B and D of section 6). The range depends on who tells the drive to stop. One planted fault also shows a gap in the boards themselves.

This page covers F6 and F7 of [FIXLIST](../code-joint/FIXLIST.md). Nothing was run and no code was changed. All project numbers are simulation, and every "after" number is a hand estimate.

**Order of work.** Land this page and its recount *before* [repair 2](02-yardstick.md): that one forbids rewriting old tables afterwards. Leave the "stop" order of the robot computer to [repair 4](04-relay-help.md). Do not compare moteus with Revision E on the deaf stage yet: their models differ (section 4).

Paths are relative to `independent/commercial/`. Words used here:

- **Deaf stage:** a drive output stage that goes on driving the motor although it was told "off".
- **Plain relay:** a relay fed by the health wire. When the drive's pulses stop, it cuts the brake coil's current and the brake closes. It does nothing else.
- **Trace:** the stored rows of one simulated run, one every 0.25 ms.

## 1. The fault

1. The fault "output stage ignores off" is planted with strength 0, which the model reads as "healthy", so it was never tested.
2. The score says "stopped" when the brake holds the arm, even if the motor is still being driven against that brake.

| Published sentence | Where | What is wrong |
|---|---|---|
| "With a plain relay ... 1 did" (of 154), and "did nearly as well as both boards" | [VIRTUALJOINT](../../topics/VIRTUALJOINT.md) lines 12, 194, 200; [STATUS](../../STATUS.md) line 142; [RECOMMENDATION](../../RECOMMENDATION.md) line 44 | 28 more relay runs ended with the motor on |
| "output stage ignores off, 16, 0, 0.0 / 0.0" | VIRTUALJOINT line 144 | The fault was not there |
| "444 of 464 stops still worked" | VIRTUALJOINT line 8 | 16 of them are that empty row |
| "771 of 992" | VIRTUALJOINT line 6 | 16 rows had an empty second fault. 16 more repeat another row exactly |
| "output stage ignores off, 7 / 7 of 7" | [BOARDFIRMWARE](../../topics/BOARDFIRMWARE.md) line 117 | The fault was not there |
| "Without the stop boards": 12 of 88 stopped, for each of four drives | [REVEINJOINT](../../topics/REVEINJOINT.md), table `alone` | In 45 of these 48 rows the motor was never switched off |

### Findings

| Claim | Value | Source | Type | Confidence |
|---|---|---|---|---|
| The list plants strength 0 | `F('drive', 'stage_ignores_off')`, default 0; `keep_on = v != 0` | `joint/cases/faults.py:42`, `:46`; `joint/cases/more.cpp:13` | code reading | high |
| The motor did switch off in the "deaf" rows | 95.3 to 96.2 ms after the strike, so 45 to 46 ms after the ordered stop, on 16 of 16 | `joint/cases/results/level1-confirmation.json` | our simulation | high |
| Relay rows called "stopped" whose motor never switched off | 4 faults x 7 machines = 28 | `layers-moving-selection.json`, `push_ended_ms: null` | our simulation, recounted here | high |
| The same with both boards gone | 3 faults x 7 = 21 | same file | our simulation, recounted here | high |
| The same with everything in place, or in the big table | 0 | same file; `level1-confirmation.json` | our simulation, recounted here | high |
| "Stopped" rows without boards in the Revision E study, motor never off | 45 of 48: 12 for each of three drives, 9 for "own best design" | `studies/reveinjoint/results/alone-confirmation.json`. Its main table has 0 | our simulation, counted by the second reader | high |
| Two rows are one run | "frozen, own watchdog dead" and "frozen, output stage ignores off": all 16 distances equal to the last stored digit | `level1-confirmation.json` | our simulation | high |

The four relay faults are "frozen, own watchdog dead", "health wire stuck healthy", "output stage ignores off" and "joint angle sensor slipped".

**An empty `push_ended_ms` proves "on at the end".** It means that no row after the strike had the outputs off. A filled one proves less: it is the *first* time off. In 25 "stopped" rows it is 0.05 ms, before the drive had even started ([scoring-REVIEW](../code-joint/scoring-REVIEW.md) B).

## 2. Tests to write first

### Test A: the list plants a real fault (light, about one run)

Goes into `tests/test_joint_cases.py`, class `Strikes`.

```python
    def test_the_listed_deaf_stage_is_deaf(self):
        """The list's own entry, holding still, planned stop at 0.25 s. The stop wire opens 45 ms after the brake order. A healthy stage is off by 0.30 s; a deaf one is still on."""
        s = play.Strike(0, 'hold', 'as built', .2); f = play.aim(CASES['output stage ignores off'], s, 'development')
        T = play.run(JOBS['hold'], [data.heavy()], drive=level1.image, faults=f, stop_at=.25, end=.4).trace
        self.assertEqual(float(T['j0.gates'][T['t'] > .3].min()), 1.)
```

- **By hand, today:** brake order at 250 ms, plus 45 ms (`brake_to_reset_ms`, `studies/stopspec/limits.json`), plus two control steps of 0.05 ms = off at about 295.1 ms. The stored rows say 295.3 to 296.2 ms. So the smallest value after 300 ms is **0**, and the test fails.
- **After the repair:** nothing past the program acts, so the value is **1**.

### Test B: strength 0 is refused (no simulation)

Goes into `joint/cases/contract.py`, class `Cases`.

```python
    def test_a_fault_of_strength_zero_is_refused(self):
        from .faults import F, Case
        from ..parts import Fault
        from . import play
        for part, kind in (('drive', 'stage_ignores_off'), ('supply', 'short')):
            with self.assertRaises(ValueError): F(part, kind)
            c = Case('x', 'x', ((Fault('', 0., part, kind), None),))
            with self.assertRaises(ValueError): play.aim(c, play.Strike(0, 'hold', 'as built', .2), 'development')
```

Errors raised: today **0** of 4, after the repair **4** of 4.

### Test C: the score (no simulation)

Goes into `joint/cases/contract.py`, class `Cases`. `fake()` there strikes at 1.000 s, has one row a millisecond and a full brake from 1.030 s.

```python
    def test_a_motor_that_still_pushes_is_not_stopped(self):
        from . import scoring
        def end(on): a = fake(lambda t: 0 * t, lambda t: 0 * t); a.trace['j0.gates'] = 1. * on(a.trace['t']); z = score(a); return scoring.outcome(z, [], 0., True), z['push_ended_ms']
        still = 'held by the brake, motor still on'
        self.assertEqual(end(lambda t: t > 0), (still, None))                                       # on to the end
        self.assertEqual(end(lambda t: (t < 1.0035) | (t > 1.4995)), (still, None))                 # off, then on again
        a, ms = end(lambda t: t < 1.0035); self.assertEqual(a, 'stopped'); self.assertAlmostEqual(ms, 4., delta=1e-6)
        a, ms = end(lambda t: (t > 1.0015) & (t < 1.0455)); self.assertEqual(a, 'stopped'); self.assertAlmostEqual(ms, 46., delta=1e-6)      # off before it began
```

| Outputs | Today | After |
|---|---|---|
| On to the end | stopped, empty | still on, empty |
| Off at 1.004 s, on again from 1.500 s | stopped, 4 ms | still on, empty |
| Off at 1.004 s | stopped, 4 ms | the same |
| On from 1.002 s, off at 1.046 s | stopped, 0 ms | stopped, 46 ms |

### Test D: the stored relay row (no simulation)

Goes into `tests/test_joint_all.py`, class `Published`.

```python
    def test_no_stored_run_is_stopped_with_its_motor_on(self):
        for f in ('level1-confirmation', 'fastest-confirmation', 'layers-moving-selection', 'layers-selection'):
            F = json.loads((report.OUT / f'{f}.json').read_text())['faults']
            self.assertEqual([(r['case'], r['machine']) for r in F if r['outcome'] == 'stopped' and r.get('push_ended_ms') is None], [], f)
```

Today it finds, in the moving table, 32 relay rows and 24 rows without boards: **56**. That includes machine 11, which the page leaves out. The older three-machine table adds 40. After the recount in section 3 it finds **0**.

### One old test must be extended, not loosened

`tests/test_joint_cases.py:177` (`test_outcomes`) builds its input by hand without the new field. Replace

`o(dict(held=h), d, off, a)` with `o(dict(held=h, motor_off=True), d, off, a)`

The five expected words stay the same. Test C covers the new word.

## 3. The repair

### F6, strength

**`joint/cases/faults.py:42`**, old:

```python
def F(part, kind, value=0., spread=None, until=math.inf): return Fault('', 0., part, kind, value=value, until=until), spread
```

New:

```python
ZERO_IS_HEALTHY = {('drive', 'stage_ignores_off'), ('supply', 'short')}      # more.cpp case 8 and outside/supply.py read 0 as "nothing is broken"
def real(part, kind, value):
    if (part, kind) in ZERO_IS_HEALTHY and value == 0: raise ValueError(f'{part} {kind}: strength 0 plants nothing')
def F(part, kind, value=0., spread=None, until=math.inf): real(part, kind, value); return Fault('', 0., part, kind, value=value, until=until), spread
```

**`joint/cases/faults.py:46`**: old `F('drive', 'stage_ignores_off'),` new `F('drive', 'stage_ignores_off', 1.),`

**`joint/cases/play.py:11`**: old `from . import layers, level1, scoring, work` new `from . import faults, layers, level1, scoring, work`

**Watch the name.** `Rig.__init__` and `Bay.go` have an argument that is also called `faults`. `aim()` has none, so the line below is safe there and only there.

**`joint/cases/play.py:198`**, old:

```python
        t = strike.t if math.isnan(case.at) else case.at; out.append(
```

New:

```python
        faults.real(f.part, f.kind, v); t = strike.t if math.isnan(case.at) else case.at; out.append(
```

**`joint/cases/faults.py:97`**, the duplicate `, Case('frozen, output stage ignores off', 'pairs', (FROZEN, IGNORES))`. **Leave it in for now. Remove it only together with the new Revision E run (section 5, step 8).**

- Why it should go: a frozen program never says "off", and planting either fault switches the guard timer off (`joint/cases/level1.py:46`, `:51`). The two can never differ in this model, also after F6.
- Why not now: two tests in `tests/test_reveinjoint.py` compare stored rows with today's list. `test_each_drive_got_everything` wants the same names and `len(CASES) - 1` rows a machine. `test_numbers_in_the_text_of_the_page` wants `4 * (len(CASES) - 1)` spoiled rows. Both turn red if a case disappears.
- Until then, say on the page that two rows are one run.

**`tests/test_reveinjoint.py:170`**: old `Fault('x', .19, 'drive', 'stage_ignores_off')]` new `Fault('x', .19, 'drive', 'stage_ignores_off', value=1.)]`

**Copies that need no change:**

| Copy | Why |
|---|---|
| `joint/cases/backups.py:12`, `studies/wholeleg/study.py:23` | Already plant 1 |
| `tests/test_wholeleg.py:176-182` | Plants 0 on purpose, straight into the drive. So the drive itself must go on accepting 0 |
| `tests/test_joint_cases.py:73` | Skips this fault by name |
| `studies/reveinjoint/run.py`, `studies/boardfirmware/injoint.py`, `joint/cases/layers.py` | Take the fault from the list, so they are repaired with it |
| `joint/image/chip.py` (compiled firmware, level 0) | Cannot do this fault and says so |

### F7, the score

**`joint/cases/scoring.py`**, new line after line 11:

```python
STILL_ON = 'held by the brake, motor still on'                     # the arm stands, but nobody switched the motor off
```

**`scoring.py:34`**, the first half of the line. The rest, from `grip =` on, stays. Old:

```python
off = T['t'][k][T[p + 'gates'][k] < .5]; z['push_ended_ms'] = 1e3 * float(off[0] - t0) if len(off) else None;
```

New:

```python
on = ~(T[p + 'gates'][k] < .5); last = int(np.nonzero(on)[0][-1]) + 1 if on.any() else 0; z['motor_off'] = not on[-1]; z['push_ended_ms'] = 1e3 * float(T['t'][k][last] - t0) if z['motor_off'] else None;
```

**`scoring.py:73`**, old:

```python
    if did or t0_asked: return 'stopped' if z['held'] else 'not stopped'
```

New:

```python
    if did or t0_asked: return 'not stopped' if not z['held'] else 'stopped' if z['motor_off'] else STILL_ON
```

The new line 34 takes the last switch-off, and only if it lasts. `z['held']` keeps its meaning, "the arm stands still". Several other programs read it, among them `joint/leg.py` and `studies/fresh2/watch.py`.

**`joint/cases/report.py`:**

| Line | Old | New |
|---|---|---|
| 21 | `ORDER = ('stopped', 'not stopped',` | `ORDER = ('stopped', scoring.STILL_ON, 'not stopped',` |
| 95, 105, 107 | `ORDER[:4]` | `ORDER[:5]` |
| 58, 159 | `in ('not stopped', 'missed', 'error')` | `in (scoring.STILL_ON, 'not stopped', 'missed', 'error')` |
| 72 | `not_stopped=c(v, 'not stopped'),` | `still_on=c(v, scoring.STILL_ON), not_stopped=c(v, 'not stopped'),` |
| 95 | `{y['not_stopped']} did not. In only` | `{y['not_stopped']} did not, in {y['still_on']} the motor was still on. In only` |
| 96 | `{o['stopped']} stopped, ` | `{o['stopped']} stopped, in {o[scoring.STILL_ON]} the brake held but the motor was still on, ` |
| 99 | `Stopped \| Not stopped \| Missed` and `\|---\|---:\|---:\|` at the start of the rule | `Stopped \| Motor still on \| Not stopped \| Missed`, and one more `---:\|` |
| 102, 104 | rows of empty cells | one more `\|` in each |
| 107 | `Stopped \| Not stopped \| Missed` | `Stopped \| Motor still on \| Not stopped \| Missed`, and one more `---:\|` |
| 173 | `**Bad**: not stopped, not noticed` | `**Bad**: not stopped, held only by the brake with the motor still on, not noticed` |
| 251 | `q(rows, 'not stopped'),` | `q(rows, scoring.STILL_ON), q(rows, 'not stopped'),` |
| 252 | `Of these within 25 mm \| Not stopped` | `Of these within 25 mm \| Motor still on \| Not stopped`, and one more `---:\|` |
| 255 | `'-', q(v, 'not stopped'),` | `'-', q(v, scoring.STILL_ON), q(v, 'not stopped'),` |
| 257 | `The broken part itself was noticed in only {y['noticed']}.` | `In {y['still_on']} more the brake held, but the motor was still on. The broken part itself was noticed in only {y['noticed']}.` |

(The backslashes only keep this table readable. The code has plain bars.)

**The recount of stored rows**, `report.py`, new function before `write()`:

```python
def recount(d):
    """Stored rows from before the outcome STILL_ON. No row after the strike had the outputs off, so they were on at the end."""
    n = 0
    for r in d['faults']:
        if r['outcome'] == 'stopped' and 'push_ended_ms' in r and r['push_ended_ms'] is None: r['outcome'] = scoring.STILL_ON; n += 1
    if n: d['made']['recounted'] = f'{n} rows from "stopped" to "{scoring.STILL_ON}", from the stored end of the push; nothing was run'
    return d
```

In the `again` line, old `write(json.loads(f.read_text()), f.stem)` new `write(recount(json.loads(f.read_text())), f.stem)`

A reader must see the recount. Both tables print `patched(m)` (`report.py:209-210`), so change that function. Old start: `p = m.get('patched'); return [f"**Repaired` New start:

```python
    p = m.get('patched'); return ([f"**Recounted:** {m['recounted']}.", ''] if m.get('recounted') else []) + ([f"**Repaired
```

Old end of the same line: `digit for digit.", ''] if p else []` New end: `digit for digit.", ''] if p else [])`

**Then run `report again` on all six files that hold `made`:** `level1-`, `fastest-`, `level0-` and `believed-confirmation`, `layers-selection` and `layers-moving-selection`. Four of them have nothing to recount. But the new column and the new key `still_on` change every table and summary, and `test_published_tables_come_from_their_numbers` compares all six. After that run `report page`, because three blocks of VIRTUALJOINT change too (`kinds`, `points`, `layers`).

**Do this before repair 2.** After repair 2, `report again` would print old rows under a new definition of distance.

**Other copies of the score:**

| Place | Old | New |
|---|---|---|
| `studies/reveinjoint/table.py:24` | `in ('not stopped', 'error')` | `in (scoring.STILL_ON, 'not stopped', 'error')` |
| `studies/reveinjoint/table.py:65` | `c['not stopped'] + c['error']` | `c[scoring.STILL_ON] + c['not stopped'] + c['error']`, and rename the column in line 63 to "Not stopped, or motor still on". Then refill REVEINJOINT with `table fill`, or its `test_page` turns red |
| `studies/watchmore/page.py:42` | `x[k]['outcome'] == 'not stopped'` | `x[k]['outcome'] in ('not stopped', 'held by the brake, motor still on')` |
| `openstack/viewer/film.py:86` | `'stopped and held' if z['held'] else` | `('stopped and held' if z['motor_off'] else 'held by the brake, motor still on') if z['held'] else` |
| `openstack/viewer/film.py:108` | `in ('stopped', 'not stopped')` | `in ('stopped', scoring.STILL_ON, 'not stopped')`. Otherwise such machines drop out of the sentence without a word |
| `openstack/viewer/film.py:122` | `outcome='stopped' if z['held'] else` | `outcome=('stopped' if z['motor_off'] else scoring.STILL_ON) if z['held'] else` |
| `tests/test_viewer.py:383` | a list of three outcomes | add `scoring.STILL_ON: 'held by the brake, motor still on'` (through `film.scoring`, as line 437 does). No film of today needs it |
| `tests/test_boardfirmware.py:163` | `in ('missed', 'not stopped')` | after the rerun add the new outcome and name the deaf stage in the expected set. Otherwise "what both boards miss" stays green and hides it |
| `studies/boardfirmware/tables.py:73` | counts only `'stopped'` | no change; it becomes right by itself |
| `studies/holdarm/study.py:90` | stores `powered` beside "held" | no change; it answers another question |
| `joint/cases/backups.py:30` | prints "never" when the motor stays on | no change |

### The robot computer's "stop": withdrawn here, use repair 4

Today the robot computer orders the last position for ever (`joint/host.py:39-42`). A real one would order "stop" once the brake holds. The first version of this page sent that order 45 ms after the robot computer had heard of any stop. **Do not land that version.** It fails in three places:

- **[Repair 4](04-relay-help.md) edits the same words of `host.py:42`.** Only one of the two can go in. Repair 4 is the better one: it acts only when no board can send a message, so runs with both boards keep their digits.
- **It would drop an arm with [win 7](../guide/apply/win-07.md).** That win refuses a job by setting `told` at the first order, a few milliseconds after power-up, and then holds the arm where it stands. The model still opens the brake at 30 ms (`joint/core.py:43`). A "stop" at about 50 ms would end the motor's hold with the brake open. The arm would sag until the brake grips again.
- **It counts time and never asks whether the brake holds.** It would also need the board's message, which a bare relay cannot send.

Two of its rules stay valid for whoever writes the order:

- The order must carry angles and speed 0. Without them the recorder raises `KeyError`, and `play.py:217` books that as "not tested" (`joint/recorder.py:20`). The number of "not tested" rows must stay 16 in the big table.
- In a leg only the faulty joint may be braked, but the board's message holds a time and no joint (`joint/outside/boards.py:51`). A "stop" to all joints would drop the healthy ones.

**So F7 here only names the fault. It cures nothing.** That is on purpose: a motor that pushes against a closed brake must stay visible until a design change ends it.

## 4. Stored results, hashes and the locked prediction

| Item | What happens | What to do |
|---|---|---|
| `level1-confirmation` | 32 rows had an empty fault, 16 are duplicates, 25 have an end of push from before the start | Keep the old file under `results/superseded/`. Until a rerun, mark the two fault rows "void: planted with strength 0" on the page |
| `fastest-confirmation` | 32 rows with an empty fault | Same |
| `layers-moving-selection` | 2 faults x 8 machines x 7 rows of the table = 112 empty runs; 56 outcomes change | Recount now, rerun later |
| `layers-selection`, the older three-machine column | Relay 1 becomes 13 of 66 by the recount, both boards 44 becomes 53 | Today's program cannot make it anew (FIXLIST). Drop the column |
| `studies/reveinjoint/results` | 96 lines in the main table and 32 in the "alone" table name this fault | Its files are frozen by hash, so a new freeze is needed. Do not edit the old rows. Say beside the "alone" table that the motor was still on in 45 of its 48 "stopped" runs |
| `studies/boardfirmware/results/injoint.json` | 14 rows (7 machines, two boards) are empty | Void on the page, then rerun |
| `backups.json`, the leg study's second round | Planted with 1 | They stand |
| Hash of the joint's files (`report.state_of()`) | Changes, because `faults.py`, `play.py` and `scoring.py` are in it | Correct. All kept pieces get new names, so nothing old is mixed in |
| Locked prediction, checksum `175229a7...` | The file does not change. `predict.check` will list changed inputs, which is honest | Never edit it. Replay machines 100, 101 and 102: every digit should agree. One of its ten numbers, `silent_off_ms`, is this very `push_ended_ms` (`joint/predict.py:23`). It stays the same only if the motor switches off once and stays off. If a digit differs, find out why before going on. Do this before repair 1 and [win 7](../guide/apply/win-07.md), which change digits on purpose |
| `report.patch` | Refuses, if a replayed row changes. It would also stop with `KeyError` once the duplicate is removed | Do not work around it. The yardstick repair (F3) needs a full run anyway |

**Tests that will turn red, rightly:** `test_published_tables_come_from_their_numbers`, `test_every_table_of_the_page_comes_from_the_stored_runs`, `test_numbers_in_the_text`. They force the page to say 29 instead of 1 after the recount. Change the page, not the tests.

**One more test turns red with any edit under `joint/`:** `test_the_results_belong_to_these_files` in `tests/test_wholeleg.py`. It wants the words "older files of the joint" in [WHOLELEG](../../topics/WHOLELEG.md), and the page does not have them. Add the line once, as [win 14](../guide/apply/win-14.md) edit Q gives it, and name this change too: the score and the strength of one fault.

### A trap: the deaf stage is not the same fault in both drives

`joint/cases/level1.py:38` hides the stop wire from a deaf drive, unless that drive has an attribute `door`. The moteus model has one (`joint/image/level1.py:30`). The Revision E model has none (`studies/reveinjoint/drive.py`). By reading, after F6:

| In a planned stop | moteus | Revision E |
|---|---|---|
| Does the program see the stop wire open? | yes | no |
| Health pulses | end | go on |
| What the board does | nothing | about 1 ms later it notes "drive ignores the stop wire" and resets (`studies/stopspec/walk.py:119`) |
| End of the run | motor still on | stopped |

So Revision E would win this row through a gap in our model, not through its design. **Do not publish this fault side by side until both programs read the wire.** A repair has to stop Revision E's health pulses and keep its transistors switching. No code for that is proposed here. Confidence: medium, code reading.

**No clash with the other cards.** [Win 5](../guide/apply/win-05.md), [14](../guide/apply/win-14.md), [15](../guide/apply/win-15.md) and [16](../guide/apply/win-16.md) edit none of the lines that this page changes. Repair 2 edits `scoring.py:41` and `:61`, `play.py:213` to `:228` and other places of `report.py`. The two fit together, with this page first.

## 5. What to rerun

The stored base: the layer table took 1,380 s for 1,232 fault runs, so about 1.1 s a run with four jobs. The top speed table was slower on a busier machine, about 2.4 s a run.

| Step | Load | Estimate |
|---|---|---|
| 1. Tests B, C, D, the recount and `report again` on six files | none, only stored rows | seconds |
| 2. Test A, and the same stop from top speed | light | 2 runs, under a minute |
| 3. Prediction replay, 3 machines | light | 18 runs, about 1 minute |
| 4. `backups` | light | 8 runs, under a minute |
| 5. The two deaf faults on 16 machines, random and top speed | light, in pieces | 64 runs, 1 to 3 minutes |
| 6. Layer table | heavy | 1,380 s stored, about 23 minutes |
| 7. Big table and top speed table | heavy | 862 s and 904 s stored, about 30 minutes; more on a busy machine |
| 8. Board firmware, Revision E in the joint | heavy | no stored total found, so no estimate |

Do steps 1 to 5 now. Do 6 to 8 once, after F3, or they must be done twice. Step 8 also needs the trap of section 4 closed first, and it is the moment to remove the duplicate case.

## 6. Expected results by hand

### The deaf stage in a planned stop, with both boards

1. The brake closes, and 45 ms later the stop wire opens.
2. The program obeys, so the pulses end and the drive answers "stopped".
3. The board opened that wire itself, so it sees nothing wrong (`studies/stopspec/walk.py:97-98`, `:119`; `joint/outside/boards.py:120`). No reset follows and no supply cut.
4. **So 16 of 16 end with the motor still on, and 0 are noticed.** Medium confidence: read, not run.

**This is a gap in our design, not only in the test.** A board that always resets the drive once the brake holds would close it. A reset does end this fault in the model (`joint/cases/level1.py:37`).

### Strong wrong voltage with a deaf stage

With the boards the motor goes off after 0.5 to 1 ms by the branch's own overcurrent trip, or after about 3.5 ms by the reset. The runs stay "stopped".

With the relay nobody resets. Only the trip can end it. [faults-REVIEW](../code-joint/faults-REVIEW.md) puts the trip at 0.52 to 0.77 of full voltage, and the list draws 0.5 to 1. So 0 to 4 of 7 machines probably stay on, and 7 at most.

### An honest score for the plain relay

154 runs: 22 faults on 7 moving machines. "Bad" now includes "motor still on".

| Counting | Both boards, bad | Relay, bad | Good with boards, bad with relay |
|---|---:|---:|---:|
| Published | 13 | 14 | 1 |
| A. Stored rows, motor must be off | 13 | 14 + 28 = **42** | 1 + 28 = **29** |
| B. As A, deaf stage really planted | 13 + 7 = **20** | 42 to 49 | 22 to 29 |
| C. As B, and the robot computer says "stop" | 20 | 14 + 7 + 7 = 28, up to 35 | 8 to 15 |
| D. As C, but nobody closes the relay's brake for it | 20 | 35 to 42 | 15 to 22 |

- **A is a count.** B, C and D are hand sums. The second reader repeated A from the stored rows.
- **C belongs to the "stop" order that is withdrawn in section 3.** With repair 4 the table goes from B straight to D.
- **B:** the deaf stage in a planned stop is now bad with the boards too, so it leaves the last column. FIXLIST expects "about 7, or up to 21" for the relay. That misses this, and also the one run that was bad already.
- **C cures 14 runs:** "health wire stuck healthy" and "joint angle sensor slipped", 7 machines each. The frozen drive (7) hears no order, and the deaf stage (7) ignores it.
- **D takes a present away.** `joint/outside/boards.py:107` closes the relay's brake in a planned stop, though a relay cannot know of one. A real relay waits until the pulses end. With the wire stuck at "healthy" they never end, the drive lets go, and the arm falls: 7 more.
- **What D costs a healthy planned stop:** the arm sags while the brake closes. Turning mass 0.18 + 0.000569 x 15² = 0.308 kg m². Fall: 17.28 / 0.308 = 56 rad/s² for about 24.6 ms gives 0.017 rad. Braking adds 1.38² / (2 x 139) = 0.007 rad. Together 0.024 rad x 400 mm = about 10 mm, or about 16 mm with the twist of the gear. That is under our 25 mm limit.
- **A second present stays in all rows:** the simulated relay also tells the robot computer about the stop (`boards.py:51`). A bare relay sends no message.
- **In the relay's favour:** the complete system also stopped one healthy machine of eight. This table leaves that machine out.

**Not every "still on" is equal.** A drive that still listens can be told to stop. A frozen drive cannot. Publish A now and D after repair 4, with one line on the difference.

**With both boards gone and no relay,** 106 turned bad becomes 106 + 21 = 127 by count A.

### Text for the page, until the rerun

VIRTUALJOINT line 12. The first two sentences must stand exactly like this, because `tests/test_joint_all.py:32` looks for them:

> With both boards gone, 127 of 154 runs turned bad. With a plain relay on the health wire in their place, 29 did. Our old count said 106 and 1. It called a run "stopped" when the brake held the arm, even if the motor was never switched off. Seven of the 28 added relay runs are a frozen drive that no order can reach. In the other 21 a "stop" order should help; we have not run that.

- After F6, one of those three faults (7 runs) no longer listens either.
- VIRTUALJOINT line 200, STATUS line 142 and RECOMMENDATION line 44 say "nearly as well". Take that out in the same change. No test looks there.

### What would change our advice

| Result | Then |
|---|---|
| Test A passes today | F6 is wrong. Stop and read again |
| The motor goes off by itself in step 2 after the repair, or the board names the fault | The gap in our boards does not exist. Boards stay at 13 |
| Row D within 5 bad runs of the boards | The relay is nearly as good after all. Build it first |
| Row D 15 or more behind the boards, as expected | A bare relay is not enough for a loaded joint. It needs at least a reset and a stop wire: the "small guard" of the [final verdict](../debates/relay-or-boards-FINAL.md) |
| Any "still on" with both boards in another fault than the deaf stage | A second gap. Repair the design before any board is drawn |

## 7. What stays unproven

- **None of the new code was run.** Line fragments were copied from today's files, but only a run shows that they fit together.
- **The silence of the board** in a planned stop with a deaf stage was read in three files, not played.
- **How a real output stage fails.** The model keeps the last voltages and obeys the reset lead. A shorted transistor would do neither, and only a supply cut would help.
- **`test_reveinjoint.py:170` with strength 1:** I expect it to pass. Its fast drive opens the gates past the program (`monitor.hpp:25`), and the other two wait for the reset. If it fails, that is a finding.
- **The state between rows.** The score reads one row every 0.25 ms, and only up to the end of the run. A motor that starts again later is not seen.
- **Heat.** "Motor still on" says nothing about the current. The [review](../code-joint/faults-REVIEW.md) gives a range from about 0 to 30 A.
- **The small guard was never simulated.** No row here speaks for it.
- **22 faults chosen by us on 7 machines are not a failure rate.** The counts compare designs inside one model.

### Experiment card

- **Question:** does anything switch off a deaf stage after a planned stop?
- **Why it matters:** it decides whether our board needs a routine reset after every stop.
- **Method:** steps 2 and 5 of section 5, watched for 1 s after the stop.
- **Expected by hand:** motor on to the end, 0 of 16 noticed.
- **Would change our minds:** outputs off, or a line in the board's log.
- **Load:** light. **Priority:** high.

## Checked by a second reader

*2026-12-23, by reading, `grep` counts and hand sums. Nothing was run.*

**Held up.** The old texts of `faults.py`, `play.py`, `scoring.py`, `report.py`, `table.py`, `page.py` and the two test lines exist as quoted, on the lines named. The counts 32, 24, 28, 21, 56 and 40 were repeated from the stored files. Traced line by line, tests A, B and C fail today and pass afterwards, and D passes after the recount. The four relay faults were all good with both boards ("got better: nothing" in the stored table), so 1 + 28 = 29 is right.

| What was wrong or missing | Correction |
|---|---|
| Removing the duplicate case would break two tests of the Revision E study. The page said that nothing else names it | It stays until that study is run again |
| The "stop" order edits the same words as repair 4, and could drop an arm that win 7 has just refused to move | Withdrawn. Repair 4 has the better version |
| The proposed page text would have failed the test that checks this very sentence. It also left out 127 | New text |
| Missed copies of the score: three places in the film program, its test, and a board test that would stay green and hide the new outcome | Added to the table of copies |
| Missed result: the "alone" table of the Revision E page, 45 of 48 | Added |
| Missed: the deaf stage means different things in the two drive models | New trap in section 4 |
| Missed: `report again` is needed for six files, not two, and is forbidden after repair 2 | Order and list given |
| Missed: any edit under `joint/` turns a whole-leg test red | Line named |
| No code for printing the recount; the text of `report.py:95` was forgotten | Added |

**Does the repair hide the fault?** F6 and F7 do not: they plant it and name it. The withdrawn "stop" order would have hidden part of it, because 14 bad runs would have turned good through a message that a bare relay cannot send.

**Still needs a run:**

1. Test A, and that the board stays silent after a planned stop with a deaf stage. That is the weakest claim here.
2. The replay of machines 100 to 102, digit for digit.
3. `test_reveinjoint.py:170` with strength 1.
4. That Revision E is reset in the same case, as section 4 reads it.
5. Rows B and D of the relay table.
