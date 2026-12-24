# Win 15: joint limits inside the drive

**Status: ready after a named decision.** The pages (M to R) and the rig code (F to L) wait for the owner's yes in part 5 and for win 14. The drive-alone code (A to E) can go in earlier, but only together with the WHOLELEG line in step 1, or a test fails. Nothing here has been run.

**Give each drive its own range limits, but only after win 14 is in and the drive's position has been set from the output angle.** An order beyond the joint's range then stops at the edge, even if the robot computer is wrong. Without the position step the limits are wrong by whole motor turns, 24° each, and are worse than none.

*Written 2026-12-23. PROPOSAL: no existing file was changed, no code was run, nothing was built or measured. Joint figures are hand sums on estimated inputs. Ranking: [easy wins](../EASY-WINS.md) 15. The field guide has no rule for this; the source is [copy 1](../COPY-FROM-OTHERS.md).*

**Words.** *Fence*: the pair `servopos.position_min` and `servopos.position_max`. *Nearest*: moteus register 0x130, which picks the whole number of motor turns closest to a given angle. *Rig*: our simulated joint with drive, boards and robot computer.

## 1. The change and why

- **The gap.** Our firmware simulation switches the fence off (`joint/image/chip.py:58`). Our settings page does not mention it.
- **Others do this.** Three robots from two teams keep joint limits in low-level software ([count](../COPY-FROM-OTHERS.md)). Evidence: code reading by earlier pages. Confidence: medium.

**What moteus does at the fence** (code reading of our pinned copy, `vendor/moteus/fw/`, confidence high):

| Situation | Result | Source |
|---|---|---|
| Order beyond the fence | Target held at the fence, target speed set to zero | `bldc_servo_position.h:800-852` |
| Joint itself beyond it | Current that pushes further out fades to nothing over 0.02 turn. That is 0.48° at 15:1 | `bldc_servo_control.h:955-980`, `bldc_servo_structs.h:578` |
| Position control starts outside it | Fault 39, no torque | `bldc_servo_control.h:1730-1734` |
| Delivered values | −0.01 and +0.01 turn | `bldc_servo_structs.h:784-785` |
| Order sets register 0x02d | Fence ignored | `docs/protocol/registers.md:472` |
| Current mode | Outward current still fades, but no fault 39 at a start outside | `bldc_servo_control.h:1730-1734, 1861` |
| Voltage and PWM modes | No fence at all | `bldc_servo_control.h:1845-1859` |

**Three findings that change the plan**

1. **±70° is wrong for our own simulated joint.** The healthy job "hold hanging" starts at −1.4 rad, which is −80° (`joint/cases/work.py`). At 15:1 that is −3.34 turns, outside −2.92. A healthy start would give fault 39.
2. **A tight lower limit would refuse every normal start.** Our build pages rest the arm on its lower stop. So the lower limit must lie slightly *beyond* that stop. The upper one lies before its stop.
3. **A fast arm does not simply stop at the fence.** The target speed drops to zero at once. Above 14 turns/s × 2π ÷ 15 = 5.9 rad/s the drive's own speed-error limit is exceeded, so it reports fault 50 and lets go. The brake must then catch the arm. Our fastest healthy move peaks at 1.875 × 1 rad ÷ 0.3 s = 6.25 rad/s.

**How to choose the numbers** (our choice, first values)

- Turns = joint angle in rad × gear ratio ÷ 2π.
- Lower: the lower stop minus 0.07 rad. Win 14 lets a joint start while motor and joint sensor differ by up to 65 mrad ([win 14](win-14.md)). A smaller margin would refuse, with fault 39, some starts that win 14 has just passed.
- The price: at 400 N·m/rad an order at that limit presses on the stop with about 0.07 × 400 = 28 N·m, plus the arm's own weight. The stop must carry that.
- Upper: the highest working angle plus 0.10 rad, and still short of the upper stop by the overshoot.
- Overshoot by hand, 0.308 kg·m², damping ratio 0.7: speed ÷ 36 × 0.46. That gives 13 mrad at 1 rad/s and 64 mrad at 5 rad/s. A real arm of about 0.83 kg·m² in total ([safety sums](../../bench/safety.md)) would overshoot about twice as far.
- **Treat 64 mrad as a lower bound.** The damping term alone asks for 1.4 × √(400 × 0.308) × 5 = 78 N·m, and the drive can give about 75. Gear play and twist, up to 43 mrad, come on top. At 5 rad/s 0.10 rad may not be enough.
- **Simulated joint:** it has no stops, and its jobs span −1.4 to +0.5 rad. Use −1.5 to +0.6 rad: −1.5 × 15 ÷ 6.2832 = **−3.581 turns** and 0.6 × 15 ÷ 6.2832 = **+1.432 turns**.

