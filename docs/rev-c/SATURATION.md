# The motor determines the fault margin as its current rises

**A 60 A command needs a measured relationship between current and magnetic flux for the actual winding.** A constant 8.8 µH and a motor reaching 8.8 µH at 60 A produced different peaks after an output fault. At higher current the second winding offers even less resistance to a rapid change in current. Test the motor across current, temperature, frequency and magnetic angle. See the [overload test](WATCH.md) for the starting assumptions.

## A different numerical solver reproduces the modeled magnetic response

The [nonlinear solver](../../revc/plant/flux.hpp) represents a symmetric motor. The torque per ampere from the permanent magnet stays constant except in the separate reduced-magnet trial. Let r be the length in amperes of the rotating current vector. The incremental inductance in the direction of increasing r is `L₀ × [f + (1 − f) / (1 + (r / k)²)]`. Here f is the remaining fraction at high current and k the current halfway through the reduction. Integration gives the flux `L₀ × [f r + (1 − f) k atan(r / k)]`. Dividing this by r gives the inductance for a small change perpendicular to that vector.

The circuit solver enforces a balanced neutral and switch constraints. At each integration step it solves for one common ratio of final flux to final current. Integrating 1.5 times current against the change in flux gives stored magnetic energy. The [bench test](../../revc/test/flux.cpp) applies +32 V and then −32 V along the first phase with no resistance. Flux must equal the time integral of voltage. Over [226,800 steps](../../revc/evidence/flux-test.json) the largest error was 6.19 × 10⁻¹⁵ V·s and the current returned within 5 µA of zero. The [unit tests](../../revc/test/test_saturation.py) also integrate the inductance and stored energy directly at 20 operating points.

