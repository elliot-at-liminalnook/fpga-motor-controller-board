# Repair 3: a runaway hidden after an ordinary stop

**The bug is real, but the repair the reviews ask for would bring back an older, measured bug.** "Drop only the mild form" is the same as switching the 45 ms rule off. In our own stored simulation that turned 26 of 200 healthy pauses of the arm, and 2 of 60 of the heavy joint, into a motor switched off. This page gives a narrower repair: ignore a fast joint only while it is still losing the speed it had when the brake was ordered closed.

**Not ready to go in unseen.** It turns one existing test red (section 3), and in a fast lowering its margin may be zero by hand (section 6). A run on healthy machines must decide.

- Reading and hand sums only (2026-12-23). **Nothing was run and no code was changed.** All project numbers are simulation or estimates.
- Paths are relative to `independent/commercial/`. `S/` means `studies/`, `fw/` means `studies/boardfirmware/fw/`.
- Sources: [FIXLIST](../code-studies/FIXLIST.md) and [its review](../code-studies/FIXLIST-REVIEW.md) point 4, [boardfirmware](../code-studies/boardfirmware.md) bug 2, [its review](../code-studies/boardfirmware-REVIEW.md) bug C, [watchmore-REVIEW](../code-studies/watchmore-REVIEW.md) bug B, and today's code.

## 1. The fault

After any order to close the brake, the watching board throws away its own finding "too fast, and the drive itself is pushing", until the stop wire opens 45 ms later. A drive that runs away in that time pushes against an open or slipping brake.

**Published sentence affected:** [BOARDFIRMWARE](../../topics/BOARDFIRMWARE.md) line 146, "Each bad reading leads to its stop". It needs "except a runaway in the first 45 ms after a stop". No printed table was found wrong.

### How much it matters: less than the fix list suggests

| Evidence (our simulation) | Result | Source |
|---|---|---|
| Strong wrong voltage 15 ms into a planned stop, 16 machines | The **drive's own** error check acts after 0.15 to 0.39 ms. At most 5.8 mm beyond a healthy stop | `joint/cases/results/level1-confirmation.json` |
| Program frozen at full voltage, same moment, 16 machines | Noticed after 0.25 to 3.3 ms. At most 7.1 mm beyond | same file |
| Six faults, 5 or 20 ms after a healthy pause, heavy joint, 108 runs with the 45 ms type of rule and 108 without | Worst distance for each fault **the same to six digits**: 44.1 mm at most | `S/watcher/results/fixcheck_heavy.json` |

- **So one claim in the reviews is wrong:** "no case plants a drive fault during a stop" is true for the board *program*, not for the modelled board. Seven such cases exist (`joint/cases/faults.py:104`).
- **What is left:** runaways that the drive does not notice itself, or a drive without our additions. There the watcher is the only layer, and it is blind.
- **Caution on the third row:** the two sets also differ in how long a joint may take to come to rest (`settle_s`).
- Confidence: high, read from stored rows. I did not rerun them.

## 2. The copies, as they are today

| # | Where | What it drops | For how long |
|---|---|---|---|
| A | `fw/decide.h:94` | "Too fast" and "off its path", mild and strong, after a stop the watcher did not start | For good |
| A2 | `joint/outside/boards.py:120` | The same, in the modelled board | For good |
| B | `fw/stopboard.c:101` | Strong "too fast" after a pause by the watcher | 45 ms |
| B2 | `S/watcher/watcher.c:19`, compiled into `joint/outside/part.c`, `S/robotpack`, `S/faultwire` | The same | `calm_s`: 45 ms in the joint, 40 ms in the watcher study |
| B3 | `S/recover/card.c:21` | The same | as set |
| C | `S/watchmore/fit.py:28` | Every extra rule, also wild torque and jumping orders | For good |
| frozen | `S/guard/snap/watcher.c`, `S/guardpack/snap/guard/snap/`, `S/falsestop/snap/watcher/`, `S/falsestop/snap/guard/snap/` | as B2 | up to 300 ms (`S/guard/sim.py:23`) |

The four frozen files are byte for byte the same as B2 today (compared).

### Three traps

