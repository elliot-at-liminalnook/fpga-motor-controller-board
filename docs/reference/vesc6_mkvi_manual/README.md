# Reference: Trampa's VESC 6 MkVI manual

**What to take away:** this file is a user manual, not a schematic. It
says what the seller expects you to build *around* the board, and it
tells us nothing about the circuit *inside* it. The newest VESC 6
schematic we hold is still the [MK5](../vesc6/README.md).

## The file

| | |
|---|---|
| File | [V6mk6.pdf](<../vesc6_open_hardware/Published Schematics/V6mk6.pdf>), 7 pages |
| Where it came from | Bundled in the community [vesc6_open_hardware](../vesc6_open_hardware/SOURCE.md) repository, in a folder named "Published Schematics" |
| What it is | Trampa's user manual for the VESC 6 MkVI, marked "rev 1.0" on every page |
| Dated | Created 2022-07-04 (the PDF's own metadata). The declaration of conformity on page 7 carries the same date. |
| Author | "Frank" in the PDF's metadata. Every page carries Trampa's logo. |
| Licence | None stated. It is Trampa's document. The repository's MIT licence covers the repository author's own work, not this. |
| In git? | No. It is listed in `.gitignore` for that reason. `verify.py` says where to get it if it is missing. |
| SHA-256 | `bbcd7e11936bbdb71c16271e240fe70eb94470bc613252149ff5fdc1f50c2441` |

**A correction.** Earlier notes in this project said this file "appears
to be the MkVI schematic". That was a guess from the folder name, made
before opening it, and it was wrong.

**Is it the current manual?** Not established. Trampa's website has a
manual in a folder dated February 2024, which may be a later revision.
Trampa's server refuses automated downloads, so the two have not been
compared. See [the reference index](../README.md).

## How it was checked

1. **Every page was rendered and read.**
2. **Quoted facts are machine-checked.** The PDF stores its text as drawn
   shapes, so the text cannot be extracted directly. [verify.py](verify.py)
   renders each page and reads it back with Tesseract, a text-recognition
   program. It confirms the file is the reviewed copy and that 23 phrases
   this page relies on can be read on the stated page. It runs as part of
   `make check`.
3. **The check has teeth.** With one phrase deliberately changed (52 V to
   60 V), the script failed on that line.

What this does not establish:

- **The drawings were read by eye.** That covers the wiring sketches and
  the connector pin order.
- **A manual is the seller's description.** A phrase being on the page
  does not show the product behaves that way.
- **Nothing here is about the circuit.** No part numbers, no values.

## What each page holds

| Page | Content |
|---|---|
| 1 | A sketch of the whole system: battery, protection, controller, motor |
| 2 | What each software limit does (current, voltage, temperature) |
| 3 | The connectors and the status lights |
| 4 | Four ways to wire the power switch |
| 5 | How to avoid ground loops |
| 6 | Ratings and feature list |
| 7 | Declarations of conformity, in three languages |

## What it says

### Ratings (page 6)

| | Manual |
|---|---|
| Supply voltage | 6 V to 60 V in the heading, then: no more than 52 V supplied, and spikes never above 60 V |
| Current | 80 to 100 A continuous, 120 A burst, depending on temperature and airflow |
| 5 V output | 1 A |
| 3.3 V output | 0.5 A |
| Sensing | Current and voltage on all three phases |

The three voltage figures fit together once cells are counted. A battery
is described by its number of cells in series, written "12S" for twelve.

    Page 1 draws the battery as 11.1 V to 44.4 V, 3 to 12 cells:
      11.1 V / 3 cells  = 3.7 V per cell
      44.4 V / 12 cells = 3.7 V per cell

So page 1 quotes each battery's nominal (label) voltage. A full cell is
higher. Using 4.2 V for a full lithium-ion cell, which is a general
figure and not from this manual:

    12 cells × 4.2 V = 50.4 V, which is 1.6 V under the 52 V limit
    60 V − 52 V      = 8 V kept in hand for spikes

One thing does not fit: page 6 says the range starts at 6 V, page 1
starts at 11.1 V. The manual does not explain the difference.

The 60 V ceiling also matches the MK5 schematic. Its bus voltage divider
(39 kΩ over 2.2 kΩ) fills the microcontroller's 3.3 V input range at

    3.3 V × (39 + 2.2) / 2.2 = 61.8 V

Whether the MkVI uses the same divider is not known.

### Protection the board expects from outside (page 1)

The manual lists minimum requirements for safe use. All of them sit
outside the board:

- **A fuse**, sized for the weakest part of the wiring.
- **A safety cut-off:** a way to disconnect the battery.
- **An anti-spark connector** on the battery lead. The manual names the
  connector type and no more. The usual reason for one is that empty bus
  capacitors draw a very large current for an instant when a battery is
  first connected. That explanation is general background, not from this
  manual, and no connector datasheet has been read.
- **A battery management system** (BMS) if the motor will ever act as a
  generator. Braking a motor electrically pushes current back into the
  battery, called regenerative braking, and a full battery cannot safely
  take it. A BMS is the circuit in a battery pack that watches for this.

This answers a question from the MK5 review, which found no fuse and no
reverse-polarity protection on the schematic. They were left to the
person wiring the system.

### Ground loops (page 5)

A whole page warns that ground loops damage the controller. The manual
does not define the term. In general: a ground loop exists when two
devices have their ground (0 V) connected by two separate paths, for
example the thick battery cable and a thin wire in a signal cable. Motor
current returning to the battery can then take the thin path.

The manual's rules:

- **When several controllers share one receiver or microcontroller,
  every signal line goes through an optocoupler.** An optocoupler passes
  a signal as light across a gap, so the two sides share no wire. A
  single controller powering its own receiver is drawn connected
  directly.
- **Between two controllers, share only the two CAN signal wires.** CAN
  is a two-wire network common in vehicles. The manual does not say why
  it is the exception.
- **With a mains-powered supply, isolate USB or run the computer from
  its battery.** The sketch shows the loop closing through the building's
  mains wiring.

### Position sensor port (page 3)

- **One six-pin connector serves three kinds of sensor,** chosen in
  software:
  - Hall sensors: three on/off signals built into many motors.
  - ABI: the two pulse trains (A, B) and once-per-turn index (I) of an
    incremental encoder.
  - An AS5047, a magnetic angle sensor read over a serial link.
- **The same connector carries the motor temperature input.**
- **Sensor supply is 3.3 V or 5 V,** set in software. The manual tells
  the user to check it.
- **Pin order is drawn on page 3** and was read by eye. Look at the
  drawing before wiring anything to it.

### Temperature limits (page 2)

Two thresholds each for the MOSFETs and for the motor: power is reduced
from 80 °C and the motor is stopped at 100 °C. Both are software
defaults and can be changed.

### Power switch and spin to start (pages 3, 4, 6)

- **The board switches itself on and off.** A pin labelled "Power
  Switch", beside the general connector, takes a normally closed switch,
  meaning one that conducts until pressed.
- **Spin to start:** with a jumper fitted, turning the motor by hand
  wakes the board.
- **Auto power off** is listed as a feature. The manual does not say
  what triggers it.

The MK5 review read a resistor and diode running from motor phase A to
the regulator's enable pin as "turning the motor can wake the board",
and marked that as an interpretation. This manual describes that
feature for the MkVI. That supports the reading. It does not prove it
for the MK5.

### Other connectors (page 3)

USB, CAN, a radio-control input, a serial port for a radio module, a
debug port for the microcontroller, and a general connector with serial,
analog and power pins. A brushed DC motor can be driven from phases A
and C alone.

## Against what was recorded before

| | Recorded earlier in this project | This manual |
|---|---|---|
| Voltage | 11.1 to 60 V (Trampa product page) | 52 V supplied at most; 60 V is the limit for spikes |
| Current | 80 A continuous, 120 A peak (product page) | 80 to 100 A continuous, 120 A burst |
| 5 V and 3.3 V outputs | Present on the MK5 schematic; current unknown | 1 A and 0.5 A |
| Three-phase current and voltage sensing | Present on the MK5 schematic | Listed as a feature |
| Fuse, reverse-polarity protection | Absent from the MK5 schematic | Fuse and cut-off required externally. Reverse polarity is not mentioned. |

The product page was read earlier in this project and is not stored
here, so that column is from notes.

## What this suggests for our board

- **Our isolation barrier addresses a hazard the seller warns about.**
  A likely bench setup for us matches one of the manual's sketches: a
  controller board on USB to a mains-powered computer, with the motor
  side fed from a mains-powered bench supply. Whether to
  include isolation is one of the open decisions in the
  [system map](../../system-map.md), and this is evidence for it.
- **Decide what protection is on the board and what is outside it, and
  write it down.** The VESC leaves the fuse and cut-off to the user. For
  first tests a bench supply with a current limit can stand in for the
  fuse. That is a decision to record, not an accident to discover.
- **The sensor port fits our encoder plan.** The AMT102-V suggested
  earlier is an ABI encoder. Its supply voltage needs checking against
  its datasheet before choosing 3.3 V or 5 V.
- **Two temperature thresholds, not one.** Reduce first, stop second.
  That belongs in block 8 (protection) of the system map.
- **Bus capacitors need a plan for first connection.** Lesson 07 (bus
  capacitors) is the place to work out the inrush current by hand.

## Still missing

- **A MkVI schematic.** None has been found. The VESC project's hardware
  page does not list one.
- **The wiring guide** on Trampa's site, a separate PDF. Pages 4 and 5
  here cover switch wiring and ground loops, which may overlap with it.
