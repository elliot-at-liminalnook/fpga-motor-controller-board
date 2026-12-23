# Bought drives match a custom controller on arms, legs and wheels. On a fingertip it depends on noise nobody has measured

Revised 2026-12-22 03:26 UTC after an outside review. Nothing here was measured on hardware. Every number is **our simulation**. "Vendor code executed" means a maker's real firmware source ran against our simulated motor, board and joint.

## Finding

**For the arm, leg, wheel, slip and touch-detection jobs we tried, a bought drive did as well as Revision E.** The one condition is that stiffness and damping run inside the drive. Most of these jobs were easy enough that every controller passed, so they show "good enough", not "equal".

**For fine fingertip force, Revision E did better in this study, but a later one narrows that.** Our [run on identical fingers](topics/SHOWDOWN.md) used better settings and the drive's finest current range. There the two drives tied while the bought drive's *slow current noise* stayed below about 6 to 8 mA. That is the error in the current reading of one motor wire that changes slowly enough for a finger to feel, below about 300 Hz. (After removing what all three wires share, the same limit is 5 to 6.5 mA.) It assumes a Revision E with 3 mA, and a *force loop*, the program that corrects fingertip force, running every 0.25 ms. With this study's 1 ms loop, no tie was shown at any slow noise we tried.

Here, on a tendon finger with a pad sensor it passed 48 of 48 simulated units. moteus passed 35, or 41 with its finer current range.

**That gap depends on the settings chosen here.** On 48 other simulated tendon fingers, these settings gave moteus 36 and Revision E 46. Newer settings, found by a more even search, gave 47 and 46 ([fresh fingers](topics/FRESH.md)). *Added on 2026-12-22.*

**The bought-drive finger result depends on a noise figure nobody has.** We assumed 0.6 *codes* of current noise, a code being the smallest step a drive can read. The maker's own plots show 1.8 to 4.7 codes on an n1, and its stated figure for the x1 is about 4.5. The c1 has none. At 2.1 codes moteus fell from 11 of 12 to 1 of 12 on a cable finger. Revision E's noise is also an assumption, because it has no board.

**What helps is quiet current, not fast current.** Slowing the current loop to 200 Hz cost no finger task anything. 20 mA of slow noise hurt every fine-force job. That points to finer current reading on an open drive before a whole new controller.

## Fingertip force: vendor code executed

A *pad sensor* is a small load cell under the fingertip. "Local" means our task loop ran beside the firmware at the drive's own loop rate. "As sold" means a 1 kHz computer sent positions and forces. "Finer range" is the moteus setting `csa_gain` 40, which halves the current range and costs about 20% of top speed ([source](CONTROLLERS.md)).

| Units passed | Perfect source | Revision E | moteus local | Local, finer range | moteus as sold |
|---|---:|---:|---:|---:|---:|
| Tendon, pad, 48 units | 30 of 30 tried | **48** | 35 | 41 | 15 of 30 tried |
| Cable 10:1, pad, 12 units | 12 | 12 | 11 | not run | 11 |
| Gearless, no sensor, 12 units | 12 | 12 | 10 | not run | 11 |
| Cable 10:1, no sensor, 12 units | 0 | 0 | 1 | not run | 0 |
| 1 gram-force steps on 4.5 N, cable, pad, 12 units | 11 | 11 | 3 | 8 | 2 |
| 5 Hz force wave, cable and tendon, pad, 24 units | 24 | 24 | 24 | 24 | 23 |

- On the tendon, no unit passed on moteus and failed on Revision E. The exact paired chance of that is 0.0002 for local and 0.016 with the finer range.
- Revision E also passed 12 of 12 with its pad read by a 1 kHz computer, as moteus's was. So the gap comes from the drive and its board, not from where the loop runs.
- The tendon wave needs a friction model. Without one even the perfect source fails all 12.

**Noise.** Units passed of 12, pad sensor fitted, settings not retuned:

| Current noise | Cable: Revision E | moteus local | Finer range | Tendon: Revision E | moteus local | Finer range |
|---|---:|---:|---:|---:|---:|---:|
| 0.6 codes, assumed so far | 12 | 11 | not run | 12 | 10 | 10 |
| 2.1 codes | 12 | 1 | 8 | 12 | 6 | 11 |
| 4.5 codes | 12 | 0 | 0 | 12 | 0 | 7 |

Retuning with 2.1 codes present did not rescue the cable finger: 0 of 12, or 4 with the finer range, on fresh units. One code is 4.9 mA on Revision E's assumed board, 20 mA on moteus c1 and 10 mA in its finer range. Equal codes are therefore not equal amperes. Revision E also averages many readings per update.

**The pad sensor's speed matters too.** At 320 readings a second (NAU7802) the cable finger still works: Revision E 12, moteus as sold 10. The tendon finger does not: perfect source 7, Revision E 5, moteus local 1, as sold 0. Use about 1,000 a second (ADS1220) for a tendon finger. The noise at 320/s is our estimate.

## The other jobs: vendor code executed

Units passed of 12 for each joint.

