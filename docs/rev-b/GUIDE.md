# Motor control in everyday language

**Start with a hand.** You ask the robot to lift a cup. Its computer plans the reach. A controller board moves the fingers. Sensors tell the board what moved, how hard the motors are working and, if the right sensor is fitted, how hard the fingertips press. A separate circuit can cut power to the motors if something goes wrong.

## What can you ask a joint to do?

| Command | In everyday language | Example |
|---|---|---|
| Position | Where to move | Bend an elbow to 90°. |
| Velocity | How fast and in which direction | Turn the wheel forward twice per second. |
| Torque | How hard to twist | Hold a weight even when the arm is still. |
| Stiffness | How much harder to push back as the joint moves away from its target | A soft finger yields. A stiff finger resists. |
| Damping | How much to resist a difference in speed | Keep the finger from bouncing after touching the cup. |
| Feedforward torque | Effort you already know you will need | Support the arm's own weight before it starts to sag. |

**Impedance control** combines those last three ideas with a target position and speed. The target might be a closed hand, but you can choose how strongly the fingers try to get there. A spring pushes harder the farther you bend it. A shock absorber resists fast changes. The motor can imitate both. This behavior depends on power, accurate sensors and stable controls.

A **control loop** means measure, compare with what you wanted, adjust and repeat. A **local** loop runs on the board. The **host** is the robot's main computer. It sees the whole robot and decides what coordinated movement makes sense. The board reacts quickly to one joint.

## How do we know what actually happened?

- **Current** is the flow of electric charge, measured in amperes (A). One milliampere (mA) is a thousandth of an ampere. A motor can draw lots of current while holding perfectly still.
- **Voltage** helps push current through the motor. **Power** is energy used or returned each second. Measuring voltage and current together tells us what the battery is supplying. It does not directly tell us grip force.
- **Torque** is twisting effort. A perpendicular force of 1 newton (N) applied 1 metre from a pivot gives 1 newton-metre (N·m). In the same geometry, doubling the lever length halves the force for a given torque.
- **Encoder** means an angle sensor. An incremental encoder counts changes. An absolute encoder reports an angle directly, sometimes over several turns. Differential means the signal travels over a pair of wires to help reject electrical noise. An absolute encoder can also be differential.
- **Dual encoders** let you compare the motor before the gears with the joint after the gears. **Backlash** means the motor can change direction and move a little before the gears catch. **Friction** can keep the joint stuck. **Cogging** is the small magnetic preference a motor can have for particular angles.
- **Force sensor** means a device at the point where you need to know force. If a finger jams in its gearbox, motor current may go up even though the fingertip is touching nothing. This explains why the design leaves room for a sensor on the finger.
- **Calibration** means comparing readings with a known reference and keeping corrections. **Offset** is what a sensor reports when the real value is zero. **Drift** is how that error changes, for example as the board warms up.

## Why consider two boards?

A bathroom scale can carry you, but you probably would not use it to weigh a pinch of salt. A motor controller faces a similar tradeoff. It must both supply current and measure it. The device that measures the current must tolerate the largest expected load.

A **shunt** is a small resistor used as a current sensor. A larger resistance produces a clearer signal at low current but gets hotter as current rises. A **gain** stage magnifies the reading. It can magnify errors too. An **ADC** turns the voltage into a number. More bits provide finer steps, but noisy signals still produce uncertain readings. **Resolution** is how small the steps are. **Accuracy** is how close you are to the truth. **Repeatability** is how consistently you get the same result.

## What is inside the controller?

- **Commutation** times the electric currents in the motor coils as the rotor turns. **Field-oriented control (FOC)** uses rotor angle to separate the part of the current that mainly makes torque from the part that affects the magnetic field. The engineering notes call them iq and id.
- **Bridge** is the group of power switches that connects the motor coils to the supply. Each electronic switch is called a MOSFET. Its **gate** is the control input. A driver turns the switch on and off.
- **Pulse-width modulation (PWM)** adjusts how long the switches stay on during each fast cycle. **Dead time** is the brief gap between opposite switches so they do not short the battery. Switching can create very short voltage spikes.
- **FPGA** is a chip we can configure to run several circuits at once. A **microcontroller** runs software instructions. Either can run a motor. We care about the longest delay before the next response.
- **Latency** is the delay before a response. **Jitter** is how much that delay varies. **Bandwidth** describes how rapidly a changing target can be followed. An update every 50 microseconds does not mean a wheel can physically stop in 50 microseconds.
- **Telemetry** is what the board reports while working. A **flight recorder** keeps the last few moments of readings so you can inspect what happened before a fault. A **timestamp** records when a reading or action happened.

## What happens during a fault?

Each motor is one **axis**. A board is one **node** on the network. A **trajectory** is a plan for movement over time. A **queue** holds upcoming pieces. A **watchdog** notices if expected updates stop arriving. The **link** is the connection to the computer.

A **rail** is a power supply. A **failure domain** is the group of functions that can disappear together because of one failure. A **latch** remembers a fault until it is deliberately cleared. A **veto** prevents the switches from turning on even if the software requests motion.

**Regeneration** happens when a motor slows a load and sends energy back. A full battery may refuse it. A **braking resistor** converts surplus electricity to heat. A **mechanical brake** physically resists motion and may hold a joint without motor power. These solve different problems. **Precharge** limits the first rush of current when the battery connects. **Derating** means reducing allowed effort, for example when hot.

[Back to the proposal](../../ARCHITECTURE.md) · [Owner decisions](../../DECISIONS.md) · [Try the comparison](review.html)
