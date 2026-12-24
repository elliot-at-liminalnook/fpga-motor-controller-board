# Win 14: compare each joint with a saved angle before its brake opens

**Status: ready after a named decision.** The pages wait for the owner's yes in part 5. The code changes no result while it is off, but it goes in only together with edit Q (or a test fails), and best in one batch with wins 7 and 15. Nothing here has been run.

**Refuse to open any brake until two sums pass: motor and joint sensor agree within 65 mrad, and the joint stands within 100 mrad of the angle saved at its last clean stop.** Today a joint sensor that slipped by one motor turn while off is believed by everybody.

*Written 2026-12-23. PROPOSAL: no existing file was changed, no code was run, nothing was built or measured. Joint figures are our simulation or hand sums. Source rule: [field guide](../FIELD-GUIDE.md) 29. Ranking: [easy wins](../EASY-WINS.md) 14.*

**Words.** *mrad*: a thousandth of a radian, 0.057°. *Slip*: the sensor's magnet turned on its shaft. *Fit check*: motor sensor against joint sensor. *Memory check*: joint sensor against its own saved angle. *Record*: that saved angle, valid only while marked "clean". *Zero*: the constant that ties the two sensors together.

## 1. The change and why

- **The hole.** `independent/commercial/joint/host.py:38` and `joint/outside/boards.py:112` round to the nearest whole motor turn, without a limit. A slip of a whole turn vanishes in that rounding (code reading).
- **Its size.** 360° ÷ 15 = 24° = 419 mrad. At a hand 0.4 m out: 0.419 × 0.4 = 168 mm.
- **Evidence.** Nobody noticed on 16 of 16 simulated machines; the hand was 173 mm off in the middle and 187 mm at worst (`topics/VIRTUALJOINT.md:101`).
- **Both checks are needed.** Fit sees slips that are not whole turns. Memory sees whole turns.
- **The record may refuse a start. It never sets the angle.**

**Why 65 and 100 mrad** ([angle report](../../angle/REPORT.md), findings 3 and 4; estimates, medium confidence):

| Check | Healthy worst case | Limit | Smallest whole-turn slip reads |
|---|---:|---:|---:|
| Fit, zero set midway | 21.4 twist + 15 half play + 6.4 sensor = 43 mrad | 65 | not seen by this check |
| Memory | 30 play + 6.4 sensor + 5.8 brake + 42.8 load reversal = 85 mrad | 100 | 419 − 65 − 43 − 5.8 = 305 mrad |

**The 100 mrad limit is for 15:1.** One motor turn must exceed 100 + 65 + 43 + 5.8 = 214 mrad. So by hand it works only below 6,283 ÷ 214 = 29:1. My own sum, with this joint's play and twist.

**Both limits are for this joint only:** 15:1, 17.3 N·m, at worst 807 N·m/rad of gear stiffness and 30 mrad of play. They must be worked out again for another gear or load. A leg at 60 N·m on the softest gear twists 60 ÷ 807 = 74 mrad, so a healthy one could be refused at 65. Five healthy leg swings already passed 65 mrad in simulation (`topics/WHOLELEG.md:142`).

## 2. Every place to edit

Paths starting with `topics/` or `COMMISSIONING.md` are under `docs/independent-commercial/`. Line numbers are from 2026-12-23. Find the text, not the number: [win 7](win-07.md) also touches `host.py`.

### Code: `independent/commercial/joint/`

The check is **off unless a run passes `records`**. Then every published run can still be repeated, and the existing test of the hole stays true.

**A. `host.py`, after line 6.** Insert one line:

```python
FIT, MOVED = .065, .100      # rad at the joint. Start checks, library/angle/REPORT.md 3 and 4: motor against joint sensor, joint against its saved angle. FIRST VALUES, for this 15:1 joint only
```

**B. `host.py:25`, two replacements in one line.**

- Old: `def __init__(self, job, machines, nominal):`
- New: `def __init__(self, job, machines, nominal, records=None): self.records = records; self.why = [None] * len(machines);`
- The rest of the line stays. It follows the last semicolon.

**C. `host.py`, after line 38** (it begins `self.zero[i] = math.tau * round(`). Insert at the same indent:

```python
                if self.records is not None:
                    off, was = (reports[i].pos_rad - N * angles[i][1] - self.zero[i]) / N, self.records[i]
                    if not abs(off) <= FIT: self.why[i] = 'motor and joint angle do not fit at start'
                    elif was is None: self.why[i] = 'no clean record of the joint angle'
                    elif not abs(angles[i][1] - was) <= MOVED: self.why[i] = 'joint is not where it was saved'      # "not <=" also refuses a saved value that is not a number
```

**D. `host.py:43`.**

- Old: `return out` (the last line of `orders`)
- New:

```python
        if self.records is not None and (None in self.zero or any(self.why)): return []      # one unproven joint keeps the whole robot still
        return out
    def start_fault(self):
        """(joint, reason) that keeps every brake closed, or None. No record list, or no reading yet, is a reason too."""
        if self.records is None: return 0, 'start check missing'
        return next(((i, w or 'joint angle not proven at start') for i, w in enumerate(self.why) if w or self.zero[i] is None), None)
```

**E. `core.py:35`.**

- Old: `parts=None, stand=None):`
- New: `parts=None, stand=None, records=None):`

**F. `core.py:36`**, end of the description.

- Old: `(a joint sensor that slipped while the power was off)."""`
- New: `(a joint sensor that slipped while the power was off). records: one saved joint angle a joint, None for a joint without a clean one. Left out: no start check, as in every run published so far."""`

**G. `core.py:38`.**

- Old: `self.host = Host(job, self.m, nominal or [data.heavy() for _ in self.m]);`
- New: `self.records = records; self.host = Host(job, self.m, nominal or [data.heavy() for _ in self.m], records);`

**H. `core.py:43`.**

- Old: `(job.release, 1, lambda: [self.board.release(i) for i in range(n)])`
- New: `(job.release, 1, self.release)`

**I. `core.py`, before line 51** (`def stored(self)`). Insert:

```python
    def release(self):
        """Opens the brakes, or says why not."""
        bad = self.host.start_fault() if self.records is not None else None
        if bad: return self.board.note(self.t, *bad)
        for i in range(self.n): self.board.release(i)

```

**What this code does not do.** It gives the check to the simulated robot computer only. The written board program (`studies/boardfirmware/fw/`) is untouched. It also does not save, clear or time a record.

A sensor reading that is not a number still ends the run with an error in line 38, before these checks. A missing reading refuses.

**Win 15 builds on this text.** It inserts after edit B's `self.why = [None] * len(machines);` and after edit C, and replaces the first line of edit D. Keep those words exactly.

### Pages

**J. `topics/STOPBOARD.md:241`.**

- Old: `so its position is set again from the output angle before any position order.`
- New: `so its position is set again from the output angle, with the drive's "nearest" command, before any position order. Then two checks, with every brake still closed. **Fit:** refuse if motor and joint sensor differ by more than 65 mrad (3.7°). **Memory:** refuse if the joint is more than 100 mrad (5.7°) from the angle saved at its last clean stop, or if there is no such record. Both are first values for a 15:1 gear carrying 17.3 N·m, not for a leg. The record may refuse a start, never set the angle.`

"Nearest" is register 0x130 in `vendor/moteus/docs/protocol/registers.md:856`. It picks a whole number of motor turns and mentions no limit or warning.

**Order of three edits on this line:** ours first. [Win 7](win-07.md) looks for "from the output angle before any position order", which is then gone: add its two new sentences at the end instead. [Win 15](win-15.md), edit P, still finds its text and goes between the two.

**K. `topics/STOPBOARD.md:244`.**

- Old: `After any stop, a person releases the button and asks again.`
- New: `After any stop, a person releases the button and asks again. **The angle record:** clear its "clean" mark before a brake opens. Save a new one once per stop, only when the brake is closed, the arm is still and the drive has kept its turn count, and never after an angle fault. Never refresh it while the joint stays parked. Without a clean record, or after a memory refusal, a person reads the scale scribed across the joint, from outside the arm's reach, and types the angle before the screen shows its own. Refuse if the two differ by more than 100 mrad.`

**L. `topics/STOPBOARD.md`, after line 254** (`Brake current flows. Each switch alone stops it`). Insert:

`- [ ] Before any brake opens: motor and joint angle agree within 65 mrad, and the joint is within 100 mrad of its saved angle. Not in our model's start test yet.`

**M. `topics/STOPBOARD.md:261`.**