1. **Gate B has no mild form to drop.** Line 100 already ignores a second "hold". All that line 101 ever stops is the strong form. Limiting it to the mild form deletes it. [WATCHER](../../topics/WATCHER.md) lines 52 to 63 tell why it exists: 44 of 48 drops began as a harmless pause.
2. **Why a healthy lift looks like a runaway.** The plan stops first and the joint is still rising. The motor still carries part of the load, so it "pushes" the way the joint moves. The rule cannot tell that from a fault.
3. **Forgiving only "hold" at gate A breaks planned stops.** A harmless "off its path" is noted during the stop. At 45 ms we open the stop wire, the drive reports code 66, and the watcher raises "hold" to "grip" while the name stays "off its path". Today that is forgiven. With the test `watch == K_HOLD` it becomes a reset. So the test must be for `K_NOW` alone, and only while the stop wire is still closed.

## 3. Tests to write first

Commit them while they fail. Test 3 passes today and must go on passing: it catches the simple repair.

### Tests 1 to 3: the board program

In `tests/test_boardfirmware.py`: add `math` to the import in line 3, and put this in class `Small`, after `ask_on`.

```python
    def running(self):
        p = board.Program(self.cfg); self.now = 0; self.latch = False
        self.ask_on(p, 40, start=False); self.ask_on(p, 260, 8 | board.NO, start=False); self.ask_on(p, 1100); self.assertEqual(p.stage(), 'run'); return p

    def move(self, p, ms, joint, order=lambda t: (0., 0.), torque=5., stop=False):
        """Joint 0: joint(t) rad from where it stood; order(t) rad and rad/s; t in ms from this call. torque: what its drive reports, N.m at the motor. Returns ms until its drive is in reset, or None."""
        import types; q0, N = 2000 / 4096 * math.tau, self.cfg.ratio[0]
        for n in range(1, round(2 * ms) + 1):
            self.now += 1; t = .5 * n; r = Raw.from_buffer_copy(self.quiet[self.now % 2]); r.now_us = 500 * self.now; q = q0 + joint(t); a, v = order(t); flips.tick(r, self.now)
            for f in r.f[:r.n]:
                f.us = r.now_us; d = b''
                if f.id == 0x8001: d = board.order(1, dict(pos_rad=N * (q0 + a), vel_rad_s=N * v, ff_nm=0.))[1]
                if f.id == 1 << 8: d = board.answer(1, types.SimpleNamespace(pos_rad=N * q, vel_rad_s=0., torque_nm=torque, iq_a=.1, bus_v=37.8, mode=10, fault=0, count=self.now))[1]
                f.d[:len(d)] = d
            if stop and n == 1: f = r.f[r.n]; r.n += 1; i, d = board.told(board.STOP); f.id, f.us, f.len = i, r.now_us, 8; f.d[:8] = d
            for j in r.j: j.edge_us = r.now_us - 100
            r.j[0].ang_high = round((round(q / math.tau * 4096) % 4096 + 16) * 42500 / 4119); p.step(r)
            if p.stage() == 'reset': return t
        return None

    def test_a_runaway_from_the_moment_of_a_planned_stop(self):
        """92 N.m on 0.308 kg m2 is 299 rad/s2: 1.495e-4 t^2 rad, t in ms. By hand 8 ms. The old gate: 46 ms."""
        ms = self.move(self.stopped(), 60, lambda t: 1.495e-4 * t * t); self.assertIsNotNone(ms); self.assertLess(ms, 10.1)

    def test_a_runaway_5_ms_after_a_pause(self):
        """The order steps 0.12 rad away: pause at 2.5 ms. From 7.5 ms on the drive pushes the joint away at 3 rad/s. By hand reset 4 ms later. The old gate: 40 ms later."""
        ms = self.move(self.running(), 60, lambda t: 3e-3 * max(0., t - 7.5), lambda t: (-.12, 0.)); self.assertIsNotNone(ms); self.assertLess(ms - 7.5, 10)

    def test_a_healthy_lift_stays_a_planned_stop(self):
        """Rising at 3 rad/s when the stop comes. The plan stops at once, the joint slows at 100 rad/s2, the motor still carries 15 N.m of the load. No reset while the drive holds."""
        p = self.running(); up = lambda t: 5e-5 * t * t if t < 30 else .045 + 3e-3 * (t - 30); speed = lambda t: min(3., .1 * t)
        self.assertIsNone(self.move(p, 60, up, lambda t: (up(t), speed(t)), torque=1.))
        self.assertIsNone(self.move(p, 44, lambda t: .135 + (3e-3 * t - 5e-5 * t * t if t < 30 else .045), lambda t: (.135, 0.), torque=1., stop=True)); self.assertEqual(p.stage(), 'braked')
```