## 2. Every place to edit

Line numbers are from 2026-12-23. Find the text, not the number. **Apply win 14 first;** it edits some of the same lines.

### Step 1, code: the drive alone

A to D are in `independent/commercial/joint/image/chip.py`. The fence stays off unless a run asks for it, so old runs can be repeated.

**Do this in the same change:** `tests/test_wholeleg.py:203-208` compares every joint file with stored fingerprints. After any edit under `joint/` it fails unless `topics/WHOLELEG.md` holds the words "older files of the joint". Today the page does not. Win 14, edit Q, adds that line. If step 1 goes first, add this before `- **How warm the motor gets.**` and let win 14 extend it:

`- **Today's joint, file for file.** These runs were made with older files of the joint. The change since then added drive range limits that are off here and are meant to leave these numbers alone.`

**A. Line 50, `__init__`.**

- Old: `change=None, permit_ms=settings.PERMIT_MS):`
- New: `change=None, permit_ms=settings.PERMIT_MS, fence=None):`

**B. Line 58.**

- Old: `'servopos.position_min': 'nan', 'servopos.position_max': 'nan',`
- New: `**bounds(fence, g['ratio']),`

**C. Before `class ChipDrive(Drive):`.** Insert:

```python
def bounds(fence, ratio):
    """fence: (low, high) in rad at the JOINT, or None for no limit. The program counts motor turns. Only right after a 'turn' order."""
    lo, hi = ('nan', 'nan') if fence is None else (x * ratio / TAU for x in fence); return {'servopos.position_min': lo, 'servopos.position_max': hi}


```

**D. `def command(self, t, c):`.** Insert as its first line:

```python
        if c['mode'] == 'turn': self.box.append((t, pad(bytes([0x0d, 0xb0, 0x02]) + struct.pack('<f', c['pos_rad'] / TAU) + ASK))); return      # register 0x130, set output nearest. Only while the drive is stopped
```

The bytes by hand: 0x0c writes floats, plus a count of 1, is 0x0d. Register 0x130 = 304 = 2 × 128 + 48, so its two bytes are 0xb0 and 0x02 (`docs/protocol/can.md:60-64`).

**E. `independent/commercial/joint/parts.py:40`**, the list of orders.

- Old: `Commands are dicts: mode 'stop' or 'position', pos_rad,`
- New: `Commands are dicts: mode 'stop', 'position' or, level 0 only, 'turn' (choose the whole motor turn nearest pos_rad, drive stopped), pos_rad,`

Level 1, the faster copy of the maker's code, keeps no fence. Its order table has no 'turn', so such an order should fail with an error, not pass silently (`joint/drives.py:58`, code reading).

### Step 2, code: the whole rig (after win 14)

One switch, `turns`, in the machine's `board` settings turns this on for both the robot computer and the board. Default off.

**F. `joint/host.py:25`.** Insert directly after win 14's `self.why = [None] * len(machines);`:

`self.turns = machines[0].get('board', {}).get('turns', False);`

**G. `joint/host.py`,** after win 14's block C, at the indent of `self.zero[i] =`:

```python
                if self.turns and self.zero[i]:                                    # the drive counts from another turn: tell it, look again at the next order
                    out.append((i, t + BUS_S, dict(mode='turn', pos_rad=N * angles[i][1], joint=i))); self.zero[i] = None; continue
```

**H. `joint/host.py`,** the first line of win 14's block D. As written there it also throws away the "turn" order, so the start would wait for ever.

- Old: `if self.records is not None and (None in self.zero or any(self.why)): return []`
- New: `if self.records is not None and (None in self.zero or any(self.why)): return [] if any(self.why) else [o for o in out if o[2]['mode'] == 'turn']`

