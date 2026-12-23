# Four extra stop rules pay for themselves. A fifth finds bad current readings, but should only warn

The [virtual joint](VIRTUALJOINT.md) showed faults that its stop board did not notice, or noticed late. We tried seven extra rules that use only what the board already hears or measures, plus a counter in each order.

- **Unnoticed fault runs: 46 → 12 of 288 runs** with five rules, on 16 fresh machines and 18 kinds of fault. **Most of that is the fifth rule, the force sensor.** Without it, 39 stay unnoticed.
- **Lost current limit with wild orders: worst distance past the plan 98 → 62 mm**, middle 64 → 17 mm.
- **Cut supply wire: noticed after 16 ms instead of 86 ms** in the middle. The worst is still 234 ms: a hanging arm that hardly moved and drew almost nothing.
- **Bad current readings: noticed in 38 of 64 runs instead of 11. That does not move the hand less.** You only learn that the drive no longer knows its own current.
- **No false stop** on 28 fresh machines in the full joint, or on 1000 fresh machines in 975 simulated hours of a small model.
- **The force rule is fragile.** Gear friction 25 % above our estimate stopped 10 of 160 healthy machines, and a sensor zero 2 N·m off stopped 12 of 160. Friction is a guess of ours, so let this rule warn, not stop, until you have measured yours.

Everything here is **our simulation**. In the full joint the maker's control code is executed. Nothing was built or measured. Written 2026-12-23 19:44 UTC.

## Words

- **Stop board, planned stop, health wire:** as in [VIRTUALJOINT](VIRTUALJOINT.md).
- **Order:** the angle, speed and torque the robot computer sends 500 times a second. **Answer:** what the drive reports back. The board overhears both.
- **Force sensor:** measures the torque in the joint after the gears, in N·m. Holding the arm level takes 17.3 N·m.
- **Past the plan:** how far the hand went outside every angle the plan still had to reach.
- **Wrong distance:** how far the hand went beyond a healthy stop of the same machine from the same moment, along the path too. It counts from the moment somebody noticed, if the hand was on its plan until then.

## The rules

