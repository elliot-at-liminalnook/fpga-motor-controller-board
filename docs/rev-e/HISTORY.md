# A controller should tell the builder what it can actually control

**Start with one local drive interface and independently checked permission for each motor.** Keep the choice of power stage, processor and sensor adapter open. The evidence supports a common way to ask for motion, discover limitations and examine a failure. It gives no reason to put every high-current switch, fingertip instrument and host feature on the same assembly.

[Map 29 physical challenges to requirements](TRACE.md) · [Inspect the old command conflict](AUTHORITY.md) · [Compare available controllers](COMMERCIAL.md) · [Reproduce the starting point](../../reve/README.md)

## One four-step example explains why

Consider a small geared motor closing a finger. It has a motor encoder and a current sensor.

1. The current sensor can report what flowed through the winding. A torque constant converts that into **estimated motor torque** under a model with known temperature, magnet strength and angle.
2. Gear teeth can push on their bearings, take up play or stretch a tendon. Identical motor currents can coexist with different **output torques**. An output torque transducer or a calibrated elastic element across two angle sensors adds a new observation.
3. The same joint torque can make different **contact forces** as the object moves along the finger. A sensor behind the pad measures transmitted load, including the pad's own acceleration. It may need motion compensation, zero checks and a separate sideways channel.
4. Squeezing harder takes time, consumes travel and might break the object. Only a task test tells us whether the lift, recovery or release worked. Keep the object state private to the evaluator.

A builder who needs only wheel speed can stop at the first step and a speed sensor. A builder asking to hold a pin hinge through loss of power also needs a mechanical load path. A software mode cannot create the missing measurement or support.

## Four revisions exposed different limits

| Checkpoint | What survived | Finding that changes the next design |
|---|---|---|
| [Original teaching and single-channel work](../../board/STATUS.md), early commits `49d2279` and `34581c7` | Explain the complete path from software to a motor and use simple calculations to catch mistakes. | The focus moved from reproducing a reference circuit to controlling a robot. Keep the reference and teaching channel as historical comparisons. |
| [A, December 12](../../board/dual/REV-A-PLAN.md) | Two motor channels, differential feedback, a hardware stop concept and a repeatable [FPGA implementation](../../fpga/dual/README.md). FPGA means field-programmable gate array. | The routing and internal timing reports did not catch the [electrical blockers](../../docs/rev-b/AUDIT.md). On a 100 V switch, the turn-off models included 141.35 V and 171.03 V. Switching disturbed a current measurement by 8.782 A. A two-second burst failed the local heat screen. |
| [B, export at fba1162](../../board/rev-b/HANDOVER.md) | A broader sensor and permission contract, an independent [archive readback](../../board/rev-b/manufacturing/README.md) and an exact [component inventory](../../board/rev-b/qualification/REPORT.md). | A [missing gate capacitor](../../board/rev-b/qualification/SWITCHING.md) moved one simulated 60 A case from 112.80 to 213.65 V. The [spatial model](../../board/rev-b/fields/COOLING.md) placed one switch region at 141.5 °C while its sensor averaged 84 °C. These studies use their documented individual revisions. The final manufacturing review remained on hold with 150 part discrepancies. |
| [C architecture](../../REV-C-PLAN.md) | A common plant executed real control logic, including [compiled processor instructions](../rev-c/PROCESSOR.md) and [Verilator digital logic](../rev-c/BOUNDARIES.md). | Changing compute altered a heavy joint's error by 0.31 percentage points. Changing the load added 71.53. A phase swap reversed physical motion while feedback kept the expected sign. Shared control and observation faults need independent evidence. |
| [C force and affordability through f8a0dd4](../rev-c/force/FINDINGS.md) | Local feedback, per-device calibration where variation warrants it, a separate output measurement and controlled compliance. | All 24 nominal loaded grips made signed adjustments of one gram-force. Only two met the absolute accuracy test at fixed heights. A [six-family score of 96.2%](../rev-c/force/affordable/INTEGRATION.md) did not predict a single complete rescue among 46 actual slides. |
| [D including commercial study at a16aeba](../rev-d/COMMERCIAL.md) | Geometry tied to catalog parts, calibration checks independent of simulated truth, explicit first-start and post-service errors. | The robust catalog case made 167 of 240 one-gram-force adjustments and 5 of 31 rescues in the first lot. A later 75:1 comparison made 3 of 32 rescues in a different lot. Four defective assemblies passed in 9,600 initial commissioning cases. Keep lot, denominator and failure type visible. |

The numbers are simulations and software checks. There is no physical validation of the project's torque, force, current rating or fault survival. The [A audit](../rev-b/AUDIT.md) is a risk register. The [B checkpoint](../../board/rev-b/HANDOVER.md) preserves its own export, later tests and cancelled work. Do not apply one revision's numerical result to another.

## Retire assumptions that no longer earn their cost