| Test | Today | Only A repaired | Only B repaired | Simple repair at both gates | Repair below |
|---|---:|---:|---:|---:|---:|
| 1. Planned stop, runaway from there | 46 ms | **8 ms** | 46 ms | 8 ms | **8 ms** |
| 2. Pause, then runaway (ms after the push) | 40 ms | 40 ms | **4 ms** | 4 ms | **4 ms** |
| 3. Healthy lift, planned stop | no reset | **reset at 2.5 ms: wrong** | no reset | **reset at 2.5 ms: wrong** | no reset |

**The sums.** The board measures speed as the angle change over 5 ms, in steps of 6.283 / 4096 = 0.00153 rad, or 0.31 rad/s.

- **Test 1.** At 7 ms the angle is 0.00733 rad, rounded to 5 counts. At 2 ms it was 0.0006 rad, 0 counts. Speed 5 × 0.307 = 1.53 rad/s, over the limit of 1.5. Two looks in a row are needed, so 8 ms. At 6 ms it was only 4 counts, 1.23 rad/s. **Today** the stop wire opens at 45 ms, and a drive that goes on pulsing is reset 1 ms later ("ignores the stop wire").
- **Test 2.** 3 rad/s is 1.96 counts a millisecond. After 3 ms: 6 counts, 1.84 rad/s. Second look at 4 ms. **Today** the gate opens 45 ms after the pause at 2.5 ms, so at 47.5 ms, which is 40 ms after the push.
- **Test 3.** The order says 0 rad/s from the next message on, the joint still does 3. Second look at 2.5 ms: the simple repair resets there. Repairing gate A alone does the same, so A and B must go in together.

### Test 4: the watcher itself

In `tests/test_watcher.py`, class `Rules`:

```python
    def test_a_runaway_inside_a_pause_is_not_called_calm(self):
        """Pause at tick 402 while turning at 1 rad/s. From tick 408 on the drive adds 4 rad/s. Speeds over 5 ticks: 1.8, 2.6, 3.4. Limit 1.2 beyond the order: reset at 410."""
        def wild(k, x):
            j = x.j[0]; j.rep_tau = 5.
            if k > 407: j.enc += 4e-3 * (k - 407); j.rep_pos += 4e-3 * (k - 408)
        b = Bench(joint=Lim(9., 1.2, 99., .017, -9., .4005), calm_s=.04, settle_s=.1).run(500, wild); self.assertEqual((b.why, b.braked, b.kind), ('joint limit', 402, NOW)); self.assertEqual(b.reset - b.braked, 8)
```

Today by hand: 40 ticks, the whole calm time. The present test `test_a_pause_in_a_fast_move_stays_a_pause` must stay green.

### Tests 5 and 6: the modelled board and the extra rules

Test 5 in `tests/test_joint_outside.py`, class `Boards_`:

```python
    def test_a_runaway_after_a_stop(self):
        """3 rad/s from 5 ms after a planned stop; and after a pause for "off its path", crept into at 1 rad/s."""
        r = bench(self.board(), .32, lambda t, l: dict(stop=t >= T0, speed=3. if t >= T0 + .005 else 0.)); self.assertAlmostEqual(when(r, 2, True), 9.5, delta=1.1)
        r = bench(self.board(), .40, lambda t, l: dict(speed=0. if t < T0 else 1. if t < T0 + .107 else 3.)); self.assertAlmostEqual(when(r, 1, False), 101, delta=1.6); self.assertLess(when(r, 2, True), 113)
```

- **First line today:** about 77 ms. The stop wire opens at 45 ms, the board starts watching the distance at 60 ms, and 0.05 rad at 3 rad/s takes 16.7 ms. After the repair 4 looks: 9 to 10 ms.
- **Second line today:** the pause comes at 101 ms, so 101 + 45 = about 146 ms. After: the push starts at 107, reset at about 110 ms.

Test 6 in `tests/test_watchmore.py`, a new class without `@BIG`, so that it is never skipped:

```python
class DuringAStop(unittest.TestCase):
    def test_wild_torque_during_a_stop_resets_and_a_hold_rule_does_not(self):
        from independent.commercial.tests.test_joint_outside import T0, bench, when
        class Fires:
            def __init__(self, k): self.k = k
            def step(self, row): return [self.k] if row[0] >= T0 + .015 else []
        for k, ms in ((2, 15.), (3, None)):
            b = fit.board(None, [])(1); b.more = [Fires(k)]; got = when(bench(b, T0 + .04, lambda t, l: dict(stop=t >= T0)), 2, True)
            if ms is None: self.assertIsNone(got)
            else: self.assertIsNotNone(got); self.assertAlmostEqual(got, ms, delta=1.1)
```

Today both give no reset within 40 ms, so the first case fails. This tests the gate, not the torque rule itself.

### An existing test that turns red

**`test_ringing_after_a_planned_stop_is_not_a_runaway` in `tests/test_joint_outside.py` fails after A2 and B2.** Its first half lets a joint at rest jump to 1.88 rad/s in the instant of the stop, while the drive reports 0 N·m.

- By hand: mean speed over 5 ms is 1.81 rad/s at 5 ms and 1.76 at 6 ms, both over 1.5. The speed before the stop was about 0, so nothing excuses it. Reset at 6 ms. The test wants none.
- A real arm rings only once the brake grips, 24 ms or more after the order, and with the speed it still had. The test was written for a rule that forgave everything, so its timing did not matter.
- **This changes a check, so say so in the commit.** If that is not accepted, A2 and B2 must not go in.

Old: `speed=1.88 * math.cos(math.tau * 15 * (t - T0)) if t >= T0 else 0.)`

New: `speed=0. if t < T0 - .01 else 1.45 if t < T0 + .024 else 1.88 * math.cos(math.tau * 15 * (t - T0 - .024)))`

By hand the new form passes today and afterwards. 1.45 is under the limit of 1.5 before the stop, and 1.88 is under 1.45 + 0.5. The joint gets 0.034 × 1.45 + 0.02 = 0.069 rad off its order, under 0.10. On the way back it moves towards its order, which the speed rule does not count. After 60 ms it stays within 0.04 rad of where it was, under 0.05.

Add the old form to test 5 as a case that must now be reset, so that the change stays visible:

```python
        r = bench(self.board(), .3, lambda t, l: dict(stop=t >= T0, speed=1.88 * math.cos(math.tau * 15 * (t - T0)) if t >= T0 else 0.)); self.assertAlmostEqual(when(r, 2, True), 6., delta=1.1)      # from rest to 1.88 rad/s within the hold: no longer excused
```

## 4. The repair

**The rule:** while the brake is ordered closed and the drive still holds, "too fast, the drive pushes" is ignored only if the joint moves the *same way* as when the brake was ordered closed, and at most 0.5 rad/s faster. A healthy stop only loses speed. A runaway gains speed or turns round.

**0.5 rad/s is our choice.** The measured speed is about 2.5 ms old, so at 100 rad/s² it reads 0.25 too low, and the joint may speed up for about 2.3 ms more before it hears of the stop (0.23). Together 0.48. Set it on development machines before scoring.

### A. `fw/decide.h:94`

Old:
```c
    ours = ((closed && d->kind == 0u && (f->why == W_TRACK || f->why == W_FAST)) || (s == S_LIMP && (f->why == W_SILENT || f->why == W_DRIVE))) ? 1u : 0u;
```
New:
```c
    ours = ((closed && d->kind == 0u && (f->why == W_TRACK || f->why == W_FAST) && !(s == S_BRAKED && f->watch == K_NOW)) || (s == S_LIMP && (f->why == W_SILENT || f->why == W_DRIVE))) ? 1u : 0u;
```
After the stop wire has opened (`S_LIMP`) nothing changes. The arm rings on its gear then, the motor torque is 0, and every swing would look like a runaway.

### B. `fw/stopboard.h` and `fw/stopboard.c`

In `stopboard.h`, struct `sb_watch`: `float ang, raw, ref, ref_v, vel, tau,` becomes `float ang, raw, ref, ref_v, vel, v0, tau,`, and `pulled, counted; int32_t turns;` becomes `pulled, counted, braked; int32_t turns;`.

