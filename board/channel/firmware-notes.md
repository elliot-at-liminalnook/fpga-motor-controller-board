# What the FPGA logic must do for this channel

Collected on 2026-11-25 from the lessons, reviews and decisions named
in each row. Nothing here is new: every item points to the place in
this project that says it, and to the datasheet page that place cites.
Where a source gives a figure with no page, the row says "no page
given". No datasheet was read for this file.

Short names for the datasheets, as the sources use them: **DRV** is the
gate driver's (DRV8353RS, SLVSDY6A). **FET** is the MOSFET's
(CSD19532Q5B, SLPS414B). **ADC** is the converter's (ADS7038,
SBAS979C). **ISO** is the isolators' (ISO776x, SLLSER1H).

"The logic" below means whatever is loaded into the FPGA. "The driver"
means the gate driver chip, which turns the FPGA's six switch commands
into gate voltages for the six MOSFETs.

## 0a. Since 2026-12-06: what the audit's fixes change for the logic

The circuit changed on 2026-12-06 (../decisions.md, 35; ../reviews/audit-fixes-2026-12-06.md). **Where this section
and a later one disagree, this one is right.** The later sections have not all been rewritten.

| What changed | What the logic must now do | Source |
|---|---|---|
| **The Hall lines are inverted.** Each passes a Schmitt inverter; the FPGA's nets are `HALL_A_N`, `HALL_B_N`, `HALL_C_N` | Read a LOW as "the sensor's line is high". An unplugged sensor's line is pulled high, so it reads LOW on all three | circuit.py, "THE HALL SENSORS" |
| **Bus and phase voltage scale.** The dividers are 82.4 kΩ over 3.3 kΩ, were 56 kΩ over 3.3 kΩ | One count is 20.9 mV on the wire (was 14.5 mV); full scale is 85.7 V (was 59.3 V). Every voltage limit held in counts must be worked out again | blocks.py 7b |
| **A hardware over-voltage trip at 60.3 V** (58.9 to 62.0 V as the rail moves) sets the same latch as the overcurrent trip | `TRIP` high can now mean over-voltage. Tell them apart by the bus reading at that moment. Clear it the same way: a rising edge on `TRIP_RESET`. The "68 V stop" proposed in section 4 is replaced by this | circuit.py, "THE HARDWARE OVER-VOLTAGE TRIP"; lesson 13 |
| **A trip takes the six switch commands low in hardware**, through AND gates with `TRIP_OK` | While `TRIP` is high the FPGA's commands reach nothing. After clearing the latch, start from all six low | circuit.py, "THE TRIP GATES" |
| **ENABLE still falls on a trip, a USB plug-in, a stop and a watchdog time-out**, and that resets every driver register | As before: after ANY fall of ENABLE, write the driver's registers again before switching (section 3) | DRV8353 p53 |
| **The converters' reference is filtered** through 2.2 Ω | Zero-current readings sit about 0.12 A off. Measure the zero with the bridge off at every start and subtract it (section 5, "Calibration") | blocks.py 7e |
| **The battery current monitor (IMON) is not to be trusted while braking.** TI does not say what it reads with the current reversed | Use IMON for motoring current only. For braking, sum the phase currents | circuit.py, "BRAKING CURRENT" |
| **The power button must be held until the FPGA has loaded**, about 4.1 s at the flash clock the ECP5 starts with | Raise `POWER_HOLD` as the first thing the design does. Ask for a faster flash clock in the design file's header if 4 s is too long (not tried) | lesson 12 |
| **The bridge's 12 MHz oscillator is silent on battery power** | Nothing: the FPGA has its own oscillator | circuit.py, the USB block |
| **Finer current steps** | The converters can average several samples themselves (ADS7038 p1). One count is still 80.6 mA; gain 20 stays because the trip levels must fit the amplifier's swing | blocks.py 7f |

## 0. Since 2026-11-29: what the FPGA must now also do

The channel board carries every feature since 2026-11-29 (../decisions.md, 33), and its FPGA is an ECP5. Sections 2 and
on still describe the twenty-pin header the board had before its own FPGA: the pins are now FPGA balls, listed in
circuit.py (FPGA_BALLS) and written to ../../fpga/board/channel.lpf. What the new blocks ask of the logic:

| Duty | Why | Where it is decided |
|---|---|---|
| Drive POWER_HOLD high as soon as it is loaded; drive it low to turn the robot off | The battery switch stays on only while the button is held or POWER_HOLD is high | circuit.py, "ON AND OFF" |
| Watch BTN_N (low while the button is pressed) | The same button can ask for "off" | circuit.py, the button's Schmitt inverter |
| Give TRIP_RESET a rising edge to re-arm the overcurrent trip, only with the current back in range and the bridge off | The trip latches; until re-armed, the gate driver's ENABLE is held low in hardware. Its state at power-up is not stated, so re-arm once at start | circuit.py, "the hardware overcurrent trip"; failsafe.py case 7 |
| Read TRIP | A trip at +-80 A has happened | the same |
| **Limit BRAKE_PWM's duty to the holding brake's rated voltage** | The coil is fed from the battery: 100 % duty puts 50 V on what may be a 24 V coil | decisions.md 33, row q |
| CHOP_FPGA may switch the brake resistor; OV_HW says the comparator is doing so | The comparator runs it alone above 57.4 V | blocks.py section 3 |
| Choose the sensor supply (SENS_5V_SEL, low = 3.3 V) before switching it on (SENS_ON); expect SENS_FAULT_N low for a few ms after changing 5 V to 3.3 V under load | The TPS2553 sees its output above its input and reports it (TPS2553 p15) | circuit.py, "the sensor supply" |
| Read encoders as differential (jumper made) or single-ended (jumper cut); judge a missing encoder from its signals | The receivers' output is undefined for a terminated, unplugged pair (AM26LV32E p2, p9) | circuit.py, "the position sensors" |
| Treat LIM1 or LIM2 HIGH as "at the limit" | Switches are wired normally closed, so a broken wire stops the joint | decisions.md 33, row v |
| Read the force converter (ADS1220), the motion sensor (ICM-42688-P) and the identity memory (24AA025E48) | New sensors | their datasheets, logged in ../datasheet-log.md |
| Read the battery current (IMON, converter 1 input 5: 2.4 V at 60 A) and PWR_FLT_I, PWR_FLT_T | The battery switch's own warning and over-temperature | TPS4811 p26, p9 |
| Read USB_ABSENT | Low while a cable is plugged in; the motor is held off in hardware then | decisions.md 32 |
| Keep the 1 kohm expansion lines as inputs until something is fitted | Unprotected pins, at battery ground | circuit.py, the expansion header |

