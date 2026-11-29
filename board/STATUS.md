# Prototype channel: what is built

The live tracker for the prototype channel. "Checked by" names what
would fail if the feature were wrong. The decisions behind the list are
in [features.md](features.md); choices made without asking are in
[decisions.md](decisions.md); the channel itself is described in
[channel/README.md](channel/README.md).

Updated 2026-11-28: the channel has its own FPGA, on the battery side, with CAN FD across one isolator.

## Where it stands

| | |
|---|---|
| Parts | 181, all placed, all on one side (120 before the FPGA block) |
| Checks | 95 lines, all pass; every one shown able to fail by a planted fault (`channel/planted.py`) |
| Nets | 123 |
| Board | 164 by 65 mm, four layers (154 by 65 until the FPGA block; 154 by 50 until the D2PAKs) |
| Schematic check (ERC) | no errors |
| Schematic against `circuit.py` | 595 pins, all as described |
| Board check (DRC) | no errors |
| Connections not routed | 0 |
| Schematic against board | no differences |
| JLCPCB, PCBWay, MacroFab | within every limit read, for all three |
| Decoupling capacitors too far from their pin | 7 of 41, all in the FPGA block (0 of 23 before it) |
| Battery-voltage copper within 0.6 mm of a logic signal | 0 places |
| Signal track over 2 mm with no plane under it | 2 stretches, the longest 2.24 mm (none before the 0.6 mm rule) |
| Heat vias joined to the back copper | 90 of 90 under each MOSFET (a D2PAK's tab) |
| Time to rebuild and check | about 6 minutes to place and route, 2 to check; the full `make check` longer |

The reference board (`sim/baseline_vesc6`) shares the router with this
one. Rebuilt from its original at 21:59 on 2026-11-25 with the router as
it now stands, it came out byte for byte the same as the copy in the
project. That is not part of `make check`: it was run by hand.

**Nothing here has been built.** "No errors" means the files are
consistent and keep their clearances. It does not mean the board works.

## Changed on 2026-11-28: an FPGA on the battery side of each channel

The owner's choice ([decisions.md](decisions.md), 30). It is now on the
schematic and on the board, placed and routed. The 20-pin header and the
three isolators are gone: one isolator carries CAN and a stop line.
**Reached: schematic and board. Not built, and the FPGA's code is a
trial, not the product.**

- **What is on the board:** the FPGA (Lattice iCE40UP5K), its 1.2 V
  regulator, a switch that brings its supplies up in Lattice's order, a
  12 MHz oscillator, a flash memory so the channel starts by itself, a
  watchdog (a timer the FPGA must keep feeding, or the bridge is turned
  off), an enable chain in plain logic chips, one isolator, a CAN driver
  chip, two CAN connectors, three status lights, an expansion header.
- **Who decided what:** the owner chose the FPGA, the safe stop, two
  converters sampling at once, CAN only, six bulk capacitors and the
  0.6 mm spacing. Every other choice in the block is Claude's and is
  listed for the owner in decisions.md, 31 (rows a to v).
- **What stops the bridge, without the FPGA's help**
  (`channel/failsafe.py`, 21 lines): the FPGA not loaded; the FPGA hung
  (the watchdog, about 1 ms); the stop line low or its cable missing;
  the logic side dead (after 13 to 18 ms, to let the FPGA ramp the
  current down first).
- **The 0.6 mm rule is in** (decisions.md, 16a): KiCad's rule check
  knows it, and there are no places closer.
- **Six bulk capacitors are in** (decisions.md, 23): 2.30 A of ripple
  each at 30 A against 2.98 A allowed, 23 % in hand (7 % with five).
- **Every new chip's footprint is drawn from its maker's drawing**
  ([channel/landpatterns.md](channel/landpatterns.md)). Lattice and
  Winbond give no land pattern for their packages: those two are worked
  out from the package outline.
- **What it cost:**
  - **the board is 10 mm longer** (164 by 65 mm);
  - **seven supply pins are further from their capacitor than the
    limit** (4 mm): four on the FPGA, at 5 to 7 mm; two on the supply
    switch; one on the watchdog. One-sided assembly leaves no nearer
    place round the FPGA;
  - **seven more parts have no name printed** beside them (nine in all);
  - the phase islands on the back are 0.2 to 0.3 mm narrower, and one
    via fewer out of each shunt is joined (the 0.6 mm rule);
  - the programming header is at battery potential: an isolated
    programmer is needed.
- **Not verified:** see the end of decisions.md, 31. Chiefly: how fast
  the 1.2 V rail rises, the watchdog's output at power-up, the
  oscillator's pad 1, and the two footprints with no maker's pattern.
- **Not designed:** encoders, limit switch, holding brake (eight spare
  FPGA pins go to the expansion header); protection on the CAN
  connector; the 75 V ceiling's resistor circuit (questions.md, 3).
- **The FPGA's code** is in [../fpga/](../fpga/README.md): a trial
  design that fits (64 % of the chip with CAN FD, at 36 MHz), simulated
  against a motor model. Its pins have not yet been matched to the
  board's. Its checks are **not in `make check`,** by the owner's
  decision of 2026-11-28 (about seven minutes): run
  `fpga/trial/check.py` and `fpga/can/check.py` by hand.

## Changed on 2026-11-27: the MOSFETs are D2PAKs

The owner chose it ([decisions.md](decisions.md), 29), to make 60 A
last longer. TI's CSD19536KTT replaces the CSD19532Q5B in all six
places, on our own footprint drawn from TI's package drawing.

- **60 A no longer runs out of time.** With the frame at 50 °C the
  silicon settles at 67 °C with the motor turning, 76 °C held still,
  and 102 °C if one MOSFET takes it all, under the 125 °C limit in every
  case (`channel/thermal.py`, [lesson 06](../sim/06_heat_path/README.md)).
  Before: about 1.3 s turning, a third of a second or less held still.
  A frame at 100 °C, or half the assumed via plating, would push the
  worst case past 125 °C again (lesson 06's sensitivity table).
- **What it cost:**
  - **the board is 15 mm taller** (154 × 65 mm, 30 % more area);
  - **the power stage is upside down:** battery supply along the bottom,
    motor pads along the top, so each gate pin faces the gate driver;
  - **the gate driver runs hotter:** about 117 °C at 20 kHz by TI's own
    method, against 96 °C before, with its thermal warning from 130 °C
    (`channel/gatedrive.py`). About 27 kHz is the ceiling on those
    assumptions;
  - **switching edges are about twice as slow** at the same gate current,
    so switching losses double (still a third of the conduction losses
    at 60 A).

## Changed on 2026-11-27: current measured in the motor wire

The owner decided it ([decisions.md](decisions.md), 25). Each shunt now
sits between its phase node and the motor wire, read by its own TI
INA240A1. [Lesson 11](../sim/11_inline_current_sensing/README.md) works
out the numbers, and its checks pass.

- **The top 30 % of the speed range can now be measured.** That was the
  second item in "Found and not fixed" below. Every phase can be read at
  every duty cycle, but only if the firmware reads each phase at
  whichever centre of the PWM period is further from its own last
  switching edge (`channel/firmware-notes.md`). Read only at the middle,
  the limit comes back at about 75 % duty.
- **Also settled:** the low-side gate current no longer returns along a
  sense track. The driver's SPx pins go to ground, as its datasheet asks
  when its amplifiers are unused.
- **What it cost on the board:**
  - six more parts;
  - the back copper beside the low-side ground vias is 4.1, 4.1 and
    4.0 mm at its narrowest, against 4.8, 4.6 and 3.8, though half as
    long;
  - one bulk capacitor is 0.4 mm further from a MOSFET.
- **The signal tracks are now laid by the negotiating router**
  (`tools/router`, decisions.md entry 27), the same day. With the old
  router this change had needed hand-laid lanes, two parts moved and two
  converter inputs swapped; the new one needs none of that. It also left
  every ground via under the low-side MOSFETs joined (20 of 20 in each
  column), and KiCad's one "copper sliver" warning went away.
- **New thinnest margin:** the amplifier's inputs are rated to 80 V
  working, against the 75 V braking ceiling.
- **Owner's other choice the same day,** not designed yet: one serial
  link per channel to a small logic chip that makes the PWM (decisions.md, 26).

## Found and fixed on 2026-11-25

- **The heat vias did not touch their copper.** KiCad's fill left a
  0.5 mm moat round every via under every MOSFET, on the back and on the
  supply layer. The heat path in the write-up did not exist on the
  board, and the motor's current had only a thin track to reach the
  back. The check only counted vias, so it passed. Fixed by rebuilding
  the board's connection data before filling. `check.py` now measures
  that copper of the via's own net touches each via, and that check was
  shown to fail on the old board. KiCad's 150 "via not connected"
  warnings were this, and had been explained away. They are gone.
- **Each shunt's ground pad had one small via to the ground layer** for
  all of a phase's current. It now has twenty. What they and the copper
  round them can carry is being calculated; see below.
- **Decoupling capacitors too far from their pins:** was 11 of 17, now
  0. The gate driver's reference capacitor sits 1.7 mm from its pin.
- **Signal track with no plane under it:** was 13 stretches over 2 mm,
  now 0. The inner planes kept KiCad's default 0.5 mm back from every
  via and pin, so the holes round the header's pins merged into a slot.
  They now keep 0.2 mm (decisions.md, 18).
- **The two inputs from connectors (force, motor temperature) reached
  the converter with no protection.** Each now has 1 kΩ in series.

- **With the FPGA unplugged, all three chips on the SPI bus were
  selected at once,** and their outputs would have fought. The isolators'
  outputs rest low, which is right for the motor signals and wrong for
  chip selects. The three chip selects now share one isolator of the
  kind that rests high (decisions.md, 19), and `failsafe.py` works out
  every control line's resting level from `circuit.py`.

- **Two footprints did not match their parts.** The MOSFETs' small pads
  were another maker's and too small; the gate driver's centre pad was
  the wrong size and in the wrong place. Both are now the project's own,
  generated from TI's drawings, and `check.py` compares them with TI's
  numbers.
- **The 3.3 V regulator had two wrong values** (decisions.md, 21), found
  by [lesson 07](../sim/07_buck_regulator/README.md).
- **The motor's current squeezed through 2.4 mm of copper** beside each
  shunt. Now 3.8 to 4.8 mm, and `powerpaths.py` measures every link of
  the high-current loop on the built board (decisions.md, 22).
- **The isolation-gap check could not see a track laid right across the
  gap** (it tested track ends only). Found by planting that fault. Fixed.
- **Every check now has a planted fault** that shows it can fail:
  `channel/planted.py`. It is being extended to the checks added since.

- **Each bus capacitor's ground pad had one via.** Now four.
- **Six checks could pass while the board was wrong** (an independent
  review found them; [reviews/checks-and-layout-review.md](reviews/checks-and-layout-review.md)).
  Tightened: a crashed KiCad run no longer leaves the previous report to
  be read; stale or missing copper fill is detected; the heat vias are
  tested in 16 directions on the back, the front and the supply layer;
  the isolation gap is measured as copper area, with no net allowed on
  both sides; the smallest hole now includes holes in pads (0.20 mm,
  not 0.30).

- **Current measurement was not a true four-wire connection,** and no
  shunt part was chosen. The amplifier's negative input joined the
  ground plane 18 to 47 mm from the shunts. The shunts are now a real
  part (Bourns CSS2H-2512R-L500F, footprint from its datasheet) with two
  thin sense fingers at the pads' inner edges on nets of their own, so
  a sense track can touch the power copper nowhere else (decisions.md,
  24). Both points left open here were settled on 2026-11-27: each
  pair is now laid side by side by hand to its amplifier, and the
  driver's sense pin no longer carries the low-side gate's return
  current.

## Found and not fixed

Listed worst first. Sources: the reviews in [reviews/](reviews/), and
lessons 07 to 09.

- **Fixed on 2026-11-27 by the D2PAKs (decisions.md, 29):** 60 A lasted
  about 1.3 seconds with the motor turning, and a third of a second or
  less held still. It now settles under 125 °C in every case, on the
  same assumed figures (see the section at the top).
- **Four channels need more FPGA pins than the Tang Primer 25K has**
  (108 against 75, by Sipeed's page).
  [appendage/architecture.md](appendage/architecture.md) is a first
  proposal for the board that carries the channels, with options.
  On 2026-11-27 the owner chose a serial link per channel
  (decisions.md, 26). It is not designed yet.
- **Far too little bulk capacitance.** Two electrolytic capacitors
  would each carry about 3.3 A of ripple against a rating near 0.45 A.
  [Lesson 09](../sim/09_bus_capacitors/README.md) proposes six hybrid
  capacitors beside the half-bridges. Five are now on the board, which
  is all that fit without growing it, and four of them are not beside
  a half-bridge (12 to 30 mm away): [decisions.md](decisions.md) entry
  23, `check.py` section 4b. Their 80 V rating against the 75 V braking
  ceiling is still the owner's call, and the footprint is unverified.
- **The driver's shunt overcurrent trip cannot work with a 0.5 mΩ
  shunt:** its lowest setting is 500 A.
  [Lesson 08](../sim/08_dead_time_and_overcurrent/README.md). The
  driver's other trip (voltage across a MOSFET) catches short circuits
  only. The 60 A limit has to be built in the FPGA.
- **The driver's power-on settings are wrong for these MOSFETs.**
  Firmware must write the registers in lesson 08 before enabling.
- **Eight of the gate driver's nine capacitors are 9 to 17 mm of copper
  from their pins;** the limit used elsewhere is 4 mm. The check now
  measures them (`drivercaps.py`) and records the eight. Moving them was
  tried four ways and each broke the routing: the pins' fan of tracks
  has to be redesigned round the capacitors.
- **Battery-voltage copper runs 0.2 mm from 3.3 V signals.** Whether
  that is enough at 50 V has not been checked against a standard.
- **High-side gate tracks are 32 to 48 mm long** and run up to 19 mm
  from their return tracks.
- **The gate driver, not the MOSFETs, sets the highest battery
  voltage:** 75 V recommended, 80 V absolute.
- **Parts that cannot be ordered yet:** see the problem list at the top
  of [bom.md](bom.md). Stock was not read for any part.
- **The heat calculation leaves out the solder mask** over the back
  islands, and uses an on-resistance factor read at 125 °C for a case
  that reaches 147 °C.
- **The MOSFETs' solder paste sits over the 90 heat vias under each
  tab.** Solder may run into the holes unless they are filled and capped
  (decisions.md, 28, awaits the owner).
- **One or two ground vias at each shunt** lose their front copper to a
  passing track. Recorded in `powerpaths.py`.
- **Nine part names are not printed** for want of room (recorded in
  `check.py`). KiCad now gives no warnings of any kind, and a new one
  fails the check. The 19 "dangling track" warnings were real: four
  were stubs leading nowhere.
- **MacroFab's hole spacing is met exactly, with no margin.**
- **PCBWay's copper-ring limit is also met exactly** (0.15 mm round the
  gate driver's pad holes).
- **The isolators' pads are 7.25 mm apart,** under the package's own
  8 mm. The 3 mm gap in the board's copper is smaller still and is what
  sets the isolation today. What 50 V needs has not been read.
- **KiCad's Python module sometimes crashes as a script ends,** after
  items were removed from a board. Seen twice: once in eight builds
  while the faster loop was measured, and every time when a planted
  fault deleted 25 vias (the board was already saved). The planting
  step now exits without the tidy-up that crashes. `layout.py` does
  not, so a build can still die this way; `check.py` would then refuse
  a missing or stale report rather than pass on it.

## Features

| Feature | Schematic | Board | Checked by | Notes |
|---|---|---|---|---|
| Three half-bridges, 100 V MOSFETs | yes | yes | ERC, round trip | |
| Gate driver with built-in protection | yes | yes | ERC, round trip, datasheet log | DRV8353RS |
| Current sensing, three phases | yes | yes | ERC, round trip | In the motor wire, an INA240 per phase (decisions.md, 25) |
| Phase voltage sensing, three phases | yes | yes | ERC, round trip | |
| Bus voltage sensing | yes | yes | ERC, round trip | |
| Switchable current filter | yes | yes | ERC, round trip | Same values as the reference board |
| Switchable phase voltage filter | yes | yes | ERC, round trip | |
| Converters the FPGA reads over SPI | yes | yes | ERC, round trip | Two ADS7038 |
| Isolation between FPGA and power side | yes | yes | ERC, round trip | Two ISO776xF and one ISO7761 (decision 19) |
| Every switch off while the FPGA is absent | yes | yes | ERC, round trip, `failsafe.py` | Isolator defaults plus pull-downs |
| No chip selected while the FPGA is absent | yes | yes | ERC, round trip, `failsafe.py` | Chip selects on the isolator that rests HIGH: decision 19. Not simulated, not built |
| Stop signal the driver obeys by itself | yes | yes | datasheet log | ENABLE low: all MOSFETs off |
| Overcurrent trip without the FPGA | yes | yes | datasheet log | Threshold is set over SPI: firmware must set it |
| 3.3 V supply on the power side | yes | yes | hand calculation | Not simulated |
| Board temperature beside the MOSFETs | yes | yes | ERC, round trip | |
| Motor temperature input | yes | yes | ERC, round trip | |
| Force sensor input | yes | yes | ERC, round trip | A 0 to 3.3 V input through 1 kΩ. No amplifier. |
| Encoder inputs (motor and joint) | no | no | | Board-level, FPGA side |
| Limit switch input | no | no | | FPGA side |
| Holding brake output | no | no | | |
| Brake resistor | no | no | | Board-level. Lesson 04 |
| Fuse, reverse polarity | no | no | | Board-level |
| CAN, FPGA socket, identity chip, power switch | no | no | | Board-level |
