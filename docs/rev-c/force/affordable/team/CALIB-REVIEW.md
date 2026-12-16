# Independent review of CALIB (calibration station and system identification)

Reviewer: independent verifier, 2026-12-16, 17:41–17:55 EST. Scratch scripts and
logs: `revc/out/affordable/team/verify-calib/`. No investigator code or output was
edited. All numbers here are **simulation** on the frozen bench unless labelled otherwise.

## Verdict

**The main result holds. One mechanism claim is refuted. Two supporting claims are overstated.**

- **Holds:** on the gm28 bench, the per-unit force-sensor gain is the constant that
  matters. Station gain reaches the oracle at about 92.5%. One gram stays below the
  75% floor whatever constants are stored.
- **Refuted:** the claim that the series spring causes the 0.54 breakaway bias on
  the N20 capstan candidate. Making the spring 1000 times stiffer, or removing it,
  leaves the ratio at 0.54. The real cause is the test sequence. The finger is still
  coasting backwards at about 200 mm/s when the reverse leg starts, so the reverse
  "breakaway" reads about zero current, and halving the forward-minus-reverse
  difference halves the friction. The forward leg alone reads 1.03 × true.
- **Overstated:** the geared breakaway accuracy ("hpcb 1.04 (0.85–1.08)"). That
  figure comes from `wear.py`. The geared retention runs use a different encoder
  threshold, and there the estimate reads a median of 1.2 × true (range 0.88–2.62).
  On one worn unit the test never broke away and returned NaN. The NaN was written
  into the controller, and that unit failed all six families.
- **Not covered:** every simulated breakaway test drives the tip 30–115 mm in free
  air. A finger has at most 8 mm of driven travel (PROTOCOL.md).

Leak audit: no controller or estimator reads hidden truth. `identify.py` sees only
station records. The breakaway ramp peak now uses nameplate friction. The population
correction is fitted on train devices only. Scoring is per whole device on
development devices only.

Tests: `python3 -B -m unittest revc.force.affordable.team.calib.test_calib` ran
18 tests, all passing (rc 0). Most of these tests are regressions on saved CSV files.
Two tests had their tolerances widened, and the report says so.

## One line per claim

