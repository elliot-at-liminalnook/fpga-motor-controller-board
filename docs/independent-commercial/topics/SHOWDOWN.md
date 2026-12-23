# A bought moteus matches Revision E on fingers only while its slow current noise is at most a few milliamps higher

**With a fingertip force sensor and a 0.25 ms force loop, moteus tied with Revision E as long as its slow current noise was no more than about 1 to 7 mA per phase above Revision E's.** Against a quiet Revision E (3 mA) the tie ends at 6 to 8 mA. If Revision E's own board has 10 or 23 mA, it ends at 11 to 13 or 26 to 27. **Nobody has measured either drive.** Our estimate for a moteus c1 starts at 14 mA per reading, and nobody knows how much of that is slow.

**Late commands did not break the tie, once the force loop was tuned for them.** The maker's firmware, run in an emulator, is sometimes late at 4,000 commands a second. With settings chosen for punctual commands, that cost up to 8 points on a hard wall with stock firmware and 15 with our full image. With settings chosen for the real delays it cost at most 2.

**At equal milliamps moteus was not worse, with one exception.** On a bare hard wall with a 1 ms loop and fast noise, Revision E was better by 6 points. Elsewhere its possible advantage is a quieter current reading. This holds for the same helper board and the same loop time. It does not decide whether to build a custom finger drive.

**The tie held in a harder check.** With a noisier fingertip pad and the slower, fuller simulation, on 48 other tendon fingers, moteus passed 47 and Revision E 46 with the settings used here. Better settings did that, not the finest current range. With older settings the finest range passed 35 of 48, the coarse one 36 ([fresh fingers](FRESH.md)). *Added on 2026-12-22.*

**Which older conclusion survives?**

- [FINGERS](FINGERS.md) said a bought drive ties. **That survives with two conditions:** the noise limit above, and a helper loop near 0.25 ms, tuned with the real delays.
- [TASKS](../TASKS.md) said the custom controller wins fine force. **That survives only in part.** With the noise TASKS assumed, 0.6 code and fast, the drives tie even at its 1 ms loop, once moteus uses its finest range and better settings. With more noise, TASKS' ranking returns: at 1 ms on its wall a quiet Revision E wins above about 11 mA of fast noise, and at every slow level tried, 6 mA and up. TASKS' explanation, that slow noise hurts fine force, holds.
- FINGERS' 96% does not survive as a score. On these harder fingers even a perfect current source passed 78%.

