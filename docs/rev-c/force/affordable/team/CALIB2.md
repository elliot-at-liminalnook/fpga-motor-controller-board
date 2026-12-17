# Calibration recipe that keeps One gram under unit spread (calib2)

**Conclusion (19:40 EST, simulation only; nothing is measured).**

- **The cheapest lift I found is a station self-test of about 1.4 s that picks one
  of two per-unit settings.** I call the recipe `sel`.
  - **What it does.** The unit holds 4.5 N against the station stop under its own
    control law, and the station reference cell reads the force ripple (peak to
    peak over the last 0.3 s).
  - **The rule.** If the ripple is above 5 gf, the unit is in a limit cycle, a
    self-sustained oscillation. The recipe then sets the load-friction
    feedforward (law `traction`) to 0 and retests.
  - **Cost.** No hardware and no new instrument. It adds 1.42 s of powered station
    time on average (2.48 s maximum). That is **+$0.02 per accepted hinge**
    (calculation, from econ's $45/h and 9 starts per 8 accepted). Yield is
    unchanged, because no unit is rejected.
- **On 96 fresh transfer devices (indices 256–351), scored once:**
  - Frozen arm (e) of `spread/arms.py`: **94.1 %** [91.1, 96.8], One gram
    **39/49 = 79.6 %**.
  - `sel`: **94.8 %** [92.3, 97.2], One gram **40/49 = 81.6 %**.
  - Paired difference: +0.8 points [−0.6, +2.4]. No family lost anything, and there
    were 0 exceptions.
- **On spread's devices 0–95 (not fresh: spread had scored them; I did not use
  them for design):**
  - Arm (e) reproduces spread's `gain_bk3` exactly: 0 of 576 rows differ. It keeps
    94.3 %, One gram 38/50 = 76 %.
  - `sel` keeps **95.7 %** [93.3, 97.9], One gram **41/50 = 82 %**. That is 3 units
    gained and 0 lost.
- **Pooled over 192 devices:**
  - Retention: `sel` 95.3 % [93.6, 96.9] against (e) 94.2 % [92.3, 96.0]. The paired
    difference is **+1.1 points [+0.1, +2.2]**.
  - One gram: 81/99 = **81.8 %** [73.6, 89.0] against **77.8 %** [69.2, 85.9].
  - Chance that One gram falls below the 75 % floor (device bootstrap): **0.05**
    with `sel`, against 0.24 with (e).
  - Squeeze: 151 against 147 of 157.
- **The 74 % in the task is arm (d), not (e).** That arm scales the dither to the
  identified band. Arm (e), with the dither fixed at 3 N, had 76 % on 0–95. The
  frozen recipe is therefore near the floor, not below it, and `sel` adds about 4
  points of One-gram margin.
- **What does not work** (train): correcting friction constants does not lift One
  gram.
  - A two-load station loop meant to identify load friction gave implausible fits,
    because the drive stick-slips against the stop.
  - TRUE Coulomb friction, TRUE traction, a breakaway trim, and the dither scaled to
    the true band all leave One gram unchanged or worse. So do TRUE kt, R and drag,
    and kp ×0.8 or ki ×0.5.
  - A fixed 4.05 N dither is worse: 36/57 against 43/57.
  - Rejecting units the self-test flags would cost about +$37 per accepted hinge
    (calculation), and 15 of the 18 flagged units pass One gram anyway.
- **Why the losses are not about constants.** They are ripple failures of two kinds.
  - A traction-driven limit cycle (10–40 gf). The self-test catches it: it flagged
    all 3 such units on the fresh devices, plus 15 false alarms.
  - A marginal ripple of 2.3–3.6 gf against the 2 gf limit. No station load I tried
    exposes it, and no constant fixes it. It accounts for 7 of `sel`'s 9 remaining
    losses on the fresh devices.

All numbers below are simulation unless marked as calculation.

## Question

Under calib's per-unit spread (`calib/truth.py` SPREAD, applied relative to
P_priced as in `spread/arms.py`), the priced recipe left One gram at 37/50 (arm d; arm e 38/50) on
transfer 0–95. The task: find the cheapest change to the calibration recipe or the
per-unit settings that lifts it, without changing the frozen design's hardware.