The trial design in ../../fpga/board does the first three of these (power hold, re-arm while stopped) and leaves the rest
as placeholders (its channel_top.v lists them).

## 1. What to take away

1. **The driver starts with the wrong settings.** Five registers must
   be written and read back after ENABLE goes high and before the first
   switch command (section 3).
2. **The 60 A limit exists only if the logic builds it.** The driver's
   own trips come somewhere between 64 A and 192 A, or at 500 A. They
   catch a short circuit and nothing else (section 4).
3. **Read each phase's current at whichever centre of the PWM period
   is further from that phase's own last switching edge.** Since
   2026-11-27 the current is measured in the motor wire by an INA240
   per phase (decisions.md, 25), so it is there at every duty cycle.
   But each edge disturbs the reading for about 6 µs. Read every phase
   at the middle of the period only, and readings fail above about
   75 % duty, as badly as the old low-side shunts did
   ([lesson 11](../../sim/11_inline_current_sensing/README.md),
   section 4d). The current filter must be on its fast setting
   (section 5).
4. **With the FPGA missing the board is safe without help:** every
   MOSFET off, no chip selected. With the power side dead, only nFAULT
   tells the FPGA so. The data line does not (sections 2 and 6).
5. **Several limits have two values in this project,** and most of the
   numbers are calculated, not measured. Section 7 lists the
   disagreements and section 8 what nobody knows yet. Read both before
   fixing a constant in logic.

## 2. The header pins

**Out of date since 2026-11-28.** The 20-pin header and its three
isolators are gone: the FPGA is on the channel, on the battery side
(decisions.md, 30 and 31). The signals in this table still exist, as
FPGA pins; which pin carries which is `FPGA_IO` in `circuit.py`, and
what each rests at is printed by `failsafe.py`. The table below is kept
as it was written, for the reasons it gives. It has not been rewritten.

The 20-pin header is the only thing the FPGA sees of the channel. Pin
numbers follow the `HEADER` list in `circuit.py` (line 235): the first
name is pin 1.

"Rests at" is the level **on the power side** when the FPGA board is
unplugged or unpowered, which is what decides whether the board is
safe. It is taken from decision 19 and from the rules in `failsafe.py`.
`failsafe.py` was not run for this file.

| Pin | Net | Direction | Rests at, FPGA absent | What it is |
|---|---|---|---|---|
| 1 | +3V3_F | supply to the channel's FPGA side | no power | Feeds the FPGA side of the three isolators |
| 2 | GND_F | ground | | FPGA-side ground. Not the battery's ground |
| 3 | PWM_AH_F | FPGA to board | LOW: MOSFET off | Phase A high-side command |
| 4 | PWM_AL_F | FPGA to board | LOW: MOSFET off | Phase A low-side command |
| 5 | PWM_BH_F | FPGA to board | LOW: MOSFET off | Phase B high side |
| 6 | PWM_BL_F | FPGA to board | LOW: MOSFET off | Phase B low side |
| 7 | PWM_CH_F | FPGA to board | LOW: MOSFET off | Phase C high side |
| 8 | PWM_CL_F | FPGA to board | LOW: MOSFET off | Phase C low side |
| 9 | EN_F | FPGA to board | LOW: driver asleep, every MOSFET off | The driver's ENABLE |
| 10 | nFAULT_F | board to FPGA | (see below) | LOW means fault |
| 11 | SCLK_F | FPGA to board | LOW | SPI clock, shared by three chips |
| 12 | MOSI_F | FPGA to board | LOW | SPI data to the chips |
| 13 | MISO_F | board to FPGA | (see below) | SPI data from the chips |
| 14 | CS_DRV_F | FPGA to board | HIGH: not selected | Chip select, gate driver. LOW selects |
| 15 | CS_ADC_F | FPGA to board | HIGH: not selected | Chip select, converter 1 |
| 16 | CS_ADC2_F | FPGA to board | HIGH: not selected | Chip select, converter 2 |
| 17 | PHASE_FILTER_F | FPGA to board | LOW | Phase-voltage filter switches |
| 18 | CURR_FILTER_F | FPGA to board | LOW | Current filter switches |
| 19 | GND_F | ground | | |
| 20 | GND_F | ground | | |

Sources for the table:

- Pin order: `circuit.py`, `HEADER`.
- Which isolator carries what, and LOW or HIGH at rest: decision 19 in
  `board/decisions.md`; the comment block above `TO_POWER` in
  `circuit.py`. Both cite ISO table 7-1 page 28 and table 7-2 page 29.
- Pins 3 to 9 also have a 10 kΩ resistor to GND_F each (`circuit.py`,
  the loop after the three `isolator(...)` lines), so they are low
  while the FPGA is powered but not yet driving.
- LOW on a switch command means that MOSFET off: `failsafe.py`,
  `INPUTS`, citing DRV page 30, table 1. ENABLE low means asleep:
  DRV page 53.
- Chip selects are active low: DRV page 9; ADC page 3, table 5-1.

**The two lines coming back, when the power side is dead and the FPGA
is alive** (battery not connected, or the 3.3 V regulator down):