`stopboard.c:99-101`, old:
```c
static void stop(sb_watch *w, int kind, int why) {
  if (kind <= w->kind && w->kind) { return; }
  if (w->kind == K_HOLD && why == W_FAST && w->stop_age < 45) { return; }                      /* calm_s: a pause has begun, the plan stops quicker than the joint can follow */
```
New:
```c
/* still the movement the joint had when its brake was ordered closed: the same way, and not faster. 0.5 rad/s: OUR CHOICE */
static int coasting(const sb_watch *w) { return w->vel * w->v0 > 0 && mag(w->vel) <= mag(w->v0) + .5f; }
static void stop(sb_watch *w, int kind, int why) {
  if (kind <= w->kind && w->kind) { return; }
  if (w->braked && why == W_FAST && kind == K_NOW && coasting(w)) { return; }                  /* the plan stops quicker than the joint can follow */
```

`stopboard.c:105`: `int enc_ok, float enc) {` becomes `int enc_ok, float enc, int braked) {`.

`stopboard.c:113`, old:
```c
  w->ring[0] = w->ang; if (!bad) { w->vel = (w->ring[0] - w->ring[5]) / (5 * dt); }
```
New:
```c
  w->ring[0] = w->ang; if (!bad) { w->vel = (w->ring[0] - w->ring[5]) / (5 * dt); }
  w->braked = (uint8_t)braked; if (!braked) { w->v0 = w->vel; }
```

`stopboard.c:200`: `alive, w->n_ang ? w->a_vel[0] : angle); }` becomes `alive, w->n_ang ? w->a_vel[0] : angle, d->stage == S_BRAKED); }`.

One mechanism now serves both kinds of stop, and it ends by itself when the stop wire opens.

**Memory:** `v0` adds 4 bytes a joint and `braked` fills a gap, so 16 bytes in all. BOARDFIRMWARE then says 2,084 bytes instead of 2,068 (line 95), and the bit search tries 8,160 bits instead of 8,032 (line 40 and its table).

### B2. `S/watcher/watcher.h` and `watcher.c`

- `watcher.h`, struct `wt_joint`: `int have, ref_ok, bad, n_track, n_fast, n_over, n_cross, n_lim, miss; float after;` becomes `... miss; float after, v0;`.
- `watcher.h`, struct `wt`: `int top_miss, later; wt_out o;` becomes `int top_miss, later, braked; wt_out o;`.
- `watcher.h`, after `wt_init`: `void wt_braked(wt *w, int on);           /* the board itself has ordered the brakes closed and the drive still holds */`.
- `wt_in` stays as it is. The C++ callers therefore need no change.

`watcher.c`, before `stop()`:
```c
void wt_braked(wt *w, int on) { w->braked = on; }
static int coasting(const wt_joint *s) { return s->vel * s->v0 > 0 && mag(s->vel) <= mag(s->v0) + .5f; }
```
`watcher.c:19`, old:
```c
  if (w->kind == WT_HOLD && why == WT_FAST && kind > WT_HOLD && (float)(w->tick - w->t_stop) * w->c.tick_s < w->c.calm_s) return;
```
New:
```c
  if (w->c.calm_s > 0 && why == WT_FAST && kind == WT_NOW && (w->braked || (w->kind == WT_HOLD && (float)(w->tick - w->t_stop) * w->c.tick_s < w->c.calm_s)) && coasting(&w->j[joint])) return;
```
In `wt_step`, directly after the line that ends `s->vel = (s->ring[0] - s->ring[5]) / (5 * dt);`:
```c
    if (!w->braked && !w->o.brake) s->v0 = s->vel;
```
With `calm_s` = 0 nothing changes, so the "first rules" rows of WATCHER keep their meaning.

### A2. `joint/outside/part.c` and `joint/outside/boards.py`

- `part.c:13`: `wt_step(w, &x, &y);` becomes `wt_braked(w, (int)i[14]); wt_step(w, &x, &y);`. Add `braked` at the end of the list in the comment above.
- `boards.py:114`, end of the list: `r.count if r else 0])` becomes `r.count if r else 0, s.closed is not None and c.stop_ok])`.
- `boards.py:120`, old: `ours = s.closed is not None and s.kind == 0 and why in (1, 2) or`
- New: `ours = s.closed is not None and s.kind == 0 and why in (1, 2) and not (kind == 3 and c.stop_ok) or`
- `boards.py:9`, docstring, old: `are not obeyed: the brake itself`. New: `are not obeyed, unless the drive itself speeds the joint up before the stop wire opens: the brake itself`.
- `boards.py` is the only caller of `wo_step`, so the 15th number in the list is safe.