## What was tried (all designed on TRAIN devices with spread)

| Idea | How | Train result (One gram kept of 57 train reference successes, devices 0–111) |
|---|---|---|
| (e) frozen recipe | spread arm (e), bit-identical (test) | 43 |
| Two-load station loop to identify load friction (`L_*` recipes) | triangle current ramp against the station stop to ~6 N; joint fit i = (F + gx + s(c + tr·F))/NA (calib `identify.motor`) | **failed**: train 0 fit NA 10.4 vs 20.4 true, traction −0.39 (`smoke2.py` trace). The drive stick-slips on the up leg and sticks on the down leg, so few samples are sliding. Not pursued |
| TRUE traction (oracle) | law traction = true per_load | 43 (e_trT; 44 on a 112-device superset run) |
| TRUE Coulomb (oracle) | | 43 |
| Breakaway trimmed ×0.9 / ×0.8 | | 43 / 44 |
| Dither 3 N × true band / nominal band | | 41 |
| TRUE traction + scaled dither | | 43 |
| Fixed dither 2 N / 4.05 N | | 42 / 36 (4.05 N from the 112-device run) |
| traction = 0 / 0.5 × nameplate | | 44 / 45, **but a nearly complementary set of units fails** |
| unit oracle (all TRUE drive and sensor constants) | spread `unit_oracle` | 47 (112-device run) |
| **station self-test pick (`sel`)** | below | rule simulated on the train self-test log: about 50; full run on train 0–23: 10/12 against 9/12 |

**Finding that set the direction.** With nameplate traction (e) the lost units are
mostly in a large limit cycle: One-gram ripple 13–39 gf, low Coulomb and load
friction (`whyfail.py`). With traction 0 those units pass, but high load-friction
units fail instead. The two loss sets overlap in only 5 units (12, 29, 37, 69 and 79).
So a per-unit choice between the two settings could recover most losses, if
something observable on the station tells them apart.

## The recipe `sel` (deployable)

1. Station gain point and power-up breakaway exactly as arm (e).
2. **Station self-test.** The unit runs its own finished control law, and the
   target follows the protocol's public One-gram schedule (rise, then hold
   4.5 N, 1.24 s). The unit presses the station stop: position fixed at 0.5 mm,
   station load constants pad 0.2 mm and load_mass 15 g, not the device's test
   object. The station reference cell is read at 1 kHz with 0.5 mN noise. Ripple is
   the peak-to-peak over the last 0.3 s.
3. If the ripple is at most 5 gf, keep (e). Otherwise set `traction=0` and retest.
   If that is also above 5 gf, try `traction=0.5×`. Keep the first setting that
   passes, or failing that the setting with the least ripple.
   The 5 gf threshold was chosen on TRAIN (`selftest_v1_train.log`). It falls in
   a gap in arm (e)'s station ripple, between 4.6 and 5.4 gf.
4. Constants come only from the station reference cell, the unit's own sensors
   and its commanded current. No hidden value reaches the law.

Station time per unit: gain point 1.20 s + self-test mean 1.47 s, maximum 2.48 s,
for a total of 2.67 s powered. Handling and fixturing are not included; econ prices
those as operator minutes.

## Final comparison: 96 fresh transfer devices 256–351 (`pooled_FINAL_transfer.json`)

Retention is the protocol mean of the fraction of reference successes kept over
families 1, 2, 3, 4, 5 and 10. The CI is a bootstrap over whole devices (2000
resamples). Each cell gives kept / reference successes, and then the
unconditioned success count (u), which includes successes where the reference
failed. Reference unconditioned successes: Touch 96, Fragile 96, One gram 49,
Hold 96, Squeeze 76, Track 96. Exceptions: 0 in all arms, and 0 breakaway
fallbacks.

| Recipe | Mean [95 % CI] | Touch | Fragile | One gram | Hold | Squeeze | Track |
|---|---|---|---|---|---|---|---|
| (e) frozen spread arm | **0.941** [0.911, 0.968] | 95/96 u95 | 90/96 u90 | **39/49 = 0.796** u60 | 96/96 u96 | 70/76 u75 | 96/96 u96 |
| `sel` self-test pick | **0.948** [0.923, 0.972] | 95/96 u95 | 90/96 u90 | **40/49 = 0.816** u61 | 96/96 u96 | 72/76 u77 | 96/96 u96 |

