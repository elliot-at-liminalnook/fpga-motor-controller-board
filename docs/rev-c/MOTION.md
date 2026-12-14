# The motor and the load must move separately in the controller test

**The same drive that follows an unloaded move can drop its command while taking up gear clearance.** The simulated heavy joint with 0.33° total play lost permission about 10.53 ms after the start of the trace. The controller saw a real difference between the motor and the load. A larger permitted difference would also hide more motion after a broken shaft. Keep the present test and evaluate controlled load transfer while independent support carries the weight.

## Both outputs move and reverse under feedback

The [experiment](../../revc/tools/movement.hpp) starts two indexed motors at rest. It asks the second one to mirror the first. A local software task issues a new current command every 500 µs. Each axis has a 68 ms outward move, a 25 ms pause and a 68 ms return. The reference starts 12 ms into the trace. A smooth fifth-degree position curve has zero speed and acceleration at each endpoint. The robot jobs supply peak acceleration, winding and inertia data. These short strokes test position response. They do not reach the examples' top speeds.

The [servo](../../revc/plant/servo.hpp) reads only the 16-bit joint angle that the FPGA decoded from the serial line. It unwraps the angle and filters velocity at 75 Hz. A position error creates a restoring torque. A speed error adds damping. The task adds the estimated torque for the planned acceleration and the specified gravity load. The nominal gains use a 12 Hz natural frequency and damping ratio of 0.9 for a rigid inertia. These are proposed software values. The task has no network or software execution delay in this test.

The FPGA executes the integrated [current loop](PRECISION.md) and [second current check](WITNESS.md) using Verilator. The simulation calculates the currents, switch transitions and motor torque separately. After each electrical step the [two-body mechanism](../../revc/plant/articulation.hpp) advances the rotor and output. Only the rotor determines the next electrical angle. The output has its own serial sensor. Both physical support release pins stay low. The unsupported test fixture intentionally exposes what happens when torque disappears.

| Out and back, no gravity or clearance | Stroke | Peak reached | Root mean square error | Return settling time | Winding peak | Net DC energy |
|---|---:|---:|---:|---:|---:|---:|
| Finger | 16.02 mrad | 15.90 mrad | 0.326 mrad | 8.15 ms | 0.082 A | 0.0175 J |
| Arm | 40.05 mrad | 39.64 mrad | 0.880 mrad | 13.95 ms | 8.49 A | 0.642 J |
| Heavy | 80.09 mrad | 79.25 mrad | 1.76 mrad | 15.60 ms | 39.72 A | 5.46 J |

These rows describe axis A. One milliradian (mrad) is about 0.0573°. Both directions and the companion channel appear in the [80 axis results](../../revc/evidence/motion.csv). Settling starts when the return ends. The output must remain within the larger of two counts and 2% of stroke for the rest of the trace, at least 10 ms. A blank means no qualifying interval or no valid return test.

