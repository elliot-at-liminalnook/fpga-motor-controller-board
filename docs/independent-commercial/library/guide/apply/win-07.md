# Win 07: at every enable, aim at the measured angle first

**Status: ready after a named decision.** The owner must choose "refuse" or "glide" when the arm stands far from the plan (section 5). The code below was corrected by hand and has not been run. Copy the files before editing: these folders are not in Git.

*2026-12-23. A proposal: no existing file was changed and nothing was run. Results marked "by hand" or "by reading" are not test results. Line numbers are as read today; find the text, not the number.*

## 1. The change and why

**The first order after every enable is the angle the drive reports now, with speed 0 and gravity torque. If that is more than 65 mrad from where the plan stands, stay there and refuse the job.**

- *Enable*: the moment the drive starts to push. *Plan*: the angles the robot computer wants over time. *mrad*: a thousandth of a radian, 0.057°.
- **Why:** a target 20° away asks for 400 N·m/rad × 0.349 rad = 140 N·m.
- **One such order is not enough.** The next comes 2 ms later. If it jumps to the plan, the kick is only 2 ms late. So the code must glide to the plan, or stay.

**Two corrections to [EASY-WINS](../EASY-WINS.md), item 7** (by reading):

1. **Wrong line.** `host.py:41` works out the torque sent in advance. Line 39 picks the planned angle and line 42 sends it.
2. **The bigger danger is a target nearer than 12°.** The position fault trips above 0.5 motor turn, which is 180° ÷ 15 = 12° at the joint.

| Old target away | Motor turns | Torque asked for | What our model should do today |
|---:|---:|---:|---|
| 20° | 0.83 | 140 N·m | Fault 49 at once. At start-up the brake is still closed, so the arm should not drop. It drops only if the brake is already open |
| 10° | 0.42 | 70 N·m | **No position fault.** The motor pushes hard |

**Do not count on fault 49 in a real drive.** It trips at once only when the drive's own path planner is off.

- Our model switches the planner off for every order (`openstack/twin/twin.cpp:31`, `adapters/moteus/adapter.cc:182-183`).
- With the planner on, the drive starts from where it stands and moves its target smoothly (`vendor/moteus/fw/bldc_servo_position.h:680-700`). The error stays small, so nothing trips.
- By hand, at the advised 100 rad/s², 20° then takes 2 × √(0.349 ÷ 100) = 0.12 s. The peak is √(0.349 × 100) = 5.9 rad/s, or 2.4 m/s at a hand 0.4 m out.
- An emulated drive did move like this: three full motor turns to an old position ([RESETSTOP](../../../topics/RESETSTOP.md), rule 1).

**The brake may not save us either.** The motor's ceiling is about 60 A × 0.083 N·m/A × 15 = 75 N·m. A target 10° *below* a level arm loads the brake with about 53 from the motor and 17 from gravity: 70 N·m. The maker promises at least 4 N·m at the shaft, so 60 at the joint, and 10 % less when hot (`joint/outside/brake.py:3`). **A brake at that minimum can be dragged through.** One at the top of its range (+75 %, 105 N·m) holds. Friction is left out.

*Sources:* fault test `vendor/moteus/fw/bldc_servo_control.h:1365-1371`; code 49 `vendor/moteus/fw/error.h:53`; limit `joint/outside/data.py:35`; brake opens at 0.03 s, `joint/host.py:15`; brake stays shut without health pulses, `joint/outside/boards.py:87-92`. Code reading, medium confidence until run.

**What already does this.** `openstack/interface/bot.py:56-72` switches on "where each joint stands". [Start sequence](../../specs/start-sequence.md), requirement 16, asks for it too. The model and the restart list lag behind.

**"Old sums cleared" needs no code.** moteus clears its position sums while stopped (`bldc_servo_control.h:800-806`), and our integral gain is 0.

## 2. Every place to edit

### A. `independent/commercial/joint/host.py`

**After line 6.** Add:

```python
START_OFF, FADE_S = .065, .1                                       # rad between plan and motor at the first order, above which the job is refused (library/angle/SECOND.md, row 3: twist, play and sensor); s to glide from the measured angle to the plan. OUR CHOICES
```

**Line 25.** Old: `self.at = None; self.silent = False` (end of the line). New:

