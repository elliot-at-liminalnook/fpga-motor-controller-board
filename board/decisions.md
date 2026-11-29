# Decisions made without asking

The owner asked for a prototype channel built without stopping for
questions, with each question written down: what was chosen, what else
was possible, and why. This is that record. Every one of these is open
to being changed.

Written on 2026-11-25. "Read" means read from the maker's datasheet on
that day: see [datasheet-log.md](datasheet-log.md).

## 1. Which MOSFET?

- **Replaced on 2026-11-27 by the owner's choice of the CSD19536KTT: see entry 29.** What follows is the first choice.
- **Chosen:** TI CSD19532Q5B. 100 V, 4.0 mΩ typical, 5 by 6 mm package.
- **Also possible:** TI CSD19502Q5B (80 V, 3.4 mΩ, same package and
  footprint); TI CSD19536KTT (100 V, about 2 mΩ, a much larger package).
- **Why:** the full battery is 50.4 V. An 80 V part would do (63% of its
  rating). The 100 V part gives more room for switching spikes on a first
  board that has never been measured, for 0.6 mΩ more resistance. The two
  share a footprint, so swapping later costs nothing. The large package
  was passed over because six of them make the channel much bigger.

## 2. Which gate driver?

- **Chosen:** TI DRV8353RS. One chip holds the three-phase gate driver,
  three current-sense amplifiers and a small voltage regulator.
- **Also possible:** three separate half-bridge drivers plus three
  separate amplifiers plus a separate regulator; or the DRV8353S (no
  regulator) with a separate one.
- **Why:** fewest parts for a first channel, and its protections work
  without the FPGA: it watches the voltage across each MOSFET and shuts
  everything off on overcurrent, and its ENABLE pin low turns every
  gate off. It is rated to 100 V on the drain sense pin.

## 3. Where is the current measured?

**Replaced on 2026-11-27 by entry 25, the owner's decision: in the motor
wire.** What follows is the first choice, kept for the record.

- **Chosen:** in the low side of each half-bridge, with a 0.5 mΩ shunt
  and the driver's built-in amplifiers.
- **Also possible:** in line with each motor wire, with a dedicated
  amplifier such as TI's INA240 (its datasheet was fetched but not used).
- **Why:** speed of getting a channel working. In-line sensing is the
  better measurement: it is valid all the time, not only while the low
  switch is on. This is the first thing to revisit, and it matters for
  the board measuring the motor by itself.

## 4. How does the FPGA read the measurements?

- **Chosen:** two TI ADS7038 converters on the power side (8 inputs
  each, 12 bits), read over the isolated serial bus (SPI).
- **Also possible:** converters that sample all three currents at the
  same instant; or analog isolation with converters on the FPGA side.
- **Why:** small, simple, and one serial bus carries everything across
  the barrier. It samples one input after another, not all at once,
  which is a known compromise for a first version.
- **Changed by the owner on 2026-11-28, not on the board yet:** the two
  converters sample together. Phase A goes to one and phase B to the
  other, sharing a chip select, so both are taken at the same instant;
  C is worked out as −(A + B) and also read one frame later as a
  cross-check. Why: read in turn, the three currents were up to about
  4 A apart at speed (`fpga/looptime.py`, a hand estimate). Cost: one
  current moves to the second converter on the schematic, and each
  converter needs its own data-out wire to the FPGA. It is in the trial
  FPGA design (`fpga/trial`); the schematic changes when the FPGA is
  drawn in (fpga-plan.md, step 6).

## 5. How is the barrier crossed?

- **Chosen:** three TI ISO776x digital isolators, the "F" versions,
  whose outputs go LOW when the FPGA side has no power. (Changed on
  2026-11-25 for the three chip selects only: see decision 19.)
- **Also possible:** the plain versions (outputs go HIGH), other makers'
  parts, optocouplers.
- **Why:** "FPGA missing" must mean "every switch off". The symbols and
  footprints are in KiCad's own library.

## 6. Six switch commands or three?

- **Chosen:** six, one per MOSFET.
- **Also possible:** three, with the driver making the opposite signal.
- **Why:** the FPGA keeps full control of timing. The driver still
  refuses to turn on both switches of a pair. Cost: three more isolator
  channels and three more FPGA pins per channel.

## 7. Where does 3.3 V on the power side come from?

- **Chosen:** the regulator inside the DRV8353RS, set to 3.31 V at about
  100 kHz.
- **Also possible:** a separate regulator chip (TI LM5164 was fetched);
  a 12 V rail first, then 3.3 V.
- **Why:** no extra chip. The values are worked out by hand from the
  datasheet's formulas and have not been simulated or built.
- **Corrected 2026-11-25:** [lesson 07](../sim/07_buck_regulator/README.md)
  has since simulated it. "About 100 kHz" holds only at heavy load: at
  this board's 15 mA the regulator runs at about 37 kHz, and the
  frequency follows the load. Two values were changed as a result
  (entry 21). Still not built.

## 8. Filter and divider values

- **Chosen:** the reference board's filter values (1 kΩ, 1 nF, plus
  15 nF switched; 100 nF switched on the phase voltage). Dividers of
  56 kΩ over 3.3 kΩ, so 59.3 V reads as full scale.
- **Why:** already simulated and understood. The divider is rescaled
  from the reference board's for our higher voltage.

