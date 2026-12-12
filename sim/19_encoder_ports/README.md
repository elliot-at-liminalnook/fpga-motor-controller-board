# Differential encoder ports on dual Rev A

Both ports now have fixed 120 Ω and 10 nF series termination per pair.
Use [Rev A wiring](../../board/dual/HARNESS.md) and differential A, B
and Z. In the historical comparisons “jumper made” means termination
present and “cut” means omitted. Single-ended examples are comparison
circuits only. The old 4.7 nF and open-jumper figures below are historical.

Run `python3 sim/19_encoder_ports/run.py` for the present network. It
checks static levels, loss of cable, ground shifts, supply faults and
the slow edges from incorrect single-ended drive. Verify connector
orientation, cable noise and timing with the intended sensor.

## Historical study


**What to take away:** the encoder ports read differential and
single-ended encoders correctly, and a differential encoder of 2048
lines is fast enough for all five motors of lesson 16. Two things were
not right as first drawn. With no encoder plugged in and the jumpers as
the factory leaves them, the receiver's inputs were undefined. And a
dead short right at the connector could pull the 5 V rail under the
module's minimum for a few microseconds. Both were changed in
`board/dual/circuit.py` on 2026-12-10, and the old circuit is kept in
the script as two planted cases that must still show their faults.

**Two lines FAIL on the board as drawn (20 PASS, 2 FAIL), since the
claims audit of 2026-12-10** (findings 30 and 32, at the end of this
file): with nothing plugged in, a pair whose two receiver inputs differ
reads undefined; and over temperature the encoder's supply can be 2 mV
under the 4.75 V asked. A circuit change for each is proposed there.

Run it with `python3 run.py`. It takes a few seconds and ends with
exit code 1 until those two are settled.

## The idea

An **encoder** reports the rotor's position with two square waves a
quarter step apart (A and B) and one pulse a turn (Z).

- A **differential** encoder drives two wires for each signal, one up
  while the other goes down. The receiver looks only at the difference,
  so noise that lands on both wires cancels. A 120 Ω resistor across
  the pair (through a solder jumper) stops the edges bouncing. It has a
  4.7 nF capacitor in series: an edge sees the 120 Ω, a steady level
  sees nothing (this is called **AC termination**).
- A **single-ended** encoder drives one wire. A **TTL** output drives
  it both ways. An **open-collector** output only pulls it down, and a
  **pull-up** resistor on the board brings it back. For these the
  jumper is cut, and the other input sits at half the supply.

The receiver (AM26LV32E) reads "high" when the + wire is 0.2 V above
the − wire, "low" when it is 0.2 V below, and promises nothing between.

## There is no RC filter

The task for this lesson asked for the corner frequency of the input
filter. circuit.py draws no capacitor from any encoder wire to ground,
so there is none. (The 4.7 nF sits across the pair in series with the
120 Ω, behind the jumper; with the jumper cut it is out of circuit.)
What limits speed is:

- **differential:** the FPGA's 36 MHz clock (each quarter step must
  last one clock) and the receiver's 6 ns skew: about 6 MHz, by hand;
- **open-collector:** the 4.7 kΩ pull-up against the cable's
  capacitance. With 200 pF (2 m, an allowance) each rising edge is
  0.77 µs late, by hand and simulated. That gives 314 kHz.

For a 2048-line encoder at each motor's no-load speed on 50.4 V:

| motor | rpm | signal | differential | open-collector, 2 m |
|---|---|---|---|---|
| 5065 outrunner | 13 608 | 464 kHz | yes | **no** (1382 lines at most) |
| 6374 outrunner | 8 568 | 292 kHz | yes | yes, just |
| wheel hub motor | 834 | 28 kHz | yes | yes |
| flat robot-joint motor | 5 040 | 172 kHz | yes | yes |
| small servo motor | 6 947 | 237 kHz | yes | yes |

This is a limit to know when the encoder is chosen, not a fault. The
2048 lines are the FPGA's placeholder; no encoder is chosen.

## What else it shows

- **Levels, jumper cut.** TTL low (0.4 V) reads low, TTL high (2.4 V)
  and a 5 V output read high, an absent encoder reads high. All with
  both of the receiver's inputs at their lowest resistance.
- **Nothing plugged in, jumper made or cut:** 1.65 V between the wires,
  0.48 V with both receiver inputs at their lowest resistance. HIGH on
  A, B and Z. Steady, but the FPGA cannot tell it from an encoder
  standing still. **This holds only if the two inputs of a pair
  match**, and the datasheet does not say they do: see finding 30
  below. With the + input at 4 kΩ and the − input at 17 kΩ the pair
  sits at +68 mV; with the − input open, −133 mV. Both are UNDEFINED.
- **An encoder unplugged while it holds a pair low:** the capacitor lets
  go through the bias resistors and the pair reads high 31 µs later, in
  one step.
- **Ground shift.** A differential encoder's ground may move from
  −8.5 V to +3.5 V against the board's with no effect (for the driver
  assumed). Just after an edge 1.5 V is left between the wires; once the
  capacitor has charged, 1.96 V. A single-ended TTL encoder is only surely read right up to
  0.44 V of shift: it needs a short cable and a good ground.
