# d09-thermal: what carries the two-channel board's heat away, and what watches it

Study for an owner decision. Read-only: nothing was run except one-line arithmetic. The
figures below come from lesson 23 (`sim/23_thermal_dual/README.md`, committed in f89fa19,
not run here; its README reports 32 lines passing) and lesson 06's two-channel notes
(`sim/06_heat_path/DUAL.md`), plus datasheets already in `docs/datasheets/`.

## The question, in one sentence

What does the back of the board press against (bare air, the robot's frame, a plate of
our own, or a finned sink with a fan), through which insulating pad, and how good must
that be, given that the FPGA does not yet read any temperature?

## Why it matters, in plain words

- **Words.** *Thermal resistance* (°C/W) is how many degrees a path warms for each watt
  pushed through it; smaller is better. *Sink to air* is that figure from the metal the
  board presses on to the surrounding air. A *junction* is the working silicon in a
  MOSFET: the datasheet allows 175 °C, our own limit is 125 °C. A *thermistor* (NTC) is a
  resistor whose value falls as it warms, so a voltage across it tells temperature.
- **The board cannot do its own decided rating without help.** The owner decided "30 A
  all day, 60 A peak for a few seconds" (`board/features.md`, row O). Bare, in still air
  at 40 °C, both channels together hold about **23 A** for as long as wanted (14 to 30 A
  over the assumed range) (lesson 23, section 4).
- **No heatsink, pad, fan or frame is specified anywhere** (lesson 23, "What it found" 1).
  Every "60 A for as long as wanted" claim in the project assumes a frame at 50 °C and a
  pad of 0.5 mm at 3 W/m/K, both unsourced.
- **Nothing acts on temperature.** Each channel has a thermistor beside its MOSFETs
  (`circuit.py` lines 266 to 271, converter 1 input 4) and a motor thermistor input
  (converter 2 input 3), but the FPGA reads neither (`circuit.py` OPEN list and
  `FPGA_MUST["temperature"]`; `fpga/dual/rtl/ads7038_link.v` only asks for inputs 0 and 1,
  per `board/reviews/lessons-dual-2026-12-10.md`, fpga-5). A poor or missing sink is
  today invisible until something fails.
- **It blocks assembly and bring-up.** The ship-readiness review lists the insulating pad
  as "safety / blocks assembly": the islands on the back are at battery and phase voltage,
  so a missing or punctured pad shorts them to the frame
  (`board/reviews/ship-readiness-2026-12-10.md`, line 257 on). Bring-up stage 8 asks for a
  frame at 50 °C that the equipment list does not have (same review, line 172;
  `board/dual/BRINGUP.md` row 8.9).

## The numbers that frame every option

### Heat made (both channels, 50.4 V, 20 kHz; lesson 23, section 1)

