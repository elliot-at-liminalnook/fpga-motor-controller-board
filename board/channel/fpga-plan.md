# Plan: an FPGA on the battery side of each channel

Started 2026-11-28. **This is the plan as it was written before the
work.** Since then the block has been drawn, placed and routed: what was
actually chosen is in decisions.md, 31, and where it stands is in
STATUS.md. Where the two differ, those are right and this is history.

The owner chose this on 2026-11-28 (decisions.md, entry 30). Each channel
gets its own FPGA on the battery side of the isolation barrier, for two
reasons:

- **Fast control loops.** The current loop never has to cross the barrier.
- **A safe stop if the logic side is disconnected.** The channel can stop
  its motor by itself.

The background study, with its sources, is
[docs/research/fpga-on-the-channel.md](../../docs/research/fpga-on-the-channel.md).
Figures below that carry a page number come from it.

## What to take away

- **What the FPGA does.** It runs everything that has to be fast: the
  switch timing (PWM), reading the currents, the current loop, the
  protection, and the brake resistor. The Raspberry Pi or ESP32 sends only
  slow, high-level commands.
- **"Logic disconnected" covers several different events.** A cable can be
  pulled, a Pi can crash, a microcontroller can hang, or the FPGA itself can
  go wrong. Each one has to be noticed by something that is still working.
  Section 3 lists them.
- **Three layers of safety, each a backstop for the one above:**
  1. the FPGA stops the motor gently;
  2. a simple hardware timer turns the driver off if the gentle stop has
     not finished in time;
  3. the driver's own protection, and the resistors that hold every input
     off.
- **There is one real conflict, and it is the owner's call** (decision 1
  below). Today, losing the logic side turns every MOSFET off at once, in
  hardware. That is certain, but the motor goes limp. A gentle stop is
  kinder to the robot, but it relies on the FPGA working. The plan
  proposes both: the gentle stop first, and the hardware stop after a
  fixed delay.
- **The first step needs no hardware.** It is a trial build of a current
  loop for the iCE40UP5K, using the open tools already in Ubuntu. It shows
  whether the small FPGA is big enough.

## 1. What changes on the board

```
 Today                                         This plan
 ┌──────────── battery side ─────────────┐    ┌──────────── battery side ─────────────┐
 │ MOSFETs, gate driver, amplifiers,     │    │ the same, plus:                       │
 │ converters                            │    │   FPGA (iCE40UP5K), 1.2 V regulator,  │
 │                                       │    │   oscillator, an enable gate,         │
 │                                       │    │   a hardware watchdog                 │
 └─────────┬─────────────────────────────┘    └─────────┬─────────────────────────────┘
           │ 3 isolators, 16 fast signals               │ 1 isolator, about 6 to 8 slow signals
 ┌─────────┴───────── logic side ────────┐    ┌─────────┴───────── USB island ────────┐
 │ 20-pin header to a plug-in FPGA board │    │ RP2040 microcontroller, USB-C,        │
 └───────────────────────────────────────┘    │ powered by the Pi's USB               │
                                              └───────────────────────────────────────┘
```

**Changed on 2026-11-28:** the owner chose CAN only. The box at the bottom
right becomes a CAN bus connection, in and out, with no USB-C and no
RP2040. Where this plan says "RP2040", "USB" or "the Pi's USB" below, read
"whatever is on the CAN bus". Section 5a, row 3, lists what that leaves
open.

**Two new terms:**

- **Watchdog:** a timer that must be "kicked" regularly. If the kicks stop,
  it acts. Here it would turn the driver off.
- **Heartbeat:** the regular message, or pin change, that does the kicking.

## 2. Goal 1: fast control loops

**What runs in the FPGA:**

- PWM for the three phases;
- reading the two converters and the gate driver over SPI;
- the current loop and the angle maths (Clarke and Park transforms, sine
  table, two PI controllers, space-vector modulation);
- reading the two encoders;
- the current and time limits of firmware-notes.md section 4;
- the brake resistor;
- the start-up sequence of firmware-notes.md section 3.

**What comes over USB:** targets and settings (torque, speed or position),
and in the other direction, measurements and faults. USB delivers data in
frames of about 1 ms. That figure comes from memory, not from the USB
specification, which has not been read. So the fast work never waits on
USB.

**What is not known yet, and is worked out in step 2:**

- how long a current reading takes to reach the FPGA, from the moment it
  is sampled;