```python
self.at = None; self.silent = False; self.refused = False; self.here = [None] * len(machines); self.off = [0.] * len(machines); self.since = [0.] * len(machines)
```

**Before line 29.** Old: `def orders(self, t, reports, angles):`. Put this method in front of it:

```python
    def want(self, i, t):
        """The plan, begun where the motor stood at the first order. Too far away: stay where it was measured."""
        o = self.off[i]
        if not abs(o) <= START_OFF: return self.here[i], 0., 0.
        q, v, a = self.job.plan(i, t); p, dp, ddp = minjerk((t - self.since[i]) / FADE_S)
        return q + o * (1 - p), v - o * dp / FADE_S, a - o * ddp / FADE_S**2
```

**Line 34.** Old: `self.halt = [self.job.plan(i, t)[:2] for i in range(len(self.N))]`. New:

```python
self.halt = [self.want(i, t)[:2] for i in range(len(self.N))]
```

Without this, a stop after a refusal would jump to the plan.

**Line 38.** Keep it. Add after it, at the same indent:

```python
                self.here[i] = (reports[i].pos_rad - self.zero[i]) / N; self.off[i] = self.here[i] - self.job.plan(i, t)[0]; self.since[i] = t
                if self.halt is not None: self.halt[i] = self.here[i], 0.                                                 # first heard after a stop: stay
                if not abs(self.off[i]) <= START_OFF: self.refused = True; self.told = t if self.told is None else self.told      # the other joints slow down, as after any stop
```

**Line 39.** Old: `if self.halt is None: q, v, a = self.job.plan(i, t)`. New:

```python
            if self.halt is None: q, v, a = self.want(i, t)
```

**Lines 40 to 42 stay.** Line 41 then takes gravity at the ordered angle by itself.

**Why 65 mrad.** A healthy motor stands off the joint by gear twist, half the play and sensor error. [Angle](../../angle/SECOND.md), row 3, adds 21.4 + 15 + 5.5 = 42 mrad and keeps a 65 mrad limit. That sum needs the zero set midway between readings loaded both ways. This fits the 17.3 N·m joint only: a leg at 60 N·m on the softest gear twists 60 ÷ 807 = 74 mrad.

**Why 0.1 s.** The first order goes out within about 5 ms, and the earliest move starts at 0.12 s (`joint/cases/work.py:13`). At 65 mrad the glide peaks at 1.875 × 0.065 ÷ 0.1 = 1.2 rad/s. Its torque sent in advance peaks at 5.77 × 0.065 ÷ 0.1² × 0.308 kg·m² = 11.6 N·m, plus gravity 17.3. That is 29 of the 75 N·m available.

### B. Pages

Paths are under `docs/independent-commercial/`, except SPEC.md.

| File and line | Old text (find this) | New text |
|---|---|---|
| `topics/STOPBOARD.md:241` | "so its position is set again from the output angle before any position order." | "so its position is set again from the output angle before any position order. **The first order is then the position the drive reports, sent as a number, with speed 0 and gravity torque.** If that is over 65 mrad from the plan's start, the job is refused and the brake stays closed." |
| `topics/RESETSTOP.md:52` | "treat any reset as a loss of position, and require a fresh start." | "treat any reset as a loss of position, and require a fresh start. Set the turn again, then make the first order the measured position, never the old target." |
| `independent/commercial/joint/SPEC.md:28` | "The robot computer sends every 2 ms." | "The robot computer sends every 2 ms. Its first order is the motor's measured angle; it glides to the plan in 0.1 s, or refuses the job if they are over 65 mrad apart." |
| `library/guide/EASY-WINS.md:44` | "A jump or a dropped arm: 20° of old target asks for 140 N·m" | "A jump: 10° of old target asks for 70 N·m and trips no position fault" |
| `library/guide/EASY-WINS.md:80` | "Change `independent/commercial/joint/host.py:41`, which sends the planned angle," | "Change `independent/commercial/joint/host.py:39`, which picks the planned angle," |
| `library/guide/EASY-WINS.md:80` | "Then simulate an old target 20° away." | "Then simulate old targets 10° and 20° away." |
| `library/guide/EASY-WINS.md:80` | "**Expect a fault, not a jump.**" | "**Expect a fault at 20° and a hard push at 10°.** A real drive with its own path planner on may swing to either without a fault." |
| `library/guide/EASY-WINS.md:80` | "So the arm would drop until the brake grips." | "At start-up the brake is still closed, so the arm should stay. With the brake open it would drop." |
| `library/guide/control.md:38` | "sends the *planned* angle (`joint/host.py:41`)" | "sends the *planned* angle (`joint/host.py:39`)" |

