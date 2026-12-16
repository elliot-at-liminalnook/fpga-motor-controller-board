# Simulation realism audit (Investigator 8, slug `simaudit`)

**Status: in progress (started 16:28 EST 2026-12-16, deadline 19:15 EST).** Draft conclusions below are updated as results arrive.

## Conclusion (draft)

**The bench's numbers are numerically sound; its optimism lives in what it leaves out.**
All results here are simulations or calculations. There are no physical measurements.

1. *Numerics survive.* Halving and quartering the mechanical step, and doubling the PWM carrier, flipped **0 of 48** pass/fail outcomes per motor (reference, GM2804-like gimbal, FIT0483-like N20 100:1, Pololu 150:1; 8 development devices × 6 families). The energy ledger closes to **≤2.4×10⁻⁸ of source energy** in every run.
2. *Geared one-gram margins are noise.* For the geared motors the continuous one-gram metrics are not converged: the relative error moved by up to **1.8 gf** and ripple by up to **2.5 gf** under refinement (the pass threshold is 0.25 gf). Stick-slip is chaotic. Pass/fail on these cases is right only because most fail by a wide margin.
3. *An independently written model agrees on the qualitative verdicts.* A separate Python model (different friction law, different contact solver, different integrator, controller re-implemented from its description) reproduces: cheap geared motor passes **touch 8/8** and **hold 8/8**, fails **one-gram 8/8** without dither; the gimbal motor fails one-gram on exactly the three **relaxing materials** the bench fails it on.
4. *The biggest realism gap is information, not physics.* In `prototype.configuration` the controller's friction constants (`coulomb`, `traction`, `drag`, `takeup`) are copied from the plant's own values, and cheap motors have **no unit-to-unit variation** at all. Sensitivity results (below) say how much this matters.

## Terms used

- **Timestep convergence**: a result is converged if making the integration step smaller does not change it beyond a stated tolerance.
- **refine** (world field): mechanical integration substeps per PWM period. **carrier** (rig field): PWM periods per 50 µs controller frame. Substeps per frame = refine × carrier.
- **Energy residual**: source energy − (work + heat + losses + stored energy). Zero means the bookkeeping is consistent; it does not prove the physics is right.
- **Stick-slip**: a geared drive alternately sticking (static friction holds it) and jumping. **Presliding**: the micrometre-scale elastic motion before true sliding. **LuGre**: a friction model that represents presliding with an internal "bristle" state (Canudas de Wit et al., IEEE TAC 1995).
- **Common random numbers (CRN)**: running compared trials with identical noise sequences.
- **Contact-referred**: motor quantities expressed at the fingertip (force in N, travel in m).

## Simulator issues by severity

