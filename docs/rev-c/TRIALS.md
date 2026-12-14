# A controller must earn its place on the robot

**Compare the outcome at the joint and the cost of getting it there.** Protect a loaded limb first. Then compare the ability to change force smoothly, arrest motion, sustain effort and coordinate with other joints. No option can compensate for an uncontained failure by scoring well on cost.

## Fix the comparison before seeing the results

The [owner's priorities](../../PRODUCT-VISION.md) and [requirements](../../REQUIREMENTS.md) govern. The P and H letters below identify task examples. They do not require separate products. Current is the peak amplitude of a balanced phase sinusoid or the equivalent length of the rotating current vector. Also record the largest instantaneous winding current. Derive torque from the specified motor model and scores from separate physical states. Never report a current estimate as measured output torque.

| Job | Compare under the same conditions | What can rule a design out |
|---|---|---|
| Finger and light joint | ±5 mA changes, both directions across zero, holding load, contact with a spring, force overshoot and low-frequency noise | A dead zone larger than the command, unstable contact or loss of position information |
| Intermediate arm | Same motion, gearing, inertia, gravity load, load steps, shared cooling and power budget | Uncontrolled motion during a supply or feedback loss |
| Balancing or loaded joint | ±50 mA changes, 30 A continuous target, 60 A peak target, rapid reversals, speed and torque saturation | Unsafe peak switching, excess temperature, premature trip, lack of independent support |
| Whole robot | 24 and 48 axes, command deadlines, coincident braking and loss of communication, power or cooling | A common failure that drops two indispensable supports, or no way to absorb braking energy |

Use the [three synthetic parameter sets](../../revb/profiles.json) as a baseline. Compare candidates on the same bus and load first. Treat voltage changes, extra inductance, a different motor or gearing as separate system options. For a non-sinusoidal current, integrate the winding loss at each instant. Include terminal, cable and auxiliary losses at the same load. Report short event energy and steady heating separately.

The proposed targets are zero-region errors of 2 mA for the finger example and 20 mA for the heavy case plus 0.5% of reading. The proposed current-loop limits are 1 kHz bandwidth, 45° phase margin, 15% overshoot and 50 µs from sample to applied command. They are review criteria. A duty sweep or a short pulse cannot prove thermal equilibrium. Disclose unmet targets and uncertain parameters.

## Compare genuinely different architectures

1. A compact drive per motor, beside the actuator or in central service trays. Compare commercial and custom microcontroller implementations. Count harnesses, sensor interfaces, communications and added protection.
2. Centrally mounted two-axis drives. Compare isolated sensing against synchronized local conversion, and programmable logic against motor-control microcontrollers. Use the preserved Revision B design as the reference only.
3. A regional bank with shared timebase, power handling and processing. Keep per-branch protection, redundant support and independent turn-off. Price the additional failure containment.
4. Alternatives that change the electrical limits. Compare a lower-voltage precision bus, additional series inductance, interleaved or multilevel switching where appropriate, and a different switching frequency. Count the cost of each extra current path, failure mode and matching requirement.

Compare viable combinations and eliminate infeasible ones explicitly. A faster clock, wider data word or higher voltage needs a demonstrated benefit. A commercial option with an undisclosed delay has an unknown delay. A proposed custom drive with unverified circuitry carries equivalent uncertainty.

## Judge claims by the evidence

- A hardware limit applies only to the stated part and conditions. A design proposal needs independent checks and an explicit test that can falsify it. A component count, bill estimate or simulated result is never a supplier quote or a measurement.
- Check the same commands through the executable controller and an independent plant. Validate with hand calculations, edge cases and refined integration. Seed phase, direction, sign, pin, latency and arithmetic defects. Keep any missed detection visible.
- Compare the installed robot including protection, storage and braking, controllers, conversion, cooling, sensors, wiring, assembly, test and service. Show sensitivity to demand, production volume and unknown quantities. Rank common failures by consequence and exposure. Do not invent probabilities.
- Report normal duty, optional peak, survivable shutdown and unsupported conditions separately. State what would change the preferred design. Keep all physical gates closed.