| Both channels at | Board total, gate drive as is (1 A on / 2 A off) | At 0.3 A gate drive (lesson 08's wish) |
|---|---|---|
| 0 A, switching | 9.4 W | |
| 30 A | 34 W | 48 W |
| 60 A | 95 W | 123 W |
| 70 A | 124 W | 157 W |

The two gate drivers make 3.8 W whatever the current, because VM is fed from the battery
(DRV8353 SLVSDY6A p70, eq. 26 to 28, as lesson 23 read it).

### One MOSFET's path to the sink (lesson 23, section 3)

0.60 (junction to tab, IPB027N10N5 datasheet p3, maximum) + 2.11 (90 plated holes, wall
assumed 25 µm) + 1.03 (pad, assumed 0.5 mm at 3 W/m/K over 162 mm²) = **3.74 °C/W**.
The pad is over a quarter of it.

### Current both channels hold for as long as wanted, against sink to air (lesson 23, section 3)

| Sink to air | 0.1 °C/W | 0.25 | 0.5 | 1.0 | 2.0 | Bare (middle; range) |
|---|---|---|---|---|---|---|
| Air 25 °C, gate drive as is | 80 A | 80 A | 75 A | 55 A | 37 A | 27 A (17 to 34) |
| Air 40 °C, gate drive as is | 80 A | 80 A | 69 A | 50 A | 32 A | 23 A (14 to 30) |
| Air 40 °C, 0.3 A gate drive | 80 A | 76 A | 58 A | 40 A | 24 A | 16 A (8 to 22) |

80 A is the hardware trip, not a heat figure. At 2.0 °C/W the board under the gate driver
(114 °C, from DRV8353 p11 and p16) stops it first; elsewhere the MOSFETs do.

**Sink needed for all day, air 40 °C** (lesson 23, "What this asks of the layout" e):
30 A: 2.18 °C/W (1.53 at 0.3 A gate drive); 60 A: 0.68 (0.46); 70 A: 0.48 (0.31).

### Other limits already lower than heat

The board's held current is already capped elsewhere: the bulk capacitors allow about
**35 A held in both motors** (`circuit.py` FPGA_MUST, `sim/09_bus_capacitors/DUAL.md`),
and the motor wire about 54 A (`features.md`, "Largest phase current held"). So the
thermal design only needs to carry about 30 to 35 A on both channels all day, plus short
bursts. Reading the table above, 35 A all day sits between 2.0 °C/W (32 A) and 1.0 °C/W
(50 A) as is, and between 2.0 (24 A) and 1.0 (40 A) at 0.3 A gate drive. **1.0 °C/W
covers 35 A in both gate settings**; this is an interpolation of lesson 23's table, not a
simulated point.

### Bursts (lesson 23, section 5: 70 A on both channels from a board at 60 °C, air 40 °C)

| | 0.25 °C/W | 0.5 | 1.0 | 2.0 | Bare |
|---|---|---|---|---|---|
| Turning, as is | for ever | 416 s | 146 s | 117 s | 5 to 7 s |
| Held still, as is | for ever | 53 s | 39 s | 34 s | not worked |
| Turning, 0.3 A | for ever | 109 s | 77 s | 67 s | 3 to 4 s |
| Held still, 0.3 A | **4 s** | **4 s** | **4 s** | **3 s** | not worked |

The times with a sink assume its heat store is 281 J/°C (a board-sized aluminium plate
5 mm thick). Half the metal, half the time. The last row does not improve with any sink:
23.5 W in one MOSFET through 3.74 °C/W is 88 °C over the sink, so the sink cannot help;
only a lower current, a better pad, or the gate-drive choice can.

## The options

Board area: none of the options adds parts to the front. The back is already meant to be
the heat face (`features.md` rows AA, AE: parts on one side, board bolts to the frame).
Six M3 holes exist (`board/dual/layout.py` MOUNT_HOLES; `LAYOUT.md`). Prices: no heatsink,
pad or fan datasheet or price is in the project; none is stated here.

### Option 1. Bare: no sink, no fan

- **Numbers:** 23 A both channels all day in 40 °C air (14 to 30 A); 16 A (8 to 22) at
  0.3 A gate drive. 70 A from 60 °C lasts 5 to 7 s. The bare model's 3.2 °C/W (middle)
  agrees with Infineon's 40 °C/W per part on 6 cm² ÷ 12 = 3.3 °C/W (IPB027N10N5 p3, as
  lesson 23 cites).
- **Cost:** nothing.
- **Blocks:** the decided 30 A all day (row O). Does not unblock the pad or frame
  question, only avoids it. Fine for first power-up at low current.

### Option 2. The robot's metal frame is the sink (row AE, decided in principle 2026-11-25)

- **Numbers:** the frame, where the board sits, must be **2.18 °C/W or better to the air**
  for 30 A all day (1.53 at 0.3 A gate drive), 0.68 for 60 A. Lesson 06 (DUAL.md) adds:
  76 A held still needs the frame under 60 °C (70 A: under 69 °C); with both channels at
  60 A the frame takes in about 69 W, at 76 A about 105 W.
