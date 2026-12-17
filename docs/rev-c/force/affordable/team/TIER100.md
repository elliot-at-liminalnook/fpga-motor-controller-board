# Tier $100 (round two, slug `tier100`): no design that passes is at or under $100 at batch eight on econ's allowances

**Status: DRAFT v2 19:10 EST 2026-12-16; transfer results being added. Simulation and calculation only. No number here is a physical measurement. Prices are econ's cost model (imported read-only) with two new price rows in `revc/force/affordable/team/tier100/prices_extra.csv`.**

## Conclusion

1. **The $100 tier is empty at the protocol's base, and the reason is labor.** The base is batch 8, robot of 24, econ's labor-minute allowances and a dead-weight station. The cheapest designs that pass every floor in simulation cost $109.02 (N1) and $114.54 (F1). Both need a 12-bit motor-shaft encoder, the P_priced mechanics and a Phidgets-class cell (calculation; development-device simulation below). Parts are only $31–37 of either price. Econ's 60 assembly and 6.2 calibration minutes are $55.86, and they are allowances.
2. **Two cheap designs meet the floors on 64 development devices (simulation):**
   - **F1** is the FIT0483 100:1 with a retrofitted motor-shaft encoder, a 2 kN/m linear spring, a 60 N/m steel flexure pivot, the Phidgets-like cell, 10 N dither, tare and relax=1. It scored 97.6% [95.4, 99.3] on the bench and 94.8% [91.7, 97.2] at wear ×1.35, with One gram at 90% and 83% of 29 reference successes.
   - **N1** is the same design on a Pololu 150:1 HPCB motor model, standing in for the $6.99 Waveshare N20 150:1. It scored 96.7% and 93.8%.
   - Moving C_fit0483 from the reference cable to the priced mechanics helped on the same devices: 96.6% → 97.6% on the bench, 95.5% → 94.8% at wear (within noise).
3. **Three hardware levers that looked cheap fail (simulation).**
   - *A commodity 1 kg bar cell* saves $2.31 but Squeeze falls from 96% to 30%. The cell's datasheet hysteresis of ±0.05% FS is 0.50 gf, exactly the gentle-hold tolerance.
   - *The FIT0483 stock encoder* saves $8.88; One gram falls to 62%. Its 16 µm step at the contact is 32 mN through the spring, 13 times the 0.25 gf tolerance.
   - *A 2204 gimbal motor with a 12-bit encoder on a 3 mm drum* is not cheaper ($125.68) and fails One gram at 59%.
4. **What reaching $100 needs (calculation; none of it shown).**
   - Take N1 at $109.02. A robot of 48 hinges sharing boards, supply, cutoff and host brings it to $103.19.
   - Assembly must then fall from 60 to **56 minutes**, or to **49 minutes** at a robot of 24. For F1 the figures are 50 and 43 minutes.
   - Each 10 minutes per hinge is $8.44. No published or measured assembly time supports either figure. Econ's minute allowances are themselves unmeasured.
5. **Honest tier answer at batch 8.** $25 and $50: impossible, as econ found. $75: empty. $100: empty at the base. It is reachable on paper only as a what-if: a 48-hinge robot plus about 4 fewer assembly minutes for N1, *and* the Waveshare motor behaving like the Pololu model (unverified; see the worst-case run). $150: F1 and N1 fit with a dead-weight station or a gain-only station (F1 $124.03, N1 $118.51 gain-only), and P_priced fits at $139.69.

## Terms

- **Retention**: the fraction of the reference's successes that the candidate also completes, per family, averaged over the six bench families (PROTOCOL.md). "Meets" means a mean ≥ 90%, a 95% lower bound ≥ 90% and every family ≥ 75% with ≥ 24 reference successes.
- **Dead-weight station**: calib's $265 calibration fixture (one 200 g M1 weight and a printed gravity fixture), 6.2 operator minutes per hinge.
- **wear135**: frozen plant condition. Gear dry and load-dependent friction ×1.35 in the plant; controller constants not re-identified. The reference is unchanged.
- **hinge4mN**: 4 mN of output-hinge friction at the pad on both sides.
- **Motor-shaft encoder**: a 12-bit magnetic angle sensor (4096 counts per motor turn) on the motor's back shaft. One count is 0.055 µm at the contact for the FIT0483 (calculation).
- **Friction band**: gear Coulomb friction plus load-dependent friction at 4.5 N, referred to the contact (FIT0483 5.82 N, calculation from the frozen drive model).
- **Hysteresis (of a load cell)**: the difference between readings at the same load approached from above and from below. After a large excursion it leaves an offset at a small load.

(Sections below are filled as runs finish.)

## Prices (calculation, econ's cost model)

