# The upper switch supply can run down even with a larger capacitor

**Keep the processor's 92% maximum duty for now. Test a well-regulated local supply and verify that all three drivers are ready before permitting motion.** At −60 A, 60 kHz and 92% duty, the first calculation predicts 4.47 V for a 470 nF storage capacitor. The combined stress assumptions pull it down to 3.59 V. [TI specifies 3.8–5.25 V during operation](https://www.ti.com/lit/ds/symlink/lmg1210.pdf#page=4). The low result also needs about 256 mA at the start of recharge, past the diode's last tabulated point. The simulation is a reason to check the supply. It cannot set a safe duty or current.

## A short recharge interval can impose a voltage ceiling

Each upper transistor needs a supply that moves with the motor terminal. A small local capacitor provides this energy. The lower switch brings the terminal near ground so a diode can replenish the capacitor. This arrangement is called a bootstrap supply. A rising motor speed can leave little time with the lower switch on. Negative winding current further reduces the charging voltage. In this sign convention positive current flows out of the controller into the motor phase.

The [earlier budget](STAGES.md#high-side-supply-can-limit-holding-and-maximum-speed) assumed a charged capacitor at the start of every cycle. The [repeated calculation](../../revc/refresh.py) solves for the voltage at which each cycle replaces exactly the charge it uses. The [processor code](../../revc/m4/step.c) allows the upper command to occupy at most 92% of a period. The [motion fixture](../../revc/m4/live.cpp) delays each turn-on by 10 clocks at 168 MHz. That removes 59.52 ns from the lower pulse. We reserve another 25 ns normally or 53 ns in the combined case for settling and pulse errors. These reserves are hypotheses.

The lower switch's voltage changes the available source by current times on-resistance. The capacitor must support gate charge, high-side dynamic charge, diode recovery, leakage and bias during the interval without recharge. The charging path must also supply the driver while replenishing the capacitor. For each straight segment of the [diode approximation](../../revc/reference/refresh.csv), solve the resistor-capacitor exponential until either a segment boundary or the end of the pulse. Find a repeating cycle by bisection. For a very large capacitor, the diode current approaches its mean. If the available voltage at that current is already below the operating floor, extra capacitance cannot fix the problem.

## Startup needs a separate check

The [LMG1210 description on pp. 11–12](https://www.ti.com/lit/ds/symlink/lmg1210.pdf#page=11) includes a nominal 1 kΩ trickle path around its gated charging switch. In the [startup screen](../../revc/evidence/refresh-start.csv), a stationary phase at 0 V, the BAT46WJ model, a 5 V rail, 520 µA load and 1 µF effective capacitance need 2.18 ms to reach 3.8 V from zero. Using 4.75 V, 850 µA and the higher diode curve gives a final 3.69 V. Waiting longer cannot resolve that example. Increasing the supply to 4.95 V reaches 3.8 V after 3.84 ms. Raising the resting phase to 0.5 V loses that crossing again.

TI gives startup delays of up to 60 µs for the lower driver in independent mode and 28 µs for the upper driver **after** their supplies cross the startup thresholds. The specified idle currents may differ before startup. Neither delay establishes that the capacitor will charge. A moving load can generate voltage with all transistors off. Turning on the bottom switches to force recharge could brake a moving limb. Keep the separate load support, motion check, inhibit and explicit restart conditions. Verify actual floating supply readiness, disconnects, delays, and recovery during returning current before permitting drive.

## Tighter regulation helps more than capacitance alone in some cases

The [margin table](../../revc/evidence/refresh-margin.csv) keeps −60 A throughout a cycle as a stress assumption. The motor would rarely stay at this current and voltage indefinitely. The values below are simulated minimum voltages at the 92% PWM command. PWM means pulse-width modulation. The combined case uses the 4.75 V lower supply limit. The regulated example assumes the supply remains at or above 4.95 V at the driver. Both use 2 mΩ for the conducting switch.

| Diode model | Effective storage | 40 kHz combined | 60 kHz combined | 60 kHz regulated |
|---|---:|---:|---:|---:|
| BAT46WJ | 1 µF | 3.72 V | 3.73 V | 3.93 V |
| BAT46WJ | 2.2 µF | 3.81 V | 3.79 V | 3.99 V |
| PMEG10010ELR-Q | 1 µF | 3.76 V | 3.81 V | 4.01 V |
| PMEG10010ELR-Q | 2.2 µF | 3.87 V | 3.88 V | 4.08 V |

The BAT46WJ case at 100 kHz, −60 A and 4.75 V reaches at most 3.75 V with unlimited storage in this approximation. The [TI example diode](https://www.ti.com/lit/ug/snvu572/snvu572.pdf#page=16) and the larger PMEG are comparison parts. Neither has earned a place on a board. The PMEG table starts at 100 mA. The displayed rows keep the 100 mA forward drop below that current. The [full sweep](../../revc/evidence/refresh-grid.csv) also interpolates from zero to that first point to test sensitivity. Neither interpolation establishes the physical curve. The grid includes two assumptions below the first BAT46WJ reading too.

The [driver sheet, page 17](https://www.ti.com/lit/ds/symlink/lmg1210.pdf#page=17) recommends at least five times the bootstrap capacitance on the local driver rail. A 1 µF effective capacitor therefore suggests at least 5 µF effective locally. Check bias, heating, capacitance tolerance, simultaneous demand from all three phases, and local voltage ripple. Actual voltage at the transistor gate can fall below the floating supply during conduction. The [switching comparison](GATE-RANGE.md) also indicates possible reverse voltage stress on the charging diode.

## The numerical checks do not qualify either diode

| Assumption | Reference | Combined |
|---|---:|---:|
| Driver supply | 5 V | 4.75 V |
| Gate charge, dynamic charge, diode recovery | 28, 0.5, 1 nC | 34, 0.7, 3 nC |
| Forward gate leakage, driver idle, reverse diode current | 0.15, 0.52, 0.002 mA | 9, 0.85, 0.5 mA |
| Series path beyond diode | 0.5 Ω | 0.7 Ω |
| Conducting switch resistance | 1.5 mΩ | 2 mΩ |
| Room-temperature pulsed diode data | Typical | Upper table points |

The [device data](datasheet-log.md#the-upper-switch-needs-repeated-charging) mix test conditions. For example, 9 mA is a 125 °C limit at 5 V. Applying it to a falling gate voltage overstates leakage if leakage falls with voltage. Using room-temperature drop at high leakage is a deliberate stress assumption. Reverse current and recovery use shared comparison values. The 0.4 Ω charging switch figure applies at 100 mA. Its impedance and permissible repetitive peaks remain uncertain. The [profiles](../../revc/evidence/refresh.json) do not imply joint probability.

Across 5,760 grid entries, 748 fell below 3.8 V and 45 rose above 5.25 V. All high readings used the PMEG interpolation from zero and a 5.25 V rail. The sweep extrapolated beyond the last diode point in 715 entries. In 192 entries even the large-capacitor estimate fell short. Categories overlap. Do not use these counts as failure rates.

Eight operating points ran through ngspice and Xyce at maximum steps of 4 and 2 ns. In the first run Xyce emitted zero at time zero for a capacitor-only initial condition. Expressing the starting voltage at the node fixed the sample. A permanent check tests the first voltage. A 1 MΩ termination removes a disconnected-node warning on the ideal timing source. The [32 comparisons](../../revc/evidence/refresh-solver.csv) now agree within 0.00014 mV on minimum voltage, 0.0043 mV on periodic drift, 0.0046 mA on peak current and 0.0011 nC on input charge. They use the same static curves. The separate 0.02 mV, 0.05 mA and 0.005 nC tolerances isolate numerical changes well below the model uncertainty.

Run `python3 -B -m revc.refresh --local`. The [tests](../../revc/test/test_refresh.py) compare a single-resistance closed form, a direct time integration, the charging ceiling, startup and polarity. The covered model omits moving terminal voltage, switching transients in the charging path, actual driver startup current, internal clamps, capacitor parasitics and full rail dynamics. Each requires a separate check.
