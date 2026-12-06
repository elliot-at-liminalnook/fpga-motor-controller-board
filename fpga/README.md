# The FPGA on the channel: trial build, timing and supply

**Since 2026-11-29 the board's FPGA is a Lattice ECP5, the LFE5U-45F** (board/decisions.md, 33): the owner asked for more
logic. The trial design below was written for the iCE40UP5K and still builds for it in `trial/`; the board's own design,
`board/`, builds it for the ECP5 on the board's balls (yosys, nextpnr-ecp5, prjtrellis, all in Ubuntu's archive): 6 % of
its 43,848 LUTs, 115 to 120 MHz on four placements against the 36 MHz it runs at (board/check.py, 2026-11-29). The
iCE40's figures below are kept as the record of the trial.

Started 2026-11-28. These are steps 1 to 3 of
[the plan](../board/channel/fpga-plan.md). **This is a trial, not the
design.** Its job is to answer one question: is the small FPGA, the
Lattice iCE40UP5K, big enough and fast enough for one channel?

Claude writes the FPGA design (the owner's choice, 2026-11-28). It is
written in Verilog, with comments meant to be read.

## What to take away

- **It fits.** One channel's fast logic takes 49 % of the iCE40UP5K's
  logic cells. A "logic cell" is the FPGA's basic building block; this
  part has 5,280 of them.
- **It is not fast enough for a 48 MHz clock.** Built for 48 MHz it
  reached 41 to 47 MHz, depending on how the tool happened to place it.
  The trial therefore runs at 36 MHz, which it meets with at least 19 % in
  hand on four placements.
- **The safe stop works in simulation.** When the heartbeat stops, or the
  logic side loses power, the design ramps the current to zero and then
  turns the driver off, with under 1 A left in the motor.
- **Timing is easy.** New PWM values are ready about 4 µs after the
  currents are sampled. They are not needed for 25 µs.
- **One real problem turned up, and is fixed in the design:** reading the
  three currents one after another put them up to about 4 A apart at
  speed (a hand estimate). The owner chose to sample two phases at the
  same instant with the two converters. The board's schematic still has
  to follow.
- **The 3.3 V supply has plenty of room.** Lattice does not print the
  FPGA's running current and their calculator is closed source, so we
  wrote our own estimator: about 2 mA, with a ceiling of 23 mA.
- **The board's version exists** (`board/`, 2026-11-28): the same design
  on the channel board's pins, with CAN FD for commands. It takes 61 % of
  the chip and reaches 38 to 40 MHz, so it meets 36 MHz with less in
  hand than the trial. The motor simulation still uses the serial port;
  only the command block differs, and that is simulated by itself.
- **Nothing here has run on a real FPGA or a real motor.**

## What is here

| File | What it is |
|---|---|
| `trial/rtl/` | The trial design: PWM, the converter's serial link, the encoder, the current loop, the safety block, a serial port for commands |
| `trial/tb.v` | The test bench: the design drives a model of the motor, held still |
| `trial/check.py` | Runs the simulation and the build, and compares each result with a hand sum. 26 simulation checks, 3 build checks |
| `trial/planted.py` | Breaks the design in 22 small ways, one at a time, and confirms `check.py` fails each time |
| `trial/build.sh` | Builds the file an FPGA would load. Not needed for the checks |
| `looptime.py` | Step 2: the timing of one round, by hand, from the datasheets |
| `supply.py` | Step 3: the 3.3 V budget, by hand, from the datasheets |
| `can/` | The CAN FD controller trial, with its own README and checks |
| `board/channel_top.v` | The trial design with the channel board's own pins: clock from the board's 12 MHz oscillator, commands over CAN FD (`board/can_regs.v`) in place of the serial port |
| `board/pins.py`, `board/channel.pcf` | The pin file, written from the board's circuit (`board/channel/circuit.py`), never typed |
| `board/check.py`, `board/planted.py` | Pins against the board, the clock sum, commands over CAN in simulation, and a build on the board's pins; ten planted faults |
| `power/power.py` | Our own estimate of the FPGA's supply current, from simulation and published measurements |

To run them:

```bash
python3 fpga/trial/check.py
```

```bash
python3 fpga/board/check.py
```

```bash
python3 fpga/trial/planted.py
```

```bash
python3 fpga/looptime.py
```

```bash
python3 fpga/supply.py
```

```bash
python3 fpga/power/power.py
```

They are **not** part of `make check`: the owner decided on 2026-11-28
that seven minutes is too long for it. The tools are all from Ubuntu's archive: yosys 0.52,
nextpnr-ice40 0.9, IceStorm and Icarus Verilog 12.0, installed on
2026-11-28.

## Terms used below

- **PWM:** switching a MOSFET on and off quickly, so the motor sees an
  average voltage set by the share of time it is on (the "duty").
- **Current loop:** the logic that measures the motor current and adjusts
  the PWM to hold the current at its target. It runs once per PWM period,
  20,000 times a second.
- **d and q:** the motor's three currents rewritten as two steady numbers.
  q is the part that makes torque. d should be zero.
- **Clock:** the FPGA's beat. Every step of logic has to finish within one
  beat, so a faster clock needs shorter steps.
- **Placement:** where the tool puts each piece of logic on the chip. It
  starts from a random arrangement (a "seed"), so the speed differs a
  little from run to run.

## Step 1: the trial build

### What the design does each PWM period

1. At the top of the PWM counter, the two converters sample phases A and
   B at the same instant. Phase C is worked out as −(A + B). C is also
   read one frame later, only to check that the three add up to zero.
2. The safety block decides whether the bridge may run and what the
   current targets are.
3. The current loop works out three new PWM values. It uses one multiplier
   and one adder in turn, 66 steps in all, which takes 1.8 µs.
4. The new values are used from the next time the PWM counter is at zero.

### Results

| Question | Answer | Hand figure it was checked against |
|---|---|---|
| Logic cells | 2,608 of 5,280 (49 %) | Limit set at 80 %, to leave room |
| Other resources | 1 of 8 multipliers, 4 of 30 memory blocks, 24 pins | The package has 39 pins; the full list needs about 34 |
| Fastest clock | 42.9 to 46.4 MHz on four placements | Needs 39.6 MHz (36 MHz plus 10 %) |
| The arithmetic | Within 2.3 steps of 32,768 (12 mA) of the same sums in floating point, over 490 periods | Allowed: 6 steps |
| Steady current | 29.95 A measured by the FPGA, 29.95 A in the motor model | 30 A asked for |
| A and B of the same instant | Within 40 mA of the model's currents at the sampling instant | The converter's rounding, 44 mA |
| Voltage needed | 1.77 V | 30 A × 39 mΩ = 1.17 V, plus 0.60 V lost to dead time = 1.77 V |
| Time to 63 % of a step | 170 µs | 184 µs (the loop is set for 1 kHz) |
| Heartbeat stops | Ramp starts 40 periods later, takes 101 periods | 40, and 5957 / 60 = 100 plus 1 |
| Logic side loses power | Ramp starts in the same period | Within 1 period |
| At the end of a ramp | Driver turned off with 0.6 A in the motor | Under 1 A |
| 90 A asked for, limit 80 A | Off after the third reading over the limit; peak 87.2 A | Peak under 92 A |
| A sensor breaks (one converter reads zero at 30 A) | Off with the sensor fault set after 2 periods; peak 46 A | Within 4 periods, under 80 A |
| Both switches of a phase on together | Never, over 490 periods | Never |

"Dead time" is the short gap with both switches of a phase off, so they
can never be on together. The trial's is 444 ns.

### The 48 MHz finding

The clock sets how finely the PWM can be adjusted. At 36 MHz and 20 kHz
there are 900 steps, so one step is 50.4 V / 900 = 56 mV. This motor's
windings are only 39 mΩ each. Held still, 56 mV across two windings is
about 0.7 A. That is a hand estimate, not simulated. So the current can
only be set in steps of roughly that size, unless the logic spreads
fractions of a step over several periods ("dithering"), which costs
little logic. At 48 MHz the step would be 42 mV.

Getting from the first try (20 MHz) to 45 MHz took these changes, all
kept in the design and explained in its comments:

- a register after the multiplier, and adding and limiting done in
  separate clocks;
- one flip-flop per step, in place of a step counter;
- counters that start from zero;
- comparisons worked out a clock early.

## Step 2: timing (`looptime.py`)

| | Time after the sampling instant |
|---|---|
| Phases A and B sampled, together | 0 |
| Phase C sampled (cross-check only) | 1.28 µs |
| Last result in | 2.56 µs |
| New PWM values ready | 4.4 µs |
| New PWM values needed | 25 µs |

**What was found, and what was done.** One converter (ADS7038) reads one
current at a time. While it does, the motor's current keeps moving, by up
to about 1.7 A per microsecond at speed. Read in turn, B and C were about
2.2 and 4.4 A off from A.

The owner chose, on 2026-11-28, to **use both converters at once**: A on
one and B on the other, sharing a chip select so both sample at the same
instant, with C worked out from them. The trial design does this.

- **The cross-check.** C is still read, one frame later. If A + B + C is
  more than 5 A from zero for three periods, the design turns the bridge
  off and reports a sensor fault. The 5 A is a placeholder. With nothing
  wrong, the late reading alone accounts for up to 2.2 A at speed.
- **Not on the board yet.** One current has to move to the second
  converter on the schematic, and each converter needs its own data-out
  wire. That happens when the FPGA is drawn in (plan step 6).
- **Unverified:** how closely two separate chips sample on the same
  chip-select edge. It is not in the datasheet pages read.

Two smaller findings from the same sums:

- Every reading lags the real current by about 1.4 µs (the amplifier and
  the filter on its fast setting). Sampling 1.4 µs late removes it.
- The filter's slow setting (16 µs) is too slow for this loop.

The converter's timing figures are given at a 5 V supply. This board runs
it at 3.3 V. That is unverified.

## Step 3: the 3.3 V supply (`supply.py`, `power/power.py`)

On this board 3.3 V comes from a regulator inside the gate driver, which
the datasheet describes as a 350 mA part.

| Load | Current |
|---|---|
| Two converters, three amplifiers, two isolators, lights, pull-ups | 37.6 mA |
| The FPGA's core, running (our estimator's ceiling) | 23 mA |
| Allowed for the flash chip, oscillator and watchdog (assumed, none chosen) | 30 mA |
| Total | 91 mA |
| Limit used: 80 % of 350 mA | 280 mA |

