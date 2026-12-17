# Let the screws clamp and the edges locate

**A slotted mount deserves a trial even if the rest of the mechanism stays the same.** On 28,800 modeled starts, a two-pin mechanism cleared the combined geometric and component screen only 7.93% of the time. A seat with a relieved slot passed 71.61% with the same assumed builder errors. Adding take-up brought that to 75.58%. The model assumes a slot wide enough to clear the second fastener and a consistent side load against the locating surfaces. It says nothing about long-term wear at those surfaces.

This screen is a prerequisite. It does not include diagnostic decisions or proof of manipulation. Never quote these percentages as observed novice yield.

## Separate the potential benefit of fewer assembly mistakes

[Mechanism definitions](../../revd/assembly.py) · [comparison](../../revd/fit.py) · [all cases and margins](../../revd/evidence/assembly.json)

| Mechanism | Base scenario | Same exposed assembly rates | Same low error rates | No discrete mistakes | Higher shear | Wear scenario |
|---|---:|---:|---:|---:|---:|---:|
| Two pins, tied cable | 7.93% | 7.93% | 9.62% | 10.08% | 7.93% | 5.47% |
| Slotted, tied cable | 71.61% | 71.61% | 87.92% | 92.10% | 71.61% | 52.65% |
| Slotted, take-up | 75.58% | 75.58% | 92.69% | 97.10% | 75.58% | 74.02% |
| Captive pivot | 95.35% | 77.80% | 95.35% | 99.86% | 95.35% | 94.37% |
| Captive thin guide | 65.56% | 53.49% | 65.56% | 68.70% | 0.11% | 65.56% |
| Wider steel cassette | 95.35% | 77.79% | 95.35% | 99.85% | 95.35% | 94.37% |
| Mirrored guide | 95.35% | 77.79% | 95.35% | 99.85% | 71.22% | 94.37% |
| Printed guide | 55.90% | 55.90% | 68.57% | 71.90% | 42.99% | 54.67% |
| Printed rack, wide guide | 90.95% | 76.39% | 90.95% | 94.97% | 90.95% | 77.80% |
| Remote cable | 94.60% | 77.17% | 94.60% | 99.07% | 94.60% | 80.12% |

The base scenario assumes captive sleeves and keyed plugs reduce errors. The middle columns force the same error opportunities for all architectures, except the rack has no tendon to misroute. Counting an absent task as eliminated is a physical hypothesis. The error rates are unmeasured. For instance, tripling base error rates drops the wider cassette from 95.35% to 87.55%. The wider and mirrored supports have different [stability and motion risks](LEAVES.md) despite equal rounded base results. A strong average cannot resolve that distinction.

## Model an entire builder's shop

Generate 600 robots with 48 axes each, seed 238815374. The [sampler](../../revd/shop.py) draws separate random streams for each cause. Within a robot, share one observed setting for both axial measurements on 6 mm holes. Pick two distinct holes per actuator from that plate. Independently draw an outside-dimension setting and condition the three external dimensions on its published means and standard errors. These experiments sampled different objects. [Printing evidence](PRINT.md) limits how far their statistics can transfer.

Use common shop and individual normal draws weighted by square roots of variance fractions. For example, the clamp torque shares 40% of log variance and motor friction shares 30%. Draw strip thickness errors within supplier bounds using a normal cumulative distribution with shared latent variance 80%. Shared assembly difficulty scales the discrete error rates together. Keep material, print and motor draws through reassembly. Renew assembly-specific errors such as seating, screw preload and cable installation. One cohort's underlying draws follow every mechanism in the table. The service column changes wear only. Use the separate maintenance experiment for reassembly.

## Which physical assumptions drive the result?

