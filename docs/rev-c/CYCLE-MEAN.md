# Two current readings can recover a full cycle under known conditions

**Keep the correction as a diagnostic until the sensor timing is known.** A 15 kHz example now reports +27.5 mA instead of −27.1 mA using the same ideal winding. That agrees with the actual average in the model. A wrong inductance or a late sample can still give the wrong direction. Use a separate fast current cutoff.

## Correct the measurement before correcting the motor

In the [rotating test](WINDING-CYCLE.md) a 50 mA request at 12 rad/s, 37.8 V and 12 to 1 produced a positive but smaller mean. Consider taking one current reading at the start of every switching cycle. The next reading closes the previous interval and starts the following one. The [estimator](../../revc/cycle_mean.py) accounts for how long voltage reached each phase between the two samples.

It uses the **actual** pulse widths, resistance including the conductors, winding inductance, supply, rotor angle and rotation during the interval. It does not need a torque command or magnet strength. This estimates a past interval. Any controller using it must account for that delay. A nominal compare register alone cannot establish which pulse reached a motor.

| Input error in the 15 kHz example | Nominal 16 µH | Reduced 8.8 µH |
|---|---:|---:|
| Simulated current from integrating the trace | +27.50 mA | +25.47 mA |
| Initial reading averaged over rotation | −27.06 mA | −154.83 mA |
| Correct inputs | +27.50 mA | +25.47 mA |
| Resistance estimate 20% too low | +16.58 mA | −10.55 mA |
| Inductance estimate 10% too high | +18.03 mA | −5.80 mA |
| Both samples 24 ns late with no compensation | +15.98 mA | +4.55 mA |
| Several errors combined | +4.62 mA | −44.19 mA |

The known 24 ns offset can be included in the integral when both samples remain inside the quiet interval. The [sensor comparison](INLINE.md) includes real response mechanisms that a constant offset cannot represent. The air gap, current, temperature and speed can change the motor parameters.

## Faster switching helps with parameter errors

Each cell counts missed mean errors out of 32 small-command examples. Use 0 and 50 mA, two transmissions, two inductances and four speeds. Keep the [proposed limit](TRIALS.md) of 20 mA plus 0.5% of the requested current. Score the measurement against the simulated current. Delivery of the command is a separate test.

| Error applied | 15 kHz | 24 kHz | 30 kHz | 60 kHz |
|---|---:|---:|---:|---:|
| Inductance 10% high | 12 | 0 | 0 | 0 |
| Sampling 24 ns late | 10 | 10 | 10 | 10 |
| Several errors combined | 20 | 11 | 8 | 0 |
| Largest absolute mean error, combined | 92.4 mA | 42.2 mA | 31.1 mA | 17.4 mA |

The combined case uses 20% low resistance, 10% high inductance, 2% low voltage, 5% high speed, a late reading of one 168 MHz tick, width rounding to one tick and converter steps of 48.83 mA. The 60 kHz case uses the regional harness. The other rates use the purchased-drive harness. All four use the same new estimator. These counts have no probability interpretation and do not describe stock firmware. A single cycle's error vector reached 47.5 mA even in the combined 60 kHz run.

## Reproduce the integral without the pulse history

The derivation assumes balanced sinusoidal phases, fixed resistance and inductance, constant speed over one period, and centered ideal pulses. Write the current in the rotating frame as a complex number with real part q and imaginary part −d. The q component produces torque. The d component is along the magnetic field. Let the electrical angle advance by b radians per period, a = R/(L f) and z = a + j b. Here f is the switching rate and j is the imaginary unit.

Subtract the current driven by the rectangular supply pulses. The remaining rotating current has a constant forcing term from the magnets. It therefore has the form `A + B exp(−z t)` for time t normalized to one cycle. Its average is the starting value plus the endpoint difference times `g = 1/(1−exp(−z)) − 1/z`.

Apply that same weight to the observed endpoints. Add the integral of the pulse response minus g times its final value. For a leg with fractional width D and a known read offset h in periods, that additive term before rotation is

```text
        V       ⎛ D sinc(b D / 2)    sinh(a D / 2) exp(−z h) ⎞
       ───  ×   ⎜ ─────────────── − ──────────────────────── ⎟
       L f      ⎝        z                a sinh(z / 2)      ⎠
```

Use `sinc(x) = sin(x)/x` with value one at zero. Project each leg at the cycle's nominal middle angle and add the three contributions with scale 2/3. The common voltage disappears in this projection. Even a changing initial current cancels correctly. Asymmetric switching, nonlinear inductance or an unknown applied voltage can break this identity.

Run `python3 -B -m revc.cycle_mean`. The [4,608 observations](../../revc/evidence/cycle-mean-observations.csv) include 243 angular samples each. The [summary](../../revc/evidence/cycle-mean-sweep.csv) reports individual errors as well as means. With exact inputs the method agreed within 0.0001 mA with direct integration across the seven pulse intervals. A fourth-order polynomial approximation stayed within 0.023 mA across the tested rates. This is mathematical agreement under shared machine assumptions.

An [independent integration test](../../revc/test/test_cycle_mean.py) solves the three phase equations with changing widths and arbitrary initial current over four consecutive cycles. It does not use a repeating angular solution. The tests also preserve incorrect width polarity, out-of-window samples and the reversal under wrong inductance. See the [input record](../../revc/evidence/cycle-mean.json). No commercial or custom embedded controller uses this estimate in these trials.
