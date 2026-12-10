# Lesson 20: every signal that crosses the module's socket

**What to take away:** every signal between the FPGA module and the
board reads as the right level at the chip it goes to. While the FPGA
is loading its design, the pull-down resistors drawn keep both bridges
off. The converters' serial link has time for each bit, with one thin
spot: 11 ns to spare on the conversion time. Nothing fails.

Run it with `python3 run.py`. It takes about a second.

## The idea

The FPGA is on a bought module that plugs into two 60-pin sockets.
Four questions are asked of what crosses them.

**1. Levels.** Each chip promises its "high" output is at least some
voltage and its "low" at most some voltage. Each receiving chip needs
at least some voltage to read "high" and at most some to read "low".
The sender's promise must be inside the receiver's need. All ten kinds
of link on the board pass. The least to spare is 0.30 V, from the
encoder receivers to the FPGA, and that figure is for a 5 mA load the
FPGA does not put on them.

**2. While the FPGA is loading.** For some hundreds of milliseconds
after power-on, and whenever it is re-programmed, the FPGA drives none
of its pins. Instead each pin is pulled **up** by a weak current source
inside the FPGA. A line that must stay low therefore needs a
**pull-down** resistor small enough that this current cannot lift it
past 0.8 V, the most a logic gate still reads as low.

Gowin's table gives the pull-up as 150 µA at most for the "Medium"
setting and 400 µA for "Strong". Gowin's schematic manual (UG987,
section 3.3.1) says this FPGA uses Medium while loading. circuit.py
takes 400 µA, which is the safe side. Both are run:

| pull-up | line sits at (hand and simulated) | to spare under 0.8 V |
|---|---|---|
| 150 µA, Medium | 0.23 V | 0.57 V |
| 400 µA, Strong | 0.61 V | 0.19 V |

The 1.5 kΩ pull-downs would fail at 528 µA. The simulation takes the
gates at their worst (anything above 0.8 V counts as high) and shows
the gate driver's inputs, its ENABLE pin and the watchdog's output
never rise through a power-on.

A planted case shows the check can fail: with the values of before
2026-12-10 (4.7 kΩ and 10 kΩ) against 400 µA the lines sit at 1.90 V
and 3.27 V and ENABLE goes high.

**3. The converters' serial link.** A bit is 4 FPGA clocks, 9 MHz.
After the converter's own delay (16 ns) and the data wire's edge
(11.9 ns, hand and simulated), 27.7 ns are left for the FPGA's own pin
delays. Writing and chip-select times have ten times what they need.
The thin spot: the converter needs up to 600 ns to convert and the
FPGA waits 611 ns. `GAP = 23` in `ads7038_link.v` would give 39 ns.
That is a change in the FPGA's source, not in the circuit.

**4. The module's supply.** Five contacts carry the 5 V, good for
1.5 A against the 200 mA assumed. Two contacts a bank carry 3.3 V.

## What it found, and what was changed

No check failed (18 PASS, on 2026-12-10 before and after the other three
lessons' changes). One thing it found was a wrong sentence, not a wrong
circuit: a comment in `board/dual/circuit.py` said Gowin does not state
which pull-up strength this FPGA uses while loading. Gowin does: "The
weak pull-up strength of the 25K/60K devices is Medium" (UG987-1.3.3E,
section 3.3.1, the note). Medium is 150 µA at most. **Changed:** the
comment. **Not changed:** the sum still takes 400 µA and the pull-downs
stay 1.5 kΩ, so the margin in the table above is the real one plus
room. No part, no cost.

## What this does not cover

- The FPGA's own pin timing. Gowin's data sheet gives no clock-to-output
  or set-up figure for plain pins; only the place-and-route report can.
- The gate driver's serial link: the FPGA never selects it today.
- The programming pins, READY and DONE.
- The instant the FPGA changes from pulled-up to driven.
- The three encoder inputs on bank 5, whose supply is the module's own
  3.3 V and not the board's.
- The module plugged in turned half a turn.
- The 150 and 400 µA are datasheet figures, not measurements of this
  module.
- Parts 1 and 4 are datasheet sums by hand, with no simulation.

## Changed on 2026-12-10, after the claims audit (findings 33 and 34)

- **[33]** A printed note quoted lesson 17 (4.81 V, 63 mV) and said lesson 19's dead short "may go under" the
  module's 3.6 V. The figures were typed in, so they went stale without any line failing, and the second part
  is now false: lesson 19 shows that short leaves the rail at 4.67 V. The note now names the two lessons that
  check the module's supply and quotes no figure from them.
- **[34]** Three citations pointed at the wrong place; the figures were right. The FPGA's LVCMOS33 levels are
  GW p71-72 (table 3-23, GW5A-25), not p70 (the GW5A-60's table). Its pin capacitance is GW p64 (table 3-16's
  C1 row), not p63 (the GW5A-60's). The module's 3.6 V is Sipeed's specification section 1.4, Working
  Conditions, not 1.2.

Still 18 PASS, 0 FAIL: neither change touches a check.
