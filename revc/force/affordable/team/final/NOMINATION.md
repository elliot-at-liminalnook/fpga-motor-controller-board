# Final candidate set: nomination before any final run

Written 2026-12-16 18:24 EST by the freeze engineer, before the final population
existed. All numbers are **simulation** on the frozen single-finger bench or its
frozen snapshot. No physical measurement exists for any of these designs.

PRIMARY: P_priced

**Takeaway.** The priced mechanics (linear 2 kN/m spring and a 60 N/m steel
flexure pivot) cost nothing measurable against the leader on reference
mechanics: −0.3 to +1.2 points on every check. P_priced is therefore the
primary, because it is the design econ actually priced. One reading of the
floor rule disagrees; see "Rule check" below. The integrator should overrule
it before committing if that reading is meant. The runner reads the `PRIMARY:` line above.

## Rule (integrator, freeze brief)

Nominate P_priced if its six-family mean retention is within 2 points of
P_leader_relax and no family drops below 75 % on the pre-freeze checks.
Otherwise nominate P_leader_relax and say that its mechanics are not the priced ones.

## Rule check (development 16 and choice 24; transfer and final never touched)

Retention means the protocol's mean over families 1, 2, 3, 4, 5 and 10 of the
fraction of the reference's successes that the candidate keeps. "kept a/b"
means the candidate kept a of the reference's b successes. The 95 % CI is a
bootstrap over whole pairs of devices. Simulator exceptions: 0 in every run below.

| Check | P_priced | P_leader_relax | Δ (points) | Lowest P_priced family |
|---|---|---|---:|---|
| dev 16, bench (inherited presliding) | 0.917 [0.856, 0.976] | 0.905 [0.840, 0.964] | +1.2 | One gram kept 4/7 = 57 % (leader also 4/7) |
| dev 16, rigid | 0.990 [0.969, 1.000] | 0.988 [0.964, 1.000] | +0.2 | Fragile 15/16 = 94 % |
| choice 24, bench | 0.953 [0.894, 1.000] | 0.954 [0.891, 1.000] | −0.1 | Squeeze 17/19 = 89 % |
| choice 24, rigid | 0.982 [0.951, 1.000] | 0.985 [0.944, 1.000] | −0.3 | Squeeze 17/19 = 89 % |

- **The mean criterion is met everywhere:** |Δ| ≤ 1.2 points < 2 points.
- **The floor criterion fails in one cell only.** It is One gram on 16 development
  devices under 'bench': 4 of 7 kept (57 %). The reference succeeded only 7 times
  there. The protocol calls a family with fewer than 24 reference successes
  unresolved, not failed. P_leader_relax fails the same cell **identically** (4/7),
  so the priced mechanics did not cause it, and falling back to the leader would
  not satisfy the floor either.
  Pooled over development 16 and choice 24 under 'bench', One gram kept is 14/18
  = 78 % for P_priced and 13/18 = 72 % for P_leader_relax.
- Decision: the floor is applied as the protocol applies it (families with ≥ 24
  reference successes; none fails), so **P_priced**. **Integrator:** if you meant
  the floor to apply literally to every family in every check, change the
  PRIMARY line to `P_leader_relax` before committing. Its mechanics are then the
  reference's progressive cable and hinge, which are **not** the priced ones.
  Every candidate runs every condition in the final plan anyway, so the primary
  only decides which result is headlined.

## Candidates (team/final/candidates.py), each `case, condition -> (profile, engine)`

All use priced sensors and catalogue or nominal constants only. The one
per-device constant is the declared **free-air tare**: the controller is asked
for zero force in free air and the priced reading is averaged. It is measured on
the device after the mechanics and the plant condition are applied.

