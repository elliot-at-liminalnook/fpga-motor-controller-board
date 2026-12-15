# The heavy switch model matters most at peak effort

**Keep separate heat budgets for holding a load, turning continuously and supplying a pulse.** One phase may carry almost the entire peak current while the joint holds still. A moving joint spreads the work across all three phases. A cooler sized for a rotating motor may miss a stationary hot spot.

At 48 V and 60 kHz, the 125 °C device model predicts **4.33 W per bridge at 30 A and 13.64 W at 60 A**. The [full table](../../revc/evidence/heat-map.csv) gives 420 operating points. These rows average over electrical angle, with equal time assumed on each side of a phase. The low-current point still switches. An inhibited motor would behave differently.

| Winding peak | Switching frequency | First estimate | Nonlinear model | Of which steady loss | Of which switching | Busiest phase at one angle |
|---|---:|---:|---:|---:|---:|---:|
| 0 A | 60 kHz | 1.56 W | 1.51 W | 0.008 W | 1.49 W | 0.50 W |
| 30 A | 40 kHz | 3.35 W | 3.61 W | 2.15 W | 1.44 W | 2.16 W |
| 30 A | 60 kHz | 4.18 W | 4.33 W | 2.15 W | 2.17 W | 2.52 W |
| 30 A | 100 kHz | 5.85 W | 5.77 W | 2.15 W | 3.61 W | 3.23 W |
| 60 A | 40 kHz | 9.49 W | 12.11 W | 9.03 W | 3.07 W | 7.91 W |
| 60 A | 60 kHz | 10.90 W | 13.64 W | 9.03 W | 4.60 W | 8.80 W |
| 60 A | 100 kHz | 13.73 W | 16.71 W | 9.03 W | 7.67 W | 10.56 W |

The conduction model drives most of the change at 60 A. The original calculation used about 1.23 mΩ hot. The [transistor model](TRANSISTOR.md) gives 1.60 mΩ at 50 A and 5 V gate bias. The upper gate uses 4.6 V, which increases resistance further. The estimate at 60 A and 60 kHz falls to 8.93 W at 25 °C. It climbs to 16.26 W with hot devices, low gate voltage and weak drive. Capture gate voltage and electrical loss together over temperature. A heat sink calculation based only on typical room-temperature resistance would have missed that range.

At the hot 30 A hold with realistic voltage fractions, the shaft angle can put 2.52 W in the busiest phase, compared with 1.44 W per phase averaged over rotation. At 60 A the corresponding values are 8.82 W and 4.55 W. These are power estimates during the pulse. Duration, prior use and thermal coupling determine the eventual temperature.

## Compare models at the same supply, current and switching rate

The [first-order calculation](STAGES.md) used typical resistance scaled to 125 °C, a 55.56 ns handoff, a fixed reverse drop and simplified switching energy. This study holds the 48 V supply and current profile fixed, then substitutes the [nonlinear transistor model](TRANSISTOR.md), simulated driver, candidate gate resistance, command delay and computed reverse conduction. The new calculation uses the manufacturer's model at a **fixed** temperature. It predicts heat production under those assumptions. It cannot determine the junction temperature the board will reach.

The [power calculation](../../revc/heat_map.py) first integrates all energies in a pair of opposite edges at the same signed phase current. Subtract the energy of staying at the two steady operating points for the duration of the simulation. At each electrical angle add the appropriate fractions of steady loss back for the complete switching period. This includes conduction through whichever switch carries current, reverse conduction during dead time, overlap, capacitance, gate resistance, modeled leakage and driver loss. Add 5 V times 820 µA of idle driver current per phase. The angle comparison assumes zero ripple. The motion comparison separately includes current changes between edges.

The results cover one bridge driving one motor. The 10 mΩ supply feed in the edge experiment represents an assumed local impedance during switching. The table separates the incremental feed energy from bridge heat. For total supply and wire loss use the [actual current paths](WIRING.md) with a defined copper geometry. A continuous 10 mΩ feeding a switch at 60 A could dissipate 36 W while it conducts. That example explains why a transient damping assumption cannot stand in for real feed resistance.

## A balanced sinusoid supplies a hand check

The phase currents follow three cosines separated by a third of a cycle. Their squares sum to 1.5 times the square of the peak current at every angle. At a 30 A peak the 39 mΩ synthetic winding per phase therefore produces 52.65 W across the motor, with another 0.675 W across three 0.5 mΩ shunts. At 60 A both values quadruple to 210.6 W and 2.7 W respectively. A brief 60 A pulse does not establish continuous 60 A operation.

For rotation, the model applies the voltage needed for winding and cable resistance, ideal motor induction and speed-dependent back voltage. It centers the three voltages within the available supply as the [processor](../../revc/m4/step.c) does. A 12 rad/s joint speed through an eight-to-one reduction gives 96 rad/s at the shaft. At 30 A and a motor constant of 0.08 Nm/A, the ideal electromagnetic output is 230.4 W. We check the sum of phase electrical power against that value plus cable, shunt and winding losses before adding bridge loss. The same calculation at negative speed includes electrical regeneration.

These are estimates for a particular synthetic winding. They exclude the real battery, fuse, local input capacitors, upper supply charging path, logic supply, sensor electronics, cooling hardware, magnetic loss, bearing friction, gearbox heat and physical motor limits. The [reference measurement](STAGES.md#the-published-thermal-data-disagree-with-a-simple-prediction) cannot determine the temperature of a different assembly.

## Numerical resolution has a smaller effect than the device assumptions

We integrated at 1,440 equally spaced electrical angles. Changing to 360 altered bridge power by at most 0.00029 W. Using straight lines between the signed current points instead of a shape-preserving cubic changed it by up to 0.035 W. At 270 [withheld interior points](../../revc/evidence/heat-holdout.csv), the cubic prediction missed by at most 0.065 µJ per pair, 0.0065 W for steady loss and 1.12 mV for average voltage correction at 60 kHz. Interpolation error and simulator agreement do not bound physical error.

Run `python3 -B -m revc.heat_map` after the [switching and startup checks](SWITCH-MAP.md). The [manifest](../../revc/evidence/heat-map.json) includes the source identities and 375 comparisons against the independent energy summation. Use the [overload study](WATCH.md) to judge whether a lower frequency is feasible for the winding.
