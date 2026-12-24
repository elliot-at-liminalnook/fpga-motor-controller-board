# Repair 2: a fair yardstick (F4a, F4b, F4c) and a crash that is really silent (F5)

**One rule replaces three. Every fault run is compared with the same healthy machine, ordered to stop at the first sign of trouble or at the order, whichever came first.** About 12 lines change for F4 and about 12 for F5. By hand the 699 becomes about 692. That is before repair 1, which can lower it much more.

**Two steps of the repair list would go wrong as written.** Section 3 gives the reasons:

- F4c "add the distance off the path" counts the same millimetres twice.
- F4b "move the undisturbed run too" would turn 16 unnoticed runs into "no effect".

*Written 2026-12-23 by reading only. Nothing was run and no code was changed. Every project number is our simulation or a hand sum. Paths start in `independent/commercial/joint/`, unless they start with `docs/`, `tests/` or `studies/` (the last two also lie in `independent/commercial/`).*

**Words.** *Healthy stop* or *yardstick:* a planned stop of the same machine without a fault. *Beyond:* how much further the faulty arm goes. *Strike:* the moment of the fault. *First sign:* the first moment any part acted. *Order:* the planned stop that some tests ask for 50 ms after the strike. *Health wire:* the line a working drive toggles all the time.

Read first: F4 and F5 in [FIXLIST](../code-joint/FIXLIST.md) and [its review](../code-joint/FIXLIST-REVIEW.md); [scoring](../code-joint/scoring.md) and [review](../code-joint/scoring-REVIEW.md); [play review](../code-joint/play-REVIEW.md); [drives](../code-joint/drives.md) and [review](../code-joint/drives-REVIEW.md); [core review](../code-joint/core-REVIEW.md).

## 1. The faults, and the sentences they touch

All sentences are in `docs/independent-commercial/topics/VIRTUALJOINT.md`.

| Fault | In two sentences | Published sentence or table |
|---|---|---|
| **F4a** | In ordered stops the yardstick starts at the order, 50 ms after the strike. Our boards often act after 0.2 to 34 ms, so the arm gets up to 50 ms of planned travel free. | Table "Broken part, then a planned stop", column "Beyond". Rows "Stop parts" and "Joint sensors". The count 444 of 464 stands |
| **F4b** | A joint sensor that slipped while off makes the arm start 0.1 to 0.3 rad from the job's start. The yardstick starts at the job's start, so the gap between the two is free. | "In 699 of those the wrong motion stayed within 25 mm", and the row "Joint sensor slipped while off", 8 of 16 |
| **F4c** | If the hand was 2 mm off its path, or the first sign came within 5 ms, the score counts from the strike instead of the first sign. The planned travel in between is then booked as a fault. | "Drive supply wire cut: 14 / 244", the worst value 312, and the 699, 44 and 249 |
| **F5** | A crashed drive, or one held in reset, goes on running its program in the model. It keeps toggling the health wire and reports errors that a dead chip cannot report. | Row "Drive program" and the 699 (one run). In the detailed table: "drive crashes in motion, 0.7 / 8.9 ms", and "stop wire, first in 37" |

The definition "a planned stop from the same moment" in the page (line 41 today) must change with F4.

## 2. The tests to write first

### Test A: the scorer on made-up traces

It needs no compiled drive. Put it in `tests/test_joint_cases.py`, above `class Arithmetic`. It uses `Bay.play()` itself, so it runs on today's code and on the repaired code.

