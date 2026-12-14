# The return path changes the predicted switching voltage

**The two solvers differ by 0.022% on inductance with induced currents and 0.22% with fixed paths. Carry a wider range for heating.** On PCB `e631886711e3396d03088405a5d8bb518c564e266311212975fcb70307b5f1b6`, the [primary model](../fields/LOOPS.md) and the independent PyPEEC adapter differ by 11.13% on resistance with induced currents. Both results include the capacitor losses. These are numerical estimates.

## Both calculations give 6.49 nH for the loaded loop

For motor A, phase U, the 10 MHz port includes all seven returns in parallel. The 7.515 nH entry in the primary winding matrix describes the first ceramic path with the other ports open. Use the full matrix to predict switching.

| Solver and mesh | Fixed paths, nH | Fixed paths, mΩ | Induced currents, nH | Induced currents, mΩ |
|---|---:|---:|---:|---:|
| Primary 0.160 mm | 13.041 | 3.000 | 6.411 | 11.840 |
| Primary 0.125 mm | 13.111 | 2.992 | 6.446 | 12.425 |
| Primary 0.100 mm | 13.204 | 2.977 | 6.488 | 11.530 |
| PyPEEC 0.160 mm | 13.095 | 3.046 | 6.525 | 9.950 |
| PyPEEC 0.130 mm | 13.233 | 2.990 | 6.486 | 10.247 |
| PyPEEC 0.130 mm shifted by half a cell | 13.211 | 3.002 | 6.505 | 10.467 |