**Only after A, B and the test are done:**

- `library/guide/FIELD-GUIDE.md:276`: "but names no first target" becomes "and now names the measured angle as first target; simulated only".
- `library/guide/control.md:38`: "missed at restart" becomes "followed in the simulation only", and the two sentences about the model and the restart list go.

**Meets other proposals on the same lines:**

- **[Win 14](win-14.md), edit J, replaces the same sentence in STOPBOARD 241.** After it, our old text is gone. Then add only our two new sentences at the end of item 4.
- **Win 14, edit C, inserts code after `host.py:38` too.** Put our three lines first, then its block. Its edit D changes the last line of `orders`; ours does not. Its edit B changes the start of line 25, ours the end.
- `library/pages/STOPBOARD.md:67` proposes a third text for line 241. Win 14's edit J covers it.
- [Win 02](win-02.md) edits `topics/STOPBOARD.md` 239, 242 and 255, not 241. No clash.
- `library/code-joint/FIXLIST.md`, F3, changes `host.py:40`. No clash.
- **FIXLIST F4b becomes partly out of date.** It says that the computer orders the job's own start angle (`host.py:39-42`). Its shifted comparison job still works, because the gap is then small.

### C. Searched, and left alone

I searched for `host.py`, "first order", "first target", "old target", "position order", "stay here", "loss of position" and "fresh start" in `docs/independent-commercial` and `independent/commercial`, without vendor and build folders.

- **`studies/wholeleg/rig.py:63-75`** has its own copy of `orders`, which starts at the plan. Its docstring calls it "joint/host.py with two sums of its own", so the two will differ. Leave it for a second step: 65 mrad is too tight for a loaded leg.
- **`studies/holdarm/hold.py:102`** builds on `Host` and gets the change. `tests/test_holdarm.py:75` sets `zero` by hand; `off` is then 0 and its orders stay the same (by reading).
- **`library/specs/order-format.md:157`** refuses a first order over 50 mrad from the *measured* angle. Ours differs from it by 0. The 65 mrad is measured against the *plan*, so the two do not conflict.
- **`library/angle/SECOND.md:45`** lists "stay here" as an empty number (NaN). The later start sequence chose a real number, because the stop board cannot check an empty one. This page follows the later one.
- `topics/PACKAGE.md:142` already says that orders with their own path must switch the drive's planner off. Still right.
- `topics/FIRSTJOINT.md:211`, `topics/WATCHDOG.md:146`, `MARKET.md:97` and `VETO.md:83` say "position lost, start fresh". Still right.

## 3. The failing test to write first

**In words.** Put the arm 20° below the plan's start, then ask the robot computer for orders. No drive library is needed, so it is light. Add it to `independent/commercial/tests/test_joint_repairs.py`, in a class *without* the "library is built" condition.

