# Baseline: a working VESC 6 style motor driver

This is not a lesson. It is a complete, existing motor driver design set
up to run on this machine, to build from and borrow from: a KiCad project
you can open, and a circuit file that simulates its power stage driving
our motor.

The KiCad project is the community
[vesc6_open_hardware](../../docs/reference/vesc6_open_hardware/SOURCE.md)
design by craigg96 (MIT licence), which follows Benjamin Vedder's
published VESC 6 schematics. Its author reports that it has been built
and run. `kicad/` is our working copy; the untouched original is in
`docs/reference/`.

Our copy is no longer identical to upstream. We are adding the features
of Trampa's current VESC 6, the MkVI, one block at a time.
[mkvi-features.md](mkvi-features.md) lists them all and what is done.
So far: [change 01, the switchable filters](#change-01-switchable-filters).

## What is here

| File | What it is |
|---|---|
| `kicad/` | The KiCad 9 project: schematic (6 sheets) and 4-layer board |
| [changes/](changes/01_switchable_filters.py) | One script per change we make to `kicad/`. Run on the untouched upstream files, they reproduce ours. |
| [mkvi-features.md](mkvi-features.md) | The MkVI's features, the evidence for each, and what is done |
| [datasheet-log.md](datasheet-log.md) | Where every chip connection we added comes from |
| [changes/01_switchable_filters_board.py](changes/01_switchable_filters_board.py) | The board half of change 01: places and connects the new parts |
| [changes/boardlib.py](changes/boardlib.py) | Helpers for changing a board by script, including a small track router |
| [board_quality.py](board_quality.py) | Layout checks beyond DRC: ground under tracks, decoupling, track width, supply planes |
| [kicad/VESC6_OPEN_HARDWARE.kicad_dru](kicad/VESC6_OPEN_HARDWARE.kicad_dru) | Our custom KiCad rule: measured signals keep away from switching nets |
| [kicad_values.py](kicad_values.py) | Reads part values and wiring out of the KiCad schematic |
| `kicad_values.inc` | Generated: those values, in the form the simulator reads |
| [power_stage.cir](power_stage.cir) | The circuit file: inverter, motor and sensing |
| [filters.cir](filters.cir) | A second circuit file: the two filters alone, swept across frequency |
| [run.py](run.py) | Runs every check below |
| `out/` | Generated: KiCad reports, netlist, a PDF of the schematic, simulation data |

To open the design:

```bash
kicad sim/baseline_vesc6/kicad/VESC6_OPEN_HARDWARE.kicad_pro
```

To run the checks:

```bash
python3 sim/baseline_vesc6/run.py
```

## How the KiCad file and the circuit file are tied together

The circuit file does not have part values typed into it. They flow from
the schematic:

    KiCad schematic
        │  kicad-cli exports the netlist: every part, every connection
        ▼
    kicad_values.py ── checks 69 wiring facts the simulation assumes
        │  writes the values
        ▼
    kicad_values.inc ──► power_stage.cir ──► ngspice ──► compared with hand calculations

Resistors and capacitors in the circuit file use the schematic's own
reference numbers (R32, C29 and so on). Change a value in KiCad, run
`run.py`, and the simulation uses the new value.

To confirm the checks have teeth, changes were planted in a scratch
copy, and each was caught:

- one divider resistor changed from 39 kΩ to 47 kΩ
- one net label renamed
- the phase A filter connected to phase B's divider
- the two filter control lines swapped at the microcontroller
- one slow-filter capacitor made ten times too large

## The four checks

### 1. KiCad's own rule checks

KiCad has two automatic checks. **ERC** (electrical rules check) looks at
the schematic for things like unconnected pins. **DRC** (design rules
check) looks at the board for spacing problems and for differences from
the schematic.

The upstream design does not pass them cleanly. `run.py` records what
they report and fails if that changes, so anything we alter in `kicad/`
shows up.

| Finding | Upstream | Now | What it means |
|---|---|---|---|
| ERC: labels with no matching pin on the parent sheet | 9 | 8 | Signals named on the microcontroller sheet that are never brought out. Unused pins. |
| ERC: labels not connected to anything | 7 | 6 | The other end of the same unused signals. |
| ERC: power pin not driven | 4 | 4 | KiCad cannot see what supplies a power pin. Usually a missing marker in the drawing, not a missing wire. Not confirmed for each. |
| DRC: copper zones intersect | 2 | 2 | Two filled copper areas on the supply net overlap with equal priority. Same net, so not a short. |
| DRC: our keep-away rule | not checked | 42 | Places where a measured signal runs within 0.5 mm of a switching net. All in upstream copper. See [Layout checks beyond DRC](#layout-checks-beyond-drc). |
| DRC: unrouted connections | 0 | 0 | Every connection in the board file is routed. |
| Parity: connector names | 13 | 13 | Six connectors have different reference names on the board than in the schematic, and one name is used twice. |
| Parity: parts with no footprint on the board | 0 | 0 | Was 18 after the schematic half of change 01. The board half placed them. |
| Parity: value differs between schematic and board | 0 | 0 | Was 6. The board half updated the values. |
| Parity: pad on a different net | 0 | 0 | Was 2. The board half connected the two control pins. |
| Vias through the battery supply planes | 5 ground, 15 supply | 15 ground, 15 supply | Two ground vias per row of the filter column. Not a KiCad check: `run.py` counts them. |
| Other nets' tracks on the supply-plane layers, inside the supply area | 0 | 0 | The supply planes were left uncut. Also counted by `run.py`. |

"Parity" is KiCad comparing the schematic with the board. Library
warnings (about 250 from ERC and 115 from DRC) are not counted: the
symbols and footprints refer to part libraries that are not set up on
this machine.

None of the upstream findings has been fixed. The two ERC counts fell
because pin PD2, an unused label upstream, now has a job.

**The board now matches the schematic again.** After the schematic half
of change 01, three parity rows had grown: the schematic had moved ahead
of the board. The board half brought them back to zero. See
[Change 01 on the board](#change-01-on-the-board).

### 2. Wiring the simulation assumes

69 facts read from the netlist, for example "shunt R32 sits between the
phase A switch node and motor connector P10" and "switch U11's control
pin is on PHASE_FILTER". All hold. 37 are about the upstream design and
32 about change 01.

### 3. KiCad values against the firmware

The project ships with the configuration file its firmware was built
with. That file states what the software believes about the hardware,
which makes it an independent source to compare against.

| Quantity | KiCad or model | Firmware |
|---|---|---|
| Shunt resistance | 0.5 mΩ | 0.5 mΩ |
| Divider resistors | 39 kΩ over 2.2 kΩ | 39 kΩ over 2.2 kΩ |
| Amplifier gain | 20 | 20 |
| Logic supply | 3.3 V | 3.3 V |
| PWM frequency | 30 kHz | 30 kHz |
| Pin that switches the current filter | PD2 | PD2 |

### 4. Simulation against hand calculations

**The test.** The rotor is held still. Phase A is given a slightly higher
duty cycle (52 %) than B and C (49 % each), on a 24 V bus at 30 kHz. A
steady current flows out through A and returns, split equally, through B
and C.

**Hand calculation, first attempt.** The average voltage of a switch node
is duty × bus voltage, so A sits 0.03 × 24 = 0.72 V above B and C. The
current sees one winding in series with two in parallel, which is 1.5
times the resistance of one path. One path is the winding, the shunt and
a MOSFET: 39 + 0.5 + 3 = 42.5 mΩ.

    I = 0.72 V / (1.5 × 42.5 mΩ) = 11.29 A

**Hand calculation, with dead time.** During dead time both switches in a
leg are off, and the motor current flows through a diode instead. Which
diode depends on the direction of the current. Phase A is pushing current
out, so its node drops to just below ground: A loses voltage. B and C are
taking current in, so their nodes rise to just above the bus: they gain
voltage. With 100 ns of dead time in a 33.3 µs period, each leg shifts by
0.3 % of the bus voltage, in opposite directions:

    Difference: (0.03 − 2 × 0.003) × 24 V − 0.008 V of diode drop = 0.568 V
    I = 0.568 V / (1.5 × 42.5 mΩ) = 8.91 A

**Result.**

| Quantity | Simulation | Hand | Difference |
|---|---|---|---|
| Phase A current | 8.915 A | 8.913 A | 0.02 % |
| Phase B current | −4.457 A | −4.456 A | 0.02 % |
| Current signal A, above midpoint | 89.1 mV | 89.1 mV | 0.02 % |
| Current signal B, above midpoint | −44.6 mV | −44.6 mV | 0.02 % |
| Phase A voltage reading | 0.6609 V | 0.6609 V | under 0.01 % |
| Phase B voltage reading | 0.6327 V | 0.6327 V | 0.01 % |
| Bus voltage reading | 1.2814 V | 1.2816 V | 0.01 % |

The script fails if a current differs by more than 2 % or a voltage
reading by more than 1 %.

![Simulation result](power_stage.png)

## Change 01: switchable filters

**The idea.** A filter trades speed for smoothness. A slow filter gives a
clean reading that lags behind the real signal; a fast one follows
quickly and lets noise through. The MkVI does not choose. It puts a
switch on each filter, and the controller picks per situation.

**The circuits** are copied from the official MK5 schematic. The part
that does the switching is an analog switch: a small chip that connects
or disconnects two of its pins when a third is driven high.

- **Phase voltage filter** (three, on the gate driver sheet). A 100 nF
  capacitor from each divider's middle point to ground, with the switch
  in its ground connection. Switch open: no filter. Switch closed: a
  filter at 764 Hz.
- **Current filter** (three, on the power sheet). The fixed filter
  becomes 1 kΩ with 1 nF. The switch adds 15 nF beside the 1 nF.

Two microcontroller pins, unused upstream, drive the switches: PC13 for
the phase filters and PD2 for the current filters. These are the pins
the official firmware uses on the MkVI.

**Hand calculations.** A resistor R feeding a capacitor C passes
frequencies below 1 / (2π R C) and reduces those above. That frequency
is the cutoff.

    Current filter, fast:  1 / (2π × 1 kΩ × 1 nF)     = 159 kHz
    Current filter, slow:  1 / (2π × 1 kΩ × 16 nF)    = 9.95 kHz
    Phase filter on:       1 / (2π × 2.08 kΩ × 100 nF) = 764 Hz
    Phase filter off:      1 / (2π × 2.08 kΩ × 6 pF)   = 12.7 MHz

The 2.08 kΩ is what the capacitor sees looking back into the divider:
39 kΩ and 2.2 kΩ side by side. The 6 pF is the open switch's own
capacitance, from its datasheet; "off" is a filter too, just one far
above anything we care about.

With the phase filter on, the reading stops being a square wave and
becomes its average plus a ripple. Each period the capacitor charges
towards 1.28 V for the 17.2 µs the node is high, then discharges towards
zero for the remaining 16.1 µs. Its time constant, R × C, is 209 µs, six
times longer than the period, so it moves only a little each way:

    Ripple ≈ 1.28 V × 17.2 µs × 16.1 µs / (33.3 µs × 209 µs) = 51 mV
    plus 1.28 V × 7.5 Ω / 2.09 kΩ = 5 mV that the switch's own
    resistance lets straight through
    Total ≈ 56 mV

`run.py` uses the exact exponential form in place of the first line,
which gives 55.4 mV.

**Result.**

| Quantity | Simulation | Hand | Difference |
|---|---|---|---|
| Current filter cutoff, fast | 158.2 kHz | 159.2 kHz | 0.60 % |
| Current filter cutoff, slow | 9.88 kHz | 9.95 kHz | 0.65 % |
| Phase filter cutoff, on | 761.6 Hz | 764.2 Hz | 0.34 % |
| Phase filter cutoff, off | 12.74 MHz | 12.74 MHz | 0.01 % |
| Phase A reading with filter on, average | 0.6609 V | 0.6609 V | 0.01 % |
| Phase A reading with filter on, ripple | 55.6 mV | 55.4 mV | 0.23 % |
| Current signal A with slow filter, above midpoint | 89.2 mV | 89.1 mV | 0.04 % |

The script fails if a cutoff differs by more than 2 %, the ripple by
more than 3 %, or an average by more than 1 or 2 %.

**The remaining gaps.** The first three cutoffs come out slightly low in
the simulation because the hand formula treats the switch as perfect.
Open, it still adds 6 pF to the 1 nF. Closed, its 7.5 Ω sits in series
with the capacitor.

**What the filters do to the signals in our test:**

- Phase A voltage reading: swings 1314 mV with the filter off, 56 mV
  with it on.
- Current signal ripple: 3.1 mV on the fast setting, 0.6 mV on the slow
  setting. At 10 mV per amp that is 0.31 A and 0.06 A of apparent ripple
  against 0.40 A of real ripple, so even the fast setting hides some.

**What this does not cover.**

- **The board.** The 18 new parts are in the schematic only.
- **Delay.** A filter that removes ripple also delays the signal. The
  cutoff frequencies are checked; the delay each causes in a control
  loop is not.
- **Switching while running.** The model runs with the switches open,
  then again with them closed. It never changes them mid-run.
- **The open switch's protection diodes.** With the phase filter off,
  the switch pin can dip below ground. A hand calculation in
  [datasheet-log.md](datasheet-log.md) shows the current is within the
  datasheet's limit. The simulation does not model it.
- **The real chip.** The switch is a 7.5 Ω resistor when closed and 6 pF
  when open: the datasheet's typical figures.
- **The MkVI's actual values.** These are the MK5's.

## Change 01 on the board

**What to take away:** the 18 new parts are placed and connected on the
board by a script, and KiCad's rule check finds nothing new. That shows
the board is *connected as the schematic says* and *keeps its clearances*.
It does not show the layout is electrically good. A person has to review
it before anyone builds it.

### Terms

- **Footprint:** the pattern of copper pads one part is soldered to.
- **Track:** a copper line joining pads.
- **Layer:** this board has four sheets of copper. `F.Cu` is the front,
  `B.Cu` the back, `In1.Cu` and `In2.Cu` are inside.
- **Via:** a small plated hole that joins a track on one layer to a track
  on another.
- **Zone, or fill:** an area flooded with copper of one net. Most of this
  board's spare area is ground fill. Two zones carry the battery supply.
- **Clearance:** the smallest gap allowed between copper of different
  nets. Here 0.2 mm.
- **DRC** (design rule check): KiCad's test that every clearance is kept
  and every connection is made.

### Where the parts went, and why

- **On the back.** The front is full. Upstream has no parts on the back.
  The cost: the board now needs parts soldered on both sides. Whether
  anything is meant to sit against the back (a heat sink, a case) is not
  known. No reference, design decision.
- **Away from the battery supply planes' copper.** The bottom strip and
  the right-hand end of the front layer and of `In1.Cu` are the battery
  supply. No new track was put on those two layers there. Ten ground
  vias do pass through them: see below.
- **Five filters in one column** under the big supply capacitors, where
  the back is completely empty. The sixth (phase B) sits beside the
  microcontroller.

Under the supply planes only the back layer is free, and tracks on one
layer cannot cross. So the column is planned, not searched:

| Net | How it reaches each filter |
|---|---|
| Measured signals (5) | Side by side up a channel on the left, each turning in at its own row |
| Control lines (2) | Straight down the column **under the switches**, between their two rows of pins |
| 3.3 V supply | Over the top, then down through the supply pad of every decoupling capacitor |
| Ground | Two vias per row down to the ground layer `In2.Cu`: one between the filter capacitor and the switch, one beside the decoupling capacitor |

The ground vias are there because the tracks above fence the inside of
the column off from the ground fill. The first trial had every ground pad
in the column unconnected. DRC reported it.

From the column, each net runs along the back to a via beside the
microcontroller, and from there on `In1.Cu` to where the net already
was. That last stretch was found by a search (below), not planned.

### The boxed-in pin

The phase filter's control line belongs on microcontroller pin 2 (PC13).
Upstream leaves that pin unused, and fenced in: the reset track passes
above the pad row, pin 1's supply track and the crystal's track close the
front below it, and a bundle of tracks fills the back underneath.

There is one place a via fits, at (78.185, 26.81) mm, and only if:

- **it is the small size,** 0.6 mm across with a 0.3 mm hole. The board's
  own limits allow it and upstream uses that size in three places.
- **pin 1's supply track moves.** It used to leave its pad and then turn.
  It now turns 0.5 mm earlier, inside the pad, and reaches the same
  capacitor. This is the only upstream copper that was moved.

The margins, by hand:

    front, to the corners of pads 1 and 3:
      sqrt(0.35² + 0.385²) = 0.520 mm, less the via's 0.3 mm radius = 0.220 mm
    back, to the CURR_C track running diagonally past:
      0.647 mm, less half the track (0.125) and the via's radius (0.3) = 0.222 mm

Both are 0.02 mm over the 0.2 mm clearance. DRC passes, but this is the
weakest point of the layout. A fabricator's tolerance on hole position is
larger than 0.02 mm. That figure is general knowledge, not from a
fabricator's datasheet.

### How it was built

[01_switchable_filters_board.py](changes/01_switchable_filters_board.py)
uses `pcbnew`, KiCad's own Python module. Which pad joins which net is
read from the schematic's netlist, so a typing slip cannot make the board
disagree with the schematic. Positions and the planned tracks are typed
into the script.

The searched tracks come from a small router in
[boardlib.py](changes/boardlib.py). It lays a grid of points 0.1 mm
apart, works out each point's distance to other nets' copper, and finds
the cheapest path through points with enough room. Its header explains
it in full.

Run on the upstream board file, the script reproduces ours byte for byte.

What it added:

| | Upstream | Now |
|---|---|---|
| Footprints | 131 | 149 |
| Track pieces | 1345 | 1533 |
| Vias | 320 | 344 |
| Track on the back | 1803 mm | 2089 mm |
| Track on `In1.Cu` | 0 | 89 mm |
| Track on the front | 1148 mm | 1153 mm |

### How it was checked

| Check | Result |
|---|---|
| DRC errors | 2, both upstream's own (two supply zones overlap) |
| Unrouted connections | 0 |
| Schematic against board | Back to the 13 upstream connector-name differences. No new part, value or net differs. |
| Supply planes left alone | 10 new ground vias through them, no other via, no track (`run.py`, step 1b) |
| Repeatable | A second build from the upstream file is byte-identical |
| Planted fault: one track of SENS_A removed | DRC reports 1 unrouted connection |
| Planted fault: C76 moved 0.5 mm towards the battery pin | DRC reports 3 clearance errors |
| Looked at | A rendered picture of the back, and a drawing of all layers with coordinates |

The two planted faults were run by hand on scratch copies. They are not
part of `make check`.

**What looking found, and what DRC found.** The pictures were how the
layout was planned: they showed where the back was empty and which pins
were fenced in. The real faults in the trials were all found by DRC, not
by eye:

- the bottom row was 0.4 mm from the battery input pin, which asks for
  1 mm;
- every ground pad in the column was cut off from ground;
- a searched track on the front cut the ground fill away from the
  microcontroller's own ground pin 12;
- two holes on one net were 0.14 mm apart.

All four are fixed, and the third is why the search now treats the front
as four times as costly as the back.

### What is not covered

- **Whether it works well.** Nothing here judges noise or current. The
  filter for each measured signal now hangs on 8 to 50 mm of extra track
  (phase B the shortest, current C the longest).
  The filters sit under the battery supply planes, with the ground layer
  `In2.Cu` between.
- **The inner ground fill is cut up more.** `In1.Cu` was unbroken ground
  under the microcontroller. It now carries 89 mm of signal track, and
  its ground fill is in more pieces than before. Every piece is still
  connected (DRC), and `In2.Cu` is still one unbroken piece.
- **Ten holes in the supply planes.** They narrow the plane from 11.3 mm
  to 8.9 mm where they sit. Its narrowest point, upstream's own, is
  unchanged at 6.45 mm. The current through it was not calculated.
- **The 0.02 mm margin** at the boxed-in pin.
- **Assembly.** Parts on both sides. Labels on the back overlap each
  other (17 silkscreen warnings, cosmetic, not fixed).
- **The footprint.** KiCad's `SOT-23-5` has still not been compared with
  TI's package drawing.
- **KiCad's own editor.** The file has not been opened in it. `kicad-cli`
  and `pcbnew` read, check and render it.
- **Nothing has been sent anywhere.** This is a file on disk.

## Layout checks beyond DRC

**What to take away:** DRC asks "is it connected, and is every gap wide
enough?". It does not ask whether the layout is sensible. Five rules of
thumb are now checked as numbers, in `run.py` steps 1c and 1d. They do
not show the board is quiet. They show it avoids five known ways of being
noisy or weak. Every limit is a design decision with no reference.

[board_quality.py](board_quality.py) holds four of the checks and
explains the reasoning for each. The fifth is a KiCad custom rule in
[kicad/VESC6_OPEN_HARDWARE.kicad_dru](kicad/VESC6_OPEN_HARDWARE.kicad_dru).

| Rule of thumb | Limit | Result |
|---|---|---|
| Measured-signal tracks keep 0.5 mm from switching nets | 0.5 mm, same layer | 42 breaches, all upstream's; none in the new tracks |
| Ground on the layer beneath every signal track | no gap over 2 mm | longest gap 1.62 mm; 37 of 682 mm has no ground beneath |
| Decoupling capacitor within reach | each distance under 3 mm | worst 1.74 mm |
| Track wide enough for its current | 5 times the current | at least 88 times |
| Supply plane not made narrower than it already was | upstream's narrowest cut | unchanged at 6.45 mm (front) and 7.90 mm (`In1.Cu`) |

### What the checks found

- **The decoupling capacitors were not doing their job.** In the first
  layout, five of the six had their ground pad 5.5 to 7.2 mm from the
  nearest ground via. Fixed: one more ground via per row, and one beside
  U12. The worst distance is now 1.28 mm.
- **Change 01 took the ground from under four older tracks.** Upstream's
  longest gap on these nets was 0.70 mm, which is the clearance hole
  around a via. It is now 1.62 mm, where a new `In1.Cu` track runs
  directly under an upstream front-layer track near the microcontroller.
  Within the limit, and worse than before. Not fixed.
- **Upstream runs measured signals beside gate-drive tracks.** The 42
  breaches are current-sense and voltage-sense tracks running as close
  as 0.2 mm to gate-drive tracks and vias, on the back, on the way from
  the gate driver to the MOSFETs.
  This is a finding about the upstream layout. Nothing was changed.
- **The new ground vias cost supply-plane width.** 11.3 mm down to 8.9 mm
  where they sit. Still wider than the plane's own narrowest point.

### The track width figure, by hand

The formula is the one usually quoted from the standard IPC-2221. It is
written from memory. The standard is not free and was not read. That is
why the check asks for a factor of 5.

    area of a 0.25 mm track in 35 µm copper, in square mils (1 mil = 0.0254 mm):
      (0.25 / 0.0254) × (0.035 / 0.0254) = 9.84 × 1.378 = 13.56
    current for a 10 °C rise, outer layer:
      0.048 × 10^0.44 × 13.56^0.725 = 0.048 × 2.75 × 6.62 = 0.88 A
    inner layer: half that, 0.44 A

    largest currents (from the schematic's values):
      phase voltage reading   60 V / (39 kΩ + 2.2 kΩ) = 1.5 mA
      current reading         3.3 V / 1 kΩ            = 3.3 mA
      control lines           assumed 1 mA
      3.3 V supply            assumed 10 mA

    tightest case: 3.3 V supply, 0.88 A / 0.010 A = 88

The 35 µm copper thickness is assumed. The board file's layer stack was
not read.

### Each check has a planted fault

| Check | Fault planted | What happened |
|---|---|---|
| Keep-away | A signal track 0.35 mm from a gate-drive track | KiCad's count went from 42 to 43 |
| Ground beneath | A 3 mm signal track on the front, over the supply plane | Gap of 3.1 mm reported |
| Decoupling | C76's ground via removed | Worst distance became 4.78 mm |
| Track width | The 3.3 V track asked to carry 0.3 A | Fails |
| Supply plane | Four more vias in a row across it | Narrowest cut fell to 6.45 mm |

These run in `make check` every time.

### What these checks do not cover

- **Different layers.** The keep-away rule compares copper on the same
  layer. A quiet track directly over a loud one passes.
- **Only change 01's nets** for ground, decoupling and width. The rest of
  the board is not measured.
- **Corners.** The ground check measures each straight piece of track
  alone, so a gap that runs round a corner counts as two shorter gaps.
- **How much noise.** None of this is a simulation. A rule of thumb says
  which layout is likely better. It does not say whether either is good
  enough for this motor.
- **Pads.** The keep-away rule covers tracks only. The divider resistors
  sit directly on the motor phases and cannot be kept apart.

## What the baseline shows about our motor

- **Dead time removes a fifth of the current.** 100 ns sounds negligible,
  but it turned 11.29 A into 8.91 A. The D5065's resistance is so low
  that the whole drive voltage is only 0.7 V, so small voltage errors are
  large current errors. A controller cannot simply command a duty cycle
  and expect a current; it has to measure the current and correct.
- **The current signal is small.** 10 mV per amp, on a 3.3 V range
  centred at 1.65 V. That gives room for about ±165 A, far more than our
  board needs. A larger shunt or more gain would use the range better at
  10 A.
- **The phase voltage reading is a raw square wave unless filtered.**
  With the phase filter off, the reading is either near 0 V or near
  1.28 V. Only its average, or a sample at a known instant, means
  anything. With the filter on it is the average, at the cost of delay.
- **Ripple here is small: 0.40 A peak to peak.** That is despite 16 µH.
  With the rotor still, all three legs switch almost together, so there
  is very little time each period when the winding sees a net voltage.
  Ripple grows as the motor speeds up and the duty cycles spread apart.
  This figure is read from the simulation and has no hand calculation
  yet.

## How this design differs from the official VESC 6 MK5

Compared with the [MK5 schematic review](../../docs/reference/vesc6/README.md),
from this project's netlist:

| | Official MK5 | Our copy |
|---|---|---|
| MOSFETs | IRF7749 | STL130N6F7 |
| Bulk bus capacitors | 2 × 680 µF | 4 × 220 µF |
| Current signal filter | 1 kΩ with 1 nF, plus a switchable 15 nF | The same, since change 01. Upstream: 100 Ω with 4.7 nF, fixed (339 kHz). |
| Phase voltage filter | Switchable 100 nF | The same, since change 01. Upstream: none. |
| Filter switch chip | MC74VHC1GT66 | SN74LVC1G66 |
| Bus divider | With a series MOSFET | Plain divider |
| Logic supply | TC2117 linear regulator | LM3671 switching regulator |
| Motion sensor | BMI160 | LSM6DS3 |
| Bluetooth module | NRF51822 | None |

The two switchable filters were the detail most worth copying from the
MK5. Change 01 added them.

## What the circuit file models, and what it does not

Modelled, with values from KiCad: the three shunts, the three current
filters and the three phase dividers (each with its switchable part),
the bus divider, the bus capacitors.

Stand-ins, each marked in the circuit file:

| Real part | Stand-in | Status |
|---|---|---|
| MOSFETs Q1 to Q6 | Ideal switch with 3 mΩ on-resistance, plus a diode | Placeholder. Needs the STL130N6F7 datasheet. |
| Gate driver U3 | Ideal on/off commands with 100 ns dead time | Placeholder. Dead time is set by R13; needs the DRV8301 datasheet. |
| Amplifiers U5 to U7 | Ideal gain of 20, output centred on half the supply | Gain is from Analog Devices' product page and matches the firmware. The centring is inferred from how the reference pins are wired and has not been checked in the datasheet. |
| Filter switches U11 to U16 | 7.5 Ω when closed, 6 pF when open | Typical figures from the SN74LVC1G66 datasheet, read and cited in [datasheet-log.md](datasheet-log.md). |
| Bench supply | 24 V with 10 mΩ of lead resistance | Assumed. |

Not modelled at all: the gate resistors and switching edges (lesson 02
covers one edge), capacitor losses, wiring inductance, the regulators,
the microcontroller, and any control loop. The motor is a resistor and
inductor per phase with the rotor still, so there is no back-EMF.

So the agreement in the table above shows that the circuit file is wired
as intended and that the arithmetic is understood. It does not show that
the real board behaves this way.

## Building from here

- **Borrow blocks.** The schematic sheets in `kicad/` are a worked
  example of every block in our [system map](../../docs/system-map.md).
- **Replace stand-ins with real behaviour** one at a time, each with its
  datasheet read and cited, and watch which numbers move.
- **Spin the motor.** Adding back-EMF and sinusoidal duty cycles turns
  this into lesson 05's three-phase model.
- **Carry on through the MkVI's features.** [mkvi-features.md](mkvi-features.md)
  lists what is left and suggests an order. Each change gets a script in
  `changes/`, entries in the datasheet log, and checks in `run.py`.
- **Lay out the new parts on the board.** Until then the schematic is
  ahead of the board, and the parity counts above say by how much.
