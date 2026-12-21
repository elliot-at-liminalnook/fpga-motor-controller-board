# The unobserved voltage error determines the smaller margin

**Keep the two disturbance tests separate.** On M83 at rest the [previous predictor](FORECAST.md) gave 63.71° of phase margin for a voltage change that the controller remembers, but only **20.88°** for a change downstream. The provisional minimum is 45°. The change of measurement point matters even in an ideal linear motor. Tuning a separate gain for each winding axis and limiting how much the predictor can amplify an error provided nine new stationary candidates. The [moving tests](MOVING-GAIN-TEST.md) and independent protection still have to constrain that list.

## One missing signal changes the answer

Phase margin measures how far the feedback angle is from reinforcing an error when it returns at the same amplitude. A limited margin can make extra delay dangerous. The controller uses two kinds of feedback. The usual current regulator compares desired and observed current. A second path estimates speed from the difference between applied voltage and the electrical drops inferred from current. An error in the stored voltage therefore has a different effect from an unknown extra voltage in the motor.

Write \(C\) for the current regulator, \(P\) for measured amperes per normalized volt, \(H\) for the triangular voltage memory and \(D\) for the estimated resistive and inductive voltage per normalized volt. Let \(F\) be the speed correction filter. We normalize voltage by the axis inductance divided by the 50 µs interval. A change in drive affects both current and voltage memory. The controller produces a corrective signal with a negative sign on current error. Two return ratios follow.

\[
 L_{\rm issue}=CP-(H-D)F,\qquad
 L_{\rm stage}=\frac{CP+DF}{1-HF}.
\]

A changed command enters before the memory. An unknown bridge disturbance enters afterward. Both closed systems have the same characteristic expression \(1+CP-(H-D)F\). A feedback margin depends on the location of the disturbance. For M83 the second path has two unity crossings at 2,163 and 8,872 Hz. Its phase margins are 20.88° and 72.24°. Keep both and grade the weaker one.

The [gain screen](GAIN-TEST.md) keeps every crossing through 10 kHz. Report the absolute shortest distance in angle to −1 at unit gain. Independently check the discrete system poles, which must all shrink in time. Quantify the largest complementary sensitivity \(|L/(1+L)|\) over frequency. At unity gain this is \(1/(2\sin(\phi/2))\), where \(\phi\) is the phase margin. A value ≤1.27 throughout the sampled band can exclude small angular margins **at those samples**. As [Seiler, Packard and Gahinet explain on p. 5](https://arxiv.org/pdf/2003.04771), classical single-parameter margins miss changes of magnitude and phase together. These scalar screens cannot clear a coupled rotating drive.

## Tuning each axis rescues a motor the shared gain missed

A stationary winding under held voltage keeps a fraction \(a=\exp(-RT/L)\) of its initial current after time \(T\). With the integral action updated before computing voltage, choose the proportional gain so the controller zero matches this pole for the nominal winding. Let \(f_c\) be the tuning scale. Set \(k_i=2\pi f_c R T\) per update and \(k_p=k_i/(\exp(RT/L)-1)\). The first prototype used the smaller of both inductances. MAD's assumed 6.08 µH and 19.2 µH differ more than threefold. Its torque-axis bandwidth rose from 853 Hz to 1,648 Hz and the overshoot fell from 20.9% to 0.09% with separate 925 Hz gains and no voltage speed correction. [The MAD winding is a modeling hypothesis](MOTORS.md).

The [fit](../../reve/lab/return_limits.py) uses a second method for the same comparison. It minimizes prediction error and noise while adding a linear constraint for each newly found violation of a sampled complementary-sensitivity bound. It keeps a positive real projection of the closed denominator relative to the plain regulator. It uses representative windings with nominally different ratios of resistance to inductance. The 16-sample `light` fit stopped with an optimizer error. Do not treat that as proof of impossibility.

## Quantify the trade before trying motion

These are 256 corner comparisons per method. Each of eight machines uses two winding coordinates, two inductance ratios, two resistances, two gain errors and two observation delays. Inductance is 72% or 125% of the nominal value. The extra 5 mΩ stays fixed. All 16 nominal coordinates also passed for the new methods below.

| Controller | Corner passes | Least margin at issue / stage | Least bandwidth | Largest overshoot | Further passes at 52% or 140% inductance / 64 |
|---|---:|---:|---:|---:|---:|
| Original speed forecast | 116 | 37.4° / 13.6° | 788 Hz | 21.8% | 20 |
| Original gains without forecast | 209 | 42.9° / 42.9° | 704 Hz | 29.4% | 38 |
| Separate axes, encoder speed | 256 | 58.9° / 58.9° | 1,038 Hz | 10.4% | 39 |
| 25% electrical speed and 75% encoder, 925 Hz tuning | 256 | 58.9° / 57.0° | 1,038 Hz | 10.4% | 53 |
| 16-sample mixed forecast | 256 | 54.1° / 48.5° | 1,184 Hz | 11.6% | 39 |
| 24-sample main forecast | 256 | 54.7° / 49.4° | 1,184 Hz | 11.6% | 39 |
| 24-sample rapid forecast | 256 | 53.7° / 47.1° | 1,289 Hz | 14.1% | 38 |

Eight of nine eligible settings also passed the disconnected voltage memory growth screen. The ninth, `soft`, has a pole at 1.00296 in that separate equation. Even a pole exactly at one retains an initial error indefinitely. Require independent stop protection and fresh state at restart. The disconnected-memory diagnostic alone cannot predict the response to a failed current sensor.

The [second calculation](../../reve/tests/test_return_limits.py) accumulates current over two physical intervals before each read, steps the digital history and checks its frequency response against the formula. It caught a one-tick phase error in reporting end current using its initial timestamp. We corrected that time label. A separate [refinement](../../reve/evidence/returns-refine.csv) repeats all nominal and close decisions on a 0.8 Hz grid instead of 4 Hz plus extra points near zero. No grades changed in 255 rows. Maximum changes were below 0.00009° and 0.005 Hz. The time and frequency models share the current path and pulse-memory assumptions.

[Input profiles](../../reve/evidence/returns.json) · [All results](../../reve/evidence/returns-cases.csv.gz) · [Summary](../../reve/evidence/returns-checks.csv) · [Nonlinear experiment](../../reve/lab/excitation.py).
