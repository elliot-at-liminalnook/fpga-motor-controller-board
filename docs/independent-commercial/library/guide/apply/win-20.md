# Win 20: run two corner machines, weakest brake and strongest brake

**Status: ready.** The study, its test and the page sentence need no decision. Section 5 only decides how the results are used. The code was read, not run.

**Add one small study that plays two extreme machines on purpose. Do not edit `data.py`. By hand, the weakest hot brake (2.8 N·m) lets the hand travel about 210 mm. Our nominal machine gives 103. The strongest brake puts about 165 N·m on the gear.**

*2026-12-23. PROPOSAL: no existing file was changed and nothing was run. Every joint number is a hand sum or our simulation, never a measurement. Line numbers are from this date, so search for the old text.*

**Words.** *Corner machine*: a simulated machine with several bad values at once. *Grip time*: from switching the brake coil off until the brake gives 90 % of its torque. *Frozen*: the drive's program hangs, its outputs go off, and only the brake stops the arm. *Inertia*: resistance to starting or stopping a turn. *Flange*: the torque sensor between gear and arm.

## 1. The change and why

**Play a drive that freezes at 4.7 rad/s, the fastest point of the job "lower", on two machines. One has the weakest, slowest brake. The other has the strongest.**

- **Each answers another question.** The weak brake shows how much room a stop needs. The strong brake shows what the gear, shaft and flange must survive.
- **Random machines rarely show either.** The draw goes from 3.6 to 7.0 N·m (`joint/outside/data.py:40`), so it can never reach 2.8. It also uses the light arm of 0.18 kg·m².
- **The maker allows both ends.** Nominal 4 N·m, up to 75 % more, and 30 % less from 100 to 120 °C (mayr B.8981.EN, 23/11/2023, p. 15, notes 1 and 2, opened). So 4 × 0.7 = **2.8 N·m** and 4 × 1.75 = **7.0 N·m**.
- **2.8 is not a guaranteed minimum.** Note 3 on that page says 4 N·m is very likely but cannot be guaranteed. The sheet gives no figure above 120 °C.
- Rule 5 of the [field guide](../FIELD-GUIDE.md). *Evidence: strong for combining bad values, medium for these brake values.*

### Three corrections to the ranking page

1. **Half of the weak corner has already been run.** `test_a_hot_brake_stops_later` plays 4 against 2.8 N·m, and the hand moves 29 mm further. [VIRTUALJOINT](../../../topics/VIRTUALJOINT.md) line 297 says so. Missing are the slow grip, the real arm and the strong brake.
2. **It need not wait for the scoring repair.** This study reads the furthest point of the hand and the highest gear torque. It does not use the comparison with a planned stop, which is what most repairs concern ([plan](../../specs/virtual-joint-two.md), section A). So the job is small, not medium. This comes from reading the code, not from a run. [CONFLICTS](../../CONFLICTS.md) card 7 says "repair the scoring first" for a wider study that locks a new prediction. That order stays right for the prediction.
3. **"Strongest with the fastest grip" may not be the worst pair for the gear.** A slow grip gives the arm more time to speed up. By hand the two differ by under 1 % in speed at full grip. So the study plays the strong brake at both grip times.

**This is not a new idea in the project.** Test T26 of the plan already asks for 2.8 N·m at 28 ms and the strongest brake at 19.4 ms with the real arm. [QUEUE](../../QUEUE.md) job 4 and CONFLICTS card 7 ask for the gear torque at several speeds. This study is a first, small part of them. It does not close them: they also ask for rest, 2 and 3 rad/s, and for a 78 N·m brake.

## 2. Every place to edit

### 2a. New file `independent/commercial/studies/corners/corners.py`

Add an empty `__init__.py` beside it. **Why not in `joint/`:**

- `joint/predict.py`, `inputs()`, stores a checksum of `data.py` with the locked prediction. A changed or new `.py` file there shows up as "inputs changed".
- `joint/cases/report.py`, `state_of()`, names stored results after all program files in `joint/`. One new file there makes the next full run repeat everything.

Code, **not run**:

```python
"""Corner machines: the weakest and the strongest brake the maker allows, with a weight at the hand. OUR SIMULATION. SPDX-License-Identifier: MIT

    independent/commercial/bin/light python3 -B -m independent.commercial.studies.corners.corners

A corner is chosen, not drawn: it says how far the model goes, never how often. Brake: mayr B.8981.EN p. 15, notes 1 and 2.
Grip: studies/stopspec/circuits.json, 24.28 to 31.85 ms; 19.4 is 24.28 with the maker's -20 % (library/specs/virtual-joint-two.md, no. 15)."""
import copy, json, math, time
from pathlib import Path
import numpy as np
from ...joint import core
from ...joint.cases import scoring, work
from ...joint.outside import data
from ...joint.parts import Fault
T, HALF = .75, 25e-6                                    # s, top speed of 'lower'; half of core.H
OLD, REAL = data.J_LINK, data.G / 9.81 * .4             # kg m2: today's arm; the same weight torque, all at the hand
WEAK, USUAL, STRONG = 4 * .7, 4., 4 * 1.75              # N.m at the motor
FAST, MID, SLOW = 19.4e-3, 28e-3, 31.85e-3              # s
RUNS = {'old arm, usual brake': (OLD, USUAL, MID), 'old arm, hot brake': (OLD, WEAK, MID), 'real arm, usual brake': (REAL, USUAL, MID),
        'long stop': (REAL, WEAK, SLOW), 'hard stop, fast grip': (REAL, STRONG, FAST), 'hard stop, slow grip': (REAL, STRONG, SLOW)}


def machine(j, nm, grip_s):
    m = data.heavy(); m['brake'].update(nm=nm, grip_s=grip_s)
    if j != data.J_LINK:                                # damping follows the inertia, as in data.heavy()
        m['load']['j'] = j; whole = j + data.J_ROTOR * data.RATIO**2
        m['joint']['conf']['servo.pid_position.kd'] = 1.4 * math.sqrt(data.KP * whole) / data.RATIO**2 * math.tau
    return m


def play(name, h=core.H):
    m = machine(*RUNS[name]); r = core.run(work.JOBS['lower'], machines=[m], nominal=[copy.deepcopy(m)], faults=[Fault('frozen', T, 'drive', 'hang')], h=h)
    z = scoring.score(r); after = r.trace['t'] >= T
    speed = abs(float(np.interp(T, r.trace['t'], r.trace['j0.qd'])))            # rad/s when the fault strikes
    return dict(moved_mm=z['moved_mm'], gear_nm=float(np.abs(r.trace['j0.gear'][after]).max()), speed_rad_s=speed, noticed_ms=z['noticed_ms'], grips_ms=z['brake_grips_ms'], held=bool(z['held']))


def main():
    rows = {n: play(n) for n in RUNS}; rows.update({n + ', half step': play(n, HALF) for n in ('long stop', 'hard stop, fast grip')})
    d = dict(label='OUR SIMULATION, chosen corners, not a range and not a rate', made_utc=time.strftime('%Y-%m-%d %H:%M', time.gmtime()), rows=rows)
    f = Path(__file__).parent / 'results/corners.json'; f.parent.mkdir(exist_ok=True); f.write_text(json.dumps(d, indent=1) + '\n'); print(json.dumps(d, indent=1))


if __name__ == '__main__': main()
```

`nominal=` matters. Without it the robot computer still plans for the light arm. Load: light, eight short runs.

**Expect a branch cut in the log.** The board resets a frozen drive and cuts the branch if the arm still moves about 9 ms later (`studies/stopspec/walk.py:123` to 125, by reading). That does not change the distance here, because the motor is already off. In a robot it also brakes the other joints on that branch.

### 2b. Page text, now

**`docs/independent-commercial/topics/VIRTUALJOINT.md:297`.** Old text, to find it:

```text
By our test a stop at top speed then takes 29 mm more.
```

New:

```text
By our test a stop at top speed then takes 29 mm more. With a slow grip and a real weight at the hand as well, the hand moves about 210 mm instead of 103 (hand sum, not simulated, and not a worst case). The strongest brake stops sooner but puts about 165 N·m on the gear, also by hand. That is over the 150 N·m last limit of the 100 N·m flange.
```

After the run, put the simulated numbers in place of the two hand sums and change the words in brackets.

