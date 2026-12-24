# Repair 08: the Revision E alarm leaks onto the bus

**The repair is two small edits in one file. It leaves "best", "loop" and moteus unchanged, but about 100 of the 630 counted "wired" runs change, so the "wired" lists must be repeated.** It also uncovers a hole in the stop board that the leak was covering (section 6). By hand I expect the monitor to keep its lead over the bare loop: 23 of its 35 wins look safe, 12 are open, and at least 10 of its 12 losses come with the leaked reset. Only a run can settle that.

Desk work, 2026-12-23. **Nothing was run and no code was changed.** All stored numbers are our simulation. Paths are relative to `independent/commercial/`; `S/` means `studies/`. This is repair 5 of [FIXLIST](../code-studies/FIXLIST.md), from [reveinjoint](../code-studies/reveinjoint.md) (bugs 1 and 2) and [its review](../code-studies/reveinjoint-REVIEW.md).

**Words.** *Loop*: Revision E's current control alone. *Monitor*: its second program, which compares two sets of sensors. *Wired*: loop and monitor, where an alarm may only silence the health wire. *Best*: monitor plus a cutoff that opens the transistors. *Health wire*: a line the drive toggles while it works. *Stop wire*: a line from our board that tells the drive to let go. *Code 400*: our own label for a monitor alarm.

## 1. The fault

In "wired" the monitor's alarm should only silence the health wire, but `code()` also puts it in the drive's bus answer as fault 400. The stop board then resets the drive about 3.5 ms after the health wire goes quiet, instead of opening the stop wire after about 45 ms.

**Published sentence affected** ([REVEINJOINT](../../topics/REVEINJOINT.md)): "The monitor does add something to Revision E's own loop: 35 better, 12 worse." Everything else that uses the "wired" rows waits too:

- the cutoff row (11 better, 15 worse);
- "monitor without a cutoff" in every table;
- the third and fourth rows of the table that joins both scorings (60 / 12 and 15 / 13 in the first one).

**How the leak acts:**

1. `S/reveinjoint/drive.py:40` returns 400 whenever an alarm exists, with or without a cutoff.
2. Line 47 sends it on the bus. Line 52 stores it when the stop wire opens. Line 63 writes it in the trace that the scorer reads.
3. `joint/outside/boards.py:132` turns any fault code into the state "fault".
4. `S/stopspec/walk.py`, `rules()`: pulses gone for `ask_drive_ms` = 3.0 ms and the drive does not say "running", so reset.
5. If the health wire cannot carry the alarm, the watcher hears it from the bus instead (`S/watcher/watcher.c:48`).
6. The robot computer also stops its plan on any fault (`joint/host.py:28`).

**The stored rows show it.** Dead current sensor, "wired", 7 machines: health timer at 0.20 to 0.28 ms, transistors off at **3.55 to 3.82 ms**. Broken health wire, loop only, where the drive honestly says "running": off at **45.6 to 46.1 ms**.

**"72 of 776" measures the label, not the harm.** I sorted the counted rows of `faults-confirmation.json` by text search:

| Rows of "wired" | Count | What the leak did |
|---|---:|---|
| Code 400 is the first thing noticed | 72 | In 71 the program was frozen or its clock stopped. It sends no answer, so only the label is wrong |
| Health timer first, then a reset through the leaked code | 65 to 69 | Changed the motion |
| Health wire already broken, false alarm, reset at 29.8 and 34.1 ms | 2 | Changed the motion. The loop: 45.8 and 46.1 ms |
| False alarm during a planned stop, first "drive reports a fault" | 18 | Named as notice; most were reset early |
| The same, first "gone quiet or reports a fault" | 12 | Reset early, for example 81.3 ms instead of 95.3 |

- The last four rows add up to **97 to 101 of 630 runs, about 16%**. The review found about 86 of 640 in the first scoring.
- Confidence: high that the code does this, medium on the exact count. Two readers sorted the rows by text search and got 65 and 69 in the second line.

## 2. The test to write first

Put this in `tests/test_reveinjoint.py`, class `Monitor`, before `test_the_cutoff_is_what_stops_a_deaf_stage`. It uses only names that the file already imports.

