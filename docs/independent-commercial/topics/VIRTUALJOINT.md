# One complete virtual joint: most single faults end in a short stop, but nothing holds the arm when the one holding part breaks

We joined every protection we had designed into one simulated joint and ran 88 faults on 16 fresh machines.

- **If something can still hold the arm, the joint stops.** Leaving out the seven cases in the next point, 1,112 of 1,296 fault runs ended in a stop. 6 did not. In 65 nobody noticed although the hand left its path, and 113 had no visible effect.
- **If the only holding part breaks, the arm falls.** A slipping gear, a broken coupling, a brake that does not grip, or a stop board stuck at "run": 102 of 112 such runs were not stopped. The brake sits on the motor side, so it cannot help when the gear or coupling lets go.
- **Bad current readings mostly go unnoticed.** 47 of 80 runs. The hand was then up to 20 mm off its path.
- **Healthy work was stopped on 1 of 28 machines**, in 0.122 simulated hours. That is far too little to promise a low rate.
- **The stop boards matter most.** Take them away and 44 of 66 runs turn bad, even with every repair inside the drive still there.
- **Joining the parts exposed clashes that separate tests had missed.** The worst: after one joint's branch was cut, the board mistook braking current for a stuck switch and cut power to the whole robot.

Everything here is **our simulation** around the maker's drive program. Nothing was built or measured. Runs from 2026-12-22 and 2026-12-23.

## Words

- **Level 1:** the maker's control source with our repairs, compiled for this computer and executed. Fast. **Level 0:** the compiled firmware image with the same repairs, executed on a model of the drive's processor. Slow.
- **Stop board:** our two paper boards. One watches and closes the brake or resets the drive. The other cuts the supply of a **branch**, the cable that feeds a few drives.
- **Health wire:** the drive toggles it while its control loop runs. **Stop wire:** the drive lets go when it opens.
- **Planned stop:** the board closes the brake while the healthy drive slows the arm, then lets the drive go.
- **Clamp:** a resistor that burns braking energy when the battery cannot take it.

## What runs together

| Part | What it is |
|---|---|
| Drive | Maker's code with our repairs, **executed** at both levels. At level 1 the 200 µs guard timer and the reset lead are our model |
| Motor, 15:1 gear with friction and play, load, brake, supply with braking neighbours, sensors | **Our model.** Makers' numbers where published, else estimates ([PARTS](../../../independent/commercial/joint/outside/PARTS.md)) |
| Watching rules | The programs of two earlier studies, unchanged, plus the timer chips, which are our model |

One clock steps everything every 50 µs. The board, the drive and the robot computer see only what their wires and sensors would show. The load is 17.3 N·m with the hand 0.4 m from the joint.

## Every fault, on fresh machines

16 machines never used before, one random moment each over the whole work, the same for every fault. Distances are at the hand, for the runs that stopped: middle / worst.

- **Past the plan:** outside every angle the plan still had to reach.
- **Beyond a healthy stop:** further than the same machine goes in a planned stop from the same moment, along the path too.

| Kind of fault | Faults | Runs | Stopped | Not stopped | Unnoticed, off its path | No effect | Past the plan, mm | Beyond a healthy stop, mm |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Motor angle sensor | 4 | 64 | 43 | 0 | 2 | 19 | 0 / 57 | 14 / 93 |
| Current sensor | 5 | 80 | 25 | 0 | 47 | 8 | 0 / 14 | 8 / 62 |
| Wrong voltage | 4 | 64 | 62 | 0 | 0 | 2 | 0 / 65 | 11 / 121 |
| Drive program | 7 | 112 | 112 | 0 | 0 | 0 | 0 / 83 | 8 / 144 |
| Messages | 8 | 128 | 91 | 0 | 12 | 25 | 0 / 30 | 14 / 79 |
| Supply | 8 | 128 | 87 | 0 | 1 | 40 | 0 / 33 | 4 / 312 |
| Hot winding | 1 | 16 | 0 | 0 | 0 | 16 | - | - |
| Stop parts, then a planned stop | 13 | 208 | 204 | 4 | 0 | 0 | 0 / 21 | 0 / 219 |
| Joint sensors, then a planned stop | 6 | 96 | 96 | 0 | 0 | 0 | 0 / 17 | 0 / 14 |
| Two or three at once | 18 | 288 | 280 | 2 | 3 | 3 | 0 / 61 | 8 / 310 |
| During a planned stop | 7 | 112 | 112 | 0 | 0 | 0 | 0 / 10 | 0 / 7 |
| **Only holding part broken** | 7 | 112 | 2 | 102 | 8 | 0 | arm falls | arm falls |

