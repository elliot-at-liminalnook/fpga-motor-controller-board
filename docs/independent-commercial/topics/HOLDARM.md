# A careful handover saves the arm from a dead brake. A broken gear needs a second brake on the arm's side

Our own stop board used to tell a healthy drive to let go although the brake did not hold. We changed the order: the drive now gives up the load slowly and takes it back if the arm sinks. That is only software. It cannot help when a gear slips or a coupling breaks, because then the drive and its brake are both cut off from the arm. For that the arm needs something that holds **after** the gears.

<!-- short -->
- **A brake that does not grip:** the arm fell on 16 of 16 machines with the old board and on 0 of 16 with the careful handover. The hand sank 4 / 26 mm (middle / worst), then the drive had it again.
- **Eight ways to break the holding part, with a second gear and brake on the arm's side:** the arm fell in 1 of 128 runs. With the old board it fell, or ignored the stop, in 99 of 128. By machine: 1 of 16 let the arm fall at least once, so between 0.3 and 26 % of such machines may (exact limits, 95 %).
- **Still open:** a slipping gear while the arm's angle sensor is frozen. Nobody sees the arm sink: 9 of 16 fell even with the second holder.
- **Healthy planned stops:** the handover ended well on 24 of 24 machines. The hand went at most 0.1 mm further. The drive stays on for 286 / 288 ms (middle / worst) instead of 45.
- **Healthy work with the second brake fitted:** 1 of 42 runs were stopped, on 1 of 9 machines, in 47 simulated seconds. That is far too little to promise a low rate.
- **It does not protect a broken drive:** 192 runs had a drive fault planted inside a handover. Eight of the twelve kinds stop the drive's pulses or answers, and there it was off within 9 ms, every time. A lost current limit was caught where it pushed, otherwise the drive let go as planned: off within 117 ms. Three kinds show nothing while the arm stands still. There the drive was off when the handover ended, 211 ms at the latest, or it went on holding an arm whose brake was dead (6 runs).
<!-- /short -->

The one healthy run that was stopped is a person pushing down on a hot machine. The old board without a second brake stops [the same run](../../../independent/commercial/studies/holdarm/results/work-same-run-both-boards.json) too.

**Advice for a heavy arm joint:** build in the handover, add a second gear with its own small brake on the arm's side, and keep padded end stops as the last resort.

Everything here is **our simulation** around the maker's drive program, which was really executed. Nothing was built or measured. The virtual joint was still under review when these runs were made.

## Words

- **Holder:** whatever keeps the arm up when the drive is off. Today that is one brake on the motor side of the gears.
- **Power-off brake:** springs press it shut, and a coil holds it open. No power means braking.
- **Second holder:** a holder on the arm's side of the gears. It still works when a gear slips or a coupling breaks.
- **Planned stop:** the robot asks for a stop, nothing is broken as far as anybody knows.
- **Handover:** passing the load from the drive to the brake.
- **Healthy stop:** the same machine, at the same moment, stopped with nothing broken. Distances here are how much further the hand went than that, at 0.4 m from the joint.

## The handover

The old stop board closed the brake and switched the drive off 45 ms later, whether the brake held or not. The new program, in the board and the robot computer:

1. Close the brake. The drive goes on holding.
2. After 180 ms, once the motor is still and the arm has finished one whole swing on its gear, lower the drive's torque limit to nothing over 100 ms.
3. Watch the arm **after the gears** and the motor angle.
4. The arm stays: the brake has it, the drive lets go.
5. The arm sinks: the drive takes the load back and the board calls for help. If there is a second holder it closes now, and step 2 is tried once more.

**It must not protect a broken drive.** All old rules stay on during the handover. Missing health pulses, missing answers, a reported fault, a dead angle sensor, or an arm that moves the way the drive pushes: any one of these ends the handover at once, and the drive is reset. Only a stop that was ordered gets a handover. For every other stop the program is the old one, and a test compares the two motions number by number.

## What breaks, and what then happens

Sixteen machines never used before, one random moment each. "As old" means that nobody ordered a stop, so the handover plays no part.

A stop board stuck at "run" did not make the arm fall. The arm went on with its work although a stop was ordered. An earlier count of ours listed that among the falls.

