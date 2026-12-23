# One brake is not enough for a heavy arm. A second one after the gears works best if both close at once

Our stop board used to tell a healthy drive to let go although the brake did not hold. A careful handover, software only, saves most of those arms, not all. It cannot help when a gear slips or a coupling breaks, because the drive and its brake are then cut off from the arm. That needs a brake **after** the gears. Once there is one, the simplest program does best: close both brakes at the same moment.

<!-- short -->
- **One brake, and it does not grip:** the arm fell on 18 of 20 machines with the old board and on 5 of 20 with the careful handover (between 10 and 46 % of such machines). The hand sank 4 / 26 mm (middle / worst).
- **Why 5 still fell:** 3 were pushed by a person, a table or a knock while the drive held them, and our board blamed the drive and switched it off. 2 hung almost straight down, where the brake cannot be tested, and swung to the bottom.
- **But only if the brake is dead when it is tested.** A brake that lets go 0.3 to 0.5 s after the order, when the drive has already gone, dropped 20 of 20 arms.
- **Nine ways to break the holding part, with a second gear and its own brake:** bad runs went from 132 of 180 to 9 of 180. The software alone brings them to 98. Even so, 9 of 20 machines dropped the arm at least once (between 26 and 65 % of such machines).
- **9 of those 9 are one double fault:** a gear that slips while the arm's angle sensor is frozen, 9 of 20. Nobody sees the arm sink.
- **A mistake of ours, found by a reviewer and fixed:** our first version left the second brake open until the handover had failed. A coupling that broke during the stop then dropped 6 of 20 arms. With both brakes closing at the order it is 0 of 20, and 0 of 20 with a handover after that.
- **Healthy planned stops:** the handover ended well on 20 of 20 machines. The drive stays on for 287 / 293 ms (middle / worst). Without a handover it is 46 / 46.
<!-- /short -->

**Advice**

| Joint | Build this |
|---|---|
| One brake on the motor | The careful handover. It costs only software and is better than letting go blindly. It does not make one brake enough: nobody should stand under the arm |
| Heavy arm | A second gear with its own small brake. Close both brakes at the order and switch the drive off as before. Add padded end stops. This is no permission to stand under the arm |
| The same, and you want each stop to test the motor's brake | Both brakes at once, **then** the handover. It also saves the arm when both brakes are dead. The drive stays on a quarter of a second longer |

Everything here is **our simulation** around the maker's drive program, which was really executed. Nothing was built or measured. All scoring runs used the finished virtual joint and machines not used before.

## Words

- **Holder:** whatever keeps the arm up when the drive is off. Today that is one brake on the motor side of the gears.
- **Power-off brake:** springs press it shut, and a coil holds it open. No power means braking.
- **Second gear:** a gear on the arm's side with a small brake and no motor. It still holds when the first gear slips or a coupling breaks.
- **Planned stop:** the robot asks for a stop, nothing is broken as far as anybody knows.
- **Handover:** passing the load from the drive to the brake.
- **Further than a healthy stop:** how much further the hand went, 0.4 m from the joint, than the same machine stopped at the same moment with nothing broken. If a fault did no harm until somebody noticed it, we count from the moment of notice. The tables also give the larger distance **from the fault itself**.
- **Fell:** more than 100 mm further than a healthy stop, or not at rest at the end.
- **Between x and y % of such machines:** exact limits from the number of machines, not runs. Each limit is 95 % sure on its own side, so both together are 90 % sure.

## The handover

The old stop board closed the brake and switched the drive off 45 ms later, whether the brake held or not. The new program, in the board and the robot computer:

1. Close the brake. With a second gear, close its brake at the same moment. The drive goes on holding.
2. After 180 ms, once the motor is still and the arm has finished one whole swing on its gear, lower the drive's torque limit to nothing over 100 ms.
3. Watch the arm **after the gears** and the motor angle.
4. The arm stays: the drive lets go. If the motor turned meanwhile, its brake slips and the board says so.
5. The arm sinks: the drive takes the load back and the board calls for help.

**A weak spot we have not fixed.** While the drive holds the arm for help, an outside push that comes or goes can look as if the drive were pushing. The board then cuts the drive, and with a dead brake the arm falls. A better rule needs new tuning and new test machines.

