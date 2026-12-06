# Full audit of the channel board and its circuit, 2026-12-06

**What to take away:** the board is further from buildable than STATUS.md
says. STATUS.md lists what the checks report (128 connections not made,
one rule error). This audit found faults the checks cannot see: the board
cannot switch itself on from its button, two protection parts do not
protect, a 5 V sensor can overdrive the FPGA, and the layout places many
parts where their job cannot be done. The checks are careful about
arithmetic and weak about behaviour.

Asked for by the owner: "a full audit of the circuit board / schematic,
with strong criticism". Nothing in the design was changed.

## How this was done, and what it does not cover

- Read all of `channel/circuit.py` (the circuit), STATUS.md, features.md
  and the channel README.
- Ran `channel/check.py` today. It fails, as STATUS.md says it does.
- Measured `kicad/channel.kicad_pcb` with my own short scripts (KiCad's
  `pcbnew` module), separately from the project's checks.
- Checked each part claim below against the datasheet copies in
  `~/.cache/foc-datasheets`. Page numbers are PDF pages.
- **Not covered:** `planted.py` was not run (about an hour, and known to
  be out of date). The FPGA code, the lessons in `sim/`, the footprints'
  dimensions and the reference VESC board were not re-audited. FTDI's
  datasheet is not in the cache, so nothing here about the USB bridge is
  verified. Timing figures marked "my estimate" are hand sums, not
  simulations.

## 1. Circuit faults that are not in STATUS.md

Worst first.

### 1.1 The board cannot turn itself on from the button

- **What happens.** The button raises ON_REQ, which turns the battery
  switch on. The "power hold" gate (an SN74LVC1G08) also drives ON_REQ
  directly. Its output is push-pull: it drives low as firmly as it
  drives high (TI SN74LVC1G08, section 7.3.1, page 10). As soon as the
  3.3 V rail comes up, POWER_HOLD is still low (the FPGA is not loaded),
  so the gate pulls ON_REQ to 0 V against the button's 667 kΩ. The switch
  turns off again.
- **Why the FPGA cannot rescue it.** My estimate: the bus rises about
  1.6 V per millisecond during the gentle start, so 3.3 V appears a few
  milliseconds after the press. The FPGA's loader starts at 2.4 MHz
  (Lattice FPGA-TN-02039, page 26); a 9.74 Mbit design takes seconds at
  that rate, and tenths of a second at best. The switch is off long
  before POWER_HOLD can rise. The board will cycle on and off while the
  button is held.
- **Why the check passed.** `blocks.py` checks the button's divider
  ratio. It does not model the gate while its supply is up.
- **Fix.** A small diode from the gate's output to ON_REQ, so the gate
  can only raise it. Then simulate the whole start-up.

### 1.2 Two protection parts do not protect

- **The surge diode clamps above what it guards.** The SMBJ58A holds a
  6.5 A surge to 93.6 V (Littelfuse SMBJ, page 2). The gate driver's
  supply pin may not exceed 80 V (DRV8353, page 10), and the bulk
  capacitors are 80 V parts. So by the time the diode is working, the
  parts behind it are past their limits.
- **The reverse-battery MOSFET's gate has no clamp.** Its gate is the
  battery voltage times 0.248. Its limit is 20 V (Infineon IPB027N10N5,
  page 3). That is reached at 80.6 V; at the diode's 93.6 V the gate
  sees 23.2 V. `blocks.py` checks only up to 75 V and passes.
- **Fix.** A 15 V Zener diode from gate to source. Choose the surge
  diode from the 80 V limit downward, and say in the notes that the
  brake resistor, not the diode, is what holds the bus.

### 1.3 A 5 V Hall sensor can overdrive the FPGA

- The board offers the sensors 5 V. A Hall sensor on 5 V that drives its
  output, or has a pull-up to its own supply, puts up to 5 V on an FPGA
  pin through 1 kΩ. The FPGA's limit is 3.63 V (Lattice FPGA-DS-02012,
  table 3.1, page 51).
- `circuit.py` says the TPD4E1U06 "would clamp" this. It will not: it
  stands off 5.5 V and breaks down at 6.5 V or more (TI TPD4E1U06,
  pages 1 and 5).
- **Fix.** A divider or a 5 V-tolerant buffer on the three Hall lines.

### 1.4 The USB bridge's oscillator runs into an unpowered chip

