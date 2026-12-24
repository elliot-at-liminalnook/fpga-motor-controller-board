# Repair 17: the bench program never gives the drive its 20 ms permission

**Apply it directly after [repair 13](13-bench-program.md), in the same file. Four short edits put the permission in front of every motion order. The message grows from 61 to 62 bytes, and one CAN FD message holds 64.**

*2026-12-23, corrected by a second reader the same day. Proposal only. Code read and sums done by hand; nothing was run, built or changed. It approves no bench test.*

Paths are under `independent/commercial/`. `hardware.py`, `kit.py`, `player.py`, `steps.py`, `rig.py` and `planted.py` are in `studies/benchday/`.

**Words.** *Permission:* the right to make torque for 20 ms, which our own firmware patch wants with every order. *Order number:* a count sent with it. *Register:* a numbered value in the drive; ours is 0x180. *Maker's time limit:* the drive's built-in limit on silence, register 0x027. *Ramp limits:* the largest speed and acceleration the drive uses to shape a path.

## 1. The fault

`hardware.py` sends motion orders and never writes register 0x180. A drive with our setting should therefore report error 67 as soon as its short start-up calibration ends. So step 1 of the bench day fails, and no damping order works either.

This is safe, but no step that makes torque can pass.

| Fact | Where | Evidence |
|---|---|---|
| Our settings demand the permission | `joint/image/settings.py`, `PERMISSION` | code reading, high |
| Only a write to 0x180 grants it | `joint/image/combined/joint.patch:1250`; `studies/image/patches/0003-reflex.patch`, `Arm` | code reading, high |
| Without it, a mode that controls current ends in error 67 until a stop order | `studies/patchreview/patches/0102-permission-latch.patch`, `ended` | code reading, high |
| The program never writes it | `hardware.py:37-40`, `order` | code reading, high |
| The rehearsal hides it: the joint model adds the permission itself | `joint/image/build.py:65` | code reading, high |
| The test's made-up drives never ask for it | `tests/test_benchday.py:187-228` | code reading, high |

### Every sender

| Sender | Permission today | This repair |
|---|---|---|
| `hardware.py`, `Drive.order`: every planned order, and the damping orders of `player.py` and of repair 13 | none | **repaired** |
| `joint/image/chip.py`, `position` | yes, 7 bytes in front | the pattern copied here |
| `joint/image/level1.py`, through `build.py:65`; used by `rig.py` | yes | nothing |
| `openstack/interface/drive.py`, `_encode`; used by `interface/bot.py` and `openstack/fast` | **none** | **not repaired.** It has another message and needs its own byte count and test |
| Typed commands such as `d pos` | **none**; the console has no permission (`joint/image/timing.py:5-6`) | not repairable here. With our setting such a motion is refused too, also when the maker's set-up tool types it (section 7) |
| `studies/firstjoint/record.py` | sends no motion | nothing |
| `openstack/twin/gates.py:33`, `studies/brushed/onejoint/moteus_drive.py:61`, `studies/fleet/frames.py:35` | none | nothing now: simulated drives without our setting, or byte counting only. The second is an older copy of `interface/drive.py`; do not use it on a drive with our setting |

## 2. Two limits that end together, and the byte count

The program sets the maker's time limit to 20 ms, the same as the permission. The kit accepts mode 0 or 1 after the silence test. It calls mode 11, the maker's time-out, a deaf drive (`kit.py:87`).

