# Put the drive cards at the base of this arm

**Start with one processor per motor, located near the shoulder. Split the power feeds of joints that must support one another.** For the 24-motor installation, separate feeds on every nearby drive add an estimated $4 and 349 g over a shared feed. Compared with electronics on the motors, the nearby arrangement moved this arm with about 45% less electrical energy. Motor-mounted electronics remain competitive for simpler mechanisms and steady loads.

## Use one set of cables for both estimates

The [comparison](../../revc/routed_arm.py) connects the 30 A wire selection from [Full output](FULL-OUTPUT.md) with the [flexible arm](FLEX-ARM.md). Each layout has the same controller functions, 70 cm to the limb, 24 cm upper arm and 40 cm reach. The power stage is at the cabinet, at the stationary shoulder base or on each motor. The electrical model uses each actual phase cable resistance. The mechanical model places the same cable, sensor and brake wiring along the links. The shoulder supports the weight of the elbow drive, four finger assemblies, both structural members and an assumed 300 g backup transmission at the elbow.

| Layout | Estimated drive system | Drive mass | Partial robot mass | 24-axis steady input | Moving mass on this arm | Energy per move |
|---|---:|---:|---:|---:|---:|---:|
| Cabinet | $10,133 | 13.81 kg | 60.24 kg | 2,835 W | 3.55 kg | 8.95 J |
| Nearby, shared feeds | $9,913 | 11.50 kg | 57.94 kg | 2,798 W | 3.55 kg | 7.90 J |
| Nearby, individual feeds | $9,917 | 11.85 kg | 58.29 kg | 2,801 W | 3.55 kg | 7.90 J |
| Motor-mounted | $9,967 | 11.35 kg | 57.79 kg | 2,788 W | 4.31 kg | 14.38 J |

The [inventory](../../revc/evidence/routed-arm-inventory.csv) reconciles all 24 branches and the fixed equipment within 1 mg. The [drive price definition](ROBOT-BILL.md) covers the electrical installation and production allowances. The partial mass adds the example cells, host, actuators, physical brakes and sensors. It excludes structure, the proposed extra gear trains, frame, remaining battery assembly and other unresolved hardware. Neither price nor mass is a supplier quote. The steady trial uses 1,791 W of total joint output. It compares the complete electrical system at one working point.

The separate motion trial moves two joints from a fixed 26.1 V drive supply for 279 ms. It includes winding, modeled switch, sensor resistance and phase-cable losses and credits returned energy. It excludes upstream cable, logic and cooling power. Both nearby feed styles share one mechanical and phase-cable run. They differ only upstream of the fixed supply. Recheck both under real battery sag. The eight motors of a given role share the mean feeder mass in this example. The table preserves the range where branch wire sizes differ.

## The energy advantage survived the matched motion

- On the 97 ms lift, dwell and return, the [three trials](../../revc/evidence/routed-arm-results.csv) had 1.31 to 1.34 mm peak hand error. The shoulder command spent 25 ms at its limit on the motor-mounted arm. Neither fixed location clipped. The 30 A continuous objective and 60 A peak capability are unverified.
- On the 68 ms lift, the two fixed locations reached exactly the 2,548-count position disagreement limit. The nearby run used 18.89 J. The motor-mounted run exceeded the threshold in the 26.55–26.60 ms update. The processor requested shutdown for the next pulse group. The first saved frame with the shoulder off ends at 26.80 ms. The hand missed by 133 mm. Reducing the number of finger drives to one on the ordinary move narrowed the energy difference to 2.66 versus 3.64 J.
- With both main shafts separated during lowering, the nearby arm moved 49.9 mm after shutdown versus 66.2 mm with motor-mounted electronics. The [broader timing scan](CUT-SCAN.md) used the earlier 5 cm controller placement and cable inventory. Keep those trials separate.
- Moving available service loops to the outer ends raised the nearby estimate from 7.90 to 8.33 J. Raising the position bandwidth from 12 to 18 Hz gave 7.77 J and 1.06 mm in the ordinary case. A single trajectory cannot establish stability across payloads and joint stiffnesses.

## Splitting the supply is inexpensive and still needs validation

With separate feeds, one contained cable failure can interrupt one drive. A common gateway, permission path or battery can still disable multiple drives. Assign cooperating supports to independent paths as in the [containment analysis](CONTAINMENT.md). A second wire alone cannot hold the robot upright.

The [contact resistance study](../../revc/evidence/routed-arm-contacts.csv) multiplies combined terminal resistances along all power and phase routes. It recalculates the branch loads, keeps wire sizes fixed first, then minimizes the required copper mass for the same 5% loss budget at 26.1 V. The 1.305 V limit is a planning assumption.

| Layout | Margin at nominal resistance, simultaneous maxima | Drop at +25% | Extra wire at +25% | Drop at +25% with a 142.5 A ceiling |
|---|---:|---:|---:|---:|
| Cabinet | 660 mV | 0.686 V | None | 0.510 V |
| Nearby, shared | 30 mV | 1.331 V | 49 g and $1.57 | 1.167 V |
| Nearby, separate | 8 mV | 1.338 V | 220 g and $11.74 | 1.174 V |
| Motor-mounted | 13 mV | 1.331 V | 25 g and $0.85 | 1.169 V |

The simultaneous maxima exceed the proposed supply capacity. This stress case tests loss of coordination. The final column caps each path at the lesser of its downstream demand and 142.5 A. It assumes nonnegative, enforced branch draws without credit for energy returned elsewhere. A net battery current limit by itself cannot enforce every downstream bound during braking. Keep the independent power and thermal holds. The wire screen omits connector heating, bends, fault interruption and localized installation effects.

Run `python3 -B -m revc.routed_arm`. The [manifest](../../revc/evidence/routed-arm.json) covers 42 arm runs, 885,600 emulated functions and 32 connection cases. Independently walking each path to the source recovers the nominal wire demands and drops within 10⁻⁹ A and V. Halving the motion step changed ordinary peak error by less than 0.007 mm and net energy by less than 0.024 J. [Selected traces](../../revc/evidence/routed-arm-traces.csv) include contact, lowering and the fast failure.
