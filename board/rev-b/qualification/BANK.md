# The brake can concentrate current in a single capacitor

**Keep the sixteen 100 µF parts for review. Qualify replacements as a bank.** In all 128 trials where one capacitor had lower internal resistance than the others, it carried the most alternating current. Moving it to the opposite end of the board did little to help. A single replacement among aged parts deserves a specific heating test.

The simulation covers Revision B PCB SHA-256 `e631886711e3396d03088405a5d8bb518c564e266311212975fcb70307b5f1b6`. The battery starts at 50.4 V and accepts no returned energy. The two independent brakes dissipate energy from the motors. The measured performance of this assembly remains unknown.

## The most important ripple occurs below 10 kHz

The brakes turn on and off to regulate the shared supply. This cycles current through the capacitors. The table reports the largest alternating root mean square (RMS) current and the frequency carrying the most energy. The input column gives current **returned to the supply** by both motors together. It differs from the current in a motor winding.

| Capacitors and brake circuit | Input | Largest ripple | Dominant frequency | Share of mean square below 10 kHz |
|---|---:|---:|---:|---:|
| Sixteen identical parts, 0.9 Ω and 2 µH per brake | 30 A | 1.863 A at C1101 | 4,752 Hz | 78.4% |
| Same | 90 A | 1.915 A at C1201 | 4,735 Hz | 77.9% |
| One 120 µF, 11 mΩ part among fifteen 80 µF, 22 mΩ parts | 30 A | 2.730 A at C1101 | 5,662 Hz | 77.2% |
| Same parts with 0.81 Ω and 0.5 µH | 30 A | 3.087 A at C1101 | 6,366 Hz | 73.7% |
| One 120 µF, 22 mΩ part among fifteen 56 µF, 44 mΩ parts, 0.9 Ω and 2 µH | 30 A | 3.655 A at C1101 | 7,843 Hz | 81.1% |
| Last case with 11 mΩ for C1101, 0.81 Ω and 0.5 µH | 30 A | 4.363 A at C1101 | 8,849 Hz | 70.8% |

At 30 A with identical parts, the first external resistor dissipates 1,576 W on average during the observation window. At 90 A the first brake stays on at 3,213 W while the second cycles at 1,625 W. At 60 and 120 A steady return, one or both switches stay on and low-frequency ripple falls sharply. These short stress cases make no claim about sustained braking.

For the two mixed-age scenarios, the replacement carried 3.51–4.36 A across all 16 positions and both test currents. The largest inferred internal dissipation need not coincide with the largest current. At 30 A, C1101 dissipates an estimated 0.294 W at 22 mΩ versus 0.209 W at 11 mΩ in the last two rows.