The half-cell shift changed the independent loaded inductance by 0.28% and resistance by 2.14%. The last primary refinement changed resistance by 7.76%. The greatest difference in current through one return between the finest unshifted models was 0.0141 A per applied ampere. All comparisons meet the [existing criteria](#criteria-protect-against-material-changes).

At exactly 10 MHz, 1 A root mean square (RMS) dissipates 10.25–11.53 mW in this network. At 10 A RMS it dissipates 1.025–1.153 W. These are sensitivity examples using current squared times resistance. The actual switching current has many frequencies. Applying this resistance to the motor phase current would misstate loss.

## Earlier board comparisons

The first study established the need for a finer mesh.

**Letting current circulate in nearby copper roughly halves the effective inductance of the A-U loop at 10 MHz.** This changes the voltage estimate as motor A’s U phase switches. Both numerical methods show the same direction and a similar magnitude. They share assumptions about the components and via currents. Keep the [voltage and fault detector holds](../fields/SWITCH-HOLD.md) open.

## A finer mesh resolved most of the disagreement in inductance

The first comparison used board `29385186edb350cdf55e63c864b81406855794e8162752e7295a3af53d3fc0a4`, before the [KEMET pad revision](../qualification/LANDS.md). The [primary result](../fields/LOOPS.md) uses triangles. The independent calculation uses square cells and PyPEEC magnetic coupling. Here, a milliohm (mΩ) describes the effective loss of the whole loaded network. A nanohenry (nH) describes its reactive response divided by angular frequency. Neither number is a frequency-independent component value.

| Method and mesh | Fixed paths, nH | Fixed paths, mΩ | Including induced currents, nH | Including induced currents, mΩ |
|---|---:|---:|---:|---:|
| Primary 0.160 mm | 13.004 | 2.999 | 6.350 | 11.527 |
| Primary 0.125 mm | 13.075 | 2.988 | 6.391 | 12.330 |
| Primary 0.100 mm | 13.165 | 2.968 | 6.430 | 11.467 |
| PyPEEC adapter 0.220 mm | 13.059 | 3.047 | 6.853 | 8.437 |
| PyPEEC adapter 0.160 mm | 13.071 | 3.089 | 6.493 | 9.894 |
| PyPEEC adapter 0.160 mm shifted by half a cell | 13.141 | 3.015 | 6.388 | 10.070 |
| PyPEEC adapter 0.130 mm, diagnostic rerun | 13.204 | 3.014 | 6.449 | 10.171 |

The first suite run returned **disagreement**. Inductance with induced currents changed by 5.56% between the 0.22 and 0.16 mm grids. Our limit was 5%. The solver first ran out of its assigned memory on the finer grid. Solving the real and imaginary parts in sequence, discarding unused arrays and restarting the iterative solve more often made 793,363 free modes fit in 3,212 MiB. The residual stayed below 0.00002.

From 0.16 to 0.13 mm, the induced-current inductance changed by 0.68% and loss resistance by 2.72%. At 0.13 mm, inductance differs from the primary fine mesh by 0.30% and resistance by 11.3%. Only the fixed paths agree to about 2% in resistance. The loss difference grows when induced currents redistribute over the edges of pads and foils. Moving the grid also changes the result. The observed sensitivity and separate energy checks support a discretization contribution. They do not identify its full cause. Keep the loss spread in thermal and switching reviews. The diagnostic run did not include a second shift. It cannot retrospectively turn the first comparison into a pass.

## Both methods passed the limits on the revised capacitor lands

The half-cell shift changed the independent inductance by 0.27% and loss resistance by 2.15%. The **11.49% difference in loss resistance** between the finest two methods remains material for temperature estimates. Use both values in a loss sensitivity check. A tight inductance result alone cannot establish the resistance.

These 10 MHz, 50.4 V results apply to [the revised lands](../qualification/LANDS.md) at PCB `8cd909eb5f3f70a49ae0ca0cb769965c49bf2984f35f1e670bc4be1efccf9e63`. This revision precedes the [stencil changes](../qualification/TI.md). The six driven and induced calculations below share the same seven returns and measurement port.

| Solver and element spacing | Fixed, nH | Fixed, mΩ | Induced, nH | Induced, mΩ |
|---|---:|---:|---:|---:|
| Primary 0.160 mm | 13.040 | 3.000 | 6.407 | 11.803 |
| Primary 0.125 mm | 13.112 | 2.992 | 6.447 | 12.427 |
| Primary 0.100 mm | 13.204 | 2.978 | 6.489 | 11.577 |
| PyPEEC 0.160 mm | 13.095 | 3.046 | 6.526 | 9.950 |
| PyPEEC 0.130 mm | 13.233 | 2.991 | 6.488 | 10.246 |
| PyPEEC 0.130 mm shifted | 13.212 | 3.002 | 6.506 | 10.467 |

The maximum change in one return was 0.01395 A per ampere between methods and 0.00814 with grid offset. In the independent refinement the changes were 0.59% in inductance, 2.89% in resistance and 0.01018 A per ampere. All met the limits below. The [runner](case_loop.py) also checks residuals, energy and sign. Repeat on the packaged board before using these numbers there.

## What enters the two calculations

- Drive one ampere through both switches with the [same open terminals](peec_grid.py), six copper layers, full vertical posts and seven parallel return paths. Four ceramics return through C105–C108. C109 and C110 are bulk returns. R106 and C111 form the damping leg. Read the actual copper from the filled-board archive. Never read currents or inductance matrices from the primary model to build the independent solution.
- Use 50.4 V, 10 MHz, 100 °C copper, 35 µm foil and 25 µm barrel walls. Use the same local window and chip assumptions as the primary run. The nominal package path is 1 mm high with a 0.60 mm radius. The bulk loop is 4 mm high. Match the 507.016 nF ceramic, 100 µF bulk and 35.04 nF damping capacitor values, with respective total series loss values of 5, 22 and 352 mΩ. These values reproduce the [primary bias assumptions](../fields/link_caps.py).
- The [mesh builder](peec_grid.py) creates an independent rectangular conducting network including pad terminals and plated posts. The [field adapter](peec_field.py) evaluates the unmodified PyPEEC six-dimensional integrals. It uses the analytic form within ten cell widths and a far-field approximation beyond. It applies the coupling by Fourier transforms and solves the seven returns and divergence-free circulating currents together. The latter can redistribute within the foil but cannot independently adjust the through-via shape of each branch. This matches a primary limitation. The board solve uses our own constraints, post integrals and iterative solver, with the upstream magnetic kernels.
- The unmodified upstream dense solver is also exercised on a small two-layer test. Reversing the return changes inductance from 0.089070 to 1.934158 nH. A 1 mm cube gives 0.188231 nH. [Other controls](tests_peec.py) include an exact resistor strip, missing returns, wrong revision and inconsistent power.

## Criteria protect against material changes

Compare the last two mesh sizes and a half-cell shift separately. Use relative changes in inductance and resistance, and the largest absolute change in any capacitor’s current per impressed ampere.

| Comparison | Inductance | Resistance | Return share, A/A |
|---|---:|---:|---:|
| Fixed paths, across methods | 5% | 10% | 0.05 |
| With circulating currents, across methods | 10% | 20% | 0.05 |
| Fixed paths, within one method | 3% | 8% | 0.04 |
| With circulating currents, within one method | 5% | 15% | 0.04 |

The finer-grid comparison targets changes large enough to affect the predicted voltage peak. Resistance depends on the square of local current, so its tolerance is wider. The 0.05 A limit on share catches material changes in the current assigned to individual capacitors. These are numerical triage criteria, not device tolerances. Passing them cannot bound a narrow switching margin. Full frequency behavior, the internal package, frequency-dependent plating loss and measured switching voltage require separate checks. See [the upstream limitations](https://pypeec.otvam.ch/content/warnings.html).

## Rebuild for the current revision

After [isolated setup](README.md) run these serially from `board/rev-b`. Use the full primary procedure when regenerating evidence for all phases. These four primary commands address A-U only.

~~~sh
(
  set -e
  source geometry_env.sh
  export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
  python3 -B fields/metal.py
  python3 -B fields/induction.py eddy --legs AU
  python3 -B fields/induction.py eddy_medium --legs AU --h .125 --pitch .2 --steps 12 24 40 56 68
  python3 -B fields/induction.py eddy_fine --legs AU --h .10 --pitch .125 --steps 12 32 52 72 --images
  independent/run.sh loop
)
~~~

Read `out/independent/results/loop.json` for the current matched meshes and hashes. The current test uses 0.16 and 0.13 mm cells with an additional 0.13 mm grid offset by half a cell in both directions. It keeps the original convergence limits.

[PyPEEC](https://github.com/otvam/pypeec/tree/754a7342ebdcec3fd52c5df08701b2707f4dcf6b), Thomas Guillod, Dartmouth College, MPL-2.0. See the [method](https://pypeec.otvam.ch/content/method.html) and [source record](sources.json). The [verified Python dependencies](peec-wheels.json) include scilogger 1.2.5 and scisave 1.6.0 by Thomas Guillod, BSD-2-Clause. Pin the [Arch dependencies](peec-packages.txt) as well. The upstream software stays unchanged in a local read-only cache.