```python
class Made(play.Bay):
    """play() on made-up traces: no drive runs, so every number is exact. Ways are mm DOWNWARDS from the strike. The plan runs at 6.27 rad/s x 0.4 m = 2.508 mm a ms, and a healthy stop takes 87.7 mm more."""
    def __init__(self, broken, first_ms, t=.7, moving=True):
        super().__init__('development', play.Strike(0, 'fast down', 'as built', t)); self.broken, self.first, self.v, self.far = broken, first_ms, 2508. * moving, 87.7 * moving
    def go(self, faults=(), stop_at=None, stand=None, **k):
        job = getattr(self, 'job', None) or work.JOBS[self.s.job]; q0 = (stand or job.q0)[0]; t = np.arange(0, self.s.t + play.AFTER, 1e-4); plan = self.v * (t - self.s.t); z = 0 * t
        down = self.broken(1e3 * (t - self.s.t)) if faults else plan if stop_at is None else np.minimum(plan, self.v * (stop_at - self.s.t) + self.far)
        q = q0 - down / 400; at = self.s.t + 1e-3 * self.first if faults else stop_at; T = {'t': t, 'j0.q': q, 'j0.qd': np.gradient(q, t), 'j0.plan': q0 - plan / 400, 'j0.rotor_rad': 15 * q, 'j0.gear': z, 'j0.fault': z, 'j0.peak_a': z, 'j0.gates': z + 1, 'j0.brake': z + 99}
        return types.SimpleNamespace(trace=T, machines=[self.m], stopped_t=at, log=[(at, 0, 'motor and joint angle disagree')] if faults else [], codes={}, peak_v=38., recorder=types.SimpleNamespace(rows=lambda: np.zeros((1, 1)), trigger=None))


class Yardstick(unittest.TestCase):
    SLIP, CUT, OFF = 'joint angle sensor slipped', 'drive supply wire cut', 'joint angle sensor slipped otherwise while off'

    def test_an_ordered_stop_counts_from_the_first_sign(self):
        """133.9 mm in all. The board acts after 3.0 ms: 7.5 mm of plan, then 87.7 mm of healthy stop."""
        r = Made(lambda ms: np.minimum(2.508 * ms, 133.9), 3.).play(CASES[self.SLIP]); self.assertAlmostEqual(r['wrong_mm'], 38.68, delta=.05)

    def test_nobody_acts_before_the_order(self):
        """First sign after 60 ms, order at 50 ms: the order counts. 125.4 + 87.7 = 213.1 mm are healthy, the arm goes 20 mm further."""
        r = Made(lambda ms: np.minimum(2.508 * ms, 233.1), 60.).play(CASES[self.SLIP]); self.assertAlmostEqual(r['wrong_mm'], 20., delta=.05)

    def test_no_jump_at_2_mm(self):
        """77.1 ms on the plan are 193.4 mm. With the 87.7 mm stop and 46 mm too much: 327.07 mm."""
        w = [Made(lambda ms, d=d: np.minimum(2.508 * ms + d * np.clip(ms / 10, 0, 1), 327.067), 77.1).play(CASES[self.CUT])['wrong_mm'] for d in (1.99, 2.01)]; self.assertAlmostEqual(w[0], 46., delta=.05); self.assertLess(abs(w[1] - w[0]), 1.)

    def test_no_jump_at_5_ms(self):
        w = [Made(lambda ms, a=a: np.minimum(2.508 * ms, 2.508 * a + 107.7), a).play(CASES[self.CUT])['wrong_mm'] for a in (4.9, 5.1)]; self.assertAlmostEqual(w[1], 20., delta=.05); self.assertLess(abs(w[1] - w[0]), 1.)

    def test_an_arm_that_ran_ahead_is_counted_once(self):
        """40 mm ahead of its plan at the first sign, then a perfect stop: 40 mm too far, not 80."""
        r = Made(lambda ms: np.minimum(2.508 * ms + 40 * np.clip(ms / 10, 0, 1), 321.067), 77.1).play(CASES[self.CUT]); self.assertAlmostEqual(r['wrong_mm'], 40., delta=.05); self.assertAlmostEqual(r['off_before_mm'], 40., delta=.05)

    def test_where_the_arm_stands_does_not_matter(self):
        """One arm stands 0.2 rad (80 mm) below the job's start, one above. Both sink 60 mm before anybody has ordered a move."""
        for v in (.2, -.2):
            c = CASES[self.OFF]; c = play.replace(c, faults=((play.replace(c.faults[0][0], value=v), None),)); r = Made(lambda ms: 60 * np.clip(ms / 151, 0, 1), 151., t=0., moving=False).play(c)
            with self.subTest(v): self.assertAlmostEqual(r['wrong_mm'], 60., delta=.05)
```

| Test | Today | After | Sum |
|---|---:|---:|---|
| Ordered stop | **0** | 38.68 mm | 133.9 - 2.508 x 3.0 - 87.7. Today 125.4 + 87.7 = 213.1 mm are free |
| Order comes first | 20.0 | 20.0 mm | Must not change |
| 2 mm: 1.99 / 2.01 | 46.0 / **239.4** | 46.0 / 46.0 mm | 327.067 - 87.7 = 239.4 counts from the strike |
| 5 ms: 4.9 / 5.1 | **32.3** / 20.0 | 20.0 / 20.0 mm | 12.3 mm is 4.9 ms of plan |
| Ran ahead | **233.4** | 40.0 mm | 321.067 - 87.7 |
| Stands +0.2 / -0.2 | 60.0 / **0** | 60.0 / 60.0 mm | 60 mm = 0.15 rad, inside the free 0.2 rad |

### Test B: does the new comparison stand still?

This is card 4 of the list. It needs the compiled drive. Put it in `class Joined` of `tests/test_joint_repairs.py`.

```python
    BY = (.1867, -.1867)
    def at_0(self): return play.Bay('confirmation', next(s for s in play.strikes('confirmation', 16) if s.unit == 0)), lambda r: 400 * float(np.ptp(r.trace['j0.q'][r.trace['t'] < .55]))

    def test_the_yardstick_of_a_slipped_sensor_stands_still(self):
        """Machine 0, 0.1867 rad = 75 mm from the job's start, sensor good. With the job moved along it only sags as the brake opens: load / gear stiffness + half the play, from this machine's own values."""
        b, way = self.at_0(); g = b.m['joint']['gear']; sag = 400 * (b.m['load']['gravity_nm'] / g['k_nm_rad'] + g['backlash_rad'] / 2)
        for by in self.BY:
            with self.subTest(by): r = b.beside(by).free(); self.assertIsNone(r.stopped_t); self.assertLess(way(r), sag + 4.)

    def test_a_job_left_behind_pulls_the_arm(self):
        """Why the job must move along. Win 7 ends this on purpose: then expect no stop and less than sag + 4 mm here too."""
        b, way = self.at_0()
        for by in self.BY:
            with self.subTest(by): r = b.go(stand=[q + by for q in play.work.JOBS[b.s.job].q0]); self.assertTrue(r.stopped_t is not None or way(r) > 40.)
```

