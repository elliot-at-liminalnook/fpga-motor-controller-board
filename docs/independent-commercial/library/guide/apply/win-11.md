# Win 11: glue the encoder magnet; lock and paint-mark the screws

**Status: ready.** The attack found four faults in the draft and they are corrected below. The choice of magnet in section 5 can follow later: the text is safe with either.

**Add three short steps to `topics/FIRSTJOINT.md`, before the first calibration, and one passage on brake screws to `PARTS.md`.** Today the build page has no gluing step, and a slipped magnet can make a motor push the wrong way.

*2026-12-23. Proposal only: no existing file was changed. Desk work: nothing was run, built or measured. Rules [13 and 11](../FIELD-GUIDE.md), [ranking](../EASY-WINS.md).*

**Words.** *Encoder magnet*: the small magnet on the motor's shaft that the drive reads to know the angle. *Pole pairs*: pairs of magnets inside the motor. *Threadlocker*: glue for screw threads. *Pre-coated screw*: a screw sold with dry threadlocker already on it. *Paint mark*: a line across screw head and part; if it breaks, the screw turned.

## 1. Why

- **The drive's maker requires it.** Every join between magnet and rotor needs adhesive; magnetic pull alone "will definitely not work" (moteus `docs/troubleshooting/calibration.md:25`).
- **It has happened, and calibration did not notice.** One moteus arm had a magnet that was never glued. The drive's own calibration passed, yet the rotor jumped against the command ([field report 2](../../field/reports.md)). This is one user's log.
- **Loose screws are common** in published robot repair records ([service plan](../../upkeep/service.md), findings 1 and 5).

**The ranking's 4.5° is for another motor.** FIRSTJOINT builds the small mj5208 joint, not the heavy M8325s joint. By hand:

| Motor | Pole pairs | No torque at | Full push backwards at |
|---|---:|---:|---:|
| mj5208, first joint | 7 (14 poles, moteus `docs/mpat.html:2777`) | 90 ÷ 7 = **12.9°** | 180 ÷ 7 = **25.7°** |
| M8325s, heavy joint | 20 (`PARTS.md:10`) | 90 ÷ 20 = **4.5°** | 180 ÷ 20 = **9°** |

## 2. The edits

Line numbers are those of 2026-12-23. Other proposals edit the same pages, so find each place by its text. [Win 6](win-06.md) and [win 19](win-19.md) also insert above `## Commands`: all sections fit there, in any order. [Win 8](win-08.md) and [win 13](win-13.md) add to PARTS and leave the text of edit C alone. Win 19 also changes the row of step 9, not these rows.

### Edit A. `docs/independent-commercial/topics/FIRSTJOINT.md`, after line 201

**Old text, stays:** `| 8. Fit guard, diode, capacitor, discharge resistor.` (start of the row)

**Insert these three rows below it.** The labels 8a to 8c keep the old numbers, because other text and a test refer to steps by number.

```
| 8a. **Supply unplugged at the supply, meter close to 0 V.** Glue the encoder magnet ([how](#magnet-and-screws-for-steps-8a-to-8c)). Let it cure for the time on the glue's own sheet. Then fit the drive board | The bare shaft turns freely by hand | It rubs or sticks: glue has run |
| 8b. **Still unplugged.** Tighten each screw with a torque wrench, lock its thread, then paint a line across head and part. Photograph the lines | Every line unbroken | A screw has no stated torque: write "unknown" and ask its maker. Do not guess |
| 8c. Magnet check, by hand on the bare shaft, **supply unplugged whenever a hand is on it** | A quarter turn reads as a quarter turn, within 10°. After five full turns the reading is back within 2° | Anything else: the magnet does not follow the shaft. **Do not calibrate** |
```

### Edit B. Same file, new section before line 215

**Old text, stays:** `## Commands`

**Insert above it:**

