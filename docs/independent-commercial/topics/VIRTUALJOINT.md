# One complete virtual joint: most sudden faults end in a stop, but wrong orders and a slipped sensor can pass every guard

We joined every protection we had designed into one simulated joint and played one list of faults on 16 fresh machines.

<!-- points -->
- **When nobody asked for a stop, the joint stopped itself in 771 of 992 runs.** In 699 of those the wrong motion stayed within 25 mm. 103 runs went unnoticed, 2 were noticed but not stopped, and 116 had no visible effect.
- **At top speed downwards the stops are much longer.** 20 of these faults were also struck at that moment. 295 of 320 runs stopped, but only 44 within 25 mm. At random moments the same faults gave 249.
- **When a part of the stop system or a joint sensor was broken and a planned stop was ordered, 444 of 464 stops still worked.** We ordered those stops, so they do not show that anybody noticed the fault. The broken part itself was noticed in only 285.
- **When nothing is left that could hold the arm, it falls:** 94 of 96 such runs were not stopped or not even noticed.
<!-- /points -->
- **Two single faults pass every layer on every machine.** Orders that drift away slowly are obeyed perfectly. And if the joint angle sensor slips by about one motor turn while the power is off, the arm stands up to 19 cm beside where everybody thinks it is.
- **Something must close the brake when the drive lets go,** but it can be very simple. With both boards gone, 106 of 154 runs turned bad. With a plain relay on the health wire in their place, 1 did. Our boards are not yet shown to be worth much more than that relay.
- **Healthy work was stopped on 1 of 28 machines,** and once more on another set of 8. That is far too little work to promise a low rate.

Everything here is **our simulation** around the maker's drive program. Nothing was built or measured. Runs from 2026-12-22 and 2026-12-23. Two reviewers checked this page on 2026-12-23. What they found is corrected here and listed [below](#what-the-reviewers-changed).

## Words

- **Level 1:** the maker's control source with our repairs, compiled for this computer and executed. Fast. **Level 0:** the compiled firmware image with the same repairs, executed on a model of the drive's processor. Slow.
- **Stop board:** our two paper boards. One watches and closes the brake or resets the drive. The other cuts the supply of a **branch**, the cable that feeds a few drives.
- **Health wire:** the drive toggles it while its control loop runs. **Stop wire:** the drive lets go when it opens.
- **Permission:** a time limit sent with every order. The drive lets go 20 ms after the last one.
- **Planned stop:** the board closes the brake while the healthy drive slows the arm, then lets the drive go.
- **Clamp:** a resistor that burns braking energy when the battery cannot take it.

## What runs together

| Part | What it is |
|---|---|
| Drive | Maker's code with our repairs, **executed** at both levels. At level 1 the 200 µs guard timer and the reset lead are our model |
| Motor, 15:1 gear with friction and play, load, brake, supply with braking neighbours, sensors | **Our model.** Makers' numbers where published, else estimates ([PARTS](../../../independent/commercial/joint/outside/PARTS.md)) |
| Watching rules | The programs of two earlier studies, unchanged, plus the timer chips, which are our model |

One clock steps everything every 50 µs. The board, the drive and the robot computer see only what their wires and sensors would show, with one gift: the board knows the neighbour's current exactly and at once. The load is 17.3 N·m with the hand 0.4 m from the joint.

## Every fault, on fresh machines

One random moment for each machine, the same for every fault. Distances are at the hand, for the runs that stopped: middle / worst.

- **Past the plan:** outside every angle the plan still had to reach. A fault at top speed scores 0 here, because the plan had further to go. So most values are 0, and that flatters us.
- **Beyond a healthy stop:** further than the same machine goes in a planned stop from the same moment, along the path too.
- **Within 25 mm:** counted in *wrong motion*. That is the distance beyond a healthy stop, but only from the moment somebody noticed if the hand was still on its plan until then.

