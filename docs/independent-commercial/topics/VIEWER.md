# You can now watch the virtual joint fail, moment by moment

**One HTML file plays twelve runs of the [virtual joint](VIRTUALJOINT.md), slowed down where something happens.** Open [gallery.html](../../../independent/commercial/openstack/viewer/gallery.html) in a browser. On GitHub, download it first. It works without a network, on a phone-sized screen, with the keyboard, and in light and dark.

**Everything it plays today is simulation.** The page says so at the top. No hardware exists yet.

Three things are easier to see here than in our tables:

- **The brake that does not grip.** The healthy drive holds the arm. Our own stop board then tells it to let go, and the arm falls. When the film ends, 0.45 s after the fault, the hand has moved 919 mm and is still moving. The model has no end stop. A real joint has one.
- **The bad current reading.** Every lamp stays as it was. Only the real current and the drive's last answer part, and the hand is up to 13 mm from where it would have been.
- **The cut supply wire.** The falling arm turns the motor into a generator and feeds the drive. Its health pulses go on for 77 ms, so nobody notices the cut. This film is the **worst of the 14 machines that stopped**, 244 mm further than a healthy stop. The middle one is 14 mm. On another machine nobody noticed at all, and on the last the cut had no effect.

Written 2026-12-23 20:36 UTC. Filmed again at 21:32 UTC on the final joint.

## What the page shows

| Part | What it tells |
|---|---|
| Two arms | This run, and beside it a second one you can choose. The dashed line is the planned path |
| Lamps | **Health wire** (the drive toggles it while it works), **stop wire** (the drive lets go when it opens), reset wire, brake, both boards and the supply |
| List | What happened, in plain sentences. Select a line to jump there |
| Curves | Angle, current, voltage, torque and brake, with the values at the cursor |

Keys: space plays, the arrows go one recorded moment, P and N go to the previous and next event, 0 goes to the zero moment.

Nine films open beside the same machine's healthy stop. The clean stop and the bad reading open beside the same run with nothing broken, and the false stop beside the same lift on a cool joint with a normal battery.

## The twelve runs

**Damage** is how much further the hand went than in a healthy stop of the same machine at the same moment. Zero is the fault, or the stop itself where nothing is broken.

| Run | Outcome | Damage, mm | How usual, damage in mm |
|---|---|---:|---|
| A clean planned stop | stopped and held | none, moved 63 | nominal machine |
| The drive's program freezes | stopped and held | 39 | nominal machine. Of 16 drawn machines: middle 9, worst 17 |
| The robot computer goes silent | stopped and held | 72 | nominal machine. Of 16: middle 14, worst 62 |
| The brake does not grip | NOT stopped | 919, still moving | place 9 of 16, middle 924 |
| The gear slips | NOT stopped | 842, still moving | place 9 of 16, middle 871 |
| The drive pushes the wrong way | stopped and held | 14 | place 5 of 16, middle 9 |
| A bad current reading nobody noticed | nobody stopped it | 13 off the unbroken run | place 3 of 15, middle 9 |
| A stop for nothing | stopped for nothing, and held | none, moved 17 | 1 of 392 healthy runs |
| The drive's supply wire is cut | stopped and held | 244 | **worst of 14**, middle 14 |
| Wild orders and no current limit | stopped and held | 50 | place 11 of 16, middle 61 |
| The stop board loses its power | stopped and held | 17 | place 2 of 16, middle 9 |
| Three arms on one supply, one freezes | stopped and held | 39 | not in the table |

**The films were chosen because they show something, not because they are typical.** Place 1 is the worst. Each machine was hit once, at its own job and moment, so the middle mixes slow and fast work. The two nominal films strike in the middle of a move and go further than all 16 drawn machines. The page shows the same sentence under each outcome, and the whole way of the hand, planned movement included, under "More distances".

## Make your own

