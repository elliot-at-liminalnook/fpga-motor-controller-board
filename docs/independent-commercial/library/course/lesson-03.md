# Lesson 3. Gate drivers, dead time and why shorts happen

**The moteus x1 asks for a 50 ns pause between switching one transistor off and its partner on. Emptying a transistor's control input takes about 1,000 ns. What prevents a short is the driver chip watching the transistors, not the 50 ns.**

Written 2026-12-23. We have built and measured nothing. Letters in brackets point to the sources.

## What you can do afterwards

- Estimate how long a transistor takes to switch off.
- Name four ways a drive can short its supply, and the guard against each.
- Explain why we need one board that resets the drive and another that cuts the supply.

## The parts

Each motor wire connects to a pair of transistors, called a *half-bridge*. The upper one joins the wire to the battery, 37.8 V when full. The lower one joins it to *ground*, the battery's negative side.

A transistor's *gate* is its control input. It behaves like a small capacitor: put charge in and the transistor turns on; take it out and it turns off. Charge is counted in nanocoulombs (nC). One ampere moves 1 nC every nanosecond.

A *gate driver* is the chip that moves this charge. The x1 uses a TI DRV8353S driving onsemi FDMT80080DC transistors [A].

*Shoot-through* means both transistors of a pair conduct at once. The battery is then shorted through two parts of about 1 mΩ each.

*Dead time* is the pause in which both are off. Motor current cannot stop at once, so it flows through a *body diode*, a one-way path built into each transistor.

## Worked sum: is 50 ns enough?

| Quantity | Value | Source |
|---|---|---|
| Gate charge, 0 to 10 V | 195 nC typical, 273 nC maximum (40 V, 36 A) | [B] p. 2 |
| Current pulling charge out of the upper gate | 200 mA, for the first 1,000 ns | [C] |
| The same after 1,000 ns | 100 mA | [D] p. 14 |
| Extra dead time requested | 50 ns | [C] |

- Typical, charge ÷ current: 195 nC ÷ 0.2 A = **975 ns**.
- Largest gate: 200 nC leaves in the first 1,000 ns. The other 73 nC needs 73 ÷ 0.1 A = 730 ns. Total **1,730 ns**, if nothing else helps.
- Charge removed in 50 ns: 0.2 A × 50 ns = 10 nC, about **5%** of the typical total.

After 50 ns the upper transistor is still fully on. A driver that only counted to 50 ns would short the battery.

The DRV8353 instead measures the gate voltage and waits until the first transistor is off. Only then does it add the 50 ns [D, p. 36]. In one direction of motor current, its measuring circuit adds another 100 to 200 ns [D, p. 37].

**What the sum leaves out.** The transistor is off before its gate is empty. That point, the *threshold*, lies between 2 V and 4 V, depending on the part [B, p. 2]. So 975 ns is the time to empty the gate, not the dead time. The lower gate also empties faster: the x1 pulls it with 1,200 mA [C], so 195 ÷ 1.2 = 163 ns.

**The x1's real dead time is not published, but the maker's code gives a hint.** Its heat model holds the diode's voltage multiplied by the time it conducts, for each changeover. The maker fitted 0.33 V·µs to heat tests, then raised it to 0.7 to be cautious [E]. The diode drops about 0.8 V at 36 A [B, p. 2].

- Fitted: 0.33 ÷ 0.8 = 0.41 µs, about **410 ns**.
- Raised: 0.7 ÷ 0.8 = 0.875 µs, or 875 ns.

The fitted figure is the better guess. It is an average of both changeovers, worked out from heat, so nobody has seen it on a scope. Confidence: low to medium.

## Four ways to get a short

| Cause | What guards against it on the x1 |
|---|---|
| **Both told to turn on** | The firmware selects the chip's "3x" mode [C]. One signal then chooses upper *or* lower, so no command can ask for both [D, p. 30] |
| **One turns off too slowly** | The gate watching described above. If a gate has not responded after 1,000 ns, the chip turns all six transistors off [C; D, pp. 37, 52] |
| **A fast voltage swing turns the "off" one back on** | The chip holds that gate down with about 2 A [D, pp. 14, 37] |
| **Something breaks:** a pinched motor lead, a metal chip, a failed transistor | Only a *trip*, an automatic switch-off at high current. It may come too late |

**The third cause is real for this transistor.** When the motor wire jumps by about 40 V, some 36 nC is pushed into the gate that should stay off [B, p. 2]. Lifting that gate to the lowest threshold takes roughly 14.8 nF × 2.0 V = 30 nC. Without the strong hold, it could turn on. Heat makes this worse: the threshold falls by about 12 mV per °C [B, p. 2]. (Rough estimate.)

**The trip is a last resort.** The chip measures the voltage across a transistor that is on. The x1's firmware sets 0.7 V for 4 µs [C]. With typical parts:

- At 25 °C, that means 0.7 V ÷ 1.06 mΩ = **660 A**.
- At 125 °C, it means 0.7 V ÷ 1.74 mΩ = **402 A**.

Part differences widen this to about 284 to 726 A [H]. So the trip does not protect the motor, rated 40 A in still air [F]. In simulation, 21 of 36 shorted motor leads had not tripped it after 45 µs [G].

## What this means for our stop boards

