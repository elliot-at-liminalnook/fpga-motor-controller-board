# Repair 4: the relay must stop without the board it replaces

**Decision: the robot computer orders every planned stop. What differs is who hears it.** The boards and the small guard have a wire for it. The plain relay has none, so the computer slows the arm down and then tells the *drive* to stop. By hand the relay then turns 15 to 26 of 154 runs bad, not 1, once Repair 3 is in too. Seven more are then bad with the boards as well.

*Written 2026-12-23 by reading only. Nothing was run and no code was changed. Every project number is our simulation or a hand estimate; nothing was measured. Paths start in `independent/commercial/`, unless they start with `docs/`.*

**Words.** *Health wire:* the drive changes its level at every healthy control step. *Stop wire:* the drive runs only while it is held closed. *Reset lead:* switches the motor off whatever the program does. *Turned bad:* fine with everything in place, bad without this layer. *Yardstick:* the healthy planned stop that distances are counted from. *Strike:* the moment the fault begins.

Read first: repair 1 in [FIXLIST](../code-studies/FIXLIST.md) and [its review](../code-studies/FIXLIST-REVIEW.md), F7 in the [joint list](../code-joint/FIXLIST.md) and [its review](../code-joint/FIXLIST-REVIEW.md), [virtualjoint-REVIEW](../tests/virtualjoint-REVIEW.md), [relay](../stopboards/relay.md), [against](../stopboards/against.md).

## 1. The fault

`joint/cases/layers.py:22` takes the boards away, but `joint/outside/boards.py:106-107` still closes the brake when a planned stop is ordered. So the relay is given a stop that it cannot make.

**Sentences it affects:**

| Page (`docs/independent-commercial/`) | Sentence | What to do |
|---|---|---|
| `topics/VIRTUALJOINT.md:12` | "With both boards gone, 106 of 154 runs turned bad. With a plain relay ... 1 did." | Withdraw both numbers until the rerun. Keep the old sentence word for word and write "withdrawn, see below" after it: `tests/test_joint_all.py:32` looks for it |
| `topics/VIRTUALJOINT.md:193-194` | the rows "Both boards" and "a plain relay" | Say "waiting" in a line below the closing `<!-- /layers -->`. Never inside: the program writes that table and a test compares it |
| `topics/VIRTUALJOINT.md:200` | "A plain relay did nearly as well as both boards" | Withdraw |
| `STATUS.md:142` | "1 against 0 of 154 runs" | Add a dated correction. Do not rewrite the entry |
| `RECOMMENDATION.md:44` | "a plain relay did nearly as well on most faults" | Withdraw the reason. The pause may stay until the rerun |
| `topics/REVEINJOINT.md:295` | "nothing closes the brake unless a stop is ordered" | Same code, second study. See section 5 |

### Three things the reviews did not have

1. **21 runs got the gift, not 14.** Three of the 22 faults order a planned stop: "health wire stuck healthy", "joint angle sensor slipped" and "output stage ignores off" (`joint/cases/faults.py`, `ASK`). That is 3 x 7 machines = 21. All 21 stored relay rows have no motor-off time, and for each machine the three rows show the same distance. So "nobody can order it" would be 1 + 21 = **22** of 154, not 15.
2. **The yardstick loses the layer too.** `joint/cases/play.py:205-208` makes the healthy stop with the *same* layer taken away. Today this hides almost nothing: the stored distances differ by less than 0.1 mm. **After the obvious repair it would hide everything.** With both boards gone the "healthy stop" would be a falling arm, and every fault would score near 0 mm beyond it. A slow relay would be measured against its own slow stop.
3. **The relay also sends a message.** `boards.py:51` tells the robot computer about the stop. A plain relay has no such wire. By reading, this changes no stored row, because the drive has let go in all of them.

*Evidence:* code reading, and text counts of `joint/cases/results/layers-moving-selection.json`. *Confidence:* high.

## 2. Who orders the planned stop

**The robot computer, in all three candidates, at the same moment.** It is the only part that plans, and a person's stop button is a different thing (see section 8).

