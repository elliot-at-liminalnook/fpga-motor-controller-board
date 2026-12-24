# Limbs: count of the second opinions

**Most changes stand, with corrected wording. The wider arm tube, the thicker leg tube and a softer position loop fell.** The first bench joint uses a solid bar, so buy no limb tube now.

2026-12-23. Reading only; loads are simulation or estimates. Counted: reviews [1](SECOND-1.md), [2](SECOND-2.md) and [3](SECOND-3.md) of the [report](REPORT.md). Two upholds keep a change. "F" is the report's finding. *Stub*: the short steel output shaft.

## Changes that stand

| F | Final wording | Votes | Evidence | File |
|---|---|---|---|---|
| 1 | Any limb tube: 6061-T6 with certificate | 3 of 3 | Yields at 241 MPa or more; lookalike 6063-T5 at 110 | [PARTS](../../../../../independent/commercial/joint/outside/PARTS.md) |
| 1 | A plain 40 × 2 mm arm tube survives a 165 N·m brake stop. Dents not covered | 2 (3 silent) | 76 MPa, factor 3.2 | PARTS |
| 3 | Test hub, clamp and limb at real load **on a separate fixture, never through the joint**. Bench: 118, then 148 N·m | 3 of 3 | Stub yields at 147 | [Joint mechanics](../../specs/joint-mechanics.md) |
| 1 | Prove 210 N·m before an arm moves at 4.7 rad/s. The leg's 290 is provisional | 2 of 3 | 165 × 1.25 | Joint mechanics, later robot |
| 4 | Pins that hold alone, in rings we make | 3 of 3 | Friction 0.10 holds 138 to 184 N·m; clean bare metal perhaps 276 | [Creeping clamp](../../followup/creeping-clamp.md), [mechanics](../../guide/mechanics.md) |
| 2 | Robot only: size the end-stop pad to keep the tube under 165 N·m, for a stated speed | 3 of 3 | See "Clashes" | Joint mechanics, later robot |
| 5 | Simulate 100, 200 and 400 N·m/rad with damping matched to the arm. **Keep 400 until then** | 3 of 3 | At 145 a healthy joint fails our start test (review 3) | [Virtual joint two](../../specs/virtual-joint-two.md) |
| 10 | Give "standing still" a number and a time limit | 3 of 3 | A good stop could read 79 to 87 mrad; limit 65 | Joint mechanics, lines 81, 166 |
| 8 | Spend design effort on the ends | 2 of 3 | Builder reports | [Recommendation](../../../RECOMMENDATION.md) |
| 9 | Do not pick the cited carbon tube for stiffness | 2 of 3 | 64 against 68.9 GPa | [Precision](../../guide/precision.md) |

**Text fixes (reviews 1 and 3).** Joint mechanics, line 48: 0.157 s is one swing. Creeping clamp, lines 7 and 30: 279 N·m needs clean bare steel. Mechanics: 138 to 184.

## Clashes settled

- **Atalante bends at its joints.** I opened the [paper](https://cas.minesparis.psl.eu/~petit/papers/iros2020/main.pdf): section II rules out the structure. Remove it from finding 3.
- **"Still".** Under 0.2 rad/s (review 2) and under 10 mrad of swing (review 3) nearly agree: at 40 rad/s, 0.2 rad/s is ± 5 mrad. Use review 3's 0.5 s window, because one swing can last 0.21 s. Give up after 5 s. All are first guesses.
- **Pad travel at 4.7 rad/s** depends on assumptions. Damped pad, stiff tube: 0.10 rad. Damped pad, springy tube: 0.21. Springy pad, stiff tube: 0.26.

## Changes that fell

| F | Change | Upholds | Why |
|---|---|---:|---|
| 3 | 60 × 2 arm tube | 0 | Target rests on a gear value we dropped; gains about 1.3 mm |
| 5 | Loop stiffness 80 to 145 now | 0 | Rule of thumb, not a limit |
| 1, 7 | 60 × 3 leg tube | 1 | Its fatigue case needs a hole the report forbids |
| 6 | Fall pads | 1 | Nothing that can fall is being built |
| 7 | Clamp without holes, as a rule | 1 | Only review 2 judged it; it wants an inner plug |

## Undecided, and what would settle it

- **Clamp test pass line** (5.9 mm, not 3.0; review 2): set it for the limb tested.
- **Force sensor with two flanges** (review 3): creeping clamp advises it, joint mechanics names no type. Needs the seller's hole drawing.
- **Slow down near end stops** (review 3): a robot speed plan.
- **Leg tube, fall pads:** leg and fall loads.
- **Clamp slip and dents:** card A, after the owner's approval.
- **Shaking time,** 1 to 5 s by hand: card B.
