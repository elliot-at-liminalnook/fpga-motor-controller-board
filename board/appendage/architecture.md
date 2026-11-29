# The appendage board: a first proposal for everything round the channels

Written 2026-11-25. A proposal. Nothing here is decided, drawn or
built. The owner decides; section 8 lists the questions.

## What to take away

1. **The FPGA board is short of pins.** Four channels with every signal
   on its own pin need 108. Sipeed's page gives the Tang Primer 25K
   75. It fits (72) only by sharing wires, adding a small expander chip
   and giving up three of the six switch commands per channel.
2. **The battery must not be plugged straight onto the board.** Four
   channels' capacitors can ring the supply towards 100 V, above the
   gate driver's 80 V limit. A pre-charge resistor fixes it.
3. **Supply copper on the board is thin for 104 A.** Bringing the
   battery in at the middle of the row of channels, not the end, cuts
   the heat in it from about 14 W to about 6 W.
4. **The stop line can reach every gate driver without the FPGA** with
   one logic gate per channel on the FPGA side. The channel itself does
   not change.
5. **Two layouts are offered:** a column of four (214 by 260 mm, one
   straight isolation barrier) and two by two (338 by 160 mm, a
   U-shaped barrier). The first is recommended.

The arithmetic is in [budget.py](budget.py). Run it from the project
root with `python3 board/appendage/budget.py`. It is not yet part of
`make check`: this task was told to change nothing outside this folder.

Sources used throughout: **DRV** is the gate driver's datasheet
(DRV8353RS, SLVSDY6A). **Sipeed wiki** is
https://wiki.sipeed.com/hardware/en/tang/tang-primer-25k/primer-25k.html,
read 2026-11-25. Anything marked **unverified** was not read from a
maker's document and must be before it is relied on.

---

## 1. The blocks, the wires between them, and the FPGA's pins

**What it is:** a map of the board's parts and of every wire that goes
from one part to another, saying which side of the isolation barrier
each wire is on.

The **isolation barrier** is the gap that no copper crosses. On one
side is the **power side**: battery, MOSFETs, gate drivers. On the
other is the **FPGA side**: the FPGA module, CAN, encoders. Signals
cross through **isolators**, chips that pass a signal with no
electrical connection.

### The blocks

Power side:

- **Power entry:** battery connector, fuse, reverse-polarity
  protection, pre-charge, power switch (section 2).
- **Supply spine:** the copper that carries the battery to each channel
  (section 4).
- **Brake chopper:** the brake resistor and its switch (section 3).
- **Channels 1 to 4, power side:** as prototyped in `board/channel`.
- **Holding-brake drivers:** one switched output per channel.

Across the barrier:

- **Each channel's three isolators** (already in the channel).
- **One or two board-level isolators** for the power switch, the
  holding brakes and status.

FPGA side:

- **FPGA socket** for the Tang Primer 25K.
- **Stop gates:** one logic gate per channel (section 6).
- **Network connectors:** CAN, the stop line, logic power; one in, one
  out, so boards chain.
- **Encoder ports:** two per channel (section 7). **Limit-switch
  inputs:** one per channel.
- **Identity chip, status lights, 3.3 V and 5 V regulators.**

### Every net between blocks

"P" is the power side, "F" the FPGA side, "X" crosses the barrier
through an isolator.

| Net | From | To | Side | Count |
|---|---|---|---|---|
| Battery + and − | connector | power entry | P | 2 |
| Switched bus + and − | power entry | spine, each channel, brake chopper | P | 2 |
| Motor wires | each channel | motor connector | P | 3 per channel |
| Motor temperature, force sensor | connectors | channel's converter | P | 2 per channel |
| Holding-brake coil | brake driver | connector | P | 2 per channel |
| Brake resistor terminals | brake chopper | resistor | P | 2 |
| Six switch commands | FPGA | channel | X | 6 per channel |
| Enable | stop gate | channel | X | 1 per channel |
| nFAULT | channel | FPGA | X | 1 per channel |
| SCLK, MOSI, MISO, three chip selects | FPGA | channel | X | 6 per channel |
| Two filter controls | FPGA or expander | channel | X | 2 per channel |
| Holding-brake command | expander, gated by the stop line | brake driver | X | 1 per channel |
| Power-switch command | FPGA | power entry | X | 1 |
| Bus is up, brake resistor is on, over-voltage tripped | power side | FPGA | X | 3 |
| Enable request (EN_F) | FPGA | stop gate | F | 1 per channel |
| RUN (the stop line) | network connector | every stop gate, FPGA | F | 1 |
| Stop request | FPGA | RUN, through a transistor | F | 1 |
| CAN TX, RX | FPGA | CAN transceiver | F | 2 |
| CANH, CANL | transceiver | network connectors | F | 2 |
| Logic power and ground | network connector | regulators | F | 2 |
| Encoder signals | encoder port | FPGA | F | 3 per encoder |
| Limit switch | connector | expander | F | 1 per channel |
| Identity chip | chip | FPGA | F | 2 |
| +3V3_F, GND_F | regulator | each channel header | F | 2 |

