# Holding the arm when the one holding part breaks

HEADLINE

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
2. After about 95 ms, once the motor is still, lower the drive's torque limit to nothing over 100 ms.
3. Watch the arm **after the gears** and the motor angle.
4. The arm stays: the brake has it, the drive lets go.
5. The arm sinks: the drive takes the load back and the board calls for help. If there is a second holder it closes now, and step 2 is tried once more.

**It must not protect a broken drive.** All old rules stay on during the handover. Missing health pulses, missing answers, a reported fault, a dead angle sensor, or an arm that moves the way the drive pushes: any one of these ends the handover at once, and the drive is reset. Only a stop that was ordered gets a handover. For every other stop the program is the old one, and a test compares the two motions number by number.

## What breaks, and what then happens

HOLDTEXT

<!-- holding -->
<!-- /holding -->

"Fell" means further than 100 mm beyond a healthy stop, or not at rest at the end. "Went on working" means that a stop was ordered and nothing happened. Distances are middle / worst, over the arms that were held.

## A drive that breaks during the handover

INSIDETEXT

<!-- inside -->
<!-- /inside -->

## Ways to hold the arm after the gears

WAYSTEXT

<!-- ways -->
<!-- /ways -->

Masses and torques are makers' numbers, except: 0.45 kg for belt and pulleys, 0.6 kg for the spring and 0.5 kg for the dampers are estimates. "Ask" means the maker publishes no price. Sources: [parts.py](../../../independent/commercial/studies/holdarm/parts.py).

ADVICE

## The whole fault list with the recommended arrangement

WHOLETEXT

<!-- whole -->
<!-- /whole -->

## Run it

    independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_holdarm
    QTHREADS=1 independent/commercial/bin/heavy python3 -B -m independent.commercial.studies.holdarm.study hold --stream confirmation --first 300 --machines 16
    python3 -B -m independent.commercial.studies.holdarm.report          # writes the tables above

## What this does not show

LIMITS
