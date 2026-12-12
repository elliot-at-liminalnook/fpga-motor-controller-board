# Interrupt motor drive when a supply leaves its window

**Review hold.** Stopping the gate commands cannot disconnect a failed
regulator. Fast faults, broken common wiring, startup order and energy
during a regulator short still need verification. This design takes no
credit for powered holding after drive is interrupted.

A fault in any supply should cut both motors, even with the FPGA still
requesting torque. Each supply has two comparisons. The six open-drain
outputs share RAIL_RAW with the 3.3 V regulator's power-good output
through 2.2 kΩ. A Schmitt buffer turns this slow edge into RAIL_OK.
RUN has its own path so a short at power-good cannot directly assert RUN.

- STOP_OK requires RUN and a live watchdog.
- SYS_OK requires both STOP_OK and RAIL_OK. The FPGA sees SYS_OK.
- Each channel requires SYS_OK and its own healthy trip latch for both
  driver enable and all six switching commands. Prove inhibition at
  the driver pins with the module installed and removed.
- These are level gates. A brief interruption can disappear before
  firmware notices it. Verify the minimum pulse captured, the restart
  lockout and any driver reset before authorizing operation.

## What the electrical model establishes

Run `python3 sim/27_rail_interlock/run.py` from the project root.
It reads the gate and divider connections, tries 768 combinations, removes
parts, shorts nets and compares an independent nodal solution with the
divider formula. Each rail uses 2,048 threshold and component combinations.
The table gives **trip** ranges in volts. Recovery uses the other side of
the comparator's hysteresis. Individual bounds include rounding.

| Supply | Low trip | High trip | Highest trip with one middle resistor open |
|---|---:|---:|---:|
| 3.3 V | 2.963–3.104 | 3.498–3.618 | 3.680 |
| 5 V | 4.461–4.676 | 5.250–5.431 | 5.492 |
| 12 V | 10.620–11.139 | 13.150–13.613 | 13.698 |

For example, the 5 V ladder has 61 kΩ above the low-voltage input,
750 Ω between inputs and 5 kΩ to ground. The nominal high trip is
0.400 × 66.75 / 5 = 5.34 V. A single middle open leaves 1.5 kΩ
between inputs. The worst static result sits only 8 mV below the 5.5 V
screen. Treat that fault as unresolved. A common open in both middle
paths can blind both comparators and expose the upper input to 12 V.
Route and inspect each branch including the returns.

Assume 0.1% initial resistor tolerance and 25 ppm/K across a 100 K
excursion. Verify ordered parts, solder shift and ageing separately.
The 5 V supply powers all three monitors. Their specified operation
depends on that supply remaining within 1.8–18 V. The buffer and logic
depend on 3.3 V. Sharing supplies and ground limits independence.
See the [source log](../datasheet-log.md) for electrical limits.
The normal 5 V ladder draws 75 µA. Its 0.1 mA budget includes rounding.
The 12 V and 3.3 V ladders each draw under 0.1 mA in normal operation.

## Before connecting a load

1. Use a current-limited fixture without motors. Isolate the feedback
   supply under test before injecting a sense signal. Check rising and
   falling thresholds, chatter, all power orders and slow ramps.
2. Capture RUN, RAIL_RAW, RAIL_OK, SYS_OK, driver enable, PWM and gates.
   Check a held request through each fault, stop wire loss, watchdog
   timeout, restart, failed self-test and a short power-good pulse.
   Test a local trip with the other channel switching on the fixture.
3. Characterize monitor delays, rail slew and maximum voltage at each
   load. As an illustration, even 18 µs at 1 V/ms adds 18 mV. The
   datasheet delay is typical. No maximum response time is established.
4. Qualify a separate upstream cutoff and energy limits for regulator
   shorts before applying pack energy. Verify shutdown when 5 V or
   ground is lost. Measure mechanical holding independently.

## Supply model with biased capacitors

**Hold on regulator validation.** The two checks on the typical curves
completed within the model's comparison limits. The low-capacitance runs
failed at both time steps. This is a discrepancy between a switching
model and hand estimates. It does not demonstrate a trip in hardware.
The 12.39 V mean remains below the 13.150 V earliest static high trip.
Fast ripple, stability and transient overshoot still need verification.

Run `python3 sim/17_supplies/run.py --bias typical --out out/typical`
and repeat with `--bias low`. Add `--refine` and use new output folders
for the second pass. Each folder contains the decks, cycle measurements
and plot. The default regression uses printed capacitances. The
supplemental cases use fixed values derived from the curves listed
in [run.py](../../sim/17_supplies/run.py). For the low case scale by
0.90 and 0.85 for initial tolerance and temperature and assign no
capacitance to the uncertain 10 µF Murata input. The resulting totals
on 12 / 5 / 3.3 V are 27.9 / 48.6 / 16.7 µF typical and 19.5 / 37.2 /
12.8 µF low. Verify production distributions and ageing.

