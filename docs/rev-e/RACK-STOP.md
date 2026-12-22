# When the drive releases, the mechanism has milliseconds to catch the weight

**Treat support as part of the permitted job.** After a separate motion warning, all 160 simulated legs crossed 65 mm of travel with drive removed and no support. A proposed spring and damper caught 148 when they engaged after 2 ms, and only four at 30 ms. On **another 32 devices**, a revised support caught all 160 at 5 ms. Three impacts still exceeded the warning limit. These experiments specify what a support would have to do. They do not identify one that can do it.

[Interruption rules](RACK-STOP-TEST.md) · [Initial results](../../reve/evidence/rack_stop-summary.csv) · [Follow-up rules](RACK-BUDGET-TEST.md) · [42 choices](../../reve/evidence/rack_budget-summary.csv) · [New devices](../../reve/evidence/rack_budget_fresh-summary.csv) · [Explore the results](index.html#faults)

## A matched comparison changed the decision

The heavier [previous support targets](ARREST.md) were for a different mechanism. The [moving plate](TOE.md) now flexes under the foot. A too-stiff catch can drive the load back into the ground or leave it bouncing. A weak catch can use up the remaining travel. When the leg has already shortened by 46 mm, a 4 kN/m spring needs another 19.61 mm just to support 8 kg against gravity. That exceeds the available 65 mm total even before allowing for motion.

| First set, devices 13520–13551 | Overtravel | Held and settled | Also met the impact and plate limits |
|---|---:|---:|---:|
| Remove torque command and open all switches | 160 | 0 | 0 |
| 4 kN/m and 300 N·s/m at 2 ms | 12 | 148 | 144 |
| Same at 10 ms | 35 | 125 | 123 |
| Same at 30 ms | 156 | 4 | 4 |
| 12 kN/m and 440 N·s/m at 2 ms | 0 | 125 | 80 |

All 12 travel failures in the second row followed freezes at 120 ms. Seven had inadequate static room. Five exhausted their travel during motion despite room for eventual equilibrium. The stronger support avoided travel failure but exceeded the ground-force warning in 63 trials. A stopped motor, a leg within travel and a supported robot are three separate claims.

## Changing the spring helped more than chasing the last microsecond

The [search](../../reve/lab/rack_budget.py) simulated 3,360 continuations on eight separate devices. A 5.5 kN/m spring with 340 N·s/m damping caught 77/80 and won the tie on travel. No subsequent result affected that choice. At 5 ms the new 160 trials demanded up to **480 N, 679 W peak, 8.71 J including temporarily stored energy and 31.4 mm of stroke after engagement**. The maxima need not coincide. None of those values is a measured limit.

| After electrical cutoff | Held and settled by 400 ms | Also within warnings | Peak simulated support force |
|---|---:|---:|---:|
| 2 ms | 160/160 | 156/160 | 392 N |
| 5 ms | 160/160 | 157/160 | 480 N |
| 10 ms | 159/160 | 156/160 | 574 N |
| 15 ms | 137/160 | 134/160 | 632 N |
| 20 ms | 98/160 | 96/160 | 663 N |
| 30 ms | 17/160 | 16/160 | 646 N |

At the same 2 and 10 ms delays, the earlier support caught 154 and 142 on this population. At 10 ms the revised support still lost device 13659 after a 58 ms freeze. The static prediction left 6.44 mm of room. The leg hit the end while descending. Three other misses all involved device 13669 and the same 328.62 N impact.

**The nominal result does not survive ordinary design uncertainty.** With +10% stiffness and −20% damping, captures fell to 126 at 2 ms and 111 at 10 ms. With +10% stiffness and +20% damping, 18 impacts exceeded the warning at 2 ms. Validate both the weakest and strongest response. These are separate stress cases. The 160 trials share 32 assemblies and five failure times. No population failure probability follows.

## Keep every joule across the cutoff

The [simulation](../../reve/lab/rack_stop.py) first reproduced all 250 fields from ten reference warnings. Its [state capture](../../reve/lab/rack_stop.hpp) stores the body, lower leg, moving sole, velocity of each, winding components, physical rotor and capacitor voltage from the end of the decision interval. The [observer](RACK.md) determines which interval to use. It sees only the two optical states and the shaft word.

The continuation uses the old passive bridge calculation with the [three-mass solver](../../reve/lab/toe.hpp), 480 µF, 3.5 mΩ equivalent capacitor resistance, an assumed 0.9 V drop on each of two conducting paths and 5 mΩ combined resistance. The support starts at zero spring strain after its delay. An ideal damper can act in both directions and absorb power immediately. Body speed must stay below 30 mm/s in magnitude with continuous contact for the last 40 ms. Static support must fit. Travel must remain between −5 and 65 mm. The earlier warning threshold is 327.54 N for the 8.35 kg reference load. Plate excursion is limited to 22 mm.

The first 160 warnings preceded all 158 quarter-turn crossings. In the final set they preceded 159/159. We kept the remaining trials. A fourfold reduction of step size changed no capture or warning classification in either the first 2 ms comparison or final 10 ms comparison. Peak terminal voltage changed by less than 6 mV, ground load by less than 0.0013 N and stroke by less than 0.00012 mm. Instantaneous support load moved by up to 0.62 N. Every continuation checks energy independently over the cut to 0.1 µJ mechanically and 0.01 µJ electrically, including numerical loss. Passing this check only establishes accounting within the model.

**Retain the power and support holds.** The initial local isolated link peaked at 42.49 V rounded up. Isolation discards the external cable from the model at cutoff. Current in that cable ranged from −4.22 to +1.14 A rounded outwards in the first set. Its [interruption stress](INTERRUPT.md), local shorts, common faults, [supply collapse](SAG.md), actual switching path, load attachment, deployment reliability, backlash, directionality, friction and real damper limits remain unresolved. No mechanical response time here is an accepted product rating.