### B3. `S/recover/card.c` and its `watcher.h`

The same text as B2: line 21 is the same line, and the header is byte for byte the same. Say so in the comment at its top, which now claims "One change".

### C. `S/watchmore/fit.py:27-33`

Old:
```python
                    for k in self.more[i].step(row):
                        if s.armed and s.closed is None and self.latch:
```
New:
```python
                    for k in self.more[i].step(row):
                        if s.armed and self.latch and s.closed is not None and k in now and s.cmd.stop_ok and s.mem.reset is None: self.note(t, i, R.RULES[k]); self.reset(s); continue      # the brake is closing, but the drive still pushes
                        if s.armed and s.closed is None and self.latch:
```
This also repairs the case where a "hold" rule and a "now" rule fire in the same millisecond, because rules are handled one after another.

### Frozen copies

Do not touch the four files or their checksums. Add one line to GUARD, GUARDPACK and FALSESTOP: "uses the watcher as of 2026-12-22, which ignores a runaway for up to 300 ms after a pause". A new copy belongs to their next full rerun.

### The proof

The exception is written into `S/boardfirmware/prove.py` **twice**, not once. Both must change, or the proof fails.

1. Rule "the watcher wants the drive off: reset". Old: `z3.Or(j['kind'] != 0, z3.And(f['why'] != 1, f['why'] != 2))`. New: `z3.Or(j['kind'] != 0, z3.And(f['why'] != 1, f['why'] != 2), z3.And(s == code['braked'], f['watch'] == 3))`. This asks for **more** than before.
2. Rule "work: what we caused ourselves is no reason for a reset". Old: `j['kind'] == 0, z3.Or(f['why'] == 1, f['why'] == 2)]`. New: `j['kind'] == 0, z3.Or(f['why'] == 1, f['why'] == 2), z3.Or(s == code['limp'], f['watch'] != 3)]`. This asks for less, by exactly the case that rule 1 now covers.

**Do it together with [repair 05](05-board-false-resets.md).** That repair leaves `decide.h:94` alone. It changes the neighbouring line `stopboard.c:102`, the same line 13 of `part.c`, other lines of `boards.py`, and `bench()` in the joint tests. The replaced texts do not overlap, so either can go first. Two separate rounds would cost two full reruns.

### Clashes with the win cards

| Card | Clash |
|---|---|
| [16](../guide/apply/win-16.md), edit C1 | **Real.** It looks for `pulled, counted; int32_t turns;`, which part B replaces. With both, write `pulled, counted, braked, ord_have, n_old; int32_t turns;`. By hand that is 8 bytes a joint more than today, 32 in all |
| [15](../guide/apply/win-15.md), edits I to K | None in the text. It edits `boards.py:44`, `:61` and `:112`. We edit `:9`, `:114` and `:120`. Find the text, not the line number |
| [7](../guide/apply/win-07.md) | None in the text, but it changes every healthy run. Do `predict replay` for this repair before card 7 goes in |
| [5](../guide/apply/win-05.md), [14](../guide/apply/win-14.md) | No shared text found. All three change files under `joint/`, so one rerun of the joint tables can serve them |

## 5. Stored results that this retires

| What | Why | How to handle it |
|---|---|---|
| Seven files in `S/boardfirmware/results/` (proof, mutants, unnoticed, search, flips, emulator, injoint) | They carry the hash of the program, and `Stored` refuses another one | Rerun all. Never edit a hash |
| `S/boardfirmware/not_noticed.json` | The changed line gives new one-place changes to try | If one goes unnoticed, add a rule or a reason that the solver confirms. Do not just add it to the list |
| BOARDFIRMWARE tables | `tables.py` text is compared with the page | Regenerate. The seven confirmation machines are a check, not fresh evidence, because a rule changed |
| `joint/predictions/first-heavy-joint.json` | Its inputs include `boards.py`, `part.c`, `watcher.c`, `watcher.h` | **Never edit or replace.** `predict check` will say "inputs changed". Run `predict replay 100 101 102`. Same digits: say so. Other digits: keep the old file and make a new one under a new name |
| All tables in `joint/cases/results/` | Their `files` stamp covers `joint/` | Rerun. Until then the pages say "before repair 3" |
| `S/watchmore`, `S/holdarm`, `S/wholeleg` | Their stamps cover the joint. `watchmore` also changes itself | Rerun with the heavy batch, on fresh machines |
| `S/reveinjoint`, `S/benchday` | They run from a frozen copy | Still valid for that copy. Repair at the next freeze |
| `S/watcher`, rows "calmer rule"; `S/robotpack` | They use B2 with the rule on. **No test compares a hash of `watcher.c`,** so nothing will turn red | Rerun, and store the hash of `watcher.c` in the results from now on |
| `S/recover` (40 robots) | `test_recover.py:67` compares the code hash | Rerun, or leave B3 alone and say so on the page |

