# Control the switching loop before adding a damping network

**Compare a short, adjustable-speed bridge with slower silicon before choosing a switch.** Start the next discrete gallium nitride (GaN) study near 0.8 nanohenry (nH) with a 10 nanosecond (ns) transition, and include a 0.4 nH alternative. Keep a provision for a resistor and capacitor if actual measurements justify them. These are simulation starting points. The model misses the first peak on a manufacturer board by as much as 5 V.

## A small loop can still overvoltage a transistor

When the current through a wire changes, its inductance generates voltage. The energy can move back and forth between that inductance and the capacitance at the switch. This oscillation is called ringing. Two things can start it. A changing voltage can charge the capacitance, or the current that the circuit was carrying can suddenly lose its path.

The [numerical screen](../../revc/evidence/ring.csv) separates the two disturbances on a 60 V rail. One is a 0 to 60 V source ramp. The other interrupts 60 A over the stated time under constant supply. The last column adds the largest excursion of each at the **same component values** above one copy of the rail voltage. The peaks can occur at different times. Their sum bounds combinations of these particular linear disturbances. It is deliberately pessimistic if they cannot coincide. No measured transistor waveform is assumed to contain both.

| Nominal loop | Imposed time | Damping | Highest voltage ramp peak | Highest interruption peak | Highest summed bound |
|---|---:|---|---:|---:|---:|
| 0.4 nH | 5 ns | None | 81.0 V | 75.0 V | 95.9 V |
| 0.8 nH | 2 ns | None | 112.3 V | 121.7 V | 171.6 V |
| 0.8 nH | 5 ns | None | 96.5 V | 91.7 V | 128.2 V |
| 0.8 nH | 5 ns | 1 Ω and 2.2 nF | 80.6 V | 82.2 V | 102.9 V |
| 0.8 nH | 10 ns | None | 71.7 V | 74.7 V | 86.2 V |
| 1.6 nH | 10 ns | None | 82.1 V | 91.4 V | 113.5 V |
| 1.6 nH | 15 ns | None | 72.0 V | 80.8 V | 92.7 V |
| 3.2 nH | 20 ns | None | 72.3 V | 91.1 V | 103.3 V |