## 9. Which makers?

- **Chosen:** every chip and the MOSFETs are from Texas Instruments.
- **Why:** TI serves its datasheets to a plain download, so every figure
  could be read and cited today. Other makers' sites refused earlier in
  this project. TI is a US company with wide distribution. Stock was not
  checked: see "Not done".

## 10. Passive parts and connectors

- **Chosen:** described by value, voltage rating and size only. No maker
  or part number.
- **Why:** time. The owner asked for all components to be chosen. This
  is the part of that request not yet met.

## 11. What is left out of the prototype channel?

Board-level things, shared by all channels, are not in it: the fuse,
reverse-polarity protection, brake resistor, CAN, the FPGA socket, the
identity chip, the power switch. Per-channel things not in it yet: the
two encoder connectors, the limit switch, the holding brake output.

- **Why:** the channel is the part that gets copied, and the part with
  the heat and the fast switching. Those were worth doing first.

## 12. How is the schematic drawn?

- **Chosen:** generated by a script from a plain list of parts and nets.
  Every pin gets a short wire and a name label.
- **Also possible:** drawing it by hand in KiCad; editing a copy of the
  reference board's schematic.
- **Why:** it can be rebuilt, compared and checked by script, and it was
  quick. It is not pleasant to read. KiCad opens it and checks it.

## 13. How is the board laid out?

- **Chosen:** by script. A floor plan written as coordinates, power
  copper drawn as areas, and a grid router for everything else.
- **Also possible:** by hand in KiCad's editor; an existing open-source
  autorouter (Freerouting, which is not in Ubuntu's archive).
- **Why:** it can be rerun in minutes after any change to the circuit,
  and every choice is a line someone can read. The owner asked for
  quick passes that get to the end, then iteration.

## 14. Which layer does what?

- **Chosen:** front for parts and tracks; inner 1 all ground; inner 2
  all supply (battery under the power stage and the gate driver's supply
  pins, 3.3 V elsewhere); back for ground, crossing tracks and the heat
  islands.
- **Also possible:** signals on an inner layer, as the reference board
  ended up with after change 01.
- **Why:** two unbroken planes under every track was the lesson of the
  layout checks on the reference board. Nothing is routed on the inner
  layers at all.

## 15. How does a MOSFET's heat reach the frame?

- **Chosen:** 25 plated holes under each drain pad, to a copper island
  on the back, through an insulating pad to the frame.
- **Also possible:** MOSFETs that cool through their top; a metal-core
  board; MOSFETs on the back, against the frame directly.
- **Why:** it keeps every part on one side, as decided, and uses an
  ordinary four-layer board any of the three assemblers can make. The
  holes are the weakest link in the heat path, so this is a place to
  come back to.

## 16a. How far is battery-voltage copper kept from logic signals? (THE OWNER, 2026-11-28)

- **Chosen:** 0.6 mm, as an interim figure. Until now 0.2 mm.
- **Why:** no reference, design decision. At 0.2 mm one solder bridge puts the battery on a 3.3 V pin, and with
  the FPGA on the battery side that pin can be the FPGA's own. No safety standard was read.
- **Limits:** a part's own pin spacing wins where it is closer (the gate driver's pins are 0.25 mm apart).
- **Done on the board (2026-11-28).** A trial rule first found 503 places closer than 0.6 mm; after rerouting there
  are none. How it is held:
  - KiCad's own rule check knows the rule: `channel/kicad/channel.kicad_dru`, written by `layout.py`.
  - `check.py` has a line for it, and `planted.py` plants two faults against that line: a logic track laid 0.4 mm
    from a battery-voltage pad, and the rule file emptied.
  - The router lays the battery-voltage nets first, then the logic nets, which keep 0.6 mm from them.
- **Which nets count as "battery voltage":** VBUS, the phase and motor nets, the high-side gates, the shunt sense
  nets, the driver's charge pump, and the regulator's switching node. No reference, design decision.
- **Left out on purpose:** two pads of one part; ground; the gate driver's own low-voltage nets (low-side gates and
  its small supplies), which have to run beside the battery-voltage ones.
- **What it cost:**
  - The copper islands that carry each phase on the back are narrower at their narrowest: 4.6, 4.5 and 3.8 mm
    (were 4.8, 4.8 and 4.1). They still warm 5 to 7 C at 30 A by the estimate in `powerpaths.py`.
  - One via fewer out of each shunt is joined to copper at both ends: 16 of 18 (were 17).
  - Two stretches of signal track longer than 2 mm now have no plane beside them (were none); the longest is
    2.24 mm, on the regulator's timing pin.
  - With the FPGA block, it is part of why the board grew from 154 to 164 mm (entry 31, q).
- **Not covered:** whether 0.6 mm is enough. No safety standard was read; a real figure depends on voltage,
  coating and how dirty the board may get.

## 16. How wide is the isolation gap?

- **Chosen:** 3 mm with no copper on any layer, under the middle of the
  isolators.
- **Why:** no reference, design decision. The isolators' own package
  sets the distance between their two rows of pins. 3 mm is a round
  figure inside that. No safety standard was read.

## 17. Where is each pad's ground and supply connection?

- **Chosen:** every pad on a ground or supply net gets its own via to
  the plane, placed after the signals are routed, in what room is left.