- **In a tie the permission wins.** In each control step our check comes before the maker's (`bldc_servo_control.h:1805-1808` with patch 0102).
- **Today's number format may break the tie the other way.** The drive works out the permission as 20 × 0.001, in its 32-bit numbers 0.0200000014. The time limit arrives as 0.0199999996. So the permission might end one control step later. By hand I cannot settle whether it does.
- **With our joint settings that would do no harm.** The drive would show mode 11 for one control step, 50 µs. In the next step our check also covers mode 11 and turns it into error 67, if the time-out action `servo.timeout_mode` is 10 or 12 (`bldc_servo_control.h:522-524`, `current_control`). Ours is 10 (`joint/outside/data.py:34`), the maker's default is 12 (`bldc_servo_structs.h:654`). The kit asks again 6 ms after the limit, so it would see error 67.
- **With action 0 or 15 mode 11 would stay,** and the kit would call a good drive deaf.
- **Sent as a 2-byte number, the time limit is also 20 × 0.001 in the drive** (`moteus_controller.cc:219`, `ReadTime`). Then both start equal and lose one step length in every control step. The permission is written first, so it ends first or in the same step.
- **The rehearsal could not show this.** There the maker's limit is 50 ms (`joint/outside/data.py:33`).

So the short format is needed for the bytes. The clean tie is a small extra. Confidence medium: read, not run.

### The byte count

| Part | Today | After |
|---|---:|---:|
| Permission: 1 type + 2 register + 4 value | 0 | 7 |
| Mode | 3 | 3 |
| Position, speed, torque, two scales, largest torque: 3 + 6 × 4 | 27 | 27 |
| Time limit and two ramp limits: 2 + 3 × 4, then 2 + 3 × 2 | 14 | 8 |
| Memory limit (`ilimit_scale`) | 6 | 6 |
| Questions | 11 | 11 |
| **Sum** | **61** | **62** |

- Both travel as 64 bytes, so the time on the wire does not change.
- Without the short format it would be 68. `pad` then finds no length and raises an error.
- The short values are exact: 0.02 ÷ 0.001 = 20; −1 ÷ 0.00025 = −4000; −1 ÷ 0.001 = −1000 (scales: `vendor/moteus/lib/python/moteus/protocol.py:204-208, 229-230`).
- "Not a number" becomes −32768, and the drive turns that back into "not a number" (`moteus_controller.cc`, `ValueScaler`). So this repair alone does not change the ramp limits. Repair 13 does.

**One message, not two.** With a separate message, one of the two could be lost alone. Our compiled joint tests also use one message, permission first.

## 3. The tests to write first

Add both to `tests/test_benchday.py`, class `Judging`, after `test_from_a_made_up_drive_to_a_printed_verdict`.