Full boundary, USD per accepted hinge, batch 8, yield 0.9, 24 hinges per robot unless marked. "Asm-min for $100" is the largest assembly time (calibration minutes unchanged) that keeps the total at or under $100. Econ's allowance is 55–70 minutes. Source: `revc/out/affordable/team/tier100/prices.csv` (`python3 -B -m revc.force.affordable.team.tier100.price`).

| Design (sim name) | Basic station | Gain-only | Dead weight | Dead weight, robot 48 | Asm-min for $100 (DW / DW r48) | Production what-if* |
|---|---:|---:|---:|---:|---:|---:|
| `micro_lean_enc` (F1, F2) | 134.00 | 124.03 | **114.54** | 108.71 | 42.8 / 49.7 (now 60) | 71.05 |
| `n20_lean_enc` (N1 = H150_enc) | 128.47 | 118.51 | **109.02** | 103.19 | 49.3 / 56.2 (now 60) | 65.20 |
| `micro_lean` (F3, stock encoder) | 125.12 | 115.15 | 105.66 | 99.83 | 48.3 / 55.2 (now 55) | 65.14 |
| `n20_lean` (H150_stock) | 119.59 | 109.63 | 100.14 | 94.31 | 54.8 / 61.7 (now 55) | 59.28 |
| `micro_lean_enc_cc` (F4, F5, commodity cell) | 131.69 | | 112.24 | 106.40 | 45.5 / 52.4 | 69.73 |
| `n20_lean_enc_cc` (H150_enc_cc) | | | 106.71 | 100.88 | 52.0 / 59.0 | |
| `micro_lean_enc_cc_pin` (F6 mechanics) | | | 110.55 | 104.72 | 47.5 / 54.4 | |
| `n20_lean_enc_cc_pin` | | | 105.02 | 99.19 | 54.0 / 61.0 | |
| `gm22_lean` (G22, 2204 gimbal) | 145.13 | | 125.68 | 119.18 | 39.6 / 47.3 | 77.27 |
| P_priced = econ `n20_capstan_cell` (final run) | 159.14 | 149.17 | 139.69 | | | |

\* Econ's production what-if: batch 48, 48 per robot, station over 800 hinges, half the minutes, yield 0.95, dead-weight station here. A what-if, not a forecast.

