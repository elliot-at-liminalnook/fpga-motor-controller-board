# The block can slip before the height motor starts

**The first chance to prevent these losses comes during pickup.** In three simulated lifts the left fingertip passed 0.1 mm of slip 40–117 ms before the height drive started. Allowing an extra 0.25 N of squeeze on each side prevented gross sliding in these examples. That is about 25.5 gram-force (gf) per finger, a large change for a fragile item. One of the cases changed outcome when we refined the calculation. Do not use 4.75 N as a general rule.

[Compare the 24 grips](index.html#balance) · [Reproduce the shifted cases](../../../revc/force/offcentre.py) · [Full results](../../../revc/force/evidence/offcentre.csv) · [Signal identities](../../../revc/force/evidence/offcentre.json)

## Force accuracy alone would miss the three losses

Start with the [original release of the rotation guide](FREE_LIFT.md) 1 mm above the table and the [marked height drive](LEVEL.md) starting 380 ms into a 20 mm lift. The 360 g block's centre of mass can shift inside it even though the shape stays the same. We used 4.5 N per finger and friction coefficient 0.50. With the weight centred or 1 mm right, all 24 reached the transport goal. Moving the weight 1 mm left lost three on the original time grid. The direction with more problems depends on the particular objects.

Each of these three cases still made the requested 1 gf increase and return on both sides. The slip limit applies throughout the lift. It measures the largest change in sliding displacement on either finger from the start of the motion. Transport also requires at least 18 mm of clearance during the loaded test, settling, continued permission and no more than 8 mm of drive travel.

| Article in the second set | First 0.1 mm slip at 4.5 N | Before height correction | Worst slip by test end | Smallest loaded clearance | Worst force error at 4.75 N |
|---|---:|---:|---:|---:|---:|
| 19 | 339.55 ms | 40.45 ms | 5.072 mm | 16.970 mm | 0.176 gf |
| 29 | 263.30 ms | 116.70 ms | 3.298 mm | 17.875 mm | 0.197 gf |
| 49 | 272.80 ms | 107.20 ms | 4.804 mm | 17.037 mm | 0.344 gf |

These are the marked drive results at the original integration rate. The crossing times match the fixed fingers because both controllers had the same motion until the height drive started. Each replay checks all ten signal hashes against the original cases at 4.5 N, then repeats the loaded motion to locate the crossing. A reading from the left fingertip caused the first recorded crossing in all three. This is a diagnostic performed after the run. It does not demonstrate detection by an onboard slip sensor.

## Raising squeeze and moving the fingers solve different problems

Both 4.75 and 5 N per side kept slip below the limit on all three objects with fixed or adjustable height at both original and fourfold resolution. Only the height drive met the **absolute** force criterion, on two out of three objects at either higher setting. Article 49 exceeded ±0.25 gf even after sliding stopped. At a request of 4.75 N the maximum simulated force reached 4.805 N. At 5 N it reached 5.055 N. A permitted command must account for the resulting peak.

The off-centre study includes 36 pairs of runs with and without the scheduled change. It reuses challenging cases selected for failure, so these fractions cannot predict reliability. A different friction law, different compliance or small shifts in mass could reverse the result.

## A near-slip can change by millimetres with a smaller calculation step

On article 29 at 4.5 N, fourfold mechanical refinement gave only 0.08935 mm of slip and the adjustable grip passed. At original resolution the same grip slid 3.298 mm. The [repeated comparison](../../../revc/force/tests/test_flow_gain.py) preserves that disagreement. The original two other failures persisted. Their first crossing times remained the same to one 50 µs sample, but the final distance for article 49 changed by 0.59 mm. A change in the onset of sliding can determine an entire trajectory.

A physical evaluation would need an independent record of normal load, shear and motion at both contacts from before the table releases the weight. Include compliant and fragile objects that cannot accept a larger peak. No powered test is authorized.