The [EPC2361 data sheet](https://epc-co.com/epc/Portals/0/epc/documents/datasheets/EPC2361_datasheet.pdf) lists 100 V continuous drain-to-source. [EPC's development guide](https://epc-co.com/epc/Portals/0/epc/documents/guides/EPC90156_qsg.pdf) calls for the peak to stay below 100 V. An individual disturbance above that value is a reason to reject the assumed combination or find contrary evidence. A summed bound above 100 V means that timing and the overlap of those disturbances need investigation. Neither test guarantees the transistor stays within limits. Local gate voltage, negative phase voltage and the floating supply have separate limits.

At 0.8 nH and 5 ns without damping, neither individual case crossed 100 V. The sum reached 100 V in 29 of 162 combinations. Adding the 2.2 nF network reduced this to two. Moving to 10 ns reduced it to zero without added components. These counts describe the sweep. The combinations have no assigned probabilities.

## Slower edges cost heat, but damping also costs heat

The [loss estimate](STAGES.md) translates an extra 5 ns of effective overlap into about 0.55 W per motor at 48 V, 30 A peak and 40 kHz. At the same 48 V and 40 kHz, six 2.2 nF capacitors each making a full excursion per period would dissipate about 1.22 W in the associated networks. Three would dissipate half that. At 60 V the six networks would reach 1.90 W. Check actual voltage, pulse pattern and effective capacitance before pricing the thermal path.

The damping branch sits across the blocked device in the electrical model. With 0.8 nH and 5 ns at nominal values, the 1 Ω, 2.2 nF branch dropped the current-interruption peak from 75.9 to 70.7 V yet raised the voltage-ramp peak from 67.2 to 70.0 V. The network can itself see a 38 A peak in the variation study. Verify pulse energy, resistor construction, placement inductance and insulation. Do not assume a single capacitor placed anywhere on the rail will provide the same damping.

## Published switch measurements expose a model error

[EPC90156, figures 12–14](https://epc-co.com/epc/Portals/0/epc/documents/guides/EPC90156_qsg.pdf) shows the same EPC2361 transistor in a 48 to 12 V converter with a different driver, 2.2 µH inductor, 250 kHz switching and 10 ns dead time. The chart labels state load averages. The later [transistor study](TRANSISTOR.md) estimates event currents from the plotted ramps. We [read the plotted lines](../../revc/edge_reference.py) from the original six scope images, using the division markings, excluding axes, estimating the central line by darkness and fitting a decaying sinusoid to the first 23 ns after each rising peak. These are approximations of EPC's measurements. The project has no oscilloscope data of its own.

| Load | Observed time from 10% to 90% | Oscillation period | Observed overshoot | Simple model | Extra current fitted at 0 A |
|---|---:|---:|---:|---:|---:|
| 0 A | 2.44 ns | 4.11 ns | 7.3 V | 2.6 V | 7.3 V |
| 10 A | 2.43 ns | 4.12 ns | 7.5 V | 2.5 V | 7.3 V |
| 30 A | 2.34 ns | 4.14 ns | 4.5 V | 2.3 V | 7.1 V |

Using the zero-load ringing period and decay with 1.019 nF gives **0.42 nH and 64 mΩ effective**. This inverse calculation depends directly on the assumed capacitance. It cannot separate copper, package, driver and probe effects. Fit the source ramp duration to each observed rise, leaving overshoot as the test. The simple loop misses by 2.3 to 5.0 V. Adding a hypothetical 8.41 A pulse of released current at ramp end can match the first trace. The same correction fails by 2.57 V at 30 A. The [fit comparison](../../revc/evidence/edge-fit.csv) uses 1 V as a review screen given plot resolution, roughly 0.5 to 0.8 V fit residuals and threshold variations. We retain the disagreement. Extra current is one mathematical explanation, with no unique physical identification.

The [opposite edge](../../revc/reference/epc90156-times.csv) changes shape appreciably with load. It takes about 8.3 ns at zero average load and 4.7 ns at 30 A. Use different rise and fall parameters in a future driver model. In the [EPC9194 motor plot](https://epc-co.com/epc/portals/0/epc/documents/guides/EPC9194_qsg.pdf) an approximate 5–6 ns period implies 0.63–0.91 nH if the mode sees 1 nF. The plot title and caption disagree on peak current. That example uses EPC2302 and supplies only a scale check.

The [EPC2361 product page](https://epc-co.com/epc/products/gan-fets-and-ics/epc2361) links a manufacturer PSpice model. Its text endpoint returned HTTP 403 during the linear study. The [nonlinear comparison](TRANSISTOR.md) later used EPC’s separate TSPICE model. The actual switching current, gate circuit, common source inductance and driver response can all change the peak. The reference plots carry more weight than a calculated peak for those boards.

## Two frequencies must reproduce the same inductance

A separate example from [Texas Instruments, SLUA831A pages 8–10](https://www.ti.com/lit/an/slua831a/slua831a.pdf) uses a different converter. The stated resonance moves from 151.5 to 62.5 MHz when 2.2 nF is added. Equation 7 uses the frequency difference. For one ideal inductor and parallel capacitances, subtract **the squares of the periods** instead. Since period squared equals 4π²LC, the change is 4π²L times the added capacitance.

Those frequencies give 2.446 nH and 451 pF. The note's 1.45 nH and 761 pF reproduce the first frequency but predict 76.81 MHz after adding the capacitor. Its equation 9 also displays half the characteristic impedance, about 0.69 Ω, while the text gives 1.38 Ω. Additional parasitics could explain a changed resonance. Preserve the published 27.7 to 23.85 V measured peak change separately from either inference. Neither data set specifies the C bridge.

## Three solvers check the equations

Each of the 144 [screen groups](../../revc/ring.py) contains three inductances spanning ±20%, three blocked-device capacitances spanning ±35% around 1.019 nF, 40 and 160 mΩ path resistance, and nine transition times spanning ±30%. The 0.4 and 1.6 nH comparison points have precedents in [EPC's layout study, figure 8](https://epc-co.com/epc/about-epc/gan-talk-blog/post/13503). The other ranges are engineering probes. The 60 V and 60 A disturbances represent a charged or braking branch and a high-current switch. They impose no continuous supply requirement. The extra damping branch includes lead inductance from 0.1 to 1 nH.

1. Run `python3 -B -m unittest revc.test.test_ring`. The [independent checks](../../revc/test/test_ring.py) compare both inputs against closed-form lossless inductor-capacitor equations, check lossy stored energy against resistor and load power, recover known capacitance and inductance, and preserve the counterexample to universal damping.
2. Run `python3 -B -m revc.ring --local`. The [record](../../revc/evidence/ring.json) includes all circuit input hashes and tool references. The matrix solution uses the exact linear ramp response. Refining 30 ps to 5 ps at the worst sampled sum of each group moved the peak by less than 0.018 V. ngspice 47 and Xyce 7.10 ran 40 transients on five circuits, both disturbances and two time-step limits. Their peaks agreed within 0.001 V. Against the analytical solution on each solver's time points, maximum differences were 0.039 V and 0.050 A within the 0.05 V and 0.1 A numerical tolerances. The tolerances are small compared to the plotted waveform discrepancy.
3. Run `python3 -B -m revc.edge_reference --local` to re-read the six scope plots. Local checks need the [manufacturer files](datasheet-log.md), Poppler's pdfimages and Pillow. Without the local flag the tools use retained numerical inputs. Tool pinning and isolation follow the [circuit workflow](../../revc/README.md).

A different C layout needs a fresh extraction of **both** paths of the power loop and the gate return, and measured turn-on and turn-off waveforms at the device pins. Keep this as an architecture test until those exist.
