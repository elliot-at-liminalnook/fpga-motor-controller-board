# Power tree, installed heat and independent protection

**One managed energy system with local fault containment.** A shared battery saves repeat hardware, but opening its cable can leave a controller generating into its own capacitors. Size the local response for that disconnected condition. Keep a standalone profile with the same protections for a single controller.

```text
pack and BMS → pack fuse → independent disconnect and signed pack V/I
                                  │
                  monitored precharge + main isolation
                                  │
                    protected robot energy bus ↔ shared brake banks
                        │                       + temperature and continuity
                branch fuse / isolation / precharge / reverse control
                        ↕
              signed branch V/I → local capacitors ↔ two motor bridges
                                         ↓
                        autonomous local sink + rail protection
```

The arrows describe functions, not a wiring design. Review source and return paths, isolation from chassis, shield currents and auxiliary supplies. Local energy management must remain available through lost communication, branch opening and bounded rail collapse. If it cannot, establish a physically independent safe stopping path or restrict the installation. Never infer safe disconnection from zero torque command.

## Voltage and current options

P means precision here. All voltage spans and timing examples below are provisional.

| Option | Example electrical envelope | Benefits | Cost and test |
|---|---|---|---|
| P on lower rail | 12–25.2 V input study, ±8 A linear, 2/5 A model | Less voltage per pulse, smaller switching and protection stage. | A dedicated battery or lower rail. Ordinary source-only converters cannot be assumed to absorb regeneration. Test return, local dump and rail loss. |
| H first | 24–50.4 V study, existing 12S upper case, ±80 A linear, 30/60 A objective | Direct comparison with A and useful low-speed torque. | Revisit switch and driver together. Check weak supply, auxiliary startup and loaded voltage drop. |
| H wide | Extend to 67.2 V for 16 cells at 4.2 V or down toward 18 V | More back-EMF headroom or broader low-voltage support. | Requalify capacitors, bias supplies, divider, clearances, driver common mode, protection and contacts. A's brake would turn on during normal full charge. |
| H+ experiment | 80/100 A snapshots only | Tests whether reduced resistance, paralleled switches, busbars or a liquid plate earn their cost. | New shunt and sensor range, current sharing, package, terminal, thermal and fuse work. No automatic rating. |

Compare at actual load. For a fixed 1 kW electrical input, 24 V needs 41.7 A, 50.4 V needs 19.8 A and 67.2 V needs 14.9 A. The lower-voltage cable can dissipate 4.41 times as much as the 50.4 V cable at equal resistance. Torque at stall depends on winding current and temperature, not maximum rpm. Use motor back-EMF plus resistive, inductive and modulation reserve to specify speed per installation. Track independently driven overspeed even with gates off. Define per-variant brownout, precharge, permissible charge, dump, trip and absolute stress bands with hysteresis, tolerance, propagation and recovery energy. Do not scale thresholds by cell count alone.

### Bridge decision

Use a two-level three-phase bridge as the comparison. It preserves the FOC model and six gate paths per axis. Compare compact top-cooled or bottom-cooled low-inductance packages with the A footprint. Parallel pairs lower ideal conduction resistance but raise gate charge and dynamic imbalance. A three-level bridge can reduce voltage steps on a wide rail but adds balancing and fault states. Defer unless wide-bus capability is essential.

