# Repair 13: the bench program's stop order, and a brake coil that stays on

**Repair both parts before any real drive is connected. The program part is one file, four small tests and nine planted bugs, all light. The circuit part is one timer chip that the program must keep feeding. The program part alone does not help against a frozen computer or a hung USB adapter.**

**A third gap was found while checking and is not repaired here: the program never sends our drive's 20 ms permission. With our setting switched on, the drive should refuse every motion order, damping included (section 7, first point).**

*2026-12-23, corrected by a second reader the same day. Proposal only. Code read and sums done by hand; nothing was run, built or changed. All numbers are hand sums, simulation or makers' data, as marked. This approves no bench test.*

Paths are under `independent/commercial/`; `hardware.py`, `kit.py`, `player.py` and `planted.py` are in `studies/benchday/`.

**Words.** *Coil:* the brake is held shut by springs; current in its coil opens it. *Stop order:* the message that switches the drive off. *Damping order:* the motor only resists motion. *Permission:* the 20 ms right to make torque that our own firmware patch asks for with every order. *Beat:* one short pulse that says "still alive". *Retriggerable timer:* its output stays on while beats arrive and drops a set time after the last one.

## 1. The fault

At the end of every step, `hardware.py:56` calls the brake switch first and sends the stop order second. An error in that brake call skips the stop order and loses the recording. The program also switches the coil only when its value changes (`hardware.py:48`). So a frozen computer leaves the brake open while the drive lets go after its 20 ms silence limit.

| Published sentence | Where | Today |
|---|---|---|
| "Past one, the program closes the brake, lets the motor damp for 60 ms and switches it off." | `docs/independent-commercial/topics/BENCHDAY.md:49` | Not true if the brake call fails. The damping also starts more softly than rehearsed (below) |
| "Saved after every step, also after one that breaks down" | `topics/BENCHDAY.md:59` | Not true if the final brake call, or the stop order itself, fails |

**A second fault sits in the same path.** `hardware.py:40` sends "not a number" for the drive's two ramp limits. The maker's code then uses the drive's stored limit (`vendor/moteus/fw/bldc_servo_control.h:283-292`). A negative number means "no limit", and the rehearsal sends −1 (`adapters/moteus/adapter.cc:176`, `direct`). From 6 rad/s at the joint, the speed target then needs:

- 6 ÷ 100 = 60 ms to reach zero with our setting of 100 rad/s²;
- 6 ÷ (50 × 6.283 ÷ 15) = 6 ÷ 20.9 = 287 ms with the maker's default of 50 turns/s² (`bldc_servo_structs.h:624`).

So most or all of the 60 ms is not full damping. The same limit also reshapes every planned stroke, not only the damping.

**The maker's USB link can wait for ever.** For the maker's own USB adapter, every message waits for the adapter's "OK" without a time limit (`vendor/moteus/lib/python/moteus/fdcanusb_device.py:447-481`). A hung adapter therefore stops the whole program inside `send`. So after a failed or interrupted message the brake call must come before any new message.

**Copies.** The pattern exists once, in `hardware.py`. `planted.py:50` quotes the old text and must change with it. `rig.py` (the rehearsal) has its own loop and no brake call that can fail. `studies/firstjoint/record.py:117-121` already guards its stop, and that test has no motor. Callers of `Drive`: `hardware.session` and `tests/test_benchday.py:184, 198, 219`; line 222 calls `session`.

## 2. The tests to write first

Put all of this into `tests/test_benchday.py`, class `Judging`, after `test_the_whole_way_through_the_makers_messages`. That class is one of the three that `planted.py` runs.

