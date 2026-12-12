# Lesson 18: the CAN bus and the stop line

**What to take away:** the CAN bus as drawn works, with room, at
1 Mbit/s. The stop line as first drawn had two faults: while the cable's
5 V was between 1.7 V and 2.25 V the isolator's datasheet let the board
read "run" when it should read "stop", and the stop wire's Zener diode
could hold a good "run" signal too low to be read. Both were changed in
`board/dual/circuit.py` on 2026-12-10. Every check now passes (21 PASS),
and the old circuit is kept in the script as a planted case that must
still show its faults.

Run it with `python3 run.py`. It takes about a minute and ends with
exit code 0.

## The idea

**CAN** is a two-wire bus, CANH and CANL. To send a **dominant** bit a
node pulls the wires apart. To send a **recessive** bit it lets go, and
the **end-of-bus resistors** (120 Ω at each end of the cable) pull the
wires back together. If two nodes send at once, dominant wins, and the
node that sent recessive must notice before it reads the bit. That sets
how long the cable may be.

The **isolator** carries signals between the cable's side of the board
("the far side", powered by the cable's own 5 V) and the battery's side
with no electrical connection between them.

The **stop line** is one more wire in the cable. Held high it means
"run". The board must stop if the wire goes low, if it breaks, or if the
cable is pulled out. An isolator output goes HIGH when its input side
loses power. So the stop line is sent across **upside down**: a Schmitt
inverter (a gate with two switching levels, so a slow edge switches it
once) on the far side turns "run" into LOW, and a NOR gate on the
battery side gives `RUN = NOT(STOP_ISO) AND NOT(FAR_LOST)`. `FAR_LOST`
is a second isolator channel whose input is tied low: it reads high only
when the far side has no power. "Run" then needs the isolator to hold
two outputs low, which it does only with power.

## What it shows

Hand figure against simulated figure, with the tolerance, is in each
line the script prints.

- **Bus levels**, with the weakest driver the datasheet allows (4.2 V
  behind 90 Ω, worked out from two datasheet rows): 1.68 V between the
  wires with both end resistors, 2.39 V with one, 4.18 V with none. A
  receiver needs 0.9 V.
- **Letting go.** With both resistors the bus is recessive 32 ns after
  the driver lets go. With one resistor, 35 ns. With none it takes
  12 µs, twelve bit times: a bus with no end resistor does not work,
  and the jumper must be fitted on the last board.
- **Timing at 1 Mbit/s.** One board's loop, from FPGA pin out and back
  to FPGA logic, is 314 ns at the most. That counts the slower edge at
  the FPGA's pin: 1 kΩ into 8 pF falling to 0.8 V takes 11.3 ns, rising
  to 2.0 V 7.5 ns. Two worst-case boards can share 15 m of cable;
  typical ones 35 m.
- **Timing at 2 Mbit/s** (the fast part of a CAN FD frame). 47 ns to
  spare when sending. The FPGA does not send the fast part today.
- **Receiving at 2 Mbit/s,** from another of these boards: 45 ns to
  spare. The datasheet's bit-time rows are for the single recessive bit
  after five dominant ones (CAN p12, Figure 7-4). The sending node's
  driver puts a 500 ns bit on the bus as 450 to 525 ns, tBIT(BUS); this
  board's driver chip may then add −50 to +20 ns, ΔtREC (both CAN p9).
  Each isolator may move an edge 5.9 ns, and the pin's RC −3.4 to
  +9.1 ns. The receiver keeps time from the recessive-to-dominant edges
  only, so all of that moves the start of the recessive bit. A short one
  (385 ns) starts late, and is still read with 218 ns to spare. A long
  one (566 ns) starts early and cuts the dominant bit before it: that
  leaves 45 ns before its sample point, the figure that counts.
  (Until 2026-12-10 this line used tBIT(RXD), 410 ns, which is one
  chip's own loop-back, and printed 15 ns.)
- **Stop line, steady.** Only "far side powered and wire high" runs,
  with RUN read at the may-run AND gate's levels (2.0 V and 0.8 V).
- **Stop line, wire driven low:** RUN is under 0.8 V 0.081 µs later
  (0.081 µs by hand). The NOR output crosses halfway at 0.074 µs.
- **Stop line, cable pulled out:** RUN is under 0.8 V 0.102 µs later
  (0.101 µs by hand), and stays low at every corner of the isolator's
  undetermined band.
- **Cable's 5 V rising slowly, stop wire low:** RUN is never high.
- **Cable's 5 V wire broken, stop wire still held high:** the stop wire
  cannot keep the far side alive (1.17 V by hand with nominal resistors; 1.19 V at most with each 1 % the wrong way, as `board/dual/check.py` works it). RUN goes low
  within 21.4 ms by hand, 16.7 ms simulated, if the far side's chips draw
  nothing; about 2 ms if they draw their typical current. Until then
  the board runs on the stop wire's word alone.
- **24 V on the stop wire by mistake:** the far side's rail stays under
  the 6 V its chips survive and the inverter's input under its 6.5 V,
  with the cable's 5 V present or absent. With it absent, the far side
  is powered from the stop wire and the board reads "run": the mistake
  is survived, not detected.

## Dual Rev A stop cable

Use [the Rev A pinout](../../board/dual/HARNESS.md). A 24 kΩ return
at the inverter now acts even if the 10 kΩ series part opens. A full
5 V command puts 5 × 24 / 34 = 3.53 V at the inverter with ideal
resistors. With the wire open the return is 20 kΩ in parallel with
24 kΩ. The above timing estimates use both paths. Wiring capacitance,
noise and inverter delay spread still need measurement.

## What it found, and what was changed

Each was seen as a failed check first (run of 2026-12-10, before the
change: 13 PASS, 3 FAIL).

1. **The isolator's undetermined band, cable pulled out.** Between 1.7 V
   and 2.25 V of supply the datasheet calls the isolator's outputs
   "undetermined". The circuit then was `RUN = RUN_ISO AND FAR_OK`. If
   the stop-line channel gave its default (HIGH, "run") from 2.25 V
   while the "far side lost" channel still worked down to 1.7 V, both
   said "run": RUN went low at once, then read "run" again for 0.82 ms
   as the far side's capacitors ran down.
2. **The same band, the cable's 5 V rising slowly with the stop wire
   low:** RUN read "run" for 2.2 ms of a 20 ms rise.

   **Changed for both:** the stop line crosses upside down, as "The
   idea" describes. The inverter that was on the battery side
   (SN74LVC1G14) moved to the far side, on the cable's 5 V; the AND gate
   became a NOR gate (SN74LVC1G02) in the same package. **Cost:** no
   part more, no board area. The inverter's 10 µA comes from the
   cable's 5 V now.
3. **The stop wire's Zener diode.** The BZX84C5V1 could be as low as
   4.2 V at 1 mA, and through 4.7 kΩ it got under 0.3 mA, where its
   datasheet promises nothing: about 3.85 V on the wire, against the
   3.85 V the isolator needed. **Changed:** the Zener is gone. A diode
   (onsemi BAS16L) from the stop wire up to the far side's 5 V takes
   over its job, with the series resistor raised from 4.7 kΩ to 10 kΩ
   and a 2.7 kΩ **bleed resistor** from the far side's 5 V to its
   ground. The bleed resistor takes more current than a 24 V wrong plug
   can bring through 10 kΩ, so the rail cannot be lifted; and it is why
   a broken 5 V wire cannot be covered up by the stop wire. **Cost:** one
   resistor more (0603), and 1.9 mA from the cable's 5 V all the time.
   The proposal here had been a Schottky diode with the 4.7 kΩ kept; a
   silicon diode was taken because its leakage when hot is given in its
   datasheet and is small (30 µA at most), and 10 kΩ because with 4.7 kΩ
   the bleed resistor would have had to take 4 mA.

After the change: 21 PASS, 0 FAIL. **The script was changed with the
circuit, and no tolerance was loosened:** it now models the far-side
inverter, the NOR gate, the diode and the bleed resistor, with the same
10 % and 15 % on the two timing lines and the same "10 % above" on the
high level. The circuit as it was is run through the same eight corner
cases, and the Zener through the same comparison; those two lines pass
only while the old circuit still fails. Three cases are new: the slow
rise with the stop wire high (it must still run), the broken 5 V wire,
and the 24 V wrong plug.

## What this does not cover

- Radio noise, and ground shifts between boards.
- More than two nodes, stubs, and cables other than 5 m of 120 Ω at
  5 ns a metre (an allowance).
- The oscillators' tolerance: the bit-time sums assume exact clocks.
- A bus fault such as a shorted wire.
- The chips' internal delays are taken from their datasheets, not
  simulated.
- How the far side's chips draw current as their supply falls. A
  resistor is assumed, or nothing at all where that is the worse case.
- An isolator output that goes LOW by itself in the undetermined band
  while its input is high. Each channel is modelled as either following
  its input or giving its default (HIGH). "Undetermined" read to the
  letter would allow anything; no circuit outside the chip can answer
  that, and the FPGA's own time-out on CAN is the second line.
- A stop wire driven from 3.3 V logic: the inverter runs on the cable's
  5 V and wants up to 3.33 V to read high. The other end must drive the
  wire to the cable's 5 V.
- More than 24 V on the stop wire.
- The diode's leakage, and the tracks' capacitance on the stop wire, are
  in the hand sums only.
- RUN's 30 pF model includes the AND gate's 4 pF typical (SN74LVC1G08
  p6) and 26 pF allowed for wiring. A 100 Ω series resistor feeds RUN
  with a 10 kΩ pull-down. Measure the complete path to bridge shutdown
  under load. This test ends at RUN.
- Power good now goes through [separate rail supervision](../../board/dual/RAILS.md).
- The pin RC's single switching level: the FPGA switches somewhere
  between 0.8 V and 2.0 V, and each 2 Mbit/s case takes the level that
  is worse for it.
- A partner with another driver chip: its tBIT(BUS) is its own.
- What happens at the other end of the cable.

## Historical results for the superseded 2026-12-10 circuit

The NOR gate's output is now the net `RUN_NOR`, and reaches `RUN` through 10 kΩ so that the 3.3 V regulator's
power-good pin can hold `RUN` low.

The second audit (`board/reviews/claims-2026-12-10.md`, findings 27, 28 and 34) changed the lesson:

- **[28]** The model now has the 10 kΩ (read from `circuit.py`) and RUN's 9 pF, and the stop-line lines measure
  `RUN` itself against the AND gate's 0.8 V and 2.0 V. Before, they measured the NOR gate's output and called it
  RUN. The hand figures gain 10 kΩ × 9 pF × ln(3.3 / 0.8) = 128 ns; the tolerances are unchanged (10 % and 15 %).
  Simulated figures sit 5 % and 4 % above the hand ones: the hand sum takes each gate's output as a step, the model
  as a small RC, and two RCs in a row are a little slower than their sum. The script stops if RUN ever carries a
  part other than the gate, the regulator and the resistor. Planted in a scratch copy (the 10 kΩ taken out of the
  netlist): both timing lines FAIL, at 116 ns against 229 ns and 191 ns against 305 ns. The old-circuit planted
  line still reads its RUN at 1.65 V: at 0.8 V the old model's start-up state shows a 5 ns blip at t = 0.
- **[27]** The 2 Mbit/s receive margin, described above: 45 ns, not 15 ns. The pin's RC is worked for both edges,
  which makes the loop 314 ns, not 310, and the sending margin 47 ns, not 51. Planted in a scratch copy (the fast
  sample point moved from 13 to 15 of 18 clocks): the 2 Mbit/s line FAILS, −10 ns to spare.
- **[34]** The FPGA's input capacitance is cited to GW p64 (the GW5A-25's table 3-16), its levels to p71-72
  (table 3-23). Both had pointed at the GW5A-60's tables; the figures are the same.
