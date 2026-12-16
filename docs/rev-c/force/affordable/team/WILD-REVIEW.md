# Independent review of WILD.md (unconventional approaches)

**Verdict: partly supported. The trim's robustness to a large rise in gear friction (×3) reproduces on unseen devices for both drives. Its claim to tie dither plus creep on the leading drive does not: on 48 transfer devices the trim loses by 4.3 points, with the paired interval clear of zero. The ×1.5 friction advantage is not statistically resolved. The "spare DRV8833 bridge, $0" price is wrong against econ's own board.** I found no information leak. All 16 tests pass. Every number below is simulation or calculation. Nothing is measured.

Reviewer: independent verifier, 2026-12-16, 17:57–18:30 EST. I edited none of the investigator's files. My scratch scripts and outputs are in `revc/out/affordable/team/verify-wild/` (`vw.py`, `paired.py`, `coil_check.py`, `*_summary.txt`, `paired.txt`, `coil_check.txt`).

## One line per claim

| # | Claim (short) | Verdict | Why |
|---|---|---|---|
| 1 | FIT0483 + trim ties dither on nominal gears and is far more robust to gear friction | **Reproduced** | Transfer 48: trim 90.2% vs dither 89.9%. The paired difference is +0.3 [−2.1, +2.8]. At friction ×3: 71.3% vs 57.6%, paired +13.7 [+9.9, +17.7]. Raising the dither amplitude 2× or 3× does not rescue dither at ×3 (52–54%). |
| 2 | Leader drive: trim ties d3+creep nominally and beats it when friction drifts | **Overstated / partly refuted** | Transfer 48 at nominal friction: d3+creep 97.0% vs trim 92.8%. The paired difference is −4.3 [−8.1, −1.0]. One gram retained: 92% vs 68%. With bridge_cal: −4.0 [−7.8, −1.0]. At ×1.5 friction the gap is +3.1 [−2.1, +8.1], not resolved. It was also not resolved on wild's own 72 devices (+3.9 [−0.6, +8.3]). At ×3: +15.1 [+11.0, +19.2], reproduced. |
| 3 | Trim and creep do not add; with the interlock the result equals the trim alone | **Reproduced (from stored outputs)** | Recomputed from `wild/creep/*.json`: development trim+creep 84.2% (One gram 1/10) = creep alone; with the interlock 94.2%; tune 91.4%. I did not re-simulate this. |
| 4 | Trim is more delay-sensitive; its gain must follow the known latency | **Reproduced** | Transfer 48 at +5 ms: trim at gain 150 80.2% (Hold 42/48, Track 25/48), at gain 50 89.4%, d3+creep 90.0%. Paired difference at gain 50: −0.5 [−5.6, +4.2], a tie. At +2 ms the trim loses: 90.8% vs 95.7%. |
| 5 | Coil reaction through the gear train does not change outcomes | **Plausible, not re-run** | The code path is correct: `wild_reaction` enters the motor-side force, and `test_sim2` checks it. The stored outputs agree. See also the force-constant finding under claim 6. |
| 6 | Coil sizing: v6 is thermally easy, v7 is not | **Arithmetic reproduced; inputs unverified** | An independent dM/dz mutual-inductance calculation matches `coil.py` BL to 4 digits at −1, 0, +1 and +2 mm. R is 4.12 Ω. Power is 0.094 W for v6 and 1.47 W for v7. Br, the wire table and 150 K/W are still assumptions. The K&J page returned HTTP 403 to me, so the $0.52 price and the Br remain unchecked. |
| 7 | v7 raises pooled scores but not One gram on unseen devices | **Supported as stated (stored outputs)** | The pooled CSV matches. The claim is already self-limiting. |
| 8 | Dual-range pickup removes the hysteresis cliff | **Overstated: true by construction of the model** | The plant change sets the low-stage band to h × dual_N. The result therefore follows from the assumption plus the sensing threshold of 2 mN. The compliance bound is worse than reported: with a linear 4000 N/m spring, tune falls to 78.9%, not just development to 89.2%. |
| 9 | Kill table | **Mostly supported; two kills too broad** | The wrist, LRA, sensorless and open-loop kills are sound physics. The vision kill holds only for 60 fps (DIGIT class). At ≥120 fps, worst-case detection is 18.3 ms; at 240 fps, 14.2 ms with the same 10 ms processing. The Track part ignores feedforward of the known demand. SMA: 2.5 Hz is a full-stroke cycle from one patent. Small partial strokes were not assessed. |
| 10 | Trim does not rescue the Hall sensor or the encoder requirement | **Hall reproduced (stored); encoder not checkable** | The Hall numbers recompute exactly from the JSON files. The encoder runs came from a scratch script with no saved output. |
| A | Price: trim ≈ $13.57 per finger, "spare DRV8833 bridge $0" | **Refuted in part** | econ's `n20_capstan_cell` and `micro_cell` use 4 DRV8833 for 8 channels (`econ/bom.csv` lines 101 and 308; `archs.csv` channels_per_board = 8). That is one bridge per hinge, so no bridge is spare. Each trim needs half a DRV8833: about $0.61–0.80 at LCSC qty 30/1 (`econ/prices.csv` line 15). It also needs 2 more PWM outputs per hinge on a shared STM32G431, which I did not check. |

