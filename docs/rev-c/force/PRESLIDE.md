# Keep fast current correction for now

**The motor can damp a shaking finger. Slowing its current correction makes other faults worse.** A 6 ms, 15% voltage dip on one simulated 12 V system changed a 4 N grip by up to 7.73 grams-force (gf) with the slower control. The same outer force law reached 0.71 gf with fast current correction. Both need independent protection. These are model results on deliberately difficult fixtures.

## Friction can act like a spring

The [previous small-signal analysis](DAMPING.md) allows the motor to slide. The [time simulation](../../../revc/force/bench/tendon.hpp) also lets four tiny elastic elements stretch until each breaks free. On case 43, together they can add 34.78 N/mm of stiffness at the motor, referred to the finger. The object itself is only 7.55 N/mm. The motor then participates in a different vibration.

The [expanded model](../../../revc/force/pressure_modes.py) tests zero, one quarter and all of the incremental stiffness. One quarter is a sensitivity check near the point where the steepest element has slipped. The controller does not know this fraction. At 4 N with an accurate local angle slope, case 43 gave the following [results](../../../revc/force/evidence/preslide.csv).

- With no added stiffness, a small disturbance decayed at 32/s near 95 Hz.
- At a quarter of full stiffness, it grew at 36/s near 96 Hz. The nonlinear grip showed a 6.15 gf peak-to-peak oscillation near 97.5 Hz. The linear calculation used the final learned compliance from that grip.
- Tripling integration steps gave 6.31 gf near 97.5 Hz. Explicit switching gave 5.93 gf near 97.5 Hz with samples clear of switching edges. Shifting the sampling phase by half a sample interval gave 6.98 gf near 98 Hz. The closest sample was then only 2.1 ns from an edge. Treat that phase as a timing hazard.
- Doubling viscous damping in the spring or changing the electrical and force controls lowered the nominal swing below 0.06 gf each. The linear check still predicted growth with the more viscous spring. It cannot decide which friction elements will slide, when the angular indication will change or how large the resulting oscillation will be.

[Switched replays](../../../revc/force/evidence/preslide_edges.csv) include three further challenges. A change of a few hundredths of a gram near a limit can change the verdict. The conversion and switching times still require circuit verification.

## The extra damping comes at a price

A moving rotor generates a voltage that opposes current. A fast current regulator cancels much of that voltage. The trial controller allows the voltage to brake the drive on a firm grip. With winding force constant K in N/A at the finger, this adds up to K²/(1.5 R) of damping in N s/m when the winding inductance and current correction have little effect. The factor 1.5 follows the three-phase peak-current convention. At K = 7.52 N/A and R = 0.79 Ω that gives about 48 N s/m. Friction and the series spring can prevent the motion reaching the motor.

The [trial](../../../revc/force/bench/control.hpp) changes the current gains as the hold control blends in. At full blend it commands a voltage change equal to the calibrated resistance times the change in requested current. It retains a slow integral correction. It discards both increments on saturation. The same phase-current checks, voltage limits and pulse generation run throughout. This is a native simulation variant of the C control path. The hardware timing of this variant remains untested.

A [search](../../../revc/force/evidence/drive_damping.csv) of 256 combinations included two loads, three friction slopes, two angular slopes and five fixtures. Candidate 71 reduced the worst predicted growth from 130/s to 2.19/s. Ten of the 60 conditions still grew. I rounded that candidate, then reduced its share of pressure-derived motion from 87.5% to 63% and its compliance multiplier from 0.336 to 0.31. I increased damping from 60 to 78 N s/m after testing eight fixtures. The current integral gain at full blend is 2π × 3.85 Hz times resistance in continuous units.

## The larger test reverses the recommendation on the quiet fixture

The [time-domain comparison](../../../revc/force/evidence/hold_dynamics.csv) varies the contact over about 0.5 to 100 N/mm and changes the motor, sensor position, noise and delay. The 64 trials include the eight tuning examples. Earlier screens also inspected the full set. The counts describe these cases, with no population probability attached.

| Grip and angular reversal error | Bounded pressure damping | Retuned with slow current | Bounded with twice the spring damping |
|---|---:|---:|---:|
| 4 N, no flat travel | 62 | 64 | 63 |
| 4 N, 0.06° flat travel | 59 | 45 | 58 |
| 10.5 N, no flat travel | 64 | 61 | 64 |
| 10.5 N, 0.06° flat travel | 59 | 39 | 60 |

Each count requires uninterrupted contact, usable readings and at most 0.25 gf of error throughout three late 45 ms windows before, during and after the 1 gf change. This tests only the loaded hold. It includes cases that need more than 8 mm of travel. See the [complete adjustment test](ADJUSTMENT.md) for causality and full grip criteria. A high hold score alone cannot qualify the mechanism.

Keep the [bounded approach](DAMPING.md) as a fallback for angular errors. Compare against direct angular damping on sensors that can see a small reversal. Do not mix individual gains from these experiments. On case 35, retaining the rounded candidate while restoring fast current control produced swings of **2,065 gf** at 40 Hz. Neither the current check nor the bridge range flagged this physically unacceptable grip.

## A current limit cannot police a grasp

The [disturbance tests](../../../revc/force/evidence/supply_step.csv) inject a corrupted current request after the local force rule, or change the available voltage while leaving the controller's voltage estimate unchanged. The 7 A test cap and 8 A converter range challenge this logic. They carry no motor rating. On the 12 V trial with the retuned outer controller and fast current regulation, a 0.6 ms extra command of 11 A saturated the output for four intervals. Peak phase current stayed at 6.06 A. Actual force still rose 119 gf above the requested 4 N and dropped 102 gf below it. The measurement cross-check stayed satisfied.

Treat a matching current measurement as one check. A separate fault path must also limit the permitted corrective action for this contact, including the time spent accelerating the mechanism. Preserve the [earlier command conflict](../COMMAND-FIT.md). The zero-supply stress assumes the controller stays alive and applies the same modeled bridge equations. It omits real undervoltage lockout, controller reset and restart. No test here qualifies unpowered load support.
