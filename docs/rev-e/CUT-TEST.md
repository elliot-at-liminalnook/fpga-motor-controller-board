# Check the machine after the digital stop

**Follow the current until it stops or record the residual motion and current.** A logic veto cannot absorb winding energy or make a joint stand still. Keep voltage interruption, shutdown of the commanded switches and support of the load as distinct gates.

## Reproduce the withdrawal

Keep the [confirmation traces](MONITOR.md) unchanged. Capture the physical phase vector at the end of the 319th of 400 clock intervals in the first vetoed period. Include another 0, 0.5, 3.375, 5, 20, 50, 100, 200 and 500 µs of the original drive. This brackets one-period timing, the separate [C voltage screen](../rev-c/CUTOFF-ROOM.md) and a slow software reaction. Reject any changes in the recorded alarm, interval count, peak current or minimum period-average torque. Compare samples at the last edge with the exact original period results to 10⁻¹⁰ A and N·m. Record instantaneous torque and the average over the last partial interval separately. This step does not claim to bound every high-frequency torque reversal inside an interval.

## Test energy at the terminals

Keep C's 470 µF effective local capacitor with 10 mΩ series resistance as a common baseline. Use the terminal model's scenario-specific reverse drops and C's provisional 5 mΩ slope. Keep the 5 mΩ path already present in the drive. Run at fixed speed to expose feeding from a moving load, then test finite inertia. A deliberate three-phase short represents a separate counterexample. Do not permit it as the fallback for a driver that must switch off independently.

1. Check that the energy accounting residual, including numerical dissipation, is at most 2 nJ times one plus the energies stored and lost in the winding path in joules. Measure the numerical term separately.
2. Reconstruct the original [483 passive cases](../../revc/evidence/coast.csv) including high speed drive from the shaft. Use 25, 12.5 and 6.25 ns steps for the independent comparison. Include peak bus voltage, final capacitor voltage, peak feed to the bus and work. Flag differences above 20 mV for either voltage, 0.1 A for feed or 0.5 mJ for work at the finest grid. This separates percent-level design questions from solver differences at tens of volts, tens of amperes and tenths of a joule. A smaller discrepancy still matters when it could change a decision.
3. On E trajectories compare successive step sizes, peak and final voltage, negative impulse, thermal burden, tail and maximum phase current. Keep crossings and partial cycles, including short impulses and changes below 10 mA. Recheck questionable differences on a finer grid.
4. For compatible three-phase cases check independent circuit solvers including pole capacitance. Use the earlier C screens of 20 mV between solvers and 50 mV relative to the linear lumped rail model. Preserve disagreements. Do not infer pole stress from the voltage across the bulk capacitor.

The passive calculation begins after simultaneous loss of all three active drives. Pin delay, actual switch turnoff, open or failed switches, stray inductance, capacitor bias and temperature, shared rail events, load constraints and independent support require their own evidence. Never turn a numerical screen into permission to energize a motor.