**Most "past the plan" values are 0, and that flatters us.** A fault at top speed scores 0 there because the plan had further to go.

**The 312 mm is not a wild swing.** The battery was lost, the falling load powered the drive, and the arm finished its planned move before anybody noticed. The full table also gives *wrong motion*, which counts from the moment somebody noticed if the hand was on its plan until then. For that run it is at most 12 mm.

**The recording** starts 0.5 s before the first part acts. In 37 of 1,171 recordings that was less than 0.4 s before the fault, because the fault was noticed late.

**One fault per machine and moment is little evidence.** Even 16 good machines out of 16 still allow 17 % bad ones (exact limit, 95 %).

Every fault with who noticed it and when: [all faults](../../../independent/commercial/joint/cases/results/level1-confirmation.md), [the one that needs another library](../../../independent/commercial/joint/cases/results/believed-confirmation.md).

## The faults to worry about

| Fault | What happened | What would help |
|---|---|---|
| Brake does not grip | A planned stop ends in a fall on 16 of 16 machines. **The healthy drive was holding the arm, and our own board told it to let go** | Let the drive reduce its torque slowly while the board watches the angle, and keep holding if the arm sinks. Not built yet |
| Gear slips, coupling breaks | Noticed after about 50 and 20 ms, but nothing can hold the arm | End stops, a counterweight, or a brake after the gears |
| Current limit lost, wild orders | Always stopped, but 46 mm past the plan in the middle and 83 mm at worst | A tighter torque limit in the watching rules |
| Current reading too small, dead or drifting | Mostly unnoticed, hand up to 20 mm off | Compare the force sensor with the drive's torque. Today that only advises |
| Drive's supply wire cut | Hidden while a falling load feeds the drive: up to 381 ms. On the worst machine the arm was running ahead of its plan before anybody noticed: 244 mm of wrong motion, 310 mm with a weak brake as well | STOPBOARD proposes the rule "the drive reports over 2.5 V more than the board measures". It is not in our board program yet |
| The watching program runs but decides nothing | A planned stop we asked for was ignored until the robot computer's test question got a wrong answer. It comes **once a second**: up to 219 mm too far, and 3 of 16 runs ended before it came. A less lucky moment would be worse | Ask 20 times a second instead. That costs a few bus messages. Not tried yet |

## Healthy work

28 other machines did 14 jobs each, in seven states such as hot, cold, or battery low.

- **392 runs, 0.122 simulated hours, 1 stop.** A person lifted the arm of a hot machine with a low battery, and the board judged it "faster than ordered". On the development machines the one false stop was a person pushing down.
- **Limits:** between 0.2 and 16 % of machines may be stopped at least once in 16 s of such work. This cannot show a rate per hour that is good enough for a robot.
- **People leaning on the arm come close to the limits.** The arm yields by up to 0.10 rad, which is the limit for "off its path".

**We changed the healthy list after the first joined run.** One job asked for more than the drive can do: its current sat at the 60 A limit and the hand fell 42 to 64 mm behind. Stopping it is right, so it is now played but not counted. 14 of 14 machines were stopped.

## Parts that worked alone but hurt each other

Each became a small test before or with its fix.

| Clash | Effect | Now |
|---|---|---|
| Branch cut against braking joints | Two healthy joints sent braking current back through the open switch's own diode. The board read "switch stuck" and dropped the **main contactor**: the whole robot lost its supply. With a dead clamp the branch rose to 46.4 V | Only current *out of* the battery counts. Contactor stays, 38.7 V |
| Branch cut against healthy joints | They were braked only when their voltage had sagged, 7 to 16 ms later | Braked at the cut. 10 mm beyond a planned stop instead of 14 |
| First question against the drive's start | Asked at time zero the drive answered "0". The turn count was one off for some start angles and the brake opened on an unwatched joint | First question after 2 ms |
| Drive dies just after the brake opened | Braked, but nobody was told, and a late pulse could have opened the brake again | Reported, stays braked |
| Motor solver against a dead branch | Runs with a falling joint ended in an error, without a result | Cured in our own copy |