| Inherited assumption | Replacement for this study | Evidence that could reverse the choice |
|---|---|---|
| A fixed pair of motors per board and an FPGA on every pair | Compare one drive per motor, pairs, shared services and timed logic on identical inputs. The [C placement example](../rev-c/DECISION.md) used 7.90 J nearby and 14.38 J on the moving arm. | A paired or integrated module that cuts installed energy or cost without sharing indispensable support or missing a deadline. |
| The old prototype's speed priority, clock, battery, cooling and 0.24 s burst with 58 s recovery define the product | Keep the 30 A and 60 A heavy-axis objectives. Recompute current, thermal and recovery limits for each installation and starting state. Keep old protections on the old hardware. | Independent electrical limits, cooling tests and a representative duty cycle with lower uncertainty. |
| A fixed split of the battery budget or a zero charge setting is enough | Measure signed current at the battery and branches. Grant bounded positive and negative power separately. Include braking when the shared path opens. | A demonstrated alternative with tighter excursion bounds at lower installed cost, including isolation. |
| An accurate torque request certifies a gentle touch | Distinguish the command, the electrical observation, calculated torque, measured output and contact. Demand independent reference data for the claim made. | Demonstrated observability across mounting error, temperature, contact geometry and direction. |
| More encoder bits, more current samples or a neural model always buy precision | Sweep location, exposure time, range, scaling, correlation and mechanics. Test a simple fitted model first. Retain bounded learned corrections only when held-out physical outcomes improve. | Fewer drops, lower error or better yield on an unseen population under the same constraints. |
| Every emergency should either coast or hold indefinitely | An axis-specific response can depend on the job while independent trips override powered behavior. Separate unpowered support and residual motion. | A demonstrated physical load path and alternative response under the same credible failures. |
| An inventory, a timing report, a smooth graph or a solver agreement clears the hardware | Keep separate gates for availability, identity, physical fit, electrical limits, timing, diagnostics and load survival. | Only the [corresponding verification evidence](../../VERIFICATION.md) can change a gate. |

## Reuse the experiments without inheriting incompatible definitions

**Keep the original programs as test instruments.** The original [A current loop](../../fpga/dual/rtl/foc_core2.v), [B dual fixture](../../revb/rtl/pair.sv), [C node](../../revc/rtl/node.sv), [processor step](../../revc/m4/step.c) and [independent observer](../../revc/m0/intention.c) execute different parts of the problem. Compare across their observable boundaries. A processed current word cannot substitute for wire acquisition, and a computed duty cannot substitute for an applied edge.

| Overlap | Revision E convention |
|---|---|
| [B synthetic motor profiles](../../revb/profiles.json), [C motor axis](../../revc/actuator.py) and [D sourced drives](../../revd/market/README.md) | Normalize explicitly from terminal or phase quantities with stated wiring. Keep a brushed armature current separate from the amplitude of sinusoidal phase current. Hold unknowns open. |
| [C full turns](../rev-c/ACTUATOR.md), [D transmission substitutions](../rev-d/COMMERCIAL.md) and the [affordable simulation](../rev-c/force/affordable/INTEGRATION.md) | Compare at fixed output effort, speed and usable travel. Carry rotor inertia, drum radius, losses and force-sensor location. Never silently replace a two-stage model by a catalog gearbox. |
| [Point sampling](../rev-c/WINDING-CYCLE.md), [integrated estimate](../rev-c/CYCLE-MEAN.md) and [multiple sample groups](../rev-c/SAMPLE-TIME.md) | Report sample time, estimator age, mean over a complete switching cycle, variation within the cycle and peak. Score the last three against the independent plant. |
| [Command comparison](AUTHORITY.md) and [force action permission](../rev-c/force/PERMISSION.md) | Verify immediate action against permitted intent, then cross-check physical effect with a diverse witness. An effect check that comes later cannot undo the initial impulse. |
| [C drive kit](../rev-c/COMMERCIAL.md), [installed estimate](../rev-c/force/COST.md) and [D checkout](../rev-d/COST.md) | Quote the same boundary and purchase quantity. Separate acquisition, per-installed share, mechanics, paid labor, cooling, power, calibration, test, support and replacement. A drive board alone is never the price of a finger. |
| [Ten-family comparison](../rev-c/force/affordable/PROTOCOL.md) and [D assembled system](../rev-d/HOLDOUT.md) | Keep matched successes per task, independently scored commissioning, repair, supply shocks and actual slides. Retain mismatched tasks as diagnostic experiments only. |

The [earlier design proposals](../../ARCHITECTURE.md#proposed-revision-b-architecture), [historical decisions](../../DECISIONS.md) and [original deadlines](../../REV-B-PLAN.md) supply context. The active [Revision E plan](../../REV-E-PLAN.md) governs new work. New tests live under [the laboratory](../../reve/lab), reference configurations under [examples](../../reve/examples), and deployable logic under [the controller](../../reve/controller). Only the first can use hidden physical state or future disturbances.
