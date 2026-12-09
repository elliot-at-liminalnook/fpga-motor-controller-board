# Questions for the owner

**Written at about 21:20 on 2026-11-25. Three things changed on the
board after it:** the shunts became a real part with four-wire sense
fingers (decision 24), so small item 26 is now a choice to confirm
rather than to make; five bulk capacitors were fitted (decision 23,
which awaits you: it is item 3 here); and lesson 06's burst times were
corrected again to about 1.3 s turning and a third of a second or less
held still (item 4). [STATUS.md](STATUS.md) has the current state.

Written 2026-11-25, late evening, from the files listed in each item.
Nothing in this file is new work. It gathers what a dozen files asked
or decided today, so that one reading is enough. No other file was
changed, and nothing was run to write it.

## What to take away

- **Two answered on 2026-11-27:** item 1 (a serial link per channel)
  and item 2 (current measured in the motor wire). 24 remain.
- **26 decisions waited on you on 2026-11-25:** 13 large ones (section 2, in full) and
  13 small ones (the table at the end of section 2).
- **The three that block the most other work:** how four channels fit
  on an FPGA board with too few pins (item 1); where the motor current
  is measured (item 2); and the highest voltage the supply may reach,
  with the 80 V capacitors that depend on it (item 3).
- 22 choices were made for you today (section 3). Eight deserve a
  second look.
- Some facts could not be read by anyone today (section 4). Several
  need a person with a browser, or the Tang board in hand.

Terms, once each. A **channel** is everything one motor needs. The
**bus** is the battery supply as it runs across the board. A **shunt**
is a very small resistor whose voltage tells us the current. A **via**
is a plated hole joining copper layers. **PWM** is the fast on-off
switching that sets the motor's voltage. The **FPGA** is the plug-in
logic board that runs the control. A **datasheet** is the maker's
document for a part.

## 2. Decisions that are yours

Ordered by how much other work each one holds up. Each has the same
six lines. "Now" is what was done so that work could go on.

### 1. The FPGA board has too few pins for four channels. What gives?

**The owner chose on 2026-11-27: one serial link per channel, to a small
logic chip on the channel that makes the PWM locally** ([decisions.md](decisions.md),
26). Not designed yet. What follows is the question as it was put.

- **Question:** four fully wired channels need 108 FPGA pins and the
  Tang Primer 25K is said to offer 75, so which do we give up: wires,
  the fourth channel, or this FPGA board?
- **Now:** nothing is fixed. The channel keeps six switch commands
  (decisions.md, 6) and a 20-pin header. No socket is drawn.
- **Alternatives:**
  - Share wires and add an expander chip (scheme C): 84 pins for four
    channels, 66 for three. Fits a three-motor board only. Cost: one
    small chip.
  - The same, with three switch commands per channel, not six (scheme
    D): 72 pins, three spare if all 75 are usable. Cost: reverses
    decision 6, and how the gate driver then leaves a phase floating
    was not read.
  - Two Tang boards per appendage, two channels each (54 pins each).
    Cost: a second module, a link between them, more area.
  - A different FPGA module with 110 or more pins. Cost: not the
    board you own; none has been read.
  - Plug in Sipeed's whole Dock (64 by 40 mm) on plain headers. Cost:
    area, and "almost certainly" too few pins (unverified).
  - Split four motors over two boards (named in the file, not
    costed).
- **Recommendation:** do not fix the socket yet. First count the free
  pins from Sipeed's specification (section 4: a person has to open
  it). If 75 holds: scheme C for three-motor boards, scheme D for the
  four-motor board only. The file's author says plainly that the
  four-motor appendage is tight.
- **Blocks:** the FPGA socket, the whole appendage board, whether the
  channel's header changes, decision 6, and the two questions below it
  in the same file (core board or Dock; three commands or six).
- **Detail:** board/appendage/architecture.md, "Counting the FPGA's
  pins" and section 8, questions 1 to 3. features.md row R.

### 2. Where is the motor current measured?

**Decided by the owner on 2026-11-27: in the motor wire, with an INA240
per phase. Done on the board** ([decisions.md](decisions.md), 25;
[lesson 11](../sim/11_inline_current_sensing/README.md)). What follows is
the question as it was put.

- **Question:** do we keep measuring current under the low-side MOSFET,
  or move the measurement into the motor wire?
- **Now:** low side, with a 0.5 mΩ shunt and the gate driver's built-in
  amplifiers (decisions.md, 3). It was chosen for speed, and the same
  entry calls it "the first thing to revisit".
