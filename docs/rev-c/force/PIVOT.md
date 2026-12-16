# A stiffer fingertip helped more than a second detector

**Start with the stiffness of the cap and its attachment.** Doubling the aluminium thickness took the moving-contact result at 0.025 gram-force (gf) from 8 to 36 passes among 40 simulated instruments. Adding an opposite detector to the original cap reached 16. The thicker cap with both detectors reached 40. The same devices informed the choice, so that last result calls for a fresh comparison.

## The contact point can sink as it travels

A force F at distance x from centre exerts moment Fx. If resistance to tipping is K, a small rotation Fx/K moves that point another **Fx²/K** in the direction of the force. Moving to the centre takes back this displacement. For 1 gf, x = 2.5 mm and K = 0.00373 N·m/rad, this gives 16.4 µm. A 60 N/m spring would need to change by about 0.10 gf to accommodate that motion at fixed support height. At 0.0193 N·m/rad, the same movement gives about 3.2 µm or 0.019 gf. The servo has to make up the difference while the contact moves.

Across the 48 simulated assemblies, doubling the upright and lid thickness took their median from 128 to 255 µm. The median resistance to tilt increased from 3.73 to 19.25 mN·m/rad. The moving mass rose from 53.5 to 80.7 mg. The unloaded axial frequency fell from 168 to 138 Hz. The [experiment](../../../revc/force/pivot.py) held the net static preload, warm zero, normal spring, object, readout parameters and command fixed. Inertia scales with mass. The comparison assumes weight compensation. The physical mass position, adhesive and bending of individual parts need separate checks.

## Keep the same command and move the support

The [paired tests](RESOLUTION.md) cover actual and command-induced changes in both directions around a 1 gf hold, constant pressure before and after, initial contact, calibrated range and release. Each number counts successful devices out of 40 on gradual surfaces. The last column gives the 95th percentile of the worst peak-to-peak force variation **within a 20 ms scoring window** at the 0.025 gf request.

| Change from the moving single-centre test | 0.025 gf | 0.100 gf | Variation |
|---|---:|---:|---:|
| Original cap and mounting error up to 0.2 mm | 8 | 38 | 0.0478 gf |
| Read at the precise centre, 1 nm residual offset | 20 | 39 | 0.0462 gf |
| Average two opposite detectors | 16 | 40 | 0.0473 gf |
| Move the same crossing 82 ms earlier | 32 | 40 | 0.0121 gf |
| Move it 42 ms later | 5 | 27 | 0.0797 gf |
| Add only the mass of the thicker cap | 8 | 38 | 0.0470 gf |
| Add only the resistance to tilt | 35 | 40 | 0.0111 gf |
| Thicker cap | 36 | 40 | 0.0109 gf |
| Thicker cap and opposite detectors | 40 | 40 | 0.0099 gf |
| Thicker cap, 42 ms later | 24 | 40 | 0.0167 gf |
| Thicker cap, crossing shortened to 3 ms | 39 | 40 | **0.203 gf** |

All 80 combinations of timing or hardware and the eight abrupt contacts failed the complete test at both sizes. Peak force still reached 9.74 gf during approach. The [summary](../../../revc/force/evidence/pivot_summary.csv) retains the extra free-space screen. It would reject 4 of the 40 successes for two detectors on the thicker cap.

## A short transient can disappear into a good average

At 3 ms, actual variation reached **0.326 gf** in one scoring window. That is thirteen times the requested change. A 20 ms mean can count that trial as accurate after the spike has subsided. Report the excursion, its duration and the force felt as the object moves. Require a separate pressure limit for the task. This experiment prescribes a moving contact and ignores tangential forces. It leaves the mechanism for carrying large loads open.

[Rebuild the 1,920 changes and their 480 reference runs](../../../revc/force/README.md#change-the-resistance-to-tipping).