**I. `joint/outside/boards.py:44`.**

- Old: `amps_err=0., volts_err=0.):`
- New: `amps_err=0., volts_err=0., turns=False):`

At the end of the list it cannot shift an argument that somebody passes by position. Then insert `self.turns = turns; ` after `super().__init__(); ` on line 46.

**J. `joint/outside/boards.py:61`.** A "turn" order is no motion order, and it carries no joint angle.

- Old: `if c.get('joint', 0) == i: s.order,`
- New: `if c.get('joint', 0) == i and c.get('mode') != 'turn': s.order,`

**K. `joint/outside/boards.py:112`.** The board stores its own turn count from the first answer. It would keep the old count and later see a false disagreement.

- Old: `s.zero = math.tau * round((r.pos_rad - N * a[1]) / math.tau)`
- New: `z = math.tau * round((r.pos_rad - N * a[1]) / math.tau); s.zero = None if self.turns and z else z`

**L. `joint/recorder.py`, `hear`.** Without this the recorder fails on the missing `joint_rad`.

- Old: `for _, c in orders: self.last_order[c['joint']] = c`
- New: `for _, c in orders: self.last_order.update({c['joint']: c} if c.get('mode') != 'turn' else {})`

**Leave `turns` off in two studies.** `studies/wholeleg/rig.py` has its own `orders`, which never sends "turn", so its board would never learn its count. `studies/holdarm/hold.py`, `HoldHost.orders`, reads `ff_nm` and `joint_rad_s` from every order when its drag option is on, and a "turn" order has neither.

**Never use `turns` without `records`.** Without win 14's check a slipped joint sensor sets the drive, the board and the computer to the same wrong angle.

**Not covered:** the written board program has the same stored count (`studies/boardfirmware/fw/stopboard.c:196`). The [start sequence](../../specs/start-sequence.md), requirement 8, already asks for the cure: set the position first, then clear the board's watcher. I give no text, because that new start state is not written yet.

### Pages

M, O and P go in together: `tests/test_documents.py` fails on a link whose section does not exist. [Win 12](win-12.md) also adds a row after line 153; the order of the rows does not matter.

**M. `topics/PACKAGE.md`, after line 153** (the row `servo.motor_fault_temperature`). Insert two rows:

```
| `servopos.position_min` | per joint | per joint | per joint | Lower stop minus 0.07 rad, in motor turns. As delivered −0.01, which refuses most starts. **Only after the drive's position is set from the output angle.** Not run | structs.h:784; [below](#joint-limits-in-the-drive) |
| `servopos.position_max` | per joint | per joint | per joint | Highest working angle plus 0.10 rad, and short of the upper stop. As delivered +0.01. Same condition. Not run | structs.h:785 |
```

By reading, the page test skips these rows: it looks for `servo.` with the dot (`tests/test_package.py:160`). Do not add them to `settings.csv`: that test wants the file and its own rows to match, and one shared number would be wrong for most joints.

**N. `topics/PACKAGE.md:130`.**

- Old: `**The numbers are for 14:1.**`
- New: `**The numbers are for 14:1, except the two joint limits, which you work out with the joint's own ratio.**`

**O. `topics/PACKAGE.md`, before line 173** (`### Limits for the checks inside the drive`). Insert:

```
### Joint limits in the drive

**The drive can hold an order inside the joint's range, but only if it knows which motor turn it is on.** It forgets that at every reset. At 15:1 one turn is 24° at the joint.

1. Drive stopped, brake closed: send register 0x130 with joint angle × ratio ÷ 2π.
2. Read back the position and the home state, register 0x00c. The state must be 2, "output". moteus ignores the request without a message if it has no absolute angle sensor.
3. Pass the two angle checks in [STOPBOARD](STOPBOARD.md#power-up-and-restart). For the first one the position must lie within 0.155 turn of what you sent: 65 mrad × 15 ÷ 2π, for this 15:1 joint only.
4. Only then allow a position order.

Limit in turns = joint angle in rad × ratio ÷ 2π. Take the angles from the robot file, never by hand, and read both limits back at every start. The lower limit lies just beyond the stop the arm rests on, or every start gives fault 39.

**It does not stop everything.** It misses drift inside the range, a frozen drive, voltage and PWM orders, and any order that sets register 0x02d. Above about 5.9 rad/s at 15:1 the drive would let go at the limit instead of holding, so the brake is still needed. None of this was run.
```