| # | Claim (short) | Verdict | Why |
|---|---|---|---|
| 1 | Per-unit gain is the only constant that matters on gm28; reaches oracle (92.5%) | **reproduced** | 20 of 96 devices re-simulated (8 arms each): 160/160 rows identical. Summary recomputed from the CSVs matches. |
| 2 | Calibration does not make bench finger a 90% match; One gram 53–60%, set by drive | **reproduced** | Recomputed: family 3 retains 13/22 with nameplate plant and 13/22 with all-oracle (48 dev.). 45 reference successes on 96 devices, so the family is supported. |
| 3 | Zero error < 4.9 mN, gain error < 2%; aim for 1% | **reproduced** | tolerance CSVs match the quoted counts. The hand tests pass. Only 8 devices, and each sweep varies one field. |
| 4 | Identification accuracy vs station time | **reproduced** (from saved outputs) | Matches summary.json (0.5 s: gain 0.14%, N/A 4.1%, Coulomb 73% vs 38% spread). Idle tare recomputed at 0.169 mN rms. |
| 5 | Per-unit gain unnecessary at ~1% sensor spread; candidate 85.2% without station | **reproduced** (from saved outputs) | Hold-prediction test passes (0–1 disagreements). Candidate s0.1 beta: mean 1.0048, sd 1.18% (matches the quoted "1.2% around 0.5%"). |
| 6 | Geared: per-unit Coulomb matters; breakaway recovers wear losses; est/true hpcb 1.04 (0.85–1.08) | **overstated** | Retention numbers reproduce (8-device re-run identical). The estimate accuracy does not describe the runs that produced them: in `geared.py` the median is 1.2, range 0.88–2.62, plus one NaN. See detail B. |
| 7 | Candidate: station gain + corrected breakaway 90.9% vs oracle 91.6% | **reproduced** | Train fit and 8 dev devices re-run identical. Recomputed 90.9% [87.2, 94.7] and 91.6%. Family 3 has only 22 reference successes (<24), so it is **unresolved** under PROTOCOL.md rather than "below the floor". The correction is needed only because of the artifact in claim 8. |
| 8 | Cause of breakaway bias is the 2.6 kN/m series spring | **refuted** | The ratio stays 0.54 with spring 2.6 kN/m, 26 kN/m, 260 kN/m and 2.6 MN/m, and with no spring and no pivot. Cause: the reverse leg starts while the finger is still moving. See detail A. |
| 8a | Threshold sweep 0.70–1.12 at 30k counts; `breakaway_spring` median 0.94 (0.79–1.26) over 16 devices | **plausible-unreproduced** | No script in calib/ produces these figures. My re-run on 16 dev devices gave 30k counts 0.97 (0.72–1.57), `breakaway_spring` margin 1.5: 1.04 (0.76–1.65), margin 2.0: 1.13 (0.80–1.83). Same direction, wider spread. CALIB.md says margin 2; the code default is 1.5. |
| 9 | Current-based force sensing does not work (0.14–0.16 N rms) | **reproduced** | 4-device re-run gives the same values. This was a best case, with motion direction given and a rigid stop. Shown for gm28 only. |
| 10 | Drift: re-tare before delicate contact; Hall gain fails at 20 °C | **reproduced** | 4-device re-runs of both drift cases match. TAL220F PDF (sha256 matches) reads "Temp Effect on Zero ±0.20%FS/10℃", which gives 1.53 mN/°C at 7.649 N. |
| 11 | Station cost: $3,205 / 129 s balance; $265 / 337 s dead weight | **reproduced** (arithmetic) | Recomputed every row. The Fisher S14532 price could not be checked (site timed out). Handling time is an allowance, as stated. |
| 12 | Swapped file ≈ no calibration; self-test catches swaps | **overstated (mildly)** | The 34.5% swapped retention reproduces. The "3% threshold: 0/32 false alarms, 30/32 caught" table picks its threshold in-sample. The script's own held-out split (threshold tuned on 16 devices) gave **1/16 false alarm**, 16/16 caught. CALIB.md does disclose the 10% field threshold. |
| 13 | Presliding needs a station probe | **reproduced** (test re-simulates, passes) | Figures match presliding.json. Mitutoyo price is a search result, as stated. |
| 14 | Phidgets 3132 lists ±800 nV/V; siblings ±150 µV/V | **reproduced** (published spec) | phidgets.com prodid 223 read 2026-12-16: "Rated Output Error Max ± 800 nV/V", $6.00. prodid 224 (3133): ±150 µV/V on 1 mV/V, $7.00. "Possible typo" remains a fair reading. |
| 15 | Stop-ramp cogging map captures about half; partial failure | **reproduced** (from saved outputs) | cogmap.json matches (amplitude 0.48–0.66, residual 34–55%). Not re-simulated. |

## Detail A: the breakaway bias on the N20 capstan candidate is a test-sequence artifact

**What was claimed.** The 0.54 ratio arises because "the motor-shaft encoder sits
behind a 2.6 kN/m series spring". On that basis the report keeps a train-population
correction. It also recommends a spring-aware estimator as the next experiment.

**What I did.**

- I swept the series spring stiffness on the candidate, using the same hidden
  variation and the same procedure (`verify-calib/spring_causal*.py`):

  | Spring | est/true |
  |---|---|
  | 2.6 kN/m, as priced | 0.54 (0.52–0.75) |
  | none (reference cable) | 0.54 |
  | 26 kN/m | 0.54 |
  | 260 kN/m | 0.54 |
  | 2.6 MN/m | 0.54 |
  | no pivot | 0.52 |
  | no spring, no pivot | 0.52 |
  | dither 0 | 0.52 |

  I confirmed that `series` in the plant really does change (2963 → 2.96 × 10⁶ N/m).
- On one device with a stiff spring (`spring_causal3.log`):
  - The forward breakaway force reads 1.60 N against 1.56 N true (1.03 ×).
  - The reverse breakaway reads −0.03 N, about zero.
  - At the start of the reverse leg the tip is already moving at −200 mm/s. The
    first ramp pushed it 40 mm, and this backdrivable drive has not stopped coasting
    back.
  - `(fwd − rev)/2` therefore returns about half the friction. `offset_N` also reads
    about 0.5 × dry, which is the signature of this artifact.
  - The hpcb and micro drives are not backdrivable. They are at rest when the
    reverse leg starts (0.0 mm/s), which is why the same test worked there.

**Consequence.**

- "Raw breakaway reads 0.54 because of the series spring" is refuted in this model.
- The population correction is needed only because of the artifact, so its slope
  (0.599) would not transfer to a real procedure.