```python
    @staticmethod
    def answers(d, keep):
        """Every answer on the bus: (code sent, code that the loop or the law raised itself, has the monitor spoken)."""
        old = d.report
        def report():
            r = old()
            if r is not None: s = d.state(); keep.append((r.fault, s['law'] or (200 + s['loop'] if s['loop'] else 0), s['alarm_t'] >= 0))
            return r
        d.report = report; return d

    def test_without_a_cutoff_the_alarm_has_only_the_health_wire(self):
        """With the health wire held healthy nobody can hear the alarm, so `wired` must be `loop`, bit for bit. A frozen program silences the wire by itself: again the same run."""
        for faults in ((('phase_sensor_dead', 0.), ('health_stuck', 0.)), (('current_scaled', .8), ('health_stuck', 0.)), (('hang', 0.),)):
          with self.subTest(faults=faults):
            keep = []; f = [Fault('x', .19, 'drive', k, value=v) for k, v in faults]; run_ = lambda make: play.run(JOBS['short'], [data.heavy()], faults=f, drive=make, end=.3).trace
            a, b = run_(drive.loop), run_(lambda m: self.answers(drive.wired(m), keep))
            if faults[0][0] != 'hang': self.assertTrue(any(spoke for _, _, spoke in keep), 'the monitor never spoke: this proves nothing')
            self.assertEqual([x for x in keep if x[0] != x[1]], [], faults)
            for n in ('j0.q', 'j0.rotor_rad', 'j0.iq_a', 'j0.gates', 'j0.fault'): np.testing.assert_array_equal(a[n], b[n], f'{faults} {n}')

    def test_a_quiet_health_wire_is_no_reported_fault(self):
        """Held arm, readings 20 % too small. By hand: alarm within 0.1 ms, board timer 0.23 ms, its program each 0.5 ms, then 45.0 ms to the stop wire and two control periods, 0.033 ms. Off after 45.2 to 46.8 ms, and the drive's own reason is the stop wire, 66."""
        T = play.run(JOBS['hold'], [data.heavy()], faults=[Fault('x', .4, 'drive', 'current_scaled', value=.8)], drive=drive.wired, end=.6).trace; k = T['t'] >= .4; off = float(T['t'][k & (T['j0.gates'] < .5)][0]) - .4
        self.assertTrue(45.2e-3 < off < 46.8e-3, off); self.assertEqual(set(T['j0.fault'][k]), {0., 66.})

    def test_with_a_cutoff_the_alarm_is_still_the_reason(self):
        """The other side: the cutoff opened the transistors, so the scorer must still read 400. The drive is silent by then, so the bus carries nothing."""
        keep = []; T = play.run(JOBS['short'], [data.heavy()], faults=[Fault('x', .19, 'drive', 'phase_sensor_dead', value=0.)], drive=lambda m: self.answers(drive.best(m), keep), end=.3).trace
        self.assertIn(400, T['j0.fault']); self.assertNotIn(400, [x[0] for x in keep])
```

**What each must show:**

| Test | Today | After the repair |
|---|---|---|
| 1, sensor faults: answers with a code the loop did not raise | about **16 to 18** | **0** |
| 1, "wired" against "loop" | the brake closes about 2 ms after the alarm | difference **0**, all five columns |
| 1, frozen program | motion equal, trace says 400 against 0 | equal |
| 2, transistors off | **3.75 or 4.25 ms** | **45.75 or 46.25 ms** (the test allows 45.2 to 46.8) |
| 2, codes in the trace | 400 appears | 0 and 66 only |
| 3, "best" | passes | passes. It guards against repairing too much |

**The sums:**

- **16 to 18 answers.** The robot computer asks every 2 ms. The first answer after the alarm comes within 2 ms and is heard 0.3 ms later. The watcher then closes the brake and resets after `brake_grip_ms` = 31.85 ms. Together 32 to 35 ms, divided by 2 ms.
- **3.75 or 4.25 ms today.** The fault comes at 0.4 s, exactly on a tick of the board's 0.5 ms program. The next tick, at 0.5 ms, sees the wire quiet for longer than 0.23 ms. Then 3.0 ms, and 0.011 ms to accept the reset: 3.51 ms. The trace has one row in 0.25 ms, so it shows 3.75. If rounding makes the 3.0 ms miss its tick, everything is 0.5 ms later.
- **45.75 or 46.25 ms after.** The same first tick at 0.5 ms, then 45.0 ms and two control periods, 0.033 ms: 45.53 ms, shown in the row at 45.75. One missed tick gives 46.25. The wider limits of the test also cover a fault that is not on a tick. Stored runs with a broken wire: 45.6 to 46.1.
- **Will the alarm fire at 0.8?** The held motor carries 12.2 to 15.5 A (`test_holding_current`). At any angle one of the two compared phases carries at least half of that. The error is then 0.2 x 12.2 / 2 = 1.2 A. The rule allows 0.59 A plus 0.21 A of sensor error. In the short job the arm is moving down and speeding up at 0.19 s, so the current is a little lower, about 11 A by hand. That still gives 1.1 A against 0.80 A.
- **Why "wired" must equal "loop".** With `mon_cut = 0`, `mon_alarm()` only sets `mon_quiet` (`S/reveinjoint/monitor.hpp:25`). That is read in one place, the health edge (`S/reveinjoint/native.py:44`). `health_stuck` replaces that edge (`joint/cases/play.py:59`). The monitor's random numbers have their own stream.