```python
    def test_a_motion_order_carries_its_permission(self):
        """By hand: 09 = one 4-byte whole number, 80 03 = register 0x180, then 20 ms and the order number, low byte first. 7 + 3 + 27 + 8 + 6 + 11 = 62 bytes. The maker's time limit goes as a 2-byte number, 20 x 0.001 s: with 4 bytes the message would not fit. A stop needs no permission. After 65535 the count goes on at 1."""
        import struct
        try: d = hardware.Drive(None, None, None)
        except Exception as e: self.skipTest(f'maker library: {e}')
        go = lambda: d.order([10., math.tau, .5, 1., 1., 2., 10, 1], 0.).data; x = go()
        self.assertEqual(x[:10], b'\x09\x80\x03\x14\x00\x01\x00\x01\x00\x0a'); self.assertEqual(len(x), 62); self.assertIn(b'\x07\x27\x14\x00', x)
        self.assertEqual(d.order([math.nan, 0., 0., 0., 0., 0., 0, 0], 0.).data[:3], b'\x01\x00\x00')
        d.number = 65534; self.assertEqual([struct.unpack('<I', go()[3:7])[0] >> 16 for _ in range(3)], [65535, 1, 2])

    def test_a_drive_that_wants_permission(self):
        """A made-up drive with our rule: no torque without a live permission, and error 67 stays until a stop order. Steps 0 to 2 must pass. Orders by hand: winding 40 + 12 x 40 + 20 = 540. Silence 60, 1 after the pause, then 60 damping orders because of the error it is meant to cause: 121. Numbers 1 to 661, none twice."""
        import struct; from independent.commercial.openstack.interface.core import Frame
        try: m = hardware.Drive(None, None, None).m
        except Exception as e: self.skipTest(f'maker library: {e}')
        class Strict:
            def __init__(self): self.t = 0.; self.box = []; self.end = -1.; self.mode = self.fault = 0; self.numbers = []
            def now(self): return self.t
            def wait_until(self, t): self.t = t
            def poll(self): b, self.box = self.box, []; return [(self.t, f) for f in b]
            def send(self, f):
                v = {s.register: s.value for s in m.parse_frame(f[0].data) if s.type is m.SubframeType.WRITE}
                if self.mode == 10 and self.t >= self.end: self.mode, self.fault = 1, 67
                if 0x180 in v: self.end = self.t + (v[0x180] & 0xffff) * 1e-3; self.numbers.append(v[0x180] >> 16 & 0xffff)
                if v[0] == 0: self.mode = self.fault = 0
                elif not self.fault: self.mode, self.fault = (10, 0) if self.t < self.end else (1, 67)
                self.box = [Frame('canfd', b'\x21\x00' + bytes([self.mode]) + b'\x2f\x01' + struct.pack('<3f', 0., 0., 0.) + b'\x2e\x04' + struct.pack('<2f', 0., 0.) + b'\x2d\x07' + struct.pack('<f', 1.) + b'\x2d\x0d' + struct.pack('<f', 24.) + b'\x22\x0e\x19' + bytes([self.fault]), 0x100)]
        k = [0]
        def sensors(): k[0] += 1; return -1.5708, k[0] * 1e-3, .01 * (k[0] % 7), k[0] * 1e-3
        w = Strict(); s = hardware.session(w, lambda on: None, sensors, ARM, None); s.yes = lambda st: True
        for x in ('look', 'winding', 'silence'): s.do(x)
        self.assertEqual([s.why[x] for x in ('look', 'winding', 'silence')], [None] * 3); self.assertEqual(w.numbers, list(range(1, 662)))
```

**What they must show, by hand**

| Check | Today | After |
|---|---|---|
| First bytes of a motion order | `01 00 0a`: fails | `09 80 03 14 00 01 00 01 00 0a` |
| Length | 61 | 62 |
| Steps look, winding, silence | none; `fault`; `not done: winding did not pass`: fails | none, none, none |
| Order numbers seen | none | 1 to 661 |

- **Why silence passes:** the pause leaves 26 ms between two orders. That is over 20, so the first answer after it is mode 1 with error 67. The kit wants exactly that.
- **What these tests do not show:** the made-up drive follows my reading of our patch. It is not the patch.

## 4. The repair

Each old text was found exactly once in today's files. None of them overlaps with an old text of repair 13.

### `hardware.py`

**a.** Line 12. Old: `import math, sys` New: `import math, struct, sys`

**b.** Line 7, the description. Old:

```text
voltage and fault (0x000 to 0x00f, vendor/moteus/docs/protocol/registers.md).
```

New:

```text
voltage and fault (0x000 to 0x00f, vendor/moteus/docs/protocol/registers.md). One register is ours: 0x180, the 20 ms permission in front of every motion order (joint/image/settings.py).
```

**c.** Line 35. Old:

```python
self.c = m.Controller(id=id, query_resolution=r); self.link,
```

New:

```python
p = m.PositionResolution(); p.watchdog_timeout = p.velocity_limit = p.accel_limit = m.INT16; self.number = 0; self.c = m.Controller(id=id, query_resolution=r, position_resolution=p); self.link,
```

**d.** Line 40, two places. Old, at the start:

```python
return self.c.make_position(position=
```

New:

```python
x = self.c.make_position(position=
```

Old, at the end:

```python
query=True)      # no memory in the loop, no reshaping of the path by the drive
```

New:

```python
query=True)      # no memory in the loop, no reshaping of the path by the drive
        self.number = self.number % 0xffff + 1; x.data = struct.pack('<BBBI', 0x09, 0x80, 0x03, self.number << 16 | round(self.dog * 1e3)) + x.data; return x      # our permission first, as joint/image/chip.py does: a new number and as many ms as the drive's own limit
```

