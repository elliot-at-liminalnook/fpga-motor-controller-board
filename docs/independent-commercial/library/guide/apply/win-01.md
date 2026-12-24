# Win 1: say that the brake leaves with the motor, and how to free a trapped person

**STATUS: ready after a named decision.** Edits A, B1 and C can go in now. Edit B2, the plan for a trapped person, waits for the owner's yes to its order of steps, because our own reviews disagree about it (section 5).

**PROPOSAL, 2026-12-23. No existing file was changed. Nothing was built, measured or run.** Joint figures are hand sums. Not a safety assessment.

## 1. The change and why

**Add two short sections to `topics/BENCHDAY.md`: what to do before unscrewing anything, and what to do if somebody is trapped.**

- **Our brake holds the motor shaft.** Take off the motor, gear or coupling, and nothing holds a raised arm. The page does not say so.
- **It has killed.** In November 2011 a crew removed a theatre motor. Its brake left with it, a section of 12 seats swung down, and one worker died ([WorkSafeBC](https://www.worksafebc.com/resources/health-safety/incident-investigation-report-summaries/worker-suffered-fatal-injuries-after-being-struck-by-theatre-seating?lang=en)).
- **Our brake's maker warns of the same thing.** The load may crash, the brake must be load-free, and the load must be supported (mayr B.8981.EN, 23/11/2023, section 13, p. 26).
- **A closed brake is not enough for repair work.** German accident insurers mark a holding brake as unsuitable for it, even one that is tested regularly. They accept a support or mechanical lock ([DGUV FBHM-005](https://publikationen.dguv.de/widgets/pdf/download/article/4334), table 3, rows V0, V1 and V6, p. 11).
- **Stopping frees nobody.** One stalled robot kept pressing on a man, who was freed after about 30 minutes ([Etherton and Collins](https://stacks.cdc.gov/view/cdc/205908/cdc_205908_DS1.pdf), pp. 15-16).

**One correction to the ranking page.** It says "Prop the arm, isolate, check 0 V, then unscrew". On our bench that sends a hand to a powered joint, which rule 43 forbids. Here the arm is lowered first, then unplugged. An arm stuck in the air gets its stand from outside its reach.

*Isolate* means a break in the supply that nobody can undo by accident. Pulling the plug can count; a stop button does not (HSE L22, paragraphs 195 and 196).

## 2. Every edit

**Which branch.** Git tracks these two topic pages on the branch `independent-commercial`. On the branch checked out today, `site/one-story`, the same folder is untracked, so a commit there would not be a change to the page. On 2026-12-23 both copies were identical. The `library/guide` folder is not yet tracked on that branch.

Line numbers are from 2026-12-23. Search for the text, because other proposals (wins 5, 8, 11, 13 and [page corrections](../../pages/BENCHDAY.md)) insert lines in the same page.

### Edit A. `docs/independent-commercial/topics/BENCHDAY.md`, line 12

Find this sentence. It occurs once and stays:

```text
No stop described here is certified, and none protects people.
```

Insert directly before it:

```text
**The brake leaves with the motor:** read [before you unscrew anything](#before-you-unscrew-anything).
```

With edit B2, also insert: `Have the [plan for a trapped person](#if-somebody-is-trapped) ready before the first powered step.`

The first rule of line 12 stays as it is: nobody within reach of a powered or raised joint. The new sections keep to it, except for a rescue.

### Edit B. The same file, after line 52

Find this line. It stays. Put the new sections after it and before `## What works on real hardware today`.

```text
The full "must be true before" list: `python3 -B -m independent.commercial.studies.benchday.steps`
```

**B1, ready now:**

```markdown
## Before you unscrew anything

**The brake holds the arm only through the motor, gear and coupling. Loosen any of them, or the brake, and nothing holds a raised arm.** Held level, the load is 17.3 N·m, or 43 N at the hand 0.4 m out. It is more closer in: 346 N at 50 mm.

1. **Let the arm hang.** The drive lowers it, with nobody in reach. A hanging arm has nowhere to fall.
2. **Close the brake with its switch, then unplug both supplies,** the motor's and the brake coil's. In that order: cutting the motor alone leaves an open brake, and a raised arm falls. The stop button is not enough. Wait until a meter wired beforehand to the drive's own supply terminals reads close to 0 V.
3. **If the arm is stuck in the air, stay out of its reach.** Do step 2 first. From outside its reach, push a stand under it. Plug in the brake coil only, and open the brake from outside the reach, so that the arm settles on the stand. Then unplug the coil again. If the coil does not work, stop: we have no safe order for that case yet.
4. **Unscrew only when the arm hangs or rests on the stand,** with both plugs out. Then nothing pulls on the brake.
5. **Afterwards** take every stand and pin out before any power, and hang a red flag on each while it is in. Against a forgotten pin the drive can push with about 75 N·m. Then start the day again at step 0.
```

**B2, after the decision in section 5:**

```markdown
## If somebody is trapped

**Stopping frees nobody. A closed brake can keep the squeeze.** By hand that is up to about 230 N at 0.4 m if the drive was pushing slowly, up to about 306 N if the arm was moving, and more closer in. This plan is for the day somebody breaks the distance rule. It is untried.

**Ready before the first powered step:** a second person, a bar that gives a 1 m lever on the arm, a stand, and the one tool that opens the coupling.

1. **Close the brake with its switch, then unplug both supplies.** Not the motor alone: with the brake open the arm falls. Send no motion order: the program may be what failed.
2. **Call the emergency number.** Do not wait to see whether the plan works.
3. **Support the arm** so that it cannot move further towards the person.
4. **Push the arm away from the person with the bar.** With the arm level, upwards, the brake slips at about 60 to 120 N on a 1 m lever, plus gear friction. The helper does this, not the trapped person.
5. **If it does not move, open the coupling,** but only with the arm supported. That lets go of the squeeze and of the arm's weight together.
6. **Do not open the brake with its switch while the arm is unsupported.** The arm's weight then drops onto the person.
7. **Afterwards** do not raise the arm on this brake. Its maker asks for the linings to be regenerated once the brake was pulled through. Ask the maker how, then test it again.

**Practise once on a soft dummy with everything unplugged, never on a person.** Use a spare brake, or accept that this one needs the maker's treatment. Write down the time it took.
```

### Edit C. `docs/independent-commercial/topics/PATCHREVIEW.md`, line 112

This line lets a reader take the motor off without a warning.

Old:

```text
3. Take the motor off the joint, or support the joint.
```

New:

```text
3. Let the joint hang, or support it. If you take the motor off, its brake leaves with it: follow [this order](BENCHDAY.md#before-you-unscrew-anything) first.
```

The rest of the line ("Use a steady supply ...") stays.

### Edit D. Status lines, only after the edits they describe are in

| File and line, under `docs/independent-commercial/library/guide/` | Needs | Old text | New text |
|---|---|---|---|
| `FIELD-GUIDE.md:397` | B1 | `followed, one gap.** Removing a motor also removes its brake; BENCHDAY does not say so.` | `followed on paper.** BENCHDAY says that the brake leaves with the motor. It lowers the arm and unplugs before anyone comes near.` |
| `safety.md:25` | B1 | `followed, one gap.**` and `has no rule for removing a motor, which also removes its brake.` | `followed on paper.**` and `has the rule for removing a motor.` |
| `safety.md:26` | B1 | `add that line` | `done: that line is in` |
| `EASY-WINS.md:61` | B1 | `"Prop the arm, isolate, check 0 V, then unscrew.` | `"Let the arm hang, close the brake, unplug, check 0 V, then unscrew.` |
| `FIELD-GUIDE.md:419` | B2 | `missed.** No gap list and no plan for freeing someone.` | `partly followed.** BENCHDAY has an untried plan for freeing someone. There is still no gap list.` |
| `safety.md:80` | B2 | `missed.** No page has a plan` | `partly followed.** BENCHDAY has an untried plan; before that no page had one` |
| `safety.md:81` | B2 | `half a page before a braked joint gets power: drive off, then support the arm.` | `done on paper. Still to do: the dummy trial, and a list of closing gaps.` |

### Do not edit

- **`independent/commercial/studies/benchday/steps.py`.** Line 15 already says supply off, 0 V, arm hanging. Its checksum is stored in `results/frozen.json`. New words there would call for a new set of simulated machines.
- **Text between `<!-- ... -->` marks in BENCHDAY.** The program `report.py` rewrites it. The new sections sit outside.

### Does another page then contradict this?

| Page | Says | Verdict |
|---|---|---|
| `topics/BENCHDAY.md:12` | Nobody within reach of a raised joint, at any step | Agrees now. The first version of this proposal broke it |
| `library/pages/BENCHDAY.md`, row for line 12 | Meter wired beforehand to the drive's own terminals, because a series diode can hide the charge | Same words used here. Its own edit of line 12 can still be applied |
| `library/pages/BENCHDAY.md`, rows for line 47 | One stop action should open motor power and coil together; motor power alone drops the arm | Agrees. Until that exists, the order in step 2 matters |
| `topics/ROBOTPACK.md:11` | Limbs propped or hanging, supply off, near 0 V. Do not trust a brake above you | Agrees; gives no order |
| `topics/ROBOTSTOP.md:228` | Support a standing robot before switching it off | Different case: without power a standing robot can fall. Both stay |
| `library/specs/joint-mechanics.md`, "Lowering, step by step" | Motor off, nobody in reach, hold the brake button, arm drops onto a stop. Never push the arm down by hand | Agrees with step 3. The rescue bar is the exception |
| `library/specs/robot-stop-logic.md:127` | How to free a person is undecided: brake box, or bar and coupling | **Open.** Section 5 |
| `library/followup/stop-button.md`, "A person is trapped" | Take the weight, then open one brake with a release box | **Differs from B2,** which uses bar and coupling. Section 5 |
| `library/standards/SECOND-2.md:121` onwards | Hold the arm, then open the brake with its own 24 V | **Differs from B2.** Section 5 |
| `library/standards/SECOND-3.md:121` onwards | Bar and coupling; do not start with the brake switch | Agrees |
| `library/standards/accidents.md:35`, `:41` | "Gap" for both cases | Dated record of a review. Leave it |

**A line number to follow:** `library/CONFLICTS.md:182` cites `BENCHDAY.md:35, 89`, and `:273` and `:349` cite `BENCHDAY.md:274`. The 89 and the 274 move down with the new lines.

## 3. The test to write first

Put it in `independent/commercial/tests/test_benchday.py` as its own class. The class `Published` skips itself when results are missing.

```python
# SKETCH, NOT RUN
class ServiceLines(unittest.TestCase):
    def part(self, title):
        t = PAGE.read_text()
        self.assertIn(f'\n## {title}\n', t)
        return t.split(f'\n## {title}\n')[1].split('\n## ')[0]

    def in_order(self, text, words):
        at = [text.find(w) for w in words]
        self.assertNotIn(-1, at)
        self.assertEqual(at, sorted(at))

    def test_unscrewing(self):
        s = self.part('Before you unscrew anything')
        self.in_order(s, ['Let the arm hang', 'Close the brake with its switch', 'unplug both supplies', 'push a stand under it', 'Unscrew only when'])
        self.assertIn(f'{17.28 / .4:.0f} N at the hand', s)       # 43
        self.assertIn(f'{17.28 / .05:.0f} N at 50 mm', s)         # 346

    def test_trapped(self):       # add only together with edit B2
        s = self.part('If somebody is trapped')
        self.in_order(s, ['Close the brake with its switch', 'unplug both supplies', 'Support the arm', 'open the coupling', 'Do not open the brake with its switch'])
        self.assertIn(f'{(60 * .083 * 15 + 17.28) / .4:.0f} N at 0.4 m', s)   # 230
        self.assertIn(f'{(4 * 1.75 * 15 + 17.28) / .4:.0f} N if the arm was moving', s)   # 306
```

**Expected by hand**

- **Today both fail** at the first `assertIn`. Neither heading exists.
- **After B1 the first passes. After B2 the second passes.**
- **Planted mistake 1:** in B1, swap closing the brake and unplugging. `test_unscrewing` must fail.
- **Planted mistake 2:** delete the brake-switch line in B2. `test_trapped` must fail.
- **The existing link test** in `test_documents.py` checks that the section links work. So put B1 in with or before A and C, and add the second link of A only with B2.
- **The test checks words, not safety.**

**The sums behind the text**

| Number | Sum |
|---|---|
| 43 N at the hand | 17.28 N·m ÷ 0.4 m = 43.2 |
| 346 N at 50 mm | 17.28 ÷ 0.05 = 345.6 |
| 75 N·m from the drive | 60 A × 0.083 N·m/A × 15 = 74.7, losses ignored, if the 60 A limit works |
| 230 N, squeeze from a slow push | (74.7 + 17.28) ÷ 0.4 = 230 |
| 306 N, squeeze after a moving arm | The strongest brake slips at 4 × 1.75 × 15 = 105 N·m, so it can lock in no more: (105 + 17.28) ÷ 0.4 = 306 |
| 60 N on a 1 m lever, hot brake | 4 N·m × 0.7 × 15 = 42; (42 + 17.3) ÷ 1 m = 59 |
| 120 N on a 1 m lever, strongest brake | (105 + 17.3) ÷ 1 m = 122 |

The 30% loss is the maker's figure for 100 to 120 °C, and +75% is its tolerance (B.8981.EN, p. 15). Gear friction is left out: it raises the real push, and it can hold more squeeze. A blow is a short peak on top of these steady forces. The rotor's grip on the shaft is assumed to hold.

## 4. What could go wrong, and how to undo it

- **The stand is not under the arm when the brake opens.** The arm then falls, up to 17.3 J from level. That is why everyone stays outside its reach. A bolted stop just below the arm is better ([stand](../../support/stand.md)).
- **The stand slips or tips.** None is designed. It must carry 17.3 N·m, for example 43 N at 0.4 m, and the blow of a short drop.
- **Plugging the coil back in is a new chance for a mistake.** The motor supply must stay unplugged.
- **The arm presses upwards on someone.** Then the push must go down, and the weight helps. "Away from the person" covers both.
- **The bar loads the gear and coupling too,** with up to 105 N·m. Our simulated weak couplings gave way at 52 to 66. If one breaks, the arm is loose, so support comes first.
- **The coupling cannot be opened with one tool.** No coupling is chosen yet. If so, step 5 is empty and the plan must change.
- **A reader takes the plan as permission to go near.** The text says it is for a broken rule, and untried.
- **Undo:** revert the commit on `independent-commercial`. No program, setting or frozen file is touched.

## 5. The owner's decision

**Do we adopt this order for the bench: support the arm, then the bar, then the coupling, and practise it once on a dummy, unplugged, before the first powered step? (yes/no)**

- **For:** it needs no power, and no extra switch that opens a brake. One of three reviews chose it.
- **Against:** it is slower, needs a tool near the person, and spoils the brake lining. Another review and the stop-button page support the arm first and then open the brake. That lets go of the squeeze quickly, but needs a coil supply that works.
- **My advice: yes for the bench.** Keep the brake switch as a second way, only with the arm supported. The dummy trial should time both; for the second, only the coil supply is plugged in.

**If the answer is no or later,** apply A without its second sentence, B1, C, and the B1 rows of D. As written, B2 asks for its tools before the first powered step, so B2 cannot go in "whatever the answer is".

## 6. What stays unproven until hardware

- **Whether the plan works, and how long it takes.** Only the dummy trial shows that.
- **The push that slips the brake through the real gear.** Experiment card below.
- **The locked-in squeeze.** 230 and 306 N are upper sums, not readings.
- **Whether the coupling opens under load** with one tool, and whether the stand carries the arm.
- **Whether the brake survives being forced.** The maker requires regeneration of the linings (B.8981.EN, p. 25) but says to contact it for the method.
- **A hand release.** The manual describes none ([stop button](../../followup/stop-button.md), finding 10). Only the maker can confirm.

**Experiment card**

- **Question:** what push moves the arm against the closed brake?
- **Why it matters:** if one helper cannot do it, step 4 fails and the coupling is the only way.
- **Method:** both supplies unplugged, brake closed, arm hanging, nobody under it. Pull sideways at 0.4 m through a force gauge, slowly, once. It slips the lining, so use a spare brake or plan for regeneration.
- **Expected by hand:** hanging, the weight adds almost nothing. 60 to 105 N·m ÷ 0.4 m = 150 to 263 N, plus gear friction.
- **Would change our minds:** over about 300 N, or any damage to gear or lining.
- **Load:** hardware. **Priority:** 1, before a loaded test.

## Sources and confidence

| Claim | Evidence | Confidence |
|---|---|---|
| The brake leaves with the motor and the load falls | Official investigation, read through a page reader; maker's manual, section 13, read directly | High |
| A plain holding brake is not enough for repair work | DGUV FBHM-005, table 3, p. 11, page image read directly. Written for vertical machine axes | High there, medium for our arm |
| Support a vertical axis or drive it to its lowest position, main switch off and locked | The same sheet, table 1, case W1, read directly | High |
| Stop controls are not isolation; a plug can be; remove the danger before isolating if power keeps a part safe | [HSE L22](https://www.hse.gov.uk/pubns/priced/l22.pdf), paragraphs 195, 196, 198, read directly | High |
| Restrain stored energy, then verify | [29 CFR 1910.147](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.147), (d)(5), (d)(6). Taken from the first version; not opened again in this check | Medium |
| A trapped person needs a plan | Two US deaths in Etherton and Collins, read directly; in both, people used a hand control to move a robot. An archived [OSHA directive](https://www.osha.gov/enforcement/directives/std-01-12-002), p. A-7, item 11, describes axes that move by hand without drive power | High for the need |
| Bar first, coupling second | Our choice; [our reviews](../../standards/SECOND.md) left it undecided | Low, untried |

**Against our order:** L22 paragraph 198 says to remove the danger *before* isolating when power keeps a part safe. Lowering the arm first does that. For an arm stuck in the air, distance protects people until it rests on the stand.

## Changed after attack

1. **No hand near a raised arm any more.** The first version sent a person to set a stand or pin beside an arm held only by the brake. That broke BENCHDAY line 12, and DGUV table 3 calls such a brake unsuitable for repair work. The stand now goes in from outside the reach, and the arm settles on it before anyone comes close.
2. **The brake closes before the motor supply is unplugged.** Coil and motor have separate supplies on the bench. Unplugging only the motor with the brake open would drop the arm, possibly onto the trapped person.
3. **"At most 230 N" was not a maximum.** It holds for a slow push. A moving arm can lock in up to 306 N.
4. **The meter must be wired to the drive beforehand.** With a series diode, the supply's own display can show 0 V while the drive is charged.
5. **The disagreement about the brake switch is now shown.** The first table missed two pages that open the brake after supporting the arm. So B2 waits for a decision, and B1 does not.
6. **The advice contradicted itself.** It said both sections could go in whatever the owner answers, but the second already sets a condition for powered steps.
7. **"Test the brake again" was too weak.** After a forced slip the maker asks for regeneration. This also applies to the practice run and the experiment.
8. **The undo step would not have worked** on the branch checked out today, where the files are untracked. The right branch is named.
9. **Smaller repairs:** CONFLICTS line 182, not 158, and two more citations; `safety.md` lines 26 and 81 were missed; edit A no longer clashes with another proposal for the same line; "level" added to the load; the DGUV sheet is in English.
10. **Checked and kept:** all other sums, the old texts of edits A to D, mayr pages 15, 25 and 26, L22, the theatre accident, and the 30 minutes.