The [second solver](../../revc/tools/flux_partner.py) runs [motulator from Aalto Electric Drives](https://github.com/Aalto-Electric-Drives/motulator/tree/9bd7eb1cb258334ce7fd6c4976a884aa613288a6) under the MIT license using its synchronous machine in rotor coordinates. It receives average winding voltage and imposed speed over successive intervals for the first 12 ms. It integrates the incremental slope in 0.002 A steps from 0 to 150 A, inverts the table numerically and integrates flux in time by fourth-order Runge–Kutta. The winding currents from the first solver only enter the comparison. This is a one-way replay. The [earlier constant-inductance experiment](PARTNER.md) feeds both motors back into live control.

The [replay](../../revc/evidence/flux-partner.csv) reduced the largest current-vector difference from 4.74 mA at 1 µs to 1.46 mA at 0.5 µs and 0.413 mA at 0.25 µs. Mean shaft torque agreed within 0.0001 N·m. The largest interval-average torque difference at 0.25 µs was 0.00994 N·m. The two integrations agree on an assumed law. Neither establishes a real motor's saturation or magnet strength.

## Reducing commanded torque alone did not protect the winding

An output writer stuck in one of six drive directions can force current up until the independent detector shuts the bridge off. Reducing the software command from 60 to 50 A reduced the ordinary peaks. It also gave the faulty writer more time to build current. It left the largest fault peak essentially unchanged.

The [175 waveform and detector cases](../../revc/evidence/saturation.csv) reuse [the overload experiment](WATCH.md) with the two real current loops in Verilator and modeled switches. Both motors run in opposite directions on a prescribed speed fixture. Each 50 µs control period has two, three or five complete switching cycles. For normal operation the controller receives a 2.5 ms rise to the desired current. A separate interference model checks whether its normal peaks would cause a nuisance stop. A copied running state then receives an injected erroneous output. No real power stage or motor has been tested.

| 50.4 V, 12 rad/s and 60 kHz unless stated | Peak phase current in normal operation | Setting needed to avoid a nuisance crossing | Highest fault current | Faults above 72 A out of 528 |
|---|---:|---:|---:|---:|
| Fixed 16 µH | 61.57 A | 62.93 A | 69.22 A | 0 |
| Fixed 8.8 µH | 62.99 A | 63.95 A | 70.64 A | 0 |
| 16 µH falling to 8.8 µH at 60 A | 62.98 A | 63.98 A | 71.03 A | 0 |
| Same motor with regulator gains for 8.8 µH | 63.03 A | 64.02 A | 71.04 A | 0 |
| Severe example at 60 A | 64.51 A | 65.22 A | 72.82 A | 166 |
| Severe example, request only 50 A | 53.60 A | 54.29 A | 72.83 A | 191 |
| Severe example, switch at 100 kHz | 62.81 A | 63.50 A | 72.83 A | 167 |
| Severe example, lower the bus to 33.6 V | 63.74 A | 64.68 A | 71.13 A | 0 |

These rows use the proposed 65 A threshold, 0.5 µs sensor lag, 100 ns filter and 25 mV interference pulse lasting 100 ns. The severe synthetic example has f = 0.1 and k = 40 A. Its incremental slope at 60 A is 6.03 µH and the minimum over the 50.4 V healthy trace is 5.59 µH. The less severe example uses the same fraction with k = 60 A. At 50.4 V and 23.87 rad/s, that example already needs 64.96 A. Less than 0.04 A separates the setting from interruption. Neither the threshold nor the 72 A screen is a verified hardware rating.

The [worst injections](../../revc/evidence/flux-fault.csv) include 528 starting conditions per detector at 12 rad/s and 288 at 23.87 rad/s. The 83,520 total counts repeated detectors, settings and numerical resolutions. The failures are deterministic challenges, with no statistical interpretation. A separate short circuit that bypasses the winding needs its own faster protection.

## A second error spent much of the available margin

A 25 mV steady reading error can coexist with a 25 mV switching pulse. The [threshold scan](../../revc/evidence/margins.csv) tests both at 64 to 66 A in 0.5 A steps. It maximizes the smaller of the clearance above a normal peak and the remaining current to 72 A after a fault. The uncertainties may act in different directions on two devices. A negative result means every setting tried fails one or both tests.

| Winding and supply | Best tested setting | Smaller clearance at 12 rad/s | Smaller clearance at 23.87 rad/s with best setting at that speed |
|---|---:|---:|---:|
| 8.8 µH at 60 A, 33.6 V | 65.5 A | +0.521 A | +0.016 A |
| Same, 42 V | 65 A | +0.111 A | −0.541 A |
| Same, 50.4 V | 65 A | −0.094 A | −0.963 A |
| Severe, 33.6 V | 65 A | −0.679 A | −1.400 A |
| Severe, 42 V | 65 A | −0.928 A | −2.050 A |
| Severe, 50.4 V | 64.5 A | −1.720 A | Unchecked |

In the separate 200 ns filter case with 25 mV steady error, a 64.5 A threshold and no pulse, the 8.8 µH-at-60-A example had seven of 528 faults above 72 A. Four times finer integration changed that count to zero. The threshold still interfered with normal current. With the original 100 ns pulse test, refining the severe example changed the required setting by 0.176 A and the worst peak by 0.146 A. The [comparison](../../revc/margin.py) marks cases above 0.25 A separately. This is half a step in the scan and greater than those numerical shifts. It gives no assurance against device or temperature variation.

## Adding inductance costs more than its purchase price

Adding a constant 5 µH to **each phase** in the severe 50.4 V example leaves 0.537 A in the combined-error test at 12 rad/s. This ideal calculation excludes resistance and core loss. A real part can lose inductance where the protection needs it most.

| Series component example per phase | Fixed incremental addition used | Smaller clearance | Added copper heat per motor at 60 A | Three phases, USD |
|---|---:|---:|---:|---:|
| One Vishay surface-mount 3.3 µH | 2.4 µH | −0.163 A | 9.57 W | $29.70 |
| One Würth through-hole 3.3 µH, nominal | 3.3 µH | +0.074 A | 2.11 W | $39.78 |
| Same, reduced 20% then 30% | 1.848 µH | −0.455 A | 2.11 W | $39.78 |
| Two of the reduced examples | 3.696 µH | +0.221 A | 4.22 W | $79.56 |

The [manufacturer and price log](datasheet-log.md) identifies these parts. The fixed additions are approximations. The Vishay point comes from a DC bias curve and the Würth reduction is a sensitivity test. Neither is a guaranteed minimum over the excursion. For 60 A sinusoidal amplitude, 1.5 × 60² × 0.00039 = 2.106 W. The run requires agreement within 1% for the extra copper term, allowing for ripple. All four rows use room-temperature maximum DC resistance. Heat from core excitation, resistance growth, spacing, mounting mass and installation labor remain unpriced.

**Seek a measured winding with sufficient incremental inductance and reduce the independent detector's error and delay first.** Keep the lower supply as an option where speed and power distribution permit. Additional inductors buy too little certainty in these examples to make them standard. Faster switching reduced the operating peaks but barely changed the independent fault ceiling.

Run the [reproduction commands](../../revc/README.md). The [full run index](../../revc/evidence/saturation.json) identifies controller variants, input hashes, software versions, replay files and source revisions. Two full electrical revolutions supply the 12 rad/s averages and four supply the higher-speed averages. Quantify the actual measured winding, sensor and stage before applying these results to any product.
