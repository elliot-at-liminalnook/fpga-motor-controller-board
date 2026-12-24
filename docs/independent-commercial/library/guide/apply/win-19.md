# Win 19: write down Kv, and ask why when it is more than 10% off

**Status: ready after a named decision.** The edits match today's pages. The owner must first choose what happens between 10% and 25% off (section 5), because the maker's own figures suggest that a hard stop at 10% would often stop a good motor.

**Change one table row and add one short section in FIRSTJOINT, plus one sentence in MEASURE. No program, setting or locked prediction changes. Compare with 304, the figure our prediction uses, not with a shop's label.**

*2026-12-23. Proposal only: no other file was changed. Nothing was run, built or measured. Item 19 of [EASY-WINS](../EASY-WINS.md), rule 33 of the [FIELD-GUIDE](../FIELD-GUIDE.md).*

**Words.** *Kv*: motor speed in turns per minute for each volt, here the peak voltage between two motor wires. *Kt*: torque per ampere, here per peak ampere in one phase. *Calibration*: the maker's program that spins the motor and stores its Kv in the drive. *Standard deviation*: the usual size of the scatter around the average.

## 1. The change and why

**At step 9, calibrate three times and write down each Kv. More than 10% off: check the set-up. More than 25% off: stop.**

The drive never measures torque. It computes Kt = 8.27 ÷ Kv. For 304 that is 8.27 ÷ 304 = 0.0272 N·m/A.

**Example by hand.** The motor is really 304, but the drive stores 365, which is 20% high. The drive then thinks each ampere gives 8.27 ÷ 365 = 0.0227 N·m, so it sends 20% too much current. The motor pushes 1.2 times the torque ordered, until a current limit steps in. The drive's own torque reading still looks right.

