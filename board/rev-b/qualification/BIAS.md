# Voltage changes the useful capacitance

**The [revised supply](LOGIC.md) addresses the excess output capacitance found below.** Keep this earlier calculation as the regression case. Recreate the capacitor tables on each board.

**Check regulator stability on the assembled power network.** The components directly across the board’s 3.3 V rail add up to 67.91 µF. The maker curves predict about 60.89 µF at the regulator set point. The local capacitor alone is 10 µF nominal. Judging this regulator on that one component misses most of the load.

These results apply to Revision B H board `8cd909eb5f3f70a49ae0ca0cb769965c49bf2984f35f1e670bc4be1efccf9e63`. They are calculations with typical vendor simulations and provisional loads. They leave all physical and release holds open.

## Which power stages need another look?

- **Logic supply U902 and 2.2 µH inductor L902.** [TI SLVSDG1C](https://www.ti.com/lit/ds/symlink/tlv62569.pdf#page=9), pages 4–5 and 9–10, gives the TLV62569PDDC a typical 900 µs startup, a 2 A recommended output range and a typical 3 A switch current limit. Table 4 covers 10, 22 and 44 µF with this inductor and output voltage. It anticipates +20% to −50% variation. At +20%, 44 µF becomes 52.8 µF. Even 90% of the calculated direct capacitance is 54.8 µF. This is outside the published combinations with test evidence. The table does not establish an absolute failure threshold. Keep the 6.8 pF feed-forward capacitor and the bias loads in the stability analysis.
- **Isolated gate power.** Each converter supplies the switch above one motor terminal, even when the motor stops. [TI SLUSF10B](https://www.ti.com/lit/ds/symlink/ucc14141-q1.pdf#page=4), pages 4–5 and 32, shows two 10 µF input capacitors and a 10 µF output capacitor with 100 nF bypasses. At 15.39 V two 22 µF inputs plus the bypass give about 14.60 µF. At 15.275 V a 22 µF and bypass give 7.45 µF at the converter, with another 7.45 µF near the gate driver. These estimates are below the example values if interpreted as effective local capacitances. The document does not specify that interpretation as a minimum. The path between the two output banks matters at high frequency. Keep separate local and total models.
- **Twelve gate drivers.** [TI SLUSD78C](https://www.ti.com/lit/ds/symlink/ucc21750.pdf#page=3), pages 3 and 43–44, calls for over 10 µF on the driven side and over 1 µF on the input side for peak performance. Input bypasses of 2.2 µF model at 2.09 µF. The 22 µF output bypass models at 7.25–7.36 µF. The 175 nC plus 3.465 nF × 15.275 V stress scenario draws 228 nC. This would move 7.36 µF by 31 mV per edge if that one part supplied the entire charge. It omits voltage spikes, internal series inductance and resistance, standby current, recharging and the voltage clamp. Verify the high-frequency current path and the output voltage at the pins. Do not remove the input bypasses simply to reduce the load on the logic supply.
- **Phase sensor regulators.** [TI SNVSAV1A](https://www.ti.com/lit/ds/symlink/tlv760.pdf#page=11) section 8.1.2.1 specifies at least 0.1 µF on both sides. The 1 µF parts give 0.292 µF at 15.275 V even before credit for the 68 Ω input resistor drop, and 0.847 µF at 5 V. Check the lower tail over temperature, tolerance and life, and test a load step before claiming stability.
- **5 V output.** Two local 22 µF capacitors give about 40 µF. [TI TPS62933](https://www.ti.com/lit/ds/symlink/tps62933.pdf#page=32), page 32, discusses DC bias and a 25 µF target in its application example. This board has its own inductor, distributed capacitance and load changes. Retain a separate compensation and load-step review.

## The first part of startup needs the most charging current

The peak and average differ because a ceramic capacitor can hold less charge per additional volt as the voltage rises. The [integration](rail_caps.py) uses the actual fitted pin pairs. For each voltage interval it integrates the small-signal capacitance to calculate charge, and integrates voltage times capacitance to calculate stored energy. Under a linear ramp instantaneous charging current is capacitance times slope. The peak can occur near zero volts, when the capacitance is highest. A single value taken at full bias can badly underestimate inrush.

| Rail | Nominal µF | Ramp average µF | Final µF | Charge µC |
|---|---:|---:|---:|---:|
| DRV15, 15.388 V | 463.30 | 334.81 | 153.51 | 5,152.1 |
| SAFE12, 12.094 V | 49.40 | 40.30 | 23.81 | 487.4 |
| 5 V | 59.00 | 56.77 | 48.65 | 284.1 |
| 3V3, 3.288 V | 67.91 | 66.25 | 60.89 | 217.8 |
| 3V3 plus Ethernet analog supply | 79.02 | 76.77 | 69.60 | 252.4 |
| Each floating supply at 15.275 V | 44.20 | 32.09 | 14.90 | 490.1 |

For 900 µs the direct 3V3 components require 0.242 A on average and 0.248 A at peak. With all Ethernet capacitors beyond FB2401 participating, these values rise to 0.280 and 0.289 A. Add the [higher assumed load](../fields/rail_budget.py) of 0.756 A and the peak becomes 1.045 A. A 450 µs trial ramp with 10% extra capacitance reaches 1.39 A. These screens suggest useful startup current headroom. They cannot predict closed-loop phase margin. Additional module loading, controller switching ripple, actual startup slope, simultaneous startup of downstream devices and peripheral connections remain uncertain.

An ideal filter made from the 2.2 µH inductor with 60.89 to 69.60 µF resonates near 13.75 to 12.86 kHz. This is a frequency range to investigate, not a prediction of instability. Compare loop gain and step response with the actual 5 V source, bead impedance and distributed inductance. Resolve by verifying the assembly combination or changing the regulator or capacitor allocation. Check both the local and remote 3V3 tolerance limits during startup and transients.

For DRV15 at 3.5 ms the average charge current drops from the constant nominal 2.04 A to 1.47 A, while peak charge current is 2.09 A. The 1.75 ms trial still calls for 4.18 A peak before application loads. Preserve the [primary startup cases](../fields/POWER.md#the-startup-ramp-can-slow-down). An enabled motor is a separate condition. Adding full running load at zero volts is a stress calculation, not a normal startup requirement.

## Two readings of the same graphs agree within 0.5%

[The plot reader](bias.py) uses original page 2 charts from all 16 exact X7R ceramic capacitor order sheets in [the hash register](../passives.md) at 308 placements. It checks the axis ticks and trace continuity, fits the center of the plotted stroke in native pixel coordinates and refuses extrapolation. The reported digitizing allowance shifts the reading two columns and three rows. That allowance describes image resolution only. The operating examples do not combine lot spread, initial tolerance, temperature, aging, DC history, ripple and frequency. Signal-node tests use explicit scenarios when the actual waveform is unknown.

At 50.4 V the independent read gives 505.2, 35.0 and 813.0 nF on the main, damping and brake ceramics. The [primary graph reader](../fields/link_caps.py) gives 507.0, 35.0 and 816.0 nF. The two readings of the same plots agree within 0.5%. They share the same physical assumptions. This comparison verifies digitizing only. The two readings cannot confirm device behavior.

Rebuild with [the qualification commands](README.md). In the output, `bias.csv` lists every use and both voltage examples, `bias-curves.json` preserves sampled values, `capacitor-banks.csv` gives every bank including its references, `capacitor-start.csv` gives ramp loads and `logic-filter.csv` compares the 3V3 scenarios. The nominal totals must also match the [primary inrush model](../fields/inrush.py).