<!-- holding -->
| What breaks | Old board: arms that fell | Handover only: fell | Hand moved further than a healthy stop, mm | With the second gear and brake: fell | Hand moved further, mm |
|---|---:|---:|---:|---:|---:|
| Brake does not grip | 16 of 16 | 0 of 16 | 4 / 26 | 0 of 16 | 10 / 26 |
| Brake weak | 0 of 16 | 0 of 16 | 0 / 18 | 0 of 16 | 0 / 18 |
| Gear slips | 16 of 16 | as old | - | 1 of 16 | 30 / 57 |
| Coupling broken | 16 of 16 | as old | - | 0 of 16 | 44 / 79 |
| Stop board stuck at run | 0 of 16 (16 went on working) | 0 of 16 | 6 / 51 | 0 of 16 | 0 / 14 |
| Frozen, stop board stuck at run | 16 of 16 | as old | - | 0 of 16 | 12 / 32 |
| Frozen, brake does not grip | 16 of 16 | as old | - | 0 of 16 | 9 / 17 |
| Gear slips, joint angle sensor frozen | 16 of 16 | as old | - | 9 of 16 | 7 / 23 |
| Drive supply wire cut, brake weak | 3 of 16 | as old | - | 0 of 16 | 8 / 23 |
| Second holder does not close | - | - | - | 0 of 16 | 0 / 0 |
| Second holder closes by itself | - | - | - | 0 of 16 | 0 / 11 |
| Board and robot computer cannot talk | - | 0 of 16 | 0 / 0 | 0 of 16 | 0 / 0 |
| Robot computer's permission stuck | - | - | - | 0 of 16 | 0 / 0 |
| Coupling broken, second holder does not close | - | - | - | 16 of 16 | - |
| Brake and second holder do not close | - | - | - | 0 of 16 | 50 / 60 |
<!-- /holding -->

"Fell" means further than 100 mm beyond a healthy stop, or not at rest at the end. "Went on working" means that a stop was ordered and nothing happened. Distances are middle / worst, over the arms that were held.

## A drive that breaks during the handover

Twelve kinds of drive fault, planted while the board waits, while the torque goes down, and while the drive keeps an arm whose brake is dead. With the old board the drive was already off at all three moments. **So this is the price of the handover: a drive that breaks after an ordered stop can stay on for up to about a quarter of a second longer**, if its fault shows nothing. With a good brake the hand did not suffer.

<!-- inside -->
| Drive fault inside a handover | Good brake: arm fell | Drive off after, ms: middle / worst | Hand further, mm: worst | Brake dead, drive keeps the arm: drive off after, ms, both arrangements | Fell, handover only | Fell, with the second gear and brake |
|---|---:|---:|---:|---:|---:|---:|
| Drive program frozen | 0 of 8 | 0 / 0 | 0 | 0 / 0 | 4 of 4 | 0 of 4 |
| Program frozen at full voltage | 0 of 8 | 0 / 0 | 0 | 0 / 0 | 4 of 4 | 0 of 4 |
| Strong wrong voltage | 0 of 8 | 0 / 0 | 0 | 0 / 0 | 4 of 4 | 0 of 4 |
| Weak wrong voltage | 0 of 8 | 0 / 2 | 0 | 1 / 1 | 4 of 4 | 0 of 4 |
| Motor angle sensor frozen | 0 of 8 | 115 / 193 | 0 | 76 / 111, 2 stay on | 2 of 4 | 0 of 4 |
| Motor angle sensor slipped | 0 of 8 | 30 / 193 | 0 | 1 / 116, 1 stay on | 3 of 4 | 0 of 4 |
| Current limit lost and wild orders | 0 of 8 | 40 / 58 | 5 | 16 / 117 | 4 of 4 | 0 of 4 |
| One current sensor stuck near its end | 0 of 8 | 0 / 0 | 0 | 0 / 0 | 4 of 4 | 0 of 4 |
| Current sensors read too little | 0 of 8 | 57 / 190 | 0 | 12 / 211, 3 stay on | 1 of 4 | 0 of 4 |
| Drive main loop stuck | 0 of 8 | 8 / 9 | 0 | 8 / 8 | 4 of 4 | 0 of 4 |
| Drive answers nothing | 0 of 8 | 8 / 9 | 0 | 8 / 8 | 4 of 4 | 0 of 4 |
| Robot computer silent | 0 of 8 | 8 / 9 | 0 | 8 / 9 | 4 of 4 | 0 of 4 |
<!-- /inside -->