| Candidate | How the order arrives | What closes the brake | What lets the motor go |
|---|---|---|---|
| **Plain relay** | Over the bus, to the drive. The computer slows the arm at 100 rad/s², waits 10 ms, then orders "stop" | The health wire goes quiet because the drive stopped | The drive itself |
| **Small guard** (no processor) | One wire to the guard | The guard, at once. It remembers | Its stop wire after 45 ms. Its reset lead after 3 ms of silence |
| **Watching board** | One message to the board | The board, at once | Its stop wire after 45 ms, or its reset lead |

- **Why slow down first for the relay:** this is the kindest honest version. A "stop" at full speed would let the arm fall from full speed.
- **What stays unkind is real.** The drive's torque ends at the order, and the brake needs 24 to 32 ms. So a raised arm drops a little in *every* planned stop.
- **The 7 to 13 ms in [relay](../stopboards/relay.md), finding 7, do not help.** In the maker's code the transistors stay on after "stop", but with zero current ordered for the first 192 of 256 control steps, and then all off (`vendor/moteus/fw/bldc_servo_control.h:1565-1574`, counts in `bldc_servo_structs.h:694-695`). So the arm is free from the order on, for about 25 to 32 ms, not 11 to 25. *Code reading, confidence high for the code, medium for the time.*
- **A relay with an "enable" wire is not a plain relay.** It is the first step to the small guard. Count it there.

## 3. The tests to write first

Add to `tests/test_joint_repairs.py`, inside `class Joined`. They need the drive library, like the others there.

```python
    RELAY = 'both boards, but a plain relay on the health wire feeds the brake'; GUARD = 'both boards, but a small guard without a processor feeds the brake'

    def test_the_relay_gets_no_help_from_the_board_it_replaces(self):
        """Seen: the board that was taken away still closed the brake in 21 of 154 runs. Now the robot computer orders the stop over the bus: at 50 ms, 10 ms at rest, 0.3 ms on the bus. A wire stuck healthy keeps the brake open, so the arm falls. By hand 47 rad/s2 over the 0.37 s that are left: far past 100 mm."""
        b = play.Bay('development', play.Strike(0, 'hold', 'as built', .4), off=self.RELAY); r = b.play(CASES['health wire stuck healthy']); self.assertEqual(r['outcome'], 'not stopped'); self.assertGreater(r['moved_mm'], 100.)
        r = b.play(CASES['joint angle sensor slipped']); self.assertEqual(r['outcome'], 'stopped'); self.assertIsNotNone(r['push_ended_ms']); self.assertAlmostEqual(r['push_ended_ms'], 70.1, delta=.8); self.assertTrue(84. < r['brake_grips_ms'] < 94., r['brake_grips_ms'])

    def test_every_layer_is_measured_against_the_same_healthy_stop(self):
        """Seen: the healthy stop was made with the layer missing. The whole joint lets the motor go 45 ms after a planned stop, so the last row of the yardstick has the outputs off, whatever was taken away."""
        s = play.Strike(0, 'lower', 'as built', .75); a = play.Bay('development', s).stop(.75).trace
        for off in (self.RELAY, 'both boards'):
            with self.subTest(off): b = play.Bay('development', s, off=off).stop(.75).trace; self.assertEqual(b['j0.gates'][-1], 0.); self.assertTrue(np.array_equal(a['j0.q'], b['j0.q']))

    def test_a_slow_contact_costs_what_the_speed_says(self):
        """A contact that opens 10 ms later, at 4.69 rad/s downwards and 0.4 m: at least 18.8 mm more. With the speed gained while falling, about 33."""
        s = play.Strike(0, 'lower', 'as built', .75); a, b = (play.Bay('development', s, off=n).play(CASES['drive program frozen']) for n in (self.RELAY, self.RELAY + ', contact 10 ms')); self.assertAlmostEqual(b['brake_grips_ms'] - a['brake_grips_ms'], 10., delta=.3); self.assertTrue(18.8 < b['wrong_mm'] - a['wrong_mm'] < 45.)

    def test_the_small_guard_ends_the_push(self):
        """Planned stop with a wire stuck healthy: brake at 50 ms, outputs off one stop-wire delay later. Frozen drive with a dead watchdog: reset after 3 ms of silence."""
        b = play.Bay('development', play.Strike(0, 'hold', 'as built', .4), off=self.GUARD); r = b.play(CASES['health wire stuck healthy']); self.assertEqual(r['outcome'], 'stopped'); self.assertIsNotNone(r['push_ended_ms']); self.assertTrue(0. <= r['push_ended_ms'] - 50. - b.m['board']['delay1_ms'] < 1.)
        r = b.play(CASES['frozen, own watchdog dead']); self.assertIsNotNone(r['push_ended_ms']); self.assertTrue(2.9 < r['push_ended_ms'] < 4.)
```