```python
    def bench(self, fail=0, freeze_at=0, cut=0, frames=None):
        """hardware.Drive against a made-up drive that always answers. fail: how many calls of coil(False) raise. freeze_at: the sensor call in which the whole program stands still for 0.5 s. cut: from this message on, each one hangs for 0.1 s and then raises. -> (result or the error, messages that went out, coil calls as (time, on, messages tried before it), Drive)"""
        import struct; from independent.commercial.openstack.interface.core import Frame
        class Wire:
            def __init__(self): self.t = 0.; self.n = 0; self.out = []; self.box = []
            def now(self): return self.t
            def wait_until(self, t): self.t = max(self.t, t)
            def send(self, f):
                self.n += 1
                if cut and self.n >= cut: self.t += .1; raise OSError('adapter gone')
                self.out += f; self.box = [Frame('canfd', b'\x21\x00\x0a\x2f\x01' + struct.pack('<3f', 0., 0., 0.) + b'\x2e\x04' + struct.pack('<2f', 0., 0.) + b'\x2d\x07' + struct.pack('<f', 0.) + b'\x2d\x0d' + struct.pack('<f', 24.) + b'\x22\x0e\x19\x00', 0x100)]
            def poll(self): b, self.box = self.box, []; return [(self.t, f) for f in b]
        w, calls, k, off = Wire(), [], [0], [0]
        def coil(on):
            calls.append((w.t, on, w.n))
            if not on:
                off[0] += 1
                if off[0] <= fail: raise OSError('relay unplugged')
        def sensors():
            k[0] += 1
            if k[0] == freeze_at: w.t += .5
            return -1.57, k[0] * 1e-3, .2 + 1e-6 * (k[0] % 7), k[0] * 1e-3
        try: d = hardware.Drive(w, coil, sensors)
        except Exception as e: self.skipTest(f'maker library: {e}')
        try: r = d.play(np.vstack([steps.rest(50), steps.still(30)]) if frames is None else frames, dict(turn=1e9, speed=1e9, joint=1e9), (0., 0.))
        except OSError as e: r = e
        return r, w.out, calls, d

    def test_a_dead_brake_switch_does_not_cost_the_stop(self):
        """50 orders with the brake open, then coil(False) raises. Once: 50 orders + 1 + 60 damping + 1 stop = 112. Always: 50 + 2 + 3000 + 1 = 3053, and the result says that the brake may be open. The 50 rows come back both times. In a read-only step the drive was never on: one stop and no damping."""
        from independent.commercial.openstack.interface.drive import pad
        for fail, frames, sent, damped, rows, warns in ((1, None, 112, 61, 50, False), (10**9, None, 3053, 3002, 50, True), (1, steps.still(20), 1, 0, 0, False)):
            with self.subTest(fail=fail, rows=rows):
                r, out, _, d = self.bench(fail, frames=frames); self.assertIsInstance(r, dict, 'the error came out of play(): no stop order, no recording')
                damp = pad(d.order([math.nan, 0., 0., 0., 1., 1.5, 10, 0], 0.).data)
                self.assertEqual((len(out), sum(f.data == damp for f in out), len(r['rows'])), (sent, damped, rows)); self.assertEqual(out[-1].data[:3], b'\x01\x00\x00'); self.assertEqual('BRAKE MAY BE OPEN' in r['why'], warns); self.assertTrue(r['why'].startswith('broke down: OSError'))

    def test_a_dead_adapter_does_not_delay_the_brake(self):
        """Message 30 hangs and fails, and so does every later one. The brake is closed before another message is tried, the 29 rows come back, and after one slow damping order only the stop is tried: 32 tries."""
        r, out, calls, d = self.bench(cut=30); self.assertIsInstance(r, dict, 'the error came out of play(): no recording')
        self.assertEqual(next(n for _, on, n in calls if not on), 30); self.assertEqual((len(out), len(r['rows']), d.link.n), (29, 29, 32)); self.assertEqual(r['why'], 'broke down: OSError; damping failed: OSError; stop order failed: OSError')

    def test_a_frozen_program_stops_feeding_the_brake(self):
        """coil(True) is a beat: once a millisecond. The program stands still in its 25th millisecond, for 0.5 s. 25 beats, none after the freeze, and the step ends: 25 orders + 1 + 60 damping + 1 stop = 87 messages."""
        r, out, calls, _ = self.bench(freeze_at=25, frames=steps.rest(50)); beats = [t for t, on, _ in calls if on]
        self.assertEqual((len(beats), len(out), r['why']), (25, 87, 'broke down: TimeoutError')); self.assertLess(max(np.diff(beats)), 1.5e-3); self.assertLess(beats[-1], .025); self.assertIs(calls[-1][1], False)

    def test_no_ramp_limit_as_rehearsed(self):
        """-1 for both limits, as adapters/moteus/adapter.cc does. Not a number would mean: the drive's own setting."""
        import struct
        try: d = hardware.Drive(None, None, None)
        except Exception as e: self.skipTest(f'maker library: {e}')
        x = d.order([math.nan, 0., 0., 0., 1., 1.5, 10, 0], 0.).data; self.assertIn(struct.pack('<2f', -1., -1.), x); self.assertNotIn(struct.pack('<2f', math.nan, math.nan), x)
```

