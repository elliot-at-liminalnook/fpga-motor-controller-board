# Lesson 15. Finding faults: thresholds, false stops and what 0 of 16 really proves

**No failures in 16 tries still allows a true failure rate of 17 %.** A few clean runs show that a rule can work, not how often it fails.

Afterwards you can:

- turn a limit into millimetres and newtons at the hand;
- say what a clean test proves;
- spot tests that look like many but count as few.

Nothing here was measured. "Simulated" means our simulation.

## Words you need

- **Drive:** the board that feeds the motor. Ours is a moteus, a bought open-source drive.
- **Order:** the angle and speed the robot's computer sends the drive.
- **Stop board:** our paper design for a separate board. It watches the joint and can close its brake.
- **Radian** (rad): an angle of about 57°. Angle in radians times arm length gives the distance the hand moves.
- **Torque** (N·m): turning force, which is force times distance from the joint.

## A limit makes two kinds of mistake

A **threshold**, or limit, is the reading at which a rule acts.

- **Missed fault:** something is broken, but the reading stays under the limit.
- **False stop:** nothing is broken, but the reading passes the limit.

A tighter limit misses less but stops more healthy work.

Three rules of the stop board [1]:

| Reading | Limit | Largest healthy, simulated | Share of limit |
|---|---:|---:|---:|
| Joint off its ordered path | 0.10 rad | 0.057 rad | 57 % |
| Joint faster than ordered | 1.5 rad/s | 0.90 rad/s | 60 % |
| Motor and joint angle apart | 0.065 rad | 0.042 rad | 65 % |

**These are 40 simulated machines with two short jobs each, and nobody pushed on the arm.**

**moteus has similar checks, but they are off as delivered.** `servo.fault_position_error` and `servo.fault_velocity_error` start as `nan` ("not a number"), which means no check. They count in revolutions, not radians [2].

## Worked sum: what does 0.10 rad mean?

The hand is 0.4 m from the joint. We set the drive to act like a spring: it pushes back with 400 N·m for each radian of error [3].

**1. How far off can the hand be before this rule acts?**

0.10 rad × 0.4 m = 0.040 m = **40 mm**

**2. Which slow push causes a false stop, if only the drive gives way?**

- Torque: 400 N·m/rad × 0.10 rad = 40 N·m
- Force at the hand: 40 N·m ÷ 0.4 m = **100 N**

**3. The gear gives way too.** The board reads the angle after the gear, so it sees the gear's twist as well. In our model the gear twists 1 rad for 1,614 N·m and has 0.010 rad of play (free movement between the teeth) [3]. Push down on a level arm:

- Already used by the 17.3 N·m load: 17.3 ÷ 1,614 = 0.011 rad of twist, plus half the play, 0.005 rad. That leaves 0.084 rad.
- Each further N·m adds 1/400 + 1/1,614 = 0.00312 rad.
- Torque: 0.084 ÷ 0.00312 = 27 N·m. Force: 27 ÷ 0.4 = **about 67 N**

**4. And a soft gear?** The softest gear our model can draw has half that stiffness and 0.030 rad of play. The same sum gives 17 N·m, or **about 43 N**. Gear friction is left out. It helps a little.

**The simulation agrees with this.** Pushes of up to 50 N did trip the rule in our small model [4].

**A sudden push is worse, but not by much here.** A spring without damping (a force that resists speed) swings to twice its resting distance. Our drive settings add strong damping, 0.7 of the amount that just prevents any swing past [3]. By hand, with a stiff gear, the overshoot is then about 5 %, not 100 %.

**So this limit is too wide and too tight at once.** It hides 40 mm of error, yet a leaning person can trip it.

## Waiting for a second reading

**Asking for two bad readings in a row removes single glitches and costs time.** Suppose 1 reading in 10,000 is bad (an invented rate). At 500 readings a second:

- Acting on one: 10,000 ÷ 500 = a false stop every 20 s.
- Acting on two: 10,000 × 10,000 ÷ 500 = 200,000 s, or one in 56 hours.
- Cost: one more reading, 2 ms. At 6 rad/s, about the simulated top speed [5], the hand moves 6 × 0.4 × 0.002 = 0.0048 m = 4.8 mm.

**This works only if bad readings come singly.** A loose plug gives bursts. We found no published rate of bad angle readings for robot joints [6], so log yours, with burst lengths.

## What 0 of 16 proves

A frozen drive program was stopped on 16 of 16 simulated machines [5]. That is 0 failures in 16.

**Ask backwards: how bad could the rule be and still pass?** Say it fails on a share p of all such machines. Then all 16 pass with chance (1 − p)¹⁶.

- p = 10 %: 0.9¹⁶ = 0.19. It passes almost one time in five.
- p = 17 %: 0.83¹⁶ = 0.05. It passes one time in twenty.

So 17 % is the **95 % upper limit**: a worse rule would pass less than 5 % of the time. It is not our best guess.

**Shortcut, the rule of three:** with no failures in n tries, the limit is about 3 ÷ n. It is meant for n above 30 [7]. The table uses the exact sum.

