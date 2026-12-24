# Brief: what the library changes

**Keep buying moteus drives, one at a time for now. Start with the free edits and repairs. Buy no brake, output shaft or battery yet, and draw no stop board.**

*2026-12-23, fourth edition. Reading and hand sums only: nothing here was run, built or measured. Project numbers are simulation or estimates. Next runs: [QUEUE](QUEUE.md). Details: [CONFLICTS](CONFLICTS.md), [PARAMETERS](PARAMETERS.md). Gaps: [MISSED](MISSED.md).*

**Words.** *Reset:* a wire that holds the drive's processor off. *Pulses:* the drive's sign that it is well. *Branch:* the drives behind one supply switch. *Clamp:* a resistor that burns braking energy. *Bad day:* weak motor, hot winding, double gear friction. *Small guard:* a stop board with timers but no processor. *Watching board:* one with a processor that compares movement with orders.

## Five findings most likely to change what is built

1. **The first stop part is probably one combined board.** It is the watching board, with the small guard's reset paths and stop memory in plain hardware. The guard alone needs 29 parts, against 22 for the watching board, and misses a drive that pushes wrongly while its pulses look healthy. The [newest verdict](specs/small-stop-board-FINAL.md) has one author, who is about 7 in 10 sure. It departs from a [3 to 0 vote](debates/relay-or-boards-FINAL.md) taken before parts were counted. **This is the weakest of the five.** Nobody has counted the combined board's own parts. [Job 3](QUEUE.md) brings the guard back at 10 bad runs of 44 or fewer, and our estimate is 9.
2. **The listed arm brakes and shafts are too weak.** The shoulder needs at least 37 N·m cold, not 14 ([conflict 30](CONFLICTS.md)). A braking shoulder asks about 27 N·m of the elbow, whose drive has 17. So a shoulder fault must close the elbow brake too, and that brake must be a stronger one, mayr 8982 size 60 ([two joints](wave3/twojoints/SECOND.md)). A stop from 4.7 rad/s puts 116 to 165 N·m on the output shaft; the advised steels bend from about 147 ([shaft count](followup/steel-shaft-or-other-gear-COUNT.md)).
3. **Our stopping distances are too short.** After a freeze at top speed, 98 mm becomes about 125 with a real arm. With a nominal 4 N·m brake, 103 becomes about 148, or 210 when it is hot and slow ([corner machines](guide/apply/win-20.md)). A straight arm whose two drives both die goes about 0.27 m ([two joints](wave3/twojoints/REPORT.md)). None is clear space for a person.
4. **Our stop rules attack healthy joints.** In 26 stored runs a harmless pause became a reset, and all 26 then cut the supply of the neighbours too ([repair 5](repairs/05-board-false-resets.md)). The 0.10 rad path limit stops at least 7 of 12 healthy walks, by hand ([repair 14](repairs/14-own-walk.md)). The timer that watches the pulses can end after 0.17 ms, while a healthy drive may leave 0.206 ms between the edges it counts ([conflict 2](CONFLICTS.md)).
5. **Starts and our own bench program are weak moments.** By code reading, a drive that our board has reset obeys motion orders again ([repair 12](repairs/12-lock-every-start.md)). An error in the brake switch skips the stop order, and a frozen computer leaves the brake open ([repair 13](repairs/13-bench-program.md)). That program also never sends our drive's 20 ms permission, so a drive with our setting should refuse to move at all (same page, section 7; no repair written). Raise no arm before all of this is repaired.

## What changes in the recommendation

