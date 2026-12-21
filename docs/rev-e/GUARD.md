# Test for a wrong winding before increasing excitation

**Use short witnesses to remove needless exposure. Keep the independent stop at every level.** First run a check with a quarter of the shortest ordinary diagnostic width, then half, where timing permits. The proposed current screen avoided every numerical trip on four sets of unusually low but constant inductances. It still missed faults when the current sensor lied or the magnetic response collapsed as current rose.

## A quick measurement and a slower wiring check can share a pulse

In the [first study](GUARD-TEST.md) 132 of 132 simulated cases at 10% of nominal inductance hit the current stop on the very first ordinary pulse. Starting with a half-width avoided all 132, but 132 more at 5% still hit it on that shorter first pulse. A quarter-width caught those too. With two extra widths, four samples from the fast path also stopped 39 of 132 ordinary cases, mostly because noise made the three currents appear to disagree.

The [second test](GUARD-CHALLENGE.md) keeps the fast check. At 4 µs after the end of each programmed pulse, start four simultaneous sets of current readings at 1.5 MHz. Flag an unexpectedly large vector. Check that all three currents sum to zero within tolerance and point the expected way using **32** sets from the same pulse. This costs 18.7 µs of additional sampling inside an existing quiet interval.

| Twelve new devices × eleven 12 V motor and stage combinations | Stopped normal before fitting | Proposed within 5%, gap correction | Within 5%, with switch timing | Wrong proposal |
|---|---:|---:|---:|---:|
| 90% excitation, four samples | 57 | 75 | 75 | 0 |
| 90%, 32 for wiring | 2 | 128 | 128 | 0 |
| 65%, four samples | 66 | 65 | 66 | 0 |
| 65%, 32 for wiring | 10 | 118 | 120 | 0 |

The percentage scales the prior **worst-case** current in [the pulse budget](DECAY.md). The largest actual current during the normal winding study was only 54.7% or 39.5% of the external ceiling, respectively. The 32-sample check refused normal GBM cases because the probe was faint. At 65% this part accounts for all ten early warnings and two further refusals. Timing recovered the other two missed MAD proposals. The longest budget was 21.19 s. These are repeated virtual devices, not a population frequency or a qualification test.

## A missed warning can cost the entire remaining margin

| Distorted response, 132 attempts per row | Would trip at 90% without check | Trips after 90% screen | Would trip at 65% without check | Trips after 65% screen |
|---|---:|---:|---:|---:|
| 35% of nominal inductance | 131 | 0 | 0 | 0 |
| 21%, 10% or 5%, each | 132 | 0 | 132 | 0 |
| 21%, silent current sensor | 132 | 0 | 132 | 0 |
| 21%, readings at half scale | 132 | 78 | 132 | 68 |
| Starts at 55%, then rapidly loses inductance | 132 | 43 | 132 | 4 |

All use the 32-sample wiring check. A silent sensor blocks the procedure. A half-scale signal can look reasonable. At 65% all four nonlinear misses involved MAD. Its shortest requested width would leave insufficient switching time so only one extra probe fit. For this challenge the incremental inductance tends to 12% of its initial value, with a knee at 33% of the current ceiling. Ordinary, hot and loaded magnetic states need separate evidence. The screen can let a saturating machine continue without a numerical trip. The [full estimate](DECAY.md) and a separate limit under load are still necessary.

Each width uses one supported, independently reset pulse per direction. The evaluated sequence terminates on the first warning or numerical trip. Within that width, six independent responses are a bank of counterfactuals. The controller never sees a future width, device identifier or computed peak. The recorded maximum at a failed width includes the simulated directions for that width. Only the ordinary group also executes the full independent winding bank, including blinded assessment of refused fits. There is no physical reaction-time model in that bank.

## The independent detector must work even on the first pulse

The early check compares measured vector magnitude with \(2V_\mathrm{max}(t_\mathrm{pulse}+t_\mathrm{release})/(3 L_\mathrm{min})\), plus 1% and two converter counts. This assumes an independently bounded stationary response and known drive timing. It is a consistency test. [The independent calculation](../../reve/evidence/guard-cutoff.csv) instead asks how late a real interrupt could act even under the favorable assumption of a constant, balanced, immobile star winding.

For a largest normal current \(I_n\), one-sided threshold uncertainty \(e\), ceiling \(I_c\) and rising voltage \(2V/3\), the time available between an earliest permitted threshold and the latest allowable removal of voltage is at most
\[
 t=(I_c-I_n-2e)L/(2V/3)
\]
in the zero-resistance limit. Positive resistance and a rising current in this simple circuit reduce the rate. This condition assumes the normal waveform must reach \(I_n\). The [unit check](../../reve/tests/test_precheck.py) also solves the exponential at four nonzero resistances.

- At 12.72 V, M83 with 12 A ceiling and 2% one-sided uncertainty has 462 ns of room if it must allow 90% and the minimum is really 5.445 µH. At 21% of nominal, the budget falls to 177 ns. Reserving 65% instead increases that last number to 912 ns.
- At 5% of nominal the MAD example has only 111 ns even at 65%. The [C timing study](../rev-c/TRIP-PAIR.md) allocated 55 ns for its comparator and 120 ns beyond, before accounting for sensing, filtering, threshold overdrive and interference. That path could not cover this example. A fixed 72 A stop also cannot enforce a 12 A service cap. Treat a separately bounded service source or a passive measurement fixture as necessary whenever the cutoff and lower inductance bound are unresolved.
- Prefer a lower excitation if it supplies enough evidence. Never retry above it automatically. Preserve support, quiet state, physical bounds and manual restart. These equations exclude a rotating rotor, shorted switch, saturation, residual energy, wiring faults and the interval after voltage removal.

The [first 8,712 evaluations](../../reve/evidence/guard-trials.csv.gz) and [next 5,808](../../reve/evidence/guard-all.csv.gz) count repeated policies on shared observations. Refining the integration by four changed no termination step across [44 cases with six policies](../../reve/evidence/guard-refine.csv) or [44 more with two](../../reve/evidence/guard-step.csv). The exact overshoot at the numerical stop is step dependent. No real stop latency follows from it.

[Summary](../../reve/evidence/guard-challenge.csv) · [Initial comparison](../../reve/evidence/guard-screen.csv) · [Offline policy](../../reve/controller/staged.py) · [Challenge harness](../../reve/lab/staged.py) · [Run locally](../../reve/README.md).