Add to `tests/test_joint_outside.py`, inside `class Boards_`. This one needs no drive library.

```python
    def test_the_guard_remembers_and_the_relay_does_not(self):
        """Pulses end for 2 ms and come back. Both close the brake after 0.23 ms. The relay opens it again at 2 ms. The guard keeps it closed and opens the stop wire 45 ms after closing."""
        gap = lambda t, l: dict(pulses=not T0 <= t < T0 + .002); r = bench(self.board(off=('boards',), alive_ms=math.inf, link=False), .3, gap); self.assertAlmostEqual(when(r, 1, False), .23, delta=.06); self.assertAlmostEqual(when(r, 1, True, T0 + .001), 2., delta=.11); self.assertIsNone(when(r, 3, True))
        r = bench(self.board(off=('boards',), alive_ms=math.inf, guard=True), .3, gap); self.assertIsNone(when(r, 1, True, T0 + .001)); self.assertAlmostEqual(when(r, 3, True), 45.2, delta=1.); self.assertIsNone(when(r, 2, True))
```

**What each must show:**

| Test | Today | After |
|---|---|---|
| Relay, wire stuck healthy | "stopped", about 2 mm: **red** | "not stopped", over 100 mm |
| Relay, joint sensor slipped | motor-off time empty: **red** | off at 69.9 to 70.3 ms, grip at 85 to 93 ms |
| Yardstick, last row of `j0.gates` | 1: **red** | 0, and the same path to the last digit |
| 10 ms contact | no such row, `KeyError`: **red** | grip 10.0 ms later, 19 to 45 mm further |
| Small guard | no such row, `KeyError`: **red** | off at 50 ms + this machine's delay (33.9 to 56.0 ms); 2.9 to 4.0 ms when frozen |
| Memory | `TypeError`, unknown setting: **red** | relay opens again at 2.0 ms, guard never |

**The sums:**

- **Order:** 50 ms after the strike. The arm is at rest, so "stop" goes out 10 ms later and arrives 0.3 ms after that: 60.3 ms.
- **Outputs off:** 192 of the 256 control steps at 20 kHz = 9.6 ms. Step 193 calls `DoHiz()`, which already switches the driver off (`vendor/moteus/fw/bldc_servo.cc:1327-1332`, `drv8323.cc:481`). 60.3 + 9.6 = **69.9 ms**, plus up to one control step (0.05 ms) and one trace row (0.25 ms).
- **Grip:** last pulse up to 0.2 ms, timer 0.17 to 0.29 ms, brake 24.3 to 31.9 ms. 60.3 + 24.5 to 32.4 = **84.8 to 92.7 ms**.
- **Fall:** inertia 0.18 + 5.688e-4 x 15² = 0.308 kg·m². Weight 17.28 N·m less gear friction of 0.61 + 0.119 x 17.28 = 2.66 N·m. That is 14.6 / 0.308 = 47 rad/s². After 0.1 s: 0.5 x 47 x 0.1² x 400 mm = 94 mm. 0.37 s are left.
- **10 ms late, at least:** 4.69 rad/s x 0.4 m x 10 ms = 18.8 mm.
- **10 ms late, likely:** the arm falls about 27 ms before the grip and reaches 4.69 + 47 x 0.027 = 5.96 rad/s. Ten more milliseconds: 5.96 x 0.4 x 10 + 0.9 = 24.8 mm. It then turns at 6.43 rad/s. The brake slows it at (60 + 2.7 − 17.3) / 0.308 = 147 rad/s². The longer braking path is (6.43² − 5.96²) / (2 x 147) x 400 = 7.9 mm. Together **33 mm**.