- **First evening:** copy the files (Git does not track them on this branch), then follow the [repair plan](repairs/README.md): light edits first, then one heavy batch of about 8 to 10 hours.
- **Pages:** 632 of 658 proposed edits are ready, by reading ([index](pages/README.md)). Stopping and bench pages come first.
- **Bench:** one stop action must cut motor power and brake coil together. Fit a diode, a capacitor and a real clamp first. The capacitor and clamp must stay on the drive's side of that switch, as the [index](pages/README.md) reads it (sections 1 and 3).
- **First joint:** buy one M8325s as a motor on test, after the owner's yes. Once a procedure is approved, stay at about 2 rad/s until torque is measured ([conflict 31](CONFLICTS.md)).
- **Firmware:** lock the drive after every start. While running, refuse motion orders without a valid number, but always obey a stop ([votes](wave3/orders3/SECOND.md)).
- **Legs:** two branches per leg ([conflict 7](CONFLICTS.md)). Rate each clamp for about 170 J ([row 18](PARAMETERS.md)). The wait before cutting power is open.
- **Battery:** plan on 8 cells up to 10 rad/s, by 2 votes to 1 ([conflict 5](CONFLICTS.md)). Buy none.
- **Walking, later:** alarm when both halves of the tilt sensor (turn rate and acceleration) give four equal raw readings in a row. What to do then is unknown ([tilt](wave3/tilt/SECOND.md)).

## What gets stronger

- **Buying first.** Judges voted [3 to 0](debates/drive-bought-or-copy-FINAL.md) against a changed copy. Revision E's best design won 23 simulated runs, lost 24 and tied 583 ([page](../topics/REVEINJOINT.md)).
- **A plain arm tube.** By hand, 40 × 2 mm of certified 6061-T6 aluminium survives a 165 N·m brake stop 3.2 times over. The clamps at its ends are the open risk ([limbs](wave3/limbs/SECOND.md)).
- **The sources.** The [audits](audit/) of the last 14 areas found 89 of 999 citations wrong or incomplete (our count). None we read changes the buying advice.
- **Nobody within reach.** Nothing here protects a person.

## What gets weaker

- **The small guard as a board of its own.** Even a good version drops the hand 128 to 184 mm if one brake switch is shorted, not 16 ([verdict](specs/small-stop-board-FINAL.md)).
- **15:1 with the M8325s.** Motor drag can take its bad-day margin from +1% down to −7%. A slow easing of the torque brings +1% back ([repair 7](repairs/07-gear-drag.md)). With the drag measured on one M8325s it lands between −3% and +2% ([prior 14](guide/prior-14.md)). With one similar motor's cooling as well as the largest drag it is −38%, or −9% eased ([prior 3](guide/prior-3.md)).
- **Small n1 drives.** By hand they hold 8 to 9.6 A, not 13.8 ([index](pages/README.md), item 17).
- **Revision E's monitor.** Only 23 of its 35 wins look safe until a rerun ([repair 8](repairs/08-alarm-leak.md)).
- **"The stop makes it safe."** By hand, a closed brake can leave 58 to 117 N on a trapped hand ([prior 6](guide/prior-6.md)).

## Numbers not to rely on until a rerun

| Number | Why |
|---|---|
| Any "beyond a healthy stop" | That stop should be about 48 mm, not 62.9 ([repair 1](repairs/01-healthy-stop.md)) |
| "71 to 106 mm" after a freeze | The arm is too light ([conflict 29](CONFLICTS.md)) |
| Plain relay: 1 bad run of 154 | Stored rows give 29 ([repair 3](repairs/03-planted-and-still-on.md)) |
| "Output stage ignores off": 16 of 16 stopped | The fault was never planted (same page) |
| "Cut leg power a second later" | About 76 A flowed, not 27; perhaps 120 ([repair 10](repairs/10-leg-heat.md)) |
| Bad-day passes in PACKAGE | Motor drag left out ([repair 7](repairs/07-gear-drag.md)) |

## What nobody knows

We found no published value for:

- our brake's longest grip time;
- the bought gear's stiffness, friction and rated play;
- the M8325s's cooling;
- how often drives short, magnets slip or joints stop falsely.

No run shows which rule is best when all orders stop, or how fast the robot computer notices false pulses. The [bench procedures](procedures/README.md) are not approved for use.

## Changed since the third edition

- The combined board replaces the small guard as first candidate.
- Elbow brake, two-joint, limb and tilt findings are new.
- The relay count is 29; the leg-cut wait is open.
- A last check against the linked pages corrected the tilt alarm and the 15:1 margin, and added the doubts about the combined board, the pulse timer and the missing permission.
