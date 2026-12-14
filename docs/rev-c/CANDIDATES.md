# The motor, drive and power distribution are one decision

**Test whether we can use a smaller power stage without sacrificing the joint's force or speed.** Compare the same motor first. Then vary the winding, gearing, location of the drive and battery. A job made easier by a different motor must still appear as a separate result from the owner's 30 A continuous and 60 A peak controller target. The [common trials](TRIALS.md) define how to score the job.

## Five implementations have different ways to fail

All choices keep an independent stop, a supervised power source, signed supply metering, a way to absorb returning energy and separate mechanical support on loaded joints. The word *independent* means the required function still works with the stated failed part. Separating code on one processor does not establish independence.

| Proposal | Where power and control live | Why it could win | What would rule it out |
|---|---|---|---|
| Buy a servo per motor | A commercial drive near each motor or in a central tray, with an external sensor and power supervisor | Known purchase price, short route to testing, one spare part for many joints | No independently verifiable stop path, inadequate feedback, timing or access to diagnostic data, excessive added hardware |
| Build a drive per motor | One local motor-control microcontroller, three in-line current measurements, separate analog cutoff and local sensor capture | Short high-current motor wires, failure usually affects one joint, simple replacement | Too much heat on a limb, too many connectors, excessive network or independent supervisor cost |
| Central pair | Two bridges on one serviceable carrier. A shared processor or programmable logic handles simultaneous samples, fast calculations, timing and records. Separate gate disables and metering | Fewer links and coolers, synchronized measurements, accessible service | Motor cables waste too much energy, or adjacent faults and shared logic take out both supports |
| Regional bank | Four replaceable single-axis power stages beside a common timestamped gateway and energy bus. Test local current control against one shared controller. Each stage must handle a stale gateway or a lost clock | Shorter power paths than a central cabinet, fewer long sensor cables and controller links | A missing connector can drop the whole region, storage or quiet sensor inputs are inadequate, or the gateway adds unsafe delay |
| Held B reference | Two centralized bridges, isolated current bit streams, plug-in programmable logic and a common stop circuit | An actual design with known costs and interface evidence | [Open engineering failures](../../board/rev-b/HANDOVER.md) preclude release. Preserve both its demonstrated strengths and its missed faults |

The [motor and gearbox study](ACTUATOR.md) identifies which load changes merit separate tests. The [commercial screen](COMMERCIAL.md) gives the first real cost alternative. Use the whole installed machine to compare. Count a shared item once, count each branch item per branch, and include equipment required to replace an unavailable function. Report the cost of an infeasible design separately.

## Change only one physical constraint at a time

| Choice | Controlled comparison | Evidence needed |
|---|---|---|
| Motor | Same joint torque, speed, inertia and duty. Then change turns or reduction ratio | Motor loss, required voltage and current, precision, reflected inertia, motor and gear speed |
| Voltage | Same winding on a common bus and separate low-voltage supply | Lowest supply under load, highest during braking, cable resistance, power conversion and stored energy |
| Power switches | Two levels per phase, then faster switches, extra inductance, interleaving or three levels | Winding ripple, loss, additional current paths, shutdown energy and cost of a credible fault |
| Feedback | Isolated one-bit streams, synchronized analog conversion or low-side sensing | Valid samples at both voltage limits, delay, zero drift, common switching noise and independent overrange coverage |
| Computing | One processor per joint, a shared motor processor, programmable logic or a split between them | Deadline and failure containment with recording, sensor faults and live traffic. Test the implemented path separately from estimates |
| Placement | Change the cable lengths, moving mass, loop inductance and repair unit | Price by quantity, cooling, wire heat and mass, connectors, common losses, service and manufacturing tests |

## The decision needs a way to change our minds

Keep a candidate if it wins at least one meaningful job or remains a plausible choice under an unresolved input. State the crossover that would reverse a preference. Eliminate a proposal from a specific job if a credible fault cannot be contained. A simulated margin or a lower price cannot override a protection failure.

The [C plan](../../REV-C-PLAN.md) authorizes design exploration and offline verification only. These are hypotheses. None commits a circuit, layout, component order or physical test.