**What each lever is worth (calculation).** Station: basic → dead weight −$19.46. Robot 24 → 48: −$5.83 (supply, cutoff, board order and host halve per hinge; integration labor −$0.94). Commodity cell instead of the Phidgets 3132: −$2.31. Removing the steel flexure pivot: −$1.69. Batch-48 price breaks: −$1.86 to −$2.54 (outside the protocol's batch of 8). Each 10 assembly minutes: −$8.44. Motor: FIT0483 $11.90 against Waveshare N20 $6.99 = −$5.52 per accepted hinge. Retrofitting the 12-bit encoder costs +$8.88: parts $4.66 and 5 minutes. The two motors are the only hardware where a saving of the needed size exists.

**Not cheaper, checked by calculation only.**
- *N20 10:1 on a drum without a capstan* (motors' `n20_10`): the Pololu 10:1 motor alone is $26.45–$27.45, $15–16 more than the FIT0483.
- *Hall-spring sensor with a folded double parallelogram* (mech, sensing): the parts cost more than the Phidgets cell they replace. Two MLX90393 at the 10-piece break are $4.54 per hinge, and spring blades and guide blades $3.38, against $6.75 + $0.55 for the cell and its share of the ADC. It also failed on transfer in round one (89.4%, Squeeze 71%; adversary).
- *Sharing electronics further* (24-channel boards): the board share is only $5.22 per hinge now.

**New price rows (source price, read 2026-12-16).**
- Adafruit 4540 1 kg bar cell: $3.95 (1–9), $3.56 (10–99), out of stock when read ([adafruit.com/product/4540](https://www.adafruit.com/product/4540)). Its linked "datasheet" is a dimension drawing only (`docs/datasheets/adafruit4540/adafruit-4540-datasheet.pdf`, sha256 7e71d5c3…).
- 2204 260KV gimbal motor: $8.60, copied from the frozen `team/final/drives.py` catalogue comment (motors). I did not re-read the vendor page.
- Waveshare DCGM-N20-12V-EN-200RPM: page re-read 2026-12-16. It lists $6.99, 12 V, 1:150, 200 rpm, no-load ≤ 0.1 A, stall ≥ 1.2 kg·cm at ≤ 1.1 A, and a 7-pulse Hall encoder ([waveshare.com](https://www.waveshare.com/dcgm-n20-12v-en-200rpm.htm)). It does not say whether the rear shaft can carry a diametric magnet for a 12-bit sensor.

## Capability (simulation)

Each design is a frozen final candidate (`team/final/candidates.py`, imported read-only) plus one stated change. All run on the frozen `sim` snapshot (learn relax=1) with the Phidgets-like cell (hysteresis 1.95 mN, gain +0.5%), the declared free-air tare and the frozen plant conditions. The reference is the frozen $805.02 hinge on the frozen bench, run on the same devices. Development devices are 0–63. Transfer devices 160–223 are out of sample: nothing was tuned on them, and 0–159 were already used. Each row has 64 devices (32 pairs); the 95% interval resamples whole pairs. Exceptions: 0 in every row. Code: `team/tier100/sim.py`. Per-case rows: `revc/out/affordable/team/tier100/<tag>_rows.csv`.

| Design | Price (DW) | Dev bench | Dev wear ×1.35 | Transfer bench | Transfer wear ×1.35 | Transfer hinge 4 mN |
|---|---:|---|---|---|---|---|
| F0 frozen C_fit0483 (reference cable and hinge) | (not a priced build) | 96.6% [94.1, 98.6] meets; OG 0.90 | 95.5% meets; OG 0.86 | **93.2% [89.4, 96.6] inconclusive**; OG 0.80, Squeeze 0.86 | 93.4% inconclusive | |
| **F1 FIT0483 + 12-bit motor enc + priced mechanics, 10 N dither** | **114.54** | **97.6% [95.4, 99.3] meets**; OG 0.90 (29 ref) | 94.8% [91.7, 97.2] meets; OG 0.83 | **97.9% [95.8, 99.5] meets**; OG 0.94 (35 ref) | **93.6% [90.5, 96.1] meets**; OG 0.89, Track 0.86 | 96.6% [93.4, 99.2] meets (reference also gets 4 mN) |
| F2 = F1 with 13.5 N dither | 114.54 | 95.6% meets; OG 0.76 | 94.4% meets | 94.6% **fails** (OG 0.74) | 91.7% inconclusive | |
| F3 FIT0483 stock encoder + priced mechanics | 105.66 | 91.9% **fails** (OG 0.62) | 90.1% fails | 90.9% **fails** (OG 0.54) | 88.0% fails | |
| F4 = F1 with commodity 1 kg cell | 112.24 | 85.5% **fails** (Squeeze 0.30) | 83.2% fails | (cancelled, see below) | | |
| F5 = F2 with commodity cell | 112.24 | 83.8% **fails** (Squeeze 0.30) | 83.2% fails | (cancelled) | | |
| F6 = F1 with a plain printed pin pivot (0.44 N) | 110.55 (Phidgets cell) | **32.6% fails** (Track 0, OG 0) | 33.4% fails | (cancelled) | | |
| N1 = H150_enc: Pololu-150:1 model + 12-bit motor enc + priced mechanics, 10 N | 109.02 (as Waveshare N20) | 96.7% [94.0, 98.7] meets; OG 0.86 | 93.8% [90.5, 96.5] meets | TRB_BENCH | TRB_WEAR | 94.5% [90.8, 97.5] meets |
| N1 at the Waveshare datasheet's efficiency bound (0.23), 30 N dither | 109.02 | 87.1% **fails** (OG 0.41) | 66.3% fails (Track 0.41) | TRF_BENCH | TRF_WEAR | |
| H150_stock (Waveshare N20 stock 7-pulse encoder, Pololu model) | 100.14 | 89.5% **fails** (OG 0.45) | 87.5% fails | TRB_STOCK | | |
| G22 2204 gimbal + 12-bit AS5600, 3 mm drum, 0.3 N dither | 125.68 | 93.1% **fails** (OG 0.59) | 93.7% fails | TRB_G22 | | |

OG = One-gram family retained (fraction of the reference's successes). Development reruns of F1 in two separate jobs gave identical per-case results (deterministic; checked by `frontier.py`).

**Hand calculations behind each result** (all in `test_tier100.py`):
- *Encoder step against the One-gram tolerance.* At the contact, the stock FIT0483 encoder steps 16.2 µm. Through the 2 kN/m spring that is 32 mN, 13 times the ±0.25 gf (2.45 mN) tolerance, so stock encoders are predicted to lose One gram. They do (54–62%).
  - The 12-bit motor-shaft encoder steps 0.055 µm (0.11 mN, 22 times inside the tolerance). Predicted to keep One gram: 90–94%.
  - The 2204 with a 12-bit sensor on a 3 mm drum steps 4.6 µm (9.2 mN, 3.8 times outside). Predicted to fail: 59%.
- *Cell hysteresis against the gentle hold.* Squeeze returns from 4 N to a 1 gf hold within ±0.5 gf. A hysteresis half-width of h leaves up to h of offset after the excursion. The commodity cell's ±0.05% FS of 1 kg is 4.9 mN = 0.50 gf, no margin. Predicted Squeeze failure: 30% simulated. The Phidgets-like 1.95 mN = 0.20 gf leaves 2.5 times margin: 96%.
- *Plain pin pivot against the task amplitudes.* Mech's 0.44 N Coulomb dead band is 4 times the ±0.10 N Track amplitude and 45 times the 1 gf One-gram step. Predicted: Track and One gram fail outright. Simulated: 0 of 64 and 0 of 29.
- *Waveshare efficiency bound.* Waveshare lists 12 V, 200 rpm, ≤ 0.1 A no load and ≥ 1.2 kg·cm at ≤ 1.1 A stall. R ≈ 12/1.1 = 10.9 Ω and output kt ≈ (12 − 0.1 × 10.9)/(200 rpm) = 0.521 N·m/A. The ideal stall torque is 0.521 N·m against a listed ≥ 0.118 N·m, so efficiency ≥ 0.23. The model's friction band at 4.5 N then rises from 6.6 N to 20 N, 1.5 times the cheap gear's.
- *Why 13.5 N dither did not help.* With 10 N, the dither-to-band ratio at wear ×1.35 is already 10/(1.35 × 5.82) = 1.27 > 1. Motors' rule (wear tolerance ≈ dither/band) therefore predicts that dither is not the limit at ×1.35. More dither then adds ripple: One gram fell from 0.90/0.94 to 0.76/0.74.

## Price-vs-retention frontier, and what each step gives up

Retention is transfer bench / transfer wear ×1.35 (simulation, 64 devices) unless marked dev. Prices are full boundary, batch 8, yield 0.9 (calculation). `frontier.csv` in the output folder holds the machine-readable version.

| Step | Price | Retention | What the step gives up | Verdict |
|---|---:|---|---|---|
| P_priced (final run, 256 never-seen devices) | 139.69 | 95.6% / 95.7% (final) | reference point | meets |
| **F1**: FIT0483 100:1 instead of N20 10:1 + capstan; 12-bit encoder retrofitted on the FIT0483 motor shaft | **114.54** | **97.9% / 93.6%** | Capstan and its efficiency. The friction band at 4.5 N rises from 3.06 to 5.82 N, so 10 N dither at 0.11 A runs continuously (motors: 0.16 W). Wear margin is thinner: Track 0.86 at ×1.35. The FIT0483 model is an assumed 0.5 A stall extrapolation, and motors found the datasheet torque disagrees by 1.4–3×. Whether a magnet fits the FIT0483 motor shaft is unverified. | meets (64 transfer devices, not 128 pairs) |
| **N1**: Waveshare N20 150:1 ($6.99) instead of the FIT0483 | **109.02** | TRB_N1 | Motor modelled as a Pololu 150:1 HPCB (efficiency 0.58). At the Waveshare datasheet's lower bound (0.23) it fails: dev 87.1% / 66.3%. No rear-shaft information. | meets only if the Waveshare gear is Pololu-class; unverified |
| N1 + robot of 48 | 103.19 | as N1 (not in the bench) | One driver supply, cutoff and host serve 48 hinges: a larger common fault domain. | price only |
| + commodity cell | 100.88 | dev 85.5% (F4, same change on the FIT0483) | Hysteresis 0.50 gf: Squeeze 30% | **fails** |
| + plain printed pin pivot | 99.19 | dev 32.6% (F6) | 0.44 N dead band: Track 0, One gram 0 | **fails** |
| N1 + robot 48 with assembly 60 → 56 min | 100.00 | as N1 | Assumes a 4-minute faster build than econ's allowance; unmeasured | what-if |
| F1 + robot 48 with assembly 60 → 50 min | 100.00 | as F1 | 10 minutes faster than econ's allowance; unmeasured | what-if |

**Reading the frontier.** Between $140 and $109 the price falls and retention on these transfer devices does not, though the wear margin narrows. Below $109 no hardware change survives. The two parts cheap enough to matter (the cell and the pivot) are exactly the parts whose imperfections the One-gram and Squeeze jobs detect. What remains is labor and sharing, which the simulation cannot test.

## Tier table (batch 8; capability simulated, prices calculated)

| Tier | Base (robot 24, econ minutes, dead-weight station) | What-if (robot 48, assembly cut) | Production what-if (econ) |
|---:|---|---|---|
| $25 | empty | empty | empty |
| $50 | empty | empty | empty (F1 $71.05, N1 $65.20) |
| $75 | empty | empty | F1 $71.05, N1 $65.20 (if the Waveshare gear is Pololu-class) |
| $100 | **empty**: cheapest passing N1 $109.02, F1 $114.54 | N1 at 56 min, F1 at 50 min assembly | as above |
| $150 | F1 $114.54, N1 $109.02, F1 gain-only station $124.03, P_priced $139.69 | | |
| $250, $500 | as econ | | |

A tier entry means simulated capability on 64 transfer devices (F1, N1) or the frozen final run (P_priced). None of it is a physical result. Families 6–9 are not in this bench and are unresolved for F1 and N1 (manip's two-finger model was not run on them).