- **First test:** fails today, because `beside` does not exist.
- **Second test:** passes today and after F4. It describes the comparison we leave: up to 75 mm of pull, or a stop. It is no proof of the repair.
- **The sag** is 17.28 N.m / 1614 N.m/rad + 0.005 rad = 15.7 mrad = 6.3 mm on the nominal machine. The drawn machines go down to half that stiffness and up to 30 mrad of play (`outside/data.py`, `heavy`): 21.4 + 15 = 36.4 mrad = 14.6 mm. So a fixed limit of 10 mm could turn red on a good machine. The 4 mm of room is our choice.

### Test C: a dead drive is silent

Same class as test B.

```python
    def test_a_drive_that_crashed_or_is_in_reset_says_nothing(self):
        with play.Rig(JOBS['hold'], [data.heavy(conf=level1.CHECK)], drive=level1.image, faults=[Fault('x', .4, 'drive', 'crash')]) as r:
            while r.t < .42: r.step()
            self.assertGreater(r.out[0].edge_t, .399); self.assertLessEqual(r.out[0].edge_t, .4 + 50e-6 + 1e-9); self.assertEqual(r.drives[0].truth()['fault'], 0.)
        s = {x.unit: x for x in play.strikes('confirmation', 16)}; b = play.Bay('confirmation', s[11]); a, c = b.play(CASES['drive crashes in motion']), b.play(CASES['drive clock stopped']); self.assertLess(abs(a['noticed_ms'] - c['noticed_ms']), .1); self.assertLess(a['moved_mm'], 58.)
        r = play.Bay('confirmation', s[0]).play(CASES['stop wire stuck at run']); self.assertNotIn('drive error check', [x[1] for x in r['acts']])
```

And in `class Arithmetic`:

```python
    def test_the_reset_lead_gets_its_own_name(self):
        """A board that lost its power lets the reset lead and the stop wire fall in the same step. The reset acts after 11 us, the stop wire after 100 us. No line 'reset' is in the log then."""
        a = fake(lambda t: 0 * t, lambda t: 0 * t); a.log = []; a.trace['j0.fault'] = 0 * a.trace['t']; a.trace['j0.gates'] = 1. * (a.trace['t'] < 1.0005); a.trace['j0.reset'] = a.trace['j0.stop_open'] = 1. * (a.trace['t'] > 1.0005); self.assertEqual([x[1:] for x in scoring.acts(a, 1.)], [('reset lead', 'outputs off')])
        a.trace['j0.reset'] = 0 * a.trace['t']; self.assertEqual(scoring.acts(a, 1.)[0][1], 'stop wire')
```

| Check | Today | After |
|---|---|---|
| Last health edge after the crash | Later than 50 us. The stored rows point to 0.25 to 8.9 ms; the nominal machine was not worked out | At most 0.05 ms, one control step at 20 kHz |
| Machine 11, noticed, crash / clock stopped | **4.0976 / 0.1476 ms**, 3.95 ms apart (stored) | Under 0.1 ms apart |
| Machine 11, hand moved after the crash | **63.6 mm** (stored) | About 54 mm: clock stopped gave 52.3, frozen 55.8 |
| Machine 0, "stop wire stuck at run" | **"error 75" at 96.65 ms**, after the reset (stored) | No such line |
| Made-up trace | **"drive watchdog"** twice | "reset lead", then "stop wire" |

The 58 mm limit is 55.8 mm plus 2 mm of room. Repair 1 does not move it, because a crashed drive hears no orders.

## 3. The repair, text for text

**Copy `joint/` somewhere safe first.** Git does not track that folder today (`git status` shows `?? independent/`), so there is no old version to go back to.

### F4, `cases/play.py`

**a) Class `Bay`.** Add to the end of `__init__`:

```python
; self.job = work.JOBS[strike.job]
```

In `go`, old `return run(work.JOBS[self.s.job], [copy.deepcopy(self.m)]`, new `return run(self.job, [copy.deepcopy(self.m)]`. Below `stop`, add:

```python
    def beside(self, by):
        """The same healthy machine with a good sensor, standing `by` rad from the job's start, and the whole job moved along with it. Without moving the job, the robot computer would pull the arm back across the gap."""
        k = ('beside', by)
        if k not in self.kept: b = copy.copy(self); b.kept = {}; b.job = replace(self.job, q0=[q + by for q in self.job.q0], moves=[[(t, d, to + by) for t, d, to in m] for m in self.job.moves]); self.kept[k] = b
        return self.kept[k]
```

**b) `play()`, line 213.** Old, start of the line:

```python
        free, good = self.free(), self.stop(s.t + ask); T = free.trace;
```

New:

```python
        yard = self.beside(-fs[0].value) if case.before else self; free, good = self.free(), yard.stop(s.t + ask); T = free.trace;
```

After line 214 (`if free.stopped_t is not None: ...`) add:

```python
        if yard.free().stopped_t is not None: return dict(row, outcome='spoiled', why='the healthy run beside the job was stopped')
```

The sign is right: a sensor that reads `value` too much puts the arm at `q0 - value`, as line 215 says.

**c) `play()`, lines 224 to 228.** Old:

```python
        # a fault that harms nothing until somebody sees it: the hand went on with its plan, and all of that would count as 'beyond a healthy stop'. So the wrong part is counted from the moment of the first action
        wrong = z['beyond_healthy_mm']; ta = s.t + 1e-3 * seen[0][0] if seen else None
        if seen and not asked and seen[0][0] > 5. and 'why' not in row:
            early = (R['t'] >= s.t) & (R['t'] <= ta); before = mm * float(np.abs(R['j0.q'][early] - np.interp(R['t'][early], T['t'], T['j0.q'])).max(initial=0.)); row['off_before_mm'] = before
            if before < scoring.SEEN_MM and ta < s.t + AFTER - .01: wrong = scoring.score(r, self.stop(round(ta, 5)), t0=ta)['beyond_healthy_mm']
```

New:

```python
        # One rule for every row: the yardstick is the same healthy machine, ordered to stop at the first sign of trouble or at the order, whichever came first. Both are looked at from the strike on, so planned travel until then is nobody's fault
        ta = s.t + 1e-3 * seen[0][0] if seen else None; starts = [s.t + ask] * asked + ([math.ceil(ta / core.H - 1e-6) * core.H] if seen else []); wrong = z['beyond_healthy_mm']      # a planned stop is heard at the next exchange step anyway, so faults seen in the same step share one yardstick
        if starts: wrong = scoring.score(r, yard.stop(min(*starts, self.s.t + AFTER - .01)), t0=s.t)['beyond_healthy_mm']
        if seen and not asked: Y = yard.free().trace; early = (R['t'] >= s.t) & (R['t'] <= ta); row['off_before_mm'] = mm * float(np.abs(R['j0.q'][early] - np.interp(R['t'][early], Y['t'], Y['j0.q'])).max(initial=0.))
```

Four details that are easy to get wrong:

- **`self.s.t`, not `s.t`, in the last limit.** Faults with a fixed moment have `s.t` = 0, but the run ends 0.45 s after the drawn moment. "Brake never opened" is noticed after 611 to 688 ms. Today's code uses `s.t` and so never scores that row from its first sign.
- **`off_path_mm` keeps the unmoved job.** A sensor that slipped by one motor turn makes the arm do its whole job 168 mm away. Compared with a moved job it would score near 0 and become "no effect". `tests/test_joint_repairs.py` guards this: "missed", 168 mm.
- **`off_before_mm` stays absent for ordered stops.** `studies/reveinjoint/run.py:75` reads `noticed_ms` whenever it finds that number, and an ordered stop may have none.
- **`beyond_healthy_mm` keeps its old meaning**, from the strike or the order, except that it uses the moved job for slipped sensors. An existing test and the film gallery rely on the old meaning.

**Why not "distance off the path plus distance beyond"?** The healthy arm and the faulty arm are measured from the same place, so the first distance is already inside the second. An arm that runs 40 mm ahead and then stops perfectly is 40 mm too far; the list's wording gives 80. For machine 14 the wording would give 48 instead of 46 mm.

**What the new rule does not see:** an arm that leaves its path and comes back, or lags behind, scores 0 if it stays inside the travel of the healthy arm. The longer nobody notices, the longer that free stretch is. So show it. In `cases/report.py`, `table()`, before `'\n'.join(L + ['', '## What this does not show'`, add:

```python
    back = [r for r in d['faults'] if r['outcome'] == 'stopped' and (r.get('wrong_mm') or 0) <= scoring.LIMIT_MM < (r.get('off_before_mm') or 0)]; L += ['', f"**{len(back)} stopped runs count as within {scoring.LIMIT_MM:.0f} mm although the hand was further than that off its path before anybody acted** (at most {num(top([r['off_before_mm'] for r in back]))} mm). They had come back, or lagged behind."]
```

### F4, `cases/report.py`: the page must show the repaired number

The page prints `beyond_healthy_mm` today, so without this change 244 mm would stay on it. In `blocks()` change `'beyond_healthy_mm'` to `'wrong_mm'` in these places:

- in `lines()`: both `g(rows, 'beyond_healthy_mm')`;
- in the row of `out['fastest']`: both `g(v, 'beyond_healthy_mm')` inside `two`, and `g(x[2], 'beyond_healthy_mm')` in the sort key. `two` also fills the table "Broken part, then a planned stop".

In `table()`, old: `**Wrong motion**: the same, but where the hand was still on its plan until somebody noticed, counted from that moment: before it, the joint only did its work.` New: `**Wrong motion**: the same, but the planned stop begins at the first sign of trouble or at the order, whichever came first.`

Line 41 of the page, new: "**Beyond a healthy stop:** further than the same machine goes when it is ordered to stop at the first sign of trouble, or at the order if that came first. Along the path too." Line 42, new: "**Within 25 mm:** counted in the same distance."