**Why the number counts up.** Today any number renews the permission. [Win 16](../guide/apply/win-16.md) will accept only a number 1 to 10 newer. From 65535 to 1 is 2 newer, so the count fits both rules.

### `tests/test_benchday.py`, one existing test

`test_maker_message` replaces the maker's function with one that returns nothing. The new line needs an object with `data`. No check in that test changes.

Old: `d.c.make_position = lambda **k: got.update(k);`
New: `d.c.make_position = lambda **k: got.update(k) or unittest.mock.Mock(data=b'');`

### Two of repair 13's new tests

Both would fail for a good reason: orders now differ by their number, and the ramp limits are shorter.

| Test | Old | New |
|---|---|---|
| `test_a_dead_brake_switch_does_not_cost_the_stop` | `1.5, 10, 0], 0.).data)` | `1.5, 10, 0], 0.).data)[7:]` |
| the same | `sum(f.data == damp for f in out)` | `sum(f.data[7:] == damp for f in out)` |
| `test_no_ramp_limit_as_rehearsed` | `struct.pack('<2f', -1., -1.)` | `struct.pack('<2h', -4000, -1000)` |
| the same | `struct.pack('<2f', math.nan, math.nan)` | `struct.pack('<2h', -32768, -32768)` |

Repair 13's program text and message counts stay as written, because its damping goes through `order` too.

### `planted.py`, four more planted bugs

Add at the start of repair 13's new list:

```python
     ('hardware.py', "x.data = struct.pack(", "struct.pack("),
     ('hardware.py', "self.number % 0xffff + 1", "1"),
     ('hardware.py', "round(self.dog * 1e3)", "1000"),
     ('hardware.py', "p.watchdog_timeout = p.velocity_limit", "p.velocity_limit"),
```

| Planted bug | Noticed by |
|---|---|
| No permission | both tests |
| Always the same number | the list 1 to 661 |
| Permission of 1 s | the first ten bytes |
| Time limit in the long format | 66 bytes, not 62 |

That makes 49 + 4 = **53** with repair 13.

## 5. Stored results and hashes

| Item | Effect | What to do |
|---|---|---|
| `results/planted.json` (41, none missed) | **Retired**, already by repair 13 | One rerun after both repairs |
| `topics/BENCHDAY.md:252`, "41 planted bugs, all noticed" | A test compares it with `planted.json` | 53 after the rerun, only if none was missed |
| `results/confirmation.json`, `development-5201.json` | They hold the old checksum of `hardware.py` (31d6806596d58606). No test compares it | Leave |
| `results/frozen.json` | None: `hardware.py` is not among the 11 frozen files (`score.py:54`) | Leave |
| The 140 hidden machines, the locked prediction, the joint tables | None: they never load `hardware.py` | Leave |

**Page text, only after the tests pass.** `topics/BENCHDAY.md`, table "What works on real hardware today". Old: `Written, tried only against a made-up drive that speaks the maker's messages`. New: the same, then `. Every motion order now carries our 20 ms permission; until 2026-12-23 it did not, and a drive with our setting would have refused step 1`.

## 6. What to rerun

| Run | Load | Expected |
|---|---|---|
| The two new tests on the code before this repair | light, seconds | both fail as in section 3 |
| All of `test_benchday.py` | light, seconds | passes |
| `planted.py`, once for repairs 13 and 17, with `RTIMEOUT=300` | light, minutes | 53 planted, none missed |
| `test_documents.py` after the page edits | light | passes |

**Would change the design:** a motion order that is not 62 bytes long, or mode 11 that lasts longer than one control step in the card below.

