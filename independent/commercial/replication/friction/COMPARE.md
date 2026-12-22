# Friction versus milliamperes: blind answer against ours

Written 2026-12-21 23:12 UTC. Project values: `revb/profiles.json`, identical at `b4a9646` and `e77d0b55`.

## Finding

**Both answers agree: on geared joints, friction is a much larger torque error than 2 mA of current, before and after fitting.**
The same recordings give the same errors once both sides use the same definition. Our document still needs nine corrections.
The three that matter most:

1. Our "error from current alone" for servos already contains a fitted line and offset. With the motor's own constant, it is 43–73%, not 29–38%.
2. The AK10-9 figure of 3.07 N·m is mostly the motor losing torque at high current. It is not gear friction.
3. We say nothing about 200 mA on the finger. It is 20–29% of the load, so it matters there.

The blind answer is weaker on one main point. It found no output-torque results for 8:1 to 10:1 gears. We cite three.

## 1. What a current error is worth

Both are right, for different quantities. **Ideal** (ours) is current × motor constant × gear ratio, the error in *calculated* torque.
**Delivered** (blind) also multiplies by the profile's efficiency, the change in *output* torque while lifting.
Our column is headed "As output torque" but holds the ideal figure. `CLAIMS.md` uses the delivered basis (92.4 mA = 0.053 N·m), so our own documents differ.

| Joint and load | 2 mA, ideal / delivered | 20 mA | 200 mA |
|---|---|---|---|
| Finger, 0.14 N·m | 0.29 / 0.20% | 2.9 / 2.0% | 29 / 20% |
| Arm, 1.6 N·m | 0.050 / 0.040% | 0.50 / 0.40% | 5.0 / 4.0% |
| Leg, 8.64 N·m | 0.015 / 0.013% | 0.15 / 0.13% | 1.5 / 1.3% |

Hand check: 0.002 A × 0.02 × 10 = 0.0004 N·m; × 0.7 = 0.00028 N·m; ÷ 0.14 = 0.29% and 0.20%.

## 2. Same recordings, same definition

Our code was re-run on the blind split (0.15 m arm held out) with their metric (RMS error over RMS load). **Reimplementation on published measurement.**

| Servo | Best single constant: blind / ours | After best friction model: blind / ours |
|---|---|---|
| XM430 | 40.9 / 40.6% | 33.4 / 34.1% |
| XM540 | 46.6 / 50.7% | 25.7 / 26.6% |
| XH540 | 37.0 / 46.4% | 24.2 / 25.8% |

The before-fit gaps come from method, not data. The blind code removes rotor inertia and trains on all rows; ours does neither. With both changes, our loader gives 46.9% (XM540) and 37.0% (XH540).
The published 14–24% after fitting (ours) and 24–33% (blind) differ by definition: average against RMS, and our removal of rows with over 10% inertia torque.

Error using the motor's own constant, average error over average load, gravity-dominated rows: XM430 **49%**, XM540 **73%**, XH540 **43%** (0.49, 0.83, 0.47 N·m).
These were already in `dxl_result.json` under `ideal_motor_ke_times_i`, but the document did not report them.
The blind answer could not settle XM430's constant (2.1 or 3.2 N·m/A). Our separate voltage and speed check gives 2.46.

| ergoCub, fitted on the other leg (RMS/RMS) | Single constant: blind / ours | After: blind / ours |
|---|---|---|
| Right hip roll | 47.5 / 46.8% | 30.8 / 26.9% |
| Left hip roll | 40.7 / 40.4% | 23.0 / 20.7% |

Hip yaw also agrees. Ours is 687 and 730 mA RMS over all motion. Theirs is 731 and 752 mA after removing an acceleration term.
Our 867 and 940 mA are medians during slow steady motion only. After fitting, our 1.0–1.9 N·m average is 217–413 mA; theirs is 298 and 265 mA RMS.

## 3. The three joints

| Joint | Before: blind central (range) / ours | After: blind central (range) / ours |
|---|---|---|
| Finger | 43% (16–67) / 3.3% tendon projection, 60% XL330 servo | 22% (2–51) / none given |
| Arm | 25% (10–67) / 35% AK80-9 | 13% (1.2–51) / 24% as a 95% limit, about 12% RMS |
| Leg | 11% (5–25) / 14% AK80-9, 5.3% capstan, 0.4% cable | 6% (0.6–19) / 4.5% as a 95% limit, about 2.3% RMS |