**Red for the right reason:** the last three tests fail today only because a name is missing. That proves little. After the repair, plant two bugs once by hand: put `contact_ms` to 0, and take `self.close(s)` out of the guard. Each must turn its test red.

## 4. The repair

**One live copy of each file exists.** A text search for `'boards' in`, `stop_asked` and `stop_at` under `joint/`, `studies/`, `tests/`, `adapters/`, `bin/` and `firmware/` found no second copy of the faulty lines. `studies/boardfirmware/board.py:103` has its own planned stop, for a real board, and is right. Built copies in `build/` were not searched.

### `joint/outside/boards.py`

Line 44, in the argument list. Old:
```python
brake_with_cut=True, off=(), limits=None, amps_err=0., volts_err=0.):
```
New:
```python
brake_with_cut=True, off=(), limits=None, amps_err=0., volts_err=0., link=True, guard=False, contact_ms=0.):
```
If [win 15](../guide/apply/win-15.md) went in first, the old line ends in `volts_err=0., turns=False):`. Then the new end is `volts_err=0., turns=False, link=True, guard=False, contact_ms=0.):`.

Line 48. Old:
```python
        self.with_cut, self.off = brake_with_cut, set(off); 
```
New:
```python
        self.link, self.guard = link, guard; self.lapse += 1e-3 * contact_ms      # link: a wire to and from the robot computer. guard: timers and a memory, no processor. contact_ms: a relay contact that opens later. All three are for cases/layers.py
        self.with_cut, self.off = brake_with_cut, set(off); 
```

Line 51. Old:
```python
    def message(self): return None if 'power_lost' in self.fault else self.first                             # a board without power sends nothing
```
New:
```python
    def message(self): return None if 'power_lost' in self.fault or not self.link else self.first            # a board without power sends nothing, and a plain relay has no wire to send on
```

Lines 106 to 108. Old:
```python
        if 'boards' in self.off:                                                                               # layers taken away on purpose, cases/layers.py. Without the boards only an ordered stop closes the brake
            if s.armed and x.stop_asked and s.closed is None: s.closed = t; self.close(s); self.note(t, i, 'planned stop: brake')
            return
```
New:
```python
        if 'boards' in self.off:                                                                               # layers taken away on purpose, cases/layers.py. Without a link nobody here hears of a planned stop: core.py then lets the robot computer order it
            if s.armed and self.link and x.stop_asked and s.closed is None: s.closed = t; self.close(s); self.note(t, i, 'planned stop: brake')
            if s.armed and self.guard and s.closed is not None:
                self.close(s)                                                                                  # its memory: pulses that come back do not open the brake
                if t - s.closed >= self.d1: s.cmd.stop_ok = False
                if s.cmd.stop_ok and not s.cmd.reset and t - s.pulse > 1e-3 * T['ask_drive_ms']: s.cmd.reset = True; s.cmd.permit = s.cmd.stop_ok = False; self.note(t, i, 'reset')
            return
```

### `joint/host.py`

Line 6, add below it:
```python
QUIET_S = .010                                                     # s at rest before the robot computer tells a drive to let go. OUR CHOICE
```

Line 25. Old: `self.at = None; self.silent = False`. New: `self.at = None; self.silent = False; self.ends = False`.

Add before `def hear`:
```python
    def ask(self, t):
        """A planned stop, and no board listens. So the robot computer slows down by itself and then tells the drives to let go. That ends the health pulses."""
        self.told = t if self.told is None else self.told; self.ends = True
```

Below line 34, one new line:
```python
        ends = self.ends and t - self.at >= max(abs(v) for _, v in self.halt) / SLOW + QUIET_S - 1e-9
```

Line 42. Old: `dict(mode='position', pos_rad=q * N`. New: `dict(mode='stop' if ends else 'position', pos_rad=q * N`.