**Still open:** the brake that does not grip, above. Also, a loaded joint still gets its branch cut after nearly every reset, because the board cannot tell falling from pushing. That takes the branch's healthy joints down too.

## Which layers earn their place

We took one protection away at a time and repeated 22 faults on 3 machines, 66 runs for each row ([table](../../../independent/commercial/joint/cases/results/layers-selection.md)). **Turned bad** means: fine with everything in place, but without this part the arm was not stopped, nobody noticed, or the wrong motion passed 25 mm. With everything in place 5 of 66 runs are bad already.

| Taken away | Turned bad | What it was needed for |
|---|---:|---|
| Both boards | 44 | The drive notices many faults and lets go, but then nobody closes the brake |
| Drive's current and voltage checks | 8 | Slipped or frozen angle sensor, wrong voltage |
| Health wire | 7 | Frozen program, silent robot computer: noticed later |
| Permission that runs out | 3 | Late orders, silent robot computer |
| Motion rules of the board | 1 | Wrong orders that the drive obeys perfectly |
| Clamp | 0 | The hand moves at most 11 mm further, but the branch reaches 48 V instead of 41 V. The drive stops itself at 47.8 V |
| Drive's own watchdog | 0 | See the next table |
| Reset lead | 0 | See the next table |
| Stop wire | 0 | See the next table |
| Supply cut | 0 | See the next table |

- **The boards matter most.** "Taken away" includes the health wire and the timer chips; only an ordered stop then closes the brake. Our repairs inside the drive do not help a loaded arm without them: with both taken away 42 runs turned bad, with only the boards away 44. A drive that lets go drops the arm. Only the brake holds it.
- **The drive's checks come next.** They often act within a millisecond, before the arm has moved far.

Four parts changed no outcome, because another part always acted first. So we broke that other part too (one machine, one moment, [details](../../../independent/commercial/joint/cases/results/backups.md)):

| Part | Already broken | Motor lets go, with it | Without it |
|---|---|---:|---:|
| Supply cut | Weak wrong voltage, output stage ignores off, reset lead broken | 30 ms | **never** |
| Reset lead | Weak wrong voltage, output stage ignores off | 3.8 ms | 30 ms |
| Stop wire | Planned stop, reset lead broken | 45 ms | 134 ms |
| Drive's own watchdog | Program frozen, health wire stuck healthy | 0.2 ms | 20 ms |

- **The supply cut is the last resort, and nothing replaces it.** Without it the motor pushes against the closed brake for ever, with about 27 A of torque-making current. That needs three things broken at once.
- **Letting go sooner is not always shorter.** In the reset row the wrong voltage happened to lift the arm. Letting go early let the arm fall further before the brake gripped: 87 mm against 29 mm.
- **The drive's own watchdog can hurt.** With the health wire stuck at "healthy", the watchdog lets go after 0.2 ms, but the board learns of it only from the silent bus, after 9 ms. The arm falls 128 mm. Without the watchdog the frozen drive happened to hold back the arm, and it moved 59 mm. One moment, so not a reason to remove it. It is a reason to test the health wire at every start.
- **A hard fault can hide a layer.** With full wrong voltage and an output stage that ignores "off", the current pulled the drive's own supply under 5 V within 1 ms and the drive died by itself. A real drive may not be so kind.

## Does the fast version tell the truth?

The same 13 faults, moments and fault values on 3 machines at both levels, plus 14 healthy runs ([all rows](../../../independent/commercial/joint/cases/results/levels-confirmation.md)):

| Compared | Result |
|---|---|
| Same outcome | 39 of 39 fault runs |
| Same part acted first | 29 of 39 |
| Hand movement differs by | 0.6 mm in the middle, 21 mm at most |
| Healthy runs stopped | 0 at both |