```
### Magnet and screws, for steps 8a to 8c

**A magnet that turns on its shaft makes the motor weak, then makes it push backwards.** The mj5208 has 7 pole pairs, so by hand 12.9° of slip leaves no torque and 25.7° reverses it fully. The heavy joint's M8325s has 20: there 4.5° and 9° are enough. **Passing calibration does not prove the magnet is fixed.** One user's unglued magnet passed.

1. Use a magnet magnetised across its diameter, such as the one the drive's maker supplies. **The one supplied with the n1 is rated to 70 °C.** With it, stop step 15 when the winding reaches 70 °C, not 80 °C. The maker also sells a 140 °C one.
2. Clean the faces. Glue every join: magnet to spacer, and spacer to rotor. The maker names superglue gel or epoxy.
3. Centre the magnet under the angle chip, with a gap of about 2 mm (1.5 to 2.5 mm). Keep glue off everything that stands still: one magnet was glued to its bracket too.
4. Paint one line across magnet, spacer and rotor. Mark the shaft and the frame too, for step 6.
5. Screws: use no split washers, and no bare set screw where torque passes. Use medium threadlocker on clean metal threads. Keep it off plastic, bearings and friction surfaces. Follow the curing time on its sheet.
6. **Magnet check, step 8c.** Each reading is taken like this: hands off, everyone out of reach, supply at 12 V with a 0.1 A limit, drive in mode 0. Write down `motor_position.sources.0.raw`. Then switch off, unplug, and check for 0 V before touching the shaft.
   - Read at the mark. Turn a quarter turn and read again. The change should be a quarter of `motor_position.sources.0.cpr`, up or down: 4,096 if that number is 16,384. Allow for the jump at a full turn.
   - Go back to the mark and read. Make five full turns **the same way**, stop at the mark and read once more. The two should agree within 2°, or 91 of 16,384.
   - Do not use `filtered_value` here. It may stand still until the motor has been calibrated. The 10° and 2° limits are our choice.
7. **Look at every line you can see after steps 10, 12, 14 and 15,** supply unplugged, arm on its lower stop. A broken line means stop. Find the cause, clean, glue or lock again and mark again. Then take the lever off and go back to step 8c.

If the drive board was taken off or moved, repeat 8c and calibrate again: the board's position counts as much as the magnet's.

This check shows that the magnet follows a slow turn by hand. It does not show how strong the glue is. The glue, threadlocker, wrench and curing time are not in the price or hours above.
```

### Edit C. `independent/commercial/joint/outside/PARTS.md`, line 18

**Old text:** `it weakens the gear. None of it is drawn yet.`

**New text:**

```
it weakens the gear. None of it is drawn yet. **Screws that hold the brake's rotor disk to its hub: pre-coated M3, class 8.8, 1.1 N.m** (B.8981.EN, item 12, size 80: pp. 12, 16, 23, 24). The maker says not to use a product such as Loctite there, because it can reach the friction linings. The torque is its recommendation, to be checked for our hub and for the coating. The magnet of the motor's angle sensor is glued to the motor's rotor, never behind the gear.
```

The screws that hold the brake's body are other items: M3 at 1.1 N·m or M4 at 2.6 N·m, depending on the version (items 8 and 11, p. 16). Do not mix them up.

**Do not make the matching change in `data.py:20`.** That file is part of the checksum of the locked joint prediction (`joint/predict.py:29`). A word there would look like a changed model. `PARTS.md` is not in that checksum, because only code files are.

### Edit D. `docs/independent-commercial/topics/BENCHDAY.md`, after line 48

This is the page for the heavy joint, where slip matters most. The place is outside the tables that `report.py` rewrites.

**Old text, stays:** `- **Weigh the arm first.**` (start of the bullet)

**Insert below it:**

```
- **Before step 0, check the magnet and the screws,** supply unplugged: glue cured, magnet check passed on the bare motor, every paint line unbroken ([how](FIRSTJOINT.md#magnet-and-screws-for-steps-8a-to-8c)). On this motor 4.5° of magnet slip leaves no torque and 9° reverses it.
```

### Edit E. `docs/independent-commercial/library/upkeep/service.md`, line 42

This line would otherwise allow wet threadlocker on the brake.

**Old text:** `new screws or fresh threadlocker`

**New text:** `new pre-coated screws, or fresh threadlocker (never wet on the brake rotor)`