- **The stop order keeps its angles and speed 0.** A bare "stop" makes `joint/recorder.py:20` raise `KeyError`, and `joint/cases/play.py:217` books that as "not tested".
- **[Repair 1](01-healthy-stop.md) edits lines 27 and 40 of the same file.** No overlap. Land it first.
- **[Repair 3](03-planted-and-still-on.md) edits this same line 42.** Its second change adds `quit = ...` before line 35 and writes `mode='stop' if quit else 'position'`. After it, our old text is gone. Keep both new lines and write once: `dict(mode='stop' if ends or quit else 'position', pos_rad=q * N`. Its speeds of 0 may stay: the arm is at rest by then.

### `joint/core.py`

Above line 63 (`replies = [w[2] for w in due ...`), one new line:
```python
        if self.stop_at is not None and t >= self.stop_at - 1e-12 and not getattr(self.board, 'link', True): self.host.ask(t)
```
It is read at every step, because `studies/wholeleg/study.py:90` sets `stop_at` later. Boards without the new name count as having a link.

### `joint/cases/layers.py`

Three rows remove the boards. Old, the first two:
```python
    'both boards': dict(board=dict(off=('boards',), health_wire=False, alive_ms=math.inf)),
    'both boards, but a plain relay on the health wire feeds the brake': dict(board=dict(off=('boards',), alive_ms=math.inf)),
```
New:
```python
    'both boards': dict(board=dict(off=('boards',), link=False, health_wire=False, alive_ms=math.inf)),
    'both boards, but a plain relay on the health wire feeds the brake': dict(board=dict(off=('boards',), link=False, alive_ms=math.inf)),
    'both boards, but a plain relay on the health wire feeds the brake, contact 5 ms': dict(board=dict(off=('boards',), link=False, alive_ms=math.inf, contact_ms=5.)),
    'both boards, but a plain relay on the health wire feeds the brake, contact 10 ms': dict(board=dict(off=('boards',), link=False, alive_ms=math.inf, contact_ms=10.)),
    'both boards, but a small guard without a processor feeds the brake': dict(board=dict(off=('boards',), guard=True, alive_ms=math.inf)),
```
Then the last row of `OFF` ("both boards and everything we added to the drive"). Its old text also stands in the first row, so change the first row first. Old: `board=dict(off=('boards',), health_wire=False`. New: `board=dict(off=('boards',), link=False, health_wire=False`.

**The watching board needs no new row.** It is the row "supply cut": both boards minus the one that cuts. F8 of the joint list will split that row, because today it also disables the main contactor.

### `joint/cases/play.py`, one yardstick for every row

Line 205, old:
```python
        self.s, self.stream = strike, stream; self.m, self.drive, self.always = without(off, machine(stream, strike.unit, strike.state, conf), drive); self.near
```
New:
```python
        self.s, self.stream = strike, stream; m = machine(stream, strike.unit, strike.state, conf); self.m, self.drive, self.always = without(off, m, drive); self.whole = m, drive if layers.OFF[off].get('drive') else None; self.near
```

Line 208, old:
```python
    def stop(self, t): return self.kept.get(t) or self.kept.__setitem__(t, self.go(stop_at=t)) or self.kept[t]
```
New:
```python
    def stop(self, t):
        """The healthy stop of the WHOLE joint, whatever this bay has taken away. Otherwise a layer would be measured against its own bad stop."""
        if t not in self.kept:
            was = self.m, self.drive, self.always; self.m, self.drive, self.always = self.whole[0], self.whole[1] or self.drive, []
            try: self.kept[t] = self.go(stop_at=t)
            finally: self.m, self.drive, self.always = was
        return self.kept[t]
```
`studies/reveinjoint/run.py` swaps `self.drive` around this call and must keep that choice. So the drive is replaced only where a row changed the drive. `watchmore` and `boardfirmware` also build on this class. They remove no layer, so nothing changes for them.

### `joint/cases/report.py`

