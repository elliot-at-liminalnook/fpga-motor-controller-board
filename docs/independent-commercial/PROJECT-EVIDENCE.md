# The project's own notes support local control and an independent stop, not a whole custom controller

**No note shows a custom controller completing a physical task that an open bought drive fails.** Twelve readers went through 425 project notes and extracted 480 items. After merging repeats, 415 distinct results remain. Only six of them are simulated physical outcomes that favor custom hardware, and none tests a bought drive's real firmware on the same task.

Three reasons for custom hardware survive in a narrower form:

1. **An independent stop.** No published moteus board brings its gate controls to a connector, so an outside device cannot switch the transistors off directly. Those boards do bring out the processor's reset line. Holding it low should turn the transistors off in about 15 µs, or 61 µs with the worst leakage the data sheets allow. That is our later simulation, and no board has been tested ([reset stop](topics/RESETSTOP.md)).
2. **Control faster than the bought drives run.** A 60 kHz loop held motor torque better under sudden motion. The notes scored no contact force, and the calculation has never been timed on a chip. On paper it now fits a fast processor in the middle guess ([newer work](topics/REVENEW.md)). When we scored contact later, one narrow case changed ([fast loop](topics/FASTLOOP.md)).
3. **Fast control on the drive.** The motor-angle loop needs data less than about 0.4 ms old. An open bought drive may do this. A loop through the robot computer takes 2.05 to 3.00 ms, which is too slow.

**This page covers only the project's notes.** Since then we ran bought-drive control code in simulation on the same tasks. It matched Revision E on arms, legs and wheels. On fine fingertip force it fell behind in one study ([tasks](TASKS.md)) and tied in a later one, if its slow current noise is low ([showdown](topics/SHOWDOWN.md)).

The first version of [CLAIMS.md](CLAIMS.md) was too favorable to buying in five places and wrong in two. It has been corrected. The 21 corrections are kept below as a record.

## How to read this

- Every number is **our simulation** or **estimate** unless marked. Nobody has measured any of it on hardware.
- Sources are pinned at commit `e77d0b5`. A star (*) marks results that do not exist at the earlier pin, `b4a9646`.
- Codes such as [04-00] point to [items.json](../../independent/commercial/studies/corpus/items.json), which holds the exact quotation and file.
- Currents are peak phase amperes. A gram-force (gf) is 0.0098 N. RMS is a kind of average that weights large errors more.
- **Physical** means a simulated force, position or task. **Electrical** means a current, or a torque calculated from one.

## Strongest evidence for custom hardware

| Finding | Kind | What limits it | Items |
|---|---|---|---|
| moteus c1, n1 and x1 give an outside supervisor no direct contact on the gate controls | Drawings read | The notes did not trace indirect routes. We since found one, the reset line. Other brands are not covered | 00-00, 09-01, 09-02 |
| With a frozen clock, a gate stop after 1 µs held the peak to 38.01 A, against 74.38 A | Electrical | Tested on the project's own logic at one low inductance. The existing current detector ended the 74.38 A case at about 19 µs, so an outside reset would not have lowered it | 00-21 |
| 60 kHz updates passed 958 of 1,008 torque tests, against 704 for the stable 20 kHz loop* | Electrical | One pulse of extra delay cuts it to 765. A hot motor failed all 48 | 09-05 |
| With gear friction removed, force error was 0.312 gf on the FPGA path and 1.00 gf on the Arm path | Physical | Sensing and pulse generation also differed. Rounding in the Arm path's current reading is part of the cause ([smooth finger](topics/SMOOTHFINGER.md)) | 04-03 |
| A stationary x1 at 8:1 gearing cannot hold 60 A for 200 ms after a warm 30 A hold | Heat model | More gearing clears it | 02-06, 02-08 |
| Stopping one joint alone let the hand move 133.42 mm. Stopping both gave 1.96 mm | Physical | Needs a shared stop signal, not a custom drive | 04-13 |

## Strongest evidence against it