- Old: `Our model now runs every check above from pin readings,`
- New: `Our model now runs every check above except the two angle checks from pin readings,`
- [Win 2](win-02.md), edit 6, changes the same words. With both, write: `Our model now runs every check above from pin readings, except the two angle checks and the full brake push,`.

**N. `topics/VIRTUALJOINT.md:118`.**

- Old: the last sentence, from `What could help, not tried: an end stop` to `or the last angle stored and compared.`
- New: `More whole turns would pass too, by code reading. What should help: comparing with the angle saved at the last stop, now proposed in [STOPBOARD](STOPBOARD.md#power-up-and-restart). The runs on this page do not have that check. Not tried: an end stop or index mark touched at every start.`

**O. `COMMISSIONING.md:106`.**

- Old: `or a rest position known to within half a motor turn.`
- New: `or a rest position known to within half a motor turn. An output encoder does not show its own slip, so also compare it with the angle saved at the last stop.`

**P. `COMMISSIONING.md`, "Extra steps for a robot leg", step 1.** Without this a healthy joint can read 42.8 + 30 + 6.4 = 79 mrad and be refused at 65.

- Old: `then tell the drive which motor turn it is on.`
- New: `then tell the drive which motor turn it is on. Load the joint gently both ways, read both sensors each time, and set the zero midway between the two readings. Do this on arm joints too.`

**Q. `topics/WHOLELEG.md:274`, together with the code.** `test_wholeleg.py:203-208` compares the fingerprint of every joint file with the stored one. When `host.py` or `core.py` changes, it fails unless this page holds the words "older files of the joint". Today the page does not.

- Old, stays: `- **How warm the motor gets.**`
- New line before it: `- **Today's joint, file for file.** These runs were made with older files of the joint. The change since then added a start check that is off here and is meant to leave these numbers alone.`
- [Win 5](win-05.md) adds almost the same line. Add one line only, naming both changes.

**R. `topics/ROBOTPACK.md:210`.** The same unguarded instruction, for a 14:1 leg.

- Old: `The sensor after the gear must set this before the motors are enabled.`
- New: `The sensor after the gear must set this before the motors are enabled. If that sensor slipped while the power was off, it sets the wrong turn, so also compare it with the angle saved at the last stop. No limit for a leg has been worked out.`

**S. `independent/commercial/joint/SPEC.md:105`**, end of the line on start-up.

- Old: `because the drive's speed ceiling climbs slowly after power-up.`
- New: `because the drive's speed ceiling climbs slowly after power-up. With `records` given, the brakes open only if each joint passes two angle checks at 0.03 s. Left out, as in every published run, nothing is checked.`

### The mark on the arm

Prefer a scale with a line every 5° to a single line. A single line fits one pose only ([second review 3](../../angle/SECOND-3.md)). At 30 mm radius one motor turn is 30 × 0.419 = 12.6 mm. Do it with the power off and the arm on its lower stop. No drawing exists to edit.

### Checked for contradictions

I searched both named folders for the limits, the "which turn" sentences and the slip results, leaving out vendor and build folders.

| Place | After the change |
|---|---|
| [Start sequence](../../specs/start-sequence.md), requirements 8, 9, 13, 21 | Agrees: 65 and 100 mrad, same record rules, typed angle |
| [Start-angle procedure](../../procedures/start-angle.md) | Agrees. It puts the checks between start steps 4 and 5; edit J puts them at the end of step 4, so no step is renumbered |
| `RECOMMENDATION.md:115`, `STATUS.md:141`, VIRTUALJOINT lines 11, 55 and 101 | Stay true. They report runs without the check |
| `topics/RESETSTOP.md`, `VETO.md:83`, `MARKET.md:97` | Agree: a reset loses the motor turn |
| `topics/RESETSTOP.md:54` | Stays true, but says nothing of a slipped second sensor. `library/pages/PATCHREVIEW.md:81` has a correction for that line |
| `library/pages/BENCHDAY.md:93` and `:95` | Older proposals for the lines of edits O and P. Same content. Apply one, not both |
| `library/specs/virtual-joint-two.md` | A second joint with another gear, a later brake opening and a limit that is still to be tuned. **Do not copy 65 and 100 mrad into it** |
| `joint/outside/boards.py:112` | Still rounds without a limit. Its watcher compares at 65 mrad, but only once the brake is open |
| `topics/STOPBOARD.md` limits table | **Do not add rows by hand.** A test compares it with `studies/stopspec/limits.py`. The two limits belong there once the board program uses them |
| `library/pages/VIRTUALJOINT.md:71`, `library/pages/STOPBOARD.md:67` | Older correction lists for the same two paragraphs. The first changes another sentence. Edit J replaces the second |
| Field guide, rule 29 | "The saved-angle check is not built" becomes "built in the simulation only" after the test passes |

