# Blind replication: friction versus milliamperes

Written 2026-12-21 23:08 UTC. Project input: `revb/profiles.json` at `e77d0b55`. No answer files were read.

## Result

Gear and cable friction, not current accuracy, limits torque inferred from motor current on all three joints.
With perfect current, the central **estimate** is an error of 43% (finger), 25% (arm) and 11% (leg) of the stated
load before a friction fit, and about 22%, 13% and 6% after. A 2 mA error is 0.2%, 0.04% and 0.013%.

| Joint (load, current) | Before: low / central / high | After: best / central / worst | 2 mA | 20 mA | 200 mA |
|---|---|---|---|---|---|
| Finger (0.14 N.m, 1 A) | 23 / 60 / 93 mN.m | 2.8 / 31 / 72 mN.m | 0.28 | 2.8 | 28 mN.m |
| Arm (1.6 N.m, 5 A) | 154 / 400 / 1067 | 19 / 206 / 817 | 0.64 | 6.4 | 64 |
| Leg (8.64 N.m, 15 A) | 436 / 960 / 2160 | 53 / 496 / 1655 | 1.15 | 11.5 | 115 |

Low, central and high are scenarios, not a statistical interval.

**When current error matters.** It equals the friction residual when that residual is the "mA" columns above.
It raises the combined error by 10% once the residual falls below 2.18 times that:

| Residual friction, % of stated load | 2 mA | 20 mA | 200 mA |
|---|---|---|---|
| Finger | 0.44% | 4.4% | 44% |
| Arm | 0.087% | 0.87% | 8.7% |
| Leg | 0.029% | 0.29% | 2.9% |

At the median fit quality, raw friction would have to be about twice these values. So 2 mA matters only below
roughly 0.4% residual on the finger and below 0.1% on the others. No recording or paper used here got there.
20 mA can matter on a finger with a very good fit (best case: equal to the residual). 200 mA matters on the
finger in the central case (+35%), and on the arm and leg only if friction is low and well fitted.

## Method

1. *Recordings* (`fit.py`). Output torque is known without a current sensor: a weighted pendulum for the servos
   (gravity plus inertia), rigid-body dynamics for ergoCub. Fit torque = K x current - rotor inertia - friction.
   Friction models: Coulomb (constant) + viscous (grows with speed); then + load-dependent + Stribeck (extra drag
   near rest); then + a pre-sliding memory of direction. Errors are on recordings the fit never saw
   (servos: an unseen arm length; ergoCub: the opposite leg, or alternate recordings).
2. *Transfer* (`joints.py`). Friction level at each joint x measured after/before ratio.

`test_fit.py` plants known friction and noise and requires both back. Hand check: 1 A x 0.02 x 10 x 0.7 = 0.14 N.m;
friction = ideal - delivered = 0.20 - 0.14 = 0.06 N.m.

## What the recordings show (reimplementation on published measurements)

RMS error, % of RMS load torque. "One constant" is the best single N.m/A figure without friction.

| Source | Perfect constant | One constant | Best friction model |
|---|---|---|---|
| XH540 / XM430 / XM540 servo, all motions | 46 / 44 / 69 | 37 / 41 / 47 | 24 / 33 / 26 |
| Same, slow motions only | 50 / 80 / 87 | 34 / 35 / 46 | 16 / 22 / 19 |
| ergoCub hip roll, 160:1, four splits | 38 to 59 | 41 to 55 | 23 to 40 |

- ergoCub hip yaw (100:1, almost no load): the current is nearly all friction, 731 and 752 mA RMS after removing
  an acceleration term; 298 and 265 mA remain after the best fit.
- Published fit, eRob70H50I harmonic drive, 50:1, unloaded, steady speed: Coulomb 298 mA, fit residual 36 mA RMS,
  repeatability 16 mA (5400 mA rated). In-sample, so it is the optimistic end.
- After/before ratio (against the perfect constant): 0.12 published best, 0.52 median, 0.77 worst.
- Fits are far better while moving than near rest, where friction can take any value in a band.

## Friction levels used

| Use | Source |
|---|---|
| Finger low: 14% cable loss (32% at the last joint) | PACT hand, arXiv 2611.05302, section on tendon losses; text read |
| Central, all | the profile's own `eff` (0.7, 0.8, 0.9), a synthetic fixture |
| High: 60% efficiency (finger, arm), 80% (leg) | COMPAct 7.2:1 planetary, 60-80% measured, arXiv 2510.07197, read through a fetch summary |
| Arm and leg low: 0.09 N.m + 4% of load | Katz MIT thesis 2018 (6:1), **secondary**: humanoid.guide; the thesis returned HTTP 405 |
| Leg cross-check: about +-10% static, mainly gears | Cheetah 3, Bledt 2018, via search extract, not opened |

Other after-fit figures: a learned tendon-force model reached 0.61 N RMS, 2.9% of maximum (arXiv 2603.04351).
Accessed 2026-12-21. Data: `data/raw/mechanics` (Dynamixel and lowcost-servo CC BY 4.0, harmonic drive CC BY 4.0;
no licence file was present beside the ergoCub files). No data is copied here.

## Not settled

- No output-torque recording of an 8:1 or 10:1 joint was found. ergoCub is 100:1 to 160:1 (encoder slope) and the
  servo ratios were not checked, so
  these recordings supply the *ratio* of improvement, not the friction level. That ratio may differ for low-ratio gears.
- Shifting the servo current by -20 to +60 ms (`fit.servo(lag)`, 5 ms steps) did not materially lower the residuals.
- One unit per servo type, two legs of one robot. Repeats are not independent units.
- "Truth" is modelled, not measured: pendulum position offsets and ergoCub's mass model are inside every residual.
  Servo current is the servo's own register, not a perfect meter. Both make friction look worse.
- K is poorly determined for XM430 (2.1 or 3.2 N.m/A depending on motions), so prefer its "one constant" column.
- The best model per source was picked on the test recordings, and the Stribeck speed grid was capped after a first run
  gave cancelling coefficients. No separate confirmation set was kept. This slightly flatters the fits.
- Friction and current errors are combined as independent. A constant current offset does not average out.
- Only torque *accuracy at the output* is covered. Smoothness, noise, contact detection from *changes* in current,
  current-loop stability, temperature, wear and cogging are not.
- At light load the fixed part dominates. Katz's 0.09 N.m alone equals 281 mA on the arm and 156 mA on the leg.

## Reproduce (each under 10 s)

    L=../../bin/light
    $L python3 -I test_fit.py
    $L python3 -I fit.py servo; $L python3 -I fit.py servo_slow; $L python3 -I fit.py ergocub
    $L python3 -I joints.py

`safeload.py` opens the untrusted ergoCub pickles and refuses anything but plain numpy arrays.