### Status lines to change afterwards

Paths are under `docs/independent-commercial/library/guide/`.

| File and line | Old text | New text |
|---|---|---|
| `FIELD-GUIDE.md:133` | `The coated rotor screws are not yet named.` | `The coated rotor screws are named in PARTS.` |
| `FIELD-GUIDE.md:142` | `**Our status: missed** on the build pages.` | `**Our status: followed on paper** in FIRSTJOINT, steps 8a to 8c.` |
| `mechanics.md:51` | `but neither it nor PARTS names the coated rotor screws. **Fix:** one line in each. A few dollars, 15 minutes.` | `and PARTS names the coated rotor screws.` |
| `mechanics.md:79` | `**OUR STATUS: missed on the build pages.**` | `**OUR STATUS: followed on paper** in FIRSTJOINT, steps 8a to 8c.` |
| `mechanics.md:79` | `` `topics/FIRSTJOINT.md` lacks a gluing step. **Fix:** add it. A few dollars, 15 minutes plus curing. `` | Delete. Keep the sentence about `angle/SECOND.md` |

Four comparison pages also call this missed: `robot-mjbots-quad.md:191` and `:246`, `robot-openarm.md:20`, `robot-berkeley-lite.md:165`, `COPY-FROM-OTHERS.md:32` and `:34`. They record what was true on their date. Leave them, or add "done on paper by win 11".

### Contradictions looked for

- **Slip angles agree.** The pages that say 4.5° mean the 20-pair motor.
- **Heat: closed by the text.** FIRSTJOINT step 15 stops at a winding temperature of 80 °C, but the n1's magnet is rated to 70 °C. Edit B stops at 70 °C with that magnet. While the winding is the source of heat, the magnet should not be hotter than it. That is reasoning, not a measurement.
- **Another gap, not fixed here:** the stop board's start checks cannot see a slipped motor magnet ([start-angle](../../procedures/start-angle.md)). Glue makes the fault rarer; it does not detect it.

## 3. The test to write first

This is a page change, so the test reads the page, as `tests/test_first_steps.py` already does. It guards the text, not the glue.

**In words:** steps 8a to 8c exist, come before step 9, and say "unplugged". The page gives the right angles for both motors and names the reading that works before calibration. PARTS names coated screws.

```python
# NOT RUN. For independent/commercial/tests/test_first_steps.py; uses its T, TOP and row()
class MagnetAndScrews(unittest.TestCase):
    def test_glue_comes_before_calibration(self):
        t = T['topics/FIRSTJOINT']; a, b, c, d = [row('topics/FIRSTJOINT', n) for n in ('8a', '8b', '8c', 9)]
        self.assertTrue(t.index(a) < t.index(b) < t.index(c) < t.index(d))
        for r in (a, b, c): self.assertIn('unplugged', r)
        self.assertIn('Glue', a); self.assertIn('paint', b); self.assertIn('Do not calibrate', c); self.assertIn('sources.0.raw', t)
    def test_slip_angles(self):
        t = T['topics/FIRSTJOINT']
        for pairs, none, back in ((7, '12.9°', '25.7°'), (20, '4.5°', ' 9°')):
            self.assertAlmostEqual(90 / pairs, float(none[:-1]), delta=.05); self.assertAlmostEqual(180 / pairs, float(back[:-1]), delta=.05)
            self.assertIn(none, t); self.assertIn(back, t)
    def test_brake_screws(self):
        p = (TOP / 'joint/outside/PARTS.md').read_text(); self.assertIn('pre-coated M3', p); self.assertIn('1.1 N.m', p)
```

**Expected before the edits, by reading:** the first test stops with `StopIteration`, because no row starts with `| 8a. `. The second fails at "12.9°". The third fails at "pre-coated M3".

**Expected after:** all three pass. By hand, 90 ÷ 7 = 12.857 and 180 ÷ 7 = 25.714, both within 0.05 of the printed figures. The existing tests should still pass: `row(…, 8)` looks for `| 8. `, which does not match `| 8a. `, and the link test finds the new heading. That link test does not read BENCHDAY, so check the link of edit D by eye. Also run `test_benchday.py`.

