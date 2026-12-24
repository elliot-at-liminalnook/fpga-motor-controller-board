# Repair 5: a harmless pause must not end in a reset and a branch cut

**The fault is real, and our own stored runs already show it: in 26 runs a pause became a reset, and all 26 then lost the branch supply.** No stored pause stayed a pause. The repair is small: keep the newest reason, and measure distance instead of speed. The clamp rule and the health timer go in the same round, as separate commits.

- Covers repair 2 of [FIXLIST](../code-studies/FIXLIST.md), the working clamp seen as stuck, and the health timer.
- **Nothing was run and no code was changed** (2026-12-23). Code reading, hand sums and text counts in stored result files only. The code below has never been compiled.
- All project numbers are our simulation or estimates. Nothing was measured on hardware.
- Paths are relative to `independent/commercial/`. `fw/` means `studies/boardfirmware/fw/`. Line numbers are those of today.

Words used here:

- **Pause:** the board closes the brake, waits 45 ms, then opens the stop wire. The drive lets go but stays awake.
- **Reset:** the drive's processor is held off. **Cut:** the supply of the whole branch goes, neighbours included.
- **Count:** the smallest step of the joint angle chip, 6.283 / 4096 = 0.00153 rad, or 0.61 mm at a hand 0.4 m out.
- **Step:** one pass of the board program, 0.5 ms.
- **Clamp:** the resistor that burns braking energy.

## 1. The fault

**When the board pauses a joint, it takes the drive's answer "stop wire open" (code 66) for fresh bad news and resets the drive about 46 to 49 ms after the brake order. It then reads one count of movement as "still turning" and cuts the supply of every joint on the branch.**

How it happens in the program:

1. The watcher finds "off its path". `stop()` stores that name (`fw/stopboard.c:102`).
2. 45 ms later the stop wire opens. The drive reports code 66 (`joint/image/combined/joint.patch`, `ISR_ExtStop`).
3. `fw/stopboard.c:121` makes the stop stronger, but line 102 keeps the old name.
4. `fw/decide.h:94` forgives a drive fault after letting go only under the names "silent" or "fault". The name is still "off its path". Reset.
5. `fw/stopboard.c:204` computes speed over 5 ms. One count gives 0.00153 / 0.005 = 0.31 rad/s. The limit is 0.15. `fw/decide.h:131` cuts.

### Proof in stored rows

| Finding | Value | Source | Type, confidence |
|---|---|---|---|
| Pause, then code 66, then reset | 26 rows. **All 26 also cut the supply** | `joint/cases/results/level1-confirmation.json`, field `acts` | our simulation, modelled board; high (text count) |
| Time from the brake order to that reset | 46 to 48 ms in all 26 | same field | high |
| Runs that began with "off its path", "faster than ordered" or "robot computer silent" | 93 rows. None ended without a reset, 78 were cut | same file. Some of the 93 were meant to be reset at once | high for the count |
| Example: "one order repeated for ever", machine 1 | off its path 38.5 ms, code 66 at 84.3, reset 85.5, cut 94.5 | same file | high |
| A cut without movement: "brake never opened" | 9 of the 26. In 7 of them the hand moved 0.04 to 0.17 mm in all, **less than one count** | same file, `moved_mm` | high for the rows, medium that one count was the trigger |
| Same chain in another study | off its path 3.98 ms, reset 50.98, cut 59.98 | `studies/holdarm/results/all-confirmation.jsonl`, machine 1021, "wrong orders" | high |

The reviews called this chain "suspected". For the modelled board the stored rows now confirm it. For the C program it still rests on reading.

### Published sentences affected

- [BOARDFIRMWARE](../../topics/BOARDFIRMWARE.md) line 176: a loaded joint "nearly always" still turns. Today it is practically every reset, loaded or not.
- [BOARDFIRMWARE](../../topics/BOARDFIRMWARE.md) line 146: "A healthy joint keeps running." True only without a pause on its branch.
- [STOPBOARD](../../topics/STOPBOARD.md) lines 110 and 177, and [VIRTUALJOINT](../../topics/VIRTUALJOINT.md) line 230: the cut after nearly every reset is blamed on "falling or pushed". Part of it is this bug.
- [RECOMMENDATION](../../RECOMMENDATION.md) row 5, "Build the two stop boards".
- **No printed distance is known to be wrong.** The drive has already let go when the reset comes. What is lost is the neighbours' hold, and the one-joint tables do not score that.

### Two companions

- **A working clamp looks stuck.** `fw/stopboard.c:162` and `studies/stopspec/walk.py:114` call more than 20 A of unexplained current for 20 ms "clamp on without cause", also while the clamp does its job. 20 A × 40.3 V = 806 W of returned power is enough. The fast rule on the same lines has 0.1 V of room (39.3 V against a lowest healthy switch-off of 39.4 V).
- **The health timer is too short.** `fw/stopboard.c:17` waits 230 µs. A healthy drive that skips three steps leaves a gap of 103 + 3 × 66.7 = 303 µs ([SECOND-2](../stopboards/SECOND-2.md), item 3). The chip's own 0.17 ms low end is below the 206 µs that two healthy edges can need ([CONFLICTS](../CONFLICTS.md), item 2).

## 2. The tests to write first

