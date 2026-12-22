# A millisecond can turn damping into growing oscillation

**Keep the response local and specify its maximum age.** When a 100 g object was held between stiff contacts, a two-millisecond reading delay allowed the bounce to die away. Three milliseconds made it grow. This happened with the same controller and a simulated velocity response with a 1.5 ms time constant. A slow network command cannot substitute for the local measurement.

[Proposed test and sources](SETTLE-TEST.md) · [113,400 linear comparisons](../../reve/evidence/settling-grid.csv) · [Extended timing](../../reve/evidence/settling-delay.csv) · [Independent integration](../../reve/evidence/settling-integration.csv) · [Equations](../../reve/lab/settle.py)

## A tug can ask the wrist to yield slightly

Subtract the force of gravity in a steady grasp. Let y denote vertical movement of the object and x the movement of the support, positive upward. In the [historical task](../rev-d/RECOVERY.md), two contacts that stick have combined stiffness K and damping B = 4 N s/m. Their upward force change is K(x − y) + B(x′ − y′). The object's acceleration is this force divided by mass. The proposed wrist velocity request is **−G × measured force change − C × x**. The first term yields under load. The second returns the wrist toward its old position. A simple velocity loop approaches that request exponentially between updates.

When velocity exactly follows the first term without delay, the changing contact force times the wrist velocity is −G × force². It removes energy. Delayed readings, recentering, motion limits and an imperfect wrist change that relation. The model samples every millisecond immediately before the next command. It adds the sensor's carried mass times wrist acceleration. Subtracting that term with a delayed accelerometer is itself feedback.

## Light sensors tolerated 2 ms on this grid

I used object masses 100, 180, 270 and 360 g and combined stiffnesses 3,097–15,770 N/m. The 70 control options vary force response G and centering C. The selection grid pairs measurement age and motion time constant in milliseconds at (1, 0.75), (1, 1.5), (1, 2.5) and (2, 1.5). Select on the slowest decaying mode with the [fixed tie rule](SETTLE-TEST.md). All six chose C = 20/s. The extended check adds (2, 3), (3, 1), (4, 2), (7, 1) and (1, 5).

| Signal at grip controller | Selected G in mm/s per N | Slowest decay /s | Growing cases on extended grid |
|---|---:|---:|---:|
| Ideal, no mass | 9 | 17.8 | 16/100 |
| 8 g on the fingertips | 9 | 18.7 | 15/100 |
| 180 g wrist, keep inertia | 9 | 20.5 | 9/100 |
| Same, subtract acceleration from same instant | 7.5 | 17.5 | 23/200 |
| Same, subtract acceleration from 2 ms earlier | 5 | 13.5 | 14/200 |
| 430 g wrist, subtract from 2 ms earlier | 2 | 8.7 | 0/200 |

Subtraction assumes both signs of a 6% scale error. A high decay rate means a mode dies out faster. A single undriven pair on the heaviest object has a decay rate of only 4/(2 × 0.36) = 5.56/s. A reduction by a factor of 50 in 200 ms needs 19.56/s for a single exponential. The largest mode alone does not predict the first peak or the time required for every initial state to settle. The heavy case's worst extended decay is near zero. It has no useful reserve there.

The opening example uses K = 15,770 N/m and the 8 g sensor. The mode changed from 18.68/s decay at 73.8 Hz to 5.98/s growth at 72.0 Hz. Both readings are plausible on a bus. The 180 g result benefits from the specific sampling phase and idealized velocity loop. It does not establish that an uncompensated wrist is preferable on a moving arm.

## Verification covers the linear model only

A matrix exponential gives the continuous solution over each held command. The state carries the force delay, previous command and separate acceleration history. I calculated the decay rate from the logarithm of the largest absolute eigenvalue. The passive poles agree with the analytic damped oscillator within 10⁻¹¹. A separate numerical integration with explicit sample queues differed by at most 10⁻¹⁰ of the 0.1 mm or 20 mm/s reference scales over six trajectories. Growing cases stop early. The [regression](../../reve/tests/test_settle.py) limits this error to 10⁻⁸. Reproduce with `python3 -Bm reve.lab.settle`.

Sticking at zero mean load error is a special case. During a slide the available upward force is capped by friction. Neither the model nor its numerical agreement guarantees passivity, contact, a usable sensor, permission to move the wrist or success on a real object.
