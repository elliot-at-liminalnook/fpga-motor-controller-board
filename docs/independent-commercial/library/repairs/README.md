# Applying the 18 repairs: the plan

**Make all light edits first, then run one heavy batch.** Any code edit under `joint/` marks every joint table as out of date. Only repair 8 and a ten-minute check for 6 run heavily earlier.

One count changes without a run: the plain relay turned bad in **29 of 154** runs, not 1 ([repair 3](03-planted-and-still-on.md)).

These are file numbers; some page titles count differently. All results are simulation or hand estimates. Nothing was run.

## Order

**0. Before any edit.** Copy `independent/` and `docs/independent-commercial/`: this branch does not track them. Then [16](16-test-foundations.md), and one full test run.

**1. Outside the joint**
- [8](08-alarm-leak.md) goes first, on the untouched joint.
- Any order: [7](07-gear-drag.md), [13](13-bench-program.md), [14](14-own-walk.md), [15](15-fingers-and-what-if.md) (not its mixed plan), step A of [9](09-sum-check.md), [11](11-jump-check.md).
- [17](17-permission.md) directly after 13, in the same file, and before win 16.
- 11's weak-voltage control run and 9's step A come before 12.

**2. Joint edits that should change no healthy digit**
- [10](10-leg-heat.md) (code only), 3 with its recount, [4](04-relay-help.md) with its 133-row comparison, [2](02-yardstick.md), [12](12-lock-every-start.md), [5](05-board-false-resets.md) commits 1 to 3, [6](06-hidden-runaway.md), then [18](18-quiet-and-ignoring.md).
- 3 precedes 2, or the old rows cannot be recounted.
- 18 needs 3: only the new score shows "motor still on". The first run of 8 comes before 18 and should show six rows without a reset. That is a free check.
- 6 enters only if its 1,080 healthy runs show no reset.
- Then replay machines 100 to 102 (18 runs, 25 s). Every digit must match the locked prediction.

**3. Joint edits that do change digits**
- [1](01-healthy-stop.md): only planned-stop distances may move.
- 5's commit 4, the slower health timer. It needs the owner's yes and a new prediction.
- Wins 5, 14 and 15 if wanted, win 7 last.

**4. One heavy batch.** Joint tables with 4's relay table, 11, leg, board program, Revision E on fresh machines, films. Then pages and stamps.

**5. Later.** 9's step B at the next full rebuild (3 h heavy), and 15's mixed plan. Then the [second virtual joint](../specs/virtual-joint-two.md), about 1.7 h. The combined board needs another failed-reset rule than 5's, which cuts the supply after a good reset of a loaded joint ([why](../specs/combined-board.md#when-has-a-reset-failed)).

Card 4 wants 1 first; this order gives one clean replay before any digit moves.

## Shared lines, merged

Read against today's code, not compiled.

**`joint/host.py:42` (3, 4).** Use only 4's text, because 3 withdrew its own order:
`dict(mode='stop' if ends else 'position', pos_rad=q * N`.

**`joint/cases/play.py:205` (2, 4)**
```python
self.s, self.stream = strike, stream; m = machine(stream, strike.unit, strike.state, conf); self.m, self.drive, self.always = without(off, m, drive); self.whole = m, drive if layers.OFF[off].get('drive') else None; self.near = work.NEAR.get(strike.state); self.kept = {}; self.job = work.JOBS[strike.job]
```
Keep 4's `stop()`, and 2's `go()` and `beside()`.

**`stopboard.c`, `stop()` (5, 6).** The old 45 ms line goes:
```c
  if (kind <= w->kind && w->kind) { return; }
  if (w->braked && why == W_FAST && kind == K_NOW && coasting(w)) { return; }
#ifndef SB_OLD_WHY
  w->why = (uint8_t)why;
#endif
  if (!w->kind) { w->why = (uint8_t)why; w->stop_age = 0; }
  w->kind = (uint8_t)kind;
```

**`joint/outside/part.c:13` (5, 6):** `wt_braked(w, (int)i[14]); wt_step(w, &x, &y);` and `o[1] = w->later > 0 ? w->later : w->why;`

**Pages**
- VIRTUALJOINT line 12 (3, 4): 3's text (127 and 29), plus: "Both numbers wait for a rerun: in 21 relay runs the absent board closed the brake."
- WHERE-CUSTOM line 15 (11, 16): 16's sentence (102 and 7 mm), plus W2's other two changes.

**Test clashes**
- 4's guard test expects the brake after 0.23 ms. After 5's commit 4: 0.5 ms. 18's test A finds its own number: 46.5 ms before, 47.0 after.
- 17 changes two of 13's new tests ([list](17-permission.md#4-the-repair)). Run `planted.py` once for both: 53 planted bugs, not 13's 49.
- After 18, `test_boardfirmware` stays red until its results are repeated.

`boards.py` (4, 5, 6, 18), `walk.py` (5, 18), `stopboard.c` (5, 6, 18), `prove.py` (6, 18), `report.py` (2, 3, 4, 16): same files, different lines.

## Computer time

| Work | Time, from stored runs |
|---|---|
| Light: tests and short runs | 2.5 to 3 h |
| 8, then Revision E again in the batch | 1.8 to 2.4 h |
| Joint tables, relay table included | up to 2.4 h |
| Healthy checks for 5 and 6; leg | 1.2 h |
| 11; 15's mixed plan | 2.8 to 3.7 h |
| **Heavy total** | **about 8 to 10 h** |

17 adds minutes. 18 shares the board program's runs with 5 and 6, and the heavy batch.

Not counted, no stored time: WATCHMORE, ROBOTPACK, RECOVER, old ROBOTSTOP files, most of HOLDARM.

## First evening

1. Copies, 16's test runner, one full test run (16 min).
2. 3's recount (seconds), in a scratch copy: 8 still needs the untouched joint.
3. 7 (7 min), 14 (6 min), 15's what-if (2 min), 13 with 17 (minutes).
4. Overnight: 8 (51 min).

## Advice that could change

| Advice | Possible change | Decided by |
|---|---|---|
| A plain relay is nearly enough | 1 bad run becomes 29, then 15 to 26 expected; small guard 1. 4 puts the guard first if it saves 14 or more; [job 3](../QUEUE.md) has other rules. Choose one set before the run | 3 now, 4's table, job 3 |
| Stopping space | Healthy stop 62.9 to about 48 mm; up to 45 of 699 runs turn "far" | 1, joint tables |
| Wait 1 s before cutting leg power | Current 27 to about 76 A, perhaps 120. Over 98 A: wait less | 10, leg run |
| 15:1 gears at 60 A | Bad-day margin +1% to -7%; +1% again if the motion is eased | 7 |
| 12:1 gears at 60 A | +8% to -9% | 7 |
| Revision E's monitor | 35 cases better, 12 worse becomes about 23 and 12 | 8 |
| 0.10 rad limit on walking legs | Stops at least 7 of 12 healthy walks | 14 |
| Own finger board | Noise limit 6 to 8 mA becomes 4.6 to 7.5; about none at 47 mA fast noise | 15, mixed plan |

"Buy open moteus drives" stays.

## What 18 does not cure

- **The robot computer falls silent too.** Nobody asks the drive, so there is no new "running" and no reset. Three of the ten stored rows with the motor left on stay as they are; up to seven change. Our patched drive ends its own push. A drive as sold does not.
- **A drive that says "stopped" and still pushes.** The board believes it.
- **Drive modes 11, 12 and 15.** The board calls them "stopped".

17 leaves one sender without the permission: the robot program's `openstack/interface/drive.py`. No repair is written.