- **Line 268, old:** `for k in layers.OFF if k in A]`. **New:** `for k in layers.OFF if k in A or k in B]`. Without this the page would silently leave out the new rows.
- **Line 267, after `B = M['summary']`, add with a semicolon:** `A = {k: v for k, v in A.items() if not k.startswith('both boards')}`. The old three-machine column got the same gift and cannot be made again. It then prints "-" in those rows. [Repair 3](03-planted-and-still-on.md) wants the whole column dropped. If that is done, skip this line.
- **Fresh machines.** `play.py:169-171`: add `first=0` to `moving(...)` and return `[replace(s, unit=s.unit + first) for s in ...]`. `report.py:151-153`: add `first=0` to `compare_layers` and call `play.moving(stream, machines, first=first)`. Line 301: add the option only for this table, `if lay: add('--first', type=int, default=0)`. **Not for all:** line 303 hands every option to `make()`, which has no `first`, so every ordinary table would end in a `TypeError`. Line 302: put `'first'` into the list of names. Store it in `made`.

## 5. What this retires

| Stored thing | Effect | How to handle it, with no check weakened |
|---|---|---|
| `joint/cases/results/layers-moving-selection.json`, `.md` | The three board rows are wrong. Other rows: yardstick may move by about 0.1 mm | Move to `superseded/`. Write the new table under a new name |
| `layers-selection.json`, right-hand column | Same gift, cannot be remade | Keep the file. The page prints "-" in the board rows |
| `tests/test_joint_all.py:32` | Checks 106 and 1 in the text, 7 usable machines, 4 missed wrong orders, machine 11 spoiled | Point it at the new file and the new sentence. Count the new numbers from rows. Do not delete the check |
| Table on the topic page (`test_every_table_of_the_page...`) | Red as soon as `report.py` changes: three cells of the right-hand column become "-" | Run `report page` in the same change, and again with the new table. Until then the left column still prints 106 and 1: put the withdrawal in the text beside it, outside the `<!-- layers -->` marks |
| File stamp `eac6b63c191c` in every joint table | Changes, though rows with both boards must not | Prove it: replay three machines, digit for digit |
| **Locked prediction** `joint/predictions/first-heavy-joint.json` | Numbers untouched by *this* repair: it uses both boards. `predict check` will name the changed files | Never edit it. `predict replay 100 101 102` must say "same" if this repair is tested alone. Repair 1 does change its numbers and needs a new file with a new name |
| `studies/reveinjoint/results/alone-confirmation.json` | Uses the row "both boards": 3 of 22 faults x 4 machines = 12 of 88 runs per drive got the gift. The page shows exactly 12 of 88 "stopped" for its drives | Mark the table withdrawn, or state it for the other 19 faults (76 runs) from stored rows. |
| Caches of `studies/holdarm` | Their key contains the joint files, so they are made again | None needed |
| Tables of `benchday` and `reveinjoint` | Their stored file lists no longer match the live files | Their tests compare stored with stored, or skip by name. Report the skips |

## 6. What to rerun

**Order:** Repairs [1](01-healthy-stop.md), [2](02-yardstick.md) and [3](03-planted-and-still-on.md) first, then this one, then one table. Publish nothing in between.

| Step | Load | Time, estimated |
|---|---|---|
| Memory test and the board tests | light | seconds |
| The four live tests, about 20 runs | light | about 1.5 minutes |
| **Regression by itself, before mixing repairs:** relay row, the 19 faults without an order, old machines | light to heavy | 8 x 22 x 2 rows, about 7 minutes |
| **The table:** nothing, relay at 0, 5 and 10 ms, small guard, watching board, no boards | heavy | 7 rows x 8 machines x 22 = 1,232 rows, about **23 minutes**. 16 machines: about 46 |
| `predict replay 100 101 102` | light | not estimated, no stored time |

- **Basis:** the stored table took 1,380 s for 7 rows x 8 machines x 22 faults with 4 jobs. That is 1.12 s a row, or about 4.5 s of one processor.
- **Regression test:** in the 133 relay rows without an order, `moved_mm` and `noticed_ms` must come back digit for digit. `wrong_mm` may move by about 0.1 mm.
- **Fresh machines:** use `--first 48000`. A text search under `studies/` and `joint/` found no machine numbered 48000 to 48999. The moments come from the stream's name and are therefore reused. Say so on the page.
- **Take 16 machines if the time allows.** With 0 bad of 7, up to 35% bad machines are still possible (1 − 0.05^(1/7)).

## 7. What I expect by hand