**A hanging arm tests nothing.** Almost straight down, the gear's friction carries the arm, and a dead brake looks good. The board then reports "load too small to test the brake". An earlier version reported a good brake.

**It must not protect a broken drive.** Missing health pulses, missing answers, a reported fault, a dead angle sensor, too much torque, or an arm that moves the way the drive pushes: any one of these ends the handover at once, and the drive is reset. Only an ordered stop gets a handover. Each rule has its own test. We planted [ten programming mistakes](../../../independent/commercial/studies/holdarm/mutants.py), and the tests caught all ten.

## What breaks, and what then happens

Twenty machines, one random moment each. "As old" means that nobody ordered a stop, so the handover plays no part.

<!-- holding -->
| What breaks | Old board: arms that fell | Handover only | Second gear, both brakes at once | Second gear, both at once, then handover | Held by the second gear: hand further than a healthy stop, mm | The same from the fault itself, mm, worst |
|---|---:|---:|---:|---:|---:|---:|
| Brake does not grip | 18 of 20 | 5 of 20 | 0 of 20 | 0 of 20 | 4 / 15 | 15 |
| Brake weak | 2 of 20 | 1 of 20 | 0 of 20 | 0 of 20 | 0 / 0 | 0 |
| Gear slips | 18 of 20 | as old | 0 of 20 | 0 of 20 | 24 / 62 | 76 |
| Coupling broken | 20 of 20 | as old | 0 of 20 | 0 of 20 | 39 / 65 | 76 |
| Stop board stuck at run | 0 of 20 (20 went on working) | 0 of 20 | 0 of 20 | 0 of 20 | 0 / 8 | 8 |
| Frozen, stop board stuck at run | 18 of 20 | as old | 0 of 20 | 0 of 20 | 11 / 36 | 36 |
| Frozen, brake does not grip | 18 of 20 | as old | 0 of 20 | 0 of 20 | 6 / 24 | 24 |
| Gear slips, joint angle sensor frozen | 18 of 20 | as old | 9 of 20 | 9 of 20 | 0 / 64 | 64 |
| Drive supply wire cut, brake weak | 0 of 20 | as old | 0 of 20 | 0 of 20 | 10 / 18 | 34 |
| Second holder does not close | - | - | 0 of 20 | 0 of 20 | 0 / 1 | 1 |
| Second holder closes by itself | - | - | 0 of 20 | 0 of 20 | 10 / 17 | 17 |
| Board and robot computer cannot talk | - | 0 of 20 | 0 of 20 | 0 of 20 | 0 / 0 | 0 |
| Robot computer's permission stuck | - | - | 0 of 20 | 0 of 20 | 0 / 0 | 0 |
| Coupling broken, second holder does not close | - | - | 19 of 20 | 19 of 20 | 97 / 97 | 97 |
| Brake and second holder do not close | - | - | 18 of 20 | 2 of 20 | 39 / 54 | 54 |
<!-- /holding -->

A stop board stuck at "run" does not make the arm fall. The arm goes on with its work although a stop was ordered. The second brake helps there because it has two keys: it stays open only while the stop board **and** the robot computer both allow it.

## When it breaks during the stop itself

The fault comes at one random moment of the first 0.28 s after the order, or 0.3 to 0.5 s after it in the last column.

<!-- arm -->
| Arrangement | Coupling broken, fell | Gear slips, fell | Brake lets go, fell | Brake lets go after the handover, fell |
|---|---:|---:|---:|---:|
| Old board | 20 of 20 | 18 of 20, held 0 / 0 mm | 19 of 20, held 49 / 49 mm | 20 of 20 |
| Handover only | 20 of 20 | 18 of 20, held 0 / 0 mm | 10 of 20, held 4 / 22 mm | 20 of 20 |
| Our first version: second brake waits | 6 of 20, held 51 / 91 mm | 5 of 20, held 32 / 98 mm | - | - |
| Second gear, both brakes at once | 0 of 20, held 9 / 28 mm | 0 of 20, held 3 / 25 mm | 0 of 20, held 8 / 26 mm | 0 of 20, held 8 / 29 mm |
| Second gear, both at once, then handover | 0 of 20, held 9 / 28 mm | 0 of 20, held 3 / 25 mm | 0 of 20, held 5 / 19 mm | 0 of 20, held 8 / 29 mm |
<!-- /arm -->

