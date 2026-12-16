# Simulation realism audit (Investigator 8, slug `simaudit`)

**Status: complete for this session (17:20 EST 2026-12-16).** All numbers are simulation or calculation unless a source is cited.

## Conclusion

**The bench is numerically sound and its main cheap-motor verdicts survive an independent model; the one-gram verdicts for geared motors rest on two gear properties nobody has measured.** All numbers are simulations or calculations. There are no physical measurements.

1. *Numerics survive.* Refining the mechanical step ×2, ×4 and doubling the PWM carrier flipped **0 of 48** pass/fail outcomes per motor (reference, GM2804-like gimbal, FIT0483-like N20 100:1, Pololu-like 150:1; 8 development devices × 6 families). Energy balance closes to **≤2.4×10⁻⁸** of source energy.
2. *Geared one-gram margins are noise.* Geared one-gram relative error moves by up to **1.8 gf** and ripple by **2.5 gf** under refinement (threshold 0.25 gf). Stick-slip is chaotic in both models.
3. *An independently written model agrees on the verdicts.* Different friction law (LuGre), contact solver, integrator and re-implemented controller: cheap geared motor **touch 8/8, hold 8/8, track 8/8, one-gram 0/8** without dither; gimbal fails one-gram on exactly the **three relaxing materials** the bench fails; both models make the geared motor fail **all** 5 Hz tracking cases once friction compensation is removed; both put the minimum sensor rate for geared hold/track near **300 samples/s** (gimbal about **160**) *with the 4 kHz-tuned law*; retuned, 80 SPS still gives touch and hold but not tracking or one-gram.
4. *Dither is conditional.* The bench's dither rescue (4/8) disappears when the gear has ≥2 µm of contact-referred presliding (Maxwell slip) and in the independent model at 50 µm or with undamped presliding. **Presliding compliance and damping decide geared one-gram**; neither has a measured value. Identify both on the calibration station before believing any geared one-gram number.
5. *Unknown motor friction is not what limits cheap fingers.* The controller is handed the plant's exact friction constants and cheap motors have no unit spread (issue 5), but ±40–60 % unknown friction, ±15 points efficiency, −15 % kt or +30 % R change at most **2 of 48** bench outcomes. The force sensor (rate, zero, gain, creep) dominates, in agreement with the adversary and sensing investigators.