| Row, of 154 | This repair alone | With Repair 3 as well |
|---|---:|---:|
| Relay, 0 ms: turned bad | 8 to 16 | **15 to 26** |
| Relay, 5 ms | at least 9 more, probably about 26 | the same extra |
| Relay, 10 ms | at least **26 more** | the same extra |
| Small guard | 1 | 1 |
| Watching board | 0 | 0 |
| No boards | 106 + 21 = 127 | about 120 |

- **15:** 1 wrong order, 7 with the wire stuck healthy, 7 frozen with a dead watchdog. The seven slipped-sensor runs are cured, because the drive now lets go.
- **7 more are bad for everybody.** With a deaf output stage (transistors that ignore "off"), a planned stop ends with the motor on, with both boards too. So these runs leave "turned bad". [Repair 3](03-planted-and-still-on.md), section 6, explains this gap in our boards. The guard here has the same gap.
- **Up to 7 more:** a strong wrong voltage with a deaf stage, where only the overcurrent trip can end the push. Repair 3 expects 0 to 4. Its own range, 15 to 22, agrees with mine except for the next line.
- **Up to 4 more:** planned stops on fast arms may pass 25 mm. Without the brake's help, a stop from 6 rad/s needs 6² / 200 x 400 = 72 mm. With it, about 57. Add the drop below.
- **This joins two counts of the fix list,** "8 or 15" (who orders the stop) and "8 to 29" (did the motor let go).
- **8 to 16:** as long as the deaf stage is planted with value 0, it obeys. So both the slipped-sensor and the deaf-stage runs only risk the distance: 0 to 4 each.
- **The drop in every relay stop:** free for 24.6 to 32.6 ms. Fall and braking together are 7 to 13 mm. The stored slow machine 18 moved 15 mm in such a fall of 25 ms, so expect **8 to 20 mm**.
- **26 at 10 ms:** the stored relay rows of machines 2 and 14, plus speed at the strike x 0.4 m x 10 ms. Machine 2 adds 6.9 mm to 21.0 or more: 14 rows pass 25 mm. Machine 14 adds 12.1 mm to 16.1 or more: 12 rows. The review's "at least 6" looked at three faults only.
- **Repair 1 will move these.** It shortens the yardstick, so many of those 26 rows may be bad with both boards too, and then do not count as "turned bad". Print the total of bad runs beside it.

**What would change our advice.** The [final verdict](../debates/relay-or-boards-FINAL.md) already set limits for this contest. I keep them, so that nobody can choose a limit after seeing the result:

| Result | Advice |
|---|---|
| The small guard ends fewer than 3 more bad runs than the relay | Back to the relay |
| The small guard is 14 or more runs better, as I expect | **Plan the small guard first.** It has no processor |
| The small guard has over 10 more bad runs than the watching board, wrong orders aside, and the repaired board stops no healthy machine in a larger set | Watching board first |
| Relay at 10 ms: 3 or fewer extra bad runs | A bought relay contact is fast enough. My sum of 26 is then wrong |
| The guard fails a planned stop with only the health wire stuck | Its logic is wrong. Repair it before any advice |

**The fix list expected support for "at least the watching board". I expect support for the small guard.** But these 22 faults hardly contain what only a watching board sees. On the 16 machines of the big table a board was first in 10 of 16 runs with "wrong voltage that the program believes" ([against](../stopboards/against.md)). Add that fault and "one order repeated for ever" as a second list, printed separately and chosen before the run. The loop `for a in (0, 11)` in `report.py:153` plays only 22 faults, so change it to `range(0, len(layers.CASES), 11)`.


## 8. What stays unproven