- how long the maths takes;
- whether the PWM update lands inside the 50 µs period at 20 kHz.

Decision 4 accepted converters that sample one input after another as a
compromise. That decision was made when SPI was limited by the isolators.
With SPI now direct, the compromise should be looked at again.

## 3. Goal 2: a safe stop when the logic side is lost

### Two ways the FPGA can notice

- **Instantly, when the USB island loses power.** One isolator channel
  carries a "logic present" line. An isolator of the "F" type sets its
  output LOW when its input side has no power (ISO table 7-2, page 29, as
  `failsafe.py` already uses). So an unplugged cable reads LOW at once, with
  no timeout.
- **By silence, when something has crashed but still has power.** The Pi
  sends a heartbeat, the RP2040 passes it on, and the FPGA watches for it.
  If it stops for longer than a set time, the FPGA treats the link as lost.
  The heartbeat has to start at the Pi. If the RP2040 made it up, a crashed
  Pi would go unnoticed.

### The three layers

| Layer | What it is | What it does | What it needs to be working |
|---|---|---|---|
| 1. The FPGA | Logic in the FPGA | Brings the current down along a ramp, brakes the motor if the owner wants that (decision 1), runs the brake resistor so the bus stays under 75 V, engages the holding brake, then drops ENABLE | The FPGA and its clock |
| 2. Delayed hardware stop | A timer outside the FPGA | If the logic-present line has been LOW, or the FPGA has stopped kicking the watchdog, for longer than a fixed time, it forces ENABLE low whatever the FPGA does | The timer's own few parts |
| 3. What the parts do by themselves | Resistors and the driver's own circuits | Every switch input is held LOW while the FPGA is loading or missing. The driver trips on a short circuit | Nothing but the parts |

ENABLE low puts the driver to sleep with every MOSFET off (DRV page 53, in
the datasheet log). The motor then coasts. It is not braked. Two cautions
from firmware-notes.md section 6:

- the driver takes up to 1 ms to switch off after ENABLE falls;
- a low pulse of only 8 to 40 µs clears faults instead of stopping.

So layer 2 must hold ENABLE low firmly, not pulse it.

### Every event, and what catches it

| Event | Noticed by | Layer that acts |
|---|---|---|
| USB cable pulled, or the Pi switched off | The logic-present line, at once | 1, then 2 after the delay |
| The Pi crashes, the cable is still in | The heartbeat stops | 1 |
| The RP2040 hangs | The heartbeat stops | 1 |
| The FPGA's design hangs, or its clock stops | The watchdog stops being kicked | 2 |
| The FPGA resets or reloads while running | Its pins are pulled high inside the chip while it loads (CFG-TN p.9) | 3: the stronger pull-downs, and the enable gate held off until the FPGA reports it has loaded |
| The FPGA never loads (no logic side at power-up) | It is still waiting for its design | 3: the same, for as long as it waits |
| The battery side loses power | Everything on it stops | 3: the driver has no supply. A matching line in the other direction, also through an "F" channel, tells the RP2040 |
| The stop line is pulled (row T) | — | Straight to the enable gate, not through the FPGA (study section 3) |
| Short circuit | The driver | 3: the trip of lesson 08, 0.5 V for 4 µs (0.4 V until 2026-11-30) |

### The pull-down figure

An iCE40 pin can source up to 128 µA while the chip loads (UP-DS p.32). The
gate driver reads a pin as low only below 0.8 V (DRV p.12).

| Pull-down | Worst-case voltage | Result |
|---|---|---|
| Today's 10 kΩ | 128 µA × 10 kΩ = 1.28 V | Above 0.8 V: not safe |
| 4.7 kΩ | 128 µA × 4.7 kΩ = 0.60 V | Under 0.8 V: safe, 0.2 V in hand |

The driver's own 100 kΩ to ground inside the chip (DRV p.12, in the datasheet log) helps a
little. It is left out of this figure, which is the cautious way.
`failsafe.py` will check this.

## 4. The steps, in order, with the check for each

Each step ends with a check that can fail, as the project rules ask.