- **Also possible:** vias first (tried: they took the room the signals
  near the fine-pitch chips needed).
- **Why:** it routed 138 of 140 signal connections where vias-first
  routed 120 of 138.

## 18. How close do the inner planes come to a via or pin?

- **Chosen:** 0.2 mm (`PLANE_GAP` in `layout.py`), on In1.Cu and In2.Cu
  only. The ground fill on the two outer layers keeps KiCad's default
  0.5 mm from pads and tracks.
- **Also possible:** 0.5 mm everywhere (what KiCad gives a new zone,
  and what the board had: 13 stretches of track over 2 mm with no plane
  under them, 455 mm in all); 0.3 mm (leaves 0.24 mm of plane between
  header pins, barely above the 0.2 mm the fill will keep); moving
  tracks away from the header (not needed once the planes close up).
- **Why:** no reference, design decision. 0.2 mm is the clearance the
  board already keeps between any two pieces of copper, and KiCad's rule
  check passes with it. With the plane's clearance equal to the tracks',
  no other net's via can remove the plane under a track: only the
  track's own via or pin does. None of the three fabricators' pages
  gives a figure for hole to inner-layer copper, so that was not checked
  against them. The plane edge is 0.35 mm from a via's hole wall and
  0.55 mm from a header pin's.

## 19. What do the chip selects rest at when the FPGA is missing?

A **chip select** is the wire that tells one chip on a shared set of
data wires "it is your turn". All three here are **active low**: LOW
means selected, HIGH means "stay off the data wire". An isolator output
has a **default**: the level it takes when its input side has no power.

- **The flaw:** all three isolators were "F" parts, default LOW. With
  the FPGA unplugged, all three chip selects were LOW, so both
  converters drove the one MISO wire at the same time. Each converter
  pin is limited to 10 mA.
- **Chosen:** the three chip selects share one isolator, and that one
  is the ISO7761 **without** the F, default HIGH. Same pins, same
  package, same footprint as the ISO7761F it replaces. No part added.
  The other two isolators stay F parts. The channels were regrouped to
  allow it:

  | Isolator | To the power side | To the FPGA |
  |---|---|---|
  | U10 ISO7760F (rests LOW) | the six switch commands | none |
  | U11 ISO7761F (rests LOW) | enable, both filter controls, MOSI, SCLK | nFAULT |
  | U12 ISO7761 (rests HIGH) | CS_DRV, CS_ADC, CS_ADC2, two spare | MISO |

- **Also possible:**
  - An inverter on each chip select on the power side. Three more
    chips (or one with three gates), and the FPGA's chip selects would
    then be active high, the opposite of what every SPI example
    assumes.
  - A pull-up resistor on each chip select. This does **not** work by
    itself: an isolator output is driven, through about 20 Ω, and a
    10 kΩ resistor cannot pull against it. It would need a further part
    to disconnect the isolator's output first.
  - A gate that passes chip selects only while the FPGA side is alive.
    More parts, and nothing on the power side knows that directly.
- **Why:** it is the only option that adds no part and changes no
  footprint, and the datasheet states the behaviour outright. The
  directions allow it: each ISO7761 has five channels one way and one
  back, and there are exactly two signals going back (MISO, nFAULT).
- **The other way round (power side dead, FPGA alive):** nFAULT goes
  through an F part, so the FPGA reads LOW, which means "fault". That
  is why nFAULT was moved off the isolator that became non-F: there it
  would have read HIGH, "no fault", from a dead board. MISO now rests
  HIGH, the same as its idle level with the pull-up. The FPGA cannot
  tell a dead power side from the data line, and must use nFAULT.
  The power-side outputs are "undetermined" in this state, but the
  chips they feed have no power either.
- **FPGA powered but not driving a pin:** an open input also gives the
  default (same table), so chip selects still rest HIGH. No pull-up
  resistors were added on the FPGA side for them.
- **What it costs:** two isolator part numbers become three. SCLK and
  MOSI also rest LOW, which is harmless with every chip deselected.
  The spare outputs on U12 are driven LOW in use (their inputs are tied
  to ground) and are not connected to anything.
- **Not covered:** the moment a supply is rising or falling (outputs
  are undetermined between 1.7 and 2.25 V); an FPGA that drives two
  chip selects low by mistake. The datasheet also warns that a
  strongly driven input can weakly power an unpowered side through a
  protection diode; not analysed.
- **Evidence and check:** ISO pages 4, 28, 29 and 38, ADC pages 3 and
  4, DRV pages 9 and 18, all in the datasheet log. `channel/failsafe.py`
  (run by `check.py`) derives every resting level from `circuit.py`
  and fails on the old circuit with three FAIL lines.
- **How far it has got:** schematic and board. Not simulated, not
  built.

## 20. What protects the converter inputs that come from connectors?

- **Chosen:** 1 kΩ in series with each (force sensor, motor
  temperature), with the pull-up on the connector side.
- **Also possible:** nothing (as first drawn); clamp diodes to the
  supply; a buffer amplifier.
- **Why:** the converter's inputs must stay within 0.3 V of its supply
  and under 10 mA (ADS7038, SBAS979C, section 6.1, page 4). A wire off
  the board can be plugged into the wrong thing. With 1 kΩ a 12 V
  mistake pushes about 8 mA into the pin, under the limit. The value is
  a design decision. A 48 V mistake is not covered.

