# A disconnected motor can overcharge its drive after shutdown

**Use independent local voltage protection on every isolated drive.** A shared braking resistor can handle planned deceleration while connected. It cannot absorb energy across an open cable. At the proposed heavy-joint speed, local capacitors and fast turn-off merit a comparison with a local resistor. At four times that speed, even an initially current-free motor raised 33.6 V to 62 V in this simulation. Keep an independent energy path or a justified physical speed bound. A software speed request cannot bound an externally driven joint.

This study concerns the supply terminals. It does not establish the much faster voltage spikes across individual transistors, fuse behavior, mechanical support or hardware trip timing. Every voltage below is a study input or simulation, never a selected rating.

## Delay can cost more than the change of motor drive

The heavy test starts with 12 rad/s at the joint and a 12 to 1 reduction. The trial uses an eight-cell source, a late voltage trip at 38 V and an illustrative 46 V terminal budget. At threshold the disconnected drive may continue returning up to 72 A for the stated latency. At turn-off the three phase currents start at 0, −72 and +72 A. This deliberately combines an upper bound on prior charge with a severe initial magnetic state. No one switching sequence must achieve both. The reference capacitor has **470 µF effective**, with 10 mΩ series resistance.

| Change from the 5 µs case | Simulated peak | Sufficient bound | Effective capacitance for the bound |
|---|---:|---:|---:|
| Reference | 45.13 V | 47.25 V | 565 µF |
| Zero added delay | 44.50 V | 46.67 V | 521 µF |
| 20 µs instead | 47.06 V | 49.03 V | 702 µF |
| 50 µs instead | 51.02 V | 52.76 V | 990 µF |
| 680 µF effective | 43.10 V | 44.91 V | 565 µF |
| Another 20 µH per phase | 50.66 V | 53.56 V | 1,101 µF |
| 48 A ceiling in this installation | 41.68 V | 42.76 V | 250 µF |
| 8 to 1 reduction | 44.39 V | 46.22 V | 486 µF |

The 470 µF result is inside the trial budget in one simulation and **outside** the bound. With almost no resistance or diode drop, the same numerical model reaches 46.42 V. The bound accounts for possible energy from the moving motor, all allowed phase orientations and a separate resistance allowance. Use at least the calculated effective capacitance if relying on this argument. Recalculate with real component variation and system tolerances. A 680 µF label with −20% tolerance can mean 544 µF before aging.

In the 5 µs trial the windings initially store 100.57 mJ. During the 83 µs current tail the imposed motion supplies another 43.63 mJ. Winding, path and diode losses consume 17.64 mJ. Capacitor resistance consumes 1.43 mJ. The capacitor gains 125.12 mJ. Assuming the initial magnetic energy alone would miss 24.55 mJ.

## A higher pack voltage shifts the protection problem

These separate trials assume 5 µs of continued current and retain 8 V between the late trip and the local terminal budget. The shared threshold is a proposed start for disposing of energy. The trip is the assumed **true capacitor voltage** at the start of propagation in this test. Every threshold needs an error budget, hysteresis, component limits and a reaction-time test.

| Pack | Fully charged | Shared start | Late trip | Trial budget | H 12 to 1 simulated / bound |
|---|---:|---:|---:|---:|---:|
| 8 cells | 33.6 V | 35 V | 38 V | 46 V | 45.13 / 47.25 V |
| 10 cells | 42 V | 44 V | 47 V | 55 V | 52.88 / 54.53 V |
| 12 cells | 50.4 V | 52 V | 55 V | 63 V | 60.10 / 61.51 V |