<!-- kinds -->
| Kind of fault | Faults | Runs | Stopped | Of these within 25 mm | Not stopped | Unnoticed, off its path | No effect | Past the plan, mm | Beyond a healthy stop, mm |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Nobody asked for a stop, all** | 62 | 992 | 771 | 699 | 2 | 103 | 116 | 0.0 / 90 | 8.3 / 312 |
| Motor angle sensor | 4 | 64 | 43 | 36 | 0 | 2 | 19 | 0.0 / 57 | 14 / 93 |
| Current sensor | 5 | 80 | 25 | 22 | 0 | 47 | 8 | 0.0 / 14 | 8.1 / 62 |
| Wrong voltage | 4 | 64 | 62 | 56 | 0 | 0 | 2 | 0.0 / 65 | 11 / 121 |
| Drive program | 7 | 112 | 112 | 98 | 0 | 0 | 0 | 0.0 / 83 | 7.6 / 144 |
| Messages | 9 | 144 | 91 | 85 | 0 | 28 | 25 | 0.0 / 30 | 14 / 79 |
| Supply | 8 | 128 | 86 | 84 | 0 | 1 | 41 | 0.0 / 45 | 3.7 / 312 |
| Hot winding | 1 | 16 | 0 | 0 | 0 | 0 | 16 | - | - |
| Joint sensor slipped while off | 2 | 32 | 16 | 8 | 0 | 16 | 0 | 6.8 / 90 | 35 / 90 |
| Brake closes or stays closed | 2 | 32 | 25 | 25 | 0 | 6 | 1 | 0.0 / 6.7 | 0.0 / 2.6 |
| Two or three at once | 20 | 320 | 311 | 285 | 2 | 3 | 4 | 0.0 / 79 | 8.5 / 310 |
| **A planned stop was ordered, all** | 29 | 464 | 444 | 434 | 20 | 0 | 0 | 0.0 / 29 | 0.0 / 219 |
| During a planned stop | 7 | 112 | 112 | 112 | 0 | 0 | 0 | 0.4 / 10 | 0.2 / 7.1 |
| Stop parts | 16 | 256 | 236 | 226 | 20 | 0 | 0 | 0.0 / 29 | 0.0 / 219 |
| Joint sensors | 6 | 96 | 96 | 96 | 0 | 0 | 0 | 0.0 / 17 | 0.0 / 14 |
| **Nothing left to hold the arm** | 6 | 96 | 2 | - | 86 | 8 | 0 | arm falls | arm falls |
<!-- /kinds -->

**The largest distance under "Supply" is not a wild swing.** The battery was lost, the falling load powered the drive, and the arm finished its planned move before anybody noticed.

**One fault for each machine is little evidence.** Even 16 good machines out of 16 still allow 17 % bad ones (exact limit, 95 %).

One of these faults, a wrong voltage that the program itself believes, cannot be planted in the repaired program. It ran on an older library without our voltage rule, permission and wires. Its 16 runs are counted under "Wrong voltage".

Every fault with who noticed it and when: [all faults](../../../independent/commercial/joint/cases/results/level1-confirmation.md), [the one on the older library](../../../independent/commercial/joint/cases/results/believed-confirmation.md).

## The worst moment is worse

A random moment rarely hits the worst one. So we also struck the same 16 machines at **top speed downwards**, about 6 rad/s, with 24 of the faults. These are the ten that went furthest ([all](../../../independent/commercial/joint/cases/results/fastest-confirmation.md)):

<!-- fastest -->
| Fault | Random moment: stopped | Beyond a healthy stop, mm | Top speed downwards: stopped | Beyond a healthy stop, mm |
|---|---:|---:|---:|---:|
| frozen, brake minus switch stuck on | 16 of 16 | 62 / 165 | 16 of 16 | 258 / 324 |
| current limit lost and wild orders | 16 of 16 | 61 / 144 | 16 of 16 | 100 / 240 |
| wrong orders, heard by all | 11 of 16 | 25 / 79 | 12 of 16 | 36 / 134 |
| robot computer silent | 16 of 16 | 14 / 62 | 16 of 16 | 82 / 99 |
| orders late | 11 of 16 | 14 / 62 | 11 of 16 | 83 / 98 |
| drive supply wire cut | 14 of 16 | 14 / 244 | 16 of 16 | 58 / 80 |
| brake minus switch stuck on | 16 of 16 | 16 / 102 | 16 of 16 | 62 / 73 |
| drive main loop stuck | 16 of 16 | 7.7 / 38 | 16 of 16 | 52 / 63 |
| program frozen at full voltage | 16 of 16 | 8.4 / 18 | 16 of 16 | 39 / 60 |
| motor angle sensor frozen | 14 of 16 | 20 / 53 | 16 of 16 | 41 / 58 |
<!-- /fastest -->

