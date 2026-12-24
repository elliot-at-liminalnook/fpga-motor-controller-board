# Repair 18: a quiet drive that ignores its stop wire is never reset

**Four small edits close the hole, and `decide.h` stays as it is.** The board already hears the answer "running". It must use it when that answer was given after the stop wire opened. By hand, the reset then comes about 49 ms after the health wire went quiet. Today it never comes. **One case stays open:** if the robot computer falls silent too, nobody asks the drive, so there is no new answer to use (section 7).

Desk work, 2026-12-23. **Nothing was run and no code was changed.** All project numbers are simulation or hand estimates. Paths are relative to `independent/commercial/`; `B/` means `studies/boardfirmware/`.

**Words.** *Health wire*: a line the drive toggles while it works. *Stop wire*: a line from our board; open means "let go". *Reset*: the board holds the drive's processor off. *Step*: the board's program runs every 0.5 ms.

## 1. The fault

Once its brake is closed, the board opens the stop wire after 45 ms and then looks only for fresh health pulses to see whether the drive obeyed. If the health wire is already silent and the drive still answers "running", nobody orders the reset, and the motor stays on against the closed brake.

| Finding | Source | Type | Confidence |
|---|---|---|---|
| The check asks for a pulse less than 0.5 ms old | `studies/stopspec/walk.py:119`; `B/fw/decide.h:109` with `B/fw/stopboard.c:182` | code reading | high |
| "Running" blocks the other reset, the one for missing pulses | `walk.py:97`; `decide.h:71` | code reading | high |
| A drive with **no** health wire has the same hole in the model: its pulse age is set to 1 ms, never "fresh" | `joint/outside/boards.py:141` | code reading | high |
| The compiled program does not show that second hole in the joint. Without a health wire it is given a fresh pulse at every step, so it resets after every stop | `B/board.py:106` | code reading | high |
| It is in the stored rows: with everything we added to the drive taken away, **10 runs are called "stopped" although the motor never switched off** | `joint/cases/results/layers-selection.json`, `push_ended_ms: null` | our simulation, counted by text search | high on the count; medium that all ten have this cause |

- The ten rows: robot computer silent 3, output stage ignores off 3, health wire stuck healthy 3, wrong orders 1. The second name was planted with strength 0, so it was an ordinary stop ([repair 3](03-planted-and-still-on.md)).
- **The three "silent" rows have the same hole but this repair does not close it.** The modelled drive answers only when an order arrives (`joint/core.py:64-67`). With no orders, its last answer is older than the open wire.
- With all layers in place, that file has no such "stopped" row.
- [Repair 8](08-alarm-leak.md), section 6, expects six more in the Revision E study once its leak is closed.

**Why the proof missed it.** `B/prove.py` proves that the program keeps its rules. The rule itself was too narrow.

## 2. Tests to write first

### Test A: the rules alone (instant)

`tests/test_stopspec.py`, class `Walk`:

```python
    def test_a_quiet_drive_that_ignores_its_stop_wire(self):
        """Health wire broken, stop wire shorted to ground, drive healthy: it says 'running' for ever. By hand: quiet at 0.5 ms, stop wire 45 ms later, 1 ms to obey: reset at 46.5 ms."""
        quiet = W.DT * (int(W.T['health_lapse_ms'] / W.DT) + 1)                               # first step that sees the silence: 0.5 ms with a limit of 0.23, 1.0 ms with 0.5
        r = W.Joint((('health wire', 'open'), ('stop wire', 'ground'))).go(60.)
        self.assertEqual(r['noticed'].get('drive ignores the stop wire'), quiet + 46.); self.assertTrue(r['stopped_itself']); self.assertFalse(r['branch_cut'])
        r = W.Joint(('health wire', 'open')).go(60.); self.assertNotIn('drive ignores the stop wire', r['noticed'])      # an obedient drive is left alone
```

### Test B: the modelled board alone (seconds)

`tests/test_joint_outside.py`, class `Boards_`:

```python
    def test_a_drive_that_still_says_running_after_the_stop_wire_is_reset(self):
        """The bench drive answers each millisecond. Quiet wire: closed at 0.5 ms, stop wire at 45.5, first answer that counts at 47. Without a health wire, planned stop: closed at 0, first answer that counts at 46. Never a cut: nothing moves."""
        for wired, lo, hi in ((True, 46.4, 47.6), (False, 45.9, 47.6)):
            with self.subTest(wired=wired):
                b = self.board(health_wire=wired); r = bench(b, .3, lambda t, l: b.inject('stop_wire_grounded') or (dict(pulses=t < T0) if wired else dict(pulses=False, stop=t >= T0)))
                at = when(r, 2, True); self.assertIsNotNone(at); self.assertTrue(lo < at < hi, at); self.assertIsNone(when(r, 4, False))
```

### Test C: the whole joint, both boards (light, three short runs)

`tests/test_joint_repairs.py`, class `Joined`. The first two variants fail today. The third puts the old rule back with a switch from section 3, so it passes before and after.

```python
    def test_a_quiet_drive_that_ignores_its_stop_wire_is_reset(self):
        """Held arm; at 0.4 s the health wire goes quiet and the stop wire sticks at run. By hand 49.0 ms, see repairs/18."""
        from independent.commercial.studies.boardfirmware import board as program
        for name, fit, ends in (('model', lambda r: None, True), ('program', program.fit, True), ('program, old rule', lambda r: program.fit(r, defines=('SB_OLD_DEFIES',)), False)):
            with self.subTest(name), play.Rig(JOBS['hold'], [data.heavy()], faults=[Fault(k, .4, 'drive', k) for k in ('health_broken', 'stop_stuck')]) as r:
                fit(r); a = r.run(.55); at = next((t for t, _, w in a.log if w == 'reset'), None); T = a.trace; on = T['j0.gates'][T['t'] > .451]
                if ends: self.assertIsNotNone(at); self.assertTrue(.4485 < at < .4505, at); self.assertEqual(float(on.max()), 0.)
                else: self.assertIsNone(at); self.assertEqual(float(on.min()), 1.)
```

### Hand answers

| Test | Today | After |
|---|---|---|
| A | no notice, drive still holding at 60 ms | reset at **46.5 ms**, or 47.0 once repair 5 has made the health limit 0.5 ms |
| B, quiet wire | no reset | **47.0 ms** |
| B, no health wire | no reset | **46.0 ms**, or 47.0 if rounding misses a step |
| C, model and program | no reset; transistors on at 150 ms | **49.0 ms** each; transistors off 0.011 ms later |

**The sum for C**, in ms after the fault:

1. The step at 0.5 sees a pulse 0.5 ms old, over the 0.23 ms limit. The brake is ordered closed.
2. 0.5 + 45.0 = 45.5: the stop wire opens.
3. The robot computer asks every 2 ms, and a question takes 0.3 ms. So answers are made at 46.3, 48.3 and so on.
4. The model counts answers made from 45.5 + 1.0 = 46.5 on. The one at 46.3 is too early; the one at 48.3 counts.
5. It arrives at 48.3 + 0.3 = 48.6. The next step is at **49.0**.
6. The program reaches the same step by counting. At 47.0: 1 + 90 + 2 = 93 is not below 93. At 49.0: 93 is below 97.

## 3. The repair

Each old text occurs once. Search for the text, not the line number.

**Edit 1, `studies/stopspec/walk.py:119`.** Old:

```python
        if t - s.closed >= lim['brake_to_reset_ms'] + 1 and m['pulse_age_ms'] < DT and s.reset is None: s.note('drive ignores the stop wire'); reset()
```

New:

```python
        defies = bool(says) and says['state'] == 'running' and t - says['age_ms'] >= s.closed + lim['brake_to_reset_ms'] + 1      # it said so after the wire had opened. An older answer proves nothing
        if (defies or t - s.closed >= lim['brake_to_reset_ms'] + 1 and m['pulse_age_ms'] < DT) and s.reset is None: s.note('drive ignores the stop wire'); reset()
```

**Edit 2, the two places that build the answer.** `walk.py`, `look()`, old and new:

```python
moves=bool(turns and limp)) if answers else None)
moves=bool(turns and limp), age_ms=0.) if answers else None)
```

`joint/outside/boards.py:132`, old and new:

```python
'running' if r.mode == 10 else 'stopped', moves=False)
'running' if r.mode == 10 else 'stopped', moves=False, age_ms=1e3 * (t - r.t))
```

**Edit 3, `B/fw/stopboard.h:30`.** Old and new:

```c
enum { SAYS_NOTHING, SAYS_RUNNING, SAYS_STOPPED, SAYS_FAULT };
enum { SAYS_NOTHING, SAYS_RUNNING, SAYS_STOPPED, SAYS_FAULT, SAYS_DEFIES };      /* DEFIES: "running", in an answer given after its stop wire had opened */
```

**Edit 4, `B/fw/stopboard.c`, directly after line 203** (`if (w->rep_age && (d->n_health ? ...`). Add:

```c
#ifndef SB_OLD_DEFIES
    if (f.says == SAYS_RUNNING && d->stage == S_LIMP && (uint32_t)w->rep_age + T_HOLD + T_OBEY < d->n_closed) { f.says = SAYS_DEFIES; }      /* found by reading: with a quiet health wire nobody noticed a drive that ignores its stop wire */
#endif
```

**Why `decide.h` needs no edit.** Line 71 already resets a drive whose pulses are gone for more than 3 ms and whose answer is not `SAYS_RUNNING`. The new word is not `SAYS_RUNNING`. If pulses are still there, line 109 acts as before.

**Why an old answer cannot reset a good drive:**

- In the program, a counted answer arrived at least 3 steps = 1.5 ms after the wire opened. Less 0.3 ms on the bus, it was made at least 1.2 ms after.
- The repaired drive lets go within 0.14 ms ([STOPBOARD](../../topics/STOPBOARD.md), limit table). That leaves about 1 ms.
- In the model the margin is 1.0 ms, or 0.5 ms if rounding misses a step.

**The checker must know the new word.** In `B/prove.py` and `B/unnoticed.py`:

| File | Old | New |
|---|---|---|
| `prove.py:126` | `{'says': 4, 'coil': 4,` | `{'says': 5, 'coil': 4,` |
| `prove.py:136` | `lim = {'says': 3,` | `lim = {'says': 4,` |
| `unnoticed.py:29` | `{'says': 3, 'coil': 3,` | `{'says': 4, 'coil': 3,` |

The existing rule "no pulses for 3 ms and no word that it runs: reset" then covers the new word too. The proof does not cover edit 4, which is outside `decide.h`. Test C does.

**Callers and copies.** `walk.rules()` has two callers: `walk.py` itself and `boards.py:142`. `studies/showdown/walk.py` is another program with the same file name. `B/fw/search.c` includes `stopboard.c` but sets only "nothing" and "running", so it does not try the new word. Frozen copies under `build/` are not edited.

**Text to change with it:** STOPBOARD line 176, "If pulses then go on, reset." becomes "If pulses then go on, or a new answer still says 'running', reset."

## 4. What it retires

| Item | What happens |
|---|---|
| All seven files in `B/results/` | They carry the hash of the program. Rerun; never edit a hash |
| `rules_sha256` in `mutants.json`, `unnoticed.json` | Changes with `prove.py`. The 508 planted changes stay, because `decide.h` does not change. The 491 noticed may move |
| `studies/stopspec/walk.json`, `sweep.json` | Should come back equal: with one broken part, the pulse rule already fires in the same step. `test_no_hole_and_file_is_fresh` decides for the first |
| Joint tables (file stamp `eac6b63c191c`) | Out of date, because `boards.py` is in the stamp |
| `layers-selection.json`, "everything we added to the drive" | **Real change.** Up to **seven** "stopped" rows get a motor that switches off about 46 to 49 ms after the brake order. The three "robot computer silent" rows keep their motor on |
| HOLDARM, WATCHMORE, whole leg | Their boards inherit `think()` and these rules. Their drives obey, so I expect equal digits, but their joint stamps are old |
| Revision E study | Its stamp includes `joint/`. The six rows of repair 8 get their reset back |
| Locked prediction `first-heavy-joint.json` | Lists the hashes of `boards.py` and `walk.py`. **Do not touch it.** Replay it; I expect every digit to match, since its healthy drives obey |

## 5. What to rerun

| Step | Load |
|---|---|
| Tests A, B, C before and after; the whole files `test_stopspec`, `test_joint_outside`, `test_joint_repairs`, `test_holdarm`. `test_boardfirmware` turns red until its results are repeated | light |
| `stopspec.walk`, then `--sweep` 0 to 4; compare with the stored files | light, under a minute for the first |
| `B/run_all.sh program`, then `joint` | light, about 20 minutes each ([repair 5](05-board-false-resets.md)) |
| Replay of the locked prediction, 18 runs | light, 25 s ([plan](README.md)) |
| Joint tables, layers, Revision E | **heavy**, but already in the plan's one batch. No extra batch for this repair |