**What this means for price.** A cheap geared motor can plausibly do touch, hold, fragile, squeeze and track in simulation, given a sensor of about 300+ samples/s (or 80 SPS with a retuned law and no 5 Hz tracking) with a free-air tare and (per the adversary investigator) ≤~1.5 % gain error and low creep/hysteresis. One-gram adjustment with a geared motor is unresolved, not achieved: it needs either a measured small, damped gear presliding plus dither, or a low-friction (direct-drive / gimbal) stage. Families 6–9 are not in either model.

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
| 1 | High | `cheap()` keeps the reference force sensor: 4 kHz, 1.04 mN rms, zero bias, no creep, hysteresis or gain error. Rig knobs cannot represent a sensor slower than 200 Hz (`force_period`≤100 frames) or latency >5 ms, so an HX711-class amplifier (commonly quoted at 10 or 80 samples/s; rate not verified against a datasheet here) cannot be simulated in the bench at all. | `sim/measure.hpp` require(); rig.def | The adversary and sensing investigators quantify bias/gain/creep. Independent model tests 80 SPS. |
| 2 | High (for one-gram) | Inherited reference-gear presliding (`pre`, `hard_share`) from the reference specimen is applied to whatever cheap motor is fitted (devices 4–6). The cheap motors otherwise have rigid stick (no presliding). | device world dump | Accidental coupling: device identity changes the cheap gear's friction law, and presliding decides whether geared one-gram/dither passes (rigid 4/8 → 2 µm 1/8). Bench presliding is also undamped (see below). |
| 3 | High (for one-gram) | Bench Maxwell-slip presliding is undamped: at 20 µm the one-gram trials ring at 10–27 gf ripple (a ~30 Hz gear-spring mode by hand calculation). The independent model reproduces this only when its bristle damping is removed. | presliding_bench_micro.csv, bristle.json | Presliding damping is a second unmeasured parameter that decides geared one-gram. |
| 4 | High (for one-gram, both designs) | Output hinge is frictionless for the reference and every cheap profile (`output_dry` 0); first reported by mech 17:01. | output_friction_*.json, mech bulletin | One-gram retention of any design depends on a hinge friction below ~1–20 mN that no fixture has measured. |
| 5 | Medium (honesty High, measured effect small) | Cheap-motor controller knows the plant friction exactly: `law.coulomb/traction/drag/takeup` = `world.dry/per_load/viscous/gap` (`prototype.py` lines 33–46); no unit-to-unit motor variation for cheap motors (Profile.world overrides device values). | code read | Measured effect small: ≤2/48 bench outcomes change with ±40–60 % unknown friction (see Sensitivity). Still must be fixed before any final comparison. |
| 6 | Medium | Geared one-gram continuous metrics not timestep-converged (≤1.8 gf relative, ≤2.5 gf ripple change). | `converge_*.csv` | Do not rank geared candidates by one-gram margin < ~1 gf. |
| 7 | Medium | Current sensing at 0.7 mA rms on a 12-bit ADC is assumed for brushed motors. Whether a given cheap H-bridge offers a usable current measurement is **unverified here** (no datasheet read in this session; downloading is outside this investigator's write scope). A BOM without a shunt amplifier would not match the bench. | `prototype.py` rig | Optimistic if the BOM omits current measurement. Independent model tests voltage mode. |
| 8 | Low–Medium | One-gram family uses CRN: the three matched trials share identical noise and history (asserted in `jobs.adjustments`). | `jobs.py` | In the independent model (post-fix run) CRN vs independent noise flipped 0 of 16 outcomes; relative error moved up to 0.71 gf on geared cases that fail either way and ≤0.06 gf on passing gimbal cases (pre-fix run: 1 borderline flip). |
| 9 | Low–Medium | `carrier` is both the physical PWM frequency and a numerical substep count. One substep per frame makes the engine throw, and `team/common.scorecard` turns the exception into a task failure without saying it was numerical. | pwm20k.txt, test_bench SubstepFloor | Use refine so that carrier×refine ≥ 2 (default 4–6); report exceptions separately from failures. |
| 10 | Low | Contact is one-dimensional normal force only; pad dissipation (`dissipation`) is 0 on all devices; relaxation (QLV, 3 branches) present on 3 of 8 development materials. | device world dump | Families 6–9 (lift, slip, obstruction, release) cannot be judged here. |
| 11 | Low | Brushed motor: ideal R–L with exact PWM pulses; no brush drop, commutation ripple only via inherited `ripple`, constant winding resistance during a run. | `sim/plant.hpp` | Current loop hides most of this. |
| 12 | Info | Reference has only 5/8 one-gram successes on development devices, all three failures are the 8 mm travel limit, so family-3 retention has thin support. | converge CSV | Report family 3 as weakly supported. |
| – | Info | Brushed PWM electrics were already cross-checked by the previous agent against an independent continuous-time ODE (`revc/force/affordable/electrics.py`, tolerance 1e-8 A, evidence/pulses.csv). Not repeated here. | electrics.py | Electrical arithmetic is trustworthy; the physics omissions in the Low row remain. |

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

**Floor on substeps.** The default profiles use 4 (brushed) or 6 (brushless) substeps per 50 µs frame. Two substeps reproduce every outcome (gm28 carrier 2, micro carrier 2 or refine 2). One substep (h = 50 µs, e.g. choosing `carrier=1` to model a realistic 20 kHz PWM without raising `refine`) is under-resolved: hand calculation, the face plate on the engaged backing plus a hard object has ω ≈ 2.5×10⁴ rad/s, so ωh ≈ 1.26. The engine then refuses 7 of 8 gm28 squeeze runs ("transmission needs shorter integration") and `common.scorecard` silently counts those as task failures (gm28 squeeze 6→1, one-gram 4→0; micro squeeze 6→1). With `carrier=1, refine=4` (20 kHz PWM, adequately resolved) the FIT0483-like motor reproduces all base outcomes, so the PWM frequency itself does not matter here. Anyone modelling 20 kHz PWM must raise `refine` (the `carrier` issue in the table).

Bench GM2804: refine 2 and carrier ×2 give bit-identical results, because the brushless drive is averaged over each frame. Only the product refine × carrier matters for it.

## Energy balance

`source − work − heat − loss − energy` divided by the largest of source or heat energy: maximum **2.4×10⁻⁸** (all 4 motors, all variants). Refinement reduces it (1.5×10⁻⁹ at refine 4). This checks bookkeeping only.

## Model-element review (code read plus calculation)

**Contact.** The object is a power-law spring, depth = pad·F^power, with quasi-linear viscoelastic relaxation (three exponential branches) and a recessed free surface after separation (`bench/pad.hpp`). Hunt–Crossley damping exists (`dissipation`) but is zero on every development device; contact damping comes only from the fingertip face dashpot (0.13–0.19 N·s/m). Calculation from the device parameters:

| device | material | pad depth at 1 N (mm) | power | depth at 4.5 N (mm) | contact stiffness at 1 N (N/mm) | relaxing fraction g1+g2+g3 | time constants (s) |
|---|---|---:|---:|---:|---:|---:|---|
| 0 | wu_a | 2.014 | 0.48 | 4.165 | 1.03 | 0.39 | 0.1182, 5.45, 1.5 |
| 1 | wu_b | 1.840 | 0.35 | 3.107 | 1.56 | 0.54 | 0.1802, 5.45, 1.5 |
| 2 | delayed | 0.918 | 0.40 | 1.676 | 2.72 | 0.69 | 0.00471698, 0.1, 1.5625 |
| 3 | index | 1.623 | 0.40 | 2.962 | 1.54 | 0.00 | 0.005, 0.1, 1.5 |
| 4 | thin | 0.447 | 0.61 | 1.116 | 3.68 | 0.00 | 0.005, 0.1, 1.5 |
| 5 | hard | 0.070 | 1.00 | 0.317 | 14.19 | 0.00 | 0.005, 0.1, 1.5 |
| 6 | soft | 2.351 | 0.56 | 5.464 | 0.76 | 0.00 | 0.005, 0.1, 1.5 |
| 7 | medium | 1.013 | 0.69 | 2.857 | 1.43 | 0.00 | 0.005, 0.1, 1.5 |

Penetration at 4.5 N reaches 5.5 mm on the softest material, which is why three reference one-gram trials exceed the 8 mm travel rule. The stiffest object (14 N/mm) is still softer than the fingertip backing (24 N/mm), so no case tests a truly rigid object with a hard fingertip. The independent model with contact damping removed changed no outcome, so the missing pad damping does not decide these six families. Not covered: tangential contact, rolling, object mass and motion.

**Friction.** Gear friction is Coulomb with a static/kinetic ratio, exponential Stribeck drop, load-dependent capacity (dry + per_load·|transmitted force|, consistent with the classical backdriving efficiency 2 − 1/η) and an optional undamped four-element Maxwell-slip presliding (`bench/tendon.hpp`). Stick is detected exactly within each substep. For cheap motors presliding is off except where inherited (issue 2). Not modelled: position-dependent gear-mesh friction, temperature/lubricant dependence, wear, frictional lag (rate-state memory beyond Stribeck).

**Electrical.** Brushed: ideal R–L winding with an exact solution of each centred PWM pulse and recirculation through a shorted bridge; brushless: frame-averaged three-phase voltages with a dead-time term. Not modelled: brush drop and arcing, winding resistance rising during a run, driver current limits other than the simulated trip, supply sag.

**Sensing and delays.** Force: third-order CIC at 4 kHz with correlated noise, optional bias, gain, nonlinearity, hysteresis loop (0.2 N reversal width), relaxing creep and temperature terms. Encoder: quantized, with distortion harmonics and 1–2 frame delay. Controller output reaches the bridge in the next 50 µs frame. No computation jitter or communication loss in the six families. Limits: force rate ≥200 Hz and latency ≤5 ms only (issue 1).

## Information access audit

The candidate controller (`sim/control.hpp`, `Servo`) reads only `Readings`: delayed quantized shaft angle, the CIC-filtered force sample with time stamp, measured phase currents, bus voltage, delivered thermometer/side/accelerometer channels (all zero in the six families), plus the command and `withdraw` flag. It never reads `actual`, gap, object, seed or plant state. **The leak is in the constants**, not the signals: see issue 5. The compliance schedule in `motion.inc` uses nominal tip constants (23.7 N/m, 9×10⁸ N/m³, 24 000 N/m, 0.26 mm knee) matching device means within about ±15 %, which is fair as a declared calibration.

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

Hand-calculation tests: `test_indep.py` (9 tests) and `test_bench.py` (6 tests); all pass. See Reproduction.

### Results, base configuration (simulation, independent model, 8 objects)

| Motor model | Touch | Hold | One gram (no dither) | Track 5 Hz | One gram with dither |
|---|---:|---:|---:|---:|---:|
| FIT0483-like N20 100:1 (`micro`) | 8/8 | 8/8 | 0/8 (median relative error 0.62 gf) | 8/8 | 5/8 (115 mA, 239 Hz) |
| GM2804-like gimbal (`gm28`) | 8/8 | 8/8 | 5–6/8; failures are the relaxing objects (one is borderline, 0.23–0.28 gf) | 8/8 | 3/8 (350 mA) |

Bench, same motors, 8 development devices: micro touch 8, hold 8, one-gram 1 (0 with rigid stick), track 8, with dither 4; gm28 one-gram 4 of 8 and the failures include the same three relaxing materials (wu_a, wu_b, delayed). The objects are not identical between the models, so compare verdicts, not numbers.

Cross-model agreement on a *specific* failure: removing the friction compensation term from the law makes the FIT0483-like motor fail **every 5 Hz tracking case in both models** (bench 0/8, independent 0/8) while touch and hold still pass. The gimbal motor is unaffected in the independent model.

### Larger object population (simulation, independent model, 32 seeded random objects, 10 of them relaxing)

| Setup | Touch | Fragile | Hold | Track 5 Hz | One gram | One gram on relaxing objects |
|---|---:|---:|---:|---:|---:|---:|
| FIT0483-like, no dither | 32 | 31 | 32 | 32 | **0** | 0/10 |
| FIT0483-like, dither 115 mA 239 Hz (presliding 2 µm, damped) | 32 | 31 | 32 | 32 | 24 | 4/10 |
| GM2804-like | 32 | 32 | 32 | 32 | 29 | 7/10 |

Objects: pad depth at 1 N log-uniform 0.07–2.4 mm, exponent 0.35–1.0, gap 0.21–1.70 mm, 40 % relaxing with fraction 0.3–0.7 and time constant 5–200 ms. This answers the brief directly: **in the independent model a cheap geared motor with a mode-4-like law passes touch and hold on every object, and fails every one-gram adjustment unless dither is added and the gear's presliding is small and damped.**

### Timestep convergence of the independent model

Post-fix runs, 16 cases (8 objects × 2 motors), dt = 50, 25, 12.5 µs (simulation):

| Family | Pass/fail flips 50 vs 25 µs | 25 vs 12.5 µs | Largest continuous change |
|---|---:|---:|---|
| Touch | 0 | 0 | tail 0.026 gf, peak 0.046 gf |
| Hold | 0 | 0 | worst error 3.4 mN, mean 0.2 mN |
| One gram | 0 | 1 | relative 0.82 gf, ripple 1.84 gf (geared stick-slip) |

The one flip is the gimbal motor on the delayed-relaxation object: 0.27, 0.27, 0.23 gf against the 0.25 gf limit. Same signature as the bench: pass/fail converged except at the threshold, geared one-gram continuous metrics not converged.

### Hand-calculation tests (`test_indep.py`, all pass)

| Test | Hand calculation | Tolerance |
|---|---|---|
| static force | F = NA·I − k_guide·y; NA = kt·ratio/radius = 90.36 N/A | 1 % |
| static travel | wall + object depth + tip compression + cable stretch (k o + c o²/2 = F) + gap/2 | 2 % |
| series contact | tip force = object force at the solved split | 1 µN |
| presliding | 1 N < 2.82 N static: x between F/σ0 = 0.709 µm and x_pre = 2 µm, speed ≈ 0 | bounds |
| breakaway | v(0.3 s) = (F − F_c)/b · (1 − e^(−t b/M)) = 22.9 mm/s | 3 % |
| encoder vs one gram | compliance at 4.5 N = 0.67 mm/N → 6.6 µm per gf < 16.2 µm per FIT0483 count | 3 % |
| numerical | touch tail at dt 25 vs 12.5 µs | 0.05 gf |
| stuck output reads zero | no contact and no acceleration → sensor 0 (regression for the 17:05 bug) | 4σ noise |
| sensor rate vs tracking | delay ≤ 11.3 ms for 0.025 N RMS at 5 Hz; 1.14/fs → 80 SPS fails all, 160 SPS passes all (gimbal) | exact counts |

`test_bench.py`: contact-referred constants of the FIT0483-like profile (90.36 N/A, 3.858 kg, 16.16 µm/count, 0.5 %); law friction equals plant friction (issue 5); energy residual < 1e-6; refine ×2 keeps touch/hold outcomes (tail < 0.4 gf, hold < 12 mN); dither passes with rigid stick and fails at 20 µm presliding (device 3); one substep per frame is under-resolved (ωh = 1.26 vs 0.63).

Remaining gap explained: the presliding test cannot use the quasi-static formula because a force *step* overshoots and LuGre keeps a path-dependent presliding (final 1.46 µm, 2.06× the quasi-static value).


## Sensitivity ranking

Independent model, one change at a time, nominal controller constants, 8 objects per cell (simulation). "Median one-gram rel gf" is the median of the worst signed-step error.

| case | micro touch | micro hold | micro one-gram | micro track | micro median one-gram rel gf | gm28 touch | gm28 hold | gm28 one-gram | gm28 track | gm28 median one-gram rel gf |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| base | 8 | 8 | 0 | 8 | 0.62 | 8 | 8 | 6 | 8 | 0.07 |
| plant dry x0.6 | 8 | 8 | 3 | 8 | 0.36 | 8 | 8 | 5 | 8 | 0.06 |
| plant dry x1.6 | 8 | 8 | 0 | 8 | 0.92 | 8 | 8 | 6 | 8 | 0.12 |
| efficiency -0.15 | 8 | 8 | 0 | 8 | 1.37 | 8 | 8 | 0 | 8 | 0.80 |
| efficiency +0.15 | 8 | 8 | 3 | 8 | 0.47 | 8 | 8 | 5 | 8 | 0.02 |
| presliding 0.2 um | 8 | 8 | 0 | 8 | 1.98 | 8 | 8 | 5 | 8 | 0.19 |
| presliding 20 um | 8 | 8 | 3 | 8 | 0.14 | 8 | 8 | 5 | 8 | 0.06 |
| kinetic/static 0.6 | 8 | 8 | 0 | 8 | 0.77 | 8 | 8 | 5 | 8 | 0.06 |
| kinetic/static 1.0 | 8 | 8 | 0 | 8 | 0.72 | 8 | 8 | 6 | 8 | 0.08 |
| stribeck x5 | 8 | 8 | 0 | 8 | 0.62 | 8 | 8 | 6 | 8 | 0.09 |
| backlash x3 | 8 | 8 | 0 | 8 | 0.60 | 8 | 8 | 5 | 8 | 0.08 |
| cable k x0.6 | 8 | 8 | 0 | 8 | 0.75 | 8 | 8 | 5 | 8 | 0.11 |
| cable k x1.6 | 8 | 8 | 0 | 8 | 0.75 | 8 | 8 | 5 | 8 | 0.07 |
| force noise x5 | 8 | 8 | 0 | 8 | 0.58 | 8 | 8 | 5 | 8 | 0.09 |
| force latency 1 ms | 8 | 8 | 0 | 8 | 0.51 | 8 | 8 | 6 | 8 | 0.08 |
| force latency 5 ms | 8 | 6 | 0 | 5 | 0.84 | 8 | 8 | 6 | 8 | 0.08 |
| force 80 SPS (HX711-like) | 7 | 1 | 0 | 0 | 78.41 | 7 | 3 | 0 | 0 | 3.30 |
| force 320 SPS | 8 | 8 | 0 | 8 | 0.71 | 8 | 8 | 5 | 8 | 0.10 |
| force zero bias 0.5 gf | 4 | 8 | 0 | 8 | 0.67 | 1 | 8 | 5 | 8 | 0.08 |
| no current sensing | 8 | 8 | 0 | 8 | 0.74 | 8 | 8 | 5 | 8 | 0.06 |
| law no friction comp | 8 | 8 | 0 | 0 | 1.72 | 8 | 8 | 4 | 8 | 0.26 |
| law dither 115 mA 239 Hz | 8 | 8 | 5 | 8 | 0.06 | 8 | 8 | 3 | 8 | 0.06 |
| dither + presliding 20 um | 8 | 8 | 4 | 8 | 0.13 | 8 | 8 | 3 | 8 | 0.07 |
| encoder x4 finer | 8 | 8 | 0 | 8 | 0.59 | 8 | 8 | 5 | 8 | 0.15 |
| contact damping x0 | 8 | 8 | 0 | 8 | 0.69 | 8 | 8 | 5 | 8 | 0.09 |

Ranking by total change in passes across both motors and four families (independent model):

1. **Force sensor sample rate** (80 SPS, an HX711-class rate): −36 with the 4 kHz-tuned law. Hold drops to 1/8 and 3/8, tracking to 0/8, one-gram to 0/8. 320 SPS: no change. **Partly a tuning artefact**: dividing the law's correction rates by 3 recovers touch 8/8 and hold 8/8 at 80 SPS on both motors, but not tracking (≤4/8 for any tuning) or one-gram (≤1/8). See the retune table below.
2. **Uncorrected zero offset of 0.5 gf**: −10 (touch 4/8 and 1/8). Matches the adversary finding in the bench.
3. **Friction compensation absent from the law**: −10 (tracking on the geared motor 8→0; gimbal one-gram 6→4).
4. **Transmission efficiency 15 points lower**: −6 (gimbal one-gram 6→0: friction at 4.5 N rises from 0.27 N to 1.14 N).
5. **Force latency 5 ms**: −4 (hold, tracking).
6. **Gear presliding compliance** changes no pass counts at ±10× in the full sweep but moves the geared median one-gram error from 1.98 gf (0.2 µm) to 0.14 gf (20 µm) — it is the largest continuous effect on the hardest task, and it decides whether dither works (next table).

Not important in either motor (0 or +1 change): plant dry friction ±40–60 % with the law unchanged, kinetic/static ratio 0.6–1.0, Stribeck speed ×5, backlash ×3, cable stiffness ×0.6–1.6 with the law unchanged, force noise ×5, 1 ms latency, current sensing removed (voltage-mode drive), encoder 4× finer, contact damping removed.

### Minimum force-sensor sample rate (simulation, independent model; anti-alias pole at fs/4)

| Samples/s | 80 | 120 | 160 | 200 | 250 | 320 | 4000 |
|---|---:|---:|---:|---:|---:|---:|---:|
| FIT0483-like touch / hold / track | 5/2/0 | 7/4/2 | 8/5/4 | 8/6/6 | 8/7/7 | 8/8/8 | 8/8/8 |
| GM2804-like touch / hold / track | 7/3/0 | 8/7/4 | 8/8/8 | 8/8/8 | 8/8/8 | 8/8/8 | 8/8/8 |
| GM2804-like one-gram | 0 | 2 | 6 | 6 | 5 | 5 | 5 |

Passes of 8. The geared FIT0483-like motor gets 0/8 one-gram at every rate. Hand calculation: tracking ±0.1 N at 5 Hz within 0.025 N RMS allows at most 11.3 ms of pure delay; a sample-and-hold plus a pole at fs/4 is about 1.14/fs, i.e. 14 ms at 80 SPS (fails) and 7 ms at 160 SPS (can pass). The gimbal motor's threshold (between 120 and 160 SPS) matches; the geared motor needs about twice the rate because its loop is slower. **Cross-model check**: the bench at 200 Hz (its slowest setting) gives the geared motor hold 6/8 and track 4/8; the independent model at 200 SPS gives 6/8 and 6/8. Caveat: the law was not redesigned for slow samples. An 80 SPS rate is typical of HX711-class bridge amplifiers (rate not verified against a datasheet in this session).

**Retuning for a slow sensor (simulation, independent model, 80 SPS, pole at 20 Hz).** Passes of 8:

| Law tuning | micro touch / hold / track / one-gram | gm28 touch / hold / track / one-gram |
|---|---|---|
| nominal (tuned for 4 kHz) | 6 / 1 / 0 / 0 | 6 / 4 / 0 / 1 |
| correction rates ÷3 | **8 / 8** / 2 / 0 | **8 / 8** / 3 / 1 |
| rates ÷6 | 7 / 6 / 4 / 0 | 8 / 7 / 4 / 0 |
| rates ÷6, estimate filter 20 Hz | 6 / 6 / 3 / 0 | 8 / 7 / 3 / 0 |
| rates ÷12, estimate filter 20 Hz | 2 / 4 / 2 / 0 | 2 / 4 / 2 / 0 |

So an HX711-class sample rate does not rule out gentle touch and steady hold if the law is retuned. Feedback alone cannot meet 5 Hz tracking at 80 SPS (the delay hand calculation gives 14 ms against an 11.3 ms budget); feed-forward of the known request through a calibrated compliance model was not tried and could change that. No tested tuning made one-gram work at 80 SPS. These numbers come from the slow-sensor test (`slow_sensor.py`); the delay test in `test_indep.py` is their hand check.

### Output-side (finger hinge) friction: cross-check of the mech finding (simulation, both models)

Mech reported (bulletin 16:49) that friction on the contact side of the series spring is far more harmful than motor-side friction. Static friction on the finger carrier, passes of 8:

| Output friction (N) | 0 | 0.02 | 0.1 | 0.3 |
|---|---:|---:|---:|---:|
| Bench gm28 touch / hold / track / one-gram | 8/8/8/4 | 8/8/8/0 | 8/8/6/0 | 8/8/0/0 |
| Independent gm28 touch / hold / track / one-gram | 8/8/8/5 | 8/8/8/2 | 8/8/7/0 | 8/8/0/0 |
| Bench micro touch / hold / track / one-gram | 8/8/8/1 | 8/8/8/0 | 8/8/3/0 | 7/5/0/0 |
| Independent micro touch / hold / track / one-gram | 8/8/8/0 | 8/8/8/0 | 8/8/7/0 | 8/8/0/0 |

**Survives.** Both models lose all 5 Hz tracking at 0.3 N on the finger, while the geared motor carries 2.8 N of motor-side static friction (contact-referred) and still tracks with nominal compensation. Gimbal one-gram is lost at 0.02–0.1 N. Bench fragile also drops (gm28 6/8 at 0.3 N). Smaller levels, independent model gm28 one-gram: 0 / 0.5 / 1 / 2 / 5 mN → 5 / 5 / 6 / 5 / 5 of 8, then 2/8 at 20 mN. Mech (bulletin 17:01) finds the bench *reference* loses one-gram already at 1–2 mN. Both agree the bench's frictionless output hinge (`output_dry` = 0 for reference and cheap) is optimistic for one-gram; they disagree on the threshold (bench 1–2 mN, independent 5–20 mN), again because the independent model gives friction a damped 2 µm presliding. Design consequence: put friction behind the spring, keep the finger hinge and anything between spring and sensor below about 0.02 N.

**A bug in the independent model was found by this comparison** and fixed before the table above: the sensor's inertial term used the carrier's force sum without the new output friction, so a stuck finger read about 1 gf with no contact and every touch "failed". Regression test: `test_stuck_output_reads_zero`. All independent-model tables in this report were re-run after the fix (17:05–17:08); the pre-fix outputs are kept in `revc/out/affordable/team/simaudit/pre_fix_1705/`. The fix moved base results by at most one borderline pass per cell.

### Bench perturbations, FIT0483-like motor (simulation, 8 development devices)

| bench case (FIT0483-like, plant/sensor changed, law nominal) | touch | fragile | one-gram | hold | squeeze | track | total /48 |
|---|---:|---:|---:|---:|---:|---:|---:|
| base | 8 | 8 | 1 | 8 | 6 | 8 | 39 |
| plant dry x0.6 | 8 | 7 | 1 | 8 | 6 | 8 | 38 |
| plant dry x1.6 | 8 | 8 | 0 | 8 | 6 | 7 | 37 |
| plant efficiency -0.15 | 8 | 8 | 0 | 8 | 6 | 8 | 38 |
| plant efficiency +0.15 | 8 | 8 | 1 | 8 | 6 | 8 | 39 |
| plant viscous x2 | 8 | 8 | 1 | 8 | 6 | 8 | 39 |
| plant kt x0.85 | 8 | 8 | 1 | 8 | 6 | 8 | 39 |
| plant R x1.3 (hot) | 8 | 8 | 1 | 8 | 6 | 8 | 39 |
| force latency 1 ms | 8 | 8 | 1 | 8 | 6 | 8 | 39 |
| force latency 5 ms | 8 | 8 | 0 | 8 | 3 | 7 | 34 |
| force zero bias 0.5 gf | 3 | 8 | 0 | 8 | 0 | 8 | 27 |
| force zero bias 2 gf | 0 | 0 | 0 | 4 | 0 | 7 | 11 |
| force creep 1% | 8 | 8 | 0 | 8 | 0 | 8 | 32 |
| force hysteresis 2 mN | 8 | 8 | 1 | 8 | 5 | 8 | 38 |
| force gain -2% | 8 | 8 | 0 | 3 | 1 | 7 | 27 |
| backlash x3 | 8 | 8 | 1 | 8 | 6 | 8 | 39 |
| presliding 2um hard 0.5 | 8 | 8 | 0 | 8 | 6 | 8 | 38 |
| stribeck x5 | 8 | 8 | 1 | 8 | 6 | 8 | 39 |
| kinetic/static 0.6 | 8 | 8 | 1 | 8 | 6 | 8 | 39 |
| law no friction comp | 8 | 8 | 0 | 8 | 6 | 0 | 30 |
| force noise x5 | 8 | 8 | 1 | 8 | 6 | 8 | 39 |
| force 1 kHz | 8 | 8 | 1 | 8 | 6 | 8 | 39 |
| force 200 Hz | 8 | 7 | 0 | 6 | 1 | 4 | 26 |

In the bench, motor unit spread the controller does not know about (friction ±40–60 %, efficiency ±15 points, kt −15 %, R +30 %) changes **at most 2 of 48** outcomes. This lowers the practical severity of issue 5: the leak exists but the mode-4 law tolerates it. Sensor faults dominate, as the adversary found for the gimbal motor.

### The dither rescue depends on gear presliding (simulation, both models, FIT0483-like)

| Presliding at the contact (µm) | 0 | 0.5 | 2 | 5 | 20 | 50 |
|---|---:|---:|---:|---:|---:|---:|
| Bench, no dither | 0 | 0 | 1 | 1 | 1 | 2 |
| Bench, dither 112 mA 239 Hz | **4** | **4** | 1 | 1 | 0 | 0 |
| Independent, no dither | – | 0 | 0 | 3 | 2 | 2 |
| Independent, dither 115 mA 239 Hz | – | **5** | **5** | **5** | 3 | 0 |

Passes out of 8. Bench "presliding" is the Maxwell-slip `pre` with `hard_share` 0; independent is LuGre `x_pre`. The two models agree that dither stops working once the gear's elastic micro-slip can absorb the dither stroke, but **disagree by about 10× on where** (bench between 0.5 and 2 µm, independent between 5 and 50 µm). No measured value for a FIT0483-class gearbox was found in this session. The bench's default for cheap motors is rigid stick (presliding 0), which is the most favourable case for dither in the bench.

**The disagreement is explained by presliding damping** (simulation, independent model, 20 µm presliding, FIT0483-like, 8 objects). The bench's Maxwell-slip elements are purely elastic until they slip; at 20 µm the bench one-gram trials show 10–27 gf ripple (a lightly damped gear-spring mode, contact-referred stiffness about 2.8 N / 20 µm = 1.4×10⁵ N/m on 3.87 kg, roughly 30 Hz by hand calculation). Removing the LuGre bristle damping in the independent model reproduces that:

| Bristle damping ratio ζ | 0 | 0.05 | 0.3 (default) |
|---|---:|---:|---:|
| One-gram passes, no dither | 0 | 0 | 3 |
| One-gram passes, dither | 1 | 1 | 3 |
| Median ripple, no dither (gf) | 6.7 | 4.6 | 2.4 |

So two unmeasured gear properties, presliding compliance **and** presliding damping, decide the geared one-gram result. Both are observable on a calibration station (small current reversals with a reference force sensor and encoder); neither has a source value. A literature search in this session found general presliding-hysteresis work (e.g. [Ruderman, arXiv 2212.05799](https://arxiv.org/abs/2212.05799v2); [arXiv 1610.03461](https://ar5iv.labs.arxiv.org/html/1610.03461)) but no measurement on a small spur gearbox.


## Minimum hardware implied by this audit (for the integrator; not a costed design)

Evidence is simulation only, with the mode-4-like law. Prices are the previous agent's recorded source prices in `revc/force/affordable/prices.csv` (observed 2026-12-16): FIT0483 $11.90 ([DFRobot](https://www.dfrobot.com/product-1433.html)), GM2804 with AS5048A $38.99 ([iFlight](https://shop.iflight.com/index.php?product_id=288&route=product%2Fproduct)), Phidgets 3132 load cell $6.00 ([Phidgets](https://www.phidgets.com/?prodid=223)), ADS131M04 $7.14 ([Digi-Key](https://www.digikey.com/en/products/detail/texas-instruments/ADS131M04IPWR/10448283)). Installed $/finger is the economics investigator's job.

| Architecture | Families supported in both models | Conditions found here | Not supported |
|---|---|---|---|
| A. Geared N20-class motor + series spring + bridge sensor ≥320 SPS with tare and friction compensation | Touch, fragile, hold, track (squeeze in bench) | Sensor ≥~300 SPS (80 SPS retuned: touch and hold only); zero error < 0.5 gf (tare); finger-side friction < ~0.02–0.1 N; friction constants within ±50 % | One-gram (0/8, 0/32) |
| A+dither | As A, plus one-gram on non-relaxing objects | Gear presliding small and damped (bench < ~1 µm, independent < ~5–20 µm); unmeasured | One-gram on relaxing objects; wear/noise of continuous dither unassessed |
| B. Direct-drive gimbal (GM2804-like) + same sensor | All five tested families | Sensor ≥~160 SPS; transmission efficiency ≥~0.9 (one-gram lost at 0.81) | One-gram on some relaxing objects |

What must be measured on the shared station before either model is believed for one-gram: gear presliding compliance and damping (small current reversals against a reference force), finger-side friction, sensor zero and gain. The calib investigator reports (bulletin 17:10) that presliding compliance is identifiable at the station with a 0.1 µm output displacement sensor (estimate/true 0.87–1.27) but not from the finger's own 16 µm/count encoder; damping was not part of that test.

## Which existing conclusions survive

| Existing conclusion (source) | Verdict | Evidence |
|---|---|---|
| Cheap motors with the mode-4 law pass touch and hold (HOLD.md, approach.csv) | **Survives** both models, timestep refinement, ±40–60 % unknown friction, 5× noise, 1 ms latency | converge, perturb, sweep |
| A geared motor without dither cannot make ±1 gf adjustments at 4.5 N (HOLD.md) | **Survives** robustly: ≤3/8 at any presliding in either model | presliding_*.csv |
| Dither recovers one-gram adjustment on a geared motor (HOLD.md, 4/5) | **Conditional**: only if gear presliding is small (bench <~1 µm, independent <~5–20 µm). Unmeasured. | presliding tables |
| GM2804 fails one-gram on relaxing materials | **Survives** in the independent model (same three materials fail) | sweep gm28 gram |
| Bench is numerically trustworthy | **Survives** for pass/fail and energy; **not** for geared one-gram margins below ~1–2 gf | convergence tables |
| Friction compensation is needed for geared tracking | **Survives**: both models 0/8 without it | perturb, sweep |
| "Motor unit spread does not matter, the sensor decides" (adversary bulletin 16:35, gm28) | **Survives** and extends to the geared FIT0483-like motor in the bench (≤2/48 change) and the independent model | perturb, sweep |
| The cheap()-based 95.8 % retention is a price result (README caution) | **Does not survive** (as the README already warns): it keeps the reference sensor; an 80 SPS sensor or a 0.5 gf zero error removes 10–35 passes in the independent model | sweep |


## Failed hypotheses

- *"Bench pass/fail depends on the integration step."* Falsified: 0 flips in 192 outcomes × 3 refinements per motor.
- *"Common random numbers in the one-gram family inflate success."* Falsified in the independent model: 0 of 16 flips after the fix (1 borderline flip before it); geared relative error moves ≤0.71 gf, but those cases fail either way.
- *"Telling the controller the exact cheap-motor friction is what makes cheap motors pass."* Falsified in both models for touch, hold, fragile, squeeze and track: ±40–60 % unknown friction changes ≤2/48 bench outcomes and 0–1 per family in the independent model.
- *"No current sensing (voltage-mode H-bridge) breaks the geared finger."* Falsified in the independent model for touch, hold, one-gram and track (no change). Not tested in the bench (no knob).
- *"A finer encoder fixes geared one-gram."* Falsified in the independent model: 4× finer counts changed nothing (0/8), although a 1 gf step needs only 6.6 µm of motion versus a 16.2 µm count.
- *My own first output-friction run* said 0.1 N of finger friction kills touch (0/8). That was a model bug (sensor inertial term), not physics; after the fix touch passes 8/8 as in the bench.
- *My own claim that an 80 SPS sensor kills hold* (posted 17:1x): only for the 4 kHz-tuned law. Dividing the correction rates by 3 restores touch and hold 8/8 on both motors. Tracking and one-gram remain failed.
- *"Dither is a robust fix for geared one-gram."* Falsified as stated: it depends on presliding, which neither model fixes from measurements.


## Reproduction

```sh
python3 -B -m revc.force.affordable.team.simaudit.converge 8 reference,gm28,micro,hpcb   # heavy: use team/q
python3 -B -m revc.force.affordable.team.simaudit.tabulate revc/out/affordable/team/simaudit/converge_reference_gm28_micro_hpcb_8.csv
python3 -B -m revc.force.affordable.team.simaudit.dither_converge 8 micro
python3 -B -m revc.force.affordable.team.simaudit.perturb 8 micro 0 8   # and 8 16, 16 24 (light chunks)
python3 -B -m revc.force.affordable.team.simaudit.crn
python3 -B -m revc.force.affordable.team.simaudit.presliding bench micro
python3 -B -m revc.force.affordable.team.simaudit.presliding indep micro
python3 -B -m revc.force.affordable.team.simaudit.bristle
for f in touch hold track gram; do python3 -B -m revc.force.affordable.team.simaudit.sensor_rate $f; done
for f in touch hold track gram; do python3 -B -m revc.force.affordable.team.simaudit.output_friction $f; done
for f in touch fragile hold track gram; do python3 -B -m revc.force.affordable.team.simaudit.population $f; done
for f in touch hold track gram; do python3 -B -m revc.force.affordable.team.simaudit.slow_sensor $f; done
python3 -B -m revc.force.affordable.team.simaudit.output_friction gram 0,0.0005,0.001,0.002,0.005
for m in micro gm28; do for f in touch hold track gram; do python3 -B -m revc.force.affordable.team.simaudit.sweep $m $f; done; done
python3 -B -m revc.force.affordable.team.simaudit.rank
for f in touch hold gram; do for d in 50 25 12.5; do python3 -B -m revc.force.affordable.team.simaudit.indep_converge $f $d; done; done
python3 -B -m unittest revc.force.affordable.team.simaudit.test_indep revc.force.affordable.team.simaudit.test_bench
```

Each command runs under `revc/force/affordable/team/run` in under ~60 s except `converge` (about 2.5 min, run through `team/q`). Outputs: `revc/out/affordable/team/simaudit/`.

## Open questions

- Presliding compliance and damping of a FIT0483/N20-class gearbox: no published measurement found in this session. Decides geared one-gram and dither.
- Whether feed-forward of the known request can recover 5 Hz tracking at 80 SPS (retuning alone recovers touch and hold, not tracking or one-gram).
- Whether the bench's undamped Maxwell-slip or the damped LuGre is closer to a real small gearbox (measure ringing after a small current reversal).
- Families 6–9 are absent from both models.
- Driver current-sense availability for the cheap brushed BOM (datasheets not read).

## Next experiments (ranked)

1. Station identification of gear presliding **damping** as well as compliance (extend calib's free-air test to a small current step and fit the ring-down). Both models say it decides geared one-gram.
2. A creep-aware one-gram law for relaxing objects (adversary 17:04 shows the gimbal loses one-gram on delayed-relaxation materials; the independent model agrees).
3. Feed-forward of the known request at 80 SPS to see whether tracking can be recovered with an HX711-class sensor.
4. Report `scorecard` exceptions separately from task failures and set `world.pre`/`hard_share` explicitly in every cheap profile (integrator change to shared code).
5. Repeat the presliding and output-friction sweeps on 48 transfer devices (adversary's population) once a law is frozen.

## Files

Code (`revc/force/affordable/team/simaudit/`): `indep.py` (independent model), `test_indep.py`, `test_bench.py`, `converge.py`, `tabulate.py`, `dither_converge.py`, `perturb.py`, `sweep.py`, `rank.py`, `crn.py`, `presliding.py`, `bristle.py`, `sensor_rate.py`, `slow_sensor.py`, `output_friction.py`, `population.py`, `indep_converge.py`, `__init__.py`.
Outputs: `revc/out/affordable/team/simaudit/` (CSV/JSON per script; `pre_fix_1705/` holds the superseded pre-bug-fix independent-model results).