On the heavy example, removing planned acceleration from the command increased the error from 1.76 to 4.29 mrad. Overshoot rose from zero to 8.05%. The nominal case returned 0.067 J to an ideal voltage source, counting negative net energy over each 50 µs interval. Winding heat accounted for 4.71 J. Increasing winding resistance by 40% and adding sensor errors raised winding heat to 6.64 J. These energies exclude electronics overhead, realistic switching transients and the [rail's ability to accept energy](ISLAND.md).

The heavy case with 17.28 N·m of gravity reached a 61.01 A instantaneous winding peak. The software current demand saturated for 20 ms. The joint still moved but missed the return settling criterion. Doubling the output inertia raised peak tracking error from 3.28 to 23.23 mrad. The arm reached the end of the loaded move and also missed settling. A live drive can still do a poor job.

## Clearance can withdraw torque before the intended motion

The synthetic joint puts 10% of inertia at the motor, referred to the load, and 90% at the output. Set the relative resonance to 175 Hz and damping ratio to 0.12. With the heavy job that gives 21,762 N·m/rad stiffness and 4.75 N·m·s/rad damping. Gear resistance opposes motion with a torque proportional to the sum of the absolute input and link torques. The factor (1 − efficiency)/(1 + efficiency) recovers the nominal steady forward and reverse efficiencies. It is one friction hypothesis. It needs low-speed measurements.

In the play cases the motor initially sits at the center of a 0.33° gap. Neither side transmits force until the teeth meet. The same illustrative clearance challenges each model. The [gear data](FORCE.md) explain why actual clearances require separate qualification. In the gravity cases the fixture transfers the weight from 4 to 12 ms. No independent support catches the load when a drive trips.

| Test without an injected fault | Finger | Arm | Heavy |
|---|---:|---:|---:|
| Add 0.33° clearance to the unloaded move | Off at 20.83 ms | Off at 19.68 ms | Off at 17.98 ms |
| Lower relative resonance to 75 Hz, no clearance | Live | Live | Off at 19.18 ms |
| Transfer the nominal continuous torque as gravity, no clearance | Off at 9.58 ms | Live | Live |

At the finger's synthetic 54.4 N·m/rad stiffness, 0.28 N·m statically twists the joint 5.15 mrad. The rigid comparison allows only 3.49 mrad at 10 to 1. In the heavy case with both play and gravity, both outputs passed 1.79 rad of travel by 228 ms after losing drive. The calculation has no mechanical stops. The exact fall distance would depend on the robot's structure and physical limits.

## The first electrical response can precede a position correction

A paired [disturbance replay](../../revc/evidence/disturbance.csv) compares a quiet hold to a 40 ms push starting at 31.15 ms, with identical conditions through the preceding frame. The disturbance is 20% of the continuous torque estimate. The table reports the end of the first differing 50 µs interval. The speed and angle estimator updates every 500 µs.

| Push | First different high-side duty | First change in the position controller's current order | Peak motion difference |
|---|---:|---:|---:|
| Finger, 0.056 N·m | 850 µs | 1,400 µs | 7.99 mrad |
| Arm, 0.64 N·m | 1,250 µs | 2,900 µs | 1.25 mrad |
| Heavy, 3.456 N·m | 700 µs | 2,400 µs | 2.09 mrad |

A turning rotor induces voltage. The current loop can react before the joint position has changed one count. For the heavy output starting at a count center, 3.456 N·m across 0.18 kg·m² takes about 2.23 ms to traverse half a count at constant acceleration. The 1 ms interaction proposal remains unproven.

## Contact can be much harder than the commanded torque

Place a spring at 65% of the outward stroke and add damping equal to one quarter of critical damping for the nominal inertia. The heavy joint first touched at 50.06 ms. At a 25 Hz equivalent contact frequency, peak contact torque reached 48.88 N·m before averaging 27.24 N·m near the end of the pause. Raising that frequency to 100 Hz increased the peak to 200.88 N·m. The corresponding maximum transmitted gear torque was 47.87 N·m. The obstacle also has to slow the moving load.

The contact spring can only push. Its damping acts during compression and recovery without allowing tension. This idealized, abrupt contact has no soft surface or flexible frame besides the specified spring and gear. Limit approach kinetic energy and test softer interfaces. A current ceiling by itself cannot bound contact force.

## A fault can stop the drive before the load stops

The loaded heavy case for injected faults uses half the nominal gravity torque. Injections start at 31.15 ms during motion. Channel A lost permission after 78 µs for a bad checksum or a 64-count offset, 1.78 ms for frozen output position, 2.13 ms for a shaft break and 3.18 ms for frozen rotor feedback. An interrupted command expired 4.85 ms after this particular cut. B continued in these cases. Loss of the power-good indication and opening the stop circuit withdrew both channels. The power-good case operates the modeled interlock with a stiff DC source. Use the [supply tests](ISLAND.md) for voltage dynamics.

Of 64 axis traces without an injected fault, 16 lost permission. The eight fault exercises each ran two axes. The affected ten axes lost permission and six companions remained active. These are individual test outcomes. They cannot establish a failure rate, fault coverage beyond this stimulus set or unpowered holding.

## Rebuild and challenge the numerical model

1. Run `python3 -B -m revc.native servo` to compare the [spring motion, friction and trajectory](../../revc/test/servo.cpp) with independent equations. The free two-mass solution with unit initial rotor speed and zero initial output speed gives output speed 0.1 × (1 − cos(ωt)). Across all three inertias the maximum speed error was 3.45 × 10⁻¹² rad/s or less. The first arbitrary relative energy screen of 10⁻¹⁰ missed narrowly. The midpoint predictor gives a leading turning-point error of 0.9(ω Δt)²/8. The observed 1.05 × 10⁻¹⁰ fell to 2.62 × 10⁻¹¹ at half the step. The test checks both the equation and convergence.
2. Run `python3 -B -m unittest revc.test.test_joint` for malformed traces, an injected energy imbalance, missing baselines and response timing.
3. Run `python3 -B -m revc.joint` for [input identities, results and trace hashes](../../revc/evidence/motion.json). Each local CSV under `revc/out/motion` stores both axes at 50 µs intervals. Motion uses radians, angular speeds use rad/s, current uses A, torque uses N·m and work uses J. A drive failure time is in 36 MHz ticks with −1 for no event. Each frame contains the command sent to the current loop, its accepted value, the measured current estimate and the independent electrical and mechanical states.

Each run checks mechanical work to 2 × 10⁻⁸ times the larger of 1 J and the absolute drive work. At the end, electrical imbalance must stay within 2 × 10⁻⁶ times the larger of 1 J and the absolute DC energy. The coupling check compares actual shaft work to work estimated from the previous substep speed, allowing 10⁻⁵ times the larger of 1 J and absolute drive work. Observed worst differences were below 1.18 × 10⁻¹¹ J, 8.12 × 10⁻¹¹ J and 2.44 × 10⁻⁶ J respectively. A broken spring's stored energy leaves the two-body model explicitly.

Four electrical substeps per clock on the first 45 ms of heavy motion changed peak position by 5.6 × 10⁻⁸ rad, speed by 1.8 × 10⁻⁶ rad/s, winding peak by 0.00151 A and net energy by 7.1 µJ. Regression limits of 0.25 mrad, 0.05 rad/s, 0.25 A and 0.01 J screen for material changes in that short move. The impact peak, shaft break and full-duration trajectories still need independent model or physical validation.