- **nFAULT_F reads LOW, which means "fault".** It crosses on an
  isolator that rests low. Decision 19; `failsafe.py`, `TO_FPGA`,
  citing DRV page 9.
- **MISO_F reads HIGH,** the same as its idle level. Every word read
  is all ones, which is not valid data but does not look like a fault.
  Decision 19: "The FPGA cannot tell a dead power side from the data
  line, and must use nFAULT."

**Which filter level is which.** Pins 17 and 18 drive SN74LVC1G66
switches. Their control pin is active high (`failsafe.py`, comment
after `INPUTS`, citing the switch's datasheet SCES323R page 3), and
the switch adds the extra capacitor, which is the slow setting (lesson
10, "The chain"). So HIGH should be slow and LOW, the resting level,
fast. No source states this in one sentence. Treat it as worked out
here from those two, and confirm it against `circuit.py` before
relying on it.

**Converter inputs** (`circuit.py`, the two ADS7038 parts):

| Converter | Input | Signal |
|---|---|---|
| 1 (CS_ADC) | AIN0, AIN1, AIN2 | Phase currents A, B, C (INA240 outputs, 1 kΩ and 1 nF filter; 1.65 V is zero) |
| 1 | AIN3, AIN4, AIN5 | Phase voltages A, B, C, each through 56 kΩ over 3.3 kΩ, taken on the motor's side of the shunt |
| 1 | AIN6 | Bus (battery) voltage, 56 kΩ over 3.3 kΩ, 100 nF filter |
| 1 | AIN7 | Board temperature: 10 kΩ thermistor beside the MOSFETs, 10 kΩ to 3.3 V |
| 2 (CS_ADC2) | AIN0 | Motor temperature (the motor's own thermistor, 10 kΩ to 3.3 V) |
| 2 | AIN1 | Force sensor, 0 to 3.3 V |
| 2 | AIN2 to AIN7 | Tied to ground |

## 3. Power-up sequence

This is a sequence, so it is numbered. Each step says where it comes
from. Steps marked "proposal" come from `board/appendage/architecture.md`,
which the owner has not yet approved.

1. **Have the FPGA powered before the battery is connected.**
   Why: the FPGA is meant to close the power switch, and to report a
   blown fuse. Number: none. Source: architecture.md, section 6, "Who
   powers the FPGA side" (proposal; no datasheet cited).
2. **Drive the six switch commands LOW, EN_F LOW and the three chip
   selects HIGH from the first moment the FPGA's pins are driven.**
   Why: these are the levels the board holds by itself, so nothing
   changes as the FPGA takes over. Source: decision 19; `failsafe.py`
   (DRV pages 9, 30 and 53; ADC page 3).
3. **Never drive two chip selects LOW together.**
   Why: two chips would drive the one MISO wire at once. Number: each
   converter pin is limited to 10 mA. Source: decision 19, "The flaw"
   and "Not covered" (ADC pages 3 and 4).
4. **Raise EN_F.** On the appendage board the driver's ENABLE is
   (EN_F AND RUN), so RUN must be high too (section 6).
   Number: how long the driver takes to wake is **not given in any
   source**. Source: architecture.md, section 6, "The stop line"
   (proposal).
5. **Write the driver's registers** over SPI, after ENABLE is high and
   before any switch command. Each register holds 11 bits.
   Why: at reset the gate currents are at their largest (1 A and 2 A),
   which for this MOSFET gives a 5.8 V/ns edge and a worst-case bump
   on the off gate of 2.4 V, above the lowest threshold of 2.2 V. That
   bump can turn on both MOSFETs of a pair.
   Source: lesson 08, "Registers firmware must write".

   | Address | Name | Word | What it sets | DRV page |
   |---|---|---|---|---|
   | 0x02 | Driver Control | 0x400 | OCP_ACT = 1 (a trip on one half-bridge shuts down all three); PWM_MODE = 00b (six separate commands) | 59, table 14 |
   | 0x03 | Gate Drive HS | 0x343 | LOCK = 011b (unlocked); IDRIVEP_HS = 0100b (300 mA); IDRIVEN_HS = 0011b (300 mA) | 60, table 15 |
   | 0x04 | Gate Drive LS | 0x643 | CBC = 1; TDRIVE = 10b (2000 ns); IDRIVEP_LS = 0100b; IDRIVEN_LS = 0011b | 61, table 16 |
   | 0x05 | OCP Control | 0x328 | TRETRY = 0; DEAD_TIME = 11b (400 ns); OCP_MODE = 00b (latched); OCP_DEG = 10b (4 µs); VDS_LVL = 1000b (0.5 V) | 62, table 17 |

   Words 0x04 and 0x05 changed on 2026-11-27 for the D2PAK MOSFETs (decisions.md, 29; lesson 08 redone):
   they were 0x543 (TDRIVE 1000 ns) and 0x12A (DEAD_TIME 100 ns, VDS_LVL 0.7 V). The larger gate takes longer
   to fill and empty, and its lower on-resistance needs a lower short-circuit threshold.
   Word 0x05 changed again on 2026-11-30, from 0x327 (VDS_LVL 0.4 V) to 0x328 (0.5 V), for Infineon's IPB027N10N5
   (decisions.md, 34): its higher resistance when hot made 0.4 V's earliest trip 63 A, under the 66 A to clear.
   | 0x06 | CSA Control | no word given | LS_REF = 0 (the low-side VDS monitor measures from SHx to SPx, and SPx is now grounded beside the low-side source: DRV page 38). The driver's own amplifiers are no longer used (decisions.md, 25), so their gain does not matter. Since 2026-11-27 SPx and SNx are both grounded, so the shunt trip (DIS_SEN, SEN_LVL) sees nothing across them. What to write in the rest of the word has not been worked out from the datasheet | 63, table 18 |

   Lesson 08's take-away says "four registers" and its table has these
   five rows. Write all five. See section 7 for the open choice of
   VDS_LVL.
6. **Read each register back and refuse to enable the bridge if any
   differs.**
   Why: the datasheet contradicts itself about the reset value of
   register 0x05 (page 62: the picture says OCP_DEG = 01b, VDS_LVL =
   1101b; the table under it says 10b and 1001b), so reset values
   cannot be trusted. Source: lesson 08, "Do not rely on the reset
   values" (DRV pages 60, 61, 62).
7. **Check nFAULT_F is HIGH.** LOW means a fault or a dead power side.
   Source: decision 19; `failsafe.py` (DRV page 9).
8. **Set CURR_FILTER_F for the fast filter** and leave it there
   whenever a current reading is used (section 5).
   Source: lesson 10, section 2.
9. **Measure the offset of each current channel** before any switch
   command, with every MOSFET off: no current flows, so the reading is
   the offset. The INA240's own offset is at most ±25 µV, which is
   50 mA (lesson 11, section 2; INA240 page 5). The 3.3 V supply and
   the converter add their own. Measuring it is cheap, but nothing
   says it is needed. (Before 2026-11-27 this step measured the gate
   driver's amplifiers, whose offset could be ±6 A.)
10. **Only now send switch commands.**

**After any stop, do steps 4 to 9 again.** The driver has been asleep.
Whether its registers survive sleep was not read, so assume they do
not. Source: architecture.md, section 6, "Be careful" (unverified
there).

## 4. Limits the logic must enforce all the time

### Current

- **Limit the phase current to 60 A, from the measured current.**
  Why: nothing in the driver will do it.
  Numbers: 30 A all day, 60 A peak (phase current amplitude). With
  VDS_LVL at 0.5 V (since the IPB027N10N5, 2026-11-30) the driver's trip
  clears the 66 A peak up to the MOSFET's 175 °C limit, and its latest
  cold trip is about 230 A (lesson 08). It is a short-circuit trip, not
  a current limit. The shunt trip's lowest setting is 500 A.
  Source: lesson 08, Part B, "VDS thresholds as currents" (DRV page
  16; table 17 page 62; FET page 3; FET page 6 figure 8, read by eye)
  and "The shunt trip" (DRV pages 16 and 51; table 18 page 63). Also
  STATUS.md, "Found and not fixed".
- **How fast the limit must act:** no source gives a figure. For
  scale, a short between two motor leads rises at 1.6 A/µs (lesson
  08, "Deglitch"; no page, it is 50.4 V over 32 µH), and one PWM
  period is 50 µs at the placeholder 20 kHz.
- **The measurement stops before the driver's trip starts.** The
  INA240 chain reads from about −160 A to +145 A (lesson 11, section
  1; INA240 page 5). The latest cold trip is 192 A. Between the two the
  logic sees a reading stuck at its limit.
- **The current swings about 12 A inside each PWM period** (lesson 10,
  section 3: 0.88 A/µs at 6 000 RPM and 30 A). A limit set on one
  reading per period does not see the peak. See section 7,
  disagreement 7.

### Time at current

- **Do not hold 60 A longer than the burst time.** Why: the MOSFET
  passes 125 °C.
  Number: **2.1 s** starting steady at 30 A with the frame at 50 °C
  and the motor turning (6.9 s to 150 °C). Lesson 06 says "use 2
  seconds, not 3". A review finds **under 1 s with the motor held
  still**. See section 7, disagreement 1: this number is not settled.
  Source: lesson 06, "The result that matters" (no datasheet page: the
  inputs are assumed, see its "What this does not cover");
  `board/reviews/lessons-review.md`, findings 1 and 3.
- **The burst time depends on where it starts.** The 2.1 s assumes a
  start at steady 30 A and a 50 °C frame. With the frame at 100 °C no
  60 A burst stays under 125 °C, however short. Source: lesson 06,
  "What moves the answer".
- **How long to wait between bursts:** no source gives a figure. The
  heat path's time constant is 2.2 s as a chain, 3.2 s as one store
  (lesson 06, check 2).

### Temperature

- **Limits the sources use:** 125 °C as the working limit for the
  MOSFET's junction and 150 °C as the MOSFET's limit (lesson 06;
  lesson 08 calls 150 °C "the MOSFET's 150 °C limit"; no page given
  for either).
- **What the logic can read:** a thermistor on the board beside the
  MOSFETs (converter 1, AIN7) and the motor's own (converter 2, AIN0).
  Neither is the junction. No source says what thermistor reading
  corresponds to a 125 °C junction, and no source gives a count or a
  conversion. See section 8.
- **At steady 30 A** the three cases in lesson 06 give 78, 98 and
  147 °C (check 1). The third is over the limit with no burst at all.

### Bus voltage

The bus is the battery's wire on the board. Braking pushes it up.

- **Keep the bus at or under 75 V.** Why: the gate driver's supply pin
  is 75 V recommended, 80 V absolute, and it, not the 100 V MOSFET,
  sets the ceiling. Source: STATUS.md, "Found and not fixed";
  `board/reviews/footprint-and-pin-review.md`, finding 5;
  lessons-review.md, finding 5 (DRV page 10 for 80 V, page 11 for
  75 V). Lesson 04 says 80 V: section 7, disagreement 2.
- **Ease off braking as the bus rises.** Why: the hardware stop is too
  slow for the worst case. If 50 A more returns than the brake
  resistor takes, the bus goes from 68 V to 75 V in 0.34 ms, and the
  driver takes up to 1 ms to switch off after ENABLE falls.
  Number: no source says at what voltage to start or how steeply.
  Source: architecture.md, section 3, "The weak point" (DRV page 12,
  tSLEEP). Proposal.
- **Proposed levels,** all placeholders: full battery 50.4 V; brake
  resistor off at 56 V, on at 60 V; over-voltage stop at 68 V (pulls
  the stop line); ceiling 75 V. With ±3 % assumed for the parts, the
  stop falls between 66.0 and 70.0 V. Source: architecture.md, section
  3, "Thresholds"; lesson 04 (56 and 60 V: "no reference, design
  decision still to make").
- **Sensing delay costs volts.** At 11.4 V/ms (10 A into 880 µF) each
  100 µs of delay lets the bus rise 1.1 V further. On the appendage
  board with 2424 µF the rate is 4.1 V/ms. Source: lesson 04, "What
  this lesson does not cover"; architecture.md, section 3.
- The brake resistor's switch is drawn as a comparator in hardware
  (lesson 04), not as logic. It is not on the channel board. Whether
  the FPGA drives it is not decided in any source.

### Duty cycle, so that current readings stay valid

**Superseded on 2026-11-27.** With the shunts in the motor wire there is
no duty-cycle limit for current sensing, provided each phase is read at
its better centre (take-away 3, and "When to sample" below). Lesson 11,
section 4. What follows applied to the low-side shunts and is kept for
the record.

The **duty cycle** d is the share of each PWM period a phase's
high-side MOSFET is on. The low side is on for the rest, and that is
the only time the shunt carries the motor's current.

- **Keep d at or under 76.3 % on every phase for three good readings,
  or under 80.5 % on two phases and work the third out** (the three
  currents add up to zero). Why: after a low-side MOSFET turns on, the
  reading needs 7.55 µs to settle and each reading takes 2.1 µs.
  Numbers: 0.1 + 7.55 + 2 × 2.1 = 11.85 µs of low-side time for three
  readings; 9.75 µs for two. Period 50 µs.
  Source: lesson 10, section 2, "The budget" (settling: DRV page 14,
  typical figures; conversion: ADC page 7; dead time: DRV page 13).
- **What that costs in speed,** with ordinary centred PWM: three
  readings up to modulation depth 0.526 (about 7 100 RPM), two up to
  0.704 (about 9 500 RPM). Above that "the top 30 % of the speed range
  has no trustworthy current measurement". Source: lesson 10, section
  2, table.
- **Flat-bottom PWM** (one low-side MOSFET stays on for the whole
  period) would reach 0.763 and 0.930. Lesson 10 calls it "a proposal,
  not a decision", with costs it did not study.
- The switching frequency itself, 20 kHz, is a placeholder (lesson 05,
  "The test loop"). Every figure in this subsection moves with it.

### Dead time

- The driver adds its own: 400 ns once register 0x05 is written (100 ns until the D2PAKs, 2026-11-27), plus
  a handshake that waits for the other gate to go low (lesson 08,
  "The driver's handshake and dead time"; DRV pages 13, 36, 37; table
  17 page 62). How that combines with any dead time the logic adds is
  flagged unverified in lesson 08. No source asks the logic to add
  one.

## 5. Measurement

### The SPI bus to the converters

- **Clock at 8 MHz.** Why: a clock edge crosses an isolator (up to
  18.5 ns), the converter answers (up to 16 ns), the bit crosses back
  (18.5 ns), and with 3 ns assumed for the FPGA that must fit in half
  a period: 8.9 MHz at most. This holds if the FPGA reads on the
  opposite clock edge, as plain SPI does.
  Source: lesson 10, section 3 (ISO page 20; ADC page 7; the 3 ns is
  assumed).
- **One reading is 12 clocks plus a 600 ns conversion: 2.1 µs.** Three
  currents span 4.2 µs first to last. Source: lesson 10, section 3
  (ADC pages 7 and 19).
- **Name the next input in the first 5 bits of each frame**
  ("on-the-fly" mode), and keep the chip select high for the whole
  600 ns conversion. Source: lesson 10, "Where the figures come from"
  (ADC page 26, figure 7-15) and "What this lesson does not cover":
  both timings were read from figures, not stated numbers; the second
  is the cautious reading.
- The driver's own SPI clock rate and frame layout: **not given in
  any source.**

### Scale

- **Since 2026-11-27: INA240A1, gain 20, 0.5 mΩ.** One count is
  80.6 mA; 1 A is 12.4 counts. Zero current reads at half of 3.3 V;
  current flowing out to the motor reads above it. The range is about
  −160 A to +145 A. The largest errors are the shunt's 1 % (0.6 A at
  60 A) and the INA240's gain error, at most 0.2 % (0.12 A). Source:
  lesson 11, sections 1 and 2 (INA240 page 5).

The figures below are for the gate driver's amplifiers, used until
2026-11-27:

- **Gain 20.** One count is 80.6 mA; 1 A is 12.4 counts; the range is
  ±140 A. Zero current reads at half of 3.3 V. Gain 40 stops at ±70 A,
  too close to 60 A once offset and ripple are counted.
  Source: lesson 10, section 1 (DRV page 14; page 15 for the centre;
  page 63 table 18 for gain 20 at power-up).
- **Errors to expect at gain 20:** gain ±3 % (±1.8 A at 60 A); shunt
  1 % (±0.6 A at 60 A); offset drift 20 mA per °C typical; converter
  under ±0.3 A. Source: lesson 10, section 1 table (DRV page 14; ADC
  page 5).

### When to sample

**Since 2026-11-27 (in-line sensing):** read each phase at whichever
centre of the period (its middle, or its start) is further from that
phase's own last edge. The gap is then at least 7.7 µs at top speed,
against the 6.1 µs the edge's disturbance needs to die away through
the filter. That takes two converter frames per period, one at each
centre. Each reading lags the current by about 1.4 µs (0.8° at top
speed), and the error from the current's slope (up to 2.5 A at 60 A)
is predictable. Source: lesson 11, sections 4b to 4d (INA240 figures
7-21 and 7-22, read by eye; the gain of the part in those figures is
not stated).

The rest of this subsection is for the old low-side shunts:

- **Sample a phase's current only while its low-side MOSFET is on,
  and no sooner than 7.55 µs after it was told to turn on** (plus the
  100 ns dead time). Source: lesson 10, section 2.
- **Aim for the centre of the low-side window.** The current there is
  close to the average over the period. Each reading shows the current
  about 1.2 µs late. Source: lesson 10, section 3, "The current is
  never still".
- **Expect up to about 3.2 A of error at 30 A (11 %)** at 6 000 RPM,
  from reading late and in turn. The error is slope × (time after
  centre − 1.2 µs). Lesson 10 says firmware "could" correct it, given
  the speed and the motor's inductance. It does not ask for that.
- **Worst-case carry-over between readings:** 0.45 A when two
  successive inputs are 90 A apart, because the converter's sampling
  capacitor holds the last input's voltage. Half a count would need
  3.3 µs per reading. Source: lesson 10, section 3 (ADC page 5; page
  14).

### What to discard

- **Any current reading taken with the slow filter on.** It needs
  117 µs to settle, more than two PWM periods; at 50 % duty it shows
  83 % of the current, and the share changes with duty. Source: lesson
  10, section 2.
- **Any reading from a phase whose low-side window was shorter than
  the budget.** Work that phase out from the other two. Source: lesson
  10, section 2.
- **Any reading while nFAULT_F is low.** With the power side dead the
  data line reads all ones. Source: decision 19; `failsafe.py`.
- **A current reading at or beyond ±140 A** is the amplifier at its
  limit (accurate only between 0.25 V and 3.05 V at its output), not a
  measurement. Source: lesson 10, "The chain" and section 1 (DRV page
  14).

### Calibration

- **Offset:** read each current channel while its low-side MOSFET is
  off. Up to ±6 A before calibration. The driver calibrates itself at
  power-up; how much is left afterwards is not in the datasheet.
  Source: lesson 10, section 1 (DRV pages 14, 44, 45).
- **Repeat it as the board warms:** the drift is 20 mA per °C typical.
  How often is not stated in any source.
- **Gain** (±3 %) and **shunt** (1 %): no source gives a way to
  calibrate them.

### The filter controls

- **Current filter: fast only**, whenever the reading is used for
  current (above).
- **Phase-voltage filter:** which setting to use when "is a firmware
  decision. It is not made here" (lesson 03, "Why no single setting is
  right"). Either position is a safe one (`failsafe.py`, comment after
  `INPUTS`).

## 6. What happens when things fail

### What the hardware does with no help from the logic

| Event | What the board does | Source |
|---|---|---|
| FPGA board unplugged or unpowered | Six switch commands LOW, ENABLE LOW: every MOSFET off, driver asleep. Three chip selects HIGH: no chip drives the data wire | Decision 19; `failsafe.py`; ISO table 7-2 page 29; DRV pages 30 and 53 |
| FPGA powered but a pin not driven | An open isolator input gives the same default; pins 3 to 9 also have 10 kΩ to ground | Decision 19; `circuit.py` |
| Both MOSFETs of a pair commanded on, or too little dead time | The driver waits for the other gate to go low (handshake), then adds 400 ns, once register 0x05 is written | Lesson 08, Part A; DRV pages 13, 36, 37 |
| Short circuit | The driver sees the voltage across a MOSFET pass 0.5 V (0.4 V until 2026-11-30) for 4 µs and shuts all three half-bridges down, gently, and keeps them off (latched). All of this only **after** registers 0x02 and 0x05 are written | Lesson 08, "Deglitch and what happens on a trip"; DRV pages 50, 51, 52; page 59 table 14 |
| A gate that does not move within TDRIVE (2000 ns) | Reported as a fault | Lesson 08, "Recommended settings"; DRV page 37 |
| Power side dead | nFAULT_F reads LOW at the FPGA | Decision 19 |
| RUN (the stop line) low or its cable broken | ENABLE forced low whatever the FPGA does; driver asleep within 1 ms; the motor coasts, it is not braked. **Proposal: the gate is on the appendage board, which does not exist yet** | architecture.md, section 6; DRV page 12 |
| Bus over 60.3 V | A comparator sets the trip latch: the six switch commands and ENABLE go low until the logic clears it. On the board since 2026-12-06 (it was a proposal at 68 V with no part) | circuit.py; blocks.py 7a; lesson 13 |
| A USB cable plugged into the board's socket (since 2026-11-28) | ENABLE forced low whatever the FPGA does, for as long as the cable brings 5 V. **The FPGA has no pin that tells it so:** it sees the driver asleep and cannot tell why. The 3.3 V rail is then fed from the cable, so the FPGA, the converters and the amplifiers run with or without a battery | Decision 32; `failsafe.py`, case 6; `circuit.py`, "THE LOCK-OUT" |

### What only the logic can do

- **Hold the current to 60 A, and hold 60 A for a limited time**
  (section 4). The driver's trips are for short circuits.
- **Write the settings that make the driver's trips right at all**
  (section 3, steps 5 and 6).
- **Clear a latched fault.** After a trip the bridge stays off until
  the FPGA clears it; latched was chosen "so that the FPGA, which
  knows what the robot is doing, decides" (lesson 08; "no reference,
  design decision"). The alternative retries by itself after 8 ms
  (DRV page 51).
- **Tell a stop from a fault-clear on ENABLE.** A low pulse of 8 to
  40 µs on ENABLE does not stop the driver. It resets its fault
  conditions. So: to stop, hold EN_F low, and for longer than 1 ms if
  the driver must be known to be asleep; to clear faults on purpose,
  pulse within 8 to 40 µs; and never let a glitch produce such a
  pulse by accident. Source: architecture.md, section 6, "Be careful"
  (DRV's pin table, pages 3 to 8; DRV page 12 for 1 ms). The
  architecture raises this about the RUN wire, which "needs a filter".
  The same figures apply to anything the logic does with EN_F.
- **Rewrite the registers after every stop** (section 3).
- **Hold EN_F low after a stop until told over CAN to go on.** As
  proposed, RUN going high again would otherwise let the FPGA
  re-enable. Source: architecture.md, section 6, "Should a stop
  latch?": "That part is software."
- **Ease off braking before the bus reaches the over-voltage stop**
  (section 4).
- **Notice a dead power side through nFAULT_F,** not through the data
  line (section 2).
- **Keep two chip selects from being low together** (section 3).

### What neither does yet

- **Stop safely.** ENABLE low gives coasting and nothing else. "An
  appendage that goes limp falls." Whether to coast or brake when
  stopped is open question 7 in architecture.md.
- **A brake-resistor switch stuck on:** 4 Ω across the battery, 635 W
  without end. "Nothing here guards against that" (lesson 04).
- **An FPGA that is powered and drives a wrong level.** Not covered by
  `failsafe.py`.
- **The moments while a supply rises or falls.** Isolator outputs are
  undetermined between 1.7 and 2.25 V (`failsafe.py`; ISO page 29,
  note 1).
- **A stop path with one isolator and one gate per channel** is a
  single path. If either fails high, the stop does not reach that
  channel. No safety standard was read (architecture.md, section 6).

## 7. Disagreements between sources

Most of these are already listed in
`board/reviews/lessons-review.md`, "Disagreements between lessons, and
with the board". They are repeated here where a firmware constant
depends on them.

1. **How long 60 A may last.**
   - `features.md` row O and `thermal.py`: "a few seconds", about 3
     (3.1 s as one store).
   - Lesson 06, lesson 09, STATUS.md: 2 s (2.1 s as a chain of three).
   - lessons-review.md, finding 1: 1.07 s from a 78 °C start and
     0.65 s from a 98 °C start with the motor **held still**, on the
     one-store model, and about two thirds of those on the chain.
     Finding 3 adds that the MOSFET's heat store is probably assumed
     too large, and expects the 2.1 s to fall to roughly 1.2 to 1.5 s
     even when turning.
   - **The more careful one is the review's.** A balancing robot
     spends its time near standstill, where each conducting MOSFET
     makes 15.4 W instead of the 8.28 W lesson 06 used for a turning
     motor, and lesson 06 only worked out the turning case. But the review's figures are
     the reviewer's own sums, not a script with a check, and every
     input is assumed. Until something is measured, the cautious
     reading is under 1 s at standstill and no more than 2 s turning.
2. **The bus-voltage ceiling.**
   - Lesson 04 and `features.md` row N: 80 V "not to pass".
   - STATUS.md, bom.md, architecture.md, both reviews: 75 V.
   - **75 V is the more careful one.** 80 V is the driver's absolute
     maximum (DRV page 10); 75 V is its recommended maximum (DRV page
     11). Lesson 09 adds a second reason to stay low: the proposed
     bus capacitors are 80 V parts, and that against a 75 V ceiling
     is left as the owner's call.
3. **The 3.3 V regulator's frequency.**
   - Decision 7 and a note in `circuit.py`: about 100 kHz.
   - Lesson 07: about 37 kHz at the board's 15 mA, and it moves with
     the load; at 7 or 8 mA it would be near the 20 kHz PWM.
   - **Lesson 07 is the more careful one:** it simulates the light
     load, where the datasheet's formula (DRV page 47, equation 6)
     does not hold (LM5008A datasheet SNVS583H, page 12). Why it
     matters to firmware: the amplifiers centre their output on half
     of this rail (DRV page 15), so its ripple, 13 mV, reaches the
     current readings at about half its size, at a frequency that is
     not fixed. Whether the converter's use of the same rail cancels
     it "is not worked out".
4. **Full scale of the current reading.**
   - Lesson 05 and the datasheet log: ±165 A at gain 20. Lesson 08:
     ±82.5 A at gain 40.
   - Lesson 10: ±140 A and ±70 A.
   - **Lesson 10 is the more careful one:** it allows for the
     amplifier's output stopping 0.25 V short of each end (DRV page
     14). The others use the whole 3.3 V.
5. **Which gain.**
   - Lessons 03 and 05 use gain 20. Lesson 08 argues from gain 40.
   - Lesson 10: gain 20, with reasons (offset and ripple leave too
     little room under ±70 A).
   - **Lesson 10 is the more careful one,** being the only one that
     studied the choice. lessons-review.md notes it was "not decided
     anywhere" when the review was written.
6. **The slow current filter.**
   - Lessons 03 and 05 treat it as a usable setting. Lesson 05's
     check 4 runs the control loop on it.
   - Lesson 10: it cannot be used for current on this board.
   - **Lesson 10 is the more careful one:** 03 and 05 feed the filter
     a signal that is always present, and with low-side shunts it is
     not (lessons-review.md, finding 6).
7. **The driver's short-circuit setting, VDS_LVL.** Since 2026-11-30 (the IPB027N10N5) lesson 08 recommends 0.5 V
   (1000b, word 0x328 in section 3); from 2026-11-27 (the CSD19536KTT) it was 0.4 V (0111b, 0x327). Both checked
   against the 66 A peak (ripple included) up to 175 °C; what
   follows was written for the old MOSFET and stays for the record.
   - Lesson 08: 0.7 V (1010b), which "clears 60 A up to the MOSFET's
     150 °C limit with 7 % to spare". It also notes the owner may
     prefer 0.6 V.
   - lessons-review.md, finding 2: that ignores ripple. 60 A plus
     half the 12 A swing is 66 A, above the earliest trip of 64.3 A
     at 150 °C, and the ripple peak lasts far longer than the 4 µs
     deglitch. It offers 0.8 V (1011b; earliest 73 A, latest cold
     220 A), or keeping 0.7 V and accepting it only up to about
     140 °C.
   - **The review is the more careful one** on the false-trip side: a
     false trip on a balancing robot is a fall. Neither is decided:
     "Owner's call." The word 0x12A in section 3 is lesson 08's 0.7 V.
     No source gives the word for 0.8 V.
8. **How fast a fault current rises.**
   - Lesson 03: 3.15 A/µs (50.4 V across one 16 µH winding).
   - Lesson 08: 1.6 A/µs (across two windings, 32 µH, a short between
     two leads).
   - Both are labelled as what they are. The review (finding 20)
     prefers two windings for a lead-to-lead short. For how fast the
     logic's limit must act, the faster figure is the cautious one.
9. **The highest phase voltage.**
   - Lesson 05: 29.1 V, which needs space-vector modulation. Lesson
     09: plain sine PWM, 25.2 V.
   - Lesson 10 then lowers what is usable: current can only be read
     up to depth 0.526 or 0.704 of the 29.1 V. Lesson 05 says so
     itself: "The usable limit will be lower."
   - **Lesson 10's is the one firmware must work to.**
10. **Heat per switching edge.**
    - Lesson 06 and `thermal.py`: count only the 29 ns the voltage
      takes to swing.
    - Lesson 08: current time plus voltage time, 41 ns, 1.4 times
      more.
    - **Lesson 08 is the more careful one.** More switching heat
      shortens the burst time in disagreement 1 further. By how much
      is not worked out anywhere.
11. **How many registers.** Lesson 08's take-away and
    architecture.md say "four registers"; lesson 08's table has five rows, the fifth
    (0x06) with fields but no word. Write all five.
12. **The amplifier's centre voltage.** Lesson 05 calls 1.65 V "our
    working assumption, not read from the datasheet". Lesson 10 cites
    it: DRV page 15, and page 63 table 18 for the power-up setting.
    Lesson 10 is the later and the cited one.

## 8. What is not covered and not known

### What this file does not cover

- **It adds nothing.** No requirement here was worked out for this
  file, except the two places that say so (which filter level is
  slow, and the gap between ±140 A and the 192 A trip).
- **No datasheet was opened.** Every page number is copied from the
  source named beside it. If a source is wrong, so is this file.
- **The control loop itself** (gains, bandwidth, the rotor angle,
  encoders, CAN messages). Lesson 05 covers a model of it.
- **The appendage board.** The stop line, the brake resistor, the
  over-voltage comparator and the power switch are proposals in
  `architecture.md`. None is on the channel board.
- **Nothing has been built or measured.** STATUS.md: "Nothing here has
  been built."

### Not given in any source, and needed to write the logic

- How long the driver takes to wake after ENABLE goes high.
- The driver's SPI frame layout and its highest clock rate.
- The whole word for register 0x06.
- Which registers report faults, and how to read what tripped.
- What thermistor reading means a 125 °C junction; any temperature
  threshold in counts.
- How fast the 60 A limit must act, and what it should do when it
  acts (reduce, or switch off).
- How long to rest between 60 A bursts.
- At what bus voltage to start easing off braking.
- How often to repeat the offset calibration.
- The switching frequency (20 kHz is a placeholder).

### Flagged "unverified" or "not in the datasheet" by the sources

From lesson 08:

- The gate voltage at which the driver's handshake decides a MOSFET is
  off.
- Whether the VDS check is paused during TDRIVE.
- How the driver's dead time combines with any the FPGA adds.
- Which reset value of register 0x05 is true (the datasheet
  contradicts itself, page 62).
- Whether 4 µs deglitch is short enough for a short inside the bridge.
- The spread of the driver's currents and times: typical values only.
- The board's stray inductance (10 nH assumed), which decides whether
  the 300 mA gate currents are right.
- Gate drive voltages at 48 V; on-resistance at the high side's
  10.5 V; threshold falling with temperature.

From lesson 10:

- **How the amplifier really settles.** The figures are typical, with
  no maximum, given once for the chip family. If this part were as
  slow as its 1 MHz bandwidth divided by its gain, settling would
  take 23 µs, not 1.6 µs, "and every limit in section 2 would be much
  lower. Unverified. Measure it on the first board."
- Offset left after the chip's own calibration.
- What the converter's sampling capacitor holds between readings.
- The converter's exact timing (read from figures).
- The FPGA's input timing (3 ns assumed).
- Ringing on the shunt after a MOSFET switches, which adds to the
  wait. Not modelled.
- Current in a body diode, and noise.
- Where the sense tracks join the shunt. STATUS.md: the measurement
  "is not a true four-wire connection"; 1 mm of power copper in the
  path would add 14 % to every reading. No firmware calibration for
  this is given.

From lesson 06 and its review:

- Hole plating, the insulating pad, the frame's temperature and every
  heat capacity are assumed. "Nothing here is measured."
- The model is too slow for short pulses: bursts under about a tenth
  of a second are hotter than it says.
- Six MOSFETs heat one board; each is modelled alone.

From lesson 07:

- Start-up, overload and short circuit of the 3.3 V regulator are not
  modelled. How much capacitance the 22 µF part keeps under voltage
  is unverified.
- Whether rail ripple cancels in the current readings.

From lesson 04 and architecture.md:

- How much current really comes back when braking (10 A is an
  example).
- How much the battery absorbs. No battery datasheet was read.
- Every brake threshold is a placeholder.
- Whether the driver's registers survive sleep.
- Whether a stop should latch in hardware.
- The filter on RUN, the AND gate, the transistor: not chosen, no
  datasheet read.
- With three switch commands instead of six (a pin-saving option), how
  a phase is left floating "was not read from DRV: unverified".

From decision 19 and `failsafe.py`:

- Supplies rising or falling.
- A strongly driven input weakly powering an unpowered side through a
  protection diode: "not analysed". This bears on what the FPGA
  drives while the power side is dead.
- The driver's own 100 kΩ pull-downs (DRV page 12) are not in the
  check.

From lesson 05:

- Whether the motor may turn at 13 400 RPM: "our records hold no
  speed limit for it".
- The voltage is applied one and a half periods after the reading it
  came from; at top speed the rotor has turned 43° by then. Not
  tested.