That is four test functions. The first one holds three cases.

**What they must show, by hand**

| Case | Today | After the repair |
|---|---|---|
| Brake call fails once | 51 messages (50 + stop), **0 damping orders**, 50 rows: test fails | 112 messages, 61 damping, last one a stop, 50 rows |
| Brake call always fails | The error leaves `play`: **50 messages, no stop, 0 rows**: test fails | 3,053 messages, 3,002 damping, last one a stop, 50 rows, warning |
| Read-only step, brake call fails once | The error leaves `play` after 20 stop orders: test fails | 1 message, a stop. No damping, no rows |
| Adapter dead from message 30 | Brake closes first, as it should, but the stop's own error leaves `play`: 0 rows: test fails | Brake first, 29 rows, 32 tries |
| Program frozen for 0.5 s | **1** coil call "on", 51 messages, no reason given: test fails | 25 beats, then 87 messages and `TimeoutError` |
| Ramp limits | two "not a number": test fails | −1 and −1 |

- **Today, once:** the first error is caught at line 54, and the second brake call in line 56 works. So a test that only asks for "a stop" would pass today.
- **Today, read-only:** the coil value never changes, so the only brake call is the last one, and it raises.
- **Rows:** one per order that was answered, so 50. The 51st pass breaks before it reads.

## 3. The repair

### Program, `hardware.py`

Each old text below was found exactly once in today's file.

**a.** Line 40. Old:

```python
velocity_limit=math.nan, accel_limit=math.nan, watchdog_timeout
```

New:

```python
velocity_limit=-1., accel_limit=-1., watchdog_timeout
```

**b.** Line 16. Old:

```python
TAU = math.tau; SENTENCE
```

New:

```python
TAU = math.tau; DAMP = [math.nan, 0., 0., 0., 1., 1.5, 10, 0]; SENTENCE
```

**c.** Lines 45 to 49. Old:

```python
seen = (None,) * 4; on = False; broke = None
        try:
            while (f := p.next(new, *seen)) is not None:
                if bool(f[7]) != on: on = bool(f[7]); self.coil(on)
                if f[MODE] != SAY_NOTHING: self.link.send([Frame('canfd', pad(self.order(f, zero[0]).data), self.id | 0x8000, True, self.port)])
```

New:

```python
seen = (None,) * 4; on = live = False; sent = True; was = t0; broke = None; send = lambda c: self.link.send([Frame('canfd', pad(c.data), self.id | 0x8000, True, self.port)])
        try:
            while (f := p.next(new, *seen)) is not None:
                if (t := self.link.now()) - was > self.dog: raise TimeoutError('this program stood still longer than the drive waits')      # the drive has let go by now: do not open the brake again
                was = t; on = bool(f[7]); self.coil(on)      # every millisecond: a timer behind coil() closes the brake when these calls end
                if f[MODE] != SAY_NOTHING: live = f[MODE] != 0; sent = False; send(self.order(f, zero[0])); sent = True
```

**d.** Lines 54 to 57. Old:

```python
        except (Exception, KeyboardInterrupt) as e: broke = f'broke down: {type(e).__name__}'      # what was recorded until then is kept
        finally:
            self.coil(False); self.link.send([Frame('canfd', pad(self.c.make_stop(query=True).data), self.id | 0x8000, True, self.port)])      # whatever happened: brake closed, drive off
        return dict(rows=rows, why=broke or p.why)
```

New:

```python
        except (Exception, KeyboardInterrupt) as e: broke = f'broke down: {type(e).__name__}'      # what was recorded until then is kept
        finally: bad = self.shut(send, broke is not None, live, sent)
        return dict(rows=rows, why=(broke or p.why or 'the step did not end cleanly') + bad if bad else broke or p.why)

    def shut(self, send, hurt, live, sent):
        """The end of every step: brake closed, drive off. Each action is guarded on its own, so that one failure cannot cost the next. hurt: the step broke down; live: the last order was no stop; sent: the last message went out. -> '' or what failed.
        With a closed brake the motor damps for 60 ms, as in player.py. If the brake call failed it damps for 3 s: by hand a damped arm sinks from 70 to about 3 degrees in that time, if the drive still obeys."""
        bad = {}
        def safe(name, f, *a):
            try: f(*a); return True
            except (Exception, KeyboardInterrupt) as e: bad[name] = type(e).__name__; return False
        damp = lambda: safe('damping', lambda: send(self.order(DAMP, 0.)))
        for _ in range(2):
            if live and sent and (hurt or bad): damp()               # before each brake call, which may be slow. Not after a failed message: a hung adapter would keep the brake waiting
            if closed := safe('brake switch', self.coil, False): break
        if live and (hurt or bad):
            for _ in range(60 if closed else 3000):
                t = self.link.now(); damp()
                if self.link.now() - t > self.dog: break             # the adapter hangs: the drive has let go by now
                safe('clock', lambda: self.link.wait_until(t + 1e-3)); safe('answers', self.link.poll)
        safe('stop order', lambda: send(self.c.make_stop(query=True)))
        return '' if closed and not bad else ('' if closed else '; THE BRAKE MAY BE OPEN, stay out of reach') + ''.join(f'; {n} failed: {e}' for n, e in bad.items())
```

**e.** Line 8, the comment. Old:

```text
`coil(on)`, which throws the relay of the brake coil,
```

New:

```text
`coil(on)`, called every millisecond: coil(True) keeps the brake open for about the next 20 ms only, through a timer that drops by itself, coil(False) closes it at once. It must return or raise within 10 ms, and no thread may call it,
```

**Why these choices**

- **3 s of damping.** Our drive setting gives 0.069 N·m per rad/s at the motor, from 1.4 × √(1.778 × 0.308 ÷ 225) (`joint/outside/data.py:21, 31`). At the joint that is 0.0691 × 225 = 15.5 N·m per rad/s. The arm sinks at 17.28 ÷ 15.5 = 1.11 per second × sin(angle). From 1.22 rad: tan(q/2) = 0.700 × e^(−3.34) = 0.0249, so q = 0.050 rad = 2.9°. Fastest: 1.05 rad/s, or 0.42 m/s at the hand. The motor needs 17.28 × 0.94 ÷ 15 = 1.08 N·m, below the order's 1.5. Friction is left out; it makes the arm slower.
- **No damping when the drive was already off.** The read-only step must stay without torque.
- **A damping order before each of the two brake calls.** Two slow calls of 10 ms each would otherwise use up the drive's 20 ms.
- **20 ms for the freeze check.** After that the drive has let go anyway, so ending the step costs nothing. The check stands before the brake call and covers a whole pass, wherever the program stood still.

### Planted bugs, `planted.py`

`planted.py` puts one bug at a time into a copy and checks that a test notices. It stops if it cannot find its text. Old, line 50:

```python
     ('hardware.py', "self.coil(False);", "")]
```

New:

```python
     ('hardware.py', "safe('brake switch', self.coil, False)", "True"),
     ('hardware.py', "except (Exception, KeyboardInterrupt) as e: bad[name]", "except ZeroDivisionError as e: bad[name]"),
     ('hardware.py', "range(60 if closed else 3000)", "range(0)"),
     ('hardware.py', "velocity_limit=-1., accel_limit=-1.", "velocity_limit=math.nan, accel_limit=math.nan"),
     ('hardware.py', "on = bool(f[7]); self.coil(on)", "old = on; on = bool(f[7]); on == old or self.coil(on)"),
     ('hardware.py', "> self.dog: raise", "> 9e9: raise"),
     ('hardware.py', "> self.dog: break", "> 9e9: break"),
     ('hardware.py', "if live and sent and", "if live and"),
     ('hardware.py', "if live and (hurt or bad):", "if hurt or bad:")]
```

That makes 41 − 1 + 9 = 49 planted bugs. By hand each one breaks at least one new test:

| Planted bug | Noticed by |
|---|---|
| 1, brake call gone | "always fails": 112 messages instead of 3,053 |
| 2, guard gone | "always fails": the error leaves `play` |
| 3, no damping | "fails once": 52 messages |
| 4, ramp limits | the ramp test |
| 5, no beats | freeze test: 1 beat |
| 6, no freeze check | freeze test: 50 beats |
| 7, hung adapter not noticed | adapter test: 91 tries |
| 8, message before the brake | adapter test: 31 tries before the brake |
| 9, damping with the drive off | read-only case: 61 messages |