**Correction to the fix list.** It says "joint 0.12 rad off for 3 ms". If the *angle* jumps by 0.12 rad, the program sees 0.12 / 0.005 = 24 rad/s, over the 10 rad/s limit, and rightly resets at once. The test must move the *order* and leave the joint still.

### 2a. The program: `tests/test_boardfirmware.py`, inside `class Small`

```python
    def live(self, steps, defines=(), ordered=lambda n: 0, counts=lambda n: 0, gap=lambda n: 100, dead=False, volts=37.8, amps=0., other=0., gate=False, code=0, **limits):
        """Four joints hold still on one branch, orders and answers every millisecond. Joint 0: `ordered` and `counts` are angle counts added to its order and to its angle, `gap` the age of its last health edge in us, `dead` a silent drive, `code` what its fault register says while it runs.
        A drive whose stop wire is open does as joint.patch says: no pulses, mode 1, code 66. In reset it says nothing. other: W reported by a drive of somebody else. -> [(stages, branch on)] for each 0.5 ms"""
        import math, types
        cfg = board.Cfg.from_buffer_copy(self.cfg)
        for k, v in limits.items(): setattr(cfg, k, v)
        p = play(self.crowd, defines, cfg, 1100); self.assertEqual([p.stage(i) for i in range(4)], ['run'] * 4); rows = []; edge = [1000 + 500 * 1099 - 100] * 4; turn = lambda c: c / 4096 * math.tau
        for n in range(steps):
            r = Raw(); us = r.now_us = 1000 + 500 * (1100 + n); f = []
            r.branch, r.amps, r.v24, r.v12 = board.adc(volts, 66.), board.adc(165. + amps, 330.), board.adc(24., 40.), board.adc(12., 20.); r.pins = 6 | board.LOOP | board.NC | board.RUN | 16 * gate
            for i in range(4):
                mute = dead and i == 0; reset = bool(p.out.reset[i]); obeys = bool(p.out.stop_ok[i]) and not reset and not mute; at = 2000 + (counts(n) if i == 0 else 0); j = r.j[i]; N = cfg.ratio[i]
                if obeys: edge[i] = us - (gap(n) if i == 0 else 100)
                j.edge_new = obeys; j.edge_us = edge[i]; j.ang_new = n % 2; j.ang_period = 42500; j.ang_high = round((at + 16) * 42500 / 4119)
                j.brake = board.adc(.84, 6.6); j.reset = board.adc(0. if reset else 3.3 * .89, 6.6); j.logic = board.adc(3.3, 6.6)
                if n % 2 == 0:
                    f.append(board.order(cfg.drive_id[i], dict(pos_rad=N * turn(2000 + (ordered(n) if i == 0 else 0)), vel_rad_s=0., ff_nm=0.)))
                    if not reset and not mute: f.append(board.answer(cfg.drive_id[i], types.SimpleNamespace(pos_rad=N * turn(at), vel_rad_s=0., torque_nm=0., iq_a=.1, bus_v=volts, mode=10 if obeys else 1, fault=(code if i == 0 else 0) if obeys else 66, count=1100 + n)))
            if n % 2 == 0 and other: f.append(board.power(0x20, other))
            r.n = len(f)
            for g, (i, d) in zip(r.f, f): g.id, g.us, g.len = i, us, len(d); g.d[:len(d)] = d
            p.step(r); rows.append(([p.stage(i) for i in range(4)], bool(p.out.branch)))
        return rows

    def first(self, rows, stage=None, joint=0): return next((n for n, (s, on) in enumerate(rows) if (s[joint] == stage if stage else not on)), None)

    def test_a_pause_stays_a_pause(self):
        """The order of joint 0 is 0.12 rad (78 counts) off for 3 ms. By hand: brake at step 2, let go 90 steps later. Then nothing for a second, also when the angle flips by one count. Old rules: reset at step 94, 46 ms after the brake; branch off at step 114, 56 ms after it."""
        how = dict(ordered=lambda n: 78 * (n < 6), counts=lambda n: int(n >= 109))
        r = self.live(2100, ('SB_OLD_WHY', 'SB_OLD_TURN'), **how); self.assertEqual([self.first(r, k) for k in ('braked', 'limp', 'reset')] + [self.first(r)], [2, 92, 94, 114])
        r = self.live(2100, **how); self.assertEqual([self.first(r, k) for k in ('braked', 'limp', 'reset')] + [self.first(r)], [2, 92, None, None]); self.assertEqual(r[-1], (['limp', 'run', 'run', 'run'], True))

    def test_one_count_is_not_turning(self):
        """Joint 0's drive goes silent: reset at step 6. A joint at rest flips by one count: no cut. At 0.5 rad/s: cut, by hand at step 30, branch off at 31 (15.5 ms). Old rule: both at 25 and 26 (13.0 ms)."""
        flip, slow = lambda n: int(n >= 21), lambda n: -round(.5 * 5e-4 * n * 4096 / 6.2831853)
        for how in (flip, slow): r = self.live(60, ('SB_OLD_TURN',), dead=True, counts=how); self.assertEqual((self.first(r, 'reset'), self.first(r)), (6, 26))
        r = self.live(2000, dead=True, counts=lambda n: n // 20 % 2); self.assertEqual((self.first(r, 'reset'), self.first(r)), (6, None)); self.assertEqual(r[-1][0][1:], ['run'] * 3)
        self.assertEqual(self.first(self.live(60, dead=True, counts=slow)), 31)

    def test_a_slip_that_has_ended_is_not_turning(self):
        """After a pause joint 0 creeps 34 counts at 0.77 rad/s and stops. 0.05 rad is 32.6 counts: reset at step 333. After that it moves one count: no cut. A place remembered from before the reset would cut at step 352."""
        r = self.live(1000, ordered=lambda n: 78 * (n < 6), counts=lambda n: min(34, max(0, (n - 200) // 4))); self.assertEqual((self.first(r, 'reset'), self.first(r)), (333, None))

    def test_a_limit_is_no_fault(self):
        """Code 99 in mode 10: the drive works on at its current limit. Code 40 is a real fault: brake at once, reset 32 ms later, step 64."""
        for code, want in ((40, (0, 64)), (99, (None, None))): r = self.live(200, code=code); self.assertEqual((self.first(r, 'braked'), self.first(r, 'reset')), want)

    def test_a_working_clamp_is_not_stuck(self):
        """A neighbour returns 900 W at 40.3 V: 22.3 A that the battery does not take. 700 W: 17.4 A. Then a clamp just before it switches off, 39.4 V read 0.36 V low. Then two clamps that are stuck."""
        for defines, busy, low in ((('SB_OLD_CLAMP',), 40, 0), ((), None, None)):
            self.assertEqual(self.first(self.live(200, defines, volts=40.3, other=-900.), 'reset'), busy); self.assertIsNone(self.first(self.live(200, defines, volts=40.3, other=-700.), 'reset'))
            self.assertEqual(self.first(self.live(200, defines, volts=39.04, gate=True), 'reset'), low)
            self.assertEqual(self.first(self.live(200, defines, volts=37.1, amps=37.1), 'reset'), 40); self.assertEqual(self.first(self.live(200, defines, volts=37.1, amps=37.1, gate=True), 'reset'), 0)

    def test_three_skipped_steps_are_no_stop(self):
        """103 + 3 x 66.7 = 303 us between two edges. 700 us is a stop."""
        self.assertEqual(self.cfg.lapse_us, 500); at = lambda us, **k: self.first(self.live(30, gap=lambda n: us if n == 10 else 100, **k), 'braked')
        self.assertEqual([at(303, lapse_us=230), at(303), at(700)], [10, None, 10])
```

