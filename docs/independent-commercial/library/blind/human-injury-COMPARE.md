# Compared: human injury, blind value against ours

Compared 2026-12-23. Blind page: [human-injury.md](human-injury.md). Ours: [FAULTTREE](../../topics/FAULTTREE.md), its studies `faulttree/tree.py` and `faulttree/bridge.py`, and [DISTURBANCE](../../topics/DISTURBANCE.md) with `disturbance/impact.py`.
All our numbers are simulation or estimates. The sums marked "by hand" are new here. No code was run.

## Answer

**The fault tree has no injury value, so there is nothing to agree with. It has two stand-ins, and the blind page supports neither as a measure of harm to people.**

- **The 10-degree mark** decides what counts as a runaway. At a hand 0.4 m out that is 70 mm. The blind page finds a trapped hand at its published limit after about 9 mm, or 1.3 degrees.
- **"A drop and a runaway count the same"** is a choice, and the page says so (line 139). The blind page's energies suggest a drop is the milder of the two on this joint. We have no source for a ratio.
- **The contact limits in DISTURBANCE agree exactly:** 140 N trapped and 280 N brief for a hand. Both trace back to the same DGUV and ISO limits, so this checks our copying, not the limits.

**Advice:** change no chance in the tree. Keep 10 degrees as a mark for protecting the machine, and say that it is not an injury mark. Show the ranking for several drop weights. Correct the reach of one speed in DISTURBANCE.

## Terms

- **Runaway:** in our tree, a joint that moves more than 10 degrees on wrong torque.
- **Drop:** motor torque goes away and the brake fails to hold.
- **Trapped / brief:** the body part is clamped, or can move away from a short blow.
- **Drop weight:** how bad a drop is compared with a runaway. Our tree uses 1.

## Values side by side

| Quantity | Blind | Ours | Agree? |
|---|---|---|---|
| Hand limit | 140 N trapped, 280 N brief | same, `impact.py` line 13 | Yes, shared source |
| Skull limit | 130 N, no brief allowance | same | Yes, shared source |
| Lower leg, brief | not listed | 260 N, factor of 2 marked unverified | The blind page's DGUV note confirms the factor, except on the head |
| Forearm | 160 N in the table, 100 N measured pain | none | Ours is missing |
| Movement that matters | about 9 mm at the hand (likely 4 to 20) | 10 degrees, 70 mm | No: about 8 times apart |
| Energy of a full drop from level | 17 J | not in the tree. 17.3 J in [bench safety](../bench/safety.md) | Yes |
| Injury chance or severity | none given | none, both events count 1 | Neither has one |

## 1. Our 10 degrees is far past the hand limit

By hand, arm level, 17.28 N.m, 0.4 m, hand stiffness 75 N/mm:

- Arc: 10 degrees = 0.1745 rad. Times 400 mm = 70 mm.
- Energy from gravity alone: 17.28 x sin(10 degrees) = 3.0 J.
- Trapped hand: sqrt(2 x 75,000 x 3.0) = 670 N, before the arm's remaining weight. That is 2.4 times the 280 N limit.

**The blind figure is better supported for people.** It rests on published limits and a simple spring. A separate finger-gap rule in [numbers.md](../standards/numbers.md), finding 9, gives 9.8 mm. Our 10 degrees has no injury source.
Confidence: high that 70 mm is too far, medium for 9 mm.

## 2. What our best stop does to a trapped hand

These use the fault tree's joint (0.22 kg m2, 34.56 N.m of wrong torque, 10 ms to notice). I add the stop board's real brake, 24 to 32 ms.

| Case, from rest | Joint speed at the worst moment | Energy | Trapped hand |
|---|---:|---:|---:|
| Reset lead, gravity helping | 4.1 to 4.7 rad/s | 1.9 to 2.4 J | 530 to 600 N |
| Reset lead, no gravity load | 1.5 rad/s | 0.26 J | about 200 N |
| Supply-cut card, no gravity load | 2.7 rad/s | 0.83 J | about 350 N |

Working for the first row:

- Speed when torque ends: 2.32 rad/s (`bridge.json`).
- Gravity then adds (17.28 - 1) / 0.22 = 74 rad/s2 for 24 to 32 ms. That gives 4.1 to 4.7 rad/s.
- Energy = 0.5 x 0.22 x speed squared. Force = sqrt(2 x 75,000 x energy).
- The same steps give 12.8 to 17.2 degrees of travel. FAULTTREE says 13 to 17, so the sum matches our model.

What to take from it:

- **With gravity helping, even the reset lead leaves about twice the brief limit.** The card is worse. No stop path makes contact safe.
- **Without a gravity load the stop path does matter.** The reset lead lands under 280 N and the card above it. The reset lead is still over the 140 N held limit if the hand stays clamped.
- These forces leave out motor push and arm weight, which add to them, and padding, which lowers them. The blind page allows a factor of two either way.

Confidence: medium for the order, low for each force.

## 3. Does a drop weigh as much as a runaway?

**Probably less on this joint, but we have no source for a ratio.** The blind page gives none. A word search of our pages and studies found none. I did not search the web for one.

