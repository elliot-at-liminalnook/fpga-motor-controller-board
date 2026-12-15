# Extra circuitry can erase the heavy drive's advantage at light load

**Budget the complete drive at three loads.** At 23.2 V the custom power stage and two inline sensors leave 5.67 W per heavy joint for the rest of the controller before matching a fan-cooled moteus-x1 at 30 A. With the motor turning and zero current request the margin falls to 1.71 W. A robot that waits or holds most of the day could favor a different controller. Neither estimate includes the external equipment common to both.

## The bridge is about half of the custom loss at high current

A bridge is the set of switches that drives the three motor wires. The simulation uses the [damped EPC2361 candidate](DAMPING.md) at 60 kHz and a fixed transistor temperature of 125 °C. The example heavy motor has an 8 to 1 reduction. Joint speed is +12 rad/s. Current means peak of a sinusoid in one wire. The 60 A row describes instantaneous operation during a proposed boost. The duration remains open.

| Supply | Current | Earlier bridge estimate | Simulated bridge | Sensors and copper | x1 and fan | Extra custom power to break even |
|---|---:|---:|---:|---:|---:|---:|
| 23.2 V | 0 A | 0.41 W | 0.50 W | 0 | 2.21 W | 1.71 W |
| 23.2 V | 30 A | 3.21 W | 3.38 W | 2.97 W | 12.02 W | 5.67 W |
| 23.2 V | 60 A | 9.51 W | 12.04 W | 11.88 W | 36.11 W | 12.19 W |
| 33.6 V | 30 A | 3.57 W | 3.82 W | 2.97 W | 14.16 W | 7.37 W |
| 42 V | 30 A | 3.91 W | 4.21 W | 2.97 W | 18.24 W | 11.06 W |

The added resistance per wire is 0.5 mΩ for the measuring resistor, 0.7 mΩ for a magnetic current sensor and an assumed 1 mΩ of board copper. The two measurements allow independent comparisons. At 30 A, every additional milliohm per phase costs 1.35 W across the three phases. Count control electronics, gate supply conversion loss, local power protection, cooling, capacitor loss and any change in wiring before converting these margins to robot runtime.

The [x1 calculation](COMMERCIAL.md) uses the published controller loss fit with a 1.25 W fan. It uses 15 kHz through 36 V and 20 kHz above. The custom bridge estimate includes switching, driver and gate resistor heat. The models use different temperatures and switching strategies. Neither establishes a safe stationary temperature. See [device heating during a hold](JUNCTION.md) and [pulsed supply current](BUS-PULSES.md).

## Two circuit solvers checked the lower battery voltages

The [switch study](../../revc/pack_edges.py) uses the [existing translated manufacturer model](TRANSISTOR.md) and driver. The comparison fixes a 0.8 nH current loop, 4.7 Ω drive, 4.6 V high-side and 5 V low-side bias, a 59.52 ns handoff and 10 mΩ source. It covers 37 signed currents through ±60 A at 22, 23.2, 29, 33.6, 37, 42 and 46 V. Each case includes both switching directions. The largest modeled drain voltage was 59.03 V. These hot short-loop conditions leave the [cold disturbance](SWITCH-MAP.md), actual loop geometry and emergency interruption open.

- Of [295 results](../../revc/evidence/pack-edges.csv), 259 form the interpolation grid. Twelve are independent points between grid values. At another 12 locations, ngspice and Xyce each repeated the event at a finer time step. Both use the same device equations.
- [Solver agreement](../../revc/evidence/rail-solvers.csv) at 25 ps reached 0.506 mV and 0.000113 µJ maximum differences in drain peak and bridge energy. Refining ngspice from 50 to 25 ps changed these by at most 8.64 mV and 0.000938 µJ. All checks stayed below the [existing numerical limits](../../revc/evidence/pack-edges.json) including 0.25 V and 0.04 µJ. Numerical agreement cannot remove model bias.
- At 37 V and −1 A, ngspice reported a singular starting solution at 50, 25 and 12.5 ps. The program retained all three warnings. Reverting the initialization hints while keeping identical circuit equations gave four clean runs across two solvers. A separate direct current solution agreed within 0.256 µV. The net current residual was 0.052 nA or less. Only the clean refined result entered the grid.

## Numerical resolution is adequate for this cost comparison

The [loss model](../../revc/drive_heat.py) interpolates linearly in voltage and with a shape-preserving cubic in signed current. It adds conduction over the commanded duty and switching energy at each angle using the [earlier accounting](HEAT-MAP.md). It refuses extrapolation. The worst one-phase loss error bound at the [12 withheld points](../../revc/evidence/rail-omitted.csv) was 1.71 mW over any duty fraction at 60 kHz.

The [288 operating points](../../revc/evidence/rail-power.csv) include both gear ratios, holding, driving and returning energy. No example required more than the assumed 84% usable modulation. Increasing the number of angular samples from 720 to 2,880 changed mean loss by at most 8.07 µW. Switching to linear interpolation in current changed it by up to 25.62 mW. The decisive missing evidence is a measured conduction and switching loss map with sensor, gate supply and actual cooling losses at matched loads.