```python
# NOT RUN. Sketch only.
class FirstOrder(unittest.TestCase):
    def orders(self, motor, times):                     # motor: joint-side angle of the motor, rad
        from independent.commercial.joint.host import Host
        h = Host(JOBS['hold'], [data.heavy()], [data.heavy()]); r = [types.SimpleNamespace(pos_rad=motor * N, fault=0)]
        return h, [h.orders(t, r, [(t, motor)])[0][2] for t in times]

    def test_far_away_it_stays_where_it_is(self):
        for deg in (10, 20):
            at = .3 - math.radians(deg); h, o = self.orders(at, [k * 2e-3 for k in range(100)])      # the refusal stops the plan at the second order, so this covers the stop too
            for c in o: self.assertAlmostEqual(c['pos_rad'], at * N, places=6); self.assertEqual(c['vel_rad_s'], 0.)
            self.assertAlmostEqual(o[0]['ff_nm'], G * math.cos(at) / N, places=6); self.assertTrue(h.refused)

    def test_healthy_twist_glides_away(self):
        h, o = self.orders(.316, [k * 2e-3 for k in range(60)]); p = [c['pos_rad'] / N for c in o]
        self.assertFalse(h.refused); self.assertAlmostEqual(p[0], .316, places=6); self.assertAlmostEqual(p[25], .308, places=6); self.assertAlmostEqual(p[-1], .3, places=6)
        self.assertLess(max(abs(a - b) for a, b in zip(p, p[1:])), .7e-3)

    def test_a_late_answer_does_not_lift_the_arm(self):
        """Job 'lower' is half way, at 0.25 rad, when the drive first answers. The arm still stands at 0.5."""
        from independent.commercial.joint.host import Host
        h = Host(JOBS['lower'], [data.heavy()], [data.heavy()]); c = h.orders(.75, [types.SimpleNamespace(pos_rad=.5 * N, fault=0)], [(.75, .5)])[0][2]
        self.assertAlmostEqual(c['pos_rad'], .5 * N, places=6)

    def test_one_refusal_does_not_throw_the_other_joint_back(self):
        from independent.commercial.joint.host import Host, Job
        m = [data.heavy(), data.heavy()]; h = Host(Job('two', [.3, .3], [[(0., .4, .7)], []], .9), m, m); R = lambda q: types.SimpleNamespace(pos_rad=q * N, fault=0)
        h.orders(0., [R(.3), None], [(0., .3), None]); far = .3 - math.radians(20)
        a = h.orders(.2, [R(.5), R(far)], [(.2, .5), (.2, far)]); b = h.orders(.202, [R(.5), R(far)], [(.2, .5), (.2, far)])
        self.assertAlmostEqual(a[0][2]['joint_rad'], .5, places=6); self.assertLess(abs(b[0][2]['joint_rad'] - a[0][2]['joint_rad']), .004)
        for x in (a, b): self.assertAlmostEqual(x[1][2]['joint_rad'], far, places=6)
```

**Expected by hand** (job "hold" starts at 0.3 rad, ratio 15, load 17.28 N·m):

| Case | Today | After |
|---|---|---|
| 20° below: joint at 0.3 − 0.34907 = −0.04907 rad | Order 0.3 × 15 = 4.500 rad. **Fails** | −0.04907 × 15 = **−0.736 rad**, every time |
| Torque sent in advance, 20° | 17.28 × cos(0.3) ÷ 15 = 1.101 N·m | 17.28 × cos(0.04907) ÷ 15 = **1.151 N·m** |
| 10° below: joint at 0.12547 rad | 4.500 rad. **Fails** | **1.882 rad** |
| Healthy, motor 16 mrad ahead | First order 0.300 rad at the joint. **Fails** | 0.316, then 0.308 at 50 ms, then 0.300 |
| Largest step between two healthy orders | 0 | 1.875 × 0.016 ÷ 0.1 s × 2 ms = **0.60 mrad** |
| Late first answer, plan at 0.25, arm at 0.5 | 0.25 × 15 = 3.75 rad. **Fails** | 0.5 × 15 = **7.5 rad** |
| Two joints, the second refused at 0.2 s | Second joint sent to 0.3 rad. **Fails** | First joint moves on by at most 1.875 × 0.4 ÷ 0.4 s × 2 ms = **3.75 mrad**, then slows |

`h.refused` does not exist today, so those lines fail too.

**An existing test that should survive.** `test_a_sensor_that_slipped_by_one_motor_turn_while_off` also slips the sensor by 0.2 rad and expects "motor and joint angle disagree" first. After the change the arm is also 0.2 rad off its order, over the 0.10 limit. By reading, the old message still wins: `studies/watcher/watcher.c:45-58` counts crossed answers before it is armed, but path errors only afterwards. Run this test first.

**Experiment card: the whole joint.**

- **Question:** does the arm stay still when it wakes 10° or 20° from the plan?
- **Why it matters:** the test above checks orders, not motion.
- **Method:** `core.run` with job "hold" and `stand=[.3 - x]`, for x = ±10° and ±20°, before and after the change. Needs the built drive library.
- **Expected today:** 20°: fault 49, brake stays closed, hand moves under 5 mm. 10°: no fault 49, motor near its limit, and the hand moves about 0.175 × 0.4 m = 70 mm. The board may not stop it. Its motion rules wake at 0.15 s, and with a natural speed of √(400 ÷ 0.308) = 36 rad/s the arm has mostly arrived by then.
- **Expected after:** no fault. Hand moves under 10 mm in all four.
- **Would change our minds:** the arm moves after the change, or 10° is harmless today.
- **Load:** light, four short runs each way. **Priority:** high.

