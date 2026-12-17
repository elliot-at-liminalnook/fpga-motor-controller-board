# Independent review of the six round-two reports

**Reviewer:** independent batch verifier, 2026-12-16, 19:38–20:05 EST. Reports reviewed: FACE, MANIP2,
INDEP2, ATTACK2, TIER100, EMBED2 (all in `docs/rev-c/force/affordable/team/`). No investigator file was
edited and nothing was committed. Scratch scripts and outputs are in `revc/out/affordable/team/verify-round2/`,
which git ignores. Every number here is simulation (*sim*) or calculation (*calc*). None is a physical
measurement.

Verdict words:

- **reproduced**: I re-ran a piece of the simulation and got the stored rows bit for bit, or recomputed the stored figure from the per-case rows.
- **plausible-unreproduced**: the code and hand calculations hold up, but I did not re-run it.
- **overstated**: the numbers hold, but the claim goes further than they do.
- **refuted**: my own runs contradict the claim.

## Verdicts (one line per headline claim)

| # | Report | Headline claim | Verdict |
|---|---|---|---|
| F1 | FACE | A two-stage cushion drum face on frozen P_priced scores 96.9% [94.5, 98.8] on transfer 160–223 and meets the floors with 0 new hazards (reference face 96.7%) | **reproduced** |
| F2 | FACE | Single-layer cheap faces fall to 75–87% (rigid, cast silicone, silicone or Ecoflex dome, TPU dome) | **reproduced** (transfer rows); TPU on development only |
| F3 | FACE | A cheap face meets the floors "only if" it has two stages | **overstated**: only a finite set of faces was tried, and the cushion was the best of three drum variants on the same transfer devices |
| F4 | FACE | It costs about $0.02 of silicone plus about 5 minutes of labour (up to about $4.24) | **plausible-unreproduced** (arithmetic checks; the labour figure is an allowance) |
| F5 | FACE | The design is robust to manufacturing tolerance (pre-stretch 1–4%, gap 0.15–0.35 mm) | **overstated**: the tolerance runs on development 0–31 have 14 reference One-gram successes, so One gram, the family that sank the other drums, is unresolved there |
| M1 | MANIP2 | manip's lead_tilt did not use the frozen P_priced values. With them, families 6–9 fail on Lift (F6 0.60, mean 0.872) | **reproduced** (transfer seed 160, F6 re-run: 76/128, retention 0.605) |
| M2 | MANIP2 | With manip's GEAR_LAW they pass: 0.988 on development and 0.990 on transfer | **reproduced** for F6 (125/128 re-run); the other families come from the stored summary |
| M3 | MANIP2 | The tilt-coupled cell detects a slip in 4 ms with no false alarms | **overstated**: true for the default-law variant, which fails F6. The passing gear-law variant has p95 latency 100–186 ms and 1 false alarm on transfer |
| M4 | MANIP2 | Recovery needs a new position-step reflex: 39/88 (34/74) against the reference's 9 (2) | **plausible-unreproduced**: the success metric was replaced after the first results (manip's own metric gives 20/88 and 17/74), and by protocol the family is unresolved (reference < 24) |
| M5 | MANIP2 | The 22° tilt cuts families 1–5 to about 0.3 if the cell measures along the motion, so a pad-normal cell with < 1% cross-talk is needed | **overstated** in magnitude: the model applies a constant, uncalibrated gain. The need for a pad-normal cell survives |
| I1 | INDEP2 | The relaxation predictor's One-gram gain survives an independent model: +13 −0 per drive, no elastic or Hold losses | **reproduced** (main_n20 half re-run bit-identical); the model is independent in solver and friction law, not in parameters or law structure |
| I2 | INDEP2 | A 0.1 mm support slip in the fit window drops One gram to 6/18 against 12/18 bare | **reproduced** (slip_n20 100 µm re-run bit-identical) |
| I3 | INDEP2 | A residual guard (residual/Σv² > 0.10) restores the bare result under slip and keeps every gain seen without slip | **plausible-unreproduced** (threshold chosen on development, then tested on held-out objects) |
| A1 | ATTACK2 | Frozen P_priced on transfer 160–255 scores 95.8% and meets; the MT6701 encoder and creep at or above the listed rate are harmless | **reproduced** for the baseline (rows identical to FACE and EMBED2); encoder and creep **plausible-unreproduced** |
| A2 | ATTACK2 | After the tare the cell zero tolerates only about −0.19 to +0.4 gf | **plausible-unreproduced**: the −0.195 gf edge is a single Squeeze case (74% against the 75% floor). The budget assumes the 0.195 gf hysteresis half-width, which may be 2× larger (finding X1) |
| A3 | ATTACK2 | A pose change after the tare (2 g at 22°) gives 54.4% and fails | **reproduced** (24 transfer devices re-run bit-identical) |
| A4 | ATTACK2 | A stale tare across a cell temperature change fails: −5 K gives 92.2%, +20 K gives 54.0% | **plausible-unreproduced** (hand calc 39 mg/K × 20 K = 0.78 gf checks) |
| A5 | ATTACK2 | Embedded's 1 kSPS + 2 ms force path gives 91.9% INCONCLUSIVE with 5 new peak hazards, and all mild impairments together give 79.1% FAILS | **reproduced** for lean alone (24 devices bit-identical); the combined figure is **plausible-unreproduced** |
| A6 | ATTACK2 | Zero-cost fixes (per-approach tare in pose and temperature, gravity compensation, keep ≥ 4 kSPS / ≤ 1 ms) work, and a thermistor using the listed coefficient is not robust | **plausible-unreproduced** |
| T1 | TIER100 | The $100 tier is empty at batch 8 on econ's allowances | **plausible-unreproduced**: it survives even after finding T4 is corrected ($114.54 − $2.31 = $112.23) |
| T2 | TIER100 | F1 ($114.54, dead-weight station) meets the floors on transfer: bench 97.9%, wear ×1.35 93.6%, hinge 4 mN 96.6% | **reproduced** (8 devices × 2 conditions bit-identical; the price test matches econ to $0.01) |
| T3 | TIER100 | Frozen C_fit0483 is 93.2% on the same devices, so its wear failure is a mechanics result; more dither does not fix it | **plausible-unreproduced** |
| T4 | TIER100 | Every cheaper hardware change fails, including the commodity 1 kg cell (Squeeze 30%) | **refuted for the commodity cell**: the 2.5× hysteresis gap is a datasheet-reading inconsistency (finding X1). Read the same way as the Phidgets cell, Squeeze kept 46/50 (92%). The other levers (pin pivot, stock encoders, 2204) are **plausible-unreproduced** |
| E1 | EMBED2 | The predictor as written needs about 15 Mcyc/s on a Cortex-M4F, more than mode 4's whole budget | **plausible-unreproduced** (arithmetic checks; libm costs and the 2.5× overhead are assumed and labelled) |
| E2 | EMBED2 | The float32 MCU rewrite costs about 2% of mode 4 and reproduced frozen exactly on development and on 48 unused transfer devices | **reproduced** (proposal re-run on 8 transfer devices bit-identical; proposal vs frozen: 0 differences in 288 transfer and 240 development rows) |
| E3 | EMBED2 | A three-part guard plus the 2 mm/s clamp limit wrong fits to plain mode 4 | **overstated**: EMBED2's own τ = 5 s, A × 5 fault escapes the guard (transfer One gram 15 vs 20, Hold 47/48) |
| E4 | EMBED2 | One gram survives switching the dither off during holds only with a fade of ≥ 0.5 s | **plausible-unreproduced**. The fade design and guard 2 came after the first transfer run on the same 48 devices, although each was checked on development first. No hand model explains the result |