### F4, other copies of the rule

| Place | What is there | What to do |
|---|---|---|
| `studies/boardfirmware/injoint.py:20` | Its own `go()` with `work.JOBS[self.s.job]` | Change to `self.job`. None of its faults starts beside the job, so no number depends on it |
| `studies/holdarm/study.py:72-73` | A second version: limits 5 ms and 20 mm, and only for stops nobody ordered. So F4a and F4c exist there too | Text below, with its own rerun |
| `studies/reveinjoint/run.py:75` | Adds `wrong_from_notice_mm`: a third copy of the old rule, with a yardstick that does not move for slipped sensors | **Does not inherit the repair.** Leave the stored rows. Before its next run, make the last statement of that line `row['wrong_from_notice_mm'] = row['wrong_mm']`. Otherwise the table lines for later limits (`table.py:26`, `:104`, 5 and 13 mm) mix two rules |
| `studies/reveinjoint/table.py:69` (`OWN`) | Counts "stop wire" as an act of the drive itself | No change. After F5 a reset is called "reset lead", which is not in that list, so it counts for the board. That is right, but the page's counts move at the next run |
| `studies/watchmore/runs.py`, `openstack/viewer/film.py` | Use `Bay` or `score()` | No change. WATCHMORE's rows change when rerun |
| `leg.py`, `predict.py`, `studies/landcatch/on_joint.py`, `tests/test_joint_all.py` | Healthy stop at the strike. Their faults are frozen or silent drives | Leave. Frozen is seen after 0.2 ms, at most 0.2 x 2.5 = 0.5 mm |
| `studies/wholeleg/study.py:74-75` | Own distances of a foot | **Not checked.** See repair 1 |

For `studies/holdarm/study.py`, old lines 72 and 73 become:

```python
        ta = ta and round(ta, 4); first = min([x for x in (ask, ta) if x] + [s.t + AFTER - .01])      # 0.05 ms, at most 0.13 mm: every moment is one kept file
        if ta and first != (ask or t0): z2 = measure(T, free.trace, self.old(first).trace, t0, log, err); row['beyond_from_fault_mm'] = z['beyond_mm']; z['beyond_mm'] = z2['beyond_mm']; z['outcome'] = z2['outcome'] if z['outcome'] == 'falls' else z['outcome']
```

`ta` may be an ordinary step after the order there. That does no harm, because the order is then the smaller number. This version was read, not worked through for every way of holding.

### F5, the model

**a) `native.py`.** Below `DIODE`, add a second substitution. `studies/capstone/joint.hpp` itself stays untouched, because other studies compile it.

```python
# A chip in reset runs nothing: no program, no health pulses, no orders, no new error code. stop_gates() alone only switches the transistors off.
# No time step of its own: a step more would change the last digits of every run whose transistors were off before the reset.
HOLD = ('studies/capstone/joint.hpp', [('double off_due = 1e300, off_t = -1, hang_t = -1;', 'double off_due = 1e300, off_t = -1, hang_t = -1, hold_due = 1e300;'),
                                       ('      if (off_due <= t + EPS) { off_due = 1e300;', '      if (hold_due <= t + EPS) { hold_due = 1e300; dead_mcu = true; pend.clear(); }\n      if (off_due <= t + EPS) { off_due = 1e300;')])
```

**Why no time step of its own.** The first version of this page also shortened the step to end at `hold_due`. In a frozen run the guard switches off after 0.2 to 0.4 ms and the reset comes at 3.4 ms (stored rows). `stop_gates()` then does nothing, so the extra step would be new. The motor model works in steps of at most 4 us (`bench/plant.hpp:228-231`), and a new cut changes the last digits. The locked prediction has frozen runs, so its replay would have said "not the same". Now:

- **Transistors still on:** `off_due` ends the step at the same instant, as today.
- **Transistors already off:** the program dies at the next step the model makes anyway. The test stands before `sample()` and `control()`, so no program step can slip through.

In `tree()`: old `for f, pairs in (DIODE, *swaps):`, new `for f, pairs in (DIODE, HOLD, *swaps):`. In `lib()`: before `('jc_report', None, [P, P])` add `('jc_hold', None, [P, D]), `.

`dead_mcu` exists already for a chip without supply: `control()` then returns at once, takes no orders and steps no program. Each of the two old texts occurs exactly once in `joint.hpp` (counted with grep).

**b) `core.cpp`.** Below line 19 add:

```cpp
void jc_hold(void *p, double when) { auto &j = ((Port *)p)->s.j; j.hold_due = std::min(j.hold_due, when); j.stop_gates(when); }      // reset or crash: the program stops too. jc_reset only switches the transistors off
```

**c) The two callers.**

| File | Old | New |
|---|---|---|
| `drives.py:65` | `self.L.jc_reset(self.h, self.t + RESET_S)` | `self.L.jc_hold(self.h, self.t + RESET_S)` |
| `cases/level1.py:47` | `self.is_reset = True; self.L.jc_reset(self.h, self.t)` | `self.is_reset = True; self.L.jc_hold(self.h, self.t)` |

