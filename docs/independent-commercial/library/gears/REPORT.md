# Gears: fit a strong steel output shaft, then measure play before trusting the model

Reading and hand arithmetic, 2026-12-23, corrected after [second looks](SECOND.md) and an audit. Our torques are simulation or estimates.

## The answer

**The $100 REV gear kit can stay as the first bench gear, but not with its own output shaft.** It is aluminium; our model says steel. By hand, our hardest brake stop could twist it for good.

**Nothing shows the kit suits a leg or a heavy arm.** The maker publishes breaking loads for its gears, but no working torque, life, play or stiffness. One forum user reports about 2° of play when new, beyond our model's range.

**Our friction estimate survives,** at least when warm. The choice of moteus drives and stop boards stands.

**Words.** *Play*: free movement before the gear teeth touch. *Stiffness*: torque per radian of twist. *Yield*: the stress at which metal stays bent. *mrad*: a thousandth of a radian, 0.057°.

## What it changes in our design

The eight changes that stood in [SECOND.md](SECOND.md), with finding numbers:

1. **Replace the output shaft** with heat-treated alloy steel, at least 650 MPa yield, as short as the frame allows. Carry the arm on its own bearings (1, 2).
2. **Correct the joint model in a new, named set.** Low case, with the kit's shaft: 640–700 N·m/rad. With 65 mm of steel: about 1,060–1,120 (1).
3. **Widen simulated play to at least 35 mrad.** Keep the 10 mrad middle (3).
4. **Subtract expected twist before comparing motor and joint angle,** using at most about 35 N·m. Match the two sensors at mid-play (4).
5. **Keep the bench marks.** On a failed play or stiffness mark, enter the measured value and predict again. The reported gear misses our 32 mrad limit (`topics/BENCHDAY.md` 81).
6. **Write down the stage order: motor, 5:1, 3:1, output** (6).
7. **Do not rank REV's breaking loads against Neugart's permitted loads** (5).
8. **Add test cases for slow loosening and a jam.** Repeat the play test after hours of load (8, 9).

## Findings