**How it bites.** The `SB_OLD_...` names do nothing until the repair adds them. So on today's code the pause, one-count and clamp tests pass their first half and fail their second. The slip, limit and skipped-step tests fail as a whole. The numbers:

| Test | Today | After |
|---|---:|---:|
| Pause: reset, counted from the brake order | **46.0 ms** (step 94 − step 2) | never in 1 s |
| Pause: branch off, counted from the brake order | **56.0 ms** (step 114) | never in 1 s |
| Neighbours after 1 s | let go, on their brakes | run |
| Reset joint at rest, one-count flips | branch off at 13.0 ms | on after 1 s |
| Reset joint at 0.5 rad/s | 13.0 ms | **15.5 ms** |
| Slip after a pause that ends by itself | reset at step 94 already | reset at step 333, no cut |
| Healthy drive at its current limit (code 99) | brake at once, reset at 32.0 ms | keeps running |
| Clamp working, 900 W returned | reset of all four at 20.0 ms | none |
| Clamp working, voltage read 0.36 V low | reset at once | none |
| Clamp transistor shorted, 37.1 A | 20.0 ms | 20.0 ms |
| Health gap of 303 µs | brake closes | keeps running |

**The sums:**

- **Pause.** The watcher looks every second step and needs two looks: steps 0 and 2. The hold is 90 steps: step 92. The next answer comes at step 94, when the stop is 46 ms old and so past the 32 ms wait. Reset.
- **Cut.** The rule waits for more than 18 steps in reset: step 94 + 19 = 113. The branch goes one step later: 114.
- **0.5 rad/s.** That is 0.163 counts a step. The new rule needs 4 counts. The angle read at step 29 is 4.73, rounded 5. The one 11 ms before is 1.14, rounded 1. So it fires at step 30.
- **Clamp.** 900 / 40.3 = 22.3 A, over 20 A. More than 40 steps in a row: step 40.

**Limits of these tests.** They use one drive model, no angle noise beyond the planted flips, and an answer every millisecond. A lost answer is another bug (see section 7).

### 2b. The modelled board: `tests/test_joint_outside.py`

In `bench()`, let the order be moved. Old text: `[(t, dict(joint=0, joint_rad=0., joint_rad_s=0.))] if k % 40 == 0`. New text: `[(t, dict(joint=0, joint_rad=d.get('order', 0.), joint_rad_s=0.))] if k % 40 == 0`. Then in `class Boards_`:

```python
    def test_a_pause_stays_a_pause(self):
        """The order is 0.12 rad off for 3 ms. Our own open stop wire makes the drive say 66: no news. The first version reset it 46 to 49 ms after T0."""
        b = self.board(); r = bench(b, 1.3, lambda t, l: dict(order=.12 if T0 <= t < T0 + .003 else 0.))
        self.assertIn('joint off its path', words(b)); self.assertTrue(45. < when(r, 3, True) < 48.); self.assertIsNone(when(r, 2, True)); self.assertIsNone(when(r, 4, False))

    def test_one_count_is_not_turning(self):
        """Silent drive, reset after 3.2 to 4.1 ms. The angle flips by one count every 2 ms: a speed, but no distance. The first version cut the branch 9 ms after the reset or at the next flip."""
        lsb = 2 * math.pi / 4096
        def flips(t, l): m = round((t - T0) / H); return dict(pulses=False, answers=False, speed=(1 if m // 40 % 2 else -1) * lsb / H if m > 0 and m % 40 == 0 else 0.) if m >= 0 else {}
        b = self.board(); r = bench(b, 1.3, flips)
        self.assertIsNotNone(when(r, 2, True)); self.assertIsNone(when(r, 4, False))

    def test_a_working_clamp_is_not_stuck(self):
        """900 W returned at 40.3 V is 22.3 A that no drive on this board reports, but the clamp is meant to be on. A shorted one holds the branch near 37 V."""
        def go(volts, amps, gate, w):                                                 # nothing before T0: at 37.8 V a clamp gate or 22 A too much is a real fault
            on = [False]; b = self.board(branch=lambda: dict(clamp_gate=gate and on[0], neighbour_a=w / volts * on[0]))
            def f(t, l): on[0] = t >= T0; return dict(volts=volts, amps=amps) if on[0] else {}
            return when(bench(b, .3, f), 2, True)
        self.assertIsNone(go(40.3, 0., False, -900.)); self.assertIsNone(go(39.04, 0., True, 0.)); self.assertAlmostEqual(go(37.1, 37.1, False, 0.), 20.25, delta=.8)
```

| Test | Today | After |
|---|---:|---:|
| Pause: reset after T0 | 46 to 49 ms | never |
| One count: cut after T0 | about 12 to 15 ms (reset + 9, then the next flip) | never |
| Working clamp, 900 W | 20 to 21 ms | never |
| Shorted clamp | 20 to 21 ms | 20 to 21 ms |

**Must stay green unchanged:** `test_still_moving_after_the_reset_cuts_the_branch` (1 rad/s, 9.0 ± 0.6 ms). By hand 1 rad/s is 5.9 counts in 9 ms, over the 4 needed. Also `test_good_cut_does_not_drop_the_main_contactor`.

**Could not be checked without running:** every line above. Weakest points: that the made-up joint in `live()` passes all other rules, and the exact steps, which may be off by one.

## 3. The repair

Four commits, in this order. Each one keeps the old rule behind a switch, as this folder already does.

### Commit 1: the newest reason counts

`fw/stopboard.c:102`, old:

```c
  if (!w->kind) { w->why = (uint8_t)why; w->stop_age = 0; }
```

new:

```c
#ifndef SB_OLD_WHY
  w->why = (uint8_t)why;                                                                       /* only a stronger stop gets here. With the first reason kept, our own open stop wire (code 66) was news after a pause, and the drive was reset */
#endif
  if (!w->kind) { w->why = (uint8_t)why; w->stop_age = 0; }
```

`joint/outside/part.c`, last line of `wo_step`, old: `o[1] = w->why;` new: `o[1] = w->later > 0 ? w->later : w->why;`

- `watcher.c` already stores the stronger reason in `later` (line 20). Nobody reads it. So **`studies/watcher/watcher.c` and its four snapshots stay untouched.**
- `boards.py:120` and `decide.h:94` need no change. Both already forgive "fault" and "silent" after letting go.
- The first reason still goes into the log: `SAY` in `decide.h` and `s.told` in `boards.py` keep it.
- A drive that does not obey the stop wire is still reset: its pulses go on (`decide.h:109`).

**Must land with it:** the limit notes. `fw/stopboard.c:91`, old: `w->rep_fault = r.v[15] != 0;` new: `w->rep_fault = r.v[15] != 0 && !(r.v[0] == 10.f && r.v[15] >= 96.f && r.v[15] <= 106.f);`

- This is a fault of its own, item 4 of the [fix list](../code-studies/FIXLIST.md). Today the program takes a note such as 99 ("at the current limit") for a drive fault **at any time**. A healthy drive that touches a limit gets its brake closed at once and is reset 32 ms later (code reading, `fw/stopboard.c:91` and `:121`).
- No stored run could show it: the joint model removes these notes before the program sees them (`joint/drives.py:25`). To let later runs show it, `studies/boardfirmware/board.py:54`, old: `min(r.fault, 127)` new: `min(r.fault or getattr(r, 'limit', 0), 127)`.
- During a planned stop the older name "off its path" hides it sometimes. With the newest name it would always count.
- The codes are from `vendor/moteus/fw/error.h:57-71`.

**Commit 1 also uncovers real faults.** Today a planned stop that is first called "off its path" hides every later, stronger reason: "too fast", "angles disagree", "current too high". They will now lead to a reset, in the program and in the model. That is right, but a planned stop that newly resets must be looked at one by one.

### Commit 2: distance, not speed

`fw/stopboard.c:198` and `:204`. Put line 198 (`const uint32_t span = ...`) inside `#ifdef SB_OLD_TURN` ... `#endif`. In line 204, old:

```c
    f.angle = (uint8_t)alive; f.turning = mag(v) > .15f;
```

new:

```c
    f.angle = (uint8_t)alive;
```

After line 209, which sets `f.drift`, add:

```c
#ifdef SB_OLD_TURN
    f.turning = mag(v) > .15f;                                                               /* one count in 5 ms is 0.31 rad/s: a joint at rest was "turning" */
#else
    /* did the reset work? How far since then, over the last 15 ms at most: 4 counts of the angle chip. Slower than about 0.3 rad/s it takes 0.05 rad */
    { const uint32_t ms = d->n_reset / 2u, k = ms > 15u ? 15u : ms; f.turning = (d->stage == S_RESET && mag(w->ring[0] - w->ring[k]) > 3.5f * (TAU_F / 4096.f)) || f.drift; }
#endif
```

After line 210, `sb_joint(d, &f, &b);`, add:

```c
#ifndef SB_OLD_TURN
    if (d->stage == S_RESET && was != S_RESET) { w->rested = 0; }                            /* measure from here on. The place kept from before the reset would call a slip that has ended "still turning" for ever */
#endif
```

- **Why that line is needed.** After a pause the program keeps the joint's place 60 ms after the brake order. A slip of 0.05 rad from there orders the reset. Without the line the same old slip would also order the cut, even if the joint stood still by then. Today's speed rule does not do that, and the modelled board below starts afresh too.
- `ring` holds 16 angles, one each millisecond (`SB_RING`). No new memory.
- `decide.h` stays as it is. `t_vel` is then unused. Leave it, so that the number of memory bits in the page does not move.

`joint/outside/boards.py`, four places:

| Line | Old | New |
|---|---|---|
| 40, end | `self.ran = False` | `self.ran = False; self.kept = None` |
| 110 | `s.ang = [*s.ang[-5:], a]` | `s.ang = [*[p for p in s.ang if p[0] > a[0] - .0165], a]` |
| 111, first statement | `v = (s.ang[-1][1] - s.ang[0][1]) / (s.ang[-1][0] - s.ang[0][0]) if len(s.ang) > 4 else 0.` | `z = s.ang[-6:]; v = (z[-1][1] - z[0][1]) / (z[-1][0] - z[0][0]) if len(z) > 4 else 0.` |
| 139 | `angle_moves=c.reset and abs(v) > .15` | `angle_moves=self.turning(t, s, a, alive)` |

and a new method before `think`:

```python
    def turning(self, t, s, a, alive):
        """Did the reset work? As fw/stopboard.c: 4 counts since the reset, over 15 ms at most, or 0.05 rad from where the joint was 45 ms after its brake closed. One count in 5 ms is 0.31 rad/s, so speed cannot tell."""
        if s.mem.reset is None: return False
        if alive and s.closed is not None and t - s.closed > self.lim['calm_s']: s.kept = a[1] if s.kept is None else s.kept
        since = max(1e-3 * s.mem.reset, t - .0155) - .001; q = [p[1] for p in s.ang if p[0] > since]; near = len(q) > 1 and abs(q[-1] - q[0]) > 3.5 * math.tau / 4096      # a reading is 1 ms old when it arrives
        return near or (alive and s.kept is not None and abs(a[1] - s.kept) > .5 * self.lim['track'])
```

`v` stays for the force advice in line 154. The boards in holdarm, watchmore and wholeleg inherit `think`, so they need no edit.

**What it costs in safety.** A reset that fails is noticed later when the joint is slow:

| Speed after the reset | Cut today | Cut after |
|---|---:|---:|
| over about 0.7 rad/s | 9.5 ms | 9.5 ms |
| 0.5 rad/s | 9.5 ms | 12 ms |
| 0.41 rad/s | 9.5 ms | at most 15 ms |
| under 0.31 rad/s | from 0.15 rad/s on: 9.5 ms | after 0.05 rad, counted from 45 ms after the brake order: up to about 25 mm at the hand |

- The times are when the rule decides. The branch goes one step (0.5 ms) later.
- The 25 mm: 0.05 rad plus 0.31 rad/s × 42 ms = 0.063 rad, times 0.4 m.

- A drive that still pulses, or a reset lead still high, is cut after 4 ms as before (`decide.h:126`).
- [CONFLICTS](../CONFLICTS.md), item 3, asks whether motion should cut at all. This repair does not settle that. It only makes "motion" mean motion.

### Commit 3: the clamp

`fw/stopboard.c`. Below `#define BIG`, add:

```c
#ifdef SB_OLD_CLAMP
#define ROOM 1.5f
#define LOW 1
#else
#define ROOM 1.8f                             /* V under the switch-on level. The lowest healthy clamp switches off at 39.4 V, and a reading may be 0.36 V low (three times 0.3 %) */
#define LOW (s->volts < c->clamp_on_v - ROOM)
#endif
```

- Line 162, old: `s->n_extra = extra > c->clamp_extra_a ?` new: `s->n_extra = LOW && extra > c->clamp_extra_a ?`
- Line 164, old: `s->volts < c->clamp_on_v - 1.5f` new: `s->volts < c->clamp_on_v - ROOM`

`studies/stopspec/walk.py:114`, old:

```python
    if (m['clamp_gate'] and m['branch_V'] < lim['clamp_on_V'] - 1.5) or lasts('extra', m['extra_A'] > lim['clamp_extra_A'], lim['clamp_time_ms']): s.clamp = True; s.note('clamp on without cause')
```

new:

```python
    low = m['branch_V'] < lim['clamp_on_V'] - 1.8                                                # above that a clamp is meant to be on: 39.4 V is the lowest healthy switch-off, 0.36 V the reading's error
    if (m['clamp_gate'] and low) or lasts('extra', low and m['extra_A'] > lim['clamp_extra_A'], lim['clamp_time_ms']): s.clamp = True; s.note('clamp on without cause')
```

**Part F9b of the [joint list](../code-joint/FIXLIST.md) must land with it.** After a cut the modelled board hands over 0 V, which always counts as low.

- `walk.py:128`, old: `m['branch_V'] > 20 and t - s.cut >= 1` new: `m.get('switch_V', m['branch_V']) > 20 and t - s.cut >= 1`
- `boards.py:140`, old: `branch_V=dv,` new: `branch_V=volts, switch_V=dv,`
- The C program reads the true voltage already and needs nothing here.

**What it costs.** A shorted 1 Ω clamp is missed while neighbours return more than about 39 V / 1 Ω = 39 A, or 1.5 kW. In that moment the clamp would be on anyway. It is found 20 ms after the voltage falls.

**Not touched:** `supply.py:61` (one signal for two clamp faults, F9e) and the neighbour's current in the model, which includes its capacitor (F10). With the voltage test the false stop goes without them.

### Commit 4: the health timer

Chip and program move together, or the shorter one still decides.

| File | Old | New |
|---|---|---|
| `fw/stopboard.c:17` | `.lapse_us = 230` | `.lapse_us = 500` |
| `studies/stopspec/limits.py:32` | `row(.23, 'ms', 'pulses missing this long: brakes close. 200 kohm, 1 nF, factor 1.15 read by eye from SN74LVC1G123 fig. 8-5, 25% allowed', 'this study', 'estimate', .17, .29)` | `row(.5, 'ms', 'pulses missing this long: brakes close. 47 kohm, 10 nF: 4.7 times the 100 to 110 us of SN74LVC1G123 SCES586E p. 7, parts of 1 and 5 %', 'this study', 'estimate', .44, .55)` |
| `studies/stopspec/limits.json` | | written by `limits.py`, never by hand |
| `joint/outside/data.py:42` | `lapse_ms=u(.17, .29)` | `lapse_ms=u(.44, .55)` |
| `joint/outside/contract.py:53-54` | "0.23 ms", `.10023`, `.10323` | "0.5 ms", `.1005`, `.1035` |
| `tests/test_boardfirmware.py:120-121` | "230 us", `230e-6` | "500 us", `500e-6` |
| `tests/test_joint_outside.py:99-103` | "0.23", `.23` twice, "3.23 to 4.0", `3.2 < ... < 4.1`, `45.2` | "0.5", `.5` twice, "3.5 to 4.5", `3.4 < ... < 4.6`, `45.5` |
| `tests/test_joint_outside.py:131` | `100.2, delta=.2` | `100.5, delta=.2` |
| `tests/test_joint_outside.py:136` and `:187` | `(50., .23)`; range `.17, .29` | `(50., .5)`; `.44, .55` |
| `tests/test_joint_outside.py:215` | `.1903, delta=2e-4` | `.1905, delta=2e-4` |
| `tests/test_joint_cases.py:116` | `r['noticed_ms'], .5` | `r['noticed_ms'], .65`: this machine draws its limit from 0.44 to 0.55 ms |

- `boards.py` and `walk.py` read the limit from the file. They need no edit.
- `data.py` still draws one number there, so every other property of a machine stays the same.
- The value itself is from [SECOND-2](../stopboards/SECOND-2.md), item 3, which read TI's sheet. I did not open the sheet again.
- **Cost:** 0.27 ms × 4.6 mm per ms = 1.2 mm of hand travel after a frozen program.

## 4. Stored results that retire

**Rule: a hash is never edited. Either the run is repeated, or the page says "made with the program before repair 5".**

| Stored thing | Why it retires | What to do |
|---|---|---|
| `studies/boardfirmware/results/*.json`, all seven | They carry the hash of `stopboard.c` (`board.source()`). `test_results_belong_to_this_program` turns red | Repeat all. `decide.h` does not change, so proof, mutants and search must give the **same** counts: 508 changes, 491 noticed, 0 rules broken. Another count is a finding |
| Confirmation machines 9100 to 9106 | The README says they are not fresh evidence once a rule changes | New numbers for the new score. The old seven may be replayed as a before-and-after check |
| `joint/cases/results/*.json` and tables | `boards.py`, `part.c` and `data.py` are in their file hash (`cases/report.py:45`) | Repeat, on fresh machines. Keep the old files under `superseded/` |
| `joint/predictions/first-heavy-joint.json` | **Locked.** Its inputs change | Never touch it. See below |
| `studies/stopspec/walk.json`, `sweep.json`, tables in STOPBOARD | Clamp rule and timer limit | Repeat. Any fault that moves from "kept" to "weaker" stops the change |
| holdarm, watchmore, wholeleg, reveinjoint, landcatch (joint part) | They run on `joint/` | Mark "before repair 5" and repeat in the one heavy batch of the [fix list](../code-studies/FIXLIST.md) |
| Snapshots in guard, guardpack, falsestop | Not touched: `watcher.c` stays | Nothing |

**The locked prediction.**