Isolated signals: 16 per channel today, 17 with the holding brake, plus
4 for the board. About 72 in all for four channels.

**A catch with the holding brake.** The channel has two spare isolator
channels, on the isolator that rests HIGH (decisions.md, 19). A brake
command resting HIGH would release the brakes when the FPGA is
unplugged. That is the wrong way round. So the brake commands go
through a new board-level isolator that rests LOW. The channel's
20-pin header also has no free pin.

### Counting the FPGA's pins

The channel's header (`HEADER` in `board/channel/circuit.py`) has 20
pins: 4 are power and ground, 16 are signals (six switch commands,
enable, nFAULT, SCLK, MOSI, MISO, three chip selects, two filter
controls).

What each channel adds: two encoders at 3 wires each, one limit
switch, one holding-brake command. That is 8, so 24 per channel.

What the board adds: CAN 2, identity chip 2, stop line 2 (read it,
request it), status lights 3, power status 3. That is 12.

| Scheme | 4 channels | 3 channels |
|---|---|---|
| A. Every signal on its own pin | 108 | 84 |
| B. A, with SCLK and MOSI shared by all channels | 102 | 80 |
| C. B, with slow signals (limit switches, brakes, filters, lights, power status) through a 4-wire expander chip | 84 | 66 |
| D. C, with three switch commands per channel, not six | **72** | 57 |
| The Tang Primer 25K offers | 75 | 75 |

**What Sipeed says** (Sipeed wiki, read 2026-11-25): the core board is
23 by 18 mm, uses the GW5A-LV25MG121 FPGA, has "General IO 75", and
joins its base board through "2x60P BTB". **BTB** means board-to-board:
a very fine-pitch connector pressed together, not a pin header. Sipeed
sells it with the "25K Dock", 64 by 40 mm, which carries three PMOD
sockets (a common 12-pin plug for add-on boards), a 2×20-pin 2.54 mm
header, USB, and a debugger that programs it over USB-C.

**Not found on Sipeed's page, so unverified:**

- The connector's part number and pitch. Sipeed's own download site
  lists a specification and a schematic
  (https://dl.sipeed.com/shareURL/TANG/Primer_25K) but its file list
  did not load for an automated reader, and a copy of the
  specification found on a distributor's site was too large to read.
  A search summary said DF40C-60DS-0.4V(51), two connectors named J1
  and J2. That is a summary, not a page I read.
- How many of the 75 are free for us. Some may be taken on the module
  by its memory chip, lights or buttons.
- How many reach the Dock's headers. Three PMODs carry at most 24
  signals; the 40-pin header's share is not known.
- The pins' voltage (3.3 V is assumed, to match the channel's
  `+3V3_F`) and the module's supply voltage and current.
- Two distributors' pages mark the product as retired. Not confirmed
  with Sipeed.

**Options:**

| Option | Cost | Risk |
|---|---|---|
| 1. Scheme D on one Tang 25K, core board plugged straight in | An expander chip; a 0.4 mm class connector pair on our board | Three pins spare if all 75 are usable. Three switch commands per channel reverses decision 6. Fine-pitch socket the factory must place well. |
| 2. Two Tang 25Ks per appendage, two channels each (scheme B: 54 each) | A second module, a link between them | Two FPGAs to keep in step; more area |
| 3. A different FPGA module with 110 or more pins | Not the board the owner has | None read yet |
| 4. Plug in the whole Dock by its headers | 64 by 40 mm; easy sockets | Almost certainly too few pins for four channels: unverified |