**Experiment card.** *Question:* does our real patch accept these exact bytes, and does it end in error 67 and not in mode 11? *Why:* the tests use a made-up drive, and the kit calls mode 11 a deaf drive. *Method:* feed `Drive.order` bytes to the compiled joint image (`joint/image/chip.py`), at 1 ms, then stop sending; repeat with the sending moment moved in 5 µs steps across one 50 µs control step. Then the same with the time limit in the long format. *By hand:* motion while orders arrive; mode 1 and error 67 at 20 ms, less at most a step or two; never mode 11 in the short format; in the long format at most one control step of it. *Changes our minds:* mode 11 that stays. Then the maker's limit must be longer than the permission. *Load:* light if the image is still built, otherwise heavy. *Priority:* 1, before any powered step.

## 7. What stays unproven

- **Nothing here was run.** Byte patterns, message counts and "old tests still pass" come from reading.
- **The real patch and the real drive have not seen these bytes.** The card covers the patch only.
- **Other time limits than 20 ms.** The maker's library cuts decimals off, and the permission is rounded. The two could then differ by 1 ms. With time-out action 10 or 12 the end is still error 67. The program uses only 20.
- **A drive without our patch.** By reading it answers the unknown register with a 4-byte error and still obeys (`vendor/mjlib/mjlib/multiplex/micro_server.cc`, `ProcessSubframeWrite`). It then has no permission rule, so it should fail the silence test in mode 11, as today.
- **The kit does not check that our setting is on.** Only the silence test shows it, and only if the maker's limit does not act first.
- **Set the drive up first, switch our setting on last.** The maker's set-up tool holds the motor with typed `d pos` commands while it measures inductance, and in one of its encoder calibrations (`vendor/moteus/lib/python/moteus/moteus_tool.py:1975, 2184, 2295, 2332`). They carry no permission. By reading, those holds end in error 67 if `ext_reflex.require_lease` is already 1. For a later calibration, switch it off, calibrate, switch it on again and repeat the silence step. Not tried.
- **An old order, repeated for ever, still keeps the drive on.** That is win 16.
- **A stricter order format is proposed** ([order-format](../specs/order-format.md), R2). It refuses the scales and the torque limit that every bench order uses. If it is built, the bench needs an exception or another format.
- **The robot program's sender has the same gap** (`openstack/interface/drive.py`). Repair it before any robot script meets a drive with our setting.
- **The [repair plan](README.md) does not list this repair yet.** Section 8 says where it belongs.

## 8. Place in the plan

1. **Step 1 of the [repair plan](README.md), directly after repair 13.** It touches nothing under `joint/`, so no joint table becomes out of date.
2. **One run of `planted.py` for both.**
3. **Before win 16.** That rule needs a sender that counts, and this repair makes one.
4. **Independent of [repair 12](12-lock-every-start.md).** Its lock opens with a stop order, and every part of the bench day begins with eight of them (`kit.py:55`).

## 9. Checked by a second reader

*2026-12-23. Reading and tracing by hand; nothing was run.*

| Question | Answer |
|---|---|
| Is each old text there once? | Yes: five in `hardware.py`, one in `test_benchday.py`, and the four in repair 13's new tests |
| Do the new tests fail today? | Yes. The first sees `01 00 0a` in front. The second gets `fault` in step 1 |
| Do they pass afterwards? | Yes by hand, with repair 13 applied: 62 bytes, orders 1 to 661, three steps without a reason to stop |
| Do the four planted bugs fit and get noticed? | Yes. The list holds 41 today, so 53 is right |
| Do other tests break? | None found. Only `test_benchday.py` loads `hardware.py` |
| Clash with another repair or card? | None in the text. No other repair page names `hardware.py`, its test or `planted.py`; win 1 adds its own test class |

**Corrected here**

- **"A second trap" was too strong.** Mode 11 would last one control step with our time-out action, because our own check covers that mode too. The repair stays the same; its reason is the byte count.
- **Three senders were missing** from the table. None drives a real drive with our setting today.
- **The maker's set-up tool was missing.** Its typed holding commands should be refused once our setting is on, so the order of work matters.
