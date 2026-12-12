# Proposed Revision B architecture

**Choose a family with one actuator contract.** Start with dual-axis precision (P) and dual-axis high-power (H). Share logic, signal definitions, calibration format, protocol and simulation fixtures. Differentiate the shunts, feedback gain, power switches, passives, gate timing, input range, cooling and harness. Initially develop one H bridge and one P acquisition path against models. No hardware has been committed.

```text
Robot computer                         Independent stop and power supervisor
planning • balance • force allocation   pack sensing • grants • isolation • dump
             │ scheduled intent                         │
      timestamped switched fabric                  protected DC tree
        ┌────┴─────────────┐                       │         │
  P node · two axes    H node · two axes ◄─────────┘         │
        ▲                  ▲                                  │
        └──────────────────┴── separate stop / supply veto ───┘
       12–24 nodes in a 24–48 motor robot, grouped by failure domain
```

### Boundaries

- The central computer owns coordinated trajectory planning, balance and gait, multi-contact force allocation, collision reasoning, dynamics and operator tools. It supplies scheduled intent, never raw gate patterns. Shared infrastructure arbitrates power independently of planner enthusiasm.
- Each node owns current control, commutation, local impedance, limits, short trajectory segments, sensor health, contact response and loss-of-link behavior. The fast path cannot wait for host feedback. Each axis has its own watchdog state, calibration and command queue. A shared rail or stop fault disables both. Do not place two indispensable support axes in the same failure domain without independent support.
- The hardware veto acts without a processor or clock. The FPGA can withdraw permission, never override a missing one. The independent mechanical support is outside the powered torque loop. [Fault priorities](docs/rev-b/POWER.md) govern local and shared failures.

## Hardware and acquisition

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

**Planning allowance, not synthesis.** Starting from A, reserve 2–4k LUTs for added feedback and impedance, 1–3k for timing, identity and limits, 2–4k for recording and 3–8k for transport and synchronization. Total 25.15–36.15k before mapping differences. Allow 12–24 multipliers and 256–768 Kbit working memory including local trace. The top estimate exceeds 80% of 44k. Compare 85 class or move noncritical transport first. Never remove a safety check to fit. Estimate 38 A signals + 8 acquisition + 10 second-encoder/absolute + 8 auxiliary + 14 network + 8 memory + 4 reserved ≈90 I/O before reassignment. Validate pin banks, clock pins, connector escape, voltages and spare allocation. Module header counts and die I/O differ. Check the [early four-axis study](board/appendage/architecture.md) before increasing density.

See [power and protection](docs/rev-b/POWER.md), [communications and recording](docs/rev-b/NETWORK.md), [manufacturing](docs/rev-b/COST.md) and [verification](VERIFICATION.md).
