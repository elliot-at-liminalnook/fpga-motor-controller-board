# A brake that holds a standing load can miss a moving one

**Require support where the load acts.** Among 112 new simulated supply interruptions during a landing, 73 brake and motor combinations had enough nominal static torque. Only 20 captured the shaft before the end of its travel. None met the original settling test. A motor brake acts through the transmission. It cannot carry the load across a broken shaft.

[Design of the test](HOLD-TEST.md) · [earlier hinge comparison](../rev-c/SUPPORT.md) · [separate support paths](../rev-c/LOAD-PATH.md) · [assumed spring and damper](ARREST.md) · [all results](../../reve/evidence/holding.json)

## Give the brake its weight and its response time

The [Mayr operating instructions](https://mayr.com.sg/wp-content/uploads/2025/03/b.8981_Cobot.en_.pdf) for the ROBA-servostop Cobot 8981.29_01, dated 15 November 2022, give dimensions, speed-dependent torque and switching information on pages 15–19. The listed engagement times are cold means under specified switching conditions. The manufacturer limits emergency use. A repeated landing cannot rely on emergency friction work.

Every row below loads four new assemblies of four motor and gear pairs with the brake's mass and inertia. The same joints run with every size. Drop the 42 V drive at 15 ms during a 1.20 m/s landing. The brake starts to develop torque after the first time shown and reaches 90% of nominal at the second. Each count is out of 16 attempts. Static sufficiency assumes an intact coupling and the full published nominal torque at rest. Capture requires no travel stop, compliance with the work and speed comparisons, and continuous lock for at least the final 40 ms.

| Size | Nominal N·m | Mass g | Power to stay released W | Response / 90% ms | Static | Captures | Peak ground force after cut N |
|---|---:|---:|---:|---:|---:|---:|---:|
| 40 | 0.23 | 110 | 2.3 | 10 / 15 | 0 | 0 | 277 |
| 50 | 0.50 | 170 | 3.2 | 10 / 15 | 0 | 0 | 336 |
| 60 | 1.40 | 260 | 4.7 | 10 / 15 | 9 | 0 | 417 |
| 70 | 2.70 | 430 | 5.9 | 15 / 20 | 16 | 0 | 562 |
| 80 | 4.00 | 520 | 6.7 | 15 / 20 | 16 | 6 | 684 |
| 90 | 6.00 | 670 | 8.0 | 20 / 30 | 16 | 4 | 871 |
| 100 | 9.00 | 810 | 9.3 | 20 / 30 | 16 | 10 | 969 |

A larger brake can have less time left to act. Size 90 captured fewer than size 80 in this small panel. Size 100 has the same delay as size 90 but applies more torque. The table ends when travel runs out, so a small force can mean an unmodeled collision. The four motor pairings were D50 at 16 to 1, D63 at 12 to 1 and M83 at 6 and 8 to 1. They captured 10, 8, 0 and 2 of their respective 28 power interruptions.

Even when power stayed on, 98 of 112 [ordinary landings](../../reve/evidence/holding-starts.csv.gz) settled. With size 40, 16 of 16 settled and mean winding energy was 19.6 J. At size 100, 12 of 16 settled and mean energy rose to 22.8 J, before the brake coil. Four size 80 units alone add 2.08 kg and 26.8 W plus driver losses. Simultaneous release can call for 242.4 W at 24 V during the listed 140 ms overexcitation. The modeled drive supplies neither this dedicated circuit nor proof of brake engagement. A quoted motor current cannot settle this installation choice.

## A change in timing reversed the apparent margin

The [matched fixture](../../reve/evidence/holding-groups.csv) uses twelve motor and gear choices with each of the seven sizes. It is separate from the 112 fresh trials. Of 84 nominal early interruptions, 12 locked within travel. At the stipulated 90 °C torque factor only six did. Adding 5 ms of delay alone left four. Stretching times by 50% left two. Combining the three penalties left zero. Erasing all delay hypothetically gave 39. A 75% increase in torque gave 31 and raised peak ground reaction from 957 to 1,025 N.

Across 1,452 simulated continuations no event exceeded the associated single-event work or speed figure. That arithmetic cannot establish repeated use, reaction strength, contamination tolerance or actual friction. The [raw ratings](../../reve/reference/cobot.csv) record 25–350 J versus 10.58 J maximum modeled friction work. In 26 runs the model entered the first speed derating region. Reaching neither energy nor speed limits still allowed collapse.

In the fresh panel, a lying compression measurement at 15 ms caused 112 local votes. Nineteen locked after the additional detection and shutdown delays. A supply interruption at 250 ms left 68 brakes locked but only two of 112 mechanisms met the body settling test by 400 ms. Late loss is a different event from planned parking. See the [longer motion check](AFTER-TEST.md).

## Separate rotation from movement

The [dry-friction solver](../../reve/lab/shoe.hpp) resolves sliding, a stop inside a time interval, sticking at the required torque and subsequent release. It checks each mechanical step against the [power-off winding solver](../../reve/lab/heave.hpp). The torque ramp and hard coupling are assumptions. The brake is attached to the motor shaft and its mass travels with the body. Winding current decays through a passive bridge. A broken shaft, free play, and release circuit failures remain separate concerns. In 84 paired refinements the largest changes were 2.84 µm in maximum stroke, 0.015 N in peak ground force and 0.15 mJ in work. No travel or lock outcome changed.

For a controller profile that can carry a person or an indispensable load, keep setup blocked absent independent evidence of support. Require established static load transfer, a bounded dynamic case, independent checks of actual engagement and a path that survives common failures. [SAF3](../../REQUIREMENTS.md) remains open. These are model comparisons with no recommendation to buy, build or operate this mechanism.
