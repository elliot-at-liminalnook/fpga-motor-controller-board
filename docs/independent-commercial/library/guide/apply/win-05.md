# Win 5: refuse impossible arms, and label the old stop tables

**Status: ready after a named decision. The labels (part 2a) can go in now and need no decision. The code (part 2b) waits for the owner's yes in part 5 and for step 1 of the [plan](../../specs/virtual-joint-two.md), because any new or changed program file in `joint/` retires stored work.**

*2026-12-23. PROPOSAL: no existing file was changed and nothing was run. From item 5 of [EASY-WINS](../EASY-WINS.md) and rules 2 and 7 of the [field guide](../FIELD-GUIDE.md). Distances are our simulation or hand sums. Line numbers are from this date, so search for the old text.*

**Words.** *Inertia*: resistance to starting or stopping a turn. *Balance point*: where the arm's whole weight seems to act. *Weight torque*: the turning pull of the weight when the arm is level. *Frozen*: the drive's program hangs.

## 1. The change

**New arms are described by mass, balance point and inertia, and an impossible set is refused. Pages that people use for planning say that our old stopping distances are not clear space.**

Why:
- Our arm has 17.28 N·m of weight torque and 0.18 kg·m² of inertia (`joint/outside/data.py:21`).
- No body has less inertia than (torque ÷ 9.81)² ÷ mass.
- (17.28 ÷ 9.81)² ÷ 0.18 = 1.7615² ÷ 0.18 = **17.2 kg**, balanced at most 0.18 ÷ 1.7615 = **0.10 m** from the joint.
- So it is not a weight carried in a hand 0.4 m out. That needs 4.40 kg and 0.70 kg·m².
- With that weight, a drive that freezes at 4.7 rad/s moves the hand about 125 mm, not 98 ([true arm](../../followup/true-arm.md), hand sum, middling brake).

**The error changes sign.** Above about 2 rad/s the old distances are too short for that arm. Below it they are too long (same page, finding 2). So the label must not say "add a fifth everywhere", and nobody may shorten a distance because of it.

**It also depends on the arm.** The same page finds +27 % for a weight at the hand, about +50 % for a stretched shoulder with a strong brake, and −1 % for a shin with its foot in the air. So the labels speak of a weight at the hand, not of "any real arm".