**P. `topics/STOPBOARD.md:241`,** as win 14 leaves it.

- Old: `The record may refuse a start, never set the angle.`
- New: `The record may refuse a start, never set the angle. Last, read the drive's position back: it must match the output angle. Only then do [joint limits in the drive](PACKAGE.md#joint-limits-in-the-drive) mean anything.`

**Q. `COMMISSIONING.md:121`.** Missed in the first version.

- Old: `Limits run in our command player on the host, not in the drive.`
- New: `Limits run in our command player on the host, not in the drive. The set-up program knows nothing of the drive's own [joint limits](topics/PACKAGE.md#joint-limits-in-the-drive). As delivered they are ±0.01 motor turn, so most position orders would end in fault 39 until they are set.`

**R. `COMMISSIONING.md`, "Extra steps for a robot leg", step 1,** as win 14 leaves it. Add at its end: `Set the drive's joint limits only after this.`

### Checked for contradictions

I searched both named folders for `servopos`, `position_min`, 0x130, "joint limits" and "fault 39", without vendor and build folders.

| Place | After the change |
|---|---|
| `library/orders/SECOND-3.md:85`: leave at least one motor turn of room | True only if the position was not set. **Add:** "or set the position first, see win 15" |
| `library/orders/ours.md:142`, `library/orders/SECOND-2.md:128` | Still true. Both want the board's range as the outer fence. So do I |
| `library/failures/part-12.md:31`, `library/guide/robot-doggo-pupper.md:100` | "Set to `nan`" stays true by default, but the line number moves |
| [EASY-WINS](../EASY-WINS.md) 15, [COPY-FROM-OTHERS](../COPY-FROM-OTHERS.md) row 1 | ±70° is an example only. **Add:** "not for our simulated joint, which works down to −80°" |
| `library/guide/robot-ar-arms.md:140`, `robot-odrive-odri-hands.md:73` | "Our settings list does not mention them" becomes untrue after M. **Add:** "added since, see win 15" |
| `library/specs/start-sequence.md`, requirements 7 and 8 | Agrees: position range is on its list to read back, and the position is set before the fit check |
| `library/specs/drive-firmware-changes.md:234-235`, `order-format.md:137` | Agree: 0x130, not 0x131; read the home state back; refuse it while following orders |
| `library/procedures/drive-off-time.md`, `clamp-and-supply.md` | No change. These bench tests need free turning, so `nan` is right there |
| `adapters/moteus/adapter.cc:164`, `tests/test_emulator.py:80`, `openstack/SPEC.md:453` | No change. Other studies, limits off |
| `topics/VIRTUALJOINT.md:117` | No change until the rig has run. It speaks of limits in the *board* |

## 3. The failing test to write first

Put it in `independent/commercial/tests/test_joint_image.py`, class `Live`. It uses the drive alone with the joint clamped, as `levels.alone` does. Today it fails because `ChipDrive` has no `fence`.

**In words.** Clamp the joint at 0.5 rad. Set the turn. Creep the order to 0.7 rad, past the fence at 0.6. The torque must stay at the value for 0.6. Then repeat without the fence and without the "turn" order; both must push harder, or the test proves nothing.

**Expected by hand.** Drive stiffness 400 N·m/rad, gear 1,614 N·m/rad, half play 5 mrad. The model's gear friction is 0.61 N·m plus 0.119 of the gear torque (`joint/outside/data.py`, FRIC). With order error e, the motor side moves x beyond the clamped joint and gives gear torque T = 1,614 (x − 0.005). The order creeps up, so friction works against the motor: 400 (e − x) = 1.119 T + 0.61. That gives x = (400 e + 8.42) ÷ 2,206.

| Case | e | x | Torque at the joint |
|---|---:|---:|---:|
| Fence works | 0.1 rad | 48.42 ÷ 2,206 = 21.9 mrad | **27 N·m** |
| No fence | 0.2 rad | 88.42 ÷ 2,206 = 40.1 mrad | **57 N·m** |
| Fence, but turn not set | 0.2 rad | same | **57 N·m**: the fence sits a turn too high |

