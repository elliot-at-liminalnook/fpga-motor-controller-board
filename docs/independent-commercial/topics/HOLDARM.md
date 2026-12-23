# With one brake, hand the load over slowly. With a second brake after the gears, close both at once

Our stop board used to tell a healthy drive to let go although the brake did not hold. A careful handover, software only, fixes that. It cannot help when a gear slips or a coupling breaks, because the drive and its brake are then cut off from the arm. That needs a brake **after** the gears. Once there is one, the simplest program does best: close both brakes at the same moment.

<!-- short -->
<!-- /short -->

**Advice**

| Joint | Build this |
|---|---|
| One brake on the motor | The careful handover. It is only software, and it finds a brake that is already dead |
| Heavy arm, somebody underneath | A second gear with its own small brake. Close both brakes at the order and switch the drive off as before. Add padded end stops |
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

## The handover

The old stop board closed the brake and switched the drive off 45 ms later, whether the brake held or not. The new program, in the board and the robot computer:

1. Close the brake. With a second gear, close its brake at the same moment. The drive goes on holding.
2. After 180 ms, once the motor is still and the arm has finished one whole swing on its gear, lower the drive's torque limit to nothing over 100 ms.
3. Watch the arm **after the gears** and the motor angle.
4. The arm stays: the drive lets go. If the motor turned meanwhile, its brake slips and the board says so.
5. The arm sinks: the drive takes the load back and the board calls for help.

**A hanging arm tests nothing.** Almost straight down, the gear's friction carries the arm, and a dead brake looks good. The board then reports "load too small to test the brake". An earlier version reported a good brake.

**It must not protect a broken drive.** Missing health pulses, missing answers, a reported fault, a dead angle sensor, too much torque, or an arm that moves the way the drive pushes: any one of these ends the handover at once, and the drive is reset. Only an ordered stop gets a handover. Each rule has its own test, and ten planted programming mistakes were all caught.

## What breaks, and what then happens

Twenty machines, one random moment each. "As old" means that nobody ordered a stop, so the handover plays no part.

<!-- holding -->
<!-- /holding -->

A stop board stuck at "run" does not make the arm fall. The arm goes on with its work although a stop was ordered. The second brake helps there because it has two keys: it stays open only while the stop board **and** the robot computer both allow it.

## When it breaks during the stop itself

The fault comes at one random moment of the first 0.28 s after the order, or 0.3 to 0.5 s after it in the last column.

<!-- arm -->
<!-- /arm -->

A coupling that breaks once both brakes are shut is held, but nobody reports it. Look for it before the next start.

**Drive faults.** The same random moments. With a dead brake and no second one, a drive that must be switched off drops the arm. That is right: a broken drive must not stay on to hold it.

<!-- inside -->
<!-- /inside -->

## The second gear and healthy work

A second gear rubs. The arm then lags its plan, and the old rule "off its path" (40 mm) stops it. The robot computer now adds the expected friction to its orders, which gives back about 1 mm.

<!-- falsestops -->
<!-- /falsestops -->

The rule is too tight for cold, hard work with or without a second gear: one healthy cold machine lagged 39.4 mm with the old arrangement. That limit belongs to the joint, and we did not change it here.

## Ways to hold the arm after the gears

The same broken coupling and the same slipping gear on 300 machines, in a small model of the arm alone. The brake must catch an arm that is already falling, so **speed matters more than torque**: a strong but slow brake on the joint itself lets the hand drop further than a small fast one behind a gear.

<!-- ways -->
<!-- /ways -->

Masses and torques of parts are makers' numbers. Fittings (shafts, plates, brackets), belt and pulleys, spring and dampers are estimates, added in the same way for every brake. "Ask" means that we found no published price. Sources: [parts.py](../../../independent/commercial/studies/holdarm/parts.py), estimates of fittings: [report.py](../../../independent/commercial/studies/holdarm/report.py).

- **Second gear with a small brake** (our choice): the shortest drop of the brakes, and a whole path of its own. It adds about 0.6 N·m of friction, and the arm sinks 1 to 2 cm at the hand while it takes over. It is the same kind of gear as the first, so a design flaw in that gear would hit both.
- **Brake on a toothed belt:** nearly as good and lighter once fittings are counted, no play, a different kind of part. The belt needs room, and we have not checked its teeth.
- **Ratchet** (a toothed wheel and a hook that falls in): short drop, but it holds one way only, hits hard, and must be lifted before the arm can go down again.
- **Spring or counterweight:** carries most of the load all the time, so a slipping gear hardly matters. It does not stop an arm that has come loose.
- **End stops with dampers:** the arm still falls, but not into the robot. They need no signal, so build them in anyway.

**What the second gear costs, for one joint**

<!-- cost -->
<!-- /cost -->

Holding the second brake open takes 6.7 W all the time (mayr catalogue p. 8).

## The whole fault list

The finished joint's 97 faults on 8 more new machines, with the second gear and both brakes closing at once. "Wrong voltage that the program believes" needs another build of the drive program and is not counted.

<!-- whole -->
<!-- /whole -->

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
- **What happens while the drive keeps the arm.** It gets warm, and somebody must support the arm. We watched for less than a second.
- **A stop board stuck at "run":** the arm is held, but the drive stays powered until somebody pulls the plug.
- **A low rate of false stops.** Healthy work was played for minutes, not hours.
- **The other ways of holding in the full joint.** Only the second gear went through the fault list. Spring, belt, ratchet and the rest were compared in the small model without a drive.