**Recommendation:** do not fix the socket yet. First read Sipeed's
specification by hand (a person can open the download page) and count
the free pins. If the count holds, option 1 works for three-motor
appendages comfortably (66 pins, six switch commands kept) and for the
four-motor one only just. I would rather the owner knew now that the
four-motor appendage is tight.

**What sharing costs.** With SCLK and MOSI shared and one MISO per
channel, the FPGA can still read all four channels at the same moment
by sending them the same command. With three switch commands the gate
driver makes each pair's opposite signal itself (decisions.md, 6). How
a phase is then left floating was not read from DRV: unverified.

---

## 2. Power entry

**What it is:** everything between the battery plug and the channels:
connector, fuse, protection against a battery plugged in backwards, a
gentle start, and the on-off switch.

### How much current

The 30 A and 60 A figures are the height of the current wave in one
motor wire. The battery sees less. A motor at full voltage takes

    power = 1.5 × (50.4 V / √3) × 30 A = 1309 W, so 1309 / 50.4 = 26.0 A

per channel at most, which is 0.866 of the motor figure. Four
channels: **104 A all day, 208 A for 2 seconds.** The plain sum of the
motor figures is 120 A; both are in the script.

**The assumption: all four channels can be at full current and full
speed together.** That is the worst case and probably rare. A joint
pushing hard and slowly takes little from the battery. Everything
below is sized for it anyway, because nothing has been measured.

### Connector

| Option | Cost | Risk |
|---|---|---|
| Bolted ring terminals on two studs | Hand-fitted; about 20 by 40 mm | Rating must be read |
| A high-current plug, such as the "XT" hobby family | One part | The XT60W was read earlier at 35 A (bom.md, section 6): too small. A larger one has not been read. |
| Soldered wires | No part | Not factory assembly; unverified at any current (bom.md, problem 7) |

Recommendation: two studs. No rating read: **unverified.**

### Fuse

A **fuse** is a wire made to melt before anything else does.

- It must carry 104 A all day. Fuses are usually run at about three
  quarters of their rating (unverified, from general knowledge), which
  points to a 150 A class.
- It must not melt at 208 A for 2 seconds. That is read from the
  maker's time-current curve. Not read.
- Its voltage rating must exceed 50.4 V DC, and it must be able to
  break the current a shorted battery delivers. Not read; no battery
  is chosen.

| Option | Cost | Risk |
|---|---|---|
| One bolt-down fuse for the board | A holder about 30 by 60 mm, fitted by hand | One fault stops all four motors |
| One surface-mount fuse per channel (about 40 A) | Four parts, placed by the factory | No part read at 50 V and this current |
| Both | Most area | Least |

Recommendation: one bolt-down fuse now; leave room per channel.

### Reverse-polarity protection

A **diode** lets current through one way only, at the price of about
0.7 V (assumed, general figure). At 120 A that is **84 W** of heat; at
104 A, 73 W. Too much.

The usual answer is an **ideal-diode controller**: a chip that watches
the voltage across a MOSFET and turns it on when current flows the
right way. The MOSFET then costs only current² × resistance:

| MOSFETs side by side (the channel's CSD19532Q5B, hot) | Resistance | Heat at 104 A | Each |
|---|---|---|---|
| 4 | 2.14 mΩ | 23 W | 5.8 W |
| 6 | 1.43 mΩ | 15 W | 2.6 W |

Six gives each about what a bridge MOSFET makes at 30 A (2.2 W,
channel README), so the same heat path serves.

No controller is named: none was read. From its datasheet we need: the
highest input voltage, forwards and **backwards** (it must survive
−50.4 V); how it drives the gate above the battery; how fast it turns
off when current reverses; and whether it lets braking current flow
back to the battery. That last one matters: a controller that blocks
reverse current would stop the battery absorbing braking energy, and
the brake resistor would take all of it.

### Inrush

**Inrush** is the surge when a battery meets empty capacitors.

Four channels with lesson 09's proposed capacitors hold 2424 µF. With
lesson 09's assumed lead (259 nH):

| Case | Peak current | Rate of rise | Bus peak |
|---|---|---|---|
| Lead and battery with no resistance | 4876 A | 2.01 V/µs | rings towards 101 V |
| 0.05 Ω of resistance (lesson 09's assumption) | 1008 A | 0.42 V/µs | no overshoot |

The gate driver's VDRAIN pin allows 2 V/µs (DRV page 10) and 80 V
absolute (STATUS.md). The real battery's resistance lies somewhere
between these two cases and is not known. A thousand amps also pits
the connector.

| Option | Cost | Risk |
|---|---|---|
| A. **Pre-charge:** a 100 Ω resistor and a small MOSFET fill the capacitors first; the main MOSFETs close after | A resistor, a small MOSFET, a comparator or the FPGA's timing | Simple to check by hand |
| B. A **hot-swap controller** that opens the main MOSFETs slowly | One chip | The MOSFETs take 3.1 J while half on; their safe operating area must be read |
| C. Nothing | None | Depends on a resistance nobody has measured |

Recommendation: A. Through 100 Ω: 0.50 A at first, 0.0002 V/µs, full
after about 1.2 s, 3.1 J of heat in the resistor (checked two ways in
the script). The resistor's pulse rating must be read.

### Power switch

Decided already: the robot can turn itself off, and the battery has
its own plain switch (features.md, MkVI 5).

A second bank of six MOSFETs facing the other way, in series with the
ideal-diode bank, makes an electronic switch. Together: 12 MOSFETs,
about 31 W at 104 A, about 20 cm² of board. The command comes from the
FPGA through an isolator that rests LOW, so "FPGA missing" means
"power off". This is why section 6 recommends powering the FPGA side
from the network cable: the FPGA has to be awake first.

**Unverified:** every part in this section. No connector, fuse,
controller or pre-charge resistor datasheet was read.

---

## 3. Brake resistor and its switch

**What it is:** a resistor across the supply with a switch, which burns
the energy a braking motor sends back when the battery cannot take it
(lesson 04).

### From lesson 04, not re-derived

With 10 A coming back and a 4 Ω resistor switching on at 60 V and off
at 56 V: 580 W on average while braking lasts, 15 A peak in the
switch, 49 J for the example flywheel, 49 W average at one stop per
second. All of those are examples, not properties of our robot.

One thing changes. Lesson 04 used 880 µF. This board has 2424 µF, so
10 A raises the bus at 4.1 V per millisecond, not 11.4.

### Thresholds

The ceiling is the gate driver's 75 V recommended maximum (STATUS.md).

| Level | Voltage | Why |
|---|---|---|
| Full battery | 50.4 V | |
| Resistor off | 56 V | Lesson 04's placeholder, kept |
| Resistor on | 60 V | Lesson 04's placeholder, kept |
| Over-voltage stop | 68 V | New. Pulls the stop line: braking ends. |
| Ceiling | 75 V | Gate driver |

With ±3 % for resistors and the reference (assumed: two 1 % resistors
and a 1 % reference), the script checks the levels cannot overlap: the
battery stays under 54.3 V, switch-on under 61.8 V, the stop between
66.0 and 70.0 V.

**The weak point.** If far more current returns than the resistor
takes (50 A more), the bus goes from 68 to 75 V in 0.34 ms. The gate
driver takes up to 1 ms to switch off after ENABLE falls (DRV page 12,
tSLEEP). So the hardware stop alone is not fast enough for that case.
The FPGA must ease off braking as the bus rises; it measures the bus
already.

### How much it can take

All four channels braking at 30 A could return 104 A. A resistor for
that would be 0.5 Ω and 7 kW. That is not a board part. So the
resistor is sized for an agreed returning current, and the FPGA limits
braking to it. With lesson 04's 4 Ω, that is about 14 A, 800 W while
on.

On the board, heat leaves a power part through holes to the frame at
about 12.5 °C per watt (channel README). That allows about 6 W all day
per package for a 75 °C rise. Four resistor packages: about 24 W on
average. Short stops are absorbed by the resistor's own mass; how much
is its pulse rating, not read.

### Options

| Option | Cost | Risk |
|---|---|---|
| A. One chopper per board, resistors on the board | One MOSFET, one diode, a comparator, four power resistors: about 10 cm² | About 24 W average only |
| B. One chopper per board, resistor off the board, bolted to the frame | Two terminals | Row U says "on the board" |
| C. One chopper per channel | Four of everything | Four comparators never agree exactly: the lowest takes all the work |

Recommendation: A, with two terminals as well, so a bigger resistor
can be bolted to the frame later. One per board, because the channels
share one bus.

**The switch:** one more CSD19532Q5B (100 V, already used), on the
ground side of the resistor. At 15 A, hot: 15² × 8.6 mΩ = 1.9 W while
on. A diode across the resistor catches the kick from the resistor's
own inductance. A comparator with hysteresis on the power side decides
by itself; the FPGA only watches. A MOSFET needs a gate driver between
it and a comparator: part class only, not read.

**Unverified:** every resistor rating; the comparator; how much our
motors and gearing really send back.

---

## 4. Shared capacitors and the copper between channels

**What it is:** each channel has its own capacitors across the supply;
on one board they are joined by copper, and that copper carries every
channel's current.

### Capacitors

Options: keep each channel's own set and add none (recommended); or
add a shared bank at the power entry. Lesson 09 sized the set for one
channel alone. Joined, the channels help each other, so a channel's
set is not made worse by sharing. How much ripple current flows
between channels through the spine was **not calculated.**

### Copper

**Assumed:** 35 µm copper ("1 oz") on every layer. The copper weight
of the channel's board is not recorded, and the fabricators' copper
options are not in `docs/reference/fabricators`. Copper's resistivity
is taken at 80 °C from general figures.

A spine 20 mm wide on two layers, per supply rail, has a cross-section
of 1.4 mm². One 50 mm stretch (one channel's height) is 0.76 mΩ.

| Battery enters | Largest current in the spine | Heat, both rails | Current density |
|---|---|---|---|
| At one end of four channels | 78 A | 14.3 W | 56 A/mm² |
| In the middle (two channels each way) | 52 A | 6.1 W | 37 A/mm² |

For comparison, a 2.5 mm² wire at 30 A is 12 A/mm². The board's copper
is far harder worked than a wire, and survives only because it is
flat, short and pressed against the frame. No standard was read for
what is allowed.

| Option | Cost | Risk |
|---|---|---|
| A. Entry in the middle, 20 mm, two layers, 35 µm | 20 mm of board width | 6 W; hot spots at the taps |
| B. The same in 70 µm copper | A dearer board; fine-pitch parts are harder in thick copper | About 3 W. Fabricators' limits for it not recorded. |
| C. A copper bar soldered or bolted along the spine | A hand-fitted part | Under 1 W; not "factory assembly" |

Recommendation: A for the first board, with holes placed so that C can
be added. Decide after a thermal estimate of the spine, which is not
done.

**Unverified:** the copper thickness; how the current spreads where
the spine meets a channel's battery pads (the channel's pads were
drawn for wires, not for a spine).

---

## 5. Layout

**What it is:** how four channels, the FPGA and the power entry fit one
flat rectangle that bolts to the frame.

A channel is 164 by 65 mm (154 by 50 when this section was first written; 65 tall since
the D2PAK MOSFETs, 164 long since its own FPGA came onto it on 2026-11-28: decisions.md,
29 and 31). Along its length: battery pads and
capacitors, three half-bridges, gate driver, sensing, isolators, then
the FPGA header (channel README). So the battery is at one short end
and the barrier near the other.

### A. A column of four

All four channels the same way round, stacked on their long edges.

    | power  | channel 1 ............ |iso| FPGA  |
    | entry  | channel 2 ............ |iso| strip |
    | and    | channel 3 ............ |iso|       |
    | spine  | channel 4 ............ |iso|       |
      30 mm          164 mm                30 mm

- **Size: 224 by 260 mm**, 582 cm² (214 by 200 until the channel grew to 65 mm tall
  with its D2PAK MOSFETs on 2026-11-27, decisions.md, 29; 214 by 260 until it grew to
  164 mm long on 2026-11-28, decisions.md, 31). `budget.py` section 5 prints these.
- **Barrier: one straight line**, 260 mm long, top to bottom.
- Spine down the left edge, battery entering at its middle.
- Every channel is an exact copy. A three-motor board leaves the
  bottom position empty or is cut 65 mm shorter.

### B. Two by two

Two channels on the left, two on the right turned half a turn, battery
ends meeting at a spine in the middle. The FPGA strip runs along the
top and down both outer edges.

- **Size: 338 by 160 mm**, 541 cm² (338 by 130 before the D2PAKs).
- **Barrier: a U**, about 600 mm long (two sides of 130 mm and the 338 mm top; about 540 before), with FPGA signals travelling up
  to 300 mm to reach the far channels.
- Shortest supply copper: every channel touches the spine.
- Long and narrow, which may suit an appendage better.

Both sizes are estimates. The 30 mm strips are guesses: the power
entry of section 2 (12 MOSFETs, a fuse, two studs) may need more.

### Recommendation

A. One straight barrier is the stated goal, and it is the easier one
to check. Its cost is the longer spine (section 4), which a middle
entry mostly pays for.

### The flat face, and height

- The back must be flat for the frame. Any through-hole part (the
  studs, the fuse holder, pin headers) pokes through it. Either the
  frame has a pocket there, or those strips overhang the frame's edge.
  Layout A puts both strips at the edges, which makes overhang
  possible.
- Surface-mount connectors avoid this for the FPGA strip.
- Height for stacking is set by the capacitors (16.8 mm for lesson
  09's proposed part) or the FPGA module on its socket, whichever is
  taller. Not measured.
- Mounting holes: near every MOSFET group, so the insulating pad is
  squeezed evenly. Number and spacing not worked out.

### Against the fabricators' limits

**Not recorded.** `docs/reference/fabricators/limits.json` holds
track, gap, hole and layer limits. It has no largest board size and no
largest size for assembly. Both must be read before 214 by 260 mm is
relied on.

---

## 6. FPGA-side supplies, CAN, identity and the stop line

### Who powers the FPGA side

**What it is:** the FPGA, its side of every isolator, the encoders and
the CAN chip need a low-voltage supply that is not connected to the
battery.

| Option | Cost | Risk |
|---|---|---|
| A. From the central computer, along the network cable (say 12 V, regulated to 5 V and 3.3 V on the board) | Two wires in the cable; two regulators | A board is no longer complete by itself (row M) |
| B. An **isolated DC-DC converter** from the battery: a small module that passes power across the barrier | One module, about 25 by 25 mm | It bridges the barrier with a little capacitance, a path for switching noise. The FPGA is dead until the power switch is on, but the FPGA is what turns it on. |
| C. Both, joined by diodes | Both costs | Least |

Recommendation: A. The FPGA must be awake before the battery is
connected (to close the power switch, section 2) and after a fuse has
blown (to say so). Leave a footprint for B.

Arithmetic: not possible yet. The Tang's supply current, the
isolators' FPGA-side current and the encoders' current have not been
read. The channel's `+3V3_F` should come from our own regulator, not
from the module's.

### CAN

**CAN** is a two-wire network. A **transceiver** is the chip between
the FPGA's logic pins and the two wires.

| Option | Cost | Risk |
|---|---|---|
| A. A plain transceiver | One small chip | The FPGA side's ground joins the central computer's through the cable. With option A above it does anyway. |
| B. An isolated transceiver, such as TI's ISO1042 | A larger chip and a third supply region | A second barrier nobody asked for |

Recommendation: A. The barrier that matters, between battery and
logic, already exists. For B, what was read: ISO1042 needs 1.71 to
5.5 V on its logic side and 4.5 to 5.5 V on its bus side, and is rated
5000 V RMS (ISO1042 datasheet, page 1). A plain transceiver's
datasheet (TCAN1042) is to hand but was not read for this proposal:
its supply and logic voltages are unverified.

Also: two connectors, in and out, so boards chain; and a 120 Ω
end-of-line resistor that can be switched in (120 Ω is the usual CAN
figure: unverified, from general knowledge).

### Identity chip

| Option | Cost | Risk |
|---|---|---|
| A. A small memory chip with a factory-written serial number, read by the FPGA and passed on over CAN | One chip, 2 pins | Readable only once the FPGA runs |
| B. A one-wire identity chip on its own wire to the central computer | One chip, one wire in the cable | Works with the FPGA dead; the computer needs a one-wire port |
| C. Keep the identity in the FPGA module's memory | Nothing | The identity follows the module, not the appendage. Wrong. |

Recommendation: A. No part named; none read.

### The stop line

**What it is:** one wire that switches every MOSFET on every board off,
without any software in the path.

**Proposal.**

- A wire called **RUN** runs through the network cable to every board.
- The central computer drives RUN high through a resistor. That is
  the only place it is driven high.
- Each board has a weak resistor pulling RUN low, and a transistor
  that can pull it low. Any board, or a button, can stop everything.
  This is the **wire-OR**: any one can pull the wire down.
- On each board, for each channel, one **AND gate** (a chip whose
  output is high only when both inputs are high) sits between the FPGA
  and the channel's header:

      enable to the channel = (EN_F from the FPGA) AND (RUN)

- From there it is the path that exists: header, isolator, the gate
  driver's ENABLE pin.

Why it is built this way:

- **A broken or unplugged cable stops the board,** because of the
  pull-down. A line that had to be pulled low to stop would do nothing
  when broken.
- **The FPGA is not in the path.** RUN low forces enable low whatever
  the FPGA does.
- **The channel does not change.** The gate is on the appendage
  board, before the header.
- **FPGA side unpowered:** the isolator rests LOW, so enable is low
  (decisions.md, 5).
- The over-voltage stop of section 3 and the holding-brake commands
  go through the same line: RUN low also clamps the brakes.

Other options: a separate isolator carrying RUN to a gate on the power
side at each ENABLE pin (a second, independent crossing; four more
gates and a change to the channel); or the stop as a CAN message only
(software in the path: not what row T asks for).

**What ENABLE low does** (DRV page 12, and the pin table on pages 3 to
8): the driver goes to sleep within 1 ms and the MOSFETs are off. The
motor then coasts. It is not braked.

**Be careful. This is a safety function, and the following is
unverified or not designed:**

- **A short low pulse does not stop the driver. It clears its faults.**
  DRV's pin table: a low pulse of 8 to 40 µs on ENABLE resets fault
  conditions. A glitch on RUN must not become that. RUN needs a
  filter, and its timing must be checked against these figures.
- **After a stop the driver has been asleep.** Whether its settings
  survive sleep was not read. Lesson 08 says four registers must be
  written before the bridge is enabled; assume they must be written
  again.
- **Coasting may not be safe.** An appendage that goes limp falls.
  The holding brakes help only on joints that have them.
- **One isolator and one gate per channel is a single path.** If
  either fails with its output high, the stop does not reach that
  channel. No safety standard was read, and none is claimed.
- **Should a stop latch?** As proposed, RUN going high again lets the
  FPGA re-enable. The FPGA should hold EN_F low until told over CAN.
  That part is software.
- The AND gate, the transistor and the resistor values are not
  chosen. No datasheet read.
- Noise picked up by a long RUN wire beside motor cables.

---

## 7. Encoders

**What it is:** each channel has two position sensors, one on the motor
and one on the joint; this is about the wires and voltages they need,
not which sensor.

Encoders come with a few kinds of output:

- **Incremental (A, B, index):** two pulse trains and a once-per-turn
  mark. Three signals.
- **Single-ended** means one wire per signal, measured against ground.
  **Differential** means two wires per signal carrying opposite
  voltages; a **line receiver** chip reads the difference. Noise that
  hits both wires cancels. Next to a motor cable, that matters.
- **Absolute serial:** the encoder sends its position as a number,
  over SPI (short wires only) or over a differential pair.

| Option per encoder port | Parts | FPGA pins | Suits |
|---|---|---|---|
| A. Three plain inputs with pull-up resistors and filters | Resistors, capacitors | 3 | Single-ended encoders and Hall sensors on short wires |
| B. A differential line receiver, three pairs, with end resistors that can be left off | One chip, 3 to 6 resistors | 3 | Differential encoders; single-ended ones too, with the spare input held at half supply |
| C. A two-way differential transceiver | One chip | 2 or 3 | Absolute encoders that talk over one pair |
| D. An SPI port | None | 4, or 2 if the clock is shared | A sensor chip on our own small board at the motor |

Recommendation: B on every port, laid out so C's chip can be fitted
in its place on the joint port. It keeps 3 pins per port, which is
what section 1 counted. Whether one footprint can take both chips is
unverified.

**Supply.** Offer 5 V and 3.3 V, chosen per port (features.md, MkVI
4). One encoder datasheet to hand (Same Sky AMT10) gives its supply as
3.6 to 5.5 V, typically 5 V (page not recorded), so 3.3 V alone would
not be enough. Each port's supply should be current-limited so a
shorted cable does not take down the FPGA. Current per encoder: not
read.

**Side of the barrier:** the FPGA side (STATUS.md). The encoder's
cable then carries FPGA-side ground into the motor's housing. If a
motor winding ever shorts to its case and the encoder is not insulated
from the case, the battery reaches the FPGA side. Unverified for any
encoder.

**Not covered:** which encoder; cable length; connector.

---

## 8. Open questions for the owner

Each has my recommended answer, the alternatives, and why.

1. **The Tang 25K has too few pins for four fully wired channels.
   What gives?**
   Recommended: have a person open Sipeed's specification and count
   the free pins before anything else. Then scheme C for three-motor
   boards and scheme D for the four-motor board.
   Alternatives: two Tangs per appendage; a larger FPGA module; four
   motors split over two boards.
   Why: 108 needed, 75 offered, and the 75 is itself unconfirmed.

2. **Is giving up three switch commands per channel acceptable?**
   Recommended: only on the four-motor board, and only after reading
   how the gate driver floats a phase in that mode.
   Alternatives: keep six everywhere and choose a larger FPGA.
   Why: it reverses decision 6, which was made for control freedom.

3. **Does the core board plug straight into ours, or the whole Dock?**
   Recommended: the core board, if its connector can be read and the
   assembler can place it.
   Alternative: the Dock, on plain headers.
   Why: the Dock is larger and almost certainly exposes fewer pins.

4. **Can all four motors be at full current and full speed at once?**
   Recommended: size for it (104 A all day, 208 A for 2 s) until
   something is measured.
   Alternative: name a lower total, and let the FPGA enforce it.
   Why: it sets the fuse, the MOSFET banks and the spine.

5. **Who powers the FPGA side?**
   Recommended: the central computer, over the network cable.
   Alternatives: an isolated converter from the battery; both.
   Why: the FPGA must be awake before the power switch closes.
   Cost: a board is not quite "complete by itself" (row M).

6. **Is the stop line as described what you meant?** (Row T's open
   question again.) One RUN wire, high to run, any break stops, one
   gate per channel outside the FPGA.
   Recommended: yes, with the holding brakes on the same line.
   Alternatives: a second independent crossing; latching in hardware.
   Why: fewest parts that keep the FPGA out of the path.

7. **When stopped, should motors coast or be braked?**
   Recommended: coast, with holding brakes clamping.
   Alternative: short the motor's wires together through the low
   MOSFETs, which brakes hard but needs the driver awake.
   Why: ENABLE low gives coasting and nothing else.

8. **Brake resistor: on the board, off it, or both?**
   Recommended: both. About 24 W average on the board, and terminals
   for a larger one on the frame.
   Alternative: on the board only, as row U says.
   Why: the board's heat path limits what a board resistor can take.

9. **How much braking current should the resistor be sized for?**
   Recommended: lesson 04's 10 A until the robot's mass and speeds are
   known; the FPGA limits braking to match.
   Alternative: size from a real stop, once a leg is designed.
   Why: all four channels at once would need 7 kW.

10. **Column of four (214 by 260 mm) or two by two (338 by 160 mm)?**
    Recommended: column of four.
    Why: one straight barrier. But only the owner knows the space
    along an appendage.

11. **May the fuse, battery studs and a copper bar be fitted by hand?**
    Recommended: yes for the fuse and studs.
    Alternative: surface-mount fuses per channel, and a plug.
    Why: no machine-placed part was found for this current.

12. **What voltage is the holding brake's coil?**
    Recommended: choose the brake first. If it is 24 V, add a 24 V
    supply on the power side.
    Alternative: a battery-voltage coil, no extra supply.
    Why: it decides a regulator.

13. **Isolated CAN or plain?**
    Recommended: plain.
    Why: section 6.

14. **May `budget.py` join `make check`?**
    Recommended: yes.
    Why: every claim should be rerunnable. It was left out only
    because this task could not edit the Makefile.

## What this proposal does not cover

- **No part in sections 2 to 7 has had its datasheet read,** apart
  from the figures cited from DRV and ISO1042. Part classes only.
- **Nothing is drawn.** No schematic, no layout, no ERC or DRC.
- **Heat** in the power entry, the spine and the brake resistors is
  estimated per part, not as a whole board on a frame.
- **Ripple current between channels,** and noise across the barrier.
- **The largest board the fabricators accept.**
- **The tip connector** (features.md, row Q) and the motion sensor.
- **Safety standards.** None was read. The stop line is a design
  idea, not a certified function.
- **The script's checks are arithmetic.** They show the sums are
  consistent, not that the assumptions are right.