The [A nonlinear trials](../../sim/02_gate_drive/MITIGATION.md#local-rail-damping-on-r) reached 141.35 V at 30 A on a 100 V device and 118.26 V on a short. The parallel series-RC hypothesis at 470 nF effective, 0.22 Ω and 4 nH reduced these to 56.96 and 91.30 V. Changing mounting and effective capacitance produced **three rating violations in 32 rows**, up to 116.72 V and up to 87.4 A branch current across the sweep. No part selection follows from that nominal success.

- Compare restructured commutation loops with distributed ceramic return, Kelvin gate source and local damping against a higher voltage class with compatible driver. Model both devices, nonlinear charge, diode recovery, package and stray inductance, reverse current, pulse width and the common return. Check repeated pulse energy, effective capacitance at DC bias and heat in the damping branch.
- A higher-voltage MOSFET alone does not upgrade the driver. [TI DRV835x SLVSDY6A p. 10](https://www.ti.com/lit/ds/symlink/drv8353.pdf) limits VDRAIN to 102 V and 2 V/µs. [A pin replay](../../board/dual/fields/README.md#driver-pin-replay-on-r--hold) reached 6.75 V/µs over 1 µs. Compare a separate high-voltage driver architecture with independent fast detection and verified bias operation at near-static duty. Any drain filter must preserve detection time and charge-pump behavior. Verify switch-node, gate and relative pin limits, common-mode immunity, bootstrap refresh, startup and under-voltage responses.
- Route short commutation and sense paths first. Use extracted complete paths, convergence checks, current-sharing maps and manufactured geometry. At H compare 4-layer heavy outer copper with 6-layer paired returns and local busbar. At P compare a standard 4-layer stack. Choose by measured cost, loop and thermal evidence. [A copper trials](../../board/dual/fields/TRIALS.md) found one terminal pin took 11.08 A of 40 A shared by nine.

## Shared supply and direct power

- One independent power manager measures pack voltage, signed current, contact state, BMS acceptance, temperatures, protection history and precharge completion. Branch nodes measure **coincident** local link voltage and branch current before the local capacitor. Positive power is draw. Average products of time-aligned samples, integrate signed energy, report clipping, bandwidth, skew and uncertainty. Separate brake current, motor estimates, link energy change and loss. A common branch meter cannot assign power uniquely to either motor.
- Compare Kelvin shunt plus isolated high-side measurement with a bidirectional magnetic transducer. A 100 µΩ shunt at 70 A gives 7 mV and 0.49 W. 10 µV error means 0.1 A. At A's 358.6 A recovery current it sees 35.86 mV and 12.86 W instantaneously. Check pulse energy and signal saturation. As a slow independent check [TI INA228 pp. 1, 7–8](https://www.ti.com/lit/ds/symlink/ina228.pdf) has an 85 V input ceiling. Do not assume common-mode survival, simultaneous conversion or sufficient speed for trip protection. Reserve simultaneous fast V/I inputs and independent overcurrent protection.
- Provisional branch metrology goal at DC is ±(1% of power + 2 W) for the H fixture, ±(1% + 0.2 W) P, with separately reported transient energy error ≤3% on benchmark pulses above 5 J. H's 0.1 A uncorrected error alone represents 5.04 W at 50.4 V. Require offset correction, dual range or different sensor. Correlate against an independent power analyzer and include switched common-mode, both directions and timing error.
- The [offline grant ledger](../../revb/SHARED.md) tests delayed reductions and separated draw and return allowances. Installed enforcement remains open.
- Manager assigns expiring positive draw and charge grants separately. Sum outstanding grants plus uncertainty and step reserves within independently qualified pack limits. Before reallocating, wait for acknowledged reduction or expiry including clock uncertainty. Split locally by demand. Under a 30 A grant, 5 and 25 A requests can use 30 A instead of 20 A under an equal split. Never depend on another drive continuing to regenerate. Expired grants prevent increased draw and assume zero charge acceptance. Reserve local supervisor and support power independently.
- Model minimum and maximum battery impedance, stored downstream energy, DC interruption, fuse time-current and clearing energy vs wire, connector, switch and BMS withstand, plus fault selectivity across branches. A fuse cannot suppress individual gate transients. A's [5 mΩ thought experiment](../../board/dual/BATTERY.md) gives 10.08 kA at 50.4 V before other impedance. Actual pack construction and manufacturer curves are unresolved. No assumed fuse rating for B.

### Precharge and recovery

[December 13 qualification study](../../revb/RECOVERY.md#startup-and-total-installed-cost) identifies a conflict between the 4.7 Ω example and the 2 A startup model. The alternatives remain provisional.

[Screen](RESULTS.md) uses A's upper 1.73 mF per node. At 24 nodes, 41.52 mF stores 52.73 J at 50.4 V. Through a shared 4.7 Ω resistor, even unloaded it takes 900 ms to come within 0.5 V. Constant 75 mA per node would leave an 8.46 V gap. Compare sequential isolated branches with active current-limited charging and delayed nonessential loads. Verify polarity, welded contacts, shorted link, timeout, cooldown, brownout recovery and discharge indication. Require independent requalification of voltage match after a drop. A's recovery surge was 358.6 A despite initial precharge. Power cycling must not reset hot-start or brake energy budgets.

### Braking

[Isolated stop study](../../revb/RECOVERY.md#losing-the-battery-while-braking) checks depletion as well as overvoltage. A sink alone cannot guarantee holding power.

Include kinetic energy ½J(ω₁²−ω₂²), changes in gravitational potential, externally applied work and efficiency. Distinguish stored energy, watts during a pulse and repetitive average. Example axle inertia 0.002 kg·m² at 200 rad/s stores 40 J. Four axes returning 80% in 0.1 s deliver 128 J and 1.28 kW mean during the stop, 25.6 W averaged over five seconds. A 10 kg load descending 0.5 m adds up to 49 J before losses. Use the worst simultaneous credible trajectory and peak regeneration, including a powered-off drive being back-driven.

[Shared brake sizing](../../revb/SHARED.md#when-a-shared-brake-can-save-money) now compares simultaneous and staggered stops, including a lost path and the local pulse cost needed to break even.

A 1.73 mF isolated link rising from 50.4 to 58 V takes only 0.713 J, about 143 µs at 5 kW. For A, two axes without a dump tripped in 87.7 µs. **Network action is too slow.** Keep autonomous local response independent of the shared bank. Compare pulse-rated resistor, shared energy storage and a bidirectional power stage on pulse curves, mass, fault isolation, cooling and installed cost. Exercise open or short switch, lost sense, full battery, failed BMS, stuck contact and loss of one bank. A's [two-bank failures](../../board/dual/BRAKING.md#integrated-braking-at-93bbe87) also involved overcurrent. Stage torque within a validated travel limit. Never rely solely on a software charge command, ideal pack, or a surviving bank. A standalone drive needs a full local envelope or explicit operating restriction.

## Heat and support

[Illustrative conduction screen](RESULTS.md) assumes balanced phase current with sum of squares 1.5 I². P/G/H use per-phase motor resistance 350/100/39 mΩ, per active device hot resistance 10/6/4 mΩ and the shunts in [TORQUE](TORQUE.md). One switch conducts per phase in the approximation. The shunt column is the worst single phase. Total uses all three. At H 30 A, motor heat is 52.65 W, MOSFETs 5.40 W and shunts 0.675 W per axis. At 60 A, board conduction alone reaches 24.3 W per axis. At 100 A that becomes 67.5 W. A rise from 60 to 100 A multiplies resistive losses by 2.78. Ignore neither copper nor switching, diode, capacitor and supply losses in final models.

At two H axes and a 25 K allowed plate rise, 12.15 W board conduction at 30 A implies at most 2.06 K/W to ambient before other losses. Another 15 W would lower that to 0.92 K/W. This excludes local junction-to-plate rise. Compare an insulated chassis contact against a relieved plate with replaceable sink and optional fan. Map angle-dependent stall, simultaneous boost, connector interference, contact pressure, motor temperatures, hot restart, degraded pad and fan loss. A fixed 50 °C boundary is not a cooler design.

Keep A's [240 ms and 58 s guards](../../board/dual/COOLING.md) in A. For B, begin inhibited until a bounded envelope is established. Compare deterministic measured temperature and conservative I²t or thermal-state accumulation with a fixed fallback, no learned prediction. Derate before a support-critical joint loses authority. An overheated motor, lost encoder, broken power or emergency stop may eliminate torque immediately. Independent mechanical support must already cover that transition.

## Fault priority

```text
unpowered → inhibit → identity + supply + stop and trip proof → disarmed
                 ↑                       manual clear + fresh arm → enabled
stop OR unsafe rails OR hard trip OR dead watchdog → hardware veto + latched cause
link / clock loss with valid local authority → commissioned fallback → disarm
loss of safe feedback or support margin → independent support + inhibit
```

Use distinct stop, rail, watchdog, sensor and per-axis latch readback. Preserve asynchronous command veto and enable veto, capture brief interruptions, and ensure broken wiring defaults safe. Latch faults through reset as required by the hazard case. Autonomous dump operation must survive bridge veto. Fault removal alone never requests motion. Retain manual reset, startup test and fresh command sequencing. A fallback can coast a safe wheel, stage a controlled stop within power limits or hold a settled joint only with verified healthy sensing and sufficient power. Never issue an uncontrolled move toward an old position. A fuse, mechanical support or independent disconnect covers failures that a gate command cannot clear. Verify separately for each robot configuration.
