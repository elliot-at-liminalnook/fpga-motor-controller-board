# Control the whole switching path before adding damping parts

**Carry a short current loop and adjustable gate resistance into the next power-stage experiment.** Start the discrete heavy-motor comparison with 4.7 Ω. Retain 3.3 Ω as the faster alternative. Measure both on the same geometry. The smaller resistor dissipated less heat at high load. The larger one kept more margin at the driver pin during a cold 60 V disturbance. Neither setting works across every assumed path.

## A shorter return changed a 100.67 V peak to 119.30 V

The transistor turns on and off as its gate charges. The driver and the power current share a short piece of the return path near the transistor. The voltage along that piece changes how hard the driver acts. Reducing that coupling can speed an edge while the rest of the loop still stores enough energy to cause a larger spike. Changing only a scalar estimate of total inductance misses this interaction.

The reference [cold disturbance](SWITCH-MAP.md) assumes a 60 V supply, a 0 °C transistor model, 5.25 V driver supplies, fast drive, 3.3 Ω nominal gate resistance and 1.6 nanohenries (nH) of total switching-loop inductance. That includes 0.15 nH shared with the gate return on each switch. The gate loop adds 2 nH. The [case table](../../revc/evidence/trade-limits.csv) compares 33 signed winding currents per design. The unchanged and 4.7 Ω cases come from the [earlier screen](SWITCH-MAP.md). The voltage peaks in different columns can occur at different currents.

| Change from reference | Peak transistor | Lowest driver pin relative to its return | Consequence |
|---|---:|---:|---|
| None | 100.67 V | −0.450 V | Review repetitive voltage near zero current |
| 4.7 Ω gate resistor | 92.22 V | −0.258 V | Lower voltage with the same paths |
| 0.8 nH total only | 81.11 V | −0.535 V | Driver pin still crosses −0.5 V |
| 0.05 nH shared on each switch, same total | 119.30 V | −0.226 V | Every current exceeded 100 V |
| 1 nH gate only | 99.93 V | −0.462 V | Margin smaller than model uncertainty |
| All three shorter paths and 8 Ω high-frequency loss path | 92.09 V | −0.252 V | Check the rise in peak switch current |
| 55 V branch instead of 60 V | 95.04 V | −0.441 V | Depends on absorbing the robot's braking energy |
| Add 470 pF and 1 Ω in series across each switch | 95.52 V | −0.386 V | Extra parts dissipate heat at light load |
| Add 2,200 pF and 1 Ω instead | 80.17 V | −0.241 V | Largest voltage reduction, about 30 A peak damping current |
| Longer paths, 3.3 Ω | 110.71 V | −0.516 V | Both voltage and pin risk |
| Longer paths, 4.7 Ω | 102.25 V | −0.296 V | Gate resistor alone leaves a transient review |

The [long case](../../revc/edge_trade.py) assumes 2.4 nH total, 0.2 nH shared at each switch, 2.5 nH extra gate path and 16 Ω high-frequency loss. The reference uses 12 Ω across the supply inductance. These are circuit hypotheses. There is no extracted C layout. The combined short case in the table uses 3.3 Ω. Its result cannot predict the combined short path with a different gate setting.

## Protect the driver and charging diode as well as the transistor