A coupling that breaks once both brakes are shut is held, but nobody reports it. Look for it before the next start.

**Drive faults.** The same random moments. With a dead brake and no second one, a drive that must be switched off drops the arm. That is right: a broken drive must not stay on to hold it.

**The price of a handover** is in the first two columns of times. A drive that breaks without showing it can stay on until the handover ends, close to 0.3 s after the fault, instead of under 0.05 s.

<!-- inside -->
| Drive fault at a random moment of a planned stop | Machines | Good brake: arms that fell, all three | Drive off after, ms, worst: handover only | second gear, both at once | with handover | Hand further, mm, worst of the three | Dead brake: fell, handover only | fell, second gear with handover |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Drive program frozen | 6 | 0 of 18 | 0 | 0 | 0 | 10 | 5 of 6 | 0 of 6 |
| Program frozen at full voltage | 7 | 0 of 21 | 0 | 0 | 0 | 0 | 6 of 7 | 0 of 7 |
| Strong wrong voltage | 7 | 0 of 21 | 0 | 0 | 0 | 0 | 7 of 7 | 0 of 7 |
| Weak wrong voltage | 6 | 0 of 18 | 3 | 0 | 3 | 0 | 5 of 6 | 0 of 6 |
| Motor angle sensor frozen | 7 | 0 of 21 | 275 | 35 | 273 | 0 | 7 of 7 | 0 of 7 |
| Motor angle sensor slipped | 7 | 0 of 21 | 286 | 45 | 286 | 3 | 7 of 7 | 0 of 7 |
| Current limit lost and wild orders | 6 | 0 of 18 | 86 | 30 | 160 | 82 | 6 of 6 | 0 of 6 |
| One current sensor stuck near its end | 7 | 0 of 21 | 0 | 0 | 0 | 0 | 7 of 7 | 0 of 7 |
| Current sensors read too little | 7 | 0 of 21 | 270 | 31 | 270 | 0 | 2 of 7 | 0 of 7 |
| Drive main loop stuck | 6 | 0 of 18 | 9 | 0 | 9 | 0 | 6 of 6 | 0 of 6 |
| Drive answers nothing | 7 | 0 of 21 | 9 | 20 | 9 | 0 | 6 of 7 | 0 of 7 |
| Robot computer silent | 7 | 0 of 21 | 9 | 6 | 9 | 0 | 7 of 7 | 0 of 7 |
<!-- /inside -->

## The second gear and healthy work

A second gear rubs. The arm then lags its plan, and the old rule "off its path" (40 mm) can stop it. The robot computer now adds the expected friction to its orders. That saves some machines, not all.

<!-- falsestops -->
| Healthy work | Old board: runs stopped | on machines | With the second gear: runs stopped | on machines |
|---|---:|---:|---:|---:|
| A mix of all jobs and states | 0 of 93 | 0 of 20 | 0 of 93 | 0 of 20 |
| Lifting fast against a 25 N push, cold | 0 of 20 | 0 of 20 | 0 of 20 | 0 of 20 |
| The same on development machines, joint before its last changes | 2 of 10 | 2 of 10 | 3 of 10 | 3 of 10 |
<!-- /falsestops -->

The rule is tight for cold, hard work even without a second gear: it stopped 2 of 10 development machines there. The 20 new machines had no false stop, which still allows up to 14 % of machines with one. The limit belongs to the joint, and we did not change it here.

## Ways to hold the arm after the gears

The same broken coupling and the same slipping gear on 300 machines, in a small model of the arm alone. The brake must catch an arm that is already falling, so **speed matters more than torque**: a strong but slow brake on the joint itself lets the hand drop further than a small fast one behind a gear.