- **What lesson 10 found:** a low-side shunt only carries current
  while that MOSFET is on, and the reading needs about 7.6 µs to
  settle. With ordinary PWM, three good readings are possible up to
  about 53 % of full voltage and two up to about 70 %. Above that
  there is no trustworthy current reading. (The speed for the first
  limit is given three ways: "roughly 7 000 RPM" in lesson 10's
  summary, 7 100 RPM in its table, 7 072 RPM in the lessons review.)
  The slow filter setting cannot be used for current at all.
- **Alternatives:**
  - Keep low side, ordinary PWM. No change to the board. Capability
    lost: current control over the top 30 % of the speed range.
  - Keep low side, "flat-bottom" PWM (one low-side MOSFET stays on
    for a whole period). Limits rise to 76 % with three readings and
    93 % with two. No board change. Cost: more heat in the low-side
    MOSFETs, and other costs lesson 10 says it did not study.
  - Measure in the motor wire with a separate amplifier (TI's INA240
    is named; its datasheet was fetched and not used). The reading is
    valid all the time. Cost: three more amplifier chips per channel
    and a new layout round the shunts. No file has worked out the
    board area or read the part.
- **Recommendation:** move to in-line sensing on the next pass of the
  channel, after the INA240 datasheet is read and its area estimated.
  Reasons: decisions.md already calls it the better measurement;
  it matters for the board measuring the motor by itself (features.md
  row A); and the driver's shunt-based trip cannot be used with this
  shunt anyway (lesson 08), so the low-side position buys no
  protection. One caution from lesson 10: its limits rest on a
  "typical" settling figure with no maximum. If the amplifier is as
  slow as another line of the same table suggests, every limit above
  is much lower.
- **Blocks:** the shunt's footprint and the four-wire sense routing
  (both "under way" in STATUS.md, and wasted if the shunt moves); the
  converter choice (decisions.md, 4); the filter values; top speed.
- **Detail:** sim/10_current_sensing/README.md, section 2 and "does
  not cover". board/decisions.md, 3. board/reviews/
  checks-and-layout-review.md, finding 2. board/STATUS.md, first item
  of "Found and not fixed".

### 3. How high may the supply go, and are 80 V capacitors acceptable?

- **ANSWERED by the owner, 2026-11-28:** the ceiling is 75 V and the
  80 V hybrid capacitors are accepted, with the braking levels of the
  recommendation below (resistor on at 60 V, off at 56 V, hardware stop
  at 68 V). Still to do before anything is ordered: re-read the
  Panasonic datasheet's surge figure.

- **Question:** what is the highest voltage the bus may reach while
  braking, and may the main capacitors be rated only 5 V above it?
- **Now:** two figures are in use. 75 V: STATUS.md, bom.md and the
  appendage proposal (the gate driver's recommended maximum, as cited
  in the footprint review, finding 5). 80 V: lesson 04 ("not to
  pass"), which the lessons review says is the driver's absolute
  maximum, not a working limit. features.md row N proposes "parts
  rated for 80 V or more" and is not decided. The capacitors on the
  board are two parts with no part number; lesson 09 shows they are
  far too few and proposes six Panasonic 100 µF 80 V hybrids.
- **Alternatives:**
  - Ceiling 75 V, accept the 80 V hybrids. Cost: about 6.4 cm² and
    the tallest parts on the board (16.8 mm). Risk: 5 V between the
    ceiling and the rating. Lesson 09 cites a maker's surge figure of
    1.25 times rated, at 15 to 35 °C.
  - A lower braking ceiling. Cost: the brake resistor works harder
    and sooner; less room between a full battery (50.4 V) and the
    ceiling.
  - About 15 ordinary 100 V electrolytics instead. Cost: much more
    area; their ripple figures are unverified (search snippets only).
  - Film capacitors: not studied.
- **Recommendation:** write 75 V down as the ceiling, accept the 80 V
  hybrids, and adopt the appendage proposal's levels: resistor on at
  60 V, off at 56 V, a hardware stop at 68 V. With those the bus
  should not pass 70 V unless far more current comes back than the
  resistor takes, and the proposal says the FPGA must ease off braking
  for that case because the hardware stop is too slow (68 to 75 V in
  0.34 ms against up to 1 ms). Before buying, have someone re-read
  the Panasonic page: the lessons review could not check its figures.
- **Blocks:** the capacitor footprint and placement on the channel;
  the brake resistor's thresholds; the correction to lesson 04; small
  item 19 (resistor sizes); every "rated for" choice on the power
  side.
- **Detail:** sim/09_bus_capacitors/README.md, "Recommendation" point
  4. board/reviews/footprint-and-pin-review.md, finding 5.
  board/reviews/lessons-review.md, finding 5 and the disagreements
  table. board/appendage/architecture.md, section 3, "Thresholds".
  board/bom.md, problems 2 and 5.

### 4. How long may 60 A last?

**Answered by the owner's choice on 2026-11-27 of D2PAK MOSFETs** ([decisions.md](decisions.md),
29): on the same assumed figures, 60 A now settles under 125 °C in every
case, so it may last as long as the frame stays at 50 °C. What follows is
the question as it was put.

