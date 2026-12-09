# Lesson 13: the ladder that keeps the bus under 80 V

**What to take away:** no single part protects the 80 V parts on this
board. Three circuits do it between them, each stepping in above the
last: the brake resistor, a new over-voltage trip, and the surge diode.
Together they hold the bus under 80 V for a motor of up to about
145 µH per phase tripped at 80 A. Beyond that, nothing does.

Run it with `python3 run.py`. It takes a few seconds.

## The idea

When the motor brakes, it pushes current back into the board's supply
(the **bus**). With the battery connected, that current charges the
battery and little happens. If the battery is **not** there (its fuse
has opened, or its own protection has cut it off), the current has
nowhere to go but the bus capacitors, and their voltage climbs at
50 V per millisecond at 30 A.

Two kinds of part on the bus are rated for 80 V and no more: the gate
driver's supply pin and the six bulk capacitors.

## Why the surge diode cannot do it (audit 1.2)

A **surge diode** (TVS) conducts above a set voltage and soaks up a
short spike. The one at the battery entry, an SMBJ58A, starts between
64.4 and 71.2 V and holds a 6.5 A spike to 93.6 V. That is above 80 V.

The audit said to choose one "from the 80 V limit downward". That
turns out not to be possible. The diode of this family that holds
under 80 V, the SMBJ48A, starts to conduct at 53.3 V. The brake
resistor switches on at 57 V. So in ordinary braking that diode would
carry current all the time and burn.

What the SMBJ58A does do is protect the parts rated 100 V, on the
battery's side of the switch, when a battery is plugged in and the wire
rings.

## The ladder

1. **The brake resistor's switch**, on above 57.4 V, off below 55.4 V.
   It can only take `voltage / resistance`: 14 A for a 4 Ω resistor.
2. **The over-voltage trip**, new on 2026-12-06, at 60.3 V (63.9 V at
   the very most). A spare comparator watches the bus and trips the
   same latch as the overcurrent trip: the bridge stops switching, so
   it stops pumping. It does not discharge the bus.
3. **The surge diode**, from 64.4 V at the earliest. After a trip the
   motor windings still hold energy, which runs into the bus. The
   capacitors take it first; the diode takes what is left.

## What the four cases show

- **A, 30 A with a 4 Ω resistor.** The resistor is too small for 30 A,
  the bus keeps rising, the trip ends it after 0.26 ms, and the
  resistor then brings the bus back down.
- **B, 30 A with no resistor.** The trip ends it after 0.2 ms. The bus
  stays near 62 V: nothing discharges it quickly.
- **C, 10 A with a 4 Ω resistor.** The resistor alone holds the bus.
  The trip is never reached.
- **D, the worst case.** Trip at its highest level, 80 A, the largest
  inductance that still fits. The bus just reaches 80 V.

## What this does not cover

- A motor spinning so fast that its own voltage is above the bus. The
  MOSFETs' diodes then charge the bus whatever the bridge does.
- Motors above about 145 µH per phase. No motor is chosen yet.
- Heat in the brake resistor and in the surge diode.
- The comparators' own delay, about 2 µs.
