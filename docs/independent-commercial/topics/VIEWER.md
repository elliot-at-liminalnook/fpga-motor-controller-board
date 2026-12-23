# You can now watch the virtual joint fail, moment by moment

**One HTML file plays twelve runs of the [virtual joint](VIRTUALJOINT.md), slowed down where something happens.** Open [gallery.html](../../../independent/commercial/openstack/viewer/gallery.html) in a browser. On GitHub, download it first. It works without a network, on a phone, with the keyboard, and in light and dark.

**Everything it plays today is simulation.** The page says so at the top. No hardware exists yet.

Three things are easier to see here than in our tables:

- **The brake that does not grip.** The healthy drive holds the arm. Our own stop board then tells it to let go, and the arm falls. The hand moves 919 mm.
- **The bad current reading.** Every lamp stays as it was. Only the real current and the drive's last answer part, and the hand is up to 13 mm from where it would have been.
- **The cut supply wire.** The falling arm turns the motor into a generator and feeds the drive. Its health pulses go on for 77 ms, so nobody notices the cut.

Written 2026-12-23 19:17 UTC.

## What the page shows

| Part | What it tells |
|---|---|
| Two arms | This run, and beside it the same machine in a healthy stop or with nothing broken. The dashed line is the planned path |
| Lamps | **Health wire** (the drive toggles it while it works), **stop wire** (the drive lets go when it opens), reset wire, brake, both boards and the supply |
| List | What happened, in plain sentences. Select a line to jump there |
| Curves | Angle, current, voltage, torque and brake, with the values at the cursor |

Keys: space plays, the arrows go one recorded moment, P and N go to the previous and next event, 0 goes to the zero moment.

## The twelve runs

| Run | Outcome | Hand moved, mm |
|---|---|---:|
| A clean planned stop | stopped and held | 63 |
| The drive's program freezes | stopped and held | 102 |
| The robot computer goes silent | stopped and held | 135 |
| The brake does not grip | NOT stopped | 919 |
| The gear slips | NOT stopped | 842 |
| The drive pushes the wrong way | stopped and held | 73 |
| A bad current reading nobody noticed | nobody stopped it | 363 |
| A stop for nothing | stopped for nothing, and held | 17 |
| The drive's supply wire is cut | stopped and held | 303 |
| Wild orders and no current limit | stopped and held | 50 |
| The stop board loses its power | stopped and held | 56 |
| Three arms on one supply, one freezes | stopped and held | 102 |

Zero is the fault, or the stop itself where nothing is broken. The false stop is the only one among 392 healthy runs of the virtual joint study. Distances include movement that was planned anyway.

## Make your own

From the repository root. The study must be [set up](../../../independent/commercial/openstack/README.md) first, except for the third command.

    L=independent/commercial/bin/light; V="python3 -B -m independent.commercial.openstack.viewer"
    $L $V list                                             # faults and jobs
    $L $V one 'gear slips' --job hold --out slip.html      # films one fault and writes its page, about 10 s
    $L $V table bench.csv --kind measurement --hand 0.4 --title 'First bench day' --out bench.html

**The third command is for a real drive.** The table needs a column `t_ms` and columns such as `j0.angle` (degrees), `j0.amps` or `j0.coil` (0 or 1). All names are in [form.py](../../../independent/commercial/openstack/viewer/form.py). What you did not record shows as "not recorded". You must say yourself whether it is a simulation or a measurement, and the page cannot check that.

**A leg of three joints fits the same file:** give `--hand` three times and add `--joined`. We tested the drawing with made-up angles only. The twelfth run shows three separate arms on one supply. `viewer board` reads the stop board's own memory.

## Why you can believe the numbers on the page

- **The page works out no value.** It shows the last recorded value at or before the time on the clock, rounded. The page holds the recording files byte for byte.
- **A test decodes the recordings a second way** and compares more than 20,000 displayed texts, at random moments and just before and after each lamp change. A planted wrong digit is found.
- **We read 84 sets of values and lamps from the screen of a real browser** (Chrome 156). The same test compares them.
- **The camera changes nothing.** The same run with and without it is equal bit for bit.
- **Seven runs repeat a row of the [published fault table](../../../independent/commercial/joint/cases/results/level1-confirmation.md)** and give the same distance within 0.01 mm. The false stop has the same moment and reason.
- **By hand:** brake timing within 0.1 ms, the fall without a brake within 10 %, the holding current inside the range that friction allows, and the wrong current reading within 5 % of the factor we planted.

Looking at the pictures found four mistakes of our own. One mattered: "brake does not grip" had the green mark of normal work while the arm fell. It now has a test.

**Labels:** the drive is the maker's control code with our repairs, **executed**. Motor, gear, arm, brake, supply and boards are **our model**. Friction, play, stiffness and cable values are **estimates**.

    independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_viewer

## What this does not show

- **How a real joint behaves.** A clear picture is no better than the model behind it.
- **How often something happens.** These are twelve chosen runs. For counts use the [virtual joint study](VIRTUALJOINT.md).
- **Short peaks.** Values are kept every 0.05 ms from 1 ms before to 5 ms after zero, every 0.25 ms further out, and every 1 ms beyond that. A current peak in between is missing. Lamps are exact to 0.05 ms.
- **What the robot could know.** The page shows the true current and torque of the model. The boards see only their wires, sensors and messages.
- **A real leg or a real drive.** Both ways in exist and are tested with made-up tables. No drive's own log file has been read.
- **Every browser.** We looked in Chrome only. Old browsers lack the unpacking function (`DecompressionStream`) that the page uses, and it then says so. The versions it names, Firefox 113, Chrome 80 and Safari 16.4, are from memory and unverified.