<!-- ways -->
| After the gears | Mass with fittings, kg (makers' parts alone) | Published price, without fittings | Torque at the joint, N·m | Grips after, ms | Coupling breaks: hand drops, mm, middle / 9 in 10 / worst | Held within 100 mm, coupling breaks | Held within 100 mm, gear slips | Peak on the holder, N·m |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Nothing after the gears | 0.0 (0.0) | 0 | - | - | never stops | 0 of 300 | 20 of 300 | 0 |
| Brake on the joint, mayr Classic 120 | 3.0 (2.7) | ask | 30 | 97 to 127 | 406 / 526 / 663 | 12 of 300 | 52 of 300 | 51 |
| Brake on the joint, Kendrion BFK458-12 | 3.8 (3.5) | ask | 32 | 53 to 64 | 171 / 224 / 381 | 56 of 300 | 189 of 300 | 41 |
| Brake on the joint, ATO 30 N.m | 2.1 (1.8) | $150 | 30 | 60 to 140 | 364 / 589 / 760 | 28 of 300 | 72 of 300 | 38 |
| Brake on a 5:1 belt, mayr Lean 80 | 1.3 (1.0) | ask | 28 | 24 to 32 | 66 / 96 / 277 | 273 of 300 | 281 of 300 | 47 |
| Brake on a 5:1 belt, mayr Lean 90 | 1.5 (1.2) | ask | 40 | 36 to 48 | 85 / 113 / 212 | 234 of 300 | 272 of 300 | 68 |
| Brake on a 5:1 belt, ATO 8 N.m | 2.0 (1.6) | $244 | 40 | 40 to 80 | 139 / 226 / 427 | 76 of 300 | 203 of 300 | 51 |
| Second gear with its own brake | 1.7 (1.1) | ask | 60 | 24 to 32 | 51 / 70 / 110 | 279 of 300 | 289 of 300 | 88 |
| Second gear, ATO 3.2 N.m brake | 1.7 (1.1) | $233 | 48 | 40 to 60 | 108 / 138 / 250 | 129 of 300 | 264 of 300 | 62 |
| Ratchet and pawl, KHK SRT3-50 | 3.2 (3.1) | ask | 229 | - | 59 / 86 / 105 | 297 of 300 | 286 of 300 | 165 |
| Spring takes 80 % of the load | 0.6 (0.6) | EUR 41 + fittings | - | - | never stops | 9 of 300 | 295 of 300 | 0 |
| Counterweight takes 80 % | 9.4 (9.4) | ask | - | - | never stops | 28 of 300 | 287 of 300 | 0 |
| End stops with dampers, ACE MC600 | 0.7 (0.5) | ask | - | - | 64 / 507 / 539 | 173 of 300 | 188 of 300 | 100 |
| Spring 80 % and mayr Lean 80 on a belt | 1.9 (1.6) | ask | - | - | 51 / 120 / 282 | 256 of 300 | 298 of 300 | 47 |
<!-- /ways -->

Masses and torques of parts are makers' numbers. Fittings (shafts, plates, brackets), belt and pulleys, spring and dampers are estimates, added in the same way for every brake. "Ask" means that we found no published price. Sources: [parts.py](../../../independent/commercial/studies/holdarm/parts.py), estimates of fittings: [report.py](../../../independent/commercial/studies/holdarm/report.py).

- **Second gear with a small brake** (our choice): the shortest drop of the brakes, and a whole path of its own. It adds about 0.6 N·m of friction, and the hand sinks up to 15 mm while it takes over from a dead motor brake. It is the same kind of gear as the first, so a design flaw in that gear would hit both.
- **Brake on a toothed belt:** nearly as good and lighter once fittings are counted, no play, a different kind of part. The belt needs room, and we have not checked its teeth.
- **Ratchet** (a toothed wheel and a hook that falls in): short drop, but it holds one way only, hits hard, and must be lifted before the arm can go down again.
- **Spring or counterweight:** carries most of the load all the time, so a slipping gear hardly matters. It does not stop an arm that has come loose.
- **End stops with dampers:** the arm still falls, but not into the robot. They need no signal, so build them in anyway.

**What the second gear costs, for one joint**

<!-- cost -->
| Extra part for one joint | Mass, kg | Price |
|---|---:|---|
| Second REV gear kit, 15:1 | 0.58 | $100 |
| mayr ROBA-servostop Cobot size 80: 4 N·m, grips in 20 ms (catalogue pp. 8 and 10) | 0.52 | ask the maker |
| Shaft with a 33 mm collar: this brake comes without a hub (estimate) | 0.17 | turned or milled, not priced |
| Plate that carries the brake (estimate) | 0.17 | turned or milled, not priced |
| Coupling to the hex output (estimate) | 0.13 | turned or milled, not priced |
| Bracket (estimate) | 0.15 | turned or milled, not priced |
| Two switches in series and a clamp for the coil | not weighed | not priced |
| **Sum** | **about 1.7** | **$100 + the brake + turned parts** |
| The same with a cheaper, slower brake (ATO, 3.2 N·m) | about 1.7 | $233 + turned parts |
<!-- /cost -->

Holding the second brake open takes 6.7 W all the time (mayr catalogue p. 8).

## The whole fault list

The finished joint's 97 faults on 8 more new machines, with the second gear and both brakes closing at once. "Wrong voltage that the program believes" needs another build of the drive program and is not counted.

<!-- whole -->
| Kind of fault | Runs | Faults | Arm fell | Nobody noticed | Then hand off its path by at most, mm | Held arms: hand moved further than a healthy stop, mm: middle / worst |
|---|---:|---:|---:|---:|---:|---:|
| Motor angle | 32 | 4 | 0 | 9 | 1 | 8 / 39 |
| Current | 40 | 5 | 0 | 20 | 24 | 7 / 14 |
| Voltage | 24 | 3 | 0 | 0 | 0 | 7 / 8 |
| Program | 56 | 7 | 0 | 0 | 0 | 6 / 76 |
| Messages | 72 | 9 | 8 | 17 | 86 | 4 / 20 |
| Supply | 64 | 8 | 0 | 19 | 1 | 6 / 15 |
| Machine | 24 | 3 | 1 | 8 | 1 | 50 / 77 |
| Stop parts | 136 | 17 | 0 | 0 | 0 | 0 / 14 |
| Brake in the way | 16 | 2 | 0 | 1 | 3 | 0 / 1 |
| Slipped while off | 16 | 2 | 0 | 0 | 0 | 0 / 9 |
| Joint sensors | 48 | 6 | 0 | 0 | 0 | 0 / 7 |
| Pairs | 184 | 23 | 4 | 4 | 6 | 6 / 31 |
| During a stop | 56 | 7 | 0 | 0 | 0 | 0 / 2 |

**What still falls:** 13 of 768 runs, on 8 of 8 machines. orders drift away (8, 78 to 380 mm); coupling broken (1, 114 to 114 mm); gear slips, joint angle sensor frozen (4, 230 to 1289 mm).
<!-- /whole -->

"Orders drift away" is no holding fault: the robot computer's orders wander off slowly, the arm follows them, and nobody can tell them from good ones. No brake helps against that.

## Run it

    independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_holdarm
    QTHREADS=1 independent/commercial/bin/heavy python3 -B -m independent.commercial.studies.holdarm.study during --stream confirmation --first 1000 --machines 20
    python3 -B -m independent.commercial.studies.holdarm.report          # writes the tables above

Rows that are already stored are skipped. The rows of our first version are kept in `results/first/`.

## What this does not show

- **Real parts.** Friction, play, stiffness, fittings, belt and gear strength are estimates. The makers' times were measured on their test benches, not on a falling arm. Nobody has said that the REV gear may be driven backwards by a braking shock.
- **A safe rate.** No fall on 20 machines still allows 14 % bad ones (exact limit, 95 % sure).
- **A test of the second brake.** Both brakes close together, so one hides the other. The handover finds a slipping motor brake, nothing here finds a dead second one. A test at every start, each brake alone against the drive, would. We have not built it.
- **A brake that dies after the handover,** with one brake: the arm falls, because the drive has gone and nothing takes the load back.
- **What happens while the drive keeps the arm.** It gets warm, and somebody must support the arm. We watched for less than a second. An outside push then can make it fall.
- **A stop board stuck at "run":** the arm is held, but the drive stays powered until somebody pulls the plug.
- **A low rate of false stops.** Healthy work was played for about two minutes, not hours.
- **The other ways of holding in the full joint.** Only the second gear went through the fault list. Spring, belt, ratchet and the rest were compared in the small model without a drive.