## 21. The regulator's current-limit resistor and inductor rating

- **Chosen:** 1.1 MΩ (was 100 kΩ) and an inductor that does not
  saturate below 0.75 A (was "0.5 A").
- **Also possible:** leave them: the regulator works in normal running
  either way, which is why nothing caught it.
- **Why:** [lesson 07](../sim/07_buck_regulator/README.md). After a
  current limit the regulator must stay off longer than its longest
  normal off-time, or the inductor current can run away (LM5008A,
  SNVS583H, page 15). 100 kΩ gave 2.4 µs against 14.9 µs asked. The
  inductor must carry the highest current limit, 0.61 A, at every
  start-up. Overload itself is not simulated: this follows the
  datasheet's rule by hand.

## 22. Where does the motor's current run on the back, past the shunt?

- **Chosen:** the copper island is widened on one side beside the
  shunt's ground vias on phases A and B, and on phase C the vias are
  arranged 3 across instead of 5.
- **Also possible:** widen both sides everywhere (tried: a signal then
  has no way across the columns); move the ground vias off the island;
  a second layer in parallel (the layer below is battery voltage there).
- **Why:** the twenty ground vias cut the 7.2 mm island down to 2.4 mm,
  which `powerpaths.py` puts at about 77 °C of warming at 60 A. It is now
  4.8, 4.8 and 3.8 mm (17, 17 and 26 °C by the same estimate). The
  limits it is held to, 20 °C at 30 A and 40 °C at 60 A, are a design
  decision with no source.

## 23. Which bulk capacitors, how many, and where? (DECIDED BY THE OWNER, 2026-11-28: SIX)

- **Decided by the owner on 2026-11-28:** six of the 80 V hybrids, not five, and the 80 V rating against the 75 V
  ceiling is accepted (questions.md, 3). Why: five leave 7 % in hand only if they share the ripple equally, which
  cans 12 to 30 mm from the half-bridges will not; six leave 23 %. **Not on the board yet:** it is still drawn with
  five. The sixth goes in at the next layout pass, with the FPGA. The growth figures below predate the D2PAK
  layout and are to be re-measured then.

- **Chosen, as a recommendation only:** five Panasonic EEHZS1K101UV
  (100 µF, 80 V, a hybrid polymer electrolytic: lesson 09), in place of
  the two "100u 100V" parts. Four stand in a column between the battery
  pads and half-bridge A; one stands right of half-bridge C. **The 80 V
  rating against the 75 V the bus may reach while braking has not been
  accepted by the owner.** The board is drawn with these parts so the
  cost in room can be seen, not because the question is settled.
- **Also possible:** six, as lesson 09 recommends, which needs a larger
  board (about 11 to 13 mm longer for one more can beside the others, or about
  11 mm taller for a row of cans above the half-bridges, which would
  also put two beside each one); a lower braking ceiling; about 15
  ordinary 100 V electrolytics; film capacitors (not studied).
- **Why:** lesson 09 puts 13.8 A of ripple into the supply at 30 A. Two
  ordinary electrolytics would carry about 3.3 A each against about
  0.45 A allowed. Five hybrid cans carry 2.76 A each against 2.98 A,
  shared equally: 7 % in hand, where six would leave 23 %. Each can
  keeps 13.3 × 11 mm clear, so none fits between half-bridges 12 mm
  apart. What it costs: about 7.3 cm² of the front, the tallest parts on
  the board (16.8 mm), and cans 12 to 30 mm from their nearest
  half-bridge, where the lesson wanted them beside it. The sharing will
  be unequal and the ringing the lesson describes is not re-worked for
  these distances. The footprint is KiCad's `CP_Elec_10x12.5`, not
  compared with the maker's land pattern. `check.py` section 4b records
  the count, the shortfall and the largest distance.

## 24. How do the amplifiers' inputs reach the shunts?

- **Chosen:** the shunt's footprint has four pads. Two are the maker's
  solder pads. Two are thin copper fingers (0.30 by 1.00 mm) that start
  at the inner edge of each solder pad, mid-width, where the maker's
  drawing shows its sense terminals. Each finger has a net of its own
  (SNS_P_x, SNS_N_x) that goes only to one amplifier input. KiCad calls
  a footprint whose pads may touch across nets a net tie. `layout.py`
  lays the first 3 mm of each pair by hand, side by side, before the
  general router runs.
- **Also possible:** two pads, with `layout.py` laying the start of each
  sense track by hand from the pad's inner edge. Simpler to draw, but
  the negative input was on net GND, so its "track" was a via into the
  ground plane at the driver, 17 to 41 mm from the shunt, and nothing in the
  netlist could stop that: to KiCad it was connected. A separate
  net-tie part beside each shunt (two more parts per phase). A
  four-terminal shunt (Bourns CSS4J-4026, about 10 mm long: whether
  it fits the 12 mm column was not looked at).
- **Why:** 30 A in 0.5 mΩ is 15 mV. The power copper next to the shunt
  carries the same 30 A and drops a voltage of its own, and the
  amplifier must not measure that. With separate nets the rule check
  reports any other meeting of sense and power copper as a short, so
  the connection point is fixed by the netlist, not by the router's
  luck. Pad layout: Bourns CSS2H-2512 datasheet REV. 01/26, page 2. The
  fingers' size is no reference, design decision: the drawing does not
  dimension them.
