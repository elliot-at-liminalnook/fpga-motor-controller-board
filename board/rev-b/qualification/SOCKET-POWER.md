# The FPGA contact limit depends on the current paths in both boards

**Keep the two sockets on hold.** Five similar 5 V paths can share a 1 A load. A low-resistance contact can take most of the current by itself. Large differences in ground voltage across the carrier can also drive current through the module, even with a light module load. A voltage measurement at the regulator would miss both effects.

The [Hirose DF40 catalog](https://www.hirose.com/en/product/p/CL0684-4004-6-51) p5 rates each contact in the 60-position version for 0.30 A. The 85 °C maximum includes current heating. The 90 mΩ maximum contact resistance uses a 20 mV, 1 kHz, 1 mA test. It does not establish a direct-current resistance or a matching tolerance. See the [assembly issue](SOCKETS.md) and [estimated contact temperatures](../fields/COOLING.md) separately.

## Equal sharing in the design budget hid two different risks

The [original load budget](../fields/rail_budget.py) splits 1 A equally across J2501 pins 52, 54, 56, 58 and 60. It returns 0.40 A on both 53 and 59. Those entries set the load on the copper model. The actual current division in the 17 connected grounds depends on the mated path. Only the 5 V input, the three 3.3 V bank pairs and those grounds enter the comparison. The module's separate 3.3 V output stays isolated.

The [new calculation](socket_power.py) uses PCB `741df113` at 100 °C copper resistivity. It imposes fixed load on each group. Each contact has a series resistance to a common point within that group on the module. The model uses the [Sipeed schematic](MODULE.md) page 5 to group the six input pins by bank. Demand is 0.50 or 1.00 A on the 5 V pins plus 0.02 or 0.06 A on each bank pair. These are unverified design loads. The [rail study](SUPPLIES.md) supplies 19 motor states per load.

| Mated path comparison | Cases over 0.30 A / total | Peak on 5 V | Peak on 3.3 V | Peak on ground |
|---|---:|---:|---:|---:|
| All contacts alike at 5, 20, 45 or 90 mΩ, plus 0, 20 or 50 mΩ per module path | 0 / 456 | 0.206 A | 0.032 A | 0.221 A |
| One 90 mΩ among 20 mΩ, no extra path resistance | 0 / 1,064 | 0.240 A | 0.049 A | 0.127 A |
| One 5 mΩ among 45 mΩ, plus 0 or 20 mΩ per path | 515 / 2,128 | 0.685 A | 0.054 A | 0.461 A |
| One disconnected, others equal at 20 or 90 mΩ | 0 / 2,128 | 0.254 A | 0.060 A | 0.129 A |

All values are simulations. The proportions describe the test matrix. They cannot estimate a field failure rate. With the 5 mΩ outlier on J2501 pin 56 at 1 A, the peak reaches 0.685 A. With 45 mΩ peers and no extra resistance the first 5 V contact reaches 0.30 A at 26.22 mΩ. Adding 20 mΩ per internal path shifts that crossing to 17.89 mΩ. The [threshold calculation](socket_limits.py) compares each changed path to a direct circuit solve.

**Even equal ground contacts can carry too much current.** The 120 A return stress case `swap120` produces a 0.318 A peak at J2501 pin 59 when each return path totals 2 mΩ. At 2.5 mΩ the peak is 0.294 A. Some pins feed current into the module while others carry it back to the carrier. The lower module demand can still produce circulating current. These low resistance examples have no confirmed physical lower bound.

## Adding five resistors trades excess current for voltage loss

**Do not adopt the resistors without a module load and voltage specification.** [The resistor comparison](socket_options.py) uses 12 values from 0 to 390 mΩ per 5 V input. Five contacts take either 5 or 90 mΩ independently. Stack −2% resistor error with low contact resistance and +2% with high. The module paths add 0, 20 or 50 mΩ each. All other contacts use 90 mΩ plus that module term. The assumed input floor is 4.75 V. Values below summarize separate worst cases across 32 fully seated arrangements and 80 arrangements with one input open at each module resistance.

| 5 V load | Added per input | Seated peak / lowest voltage | One open peak / lowest voltage |
|---|---:|---:|---:|
| 0.50 A | 47 mΩ | 0.201 A / 4.808 V | 0.237 A / 4.803 V |
| 1.00 A | none | 0.812 A / 4.777 V | 0.853 A / 4.770 V |
| 1.00 A | 120 mΩ | 0.302 A / 4.752 V | 0.366 A / 4.739 V |
| 1.00 A | 130 mΩ | 0.296 A / 4.75035 V | 0.359 A / 4.737 V |
| 1.00 A | 150 mΩ | 0.286 A / 4.746 V | 0.348 A / 4.732 V |
| 1.00 A | 390 mΩ | 0.240 A / 4.697 V | 0.296 A / 4.670 V |

At 1 A only 130 mΩ meets both comparisons across all seated trials. Its 0.35 mV margin is close to the 0.25 mV change with mesh refinement. The five extra resistors dissipate up to 27.6 mW in that seated comparison. No value covers a missing input at 1 A across this matrix. Continued operation after losing a pin is not a requirement. Verify that a fault cannot produce uncontrolled motion, hot contacts or destructive voltage. The comparison omits additional footprints, traces, capacitor current, source dynamics and startup.

## Reproduce and interpret the resolution checks

After `qualification/supply_points.py --solve`, run these commands under `board/rev-b` with the verified geometry environment and one numerical thread.

```bash
source geometry_env.sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B qualification/tests_socket_power.py -v
python3 -B qualification/socket_power.py
python3 -B qualification/socket_limits.py
python3 -B qualification/socket_options.py
```

The copper solver applies 1 A to each contact against a fixed reference and checks reciprocity and combined excitation. The contact solver balances currents and corrects both the return and converter feedback voltages. For a change ΔR at one contact, its current becomes the initial value divided by 1 + ΔR × H, where H is that contact's incremental conductance with fixed group current. Direct solves check the result. The tests include an inverse-resistance divider, reversed current, an open contact, loss of a group, common voltage shift and ground circulation.

At 0.07 and 0.05 mm mesh spacing the peak current changed by less than 1 mA and the comparison voltages by less than 0.253 mV. The largest threshold shift was 0.0164 mΩ. Two ground cases straddled 0.30 A. Pin 53 on J2501 with `swap60` moved from 300.595 to 299.913 mA. Pin 1 on J2501 with `single60` moved from 300.252 to 299.441 mA. Both use the high load and a 5 mΩ outlier among 45 mΩ peers. Keep these two unresolved. The 515 finer-mesh overloads exclude them.

See `out/qualification/live/socket-*.csv` and the matching JSON files. Obtain the module current profile, mated resistance distribution, internal routing, transient voltage and thermal contact data under separate authorization. A controller shutdown alone may leave an overload on the module supply.