## 4. What could go wrong, and how to undo it

| Risk | What to do |
|---|---|
| Glue runs and fixes the rotor to the frame | Step 8a: turn the shaft by hand after curing, unplugged |
| The magnet is glued firmly in the wrong place. One user's was, and it passed both the hand-turn check and a slip test | Centre it before the glue sets. Compare the calibration table with a healthy motor's |
| The check passes, but the glue lets go later, hot or after a knock | The paint line and item 7. Neither sees a slip while the joint runs, so nobody is ever within reach |
| Threadlocker reaches plastic or a brake lining | Pre-coated screws at the brake rotor. No liquid near it |
| A broken paint line under the drive board is hard to see | Use a small mirror or a camera. If the board comes off, repeat 8c and calibrate again |

**To undo the text:** revert the one commit. No program reads the new lines, apart from the new test. **To undo the glue:** not looked up. Practise on a spare magnet first.

## 5. The owner's decision, not needed before the edit

**Shall the first joint use the 140 °C magnet instead of the 70 °C one supplied with the n1: yes or no?**

I advise yes. Its price, and whether its size fits our spacer, were not checked. With "no", step 15 ends at 70 °C.

## 6. What stays unproven until hardware

- **That any glue holds** at our temperatures and knocks. The glue's own heat limit was not looked up.
- **How hot the magnet gets** beside a warm winding.
- **That the magnet check works as written.** It comes from reading the code; nobody has tried it. The shaft mark limits it: 2° is about 1 mm at an assumed radius of 30 mm.
- **What 2° means for torque, by hand:** cos(7 × 2°) = 0.97 on the mj5208, but cos(20 × 2°) = 0.77 on the M8325s. The heavy motor deserves a finer mark.
- **The tightening torque of the motor's own screws.** We have no figure for the mj5208 or for the M8325s's M3 ring.
- **That 1.1 N·m suits our brake hub and a coated thread.** The maker calls it a recommendation, and the hub is not drawn.
- **How often magnets slip.** We found single reports, not a rate.

**Sources opened:** moteus `docs/troubleshooting/calibration.md` lines 19 to 49, `docs/reference/configuration.md`, `docs/reference/encoders.md:17` and `fw/motor_position.h`; mayr B.8981.EN (23/11/2023) pp. 12, 16, 23, 24; Loctite 243-SG sheet (August 2009), which states its strength on M10 steel screws after 24 h at 22 °C; our own pages linked above. The user's log was read through our field report, not reopened. The split-washer rule rests on [the field guide](../FIELD-GUIDE.md), rule 11.

## Changed after attack

1. **The check used a reading that can stand still before calibration.** The draft read `filtered_value`. While the pole count is 0, the drive's set-up routine returns early (`fw/motor_position.h:684-687`) and never sets that filter (line 784 on), so the value moves only at power-on. A live reading would have made a good magnet look loose. `raw` is filled in anyway. We did not check which pole count an n1 has when it arrives.
2. **The 10° limit was too loose alone.** On the M8325s 9° already reverses the motor. A second check, five turns the same way and back within 2°, lets a creeping magnet add up its error.
3. **Step 8a said "unplugged" but contained a powered check.** The powered part is now its own step, 8c, after the screws are tight, with 12 V, a current limit and hands off.
4. **The expected test failure was wrong.** With round brackets, Python turns the `StopIteration` into a `RuntimeError`. The test now uses a list.
5. **The heat conflict is closed in the text,** not only listed.
6. **The brake screws are now tied to the maker's item 12,** with p. 24. The body screws are different, and one kind needs 2.6 N·m.
7. **Missed places added:** `mechanics.md:51` and four comparison pages. The change to `mechanics.md:79` no longer deletes a useful cross-reference.
8. **Going back after a broken line** now says to take the lever off first, because step 9 is for a bare motor.

**Checked and kept:** both slip tables, the old texts of edits A to E, the magnet's 70 and 140 °C, the gap, the brake screw torque, and the warning about `data.py`.