- **Question:** you decided "60 A peak for a few seconds"; can "a few"
  be 2, and under 1 when the motor is held still?
- **Now:** the files use 2 seconds. The numbers behind it disagree:

  | Source | Case | Time to 125 °C |
  |---|---|---|
  | channel/README.md, rough estimate | turning | about 3 s |
  | Lesson 06, chain model | turning | 2.1 s |
  | Lessons review, finding 3 (heat store guessed too large) | turning | roughly 1.2 to 1.5 s |
  | Lessons review, finding 1, one-store sum | held still | 1.07 s, or 0.65 s from a held-still start; "about two thirds of those" in the chain model |

  Lesson 06 adds that with the frame at 100 °C no 60 A burst stays
  under 125 °C, however short. Nothing here is measured.
- **Alternatives:**
  - Accept 2 s turning and under 1 s held still, enforced by the FPGA
    from current and board temperature. Cost: none on the board.
    Capability lost: a balancing robot is near standstill much of the
    time, which is the short case.
  - Improve the heat path to earn more: filled or more holes, a
    thinner or better pad, a larger island (channel/README.md), or
    MOSFETs cooled another way (decisions.md, 15). Cost: board cost
    or a different board type; not estimated.
  - Lower the peak below 60 A. Cost: torque.
- **Recommendation:** accept the first for now and write both numbers
  into features.md row O. Do not spend board area on it until a built
  board has been measured: every figure rests on assumed plating, pad
  and frame temperature.
- **Blocks:** the fuse (sized for 208 A for 2 s), the capacitors'
  burst case (lesson 09 uses 2 s), the firmware's current limit, and
  item 12.
- **Detail:** sim/06_heat_path/README.md. board/reviews/
  lessons-review.md, findings 1 and 3. board/channel/README.md,
  "Heat". board/STATUS.md.

### 5. Who powers the FPGA side?

- **Question:** does the low-voltage side of each board get its power
  from the central computer along the network cable, or from the
  battery through an isolated converter?
- **Now:** nothing drawn. The channel expects 3.3 V on its FPGA side
  from somewhere.
- **Alternatives:**
  - From the central computer over the cable (say 12 V, regulated on
    the board). Cost: two wires and two regulators. Capability lost:
    a board is no longer complete by itself, which row M asks for.
  - An isolated converter from the battery, about 25 by 25 mm. Risk:
    a path for switching noise across the barrier, and the FPGA is
    dead until the power switch is on, though the FPGA is what turns
    it on.
  - Both, joined by diodes. Both costs, least risk.