### Circuit: one timer between the program and the brake switch

```text
USB-serial adapter, 3.3 V        SN74LVC1G123 at 3.3 V
  TX  --------+----------------- B (pin 2)       Rext/Cext (7) -- 200 k -- 3.3 V
              100 k to ground                    Cext (6) -- 0.1 uF, 5 % -- pin 7
  RTS --------+----------------- CLR (pin 3)     Q (5) --> logic input of the brake switch
              100 k to ground    A (pin 1), GND (4) to ground     VCC (8) 3.3 V, 0.1 uF
```

- **`coil(True)`** releases CLR and sends one byte. Each byte 0x00 gives one rising edge on TX. **`coil(False)`** pulls CLR low and sends nothing. Touch RTS only when the value changes, because the program now calls `coil` every millisecond.
- **Why it drops by itself:** the timer restarts only on an edge. A line stuck high, stuck low or unplugged gives none. CLR low forces the output low (TI SCES586E, table 4-1 and table 7-1, p. 13).
- **Hold time.** With 0.1 µF and 10 kΩ the maker states 1.0 to 1.1 ms (switching table, 3.3 V), so 1.0 to 1.1 × R × C. With 200 kΩ: 20 to 22 ms. The maker tests only 10 kΩ; 200 kΩ appears in his typical curves. So we allow ±25 % around 21 ms, as [STOPBOARD](../../topics/STOPBOARD.md) does: **15.8 to 26.3 ms.**
- **One stray pulse is harmless by hand.** Releasing CLR while TX rests high starts one pulse by itself (table 7-1). It lasts 26 ms at most, and the brake needs about 70 ms to open (mayr B.8981.EN p. 18).
- **Why the CLR wire is needed:** without it every normal closing would come about 20 ms late, and the kit's brake mark ends at 30.2 ms. A good brake would be called slow.
- **The output must drive the electronic brake switch, on the side where the 68 V clamp still sees the coil.** The switch inputs in our parts list accept 3.3 V: TPS1H200A-Q1 needs 1.8 V (TI SLVSEE0E p. 6), UCC27517 2.4 V (`topics/STOPBOARD.md:318`). A relay contact would add 10 to 20 ms ([relay](../stopboards/relay.md)).
- **This is not the whole coil circuit.** The 24 V push of 200 ms, the 8 V hold and the clamp are item 3 of [the page corrections](../pages/BENCHDAY.md).
- **The bought mayr module is a poor fit for the brake-timing step.** Its opening push is 0.45 s ± 20 %, or 0.36 to 0.54 s (B.0181002.EN p. 4). The step `tap` closes about 300 + 139 + 66 = 505 ms after opening (by hand from `steps.py`, `path` and `close`). It can close during the push, where our simulated brake needs 33 to 64 ms instead of 24 to 32 (`topics/STOPBOARD.md:192`).

**Test of the circuit, first on paper, then as a hardware card.** Coil and timer only, no motor, no arm. Needs the owner's yes.

| Action | Coil switch without the timer, by hand | With the timer, by hand |
|---|---|---|
| Pause the program while the coil is on | Stays on until somebody acts | Q low 15.8–26.3 ms after the last beat; coil current gone about 8 ms later |
| Pull the USB plug | Depends on the relay board | Same, or sooner: the timer loses its supply |
| `coil(False)` | At once | At once |
| TX held high, then held low | – | Same as a pause |

## 4. Stored results, hashes, predictions and other cards

| Item | Effect | What to do |
|---|---|---|
| `results/frozen.json`, rules | **None.** `hardware.py`, `planted.py` and the tests are not among the 11 frozen files (`score.py:54`) | Leave. Do not touch `player.py`, `kit.py`, `steps.py` |
| `results/confirmation.json` (140 machines) and `development-5201.json` | Their `files` lists hold the old checksum of `hardware.py` (31d6806596d58606). No test compares it; `test_the_joint_was_final` reads only `joint/` | Leave. They record what stood there on that day. The rehearsal never loads `hardware.py`, so no count changes |
| `results/planted.json` (41, none missed) | **Retired** | Rerun `planted.py`. Never edit it by hand |
| `topics/BENCHDAY.md:252`, "41 planted bugs, all noticed" | A test compares it with `planted.json` | Change to 49 after the rerun, and only if none was missed |
| Locked prediction `joint/predictions/first-heavy-joint.json` | None. Step 9 is refused on hardware (`hardware.py:59`) | Leave |

