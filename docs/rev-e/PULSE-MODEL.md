# Two independent winding models agree where their assumptions match

**The pulse comparison needs a different numerical step during strong excitation.** A step chosen only from the ratio of inductance to resistance missed one predicted sensor reading by 88.34 mA on a nonlinear N34 example. A step limited by the rate of entering saturation reduced the worst discrepancy to 0.032 mA across seven examples. We retained the failed mesh. These are integration checks on synthetic electrical models.

## Compare conservation and separate solutions

- [The new calculation](../../reve/lab/coil.hpp) integrates current in the moving magnetic frame with a fourth-order Runge–Kutta step. Three independent phase resistances act back in the stationary frame. It computes input work from all three pole voltages and currents, Ohmic heat from squared currents, shaft power from torque and speed, and magnetic energy from the constitutive law. The ledger describes the motor and series path. Driver and pole charging losses are outside that ledger.
- [One check](../../reve/tests/coil_unit.cpp) generates 160 imposed-speed jobs with a total of 2,240 intervals at 0 or 35 V on each of three poles. It compares linear, equal-inductance machines to [the earlier analytic stationary-frame solution](DYNAMOMETER.md). Largest discrepancies were 4.64 × 10⁻¹² A and 1.74 × 10⁻¹⁴ J. A separate exact filter calculation agreed to 6.77 µA. A nonlinear variant with unequal resistances closed its energy ledger within 3.64 × 10⁻¹³ J.
- [Another check](../../reve/tests/decay_baseline.cpp) uses the [Revision C star and pole-charge model](../../revc/plant/motor.hpp). It solves for the common neutral in three phase coordinates. Both models use an immobile rotor, linear magnetic response, sharp switch-on and constant output capacitance. Put all series resistance in the winding term here to match the free interval. Repeat six gate combinations and two pulse lengths on seven cases. Compare at 64 times per pulse. The biggest difference was 3.39 µA at nominal resolution and 0.625 µA with a fourfold finer E calculation.
- For the nonlinear check, use separate directional inductances where available, a 3 A saturation scale, 55% limiting incremental inductance, nonlinear charge, 15 ns rise, 0.15 rad/s shaft speed and unequal resistance. Compare base and doubled resolution to an eightfold refinement. Across the 84 pulses, worst current disagreement was 2.67 µA on the original working resolution. Worst sensor disagreements were 31.56 and 8.34 µA. Energy closed to 7.22 × 10⁻¹² J. This verifies numerical consistency under one constitutive assumption. No real motor measurements validate the assumed saturation or switching shapes.

## Represent anisotropy and saturation separately

For each rotor-axis current \(i\), let \(x=i/I_k\), \(r=\sqrt{1+x^2}\), and \(f\) the remaining fraction of differential inductance far into saturation. With small-signal inductance \(L_0\) use

\[
 \lambda(i)=L_0 i[f+(1-f)/r],\quad
 L(i)=L_0[f+(1-f)/r^3],\quad
 W(i)=L_0[f i^2/2+(1-f)I_k^2(1-1/r)].
\]

Differentiating magnetic energy with respect to current gives \(i L(i)\). Combine both axes with a factor of 1.5 for the phase-amplitude convention. Add the permanent magnet flux along the direct axis. The q axis points along positive back voltage. The second coordinate is negative direct current. Include magnetic orientation in voltage and torque. This model omits cross-saturation, iron losses, remanence, cogging, harmonics and frequency-dependent winding resistance.

During strong excitation, bound each integration step by 3% of the time it would take the applied voltage vector to change current by \(I_k\) at minimum inductance. Also limit the step by the fastest electrical decay. Use smaller steps near commutation. [The original and revised errors](../../reve/evidence/pulse-model.csv) show why ordinary agreement on a linear motor could have missed this problem.

## Keep the switching approximation explicit

[The excitation fixture](../../reve/lab/pulse_fixture.cpp) starts from still, zero-current conditions, delays the requested rise and ramps each selected pole. A free pole starts from the positive rail at turn-off. Measured current removes capacitor charge until a clamp or the low switch takes over. Normalize voltage as \(z=V_{pole}/V_{bus}\). Between rails the normalized charge is

\[
 Q(z)=z+c[4(z-1/2)^3-(z-1/2)].
\]

This gives more capacitance near both rails, preserves integrated charge, and reduces to constant capacitance at zero curvature. Extend with endpoint slopes up to the reverse-conduction limits. Use a half-nanosecond maximum step in the free interval at base resolution. Solve the lead and two filter poles for piecewise linear current between integration steps.

No simulation of driver startup, switch overvoltage, ringing, phase sensing impedance, common voltage rejection, leakage paths, bootstrap droop or shutdown delay is included. A numerical stop is an idealized end of observation. Apply the [switching and support holds](../../VERIFICATION.md) independently.

[Inputs and compiler](../../reve/evidence/pulse-model.json) · [Program](../../reve/lab/pulse.py) · [Next comparison](DECAY-TEST.md).