- **Costs:** the schematic symbol has four pins for a two-terminal
  part; six more nets (84 to 90); three more
  signal tracks from the power stage to the driver; the copper between
  the pads under the part is taken. The ground vias moved 0.14 mm; the
  holes they cut in the back-side motor copper are as before.
- **Not done:** keeping each pair together all the way to the driver
  (see STATUS.md); a calculation of the error the remaining loop and
  the solder joint itself add.
- **Found while doing this, not resolved:** the driver's SPx pin is not
  only an amplifier input. Its datasheet says the pin "serves as the
  reference for the low-side gate driver" (SLVSDY6A page 45; page 9
  calls it "low-side source sense and shunt amplifier input"). So the
  low-side MOSFET's gate current returns along the positive sense
  track, a 0.2 mm track 35 to 53 mm long. It did before this change as
  well (`is_wide` in `layout.py` treats SP_ as carrying no current).
  Whether that track should be wider, shorter, or split from the
  amplifier's input needs the owner's decision and a calculation.
  **Settled by entry 25:** the driver's amplifiers are no longer used,
  and SPx now goes to ground, beside the low-side source.

## 25. The motor current is measured in the motor wire (DECIDED BY THE OWNER, 2026-11-27)

- **Chosen by the owner:** each shunt sits between its half-bridge's
  phase node and the motor wire, read by its own TI INA240A1 amplifier.
  The gate driver's amplifiers are no longer used.
- **What was decided for the owner, inside that:**
  - **Gain 20 (INA240A1) with the same 0.5 mΩ shunt.** 60 A gives
    0.6 V. With the output centred on half the 3.3 V supply, it can read
    from about −160 A to +145 A ([lesson 11](../sim/11_inline_current_sensing/README.md)),
    so an overcurrent is still visible. The gain-50 part would reach
    only about ±58 A, under the 60 A peak. One converter step is 81 mA.
    No other shunt value was costed.
  - **Mid-supply output from REF1 to ground and REF2 to the supply**
    (SBOS662C section 8.4.3.2, figure 8-6, page 14). The converter
    runs from the same 3.3 V, so supply drift moves both together. No
    separate reference chip.
  - **The driver's unused amplifier pins:** SPx to ground, as its
    datasheet says (SLVSDY6A section 8.3.1.4.4, page 38). SNx to ground
    too, with no reference: a design decision. SOx left open.
  - **The phase voltage is now taken on the motor's side of the shunt,**
    and both divider resistors sit beside the motor pad. Only the
    divided-down voltage crosses the board, and the switching node's
    track is a few millimetres long. The shunt's drop, at most 30 mV at
    60 A, is about two converter steps after the divider. No reference,
    design decision.
  - **The amplifier's footprint is our own,** from TI's land pattern
    (page 37). KiCad's TSSOP-8 is close but not the same: rows 5.725 mm
    apart instead of 5.8, with pads 1.475 × 0.4 mm instead of 1.5 × 0.45.
- **Also possible:** keeping the low-side shunts with "flat-bottom" PWM
  (lesson 10: readings up to about 76 % of full voltage, no board
  change); or measuring across the low-side MOSFET itself. Both leave
  readings missing at the top of the speed range.
- **Why:** lesson 10 found that a low-side shunt can't be read over the
  top 30 % of the speed range. In the motor wire the current is there
  all the time. Lesson 11 shows every phase can be read at every duty
  cycle, as long as each phase is read at whichever centre of the PWM
  period is further from its own last edge (see
  `channel/firmware-notes.md`). It also matters for the board measuring
  the motor by itself (features.md row A). The driver's shunt-based
  trip could not be used with this shunt anyway (lesson 08).
- **Costs:**
  - **Parts:** three INA240A1 and three 100 nF capacitors per channel,
    120 parts in all, up from 114.
  - **Layout:** the shunt moved 3.3 mm down, and the motor pads 2 mm
    down.
    - The low-side MOSFETs' 20 ground vias now sit under their source
      pads. The back copper island beside them narrowed from 4.8, 4.6
      and 3.8 mm to 4.1, 4.1 and 3.7 mm. It is also half as long, so
      its resistance fell from about 2.4 to 1.0 mΩ.
    - The current changes layer twice more, through 16 vias into the
      shunt and 18 out of it.
    - One bulk capacitor moved 0.9 mm left. The farthest one is now
      30.0 mm from a MOSFET, against 29.6 before.
    - With the greedy router, two amplifier outputs and the board
      thermistor's pull-up could only be routed after hand-laid lanes,
      a part moved, and converter 1's inputs 3 and 5 swapped between
      phases. All three were undone the same day, once the negotiating
      router took over (entry 27).
  - **Margins:** the amplifier's inputs are rated to 80 V working and
    90 V absolute. Against the 75 V braking ceiling (item 3 in
    `questions.md`), that is the thinnest margin in the design.
    Ringing above the bus is not modelled.
  - **Heat:** the shunt now carries the phase current all the time:
    0.9 W at 60 A turning, 1.8 W held still, against its 6 W rating.