| Name | Drive | Sensor / procedure | Mechanics | Law | Snapshot | Origin |
|---|---|---|---|---|---|---|
| P_priced | N20 10:1 + 10:1 capstan + MT6701 motor-shaft encoder, dither 3 N | Phidgets-like cell (memory 0.00195 N, beta 1.005), free-air tare | `spring.cable(q, 2000., 0.)`; flexure pivot world guide_k = 60, output_dry = 0, law guide = 60 | mode 4 + relax = 1 | sim (learn copy) | motors 17:50, adversary attack.py SENSOR/free_air_tare, mech 17:35 (spring), mech 17:30 + sweep.py M2_flexure60 (pivot), learn 17:49/17:55 |
| P_leader_relax | same | same | reference cable, face and hinge as the bench gives them | mode 4 + relax = 1 | sim | adversary 17:10/18:02, learn 17:55 |
| C_creep | same | same | reference | mode 4 + gated creep (creep_ki 1600, creep_max 0.001, creep_vfc 1.5, creep_vmin 0.0002) | sim_creep (control copy) | control 17:44/17:57 |
| C_fit0483 | FIT0483 100:1 + retrofitted 12-bit motor-shaft encoder (4096/turn), dither 10 N | same | reference | relax = 1 | sim | motors 17:50 |
| C_gm28 | GM2804 direct + AS5048A, dither 0.3 N | same | reference | relax = 1 | sim | motors candidates.py 'gm28 dither 0.3 N' |
| C_bench_cheap | `common.cheap(case, 'gm28')` | reference **perfect bridge**, no tare | reference | frozen mode 4 | frozen lab.engine | the session start; not a priced design |

## Plant conditions (applied to the device plant; tare measured afterwards)