Both encoder supplies are loaded to the assumed short-circuit limits.
Use the final 0.5 ms window at 50.4 V input. The 5 V ripple column
uses the comparison in lesson 17. See the cycle tables for individual
periods and widths.

| Case | Internal step ceiling | Mean 12 V | 12 V ripple | 5 V coil ripple | 5 V ripple | Failed comparisons |
|---|---:|---:|---:|---:|---:|---:|
| Typical | 10 ns | 12.31 V | 69 mV | 874 mA | 6.0 mV | 0 |
| Typical refined | 5 ns | 12.31 V | 66 mV | 876 mA | 5.6 mV | 0 |
| Low | 7.5 ns | 12.39 V | 136 mV | 1,052 mA | 13.2 mV | 4 |
| Low refined | 3.75 ns | 12.39 V | 111 mV | 1,064 mA | 12.7 mV | 3 |

Hand estimates for the low case give 12.20 V, 877 mA and 8.5 mV.
The 12 V ripple check changes verdict under refinement. Treat its value
as unresolved. The other three misses persist. Look at alternating
pulse widths on the 5 V switch and interaction with the upstream
constant-on-time regulator. [TI's diagram on p17](https://www.ti.com/lit/ds/symlink/tps62933.pdf)
includes slope compensation. Its contribution is absent from the
original behavioral model. Use `--probe` with `--bias low` for the
chain-only comparisons. The 0.2 and 0.4 A/µs ramps and extra 22 µF
capacitors are hypothetical. No PCB or BOM change follows from a
probe alone.

Earlier time steps and ideal zero-current transitions caused numerical
aborts. For the bias studies, approximate detection at −0.45 mA with
memory, 1 ns filtering and reset by the next high command. Keep the
original detector for the printed-value control. Quantify regulator
conduction using the squared inductor waveform and estimated resistance
of each switching path. The older input-minus-output result is printed
alongside it because sampling by switch command can miss the current
at commutation. Neither is a total loss measurement. Confirm behavior
with component models and measurements at the actual load and temperature.

### Low-capacitance sensitivity — HOLD

In the review archive `studies/probes/summary.csv` records 28 attempts.
Run from the repository root with a separate output directory for each.
For example, to isolate the loaded chain on the smaller time step use

```sh
python3 sim/17_supplies/run.py --bias low --probe extra5 --steady --refine --out /tmp/rail-extra5-fine
```

Omit `--steady` to simulate startup as well. Omit `--refine` for the
base step. The two warm columns below report the last half millisecond
of a 1.5 ms loaded start. Width change is the median absolute difference
between consecutive high intervals on the 5 V converter. Ripple is
peak-to-peak in that final window.

| Probe | Startup ripple mV, base / fine | Warm ripple mV, base / fine | Fine warm width change ns | Fine warm coil swing mA |
|---|---:|---:|---:|---:|
| base | 13.19 / 12.66 | 13.34 / 12.79 | 440 | 1057 |
| slope20 | 6.96 / abort | 7.02 / 6.58 | 10 | 877 |
| slope40 | abort / abort | 6.96 / 6.57 | 10 | 876 |
| extra12 | 14.39 / 13.98 | 14.61 / 14.18 | 540 | 1093 |
| extra5 | 5.35 / abort | 5.55 / 5.04 | 10 | 877 |
| both | 5.47 / 5.07 | 5.40 / 5.05 | 10 | 875 |
| both20 | 5.12 / 4.87 | 5.16 / 4.90 | 10 | 873 |

The extra part is one more nominal 22 µF CC1210KKX7R8BB226 per
selected output. Applied effective capacitance rises from 19.46 to
27.20 µF on 12 V or 37.19 to 52.34 µF on 5 V. Additional 12 V
capacitance alone made the pattern worse. The 5 V change alone
deserves comparison if measurements confirm alternating widths.
Both parts together passed the numerical run at both time steps.
Four startup runs hit a time-step failure. Leave them unresolved.

The two artificial current ramps are 0.2 and 0.4 A/µs. Both20 combines
the added parts with the smaller ramp. The internal slope and loop
response of the regulator are unverified. A ramp alone substantially
changes the predicted result. Compare with measured switch timing,
effective capacitance and rail noise before changing the board. No
capacitance change or ramp setting has been made in manufacturing data.