- **Supply limit.** 47.5 kΩ gives 499 to 610 mA, as circuit.py counts.
- **A short at the encoder**, 2 m of cable away: the 5 V rail dips
  about 0.11 V. It holds.
- **A dead short at the connector's pins:** the 5 V rail dips 0.33 V,
  to 4.67 V. The module wants 3.6 V.

## What it found, and what was changed

Each was seen as a failed check first (run of 2026-12-10, before the
change: 14 PASS, 2 FAIL).

1. **Nothing plugged in, jumpers made: the inputs were undefined.** The
   bias resistors put only 28 mV across the plain 120 Ω (15 mV at
   worst). The receiver needs 200 mV. Its "fail-safe" is promised for
   open inputs only, and inputs joined by 120 Ω are not open. A board
   running a motor without an encoder, jumpers untouched, gave the FPGA
   three signals that could be anything. **Changed:** a 4.7 nF capacitor
   in series with each 120 Ω. No steady current runs in the 120 Ω any
   more, so the bias resistors, unchanged, hold the pair 0.48 V apart
   with both receiver inputs at 4 kΩ. (That was called "the worst"
   here; it is not. Unequal inputs are worse: finding 30 below.)
   **Cost:** three 0603 capacitors a port, six in all; no
   current. A slow differential signal is no longer loaded by the 120 Ω
   between edges, which is in its favour. **Not taken:** the stronger
   bias proposed here (330 Ω, 680 Ω over 680 Ω) gives 251 mV, only just
   enough, for 4.5 mA a pair, and an open-collector encoder would have
   to sink 10 mA. A receiver whose fail-safe covers joined wires could
   not be read: its maker's site refuses downloads.
2. **A dead short at the connector's pins.** The supply switch (TPS2553)
   takes 2 µs, typical, to answer a short, and its datasheet gives no
   figure for the current in that time. Read pessimistically, only its
   85 mΩ stood between the 5 V rail and the short: the rail fell 1.5 V,
   to 3.5 V, under the module's 3.6 V. **Changed:** 0.27 Ω (Bourns
   CRL1206, 0.5 W) between each switch's output, with its 10 µF, and
   pin 1 of its connector. The dip is now 0.33 V simulated (0.30 V by
   hand). **Cost:** two 1206 resistors; the encoder's supply is lower by
   18 mV at 50 mA and by 223 mV at the most the limit lets through, with
   the switch's 25 °C figure, which leaves 4.78 V of an exact 5 V. Over
   temperature it is 252 mV and 4.748 V: finding 32 below. 100 mW in the
   resistor during a long short. **Not proven:** that the resistor survives the 2 µs pulse
   (about 14 A, 53 W for 2 µs, 0.1 mJ): its datasheet gives no pulse
   curve.