From the repository root. The study must be [set up](../../../independent/commercial/openstack/README.md) first, except for the third command.

    L=independent/commercial/bin/light; V="python3 -B -m independent.commercial.openstack.viewer"
    $L $V list                                             # faults and jobs
    $L $V one 'gear slips' --job hold --out slip.html      # films one fault and writes its page, about 10 s
    $L $V table bench.csv --kind measurement --source 'WHAT, WITH WHAT, WHEN' --hand 0.4 --title 'First bench day' --out bench.html

**The third command is for a real drive.** The table needs a column `t_ms` and columns such as `j0.angle` (degrees), `j0.amps` or `j0.coil` (0 or 1). All names are in [form.py](../../../independent/commercial/openstack/viewer/form.py).

- **Only `t_ms` is compulsory.** A missing column shows as "not recorded". Without an angle no arm is drawn.
- **An empty cell shows as "no value"**, for lamps too. If whole rows are missing, the last values are marked "(old)" and the curve breaks.
- **You say yourself whether it is a simulation or a measurement, and where it comes from.** The page shows your `--source` text and says that it cannot check it. Do not put a private name into a file you will publish.
- **A bad table gives one plain sentence** with the line and column, and no page.

**A leg of three joints fits the same file:** give `--hand` three times and add `--joined`. We tested the drawing with made-up angles only. The twelfth run shows three separate arms on one supply. `viewer board` reads the stop board's own memory.

## Why you can believe the numbers on the page

- **The page works out no value.** It shows the last recorded value at or before the time on the clock, rounded. The page holds the recording files byte for byte.
- **A test reads the whole page.** It runs the page's script on a small stand-in for a browser, goes through all twelve films, and compares 212 readings with the recordings: banner, outcome, numbers, lamps and their marks, arms, brake pads, points of every curve, and the list.
- **Planted mistakes are found.** A reviewer planted nine bugs in the page, such as an upside-down arm or curves 10 ms late, and our first tests missed all nine. They are now test cases, and each one is found.
- **A real browser showed the same, letter by letter.** Chrome 156 made the same tour, and its 212 readings have the same fingerprint (a hash) as the stand-in's. If page or recordings change, the test fails until somebody looks again.
- **More than 20,000 texts computed by the page's inner functions** are compared too, just before and after each lamp change.
- **The camera changes nothing.** The same run with and without it is equal bit for bit.
- **Seven runs repeat a row of the [published fault table](../../../independent/commercial/joint/cases/results/level1-confirmation.md)** and give the same movement within 0.01 mm. The false stop has the same moment and reason.
- **By hand:** brake timing within 0.1 ms, the fall without a brake within 10 %, the holding current inside the range that friction allows, and the wrong current reading within 5 % of the factor we planted.

## What we got wrong first

- **Wild orders:** the list said that the drive found the fault itself (error 75). Our board had ordered it off 0.05 ms earlier. The error code only appears because the model lets the program of a drive in reset run on. The fault table still lists it as the drive's own check.
- **Numbers:** the page led with the whole way of the hand, planned movement included. That made the harmless-looking bad reading seem worse than the frozen program.
- **Holes in a table:** a lamp kept its green mark for 490 ms without data.

**Labels:** the drive is the maker's control code with our repairs, **executed**. Motor, gear, arm, brake, supply and boards are **our model**. Friction, play, stiffness and cable values are **estimates**.

    independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_viewer

## What this does not show

- **How a real joint behaves.** A clear picture is no better than the model behind it.
- **How often something happens.** For counts use the [virtual joint study](VIRTUALJOINT.md).
- **Short peaks.** Values are kept every 0.05 ms from 1 ms before to 5 ms after zero, every 0.25 ms further out, and every 1 ms beyond that. A current peak in between is missing. Lamps are exact to 0.05 ms.
- **What the robot could know.** The page shows the true current and torque of the model. The boards see only their wires, sensors and messages.
- **A real leg or a real drive.** Both ways in exist and are tested with made-up tables. No drive's own log file has been read.
- **Colours, layout and smooth playing.** The tests read texts and positions. For the rest we looked at a few pictures in Chrome, wide and phone-sized, light and dark. Firefox, Safari, a real phone and screen readers are untested. A browser without the unpacking function `DecompressionStream` cannot play the page, and the page then says so.