- **Cost:** a pad and screws (not in the BOM; ship-readiness review line 40). The frame
  becomes part of the electrical design: it must be flat and metal where the board sits.
  The pad must insulate, since the twelve islands are at battery and phase voltage.
- **Board area:** none extra. But lesson 23 asks for screws near the two MOSFET blocks
  (item d). From `layout.py`'s constants (MOSFET columns at x about 28 to 53 and 120 to
  145 mm, rows from y 34 mm; holes at (4,4), (4,57), (187.5,4), (187.5,60), (187.5,117),
  (103,73)), the nearest screw is roughly **40 mm** from the middle of each MOSFET block.
  That is my arithmetic on the constants, not a layout check. Pressing the pad flat there
  may need a screw or clamp nearer.
- **Blocks / unblocks:** unblocks the rating only once the frame exists and its figure is
  known; nothing says what the frame is, so the board cannot be tested at rating on the
  bench this way. Whether the frame may be joined to the board's GND is also undecided
  (ship-readiness review line 259).

### Option 3. A plate of our own, bolted to the back (and the plate then to the frame)

- **Numbers:** lesson 23's example sink is this: aluminium the board's size
  (191 × 121 mm), 5 mm thick, heat store 281 J/°C, about 0.3 kg (2.7 g/cm³, a general
  figure). It is what gives the burst times above (146 s at 1.0 °C/W).
  **Its own sink to air in still air is not worked anywhere.** My one-line estimate with
  lesson 23's own still-air range (6 to 14 W/m²/°C, no source) on its free face and edges
  (0.026 m²) gives **2.7 to 6.4 °C/W**, which does not meet 2.18 by itself. The board's
  front face also sheds some heat, which this leaves out. (Lesson 23 labels 2 °C/W "a plain
  plate in still air"; that label has no source and looks optimistic against its own
  convection figures.)
- **Cost:** a machined or cut plate and the pad; 5 mm on the back; 0.3 kg.
- **Unblocks:** a defined, testable interface independent of the robot: the bench can
  test the board on the plate, and the robot later bolts the plate to its frame, which only
  helps. Gives the heat store that makes a 70 A burst while turning last minutes, not
  seconds (146 s at 1.0 °C/W); it does not help 70 A held still at 0.3 A gate drive.
- **Blocks:** still air alone is not enough for 30 A all day at 40 °C; it needs the frame
  under it, or a fan.

### Option 4. A finned heatsink with a fan

- **Numbers:** lesson 23's 0.1 to 0.25 °C/W range ("a finned block with a fan"): 80 A held
  (the trip) at 0.1 and 0.25 °C/W as is; 76 A at 0.25 with 0.3 A gate drive. 70 A turning
  lasts for ever. **No heatsink or fan datasheet is in the project**: a real part must be
  chosen and its curve read before any figure is claimed for it.
- **Cost:** height (fins plus fan on the back), a fan supply (the 12 V regulator is the
  rail with least to spare, lesson 17, so a fan would want its own supply), noise, dust,
  and a part that wears out. A fan that stops turns this back into option 3; only a
  thermistor would notice.
- **Unblocks:** every current the board's other limits allow, on the bench, before the
  robot exists. Leaves the most margin against the unmeasured guesses (hole plating, pad).
- **Blocks:** does not fit "bolted flat to the frame" (row AE) without a redesign of where
  the board goes.

### Option 5 (goes with any of 2 to 4). The insulating pad

- **Numbers:** lesson 23 asks for thickness ÷ conductivity of at most **1.67 °C·cm²/W**
  (0.5 mm at 3 W/m/K), insulating the battery voltage. Lesson 06's sensitivity (DUAL.md,
  part 7): a pad twice as thick or half as conductive takes 76 A held still from 115 °C to
  **133 °C**; half as thick or twice as conductive, to 106 °C. The pad is 1.03 of the
  3.74 °C/W path.
- **Cost:** one sheet, cut to the back's outline round the six holes. Not priced. Must be
  added to `REQUIRED_OFF_BOARD` or `LOOSE_PARTS` (ship-readiness review).
