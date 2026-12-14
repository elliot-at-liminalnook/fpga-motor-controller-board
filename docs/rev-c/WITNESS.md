# Two independent current readings can catch a shared scale error

**Test two backup phase readings per motor with a check on the sum of the three primary currents.** In the [half-scale failure](PRECISION.md) a 30 A request produced about 60 A. One backup on the unloaded phase missed it. With two backups, the FPGA interrupted axis A at a 6.88 A winding peak while B continued. This changes a digital failure response. It cannot remove the need for a separate analog stop.

## One extra reading leaves an angle where the drive cannot see the error

For three balanced sinusoidal currents the largest absolute value on any two leads is at least half the amplitude. One lead alone can be zero for the whole time the motor holds a load. The two-channel test reads U and V. The more expensive comparison reads all three. In every case the main controller still reads all three.

| Stationary heavy drive, 30 A ramp on A | Backup signals | Outcome |
|---|---:|---|
| All three primary readings halved | None or U alone | 60.01 A mean torque-producing current, 52.85 A winding peak, still live |
| All three primary readings halved | U and V or all three | A stops, 6.88 A winding peak, B still tracks −30 A |
| Only W halved | U and V | Three-phase sum trips at 9.31 A peak |
| Only W halved | All three | Direct comparison trips at 6.59 A peak |
| All three primary signs reversed | U and V | A stops at 5.06 A peak |
| All three primary signs reversed | U alone | Existing phase protection stops both at 63.96 A |

These are fixed tests. The actual outcome depends on the travel, demand, slew, sensor response and other load assumptions. The 10-frame command ramp lasts 0.5 ms. With A already carrying the load, losing half its measured signal triggered the new check after 46.69 µs in the tested alignment. Withdrawing a digital command takes additional time. The [case table](../../revc/evidence/witness.csv) records both the last conducting tick and the loss of the live flag.

## The digital logic compares synchronized measurements

The [controller variant](../../revc/witness.py) instantiates [one monitor per axis](../../revc/rtl/witness.sv). A missing conversion or nonconsecutive sequence number stops that axis. A difference above 4% of range plus 12.5% of the backup magnitude stops it in one comparison. A difference above 1% plus 6.25% requires two consecutive violations on the same winding. The three-current sum also trips after two violations above 2% of range plus 1/128 of the sum of the three magnitudes. Integer rounding applies. These are comparison settings. No production thresholds are established.

A fault stays latched until reset. The wrapper feeds it into sensor health so the drive must satisfy the existing startup proof and fresh-command checks again. A failure of the controller clock would disable this comparison. The [clock observer](CLOCK.md) and [independent overload path](WATCH.md) address different faults.

The [reference channel model](../../revc/plant/witness.hpp) takes independent samples of physical phase current through a 500 ns one-pole response. It quantizes each sample with 12 bits over ±1.25 times the selected control span and averages 12 samples per 50 µs by default. The average is centered on the primary measurement with a correction for the analog delay. These words and sequence numbers enter the logic at an assumed parallel interface. The experiment does not execute conversion, serialization, clock crossing or a reference sensor's internal self-test.

At 20 kHz this proposal needs 240,000 conversions per second per backup lead and 480,000 per motor with two leads. Three backup channels require 720,000 per motor. A shared sampler must establish simultaneous timing or quantify the skew and settling time. If the primary channel is a precision shunt and an independent Hall signal already drives the comparator, sampling the latter could reuse it. A tap that loads or interferes with the analog cutoff is unacceptable.

## More samples only help if the timing fits the switching pattern

In 66 healthy trials the monitor let 60 continue. All six unnecessary stops occurred with the heavy motor. At 48 V and 16 µH, one or two samples per 50 µs repeatedly misrepresented the full average. The largest disagreement with one sample was 1.116 A. Twelve samples reduced it to 0.093 A. At 50.4 V and 8.8 µH with twice the example joint speed, two and six samples caused unnecessary stops. Four, nine, twelve and eighteen samples continued in both matching and stressed trials. Repeating a sample at the same point on a switching pulse can miss much of the ripple.

The stressed trial adds a −0.5% primary gain error, phase U offset of −0.1% of range and uniform per-tick disturbance up to 0.1% of range. The comparison channel reads 1.5% high with an added 0.3% of range. No nuisance stop occurred with twelve samples in the tested profiles. Converter response, aperture, magnetic interference, switching transients and additional clock errors remain unqualified. See the [source and stimulus record](../../revc/evidence/witness.json).

## A second sensor cannot identify every wrong answer

The [fault runs](../../revc/tools/witness.cpp) produced 74 stops from the monitor, nine from other protections and 22 undetected cases. Each count describes a fixture. Deliberate omissions and shared failures are included. Dividing these counts would not give a field reliability estimate.

- Halving both measurements let all three joints run at twice the requested current. A shared scale, reference voltage or configuration mistake can invalidate redundancy.
- The heavy actuator with two motor leads exchanged reported positive current while producing a negative torque-producing component of approximately 30 A. The sensors sat on the same side of the swapped connection. Require a separate test at the motor.
- The comparison found a 120 µs delay during the current ramp on each motor. A 10 µs delay escaped all three. A 120 µs delay also escaped the moving finger at steady load. Require timing evidence at the conversion itself.
- A missing frame or unchanged tag stops an axis. A frozen backup value with a changing tag escaped in all three stationary tests. Changing the command after the freeze made the fault visible. A stationary motor with zero demand gives little diagnostic evidence.

The column `origin_ms` defines the time origin for relative event delays. It is the fault instant, or the first current ramp for a stationary latent error. Healthy cases use the start of the run. Peak columns track the observation window beginning at `window_ms`. Blank timing means the event did not occur. The diagnostic maximum disagreement reports all three modeled sensors, including those invisible to the selected logic.

## Proof covers the monitor's logic

[SymbiYosys](../../revc/evidence/formal-witness.json) checked the [properties](../../revc/formal/witness.sv) on the exact monitor block. An unsigned, offset representation verified every signed subtraction and both thresholds. Splitting three signs into eight cases verified the sum check across all 48-bit inputs after a single solver query timed out. The memory proof begins at reset and admits arbitrary subsequent samples, enables, valid flags, sequence values and masks. A fault persists until reset. All four causes and normal sequence wrap are reachable.

A first induction attempt began with different histories in the checker and device. It could not establish the result. ABC proved it for reachable states from reset. Four disposable mutations narrow the subtraction, reverse one summand, clear a sticky fault and ignore a missing reading. All four generated the required counterexamples. The proof covers no analog liveness, actual sampling clock, correct wiring, controller-level timing closure or power removal. For tool versions and upstream attribution use the [run record](../../revc/evidence/formal-witness.json) and [tool notes](../../revc/README.md).
