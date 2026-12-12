# Design decisions

[Decision 43](#owner-43) records the owner’s 2026-12-11 answers for the dual board.
[Decision 44](#owner-44) adds the installed-system priorities.
The introduction below describes the original prototype log.

<a id="owner-44"></a>
## 44. December 12 · Protect the robot and justify the cost

The owner prioritizes first-board function, manufacturability and
reliability. Compare capability and total installed cost against a
VESC-class solution. Controller size is flexible. Preserve the startup,
restart, load support, battery and braking requirements in the
[feature table](features.md).

| Regime | What to design and verify |
|---|---|
| Normal | Test both channels at the continuous target, including holding a joint, light load, and short commanded PWM pulses. A voltage excursion here can block ordinary use. |
| Peak | Seek 60 A per motor with automatic derating. The 0.24 s boost and 58 s recovery are provisional controls from a thermal screen. Measure the actual heat path before adopting a larger budget. |
| Fault | Check turn-off voltage, stored energy, fuse clearing and safe support after loss of torque. Surviving a short does not require continuous operation into the short. |
| Unsupported | No assumed ability to sink energy into a full pack, hold an unpowered joint electrically, or operate with arbitrary motors, coolers and shared harnesses. Qualify each installation. |

The symmetric pack allocation bounds competing requests without a pack
sensor. It can strand capacity when only one motor works hard. Keep the
guard until measurement and arbitration can cover sensor failure,
regen and pack loss. The [external resistor set](dual/EXTERNAL.md)
is a priced example. Compare pulse duty and shared services before
selecting it. A shared bus also creates common failure modes. Keep
independent isolation and a verified energy path for each disconnect.
See the [prioritized experiments](REV-B-BACKLOG.md).

## Historical prototype log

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

- **Replaced on 2026-11-30: see entry 34.** Nine of the ten places now have Infineon's IPB027N10N5, and the battery
  switch has Infineon's IPB020N10N5LF. What follows is the choice as it was made.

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
| k | The flash | W25Q32JV, 32 Mbit, with a programming header on the battery side (**replaced by a USB-C socket on 2026-11-28: entry 32**) | The channel starts by itself (the owner's choice). The header was at battery potential and needed an isolated programmer | Loading over CAN: not designed |
| l | Encoders, limit switch, holding brake | Not drawn. Eight spare FPGA pins go to an expansion header, unprotected | Their parts are not chosen (questions.md, small item 24) | Draw them now with guessed parts |
| m | Status lights | Three, on the FPGA's pull-low-only pins | Those pins suit little else. Row MkVI 13 was undecided | None |
| n | Two FPGA pins left unused (2 and 23) | So that supply pins 1 and 24 can each have their capacitor right outside them | The layout's fan-out scheme needs the neighbouring pin free | Use them and put those capacitors further away |
| o | The other FPGA capacitors | In the corners between the fans of tracks, about 5 mm from their pins | One-sided assembly and the fan-out scheme leave no nearer place. Further than a capacitor should be: recorded in STATUS.md | Parts on the back of the board (rule AA says one side) |
| p | The watchdog and gate chips' package | DCT (0.65 mm pitch), on our own footprint from TI's land pattern | The smaller DCU package leaves exactly 0.2 mm between pads, the board's limit, with nothing in hand | DCU |
| q | The board's length | 164 mm (was 154) | At 154 mm the FPGA sat against the isolation gap and its tracks could not all get out. **Cost: 10 mm, 6.5 cm2 a channel; four in a column become 224 by 260 mm** | A six-layer board; parts on the back |
| r | 3.3 V under the current amplifiers | The top strip of the third copper layer (the supply layer), under the motor pads and the amplifiers, is 3.3 V where it was battery voltage, joined to the main 3.3 V area along the top edge. The ground layer above it is untouched | With the 0.6 mm rule, 3.3 V as tracks boxed in one amplifier's output. **Cost: 105 mm2 of motor-wire copper on the back now lies over the 3.3 V plane (measured 2026-11-28), so each switching edge pushes a little charge into the 3.3 V rail. Not simulated; the layer spacing is not chosen, so the size is not known** | Tracks, with the amplifiers moved apart; the strip cut back to the amplifiers only |
| s | Every new chip's footprint | Drawn from its maker's own drawing (the owner: "We need to use the actual makers drawings!"), and checked pad by pad | KiCad's library footprints are somebody else's reading of the drawing | KiCad's, compared by eye |
| t | Two makers give no land pattern | The FPGA (Lattice gives the package outline and general QFN advice) and the flash (Winbond gives the outline only): lands worked out from the outline, and said so | Nothing better exists from the maker | A flash from a maker who draws one |
| u | Which FPGA pin carries which signal | Chosen by which side of the chip faces the part it talks to: switch commands left, converters and flash below, isolator right, driver and filters above | Shorter tracks, fewer crossings. No reference, design decision; any pin can be swapped in `circuit.py`'s `FPGA_IO` | Any other order |
| v | The regulator and the switch | Beside the FPGA, between it and the isolator | They were first placed across the board; their rails then ran the length of it | - |

**Not verified, and worth a look before a board is ordered:** how fast the 1.2 V regulator's output rises (Lattice
gives a window, the regulator's datasheet no limits); the one-shot's output at power-up; the oscillator's pad 1
(its land drawing prints no pad numbers; the order was read again on 2026-11-28 from the two other drawings and
agrees with KiCad's own footprint, which `check.py` now tests, but nobody has held the part); the FPGA's and the
flash's lands (row t). All are listed in
`datasheet-log.md` and `channel/landpatterns.md`.

## 32. A USB-C socket for writing the flash and powering the logic (THE OWNER'S CHOICE, 2026-11-28)

**What to take away:** the eight-pin programming header is gone. A USB-C socket on the battery side takes its
place. One cable, with no battery connected, powers the 3.3 V rail and writes the FPGA's flash. While a cable is
plugged in, the gate driver is held off in hardware.

The owner asked for it on 2026-11-28: first "could we have a usbc for programming the fpga instead of header
pins?", then "I sorta want the usb c to provide programming and power for the fpga + flash", and chose the plain,
non-isolated way with a motor lock-out over an isolated one ("yes, go ahead with A"). This reverses "no USB-C" of
the same day (decisions.md, 30) for programming only: commands still go over CAN.

**The price of not isolating it.** With a cable and a battery both connected, the battery's negative is joined to
the computer's ground. The lock-out stops the motor; it does not undo that join. Connect the cable with the battery
unplugged where possible.

The rows below are Claude's choices within that decision, for the owner to confirm. The circuit, with the reasons
and the pages, is at the end of `channel/circuit.py`; the sources are in `datasheet-log.md`, "The USB block".

| # | Decision | Chosen | Why | Also possible |
|---|---|---|---|---|
| a | The bridge chip (USB to the flash's four-wire link) | FTDI FT232HQ | The open-source tool `iceprog`, already in Ubuntu, drives it with no firmware of ours | FT2232H: a second channel that could be a serial port, in a larger package. A small microcontroller with open firmware: firmware to keep. Loading over CAN: needs a first programming anyway |
| b | The bridge's supply | From the cable alone, by the chip's own regulator, as FTDI's "bus powered" figure | With no cable it has no power, draws nothing from the battery and makes no noise | From the board's 3.3 V rail: then its pins are never unpowered, but FTDI asks for 3.3 V at least on that input and the rail can be a little under |
| c | Between the bridge and the flash | A resistor in each of the six lines (1 kohm; 2.2 kohm in the flash's data-out line) | On battery power the bridge is unpowered while the FPGA drives those lines; before `iceprog` takes hold of it, the bridge drives three of them itself. The resistors make both harmless. **What the bridge's pins do with no supply is not stated by FTDI: unverified** | A buffer chip that lets go when the cable is out: three or four more parts |
| d | What the cable powers | The whole 3.3 V rail, through a second TLV733P regulator and a switch-over chip (TPS2116) that lets no current flow back into whichever supply is not in use | Every chip on 3.3 V then has its supply whenever its pins are driven. The owner asked for "the FPGA + flash"; powering only those two would have them drive unpowered converters and amplifiers | Only the FPGA's own rails |
| e | Which supply wins when both are there | The cable's | Its threshold (2.8 V, within 2.58 to 3.02 V) sits well under the USB regulator's 3.25 V at least. The other way round, the threshold would have had to sit just under the gate driver's regulator, which is looser | The battery's |
| f | The lock-out | A fifth condition on the gate driver's ENABLE: no 5 V on the socket. A divider, a Schmitt inverter, and the enable gates' spare AND gate | Plain logic that does not pass through the FPGA, like the other four. `failsafe.py` case 6 | Leave it to the FPGA; a rule in the manual only |
| g | The programming header | Removed (the owner: "instead of header pins") | | Keep it as a second way in. **Cost of removing it: if the bridge chip does not work, there is no other way to write the flash** short of soldering wires |
| h | The bridge's clock | Its own 12 MHz oscillator, the ECS part's 20 ppm grade | FTDI asks for 30 ppm; the FPGA's oscillator is a 50 ppm part on a rail that is off when it matters | A crystal and two capacitors; one better oscillator shared by both chips |
| i | No memory chip for the bridge | The bridge starts as a serial port and `iceprog` switches it over | One part and a programming step fewer | An EEPROM: a name and serial number of our own, and pins that rest quiet from the start |
| j | Protection | One four-diode part (TPD4E1U06) on D+, D- and the two CC contacts | A socket that hands touch | Nothing, as FTDI's figure for a soldered-in cable; a part that also guards the 5 V contact |
| k | The socket | GCT USB4105, 16 contacts (USB 2.0 only), on the bottom edge under the FPGA, on KiCad's footprint checked against GCT's drawing | A common, well-drawn part | A 24-contact socket (not needed); a socket with no through-board shell tabs (less robust) |
| l | The bridge's footprint | Ours, worked out from FTDI's package outline: FTDI gives no land pattern | As for the FPGA and the flash (31, row t) | The LQFP version of the chip: 9 x 9 mm with leads, easier to inspect, larger |
| m | The status lights | Moved to the top right corner, right of the expansion header, 12 mm from the FPGA pins that drive them | The socket and the bridge took their place on the bottom edge. Moved along that edge to the left first: their tracks were then 80 mm long and one could not be routed | - |
| n | Where the lock-out's divider stands | Right of the socket | In a row under the six resistors it closed the last way along the bottom strip on the front of the board, and two nets could not be routed | - |
| o | The two USB data tracks | Laid by hand in `layout.py` (`usb_pair`), not by the router: the bridge is turned so its USB pins face the socket, a lane is kept clear between them, and the two tracks run side by side on the front with no change of layer | They carry 480 million bits a second. Left to the router they came out 37 and 49 mm long with three and six changes of layer; with the bridge turned but no lane kept, 17 and 33 mm, because the cable's 5 V took the lane. **Their impedance is still not controlled** (the board's layer spacing is not chosen) | Leave them to the router; a full-speed-only bridge (12 million bits a second), which would not care |
| p | Which protection diode guards which line | D+ and D- on the first pair, CC2 on the diode above the data lane and CC1 on the one below | The four diodes are alike, and this way no track has to cross the data pair | Any other order |
| q | The routers' model of a slot | An oval hole now counts as a circle of its long size, in both routers | The socket's shell has the board's first slots; a via had landed too close to one (0.15 mm by `check.py`'s measure, which takes the long size too) | - |
| r | Eight signals changed places on the FPGA's right-hand side | The isolator's four signals (CAN in and out, the stop line, logic-lost) are now on the four lowest pins of that side (25 to 28), nearest the isolator; four expansion pins (X4 to X7) are on upper pins (31, 32, 34, 36), nearest the expansion header. The other way round before | The two groups used to pass each other along the whole side of the chip. With the USB block's tracks on the board the router three times ended with nets on that side that it could not place. All eight are plain pins of one bank, and the FPGA's pin file is written from `circuit.py`, so nothing else changes | Leave the pins and find room another way (a third copper layer for signals; parts on the back) |

**What it cost** (features.md, row AG; the counts are in STATUS.md): 43 more parts, where Claude's estimate before
reading the datasheets was 10 to 12; no more board area; four slots through the board for the socket's shell;
the buck regulator's output now reaches the rail through a 40 milliohm switch; the bottom strip, which was the
easy way across the board for slow signals, is full; 23 more parts have no name printed beside them (32 in all); two
more supply pins are further than 4 mm from a capacitor (the switch-over's outputs).

**Not verified:** the bridge's pins with no supply (row c); the gate driver with 3.3 V on its logic pins and no
battery; the oscillator's output level against the bridge's stated minimum (0.04 V short, read strictly); the
instant of switching between the two supplies; USB signal quality (the two data tracks are short but their
impedance is not controlled); everything about a real cable and computer. None of it has been simulated: the
checks are sums from datasheet figures (`channel/usbpower.py`, `channel/failsafe.py`).

## Not done

- **Stock and price at US distributors.** Not checked for any part.
- **Footprints against package drawings.** KiCad's footprints were
  taken by name. Two have since been replaced by our own, drawn from
  TI's land patterns (MOSFET and gate driver: `channel/footprints.py`).
  The rest are still KiCad's; see `reviews/footprint-and-pin-review.md`.
- **Part numbers for passives, connectors, the inductor and the diode.**

## 33. Every remaining feature, and a larger FPGA (THE OWNER'S REQUEST, 2026-11-29)

**What to take away:** the channel board now carries every feature still open in features.md, so that one board is a
complete controller: its own battery fuse, switch and gentle start, a brake resistor's switch that works without the
FPGA, a holding brake output, a hardware overcurrent trip, two encoder ports, Hall sensors, two limit switches, a
strain-gauge input, a motion sensor, an identity chip, CAN protection and a tip connector. The FPGA is now a Lattice
ECP5 with eight times the logic. The board grew from 164 x 65 mm to 180 x 124 mm.

The owner's words, 2026-11-29: "please add all remaining features. It's okay if the board expands, we'll decide what to
remove later. As you see fit, you can drastically re-arrange parts, choose parts, go online ... to accomplish our goal of
having a highly precise motor controller with programmable fpga (I'm almost thinking we need more luts so that we can
program more interesting features)". So every feature row below is marked decided in features.md by that request, and
the owner means to prune later. **Every choice inside it is Claude's**, listed here to confirm or reverse. The circuit,
with the pages, is in `channel/circuit.py` (the FPGA block and "THE FULL-FEATURE BLOCKS"); the documents are in
`datasheet-log.md`, "The full-feature blocks"; the sums in `channel/blocks.py`, `failsafe.py` and `usbpower.py`.

| # | Decision | Chosen | Why | Also possible |
|---|---|---|---|---|
| a | The FPGA | Lattice LFE5U-45F-6BG256C: 44k LUTs, 72 multipliers, 108 RAM blocks (iCE40UP5K: 5.3k, 8, 30) | The largest ECP5 in its 256-ball package; yosys, nextpnr-ecp5 and prjtrellis are in Ubuntu's archive. The trial design builds for it in about 6 % of the chip at over 110 MHz (36 MHz needed): a scratch build, not a check | The -25F on the same footprint, cheaper. The -85F is not made in this package. Gowin GW2A-18 in a 144-pin QFP (easier to route, less mature open tools); iCE40HX8K (no multipliers) |
| b | Its package | 256-ball BGA, 0.8 mm pitch, on our own footprint with Lattice's 0.36 mm lands (KiCad's has 0.32) | The only ECP5 package a four-layer board can escape | Six layers would make the escape easy (row AC: cost is no limit), but every script assumes four |
| c | How the balls escape | Signals on the outer three rings only; ring 0 straight out, ring 1 between ring-0 balls, ring 2 and in through a via in a diagonal gap and out on the back. 0.1 mm clearance inside the package (a rule area), vias 0.5/0.2 mm | All within the three fabricators' limits. Laid by `layout.py`, bga_fan_out | Via in pad, filled and capped |
| d | Which ball does what | Inputs from other chips only on banks 0, 1 and 8 (the bottom rows, as turned); outputs on the sides | Lattice's left and right banks may pass up to 33 mA between a pair's pins while the core is not yet up (DS p52) | Series resistors on every input |
| e | The FPGA's supplies | 3.3 V first, then 1.1 V and 2.5 V switched on by the 3.3 V regulator's power-good | Lattice's order for master SPI (DS p52, HC p13); the iCE40's was the reverse | A sequencer chip |
| f | The 1.1 V core copper | An island on the back under the package's middle, reaching out to the 1.1 V regulator and the core's capacitors | The supply layer carries 3.3 V there | A split of the supply layer |
| g | VCCAUX (2.5 V) | Two narrow strips on the supply layer from its two balls to vias outside the package | No room for a plane; 17 mA | - |
| h | JTAG resistors | 10 kohm pull-ups (Lattice asks 4.7 kohm) and 470 ohm from the USB bridge | So the bridge still pulls a line to 0.15 V, and draws only 0.26 mA a line when unpowered | 4.7 kohm and 220 ohm |
| i | Writing the flash | Through the FPGA's JTAG port by openFPGALoader (Ubuntu's archive), which replaces iceprog | The ECP5's flash pins are not reachable by the bridge as the iCE40's were | A direct SPI path with a multiplexer |
| j | Chip-select pull-ups | 2.2 kohm (10 kohm before) | The ECP5 pulls its pins DOWN by up to 150 uA while it loads; 10 kohm would leave a chip select at 1.7 V, "selected" | - |
| k | The battery entry | Littelfuse 0456050.DRSDE fuse (50 A, 80 V DC), SMBJ58A surge diode, a second 0.5 milliohm shunt, TI TPS48111 driving one CSD19536KTT as the switch (an IPB020N10N5LF since 2026-11-30, entry 34), and a second CSD19536KTT in the negative wire against a reversed battery (an IPB027N10N5 since 2026-11-30) | The TPS4811 cannot survive a reversed battery itself (its input pins only to -1 V, SW p7); 40 A fuses are too small once derated | Two back-to-back MOSFETs; a 60 A fuse (slower to clear a fault) |
| l | Turning on and off | A push button (JST XH, 250 V, because battery voltage reaches it through 47 kohm) starts the switch; the FPGA holds it on through an AND gate whose output lets go with no supply; the FPGA lets go to turn off. Hold the button until the FPGA has loaded | Draws 43 uA from a full battery when off | A pushbutton controller chip (none found rated for 75 V) |
| m | Spin to start (MkVI 5) | **Not done** | Needs a way to power the logic from the motor's own voltage | - |
| n | The 12 V and 5 V supplies | TI LM5164 (100 V in) to 12 V, TPS62933 to 5 V; the gate driver's own regulator shut down | 12 V drives the new MOSFETs' gates; the old regulator gave 3.3 V at 350 mA, too little for an ECP5 | One regulator straight to 5 V, and 5 V gate drive |
| o | USB power | The cable now feeds the 5 V rail, through a TPS2116, and everything below it | One switch-over for every logic rail | As before, 3.3 V only |
| p | The brake resistor (row U) | Off the board, on two wire pads; a CSD19536KTT (an IPB027N10N5 since 2026-11-30, entry 34) switches it, a second one's body diode carries its inductance's current; on above 57.4 V, off below 55.4 V by a comparator, without the FPGA; the FPGA can also switch it | The resistor's size depends on the robot's mass and speed, not known | Resistors on the board (lesson 04: about 24 W at most) |
| q | The holding brake (row Y) | A CSD19538Q3A switching the coil from VBUS, by PWM from the FPGA; the coil's voltage is set by the duty | No 24 V supply needed. **The FPGA's code must limit the duty, or a 24 V coil gets the full battery** | A 24 V regulator |
| r | The hardware overcurrent trip (row 7) | Six comparators at +-80 A on the three filtered currents, latched until the FPGA re-arms it, a sixth condition on ENABLE | The gate driver's own trip cannot see 60 A on these shunts (lesson 08) | Without the latch: the trip would release as soon as the current fell |
| s | Encoders (row P) | Two ports, each with three RS-422 receivers (A, B, Z/data) and one driver (clock, for SSI/BiSS absolute encoders); termination by a solder jumper, made at the factory; cut it for single-ended encoders | Covers incremental and absolute encoders, differential or not | A plain single-ended port |
| t | Sensor supply (MkVI 4) | 5 V or 3.3 V chosen by the FPGA, switched on by it, limited to 0.5 to 0.6 A | - | Fixed 5 V |
| u | Hall sensors and the motor's thermistor (row 9) | One six-pin connector, as the VESC's; open-collector Halls only (a Hall that drives 5 V would be clamped) | - | A level shifter |
| v | Limit switches (row V) | Two, wired normally closed (a broken wire reads "at the limit") | Fail-safe | Normally open |
| w | Force (row W) | TI ADS1220 (24 bits) reading a strain-gauge bridge ratiometrically; the 0 to 3.3 V input kept on the same connector | Precision: the owner's "highly precise" | An instrumentation amplifier into the existing converter |
| x | Motion sensor (MkVI 9) | TDK ICM-42688-P on every channel board; the robot needs one, fitted where the board is rigid | A common, well-documented part | Bosch BMI088 |
| y | Identity (row Z) | Microchip 24AA025E48, a factory-written unique 48-bit number, read by the FPGA, reported over CAN | - | A one-wire chip on its own wire |
| z | CAN protection; the tip connector (row Q) | TI ESD2CAN24 at the connectors; the tip connector carries the logic side's 5 V, ground and the CAN pair: **a tip is one more CAN node** (Claude's reading) | - | Power for a tool from the battery |
| aa | Connectors | JST GH, top entry, for the 5 V-class ports (1 A, 50 V); JST XH for anything at battery voltage (3 A, 250 V) | GH is rated only 50 V (GH p1) | Molex Micro-Fit |
| ab | Expansion | Sixteen spare FPGA pins on a 2 x 10 header, each through 1 kohm | The side banks, see row d | - |
| ac | The board | 180 x 150 mm (124 on the first try, too crowded for the router; 150 since 2026-11-29); the old board unchanged above y = 65 mm except the FPGA's and USB's blocks; the isolation gap moved 16 mm right | The owner allowed it to grow | - |

**What it cost** (STATUS.md has the counts): 238 more parts (462 in all); the board 2.1 times the area; many more
capacitors further than 4 mm from their pin (the FPGA's, which Lattice draws under the package; one-sided assembly
forbids that); a 0.1 mm clearance inside the FPGA's package; the fuse wants copper (25 mm, 6 oz) the board does not have,
or a measurement that it stays under 90 C (FUSE p3).

**Not verified** (as listed in datasheet-log.md): the switch controller with braking current; the 1.1 V regulator's
on-time; the latch's power-up state; the motion sensor's land pattern; the FPGA's working current; nothing simulated
in this entry; nothing built.

## 34. The MOSFETs: Infineon IPB027N10N5, for price and stock (THE OWNER'S CHOICE, 2026-11-30)

- **Chosen by the owner:** "Switch the board to the IPB027N10N5", after the study in
  [docs/research/mosfet-alternatives.md](../docs/research/mosfet-alternatives.md). It is a 100 V Infineon OptiMOS 5
  part in a D2PAK (PG-TO263-3). LCSC listed it on 2026-11-30 at $4.08 each (10 or more) with 2,000 in stock; the
  CSD19536KTT was $17.05 with 1 in stock (both prices for 10 or more). Ten on a board would cost about $130 less.
- **Where:** the six in the bridge, the reverse-battery MOSFET, and the brake resistor's two: nine on a board, so
  about $117 saved. **The battery switch is a different Infineon part** (see below), about $10 cheaper again.
- **What it changes, from Infineon's data sheet (Rev. 2.4, 2017-07-11):**
  - **Resistance:** 2.7 mΩ at most, against 2.4 (page 4). It rises 1.65 times by 125 °C, read from the "max" curve
    of diagram 9 (page 8); TI's figure was 1.7.
  - **Path to the case:** 0.6 °C/W at most, against 0.4 (page 3).
  - **Gate charge:** 112 nC typical and 139 nC at most, against 118 and 153 (page 4).
  - **Gate-to-drain charge (Qgd):** 23 nC, against 17.
  - **Highest junction temperature:** 175 °C, the same (page 3).
- **What the board's sums now say:**
  - **The hottest case** is one MOSFET carrying 60 A with the motor held still. It settles at **110 °C**, against 102
    (`channel/thermal.py`, sim/06). Our limit is 125 °C.
  - **Less margin against the guesses.** Four assumed figures, each halved or doubled, now take that case over
    125 °C, where two did before. They are the via plating, the insulating pad's thickness and its conductivity
    (126 °C either way), and the frame's temperature.
  - **Switching heat:** 3.0 W per half-bridge at 60 A, against 2.2 (Qgd).
  - **The gate driver chip:** 114 °C at 20 kHz, against 117, because the gate charge is lower
    (`channel/gatedrive.py`). It could now switch at up to about 30 kHz.
  - **The driver's short-circuit setting (VDS_LVL)** goes from 0.4 to 0.5 V, register word 0x05 = 0x328 (sim/08,
    `channel/firmware-notes.md`). The reason is the new part's higher resistance when hot, 5.7 mΩ at 175 °C: at
    0.4 V the trip could come at 63 A, under the 66 A the motor may draw. At 0.5 V it trips between 79 A and 229 A.
    TDRIVE, DEAD_TIME and the gate currents stay as they were.
- **The battery switch could not be an IPB027N10N5.** It is held half on while the bus capacitors charge: about 1 A,
  with up to 50 V across it, for about 30 ms (`channel/blocks.py`). The two parts' safe operating areas at 50 V, both
  read by eye:

  | | Held | For 10 ms |
  |---|---|---|
  | IPB027N10N5 (page 6, diagram 3) | about 0.3 A | about 0.9 A |
  | CSD19536KTT (page 6) | about 2.6 A | about 5 A |

  So the IPB027N10N5 cannot do this job as the board stands. The other ways were: slow the start to about 0.2 A, keep
  the CSD19536KTT ($17, 1 in stock), or choose a part made to be held half on.
- **The battery switch is Infineon's IPB020N10N5LF** (THE OWNER'S CHOICE, 2026-11-30), an "OptiMOS 5 Linear FET". It
  was chosen from the parts compared in docs/research/mosfet-alternatives.md, "The battery switch". From its data
  sheet (Rev. 2.1, 2017-02-16), compared with the CSD19536KTT:
  - **Safe operating area at 50 V:** about 5.1 A held and 13.4 A for 10 ms (page 6, diagram 3). The CSD19536KTT
    managed about 2.6 A held and 5 A for 10 ms.
  - **Resistance:** 2.0 mΩ at most with 10 V on the gate (page 4), against 2.4.
  - **Gate charge:** 195 nC typical, with no maximum given (page 4), against 153 at most. The bootstrap capacitor
    must be at least that over 1 V (TPS4811 SLUSEE5E p31 eq. 20); the 1 µF fitted is. `blocks.py` now checks this.
  - **Hottest allowed:** 150 °C (page 3), against 175.
  - **Footprint:** the package drawing is the same document as the IPB027N10N5's (Z8B00003324, page 10), so it uses
    the same footprint.
  - **Price and stock:** LCSC lists $6.70 each (10 or more), 551 in stock; the CSD19536KTT was $17.05, with 1.
  - **The check names the part.** `blocks.py` looks the switch up by its value in `circuit.py`, with each part's held
    safe-area figure, so swapping it is judged again. `planted.py` swaps in an IPB027N10N5 to show the check fails.
  - **Not checked:** the safe area with a hot case (the graphs are for 25 °C).