- **Unblocks:** assembly (the review marks it blocking) and replaces an assumption in
  every heat figure with a datasheet figure. No pad datasheet is in `docs/datasheets/`;
  breakdown voltage and conductivity must be read from the chosen maker's sheet.

### Option 6 (goes with any). Make less heat

- **Gate drive setting** (owner decision already open, `lessons-dual` owner-decision-4 and
  8): the reset 1 A / 2 A makes 95 W at 60 A; lesson 08's 0.3 A makes 123 W and turns
  70 A held still into a 3 to 4 s matter on any sink. A middle setting is suggested there.
- **Feed each DRV8353's VM from 12 V** (lesson 23's proposal, not made): 1.92 W to 0.78 W
  each (DRV8353 p70, p76), 2.3 W for the board, at the cost of lower gate voltage (p13) and
  about 76 mA more from the 12 V rail. Small against 95 W, but it helps the driver's 114 °C
  board limit, which is what stops a 2 °C/W sink.

## Held current against temperature: what the thermistor must do

### The thermistor itself (TDK B57330V2103F260, `tdk_ntc_smd_0603_standard.pdf`)

- 10 kΩ at 25 °C, ±1 %; B25/100 3455 K ±1 %, R/T curve 8509 (p3, p6); operating range up to
  125 °C (p2; the text extraction lost the sign of the low end); dissipation factor about
  3 mW/K and cooling time constant about 4 s on a board, "depends on mounting" (p2).
- Wired as a divider with 10 kΩ (1 %, `board/dual/BOM.md` line 140; `board/dual/out/bom.csv`, BOM line 16) to +3V3, read by an ADS7038 whose
  reference is its own AVDD (SBAS979C p14), fed from the same 3.3 V through a filter, so
  the rail's tolerance (3.199 to 3.440 V, lesson 22) largely cancels.

| Board at | NTC | Divider | Converter code (12 bit) | Codes per °C | Error from R25, B, pull-up (1 % each) |
|---|---|---|---|---|---|
| 25 °C | 10.0 kΩ | 1.650 V | 2048 | 38 | ±0.5 °C |
| 60 °C | 3.02 kΩ | 0.765 V | 950 | 23 | ±1.0 °C |
| 80 °C | 1.67 kΩ | 0.472 V | 586 | 14 | ±1.4 °C |
| 100 °C | 974 Ω | 0.293 V | 363 | 8.6 | ±1.7 °C |
| 125 °C | 531 Ω | 0.167 V | 207 | 4.5 | ±2.1 °C |

(My arithmetic from the p6 table; worst-case sum of the three 1 % tolerances; the
converter's own error is left out.) Self-heating is 0.09 °C at 25 °C (0.27 mW ÷ 3 mW/K).
**The part is good enough as a sensor.** The pull-up goes to +3V3 and the thermistor to
GND (`circuit.py` lines 266 and 271), so full scale means an open (broken) thermistor, and
0 V means a shorted thermistor or an open pull-up; both should be faults.

### What it cannot see

- **It reads the board, not the junction.** It sits on the front between columns A and B,
  11 mm from the low-side MOSFETs' reference point towards the shunts (`layout.py` line 469,
  `x0 + 12.5, Y_LOW - 11.0`), which puts it about 9 mm from the edge of the nearest tab. The junction is the MOSFET's
  watts × 3.74 °C/W over the sink: about **20 °C** at 60 A turning (5.27 W), **56 °C** at
  70 A held still (14.9 W), **88 °C** at 70 A held still with 0.3 A gate drive (23.5 W).
- **It is slow.** About 4 s of its own (p2), plus the board between it and the tab. The
  held-still case at 0.3 A gate drive passes 125 °C in 3 to 4 s on any sink.
- So a fold-back on the thermistor alone protects against slow trouble (poor sink, hot
  frame, a fan stopped); it does not protect a stalled motor at high current. That needs
  a current-based estimate in the FPGA as well.

### Suggested rule for the FPGA (a proposal; nothing here is decided or simulated)

