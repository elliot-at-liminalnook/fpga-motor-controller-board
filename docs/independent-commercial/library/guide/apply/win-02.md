# Win 02: test each brake at 1.3 times its load

**Status: ready after a named decision.** The page edits fit the text as it stands. First decide section 5: a full push when due (at most 8 hours old), or at every start. As first written, every stop with a raised arm would have blocked the next start.

**Change one line from 17.3 N·m to 1.5 N·m net at the brake, move the test to a point where the drive has power, and repeat it at least every 8 hours or shift. Nine small text edits do it. No program runs this test yet.**

*2026-12-23, attacked and corrected the same day. PROPOSAL: no other file was changed. Desk study. Joint figures are hand sums or model inputs; nothing was built, run or measured.*

**Words.** *Net at the brake*: motor torque and the arm's weight, added up where the brake sits. *Full push*: the drive pushes slowly against the closed brake, up to 1.3 times the load. *Small push*: the same, but only enough to show that the brake closed. *Due*: no full push passed in the last 8 hours or shift, or a suspected slip, or work on the brake. *Handover*: at a planned stop, the drive passes the arm's weight to the brake.

## 1. The change and why

**In one sentence:** each brake must feel 1.3 times its own load, with the arm hanging, before the first move and again after 8 hours or a shift at the latest.