- After commits 1 to 3 I expect every digit to stay the same. None of its runs is a pause by the watcher, and a frozen joint at top speed passes 4 counts long before 9 ms. `predict replay 100 101 102` checks that. A changed digit must be explained first.
- After commit 4 one row moves for certain: "brake coil off after" goes from 0.15–0.25 ms to about 0.42–0.54 ms. The frozen rows grow by about 1.2 mm.
- So make a **second** prediction under a new name, print both, and say why. `predict.py` refuses to overwrite the first. Do not run `replay` into `prediction-replay.json` after commit 4: that would replace the proof that belongs to the first one.

**Pages to edit with it.** BOARDFIRMWARE: tables from `tables.py`, and lines 146 and 176. STOPBOARD: line 280 (limit table) and line 312, which says the timer restarts on every edge. TI's chip restarts on one direction per input ([CONFLICTS](../CONFLICTS.md), item 2).

**Tests that change on purpose:** only the time limits listed in commit 4. They follow from the new limit and are not looser: ±0.06 ms and the two-step allowance stay. No other tolerance may move.

## 5. What to rerun

| Run | Load | Estimate | Based on |
|---|---|---|---|
| The new tests, on today's code first | light | 1 to 2 minutes | guess: a few thousand steps each |
| `run_all.sh program` | light, queued | about 15 to 20 minutes | file times 15:12 to 15:26 of the last set |
| `run_all.sh joint` | light, queued | about 20 minutes | README: seven machines took 20:17 to 20:33 UTC; three more and the leg on top |
| `limits.py`, `walk`, `sweep`, stopspec tests | light | unknown, no stored time found | |
| **False-reset check** (card below) | **heavy** | about 10 minutes | 1,536 fault runs took 862 s, so about 0.6 s a run |
| All joint tables | heavy | about 1 h 50 min | stored seconds: 862 + 2,471 + 904 + 441 + 1,380 + 423 = 6,481 s |

Do the last row once, after the joint list's F3 and the runaway repair, not after each commit.

**Order with the runaway repair ([06](06-hidden-runaway.md)): this one first.** That draft found a trap: forgiving only the mild form of "too fast" turns planned stops into resets, because the old name is still stored when code 66 comes. Commit 1 removes that trap.

### Experiment card: do pauses stay pauses in the joint?

- **Question:** does a healthy, pushed arm still lose its drive and its neighbours' supply?
- **Why it matters:** this is the "neighbours lose their hold" part of the advice on building the boards.
- **Method:** 60 fresh machines, jobs "person pushes down", "person lifts", "hard work" and planned stops while lifting. Three joints on one branch. Both boards, before and after.
- **Expected by hand:** the number of pauses stays the same. Resets after a pause: all today, 0 after. Cuts: 0 after.
- **Would change our minds:** one reset or cut without a planted fault. Zero in 60 still allows up to 5%.
- **Load:** heavy. **Priority:** 1.

### Experiment card: does the slower "turning" rule miss a drive that ignores reset?

- **Question:** what does the wait cost when the reset really failed?
- **Method:** "output stage ignores off" and "reset lead broken", with small wrong voltages of both signs, loads that nearly balance. The planted fault must first be made real ([03](03-planted-and-still-on.md)).
- **Expected by hand:** at most 6 ms later above 0.41 rad/s, so about 1 mm. Below 0.31 rad/s up to about 25 mm more.
- **Would change our minds:** more than 25 mm further in any run, or a cut that never comes.
- **Load:** heavy. **Priority:** 2.

## 6. Expected result, and what would change the advice

- **The 26 stored pauses:** reset and cut disappear from the log. Stopped stays stopped. Distances of the paused joint stay the same, because its drive had already let go.
- **Exceptions to expect:** the noisy angle sensor may still trip other rules.
- **Real falls still cut.** A joint that lets go at speed passes 4 counts within 9 ms. So the leg table in BOARDFIRMWARE (cut after 12 to 14 ms) should hardly move.
- **From rest, a little later.** Free fall is 17.3 / 0.308 = 56 rad/s². After 3 to 4 ms without torque it takes about 11 ms more to pass 4 counts, instead of 9.
- **"Same stops as the modelled board"** should hold. One difference is known: if a drive goes silent during a pause and comes back within 32 ms, the program now keeps holding, while the modelled board resets.

**For the advice:** a clean result removes one reason against the watching board. It does not show that the board beats a relay. That needs [repair 04](04-relay-help.md).

**It would turn against the boards if** a pause still ends in a reset on a healthy machine after all four commits, or if waiting for real movement lets a drive that ignores reset travel clearly further. Then the watching board should only close brakes, and the cut should stay with a person or the small stop board.

## 7. What stays unproven

- **Compiling.** The strict compiler flags (`-Wconversion -Werror`) may refuse a line. The emulator's stack and time figures will move a little.
- **Reading only:** that the C program behaves like the modelled board in the pause. The stored 26 rows are the modelled board.
- **Real noise.** 0.015 degree is the maker's figure for the chip alone. A loose magnet or an arm that rings by more than 4 counts still cuts the branch. How long a real gear rings is unknown.
- **4 counts, 15 ms, 1.8 V and 0.5 ms are our choices.** They were set by hand, not tuned on machines.
- **The clamp room of 0.36 V** covers three standard deviations of an estimated 0.3% error. A plain 1% divider can be 0.39 V off and would use it up.
- **Not repaired here,** and still able to turn a pause into a reset:
  - one lost answer within 3 ms of letting go (`fw/decide.h:71`);
  - a joint nobody asks for 33 s (the counters stop at 65,535 steps);
  - one current sample over 0.5 A after a cut, which drops the main contactor (`fw/stopboard.c:163`).
