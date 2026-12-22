# A motor can agree with its own wiring mistake

**Offer setup as an offline review with independent checks.** In 96 fresh ordinary simulations this produced 84 useful motor profiles. The original current range refused all 12 low-current gimbals. Separate readings exposed every tested single-path fault, yet six kinds of shared mistake each fooled 84 reviews. The controller must keep power inhibited when it cannot independently establish direction, wiring, scale, restraint or protection.

[Method](INTAKE-TEST.md) · [31 cases per machine](../../reve/evidence/intake-trials.csv.gz) · [Counts](../../reve/evidence/intake-scores.csv) · [Code](../../reve/controller/intake.py)

## What a builder would learn

**A profile describes the connected system.** Replacing an encoder, power stage, cable or motor invalidates the combination. The input names all four indirectly through one required assembly identifier. The labels check bookkeeping only. A higher-level service must authenticate them, check time and bind them to physical connections.

1. **Check the application first.** The host requires a three-terminal permanent magnet motor, supported test equipment, a separate stop, an independently reviewed voltage, current, time, energy, travel and reaction budget and a lower bound on inductance. The experiment supplies these as assumptions for each [catalog model](MOTORS.md), including a floor of 55% of its smaller nominal inductance. A motor with no supported bounds cannot enter this procedure.
2. **Check the magnets separately from the windings.** [Six marked passive turns](COAST.md) at ±5, ±13 and ±9 rad/s, sampled at 4 kHz, establish the pole count, direction, phase offset and voltage constant. The last pair tests the fit. Compare two additional turns at ±7 rad/s. Use two independently connected voltages U−V and V−W at 1 kHz and the same encoder. The magnitude and phase must agree to within 4% and 4 electrical degrees. The [independent direction check](DISC.md) based on the physical marks remains necessary.
3. **Check standstill before any pulse.** The [passive recording](QUIET.md) can veto a visibly moving assembly. Its last sample cannot guarantee future standstill. Physical restraint and a separate, fast cutoff remain essential.
4. **Assess the restrained records.** A [staged pulse model](GUARD.md) uses a nominal 12 V supply, four or five preliminary widths and 32 early readings per observation. The controller checks sequence and stops before accepting the complete bank. Use 65% allocation, measured falling times, three widths, six switch states and 16 or 32 repetitions. Estimate resistance including switch, shunt and cable, and incremental inductance along both stationary axes. The budget for this portion spans 5.64 to 18.38 s including pauses. It excludes fixtures, motion, station setup and reversal.
5. **Check each current channel.** A simulated second instrument records the same physical pulse with separate gain and noise, 16 bits over ±1.25 times the comparison limit and bus resolution of 1 mV. Assume ±0.3% gain, 0.05% current noise relative to the limit and no switching pickup after time alignment. Require less than 3% voltage disagreement. Average each group of eight repeats and compare residual root mean square (RMS) with 4% of the measured signal. Retain a 32% individual residual ceiling, so a single bad event can still cause a refusal.
6. **Show a draft.** It contains a proposed current response from 100 to 3,150 Hz. The [rotating trial](SPIN.md) converts these estimates to discrete coefficients. The review has no enable operation, hardware connection or permission to increase current. In particular, estimates cannot set peak ratings, prove insulation, guarantee a safe shaft direction or establish torque at the load.

## Independent readings recover weak signals

[The experiment](../../reve/lab/intake.py) paired eight commercial motor models with three switching models on 160 generated assemblies. Each received 31 cases. The confirmation group used 12 unique draws per model, separate from eight challenge draws. The fixtures and the fit share an underlying synthetic motor. The scoring program separately checks true parameters, peak angle, power and travel. Its results describe constructed scenarios.

| Confirmation case | Profiles | Correct within scope | Finding |
|---|---:|---:|---|
| Ordinary, ungrouped comparison | 64/96 | 64 | Rejects 10 each of the mj5208 and MAD 8318 models plus all GBM |
| Ordinary, grouped comparison | 84/96 | 84 | Worst effective resistance error 1.86%, inductance 1.52%, voltage constant 0.078%, peak angle 0.344° |
| Single-path defects | 0 | 0 accepted bad | Includes swapped terminal labels, inverted voltages, gain error, bad frames and missing restraint |
| Mild load dependence | 84/96 | 84 at low current | All 84 have 22.8% less incremental inductance at the test current ceiling |
| Severe nonlinearity or 21% inductance | 0/192 | 0 accepted bad | A low-current refusal cannot establish high-current behavior |
| Both paths share the same fault | 504/576 | **0** | Each of six failures produces 84 convincing wrong drafts |

The paired faults were inverted voltage, swapped voltage lines, a shared reversed mark, shared voltage scaling, 9% low current gain and an 8% common timing error on passive records. Because those faults are imposed upstream, repeating the calculation cannot remove them. Separate the station clock, terminal connections and calibration references. Cross-check torque with an independent [moving mass](PARABOLA.md). Its own ambiguities also matter. The station's multichannel recorder and fixture remain unpriced outside the ordinary controller estimate.