We plan two small boards. The *joint board* watches one joint. It can close the brake and *reset* the drive, which means holding its processor's restart pin. The *supply board* can disconnect a *branch*, the group of drives fed by one supply wire.

A reset turns all six gates off. Our simulation says about 15 µs with typical parts and 61 µs with the worst ones we tried [H].

A transistor that has failed as a short ignores its gate. In simulation, turning on its partner then draws about 1,825 A from the capacitors on the drive board [G]. The transistor is rated for 1,453 A in a short pulse [B, p. 1]. Expect to lose the board.

So the jobs are split:

- The **joint board** closes the brake and resets a drive that still obeys.
- The **supply board** cuts the branch when the drive no longer obeys. Every drive on that branch loses power. It cannot stop the charge already in the drive's capacitors.
- The **brake** holds the arm in both cases, once closed (24 to 32 ms).

## One common mistake

**Reading `dead_time_ns = 50` as the real dead time, then raising the gate current for speed.** Leave both settings as delivered.

Faster gates do shorten the changeover. They also make the voltage swing faster, which strengthens the third cause.

A sum shows why. The hold must work through the resistance inside the transistor's own gate, 1.8 Ω typical [B, p. 2]. During the swing, the current pushed into the "off" gate is at most about equal to the current turning its partner on. For the lower transistor that is 850 mA [C]. So the "off" gate can rise by up to 0.85 A × 1.8 Ω = **1.5 V**. The lowest threshold is 2.0 V at 25 °C. Twice the gate current would give 3.1 V. (Rough upper estimate.)

The maker's own code limits gate current on one older board (r4.8) because more could damage it [C].

## Three questions

**1. If you set the dead time to 400 ns, the chip's longest, is the drive safer?**
Slightly, against slow turn-off, but not against broken parts. It also costs voltage. The average loss is about battery voltage × dead time × switching rate. At the 20 kHz our joint model uses, the extra 350 ns costs 37.8 V × 350 ns × 20,000/s = **0.26 V**.

**2. Is 0.26 V a lot?**
Yes, for this motor at standstill. Holding 17.3 N·m through 15:1 needs 17.3 ÷ (15 × 0.083 N·m/A) = 13.9 A, ignoring friction. One winding is 24 mΩ [F], so that takes only 13.9 A × 0.024 Ω = **0.33 V**. The drive can add voltage to make up the loss, but it then knows less well what the motor really receives.

**3. The drive reports a driver fault, and resetting it does not clear the fault. Should the robot try again?**
No. A transistor may have failed as a short, and each new attempt could draw a huge current. Keep the brake closed, cut the branch and replace the board.

## Read next in the project

1. [What a dead short does to the drives](../../topics/SHORT.md).
2. [The reset-pin stop](../../topics/RESETSTOP.md).

## Still unknown

- The x1's real dead time. An oscilloscope recording of both gates of one half-bridge would settle it. Our [winding check](../../topics/GUARDPACK.md) depends on it.
- The gate voltage at which the DRV8353 decides "off". We found no number in its datasheet.

## Sources

B, D and F are makers' specifications; A, C and E are design files or code. Code was read at moteus commit `dfd74db`.

- **[A]** Maker's x1 board files, `hw/x1/gate_driver.kicad_sch` and `h_bridge.kicad_sch`, [moteus](https://github.com/mjbots/moteus).
- **[B]** [onsemi FDMT80080DC](https://www.onsemi.com/pdf/datasheet/fdmt80080dc-d.pdf), Rev 3, pp. 1–2. 25 °C unless stated.
- **[C]** moteus `fw/drv8323.h`, lines 233–320 (x1 is "family 3"), and `fw/drv8323.cc`, lines 43–61 and 273–295.
- **[D]** [TI DRV8353](https://www.ti.com/lit/ds/symlink/drv8353.pdf), SLVSDY6A, pp. 13–16, 30, 36–37, 50–52. Gate currents and hold current are typical figures; TI gives no limits.
- **[E]** moteus `fw/moteus_hw.cc`, lines 600 and 653; `fw/fet_thermal_model.h`, lines 180–183.
- **[F]** [ODrive motor table](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html), read 2026-12-23. Resistance is phase to neutral; currents are peak phase current.
- **[G]** [SHORT](../../topics/SHORT.md), x1 section. Our simulation.
- **[H]** [RESETSTOP](../../topics/RESETSTOP.md), timing table and trip table. Our simulation; the trip range is a hand sum from data sheets (0.63 V ÷ 2.22 mΩ hot, 0.77 V ÷ 1.06 mΩ cold).
- Brake time: [RESETSTOP](../../topics/RESETSTOP.md). 20 kHz rate: `independent/commercial/joint/outside/data.py`.

*Checked by a second reader, 2026-12-23. The sums were redone by hand. Sources A to F were opened (A to E as saved copies, F online), and G and H were compared with our own pages. Corrected: the largest-gate time is 1,730 ns, not 1,365, because the chip halves its pull after 1,000 ns; the maker's fitted 410 ns is now preferred to the padded 875 ns. Added: the slow-gate fault, the 100 to 200 ns extra delay, the lower gate's faster turn-off, the effect of heat on the threshold, the trip's full range, the worst reset time, the gate-current sum, and plain meanings for terms used too early.*
