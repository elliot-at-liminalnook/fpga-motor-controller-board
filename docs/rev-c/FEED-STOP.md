# The drive and the supply disconnect need separate voltage checks

**Keep the independent voltage cutoff on each motor and trace the current on both sides of any disconnect.** A design that can absorb the motor's energy can still expose the disconnect to a large spike. For the nine-cell example, include room to test one or two additional storage capacitors on each heavy motor. A circuit that bounds the actual wire current may cost less. Neither solution has been qualified.

## The wire matters before the shutdown signal arrives

The [regional robot](ROBOT-BILL.md) has eight drives of each size. Use 12 to 1 gearing at 12 radians per second on the heavy joints. Leave one capacitor unavailable per motor. The nine-cell example has seven active capacitors on each heavy and arm drive and two on each finger. The ten-cell example has six, six and two. This comparison uses custom drives only.

The [detector study](VOLTAGE-VETO.md) looked at an isolated branch. Here a connected feed can also charge the bank while the detector responds. Test 50 common divider and filter settings at each supply voltage. The following table uses 2 µH of wire inductance, an 8 V sense error for 100 ns in each 16.67 µs period and 5 µs of downstream delay. Each entry is the best smaller margin between avoiding a false stop and staying below the local voltage budget. The program can choose a different setting on each row.

| What the wire does | Nine cells, 50 V budget | Ten cells, 55 V budget |
|---|---:|---:|
| Carries no current throughout | 0.766 V | 1.085 V |
| Carries current until gate shutoff, then diverts it elsewhere | 0.472 V | 0.790 V |
| Delivers its stored energy locally after isolation | 0.472 V | 0.659 V |
| Can still draw from a bounded source after shutoff | 0.443 V | 0.573 V |
| Last case with twice the wire current at shutoff | −0.069 V | −0.208 V |
| Original current, downstream delay raised to 10 µs | 0.141 V | −0.026 V |

Seven settings out of 50 work for each supply in the fourth row. None work for either supply in the fifth. A negative margin means this calculation cannot establish separation. At twice the joint speed the fourth row has no passing setting. At four times speed the spinning motor can generate more voltage than the initial bank voltage. The passive shutdown calculation then gives no bound.

## A small amount of energy can still damage the interrupter

The [nine-cell heavy case](../../revc/evidence/feed-stop-axes.csv) allows 24.33 A of wire current and 72 A per motor phase. The current in the inductive wire stores 0.592 mJ compared with up to 100.57 mJ in the motor. Forcing 24.33 A to zero in 100 ns would require an average of 487 V across 2 µH by the inductor equation. This hypothetical voltage is **not** a prediction of the voltage at any component. A real clamp, current path and stray capacitance change the rate and distribution of the voltage. The transient also depends on which end opens and on the current direction. [Texas Instruments illustrates the supply-side mechanism](https://www.ti.com/document-viewer/lit/html/SSZT363/GUID-D94090F8-79D9-4CEA-A7BC-6B161209C6F4).

With a 30.9 kΩ upper leg, 2 kΩ lower leg and 3.3 nF filter, the model reaches 49.56 V at the heavy drive. The calculated motor voltage at the working speed is at most 14.63 V between phases. The local bank can start gate shutoff between 38.34 and 44.24 V. The upstream limit is 39.02 V, so the feed current can still grow after shutdown. Its bound is 30.41 A. In the ten-cell case the best common setting uses a 34.8 kΩ upper leg and 1 nF filter. The calculated local peak is 54.43 V. Evaluate [individual switch stress](DAMPING.md) separately.

## More storage can cover the trial without retuning during a fault

The [combined screen](../../revc/evidence/feed-stop-combined.csv) uses the same detector for all three drive sizes, 0.65 and 2 µH, both current levels and 300 ns of sense interference. Hold the original mean voltage and current assumptions fixed while adding storage. The table shows the best smaller margin for each count. The search allows a different setting when changing the installed count.

| Extra active capacitors per heavy drive | Nine cells | Ten cells |
|---|---:|---:|
| None | −0.580 V | −0.599 V |
| One | +0.069 V | +0.285 V |
| Two | +0.303 V | +0.534 V |

One extra part on each of eight heavy drives adds about $16 and 19 g of capacitor bodies at the earlier [index price and mass](CUTOFF-ROOM.md). The result depends strongly on the assumed peak wire current. Keep the present cost baseline while the correct exposure is unknown. Recheck [current sharing](SHARING.md), the real wire network, added board area and cooling before selecting a count.

## The bound allows the battery to keep supplying current

The [calculation](../../revc/feed_stop.py) uses the larger of the earlier braking estimate and the estimated maximum local voltage with both brake coil loads removed. Add the same 1 V provisional allowance as before. Sweep the installed feeder demand and its double. Those are study inputs. Actual instantaneous current, including short circuits, remains unknown.

1. Before shutoff, bound bank current by the sum of the phase and feed ceilings. Apply the earlier detector errors, time constants, periodic ripple and propagation to that sum. Include the instantaneous drop across the bank resistance. Assume the controller inhibits all active switching at the end of that interval.
2. After shutoff, require nonnegative current into the bank from both the motor and the feed. Assume an ideal diode stops reverse feed current. Let X be the initial internal voltage, C the bank capacitance, D the upper source voltage and J the initial energy in the wire. If wire charge is Q, the capacitor takes at least `X Q + Q²/(2 C)` from the wire. The wire and source together can supply at most `J + D Q`. Thus `Q/C ≤ √((X−D)² + 2 J/C) − (X−D)`.
3. Let E be the maximum motor voltage between phases and W the initial bound on winding energy. For final internal voltage Y the energy balance gives `(Y−E)² ≤ (X−E)² + 2(W+J)/C + 2 max(0,D−E) Q/C`. Use the charge bound above. The right side is convex in X, so its maximum is at one of the two initial limits. Use minimum capacitance for this term.
4. Maximum possible feed current squared is its initial value squared plus `C max(0,D−X)²/L`, with L the line inductance. Use maximum capacitance including the spare. Add the resistive step from this current and the motor current bound. Compare that result with the earlier active-drive peak. Separately maximizing terms can overstate the peak.

The [tests](../../revc/test/test_feed_stop.py) reproduce the earlier isolated bound within 1 µV. With 2 µH, 200 µF, 40 A and 39 V on a 42 V source, the ideal line alone reaches exactly 47 V and 50 A. The formula matches within 0.1 nV and 0.1 nA. A separate 40 ns step integration with simultaneous winding and line currents checks 12 combinations against the envelope with 4 mV and 40 mA numerical allowances.

Run `python3 -B -m revc.feed_stop` for the [inputs](../../revc/evidence/feed-stop.json), [390 comparisons](../../revc/evidence/feed-stop-windows.csv) and [750 individual settings](../../revc/evidence/feed-stop-grid.csv). The model excludes reverse current after shutoff, braking coils returning energy, contact bounce, arcs, clamp response, multiple connected loads and local switching spikes. Keep the separate supply permit and [emergency braking checks](REJECTION.md).