- A drop from level can give 17.3 J at most.
- An unstopped runaway adds motor energy. [Bench safety](../bench/safety.md) estimates 107 to 289 J at 37.8 V if the drive's speed limit has failed too.
- Both are far above the limits for a trapped hand or a face. There the extra energy may change little.
- The tree also calls a short 11-degree movement a runaway. That can be milder than a full drop.

**The choice moves our ranking.** By hand from `results.json`, 24 joints, likely inputs. The number is the drop weight below which each option causes less harm than bare drives:

| Option | As found | With the cheap steps done |
|---|---:|---:|
| Reset lead | 2.0 | 0.65 |
| Revision E, first build | 1.8 | 0.41 |
| Supply-cut card | 0.75 | 0.25 |

Example, reset lead with cheap steps: runaways fall by 0.0522 - 0.0120 = 0.0402. Drops rise by 0.0669 - 0.0046 = 0.0623. Then 0.0402 / 0.0623 = 0.65.

**It moves the false-stop mark too.** Marks are false stops per branch in 500 hours, cheap steps done:

| Drop weight | Reset lead | Card |
|---:|---:|---:|
| 2 | 0.30 | 0.10 |
| 1 (now) | 0.63 | 0.22 |
| 0.5 | 1.3 | 0.48 |
| 0.25 | 2.6 | 0.98 |

- Sum for the reset lead: (0.0402 / weight - 0.0023) / 0.06. At weight 1 it returns 0.632, our published mark.
- We assume 1 false stop per branch. **At a drop weight of 0.5 the reset lead beats bare drives. At 1 it loses.**
- The reset lead beats the card at every weight above about 0.01, because it unloads one joint and not a branch. Their runaways are equal within 2 %.

Confidence: high for the arithmetic, low for any choice of weight.

## 4. One speed in DISTURBANCE is easy to misuse

DISTURBANCE says a bare arm reaches the 140 N clamped-hand limit at 0.91 m/s by formula. That arm is light: 0.05 kg m2, or 0.31 kg at the hand (`disturbance/sim.py` line 48).

The virtual joint is heavier, 0.308 to 0.83 kg m2 by [bench safety](../bench/safety.md). By hand, speed = 140 / sqrt(mass x 75,000):

- 0.308 / 0.16 = 1.9 kg gives 0.37 m/s.
- 0.83 / 0.16 = 5.2 kg gives 0.22 m/s.

**So the limit speed for our loaded arm is about 2.5 to 4 times lower than the page's figure.** Gravity and motor push lower it further. The page's own number is right for its own arm.
Confidence: high for the ratio.

## Should our values change?

| Item | Change? | What it moves |
|---|---|---|
| Chances in `params.py` | No | Nothing. The blind page has no event rates |
| 10-degree mark | Keep, relabel as a machine mark | Wording only. Lowering it to 1.3 degrees would probably make most faults a runaway and hide the differences |
| Equal weight for drop and runaway | Keep 1 as the default, publish 0.25 to 2 beside it | The case for the reset lead over bare drives, and both false-stop marks |
| FAULTTREE line 139, "Injury" | Add: every stop path passes the trapped-hand limit when gravity helps | Stops a reader from taking a faster stop as protection for people |
| `impact.py` note "factor of two unverified" | Can cite DGUV FB HM-080, not for the head | Nothing numerical |
| DISTURBANCE clamped-hand speed | Add the arm's 0.31 kg and the 0.22 to 0.37 m/s for the loaded arm | A robot speed limit copied from that page |

**The purchase advice does not change.** Of our two stop boards, the reset lead stays ahead of the supply-cut card at every weight in the table. Whether either beats bare drives depends on the weight and on the guessed false-stop rate. The rule that nobody may be within reach of a powered joint gets stronger.

## What this does not cover

- No injury chance: how often a person is in reach, and where, is unknown.
- Children, sharp edges and contact pressure.
- The ISO text. Neither page opened it.
- Falling robots. A dropped leg joint can fell the robot, which may weigh more than a dropped arm.

## Sources reopened for this page

- [DGUV FB HM-080](https://www.dguv.de/medien/fb-holzundmetall/publikationen-dokumente/infoblaetter/infobl_englisch/080_collaborativerobotsystems.pdf), page 8, Table A.2, text read directly. It confirms 140 N for hands, 130 N for skull and for lower leg, 65 N for the face and 160 N for the lower arm. The brief-blow factor is 2 for the rest of the body and "none" for the head. Note 4 says ISO/TS 15066 took the values over.
- [Nose impact tests](https://pmc.ncbi.nlm.nih.gov/articles/PMC3242551), read through a page-summarising tool. It confirms 23 fractures in 24 tests at 4 to 16 J with 3.2 kg.
- The other sources of the blind page were not reopened.

## Experiment card

- **Question:** does the ranking of stop options survive a different drop weight?
- **Why it matters:** the case for a watcher turns on it.
- **Method:** in `tree.py`, replace runaway + drop by runaway + weight x drop, for weights 0.1 to 10, over the 20,000 draws.
- **Expected by hand:** the reset lead beats bare drives below 0.65 with cheap steps done and below 2.0 as found.
- **Would change our minds:** the card beating the reset lead at any weight above 0.1.
- **Load:** light. **Priority:** high.