**If [win 5](win-05.md) is applied, change one of its phrases too.** Its new section in VIRTUALJOINT says "With the weakest brake, two hand sums give 146 against 108". That sum used 4 N·m at the motor (60 at the joint) and 28 ms ([true arm](../../followup/true-arm.md)). Next to our 210 mm the page would name two different "weakest" brakes. Write "With a 4 N·m brake" there. `EASY-WINS.md:75` has the same phrase and needs the same change.

### 2c. Status lines, only after the run

All in `docs/independent-commercial/library/guide/`.

| File and line | Old text | New text |
|---|---|---|
| `FIELD-GUIDE.md:89` | `The simulated brake never falls below 3.6 N·m; hot, it may give 2.8.` | `Random machines never fall below 3.6 N·m. Two chosen corners now play 2.8 and 7.0 with a real arm.` |
| `simulation.md:58` | `but its brake never falls below 3.6 N·m.` | `but its brake never falls below 3.6 N·m; a separate study plays the corners.` |
| `EASY-WINS.md:116` | `The model's brake never falls below 3.6.` | `The random machines never fall below 3.6; one test already tried 2.8 on the light arm.` |
| `EASY-WINS.md:116` | `Do it after the scoring is repaired, which is why I call it medium. Affects` | `It reads only distance and gear torque, so it need not wait for the scoring repair. It is a new study and leaves alone` |
| `EASY-WINS.md:57`, two cells of the row for item 20 | `Medium` and `4 × 0.8 × 1 ÷ 2 = **1.6**` | `Small` and `4 × 0.8 × 1 ÷ 1 = **3.2**` |

The last row must go in together with the row before it, or the page calls the job both small and medium. The table is sorted by score, so the item then moves up. Leave its number 20 alone, because other pages use it.

### 2d. Does another page then contradict this?

I searched for 2.8, 3.6, 42, 54 and 105 N·m, "hot brake", "weakest" and "strongest" in both folders, without vendor, build and data folders.

| Place | Says | Verdict |
|---|---|---|
| `joint/outside/data.py:40` | Draw from 3.6 to 7.0 N·m | **Leave.** Its checksum is locked. The plan widens the draw later, in its step 4 (requirement 16) |
| `tests/test_joint_outside.py`, `test_units_stay_in_the_stated_ranges` | 3.6 to 7.0 | Leave. True for the random draw |
| `joint/outside/PARTS.md:22` | 42 N·m at the joint at its weakest, still holds | Agrees |
| `joint/outside/PARTS.md:20` | 105 N·m by hand with the strongest brake | That is where the brake slips, not the peak. [Win 8](win-08.md) adds the 165 |
| `library/guesses/rank.md:58` | Hot brake alone: 129 mm | Agrees with the simulated 103 + 29 = 132 |
| `library/reality/SECOND-2.md:46` | Load at the hand, 42 N·m: 195 mm | Agrees. That is a 28 ms grip without gear twist, so 201 with it; ours is 31.85 ms and 211. The 208 in the same row is an older sum with another friction rule |
| `library/guesses/SECOND-3.md:78` | 142 and 218 mm for 2.8 N·m | Another hand method. It reads high for the light arm: the simulation gives 132 |
| `library/guesses/SECOND-3.md:115` | 152 N·m peak | Another hand method. Hence the wide band below |
| `library/specs/virtual-joint-two.md:259` (T26) | 75 and 195 mm | Agrees. Motor side only: add 21 and 6 mm of twist to get 96 and 201 |
| `library/QUEUE.md:39`, `library/CONFLICTS.md:399` | Same question, more speeds, 116 to 165 N·m | Leave both open. After the run, link the result there |
| `library/guide/motors-CHALLENGE.md:284` | 2.8 N·m from 3 rad/s: 108 mm | Another speed and the light arm. Leave |
| `topics/BENCHDAY.md:89` | A brake must hold 3.6 N·m to pass | No clash. A bench brake that passes is stronger than this corner on that day, at that temperature |
| VIRTUALJOINT, locked prediction | 81 to 114 mm | Leave. It is the middle 90 % of random machines with the light arm |

