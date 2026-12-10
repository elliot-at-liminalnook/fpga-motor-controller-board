# Lesson 18: the CAN bus and the stop line

**What to take away:** the CAN bus as drawn works, with room, at
1 Mbit/s. The stop line as first drawn had two faults: while the cable's
5 V was between 1.7 V and 2.25 V the isolator's datasheet let the board
read "run" when it should read "stop", and the stop wire's Zener diode
could hold a good "run" signal too low to be read. Both were changed in
`board/dual/circuit.py` on 2026-12-10. Every check now passes (21 PASS),
and the old circuit is kept in the script as a planted case that must
still show its faults.

Run it with `python3 run.py`. It takes about fifteen seconds and ends with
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
  to FPGA logic, is 310 ns at the most. Two worst-case boards can share
  16 m of cable; typical ones 35 m.
- **Timing at 2 Mbit/s** (the fast part of a CAN FD frame). 51 ns to
  spare when sending, 15 ns when receiving. Both are thin. The FPGA
  does not send the fast part today.
- **Stop line, steady.** Only "far side powered and wire high" runs.
- **Stop line, wire driven low:** RUN is low 0.11 µs later.
- **Stop line, cable pulled out:** RUN is low 0.19 µs later, and stays
  low at every corner of the isolator's undetermined band.
- **Cable's 5 V rising slowly, stop wire low:** RUN is never high.
- **Cable's 5 V wire broken, stop wire still held high:** the stop wire
  cannot keep the far side alive (1.17 V at most, by hand). RUN goes low
  within 21 ms by hand, 19 ms simulated, if the far side's chips draw
  nothing; about 2 ms if they draw their typical current. Until then
  the board runs on the stop wire's word alone.
- **24 V on the stop wire by mistake:** the far side's rail stays under
  the 6 V its chips survive and the inverter's input under its 6.5 V,
  with the cable's 5 V present or absent. With it absent, the far side
  is powered from the stop wire and the board reads "run": the mistake
  is survived, not detected.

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
- What happens at the other end of the cable.