| Evidence | Type | Confidence |
|---|---|---|
| Kt comes from Kv alone: `vendor/moteus/fw/bldc_servo.cc:317-324` | Code reading | High |
| A broken set-up can still report success. A grossly wrong Kv is one of the two main signs: `vendor/moteus/docs/troubleshooting/calibration.md:65` | Maker's guidance | High |
| Each run stores its own Kv in the drive, so the last run counts: `moteus_tool.py:2676` and the `conf_write` near the end of `do_checked_calibrate` | Code reading | High |
| Five motors on several boards, four runs for each pair, against an oscilloscope, 24 V. Average error 7%, standard deviation 10%, worst 40%. The maker also says nearly always within 25%, often within 5%. [Maker's post](https://blog.mjbots.com/2025/04/24/improving-motor-constant-calibration-in-moteus/) | Measured by the maker | Medium: read through a page summary, and not split by motor |
| The mj5208 is 304, in that post and in `vendor/moteus/docs/mpat.html:2770` | Maker's figure | High that the maker uses it |
| Our later step and touch tests noticed 20% low torque on only 7 of 24 made-up joints: `topics/FIRSTJOINT.md:155` | Our simulation | Medium |

**Why 10% to ask?** It is our choice. It is close to the ±10% on torque per ampere that the first prediction allows (`studies/firstjoint/predict.py:21`, `kt_share`, itself marked "design judgment"). Exactly, ±10% on Kt is a Kv of 304 ÷ 1.1 = 276 to 304 ÷ 0.9 = 338. We use the simpler 274 to 334.

**Why 25% to stop?** The maker says its results are nearly always inside that. Outside it, a fault is more likely than scatter.

**Why not stop at 10%?** Take the maker's 10% standard deviation, a bell curve and no average error. Then about 32% of single runs fall outside ±10%, but only about 1% outside ±25%. If the 7% average error always went the same way, it would be about 43% and 4%. This is a rough **estimate**: the figures mix five very different motors, and the mj5208 alone may do better.

**Why 304 and not the shop's label?** A search summary of one reseller's listing gave 330. The listing could not be opened, so 330 is **unverified**. If it is right, a healthy 304 motor is already 7.9% below its label (304 ÷ 330 = 0.921).

## 2. Every place to edit

Find each place by its text. Other proposals in this folder may move the line numbers.

### A. `docs/independent-commercial/topics/FIRSTJOINT.md`, line 202 (step 9)

**Old:**

```
everyone out of reach | Spins both ways, then stops | Grinding, heat, fault |
```

**New:**

```
everyone out of reach. Do it three times and write down each Kv ([how](#kv-at-step-9)) | Spins both ways, then stops. For an mj5208, Kv between 274 and 334 | Grinding, heat, fault. **Kv more than 10% off: check the set-up first. More than 25% off: go no further** |
```

By hand: 304 × 0.9 = 273.6 and 304 × 1.1 = 334.4.

### B. The same file, after line 213

**Find (stays as it is):** `**The helper of step 11 is not in our price or hours.**`

**Insert below that paragraph, with an empty line before and after:**

```
### Kv at step 9

**Kv is motor speed per volt. The drive works out torque from it, so a wrong Kv makes every torque wrong by about the same share.** The calibration program can finish without an error and still be wrong.

1. Read `"kv"` in the report that the program prints. It also saves the report as `moteus-cal-….log`. A run that ends in an error gives no reading: switch off and find the cause.
2. Judge the middle of the three values, and also the last one, because the drive keeps the last. Compare both with the figure your prediction uses. For the mj5208 that is the maker's 304. A shop may print another number.
3. **Both within 10% (274 to 334): go on.** If only the last is outside, calibrate once more. If that one is outside too, treat it as off.
4. **More than 10% off: suspect the set-up before the motor.** Look for something touching the rotor, a loose or badly placed magnet, a poor solder joint, the wrong motor. Switch off and check for 0 V before you touch anything. Mend it and do the three runs again.
5. **Still 10 to 25% off, with nothing found:** keep the low current limit of step 8 and go no further than step 12. There, compare the drive's torque with known weights, averaged over lifting and lowering. More than 10% apart: stop.
6. **More than 25% off (below 228 or above 380): stop here.** Ask someone with motor-drive experience. Our [oscilloscope procedure](../library/procedures/winding-and-kt.md), part 3, is **not yet approved for use**, and its pass figures are for another motor, the M8325s.
7. **Never type the label's Kv into the drive to get past this step.** That hides the fault.
8. **Do not calibrate again after step 12 without repeating it.** Each run stores a new Kv, so it changes the torque you have just checked.

The 10% is our choice. The 25% is the maker's "nearly always". One of its tests was 40% off, so a good motor can fail. A pass does not prove the torque either: step 12 still checks it with known weights.
```

By hand: 304 × 0.75 = 228 and 304 × 1.25 = 380.

### C. `docs/independent-commercial/MEASURE.md`, line 70 (safety step 6)

**Old:** `Refit the lever afterwards.`

**New:**

```
Write down the Kv it reports. If it is more than 10% off, follow [these steps](topics/FIRSTJOINT.md#kv-at-step-9) before you go on. Refit the lever afterwards.
```

### D. Only after A to C are in: lines in the guide

| File | Old | New |
|---|---|---|
| `library/guide/FIELD-GUIDE.md:311` | `question a Kv more than 10% off its label.` | `question a Kv more than 10% off the figure you planned with.` |
| `library/guide/FIELD-GUIDE.md:316` | `**Our status: half missed.** The motor is bare, but the pass sign is only "spins both ways".` | `**Our status: followed on paper.** Step 9 of FIRSTJOINT now records Kv. Never tried on hardware.` |
| `library/guide/EASY-WINS.md:114` | `whose pass sign is only "spins both ways".` | `whose step 9 now records Kv.` |
| `library/guide/calibration.md:24` | `compare Kv with the label, three runs.` | `compare Kv with the figure you planned with, three runs.` |
| `library/guide/calibration.md:25` | `**OUR STATUS: half missed.** The motor is bare, but the pass sign is only "spins both ways, then stops" (`topics/FIRSTJOINT.md:202`).` | `**OUR STATUS: followed on paper.** Step 9 of FIRSTJOINT now records Kv. Never tried on hardware.` |
| `library/guide/calibration.md:26` | The whole "Smallest fix" line | Delete: it is done, and it sends the reader to a procedure that is not approved |

### Checked, and left alone

- **`topics/BENCHDAY.md`, 0.0755 to 0.0865 N·m/A.** This is the larger M8325s, and it is judged from the drive's power reading, not from the calibration's Kv. Do not swap one for the other.
- **`library/procedures/winding-and-kt.md`.** Its ±5% pass is for an oscilloscope. Ours is wider because the drive's own method is rougher. The two do not conflict.
- **`library/procedures/drive-off-time.md`, step 24,** calibrates an M8325s without recording Kv. That test orders and times current, not torque, so it does not need this check.
- **`COMMISSIONING.md:123`** warns that calibrating a loaded arm goes wrong. This change agrees: the motor is bare.
- **Kv 304 in tests and adapters** (`tests/test_emulator.py:79`, `:194`, `adapters/moteus/recheck.py:106`) is the same figure. The model's 0.0273 N·m/A is the maker's rounded 8.3 ÷ 304. The firmware's 8.27 gives 0.0272, 0.4% less.
- **`predictions.json` and its checksum** do not change.
- **[Win 11](win-11.md)** adds rows 8a to 8c and a section in the same place. Both fit, in either order. Its magnet check comes before this one and finds a loose magnet more directly.
- "Spins both ways" occurs in no other main page or test.

**For the planned robot's M8325s, later:** ODrive lists 100, so 90 to 110 would be the band. [Motor page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html), not opened again in this check.

## 3. The small test to write first

Nothing here is firmware, but `independent/commercial/tests/test_first_steps.py` already checks these pages.

**In words:** step 9 names Kv, both limits and the right band. The bands follow from 304. The section warns against typing Kv in, against calibrating again after step 12, and says that the oscilloscope procedure is not approved. MEASURE points to the section.

```python
# not run
class Kv(unittest.TestCase):
    def test_step_9_records_kv(self):
        r = row('topics/FIRSTJOINT', 9); stop = r.split('|')[-2]
        self.assertIn('274 and 334', r)
        for w in ('Kv', '10%', '25%'): self.assertIn(w, stop)
        self.assertEqual([round(304 * k) for k in (.75, .9, 1.1, 1.25)], [228, 274, 334, 380])
        t = T['topics/FIRSTJOINT']; part = t[t.index('### Kv at step 9'):t.index('## Commands')]
        for w in ('274 to 334', 'below 228 or above 380', 'Never type the label', 'not yet approved for use', 'Do not calibrate again after step 12'): self.assertIn(w, part)
        self.assertIn('FIRSTJOINT.md#kv-at-step-9', T['MEASURE'])
```

**Expected before the edits, by hand:** it fails at the first check, because today's row 9 holds no "274 and 334".

**Expected after:** it passes. Run the whole file too, and `test_documents.py`: both check that every link and heading on these pages exists. By reading, the new heading gives the anchor `kv-at-step-9`, and the linked procedure exists.

## 4. What could go wrong, and how to undo it

| Risk | What to do |
|---|---|
| **False alarm on a good motor.** This may be common at 10% (section 1). The rate for an mj5208 is unknown | 10% asks a question. Only 25%, or a disagreement with known weights, stops the work |
| **False comfort.** Three runs share one set-up, so they can agree and all be wrong | Keep the known weights of step 12 |
| **A faulty motor goes on to step 12** with Kv 10 to 25% off | The low limit of step 8 is in amperes, so a wrong Kv does not raise it. Nobody is in reach. The owner may choose the stricter rule (section 5) |
| Someone buys another motor and keeps 274 to 334 | The section says "the figure your prediction uses". Work out the bands again |
| RMS voltage from a meter is taken for peak | Kv then comes out 41% high. [Definitions](../../bench/methods.md), finding 3 |
| Two extra runs mean two extra fast spins | Guard on, everyone out of reach, as step 9 already says. Let the motor cool between runs |

**Undo:** take out the three texts and the test, and restore the guide's lines. No setting, program or prediction depends on them.

## 5. The owner's decision

**When Kv stays 10 to 25% off and nothing is wrong with the set-up, may the work go on as far as step 12, where known weights decide?**

- **Yes (my advice, and the text above).** It costs nothing extra, and step 12 tests torque directly.
- **No, stop at 10%.** Stricter, but a good motor may often be stopped. The way out is then an oscilloscope, listed in our procedure at $349 and not in the joint's price, plus a procedure that is not yet approved. For this choice, replace item 5 of edit B with `**Still more than 10% off: stop here,** as in item 6.`, and end the row in edit A with `**Kv more than 10% off after a set-up check, or more than 25% off: go no further**`.

## 6. What stays unproven until hardware

- Whether 304 is right for the motor that arrives. We found no figure from the maker for the spread between motors.
- How far three runs on one mj5208 differ, and so how often 10% gives a false alarm.
- Whether a passing Kv gives the right torque at high current, where the iron saturates and torque per ampere falls.
- Whether step 12 can see a 10% torque error through the gear's friction.
- Whether the oscilloscope procedure works. It is a desk study, and nobody has carried it out.

## Changed after attack

1. **The hard stop at 10% became two limits.** Rule 33 says "question", not "stop". The first version also left a builder with no way forward except an unapproved procedure for another motor.
2. **The maker's "spread 10%" is a standard deviation,** and the four runs were for each motor on each board. The false-alarm estimate is new. So is the maker's "nearly always within 25%".
3. **New warning: do not calibrate again after step 12.** Each run stores a new Kv and so undoes the torque check.
4. **What to do with a failed run, or when only the last run is off,** was missing.
5. **Missed places added:** FIELD-GUIDE line 311 and `calibration.md` line 24 still said "label", and line 26 pointed to the unapproved procedure. `drive-off-time.md` step 24 was checked and left alone.
6. **±10% on Kt is 276 to 338 in Kv,** not exactly 274 to 334. The text now says so.
7. **Checked and kept:** the old texts of A and C, the 304, the 8.27, the code lines, the link targets and the fit with win 11. Nothing was run.
