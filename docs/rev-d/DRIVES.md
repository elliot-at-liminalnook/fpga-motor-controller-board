# Motor gearing alone does not specify fingertip force

**Draw the last lever before choosing a drive.** A 100:1 reduction at a 35 mm lever provided only 3.35 N in a lossless calculation at the simulated 0.75 A peak. The Revision C candidate uses approximately 7.82 mm of motion per output radian. On a 35 mm finger it needs another conversion. A cable drum at that radius pulling tangentially on a full-length circular sector gives the intended motion locally. The arm and drum dimensions, supported force, cable routing, wear and inertia still require verification.

## Model power and friction separately

Let the drum radius be r, tendon attachment sector radius s, fingertip lever L and total reduction G. One rotor radian takes up r/G meters of cable. That moves the tip by p = rL/(Gs) meters. The ideal force at current I is motor torque divided by p. This preserves power because tip velocity is p times rotor velocity. Halving p doubles ideal force and **quadruples** effective rotor mass J/p². Fast slip response can get worse even as static strength rises.

Revision C defined its 10:1 gear train plus 10:1 cable reduction at an effective final radius of 7.818 mm. A 3.91 mm drum driving a 17.5 mm sector or a 7.82 mm drum driving a 35 mm sector give nearly the same travel per radian. That equivalence holds in an ideal constant-radius path. Cable tension, shaft side load and bending are different. A straight rack driven by a pinion is a further proposal. Its sliding guide, play, tooth interference and print wear need separate allowances. No rated grasp force follows.

### Input evidence and model assumptions

[The model](../../revd/drives.py) uses manufacturer data for 6 V high-power carbon brush (HPCB) gearmotors. These links give published no-load speed and speed, output torque and current near maximum efficiency. All use 0.15 A no-load current. Current and speed vary by unit. Use the actual gear ratios.