**Information rules.**

- No investigator read the spent final population (seed 862481500). The constant appears only in `tier100/sim.py`, as a refusal guard. `embed2/evalx.py` refuses `final`, and `face/run.py` refuses choice and final. Every bench transfer run starts at index ≥ 160.
- No controller I read uses hidden plant state, true force, object identity or the device seed.
- I found no tuning on evaluation devices beyond the second-look issues noted at F3 and E4.

**All 79 unit tests pass:** attack2 19, embed2 13, tier100 11, face 15, manip2 8, indep2 13. Log:
`verify-round2/tests.log`.

## Cross-cutting findings

### X1. The cell's hysteresis figure is read two ways, and the frozen Squeeze margin depends on the reading (sim, calc)

The frozen `CELL` (team/final/candidates.py) models the Phidgets 3132's listed "hysteresis 390 mg" as a total
width, so its half-width is 0.195 gf (1.95 mN). 390 mg is exactly 0.05% of the 780 g capacity. TIER100 reads
the TAL220F datasheet's "Hysteresis ± 0.05%FS" (docs/datasheets/tal220/TAL220F.pdf, p.1, re-read for this
review) as a half-width: 0.5 g, or 4.9 mN. The two cells therefore carry the same datasheet class. The 2.5×
difference TIER100 reports comes from the reading convention plus the 1.28× capacity ratio.