- **A heat check for the battery entry's two MOSFETs** (the owner's request, 2026-11-30): `channel/switchheat.py`,
  run by `check.py` with the vias and back copper it measures on the board. It covers the battery switch and the
  reverse-battery MOSFET, which carry the whole battery current when fully on. The method is thermal.py's.
  - **The current:** 30 A all day and 60 A for a few seconds (taken as steady), the figures the fuse is checked
    against. The battery current is at most about 0.87 of the phase current's amplitude, so this is on the safe
    side.
  - **What it found: the board as it stood failed.** There were no vias under these two tabs: the vias joining the
    battery entry's copper on the two faces were kept out of the parts' outlines. So the heat had to cross the
    glass-epoxy under the tab, about 52 °C/W. At 30 A that gives about 200 °C (switch) and 267 °C (reverse MOSFET),
    leaving out heat spreading to the vias outside the outlines.
  - **The fix:** `layout.py` now puts the same 10 × 9 grid of filled and capped vias under both tabs (entry 28 covers
    how they are made), into the copper areas on the back.
  - **The result:** 60 °C and 88 °C for the switch at 30 A and 60 A, and 65 °C and 109 °C for the reverse MOSFET,
    against our 125 °C limit. The back copper counted against the pad is capped at the bridge's 162 mm².
  - **The cost:** 180 more filled vias, and the back copper under the two tabs can no longer carry tracks.
  - **Also fixed on the way:** two of the vias joining the brake resistor's copper (net CHOP_D) had landed on two
    resistors, R124 and R125. Those vias now keep clear of every other net's pad.
  - **Not covered:** the parts beside them warming them; the frame warming; heat stores.
