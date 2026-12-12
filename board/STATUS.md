# Motor controller status

<a id="checks-2026-12-12"></a>
## December 12 · Rev A candidate R

**Hold fabrication and powered bring-up.** The board has routed copper
and review exports. No physical board has been validated. Start with the
[feature table](features.md), [owner choices](decisions.md#owner-43)
and [review plan](dual/REV-A-PLAN.md).

- [KiCad](dual/kicad/dual.kicad_pcb) SHA-256
  `9b7f66844be376359849adf430da5ff60fb5f60491509761838cba37cc753f00`.
  All connections routed. No schematic differences or PCB violations in
  the project profile. [All-rule review](dual/RULES.md) adds 37 via
  center warnings and 47 schematic footprint-name warnings.
  Six [electrical warnings](dual/CAM.md) need physical review. All six
  encoder pull-ups now match the 2.2 kΩ design. 587 schematic items,
  five additional fiducials and 543 placement rows. The fabrication
  proposal requires 3,498 filled and capped holes. Obtain written process
  acceptance including the fine-pitch pads and stencil.
- [Copper and return studies](dual/fields/TRIALS.md) show why phase B
  changed. The post-layout turn-off simulation exceeds the 100 V switch
  rating under a modeled short. Resolve and repeat the stress study
  before any release. The [bench plan](dual/BRINGUP.md) prohibits the
  old scaled-trip test. Its altered reference would fail startup.
- A [60 A request](dual/COOLING.md) is subject to temperature, time,
  speed and pack limits. The full two-second stress case failed the
  local thermal screen. Verify the revised shorter window, installed
  cooler and both motor temperatures. Require mechanical load support
  independent of powered position control.
- The [25K FPGA](../fpga/dual/README.md) now withholds short PWM
  starts and detects bursts of implausibly fast encoder edges. The
  93bbe87 placement estimated 114.7 MHz against 36 MHz requested.
  Verify the five [input detours](../fpga/dual/DRV8353.md#timing-on-the-routed-rev-a-candidate)
  and possible repeated serial-clock crossings. [File integrity](../fpga/dual/LOADING.md)
  has a separate offline check. No programmer or loading path is approved.
- The [pack interface](dual/BATTERY.md) and [braking system](dual/BRAKING.md)
  require external hardware. A setting of zero cannot physically block
  charging. Validate the complete system including a shorted switch.
- [BOM](dual/BOM.md), [stock risks](dual/AVAILABILITY.md) and
  [external costs](dual/EXTERNAL.md) cover separate purchasing questions.
  No procurement or fabrication is authorized. Use the revision-specific
  review evidence for FPGA timing and regression results.

- [Final regression](dual/REGRESSION.md) at 93bbe87 finished with 101
  zero exits in 110 commands. The full make target remains red. The
  revised field weakening passed limits, properties and faults. Five
  dual simulations and four historical commands failed.
- **Ordinary switching is a blocker.** The [nonlinear model](../sim/02_gate_drive/MITIGATION.md#local-rail-damping-on-r)
  reached 141.35 V on a 100 V switch at 50.4 V and 30 A. The promising
  local damping candidate needs new geometry and qualification. The
  [brake rerun](dual/BRAKING.md#integrated-braking-at-93bbe87) lost M2
  in two abrupt two-bank reversals. Keep fabrication on hold.

The following entries describe older revisions.

<a id="checks-2026-12-11"></a>
## Prior baseline · 2026-12-11

**Blocked for fabrication.** [Requirements](features.md) · [Owner decisions](decisions.md#owner-43) · [Proposed 24-hour plan](dual/REV-A-PLAN.md)

Targeted reruns from revision `5ddfad7`, using temporary copies for generated
outputs. The full `make check` was not run. No hardware tested.

- `python3 board/dual/check.py` failed at layout. Regenerating the schematic
  passed electrical rules and matched all 429 parts and 1,382 pins on 259
  nets. The PCB also has 429 parts. The December 10 note about 22 missing
  parts is stale.
- The saved PCB and saved schematic agree with each other. **Both are stale.**
  Generation from `circuit.py` reveals six encoder pull-ups at 2.2 kΩ where
  the saved files say 4.7 kΩ (R107, R111, R115, R120, R124, R128).
  The layout check had 51 passes, five failures and two open items. Failures
  were the isolation gap at C125, driver capacitor paths on each motor,
  the six value mismatches and 499 missing connections across 92 nets.
  Still open are the on-board fuse copper and manufacturer rules.
  All three planted layout checks passed.
- `python3 fpga/dual/test_cst.py` failed. The schematic assigns the stop
  input `sys_ok`, but the FPGA top module lacks the port.
- `python3 sim/09_bus_capacitors/dual.py` passed. In the equal-load comparison,
  staggering by a quarter period reduced worst combined ripple from 0.919 to
  0.196 A per amp of phase current. A half period gave 0.914. The older
  half-period suggestion in `circuit.py` is misleading. This model does
  not establish a higher continuous current or implement the timing change.
- `python3 sim/12_power_on/dual.py` passed its startup cases. Battery fuse
  selection, short-circuit clearing and cable protection still need proof.
- `python3 sim/19_encoder_ports/run.py` gave 22 passes with the encoder
  supply margin open. `python3 fpga/dual/tests/test_quad_enc_adc.py` passed
  the encoder checks but failed on a false conversion completion during
  filter configuration. A proposed fix passed in a test copy only. A glitch
  coincident with a real encoder edge also produced a two-count error in
  the diagnostic. Test the complete differential path under noise.

## Earlier prototype notes

The live tracker for the prototype channel. "Checked by" names what
would fail if the feature were wrong. The decisions behind the list are
in [features.md](features.md); choices made without asking are in
[decisions.md](decisions.md); the channel itself is described in
[channel/README.md](channel/README.md).

Updated 2026-12-09: the audit fixes of 2026-12-06, and where the board file stands. Before that, on 2026-11-30: Infineon MOSFETs, and the board figures below from layout run 8. Before that, on 2026-11-29: every remaining feature is on the board, and the FPGA is an ECP5 (decisions.md, 33). Before that, on 2026-11-28: the channel's own FPGA, on the battery side, with CAN FD across one isolator, and a USB-C socket that powers the logic and writes the FPGA's flash.

## The two-channel board (2026-12-10)

**After the independent audit (2026-12-10, `decisions.md` 41):** the schematic has 429 parts. Fixed in the circuit:
the FPGA can read `SYS_OK` (J1 18); the trip comparators have filters of their own; the over-voltage comparator has
its own fast divider with 0.1 % parts (58.2 to 63.1 V); the phase filter is rewired; a bad 3.3 V rail holds `RUN`
low; the encoder jumpers are open as delivered; capacitors name their kind. **Open, and printed by
`dual/check.py`:** no part limits the bus once a bridge is off with the battery's path open (the FPGA must keep
back-EMF under 58 V); the bulk capacitors allow about 35 A held; a battery fuse and a pre-charge step are required
off the board; nothing in the FPGA reads the thermistors; the 5 V rail in a slow encoder short. The layout does not
have the 22 new parts yet.

A second, smaller design was started on 2026-12-09: two motor channels and a plug-in FPGA module
([features.md](features.md), "How far the cut-down board is drawn"). **Every block of its schematic is drawn
since 2026-12-10, and most of it is simulated. A layout has been started (`dual/LAYOUT.md`): placed, partly routed, without the 22 parts of the audit, and failing its checks. Drawn is not finished: see "Open".**

| | |
|---|---|
| Drawn | each channel's bridges, driver, sensing, trip and enable gates; the watchdog; CAN and the stop line (sent across the isolator upside down since 2026-12-10, with a clamp diode, a bleed resistor and a surge diode against a wrong plug); an encoder port per channel, with a series resistor and protection diodes on its supply; the 12, 5 and 3.3 V supplies; the module's socket with its start-up resistors; the battery entry (lead pads, 100 A fuse, surge diode). 429 parts, 259 nets on 2026-12-10, after the audit fixes of [decisions.md](decisions.md), 41 (`dual/check.py` part 2, run at 14:48: "429 parts, each with the footprint described", "1382 pins on 259 nets"). Earlier: 407 and 247 before decisions.md 41; 396 and 239 before decisions.md 40 |
| Not drawn | nothing (`dual/circuit.py`, NOT_DRAWN is empty). The battery switch and plug are on the lead, off the board |
| Open | the module's current is an allowance, to be measured; the fuse is sure of 83 A warm, under the about 95 A two channels take at their corner (2 × 47 A by hand, not simulated: lesson 15 ran only 30 A + 60 A); nothing protects against a reversed battery; the module can be plugged in half a turn round; the 12 V coil's saturation current is a typical figure; the encoder supply's 0.27 Ω resistor has no pulse rating; the isolator between 1.7 and 2.25 V is safe only if "undetermined" means "follows or gives its default"; a 24 V wrong plug on the stop wire with no 5 V reads "run"; no protection diode on the encoder's six signal wires; the PLL in `fpga/dual/rtl/tang25k_top.v` (the module's 50 MHz to the design's 36 MHz) is checked only by the open tools (`test_cst.py`, `build.py`): whether it locks with apicula's loop-filter settings is not known, and nothing has been loaded into a module. (`dual/circuit.py`'s OPEN list still says a PLL is needed: stale, for its owner to change) |
| Checked by | `dual/check.py`: rule check, round trip, both channels alike, no shared nets, the supplies' load sum, the socket's pins and start-up resistors, the stop line's nine cases (far side powered, in the isolator's undetermined band, unpowered; wire high, low, open) and its wrong-plug sums, the encoder ports' idle level and short-circuit dip, the board's own footprints against the makers' figures, the battery entry's sums, the pull-downs against the FPGA's own pull-up, the pin table and socket placement against Sipeed's own KiCad file (skipped, and said so, when that file is absent: it is out of git); part 12, the layout, by running `dual/layoutcheck.py` and `dual/layoutplanted.py`. **It exits 1 today, so `make check` stops there.** A run from 14:48 to 14:55 on 2026-12-10 (the circuit and the layout are still being edited, so these counts move): 85 PASS, 6 FAIL, 11 OPEN. Four fails are new checks of the follow-up to the audit ([42 f], [42 g], [42 i], [42 j]: the phase filter's 100 kΩ, the motor pads' wire rating, the surge diodes' direction, the programming header's ground); two are part 12: layoutcheck.py (50 pass, 5 fail, 2 open: the gate-driver capacitors too far from their pins on both motors, rule-check errors, schematic parity, unrouted connections; the layout does not have the audit's 22 parts) and layoutplanted.py (2 pass, 1 fail) |
| Module | pin table compared with Sipeed's own schematic, all 120 pins agree. Two encoder signals moved to J2 7 and J2 9 (the constraint table in `dual/circuit.py` changed in two rows). Socket placement is written there as a constraint for the layout. `compare_module.py` (`dual/check.py` part 11) checks the placement written in `circuit.py` against Sipeed's file; `dual/layoutcheck.py` section 4 checks the socket as placed on the board |
| Simulated | `sim/14_closed_loop`: the FPGA's own code controls two motors through this circuit. It found five faults, all fixed. `sim/15_limits`: 76 A held (with typical parts and a cool motor; 70 A, the FPGA's reset limit, with tolerances counted: `sim/05_motor_plant/DUAL.md`), 2.0 kW a channel at 50.4 V. `sim/16_identify`: it measures five made-up motors and then controls them. Those two found sixteen more faults, all in the FPGA's code, all fixed. **The blocks, since 2026-12-10:** `sim/17_supplies` (the three rails: start-up, ripple, load step, how much the module may draw), `sim/18_can` (bus levels and timing, the stop line), `sim/19_encoder_ports` (levels, speed, ground shift, a short on the 5 V), `sim/20_module_socket` (every signal's level at its chip, the lines while the FPGA loads, the converters' link timing). They found six failing checks in the circuit and one wrong comment; the circuit was changed and all four pass (32, 21, 22 and 18 lines; lesson 19's 22 counted at 14:43 on 2026-12-10, two lines added by the audit's jumper fix). Lessons 17 to 20 are block simulations beside lesson 14, not part of it: lesson 14's netlist still leaves these blocks out |
| FPGA code | `fpga/dual/rtl`. **Placed, routed and timed by `fpga/dual/build.py`** (in `make check`; its report of 13:48, 2026-12-10): 18,028 of 23,040 LUT4 (78 %); the 36 MHz clock could run at 65.7 MHz (+82 %). It fits only because the five multipliers are in the part's multiplier blocks (`rtl/mul_dsp.v`). `fit.py` counts 17,436 places; the most nextpnr was seen to place is between 17,436 and 18,759 (76 to 81 %), so the room left is at most some 1,300 places. The earlier "98 %, 2 % to spare" (decisions.md 38) was a yosys count that did not place. **Not checked:** nothing has been loaded into a module; whether the PLL locks is not known (`fpga/dual/README.md`). New: battery current limits, field weakening |
| Choices made without asking | [decisions.md](decisions.md), 36, 37, 38, 39 and 40 |

The rest of this file is about the single-channel board.

## Where it stands (2026-12-09)

**The board is not finished and not ready to build.** The circuit has
the fixes of the 2026-12-06 audit
([reviews/audit-fixes-2026-12-06.md](reviews/audit-fixes-2026-12-06.md)).
**The board file is behind `layout.py`:** it was routed on 2026-12-06
before four later changes to the layout script, and the full routing run
with those changes has not finished (below).

A **net** is one electrical connection. "Recorded" is the figure
`check.py` expects; a line fails when the board differs from it.

| | |
|---|---|
| Parts | 520, all placed, all on one side |
| Nets | 317, with 1,608 pins |
| Board | 180 by 150 mm, four layers |
| `check.py` on this board file (2026-12-09) | **170 lines pass, 10 fail** |
| Board check (DRC) | no errors. **Warnings:** 27 pairs of holes too close, all on the net ENC1_CLK_N; 2 loose track ends; 1 thin sliver of copper; 1 footprint differing from its library copy (recorded) |
| Connections not routed | **105, on 82 nets. Two of them, `nFAULT` and `USB_ABSENT`, are nets a hardware stop runs on.** Most of the rest are single connections at the FPGA's balls |
| Schematic against board | no differences |
| JLCPCB, MacroFab | **not as it stands:** two holes overlap (gap −0.10 mm) |
| Decoupling capacitors too far from their pin | **28 of 72** (recorded: 9): the FPGA's core capacitors (`questions.md`, 28 b) |
| Part names not printed, for want of room | 107 of 520 |
| Signal track over 2 mm with no plane under it | **7 stretches** (recorded: 2), the longest 4.43 mm |
| The battery's own copper | **18.6 mm** at its narrowest, both faces together; 20 mm asked for |
| Phase copper, vias and narrowest width | better than recorded (18 vias where 16 were recorded; 4.1 mm where 3.8). The line fails because the recorded figure has not been changed yet |
| `test_audit.py` (2026-12-06) | 40 lines pass, 2 fail: the two safety nets above, and a test point within 18 mm of the FPGA |

**What `layout.py` now does that this board file does not show:**
- **No test point within 18 mm of the FPGA.** A ground test point at the
  FPGA's corner left room for one track where `nFAULT` and `USB_ABSENT`
  both leave. With it moved, the safety pass routed all 58 safety nets
  in 10 rounds, twice, on 2026-12-06.
- **The battery path's vias stand further apart,** which gives 20.4 mm
  of copper. Measured on a board built as far as the power copper.
- **The router no longer lets a net put two holes too close,** and
  leaves off as few clashing nets as it can.
- **Loose track ends at the battery switch controller are removed.**

**Why there is no newer board.** A full run takes about 3½ hours.
- The second run was killed for memory, two hours into its last pass.
  The router has three changes for that (`decisions.md`, 35 v to x),
  each with a test.
- The third run stopped when the session it ran in ended, before its
  last pass. **So those three router changes have never been through a
  full run on this board.**

**Not covered by any of this:** nothing has been built. `planted.py`
(a planted fault for every check line) is out of date and was not run.
`make check` stops at `board/channel/check.py` for the reasons above;
everything before it in the Makefile passes.

## Where it stood on 2026-11-30 (layout run 8)

**The board is not finished: 128 connections are not routed, and the
rule check shows one error.** The figures are from layout run 8 (2026-11-30,
the first with the Infineon MOSFETs) and `channel/check.py` run on it.
The table was last filled on 2026-11-28; the rows below replace it.

| | |
|---|---|
| Parts | 463, all placed, all on one side |
| Nets | 300, with 1,508 pins, all as `circuit.py` describes |
| Board | 180 by 150 mm, four layers |
| Schematic check (ERC) | no errors |
| Board check (DRC) | **1 error:** two 3.3 V copper areas on an inner layer (In2.Cu) overlap and have the same priority, so KiCad cannot tell which wins. **Warnings:** 199 pairs of holes closer than 0.5 mm, all in one row of vias the router laid on the FPGA net MUXS_MODE; 2 printed names over other printing; 2 printed names over copper; 1 thin sliver of copper; 1 footprint differing from its library copy (recorded) |
| Connections not routed | **128** (122 on run 5's board, before the MOSFET change, counted the same way) |
| Schematic against board | **1 difference:** two parts on the board are both named R33 |
| JLCPCB, MacroFab | **not as it stands:** two holes overlap (gap −0.10 mm) |
| PCBWay | within every limit read |
| Isolation gap (x = 159 to 162 mm) | no copper in it; no net on both sides; 3.00 mm copper to copper on every layer |
| Decoupling capacitors too far from their pin | **28 of 69** (recorded: 9) |
| Gate driver's own capacitors too far | 7 of 8, as recorded |
| Part names not printed, for want of room | 92 of 464 |
| The two USB data tracks | 20.5 and 20.8 mm, no change of layer; impedance not controlled |
| Battery-voltage copper within 0.6 mm of a logic signal | 0 places |
| Signal track over 2 mm with no plane under it | **3 stretches** (recorded: 2), the longest 2.68 mm, on the battery switch's gate-drive net SW_BST beside its new heat vias |
| Heat vias joined to the back copper | 90 of 90 under each bridge MOSFET; 90 under the battery switch and 90 under the reverse-battery MOSFET |
| Heat, worst case | bridge MOSFET 110 °C, battery switch 88 °C, reverse-battery MOSFET 109 °C, gate driver 114 °C (limit 125 °C) |
| Time to rebuild | about 3½ hours to place and route, almost all of it the logic nets' routing; about 10 minutes to check |

**Found while checking run 8, and fixed (2026-11-30):**
- `check.py` still measured the isolation gap at x = 143 to 146 mm, where
  it was until `layout.py` moved it on 2026-11-29. Every isolation result
  since then was measuring an empty strip of board, and the last part of
  that section crashed. It now uses 159 to 162 mm, and a new line fails if
  `check.py` and `layout.py` ever disagree again.
- `drivercaps.py` still asked for the gate driver's bootstrap capacitor,
  which went when the driver's own regulator was switched off on
  2026-11-29. It stopped the check with an error. The capacitor is now
  off its list.
- `powerpaths.py` looked for the bridge MOSFETs by the old TI part
  number, and stopped. It now looks for the IPB027N10N5.
- The farthest bus capacitor is 28.0 mm from its MOSFET, not 27.9 mm, since the
  capacitors moved 0.4 mm for the wider footprint. The recorded figure
  is updated, with the reason.
- The battery-switch heat check's hand line multiplied by a typed 2.0 mΩ
  instead of the part's own figure, so a wrong resistance passed it.
  `planted.py` caught this. The line now uses the part's figures.
- `planted.py`'s isolation-gap faults were still planted at the old gap.
  They now follow the gap's position, and stop if it differs from
  `check.py`'s. The bare-track fault is now two tracks the length of the
  gap: the hand line allows 25 % above its estimate, about 190 mm on this
  board, so the old 30 mm track could not show the line can fail.
  **That allowance is now loose.**

**`planted.py` is out of date with the blocks added on 2026-11-28 and 29.**
- Its run on run 8's board (3,506 s, against the 90 s it is meant to take)
  reports 91 lines not shown able to fail:
  - 14 lines `check.py` no longer prints (the iCE40 and the USB block's
    old 3.3 V);
  - 63 new lines with no fault planted for them (the FPGA block's
    resting states, the entry block, the supplies, and the new
    footprints);
  - 14 lines whose faults were all missed, because the line already fails
    on the real board (below).
- 24 faults were not caught, because their line already fails on the real
  board: unrouted connections, the rule check, decoupling and the printed
  names. They will show again once the board itself passes.
- The two controls (copies with no fault) fail for the same reason.

**Not fixed, and not caused by the MOSFET change** (they were on
this morning's board too, or hidden there by the crash): the unrouted
connections, the overlapping 3.3 V areas, the row of MUXS_MODE vias,
the duplicate R33, and the decoupling distances. Fixing them is layout
work on the FPGA block.

The reference board (`sim/baseline_vesc6`) shares the router with this
one. Rebuilt from its original at 21:59 on 2026-11-25 with the router as
it now stands, it came out byte for byte the same as the copy in the
project. That is not part of `make check`: it was run by hand. **Not run
again since 2026-11-28**, when both routers began to count an oval hole
(a slot) as a circle of its long size instead of its short one.

**Nothing here has been built.** "No errors" means the files are
consistent and keep their clearances. It does not mean the board works.

## Changed on 2026-11-30: Infineon MOSFETs in all ten places

The owner chose it ([decisions.md](decisions.md), 34) after a price study
([docs/research/mosfet-alternatives.md](../docs/research/mosfet-alternatives.md)):
$4.08 each against $17.05, with 2,000 in stock at LCSC against 1.

- **Where:** the IPB027N10N5 is in the six bridge places, the
  reverse-battery MOSFET and the brake resistor's two.
- **The battery switch is a different Infineon part, the IPB020N10N5LF**
  (the owner, 2026-11-30). It is a "Linear FET", made to be held half on,
  as the switch is while the capacitors charge.
  - At 50 V it can hold about 5.1 A. The IPB027N10N5 manages 0.3 A, and
    the CSD19536KTT 2.6 A.
  - It costs $6.70.
- **A heat check for the battery switch and the reverse-battery MOSFET**
  (`channel/switchheat.py`, run by `check.py`). Both carry the whole
  battery current.
  - **The board as it stood failed it:** there were no vias under their
    tabs, which would have meant about 200 °C at 30 A.
  - **Both now have 90 filled vias under the tab.** That gives 88 °C and
    109 °C at 60 A, against our 125 °C limit.
- **Hotter, still under the limit:** 110 °C in the worst case (one
  MOSFET, 60 A, held still), against 102 °C; the limit is 125 °C. Four
  of lesson 06's guesses, halved or doubled, now pass 125 °C, where two
  did.
- **The gate driver runs cooler:** 114 °C against 117 °C, from less gate
  charge.
- **One driver setting changes:** VDS_LVL from 0.4 to 0.5 V, register word
  0x05 = 0x328 (lesson 08).
- **On the board:**
  - **A new footprint,** from Infineon's drawing. Its tab pad is wider:
    10.8 mm against 8.55.
  - **The four left-hand battery capacitors** moved 0.4 mm left.
  - **The high-side MOSFETs** moved 0.2 mm down.
  - **The board was routed again;** its numbers are under "Where it
    stands".

## Changed on 2026-11-29: every remaining feature, and an ECP5

The owner's request ([decisions.md](decisions.md), 33; features.md, "Changed on 2026-11-29"). **Reached: schematic (ERC
clean, round trip exact) and board (placed; routing: see "Where it stands"). Checked by sums from datasheet figures
(`channel/blocks.py`, `failsafe.py`, `usbpower.py`), not by simulation. Not built.**

- **The FPGA is a Lattice ECP5, LFE5U-45F,** in a 256-ball grid (0.8 mm): 44k LUTs and 72 multipliers, against the
  iCE40's 5.3k and 8. The board's design builds for it on the board's own balls in 6 % of the chip, at 115 to 120 MHz
  (`fpga/board/check.py`, not in `make check`). Its supplies come up 3.3 V first, as Lattice asks for master SPI.
  The USB bridge now writes the flash through the FPGA's JTAG port, with openFPGALoader.
- **New on the board:** battery entry (fuse, surge diode, current shunt, TPS48111 switch with gentle start and
  overcurrent trip, reverse-battery MOSFET, push button with power hold); 12, 5, 3.3, 1.1 and 2.5 V supplies (the gate
  driver's own regulator shut down); the brake resistor's switch with a comparator that runs it without the FPGA; a
  holding brake output; a latched hardware overcurrent trip at +-80 A; two encoder ports (differential or not, with a
  clock for absolute encoders); a switchable 5 or 3.3 V sensor supply; Hall sensors and the motor thermistor; two limit
  switches; a 24-bit strain-gauge input; a motion sensor; an identity memory; CAN protection; a tip connector; sixteen
  expansion pins.
- **What it cost:** 239 more parts (463); the board 180 x 150 mm, 2.5 times the area of the 164 x 65 mm before; a
  0.1 mm clearance inside the FPGA's package (within all three fabricators' limits); the FPGA's capacitors further from
  its balls than Lattice draws them; the fuse's copper short of Littelfuse's advice. Full list: decisions.md, 33.
- **Changed in the checks** (each said here because a check was changed): lesson 07 now checks a frozen copy of the
  circuit it studied (the board no longer uses that regulator); `failsafe.py` models the ECP5's pull-downs, the new AND
  gate, an OR gate and the trip latch, and checks 15 control inputs (10 before); `usbpower.py` checks the JTAG lines
  instead of the flash lines (the supply sums moved to `blocks.py`); `check.py` checks the new footprints, the JTAG
  wiring, the cable's 5 V track, and 10 D2PAKs' footprints (the heat-via lines still look at the bridge's 6); the
  planted faults were rewritten to match (`planted.py`).
- **Not verified:** see decisions.md, 33, and datasheet-log.md, "The full-feature blocks".

## Changed on 2026-11-28: a USB-C socket for power and programming

The owner's choice ([decisions.md](decisions.md), 32; features.md, row
AG). **Reached: schematic and board, placed and routed. Checked by sums
from datasheet figures, not by simulation. Not built.**

- **What it does:** one USB-C cable, with no battery connected, feeds the
  3.3 V rail and lets the open-source tool `iceprog` write the FPGA's
  flash. How to use it is in [channel/README.md](channel/README.md),
  "Writing the flash through USB".
- **What is on the board:** the socket (GCT USB4105) on the bottom edge
  under the FPGA; a bridge chip (FTDI FT232HQ) that turns USB into the
  flash's four-wire link; protection diodes; a 3.3 V regulator fed by the
  cable; a switch-over chip (TPS2116) that feeds the rail from the cable
  when it is there and from the gate driver's regulator when it is not,
  and lets no current flow back into either; an inverter for the
  lock-out.
- **The lock-out:** while the cable brings 5 V, the gate driver's ENABLE
  is held low by a logic gate, whatever the FPGA asks
  (`channel/failsafe.py`, case 6, 4 new lines).
- **The price of not isolating it:** with a cable and a battery both
  connected, the battery's negative is joined to the computer's ground.
  The lock-out stops the motor; it does not undo that join. Unplug the
  battery first where possible.
- **Checked by:** `channel/usbpower.py` (8 lines: logic levels through
  the resistors to the flash, the switch-over's threshold, current and
  heat, each beside a hand calculation); `failsafe.py`; and on the board,
  the new footprints against their makers' drawings, the socket against
  GCT's drawing and the board's edge, each bridge pin against the pin
  `iceprog` expects, and the two data tracks' length. 20 new lines in
  all, each shown able to fail by a planted fault.
- **What it cost:**
  - **43 more parts** (224). Claude's estimate before reading the
    datasheets was 10 to 12;
  - no more board area: it fills the strip along the bottom edge, which
    until now was the easy way across the board for slow signals;
  - **23 more parts have no name printed** (32 in all);
  - two more supply pins further than 4 mm from a capacitor (the
    switch-over's outputs, at 4.4 and 5.6 mm);
  - the programming header is gone: **there is no second way to write
    the flash**;
  - the three status lights moved to the top right corner;
  - eight FPGA pins changed places (decisions.md, 32 r): the isolator's
    four signals and four expansion pins swapped ends of the FPGA's
    right-hand side. The FPGA's pin file follows by itself;
  - four slots through the board for the socket's shell;
  - the gate driver's regulator now reaches the rail through the
    switch-over (40 milliohm).
- **What changed in the tools:** both routers now count an oval hole as a
  circle of its long size (a via had landed too close to a slot);
  the hole-gap measure in `board_quality.py` now follows a slot's true
  outline (it took the long size as a circle, and GCT's own footprint
  failed MacroFab's rule by that measure though its holes are 0.8 mm
  apart); `layout.py` pours the copper once more from the saved file,
  because a board built in memory did not keep copper off the socket's
  two locating holes.
- **Not verified:**
  - what the bridge's pins do while the bridge has no supply and the
    FPGA drives the flash's lines (the normal case on battery power):
    FTDI does not say. Resistors limit the current to 3.3 mA;
  - the gate driver with 3.3 V on its logic pins and no battery;
  - the oscillator's output level against the bridge's stated minimum
    (0.04 V short, read strictly);
  - the instant of switching between the two supplies;
  - USB signal quality: the data tracks are short and matched, but their
    impedance is not controlled, since the board's layer spacing is not
    chosen;
  - the bridge's footprint: FTDI gives no land pattern;
  - FTDI's datasheet was read from a distributor's copy.
- **Not done:** `fpga/board/` does not yet write the `.bin` file that
  `iceprog` needs; the FPGA has no pin that tells it a cable is in.

## Changed on 2026-11-28: an FPGA on the battery side of each channel

The owner's choice ([decisions.md](decisions.md), 30). It is now on the
schematic and on the board, placed and routed. The 20-pin header and the
three isolators are gone: one isolator carries CAN and a stop line.
**Reached: schematic and board. Not built, and the FPGA's code is a
trial, not the product.**

- **What is on the board:** the FPGA (Lattice iCE40UP5K), its 1.2 V
  regulator, a switch that brings its supplies up in Lattice's order, a
  12 MHz oscillator, a flash memory so the channel starts by itself, a
  watchdog (a timer the FPGA must keep feeding, or the bridge is turned
  off), an enable chain in plain logic chips, one isolator, a CAN driver
  chip, two CAN connectors, three status lights, an expansion header.
  (A programming header too, until the USB-C socket replaced it later
  the same day: see above.)
- **Who decided what:** the owner chose the FPGA, the safe stop, two
  converters sampling at once, CAN only, six bulk capacitors and the
  0.6 mm spacing. Every other choice in the block is Claude's and is
  listed for the owner in decisions.md, 31 (rows a to v).
- **What stops the bridge, without the FPGA's help**
  (`channel/failsafe.py`, 21 lines then, 25 with the USB lock-out): the FPGA not loaded; the FPGA hung
  (the watchdog, about 1 ms); the stop line low or its cable missing;
  the logic side dead (after 13 to 18 ms, to let the FPGA ramp the
  current down first).
- **The 0.6 mm rule is in** (decisions.md, 16a): KiCad's rule check
  knows it, and there are no places closer.
- **Six bulk capacitors are in** (decisions.md, 23): 2.30 A of ripple
  each at 30 A against 2.98 A allowed, 23 % in hand (7 % with five).
- **Every new chip's footprint is drawn from its maker's drawing**
  ([channel/landpatterns.md](channel/landpatterns.md)). Lattice and
  Winbond give no land pattern for their packages: those two are worked
  out from the package outline.
- **What it cost:**
  - **the board is 10 mm longer** (164 by 65 mm);
  - **seven supply pins are further from their capacitor than the
    limit** (4 mm): four on the FPGA, at 5 to 7 mm; two on the supply
    switch; one on the watchdog. One-sided assembly leaves no nearer
    place round the FPGA;
  - **seven more parts have no name printed** beside them (nine in all);
  - the phase islands on the back are 0.2 to 0.3 mm narrower, and one
    via fewer out of each shunt is joined (the 0.6 mm rule);
  - the programming header is at battery potential: an isolated
    programmer is needed. (Gone since the USB-C socket.)
- **Not verified:** see the end of decisions.md, 31. Chiefly: how fast
  the 1.2 V rail rises, the watchdog's output at power-up, the
  oscillator's pad 1, and the two footprints with no maker's pattern.
- **Not designed:** encoders, limit switch, holding brake (eight spare
  FPGA pins go to the expansion header); protection on the CAN
  connector; the 75 V ceiling's resistor circuit (questions.md, 3).
- **The FPGA's code** is in [../fpga/](../fpga/README.md). The trial
  design is simulated against a motor model. Since 2026-11-28
  `fpga/board/` holds the same design with the board's pins: its pin
  file is written from `circuit.py`, its clock comes from the 12 MHz
  oscillator through the FPGA's multiplier, and it takes commands over
  CAN FD. It fits (61 % of the chip) and meets 36 MHz on four
  placements (37.8 to 39.8 MHz since eight pins changed places for the USB block; 38.0 to 39.8 before), with less in hand than the 10 % the
  trial asks. **Not done in it:** writing the gate driver's settings,
  the filters, the encoder's real pins. The FPGA checks are **not in
  `make check`,** by the owner's decision of 2026-11-28: run
  `fpga/trial/check.py`, `fpga/can/check.py` and `fpga/board/check.py`
  by hand (all three passed on 2026-11-28).

## Changed on 2026-11-27: the MOSFETs are D2PAKs

The owner chose it ([decisions.md](decisions.md), 29), to make 60 A
last longer. TI's CSD19536KTT replaces the CSD19532Q5B in all six
places, on our own footprint drawn from TI's package drawing.

- **60 A no longer runs out of time.** With the frame at 50 °C the
  silicon settles at 67 °C with the motor turning, 76 °C held still,
  and 102 °C if one MOSFET takes it all, under the 125 °C limit in every
  case (`channel/thermal.py`, [lesson 06](../sim/06_heat_path/README.md)).
  Before: about 1.3 s turning, a third of a second or less held still.
  A frame at 100 °C, or half the assumed via plating, would push the
  worst case past 125 °C again (lesson 06's sensitivity table).
- **What it cost:**
  - **the board is 15 mm taller** (154 × 65 mm, 30 % more area);
  - **the power stage is upside down:** battery supply along the bottom,
    motor pads along the top, so each gate pin faces the gate driver;
  - **the gate driver runs hotter:** about 117 °C at 20 kHz by TI's own
    method, against 96 °C before, with its thermal warning from 130 °C
    (`channel/gatedrive.py`). About 27 kHz is the ceiling on those
    assumptions;
  - **switching edges are about twice as slow** at the same gate current,
    so switching losses double (still a third of the conduction losses
    at 60 A).

## Changed on 2026-11-27: current measured in the motor wire

The owner decided it ([decisions.md](decisions.md), 25). Each shunt now
sits between its phase node and the motor wire, read by its own TI
INA240A1. [Lesson 11](../sim/11_inline_current_sensing/README.md) works
out the numbers, and its checks pass.

- **The top 30 % of the speed range can now be measured.** That was the
  second item in "Found and not fixed" below. Every phase can be read at
  every duty cycle, but only if the firmware reads each phase at
  whichever centre of the PWM period is further from its own last
  switching edge (`channel/firmware-notes.md`). Read only at the middle,
  the limit comes back at about 75 % duty.
- **Also settled:** the low-side gate current no longer returns along a
  sense track. The driver's SPx pins go to ground, as its datasheet asks
  when its amplifiers are unused.
- **What it cost on the board:**
  - six more parts;
  - the back copper beside the low-side ground vias is 4.1, 4.1 and
    4.0 mm at its narrowest, against 4.8, 4.6 and 3.8, though half as
    long;
  - one bulk capacitor is 0.4 mm further from a MOSFET.
- **The signal tracks are now laid by the negotiating router**
  (`tools/router`, decisions.md entry 27), the same day. With the old
  router this change had needed hand-laid lanes, two parts moved and two
  converter inputs swapped; the new one needs none of that. It also left
  every ground via under the low-side MOSFETs joined (20 of 20 in each
  column), and KiCad's one "copper sliver" warning went away.
- **New thinnest margin:** the amplifier's inputs are rated to 80 V
  working, against the 75 V braking ceiling.
- **Owner's other choice the same day,** not designed yet: one serial
  link per channel to a small logic chip that makes the PWM (decisions.md, 26).

## Found and fixed on 2026-11-25

- **The heat vias did not touch their copper.** KiCad's fill left a
  0.5 mm moat round every via under every MOSFET, on the back and on the
  supply layer. The heat path in the write-up did not exist on the
  board, and the motor's current had only a thin track to reach the
  back. The check only counted vias, so it passed. Fixed by rebuilding
  the board's connection data before filling. `check.py` now measures
  that copper of the via's own net touches each via, and that check was
  shown to fail on the old board. KiCad's 150 "via not connected"
  warnings were this, and had been explained away. They are gone.
- **Each shunt's ground pad had one small via to the ground layer** for
  all of a phase's current. It now has twenty. What they and the copper
  round them can carry is being calculated; see below.
- **Decoupling capacitors too far from their pins:** was 11 of 17, now
  0. The gate driver's reference capacitor sits 1.7 mm from its pin.
- **Signal track with no plane under it:** was 13 stretches over 2 mm,
  now 0. The inner planes kept KiCad's default 0.5 mm back from every
  via and pin, so the holes round the header's pins merged into a slot.
  They now keep 0.2 mm (decisions.md, 18).
- **The two inputs from connectors (force, motor temperature) reached
  the converter with no protection.** Each now has 1 kΩ in series.

- **With the FPGA unplugged, all three chips on the SPI bus were
  selected at once,** and their outputs would have fought. The isolators'
  outputs rest low, which is right for the motor signals and wrong for
  chip selects. The three chip selects now share one isolator of the
  kind that rests high (decisions.md, 19), and `failsafe.py` works out
  every control line's resting level from `circuit.py`.

- **Two footprints did not match their parts.** The MOSFETs' small pads
  were another maker's and too small; the gate driver's centre pad was
  the wrong size and in the wrong place. Both are now the project's own,
  generated from TI's drawings, and `check.py` compares them with TI's
  numbers.
- **The 3.3 V regulator had two wrong values** (decisions.md, 21), found
  by [lesson 07](../sim/07_buck_regulator/README.md).
- **The motor's current squeezed through 2.4 mm of copper** beside each
  shunt. Now 3.8 to 4.8 mm, and `powerpaths.py` measures every link of
  the high-current loop on the built board (decisions.md, 22).
- **The isolation-gap check could not see a track laid right across the
  gap** (it tested track ends only). Found by planting that fault. Fixed.
- **Every check now has a planted fault** that shows it can fail:
  `channel/planted.py`. It is being extended to the checks added since.

- **Each bus capacitor's ground pad had one via.** Now four.
- **Six checks could pass while the board was wrong** (an independent
  review found them; [reviews/checks-and-layout-review.md](reviews/checks-and-layout-review.md)).
  Tightened: a crashed KiCad run no longer leaves the previous report to
  be read; stale or missing copper fill is detected; the heat vias are
  tested in 16 directions on the back, the front and the supply layer;
  the isolation gap is measured as copper area, with no net allowed on
  both sides; the smallest hole now includes holes in pads (0.20 mm,
  not 0.30).

- **Current measurement was not a true four-wire connection,** and no
  shunt part was chosen. The amplifier's negative input joined the
  ground plane 18 to 47 mm from the shunts. The shunts are now a real
  part (Bourns CSS2H-2512R-L500F, footprint from its datasheet) with two
  thin sense fingers at the pads' inner edges on nets of their own, so
  a sense track can touch the power copper nowhere else (decisions.md,
  24). Both points left open here were settled on 2026-11-27: each
  pair is now laid side by side by hand to its amplifier, and the
  driver's sense pin no longer carries the low-side gate's return
  current.

## Found and not fixed

Listed worst first. Sources: the reviews in [reviews/](reviews/), and
lessons 07 to 09.

- **Fixed on 2026-11-27 by the D2PAKs (decisions.md, 29):** 60 A lasted
  about 1.3 seconds with the motor turning, and a third of a second or
  less held still. It now settles under 125 °C in every case, on the
  same assumed figures (see the section at the top).
- **Four channels need more FPGA pins than the Tang Primer 25K has**
  (108 against 75, by Sipeed's page).
  [appendage/architecture.md](appendage/architecture.md) is a first
  proposal for the board that carries the channels, with options.
  On 2026-11-27 the owner chose a serial link per channel
  (decisions.md, 26). It is not designed yet.
- **Far too little bulk capacitance.** Two electrolytic capacitors
  would each carry about 3.3 A of ripple against a rating near 0.45 A.
  [Lesson 09](../sim/09_bus_capacitors/README.md) proposes six hybrid
  capacitors beside the half-bridges. Five are now on the board, which
  is all that fit without growing it, and four of them are not beside
  a half-bridge (12 to 30 mm away): [decisions.md](decisions.md) entry
  23, `check.py` section 4b. Their 80 V rating against the 75 V braking
  ceiling is still the owner's call, and the footprint is unverified.
- **The driver's shunt overcurrent trip cannot work with a 0.5 mΩ
  shunt:** its lowest setting is 500 A.
  [Lesson 08](../sim/08_dead_time_and_overcurrent/README.md). The
  driver's other trip (voltage across a MOSFET) catches short circuits
  only. The 60 A limit has to be built in the FPGA.
- **The driver's power-on settings are wrong for these MOSFETs.**
  Firmware must write the registers in lesson 08 before enabling.
- **Eight of the gate driver's nine capacitors are 9 to 17 mm of copper
  from their pins;** the limit used elsewhere is 4 mm. The check now
  measures them (`drivercaps.py`) and records the eight. Moving them was
  tried four ways and each broke the routing: the pins' fan of tracks
  has to be redesigned round the capacitors.
- **Battery-voltage copper runs 0.2 mm from 3.3 V signals.** Whether
  that is enough at 50 V has not been checked against a standard.
- **High-side gate tracks are 32 to 48 mm long** and run up to 19 mm
  from their return tracks.
- **The gate driver, not the MOSFETs, sets the highest battery
  voltage:** 75 V recommended, 80 V absolute.
- **Parts that cannot be ordered yet:** see the problem list at the top
  of [bom.md](bom.md). Stock was not read for any part.
- **The heat calculation leaves out the solder mask** over the back
  islands, and uses an on-resistance factor read at 125 °C for a case
  that reaches 147 °C.
- **The MOSFETs' solder paste sits over the 90 heat vias under each
  tab.** Solder may run into the holes unless they are filled and capped
  (decisions.md, 28, awaits the owner).
- **One or two ground vias at each shunt** lose their front copper to a
  passing track. Recorded in `powerpaths.py`.
- **Nine part names are not printed** for want of room (recorded in
  `check.py`). KiCad now gives no warnings of any kind, and a new one
  fails the check. The 19 "dangling track" warnings were real: four
  were stubs leading nowhere.
- **MacroFab's hole spacing is met exactly, with no margin.**
- **PCBWay's copper-ring limit is also met exactly** (0.15 mm round the
  gate driver's pad holes).
- **The isolators' pads are 7.25 mm apart,** under the package's own
  8 mm. The 3 mm gap in the board's copper is smaller still and is what
  sets the isolation today. What 50 V needs has not been read.
- **KiCad's Python module sometimes crashes as a script ends,** after
  items were removed from a board. Seen twice: once in eight builds
  while the faster loop was measured, and every time when a planted
  fault deleted 25 vias (the board was already saved). The planting
  step now exits without the tidy-up that crashes. `layout.py` does
  not, so a build can still die this way; `check.py` would then refuse
  a missing or stale report rather than pass on it.

## Features

| Feature | Schematic | Board | Checked by | Notes |
|---|---|---|---|---|
| Three half-bridges, 100 V MOSFETs | yes | yes | ERC, round trip | |
| Gate driver with built-in protection | yes | yes | ERC, round trip, datasheet log | DRV8353RS |
| Current sensing, three phases | yes | yes | ERC, round trip | In the motor wire, an INA240 per phase (decisions.md, 25) |
| Phase voltage sensing, three phases | yes | yes | ERC, round trip | |
| Bus voltage sensing | yes | yes | ERC, round trip | |
| Switchable current filter | yes | yes | ERC, round trip | Same values as the reference board |
| Switchable phase voltage filter | yes | yes | ERC, round trip | |
| Converters the FPGA reads over SPI | yes | yes | ERC, round trip | Two ADS7038 |
| Isolation between FPGA and power side | yes | yes | ERC, round trip | Two ISO776xF and one ISO7761 (decision 19) |
| Every switch off while the FPGA is absent | yes | yes | ERC, round trip, `failsafe.py` | Isolator defaults plus pull-downs |
| No chip selected while the FPGA is absent | yes | yes | ERC, round trip, `failsafe.py` | Chip selects on the isolator that rests HIGH: decision 19. Not simulated, not built |
| Stop signal the driver obeys by itself | yes | yes | datasheet log | ENABLE low: all MOSFETs off |
| Overcurrent trip without the FPGA | yes | yes | datasheet log | Threshold is set over SPI: firmware must set it |
| 3.3 V supply on the power side | yes | yes | hand calculation | Not simulated |
| Board temperature beside the MOSFETs | yes | yes | ERC, round trip | |
| Motor temperature input | yes | yes | ERC, round trip | |
| Force sensor input | yes | yes | ERC, round trip | A 0 to 3.3 V input through 1 kΩ. No amplifier. |
| Encoder inputs (motor and joint) | no | no | | Board-level, FPGA side |
| Limit switch input | no | no | | FPGA side |
| Holding brake output | no | no | | |
| Brake resistor | no | no | | Board-level. Lesson 04 |
| Fuse, reverse polarity | no | no | | Board-level |
| CAN, FPGA socket, identity chip, power switch | no | no | | Board-level |
