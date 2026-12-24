# Repair 14: the stop board's limits against our own walk

**Run one light replay before changing any limit. By hand, the 0.10 rad path limit stops at least 7 of 12 healthy simulated robots. For the other two motion limits, 10 rad/s and 1.5 rad/s faster than ordered, we have no proof either way.** Until the replay is run, all three are for arms and for standing.

*2026-12-23, corrected the same evening by a [second reader](#checked-by-a-second-reader). Reading and hand sums only. Nothing was run and no code was changed. All robot numbers are our simulation or estimates.*

**Words.** *Path limit:* how far a joint may be from its ordered angle before the board pauses it. *Tick:* one look by the board, 1 ms. *Trace:* a record of every moment, not only the peak. *Twist:* how far a loaded gear lets motor and joint differ. *Top:* the largest value in one healthy walk.

## 1. The fault

The board has one path limit (0.10 rad), one speed limit (10 rad/s) and one limit for "faster than ordered" (1.5 rad/s) for every joint. Our walker makes its carrying leg soft on purpose, so a healthy leg very likely strays further than 0.10 rad and would be braked in mid step.

**A second cause: twist.** The walker orders the *motor* angle. It adds the twist and half the play that it expects under load (`walk.hpp`, `wound`). The board compares that order with the *joint* angle. At 73 N·m on a drawing gear that is 73 ÷ 1,614 = 0.045 rad, plus 0.003 of play, even if the drive follows perfectly. With the softest gear it is about 0.09. So a stiff, heavily loaded leg can also come close to 0.10 rad.

**Published sentences affected**
- `topics/PACKAGE.md` 171 warns about the drive's 0.22 rad limit, but not about the board's tighter 0.10 rad.
- `topics/STOPBOARD.md` never prints the motion limits. Nor does it say that they were chosen on one heavy joint that swings freely, with no foot on the ground (`studies/watcher/sim.py:20`).
- `library/QUEUE.md` 8 calls this run "probably heavy". It is light, see part 5.

**Copies opened today**

| Place | What it holds |
|---|---|
| `joint/outside/boards.py:26` | `track=.10, fast=1.5, over=10.` for all joints |
| `studies/boardfirmware/fw/stopboard.c:15` | the same three. Only gear ratio and resistance are per joint |
| `studies/watcher/study.py:19-20`, `watcher/results/limits.json` | the source. Heavy: 0.10 and 10. Arm: 0.08 to 0.12 and 9 to 11 |
| `studies/robotpack/pack.py:168`, `studies/recover/robot.py:174` | read that file: heavy values for heavy joints, elbow values for all others |

### No stored trace has the needed columns

- `studies/stepping/results/*.json` keep counts, peaks and averages. No angle against order.
- The `build/robotstop/pieces` file I opened holds scores only. I did not open the other 1,099.
- The program can already record what is needed. `Walk.rows()` gives the true angle and order of the 12 leg joints. `st_talk` gives every order with its speed. Neither needs a change to the C++ code.

## 2. The test to write first

Two new files. `study.py`, `walk.hpp`, `step.cpp` and `__init__.py` stay untouched, so no stored walking result is retired.

**New file `independent/commercial/studies/stepping/board.py`**

```python
"""Our own walk, looked at by the stop board's unchanged motion rules. SPDX-License-Identifier: MIT. OUR SIMULATION.

    RTIMEOUT=600 independent/commercial/bin/light python3 -B -m independent.commercial.studies.stepping.board 12 1 12     (from the repository's top folder: gear ratio, first and last selection robot)

watcher.c gets the true joint angle plus the robot's own zero error, each order 1 ms after it was made, and a reply that always agrees.
So only three rules are judged: path, faster than ordered, too fast. LEG_LIMITS in boards.py, once it exists, holds what differs for a leg joint: {'knee': dict(track=...)}."""
import ctypes as ct, hashlib, json, sys
from . import HERE, NAMES, TOP, Walk
from .study import version
from ...joint.outside import boards
from ...joint.outside.boards import COUNTS, LIMITS, WHY
from ...joint.outside.native import arr, lib
SEEN_BY = 'studies/stepping/board.py studies/watcher/watcher.c studies/watcher/watcher.h joint/outside/part.c joint/outside/boards.py'.split()
def own(n): return getattr(boards, 'LEG_LIMITS', {}).get(n.split('_', 1)[1], {})     # today: nothing, so every joint gets LIMITS
KEYS = 'track fast over cross volts amps grip_s cut_s host_s calm_s settle_s coast_s'.split(); LEGS = NAMES[:12]
WIDE = dict(track=1e9, fast=1e9, over=1e9, cross=1e9)                               # nothing stops: shows the tops


def watch(q, nm, ask, **change):
    """One joint, one row a millisecond. ask: angle, speed (and more) ordered every 4 ms. Returns (ms, why) of the first stop or None, and the tops of path, fast, speed."""
    L = lib(); f = LIMITS | change; s = ct.create_string_buffer(L.wo_size() + 16); L.wo_init(s, arr([f[k] for k in KEYS]), (ct.c_int * 4)(*COUNTS)); o = arr([0.] * 9); first = None
    for k in range(len(q)):
        i, new = k // 4, k % 4 == 0
        L.wo_step(s, arr([new, 37.8, 0., 1, q[k], new, ask[i][0], ask[i][1], new, q[k], nm[k], 0., 0, i + 1, 0]), o)      # the last 0: "brake ordered closed", read only after repair 6
        if first is None and o[0]: first = (k + 1, WHY[int(o[1])])
    return first, list(o[5:8])


def record(unit, **kw):
    w = Walk(unit, **kw); w.trace(10); w.L.st_talk(w.h, 1); w.go(); r = w.rows(); ask = w._get(w.L.st_said).reshape(-1, 198)[:, 78:].reshape(-1, 24, 5)
    return bool(w.good()), {n: (r[f'q_{n}'] + w.unit['zero'][j], r[f'nm_{n}'], ask[:, j, :4]) for j, n in enumerate(LEGS)}


def look(unit, **kw):
    """stop: ms, rule, and the stiffness share ordered at that moment (1: full, below 1: a soft, carrying leg)."""
    good, d = record(unit, **kw); st = {n: watch(*d[n], **own(n))[0] for n in LEGS}
    return dict(unit=unit[1], good=good, stop={n: v and (*v, round(float(d[n][2][(v[0] - 1) // 4][3]), 3)) for n, v in st.items()}, top={n: [round(x, 4) for x in watch(*d[n], **WIDE)[1]] for n in LEGS})


if __name__ == '__main__':
    ratio, a, b = float(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]); rows = [look(('selection', k), ratio=ratio) for k in range(a, b + 1)]
    p = HERE / f'results/board-{ratio:g}-{a}-{b}.json'; p.write_text(json.dumps(dict(label='OUR SIMULATION', command=' '.join(sys.argv), code=version(), board={f: hashlib.sha256((TOP / f).read_bytes()).hexdigest()[:16] for f in SEEN_BY}, limits={k: LIMITS[k] for k in ('track', 'fast', 'over')}, leg_limits={n: own(n) for n in LEGS}, result=rows), indent=1) + '\n')
    for r in rows: print(r['unit'], r['good'], {n: v for n, v in r['stop'].items() if v}, {n: v for n, v in r['top'].items()}, flush=True)
```

**New file `independent/commercial/tests/test_walkboard.py`**

```python
"""The stop board's motion rules on our own walk. SPDX-License-Identifier: MIT
    independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_walkboard      (from the repository's top folder)"""
import unittest
import numpy as np
from independent.commercial.studies.stepping import board as B


def still(off, n=400): return B.watch(np.zeros(n), np.zeros(n), [(off, 0.)] * (n // 4 + 1))[0]
def turning(v, n=400): return B.watch(v * 1e-3 * np.arange(1, n + 1), np.zeros(n), [(v * 1e-3 * (4 * i + 1), v) for i in range(n // 4 + 1)])[0]


class ByHand(unittest.TestCase):
    """The board listens for 150 ms, then needs two looks in a row."""
    def test_path(self):
        self.assertIsNone(still(.099)); t, why = still(.101); self.assertEqual(why, 'joint off its path'); self.assertTrue(150 <= t <= 156, t)
    def test_speed(self):
        self.assertIsNone(turning(9.9)); t, why = turning(10.1); self.assertEqual(why, 'joint too fast'); self.assertTrue(150 <= t <= 156, t)


class OurWalk(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.r = B.look(('selection', 1))
    def test_known_distance(self):
        """This robot's drive stopped itself at 0.262 rad on the motor side at 12:1, or 0.224 at a 14:1 hip yaw or ankle roll (results/stops.json). Less twist, play and timing: 0.15."""
        self.assertTrue(self.r['good']); self.assertGreater(max(v[0] for v in self.r['top'].values()), .15)
    def test_the_general_limits_stop_it(self):
        """Must stay true for ever: nobody may cure the walk by widening LIMITS, which arms use too."""
        self.assertLessEqual(B.LIMITS['track'], .10); self.assertTrue(any(v[0] > B.LIMITS['track'] for v in self.r['top'].values()))
    @unittest.expectedFailure      # repair 14: take this line away when legs have their own rule
    def test_the_board_lets_a_healthy_walk_finish(self): self.assertEqual({n: v for n, v in self.r['stop'].items() if v}, {})


if __name__ == '__main__': unittest.main()
```

| Test | Today | After a walking rule exists |
|---|---|---|
| Still joint, order 0.099 / 0.101 rad away | no stop / stop at about 153 ms | the same |
| Turning at 9.9 / 10.1 rad/s | no stop / stop at about 153 ms | the same |
| Largest leg distance, selection robot 1 | over 0.15 rad | the same. The walk did not change |
| General limit still 0.10 rad, and this walk passes it | passes | the same |
| Healthy walk finishes | **fails**: at least one leg joint stopped | passes only if `LEG_LIMITS` in `boards.py` covers all three rules |

**Where 153 comes from.** The watcher arms itself at the end of look 151, because 150 × 0.001 is not *more* than 0.15 in single precision. Looks 152 and 153 are then the two bad ones.

`expectedFailure` turns the suite red as soon as the walk passes, so nobody can forget the line. It has a weakness: it also swallows a crash inside that one test. The two tests above it use the same data and would show a crash.

**A green walk test does not prove a safe leg.** Any limit that is wide enough turns it green. It must land together with a test that plants a fault on a loaded leg and demands a stop in time. That test is not written.

### The hand sums

**From the stored runs.** In `results/stops.json` 7 of 12 robots failed with the drive's limit at 0.5 motor turn. All 12 finished with a wider limit and nothing else changed. So in each of the 7 a motor strayed at least:

- 0.5 × 6.283 ÷ 12 = **0.262 rad** at hip roll, hip pitch, knee and ankle pitch, which have the 12:1 gear.
- 0.5 × 6.283 ÷ 14 = **0.224 rad** at hip yaw and ankle roll. They keep 14:1 in every run (`stepping/__init__.py`, `joint`).
- The board looks at the joint, not the motor. Largest twist at 12:1: 73 N·m ÷ (1,614 × 0.5 N·m/rad) = 0.090 rad. Largest play: 0.00576 × 1.5 = 0.009 rad. Counting all of it is cautious, because only half the play lies on each side.
- 12:1 joints: 0.262 − 0.099 − 0.01 for timing (4 ms between orders at about 2 rad/s) = **0.15 rad**.
- 14:1 joints: 11.7 ÷ 807 = 0.014 rad of twist. 0.224 − 0.014 − 0.009 − 0.01 = **0.19 rad**.
- Both are over 0.10, for much longer than two looks. So at least 7 of 12 stop.
- *Gap:* the file does not say which joint it was. An arm joint is unlikely, because arms hang still and keep full stiffness. The replay sees legs only. `tests/test_stepping.py:86` already repeats this stop on robot 1, and `joints()['trip']` there names the joint.

**Why the leg strays.** Ordered stiffness while carrying is 400 × 0.0665 = 26.6 N·m/rad (ankle pitch 400 × 0.0315 = 12.6; ankle roll 100 × 0.0315 = 3.15). Gear friction that the order leaves out must be covered by distance. Friction is 0.609 N·m + 11.9% of the load on heavy joints, 0.406 + 9.65% on the others, times 0.5 to 1.5 by robot.

| Joint | Load, worst robot's average | Friction | Friction ÷ stiffness |
|---|---:|---:|---:|
| Knee | 30.9 N·m | 4.28 N·m | **0.16 rad** |
| Hip roll | 23.6 | 3.41 | 0.13 |
| Ankle pitch | 14.0 | 2.27 | **0.18** |
| Ankle roll | 4.0 | 0.79 | **0.25** |
| Hip pitch | 5.4 | 1.25 | 0.05 |

These are sizes, not predictions: friction can hold a joint anywhere inside that band.

**Speed.** With the drive's speed-error limit at 14 turns/s nothing changed in 12 of 12 robots. So the *motor's* speed error stayed under 14 × 6.283 ÷ 12 = 7.3 rad/s, seen at the joint (6.3 at the 14:1 joints). The knee's planned speed is about 1.7 rad/s: the foot rises 40 mm in 0.38 s, peak 1.875 × 0.04 ÷ 0.384 = 0.195 m/s, over 0.117 m of leg shortening per radian. The sum is 9.0 rad/s for the motor side.

**That is no ceiling for the joint, which is what the board measures.** The joint can move against the motor while the gear crosses its play or unwinds. Crossing 0.009 rad of play within the board's 5 ms window alone reads as 1.7 rad/s. 9.0 + 1.7 = 10.7, over the limit. I expect far less, but only the replay can tell.

**Faster than ordered, 1.5 rad/s: open, and the harsher stop.** Early walks passed 6 rad/s of motor speed error at the ankle (`topics/STEPPING.md` 338). The finished walk stays under 7.3. Nothing shows that it stays under 1.5. This rule can reset the drive at once, while the path rule only pauses.

## 3. The repair

### Now: words only

**`topics/STOPBOARD.md`**, section "What this does not show". Old:

> - **Safety approval.** This is not a certified stop and is not meant to protect a person inside the robot's reach.

New: the same line, with this one before it:

> - **A walking leg.** The board pauses a joint that is 0.10 rad off its path and resets a drive above 10 rad/s, or when a joint runs away from its order by more than 1.5 rad/s. These limits were chosen on one heavy joint that swings freely. They are for arms and for standing. By hand, 0.10 rad stops at least 7 of 12 healthy simulated walkers. Limits for legs: open.

(The corrections page [pages/STOPBOARD](../pages/STOPBOARD.md) 9 already proposes the shorter warning. Apply one of the two, not both.)

**`topics/PACKAGE.md` 171.** Old: `A leg with its foot on the ground was not tested.` New: `A leg with its foot on the ground was not tested. **The stop board is tighter still:** it acts at 0.10 rad, so do not walk with today's board limits either.`

**`topics/VIRTUALJOINT.md` 171.** Old: `and 0.10 rad is the limit for "off its path".` New: `and 0.10 rad is the limit for "off its path". That limit is not for a walking leg.`

**`library/QUEUE.md` 8.** Old: `**Load:** probably heavy. The result files we checked keep peaks, not full traces. **Repair first:** split the 10 rad/s limit from the filter for bad angle readings.` New: `**Load:** light, about 6 minutes of one processor core. No stored trace exists, but the walk is quick to run again ([repair 14](repairs/14-own-walk.md)). The split of the 10 rad/s limit is needed only before a leg's speed limit is raised.`

**`library/CONFLICTS.md`, card 10.** Old: `Replay stored walks and count passes`. New: `Run 12 healthy walks again with a trace and count passes`.

### After the replay: the rule for each outcome

The project's own mark is that healthy work uses less than 0.67 of a limit (`tests/test_joint_outside.py:197`). For 0.10 rad that is 0.067.

| Largest healthy distance, any leg joint | Rule text |
|---|---|
| **A.** Up to 0.067 rad and no stop | "0.10 rad also covers our slow walk. Not faster walking, stairs or a learned walker." |
| **B.** 0.067 to 0.10, no stop | "0.10 rad does not stop our slow walk, but leaves too little room. Leg limit: open." |
| **C.** Over 0.10, up to 0.40 *(expected)* | "Arms and standing: 0.10 rad. Walking: each leg joint has its own limit, its healthy top ÷ 0.67 and never over 0.6 rad. It counts only while the overheard order lowers the joint's stiffness. All other rules stay. **Not to be used until planted faults on a loaded leg have been stopped in time.**" |
| **D.** Over 0.40 | "No path limit fits this walk. Change the walk first: order the friction torque too, or make the leg stiffer. Do not widen the limit." (0.40 ÷ 0.67 = 0.6 rad, the widest drive limit we ever ran.) |

| Largest healthy speed | Rule text |
|---|---|
| Up to 6.7 rad/s, no stop | "10 rad/s covers our slow walk. Crouches and stairs: open." |
| Over 6.7 | "Leg speed limit: open. Split the filter first", as below |

| Largest healthy "faster than ordered" | Rule text |
|---|---|
| Up to 1.0 rad/s, no stop | "1.5 rad/s covers our slow walk." |
| Over 1.0 | "For arms and standing. Leg value: open." Do not widen it from healthy walks alone: it is one of the rules that catch a runaway early |

**A trap in the "compare the torque" idea.** The reviewers propose to compare the reported torque with what the ordered stiffness should give. WATCHMORE's torque rule, which compares with the ordered torque alone, allows 60 N·m. If that room were reused, a soft knee could stray 60 ÷ 26.6 = 2.3 rad unseen. At 0.6 rad the difference is only 16 N·m. A leg needs its own, much smaller room.

**A gap in rule C.** The overheard order carries the stiffness, but today's board program reads only angle and speed (`stopboard.c`, `hear`). It would have to read the stiffness too. The new program prints the stiffness at each stop. If stops also come at full stiffness, on landing or in the swing, rule C is not enough. Twist makes that possible (part 1).

**`LEG_LIMITS` is only half of rule C.** `watcher.c` takes fixed limits and never sees the stiffness. A table in `boards.py` would therefore widen a leg's limit all the time, also while it stands stiffly. The switch by stiffness needs new code in `watcher.c`, `part.c` and `stopboard.c`. No text for it is given here.

### Only before a leg's speed limit is raised: split the filter

The 10 rad/s also decides which angle readings are thrown out. Zero means "as before", the habit already used for `calm_s`.

**`studies/watcher/watcher.h:16`.** Old: `typedef struct { float track, fast, over, cross, lo, hi; } wt_lim;`. New: `typedef struct { float track, fast, over, cross, lo, hi, jump; } wt_lim;       /* jump: fastest speed a believable reading may show. 0: use over */`

**`studies/watcher/watcher.c:34`.** Old: `mag(step - s->vel * dt) > 3.f * l->over * dt && mag(wrap(x->enc - s->raw)) > 1.5f * l->over * dt`. New: `mag(step - s->vel * dt) > 3.f * top * dt && mag(wrap(x->enc - s->raw)) > 1.5f * top * dt`, with this line before it: `const float top = l->jump > 0 ? l->jump : l->over;`

**`studies/robotpack/pack.py:138` and `tests/test_watcher.py:10`.** Old: `'track fast over cross lo hi'.split()`. New: `'track fast over cross lo hi jump'.split()`. Both compare the size with the C struct, so a forgotten one fails loudly.

**`fw/stopboard.h:35` and `studies/boardfirmware/board.py:23`.** Add `jump` after `over` in both lists. **`stopboard.c:109`:** the same change as in `watcher.c`, with `const float top = c->jump > 0 ? c->jump : c->over;` on the line before, and `top` in place of both `c->over` in line 109 only. Leave `sb_default` without a `.jump`: C then sets it to zero, "as before".

**Why not `.jump = 10.f` in the program's defaults?** `board.py:75` hands over `over` but would not hand over `jump`, so the two could drift apart unseen. And the planted fault "limits_huge" (`board.py:145`) sets every limit to 1e9. With a fixed `jump` the filter would stay narrow there and change that test case.

**Leave alone:** `studies/recover/card.c`, `watcher.h` and `robot.py`; `studies/guard/guard.c:25`; every file under a `snap/` folder. They are records of finished studies. `tests/test_recover.py:67` compares a hash of the recover files with its stored runs and would fail.

**Still missing before a leg can use it.** `joint/outside/part.c` fills the limits from 12 numbers and has no place for `jump`. It stays 0 there. A split also needs its own test, for example `over` = 20 and `jump` = 10 with one bad reading of 0.04 rad: the reading must be thrown out. With `over` = 20 alone the bounds are 0.06 and 0.03 rad, so it is believed today.

**By reading, unused fields are zero:** `part.c` uses `memset`, the C++ callers use `wt_cfg wc{}`, and Python's structs start at zero. *Not checked without compiling:* warnings.

## 4. What it retires

| Step | Retires | How to handle it |
|---|---|---|
| Words, new test, new study file | Nothing. The walking version covers only `walk.hpp`, `step.cpp`, `__init__.py` | – |
| Split in `watcher.c` and `.h` | The match with the locked prediction `joint/predictions/first-heavy-joint.json`, which holds the hashes of both files. Part files of `studies/watcher` and `studies/faultwire` are also named after them, so a new run starts from nothing | Never edit the lock. Replay all its machines: every digit must be equal with `jump` at 0. Record that beside it. Do this **before** win 7 and repair 6, which change digits on purpose |
| Split in the board program | Every result of `studies/boardfirmware`: its test refuses results of another program | Do it once, together with the other board-program repairs, then run all of it again |
| A leg rule in `boards.py` | Arm results stay valid only if arm values are the same digit for digit | Prove it with the same replay. `boards.py` already differs from the hash in the lock |

**So do not split the filter now.** It buys nothing until a leg needs over 10 rad/s, and it costs the only locked prediction its unchanged inputs.

## 5. What to run

| Run | Load | Basis |
|---|---|---|
| New test file: one walk | light, under 1 minute | 9.3 s a walk, plus the Python loop |
| 12 selection robots at 12:1, the same 12 at 15:1 | **light, about 6 minutes on one core** | Stored: 48 walks in 112 s on 4 workers, so 112 × 4 ÷ 48 = 9.3 s a walk. 24 walks: 224 s. The loop makes 24 × 12 × 21,600 × 2 = 12.4 million small calls; about 2 minutes, **a guess** |
| Later: planted faults on a loaded leg | heavy | The walk can already hang a drive. A frozen or slipped angle sensor needs a new event in `step.cpp`, which retires the stored walks |

`independent/commercial/bin/light` stops a job after 120 s. Use `RTIMEOUT=600`, or 4 robots at a time.

**Order with other cards.** Wins 5, 7, 14, 15 and 16 change none of the old texts quoted here. Win 15 also edits `boards.py`, and win 16 also edits `stopboard.h`, on other lines. Win 14 shares VIRTUALJOINT and STOPBOARD, in other paragraphs. [Repair 6](06-hidden-runaway.md) makes `part.c` read a 15th input. The new program already sends it, as 0. Without it the C code would read past the end of the list.

## 6. Expected, and what would change our advice

- **Path:** at least 7 of 12 robots stopped at 12:1. Probably nearly all. First at ankle or knee. Outcome C.
- **15:1:** about the same. Friction and stiffness are set at the joint, not at the motor.
- **Speed:** tops of 2 to 5 rad/s and no stop at 10. This is a feeling for the size, not a sum. If it is right, "faster than ordered" may well stop walks too.
- **Would change our advice:** outcome A. Then one board program serves arms and slow legs, and conflict 33 shrinks to stairs and faster walking.
- **Would mean the replay is wrong:** robot 1 under 0.15 rad. Look first for a shift between orders and angles.
- **Not affected:** which drive, brake or board to buy.

## 7. What stays unproven

- **That a wider limit is safe.** The replay looks at healthy walks only.
- **What a false pause does to the robot.** The board only watches here. It does not close a brake.
- **The check of motor against joint angle (0.065 rad), silence, voltage and current.** The trace has no motor angle.
- **Arm joints while walking.** They are not in the trace.
- **The real angle chip.** The replay uses the exact angle. One count of a 4,096-count chip reads as 0.31 rad/s over 5 ms, a fifth of the 1.5 rad/s limit ([repair 5](05-board-false-resets.md)). So real tops are a little higher.
- **Late or lost orders.** Every order arrives after exactly 1 ms.
- **Other walks.** This one takes 1.9 s a step. Stairs, stumbles and learned walkers are not covered.
- **The friction and stiffness numbers.** They are estimates or borrowed from another gear.
- **The code above.** It was checked by reading only.

## Sources

[fullsim/SECOND](../fullsim/SECOND.md) item 1 and its checks [1](../fullsim/SECOND-1.md), [2](../fullsim/SECOND-2.md), [3](../fullsim/SECOND-3.md); [CONFLICTS](../CONFLICTS.md) 33 and card 10; [QUEUE](../QUEUE.md) 8; [legloads/SECOND](../legloads/SECOND.md) 6. Code: the files named above, plus `openstack/twin/joint.hpp:66` (the drive's own limits) and `:100` (friction at the joint), `studies/gearing/catalog.py:73` (stiffness, play, friction). Times: `build/stepping/r4.log`.

## Checked by a second reader

*2026-12-23. I opened the code and traced the tests by hand. Nothing was run or compiled.*

**What was wrong, now corrected above**

1. **The speed sum was called a ceiling.** It holds for the motor. The board measures the joint, which can move faster while the gear crosses its play.
2. **The third motion rule was nearly forgotten.** 1.5 rad/s faster than ordered is the tightest speed rule, and it can reset the drive.
3. **The walk test could never have turned green.** Nothing let a leg have its own limits, except widening the limit for arms too. It now reads `LEG_LIMITS`, and a new test forbids the wide shortcut.
4. **0.262 rad is not right for every leg joint.** Hip yaw and ankle roll have 14:1, so 0.224. The result, over 0.15 rad, stands.
5. **Twist in the order was missed.** The order is a motor angle, the board compares a joint angle.
6. **"Chosen on an arm" was false.** The limits come from one freely swinging heavy joint. This was in the text proposed for STOPBOARD.
7. **The filter split would have broken `test_recover`.** Its files are hashed. They are now left alone.
8. **A fixed `jump` of 10 in the board program** would have changed the "limits_huge" case.
9. **Clash with repair 6:** one input too few, read past the end.
10. **Commands** named `bin/light`, which is not in the top folder. The stored result now also names the board files it used.

**Checked and kept.** Each old text for STOPBOARD, PACKAGE, VIRTUALJOINT, QUEUE and CONFLICTS exists exactly once, outside the tables that programs fill. The old code texts match. Rows and orders line up: row k belongs to order k ÷ 4, seen 1 ms after it was made. The friction table, the knee speed, the 21,600 rows and the 9.3 s a walk agree with the sources. New files in `stepping/results/` do not disturb `test_stepping`, which reads named files only.

**Still needs a run**

- Both new files: that they start at all, and the five tests.
- The 24 walks: tops for all three rules, and the stiffness at each stop.
- One walk of robot 1 with the 0.5-turn limit, to name the joint that stopped.
- If the split is ever made: compiling without warnings, and the digit-for-digit replay. I did not recompute any hash.

**Does the repair hide the fault?** Not as written: today it only adds a warning and a test that is known to fail. It would hide it if somebody filled `LEG_LIMITS` from healthy walks and stopped there.