The warm magnets and the torque lost at high current take a few percent more, so expect about 54 in the last two rows. The halfway mark is 40 N·m.

- Position after "turn": 0.5 × 15 = 7.5 rad, or 1.19 turns. Before it: a whole turn less, if the drive wakes at 0.19.
- The motor must make 400 × (0.2 − 0.040) = 64 N·m, seen at the joint. That is below the drive's 60 A × 0.083 × 15 = 75 N·m, so the current limit does not hide the result.
- The position error stays at (0.2 − 0.040) × 15 ÷ 6.283 = 0.38 turn, under the 0.5 limit.
- Start at 0.7 rad: 1.67 turns, above 1.43, so fault 39.

```python
# NOT RUN. A sketch.
def fenced(self, fence, tell, at=.5, to=.7, end=.9):
    m = data.heavy(); d = chip.ChipDrive(m['joint'], 'joint', fence=fence); h, N, off, said = 5e-5, 15., None, None
    try:
        d.place(at, 0.); x = DriveIn(q=at, qd=0., branch_v=37.8, brake_nm=0.)
        for k in range(round(end / h)):
            t = k * h
            if k % 40 == 0:                                                       # an order each 2 ms
                if t < .02: d.command(t, dict(mode='turn', pos_rad=N * at) if tell else dict(mode='stop'))
                else:
                    off = math.tau * round((said.pos_rad - N * at) / math.tau) if off is None else off    # what host.py does today
                    d.command(t, dict(mode='position', pos_rad=N * min(to, at + .4 * max(0., t - .1)) + off))
            o = d.advance(t + h, x); said = d.report() or said
        return off, abs(o.gear_nm), said.fault
    finally: d.close()

def test_the_fence_in_the_drive(self):
    b = chip.bounds((-1.5, .6), 15.); self.assertAlmostEqual(b['servopos.position_min'], -3.581, 3); self.assertAlmostEqual(b['servopos.position_max'], 1.432, 3)
    self.assertEqual(chip.bounds(None, 15.)['servopos.position_max'], 'nan')
    z, nm, _ = self.fenced((-1.5, .6), True); self.assertEqual(z, 0); self.assertAlmostEqual(nm, 27, delta=6)
    _, nm, _ = self.fenced(None, True); self.assertGreater(nm, 42)                 # planted: no fence
    z, nm, _ = self.fenced((-1.5, .6), False); self.assertNotEqual(z, 0); self.assertGreater(nm, 42)      # planted: turn never set
    self.assertEqual(self.fenced((-1.5, .6), True, at=.7)[2], 39)
```

- The ±6 N·m covers 30 N·m, the answer with no friction at all. If the result lies outside, explain it before widening it.
- The slow ramp, 0.4 rad/s, is there because the drive's speed ceiling climbs slowly after power-up (`joint/SPEC.md:105`).
- `test_joint_image.py` imports neither `data` nor `DriveIn` at the top. Add `from independent.commercial.joint.outside import data` and `from independent.commercial.joint.parts import DriveIn`.

**Experiment card for step 2**

- **Question:** does the whole rig start and work as before with `turns` on?
- **Why it matters:** a wrong start order gives false stops on healthy arms.
- **Method:** all healthy jobs on 7 machines at level 0, with win 14's `records`, fence −1.5 to +0.6 rad, `turns` on. Compare with `turns` and fence both off. The fence with `turns` off is the planted mistake: some of those runs must go wrong. The fence reaches the rig as `drive=lambda m: chip.ChipDrive(m['joint'], 'joint', fence=(-1.5, .6))`. Plant one slow order of +1.2 rad.
- **Expected by hand:** no false stops, the same hand path within 2 mm. The planted order ends near +0.6 rad, or in a stop by the board.
- **Would change our minds:** any healthy job with fault 39, or a board stop for "motor and joint angle disagree".
- **Load:** heavy, one emulator process per joint. **Priority:** medium, after win 14.

## 4. What could go wrong, and how to undo it