- **Registration.** At 30 mm nominal spacing scale the pitch by the observed long-axis error, plus an assumed 50 µm local standard deviation. A pair of holes with 110 µm diametral clearance each cannot accommodate a 140 µm pitch error. Demand 20–200 µm clearance for two locating pins. A relieved slot tolerates 750 µm longitudinal mismatch. The cassette uses three edge stops and larger holes for clamping. [Carr Lane's pin guidance](https://www.carrlane.com/engineering-resources/technical-information/manual-workholding/locating-devices/locating-pins) illustrates why relieving one direction helps.
- **Clamping.** Assume 0.10 N m median torque on a 3 mm screw, nut factor 0.20 and log deviations 0.34 and 0.22 respectively. The simple clamp estimate is torque divided by diameter and nut factor. The nominal result is 167 N. A metal compression limiter bypasses excess force around the plastic after seating. See [SPIROL, design guide pp. 1–2](https://www.spirol.com/assets/files/cmpl-compression-limiter-design-guide-us.pdf). The model uses an assumed 24 mm² plastic contact and 1.4 GPa effective compressive modulus. The 30 or 55 N lower screens represent keeping seats engaged, and the 432 N plastic limit corresponds to 18 MPa. These are design screens, not tightening instructions or validated fastener limits. Compare softer and harder clamps in the evidence.
- **Transmission.** Evaluate a tied opposing line, remote routing, captured return tension and a rack. A 0.65 N nominal return tension has 0.32 N assembly deviation on the tied version and 0.075 N with take-up. A tensioner keeps line on the spool. It cannot remove gear play. [Shadow's motor unit](https://shadow-robot-company-dexterous-hand.readthedocs-hosted.com/en/2.2.4/user_guide/md_motor_unit.html) distinguishes those functions. [Yale OpenHand's assembly instructions](https://www.eng.yale.edu/grablab/openhand/model%20t42/Fabrication%20-%20Model%20T42%201.0.pdf) illustrate routing and anchoring tasks. Reject preload outside 0.08–1.5 N, lost stroke over 0.47 mm or conversion errors over 6%. The rack uses its own interference and backlash calculation.
- **Guidance.** Compare a 35 mm pivot, a nominal 0.50 mm printed leaf pair, metal supports and a mirrored stage. Screen the [steel strips](LEAVES.md) at 1.765 N compression and challenge at 2.65 N. Keep guide rate between 20 and 220 N/m to stay in the controller study range. Use 1.5% strain as a printed-material sensitivity bound, with a 2.5 GPa nominal modulus. Wear reduces that modulus and increases slack and friction. [PLA tests](https://www.mdpi.com/1996-1944/15/10/3509) motivate including relaxation. The wear scenario is uncalibrated and has no duration assigned.
- **Sensing and contact.** [Phidgets 3132_0](https://www.phidgets.com/?prodid=223) lists 780 g capacity, 390 mg maximum hysteresis, 39 mg/°C zero effect, 800 µV/V nominal output and ±800 nV/V output error. The latter implies just ±0.1% if interpreted literally. Add 0.5% assumed installation and electronics standard deviation, offset, clamp coupling and tilt. The published error is not installed accuracy. Test substitution, load bypass, force sensor location and incorrect polarity separately. Model [cast material](RUBBER.md) and height as common and local factors. Reject backing compression above 58% or a knee over 0.60 mm as out-of-study shapes. Even 25–58% is extrapolation.
- **Limits.** Require 8 mm clear motion inside a proposed 8.65 mm stop, the spring stress screen, modeled motor constant, friction and resistance bounds, and all required connections intact. The [ten original manipulation jobs](../rev-c/force/affordable/PROTOCOL.md) retain their own 8 mm limit. Assembly limits are experimental. The evidence includes both overlapping failures and losses in a fixed check order.

The [coupling code](../../revd/coupled.py) replaces the old manufacturing spread with the new build parameters. It retains the original challenge surfaces and force controller. A measured motor constant or stiffness can change the simulated plant without changing firmware constants. The assembly screen does not verify a 45 mm force sensor fits on a compact hand, a cable can survive repeated bending or a shared power source can supply a simultaneous catch. Those are unresolved.