| Finding | Kind | What limits it | Items |
|---|---|---|---|
| Changing the processor changed 0 of 48 lift results | Physical | Both used the same modeled power stage | 04-00 |
| After calibration, both controllers reached 0.106 gf | Physical | Rehearsed motion only | 04-01, 05-00 |
| Quieter current sensing rescued 0 of 7 failed force trials | Physical | Twelve modeled devices | 06-00 |
| On the heavy joint, the load changed the error by 71.53 points and the processor by 0.31 | Physical | One gear model | 09-00 |
| 8.5:1 gearing instead of 8:1 clears the 200 ms burst on a bought x1 | Heat model | See correction C16. This is the drive's heat only. For the motor too, [Package](topics/PACKAGE.md) works with 14:1. No such gear was found for sale, so [start at 15:1](topics/LEGRATIO.md). Our [later model](topics/THERMAL.md) passes the burst at 8:1 in the expected case | 10-01 |
| Force correction on the host with damping on the drive was unstable in 0 of 98 cases | Physical | Linear model | 01-05 |
| Custom hardware repays an assumed $100,000 only after about 57 robots | Estimate | No supplier quoted. Assumes x1 drives on the arms and a fan charged only to the bought side. With r4.11 arms and equal cooling it is 120 | 03-09 |
| The project's own power stage reached 213.65 V on a 200 V switch with one part missing | Electrical | A fault case | 09-04 |

Sensors, calibration, gearing, brakes and approach speed decide more results than the drive electronics do. The largest group, 144 of 415 distinct results, favors a small add-on such as a force sensor or a separate stop.

## What was wrong in the first version of CLAIMS.md

**All of these have been corrected in CLAIMS.md, two of them in a changed form.** The table describes the old text. The full wording, replacement text and sources are in [review.json](../../independent/commercial/studies/corpus/review.json).

**Too favorable to buying**

| | Statement | Problem |
|---|---|---|
| C1 | "never show … a custom controller wins and a bought one loses" | Closed bus servos lost. With a force sensor, STS3215 kept 0.52 to 0.64 of the reference successes and XL330 0.55 to 0.59. The gearbox and output encoder were to blame. Servo firmware was not modeled |
| C2 | "A few milliseconds is enough for the finger" | True for force data. Angle data 0.8 ms old cut success from 0.958 to 0.847, and 1.6 ms old cut it to 0.10 |
| C3 | 1 kHz force sampling passed 99 against 105 | That is one job. Across all seven it was 84 against 104 |
| C10 | Both needs "can sit outside a bought drive" | The project says a supply cut cannot guarantee that torque ends. The n1 has the same gap as the c1 and x1 |
| C16 | "A gearing choice decides it" | A stressed, accelerating lift needs 11.25:1. Holding its current for 2 s passed only at 14:1. No gear reached 24 rad/s |

**Wrong**

| | Statement | Problem |
|---|---|---|
| C9 | "No task test exists" for one failed processor | The two-joint stop test above is one |
| C13 | Bought drives cost "$2,124 less" without adapters | It strips the bought robot and not the custom one |

**Too kind to custom hardware, or too harsh on the project**

| | Statement | Problem |
|---|---|---|
| C12 | Halved current readings justify custom protection | The custom two-sensor design missed this too. A 15 A request reached nearly 30 A |
| C18 | One custom failure listed | The custom stage also warms from 105 to 110 °C in 107 ms at 60 A on a frame. No burst length is fixed, so this misses no stated target |
| C15 | 5 µs skew "looks arbitrary" | A shift of 25 µs between torque and acceleration sensors caused false contacts on all 64 instruments. 5 µs caused none |

**Incomplete, out of date or badly worded**

| | Add |
|---|---|
| C4 | Judge an encoder by movement at the contact per count, not by bits |
| C5 | Damping through a delayed 1 kHz host was unstable in 92 of 98 cases |
| C6 | The friction-free force difference between the two controllers |
| C7 | The 60 kHz result, with its limits |
| C8 | Two stressed 15 kHz cases peaked at 73.20 A and 76.86 A. The 72 A line is not a hardware limit |
| C11 | An outside checker that repeats the control law would reject 21,416 of 21,876 good decisions over one encoder count |
| C14 | Notes disagree on the tie price: $88.49 and $88.80 per motor. Say "about $88" |
| C17 | A ten-cell pack's 55 V stop budget exceeds the x1's 54 V maximum. Nine cells avoid it |
| C19 | moteus register messages carry no execution time. No trial showed that one is needed |
| C20 | 74 of 96 motors "passed" 0.75 A should read "exceeded" |
| C21 | A 60 ns switching gap raised one force error from 0.43 to 7.30 gf. A better controller removed the effect |

## Where the notes disagree

| Topic | One note | Another note | Our reading |
|---|---|---|---|
| Processor or logic | No difference in 48 lifts | 1.00 against 0.312 gf | A friction-free drive is the open case |
| Late data | 7 ms was tolerated | 0.4 ms is the limit | Force data may be late. Angle data may not |
| Encoder bits | 10 to 14 bits tied | More noise failed 8 of 24 holds | High gearing hides angle error. Low gearing shows it |
| Force calibration | Lifted success from 32.3% to 91.8% | Changed 0 of 96 results | It depends on the sensor mount, which nobody has measured |
| Fast current control | Cut a supply-dip error from 7.73 to 0.71 gf | Swung the grip 2,065 gf | Gains only work as a tuned set |
| Outside checking | A drive can misread its own current | The checker blocked a normal lift | Check simple limits only |
| x1 at 60 A | Passes a board-temperature model | Cut back after 156 ms | The transistor model governs at standstill |

