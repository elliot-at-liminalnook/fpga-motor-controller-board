# A quiet supply can hide alternating motor current

**Use the passive model for bulk energy. Require a separate current and voltage settling check before trusting the next reading.** At a D5065 turnoff, the supply prediction differed from the circuit calculations by less than 2 mV. The model without pole capacitance reported zero current after about 6.2 µs. The circuit still carried oscillating current after 100 µs. A single threshold crossing cannot confirm the motor is electrically quiet.

[The originating shutdown](WITHDRAWAL.md) · [23 matched circuit cases](../../reve/evidence/shutdown-spice.csv) · [frequency and damping](../../reve/evidence/ring-summary.csv) · [sampled traces](../../reve/evidence/ring-traces.csv.gz)

## Check the missing path on each lead

We started both solvers with the actual simulated pole voltage, phase currents, speed and angle 0.5 µs after the digital vote. A series winding, the physical phase voltage from the moving magnets and two one-way paths per lead connect to a floating star. Split the terminal model's effective pair capacitance equally between the two supplies. Use linear capacitance here. Assume no lead inductance beyond the winding, instantaneous drive removal and fixed speed. All solved cases start with fully driven poles.

The [comparison](../../reve/lab/open_spice.py) covers five equal-inductance models, three faults and eight additional step-size and capacitance cases. [ngspice](https://ngspice.sourceforge.io/) and [Xyce](https://xyce.sandia.gov/) differed by at most 0.55 mV on peak rail voltage. The passive calculation missed by at most 1.05 mV. Both passed the specified peak feed comparison in 23/23. No equal-inductance substitute was inserted for the other three motors. [Package identities and individual deck hashes](../../reve/evidence/shutdown_spice.json) follow the existing verified offline C runners.

## Separate ringing from sustained torque

When all clamps release and no other path is present, differences between leads obey a simple circuit equation. For current i, resistance R, inductance L, per-lead capacitance C and magnet voltage e, solve L i″ + R i′ + i/C = −e′. Use measured solver states at the start of this interval, include each non-common magnet harmonic and independently predict the damped oscillation. This comparison tests the rest of the trace. It cannot independently confirm the initial clamp transition.

| Frozen current with the D5065 | Frequency in ngspice | From L, R and C | Peak torque magnitude | Signed mean over unclamped window |
|---|---:|---:|---:|---:|
| 1.060 nF | 1,222.23 kHz | 1,222.37 kHz | 3.34 mN·m | 0.009 mN·m |
| 4.238 nF | 611.11 kHz | 611.19 kHz | 7.80 mN·m | 0.017 mN·m |
| 16.953 nF | 305.58 kHz | 305.59 kHz | 14.24 mN·m | 0.006 mN·m |

Four times the capacitance halves the frequency. At 4.238 nF the 5 ns maximum-step solution measured 60 cycles in a 101.02 µs window. Xyce gave 611.11 kHz. The analytic and ngspice waveforms differed by 5.18 mA root mean square using the largest lead difference per sample. The 20 ns case differed by 19.9 mA. Across 16 [additional runs](../../reve/lab/ringing.py) the largest frequency error was 0.048%. The BotWheel model rang near 70.71 kHz. A digital sampler near a multiple or submultiple could report a misleading low-frequency signal.

In the fourfold stress test ngspice reported 0.400 A and Xyce 0.397 A at 31 µs. This is a point on a wave. It can change sharply with sampling time. No constant torque or actual motor current measurement follows from that number.

## Measure impedance over frequency before selecting damping

Ruiz-Sarrio and colleagues [reported a differential resonance around 570 kHz](https://zenodo.org/records/7077461) on a different 4.7 kW permanent-magnet machine, with errors in predicted damping. Vanthuyne and colleagues [compared eight induction machines](https://backoffice.biblio.ugent.be/download/01GPDG4R2RFCJY4G4M90WKQ3XA/01GPDGGQ6M9HQC13ZW5EGFK36J) and observed appreciable high-frequency variation. Their data justify testing individual machines. They do not validate the D5065 values. See [page locations](../../reve/reference/impedance.tsv) and [source hashes](../../reve/evidence/impedance-sources.json).

The simulated 44 mΩ and 16 µH predict 727 µs amplitude decay. Multiplying resistance by ten or one hundred in a sensitivity test changes that time by the same factors inversely. Half the inductance moves the oscillation near 864 kHz. A real winding, cable, switches and sensors have frequency-dependent losses, capacitance and resonances. Treat all torque derived at these frequencies as a proxy. Before specifying a wait time or damping part, measure the installed impedance, pole waveforms and post-cut sensor recovery under separate authorization.