- **Not done:** the amplifier's supply decoupling is the datasheet's
  100 nF, with no study of the 3.3 V rail's noise. Gain error and
  offset are calculated but not measured. Nothing is built.

## 26. The FPGA link: one serial link per channel (THE OWNER'S CHOICE, 2026-11-27, NOT DESIGNED YET)

- **Chosen by the owner:** each channel gets a small logic chip of its
  own. The FPGA talks to it over a serial link of about four wires, and
  it makes the PWM locally. That replaces the 16 signal wires per
  channel that `appendage/architecture.md` counted. Four channels would
  then need about 30 FPGA pins (a rough figure, not worked out) instead
  of 108.
- **Not done:** everything. Which chip, which link, how the channel
  fails safe when the link drops (a watchdog must switch the MOSFETs
  off), how many isolator channels it saves, and the timing of a
  current reading sent back over the link. The channel board still
  has its 20-pin header.

## 27. Which router lays the signal tracks? (2026-11-27)

- **Chosen:** `tools/router/negotiate.py`, the negotiating router, for
  every net that is not a plane. Nets may first cross each other at a
  price, and those in conflict are routed again until none are. It starts
  from the copper each net already has: pads, fan-out tracks, hand-laid
  sense pairs and copper areas, grouped into joined "islands"
  (`layout.py`, `islands`). The plane connections now go in first and
  the signals after, round them.