- **Not checkable without running:** that the drive library accepts repeated "stop" orders in the joined joint. The interface maps "stop" to the maker's stopped mode (`adapters/moteus/adapter.cc:178`), but no joint test sends it today. The first test would show it.
- **Not checkable without running:** the count of planned stops above 25 mm, and whether a falling arm makes the motor model give up. `play.py:229` then says "not stopped" only if the hand had already moved 100 mm.
- **The labels will be odd.** In a relay stop, the table may name "health timer" or "drive watchdog" as first, although the computer ordered it. Outcomes and distances do not use the label.
- **The contact delay is a longer timer in the model.** Bounce, welding and a contact that closes again are left out. Contact times are maker's figures: 10 ms typical and 20 ms at most for one safety relay ([relay](../stopboards/relay.md), finding 4).
- **The guard is a paper idea.** Its start window, second timer, start button and own faults are not modelled. A hidden break in the guard or the relay is not in this comparison at all.
- **The guard resets a healthy drive when only its health wire breaks.** The watching board asks over the bus first and only pauses. That costs the motor's turn count.
- **A stop button is not covered.** With the plain relay, a button works only if it also breaks the coil wire. If the robot computer is dead, the relay has no planned stop. The drive's own permission limit must act.
- **Healthy work with the relay or the guard was never run,** so false stops are unknown. Add `--healthy 8` once the table is right.
- **Revision E and "stop".** Its study plays the row "both boards" too. Whether its simulated drive obeys a "stop" order was not checked.
- **[Repair 2](02-yardstick.md) also changes `Bay`.** Read together, the two fit: its `beside()` copies the bay with `self.whole`, and our `stop()` calls its new `go()`. Only a run shows it.
- **No number here says how real parts behave.** Brake, contact and drive are untested by us.

## Checked by a second reader

*2026-12-23, by reading the real code. Nothing was run. Every old text above was looked up in its file.*

**The repair is sound and removes the fault. One of its five tests would have failed on correct code, and one instruction would have broken every ordinary table. Both are corrected above.**

**What was wrong:**

1. **The switch-off time.** The page counted 256 control steps, 12.8 ms, and expected 73.1 ms. The driver already goes off after 192 steps, 9.6 ms at 20 kHz. So the first test now expects 69.9 to 70.3 ms. The study `studies/package/spec.py:45` gives the same 9.6 ms. *Code reading, high confidence.*
2. **`--first` for every table.** The option would have reached `make()`, which does not know it. It now exists only for the layer table.
3. **A missed clash with Repair 3.** Both change line 42 of `joint/host.py`. The merged line is given.
4. **A missed clash with win 15.** Both lengthen the argument list in `boards.py:44`. The merged ending is given.
5. **Two labels that would turn tests red.** The generated table may not be edited by hand, and a test looks for the old sentence on line 12.
6. **When the page test turns red:** at the change of `report.py`, not at the new table.
7. **Repair 1 edits lines 27 and 40** of `host.py`, not 40 and 41.
8. **One old text in `layers.py` stands there twice.** The order of the edits now settles it.

**What holds, traced by hand:**

- **All five tests fail today,** three of them only because a name is missing, as section 3 says.
- **The order reaches the drive.** `play.Bus` and `play.Board` pass unknown names on to the part inside, so `host.ask` and `board.link` work through them. A board without `link` counts as linked.
- **Repeated "stop" orders do not restart the 256 steps.** The counter is set only while the drive is controlling (`bldc_servo_control.h:1818-1822`).
- **The pulses really end.** "Stopped" is not among the healthy states of our wire patch (`joint/image/combined/joint.patch`, `kHealthy`).
- **The guard's limits fit:** up to 0.5 ms for the board's 0.5 ms tick, 0.1 ms for the stop wire and 0.25 ms for the trace make 0.85 ms, under the 1 ms allowed. This is the tightest limit of all five tests.
- **The three faults with an order are the only ones of the 22.** The 21 stored relay rows have no motor-off time, as the page says.
- **The other cards:** wins 7 and 14 change other parts of `host.py` and leave our texts standing. Win 5 adds a file and labels. Win 16 does not touch these files.
- **Nothing is hidden.** No limit was loosened. The shared yardstick makes the relay look worse, not better.

**What still needs a run:**

- All five tests, before and after, and the two planted bugs of section 3.
- Whether the drive library takes "stop" in the joined joint.
- The 133 relay rows without an order, digit for digit. The relay no longer tells the robot computer, so this is a claim from reading.
- The merged text of Repairs 1 to 4 together. Each was read against today's files, not against the others' finished result.
- Every count in section 7. I checked the sums for the fall and the 10 ms contact, not the 15 to 26, the 26 or the 1,232-row time.