| Model (sim, Squeeze family only unless stated) | Development 0–63 Squeeze retained | Transfer 160–223 |
|---|---|---|
| P_priced as frozen (1.95 mN) | 49/50 (98%) | 47/49 (96%) |
| P_priced rebuilt with 1.95 mN (check of my rebuild) | 49/50, identical | 47/49, identical |
| P_priced with the Phidgets figure read as a half-width (3.825 mN) | **36/50 (72%), below the 75% floor** | 37/49 (76%). All six families: **93.3% [90.7, 95.7]**, Squeeze 76%, still meets by one case |
| F1 + commodity cell as TIER100 modelled it (4.9 mN) | 15/50 (30%), matches TIER100 | — |
| F1 + commodity cell read like the Phidgets (2.45 mN) | **46/50 (92%)** | — |

What to take away:

- Either TIER100's commodity-cell failure is an artefact of the reading convention, or the frozen P_priced's Squeeze pass sits on the floor.
- The datasheets cannot settle which. A measured up-and-down hysteresis loop on one cell would.
- ATTACK2's −0.19 gf budget edge inherits the same uncertainty.

This check covers Squeeze only on development, and all six families only on 64 transfer devices. It does not
model creep or temperature for either cell. Scripts: `verify-round2/cell.py`, `cell2.py`, `full.py`,
`fullsum.py`.

### X2. Three harnesses agree exactly on frozen P_priced (sim)

The overlapping transfer devices gave identical results in three separate harnesses:

- FACE's `REF` rows (160–223), ATTACK2's `baseline` rows (160–255) and EMBED2's `frozen` rows (160–207) agree in every success and every peak force: 384 and 288 overlapping cases.
- The reference rows agree the same way.

So the three harnesses build the same frozen design, and their transfer baselines are comparable. Script:
`verify-round2/xcheck.py`.

### X3. Transfer 160–255 is now heavily used

FACE, TIER100, ATTACK2 and EMBED2 all evaluated on overlapping transfer devices between 19:13 and 19:37.
None of them tuned on those devices. However:

- EMBED2 designed guard 2 and the dither fade after its first transfer run (19:13–19:16) on 160–207. It then re-evaluated them there (19:30–19:35).
- FACE reports the best of three drum variants run together on transfer.

Treat 160–255 as spent for any later selection.

### X4. Datasheets downloaded but not logged

The project rule requires a `board/datasheet-log.md` entry for each downloaded datasheet. These are missing:

- `docs/datasheets/mt6701/` (ATTACK2);
- `docs/datasheets/tal220/TAL220F.pdf` and `docs/datasheets/adafruit4540/` (TIER100).

Both investigators flagged this for the integrator.

## Details by report