1. Read converter 1 input 4 and converter 2 input 3 every few milliseconds; convert with
   the R/T 8509 table (p6), not a single B.
2. Lower register 32 (the winding current limit) in a straight line from a start
   temperature to zero at an end temperature (the review's own proposal, fpga-5). With the
   junction about 20 °C over the sink when turning at 60 A (and so at most that over the
   thermistor, which should read roughly between the tab and the sink; not modelled), and the driver's 114 °C board
   limit, a start near 80 °C and zero near 100 °C board temperature keeps both, given the
   ±1.7 °C reading at 100 °C. These two numbers are a suggestion to be checked by lesson 23,
   not derived.
3. Add a held-still limit: when the electrical speed is near zero and the current is above
   a set value, limit how long it may last (lesson 06 and 23 give the times), since the
   thermistor will not see it in time.
4. Treat full scale or 0 V on either input as a fault (cable out, short).
5. The motor's thermistor type is not known (the connector accepts any); its conversion
   must be a setting, and its limit the motor maker's.

## Recommendation

**Keep row AE (the frame) as the robot's answer, but specify the interface now, and give
the board a plate of its own so that it can be tested before the frame exists:**

1. **Set a target of 1.0 °C/W sink to air at 40 °C air.** It covers the ~35 A both
   channels can hold for the bulk capacitors (with either gate-drive setting: 50 A as is,
   40 A at 0.3 A), and gives 146 s of 70 A turning from 60 °C (77 s at 0.3 A). Aiming at
   60 A all day (0.68 or 0.46 °C/W) buys nothing while the capacitors and wire cap the held
   current lower.
2. **Name an insulating pad** meeting at most 1.67 °C·cm²/W, with a breakdown voltage read
   from its datasheet well above the bus's highest voltage (over-voltage trip 58.2 to
   63.1 V, surge diode from 64.4 V, `decisions.md` 41 row j; spikes on top: the surge
   diode holds 93.6 V on a 1 ms surge, `circuit.py` line 1169 citing the SMBJ58A sheet p2;
   one failing check in `decisions.md` 41 records a 103 V plug-in peak before the diode;
   and with the bridge off nothing on the board limits the bus to the motor's own
   back-EMF, `circuit.py` line 1172), so the pad should be rated with wide margin over
   about 100 V, not 63 V; add it to
   `REQUIRED_OFF_BOARD`. This is the cheapest single gain and removes a blocking safety gap.
3. **Use a board-sized 5 mm aluminium plate** as the board's own sink (the heat store
   lesson 23 already assumes). On the bench, add a fan or a finned sink under it to reach
   1.0 °C/W; in the robot, bolt the plate to the frame. The plate alone in still air is
   probably 2.7 to 6.4 °C/W, which is not enough, so this must be stated, not assumed.
4. **Before any bare-board test above about 14 A on each channel with both running** (lesson
   23's bare worst case at 40 °C air with the gate driver at reset; 8 A if the 0.3 A
   setting is ever joined up), the FPGA must read
   both thermistors and fold back register 32. This is a change to the FPGA code, not the
   circuit, and is already on the integration list.
5. Decide the gate-drive setting with lesson 23's figures in view (owner-decision-4); a
   middle setting avoids the 3 to 4 s held-still case.

**Why:** the frame alone cannot be tested or quoted today, and bare air does not meet the
decided 30 A. A plate plus a named pad turns two unsourced assumptions into datasheet and
measured figures, keeps the board flat on the frame later as row AE wants, and costs no
board area. A fan-only design would meet every current but conflicts with row AE and
brings a wearing part. None of this is enough without the FPGA watching temperature.

## What would confirm it, once chosen

- **Lesson 23 rerun with the chosen pad's datasheet figure** in place of 0.5 mm at
  3 W/m/K, and the target 1.0 °C/W: its hand-against-simulation lines must still pass, and
  the "sink needed" for 35 A both channels (a new line) must be at or above 1.0 °C/W.