Plan padding, end stops and distances to people with the right-hand column, not with the middle one.

## The faults to worry about

**A gear that slips or a coupling that breaks drops the arm,** whatever anybody notices. The brake sits on the motor side and then holds nothing. A second brake on the arm's side is being studied in [HOLDARM](HOLDARM.md). The other bad group is faults that nobody noticed:

<!-- missed -->
| Fault that nobody noticed | Machines, of 16 | Hand off its path, middle / worst, mm |
|---|---:|---:|
| joint angle sensor slipped by one motor turn while off | 16 | 173 / 187 |
| one order repeated for ever | 5 | 37 / 182 |
| orders drift away | 16 | 104 / 169 |
| brake never opened | 6 | 19 / 47 |
| wrong orders, heard by all | 5 | 28 / 39 |
| orders late | 2 | 17 / 27 |
| one current sensor drifts | 13 | 2.7 / 20 |
| one current sensor dead | 13 | 9.6 / 16 |
| current sensors read too little | 14 | 9.2 / 15 |
| one current sensor stuck | 7 | 11 / 14 |
| motor angle sensor slipped | 2 | 7.7 / 11 |
| drive supply wire cut | 1 | 4.4 / 4.4 |
| drive supply wire cut, brake weak | 1 | 4.4 / 4.4 |
| motor angle frozen, one current sensor dead | 2 | 2.7 / 3.1 |
<!-- /missed -->

- **The boards compare the joint with its order.** They cannot judge whether the order makes sense. A repeated old order is a small case of that. Drifting orders are the large one: the hand was still running away when our runs ended, so there is no upper end. What could help, not tried: a counter in every order that the board checks, and limits for angle and speed stored in the board.
- **A joint sensor that slips while the power is off fools everybody.** The robot computer and the board use this one sensor to find which motor turn the drive woke up in. One motor turn is 24° at the joint. A slip near that is taken as true, and from then on both sensors agree. A slip that is no whole motor turn was caught, but only once the brake was already open. What could help, not tried: an end stop or index mark touched at every start, or the last angle stored and compared.
- **A brake that never opened** is noticed only about 0.6 s after the start, when the arm is far behind its plan. In slow work it is not noticed at all: the drive simply pushes against the brake. Comparing motor current with movement right after the start should find it. Not tried.
- **Bad current readings** go on unnoticed because the position control hides them. The force sensor sees them, but today it only advises.

## Stops with a broken part

Here the test itself orders the stop 50 ms after the part broke.

<!-- ordered -->
| Broken part, then a planned stop | Stopped, of 16 | Broken part noticed, of 16 | Beyond a healthy stop, middle / worst, mm |
|---|---:|---:|---:|
| brake minus switch stuck on | 16 | 6 | 16 / 102 |
| brake plus switch stuck on | 16 | 16 | 0.0 / 0.0 |
| brake weak | 15 | 3 | 0.4 / 9.8 |
| health wire broken | 16 | 16 | 0.0 / 1.2 |
| health wire stuck healthy | 16 | 16 | 0.0 / 0.0 |
| stop wire broken | 16 | 16 | 0.0 / 14 |
| stop wire stuck at run | 16 | 16 | 0.0 / 0.0 |
| reset lead broken | 16 | 0 | 0.0 / 0.0 |
| watcher dead | 16 | 16 | 0.0 / 14 |
| watcher program frozen | 16 | 16 | 0.0 / 1.2 |
| watcher decides nothing | 13 | 13 | 24 / 219 |
| watcher limits far too large | 16 | 0 | 0.0 / 0.0 |
| stop board loses power | 16 | 16 | 0.0 / 14 |
| branch switch stuck closed | 16 | 1 | 0.0 / 0.0 |
| stop board stuck at run | 0 | 0 | - |
| output stage ignores off | 16 | 0 | 0.0 / 0.0 |
| joint angle sensor frozen | 16 | 6 | 0.0 / 0.0 |
| joint angle sensor dead | 16 | 16 | 0.0 / 1.2 |
| joint angle sensor slipped | 16 | 16 | 0.0 / 14 |
| joint angle sensor noisy | 16 | 15 | 0.0 / 14 |
| joint force sensor frozen | 16 | 0 | 0.0 / 0.0 |
| joint force sensor dead | 16 | 0 | 0.0 / 0.0 |
<!-- /ordered -->

