# Repairs 6 and 7: the jump check, and the distance of the weak-voltage fix

**Both faults are real in today's code. The one-line cure for the jump check in the fix list has a trap of its own, so this page gives a slightly different one.** The weak-voltage score needs no new run, only a second column. The outside watcher does need one.

- **Status:** written 2026-12-23 from reading and hand sums. Nothing was compiled or run, and no code was changed. Every project number is our simulation or a hand sum.
- **Sources:** [FIXLIST](../code-studies/FIXLIST.md) repairs 6 and 7, [guardpack](../code-studies/guardpack.md) and [its review](../code-studies/guardpack-REVIEW.md), [weakout](../code-studies/weakout.md) and [its review](../code-studies/weakout-REVIEW.md), then the code itself. Paths are relative to `independent/commercial/`. `S/` means `studies/`.

Terms used below:

- **Slip:** the motor's angle sensor jumps to a wrong value and stays there. 46 electrical degrees is 0.8 / 20 = 0.040 rad at the shaft of the M8325s, which has 20 pole pairs.
- **Room:** how far a reading may be from the expected angle before the check objects.
- **Step:** one run of the drive's control loop, 50 µs at 20,000 a second.
- **Note-taker:** a copy of the check that only writes down when it would have acted.

---

# Repair 7: the jump check

## 1. The fault

The check allows a room that grows by 0.0225 rad each step, so a slip of up to 0.245 rad is accepted before the ten steps are over. The largest slip that matters, half an electrical turn, is only 0.157 rad.

- **Where:** `S/guardpack/snap/guard/drivecheck.c:11`, with the speed from `S/guardpack/sim.py:59` (2.5 × 12 × 15 = 450 rad/s).
- **Sentences affected:**
  - GUARDPACK.md: "The price is a blind spot at low speed", and its counts "24 of 263" and "0 of 96".
  - RECOMMENDATION.md, "Blind spots": a slip of an eighth of a turn was "never" caught in a one-second move.
- **Confidence:** high. Code, sums and stored rows agree.

## 2. The trap in the simple cure

The fix list says: compare with the last good angle plus speed times time, with 0.025 rad of room. By hand, **one** slightly wrong reading then stops a healthy, still motor.

