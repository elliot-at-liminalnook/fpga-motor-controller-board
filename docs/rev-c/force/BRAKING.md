# Change how hard the shoulder brakes after a collision

**Keep the original shoulder current limit for the approach. Once the tool touches something, bring in shoulder braking gradually and let the elbow respond immediately.** In 32 new simulated collisions that change plus a 2 mm pullback kept both drives enabled, avoided the travel limit and cleared the obstacle every time. The original response with this tool managed all three in five runs.

Both designs still hit with essentially the same force in the first millisecond. This is an unexpected-contact strategy for the [floating tool](FLOAT.md). It does not make a fast approach suitable for a delicate touch.

## A full stop command can prevent a controlled stop

The original 2 kHz position task sees contact and immediately tries to pull back. Near the middle of the fastest motion, the shoulder request changes from about +4 A to −40 A. The rotating motor and the joint cannot change speed together instantly. Their angle difference exceeds the original protection threshold. Both drives switch off. The arm moves on through the space behind the tool while the mechanical brakes engage.

I changed the command **after contact only**. At each half-millisecond update the shoulder may request 1 A more braking than the previous negative request. A positive request starts this calculation at zero. A command to ease off can act immediately. The elbow keeps its original limit of 30 A. The trajectory still starts braking at the first qualifying sample. The 1 A step and the 2 mm withdrawal apply only to this direction and arm. The independent command observer implements the same mandate from its own history.

[52 initial comparisons](../../../revc/force/evidence/brake_path.csv) kept approach, sensor, obstacle and current limits fixed. At 24 mm, limiting all shoulder braking to 20 A avoided shutdown. At [12 mm](../../../revc/force/evidence/brake_panel.csv) that setting tripped. Ramping the shoulder by either 1 or 2 A per update worked at all five calibration positions. Slowing both motors together increased the required travel.

## A longer pullback clears what a softer stop misses

The [first 32 varied cases](../../../revc/force/evidence/brake_stress.csv) revealed another problem. With a 0.5 mm pullback, either ramp avoided all shutdowns but left force on the object at the end of 12 runs. We increased withdrawal to 2 mm and chose the 1 A ramp because its largest shoulder discrepancy across those conditions was 2,156 electrical codes versus 2,492 with the 2 A ramp. Protection still trips above 2,548. We then tested the combination on [32 additional cases](../../../revc/force/evidence/brake_clear.csv).

| Contact response with the same floating tool | Shutdowns | Reached 8 mm stop | Active and clear for final 10 ms, with travel left | Median peak | Median force impulse |
|---|---:|---:|---:|---:|---:|
| Development, immediate brake, 0.5 mm | 29/32 | 27 | 3/32 | 26.06 N | 0.858 N·s |
| Development, 2 A steps, 0.5 mm | 0/32 | 0 | 15/32 | 13.08 N | 0.083 N·s |
| Development, 1 A steps, 0.5 mm | 0/32 | 0 | 15/32 | 13.08 N | 0.086 N·s |
| Development, 1 A steps, 2 mm | 0/32 | 0 | 32/32 | 13.08 N | 0.071 N·s |
| New cases, immediate brake, 0.5 mm | 27/32 | 23 | 5/32 | 25.69 N | 0.953 N·s |
| New cases, 1 A steps, 2 mm | 0/32 | 0 | 32/32 | 12.98 N | 0.078 N·s |

Impulse is the area under the contact force over time. It measures how much momentum the tool could transfer to a free object. Here the barrier stays fixed. The [timeline check](../../../revc/force/brake_read.py) verifies matching observations and motion up to the response, including every retained signal. Across the new pairs the first millisecond peaks differed by less than 0.000003 N. The bigger reduction came from preventing the second strike against the travel limit. The largest overall peak fell from 82.63 to 26.26 N.

The [paired records](../../../revc/force/evidence/brake_read.csv) vary the obstacle between 10 and 36 mm, stiffness between 5 and 75 N/mm and sensor delay through 1.5 ms plus sample time. They also vary damping onset, transmission, supply, gain, offset, tool load and moving mass. The arm expects a 150 g tool and carries between 50 and 250 g. These are generated challenges, not measured distributions. Contact occurs during one upward motion from the same pose. The 142 ms run ends with at least 19.65 ms clear in every new shaped run. This says little about motion after later gravity or brake failures.

## The independent stop still needs space

Four deliberately wrong braking settings failed the [independent comparison](PERMISSION.md) on their first changed command. A 0.1 mA difference stayed within the signed encoding tolerance. Copying the drive's command into its own observer missed the wrong shoulder action. The shaft check still stopped both motors 4.05 ms later. A common blind contact reading passed the command check. This comparison uses the host observer and two emulated motor controllers. The earlier timing results do not cover the new shaping arithmetic.

An early veto in the nominal 24 mm test used **15.58 mm** behind the tool, even with the simulated fast brakes and a 100 µs shutdown interval. That test had 16 mm available. The 8 mm travel used for the paired comparisons covers the tested controlled stops only. Do not size an emergency stop from those results. Independent support and tests of the entire stopping path remain necessary.

Three more cases rule out adopting the new settings as general limits. A 4 ms sensor delay left 0.82 N at the end. A shared missing reading left 2.08 N. Increasing gear clearance to 0.12° caused a shutdown on the return. At 24 mm, doubling the integration resolution changed the nominal peak by less than 0.0001 N and the final gap by less than 0.004 mm. [Rebuild these cases](../../../revc/force/README.md#replay-the-shoulder-braking-changes).
