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

## A slower pickup can save a grip without adding pressure

On article 19, lifting more slowly at 4.5 N prevented the loss at all three tested rates. Allowing an extra 0.25 N until the weight transferred also worked, even after removing it. Article 49 exposed the trade. The slower pickup kept accurate pressure while the object slipped. Extra pressure held the weight while missing the precision goal.

| Marked article | 4.5 N, original motion | 4.5 N, slower | 4.75 N throughout | 4.75 N falling to 4.5 N |
|---|---:|---:|---:|---:|
| 19 | 0/3 | 3/3 | 3/3 | 3/3 |
| 29 | 2/3 | 3/3 | 3/3 | 3/3 |
| 49 | 0/3 | 0/3 | 0/3 | 0/3 |

Each fraction counts the original, fourfold and eightfold mechanical integration rates meeting the **whole** grip test. The three simulations describe one article. Slower motion extends the lift by 460 ms. It starts height adjustment at 700 ms in place of 380 ms. The temporary increase tapers off smoothly from 440 to 590 ms. Its peak still reaches 4.802 N on article 49.

- **Article 19.** Slower pickup limited peak force to 4.546 N. Slip fell below 0.001 µm. The maximum judged pressure error was 0.176 gf or less. The original movement still slipped 1.081 mm with sixteenfold refinement.
- **Article 29.** Slower pickup kept slip between 89.16 and 89.19 µm. The original motion at sixteenfold refinement slipped 89.084 µm. The limit is 100 µm. The original coarse value above 3 mm does not predict the finer result.
- **Article 49.** At eightfold refinement slower pickup missed the 100 µm limit by 0.356 µm. The coarse and fourfold results were 3,275 and 201 µm. Preserve the failures. A tiny change to this computation could reverse the last verdict. Under extra squeeze, slip fell below 0.001 µm but the largest pressure errors across the three rates reached 0.350 gf with continuous extra grip and 0.415 gf with temporary extra grip.

The three 16× runs use only the original motion. At that rate article 49 slipped 704 µm. The other schedules have no 16× result. The [39 simulated pairs](../../../revc/force/evidence/shift_check.csv) include the unchanged-command controls. The [script](../../../revc/force/shift_check.py) verifies the earlier histories and keeps the same optical offsets when extending motion. [Checks](../../../revc/force/tests/test_shift_check.py) guard travel, timing, matched pickup and support requirements.