[Win 5](win-05.md) also edits VIRTUALJOINT and adds a checked way to describe an arm. The two fit together. If win 5 is in first, build the real arm with its `heavy(load=...)`.

## 3. The test to write first

New file `independent/commercial/tests/test_corners.py`. **It must fail today,** because the study does not exist.

### Expected, by hand

Method from the [plan](../../specs/virtual-joint-two.md), test T17: free fall for 75 % of the grip time, half torque for the rest, then full torque. Level arm, 17.28 N·m, 4.69 rad/s, hand at 0.4 m. Friction takes 0.609 N·m plus 11.9 % of the gear torque.

**Worked example, long stop.**

1. Real arm: 17.28 ÷ 9.81 × 0.4 = 0.705 kg·m². Effective inertia: 0.128 + 0.881 × 0.705 = 0.749.
2. Fall: (0.881 × 17.28 − 0.609) ÷ 0.749 = 19.5 rad/s² for 23.9 ms. That is 0.118 rad, up to 5.16 rad/s.
3. Half torque: slows at 8.5 rad/s² for 8.0 ms. That is 0.041 rad, down to 5.09 rad/s.
4. Full torque: 2.8 × 15 = 42 N·m slows it at (42 + 0.609 − 15.22) ÷ 0.749 = 36.6 rad/s². 5.09² ÷ (2 × 36.6) = 0.354 rad.
5. Sum 0.513 rad × 400 mm = 205 mm. Gear twist (42 − 17.28) ÷ 1,614 = 15 mrad adds 6 mm. **Total 211 mm.**

| Run | Arm, kg·m² | Brake, N·m | Grip, ms | Hand moves, by hand | Highest gear torque, by hand | Accept |
|---|---:|---:|---:|---:|---:|---|
| Old arm, usual brake | 0.18 | 4.0 | 28 | already simulated: 102.9 mm | already simulated: 84 N·m | ±1 mm, ±2 N·m |
| Old arm, hot brake | 0.18 | 2.8 | 28 | 132 mm; already simulated: 102.9 + 29 | - | ±2 mm |
| Real arm, usual brake | 0.705 | 4.0 | 28 | 148 mm | 116 N·m | ±10 %, ±15 % |
| **Long stop** | 0.705 | 2.8 | 31.85 | **211 mm** | 83 N·m | ±10 %, ±15 % |
| **Hard stop, fast grip** | 0.705 | 7.0 | 19.4 | 96 mm | **165 N·m** | ±10 %, 140 to 190 |
| Hard stop, slow grip | 0.705 | 7.0 | 31.85 | 121 mm | 165 N·m | ±10 %, 140 to 190 |

- **Gear torque** follows [true arm](../../followup/true-arm.md), finding 7: free-fall torque + 2 × (steady − free-fall). Long stop: steady 17.28 + 0.705 × 36.6 = 43.1, so 3.5 + 2 × (43.1 − 3.5) = 83.
- **Hard stop:** the brake starts to slip at 120 N·m in the gear, and the arm swings on: 102 + √(18² + 59²) = 164.
- **How far to trust this:** the distance method gives 103 and 132 mm where our simulation gave 102.9 and about 132. The torque method gives 83 where it gave 84. All three checks used the light arm. For the real arm the method is untested.
- **Expect the long stop a little under 211.** The sum keeps the arm level, but it swings 0.5 rad down, where the weight pulls less.

Sketch, **not run**:

```python
"""Two corner machines against hand sums. OUR SIMULATION, nothing about hardware. SPDX-License-Identifier: MIT"""
import unittest
from independent.commercial.joint.outside import data
from independent.commercial.studies.corners import corners as c


class Corners(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.r = {n: c.play(n) for n in c.RUNS}

    def test_values_are_the_makers(self):
        """mayr B.8981.EN p. 15: 4 N.m, +75 %, -30 % above 100 C. All weight at the hand: 17.28 / 9.81 x 0.4 = 0.705 kg m2."""
        self.assertAlmostEqual(c.WEAK, 2.8); self.assertAlmostEqual(c.STRONG, 7.); self.assertAlmostEqual(c.REAL, .705, delta=.001)

    def test_old_arm_gives_the_old_numbers(self):
        a, b = self.r['old arm, usual brake'], self.r['old arm, hot brake']
        self.assertAlmostEqual(a['moved_mm'], 102.9, delta=1.); self.assertAlmostEqual(a['gear_nm'], 84., delta=2.); self.assertAlmostEqual(b['moved_mm'] - a['moved_mm'], 29., delta=1.)

    def test_the_strike_is_the_one_we_meant(self):
        """1 rad in 0.4 s peaks at 1.875 / 0.4 = 4.69 rad/s. The board may not act before the fault, and the brake must have the grip time we asked for."""
        for n, (_, _, grip_s) in c.RUNS.items():
            with self.subTest(n): r = self.r[n]; self.assertAlmostEqual(r["speed_rad_s"], 4.69, delta=.2); self.assertTrue(0 < r["noticed_ms"] < 1); self.assertAlmostEqual(r["grips_ms"] - r["noticed_ms"], 1e3 * grip_s, delta=1.)

    def test_distances_by_hand(self):
        for n, mm in (('real arm, usual brake', 148), ('long stop', 211), ('hard stop, fast grip', 96), ('hard stop, slow grip', 121)):
            with self.subTest(n): self.assertAlmostEqual(self.r[n]['moved_mm'], mm, delta=.10 * mm); self.assertTrue(self.r[n]['held'])

    def test_gear_torque_by_hand(self):
        for n, lo, hi in (('real arm, usual brake', 99, 133), ('long stop', 71, 95), ('hard stop, fast grip', 140, 190), ('hard stop, slow grip', 140, 190)):
            with self.subTest(n): self.assertTrue(lo < self.r[n]['gear_nm'] < hi, self.r[n])

    def test_half_the_step_changes_nothing(self):
        for n in ('long stop', 'hard stop, fast grip'):
            h = c.play(n, c.HALF)
            for k in ('moved_mm', 'gear_nm'): self.assertAlmostEqual(h[k] / self.r[n][k], 1., delta=.01)

    def test_the_random_machines_are_untouched(self):
        """The study must not change what heavy() hands to others."""
        before = data.heavy(); c.machine(c.REAL, c.WEAK, c.SLOW); self.assertEqual(data.heavy(), before)


if __name__ == '__main__': unittest.main()
```

**Plant the bug once:** leave out the line that sets the arm's inertia. The long stop must then come out near 144 mm by hand and fail its band of 190 to 232.

**If a number falls outside its band,** do not widen the band. Find out first whether the sum or the model is wrong.

### Experiment card

- **Question:** how far does the hand go, and how much torque reaches the gear, at the two ends of the brake maker's range?
- **Why it matters:** room, end stop, shaft and flange are sized from it.
- **Method:** the eight runs above.
- **Expected by hand:** 211 mm and 165 N·m.
- **Would change our minds:** a long stop under 150 mm, close to the usual brake's 148. Then the brake's heat hardly matters. Or a hard stop under 120 N·m, the safe limit of the 100 N·m flange. That would reopen the flange question. It would not clear the flange, because gear stiffness and damping are estimates.
- **Load:** light. **Priority:** medium, before the shaft or flange is ordered.

## 4. What could go wrong, and how to undo it

| Risk | Answer |
|---|---|
| Somebody reads a corner as "the worst case" | It is not. A brake with grease, a stuck coil switch or a 49 ms grip is worse. By hand, 2.8 N·m at 49 ms gives about 260 mm |
| Somebody reads it as a probability | Corners are chosen. The file's label says so |
| The two corners are mixed | They cannot be one machine on one day: 7.0 is a cold brake, 2.8 a hot one. Keep separate rows |
| A distance is used as clear space for people | Nobody stands within reach of a powered joint, whatever the number |
| 4.7 rad/s is taken for the highest speed | It is not. The healthy job "fast down" peaks at 6.25 rad/s. The same sum then gives about 330 mm for the long stop, a little high because the arm swings far below level. A runaway can be faster still: the board model trips only at 10 rad/s |
| The other inputs stay in the middle | Half the friction adds about 4 mm for the light arm ([rank](../../guesses/rank.md)). Gear stiffness moves the peak: 122 against 152 N·m by one hand sum with a soft shaft |
| "Held" comes out false because the arm still rings | The model has little damping. Look at the trace before calling it a failure |
| The code has a slip, since it was only read | The first two rows repeat known results, so they catch most mistakes |

