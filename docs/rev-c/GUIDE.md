# How a robot decides when to move and when to stop

**Think of picking up a cup.** The robot computer chooses where the hand should go. Each motor controller has to deliver the right effort and react quickly if something unexpected happens. A separate protection circuit needs to stop dangerous electrical behavior even if the computer freezes. Holding a load through power loss needs a mechanical solution.

[Choose an architecture](DECISION.md) · [Follow a command or fault](SYSTEM.md) · [Watch a lift](decision.html) · [Watch the motor logic](review.html)

## What lives where?

| Term | Meaning on the robot |
|---|---|
| Axis | One independently driven movement, such as bending the elbow. The tests use one motor for each axis. |
| Node | A controller on the network. It might operate one motor or several. Losing a two-motor node could stop both movements. |
| Host | The computer that plans coordinated motion, such as moving the shoulder and elbow together. |
| Gateway | A small computer or circuit near a limb. It delivers timed commands to the local drives and returns their reports. |
| Trajectory segment | A short piece of planned motion. It tells the drive where to move and when to get there. |
| Command queue | The next few pieces of that plan, stored locally so a late message need not interrupt motion immediately. |
| Fast path | The work that must finish before the next switch update. The motor cannot wait for another trip across the robot network. |
| Microcontroller | A small computer that executes a program. In one experiment two emulated processors regulate the currents in two motors. |
| FPGA | A field-programmable gate array. Its configurable circuits can perform many timing and arithmetic operations in parallel. Another experiment runs the actual digital logic in a simulator. |

## How does a current become motion?

A brushless motor has three sets of wire coils called **phases**. The drive connects them to the supply in short pulses. A rotating magnetic field pulls on the rotor. **Commutation** means choosing the right pattern as the rotor turns. **Pulse-width modulation** (PWM) changes how long each switch stays on to set the average voltage.

**Current control** measures the current through those coils and corrects the next pulses. In **field-oriented control**, the calculation follows the rotor’s magnetic field. The component called **q current** produces turning effort. Torque at the joint also depends on gearing, friction, temperature and the real motor. Current alone does not measure the force on a cup.

An **encoder** reports position. A motor encoder tracks the rotor so the controller can commutate. A second encoder after the gears tracks the joint. A **differential** connection carries each signal on a pair of wires to help reject common electrical interference. It cannot detect every plausible wrong reading.

**Calibration** maps raw sensor numbers to useful physical values. **Sensor health** checks that data arrives on time, makes sense and agrees with independent observations. A consistent pair of wrong readings can still fool the controller. See the [starting angle failure](SHAFT-WORD.md).

## What changes when the hand touches the cup?

**Local impedance** describes how stiff or yielding the joint feels. The controller can imitate a spring that pulls toward the target and a damper that slows motion. High stiffness can help hold a position. It can also push harder when the hand hits something sooner than expected.

**Contact response** is the action the controller takes when it detects touch. In the [barrier test](APPROACH.md) it asks the arm to back away 3 mm. Force can continue rising briefly while the arm slows. Contact speed, gear play and sensor delay all matter.

**Torque tracking** tells us how closely the turning effort at a joint follows a request. Imagine gently squeezing the cup a little harder, then easing off. The effort can change too little or arrive too late. The [comparison](decision.html#joint/P_small) shows both effects with a simulated test stand.

**Limits** restrict current, speed, temperature, travel and available power. A **watchdog** checks that work continues on time. A controller can keep sending healthy-looking messages while repeating the wrong motor pulse. The [pulse monitor](REPEAT.md) checks the electrical commands themselves.

## What if a message or the power disappears?

**Loss-of-link behavior** is the joint’s response when fresh commands stop arriving. A turning wheel might coast. A loaded hinge may need to hold briefly and transfer weight to an independent support. Continuing an old command indefinitely would leave the robot moving without an updated plan.

A **supply rail** is a shared source of electrical power. A **failure domain** is the group of functions a single failure can take away. If two indispensable supports share one supply, one cable failure can disable both. Separate commands help with lost messages. They do not restore missing power.

A **veto** removes permission to switch. The motor can still generate electricity if something forces it to turn. That returning energy is **regeneration**. A full or disconnected battery may have nowhere for it to go. A braking circuit can turn energy into heat. A mechanical brake resists movement of the joint itself. The two solve different problems.

## How to read the numbers

- An **ampere** measures current. Phase current flows through a motor winding. Battery current supplies the whole electrical system. The two values need not match.
- A **watt** measures energy per second. A **joule** measures energy over a period. A drive that uses less power while holding still can still need more energy to move a heavy arm.
- A **newton** measures force. A **newton-metre** measures turning effort. Ten newtons applied perpendicular to a 40 cm arm produce four newton-metres at the shoulder.
- One **radian per second** is about 9.55 revolutions per minute. With a 12-to-1 reduction the motor turns twelve times for each joint revolution.
- A 20 kHz loop gets a new update every 50 microseconds. One millisecond contains 20 of those updates. A 4 ms delay gives the arm time to keep pressing for 80 updates.

A reproduced test can reproduce a failure. [Coverage](COVERAGE.md) separates working examples, counterexamples and missing evidence. A simulation can reject a design assumption. It cannot authorize hardware operation.
