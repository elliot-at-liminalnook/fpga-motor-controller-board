# A low-cost magnet can pull harder than the fingertip

**Keep the magnet on the carrier housing, away from the sensing spring.** A second D66 magnet 40 mm away on the same axis can pull with about 15 gram-force (gf). Even the weaker effect on the energized coil reaches 0.054 gf. Nearby fingers, motors, fasteners and steel objects could invalidate a stationary calibration. The [proposed winding](WINDING.md) cannot claim sub-gram precision in that environment.

## The load path determines what the sensor misses

A magnet attached to the moving carriage can pull it directly. A magnet attached to the housing transmits most of this force through the robot structure. Either can attract a steel object. A gauge behind the pad measures load through the pad. It cannot see a magnetic force that bypasses it. The object can move even after the pressure display reads zero.

Here two identical tools face along the same axis. We integrate one magnet's field over the other's equivalent surface currents. The coil entries are the absolute changes in axial effort for a fixed centre current supporting 0.318 N plus 1 gf. A regulator can oppose a slowly changing force, subject to bandwidth and remaining travel. The calculation below gives the open-loop disturbance.

| Centre spacing | D66 magnet pair | D66 coil change | Two D63 magnets in each tool | D63 coil change |
|---|---:|---:|---:|---:|
| 20 mm | 247.6 gf | 1.638 gf | 150.3 gf | 0.0683 gf |
| 40 mm | 14.97 gf | 0.0536 gf | 2.44 gf | 0.0107 gf |
| 60 mm | 2.92 gf | 0.0070 gf | 0.213 gf | 0.00172 gf |
| 100 mm | 0.377 gf | 0.00054 gf | 0.0099 gf | 0.00015 gf |

The [spacing study](../../../revc/force/evidence/winding_neighbors.csv) also predicts an axial field of 2.46 millitesla 40 mm from D66. For the two opposed D63 magnets it falls to 0.67 millitesla. Check encoder errors at the installed angle, separation and local field. A geometry with one inverted magnet 4% weaker also appears in the data. These are coaxial examples. They exclude side loads and twisting moments.

The more compact D55 still pulls with 82.2 gf at 20 mm and 4.98 gf at 40 mm. A perfectly permeable infinite flat plate at half the tabulated distance gives a useful comparison for one magnet. Its field is equivalent to an image magnet the same distance beyond the plate. This comparison neglects saturation, shape and material effects. For two opposed magnets the order of the reflected pair reverses. Use only the force magnitude for identical halves here. Directly measure the pull near intended objects and during release before considering a bare permanent magnet. A flux return or shielding needs its own field, mass, heating and clearance analysis. The D63 pair adds about **11.6 N** of internal repulsion across its spacer.

## How much heat can escape matters more than the centre rating

At 35 °C ambient with 150 kelvins per watt from the coil to the room, D66 reaches about 49 °C after five minutes at centre. At 1.4 mm extension it reaches the end of the 60 °C model range after **155 s**. The extended stroke demands extra current for two reasons. The spring pulls harder and the magnetic coefficient falls.

| At 1.4 mm, 1 gf contact | Copper loss at 60 °C | Maximum thermal resistance at 35 °C for 60 °C equilibrium | Time to 60 °C with 150 K/W |
|---|---:|---:|---:|
| D55 narrow | 655 mW | 38.2 K/W | 74 s |
| D66 | 390 mW | 64.1 K/W | 155 s |
| Paired D63 | 583 mW | 42.9 K/W | 62 s |

The [thermal comparison](../../../revc/force/evidence/winding_heat.csv) uses a single temperature for the wire and magnet. Stored heat uses only bare wound copper at about 385 J/(kg·K). All wire loss enters that node. Resistance rises 0.393% per degree above 20 °C. Magnet strength falls 0.12% per degree from a different manufacturer's reversible material curve. Drive current increases to maintain the same static force. Heat leaves in proportion to temperature above ambient. We stop after 300 seconds or at 60 °C, the limit of that material proxy.

The thermal paths of 60, 150 and 300 K/W are scenarios. The model excludes local hot spots, external heat from the driver, insulation, real contact area, active cooling and the magnet's own time lag. A 60 °C cutoff in this comparison gives no safe touch or duty rating. [Material data and field references](SOURCES.md#estimate-a-small-actuator-from-copper-and-magnets).
