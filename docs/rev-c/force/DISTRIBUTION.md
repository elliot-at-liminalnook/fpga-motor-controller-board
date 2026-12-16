# Only 16 of 48 grips could sustain the same pressure on both fingers

**Check how the weight reaches each finger before trying to correct the pressure difference.** The [48 grip trials](TAKE_WEIGHT.md) asked for the same force perpendicular to each contact. All 48 managed a one gram-force (gf) change. Only two also carried the object and held both absolute levels within ±0.25 gf. Even a perfect controller could sustain those levels on just **16** of these geometries and load combinations in static balance.

This is a numerical bound on two contacts. It uses the original 12 articles four times. A stationary object can redistribute the load in more ways than our fingers actually allow. A feasible result only gives the controller a chance.

## The fixture supplies a hidden advantage

The simulation lets the block translate horizontally and vertically. A guide stops it rotating. That guide can oppose a turning moment, allowing one finger to carry more weight. We tested two different limits using the same 360 g mass, angles, friction and force targets.

| Per finger | Friction | Complete in the original simulation | Equal force possible with guide | Possible without guide¹ | Possible after alignment¹ |
|---|---:|---:|---:|---:|---:|
| 4 N | 0.55 | 1/12 | 4/12 | 1/12 | 12/12 |
| 4 N | 0.50 | 0/12 | 3/12 | 1/12 | 12/12 |
| 4.5 N | 0.50 | 1/12 | 4/12 | 1/12 | 12/12 |
| 5 N | 0.50 | 0/12 | 5/12 | 1/12 | 12/12 |

¹ The two contact points sit at equal height, equally spaced to either side of the centre of mass. Each can push inward with up to 8 N horizontally. Alignment rotates the object until both inward normals have the same upward tilt. It preserves the change in width with height. This last column assumes exact orientation, a steady load and no cost to reposition the object. It gives no credit for achieving that pose in motion.

The [case data](../../../revc/force/evidence/distribution.csv) include a concrete example. At 4.5 N per finger, article 34 missed by as much as 3.748 gf in the original pressure windows. Perfect steady redistribution could get no closer than 3.423 gf with the guide. Removing the guide puts the limit at 3.614 gf. A better converter alone cannot make this geometry meet the original target.

Article 54 is the exception. It has only 0.040° of common tilt. Static balance permits 0.131 gf error without the guide. Its largest error at 4.5 N was 0.198 gf. On the more slippery 4 N trial the same object failed transport even though precise squeeze was possible. Angle and traction are separate limits.

## What fixes the limit

Consider two opposing contacts. Let X be the common inward horizontal force, Y the left upward support and W the weight. The right contact supports W − Y. A freely turning object with the centred support above requires Y = W/2. For each finger, rotate its inward and upward components into a perpendicular force N and a tangential force T. Positive angle θ tilts the inward direction up. For the left finger,

```text
N = X cos θ + Y sin θ
T = Y cos θ − X sin θ
```

The right finger uses its own θ and W − Y. Each N must be nonnegative. Static friction can give at most μN along the surface. For a requested F, require both values of N to lie between F − e and F + e. Find the smallest possible error e. Check both F and F + 1 gf. On [parallel faces](PROJECTION.md) the pressure difference is fixed by gravity even with the guide.

The [solver](../../../revc/force/distribution.py) intersects the limiting planes in X, Y and e. For each solution it also combines inequalities with nonnegative weights to show why no smaller error works. Across the panel these bounds matched within 0.001 piconewton in floating point. This small number checks arithmetic. Physical uncertainties are much larger.

The [independent tests](../../../revc/force/tests/test_distribution.py) build a polygon of possible forces at each contact and check whether the two can sum to the required load. They test errors just above and below each computed limit on 120 additional cases. A second formulation in [normal and tangential coordinates](../../../revc/force/projection.py) checks the free object.

A moving object can temporarily trade force for acceleration. These steady limits do not decide what happened in a particular 45 ms window. Use the change in momentum and any support reaction over that window before judging the controller.
