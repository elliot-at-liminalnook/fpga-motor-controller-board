# The best unpowered coil still needs a guide and a connected wire

**Treat a coil as an optional source of damping. Keep the spring and load support independent.** When allowed 1.5 mm of sag, the best coil almost doubled the slowest decay rate of a fixed wrist. The conductor that carries the induced current mattered as much as the mechanism. A broken wire reduced that rate to 0.82/s, well below 5.56/s with the hand fixed. A controller needs separate models for a zero-voltage command, disabled transistors and an open wire.

[Registered limits](COIL-TEST.md) · [810 combinations](../../reve/evidence/coil-grid.csv) · [Six selected](../../reve/evidence/coil-chosen.csv) · [Off-design tests](../../reve/evidence/coil-stress.csv) · [Calculation](../../reve/lab/coil.py)

## Travel sets the price of letting the hand yield

A vertically guided 180 g hand hangs from a preloaded spring. A lever moves a horizontal coil r times faster. Its added mass, stiffness and damping at the hand all scale as r². The assumption of a frictionless lever with a 1 g fitting favors the coil. Even so, the best sixfold arrangement nearly doubles the mass that has to accelerate. It turns 4.32 N s/m of near-static electrical damping into 155.6 N s/m. Inductance reduces that benefit at high frequency.

| Element | Sag limit in mm | Lever | Added spring in N/m | Largest sag in mm | Slowest decay /s | With broken wire /s |
|---|---:|---:|---:|---:|---:|---:|
| H2W NCC02 | 1.50 | 6 | 12,000 | 0.327 | 9.62 | 0.82 |
| Dayton ND91-4 | 1.50 | 3 | 0 | 0.377 | 6.17 | 2.94 |
| Ideal viscous element, 65 N s/m | 1.50 | — | 2,700 | 1.453 | 25.14 | — |
| H2W NCC02 | 0.15 | 10 | 27,000 | 0.145 | 7.77 | 0.79 |
| Dayton ND91-4 | 0.15 | 5 | 0 | 0.136 | 5.93 | 4.13 |
| Ideal viscous element, 380 N s/m | 0.15 | — | 27,000 | 0.145 | 7.54 | — |

Each result takes the slowest decay over 20 combinations of sticking contacts and objects at each of five conditions. The wire fault uses nominal mechanics. The ideal viscous element assumes a force proportional to speed, with no seal friction, dead band, temperature change or extra mass. It consumes most of the height margin under a heavy load. The [additional servo study](SETTLING.md) allows active recentering and assumes an exact first-order response. Its light sensor gave 18.7/s in a separate latency sweep. Real sliding can change these rankings.

## A loudspeaker gives an optimistic comparison

The [H2W NCC02-13-010-1MR](https://www.h2wtech.com/product/voice-coil-actuators/NCC02-13-010-1MR) needs a guide. Its 0.25 mm radial clearance, 5.6 mm full stroke and 87 g total mass matter for a builder. The manufacturer lists 5.3 N/A, 6.5 Ω, 1.25 mH and 3.8 g moving mass. The listed continuous 0.5 A implies 2.65 N and 1.63 W, different from the listed 2.9 N and 2 W. Use the lower simultaneous capability for screening. No bearing, body-temperature or elevated duty inference follows. The heavier [Moticont alternative](https://moticont.com/pdf/lvcm-025-029-01M.pdf) has 27 g moving mass, adding 0.972 kg through that lever before any fitting. Keep it out of the search.

The [Dayton driver](https://www.parts-express.com/Dayton-Audio-ND91-4-3-1-2-Aluminum-Cone-Full-Range-Driver-4-290-224?quantity=1) listed at $27.98 per unit before delivery. Its [parameter sheet](https://www.parts-express.com/pedocs/specs/290-224--dayton-audio-nd91-4-specification-sheet.pdf) gives 4.59 N/A, 4.3 Ω, 0.83 mH at 1 kHz, 4.8 g moving mass and 0.96 mm/N compliance. Use 2π × 74 Hz × 4.8 g / 4.24 for mechanical damping, about 0.526 N s/m. Treat these acoustic parameters and ±4.6 mm excursion as provisional small-motion estimates. A cone may flex, age or tear under sustained loading. The 30 W audio rating establishes no continuous holding force. The [smaller exciter](https://www.parts-express.com/pedocs/specs/295-224--dayton-audio-daex25fhe-4-specifications.pdf) omits mechanical damping. Its stated compliance and 1.61 g imply about 7.24 kHz, inconsistent with the listed 224 Hz for a single suspension. Exclude it.

## An independent calculation checks the model

[Behrens, Fleming and Moheimani](https://www.precisionmechatronicslab.com/wp-content/publications/D04a.pdf) studied a suspended mass with a circuit including a capacitor. [Fleming and Moheimani](https://www.precisionmechatronicslab.com/wp-content/publications/J06a.pdf) describe electromechanical coupling and an actively synthesized electrical response. This simpler experiment closes the winding directly and uses no external electricity. Part numbers and source hashes are in the [local index](../../reve/evidence/voice-sources.json).

For support position x, object position y and upward contact force F around equilibrium, the motor current i satisfies L i′ = −R i − r B x′. B denotes force per ampere. The hand obeys M x″ = r B i − K x − D x′ − F. The object obeys m y″ = F. Multiply by the corresponding current or velocity and the electromechanical terms cancel. Energy can leave through winding resistance, contact damping and guide damping only.

In [240 checks](../../reve/evidence/coil-audit.csv), eliminating current and solving the polynomial gave poles within 3.4 × 10⁻¹⁴ relative to the state solution. A 50 µs midpoint integration from a 20 mm/s disturbance closed the energy account within 3.4 × 10⁻¹¹ of initial energy. At 200 ms the square root of state error energy divided by initial energy stayed below 0.000148. Reproduce with `python3 -Bm reve.lab.coil`. This tests a linear sticking model. The [moving grasp](DRIVEN-TEST.md) must also account for the floor, slip and the detector.