| Gearmotor | Reduction | Free rpm | Efficiency-point rpm | kgf cm | A |
|---|---:|---:|---:|---:|---:|
| [3071](https://www.pololu.com/product/3071/specs) | 9.96 | 3300 | 2300 | 0.042 | 0.51 |
| [3072](https://www.pololu.com/product/3072/specs) | 29.86 | 1100 | 840 | 0.10 | 0.43 |
| [3073](https://www.pololu.com/product/3073/specs) | 51.45 | 650 | 490 | 0.16 | 0.42 |
| [3074](https://www.pololu.com/product/3074/specs) | 75.81 | 430 | 330 | 0.25 | 0.43 |
| [3075](https://www.pololu.com/product/3075/specs) | 100.37 | 330 | 260 | 0.33 | 0.44 |
| [3079](https://www.pololu.com/product/3079/specs) | 297.92 | 110 | 85 | 0.74 | 0.42 |

We inherit a nominal 4 Ω winding, 250 µH, rotor inertia 5×10⁻⁹ kg m², 0.375 A thermal reference, 0.75 A search peak and a short excess winding-energy budget from [the earlier work](../rev-c/force/affordable/INTEGRATION.md). These are model parameters. At 6 V the modeled back electromotive force at free speed is 5.4 V. Divide by rotor rad/s to estimate the torque constant in N m/A. For the 3075 this is about 0.00156 N m/A.

The model subtracts sliding resistance and viscous losses at the published running speed. It fits the remaining proportional load loss to the running torque. The [unit checks](../../revd/tests/test_drives.py) reproduce the point to 10 decimal places in N m. This is an arithmetic test on fitted inputs. It does not resolve static breakaway, presliding, gearbox efficiency at very low speed, rotor inertia, brush ripple or heating. Retain the C comparison using stall extrapolation as a separate assumption. A quarter-stall reference is not a thermal rating.

For the first comparison we allow 97% transmission efficiency for a direct drum, 91% for a remote cable, 92% for a rack and 95% for an extra cable reduction. One degree gearbox backlash and additional 30 µm cable seating for the remote and compound paths are sensitivity inputs. A 14-bit rear encoder and a 4 kHz filtered contact path remain assumed. Alternative brushless and lower-cost geared profiles come from the [frozen catalogue](../../revc/force/affordable/team/final/drives.py). Comparisons use a common lateral guide and hold the reference actuator's challenge surfaces fixed.

## A second spring can restore travel without ruining first contact

[The retrofit screen](../../revd/pilot.py) kept the same 128 previously simulated and commissioned units within this new development population (seed 630613111) and replaced only the listed mechanics and nominal feedforward schedule. It is an intervention on a simulated mechanism. It does not prove a builder could replace the spring without retesting. Trials used [the original scoring functions](../rev-c/force/affordable/PROTOCOL.md) on a subset. No retention score is inferred.

| Series element and pad | Gentle touch /128 | ±1 gf /128 | Change strength /128 | Lift /64 | Over 8 mm in the friction event /64 | Rescues / slides |
|---|---:|---:|---:|---:|---:|---:|
| C, 2 N/mm | 128 | 73 | 99 | 64 | 13 | 0/19 |
| 3.8 N/mm | 124 | 94 | 104 | 64 | 1 | 1/19 |
| 6.5 N/mm | 105 | 78 | 89 | 64 | 0 | 2/19 |
| 0.9 N/mm | 128 | 10 | 24 | 3 | 61 | 0/19 |
| Smoothly increasing stiffness | 128 | 80 | 116 | 64 | 0 | 2/18 |
| Second spring | 128 | 78 | 118 | 64 | 0 | 2/19 |
| C plus 3× backing stiffness | 128 | 81 | 106 | 64 | 10 | 0/19 |
| 3.8 N/mm plus 3× backing stiffness | 124 | 98 | 111 | 64 | 0 | 3/19 |

At 6.9 N the simple 2 N/mm spring uses 3.45 mm. A spring of 1.25 N/mm with a parallel 6.5 N/mm element engaging at 0.75 mm uses 0.75 + (6.9 − 0.9375)/7.75 = 1.52 mm. This frees about 1.93 mm of ideal stroke before compliance elsewhere. The smooth alternative uses F = 0.85x + 1.5x² for positive extension x in millimeters. The two-stage feedforward used this approximate curve with initial slope 1.25 N/mm. Every configuration still tripped in at least one friction trial. The [case data](../../revd/evidence/pilot.jsonl.gz) include source energy, overloads, motion and individual force errors.

### A calibration mismatch matters

The C static station compared control settings with a current cap after 200 ms. Its later experiment changed this to 800 ms **after** calibration. Repeating the station selection at 800 ms changed unit 0 of population 702591383 from full load-dependent friction assistance to none. Replaying the original schedule in the D adapter reproduces the original parameter vector exactly. Keep the old and new schedules separate and run the actual deployed settings in future diagnostics.

## Calibrate in the same operating mode as the intended task

[The second screen](../../revd/survey.py) used 64 fresh pairs (seed 230428931), with a separate test station run on every finger. Revision C evaluated friction assistance using a 200 ms delay before limiting hold current, then deployed with 800 ms. Matching the station to 800 ms changed the selected assistance on 10 of 128 fingers. This modest difference belongs in the comparison.

| Experiment | Touch /128 | ±1 gf /128 | Change strength /128 | Lift /64 | Detected rescues / actual slides | Place /64 | Recovery or placement trip /64 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original station |128|67|92|58|0/22|52|1|
| Matched station |128|73|96|58|0/22|52|1|
| Two springs |128|72|118|60|1/22|54|1|
| Single 3,800 N/m spring |127|94|104|60|0/22|45|1|
| Smooth rising rate |128|77|115|60|1/22|49|1|
| Two springs, 6.2 mm 100:1 drum |128|67|114|60|1/22|45|0|
| Two springs, 7.82 mm 100:1 drum |128|67|113|58|1/22|46|6|
| Two springs, remote cable |128|63|114|58|1/22|43|10|
| Two springs, brushless |128|59|118|59|0/23|48|7|

Keep the shorter drum in consideration because it avoided modeled trips here. The trade includes slower take-up and fewer clean placements. The [full set](../../revd/evidence/survey.jsonl.gz) has 17 alternatives, including all negative results. All use the older dispersion model. These subsets omit surprise contact and reference scoring. They cannot establish retained capability. Pair tests impose 55% of initial friction, keeping an unperturbed control. The [extended test rig](../../revd/fixture.cpp) reproduces each field of the original output on pinned reference and candidate examples before changing the recovery policy. Both leave the optional sideways beam input disconnected. A dedicated sensor geometry model is needed to establish cross-axis response.