*Evidence: strong for the limit; mechanics. [Wensing, Kim and Slotine](https://arxiv.org/abs/1701.04395) turn physical consistency of mass, balance point and inertia into limits. Only the abstract was opened for this page. The one-joint form is our sum. Medium for 125 mm: an estimate.*

## 2. Every place to edit

### 2a. Labels: do these now

These are Markdown files. No fingerprint of the joint covers them.

**`docs/independent-commercial/topics/VIRTUALJOINT.md`.** Put labels after the closing `<!-- /... -->` mark, never inside. `cases/report.py` rewrites the inside, and `test_joint_all.py` compares it.

**Line 34.** Old:

    The load is 17.3 N·m with the hand 0.4 m from the joint.

New, with the section placed directly after that paragraph:

    The load is 17.3 N·m with 0.18 kg·m² of inertia. Distances are read 0.4 m from the joint.

    ## The arm in these tables

    **0.18 kg·m², not clear space.** Only a body of at least 17.2 kg, balanced within about 0.10 m of the joint, can have these two numbers. It is not a weight held in the hand. That would be 4.40 kg with 0.70 kg·m².

    - **At top speed our distances are too short for a weight in the hand.** By hand, a frozen drive then moves the hand about 125 mm instead of 98. With the weakest brake, two hand sums give 146 against 108.
    - **Below about 2 rad/s they are too long.** Do not shorten anything because of that: a fault can strike at any speed.
    - Counts such as "within 25 mm" may change too. Nobody has simulated or measured a real arm yet.

**Five labels on the same page.** Add this line, with an empty line before and after it:

    **0.18 kg·m², not clear space:** see [the arm](#the-arm-in-these-tables).

| Find | Put the label |
|---|---|
| line 63, `<!-- /kinds -->` | after it |
| line 90, `<!-- /fastest -->` | after it |
| line 115, `<!-- /missed -->` | after it |
| line 151, `<!-- /ordered -->` | after it |
| line 258, `\| Corrected \| 39 mm \| 10 mm \| 38.7 V \| stays \|` | after it (three-joint table) |

**Line 92.** It contradicts the label, so it must change. Old:

    Plan padding, end stops and distances to people with the right-hand column, not with the middle one.

New:

    The right-hand column is the harder case. **Do not size padding, end stops or distances to people with either column:** a weight in the hand goes further at this speed. Nobody may be within reach of a powered joint.

**Line 264.** Old:

    For the joint in [PARTS]

New (the rest of the line stays):

    **The travel ranges below need an arm of 0.18 kg·m².** A healthy joint with a weight at the hand would miss them. By hand its hand moves about 125 mm frozen, 157 to 160 mm silent, and 76 to 87 mm in a planned stop. Current, times and voltage should hold. Make a new prediction for the real arm before ordering.

    For the joint in [PARTS]

**Line 293.** Old:

    - **Real hardware behaviour.** Gear friction, play, stiffness,

New (the old line stays below it):

    - **The stop of a real arm.** See [the arm in these tables](#the-arm-in-these-tables).
    - **Real hardware behaviour.** Gear friction, play, stiffness,

[Win 10](win-10.md) adds a bullet below the same line. Both fit, in either order.

**Other files.** The old text stays. Insert the new line where the table says. Paths start with `docs/independent-commercial/`.

| File and line | Old text | New line |
|---|---|---|
| RECOMMENDATION.md:116 | `- **A fault at top speed.** With faults striking` | **After** that line: `- **These distances are not clear space.** They belong to compact model arms of 0.18 to 0.20 kg·m². A weight in the hand, 0.4 m out, has about 0.70. By hand it goes further from top speed: about 125 mm instead of 98 in one case. The 71 to 106 mm above must be run again. [Why](topics/VIRTUALJOINT.md#the-arm-in-these-tables).` |
| topics/BENCHDAY.md:234 | `- **This is no test of the prediction.**` | **Before:** `- **The travel ranges need an arm of 0.18 kg·m².** A weight at the hand has about 0.70. By hand its planned stop is 76 to 87 mm and its silent stop 157 to 160. Both are outside, so the kit would call the prediction wrong on a healthy joint. [Why](VIRTUALJOINT.md#the-arm-in-these-tables).` |
| topics/USEIT.md:69 | `**Why so far?** The program freezes` | **Before,** as its own paragraph: `**Not clear space.** This arm has 0.18 kg·m². A weight in the hand has about 0.70 and goes further: by hand about 138 mm frozen and 74 to 85 planned. [Why](VIRTUALJOINT.md#the-arm-in-these-tables).` |
| topics/HOLDARM.md:215 | `- **A safe rate.** No fall on 20 machines` | **Before:** `- **Clear space.** The arm has 0.18 kg·m². A weight in the hand has about 0.70: it falls more slowly at first, and stops later from top speed. [Why](VIRTUALJOINT.md#the-arm-in-these-tables).` |
| topics/REVEINJOINT.md:353 | `- **A safe rate.** 7 machines and one moment` | **Before:** `- **Clear space.** Both drives moved an arm of 0.18 kg·m², which is no weight in a hand. [Why](VIRTUALJOINT.md#the-arm-in-these-tables).` |

HOLDARM's choice of a second gear survived a hand check with the heavier arm ([review](../../guesses/rank.md)). Only its distances are in doubt.

**`independent/commercial/joint/SPEC.md:67`.** Old:

    Lowering, program frozen at 0.75 s, `run steps`:

New:

    Lowering the comparison arm (0.18 kg m2, not clear space), program frozen at 0.75 s, `run steps`:

**`independent/commercial/joint/outside/PARTS.md:24`.** Old:

    ## Estimates that matter

New, placed before it:

    ## The arm is for comparison only

    17.28 N.m with 0.18 kg m2 needs at least 17.2 kg within about 0.10 m of the joint. A 4.40 kg weight at 0.4 m has 0.70 kg m2. Published rows and the locked prediction use the old pair.

    **The 100 N.m flange is too small for that weight at full speed.** By hand a frozen stop from 4.7 rad/s puts 116 to 165 N.m on it, not 84. It is safe to 120 and has its last limit at 150. Choose the flange again, or limit the speed, before buying.

[Win 8](win-08.md) puts a torque table before the same heading and covers the flange in full. Both sections fit. If win 8 goes in first, leave out the flange paragraph here.

### 2b. Code: do this with step 1 of the plan

**Leave `joint/outside/data.py` alone.** Its fingerprint is one of the inputs stored in the locked prediction (`predictions/first-heavy-joint.json:128`), and wins 8, 11, 13 and 20 leave it alone for that reason. The new arm fits in a file of its own. Then the old machine cannot move by accident.

**New file `independent/commercial/joint/outside/arms.py`.** Read, **not run**:

    """A real arm on the heavy joint, given by mass, balance point and inertia. data.heavy() keeps the old arm, for comparison only: 17.28 N.m with 0.18 kg m2 needs at least 17.2 kg within 0.10 m. SPDX-License-Identifier: MIT"""
    import math
    from . import data
    GRAVITY = 9.81


    def arm(mass_kg, balance_m, j, hand_m):
        """One arm -> the load dict. The weight torque is worked out, never typed. Refuses an inertia that no body of this mass can have."""
        if not all(math.isfinite(x) for x in (mass_kg, balance_m, j, hand_m)) or min(mass_kg, j, hand_m) <= 0 or balance_m < 0: raise ValueError('an arm needs a mass, an inertia and a hand distance above zero, and a balance distance of zero or more')
        least = mass_kg * balance_m**2
        if j < least * (1 - 1e-9): raise ValueError(f'impossible arm: {mass_kg:g} kg at {balance_m:g} m needs at least {least:.3f} kg m2, not {j:g}')      # 1e-9: rounding of an exact point weight
        return dict(j=j, gravity_nm=mass_kg * GRAVITY * balance_m, hand_m=hand_m, drag=0., mass_kg=mass_kg)


    def heavy(load, unit=None, conf=None):
        """data.heavy(unit, conf) with this arm. load: dict(mass_kg, balance_m, j, hand_m). The drawn factor scales mass, torque and inertia alike; damping follows the new inertia."""
        l = arm(**load); m = data.heavy(unit, conf); s = m['load']['j'] / data.J_LINK
        for k in ('mass_kg', 'gravity_nm', 'j'): l[k] *= s
        m['load'] = l
        if 'servo.pid_position.kd' not in (conf or {}): m['joint']['conf']['servo.pid_position.kd'] = 1.4 * math.sqrt(data.KP * (load['j'] + data.J_ROTOR * data.RATIO**2)) / data.RATIO**2 * math.tau
        return m

The damping line is `data.py:31` and `:35` written as one sum: 1.4 × √(Kp ÷ N² × J ÷ N²) = 1.4 × √(Kp × J) ÷ N², where N is the gear ratio.

**`PARTS.md`, same edit as the file.** Add to the new section: `arms.heavy(dict(mass_kg=, balance_m=, j=, hand_m=))` takes a real arm and refuses an impossible one.

**`docs/independent-commercial/topics/WHOLELEG.md:274`, only together with the code.** `test_wholeleg.py`, `test_the_results_belong_to_these_files`, compares every program file of the joint with the stored list. A new file counts as a change. The test then fails unless this page holds the words "older files of the joint". Old, stays:

    - **How warm the motor gets.**

New line before it:

    - **Today's joint, file for file.** These runs were made with older files of the joint.

If step 1 changes how the joint behaves, say that here too.

### 2c. Three traps

1. **Do not type a mass for the old arm.** With 17.6 kg the limit is 1.7615² ÷ 17.6 = 0.176, so 0.18 passes and the warning is gone. Three older models do pair 17.6 kg with a balance point at 0.1 m (`studies/guard/sim.py:19`, `studies/watcher/sim.py:21`, `studies/guardpack/sim.py:19`). They are possible bodies, but still no weight in a hand.
2. **Add no key to the old arm's load.** The bench-day study stores checksums of whole machines, load included (`studies/benchday/hidden.py`).
3. **Scale the mass with the random factor too.** The draw multiplies torque and inertia by the same s. The limit grows by s² ÷ s = s only if the mass grows as well.

### 2d. Search for contradictions

Searched: the main pages, `topics/`, `joint/`, `studies/`, tests and `site/`. Words: `0.18`, `17.28`, `98 mm`, `71 to 106`, `padding`, "end stop" and links to VIRTUALJOINT.

| Place | Verdict |
|---|---|
| VIRTUALJOINT.md:92 | Contradicts. Changed above |
| RECOMMENDATION.md:113 | 71 to 106 mm, from an arm of 17.6 × 0.1² + 0.024 = 0.20 kg·m² and a weaker brake than we now choose. The two errors pull opposite ways, so no new number can be given. Labelled above. Leave the sentence: USEIT.md:182 quotes it and a test looks for quoted sentences |
| PACKAGE.md:35, GUARDPACK.md:7 | Same 71 to 106 mm. Not labelled here. Change them after a new run |
| NEEDS.md:55 | A held load drops 32 or 42 mm. By hand about 10 and 13 with a weight at the hand. The old number is the careful one, so it can wait |
| RECOMMENDATION.md:115, STATUS.md:141 | Leave. The first gives faults that nobody stopped; the second is a dated log |
| ROBOTPACK.md:167 | Agrees: it already calls 0.18 too small for a hip |
| VIEWER.md, WATCHMORE.md, BOARDFIRMWARE.md | Same arm. They link to VIRTUALJOINT. A label there would still help |
| `site/` | No stopping distance of this joint found |
| `studies/holdarm/parts.py:6` | A second copy of 17.28 and 0.18. Leave it: its results belong to it |
| `predictions/first-heavy-joint.json` | **Never edit.** It is locked by a checksum |
| Plan, test T13: "at least 0.705, exact" | 4.40 kg at 0.40 m gives 0.704. The 0.705 comes from 17.28 N·m. Allow ±0.001 |

## 3. The test to write first

Add it to class `Numbers` in `independent/commercial/tests/test_joint_outside.py`. **Today it must fail,** because `arms.py` does not exist.

| Case | By hand | Expected |
|---|---|---|
| 4.40 kg at 0.40 m, 0.18 | 4.40 × 0.40² = 0.704 | refused |
| 4.40 kg at 0.40 m, 0.704 | exactly at the limit; 4.40 × 9.81 × 0.40 = 17.27 N·m | accepted |
| Even bar: 8.81 kg at 0.20 m, 0.470 | limit 8.81 × 0.04 = 0.352; 17.28 N·m | accepted |
| Point weight, 200 random machines | limit and inertia grow alike | all still possible |
| Old arm | torque 17.28, inertia 0.18, no mass key | unchanged |
| Damping, old arm and point weight | 1.4 × √(400 × 0.308) = 15.5; 1.4 × √(400 × 0.832) = 25.5 N·m·s/rad | within 0.1 |

Sketch, **not run**:

    def test_an_impossible_arm_is_refused(self):
        """No body has less inertia than its mass at its balance point: 4.40 kg x 0.40^2 = 0.704 kg m2."""
        from independent.commercial.joint.outside import arms
        point = dict(mass_kg=4.40, balance_m=.40, j=4.40 * .40**2, hand_m=.4)
        with self.assertRaisesRegex(ValueError, 'at least 0.704'): arms.heavy(dict(point, j=.18))
        for load, torque in ((point, 17.27), (dict(mass_kg=8.81, balance_m=.20, j=.470, hand_m=.4), 17.28)):
            self.assertAlmostEqual(arms.heavy(load)['load']['gravity_nm'], torque, delta=.01)
        for i in range(200):
            l = arms.heavy(point, ('development', i))['load']
            self.assertGreaterEqual(l['j'], (l['gravity_nm'] / 9.81)**2 / l['mass_kg'] * (1 - 1e-9))
        self.assertEqual(data.heavy()['load'], dict(j=.18, gravity_nm=17.28, hand_m=.4, drag=0.))
        kd = lambda m: m['joint']['conf']['servo.pid_position.kd'] / math.tau * data.RATIO**2
        self.assertAlmostEqual(kd(data.heavy()), 15.5, delta=.1); self.assertAlmostEqual(kd(arms.heavy(point)), 25.5, delta=.1)

**Plant the bug once:** leave the mass out of the random factor. The exact point weight must then break the limit on every machine with s above 1. For s = 1.03: limit 0.704 × 1.03² = 0.747, inertia 0.704 × 1.03 = 0.725.

**Then show that the old joint did not move.** `data.py` is untouched, so this edit alone cannot move it. The repairs of step 1 can. After both, replay three machines of the prediction:

    independent/commercial/bin/light python3 -B -m independent.commercial.joint.predict replay 100 101 102

- Expected from this edit: `same` is true three times.
- The command overwrites `results/prediction-replay.json`, and `test_joint_all.py` demands three times true. If a step 1 repair changes a digit on purpose, VIRTUALJOINT.md:279 must say so.
- Run the joint, whole-leg, bench-day, USEIT (`test_fresh2.py`) and page tests too.

## 4. What could go wrong, and how to undo it

| Risk | What happens | Answer |
|---|---|---|
| Stored pieces are named after a fingerprint of all joint program files (`cases/report.py`, `state_of`) | The next full run repeats everything. The page says two hours or more | Add the file once, together with the plan's step 1 repairs |
| `predict check` lists `arms.py` as a new input | True, and it is only a notice. The locked file stays valid | Keep the replay as proof |
| A new arm is played, but the robot computer still expects the old one | `core.Rig` uses `data.heavy()` as its nominal arm unless told otherwise (`core.py:38`). Torque sent ahead is then wrong | Pass `nominal=[arms.heavy(load)]`. This win plays no new arm |
| Damping rises to 25.5 for a weight at the hand | EASY-WINS item 10 warns against that on the kit's shaft | It follows the plan, for simulation only. Do not copy it to a drive |
| Somebody calls `data.heavy()` or builds a load by hand | The check is skipped | Say so in PARTS; use `arms.heavy()` for every new arm |
| A possible arm is still the wrong arm | The rule finds impossible arms, not mistaken ones | Weigh the real arm |
| A reader takes 125 mm as the new clear space | It is a hand sum for one arm, one brake and one speed | The labels say "not clear space" and give no safe distance |

**Undo.** Labels and code are separate, so either can be taken back alone. For the labels, remove the added lines and put back the two changed sentences (VIRTUALJOINT 34 and 92) and SPEC 67. The main files are committed on branch `independent-commercial`, for comparison. For the code, delete `arms.py` and its test, then the WHOLELEG line, unless step 1 still needs that line.

## 5. The owner's decision

**May the old arm stay playable, marked "comparison only", so that the locked prediction and the published tables can still be checked? Yes or no.**

I advise yes. With no, `data.heavy()` must raise an error. That changes a locked input, and the 72 calls to `data.heavy(` that a search finds would need checking first.

## 6. What stays unproven until hardware

- **Any real stopping distance.** 125, 138, 146 and 157 to 160 mm are hand sums. A simulation with the real arm comes first, but it cannot prove them either.
- **The planned stop.** 76 to 87 mm is the least certain sum, and it assumes damping retuned for the arm.
- **The flange load.** 116 to 165 N·m rests on an estimated gear stiffness.
- **The real arm's mass, balance point and inertia.** No arm is designed.
- **Friction, gear stiffness and brake torque.** All are estimates or makers' ranges.
- **That the labels are enough.** They warn a reader. They make no machine safe: nobody within reach of a powered joint.

**Not checked:** 72 is a plain text count and includes calls in tests. The sketch and the new code were read, not run. No test was run after any edit, because no edit was made.

## Changed after attack

Every place named was opened. All old texts were found at the stated lines, and the sums for 17.2 kg, 0.10 m, 0.704, 15.5 and 25.5 were repeated and hold.

1. **The code no longer edits `data.py`.** Five edits there would have changed a file whose fingerprint is stored in the locked prediction, against wins 8, 11, 13 and 20. A new file does the same job.
2. **RECOMMENDATION.md was missed.** It is the most important page, and lines 113 and 116 quote the old distances. It now gets a label. PACKAGE, GUARDPACK and NEEDS are now listed.
3. **"The prediction holds only for this arm" was too strong.** Current, times and voltage do not depend on the arm. But a third travel range fails too: the planned stop, 76 to 87 mm against 58 to 71.
4. **The bench-day label moved** from the word list to the table it concerns. "Step 9 cannot use it" was wrong. The real trouble is that two readings outside make the kit call the prediction wrong on a healthy joint (`judge.py:157`, one is allowed).
5. **"A real arm goes further" became "a weight in the hand goes further".** A shin with its foot in the air does not.
6. **The flange was missed.** PARTS advises 100 N·m, and the heavier arm may overload it. Win 8 covers it in full, so the order is stated.
7. **Safety wording.** The labels now forbid shortening a distance because of the 2 rad/s rule, and line 92 says to stay out of reach.
8. **SPEC and PARTS labels moved to "now".** Only program files retire stored work, not Markdown.
9. **The USEIT label moved** next to its table, with that page's own numbers.
10. **The WHOLELEG line is shorter.** It no longer promises that nothing else changed, because step 1 changes more.