### FACE

- **Reproduced.**
  - The transfer, wear, hinge and tolerance summaries were recomputed from the per-case rows with the investigator's own `summarise`, without writing. Every figure in the table matches, including 0 cushion hazards, 23 rigid hazards and 0 exceptions.
  - DRUM_DS30_CUSHION and RIGID were re-simulated on transfer 160–165: 72 rows, 0 differences (`facerepro.py`).
- **Selection.**
  - The cushion's development run (dev3, 19:17:36–19:17:51) finished after the transfer run (19:13–19:17:20). The cushion was derived from the first half of the dev2 sweep (5 kN/m backing best), so transfer did not tune it.
  - The headline still reports the best of three drum variants on one set of 64 transfer devices. The two siblings failed One gram at 74%, against 91% for the cushion. That gap is far larger than the selection effect, so the result probably stands, but it needs a second unseen set.
- **Tolerance runs.** They used development 0–31, where the reference has only 14 One-gram successes, so One gram is unresolved there. Squeeze (26) is supported.
- **Hand calculations.**
  - Neo-Hookean E: σ(λ=2) = 1.75 G → G = 339 kPa → E = 1.02 MPa. Checks.
  - Membrane tension: E/(1−ν) × 2% × 0.5 mm ≈ 20 N/m. Checks.
  - Membrane stiffness: k_s = 2πT/ln(b/a) = 104 N/m. Checks.
  - Touch threshold: hand 843 N/m against simulated about 450 N/m. The test only requires a factor of 2, so it is weak agreement.
- **Cost.** 0.1 g × $0.044/g = $0.004. The $0.02 includes casting waste. The labour figure is an allowance.
- **Open items, as stated in FACE.md.** Creep is not representable in the face law, the loss factor is unsourced, side load and families 6–9 were not run.

### MANIP2

- **Reproduced.** On transfer seed 160, F6: ref 124, pp_tilt 76 (0.605), pp_tilt_gl 125 (1.000), all identical to the stored summary (`man.py`). The attribution runs are consistent: spring alone F6 0.53, no dither 0.61, dither alone 0.99.
- **Detection (M3).** The f7c summaries show the overstatement. pp_tilt_pos has p95 latency 6–7 ms and 0 false alarms, but it fails F6. pp_tilt_gl_pos has p95 186 ms (development) and 100 ms (transfer), with 1 false alarm on transfer. Medians are 4 ms for both. It also exceeds 7.5 N squeeze in 2 transfer cases, which is near the cell capacity by ATTACK2's calculation (1.02×).
- **Recovery (M4).**
  - The gross-slip success metric replaced manip's |vz − vza| metric after the first results. MANIP2 discloses this and keeps the old count. Under the old metric the gear-law candidate scores 20/88 (development) and 17/74 (transfer).
  - The reflex was tuned on development seed 3. Reference successes are below 24, so the family stays unresolved by protocol.
- **Tilt gain (M5).**
  - The 0.33 retention at a gain of 0.97 assumes every device carries the same uncalibrated gain error. MANIP2 never mentions the calibration station.
  - A dead-weight station run in the tilted geometry would remove the constant part. The surface-dependent part remains: 0.973–1.077 while stuck and up to 1.29 while sliding (calc). That spread is still wider than the 0.98–1.01 window, so the conclusion survives (use a pad-normal cell). The figure "about 0.3" does not follow.
- **Information use.** The controller code uses own readings and command history. The `reflex_ff` variant reads plant `dry` and `per_load` as "catalogue constants". It is not in the headline.

### INDEP2

- **Reproduced.**
  - `main_n20` part 0/2: 72 rows identical, including Hold. Summary 13→17/24 for relax, +4 −0.
  - `slip_n20` at 100 µm: 54 rows identical. relax 6/18 (+0 −6) against none 12/18.
  - Sign-test p-values check: 2/2⁸ = 0.0078; 2/2⁷ = 0.0156; 2/2⁶ = 0.031.