## 3. The test to write first

**In words.** Slip the joint sensor by exactly one motor turn while off. The arm did not move, so the record holds the *healthy* reading, where the arm really stands. The start must be refused and the arm must not move. Add it to `tests/test_joint_repairs.py`, class `Joined`, which already has the helper `go`.

```python
    # NOT RUN. A sketch.
    def test_a_saved_angle_refuses_a_slipped_sensor(self):
        """One motor turn is 2 pi / 15 = 0.419 rad. The slipped sensor reads 0.500; the arm stands, and was saved, at 0.081."""
        turn = math.tau / N; start = lambda slip, stand, saved: go('offset' if slip else None, slip, part='angle', t=0., job='lower', end=1., stand=[stand], records=[saved])
        for slip, stand, saved, why in (
                (turn,     .5 - turn,     .5 - turn,     'joint is not where it was saved'),
                (2 * turn, .5 - 2 * turn, .5 - 2 * turn, 'joint is not where it was saved'),
                (.2,       .3,            .3,            'motor and joint angle do not fit at start'),
                (0.,       .5,            None,          'no clean record of the joint angle'),
                (0.,       .5,            .5 + .12,      'joint is not where it was saved')):
            with self.subTest(why, slip=slip):
                r = start(slip, stand, saved); self.assertEqual(r.log[0][2], why); self.assertNotIn('started', [w for _, _, w in r.log])
                self.assertLess(np.ptp(r.trace['j0.q']), .005); self.assertLess(r.trace['j0.gates'].max(), .5)
        for saved in (.5, .5 + .08):
            r = start(0., .5, saved); self.assertIn('started', [w for _, _, w in r.log]); self.assertIsNone(r.stopped_t)
        r = start(turn, .5 - turn, .5); self.assertIn('started', [w for _, _, w in r.log])      # a hole, not a success: slip and arm movement cancel
```

**Before the change** it fails at once: `records` is an unknown argument.

**Expected by hand after it:**

| Start | Fit check | Memory check | Result |
|---|---|---|---|
| Slip of 1 turn | about 11 mrad twist (17.2 ÷ 1,614) + up to 5 half play + about 3 sensor = under 20: passes | 419 ± 3 mrad: over 100 | Refused |
| Slip of 2 turns | same | 838 mrad | Refused |
| Slip of 0.2 rad | 3.0 rad at the motor, just under half a turn (3.14). Twist can tip it over, but it reads 180 to 220 mrad either way | not reached | Refused |
| No record | passes | none | Refused |
| Arm moved 120 mrad | passes | 117 to 123 mrad | Refused |
| Healthy, or moved 80 mrad | passes | about 3 or 83 mrad | Starts |
| Slip + equal arm movement | passes | about 3 mrad | **Starts: known hole** |

The runs last 1.0 s because this job starts to move at 0.55 s. A shorter run could not show an arm that moves by mistake.

The refusal should come at the brake's release, 30 ms into the run. The sensors are first compared a few milliseconds after start. If a healthy machine is not ready by 30 ms, it will be refused with "not proven": move the release later, do not weaken the check.

**Keep the existing test** `test_a_sensor_that_slipped_by_one_motor_turn_while_off`. It passes no `records` and must still say "missed".

**Next, a separate run, not in this test:** 16 machines, both "slipped while off" faults, with records. That is 32 short fault runs; the healthy starts are more.

- **One-turn slips** (419 ± 50 mrad): from 0 to 16 refused, some by the fit check.
- **Other slips** (100 to 300 mrad): nearly all refused. One just above 100 mrad can pass both checks by hand. That is the known hole, not a bug.
- **100 healthy machines:** none refused.
- **The record must be the healthy reading,** so the start angle of the job minus that machine's slip. The slip is drawn inside `play.py` (`aim`), so read it from there. Saving the job's own start angle makes the check pass falsely.
- Do not use the scorer's millimetre columns. They compare a refused arm with a plan it never began.

## 4. What could go wrong, and how to undo it

