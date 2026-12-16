# A 0.025 gram-force change worked while the contact stayed put

**The most promising small step is 0.025 gram-force (gf), about the weight of 25 mg.** In simulation, one optical reader near the centre made that adjustment in both directions on all 40 gradual surfaces with a fixed contact. When the object moved across the pad, only 8 passed. For moving contact, all 40 passed at 0.25 gf. These describe changes around an existing 1 gf grip on a fixed stand. Total force can still be wrong by more than the commanded change.

## Make an adjustment and its opposite

Each [experiment](../../../revc/force/resolution.py) uses a fresh set of 48 simulated [foil assemblies](FOIL.md) across four sensor and contact conditions. The drive seeks at 4 mm/s. It begins the change at 530 ms, holds for 80 ms, returns to 1 gf for 80 ms and releases. Each device must pass both orders, starting once with an increase and once with a decrease. Each order tests the initial change **and the return**. We use the mean of each level's final 20 ms. A 0.025 gf command must change each mean by 0.01875–0.03125 gf in the right direction.

These [counts](../../../revc/force/evidence/resolution_summary.csv) include only the 40 devices with a gradual contact law. The stationary tests hold the initial off-centre contact position fixed. The moving test crosses the face during the first change.

| Requested step | 0.010 gf | 0.025 gf | 0.050 gf | 0.100 gf | 0.250 gf |
|---|---:|---:|---:|---:|---:|
| Strain behind the retainer, stationary | 3 | 16 | 32 | 40 | 40 |
| One optical package near centre, stationary | 21 | 40 | 40 | 40 | 40 |
| Two optical packages, stationary | 34 | 40 | 40 | 40 | 40 |
| Near centre, contact moving | 1 | 8 | 24 | 38 | 40 |

**None of the eight abrupt interfaces passed the complete task** with any choice. A hard first hit matters even if the tool later regulates force perfectly. The highest first peak was 9.74 gf. All 40 gradual devices passed the [filtered guide calibration](GUIDE_FIT.md). The original raw screen would reject four. The `with_raw` column in the summary includes that extra rejection.

## Check that the command caused the change

The stand also runs each device with the same simulated disturbances and no pressure adjustment. We check that the seven recorded signals for command, voltage, current, pressure estimate, actual load, contact location along the normal and tilt match exactly before the first change. Subtracting the reference then isolates the effect of the command. The robot has no access to the reference during operation.

[Case 432](../../../revc/force/evidence/resolution.csv) shows why the object gets the last word.

| First requested change | Reported change | Effect versus no command | Actual change felt by object |
|---|---:|---:|---:|
| +0.025 gf | +0.00739 gf | +0.02428 gf | **−0.00551 gf** |

Without a command, pressure fell by 0.0298 gf as the contact moved. The actuator corrected most of that loss. The object still felt less pressure. We require both the delivered and the isolated change to match the request within 25%. After return the isolated effect must be within 25% of the increment from zero. This excludes apparent responses caused by disturbance alone.

The unchanged and changed trials also need actual contact before the first window, no protective stop, no overtravel, backing contact, warning or clipping, a peak no higher than 1.50 gf before the step and 1.75 gf overall, each window within 0.25 gf of its absolute target, readings below the upper calibration limit, final separation and no pressure in the last 30 ms. These are study screens. The task does not certify harmless contact.

## The finest adjustment is larger than the electronic noise and smaller than the absolute error

For a stationary contact and one centred reader at 0.025 gf, the 95th percentile of the worst adjustment error was 0.0048 gf. The worst absolute window error reached **0.0813 gf**. The largest window peak-to-peak variation was 0.0028 gf. The optical estimate alone would credit 39 of 40 devices at 0.010 gf. Actual pressure credited 21.

With motion at 0.025 gf, the 95th percentile adjustment error reached 0.0209 gf. The same statistic with the uncommanded motion subtracted was 0.0023 gf. The largest peak-to-peak change within a scoring window reached 0.126 gf. Increasing converter resolution alone cannot solve that problem.

The optical model assumes the opposing brightness changes, calibration and common thermal drift described in [the detector study](SHADOW.md). It excludes changing shear, adhesive creep, independent receiver ageing, gross contamination and gravity shifts. A single reorientation of a 53 mg face from horizontal to vertical can change its weight along the sensing direction by 0.053 gf. Small changes need a stable reference.

[Rebuild and audit the paired trials](../../../revc/force/README.md#distinguish-a-commanded-change-from-contact-motion).