For each of the 30 items that later work replaces or limits, we compared the relevant passages in both places. Ten are superseded and 20 still hold with a stated limit.

## Requirements without a physical reason

| Threshold | Status |
|---|---|
| Current steps of 5 mA (finger) and 50 mA (heavy) | No derivation. Modeled friction is much larger |
| Current noise over 0 to 100 Hz | No derivation. The band edge decides some passes |
| Current bandwidth of at least 1 kHz | No job fails without it |
| 20 kHz update with 0.5 µs jitter | No derivation. Finger success was unchanged at 5 kHz |
| 5 µs between joints | Derived only for paired torque and acceleration sensors |
| 1 kHz network with 48 bytes each way | No derivation. It sets the 18.432 Mbit/s load |
| 1 ms to first correction, 2 kHz local loop | Local control is needed. The numbers are "engineering targets" |
| 30 A hold and 60 A burst | An owner goal in amperes. The burst length was never set |
| 24 rad/s on the heavy joint | Described as optional |
| 72 A trip and 0.75 A finger level | Comparison values, not hardware limits |
| $100,000 development and $158.41 adapter | Assumed. They decide the cost case |

This table says what the project's own notes give. Our later [needs study](topics/NEEDS.md) derives the 1 kHz bandwidth, 20 kHz update, 0.5 µs jitter and 1 kHz network from physics, under stated choices.

**The owner's choice between amperes and joint torque matters most.** If 30 A and 60 A are fixed, the project says that regearing cannot satisfy them [10-05]. If joint torque and speed are the goal, a bought x1 with more gearing passes the base case.

## What to test next

1. **Measure a bought drive's current noise at rest.** We have since run real moteus control code and the custom loop on the same finger and arm contacts, in simulation ([tasks](TASKS.md)). The finger result depends on this unmeasured noise.
2. **Freeze a bought drive's processor, first on a bare board, then with an unloaded motor on a current-limited supply and nobody within reach.** Compare a held reset, a supply cut and a gate stop. Hold reset first and cut the supply at least 3 ms later, never before. **Do not try this with a raised load: a reset ends motor torque and lets the load fall.** Nothing here is cleared for a loaded joint. A later loaded test needs a stand that cannot drop its load, and the brake ordered first ([stop sequence](PROTECTION.md#the-stop-sequence)). *Corrected on 23 December 2026:* this step used to ask for a loaded motor with no warning.

## What this does not cover

- We re-ran no simulation. A quotation check proves that the words are in the note, not that the result is right.
- Each reader returned 40 items, so item counts reflect that limit. They are not votes.
- A further 426 notes were not given to readers. They are mostly board reviews, older board work and 37 finger team reports. We opened a few of the team reports to check the servo and data-age results.
- REQUIREMENTS.md was read only for its thresholds. REV-E-PLAN.md was on neither list.
- Commits after `e77d0b5` are outside the pins. They may already answer the 60 kHz timing question.
- CLAIMS.md has changed since this review. [review.json](../../independent/commercial/studies/corpus/review.json) keeps the hash of the version we checked.
- **Two decisions in review.json were themselves wrong and are corrected.** C10 blamed the 147 µs heartbeat for the 74.38 A peak, but the current detector ended that case at about 19 µs. C18 said the custom stage misses its own targets, but the note fixes no burst length.
- Merging repeats was a judgment. Sometimes readers classed the same result differently, and the first reader's label was kept.

## Reproduce it

```sh
independent/commercial/bin/light python3 -B -m independent.commercial.studies.corpus.corpus
independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_corpus
```

All 480 quotations were found at `e77d0b5`, ignoring line breaks. None needed repair and none was dropped. Ten do not exist at `b4a9646`. One item, 08-07, quoted correctly but added a figure from a different note, and is marked. The test repeats the check, plants false quotations that must fail, and confirms that each number here appears in the tracked data.

[Script](../../independent/commercial/studies/corpus/corpus.py) · [Items](../../independent/commercial/studies/corpus/items.json) · [Decisions](../../independent/commercial/studies/corpus/review.json) · [Totals](../../independent/commercial/studies/corpus/counts.json) · [Test](../../independent/commercial/tests/test_corpus.py)