**No check gets weaker.** By reading, the old test of the real-drive link still holds: 40 orders and a stop are still 41 messages, because a clean end sends no damping.

**The other cards** (in `library/guide/apply/`). None edits `hardware.py`, `planted.py` or `test_benchday.py`.

| Card | Clash? |
|---|---|
| 5, impossible arms | Not in the text. But it says that our arm of 0.18 kg·m² is not a weight in the hand. Section 6 now gives both arms |
| 7, 14 and 15 | None. They change `joint/` and its robot computer, not this link |
| 13, cable holders | Inserts a bullet above `BENCHDAY.md:49`. Both fit; find the line by its text |
| 16, only new orders | It drops an order without a number once it has seen one. This link sends none, so it changes nothing by itself. Repair the missing permission (section 7) together with that card, because both use the same register |

**Page text, only after the tests pass.** `topics/BENCHDAY.md:49`, old: `lets the motor damp for 60 ms and switches it off.` New: `lets the motor damp for 60 ms and switches it off. If the brake switch does not answer, it damps for 3 s, sends the stop order anyway and says that the brake may be open. A frozen computer or a hung USB adapter is caught only by a timer in the coil's circuit, which is not built.` This replaces item 5 of the [page corrections](../pages/BENCHDAY.md); apply only one of the two. In item 23 there, the sentence about a lost step then goes too.

## 5. What to rerun

| Run | Load | Estimate |
|---|---|---|
| New tests on today's code: must fail as in the table | light | a few seconds |
| `test_benchday.py`, whole | light | seconds. Stored basis: `planted.py` says "about a minute" for 42 passes of three test classes, so about 1.4 s a pass |
| `planted.py`, 50 passes | light | 50 × 1.4 = 70 s, plus the new tests' 3,300 messages a pass, whose time is unknown. Set `RTIMEOUT=300`: the default limit of `bin/light` is 120 s |
| `test_documents.py` after the page edit | light | no stored time found |
| The 140 hidden machines | none | not needed |

## 6. Expected result, and what would change our advice

- **Expected:** the six "after" rows in section 2, 49 of 49 planted bugs noticed, every published count unchanged. The advice to buy does not move.
- **Frozen computer, arm raised, by hand.** The drive lets go at 20 ms. The brake grips at the latest 26.3 + 32 = 58 ms after the last beat. The arm is free for 38 ms. Brake 4 N·m, 60 at the joint. All distances at the hand, 0.4 m out:

| | Model arm, 0.308 kg·m² with the motor | The same weight in the hand, 0.83 kg·m² with the motor |
|---|---|---|
| Free fall | 17.28 ÷ 0.308 = 56 rad/s² | 17.28 ÷ 0.83 = 21 rad/s² |
| From rest, before the brake grips | ½ × 56 × 0.038² = 0.040 rad, **16 mm** | 0.015 rad, **6 mm** |
| From 6 rad/s downwards, before it grips | 0.228 + 0.040 = 0.27 rad, 107 mm | 0.228 + 0.015 = 0.243 rad, 97 mm |
| Then braking | (60 − 17.28) ÷ 0.308 = 139 rad/s², from 8.1 rad/s: 95 mm | 51 rad/s², from 6.8 rad/s: 0.45 rad, 179 mm |
| **Sum from 6 rad/s** | **about 200 mm** | **about 280 mm** |

  - The right column is the arm that [card 5](../guide/apply/win-05.md) calls real: 0.70 kg·m² without the motor. Use its larger sum.
  - Without the timer the arm swings through: 11 J, up to 3.4 m/s for the model arm (`topics/BENCHDAY.md:43`), about 2.1 m/s for the right one.
- **Would change the design:** a healthy bench computer that pauses longer than 15.8 ms. Then a small microcontroller must play the steps, not a longer timer: each extra 10 ms costs about 44 mm at 6 rad/s for the model arm ([count](../bench/SECOND.md), row 8).
- **Would change the program part:** a real brake switch call that takes more than 20 ms to fail. Then the drive has let go before the next damping order, and only the circuit helps.

**Experiment card.** *Question:* how long are the pauses of the bench computer? *Why:* it sets the timer. *Method:* the program's loop with a made-up link and the wall clock, 10 minutes at 1 ms, longest pause noted. *By hand:* no basis for a number; the need is under 15.8 ms. *Changes our minds:* one pause above it. *Load:* light, but only on a quiet computer. *Priority:* 1, before the timer is built.