## 4. What could go wrong, and how to undo it

- **Stored results go stale.** Every healthy run starts a little differently. The report's piece store and the locked prediction both use a checksum of `host.py`, so the prediction check will say that inputs changed. Do not relock it. Make this edit together with F3 and win 14, when no joint run is going, and rerun once.
- **One fault group changes.** "Joint angle sensor slipped otherwise while off" should now mostly be refused before the plan starts. The planted slips begin at 0.1 rad, so twist can hide a few under 65 mrad. That makes us look better, so say it beside `topics/VIRTUALJOINT.md:55`, and rewrite line 118 ("only once the brake was already open") after the rerun. The whole-turn slip should stay missed in 16 of 16.
- **A healthy joint could be refused** if its gear is softer than assumed, or its zero was set with the load on one side. It is a failed start with the arm held. Measure twist and play, then set the limit.
- **The model is kinder than the page.** Its brake opens at 0.03 s even after a refusal, and the drive holds the arm. The page asks for the brake to stay closed. Win 14 closes this gap in the model only for its own two checks.
- **The model has no restart.** Reset is final there (`joint/SPEC.md:103`), so this tests power-up only. Real software must forget turn, offset and old target at every enable, and use an answer newer than that enable.
- **Undo:** `independent/` and `docs/independent-commercial/` are not in Git, so nothing can be reverted. Before editing, copy `host.py`, `test_joint_repairs.py`, `SPEC.md` and the pages in table B. Put the copies back to undo.

## 5. The owner's decision

**If the arm stands more than 65 mrad (3.7°, 26 mm at the hand) from the plan's start, should the robot refuse to move until a person asks again?** Yes or no.

I advise yes. "No" would mean a slow glide over any distance, through whatever stands in the way. The code above is written for "yes".

## 6. What stays unproven until hardware

- **That the measured angle is true.** A slip of one whole motor turn (24°) looks perfect to this check. Only win 14 can catch it.
- **That the real drive holds still at the hand-over,** when the brake opens and gear play closes.
- **The 65 mrad limit.** Twist and play are borrowed or assumed values.
- **What a real moteus does at 10° and 20°,** with its path planner on and off, and whether a closed brake slips.
- **Restart under load,** with a real reset and real bus delays.

*Rule 28 is rated strong for the target, though mostly from one project's fixes ([field guide](../FIELD-GUIDE.md)). I did not reopen the ODrive changelog. I did open the moteus text: an empty position means "wherever you are right now" (`vendor/moteus/docs/guides/control-modes.md:20`).*

## Changed after attack

1. **Late answer (made the joint less safe).** The first code ordered "job start + offset" after a refusal. If the drive first answered in mid-move, that was not the measured angle. In job "lower" it would have aimed 0.25 rad above the arm, 100 N·m. It now stores and orders the measured angle.
2. **Several joints (less safe).** One refused joint threw every other joint back to its start angle, 0.2 rad in the new test. The others now slow down as after a stop.
3. **First answer after a stop.** Such a joint was sent to the plan. It now stays.
4. **Fault 49 is not a safety net.** It trips at once only with the drive's path planner off, as in our model. Added the swing by hand and the emulated three-turn case.
5. **Brake.** 60 N·m is the maker's minimum, not a middle value. The dragging claim is limited to that.
6. **Undo was wrong.** "Revert the one commit" cannot work: Git tracks no file in either folder.
7. **Win 14 clash.** Its edit J removes the sentence that we look for. Order and wording given.
8. **Missed places.** "Expect a fault, not a jump" in EASY-WINS, the status line in `control.md`, and `PACKAGE.md:142`.
9. **10° forecast.** The board probably does not stop that swing, because its motion rules wake at 0.15 s.
10. **Tests.** Two added, for points 1 and 2. One existing test named as the likeliest to break.

Checked and kept: all old texts in table B match the files; the 140, 70, 75, 1.101, 1.151, 1.882, 0.60 and 74 figures; codes and limits against the source. Not checked: the ODrive changelog, and anything that needs a run.