**Not checkable without running:** whether the loop itself trips on the dead sensor in this short job. The tests allow it, because they compare with what the loop raised. If it trips early, today's count is lower than 16.

## 3. The repair

One file, `S/reveinjoint/drive.py`. Each old text occurs once.

**Edit 1, end of line 30.** Remember whether this drive has a cutoff. Reading it from `case` also covers a cutoff set through `change=`.

Old:

```python
case['sense']['noise_codes'] = noise / (200. / 4096)
```

New:

```python
case['sense']['noise_codes'] = noise / (200. / 4096); self.cut = bool(case['monitor'] and case['monitor_cut'])
```

**Edit 2, lines 39 and 40.**

Old:

```python
        """What the drive says is wrong. 66: its stop wire opened. 49, 50: following errors. 200 + their own fault bits. 400: their monitor."""
        s = self.state(); return self.stop_code or s['law'] or (200 + s['loop'] if s['loop'] else 0) or (400 if s['alarm_t'] >= 0 else 0)
```

New:

```python
        """What the drive says is wrong. 66: its stop wire opened. 49, 50: following errors. 200 + their own fault bits. 400: their monitor, only where its cutoff opened the transistors. Without a cutoff the alarm has no wire but the health wire."""
        s = self.state(); return self.stop_code or s['law'] or (200 + s['loop'] if s['loop'] else 0) or (400 if self.cut and s['alarm_t'] >= 0 else 0)
```

**Why in `code()`:** it has three callers, lines 47, 52 and 63. Repairing only the bus answer (47) would leave 400 stored at the stop wire and in the scorer's trace.

**In the same change,** `S/reveinjoint/CONDITIONS.md`, after the row "Alarm opens the gates past the program":

```
| Alarm in the drive's bus answer | has none | none. Without the cutoff the alarm only silences the health wire. With it the drive is silent after the alarm | yes |
```

**Copies:**

- I searched `joint/`, `S/reveinjoint` and `S/weakout` for the code 400, and all studies and tests for users of the class. **There is no second live copy.**
- Four frozen copies hold the old line: `build/reveinjoint/frozen-*/…/drive.py`. **Do not edit them.** Their folder name is a checksum of their content.
- `S/watcher` and `S/stopspec` need no change for this repair. A drive that reports a fault should be reset. One rule in `S/stopspec/walk.py` has a separate hole, see section 6.
- `S/reveinjoint/run.py` (`Watch`) and `why.py` read the monitor's state directly, so false alarms are still counted.

## 4. What it retires

| Item | What happens | How to handle it |
|---|---|---|
| Program hash `e617a1da732e` | Changes, because `drive.py` is in it | Run `freeze ours`. It renews only this folder, so the joint stays `eac6b63c191c` |
| "wired" rows in `faults`, `alone`, `believed`, `healthy`, `stops` (358, 37, 2, 6 and 6 of them ran on their own) | Retired | Copy today's files to `results/leaked-alarm/` first, with a line saying why. `independent/` is not in Git yet, so an overwritten file is gone |
| "best", "loop" and moteus rows | Still valid | They must come back **digit for digit**. Compare every row before publishing. That is a free check of the repair |
| `test_all_results_belong_to_the_finished_joint` | Fails until every list has the new hash | Rerun all lists. Do not edit the hash in the files |
| `test_page`, `test_numbers_in_the_text_of_the_page` | Fail until the page is refilled | `table fill`, then correct the sentences by hand |
| `test_two_stored_rows_again` | Uses the new frozen copy | Add a "wired" row to it: "one current sensor dead" |
| First scoring, `results/earlier-joint/` (60 better, 12 worse) | Has the same leak and an older joint | Keep the files. Take the "wired" rows out of the table "twice", or mark them "with the leak" |
| Locked prediction `joint/predictions/first-heavy-joint.json` | **Not touched.** Its input list covers `joint/` and named sources, none in this study | Nothing |

**Until the rerun,** mark on the page as "waiting for repair 5": the third and fourth comparison rows and every "monitor without a cutoff" row.

## 5. What to rerun

Times are sums of the stored seconds per piece in `build/reveinjoint/runs-confirmation-e617a1da732e/`, divided by the four pieces that run at once.