- **Several dead parts stay silent until they are needed:** the reset lead, the output stage, the branch switch, the force sensor. A test at every start has to find them. [STOPBOARD](STOPBOARD.md) describes one. It is not simulated here.
- **A brake switch that stays on** still lets a planned stop succeed, but the brake then needs about 100 ms instead of 28. Together with a frozen program the arm falls much further, see the top speed table.
- **Stop board stuck at "run":** the drive goes on holding the arm and following its plan. The arm does not fall, but **the ordered stop is simply ignored**.
- **The watching program runs but decides nothing:** only the robot computer's test question finds it, and that comes once a second. Asking 20 times a second would cost a few bus messages. Not tried.
- **Brake does not grip** is counted with "nothing left to hold the arm", but the healthy drive was holding it, and **our own board told it to let go**. A careful handover is being tested in [HOLDARM](HOLDARM.md).

## Healthy work

28 other machines did 14 jobs each, in seven states such as hot, cold, or battery low: 392 runs, 0.122 simulated hours. More than half of that is waiting before the first move, so only the real work is counted here:

<!-- healthy -->
| Work | Runs | Seconds of real work | Machines stopped | At most, exact 95 % limit |
|---|---:|---:|---:|---:|
| Free motion and holding | 252 | 122 | 0 of 28 | 10 % |
| Somebody or something pushes | 140 | 78 | 1 of 28 | 16 % |
<!-- /healthy -->

- **The one stop:** a person lifted the arm of a hot machine with a low battery, and the board judged it "faster than ordered". On the development machines the one false stop was a person pushing down. A third came up in the layer comparison: hard work while the neighbours brake, nobody pushing. A reviewer's own runs gave 1 of 20 for that job in the hot, low-battery state.
- **We tuned the motion limits without anybody pushing.** The arm yields by up to 0.10 rad when somebody leans on it, and 0.10 rad is the limit for "off its path". Better rules are the subject of a running study (`studies/watchmore`).
- **A drive at its current limit was once stopped for nothing.** The maker's program reports code 99 while it goes on working at its limit. Our board took any code for a fault. With the limit set low enough to be touched, the board threw a healthy arm down by 382 mm at level 0, and level 1 hid the code. Now the board ignores such codes, and both levels finish the job, 36 mm behind the plan at most ([rows](../../../independent/commercial/joint/image/results/limit.json)). **The real board needs the same list of codes.**
- **We changed the healthy list after the first joined run.** One job asked for more than the drive can do. Stopping it is right, so it is played but not counted. 14 of 14 machines were stopped.
- **Neighbours were quiet,** a constant 12 W, except in the two states made for them.

## Which layers earn their place

We took one protection away at a time and repeated 22 faults. **Turned bad** means: fine with everything in place, but without this part the arm was not stopped, nobody noticed, or the wrong motion passed 25 mm.

<!-- layers -->
| Taken away | 7 moving machines: runs that turned bad, on how many machines | 3 machines, two of them at rest |
|---|---:|---:|
| Nothing | bad already: 13 of 154 | bad already: 5 of 66 |
| Drive's current and voltage checks | 21 of 154, on 7 | 8 of 66, on 3 |
| Drive's own watchdog | - | 0 of 66, on 0 |
| Permission that runs out | 9 of 154, on 5 | 3 of 66, on 2 |
| Health wire | 12 of 154, on 5 | 7 of 66, on 3 |
| Motion rules of the board | 1 of 154, on 1 | 1 of 66, on 1 |
| Reset lead | - | 0 of 66, on 0 |
| Stop wire | - | 0 of 66, on 0 |
| Supply cut | - | 0 of 66, on 0 |
| Clamp | - | 0 of 66, on 0 |
| Both boards | 106 of 154, on 7 | 44 of 66, on 3 |
| Both boards, but a plain relay on the health wire feeds the brake | 1 of 154, on 1 | 1 of 66, on 1 |
| Everything we added to the drive | - | 11 of 66, on 3 |
| Both boards and everything we added to the drive | - | 42 of 66, on 3 |
<!-- /layers -->