| Job and joints | Perfect | Revision E | moteus local | moteus as sold | VESC, torque from host | Can it rank drives? |
|---|---:|---:|---:|---:|---:|---|
| Slip, 2 fingers | 24 | 24 | 24 | 24 | 24 | no, all pass |
| Touch detection, 3 cases | 36 | 36 | 35 | 36 | 36 | no |
| Arm meets a wall, 5 cases | 60 | 59 | 58 | 57 | 58 | no |
| Balance on a wheel | 12 | 12 | 12 | 12 | 12 | no |
| Landing, 2 gear ratios | 24 | 24 | 24 | 24 | 24 | no |
| Tracking with gear play, 12 fresh units | 10 | 10 | 10 | 10 | not rerun | no, same 10 units pass |
| Holding a dropped load | 12 | 12 | 12 | 12 | 0 | only by loop placement |

**We withdrew the "passes out of 228" score.** In 14 of its 19 pairs every main controller passed nearly all units, or none. It also reused the same simulated units across joints and left out the cases that favour custom hardware.

**Where the loop runs matters more than which drive it is.**

| Same job, loop moved | Torque from a 1 kHz computer | Loop in the drive |
|---|---:|---:|
| Hold, VESC | 0 | 12 |
| Hold, Revision E | 0 | 12 |
| Hold, moteus | 0 | 12 |
| Fine force, VESC: cable / tendon / gearless | 0 / 1 / 8 | 0 / 0 / 7 |

So VESC's Hold failure belongs to the link. Its fine-force failure belongs to the drive: its current chatter in the tendon task was 23 mA, against 3.6 on moteus and 0.4 on Revision E. ODrive 0.5.6 passed no fine-force unit either. Both boards are built for tens of amperes.

## The cases that most favour custom hardware

**1. No friction, 10:1 cable, no force sensor.** One milliampere is 5.7 mN here. Revision E passed 12 of 12 with 3.1 mN typical error. moteus as sold passed 0 with 21.7 mN, and 3 with the finer range.

- **It closes at very little cogging.** *Cogging* is the motor's own magnetic lumpiness. With 0.01, 0.02 and 0.05 mN·m left at the motor, Revision E passed 12, 8 and 0. The limit is about 0.02 mN·m, not the 0.1 we gave before.
- **Heat does not remove it, if the current zero is taken warm.** Our earlier test made Revision E use a zero learned at 25 °C while moteus measured its own at 60 °C. With a 60 °C zero Revision E passes 12 of 12, not 1. moteus gets 0 either way. Warming by 35 °C *after* the zero does break Revision E. We have not simulated that for moteus.

**2. A gearless fingertip on an 8.8 µH motor.** Revision E with 50 ns of *dead time* passed 11 without a sensor and 7 with one; moteus passed 0. Dead time is the pause between switching one transistor off and its partner on. The cause was not proven. A motor with normal inductance avoids the case.

## What each missing ability costs

Start from the perfect source, spoil one thing, retune, score 12 other units. The value is the first that costs 2 or more units or a quarter of the error allowance.

| Spoiled thing | Where it first hurt | Where it never hurt |
|---|---|---|
| Slow current noise, RMS | 20 mA: every fine-force job | Hold, balance, landing, cable wall, to 200 mA |
| Steady current error | 5 mA: force with no sensor. 20 mA: cable touch detection | Force steps and wave with a pad; Hold, balance, landing, to 200 mA |
| Current bandwidth | 50 Hz: cable detection with a pad | Every fine-force job, to 50 Hz |
| Loop rate | none found | All, down to 5 kHz |
| Encoder steps | 12 bits: gearless force, Hold. 10 bits: cable force, cable wall | Balance, landing, slip, to 10 bits |
| Force and position sent by a 1 kHz computer, stiffness in the drive | 5 ms late: harmonic wall, force wave. 10 ms: tendon force, force steps, slip | Cable force, cable wall, Hold, balance, landing, to 10 ms |
| Everything on that computer | 1 ms late: Hold, harmonic wall. 5 ms: most others | Balance, soft contact, to 10 ms |

Tracking is left out: its rows changed with the search, so they measure our tuning. The cable wall is also left out of the last row. It sits at the 12 N limit here, yet real moteus and VESC code passed 11 of 12 at the same delay.

## Pass rules

| Job | Pass screen | Source, pinned at `b4a9646` |
|---|---|---|
| Force: 0.05, 0.1, 0.3, 1, 0.1 N on 2,500 N/m | mean within 5, 10, 10, 20, 10 mN over 45 ms, **and no moment further off than 2.5 times that** | `PROTOCOL.md`; the 2.5 is ours |
| Force step: +1, 0, −1 gram-force on 4.5 N | changes within 0.25 gram-force, swing under 2 | `PROTOCOL.md` job 3 |
| Force wave: 1 ± 0.1 N at 5 Hz | error ≤25 mN RMS, ≤75 mN peak | `PROTOCOL.md` job 10 |
| Slip: 150 g, friction falls 45% | slides ≤2 mm, ≤7.5 N | `SUPPORT.md`, `SLIP.md` |
| Detect: touch at 20 mm/s | ≤15 ms, <1 N, no false alarm | `PROTOCOL.md` job 8 |
| Wall, 25 or 2.5 N/mm, at 0.12 m/s | peak ≤12 N, then 5 ± 0.5 N | `APPROACH.md`; the soft wall is ours |
| Track: 0.1 rad at 1 Hz | ≤2.5 mrad RMS | ours |
| Hold: 500 g lands on a 0.4 m arm | sag ≤2.5 mm, ≤1 mm at the end | ours; the end limit was 0.5 until the perfect source failed it |
| Balance: 3° start, then a push | ≤15°, back within 2° | `EVALUATION.md` |
| Landing: 0.1 m drop, 4 kg per leg | bends ≤0.30 rad | ours |

