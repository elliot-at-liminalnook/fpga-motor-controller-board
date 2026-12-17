# Freeze v2: nomination before any final run

Written 2026-12-16 19:30 EST by the v2 freeze engineer, before the v2 final population
exists (its seed derives from the integrator's v2 freeze commit). All numbers are
**simulation** on the v1 frozen single-finger snapshot (team/final/bench.py, build `sim`
98b282da...) or on manip's reduced two-finger model. No physical measurement exists for any
of these designs. The v1 freeze (team/final/) is untouched and imported read-only.

PRIMARY: V2_priced

**Takeaway.** V2_priced is v1's P_priced made deployable and priced end to end: a cheap cast
face instead of the unpriced reference face, unit-to-unit spread in the plant, and only the
station and tare constants a real unit could measure. On the 48 pre-freeze devices it keeps
94.8 % [91.4, 97.6], the same as the v1 anchor (94.8 %) and within noise of every
investigator component it combines. It is the primary because it is the most honest model of
a built unit, **not** because it scores higher. The FIT0483 route (V2_fit0483) loses
ground once spread is added (91.2 %, One gram 67 % of 21); no investigator had run that
combination before.

The runner reads the `PRIMARY:` line above. The integrator chose the primary in the freeze
brief; the pre-freeze checks below did not change it.

## Terms

- **Retention**: the protocol's mean over families 1, 2, 3, 4, 5 and 10 of the fraction of the
  reference's successes the candidate also achieves. "29/21" means 29 candidate successes
  against 21 reference successes (unconditioned counts); "kept" is the conditioned fraction.
- **Unit spread**: each simulated unit gets its own motor constant, winding resistance,
  friction (Coulomb and load-proportional), take-up, spring rate, current-sense gain/zero and
  load-cell gain/zero/non-linearity, drawn from calib's truth.SPREAD (calib's assumed
  tolerances, not measurements).
- **Station gain point / breakaway / self-test**: the factory steps that set the unit's own
  constants (below). **Free-air tare**: zero force requested in free air, the cell reading averaged.

## Candidates (team/final2/candidates.py), each `case, condition -> (profile, engine)`