- **Something that closes the brake matters most.** "Both boards" takes away everything that closes the brake after a fault. The drive's own checks still switch it off, and then the arm drops.
- **A plain relay did nearly as well as both boards.** It needs our changes in the drive, because they make the health wire go quiet. What it misses is wrong orders: four of the seven machines no longer noticed them at all. Three of those four were already past 25 mm with the boards, so the table counts only one. The relay also has no answer when the drive ignores "off", and it cannot do a planned stop. Those cases need two broken parts or are hardly in this list.
- **The eighth machine does not count.** Our own motion rules stopped its healthy run ("off its path", hard work while the neighbours brake), so there was nothing to compare with.
- **The right-hand column is the older comparison.** Two of its three machines stood still, so we repeated the rows that matter on moving ones. Today's program draws only moving machines, so it cannot make that column anew.
- **Do not rank the rest closely.** These are seven machines with 22 faults each, not independent runs. Faults that need the lower rows are rare in the list.

Four parts changed no outcome, because another part always acted first. So we broke that other part too (one machine, one moment, [details](../../../independent/commercial/joint/cases/results/backups.md)):

| Part | Already broken | Motor lets go, with it | Without it |
|---|---|---:|---:|
| Supply cut | Weak wrong voltage, output stage ignores off, reset lead broken | 30 ms | **never** |
| Reset lead | Weak wrong voltage, output stage ignores off | 3.8 ms | 30 ms |
| Stop wire | Planned stop, reset lead broken | 45 ms | 134 ms |
| Drive's own watchdog | Program frozen, health wire stuck healthy | 0.2 ms | 20 ms |

- **The supply cut is the last resort, and nothing replaces it.** Without it the motor pushes against the closed brake for ever, with about 27 A. That needs three things broken at once.
- **The drive's own watchdog can hurt.** With the health wire stuck at "healthy", the watchdog lets go silently and the board learns of it only after 9 ms. The arm falls 128 mm, against 59 mm without the watchdog. One moment, so not a reason to remove it. It is a reason to test the health wire at every start.
- **The clamp** changed no outcome, but without it the branch reaches 48 V instead of 41 V. The drive is set to stop itself at 47.8 V.

## Parts that worked alone but hurt each other

Each became a small test before or with its fix.

| Clash | Effect | Now |
|---|---|---|
| Branch cut against braking joints | Healthy joints sent braking current back through the open switch's own diode. The board read "switch stuck" and dropped the **main contactor**: the whole robot lost its supply | Only current *out of* the battery counts. Contactor stays |
| Branch cut against healthy joints | They were braked only when their voltage had sagged, 7 to 16 ms later | Braked at the cut |
| First question against the drive's start | Asked at time zero the drive answered "0". The turn count was one off for some start angles | First question after 2 ms |
| Drive dies just after the brake opened | Braked, but nobody was told | Reported, stays braked |
| Drive at its limit against the board | Healthy arm thrown down | Such codes are no fault |

**Still open:** a loaded joint still gets its branch cut after nearly every reset, because the board cannot tell falling from pushing. That takes the branch's healthy joints down too.

## Does the fast version tell the truth?

The same 13 faults, moments and fault values at both levels, on three machines and on a fourth at top speed downwards, plus 14 healthy runs ([all rows](../../../independent/commercial/joint/cases/results/levels-confirmation.md)):

<!-- levels -->
| Compared | Result |
|---|---|
| Same outcome | 52 of 52 fault runs |
| Same part acted first | 41 of 52 |
| Hand movement differs by | 0.6 mm in the middle, 17 mm at most |
| Healthy runs stopped | 0 and 0 of 14 |
<!-- /levels -->

- **A frozen program** is seen by two parts within 0.2 ms of each other, and either may win.
- **A silent robot computer** is no such tie. The same rule acts at both levels: the permission runs out. At level 0 nobody asks the drive any more, so its error code is never read, and our table can only say "own watchdog, or a code nobody read".
- **"Current limit lost, wild orders" once looked different** because of the limit codes above, not because of small differences in the model.
- **Both levels share our motor, gear and friction model.** Their agreement says nothing about whether that model is right.
- The healthy runs at level 0 add up to 15 simulated seconds. That checks that nothing is broken. It is no false-stop rate.