| Trouble | What to do |
|---|---|
| **A needless refusal** after a night of cooling, creep or a load change | Record the reading. Do not raise a limit until ten overnight readings exist |
| **People type the angle the screen expects** | Take the typed angle first, show ours second |
| **A wrong record is trusted:** a slip while running, then a save | No save after an angle fault. The case with no fault raised is still open |
| **A stored old file** matches by chance | Save a counter and the "clean" mark with the angle |
| **A half-applied edit** | Edits A to I belong together. With C and D but not H, orders stop yet the brake opens, and the simulated arm falls. Q belongs with them, or a test fails |
| **Running jobs and stored work** | Any change in `joint/` changes the file fingerprint of its studies, and the piece store of `cases/report.py` starts empty. Apply it when no joint run is going, in one batch with the other joint edits. The locked prediction itself is not touched; its check already may list changed inputs (`topics/VIRTUALJOINT.md:279`) and will list these two files. Do not relock it |
| **The whole-leg model** has its own `orders` | It never compares. With `records` it refuses with "start check missing", on purpose. Leave `records` out there |

**Undo:** these folders are not in Git yet, so there is nothing to revert. Copy the eight files (`host.py`, `core.py`, `SPEC.md`, STOPBOARD, VIRTUALJOINT, COMMISSIONING, WHOLELEG, ROBOTPACK) and the test file before editing, and put the copies back. Because the check is off by default, leaving out `records` also restores today's behaviour.

## 5. The owner's decision

**Shall every brake stay closed until both angle checks pass, even though a power cut while a brake is open then means that a person reads the arm's scale, from outside its reach, and types the angle? (yes / no)**

A joint that was already parked keeps its clean record, so a power cut then asks nothing of anybody. The first start of a new joint, and a start after an angle fault, also need the typed angle.

## 6. What stays unproven until hardware

- How often magnets slip, and by how much. The angle report found no figure.
- Real play, stiffness and overnight movement. Play and stiffness here are guesses, so both limits are first values.
- Whether a person reads the scale well enough. By hand, an error up to 305 − 100 = 205 mrad (12°) still exposes a one-turn slip.
- Whether a record survives a power cut, and where it is stored.
- **Two holes remain.** A slip cancelled by an equal arm movement passes; only the scale shows it. A slip below about 65 + 43 = 108 mrad (43 mm at the hand) can pass too.
- The [start-angle procedure](../../procedures/start-angle.md) tests both sums on a rig without a motor. It does not test a loaded joint or a real brake.
- The check protects the arm's position. It is no reason to stand within reach.

## Changed after attack

*2026-12-23, by reading and hand sums. Nothing was run.*

**Held up.** Every quoted old text is in its file, once each on the line named. The 419, 168, 43, 85, 305 and 214 mrad or mm sums are right on their inputs. By reading, `records` reaches the rig through `play.run`, nobody else builds `Host` with a fourth argument, and with `records` left out no order changes. No page test looks at the sentences of edits J to P. The locked prediction file is not touched.

| Fault found | Correction |
|---|---|
| **A test would have failed:** the whole-leg page must name "older files of the joint" once a joint file changes | New edit Q |
| **Unsafe elsewhere:** the limits read as if they fit any 15:1 joint. A loaded leg can pass 65 mrad while healthy | Limited to this joint in part 1, edits A and J |
| **Missed place:** ROBOTPACK 210 gives the same unguarded instruction | New edit R |
| **Missed place:** the joint's own SPEC did not mention the check | New edit S |
| The code comment said that the fit check refuses a sensor value that is not a number. Line 38 stops with an error first | Comment moved to the saved value; limit stated |
| The record could be refreshed while parked, which would store a slip as truth | Edit K: once per stop, never while parked, only if the turn count was kept |
| The typed angle was offered only without a record, not after a memory refusal | Edit K, as start sequence 21 |
| Wins 2, 7 and 15 change the same lines. Win 7 would no longer find its text | Order and merged wording given |
| The owner's question said "each power cut" and "walks to the arm" | Only a cut with a brake open; read from outside the arm's reach |
| The 16-machine run promised too much for slips near 100 mrad, and did not say how to build the record | Expected result and trap written out |

**Not settled here.** The start sequence prints 42, 84 and 306 mrad where this page has 43, 85 and 305. It uses the sensor's typical error, this page the largest. No limit changes. I took the sensor, brake and gear inputs from the angle report and did not reopen the makers' sheets.
