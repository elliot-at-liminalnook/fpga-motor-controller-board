# The two-channel FPGA design, and how it is built for the module

**December 12 update.** See [Rev A status](../../board/STATUS.md#checks-2026-12-12) and [driver configuration](DRV8353.md). The December 10 figures below are historical. Use the exact revision in the owner review package for current evidence.

## December 12 integration build

The 25K candidate uses the full two-channel design, including the revised
4,800-period burst window. `build.py` keeps seed 1 and sets the nextpnr
HeAP spread factor `--placer-heap-beta 0.76`. Default-density trials could
fail during placement with ample apparent space. Neither LUT count nor a
successful earlier image establishes fit. In the 05933f6 integration trial nextpnr
reported 16,866 LUT4, 4,272 ALU, 7,037 DFF, four RAM and five multiplier
blocks. The packed counts include overlapping resources. Use the final
archive log for the actual test revision and clocks.

- `cmp.v` maps signed and unsigned comparisons to bitwise logic. Both
  operands may vary. `tests/test_const_order.py` checks 5,904 expressions
  by SAT against Yosys comparison cells including asymmetric widths.
- `rtl/motion.v` computes P minus D before reducing the result. The prior
  integral starts at zero and is clamped to ±32,767. Outside the new 17-bit
  range no possible integral can bring a speed demand back inside that
  bound. `tests/test_motion_width.py` checks the update against a wider
  reference. Run the sequential motion tests too.
- `tests/test_deadtime_width.py` checks both synthesis and simulation
  reject settings outside 0–255. `tests/test_bus_handoff.py` checks shared
  selects. Neither measures pin delays or external switching time.
- The 36 MHz and 50 MHz constraints apply to internal paths. Check the
  separately reported multiplier paths, dedicated input warnings, PLL
  assumptions and board I/O timing before relying on the build.

## December 10 baseline

Started 2026-12-10. The FPGA is the Gowin GW5A-LV25MG121N on Sipeed's Tang Primer 25K module, which plugs into the
two-channel board (`board/dual`).

## What to take away

- **The design places, routes and meets its timing on the part, with the open tools, and a file to load is written**
  (`build.py`, 2026-12-10). It uses 18,028 of the part's 23,040 logic cells (78 %) and can run at 65.7 MHz where
  36 MHz is needed. Placing means choosing which cell of the chip each piece of logic sits in; routing means choosing
  the wires between them; timing means adding up the delays to see how fast the clock may run.
- **It only fits because the five multipliers are now in the part's own multiplier blocks** (`rtl/mul_dsp.v`). Built
  from ordinary logic they brought the design to 94 % and nextpnr could not place it.
- **There is little room left.** A trial with 1,300 places more did not place. See "How full it can get".
- **Nothing has been loaded into a module.** The file exists; whether the part does what the tools say is not known.
  In particular nobody has seen the multiplier block multiply. `mul_dsp.v` checks itself on the part at every start.

## The files

| File | What it is |
|---|---|
| `rtl/dual_top.v` and the files it uses | the design: two channels, one CAN connection, one watchdog line. It takes a 36 MHz clock |
| `rtl/tang25k_top.v` | the top for the module: the 50 MHz clock in, a PLL making 36 MHz, the outputs held off until the PLL has locked. The PLL's sums and what each pin does from power-up are in its comments |
| `make_cst.py` | writes `tang25k.cst` (which ball each signal is on, and each pin's settings) from `board/dual/circuit.py`, and `tang25k.sdc` (the two clocks) |
| `test_cst.py` | checks all of the above; part of `make check`; about 20 seconds |
| `rtl/mul_dsp.v` | one multiplier in one of the part's multiplier blocks, with a check of itself at start-up. Used five times |
| `build.py` | **the real test that it fits**: yosys, nextpnr, timing, pins, gowin_pack, and the file read back. Part of `make check`; about five minutes |
| `pin_check.py` | `build.py` part 4: every placed pin against `board/dual/circuit.py` and the .cst; `tests/test_build_pins.py` plants faults in it |
| `POWERUP.md` | from power-on to the first PWM pulse on the real module: each interval, its source, and whether a gate can be driven |
| `pnr_facts.py` | what `build.py` needs from apicula's tables: which ball is where, wire delays, the PLL's filter |
| `test_mul_dsp.py` | the multiplier's self-check: a wrong product planted, and the channel seen to refuse to run |
| `fit.py` | a quick count of `dual_top.v` alone, in seconds, against what nextpnr was seen to place |
| `test_motion.py` | `motion.v`'s speed mode against answers worked by hand |

A PLL (phase-locked loop) is the FPGA's own clock multiplier: it steers an oscillator inside the chip until that
oscillator, divided down, keeps step with the clock coming in. "Locked" means it is keeping step.

## The PLL

50 MHz in, divided by 1, is 50 MHz at the PLL's comparing stage (allowed: 19 to 87.5). The oscillator inside runs at
50 × 1 × 18 = 900 MHz (allowed: 700 to 1400). 900 / 25 = 36 MHz out, exactly. The formulas are Gowin's (UG306 p71) and
the limits are the data sheet's (DS1103 table 3-37); `test_cst.py` part 4 does the sums again from the synthesised
netlist and searches every other choice of dividers.

**The loop-filter settings** (ICP_SEL, LPF_RES, LPF_CAP). Gowin's guide gives no table for them; it says Gowin's own
software works them out. That software is not open source. The Verilog leaves them at the documented defaults ("X").
Read from apicula's source on 2026-12-10: gowin_pack does not look at those parameters. It works out its own from
the two frequencies (50 MHz and 900 MHz) and writes ICP_SEL 130, the fifth of its resistors, LPF_CAP "0", KVCO 2
(gowin_pack.py, the GW5A PLLA part). `build.py` part 6 reads ICP_SEL, the resistor (since 2026-12-10), KVCO and
FLDCOUNT back out of the packed file and fails if any differs from what gowin_pack's own formula gives. **LPF_CAP is
not checked:** gowin_unpack does not show it (probably because its code leaves the fuses at their default; not
looked into). **Not verified: that Gowin's software would choose the same, or that the PLL locks with them.**

Also found: nextpnr brings the 50 MHz from its ball to the PLL over the chip's ordinary clock network. apicula's
table of direct pin-to-PLL wires has no entry for ball E2. What that costs in jitter is not known.

## The hold

`tang25k_top.v` counts the PLL as locked when its LOCK output has been high without a break for 10.49 ms (Gowin asks for
at least 2 ms). Until then, and again the moment LOCK falls, it holds the 17 lines the board pulls down low (bridges
off), the converters' clock and data lines low, and leaves the chip selects and CAN_TX undriven, where the board's
own resistors and the isolator give them their harmless level. This is done between `dual_top.v` and the pins.

If LOCK has not been believed for 2^20 clocks of 50 MHz (21 ms), the PLL's RESET is pulsed for 320 ns and the wait
starts again (since 2026-12-10; Gowin asks for a reset after an unsteady input clock, UG306 p74). `tests/test_pll_reset.py`.

`dual_top.v` has a `hold` input for this (when built with `DUAL_TOP_HOLD` defined, as `build.py` and `test_cst.py`
do): while it is high the design's own start-up counter stays at zero, so the logic starts clean once the PLL has
locked.

## The multipliers (`rtl/mul_dsp.v`)

The design multiplies in five places: once in each channel's `channel_core.v`, once in each `foc_core2.v`, once in
`identify.v`. Each is one `mul_dsp`: 27 bits × 18 bits, signed, answer two clocks after the numbers go in.

- **In simulation** it is plain Verilog (`a * b`).
- **For the part** (`MUL_DSP_GOWIN` defined) it is Gowin's MULTALU27X18, one multiplier block, set to do A × B and
  nothing else, with every register inside it switched off. The two clocks of delay are ordinary flip-flops directly
  before and after the block. Every setting is written out and cited to Gowin's guide (UG305) in the file and in
  `board/datasheet-log.md`.
- **These two cannot be proven to be the same.** There is no open simulation model of Gowin's block, and its mapping
  in apicula has fuses its own authors mark as unknown. So each `mul_dsp` checks itself on the part: after every
  reset it works out eight products whose answers are constants in the file (1 × 1, −1 × 1, the largest and smallest
  numbers in all four sign pairings, and two alternating bit patterns) before it lets anything else use it. One
  wrong answer sets `bad`, which stays set. A channel whose multipliers are not all checked and good never asks to
  run, so its bridge stays off, and shows it in **status bit 10**. `identify.v`'s multiplier is shared, so if it is
  bad neither channel runs.
- `test_mul_dsp.py` plants four kinds of wrong multiplier (one bit flipped, unsigned, a clock late, the last answer
  added in) in each of the five places and sees the refusal each time.
- **What the self-check does not cover:** eight products are not all products. A fault that shows only on other
  numbers, or only when warm, or a product that arrives too late only sometimes, would pass it.

## How it is built

    python3 fpga/dual/build.py            # about five minutes; the result is in fpga/dual/build/
    python3 fpga/dual/build.py --seed 2   # another placement, to see how much the result moves; goes to build/seed_2/

The tools: yosys 0.66, nextpnr-himbaechel 0.11.1 and apicula 0.36, the last two built under `~/.local/opt/fpga-tools`
(the owner's permission, 2026-12-10). If they are missing `build.py` says "NOT RUN" and exits 2, and `make check`
reports that as a failure: not run is not a pass.

### 1. Synthesis: yosys

`build.py` writes `build/top.ys` and runs it (the options are from `yosys -h synth_gowin`):

    read_verilog -sv -DDUAL_TOP_HOLD -DMUL_DSP_GOWIN rtl/tang25k_top.v rtl/dual_top.v ... rtl/mul_dsp.v ../trial/rtl/pwm3.v ../trial/rtl/quad_enc.v ../trial/rtl/safety.v ../can/can_fd.v
    synth_gowin -top tang25k_top -family gw5a -noflatten -noiopads -nolutram -run begin:map_ffs
    iopadmap -bits -inpad IBUF O:I -outpad OBUF I:O -toutpad TBUF ~OEN:I:O -tinoutpad IOBUF ~OEN:O:I:IO tang25k_top
    synth_gowin -top tang25k_top -family gw5a -noflatten -noiopads -nolutram -run map_ffs:map_luts
    abc -lut 4 -dress
    synth_gowin -top tang25k_top -family gw5a -noflatten -noiopads -nolutram -run map_cells:vout
    flatten
    clean -purge
    write_json tang25k.json

Why not the one line `synth_gowin -top tang25k_top -family gw5a -noflatten -json tang25k.json`: found here on
2026-12-10, with `-noflatten` yosys puts a pin buffer on the ports of **every** module, not only the top (2,240 input
buffers where the design has 16 pins in). That netlist counts correctly, which is all `fit.py` uses it for, but it is
not one that can be placed. So the buffers are asked for by hand, for the top only, with synth_gowin's own `iopadmap`
line, and the netlist is made flat at the end. Without `-noflatten` at all the design is about 2,400 places larger.
`abc -lut 4 -dress` stands in for synth_gowin's own `abc9` step.

### 2. Place and route: nextpnr

    nextpnr-himbaechel --json tang25k.json --write tang25k_pnr.json --device GW5A-LV25MG121NC1/I0 --vopt family=GW5A-25A --vopt cst=tang25k.cst --sdc tang25k.sdc --seed 1 --report timing.json --log nextpnr.log

The result on 2026-12-10, seed 1 (the seed is the starting point of nextpnr's search; another seed gives another,
equally valid, placement):

| | used | of | |
|---|---|---|---|
| logic cells (LUT4, nextpnr's count) | 18,028 | 23,040 | 78 % |
| of which adder cells (ALU) | 7,154 | 17,280 | 41 % |
| flip-flops | 6,903 | 23,040 | 30 % |
| block RAMs | 6 | 56 | |
| multiplier blocks | 5 | 28 | |
| PLLs | 1 | 6 | |

Seeds 2 and 3 were built once, by hand (`build.py --seed 2`); `make check` builds seed 1 only and does not rerun
this table. The exact figures in it, and in the table above, are what was seen; `build.py` fails only on the margin.

| seed | 36 MHz clock can run at | slowest path | 50 MHz clock can run at |
|---|---|---|---|
| 1 (the one that counts) | 65.7 MHz | 15.2 ns of 27.8 ns | 372.9 MHz |
| 2 | 68.7 MHz | 14.6 ns | 404.9 MHz |
| 3 | 71.3 MHz | 14.0 ns | 320.0 MHz |

So three placements spread over about 8 %, and the worst has 82 % more speed than is needed. `build.py` asks for
at least 10 % (no reference: a design decision).

**The slowest path** is the same in all three: from the current-limit register (`regs.i_max`) to the paced torque
current (`core.iq_paced`) in `channel_core.v`, through some 40 to 44 logic cells one after another, mostly a chain of
adders and comparators. On seed 1: 8.6 ns in the cells and 6.6 ns in the wires between.

**The multiplier blocks are not in those figures.** nextpnr 0.11.1 has no delay figures for them and leaves every
path into or out of one untimed, without a warning. So `build.py` checks in the placed netlist that every input of
each block comes straight from a flip-flop and every output goes to one flip-flop, and adds the path up itself:
flip-flop 0.38 ns, routed wires in, the block, routed wires out, set-up 0.06 ns. For the block it takes 3.78 ns,
the largest figure apicula's table has for any multiplier. The worst of the five on seed 1 is 8.17 ns of 27.78 ns;
put the other way, the block could take 23 ns before the path failed. Its wire sums are first tried against
nextpnr's own on the 48 routed pieces of nextpnr's critical paths, and must match to 1 ps (they do, exactly).

**Three warnings**, the same each time: nextpnr could not use the short dedicated wire from a pin's input buffer to
a flip-flop for one encoder input and the two converters' data lines, and used ordinary wires. They are routed
and timed like any other net.

**Two things the first builds found, both fixed:**
- With `create_clock ... [get_ports {clk50}]` in the `.sdc`, nextpnr put the 50 MHz on the wire before the pin's
  buffer and timed the real clock at its default 12 MHz. `make_cst.py` now names the net after the buffer.
  `build.py` fails unless each clock was held to the frequency it needs.
- The pins: `build.py` looks up where each pin buffer was placed in apicula's own table of the package's 82 balls,
  and since 2026-12-10 (pin_check.py) compares it with the ball `board/dual/circuit.py` gives as well as the one
  `tang25k.cst` gives, and checks each was held there by the .cst. Until then it compared only counts (the
  2026-12-10 audit, finding 30). Every pin LVCMOS33, the inputs with the pull-up.

### How full it can get

By yosys's count (LUT4 + ALU, what `fit.py` prints) the design is 17,436 places with the module's top. nextpnr's
18,028 is larger because it adds cells of its own. Seen on 2026-12-10, seed 1, ONCE: no script rebuilds the two
trials below, so `fit.py`'s limit of 18,000 rests on observations nobody can rerun with `make check`:

| yosys's count | what happened |
|---|---|
| 17,436 | placed and routed (the design as it is) |
| 18,759 | "Unable to find legal placement" (a trial, one multiplier built from logic) |
| 21,200 | the same (all five built from logic) |

So nextpnr's limit for this design is somewhere between 76 % and 81 % of the part, well under 100 %. Why it stops
there has not been looked into. `fit.py` fails above 18,000, a line drawn between the two; `build.py` decides.
**A new feature of more than a few hundred places may not fit without making room.**

### 3. The file to load: apicula's gowin_pack

    gowin_pack -d GW5A-25A -o tang25k.fs tang25k_pnr.json

Writes `build/tang25k.fs` (6,269,796 bytes on 2026-12-10; `build.py` only asks for more than 100 kB). `build.py`
then reads it back with apicula's `gowin_unpack` and checks the PLL in it: dividers 1, 1, 18 and 25, no fraction,
the loop-filter figures above except LPF_CAP, and (in the placed netlist) that the PLL's RESET input is driven by
a flip-flop, not tied off. `gowin_unpack` does not show the multiplier blocks, so their settings are checked in
the placed netlist only, not in the file.

### 4. Loading. NOT DONE, and no tool has been chosen

See the [offline configuration audit and candidate review](LOADING.md). Programming remains on hold.

The board brings the module's four programming pins to a header (`board/dual/circuit.py`, JTAG_PINS). A loader would
have to be open source and is not in this project yet.

## What has been checked, and what has not

Checked, by `test_cst.py` (rerun with `make check`):

- the constraint files are the ones `board/dual/circuit.py` gives; the ports are circuit.py's table, less any port
  `make_cst.PENDING` names as on the board and not yet in the RTL (today: `sys_ok`, printed OPEN); every port has
  one ball, none twice, each on the bank the table says and Gowin's pin list says, none with a loading job; four
  planted faults are caught. Gowin's pin list is read from `docs/datasheets/gowin_ug985e.pdf`, which is out of git:
  without it that check FAILS as not run;
- yosys synthesises the top to one flat netlist: one PLLA, five multiplier blocks, a pin buffer on each port and no
  others, and the five buffers that can leave a pin undriven on exactly the chip selects and CAN_TX;
- the PLL's numbers in that netlist against the hand sums and Gowin's limits;
- the lock logic in simulation, with a stand-in PLL: on after 10.49 ms of unbroken LOCK, off the clock LOCK falls, a
  half-clock dip in LOCK seen; dual_top's `hold` the opposite of `go` at every clock edge (and a planted `hold` tied
  low caught).

Checked, by `build.py` (also in `make check`), and failed on: one flat netlist with five multiplier blocks; placed
and routed with no error; both clocks held to 36 and 50 MHz, each with at least 10 % to spare; no nextpnr warning but
the three known ones (below); the multiplier paths; every pin on circuit.py's ball and the .cst's, held there;
the file written; the PLL's dividers, loop filter (not LPF_CAP) and RESET in the file. NOT rerun by `make check`, and
recorded as seen on 2026-12-10, seed 1: the seed table, the fill trials, the exact cell, MHz and byte figures.

Not in `make check` yet (the Makefile is not this change's): `tests/test_tang25k_top.py` (the real `dual_top.v`
under `tang25k_top.v`, many minutes), `tests/test_pll_reset.py`, `tests/test_ads7038_filter_change.py`,
`tests/test_can_regs2.py`, `tests/test_build_pins.py`.

Checked, by `test_mul_dsp.py` and simulations 14 to 16: the design with `mul_dsp.v`'s plain-Verilog multiplier
behaves as before, and refuses to run on a wrong one.

Not checked:

- **nothing has been loaded into a module.** Everything above is what the tools say about the part, not the part;
- **every delay is from apicula's tables**, which its authors took from Gowin's tools' data. Gowin publishes no such
  table; its data sheet gives three clock-to-output figures for the multiplier block and nothing else (DS1103
  table 3-30);
- **the multiplier block**: that it multiplies as set up (the self-check on the part is the only test there will
  be); its delay (apicula's largest figure, which row is this block's is not known); its settings in the packed file;
- **the PLL**: whether it locks with apicula's loop-filter figures; what its output does before lock; the jitter from
  bringing its input over the ordinary clock network;
- paths between the 50 MHz and 36 MHz clocks (only the lock logic crosses, through two flip-flops);
- that the clock reaches every flip-flop at the same moment (taken as so; nextpnr does the same);
- whether a pin can pulse as the loaded design takes over (Gowin does not say; `POWERUP.md` has what the documents
  do say, interval by interval);
- See [driver programming](DRV8353.md) for gate settings. Phase and temperature acquisition require separate checks.

### Pulse admission in the Rev A integration build

The dual channels select `MIN_CMD=24` at 36 MHz. The trial design keeps
the original default of one sample. A fresh complementary drive command
must have 24 consecutive carrier samples available. Starts that would
need an unknown comparison after a valley are deferred. Once active,
the original compare and the inhibit paths determine when to stop.
No pulse is extended to reach the target. A fault may interrupt one at
any time. The 104-clock blanking interval remains in force.

`tests/test_pulse_admission.py` evaluates the carrier sample by sample
for 7.92 million clocks on three legs, with all 901 compare settings,
random changes, interruptions and an intentionally shortened lookahead.
See [closed-loop comparison](../../sim/21_faults/README.md#minimum-commands-during-braking)
and [device stress](../../sim/02_gate_drive/MITIGATION.md). A valid digital
command still needs physical validation at the gate and phase node.

Both channels also use the [fast transition check](../../sim/28_encoder_path/README.md#repeated-fast-transitions).
Verify the installed encoder against its timing assumptions.
