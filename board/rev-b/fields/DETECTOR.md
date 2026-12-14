# Revised protection at the twelve phase switches

**The revised circuit fixes a simulated input-voltage violation during ordinary switching. The fault and power-loss holds remain.** A motor phase short can draw destructive current before a voltage detector reacts. A simulated crossing of the threshold only starts the shutdown process.

The change was first routed on December 13 with PCB SHA-256 `b87a0743d13848011d38e78845f9bf5dfd2d467dfabee22b2637a0dfba19bb9d`. The earlier input on `d1117b5` used PCB `097f0c78203dc0840803454ba6e3f0db866b7b382c8a96dbaca1bcdf82923ad4`. [The old study](SWITCH-HOLD.md) preserves the earlier gate, protection and assembly tests. [The device register](../datasheet-log.md#changing-all-twelve-phase-fault-circuits--december-13) identifies the sources and conditions.

## What is different

Each isolated driver watches the voltage across its switch. A working switch quickly pulls that voltage down. If the voltage stays high, a small capacitor charges until the driver detects a fault.

- On the old circuit, a rapid voltage change at the other switch could pull the input below its −0.30 V absolute limit. Both clamps are now at the drain diode anode. The 1 kΩ resistor between this point and the input limits the input current. Check against TI's local-clamp recommendation before release.
- A 330 pF capacitor by the input filters the disturbance. Each new 3.9 kΩ resistor feeds the anode from the driver's turn-on output, before the 51 Ω gate resistor. This speeds detection when the switch is supposed to conduct. The [supply estimate](POWER.md) includes the extra current. An open charging resistor can delay protection.
- The BAV21WS drain diode has a lower specified junction capacitance than the previous BAS21H. The board uses a dedicated SOD-323 footprint. Pin 1, the band, goes to the drain. Check its marking and polarity at all twelve locations. [The independent check](../independent/ORIENTATION.md) includes a deliberate reversal.

The [screen](boost_screen.py) compared 255 RC combinations and 60 simulated transitions on five candidate networks. The two-node calculation uses mA, kΩ, pF and ns. It solves two coupled linear capacitor equations during the initial 200 ns of discharge and again during active charging. The equilibrium of the 0.5 mA, 15.275 V example is 17.225 V on the anode and 17.725 V on the input if clamps are omitted. Only the first crossing below the clamp knee is used. The [regression](tests_assist.py) checks the divider, equilibrium, sign of leakage, steps, open components and boundary classifications.

## What the simulations establish

| Constant high drain at 60.3 V | Low capacitance, extra +100 µA | Study | Late, −15 µA | Stress, −100 µA |
|---|---:|---:|---:|---:|
| Fitted, µs to threshold | 1.036 | 1.440 | 2.486 | 2.608 |
| Charging resistor open, µs | 4.535 | 7.349 | 11.970 | 15.012 |
| Filter capacitor open, µs | 0.232 | 0.316 | 0.719 | 0.752 |
| 5 pF total sensing capacitance, µs | 1.045 | 1.450 | 2.500 | 2.623 |

The signed currents in this table are **net input perturbations**. They include hypothetical driver and board paths. They are different from reverse leakage supplied by the drain in the power-off test. The no-stray mathematical control trips in 1.008 µs. At 32 checkpoints the maximum difference from the two-node calculation was 4.41 ns, within 0.5 ns or 0.1%, whichever is larger. The largest charge discrepancy was 0.0024%. The previous circuit's late cases reached 5.55 µs. Moving only the clamps still allowed 5.43 µs.

Add up to 300 ns for the specified response to the start of the driver output fall under the manufacturer's test conditions. The 2.608 µs stress case then reaches 2.908 µs. The earlier [soft shutoff calculation](SWITCH-HOLD.md) adds about 0.64 µs in one model. The current, energy, bond and semiconductor limits during an actual short have **not** been established. A shorted switch, interrupted return and missing driver supply need separate protection.

[The 200 moving-drain tests](detect_fitted.py) replay both switches, both directions, and normal, tall, weak, loose and abrupt recovery phase A-U cases. The extremes were −0.09342 and +6.348 V at the input, with zero nuisance flags. The original 160 cases produced 82 negative excursions. The original ordinary case reached −0.357 V. The updated ordinary case reached −0.037 V. The [independent solver](../independent/XYCE.md) reproduces the old and new values. The detector model uses simulated drain and reconstructed turn-on waveforms with a local common source. It omits their response to detector current. A separate coupled test addresses that omission.

At the sensing diode the largest pulse was 490 mA, at the negative clamp 47.4 mA. These have different qualifications than the 625 and 300 mA comparison levels. Verify reverse recovery, repetition, mounting and dissipation at temperature. For the selected high-stress transient reruns the change with a halved step and different integration was below 0.033 mV. Maximum charge imbalance was 0.0011%. The 50 ns nuisance screen is a filter assumption. The absolute voltage limits apply even to a briefer pulse.

## Driver supply missing

The [isolated injection test](fault_supply.py) imposes a drain rise and fall to 60.3 V, each followed by 30 µs of settling. The driver supply is held at zero. No internal input clamp is credited. The external 51 Ω, 10 kΩ and 3.3 nF remain. The table uses a floating driver output. A separate variant clamps the output to zero. The gate model omits transistor capacitance, motor current, two-switch Miller injection and supply transients.

| Event | Maximum input with 1.5 pF | Interpretation |
|---|---:|---|
| 10 ns, no extra leakage | 0.205 V | The 5 pF control reaches 0.676 V and exceeds the 0.30 V limit. |
| 1 ms, no extra leakage | 0.0013 V | Slow external charging injects less current. |
| 100 µs, 15 µA peak | 0.188 V | The diode's 100 °C test current is applied at much lower voltage. |
| 100 µs, 100 µA peak | 1.235 V | Fails the input limit in an intentionally high leakage stress. |

The last case is a **fault screen**, not a measured leak or a guaranteed device limit. The BAV21WS sheet gives no equivalent 150 °C leakage guarantee. Its 1.5 pF at 0 V and 1 MHz omits layout coupling. Establish the actual hot injection, capacitance, Miller response, reverse drive of OUTH, bias brownout and the condition of a motor already turning at loss of power. Verify the energy sink and independent physical support before powered work can be considered.

## Replay

Start in `board/rev-b` with the [switching inputs](SWITCH-HOLD.md) regenerated for the current PCB. Use one numerical job at a time.

~~~sh
source geometry_env.sh
python3 -B fields/tests_assist.py
python3 -B fields/boost_screen.py --edges
python3 -B fields/detect_fitted.py
python3 -B fields/detect_fitted.py --edges
python3 -B fields/fault_supply.py
independent/run.sh xyce
~~~

The primary CSV files are under `out/fields/desaturation` in `fitted` and `unpowered`. The Xyce report includes all solver comparisons, with a separate field for tested case data. The earlier `desat.py` and `pin_clamp.py` studies are negative controls. Preserve their failures and the two actual on-board protection paths.

## Loading the driver and drain simultaneously

**The [paired results for `e6318867`](../independent/XYCE.md) cover 20 of the 32 external-capacitance cases.** Three of those pairs disagree. The solver comparison table in the checkpoint keeps missing ngspice values blank. The lack of an observed error in a single-solver trial cannot resolve a missing comparison.

A [numerical diagnostic](joint_stability.py) kept the circuit fixed and changed integration only. It used four 4 nH cases at 100 ps, including one that succeeded with the original settings. All 16 attempts stopped on a time-step error. This diagnostic adds no successful cases. Reproduce after the primary run with `python3 -B fields/joint_stability.py`. It returns a failure and saves `out/fields/desaturation/integration/probe-gear-limit-trap-euler-100.json`. The separate [detector reference proposal](joint_ports.py) and [port transformations](wiring_ports.py) are unexecuted drafts, excluded from qualification.

### Earlier board

The first [ngspice experiment](detect_joint.py) completed 10 of 32 attempts on `b87a0743`. It returned a time-step failure for 22 despite smaller steps and changes in integration method. Run `python3 -B fields/detect_joint.py` to reproduce that incomplete sweep. Do not use truncated traces. The separate [Xyce integration](../independent/xyce_joint.py) completed all 32 when it approached the starting freewheel current gradually during the DC solve. The pulse current itself is constant. The ten paired checks agreed within 1% or 0.25 V on switch peaks, 2% or 1 µJ on integrated channel energy, 10 mV on input minima and 25 mV on input maxima. The other 22 are single-solver evidence. They remain outside the paired result.

The circuit uses the same two transistors and their own floating sources, 5 pF assumed on the driver pins, the two charging networks and 0, 4 and 12 nH nominal lead scenarios. The Zener branch gets twice the nominal inductance, the diode and negative clamp one times, each with 80 mΩ. Those are sensitivity inputs. Thirty pulses use the current-loop impedance frozen at 10 MHz, including both polarities. Two ordinary cases use the full frequency-dependent network and zero lead inductance. Current balance must stay within 1 mA and the freewheel state within 2 mA and 1 mV. Both one-way and two-way checks force the gate command throughout the pulse.

The lowest detector voltage was −0.0935 V, the highest 6.217 V. The largest drain diode current was 487 mA. The switch peak changed by at most 0.024 V against the matching zero-lead run. The operating cases gave no voltage, pulse current or nuisance flag. This exercise supports the one-way estimate at these conditions. It does not establish the active shutdown waveform, guaranteed current tolerance or semiconductor survival.
