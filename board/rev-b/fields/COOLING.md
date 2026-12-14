# Airflow helps the power stage more than extra contact area

**Keep sustained 30 A per motor open.** At that hold current, the calculated switch area reaches 141.5 °C on the 1 °C/W heatsink. Airflow alone removes about 15 °C. Doubling contact conductance removes about 4 °C. Extra contact area by itself removes less than 1 °C. Prioritize a path for air across the board and a lower-loss hold strategy before adding machined contact strips.

This comparison uses PCB `e631886711e3396d03088405a5d8bb518c564e266311212975fcb70307b5f1b6`. Both motors hold against load in 45 °C air. A-W and B-U each carry 30 A. Each remaining phase carries −15 A. The two motors switch together at 20 kHz. The [loss model](heat_load.py) fixes the heat at 55.101 W. These are steady board temperatures. A hotter semiconductor can dissipate more power.

## The present sensor sees a much cooler part of the board

| Cooling study | Switch area peak | Q301 tab mean | TH301 sensor mean | Shared metal |
|---|---:|---:|---:|---:|
| Frame, 2 °C/W | 154.5 °C | 144.1 °C | 96.3 °C | 88.6 °C |
| Heatsink, 1 °C/W | 141.5 °C | 131.0 °C | 84.0 °C | 75.0 °C |
| Same sink with extra patches | 141.1 °C | 130.7 °C | 83.2 °C | 75.9 °C |
| Same sink with twice the contact conductance | 137.5 °C | 127.1 °C | 82.1 °C | 75.2 °C |
| Same sink with airflow | 126.5 °C | 116.3 °C | 68.1 °C | 62.5 °C |
| All three changes, 1 °C/W | 122.7 °C | 112.5 °C | 66.2 °C | 62.8 °C |
| All three changes, 0.25 °C/W | 113.9 °C | 103.7 °C | 58.6 °C | 53.4 °C |

[Compare heatmaps](../out/fields/heat/options/cooling.png) · [All 35 boundaries](../out/fields/heat/options/options-0.5.csv) · [Land temperatures](../out/fields/heat/options/land-0.5.csv)

These trials use a heat transfer coefficient of 7 W/(m²·K) in still air and 25 W/(m²·K) with airflow. Better contact doubles the assumed conductance from 1,500 to 3,000 W/(m²·K). The extra patches increase total contact area from 13,952 to 16,804 mm². The three changes together still miss the 110 °C comparison at 20 kHz and 30 A per motor.

The [temperature cutoff](TEMPERATURE.md) can miss this local heating. Better air circulation also cools the sensor. Check both switches, their tabs and the sensor during stationary loads and a fan failure. A software current limit needs an independent fallback. The 110 °C board comparison is a design screen. A power rating needs actual junction and solder temperatures, a duty cycle and defined cooling.

The [independent calculation](../independent/THERMAL.md) gives 151.1 and 138.0 °C for the first two power-stage peaks. Its warm-up curve misses the comparison limit by a wide margin. Do not infer a safe duration for 60 A. The other rows use the primary method only.

## Frame cooling flags five more positions than the heatsink

**Check both cooling arrangements.** Eight transistors cross the 110 °C peak board screen on the frame. Four do so on the heatsink. Q102, Q202, Q502 and Q602 account for the difference. Their hottest drain-tab cells reach 114.7–115.7 °C on the frame. Both sockets exceed 85 °C mean land temperature on the frame. Only J2501 exceeds that comparison on the heatsink. J2502 reaches 86.6 °C and 79.0 °C respectively. The [component table](../qualification/REPORT.md) tests each arrangement separately.