| Step | Load | Estimate |
|---|---|---|
| The three new tests, before and after | Light | 8 runs each time, plus compiling |
| `faults` 8 and `believed` 8 | **Heavy** | 6,960 s / 4 = **29 min** |
| `alone` 4 | Heavy | 1,215 s / 4 = 5 min |
| `healthy` 14 and `stops` 14 | Heavy | (1,340 + 330) s / 4 = 7 min |
| `n1` 7, `x1` 7, `loud` 8: no "wired" rows, only for one common hash | Heavy | (570 + 900 + 930) s / 4 = 10 min |
| `why`, `table fill`, test file | Light | Minutes. No stored time found |

- **Together about 51 minutes.** moteus pieces are filed under the joint's hash and are reused, as long as `joint/` stays frozen.
- **If other repairs change `joint/` first,** the moteus pieces must run again too. The page gives 40 minutes for the whole fault list.
- **Order: do this one alone first, on the same machines.** Then every changed row is due to the leak. After that, combine it with the joint repairs and repeat on **fresh machines**. The page itself says that today's are spent.
- **Repair 3 belongs to the second run** (see [06](06-hidden-runaway.md)). `joint/outside/boards.py:120` ignores "too fast" once the brake was closed. With the leak gone, a drive that pushes wrongly after the alarm is hidden by that rule for up to 45 ms.
- **Other repairs and cards.** None of the cards 5, 7, 14, 15 and 16 edits this study's files. Cards 7, 14 and 15 change `joint/`, so they retire the moteus pieces: another reason to run this repair first. [Repair 02](02-yardstick.md) changes `S/reveinjoint/native.py`, and [repair 03](03-planted-and-still-on.md) changes `table.py` and one line of `tests/test_reveinjoint.py`. The texts do not overlap with the edits here.

## 6. Expected result

**Certain by reading:**

- Code 400 as first notice in "wired": 72 becomes **0**. The 71 frozen and stopped-clock rows become equal to the loop's rows, label included.
- The two rows with a broken health wire become the loop's: 45.8 and 46.1 ms.

**By hand, from the stored rows:**

| Comparison loop to "wired" | Stored | Rows with a leaked reset | Expected after |
|---|---:|---:|---|
| Better | 35 | **35**, by my sort | About 23 are safe, 12 are open |
| Worse | 12 | at least **10** | Most become ties |

- **Why 23 are safe.** In these rows the loop's fault was never noticed, and the hand left its path by 2.4 to 26 mm. "Wired" still notices through the health wire, which the leak does not touch.
- **Why "worse" should shrink.** Example: dead sensor while holding, machine 47101. The bare loop held the arm within 0.03 mm. "Wired" was reset at 3.8 ms and the arm fell 10.7 mm before the brake gripped. An honest drive holds on until about 45 ms, and the brake grips after about 25 ms. A run with a broken health wire on the same machine cost 0.0 mm more than a planned stop.
- **What could go the other way.** In the other 12 "better" rows the loop was stopped too, but later or further out. Eight are weak wrong voltages, where 40 ms more push hurts. For the 8.8% wrong voltage of machine 47100: 0.088 x 0.95 x 37.8 V / 1.732 = 1.83 V, less about 0.2 V of dead time. Over 0.030 ohm that is about 53 A, or 53 x 0.083 x 15 = 66 N.m at rest. With 17 N.m of load on the same side it slips a 60 N.m brake. I expect some of these to pass 25 mm.
- **The cutoff row** (11 better, 15 worse) moves too, because "wired" lets go later. I expect it to look worse for harmless sensor faults and better for wrong voltages.

**A hole that the leak was covering** (code reading, high confidence; the effect was not run).

- **The hole.** After a stop the board looks for a drive that ignores the stop wire. It does so only by its health pulses: `S/stopspec/walk.py:119` asks for a pulse less than 0.5 ms old. The board firmware has the same rule (`S/boardfirmware/fw/decide.h`, `W_IGNORES`, needs `pulse_now`).
- **When it matters.** The health wire is already quiet, the stop wire does not work, and the drive still answers "running". Then nobody orders a reset. The rule for a joint that still moves only helps if the arm goes 0.05 rad further.
- **Where it shows.** "Stop wire stuck at run" and "output stage ignores off", on machines 47102, 47106 and 47107: **6 rows**. The monitor gave a false alarm during the planned stop. Today the leaked code resets these drives at 81 to 92 ms. The loop is reset at 96 to 97 ms, because its pulses go on.
- **Expected after this repair:** no reset in these 6 rows. The brake holds the arm and the motor stays on until the run ends.
- **How it is scored.** Today's scorer still calls that "stopped". After [repair 03](03-planted-and-still-on.md) it counts as "motor still on", which is bad. So up to 6 of the "wired" rows can then turn worse than the loop.
- **Do not put the leak back to hide this.** The board needs its own rule: some milliseconds after it opened the stop wire, a *new* answer "running" means the drive does not obey, so reset. The answer must have been given after the wire opened, or a healthy drive is reset for an old answer. This needs its own test and its own repair.