The RMS conversion divides 0.39 N·m by 1.96. That is an **estimate** and assumes bell-shaped errors.

- **Arm and leg: ours is better founded.** The blind central value is the project's own efficiency, a synthetic input. AK80-9 is a torque-sensor result on a real 9:1 gear (arXiv 2110.01562, section on system identification, opened).
- **But our 0.39 N·m is optimistic.** The authors scored the same data they fitted, after a 2 Hz filter. We did not say so.
- **Finger before fitting: theirs is better founded.** PACT (arXiv 2611.05302, "Effect of Tendon-Transmission Losses", opened) measured about 14, 24 and 32% loss at the three joints of a tendon finger, with a six-axis load cell, at one pose. As extra motor torque that is 16, 32 and 47%, or 5–14 times our 3.3% projection. Our projection covers two bearing pulleys only.
- **Their high case is a 3D-printed gearbox** (COMPAct, arXiv 2510.07197, opened). The authors blame print accuracy. It is a poor guide to a bought metal gear.
- **Their best case is too good for live use.** The 36 mA residual comes from averaged steady-speed samples. The same paper reports ripple of up to 310 mA amplitude at 25°/s, 99% of the mean current. Averaging hides it.

## 4. When milliamperes start to matter

Our document gives no threshold. The blind arithmetic is correct. Current error adds 10% to the total once leftover friction is below 2.18 times the current error:

| Leftover friction, % of load (ideal / delivered) | 2 mA | 20 mA | 200 mA |
|---|---|---|---|
| Finger | 0.62 / 0.44 | 6.2 / 4.4 | 62 / 44 |
| Arm | 0.11 / 0.09 | 1.1 / 0.87 | 10.9 / 8.7 |
| Leg | 0.032 / 0.029 | 0.32 / 0.29 | 3.2 / 2.9 |

- **2 mA:** no source on either side reaches these levels on these joints.
- **20 mA:** close on two joints. With our low tendon projection (3.3%), going from 2 to 20 mA adds 31% to the finger's total error. With PACT's 14% loss it adds 1.5%, or 5.6% after a typical fit. On a 0.4% cable stage it adds 6.6% on the leg. The blind answer missed that cable source (arXiv 1806.10632, opened).
- **200 mA:** matters on the finger in every case here except high friction. On the leg it adds 5% to a 0.39 N·m residual, or 19% if that residual is read as 0.20 N·m RMS.

## 5. Corrections our documents need

In `docs/independent-commercial/EVIDENCE-MECHANICS.md`:

1. **Headline.** Replace "In geared joints, torque calculated from motor current is typically wrong by 14–60% of the load." with "In geared joints, torque calculated from motor current, the motor's own constant and the gear ratio is typically wrong by 14–73% of the load."
2. **Mixed measures.** After "A fitted friction model still leaves about 5–27%." add "The 5% is a 95% limit that its authors scored on the data they fitted, at 8.64 N·m; the same limit is 24% of a 1.6 N·m load. The 27% is an average error on motion the fit never saw."
3. **Column basis.** Change the heading "As output torque" to "As calculated torque, perfect gears" and add "With the project's assumed gear losses, the output changes by 0.7, 0.8 and 0.9 times these amounts: 0.20%, 0.40% and 0.13% of the load."
4. **Servo row.** Replace "0.30, 0.43, 0.32 N·m MAE (30%, 38%, 29%)" with "0.49, 0.83, 0.47 N·m MAE (49%, 73%, 43%) with the motor's own constant; 0.30, 0.43, 0.32 (30%, 38%, 29%) with the best straight line". Add to the harmonic 160:1 row "with the best straight line".
5. **AK10-9 row.** Replace "3.07 N·m RMS with the catalog motor constant" with "0.63 N·m MAE with a fitted motor constant and constant friction", and "0.42 N·m MAE" with "0.42 N·m MAE after adding motor saturation and load-dependent friction". (An earlier version of this line added "partly fitted on the same data". That was too strong: the paper fitted the load-dependent term on this type of test and does not say which data gave 0.42.) Add below the table "The catalog constant missed by 3.07 N·m RMS over the full 50 A range. That is mostly motor saturation, not gear friction: within ±15 A it did about as well as the fitted constant."
6. **AK80-9 fit.** Replace "After fitting, the AK80-9 authors report 95% of errors under 0.39 N·m, which is 30 times the 20 mA limit." with "After fitting, the AK80-9 authors report 95% of errors under 0.39 N·m, which is 30 times the 20 mA limit. They scored the same data they fitted, after a 2 Hz filter, so live use would do worse."
7. **Finger and 200 mA.** After "This assumes the two errors are independent." add "The finger is less forgiving. There 200 mA is worth 20–29% of the load, which is too coarse. Going from 2 to 20 mA adds about 31% to the total error with our low tendon projection, but only 1.5% with the 14% loss measured on a real tendon finger." Add the threshold table from section 4.
8. **Tendon evidence.** Replace "| Finger tendon resistance | **Plausible, not measured** | No open tendon data found |" with "| Finger tendon resistance | **Our projection is probably low** | PACT measured 14%, 24% and 32% loss at three finger joints, at one pose, against our 3.3%. No open raw recordings found |". Link [PACT](https://arxiv.org/abs/2611.05302).

In `docs/independent-commercial/STATUS.md` (coordinator's file):

9. Replace "Use 0.37 N·m plus 8.8% of load for a planetary joint." with "Use 0.37 N·m plus 8.8% of the calculated motor-side torque (current × motor constant × gear ratio) for a planetary joint." In the paper the 8.8% multiplies current torque. At 8.64 N·m the present wording gives 1.13 N·m instead of 1.24.

The conclusion "milliampere accuracy is no reason to build a custom controller for a geared joint" stands for 2 mA.

## Not settled

- The low arm and leg case (0.09 N·m + 4% of load) comes from an article crediting Katz. The thesis returned HTTP 405 to both of us. Cheetah 3's ±10% is known only from search extracts.
- No after-fit result exists for a tendon finger. The finger figures after fitting borrow a ratio from other gears.
- Both sides use the same servo and ergoCub recordings, so agreement checks the arithmetic, not the world. Neither set has a torque sensor.
- Smoothness, small changes in current, contact detection and loop stability were not compared.
- Capstan, temperature and learned-model rows were not reopened. The cycloidal paper was read only through a fetch summary, which found no statement that 0.97 N·m was on held-out data.

## Reproduce

From `independent/commercial`, about 4 s per servo. Existing results: `external/mechanics/*_result.json`, `replication/friction/*.json`.

```
bin/light python3 -I - <<'P'
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'external/mechanics')
import numpy as np, dxl, ergocub as eg, friction_fit as ff
def show(n,e,y): print(n,'%.1f%% MAE/mean  %.1f%% RMS/RMS'%(100*abs(e).mean()/abs(y).mean(),100*np.sqrt((e**2).mean()/(y**2).mean())))
for m in ('xm430','xm540','xh540'):
    d=dxl.stack(dxl.load(m)[0]); t=d['length']==0.15; ke=dxl.voltage_check(d)['all']['ke_output_vs_rad']
    show(m+' own constant, all logs, gravity rows',(ke*d['i']-d['tau'])[d['ok']],d['tau'][d['ok']])
    for k in ('proportional','extended'):
        e=ff.predict(ff.fit(k,d,d['ok']&~t),d)-d['tau']
        show(f'{m} {k} all rows',e[t],d['tau'][t]); show(f'{m} {k} gravity rows',e[t&d['ok']],d['tau'][t&d['ok']])
    J=ff.fit('extended',d,~t)['w'][-1]; y=d['tau']+J*d['a']; k=(d['i'][~t]@y[~t])/(d['i'][~t]@d['i'][~t])
    show(m+' single constant, rotor inertia removed',(k*d['i']-y)[t],d['tau'][t])
D={s:eg.stack(eg.load(s,'hip_roll')) for s in 'lr'}
for a,b in ('lr','rl'):
    for k in ('proportional','extended'):
        d=D[b]; e=ff.predict(ff.fit(k,D[a],D[a]['ok']),d)-d['tau']; show(f'hip roll fit {a} test {b} {k}',e[d['ok']],d['tau'][d['ok']])
for s in 'lr':
    d=eg.stack(eg.load(s,'hip_yaw')); print('hip yaw',s,'%.0f mA RMS'%(1e3*np.sqrt((d['i'][d['ok']]**2).mean())))
P
```
