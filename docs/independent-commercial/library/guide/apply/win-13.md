# Win 13: hold the cables on both sides of each moving joint

**Status: ready after a named decision.** The edits apply as written below. The owner must first say yes to section 5, because this makes cable holders a required part of every joint.

**Add one build rule to four pages. No drive code and no old number changes. Say "cable holder", not "clamp": in our pages a clamp is already the resistor that burns braking energy.**

*2026-12-23. Proposal only: no other file was changed. Nothing was run, built or measured. Item 13 of [EASY-WINS](../EASY-WINS.md), rule 41 of the [FIELD-GUIDE](../FIELD-GUIDE.md).*

**Words.** *Cable holder:* a clip or bracket screwed to the frame that grips the cable's jacket. *XT30:* the drive's two-pin power plug. *CAN:* the data cable between drives.

## 1. The change and why

**Fix every cable that crosses a moving joint to the frame on both sides, so that no plug carries force.**

| Evidence | Type | Confidence |
|---|---|---|
| The drive's maker asks for strain relief wherever cables may flex. It says a brief break in the power plug can cause voltage spikes that destroy parts. [moteus electrical setup](https://github.com/mjbots/moteus/blob/main/docs/guides/electrical-setup.md), "Power Connectorization"; lines 46 and 50 in our copy | Maker's guidance | High: the n1 parts list in `studies/buildopen/bom.csv` names an XT30 plug, and the [wear page](../../wiring/wear.md) names one for the x1 |
| A 25 kg four-legged robot lost actuator connections while walking. Fixed cable reliefs "effectively resolved" it. [Paper](https://arxiv.org/html/2503.14255v1), II-C1 and IV-A3 | Report by the authors, no counts | Medium. Read through a page summary, twice |
| A hopping leg's 48 V wire pulled out of its plug twice. [Build log](https://hackaday.io/project/207264/logs), log 10 | User report | Medium. Read through a page summary, twice |
| A two-legged robot's builder says leg motion can loosen XT30 plugs. [Note](https://lupusorina.github.io/blog/2024/connectors/) | User report | Medium. The author does **not** say this caused the failed drive |

**What it does not do.** It does not stop the wire itself from tiring, or mend a poor solder joint.

## 2. Every place to edit

Find each place by its text: other proposals in this folder may move the line numbers.

### A1. `docs/independent-commercial/topics/FIRSTJOINT.md`, after line 196

**Find (stays as it is):** `The c1 is not reused here, because the prediction is for an n1.`

**Insert below that line, with an empty line before and after:**

```
**Hold every cable.** *Before step 9, the first time the motor turns:* Supply off, meter close to 0 V. Screw one cable holder to the frame near the drive for the supply cable, and a separate one for the data cable. Leave slack between holder and plug, and no sharp bend at the holder's edge. *Before step 10, once the lever is back on:* if a cable crosses to the lever, such as a sensor's, hold it on both sides of the joint. Then, with the supply off, the meter close to 0 V and the lever supported, move it slowly by hand through its whole range. **No plug may move and no cable may go tight.** The drive's maker asks for this: a power plug that breaks contact for a moment can destroy the drive (`vendor/moteus/docs/guides/electrical-setup.md:46-50`). Holders are not in the $1,490.
```

### A2. Same file, step 10, line 203

A reader working down the table would otherwise pass the rule by.

**Old text:** `| 10. Tiny torque, then pull the data cable`

**New text:** `| 10. **First check the cable holders, as above.** Tiny torque, then pull the data cable`

- **Why not a new numbered step?** Other pages and tests refer to steps by number.
- **Why two moments?** Step 9 already spins the motor under power, so the plugs must be held by then. The lever is off in step 9, so the range can only be checked afterwards.
- **On this bench** the drive probably stays on the fixed side. Then only sensor cables cross the joint. No page says where the drive sits.

### B. `docs/independent-commercial/topics/PACKAGE.md`, after line 29

**Find (stays as it is):** the table row that starts `| Stop order | 1. Order the brake. 2. Reset the drive:`

**Insert as the next row:**

```
| Cable holders | One on each side of every moving joint, for every cable that crosses it. Slack on the plug side. **No plug carries force.** Hold signal wires apart from battery wires | The drive's maker says its power plug takes no significant force, and that a brief break can destroy the drive (`vendor/moteus/docs/guides/electrical-setup.md:46-50`). This holder is not the **clamp** in this table, which burns braking energy. Not priced |
```

### C. `independent/commercial/joint/outside/PARTS.md`, after line 18

**Find (stays as it is):** `None of it is drawn yet.` [Win 11](win-11.md) adds text to the end of the same line. Insert below the whole line, in either order.

**Insert as a new paragraph, with an empty line before and after:**

```
**Also to make or buy: cable holders, not priced.** One on each side of the joint for every cable that crosses it. Near the drive, one for its supply cable and a separate one for its data cable. Leave slack at the plug. Start with bends of at least 10 cable diameters, one robot cable's limit when it also twists (igus CFROBOT9 sheet, p. 2); ordinary cable may need more. Check the whole range by hand **before the brake is fitted**, because a brake that closes without current locks the joint. Do it with the supply unplugged, no load on the arm, and the arm supported: without the brake nothing else holds it.
```

### D. `docs/independent-commercial/topics/BENCHDAY.md`, line 49

This is the test day of the heavy joint. Its step table is made by a program, but the bullets below the table are ordinary text.

**Find (stays as it is):** `- **Each step has its own limits**` (start of the bullet)

**Insert above it:**

```
- **Check the cable holders before step 0,** supply unplugged and arm hanging: each one tight, slack at each plug. The whole range, hanging to level, must have been tried by hand before the brake was fitted ([parts](../../../independent/commercial/joint/outside/PARTS.md)). If it was not, do not start.
```

### Status lines to change afterwards

| File and line | Old text | New text |
|---|---|---|
| `library/guide/FIELD-GUIDE.md`, rule 41 | `**Our status: missed** on the build pages. *([robot](robot.md) 3)*` | `**Our status: followed on paper** in FIRSTJOINT, PACKAGE, PARTS and BENCHDAY. *([robot](robot.md) 3)*` |
| `library/guide/robot.md:41-42` | `**OUR STATUS: missed on the build pages.**` and the rest of both lines | `**OUR STATUS: followed on paper** in FIRSTJOINT, PACKAGE, PARTS and BENCHDAY.` |

### Leave alone: `independent/commercial/joint/outside/data.py:20`

`MUST_MAKE` lists the same three home-made parts as PARTS.md. Adding a fourth looks tidy, but **do not edit it for this**, for two reasons:

- `joint/predict.py`, `inputs()`, fingerprints this file for the locked prediction. A new word would make it differ from the recorded one. PARTS.md is not fingerprinted.
- `joint/predict.py:42` copies `MUST_MAKE` into each new prediction as `made_by_hand`. The locked file holds the three parts.

So PARTS.md will list one item more than `data.py`. That is deliberate.

### Does anything then contradict it?

I searched `docs/independent-commercial/` and the joint, tests and measurement folders of `independent/commercial/` for "strain relief", "cable holder", "cable clip" and "cable clamp".

| Place | Result |
|---|---|
| Main pages, `topics/` and that code | No hit, so there is no old value to replace |
| `topics/STOPBOARD.md:102` | Agrees: keep signal wires in a separate cable from battery wires. The new text asks for separate holders |
| `MEASURE.md:73` and FIRSTJOINT step 10 | Agree: the data cable is pulled at the computer's end. Do not hold that end |
| `$1,490 and 97 hours`, on several pages | Unchanged. A test adds it up from `measurement/plan.json`, so the new text says holders are extra |
| `library/wiring/SECOND.md`, change 5 | Agrees, and asks for the same on signal plugs |

## 3. The test to write first

No drive code changes. One small page test keeps the rule from being lost.

**In words:** the four pages must each name cable holders. FIRSTJOINT must say it between the heading of part B and step 10, with the supply off first, and again in step 10. PACKAGE must say that a holder is not the clamp.

Sketch for `independent/commercial/tests/test_first_steps.py`, in class `MakersAdvice`. **Not run:**

```python
def test_cables_are_held_at_moving_joints(self):
    t = T['topics/FIRSTJOINT']
    part = t[t.index('**B. First joint'):t.index('| 10. ')]
    self.assertIn('Hold every cable', part)
    self.assertLess(part.index('Supply off'), part.index('by hand'))
    self.assertIn('No plug may move', part)
    self.assertIn('cable holders', row('topics/FIRSTJOINT', 10))
    pack = (DOCS / 'topics/PACKAGE.md').read_text()
    line = next((l for l in pack.splitlines() if l.startswith('| Cable holders |')), '')
    self.assertIn('not the **clamp**', line)
    self.assertIn('cable holders', (TOP / 'joint/outside/PARTS.md').read_text())
    self.assertIn('cable holders before step 0', (DOCS / 'topics/BENCHDAY.md').read_text())
```

| When | Expected by hand |
|---|---|
| Before the edits | Fails at `Hold every cable`: the phrase is nowhere in the page |
| After A1 and A2 only | Fails at PACKAGE: no such row, so the line is empty |
| After A to D | Passes |

It checks words, not cables. By reading, no existing test looks at the wording of step 10. `test_benchday.py` compares only the generated tables and certain sentences, and the new bullet is outside the generated part.

**The real check, by hand, under an hour.** Supply unplugged, meter near 0 V, no load on the arm, arm supported, brake not yet fitted. Mark each plug and its socket with one pen line. Move the joint slowly through its whole range ten times. Pass: every line still meets and no cable went tight. Ten is my choice.

## 4. What could go wrong, and how to undo it

| Risk | Answer |
|---|---|
| The holder moves the bend to its own edge | Round the edge and leave slack on the plug side |
| A short cable is twisted instead of bent | Use a loop. By hand, for a joint that swings ±90°: 90 ÷ 180 = 0.5 m of free cable keeps twist at 180° per metre, one robot cable's highest rated twist (igus CFROBOT9 sheet, p. 2). Ordinary cable: unverified |
| The holder cuts the jacket | Grip the jacket softly. A signal wire rubbed onto battery plus is worse than a loose plug |
| Someone reads "clamp" as the braking resistor | The new text says "cable holder" |
| A hand is in the joint while it is powered, or under a falling arm | The text asks for supply off, 0 V and a supported arm before the hand moves it |
| Extra work: about 1 hour a joint, so 24 × 1 = 24 h for the robot | A guess from [robot](../robot.md), rule 3. Do one joint first |

**Undo:** delete the four insertions, the words added to step 10 and the test, and restore the two status lines.

## 5. The owner's decision

**May we make cable holders a required part of every joint, starting with the first one? Yes or no.** I advise yes.

## 6. Unproven until hardware

- **How often our plugs would fail without holders.** We found no failure rate for small plugs in robot joints ([wiring study](../../wiring/wear.md)).
- **How long the cable lasts.** The bending life of the thin wire sold for these drives is unpublished, as far as that study found.
- **Where the holder should sit.** "Near the drive" is a judgement. No source gives a distance.
- **What holders weigh and cost.** Not priced or weighed.
- **Whether every cable fits through the real joint.** The frame is not drawn.

## Changed after attack

1. **A false statement was removed.** The first version said no program uses `MUST_MAKE`. `joint/predict.py:42` does. The advice to leave `data.py` alone stands, now with a second reason.
2. **The holders came too late.** They were asked for before step 10, but step 9 already spins the motor under power. The drive's own cables are now held before step 9.
3. **Step 10 now points to the rule.** A paragraph above the table is easy to forget seven rows later.
4. **BENCHDAY was missed.** The first version said its table is generated and left it out. The bullets below the table are not generated, so the heavy joint's test day now has the rule too.
5. **Supply and data cables get separate holders.** The first text could be read as one shared holder, against the advice in STOPBOARD to keep signal and battery wires apart.
6. **The hand check of the heavy joint is safer.** Without the brake nothing holds the arm, so the text now asks for no load, a supported arm and an unplugged supply.
7. **The twist example is now ±90°,** not ±70°. BENCHDAY's last step lifts the arm from hanging to level, which is 90°.
8. **Two status lines in the guide** would have gone on saying "missed". They are now listed.
9. **Checked and kept:** each find text, the maker's lines 46 to 50, the igus figures of 10 diameters and ±180° per metre, the prediction's fingerprint list, and the three web reports, read again through a page summary. The builder's note says that motion *can* loosen the plugs, so that row was softened.

**Not checked:** no test was run, and the edits were not tried on the files.