A higher initial voltage stores more energy per volt and needs less capacitance for a given rise. It also demands higher voltage parts. The 10-cell bound already exceeds the [x1's published 54 V maximum](COMMERCIAL.md). The 12-cell late trip alone exceeds it. No purchased drive can inherit these protection assumptions without its own circuit evidence.

The arm test used 36 A and 116 µH. At eight cells its peak was 45.32 V and its sufficient capacity 527 µF. The finger test used 6 A, 1,036 µH, 100 µF and 30 mΩ. It reached 46.37 V with a sufficient capacity of 120 µF. Low current alone does not justify deleting local storage.

## Distinguish three ways energy reaches the rail

- **Active braking.** A powered inverter can raise the voltage and return energy even when the spinning motor's own voltage is low. [mjbots describes limiting returned power](https://mjbots.github.io/moteus/troubleshooting/overvoltage-fault-34/) and dissipating it in the motor. Heating, voltage and current still matter. This requires functioning control.
- **Trapped winding current.** After all gates turn off, the intrinsic diodes in the transistors can carry winding current into the capacitor. It takes time to decay. Faster control of the powered interval reduces prior charge.
- **External rotation.** A permanent magnet motor can supply the rail through those diodes even with no initial winding current. [Infineon describes this generator mode](https://community.infineon.com/t5/Knowledge-Base-Articles/Active-short-circuit-ASC-pin-in-gate-drivers-for-electric-vehicles/ta-p/401657). A forced short of the phases introduces new current and torque faults. No such command overrides shutdown here.

The third case used a dynamometer that kept the motor turning for 4 ms with all switches off. At 12 rad/s the largest line-to-line motor voltage was 14.63 V. Starting at 33.6 V, no charging occurred. At 36 rad/s the terminal reached 42.98 V. At 48 rad/s the motor's 58.53 V peak drove the rail to 61.96 V. The motor inductance can overshoot the open-circuit voltage. Starting at 23.2 V instead gave 66.37 V. In the 48 rad/s trial an ordinary drive might already have failed. Those numbers identify a hazard. They cannot establish survival.

## A charge and energy bound checks the passive interval

The [analytical check](../../revc/island.py) assumes a balanced three-wire motor, equal constant phase inductance L, peak absolute current I per phase at cutoff, passive rectification, a bounded speed and an isolated capacitor C. Voltage rises monotonically after turn-off with no other paths. Let E be the largest instantaneous line-to-line motor voltage over the event.

1. With the phase currents summing to zero and each between −I and +I, their largest sum of squares is 2I². The magnetic energy is at most LI². The reference uses 1.15 times the trial winding inductance plus 1 µH per lead and 1.10 times the motor voltage constant. These are uncertainty trials.
2. During delay t the capacitor voltage can rise by at most It/C **if** the bus current is bounded by I too. Start the passive calculation at that upper voltage U. Check that even the assumed lower voltage during this interval stays above E. A missing bound is an unsupported case.
3. During passive conduction the sum of positive phase currents equals the rectified current. The maximum mechanical contribution to the windings is E times the charge delivered. For a final capacitor voltage V this gives ½C(V²−U²) ≤ LI² + EC(V−U). Therefore V ≤ E + √((U−E)² + 2LI²/C).
4. Above E the stored field cannot increase. In a three-wire motor the largest absolute phase current is at most √(2/3) times the current vector length. Allow up to 2I/√3 through the capacitor resistance. Adding its peak drop to the capacitor peak is conservative because the two peaks occur at different times.

The [1,224 comparisons](../../revc/evidence/island.csv) include 699 where the bound exceeds the study budget and 376 where speed or delay violates a precondition. The remaining 149 meet only this ideal test. No credit for other connected drives, power leads still supplying energy, an unbounded control fault, a shorted transistor, continued draw and recharge, phase-to-frame currents, capacitor inductance, winding saturation or production tolerances. Re-evaluate those scenarios separately.

## Three simulation paths agree on the terminal peaks

Run the following commands serially. The [numerical evidence](../../revc/evidence/coast.csv) and [sampled traces](../../revc/evidence/coast-trace.csv) use imposed speed. Energy taken from the shaft comes from the dynamometer. No actual motor control algorithm is in these particular tests.

1. `python3 -B -m revc.island` checks the bounds. `python3 -B -m unittest revc.test.test_island` checks their inverse, boundary cases and injected disagreement.
2. `python3 -B -m revc.coast` runs [the three-phase plant](../../revc/tools/coast.cpp) with all six switches off. The diode path drops 0.7 V plus 5 mΩ per conducting device. The model adds 3 mΩ per phase to the winding resistance. Among 483 conditions, 61 exceeded their budget. Steps of 100, 50 and 25 ns gave a maximum peak-voltage change below 0.003 mV between the two finest solutions. The independent no-loss, zero-speed calculation agrees within 1 mV.
3. `python3 -B -m revc.coast_spice` runs [33 comparisons](../../revc/evidence/coast-spice.csv) in both ngspice and Xyce. It creates separate circuits with a floating neutral, three sinusoidal voltage sources, six diodes, finite phase capacitance and the same initial currents and storage. A 1 GΩ reference fixes the common potential. Initial pole voltage equals half the capacitor voltage. A second generic exponential diode law varies the shape of the forward drop.

The two circuit solvers agreed within 0.97 mV on the rail. The matched linear model differed from the phase simulation by at most 3.63 mV. The exponential diode model shifted the result by up to 180 mV, principally at overspeed. Require agreement within 20 mV across solvers and 50 mV to the matched time model. These are numerical checks small against the 8 V comparison range. A result close to a limit still needs tighter physical evidence. A separate current check allows 0.1 A or 1%, whichever is larger, for the short initial peak. The maximum observed difference was 0.30 A.

The initial ideal floating circuit failed to converge in Xyce at current extinction. With a nearly zero junction capacitance both solvers took impractically short steps and those trials were terminated. The recorded circuits include 2 nF from each phase to the return and use Gear integration. From 0.5 to 10 nF the matched reference peak changed by less than 0.5 mV. Selected cases reduce the maximum solver step from 100 to 50 to 25 ns. All recorded cases completed in two runs. Nanosecond transistor stress requires a separate comparison.

[Run metadata](../../revc/evidence/coast-spice.json) record the deck hashes, signed runtime manifest, source version and notices. [ngspice 47](https://ngspice.sourceforge.io/) by the ngspice team and Berkeley uses its distribution's Berkeley and individual component notices. The local Arch 47-1 executable hash and package files are checked. [Xyce 7.10.0](https://github.com/Xyce/Xyce/tree/a592a42ae7472151d1c8e3bca0ca62d27476f2f3) by National Technology & Engineering Solutions of Sandia, LLC and contributors is GPL-3.0-or-later. The source tag is unsigned. Verify the pinned source tree, COPYING and independently signed NixOS runtime on each fresh run. The [adapter](../../revc/spice.py) generates C test decks and mounts existing tools read-only without a network. No upstream code changes or redistributed binaries.
