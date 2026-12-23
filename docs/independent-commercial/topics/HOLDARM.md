# A careful handover saves the arm from a dead brake. A broken gear needs a second brake on the arm's side

Our own stop board used to tell a healthy drive to let go although the brake did not hold. We changed the order: the drive now gives up the load slowly and takes it back if the arm sinks. That is only software. It cannot help when a gear slips or a coupling breaks, because then the drive and its brake are both cut off from the arm. For that the arm needs something that holds **after** the gears.

<!-- short -->
<!-- /short -->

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

<!-- holding -->
<!-- /holding -->

"Fell" means further than 100 mm beyond a healthy stop, or not at rest at the end. "Went on working" means that a stop was ordered and nothing happened. Distances are middle / worst, over the arms that were held.

## A drive that breaks during the handover

Twelve kinds of drive fault, planted while the board waits, while the torque goes down, and while the drive keeps an arm whose brake is dead. With the old board the drive was already off at all three moments, so this is the price of the handover.

<!-- inside -->
<!-- /inside -->

## Ways to hold the arm after the gears

The same broken coupling and the same slipping gear on 300 machines, in a small model of the arm alone. "Middle" is the middle machine. The brake must catch an arm that is already falling, so **speed matters more than torque**: a strong but slow brake on the joint itself lets the hand drop further than a small fast one behind a gear.

<!-- ways -->
<!-- /ways -->

Masses and torques are makers' numbers, except: 0.45 kg for belt and pulleys, 0.6 kg for the spring and 0.5 kg for the dampers are estimates. "Ask" means the maker publishes no price. Sources: [parts.py](../../../independent/commercial/studies/holdarm/parts.py).

**What each one is good for**

- **Second gear with a small brake** (our choice): the shortest drop of the brakes. It is a path of its own: gear, coupling and brake. The price is about 0.6 N·m of extra friction, and play: the arm can sink by up to 2 cm at the hand when it takes over. It is the same kind of gear as the first, so a design flaw in that gear would hit both.
- **Brake on a toothed belt:** nearly as good, no play, a different kind of part. The belt needs room, and we have not checked its teeth.
- **Ratchet** (a toothed wheel and a hook that falls in): short drop, but it only holds one way, it hits hard, and it must be lifted before the arm can go down again. No price found that we could check.
- **Spring or counterweight:** carries most of the load all the time, so a slipping gear hardly matters and the motor stays cooler. It does not stop an arm that has come loose. The counterweight for this arm weighs over 9 kg.
- **End stops with dampers:** the arm still falls, but not into the robot. Cheap, needs no signal, and works when everything else has failed. Build them in anyway.

**What the advice costs, for one joint**

<!-- cost -->
<!-- /cost -->

The second brake needs its own switch with two keys: it stays open only while the stop board **and** the robot computer both allow it. That is why it also helps when the stop board is stuck at "run".

## The whole fault list with the recommended arrangement

The joint's 88 faults on 8 of the same new machines, with the handover and the second gear and brake.

<!-- whole -->
<!-- /whole -->

## Run it

    independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_holdarm
    QTHREADS=1 independent/commercial/bin/heavy python3 -B -m independent.commercial.studies.holdarm.study hold --stream confirmation --first 300 --machines 16
    python3 -B -m independent.commercial.studies.holdarm.report          # writes the tables above

## What this does not show

- **Real parts.** Friction, play, stiffness, belt and gear strength are estimates. The makers' times were measured on their test benches, not on a falling arm.
- **A safe rate.** Sixteen good machines out of sixteen still allow 17 % bad ones (exact limit, 95 %).
- **What happens while the drive keeps the arm.** It gets warm, and somebody must support the arm. We watched for less than a second, not for minutes.
- **Two holders dead at once and then a broken drive.** The arm falls.
- **A stop board stuck at "run":** the arm is held, but the drive stays powered until somebody pulls the plug.
- **An arm that is lifted or pushed by a person** during the handover was tested only where the random moments happened to hit it.
- **A low rate of false closings of the second brake.** Healthy work was played for seconds, not hours.
- **The final joint.** The joint's code was still under review. Every stored row carries the hash of the code it used, so the run can be repeated.