- **A layout check** (`layoutcheck.py` or lesson 06's `dual.py`): 162 mm² of flat copper on
  each MOSFET's net on the back, nothing on the back inside the plate's outline, 90 holes
  under every tab, and a screw within a stated distance of each MOSFET block, with a
  planted violation for each (CLAUDE.md, custom rules).
- **An FPGA test** in lesson 14's simulation: a planted temperature ramp on converter 1
  input 4 lowers register 32 between the two set temperatures; full scale and 0 V give a
  fault; a planted held-still 70 A is cut within the time lesson 23 allows.
- **On the bench** (BRINGUP stage 8): a thermocouple on one MOSFET tab and one on the
  plate; at 10, 20 and 30 A on both channels held for 30 minutes, measure sink to air as
  (plate − air) ÷ board watts and compare the tab and TEMP_FET readings with lesson 23's
  figures for that measured sink. An insulation test from the back islands to the plate,
  at the pad maker's stated test voltage, before the first power-up.

## What this study does not cover

- Nothing was run or measured. All lesson figures are copied from their READMEs; lesson 23
  (committed in f89fa19) was not rerun here.
- No heatsink, fan or pad datasheet was read; none is in `docs/datasheets/`. Every figure
  for options 3 and 4 is a requirement or lesson 23's assumed range, not a product's
  rating.
- The plate's still-air figure (2.7 to 6.4 °C/W) is my one-line estimate using lesson 23's
  unsourced convection range, leaving out the board's front face and radiation details.
- The 1.0 °C/W for 35 A is read off lesson 23's table between two columns, not simulated.
- The screw distances are from `layout.py` constants by hand, not from the board file.
- The motor's own heat (about 290 W at 70 A held still, lesson 23) and the motor
  thermistor's type are not studied.

## Reviewed (2026-12-10)

Every number and citation was checked against its source: lesson 23's README (all heat,
held-current, sink-needed and burst tables match), lesson 06's DUAL.md (frame limits,
69/105 W, the pad sensitivity), the TDK sheet (p2 operating range, 3 mW/K, 4 s; p3
B25/100 3455 K ±1 %, curve 8509; p6 table, from which every divider voltage, code, codes
per °C and error figure was recomputed and agrees), ADS7038 SBAS979C p14 (AVDD is the
reference), DRV8353 p11, p16, p70, p76, IPB027N10N5 p3, lesson 22's rail range, the
ship-readiness and lessons-dual review lines, BRINGUP row 8.9, features.md rows O, AA, AE
and "Largest phase current held", `decisions.md` 41 row j, and `layout.py`'s constants
(board 191 × 121 mm, hole positions, MOSFET columns; screw distances of about 38 to 41 mm
recomputed). Corrected:

1. Lesson 23 was called untracked and "not yet committed"; it is committed in f89fa19.
2. Thermistor fault reading: an open pull-up gives 0 V, not full scale (pull-up to +3V3,
   thermistor to GND). Full scale is an open thermistor only.
3. Thermistor position: the cited line was the comment (463); the placement is line 469,
   and the 11 mm is from the MOSFET's reference point (about 9 mm from the tab's edge).
4. The 20 °C junction rise is over the sink, not over "the board"; reworded in the FPGA rule.
5. Recommendation 4: "14 A per board" read as a total; it is 14 A on each channel with both
   running, bare, at reset gate drive (8 A at 0.3 A gate drive).
6. Option 3 claimed the plate makes "60 A bursts last minutes"; lesson 23 works 70 A
   bursts only; restated with its figure and its exception.
7. Recommendation 2: the pad's voltage was framed by the 63 V trip; added the surge diode's
   93.6 V clamp, the 103 V plug-in peak and the unbounded back-EMF case from the project's
   own records, so the pad must be judged against about 100 V or more.
8. The pull-up's 1 % now cites the exact lines in BOM.md and bom.csv.

Not changed: figures quoted from lesson 23 that rest on its own unsourced assumptions
(pad, plating, convection, 281 J/°C) are still marked as such in the text.