**What would change our advice:**

- **Fewer than 6 of 7 machines better, or as many worse as better.** Then the monitor without a cutoff adds nothing here, and "second sensors are worth a study" loses its main support.
- **"Worse" falls below about 5 while "better" stays above 30.** Then a separate monitor that only silences a health wire is a stronger idea than the page says, also beside a bought drive. That case has not been simulated.
- **Neither changes "buy moteus".** That rests on the loop and on "best", which this repair does not touch.

Confidence: high on the labels and times, medium on "the lead stays", low on the exact counts.

## 7. What stays unproven

- **Nothing here was executed.** The tests may need a small correction when first run.
- **A false alarm still counts as noticing** (bug 4 of the study's review). After this repair the board writes "health pulses missing but the drive answers" about 3 ms after the alarm, and the scorer takes that as notice. "Runs that somebody ended" stays too high.
- **The noise.** All of this holds at 0.04 A. At the 0.36 A that the maker gives, the monitor stopped 98 of 98 healthy runs.
- **Whether a real monitor would tell the bus.** A separate chip could have a wire to the drive's processor. Then today's behaviour would be a design choice, and it needs its own row and name.
- **The version stamp** still misses files outside `joint/` and this folder, such as `S/stopspec/walk.py` and `S/watcher/watcher.c`. I compared these two, `S/capstone/joint.hpp` and all of `joint/` with the frozen copy: the same today. Compare again before the rerun.
- **Hardware.** Nobody has built the monitor, the second sensors, the health wire or the stop boards.

## 8. Experiment card

| | |
|---|---|
| Question | Does the board reset a drive whose health wire is quiet, whose stop wire is stuck, and which still answers "running"? |
| Why it matters | If not, the motor pushes against a closed brake until somebody cuts the supply |
| Method | Held arm, faults `health_broken` and `stop_stuck` together, drive `loop`, run for 0.4 s after the fault. No monitor is needed |
| By hand | Brake closes at 0.5 ms, stop wire opens at 45.5 ms, no reset, transistors on to the end |
| Would change our minds | A reset in the board's log before the end |
| Load, priority | Light, one short run. High: the same rule is in the board firmware |

## Checked by a second reader

Read against the live code on 2026-12-23. Nothing was run.

**Confirmed:**

- Both old texts are in `S/reveinjoint/drive.py` exactly once, as quoted. The row in `CONDITIONS.md` exists once.
- `drive.py`, `run.py`, `monitor.hpp`, `walk.py`, `watcher.c`, `boards.py`, `play.py` and `host.py` are the same as in the frozen copy.
- **Test 1 fails today and passes afterwards.** Today `code()` gives 400 while the loop gives 0. After the repair the only other effect of the alarm is `mon_quiet`, and the planted stuck wire replaces that edge.
- **Test 2 fails today** on the time and on the code. Afterwards the board hears "running", waits 45 ms and opens the stop wire, so the code is 66.
- **Test 3 passes before and after.** Once the cutoff has acted, `core.cpp:28` gives mode -1 and `report()` returns nothing.
- `test_the_cutoff_is_what_stops_a_deaf_stage` should still pass. "Wired" may then never be reset within the run. The test counts that as infinitely late, which is still later than "best". Its description, "until the stop board's reset", will no longer fit.
- The repair removes the cause. It does not hide the alarm: `run.py` still records it from the monitor's own state.

**Corrected:**

- The page missed the hole in the stop board (section 6). It is the most important addition.
- "S/stopspec is right as it is" was too strong, for the same reason.
- The times of test 2 were loose sums. The fault falls on a tick of the board, so only two values are possible in each case.
- The count of rows: 12 instead of 11 in the last line, and up to 69 instead of 65 in the second. The total is 97 to 101 instead of 96.
- Test 1 now uses `subTest`, so one failing fault does not hide the other two.
- The current in the short job is about 11 A, not 12.2. The alarm still has margin.
- The three tests need 8 runs, not 10.

**Not checked:** the split of the 35 better and 12 worse rows (23 safe, 12 open, at least 10 with a reset), and the stored seconds in section 5.

**Still needs a run:** all three tests, before and after; whether the "best", "loop" and moteus rows come back digit for digit; the 6 rows without a reset; and the new better and worse counts.
