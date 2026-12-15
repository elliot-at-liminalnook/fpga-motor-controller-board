# How the robot moves and what can stop it

**The robot plans a move. Each motor controller delivers its part. Separate electrical and mechanical protections must still work if control fails.** Follow a signal through the proposed architecture. Each example draws on a specific experiment. No single run tested the entire system.

## Lift the arm

1. **Robot computer** Sends a short piece of the intended motion with the time it should happen. A motor needs the next point in advance to move smoothly.
2. **Shared gateway** Schedules traffic for up to four independent motor processors. The motors keep separate command histories and expiration times.
3. **Motor controller** Reads the rotor and the joint. Adjusts three winding currents to produce turning effort. Sends the new state back to the motion controller.

**The local loop must finish on time.** The [network model](FLEET.md) sends a new point every millisecond. The [arm simulation](FLEX-ARM.md) calculates position corrections every half millisecond and motor current every 50 microseconds. The proposed product needs to execute the fast corrections locally. The arm experiment supplied the two-joint correction from a simulated host. A [round trip](REACTION.md) on the regular schedule took 2.05–3.00 ms just to begin changing the reference. The [independent check](COMMAND-FIT.md) expects a smoother command than the arm actually sends. That would stop an ordinary lift.

[Watch the lift](decision.html#motion/region_normal) · [Compare the requests](decision.html#permission/start_shoulder) · [Check clock alignment](SYNCHRONY.md)

## Touch an object

1. **Hand** Meets a surface sooner than planned. Motor current alone cannot tell how hard the hand is pressing.
2. **Force sensor** Reports force at the hand. The trial reads it twice per millisecond. A reading that stays at zero can hide a sustained push.
3. **Motion controller** Requests a small retreat. A separate calculation checks joint movement for signs that the hand is stuck.

**Approach speed matters.** In the [slow approach](APPROACH.md), a force reading triggered withdrawal at a 24 mm wall. The peak was 8.95 N. When the force signal failed, the [joint-motion check](PROGRESS.md) reduced a 70.79 N peak to 21.26 N. It also stopped some unobstructed moves. These simulations set no human contact limit.

[Compare the contact recordings](decision.html#impact/slow_24) · [See the requested reversal](decision.html#permission/wall_shoulder) · [Review force estimation](FORCE.md) · [Compare the processor and FPGA under the same load](SHORTLIST.md)

## Lose communication

1. **Network link** Stops delivering new targets to one drive. A status packet or a power allowance gives it no new motion command.
2. **Motor controller** Checks how old its command is. Starts the configured response when the last usable target expires.
3. **Load support** Must take the weight of a suspended joint. A free wheel may need a different response. An electrical stop takes precedence.

**A shared failure needs its own plan.** In the [queue test](COMMANDS.md) the first motor’s target expired at 11 ms. The second motor kept its own commands through 24.5 ms. Losing a gateway can interrupt the whole group. Keep mutually essential supports on different paths. This test checked the queue, with no load transfer.

[Inspect shared failures](CONTAINMENT.md) · [Read the requirements](../../REQUIREMENTS.md#trace-register)

## Demand more power

1. **Battery supervisor** Measures current into and out of the battery. Assigns a budget to each power path.
2. **Branch monitor** Checks its own draw. Returning energy from another motor can make the battery total look fine during a branch overload.
3. **Motor controller** Reduces its request when the approved power or temperature margin falls. Independent hardware must interrupt an electrical fault.

**The total can hide an overload.** In the [48-motor example](INSTALLED-CHOICE.md), two heavy requests needed a combined 282 A. Sharing them evenly used 141 A on each supply. Putting both on one side raised that side to 168.5 A against its own 142.5 A budget. The calculated load exceeded the budget even without reservation margins.

[Check simultaneous effort](FULL-OUTPUT.md) · [Follow the energy meter](METER.md)

## Freeze a controller

1. **Motor controller** Can keep sending the same switch command while another part still reports a healthy clock.
2. **Independent monitor** Checks timing, actual pulses and electrical current. Any missing permission must prevent another switch command.
3. **Power switches** Can stop actively driving the windings. A shorted transistor may still conduct, so the branch needs independent interruption.

**Different checks catch different faults.** One [pulse comparison](REPEAT.md) caught all 1,242 single-cycle changes but missed all 207 changes repeated identically across three cycles. An independent check against the requested pulse addresses a different error. A damaged power switch is beyond both digital checks.

[See the clock failure](review.html) · [Check the cutoff delay](ARM-TRIP.md)

## Turn a disabled motor

1. **Moving joint** Drives the motor from outside. The motor acts as a generator.
2. **Power switches** Can pass current through passive paths even with every command off.
3. **Energy sink** Must accept returning current locally or through the shared power system. A full or disconnected battery may be unable to take it.

**Removing permission does not remove stored energy.** At 30 radians per second at the joint, the [forced-motion model](SPEED-LIMIT.md) returned about 180 W after shutdown. That test imposed the speed and provided somewhere for the electricity to go. It left real battery and cable behavior open.

[Watch forced motion](decision.html#speed/fixed_30_four) · [Trace the supply cut](REJECTION.md) · [Check the disconnect stress](FEED-STOP.md)

## Lose power under load

1. **Power branch** Loses drive permission or supply. The controller can no longer promise holding torque.
2. **Mechanical brakes** Take time to engage. Elasticity and gear play allow motion even once a shaft stops.
3. **Loaded arm** Needs support that still reaches the joint if the main shaft breaks. A second brake on that same failed shaft could be useless.

**Stopping the shaft can still leave centimetres of motion.** In the [cut timing study](CUT-SCAN.md) the hand moved up to 33.53 mm with the original brakes and faster coil response. Slower engagement let it move 161.19 mm in the first 120 ms. Extending the recording revealed 228.67 mm at 171.46 ms. One broken-shaft model also failed a numerical sensitivity check. No experiment established a safe drop distance.

[Watch the hand drop](decision.html#loss/base_lowering) · [Compare the brake paths](ARM-LOSS.md) · [Check the support mechanism](LOAD-PATH.md)

## Restart after a fault

1. **Stop circuit** Keeps permission withdrawn through a reset. Checks that the stop mechanism works before allowing restart.
2. **Operator** Resolves the cause and deliberately requests a new start. A held button or a returning network signal must not restart a motor.
3. **Motor controller** Needs a valid starting position, healthy feedback, available power and a fresh command. Confirm load support before transferring weight.

**A valid-looking angle can still be wrong.** A [simulated starting error](SHAFT-WORD.md) of one motor turn let the hand miss its target by 136 mm. The [startup tests](PERMISSION.md) check specific electrical conditions. They cannot establish that a mechanical load is secure.

[Inspect startup coverage](INTEGRATION.md) · [Review the held gates](COVERAGE.md)
