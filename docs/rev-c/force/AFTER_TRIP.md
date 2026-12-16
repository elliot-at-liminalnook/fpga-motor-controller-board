# The hand can keep falling long after both drives stop

**Keep independent support and follow the hand until its motion settles.** After a simulated wrong retreat in open space, the same paired cutoff allowed a 1.85 mm drop with fast brakes and 94.69 mm with slow brakes. Looking only at the first 120 ms would have missed another 32.5 mm. These are consequences of the chosen mechanical model. They set no allowable stopping distance.

## Contact can worsen after removing power

The [permission experiment](PERMISSION.md) starts both arms from horizontal under the same short reach. At 139.50 ms the trial either delivers a contact observation or substitutes a fault. The independent observer compares that update and can withdraw permission. The drives have time to begin acting on the wrong request. The main model uses 100 µs from the start of the bad update to both drives off. This is an assumed delay.

| At the 24 mm obstacle | Paired stop on that decision | Peak simulated contact |
|---|---|---:|
| Both hear contact and retreat | No | 8.87 N |
| Only the drive hears it | Yes | 12.51 N |
| Only the observer hears it | Yes | 12.56 N |
| Both miss it | No | 16.45 N |

The power cut removes the active pullback. The moving hand still compresses the obstacle. A lower impact requires a different approach speed, mechanics or independently reliable contact response. Reducing the contact peak by letting an untrusted drive run longer could increase other hazards.

## Keep detection and interruption separate

[Thirty-nine cases](../../../revc/force/evidence/policy_fault.csv) exercise the observer with both simulated processors, their raw sensing, flexible mechanics and a common veto. A reversed shoulder or elbow, 0.5 A insertion, corrupted report, wrong session, expired grant, stale sample, lost permission and simulated calculation starvation all withdrew authority. A 0.2 mA change remained inside the encoding tolerance. A shared false hand observation fooled both calculations.

| Delay from false withdrawal in free space | Peak shoulder winding current after the event | Maximum hand displacement after cutoff |
|---:|---:|---:|
| 50 µs | 3.50 A | 1.84 mm |
| 100 µs | 3.67 A | 1.86 mm |
| 150 µs | 9.91 A | 1.91 mm |
| 300 µs | 17.89 A | 2.16 mm |
| 550 µs | 19.18 A | 2.45 mm |

The sweep changes the interruption time after the same wrong request. It keeps the original electrical response. The first rejected report is already formed. A design that can block the next pulse before publication would require its own scheduled test. See the [time series](../../../revc/force/evidence/policy_fault_traces.csv) for requested, permitted and mean winding current.

Two historical shoulder stops left the elbow moving. In the faster 68 ms lift, maximum displacement fell from 133.42 mm with one axis remaining active to 1.96 mm with a paired cutoff. In a sweep into the obstacle, it fell from 24.75 to 9.43 mm. The score starts at the injected event for one-axis continuation and at shared cutoff 150 µs later for paired shutdown. The sweep had already reached 15.82 N. A second stop cannot undo that impact.

## Continue observing after permission expires

Eight [extended runs](../../../revc/force/evidence/policy_rest.csv) reproduce the overlapping travel and cutoff from the short experiment. The simulation then continues with both drives off. It checks the original shaft energy balance, confirms shutdown through the end and forbids a longer permission. The table shows **maximum vertical drop** relative to the instant power is cut. The final position can differ after a rebound.

| Free-space support model | 20 ms | 60 ms | 120 ms | 300 ms | 500 ms | Cumulative brake work at 500 ms |
|---|---:|---:|---:|---:|---:|---:|
| Fast | 0 | 1.85 | 1.85 | 1.85 | 1.85 | 0.021 J |
| Slow | 0 | 10.78 | 62.18 | 94.69 | 94.69 | 2.228 J |

Distances in mm. In the slow run the low point came 160.45 ms after the cut. The hand still moved within the final 5 ms window. None of these records certifies a settled load or the structural strength of a support.

The [inherited brake assumptions](../CUT-SCAN.md) use the [tabulated timing](../../../revc/reference/brakes.csv) multiplied by 1.2, a 3 ms feed delay, 70% torque credit and 90% transmission efficiency. The shoulder torque starts rising after 25.5 ms and reaches its ceiling over 15 ms in the fast model. The slow model starts after 115.5 ms and rises over 75 ms. The elbow has its own timing and both joints have a reserve path. The [flexible transmission](../FLEX-ARM.md) retains clearance, spring energy and shaft motion.

Extending the feed delay to 11 ms in the fast case raises the maximum drop to 3.94 mm. Refining the integration from one to two steps changes the fast result by 0.0019 mm. Removing all four brake torques predicts 424 mm descent and large continued motion. That excursion exceeds the useful range of a model without joint stops, cables or collisions. Treat it as loss of support.

The experiment uses the host observer to trigger the simulated cutoff. The separate hardware logic replay tests admission rules. Neither demonstrates a physical brake driver, a certified stop, freedom from shared failure or support after a shaft breaks. Keep those [verification gates](../../../VERIFICATION.md) open.