- Since 2026-11-29 the bridge's 12 MHz oscillator is on the board's
  3.3 V, which is live on battery power. The bridge itself is powered
  only by the cable. So on battery the oscillator drives a 12 MHz square
  wave straight into a chip with no supply, with no resistor in the line.
- The project already treats this as a risk on the four JTAG lines
  (470 Ω each, "NOT VERIFIED"). The clock line was missed.
  `datasheet-log.md` still says the oscillator is on `+3V3_USB`.
- **Not verified:** what FTDI's OSCI pin tolerates. FTDI's datasheet is
  not in the cache.
- **Fix.** Power the oscillator from the bridge's own 3.3 V output.

### 1.5 Every hardware stop goes through one slow pin

- The overcurrent trip, the watchdog, the stop line and the USB lock-out
  all act only by pulling the gate driver's ENABLE low.
- TI gives one figure for that: up to 1 ms to reach sleep (DRV8353,
  page 12). In sleep the gates are held only "by an internal resistor"
  (page 53). TI does not say how fast the MOSFETs turn off after ENABLE
  falls. `blocks.py` adds up 1 µs of filter and 0.45 µs of comparator
  and stops there, so the trip's real speed is unknown.
- ENABLE low also resets every register to its default (page 53). The
  defaults are wrong for these MOSFETs (lesson 08). firmware-notes.md
  knows this, but it means every trip, every USB plug-in and every stop
  leaves the driver mis-set until software rewrites it.
- **Fix.** Let the trip also force the six PWM inputs low (the driver
  then turns the MOSFETs off actively), and keep ENABLE for the slower
  stops.

### 1.6 The board cannot see its own over-voltage

- The bus divider reads full scale at 59.3 V (decisions.md, line 105).
  The ceiling is 75 V. Between the two, the FPGA is blind, and the
  converter's inputs are being driven past its supply, which disturbs
  the current readings taken by the same chip.
- The "hardware stop at 68 V" in firmware-notes.md is a proposal with no
  part on the board. The only hardware defence is the brake-resistor
  comparator at 57.4 V, and it does nothing if no resistor is fitted.
- **Fix.** Divide for 80 V full scale. Add the over-voltage comparator
  (one is spare in the second LM339LV).

### 1.7 Smaller points

- **Braking current through the battery switch's sense circuit** is
  marked "NOT VERIFIED". Braking is normal use, not a corner case. It
  should be settled before layout.
- **Current measurement uses a fifth of its range.** 10 mV per amp on a
  3.3 V converter is ±165 A full scale, 0.08 A per step. For a 30 A
  board that is coarse. The values were copied from the VESC, which is
  a larger controller.
- **The converters' reference is the 3.3 V logic rail** (ADS7038,
  section 7.3.2, page 14), which also feeds the FPGA's pins and comes
  from a switching regulator. No filter separates them.
- **The CAN connector's 5 V and stop line have no protection** against
  a wrong plug.
- A stale comment in `circuit.py` (line 751) still gives the old TI
  MOSFET's safe area for the gentle start.

## 2. Layout faults

The figures are measured from the board file today.

### 2.1 Nothing to bolt it down with

- The heat design is "the board bolts to the frame". The board has no
  mounting holes. The only holes over 2 mm are the seven wire pads.
- It also has no test points and no fiducial marks (the marks an
  assembly machine aligns to), with a 256-ball chip on it.

### 2.2 The battery's own path is the thinnest and is not checked

- From the battery pad through the fuse and shunt, the copper is 5.8 mm
  wide at most, on two layers joined by 4 vias (BATT_P) and 6 (BATT_F).
- `circuit.py` records that Littelfuse asks for 25 mm of 6 oz copper at
  50 A for the fuse's rating to hold. The fuse sum in `blocks.py` does
  not take the copper into account.
- `powerpaths.py` starts at VBUS. It never measures BATT_P, BATT_F,
  BATT_S, BATT_N or the brake resistor's copper.

### 2.3 The motor current runs in thin copper through small vias

- By the project's own figures: 60 A through 0.161 mm² of back copper
  (373 A per mm²), and 4.3 A in each 0.3 mm via beside the shunt.
- Copper from phase node to motor pad is 2.3 mΩ: nearly the MOSFET's
  2.7 mΩ and almost five times the shunt.
- All of it assumes 35 µm copper. No stack-up has been chosen, and no
  fabricator's figures were read. For 60 A, thicker copper should be
  specified, and the current kept on more than one layer.