- **Why 1.3:** German accident insurers ask for it on vertical machine axes, with the test repeated after 8 hours or a shift at the latest ([DGUV FBHM-005](https://publikationen.dguv.de/widgets/pdf/download/article/4334), p. 9, items 2.2 and 2.3; local copy read). The [brake maker's leaflet](https://www.mayr.com/produkte/zusaetzliche-informationen/hinweise-und-empfehlungen-zum-statischen-bremsentest_en-rotation.pdf), p. 1, gives 1 to 1.3 and cites the insurers. That is one source, not two. For a robot arm it is our choice, not a shown duty.
- **Why "at the brake":** a level arm pushed *up* with 1.5 N·m loads the brake with only 1.5 − 1.15 = 0.35 N·m. A nearly dead brake passes.
- **Why move it:** the start order runs the whole test in step 2, with the drives in reset and the supply off. A drive without power cannot push.

**The sums**

| Step | Sum | Result |
|---|---|---:|
| Load at the brake | 17.3 ÷ 15 | 1.15 N·m |
| Full push | 1.3 × 1.153 | **1.50 N·m** |
| Current, data sheet motor | 1.50 ÷ 0.083 N·m/A | 18 A |
| Current, weakest motor we expect | 1.50 ÷ 0.0755 | **20 A** |
| The same 20 A in the strongest motor we expect | 20 × 0.0865 | 1.73 N·m, still allowed |
| Lowest brake torque the maker's leaflet then wants | 1.25 × 1.50 | 1.9 N·m |
| Brake, 60 to 80 °C | 4 × 0.9 | 3.6 N·m, enough |

The torque per ampere range, 0.0755 to 0.0865, is the estimate in [BENCHDAY](../../../topics/BENCHDAY.md) line 79. The brake figures are from mayr B.8981.EN, p. 15. The maker calls 4 N·m "very likely", not guaranteed.

**1.5 N·m belongs to this one joint.** Work out every other joint anew. A knee at 43 N·m would need 1.3 × 43 ÷ 15 = 3.7 N·m. The leaflet would then want a brake of at least 1.25 × 3.7 = 4.7 N·m, so the size 80 brake is too small for that test.

## 2. Every place to edit

Files are under `docs/independent-commercial/`. Each old text below was found exactly once in its file on 2026-12-23 at 18:31. Search for the text, because other sessions edit these files. Each edit replaces only the quoted words.

**Edit 1. `topics/STOPBOARD.md:255`, the main one**

- Old, first part: `at least the largest load it must hold, 17.3 N·m at the heavy joint.`
- New, after "Brake carries": `1.3 times the load it must hold: 1.5 N·m net at the brake for the heavy joint (1.3 × 17.3 ÷ 15). This full push is due before the first move, then at least every 8 hours or shift, after any suspected slip and after work on the brake.`
- Old, second part: `with the arm supported or close to a stop, and count gravity in.`
- New: `over about 2 s, with the arm hanging and nobody in reach, and hold it 1 to 5 s. Count gravity in: pushing a level arm up leaves only 0.35 N·m on the brake. Judge by measured current, about 20 A until this motor's torque per ampere is known. End the push if the motor turns more than 7° (a first value). A pass proves holding, not a short stop. **At every other start** a small push is enough if the arm hangs. It must be larger than the gear's friction, up to 0.48 N·m at the motor in our model; its size is open. A raised arm that stands still with its drive in reset already shows that the brake holds the load of that pose. Never push it up as a test.`
- The rest of the line stays.

**Edit 2. `topics/STOPBOARD.md:239` and `:240`, the order**

- Old: `2. The start test runs. Any failure stops here.`
- New: `2. The first part of the start test runs, with brakes closed and drives in reset: rails, power watcher, stop button, checksum, branch at 0 V. Any failure stops here.`
- Old: `3. Precharge through 15 Ω for 110 ms, then Q7.`
- New: `3. Precharge through 15 Ω for 110 ms, then Q7. The checks of the branch voltage, the clamp and the contactor belong here, with the drives still in reset. Open: dropping the contactor also cuts the board's own supply as drawn above.`

**Edit 3. `topics/STOPBOARD.md:242`, the order**

- Old: `5. Brakes open one at a time. Wait 0.6 s.`
- New, two lines:
  - `5. The rest of the [start test](#test-at-every-start) runs with the arm still on its closed brakes. Checks that reset a drive or cut the supply come first; then repeat steps 3 and 4 as needed. The brake push comes last, one joint at a time. Any failure resets that drive and stops the start.`
  - `6. Brakes open one at a time. Wait 0.6 s. Only now comes the small motion that both angle sensors must see.`
- Step 4 keeps its number, which [EASY-WINS](../EASY-WINS.md) item 14 uses.

**Edit 4. `topics/STOPBOARD.md:355`, the interval.** This line is about the supply cut, so add to it and change nothing.

- Find: `at least once per working day.`
- Add after it: `**The brake needs its own clock:** repeat its full push at least every 8 hours or shift, with the arm hanging. A joint that is overdue takes no new work except the move to that pose.`

**Edit 5. `topics/STOPBOARD.md:9` and `:361`**

- Old, line 9: `Only the test at the next start finds it.`
- New: `Only a push test, at the next start or when the full one is due, finds it. The board's program runs neither yet.`
- Old, line 361: `is found only at the next start.`
- New: `is found only by the next push test, which is not programmed yet.`

**Edit 6. `topics/STOPBOARD.md:261`, what the model did**

- Old: `Our model now runs every check above from pin readings,`
- New: `Our model now runs every check above from pin readings, except the full brake push,`
- [Win 14](win-14.md), edit M, changes the same words. If both are applied, write: `except the two angle checks and the full brake push,`.

**Edit 7. `RECOMMENDATION.md:117`**

- Old: `Test the brakes at every start.`
- New: `At every start, check that each brake has closed. Before the first move, and again within 8 hours or a shift, make it carry 1.3 times its load ([how](topics/STOPBOARD.md#test-at-every-start)).`

**Edit 8. `topics/BOARDFIRMWARE.md:222`**

- Find, at the end of the line: `the voltage before that switch.`
- Add after it: `The brake part needs a state that lets the drive push for up to 7.5 s against a closed brake, and ends the push at 7° of motor turn. Today's program only reacts at 0.05 rad of the joint, which is 43° of the motor. Its 10 s limit fits one full push per start, not two.`

**Edit 9. `topics/HOLDARM.md:48`, to stop a false contradiction**

- Find: `An earlier version reported a good brake.`
- Add after it: `This is about the handover, where the arm's weight is the test. In the push test of [STOPBOARD](STOPBOARD.md#test-at-every-start) the drive does the pushing, so there the arm should hang.`

### Does anything still contradict it?

I searched for 17.3, 22.5, "1.3 times", "start test", "next start", "every start" and brake tests in the main pages, the topics, the guide and the procedures.

| Place | Verdict |
|---|---|
| Other "17.3" in the main pages, and 17.28 in `joint/outside/data.py` | Leave. That is the load, not the test |
| `topics/STOPBOARD.md:1` (title), `:3`, `:131` | Leave. They report the simulated walk. They stay true because a small push remains at every start. Line 131 is generated from the results |
| `topics/BENCHDAY.md:35`, `:89` | Agrees: 3.6 N·m at the motor is a stricter, one-off test |
| `topics/HOLDARM.md:216` | Agrees. With two brakes, the insurers accept each alone at 1.0 times the load |
| [brake-torque](../../procedures/brake-torque.md) lines 46, 184, 247 | Agrees on 1.50 N·m |
| [joint-mechanics](../../specs/joint-mechanics.md) rows 28 and 29 | Agrees on 1.5. Its 2.8 N·m test is a separate one, for stopping. Row 28 also allows a near-level arm to be pushed *down*; see section 4 |
| [start-sequence](../../specs/start-sequence.md) 11 | Now agrees: the full push only when due |
| [pages/STOPBOARD](../../pages/STOPBOARD.md), rows for lines 239, 255, 9, 361 | Older proposals for the same lines. Apply these **or** those. Its row for 361 also adds a result about HOLDARM; that half still fits |

**After the edits, these status lines are out of date.**

| Line | Old | New |
|---|---|---|
| `library/guide/FIELD-GUIDE.md:182` | `asks for only 1.0 times.` | `now asks for 1.3 times, but no program runs it.` |
| `library/guide/FIELD-GUIDE.md:45` | `Minutes on the page, plus code` | `Page done; code still to write` |
| `library/guide/EASY-WINS.md:63` | `asks for 17.3 N·m, at start only. Write 1.5 N·m` | `asked for 17.3 N·m, at start only. It now asks for 1.5 N·m` |

The audits (`guide/motors.md`, `guide/safety.md`, `guide/testing.md`, `CONFLICTS.md`, `CHECK-USE.md`) are dated records. Leave them.

## 3. The code: write this failing test first

The page edits need no code. The first code step is one small function that works out the push and refuses a wrong pose. The program that really pushes is a later and larger job.

**In words:** a healthy sum gives 1.50 N·m. A level arm is refused. A planted brake that holds 1.2 N·m passes today's demand and fails the new one.

Add to `independent/commercial/tests/test_stopspec.py`, before its last line:

```python
# SKETCH, NOT RUN
class BrakePush(unittest.TestCase):
    LOAD = 17.3 / 15                                   # N.m at the brake
    def test_push_by_hand(self):
        self.assertAlmostEqual(L.brake_push(self.LOAD), 1.50, delta=.01)
        self.assertAlmostEqual(L.brake_push(self.LOAD, .10), 1.60, delta=.01)   # 5 degrees off hanging
    def test_wrong_pose_or_reading_is_refused(self):
        for g in (-self.LOAD, self.LOAD, float('nan')):
            with self.subTest(g), self.assertRaises(ValueError): L.brake_push(self.LOAD, g)
        with self.assertRaises(ValueError): L.brake_push(0.)
    def test_planted_weak_brake(self):
        held = 1.2
        self.assertGreater(held, self.LOAD)                # the old demand lets it pass
        self.assertLess(held, L.brake_push(self.LOAD))     # the new one does not
```

**Expected first result:** all three end in an error, because `limits.py` has no `brake_push`.

Then add to `independent/commercial/studies/stopspec/limits.py`, above its last block:

```python
# SKETCH, NOT RUN
def brake_push(load_nm, gravity_nm=0.):
    """Motor torque, N.m, so that the closed brake feels at least 1.3 x its load. DGUV FBHM-005 p. 9, item 2.3."""
    if not load_nm > 0: raise ValueError('no load given')
    if not abs(gravity_nm) <= .11: raise ValueError('arm not hanging: its weight may hide the brake')      # "not <=" also refuses a missing reading (nan)
    return 1.3 * load_nm + abs(gravity_nm)
```

| By hand | Sum | Expected |
|---|---|---:|
| Hanging | 1.3 × 1.153 | 1.499 N·m |
| 5° off | weight 1.153 × sin 5° = 0.10; 1.499 + 0.10 | 1.60 N·m |
| Level | 1.153 is above 0.11 | refused |
| Planted brake | 1.153 < 1.2 < 1.499 | old passes, new fails |

- **The 0.11 is a first value,** about 5.5° off hanging. It fits only this joint.
- **This sum does not prove the test.** It never sees a brake. The planted-brake line compares two numbers.
- **Do not touch `limits.json` or `walk.py`.** The locked prediction `joint/predictions/first-heavy-joint.json` stores a hash (a fingerprint) of both files. Any change makes its check report changed inputs. So add no row to the `LIMITS` table and no "weak" brake to the walk in this change. The walk's 128 breaks are also counted on the page. `limits.py` itself is not in that list, so the new function is safe.

**What the later program must show:** the planted 1.2 N·m brake is refused, a 3.6 N·m brake passes, and an arm that is not hanging is refused. A push of 2 s up, 5 s hold and 0.5 s down takes 7.5 s, inside the 10 s limit (`fw/decide.h:20`).

## 4. What could go wrong, and how to undo it

- **A raised arm cannot take the full push, so an overdue one cannot start.** Its brake must stay closed and the arm cannot come down. No "bring the arm down" order is written ([start-sequence](../../specs/start-sequence.md) 11). Until then, park the arm hanging before the 8 hours end. A suspected slip with the arm raised strands it too; that is the safe side.
- **Tempting way out, not adopted:** push a near-level arm *down* with 0.65 N·m ([joint-mechanics](../../specs/joint-mechanics.md) row 28). The brake then feels 1.15 + 0.65 = 1.8 N·m, less gear friction. If it slips, a raised load falls. That row belongs to a rig with a movable stop close below the arm.
- **A dead brake lets the arm move.** By hand, the 7° limit ends the push after 3.3 mm at the hand. The board's own limit is 0.05 rad, or 20 mm. Nobody may be in reach.
- **A good brake may be rejected.** The maker allows 5° of turn, plus play and twist. Our 7° is one reviewer's figure.
- **Two joints on one board do not fit in 10 s.** By hand two pushes with a 2 s hold plus one opening take 10.2 s ([review](../../specs/start-sequence-REVIEW.md) 10). With the full push only when due, test one joint per start. With a full push at every start, such a board could never start until each joint's time counts from its own turn.
- **Some start checks reset the drive or cut the supply.** Edit 3 puts them before the push.
- **The coil check must not open the brake of a loaded joint whose drive is off.** Edit 3 places it after the drive wakes. Its exact pulse is still open.
- **Wins 4, 7 and 14 also plan to edit STOPBOARD.** Apply one after the other, and search for the text each time.

**Undo:** put the old words from section 2 back, and delete the function and its test. These folders were not in Git when I looked, so `git checkout` will not restore them. First copy the four pages, the two guide files and the two code files.

**Check after applying:** `tests/test_documents.py` (links), `test_stopspec.py`, `test_boardfirmware.py` and `test_holdarm.py`. By reading their page checks, I found none on the words I change. Nothing was run.

## 5. The owner's decision

**Is a full push that passed less than 8 hours ago enough for a restart, and should a joint refuse new work once it is older than that?**

Advice: yes to both. It costs roughly 5 to 8 s per joint and shift.

- **What this gives up:** today's page asks for the load test at every start. A brake that weakens between two full pushes, but still passes a small one, stays hidden for up to 8 hours.
- **If a full push is wanted at every start:** cut the "At every other start" sentences from edit 1 and reword edit 7. Then no stop with a raised arm can be followed by a start, and two joints per board do not fit.
- **If the 8 hours are not wanted:** drop edit 4, and the 8 hours from edits 1 and 7. That departs from the insurers' guidance.

## 6. Unproven until hardware

- **That a brake on our joint holds 1.5 N·m,** new, warm, worn or greasy. No brake has been bought.
- **How much of the push reaches the brake.** Gear friction could take up to 0.48 N·m in our model. The brake would then feel 1.02, less than the 1.15 it must hold. Push once with the gear and once without.
- **The real torque per ampere.** Until it is measured, use 20 A, not 18.
- **The 7° limit.** Measure a good brake's turn first.
- **The size of the small push.**
- **Stopping.** A brake that just passes needs, by hand, 0.49 to 0.75 m at the hand to stop from 6 rad/s ([brakes](../../brakes/SECOND.md)). That needs its own test.
- **The gear and coupling.** With a hanging arm this push hardly loads them. If either breaks, a motor-side brake holds nothing.

## Changed after attack

All old texts, line numbers and sums were opened again. The 1.3, the 8 hours, the page numbers and the brake figures hold.

| What was wrong | Now |
|---|---|
| Edits 1 and 6 asked for the full push at every start, while section 4 spoke of 8 hours. Any stop with a raised arm would have blocked the next start, and two joints on one board could never start | Full push when due, small push at every start. Named as the owner's decision |
| Edit 2 tested the contactor before the branch had voltage, so nothing could be seen | Moved to step 3. The board's own supply sits behind the contactor; marked open |
| The small motion was asked for before the brakes open | Moved to step 6 |
| An overdue joint could not even move to its test pose | Allowed in edit 4 |
| Line 261 would have claimed the model ran the new push | New edit 6, merged with win 14 |
| Missed status lines: FIELD-GUIDE 45, EASY-WINS 63 | Added |
| The page allowed a later change of `limits.json` without a warning | That file and `walk.py` are locked by hash in the first prediction |
| `brake_push` accepted a missing reading (nan) and a load of zero | Refused, with tests |
| "All three fail" | They end in an error, which is not the same |
| The board's 0.05 rad limit was not translated | 43° at the motor, so the 7° limit needs new code |