| Name | Drive and sensing | Face | Plant | Calibration written to the unit | Origin |
|---|---|---|---|---|---|
| **V2_priced** | v1 P_priced: N20 10:1 + 10:1 capstan + MT6701, 3 N dither, Phidgets-like cell, 2 kN/m linear spring, 60 N/m flexure, relax=1 | `DRUM_DS30_CUSHION`: cast Dragon Skin 30 drum, 0.5 mm membrane, 2 % pre-stretch (104 N/m calc), 0.25 mm printed gap, puck bottoms on a 1.5 mm DS30 cushion over a domed backing (ramp 0.35 mm); face's own per-unit face stiffness (lognormal 0.15) and gap (sd 0.05 mm) spread | calib truth.SPREAD drawn per device (spread/arms.py `draw`, salted per-device generator, deterministic) | station gain point (`load_scale`), settled power-up breakaway Coulomb (`coulomb`), calib2 station self-test `sel` picks traction in {nominal, 0, 0.5 nominal}, free-air tare on the plant as used | v1 P_priced; face 19:08/19:17 (faces.py); spread 18:51 (arms.py arm e); calib2 19:14/19:20 (recipes.py `pick`, `SETTINGS`) |
| **V2_fit0483** | FIT0483 100:1 + retrofitted 12-bit motor-shaft encoder (4096 counts/turn) + 10 N dither + the same cell, spring, flexure, relax=1 (econ `micro_lean_enc`, $114.54) | same | same | same recipe (the drive's own 10 N dither, not 3 N) | tier100 18:55/19:16 (sim.py `drive("micro", 10., 4096)`) + the above |
| **V1_P_priced** | v1 P_priced, unchanged (continuity anchor) | reference | no spread | free-air tare only | team/final/candidates.py |
| **V2_priced_refface** | as V2_priced | **reference face** | same spread | same recipe | isolates the face's cost; on 'bench' it is calib2 `sel` exactly (test T5) |

Vendored investigator code (byte-identical except import lines, sha256 in VENDOR.sha256, checked
by test T1): calib/truth.py, calib/station.py, calib/identify.py, spread/arms.py,
calib2/recipes.py, face/faces.py, manip2/model2.py, families2.py, fingers2.py.

### Calibration and information rule

The law constants that differ from the nominal design are exactly `load_scale`, `coulomb`,
`traction` and `tare` (test T4). Each is a procedure output: the station reference cell
against the unit's own command, the unit's own encoder during breakaway, the station
reference cell's ripple during the self-test, and the unit's own cell in free air. No law
constant is copied from the hidden plant (T4 checks equality with the recomputed procedure
outputs and inequality with the hidden friction and motor values).

**Honesty audit** (team/adversary/honesty.py, development device 0, 19:25,
revc/out/affordable/team/final2/honesty.log). Hidden-field reads while building V2:
`world` at bench.py:73 (snapshot wrap copies the plant to the C++ bench), spring.py:14 (the
plant keeps its relative build spread, as v1), v_arms.py:74 (spread applied relative to the
plant); `material`/`index` at v_faces.py:265 (per-unit face spread, plant); `seed`/`index` at
v_truth.py:45 (salted spread generator, plant); `index` at candidates.py:91/99 (noise
generators of the station measurements, as calib2); `controller`/`tables` at bench.py:74/147
(simulator plumbing). All are plant or simulator side; none feeds a law constant directly.
Law keys sensitive to hidden truth: `coulomb`, `load_scale`, `tare`, which are the three measured
constants (v1 P_priced: `tare` only). The audit is a tripwire, not a proof (it cannot see
information passed through module globals).

**Tare in the pose of use.** The bench has no pose change and no temperature drift between
tare and use, so a tare on the plant as used is the per-approach tare in the pose of use.
The run assumes the procedure is followed. It cannot show what happens when it is not:
attack2 18:57/19:05 shows that a stale tare after +20 K, or a 22° pose change, FAILS.

**Commissioning versus condition.** Calibration runs on the new unit. `wear135` (gear dry and
per_load friction ×1.35, v1 definition) is applied afterwards with constants not re-identified;
only the tare is retaken (test T6).

## Conditions

| Condition | Who | Why |
|---|---|---|
| bench (headline) | all four | v1 default; cheap gears inherit the reference gear's presliding |
| wear135 | V2_priced only | sensitivity to drifted friction without re-identification; reference aliased to bench (v1 convention) |

## Pre-freeze checks (development 0–23 and choice 24–47; transfer, v1 final and v2 final never touched)

Serial runs through team/q, 0.47 s per device-run. Simulator exceptions: **0** in every row,
trips 0, new peak hazards 0. Logs: revc/out/affordable/team/final2/precheck_{dev,choice}.log,
pooled table check/pooled48.txt.

| Design (bench unless noted) | dev 24 | choice 24 | pooled 48 [95 % CI by pair] | One gram 29/21-style, kept | Squeeze kept |
|---|---|---|---|---|---|
| **V2_priced** | 95.8 % | 93.9 % | **94.8 [91.4, 97.6]** | 29/21, 81 % | 90 % |
| V2_priced wear135 | 93.1 % | 93.9 % | 93.4 [89.9, 96.5] | 26/21, 81 % | 90 % (Fragile 96 %, Track 94 %) |
| V2_fit0483 | 93.3 % | **89.3 % FAILS** | 91.2 [86.5, 95.0] | 24/21, **67 %** | 85 % |
| V1_P_priced | 94.2 % | 95.4 % | 94.8 [91.2, 98.3] | 30/21, 76 % | 95 % |
| V2_priced_refface | 91.0 % | 97.6 % | 94.3 [91.4, 97.2] | 31/21, 81 % | 87 % |
| diag: face only (P_face) | 97.5 % | 95.4 % | 96.4 [93.2, 98.8] | 28/21, 86 % | 95 % |
| diag: FIT0483 priced only | 95.8 % | 97.8 % | 96.8 [93.9, 99.2] | 30/21, 86 % | 97 % |

One gram (21 reference successes) and Squeeze on one population (19–20) are below the
protocol's 24, so those families are UNRESOLVED here, not failed. Self-test picks: V2_priced
`e` 43, `e_tr0` 5; breakaway fallbacks 0.

**Within noise of the investigators' component results** (different populations, so only
overlap of intervals is checked, not equality):

| Component | Investigator (population) | Here (pooled 48) | Verdict |
|---|---|---|---|
| spread + station + `sel`, reference face | calib2 19:20: 95.3 % [93.6, 96.9] (192 transfer) | V2_priced_refface 94.3 % [91.4, 97.2] | within noise (−1.0 pt) |
| face DRUM_DS30_CUSHION, no spread | face 19:17: 96.9 % [94.5, 98.8] (64 transfer) | 96.4 % [93.2, 98.8] | within noise |
| FIT0483 priced, no spread | tier100 19:16: 97.9 % [95.8, 99.5] (64 transfer) | 96.8 % [93.9, 99.2] | within noise |
| V2_priced (combined) | none ran it; expected ≈ calib2 sel (95.3 %) | 94.8 % [91.4, 97.6] | within noise of calib2 |

Bit-identity of the investigator code: V2_priced_refface on 'bench' equals calib2
`recipes.build(case, ('sel',))` profile exactly (T5); V1_P_priced equals v1 P_priced in
profile and in every readout sample (T2).

**What these checks do not cover.** 48 devices cannot resolve One gram (21 reference
successes). The face model has no material creep beyond a Kelvin-Voigt dashpot (FACE.md). The
spread tolerances are calib's assumptions. Thermal drift, pose change and contact slip in the
relax fit window (indep2 19:15) are not modelled in this run.

## Families 6–9 (reduced two-finger model, labelled as such)