Everything here is simulation. moteus rows execute the vendor's code; Revision E rows execute this project's code. The motors, fingers and noise are ours. *Written 2026-12-22 07:13 UTC, after an independent review. What changed is listed [below](#what-the-review-changed).*

## Terms

- **Slow noise**: error in the current reading that wanders, here mostly below 100 Hz. **Fast noise**: a new random error at every reading. Both are quoted RMS, per motor phase.
- **Code**: one step of the converter that reads current. One code is 10.1 mA on moteus at its finest range (`csa_gain` 40) and 4.9 mA on Revision E's small-motor design.
- **Torque axis**: the part of the three phase currents that makes torque. Noise that is the same in all three phases cancels there.
- **Loop time**: how often a helper computer reads the fingertip and corrects the force. The delay is the same length.
- **Perfect source**: a drive that delivers exactly the current asked for.
- **Tie**: the whole 95% interval of moteus minus Revision E lies above −5 points. Fixed in `rule.json` before any final unit was opened.

## Where the answer flips

**The limit moves with Revision E's own noise.** "Five objects" runs seven jobs on soft to hard objects. "Bare wall" is the single stiff surface TASKS used, with three jobs. Slow noise, independent in each phase:

<!-- reference -->
| test set, 0.25 ms loop | Revision E slow noise, mA | moteus: tie no longer shown above, mA | average loss reaches 5 points at, mA | so moteus may be noisier by, mA |
| --- | --- | --- | --- | --- |
| five objects | 3 | 8 | 9 | 5 to 6 |
| five objects | 10 | 13 | 14 | 3 to 4 |
| five objects | 23 | 27 | 30 | 4 to 7 |
| bare wall | 3 | 6 | 7 | 3 to 4 |
| bare wall | 10 | 11 | 12 | 1 to 2 |
| bare wall | 23 | 26 | 30 | 3 to 7 |
<!-- end -->

The full picture against a 3 mA Revision E:

<!-- flip -->
| test set | loop, ms | noise | tie no longer shown above, mA | average loss reaches 5 points at, mA |
| --- | --- | --- | --- | --- |
| five objects | 0.25 | fast | 43 | above 47 |
| five objects | 0.25 | slow | 8 | 9 |
| five objects | 1 | fast | 28 | 35 |
| five objects | 1 | slow | below 6 | 7 |
| bare wall | 0.25 | fast | above 47 | above 47 |
| bare wall | 0.25 | slow | 6 | 7 |
| bare wall | 1 | fast | 11 | 16 |
| bare wall | 1 | slow | below 6 | below 6 |
<!-- end -->

**Take away: with a 0.25 ms loop, moteus tolerates about five times more fast noise than slow noise.** With a 1 ms loop, no tie was shown at any slow noise we tested, 6 mA and up.

**It repeats on new fingers.** The review doubted the numbers, so I ran 45 new units per finger and test set, never used before:

<!-- new units -->
| test set | noise | first units: tie lost, mA | first units: mean loss of 5 points, mA | new units: tie lost, mA | new units: mean loss of 5 points, mA |
| --- | --- | --- | --- | --- | --- |
| five objects | slow | 8 | 9 | 8 | 10 |
| bare wall | slow | 6 | 7 | 6 | 7 |
<!-- end -->

The fast-noise figure did not repeat as well. The first bare-wall units still tied at 47 mA and the new ones did not. **So read it as about 40 to 47 mA on both sets.**

<!-- fast pooled -->
| test set | moteus fast noise, mA | first units | new units | both, points | verdict |
| --- | --- | --- | --- | --- | --- |
| five objects | 6 | +0.8 (-0.4 to +2.1) | +1.1 (-0.3 to +2.3) | +1.0 (+0.1 to +1.9) | tie |
| five objects | 21 | +1.4 (-0.2 to +3.0) | +0.6 (-0.6 to +1.8) | +1.0 (+0.0 to +2.0) | tie |
| five objects | 47 | -3.7 (-6.0 to -1.3) | -4.6 (-6.8 to -2.4) | -4.1 (-5.7 to -2.5) | unresolved |
| five objects | 95 | not run | -13.0 (-15.7 to -10.5) | -13.0 (-15.7 to -10.5) | Revision E better |
| bare wall | 6 | -0.5 (-1.7 to +0.7) | -1.5 (-3.5 to +0.5) | -1.0 (-2.2 to +0.1) | tie |
| bare wall | 21 | -1.0 (-2.2 to +0.0) | -2.0 (-3.7 to -0.2) | -1.5 (-2.6 to -0.5) | tie |
| bare wall | 47 | -2.0 (-3.5 to -0.7) | -4.9 (-6.7 to -3.2) | -3.5 (-4.6 to -2.3) | tie |
| bare wall | 95 | not run | -40.5 (-43.7 to -37.3) | -40.5 (-43.7 to -37.3) | Revision E better |
<!-- end -->

## The average hides the finest job

Points lost against a 3 mA Revision E, by job:

<!-- flip by job -->
| job, 0.25 ms loop, slow noise | 6 mA | 10 mA | 15 mA | 21 mA | loss reaches 5 points at, mA | fast noise, 47 mA |
| --- | --- | --- | --- | --- | --- | --- |
| touch | -2 | -3 | -11 | -10 | 11 | -2 |
| fragile | +1 | -1 | -8 | -16 | 13 | -1 |
| gram | -7 | -31 | -71 | -79 | below 6 | -23 |
| hold | +0 | +0 | -7 | -10 | 14 | +0 |
| squeeze | +0 | +1 | -2 | -8 | 18 | +1 |
| wave | +7 | -1 | -4 | -13 | 16 | -2 |
| stair | -4 | -11 | -15 | -27 | 6 | +1 |
| all jobs, only trials the perfect source passes | -2 | -11 | -24 | -32 | 7 | -9 |
| gram (bare wall) | -3 | -30 | -63 | -67 | 6 | -3 |
| wave (bare wall) | +0 | +0 | +0 | -1 | 25 | +0 |
| stair (bare wall) | -6 | -26 | -68 | -93 | below 6 | -3 |
| all jobs, only trials the perfect source passes (bare wall) | -3 | -21 | -49 | -60 | 6 | -1 |
<!-- end -->

**Take away: one-gram force steps are already doubtful at 6 mA. Holding a grip is fine at 10.** The last row of each set counts only trials that a perfect current source passes. It is stricter, because trials nobody can pass hide a loss.

## How noisy could a real c1 be?

**Unknown, and it may well be over the limit.**

- The maker's plots for sister boards show 1.8 to 4.7 codes, taken at gain 20 (published measurement, see [QUIETFW](QUIETFW.md)).
- If that noise enters **after** the amplifier, gain 40 keeps the codes and halves the milliamps: 18 to 47 mA.
- If it enters **before** the amplifier, gain 40 doubles the codes and helps nothing: 36 to 95 mA.

QUIETFW estimates 14 to 48 mA per reading at gain 40. How much of it is slow, nobody knows. I first stopped at 47 mA. At 95 mA of **fast** noise, with settings searched for it, moteus lost 13 points on five objects and 40 on the bare wall.

**Recording at gain 20 and then 40 tells the two cases apart.**

## The kind of noise changes the limit

**Shared noise is harmless.** My first runs gave each phase its own noise, the bad case. Noise shared by all three phases, such as a moving reference voltage, cancels on the torque axis.

<!-- shared -->
| test set | noise in the three phases | mA per phase | mA on the torque axis | moteus minus Revision E at 3 mA, points | verdict |
| --- | --- | --- | --- | --- | --- |
| five objects | independent | 6 | 4.9 | -0.3 (-1.7 to +1.1) | tie |
| five objects | independent | 10 | 8.2 | -4.9 (-7.2 to -2.6) | unresolved |
| five objects | independent | 15 | 12.3 | -16.1 (-18.4 to -13.9) | Revision E better |
| five objects | half the power shared | 6 | 3.5 | +0.4 (-0.8 to +1.7) | tie |
| five objects | half the power shared | 10 | 5.8 | -0.8 (-2.8 to +1.0) | tie |
| five objects | half the power shared | 15 | 8.7 | -8.7 (-10.9 to -6.5) | Revision E better |
| five objects | all shared | 10 | 0.0 | +2.0 (+0.3 to +3.7) | tie |
| five objects | all shared | 21 | 0.0 | -4.3 (-5.7 to -2.9) | unresolved |
| bare wall | independent | 6 | 4.9 | -1.5 (-3.2 to +0.0) | tie |
| bare wall | independent | 10 | 8.2 | -18.0 (-20.7 to -15.3) | Revision E better |
| bare wall | independent | 15 | 12.3 | -38.8 (-41.2 to -36.3) | Revision E better |
| bare wall | half the power shared | 6 | 3.5 | +0.0 (-1.5 to +1.2) | tie |
| bare wall | half the power shared | 10 | 5.8 | -4.9 (-7.2 to -3.0) | unresolved |
| bare wall | half the power shared | 15 | 8.7 | -23.0 (-25.4 to -20.5) | Revision E better |
| bare wall | all shared | 10 | 0.0 | +0.5 (+0.0 to +1.2) | tie |
| bare wall | all shared | 21 | 0.0 | -3.0 (-4.7 to -1.5) | tie |
<!-- end -->

**Take away: the limit is about 5 to 6.5 mA on the torque axis.** Per phase that can mean 6 mA or more than 20. The last losses with "all shared" come from settings chosen for noise that is not there. **Record all three phases at the same moment and convert them.**

**Slower noise hurts somewhat more, but less than I first said.** Percent passed and points against Revision E in the same kind of noise. "Old" settings were searched for 100 Hz, "new" for that row.

<!-- kinds -->
| slow noise, bare wall, 0.25 ms | Revision E, 3 mA, % | moteus, 6 mA: old / new settings | moteus, 10 mA: old / new settings | moteus, 15 mA: old / new settings |
| --- | --- | --- | --- | --- |
| wanders below 10 Hz | 86 | 70 (-17) / 83 (-3) | 55 (-32) / 65 (-21) | 42 (-44) / 54 (-33) |
| wanders below 100 Hz | 88 | 86 (-1) / 88 (-0) | 70 (-18) / 72 (-16) | 49 (-39) / 50 (-38) |
| wanders below 1000 Hz | 88 | 87 (-1) / 89 (+0) | 88 (-0) / 89 (+0) | 81 (-7) / 87 (-1) |
| equal in every octave, 1 to 3,000 Hz | 88 | 79 (-9) / 87 (-1) | 67 (-21) / 76 (-11) | not run |
<!-- end -->

**Take away: look below about 300 Hz.** Noise that wanders up to 1,000 Hz hardly matters even at 15 mA.

## Can a real c1 hold 0.25 ms?

**Not every time, but it hardly matters after tuning.** The [image study](IMAGE.md) sent stock and patched firmware 4,000 torque commands a second in the emulator. I fed those extra delays into the fingers, with little current noise. "Later" means slower than stock's typical reply, so about half is expected for stock at 30 kHz. The slow tail does the harm.

<!-- late -->
| moteus c1 firmware | commands later than 0.25 ms | latest, ms | five objects, points | bare wall, points | bare wall, settings searched for it | tendon wave alone, % | tendon wave, searched, % |
| --- | --- | --- | --- | --- | --- | --- | --- |
| stock, 30 kHz | 45% | 0.68 | -0.6 (-1.3 to +0.0) | -7.7 (-9.4 to -6.2) | +0.2 (-0.7 to +1.2) | 36 | 100 |
| stock, 20 kHz | 3% | 0.44 | +0.1 (+0.0 to +0.3) | -0.2 (-0.7 to +0.0) | +0.0 (-1.0 to +1.0) | 98 | 98 |
| full image, 25 kHz | 95% | 0.76 | -0.4 (-1.1 to +0.2) | -15.1 (-16.8 to -13.6) | -0.5 (-1.2 to +0.0) | 0 | 100 |
| full image, 20 kHz | 24% | 0.61 | -0.1 (-0.4 to +0.2) | -4.7 (-6.4 to -3.0) | +0.0 (-1.0 to +1.0) | 62 | 100 |
| every command 0.2 ms late | 100% | 0.45 | -1.4 (-2.1 to -0.7) | -16.0 (-17.8 to -14.1) | not run | 44 | not run |
<!-- end -->

Nearly all of the loss with old settings is the tendon finger's 5 Hz force wave, which a small delay pushes over its limit. New settings bring it back.

**Slowing c1 to 20 kHz does not improve the fingers.** Here the control rate itself is also 20 kHz:

<!-- 20 kHz -->
| test set | 20 against 30 kHz, fast 6 mA, points | 20 against 30 kHz, slow 10 mA | the same, both with new settings | stock at 20 kHz with its late commands, against Revision E on time | full image, the same | stock, settings searched for it | full image, settings searched for it |
| --- | --- | --- | --- | --- | --- | --- | --- |
| five objects | +0.1 (-0.4 to +0.5) | -2.4 (-4.0 to -0.8) | not run | +1.3 (-0.1 to +2.5) | +0.8 (-0.5 to +2.1) | not run | not run |
| bare wall | +0.0 (+0.0 to +0.0) | -11.1 (-15.1 to -7.4) | -4.0 (-7.7 to -0.2) | -7.4 (-9.6 to -5.2) | -13.8 (-15.8 to -11.9) | -1.5 (-3.2 to +0.5) | -2.0 (-3.7 to -0.2) |
<!-- end -->

**Take away: stock c1 can stay at 30 kHz. The full image must slow down, and still ties.** With 10 mA of slow noise, 20 kHz cost about 4 points on the bare wall. This simulator puts voltages out 25 µs later than stock firmware can at 20 kHz, so these rows are pessimistic for stock. Time on the bus wire is left out, which is optimistic. Late commands and slow noise were not tried together.

## At equal milliamps moteus was not worse, except with fast noise on a hard wall at 1 ms

<!-- equal mA -->
| test set | loop, ms | noise | mA, moteus / Revision E | moteus minus Revision E, points | 95% interval | verdict |
| --- | --- | --- | --- | --- | --- | --- |
| five objects | 0.25 | slow | 10 / 10 | +3.1 | +1.2 to +5.1 | tie |
| five objects | 0.25 | slow | 21 / 23 | +2.5 | +0.3 to +4.8 | tie |
| five objects | 0.25 | fast | 21 / 23 | +2.2 | +0.7 to +3.7 | tie |
| five objects | 1 | slow | 10 / 10 | +3.7 | +1.0 to +6.3 | tie |
| five objects | 1 | slow | 21 / 23 | +2.4 | +0.3 to +4.7 | tie |
| five objects | 1 | fast | 21 / 23 | -0.8 | -3.2 to +1.5 | tie |
| bare wall | 0.25 | slow | 10 / 10 | +3.7 | +0.7 to +6.9 | tie |
| bare wall | 0.25 | slow | 21 / 23 | -0.7 | -2.7 to +1.2 | tie |
| bare wall | 0.25 | fast | 21 / 23 | +0.5 | +0.0 to +1.2 | tie |
| bare wall | 1 | slow | 10 / 10 | +4.4 | +1.5 to +7.2 | tie |
| bare wall | 1 | slow | 21 / 23 | -0.2 | -0.7 to +0.0 | tie |
| bare wall | 1 | fast | 21 / 23 | -6.4 | -9.1 to -4.0 | Revision E better |
<!-- end -->

The exception is fast noise with a 1 ms loop on the bare wall. Revision E averages 75 readings per update, and there that helped.

**moteus's small lead is real in this simulation.** I first called it luck of the search. With one set of settings for both drives and new units, it stayed:

<!-- same settings -->
| test set, both at 10 mA slow, same settings | moteus, damping in drive, % | moteus, in helper | Revision E, in drive | Revision E, in helper | as first run, points | both in drive | both in helper |
| --- | --- | --- | --- | --- | --- | --- | --- |
| five objects | 71 | 71 | 63 | 68 | +3.3 (+1.8 to +4.8) | +8.0 (+6.6 to +9.5) | +2.6 (+1.2 to +4.2) |
| bare wall | 70 | 71 | 62 | 64 | +6.2 (+3.5 to +9.1) | +7.9 (+5.4 to +10.6) | +6.9 (+4.0 to +9.9) |
<!-- end -->

Part of it is where damping is calculated: moving it into the drive did not help Revision E. **I did not find the rest.** So "milliamps decide, not the drive" was too strong.

## What if the custom board runs the force loop itself?

A custom drive could read the fingertip directly and skip the bus. At 0.1 ms, with little noise and equal search effort:

<!-- on board -->
| test set | perfect, 0.25 ms | perfect, 0.1 ms | moteus, 0.25 ms | Revision E, 0.25 ms | Revision E, 0.1 ms | gain for Revision E, points | Revision E at 0.1 over moteus at 0.25 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| five objects | 80 | 82 | 79 | 80 | 80 | -0.5 (-2.2 to +1.2) | +0.4 (-1.6 to +2.5) |
| bare wall | 90 | 93 | 87 | 89 | 91 | +1.7 (+0.0 to +3.5) | +4.2 (+2.5 to +6.2) |
<!-- end -->

**Take away: no gain on mixed objects, a few points on the bare wall.** The sensor would have to deliver 10,000 readings a second. We have not shown one that does.

## Why the two studies disagreed

I read both programs, then rebuilt each and changed one thing at a time. These rows use development units, so they explain but do not decide.

**What the rebuilds showed:**

1. **Current range.** TASKS' headline moteus used `csa_gain` 20, so 0.6 code meant 12 mA, not 6. Changing only that raised its passes from 28 to 36 of 40.
2. **Settings and pad noise.** A wider search with FINGERS' quieter pad (2 mN against 6.9 mN) took it to 40 of 40, level with the perfect source. I changed those two together; the quieter pad alone, at gain 20, gave 30.
3. **Friction.** In FINGERS a stuck joint does not move at all. In TASKS it stretches slightly before it slips. With that stretch, FINGERS' settings lose every one-gram trial at 1 ms.

**What reading the code showed, not tested alone:**

4. **Force law.** TASKS sends force error straight to motor torque. FINGERS puts a stiff position loop inside the force loop, which should absorb part of any current error. On TASKS' wall my search still chose TASKS' law.
5. **Loop time.** TASKS' force sensor gave 1,000 readings a second. FINGERS' winning rows used 4,000.
6. **Scoring.** TASKS judged one hard job, where a single bad moment fails the unit. FINGERS averaged eight jobs, which dilutes a loss in one.
7. **Drive.** TASKS ran moteus code. FINGERS used a model, so it could not see anything special to a real drive.

<!-- tasks step by step -->
| force staircase, bare wall, tendon | passes of 40 | median worst error, share of the limit |
| --- | --- | --- |
| TASKS rebuilt, perfect source | 38 | 0.41 |
| TASKS rebuilt, Revision E | 38 | 0.43 |
| TASKS rebuilt, moteus, gain 20 | 28 | 0.71 |
| TASKS rebuilt, moteus, gain 40 | 36 | 0.62 |
| searched settings (TASKS law), 2 mN pad, gain 40, 1 ms, 0.6 code fast noise | 40 | 0.24 |
| searched settings (TASKS law), 2 mN pad, gain 40, 0.25 ms, 0.6 code fast noise | 40 | 0.27 |
| TASKS law and pad, gain 20, 4.7 code fast noise | 0 | 2.25 |
| TASKS law and pad, gain 40, 4.7 code fast noise | 19 | 1.04 |
| searched settings (TASKS law), 2 mN pad, gain 40, 1 ms, 4.7 code fast noise | 28 | 0.86 |
| searched settings (TASKS law), 2 mN pad, gain 40, 0.25 ms, 4.7 code fast noise | 35 | 0.69 |
<!-- end -->

**TASKS' failures were narrow.** Rerunning 18 of its units in the full switched simulation gave its own ranking again, but every moteus miss was within 1.5 times the limit:

<!-- margin -->
| full switched bench, TASKS units | units | within the limit | within 1.25 x | within 1.5 x |
| --- | --- | --- | --- | --- |
| Revision E | 18 | 18 | 18 | 18 |
| moteus gain 20 | 18 | 10 | 16 | 18 |
| moteus gain 40 | 18 | 15 | 17 | 18 |
<!-- end -->

FINGERS' settings on GL30, passes of 40:

<!-- fingers step by step -->
| GL30, FINGERS settings | touch | fragile | gram | hold | squeeze | wave |
| --- | --- | --- | --- | --- | --- | --- |
| FINGERS rebuilt, 1.0 ms | 39 | 36 | 27 | 40 | 22 | 34 |
| same, friction may stretch before it slips, 1.0 ms | 24 | 19 | 0 | 28 | 22 | 26 |
| same, real moteus code at 0.6 code, 1.0 ms | 29 | 20 | 0 | 30 | 21 | 29 |
| FINGERS rebuilt, 0.25 ms | 40 | 40 | 31 | 40 | 34 | 40 |
| same, friction may stretch before it slips, 0.25 ms | 39 | 40 | 17 | 40 | 30 | 30 |
| same, real moteus code at 0.6 code, 0.25 ms | 40 | 40 | 30 | 40 | 30 | 33 |
<!-- end -->

My rebuild of FINGERS scores lower than FINGERS published on one-gram steps and the force wave. I did not find out why.

## Which jobs are sensitive

Percent passed on the final units, 0.25 ms loop.

<!-- jobs -->
| job, 0.25 ms loop | perfect | Revision E, fast 3 mA | moteus, fast 6 mA | moteus, fast 47 mA | moteus, slow 21 mA | Revision E, slow 23 mA |
| --- | --- | --- | --- | --- | --- | --- |
| touch | 66 | 66 | 61 | 64 | 55 | 53 |
| fragile | 81 | 81 | 78 | 79 | 62 | 61 |
| gram | 85 | 87 | 87 | 64 | 1 | 1 |
| hold | 100 | 100 | 100 | 100 | 90 | 90 |
| squeeze | 39 | 36 | 44 | 37 | 31 | 24 |
| wave | 96 | 96 | 100 | 93 | 80 | 80 |
| stair | 83 | 83 | 84 | 84 | 59 | 50 |
| gram (bare wall) | 69 | 70 | 68 | 67 | 0 | 0 |
| wave (bare wall) | 100 | 100 | 100 | 100 | 99 | 100 |
| stair (bare wall) | 99 | 100 | 100 | 97 | 7 | 8 |
<!-- end -->

**One-gram steps fail first.** Holding a grip hardly cares. The perfect source also fails many touch and squeeze trials, so those limits come from the finger and the force law, not from any drive.

## Sampling delay and shunt inductance do not matter here

[CONTROLLERS.md](../CONTROLLERS.md) puts moteus's reading 0.08 to 0.64 µs late. A shunt's inductance can shift that the other way. By hand, 0.2 µs is worth 0.6 mA on GL30. No change exceeded 0.7 points, with either sign. Values are points with 95% interval:

<!-- timing -->
| test set | loop, ms | reading too old by, us | change at 6 mA, points | change at 21 mA, points |
| --- | --- | --- | --- | --- |
| five objects | 0.25 | -0.80 | +0.0 (+0.0 to +0.0) | +0.0 (-1.0 to +1.0) |
| five objects | 0.25 | -0.15 | +0.2 (+0.0 to +0.7) | +0.0 (-0.7 to +0.7) |
| five objects | 0.25 | +0.20 | +0.0 (+0.0 to +0.0) | -0.5 (-1.5 to +0.5) |
| five objects | 0.25 | +0.64 | +0.2 (+0.0 to +0.7) | +0.2 (+0.0 to +0.7) |
| five objects | 1 | -0.80 | -0.2 (-1.5 to +1.0) | -0.2 (-1.7 to +1.2) |
| five objects | 1 | -0.15 | -0.7 (-1.7 to +0.0) | -0.7 (-2.2 to +0.7) |
| five objects | 1 | +0.20 | -0.5 (-1.5 to +0.5) | +0.2 (-0.5 to +1.0) |
| five objects | 1 | +0.64 | -0.5 (-1.7 to +0.7) | +0.2 (-1.2 to +2.0) |
| bare wall | 0.25 | -0.80 | -0.2 (-0.7 to +0.0) | +0.0 (+0.0 to +0.0) |
| bare wall | 0.25 | -0.15 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| bare wall | 0.25 | +0.20 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| bare wall | 0.25 | +0.64 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| bare wall | 1 | -0.80 | +0.0 (-1.0 to +1.0) | -0.2 (-1.7 to +1.2) |
| bare wall | 1 | -0.15 | -0.2 (-0.7 to +0.0) | -0.5 (-1.7 to +0.7) |
| bare wall | 1 | +0.20 | -0.2 (-0.7 to +0.0) | -0.5 (-1.7 to +0.7) |
| bare wall | 1 | +0.64 | +0.0 (-1.2 to +1.2) | -0.5 (-1.7 to +0.5) |
<!-- end -->

## Method and checks

- **Fingers:** GL30 at 8:1, a 10:1 cable and a tendon. 45 final units each for five objects and 45 more for the bare wall.
- **Jobs:** touch, fragile, one-gram steps, hold, squeeze, 5 Hz wave, force staircase. Limits come from `PROTOCOL.md` at pin `b4a9646`; the staircase adds TASKS' 2.5 times rule. Slip and bump were left out.
- **Search:** the same steps for every drive, on separate development and selection units. The machine was busy, so I cut the last stage to 5 development and 10 selection units.
- **Bare wall set:** added after the first set had started, before any total was seen. Development units had shown that no one setting suits both soft objects and the hard wall on the tendon.
- **After the review:** new searches on a separate stream of units and one report on 45 new units per finger. Every search used the same steps.
- **Noise range for Revision E:** 0.6, 2.1 and 4.7 codes, like moteus. The project's own stress range is 0.6 to 2.4. Fast noise at 2.1 codes was skipped, because the ends agreed.

The cheap simulator skips the switching. Against the full switched bench, with a constant force request:

<!-- bench check -->
| drive | finger | noise, codes | force, N (cheap / bench) | current noise, mA RMS (cheap / bench) |
| --- | --- | --- | --- | --- |
| moteus | gl30 | 0.6 | 0.945 / 0.945 | 2.2 / 2.0 |
| moteus | gl30 | 4.7 | 0.953 / 0.961 | 15.3 / 13.8 |
| moteus | cable | 0.6 | 0.987 / 1.019 | 5.4 / 3.9 |
| moteus | cable | 4.7 | 1.016 / 1.016 | 14.4 / 14.6 |
| moteus | tendon | 0.6 | 0.926 / 0.928 | 2.1 / 2.1 |
| moteus | tendon | 4.7 | 0.970 / 0.971 | 14.7 / 14.4 |
| Revision E | gl30 | 0.6 | 0.948 / 0.948 | 0.8 / 0.4 |
| Revision E | gl30 | 4.7 | 0.945 / 0.943 | 1.5 / 1.0 |
| Revision E | cable | 0.6 | 1.015 / 1.015 | 0.5 / 0.4 |
| Revision E | cable | 4.7 | 1.018 / 1.018 | 1.4 / 1.0 |
| Revision E | tendon | 0.6 | 0.994 / 0.995 | 0.4 / 0.3 |
| Revision E | tendon | 4.7 | 1.002 / 0.997 | 1.4 / 1.1 |
<!-- end -->

Force agrees within 4%. The cheap one mostly overstates noise, by up to 1.5 mA on moteus and 0.5 mA on Revision E.

**A mistake worth keeping:** my first rebuild of TASKS let moteus believe the wrong current range, which doubled every current. The force loop hid it and moteus looked perfect. The simulator now refuses a mismatch, and a test plants one.

```sh
L="independent/commercial/bin/light env PYTHONPATH=. python3 -B -m"; M=independent.commercial.studies.showdown
W=independent/commercial/studies/showdown/workers.sh
$W 8 $M.tune work 45; $L $M.tune save        # settings search, about 25 min on a busy 16-thread machine
$W 12 $M.final work 50; $L $M.final save     # final units, about 12 min
$L $M.delays                                 # late commands, from the image study
RTIMEOUT=300 $W 12 $M.extra work 45; $L $M.extra save      # runs added after the review, about 20 min on a busy machine
$L $M.walk fingers tasks; $L $M.walk swap; $L $M.bridge
RTIMEOUT=170 $L $M.margin 12 30
$L $M.report                                 # every table, including the full scores
$L unittest independent.commercial.tests.test_showdown
```

## What the review changed

| Objection | Outcome |
| --- | --- |
| The limit of 6 to 8 mA holds only against a 3 mA Revision E | Valid. Headline changed, two more levels added |
| A c1 may be far noisier than I tried | Valid. 95 mA added |
| "Above 47 mA" of fast noise did not repeat | Valid on new units. Now 40 to 47 |
| "Slower noise lowers the limit" came from settings searched at 100 Hz only | Mostly valid. Withdrawn with its table. A smaller effect remains after new searches |
| Independent noise is the worst case | Valid. Limit now also given on the torque axis |
| A real c1 may not hold 0.25 ms | Valid that it is late, and that this was unchecked. The tie survives after a new search with the real delays |
| The average hides a loss in fine jobs | Valid. Table by job added |
| The drives are not "equal", moteus leads slightly | Valid, and not search luck as I had written |
| "Does not justify a custom finger drive" was too wide | Valid. Limited to the same helper and loop time |

I rejected none outright. On two points the new runs differ from the reviewer's wording: part of the slow-noise effect is real, and pooled bare-wall units still tie at 47 mA.

*Corrected on 2026-12-23:* the summary and one heading said moteus was "not worse" at equal milliamps and left out the one exception in the table.

**Another mistake worth keeping:** my first 20 kHz runs were refused by the simulator, and every trial was scored as a failure. A refused set-up now stops the run, and a test plants one. Next, 27 blocks were scored before their settings search had finished, which made late commands look incurable. Saving now refuses such a mix.

## What this does not show

- **No hardware.** moteus c1's noise at gain 40 is unmeasured, and Revision E's board does not exist. The limit says what to measure, not who wins.
- **The luck of the search is not in the intervals.** The same finger with nearly the same noise varied by about 3 points between searches. Treat every limit as good to a few milliamps, not a sharp line.
- **A real bus.** Wire time, the adapter and the helper's own delays are not in the late-command runs.
- The slow noise's shape is a guess. Real noise may hum at one frequency, follow the motor angle or drift with heat.
- Unit-to-unit spreads, pad noise of 2 mN and finger friction are estimates. With TASKS' 6.9 mN pad every drive lost about 6 to 7 points at 1 ms.
- Each job had its own settings. One setting for all jobs would score lower.
- No slipping object, bump, heat, wear, second joint or whole hand.
