# Holding still is harder on the hottest switch

**Keep the purchased x1 in the comparison. Test low-speed torque separately from running power.** In the 33.6 V example the drive's board sensor reaches about 67 °C at 30 A. The hottest transistor inside it can reach about 107 °C at a stationary angle, versus 73 °C when rotating. Knowing the board temperature alone would miss a consequential limit.

This is an independent calculation with the [manufacturer's published data](../../revc/reference/mjbots/README.md). The semiconductor junction is the active material inside the transistor. The model estimates its temperature. No controller, software image or cooling assembly was tested physically.

## A hot joint can lose part of a peak command

For the [heavy job](ACTUATOR.md), start at a steady 30 A and request 60 A for 200 ms. Use the x1 with the 12 V fan model at 40 °C ambient. The estimated steady ceiling is the largest constant current consistent with the modeled thermal protection at every tested angle. Temperatures in this table assume equal high and low switch conduction time. The pulse calculation uses a more detailed estimate of that time and the decreasing current limit.

| Bus / switching frequency | Stationary hottest switch at forced 30 A | Stationary current ceiling | First trim of 60 A | Last stationary current | Last rotating current, thermal check only |
|---|---:|---:|---:|---:|---:|
| 24 V / 15 kHz | 97 °C | 39.1 A | None | 60 A | 60 A |
| 29.4 V / 15 kHz | 103 °C | 37.2 A | None | 60 A | 60 A |
| 33.6 V / 15 kHz | 107 °C | 35.9 A | 156 ms | 53.5 A | 60 A |
| 33.6 V / 20 kHz | 120 °C | 32.4 A | 26 ms | 39.8 A | 60 A |
| 42 V / 20 kHz | 132 °C | 29.8 A | Starting hold unavailable | — | 60 A |
| 48 V / 15 kHz | 119 °C | 32.7 A | 33 ms | 40.9 A | 60 A* |
| 48 V / 24 kHz | 156 °C | 25.5 A | Starting hold unavailable | — | 60 A |

\* At 48 V and 15 kHz the separate [electrical power limit](COMMERCIAL.md) prevents 60 A at 12 rad/s. An impossible starting hold gets no pulse result. The forced-current temperature in that row shows why the drive must reduce torque. It is outside the protected trajectory.

The [227 comparisons](../../revc/evidence/junction.csv) include different supplies, drive types, ambient temperatures, coolers and gears. A [1 ms pulse record](../../revc/evidence/junction-pulse.csv) shows current falling near the end of the 33.6 V case. At that operating point the thermal limit reduces the integrated current request by 1.6% at 15 kHz or 25.9% at 20 kHz. The latter could matter for a robot catching its weight.

- **A different reduction helps.** With a 12 to 1 gear, equal nominal output torque needs 20 A steady and 40 A peak. The stationary model delivers that pulse in all seven rows. Check the mechanical conditions and power path before taking credit.
- **The surrounding air matters.** The 33.6 V, 15 kHz stationary case ends at 60 A with 25 °C air and 43.6 A with 50 °C air. Data from one bench cooler cannot establish performance inside a shared enclosure.
- **A lower bus has a cost.** A seven-cell example reaches 29.4 V full and 20.3 V low. That clears the original winding's steady voltage calculation. The 12 to 1 alternative needs 20.35 V in the highest-demand case before adding cable loss. Test an eight-cell supply with the 12 to 1 candidate.

## How much current does a temperature limit remove?

The [x1 family defaults](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/fw/bldc_servo_structs.h#L537-L562) reduce the ceiling over 90–105 °C at the board sensor and 115–140 °C at the estimated junction. The [configuration](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/fw/bldc_servo_structs.h#L673-L686) and [limit calculation](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/fw/bldc_servo_control.h#L995-L1034) give a 120 A ceiling minus 140 A times the larger fraction through those two ranges. The fraction has a floor of zero. Current has a floor of zero as well. A 60 A command starts losing current above about 96.4 °C board or 125.7 °C junction. The corresponding junction threshold for a 30 A command is 131.1 °C. Neither 115 °C nor the calculator's 125 °C screen alone states the deliverable current.

The [temperature solver](../../revc/junction.py) uses a separate board temperature fit and a per-transistor estimate of the difference above the temperature sensor. Adding both sets of heat as independent electrical losses would double count part of the same power. The [upstream estimator](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/fw/fet_thermal_model.h#L39-L107) describes the two thermal networks. Each has six transistor junctions and six pads, coupled to local copper, a sensor, the rest of the board and ambient air. One adds a heat spreader. Use the larger estimated temperature at each transistor. A fan changes the board-to-air estimate. Stronger contact in the actual robot still needs evidence.

## Which model is most credible?

**Prefer the coupled heat-flow result with estimated duty for this comparison.** It follows the [firmware's thermal equations](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/fw/fet_thermal_model.h#L706-L767) and the [balanced duty calculation](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/fw/bldc_servo_control.h#L864-L887) more closely than applying all semiconductor heat directly to the copper. The simplified [public calculator](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/docs/mpat.html#L1388-L1435) lets heat reach the pad immediately. Under identical half-duty assumptions, the two models predict 56.6 and 53.7 A respectively at 200 ms. Estimating the fraction of each switching cycle used to sustain current through 42 mΩ drops the coupled result to 53.5 A. Increasing that resistance to 56 mΩ gives 52.9 A. The similar first and last estimates at 42 mΩ involve two separate effects.

The [refinement comparison](../../revc/evidence/junction-refine.csv) varies the heat model, orientation, conduction and step size. The coupled calculation at 1 ms and 360 angles gives 53.55 A. A matrix exponential at 0.25 ms and 1,440 angles gives 53.58 A. The fixed point at steady state requires less than 10⁻⁸ °C change. Tests compare two separate networks, one switch, heat balance and analytical temperature steps.

The pulse uses an ideal current request rate of 10,000 A/s and a 1 ms limit update. At rest each angle stays fixed. Above 50 electrical cycles per second the manufacturer uses a revolution average. The 12 rad/s reference corresponds to 107 electrical cycles per second. Treat intermediate speeds, motor temperature, current ripple, low-speed field angle, controller startup with a hot motor, sensor errors, cooling contact and the particular firmware installed as unverified. The 200 ms comparison does not set a permitted pulse time. All installed-system and support gates remain open.
