# One fewer series group can do the same amount of work

**Nine cells with 12 to 1 heavy drives and ten cells with 8 to 1 give about the same useful time in a moving example.** The first uses 45 cells and the second uses 50. Both retain the voltage for two urgent demands for roughly 20½ equivalent minutes. Pairing ten cells with 12 to 1 gives roughly 23 minutes and costs more [shutdown margin](CUTOFF-ROOM.md).

These are comparisons of synthetic jobs. They stop when a promise of extra torque becomes questionable. A lighter demand can continue past that point. Actual motor temperature, traction, duty, battery performance or an earlier protection limit could also cut operation short.

## Holding a reserve changes how much charge is useful

Use a 24-axis regional controller, the [second support paths](INSTALLED-SUPPORT.md) on eight arm and eight heavy joints, five parallel paths of P45B cells and 3 mΩ of source resistance beyond the cell data. The source offers 150 A. Leave 5% uncommitted. Use 200 ms of higher demand on two heavy axes in each 10 seconds as a comparison. Assume no battery charging.

| Cells in series | Heavy reduction | Minimum at power hub | Allowance for two urgent motions | Charge withdrawn per cell at crossing | Equivalent minutes |
|---:|---:|---:|---:|---:|---:|
| 8 | 8 to 1 | 28.77 V | 142.50 A | 0.81 Ah | 3.15 |
| 8 | 12 to 1 | 25.38 V | 142.50 A | 3.22 Ah | 14.66–14.73 |
| 9 | 8 to 1 | 28.77 V | 142.50 A | 3.11 Ah | 14.38–14.40 |
| 9 | 12 to 1 | 26.10 V | 139.25 A | 4.03 Ah | 20.39–20.56 |
| 10 | 8 to 1 | 29.00 V | 142.25 A | 4.03 Ah | 20.39–20.41 |
| 10 | 12 to 1 | 29.00 V | 124.75 A | 4.07 Ah | 23.04–23.24 |

An ampere-hour (Ah) measures charge. The first plotted point used is 0.10 Ah already withdrawn. When the base voltage is too low, use the first higher voltage where the complete [current reservation](RAIL-CHOICE.md) fits. For those cases use the entire 142.50 A to estimate the voltage at the reserve limit. Count the actual modeled current during the rest of the motion.

The charge limit and the current drawn by each job are different. For example the nine-cell, 12 to 1 alternative uses about 619–624 watt-hours from the hub in the comparison. The ten-cell, 8 to 1 alternative takes about 689 watt-hours for the same demands. Stop energy, heat, component voltage ratings and whether the mechanical transmission can follow the motion remain separate tests.

## The duty split matters more than small electronics differences

| Nine cells, 12 to 1, P45B | Primary brake only | Second paths on 16 joints |
|---|---:|---:|
| Mostly standing | 42.10–44.26 min | 36.30–38.43 min |
| Moving | 22.14–22.29 min | 20.55–20.73 min |
| Moving with two urgent demands | 21.95–22.10 min | 20.39–20.56 min |

The commercial option with both support paths gives 20.40–20.57 min in the last case. The P50B cell curves give 20.37–20.55 min for the regional controller. Neither comparison resolves which product to use. Raising source resistance to 6 mΩ and subtracting 0.10 V per cell at the plotted currents reduces the P45B regional result to 18.19–18.36 min. Those changes are sensitivities. They have no assigned probability.

- **Standing** uses 20% active idle, 55% powered holding, 20% moving and 5% braking. The brakes stay electrically open.
- **Moving** uses 5% idle, 10% powered holding, 60% motion, 20% braking and 5% simultaneous motion and energy return on different axes.
- **Urgent motion** replaces two percentage points of ordinary motion with the two higher demands. Each heavy joint requests an estimated 34.56 N·m. The 12 to 1 case asks for 40 A and the 8 to 1 case asks for 60 A. The [drive thermal study](BUYER-RATES.md) tests other conditions. Neither it nor this calculation qualifies repeated pulses.

Braking uses a separate sink. During mixed operation returning axes offset other draws at the hub. That net flow estimates energy only. It cannot grant any additional current or establish which protection must operate.

## How to reproduce and challenge the estimate

Run `python3 -B -m revc.work_mix` after [source qualification](SOURCE-WINDOW.md) and [installed support](INSTALLED-SUPPORT.md). The [rebuild record](../../revc/evidence/work-mix.json) lists dependencies and fractions. The [288 cases](../../revc/evidence/work-mix-bounds.csv) have 276 voltage crossings. In the other 12 the first plotted point already misses the requested reserve. The study leaves those results blank.

1. Recompute hub current as a function of voltage for each job using the [installed power model](INSTALLED-POWER.md). Interpolate current in steps of at most 0.5 V. The greatest error at [2,500 omitted midpoints](../../revc/evidence/work-mix-mesh.csv) was 0.0151 A or less.
2. At each withdrawn charge find the hub voltage where the drive current gives that same voltage on the [loaded cell curves](datasheet-log.md#cell-discharge-plots-constrain-the-voltage-study), after the additional source loss. The largest product of current and voltage slopes at sampled charge levels was 0.189 or less. A product below one gives a unique intersection on the interpolation segments.
3. The cell maker's plots stop at 4.5 A or 5 A per cell on the light side. Where lighter operation is possible, bound cell voltage between the lowest-current plot and 4.2 V. The [calculation](../../revc/work_mix.py) checks for that possibility even if a second solution is on the chart. The resulting [ranges](../../revc/evidence/work-mix-points.csv) cover that assumption. They exclude cell variation, imbalance, relaxation between pulses, heating and dynamic voltage sag.
4. Weight each job by its fraction of time. For a charge step in Ah multiply by five parallel paths, then divide by the average current in amperes to get hours. Bound power over each voltage interval and integrate energy separately. Reducing the maximum charge step from 0.10 to 0.05 Ah changed the time and energy endpoints by less than 0.009%. The [tests](../../revc/test/test_work_mix.py) also check analytical load lines, missing source curves, a second possible intersection and the original nonlinear wire solution.

A measured record of supply voltage, current, joint load and time at each demand would replace the illustrative fractions. The most useful comparison would replay the same tasks with the two transmission ratios and the same permitted displacement after power loss.