After the change: 20 PASS, 0 FAIL (22 after the audit's finding 1, below). **The script was changed with the
circuit, and no tolerance was loosened.** Three things to know:

- The levels run is now long enough for the capacitors to settle, and
  the hand sum for a steady level leaves the 120 Ω out (it carries
  nothing). Still within 1 %.
- The ground-shift line compares the settled voltage with a hand sum
  for the settled state, within the same 8 %, and also asks that the
  voltage never falls under the old figure, 1.5 V.
- The dead-short hand sum is new. The port's 10 µF now sits between the
  two resistances and gives its charge first, so the plain one-capacitor
  sum (0.46 V) is a ceiling, not an estimate. The hand figure is the
  exact answer for two capacitors and two resistors, 0.30 V, and the
  simulation must agree within the same 25 % as before and stay under
  the ceiling.

The old pair and the old port are run beside the new ones; those two
lines pass only while the old circuit still fails.

## What this does not cover

- Static discharge. Nothing of it is simulated. By decision
  (`board/decisions.md`, 40 f) the six encoder wires of a port rely on
  the receiver's own rating; the thermistor pin and the 5 V pin have a
  diode pack since 2026-12-10.
- The 0.27 Ω resistor in the 2 µs pulse of a dead short (see above).
- Two wires of one pair shorted together: the receiver's output is then
  undefined, as before.
- Radio noise, the encoder's own rise times, the Z pulse's width.
- A real cable's ringing: the cable is a capacitor here.
- The differential speed limit is by hand only, and printed as a note,
  not a check. The receiver's 32 MHz is a typical figure (RX p6); no
  guaranteed one is given.
- The receiver's inputs as resistors to ground. The real input has an
  internal network (RX p8) whose bias may help the idle pair; the
  datasheet gives no figures that would let it be counted.
- The 5 V regulator's own tolerance in the encoder's supply: the 4.75 V
  line starts from an exact 5 V.
- The encoder itself: none is chosen, so its output levels, the cable
  and the driver are allowances, named in `run.py`.
- Heat in the supply switch during a long short.
- The FPGA is not told when a port is in its limit (the switch's FAULT
  pin is left open).

## Changed on 2026-12-10, after the audit

One case added: a single-ended 0 to 5 V encoder with the end-resistor jumper made. The receiver sees a rising
edge 4.8 µs late and a falling edge 13.8 µs late (hand and simulation agree within 10 %), so it reads when
turned by hand and loses counts at speed. The jumpers are therefore open as the board is delivered, and a line
fails if they are not. The planted dead-short case keeps the 59 µF the rail then had. No tolerance was changed.
**Not covered:** a single-ended encoder on a jumper someone has bridged is still wrong, and nothing detects it.

## Changed on 2026-12-10, after the claims audit (findings 30 to 32, 34)

`board/reviews/claims-2026-12-10.md` found four weak points. Each is now a check that can fail, a note, or a
corrected citation. Two of the new checks FAIL on the board as drawn. They are left failing, and `circuit.py` is
not changed here: that file is someone else's to change.

- **[30] Unequal receiver inputs, nothing plugged in. FAILS.** The datasheet gives each input's resistance as
  4 kΩ at least and 17 kΩ typical (RX p5). It gives no maximum, and nothing about how well A and B match (p8
  draws them differently). Six cases are new: jumper made and cut, each with the inputs at (4k, 17k), (17k, 4k)
  and (4k, open). Hand and simulation agree within 1 %. (17k, 4k) reads +1.55 V, HIGH. (4k, 17k) reads +68 mV
  and (4k, open) −133 mV: both UNDEFINED, the fault the series capacitor was added to remove. Loading both wires
  equally, as before, pulled the − wire down too and hid it.
  **Proposed change:** the + wire's pull-up from 4.7 kΩ to **2.2 kΩ** (R "encoder A/B/Z bias, +", both ports;
  six resistors, same size). The worst case, + at 4 kΩ and − open, becomes 3.3 × 4 / 6.2 − 1.65 = +479 mV:
  the same 0.48 V the lesson used to claim. Tried in a scratch copy with 2.2 kΩ: all 22 lines pass. Costs: an
  open-collector or TTL encoder sinks 1.5 mA, not 0.7 mA; up to 1.5 mA a wire from the 3.3 V rail while a wire
  is held low (9 mA for all six); a 5 V output pushes 0.8 mA back into the 3.3 V rail, not 0.4 mA. In its
  favour: an open-collector edge is late 0.36 µs, not 0.77 µs, so its limit rises from 314 kHz to 648 kHz.
  The − wire's level is unchanged, so the single-ended ground-shift margin (0.44 V) is too.
  The other way out, if the owner prefers it: keep 4.7 kΩ and state that the fail-safe with nothing plugged
  in assumes matched inputs, which the datasheet does not promise.
  **Applied 2026-12-10** (`board/decisions.md`, 42 q): the six + wire pull-ups are 2.2 kΩ. This script now
  passes the six cases; the worst, + at 4 kΩ and − open, reads +479 mV. The open-collector figures above
  (4.7 kΩ, 0.77 µs, 314 kHz) are the old ones until this README's speed section is redone.
- **[31] The differential-speed line** could not fail (it compared a figure made of two constants with 32 MHz)
  and called 32 MHz a guarantee. It is now a note, and says 32 MHz is typical (RX p6, table 6.6). The motors'
  line, which compares each encoder's rate with that limit, is the check.
- **[32] What the 0.27 Ω costs, over temperature. FAILS by 2 mV.** The 95 mΩ used was the switch's most at
  25 °C. From −40 to 125 °C it is 135 mΩ (LIM p6, DBV). Taken at the same 125 °C, the resistor is
  0.27 Ω + 1 % + 200 ppm/°C × 100 °C = 0.278 Ω (CRL p1). At the most the limit lets through, 610 mA, the drop is
  252 mV: 4.748 V from an exact 5 V, against the 4.75 V asked (an allowance: no encoder is chosen). With the
  25 °C figures it is 4.777 V, the figure the lesson used to give as the least.
  **Proposed change:** the series resistor from 0.27 Ω to **0.22 Ω** (CRL1206-FW-R220ELF, the same series; E24,
  inside its 0.10 to 0.91 Ω range, CRL p1). Tried in a scratch copy: 4.779 V over temperature, and the dead
  short at the connector dips the rail 0.38 V, to 4.62 V (0.33 V now), 1.02 V above the module's 3.6 V. The
  short's first 2 µs then carry 16 A, not 14 A, in the resistor, whose pulse rating is still not known. Lesson 17's
  encoder-short step and `board/dual/check.py` read this resistor too and would need rerunning.
  Whichever is chosen, note that the 5 V regulator's own tolerance comes on top (lesson 17 gives the rail
  4.81 V at its lowest): with it no choice of resistor gets the encoder 4.75 V at 610 mA.
  **Not chosen, 2026-12-10** (`board/decisions.md`, 42 s): the owner decides. The 0.27 Ω stays, and
  `circuit.OPEN` carries the numbers and three options (0.22 Ω with 4.75 V as typical only, a higher 5 V
  set point, a lower encoder current limit). The line above now prints OPEN while that entry is there, and
  fails without it; the resistor's watts must still pass.
- **[34]** The module's 3.6 V is cited to Sipeed's specification section 1.4, Working Conditions (it said 1.2,
  Hardware Overview).