- **Six of the ten differences are a tie.** A frozen program or a silent robot computer is seen by two parts within 0.2 ms of each other, and either may win.
- **Trust the fast version least for "current limit lost, wild orders".** It has the biggest gap, 76 against 96 mm. The current is far outside its normal range there, and small differences decide which rule acts first.
- **The drive alone, one planted fault for each of our repairs:** 28 runs of 11 faults, half at each level, gave the same digits before and after the boards were corrected ([rows](../../../independent/commercial/joint/image/results/levels.json)). Outside our limits: a weak wrong voltage during lowering, noticed after 0.75 ms at level 0 and 4.75 ms at level 1, and a lost current limit, where a different rule acts first.
- **Both levels share our motor, gear and friction model.** Their agreement says nothing about whether that model is right.
- The healthy runs at level 0 add up to 15 simulated seconds. That is a check that nothing is broken, not a false-stop rate.

## Three joints on one branch

Three copies lowered together, and one froze. One moment at top speed, nominal machines ([all moments](../../../independent/commercial/joint/results/leg.json)):

| Board | Frozen joint beyond a planned stop | Healthy joints beyond | Highest voltage with a dead clamp | Main contactor |
|---|---:|---:|---:|---|
| First version | 39 mm | 14 mm | 46.4 V | dropped |
| Corrected | 39 mm | 10 mm | 38.7 V | stays |

With a dead clamp **and** a battery that takes nothing back, the branch reached 46.8 V. We set the drive to stop itself at 47.8 V, so only 1 V was left.

This tests the shared supply and board. It is not yet a leg: the three arms do not push on each other.

## A prediction, locked before anything is bought

For the joint in [PARTS](../../../independent/commercial/joint/outside/PARTS.md): ODrive M8325s motor, REV 15:1 gear kit, mayr size 80 brake, moteus x1 drive. The range is the middle 90 % of 40 simulated machines.

| Reading | Low | Middle | High |
|---|---:|---:|---:|
| Current while holding 0.3 rad above level, A | 10.8 | 11.7 | 12.9 |
| Furthest behind the plan, 1 rad in 0.4 s, mm | 2.6 | 7.4 | 12.7 |
| Planned stop at top speed, hand moves, mm | 58 | 65 | 71 |
| Program frozen: brake coil off after, ms | 0.15 | 0.20 | 0.25 |
| Program frozen: brake grips after, ms | 25 | 28 | 32 |
| Program frozen: hand moves, mm | 81 | 98 | 114 |
| Robot computer silent: drive lets go after, ms | 18.5 | 18.5 | 18.5 |
| Robot computer silent: hand moves, mm | 115 | 131 | 148 |
| Highest voltage, supply takes nothing back, V | 40.4 | 40.8 | 41.1 |

Made 2026-12-22 20:48:20 UTC, checksum `175229a7ca4c…`, with the hash of every input: [the file](../../../independent/commercial/joint/predictions/first-heavy-joint.json). **The checksum shows that the file was not changed. It does not prove when it was made.** Commit it before ordering. One input file, `play.py`, has gained a function since. Three of the 40 machines were run again on 2026-12-23 and gave the same digits. Friction, play, stiffness and brake pull are estimates, so measure those first and make a second prediction under a new name.

## Run it

From the repository root:

    independent/commercial/bin/light python3 -B -m independent.commercial.joint.run smoke      # about 10 s
    python3 -B -m independent.commercial.joint.run all                                         # everything, over an hour
    python3 -B -m independent.commercial.joint.cases.report --drive my.module:my_drive         # another controller, same lists

**To plug in Revision E's controller,** write one class with the methods of `Drive` in [`parts.py`](../../../independent/commercial/joint/parts.py). No fault, job or score names a drive. How the parts fit together: [SPEC](../../../independent/commercial/joint/SPEC.md).

## What this does not show

- **Real hardware behaviour.** Gear friction, play, stiffness, rotor inertia, battery and cable values are estimates.
- **A safe false-stop rate.** 0.122 simulated hours is minutes, not the many hours a robot needs.
- **Faults outside our list, or at other moments.** Fault sizes are our choices. Pairs strike together, except the seven that strike during a planned stop.
- **What happens after an arm falls.** There are no end stops, so those distances have no meaning beyond "it fell".
- **How a swinging arm calms down.** After the brake grips, the simulated arm rings on its gear for longer than a real gear probably would.
- **The start test, the 24 V and 12 V rails, and the drive's own short-circuit trip.** They are not in the model.
- **A fair comparison with other controllers.** Only the moteus drive has run through the lists.