## Ways to hold the arm after the gears

The same broken coupling and the same slipping gear on 300 machines, in a small model of the arm alone. "Middle" is the middle machine, and "held within 100 mm" is our line between a bad jolt and a fall. The brake must catch an arm that is already falling, so **speed matters more than torque**: a strong but slow brake on the joint itself lets the hand drop further than a small fast one behind a gear.

<!-- ways -->
| After the gears | Mass, kg | Published price | Torque at the joint, N·m | Grips after, ms | Coupling breaks: hand drops, mm, middle / 9 in 10 / worst | Held within 100 mm, coupling breaks | Held within 100 mm, gear slips | Peak on the holder, N·m |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Nothing after the gears | 0.0 | 0 | - | - | never stops | 0 of 300 | 20 of 300 | 0 |
| Brake on the joint, mayr Classic 120 | 2.7 | ask | 30 | 97 to 127 | 406 / 526 / 663 | 12 of 300 | 52 of 300 | 51 |
| Brake on the joint, Kendrion BFK458-12 | 3.5 | ask | 32 | 53 to 64 | 171 / 224 / 381 | 56 of 300 | 189 of 300 | 41 |
| Brake on the joint, ATO 30 N.m | 1.8 | $150 | 30 | 60 to 140 | 364 / 589 / 760 | 28 of 300 | 72 of 300 | 38 |
| Brake on a 5:1 belt, mayr Lean 80 | 1.0 | ask | 28 | 24 to 32 | 66 / 96 / 277 | 273 of 300 | 281 of 300 | 47 |
| Brake on a 5:1 belt, mayr Lean 90 | 1.2 | ask | 40 | 36 to 48 | 85 / 113 / 212 | 234 of 300 | 272 of 300 | 68 |
| Brake on a 5:1 belt, ATO 8 N.m | 1.6 | $244 | 40 | 40 to 80 | 139 / 226 / 427 | 76 of 300 | 203 of 300 | 51 |
| Second gear with its own brake | 1.1 | ask | 60 | 24 to 32 | 51 / 70 / 110 | 279 of 300 | 289 of 300 | 88 |
| Second gear, ATO 3.2 N.m brake | 1.1 | $233 | 48 | 40 to 60 | 108 / 138 / 250 | 129 of 300 | 264 of 300 | 62 |
| Ratchet and pawl, KHK SRT3-50 | 3.1 | ask | 229 | - | 59 / 86 / 105 | 297 of 300 | 286 of 300 | 165 |
| Spring takes 80 % of the load | 0.6 | EUR 41 + fittings | - | - | never stops | 9 of 300 | 295 of 300 | 0 |
| Counterweight takes 80 % | 9.4 | ask | - | - | never stops | 28 of 300 | 287 of 300 | 0 |
| End stops with dampers, ACE MC600 | 0.5 | ask | - | - | 64 / 507 / 539 | 173 of 300 | 188 of 300 | 100 |
| Spring 80 % and mayr Lean 80 on a belt | 1.6 | ask | - | - | 51 / 120 / 282 | 256 of 300 | 298 of 300 | 47 |
<!-- /ways -->

Masses and torques are makers' numbers, except: 0.45 kg for belt and pulleys, 0.6 kg for the spring and 0.5 kg for the dampers are estimates. "Ask" means that we found no published price for the maker's part. Sources: [parts.py](../../../independent/commercial/studies/holdarm/parts.py).

**What each one is good for**