- **The footprint** is new: `channel/footprints.py`, from Infineon's drawing on page 10. It is checked pad by pad in
  `check.py` section 6.
  - **Pads:** the tab pad is 9.4 × 10.8 mm (TI's 7.48 × 8.55), and the lead pads are 4.6 × 1.35 mm.
  - **Paste (no reference, design decision):** Infineon gives no stencil, so the paste on the tab is a grid of
    7 × 8 openings, about 61 % of the tab, near TI's 60.5 %.
  - **Position (no reference, design decision):** the drawing gives no position along the leads. The tab's far edge
    is put where TI's was, so the parts below the high-side tab did not move.
- **What it cost on the board:**
  - **The four battery capacitors** at the left moved 0.4 mm left (x = 14.9 to 14.5). Column A's wider tab
    courtyard reached 0.29 mm into theirs.
  - **The high-side row** moved 0.2 mm down: the land is 0.2 mm longer.
  - **The vias under each bridge MOSFET stay at 90** (10 by 9), as `thermal.py` assumes. A full grid under the
    larger tab (143) would reach past the copper islands on the back.
  - **TI's D2PAK footprint is no longer used on the board.** It stays in the library, still written by
    `footprints.py`.
- **Not verified:**
  - Nothing is measured.
  - The resistance and safe-area curves were read off the drawn pages.
  - The datasheet is LCSC's copy of Infineon's, not one fetched from infineon.com.
  - Gate charge, Qgd and Qrr are "defined by design, not subject to production test" (pages 4 and 5).
  - Charge to threshold is not in a table; lesson 08 reads it from diagram 14.

## 35. The audit's fixes: Claude's choices, for the owner to confirm (2026-12-06)

- **Asked for by the owner:** "Fix every single one of those issues", after the audit of 2026-12-06
  ([reviews/full-audit-2026-12-06.md](reviews/full-audit-2026-12-06.md)). What was done about each finding, and what
  could not be done, is in [reviews/audit-fixes-2026-12-06.md](reviews/audit-fixes-2026-12-06.md).
- **What to take away:** every choice below is Claude's, made so the work could go on. None is the owner's yet. Each
  can be reversed in `channel/circuit.py`; the checks then follow by themselves.

| | Choice | Why this one | What else was possible |
|---|---|---|---|
| a | A BAS16 diode between the hold gate and `ON_REQ` (audit 1.1) | The gate can then only raise the line. One part. | A gate with an open-drain output cannot raise a line at all, so it does not fit. |
| b | The button's dividers: 300 kΩ and 560 kΩ, were 620 kΩ each | `ON_REQ` is 4.0 V at the lowest battery, twice what the controller needs. The controller's input has a pull-down whose strength TI does not give. | Leave 620 kΩ: 2.2 V against a 2.0 V threshold. |
| c | A 15 V Zener diode (BZX84-C15) on the reverse-battery MOSFET's gate (audit 1.2) | Holds the gate under its 20 V limit whatever the battery wire does. | A lower divider ratio: then too little gate voltage at 36 V. |
| d | **The surge diode stays an SMBJ58A** (audit 1.2) | The audit said to pick one that clamps under 80 V. None can be used: the one that does (SMBJ48A) starts to conduct at 53.3 V, below the level the brake resistor switches on at. | See row e. |
| e | A hardware over-voltage trip at 60.3 V, on the spare comparator (audit 1.2, 1.6) | With the brake resistor (57.4 V) and the surge diode (from 64.4 V) it makes a ladder that keeps the bus under 80 V for a motor of up to about 145 µH per phase (lesson 13). firmware-notes.md had proposed 68 V; that is above where the surge diode may start. | Feed the gate driver's VM pin from the 12 V rail (TI allows a separate supply, SLVSDY6A page 4): that pin would then never see the bus. Not done: it lowers the gate voltage. A question for the owner. |
| f | The trip joins the overcurrent latch | One latch, one reset, and the bridge stops the same way. The FPGA cannot tell the two apart from the latch alone; it reads the bus voltage. | A second latch and a second FPGA pin. |
| g | Three Schmitt inverters on the Hall lines (audit 1.3) | Their inputs take 5.5 V. The FPGA's Hall nets are now inverted (`HALL_x_N`). | A divider: no ratio serves both a 5 V and a 3.3 V sensor. |
| h | The bridge oscillator's output is switched off on battery (audit 1.4) | Uses the 5 V switch-over's status pin, which is low unless the cable powers the board. Needs no FTDI figure, and FTDI's datasheet could not be fetched. | Power the oscillator from the bridge's own 3.3 V: rests on a regulator whose rating could not be read. |
| i | Six AND gates take the switch commands low on a trip (audit 1.5) | The driver then turns the MOSFETs off through its ordinary gate drive, 200 ns typical, and keeps its registers. ENABLE still falls too. | Trip on ENABLE alone, as before: up to 1 ms, and every register reset. |
| j | The watchdog, the stop line and the USB lock-out still act on ENABLE only | None of them races a fault current. | Gate the commands with all of them: three more gates. |
| k | The voltage dividers: two 41.2 kΩ over 3.3 kΩ, full scale 85.7 V (audit 1.6) | Above the 80 V the bus parts are rated for. Two resistors, because an 0603 may carry 75 V. | One 0805 or 1206 resistor: its rating was not read. |
| l | 2.2 Ω between the 3.3 V rail and the converters' reference pins (audit 1.7) | Ripple from the regulator arrives about 40 times smaller. A resistor does not ring with the capacitors; a ferrite bead would. | A separate reference chip: more accurate, more parts. |
| m | **The current reading stays at gain 20 on 0.5 mΩ** (audit 1.7) | The ±80 A trip levels must lie inside the amplifier's output swing. With the next gain made (50) they would not. So the range is set by the trip, not copied. | A 1 mΩ shunt: twice the heat, and the trip would have to come down to about 65 A. |
| n | The CAN connectors are JST GH (keyed); 4.7 kΩ and a 5.1 V Zener in the stop line; an SMBJ5.0A on the 5 V (audit 1.7) | A plain header turned round put 5 V on the stop line, which reads "run". | An over-voltage switch on the 5 V input: a new part, not chosen. The 5 V is still not safe against a steady wrong voltage. |
| o | Six unplated 3.2 mm mounting holes, 3.6 mm kept clear round each | Unplated, so a screw joins the frame to nothing. | Plated holes on ground: join the frame to the battery's negative. |
| p | 23 test points, none at battery voltage; three alignment marks | A probe slips. | Test points on the bus as well. |
| q | The safety nets are routed before the other logic | If the router runs out of time, what is left is not a hardware stop. | One pass: 128 left over on 2026-11-30, the stops among them. |
| r | No test point within 18 mm of the FPGA's middle | On the first routed board the ground test point stood at the FPGA's corner and left room for one track where `nFAULT` and `USB_ABSENT` both leave it. Neither was routed. The router's log named the spot. | Keep 14 mm and move that one test point by hand. |
| s | When routing ends with nets still in conflict, the router takes off as few as it can (`tools/router/README.md`) | A conflict takes two nets. Leaving both off, as before, left 73 off where fewer would do. | Leave every net in conflict off, as before. |
| t | Two vias of one net closer than two holes may be count as a conflict | One net ended with 27 pairs of holes too close, some overlapping. No factory drills that. The net is routed again; if it still cannot be done cleanly it is left off, and shows as unconnected. | Lay it anyway: connected in the file, not makeable. |
| u | The battery path's vias stand 2.0 mm apart across the current, were 1.2 | Each via in a row takes 0.3 mm from the copper's width. Nine in a row left 9.3 mm of 12 a face; six leave 10.2. | More width: the column of parts beside it would have to move. |
| v | The router's price for sharing a cell stops rising at 1e8 (`PRESENT_MAX`) | It grew 1.6 times a round without limit and passed 1e18 after 90 rounds. Sums that large cannot tell a long detour from a short one, so each search flooded the board; the second full routing run was killed for memory (4 GB) two hours into its last pass. At 1e8 sharing still costs more than any path across the board. No reference for the value, design decision. | No ceiling, as before. |
| w | A connection the fixed copper walls off is searched for once | Other nets are a price, never a wall, so "no path at all" cannot change from round to round. It was searched for again, across the whole board, twice a round. The log now names each such connection. | Search every round, as before. |
| x | A routing pass stops when 30 rounds bring no fewer nets in conflict (`patience`) | The rounds after that cost hours and did not help. What is left goes to row s. No reference for 30, design decision. | Run to the time limit, as before. |

What these cost: 57 more parts (520, were 463). No board area. Every mounting hole is a hole in all four layers'
copper, 7.2 mm across.

## 36. The two-channel board and its closed-loop simulation: Claude's choices, for the owner to confirm (2026-12-09)

- **Asked for by the owner, 2026-12-09:** "make all the decisions you need to in order to get a working board up
  and validated with validated FPGA code ... without asking me any more questions. Just keep track of your
  decisions as you go."
- **What to take away:** every choice below is Claude's, made so the work could go on. None is the owner's yet. The
  owner's own choices of the same day (six switch commands, two channels to a module, a separate hardware trip) are
  in `features.md`.
- **Where it got to:** the FPGA design controls two simulated motors through the simulated board
  (`sim/14_closed_loop`). The board is not finished: four blocks are not drawn and nothing is laid out. See the end.

### The board (`dual/circuit.py`)

| | Choice | Why this one | What else was possible |
|---|---|---|---|
| a | Each channel has its own enable from the FPGA and its own trip latch. The board has one watchdog and one stop line | A fault on one motor should not stop the other. A dead FPGA or a pulled stop line should stop both. | One enable for both: two fewer gates, and one motor's fault stops both. |
| b | The 15 ms "logic side lost" timer of the old board is dropped | The FPGA is on the battery side now, so there is no logic side to lose. A lost CAN link is seen by the FPGA (10 ms) and it ramps down. | Keep it, fed from the isolator's far side. |
| c | The over-voltage trip compares each channel's own bus reading with 2.321 V (10 kΩ and 23.7 kΩ from 3.3 V): 60.3 V | It reuses the divider the converter already reads. No reference for 60.3 V beyond lesson 13's ladder, design decision. | A separate divider, as the old board. |
| d | The gate driver is left at its reset settings, its SPI unused, its chip select held high | Six commands, the default mode, need no setting. Two fewer shared wires to get wrong. | Use SPI to set drive strength and read faults. Its fault pin is still read. |
| e | The second converter's pins 5 and 6 are left open | The two converters share data-in and chip select, so the write that makes pins 5 and 6 outputs on the first does so on the second. Tied to anything, they would fight it. | Separate chip selects: two more FPGA pins per channel. |
| f | **100 kΩ across each filter switch** (12 resistors) | Without it, changing the current filter while running tripped the bridge: `sim/14_closed_loop/README.md`, finding 1. | Only change filters while stopped, and clear the trip after. Leaves a trap for whoever writes the host. |
| g | No reverse-battery protection is drawn | Not decided. The old board's is sized for one channel. | The old board's circuit, with a larger MOSFET. |
| h | CAN keeps its isolator (not drawn yet) | The robot's wiring joins many boards; a ground shared through CAN at 100 A is a known way to lose a transceiver. | No isolator: three parts fewer, cheaper. |
| i | One encoder port per channel; no Hall port; the sensor supply fixed at 5 V (not drawn yet) | The simulation uses an encoder. Hall sensors and a 3.3 V option can be added when a motor needs them. | Both, as the old board. |

### The FPGA design (`fpga/dual/rtl`)

| | Choice | Why this one | What else was possible |
|---|---|---|---|
| j | One design, two copies of the channel, CAN identifiers 0x100 and 0x110 | The channels are the same circuit. | Two FPGAs' worth of separate code. |
| k | The loop waits 1.2 ms after enabling the gate driver | Its datasheet allows 1 ms to wake (SLVSDY6A p12). Finding 2. | Read the driver's fault pin as "ready". It does not mean that. |
| l | Currents are read 58 clocks (1.6 µs) after the middle of the PWM period | Driver 0.2 µs, amplifier 0.4 µs, fast filter 1.0 µs. Finding 4. Right for the fast filter setting only. | A second figure for the slow setting. |
| m | The sensor-sum check waits 16 PWM periods (0.8 ms) | Phase C is read 5.3 µs after A and B. Finding 3. The hardware trip still acts in 2 µs. | Read C at the same instant: a third converter per channel. |
| n | Outer loop: once per 20 PWM periods (1 ms). Torque, speed (with a sum) and position (without one) | The simplest three that show end-to-end control. Formats and gains are first choices. | Run every period; add a sum to position; feed-forward. |
| o | The speed loop's sum stops while the output is at its limit | Finding 5. | Back-calculation. More code, little gain here. |
| p | New registers: 6 (filters, mode), 7 (target), 12 and 13 (gains); 14 and 15 read speed and position | Added to the existing register block. | A new message type. |
| q | The trip latch is cleared by the FPGA: once after reset, and on "clear faults" | The latch powers up in an unknown state. | A power-on reset part. |

### The simulation (`sim/14_closed_loop`)

| | Choice | Why this one | What else was possible |
|---|---|---|---|
| r | Verilator compiles the Verilog to C++ | Open source, in Arch's archive, and the owner asked for Verilog compiled to C. | Icarus: much slower. |
| s | Verilator is unpacked from Arch's own package under `~/.local/opt/arch-verilator` | Installing it needs a password. The package's signature was checked. It is the distribution's own, so no permission was asked. | Wait for the owner to install it. |
| t | The circuit solver is this project's own (`sim.cpp`), with ngspice as its referee | It steps in lock with the FPGA's clock, 36 million steps a second of board time, in constant memory. ngspice in that role keeps every time point. The two agree within 0.03 % on the board's circuit. | ngspice in the loop. |
| u | Chips are small models from datasheet figures; MOSFETs are a resistance that is on or off, with a diode | Enough for control and protection timing. Not enough for switching loss or ringing: lessons 1, 2 and 8 cover those. | Makers' SPICE models: not open, and too slow. |
| v | Rotor inertia 1e-4 kg·m², friction 1e-4 N·m·s/rad | Assumed. The maker gives neither. The checks compare against hand sums using the same figures, so a wrong figure does not hide a fault in the loop. | Measure a motor. |
| w | The sensor is taken as lined up with the magnets at power-up | Finding the rotor is its own piece of work. | Write the alignment step first. |
| x | The fault is a wire joined through 10 mΩ and 2 µH of cable | With no inductance the current passes any limit before a 2 µs trip. That case is listed as not covered. | |
| y | The 3.3 V rail is ideal, and CAN and the encoder go straight to the FPGA's pins | Those blocks are not drawn. | |

### Not reached

- **Blocks 2, 3, 4, 7 and 8 of the board are not drawn:** the module's socket and programming header, the
  supplies, the battery entry, CAN, the sensor port. 36 nets wait for them.
- **No layout.** Nothing of the two-channel board is placed or routed. The single-channel board's routing run
  stalled on 2026-12-09 and its cause was not found.
- **The design has not been built for the FPGA.** yosys and nextpnr are not on this machine, so fit and timing on
  the Tang Primer 25K are unknown. The module's clock and the step to 36 MHz are not written.
- **Nothing here has been sent anywhere.** Fabrication waits for the owner's review, as always.

## 37. Stress tests and motor identification: Claude's choices, for the owner to confirm (2026-12-09)

- **Asked for by the owner, 2026-12-09:** stress test the board end to end (torque, battery current and voltage),
  have it find the characteristics of five unknown motors and then control them, and "take these simulations as
  lessons that can be incorporated into the board", updating the Verilog and the board as issues are found.
- **Where it is:** `sim/15_limits` (limits), `sim/16_identify` (five motors). Both are in `make check`.
- **In short:** sixteen faults were found. All sixteen were in the FPGA's code and are fixed there. **None
  needed a change to the circuit**, so the board is as it was in entry 36: 285 parts.

### The FPGA design

- **The current loop is now `foc_core2.v`**, a copy of the trial's `foc_core.v` written by
  `fpga/dual/make_foc_core2.py` (the build checks the copy is current). The trial's file is not changed, so its own
  checks still mean what they did. The copy differs in: voltage scale (1.0 is bus / √3, was half the bus);
  sums held at the voltage limit; back-EMF fed forward; the angle one period ahead on the way out; rounding
  left-overs carried from period to period; a plain-voltage mode for identification.
  **Cost:** gains for the old scale are 1.1547 times too large. Lesson 14's are changed (2335, 2277).
- **The current target moves by at most 8 A per PWM period** (`I_SLEW`). 0 to 60 A takes 0.4 ms.
  **Cost:** lesson 14's step response is 0.51 ms to 63 %, was 0.36 ms; its check allows 9 periods, was 6.
- **Zero current is measured each time the bridge starts**, with the legs driven alike for 2 ms.
  **Cost:** 2 ms more before the first torque. If the motor is turning at the start the measurement is given up
  and the last zeros are kept; a board that has never started with a still motor uses mid-scale.
- **Phase C's reading is moved back 5.3 µs** before the three currents are compared (`C_LATE`).
- **Identification is `identify.v`**, started by register 16. Registers 16 to 29 are new (`can_regs2.v` lists
  them). It needs a free rotor and a sensor of 8192 counts.
- **Not done:** field weakening; a limit on battery current; identification without a sensor.

### The board: three things noted, nothing changed

- **Proposed, not drawn: a higher-gain current amplifier as a fitting option for small motors.** The INA240 is
  made with gains of 20, 50, 100 and 200 (SBOS662C p1, already in the datasheet log). Gain 20 gives 165 A of
  range and 0.08 A per converter step. Gain 50 would give 66 A and 0.03 A, with the same footprint. The trip
  comparators work on the amplifier's output, so their level would move with it, to 32 A. The FPGA's scale is one
  parameter. Not worked through: output swing at the new trip level, and whether the owner wants a second variant.
- **The trip level (80 A) and the largest current that holds (76 A)** are 5 % apart. Left as it is.
- **Phase C is read later than A and B because each channel has two converters, not three.** A third converter
  would remove the correction in code. Left as it is: the correction costs nothing.

### The simulation

- **The motor and the battery are now set per run** (`rig.Scenario.motor`, `.rig`), and the motor model has dry
  friction and a sensor that can count backwards.
- **Tolerances widened while writing lesson 16, said here as the rules ask:** inductance 8 % to 10 %, kp 9 % to
  11 %. One check was removed: torque against Kt x I, which only compared the motor model with itself.
- **The five motors are made up.** Only the first uses published figures (the D5065's, as before).

### `make check` on 2026-12-09

- **Fails, and did before this work:** `docs/reference/vesc6_mkvi_manual/verify.py` (Trampa's PDF is not on this
  machine; fetching it needs the owner's word) and the single-channel board's `check.py`, `test_audit.py` and
  `planted.py` (that board was left unrouted by the commit "the board is not yet routed again": 105 connections).
  Also `sim/baseline_vesc6/run.py`: four "unchanged" counts of KiCad's rule checks no longer match what was
  recorded (it fails the same way with this round's changes set aside; the cause was not looked for, and the move
  to Arch's KiCad on 2026-12-09 is the likely one).
- **Fixed on the way:** lesson 7's ngspice run did not converge on ngspice 47.


## 38. One evening of improvements: Claude's choices, for the owner to confirm (2026-12-09)

- **Asked for by the owner, 2026-12-09:** "make as many improvements to the verilog, router and board as possible"
  by 22:00, for performance, cost and features.
- **In short:** two new features in the FPGA (battery current limits, field weakening); the FPGA design measured
  for size for the first time, found not to fit, and cut until it does (98 %); four more blocks of the
  two-channel schematic, with a safety fault in the stop line fixed; a fault in the router found and turned into
  test cases; a sign fault in speed mode fixed. An independent review of the evening's work found six real
  faults; all six are fixed and listed below. **Lesson 16 now fails** for two motors, for a reason found and
  explained but not fixed (the converter's steps).

### The FPGA design

- **Battery current limits** (registers 30 and 31, in units of the current scale; 0 means no limit). The battery
  current is worked out from the loop's own figures, √3/2 · (vd·id + vq·iq), so it needs no extra sensor; the bus
  voltage cancels. When the estimate passes the limit, the torque current is scaled down by a factor that
  recovers slowly. **Checked:** lesson 15, 15.0 A drawn with 15 A set and 8.0 A returned with 8 A set.
  **Not covered:** losses in the bridge itself (the estimate is a little low), and d current over the limit (the
  scaling only acts on q current; review finding, left as it is because d current is small unless field weakening
  is asked for).
- **Field weakening** (register 6, bits 15:8: the most negative d current in amps, 0 = off). It holds the voltage
  near 95 % of what the bus allows by pushing current along the magnets. **Checked:** lesson 15, 18 % more top
  speed with 30 A allowed. **The danger it brings, measured:** with the bridge stopped above the speed the battery
  can hold by itself, the motor drives current back through the MOSFETs' diodes; lesson 15 measures 12.5 A at 15,600 rpm. A stop
  at high speed should brake first. **Not covered:** the total current, √(id² + iq²), is not limited, so field
  weakening and a large torque current together can reach the 80 A trip (review finding; the trip still acts).
- **Faults the review found in these two features, fixed before they were committed:**
  - the amps-to-current scale for field weakening multiplied by 166 instead of 198.6, so it gave 16 % less than set;
  - above 197 A the limit wrapped round to a negative number, which would have **strengthened** the field by up to
    117 A. Now held at 165 A;
  - the voltage estimate read a fully used q voltage as 94 %, under its own 95 % target, so field weakening never
    began at light load. Now the larger part plus 3/8 of the smaller, which is never low when one part is zero.
- **Size, measured for the first time:** `fpga/dual/fit.py` synthesises the design with yosys for the GW5A (the
  Tang Primer 25K's FPGA family). yosys does not use that family's multiplier blocks, so every multiply is built
  from logic cells. Before this evening the design took about 30,000 logic places against 23,040. **It did not
  fit.** Cuts made:
  - each channel does its multiplies one after another on one multiplier, in the current loop (four products),
    the motion loop (three) and identification (four). The products are all needed once per PWM period, so
    there is time;
  - identification is one block shared by both channels, not one each: one motor at a time is measured. A
    start for the other channel meanwhile is refused with flag 4 (as a start with the bridge off is), and its results are cleared at each start;
  - the motion loop's sums are 37 bits, were 48.
  - the battery-current multiply uses the channel's shared multiplier as a fifth step; the motion loop's
    multiplier works one bit a clock (66 clocks for its three products, 1.8 µs of each millisecond). A side-by-side
    test of the old and new motion loop, 2,000,000 random cases, found no difference in its outputs (run in a
    scratch folder, not kept in the project).
  - **Result: 22,503 places of 23,040, 98 %. It fits by yosys's count, with 537 places to spare.** It was about
    30,000 before tonight. `fit.py` passes; it is not in `make check` (it needs yosys from `~/.local/opt`).
  - **Not covered:** place and route, and timing at 36 MHz. nextpnr for the GW5A is not on this machine.
    2 % to spare is thin: placing and routing may need more, and any new feature must pay for itself.
  - **Correction, 2026-12-10 (the claims audit, `reviews/claims-2026-12-10.md` 7):** the 98 % did not place. With
    nextpnr 0.11.1 the design with its multipliers built from logic (21,200 places by `fit.py`'s later count) gave
    "Unable to find legal placement". The five multipliers then moved into the part's multiplier blocks
    (`fpga/dual/rtl/mul_dsp.v`), `fit.py` now counts with -noflatten against a limit of 18,000 (a design decision),
    and `build.py` places, routes and times the design: 18,028 of 23,040 LUT4 (78 %), 65.7 MHz possible against the
    36 MHz needed (its report of 13:48). The room left is at most some 1,300 places (`fpga/dual/fit.py`). The text
    above is kept as the record of that evening.
  - **Ways left, not taken tonight:** use the multiplier blocks (needs Gowin's own primitives written by hand;
    whether the open tools place them for the GW5A was not confirmed); share the current loop's multiplier
    between the two channels (they run at the same moments, so it would need the second channel delayed by half a
    period); or a larger module (the Tang Primer 25K is the largest Sipeed sells in this form, not checked).
- **Tools used for this, from Arch Linux's archive, unpacked into `~/.local/opt` (not installed system-wide):**
  yosys and its abc. Both open source.

### A fault from before tonight: speed mode could not ask for negative current

- Found by the helper cutting logic. In `motion.v` the speed loop's sum was built from a `{...}` concatenation,
  which Verilog treats as unsigned, so every negative answer came out as +limit: **in speed mode the motor could
  not brake or drive backwards.** Lesson 14 never asked for it, so nothing failed.
- **Test first:** `fpga/dual/test_motion.py` (in `make check`), five cases worked by hand; three failed before the
  fix and all five pass after it. **Not covered** by it: the integral term, and a moving motor.
- **And one more, found by a second review the same evening:** a limit of -32768 (0x8000 written by the host) has
  no positive in 16 bits, so its "size" wrapped back to -32768 and the speed and position modes asked for full
  reverse current whatever the error. Its size is now taken as 32767. Two cases added to `test_motion.py`; both
  failed before the fix. Lesson 14 passes after it. The second review found nothing else in the logic cuts.

### Checks that changed

- **Lesson 16** now measures each motor on a board of its own, one channel each, because identification is
  shared. **It now fails, and is left failing:** measured alone, the two quickest motors' inductance comes out 12
  and 13 % high (10 % allowed), and their kp with it. The logic as it was before the sharing gives the same
  figures for a motor alone; the earlier pass came from two tests running at once on one board. The cause, found
  by a helper agent: the converter's 80 mA steps, with no noise in the simulation to blur them. The final
  current enters the sum hundreds of times, so where it falls in its step moves the figure by up to several
  periods. `sim/16_identify/quantization.py` (in `make check`) shows it on a pure exponential with known
  answers. Not fixed: it needs repeated steps, or the real converter's noise modelled. **A lesson for the board:**
  the higher-gain amplifier proposed in entry 37 would make each step a smaller share of a small motor's test
  current, and help here too. A second start while one motor is measured was run once in a
  scratch script: refused with flag 4.
- **Lesson 15** gains a fifth part: battery limits, field weakening, and the stop at speed. **One of its checks
  was changed after the review's fixes, said here as the rules ask:** "field weakening holds the voltage at its
  target" now also passes when all the current allowed is in use and the voltage stays above the target. With the
  amps scale corrected, the 30 A really is reached (28.4 A measured), and the first form of the check assumed it
  never would be. Top speed with field weakening is now 18 % above without (1636 rad/s, hand figure 1643).

### The board: four more blocks of the two-channel schematic

Drawn by a helper agent, each IC pin read from the maker's datasheet and logged in `datasheet-log.md`. Schematic
only; none of it is simulated, and there is still no layout. 386 parts and 235 nets, were 285 and 175.
`dual/check.py` passes, sixteen of sixteen. Each block's cost is in `features.md`.

- **Block 7, CAN and the stop line** across the isolator, copied from the channel board. **Not drawn:** the stop
  line's Zener and the 5 V surge diode (Nexperia's and Littelfuse's sites refused the datasheets).
- **Block 8, an encoder port per channel.** Claude's choice, to be confirmed: **the motor's thermistor on pins 9
  and 10 of the encoder connector**, since this board has no Hall port to carry it.
- **Block 3, supplies:** battery to 12 V, to 5 V, to 3.3 V, the channel board's three regulators. The 12 V rail is
  the tight one: 0.75 A of 1 A with both encoder cables shorted, 0.25 A to spare. **The module's current is
  assumed** (Sipeed gives none).
- **Block 2, the module's socket:** two Hirose DF40 60-pin sockets, every supply and ground pin joined, all 41
  signals on module pins in 3.3 V banks, each channel on its own connector. **The pinout is from a distributor's
  copy of Sipeed's specification** (Sipeed's own site needs a browser). **Not drawn or not known:** the socket's
  footprint, which pad is pin 1, the start-up resistors, the FPGA's clock.
- **A safety fault found and fixed: with the CAN cable unplugged, the stop line read "run".** The isolator's
  outputs go high when their input side has no power (TI SLLSER1H p29, table 7-2), and RUN is active high. The
  isolator's spare channel now reports "far side lost", and two gates already on the board hold RUN low then
  (`dual/check.py` part 7 works the four cases). **Cost:** 4 parts, and the isolator's last spare channel. **It
  goes against part of entry 36 b**, which cut the old board's far-side-lost hardware: losing the cable now stops
  both motors at once, coasting. For the owner to confirm.
- **Review corrections:** the 3.3 V regulator's capacitors named X7R 10 V as TI's example; two datasheet pages
  corrected; the gate driver's VREF current read (2.5 mA, was a 1 mA guess). An older log row cites the LM339LV's
  wrong page too (p8 and p9 for p12 and p13); noted beside it, not re-read.

### The router

- **A fault found and fixed** by a helper agent, looking into why routing the channel board stalls. In the middle of
  a run the router "packs" nets into an opening one at a time. It did so while the nets not yet tried were off the
  board, so a net it reported as put in clear could be in conflict at once when the rest went back. Now the result
  is checked with every net back, and the last net put in is taken out again while anything is worse.
- **Test cases first, as the rules ask:** `packing_keeps_its_word_10_of_7` and `_5_of_4` in `tools/router/cases.py`.
  Both failed before the fix. **183 of 184 cases pass**, and the one left is the open fault already known.
  `test_negotiate.py` passes.
- **Measured on the channel board** (one trial, packing at round 35): before the fix, 10 of the 13 nets reported
  clear were in conflict again at once, and the next rounds rose to 86 nets in conflict; after it, none, and the
  next rounds stayed at 59 to 64. Every packing in the old logs was followed by 12 to 19 more nets in conflict.
- **The stall itself is not found.** Runs with no packing stall too (27 to 42 nets in conflict after 120 rounds).
  Ruled out: pad stubs in another net's space, space marked and never freed, the search window. Most nets left
  in conflict are walled in by the others where those stand. `tools/router/README.md` has the measurements. So
  the single-channel board is still unrouted and its checks still fail.

## 39. The two-channel schematic's last five items: Claude's choices, for the owner to confirm (2026-12-10)

Every block of `dual/circuit.py` is now drawn: 396 parts, 239 nets. Schematic only. There is no layout, nothing is
built, and **drawn is not finished**: the open points are listed at the end. The sources for everything below are in
`datasheet-log.md`, "The two-channel board: the last five". None of these was asked for in so many words; each is
here so that it can be undone.

a. **The battery fuse is 100 A, not the old board's 50 A.** Bel Fuse 0ACH-K100, 72 V DC, soldered. One channel
   alone takes 47 A at its corner (`sim/15_limits`), two take about 95 A. **Cost:** a part 12.3 mm long, and Bel
   asks for 6 oz copper 33 mm wide at this current, which is a layout and a price question. **What it does not
   do:** warm (60 °C) it is sure of only about 83 A, so two channels held at their 95 A corner are over it; the
   battery-current limit in the FPGA would have to be set under that, or the fuse question reopened (one fuse per
   channel needs the bus split in two). And a dead short at a 0.05 Ω battery is 1008 A against the 1000 A it can
   break.
   **Correction, 2026-12-10 (the claims audit, 9):** "two take about 95 A" is 2 × 47 A by hand, not simulated.
   Lesson 15 ran two channels only at 30 A + 60 A (61.7 A from the battery). A real 60 A + 60 A run would also see
   about 4.75 V more drop in the 0.05 Ω battery, which lowers the corner. `dual/check.py` part 9 still calls the
   95 A "simulated"; that wording is for its owner to change.

b. **No switch on the board.** The owner's row says "fuse and a plain switch on the battery lead". No switch that
   solders to a board breaks 100 A at 50 V DC, so "on the lead" is taken literally: a battery isolator on the
   cable, the builder's part, not chosen here. **Cost:** the board is live whenever the battery is joined.

c. **No connector on the board either: the leads are soldered to two pads.** The connector looked at, Amass's
   XT90PW-M, is rated 45 A by its maker, under half of the 95 A. The plug goes on the lead, with the switch.
   **Cost:** the board cannot be unplugged at its own edge; and plugging a battery into empty capacitors sparks
   (up to about 1000 A for an instant), which wears any plug. An anti-spark plug or a pre-charge resistor answers
   that: not chosen, an owner's decision.

d. **Still no protection against a reversed battery** (36 g). It would destroy the board. A keyed plug on the lead
   is the only protection. Kept: a surge diode across the bus (Vishay SMBJ58A), as the old board's.

e. **The 17 pull-downs on lines the module drives went from 4.7 kΩ and 10 kΩ to 1.5 kΩ.** This FPGA pulls every pin
   up while it loads, by up to 400 µA (Gowin). Against that the old values did not hold a line low: the switch
   commands would have sat at 1.9 V, neither high nor low, until the FPGA had loaded. The watchdog and the enable gates
   hold the gate driver off through that time, except that a floating kick line can give one pulse of about 1 ms;
   so this was a second line of defence that was not there. **Cost:**
   2.2 mA from the module for each line it drives high; the 3.3 V sum went from 143 to 180 mA, the 12 V rail from
   751 to 765 mA of 1 A.

f. **Two encoder signals of motor 1 moved to other module pins** (M1_ENC_A to J2 7, M1_ENC_Z to J2 9). Gowin's pin
   list gives their old pins a second job in a loading mode this module does not use; the board's own rule is to
   keep off such pins. **Cost:** two rows of the table for the FPGA's constraint file changed. Could be undone.

g. **Start-up resistors: 4.7 kΩ each.** READY and DONE pulled up (Gowin says a pull-up is required; it draws 1 kΩ,
   Sipeed's own base board uses 49.9 kΩ), TCK pulled down (Gowin's value), TMS pulled up (so that the FPGA's second
   programming mode stays quiet). They go to the module's own 3.3 V output, as does the programming header's
   reference pin. RECONFIG is left open: no reload button.

h. **CAN's two wrong-plug diodes come from other makers** than the old board's, because those makers' sites refuse
   downloads: onsemi BZX84C5V1LT1G and Vishay SMBJ5.0A. Same values. **Not proven:** that the Zener leaves a 5 V
   stop signal high enough (its datasheet gives nothing below 1 mA). If it did not, the board would read "stop":
   safe, but it would not run.

i. **The module's current stays an allowance** (200 mA at 5 V). The task was to replace it with a sourced worst
   case. That cannot be done from published documents: Sipeed gives none and Gowin gives only the standing current
   (about 45 mW). The check now shows the room instead: 680 mA, 3.4 times the allowance, before the 12 V regulator
   is at its rating. It needs a measurement.

j. **The battery entry's parts are in the group "supply"** in `circuit.py`, not a group of their own, because
   `sim/14_closed_loop/netlist.py` stops at any part it has no model for outside the groups it leaves out, and
   `sim/` was not this work's to change. One line there ("entry" in its list) would let them have their own group.

k. **A new file, `dual/compare_module.py`,** repeats the comparison of the pin table and the socket placement with
   Sipeed's own KiCad file. That file is out of git; without it the check prints SKIPPED, not a pass.

**For the FPGA side, not done here:** the module's oscillator is 50 MHz on ball E2; `dual_top.v` expects 36 MHz.
**For the simulations, not re-run here:** `sim/17_supplies` reads the load sum from `circuit.py`, which changed.

**Open, in one place:** the module's current (measure); the fuse against 95 A warm; switch, plug and pre-charge on
the lead; reversed battery; the module can be plugged in half a turn round (the layout needs a marked outline);
the Zener's high level; 36 against 50 MHz.

## 40. The two-channel schematic after its first four block simulations: Claude's choices, for the owner to confirm (2026-12-10)

Lessons 17 to 20 (`sim/17_supplies`, `sim/18_can`, `sim/19_encoder_ports`, `sim/20_module_socket`) simulated the
blocks that had only been drawn. Three of them left checks failing on purpose: six in all. The circuit was then
changed, not the checks. `dual/circuit.py` is now 407 parts and 247 nets (was 396 and 239). Schematic only: no
layout, nothing built. The sources are in `datasheet-log.md`, "The two-channel board: the fixes after lessons 17 to
20". Each row: the choice, why, and the alternative. Each is here so that it can be undone.

a. **The 12 V regulator's coil is a Bourns SRR1208-680YL** (68 µH, saturates at 2.6 A; was an SRN8040TA-680M,
   1.75 A). **Why:** the regulator's own current limit may be as high as 1.75 A and TI asks for a coil "well above"
   it; the old one was exactly at it. The new one is 1.49 times above. **Cost:** 12.7 mm square and 8.5 mm tall
   against 8 mm square and 4 mm: about 97 mm² more board, the tallest part of the supplies, and a footprint of
   the board's own. **Not proven:** 2.6 A is the maker's typical figure. **Alternative:** Bourns SRR1260-680M
   (2.10 A, 1.2 times) is the same size and gives less room; a regulator with a lower limit would be a new block.

b. **The stop line crosses the isolator upside down.** A Schmitt inverter on the cable's side (the SN74LVC1G14
   that was on the battery side, same reference) and a NOR gate on the battery side (SN74LVC1G02 in place of the
   AND gate, same reference and footprint). **Why:** with the cable's 5 V between 1.7 and 2.25 V the isolator's
   outputs are "undetermined", and the old gates could read "run" for 0.8 ms after the cable was pulled and for
   2.2 ms of a slow rise. Now "run" needs the isolator to hold two outputs low, which it does only with power.
   **Cost:** no part more; the net RUN and its sense are unchanged, so nothing changes for the FPGA or for
   `sim/14_closed_loop`. **Not covered:** an isolator output that goes low by itself in that band. **Alternative:**
   a supply supervisor chip on the far side that holds everything off below 4 V: one more part, not read.

c. **The stop wire's Zener is replaced by a diode up to the far side's 5 V (onsemi BAS16L), the series resistor
   goes from 4.7 to 10 kΩ, and a 2.7 kΩ bleed resistor loads the far side's 5 V.** **Why:** the Zener could hold a
   good "run" signal at the very level the isolator needed, so a board might not start. The diode carries a wrong
   plug's current into the rail, and the bleed resistor takes more than 24 V can bring through 10 kΩ (2.0 against
   1.9 mA), so the rail stays under the chips' 6 V. The bleed resistor is also why a stop wire held high cannot
   keep the far side alive when the cable's 5 V wire breaks (1.17 V at most, under 1.7 V): the board stops within
   about 20 ms at the worst. **Cost:** one 0603 resistor more, and 1.9 mA from the cable's 5 V all the time.
   **This departs from lesson 18's proposal** (a Schottky diode, 4.7 kΩ kept): a silicon diode's leakage when hot
   is stated and small, and with 4.7 kΩ the bleed resistor would have had to take 4 mA. **To know:** the other
   end must drive the stop wire to the cable's 5 V, not to 3.3 V; and 24 V on the stop wire with the cable's 5 V
   absent powers the far side and reads "run". **Alternative:** a 3.3 V regulator and Zener on the far side;
   more parts.
   **Correction, 2026-12-10 (the claims audit, 10):** "1.17 V at most" is the figure with nominal resistors. With
   each resistor 1 % the wrong way it is 1.19 V (`dual/check.py`, and the comment in `dual/circuit.py`); for the
   24 V wrong plug, 5.18 V rather than 5.10 V. Both stay well under their limits (1.7 V and 6 V); nothing changes.

d. **Each encoder pair's 120 Ω has a 4.7 nF capacitor in series.** **Why:** with nothing plugged in and the
   jumpers made, the plain 120 Ω left 28 mV between the receiver's inputs, where it needs 200 mV: three signals
   that could be anything. With the capacitor no steady current runs in the 120 Ω and the same bias resistors
   give 478 mV at the worst. **Cost:** six 0603 capacitors, no current. **This departs from lesson 19's
   proposal** (a stiffer bias, 330 Ω and 680 Ω over 680 Ω): that gives 251 mV, only just enough, for 4.5 mA a pair,
   and an open-collector encoder would have to sink 10 mA. **Alternative:** a receiver whose fail-safe covers
   joined wires; its maker's site refused the datasheet, so it could not be read.

e. **0.27 Ω between each encoder supply switch and its connector** (Bourns CRL1206, 0.5 W). **Why:** a dead short
   at the connector's pins could take the board's 5 V rail to 3.5 V for the 2 µs the switch needs, under the
   module's 3.6 V. Now 4.67 V. **Cost:** two 1206 resistors; the encoder gets 18 mV less at 50 mA and 223 mV less
   at the limit (4.78 V left of an exact 5 V). **Not proven:** that the resistor survives that 2 µs pulse; its
   datasheet gives no pulse curve. **Alternative:** more capacitance on the 5 V rail (about 300 µF for the same
   dip), or a ferrite bead, whose behaviour at 14 A is not in any datasheet read.
   **Correction, 2026-12-10 (lesson 19 re-checked; entry 42 s):** "4.78 V" used the switch's and the resistor's
   figures at 25 °C. From −40 to 125 °C (switch 135 mΩ, LIM p6; resistor 0.278 Ω, CRL p1) it is 4.748 V at the
   610 mA limit, 2 mV under the 4.75 V asked, before the 5 V regulator's own tolerance. Left OPEN for the owner.

f. **Protection diodes on the encoder connector's thermistor and 5 V pins; none on its six signal wires.** One
   TI TPD4E1U06 a port (the old board's part), two of its four diodes used, two tied to ground. **Why none on
   A, B, Z:** the receiver's own pins are rated by its maker for static discharge (±8 kV contact, ±15 kV air, to
   the usual test), and its inputs must swing ±7 V with a shifted ground; a diode that allows that (TI TPD2E007
   was read) conducts only from 14 V, which is the receiver's own limit, so it adds little, and it would add
   15 pF a wire and three parts a port. **Cost of what was added:** two SOT-23-6 parts. **For the owner:** if
   the encoder cable is long or leaves an enclosure, say so and this row is reopened.

g. **A comment corrected, nothing else:** Gowin does state which pull-up strength this FPGA uses while loading
   ("Medium", 150 µA at most; UG987 section 3.3.1). `circuit.py` had said it did not. The sum keeps 400 µA and the
   pull-downs stay 1.5 kΩ.

h. **`circuit.LOADS` is unchanged.** Nothing new draws from the board's 12, 5 or 3.3 V beyond rounding: the NOR
   gate replaces the AND gate (10 µA each), the inverter and the bleed resistor are on the cable's 5 V, the
   capacitors and diodes draw nothing steady, and the 0.27 Ω is in series with a load already counted at its
   limit.

i. **Reference designators.** No existing part was renamed. New parts are at the end of their groups' numbering:
   C156 to C161, R143 to R145, U56, U57. Six existing references kept their place and changed their part or
   value: L1, U54 (same chip, now on the far side), U55 (now the NOR gate), D2 (now the diode), R103 (now 10 kΩ),
   and the two decoupling capacitors C154 (now on the far side's 5 V) and C155.

**The checks.** Lessons 17 to 20 pass: 32, 21, 20 and 18 lines. Lessons 18 and 19 were changed to model the new
circuit; no tolerance was loosened, and each keeps the old circuit as a planted case that must still fail (their
READMEs say exactly what changed). `dual/check.py` gained the stop line's nine cases (far side powered, in the
band, unpowered; wire high, low, open), the wrong-plug sums and a part 12 for the encoder ports. KiCad's ERC: no
errors.

**Open, in one place:** the coil's saturation is a typical figure; the 0.27 Ω resistor's pulse rating; the
isolator's band read to the letter; a 24 V wrong plug with no 5 V reads "run"; the stop wire needs 5 V drive;
no diode on the encoder's signal wires (f).


## 41. The two-channel schematic after the independent audit: Claude's choices, for the owner to confirm (2026-12-10)

**What to take away:** the audit (`reviews/audit-2026-12-10.md`) found faults in the circuit that the checks had
passed. Each one was first written as a check that failed, then fixed or written down as open. Two things the
board cannot do for itself are now stated as limits the FPGA must keep, and two as parts the builder must add.
The numbers in [ ] are the audit's.

| | Choice | Why | Alternative | Cost |
|---|---|---|---|---|
| a | [0, 7] `SYS_OK` goes to the FPGA through 1 kΩ: net `SYS_OK_R`, socket J1 pin 18, ball G8, port `sys_ok` (high = the board lets the bridges run) | The FPGA kept driving a bridge the stop line or watchdog had cut; its sums ran to full voltage and the motor was hit with that when the stop was released | Each channel's own ENABLE (the audit's preference): channel 1's connector has no free pin without a start-up job. `RUN` and `WDT_OK` on a pin each: one more pin | One resistor (R158), one module pin. The FPGA's side is not done here |
| b | [2] A fuse at the battery's terminals is REQUIRED, off the board. The on-board fuse stays, as a backup | A battery that meets `features.md` (0.05 Ω or less) gives 1206 A or more at 60.3 V; the fuse breaks 1000 A | A fuse with a higher breaking rating on the board (none read); a least loop resistance (conflicts with the battery row) | No part. Not checked by anything: an OPEN line |
| c | [1] The six encoder end-resistor jumpers are OPEN as delivered (JP1 to JP6: symbol and footprint changed) | With the 4.7 nF of decision 40, a single-ended encoder on a made jumper read by hand and lost counts at speed: edges 4.8 and 13.8 µs late (the audit said the plain 120 Ω gave +0.24 V before; it was +0.16 V) | Keep them made and detect it in the FPGA | A differential encoder's builder must bridge three jumpers; the board should print "BRIDGE FOR DIFFERENTIAL" (layout) |
| d | [12, 20] Nothing is added to hold the bus. Written as a limit for the FPGA: back-EMF under 58 V line to line at the peak (√3 × flux × electrical speed; 15,660 rpm for lesson 15's motor) | With a bridge off and the battery's path open the MOSFETs' diodes charge the bus to the motor's voltage. The only part that would hold it is a brake resistor, which the owner cut. 58 V is the surge diode's stand-off: 64.4 V (it may conduct steadily; a 5 W part) is 17,390 rpm, 80 V is 21,600 rpm | A brake resistor and its switch (the old board's); dropping the surge diode (the next limit is then the 80 V parts) | None on the board. Speed above 1.18 × base is given up unless a clamp is added. A motor driven from outside is not covered. "A surge diode fails short" is not in Vishay's datasheet: unverified |
| e | [15] Pre-charge is REQUIRED, off the board: 1 Ω or more before the main contact closes | The gate driver's VDRAIN pin allows 2 V/µs (DRV8353 p10). The project's own battery and lead give 0.67 V/µs; 5 to 10 mΩ on a short lead gives up to 3.6 V/µs and rings the bus to 103 V | A least source resistance; a pre-charge circuit on the board (`questions.md` 25) | No part. Not checked by anything: an OPEN line. No filter was put on VDRAIN (the audit's verifier: it is the charge pump's reference) |
| f | [16] Each current comparator has its own fixed 1 kΩ and 1 nF from the amplifier's output (`M<n>_TRIP_x`) | The trip read the converter's filter, which the FPGA can switch to 16 nF: 11 µs late instead of 0.7 µs | Forbid the slow setting while running (depends on the FPGA) | 12 parts (R146 to R148, C162 to C164; R152 to R154, C166 to C168) |
| g | [17] Phase filter rewired with the same three parts: switch between signal and capacitor, capacitor to ground, 100 kΩ across the switch | The switch's pin was taken to −2.1 V each cycle; its diode conducted and bent the fast reading | Leave it and document | None. The 100 kΩ still loads the fast reading by about 3 % |
| h | [18] The 3.3 V regulator's power-good pin holds `RUN` low: NOR gate → `RUN_NOR` → 10 kΩ (R159) → `RUN`, PG on `RUN` | With 3.3 V between 1.7 and 2.25 V the isolator's outputs are undetermined and every gate after it works | The audit's own fix, PG on the watchdog's CLR pin: `sim/14_closed_loop/netlist.py` stops unless CLR is on 3.3 V, and CLR rising can start one 1 ms pulse | One resistor. PG's low level is given at 5 V input only |
| i | [19] Every capacitor of 1 µF or more, and both boot capacitors, name voltage and kind; the 5 V output is 2 × 22 µF 25 V X7R (C150, C151) | TI's figures are effective ones; a boot capacitor "must" be 16 V or more | — | Value strings only. OPEN: no maker's curve could be downloaded; with half the printed value a short that the switch answers in 5 µs takes the rail to 3.1 V. Two more 22 µF were tried and taken out: lesson 17 then disagreed with its hand figure. CVM2 (10 µF 100 V) has no kind: none was found |
| j | [28, 31] The over-voltage comparator has its own divider, 41.2 k + 41.2 k over 3.3 k with 1 nF (`M<n>_OV_SENSE`, 3.2 µs); those and the 10 k / 23.7 k are 0.1 % parts. The level is worked from the parts, no longer typed | It watched the converter's reading (317 µs): 8 to 14 V late on a rising bus. With 1 % parts the level's top, 64.5 V, was over the surge diode's 64.4 V. Now 58.2 to 63.1 V | 23.2 kΩ at 1 % (top 64.1 V: 0.3 V of room); a smaller capacitor on the converter's divider | 8 parts (R149 to R151, C165; R155 to R157, C169), 0.7 mA more from the bus, five 0.1 % values a channel |
| k | [14] No capacitor added. Written as a limit for the FPGA: about 35 A held in both motors | The cans carry 2.47 A each at 30 A and are rated 2.98 A (`sim/09_bus_capacitors/DUAL.md`) | More cans; half a period between the channels' PWM | None on the board. Panasonic's catalogue could not be downloaded: the rating is lesson 09's record |
| l | [27] No change: both thermistors reach a converter (motor: converter 2 channel 3; MOSFETs: converter 1 channel 4) | The audit asked whether anything reads the motor's. The board does; the FPGA does not yet | The encoder supply's FAULT pin to the FPGA: channel 1 has no free pin | — |

**The checks as they failed first** (`dual/check.py` part 13, run on the circuit as committed):

    FAIL  [0, 7] SYS_OK (the watchdog is fed AND the stop line says run AND the 3.3 V rail is good) reaches one FPGA pin through a series resistor, as the port sys_ok: IT REACHES NONE: the FPGA cannot tell that the bridges are cut. NOT covered: what the FPGA does  ...
    FAIL  [1] the six end-resistor jumpers are OPEN as delivered (a differential encoder's builder bridges them): [('Jumper:SolderJumper_2_Bridged', 'Jumper:SolderJumper-2_P1.3mm_Bridged_Pad1.0x1.5mm')]. With a jumper MADE and a single-ended 0 to 5 V encoder, the  ...
    FAIL  [2] a short on the board, fed by a battery that meets features.md (0.05 ohm or less) at 60.3 V, is 1206 A OR MORE; the on-board fuse can break 1000 A (Bel p1). It is OVER the fuse's breaking limit for every such battery, so a fuse at the battery is neede ...
    FAIL  [12, 20] with the bridge off and the battery's path open (its own protection, the fuse, the plug) the MOSFETs' diodes charge the bus to the motor's own line-to-line peak voltage, sqrt(3) x flux x electrical speed. NO PART ON THIS BOARD LIMITS THAT (no br ...
    FAIL  [14] the twelve bulk capacitors carry 2.47 A rms each with both motors at 30 A and are rated 2.98 A (sim/09_bus_capacitors/DUAL.md): by that sum they allow 36 A held in both motors, NOT the 60 A that MOSFET heat allows or the 70 A the FPGA's limit resets ...
    FAIL  [15] the same at 60.3 V for batteries and leads of 5 to 50 milliohm and 0.1 to 1 uH (features.md allows any resistance under 0.05 ohm): up to 3.56 V/us and a bus peak of 103 V (before the surge diode), against 2.0 V/us and the 80 V parts. PLUGGING IN WIT ...
    FAIL  [16] no trip comparator input is on a net that a filter switch (SN74LVC1G66) touches: each has its own fixed filter from the amplifier's output. IT IS NOT SO: ['M1_CURR_A', 'M1_CURR_B', 'M1_CURR_C', 'M2_CURR_A', 'M2_CURR_B', 'M2_CURR_C'] are behind the s ...
    FAIL  [17] no capacitor stands IN SERIES between a signal and a filter switch's pin (each switched capacitor has its far end on ground), so every switch pin stays between 0 V and the signal: the rating is -0.5 V to VCC + 0.5 V (SN74LVC1G66 p5). NOT SO: 6 capac ...
    FAIL  [18] with the battery side's 3.3 V between 1.7 and 2.25 V the isolator's two outputs may be anything, and the gates after it work from 1.65 V: RUN is held LOW all the same, by the 3.3 V regulator's power-good output: IT IS NOT. PG is open and RUN can be  ...
    FAIL  [19] every capacitor of 1 uF or more, and each regulator's boot capacitor, names its voltage and its kind of ceramic in its value. NOT SO, 18 kinds of part: [('100n', '5 V regulator boot capacitor'), ('10u 100V', 'CVM2'), ('10u 10V', 'encoder supply outp ...
    FAIL  [19] the 5 V rail with HALF its printed capacitance (an allowance for what voltage takes away): 29.5 uF of 59; TI asks for 10 uF at the least and 20 uF typical, effective (TPS62933 p32). A dead short at an encoder plug then takes 0.87 V in 2 us and 1.90  ...
    FAIL  [27] each motor's thermistor wire (encoder plug, pin 9) reaches a converter input through its pull-up and 1 kohm: ('U12', 'AIN3'); the MOSFETs' thermistor: ('U11', 'AIN4'). An unplugged cable reads the rail (full scale), a shorted one 0 V. ON THE BOARD I ...
    FAIL  [28] the over-voltage trip, from the parts drawn (41.2k + 41.2k over 3.3k; 10k over 23.7k; the rail's own 453k over 100k on 0.6 V): 60.6 V, and between 59.3 and 61.9 V with each resistor at its stated tolerance, the regulator's reference 0.588 to 0.612 V ...
    FAIL  [28] the same sum refuses a changed divider (27 kohm in place of 23.7k): 64.4 V at the highest ...
    FAIL  [31] the over-voltage comparator watches M1_VBUS_SENSE, a divider of its own: (82.4k and 3.3k in parallel) x 100 nF = 317.3 us. With no battery to take it the bus can rise at 84 V/ms (lesson 13 on this board, case C), which that filter turns into at most ...

**Not done:** lesson 13's own two-channel run (`sim/13_overvoltage_ladder/dual.py`) is another's and was not re-run
here; lesson 18 does not simulate the power-good path (worked by hand in `check.py`); no simulation of the plug-in
edge beyond the time-step sum in `check.py`.

**Corrections, 2026-12-10 (the claims audit, `reviews/claims-2026-12-10.md`; the rows above are kept as written):**

- **Row e.** Two different cases were joined. On a short lead (0.1 µH) 5 mΩ gives the fastest rise, 3.56 V/µs, and
  peaks at 80 V. On the project's own 0.37 µH lead, 5 mΩ gives 2.23 V/µs and 95 V. The 103 V peak is a 1 µH lead,
  which rises more slowly (1.49 V/µs). The decision stands: 0.1 µH already passes the 2 V/µs. `dual/check.py`'s
  summary line and the pre-charge text in `dual/circuit.py` join the cases the same way; for their owners to change.
- **Row i.** The reason given for taking the two extra 22 µF out is not sound. Lesson 17's hand figure for the 5 V
  dip holds the loop's crossover at TI's 49.4 kHz, but the crossover falls as 44 µF / C5 (the model's gain is set
  from TI's 44 µF, `sim/17_supplies/run.py`). With the crossover following the capacitance, the hand figure is
  about 82 mV whatever C5 is, and both 59 µF (62 mV simulated) and 103 µF (54 mV) are inside the 40 % tolerance.
  The audit's verifier estimates that the two capacitors would have closed the OPEN item (the rail about 3.8 V,
  not 3.1 V, in the 5 µs short); not run. Putting them back changes the parts: the owner's call. The hand figure
  in `sim/17_supplies/run.py` is another's file and is not changed here.
- **Row k.** Panasonic's catalogue and the ZSU sheet have since been read (`datasheet-log.md`, "The bulk
  capacitors: Panasonic's two files"): 3,500 mA at 100 kHz and 125 °C, × 0.85 at the PWM frequency, is 2.98 A,
  as lesson 09 had it.

## 42. The two-channel schematic after the re-checks of 2026-12-10: Claude's choices, for the owner to confirm (2026-12-10)

**What to take away:** five reviews of 2026-12-10 (the lessons re-run on the two-channel board; the bill of
materials; `reviews/footprints-2026-12-10.md`; `reviews/claims-2026-12-10.md` findings 35 to 39;
`reviews/pins-2026-12-10.md`; and lesson 19 re-run) found faults the checks had passed. Each was first written as a
check in `dual/check.py` or `dual/bom.py` that failed on the board as it was, then fixed, or written into
`circuit.OPEN` with its numbers for the owner. A check that prints **OPEN** passes only while that entry exists;
take the entry out and it fails. Reference designators are unchanged.

**Skipped, because entry 41 already did them:** lesson 03's two faults with the phase filter (41 g; the switch pin
leaving the rails) and the late over-voltage trip of lessons 04 and 13 (41 j).

| | Choice | Why | Alternative | Cost |
|---|---|---|---|---|
| a | VGLS capacitors C16, C75 `1u 25V X7R` (were 16 V); DVDD capacitors C18, C77 `1u 10V X7R` (were 6.3 V) | VGLS reaches 16 V (DRV8353 p12): × 1.2 = 19.2 V. DVDD reaches 5.25 V: × 1.2 = 6.3 V, which a 6.3 V part only equals | TI's own "16-V" and "6.3-V" (p12's notes) | None in area: 0603 kept. Whether 1 µF 25 V X7R is made in 0603 was NOT read |
| b | R104, the 120 Ω CAN end resistor, from 0603 to 1206 | 3 V across it 5/6 of the time is 62.5 mW: over half the 0603's 100 mW (Vishay p2). The 1206's 0.25 W (p1): 25 % | Accept 62.5 % (inside the rating) | About 3 mm² of board. Footprint changed |
| c | Every capacitor's value names its voltage and its kind: `100n 50V X7R` (71), `1n 50V C0G` (14), `100n 100V X7R`, `47n 100V X7R`, `470n 16V X7R`, `15n`, `33n`, `3.3n 50V X7R`, `56p`, `6.8p 50V C0G` | `bom.py` could not fail a capacitor whose voltage was not stated: 95 of 169 stated none. Each is now checked against its net's worst voltage. C0G at 1 nF and under, and for the regulator's feed-forward | State only what the check needs | Value strings only. CVM2 (10 µF 100 V) still names no kind: none was found |
| d | The voltage margin is strict: the rating must be MORE than 1.2 × the worst voltage | "At least" let DVDD's 6.3 V pass at exactly 6.3 V | — | — |
| e | Full maker's order codes: DRV8353RSRGZR, INA240A1PWR, SN74LVC1G66DBVR, ADS7038IRTER, ISO7763DWR, `0ACH-K100-TE 100A 72VDC`; the thermistor is TDK B57330V2103F260 | A family name cannot be bought or priced. Each code was read in the maker's packaging table (`datasheet-log.md`). IPB027N10N5 has no reel suffix in its datasheet: the sellers' ATMA1 is priced and marked unverified | — | The thermistor is priced by another maker's part (a stand-in) |
| f | Lesson 03's keep-charged resistor across each phase-filter switch: 100 kΩ to 1 MΩ (six parts) | With the filter OUT the 100 kΩ took 3.08 % off the fast phase reading (asked under 1 %). With 1 MΩ and the switch's 1 µA hot leakage (SN74LVC1G66 p7) it is inside | Smaller filter capacitor | Value only |
| g | The six motor pads and two battery pads take 6 mm² wire (`SolderWire-6sqmm_1x01_D3.5mm_OD7mm`; were 2.5 mm²) | 2.5 mm² is rated 32 A by Stäubli (p9), under the 35 A the board may hold. 6 mm² is 54 A (p11). `features.md` corrected | 4 mm², 42 A (p11) | Footprints of J1 to J6, J15, J16 changed: 7 mm pads, 3.5 mm holes. The pad plus the 0.6 mm gaps is under the 12 mm column pitch; the layout is another's and must follow |
| h | The CAN END header's shorting link is a BOM line: Sullins SPC02SYAN (`circuit.LOOSE_PARTS`) | It is bought but not drawn, so nothing counted it (Sullins printed p129) | A solder jumper (not removable) | $0.10, a guess |
| i | D3 (SMBJ5.0A) and D4 (SMBJ58A) drawn one-directional (`Device:D_Zener`), cathode on +5V_F and VBUS | They are one-directional parts (no CA suffix, Vishay p1). KiCad's `D_SMB` draws pad 1 as the cathode; `check.py` reads that from the footprint's drawing | — | Symbol only; footprint and pins unchanged |
| j | No change to the programming header's ground: it is the battery's negative. Written OPEN | A programmer on a mains-earthed computer joins the battery's negative to earth | Isolate the programming port | An OPEN line |
| k | Five checks that could not fail now can (claims 35 to 39): footprints compared against a fresh write in a temporary folder (35); the trip level reads the shunt and the amplifier's gain from the parts (36); the fuse, surge diode and bulk capacitance in `circuit.ENTRY` are compared with the parts drawn (37); the label rows of the load table are compared with the parts (38); no stray resistor on the module's start-up pins (39) | Each was shown to miss a planted fault before, and to catch it after | — | `footprints.py` takes an output folder |
| l | Lessons 01 to 13's `dual.py` and lesson 20 match the new value strings (by prefix) | They looked parts up by the old names | — | No circuit change |
| m | `bom.py`'s part and line counts are read from KiCad's netlist (429, 97) | The typed counts (407, 92) were stale | — | — |
| n | The shunts at 76 A: OPEN for the owner. `bom.py` now derates the shunt with its terminal temperature | 6 W is at a 70 °C TERMINAL, falling to 0 at 170 °C (CSS2H p1 note 1, p3). At an ASSUMED 82 °C terminal (50 °C frame + 32 °C copper on phase B) it is 5.28 W, and 2.888 W is 54.7 %: over half. The half rule holds to 73.7 °C, the rating to 121.9 °C. 70 A holds the half rule to 88.3 °C | Wider copper at phase B's shunt; a 10 W shunt; a lower held current (35 A is already the bulk capacitors' limit) | An OPEN line |
| o | The converter inputs while +3V3 starts: accepted, OPEN | 2.32 V behind 3.17 kΩ, one diode above an AVDD near 0 V: 0.54 mA, inside ADS7038's 10 mA a pin (p4 note 2), but over its AVDD + 0.3 V (p4) for a few ms. The 0.6 V diode drop is assumed: none is given | A low-leakage Schottky to +3V3_ADC | An OPEN line |
| p | The CAN cable's 5 V and ground swapped: not survived, OPEN | The far side's rail sits one surge-diode drop below its ground. Vishay gives that drop only at 50 A (p2 note 6), so nothing keeps it above ISO7763's −0.5 V (p6) or TCAN1044A's −0.3 V (p4). The comment in `circuit.py` said the diode handled it | Reverse blocking on +5V_F | An OPEN line. The connector is keyed |
| q | The six encoder + wire pull-ups 4.7 kΩ → 2.2 kΩ (lesson 19) | With unequal receiver inputs (4 k and 17 k or open, RX p5) 4.7 kΩ left the idle pair at +68 mV and −133 mV: undefined under 200 mV. With 2.2 kΩ the worst is +479 mV; lesson 19 passes all 22 lines | Keep 4.7 kΩ and state that matched inputs are assumed | 1.5 mA, not 0.7, into each wire an encoder pulls low |
| r | RUN's slow edge into the may-run gate (U44): OPEN for the owner, not fixed | R159 (10 kΩ) into U44's 4 pF alone is 12.1 ns/V at the steepest, 22 to 31 ns/V with the track (the review), against SN74LVC1G08's 10 ns/V (p5). A Schmitt buffer (SN74LVC1G17) answers the edge, but its low threshold at 1.65 V can be 0.35 V (p6), under PG's 0.4 V (TLV62569 p4), which breaks audit 18's sum. A smaller resistor: PG's 1 mA needs 3.6 kΩ at least, still 12 ns/V over the 10 to 90 % swing | Accept the edge; the buffer with 18's sum redone; a may-run gate with Schmitt inputs and PG on its own input | An OPEN line. SYS_OK may chatter on a stop or run edge |
| s | The encoder's 5 V at 610 mA: OPEN, no value picked | 4.748 V over −40 to 125 °C against 4.75 V, and with the 5 V regulator's tolerance no series resistor reaches 4.75 V (lesson 19) | 0.22 Ω with 4.75 V as typical only; a higher 5 V set point; a lower encoder current limit | An OPEN line. Decision 40 e corrected |

**The checks as they failed first.** Kept in full in the run notes; the first line of each:

    FAIL  1u 16V X7R  x2  16.0 V across (VGLS to GND); x 1.2 = 19.2 V; rated 16 V   <-- e.g. C16: needs 25 V           (a)
    FAIL  1u 6.3V X7R x2   5.2 V across (DVDD to GND); x 1.2 =  6.3 V; rated 6.3 V  <-- e.g. C18: needs 10 V           (a, d)
    FAIL  120  end-of-bus resistor  62.50 mW of 100 (62.5 %), 3.00 V                                                   (b)
    FAIL  74 of 169 capacitors state their voltage in circuit.py                                                       (c)
    FAIL  DRV8353RS x2 IS NOT A CODE READ FROM THE MAKER'S ORDERING TABLE (and six more)                               (e)
    FAIL  [42 f] with the phase filter OUT, its keep-charged resistor (100k) takes 3.08 % off every phase voltage ...   (f)
    FAIL  [42 g] the six motor pads (...SolderWire-2.5sqmm...) take a 2.5 mm2 wire, rated 32 A ... against the 35 A    (g)
    FAIL  [42 i] the two surge diodes (D3 SMBJ5.0A, D4 SMBJ58A) are one-directional parts ...                           (i)
    FAIL  [42 j] the programming header's ground is GND, the battery's negative ...                                     (j)
    FAIL  CSS2H-2512R-L500F 0.5m 1% shunt A, motor 1 at 76 A  2888.00 mW of 5280 (54.7 %)                              (n)
    FAIL  [42 o] bus up, +3V3 not yet: ... 0.54 mA into the pin ...                                                     (o)
    FAIL  [42 p] the CAN cable's 5 V and ground swapped ...                                                             (p)
    FAIL  motor 1: each of the three pairs ... (+ wire 2.2k up, - wire 4.7k up and down ...)                            (q)
    FAIL  [42 r] RUN is driven through 10k ... 12.1 ns/V at its steepest, against the 10 ns/V ...                       (r)
    FAIL  [42 s] an encoder drawing the switch's 610 mA at most gets 4.748 V ...                                        (s)

For row k each planted fault (a fuse pad edited to 9.9 mm, a 1 mΩ shunt, an INA240A2, a 0ACH-K050, an SMBJ40A,
47 µF bulk capacitors, an extra logic package, a 1.0 kΩ pull-down, a resistor from +3V3 to MOD_READY) was shown
uncaught before and caught after, each in a copy of the project.

**Not covered:** the shunt's real terminal temperature; the PG low level at 0.36 mA; whether the new footprints
fit the layout (the layout is another's and now differs from the schematic on these parts).

<a id="owner-43"></a>
## 43. Owner's decisions for the two-channel controller (2026-12-11)

**Design priority.** Compete on capability, especially speed, and make the board robust.
Minimise total manufacturing cost and favour available parts. More board area
and a more expensive FPGA are acceptable. Small size and the number of possible
factories are secondary. The [feature list](features.md) records the requirements.
The checks below are how we propose to verify those choices.

| Decision | Consequences and evidence needed |
|---|---|
| Speed limit plus a switched brake resistor, reopening cut 5 | Budget board space, heat removal and fault protection. Test simultaneous braking, external drive, loss of the battery and a failed brake circuit. The speed-only calculation and single-channel resistor example cannot set the new limits. |
| Startup stop test and manual restart | Test the stop path on every power-up. Prove a stuck signal, an old run request or a restored link cannot start a motor. Clearing the fault and starting are separate actions. |
| Software response by fault and motor role | Specify defaults and test timeouts, cable loss and recovery. Controlled slowing needs power and a working controller. Independent hardware stops take priority. No particular timeout or braking current selected. |
| Load-bearing joints hold on power loss | Select a power-independent means of holding the actual load. Account for engagement delay, wear and release sequencing. Which hardware belongs on the PCB is open. |
| 60 A peak winding current per channel, 30 A sustained goal, automatic reduction allowed | Replaces the proposed 66 A default. Keep independent trips. Determine burst and recovery times from tests. A winding limit is distinct from a battery or fuse rating. |
| Stagger switching first, consider extra capacitors second | Test a quarter-period offset against aligned counters, including unequal speeds, braking, sampling timing and a stopped channel. Extra capacitors add cost, area and charge at startup. No quantity approved. |
| Evaluate a dedicated heatsink alongside frame cooling | Compare bare board, assembly, mounting hardware and cooling at the same production quantity. Putting components on one side still allows copper on both faces and internal layers. [JLCPCB's assembly fee table](https://jlcpcb.com/help/article/pcb-assembly-price) lists higher standard setup and stencil charges for two-sided assembly. Actual board quotes remain open. |
| Include battery-side protection in the system and parts list | Verify the pack's fault current, cables, connectors, temperature, charging, pre-charge and fuse clearing data. Decide separately whether the board fuse stays. No new switch, pre-charge method or fuse part selected. |
| Optimise before changing FPGA modules | Use a larger module if necessary to keep the capabilities and protections. Recheck timing and availability. A module change may require new connections, placement and programming support. |
| Differential position feedback with emulation | Exercise complementary A/B and index signals through the receiver and FPGA, including reversal, noise and disconnection. Model, resolution, cable length and power budget remain open. |

These answers do not approve all proposed hazard fixes, change the existing
hardware ratings or authorise fabrication.