Current chatter above 10% of the joint's limit also fails. Exact rules: [`tasks.py`](../../independent/commercial/studies/tasks/tasks.py).

## What this means for hardware

- **Arms, legs, wheels: buy open drives.** Nothing in these jobs calls for a custom motor drive. **But these jobs contain no faults.** A bought drive alone is not safe on a joint that can fall or hit. It still needs our own stop boards, a brake and a second angle sensor after the gears ([recommendation](RECOMMENDATION.md)). *Added on 2026-12-23.*
- **Fingers: undecided, until a c1's noise is measured.** Record a few seconds of raw current readings at rest ([Measure](MEASURE.md) starts there). What counts is noise below about 300 Hz. With a 0.25 ms force loop, a c1 ties below about 6 to 8 mA per phase, if Revision E has 3 mA ([showdown](topics/SHOWDOWN.md)). A noisier Revision E raises that limit. With this study's slower loop, the finer range is close to Revision E near 0.6 codes, and not near 2.
- **If it is noisy, change the current reading first.** Larger sense resistors are the smallest change that helps ([study](topics/QUIETHW.md)). But they need a revised c1 board with extra protection. Fitted alone, they let a shorted motor lead overstress the driver chip ([short circuits](topics/SHORT.md)).

## What the review changed

| Objection | Result |
|---|---|
| Fingers with a pad still separate the drives | Correct. Repeated, then 18 more fresh units |
| The heat test was unfair to Revision E | Correct. Claim withdrawn |
| 320/s sensor advice was untested on real code | Correct. Limited to the cable finger. Even the perfect source gets 7, not 10, on these units |
| Noise was assumed and unstated | Correct. Our retuned finer range gave 4 of 12 on fresh units, below the reviewer's 8 on earlier ones |
| The pooled score misleads | Correct. Withdrawn |
| Loop placement was mixed with drive choice | Correct. Separated |
| Unequal gain search | Correct. **With one search for all, the tracking gap vanished** |
| "1 ms late breaks tendon force" was poor tuning | The number was wrong, but the cause was a bug: the computer-side loop summed force error 20 times too slowly. Fixed; 0 of 12 became 12 |
| Omitted jobs | Steps and wave added. Steps separate the drives, the wave does not |

## Check it

From the repository root, after `independent/commercial/studies/tasks/build.sh`:

```
export PYTHONPATH=. ; L=independent/commercial/bin/light ; M=independent.commercial
$L python3 -B -m unittest $M.tests.test_tasks
$L python3 -m $M.studies.tasks.tables families          # comparisons and exact tests
$L python3 -m $M.studies.tasks.recheck work             # repeat until "nothing left", then: recheck save
$L python3 -m $M.studies.tasks.study host force/tendon  # redo rows with a robot computer
independent/commercial/bin/heavy python3 -m $M.studies.tasks.drives
```

Results: [`recheck.json`](../../independent/commercial/studies/tasks/recheck.json), [`drives.json`](../../independent/commercial/studies/tasks/drives.json), [`removal.json`](../../independent/commercial/studies/tasks/removal.json).

## What this does not show

- **No hardware.** Joints, unit spreads, cogging, friction and sensor mounting are models. The spreads are our estimates.
- **Too few units.** `PROTOCOL.md` asks for at least 128 unseen device pairs. We have 48 on one finger and 12 elsewhere. One or two passes either way is noise.
- **Units reused.** All `drives.json` rows use units 0 to 11, some after a wider gain search. Rechecks marked fresh use later units, none opened by this study before, though the reviewer had opened tendon units 12 to 29.
- **Rough tuning.** Final gains were checked on three development units. One search picked worse gains than before for moteus as sold with the finer range: 9 of 18, against 23 of 30.
- **Jobs from `PROTOCOL.md` not scored:** touch-and-withdraw, long hold on a relaxing surface, lifting, put-down. The 1 gram-force to 4 N grip cycle was tried, but our simple law failed it even with a perfect source. A harmonic-drive wall and the 50:1 spur finger never ran on real drive code.
- **Processor time.** "Local" ran outside the firmware, in double precision, at no processor cost, with an ideal sensor connection. [FIRMWARE.md](FIRMWARE.md) covers what fits.
- **Current-reading delay and encoder age** follow the older bench settings that [CONTROLLERS.md](CONTROLLERS.md) has since corrected. We did not repeat these jobs with the new ones.
- **Not modelled:** drift during a run, tendon wear, lost messages, heating during a job, a real finger pad.