- **Recommendation (the file's):** the cable, with a footprint left
  for the converter. The FPGA must be awake before the battery is
  connected and after a fuse has blown.
- **Blocks:** the power switch design, the network cable's wires, the
  CAN choice (small item 15), the FPGA-side regulators.
- **Detail:** board/appendage/architecture.md, section 6, "Who powers
  the FPGA side", and section 8, question 5.

### 6. Must the board carry all four motors at full current at once?

- **Question:** is the power entry sized for every channel at full
  current and full speed together, or for a lower total you name?
- **Now:** sized for the worst case: 104 A all day, 208 A for 2 s
  from the battery (the plain sum of the motor figures is 120 A; both
  are in the script).
- **Alternatives:**
  - Size for it. Cost: a 150 A class fuse, 12 MOSFETs at the entry
    (about 20 cm², about 31 W), and supply copper that makes about
    6 W even with the battery entering at the middle.
  - Name a lower total and let the FPGA enforce it. Cost: software in
    the path; a limit that must be right.
- **Recommendation (the file's):** size for it until something is
  measured.
- **Blocks:** fuse, connector, reverse-polarity and switch MOSFETs,
  the supply copper between channels, board size.
- **Detail:** board/appendage/architecture.md, section 2, "How much
  current"; section 4, "Copper"; section 8, question 4.

### 7. The brake resistor: where, and how large?

- **Question:** is the brake resistor on the board as row U says, off
  it on the frame, or both, and what returning current is it sized
  for?
- **Now:** lesson 04's example values are kept as placeholders (4 Ω,
  10 A returning). Nothing is drawn. Lesson 04 used 880 µF of bus
  capacitance; the board has 200 µF and 600 µF is proposed per channel
  (lessons review, disagreements table).
- **Alternatives:**
  - On the board only: one switch, four resistor packages, about
    10 cm². Limit: about 24 W on average, set by the board's heat
    path.
  - Off the board, bolted to the frame: two terminals. Departs from
    row U.
  - Both: board resistors plus terminals for a larger one later.
  - One per channel: four of everything, and the lowest threshold
    takes all the work.
  - Sized for all four channels braking at 30 A: 0.5 Ω and 7 kW. Not
    a board part.
- **Recommendation (the file's):** both, one per board, sized for
  10 A until the robot's mass and speeds are known, with the FPGA
  limiting braking to match.
- **Blocks:** the over-voltage levels of item 3, the power entry's
  layout, and whether the reverse-polarity circuit may let current
  flow back to the battery.
- **Detail:** board/appendage/architecture.md, section 3 and section
  8, questions 8 and 9. features.md row U.

### 8. The stop line: is this what you meant, and coast or brake?

- **Question:** is one "RUN" wire, high to run, that any board or a
  button can pull low, what you meant by row T, and should a stopped
  motor coast or be braked?
- **Now:** on the channel, the gate driver's ENABLE pin low turns
  every MOSFET off. The wire between boards is a proposal only. This
  question has been open since the first list (features.md, open
  question 6).
- **Alternatives:**
  - As proposed: one AND gate per channel on the FPGA side. The
    channel does not change. Risk: one isolator and one gate is a
    single path; if either fails high the stop does not reach that
    channel.
  - A second, independent crossing to a gate at each ENABLE pin. Cost:
    another isolator, four more gates, a change to the channel.
  - Stop as a CAN message only. Software in the path: not what row T
    asks.
  - Coast (what ENABLE low gives) with holding brakes clamping, or
    brake by shorting the motor through the low MOSFETs, which needs
    the driver awake.
  - Latch the stop in hardware, or leave latching to software.
- **Recommendation (the file's):** yes as proposed, holding brakes on
  the same line, coast when stopped. The file itself warns: a limp
  appendage falls; a short low pulse on ENABLE clears faults instead
  of stopping; no safety standard was read and none is claimed.
- **Blocks:** the network cable, the gates on the appendage board, the
  holding-brake circuit, the over-voltage stop of item 3.
- **Detail:** board/appendage/architecture.md, section 6, "The stop
  line", and section 8, questions 6 and 7. features.md row T.

### 9. How far must battery-voltage copper stay from logic signals?

- **ANSWERED by the owner, 2026-11-28:** an interim figure of 0.6 mm,
  logged as "no reference, design decision". No standard was read.
  Where a part's own pins are closer (the gate driver's are 0.25 mm
  apart) the part sets the gap. It becomes a design rule, with a
  planted-fault test, at the next layout pass, which is the one that
  adds the FPGA. Not on the board yet.

- **Question:** is 0.2 mm between copper at battery voltage and a
  3.3 V signal enough, and if not, what figure?
- **Now:** 0.2 mm everywhere except the outer ground fill (0.5 mm).
  A trial rule on a copy of the board found 503 places where a
  high-voltage net is closer than 0.6 mm to another net, many at
  0.2 mm. The 0.6 mm was only a threshold to count with.
- **Alternatives:**
  - Keep 0.2 mm. No cost. Risk, in the review's words: one solder
    bridge puts the battery on a logic pin, and the isolators are then
    the only thing between the battery and the FPGA.
  - A larger figure taken from a standard someone has read. Cost:
    board area and a rerouted channel. Some gaps cannot be widened:
    the driver's own pins are 0.25 mm apart.
- **Recommendation:** do not pick a figure from memory. Either get the
  standard read (section 4) or name an interim figure and log it as
  "no reference, design decision". Decide before the next layout pass,
  because the figure becomes a rule the router obeys.
- **Blocks:** a net class for high-voltage nets, its planted-fault
  test, the next routing of the channel. Related: decisions.md, 18.
- **Detail:** board/reviews/checks-and-layout-review.md, finding 6 and
  detail 6. board/STATUS.md.

### 10. The holes under the MOSFETs: filled or open?

Since 2026-11-27 there are 90 holes under each D2PAK's tab, not 25 (decisions.md, 28 and 29).

- **Question:** should the 25 heat holes under each MOSFET be filled,
  and should the back copper be bare where it meets the frame's pad?
- **Now:** 25 open plated holes under each drain pad, with the
  MOSFET's solder paste printed over them. STATUS.md: solder may run
  into the holes unless they are filled. The back islands are covered
  by solder mask, which the heat calculation leaves out (about 3 °C/W
  more by the review's assumed figures, roughly 24 °C in the hardest
  case).
- **Alternatives:**
  - Leave open. No cost. Risk: solder lost into the holes, so a
    poorer joint under the hottest parts.
  - Filled holes. channel/README.md lists them as a way to improve
    the weakest link. Cost: not read from any fabricator.
  - Open the mask over the islands, or keep it and add it to the
    calculation.
  - A different heat path altogether (decisions.md, 15).
- **Recommendation:** ask the fabricators what filling costs before
  deciding, and open the mask over the islands unless the pad maker
  says otherwise. Holes and pad are four fifths of the heat path, so
  this is where money buys the most.
- **Blocks:** the MOSFET footprint's paste layer, the heat
  calculation, item 4.
- **Detail:** board/STATUS.md, "Found and not fixed". board/reviews/
  checks-and-layout-review.md, finding 7. board/channel/README.md,
  "Heat". board/decisions.md, 15.

### 11. Which parts may be fitted by hand?

- **Question:** you decided on factory assembly with parts on one
  side; may pin headers, the fuse, the battery studs and the motor
  wires be exceptions?
- **Now:** the channel has through-hole pin headers and five bare
  pads for soldered wires. The appendage proposal adds a bolt-down
  fuse and two studs.
- **Alternatives:**
  - Through-hole headers (Samtec HTSW proposed). Cost: a second
    soldering step at the assembler, price not known, and pins that
    poke through the face that bolts to the frame.
  - Surface-mount headers and connectors. Keeps the back flat. No
    part read.
  - Fuse and studs by hand, or one surface-mount fuse per channel and
    a plug. No machine-placed part was found for this current.
  - Soldered wires, or a board connector. bom.md found no source that
    says a pad for 2.5 mm² wire is good for 30 A all day
    (unverified), and suggests pads for 4 mm² or 10 AWG wire.
- **Recommendation:** surface-mount for the FPGA-side connectors, so
  the back stays flat; hand fitting allowed for the fuse and studs at
  the board's edge (the proposal's own answer); a board connector or
  larger pads for the motor wires once a wire is chosen. Ask the
  assembler what a second step costs.
- **Blocks:** the back face and where the frame touches it, connector
  footprints, row AA's meaning.
- **Detail:** board/bom.md, problems 6 and 7 and section 6.
  board/appendage/architecture.md, "The flat face, and height" and
  section 8, question 11. features.md row AA.

### 12. Which overcurrent trip setting?

**Since the D2PAKs (2026-11-27) lesson 08 recommends 0.4 V**, which clears the 66 A peak (ripple included)
up to the MOSFET's 175 °C limit. The figures below were for the old MOSFET; the choice is still yours.

- **Question:** at what voltage across a MOSFET should the gate driver
  shut the bridge down by itself?
- **Now:** lesson 08 recommends 0.7 V. The driver's power-on value
  cannot be relied on: firmware must write it. Nothing is built into
  the board by this choice.
- **Alternatives** (trip currents from lesson 08's table):
  - 0.6 V: earliest trip 55 A at 150 °C. Could trip during the 60 A
    burst it is meant to allow.
  - 0.7 V: earliest 64 A at 150 °C, latest 192 A cold. The lessons
    review points out that the current swings 12 A inside each PWM
    period, so a 60 A burst peaks at 66 A, which is above 64.3 A.
  - 0.8 V: earliest 73 A, latest 220 A cold.
- **Recommendation:** 0.8 V, or 0.7 V with a written limit of about
  140 °C, as the review offers. On a balancing robot a false trip is
  a fall. Either way this is a short-circuit trip, not a current
  limit: the 60 A limit has to be built in the FPGA.
- **Blocks:** firmware only. It can be changed after the board is
  made.
- **Detail:** sim/08_dead_time_and_overcurrent/README.md, "VDS
  thresholds as currents". board/reviews/lessons-review.md, finding 2.

### 13. Column of four, or two by two?

- **Question:** what shape of board fits along an appendage?
- **Now:** two estimates, nothing drawn.
- **Alternatives:**
  - A column of four: 214 by 260 mm, one straight isolation barrier
    260 mm long, every channel an exact copy. (Both sizes grew on
    2026-11-27 with the D2PAK MOSFETs: the channel is 65 mm tall, not 50.)
  - Two by two: 338 by 160 mm, a U-shaped barrier about 600 mm long,
    FPGA signals up to 300 mm long, shortest supply copper.
- **Recommendation (the file's):** the column. One straight barrier
  is easier to check. Only you know the space along an appendage.
  Neither size has been checked against the largest board the
  fabricators accept (section 4).
- **Blocks:** the appendage board's layout; where the battery enters.
- **Detail:** board/appendage/architecture.md, section 5 and section
  8, question 10. features.md rows L and AB.

### 27. The FPGA on the battery side: the open choices (added 2026-11-28)

- **Question:** six choices, set out in
  [channel/fpga-plan.md](channel/fpga-plan.md) section 5:
  1. what a safe stop is when the logic side is lost (coast, ramp down,
     or brake, with the hardware stop after a delay);
  2. whether the channel may start without the logic side;
  3. **answered 2026-11-28: CAN only, no USB-C; the FPGA speaks CAN
     itself, CAN FD if it fits** (a trial shows it does: fpga/can).
     Still open: how is its flash updated, and is the Tang 25K still
     wanted;
  4. a hardware watchdog outside the FPGA: **answered, yes** (2026-11-28);
  5. who writes the FPGA design;
  6. iCE40UP5K or ECP5-25, after a trial build.
- **Now:** the side is chosen (decisions.md, 30); nothing is drawn.
- **Recommendation:** ramp down (or brake a turning wheel) with the
  hardware stop as a delayed backstop; the RP2040 loads the FPGA, with a
  flash footprint left; the watchdog, yes. Choices 3 and 5 are yours alone.
- **Blocks:** the schematic of the FPGA block (plan step 6). Steps 1 to 3
  of the plan can start without any of these.

### 28. After the audit: four decisions only the owner can make (added 2026-12-06)

**What to take away:** the audit's fixes are in, but four of its findings rest on choices that are yours. Until they
are made, the layout cannot be finished properly. They are in the order they should be decided.

**a. One board, or a base board and channel boards?**

- features.md wants a channel copied three or four times. The "channel" now carries things a robot needs once: the
  fuse, the battery switch, the power button, the USB socket, five supplies, the motion sensor. At 180 x 150 mm it
  cannot be tiled.
- **Recommendation:** split it. A base board with the battery entry, the supplies, USB and the motion sensor; channel
  boards with the bridge, the driver, the sensing and (if you keep one per channel) the FPGA.
- **If it stays one board:** nothing changes, but three motors need three fuses, three buttons and three USB sockets.

**b. The FPGA's package.**

- The ECP5 is in a 256-ball grid. Its supply capacitors belong under it, on the back. The back is the face that
  bolts to the frame, so they stand 20 mm away instead, which is too far to do their job (audit 2.5). This could not
  be fixed in the layout.
- **Option 1:** the same chip family in a 144-pin package with leads (Lattice lists the 12F and 25F so: data sheet
  page 100). Capacitors can then stand at the pins. The 25F has 24,000 logic cells; the design uses about 2,600.
- **Option 2:** allow a few small capacitors on the back, in a pocket cut in the insulating pad.
- **Recommendation:** option 1, decided together with (a).

**c. The board's copper: which fabricator, which stack-up, how thick.**

- Every current figure in `powerpaths.py` assumes 35 µm copper outside and 17.5 µm inside. No fabricator's page has
  been read for it. 60 A in 35 µm is 373 A per mm² in the phase copper (audit 2.3).
- Thicker copper (70 µm) halves that. But thick copper needs wider gaps between tracks, and the FPGA's ball grid
  needs 0.1 mm gaps. On one board the two pull against each other; on two boards (a) they do not.
- **Recommendation:** decide after (a). Then one of us reads that fabricator's figures into one file the checks use.

**d. Should the gate driver's supply pin come from the 12 V rail?**

- Its VM pin is rated 80 V and is on the bus today. TI allows a separate supply for it (SLVSDY6A page 4). On 12 V it
  would never see a bus surge, and only the capacitors would still be 80 V parts.
- **What it costs:** the MOSFETs' gate voltage falls from about 10.5 V to about 8 V (page 12), so they run a little
  warmer; lesson 08 and `gatedrive.py` would be redone.
- **Recommendation:** not now. The new over-voltage trip covers the case (lesson 13). Worth doing if a motor above
  about 145 µH per phase is chosen.

Smaller, also yours: whether four seconds on the power button is acceptable (lesson 12; a design file can ask for
a faster flash clock); whether the logic side's 5 V needs protection against a steady wrong voltage (decisions.md,
35 n); whether the over-voltage trip should have its own latch and FPGA pin (35 f).

### Smaller decisions

Each changes one part or one line. The recommendation is the source
file's unless marked "mine".

| # | Question | Now | Alternatives | Recommendation | Detail |
|---|---|---|---|---|---|
| 14 | What voltage is the holding brake's coil? | No circuit | A 24 V brake needs a 24 V supply on the power side; a battery-voltage coil needs none | Choose the brake first | architecture.md, section 8, question 12 |
| 15 | Isolated CAN or plain? | Not drawn | Isolated: a larger chip and a third supply region | Plain: the barrier that matters already exists | architecture.md, section 6, "CAN"; question 13 |
| 16 | What does the tip connector carry? | Not decided | Power only; power and CAN; also a motor's three wires | None given in any file | features.md, open question 5 |
| 17 | The rows not yet answered from the first list | Proposals only | Row A (board measures the motor), sensor supply select, status lights, where the motion sensor sits, spare pins on a header, rows F and G | Each row's own proposal | features.md, open question 7 |
| 18 | Which permissive licence? | Not chosen | To be chosen after reading the candidates | None given | features.md, open question 8 |
| 19 | Larger resistors where the full bus voltage falls on one part? | 0603 parts rated 75 V; one sees close to 75 V at the ceiling | 0805 or 1206, or two in series | Change them; follows item 3 | bom.md, problem 5 |
| 20 | Do the bus capacitors count as the gate driver's "10 µF local"? | A 10 µF 100 V part in a size where none was found | Count the bus capacitors, or a larger case | Count them, if six hybrids go beside the half-bridges | bom.md, problem 3; lesson 09, "Recommendation" |
| 21 | May `budget.py` and lesson 10 join `make check`? | Neither is in it; both authors were not allowed to edit the Makefile | Leave them out | Yes | architecture.md, question 14; lesson 10, top |
| 22 | May TI's own simulation model of the MOSFET be downloaded? | Not downloaded: the rules say ask first | Check lesson 08 against the datasheet's own switching times instead | Mine: try the datasheet times first; no download needed | lessons-review.md, finding 8 |
| 23 | Amplifier gain 20 or 40? | "Not decided anywhere": lessons 03 and 05 use 20, lesson 08 argues from 40 | 20 reads to ±140 A, 40 to ±70 A by lesson 10 (lesson 05 says ±165 A, lesson 08 ±82.5 A) | 20 (lesson 10) | lessons-review.md, finding 7 and disagreements table |
| 24 | What kind of encoder port? | Not drawn | Plain inputs; a differential receiver; a two-way transceiver; SPI | A differential receiver on every port, 3 pins each | architecture.md, section 7 |
| 25 | A gentle start when the battery is plugged in? | Nothing | A 100 Ω pre-charge resistor and a small MOSFET; a hot-swap controller; nothing | Pre-charge. Without it the bus could ring towards 100 V | architecture.md, section 2, "Inrush" |
| 26 | Is the Bourns CSS2H-2512R-L500F the shunt? | No part on the board; KiCad's generic footprint, known to be wrong | Vishay WSLP2512 (half the power rating, four times the drift, a different footprint) | Bourns. Wait for item 2 before drawing the footprint (mine) | bom.md, section 1 |

## 3. Decisions already made for you today, to confirm or reverse

The numbers are those of board/decisions.md, which has 22 entries.

### (a) Probably uncontroversial

- 1: MOSFET is TI's CSD19532Q5B, 100 V. An 80 V part shares its
  footprint, so this can be swapped later.
- 2: gate driver is TI's DRV8353RS, one chip for driving, current
  amplifiers and a regulator.
- 5: three TI isolators that rest LOW when the FPGA side has no
  power.
- 8: filter and divider values copied from the reference board and
  rescaled for our voltage.
- 9: every chip is from TI, because its datasheets could be read.
- 11: board-level parts (fuse, brake resistor, CAN, socket and the
  rest) are left out of the prototype channel.
- 12: the schematic is generated by a script.
- 13: the board is laid out by a script.
- 14: front for parts and tracks, two whole inner planes, back for
  ground and heat islands.
- 17: ground and supply vias are placed after the signals.
- 19: the three chip selects moved to an isolator that rests HIGH, so
  no chip is selected while the FPGA is missing. No part added.
- 20: 1 kΩ in series with the two inputs that come from connectors.
  A 48 V mistake is not covered.
- 21: two regulator values corrected after lesson 07.
- 22: the copper beside each shunt widened from 2.4 mm to 3.8 to
  4.8 mm. Its limits are a design decision with no source.

### (b) Worth a second look

- 3: current measured in the low side. Lesson 10 shows what it costs.
  This is item 2 above.
- 4: converters that read one input after another. Lesson 10 puts the
  worst reading about 3.2 A wrong at 30 A, part of it from taking
  turns.
- 6: six switch commands per channel. The FPGA's pin count may force
  three. Item 1.
- 7: the driver's own 3.3 V regulator. The entry says "about 100 kHz";
  lesson 07 finds about 37 kHz at the board's 15 mA load. The entry
  was not corrected.
- 10: passives described by value only. bom.md now proposes part
  numbers and found three that do not fit their footprint or rating.
- 15: heat through 25 plated holes. The entry itself calls them the
  weakest link. Items 4 and 10.
- 16: a 3 mm isolation gap. A round figure; no safety standard was
  read. The layout review calls it ample for keeping a 50 V battery
  from an FPGA.
- 18: inner planes 0.2 mm from vias and pins. No fabricator's page
  gives a figure to check it against, and it is the same 0.2 mm that
  item 9 questions.

## 4. Things nobody could find out

Each line: the fact, why it could not be read, who could find it and
how.

| Fact | Why not | Who and how |
|---|---|---|
| Stock, price and lead time, every part | DigiKey answered "403 Forbidden" to an automated request; Mouser was not tried (bom.md, "Stock") | A person, on the two sites, before ordering |
| The Tang Primer 25K's free pins, connector part and pitch, pin voltage, supply current, and whether it is retired | Sipeed's download page did not load for an automated reader; the 75 is from its wiki page only (architecture.md, section 1) | You: open https://dl.sipeed.com/shareURL/TANG/Primer_25K in a browser, and look at the board you own. features.md row R: that it is the Primer 25K at all is a guess from the name |
| A spacing figure for 50 V copper | The usual standard, IPC-2221, is not free and was not read (checks-and-layout-review.md, detail 6) | You, by buying or borrowing the standard; or name a figure as a design decision |
| How fast the gate driver's amplifier really settles | The datasheet gives typical figures with no maximum (lesson 10, "does not cover") | A measurement on the first board; or a question to TI |
| Two places where the gate driver's datasheet disagrees with itself: a register's power-on value, and a pin's bias current (100 µA or 100 nA) | Both readings are in the document (lesson 08, "Do not rely on the reset values"; lesson 07, "does not cover") | A built board; or a question to TI. Writing the register makes the first not matter |
| Second makers' datasheets: Murata, TDK, Würth, Diodes Inc. | Sites refused automated access or returned error pages (bom.md, problem 8) | A person with a browser; then Claude can read the saved files |
| A 100 µF 100 V electrolytic that fits, and its ripple rating | Search snippets only; copies fetched were error pages (bom.md, problem 2; lesson 09, "does not cover") | A person with a browser. Not needed if the hybrids of item 3 are accepted |
| The Panasonic hybrid's figures, a second time | The catalogue was read by lesson 09's author, but no copy was kept for the reviewer (lessons-review.md, finding 13). Its 80 V row is marked "NEW" | Anyone: re-read page 42 at the address in lesson 09 |
| The Bourns shunt's derating above 70 °C and its pulse rating at 0.5 mΩ | Only in a picture not read; the pulse chart has no 0.5 mΩ curve (bom.md, section 1) | Claude can read the picture; the pulse figure needs a question to Bourns |
| Capacitance left under voltage for the small ceramics | The curves are pictures; only the 2.2 µF one was opened (bom.md, section 3) | Claude, given time |
| What current a wire and its solder joint may carry | No source found (bom.md, problem 7) | The wire maker's datasheet, once a wire is chosen |
| Fabricators' figures for hole to inner copper, largest board, largest assembled board, copper thickness options, filled holes | Not on the pages read, or not recorded in the project (decisions.md, 18; architecture.md, sections 4 and 5) | A person: the three fabricators' sites, or an email to each |
| Hole plating, the insulating pad, the frame's temperature, heat capacities | All assumed (lesson 06; channel/README.md) | The fabricator's page for plating; a pad maker's datasheet once a pad is chosen; a thermocouple on a built board for the rest |
| The MOSFET's resistance at 150 °C | A graph read by eye: "about 2.0 times" in lesson 08, not read in the layout review | Claude, from the graph, more carefully; then a measurement |
| The battery's own resistance and its lead's inductance | No battery is chosen; lesson 09's lead is assumed (architecture.md, "Inrush") | You: choose the battery; then its datasheet or a measurement |
| How much current our motors send back when braking | Depends on the robot's mass, speeds and gearing (architecture.md, section 3) | You, once a leg is designed |
| The board's stray inductance | 10 nH is assumed (lesson 08; lesson 09) | An oscilloscope on the first board |
| Whether the gate driver keeps its settings through sleep, and how it floats a phase with three commands | Not read (architecture.md, sections 1 and 6) | Claude: the datasheet is to hand |
| Every part in the power entry, brake, CAN, identity and encoder sections | Part classes only; no datasheet read (architecture.md, "does not cover") | Claude, part by part, once items 5 to 8 are decided |
| Where two documents came from | KEMET's part-sheet address and Amass's were not recorded (bom.md, sections 2 and 6) | Claude: fetch again and record |
| Cell voltages | 3.7 and 4.2 V per cell are general figures, not from a battery datasheet (features.md, row N) | You: the battery's datasheet |

## What this file does not cover

- **Faults that need a fix, not a decision.** They are in
  board/STATUS.md, "Found and not fixed", and in the three reviews.
- **Anything not written down today.** Every item cites its file; no
  question was added.
- **Whether the recommendations are right.** Most are the source
  file's own. Those marked "mine" and the ones in items 2, 3, 4, 9, 10,
  11 and 12 are this file's reading of the sources, with no new
  calculation behind them.
- **The files were not all read to the last line.** The three reviews
  and lessons 07 to 10 were read for their findings and "does not
  cover" sections, not in full.
