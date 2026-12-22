# A landing can hit hardest before the motor responds

**Choose reduction and foot compliance from impact as well as standing current.** In this one-dimensional simulation M83 at six to one and sixteen to one settled all 20 landings each. The larger reduction used 85% less winding energy but nearly doubled the worst ground force. In the hardest landing the ground force peaked in the 11.55–11.60 ms interval. The first positive request reached the winding controller at 12.10 ms.

## Success and impact tell different stories

[The frozen test](LAND-TEST.md) considers balance over the last 40 ms, compression, speed, contact, sustained effort and travel separately. The impact flag marks ground force above 327.5 N, four times the nominal weight. It is an experimental comparison. The 20 trials per row pair ten fresh installations at 0.60 and 1.20 m/s. Each has a variable floor, foot, lever, mounting, sensing, clearance, resistance and inductance. Encoder and motor variations come from the [moving drive](PUSH.md). All use the silicon stage and a fixed 42 V supply.

| Motor | Reduction | Settled | High impact | Settled without flag | Peak ground N | Winding J per trial¹ |
|---|---:|---:|---:|---:|---:|---:|
| D50 | 6 | 0 | 0 | 0 | 266 | 11.5 |
| D50 | 8 | 0 | 0 | 0 | 289 | 21.3 |
| D50 | 12 | 5 | 2 | 5 | 346 | 26.6 |
| D50 | 16 | 20 | 4 | 16 | 410 | 26.9 |
| D63 | 6 | 0 | 0 | 0 | 310 | 29.1 |
| D63 | 8 | 13 | 2 | 13 | 357 | 30.5 |
| D63 | 12 | 20 | 4 | 16 | 463 | 16.4 |
| D63 | 16 | 20 | 10 | 10 | 573 | 9.9 |
| M83 | 6 | 20 | 4 | 16 | 385 | 16.5 |
| M83 | 8 | 20 | 4 | 16 | 466 | 9.8 |
| M83 | 12 | 20 | 11 | 9 | 627 | 4.4 |
| M83 | 16 | 20 | 14 | 6 | 762 | 2.5 |

¹ Sum in [the table](../../reve/evidence/land_confirmation-groups.csv) divided by 20. A stop shortens the interval below 400 ms. Compare energy on complete runs. Only the motor winding is counted.

The [selection run](../../reve/evidence/land_selection.json) froze one spring and damping setting for each pair on 432 earlier landings. In [240 new trials](../../reve/evidence/land_confirmation.json) 158 settled, 55 raised the impact flag and 107 settled without it. Of 120 faster approaches only 29 did both, versus 78 at lower speed. There were 59 travel crossings and four measurement refusals close to the travel limit. Peak winding current was 61.99 A. Peak body reaction was 693 N. Brief generation reached 650 W and up to 6.02 J returned in a trial.

A larger gear multiplies a fixed motor torque, but the moving rotor opposes a change in joint speed by the **square** of the gear ratio. More of the falling body's momentum reaches the floor immediately. The worst M83 example had about 4.44 kg of reflected inertia acting between the two masses. For grip and dynamic legs, exposing this trade-off at setup matters as much as exposing motor current.

## Delay and stale data have different remedies

[The other 372 trials](../../reve/evidence/land_challenge.json) use the same chosen gains on a separate device. At 1.20 m/s eight of twelve settled with 0.10 ms command latency. At 5 ms one settled, at 10 and 20 ms none did. The 20 ms condition reached 1,263 N. A stiffer floor alone reached 868 N. Softening the floor to 20 kN/m reduced flags from three to one yet only one settled. At 1.68 m/s on the original floor five settled.

When the instrument declared 2 ms of age, the [local code](../../reve/controller/stance.h) rejected all twelve immediately. When a frozen reading claimed fresh data after 15 ms, **all twelve hit the travel boundary**. A missing reading and loss of power at 70 ms interrupted ten each. Two had already exhausted travel. The initial experiment stops there and credits zero successful load transfers. A motor command of zero cannot sustain a standing robot.

## Bound the claim independently

At 3.36 m/s the 8 kg body alone carries 45.16 J. A further 65 mm fall adds 5.10 J. The most favorable constant motor force at 60 A does only [36.99 J over that stroke](../../reve/evidence/land_selection-limits.csv). This rules out relying on motor work alone under that simplified force assumption. It excludes loss, floor deflection and other support. It does not bound a design with a separate energy absorber.

The [mechanical calculation](../../reve/lab/landing.hpp) integrates body and foot momentum with a unilateral floor. It checks gravity, kinetic energy, contact storage, damper heat and integrated work at each step. [Coupling](../../reve/lab/leg_axis.hpp) holds calculated motor torque for 50 µs. Predicted shaft motion inside the winding model differs from realized motion. The maximum accumulated absolute work difference was 2.03 mJ in confirmation, tracked separately in the energy check. Twelve mechanical substeps in place of one changed peak ground force by under 0.005% and total winding energy by under 0.071% in twelve paired challenges. Returned energy changed up to 4.32 mJ or 3.14%. This does not refine the 50 µs control period.

The rack is rigid and reversible. Gear drag is viscous. The model omits link geometry, body tilt, joint stops, slip, other legs, motor saturation and shared bus dynamics. Rotor and gear masses need measurements. These findings compare architectures without authorizing human contact, landing or powered tests.