### 2.4 Parts are placed by group, not by the pin they serve

- **Regulators.** Nearest input capacitor: 13.5 mm from the 12 V
  regulator (and that is a bulk can; its own ceramics are 19 mm away),
  15 mm from the 5 V regulator, 7.8 mm from the 3.3 V regulator. These
  switch at 300 kHz to 1.5 MHz. The 5 V and 12 V rails are 0.2 mm
  tracks with no copper area.
- **Battery switch controller.** Its sense resistors, supply filter,
  boost capacitor and monitor resistor sit 25 to 30 mm from the chip.
  The 30 mV sense signal goes about 35 mm out and 35 mm back, beside
  the switch MOSFET.
- **A capacitor in the wrong place.** `circuit.py` says the 1 nF on
  IMON is "at the converter". On the board it is 90 mm from the
  converter.
- **A pull-up 66 mm from its pin** (R116 to U33). The router joined
  that two-pin net with 143 mm of track and 110 vias.
- **Room is not the reason.** 118 of the board's 270 ten-millimetre
  squares have no part centred in them (large parts overlap some).

### 2.5 The FPGA's core has no nearby capacitors

- Every 100 nF named for a core ball sits 20 to 25 mm from the FPGA.
  The 1.1 V reaches the balls through one neck of back copper 1.8 mm
  wide, fed by about 15 mm of 0.2 mm track.
- STATUS.md calls this "further than Lattice draws them". It is far
  enough to do nothing at the frequencies those capacitors are for.
- My estimate of the drop in that track at the planned 0.52 A: about
  20 mV, over half the 33 mV between the regulator's lowest output
  (1.078 V) and the FPGA's lowest allowed (1.045 V).
- The cause is the choice of a ball-grid package on a board that may
  carry parts on one side only. Lattice lists the 12F and 25F in a
  144-pin package with leads (FPGA-DS-02012, page 100), and the design
  uses 6 % of the 45F.

### 2.6 What is not connected includes the safety lines

- The 128 unmade connections include INH_A/B and INL_A/B (the PWM
  lines), nFAULT, WDT_KICK, RUN_R, LOGIC_LOST_R, TRIP, TRIP_RESET,
  USB_ABSENT, POWER_HOLD, OV_HW, and pieces of VBUS, GND, 3.3 V and
  1.1 V.
- Each rebuild takes 3½ hours. That is too slow to fix placement by
  trial.

## 3. The checks

- **Many "by hand" lines repeat the script's own formula.** "By hand
  47 / (47 + 620 + 47) ... from the parts the same" proves the
  arithmetic, not the circuit. Fault 1.1 sat under a PASS.
- **A PASS line prints a negative resistance** (phase A's ground
  return: −0.10 mΩ, −0.09 W). Nothing fails on an impossible figure.
- **`make check` fails, and has since 2026-11-30.** `planted.py` cannot
  show 91 lines able to fail and takes about an hour.
- **The new blocks have sums and no simulation.** The project's own
  rule pairs the two. A short simulation of start-up would have found
  1.1.
- **The documents disagree with the board.** The channel README still
  describes the iCE40, 224 parts and a 164 × 65 mm board. STATUS.md's
  feature table still says the encoders and brake are not designed.
- **A week of work is not committed:** 90 changed or new files since
  the commit of 2026-11-28, the battery entry and all its footprints
  among them.

## 4. The direction

- **"One channel" is no longer a channel.** Features.md wants a module
  copied three or four times per board. The module now carries its own
  fuse, battery switch, power button, USB socket, five supplies and a
  motion sensor (features.md: "one per robot"). At 180 × 150 mm it
  cannot be tiled. The split between "per motor" and "per board" should
  be decided before any more layout.
- **Features were added faster than they were proven.** 239 parts went
  on in one day. The board has not passed its own checks since.
- **The isolation buys little as built.** The USB socket joins the
  battery's negative to the computer, and the channels share one
  battery.

## 5. What I would do first

1. Commit what exists.
2. Fix 1.1 to 1.4 in `circuit.py`; they are small.
3. Simulate start-up, the trip chain and the brake-resistor comparator.
4. Decide the channel/board split and the FPGA's package.
5. Choose a fabricator's stack-up and copper weight, then redo
   placement by current loop: capacitors at pins first.
6. Add mounting holes, test points and fiducials.
7. Extend `powerpaths.py` to the battery entry, and make impossible
   figures fail.
