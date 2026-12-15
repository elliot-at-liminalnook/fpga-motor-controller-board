# The 60 A test needs a good path through the board

**Keep the 60 A test and include the mounting surface.** In the nine-cell stationary comparison, a 200 ms pulse on two neighboring heavy drives would need a plate below 45 °C if all switch heat escaped through one example insulating pad. Using a 12 to 1 gear for the same joint torque cuts the pulse to 40 A and raises that limit to about 88 °C. Neither number is a part rating.

## Compare two transmissions at the same torque

The four-card group includes two heavy motors, an arm, a light joint and their gateway. Both heavy motors go to twice their working current together. Use the [installed second supports](INSTALLED-SUPPORT.md), a common local 37.8 V, 60 kHz switching and [losses calculated at 125 °C](RAIL-POWER.md). The table uses stationary currents. Average heat around a revolution can hide a hot device during a hold.

| Stationary power estimate | 8 to 1 normal | 8 to 1 pulse | 12 to 1 normal | 12 to 1 pulse |
|---|---:|---:|---:|---:|
| Heavy phase amplitude | 30 A | 60 A | 20 A | 40 A |
| Hottest switch | 1.52 W | 5.49 W | 0.82 W | 2.53 W |
| Six switches and drivers | 4.08 W | 13.37 W | 2.35 W | 6.47 W |
| One complete heavy card | 11.87 W | 31.05 W | 8.39 W | 16.77 W |
| Shared four-card group | 35.15 W | 73.52 W | 28.20 W | 44.95 W |

The [48 load cases](../../revc/evidence/contact-heat-losses.csv) include phase sensors and copper, local capacitor loss, controls, brake conversion and branch isolation. Only the shared group includes the gateway and neighbors. Count winding, power and phase cables, contacts and external coils outside this thermal volume. At speed the model budgets for the worst instantaneous switch location as if it stays hot throughout. That pessimistic test does not resolve temperature over a revolution.

## The insulating layer can dominate the top path

The [EPC2361 drawing and thermal model](datasheet-log.md#switch-temperature-depends-on-the-mounting-surface) give an exposed surface of just 11.62 mm² connected to the source terminal. An electrically common plate requires insulation. With a 1.016 mm TGP 6000ULM pad compressed 20%, using thickness and conductivity alone gives 11.66 K/W. Scaling the manufacturer's fixture result to that area gives **16.10 K/W**. One kelvin per watt means a 1 °C difference for each watt of heat. The 0.254 mm TSP 3500 example gives 18.32 K/W at 50 psi, despite the thinner material. See the [contact comparison](../../revc/evidence/contact-heat-contact.csv). Surface flatness, pressure, contact area, lateral spreading, pads over multiple chips and permissible package force all need confirmation.

Allow the pad to store heat. Use a fixed far surface, constant area and heat flowing straight across the layer. Assign the excess over bulk resistance to contact with no heat storage. The following limits keep the modeled hottest junction inside the 125 °C comparison, with a pulse once every 10 seconds.

| Pulse length | Plate limit, 30 to 60 A | Plate limit, 20 to 40 A |
|---|---:|---:|
| 1 ms | 79.0 °C | 102.5 °C |
| 10 ms | 72.8 °C | 99.8 °C |
| 50 ms | 61.9 °C | 95.2 °C |
| 200 ms | 44.5 °C | 87.7 °C |
| No storage in the pad, 200 ms | 35.3 °C | 83.7 °C |

With a 70 °C plate at thermal equilibrium the top path alone could remove about 3.37 W at the study temperature. At 5.49 W at least 39% would have to leave another way. This steady calculation does not decide the instantaneous heat split. Keep the manufacturer's two separate package responses separate. Connecting their internal model elements as if they were physical layers would have no documented basis.

## Set a measurable goal for the board and shared cooler

Consider a shared plate with 40 joules per kelvin of thermal capacity and 1 K/W to 40 °C air. Assume an additional 5 K/W from each device's board contact to that plate. Those are trial values. With both heavy cards drawing their 200 ms pulses, the [periodic comparison](../../revc/evidence/contact-heat-periodic.csv) gives these limits.

| Stationary pulses | Shared plate | Junction with 5 K/W | Most board-to-plate resistance allowed per hot switch |
|---|---:|---:|---:|
| 30 to 60 A every 10 s | 76.0 °C | 111.8 °C | 7.41 K/W |
| 30 to 60 A every 2 s | 79.1 °C | 114.8 °C | 6.86 K/W |
| 30 to 60 A every 0.5 s | 90.6 °C | 126.3 °C | 4.76 K/W |
| 20 to 40 A every 10 s | 68.6 °C | 85.0 °C | 20.83 K/W |
| 20 to 40 A every 0.5 s | 74.9 °C | 91.4 °C | 18.31 K/W |

The operating ceiling of the EPC2361 itself is 150 °C. The comparison stops giving design credit above 125 °C because the input model uses the 125 °C device curve. Values beyond it flag a failed assumption. At 60 A every 10 s the example accepts up to 1.37 K/W to air for the shared cooler or 4.00 K/W for an individual 10 J/K card with its own cooler. The next useful input is the temperature difference between the hottest device's board contact, its neighbors and the cooler. Check the sensors, driver, capacitor bank, thermal interface, mounting force and independent overtemperature stop separately.

If heat removal from the shared plate disappeared but contact remained, 35.15 W would raise the plate temperature initially by 0.88 °C/s. With both heavy pulses active the rate becomes 1.84 °C/s. A broken contact is a different failure. The junction can rise before the common plate registers any change. Neither calculation establishes a safe shutdown delay.

## How the comparison was checked

Run `python3 -B -m revc.contact_heat --local`. The [record](../../revc/evidence/contact-heat.json) identifies the input hashes. The [calculation](../../revc/contact_heat.py) uses a steady heat source plus a repeating step. For each resistance R and heat capacity C, the step contribution per watt at its end is `R × (1 − exp(−on/RC)) / (1 − exp(−period/RC))`. The three terms in each package model sum to 1.5103 K/W through the board or 0.2398 K/W through the top. The device sheet rounds these to 1.5 and 0.2. The [32 chart comparisons](../../revc/evidence/contact-heat-pulse.csv) differ by at most 0.010 and 0.007 K/W respectively. These short-time errors are significant fractions of the first readings.

For the pad, solve the heat equation with 32 terms, using 6 W/(m·K), 3,200 kg/m³ and 1,000 J/(kg·K). Count omitted fast terms at their final values. Adding fixed-boundary temperature rises assumes the full device power also drives the pad. The shared plate takes all local card heat. This is an estimate of the cooling requirement, without an identified assembly or a coupled transient model.

The [independent tests](../../revc/test/test_contact_heat.py) solve periodic temperatures with matrix exponentials and compare a 48-cell numerical slab within 0.017 K/W. Increasing the electrical angle grid from 720 to 2,880 changed the peak device loss by less than 0.00007 W. Those checks leave the [actual contacts and 672 boundary cases](../../revc/evidence/contact-heat-boundary.csv) dependent on the stated assumptions.