Two other results illustrate why the type of limit matters. Average land temperatures at U2101 and U2401 reach 85.7 and 85.9 °C on the frame. TI specifies an **air** temperature range up to 85 °C for [AM26LV31EIPWR, SLLS848C p. 4](https://www.ti.com/lit/ds/symlink/am26lv31e.pdf#page=4) and [DP83825IRMQR, SNLS638C p. 5](https://www.ti.com/lit/ds/symlink/dp83825i.pdf#page=5). Check local air and junction temperatures. Neither quoted land average establishes an ambient temperature violation.

## The sockets depend on how the FPGA loses heat

The full input power of the field-programmable gate array (FPGA) module is 2.697 W in this study. Assigning all that heat to the two supply connectors in proportion to electrical power puts 2.567 W into J2501. That concentrates heat into 8.4 mm². On the 1 °C/W heatsink its calculated land average reaches 128.2 °C. Changing the grid from 1 to 0.5 mm shifts that mean by 7.4 °C. In this trial the hottest point anywhere on the board is 143.7 °C near the module, above the 141.5 °C switch-area peak. The [Hirose connector](../qualification/DEVICES.md) has an 85 °C limit including its own heating.

A [second model](thermal_ports.py) allows the module to lose heat directly and through both connectors. It solves the board response to a watt at each socket. The conductance between each socket and a uniform module can carry heat in either direction. The following ranges span 5, 20 and 80 °C/W per connector. The board uses the 1 °C/W heatsink.

| Direct module cooling to air | J2501 mean | J2502 mean | Module |
|---|---:|---:|---:|
| None | 101.6–103.4 °C | 98.9–100.4 °C | 107.7–209.0 °C |
| 40 °C/W | 78.1–86.1 °C | 76.3–85.4 °C | 89.7–115.1 °C |
| 20 °C/W | 71.2–77.6 °C | 70.2–77.1 °C | 79.7–89.5 °C |
| 10 °C/W | 66.2–68.4 °C | 65.7–68.2 °C | 69.0–70.8 °C |
| 5 °C/W | 60.5–63.0 °C | 60.6–62.9 °C | 59.0–59.9 °C |

These resistance values are trials. A temperature beyond a component limit shows why the path matters. It does not predict behavior after failure. Measure module input power, connector resistance, heat flow through the module and cooling of the top surface. Include nearby hot components. The two-way model changes the switch-area peak by at most 1.1 °C for this heatsink. The switch problem persists across the module assumptions.

## Fewer transitions could reduce heating during a hold

Reducing switching from 20 to 10 kHz in the loss calculation lowers heat from 55.101 to 48.165 W. With airflow, better contact, extra patches and 0.25 °C/W cooling the switch area drops from 113.6–113.9 to 100.7–101.0 °C across the 15 module cases. This deserves a control comparison. The existing FPGA still uses 20 kHz.

The estimate counts fewer switching events and 1 µs diode conduction intervals. It holds mean current, duty, wire losses, gate supply loss and individual edge energy fixed. It omits extra ripple and sampling effects. Compare motor inductance, position disturbance, control delay, current peaks, acoustic noise and protection latency before selecting a hold mode. Preserve the 20 kHz control objective. Never infer a physical rating from the estimate.

## Rebuild and inspect the assumptions

Use the [filled copper and load procedure](../independent/THERMAL.md) first. Run from `board/rev-b` with the verified geometry environment. Run the solvers in sequence.

~~~sh
source geometry_env.sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B fields/tests_plate.py
python3 -B fields/tests_cooling.py
python3 -B fields/heat_load.py
python3 -B fields/plate.py
python3 -B fields/plate_solve.py --h 2 1 --transient
python3 -B fields/plate_solve.py --h .5
python3 -B fields/cooling_options.py
python3 -B fields/thermal_ports.py
python3 -B fields/cooling_plot.py
~~~

- [Cooling boundaries](cooling_options.py) use 7 or 25 W/(m²·K) on exposed board faces. Contact conductance is 1,500 or 3,000 W/(m²·K). A 6,000 W/(m²·K) trial and a 0.05 °C/W sink explore limiting cases. Uniform airflow and an isothermal metal body are optimistic.
- Extra insulated contact increases area from 13,952 to 16,804 mm². The closest through-hole center remains 6.525 mm away. Check fastener envelopes, compression, flatness, galvanic insulation, parasitic capacitance to the frame and the cost and mass of a real assembly. These strips remain proposals.
- The main comparison uses a 0.5 mm grid. Refining from 1 mm changes either power-stage peak by at most 2.59 °C across 35 boundaries. Each balance must close within 20 µW. The connector calculation checks reciprocity and reproduces the original split to 0.00001 °C. These are numerical checks.
- The [module table](../out/fields/heat/options/ports-0.5.csv) covers 306 trials per grid. The [regressions](tests_cooling.py) include an analytic two-branch example, reverse heat flow, rejected nonphysical couplings, an excluded gap and invalid contact geometry. Input and output hashes accompany both grids.