## 6. Place in the plan

**Phase 2, directly after repairs 5 (commits 1 to 3) and 6, before the replay.**

- After [3](03-planted-and-still-on.md): only its new score shows "motor still on", so only then does this repair show up in a table.
- With 5 and 6: they edit other lines of `walk.py`, `boards.py` and `stopboard.c`. One run of `run_all.sh` serves all three.
- [8](08-alarm-leak.md) still goes first, alone. Its first run should show the six rows **without** a reset. That is a free check of this page. The second Revision E run, in the heavy batch, should show them with one, at about 96 to 99 ms.

## 7. What stays unproven

- **Nothing here was executed.** The tests may need small corrections.
- **Robot computer silent, health wire quiet, stop wire stuck.** Nobody asks the drive, so there is no new "running" and no reset. Our patched drive ends its own push, because its permission runs out. A drive as sold does not have that, and three stored rows show it with the motor on. A cure would be a board that asks the drive itself. That needs its own page: today the board only listens for drive answers.
- **A later opening.** The rule counts from the brake order plus the stored 45 ms. HOLDARM moves that number when it opens the wire later, so it fits. A future board that waits for the arm to settle must do the same, or an older, honest "running" would reset a good drive.
- **A drive that says "stopped" and still pushes.** The board believes it. This includes a deaf output stage (repair 3).
- **Other modes that switch the motor.** The board calls every mode except 10 "stopped". The maker's list also has 11 (position timeout), 12 (zero velocity) and 15 (brake) (`vendor/moteus/fw/bldc_servo_structs.h`). A drive in one of these that ignores its stop wire is not caught. Only modes 0 and 1 are clearly "off". This needs its own test.
- **A drive that falls silent just after the wire opened.** Its last "running" is too old to count, and "silent" is forgiven after letting go. No reset, by design: an obedient drive in our model looks the same.
- **Late answers on a real bus.** The program assumes 0.3 ms. An answer held back more than about 1 ms longer could reset a good drive. The brake is closed by then, so the cost is the lost turn count.
- **A drive without a stop wire** is now reset after every pause in the model. That is right for safety, and it also loses the turn count.
- **A simpler rule exists:** always reset once the brake holds. It would also end the deaf stage in the model, but every pause would cost the turn count. That is a design choice for the owner, not part of this repair.
- **Hardware.** No board, wire or drive has been tested.

## Checked by a second reader

*2026-12-23, by reading and hand steps only. Nothing was compiled or run.*

**Right as written**
- All eight old texts stand in today's files exactly once, and so does the STOPBOARD sentence.
- Tests A, B and C fail today and pass afterwards when stepped by hand. The one exception is C's third variant, which passes both times on purpose.
- In C the robot computer goes on ordering "hold" after it hears of the stop, so the drive is still asked and still says "running". Repair 4's "stop" order acts only when no board can send a message, so it does not disturb C.
- The rules in `prove.py` allow the new word as it is: a reset is permitted for any word except "running" once pulses are gone for 3 ms.
- An obedient drive is safe with all three modelled drives. The compiled one says mode 1 ([repair 5](05-board-false-resets.md)). The simpler one and Revision E's fall silent or say mode 0. Their last "running" is too old to count.
- No text clash with repairs 3 to 6 or wins 15 and 16. Edit 4 sits before the line that repair 5 changes.

**Corrected**
1. **The repair reaches seven of the ten stored rows, not ten.** In the three "robot computer silent" rows nobody asks the drive again. This is now in sections 1, 4 and 7.
2. **Test A would have turned red after repair 5's commit 4.** With a health limit of 0.5 ms the silence is seen one step later. The test now works its number out from the limit.
3. **The compiled program has no hole without a health wire.** It is fed a steady pulse there. Only the model has it.
4. **Missed users of the rules:** HOLDARM, WATCHMORE and the whole leg. HOLDARM's tests join the list to run.

**Not settled by reading**
- Whether Test B's second case gives 46.0 or 47.0 ms. Its limits accept both.
- Whether every whole test file stays green. I stepped through the new tests, and only read the old stop-wire tests in `test_stopspec` and `test_joint_outside`.
- The plan in [README](README.md) was written for 16 repairs and does not list this one yet.