**1. The kit's shaft makes the joint less than half as stiff as we assume.**
- Value: 900 to 1,060 N·m/rad for the shaft's full 76 mm. With 65 mm free, in a row with our 1,614 for the gear: about 640 to 700.
- By hand: a 12.7 mm hexagon has a torsion constant of 1.0355 × side⁴ = 2,993 mm⁴ ([note, p. 6](https://oeis.org/A241026/a241026.pdf)). 27.0 GPa × 2,993 ÷ 76.2 = 1,060. An inscribed round bar gives 900.
- Source: [shaft page](https://revrobotics.com/.5in-Rounded-Hex-Shafts), aluminium 7075; [kit page](https://www.revrobotics.com/rev-25-2109/), 27 g (steel: 76). Shear modulus from the [encyclopedia's](https://en.wikipedia.org/wiki/7075_aluminium_alloy) 71.7 GPa and 0.33: 71.7 ÷ 2.66 = 27.0.
- Type: maker's specification, estimate. Confidence: high on material; low on the total: 1,614 was calculated for a cable-driven leg.
- Affects: `joint/outside/data.py` 14, 22.

**2. A hard brake stop may twist that shaft for good.**
- Value: permanent twist from about 100 N·m (yield strength 430 MPa) to 111 (480). Our stops are 84 N·m simulated and 105 by hand (`joint/outside/PARTS.md` 20). Gear friction can raise the shaft's share to about 120.
- By hand: 0.577 × 430 MPa × 402 mm³ = 100 N·m, for a 12.7 mm round bar.
- **"Steel" alone is not enough.** 120 N·m needs 120 ÷ 402 mm³ ÷ 0.577 = 517 MPa before any margin. [Cold-drawn 1018](https://www.azom.com/article.aspx?ArticleID=9138) yields at 370 MPa, so it stays twisted from about 86 N·m.
- Source: [REV's representative, post 47](https://www.chiefdelphi.com/t/look-new-rev-product-max-planetary-gearbox/397835?page=3), calls the shaft the main limit. Strength: the same encyclopedia, for temper T6. REV states no temper.
- Type: vendor claim, estimate. Confidence: high that it is weakest, medium on torque.
- Affects: `topics/LEGRATIO.md` 199, `joint/outside/PARTS.md` 11.

**3. New kit gears are reported with about 2.0° (35 mrad) of play.**
- Conditions: "a couple" of units, two 5:1 stages, no method. Half is blamed on the output hexagon.
- Source: [post 154](https://www.chiefdelphi.com/raw/505971/154).
- Type: user report. Confidence: low to medium: one person, who recommends a rival gear.
- Affects: `joint/outside/data.py` 14, 22, 38.

**4. Soft shaft and play together can trip our own stop rule.**
- Value: the limit is 65 mrad. At about 34.5 N·m the twist is 49 to 54 mrad. Half of the 35 mrad play makes about 67 to 71.
- With 65 mm of steel it is about 50, so change the shaft first.
- Cap the subtraction, or a faulty drive could excuse itself.
- Source: `joint/outside/boards.py` 26; `studies/watcher/watcher.c` 47 (no subtraction); `studies/guard/guard.c` 37 (subtraction with a cap).
- Type: code reading, estimate. Confidence: high on the code, medium on the sum.
- Affects: `topics/VIRTUALJOINT.md`, `topics/ROBOTSTOP.md`.

**5. A still-load figure is not a working rating.**
- Value: 3:1 held 290 N·m, 5:1 broke at 240, the output socket at 250. Shocks can break it lower.
- REV's one working torque is for its brake cartridge, a clutch: 16.95 N·m, against 1,200 still.
- At 15:1 the Neugart PLE060 allows 35 N·m running, 70 maximum, 88 emergency (1,000 times). The PLE080 allows 93, 176, 220, but weighs 2.6 kg against 0.58.
- Source: [load ratings](https://docs.revrobotics.com/ion-build/motion/maxplanetary-system/load-ratings); [cartridge](https://www.revrobotics.com/rev-21-2131/); PLE catalogue pp. 20–23.
- Type: makers' specifications. Confidence: high.
- Affects: `topics/LEGRATIO.md` 199–210.

**6. In the maker's order, the 5:1 stage is not the weak point.**
- Value: it carries a third of the joint torque. Exception: a 2:1 cartridge goes nearest the motor.
- Source: [assembly guide](https://docs.revrobotics.com/ion-build/build-guides/maxplanetary-gearbox-assembly/neo-and-other-500-motors); [2:1 page](https://www.revrobotics.com/rev-21-2140/).
- Type: maker's specification. Confidence: high.
- Affects: `topics/LEGRATIO.md` 34, 47; `studies/legratio/parts.py` 22.

**7. Our friction law is inside the spread.**
- Value: loss at 17.3 N·m is 2.7 N·m by our law. Two Harmonic Drive 15:1 gears give about 2.4 (size 14) and 3.1 (size 20). Unloaded breakaway is 1.1 and 1.8 N·m, against our 0.69.
- Source: `docs/datasheets/library/hd_hpg_2014.pdf`, pp. 20–23; curves for 3,000 rpm, read by eye.
- Type: maker's specification. Confidence: medium.
- Affects: `joint/outside/data.py` 22, `topics/HOLDARM.md` 48.

**8. Play can grow a lot, but we found no rate for a small steel gear.**
- Value: about 15° after about an hour near 75 N·m on a REV gear, cause unknown. About 50 arcmin at a robot's ankle after long use, against a gearbox average of 5. A printed gear gained 0.25 mrad an hour.
- Source: [post 151](https://www.chiefdelphi.com/raw/505971/151); [arXiv 2604.21541](https://arxiv.org/html/2604.21541), 5.4.2; [arXiv 2202.12395](https://arxiv.org/abs/2202.12395), 4.5.
- Type: user report; authors' report; measured. Confidence: low; medium; high for that gear.
- Affects: `CALIBRATION.md` 157.

**9. Losing the gear path is a real fault, but our list misses two forms.**
- Value: robots have broken knee gears and loosened hips; a set screw slipped near 1 N·m. No failure rate found. "Coupling broken" is already a case (`joint/cases/faults.py` 86); slow loosening and a jam are not.
- Source: [arXiv 2304.13653](https://ar5iv.labs.arxiv.org/html/2304.13653); [builder's log](https://blog-575.pages.dev/2019/01/11/pinions-set-screws-and-glue).
- Type: user reports, code reading. Confidence: high that it happens, low on how often.
- Affects: `joint/cases/faults.py` 85.

## Contradictions with our pages

Code: `independent/commercial/`. Pages: `docs/independent-commercial/`. Line numbers may drift.

| File, line | It says | Evidence |
|---|---|---|
| `joint/outside/data.py` 14; `library/guesses/mechanics.md` 188, `rank.md` 116 | Steel shaft, 3,100 N·m/rad | Aluminium, about 900 to 1,060 |
| `topics/LEGRATIO.md` 47 | 15:1 has the weaker stage | Not in the maker's order |
| `studies/legratio/parts.py` 22 | 15:1 fails at 240 | Socket 250; the kit's shaft gives way first |
| `topics/LEGRATIO.md` 199, 202 | REV usable, PLE060 "too weak" | Breaking load against permitted load |
| `topics/LEGRATIO.md` 205 | Berkeley play unknown | At most 22.9 mrad; `OPEN-HARDWARE.md` 97 has it |
| `topics/GEARING.md` 106 | Stiffness measured on a robot gearbox | Calculated, cable leg (`bench/joints.json` 5, 7) |

## What remains unknown

- Play, stiffness, friction and life of our stack; what moved in the 15° report.
- The kit shaft's temper; peak stress in a drilled hexagon.
- Shock strength; friction at rest or in the cold.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

| Question | Method | Expected by hand | Would change our minds | Load, priority |
|---|---|---|---|---|
| A. Play, twist, friction? | No motor power. Lock input, load ±17 N·m, read angle before and after the hexagon; turn output with a scale. Repeat with steel | 35 mrad, half in the hexagon; 0.7 to 1.8 N·m | Under 15 mrad saves the model; over 60 rules out arms | Hardware, 1 |
| B. False stops with honest parts? | Rerun joint: 640, 700, 1,060, 1,120 N·m/rad; play 35, 50, 80 mrad | False stops at peak load with the kit's shaft | None at 640 and 35 | Heavy, 1 |
| C. Do brake stops damage it? | Steel shaft. Guarded inertia wheel, nobody in reach: 100 stops each at 40, 60, 84 N·m | Shaft at 56% of yield | Lasting twist or crack | Hardware, 2 |
| D. Does play grow? | Card A after 1, 3, 10, 30 h at 17.3 N·m | No basis | Over 10 mrad gained | Hardware, 2 |

## What changed after review

**Changes that fell** (votes in [SECOND.md](SECOND.md)):
- **At most 40 mm free length.** Fallen, 0 of 3. It came from simulated crouching robots. The six that finished a deep crouch had both knees above 1,270 N·m/rad; the six that failed had one below 1,140 (`topics/ROBOTPACK.md` 127). This joint has no such need.
- **640 to 760 N·m/rad as the joint's new normal.** Fallen, 0 of 3. It describes the shaft we would remove, and its top was too high.
- **Splitting "gear slips" into four faults.** Fallen as written, 0 of 3. Two new cases remain (change 8).

**Withdrawn earlier:** friction "probably too low" at light load; friction of "2.4 N·m plus 4%"; the 250 N·m socket breaking first; strength 14 times the holding load (about 6).

**Objection rejected:** *doubled friction fails in the cold at light load.* True for size 20. Size 14 needs about 2.0 N·m, equal to twice our law.

## Corrected after the citation audit

Each point was checked again at the source on 2026-12-23. None was rejected.

- **Shaft strength:** the upper value is now 480 MPa and 111 N·m. The old one was not on the cited page.
- **Shear modulus:** now worked out from two figures on an opened page. The audit had marked it unverified.
- **Crouch:** now says what the twelve simulated robots did, with its line.
- **84 and 105 N·m:** source line added.
- **The 2.0° report:** "a couple" of units and "forum user", not two units and an engineer.
- **Line numbers:** `BENCHDAY.md` 81 and `HOLDARM.md` 48.
- **Found while checking:** the bench stiffness mark now starts at 650 N·m/rad, not 700 (`BENCHDAY.md` 82). The kit's shaft, at 640 to 700, would sit on that edge.
- **[SOURCES.md](SOURCES.md):** five rows corrected: tooth losses, load guidance, twisted shafts, the paper link, and the trade article.

Details: [friction](friction.md), [play](play.md), [failure](failure.md), [kit](kit.md), [review](REVIEW.md), [sources](SOURCES.md).