- Suggested fix, for the investigator to make:
  - Wait for standstill (encoder unchanged for N ms) before each leg, or use the
    forward leg only with a separately measured zero.
  - Limit the ramp so travel stays within the finger's stroke. A fixed-current hold
    at the mechanical stop, then a reversal, would serve.
  - The test `Candidate.test_breakaway_correction` turns the artifact into an
    expectation. Restate it once the procedure is fixed.

## Detail B: geared breakaway accuracy and a silent NaN

- **Two thresholds.** `wear.py` (the source of "hpcb 1.04 (0.85–1.08), micro 1.08")
  uses `step = resolution × mpr`. `geared.py`, which produced the retention table,
  uses `step = resolution × ratio × mpr`. On hpcb the second threshold is 150 times
  larger (3 × 17.4 µm).
- **Effect on the estimate.** Re-run on 8 devices (`geared_threshold.log`):
  - With the geared threshold, est/true is 1.03–2.00 with per-unit spread, and
    1.14–1.35 even on nameplate units.
  - With the wear threshold it is 0.63–1.34 with per-unit spread.
  - The quoted 0.85–1.08 holds only for nameplate friction multiplied uniformly.
- **What the saved geared runs show.** Across 24 devices the median is 1.20 and the
  range 0.88–2.62. Retention is insensitive to this overestimate: the breakaway arm
  equals the oracle on new units. So the retention claims stand, but the accuracy
  figure should be restated.
- **The NaN.** Worn ×2, device 2 has a true Coulomb force of 19.8 N. The ramp peak is
  6 × nameplate / newton_A, which reaches only 19.5 N, so the test never broke away.
  `identify.breakaway` returned NaN, and `geared.py` wrote `coulomb=nan` into the law.
  That device scored 0/6, while the oracle scored 5/6.
  - Five of the seven successes between breakaway and oracle at worn ×2 (108 vs 115)
    come from this one unit.
  - This is a failed calibration that went undetected. PROTOCOL.md says to "count
    failed calibrations". Suggested fix: on NaN, fall back to nameplate and flag the
    unit, then report the count.
- **Support.** The geared tables have 24 devices: family 3 has 10 reference
  successes and family 5 has 20. Both are below 24, so those families are unresolved.

## Detail C: other limits the report does not state

- **Travel.** Every breakaway simulation moves the tip far beyond a finger's stroke:
  hpcb −14 to +56 mm, micro −4 to +31 mm, N20 capstan −67 to +48 mm
  (`breakaway_travel.log`). The free-air "surface" sits at 50 mm, so hpcb may even
  touch it. A real power-up test must work within less than 8 mm. Doing so changes
  the ramp, its rate and the estimate. All the breakaway results (claims 6–8) rest
  on this unrealistic stroke.
- **Contact point at the station.** The simulated station measures force at exactly
  the point used by the tasks. On a real balance fixture, an error Δr in the contact
  point on the 35 mm lever gives a gain error of Δr/r. Holding 1% needs the contact
  placed within about 0.35 mm (calculation). That fixture requirement is missing
  from the cost and the procedure.
- **Bridge allowances.** The bridge zero spread (0.30 N sd) and quadratic term
  (0.02 N) are pessimistic allowances, about 30 times and 4 times the TAL220F
  datasheet figures (±0.1% FS and ±0.05% FS). CALIB.md says so.
- **The 33% baseline.** It rests on the assumed 10% gain sd. The datasheet's
  ±0.15 mV/V supports that order of magnitude.

## Reproduction (all light jobs, run sequentially)

```
export PYTHONPATH=$PWD; R=revc/force/affordable/team/run; V=revc/out/affordable/team/verify-calib
$R python3 -B -m unittest revc.force.affordable.team.calib.test_calib    # 18 OK
for s in "0 4" "44 8" "88 8"; do $R python3 -B $V/repro_compare.py $s; done   # differ 0
$R python3 -B $V/repro_cand_geared.py train; $R python3 -B $V/repro_cand_geared.py cand 0 8
$R python3 -B $V/repro_cand_geared.py cand 0 8 extra; $R python3 -B $V/repro_cand_geared.py geared 0 8 2.0
$R python3 -B $V/repro_misc.py sensorless; $R python3 -B $V/repro_misc.py zero_tal220; $R python3 -B $V/repro_misc.py gain_hall
$R python3 -B $V/geared_threshold.py; $R python3 -B $V/spring_breakaway.py
$R python3 -B $V/spring_causal.py; $R python3 -B $V/spring_causal2.py
```