The gate driver's heat does not change: each 100 mA of 3.3 V load adds
only 1.3 °C.

### The FPGA's own current: our estimator

The owner's direction (2026-11-28): no development board; do as much as
possible in simulation, and write our own tools where none exist.

**How it works:**

1. **Count.** The design is built into the FPGA's own cells and
   simulated. Every time a cell's output changes (a "toggle"), it is
   counted.
2. **Fit.** Someone has measured this exact chip (iCE40UP5K-SG48) running
   simple counters at known clock speeds:
   [tinyVision.ai's ice40_power](https://github.com/tinyvision-ai-inc/ice40_power),
   MIT licence. We rebuild those counters, count their toggles the same
   way, and work out what a toggle and a clock cost in microamps.
3. **Estimate** our own design from its counts.

**Results:**

| | Core supply current at 36 MHz |
|---|---|
| The clock alone, whatever the design | 1.66 mA |
| Estimate for the trial design | 1.7 to 2.2 mA |
| Ceiling: every cell as busy as the busiest logic they measured | 22.6 mA |

- **Almost all of it is the clock.** In an average clock only 0.9 % of the
  design's cell outputs change, because the current-loop sum runs for 66
  clocks out of every 1,800.
- **The estimate is a range** because the published counters cannot
  separate two costs: clocking a flip-flop and toggling a wire.
- **The budget uses the ceiling,** about ten times the estimate, because
  the estimator leaves things out: glitches, longer wires, the multiplier
  and memory blocks, the pins, and chip-to-chip spread.
- **It is not a measurement.** It rests on one person's published readings
  of one chip, which we have not repeated.
- **Checks:** 7, each with a planted fault (`power.py --plant NAME`, with
  NAME one of count, fit, clock, hand, bench, ceiling). The counting is
  first proved on a counter whose toggles can be worked out by hand: 8,191
  in 4,096 clocks.

## What the trial leaves out

Each of these will add logic. None has been sized.

- The gate driver's start-up sequence over SPI, and re-writing its
  settings after every stop.
- The other inputs of the two converters (phase voltages, temperatures,
  bus voltage, force sensor), read between the current samples.
- The second encoder, and whichever encoder type is chosen.
- Speed and position loops, if they run in the FPGA.
- The brake resistor, and keeping the bus under 75 V during a stop.
- The 60 A time limit.
- The link between the CAN FD controller and the motor logic. The
  controller itself is written and sized separately in [can/](can/README.md):
  15 % of the chip, 64 % together with this trial. The trial's serial
  port still stands in for it here.
- An error check on the command link. The trial's has none.
- Loading from its own flash chip.
- A turning motor. The test bench holds the rotor still.

Placeholders in the trial, to be replaced by real choices: the
converter's serial protocol, the encoder type and counts, the command
protocol, and every safety number (heartbeat timeout, ramp rate, current
limit).

## Looking again at decision 6: iCE40UP5K or ECP5?

**Recommendation: stay with the iCE40UP5K for now.**

- **For:** the fast logic takes half of it, the timing has four
  times the room it needs, and its tools are the most mature open ones.
- **Against:** 48 MHz is out of reach without more work, pins are tight
  (about 34 of 39), and the list above is not yet sized.
- **CAN FD, the largest unknown, is now sized:** 15 % more, 64 % in all.
- **What would change the answer:** the trial with the driver's SPI and a
  CAN controller added passing 80 % of the cells; or a need for finer PWM
  than dithering can give.

## Decisions for the owner

1. **Answered 2026-11-28: two converters at once.** See step 2.
2. **The clock:** 36 MHz with dithering (recommended), or more work
   towards 48 MHz.
3. **Answered 2026-11-28: no development board.** As much as possible
   is done in simulation, with our own tools where none exist.
4. **Answered 2026-11-28: the FPGA checks stay out of `make check`.**
   They take about seven minutes, which the owner judged too long. Run
   them by hand with the commands above.

## What this does not cover

- Anything measured. Every figure is simulated or worked out by hand.
- The motor turning, the converter at 3.3 V, and the FPGA's pin timing
  against the converter.
- Faults planted for the size, speed and sine-table checks, and for the
  two "highest current" lines.
- The other pages found while looking for power data were not used: a
  TU Wien paper and thesis on an open iCE40 power estimator, which give
  no coefficients on the pages read.
- The Lattice datasheet (FPGA-DS-02008 v2.4, sha256 starting
  `2ef891342e6bc31e`) is not in `board/datasheet-log.md` yet. It goes in
  when the FPGA goes on the schematic.