| # | Severity | Issue | Evidence | Effect |
|---|---|---|---|---|
| 1 | High | Cheap-motor controller knows the plant friction exactly: `law.coulomb/traction/drag/takeup` = `world.dry/per_load/viscous/gap` (`prototype.py` lines 33–46); no unit-to-unit motor variation for cheap motors (Profile.world overrides device values). | code read | Optimistic for any cheap motor. Quantified in "Sensitivity". |
| 2 | High | `cheap()` keeps the reference force sensor: 4 kHz, 1.04 mN rms, zero bias, no creep, hysteresis or gain error. Rig knobs cannot represent a sensor slower than 200 Hz (`force_period`≤100 frames) or latency >5 ms, so an HX711-class (10/80 SPS) amplifier cannot be simulated in the bench at all. | `sim/measure.hpp` require(); rig.def | The adversary and sensing investigators quantify bias/gain/creep. Independent model tests 80 SPS. |
| 3 | Medium | Geared one-gram continuous metrics not timestep-converged (≤1.8 gf relative, ≤2.5 gf ripple change). | `converge_*.csv` | Do not rank geared candidates by one-gram margin < ~1 gf. |
| 4 | Medium | Inherited reference-gear presliding (`pre`, `hard_share`) from the reference specimen is applied to whatever cheap motor is fitted (devices 4–6). The cheap motors otherwise have rigid stick (no presliding). | device world dump | Accidental coupling: device identity changes the cheap gear's friction law. |
| 5 | Medium | Current sensing at 0.7 mA rms on a 12-bit ADC is assumed for brushed motors. Whether a given cheap H-bridge offers a usable current measurement is **unverified here** (no datasheet read in this session; downloading is outside this investigator's write scope). A BOM without a shunt amplifier would not match the bench. | `prototype.py` rig | Optimistic if the BOM omits current measurement. Independent model tests voltage mode. |
| 6 | Low–Medium | One-gram family uses CRN: the three matched trials share identical noise and history (asserted in `jobs.adjustments`). | `jobs.py` | In the independent model CRN vs independent noise changed relative error by ≤0.36 gf and flipped 1 borderline case of 16. |
| 7 | Low | Contact is one-dimensional normal force only; pad dissipation (`dissipation`) is 0 on all devices; relaxation (QLV, 3 branches) present on 3 of 8 development materials. | device world dump | Families 6–9 (lift, slip, obstruction, release) cannot be judged here. |
| 8 | Low | Brushed motor: ideal R–L with exact PWM pulses; no brush drop, commutation ripple only via inherited `ripple`, constant winding resistance during a run. | `sim/plant.hpp` | Current loop hides most of this. |
| 9 | Info | Reference has only 5/8 one-gram successes on development devices, all three failures are the 8 mm travel limit, so family-3 retention has thin support. | converge CSV | Report family 3 as weakly supported. |

## Convergence tables

Bench, 8 development devices, families 1–5 and 10 (one-gram counted as one outcome of three matched trials). "max abs change" is over devices and families against the base run.

| motor | variant | successes | flips vs base | max abs change: peak N | touch/fragile tail gf | hold peak N | one-gram relative gf | ripple gf | track rms N | max energy residual (rel) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| gm28 | base | 42 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2.4e-08 |
| gm28 | carrier2x | 42 | 0 | 0.000753 | 0.0701 | 0.00077 | 0.0229 | 0.153 | 6.17e-05 | 5.9e-09 |
| gm28 | refine2 | 42 | 0 | 0.000753 | 0.0701 | 0.00077 | 0.0229 | 0.153 | 6.17e-05 | 5.9e-09 |
| gm28 | refine4 | 42 | 0 | 0.000768 | 0.204 | 0.000403 | 0.0274 | 0.125 | 1.68e-05 | 1.5e-09 |
| hpcb | base | 39 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1.3e-08 |
| hpcb | carrier2x | 39 | 0 | 0.0038 | 0.585 | 0.00174 | 1.5 | 0.857 | 7.14e-05 | 4.2e-09 |
| hpcb | refine2 | 39 | 0 | 0.00563 | 0.683 | 0.0114 | 1.8 | 2.31 | 0.000199 | 3.5e-09 |
| hpcb | refine4 | 39 | 0 | 0.0068 | 0.67 | 0.002 | 1.34 | 1.42 | 0.000309 | 8.5e-10 |
| micro | base | 39 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1e-08 |
| micro | carrier2x | 39 | 0 | 0.0163 | 0.35 | 0.00753 | 1.65 | 1.3 | 0.000286 | 2.1e-09 |
| micro | refine2 | 39 | 0 | 0.0167 | 0.319 | 0.00782 | 0.893 | 1.4 | 0.000442 | 2e-09 |
| micro | refine4 | 39 | 0 | 0.00337 | 0.377 | 0.00939 | 0.745 | 2.55 | 0.000182 | 5.1e-10 |
| reference | base | 42 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2.2e-08 |
| reference | refine2 | 42 | 0 | 0.000181 | 0.03 | 0.000128 | 0.0141 | 0.0309 | 3.84e-06 | 5.6e-09 |
| reference | refine4 | 42 | 0 | 0.000313 | 0.00815 | 0.000122 | 0.0191 | 0.0439 | 2.43e-06 | 1.4e-09 |

Per-device one-gram relative error (gf) for the FIT0483-like motor, no dither: base `2.78 2.18 3.09 1.09 1.10 0.10 0.71 1.23`, refine×4 `2.78 2.51 2.35 1.13 0.93 0.10 0.71 1.70`. GM2804-like: base `0.91 0.43 0.38 0.23 0.03 0.04 0.02 0.17`, refine×4 `0.90 0.42 0.36 0.24 0.03 0.04 0.02 0.15`.

Dither rescue of the one-gram family on the FIT0483-like motor (bench, `C.cheap(..., dither=True)`): passes **4/8, 3/8, 4/8** at refine 1, 2, 4. Device 5's ripple jumps 1.16→3.27→1.15 gf. Failures are the three relaxing materials (relative error 0.7–1.3 gf, converged) and travel. Conclusion: dither helps on non-relaxing objects, and that verdict survives refinement; the exact count does not.

Bench GM2804: refine 2 and carrier ×2 give bit-identical results, because the brushless drive is averaged over each frame. Only the product refine × carrier matters for it.

## Energy balance

`source − work − heat − loss − energy` divided by the largest of source or heat energy: maximum **2.4×10⁻⁸** (all 4 motors, all variants). Refinement reduces it (1.5×10⁻⁹ at refine 4). This checks bookkeeping only.

## Information access audit

The candidate controller (`sim/control.hpp`, `Servo`) reads only `Readings`: delayed quantized shaft angle, the CIC-filtered force sample with time stamp, measured phase currents, bus voltage, delivered thermometer/side/accelerometer channels (all zero in the six families), plus the command and `withdraw` flag. It never reads `actual`, gap, object, seed or plant state. **The leak is in the constants**, not the signals: see issue 1. The compliance schedule in `motion.inc` uses nominal tip constants (23.7 N/m, 9×10⁸ N/m³, 24 000 N/m, 0.26 mm knee) matching device means within about ±15 %, which is fair as a declared calibration.

## Independent reduced model

`revc/force/affordable/team/simaudit/indep.py`. Shares no code with `sim/*`. Differences from the bench:

| Aspect | Bench | Independent model |
|---|---|---|
| Gear friction | Coulomb + Stribeck with exact stick detection; optional Maxwell-slip presliding | LuGre bristle model (presliding 2 µm by default), load-dependent capacity |
| Integrator | Implicit midpoint iteration per substep, ~2 µs | Semi-implicit Euler, 25 µs, exact current and bristle updates |
| Fingertip | Face mass with spokes, graded backing | Massless tip: linear + cubic + ramped stiff backing, solved in series with the object by Newton |
| Object | Power law + 3-branch QLV | Power law + 1-branch QLV, 8 hand-picked objects |
| Electrical | Exact PWM pulse (DC) | Averaged voltage, exact R–L step, optional no current sensing |
| Sensor | CIC + correlated noise | One pole + sample/hold + white noise; rate and latency free |
| Controller | `shaped()` mode 4 | Re-implemented from HOLD.md description; same structure, own code |

Hand-calculation tests: `test_indep.py` (7 tests; see Reproduction).

INDEP_RESULTS

## Sensitivity ranking

SENSITIVITY

## Which existing conclusions survive

SURVIVE

## Failed hypotheses

FAILED

## Reproduction

```sh
python3 -B -m revc.force.affordable.team.simaudit.converge 8 reference,gm28,micro,hpcb   # heavy: use team/q
python3 -B -m revc.force.affordable.team.simaudit.tabulate revc/out/affordable/team/simaudit/converge_reference_gm28_micro_hpcb_8.csv
python3 -B -m revc.force.affordable.team.simaudit.dither_converge 8 micro
python3 -B -m revc.force.affordable.team.simaudit.perturb 8 micro          # heavy
python3 -B -m revc.force.affordable.team.simaudit.sweep micro               # heavy
python3 -B -m revc.force.affordable.team.simaudit.sweep gm28                # heavy
python3 -B -m revc.force.affordable.team.simaudit.crn
python3 -B -m unittest revc.force.affordable.team.simaudit.test_indep
```
