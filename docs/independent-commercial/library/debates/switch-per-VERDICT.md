# Verdict: build neither now. On paper, use two switches per leg, opened late

*2026-12-23, on [side A](switch-per-A.md) (one per joint) and [side B](switch-per-B.md) (one per leg). Read, not run. Project numbers are simulation or estimates; nothing was measured.*

## Decision

| Question | Answer | How sure |
|---|---|---|
| Build joint switches now? | No | High: both sides agree |
| If a cut is designed, how many? | Two per leg: hip joints; knee and ankle (B's fallback) | Medium |
| One for a whole leg? | No: our switch is too small | High for this design |
| When does it open? | After brake, reset and about 1 s of balancing. On a short, at once | Medium |

Nothing here is shown safe near people.

**Words.** *Reset*: a wire that turns the drive's motor transistors off. *Trip*: the switch opening by itself on too much current.

## What decided it

**1. The fall count behind "a switch per joint" does not test a switch.**
- 2 of 76 robots fell with only the bad joint cut, 22 of 76 with its leg cut.
- In the [code](../../../../independent/commercial/studies/robotstop/plant.cpp) (lines 21–22) reset stops the joint at 3.5 or 12 ms. Its cut comes at 13 or 21 ms and adds nothing.
- An early leg cut hurts because a lifted leg locks in the air. Standing robots survived a limb cut: 0 of 80 fell ([ROBOTSTOP](../../topics/ROBOTSTOP.md)).
- So a late cut probably removes most of A's advantage. **Nobody has run that on the whole robot.**
- One price stays: after a 10 N·s bump, 10 of 24 fell with a limb cut, 2 of 24 with a joint cut.

**2. Only a drive that shorts the battery needs a joint switch, and we have no rate for it.**
- A is right here: the trip cannot wait, and a leg switch cannot stop neighbours feeding the short.
- Two per leg softens this: 9 of 39 fell, against 23 per limb and 5 per joint. A frozen drive stood in for the short.
- A's advantage on false openings rests on 1 fall in 36. Our four frozen-drive groups give 10 of 149. By hand, if every switch opens wrongly once: 12 × 10/149 = 0.81 falls per joint, 4 × 9/39 = 0.92 for two per leg. Too close to decide.

**3. The switch we have on paper fits half a leg, and is unproven.**
- Whole leg: 4 × 41 = 164 A, above the lowest trip of 140 A. Half a leg: 82 + about 6 = 88 A.
- The driver chip allows 60 V/µs on its supply-side pins ([TI SLUSEE5E](https://www.ti.com/lit/ds/symlink/tps4811-q1.pdf) p. 7). We simulate 196 or more. Twelve copies multiply that problem.

**Set aside.** The industrial note (A) advises a fast *fuse* per drive, not a switch ([AN0127](https://controltechniquesfaqhelp.zendesk.com/hc/en-us/article_attachments/360071045713), pp. 2–3).

## Cheapest evidence that would reverse it

**Both** must favour A. The limits are my judgement.

| | 1. Shorted drive | 2. Which cut |
|---|---|---|
| Question | Do the other drives survive? | Does layout matter with a late cut? |
| Method | Circuit model, all layouts; neighbours at 0, 6, 12 rad/s | Whole robot, foot in the air: a short, cut at once; a broken reset, cut after 1 s |
| By hand | Joint: dip near 0.2 V. Half leg: three drives lost | Short: 9 of 39 against 5. Late cut: near equal |
| Favours A | Neighbours above 10 V, chip under 60 V/µs | Half-leg cut fells 6 more of 39 |
| Load, priority | light, 1 | heavy, 2 |

A also needs a sign that such shorts happen. Two in our own drives would reopen this.

## What the project should do now

1. Build no switch. Normal joint stop: brake, reset, keep the neighbours powered.
2. RECOMMENDATION 72: credit the 2 of 76 to brake and reset, not to a joint switch.
3. RECOMMENDATION 73: give a whole leg two branches, each with a fuse.
4. STOPBOARD rule 4: cut late after a reset, at once on a short. The wait was simulated only on one leg with half the body.
5. End capacitor filling by measured voltage, not time.
6. Solve the pin-speed problem on paper before drawing copies.
7. Log every drive failure by type.