| Risk | What you would see | Answer |
|---|---|---|
| Fence set, position not set | Limits 24° wrong per turn, or fault 39 on a healthy arm | Keep the order of steps. Refuse motion until the read-back matches |
| The joint sensor slipped by a whole turn | Drive, board and computer agree on a wrong angle | Win 14. The fence cannot see it |
| Position set while the motor is driven | The measured position jumps; the arm could jerk or fault. The register handler has no check for this (`moteus_controller.cc:818`) | Send it only when stopped, brake closed |
| "Nearest" ignored | No message at all (`motor_position.h:455-464`) | Always read back |
| Settings lost | Limits return to ±0.01 turn: fault 39, no motion | Loud, and safe at a start with the brake closed |
| Motor turns opposite to the joint | Limits are mirrored | Check the sign on each joint before setting them |
| Stored simulation results | Any edit to these files changes the version stamp of the case results (`joint/cases/report.py:43-45`), so its piece store starts empty | Apply when no joint run is going, in one batch with wins 7 and 14. Run the joint tests before a commit |
| The locked prediction | `joint/predict.py check` will list the five changed files: `chip.py`, `parts.py`, `host.py`, `boards.py`, `recorder.py`. The locked file itself stays valid, and its test does not look at the inputs (`tests/test_joint_all.py:68-71`) | Do not relock it |
| The drive's zero was never set | The reading can differ from the joint by up to half a motor turn, 12° | The 0.155-turn check refuses it. Set the zero once, as in win 14 |

**Undo.** In code, leave out `fence` and `turns`: both default to off. To remove it fully, reverse edits A to L. `joint/` and `tests/` are not in Git yet, so copy the files before editing. In a drive, set both limits to `nan`, but only on a bench with the output free. On the pages, delete M to R.

## 5. The owner's decision

**When a drive wakes outside its range, should it refuse to move until a person has looked (yes), or may the software switch the limits off and drive back (no)?**

I advise **yes**. It is what moteus does by itself with fault 39. The cost: a person must bring the arm back into range with the power off and the arm supported.

## 6. Unproven until hardware

- **That "nearest" picks the right turn on a real joint.** Gear play, twist and sensor error must stay well below half a motor turn, 12° at 15:1.
- **How far a real arm overshoots the fence.** My sums use an estimated stiffness and inertia.
- **What happens at speed.** The let-go above 5.9 rad/s is code reading and one division.
- **Where the stops are.** Neither the simulated joint nor any drawing has them yet.
- **That limits survive a power cut** and read back the same on every drive.
- **Safety of people.** This is a second fence against wrong orders. Nobody may be within reach of a powered joint.

## Changed after attack

*2026-12-23, by reading only. Every place to edit and every moteus line was opened. Of the pages in the contradiction table I read only the lines that a search for the two setting names and 0x130 gave. Nothing was run.*

| Found | Changed |
|---|---|
| **A test would have failed.** "Can be done now" was wrong: any edit under `joint/` breaks `test_wholeleg.py` until the whole-leg page says so | Step 1 names the line to add |
| **Two wins disagreed.** Win 14 passes a joint up to 65 mrad out; a 50 mrad margin then gives fault 39 | Lower margin 0.07 rad, with its price: 28 N·m on the stop |
| **The test's sums left out friction** that the model has. 62 N·m becomes about 54, close to the old pass mark of 50 | New sums: 27 and 57 N·m; pass marks 27 ± 6 and 42 |
| The read-back had no number, and the page put the angle checks before the position was set | 0.155 turn, home state 2, and the order of the start sequence |
| Voltage and PWM orders pass the fence. The page did not say so | Table in part 1 and edit O |
| **Missed place:** COMMISSIONING says limits are not in the drive | Edits Q and R |
| Missed places: two robot pages and three specifications | Contradiction table |
| Edit I put a new argument second, which could shift others | Moved to the end |
| `turns` would break two other studies, and is unsafe without win 14's records | Warnings after edit L |
| The locked prediction was not mentioned | Risk table |
| The overshoot of 64 mrad ignored the torque limit, play and twist | Called a lower bound |

**Checked and kept:** the register bytes, the turn sums (−3.581, +1.432, −3.34), 5.9 and 6.25 rad/s, faults 39 and 50, the ±0.01 default, and the claim that the page test skips `servopos` rows. The old text of A to P matches the files, or win 14's text, as read at 18:35. Win 14 was being corrected at the same time, so compare F, G, H and P with it once more before use.