| Clean tries | Failure rate can still be |
|---:|---:|
| 16 | 17 % |
| 28 | 10 % |
| 299 | 1 % |

**For false stops, count hours.** One planned way to stop a drive is a **reset lead**, a wire from the stop board that restarts the drive's processor. A false stop then drops torque for nothing. Our risk model says the lead pays off only below 0.632 false stops per supply branch in 500 hours. Under other assumptions the mark runs from 0.6 to 2.0 [8]. A **supply branch** is one power cable, here feeding four joints:

- 4 × 500 h = 2,000 joint-hours
- 0.632 ÷ 2,000 h = 0.000316 per hour
- 3 ÷ 0.000316 per hour = **about 9,500 clean joint-hours**

That is 24 joints for 395 hours each [6]. The joint simulation has 0.122 hours of healthy runs, more than half of it waiting [5].

**One clean batch can mislead.** Three scorings of our board, each on 28 healthy machines, stopped 0, 1 and 4 [4].

## The common mistake: counting the same thing twice

**Only independent tries count:** one result must tell you nothing about the next.

- **28 machines did 9 jobs each with nobody pushing: 252 runs, no false stop [5].** 3 ÷ 252 would promise 1.2 %. But a badly set machine can be bad in all its jobs. For the share of bad machines, n is 28 and the limit is 10 %.
- **The same 28 did 5 jobs each with a push, and one machine was stopped [5].** The rule of three no longer applies. The exact limit is 16 %.
- **8,000 simulated arms shared 200 ways of moving [6].** The careful n is 200: 3 ÷ 200 = 1.5 %.
- **Tuning and testing on the same machines** flatters the rule. Choose the limit on one set, then score once on another.

**A count covers only what was played.** Our machines use our estimates of friction, play and stiffness. More runs cannot check those.

**Some faults need thought, not runs.** Slowly drifting orders went unnoticed on 16 of 16 machines [5]. The board compares the joint with its order, and the joint obeys. No limit on that comparison can help. Fixed limits for angle and speed, stored in the board, might. We have not tried them.

## Three questions

**1. The health wire carries a signal that the drive toggles while its program runs. In 30 bench tests with no load you unplug it, and the brake closes every time. What may you claim?**

With 95 % confidence, the failure rate is below 3 ÷ 30 = 10 %. That holds for that joint in those conditions. It says nothing about other joints, or about holding a load.

**2. Someone halves the off-path limit to 0.05 rad. What happens?**

The hidden error falls to 20 mm. But healthy machines reached 0.057 rad with nobody pushing, so some healthy arms would stop.

**3. One joint runs 100 hours without a false stop. Does it meet the 0.632 mark?**

Not shown. The limit is 3 ÷ 100 h = 0.03 per hour. Over 2,000 joint-hours that allows 60 false stops.

## Read next

1. [False stops](../../topics/FALSESTOP.md): a limit that stopped most healthy arms, and test stages for a new one.
2. [Extra stop rules](../../topics/WATCHMORE.md): what each rule found, missed and cost.

## Sources

Read 2026-12-23. Sums are ours.

| # | Source | Type |
|---|---|---|
| 1 | [PARTS](../../../../independent/commercial/joint/outside/PARTS.md), "Limits of the watching board", larger column | Our simulation |
| 2 | [moteus configuration](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/docs/reference/configuration.md); code, `fw/bldc_servo_structs.h:574-575` | Maker's specification, code reading |
| 3 | [data.py](../../../../independent/commercial/joint/outside/data.py), `KP`, `G`, `K_GEAR`, `PLAY`, `hand_m`, and `kd` for the damping | Model inputs, partly estimates |
| 4 | [WATCHMORE](../../topics/WATCHMORE.md), "Healthy work and false stops" | Our simulation |
| 5 | [VIRTUALJOINT](../../topics/VIRTUALJOINT.md), top speed table, "Healthy work", and the table of unnoticed faults | Our simulation |
| 6 | [FALSESTOP](../../topics/FALSESTOP.md) | Our simulation, calculation |
| 7 | [Eypasch and others, BMJ 1995](https://pmc.ncbi.nlm.nih.gov/articles/PMC2550668) | Published method |
| 8 | [FAULTTREE](../../topics/FAULTTREE.md), opening; most inputs are our judgment | Estimate |

Our 17 % is one-sided. By the two-sided exact method ([NIST 7.2.4.1](https://www.itl.nist.gov/div898/handbook/prc/section2/prc241.htm)) we get 21 %.

Checked by a second reader, 2026-12-23. Every sum was redone by hand and compared with its source; no code was run. Corrected: the 392 healthy runs were not clean (one machine was stopped), so the example now uses the 252 clean runs and gives 16 % for the pushed ones; the push sum left out the gear's twist and play, which explain the simulated stops at 50 N better than a sudden push, because our drive settings are well damped. Added: a word list, the units of the moteus checks, and the range around the 0.632 mark.
