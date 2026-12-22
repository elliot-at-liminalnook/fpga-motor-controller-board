# Give ordinary motors precise, predictable control

**Offer a job a builder can understand.** [Revision E results](docs/rev-e/FINDINGS.md) favor one setup and diagnostic interface, several power options and optional measurements close to the mechanism. The [local planner](docs/rev-e/BUILDER.md) should make it clear when a motor needs a better sensor, a slower move or independent support. Enable the same workflow for someone supplying their own actuator.

**[Revision E](REV-E-PLAN.md) · owner direction, December 21, 2026.** A builder should be able to bring a motor and sensors, learn which jobs that combination can do, configure local control and understand a refusal. The universal motor controller is the primary product. Reference mechanisms demonstrate and challenge it. The engineering framework supports all three activities through simulation, verification and sourcing.

Protect people, mechanisms and electronics through independent limits and predictable fault behavior. Then prioritize reliability, responsive physical interaction, useful measurements at low and high effort, broad compatibility, installed value, accessible setup, maintainability, efficiency and finally size. Evaluate added hardware by the physical difference it makes. Keep maximum speed secondary.

## Earlier studies and their priorities

**Commercial reproducibility · December 21.** A builder should know the complete checkout cost, what changes when a part disappears and which steps require skill. Prefer [common stock and swappable interfaces](docs/rev-d/COMMERCIAL.md) where they preserve independent protection and useful performance.

**Revision D · December 17, 2026.** Aim for a mechanism someone can assemble with a consumer printer, basic tools and commodity parts. Let geometry locate parts, commissioning explain errors and independent protection remain in control. Compare the cost of the whole working mechanism including failed builds and repairs. See the [owner's research targets](REV-D-PLAN.md).

**Owner direction · December 12, 2026.** A hand should be able to increase its grip gently and repeatably. A wheel should be able to catch a falling robot. Both should report what happened, at what instant, and how much authority remains. Design for personal robots and open development first. Maximum rpm is secondary.

Our product is a general-purpose actuator controller for balancing wheels, arms, hands, grippers, legs, multifunction appendages and experimental mechanisms. The first proposal centralized electronics. The [Revision C comparison](docs/rev-c/DECISION.md) favors the fixed end of the limb for the four-finger arm. Keep placement open for other mechanisms. Count every sensor, cable, cooler, protection device and shared service when comparing performance per dollar. There is no fixed price ceiling. Standardize the host experience and expansion points where useful.

**Mandatory protection and safe failure come first.** Then optimize, in order, predictable reliability, useful robotics performance, precise responsive torque and motion, installed cost, manufacturing and sourcing, extensibility, efficiency, ease of integration and diagnostics, weight, then size. An expense should buy a measurable result.

Success means predictable small torque changes in both directions, substantial short-term effort, transparent limits and a usable recording when something goes wrong. Establish what the joint actually delivered with instrumentation. Treat current-derived torque as an estimate. A powered controller alone cannot hold an unpowered limb. No human-safety claim follows from simulation.

[Requirements](REQUIREMENTS.md) distinguish these goals from proposed numbers. The [Revision C study](REV-C-PLAN.md) tests three example jobs across two ranges of effort. The number of physical variants remains open. The owner authorized architecture work and simulation. Earlier boards and all physical work remain on hold.
