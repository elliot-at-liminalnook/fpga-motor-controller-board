# The two-channel FPGA design, and how it would be built for the module

Started 2026-12-10. The FPGA is the Gowin GW5A-LV25MG121N on Sipeed's Tang Primer 25K module, which plugs into the
two-channel board (`board/dual`).

## What to take away

- **The design goes through synthesis and fits, by yosys's count: 21,200 of the part's 23,040 logic places (92 %).**
  Synthesis is the step that turns the Verilog into the FPGA's own building blocks.
- **Nothing after synthesis has been done.** Not placed, not routed, not timed at 36 MHz, no file made to load, nothing
  loaded, and the PLL's settings have never run on the part. The tools for those steps (nextpnr, apicula) are not on
  this machine and need the owner's permission to fetch.
- **One change to `dual_top.v` is wanted** before this is tried on a board: a reset input, two lines. See "The hold".

## The files

| File | What it is |
|---|---|
| `rtl/dual_top.v` and the files it uses | the design: two channels, one CAN connection, one watchdog line. It takes a 36 MHz clock |
| `rtl/tang25k_top.v` | the top for the module: the 50 MHz clock in, a PLL making 36 MHz, the outputs held off until the PLL has locked. The PLL's sums and what each pin does from power-up are in its comments |
| `make_cst.py` | writes `tang25k.cst` (which ball each signal is on, and each pin's settings) from `board/dual/circuit.py`, and `tang25k.sdc` (the two clocks) |
| `test_cst.py` | checks all of the above; part of `make check`; about 20 seconds |
| `fit.py` | counts `dual_top.v` alone against the part's size |
| `test_motion.py` | `motion.v`'s speed mode against answers worked by hand |

A PLL (phase-locked loop) is the FPGA's own clock multiplier: it steers an oscillator inside the chip until that
oscillator, divided down, keeps step with the clock coming in. "Locked" means it is keeping step.

## The PLL

50 MHz in, divided by 1, is 50 MHz at the PLL's comparing stage (allowed: 19 to 87.5). The oscillator inside runs at
50 × 1 × 18 = 900 MHz (allowed: 700 to 1400). 900 / 25 = 36 MHz out, exactly. The formulas are Gowin's (UG306 p71) and
the limits are the data sheet's (DS1103 table 3-37); `test_cst.py` part 4 does the sums again from the synthesised
netlist and searches every other choice of dividers.

**Not verified: the loop-filter settings** (ICP_SEL, LPF_RES, LPF_CAP). Gowin's guide gives no table for them; it says
Gowin's own software works them out. That software is not open source. They are left at the documented defaults.

## The hold

`tang25k_top.v` counts the PLL as locked when its LOCK output has been high without a break for 2.62 ms (Gowin asks for
at least 2 ms). Until then, and again the moment LOCK falls, it holds the 17 lines the board pulls down low (bridges
off), the converters' clock and data lines low, and leaves the chip selects and CAN_TX undriven, where the board's
own resistors and the isolator give them their harmless level. This is done between `dual_top.v` and the pins.

What is not clean: `dual_top.v` has no reset input. Its logic runs on the PLL's output before lock and is not reset
afterwards. The change wanted in `dual_top.v`, two lines:

    input  wire clk,                                    becomes   input  wire clk, hold,
    always @(posedge clk) if (rst) por <= por + 1'b1;   becomes   always @(posedge clk) if (hold) por <= 9'd0; else if (rst) por <= por + 1'b1;

With it, build with `DUAL_TOP_HOLD` defined (`read_verilog -DDUAL_TOP_HOLD ...`). `test_cst.py` already builds that
version from a changed copy, and switches by itself once `dual_top.v` has the input.

## How it would be built and loaded

### 1. Synthesis: yosys. Checked here (yosys 0.66; `test_cst.py` part 3 runs exactly this)

    cd fpga/dual && cp ../trial/rtl/sin1024.hex . && python3 make_cst.py
    yosys -l tang25k.log build.ys

where `build.ys` holds (the options are from `yosys -h synth_gowin`):

    read_verilog -sv rtl/tang25k_top.v rtl/dual_top.v rtl/channel_core.v rtl/ads7038_link.v rtl/motion.v rtl/can_regs2.v rtl/identify.v rtl/foc_core2.v ../trial/rtl/pwm3.v ../trial/rtl/quad_enc.v ../trial/rtl/safety.v ../can/can_fd.v
    synth_gowin -top tang25k_top -family gw5a -noflatten -noiopads -run begin:map_ffs
    iopadmap -bits -inpad IBUF O:I -outpad OBUF I:O -toutpad TBUF ~OEN:I:O -tinoutpad IOBUF ~OEN:O:I:IO tang25k_top
    synth_gowin -top tang25k_top -family gw5a -noflatten -noiopads -run map_ffs:map_luts
    abc -lut 4 -dress
    synth_gowin -top tang25k_top -family gw5a -noflatten -noiopads -run map_cells:vout
    flatten
    clean -purge
    write_json tang25k.json

Why not the one line `synth_gowin -top tang25k_top -family gw5a -noflatten -json tang25k.json`: found here on
2026-12-10, with `-noflatten` yosys puts a pin buffer on the ports of **every** module, not only the top (2,240 input
buffers where the design has 16 pins in). That netlist counts correctly, which is all `fit.py` uses it for, but it is
not one that can be placed. So the buffers are asked for by hand, for the top only, with synth_gowin's own `iopadmap`
line, and the netlist is made flat at the end. Without `-noflatten` at all the design is about 2,400 places larger
(`fit.py`). `abc -lut 4 -dress` stands in for synth_gowin's own `abc9` step, as in `fit.py`.

Also from yosys's help, not looked into: its `-json` option "disables features not yet supported by nexpnr-gowin".
The script above writes the file with `write_json` and does not pass `-json`, so that switch has not been applied.

### 2. Place and route: nextpnr. NOT VERIFIED HERE: nextpnr and apicula are not installed

The command is expected to be of this shape. **Every name in it is from memory of those projects, not from a document
on this machine, and must be read from `nextpnr-himbaechel --help` and apicula's own notes before use:**

    nextpnr-himbaechel --json tang25k.json --write tang25k_pnr.json --device GW5A-LV25MG121NC1/I0 --vopt family=GW5A-25A --vopt cst=tang25k.cst --sdc tang25k.sdc

To settle then: the device and family names; whether `tang25k.cst` is read as written (one bit of a bus as
`"inh[0]"`; DRIVE and PULL_MODE); whether the `.sdc` is read, and if not, how the 36 MHz is given; whether the PLLA
is placed at the PLL that ball E2 feeds; what is written for the loop-filter settings left at "X"; and the result:
does it route, and how fast can it run against 36 MHz, on several placements.

### 3. The file to load: apicula's gowin_pack. NOT VERIFIED HERE

    gowin_pack -d GW5A-25A -o tang25k.fs tang25k_pnr.json

Names from memory, as above.

### 4. Loading. NOT VERIFIED HERE, and no tool has been chosen

The board brings the module's four programming pins to a header (`board/dual/circuit.py`, JTAG_PINS). A loader would
have to be open source and is not in this project yet.

## What has been checked, and what has not

Checked, by `test_cst.py` (rerun with `make check`):

- the constraint files are the ones `board/dual/circuit.py` gives; every port has one ball, none twice, each on the
  bank the table says and Gowin's pin list says, none with a loading job; four planted faults are caught;
- yosys synthesises the top to one flat netlist: 21,200 of 23,040 places, one PLLA, 42 pin buffers and no others;
  the same with the hold change in a copy of `dual_top.v`;
- the PLL's numbers in that netlist against the hand sums and Gowin's limits;
- the lock logic in simulation, with a stand-in PLL: on after 2.62 ms of unbroken LOCK, off the clock LOCK falls, a
  half-clock dip in LOCK seen.

Not checked:

- **not placed, not routed, not timed at 36 MHz**; 92 % full is tight, and whether it routes is not known;
- **no bitstream, nothing loaded, the PLL settings never run on hardware**; the loop-filter settings unverified;
- what the PLL's output does before lock; whether a pin can pulse as the loaded design takes over;
- whether nextpnr reads the `.cst` and `.sdc` as written;
- the multipliers are built from logic, not the part's 28 multiplier blocks: yosys 0.66 does not use them for this
  family (`fit.py`);
- the gate driver's serial settings, the phase voltage and temperature readings: not in `dual_top.v` yet.