**Undo:** delete the folder `studies/corners/` and `tests/test_corners.py`, and take back the sentences in 2b and 2c. On the current branch these folders are not tracked by Git, so copy the edited pages first. No stored result, checksum or locked file is touched.

## 5. The owner's decision

**Should room and parts be sized for at least these two corners, at the highest speed the joint is allowed, instead of from the middle 90 % of random machines? Yes or no.**

I advise yes. "At least", because neither corner is a worst case: a 49 ms grip or a faster move goes further. The price is a stronger shaft and flange, or a lower top speed on the bench. By hand, about 2 rad/s keeps the gear torque near 100 N·m ([true arm](../../followup/true-arm.md), finding 7). [Win 8](win-08.md) asks for that speed limit, so decide both together. The runs themselves need no decision and cost $0.

## 6. What stays unproven until hardware

- **The torque of a real brake,** cold, hot, new and worn. The maker's figures are not guarantees.
- **How hot the brake gets** beside the motor. Nobody has measured it, so 2.8 N·m may never happen or may happen often.
- **The real grip time.** Our 31.85 ms rests on an estimated coil inductance and the maker's ±20 %. 19.4 ms is our own scaling.
- **Gear stiffness, play and damping.** They decide the peak torque, and all are estimates.
- **The real arm.** No arm is designed; 0.705 kg·m² puts all the weight at the hand.
- **What the gear, shaft and flange survive.** The study gives a load, not a strength.

**Not checked:** no code here was run. The 31.85 and 49 ms come from our own pages. The 84 N·m is quoted from `PARTS.md:20`; I assume it is the same run as our first row. The maker lists 20 ms for size 80, typically ±20 %, as mean values at the nominal torque (B.8981.EN p. 18, opened). So the times of a much stronger or weaker brake are not given.

## Changed after attack

| Was | Now | Why |
|---|---|---|
| "210 mm instead of 98" | 210 instead of 103 | 98 is the middle of 40 random machines with stronger brakes. The matching nominal machine moves 102.9 mm (`joint/SPEC.md`) |
| New page sentence gave 165 N·m alone | It names the flange's last limit of 150, and says 210 mm is not a worst case | A reader could have taken both numbers as safe to design to |
| 4.7 rad/s called the top speed | The peak of one job. "Fast down" reaches 6.25 rad/s, about 330 mm by hand | Room sized at 4.7 is too small for the faster job |
| Decision: size from the two corners | Size for at least these corners, at the highest allowed speed, together with win 8 | A longer grip or a faster move goes further than either corner |
| A hard stop under 120 N·m would keep the flange | It would only reopen the question | A simulation with guessed stiffness cannot clear a part |
| Clash with win 5 not seen | Its "weakest brake, 146 mm" must become "4 N·m brake", also in `EASY-WINS.md:75` | Two different brakes had the same name on one page |
| `EASY-WINS.md:57` left at "Medium", 1.6 | Listed in 2c | Line 116 would have said the opposite |
| T26, QUEUE job 4 and CONFLICTS card 7 not named | Named, and left open | They ask the same question more widely. CONFLICTS wants the scoring repaired first |
| "208 with twist" | 201 with twist | 208 is an older sum with another friction rule, not the twist |
| Test did not check the strike itself | New test for speed, notice time and grip time | A board stop before the fault, or an ignored grip time, could have passed unseen |
| Undo: take back the sentences | Copy the pages first | They are untracked on the current branch |

**Held up:** the mayr figures on p. 15 and p. 18, reopened. All old texts in 2b and 2c. The sums for 211, 148, 96, 121, 144, 83 and 116, worked again. For 165 I re-added only the last step, 102 + √(18² + 59²) = 164. By reading, the imports, names and damping line fit the present code. No file in `joint/` changes, so the locked prediction and the stored results stay valid.

**Not checked:** nothing was run, so the new test's tolerances (0.2 rad/s and 1 ms) are guesses. The 330 mm is a level-arm sum: 0.155 + 0.053 + 0.604 = 0.812 rad × 400 mm = 325, plus 6 of twist.