The [TDK rating](https://product.tdk.com/en/search/capacitor/aluminum-electrolytic/hybrid-polymer/info?part_no=B40910A0107M100) of 3.2 A applies at 100 kHz and 125 °C. The 22 mΩ maximum equivalent series resistance (ESR) applies at 100 kHz and 20 °C. **Neither point establishes allowable ripple here.** The model holds ESR constant. The 11 mΩ example tests sensitivity. The 56 µF and 44 mΩ example combines a low starting capacitance with the useful-life changes on page 3 of the TDK sheet. It does not predict a service life or a likely population.

Get impedance, permissible ripple and heating data across the actual frequency and temperature range. Combine the brake spectrum with [motor switching](SWITCHING.md) and verify temperatures during repeated stops. A single nominal rating cannot settle the replacement policy.

## The June 2026 drawing confirms the installed size

[The newer TDK sheet](https://www.tdk-electronics.tdk.com/inf/20/30/db/aec/b40910.pdf#page=5) matches the January 2025 values for both candidates. The [comparison](bank_choices.py) checks the 80 V row, 100 suffix, body dimensions, weight, tape pocket and reel count. Page 9 leaves the 135 °C ripple column empty on both 80 V parts. Page 3 limits the 135 °C life condition to 25–63 V parts. The series title alone cannot extend the installed rating.

The current sheet recommends 0.20 mm of paste on page 5. Its page 11 reflow profiles permit one cycle at a 260 °C peak or two at 245 °C under the stated time limits. Confirm the actual profile and [stencil thickness](PRINT.md) for the complete assembly. Page 10 changes the number of 400-piece reels per shipping carton from five to six. The 100 µF electrical row and 13.8 mm tape pocket depth stay the same.

## Both capacitor choices need the same lands

The [TDK B40910 drawing](https://www.tdk-electronics.tdk.com/inf/20/30/db/aec/b40910.pdf) gives two 4.40 × 4.70 mm pads with a 3.90 mm gap for the vibration-resistant base. The final three digits `100` select this base. Drawing pages 5, 9 and 10 distinguish its body, ordering code and carrier. The recommended 200 µm printing thickness needs a [separate process review](PRINT.md).

| Per complete board | Fitted B40910A0107M100 | [Candidate B40910A0117M100](https://product.tdk.com/en/search/capacitor/aluminum-electrolytic/hybrid-polymer/info?part_no=B40910A0117M100) |
|---|---:|---:|
| Nominal capacitance | 1,600 µF | 1,760 µF |
| Maximum height | 13.1 mm | 17.1 mm |
| Approximate mass | 27.2 g | 35.2 g |
| Nominal energy at 50.4 V | 2.032 J | 2.235 J |
| Catalog ripple per part, 100 kHz and 125 °C | 3.2 A | 4.1 A |
| Maximum ESR per part, 100 kHz and 20 °C | 22 mΩ | 16 mΩ |
| Indicative cost at the 100-piece price | $20.00 | $27.52 |

Use the 80 V marking **K**. The carrier sketch shows the negative band toward the sprocket holes. On this board the negative end faces right at 0° and left at 180°. Confirm the actual reel, feeder setup, paste volume and installed height before any assembly decision. The archived January 2025 PDF has SHA-256 `8823bcdeaf30bc9437b85aa94916347ce8de74d6332075a94296057146174e3c`. The online June 2026 ordering table on page 9 provides a second visual comparison. Its bytes remain unpinned.

Cached US Mouser listings on 14 December 2026 showed [the fitted part](https://www.mouser.com/en/ProductDetail/TDK/B40910A0107M100?qs=sGAEpiMZZMsh%252B1woXyUXjwy5MRWa%2Fhj0QchHBg1Qjyk%3D) at $1.25 and [the taller part](https://www.mouser.com/en/ProductDetail/TDK/B40910A0117M100?qs=HMhDvBYWqvNMscp1297gWQ%3D%3D) at $1.72 for 100 pieces. The snapshots showed zero and eleven pieces respectively. Neither establishes stock for one board. Exclude freight and taxes. Confirm availability, height, surge current and startup delay before considering a change.

## A cheaper brake depends on the robot's speed

**Keep both external paths in the design.** A higher resistance lowers switch current but absorbs less power. With 120 A returned to two 0.99 Ω loads and reference voltages at 2.516 V, the calculation reached 60.04 V. Use the [earliest overvoltage comparison](../fields/POWER.md) at 58.05 V to identify a fault. Behavior beyond that crossing is outside this test.

The earlier [shared stop model](../../../revb/shared_dump.py) derives joint torque from the motoring efficiency. With two axes at 60 A and 12 rad/s it returns up to 829 W and 38.94 J over 93.9 ms without electrical losses. The full stop calculation gives 1.226 A maximum RMS per capacitor and 1.677 A in the worst 1 ms interval for the matched bank.

The alternative test fixes motor current while the load drives the motor. Each joint uses 0.2 kg·m² inertia, 8:1 gearing, 0.08 N·m/A and a 9 N·m driving load from the [provisional H profile](../../../revb/profiles.json) and stop fixture. At 60 A and ideal efficiency, the two motors together return 922 W initially and 37.62 J over 81.63 ms at 12 rad/s. Doubling speed doubles initial power and quadruples the energy if the motor can sustain this current. Backdrive losses shorten the stop for the same rotor current.

The following trials use the first 2 ms, one board, one working brake and 10% high resistance. They assume ideal mechanical efficiency and zero electrical loss unless stated.

| Nominal resistor | Initial speed | Result at the board input |
|---|---:|---|
| 3.0 Ω | 12 rad/s | Reaches 55.44 V with D1 unavailable |
| 3.0 Ω | 24 rad/s | Crosses 58.05 V at 0.506 ms, or 0.935 ms with estimated electrical losses |
| 2.2 Ω | 24 rad/s | Crosses at 0.699 ms |
| 1.5 Ω | 24 rad/s | Reaches 55.46 V with 33.36 A peak brake current |
| 0.9 Ω | 24 rad/s | Reaches 55.46 V with 55.15 A peak brake current |

Two working 3.0 Ω branches reached 55.43 V at 24 rad/s. Returning two boards' power at 12 rad/s into one local bank and one working 3.0 Ω branch crossed at 0.508 ms. The short test excludes full pulse heating. The `energy_J` column of `brake-onset.csv` integrates the 2 ms window only.

At 12 or 24 synchronized controllers the 12 rad/s example implies 11.06 or 22.12 kW initially. At 54 V, five or nine shared 0.9 Ω sections respectively include one spare and allow 10% high resistance and a 10 mΩ switch. Each ideal bank can store only 0.664 J between 50.4 and 58.05 V. A central resistor cannot absorb energy across an open connection. Size local protection for isolation events. Use actual joint speeds, coincident stops, pulse ratings, harness losses and cooling to price the installed system.

## How to check the result

The [reproduction commands](README.md#check-the-complete-brake-capacitor-bank) write tables to `out/qualification/live`.

1. `bank_ports.py` solves the filled positive and ground copper separately at 28 and 32 ports. It uses 35 µm foil and 25 µm hole walls at 100 °C. Reciprocity, passivity and direct mixed-current solutions check the matrices. At the 0.07 mm mesh, reconstructed voltages agree within 2 × 10⁻¹³ mV. This checks the algebra.
2. `bank_cycle.py` connects 12 phase capacitors, C1101 and C1201 by the brakes, and C1001 and C1002 at the input. The default current enters equally through A-W and B-U and returns through A-V and B-V. The reverse assignment is a sensitivity test. The divider and filter values come from the schematic. Comparator delay is 1 µs, sink resistance 44 Ω and gate delay 0.3 µs. The load paths use 10 mΩ on and 14 mΩ recirculating. These are estimates.
3. `bank_ripple.py` integrates each linear state with a matrix exponential and samples events every 0.1 µs. It checks current and energy balance in 36 runs of 6 ms. It uses complete cycles after the first third or the second half when there are too few cycles. Across ten paired checks, refining the mesh from 0.14 to 0.07 mm or halving the time step changed the peak input voltage by at most 1.14 mV, ripple by 1.63 mA, rate by 7.72 Hz and average load power by 0.185 W.
4. `bank_spectrum.py` checks that the Fourier components recover the time-domain mean square for 704 records. Eight finer-time comparisons changed ripple by less than 3.52 mA and voltage by less than 1.58 mV. `bank_mix.py` compares 2,048 capacitor results while moving one outlier.
5. `bank_motion.py` runs 15 stop simulations. `brake_margin.py` compares 960 analytical combinations plus 12 paired onset runs. The onset checks allow 0.01 ms crossing-time and 25 mV peak-voltage differences after halving the step. The calculations omit detailed cable waves, switching edges, brake supply collapse, mechanical support and actual motor control. Keep the [power loss hold](../../../docs/rev-b/POWER.md).