1. The motor stands still. One reading is 0.0245 rad off. That is inside the room, so it becomes the new "good" angle.
2. The speed estimate jumps to 0.0628 × 0.0245 rad / 50 µs = 30.8 rad/s. (0.0628 is the filter's share for one step: 2π × 200 Hz × 50 µs.)
3. The next reading is right again. The check now expects 0.0245 + 30.8 × 50 µs = 0.0260 rad. The true 0 is outside the room.
4. The expected angle walks on by 0.0015 rad a step. Ten refusals follow, and the check latches a fault on step 11.

- **Size of the trap:** single errors between 0.0235 and 0.025 rad at 20 kHz. That is narrow, but today's code does not have it.
- **Cure:** move the "good" angle only halfway to each accepted reading. Step 3 then expects 0.01225 + 0.0015 = 0.0138 rad, and the true reading is accepted.
- **A second trap:** the note-takers never stop at ten (`jump_n` is 2^30 in `S/guardpack/prepare.py`, `JOINT`). With a fixed room they would refuse for ever and keep an old speed, which spoils the winding note. So the check must accept the new angle after ten refusals.
- **Confidence:** high on the sums, medium on the size in practice. The review saw a wrong speed freezing the check only for the counter's shortcut (its new bug A), not for these two cases.

## 3. The test to write first

**Where:** `tests/test_guardpack.py`, a new class after `ByHand`.

First make the test compile the text that is really built. Today it compiles the untouched copy. In `setUpModule`, old text:

```python
so = TMP.name + '/dc.so'; sp.run(['gcc', '-O2', '-shared', '-fPIC', str(prepare.SNAP / 'guard/drivecheck.c'), '-lm', '-o', so], check=True); LIB = C.CDLL(so);
```

New text (works before the repair too, because `CHECK` is then missing):

```python
so = TMP.name + '/dc.so'; src = Path(TMP.name, 'dc.c'); src.write_text(prepare.swap((prepare.SNAP / 'guard/drivecheck.c').read_text(), getattr(prepare, 'CHECK', []), 'drivecheck.c')); sp.run(['gcc', '-O2', '-shared', '-fPIC', '-I', str(prepare.SNAP / 'guard'), str(src), '-lm', '-o', so], check=True); LIB = C.CDLL(so); LIB.dc_judge.argtypes = [C.POINTER(Dc)] + [C.c_float] * 4;
```

The new class:

```python
class Jump(unittest.TestCase):
    """The angle-jump check alone, heavy joint, 20 kHz. Step 1 is the first wrong reading."""
    def feed(self, extra, w=0., n=60, before=2000, jump_n=10):
        dt = 1 / 20000; d = Dc(); c = Cfg(dt, 2.5 * 12 * S.N, .029, 0, 1, 0, 1e9, 0, 1e9, 20, jump_n, 1 << 30, 1 << 30, 0); LIB.dc_init(C.byref(d), C.byref(c)); at = None
        for k in range(before + n):
            x = (w(k * dt) if callable(w) else w * k * dt) + (extra(k - before + 1) if k >= before else 0.)
            if LIB.dc_judge(C.byref(d), math.remainder(x, 2 * math.pi), 0, 0, 0) and at is None: at = k - before + 1
        return at, d.w

    def test_a_slip_is_caught_at_step_ten(self):
        """Half, a quarter and an eighth of an electrical turn: 0.157, 0.0785 and 0.040 rad. All are outside 0.025 rad for ten steps."""
        for x in (math.pi / 20, math.pi / 40, .8 / 20):
            for s in (1, -1): self.assertEqual(self.feed(lambda n: s * x)[0], 10, (s, x))
    def test_an_eighth_of_a_turn_is_caught_at_full_speed(self):
        for s in (1, -1): self.assertEqual(self.feed(lambda n: s * .04, w=180.)[0], 10)
    def test_a_sixteenth_of_a_turn_is_still_missed(self): self.assertIsNone(self.feed(lambda n: .020)[0])
    def test_short_errors_are_not_a_slip(self):
        """One reading 0.0245 rad off: the simple cure stops here at step 11. Nine readings 0.040 rad off, then right again."""
        self.assertIsNone(self.feed(lambda n: .0245 * (n == 1))[0]); self.assertIsNone(self.feed(lambda n: .04 * (n <= 9))[0])
    def test_the_hardest_healthy_start_passes(self):
        """The be8108 gains 2 x .06148 x 20 / 1.2e-4 = 20,500 rad/s2 for 10 ms (gear_lag in S/guardpack/counting.py; the M8325s 18,300), with readings 0.002 rad off to and fro."""
        a = 20500.; T = .01; go = lambda t: .5 * a * t * t if t < T else .5 * a * T * T + a * T * (t - T)
        self.assertIsNone(self.feed(lambda n: .002 * (-1)**n, w=go, before=0, n=1000)[0])
    def test_a_note_taker_finds_the_speed_again(self):
        """Its jump rule is off. After a slip and 1,000 steps at 100 rad/s it must know that speed."""
        self.assertAlmostEqual(self.feed(lambda n: .157 + 100 * n / 20000, n=1000, jump_n=1 << 30)[1], 100, delta=1)
    def test_no_joint_has_a_room_wider_than_an_eighth_of_a_turn(self):
        t = prepare.swap((prepare.SNAP / 'guard/drivecheck.c').read_text(), prepare.CHECK, 'drivecheck.c'); room = float(re.search(r'DC_JUMP_ROOM ([.\d]+)f', t)[1])
        for k, z in S.KINDS.items():
            for j in z['joints']: self.assertLess(room + .01, .8 / j['pp'], (k, j['pp']))
```

**What each must show, by hand:**

| Feed (still motor unless said) | Today | Simple cure | This repair |
|---|---|---|---|
| Slip 0.157 rad | never. Room is 0.155 at step 6 and 0.1775 at step 7, so it is accepted | step 10, 0.5 ms | **step 10** |
| Slip 0.0785 rad | never, accepted at step 3 (0.0875) | step 10 | **step 10** |
| Slip 0.040 rad | never, accepted at step 1 (0.0425) | step 10 | **step 10** |
| Slip 0.040 rad at 180 rad/s | never | step 10 | **step 10** |
| Slip 0.020 rad | never | never | never |
| One reading 0.0245 rad off | never | **step 11, a false stop** | never |
| Hardest healthy start | never | never | never |
| Room against 0.8 / pole pairs | error, no `CHECK` | 0.035 < 0.0381 | 0.035 < 0.0381 |

- **Red today:** the first two tests and the last one. The other four are guards: they pass today and must still pass afterwards.
- **Healthy margin by hand:** the be8108 joints are the hardest case, 2 × 0.06148 × 20 A / 1.2e-4 kg·m² = 20,500 rad/s². The M8325s gives 18,300. In one step the speed estimate lags by 20,500 × 0.0008 s × 50 µs = 0.0008 rad. Moving halfway doubles that to 0.0016 rad. Readings 0.002 rad off to and fro add at most about 0.005 rad. The room is 0.025 rad.

**Four old tests in the same file ask for the blind check.** The fix list names two, at lines 70 and 86. By reading, line 86 (nine and eleven readings 1.5 rad off) should still pass. These must change:

| Test | Old text | New text |
|---|---|---|
| `test_a_46_degree_slip_is_missed_at_rest` (line 68) | `self.assertIsNone(r['trip_t'])` | `self.assertEqual(r['dc_fault'][0], 1); self.assertLess(r['dc_t'][0] - .5, 6e-4); self.assertLess(r['trip_t'] - .5, .005)`. Rename it `..._is_caught_at_rest` and replace its docstring |
| `test_a_46_degree_slip_is_stopped_in_a_fast_move` (line 71) | `self.assertEqual(r['dc_fault'][0], 2)` | `self.assertEqual(r['dc_fault'][0], 1)`. The jump check is now first |
| `test_without_the_speed_error_rule_a_quarter_turn_slip_at_the_elbow_is_noticed_late` (line 84) | `self.assertTrue(b['trip_t'] is None or b['trip_t'] - t > .02)` | `self.assertLess(b['trip_t'] - t, .005)`. 1.57 / 21 = 0.075 rad is three rooms wide. Rename it too, because "noticed late" is no longer true |
| `test_a_gear_does_not_untwist_faster_than_the_rotor_can_turn` (line 104) | `self.assertEqual([(round(x[0]), x[2], x[3]) for x in old], [(1356, 31, 0)])` | `self.assertIn((1356, 31, 0), [(round(x[0]), x[2], x[3]) for x in old])`. By hand the old stop stays: it needed over 0.0325 rad × 15,000 = 487 rad/s in one millisecond, and the repaired check trips from about 242. So more stops are likely, and "exactly one" would fail. The half with `gear_lag=1` must stay empty |

## 4. The repair, for every copy

There are three identical copies of the check (same checksum): `S/guard/`, `S/falsestop/snap/guard/` and `S/guardpack/snap/guard/`. No patch folder of ours holds it, so no firmware for a real drive carries the fault yet.

| Copy | What to do | Why |
|---|---|---|
| `S/guardpack/snap/guard/drivecheck.c` | Leave the file. Repair it through the replacement list in `S/guardpack/prepare.py` | This study already lists all its changes that way, and the sealed copy stays readable |
| `S/guard/drivecheck.c` | Leave it, and add a line to GUARD.md | Its programs are frozen by `S/guard/results/frozen.sha256`. There the check works: 10 × 130 rad/s / 15,000 + 0.02 = 0.107 rad, against a half-turn slip of 0.449 rad |
| `S/falsestop/snap/guard/drivecheck.c` | Leave it, and add a line to FALSESTOP.md | Sealed by `snap/SHA256SUMS`. Its result, ten bad readings in a row, does not change |

**`S/guardpack/prepare.py`, new list.** Insert it before the line that starts with `SOFT = [`:

```python
CHECK = [      # the jump check: expected angle carried on at the last good speed, with a fixed room
    ('#define TURN 6.2831853f', '#define TURN 6.2831853f\n#define DC_JUMP_ROOM .025f      /* rad at the motor. Must stay under .8 / pole pairs. A speed above .015 / dt when the check starts is refused */\n#define DC_JUMP_GIVE_UP 10      /* then the new angle is accepted. A jump_n above this never fires */'),
    ('  const float room = (float)(s->n_jump + 1) * c->max_speed * c->dt + .02f; const int out = fabsf(wrap(enc - s->good)) > room;',
     '  const float miss = wrap(enc - s->good - (float)(s->n_jump + 1) * s->w * c->dt); const int out = fabsf(miss) > DC_JUMP_ROOM;'),
    ('if (out) ++s->n_jump; else {', 'if (out && s->n_jump < DC_JUMP_GIVE_UP) ++s->n_jump; else {'),
    ('s->n_jump = 0; s->good = enc; }', 's->n_jump = 0; s->good = out ? enc : wrap(enc - .5f * miss); }      /* halfway: one reading just inside the room must not carry the angle off */'),
]
```

**Same file, `build()`.** Old text:

```python
        (s / 'joint.hpp').write_text(swap((s / 'joint.hpp').read_text(), JOINT, 'joint.hpp'));
```

New text:

```python
        (s / 'drivecheck.c').write_text(swap((s / 'drivecheck.c').read_text(), CHECK, 'drivecheck.c')); (s / 'joint.hpp').write_text(swap((s / 'joint.hpp').read_text(), JOINT, 'joint.hpp'));
```

**Same file, a stamp.** The test only rebuilds when a program is missing, so it would go on using the old one. Old and new text at the end of `build()`:

```python
    print('built', WORK)
```
```python
    (WORK / 'stamp.txt').write_text(stamp()); print('built', WORK)
```

Add this function above `build()`:

```python
def stamp(): return hashlib.sha256(b''.join((HERE / f).read_bytes() for f in ('prepare.py', 'counting.py', 'snap/SHA256SUMS'))).hexdigest()
```

Do this together with the repair, not with the tests: before the repair no stamp is written, so every test run would build again. In `setUpModule`, old text `or b'gear_lag' not in (S.WORK / 'hours').read_bytes()` becomes:

```python
or not (S.WORK / 'stamp.txt').exists() or (S.WORK / 'stamp.txt').read_text() != prepare.stamp()
```

**`S/guardpack/counting.py`, the counter's shortcut.** When the rotor moves less than 0.02 rad in a millisecond, the counter calls the check once and lets it believe that 1/15 ms passed. The check then reads up to 15 times the true speed. That was harmless until the speed was used. Add to `CHANGES`:

```python
    ('const int sub = first[i] || plain ? 1 : (int)C_sub;', 'const int sub = first[i] ? 1 : (int)C_sub; (void)plain;'),      # always at the drive's own rate: the jump check now uses the speed
```

The same shortcut is in `S/guard/count.cpp:107`, `S/falsestop/snap/guard/count.cpp:107` and `S/falsestop/duty.cpp:119`. They run the old check, which ignores the speed, so leave them.

**Words to correct:** the docstrings of `prepare.py`, `counting.py` and `sim.py` (line 4), and of `spin` and `ByHand` in the test, say the check is "UNCHANGED" and "unchanged". GUARDPACK.md says "The card and check code are GUARD's, unchanged and hash-checked". After this repair that is true of the card only.

**For a later port to a real drive:** clear `have` whenever the output stage was off. Today `guard/joint.hpp:84` skips the check then, and the first reading afterwards would be compared with a stale angle.

## 5. Stored results it retires

- **`S/guardpack/results/faults.json`, `bad.json`, `again.json`, `counting.json`:** **copy** all four to `results/growing-room/`, and leave the originals until new ones overwrite them. `tables.py`, the `Page` and `Hours` tests and `S/fresh2/published.py:94-99` open them by name and would crash on a missing file. GUARDPACK.md quotes them until the new rows exist.
- **Raw rows in `build/guardpack/`:** move `*.jsonl`, `hours71.lag` and `hours72.lag` aside **before** any run. `study.py` and `counting.py` skip rows and files that already exist, so old answers would pass as new ones.
- **No checksum changes.** `snap/SHA256SUMS`, `S/guard/results/frozen.sha256` and falsestop's sums stay valid, because no sealed file is touched.
- **Machines:** streams 7703 and 7705 showed this fault, so the repaired check must not be scored on them. Add **two** streams to `STREAM` in `sim.py`, `jump=7709` and `jump2=7711`, because the first and second group of runs used different machines before. My search of the guardpack, guard, falsestop and watcher scripts found no use of either.
- **Every place that names the old streams:** `study.py:47` and `:75` (add `jump="jump"` to both small dictionaries). `again.py:55, 56, 65, 66, 84, 99, 107` (`fresh` becomes `jump2`) and `:79, 81, 92` (`arm_con` becomes `arm_jump`, `confirmation` becomes `jump`). `tables.py`: call `faults("jump")` and `bad("jump")` at the bottom, since both default to `con`. The tests at lines 83, 85 and 147 may keep their machines: they test a known answer and score nothing.
- **Counting streams:** use new ones in place of 71 and 72, for example 73 and 74. `counting.py:88` writes `counting.json` only when the streams are exactly `71+72`, and line 71 has the same default. Change both, or the result is printed and lost.
- **No locked prediction:** I saw no prediction file in the guardpack folder. Write the table in section 7 into the page before the run.

## 6. What to rerun

| Run | Load | Estimate, from stored file times of 2026-12-22 |
|---|---|---|
| The `Jump` class | light | under a minute (my guess) |
| `prepare`, then the rest of `test_guardpack` | light | minutes. No stored time |
| Heavy joint faults, 2,300 runs | heavy | about 12 minutes with three jobs (first file finished 07:32, last 07:41) |
| Arm, long moves, bad readings, then `again.sh` | heavy | about an hour with three jobs. The whole study took from about 07:30 to 09:06 |
| Healthy hours, 400 arms × 2 h | heavy | 25 minutes of processor time before. Without the shortcut perhaps 40 to 50 |

Run the healthy count with `jump_khz=15` and again with `20`, because the drives run at 20. **Give the second one its own streams, for example 75 and 76.** `counting.run` names its files by stream and arm only, and skips a file that exists. The second run would otherwise do nothing.

**Build first, by hand.** `study.py`, `again.py` and `counting.py` do not look at the stamp. Only the test does.

**A free control:** in a healthy run no reading is refused, so the speed estimate is the same as today. On the old machines `dc_share`, `note_emf` and `note_sum` of the healthy runs must come back identical. If one differs, something else changed too.

## 7. Expected result, by hand

| Number on the page | Today | Expected |
|---|---:|---:|
| 46° slip, heavy joint, stopped | 24 of 30 | 30 of 30 |
| 46° slip below 2 rad/s | 24 of 263 | all |
| 46° slip in one-second moves | 0 of 96 | 96 of 96 |
| Holding, 90° slip, hand off its path | 28 to 37 mm | about 5 to 10 mm |
| Holding, 180° slip | 15 to 18 mm | about 5 to 10 mm |
| 23° slip while holding | 0 of 6 | 0 of 6 |
| Old winding limit's catches of a 46° slip while holding | 5 of 6 | fewer, perhaps 0. They came from the false speed |
| Healthy arms stopped by the jump check | 0 of 400 | 0 of 400 |

- **The 5 to 10 mm:** a healthy holding joint is already 1.6 to 4.1 mm off in the six stored runs. With the windings shorted, the load sinks at about 17.3 / 35.6 = 0.49 rad/s. (35.6 N·m per rad/s is 1.5 × 0.0553² / 0.029 Ω × 15².) In 24 ms, with a 9 ms run-up, that is about 0.0076 rad, or 3 mm. The half millisecond of wrong torque adds about 1 mm.
- **What would change our advice for the worse:** any healthy arm stopped by the jump check, or a 46° slip still missed at rest. Then the blind spot is a real limit, and "move each joint before trusting it" stays necessary.
- **What would change it for the better:** the table above. "Blind spots" in RECOMMENDATION.md would then speak of slips under about 29 electrical degrees, slow slips, and slips while the power was off. "Buy open drives" does not depend on it.

## 8. What stays unproven

- **Sudden slips only.** A sensor that creeps, or slipped while off, stays invisible at rest.
- **Slips below 0.025 rad** (29° on the M8325s, 30° on the be8108) stay hidden from this check.
- **The room is a guess.** The simulated sensor has 0.0001 rad of noise. Nobody has measured ours on a real motor.
- **The healthy count gives the jump check a perfect angle,** without noise or bad readings (review, new bug B).
- **Fast starts.** If the check starts while the rotor turns faster than about 308 rad/s at 20 kHz (0.025 / 1.62 / 50 µs), it stops a healthy motor. This joint's planned top is 180 rad/s.
- **A 46° slip during the hardest jerk is only just caught.** While refusing, the check keeps an old speed. At full motor torque plus an equal load, a slip against the motion shrinks in ten steps from 0.0381 to about 0.0265 rad on the be8108 at 20 kHz. (Lag 0.0008 + 0.0082 + 0.0026 rad.) Sensor noise could hide it, and at 15 kHz it would be missed. Planned moves are about 20 times gentler: one radian in 0.3 s peaks near 5.77 / 0.09 = 64 rad/s², or 960 at the motor.
- **Revision E in this check.** It switches at 60 kHz (`sim.py:49`), so ten steps may be a shorter time there. All sums here are for 20 kHz.
- **A `jump_n` above 10 switches the check off without a warning,** because it gives up at ten. A real port should refuse such a setting.
- **The C text above has not been compiled.** Neither have the tests been run.

---

# Repair 6: the weak-voltage score

## 1. The fault

The headline distance counts only travel beyond the end of the planned move, so a joint that runs on along its path scores zero. The outside watcher in the same table is told that 250 µs passed when 266.7 µs did, so it reads speed 6.7% high.

- **Where:** `score()` at `S/watcher/study.py:213-220`, used at `S/weakout/joint.py:83`. Watcher: `outside()` in `S/weakout/monitor.hpp:42-43`.
- **Why 6.7%:** the drive calls it every 1/15,000 s. After 250 µs the next call comes at step 4, or 266.7 µs. 266.7 / 250 = 1.067.
- **Sentence affected most:** RECOMMENDATION.md says both fixes "kept the hand within 4 mm of where a healthy stop leaves it". That holds only off the path, at 12 to 50% of full voltage.
- **Already half disclosed:** WEAKOUT.md gives the 26 and 102 mm cases in its text. Its first table and its "0 of 60" do not.

## 2. The tests to write first

**(a) Both distances on the page.** `tests/test_weakout.py`, class `Page`. It reads stored rows and runs no simulation:

```python
    def test_both_distances_are_in_the_first_table(self):
        """By hand, machine 31025 at 5 % reversed: it turned 27.354 degrees, 12.700 in a healthy stop. 14.654 degrees x 0.4 m = 102 mm along its path, and 0 mm past its plan."""
        R = [r for r in load('faults')['rows'] if r['kind'] == 'heavy' and not r.get('belief')]; stop = {(r['way'], r['unit']): r['travel_deg'] for r in R if r['share'] is None}; doc = DOC.read_text(); got = {}
        for w in (CHECK, ASKED, VOLT, OUT, EARLY, EMON, NMON):
            a = {}
            for r in R:
                if r['way'] == w and r['share'] is not None: a.setdefault(r['unit'], []).append(400 * math.radians(r['travel_deg'] - stop[w, r['unit']]))
            self.assertEqual(len(a), 60); got[w] = f'| {max(map(max, a.values())):.0f} mm | {sum(max(x) > 10 for x in a.values())} of 60 |'
        self.assertEqual((got[VOLT], got[NMON]), ('| 102 mm | 7 of 60 |', '| 7 mm | 0 of 60 |'))
        for w, x in got.items(): self.assertIn(x, doc, (w, got))
```

- **Today:** the hand numbers pass and the page check fails, because the columns do not exist. The failure message prints all seven rows for the page.
- **After:** green. The 7 of 60 was read row by row by a reviewer. The 0 of 60 follows from the stored worst value, 6.8 mm.

**(b) The watcher's speed.** Same file, new class. It lifts the real lines out of `monitor.hpp` and turns a shaft at a steady 100 rad/s:

```python
class Outside(unittest.TestCase):
    def test_speed_ratio_is_one(self):
        """Called every 66.7 us, due every 250 us: it really runs every 266.7 us. Told 250, it reads 1.067 times the speed."""
        m = (HERE / 'monitor.hpp').read_text().split('// ---- an outside watcher')[1].split('\n', 1)[1]; own, rest = m.split('void out_load', 1); track = (BASE / 'studies/watcher/joint.hpp').read_text().split('struct Track', 1)[1].split('};\n', 1)[0]
        src = '#include <algorithm>\n#include <cmath>\n#include <cstdio>\nconstexpr double TAU = 6.283185307179586; struct Rng { double g() { return 0; } };\nstruct Track' + track + '''};
struct T { double t = 0, asked = 0, told_t = -1; bool gate_stop = false; struct { double th = 0; double elec(double a) { return 7 * a; } double iph(int) { return 0; } } P; struct { double kt_nm_a = .08; } g;
  void tell(double &p, double &v, double &a, int &f) { p = v = a = 0; f = 0; } double want(double, double, double) { return 0; } void stop_gates(double) {}
''' + own + 'void outside()' + rest.split('void outside()', 1)[1] + '''
};
int main() { static T x; x.out_a = 1e9; double s = 0; long n = 0; for (long k = 0; k < 1340; ++k) { x.t = k / 15000.; x.P.th = 100 * x.t; x.outside(); if (x.t > .05) { s += x.otr.v; ++n; } } std::printf("%.5f", s / n / 100); }
'''
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d, 'o.cpp'); p.write_text(src); subprocess.run(['g++', '-std=c++17', '-O1', str(p), '-o', d + '/o'], check=True); self.assertAlmostEqual(float(subprocess.run([d + '/o'], capture_output=True, text=True, check=True).stdout), 1, delta=.003)
```

Add `tempfile` to the imports on line 8.

- **Today:** 1.067, so it fails.
- **After:** 1.000.
- **Tolerance:** the modelled sensor wobbles by 0.0015 rad once a turn, which is at most 0.15% of speed.
- **Not checked:** I matched the stand-ins to the names in the function by reading. It may need a small correction when first compiled.

## 3. The repair

**`S/weakout/monitor.hpp`,** the only copy of `outside()`. Three replacements:

| Old text | New text |
|---|---|
| `double out_a = 0, out_due = 0,` | `double out_a = 0, out_due = 0, out_last = -1,` |
| `out_due = t + 250e-6; if (!out_set` | `const double gone = out_last < 0 ? 250e-6 : t - out_last; out_last = t; out_due = t + 250e-6; if (!out_set` |
| `otr.put(word, 250e-6, 200);` | `otr.put(word, gone, 200);` |

WEAKOUT.md says the watcher works "4,000 times a second". In these runs it is 3,750. Correct the page.

**`score()` itself stays.** Four other studies call it (`currentcheck`, `faultwire`, `shake/arm_weak.py`, watcher), and both numbers it needs are already stored: `past_plan_mm` and `travel_deg`. Changing it would retire results for nothing.

**WEAKOUT.md, first table.** Add two columns, "Worst along the path, all strengths" and "Machines with over 10 mm along the path":

| Drive | Worst along the path | Machines over 10 mm |
|---|---:|---:|
| moteus, current check at 2 times | 384 mm | the test prints it |
| moteus, check and "asked" rule | 384 mm | the test prints it |
| moteus, check and voltage rule | 102 mm | 7 of 60 |
| moteus, check and an outside watcher | 187 mm | the test prints it |
| Revision E, early loop | 369 mm | the test prints it |
| Revision E, early loop and monitor | 369 mm | the test prints it |
| Revision E, newest loop and monitor | 7 mm | 0 of 60 |

**Put nothing else in these cells:** the test looks for the bare text, such as `| 187 mm |`. Say below the table that the outside watcher's row is from before its repair.

Source: `beyond_stop_mm` under `heavy_all_shares` in `S/weakout/results/faults.json`. Add one line below it: much of this is the ordered move going on, not the load dropping (review, bug 1).

**RECOMMENDATION.md line 87 and WHERE-CUSTOM.md line 15.** Use the texts already written as R12 and W2 in [the page repairs](../pages/RECOMMENDATION.md), once, not a second version from here. An earlier draft of this page said 26 mm along the path at 12 to 50%. That is our own grid only: a reviewer found 86 mm at 15% reversed, 15:1 (WEAKOUT.md, corrections). R12 has both that and the 102 mm.

**Other scores with the same blind side:** `S/guard/study.py:162` (GUARD and GUARDPACK) and `S/holdarm/study.py:87`. Their rows already hold a second number (`extra_mm`, and `off_path_mm` with `moved_mm`). Print both there too, in the change that touches those pages.

## 4. Stored results it retires

- **The two distances:** none. No row changes.
- **The outside watcher:** its 960 fault rows, its row in the healthy table, and the page's 41 of 960, 66 mm and 14 of 60.
- **The program key changes.** `S/weakout/joint.py` names its run folder after a hash of all sources, and `monitor.hpp` is one of them. So `table faults` will look in a new, empty folder. That is the check doing its job. Do not copy old files in.
- **Use the full rerun as a control.** Every row that is not an outside-watcher row should come back identical, because `outside()` returns at once when it is off. If one differs, the libraries differ. The fix list already warns that the live ones came from another draft, so compare them with `build.json` first.
- **`results/limits.json` stays frozen:** 12 A, four readings in a row. A new limit is a new choice and needs development machines.
- **Fresh machines:** score the repaired watcher on 34000 to 34029 (8:1) and 35000 to 35029 (15:1). My search of the weakout, watcher, guard, falsestop and guardpack scripts found no use of them. Rows on the old machines are a diagnosis, not a score.

## 5. What to rerun

| Run | Load | Estimate |
|---|---|---|
| Test (a) and the page edit | light | seconds |
| Test (b) | light | seconds, one small compile |
| Faults, old machines, all drives | heavy | about half an hour with four jobs (study README) |
| Faults, fresh machines, watcher and voltage rule only | heavy | about 60 machines × 2/9 of a minute = 15 minutes of processor time |
| Healthy moves with the watcher, 240 machines | heavy | four jobs of "a minute or two" (`run_stops.sh`). Its machines 37000 to 37239 are spent too, so use new ones |

## 6. Expected result, by hand

- **Healthy margin grows.** Today's highest healthy error is 11.6 A of the 12 A limit (`build/weakout/parts`, 240 machines). The false speed alone costs up to 13 × 0.067 × 6.5 / (8 × 0.08) = 8.8 A at 8:1, and 4.7 A at 15:1. So the highest healthy value should fall clearly.
- **"Too harsh" is only partly right.** Nine of the 14 machines with over 10 mm extra are holding still at 15:1 with a 5% forward fault. Speed is zero there, so this repair cannot help them.
- **Why those nine hide:** 5% of 23.0 V is 1.15 V, or 26.2 A through 0.044 Ω. Holding needs 14.4 A. The error is 11.8 A, just under the 12 A limit. They took 164 to 367 ms and ended 14 to 16 mm further than a healthy stop.
- **Expected count after the repair:** 9 to 14 of 60, not zero. The one fault that was never noticed (machine 32023, same case) probably stays.
- **The 66 mm** is machine 32016, lowering at 12% reversed. That one can change. I cannot give its new value without a run.
- **A better route:** once healthy errors are lower, a limit below 11.8 A may be possible. It would reach the nine. That needs tuning on development machines first.
- **What would change our advice:** a watcher that stays quiet on healthy machines at, say, 8 A and catches all 960. Then one outside board covers what the firmware rule and Revision E's monitor both miss, the voltage the program believes. If the count stays near 14 and healthy errors do not fall, the watcher stays a second choice.
- **The advice to buy drives does not move.** The ranking stays the same: Revision E's newest loop, then moteus with the voltage rule.

## 7. What stays unproven

- **How much of the 102 mm is loss of control.** The planned move covers part of it.
- **Everything about hardware.** No patch or watcher has run on a real joint.
- **Hot motors.** All fault runs here start cold, and heat stops healthy machines on both drives (WEAKOUT.md).
- **This study's motor is not the M8325s** of our virtual joint, and its 15 kHz is not the package's 20 kHz. At 20 kHz the call falls on 250 µs exactly, or one step late by rounding. With the repair either gives the right speed.

## Order of work for both

1. Add all tests, and see the red ones fail on today's code.
2. Edit the two pages from stored rows (repair 6, distances).
3. Repair the counter, the jump check and the stamp in one change. Run the light tests.
4. Copy the four result files and move the raw rows aside. Add the new streams. Build by hand, then run the heavy parts on fresh machines.

## Checked by a second reader

*2026-12-23, by reading and hand sums only. Nothing was compiled or run.*

**The two faults are real and both repairs hold on paper. As first written, the jump test file would not have loaded, the first-table test could never turn green, and a later run would have been skipped or lost.** All are corrected above.

**What was wrong:**

1. **A missing semicolon.** The new `setUpModule` text ended without `;`, but more code follows on that line. Python would have refused the whole test file.
2. **The outside watcher's table cell** held "187 mm, before its repair". The test looks for `| 187 mm |`, so it would have stayed red for ever.
3. **Moving the four result files** would crash `tables.py`, the page tests and `S/fresh2/published.py`. Copy them.
4. **Missed places for the new streams:** `tables.py`, ten lines in `again.py`, and `counting.py:71` and `:88`, which saves its result only for `71+72`. One new stream was also too few.
5. **The second healthy count, at 20 kHz,** would have found the first one's files and done nothing.
6. **The hardest healthy start** is on the be8108 (20,500 rad/s²), not the M8325s. The old figure of 18,360 should be 18,300. The test now uses the harder case and still passes by hand.
7. **The gear test** was left open. By hand its old stop stays and more may join, so it now has a text.
8. **The new RECOMMENDATION sentence** gave 26 mm where a reviewer had found 86, and doubled a repair written elsewhere. WHERE-CUSTOM.md has the same claim and was not named.

**What was checked and holds:**

- **Old texts of the code.** The four in `drivecheck.c`, the one in `duty.cpp`, the places in `prepare.py` and in the test, and the three in `monitor.hpp` each match and stand there once. `SOFT` still finds its line after `CHECK` is applied.
- **The seven jump tests, traced step by step.** Three are red today and four are green, as the table says. All seven pass afterwards. At 180 rad/s the largest healthy miss while starting is 0.0146 rad.
- **The speed-ratio test.** 1.067 today, 1.000 after. The pieces it cuts out of `monitor.hpp` and `joint.hpp` fit together by reading.
- **The 102 mm row.** Machine 31025 at 5% reversed: 27.354 and 12.700 degrees in the stored file, 0 mm past the plan.
- **The repair does not hide the fault.** The acting check latches at step ten, before the new angle is accepted. Only note-takers go on. What stays hidden is listed in section 8 of repair 7.
- **Cards 5, 7, 14, 15 and 16:** no shared code lines. Card 5 names `S/guardpack/sim.py:19` only to leave it alone. Card 16 rebuilds the current-check programs that weakout also builds from. So do not put card 16 between the old rows and the control run of repair 6, or the "identical rows" control means nothing.

**What still needs a run:**

- Both C changes and both new test classes must compile.
- The five remaining counts in the first weakout table come from the test's own printout.
- The gear test with `gear_lag=0`: does the stop at 1,356 s stay, and how many join it?
- The four changed or renamed bench tests. The 5 ms limit is by hand 0.55 ms for the check plus 3 to 4 ms for the card.
- Everything in both "expected result" tables. They are hand sums, not results.