- Paired `sel` − (e) on the fresh devices: **+0.8 points [−0.6, +2.4]**. On One gram `sel` gained 2
  units (267 and 347, both in a limit cycle under (e)) and lost 1 (332).
- Picks on the fresh devices: (e) 78 units, traction 0 on 18 units. traction 0.5× was never needed.
- **Station self-test as a predictor.** It flagged all 3 units whose One-gram test
  went into a limit cycle under (e), and 15 more that passed the test anyway. So it
  is sensitive but not specific. Switching those 15 cost one unit (332).
- **Yield.** 100 % for both recipes. Neither rejects any unit. Arm (e)'s breakaway
  fell back on 0 of 96 units here; unit 23 of the earlier population is the known case.
- **Price change per accepted hinge (calculation).** `sel` costs +1.47 s ×
  $45/h × 9/8 = **+$0.02**. Reject-on-flag would cost +$36.7 on econ's $159.14
  ($159.14 / (1 − 18/96) − $159.14), and keep-on-flag recovers the same units for
  $0.02.


**Same recipes on spread's devices 0–95 (run after the fresh run, recipes
unchanged).** These devices are not fresh: spread had scored them. Reference
unconditioned successes: Touch 96, Fragile 96, One gram 50, Hold 96, Squeeze 81,
Track 96. The run is in `pooled_FINAL0_transfer.json`.

| Recipe | Mean [95 % CI] | Touch | Fragile | One gram | Hold | Squeeze | Track |
|---|---|---|---|---|---|---|---|
| (e) = spread `gain_bk3` (0/576 rows differ) | **0.943** [0.917, 0.969] | 96/96 u96 | 93/96 u93 | **38/50 = 0.76** u58 | 96/96 u96 | 77/81 u82 | 94/96 u94 |
| `sel` | **0.957** [0.933, 0.979] | 96/96 u96 | 93/96 u93 | **41/50 = 0.82** u61 | 96/96 u96 | 79/81 u84 | 94/96 u94 |

On these devices the paired difference is +1.4 [0.0, +3.1]. On One gram `sel` gained
3 units and lost 0. It picked traction 0 on 10 units. The breakaway fell back to
nameplate on unit 23, the known case, in both recipes.

**Pooled, 192 devices** (`pooled_FINAL.json`, `FINAL_both_onegram_ci.log`):

| Recipe | Mean [95 % CI] | One gram kept [device-bootstrap 95 % CI] | P(One gram < 75 %) | Squeeze | Station s/unit (powered) | Yield | Δ$ per accepted hinge |
|---|---|---|---|---|---|---|---|
| (e) | 0.942 [0.923, 0.960] | 77/99 = 0.778 [0.692, 0.859] | 0.24 | 147/157 | 1.21 | 100 % | 0 |
| `sel` | 0.953 [0.936, 0.969] | 81/99 = 0.818 [0.736, 0.890] | 0.05 | 151/157 | 1.21 + 1.42 = 2.63 | 100 % | +0.02 |

The pooled paired difference is **+1.1 points [+0.1, +2.2]**. On One gram `sel`
gained 5 units and lost 1. Touch, Fragile, Hold and Track are identical between the
two recipes.

**Information rule.** Devices 256–351 were scored once, with both recipes
frozen before the run: the threshold, settings and order all came from train.
Devices 0–95 were scored next, with the same frozen recipes.
Afterwards I looked at the per-unit failures on those devices for diagnosis only.
Nothing was re-tuned on them.

## Hand calculation and test (link: the self-test's held force)

The law holds its own corrected reading at 4.5 N. That is ls·(raw(F) − tare) =
4.5, with raw(F) = β·F + bias + nl·(F/R)², R = 7.649 N, and the tare close to the bias.
So the true held force F solves ls·(β·F + nl·F²/R²) = 4.5. The station mean over
the last 0.3 s should equal it within 4 mN. That tolerance covers hysteresis
(1.95 mN/β), tare noise, a dither residue and station noise.

