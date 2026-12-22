# A repeated position can betray a stalled reader before torque reverses

**Updated speed check.** Of the 748 cases below, [712 also satisfy the primary reader speed screen](RATING.md). The original late decision remains in that set.

**Compare new position words against the distance traveled on a second sensor.** The first [FPGA monitor](MONITOR.md) could wait too long for the two estimates to diverge. The proposed software check starts sooner when an absolute reader sends exactly the same angle, or just alternates between two neighboring values. It can withdraw permission. It cannot authorize motion.

## A small command can conceal a large tracking error

The [earlier cases](../../reve/evidence/travel-exposed.csv) and [new M83 case](../../reve/evidence/travel-drive.csv.gz) use the same 60 kHz drive. A frozen rotor angle at period 1200 left a small current request in effect. As the rotor moved, the controller's notion of which way to push rotated out of step. Waiting for a large absolute discrepancy allowed a whole pulse in the wrong direction.

| Motor and device | Current request magnitude | Original alarm | Added alarm | First reversed period if left on | Head start |
|---|---:|---:|---:|---:|---:|
| MAD 8318, 6005 | 1.1 A | 1209 | 1203 | 1209 | 100 µs |
| M83, 6007 | 1.5 A | 1212 | 1203 | 1212 | 150 µs |
| M83, 6507 | 1.5 A | 1211 | 1206 | 1211 | 83 µs |

Count the entire period containing the alarm as energized. This leaves 5, 8 and 4 more full periods respectively after the alarm period. The comparison replays the recorded inputs up to denial. The [separate cutoff experiment](WITHDRAWAL.md) explains why voltage, current and torque can persist after a stop.

A slowing [wheel on device 5510](../../reve/evidence/travel-exposed.csv) took 13.77 ms to signal a problem. Five counts reduced that to 2.62 ms. The integral of absolute torque between failure and the prospective cutoff fell from 38.99 to 7.57 N·m·ms. This measures exposure, including any useful torque. It does not measure impact or injury.

## Thresholds trade missed movement for unwanted stops

The [first search](MOTION-WATCH-TEST.md) tried 192 combinations of code tolerance, allowed movement and delay. On 3,072 healthy synthetic traces, 92 combinations caused no false alarms. The [selection](../../reve/evidence/motion_watch.json) used a 4/65,536 turn tolerance, two optical counts and 31 periods of delay. It missed 230 of 2,944 moving freezes. The follow-up used different devices at each step. These are paired comparisons **within** a row.

| Study | Finding |
|---|---|
| [Ordinary challenge](../../reve/evidence/hold_motion-groups.csv), 5800–5831 | No false alarm on 8,192 traces. Missed 451/7,680 frozen signals and 4,061/7,680 alternating codes. |
| [Wider band](REPEAT-TEST.md), 5900–5931 | Adding the wider rule reduced missed alternations from 4,060 to 662. A real slow turn with correlated noise tripped it on D63 device 5912. |
| [Neighbor codes](NEIGHBORS-TEST.md), 6100–6163 | Looking for four changes between adjacent values reduced misses from 8,131 to 1,370 of 15,360. One original healthy refusal remained. |
| [Align the measurements](ALIGNMENT-TEST.md), 6200–6263 | Requiring three independent position updates, four for the polling interface, still refused two healthy traces out of 16,384 with a three-edge threshold. |
| [Travel threshold](EVIDENCE-TEST.md), 6400–6463 | Four, five and six counts each refused 0/17,920 healthy traces. Respective misses were 2,618, 3,363 and 4,556 of 16,896 moving freezes. 256 traces exceeded the optical model's limits. |

The [five-count rule](../../reve/controller/fresh.h) uses the raw 20 kHz absolute values and a short optical counter history. It aligns observations by the modeled reader age. It requires motion on the optical side, so a stationary joint or two frozen readers can hide a fault. Five counts take about 196 ms at 0.08 rad/s. The [observation window](../../reve/evidence/travel-tasks.csv) lasted only 20 ms on that test. All 512 such attempts missed. Cycling through **three** codes defeated this specific check in every moving case. Preserve the other comparisons, an independent speed limit and a load-specific fallback.

## Count acceptable conditions before counting coverage

The [five-count confirmation](../../reve/evidence/travel-events.csv) used 2,752 new episodes from device groups 6500–6507. The unprotected plant produced 780 hazard cases after an injected fault. The original monitor already refused 17 before the fault. Another 15 exceeded the optical sensor assumptions. On the remaining **748**, the combination would have denied the next pulse by the first designated wrong-direction or excessive-current period in all 748. The original missed one. In these drive cases, comparing only identical codes was enough to get the same times as adding the two-code test.

There were 75 unwanted or premature stops with or without the new check. Of these, 47 repeated startup symptoms on two polling readers on device group 6506. Nine followed the aging stress and 19 followed simulated mounting movement. Neither restarting nor relaxing the motion threshold solves a loss of alignment. Also report the 190 unobserved injections, comprising 64 angle freezes at rest, 64 current faults during creep and 62 losses of a Hall channel. The distinction matters when a stationary robot is about to move.

**Decision.** Prototype the identical-word check alongside the other digital monitors. Retain the adjacent-code version as an adversarial comparison. Confirm actual reader timing, repeated-word behavior, alignment, physical delays and slow motion before choosing a limit. This experiment uses the C function `ef_compare` with five counts. The historical three-count wrapper and the original FPGA implementation are unchanged. It assumes an independent path to the raw reader and counter. Firmware timing and this additional FPGA path remain open.
