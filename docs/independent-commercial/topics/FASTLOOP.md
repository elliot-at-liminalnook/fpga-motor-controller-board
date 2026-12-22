# Does the 60 kHz loop matter at the joint?

**Rarely, and it does not by itself call for custom hardware.** In 68 ordinary contact tests on eleven joints, Revision E's
fast 60 kHz loop and its own 20 kHz loop always got the same "does the job" verdict.

**One case does separate them.** Shake a light direct-drive finger hard at 417 Hz while it presses on a very stiff wall, and
the 20 kHz loop fails where the fast loop passes. This held on all twelve fresh trials (two joints, six imperfect simulated
units). Two bought drives with raised settings also passed all twelve. The case is narrow: a softer wall, a firmer press or
a rotor 1.5 times heavier removes it.

The fast loop also presses a little more accurately on direct drive, and holds a virtual spring 1.4 to 1.8 times as stiff.

Everything here is our simulation. Nothing was measured. *An earlier version said no verdict changes. A reviewer found this
case, and we confirmed it.*

## What the project's test measures

Revision E reports 958 of 1,008 passes at 60 kHz, 704 at 20 kHz, and 765 at 60 kHz with one more pulse of delay. A pass means
motor torque within 2 % RMS (a kind of average) and 5 % peak. We re-ran 1,344 of those rows with its code at `e77d0b5` and got
identical numbers. Before using the 958, note:

- **The older 20 kHz loop scored 821.** It was dropped for failing a separate standstill check (`docs/rev-e/EXCITATION.md`).
- **The shaft is forced to move.** In our re-run, 71 of the 86 extra passes come from two motions: a 417 Hz shake and an
  85 % slowdown in about a millisecond. We estimate something outside must supply 2 to 20 times the torque the motor is
  holding for the shake, and 8 to 87 times for the slowdown. These ratios rest on guessed rotor inertias.

## Test 1: the project's torque errors, passed through a joint

112 recorded runs, with the same 2 % / 5 % limits now on wall force. Friction is left out, which favours the fast loop. A light
damper is included.

| Where measured | 60 kHz fast | One pulse late | Older 20 kHz | Revised 20 kHz |
|---|---:|---:|---:|---:|
| Motor torque | 105 | 85 | 89 | 80 |
| Direct drive, light link, firm wall (25 kN/m) | 112 | 112 | 112 | 97 |
| Direct drive, light link, hard wall (250 kN/m) | 111 | 97 | 103 | 86 |
| Direct drive, arm, hard wall | 110 | 91 | 99 | 84 |
| Cable 6:1, hard wall | 112 | 112 | 112 | 97 |
| Planetary 9:1, hard wall | 112 | 112 | 112 | 101 |

The joint does not erase the gap. Behind gears, the late loop and the older 20 kHz loop catch up. The revised 20 kHz loop does not.

## Test 2: the controllers run the joint

Each drive's real control code presses, touches, hits a wall at 1 m/s, and presses while shaken. "Does the job" means peak
force at most 20 % over ideal, settled force within 10 % plus gear friction, and no lasting oscillation. "Strict" moves the
project's 2 % / 5 % limits to the wall.

| Drive | Job (68) | Strict (68) | Six imperfect units: job / strict (72) | Strong shake, six fresh units (12) |
|---|---:|---:|---:|---:|
| Rev E 60 kHz fast | 67 | 58 | 72 / 66 | **12** |
| Rev E 60 kHz, one pulse late | 67 | 57 | 72 / 62 | 6 |
| Rev E revised 20 kHz | 67 | 56 | 72 / 54 | **0** |
| moteus n1, 60 kHz switching, 30 kHz control, raised settings | 65 | 43 | 72 / 62 | 12 |
| VESC 6, tuned | 67 | 49 | 72 / 43 | 12 |
| moteus n1, 20 kHz, as calibrated | 66 | 23 | 66 / 22 | 12 |
| VESC 6, as detected | 65 | 18 | not run | not run |

**Most of these tests cannot show a loop difference.** In only 7 of the 68 was the 20 kHz loop's motor torque error above 2 %
and more than twice the fast loop's. All the project's loops passed those seven. So the strong shake is reported separately.

**Hard presses.** On imperfect units with direct drive, the 20 kHz loop missed the 5 % limit on all 18 trials (three motors, six
units). The fast loop met it on 13, the raised n1 on 10. On the two larger motors, worst peak error was 5.1 % against 8.2 %.

**Hits.** The first peak is set mostly by speed, mass and wall stiffness, so it cannot tell the project's loops apart. After it,
on the light 9.9 µH finger, the 20 kHz loop's second impact was 4 % above ideal (fast: 1 %). It settled 13 ms late (fast: 3 ms), and the
hand strayed 0.31 mm (fast: 0.07 mm). Part of that is bounce timing.

**Full-speed hard stops** (11 joints). Project loops 10, raised n1 10, tuned VESC 9, stock n1 7, stock VESC 2. The stock VESC mostly
tripped on overcurrent.

**Loop rate is not isolated here.** Rate, noise, drive size and settings all differ between makers. The stock 20 kHz n1 passed the
strong shake while a 30 kHz n1 setting failed 10 of 12, so faster is not simply better.

## The case where the fast loop wins

Force error as % of a 14 N press, light 9.9 µH finger, hard wall, 417 Hz. **X** means the job failed.