| # | Step | Check that can fail | Permission needed |
|---|---|---|---|
| 1 | **Trial build.** A first current loop in Verilog for the iCE40UP5K: PWM, SPI, the angle maths, two PI loops, the link watchdog. Built with yosys and nextpnr-ice40 (both in Ubuntu). It reports logic cells, multipliers and the fastest clock. Kept in the scratch folder until it is worth keeping | Fails if it uses more than 80 % of the cells (a design decision, so it stays roomy), or if it misses the target clock | None: exploratory |
| 2 | **Loop timing by hand.** Read the ADS7038's conversion and SPI timing and the INA240's settling. Add up the time from sampling to the next PWM edge | `looptime.py`: fails if that time exceeds the budget, or if the hand sum and the trial build disagree | None |
| 3 | **Power budget.** Add up the 3.3 V load: the FPGA, the converters, the isolator, the oscillator, the watchdog. Put the total into `gatedrive.py`, which assumes 100 mA today | `gatedrive.py` fails if the driver passes 130 °C, or if its regulator passes 350 mA (DRV p.3) | The FPGA's running current is **not given** in the datasheet. Lattice's calculator is closed source, so it cannot be used. Fallbacks: the datasheet's figures with no clock running, or a measurement on a development board (a purchase, the owner's call) |
| 4 | **Safety on paper.** Choose the watchdog and enable-gate parts from their datasheets. Write layers 2 and 3 into `circuit.py` | `failsafe.py` gains three new states: FPGA loading, FPGA hung, logic side dead with the FPGA alive. Each gets a fault planted in `planted.py` | None |
| 5 | **Proofs on the FPGA design.** Properties proved for every input, not just tested: the two switches of a phase are never on together; within a set time of the link going quiet, every switch is off; after reset, every output is off | Yosys's own `sat` command (in Ubuntu) can prove small properties. SymbiYosys, the usual tool, is open source (ISC) but **not in Ubuntu's archive**, so it needs the owner's permission. Simulation with iverilog or Verilator (both in Ubuntu) against a Python motor model, compared with lesson 06's figures | SymbiYosys only |
| 6 | **Schematic.** The FPGA, its supplies and power-up order (UP-DS p.30), the oscillator, a footprint left for a flash chip, the pull-downs, the enable gate, the watchdog, one isolator, the USB island. The 20-pin header and two isolators come out | ERC; a datasheet-log entry for every pin; `failsafe.py` | None |
| 7 | **Layout,** partly in the free strip along the bottom edge (about 60 × 13 mm, not measured) | DRC, `--schematic-parity`, `check.py` | None |
| 8 | **Bring-up,** before a board exists: the FPGA design on a development board, driving nothing powerful | Simulated and measured timings agree | Buying a board is the owner's call |

Steps 1, 2 and 3 can run in any order. They settle decision 6 below.

## 5. Decisions for the owner

1. **What a "safe stop" is, when the logic side is lost.**
   - **(a) Coast:** everything off at once, in hardware. This is what the
     board does today. It is the most certain, but a joint goes limp and
     falls, unless a holding brake (row Y) catches it.
   - **(b) Ramp down:** the FPGA brings the current to zero, then turns off.
   - **(c) Brake:** the FPGA shorts the windings through the low MOSFETs.
     This needs the driver awake. The energy goes into the windings and the
     brake resistor.

   **Recommendation:** (b), or (c) for a wheel that is turning, with (a) as
   the backstop after a fixed delay, and the holding brakes engaged. The
   delay, and how long the heartbeat may be quiet, should come from how
   long the Pi can normally go silent. Nobody has measured that yet.
   Related: questions.md, question 8.
2. **May the channel start without the logic side?**
   - If the RP2040 loads the FPGA at every power-up (study choice 1), the
     channel cannot start alone. A safe stop does not need it to: once
     loaded, the FPGA keeps its design while it has power.
   - If it should start alone, it needs its own flash chip (study choice 2).

   **Recommendation:** the RP2040 loads it, with a footprint left for the
   flash chip.
3. **USB is back, which reverses two earlier answers.** On 2026-11-25 the
   owner said "no USB" (features.md, MkVI 10 and row X), and that commands
   reach the board over CAN (row S). This plan puts USB-C on every channel.
   Please confirm, and say what happens to:
   - **the plug-in Tang 25K (row R).** Each channel's FPGA is now the
     "small logic chip" of decision 26, so a central FPGA may no longer be
     needed;
   - **CAN.** Does it stay, alongside USB or instead of it? With the FPGA on
     the battery side, a CAN chip would sit there too, unless it is
     isolated. See questions.md, small item 15.
4. **A hardware watchdog outside the FPGA (layer 2):** yes or no. It costs
   a few parts per channel. **Recommendation:** yes. Without it, an FPGA
   that hangs with a switch on is caught only by the short-circuit trip.