- **Object sets.** The strong and mild sets are separate draws (seeds SEED_HELD and SEED_HELD+2), so adding them to "+13 −0" is legitimate.
- **Independence.** The solver, friction law and the re-coded predictor are independent. Parameters, law structure, schedule and ideal sensor timing are shared, as INDEP2's limits section says. "Not a bench artefact" therefore rules out solver and friction-model artefacts, not shared modelling assumptions.

### ATTACK2

- **Reproduced.** `g_lean` and `c_m2g_22deg+` on transfer 160–183: 144 rows each, 0 differences (`att.py`). The baseline matches FACE and EMBED2 exactly (X2).
- **Hand calculations.**
  - Pose error: 2 g × g × sin 22° = 7.35 mN = 0.75 gf. Checks.
  - Temperature: 39 mg/K × 20 K = 0.78 gf. Checks.
  - Capacity margins: 7.649/4.638 = 1.65 and 7.649/7.5 = 1.02. Check.
- **Lean converter.** The impairment is `force_period=20, latency=40` at 20 kHz, which is EMBEDDED's own convention. The contradiction with EMBEDDED.md is design-specific: EMBEDDED tested P_leader_relax on 8 development devices, ATTACK2 tested P_priced on 96 transfer devices. ATTACK2 words it that way.
- **Boundary claims.** The budget edges (−0.195 gf → Squeeze 74%; −5 K FAILS) are each decided by about one Squeeze case.
- **NTC.** The half-coefficient unit is a constructed case, not a measured spread.

### TIER100

- **Reproduced.**
  - F1 on transfer 160–167, bench and wear135: 96 rows, 0 differences (`tier.py`).
  - The F4 commodity-cell Squeeze collapse reproduces with TIER100's 4.9 mN (15/50).
  - The price rows match `prices.csv`: $114.54 dead-weight; $108.71 with robot 48; minutes for $100 of 42.8 and 49.7.
- **Refuted (T4).** See X1. Saving $2.31 still leaves $112.23, so the empty $100 tier stands.
- **Worst-case Waveshare model.** It gives the controller the true worst-case plant constants. That is generous to the design, so the failure claim is conservative.

### EMBED2

- **Reproduced.** Proposal on transfer 160–167: 48 rows, 0 differences (`emb.py`). Proposal against frozen, recomputed from rows: 0 differences in 288 transfer and 240 development rows. Under wear135: +1 −0, One gram 32 (proposal) vs 31 (frozen) vs 15 (abrupt 0.1 s gate). All match the report.
- **Hand arithmetic.**
  - 601 ticks × 24 calls = 14,424.
  - Dither current: 3 N / 19.99 N/A = 0.150 A.
  - Copper: 0.150²/2 × 4 Ω = 45 mW.
  - Peak current: 0.375 A = 25% of the 1.5 A stall.
  - Load cycles: 239 × 3600 = 860,400 per hour.
  - Budget share: 0.17/10 Mcyc/s ≈ 2%.
- **E3.** The headline says the guard limits wrong fits to plain mode 4. The body shows one class of wrong fit (τ = 5 s with A × 5) that escapes. The headline should carry that exception.

## What this review does not cover

- I re-ran small slices only: 6–24 devices, or one chunk per study. Full-population figures were recomputed from stored rows, not re-simulated.
- Families 6–9 were checked only through MANIP2's reduced model (F6 slice).
- I did not re-run the INDEP2 guard, the ATTACK2 temperature, creep and NTC sets, the TIER100 levers other than the cell, or the EMBED2 dither-fade sweep.
- X1 is a model sensitivity, not a measurement of either cell.

Reproduction for X1 (light lane, about 20 s each):
`PYTHONPATH=$PWD revc/force/affordable/team/run python3 -B revc/out/affordable/team/verify-round2/cell2.py 0 64 development 5`
and the same command with `160 224 transfer 5`; `cell.py 0 64` for the commodity cell.