## Three joints on one branch

Three copies lowered together, and one froze. One moment at top speed, nominal machines ([all moments](../../../independent/commercial/joint/results/leg.json)):

| Board | Frozen joint beyond a planned stop | Healthy joints beyond | Highest voltage with a dead clamp | Main contactor |
|---|---:|---:|---:|---|
| First version | 39 mm | 14 mm | 46.4 V | dropped |
| Corrected | 39 mm | 10 mm | 38.7 V | stays |

With a dead clamp **and** a battery that takes nothing back, the branch reached 46.8 V, only 1 V under the drive's own limit. This tests the shared supply and board. It is not yet a leg: the three arms do not push on each other.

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
| The same, further than the planned stop, mm | 24 | 32 | 44 |
| Robot computer silent: drive lets go after, ms | 18.5 | 18.5 | 18.5 |
| Robot computer silent: hand moves, mm | 115 | 131 | 148 |
| Highest voltage, supply takes nothing back, V | 40.4 | 40.8 | 41.1 |

Made 2026-12-22 20:48:20 UTC, checksum `175229a7ca4c…`: [the file](../../../independent/commercial/joint/predictions/first-heavy-joint.json). **The checksum shows that the file was not changed. It does not prove when it was made.** Commit it before ordering. Some program files have changed since, and the check lists them. So we played three of the 40 machines again with today's programs. [Every digit was the same](../../../independent/commercial/joint/results/prediction-replay.json). Friction, play, stiffness and brake pull are estimates, so measure those first and make a second prediction under a new name.

## Run it

From the repository root:

    independent/commercial/bin/light python3 -B -m independent.commercial.joint.run smoke      # about 10 s
    python3 -B -m independent.commercial.joint.run all                                         # everything, two hours or more
    python3 -B -m independent.commercial.joint.cases.report --drive my.module:my_drive         # another controller, same lists

**To plug in Revision E's controller,** write one class with the methods of `Drive` in [`parts.py`](../../../independent/commercial/joint/parts.py). [SPEC](../../../independent/commercial/joint/SPEC.md) has the rules for a fair contest. Two things still favour moteus: the board's limits were tuned with it, and the layer comparison only knows its settings. One thing could favour a guest: its class is handed the machine's true values, because it builds the motor from them.

## What this does not show

- **Real hardware behaviour.** Gear friction, play, stiffness, rotor inertia, battery and cable values are estimates.
- **A safe false-stop rate.** This is minutes of work, not the many hours a robot needs.
- **Faults outside our list, or at other moments.** The reviewers added nine in one day. There will be others.
- **What happens after an arm falls.** There are no end stops, so those distances have no meaning beyond "it fell".
- **A hot brake.** The maker takes off up to 30 % above 100 °C. Our machines lose 10 % at most. By our test a stop at top speed then takes 29 mm more.
- **How a swinging arm calms down.** After the brake grips, the simulated arm rings on its gear for longer than a real gear probably would.
- **The start test, the 24 V and 12 V rails, and the drive's own short-circuit trip.** They are not in the model.

## What the reviewers changed

- **A cut supply wire still fed the branch.** The board then "noticed" the cut by a clamp that could not have switched on. 6 of 15 notices on this row were false. Corrected, and the energy account that would have shown it is now stored and tested for every run.
- **The old headline mixed two questions.** It counted stops that the test itself had ordered as if the joint had noticed the fault.
- **Nine faults were added,** among them drifting orders, the slipped sensor and the brake switches.
- **"Stop board stuck at run" was listed as a falling arm.** It is an ignored stop order.
- **Drives at their limit were taken for broken ones** by the board, at level 0 only. That is also why one fault seemed to be noticed there within 13 ms.
- **Not changed, with reasons.** The hot brake: new draws would change every machine and the locked prediction, so a test shows the effect instead. Better motion limits, and a careful handover to a weak brake, change the rules themselves and have their own studies.
- **Only the touched faults were run again.** A random sample of the others was replayed and came back digit for digit. No limit was changed after the confirmation machines were opened.
