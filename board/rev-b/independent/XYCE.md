# Two circuit solvers reproduce the detector problem and the revision

**The detector input stays inside the voltage screen in the completed simulations on board `e631886711e3`. The combined check still fails.** Twelve of the 32 coupled cases did not finish in ngspice. In three others, the calculated short pulses of diode current or charge disagree between solvers. The detectors, switch survival and support after power loss remain on hold.

## The export candidate reproduces the original problem and the fix

The test on motor A, phase U changes the detector while holding the imposed drain waveform fixed. At +60 A with a 50.4 V bus both solvers predict −0.357 V at the former input, outside its −0.30 V limit. They predict −0.037 V at the fitted input. Across the 17 fitted trials the lowest result is −0.0934 V. The longest delay to threshold with a fixed high drain is 2.608 µs. The delay excludes driver turnoff and the change in current during a physical fault.

On the same board the ordinary ±60 A switching pair peaks at 76.39 V in ngspice and 76.37 V in Xyce. The older 15 Ω gate network under its 60.3 V stress exceeds 239 V in both. This comparison checks a particular A-U circuit and the solver translation. The six-position [assembly comparison](../qualification/SWITCHING.md) varies the individual parasitic paths and missing components.

| Coupled detector model | Xyce finished | ngspice finished | Paired results within bands | Paired disagreements | Largest switch peak difference in completed pairs |
|---|---:|---:|---:|---:|---:|
| External capacitance | 32 | 20 | 17 | 3 | 0.117 V |
| Junction capacitance | 32 | 31 | 24 | 7 | 0.139 V |

The external-capacitance disagreements all involve abrupt recovery. All three miss the charge comparison. The negative-current 4 nH pair also misses the terminal current comparison. Moving the capacitance changes peak voltage by at most 0.014 V in Xyce. That small change does not establish reliable diode current. The two model versions cross 20 individual comparison bands. Keep the failed trials visible.

The time refinement completed three pairs at each of 100, 50 and 25 ps. It found ten solver or resolution differences. At 25 ps net charge differs by up to 0.0006 nC, while absolute charge differs by up to 0.3441 nC. Opposing errors can cancel in net charge. Keep the checks in each direction.