| Rule | Stops when | Then | Needs |
|---|---|---|---|
| **Force sensor against motor torque** | They differ by more than friction and the turning motor explain: 2.5 N·m + 30 % of the load + 0.12 × acceleration, summed up to 0.05 N·m·s. Friction can only take torque away, so the "wrong" side gets half that room | brake, drive holds | force sensor with a checked zero |
| **Motor torque against plan** | The drive reports 60 N·m more or less than the order's own torque | drive off, brake | nothing new |
| **Drive volts against board volts** | They differ by 2.5 V in three answers in a row ([STOPBOARD](STOPBOARD.md)'s rule) | brake, drive holds | nothing new |
| **Order jumps** | An order is more than 0.02 rad from where the last one was heading | drive off, brake | nothing new |
| **Order number stands still** | Two orders in a row carry an old number | brake, drive holds | **a counter in each order.** Today there is none |

All limits were chosen on development machines, before the scoring below.

**What each rule added there**, 8 machines and 16 kinds of fault. "Nearest healthy approach" is how close healthy work came to the limit, where 100 % is a stop:

| Rule | Fault runs noticed sooner, of 128 | Of these, never noticed until now | Only this rule, or 5 ms before the next | Nearest healthy approach |
|---|---:|---:|---:|---:|
| Order jumps | 5 | 2 | 5 | 0 % |
| Order number stands still | 8 | 8 | 8 | 0 % |
| Motor torque against plan | 8 | 0 | 8 | 53 % |
| Drive volts against board volts | 8 | 0 | 8 | 19 % |
| Force sensor against plan | 2 | 0 | 0 | 70 % |
| Force sensor against motor torque | 22 | 13 | 22 | 0 % |
| Supply power against motor power | 2 | 2 | 0 | 51 % |

**Two rules were dropped.** *Force sensor against plan* saw nothing that motor torque against plan did not see sooner. *Supply power against motor power* was never first, and it needs a good current reading for the whole branch.

**A third idea needs the drive.** The three phase currents must add up to zero. By a hand formula on the development runs, a 4 A limit finds a dead sensor within 6 ms on all 8 machines and a drifting one within 42 to 91 ms. It can never see all three sensors wrong by the same share. The drive reads all three currents, but none of its answers carries their sum, so this would be a small firmware patch. It is an **estimate**, not built.

## Scored once, on fresh machines

16 machines, one random moment each. Left of the arrow: today's board. Right: the same run with the new rules. Pairs of distances and times are middle / worst. "Noticed after" covers only runs that somebody noticed, so new late catches can raise it.

| Fault | Runs noticed | Noticed after, ms | Past the plan, mm | Runs both boards stopped | Wrong distance in those, mm |
|---|---:|---:|---:|---:|---:|
| One current sensor dead | 3 → **11** of 16 | 90 / 101 → 27 / 311 | 0.0 / 24 → 0.0 / 24 | 3 | 4.9 / 15 → 4.9 / 15 |
| One current sensor stuck | 6 → **9** of 16 | 49 / 158 → 107 / 183 | 1.2 / 29 → 1.2 / 29 | 6 | 24 / 54 → 24 / 44 |
| Current sensors read too little | 1 → **12** of 16 | 0.6 / 0.6 → 24 / 339 | 0.1 / 24 → 0 / 24 | 1 | 0 / 0 → 0 / 0 |
| One current sensor drifts | 1 → **6** of 16 | 352 / 352 → 301 / 442 | 1.8 / 22 → 1.3 / 17 | 1 | 400 / 400 → 400 / 400 |
| Current limit lost and wild orders | 16 → **16** of 16 | 18 / 26 → 8.8 / 11 | 64 / 98 → 17 / 62 | 16 | 70 / 148 → 24 / 61 |
| Drive supply wire cut | 15 → **16** of 16 | 86 / 436 → 16 / 234 | 16 / 28 → 0.1 / 24 | 15 | 15 / 67 → 0.0 / 42 |
| Wrong orders, heard by all | 13 → **16** of 16 | 2.4 / 3.8 → 1.9 / 2.8 | 15 / 34 → 14 / 29 | 13 | 14 / 39 → 13 / 32 |
| One order repeated for ever | 3 → **16** of 16 | 25 / 48 → 4.1 / 4.9 | 0.1 / 24 → 0.0 / 9.4 | 3 | 0 / 22 → 0 / 2.4 |
| Motor angle sensor slipped | 15 → **15** of 16 | 0.8 / 10 → 0.8 / 10 | 14 / 32 → 14 / 32 | 15 | 15 / 43 → 15 / 43 |
| Motor angle sensor frozen | 12 → **12** of 16 | 80 / 326 → 61 / 282 | 11 / 49 → 7.4 / 41 | 12 | 32 / 49 → 18 / 44 |

- **Not changed at all** by the new rules, for better or worse: orders late, battery lost, wrong share of the voltage asked for, orders lost, drive repeats its last answer, battery sags, branch pulled down by a neighbour, winding hot.
- **One run got worse by more than 5 mm.** Wrong orders on machine 7004: 14 → 32 mm. The drive now lets go at once while the arm is falling fast.
- **Why noticing bad current readings does not help the hand.** In the 27 runs that are new catches, the hand went 0.9 / 24 mm past the plan before and 0 / 24 mm now (middle / worst). These faults fool the drive's torque, but its angle loop still steers the arm. What you gain is a stop before the next thing goes wrong: with readings too small, the winding carries more current than the drive believes.
- **No rule fired before its fault struck.**

## Healthy work and false stops

| Healthy work | Machines | Hours | Machines stopped by the new rules | Highest true share, 95 % |
|---|---:|---:|---:|---:|
| Big model, maker's code executed | 28 | 0.122 | 0 | 10 % |
| The same recordings, fresh sensor errors, 200 draws | 28 | 24.3 | 0 | says nothing about new machines |
| Small model, new machines | 1000 | 975 | 0 | 0.3 % |

- **28 machines can show very little:** up to 10 % of machines could still be stopped in 16 s of such work.
- **Replaying a recording with new sensor errors** shows that noise and small sensor errors alone do not trip the rules. The people, the mechanics and the drive stay the recorded ones, so 24 replayed hours are not 24 new hours.
- **The small model** has new machines, new moves and people pushing with up to 20 N·m (50 N at the hand), hot, cold and with a low battery. On 111 recorded healthy runs it came as close to the force limit as the full joint did (correlation 0.99 at two tighter limits). It has no supply, no message delays and no drive program. **So it tests only the force and torque rules.** For the volts and order rules there are only the 28 machines.
- **By the count of machines, at most 0.003 false stops an hour** from these two rules in the small model (95 %). The people and the friction in it are our choices, not measurements.
- **Torque against plan came to 98 % of its limit** in those hours, when people pushed. It has little room left.
- **Today's own board** ended 2754 of the 60000 one-minute pieces of that work, because a push moved the arm 0.1 rad off its path. The new rules were not watched after such a stop.

**What does make the force rule stop healthy machines** (small model, 4 minutes each, the same 160 machines on every line):

| Force sensor zero off by, N·m | Machines stopped |
|---:|---:|
| 0 | 0 of 160 |
| 1 | 0 of 160 |
| 2 | 12 of 160 |
| 3 | 93 of 160 |
| 4 | 156 of 160 |
| 6 | 160 of 160 |
| 8 | 160 of 160 |

| Gear friction, times our estimate | Machines stopped |
|---:|---:|
| 1 | 0 of 160 |
| 1.25 | 10 of 160 |
| 1.5 | 23 of 160 |
| 2 | 57 of 160 |
| 3 | 121 of 160 |

- **Check the zero at every start,** with the arm hanging or resting at a known angle, where you know the load. It must stay within about 1 N·m, which is 6 % of the load of a level arm. On the 28 machines of the full joint 2 N·m stopped none and 4 N·m stopped 27 or 28.
- **Measure your gear's friction first.** The rule's room comes from our estimate. Cold grease already counts 1.6 times that estimate here, and the table multiplies on top.
- **A force sensor that freezes** stopped 241 of 392 healthy runs. That is a real fault, but the arm did not need to stop.

## After an alarm: hold or let go?

The brake needs about 28 ms to grip. Should the drive hold the arm until then? Wrong distance, middle / worst:

| Fault, development machines | Runs | Drive holds until the brake grips, mm | Drive lets go at once, mm |
|---|---:|---:|---:|
| One current sensor dead | 5 | 4.3 / 311 | 12 / 352 |
| Current sensors read too little | 4 | 6.5 / 286 | 12 / 326 |
| Drive supply wire cut | 8 | 0.0 / 0.0 | 13 / 22 |
| One order repeated for ever | 8 | 0.0 / 1.0 | 13 / 21 |
| Motor angle sensor frozen | 6 | 14 / 32 | 20 / 34 |
| Motor angle sensor slipped | 3 | 7.1 / 15 | 20 / 24 |
| Wrong orders, heard by all | 5 | 26 / 43 | 13 / 18 |

**Holding is better, except when an order jumps.** Then the drive would chase the wrong order until the brake grips.

## Which rules to build

1. **Motor torque against plan** and **drive volts against board volts**: no new part, clear gain. Build these first.
2. **Order number stands still**: needs one counter in each message. Noticed 3 → 16 of 16.
3. **Order jumps**: no new part, 13 → 16 of 16.
4. **Force sensor against motor torque**: as a **warning only**, and only if the joint has a force sensor anyway. Turn it into a stop after you have measured the friction and seen the zero hold.

## Two mistakes in the joint, repaired here

Both sides of every comparison use the repairs. The joint's own files are unchanged.

- **Behind a cut supply wire** the simulated supply went on charging the drive. The board saw that impossible current and stopped for it, so the fault looked easier than it is.
- **The drive's voltage answer** was a slowly filtered value. The maker's program answers with its latest reading. We also added a 1 % error, noise and 0.1 V steps (error and noise are estimates).

## Run it

    independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_watchmore
    python3 -B -m independent.commercial.studies.watchmore.study score                                 # the fresh machines, about 20 minutes, queues itself
    independent/commercial/bin/light python3 -B -m independent.commercial.studies.watchmore.numbers page       # the tables above

The joint was still under review when this was scored (its files: checksum `d3d3c55db638`). If it changes, run `study score` again: pieces are kept by that checksum.

## What this does not show

- **Real hardware.** Friction, stiffness, sensor errors and cable values are estimates.
- **That a stop is safe.** No false stop on 1000 simulated machines is not a safety claim. A rule that is quiet in our small model may not be quiet beside your people and your gear.
- **Other loads and gears.** All limits belong to this one joint. A lighter joint needs its own.
- **Real bus delays.** An order that arrives 3 ms late at the fastest move (6.3 rad/s) looks like a jump of 0.02 rad. That is a hand calculation, not a test of a real bus.
- **Faults of the board that runs the rules,** or two faults at once. The four faults no new rule helped on development machines (wrong voltage weak and strong, slipping gear, broken coupling) were not scored again.
- **Anything for an arm whose gear or brake has failed.** These rules notice; they cannot hold.