- **A joint left unopened** is still reset after 10 s (`fw/decide.h:51`). With commit 2 it no longer cuts its neighbours. That needs its own test: four joints, open three, branch on after 20 s.
- **Real drives.** That a stock or patched moteus reports 66 within 2 ms of the stop wire opening is from our patch and our model, not from hardware.

## Sources

Code of 2026-12-23: `fw/stopboard.c`, `fw/decide.h`, `fw/stopboard.h`, `studies/boardfirmware/board.py`, `prove.py`, `emulate.py`; `joint/outside/boards.py`, `part.c`, `supply.py`, `data.py`, `contract.py`; `studies/stopspec/walk.py`, `limits.py`; `studies/watcher/watcher.c`; `joint/predict.py`, `joint/cases/report.py`. Reviews: [boardfirmware](../code-studies/boardfirmware.md), [its second reading](../code-studies/boardfirmware-REVIEW.md), [supply second reading](../code-joint/supply-REVIEW.md), [joint list](../code-joint/FIXLIST.md) and [its review](../code-joint/FIXLIST-REVIEW.md), [conflicts](../CONFLICTS.md).

## Clashes with other cards

| Card | Shared place | What to do |
|---|---|---|
| [Win 5](../guide/apply/win-05.md) | No shared text. It wants `joint/outside/data.py` untouched, because the locked prediction stores its fingerprint | Commits 1 to 3 leave that file alone. **Commit 4 does not.** Do it last, with the owner's yes |
| [Win 7](../guide/apply/win-07.md) | None. It edits `host.py` | Nothing |
| [Win 14](../guide/apply/win-14.md) | STOPBOARD page, other lines. It forbids hand-made rows in the limits table | Our row comes from `limits.py` and `tables.py`, so it agrees |
| [Win 15](../guide/apply/win-15.md) | `boards.py` 44, 46, 61, 112. Ours are 40, 110, 111, 139, 140 | Find the text, not the number. **Put commit 1 in first:** at the edge of its range the drive reports 103, and today's board program would take that for a fault |
| [Win 16](../guide/apply/win-16.md) | `stopboard.c` and `stopboard.h`, other lines | Either order. One rerun of `run_all.sh program` can serve both |
| [Repair 4](04-relay-help.md) | `boards.py` 44 and 106 to 107 | No shared text |
| [Repair 6](06-hidden-runaway.md) | `part.c:13`, `bench()`, and the lines beside ours in `stopboard.c` | No shared text. Ours first, as section 5 says |
| [Repair 16](16-test-foundations.md) | Its new test compares `lapse_us` with `limits.json` | It stays green only if commit 4 changes both |

None of these folders is in Git. Copy every file before the edit; that copy is the only way back.

## Checked by a second reader

*2026-12-23. By reading and by hand. Nothing was compiled or run.*

**What holds:**

- Every old text of commits 1 to 3, the `bench()` text, and the `stopboard.c` and `data.py` texts of commit 4 stand in today's files exactly once.
- The 26 rows with pause, code 66, reset and cut were counted again: 26, and all 26 cut.
- The steps 2, 92, 94 and 114, then 6 and 26, then 31, then 40, came out the same in a second trace.
- The repair removes the cause. Our own stop wire is no longer news, and one count is no longer motion. Real faults still reset and still cut.

**What was wrong, now corrected above:**

1. **Commit 2 made a new false cut.** After a pause the program kept the joint's place from *before* the reset. A slip of 0.05 rad that had already ended would have cut the branch every time. One line and one test were added. The modelled board did not have this mistake.
2. **The clamp test of 2b would have failed after the repair.** It planted the clamp gate and the 22 A from time zero, at 37.8 V, where they are a real fault. Now they begin at T0.
3. **The limit notes were called a matter of planned stops.** They stop a healthy drive at any time. This is also item 4 of the [fix list](../code-studies/FIXLIST.md). It had no test here; now it has one.
4. **Commit 4 missed three tests:** `test_joint_outside.py:131` turns red for certain (0.3 ms off, 0.2 allowed). Line 215 and `test_joint_cases.py:116` may.
5. **The slow case costs up to about 25 mm, not 20.** The program starts to measure 45 ms after the brake order.
6. "The first half of each test passes today" was not true for all of them.

**What the repair still hides:** once the stop wire is open, "drive silent" and "drive reports a fault" stay forgiven, also when the fault is real. The drive has let go by then, so only the log loses something. Pulses that go on, or 0.05 rad of movement, still lead to a reset.

**What still needs a run, in this order:**

1. The new tests on today's code. They must fail with the numbers in the tables of section 2.
2. The strict compile of `stopboard.c`, with and without each `SB_OLD_...` name.
3. All tests in `test_boardfirmware.py`, `test_joint_outside.py`, `test_joint_cases.py`, `test_joint_core.py` and `test_stopspec.py`.
4. Planned stops before and after commit 1: does a healthy one now reset for a reason that was hidden?
5. The false-reset check in the joint (first card in section 5).
