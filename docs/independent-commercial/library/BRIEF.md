# Brief: what the library changes

**Keep buying moteus drives, one at a time for now. Do the free easy wins first. Buy no brake, output shaft or battery pack yet, and draw no stop board.**

*2026-12-23, third edition, corrected by a critic against the pages behind it ([what changed](#corrected-in-this-edition)). Reading and hand sums only: nothing was run, built or measured for this page. Project numbers are simulation or estimates. Next runs: [QUEUE](QUEUE.md). Details: [CONFLICTS](CONFLICTS.md), [PARAMETERS](PARAMETERS.md). Gaps: [MISSED](MISSED.md).*

**Words.** *Reset:* a wire that holds the drive's processor off. *Branch:* the drives behind one supply switch. *Clamp:* a resistor that burns braking energy. *Bad day:* weak motor, hot winding, double gear friction. *Small guard:* a stop board with timers but no processor. *Cold* and *hot* brake: up to 60 °C, and 100 to 120 °C, where its maker takes off 30%.

## Five findings most likely to change what is built

1. **The listed mechanical parts are too weak.** The 14 N·m shoulder brake should be at least 37 N·m cold: 19.8 N·m of load × 1.3 margin ÷ 0.7 for a hot brake. The load is a hand sum for a straight arm with 1 kg. Reviewers voted for at least 28; the 1.3 margin came later and had no such vote. By hand, a stop from 4.7 rad/s puts 116 to 165 N·m on the output shaft, depending on the brake. The advised steels start to bend at about 147 to 154 N·m ([conflicts 30, 31](CONFLICTS.md), [shaft count](followup/steel-shaft-or-other-gear-COUNT.md)).
2. **Our simulated arm is too light, so our stops look too short.** After a freeze at top speed the hand moves 98 mm in our middle case. By hand, a real arm gives about 125 mm. With a brake at its nominal 4 N·m the pair is 103 and about 148 mm. A hot brake that is also slow gives about 210 mm ([arm count](followup/true-arm-COUNT.md), [corner machines](guide/apply/win-20.md)). None of these is clear space for a person.
3. **The first stop part may be a small guard, not the watching board.** The plain relay's good score hid 28 of 154 runs in which the motor stayed on. All three judges chose the guard, if a repaired comparison agrees ([verdict](debates/relay-or-boards-FINAL.md)). The guard has never been simulated. A [review](specs/small-stop-board-REVIEW.md) found that one stuck part disabled its stop button. The [specification](specs/small-stop-board.md) now repairs that, but nobody has rechecked it, and the guard has grown to 32 to 36 chips and transistors.
4. **Our stop rules can attack healthy joints.** A working clamp looks stuck: 41 A by hand, limit 20 A. The 0.10 rad path limit very likely stops our own walk ([conflicts 4, 33](CONFLICTS.md)).
5. **Starts and restarts are the weak moments.** By code reading, the drive obeys motion orders again after a reset by our own wire. A joint sensor that slipped one motor turn while off fooled 16 of 16 simulated machines ([lock count](followup/lock-after-reset-COUNT.md), [angle](angle/SECOND.md)).

## What changes in the recommendation

**First, the best [easy wins](guide/EASY-WINS.md).** They cost nothing to start. [Edit cards](guide/apply/) exist for all 20. By their own status lines 3 are ready and 17 wait, at least in part, for a decision by the owner. None was run.

- **Write two safety lines:** removing a motor removes its brake, and how to free a trapped person. Our reviews still disagree on the order of steps for the second.
- **Test each brake at 1.3 times its load,** about every 8 hours or shift, arm hanging. This proves holding, not stopping.
- **Correct the brake list.** Candidate for both lifting joints of the shoulder: mayr size 80, the 4 N·m type.
- **Draw a main fuse right after the battery.** Leave its size blank.
- **Label the old stop distances** "not clear space".
- **At every enable, aim at the measured angle first.**
- **Copy other robots:** glue encoder magnets, mark screws, hold cables on both sides of a joint. Cable faults hit 11 robots we read about ([list](guide/COPY-FROM-OTHERS.md)).

**Then, step by step:**

- **Step 3, first joint:** buy one M8325s as a motor on test. Choose the top speed before the shaft: about 2 rad/s until torque is measured.
- **Step 4, firmware:** lock the drive after *every* start. Let only a new order restart its deadline.
- **Step 5, stop boards:** replace "start with the one that watches" with "draw neither yet".
- **Legs:** two branches per leg, no switch per joint. Rate each clamp for about 170 J in one stop, not 50 to 72 J.
- **Stop button:** on a stepping robot, "foot down, stand", then a timer locks it. First value 3.2 s, untested.
- **Battery:** plan on 8 cells, by 2 votes to 1 and about 60% sure. It holds only up to 10 rad/s, with 4% of voltage to spare on a bad day. How many strings of cells sit side by side may matter more than the ninth cell ([page](guide/prior-11.md)). Buy none.

## What gets stronger

- **Buying first.** Judges voted 3 to 0 against a changed copy and against Revision E for the first joint. In simulation Revision E's best design won 23 runs, lost 24 and tied 583 ([page](../topics/REVEINJOINT.md)). The judges read the same pages: agreement, not proof.
- **Closing the brake at once on a fault.** Three reviewers of three kept this rule. In a planned stop the healthy drive slows the arm first ([count](brakes/SECOND.md)).
- **A second brake after the gears, for a heavy arm.** When holding parts broke, it cut bad runs from 132 to 9 of 180, against 98 with better software alone. The 9 left are one double fault that dropped 9 of 20 arms ([page](../topics/HOLDARM.md)).
- **Nobody within reach.** No stop rule here protects a person.

## What gets weaker

- **The main case for a custom drive.** moteus can add up its three current readings and notice one bad sensor. It cannot notice three that are wrong by the same share. By hand, our patch also misses a dead sensor above about 3 rad/s until its filter is repaired ([page](guide/prior-8.md)).
- **15:1 with the M8325s.** With motor drag its bad-day heat margin is 0 to −7%, if the motor carries all the friction. Cooling matters more and nobody has published it: with the cooling of one similar motor the margin is −38% ([page](guide/prior-3.md)).
- **Small n1 drives.** By hand, an n1 holds 8 to 9.6 A as set today, with a fan in 40 °C air. Shoulder roll needs 18 A with an empty arm held out sideways, so it needs an x1 too.
- **"The stop makes it safe."** By hand, a closed brake can leave 58 to 117 N on a trapped hand after contact at 0.2 to 0.4 m/s. The published limit is 140 N for a hand but 65 N for a face ([page](guide/prior-6.md)).

## Numbers not to rely on until a rerun

| Number | Why |
|---|---|
| Any "beyond a healthy stop" or "within 25 mm" | Our healthy stop is 62.9 mm; by hand 40 to 55 is expected, most likely about 48 |
| 71 to 106 mm after a freeze | The arm is too light |
| 84 N·m on the coupling | By hand 116 to 165 with a real arm at 4.7 rad/s |
| Plain relay: 1 bad run of 154 | That is 1 *extra*. By hand 8 to 22 extra. If a motor left on counts as bad: 42 in all, against 13 with both boards |
| "Output stage ignores off": 16 of 16 stopped | The fault was planted with strength zero |
| "Cut a leg's supply a second later" | Motor heat was undercounted; one second is not shown safe |
| Bad-day passes at 14:1 and 15:1 | Motor drag left out |
| n1 holds 13.8 A | The maker's limit, not our setting |
| What Revision E's monitor adds | Its alarm leaked onto the bus. Its noise was 0.04 A; we estimate 0.104 A for its own circuit |

**2 of 76 falls** still stands, but brake and reset earned it, not a joint switch.

## What nobody knows

Our searches found no published value for:

- our brake's longest grip time;
- the bought gear's stiffness, friction and rated play;
- the M8325s's cooling;
- the slow current noise of a real c1;
- how often drives short, magnets slip or joints stop falsely.

**The bench procedures are [not approved for use](procedures/README.md).** Their repairs were never reviewed. Buying needs the owner's written yes.

## Corrected in this edition

| Was | Now | Why |
|---|---|---|
| 98 mm becomes about 145 | 98 becomes 125; 103 becomes 148 | The old pair mixed two brakes. A [reviewer](followup/true-arm-REVIEW.md) had already refused it |
| 15:1 margin "−7% and +2%" | 0 to −7%, or far worse | No page gives +2% for this gear; cooling was missing |
| "Closing at once" proved by 132 to 9 | Two separate points | Those runs tested a second brake |
| Relay "8 to 29" | 8 to 22 extra, or 42 in all | Two ways of counting were mixed |
| Coupling "105 to 165" | 116 to 165 | 105 N·m is probably the strongest brake's torque, not a peak at this speed |
| Monitor noise "not the maker's 0.36 A" | 0.104 A | 0.36 A belongs to the moteus x1 |
| "Most edits wait for one yes or no" | 3 ready, 17 waiting at least in part | Counted from the cards |