- **Second gear with a small brake** (our choice): the shortest drop of the brakes. It is a path of its own: gear, coupling and brake. The price is about 0.6 N·m of extra friction, and play: the arm sinks 1 to 2 cm at the hand while it takes over. It is the same kind of gear as the first, so a design flaw in that gear would hit both.
- **Brake on a toothed belt:** nearly as good, no play, a different kind of part. The belt needs room, and we have not checked its teeth.
- **Ratchet** (a toothed wheel and a hook that falls in): short drop, but it only holds one way, it hits hard, and it must be lifted before the arm can go down again. No price found that we could check.
- **Spring or counterweight:** carries most of the load all the time, so a slipping gear hardly matters and the motor stays cooler. It does not stop an arm that has come loose. The counterweight for this arm weighs over 9 kg.
- **End stops with dampers:** the arm still falls, but not into the robot. It needs no signal and works when everything else has failed, so build it in anyway. We found no price for the dampers.

**What the advice costs, for one joint**

<!-- cost -->
| Extra part for one joint | Mass, kg | Price |
|---|---:|---|
| Second REV gear kit, 15:1 | 0.58 | $100 |
| mayr ROBA-servostop Cobot size 80: 4 N·m, grips in 20 ms (catalogue pp. 8 and 10) | 0.52 | ask the maker |
| **Sum** | **1.10** | **$100 + the brake** |
| The same with a cheaper, slower brake (ATO, 3.2 N·m) | 1.09 | $233 |
<!-- /cost -->

The second brake needs its own switch with two keys: it stays open only while the stop board **and** the robot computer both allow it. That is why it also helps when the stop board is stuck at "run".

## The whole fault list with the recommended arrangement

The joint's 88 faults on 8 of the same new machines, with the handover and the second gear and brake. One fault, "wrong voltage that the program believes", needs another build of the drive program and was not run, so 87 are counted.

**What still falls:** a slipping gear while the arm's angle sensor is frozen, a gear that slips slowly during a move (noticed after about 150 ms), and one coupling that broke at top speed, held at 103 mm. A second angle sensor on the second gear should help with the first. We have not tested that.

<!-- whole -->
| Kind of fault | Runs | Faults | Arm fell | Nobody noticed | Then hand off its path by at most, mm | Held arms: hand moved further than a healthy stop, mm: middle / worst |
|---|---:|---:|---:|---:|---:|---:|
| Motor angle | 32 | 4 | 0 | 10 | 4 | 9 / 46 |
| Current | 40 | 5 | 0 | 22 | 17 | 8 / 17 |
| Voltage | 24 | 3 | 0 | 1 | 0 | 7 / 11 |
| Program | 56 | 7 | 0 | 0 | 0 | 6 / 90 |
| Messages | 64 | 8 | 0 | 14 | 87 | 2 / 22 |
| Supply | 64 | 8 | 0 | 19 | 2 | 5 / 10 |
| Machine | 24 | 3 | 2 | 8 | 2 | 45 / 54 |
| Stop parts | 120 | 15 | 0 | 0 | 0 | 0 / 12 |
| Joint sensors | 48 | 6 | 0 | 0 | 0 | 0 / 9 |
| Pairs | 168 | 21 | 4 | 4 | 4 | 7 / 30 |
| During a stop | 56 | 7 | 0 | 0 | 0 | 0 / 5 |
<!-- /whole -->

## Run it

    independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_holdarm
    QTHREADS=1 independent/commercial/bin/heavy python3 -B -m independent.commercial.studies.holdarm.study hold --stream confirmation --first 300 --machines 16
    python3 -B -m independent.commercial.studies.holdarm.report          # writes the tables above

## What this does not show

- **Real parts.** Friction, play, stiffness, belt and gear strength are estimates. The makers' times were measured on their test benches, not on a falling arm.
- **A safe rate.** Sixteen good machines out of sixteen still allow 17 % bad ones (exact limit, 95 %).
- **Labels fixed late.** Two names for outcomes ("carries on", "nobody noticed") were sorted out after the first confirmation rows were in. No rule of the board changed.
- **What happens while the drive keeps the arm.** It gets warm, and somebody must support the arm. We watched for less than a second, not for minutes.
- **Two holders dead at once and then a broken drive.** The arm falls.
- **A stop board stuck at "run":** the arm is held, but the drive stays powered until somebody pulls the plug.
- **An arm that is lifted or pushed by a person** during the handover was tested only where the random moments happened to hit it.
- **A low rate of false closings of the second brake.** Healthy work was played for seconds, not hours.
- **The final joint.** The joint's code was still under review. Every stored row carries the hash of the code it used, so the run can be repeated.