[The EPC2361 ratings](https://epc-co.com/epc/Portals/0/epc/documents/datasheets/EPC2361_datasheet.pdf#page=1) distinguish 100 V operation from a 120 V repetitive transient at up to 1% duty. The 119.30 V peak leaves less margin than the [reference model errors](TRANSISTOR.md). The same study increased the largest modeled transistor channel current from about 117 A to 137 A in the combined short case. The data sheet's 10 µs pulse currents apply under their stated temperature and test conditions. A modeled nanosecond channel current and a motor phase-current rating describe different things. Check actual pulse shape, heat and the gate and supply paths independently.

The 0.05 nH shared return by itself produced about 122 V at the upper driver supply terminal. A charging diode whose other end stayed at 5 V would see about 117 V in reverse. Both [100 V charging candidates](REFRESH.md) need a different operating condition or a different part if that prediction holds. The 5 V assumption omits anode motion and the actual supply dynamics. A 55 V branch in the table assumes that something else can keep the bus there. Proof requires the [shared power and disconnection](REJECTION.md) system to bound the energy and voltage.

## The heat penalty depends on time spent enabled

The [hot comparison](../../revc/evidence/trade-loss.csv) holds the 48 V supply, 125 °C model, short path and 60 kHz switching fixed. The following averages use equal dwell at both voltage levels. The separate screens include holding and rotating voltage fractions.

| Bridge option | Enabled at zero | 30 A peak | 60 A peak |
|---|---:|---:|---:|
| 3.3 Ω, no damping | 1.51 W | 4.33 W | 13.64 W |
| 4.7 Ω, no damping | 1.53 W | 4.51 W | 14.24 W |
| 3.3 Ω and 470 pF per switch | 1.91 W | 4.55 W | 13.81 W |
| 3.3 Ω and 2,200 pF per switch | 3.35 W | 5.55 W | 14.78 W |
| 4.7 Ω with a 4.0 V floating supply | 1.52 W | 4.87 W | 15.64 W |

The two damping options use one resistor and one capacitor per transistor, twelve extra parts per motor. At zero current the larger circuit uses about 0.87 W in its damping resistors alone. Additional energy also heats the switches. Each resistor and capacitor needs separate pulse and voltage qualification. The weak upper supply case changes the lower supply to 4.95 V from 5 V. It shows why the [recharge study](REFRESH.md) belongs in a thermal comparison.

At 12 rad/s, the [470 pF option](../../revc/evidence/trade-curve.csv) starts beating the 4.7 Ω resistor in power near 33 A. A robot may only spend a small part of its time there. The [duty comparison](../../revc/trade_mix.py) tests all mixtures of the 121 sampled currents consistent with a mean squared peak-axis current no greater than 900 A². This corresponds to the same winding heat as 30 A in the balanced, constant-resistance calculation. The 30 A level is a proposed comparison, with no measured thermal qualification.

For an enabled joint the smallest advantage for 4.7 Ω was about 0.04 W in that comparison. That is small enough for model error to reverse the result. An ideal disabled state changes the answer. At 60 A for one quarter of the time and fully off for the rest, the 470 pF case saves about 0.11 W. Coasting while moving may still generate current. Any support function must remain effective. The off state is a sensitivity test only.

A linear average over a distribution with a single mean-square ceiling reaches its extreme at a single current or at a mixture of two currents on opposite sides of the ceiling. The [extreme mixtures](../../revc/evidence/trade-duty.csv) check both cases, alternative ceilings and the effect of linear interpolation. This exercise omits pulse length, cooling history, transitions between commands, idle electronics and motor iron loss. Use real task traces to check the ranking.

## Two circuit programs checked the changes near their limits

The [initial screen](../../revc/evidence/edge-trade-screen.csv) flags two of 525 pairs of transitions for a smaller time step. A pair includes the two directions of the switch voltage at one signed current. The [completed grid](../../revc/evidence/trade-grid.csv) includes both retries. Keep the original warnings attached to the case identifiers.

The added damping capacitors exposed repeated initialization failures in ngspice 47. Each high-side driver draws from a floating ideal source with exactly one load in this model. The [alternate calculation](../../revc/rail_form.py) replaces that source with a zero-volt current probe. It gives the driver the same voltage difference by subtracting the output pin voltage relative to the switch from the specified bias. The energy calculation still multiplies the measured current by the specified bias. The adapter rejects any additional load on this rail.

Seven of twelve ngspice runs failed with the original formulation in the [paired test](../../revc/evidence/rail-form.csv). All twelve alternate runs completed and matched the original model in Xyce 7.10 within 0.0065 V on transistor peak, 0.00061 µJ on switching energy and 0.044 A on peak channel current. Both programs use the same device equations. Agreement tests the arithmetic and the change of formulation. It cannot compensate for the [device model's errors](TRANSISTOR.md).

The [refinement](../../revc/evidence/trade-verify.csv) uses two programs and two maximum time steps, 25 and 12.5 picoseconds (ps), at 60 selected points. One of the 240 runs stopped after 0.071 ps during initialization. Its [new starting search](../../revc/evidence/trade-retry.csv) preserved the 12.5 ps limit. The [resolution table](../../revc/evidence/trade-resolution.csv) records which cases still cross a device review level after checking the transient and the rate of voltage change. It retains the [existing numerical tolerances](../../revc/edge_check.py) and adds limits of 0.05 A for damping current, 0.04 µJ for damping energy, 0.15 A for transistor channel current and 0.05 nanocoulombs for gate charge. These separate meaningful differences at the displayed scales from numerical noise. They confer no device margin.

## Reproduce the numerical comparisons

Run from the project root with the same locally held model and tools as the [switching study](SWITCH-MAP.md). See the [component and tool sources](datasheet-log.md) and the [build guide](../../revc/README.md). Keep circuit jobs serial. The local option treats a missing model as an error.

```sh
python3 -B -m revc.edge_trade --local
python3 -B -m revc.trade_restore --local
python3 -B -m revc.rail_form --local
python3 -B -m revc.edge_trade_check --local
python3 -B -m revc.trade_retry --local
python3 -B -m revc.trade_result
python3 -B -m revc.trade_mix
```
