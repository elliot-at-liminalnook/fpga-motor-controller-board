# The 60 A target depends on the winding and the actual cutoff delay

**Keep the 60 A hardware goal open. A 40 A joint demonstration cannot establish it.** With nine cell groups in series and 12 to 1 gearing, the present stress model needs less than 166 ns of sensor delay to distinguish a 63 A winding peak from a 72 A fault ceiling. At 16 µH rather than the stressed 8.8 µH, the same comparison allows 539 ns. Determine the minimum winding inductance under load and measure the entire trip path in both directions before selecting a detector.

## The fast trial has very little margin

The [current comparison](CURRENT.md) used a tolerance on the threshold measured from zero current. This study generates two actual comparator voltages and allows errors on both. It also covers a larger rate of change of current. The table shows the best remaining error allowance from 443 divider choices for each 12 to 1 condition. A negative result is a gap in this calculation, not proof of a failed part.

| Winding peak to allow | Sensor delay | Switching | Nine cells | Ten cells |
|---|---:|---:|---:|---:|
| 63 A | 500 ns | 60 kHz | −27.81 mV | −27.81 mV |
| 63 A | 150 ns | 60 kHz | +0.65 mV | −1.89 mV |
| 62 A | 500 ns | 100 kHz | −11.96 mV | −19.33 mV |
| 62 A | 150 ns | 100 kHz | +14.00 mV | +11.78 mV |
| 50 A | 500 ns | 60 kHz | +134.46 mV | +134.24 mV |

The [earlier rotating experiment](WATCH.md) produced peaks of 62.99 and 61.84 A on 60 A commands at 60 and 100 kHz, respectively. It used 50.4 V, an 8 to 1 motor and an 8.8 µH winding. The [12 to 1 motion experiment](GEARBOX.md) reached 40.91 A with a 40 A command limit and 49.95 A during a loaded move with a 60 A limit. The [reference table](../../revc/evidence/trip-pair-peaks.csv) rounds up those peaks and transfers them between cases for comparison. The controller did not execute the whole grid. Switching faster increases [bridge losses](WATCH.md).

In the 150 ns, 63 A, nine-cell example, only four pairs leave positive room. The best uses 11.5 and 2.37 kΩ. With a nominal trigger near 65.83 A the first possible positive trip is 63.08 A and the late bound is 71.97 A. The negative side gives 63.34 and 71.71 A in magnitude. Doubling the assumed interference duration eliminates all four settings. A ±5% logic supply used directly in place of the voltage reference also leaves none.

The [joint check](../../revc/evidence/trip-pair-current-voltage.csv) keeps the [voltage detector](FEED-STOP.md) fixed. The 71.97 A case reaches a calculated 49.55 V on the heavy drive with 24.33 A from the feed. At twice the feed current the estimate reaches 50.51 V, over the 50 V comparison. A different fixed divider for the 50 A movement with 500 ns sensing gives 66.54 A and 49.76 V at twice the feed current. That lower threshold can stop a legitimate 60 A request. A different gear or a lower software request alone cannot change the fault limit.

## Measure the actual voltage on both inputs

The [TMCS1133A1A table, pages 3 and 8–9](https://www.ti.com/lit/ds/symlink/tmcs1133.pdf#page=8) lists 25 mV per ampere about 2.5 V. Use the earlier 1.5% gain and 164 mA offset allowances plus 12.5 mA for a 0.25 V supply error. The sensor's step response and common-mode test cannot establish the required delay or error during real switching.

For each phase test two separate resistor dividers with the large and small legs exchanged. With 10 and 2 kΩ the two thresholds are 4.167 and 0.833 V. A 0.2% error in a 5 V reference moves them by 8.33 and 1.67 mV respectively. Applying the error to the distance from 2.5 V would assign both 3.33 mV. Allow each resistor ±0.3% independently and include up to 5 nA of comparator bias.

- The [REF3450 figures, pages 6–7](https://www.ti.com/lit/ds/symlink/ref34.pdf#page=6) motivate the 0.2% reference trial. Initial error and full temperature span consume 0.149%. Six divider loads near 0.4 mA each add about 0.0072% using the sourcing limit. This reference requires input headroom above 5 V. Keep the reference, sensor supply and pull paths supervised. Startup, aging and faults remain open.
- The [TLV3202 table, page 5](https://www.ti.com/lit/ds/symlink/tlv3202.pdf#page=5) supports the 6 mV offset and 55 ns delay at its 20 mV overdrive and 15 pF test point. Allocate 2.4 mV hysteresis, 2.1 mV common-mode and 0.2 mV supply error. The mixed error budget and delay on ramps are proposals. Add 120 ns beyond the comparator for signal transport and gate shutoff.
- Allow 25 mV of interference for up to 100 ns in every sliding switching period. A nominal 100 ns filter with ±15% variation leaves at most 17.29 mV under that assumption. Apply the slow filter corner to current delay. Unknown ground shift, crosstalk or repeated edges can exceed this allowance.

## Bound the growth of a fault before it reaches 72 A

Assume a balanced isolated star winding, constant phase inductance and settled sensing with a nonnegative impulse response of unit area. A signal with slope bounded by S can lag by up to S times the response's mean delay. Propagation and the remaining shutoff time add to that delay. Require the slow channel to develop its overdrive before starting the propagation timer.

For the nine-cell example, use 50 V plus a trial 5 V allowance across the bridge and a high motor constant of 0.088 N·m/A. The largest phase forcing voltage is two thirds of `55 + 0.088 × 12 × 12`. Allow 70 mΩ times 72 A for a preceding change of the opposite sign. Dividing the resulting sum by 8.8 µH gives 5.70 A/µs. This bounds the trial up to the first breach of 72 A or the bus budget. Entries beyond either limit are extrapolations. Shorted transistors, sensor failures and very fast switching spikes need independent checks.

Run `python3 -B -m revc.trip_pair --local` for [3,000 comparisons](../../revc/evidence/trip-pair-limits.csv) and [input hashes](../../revc/evidence/trip-pair.json). The [tests](../../revc/test/test_trip_pair.py) solve the divider currents separately, check the 10 and 2 kΩ example within 0.1 µV and retest the calculated maximum sensor lag 0.1 ns to either side. A negative lag allowance means the other delays and errors already use the interval. Blank means no candidate clears the normal peak.