**Leave two callers alone.** `drives.py:66` is the older drive's stop wire, where only the outputs go off. `cases/level1.py:54` is the stopped clock, whose program is already frozen.

**d) The lists of functions.** Old `'jc_reset', 'jc_report'`, new `'jc_reset', 'jc_hold', 'jc_report'`, in `cases/level1.py:25`, `studies/reveinjoint/native.py:47` and `studies/landcatch/on_joint.py:26`.

**e) The second compiler.** `studies/reveinjoint/native.py` has its own `tree()`: old `for f, pairs in (N.DIODE, *swaps_):`, new `for f, pairs in (N.DIODE, N.HOLD, *swaps_):`. If this is forgotten, compiling fails loudly. LANDCATCH needs nothing: it calls our `tree()`, and its own substitutions still find their texts once each. By reading; only a compile proves it.

### F5, the trace and the scorer

**`cases/play.py`, class `Drive`.** The trace records what *reached* the drive, after broken wires.

- End of `set_up`: add `; self.got = dict(reset=0., stop_open=0.)`.
- In `advance`, old `        y = self.inner.advance(t_end, x)`, new `        self.got = dict(reset=float(x.reset), stop_open=float(x.stop_open)); y = self.inner.advance(t_end, x)`.
- New method: `def truth(self): return {**self.inner.truth(), **self.got}`.

**`cases/scoring.py:61`.** Old:

```python
        elif not ordered: out.append((1e3 * (a - t0), 'drive watchdog', 'outputs off'))
```

New:

```python
        elif not ordered: low = lambda n: p + n in T and T[p + n][:off[0] + 1].max() > .5; out.append((1e3 * (a - t0), 'reset lead' if low('reset') else 'stop wire' if low('stop_open') else 'drive watchdog', 'outputs off'))
```

In `LAYERS` (line 41), before `('alive timer', ...`, add `('reset lead', 'the stop board let the reset lead fall without a word in its log'), `.

This only works together with the model repair. Today the program lives on for 100 us, reports code 66, and the stop wire gets the credit. The text stays "outputs off", because the film gallery refuses texts it does not know (`tests/test_viewer.py`).

## 4. What is retired

| Stored thing | What happens | How to handle it |
|---|---|---|
| `cases/results/level1-`, `fastest-`, `level0-`, `believed-confirmation`, `levels-confirmation`, both `layers-*` | Every distance may change. The new row in "Which part acted" also changes every summary | Run them again completely. Move the old files to `results/superseded/`. **Do not use `report again`:** it would print old rows under the new definition |
| `report.patch` | Refuses, because it replays rows that must not change | Right. Leave it |
| Stored pieces in `build/joint/pieces` | Get new names, because the name contains a hash of the files | Nothing to do |
| `test_joint_all.py`: headline, page tables | Red until the page is filled from the new rows | Run `report page`, then correct the sentences by hand. Never edit an expected number to fit |
| `test_published_tables_come_from_their_numbers` | Red from the moment `scoring.py` and `report.py` change until the reruns are in | Expected. Say so in the report |
| `test_work_done_before_anybody_noticed...` | Stays green by reading: beyond over 100, wrong under 40, off before under 2 mm | If it turns red, that is a finding |
| `results/leg.json`, `cases/results/backups.json` | F4 does not touch them. F5 should not either: the reset comes after the outputs are off or switches them off as before | Rerun with repair 1. F5 alone must give the same digits |
| **Locked prediction** `predictions/first-heavy-joint.json` | Never edited. Its checksum stays right. `predict check` will list `core.cpp`, `native.py`, `drives.py`, `play.py`, `scoring.py`, `cases/level1.py` as changed | Correct behaviour. A new prediction gets a new name (F21) |
| `results/prediction-replay.json`, "three of the 40 machines" | Says that *today's* programs give the locked numbers. Untrue after repair 1 | Keep as history, and date the sentence. See card 1 |
| Film gallery | F4 leaves the film numbers alone, except a film of a slipped sensor. A film of a reset loses its late error code | Remake with repair 1 |
| WATCHMORE, BOARDFIRMWARE, REVEINJOINT, HOLDARM results | Scored with the old rule | Mark each page "scored before repair 2" until rerun. REVEINJOINT runs from a frozen copy, so it does not change by itself |

### Clashes with other changes

Cards are in `docs/independent-commercial/library/guide/apply/`. Every old text above was counted in the live files on 2026-12-23: each stands there exactly once, except `'beyond_healthy_mm'`, whose places are listed.

| Change | Same place? | What to do |
|---|---|---|
| **[Card 7](../guide/apply/win-07.md)** (first aim at the measured angle, refuse above 65 mrad) | No shared line, but it **removes the F4b fault itself**. The robot computer no longer pulls the arm across the gap | Land and rerun this repair first. After card 7 the row "slipped otherwise while off" should show mostly refusals and short distances. That is card 7's doing, not proof of F4b. `test_a_job_left_behind_pulls_the_arm` turns red, as its text says |
| [Card 14](../guide/apply/win-14.md) (saved angle) | No. It passes `records` to the fault run only, so the yardstick runs without the check | Nothing. The record must be the healthy angle, as the card says |
| [Card 5](../guide/apply/win-05.md), [15](../guide/apply/win-15.md), [16](../guide/apply/win-16.md) | No shared line. Card 5 adds a file, card 15 edits `host.py`, `boards.py` and `recorder.py`, card 16 the drive patch and the board program | Nothing |
| [Repair 3](03-planted-and-still-on.md) | Same lines of `report.py` (99, 251) and same files `play.py`, `scoring.py`, but other words | Repair 3 first, with its recount of old rows |
| [Repair 4](04-relay-help.md) | Rewrites the middle of the `__init__` line and `stop()` in `Bay` | Both fit. Our `; self.job = ...` stays at the end of the line. `beside()` copies the bay, so its new `stop()` works there too |

