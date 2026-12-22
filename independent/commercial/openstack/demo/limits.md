# How far two findings reach

Made by `demo/limits.py`, 2026-12-22 04:09 UTC. **Simulation only, short model, one nominal unit.**

## Slips of other sizes

The knee motor's angle sensor slips in mid swing. The program stops the robot when a joint reads more than 0.06 rad from its target. Each run was watched for 2 s after the slip.

| Slip at the motor | Torque that still points the right way | One knee | Leg | Furthest the knee was off target while driven |
|---:|---:|---|---|---:|
| 0.1 rad | 76% | **never noticed**, stays 20 mrad off | **never noticed**, stays 19 mrad off | 27 mrad |
| -0.1 rad | 76% | **never noticed**, stays 2 mrad off | **never noticed**, stays 3 mrad off | 10 mrad |
| 0.2 rad | 17% | stopped after 121 ms | stopped after 155 ms | 88 mrad |
| -0.2 rad | 17% | stopped after 137 ms | stopped after 91 ms | 44 mrad |
| 0.3 rad | -50% | stopped after 65 ms | stopped after 49 ms | 21 mrad |
| 0.45 rad | -100% | stopped after 25 ms | stopped after 15 ms | 8 mrad |
| 0.9 rad | 100% | stopped after 1 ms | stopped after 1 ms | 8 mrad |

The motor has 7 pole pairs, so a slip of 0.45 rad is half an electrical turn and reverses the torque: cos(7 x slip). A full electrical turn, 0.90 rad, leaves the torque right and shifts the reading by 0.1 rad, which the guard sees at once.

## Why the knee pushes less inside a leg

| Gears | One knee | Knee in a leg | Ratio |
|---|---:|---:|---:|
| as built | 9.3 N | 2.9 N | 0.31 |
| no friction | 8.9 N | 3.3 N | 0.37 |
| no play | 10.6 N | 5.3 N | 0.50 |
| neither | 10.2 N | 5.8 N | 0.57 |

With the hip's drive and gear 5 times stiffer the leg still pushes only 5.1 N.

**Against springs worked out by hand**, friction-free gears and a smooth pad:

| | One knee: simulated, by hand | Leg: simulated, by hand |
|---|---:|---:|
| no play | 11.34 N, 11.09 N | 5.48 N, 5.51 N |
| with play | 9.72 N, 9.47 N | 3.18 N, 3.06 N |

Each gear's 5.8 mrad of play is used up in full. The leg hangs on one side of the gap when the drive takes its zero, and pushes from the other.

**The ratio belongs to one depth of press.** Gears as built:

| Knee target | Past the pad | One knee | Knee in a leg | Ratio | Time at the torque ceiling, knee / leg |
|---:|---:|---:|---:|---:|---:|
| 0.42 rad | 7 mm | 3.4 N | 0.0 N | 0.00 | 0% / 0% |
| 0.44 rad | 13 mm | 9.3 N | 2.9 N | 0.31 | 0% / 0% |
| 0.46 rad | 20 mm | 13.0 N | 5.6 N | 0.43 | 38% / 0% |
| 0.48 rad | 26 mm | 13.4 N | 7.1 N | 0.53 | 41% / 35% |

A joint at its ceiling more than 5% of the time is outside the short model's trusted range.