**Power loss can still violate a limit.** With the driver off and a 60.3 V edge in 10 ns, 5 pF and 1.5 pF cases give 0.676 V and 0.205 V respectively in Xyce. Applied leakage of 100 µA during a 100 µs ramp gives 1.235 V. The solvers agree within 5 mV. Voltage-dependent capacitance, actual hot leakage and motor-induced gate coupling remain unverified. See [the fault cases](../fields/DETECTOR.md#driver-supply-missing).

## Earlier revisions establish the comparison method

At revision `75b745b` the **fault detector input goes below its −0.30 V limit during ordinary switching** in both circuit models. Moving the two clamps to the far side of the series resistor improves the simulated voltage. The [later board](../fields/DETECTOR.md) incorporates that change with more input capacitance and a separate charging path. Fault energy remains unresolved. Matching answers give confidence in the calculation. Both programs share the device assumptions and cannot establish the real voltage.

Run `board/rev-b/independent/run.sh xyce` on a board with current [loop results](../fields/LOOPS.md). The [adapter](case_xyce.py) generates paired decks for ngspice and [Sandia Xyce 7.10.0](https://github.com/Xyce/Xyce/tree/a592a42ae7472151d1c8e3bca0ca62d27476f2f3). It rejects a mismatched board, unfinished trace, missing signal or failed analytical check. See [source and runtime](README.md#dependencies-and-credit). No device models from a proprietary simulator are used.

## What changed the answer

The first translation predicted only about 78 V in an old circuit where ngspice predicted 239 V. A reverse-biased diode briefly conducts while stored charge leaves it. Without a junction capacitance entry, Xyce omitted this charge in our test. The [diode implementation](https://github.com/Xyce/Xyce/blob/a592a42ae7472151d1c8e3bca0ca62d27476f2f3/src/DeviceModelPKG/OpenModels/N_DEV_Diode.C#L1351-L1377) and a four-diode test isolate the cause.

The hand check is the transit time of 42 ns times the change in forward current, about 3.79 nC. With capacitance omitted, ngspice gave 3.788 nC and Xyce gave zero. The adapter adds 10⁻²¹ F to those transit-time models for Xyce. It returned 3.790 nC for that value and for 1,000 times that value. All enabled variants must match their integrals within 0.2%. The omitted case stays in the regression. The higher old-circuit result is more credible under the stated transit-time model. Actual diode recovery charge still needs characterization.

## Motor A, phase U

The first run on December 13 used board SHA-256 `35bb12746aac8374a7c92bdd2e32d601b769cddbd9ddfd4fb957500484b05e58`. The [coupled loop model](../fields/SWITCH-HOLD.md) and original component equations are shared. Each row is the largest switch voltage over both current directions.

| Case | Supply | Phase current | ngspice | Xyce |
|---|---:|---:|---:|---:|
| Ordinary | 50.4 V | ±60 A | 76.40 V | 76.37 V |
| Fast diode recovery | 60.3 V | ±60 A | 86.11 V | 86.12 V |
| Prior 15 Ω circuit on the same copper | 60.3 V | ±60 A | 238.54 V | 238.66 V |
| Loose component bounds | 60.3 V | ±72 A | 126.86 V | 127.02 V |
| Weak drive | 60.3 V | ±60 A | 81.29 V | 81.29 V |

The 72 A case steps the DC current to its operating point before switching. Both solvers must start within 2 mA of the intended freewheel current and 1 mV of the bus voltage. Peak voltage tolerance is the larger of 0.25 V or 1%, with identical decisions at 160 V and 200 V. Allow 2% or 2 ns for transition time, 2% or 1 µJ for edge energy, 2% or 0.5 A for peak conduction current, 50 mV for the inactive gate and 10% or 0.1 A for its much smaller channel current. Absolute floors cover peak sampling and time-step differences. None expands a device limit.

## Detector and brake startup

The same drain waveform drives both detector tests to separate protection differences from switching differences. At +60 A and 50.4 V both solvers give −0.3568 V with the original clamps and −0.0837 V with both moved. Over 17 cases per circuit the minima are −0.5283 V and −0.1466 V respectively. The longest constant-drain times to fault threshold are 5.550 and 5.432 µs **before the driver turns off**. A 50 ns pulse filter is a model assumption. The fastest credible short circuit and the energy the switch can survive remain open.

Compare voltages within 10 mV, starting bias within 0.2 mV, crossings within 2 ns or 0.1%, and require identical limit classifications. The fixed-drain test must match the two-capacitor equation within 1 ns or 0.1%. A forced zero starting voltage would erase the initial bias, so both simulators solve DC first.

Both solvers reproduced the former false brake command up to 182.61 µs at 50.4 V and zero such time on the revised circuit. Both brake banks still request braking at 60 V. The 12 tests include a 2 ms ramp and a fast 68.57 µs startup at 50.4 V. Width must agree within 0.5 µs, gate within 30 mV and reference within 3 mV. Four rail charging tests must match capacitance times voltage divided by current plus half a 1 ns edge within 2 ns. These 61 transients per solver include the diode control. The charging bounds omit feedback loops, soft start and simultaneous load steps. Keep regulator startup and stability on hold.

The [two-way comparison](../fields/DETECTOR.md#loading-the-driver-and-drain-simultaneously) adds 32 Xyce transients on the routed revision. Ten of those also have valid ngspice waveforms. Time-step failures remain explicit on the other 22.

## After the detector change

PCB `b87a0743d13848011d38e78845f9bf5dfd2d467dfabee22b2637a0dfba19bb9d`, same tests as above, plus 17 paired tests on the revised circuit and eight power-loss cases. The 86 comparisons include the diffusion control. In the same order as the first table the ngspice and Xyce peaks were 76.40 / 76.36, 86.13 / 86.11, 238.35 / 238.43, 126.87 / 126.93 and 81.31 / 81.29 V. Regulator power-up comparisons use charge and prescribed ramp models. They exclude regulator feedback dynamics and cannot establish stability.

At the revised input both programs give −0.0371 V in the ordinary case, a minimum of −0.0934 V and a longest stationary threshold delay of 2.608 µs in the paired set. See [the wider sweep](../fields/DETECTOR.md). The unpowered pin voltage exceeds 0.30 V for both the intentionally high injected current and the former higher capacitance in a fast step. The programs must agree within 5 mV on pin peaks and the maximum external gate voltage and give identical absolute limit classifications. Xyce initially stalled on the 10 ns edge with tolerances 10⁻⁶ and 10⁻¹². The standard detector settings of 10⁻⁵ and 10⁻⁸ finished all eight cases, within the same acceptance criteria. A halved maximum step in ngspice independently checks peak sampling.

## Check time resolution before relying on the diode current

**Peak voltage can agree even when the short current reversals differ.** Run `independent/run.sh xyce` from `board/rev-b`. [The coupled check](xyce_joint.py) retains the original detector capacitance and separately estimates the effect of moving it inside the diode's series resistance. The second circuit also adds 0.1 fF at each intrinsic transistor diode. Both models use nominal lead lengths expressed as inductance. Changing the model can change damping. A more stable run alone cannot settle which represents the real devices.

For each of 32 initial conditions per model, compare the two programs against the same physical and numerical limits. Use the larger of 5 mA and 5% on positive terminal peaks. Use the larger of 0.025 nC and 2% on **each direction** of terminal charge. These are comparison bands for the circuit models. A missing trace fails the paired check even if the other program completes. Record the successful method, convergence floors, errors from earlier attempts and Kirchhoff current balance. The separate [driver and drain study](../fields/DETECTOR.md) lists the other voltage, timing and energy bands.

[The refinement](xyce_refine.py) replays three disagreements first seen on PCB `bffa57f7`. They cover the sharp case at 12 nH with external capacitance and two loose cases at 12 and 4 nH with junction capacitance. Hold the equations and iteration settings fixed for each program. Reduce the maximum time step to 100, 50 and 25 picoseconds. Check each pair and the change from the previous step within each program. Compare net charge with the integral of absolute current. A separate calculation interpolates the zero of each linear section. It records the error from rectifying samples before integration. It never replaces a failing charge comparison.