| Condition | Reference | Candidates | Why |
|---|---|---|---|
| bench | frozen generator | frozen generator; cheap gears inherit the reference gear's presliding (pre, hard_share) where drawn | default |
| rigid | unchanged | pre = 0, hard_share = 0 | The presliding values were drawn for the reference gearbox. For the cheap gears they are an unmeasured inherited assumption, and rigid stick is the rigid-stick case (FAVOURABLE to dithered candidates, see audit) (MOTORS.md section 4). All investigators' leader numbers are under this condition. |
| hinge4mN | output_dry = 0.004 N | output_dry = 0.004 N (overrides P_priced's frictionless flexure: pessimistic) | shared output-hinge friction (adversary symmetric.py) |
| wear135 | unchanged (wear not modelled) | gear dry and per_load × 1.35, law constants not re-identified | adversary creep.py 'wear1.35', learn 17:49 |

## Pre-freeze check against investigators' posts (development 16, no tuning)

| Candidate | bench | rigid | Posted (population) | Agreement |
|---|---|---|---|---|
| P_leader_relax | 0.905, One gram 4/7 | 0.988, One gram 7/7 | learn 17:55: rigid 0.988, 28/29 (dev 64) | rigid matches. test_final T3 reproduces learn's dev 0–3 results bit for bit |
| C_creep | 0.917, 4/7 | 0.988, 7/7 | control 17:44: rigid 0.988 (dev 64); control 17:53: presliding 0.959, 23/29 | rigid matches (T6 reproduces control's dev 0–2). Bench 4/7 vs 23/29 is within noise on 7 cases (P(≤ 4 of 7 at 0.79) ≈ 0.15) |
| C_fit0483 | 0.929 | 0.964 | motors 17:50 with creep: 0.925 / 0.958 (dev 24) | within one device. Note: here with relax, not creep |
| C_gm28 | 0.940 | 0.988 | motors 17:24/MOTORS.md: 0.958 presliding / 0.992 rigid (dev 24, no creep/relax) | within one device |
| C_bench_cheap | 0.964 | 0.917 | mech 17:35: dev 16 0.964 | exact |
| P_priced | 0.917 | 0.990 | mech 17:35 (gm28 + 2 kN/m: dev 16 0.976); econ priced_sim used 2.6 kN/m and a 150 N/m pivot with the tare measured before the spring | not directly comparable. No discrepancy claimed |

Other development-only dry runs of the full plan (all conditions, 16 devices) are in
`revc/out/affordable/team/final/precheck/dryrun_full_development16/`. Under the
shared hinge, the **reference** falls to One gram 3/16. Under wear135, P_priced
kept 5/7 One gram and lost one Track. Note: the `verdict` strings in the
precheck reports predate a correction to the verdict rule (18:21). The rule now
applies floors only to families with ≥ 24 reference successes and calls the rest
unresolved. Means and counts are unaffected.

## Builds and provenance

- Snapshots copied 18:06 EST, byte-identical to team/learn/sim (learn build
  203eabbf446ba89e99be9e52) and team/control/sim (control build
  590fea37f5a6b2238449b51d). sha256 in SOURCES.sha256 (test T1).
- Final builds: `sim` **98b282da5ecf14ed91053819**, `sim_creep` **2074b2317d9e40ba93907718**
  (revc/out/affordable/team/final/build/). The runner refuses other hashes.
- With relax = 0 and creep off, both snapshots are bit-identical to the frozen
  bench on mode 4 profiles (test T2: devices 0, 2, 4, 5; families 1, 3, 5, 10;
  cheap gm28 and the leader drive). T7 checks that relax = 1 does change a
  trace, so T2 is not vacuous.
- `drives.py` is a vendored copy of team/motors/drives.py (sha256 d9433b9f...).

## Honesty audit (team/adversary/honesty.py; output in revc/out/affordable/team/final/honesty.txt)

- No candidate reads gap, material, seed, index or tables.
- P_priced reads `world` at spring.py:14: `spring.cable` scales the **plant's**
  series stiffness, keeping the device's relative build spread. The controller
  gets only the nominal 2000 N/m.
- Under wear135, candidates.py:100 reads `world` to scale the **plant** friction.
  The law is not re-identified, by design.
- law_sensitivity: only `tare` changes with hidden plant truth. It is the
  declared free-air procedure on the priced sensor.
- C_bench_cheap and the reference are clean.
- The audit cannot see module globals or files (its own caveat).

## Deviations from the freeze brief

1. Gated creep was **not** ported into the learn snapshot. It runs on a second
   snapshot (`sim_creep`), as the brief allows.
2. Leader dither is frozen at **3 N** (adversary, learn, control and the brief), not
   motors' recommended 4 N.
3. P_priced uses **60 N/m** for the pivot (mech's scored value; brief ≤ 60–100).
   The compliant face is still the reference's: nobody priced a face change into the bench.
4. The tare is measured after all mechanics and conditions. econ priced_sim measured it before adding the spring.
5. The full plan runs all four conditions for all six candidates (estimated 17 min,
   under the 40 min budget), rather than the reduced plan.
6. Families 6–9 use manip's **new reduced model**: variants `ref` and `lead_tilt`
   only. They use the development object namespace with the commit seed, because
   manip's `objects()` has no final namespace. They do not distinguish relax, creep or
   priced mechanics.
7. A peak-force hazard is a candidate peak over the protocol limit (Touch 2 gf,
   Fragile 0.15 N, Squeeze 4.4 N) where the reference stayed under it. A second
   count records peaks more than 1.2 × the reference peak + 0.05 N.
8. Any simulator exception makes a verdict INVALID. Exceptions are counted, never
   scored silently as task failures.

## Integrator decision, 18:35 EST, before any final run

- **The primary stays P_priced.** The freeze brief's floor check meant families
  that PROTOCOL.md can score: at least 24 reference successes. One gram had 7 on
  development 16, so it was unresolved, not failed. P_leader_relax kept the same
  4 of 7 there. Pooled development 16 + choice 24 under bench, One gram kept is 14/18
  (P_priced) against 13/18 (leader). The development-16 dry run under wear135
  (0.942 against 0.964) was not one of the four checks named in the brief. It is
  disclosed here because it falls outside the 2-point margin.
- **The headline condition is 'bench'** (the frozen generator default), not
  'rigid'. Rigid stick favours the dithered candidates (audit issue 4). The other
  conditions are reported as sensitivities.
- The final run happens once, on the commit that contains this paragraph. Its
  hash is posted to the bulletin before the run.