## Information leaks: none found

- The trim law (`team/wild/sim/control.hpp`, `Candidate::step`) reads only `u.target`, `u.withdraw`, `servo.valid` and `servo.mean`. `servo.mean` is the filtered sensor estimate from the previous outer update, so it uses no future sample. The trim never reads true force.
- `trim_rng` is seeded with the device seed but is used only as plant-side force noise. Rig fields `trim_gain`, `trim_tau` and `trim_noise` are invisible to the controller.
- Plant placement is physically consistent with a magnet on the distal link. `external` enters the finger-side `slide()` in `bench/tendon.hpp` with `split`, outside the rotor's gear friction. The bridge measures `face.transfer`, which includes the trim's push.
- Tuning used only development, tune and train devices. ki 50 was chosen on development. Transfer was used only by the adversary and by me.
- `trim.score` catches exceptions and counts them as failures. I counted errors in every wild CSV (`trim_*24_*`, `leader/*`): there are zero. All my runs also had zero errors.
- In the dual-range model, the stage switch uses true force `f` inside the measurement model. That is a sensor model, not a controller input.

## Details

### Claim 1: the FIT0483 trim reproduces

Reproduction: `vw.py <variant> transfer 48`. I used transfer devices 0–47 with wild's frozen `BEST` settings and wild's `team/wild/sim` build. My numbers equal the adversary's 17:25 figures exactly: 90.2 [85.7, 94.2] and 89.9; at ×3 friction, 71.3 and 57.6.

**Refutation attempt: re-measure the dither band.** Wild's dither comparator keeps a nominal-friction amplitude (0.112 A from `prototype.respond`) when the plant friction is tripled. A fairer comparator lets the dither follow the new friction. I scaled it 2× and 3× (capped at 0.95 `max_I`).

- Development 24: 57.6, 52.6 and 51.8%. Track stays at 0/24.
- Tune 24: 56.7, 54.1 and 53.2%.

A larger dither makes Squeeze worse. **The trim's ×3 advantage is not an artefact of an un-retuned dither.** The mechanism is plausible: Track asks for ±0.10 N at 5 Hz around 1 N. That lies inside the trim's ±0.15 N authority, so the trim can track without moving the gears at all.

### Claim 2: on the leading drive, the trim loses on unseen devices

This is the main correction. Wild's "tie" comes from 72 devices that were all used for tuning. On those devices the paired difference is −1.1 [−5.0, +2.6].

On 48 transfer devices, d3+creep is clearly better:

| Variant (transfer 48) | Retention [95%] | One gram retained |
|---|---|---|
| d3 + creep | 97.0 [94.4, 99.1] | 23/25 (92%) |
| trim (v6) | 92.8 [88.5, 96.5] | 17/25 (68%) |
| cell d3 + creep | 96.4 [93.5, 98.7] | 22/25 (88%) |
| cell trim | 92.3 [87.9, 96.1] | 17/25 (68%) |

This agrees with econ's lead result (96.05% on 96 transfer devices, One gram 80%). On unseen devices, d3+creep passes the 75% One-gram floor and the trim does not. **Replacing dither plus creep with the trim on the leader therefore gives up a floor pass at nominal friction.** That cost should appear in WILD.md's architecture line and in the integrator requests.

Friction drift:

- **×1.5**: trim 92.8% vs d3+creep 89.7%. The paired difference is +3.1 [−2.1, +8.1]. With bridge_cal: +2.7 [−2.4, +7.6]. Rescaling dither to 4.5 N (development) gives 91.8%, not better than 3 N. Calling the trim the winner at ×1.5 needs more devices.
- **×3**: 80.8% vs 65.7%, paired +15.1 [+11.0, +19.2]. Rescaled dither of 6 N and 9 N (development) gives 67.8% and 66.9%, with Track still 0/24. The large-friction advantage is robust.

**Practical reading.** The trim wins only when friction rises well beyond the calibrated value. That makes it insurance against heavy gear wear, and it costs the nominal One-gram pass.

### Claim 4: latency

Transfer 48 reproduces both the effect and the fix. The fix is a gain declared for a known latency, not a law. Wild says so. I ran no other latencies.

### Force constant: robust when low, sensitive when high (not covered in WILD.md)

