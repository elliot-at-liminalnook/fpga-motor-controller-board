# Gears, final count: eight changes stand, the 40 mm limit falls

**Fit a strong steel output shaft before any brake stop, and measure the gear before trusting the model.** Written 2026-12-23 from three second looks. Votes include upholds with corrections. Nothing was built; joint torques are simulation or estimates.

*Play*: free movement before the gear teeth touch. *Yield*: the stress at which metal stays bent. *mrad*: a thousandth of a radian.

## Changes that stand

Code is under `independent/commercial/`, pages under `docs/independent-commercial/`.

| # | Final wording | Votes | Evidence | Affects |
|---|---|---|---|---|
| 1 | Replace the kit's aluminium output shaft with heat-treated alloy steel, at least 650 MPa yield, as short as the frame allows. Carry the arm on its own bearings. | 3 of 3 (steel strength: 2) | REV states aluminium 7075; the 27 g mass agrees. A slipping brake can load the shaft to about 120 N·m: 517 MPa before margin. | `joint/outside/PARTS.md`, `data.py` |
| 2 | Shaft: 900–1,060 N·m/rad, not 3,100. Joint with that shaft: 640–700, as a low case. With 65 mm of steel: about 1,060–1,120. | 3 | Hand sums, resting on 1,614 for the gear, calculated for a cable-driven leg. | `data.py` 14, 22, as a new named set: the prediction is locked |
| 3 | Widen simulated play to at least 35 mrad. Keep the 10 mrad middle. | 3 | One user reports 2.0°, on other stages. | `data.py` 38, same set |
| 4 | Subtract expected twist before comparing motor and joint angle. Cap the torque used near 35 N·m. Match sensors at mid-play. | 3 (cap: 2) | `watcher.c` subtracts nothing; `guard.c` does, with a cap. "Hard work" reaches 67–71 mrad by hand; the limit is 65. | `studies/watcher/watcher.c` 47 |
| 5 | Keep the bench marks. A failed play or stiffness mark first means: enter the measured value and predict again. | 3 | Marks are 32 mrad and, since a later edit, 650 N·m/rad. The bought gear may miss the first and sit on the edge of the second. | `topics/BENCHDAY.md` 81, 82 |
| 6 | Write the order: motor, 5:1, 3:1, output. Drop "weaker stage" as an argument against 15:1. | 3 | REV's assembly guide. The 5:1 stage then carries a third of the torque. | `topics/LEGRATIO.md` 34, 47; `studies/legratio/parts.py` 22 |
| 7 | Do not rank REV's breaking loads against Neugart's permitted loads. | 2 | Tables rechecked. Wording only. | `topics/LEGRATIO.md` 199, 202 |
| 8 | Add test cases for slow loosening and a jam. Repeat the play test after hours of load. | 2 each | Neither case is in the list. No growth rate was found. | `joint/cases/faults.py` 85; card D |

The friction law stays; all three agree.

**First step, backed by all three:** measure play and twist without motor power, up to ±17 N·m (card A). The kit's shaft is safe there, at 43 MPa. Repeat with steel.

**Hardware steps are proposals, not approved procedures** ([status](../procedures/README.md)).

## Clashes settled

- **Shaft stiffness.** The report's upper figure used too large a round bar. A [published note](https://oeis.org/A241026/a241026.pdf) (p. 6) gives 1.0355 × side⁴ for a hexagon. Side 7.33 mm gives 2,993 mm⁴, so 760 becomes 700.
- **Highest shaft torque: 105, 118 or 120 N·m.** Our model takes friction as a share of output torque (`bench/joints.json`, line 2). So (105 + 0.61) ÷ (1 − 0.119) = 120.
- **"Steel" alone is not enough.** [Cold-drawn 1018](https://www.azom.com/article.aspx?ArticleID=9138) yields at 370 MPa. By hand it stays twisted from about 86 N·m, before the aluminium's 100.

## Changes that fell

- **At most 40 mm free length (0 of 3).** It comes from simulated crouching robots, not this joint.
- **640–760 as the joint's new normal (0 of 3).** It describes the shaft we would remove.
- **Four gear faults (0 of 3 as written).** "Coupling broken" exists (`faults.py` 86). Ratcheting got one vote.

## Undecided: one vote each

| Idea | What would settle it |
|---|---|
| Reject a gear above 45 mrad | Card A on two kits |
| Shaft, bearing seat and flange in one piece | Card A: play in the outer hexagon |
| Treat the 1 N·m friction mark like change 5 | Card A: breakaway torque |
| Neugart PLE060 for the bench | A price, and stops below its 88 N·m emergency limit |

**Unverified:** the kit shaft's temper, peak stress in a drilled hexagon, this gear's real stiffness.