Train 0–5 (`handcheck_train6.log`): simulation minus hand = +0.97, +0.96, +1.82,
+0.52, +0.17 and −0.04 mN, all inside 4 mN.
`test_calib2.test_hand_vs_selftest_mean_force` fails outside 4 mN, and it skips
units in a limit cycle. **Remaining gap:** a +0.5 to +1.8 mN bias, consistent with
the sign of the hysteresis on a rising approach. Its size is not derived.

Other tests:
- `test_arm_e_is_spread_gain_bk3` checks that arm e equals spread's arm (e)
  (law, world and rig dicts).
- `test_pick_rule` checks the selection logic and the station seconds.

3 tests, about 2 s, all pass.

## What this does not cover

- **The station contact model.** I override only `pad` and `load_mass` with station
  constants. I did not verify which other per-device world fields describe the
  test object rather than the finger's own face. If any of them do, the self-test
  partly sees the test object. That would leak information, and it would inflate
  `sel`. calib's station procedures (`stop_steps`) carry the same caveat.
- **The marginal-ripple failures** (2.3–3.6 gf against the 2 gf limit) are unsolved.
  They are 7 of `sel`'s 9 One-gram losses on transfer.
  - A softer or stiffer station load does not expose them (`smoke5.py`, train).
    I tested pad 0.05, 0.2 and 0.6 mm. At every pad the failing units (29, 37 and 13)
    show *lower* station ripple than six passing units. Station ripple is therefore
    no basis for rejecting them.
  - pad = 0 raised the bench error "transmission needs shorter integration".
  - No tried constant fixes them either: they fail even with TRUE constants. So
    neither re-calibration nor rejection on a station test can buy them back here.
- **Gain trims and TRUE kt, R and drag do not help** (train, the 57 One-gram
  reference successes, `abl2_train*`). kp ×0.8, ki ×0.5, TRUE phase_R and TRUE
  drag each lose exactly the same 14 units as (e). TRUE kt with newton_A also keeps
  43, but loses a different set.
  - The kp and ki trims change nothing at all. Those law fields may be inactive in
    this law mode. I did not check that.
  - All TRUE constants together (spread's unit oracle) keep 47. They recover 6
    units and lose 2 others. That is the most per-unit identification of these
    fields could buy, and no single field carries it.
- **Scope.** Families 6–9 are not scored. Only the 'bench' condition is used. The
  spreads are calib's assumptions, not measurements. Wear and in-service
  re-identification are not crossed with the self-test.
- **Run rule.** Every run was a serial single-thread light job (`team/run`) in
  chunks of 60 s or less. The heavy queue was busy, and one queued attempt
  (`q`, 64 devices) was cancelled before it started.

## Failures kept

- The `L_*` two-load loop recipes gave implausible fits (`smoke2.py` trace).
- The first ablation run crashed on a KeyError: `kp` is not in the profile's law
  dict. It was fixed by reading `lab.LAW`. The outputs are in
  `revc/out/affordable/team/calib2/failed_abl2_keyerror/`.
- A queued 64-device job was cancelled while it waited for the lock.

## Files and reproduction

- Code: `revc/force/affordable/team/calib2/`. It contains `recipes.py` (recipes,
  self-test, pick rule), `explore.py` (serial scorer), `analyse.py` (pooling,
  bootstrap and price), `whyfail.py`, `smoke*.py` (probes) and `test_calib2.py`.
- Outputs: `revc/out/affordable/team/calib2/`, which contains `rows_*`, `info_*`
  and `summary_*` per chunk, `pooled_FINAL_transfer.json`,
  `FINAL_transfer_pooled.log`, `selftest_v1_train.log` and `handcheck_train6.log`.
- Final run (6 chunks, run serially):
  `for s in 256 272 288 304 320 336; do revc/force/affordable/team/run python3 -B -c "from revc.force.affordable.team.calib2 import explore as X; X.run('transfer', $s, 16, ['e','sel'], (1,2,3,4,5,10), 'FINAL_transfer_$s')"; done`
  then `revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.calib2.analyse FINAL_transfer`.
- Test: `revc/force/affordable/team/run python3 -B -m unittest revc.force.affordable.team.calib2.test_calib2`.
