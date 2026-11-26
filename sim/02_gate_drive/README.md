# Lesson 02: the gate is a capacitor, and it needs a driver

## The idea

A MOSFET has three pins. Current flows from **drain** to **source**, and
the voltage on the **gate** (measured against the source) decides whether
it may. Below a **threshold** voltage the MOSFET blocks. Well above it,
the MOSFET conducts with very little resistance.

No current flows *through* the gate. It is an insulated plate, which makes
it a capacitor. To change the gate voltage you have to move charge onto
or off that capacitor, and how fast you can do that depends on how much
current your gate drive can supply.

That matters because of what happens in between. Fully off, the MOSFET
has voltage across it but no current. Fully on, it has current but almost
no voltage. Heat is voltage times current, so both states are cool. But
partway through switching it has **both at once**: here, 24 V and 10 A,
which is 240 W for as long as the transition lasts.

**The takeaway: switching heat is proportional to how long the transition
takes, and that time is set by gate current. A gate driver exists to
supply that current.**

## The circuit

[gate_drive.cir](gate_drive.cir) switches a 10 A load on a 24 V bus with
one MOSFET. It runs twice, changing only the resistor between the drive
source and the gate:

- **5 Ω, strong drive.** Peak gate current 12 V / 5 Ω = 2.4 A. This is
  the sort of current a gate driver chip supplies.
- **500 Ω, weak drive.** Peak gate current 24 mA. This is the sort of
  current a logic pin supplies.

The MOSFET is not a real part. It is built from three visible pieces with
round-number values, so that the hand calculations can be followed:

| Piece | Value | What it is |
|---|---|---|
| Channel | threshold 3 V, strength 50 A/V² | Passes current 25 × (gate voltage − 3)² amps |
| Gate-to-source capacitor | 3 nF | Most of the gate's capacitance |
| Gate-to-drain capacitor | 0.5 nF | Small, but it controls the voltage swing |

## What happens during turn-on

Follow the gate voltage in the plot below. There are four stages.

1. **Delay.** The gate charges from 0 V to the 3 V threshold. Nothing
   else happens.
2. **Current rises.** From 3 V to about 3.6 V the channel opens until it
   carries the full 10 A. The drain is still at the bus voltage.
3. **Voltage falls, and the gate stalls.** The drain voltage now drops
   from 24 V to nearly zero. As it drops, it pulls charge through the
   gate-to-drain capacitor. That uses up *all* the gate current, so the
   gate voltage stops rising. This flat step is called the **Miller
   plateau**.
4. **Finish.** Once the drain is low, the gate charges the rest of the
   way to 12 V, lowering the on-resistance.

Stages 2 and 3 are where voltage and current overlap, so they are where
the heat is. Turn-off is the same four stages backwards.

## Hand calculations

Using the 5 Ω case. The gate's time constant is resistance times total
gate capacitance: 5 Ω × 3.5 nF = 17.5 ns.

**Plateau voltage.** The gate voltage at which the channel carries 10 A:

    10 = 25 × (V − 3)²   →   V = 3 + √(10 / 25) = 3.63 V

**Current rise time (stage 2).** The gate charges from 3 V to 3.63 V,
heading toward 12 V on an RC curve:

    t = 17.5 ns × ln((12 − 3) / (12 − 3.63)) = 1.3 ns

**Voltage fall time (stage 3).** The gate current during the plateau is
(12 − 3.63) / 5 = 1.67 A. All of it goes into the 0.5 nF gate-to-drain
capacitor, which has to swing by the off-state drain voltage. That is the
24 V bus plus about 0.6 V for the diode that carries the load current
while the MOSFET is off:

    t = 0.5 nF × 24.6 V / 1.67 A = 7.35 ns

**Turn-on energy.** In stage 2 the current ramps up at full voltage; in
stage 3 the voltage ramps down at full current. Each is a triangle, so
the average power is half the 246 W peak:

    E = ½ × 24.6 V × 10 A × (1.3 ns + 7.35 ns) = 1.06 µJ

**Turn-off energy.** Same method, but the gate is now discharging toward
0 V from only 3.63 V, so the gate current is smaller (3.63 / 5 = 0.73 A)
and the edge is slower: 2.49 µJ.

For 500 Ω every time, and so every energy, is 100 times larger.

## Run it

```bash
python3 run.py
```

## Result

| Quantity | Strong: sim | Strong: hand | Weak: sim | Weak: hand |
|---|---|---|---|---|
| Plateau voltage | 3.683 V | 3.632 V | 3.633 V | 3.632 V |
| Voltage fall time | 7.41 ns | 7.35 ns | 735 ns | 735 ns |
| Turn-on energy | 1.00 µJ | 1.06 µJ | 102 µJ | 106 µJ |
| Turn-off energy | 2.38 µJ | 2.49 µJ | 235 µJ | 249 µJ |

All eight agree within 6 %; the script fails if any differs by more than
10 %.

What that means as heat, since each switching cycle has one turn-on and
one turn-off:

| | Strong drive | Weak drive |
|---|---|---|
| Switching heat at 20 kHz | 0.07 W | 6.7 W |
| Switching heat at 100 kHz | 0.34 W | 34 W |
| Heat while simply on (for comparison) | 0.22 W | 0.22 W |

![Simulation result](gate_drive.png)

The two columns look alike on purpose. The shape is identical; only the
time axis differs, nanoseconds on the left and microseconds on the right.

## Why this matters for our motor

The D5065 has only 16 µH of inductance, so keeping its current ripple
down will take a PWM frequency well above 20 kHz. Switching heat rises in
proportion to frequency. With a strong gate drive that is affordable.
With a weak one it is not: 34 W in a single MOSFET at 100 kHz.

## Why the numbers do not match exactly

- **Energies are 4 to 6 % lower in the simulation.** The hand calculation
  treats the current rise in stage 2 as a straight ramp. It actually
  follows a curve that starts slowly, so less heat is produced than the
  triangle predicts.
- **The strong-drive plateau is 0.05 V higher.** The 1.67 A of gate
  current passes through the gate-to-drain capacitor and into the
  channel, so the channel carries 11.67 A, not 10 A, and needs slightly
  more gate voltage. With the weak drive the gate current is 100 times
  smaller and the effect disappears.

## What this lesson does not cover

- **A real MOSFET's capacitances are not constant.** The gate-to-drain
  capacitance in particular grows several-fold as the drain voltage
  falls. Datasheets handle this by quoting gate *charge* instead, and the
  same method works with charge in place of capacitance times voltage.
- **Drain-to-source capacitance and the diode's turn-off behaviour** both
  add switching loss and are left out here.
- **Wiring inductance** causes voltage spikes and ringing at these speeds.
  That is a layout topic.
- **3.3 V may not be enough voltage at all.** This lesson isolates the
  current problem by giving both cases 12 V. A logic pin also falls short
  on voltage, which is a second reason a driver is needed.
- **The high-side switch.** Its source pin is not at ground, which makes
  driving its gate harder. That is a later lesson, on the bootstrap supply.

## A note on the simulator

The netlist sets `.options abstol=1n`. Without it this circuit makes
ngspice stall: its default insists that currents settle to within one
picoamp, which is finer than its arithmetic can resolve on a 10 A
circuit. The setting was tested on 18 combinations of gate resistance and
time step and all ran cleanly.

## Things to try

- Set `vdrv` to 3.3 and run the strong case. The plateau needs 3.63 V.
  What happens to the drain voltage, and to the heat?
- Double `cgd`. Which of the four numbers change, and which do not?
- Change `rg` to 50. Predict the energies before you run it.

Remember to change the matching constants at the top of `run.py`.