## 5. What to rerun

**Light, in this order.** Stop when a number is far from the hand value.

1. Test A. No drive runs. Seconds.
2. Tests B and C. About 15 runs. A run took roughly 1.4 to 7 s of one core in the stored tables, so under two minutes.
3. Card 1 below.
4. "Drive supply wire cut" on machine 14, "slipped otherwise while off" on 16 machines, "drive crashes in motion" on 16 machines. About 70 runs, 2 to 8 minutes.

**Heavy, once, together with repair 1 and repair 3.** Every row needs its own yardstick now, so more healthy stops are played. The growth below is an upper limit: it assumes that no two faults share a yardstick.

| Table | Stored time | Rows with a first sign / extra stops today | Runs today, about | Upper limit |
|---|---:|---|---:|---:|
| `level1-confirmation` | 862 s | 1227 / 155 | 2450 | x 1.44 = **1240 s** |
| `fastest-confirmation` | 904 s | 366 / 78 | 540 | x 1.53 = **1390 s** |
| `layers-moving-selection` | 1380 s | 943 / not counted | 2400 | x 1.4 = **1930 s** |
| `level0-confirmation` | 2471 s | at most 52 / not counted | 100 | x 1.5 = **3700 s** |

- **Together:** 8260 s, about 2.3 hours of the heavy queue at most. The runs behind the last factors are rough counts from the list of faults.
- **Then:** `report twin confirmation`, the older drive's table (21 s stored) and `report page`.
- **HOLDARM and the other studies** are extra. I did not look up their times.

## 6. Expected by hand

All before repair 1. It works the other way: a shorter healthy stop makes "beyond" larger.

| Number | Today | After F4 and F5 | How |
|---|---:|---|---|
| Slipped otherwise while off, within 25 mm | 8 of 16 | **0 of 16** | Smallest stored movement 34.8 mm (machine 12). It was pulled up, so the sag of the yardstick takes nothing off: 9.8 mm of room. The smallest one pulled down is machine 11: 57.2 less at most 14.6 mm = 42.6. Only before win 7, see section 4 |
| The same, middle / worst | 35 / 90 | about 65 to 68 / 86 to 90 mm | Middle of the 16 stored movements: (66.6 + 69.4) / 2 = 68.0. Worst: 85.6 pulled up (machine 7), or 89.8 pulled down less the sag (machine 9) |
| Supply wire cut, machine 14 | 244 | **about 46 mm** | 302.9 moved - 162 planned until 77.1 ms - 95 healthy stop |
| The same with a weak brake | 310 | about 112 mm | 310 - 198, if the worst row is again machine 14 |
| Battery lost, worst, on the page | 312 | about 12 mm | The detailed table already says so |
| Joint sensor slipped, top speed, ordered | 0 on 16 machines | about 26 to 55 mm | Machine 0: 133.9 - 7.5 - 87.7 = 39 |
| Top speed, ordered stops within 25 mm | 48 of 64 | about 32 of 64 | The slipped-sensor row leaves |
| Crash, noticed, middle / worst | 0.7 / 8.9 | about 0.2 / 0.2 ms | As with a stopped clock |
| Crash, worst distance | 25.2 | about 17 mm | Machine 11 falls to about 16. Machine 6, 17.9 today, falls to between 16.8 and 17.2 |
| False "drive error check" after a reset | 31 and 6 rows | 0 | [core review](../code-joint/core-REVIEW.md) |
| "Stop wire" first | 37 | 5 | 32 go to "reset lead". 5 are real broken stop wires |
| **Within 25 mm, nobody asked** | **699** | **about 692** | 699 - 8 + 1, then a few more from F4c |

**F4c flatters us, so say so on the page.** Dropping the planned travel before the first sign only makes scores smaller. At top speed 1 ms is 2.5 mm. Rows between 25 and 38 mm can cross the line downwards: at most 23 rows of the random table and 99 of the top-speed table lie there. Most of them were seen within 0.3 ms, which is worth under 1 mm.

**Would it change our advice?** Not the choice of moteus drives with small stop boards: no count of stopped runs moves. These results would:

- **The slipped sensor at top speed goes well over 55 mm.** Then our own board's stop, not the fault, is the problem: it resets the drive where a planned stop would hold the arm. The board should then ask for a planned stop first, as long as the drive still works.
- **Distances outside the crash row move by more than 0.1 mm from F5 alone.** Then the reset did more in the model than we think, and F5 must be taken out again.
- **The slipped-sensor row stays under 25 mm anywhere.** Then the arm mostly sags, and the "free gap" explanation is wrong.