5. **Who writes the FPGA design?** FPGA work is your hobby. You could write
   it, Claude could write it with tests that can fail, or the two of you
   could split it. For example, Claude writes the trial build and its
   checks, and you write the real design.
6. **iCE40UP5K or ECP5-25:** settled by steps 1 to 3.

## 5a. The owner's answers, 2026-11-28

| # | Decision | Answer |
|---|---|---|
| 1 | What a safe stop is | **Ramp down.** The hardware stop after a delay stays as the backstop (the plan's proposal; the owner did not object) |
| 2 | May the channel start without the logic side? | **Yes,** "that might be good for testing". So the FPGA gets its own flash chip (study choice 2). Section 3's row "the FPGA never loads" now covers a blank or damaged flash, not a missing logic side |
| 3 | USB, CAN and the Tang 25K | **CAN only** (2026-11-28). No USB-C and no RP2040 on the channel; "no USB" of 2026-11-25 stands. **The FPGA speaks CAN itself, and CAN FD if it fits, else classic CAN** (2026-11-28). A trial CAN FD controller fits: 15 % of the chip, 64 % with the motor logic ([fpga/can](../../fpga/can/README.md)); its frame format matches 270 frames recorded from a commercial CAN interface. 11-bit identifiers and CAN FD frames only for now (the owner, 2026-11-28). Still open: how the FPGA's flash is updated without the RP2040; whether the Tang 25K is still wanted |
| 4 | A hardware watchdog outside the FPGA | **Yes** (2026-11-28). No part is chosen yet: that is step 4 |
| 5 | Who writes the FPGA design | **Claude,** with tests that can fail. The owner follows along |
| 6 | iCE40UP5K or ECP5-25 | Carry out steps 1 to 3, then look again |
| 7 | A development board (steps 3 and 8) | **No** (2026-11-28). As much as possible is done in simulation, with our own tools where none exist. Step 8 becomes more simulation, not a bought board |
| 9 | How the three currents are read | **Two converters at once** (2026-11-28): A and B sampled at the same instant, C worked out, and read a frame later as a cross-check. In the trial design; on the schematic at step 6 (decisions.md, 4) |
| 8 | The FPGA checks in `make check` | **No** (2026-11-28): about seven minutes is too long. They are run by hand |

## 5b. Steps 1 to 3 carried out, 2026-11-28

The work and its checks are in [fpga/](../../fpga/README.md). In short:

| Step | Result |
|---|---|
| 1. Trial build | Fits: 49 % of the iCE40UP5K's logic cells. Runs at 36 MHz with 19 % in hand; 48 MHz was tried and not met (41 to 47 MHz). The safe stop works in simulation: 29 checks against hand sums, and 22 planted faults caught. Five checks have no planted fault of their own (size, speed, the sine table, and two peak-current lines) |
| 2. Loop timing | New PWM values are ready 4.4 us after sampling and needed after 25 us. **Finding:** reading the three currents one after another put them up to about 4 A apart at speed (hand estimate). The owner chose two converters sampling at once; the trial design does that, the schematic does not yet |
| 3. Supply | 91 mA in all against 280 mA; the gate driver's heat does not change. The FPGA's running current is not in its datasheet, so it comes from our own estimator (`fpga/power/power.py`): about 2 mA, ceiling 23 mA. Not a measurement |

**Decision 6, looked at again:** stay with the iCE40UP5K for now. What would change that: the logic left out of
the trial (a CAN controller above all) taking it past 80 % of the cells. New decisions for the owner are at the
end of the README.

Two things in this plan turned out different:

- Step 1's check said "fails if it misses the target clock". The target was moved from 48 to 36 MHz, and that is
  said here and in the README, not hidden.
- Step 5 named SymbiYosys for proofs. Nothing has been proved yet: the safety properties are tested in
  simulation only.

## What this plan does not cover

- **Timing:** the USB specification, the exact timing of every part, and
  whether the current loop fits. Steps 1 and 2 cover those.
- **The FPGA's running current** (step 3).
- **Safety standards:** none was read, and none is claimed.
- **Motor coasting at speed.** How the motor's own voltage behaves while
  it coasts at high speed after a stop. Back-EMF is the voltage a spinning
  motor generates. If something drives the motor faster than the battery
  voltage allows, its back-EMF can rise above the bus and push current
  back into the bus through the MOSFETs' built-in diodes. That has not been
  worked out.
- **Price and stock** of any new part.
