# Ask for 81 ms more before raising the current

**Let a host negotiate more time on a tight move.** This removed all eight clipped commands on a fresh 48 simulated moves and cut average winding heat by 43%. Only 27 proposals still met the original schedule. A coordinated move must be renegotiated for everyone it affects. Otherwise decline the changed plan. The controller cannot extend its own authorization.

## A fitted load predicts the cost of acceleration

The [planner](../../reve/controller/retime.py) joins 10 ms waypoints with fifth-degree curves. Each end specifies angle, speed and acceleration. Increasing duration reduces the speed term roughly in proportion to the extension and the acceleration term with its square. Dividing estimated acceleration torque, drag, sliding friction and bias by fitted torque per amp gives a predicted demand. The planner adds magnitudes, so a friction estimate cannot cancel the predicted acceleration. It samples every 0.5 ms and checks position, speed, acceleration and adjacent displacement. This is a prediction with the [earlier calibration](SPIN.md). Interpolation extrema, voltage, heating, changing loads, gear play and coordinated timing still need independent checks.

The [selection](RETIME-TEST.md) picked 65% of 8 A for planned effort and no extra smoothing. It tried 12 combinations on 18 moves, then froze them. The 35% left over is a fitted allowance for the controller to correct errors on this task. It is not a motor specification. The original 8 A ceiling applies to the requested torque-producing current. Phase peaks can exceed it.

| 48 fresh motions each | Original | Fixed extension | Proposed |
|---|---:|---:|---:|
| Mean motion time | 800 ms | 1000 ms | 880.83 ms |
| Beyond original arrival | 0 | 48 | 21 |
| Requested current reached its limit | 8 | 3 | **0** |
| Highest phase peak | 8.93 A | 8.63 A | 7.85 A |
| Mean winding heat including final hold | 0.304 J | 0.167 J | 0.172 J |
| 95th percentile root mean square angle error during motion | 6.05 mrad | 4.52 mrad | 5.97 mrad |
| Still outside rest criterion | 2 | 6 | 2 |

The comparison uses the same three motor families, eight fresh samples of each and two loads, each with a 100 ms hold. Rest requires the last 10 ms within 0.005 rad of the goal and 0.1 rad/s of zero speed. Each policy tracks its own timeline. Fixed extension saves another 5 mJ on average but loses four additional settlements. Slowing every move equally offers no guarantee.

## A lighter payload can be harder to stop precisely

With an unannounced 35% decrease in inertia, **19 of 24** failed to settle under the proposal. Double the drag and 21 failed. Neither produced any clipped commands. A 25% increase in inertia led to two clipped commands and three rest failures. The acceleration correction for an old heavy load can be too large even within the current limit. Detect payload changes, test near rest and fall back to conservative motion with a new grant. The jig cannot identify future load changes.

[All 648 runs](../../reve/evidence/retimed-motions.csv.gz) · [Comparison](../../reve/evidence/retimed-summary.csv) · [D50 motion](../../reve/evidence/retimed-trace.csv.gz) · [Simulation](../../reve/lab/retimed.py).