### Experiment card 1: does this repair change only what it should?

- **Question:** do F4 and F5 without repair 1 leave the locked numbers alone?
- **Why it matters:** the prediction has frozen and silent drives and planned stops, but no crash, no slipped sensor and no scoring by `play()`. So nothing in it may move. That is a free test for side effects.
- **Method:** in a separate copy of the tree, F4 and F5 only. Then `predict replay 100 101 102`. In the copy, because the command overwrites a stored file.
- **Expected by hand:** `same: true` three times, digit for digit. The program dies without a time step of its own (section 3, F5), so the motor model cuts time exactly as before.
- **Would change our minds:** any changed digit.
- **Load:** light, 18 runs. **Priority:** first, before repair 1 goes in.

### Experiment card 2: is the free stretch hiding falls?

- **Question:** how many runs within 25 mm had been over 25 mm off their path before the first sign?
- **Why it matters:** the new rule forgives an arm that comes back inside the healthy travel.
- **Method:** read the new line in the table. Look at the traces of the worst three.
- **Expected by hand:** a few, mostly arms that stood still while the plan went on ("one order repeated for ever").
- **Would change our minds:** one upward run that dropped by more than 25 mm. Then store the drop as its own number.
- **Load:** none after the rerun. **Priority:** medium.

## 7. What stays unproven

- **None of this code has run.** Two readers checked the tests line by line against `play()` and `score()`, not with Python. Weakest point: the C++ text is uncompiled.
- **Today's column in test C** comes from stored rows, except the first line, which has no exact value.
- **The yardstick may itself be bad.** Nobody checks that the healthy stop held. In the layer study it is even played without the layer ([repair 4](04-relay-help.md)).
- **A stop that ends in a fall** still has a meaningless distance.
- **"First sign" is not "first useful action".** In the ordered rows I opened, the brake gripped 25 to 32 ms after the first sign, so a real stop had begun. The exception is "brake plus switch stuck on": sign at 34 ms, grip 35 to 44 ms later. That delay is the fault, and the new rule counts it.
- **After a real crash the chip restarts.** The model keeps it dead, which holds only while the stop board pulls the reset lead.
- **Nothing here says anything about hardware.** Repair 1, the friction and the play decide the true distances.

## Checked by a second reader

*2026-12-23, by reading only. Nothing was run. Opened: `play.py`, `scoring.py`, `report.py`, `level1.py`, `faults.py`, `work.py`, `core.cpp`, `core.py`, `drives.py`, `native.py`, `host.py`, `boards.py`, `image/level1.py`, `joint.hpp`, `twin.cpp`, both joint test files, the studies named above, and the stored rows.*

**Wrong, now corrected in place:**

1. **The reset event would have broken the locked replay.** It cut a time step of its own at the reset. In frozen runs the transistors are off long before the reset (0.4 against 3.4 ms in the stored row of machine 0), so today there is no cut there. Card 1 would have failed, and blamed the repair for a rounding effect. The event now waits for the next step the model makes anyway.
2. **Test B could turn red on a good machine.** Its 10 mm limit came from the nominal gear. Drawn machines may sag 14.6 mm. The limit now comes from the machine's own stiffness and play.
3. **Half of test B proved nothing about the repair,** and card 7 will turn it red. It is now a test of its own that says so.
4. **"Only 3.5 mm of room" was wrong.** The run with 34.8 mm was pulled up, and sag does not shorten a movement upwards. The room is 9.8 mm. Middle and worst were corrected too.
5. **One caller was wrongly left alone.** `studies/reveinjoint/run.py:75` holds its own old yardstick and does not inherit the new one.
6. **Clashes were missing.** Card 7 removes the F4b fault itself, so its effect must not be booked as ours.

**Checked and right:**

- **Old texts:** each stands in the code exactly as quoted, once.
- **Test A:** all six cases, traced by hand through `play()`, give the "today" and "after" columns. "Order comes first" passes today too. It is a guard, not a failing test.
- **The two new lines in `class Arithmetic`:** fail today with "drive watchdog", pass afterwards.
- **Signs:** the arm stands at `q0 - value`, so `beside(-value)` is right.
- **Orders before the strike** ("during a planned stop", 15 ms earlier): the smaller moment is still the order, so those rows do not change.
- **The board has no fixed joint range** (`part.c`: ±1e9), so a moved job is not stopped for its place.
- **LANDCATCH and Revision E:** their own substitutions still find their texts once.

**Does the repair hide a fault?** Partly, and the page says where. The new rule forgives an arm that strays and comes back inside the healthy travel. The added line in the table counts those runs, so it must go in together with F4. F5 removes its fault: the program really stops.

**Still needs a run:**

- The compile, for all three users of `joint.hpp`.
- Test C, above all "under 0.1 ms apart" and the 58 mm limit. Both rest on stored rows of another fault.
- Card 1, digit for digit.
- That no healthy machine is stopped beside its job. Such rows become "spoiled" and leave the totals, so count them.
- `studies/holdarm`: its new lines were read, not traced for every way of holding.