## 6. What to rerun

| Run | Load | Basis |
|---|---|---|
| Tests 1 to 6, old and new code | light, minutes | small programs, no motor model |
| `run_all.sh program` | light pieces, about 20 min | result files dated 15:12 to 15:26 |
| `run_all.sh joint` | light pieces, about 20 to 30 min | README: seven machines took 16 min |
| **The deciding run:** healthy planned stops and pauses | about 10 min | 862 s for the 1,552 rows of level 1, so about 0.6 s a run, four at a time |
| Level 1 table, then the layer tables | heavy, 15 min + 12 min | stored: 862 s, and 441 + 268 s |
| `watcher` pauses and fixcheck | light slices, time not stored | 260 pauses and 540 fault runs, two ways each for the pauses |
| `watcher` calmer hours, `robotpack`, `recover` | heavy, time not stored | 2,000 simulated hours for the first |

**Experiment card: does the repair switch off healthy joints?**

- **Question:** does any healthy planned stop or pause end in a reset?
- **Why:** each reset can cut the branch, and then the neighbours lose their hold.
- **Method:** 60 machines nobody has used, with the gear stiffness spread over its whole range. For each: a stop while lifting at top speed, one while lowering at top speed, one while still speeding up, and the same three as a pause. Old board, simple repair, this repair: 60 × 6 × 3 = 1,080 runs. Also record how close each came to the 0.5 rad/s.
- **Expected by hand:** 0 with the old board, some with the simple repair (3% of heavy-joint pauses before), 0 with this one when lifting. For a fast lowering I cannot promise 0, see below.
- **Would change our minds:** one reset of a healthy joint.
- **Load:** heavy, about 10 min. **Priority:** 1.

**The weakest point is a fast lowering.** The brake can stop the joint *before* its plan ends, and the gear then throws the arm back upwards. That is a movement the other way, which this rule does not excuse. After 45 ms the old forgiveness holds again, so the question is whether the swing comes sooner.

- The swing speed is √(1614 / 0.18) = 94.7 rad/s (gear 1,614 N·m/rad, arm 0.18 kg·m²).
- **Plan already ended:** the arm must first come back past its ordered place. That is half a swing, π / 94.7 = 33 ms. Earliest grip 24 ms, so 57 ms. Margin 12 ms.
- **Plan still going:** the arm is already above its ordered place, so a quarter swing is enough: 1.571 / 94.7 = 16.6 ms. At 4.7 rad/s and 100 rad/s² the plan runs 47 ms, longer than the grip takes. Then 24 + 16.6 = 41 ms, plus some milliseconds until the speed passes 1.5 rad/s and has been seen twice. **Margin: a few milliseconds or none.**
- **A stiffer gear is worse.** Our range goes to 1.5 × 1,614 N·m/rad. All swing times then shrink by 1 / √1.5 = 0.82.
- One thing may save it: a drive that pulls *down* after its plan is not "pushing" the arm up, and then the watcher only says "hold". By hand I could not settle the sign. The runs must.

## 7. Expected result, and what would change the advice

**For a runaway the drive itself does not notice,** 0.4 m arm, 60 A downwards from the moment of a planned stop. I redid the sums of the review:

| | Reset at 10 ms | Drive on until 45.5 ms |
|---|---:|---:|
| Until the brake grips (28 ms) | 0.015 + 0.063 = 0.078 rad, 4.0 rad/s | 0.117 rad, 8.4 rad/s |
| From there to the end of the push | none | 0.162 rad, 10.2 rad/s |
| Until it stands | 0.058 rad | 0.375 rad |
| **Hand** | **about 54 mm** | **about 262 mm** |