- **It is steered away from two things:**
  - running where the next layer has no plane (check.py's 2 mm rule);
  - crossing the ground areas that carry motor current under the
    low-side MOSFETs.
  Both are a ten-times cost per cell (`no_plane_penalty`), not a ban.
- **Also possible:** keep `boardlib.Router` (still there:
  `python3 layout.py --router=greedy`), or Freerouting (not tried; it
  needs a download).
- **Why:** the greedy router laid one net at a time and never moved one.
  On 2026-11-27 each fix moved the failure to another net, until hand
  fixes got it through. The negotiating router routed 116 of 119
  open-source test boards from scratch (tools/router/README.md), and
  this board with none of those hand fixes.
- **Costs:** signals take about 45 s instead of about 15 s; the code is
  newer and has been checked on fewer boards of this kind (planes,
  copper areas, net ties) than on two-layer test boards.

## 28. The vias under the MOSFETs: filled, or only where no paste is printed? (AWAITS THE OWNER)

- **The problem:** each MOSFET's drain pad has 25 open 0.3 mm vias under its solder paste. In the reflow oven,
  melted solder runs down open holes and can leave the joint under the MOSFET short of solder.
- **Now (default, `layout.py --vias=filled`):** the 25 vias stay, and the board must be ordered with them **filled and
  capped**, which makes the pad solid copper again. MacroFab's capability page lists "Via in pad: epoxy filled and
  capped" (read 2026-11-27). JLCPCB's own guides say resin filling is free from 6 layers up; this board has 4, so it
  is an extra-cost option there (price not read).
- **Also possible (`--vias=gaps`):** open vias only in the bare gaps between the paste openings, tented on the back,
  as TI's assembly engineers advise for open vias (TI E2E forum, thread 984537). With MacroFab's 0.5 mm between holes
  only 8 vias of 0.2 mm fit, about a fifth of the copper in the via walls: far less heat reaches the back.
- **Why filled is the default:** the owner wants 60 A to last longer, and the via walls are the largest single
  resistance in the heat path (lesson 06).
- **Also depends on:** entry 29, if the MOSFETs change.

## 29. The MOSFETs: TI CSD19536KTT in a D2PAK (THE OWNER'S CHOICE, 2026-11-27)

- **Chosen by the owner:** the six MOSFETs are now TI CSD19536KTT, in a D2PAK (TO-263) package, replacing the
  CSD19532Q5B of entry 1. Asked for: "the 60 amps can last longer".
- **What it changes, from TI's datasheet (SLPS540C):** 2.4 mΩ at most instead of 4.9 (page 3); 0.4 °C/W from the
  silicon to the tab instead of 0.8 (page 3); 175 °C allowed instead of 150 (page 1). It also needs more gate
  charge: 118 nC typical, 153 at most, against 48 and 62 (page 3).
- **How long 60 A may last** (frame held at 50 °C; `channel/thermal.py`, checked in `make check`):

  | 60 A, from steady 30 A | 5 × 6 mm part (before) | D2PAK (now) |
  |---|---|---|
  | Motor turning | about 1.3 s (lesson 06) | never reaches 125 °C: 67 °C steady |
  | Motor held still, the pair sharing | about 0.3 s | never: 76 °C steady |
  | Motor held still, one MOSFET taking it all | about 0.1 s | never: 102 °C steady |

  The steady figures rest on the same assumptions as lesson 06 (via plating, the insulating pad, a frame that stays
  at 50 °C). A hotter frame or a poorer pad eats the margin first: see lesson 06's sensitivity table.
- **The footprint** is our own, from TI's drawing KTT0002A (pages 13 to 15): `channel/footprints.py`, checked pad by
  pad and paste opening by paste opening in `check.py` section 6. The tab is numbered 2 (the drain); TI's drawing
  calls it 4 and says pins 2 and 4 are joined. Under each tab, 90 vias of 0.3 mm (9 by 10), filled and capped as
  entry 28 says.
- **The cost:**
  - **Board area.** The board grew from 154 × 50 to 154 × 65 mm (+30 %). Two D2PAKs stacked take 32 mm of a
    column where two 5 × 6 mm parts took 16.
  - **The power stage is upside down.** KiCad can only turn the D2PAK so that its gate pin faces the gate driver
    if its leads point up, so the battery supply moved to the bottom of the board and the motor pads to the top.
  - **Gate drive heat.** The gate driver feeds the larger gates from the battery supply and turns most of it into
    heat. By TI's own method (DRV8353 datasheet pages 68 to 71) its silicon reaches about 117 °C at 20 kHz with a
    60 °C surround, against 96 °C with the old part; its thermal warning starts at 130 °C at the earliest
    (`channel/gatedrive.py`). So 20 kHz has about 13 °C in hand, and about 27 kHz is the ceiling on these
    assumptions.
  - **Slower edges.** At the same gate current each switching edge takes about twice as long (17 nC of
    gate-to-drain charge against 8.7), so switching losses double: 2.2 W per half-bridge at 60 A, against
    7.3 W of conduction loss (`thermal.py`). Lesson 08 re-checks dead time and the gate settings.
  - **Price and stock:** not checked.
- **Also possible:** two 5 × 6 mm parts side by side per switch (one-takes-all 60 A then lasts about 1.7 s by the
  scratch study of 2026-11-27, not kept), or the D2PAK with only its tab as the copper island on the back (about 16 s
  in the worst case, same study). The owner chose the D2PAK.

## 30. An FPGA on the battery side of each channel (THE OWNER'S CHOICE, 2026-11-28, NOT DESIGNED YET)

- **Chosen by the owner:** each channel carries its own FPGA on the battery side of the isolation barrier, for fast
  control loops and so the channel can stop its motor safely by itself when the logic side is disconnected. Of the
  two options in `docs/research/fpga-on-the-channel.md` section 3, this is A. It is how decision 26's "small logic
  chip per channel" would be built.
- **What follows from it:** the current loop no longer crosses the barrier; about 6 to 8 slow signals cross instead
  of 16 fast ones; the FPGA's supply comes from the battery side, so its load joins the gate driver's 3.3 V regulator
  and its heat (`channel/gatedrive.py` assumes 100 mA today).
- **Also chosen by the owner, 2026-11-28:** on losing the logic side the FPGA ramps the current down (a safe stop);
  the channel may start without the logic side, so the FPGA has its own flash chip; Claude writes the FPGA design.
  A hardware watchdog outside the FPGA turns the driver off if the FPGA stops (no part chosen yet). The two
  converters sample phases A and B at the same instant (entry 4). No development board: answers come from
  simulation, with our own tools where none exist. The FPGA checks are run by hand, not by `make check`.
- **Commands arrive by CAN only** (the owner, 2026-11-28): a CAN bus in and out on the logic side, no USB-C and no
  RP2040.
- **The FPGA speaks CAN itself, in CAN FD if that fits, else classic CAN** (the owner, 2026-11-28). A trial
  controller (`fpga/can`) shows CAN FD fits: 769 logic cells, 64 % of the iCE40UP5K together with the motor logic.
  Its frame format matches 270 frames recorded from a commercial CAN interface (`fpga/can/reference_check.py`).
  The reference those came from says CAN is protected by Bosch patents: not looked into, and a question before
  this project's licence is chosen.
- **Not decided:** the part (iCE40UP5K or ECP5-25); how the FPGA's flash chip is updated; whether the Tang 25K
  (features.md, row R) is still wanted; the CAN bus driver chip. The plan, its steps and its checks, and those decisions, are in
  [channel/fpga-plan.md](channel/fpga-plan.md).
- **Not done:** everything. The channel board still has its 20-pin header and three isolators.

## 31. The FPGA block: Claude's choices, for the owner to confirm (2026-11-28)

The owner asked for the schematic and the routing to be done and said: "Make any decisions that you need to, just
record your decisions as you go and we can discuss after." These are those decisions. Each can be reversed. The
circuit, with the reasons and the pages, is in `channel/circuit.py`; the sources are in `datasheet-log.md`, "The
FPGA block".

| # | Decision | Chosen | Why | Also possible |
|---|---|---|---|---|
| a | The clock | A 12 MHz oscillator (ECS-2520MV) and the FPGA's own multiplier (PLL), giving 36 MHz | 12 MHz parts are common, and the PLL can be set to another speed later without changing the board | A 36 MHz oscillator and no PLL: one part and three capacitors fewer, one speed for ever |
| b | The FPGA's supply order | A switch (TPS22918) passes 3.3 V to the FPGA's pins only once its 1.2 V core is up | Lattice asks for that order, and here 3.3 V exists first because 1.2 V is made from it | Ignore the order, as some hobby boards do; a second regulator with a power-good pin |
| c | The watchdog | A retriggerable one-shot (SN74LVC1G123), 1.0 to 1.1 ms, fed every 0.1 ms | Three parts; its timing is a resistor and a capacitor in its datasheet's own table | A supervisor chip with a watchdog input: its shortest times are usually far longer |
| d | The enable chain | ENABLE needs four things at once: the FPGA asking, the watchdog fed, the stop line saying run, and the logic side present or gone for under about 15 ms. Two AND-gate chips and a Schmitt inverter | Each is a separate way of stopping that does not pass through the FPGA's logic | Fewer conditions; the FPGA alone |
| e | Losing the logic side | No immediate stop: the FPGA ramps the current down (the owner's choice), and a resistor and capacitor force ENABLE low after 13 to 18 ms if it has not | The plan's "delayed hardware stop". The 15 ms is a placeholder | A longer or shorter delay; a stop at once |
| f | The isolator | One ISO7763, the kind whose outputs rest HIGH, with every signal arranged so that HIGH is harmless | A dead battery side then leaves the CAN bus alone, and a dead logic side shows as one line going high | An "F" part (rests LOW): it would hold the CAN bus dominant until the driver chip's own time-out |
| g | The logic side's power | 5 V from the CAN cable | Two chips, about 15 mA; no regulator needed. **Answers questions.md 5 for this board: the owner to confirm** | An isolated converter from the battery; 12 V on the cable and a regulator |
| h | The CAN connector | Two five-pin headers wired pin to pin (5 V, ground, CAN high, CAN low, stop line), and a jumper for the 120 ohm end resistor | The bus goes in and out, as the owner said; the last channel fits the jumper | A real connector with a latch: not chosen. No ESD part is fitted |
| i | The CAN driver chip | TCAN1044AV, 5 V, CAN FD to 5 Mbit/s | Lets go of the bus by itself if its input is stuck low | TCAN1042; a 3.3 V part |
| j | Pull-downs on the switch commands | 4.7 kohm (were 10 kohm, on the other side of the isolators) | 128 uA x 4.7 kohm = 0.60 V, under the 0.8 V the gate driver reads as low, while the FPGA loads | A buffer chip with an enable |
| k | The flash | W25Q32JV, 32 Mbit, with a programming header on the battery side | The channel starts by itself (the owner's choice). **The header is at battery potential: an isolated programmer is needed** | Loading over CAN: not designed |
| l | Encoders, limit switch, holding brake | Not drawn. Eight spare FPGA pins go to an expansion header, unprotected | Their parts are not chosen (questions.md, small item 24) | Draw them now with guessed parts |
| m | Status lights | Three, on the FPGA's pull-low-only pins | Those pins suit little else. Row MkVI 13 was undecided | None |
| n | Two FPGA pins left unused (2 and 23) | So that supply pins 1 and 24 can each have their capacitor right outside them | The layout's fan-out scheme needs the neighbouring pin free | Use them and put those capacitors further away |
| o | The other FPGA capacitors | In the corners between the fans of tracks, about 5 mm from their pins | One-sided assembly and the fan-out scheme leave no nearer place. Further than a capacitor should be: recorded in STATUS.md | Parts on the back of the board (rule AA says one side) |
| p | The watchdog and gate chips' package | DCT (0.65 mm pitch), on our own footprint from TI's land pattern | The smaller DCU package leaves exactly 0.2 mm between pads, the board's limit, with nothing in hand | DCU |
| q | The board's length | 164 mm (was 154) | At 154 mm the FPGA sat against the isolation gap and its tracks could not all get out. **Cost: 10 mm, 6.5 cm2 a channel; four in a column become 224 by 260 mm** | A six-layer board; parts on the back |
| r | 3.3 V under the current amplifiers | A strip of the third copper layer under the amplifiers is 3.3 V, not ground, joined to the main 3.3 V area along the top edge | With the 0.6 mm rule, 3.3 V as tracks boxed in one amplifier's output. **Cost: under that strip the tracks on the back have 3.3 V, not ground, as their neighbour** | Tracks, with the amplifiers moved apart |
| s | Every new chip's footprint | Drawn from its maker's own drawing (the owner: "We need to use the actual makers drawings!"), and checked pad by pad | KiCad's library footprints are somebody else's reading of the drawing | KiCad's, compared by eye |
| t | Two makers give no land pattern | The FPGA (Lattice gives the package outline and general QFN advice) and the flash (Winbond gives the outline only): lands worked out from the outline, and said so | Nothing better exists from the maker | A flash from a maker who draws one |
| u | Which FPGA pin carries which signal | Chosen by which side of the chip faces the part it talks to: switch commands left, converters and flash below, isolator right, driver and filters above | Shorter tracks, fewer crossings. No reference, design decision; any pin can be swapped in `circuit.py`'s `FPGA_IO` | Any other order |
| v | The regulator and the switch | Beside the FPGA, between it and the isolator | They were first placed across the board; their rails then ran the length of it | - |

**Not verified, and worth a look before a board is ordered:** how fast the 1.2 V regulator's output rises (Lattice
gives a window, the regulator's datasheet no limits); the one-shot's output at power-up; the oscillator's pad 1
(its land drawing prints no pad numbers); the FPGA's and the flash's lands (row t). All are listed in
`datasheet-log.md` and `channel/landpatterns.md`.

## Not done

- **Stock and price at US distributors.** Not checked for any part.
- **Footprints against package drawings.** KiCad's footprints were
  taken by name. Two have since been replaced by our own, drawn from
  TI's land patterns (MOSFET and gate driver: `channel/footprints.py`).
  The rest are still KiCad's; see `reviews/footprint-and-pin-review.md`.
- **Part numbers for passives, connectors, the inductor and the diode.**