WILD.md tests a force constant 30% low and calls the outcome "identical". Its own coil model gives a BL that changes 2× over the stroke: 0.24 N/A at −1 mm, 0.48 at 0 to +1 mm and 0.34 at +2 mm. I tested a constant gain error both ways on transfer 48:

| Variant | Retention |
|---|---|
| Leader trim, gain ×0.5 | 93.1% |
| Leader trim, gain ×1 | 92.8% |
| Leader trim, gain ×2 | 89.6% (Hold 43/48, Track 42/48) |
| Leader trim, gain ×2, +2 ms latency | 84.4% (Track 24/48) |
| FIT0483 trim, gain ×2 | 90.3% (Hold 45/48) |

**Fix to describe:**

- Calibrate the commanded force against the *peak* BL in the stroke, so the realised gain is never above 1.
- Or schedule ki on stroke position.
- Add a test with `trim_gain = 2`.

These runs use a constant gain. A force constant that changes with position, and the sign change at the mid-plane, are still not modelled.

### Claim 8: the dual-range pickup

- **What it shows.** The numbers recompute exactly from `wild/dual/*.json`. The ±10 mN dual 0.2 N run produces the same per-family success counts as the ±2 mN single stage. That is expected: every low-force family (Touch, Fragile, the gentle Squeeze holds) runs below 0.2 N, where the model replaces the band with h × 0.2 N (0.4 mN). The simulation therefore confirms the hand rule `range ≤ 2 mN / h`, not the physics. The physics rests on two unverified assumptions:
  - hysteresis scales with the stage's full range;
  - a second Hall reading can be handed over cleanly at the stop.
- **Compliance.** WILD.md quotes 95.8 → 89.2% at 4000 N/m on development. The stored tune run at 4000 N/m is 78.9%, a 10.8-point loss. It is already in `wild/dual/` but not in the report. The linear spring is pessimistic above 0.2 N, so the true cost lies between these numbers and zero.
- **Price.** The $2.13 MLX90393 figure was retracted by sensing (`sensing/candidates.py` line 25: a search-snippet error). The cited source price is $2.39 at qty 1 or $1.78 at 30 (LCSC C2649492, `econ/prices.csv` line 54).

### Claim 9: the kill table

The arithmetic checks:

- 1/60 s + 10 ms = 26.7 ms.
- A delay of 1.5 frames + 10 ms = 35 ms gives 2·sin(π·5·0.035)·0.1/√2 = 0.074 N rms.
- 0.5 gf / 0.374 kg = 0.013 m/s².
- The wrist sensor's 0 N of grip is Newton's third law for an internal squeeze.

The vision kill is specific to the 60 fps DIGIT class. A 240 fps camera meets 15 ms with the same assumed 10 ms processing. The Track error assumes no feedforward, but the demand is known in advance. The kill should read "killed at 60 fps; at ≥240 fps the obstruction limit is met and processing time decides."

### Tests

The command was `PYTHONPATH=. revc/force/affordable/team/q python3 -B -m unittest revc.force.affordable.team.wild.test_ideas …test_coil …test_trim …test_dual …test_sim2`. It ran 16 tests in 5.3 s, all OK with none skipped (log: `verify-wild/tests.log`).

The tests check the calculations, the copy-identity of the simulator and the plumbing. No test guards a retention claim. In particular, nothing fails if the trim stops beating dither at ×3 friction, or if a high force constant degrades it.

### Process notes

- I could not check the encoder-coarsening claim: there is no saved output or script in the project.
- `sim2` puts `wild_reaction` in a global `inline double`. That is safe in one-process-per-run use but would race if trials ran in threads within one process.
- The trim is not tied to the motor's inhibit or trip state. It releases only on `opening`, or by decay when not allowed. Its force is bounded at ±0.15 N, but power cutoff and fault release were not exercised (protocol "Hold learning to the same rules").

## Suggested changes to WILD.md (not made by me)

1. Claim 2 and the leader architecture line:
   - State that on 48 transfer devices d3+creep beats the trim by 4.3 [1.0, 8.1] points and passes One gram (92%) where the trim does not (68%).
   - Call the ×1.5 advantage unresolved; keep the ×3 result.
2. Price: replace "spare DRV8833 bridge $0" with about $0.61–0.80 per hinge for half a DRV8833, plus 2 PWM outputs, and note the board change.
3. Force constant: add the ×2 result and a calibration rule (command against peak BL), or a stroke-scheduled gain.
4. Dual-range: report the tune compliance result (78.9% at 4000 N/m). Say plainly that the hysteresis benefit is an assumption carried through the model, not a simulation finding. Use the $2.39 or $1.78 MLX90393 price.
5. Vision kill: limit it to 60 fps sensors.