## 7. What stays open or unproven

- **The program never sends the permission. Repair this before any powered step.**
  - *Evidence, by code reading, high confidence:* our settings switch the rule on (`joint/image/settings.py:12`). Only register 0x180 grants it (`studies/image/patches/0003-reflex.patch`, `Arm`). No file in `studies/benchday/` writes that register.
  - *Effect:* the drive should report error 67 at the first motion order, and step 1 fails. That is safe, but no step can pass and no damping works.
  - *Without our patch or its setting:* the silence test ends in the maker's timeout mode, 11. The kit accepts only 0 or 1 there (`kit.py:87`), so it calls the drive deaf.
  - *Why no test saw it:* the made-up drive in `test_benchday.py` answers without asking for a permission, and the rehearsal gets it from the joint model.
  - *It is not one line.* An order is 61 bytes long by my count, and the permission needs 7 more: 68, above the 64 of one CAN FD message. Sending the two ramp limits as one byte each saves 4, so it would just fit. The ramp test above would then need the new byte pattern.
- **None of this code was run.** The message counts, the byte patterns and the planted texts were checked by reading only. So was the claim that all old tests still pass.
- **Whether a real drive takes damping orders after a failure.** If it has already reported a fault, it ignores them until a stop order arrives. The program does not switch a faulted drive on again; with an open brake the arm then falls.
- **Damping needs a loaded drive setting.** The 3 s assume ours. The kit does not check it.
- **A hung USB adapter raises no error.** The program then waits inside `send` until somebody presses Ctrl-C. After that the brake call comes first, but the damping try and the stop order may each hang and need another Ctrl-C. Only the timer closes the brake without a person.
- **A second Ctrl-C between two guarded actions** can still leave `shut` early. The timer covers the brake.
- **The very first message** may be slow while the maker's library starts its reader. If it takes over 20 ms, the first step ends with `TimeoutError` for no good reason. Nobody measured it.
- **A brake switch that reports success and stays on.** Neither part sees it: a shorted transistor or a timer output stuck high keeps the brake open. Only a second switch, or a coil current reading at every start, finds it.
- **The adapter.** Its idle levels, the direction of RTS and how many bytes it can still send after a freeze were not looked up: unverified.
- **After a step fails with "THE BRAKE MAY BE OPEN",** `kit.py` lets the same step be asked for again. Closing that needs a frozen file, so it belongs in the next batch with new hidden machines.
- **The reaction to a silent computer** still rests on our unproven 20 ms patch in the drive.

## Checked by a second reader

*2026-12-23. I opened `hardware.py`, `planted.py`, `player.py`, `kit.py`, `steps.py`, `rig.py`, the tests, the maker's Python library and firmware, our patches, the timer sheet and the cards. By reading only.*

**Right in the first version:** every old text exists, and once. The first tests do fail today, for the reasons given. The timer's pins, table and hold time match the maker's sheet.

**Wrong or missing, now corrected:**

1. **The repair could delay the brake.** It sent a damping order before the brake call after every error. With a hung adapter that message never returns, and today's code closes the brake first. Now the brake comes first after a failed message, and a new test holds it.
2. **Two brake calls in a row could use up the drive's 20 ms.** Each now has a damping order before it, so "always fails" is 3,053 messages, not 3,052.
3. **A brake call that failed once at a clean end** was followed by the stop order at once, without damping. It now damps for 60 ms if the drive was on.
4. **The freeze check missed a pause between two passes.** The brake would have been opened once more. It now stands before the brake call.
5. **"The read-only step stays without torque" had no test.** It has one now, and a planted bug.
6. **The stopping distance used the model arm only.** With the weight really in the hand it is about 280 mm, not 200.
7. **A second stored result** also holds the old checksum.
8. **The missing permission** was not noticed. It blocks more than this repair does.

**Does the repair hide the fault?** No. Every failed action is named in the result, and any name in it stops the day. The freeze itself is only reported afterwards; the timer is the real cure.

**Still needs a run:** the new tests on today's code and on the repaired code, the whole of `test_benchday.py`, the 49 planted bugs, and the pause measurement. The Ctrl-C behaviour with a hung adapter needs its own small test against the maker's library.