| Shaking torque | 0.2–1.3 N·m | 2.1 | 2.5 | 2.9 | 3.4 | 3.8 | 4.2 | 5.9 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 60 kHz fast | 1–2 | 8 | 6 | 9 | 14 | 14 | 7 | 6 |
| One pulse late | 1–2 | 8 | 13 | 25 X | 26 X | 19 | 7 | 6 |
| Revised 20 kHz | 1–3 | 11 | 27 X | 47 X | 48 X | 32 X | 11 | 7 |
| n1, raised settings | 1–5 | 8 | 9 | 11 | 13 | 13 | 13 | 16 |
| VESC 6, tuned | 1–3 | 4 | 7 | 10 | 11 | 8 | 10 | 10 |

- The 8.8 µH motor fails at the same four levels. 5.9 N·m is what Revision E's own 417 Hz test implies for this motor.
- The finger is being hammered: even an ideal drive leaves the wall 32 to 44 % of the time in the failing band.
- We changed one thing at a time at 3.4 N·m: four other frequencies, four other walls, more wall damping, two firmer presses and
  two rotor weights. Of those 13 changes, only a four times stiffer wall kept the failure.
- A heavier direct-drive arm showed the reverse once: at 3.6 N·m the 20 kHz loop passed and the fast loop failed.
- Cable and planetary joints never separated the project's loops, at any level.
- A real light-rotor motor (mj5208, 28.6 µH) bounces so much that every drive's error passes 100 % from 1.2 N·m up. We read
  nothing into its verdicts there. Under the mild shake, its force error was 12 % fast, 26 % at 20 kHz and 4 % for the raised n1.

## Why the difference usually fades

A joint pressed on a surface is a mass on a spring. It follows force changes slower than its contact frequency,
`sqrt(stiffness / inertia) / 2π`, and ignores much faster ones. The loop matters when that frequency is near or above the
disturbance, *and* the motor's inductance is low enough to let a torque error arise.

| Joint (hand calculation, no damping) | Contact frequency, firm / hard wall | Share of a 417 Hz torque error reaching the wall |
|---|---:|---:|
| Planetary 9:1 | 20 / 24 Hz | 0.2 / 0.3 % |
| Cable 6:1 | 28 / 35 Hz | 0.4 / 0.7 % |
| Direct drive, 9.9 µH, light finger | 62 / 196 Hz | 2 / 28 % |
| Direct drive, mj5208, 30 mm finger | 97 / 306 Hz | 6 / 116 % |
| Direct drive, mj5208, 40 mm finger | 119 / 378 Hz | 9 / 458 % (near resonance; damping cuts this a lot) |

## Stiffer virtual springs

A drive can imitate a spring. We raised its stiffness in 6 % frequency steps until the joint hummed.

| Highest usable frequency, Hz | 60 kHz fast | One pulse late | Rev E 20 kHz | n1, raised | n1, as calibrated | VESC, tuned |
|---|---:|---:|---:|---:|---:|---:|
| Direct, 9.9 µH | 230 | 204 | 172 | 244 | 345 | 172 |
| Direct, 8.8 µH | 230 | 204 | 172 | 244 | 243 | 162 |
| Direct, mj5208 | 217 | 204 | 182 | 258 | 136 | 172 |
| Small direct finger, 900 µH | 230 | 193 | 172 | 114 | 102 | 204 |
| Cable 6:1 | 96 | 96 | 85 | 96 | 85 | 72 |

Stiffness goes with frequency squared. On direct drive the fast loop is 1.4 to 1.8 times as stiff as the 20 kHz loop, and one late
pulse keeps a third to two thirds of that gain. A raised n1 beats it on three motors, but not on the small finger.

## Corrections after review

- Added: the strong shake, a real light-rotor motor in direct drive, finer spring steps, after-impact motion, per-joint unit results.
- n1 and x1 now carry the noise in the maker's plots: 2.06 and 4.5 converter codes, not 0.6. The raised n1 loses little at 2.06. At
  its worst channel's 4.7 it drops from 59 to 51 of 60 jobs.
- Both tests now use one inertia for the M83 motor (3.1e-4 kg m², a placeholder; we found no maker figure).
- **Not accepted in full:** that one late pulse keeps "most" of the spring gain. Our finer steps show a third to two thirds.
- **Process:** the first round ran long jobs outside the shared queue. This round used that queue plus one stream of short jobs.

## What this does not show

- **Nobody has timed the fast loop on a chip.** *Corrected on 2026-12-22*: we said it may not be buildable, from the older sums. The newer
  version fits on paper with 1.4 µs to spare in the middle guess on a 480 MHz processor, and misses by 0.2 µs with busy
  memory. On the kind of processor in a moteus it fits only in the optimistic guess ([newer work](REVENEW.md)). Until it is
  timed, "one pulse late" is the safer guide.
- Whether any real task shakes a finger this way. Walls are ideal springs, and the 20 % limits are ours.
- Results at the true rotor inertia. A common mass rule gives 1.5 times our M83 value, which removes the failure at 3.4 N·m.
- How bought drives behave with these raised settings on a real board. They exceed the maker's calibration-tool bandwidth limit.
- A fair noise comparison. Revision E, VESC and c1 are assumed at 0.6 code because we have no figure for them. That is the kind case. The maker's plots of its larger n1 show 1.8 to 4.7. For the c1 nobody has published a figure.
- moteus in its own position mode. It ran in current mode behind our joint law.
- Torque ripple, heat, sound and energy.
- Untouched evidence for the ordinary unit tests: those six units have been looked at more than once. The first run was discarded
  because joints started inside the wall. The strong shake used six new units.

## Files

Code and results: `independent/commercial/studies/fastloop/`. `repro.sh` re-runs the project's test, `waves.py` is Test 1,
`all.sh` is Test 2, and `tables.py` prints the numbers from `repro.json`, `waves.json` and `results.json`.
Checks: `bin/light python3 -m unittest tests.test_fastloop`. They pass, and `bin/check` runs them with every
other suite.