Used: 0.18 + 5.69e-4 × 15² = 0.308 kg·m²; motor 74.7, load 17.3, brake 60 N·m. Friction left out.

- **Expected in the stored tables:** almost no change, because the drive's own checks act first.
- **"Buy open drives" does not move.** Neither does "build the watching board". The repair makes that board a real second layer during a stop.
- **If healthy joints get reset:** do not ship it. Keep the old gate and print the limit from section 1. A rare hidden runaway is then the smaller harm, since the stored faults after a pause cost 0 mm extra.
- **If the case "drive without our additions" shows more than about 25 mm extra with the old gate:** the repair moves up, because the advice is to begin with drives as sold.

## 8. What stays unproven

- **Not run:** all code here. I could not check that it compiles without warnings, that the made-up frames in `move()` are accepted, that the emulator takes the larger memory, or that the solver still proves every rule.
- **Still hidden after this repair:** after a harmless "off its path", a dead angle sensor, a silent drive or a drive fault during a planned stop keeps the old name and is still forgiven. That needs the *newest* reason, which is part of repair 05.
- **A new blind spot, smaller than the old one:** a runaway the same way as the old movement and less than 0.5 rad/s faster, and one that first has to turn a fast joint round.
  - Turning round from 4.7 rad/s at 299 rad/s² takes 16 ms. With the 2.5 ms age of the speed reading, the reset comes after about 18 to 19 ms if the plan slows at 100 rad/s², as our robot computer does.
  - If the plan freezes at once, the joint must also come back past its ordered place: 2 × 4.7 / 299 = 31 ms, so a reset after about 33 ms.
  - A drive that simply keeps the old speed is excused for the whole 45 ms. At 3 rad/s that is 0.135 rad, or 54 mm at the hand. Today it is the same.
- **Another person or object pushing the arm during a stop** may now cause a reset. Nobody has counted that.
- **How often** a drive runs away just after a stop is unknown. It needs a second fault, or one fault that shows first on a wire.
- **Nothing here was measured on hardware.**

## Checked by a second reader

*2026-12-23. Every old text was looked up in today's files, and tests 1 to 6 were traced by hand. Nothing was run.*

**Verdict: the repair removes the fault in the main case and does not just hide it. It is not ready to go in unseen: it turns one existing test red, and its margin in a fast lowering may be zero.**

**What was wrong, now corrected above**

1. **An existing test breaks, and the page did not say so.** The ringing test in `tests/test_joint_outside.py` gets a reset at 6 ms (section 3).
2. **The 12 ms margin was the good case only.** With the plan still running it is a few milliseconds or none (section 6).
3. **The new blind spot was too small.** A fast joint that must turn round is reset after about 18 to 33 ms, not 16 (section 8).
4. **Repair 05 does not change `decide.h:94`.** It changes the line next to ours in `stopboard.c`.
5. **The clash with card 16** in `sb_watch` was missing, and so were the new memory numbers.

**What held**

- Each quoted old text of code exists as written, and once in its file. In `S/recover/card.c` the changed line and the speed line are the same as in B2, and its header is the same file.
- The four frozen copies are byte for byte equal to `watcher.c`.
- Tests 1 to 3: 46 ms, 40 ms and no reset today; 8 ms, 4 ms and no reset after. Test 4: tick 442, give or take one, today and 410 after. Test 5: about 77 and 146 ms today, 9 and 110 after. Test 6: no reset today, 15 or 16 ms after.
- The present pause test in `test_watcher.py` stays green by hand: the joint keeps its 3 rad/s and is excused.
- The stored rows after a pause agree: 44.105 mm at most in both sets, 108 rows each.
- Both places in `prove.py` are right, and each old text occurs once.
- No multiply-and-add is written in the new C, so `build.py` should not refuse it for that.

**One side effect:** in the stage "ready" a "hold" no longer silences "too fast" for 45 ms. A joint that moves against its closed brake is then reset sooner. That is the safe side.

**What still needs a run**

- That the C compiles without warnings, in all three sets of flags.
- Tests 1 to 6 on the old and the new code, and the changed ringing test on both.
- All other tests of the joint, the watcher and the board program. I traced only those named here.
- The proof, the one-place changes and the emulator.
- **The deciding run in section 6, with fast lowering and the stiffest gears first.** One healthy reset there means the rule needs another form.
