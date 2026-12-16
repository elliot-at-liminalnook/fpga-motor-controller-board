# Independent review of the adversary investigation (ADVERSARY.md)

**Reviewer:** independent verifier, 2026-12-16, 18:25–19:05 EST. Every number below is a simulation on the
frozen bench (or on `learn`'s bench copy) or a calculation. None of it is a physical measurement.
Scratch scripts and raw outputs are in `revc/out/affordable/team/verify-adversary/`:
`vrun.py`, `vattack.py`, `vcombine.py`, `recombine.py`, `vgaps.py`, `vfragile.py`, `vdisturb.py`,
`vhonest.py`, `unittest.log` and the CSVs. I edited no investigator files and appended nothing to
their `summary.jsonl` or `creep_builds.txt`.

## Verdict

**The two headline results survive a test the investigator could not run: 64 fresh transfer
devices (T96–T159) that nobody had used.**

| Design | Fresh devices | Result on fresh devices | Investigator's result on 96 devices |
|---|---|---|---|
| Leader (relax, 4.05 N dither, reference cable) | 64 | 99.0% [97.6, 100]; One gram 94% | 98.3% |
| Priced mechanics (2 kN/m spring, 60 N/m flexure) | 64 | 99.5% [98.3, 100]; One gram 97%, completed 46 times against the reference's 33 | 99.8% |

So using transfer for selection did not inflate these scores. The leader also survives
three further attacks I added, on 32 fresh devices:

- reference-population motor unit spread with the law left nominal;
- the investigator's own proposed combined case: wear ×1.2, 1 ms latency, spread, and the cell hysteresis and 0.5% gain residual already in the rig;
- wear ×1.5 with 1 ms latency.

I found no information leak. The investigator's 21 tests pass in 13 s. Every chunk I reran
matched the investigator's CSVs byte for byte.

**Overstated or refuted:**

- The hand rule that the dither must exceed the friction band. The investigator's own passes contradict it.
- The mechanism given for Fragile failing under wear. It is not first-contact overshoot. Every wear failure is the final ±0.01 N window.
- "Passes every protocol floor". Four families are missing and there are 96 devices, not 128.
- Claim 12 (disturbance during the fit) does not carry over cleanly to the priced spec. Its absolute One gram count halves under a slow 0.05 N ramp, although only 2 of 7 reference successes are lost.

## One line per claim

| # | Claim | Verdict | Why |
|---|---|---|---|
| 1 | Leader 98.3% [96.7, 99.5] on 96 transfer devices, every family ≥ 75% | **Reproduced** | Chunk 0 rerun is byte-identical. Recombined CSVs give 98.26% [96.72, 99.50] with 0 exceptions. Fresh T96–T159: 99.0%. |
| 2 | Priced mechanics 99.8% [99.5, 100]; One gram 73 vs 50, Squeeze 88 vs 81 | **Reproduced** | Rerun byte-identical. Fresh 64 devices: 99.5%, One gram 46 vs 33. Econ as priced (k2600_p150): 97.5% on 48, Fragile 89.6%, confirmed from CSVs. |
| 3 | Under wear and latency Fragile is the weak family (first-contact overshoot); fails at wear ×2 | **Numbers reproduced, mechanism refuted** | ×1.35: 96.1%; ×1.5: 95.8%; ×2: 79.0%; 5 ms: 95.4% (from CSVs). On transfer 0–47, all 10 Fragile failures at ×1.5 and all 9 at ×1.35 fail the final ±0.01 N window only, with peak < 0.15 N. The regression device peaks at 0.118 N, well under the limit; it fails on tail error 1.88 gf. Only at 5 ms latency do 6 of 9 failures also exceed the peak. |
| 4 | Without a relaxation fix no cheap design passes One gram | **Reproduced (for designs tried)** | I added the priced mechanics with the plain law (relax = 0) on 80 transfer devices: 94.6% overall, One gram 69% (41 completions vs the reference's 42). 10 of the 14 lost cases are "delayed" objects. "No cheap design" means none of those tried. |
| 5 | relax > gated creep > ungated creep under identical attacks | **Reproduced from CSVs** | All 12 cells recomputed match to 0.1 point (48 devices each). The ordering holds in every row. |
| 6 | The dither must exceed the static band with margin; wear tolerance follows the band/dither ratio | **Overstated** | Arithmetic checks: band 3.055 N (`motors.drives.summary`); ×1.2 gives 1.22, ×1.5 gives 1.13, ×2 gives 1.51. But the relax leader passes with the band above the dither (×1.35 at 1.02, ×1.5 at 1.13). The ungated creep fails at ×1.1 (1.12). There is no single threshold; it depends on the controller. The stated rule that 4 mN of hinge friction "pushes the band past 4.05 N again" is not a valid calculation, because 4 mN is 0.1% of a 4.1 N band. The ×1.1 creep data includes one chunk with 96 simulator exceptions (see claim 15). The two valid chunks still fail: 5 of 17. |
| 7 | A stored zero off by 0.3–0.6 gf collapses Squeeze, then Touch | **Reproduced** | The tareerr0.003 rerun is byte-identical. Squeeze keeps 7 of **14**, not 13. At ±0.6 gf, Touch keeps 1 and 0 of 16 and Squeeze 0. The 7.7 K figure is correct arithmetic (0.3 gf / 39 mg/K), but the tempco is an unverified product-page figure. |
| 8 | Current and encoder cannot observe contact force (twins 9–16 gf) | **Reproduced, with a caveat** | twins.py rerun: hot twin 8.56–10.31 gf with current within 0.08 mA and encoder within 0.012 µm; lumped band 12.5 of 16.2 gf. The kt twin assumes kt is hidden, but back-EMF in free motion could identify it. The friction-band twin is the decisive argument, and the N20's band at a 1 N load (about 1.9 N) is far larger still. |
| 9 | Joint-torque sensing fails on contact location; 1 mm is 2.9% | **Plausible, partly checked** | 1/35 = 2.86% (calc OK). ContactLocation and CantileverLocation tests pass. The ReSkin 1–4 mm figure is not in the arXiv 2111.00071 abstract; I did not read the full paper, so it is not checked. |
| 10 | Sensor tolerance thresholds | **Not rerun; tests pass** | SensorZero, Gain, Hysteresis and Creep pass and compare against hand calculations. Phidgets figures are product-page values, labelled unverified. |
| 11 | Hinge friction on both sides: reference One gram 25 → 14 | **Reproduced, but One gram is unresolved** | Recombined: 89.0% (no fix) and 96.1% (relax). The reference has only 14 One-gram successes, below the protocol's 24, so both retention figures rest on an unsupported family. The absolute counts (24 and 30 vs 14) are the meaningful result. |
| 12 | A push during the relax fit window does not fool it | **Holds for the reference-cable leader; weaker for the priced spec** | My rerun on 16 development devices, same frames for all designs. Leader with 4.05 N dither: 9/9/8/9/8 passes for none, +0.2 N, −0.2 N, +0.05 N ramp, −0.05 N ramp. Priced spec: 12/11/8/**6**/10. Paired against the reference's successes, the priced spec loses 2 of 7 on the +0.05 N ramp and 2 of 8 on the −0.05 N ramp. Small sample, development devices. |
| 13 | Gaps beyond 2 mm break Fragile | **Reproduced; also holds for relax and priced** | My run on 8 development devices. Fragile at 1.7/2.0/2.5/3.5 mm: relax leader 8/7/2/0, priced 7/7/2/0, matching the creep version. Touch also fails beyond 2 mm (leader 3/8 at 2.0 mm; reference 7/8 at 2.0, 0/8 at 2.5). That is outside Touch's protocol range of 0.21–1.70 mm. |
| 14 | wild's trim reproduces on transfer; does not pass One gram | **Not checked** | No time. Light job, left for the integrator. |
| 15 | `common.scorecard` scores exceptions as failures; sibling rebuilds zeroed chunks | **Reproduced** | `common.scorecard` catches every exception, scores 0 and drops the error text. The test ExceptionsAreNotFailures passes. But `creep_wear1.1_s32.csv` (96 errors) is still on disk, and the investigator's own `combine.py` does not exclude or flag error rows: `combine creep_wear1.1` reports 58.4% overall. The report says the chunk was rerun; `creep_builds.txt` logs no rerun of it. |
| 16 | Honesty audit: makers read no hidden truth; relax C++ uses only its own state | **Reproduced** | I read motion.inc: `relax_ff` uses only `set`, `opening`, `elapsed`, its own `move` and law constants. `Servo` sees only `Law` and `Readings`. The learn copy's `plant.hpp` and `measure.hpp` are identical to the frozen ones. Audit on candidate_relax: reads {}, sensitive {tare}. The priced maker (not audited by the investigator) reads `world` at spring.py:14. That read only scales the plant spring; law sensitivity is {tare}. Benign. |

## Details

### Fresh-device confirmation (the strongest check available to me)

`c.devices("transfer", n, start)` is an unbounded seeded population. The investigator's runs, and
every other `team/*` script, use starts 0–80. I ran starts 96, 112, 128 and 144 (64 devices) for both
headline designs with the investigator's code unmodified, writing to my directory. Results are in the
verdict table above. The leader lost 2 One-gram cases (a medium and a hard object) and the priced spec
lost 1 (wu_b). Retention is 99.0% [97.6, 100] and 99.5% [98.3, 100]. The investigator compared three
One-gram fixes and two dither sizes on transfer 0–95. These fresh devices show that choice did not
overfit. This is still 64, not the protocol's 128 fresh pairs on the final population, and still six
of ten families.

### Extra attacks (32 fresh devices, T96–T127; reference One gram 17, so One gram is unresolved)

| Attack | Retention | One gram | Other losses |
|---|---|---|---|
| Leader + motor unit spread (dry, viscous, kt, R, inertia scaled as the reference population; law nominal) | 98.4% [95.7, 100] | 16/17 | Squeeze 1 |
| Priced + spread | 100% | 17/17 (23 absolute) | none |
| Priced + spread + wear ×1.2 + 1 ms latency | 97.7% [95.5, 99.5] | 17/17 | Fragile 2, Squeeze 2 |
| Priced + spread + wear ×1.5 + 1 ms latency | 94.7% [90.2, 98.5] | 14/17 (82%) | Fragile 2, Squeeze 2 |

Why this matters: in every headline run the N20 plant constants are the same on every device
(`motors.drives.configure` builds `world` from the catalogue only; dry 1.559 N, kt, R identical on
T00 and T01). The law therefore matches the plant exactly. The reference, by contrast, varies per
device. That is a modelling optimism, not a leak, and the spread runs show it does not change the
result. Unit spread does eat into the wear margin: a unit at ×1.28 friction that wears ×1.35 is
at ×1.73. That supports the investigator's "dither from the measured band" proposal over a fixed 4 N.

### Claim 3: the Fragile mechanism

`vfragile.py` re-runs Fragile for the priced spec on transfer 0–47 and classifies each failure by
criterion (`jobs.grade`). At wear ×1.35 and ×1.5, every failure is `final_window` only: the tail error
exceeds 0.01 N, the peak stays below 0.15 N, and the release is clean. On the regression device (dev 5,
hard), new: peak 0.112 N, tail 0.35 gf, settles at 256 ms. Worn ×1.5: peak 0.118 N, tail **1.88 gf**,
never settles (498 ms). The test pins the peaks, which are not what fails. Suggested fix: pin
`tail_worst_gf` and `settle_ms` in `PricedMechanicsFragileWear`, and describe the mechanism as a final
hold that does not settle within ±1 gf (probably stick-slip at the larger band), not as overshoot.
The 5 ms latency case is different: 6 of 9 failures also exceed the peak.

### Claim 6: the dither rule

The investigator's data, with band = 3.055 N × wear and contact-referred dither:

| Controller | Dither | Wear | band/dither | One gram |
|---|---|---|---|---|
| ungated creep | 3 N | ×1.1 | 1.12 | fails (5/17 on valid chunks) |
| ungated creep | 4.05 N | ×1.35 | 1.02 | 80%, passes |
| relax | 3 N | ×1.35 | 1.37 | 68%, fails |
| relax | 4.05 N | ×1.5 | 1.13 | 92%, passes |
| relax | 4.05 N | ×2 | 1.51 | 24%, fails |

The ratio orders cases within one controller, but there is no common threshold. "Must exceed the band"
is false for relax, which passes at 1.13. Report it as an empirical per-controller margin, not as a
hand rule. The hinge-friction effect needs a different explanation: 4 mN at the pad is not
comparable to a 4 N gear band.

### Claim 12: disturbance on the recommended spec

The investigator tested the 3 N, reference-cable relax design. The recommended frozen spec is the priced
mechanics with 4.05 N dither, and it scores 12 of 16 undisturbed on these development devices. It drops
to 6 with a +0.05 N ramp over 0.15 s (a fake relaxation) and to 8 with a −0.2 N pulse. Paired against
the reference on the same frames, it loses 2 of 7 and 2 of 8 reference successes on the ramps. The
4.05 N reference-cable leader loses at most 1. This is 16 development devices and needs a transfer-sized
rerun. It is enough to say that claim 12 has not been shown for the priced spec.

### Hygiene items (no effect on headline numbers)

- `combine.py` should refuse or flag rows with a non-empty `error` column. Delete or rename
  `creep_wear1.1_s32*.csv` and rerun that chunk; the report says it was rerun, but the log does not show it.
- `symmetric.py` uses `common.scorecard`, the exception-swallowing helper the investigator warns about.
  Use `strict_scorecard`.
- Headline wording: "passes every protocol floor" should read "meets the 90% mean and 75% per-family
  floors for the six implemented families on 96 devices". Families 6–9 are unresolved, and the protocol
  needs 128 fresh pairs after nomination.
- Claim 13 in the JSON says "Leader"; the investigator's gap run used the ungated creep candidate. My run
  shows the relax leader and the priced spec behave the same.
- The priced law is given the flexure stiffness exactly (`law.guide = world.guide_k = 60`) and there is
  no flexure tolerance. That is fine as a design constant, but a ±20% flexure tolerance is untested.

## What this review does not cover

- Families 6–9, physical hardware, cell compliance, and dither wear and noise. These are the investigator's own gaps.
- Claim 14 (wild trim), the sensor sweep in claim 10 beyond its tests, the geometry runs, and the ReSkin full text.
- The C++ beyond `motion.inc`, the `control.hpp` structure and diffs of `plant.hpp` and `measure.hpp`.
- The extra attacks use 16–64 devices, not the 128 the protocol requires for a final comparison.

## Reproduction (from the repository root; all light jobs, each under 30 s)

```
V=revc/out/affordable/team/verify-adversary; R=revc/force/affordable/team/run
RTIMEOUT=170 $R python3 -B $V/vrun.py creep r_dith1.35 96 16      # also 112 128 144; priced k2000_p60_d4
$R python3 -B $V/vcombine.py creep_r_dith1.35 96 112 128 144
RTIMEOUT=170 $R python3 -B $V/vattack.py lspread 96               # pspread pcombo pcombo15 pplain; starts 96 112 (pplain also 0 16 32)
RTIMEOUT=170 $R python3 -B $V/vfragile.py k2000_p60_d4_w1.5 k2000_p60_d4_l5 k2000_p60_d4_w1.35
RTIMEOUT=170 $R python3 -B $V/vdisturb.py 0.05 ramp 0.15          # also 0, 0.2, -0.2 pulse; -0.05 ramp
RTIMEOUT=170 $R python3 -B $V/vgaps.py
$R python3 -B $V/vhonest.py
$R python3 -B -m unittest revc.force.affordable.team.adversary.test_adversary
```
