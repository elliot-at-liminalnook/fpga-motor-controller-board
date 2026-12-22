# Universal robotics motor controller

**Revision E recommendation · December 22.** Give the host one job interface and use electrically different stages where the motor requires them. Separate local motion from the right to produce it. A builder may supply their own motor and mechanism. The [planner](docs/rev-e/BUILDER.md) and [engineering report](docs/rev-e/index.html) are usable offline. [All release gates](docs/rev-e/VERIFICATION.md) remain open.

```text
Host       desired path, maximum effort and time, accepted local behavior
   │       shared supervisor grants draw and return energy separately
   ▼
Axis       timestamp and expiry → local response → rate and current limits
   │                                                   ↓
   │       synchronized current and rotor angle ← motor and power stage
   │                                                   ↓
   └────── optional output position, strain, load and contact observations
                                                        │
Observer   separate time and movement checks ──────→ inhibit only
Electrical current, voltage, power health, stop ───→ independent gate veto
Mechanism  passive or separately powered support when the drive releases
Recorder   bounded acquisition and readout, no write path to motion
```

The [three project boundaries](reve/HANDOVER.md#use-the-right-entry-point) let control, mechanisms and engineering evaluation evolve independently. Keep a three-phase voltage path for direct and geared brushless drives, a separate reversible low-voltage path for brushed motors and distinct interfaces for other winding configurations or integrated drives. The [catalog](docs/rev-e/MOTORS.md) records the boundary of each claim.

A demanding axis compares a fast Arm processor with optional programmable logic for parallel timing and permission. A separate observer can recognize an [authorized correction](docs/rev-e/LAND-CHECK.md). It cannot make shared false sensor data true. A board-level processor and a second core on the same chip have common failures. Price independent supplies, clocks, [motion references](docs/rev-e/RACK.md) and [load support](docs/rev-e/RACK-STOP.md) with the entire application.

Host, driver and safety logic must agree on the installation, direction, reference plane, units and validity period. Preserve the first fault. On loss of power, a safe outcome may require the mechanism to catch the load without any help from motion software. [Hardware alternatives, evidence and reasons to reverse](docs/rev-e/FINDINGS.md).

**Revision E reopens the hardware partition.** Keep the [controller](reve/controller) separate from [reference mechanisms](reve/examples) and [evaluation](reve/lab). Define each axis by its permitted electrical and mechanical envelope, time-stamped measurements, commands, independent stop and recoverable event history. Evaluate the installed cost and physical outcomes before choosing processors, sensors, power ranges or the number of drives per board.

## Compare where to make the next voltage decision

Keep [electrical position](docs/rev-e/PREDICTION.md), [switch timing](docs/rev-e/RESOLUTION.md) and [voltage selection](docs/rev-e/CARRIER.md) as separate jobs. A lower-latency current path may be worth dedicated logic on a rapidly disturbed, low-inductance drive. The same case for extra hardware has yet to be made on a slow geared mechanism. Both need a physical refusal path that does not depend on correct software, functioning control clocks or a host response.

## Revision C favors one drive per motor at the limb base

**Revision D · December 21.** Study a 6 V brushed gearmotor with a keyed drum specific to the ratio, separate shaft angle and distal force sensing, and a staged full-width steel cartridge. [Commercial alternatives](docs/rev-d/COMMERCIAL.md) include a 75:1 motor with a 4.7 mm drum and a longer single-gauge guide. These interventions have separate evidence. No combined validation. The [assembly audit](docs/rev-d/SOURCING.md) changes the proposed controller package and separates remote accelerometers. Independent trips, braking and support remain unresolved.

**Revision D reopens the mechanism and sensing choices.** [The investigation](REV-D-PLAN.md) will compare how geometry and commissioning change the probability of useful motion after assembly and service. Retain independent limits and the original contact tasks. The following choices describe the Revision C baseline.

**Keep the inexpensive powered finger as a simulation candidate.** Combine the geared brushed motor, capstan, steel pivot, spring and two-stage pad with local current control, normal force feedback and a separate sideways force channel. Use a guarded relaxation estimate. Preserve authority for an independent stop and mechanical support. The [integrated comparison](docs/rev-c/force/affordable/INTEGRATION.md) exposes inadequate travel during slip recovery. No electronics platform or layout is selected by this result.

**Use a shared interface with local control and independent shutdown.** The [recommendation](docs/rev-c/DECISION.md) compares 13 installations. One motor processor per joint keeps local control separate. Four drives can share a network connection where loss of the group is acceptable. Separate the power, control and mechanical support paths of joints that must back one another up. None of the [release gates](docs/rev-c/COVERAGE.md) has closed.

[Read the architecture study](docs/rev-c/index.html) · [Watch the simulated arm](docs/rev-c/decision.html) · [See the digital implementation](docs/rev-c/BOUNDARIES.md) · [Learn the terms](docs/rev-c/GUIDE.md)

**Keep motion planning and independent permission distinct.** A [feedback round trip](docs/rev-c/REACTION.md) through the regular schedule cannot reproduce the local contact response. The [torque monitor](docs/rev-c/COMMAND-FIT.md) expects smooth ramps and would reject the first millisecond of the simulated lift. A viable implementation needs independently bounded local corrections. Keep the fast trip and mechanical support in either design.

**Keep the chip choice open.** On the [same load](docs/rev-c/SHORTLIST.md), a processor followed the requested torque almost as well as paired programmable logic. The lightest touch remained unreliable with both. Compare the complete timing and sensing paths before choosing silicon. A [purchased drive](docs/rev-c/BUYER-INTERFACE.md) needs the same evidence for stopping independently.

## Force control needs a measurement after the last rubbing joint

**Use a common electrical drive with task-specific mechanics and local force feedback.** The [precision comparison](docs/rev-c/force/FINDINGS.md) keeps one replaceable drive per motor. Changing the current processor had little effect on the largest simulated force errors. Use the following as test candidates. There is no approved component selection or new board.

1. **Give each joint a local current loop.** The two [executed current controllers](docs/rev-c/force/CLOCK.md) gave the same transport verdicts in 48 lifts. Compare a local Arm processor against the clocked FPGA implementation on total worst-case timing, sample identity and independent shutdown. A lower-noise [15 mΩ measurement](docs/rev-c/force/RECEIVER.md) is a candidate only for the small drive. Test current conversion in physical units, thermal rise and fault range before choosing it.
2. **Give two fingers one grip objective.** On a [35 mm finger with 8:1 reduction](docs/rev-c/force/SPIN.md), measure inward and upward forces near each moving pad. Set mean squeeze, damp lateral motion and respect individual limits. Use permitted pressure, slip and minimum support as separate constraints. Report when the requested forces conflict. [A shared carriage](docs/rev-c/force/LEVEL.md) can correct angle when the task requires a specific force on both sides. It adds another motor and a shared failure path. For a [relative 1 gf adjustment](docs/rev-c/force/GRIP_PRICE.md) alone, the fixed-height fingers already covered all 24 centred objects.
3. **Choose the mechanism by its hardest motion.** Try a short-stroke [correction coil](docs/rev-c/force/BALANCE.md) for quick, unpredictable changes. Use [repetition](docs/rev-c/force/COMMON.md) only for a known recurring command. Send the [signed plan and its expiry](docs/rev-c/force/REPEAT_START.md) together. Check the extra correction as well as the requested force. For a repeated, known motion, [3 ms of permitted preparation](docs/rev-c/force/OPENING.md) improved first-cycle accuracy. Enforce the old contact limit before the scheduled change. Use a separate, compliant [spring probe](docs/rev-c/force/GLIDE.md) for a very light first touch. A moving wrist, sticking pad or wet surface can exhaust its entire error budget.
4. **Keep authorization independent of optimization.** Issue bounded local contact actions with a time window, force and motion limits, valid sample identity and an independent stop. Check whether the [same reversal](docs/rev-c/force/PERMISSION.md) is legal given a second observation. A [coil voltage check](docs/rev-c/force/COIL_MOTION.md) can catch some combined sensor failures. It shares the current reading and learns from the same initial travel scale. Keep dissimilar sensing, physical source interruption and mechanical load support. Require a deliberate restart and startup test.

The moving drives, high-level grip strategy, optical corrections and monitors were combined in separate experiments. The full assembly has no demonstrated execution time, joint packaging, independent fault coverage or measured load rating.

## Proposed Revision B architecture

**The rest of this document preserves the B proposal.** The owner stopped B on [engineering hold](board/rev-b/HANDOVER.md). The two-motor board and single-motor reference prices below describe earlier options.

[What has been implemented and tested](revb/RESULT.md) · [Small-current response](revb/CONTROL.md)

## What B proposed

Design for two ranges of effort with the same commands. Each proposed custom board controls two motors. Before committing to a heavy board, [compare two single-motor moteus-n1 controllers](docs/rev-b/COST.md#should-we-build-the-heavy-controller). They could handle the heavy joints while we focus on fine touch. The diagrams below describe the custom option.

- **Precision (P)** for fingers and small mechanisms. It can measure smaller changes in motor current. That helps it make smaller changes in effort.
- **Heavy (H)** for wheels, legs and stronger arms. Its power electronics and cooling can handle larger currents by design. The goal is 30 A continuously and 60 A briefly per motor. Neither rating has been proven.
- **Wait on a third board** for medium-sized arms until we know which arms genuinely need it.

The first proposed engineering step is to simulate how the heavy board switches power and how the precision board measures current. No B hardware has been built. [Explore the examples](docs/rev-b/review.html) or [compare the choices](DECISIONS.md#owner-review).

## Who does what?

Imagine picking up an egg. The robot computer decides where the hand should go, which fingers should move together and how gently to grip. Each board handles the small, fast adjustments. With a fingertip force sensor the board can measure contact. Without it the board can only estimate how hard the finger is squeezing. A sticky gear can fool that estimate.

```text
Robot computer                “Close these fingers together at this time.”
       ↓
Motor controller board        “How much should each motor pull right now?”
       ↓                                  ↑
Two motors → gears → fingers   ← readings from the motors and fingertips

Battery manager → limits what each board can draw or send back
Independent stop circuit → can shut off motor drive even if software freezes
Mechanical brake → can support a loaded joint after power disappears
```

A **node** means one board on the robot's network. An **axis** means one motor the board controls. So a robot with 48 motors could use 24 boards if each has both motors connected. A joint is the moving part, like a knee. Some mechanisms use more than one motor per joint.

### What a board does on its own

1. **Tracks the next piece of motion.** The computer sends a few points along a planned path, called a trajectory. Each point has a time. The board keeps upcoming commands in a short waiting list, the command queue, and fills in the motion between points.
2. **Controls how hard the motor pulls.** Current control measures the electricity flowing through the motor coils and adjusts it to produce the requested turning effort, called torque. Commutation means timing the current in each coil so the magnetic pull points the right way as the motor turns.
3. **Decides how much to give when pushed.** This is local impedance control. Picture a spring and a shock absorber. Stiffness sets how strongly the joint pushes back when moved away from its target. Damping sets how strongly it resists moving faster or slower than requested. A finger can yield when it touches something. A knee might need to resist much more strongly.
4. **Checks the readings.** Each motor has its own calibration, a set of corrections for its sensors and mechanics. The board checks for old, impossible or conflicting readings. For example, the motor might turn while a jammed joint stays put. It also limits current, speed and temperature.
5. **Handles missing messages.** Each motor has a watchdog timer. A fresh valid motion command renews it. If the timer expires, the board follows that motor's agreed response. A wheel might brake. A stationary arm might keep holding while power, position readings and available torque remain adequate. Losing the computer connection is different from losing motor power.

The proposed board checks current every **50 millionths of a second** and adjusts how the joint responds to a push every **half millisecond**. The main computer might send a new target once a millisecond. Waiting for the computer on every adjustment would make the motor depend on network timing. These are engineering targets. The robot takes longer to physically stop.

### What if a board dies?

A **rail** is a power supply shared by parts of the circuit. If that supply fails, both motors on the board can lose drive together. Engineers call everything one fault can disable a **failure domain**. Imagine both knees on the same board. One failed supply could take out both knees.

Put essential supports on separate boards where practical. Two boards can still share a battery or stop line, so that alone cannot prevent a fall. A loaded joint needs independent support, such as a spring-applied brake or counterbalance, that works when the motor cannot.

A separate electrical stop circuit can block both motors even if the control chip freezes. Clearing the fault does not restart the motors. The operator must reset the fault and send a fresh command. [Fault priorities](docs/rev-b/POWER.md#fault-priority) explain what takes precedence.

## Engineering detail

The rest of this page is for checking the design. [Plain-language guide](docs/rev-b/GUIDE.md) explains the terms. Both boards share control logic, units, calibration format, messages and tests. The current sensors, power switches, cooling, connectors and operating limits can differ. The central computer coordinates balance, walking, contact forces and collision avoidance. Local boards enforce their own limits and the battery manager's limits even when a requested motion exceeds them.

## How the board reads its sensors

Three small resistors called shunts let the board measure the currents in a motor’s three sets of coils. An analog-to-digital converter (ADC) turns the voltages into numbers. A separate fast circuit can shut down the power switches if current gets dangerous before the next reading. An encoder measures rotation. One encoder watches the motor and a second watches the joint after the gearbox.

```text
branch fuse + isolator → signed input sensor → local link → bridges A/B → motors
                                                 ├→ local energy sink
                                                 └→ supervised supplies → logic
per axis
three Kelvin shunts ┬→ wide fast detectors → latch → command AND enable veto
                    └→ matched front ends → simultaneous ADC → capture + flags
motor A/B/Z or absolute ─────────┐                               │
output absolute / differential ──┼→ timestamps, alignment ───────┤
torque bridge or digital load ───┤                               ▼
temperatures, bus V/I, health ───┘                      local state estimator
```

A Kelvin connection carries sensing separately from load current. Reserve independent high-speed serial paths for phase data. Do not share them with driver writes. A slow multiplexed converter can serve temperature, supply checks and diagnostics. Use phase-valid flags, rail and calibration health, data age and plausibility before transforms. Disagreement can reduce authority or inhibit motion. Hardware overcurrent protection must survive a shared amplifier, reference, shunt or communications fault through a diverse check such as independent switch voltage monitoring and branch protection. Establish common-cause coverage with fault injection.

**Mechanical integration.** Central mounting lengthens motor and feedback harnesses. Model cable inductance, connector resistance, reflections and return currents at the installed lengths. Separate high di/dt loops and shield terminations from small-signal pairs. Key and identify harnesses by voltage class, validate strain relief, creepage, insulation, service access, fuse location and thermal contact.

```text
motor + rotor encoder → transmission → output angle + torque element → link → fingertip load cell
          │                    │                     │
          └── phase reference  └── play / friction   └── brake or counterbalance → structure
bridge heat → insulated spreader → chassis or replaceable sink → ambient
```

### Expansion contract

| Boundary | Proposal | Failure contract |
|---|---|---|
| Motor and joint ports per axis | Two independent differential ports. Configure for A/B/Z or clock and data absolute, including mixed use. First absolute profile [BiSS C, protocol §§2–3](https://biss-interface.com/wp-content/uploads/2024/07/BiSS_C_protocol_D2en.pdf). Compare SSI with separate integrity and status checks. | Verify line delay, direction, cyclic redundancy check (CRC), validity, index, count rate, wrap and cable bias. Reject stale but plausible data using cross-checks. |
| Load interface | Protected differential digital sensor port or local ratiometric bridge front end with excitation monitoring and timestamped data-ready. No long single-ended board-level serial bus. | Declare reference frame, range, calibration, bandwidth, uncertainty and age. No automatic fall-through to estimated force. |
| Expansion | Keyed low-voltage mezzanine specification with ground returns, current-limited supply, point-to-point SPI, short local I²C for identity, two spare digital inputs/outputs and two buffered analog inputs per node. Separate transport footprint. | Unpopulated by default. Reserve pins, connector keepout, test pads and power. Prevent shorts or startup straps from asserting run. |
| Identity | Read-only board family and revision straps cross-checked against nonvolatile identity. Separate replaceable actuator ID. Two calibration slots with version, units, serials, temperature span, CRC, generation and commit marker. | Write only while inhibited. Recover last intact matching generation or lock out. Corruption check does not authenticate commands. Expose provenance in every trace. |

## Fast and slow control

The computer can say where to go, how fast to move, how much to give when pushed and how much steady turning effort to apply. For example, an arm can apply enough effort to balance its own weight while still letting someone move it gently. The steady effort is called feedforward because the board applies it before waiting for an error.

```text
scheduled segment → bounded interpolator → position / velocity / impedance
       │                                           ↓ joint torque target
       └─ feedforward ───────────────────→ saturation + power + thermal allocator
feedback → angle-aligned d/q currents → PI + decoupling → modulation → veto → gates
     ↑               │                                         │
     └──── valid samples and actual output ─────────────────────┘
                     └── read-only trace → FIFO → history / network
```

Use amplitude-invariant field-oriented control (FOC) to resolve current along magnet and torque axes. Start below base speed with direct-axis reference zero for surface motors. Permit weakening only on qualified motors with magnet, overspeed and backdrive limits. Use saturating widened arithmetic, current vector limit, voltage headroom and anti-windup based on delivered duty. Enforce minimum pulse and dead time at the final outputs. Revalidate each profile across temperature and polarity.

In joint coordinates, command τ = τff + K(qref−q) + D(ωref−ω), with independently settable position, velocity, stiffness, damping and feedforward. Bound gains, speed, torque, acceleration, torque slew and stored elastic energy. Reset integrators and match output on mode changes. Local output torque feedback may trim a joint torque request when a qualified sensor is present. Never stack uncoordinated position and force integrators. Filter differentiated velocities and measure the delay. A passive spring can become unstable in discrete time with delay, saturation or quantization. Test energy exchanged with multiple contact stiffnesses. Use [force and torque analysis](docs/rev-b/TORQUE.md) to select the feedback point.

Store timestamped knots. Use position and velocity Hermite segments with explicit extrema checks for velocity and acceleration, bounded linear interpolation of torque and gains, and reject infeasible segments. Do not extrapolate past validity. Replan from the measured state after interruption. Host loss, clock loss, encoder loss and emergency stop are different events.

## Compute budget

An FPGA is a chip whose internal circuits we can configure. We can give motor timing its own circuitry so transferring a recording never makes the motor wait. A lookup table (LUT) is one small building block of that chip. The old chip fits A. The extra functions in B may require a larger one.

```text
ADC / encoder domains → timestamp + handshake → fixed-cycle control per axis → PWM timer
hardware veto ───────────────────────────────────────────────────────────────→ output
network RX → validate → dual command banks → atomic epoch commit ────────┘
slow sensors → plausibility + grants → restrictive limits
read-only taps → local fault RAM → isolated DMA → optional memory → bounded TX
```

Use synchronizers for levels, pulse capture for brief events, dual-clock queues with full/empty discipline for samples, and acknowledgments for coherent multiword changes. Timebase reset, clock loss, invalid configuration and empty calibration default to inhibited. Crossings and memory arbitration require formal and dynamic checks.

**Time allocation per 50 µs.** A provisional 72 MHz logic domain has 3,600 cycles. Reserve 3 µs for settling and conversion, 2 µs for serial read/alignment, 8 µs per axis for transforms, PI, limits and modulation if serialized, 3 µs for output checks and 26 µs for placement in the carrier, filtering and slack. Data-age accounting starts at physical aperture and includes actual application. At 24 MHz, 18 serial clocks take 0.75 µs on parallel lanes. Validate setup and hold end to end. A faster local PWM clock is a proposal only. Keep a 20 kHz carrier initially. Compare phase staggering for capacitor ripple against simultaneous quiet windows. A common snapshot aperture and common application epoch must remain possible. If carrier staggering shifts application by 12.5 µs it fails the 5 µs target. Prefer aligned carriers for synchronized groups until compensated timing is demonstrated.

| Choice | Quantitative screen | Decision |
|---|---|---|
| Existing 25K module | [A build](board/dual/REGRESSION.md) used 17,150/23,040 LUT4, 4/56 RAM blocks and 5/28 multipliers. Only 1,282 more LUTs fit at 80%. | Keep as control comparison and possible stripped node. Do not assume new features fit. |
| Larger FPGA | [Lattice ECP5 DS1044 p. 3](https://www.mouser.com/datasheet/2/225/lattice_ECP5-1174597.pdf) 45 class has 44k LUTs, 1,944 Kbit embedded RAM, 72 multipliers. 85 class has 84k LUTs. | First larger comparison via open synthesis and place-and-route. Verify device, exact package, clocks, pins, RAM, board availability and PLL support. Prefer module over difficult escape if it fits. |
| Motor MCU | [STM32G474 data sheet p. 1](https://www.st.com/resource/en/datasheet/stm32g474re.pdf) 170 MHz and high-resolution timers. About 8,500 core cycles per 50 µs for both axes before overhead. | Potential low-cost P if measured worst-case interrupt, DMA and feedback jitter satisfy the same tests. Integrated ADC resolution alone cannot settle this choice. No MCU dependency. |
| Split control FPGA and service processor | Separate slow work from deadlines at the cost of firmware, boot sequencing and another fault boundary. | Defer. First isolate with queues and a transport module. |

**Planning allowance, not synthesis.** Starting from A, reserve 2–4k LUTs for added feedback and impedance, 1–3k for timing, identity and limits, 2–4k for recording and 3–8k for transport and synchronization. Total 25.15–36.15k before mapping differences. Allow 12–24 multipliers and 256–768 Kbit working memory including local trace. The top estimate exceeds 80% of 44k. Compare 85 class or move noncritical transport first. Never remove a safety check to fit. Estimate 38 existing Rev A signals + 8 acquisition + 10 second-encoder/absolute + 8 auxiliary + 14 network + 8 memory + 4 reserved ≈90 I/O before reassignment. Validate pin banks, clock pins, connector escape, voltages and spare allocation. Module header counts and die I/O differ. Check the [early four-axis study](board/appendage/architecture.md) before increasing density.

See [power and protection](docs/rev-b/POWER.md), [communications and recording](docs/rev-b/NETWORK.md), [manufacturing](docs/rev-b/COST.md) and [verification](VERIFICATION.md).