manip2's faithful P_priced finger `pp_tilt_gl` (2 kN/m spring, 3 N dither, 1.95 mN cell
hysteresis, 60 N/m flexure, 22° tilt, manip GEAR_LAW: ki 5, 10 N/s carry, 0.3 N deadband)
against manip's `ref` finger on 128 fresh objects drawn with the v2 seed (manip_final2.py).
It is **not** the C++ bench and **not** the V2 candidates (no relax, spread, station or face).
Smoke, development seed 5, 32 objects: mean 0.979 [0.95, 1.0], 32 s.

## Runtime (estimate)

6 parts × 256 devices × 0.47 s ≈ 2.0 min each (12 min), families 6–9 128 objects ≈ 2.2 min,
tests and merge ≈ 1 min: **≈ 15 min**, every queued chunk under 5 min, serial (no pool).

## Deviations from the brief

- The face includes face's own per-unit face spread (device_face), as face scored it; the
  brief named only calib's spread.
- V2_fit0483 keeps its own 10 N dither in the calibrated law (spread arm e fixes 3 N for the
  N20 only). Breakaway and the self-test run unchanged on the FIT0483; nobody tuned them for it.
- Per-approach tare is modelled as a tare on the plant as used (identical in this bench).
- The final run is split into six device parts plus families 6–9 and a merge, to keep each
  queued job under 5 min (team rule); the grading is v1's `compare` unchanged.

## Auditor changes, 2026-12-16 19:40-19:50 EST (before any final run; the PRIMARY line is unchanged)

The independent audit changed two things in candidates.py, added a test, and froze six
data files. All numbers below are **simulation** on the same 48 pre-freeze devices
(development 0-23, choice 24-47).

1. **The station saw the test object.** The station gain point (spread `station_gain`, which
   presses a stop 0.3 mm away) inherited the device's whole test object. calib2's self-test
   replaced only `pad` and `load_mass`, so it still pressed with the test object's deflection
   exponent (`power`) and viscoelastic relaxation (`g1..g3`, `t1..t3`: wu_a, wu_b, delayed). A
   real station never holds the object the unit will later be scored on. Fix:
   `candidates.STATION_OBJECT` replaces every test-object contact field from bench/world.def
   with the station's own stop for the station procedures. The stop is linear (power 1),
   0.2 mm at 1 N (calib2's value) and has no relaxation. These values are a design decision
   with no reference. Breakaway and the free-air tare are in free air and are unchanged. With
   inherited fields, 2 to 4 of the 48 self-test picks depended on which station values were
   used. The load_scale changed by at most 0.15 %. The 5 gf pick threshold was chosen on
   calib2's TRAIN set with the inherited fields; nobody re-chose it for this stop.
2. **Face spread was not fresh per population.** faces.device_face keys its generator on
   (material, index), and material = PADS[index % 8], so device i got the same face draw in
   every population, the v2 final included. `candidates.device_face` uses the same formulas
   and constants, but its key also includes `case.seed`.
3. **Tests.** T9 swaps every test-object contact field with another material's and requires
   the deployed law to stay the same. It also plants calib2's station view
   (`station_object=None`) and confirms that this does change the law. T5 now checks calib2
   equality with `station_object=None`. T4 recomputes the gain point on the station stop.
   test_final2 runs 9 tests.
4. **Frozen paths.** run_final2.sh also freezes revb/profiles.json, revc/reference/{pnr.json,
   stage-prices.csv, stage-switches.csv} and revc/force/evidence/{grip_search,harmonics}.csv.
   The Python side reads these at run time (found by tracing a run with an audit hook).

Pooled 48-device results after the changes (V1_P_priced and the diagnosis arms are unchanged):

| Design | before | after [95 % CI by pair] | One gram cand/ref, kept | Squeeze kept | self-test picks |
|---|---|---|---|---|---|
| V2_priced bench | 94.8 | 95.2 [92.1, 97.8] | 30/21, 86 % | 90 % | e 43, e_tr0 5 |
| V2_priced wear135 | 93.4 | 91.9 [87.6, 95.7] | 25/21, 76 % | 90 % | e 43, e_tr0 5 |
| V2_fit0483 bench | 91.2 | 92.8 [88.6, 96.1] | 24/21, 71 % | 87 % | e 45, e_tr0 3 |
| V2_priced_refface bench | 94.3 | 93.6 [90.8, 96.5] | 31/21, 81 % | 87 % | e 43, e_tr0 5 |

Every change is within noise. On choice 24-47 alone, V2_fit0483 is now 90.9 % and
INCONCLUSIVE, where it had been 89.3 % and FAILS. It is still the weakest bench arm.
Exceptions, trips and new peak hazards were all 0. Logs are in check/*_V2_priced-V2_fit0483-V2_priced_refface/.

## Integrator decision, 19:45 EST, before any v2 final run

I accept the auditor's three fixes: the station uses its own stop, not the test object; face spread is
seeded per population; and the six data files are frozen. The primary stays V2_priced, headline
condition 'bench'. The v2 final runs once on the commit containing this paragraph. Its hash is posted to
the bulletin first.
