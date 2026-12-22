# A third observation removes the need to measure the lever

**Slide one mass along a straight line and use gravity as a second reference.** In the reduced simulation all 60 good examples passed with individual position errors up to ±8 mm. With the same placement uncertainty all 60 wrong scales raised alarms. An angular error of just 3.44° seriously biased the result. [Mirroring the motion](MIRROR.md) tests a fix.

[Plan](PARABOLA-TEST.md) · [Physical scenarios](../../reve/lab/parabola.py) · [Fit](../../reve/controller/gravity.py) · [Outcomes](../../reve/evidence/gravity-scores.csv)

## Gravity changes sign and inertia stays positive

A 200 g mass 55 mm from the pivot contributes 0.000605 kg m² of inertia. It also contributes up to 0.108 N m of torque under gravity. Move it to the opposite side. Inertia stays the same. The gravitational torque reverses. This extra observation can distinguish a wrong lever length from a wrong torque scale.

With a horizontal shaft, let r be the unknown signed distance from the axis. Fit apparent inertia J and the coefficient G multiplying the sine of the shaft angle, plus viscous and sliding friction at each setting. If every torque reading is scaled by k, the observations have the form

```text
J = J₀ + k m r²
G = G₀ + k m g r
```

The fixture and motor contribute the fixed terms J₀ and G₀. Eliminate r. A plot of J against G is a parabola. Compute the slope from observation 1 to 2 and from 2 to 3. Subtract the first slope from the second and divide by G₃−G₁. That curvature coefficient is 1/(k m g²). The estimator never sees the true radii. It still needs a known moving mass m, a vertical plane of movement, stable timestamps and no other changing inertia.

The [two-position experiment](DYNAMICS.md) uses a balanced moving pair. This one intentionally produces imbalance. A conceptual captive slider occupies three positions near −55, 0 and +55 mm, with physical support assumed including at the upper, unstable position. The same motion at each setting gives 2.4 s of simulated records. It excludes changing stations and verifying the fixture.

## A missing angle matters more than a millimeter

Among [three candidate fits](../../reve/evidence/gravity-choices.csv), omitting an independent constant offset performed best on selection. Keep 20 fresh assemblies per motor across three motors and 19 conditions. Ordinary 95th percentile absolute relative scale error was 1.87%. A 2.7 mm position error paired with a 9% low sensor now triggered 60 alarms in 60 cases, reversing the previous failure. A 70% friction increase at the third position caused no false alarms. A 1 mm differential eccentricity between the weight and inertia descriptions caused three.

A 0.06 rad angular offset instead produced a median **39.3%** error. The forward-only motion confuses a fixed torque with the gravity term. The reduced model represents the small offset by an added constant plus a scaled sine. Replacing the nominal mass with one 10% heavier biased the result by about 10%. A 20° shaft inclination reduced the apparent scale by about 11.6%. Changing the reported sample interval by 4% shifted the result by about 7.5%. Narrow spacing and load contact gave 60 unresolved checks apiece. Gain drifting by five points per setting escaped **5 of 60** times. These counterexamples rule out using the fixture alone for protection or calibration approval.
