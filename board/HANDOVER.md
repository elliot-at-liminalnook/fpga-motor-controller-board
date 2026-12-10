# Handover: the two-channel motor controller

**Date:** 2026-12-10. Written between about 15:15 and 15:45, after the machine crashed at 15:08.

**How it was made.** Seven read-only passes over the project's files each wrote one section (sections 1 to 7). A
last read-only pass put them together, checked the places where they disagreed against the source files, and wrote
this summary. **Nothing was built, simulated or checked to write it**, on the owner's instruction after the crash
(the session's notes, `/tmp/claude-1000/s/375823816851/scratchpad/STATE.md`, "15:12 update"). Every count below is
quoted from the file named beside it, and that file says when its own figure was taken. Section, subsection and
row numbers ("section 4, B4"; "S1-01") point inside this document.

---

## Where this stands

**In one paragraph.** The two-channel board is fully drawn and heavily checked on paper. Nothing of it has met
hardware. The layout is about half done, the FPGA design still leaves two safety duties undone, and most of
today's work is not committed to git. A first power-up is at least one finished layout, one owner's review, one
board order and one parts order away. A motor turning is further still (section 1.3; section 5).

**What works on paper**

- **The schematic is complete:** 429 parts on 259 nets, nothing left undrawn (`board/STATUS.md`, row "Drawn";
  `board/dual/circuit.py`, `NOT_DRAWN = []`).
- **The simulations:** lessons 01 to 13 are redone for this board. Lessons 14 to 16 run the FPGA's own code
  against the drawn circuit. Lessons 17 to 20 pass 32, 21, 22 and 18 lines (`board/STATUS.md`, row "Simulated").
  Two more lessons, 21 (faults at speed) and 22 (real part tolerances), are finished on side branches (section 3).
- **The parts list:** every part's rating passes its check against the worst voltage or power on its net. The board
  costs about $224 (`board/dual/BOM.md`, "Cost"; `board/decisions.md` 42).
- **The FPGA design** places, routes and meets its 36 MHz clock with open-source tools. It is 78 % full, and the
  clock could run at 65.7 MHz (`board/STATUS.md`, row "FPGA code").
- **Around it:** a host library tested in simulation against the real CAN Verilog (`host/README.md`), and an
  eight-stage bring-up plan (`board/dual/BRINGUP.md`).

**What is not proven**

- No board has been made, no part bought, no FPGA module loaded ("No board exists yet", `board/dual/BRINGUP.md`
  line 9).
- **The layout fails its checks:** 499 unrouted connections, 130 rule-check errors and 105 differences from the
  schematic. It also lacks the audit's 22 new parts (`board/features.md`; section 1.1, "Layout").
- **`make check` does not pass.** Section 1.2 says where it stops.
- Whether the FPGA's clock multiplier (the PLL) locks, whether its multiplier blocks multiply correctly, and every
  timing figure rest on open tools only (`fpga/dual/README.md`, "Not checked"; section 6.1).
- The three FPGA fix branches were saved half-way when the machine crashed. Their commits say "unverified" (section 3).

**The five most important open items**

1. **Most of today's work is not committed.** That is 141 paths, 93 of them never added to git: the layout, the parts
   list, the bring-up plan, all of today's reviews, the host library and the FPGA tests (`git status`;
   section 3.10). The FPGA integration list and one Gowin PDF exist only in a scratch folder that a reboot can
   clear (Appendix A; section 3.6).
2. **The gate drivers are never set up.** `fpga/dual/rtl/dual_top.v` line 31 holds their chip select high, so they
   run at reset strength. That gives a simulated 197 V spike on 100 V MOSFETs if the power loop has the assumed
   10 nH (`fpga/dual/DRV8353.md` lines 3 to 8; `sim/02_gate_drive/DUAL.md`). The module that sets them up exists but
   is not wired in. How hard to drive the gates is the owner's choice between voltage spike and heat (section 4,
   B4; section 6.1 g).
3. **The FPGA does not read `sys_ok`, the stop line's signal.** Releasing a stop while a run command is still
   standing restarts the bridge at full voltage (`board/reviews/audit-2026-12-10.md` finding 0; lesson 21
   finding 2). The pin must also get a pull-down, not a pull-up (`board/reviews/fmea-2026-12-10.md` H23). Section 2,
   rows S1-01 and S1-02.
4. **Nothing enforces the limits that sit below the FPGA's 70 A.**
   - There is no brake resistor, so a speed ceiling must keep the motor's back-EMF under 58 V. That ceiling is not
     written yet.
   - The bulk capacitors allow about 35 A held in both motors, the wire pads 54 A, and the fuse 83 A when warm.
   - A bare board in still air holds only about 23 A per channel, and no heatsink is chosen.
   - Sources: `board/dual/circuit.py` `FPGA_MUST`; `sim/23_thermal_dual/README.md`; section 6.4.
5. **Single faults that nothing notices.** None of the failure-mode review's 40 hazards has a change made for it
   yet (`board/reviews/fmea-2026-12-10.md`). Examples:
   - a partial short across the bus that burns with nothing to see or clear it;
   - a MOSFET shorted while the motor turns;
   - one open resistor or bridged pin that silently defeats the stop line or the over-current trip.

   Section 2, rows S1-12 to S1-20.

**The next three steps**

1. **Make today's work safe** (section 5, stage 0; section 3.10).
   - Read the half-edited circuit and layout diffs first.
   - Then commit in the groups of 3.10, each commit saying "unverified".
   - Copy the Gowin UG714 PDF into `docs/datasheets/` (section 3.6).
   - Ask the owner about adding `.claude/` to `.gitignore`.
2. **Bring the five side branches in, then rerun the checks one job at a time** (sections 3.8 and 3.9; the rule on
   heavy jobs is in 7.5). First decide what `make check` does with the checks lessons 21 and 22 fail on purpose
   (section 3.2).
3. **The owner's decisions** (section 4). Start with the four that block a first power-up:
   - the speed ceiling;
   - the battery fuse, lead and pre-charge;
   - what releasing a stop does;
   - the gate driver's settings.

   Then the FPGA integration list (Appendix A) can be written in.

---

## How to read this document

| Section | What it answers |
|---|---|
| 1. What exists, and what is proven | Each part of the board: what is drawn or written, the evidence, and what is not proven |
| 2. Today's findings in one register | 104 faults from six reviews and two lessons, by severity, with their status and proposed fix |
| 3. Unmerged work, and how to finish it | The five side branches: what each holds, conflicts, the merge order, and what to rerun |
| 4. Decisions waiting for the owner | About thirty questions only the owner can answer, each with options and costs |
| 5. The road to a first powered board | Twelve stages from today to full power on a battery, with the check that ends each one |
| 6. Risks and unknowns | What is assumed, where the first board will show it, and what to do if it goes wrong |
| 7. Working notes for whoever continues | How `make check` works, the local tools, heavy jobs, the review method, commit habits |
| Appendix A | The FPGA integration list, copied out of the scratch folder |
| Appendix B | Where the sections disagreed, and what the source files say |

The sections were written to stand alone. Where two cover the same ground, the later one points back to the earlier
one instead of repeating it.

### Words used throughout

Each section explains its own further terms the first time it uses them.

- **FPGA:** a chip whose logic is set by a file loaded into it. Here it is a Gowin GW5A-25 on a plug-in **module**, the
  Sipeed Tang Primer 25K. It runs the motor control and the protection logic (`fpga/dual/rtl`).
- **Bridge:** the six MOSFETs (power switches) that drive one motor's three wires. **Gate driver:** the chip (TI
  DRV8353RS) that switches them on and off.
- **Bus:** the battery voltage inside the board, held up by the **bulk capacitors**.
- **Trip:** the board's own over-current and over-voltage comparators. They switch a bridge off without waiting for
  the FPGA.
- **Back-EMF:** the voltage a turning motor makes by itself. **Field weakening:** extra current pushed against the
  motor's magnets so that it can run faster than the battery voltage alone allows. The two together are why fast
  motors can raise the bus.
- **PLL (phase-locked loop):** the FPGA's clock multiplier. It turns the module's 50 MHz into the design's 36 MHz.
- **Register N:** a numbered setting the host writes over CAN. Register 32 is the limit on winding current, 70 A
  after reset. Register 30 is the battery-current limit.
- **Lesson:** one of the project's simulations under `sim/NN_name/`, each checked against a hand calculation
  (CLAUDE.md, "Verification").
- **Proven:** "a check in the project that can be rerun says so". It never means "seen on a bench".
- **PASS / FAIL / OPEN:** the lines the check scripts print. An **OPEN** line is a known gap written down for the
  owner. It passes only while its entry is in the list `OPEN` in `board/dual/circuit.py` (lines 1318 to 1352;
  `board/decisions.md` 42, opening paragraph). **OPEN entry N** counts that list from 0. Entry 0 is "the module's
  current is an allowance", and entry 19 is "no board layout".
- **FPGA_MUST:** the list in `board/dual/circuit.py` (lines 1288 to 1295) of duties the circuit hands to the FPGA.
  **REQUIRED_OFF_BOARD** (lines 1282 to 1287) is the same for parts the builder must fit off the board.
- **`make check`:** the one command that reruns every check (`Makefile`). Section 7.1 explains it.
- **Branch:** a separate line of git commits. **Worktree:** a second folder holding a branch, used by a helper agent
  (`.claude/worktrees/agent-<id>/`).
- **WIP branch:** one of three branches whose last commit was saved when the machine crashed. Each commit says
  "WIP: stopped by a machine crash at 15:08; unverified" (`b23b4da`, `f8a60cf`, `ca6150a`).
- **FMEA (failure modes and effects analysis):** a review that asks what happens when one part, joint or wire
  fails (`board/reviews/fmea-2026-12-10.md`; its hazards are numbered H0 to H39).
- **Integration list:** the helpers' list of FPGA changes still to make. It is kept in the scratch file
  `/tmp/claude-1000/s/375823816851/scratchpad/integration_todo.md` (written "`integration_todo.md`" in the sections)
  and copied whole into Appendix A, because a reboot can clear that folder.

---

## 1. What exists, and what is proven (2026-12-10, about 15:15)

**What to take away.** The two-channel board exists as a complete schematic (429 parts, nothing left
undrawn), a bill of materials whose ratings pass their check, an FPGA design that places, routes and meets
timing with the open tools, a host library, and a written bring-up plan. **None of it has met hardware.** No
board has been made, no part has been bought, and no FPGA module has been loaded. The layout is started but
not finished, and `make check` does not pass today (1.2 says where it stops).

The terms used here are explained under "Words used throughout" at the top of this document.

### 1.0 Before reading the table: much of today's work is not committed

`git status` shows these as untracked (never committed): `host/`, `board/dual/layout.py`, `layoutcheck.py`,
`layoutplanted.py`, `kicad/dual.kicad_pcb`, `BOM.md`, `bom.py`, `BRINGUP.md`, `bringup_check.py`,
`board/dual/pinlog/`, all seven `board/reviews/*-2026-12-10.md` (six at 15:15, then `ship-readiness`), every `sim/01..13/DUAL.md` and `dual.py`,
`sim/23_thermal_dual/`, `fpga/dual/tests/`, `fpga/dual/formal/`. The Makefile already calls several of them
(`sim/*/dual.py`, `fpga/dual/tests/test_*.py`, `board/dual/bom.py`; `Makefile` lines 4 to 8). A fresh clone
of the last commit (396fdb4) would not have them. Many tracked files (`board/dual/circuit.py`, `check.py`,
`STATUS.md`, `features.md`, `decisions.md`, lessons 17 to 20) also carry uncommitted edits.

Five more pieces of work sit on side branches, not in the main checkout. Two are finished lessons (21 and 22),
and each fails some checks on purpose. Three are FPGA fix branches saved as unverified WIP at the crash. One of
them also committed build output (two precompiled headers of about 87 MB each among 74 files) that must not be merged. Section 3
describes each branch and how to bring it in. None of the three WIP branches yet wires in `sys_ok` or the
gate-driver setup: `git show <commit>:fpga/dual/rtl/dual_top.v` still has `assign cs_drv_n = 2'b11;` at line 31
in all three.

### 1.1 Part by part

#### Power stage (two bridges of six Infineon IPB027N10N5, shunts, bulk capacitors)

- **Exists:** drawn in `board/dual/circuit.py` (block 1); placed on the board with its power copper
  (`board/dual/LAYOUT.md`, "The power copper").
- **Evidence:** lessons 01 to 13 redone on this board (`sim/NN/dual.py`, `DUAL.md`, untracked, run by
  `make check`); `sim/15_limits`: 76 A held with typical parts and a cool motor, 70 A with tolerances counted
  (`board/features.md`, table "Shown in simulation only"; `sim/05_motor_plant/DUAL.md`); 2.0 kW a channel at
  50.4 V. Lesson 21 (branch): no fault tried takes a part past its rating at up to 30 A of field weakening.
- **Limits that override the 76 A:** the bulk capacitors allow about 35 A held in both motors (`decisions.md`
  41 k; `sim/09_bus_capacitors/DUAL.md`); the motor wire pads now take 6 mm² wire, rated 54 A (`decisions.md`
  42 g); the shunts at 76 A hold the project's half-power rule only up to a 73.7 °C terminal (`decisions.md`
  42 n; `board/reviews/pins-2026-12-10.md`, P0). Lesson 23 (`sim/23_thermal_dual/README.md`, untracked): **bare,
  in still air at 40 °C, the board holds only about 23 A per channel**; 30 A all day needs a heatsink of
  2.2 °C/W or better, and no heatsink is chosen anywhere.
- **Not proven:** nothing limits the bus when a bridge is off and the battery's path is open; the FPGA must
  keep back-EMF under 58 V line to line (`circuit.py` OPEN 8; `decisions.md` 41 d). A resistive short across the
  bus is neither cleared nor seen (`board/reviews/fmea-2026-12-10.md`, H0 and H37). A shorted MOSFET with the
  motor turning cannot be stopped (FMEA H1). Phase B's back copper narrows to 2.8 mm, 32 °C rise (`LAYOUT.md`).

#### Gate drive (TI DRV8353RS, one per motor)

- **Exists:** drawn; module `fpga/dual/rtl/drv8353_cfg.v` that writes and reads back the five registers, with
  `tests/test_drv8353_cfg.py` (`fpga/dual/DRV8353.md`, sections 4 and 5).
- **Evidence:** lessons 02 and 08 on this board (`sim/02_gate_drive/DUAL.md`, `sim/08_dead_time_and_overcurrent/DUAL.md`).
- **Not proven, and a stated hazard:** `drv8353_cfg.v` is **not joined to the design**. `dual_top.v` line 31
  holds the driver's chip select high, so the driver runs on its reset settings (1 A and 2 A gate current);
  `DRV8353.md` lines 3 to 8 say the design "must not be run on a powered bridge" until the hunks of its section 6
  are in. The driver forgets its settings every time ENABLE goes low (DRV8353 p53, quoted in `DRV8353.md` 1), so
  they must be written after every stop and trip. Audit findings 9 and 10 (`board/reviews/audit-2026-12-10.md`);
  `board/reviews/lessons-dual-2026-12-10.md`, fpga-1 to fpga-3. Seven of each driver's eight capacitors are 8 to
  28 mm from their pins on the layout (`LAYOUT.md`, "Gate driver capacitors: OPEN").

#### Sensing and trips (INA240A1 amplifiers, ADS7038 converters, LM339LV comparators, trip latch)

- **Exists:** drawn, including the audit's additions: a fixed 1 kΩ / 1 nF filter for each current comparator,
  and a separate 0.1 % divider for the over-voltage comparator, trip 58.2 to 63.1 V (`decisions.md` 41 f, j).
- **Evidence:** `sim/14_closed_loop` exercises the overcurrent trip (`features.md`, block 5 row); lessons 10 and
  11 on this board; lesson 22 (branch): trip level 79.73 A with perfect parts, 74.4 to 86.1 A at the corners.
- **Not proven:** **no run of this work reaches the over-voltage trip** (`features.md`, block 5 and the "After
  the audit" row). `sim/14_closed_loop` was **not re-run** after the audit's 22 parts (same row). On a corner
  board the hardware trip can act below the 70 A the FPGA may ask for (lesson 22, branch; proposed fixes in
  `/tmp/.../scratchpad/integration_todo.md`). The FPGA answers TRIP with a ramp, not a stop (FMEA H13). The
  ADS7038's offset figure assumes a calibration `ads7038_link.v` never asks for (lesson 22 README, error-model table).

#### Supplies (12 V, 5 V, 3.3 V from the battery)

- **Evidence:** `sim/17_supplies`, 32 lines PASS (`board/STATUS.md`, Simulated row; confirmed by the claims
  review, `board/reviews/claims-2026-12-10.md`, finding 0). It found the 12 V coil saturating; fixed with a
  Bourns SRR1208 (`decisions.md` 40 a). `board/dual/check.py` part 5 adds up the loads.
- **Not proven:** **the module's running current is an allowance** (200 mA at 5 V), because no maker publishes
  it (`circuit.py` OPEN 0; `features.md` block 3 row). A failed regulator feedback puts 34 to 56 V on the 12 V
  rail or 12 V on the 5 V rail with nothing noticing (FMEA H16, H17). A 3.3 V rail that runs high is not
  detected, and every scale on the board moves with it (FMEA H18; lesson 22 README). With half the printed
  capacitance the 5 V rail dips to 3.1 V in an encoder short (`circuit.py` OPEN 13).

#### Stop line and watchdog (`RUN`, `WDT_OK`, `SYS_OK`)

- **Exists:** drawn. Since 2026-12-10 the stop crosses the isolator inverted, so the isolator's undefined band
  cannot read "run"; the 3.3 V regulator's power-good holds `RUN` low; `SYS_OK` reaches the module on J1 pin 18,
  ball G8 (`decisions.md` 40 b, c; 41 a, h).
- **Evidence:** `board/dual/check.py` part 7, the nine stop-line cases and the wrong-plug sums (`STATUS.md`,
  Checked-by row); `sim/18_can` simulates the stop line (21 lines PASS).
- **Not proven, and a stated hazard:** **the FPGA does not read `sys_ok`** (`circuit.py` `FPGA_MUST`, entry
  `sys_ok`; not in `dual_top.v`). So releasing the stop with a run command still standing restarts the bridge at
  full effort (audit findings 0 and 7; lesson 21 finding 2; `BRINGUP.md`, "What stands in the way today"). The
  pin rule would give `sys_ok` a pull-up, which would hide a broken contact (FMEA H23). `RUN`'s slow edge into
  the may-run gate breaks the gate's 10 ns/V input rule (`decisions.md` 42 r, OPEN). A 24 V wrong plug with the
  cable's 5 V absent reads "run" (`STATUS.md`, Open row). Nothing tests the stop in service after bring-up (FMEA H25).

#### CAN (TCAN1044A behind an ISO7763 isolator)

- **Evidence:** `sim/18_can`, 21 lines PASS: bus levels, timing at 1 and 2 Mbit/s, the stop line
  (`features.md`, block 7 row). Three faults found and fixed (`decisions.md` 40 b, c).
- **Not proven:** in lesson 14 the frames go straight to the FPGA's pin (`features.md`, block 7 row). The
  protocol in `fpga/dual/rtl/can_regs2.v` calls itself a placeholder, with no sequence number (`host/README.md`,
  "The protocol, in short"). The cable's 5 V and ground swapped is not survived (`decisions.md` 42 p). Nothing
  limits the cable's 5 V across boards (FMEA H29). The programming header's ground is the battery's negative
  (`decisions.md` 42 j).

#### Encoder ports (one per motor, AM26LV32E receiver, current-limited 5 V)

- **Evidence:** `sim/19_encoder_ports`, 22 lines PASS (counted 14:43; `STATUS.md`); two faults found and fixed
  (`decisions.md` 40 d to f); pull-ups changed to 2.2 kΩ (`decisions.md` 42 q).
- **Not proven:** an open-collector encoder on 2 m of cable is good to 314 kHz, too slow for the fastest motor
  with 2048 lines (`features.md`, block 8 row). No protection diode on the six signal wires (`circuit.py` OPEN 17;
  FMEA H32). The encoder's 5 V at the limit is 4.748 V against 4.75 V asked (`decisions.md` 42 s). **A dead
  encoder is not detected**, and a slow position error can reverse the torque unnoticed (`circuit.py` OPEN 11;
  lesson 21 findings 5 and 6). The motor thermistor shares the encoder plug and can be faked by an encoder
  signal (FMEA H33).

#### FPGA module and its socket (Sipeed Tang Primer 25K, Gowin GW5A-25)

- **Evidence:** all 120 pins compared with Sipeed's own schematic (`features.md`, block 2 row); socket
  placement checked against Sipeed's footprint file (`check.py` part 11) and on the board (`layoutcheck.py`
  section 4); `sim/20_module_socket`, 18 lines PASS. Start-up resistors from Gowin UG987.
- **Not proven:** the module's current (above). **It can be plugged in half a turn round** (`circuit.py` OPEN 15).
  It is listed as retired by two shops (`board/dual/BOM.md`, "What to take away" 5 and the dearest-lines table).
  5 V sits on the pin beside the module's 3.3 V (FMEA H34).

#### FPGA design (`fpga/dual/rtl`)

- **Exists:** two channels with current, speed and position control, motor identification, battery-current
  limits, field weakening, a self-checking multiplier block, and a top for the module with a 50 to 36 MHz PLL
  (`fpga/dual/README.md`).
- **Evidence:** `fpga/dual/build.py` report of 13:48: 18,028 of 23,040 logic cells (78 %), the 36 MHz clock good
  to 65.7 MHz on seed 1 (68.7 and 71.3 MHz on seeds 2 and 3); `test_cst.py`, `test_mul_dsp.py`, `test_motion.py`;
  the closed-loop lessons 14 to 16, which found 21 faults in the FPGA code, all fixed (`STATUS.md`, Simulated
  row); unit tests in `fpga/dual/tests/` (untracked). Lesson 21 (branch) records a re-run of lessons 14 to 16.
- **Room left:** at most about 1,300 more places; a trial 1,300 larger did not place (`fpga/dual/README.md`, "How
  full it can get").
- **Not proven:** **nothing has been loaded into a module**; no loader tool is chosen (README section 4). Every
  delay comes from apicula's tables, not from Gowin. Whether the PLL locks with apicula's loop-filter settings is
  not known. The multiplier blocks are untimed by nextpnr and checked only by `build.py`'s own sum and the
  on-chip self-check (README, "Not checked"). **Missing pieces the board relies on** (`circuit.py` `FPGA_MUST`;
  `integration_todo.md`): reading `sys_ok`; writing the gate drivers' registers; reading the two thermistors per
  motor; a speed bound that keeps back-EMF under 58 V; a held-current limit near 35 A. The audit's FPGA findings
  (3 to 6, 8, 11 to 13, 21 to 27, 29) are being fixed on the three WIP branches, none verified.

#### Host software (`host/motorctl`, untracked)

- **Evidence:** tested against the real Verilog of `can_regs2.v` in Verilator and the project's CAN FD reference
  (`host/README.md`, "What to take away"); a simulated board in Python.
- **Not proven:** `PythonCanTransport` has never talked to a real adapter ("UNTESTED", `host/motorctl/transport.py`;
  `BRINGUP.md` blocked table). It follows a protocol its own Verilog calls a placeholder.

#### Layout (`board/dual/kicad/dual.kicad_pcb`, untracked)

- **Exists:** 191 by 121 mm, four layers, 2 oz outside; every part placed with no overlap; power copper drawn
  and measured; signals partly routed by the project's router (`board/dual/LAYOUT.md`).
- **Evidence:** `layoutcheck.py`, 14:48 run: **50 PASS, 5 FAIL, 2 OPEN**: gate-driver capacitors too far on both
  motors, 130 rule-check errors (126 clearance, 4 board edge), 105 schematic-parity differences, **499 unrouted
  connections on 93 nets**. `layoutplanted.py`: 2 PASS, 1 FAIL (`STATUS.md` Checked-by row; `features.md`, the
  paragraph after the block table). The claims reviewer saw 48/3/2 and 3/0 at another moment
  (`board/reviews/claims-2026-12-10.md`, finding 1): the counts move as the layout is edited.
- **Not proven:** the layout lacks the audit's 22 parts (`decisions.md` 41) and decision 42's new wire-pad
  footprints (`decisions.md` 42, "Not covered"). No board maker's rules for 2 oz copper were read. The fuse has
  24 % of the copper Bel asks for (`LAYOUT.md`, "OPEN: the fuse's copper"). No test points are drawn (`BRINGUP.md`
  blocked table). `LAYOUT.md`'s "Results" section is still the literal `RESULTS_PLACEHOLDER` (line 118): the layout run in progress at the crash never wrote its results. The board file was last written at
  15:04, after `LAYOUT.md` (14:10). By then `layout.py` and `layoutcheck.py` (also 15:04) had gained the
  battery + / − marks, the open encoder jumpers with "BRIDGE FOR DIFFERENTIAL" printed, and vias under the 12 V
  regulator's pad, each with a check in `layoutcheck.py` part 4b. Nothing has run them (2.7).

#### Bill of materials (`board/dual/BOM.md`, `bom.py`, untracked)

- **Evidence:** `bom.py` **passes since 2026-12-10** (every part's rating against its net's worst voltage or
  power, `decisions.md` 42 a to e, m); 99 lines; about $224 for one board, $194 each at a hundred (`BOM.md`, Cost).
- **Not proven:** a third of the price is weak: $36 guessed (the twelve bulk capacitors, no seller found), $40
  from search summaries; LCSC prices are dated 2026-11-29 to 12-06 and cannot be refreshed on this machine
  (`BOM.md`, "How far to trust the prices"). **Zero stock at LCSC** for the gate drivers, the converters, the
  shunts and the fuse when read (`BOM.md`, dearest-lines table).

#### Bring-up plan (`board/dual/BRINGUP.md`, untracked)

- **Exists:** eight stages from "look and measure with no power" to "the limits", each with a table of expected
  readings written by `bringup_check.py` from the circuit and the FPGA source.
- **Not proven:** never used, and no board exists ("No board exists yet", line 9). `bringup_check.py`, which keeps
  those tables in step with the design, fails today and is not in `make check`
  (`board/reviews/ship-readiness-2026-12-10.md`, gap "bringup_check.py fails today"). Blocked today: stage 4 (no
  loader, no programmer), stages 5 to 8 (no `sys_ok`), stage 8 (driver registers not written, so no more than
  30 A), stages 4 to 8 (host never on a real adapter), every stage (no test points) (`BRINGUP.md`, "What stands in
  the way today").

### 1.2 The checks as a whole

`board/dual/check.py`, run on its own from 14:48 to 14:55, exited 1: **85 PASS, 6 FAIL, 11 OPEN** (`STATUS.md`,
Checked-by row). Four fails were new checks from decision 42 (f, g, i, j), since acted on in `circuit.py`. Two are
part 12, the layout.

`STATUS.md` says this is where `make check` stops. By the `Makefile`'s own order, though, it stops earlier:

- `make check` runs `sim/*/run.py`, `sim/*/dual.py` and `fpga/dual/tests/test_*.py` first.
- `fpga/dual/tests/test_can_regs2.py` fails on purpose (its docstring, "FAILS ON PURPOSE, 2026-12-10"), so the
  run stops there at the latest.
- `sim/baseline_vesc6/run.py` failed on 2026-12-09 and may stop it earlier still.
- `board/channel/check.py`, which failed 10 lines on 2026-12-09, also runs before `board/dual/check.py`.

No full `make check` log from 2026-12-10 exists (7.1; Appendix B). **Nothing was re-run after the
crash at 15:08**, by the owner's instruction, so every count above may be out of date against the files as they
now stand (`circuit.py` was last written at 15:03, after the 14:48 run).

The reviews of 2026-12-10, each finding confirmed by a second reviewer told to refute it, are the best list of
what is still wrong: the audit, 32 findings (`audit-2026-12-10.md`); the FMEA, 40 hazards (`fmea-2026-12-10.md`);
pins, 45 defects (`pins-2026-12-10.md`); footprints (`footprints-2026-12-10.md`); claims against checks
(`claims-2026-12-10.md`); lessons redone (`lessons-dual-2026-12-10.md`, 58 items). Section 2 merges them into one
register. A seventh review, `ship-readiness-2026-12-10.md` (47 gaps, written at 15:15), is summarised in 2.7. Decisions 41 and 42 record
which were fixed; the FMEA hazards are mostly not yet answered (a workflow, "fmea-responses", was writing answers
at 15:12; `STATE.md`).

Two entries of `circuit.py`'s OPEN list are stale: entry 18 still says a PLL is needed (it exists, `tang25k_top.v`), and
entry 19 says there is no layout (`STATUS.md`, Open row, notes the first; section 2, S4-04).

### 1.3 How far the board is from a first power-up

Stages 1 to 3 of `BRINGUP.md` (look, first low-voltage power with no module, the stop line and watchdog with a
meter) need no FPGA code at all, so the first power-up is gated by the board, not by the logic: the layout must
take in the audit's 22 parts and decision 42's footprints, reach zero unrouted connections, zero rule-check
errors and zero parity differences, gain test points, and settle the fuse copper and 2 oz rules
(`LAYOUT.md`; `STATUS.md`). Then `make check` must pass, the owner must review the files before anything is sent
for fabrication (CLAUDE.md, "always"), and parts with no stock at LCSC and a module two shops list as retired must
be found (`BOM.md`). Stage 4 onward, the first time the FPGA touches the board, also needs an open-source loader
chosen with the owner's permission, the gate-driver setup and `sys_ok` wired into the design and the WIP fix
branches verified and merged (`fpga/dual/DRV8353.md` 6; `circuit.py` `FPGA_MUST`; `BRINGUP.md`). First current
in a motor (stage 6) additionally needs, off the board, a battery-terminal fuse rated to break 1206 A or more, a
pre-charge step and a chosen switch and plug (`decisions.md` 41 b, e; `circuit.py` OPEN 7, 10, 14), and, for
anything above about 23 A held, a heatsink nobody has chosen yet (`sim/23_thermal_dual/README.md`). Plainly:
the design work is broad and heavily checked on paper, but a first power-up is at least one finished layout,
one fabrication run and one parts order away, and a first motor turning is further still.

---

## 2. Today's findings in one register (2026-12-10)

**What to take away.** Six reviews and two new lessons were written on 2026-12-10. Between them they found
256 faults. Once the same fault found by several reviews is counted once, there are **104 rows** below. Of those:

- **18 are fixed in the main checkout.** None of these is committed yet. `git status` shows `board/decisions.md`,
  `board/dual/circuit.py`, the lessons' files and the Makefile as modified.
- **19 are fixed on one of three unmerged branches.** All three are commits marked "WIP: stopped by a machine
  crash at 15:08; unverified". None of these fixes has been run since.
- **12 are assigned but not finished.** Most are listed in the session's integration notes (`integration_todo.md`).
- **55 are not fixed.** 15 of them are written down as OPEN lines or as limits the owner has to decide. 40 have had
  nothing done to them yet.

A row that is only partly done is counted under its main status, and the Status column says what is missing.

The most serious ones still open are mostly from the failure-mode review (FMEA). That review asked what happens
when **one** part, solder joint or wire fails. On this board a single such fault can silently defeat the stop line
or the hardware over-current trip, or leave a short across the battery that nothing switches off (rows S1-12 to
S1-20). None of the FMEA's 40 hazards has had a change made yet. A workflow that answers them (`fmea-responses`)
was still running when this was written (`STATE.md`, 15:12 update).

### 2.1 Severity, and the totals

The reviews each used their own labels, so this register uses one scale for all of them:

| Class | Meaning | Rows |
|---|---|---|
| **S1 Safety** | Someone could be hurt, a fire could start, the motor could run when it should not, or a stop could fail to happen | 20 |
| **S2 Damage or will not work** | Parts are destroyed, or the board or a feature does not work | 26 |
| **S3 Marginal** | Outside a datasheet rating or a stated margin. Probably works, but nothing guarantees it | 30 |
| **S4 Check or record** | A check that cannot fail, a wrong or stale number, a missing log entry. No effect on the hardware by itself | 17 |
| **S5 Minor** | Footprint markings, descriptions, land sizes | 11 |

Totals by status:

| | Fixed, main checkout | Fixed, unmerged branch | Assigned, unfinished | Open: owner decides | Open: nothing done | Rows |
|---|---|---|---|---|---|---|
| S1 | 0 | 6 | 3 | 1 | 10 | 20 |
| S2 | 3 | 2 | 5 | 2 | 14 | 26 |
| S3 | 4 | 9 | 3 | 10 | 4 | 30 |
| S4 | 8 | 2 | 1 | 0 | 6 | 17 |
| S5 | 3 | 0 | 0 | 2 | 6 | 11 |
| **All** | **18** | **19** | **12** | **15** | **40** | **104** |

How many faults each source raised:

| Source | Faults | Labels used by that source |
|---|---|---|
| A: audit (`board/reviews/audit-2026-12-10.md`) | 32 (0 to 31) | safety, damage, broken, marginal, check-meaningless |
| C: claims-to-checks (`board/reviews/claims-2026-12-10.md`) | 45 (0 to 44) | stale-number, wrong-number, check-cannot-fail, claim-without-check, tolerance-hides-error |
| F: failure modes, FMEA (`board/reviews/fmea-2026-12-10.md`) | 40 (H0 to H39) | by circuit block |
| FP: footprints (`board/reviews/footprints-2026-12-10.md`) | 26 (1 to 26) | board-will-not-work, assembly-risk, minor |
| L: lessons re-run on the two-channel board (`board/reviews/lessons-dual-2026-12-10.md`) | 58 (1 circuit, 16 fpga, 25 docs-or-check, 16 owner-decision) | by kind |
| P: pin-by-pin against datasheets (`board/reviews/pins-2026-12-10.md`; per-part tables in `board/dual/pinlog/`) | 45 (P0 to P44) | out-of-spec, minor |
| L21: lesson 21, faults at speed (`sim/21_faults/README.md` on branch `worktree-agent-a5f06cdf5fdd45424`) | 6 numbered, plus proposals F and G | — |
| L22: lesson 22, real part tolerances (`sim/22_tolerances/README.md` on branch `worktree-agent-aaabf56e3ba05300d`) | 4 numbered, plus 3 to settle | — |
| **Total** | **256** | |

#### Words used in the tables

- **The three unmerged fix branches** (section 3 describes them in full). Each starts with a copy of the main
  checkout's uncommitted state (a "baseline" commit), with one WIP commit on top. To merge one, take
  `git diff <baseline>..<WIP>`.
  - **BR-ID** = branch `worktree-agent-ad96181e54eda64b9`, baseline `f4737f8`, WIP `b23b4da`. Fixes
    `identify.v`, the block that measures the motor. Its test is `fpga/dual/tests/test_identify_audit.py`
    (audit findings 11, 13, 21, 22, 29).
  - **BR-PROT** = branch `worktree-agent-aa80f6f69bc6162e8`, baseline `bf40f52`, WIP `f8a60cf`. Fixes the
    protection code in `channel_core.v`, `motion.v` and `fpga/trial/rtl/safety.v`. Its test is
    `fpga/dual/tests/test_protection_audit.py` (audit findings 3, 4, 5, 6, 8, 23, 26, 27, plus C_LATE), with new
    lines in `sim/15_limits` part 7.
  - **BR-TOP** = branch `worktree-agent-a67312b2bbf4fd166`, baseline `12d633c`, WIP `ca6150a`. Changes
    `tang25k_top.v` (the PLL reset), `ads7038_link.v`, `can_regs2.v`, `build.py` and the new `pin_check.py`,
    `make_cst.py`, `test_cst.py` and `POWERUP.md`. Its tests are `tests/test_pll_reset.py`,
    `test_ads7038_filter_change.py` and `test_build_pins.py`. **It also commits build outputs** (772,337
    lines under `sim/14_closed_loop/build/` and `fpga/dual/build/`). Leave those out when merging.
- **Lesson 21 and lesson 22 branches.** These are finished lessons, not fixes. Lesson 21 is commits `9e5d01e` and
  `2175c2e`; lesson 22 is `cd12634`. Both change `sim/14_closed_loop/sim.cpp`, and lesson 22 also changes
  `rig.py`.
- **integration_todo** = the integration list, copied in Appendix A. **OPEN list**: see "Words used throughout".
- **D41x / D42x** = `board/decisions.md` entry 41 or 42, row x.
- **Status words.** FIXED-MAIN: done in the main checkout (uncommitted). FIXED-BR: done on an unmerged branch,
  unverified. ASSIGNED: someone was given it and did not finish. OWNER: written down as OPEN or as a limit, and
  waiting for the owner to decide. OPEN: nothing done yet.
- **Proposed fixes are the reviewers' proposals.** No new datasheet was read for this register. Where a fix
  names a part (for example a BZX84C5V1 or an SN74LVC1G11), that part's own datasheet still has to be read
  before the fix is accepted.

---

### 2.2 S1: Safety (20)

| ID | Subsystem | Finding | Found by | Status | Proposed fix |
|---|---|---|---|---|---|
| S1-01 | Stop line / FPGA | The stop line or the watchdog can cut the bridge without the FPGA knowing. The loop keeps winding up, and when the stop is released the motor gets full voltage and the bridge starts again by itself | A0, A7, L21 #2 (B) | Circuit side FIXED-MAIN: `SYS_OK_R` goes to J1 pin 18 through 1 kΩ (D41a). FPGA side ASSIGNED: integration_todo "sys_ok input". BR-TOP's `make_cst.PENDING` prints `sys_ok` as OPEN, and BR-PROT's test says "findings 0/7 ... not done" | Latch `sys_ok` low in the same way as `tripped`, so only clear-faults plus a new run command restarts. Optionally AND `SYS_OK` into the trip gates' B inputs, for a 0.2 µs cut (L21 B) |
| S1-02 | Stop line / FPGA pins | `sys_ok` will be given the FPGA's internal pull-UP by the constraint generator's rule. A broken R158 or a bad socket contact then reads "run" and hides every stop | F H23 | ASSIGNED: integration_todo ("H23: sys_ok must get a pull-DOWN") | `PULL_MODE=DOWN` for `sys_ok` in `make_cst.py`, plus a `test_cst.py` case that fails if it is pulled up |
| S1-03 | Module socket | An open or intermittent FPGA_EN contact cuts a channel's ENABLE without the FPGA knowing. This brings back audit finding 7 through the socket, and the SYS_OK fix does not see it | F H35 | OPEN | Read each channel's real enable back: `M1_EN` and `M2_EN` to J12 pins 20 and 22 through 1 kΩ. If the FPGA is running and awake but reads EN low, go to OFF and latch the fault |
| S1-04 | FPGA protection | A stop never switches the bridge off while the loop's voltage is saturated for a reason other than speed (for example, no motor connected). `fast` latches, and clear-faults and loss of the link do nothing | A3 | FIXED-BR (BR-PROT: cases F3a to F3c; a 2 s backstop sets status bit 12; `sim/15_limits/README.md` part 7) | As done on the branch: a braking stop needs the rotor to be turning, and lasts 2 s at most |
| S1-05 | FPGA protection | The FPGA answers the board's hardware TRIP with a ramp or the brake-first path, not a stop. If the latch's output side fails, the bridge keeps switching. After a trip above base speed, clear-faults is refused until the motor has coasted down. A TRIP_OK track bridged to FPGA_EN shows nothing until a trip | F H13, F H12, L21 #4 (D), L owner-decision-16 | ASSIGNED: integration_todo ("H13" and lesson 21's `.fast(fast && !t2 && nf2)`). BR-PROT adds a `halt` input to `safety.v`, but uses it only for nFAULT and the time-outs, not for TRIP | When `t2` is set, go straight to OFF using `halt`. Set `fpga_en = run && !t2` and gate pwm3 with `!t2`. Add a 100 kΩ pull-down at the far end of TRIP_OK |
| S1-06 | FPGA current limit | The winding current limit (register 32) holds only iq. The d current, field weakening's own maximum and the identification test current can all go past `i_max` | A4, A22 | FIXED-BR (BR-PROT cases F4a to F4d; BR-ID finding 22) | As done on the branches: clip d to ±`i_max` first, then q to what is left |
| S1-07 | FPGA position and speed loops | Speed and position modes run away when the sensor counts backwards (`dir = 1`): `motion.v` ignored `dir` | A5 | FIXED-BR (BR-PROT, `motion.v`, cases F5a to F5c) | As done on the branch |
| S1-08 | FPGA encoder | The encoder's Z (index) pulse zeroes the count in the middle of a run, so the commutation angle and the position jump | A6 | FIXED-BR (BR-PROT, case F6; status bit 14) | Z no longer zeroes the count; it only sets a status bit |
| S1-09 | FPGA gate-driver faults | The driver's nFAULT signal is not latched (the board restarts into the fault). With field weakening the stop's ramp never ends. The board may never start during the driver's wake-up | A8 | FIXED-BR (BR-PROT cases F8a to F8c; status bit 11. Ignoring nFAULT during tWAKE is UNVERIFIED: the datasheet is silent on it) | As done on the branch |
| S1-10 | FPGA sensors | A dead or unplugged encoder is not detected, so the motor is held at full current standing still. A sensor that fails at low speed, or drifts slowly (400 counts over 20 ms), reverses the torque without being noticed | A27 (encoder part), L21 #5, L21 #6, OPEN list | Partly FIXED-BR: BR-PROT's status bit 13 trips on 20.6 A or more with no count for 2 s (its figures are marked PLACEHOLDERS). Failure at low speed and slow drift are OPEN | Compare `vq − ff` and `vd` with a limit over several periods, and set `fault_sense` (L21 E) |
| S1-11 | Battery entry | No battery can meet both the board's own battery requirement and the fuse's 1000 A breaking limit. The 100 A fuse is sure of only 83 A on a warm board, under the 95 A the two channels take at their corner. That 95 A is 2 × 47 A worked by hand, not simulated | A2, C9 | OWNER: D41b (a fuse at the battery is REQUIRED, off the board); OPEN list; correction in `decisions.md` line 1172 | A fuse at the battery terminals; the owner sets the battery's figures. See also S1-12 |
| S1-12 | Bus capacitors | A resistive short across the bus (a cracked 2.2 µF 1210 capacitor, or a leaking bulk can) is never cleared and never seen: a fire on the board | F H0, F H6, F H37 | OPEN | Bus ceramics that fail open (two in series, or soft-termination parts). A layout rule keeping them away from edges, holes and wire pads. A battery-current reading compared with the loop's own estimate (H37 a) |
| S1-13 | Power stage | A shorted MOSFET with the motor turning: nothing on the board can stop the motor's short-circuit current | F H1 | OPEN | Write it down for the builder (`features.md`, BRINGUP). Add a bridge test before each start in the FPGA. Consider switching on all three FETs on the shorted side |
| S1-14 | Gate driver | The gate driver is a single point of failure for every stop path, and its short-circuit (VDS) monitor is never shown working or even set up | F H8, L21 G | OPEN (depends on S2-01) | Record it in the OPEN list. Add an FPGA fault for current seen while enable is off. Configure the VDS monitor once S2-01 is done |
| S1-15 | Over-current trip | One open resistor (R43/R92, 18.7 kΩ) stops all six of a channel's comparators from ever switching. A pin bridge on U19/U40 holds the latch untripped. Both are silent | F H9, F H10 | OPEN | Read OC_HI_REF and OC_LO_REF back on spare converter inputs and refuse to run if either is wrong. Inject a test trip at start-up |
| S1-16 | Stop line | A single fault can defeat the stop line: 5 V bridged to U53's PG pin holds RUN high | F H19 | OPEN | Take PG off RUN and give it its own input on the may-run gate (a three-input AND such as SN74LVC1G11). Ties in with S3-06 |
| S1-17 | Stop line | One open resistor at the stop wire's input (R103, R102 or U54 pin 2) leaves the input floating, and the diode's leakage pulls it toward "run" | F H20, F H27 | OPEN | A second pull-down from RUN_F to GND_F (22 to 47 kΩ, worked in H20 and H27) |
| S1-18 | Stop line | A clamp that fails short (D2 or the BAS16) reads "run" on every board on the cable. Battery-side nets (RUN, WDT_OK, SYS_OK, the gates' 2B inputs) have no defined level when their driver opens. CANL sits next to the stop wire (GH pins 4 and 5) | F H21, F H26, F H22, F H28 | OPEN | Clamp toward GND_F. Pull-downs wherever low means stop. Re-order the CAN connector so the stop wire's only neighbour is GND_F |
| S1-19 | Stop line / watchdog | The watchdog can fail silently (R99 open, U43 stuck), and a stop chain stuck at "run" is found at most once, by bring-up stage 3 | F H24, F H25 | OPEN | An FPGA self-test at each start (withhold the kicks for 2 ms). Arming: accept run only after the FPGA has seen `sys_ok` go low and then high |
| S1-20 | Module | A module carrying any design but ours can drive every pin in the gate chain. The only safeguard is a bring-up step for the first board | F H36 | OPEN | The first time a module is powered, keep the cable side unpowered. The host refuses to send run unless the design's identity register matches |

### 2.3 S2: Damage or will not work (26)

| ID | Subsystem | Finding | Found by | Status | Proposed fix |
|---|---|---|---|---|---|
| S2-01 | Gate driver setup | The FPGA never writes the DRV8353's registers, so the driver runs on its reset values. IDRIVE (gate current) is 1 A on and 2 A off: 197 V simulated at turn-off on a 100 V MOSFET, assuming 10 nH of loop inductance, and a possible gate bump. The power-up VDS level is reset too. The registers are wiped again whenever ENABLE is low for 1 ms, which happens on every stop | A9, A10, L fpga-1, fpga-2, fpga-3, fpga-4, fpga-6, fpga-7, fpga-10 | ASSIGNED: `drv8353_cfg.v` is in commit 396fdb4 but not wired in. The pieces still to add are listed in `fpga/dual/DRV8353.md` section 6 and in integration_todo item 1 | Wire `drv8353_cfg` in, and rewrite the registers after every time ENABLE goes low. The owner picks IDRIVE. It is a trade. At 76 A, 0.3 A raises the switching heat per MOSFET from 1.85 to 8.2 W by lesson 02's sum, or from 3.2 to 12.5 W by lesson 06's. The two sums are not reconciled (L owner-decision-4, owner-decision-8; section 4, B4) |
| S2-02 | Back-EMF over the bus | Field weakening has no speed limit. With the bridge off and the battery's path open, the MOSFETs' diodes charge the bus to the motor's own voltage: 60 to 80 V above about 16,300 rpm (the audit's back-EMF figure; on the bus, after two diode drops, 60.3 V comes at 16,650 rpm: section 4, A1), on 80 V parts, with only a 5 W surge diode to hold it. Past about 17,800 rpm that diode cannot hold it | A12, A20, L21 #1 (A) | Circuit side OWNER: D41d, "back-EMF under 58 V", OPEN list. FPGA side ASSIGNED: integration_todo "speed bound" | A speed ceiling in `channel_core.v`: compare `ff` (speed × flux) with a new register limit. A motor driven from outside is not covered except by a brake resistor or clamp |
| S2-03 | FPGA identify | RAMP2 raises the open-loop voltage with no V_MAX limit, until it wraps to full negative | A11 | FIXED-BR (BR-ID) | As done on the branch |
| S2-04 | FPGA identify | RAMP2, SET2, STEP and ROT1 have no timeout. The test current is held for ever, and identification locks up for both channels | A13 | FIXED-BR (BR-ID: flag 8, TIMEOUT) | As done on the branch |
| S2-05 | Battery plug-in | The driver's VDRAIN pin allows at most 2 V/µs. Plugging in with no pre-charge can exceed that and ring the bus past 80 V. The pre-charge requirement can be met on paper and still give a plug-in with no pre-charge | A15, F H38, C8 | OWNER: D41e (pre-charge REQUIRED, off the board); correction under D41 "Corrections, row e". H38 OPEN | Rewrite the requirement: pre-charge through 1 to about 15 Ω, hold at least 5 RC, at every contact that closes (H38) |
| S2-06 | Over-voltage trip | The trip level was a typed constant, not worked from the resistors. The comparator read the bus through a 317 µs filter, 8 to 14 V late on a rising bus | A28, A31 (lessons 04 and 13, per D42) | FIXED-MAIN: D41j gives it its own 3.2 µs divider with 0.1 % parts, 58.2 to 63.1 V | Done |
| S2-07 | Over-voltage trip | One open or short in the over-voltage path silently removes that channel's trip. An open R151/R157 drives the LM339LV's input far past its 6 V rating, and the same package holds phase C's current comparators | F H14, F H15 | OPEN | A second over-voltage trip in the FPGA, from its own bus reading. A clamp on OV_SENSE (the FMEA proposes a BZX84C5V1, which costs about 0.27 % of the level) |
| S2-08 | Bus reading | The FPGA's bus reading (`M<n>_VBUS_SENSE`, 100 nF) is slow. With both channels braking at 60 A and the battery lost, the bus reaches 74.2 V; with 10 nF it would stop at 66.7 V | L21 F | ASSIGNED as a proposal (integration_todo "VBUS_SENSE cap 100n->10n") | Change to 10 nF, after checking what the ADS7038's input needs from its source |
| S2-09 | Wire pads | The motor pads took 2.5 mm² wire, rated 32 A, against 60 A continuous. The battery pads now take 6 mm² (54 A), against the 61.7 to 95 A the board draws | FP1, F H39 | Partly FIXED-MAIN: D42g moves all eight pads to 6 mm² (54 A). The layout still has the old footprints. H39 is OPEN | Size the battery lead for the current the owner allows all day (10 mm² or 16 mm²) and give it a lug or bolt, or hold register 30 under the lead's rating |
| S2-10 | Fuse copper | The fuse's copper is below the maker's minimum (Bel asks for 6 oz, 33 mm wide) | FP26 | OPEN (`board/dual/LAYOUT.md` line 86) | Wider or heavier copper at the fuse, in the layout |
| S2-11 | Battery entry | A reversed battery destroys the board, and there is no + / − marking at the battery pads | FP24, OPEN list | OPEN (the marking was added to `layout.py` by 15:04, not yet run: 2.7) | Silkscreen marking. The owner decides on reverse protection (the battery switch and plug are off the board) |
| S2-12 | Programming port | The programming header's ground is the battery's negative, so a programmer joins the computer's ground to the battery. There is no ESD array and no capacitor at its reference pin (both are in Gowin's reference circuit) | FP20, P43 | OWNER: D42j, OPEN list. P43 OPEN | A USB isolator off the board, or programme only with nothing else earthed. Add Gowin's ESD array |
| S2-13 | FPGA start | A motor that is still turning cannot be started again: the zero-current measurement drives all three legs alike, which shorts the turning motor, and the run trips within about 60 µs (63 µs in the README's table) | L21 #3 (C) | ASSIGNED: integration_todo ("run into turning motor") | If the encoder moved during wake-up, skip the measurement and keep the last zeros (the `moved` change in L21 C, around `channel_core.v` line 270; not tried) |
| S2-14 | FPGA sensing | A current amplifier that goes blind reaches 145 A at 60 A before the other comparators act. The three-currents check waits 16 periods (`SENSE_N`, a PLACEHOLDER). A step in the bus voltage ends in an over-current trip, because there is no bus feed-forward | L21 G, L22 (SENSE_LIMIT) | OPEN | Feed forward the bus reading (register 28). Set `SENSE_LIMIT` to 6.4 A (1271 in FPGA units) and keep 16 periods (L22). Set up the VDS monitor (S2-01) |
| S2-15 | Supplies | If a regulator loses its feedback: 34 to 56 V appears on the 12 V rail (U51), or about 12 V on the 5 V rail (U52). A 3.3 V rail that runs high is not detected, so the trips move up and the module's I/O gets 5 V | F H16, F H17, F H18 | OPEN | A supervisor or crowbar with a fuse or PTC on each rail. Add an over-voltage term to the rail-good signal |
| S2-16 | MOSFETs | No gate-source resistor at any MOSFET: an open gate floats, is turned on by the other FET's edges, and causes shoot-through | F H2 | OPEN | 12 resistors, 10 to 100 kΩ, at the FETs' own pins. The value is a design decision with no reference |
| S2-17 | MOSFETs | An open source or drain on one FET drives the phase to −50 V or +105 V by avalanche every period, past SHx's and the INA240's ratings. The VDS monitor cannot see it | F H3 | OPEN | First a small ngspice case with a hand figure. Then a bridge test before start, and a check of phase voltage against command while running |
| S2-18 | Gate driver | One open joint on SHx or GLx leaves a gate with no path to turn it off. Neighbouring-pin bridges put the bus on low-voltage parts: VIN-VCC (pins 43 and 44), and possibly VGLS-CPL | F H4, F H5 | OPEN | Rate CVCC (C21, C80) at 100 V. First driver wake-up at the lowest allowed bus voltage. Inspect the QFN joints |
| S2-19 | Gate driver | An open nFAULT joint, or nFAULT stuck at the rail, hides every driver fault from the FPGA | F H7 | OPEN (needs S2-01) | Read register 0 over SPI every few ms and compare its FAULT bit with the pin |
| S2-20 | Comparators | Neighbouring comparator pins carry two different phases' trip nodes (U16 and U17, pins 7 and 8) | F H11 | OPEN | Reorder the comparator inputs so pins 7 and 8 carry the same node. No parts change |
| S2-21 | CAN cable | Nothing limits the cable's 5 V: one shorted part shorts every node. The CAN ESD diode (24 V working) and the chip (58 V) are below the 60.3 V battery, so a CAN wire touching battery+ conducts battery current | F H29, F H30, P28, P29 | OPEN | A fuse or PTC on the board's +5V_F, and REQUIRED_OFF_BOARD wording for the cable source. Either decide CAN wiring is kept apart from battery wiring, or use protection above 60 V |
| S2-22 | Encoder ports | Phase or bus voltage on the encoder supply pin reaches +5V and takes out both channels' logic. On a signal pin it destroys the receiver, whose outputs reach the FPGA with no series resistor | F H31, F H32, OPEN list ("six encoder wires have no protection diode") | OPEN | A protection switch rated for the bus on pin 1. Series resistors and clamps sized for 60 V, or an off-board requirement to keep the cables apart |
| S2-23 | Thermistor | An encoder signal can fake the motor-temperature reading silently, with a plausible value | F H33 | OPEN | Swap pins 9 and 10, so that the thermistor's only neighbour is ground |
| S2-24 | Module socket | MOD_3V3 (J13 pin 50) is next to +5V (pin 52). One bridge puts 5 V on the module's 3.3 V rail, and no bring-up step looks for it | F H34 | OPEN | Bring-up stage 1 and 2 rows that measure MOD_3V3 against +5V |
| S2-25 | Trip margin | The hardware trip can act below the FPGA's own current limit. On the lowest-tolerance board, 70 A plus field weakening reaches 78.5 A against a trip at 77.6 A, and that board tripped. At 76 A the margin is 0.2 A at worst, and the edge disturbance alone can trip it | L22 #1, L owner-decision-2, owner-decision-9, owner-decision-10 | ASSIGNED: integration_todo (lesson 22) | Middle trip resistor 18.7 k → 20.5 k (83.5 A nominal; worked by hand only, not simulated), or a default `i_max` of 66 A |
| S2-26 | Encoder jumpers | The six end-resistor jumpers were made as delivered. With the 4.7 nF of D40, a single-ended encoder then read edges 4.8 to 13.8 µs late and lost counts at speed | A1 | FIXED-MAIN (D41c: open as delivered). The layout still differs (S5-06) | Done |

### 2.4 S3: Marginal (30)

| ID | Subsystem | Finding | Found by | Status | Proposed fix |
|---|---|---|---|---|---|
| S3-01 | Bus capacitors | The bulk capacitors allow about 35 A held in both motors, but the FPGA holds up to 70 A with no time limit. Both channels' PWM counters start together, so their ripple currents add in full | A14, L owner-decision-6, owner-decision-7 | OWNER: D41k, OPEN list. FPGA fold-back ASSIGNED (integration_todo) | Fold the held current back to about 35 A, or a time limit; optionally offset the two channels' PWM by half a period |
| S3-02 | Current sensing | The hardware over-current trip sat behind the FPGA's switchable filter, 11 µs late in the slow setting | A16 | FIXED-MAIN: D41f gives each comparator its own 1 kΩ and 1 nF | Done |
| S3-03 | Phase filter | With the switch open, the filter capacitor's far end was driven below ground every cycle. The 100 kΩ keep-charged resistor took 3.08 % off the phase reading | A17, L owner-decision-11 | FIXED-MAIN: D41g (rewired), D42f (100 kΩ → 1 MΩ) | Done |
| S3-04 | Current filter | The 100 kΩ across the current-filter switch makes the fast setting read about 1 % low above 105 Hz | L owner-decision-12, docs-or-check-10 | OWNER (a known cost; no change proposed) | Accept it, or a smaller filter capacitor |
| S3-05 | Stop line | Battery-side 3.3 V between 1.7 and 2.25 V: the isolator's outputs are undetermined there, while the gates after it still work | A18 | FIXED-MAIN: D41h (the regulator's PG holds RUN low) | Done. Its follow-on problems are S1-16 and S3-06 |
| S3-06 | Stop line | Because of the D41h fix, RUN reaches the may-run gate U44 through 10 kΩ. Its edge is 12 to 31 ns/V, against the gate's 10 ns/V limit, so SYS_OK may chatter | P4, P9 | OWNER: D42r, OPEN list | Accept the edge, or a Schmitt buffer with audit 18's sum redone, or a may-run gate with Schmitt inputs and PG on its own input |
| S3-07 | CAN | The CAN transmit line is undefined while 3.3 V passes through 1.7 to 2.25 V, so the board can put dominant bits on the shared bus | P25 | OPEN | Hold TXD high during the band. The circuit is to be chosen |
| S3-08 | 5 V regulator | Its capacitors had no dielectric named. Two 22 µF capacitors were taken out for a reason that does not hold: lesson 17's hand figure fixed the loop's crossover frequency, which actually changes with the capacitance. With half the printed capacitance, the 5 V rail falls to 3.1 V in a slow encoder short | A19, C6 | Partly FIXED-MAIN: D41i (value strings) and the D41 correction of row i. The curve is OPEN (OPEN list). Restoring the capacitors is the owner's call | Put the two 22 µF back. The audit's verifier estimates this closes the OPEN item (rail about 3.8 V), but that has not been run |
| S3-09 | FPGA identify | `waiting` is not cleared when a run is abandoned, so the next run skips the rotor-settling wait | A21 | FIXED-BR (BR-ID) | As done on the branch |
| S3-10 | FPGA field weakening | Writing aux[15:8] = 0 removes field weakening in one clock, defeating "a stop above base speed brakes first" | A23 | FIXED-BR (BR-PROT cases F23a and F23b) | As done on the branch |
| S3-11 | FPGA converter link | After a filter change, the link raises "done" with phase A in the phase-C register and phase B in the bus register | A24 | FIXED-BR (BR-TOP, `test_ads7038_filter_change.py`) | As done on the branch |
| S3-12 | FPGA clock | The PLL's reset is tied low, but Gowin says a PLL that started on an unstable clock must be reset (UG306 p74) | A25 | FIXED-BR (BR-TOP: if LOCK is not seen for 21 ms, reset is pulsed; `test_pll_reset.py`) | As done on the branch. Whether the PLL locks on real hardware is still unknown |
| S3-13 | FPGA speed loop | The speed loop's sum always rounds down, so small positive errors are never integrated and small negative ones always are | A26 | FIXED-BR (BR-PROT, `motion.v`, the `rem` remainder) | As done on the branch |
| S3-14 | FPGA sensing | Phase C is assumed to be read 27 clocks (5.3 µs) late, but it is read 71 clocks (1.97 µs) after A and B | L fpga-11 | FIXED-BR (BR-PROT, case CL) | As done on the branch |
| S3-15 | FPGA sensing | `SAMPLE_LAG` (58 clocks) suits only the fast filter: the slow setting reads up to 3.44 A out at 11,000 rpm. It also leaves out half the dead time, and above 79.5 % duty the sample sits in the edge disturbance | L fpga-8, fpga-9, docs-or-check-11 | ASSIGNED (integration_todo, about 292 clocks for the slow filter) | A second lag value, chosen by aux[0] |
| S3-16 | FPGA PWM | One-clock (27.8 ns) on-pulses reach the pins. The dead-time counter is 8 bits, so DEAD above 255 is silently cut | L fpga-12, fpga-13 | ASSIGNED (integration_todo) | Clamp the compare value away from 0 and HALF. Add an elaboration error if DEAD > 255 |
| S3-17 | FPGA safety | `safety.v` `hits` wraps from 15 to 0 in OFF, so a start can run 2 or 3 periods before the trip instead of 1 | L fpga-14 | FIXED-BR (BR-PROT, `fpga/trial/rtl/safety.v`: the count stops at 15) | As done on the branch |
| S3-18 | FPGA CAN | A second read of a channel overwrites the single reply store, so the first read is never answered | L fpga-15 | FIXED-BR (BR-TOP, `can_regs2.v` read queue) | As done on the branch |
| S3-19 | FPGA motion | `motion.v` reads `mode` twice, 67 clocks apart, so a mode change in between feeds the position error to the speed formula | L fpga-16 | FIXED-BR (BR-PROT, `mode_u`) | As done on the branch |
| S3-20 | Current limit | Nothing ties the current limit to the motor's inductance: 70 A needs at least 12.9 µH per winding at 60.3 V | L owner-decision-1 | OWNER (integration_todo "register 32 cap vs inductance") | Cap register 32 after identification |
| S3-21 | Dead time / heat | The datasheet does not say how the driver's own dead time combines with the FPGA's 417 ns. The frame is assumed to be at 50 °C (76 A needs it under 60 °C). A motor of more than about 131 mΩ passes 125 °C | L owner-decision-3, owner-decision-5, docs-or-check-4 | OWNER | The owner states the frame temperature. Document 76 A as conditional on it |
| S3-22 | Shunt | The shunt's 6 W rating applies at a 70 °C terminal and falls to 0 W at 170 °C. At an assumed 82 °C terminal, 76 A uses 54.7 % of it. The trip error budget leaves out the shunt's TCR and tap position | P0, P10 | OWNER: D42n (`bom.py` now derates the shunt), OPEN list. P10 OPEN | Wider copper on phase B, a 10 W shunt, or a lower held current. Add TCR to the budget |
| S3-23 | Converters | While +3V3 starts, the converter inputs sit one diode above AVDD (0.54 mA), over the AVDD + 0.3 V rating for a few ms | P2 | OWNER: D42o (accepted), OPEN list | A low-leakage Schottky to +3V3_ADC |
| S3-24 | Layout: decoupling | Decoupling capacitors and regulator parts are 5 to 40 mm from their pins (driver, enable gates, encoder receivers, LM5164, TPS62933, analog switches, comparators, inverters, watchdog, U44, isolator, TPS2553). `layoutcheck.py` says they are at the pin | P3, P6, P7, P8, P11, P15, P18, P22, P23, P26, P32 | OPEN (layout: `board/dual/LAYOUT.md` line 101, "Gate driver capacitors: OPEN") | Place each against its pin, and make `layoutcheck.py` measure distance to the pin |
| S3-25 | Layout: other | The VDS reference (SPx) and VDRAIN have no dedicated trace to the MOSFETs. The ESD and TPD diodes are 18 to 25 mm from the connectors, with no placement rule. The HSOP exposed pad has no thermal vias. The SMB surge ratings assume 5 × 5 mm of copper | P1, P30, P39, FP14, FP23 | OPEN (layout) | Kelvin traces for the VDS reference, layout rules with planted tests, vias under the exposed pad |
| S3-26 | CAN cable | A cable with its 5 V and ground swapped reverse-biases the far-side chips. Nothing keeps them above their −0.5 V and −0.3 V limits | P5 | OWNER: D42p, OPEN list | Reverse blocking on +5V_F |
| S3-27 | Encoder supply | At the switch's 610 mA limit the encoder gets 4.748 V, against 4.75 V asked. The current-limit figures leave out the ILIM resistor's 1 % | C32, P31 | OWNER: D42s, OPEN list. P31 OPEN | 0.22 Ω with 4.75 V treated as typical, a higher 5 V set point, or a lower limit |
| S3-28 | Logic rails | Between 1.5 and 1.65 V the enable gates are below their operating minimum, while the driver already reads 1.5 V as high. The stop wire has no static protection. Encoder receiver 1 can back-drive FPGA bank 5. TLV62569 PG has no source for its claim, and SW may exceed VIN + 0.3 V. The BAS16's cold forward voltage is not guaranteed. The bank supplies have no ferrite beads. Worst-case +3V3 leaves only 25 mV to VCCIO's maximum. A trip latch set while the FPGA is not running blocks run, and the status word gives no reason | P14, P17, P33, P35, P38, P41, P42, P19 | OPEN | One by one, as in the pin review (`board/reviews/pins-2026-12-10.md`) |
| S3-29 | Tolerances | The 3.3 V rail is −3.1 % / +4.3 % and every scale assumes exactly 3.3 V. The back-EMF constant is off by 6.1 % on one servo board. The inductance of the 16 µH motor is −14.7 % on one board in 12. The ADS7038's CAL bit is never set | L22 #2, L22 #3, L22 (CAL) | ASSIGNED (integration_todo: 0.1 % rail feedback resistors, more identify steps, CAL) | 0.1 % resistors in the TLV62569 feedback and the bus divider, 8× the identify steps, and set CAL at start-up |
| S3-30 | Bus / INA240 / supply | The SMBJ58A holds 93.6 V at 6.4 A, above the INA240's 90 V. The Sipeed Tang Primer 25K is listed as retired by two sellers, and LCSC had no stock of DRV8353RSRGZR, ADS7038IRTER, the shunt, LM5164DDAR or the fuse | L docs-or-check-12, owner-decision-14, owner-decision-15 | OWNER (note only, and supply) | Confirm supply with Sipeed and other sellers. Note the INA240 margin |

### 2.5 S4: Checks and records (17)

| ID | Subsystem | Finding | Found by | Status | Proposed fix |
|---|---|---|---|---|---|
| S4-01 | Checks, lessons 14-16 | Checks that are weak or cannot fail. A stop with no ramp passes (13). `a > 0.5*FW_BIG` is a constant (17). The gain check uses the FPGA's own count (25). Tolerances hide errors (14, 16, 20, 21). Claims have no check (12, 18, 22). Numbers are wrong (19: bus/√3, not 2/π × bus; 24: −1/(24 τ²)). Hand figures are not independent (15, 23). Two running times are given (26) | C12 to C26 | ASSIGNED: integration_todo ("lessons 14-16 check weaknesses ... after merging the worktrees"). BR-PROT already edits `sim/15_limits/run.py` | Fix each in `sim/14`, `sim/15` and `sim/16`'s `run.py` after the branches are merged |
| S4-02 | Watchdog timing | The watchdog-time check accepts 0.05 to 1.0 ms, and its hand bound is wrong (the kick comes every 2 PWM periods). The stated time leaves out the timing parts' tolerance | C11, P21 | OPEN | Tighten the check, and add the R and C tolerances to the stated time |
| S4-03 | STATUS | STATUS was stale: lessons 17-20 "all pass", check counts, "no layout", fit at 98 %, part and net counts | C0, C1, C3, C5 | FIXED-MAIN (`board/STATUS.md` lines 13 to 34, rewritten) | Done |
| S4-04 | OPEN list | `circuit.py`'s OPEN list still says "no board layout" and "the FPGA expects 36 MHz ... a PLL is needed" | C2, C4 | OPEN (`board/dual/circuit.py` OPEN list, its last two entries. `STATUS.md` line 30 calls the PLL entry stale) | Reword both entries. The checks tied to them must be changed with them |
| S4-05 | Decisions | Entry 38's "537 to spare", entry 39's "95 A simulated" and entry 40c's "1.17 V at most" were stale or wrong. Entry 41e's 103 V and 41i's reason were wrong too | C7, C9, C10, C8, C6 | FIXED-MAIN (corrections at `decisions.md` lines 1069, 1172, 1267, 1366 to 1381). For C8, `check.py`'s summary and `circuit.py`'s pre-charge text still join the two cases ("for their owners to change") | Reword those two texts |
| S4-06 | Lessons 17-20 | Wrong numbers and checks that cannot fail in the block lessons: the receive margin, the RUN timing, LM5164's minimum off-time, receiver loading, the 32 MHz figure, the 0.27 Ω check, a stale note, wrong page citations | C27 to C34 | FIXED-MAIN (`sim/17_supplies`, `18_can`, `19_encoder_ports` and `20_module_socket` READMEs, each with a section "Changed on 2026-12-10, after the claims audit") | Done |
| S4-07 | Board checks | Five checks could not fail: the footprints snapshot, the trip's gain and shunt typed in, the ENTRY figures, the load rows skipped, a start-up resistor tested against a literal | C35 to C39 | FIXED-MAIN (D42k; each shown to catch a planted fault) | Done |
| S4-08 | FPGA build checks | `test_cst.py` fails on the new `sys_ok` port. `build.py` checks neither the loop-filter resistor nor LPF_CAP. The bank check skips quietly when the PDF is missing. The hold input and undriven pins are not checked. The README overclaims what is checked. `build.py` part 4 compares no pins with balls | C40 to C44, A30 | FIXED-BR (BR-TOP: `pin_check.py`, `test_build_pins.py`, README). LPF_CAP is still not checked | As done on the branch |
| S4-09 | FPGA results | A refused start shows the other motor's figures in this channel's result registers | A29 | FIXED-BR (BR-ID) | As done on the branch |
| S4-10 | Makefile | `make check` did not run the `dual.py` files, `fpga/dual/tests/`, `bom.py` or the new tests | L docs-or-check-1, 6, 16, 17, 21, 24, 25 | FIXED-MAIN (`Makefile` lines 4 to 8). `make check` still does not pass; 1.2 says where it stops | Done. The checks themselves still fail |
| S4-11 | Parts list | 95 of 169 capacitors stated no voltage. Seven lines named a family, not an order code. VGLS and DVDD capacitors were under-rated | L docs-or-check-18, docs-or-check-20 (and the BOM re-check, D42a) | FIXED-MAIN (D42a, D42c, D42d, D42e) | Done. Whether a 1 µF 25 V X7R is made in 0603 was not read |
| S4-12 | Bulk capacitor datasheet | The Panasonic catalogue was not read, and its log entry was out of date | L docs-or-check-7, 9, 15, FP3 | FIXED-MAIN (`datasheet-log.md`, "The bulk capacitors: Panasonic's two files"; D41 correction row k) | Done |
| S4-13 | Datasheet log | No up-to-date log rows for the dual board's SN74LVC1G66, ADS7038, LM339LV, SN74LVC1G74 and U44. Stale text: PG "left open" (`circuit.py` line 691), U55 pin 4's net, TPS62933 FB at 0 to 85 °C only, the TMS pull-up's reason in the wrong section, thermistor leakage taken at 2.5 V, the CAN chip's 5 V not summed | P12, P13, P16, P20, P24, P27, P34, P36, P37, P40, P44 | Partly: the review wrote `board/dual/pinlog/<part>.md` for every IC type. `datasheet-log.md` and the stale lines are not updated | Point `datasheet-log.md` at `pinlog/`, and fix the stale lines |
| S4-14 | Lesson text | Several lesson texts are wrong or stale: the `drv_dead` comment (`sim/14_closed_loop/netlist.py` line 48); "braking returns 26 A" (one channel returns 43 A; `features.md` line 187 still says 26 A); lesson 06's old figures; lesson 09's "partly add"; 76 A quoted with no condition; the probable cause of the 2 A d-current error; pwm3.v's comments on dead time and duty | L docs-or-check-2, 3, 5, 8, 13, 14, 22, 23 | Mixed. docs-13 FIXED-MAIN (`STATUS.md` line 33). docs-5 and docs-8 FIXED-MAIN (both READMEs modified, uncommitted). docs-2, 3, 14, 22 and 23 OPEN | Edit the remaining texts |
| S4-15 | Lesson 22 | Three figures the hand sums do not explain: the back-EMF constant on the hub motor (2.28 %) and the servo (3.12 %), and the servo's held current (2.05 %) | L22 #4 | OPEN (left failing on purpose) | Find the cause. A guess, not checked: the sensor's once-a-turn error |
| S4-16 | CAN end resistor | R104 (120 Ω, 0603) uses 62.5 mW, over its half rating, and the single-end bus case is not checked | L circuit-1, owner-decision-13 | FIXED-MAIN: D42b moves it to 1206. The single-end case is not in `bom.py` | Add the single-end case at about 3.9 V |
| S4-17 | Bulk capacitor part | `circuit.py` draws EEHZS1K101UP, but lesson 09 read the ...UV variant, and no seller was found | L docs-or-check-19 | OPEN | Confirm a part that can be ordered before the layout is final |

### 2.6 S5: Footprints and other minor items (11)

| ID | Subsystem | Finding | Found by | Status | Proposed fix |
|---|---|---|---|---|---|
| S5-01 | Footprints | Weak or missing pin-1 and polarity marks: G16 bulk capacitor, the driver's QFN-48, TSSOP-14, DRL0008A | FP2, FP4, FP8, FP18 | OPEN | Add chamfers or dots on the fab and silk layers |
| S5-02 | Footprints | Descriptions name the wrong part or document: DCT0008A, DBV0006A, HSOP-8, DRL0008A | FP7, FP10, FP15, FP17 | OPEN | Correct the description strings in `footprints.py` |
| S5-03 | Footprints | Land sizes differ from the makers' figures: NTC 0603 pads too large, HSOP exposed-pad opening smaller, SMB pads 0.6 mm longer | FP5, FP13, FP22 | OPEN | Use the makers' lands |
| S5-04 | Parts | No maker part named for the 0603 NTC footprint or the JTAG header | FP6, FP19 | OPEN | Name the parts |
| S5-05 | Footprints | SRR1208 coil has no silk outline and no 3D model | FP16 | OPEN | Add them |
| S5-06 | Encoder jumpers, layout | The layout still uses the Bridged jumper footprint, and there is no "BRIDGE FOR DIFFERENTIAL" silk | FP11, FP12 | OPEN (layout; both were changed in `layout.py` by 15:04, not yet run: 2.7) | Update the layout from the schematic |
| S5-07 | BOM | The CAN END shorting link was not a BOM line | FP9 | FIXED-MAIN (D42h, Sullins SPC02SYAN, price a guess) | Done |
| S5-08 | Symbols | The TVS symbols were two-directional, but the parts fitted are one-directional | FP21 | FIXED-MAIN (D42i) | Done |
| S5-09 | Datasheet log | The Stäubli wire catalogue was not logged | FP25 | FIXED-MAIN (`datasheet-log.md` line 1756). The parts themselves still carry no datasheet field | Add the datasheet field |
| S5-10 | Module | The module can be plugged in half a turn round | OPEN list (`board/dual/circuit.py`) | OWNER, layout (`layout.py` `module_marks` draws the outline and a dot at J2's pin-1 corner; OPEN entry 15 still lists it) | A marked outline on the silkscreen |
| S5-11 | Encoder | Encoder FAULT pin not taken to the FPGA (channel 1 has no free pin) | A27 (its question), D41l | OWNER | Accept; the FPGA sees the encoder signals stop |

---

### 2.7 Changes seen after the register's sources were written

This subsection was added when the sections were put together. It changes no count in 2.1.

- **The layout script moved on.** `board/dual/layout.py` and `layoutcheck.py` were last written at 15:04. That is
  after the 14:48 check run that this register's layout rows rest on. The scripts now:
  - print "BRIDGE FOR DIFFERENTIAL" by each encoder jumper, and use the open-as-made jumper footprint (S5-06);
  - put + and − marks at the battery pads and a + at each bulk capacitor (the marking half of S2-11;
    `layout.py` lines 990 and 995);
  - put four vias under the 12 V regulator's exposed pad (part of S3-25; `layout.py` line 810).

  Each has a check in `layoutcheck.py` part 4b. `layout.py`'s `module_marks` draws the module's outline and a
  dot at J2's pin-1 corner (S5-10). **None of this has been run**, so the rows stay counted as open.
- **A seventh review.** `board/reviews/ship-readiness-2026-12-10.md` (written at 15:15) looks at the board from six
  points of view: buyer, assembler, bring-up, firmware and host, safety, and open source. It confirms 47 gaps. By
  what they block: fabrication 5, ordering 4, assembly 6, first power 9, first motor 8, use 5, open-source
  release 10. They are not rows in this register. These are the ones not covered elsewhere in this document:
  - no fabrication spec (stack-up, finish, via fill) and no script that writes fabrication files;
  - no stencil spec, no fiducials (alignment marks for the assembly machine), and no reflow profile;
  - the BOM's order text names 1 % parts for the ten 0.1 % resistors;
  - module spacers, screws, the insulating pad, the mating connectors and the cables are not in the BOM;
  - `bringup_check.py` fails today;
  - at first power there is no way to isolate one rail or measure its current;
  - the top-level README still describes the project as it was before the two-channel board;
  - the FPGA tools exist only on this machine;
  - 2.1 GB of agent worktrees are not ignored by git.

  Read the review's own "effort" lines before acting on any of them.

### 2.8 What this register does not cover

- **No fix was checked here.** Every FIXED-BR row is unverified. All three branches were stopped by the crash
  before their tests were run again, and their own commit messages say so. Every FIXED-MAIN row rests on the
  decisions entry or file named. `dual/check.py`, `bom.py` and the lessons were not run for this register.
- **The FMEA's own tables by block** (`board/reviews/fmea-2026-12-10.md` lines 1936 to 2482) list failure modes
  judged safe. They are not repeated here. Only the 40 confirmed hazards are.
- **The FMEA responses** (workflow `fmea-responses`, still running at 15:12) may change the status of any row
  whose "Found by" cites F. Check `board/reviews/` for a newer file before acting on them.
- **The severity classes are this register's own** (S1 to S5). Each review's own label is in that review.
  Grouping sometimes put a reviewer's "minor" next to a "medium". Where faults were merged, the row takes the
  most severe of them.
- **"FIXED-MAIN" means uncommitted.** If the main checkout is reset before the commit, those fixes are lost.

---

## 3. Unmerged work, and how to finish it

Written 2026-12-10, about 15:20, after the machine crashed at 15:08. It was put together from files only: `git log`,
`git show`, `git diff`, and the helpers' notes in the session's scratch folder. **Nothing was built, simulated or
run to write it.** So every "passes" below is what a helper's own log says, with the log named. None of them has
been checked again since the crash.

**What to take away:** five pieces of work sit on side branches. Two are finished lessons (21 and 22). Three are
half-finished fixes to the FPGA design, saved in a hurry when the machine went down. They can all be brought into
the main line, but not with a plain `git merge`: three of the branches carry a copy of the main checkout's
uncommitted files, and one of them also carries about 772,000 lines of build output. After they are in, lessons
14, 15, 16, 21 and 22, the FPGA's test benches and `build.py` all have to be run again, **one at a time**.

### Words used here

- **Merge:** bring a whole branch across, with its full history. **Cherry-pick:** bring across one chosen commit's
  changes only.
- **Conflict:** two branches changed the same lines. Git stops and a person picks or combines the two versions.
- **Baseline commit:** the first commit on three of the branches below. It is a snapshot of the main folder's
  *uncommitted* files, taken at the start (14:17) so that the helper began from the same code. It is not new work.
- **Test bench:** a script that runs one piece of the FPGA's Verilog (its logic description) in a simulator called
  Verilator, clock by clock, and checks what comes out. They live in `fpga/dual/tests/`.
- **`build.py`:** `fpga/dual/build.py`. It turns the Verilog into a file the FPGA can load, using the open tools
  (yosys, then nextpnr, then gowin_pack), and checks timing and pins. About five minutes.

### 3.1 The five branches at a glance

| Branch (worktree id) | Starts from | Commits of its own | State |
|---|---|---|---|
| `worktree-agent-a5f06cdf5fdd45424`: lesson 21, faults at speed | 8d0393e | 9e5d01e, 2175c2e | **Finished.** Fails 8 checks on purpose |
| `worktree-agent-aaabf56e3ba05300d`: lesson 22, real part tolerances | 8d0393e | cd12634 | **Finished.** Fails 7 checks on purpose; only 23 of 60 boards run |
| `worktree-agent-ad96181e54eda64b9`: `identify.v` audit fixes | 8d0393e | f4737f8 (baseline), b23b4da (WIP) | **Unfinished**, saved at 15:09 |
| `worktree-agent-aa80f6f69bc6162e8`: protection, motion and safety fixes | 8d0393e | bf40f52 (baseline), f8a60cf (WIP) | **Unfinished**, saved at 15:09 |
| `worktree-agent-a67312b2bbf4fd166`: top level, CAN, PLL, `build.py` | **8fdcfb4** (older) | 6a9132b, 12d633c (baselines), ca6150a (WIP) | **Unfinished**, saved at 15:09 |

Sources: `git log --oneline HEAD..<branch>`; `git log -1 --format=%p <commit>`. The main line (`mkvi-features-9xjqow`)
is at 396fdb4. None of the five contains 396fdb4 itself. The three WIP commits each say only "stopped by a machine
crash at 15:08; unverified". None of the five worktree folders has anything left uncommitted (`git -C
.claude/worktrees/agent-<id> status` is empty for each).

**The three baseline commits are not new work.** Compared with 396fdb4 their FPGA files are the same
(`git diff 396fdb4 f4737f8 -- fpga/dual/rtl` is empty, and the same for bf40f52 and 12d633c). What they add is the
main folder's uncommitted `fpga/dual/tests/` (20 files), its uncommitted `board/dual/circuit.py` as it was at
14:17, and `board/reviews/audit-2026-12-10.md`. The main folder has since moved on: its `circuit.py` differs from
all three copies, and its `fpga/dual/tests/` has newer `channel_core_props_harness.cpp` and `test_can_fd.py` plus
three files the baselines lack (`can_fd_proposed_fix.patch`, `test_channel_core_props.py`, `test_quad_enc_adc.py`).
**So bring across only the WIP commits (b23b4da, f8a60cf, ca6150a), never the baselines.** A plain merge would
either refuse (git will not overwrite untracked files) or set the 14:17 copy of `circuit.py` against the newer one.

There are four more worktrees: `agent-a05a567fb13bc96e8`, `agent-a7d136239fff6b7f5`, `agent-ae4f78b5952e478b2`,
`agent-af12f426909bc55bb`. Their commits are already in the main line (c9fd5f6 and 56ece60 are ancestors of HEAD;
`git cherry HEAD` marks 2989a89 and b70299a as already applied). They hold nothing unique. Removing them deletes
folders, so ask the owner first. Three worktrees (ad96, aa80, a673) were *locked* while their helpers ran; at
15:28 `git worktree list --porcelain` showed none locked. Check again before removing any.

### 3.2 Lesson 21: faults at speed (finished)

- **What it is:** `sim/21_faults/` (`README.md`, `run.py`, `scenarios.py`, `faults.png`) runs 23 fault cases in
  lesson 14's closed-loop simulation. That simulation is the FPGA's real Verilog driving the drawn board and two
  D5065 motors from a 50.4 V battery. It also adds to `sim/14_closed_loop/sim.cpp` (+72/−11 lines): a model of the
  bus surge diode, the gate driver's delay in switching off after ENABLE goes low (`drv_sleep`, default 0), three
  log columns, and fault events. `sim/14_closed_loop/netlist.py` gains `tvs_v` and `tvs_r` (+5). Source:
  `git show --stat 9e5d01e`.
- **What its helper reported as verified** (commit messages of 9e5d01e and 2175c2e, `sim/21_faults/README.md`):
  42 checks pass and 8 fail on purpose, for six findings. A run from nothing took 11 minutes on a busy machine.
  Lessons 14, 15 and 16 were run again with the changed `sim.cpp` and still pass with 41, 38 and 50 checks. The
  helper's logs agree: `scratchpad/a5f0/l14.log` has 41 PASS, `l15c.log` 38, `l16b.log` 50, and none has a FAIL.
- **What that does not cover:** those runs used the FPGA code as of 8d0393e. That is older than 396fdb4, which
  added the multiplier blocks (`mul_dsp.v`) and changed `channel_core.v`, `identify.v` and `foc_core2.v`. So no
  part of lesson 21 has been run against today's FPGA code.
- **The six findings left failing** (numbered as in `sim/21_faults/README.md` on the branch; the message of commit
  9e5d01e lists them in another order):
  1. At 60 A of field weakening (19,040 rpm), a trip with the battery disconnected leaves the surge diode holding
     66.5 V and losing 23 W. It is rated 5 W.
  2. The bridge restarts on its own when the stop line or the watchdog comes back (three checks).
  3. Sending 'run' to a motor that is already turning ends in an overcurrent trip within about 60 µs (63 µs in the
     README's table).
  4. 'Clear faults' is ignored after a trip above base speed.
  5. A position sensor that fails at low speed is not noticed.
  6. A slow drift in the position reading reverses the torque and is not noticed.

  The integration list (Appendix A, item 13) gives the FPGA changes they need, and two circuit proposals.
- **A trap:** the README says lesson 21 is "**not** in the Makefile". In fact the Makefile's first line,
  `for s in sim/*/run.py`, picks up every lesson by its folder name. So once `sim/21_faults/run.py` is merged,
  `make check` will run it, taking 5 to 11 minutes, and stop on its deliberate failures. Someone has to choose how
  to handle that: leave it out of the loop by name, or make the six fixes. CLAUDE.md requires that leaving it out
  be stated as a weakened check.

### 3.3 Lesson 22: the board with real parts (finished)

- **What it is:** `sim/22_tolerances/` (`README.md`, `run.py` 888 lines, `tolerances.png`). It also adds error models
  to `sim/14_closed_loop/sim.cpp` (+151/−22: the analogue-to-digital converter, the current amplifier, the shunt,
  the dividers, the rail, the comparator, the encoder) and to `sim/14_closed_loop/rig.py` (+50 lines after line
  132). Every model is off unless a scenario turns it on. Source: `git show --stat cd12634`.
- **What its helper reported** (commit cd12634): with the models off, lessons 14 and 15 give byte-for-byte the same
  output as before, and lesson 16 passes. `run.py` fails 7 checks on purpose:
  - the board's hardware trip can act *below* the FPGA's own current limit;
  - the 16 µH motor's inductance reading is too noisy;
  - the servo motor's back-EMF constant (the voltage it generates per unit speed) is 6.1 % out on one board;
  - three hand calculations do not explain the simulated result.
- **What it does not cover:** only 23 of the 60 boards asked for were run (12, 2, 3, 3, 3 for the five motors),
  because the machine was shared and each run took 20 minutes rather than 5 (`sim/22_tolerances/README.md`, lines
  62 to 67). A spread is only judged for the first motor. Like lesson 21, it ran against the FPGA code of 8d0393e.
- **The same Makefile trap** applies: `sim/22_tolerances/run.py` exits 1 on purpose and would stop `make check`.
- **Follow-ups**, from `scratchpad/integration_todo.md`:
  - The trip lands below the FPGA's limit on the corner boards. Either use a 20.5 kΩ middle trip resistor (a circuit
    change) or set the default `i_max` to 66 A.
  - SENSE_LIMIT should be 6.4 A (1271).
  - The ADS7038's calibration bit is never set.
  - Measuring the 16 µH motor needs more steps in `identify.v`.
  - The rail feedback resistors should be 0.1 % parts.

### 3.4 `identify.v` audit fixes (unfinished; WIP b23b4da)

- **What it changes** (`git show --stat b23b4da`):
  - `fpga/dual/rtl/identify.v` (+62/−24): fixes audit findings 11, 13, 21, 22 and 29
    (`board/reviews/audit-2026-12-10.md`). These are a voltage limit in the RAMP2 step; a time-out in RAMP2, SET2,
    STEP and ROT1; clearing `waiting` when a run is abandoned or restarted; holding the test current to `i_max`
    (identify.v gets a new `i_max` input) and refusing a start with an out-of-range test current; and zeroing the
    figures when a start is refused.
  - The flags become 9 bits wide (new bit 8 = "did not settle"). That touches `dual_top.v`, `can_regs2.v`
    (register 27) and `sim/16_identify/run.py`.
  - `channel_core.v` gets a two-line comment.
  - New test bench: `fpga/dual/tests/test_identify_audit.py` with `identify_audit_harness.cpp`.
- **What its helper's notes show as verified:** before the fix, `scratchpad/identify_audit/before.txt` shows 18
  FAIL and 1 PASS. After it, `after.txt` (14:41) shows all 19 cases passing. A full `build.py` run at 15:01
  (`scratchpad/identify_audit/build.txt`, almost certainly this worktree) passes every part: LUT4 18,279 of 23,040
  (79 %), the 36 MHz clock could run at 74.2 MHz, and all 42 pins are on their balls.
- **Not verified:** `scratchpad/identify_audit/sim16.txt` is empty, so lesson 16 was not run with the new flags.
  `fpga/dual/tests/test_can_regs2.py` was not seen run against the 9-bit flags. There is no README or decisions
  entry for these changes. The host library still describes register 27 as 8 bits
  (`host/motorctl/registers.py`, line 70).

### 3.5 Protection, motion and safety fixes (unfinished; WIP f8a60cf)

- **What it changes** (`git show --stat f8a60cf`), for audit findings 3, 4, 5, 6, 8, 23, 26, 27 and C_LATE:
  - `fpga/dual/rtl/channel_core.v` (+133/−30): every current source is held to `i_max`. A braking stop is bounded at
    2 s. The gate driver's fault signal (nFAULT) now switches the bridge off at once and stays latched. A dead
    encoder is detected. The Z pulse is reported. Four new status bits, 11 to 14 (comment at lines 35 to 56;
    `assign status` at line 427).
  - `motion.v`: the direction setting (`dir`) is now used, the speed loop keeps the fraction in its sum, and the
    mode is fixed for the length of one update.
  - `fpga/trial/rtl/safety.v` and `trial_top.v`: a new `halt` input; the over-current count stops at 15 instead of
    wrapping.
  - `dual_top.v`: a new `ident_i_test`.
  - New `fpga/dual/tests/test_protection_audit.py` and harness; changes to both `test_motion.py` files.
  - `sim/15_limits/run.py` and `README.md` gain a part 7.
  - `sim/14_closed_loop/closed_loop.png` was redrawn.
- **What its helper's notes show as verified:** `scratchpad/protection_audit/after.txt` (14:51) shows every case
  passing ("PASS: 0 failing case(s)"), each against a hand figure, and `before.txt` is the failing run before the
  fix.
- **Not verified, and visibly unfinished:** `sim/15_limits/README.md` lines 159 and 160 still have placeholders,
  "PART7A PWM periods" and "PART7B", so lesson 15's part 7 never ran to the end. No record was found of lesson 14 or 16, or of
  `build.py`, on this branch. `closed_loop.png` was redrawn, but no log of that run was found. The host library
  does not decode status bits 11 to 14 (`host/motorctl/registers.py`, from line 154). Adding 133 lines (30 removed) to
  each of the two channels may change the fit (see 3.9).

### 3.6 Top level, CAN, PLL, `build.py` (unfinished; WIP ca6150a)

- **What it changes:** the helper's own commit message was drafted but not used. It is in
  `scratchpad/top_audit/commit_msg.txt`.
  - Audit finding 24: `ads7038_link.v` skips the first frame after a filter change.
  - Finding 25: `tang25k_top.v` pulses the PLL's RESET for 16 clocks after 2^20 clocks without lock. (The PLL makes
    the 36 MHz clock from the module's 50 MHz.)
  - Finding 30: a new `pin_check.py`; `build.py` part 4 checks the placed balls against `circuit.py` and the `.cst`
    file (the pin constraint file).
  - `can_regs2.v`: a one-deep queue for reads (+109 LUT4, +20 registers by the helper's note, which does not say
    whether that is for each of the two `can_regs2` copies or for both), so a second read no longer overwrites the
    first reply.
  - Claims findings 40 to 44 (in `make_cst.py`, `test_cst.py`, `build.py` part 6, and the README).
  - New `fpga/dual/POWERUP.md`: the sequence from power-on to first PWM.
  - Eight new lines and one changed line in `board/datasheet-log.md` (UG714, UG306, DS1103).
  - New tests: `test_ads7038_filter_change.py`, `test_pll_reset.py`, `test_build_pins.py`.
- **What its helper's notes show as verified** (`scratchpad/top_audit/`):
  - `canregs_after.txt`: PASS, every planted fault caught.
  - `f24_after.txt` and `f25_after.txt`: PASS.
  - `test_cst_after.txt` (14:48): PASS, the bank check included.
  - `lesson14_after.txt`: 41 PASS, 0 FAIL.
- **Not verified:**
  - `build_after.txt` stops after yosys's first step, because the crash came mid-build. So the new `build.py`
    parts 4 and 6 and the fit with the read queue are unproven.
  - A later run, `f42_after_nopdf.txt` (14:50), printed the bank check as "FAIL … NOT RUN" because
    `docs/datasheets/gowin_ug985e.pdf` could not be read there. The main folder has the PDF, and the 14:48 run
    passed it, so this should clear once merged.
  - `sys_ok` is still not a port of the top level, and `make_cst.py` prints it as OPEN.
- **Things that must NOT be brought across:**
  - 74 files under `fpga/dual/build/` and `sim/14_closed_loop/build/` (772,337 lines, including a 722,180-line
    `tang25k.json`, compiled `.o`/`.a` files and two precompiled headers of 86.7 MB each). This worktree started from 8fdcfb4, whose `.gitignore` did not yet
    list those folders (it was added in 8d0393e).
  - `docs/datasheets`, committed as a *symlink* to the main folder's absolute path.
  - `sim/14_closed_loop/closed_loop.png`: a picture that the rerun redraws.
  - `board/reviews/claims-2026-12-10.md` is byte-for-byte the same as the main folder's untracked copy, so it adds
    nothing.
- **A file to save now:** the datasheet-log row for UG714 says the PDF is "in a helper's scratch folder; to be
  copied into `docs/datasheets/`". It is at `/tmp/claude-1000/s/375823816851/scratchpad/dl_ug714/UG714E.pdf`
  (2.0 MB) and should be copied to `docs/datasheets/gowin_ug714e.pdf` **before a reboot clears the scratch
  folder**.

### 3.7 Where the branches overlap (conflicts)

Found by comparing the changed line ranges (`git diff -U0`). Git was not asked to try the merges.

| File | Branches | What happens | How to resolve |
|---|---|---|---|
| `sim/14_closed_loop/sim.cpp` | lesson 21, lesson 22 | **Certain conflicts.** Both edit the `Amp` struct (line 180), the `Drv` struct (230; 21 adds `low_for`, 22 turns `g` into `int`), `drvs.push_back` (233) and the encoder-count line in `main` (495; 21 adds slip and stuck-wire faults, 22 adds eccentricity and edge error) | Keep both by hand: each field and each fault together. Then compile and rerun lessons 14 to 16 |
| `fpga/dual/rtl/dual_top.v` line 86 | identify, protection | **Certain conflict**, on the same `assign itest_v …` line | Keep both: `itest_v` ← `ident_i_test` (protection's clamp) **and** `imax_v` ← `i_max` (identify's input) |
| `fpga/dual/rtl/channel_core.v` near line 222 | identify (2 comment lines), protection (rewrites 222 to 232) | Conflict, comments only | Take protection's block. Keep identify's note that the battery limit `iq_cut` does not apply to identification |
| `fpga/dual/rtl/can_regs2.v` | identify (lines 8, 49, 79), top (21, 71, 83 to 126) | Probably clean: the changed lines are 3 or more apart | Check that register 27 reads `{7'd0, ident_flags}` beside the read queue |
| `fpga/dual/rtl/dual_top.v` lines 68 to 77 | identify, protection | Probably clean (4 lines apart) | — |
| `sim/14_closed_loop/closed_loop.png` | protection, top | Binary picture, both changed | Take neither. Lesson 14's rerun redraws it |
| `board/datasheet-log.md` | top WIP, main folder (uncommitted) | Different regions (WIP near 1461 to 1500; main near 131 and 1706 onward) | Probably clean |
| `board/dual/circuit.py`, `fpga/dual/tests/*` | all three baselines, main folder | Conflicts **if** the baselines are merged | Do not merge the baselines (3.1) |

**There is also an overlap in design, not just in text.** Identify and protection each fixed "the test current
ignores `i_max`" their own way. Protection clamps it in `channel_core.v` (`ident_i_test`, its finding 4, case F4d).
Identify checks it again inside `identify.v`: it refuses a start below 64 or with `i_max` ≤ 0. Keeping both is
safe, since a clamped negative value becomes 0 and identify then refuses it. But no one has run the two together.
Both test benches have to pass on the combined code.

### 3.8 The order to bring them in

0. **Commit the main folder's own work first**, in the groups of 3.10, after a sanity check of the half-edited
   circuit and layout files (`scratchpad/STATE.md`, 15:12 update). Above all, commit `fpga/dual/tests/` and
   `fpga/dual/formal/`: the WIP commits edit `tests/motion_harness.cpp` and `tests/test_motion.py`, which only
   exist untracked in the main folder today. The main folder's copies of those two match the baseline's, so the
   WIP changes will apply cleanly. Add `.claude/` to `.gitignore` (a configuration change: ask the owner) so the
   worktrees are never committed by mistake.
1. **Lesson 21**: `git merge worktree-agent-a5f06cdf5fdd45424`. It starts from 8d0393e, an ancestor of HEAD, so a
   real merge is fine. No conflicts are expected.
2. **Lesson 22**: `git merge worktree-agent-aaabf56e3ba05300d`. Resolve `sim.cpp` as in 3.7. Its `rig.py` change
   (line 133 onward) does not touch 396fdb4's edit at line 24 (adding `mul_dsp.v`).
3. **identify fixes**: `git cherry-pick b23b4da`. It is the best checked of the three: its audit test passed and a
   full build passed.
4. **protection fixes**: `git cherry-pick f8a60cf`. Resolve `dual_top.v` and `channel_core.v` as in 3.7. Drop its
   `closed_loop.png`.
5. **top / CAN / PLL fixes**: bring across only the source changes, leaving out the build output, the symlink and
   the picture. For example:
   `git diff 12d633c ca6150a -- . ':!fpga/dual/build' ':!sim/14_closed_loop/build' ':!docs/datasheets' ':!sim/14_closed_loop/closed_loop.png' ':!board/reviews/claims-2026-12-10.md' | git apply -3`.
   Then copy UG714 into `docs/datasheets/` (3.6).
6. Commit after each step with a message saying "unverified until the reruns in 3.9". Do not push a "done" claim
   until 3.9 is complete.

Why this order: the two finished lessons only touch the simulation rig. The three FPGA fixes go in smallest and
best-checked first, so that when a test breaks there are fewer suspects.

### 3.9 What must be rerun after merging, one at a time

> **Warning: run heavy jobs ONE AT A TIME, and watch memory.** The machine crashed at 15:08 on 2026-12-10, while
> several helpers ran simulations and builds at once. The cause is not established. But these scripts each try to
> use most of the machine on their own:
> - lesson 21: 16 threads (`sim/21_faults/run.py`, line 155);
> - lesson 22: 14 threads (`sim/22_tolerances/run.py`, line 570);
> - `test_safety.py`: up to 16 processes (line 715);
> - `test_can_regs2.py`: a process pool;
> - the lesson 14 rig: Verilator compiles with `-j 8` (`sim/14_closed_loop/rig.py`, line 51);
> - the protection test: `-j 8` plus a pool sized to the CPU count;
> - nextpnr: minutes of one heavy process.
>
> Two of them together oversubscribe the machine. Run nothing else alongside them.

In this order, stopping at the first unexpected failure:

1. **The new and changed FPGA test benches**, each quick on its own:
   `fpga/dual/tests/test_identify_audit.py`, `test_protection_audit.py`, `test_ads7038_filter_change.py`,
   `test_pll_reset.py`, `test_build_pins.py`, then `test_can_regs2.py` (256 s in the helper's log),
   `test_motion.py` (in both `fpga/dual/` and `fpga/dual/tests/`), `test_safety.py`, `test_tang25k_top.py`,
   `test_drv8353_cfg.py`, `fpga/dual/test_mul_dsp.py`, `fpga/dual/test_cst.py`. The rest of
   `fpga/dual/tests/test_*.py` is run by `make check` anyway.
2. **`fpga/dual/fit.py`, then `fpga/dual/build.py`.** The combined design adds the read queue (+109 LUT4 by the
   helper's note), protection's 133 added lines in each channel's `channel_core.v`, and identify's new checks. The
   last full build was identify's alone, at 18,279 LUT4 by nextpnr's count. `fit.py` counts differently (17,436 of
   its places for the design that nextpnr counted as 18,028 LUT4), and a trial at 18,759 of `fit.py`'s places did not
   place (`fpga/dual/fit.py`, lines 13 to 21). The two figures are not on one scale, but the room is small, so
   **the design may no longer place.** If it does not, that is a finding to report, not a limit to raise.
3. **Lesson 14** (`sim/14_closed_loop/run.py`; 41 checks before), **lesson 15** (`sim/15_limits/run.py`; 38 before,
   plus part 7: fill in PART7A and PART7B in its README from the result), **lesson 16** (`sim/16_identify/run.py`;
   50 before). These are the first runs of today's FPGA code with lessons 21 and 22's rig.
4. **Lesson 21** (`sim/21_faults/run.py`, 5 to 11 minutes). Expect the number of deliberate failures to change:
   the protection fixes touch findings 2 and 3 (latched faults, stopping). Update its README from the result.
5. **Lesson 22** (`sim/22_tolerances/run.py`: about 20 minutes for 23 boards, about 25 for `run.py 12` on an idle
   machine).
6. **`host/tests/`** (`test_verilog.py` runs the real `can_regs2.v`). First add status bits 11 to 14 and flag bit 8
   to `host/motorctl/registers.py`. `host/` is not in the Makefile.
7. **`make check`** last, and only after deciding what to do about lessons 21 and 22 in the `sim/*/run.py` loop
   (3.2). Where it stops today is in 1.2.
8. Then the claims audit's findings 11 to 26 on lessons 14 to 16 (`board/reviews/claims-2026-12-10.md`, lines 229
   to 593: checks that cannot fail, tolerances wide enough to hide errors). Then the FPGA integration list in
   the integration list (Appendix A): wiring in `drv8353_cfg.v`, the `sys_ok` port (with a pull-**down**, FMEA H23),
   the speed bound from back-EMF, over-temperature, and the rest.

**What a full pass of 3.9 would still not show:** nothing has been loaded into a real FPGA module; whether the PLL
locks with apicula's loop-filter settings is unknown; every timing figure comes from apicula's tables, not
Gowin's (`scratchpad/identify_audit/build.txt`, "NOT checked").

### 3.10 The main folder's uncommitted changes, by what they belong to

From `git status` at about 15:15 (48 files modified, 141 lines of status in all). Two helpers were editing
`circuit.py` and the layout until the crash (`scratchpad/STATE.md`), so **read their diffs before committing.**

| Group | Files | Belongs to |
|---|---|---|
| A. Schematic after the audit | `board/dual/circuit.py` (393 lines changed), `board/dual/check.py` (608 lines changed), `board/dual/footprints.py`, `board/dual/kicad/dual.kicad_sch`, `board/dual/pinlog/` (new), `board/datasheet-log.md` (+189) | `board/decisions.md` entries 41 and 42 (both new and uncommitted). 429 parts, 22 added (`board/STATUS.md`) |
| B. Status documents | `board/STATUS.md`, `board/features.md`, `board/decisions.md` (+137) | Describe A, C and D. STATUS says `dual/check.py` exits 1 (85 PASS, 6 FAIL, 11 OPEN at 14:48) |
| C. Layout, started and failing its checks | `board/dual/layout.py`, `layoutcheck.py`, `layoutplanted.py`, `LAYOUT.md`, `kicad/dual.kicad_pcb`, `.kicad_pro`, `.kicad_dru` (all new) | `board/dual/LAYOUT.md`. It does not have the 22 audit parts. 130 rule-check errors, 499 unrouted connections (`board/features.md`) |
| D. Router fix for C | `tools/router/negotiate.py` (+20), `cases.py` (+12: `repair_plane_via_beside_pad`), `CASES.md`; `tools/router/stall/` (new, the stall investigation) | A failure on the dual layout turned into a small test case, as CLAUDE.md asks |
| E. Parts list and bring-up | `board/dual/BOM.md`, `bom.py`, `BRINGUP.md`, `bringup_check.py` (new) | Not yet described in any decisions entry by this review |
| F. Lessons 17 to 20, after the claims audit | `sim/17_supplies/*`, `sim/18_can/*` (16 `.cir`, README, `run.py`, png), `sim/19_encoder_ports/*` (plus new `enc_single_jumper_made.cir`), `sim/20_module_socket/*` | "Changed on 2026-12-10, after the claims audit" sections in each README (for example findings 29, 33, 34) |
| G. Lessons 01 to 13 redone for the two-channel board | `sim/01`…`sim/13/DUAL.md`, `dual.py`, `dual_*.cir`, `dual*.png` (new); `sim/06_heat_path/README.md`, `run.py`, png (now about IPB027N10N5; a table number fixed); `sim/09_bus_capacitors/README.md` (shared PWM, so ripples add); `sim/23_thermal_dual/` (new, has a `run.py`, so `make check` will pick it up) | Run by the new Makefile line `sim/*/dual.py` |
| H. FPGA tests and proofs | `fpga/dual/tests/` (23 files), `fpga/dual/formal/tang25k-gating/` (new) | The test benches the Makefile now runs. They must be committed before step 3.8 |
| I. Reviews | `board/reviews/{audit,claims,fmea,footprints,lessons-dual,pins,ship-readiness}-2026-12-10.md` (new; ship-readiness written at 15:15, after the `git status` above) | Today's independent reviews |
| J. Makefile | `Makefile` (+9) | Adds `sim/*/dual.py`, every `fpga/dual/tests/test_*.py` (exit 2 = "not run" counts as a failure), `board/dual/bom.py`, `test_mul_dsp.py` and `build.py` (about 5 minutes) to `make check` |
| K. Host software | `host/` (new: `motorctl/`, `tests/`, `README.md`) | A CAN FD library and command-line tool. Tested against the Verilog in simulation, never on hardware (`host/README.md`) |
| L. Not to commit | `.claude/` (the worktrees) | Add to `.gitignore` with the owner's agreement |

`board/HANDOVER.md` (this document) is a further untracked file.

### 3.11 What this section does not cover

- No merge was tried, so the conflict list in 3.7 is a forecast from line ranges. Git may find more, or fewer.
- What each WIP change does was read from diffs and the helpers' notes, not checked line by line against the audit
  findings.
- No log of lesson 14 to 16 was found for the protection branch. Its lesson 15 README is unfinished, and the reason
  is not recorded.
- Whether the merged FPGA design still fits the GW5A-25 is unknown until step 2 of 3.9.

---

## 4. Decisions waiting for the owner

**What to take away.** About thirty questions on the two-channel board are the owner's to answer. Claude
has not answered them, or has answered them only for the time being. Four of them stop the first power-up
on a real motor:

- the **speed ceiling** that has to stand in for the brake resistor that was cut;
- the **battery fuse, the lead and pre-charge** (everything between the battery and the board's pads);
- **what releasing a stop does**;
- **the gate driver's settings** (drive strength, dead time, the level of its short-circuit trip).

Five more decide how much current the board may hold, and so what may be claimed for it. They are:
held-current fold-back, register 32 against the trip resistor, the frame temperature, the thermistor
limits, and the shunts. The rest are smaller circuit choices, supply questions and one git question.

This file was put together by reading only. No check, simulation or build was run for it. Every figure
below is copied from the file cited beside it. Where two files disagree, both figures are given.

**Words used here** (besides those at the top of this document).
- **Register 32** is the FPGA's limit on winding current. It resets to 70 A (`fpga/dual/rtl/can_regs2.v`
  line 88, quoted in `board/reviews/lessons-dual-2026-12-10.md`, owner-decision-2).
- **The trip** is the board's own over-current comparator. It switches a bridge off without the FPGA, at
  79.7 A nominal.
- **Pre-charge** means filling the board's capacitors slowly, through a resistor, before the main contact
  closes.
- **OPEN entry N** counts the list `OPEN` in `board/dual/circuit.py` from 0 ("Words used throughout").
  `dual/check.py` prints it.
- **"Blocks"** says what cannot be finished until the question is answered.

---

### 4.A Safety: what the board does when something goes wrong

#### A1. No brake resistor: what keeps the bus voltage down? (speed ceiling, brake resistor, or clamp)

- **Question.** The owner cut the brake resistor (`board/features.md`, "Changed on 2026-12-09", cut 5).
  So what stops a fast motor from driving the bus over its parts' 80 V rating, once a bridge is switched
  off and the battery's path is open?
- **Why it matters.** With the bridge off and the battery's path open, the MOSFETs' diodes charge the bus
  up to the motor's own voltage. Lesson 21 states the rule as bus = 3.70 mV per rpm − 1.4 V for the D5065
  (branch `worktree-agent-a5f06cdf5fdd45424`, `sim/21_faults/README.md`, "The rule for a board with no
  brake resistor"):

  | Bus reaches | At |
  |---|---|
  | 60.3 V (the trip) | 16,650 rpm |
  | 64.4 V (the surge diode's lowest breakdown) | 17,770 rpm |
  | 80 V (gate driver, capacitors) | 21,980 rpm |

  (The audit's finding 12 gives 60.3 V at 16,300 rpm. That is the back-EMF itself, before the two diode drops that
  lesson 21 subtracts.)

  Without field weakening the motor tops out near 13,300 rpm, at 49 V, so on its own it cannot over-volt
  the bus. Field weakening changes that. With 30 A of it the bus reaches 55 V, 52 A takes it to 64.4 V,
  and 60 A takes it to 69 V (66.5 V simulated, held there by the diode). **Nothing in the FPGA limits
  speed today** (`board/reviews/audit-2026-12-10.md`, finding 12; `/tmp/claude-1000/s/375823816851/scratchpad/integration_todo.md`).
- **Options.**
  1. **A speed ceiling in the FPGA.** Keep the line-to-line back-EMF peak under about 58 V. That is
     15,660 rpm for lesson 15's motor (`board/decisions.md` 41 d). It costs nothing on the board. The
     motor gives up speed above 1.18 × base speed.
     - The audit's corrections (finding 12, "corrected fix"): set the limit in volts, not as a share of
       the bus voltage. Make it work even when the motor constant `kff` is 0. Put a ceiling on
       register 6 (field weakening), with 30 A as the default lesson 15 proved safe.
     - It does **not** cover a load that drives the motor faster by itself.
  2. **Put back the brake resistor and its switch** (the old board's `chopper`, 25 parts, `features.md`
     cut 5). This is the only option that also covers a motor driven from outside.
  3. **Do something with the surge diode** (`audit-2026-12-10.md` finding 20, corrected fix 4).
     - Keep the SMBJ58A and enforce option 1.
     - Or drop the diode. The next limit is then the capacitors' 80 V.
     - A bigger part does not help: the SMBJ60A gains only 2.3 V, and the SMBJ75A clamps at 121 V,
       above the 100 V MOSFETs.
     - "A surge diode fails short" is not in Vishay's datasheet, so it is unverified.
- **The reviews recommend** option 1 now (audit 12, lesson 21 proposal A). Write option 2 down as the only
  cure for a motor turned from outside.
- **Blocks.** Any run with field weakening above 30 A. The FPGA item "speed bound" in `integration_todo.md`.
  Closing OPEN entry 8 (`circuit.py`).

#### A2. Battery fuse: breaking capacity, rating when warm, its copper, the lead

- **Question.** What protects the board against a short across the battery, and how is the 95 A corner
  carried?
- **The facts.**
  - **The on-board fuse** is a Bel 0ACH-K100: 100 A, 72 V DC, breaks 1000 A (`decisions.md` 39 a).
  - **It cannot break every short.** A battery that meets `features.md` (0.05 Ω or less) gives 1206 A or
    more at 60.3 V (`decisions.md` 41 b). So a **fuse at the battery's terminals is REQUIRED**, off the
    board. The on-board fuse stays as a backup.
  - **When warm (60 °C)** the fuse is sure only of 83 A. Two channels at their corner take about 95 A,
    worked by hand (2 × 47 A, not simulated; `board/STATUS.md` "Open").
  - **The fuse's copper is short.** Bel asks for 6 oz copper 33 mm wide (6.93 mm²). The layout has
    1.68 mm², 24 % of that (`board/dual/LAYOUT.md`, "OPEN: the fuse's copper").
  - **The lead is short too.** The pads take a 6 mm² wire, rated 54 A by Stäubli (`decisions.md` 42 g).
    The board can draw 61.7 to 95 A (`board/reviews/fmea-2026-12-10.md` H39).
- **Options.**
  - **Fuse:** accept the off-board fuse as a requirement on the builder. Or find an on-board fuse with a
    higher breaking rating (none read). Or require a least loop resistance over 60.3 mΩ, which conflicts
    with the battery row (`audit` finding 2).
  - **95 A:** set register 30 (battery current) under 83 A in total. Or reopen the fuse, for example one
    per channel, which splits the bus in two (`decisions.md` 39 a).
  - **Fuse copper** (`LAYOUT.md`):
    - wider pours either side (the seam is 22 mm);
    - a bus bar or wire soldered across;
    - a heavier-copper board;
    - the fuse off the board.
  - **Lead** (H39):
    - 16 mm² (98 to 100 A), with about 7 mm of drill and larger pads at the seam;
    - or 10 mm² (73 to 75 A), with register 30 held under 73 A;
    - or keep 6 mm² and have the host hold the two channels under 54 A together (about 27 A each).
- **The reviews recommend** writing the battery-terminal fuse into `REQUIRED_OFF_BOARD` (`audit` 2).
  Record the 54 A lead limit now (H39). FMEA H37 adds a BMS or battery-side cut-off "as low as the load
  allows".
- **Blocks.** The battery-entry copper in the layout. Any claim above 54 A from the battery. Closing OPEN
  entry 7.

#### A3. Pre-charge: required, but in what form?

- **Question.** Pre-charge has to happen somewhere. What form does it take, and is any of it on the board?
- **Why.** The gate driver's VDRAIN pin allows 2 V/µs (DRV8353 p10).
  - With 5 mΩ on a short 0.1 µH lead the bus rises at 3.56 V/µs and peaks at 80 V.
  - On the project's own 0.37 µH lead it is 2.23 V/µs and 95 V. A 1 µH lead reaches 103 V.
  - These figures are from the claims audit's correction to `decisions.md` 41 e.
  - The project's own battery and lead give 0.67 V/µs (`audit` 15, corrected fix).
- **Options.**
  1. **Off the board:** an anti-spark plug or a resistor. The OPEN text says only "1 Ω or more". FMEA H38
     asks for more: 1 to about 15 Ω, a dwell of at least 5 RC, and pre-charge at **every** closing
     contact, the isolator switch included. A plain switch on the lead, as `features.md` cut 4 has it,
     breaks that rule each time it is used.
  2. **On the board:** a resistor divider on the 12 V regulator's EN/UVLO pin (LM5164 p14), two
     resistors. The logic then stays off until the bus is near the battery's voltage, which removes the
     upper limit on the resistor (H38).
  3. **On the board:** a pre-charge circuit (`board/questions.md` 25).
- **The reviews recommend** option 1 with H38's wording, and option 2 as the owner's alternative. Do not
  filter VDRAIN: it is the charge pump's reference (`audit` 15).
- **Blocks.** The builder's instructions (`BRINGUP.md` 116, 448). Closing OPEN entry 10.

#### A4. Battery entry: switch, plug, reversed battery

- **Question.** The switch, the plug and protection against a reversed battery: which, and where?
- **The facts.**
  - **No switch on the board:** none that solders to a board breaks 100 A at 50 V DC. It goes on the lead
    and is not chosen (`decisions.md` 39 b). Cost: the board is live whenever the battery is joined.
  - **No plug on the board:** the XT90 looked at is rated 45 A. The leads are soldered to pads (39 c).
  - **Nothing protects against a reversed battery.** It would destroy the board (39 d; 36 g). A keyed plug
    on the lead is the only protection.
- **Options.**
  - A keyed anti-spark plug on the lead. This also answers A3.
  - A contactor or BMS output the host can open (H37 b).
  - Reverse protection on the board: the old board's circuit with a larger MOSFET (36 g). Not sized.
- **Blocks.** The builder's list. OPEN entry 14.

#### A5. What does releasing a stop do?

- **Question.** After the stop wire or the watchdog has cut the bridges, does the motor start again when
  the stop is released, or only after a fresh "clear faults" and "run"?
- **Today.** `SYS_OK` now reaches the FPGA (J1 pin 18, `decisions.md` 41 a), but the FPGA does not read
  it. Releasing a stop with a run command still standing restarts at full voltage (`audit` finding 0;
  lesson 21 finding 2; `BRINGUP.md`, "What stands in the way today").
- **Options.**
  - **(a) Latch, like a trip.** Only "clear faults" brings the motor back (lesson 21 proposal B; audit
    0 item 3). Costs a few flip-flops.
  - **(b) Restart by itself,** but only through the 1.2 ms wake hold and the current slew (audit 0 item 3
    allows this if the owner wants it).
- **Two related choices.**
  - **AND `SYS_OK` into the trip gates' B inputs:** one SN74LVC1G08 per channel. The six gate commands then
    go low within 0.2 µs instead of the driver's "1 ms at most" (lesson 21 B).
  - **Prove the stop once per power-up:** refuse "run" until `sys_ok` has been seen low and then high
    again. This catches a stuck-at-run chain, such as a shorted BAS16. The cost is that the operator
    presses and releases the stop once each time the board is switched on (FMEA H26).
- **The reviews recommend** (a), the latch (lesson 21 B; FMEA H13 and H23: give `sys_ok` a pull-down,
  not a pull-up).
- **Blocks.** BRINGUP stages 5 to 8. The FPGA item "sys_ok input" in `integration_todo.md`.

#### A6. Losing the CAN cable: coast both motors at once?

- **Question.** Pulling the CAN cable, or losing its 5 V, now turns off both motors' drivers at once, and
  the motors coast with no ramp down. Is that what the owner wants?
- **Background.** This came with the stop-line fix of 2026-12-09. It costs 4 parts and the isolator's last
  spare channel (`decisions.md` 38, block 7; `features.md` block 7 notes). It goes against `decisions.md`
  36 b, where a lost link was seen by the FPGA after 10 ms and it ramped down.
- **Options.**
  - Keep the hardware cut (safe, but a limp appendage falls).
  - Go back to the FPGA's 10 ms ramp only.
  - Holding brakes on the same line.
  - The older general question "coast or brake when stopped" is still open (`board/questions.md` 8;
    `features.md` open question 6).
- **The recommendation on file** (`questions.md` 8) is to coast when stopped, with holding brakes on the
  same line.
- **Blocks.** Nothing in the drawing. It sets how the robot behaves on a cable fault.

#### A7. A shorted MOSFET while the motor turns

- **Question.** A MOSFET that fails short while the motor is turning (coasting, towed, or driven by its
  load) shorts the windings. Nothing on the board can stop that current. Accept this, or add a
  phase-disconnect switch?
- **Options.**
  - Accept it and write it down.
  - Add a phase-disconnect switch (not sized; parts and area unknown).
  - A rule that the motor may not be turned from outside while a fault is latched.
  - The FPGA cannot switch on all three FETs of the shorted side on this board as drawn.
  - Source: FMEA H1, corrected fix 3 and 4.
- **Blocks.** Wording in `features.md`, BRINGUP and the OPEN list.

#### A8. A "soft short" across the bus

- **Question.** A part across the bus can fail to a resistance rather than a dead short: a cracked 1210
  ceramic, a worn surge diode, or a regulator. It then draws anything from the logic's own current up to
  about 350 A. The 100 A fuse promises nothing below 350 A, and since IMON (the old board's battery-current
  output) went, no battery current is measured (FMEA H0, H37). What should the board do about it?
- **Options (H37).**
  - **(a)** Put a battery-current reading back: a shunt in the battery return, read by an INA240 and the
    converter, and compared with the FPGA's own estimate of battery current.
  - **(b)** An off-board contactor or BMS output that the host can open.
  - **(c)** Ceramics that fail open: two in series, or a soft-termination part. There are 20 ceramics
    across the bus, not 24 (H0 correction).
  - **(d)** A layout rule keeping bus ceramics away from holes, edges and wire pads.
  - **(e)** A bring-up idle-current test after any reversed connection.
- **Blocks.** Layout rule (d). An OPEN line still to be written.

---

### 4.B How much current the board may hold

#### B1. Held-current fold-back: the bulk capacitors allow about 35 A, the FPGA allows 70 A

- **Question.** Register 32 resets to 70 A with no time limit (`channel_core.v` line 222). The twelve bulk
  capacitors carry 2.47 A each with both motors at 30 A, and are rated 2.98 A. That allows about 35 A held
  in both motors. At 60 A they carry 4.94 A each, at 76 A 6.25 A (`decisions.md` 41 k;
  `sim/09_bus_capacitors/DUAL.md`; lessons-dual owner-decision-6). How is the gap closed?
- **Options.**
  1. **A time limit or I²t limit in the FPGA** (I²t: current squared multiplied by time, a measure of
     heating). It folds back to about 35 A when both channels run above it. No board cost; the allowed
     time at 60 and 76 A must be stated.
  2. **More bulk capacitors.** Board area. Cost about $3 each as a guess (`board/dual/BOM.md`).
  3. **Start one channel's PWM a quarter of a period later.** No board cost; needs a lesson 14 re-run.
     **The files disagree here.** `decisions.md` 41 k and audit 14 say "half a period". The lessons-dual
     review (owner-decision-7) worked out that half a period puts the pulses back on the same instants and
     gives nothing. A quarter (HALF/2 counts) is needed.
  4. **A stall fold-back** (audit 27, corrected fix 2): fold back to a continuous-current register if the
     current stays high while the encoder count does not move. It also covers a dead encoder or a jammed
     rotor.
- **The reviews recommend** that the owner choose. Option 1 or 4 costs nothing on the board.
- **Blocks.** Any claim of 60 A "all day". `features.md` still quotes 60 to 76 A with conditions. OPEN
  entry 9. The "held-current fold-back" item in `integration_todo.md`.

#### B2. Register 32's default against the trip resistor

- **Question.** With real parts the hardware trip can act **below** the current the FPGA allows. Should the
  trip be raised or the limit lowered?
- **The facts.**
  - **Lesson 22** (branch `worktree-agent-aaabf56e3ba05300d`, `sim/22_tolerances/README.md`, "What fails",
    1): with 70 A asked plus 60 A of field weakening, perfect parts reach 78.5 A. The trip is 79.73 A
    nominal and 77.6 A at its lowest. A board at the limits tripped.
  - **Lessons-dual owner-decision-10:** at 76 A the room is 1.97 A nominal and 0.20 A at worst.
- **Options.**
  - **(a) Middle trip resistor 18.7 kΩ → 20.5 kΩ** (R42 to R44, R91 to R93). The trip moves to 83.5 A
    nominal, 77.9 to 90.3 A true, and 81.3 A at the least as the FPGA reads it. It stays under the shunt's
    110 A. Worked by hand only.
  - **(b) Register 32 default 70 A → 66 A.**
  - **(c) 0.1 % resistors in the divider.** Not enough alone: the lowest trip becomes 78.9 A against
    78.5 A.
  - **(d) Raise further to 24.3 kΩ (about ±90.5 A)**, or lower to 65 A, only if the first board shows the
    amplifier's switching-edge dip of 7 A or more. The MOSFETs and fuse at 91 A are not checked
    (owner-decision-9). **Measure first.**
- **A rule on inductance, related** (owner-decision-1): 70 A needs at least 12.9 µH a winding at a 60.3 V
  bus. The owner chooses one of two:
  - cap register 32 after identification at 79.7 A − V_bus / (24 × L × 20 kHz) − 2 A;
  - or only document it.
- **Blocks.** The trip divider's values in `circuit.py`. Register 32's default. `integration_todo.md`
  ("register 32 cap vs measured inductance: owner decision").

#### B3. Frame temperature, thermistor limits, shunt heat

- **Question.** Every heat figure assumes the robot frame stays at 50 °C. What is the frame really, and at
  what temperatures should the FPGA cut current?
- **The facts.**
  - **76 A held still** keeps the MOSFETs under 125 °C only on a frame under 60 °C; 70 A needs it under
    69 °C (owner-decision-5).
  - **Heat into the frame:** both channels at 76 A put about 105 W into it, 69 W at 60 A.
  - **The FPGA reads no temperature.** Both thermistors reach a converter (`decisions.md` 41 l), but
    `ads7038_link.v` asks only for inputs 0 and 1 (lessons-dual fpga-5).
  - **The thermistor part:** TDK B57330V2103F260, 10 kΩ ±1 %, B 3380 K. It is priced by a stand-in part
    (`BOM.md`).
  - **The shunts:** 2.888 W at 76 A. Their rating falls from 6 W at a 70 °C terminal. Half the rating holds
    up to a 73.7 °C terminal; the terminal is assumed at 82 °C. At 70 A the half rule holds to 88.3 °C
    (`decisions.md` 42 n; OPEN entry 1).
- **Options.**
  - **Frame:** the owner states the frame temperature and its cooling. Otherwise 76 A is documented as
    "frame under 60 °C".
  - **Temperature cut-off:** two temperatures in the FPGA, a straight-line fold-back of register 32 from
    the first to zero at the second. A reading at either end of the scale (wire open or shorted) is a fault
    (audit 27). The temperatures themselves are not chosen.
  - **Shunt:** widen phase B's copper (2.8 mm against 4.6 mm on A and C, `LAYOUT.md`). Or fit the 10 W
    CSS4J-4026R-L500F (its derating not read). Or a lower held current.
- **Blocks.** `features.md`'s 76 A row. The FPGA over-temperature item (`integration_todo.md`). BRINGUP 8.9.

#### B4. Gate-drive strength words (IDRIVE)

- **Question.** How hard should the gate driver push the MOSFETs on and off? The choice is between heat in
  the MOSFETs and voltage spikes on them.
- **Today.** The FPGA never writes the driver (`dual_top.v` line 31 holds chip select high), so the driver
  runs at its reset values: 1 A on and 2 A off (SLVSDY6A p60-61). This reverses `decisions.md` 36 d,
  which was Claude's choice, not the owner's (`audit` 10, corrected fix 8). `drv8353_cfg.v` exists but is
  not wired in.
- **Options.**

  | Setting | Spike at turn-off (10 nH assumed) | Switching heat at 76 A | MOSFET at 76 A held still |
  |---|---|---|---|
  | Reset, 1 A / 2 A | 197 V simulated on 100 V parts; about 110 V once source inductance is counted (fpga-7) | 3.2 W (lesson 06) or 1.85 W (lesson 02) | 115 °C |
  | 300 mA / 300 mA (words 0x343 / 0x243) | 95 V | 12.5 W (lesson 06) or 8.2 W (lesson 02): the two estimates disagree | 150 °C (70 A: about 138 °C) |
  | Something between, such as 0.6 A | not worked | not worked | not worked |

  Sources: lessons-dual fpga-6, fpga-7, owner-decision-4, owner-decision-8. The 76 A, 60 A and 70 A
  MOSFET temperatures are from owner-decision-4. Also at reset, 1 A gives 2.2 V/ns, over the driver's own
  2 V/ns.
- **The reviews recommend** choosing the setting with heat and spike in view together. Do not connect the
  driver module at 300 mA while 70 to 76 A held still is allowed (owner-decision-4). Bring the lesson 02
  and lesson 06 heat estimates into agreement first (owner-decision-8).
- **Blocks.** Wiring `drv8353_cfg.v` into `dual_top.v`. BRINGUP stage 8 ("no more than 30 A on the battery,
  and a cool board").

#### B5. The driver's dead time, VDS level and CBC bit

- **Question.** Three more of the driver's settings need the owner's yes or no.
- **Dead time** (the pause between one MOSFET of a pair going off and the other going on). Word W5 is
  0x329 (400 ns, the proposal) or 0x129 (100 ns). The driver's own dead time may add to the FPGA's 417 ns.
  The datasheet does not say. Diode heat at 76 A rises from 1.17 W to 2.24 W, and 1.7 % of the period is
  lost. If 400 ns is kept, lessons 14 and 15 must match it (owner-decision-3; `fpga/dual/DRV8353.md`
  section 3).
- **VDS_LVL** (the voltage across a switched-on MOSFET at which the driver's own short-circuit trip acts).
  The proposal is 0.6 V, not lesson 08's 0.5 V. At 175 °C, 0.5 V can trip as early as 79 A, under the
  board's 80 A; 0.6 V trips at 95 A at the earliest and 275 A at the latest. The power-up value is given
  two ways in the datasheet (0.6 V or 1 V) (fpga-10; lesson 21 G).
- **CBC = 0.** A new PWM edge does not clear a short-circuit trip. No reference; a design decision.
- **Blocks.** The same as B4: words W4 and W5 in `drv8353_cfg.v` and the test's `WANT` (`DRV8353.md`,
  last section).

---

### 4.C Sensors, connectors and cables

#### C1. The encoder's 5 V tolerance

- **Question.** At the supply switch's 610 mA limit an encoder gets 4.748 V from an exact 5 V, over −40 to
  125 °C, against the 4.75 V asked. Once the 5 V regulator's own tolerance is counted, no series resistor
  reaches 4.75 V (`decisions.md` 42 s; 40 e correction).
- **Options.**
  - 0.22 Ω, with 4.75 V treated as typical only.
  - A higher 5 V set point.
  - A lower current limit for the encoder.
- **Blocks.** OPEN entry 5. The encoder port's values.

#### C2. Encoder port choices to confirm

- **End-resistor jumpers open as delivered** (`decisions.md` 41 c). Cost: a builder with a differential
  encoder bridges three jumpers, and the board must print "BRIDGE FOR DIFFERENTIAL". The audit preferred
  this, "subject to the owner's decision" (`audit` 1).
- **No protection diodes on the six signal wires** (40 f). Reopen this if the encoder cable is long or
  leaves an enclosure.
- **The motor thermistor on encoder pins 9 and 10** (`decisions.md` 38, block 8). FMEA H33 proposes
  swapping them: pin 10 for the thermistor, pin 9 for ground. A short to the neighbouring pin then reads
  "too hot" instead of a plausible value. Free to change: the pin order has no reference.
- **The encoder supply's FAULT pin to the FPGA** (audit 27 item 4). Channel 1 has no free pin (41 l).
- **Motor 1's receiver feeds FPGA bank 5**, which the module powers itself. Move the pins to banks 2 and 3,
  or put 1 kΩ in series; the owner checks the delay this adds (`pins` review P33).

#### C3. CAN protection and its cable

- **ESD diode** (`pins` review P29, P28; FMEA H30). The ESD2CAN24 breaks down from 25.5 V. The battery is
  36 to 50.4 V, and the CAN chip itself is rated 58 V. Two options:
  - keep it, and write down that a CAN wire on battery + is not survived, with a rule that the CAN harness
    never meets battery conductors;
  - or find a CAN-FD part with stand-off above 50.4 V and breakdown under 58 V. That window is narrow and
    no part has been read.
- **A PTC or fuse on each board's local load from the cable's 5 V** (H29). Optional. With it, one shorted
  part does not take the 5 V off every node.
- **Hold the CAN chip in standby during the battery side's power-up** (P25). Otherwise a board can put
  dominant bits on the shared bus for up to 4 ms. No channel of the isolator can carry the signal through
  the undetermined band, so this needs another path, or acceptance.
- **Cable 5 V and ground swapped** (`decisions.md` 42 p). Not survived. Reverse blocking on +5V_F would
  answer it: a series Schottky or a P-MOSFET. The connector is keyed.
- **Blocks.** Wording in `features.md` row 7 and `decisions.md` 36 z. No drawing change unless a part is
  chosen.

#### C4. Programming: the ground and the loader

- **Header ground** (`decisions.md` 42 j). The programming header's ground is the battery's negative. A
  programmer on an earthed computer joins the two. Options:
  - a USB isolator, off the board;
  - or programme only with the charger unplugged and nothing else earthed.
  - Sipeed's base board does not help: it shares the same ground.
- **Which loader and programmer** (`BRINGUP.md`, stage 4; `fpga/dual/README.md` section 4). It must be
  open source, and the project rule says ask before installing it.
- **Blocks.** BRINGUP stage 4 and everything after it.

---

### 4.D Smaller circuit choices (each has a cost written down)

| # | Question | Options and cost | Source |
|---|---|---|---|
| D1 | Put back two 22 µF on the 5 V rail? | They were taken out for a reason the claims audit found unsound. With them, an encoder short leaves about 3.8 V instead of 3.1 V (an estimate, not run; the module needs 3.6 V). Cost: two 1210 parts | `decisions.md` 41 i correction; OPEN entry 13 |
| D2 | RUN's slow edge into the may-run gate (12.1 ns/V against 10 ns/V) | Accept it. Or a Schmitt buffer, which breaks audit 18's sum. Or a may-run gate with Schmitt inputs and PG on its own input | 42 r; `pins` P4, P9 |
| D3 | Converter inputs held above AVDD while +3V3 starts | Accepted today (0.54 mA, inside 10 mA). Or a low-leakage Schottky to +3V3_ADC | 42 o; `pins` P2 |
| D4 | Current-filter keep-charged resistor 100 kΩ → 1 MΩ | The fast reading goes from 1 % low to 0.1 % low; recharge from 1.5 ms to 15 ms. Or the FPGA scales readings by 1.0101 | lessons-dual owner-decision-12 |
| D5 | Phase-filter 100 kΩ → 1 MΩ, already done by Claude: confirm | The reading jumps by up to about 26 V for 0.3 ms when the filter is switched in | 42 f; owner-decision-11 |
| D6 | 0.1 % resistors in the 3.3 V regulator's feedback | Rail error −3.1/+4.3 % → about ±2.2 %. Two dearer parts | lesson 22 finding 3 |
| D7 | `VBUS_SENSE` capacitor 100 nF → 10 nF | Bus after a double brake with the battery lost: 74.2 V → 66.7 V. First check what the ADS7038's input needs from its source | lesson 21 proposal F |
| D8 | A field-weakening bit that toggles every tick ends a stop as a switch-off at about 10 A | Hysteresis. Or step-limited targets. Or accept and document | owner-decision-16 |
| D9 | Test points | None are drawn; every probe point in BRINGUP is a part's pad | `BRINGUP.md`, blocked table |

---

### 4.E Buying the parts

#### E1. The FPGA module: Tang Primer 25K

- **Question.** Can the board's one module still be bought?
- **The facts.** SparkFun (DEV-24511) and Core Electronics list it as retired. DigiKey's pages disagree.
  Sipeed's own shop (its AliExpress store) has not been read. The listing price is $25.53; it was $19 at
  launch (`BOM.md`, "Hard to get"; owner-decision-14).
- **Options.**
  - The owner checks Sipeed's shop and the module they already own.
  - Stock up on spares.
  - Choose another module. That means a new socket, pin table, constraint file and fit; none of it has
    been estimated.
- **Blocks.** Ordering. A second module would redo blocks 2 and the FPGA's pin work.

#### E2. The bulk capacitors: Panasonic EEHZS1K101UP

- **Question.** Can the twelve bulk capacitors be bought at all?
- **The facts.** No seller was found in four searches on 2026-12-10. Lesson 09 read the ...UV row of the
  catalogue; `circuit.py` draws the ...UP. The 63 V sister part is not a substitute: it is under the
  72.4 V needed. The price is a $36 guess, 16 % of the board (`BOM.md`; lessons-dual docs-or-check-19).
  The ripple rating has since been read from Panasonic's ZSU sheet (2.98 A, `decisions.md` 41 k
  correction).
- **Options.** Find a seller. Or choose a new part, which sends lesson 09 back for its ripple current, and
  changes B1.
- **Blocks.** The bulk capacitors' footprint in the layout. The B1 sums.

#### E3. Other single-source parts with no stock seen

DRV8353RSRGZR, ADS7038IRTER, CSS2H-2512R-L500F, LM5164DDAR and 0ACH-K100-TE showed 0 at LCSC on
2026-11-29 (11 days old). Other sellers were mostly not read. DF40C-60DS-0.4V(51) may be "not recommended
for new designs" (unconfirmed). The owner decides whether to record second sources before ordering
(owner-decision-15; `BOM.md`). Cheaper choices are listed, none made, in `BOM.md`, "Cheaper choices for the
owner to decide".

---

### 4.F The project itself

#### F1. Rewrite git history to remove a PDF of unconfirmed licence?

- **Question.** `docs/reference/vesc6_open_hardware/Published Schematics/VESC_6_mk4.pdf` (305,653 bytes) was
  taken out of git on 2026-12-09, because its licence is not confirmed. But the commits before that still
  hold it. Should they be rewritten?
- **The facts.** The file came in with commit 49d2279 (2026-11-25) and was removed in commit 8fdcfb4
  (2026-12-09; `docs/reference/vesc6_open_hardware/SOURCE.md`). Both commits are on `origin/main`,
  `origin/mkvi-features` and `origin/mkvi-features-9xjqow` (`git branch -r --contains`).
- **Options.**
  - **Leave it.** No cost. The file stays in public history if the repository is public; whether it is was
    not checked.
  - **Rewrite and force-push.** Every one of the 49 commits on this branch changes its hash. The nine
    `worktree-agent-*` branches and any other clone must be rebased or thrown away. It needs a
    history-rewriting tool; whether one is in Arch's archive was not checked, and the rules say ask before
    adding any other tool.
- **Blocks.** Nothing in the design. Best done before the WIP branches are merged, if at all.

#### F2. Confirm or reverse Claude's choices

`decisions.md` entries 36 to 42 are all headed "Claude's choices, for the owner to confirm". Each row there
has its alternative and cost. The ones that change behaviour are pulled out above: A5, A6, B4, B5, C2 and
D5.

Still open from the first list (`features.md`, "Questions only the owner can answer", 5 to 8):
- what the tip connector carries;
- whether row T (the stop signal) says what was meant;
- several unanswered rows (MkVI 4, 6 to 9, 13; rows A, F, G);
- which permissive licence.

The single-channel board's pending items (`decisions.md` 28, filled vias; `questions.md` 28, "four
decisions only the owner can make") are not repeated here.

---

### What this section does not cover

- **Anything after the 15:08 crash on the three WIP branches** (`b23b4da`, `f8a60cf`, `ca6150a`, "unverified").
  Those helpers may have made some of the FPGA choices above (for example a speed bound or the `sys_ok`
  latch) without the owner. Their diffs were only searched for the word "owner", not read in full.
- **Figures were not recomputed.** Each is as its source gives it, and several are hand sums or rest on an
  assumed 10 nH, an assumed 50 °C frame, or an assumed 82 °C shunt terminal.
- **The order of importance is this file's judgment.** No review ranks the owner's decisions against one
  another.

---

## 5. The road to a first powered board

**What to take away.** Between today (2026-12-10) and a motor turning on the bench there are twelve stages. The
first five are design work and can be done here. Stage 6 is the owner's own review, and nothing gets past it
without the owner (CLAUDE.md, "Tools": "nothing is sent for fabrication without the owner's own review"). The last
six happen on the bench, in the order `board/dual/BRINGUP.md` already sets out. **The biggest unknowns are not in
the circuit.** They are the layout (not finished, and its full router runs are long and heavy), the merge of five
branches that all touch the same FPGA files, and supply: the FPGA module may be retired and several key chips
showed no stock. Nothing below is a promise. The effort figures are rough guesses, and so are the reasons given
for them.

Words used here (merge and branch are explained in section 3 and at the top):

- **Exit check:** the script that must pass before the next stage starts. "Pass" means exit code 0. A line marked
  OPEN passes only while the owner has accepted that item (decisions.md 42, introduction).
- **Layout:** the drawing of the copper on the board, as opposed to the schematic, which says only what joins
  what.
- **Gerbers:** the files a board maker builds from: one picture of each copper, mask and print layer, plus a drill
  file.
- **Bring-up:** powering a new board for the first time, a step at a time, measuring as you go.

---

### 5.0 Stage 0: Make today's work safe (before anything else)

**Why it is first.** The machine crashed at 15:08 today. Most of today's work is not committed.

- **Entry:** now.
- **What is at risk.** The main checkout has 141 uncommitted paths, 93 of them untracked. Among them are the whole
  layout (`board/dual/layout.py`, `layoutcheck.py`, `layoutplanted.py`, `kicad/dual.kicad_pcb`), the bill of
  materials (`bom.py`, `BOM.md`), the bring-up plan (`BRINGUP.md`, `bringup_check.py`) and all of today's
  reviews in `board/reviews/*-2026-12-10.md` (`git status` at about 15:15; six then, seven with ship-readiness).
  At 15:28 the count was 143 paths, 95 untracked: this file and ship-readiness had been added. Three helper branches end in commits named "WIP:
  stopped by a machine crash at 15:08; unverified" (`b23b4da`, `f8a60cf`, `ca6150a`).
- **Tasks:**
  1. Commit the main checkout's state as it stands, with a message that says it is unverified. A commit can be
     corrected later. Work that is lost cannot be.
  2. Leave the three WIP worktrees (`agent-ad96…`, `agent-aa80…`, `agent-a673…`) alone until their notes are read.
     They were locked while their helpers ran; at 15:28 `git worktree list --porcelain` showed none locked.
  3. The project's notes on what is running live in the session scratchpad (`STATE.md`, `integration_todo.md`). A
     reboot or cleanup can wipe that folder. Copy what is still needed into the project, for example as a decisions
     entry or a note in `board/STATUS.md`.
- **Exit check:** none can be run safely yet. `git status` should show nothing that matters left uncommitted.
- **Effort:** under an hour.
- **Risks.** Committing build outputs by mistake. Branch `worktree-agent-a67312b2bbf4fd166` already did this: its
  WIP commit adds 74 files (772,337 lines) under `fpga/dual/build/` and `sim/14_closed_loop/build/`, two of them
  precompiled headers of about 87 MB each,
  and turns `docs/datasheets` into a symbolic link (`git diff --summary 12d633c ca6150a`). Datasheets must stay out
  of git (CLAUDE.md, "Tools").

---

### 5.1 Stage 1: Finish and merge the FPGA work

**Why.** Every stop the board relies on goes through the FPGA's code as well as the hardware, and the audit's
safety findings are FPGA findings: `board/reviews/audit-2026-12-10.md` findings 0, 3 to 13 and 21 to 27.

- **Entry:** stage 0 done.
- **The five branches** are described in 3.1 to 3.6, with the order to bring them in (3.8) and what to rerun after
  each (3.9).

  **They overlap.** Lessons 21 and 22 both change `sim/14_closed_loop/sim.cpp`. The three WIP branches all change
  `fpga/dual/rtl/dual_top.v`. Two of them change `channel_core.v`, and two change `can_regs2.v`. Merge them one at a
  time and run the FPGA tests after each.
- **Then the integration list** (Appendix A, 13 items). Grouped:
  1. **Gate-driver setup.** Wire `rtl/drv8353_cfg.v` in, using the hunks in `fpga/dual/DRV8353.md` section 6,
     which have never been applied, built or simulated. Add the driver's serial model to `sim.cpp`, and
     `fit.py`/`build.py`/`rig.py`/Makefile lines. Until this is done the drivers run at their reset settings.
     BRINGUP's hazards table works that out as a ceiling of 30 A on 50.4 V (`BRINGUP.md`, "Gate drivers at their
     reset settings").
  2. **`sys_ok`.** A low on `sys_ok` is a stop. It latches like a trip, needs a new run command, and makes the
     driver setup run again (`DRV8353.md` section 7, first item). The pin gets a pull-**down**, not a pull-up
     (FMEA H23, `board/reviews/fmea-2026-12-10.md`). Also FMEA H13: the FPGA answers TRIP with a ramp, not a stop.
  3. **The limits in `circuit.py`'s FPGA_MUST** (`board/dual/circuit.py` lines 1288-1295): back-EMF under 58 V line
     to line (a speed bound taken from the measured flux); about 35 A held across both motors, or a time limit
     (bulk capacitors); act on the two thermistors.
  4. **Lesson 21's FPGA findings:** restart after a stop must be latched; starting into a turning motor; 'clear'
     refused above base speed; detect a dead encoder or a slow encoder error.
  5. **Smaller items:** the slow filter's SAMPLE_LAG; a minimum pulse width; a check on the dead-time counter's
     width; lesson 22's ADS7038 CAL bit and more `identify.v` steps.
  6. **Lessons 14 to 16's weak checks:** `board/reviews/claims-2026-12-10.md` findings 11 to 26 (for example 13,
     "stop check has no lower bound"; 17, "a check that can never fail").
  7. **Owner choices that block code:** register 32 against inductance (lessons-dual owner-decision 1); dead time
     W5 (owner-decision 3); gate current W3/W4, which is a trade of heat against switching spike (owner-decisions 4
     and 8).
- **Exit check:** each `fpga/dual/tests/test_*.py`, then `fpga/dual/test_motion.py`, `test_cst.py` (it fails
  today: the `sys_ok` port is in `circuit.py` but not in the code, claims finding 40), `test_mul_dsp.py`,
  `fpga/dual/build.py` (it must still fit and meet 36 MHz), `sim/14_closed_loop`, `15_limits` and `16_identify`'s
  `run.py`, then `sim/21_faults/run.py` and `sim/22_tolerances/run.py` with each finding either fixed or written down
  as accepted by the owner. All of these are in the `Makefile` (lines 3 to 14). Lessons 21 and 22 need no new line: the `sim/*/run.py` loop
  picks them up once merged, and their deliberate failures will then stop `make check` (3.2).
- **Effort:** guessed at several working sessions. The merges alone are one. Each integration group above is
  probably one session, with its tests.
- **Risks.**
  - **Room in the FPGA.** It is 78 % full (18,028 of 23,040 LUT4). The most it was seen to place leaves about 1,300
    places at most (`board/STATUS.md`, "FPGA code"). The driver setup, `sys_ok`, temperature, speed bound, current
    fold-back and encoder-loss logic all add to that. If it no longer fits, something has to be cut or moved.
  - **Machine load.** Simulation, nextpnr and the router crashed the machine today. Run them one at a time.
  - **What simulation cannot prove.** The PLL locking with apicula's loop-filter numbers, and the multiplier blocks
    as configured, are known only on a real module (`fpga/dual/README.md`, "The PLL" and "Not checked").

---

### 5.2 Stage 2: The owner's decisions (can run alongside stage 1)

**Why.** Many items are waiting on a choice only the owner can make. Each one blocks code, circuit or layout.

- **Entry:** any time. It is best done early, because stages 1, 3 and 4 depend on it.
- **Tasks.** Gather into one list, with a recommendation for each:
  - decisions.md entries 35 to 42, all headed "Claude's choices, for the owner to confirm" (`board/decisions.md`
    lines 863-1440);
  - the 16 `owner-decision` items in `board/reviews/lessons-dual-2026-12-10.md` (inductance against the current
    limit, trip margin, dead time, gate current, the frame's temperature, the bulk capacitors, PWM offset between
    channels, 0.1 % trip resistors, the CAN end resistor, the module's supply, part stock);
  - the items in `circuit.py`'s OPEN list (lines 1318-1352) that offer options: the shunt at 76 A, RUN's slow edge,
    the encoder's 5 V, the programming header's ground, swapped CAN power, the converter inputs at start-up, the
    fuse's copper (`board/dual/LAYOUT.md`, "OPEN: the fuse's copper");
  - the two parts required off the board: a fuse at the battery that breaks 1206 A or more, and pre-charge
    (`circuit.py` REQUIRED_OFF_BOARD, lines 1282-1287). Also the battery switch and plug, which are chosen by no
    one yet;
  - the open-source loader and programmer for the module (`fpga/dual/README.md` section 4, "NOT DONE");
  - the FMEA's 40 hazards (H0 to H39, `board/reviews/fmea-2026-12-10.md`): which ones get a part, which a check,
    and which are accepted. H0 (a partial short across the bus burns with nothing to see or clear it) and H1 (a
    shorted MOSFET with the motor turning) are the hardest. Neither has a cheap answer on this board.
- **Exit check:** each choice written in `board/decisions.md` as confirmed, and the feature rows marked in
  `board/features.md`. No script tests this. Then the OPEN lines in `board/dual/check.py` match the accepted list.
- **Effort:** guessed at two or three sittings for the owner, with plain-language notes prepared beforehand.
- **Risks.** The list is long and technical, and the owner is new to the field (CLAUDE.md). A choice made without
  understanding it is worse than one left open. Each item needs its cost said plainly.

---

### 5.3 Stage 3: Close the circuit

- **Entry:** the stage 2 choices that touch the circuit are made.
- **Tasks:**
  1. Apply the chosen fixes in `board/dual/circuit.py`. The candidates already proposed: lesson 21's AND of
     `SYS_OK` into the trip gates' B inputs, and VBUS_SENSE 100 nF to 10 nF; lesson 22's 20.5 kΩ middle trip
     resistor (or a 66 A default limit) and 0.1 % rail feedback resistors (`integration_todo.md`); whatever the
     FMEA answers become.
  2. **Test points.** BRINGUP lists their absence as blocking every stage ("no test points are drawn: each probe
     point in this document is a part's pad", `BRINGUP.md`, "What stands in the way today").
  3. The stale OPEN item "a PLL is needed" (`circuit.py` OPEN, second-last entry) is answered: the PLL exists
     (`fpga/dual/README.md`). The "no board layout" entry (last) is also stale (claims findings 2 and 4).
  4. Refresh the bill of materials: prices were last read on 2026-11-29 to 12-06, and the price tool needs
     Selenium, which this machine no longer has (`board/dual/BOM.md`, "How far to trust the prices"). $36 of the
     $224 is a guess (the bulk capacitors) and $39.51 is from search summaries. Find second sources for the parts
     that showed no stock at LCSC: DRV8353RSRGZR, ADS7038IRTER, CSS2H-2512R-L500F, LM5164DDAR, 0ACH-K100-TE
     (lessons-dual owner-decision 15). Confirm that the Tang Primer 25K can still be bought (owner-decision 14:
     listed as retired by two shops).
  5. Every new connection to an IC gets its datasheet log entry (CLAUDE.md, "Verification"; `board/dual/pinlog/`).
- **Exit check:** `python3 board/dual/check.py` exits 0. On 2026-12-10 at 14:48 it gave 85 PASS, 6 FAIL, 11 OPEN
  (`board/STATUS.md`). Of the six FAILs, four were new checks for decisions 42 f, g, i and j and have since been
  answered in the circuit, and two are part 12, the layout. Also `python3 board/dual/bom.py`; every
  `sim/*/dual.py` (Makefile line 4); lessons 17 to 20's `run.py`; and `python3 board/dual/bringup_check.py`, which
  fails if a figure in BRINGUP no longer matches the design.
- **Effort:** guessed at one or two sessions, plus a re-run of the block simulations.
- **Risks.** Each circuit change moves figures in BRINGUP, the lessons and the layout. Fixes made in a hurry have
  already created new findings once (decisions.md 41 and 42 each found faults the checks had passed). Parts with
  no stock may force a redesign of a block: the gate driver and the converter have no drop-in second source listed.

---

### 5.4 Stage 4: Finish and check the layout

- **Entry:** the circuit is frozen. Every later change costs a re-route.
- **Where it stands.** Every part is placed, the power copper is drawn and measured, and the signals are partly
  routed. The layout does not have the audit's 22 new parts and it fails its checks (`board/dual/LAYOUT.md`;
  `board/STATUS.md`, "The two-channel board"). The footprints changed in 42 b and g (R104 to 1206; 6 mm² wire pads,
  7 mm across) are not in it either (decisions.md 42, "Not covered").
- **Tasks** (from `LAYOUT.md`):
  1. Place the new parts and re-run `layout.py` through every stage.
  2. Move the gate-driver capacitors within 4 mm. Seven of eight are 8 to 28 mm away today.
  3. Widen phase B's copper at the shunt. It narrows to 2.8 mm against 4.6 mm for A and C, which gives a 32 °C
     rise, and it feeds the shunt-temperature problem in OPEN.
  4. Carry out the owner's fuse-copper choice. The board has 24 % of the copper Bel asks for.
  5. Read a board maker's rules for 2 oz outer copper ("no board maker's rules for 2 oz copper were read").
  6. Print "BRIDGE FOR DIFFERENTIAL" by the encoder jumpers (decisions.md 41 c), the module outline and pin-1 mark
     (OPEN: "the module can be plugged in half a turn round"), and the test points. The first two, and the battery
     + / − marks, were added to `layout.py` by 15:04 and are checked by `layoutcheck.py` part 4b, which has not yet
     run (2.7). The test points are not drawn.
  7. Ground stitching vias, hand-laid socket fan-out, decoupling distances for each small chip ("Not done" in
     `LAYOUT.md`, "Signals").
  8. Fill in `LAYOUT.md`'s results: the file still ends in `RESULTS_PLACEHOLDER`.
- **Exit check:** `python3 board/dual/layoutcheck.py` (power copper, fuse, sockets, isolation gap, driver
  capacitors, KiCad's rule check with schematic parity, unrouted nets) and `layoutplanted.py`, both through
  `board/dual/check.py` part 12. Then `kicad-cli pcb drc --schematic-parity` with no errors (CLAUDE.md,
  "Verification"). Then `make check` as a whole. **Note:** the Makefile runs `board/*/check.py` in alphabetical
  order (`Makefile` line 17). `board/channel/check.py` (the single-channel board, 10 failing lines on 2026-12-09,
  `board/STATUS.md`) comes first and stops it. The owner should decide whether that board stays in `make check`.
- **Effort:** the largest stage, guessed at several sessions. The left half alone routes in about 15 minutes
  (`LAYOUT.md`, the stage table), but the single-channel board's full runs took about 3½ hours and were killed once
  for memory (`board/STATUS.md`, "Why there is no newer board").
- **Risks.**
  - **The router on this machine.** One run on 2026-12-09 held 3.3 GB (`run1.memory.log` in the scratchpad), and
    the machine crashed under load today. Run one routing job at a time, never alongside simulations or nextpnr.
  - **New router faults.** Each one becomes a case in `tools/router/cases.py` first (CLAUDE.md;
    `tools/router/CASES.md`), which takes time.
  - **Room.** The 6 mm² wire pads are larger than the old ones. The column pitch is 12 mm, and decisions.md 42 g
    says the pad plus its gaps is under it. Whether the router still finds paths is not known.
  - **What no check here covers:** stray inductance of the power loop (BRINGUP: "the largest unknown"), heat over
    hours, radio noise.

---

### 5.5 Stage 5: Make the files a maker needs, and a review package

- **Entry:** stage 4's checks pass.
- **Tasks:**
  1. **No script makes fabrication files today.** Searching `board/dual/` and `board/*.md` finds no Gerber, drill,
     pick-and-place or assembly drawing output. Write one that calls `kicad-cli` and keep it in the project, so it
     can be re-run (CLAUDE.md, "Tools").
  2. Check the files against the chosen maker's limits: hole sizes and gaps, 2 oz copper, the 0.15 mm tracks at the
     sockets. The single-channel board failed this once ("two holes overlap (gap −0.10 mm)", `board/STATUS.md`).
     The makers' pages are in `docs/reference/fabricators` (`board/dual/layout.py` line 107).
  3. A final bill of materials with order codes and real stock (decisions.md 42 e; `BOM.md`).
  4. A review package for the owner: renders of each layer, the open list with what each item costs, the BRINGUP
     hazards table, and the off-board parts.
  5. What a maker and an assembler still need besides the files: a fabrication spec (stack-up, finish, via fill),
     a stencil thickness, fiducials, a reflow profile, and the mechanical parts in the BOM
     (`board/reviews/ship-readiness-2026-12-10.md`, the buyer's and assembler's gaps; 2.7).
- **Exit check:** the new export script, a check that its files match the board (layer count, drill count, outline),
  `make check`, `board/dual/bom.py`.
- **Effort:** guessed at one session.
- **Risks.** A maker's 2 oz copper rules may force wider tracks and gaps than the 0.2 mm used, which would mean a
  re-route (`LAYOUT.md`, "Why 2 oz outside").

---

### 5.6 Stage 6: The owner's own review (always)

- **Entry:** stage 5's package exists.
- **Tasks.** The owner reads the package and confirms or refuses each open item. Then the owner decides to order.
  CLAUDE.md marks this rule **always**: "nothing is sent for fabrication without the owner's own review." Claude
  cannot do this stage, cannot shorten it, and cannot place the order.
- **Exit check:** the owner's sign-off, written in `board/decisions.md` in the owner's own words.
- **Effort:** the owner's time. Unknown.
- **Risks.** Findings at this point send the work back to stage 3 or 4. That is the review doing its job.

---

### 5.7 Stage 7: Ordering

- **Entry:** the owner's sign-off.
- **Tasks:**
  1. Order the boards and, if assembly is done at home, a solder-paste stencil.
  2. Order the parts, including the module or modules. Buy spares of the parts most likely to be destroyed in
     bring-up: the MOSFETs, gate drivers and shunts.
  3. Order the parts needed off the board: the battery fuse (1206 A or more), pre-charge (an anti-spark plug or 1 Ω
     or more), an isolator switch, and wire of the gauge decided in stage 2 (decisions.md 42 g: 6 mm², 54 A).
  4. Order the bench equipment in `BRINGUP.md`'s "Equipment" table: two floating bench supplies, scope probes
     rated over 100 V, a DC current clamp, a CAN FD adapter, the 1.5 kΩ test resistors, a discharge resistor, and a
     **programmer, which is not chosen yet**.
  5. Possibly a USB isolator for programming. The programming header's ground is the battery's negative (OPEN; 42 j).
- **Exit check:** everything on the BRINGUP equipment list is in hand. No script covers this.
- **Effort:** the owner's time, plus delivery times that are not read from any maker here.
- **Risks.** Stock (stage 3, item 4). Prices are dated. Taking the snippet and guess figures as quotes is a mistake
  (`BOM.md`).

---

### 5.8 Stage 8: Assembly and inspection (BRINGUP stage 1)

- **Entry:** boards and parts in hand.
- **Tasks.** Assemble, by a maker or by hand. Whether any package has a pad underneath that is hard to solder by
  hand should be read from each datasheet before choosing. Then BRINGUP stage 1: look under a magnifier, then
  measure rows 1.1 to 1.14 with no power (bus, rails, motor pads, MOSFET gates, the 17 pulled-down lines, the
  isolation gap).
- **Exit check:** every row 1.x inside its band. Run `python3 board/dual/bringup_check.py` first to confirm the
  document still matches the design (`BRINGUP.md` introduction).
- **Effort:** a day or two at the bench, guessed.
- **Risks.** Solder bridges at fine-pitch pins, which the FMEA singles out (H5, H10 to H12, H19, H34). A module
  plugged in half a turn round (OPEN).

---

### 5.9 Stage 9: First power, no motor (BRINGUP stages 2 to 5)

- **Entry:** stage 8 passes. Stage 1's FPGA work is merged and `fpga/dual/build.py` has produced the file to load
  (row 4.0).
- **Tasks:**
  - Stage 2: 24 V, 300 mA limit, no module. Check the rails (rows 2.1 to 2.14).
  - Stage 3: the stop line and watchdog, with a meter, cable side from its own floating 5 V supply (rows 3.1 to
    3.13).
  - Stage 4: fit and load the module. This is **blocked today**: no loader or programmer is chosen (BRINGUP,
    "What stands in the way today"). First test of the PLL locking. The host tool talks to a real adapter for the
    first time (`host/motorctl/transport.py` is "UNTESTED"; `host/README.md`).
  - Stage 5: gate drive, no motor: dead time 417 ns, gate voltages, nFAULT high (rows 5.1 to 5.11).
- **Exit check:** each row in its band, recorded. `host/tests/` should pass before the host tool touches hardware.
- **Effort:** guessed at a few bench sessions.
- **Risks.**
  - The PLL may not lock with apicula's settings (`fpga/dual/README.md`). There is then no clock and no fallback.
  - A new module ships with a design that is not ours and can drive the gate pins (FMEA H36).
  - The trip latches' state at power-up is not defined (BRINGUP hazards table).
  - The bus capacitors hold charge for up to 111 s after power-off (hazards table).

---

### 5.10 Stage 10: First current, with the hardware trip proven first (BRINGUP stage 6)

- **Entry:** stage 9 passes.
- **Tasks.** Fit 1.5 kΩ across R43 and R92 to bring the trip down from 80.2 A to 10.8 A. Prove the trip statically
  (rows 6.1 to 6.4). Then 4 A into the motor, then 17 A to make it trip (6.5, 6.6). Show that the FPGA's own limits
  did not act (6.7). Measure overshoot at the switching edge (6.8). That is the first measurement of stray
  inductance, which replaces the 10 nH assumed in the 30 A ceiling.
- **Exit check:** the 6.x rows. Also lessons-dual owner-decision 9: measure the trip input at a switching edge for
  false trips.
- **Risks.** This is the stage most likely to destroy the first board, which is why the trip is scaled down
  (`BRINGUP.md`, "Why scaled").

---

### 5.11 Stage 11: First motor turning (BRINGUP stage 7)

- **Entry:** stage 10 passes, test resistors still fitted.
- **Tasks.** Identify the motor at a safe current and compare with lesson 16. Turn it slowly, with the rotor free.
- **Exit check:** BRINGUP's stage 7 table. Identified resistance, inductance and flux close to the motor's figures.
  Lesson 22 warns that inductance noise put one board in twelve outside 10 %.
- **Risks.** Encoder direction and zero (audit findings 5 and 6, which the WIP motion fixes address). A slow encoder
  fault is not detected until stage 1's item 4 is done.

---

### 5.12 Stage 12: Full power, on a battery (BRINGUP stage 8)

- **Entry:** stage 11 passes. **The gate-driver setup is merged and has been measured.** Without it, the ceiling
  is 30 A on 50.4 V (row 8.3). Battery fuse, pre-charge and isolator switch fitted.
- **Tasks.** Remove the test resistors and measure the thresholds again (8.1). Raise the current in steps and stop
  at the first row that binds: register 32 at 70 A; about 35 A across both motors (8.4); battery draw under 83 A;
  set the charge limit, which is **no limit** after reset (8.6); over-voltage 58.2 to 63.1 V; heat. Watch the
  MOSFETs' temperature by hand until the FPGA reads the thermistors.
- **Exit check:** the 8.x rows. **Not covered by any document:** how long any current above the continuous figure
  may last, field weakening on hardware, and heat over hours (`BRINGUP.md`, "What this whole document does not
  cover").
- **Risks.** The bulk capacitors at more than about 35 A held. The shunts at 76 A on a warm frame (OPEN). The frame
  must stay under 60 °C for 76 A held (owner-decision 5). Back-EMF above 58 V if a bridge cuts at high speed with
  the battery's path open (FPGA_MUST).

---

### 5.13 The order, at a glance

| # | Stage | Blocked by | Exit check |
|---|---|---|---|
| 0 | Make today's work safe | nothing | `git status` clean of real work |
| 1 | Merge the FPGA work, then the integration list | 0; owner choices on W3/W4/W5 and register 32 | `fpga/dual/tests/*`, `test_cst.py`, `build.py`, `sim/14-16`, `sim/21`, `sim/22` |
| 2 | Owner's decisions | the prepared list | written in `decisions.md` and `features.md` |
| 3 | Close the circuit | 2 | `board/dual/check.py`, `bom.py`, `sim/*/dual.py`, lessons 17-20, `bringup_check.py` |
| 4 | Finish the layout | 3 frozen | `layoutcheck.py`, `layoutplanted.py`, `kicad-cli pcb drc --schematic-parity`, `make check` |
| 5 | Fabrication files and review package | 4 | a new export script (none exists), `bom.py` |
| 6 | **Owner's own review** (always) | 5 | the owner's sign-off |
| 7 | Ordering | 6; programmer chosen | the equipment list in hand |
| 8 | Assembly; BRINGUP 1 | 7 | rows 1.x |
| 9 | First power; BRINGUP 2 to 5 | 8; a loader | rows 2.x to 5.x |
| 10 | Hardware trip proven; BRINGUP 6 | 9 | rows 6.x |
| 11 | First motor; BRINGUP 7 | 10 | stage 7 table |
| 12 | Full power; BRINGUP 8 | 11; gate-driver setup merged | rows 8.x |

**What this section does not cover.** No script was run to write it. Every count is quoted from the files named,
and those files say when their own figures were taken. The effort figures are guesses, not measurements. Delivery
times and the makers' rules were not read.

---

## 6. Risks and unknowns

**What to take away.** Nothing of the two-channel board has been built, loaded or measured. Every figure in this
project is what a datasheet, a hand sum or a simulation says. This section lists what is *assumed* or *unverified*
and could go wrong on the first real board. Each entry says why it matters, which bring-up step or measurement will
show it (`board/dual/BRINGUP.md` stages 1 to 8), and what to do if it goes wrong. Five stand out:

1. **The gate drivers are never configured** by the FPGA as committed, so they run at their strongest settings.
   On an assumed 10 nH of stray inductance that is a 197 V spike on a 100 V MOSFET. The fix (300 mA) costs heat.
   Neither has been settled.
2. **The stray inductance itself (the "10 nH") has never been worked out from the layout or measured.** Every
   turn-off spike figure rests on it.
3. **The clock (PLL) and the multiplier blocks have only ever been checked by open-source tools,** never on a
   part. If either fails, the board does not run at all. The board stays safe, but it is dead.
4. **Several power limits sit below what the FPGA is allowed to ask for:** the bulk capacitors (about 35 A in both
   motors), the 6 mm² wire pads (54 A), the fuse warm (83 A), the frame temperature (60 °C for 76 A). Nothing in
   the FPGA enforces any of them yet.
5. **Supply:** no seller was found for the twelve bulk capacitors, and the FPGA module is listed as retired by two
   shops.

Sources are cited as file paths. Branch names are given where a source exists only on a work branch. Line numbers
were read on 2026-12-10 and will move.

**What this section does not cover.** Nothing was run to write it: no simulation, build or check. The work
branches that stopped in the machine crash at 15:08 (`worktree-agent-ad96181e54eda64b9`,
`worktree-agent-aa80f6f69bc6162e8`, `worktree-agent-a67312b2bbf4fd166`) were read only in part. Their commits say
"WIP ... unverified" (`git log` on each).

---

### Words used here

- **PLL** (explained at the top). **Locked** means it is keeping step with its input. The **loop filter** is a set of settings
  that decides whether, and how cleanly, it locks.
- **DSP / multiplier block:** a ready-made multiplier inside the FPGA chip. The design uses five.
- **Bitstream:** the file loaded into the FPGA that sets it up as our design. Here it is `tang25k.fs`.
- **Stray (parasitic) inductance:** the inductance that the copper loop between the capacitors and the MOSFETs has
  whether we want it or not. When current is cut fast, it makes a voltage spike.
- **Ripple current:** the pulsing current that the bulk capacitors supply at each switching edge. It heats them.
  Each capacitor has a rated maximum.
- **Derating:** a part's rating falling as it gets hotter.
- **Duty:** the share of each switching period for which the high-side MOSFET is on.
- **Common mode:** the voltage that both inputs of an amplifier share. For the in-line current amplifiers (INA240)
  it jumps between 0 V and the bus at every edge.
- **EMI (electromagnetic interference):** radio-frequency noise a board gives off, or picks up.
- **Single source:** a part made by one maker only.

---

### 6.1 The FPGA and its module

#### a. Does the PLL lock with apicula's loop-filter settings?

- **What is assumed.** Gowin's guide gives no table for the loop filter (ICP_SEL, LPF_RES, LPF_CAP). It leaves them
  to Gowin's own software, which is not open source. apicula's `gowin_pack` ignores what the Verilog asks for and
  writes values of its own: ICP_SEL 130, its fifth resistor, LPF_CAP 0. Whether the PLL locks with them is
  **not verified** (`fpga/dual/README.md`, "The PLL"; `board/datasheet-log.md`, "Unverified", around line 1673).
  Two more points are unknown:
  - What the PLL's output does before lock.
  - What it costs in jitter that nextpnr brings the 50 MHz to the PLL over the ordinary clock network. apicula has
    no direct pin-to-PLL wire for ball E2 (`fpga/dual/README.md`).
- **A second gap:** as committed, the PLL's reset input is tied low (`fpga/dual/rtl/tang25k_top.v` line 125,
  `.RESET(1'b0)`). Gowin says a PLL that started on an unstable input clock must be reset (UG306 p74, quoted in
  `board/reviews/audit-2026-12-10.md` finding 25). A fix has been written on `worktree-agent-a67312b2bbf4fd166`: a
  16-clock reset pulse after 2^20 clocks without lock (commit `ca6150a`, `tang25k_top.v` section 3a). It says of
  itself "NOT KNOWN: whether a reset makes a real PLLA lock that did not", and the commit is marked unverified.
- **Why it matters.** Without lock the design never leaves its hold (`fpga/dual/README.md`, "The hold"). The bridges
  stay off (safe), but the board does not answer on CAN and the watchdog line stays low. From outside it looks
  dead.
- **How it will be found out.** BRINGUP stage 4:
  - row 4.4: WDT_KICK, a 20 kHz square wave, appears only once the design runs on the PLL's clock;
  - row 4.7: the `status` read over CAN.
  - A frequency counter or scope on WDT_KICK also checks the clock rate: 20 kHz is 36 MHz / 1800.
- **If it goes wrong.**
  1. First, see whether the reset fix (once merged) brings lock back.
  2. Then try other loop-filter values. That means changing apicula's choice, which is a change to an outside
     open-source tool. Ask the owner first.
  3. A fallback not checked here: run the design straight from the 50 MHz with no PLL. Seed 1 times the 36 MHz
     domain at 65.7 MHz (`fpga/dual/README.md`), so 50 MHz should close timing. But every constant tied to 36 MHz
     would change, and lessons 14 to 16 would need to be run again. Those constants include the PWM period
     (HALF = 900), the dead time (DEAD = 15) and the converter lags.

#### b. Do the multiplier blocks multiply correctly?

- **What is assumed.** The five multipliers are Gowin MULTALU27X18 blocks (`fpga/dual/rtl/mul_dsp.v`). There is no
  open simulation model of that block. apicula's mapping of it sets fuses that its own authors mark unknown
  (`board/datasheet-log.md` around line 1666). The simulations use plain Verilog (`a * b`) instead, and the two
  "cannot be proven to be the same" (`fpga/dual/README.md`, "The multipliers").
- **Why it matters.** A wrong product makes wrong currents and voltages in the control loop.
- **What protects against it.** `mul_dsp.v` works out eight known products after every reset. If one is wrong, the
  channel refuses to run and sets status bit 10. `fpga/dual/test_mul_dsp.py` plants four kinds of fault in each of
  the five places and sees the refusal each time.
- **What the self-check does not cover:** a fault that shows only on other numbers, only when warm, or only
  sometimes late (`fpga/dual/README.md`).
- **How it will be found out.** BRINGUP row 4.7: "multiplier bad: no". A fault the self-check misses would show
  later:
  - stage 6, row 6.5: the current read back in register 10 against a clamp meter;
  - stage 7: identification figures that are far off the motor's datasheet.
- **If it goes wrong.** The easy fallback is closed. Built from ordinary logic, the multipliers take the design to
  94 %, and nextpnr could not place it (`fpga/dual/README.md`, "How full it can get"). The choices left are to
  share one multiplier between users in time, or to drop a feature. Neither has been tried.

#### c. Timing taken from open tables

- **What is assumed.** Every delay comes from apicula's tables. Gowin publishes no such table
  (`fpga/dual/README.md`, "Not checked").
  - nextpnr 0.11.1 has no delay figures for the multiplier blocks and leaves them untimed. `build.py` adds them up
    itself, using apicula's largest multiplier figure (3.78 ns). Which row of that table is this block's is not
    known.
  - Clock skew is taken as zero.
  - Paths between the 50 MHz and 36 MHz clocks are not timed. Only the lock logic crosses, through two
    flip-flops.
- **The margin is large.**
  - The 36 MHz clock could run at 65.7 MHz (seed 1). Three seeds spread over about 8 %.
  - The worst multiplier path is 8.17 ns of 27.78 ns. The block could take 23 ns before that path fails.
- **How it will be found out.** Only by behaviour: the design runs, the multiplier self-check passes, and stage 6
  and 7 readings agree with the meter and the motor. No bring-up step measures a timing margin directly.
- **If it goes wrong.** Timing errors that come and go would look like random faults. Lowering the clock (for
  example, the PLL's divider) would show whether timing is the cause, but it changes the PWM constants (see a).

#### d. The pins while the FPGA loads, and a design that is not ours

- **What is assumed.** While loading, the FPGA pulls every pin up weakly, by up to 400 µA (Gowin).
  - The board's 1.5 kΩ pull-downs then hold the 17 gate-chain lines at 0.22 V, and at 0.60 V at most, against the
    0.8 V a gate reads as low (`board/dual/BRINGUP.md`, the stage 4 pin table; `board/decisions.md` 39 e and 40 g).
  - The work branch's `fpga/dual/POWERUP.md` (commit `ca6150a`) adds that Gowin's documents say both "float" and
    "pulled up" for different moments, and that the pull-downs hold in either case.
  - **Not known:** whether a pin can pulse at the instant the loaded design takes over (BRINGUP stage 4, "Not
    covered"; `fpga/dual/README.md`).
- **A wider case (FMEA H36):** a module whose flash holds someone else's design can drive every pin. A spare, a
  demo image or an old project are all examples. The pull-downs only win against pins that are not driven. The
  only safeguard is a bring-up step for the first board: the cable side is left unpowered, so RUN is low
  (`board/reviews/fmea-2026-12-10.md`, H36).
- **How it will be found out.** BRINGUP row 4.3: scope on an INL line, triggered on the 5 V rail, during loading.
  Expect under 0.8 V, about 0.22 V.
- **If it goes wrong.** Stronger pull-downs: this costs module current, 2.2 mA per line driven high at 1.5 kΩ
  (`board/decisions.md` 39 e). For H36, the fix the FMEA proposes:
  - a written rule: any new module is first loaded with the stop wire open;
  - the host refuses "run" unless the design's identity register matches.

#### e. Room left in the FPGA, against the work still to go in

- **What is known.** `fpga/dual/fit.py` counts 17,436 places for the design that placed (seed 1). A trial of
  18,759 did not place. "The room left is at
  most some 1,300 places" (`board/STATUS.md`, the FPGA row; `fpga/dual/README.md`).
- **What still has to go in** (the integration list, Appendix A):
  - the gate-driver writer: 106 places for both channels (`fpga/dual/DRV8353.md` section 1);
  - reading `sys_ok`;
  - a back-EMF speed bound;
  - a time limit on held current;
  - reading the thermistors;
  - a second sample lag for the slow filter;
  - sampling twice a period for the INA240 (6.4 d);
  - a minimum pulse width;
  - detecting a lost encoder;
  - the audit's fixes on the three work branches.
- **Why it matters.** The safety items cannot be left out, and their total size is unknown.
- **How it will be found out.** `fpga/dual/build.py` after each item is merged. This is a desk check, not a
  bring-up step.
- **If it goes wrong.** Make room (share multipliers, shrink registers), or move features to the host. The
  module's larger siblings were not looked at.

#### f. Loading the module, and the host's CAN link

- **Loading.** No open-source loader and no programmer have been chosen. Stage 4 cannot be done until they are
  (`fpga/dual/README.md` section 4; `board/dual/BRINGUP.md`, "What stands in the way today"). Adding a tool from
  outside the distribution's archive needs the owner's permission (`CLAUDE.md`).
- **The programming header's ground is the battery's negative.** A programmer on a mains-earthed computer joins the
  two. If the board's ground is not the computer's, current flows in the USB cable's ground and can damage the
  computer, the programmer or the module (`board/dual/circuit.py` OPEN; `board/decisions.md` 42 j; footprints
  review #20). Options for the owner: a USB isolator, or programming only with nothing else earthed.
- **The host tool.** `PythonCanTransport` is "UNTESTED: python-can is not installed" (`host/motorctl/transport.py`
  line 4; `host/README.md`). Stages 4 to 8 depend on it.
- **How it will be found out.** Stage 4, row 4.7, the first `status` read.

#### g. The gate drivers' settings (the largest single risk to the first board)

- **The fault.** As committed, `fpga/dual/rtl/dual_top.v` ties the drivers' chip select high
  (`assign cs_drv_n = 2'b11;`). The DRV8353 therefore runs at its reset settings: 1000 mA turning on, 2000 mA
  turning off, a 100 ns dead time of its own (SLVSDY6A p60 to p62, cited in
  `board/reviews/lessons-dual-2026-12-10.md` fpga-1, fpga-2). Two consequences:
  - The gate of the MOSFET that should stay off is lifted by up to 1.80 V at each edge. A hot worst-case part
    starts to conduct at about 1.55 V.
  - Cutting 80 A off on an **assumed** 10 nH puts 197 V across a 100 V MOSFET (`sim/02_gate_drive/DUAL.md`).
- **The writer exists but is not connected.** `fpga/dual/rtl/drv8353_cfg.v` exists and passes its test. It is not
  joined to the design ("the design must not be run on a powered bridge", `fpga/dual/DRV8353.md`). The driver
  forgets its registers every time ENABLE is low (p53), so they must be written after every stop and trip
  (lessons-dual fpga-3).
- **The fix pulls against heat.** At lesson 08's 300 mA the switching heat at 76 A rises to between 8.2 W (lesson
  02's hand figure) and 12.5 W (lesson 06's). 76 A held still then reaches about 150 °C, not 115 °C, against the
  125 °C limit (lessons-dual owner-decision-4 and -8; `sim/06_heat_path/DUAL.md` finding 6). The two estimates
  disagree and have not been reconciled.
- **Also open:** whether the driver's own dead time (100 ns at reset, 400 ns proposed) adds to the FPGA's 417 ns. The datasheet does not say
  (owner-decision-3).
- **How it will be found out.**
  - Stage 5, rows 5.6 to 5.8: gate voltages, and the time with both gates of a pair under threshold.
  - Stage 6, row 6.8: the overshoot on the motor pad, scaled to the full current (6.3 a).
  - BRINGUP stage 8 limits the board to 30 A until the registers are written (row 8.3).
- **If it goes wrong.** This is the owner's choice: a gate current between the two (for example 0.6 A, suggested in
  owner-decision-4), chosen with the heat and the spike in view together, using the stray inductance measured in
  stage 6.

#### h. Safety logic the board relies on the FPGA for, not yet done

The circuit hands these to the FPGA (`board/dual/circuit.py` OPEN and FPGA_MUST; `board/decisions.md` 41 a, d,
k, l). None is in the committed RTL:

| Item | Why it matters | Source |
|---|---|---|
| Read `sys_ok` | Releasing the stop line restarts the bridge at full voltage | audit finding 0 and 7; lesson 21 finding 2 (branch `worktree-agent-a5f06cdf5fdd45424`, `sim/21_faults/README.md`) |
| Keep back-EMF under 58 V line to line | Nothing on the board limits the bus with a bridge off and the battery path open. Past about 17,800 rpm (reachable with 60 A of field weakening) the surge diode must carry it and cannot | `board/decisions.md` 41 d; audit 12; lesson 21 finding 1 |
| Read the thermistors | Nothing stops a MOSFET or a motor overheating | `sim/06_heat_path/DUAL.md` finding 1; audit 27 |
| Detect a dead or wrong encoder | A sensor failing at low speed, or drifting slowly, goes unnoticed. The second reverses the torque | lesson 21 findings 5 and 6; audit 27 |
| A latch on a DRV8353 fault | The board restarts automatically into the fault | audit 8 |

Fixes for several of these are on the three crashed work branches, unverified. **How it will be found out:** in
simulation first (lessons 14, 21). BRINGUP warns: "Always `clear` before releasing a stop" (stages 5 to 8,
"What stands in the way today").

---

### 6.2 Parts

#### a. Datasheets not read, or figures that are only typical

Each is logged as unverified. None can be settled from paper. Each needs a part in hand or a different part.

| What | Why it matters | Source |
|---|---|---|
| No capacitor maker's voltage (DC-bias) curve. TDK and Würth refused (403), Murata gave 404, KEMET had a certificate error. Half the printed value is used as an allowance | A ceramic loses capacitance under voltage. With half its capacitance the 5 V rail falls to 3.1 V in an encoder short, if the switch takes 5 µs; the module needs 3.6 V | `board/datasheet-log.md` around line 1705; `circuit.py` OPEN |
| The module's own current. Sipeed and Gowin publish none. 200 mA at 5 V is an allowance | The 12 V regulator has room for 680 mA (3.4 times) | `board/decisions.md` 39 i; BRINGUP rows 4.1 and 4.2 ("write down what you read") |
| The module's regulators (TMI7003C, SY8089AAC): not read | — | `board/datasheet-log.md` line 1429 |
| 12 V coil saturation, 2.6 A: a typical figure, no minimum | The regulator's own current limit may be 1.75 A | `board/decisions.md` 40 a |
| The 0.27 Ω encoder-supply resistor: no pulse rating for a dead short's first 2 µs | — | 40 e; `datasheet-log.md` line 1610 |
| The isolator between 1.7 and 2.25 V: the datasheet says only "undetermined" | The far side's band is read as "follows or defaults" | `circuit.py` OPEN |
| "A surge diode fails short when overheated": not in Vishay's datasheet | — | 41 d; `datasheet-log.md` |
| Whether 41.2 kΩ, 3.3 kΩ, 10 kΩ and 23.7 kΩ are sold at 0.1 %; whether 1 µF 25 V X7R is made in 0603 | These are values the design now asks for | `datasheet-log.md` ~1712, ~1797; 42 a |
| INA240 edge disturbance: one figure read by eye; TI states neither the gain nor the edge speed | See 6.3 d | `sim/11_inline_current_sensing/DUAL.md` |
| The 93 dB common-mode rejection at 50 kHz: typical, no maximum | Lesson 22's model of the same pulse uses it | branch `worktree-agent-aaabf56e3ba05300d`, `sim/22_tolerances/README.md` |
| The converter's ±2-step offset is promised only after calibration, which `ads7038_link.v` never asks for | The bus voltage and temperature readings have no zero correction | the same README, "Not failures, but to settle" |
| A position sensor's errors: assumed (none is chosen) | Lesson 16's 8° sensor-offset tolerance is met with 0.1° to spare | the same README |
| Who made the 3 mm CAN isolation gap good for which voltage: no standard read | — | `board/dual/LAYOUT.md`, "CAN isolation" |
| 2 oz copper: no board maker's rules read | Makers often ask for wider tracks and gaps than the 0.2 mm used | `board/dual/LAYOUT.md` |

**What to do.** Measure the module's current at stage 4 (rows 4.1, 4.2). For the rest, read the datasheets the
day the makers' sites allow it. For the capacitors, choose named parts with published curves before ordering.

#### b. Single source and stock

From `board/dual/BOM.md`, "Hard to get, or one source only". Stock was read on 2026-11-29 and 2026-12-10 and is
dated.

| Part | Problem |
|---|---|
| **EEHZS1K101UP, 12 bulk capacitors** | **No seller found** in four searches. The 63 V sister part is under the 72.4 V needed. Priced at a guessed $3 each ($36 for twelve). If none can be bought, the choice goes back to lesson 09, which needs a ripple rating (6.4 a) |
| **Sipeed Tang Primer 25K** (the FPGA module) | One maker. Listed as retired by SparkFun and Core Electronics; DigiKey pages disagree. Sipeed's own shop not read (lessons-dual owner-decision-14) |
| DRV8353RSRGZR, ADS7038IRTER | TI only; 0 at LCSC |
| CSS2H-2512R-L500F shunt | Bourns only; 0 at LCSC |
| 0ACH-K100-TE fuse | Bel only; DigiKey summaries disagree (0, 39, 923) |
| DF40C-60DS-0.4V(51) socket | One summary says "not recommended for new designs"; not confirmed |
| IPB027N10N5 | Infineon only (2,000 at LCSC); the ATMA1 suffix is a seller's code, not the maker's |

The price is also weak: $36 of the $224 is a guess, and $40 comes from search summaries (`BOM.md`, "What to take
away"). **What to do:** before ordering, read stock again at DigiKey, Mouser and the makers, and record a second
source for each line (owner-decision-15). If the module is retired, buy spares or choose another module. Another
module means new pins, a new bank check and a new build.

---

### 6.3 Physics not modelled

#### a. Layout parasitics and the "10 nH"

- **What is assumed.** Every turn-off spike figure uses 10 nH of stray inductance in the switching loop. No layout
  figure exists (`sim/08_dead_time_and_overcurrent/DUAL.md` line 190; `sim/02_gate_drive/DUAL.md` line 242). The
  spike falls under 100 V only near 1 nH at the reset gate current, and is 95 V at 300 mA (lessons-dual fpga-7). A
  verifier's estimate that adds the package's source inductance gives about 110 V, "still slightly over 100 V"
  (same finding).
- **The layout adds more unknowns** (`board/dual/LAYOUT.md`; `board/reviews/pins-2026-12-10.md`):
  - Seven of each driver's eight capacitors sit 8 to 28 mm of copper from their pins. 4 mm was asked; TI gives no
    figure.
  - The driver's low-side sense (SPx) and VDRAIN have no dedicated trace to the MOSFETs (pins P1).
  - Decoupling at the regulators, the enable gates, the encoder receivers and the isolator is 5 to 40 mm away
    (pins P3, P6 to P8, P26).
  - The layout lacks the 22 parts added by the audit and fails its checks (`board/STATUS.md`).
  - `LAYOUT.md`'s results section is still a placeholder.
- **How it will be found out.** BRINGUP stage 6, row 6.8. The scope on a low-side drain at a small trip current
  gives volts per ampere. The rule: volts per ampere × 86 A + 63.1 V must stay under 100 V before stage 8. This is
  "the largest unknown, and stage 6 is where it is first measured" (`BRINGUP.md`, last section).
- **If it goes wrong.**
  - A slower gate current (6.1 g), at a cost in heat.
  - A tighter power loop in the layout.
  - A lower current or bus limit.
  - An RC snubber across each MOSFET was not considered anywhere in the project. It is named here only as an
    option to study.
  - Extracting the loop inductance from `board/dual/kicad/dual.kicad_pcb` before building is already proposed
    (lessons-dual fpga-7).

#### b. Heat with no heatsink defined

- **What is assumed.**
  - The back of the board is pressed on a "frame" at 50 °C through a soft pad. Neither the frame nor how it is
    cooled is worked out anywhere (`sim/06_heat_path/DUAL.md` finding 2; owner-decision-5).
  - Hole plating, the pad and the frame are unmeasured. Any one of them halved or doubled uses up the 10 °C margin
    at 76 A.
  - 76 A held still settles at 112 to 115 °C, and only on a frame under 60 °C. Both motors at 76 A put about 105 W
    into the frame.
  - At 76 A the bound passes the datasheet's 175 °C after 10 to 14 s once the on-resistance follows temperature
    (finding 5).
- **The shunt.** 2.888 W at 76 A against a rating that falls from 6 W at a 70 °C terminal. The terminal's
  temperature is an assumed 82 °C. The half rule holds only to 73.7 °C (`board/decisions.md` 42 n; `circuit.py`
  OPEN).
- **Nothing acts if the margin is used up.** The FPGA does not read the thermistors (6.1 h).
- **How it will be found out.** BRINGUP row 8.9 and stage 8's note: "Watch the MOSFETs' temperature: nothing in
  the FPGA reads the thermistors yet". There is no row with a figure for a thermocouple or thermal camera. It would
  be worth adding one.
- **If it goes wrong.** Lower the held current (register 32), define and cool the frame, or widen phase B's copper:
  it narrows to 2.8 mm against 4.6 on A and C (`LAYOUT.md`, "Weak spots"). Over-temperature fold-back in the FPGA
  is on the integration list.

#### c. EMI (radio noise)

- **Not covered anywhere.** BRINGUP lists "Radio noise, heat over hours, vibration" under what it does not cover.
  Lesson 02 names radio noise from fast edges as out of scope (`sim/02_gate_drive/DUAL.md` line 258). No emission
  or immunity test is planned. No ground stitching vias are laid yet (`LAYOUT.md`, "Signals").
- **Why it matters.**
  - The board switches 76 A at 20 kHz with edges of tens of nanoseconds.
  - CAN, the encoder lines and the stop wire leave the board.
  - Interference would show as CAN errors, encoder miscounts or false trips, not as damage.
- **How it will be found out.** Only by symptoms at stages 6 to 8, unless the owner adds a measurement. That needs
  equipment the project does not list.
- **If it goes wrong.** Unknown in advance. Layout changes (stitching, returns paired with gate tracks, already
  listed as "not done") are the usual first step.

#### d. The INA240 edge disturbance above 79 % duty

- **What is assumed.**
  - The FPGA reads phases A and B once a period, 1.61 µs after the middle (`fpga/dual/rtl/channel_core.v` line
    128).
  - Above about 79.5 % duty (about 8,000 rpm on a full battery) that moment falls too close to a switching edge
    (`sim/11_inline_current_sensing/DUAL.md`; lessons-dual fpga-8).
  - How large the error is depends on one INA240 figure (SBOS662C p9, figures 7-21 and 7-22) **read by eye**. TI
    states neither the gain nor the edge speed behind it.
- **The two readings disagree by about ten times.**
  - Taken as drawn (lesson 11, cautious): a reading wrong by 1.4 A at 12,200 rpm and up to 22 A at the top. The
    same pulse makes the trip comparators see up to 8.3 A more for about 2 µs, which would trip falsely at 76 A
    held or 70 A turning (owner-decision-9).
  - If the figure is of the gain-200 part, both are ten times smaller and nothing trips.
  - Lesson 22, modelling the pulse from the 93 dB typical figure, finds 0.02 A at 80 % duty, 0.24 A at 90 % and
    0.82 A at 95 % (branch `worktree-agent-aaabf56e3ba05300d`, `sim/22_tolerances/README.md`).
- **How it will be found out.** "It has to be measured on the first board" (`sim/11.../DUAL.md`). Scope the trip
  input (TRIP_x) and the amplifier output at a switching edge (owner-decision-9). BRINGUP has no row for this yet;
  it belongs in stage 6.
- **If it goes wrong.**
  - Readings: sample twice a period and use, for each phase, the reading further from its own edge. This is a
    design change in `channel_core.v` and `ads7038_link.v` (fpga-8), and it costs FPGA room (6.1 e).
  - False trips: move the trip's middle resistor from 18.7 kΩ to 24.3 kΩ (about ±90.5 A; MOSFETs and fuse not
    checked at 91 A), or lower register 32 to about 65 A (owner-decision-9).

---

### 6.4 Power limits the FPGA can exceed today

#### a. Bulk capacitor ripple: about 35 A in both motors

- **The figures.** Each can is rated 2.98 A (3.5 A × 0.85, Panasonic `panasonic_zsu.pdf` p2, read 2026-12-10). The
  two bridges' PWM counters run together, so their ripple adds in full: 2.47 A per can at 30 A in both motors,
  4.94 A at 60 A, 6.25 A at 76 A. That allows about 35 A held in both (`sim/09_bus_capacitors/DUAL.md`;
  `board/decisions.md` 41 k).
- **The gap.** Register 32 resets to 70 A with no time limit (owner-decision-6). Overstressed cans can end in a
  short or "ignition", and a soft short on the bus is neither cleared nor seen (FMEA H0).
- **How it will be found out.** BRINGUP row 8.4 sets 35 A as a limit to obey. No step measures ripple or can
  temperature. A thermocouple on the hottest can in stage 8 would be the obvious addition. This is a suggestion,
  not in the plan.
- **If it goes wrong (owner's choice).**
  - A time or I²t limit in the FPGA above about 35 A in both motors.
  - Start channel 2's counter a quarter period late: about four fifths less ripple. It needs a lesson 14 check
    (owner-decision-7).
  - More cans. Board area, and the part cannot be bought today (6.2 b).

#### b. Wire, pad and fuse ratings

| Link | Rating | What the board can ask for | Source |
|---|---|---|---|
| Motor pads (6 mm² wire, since 42 g) | 54 A (Stäubli p11) | 60 A all day, 76 A short-term, 70 A after reset | `board/decisions.md` 42 g; footprints review #1 |
| Battery pads (6 mm², drill 4.4 mm, the largest that fits) | 54 A | 61.7 A (one channel at 60 A, one at 30 A) to 95 A (both at the corner) | FMEA H39 |
| Battery fuse, warm (60 °C) | sure of 83 A | about 95 A (by hand, 2 × 47 A, not simulated) | 39 a, with the claims-audit correction |
| Copper at the fuse | 1.68 mm², 24 % of Bel's 6.93 mm²; with less copper it carries less than its curves say | — | `board/dual/LAYOUT.md`, "OPEN: the fuse's copper" |
| The − battery pad | all 95 A through one drilled pad, 25 A/mm² at its edge (by hand, not measured) | — | `LAYOUT.md`, "Weak spots" |
| Ground back from channel 1 | leans on the 1 oz inner plane across the seam | — | the same |

- **How it will be found out.** BRINGUP stage 8 steps up current and "stop at the first row that binds" (rows 8.2
  to 8.5). Feeling for warm leads is not a measurement; a thermocouple on the pads would be.
- **If it goes wrong.**
  - Larger wire: 10 mm² is 73 to 75 A, 16 mm² is 98 to 100 A. It needs larger pads or a lug (H39).
  - Hold register 30 (battery current) under the lowest rating.
  - For the fuse: wider pours, a bus bar, heavier copper, or a fuse off the board (`LAYOUT.md`).

#### c. The hardware trip sits close to the FPGA's own limit

- Lesson 22 drew boards with real part tolerances. With 70 A asked plus field weakening, perfect parts reach
  78.5 A. The lowest-trip corner board tripped at 89 ms (branch `worktree-agent-aaabf56e3ba05300d`,
  `sim/22_tolerances/README.md`, finding 1).
- In braking at 60.3 V, the room is about 0.9 A (owner-decision-2). At 76 A it is 0.2 A at worst
  (owner-decision-10).
- The trip errs early: a nuisance stop, not damage.
- **How it will be found out.**
  - Row 2.9: the trip level read as two voltages with a meter.
  - Row 8.1: read again after the test resistors come off. Expect ±80.2 A, between 74.6 and 86.0 A.
- **If it goes wrong.** The 18.7 kΩ middle resistor to 20.5 kΩ (about 83.5 A nominal, by hand only), or register 32
  to 66 A (lesson 22).

#### d. Requirements placed off the board

None of these is checked by anything. Each is an OPEN line in `board/dual/circuit.py`:

- **A fuse at the battery is required.** A short fed by a battery that meets `features.md` (0.05 Ω or less) is
  1,206 A or more, over the on-board fuse's 1,000 A breaking limit (41 b).
- **Pre-charge is required.** Without it, plugging in can pass the driver's 2 V/µs VDRAIN slew limit and ring the
  bus past 80 V (41 e and its correction). FMEA H38: the requirement "can be met on paper and still give an
  un-precharged plug-in".
- **Reversed battery is not protected against.** It destroys the board. The battery pads carry no + / − marking
  (footprints review #24).
- **The battery switch and plug are not chosen** (39 b, c).
- **How it will be found out.** It must not be. These are rules for the builder, written into BRINGUP's safety
  list and stage 8 ("From here the supply is the battery, through its own fuse, its pre-charge and an isolator
  switch").

---

### 6.5 Failures nothing on the board would notice

`board/reviews/fmea-2026-12-10.md` lists 40 confirmed hazards (H0 to H39). Those most likely to matter on a first
board, none answered yet:

- **H0 and H37: a soft short on the bus.** A cracked ceramic or a worn-out can at a few to tens of ohms takes 2 to
  25 A. Neither fuse opens, and nothing measures battery current. The part burns until the battery is unplugged.
- **H1: a shorted MOSFET with the motor turning.** The motor drives its own short-circuit current, about 182 A
  peak at speed. There is no phase disconnect.
- **H16 to H18: a regulator losing its feedback.**
  - 12 V can run up to 34 to 56 V, and 5 V to about 12 V.
  - A 3.3 V rail that runs high moves every trip level up and puts up to 5 V on the module's I/O banks.
  - None of these is seen in service.
- **H22 to H27: stop-chain faults** that read "run". They are found once, at bring-up stage 3, and never tested in
  service (H25).

**How they will be found out:** mostly they will not, until they happen. Bring-up finds only those present on the
first board. **What to do:** each FMEA entry carries a proposed fix. Choosing among them is the owner's.

---

### 6.6 Summary: where each risk is first seen

| Risk | First seen at | If it goes wrong |
|---|---|---|
| PLL does not lock | Stage 4, rows 4.4, 4.7 | PLL reset fix; other loop-filter values (outside tool, ask first); run at 50 MHz with rescaled constants (untried) |
| Multiplier block wrong | Stage 4, row 4.7 (status bit 10); stages 6 and 7 | Share a multiplier, or cut features; logic multipliers do not fit |
| Timing tables wrong | Stages 6 and 7, by behaviour only | Lower the clock |
| Pin pulse at takeover; foreign design on module | Stage 4, row 4.3; H36 | Stronger pull-downs; load new modules with the stop wire open |
| FPGA too full for the remaining work | `build.py` after each merge | Make room; move work to the host |
| No loader; untested CAN link; programmer ground | Stage 4 | Choose tools (owner); USB isolator |
| Gate driver unconfigured / IDRIVE against heat | Stage 5 (5.6 to 5.8), stage 6 (6.8) | Connect `drv8353_cfg.v` with a setting chosen from the measured inductance and heat |
| Stray inductance (10 nH assumed) | Stage 6, row 6.8 | Slower gates; tighter loop; lower limits |
| Heat (frame assumed 50 °C, thermistors not read) | Stage 8, row 8.9 (by hand) | Lower current; define the frame; FPGA fold-back |
| EMI | Symptoms in stages 6 to 8 | Layout work |
| INA240 edge above 79 % duty | Not in BRINGUP yet; scope TRIP_x at an edge | Two samples a period; raise the trip or lower register 32 |
| Bulk capacitor ripple (35 A) | Row 8.4 (a limit, not a measurement) | Time limit; quarter-period offset; more cans |
| Wire, pad and fuse ratings | Rows 8.2 to 8.5 | Larger wire and pads; limit register 30 |
| Trip close to the FPGA limit | Rows 2.9, 8.1 | 20.5 kΩ middle resistor, or 66 A |
| Bulk capacitors and module not buyable | Before ordering | Second sources; new capacitor choice (lesson 09); module spares |
| Off-board fuse, pre-charge, reversed battery | Never on purpose | Builder's rules |

---

## 7. Working notes for whoever continues

**What to take away:** `make check` is the project's one way to check everything, and today it does not pass. It
also stops at the first script that fails, so one early failure hides whether the later scripts pass. The tools
live in `~/.local/opt`, not in the system. The datasheets are not in git. Several of the checks are heavy, and
**the machine crashed at about 15:08 on 2026-12-10 with many of them running at once. Run heavy jobs one at a time.**
A great deal of today's work has not been committed, and three helper branches stop half-way through their work.

Everything below was gathered by reading files only. No check, simulation or build was run to write it. Figures
are as the cited files give them, with the date where the file has one.

---

### 7.1 How the project is checked: `make check`

**The term.** `make check` is one Makefile target (`Makefile`, target `check`). It runs Python scripts in a fixed
order. Each script prints PASS and FAIL lines and exits 1 if any line fails. **The target stops at the first script
that exits non-zero** (`|| exit 1` after every line), so nothing after that script is run.

What it runs today, in order (`Makefile`):

| # | What | Notes |
|---|---|---|
| 1 | `sim/*/run.py`, every lesson in the main checkout (01 to 20 and 23, then `baseline_vesc6`) | Digits sort before letters, so `sim/baseline_vesc6/run.py` comes last in this loop |
| 2 | `sim/*/dual.py`, the lessons redone on the two-channel board (13 scripts) | Added to the Makefile on 2026-12-10 (`STATE.md`: "docs helper (Makefile runs all dual.py/tests/bom.py)"). Before that the review found no `dual.py` was run (`board/reviews/lessons-dual-2026-12-10.md`; scratch `wave2_open.md` docs-or-check-16) |
| 3 | `fpga/dual/tests/test_*.py` (9 Verilator tests) | Exit 2 means "not run" (Verilator missing). The Makefile treats that as a FAIL: "Not run is not a pass" |
| 4 | `board/dual/bom.py` | Each part's rating against its net |
| 5 | `fpga/dual/test_motion.py`, `test_cst.py` (~20 s), `test_mul_dsp.py` | |
| 6 | `fpga/dual/build.py` | yosys, nextpnr, timing, pins, gowin_pack, read back. **About five minutes.** Exit 2 = tools missing = FAIL |
| 7 | `sim/16_identify/quantization.py`, `docs/reference/*/verify.py`, `board/*/check.py`, `board/*/budget.py`, `docs/research/*.py` | `board/*/check.py` runs `board/channel/check.py` **before** `board/dual/check.py` |
| 8 | `tools/router/test_negotiate.py`, `tools/router/cases.py` | |
| 9 | `board/channel/planted_sums.py` (~1 min), `test_audit.py`, `board/*/planted.py` (~12 min) | Single-channel board |

#### What fails, and why (from the files; not re-run today)

No complete `make check` log from 2026-12-10 was found. The newest logs in the scratchpad (`make_check.log`,
`make_rest.log`) are from 2026-12-09. So this list is put together from what each file says about itself.

- **`sim/baseline_vesc6/run.py`**: on 2026-12-09, four "unchanged" counts from KiCad's rule check no longer
  matched the recorded ones. The likely cause is the move to Arch's KiCad that day. Nobody looked for the cause
  (`board/decisions.md`, "`make check` on 2026-12-09", about line 1008). If it still fails, **`make check` stops
  here**, before any `dual.py`, FPGA test or board check.
- **`docs/reference/vesc6_mkvi_manual/verify.py`**: Trampa's manual PDF is not on this machine. Fetching it needs
  the owner's word (`board/decisions.md`, same section; `.gitignore` excludes `docs/reference/trampa_mkvi/`, and
  that folder does not exist).
- **`fpga/dual/tests/test_can_regs2.py`: fails on purpose.** Two reads of one channel sent back to back: the
  second reply overwrites the first. The test is left failing "until the Verilog is changed or the owner decides
  the host must wait" (its docstring, lines 27-30). A fix (a read queue in `can_regs2.v`) is in the unfinished
  branch `worktree-agent-a67312b2bbf4fd166` (`STATE.md`).
- **`fpga/dual/tests/test_can_fd.py`**: lines that the real CAN controller fails are left failing. A proposed fix,
  `fpga/dual/tests/can_fd_proposed_fix.patch`, is applied only to a copy, to show those lines can pass (docstring,
  lines 33-37). Its error rules are written **from memory**, because ISO 11898-1 is not free and was not read (lines
  27-31). Whether any line fails today was not re-checked for this note.
- **`board/channel/check.py`, `test_audit.py`, `planted.py`**: the single-channel board is unrouted (105
  connections) because the router stalls on it (`board/STATUS.md` line 89: "`make check` stops at
  `board/channel/check.py`"; `board/decisions.md` 38, "The router"). That board is a reference now (`CLAUDE.md`).
- **`board/dual/check.py` exits 1.** A run from 14:48 to 14:55 gave 85 PASS, 6 FAIL, 11 OPEN. Four of the fails are
  new checks from entry 42. Two come from part 12, the layout: `layoutcheck.py` (gate-driver capacitors too far
  from their pins, rule-check errors, schematic parity, unrouted connections) and `layoutplanted.py`
  (`board/STATUS.md` line 31). The layout does not yet have the audit's 22 new parts. Note:
  `board/dual/LAYOUT.md` says "The Makefile does not call `board/dual/check.py` yet". That is out of date: the
  `board/*/check.py` loop runs it.
- **Put together:** `make check` stops at the first failing script. On today's files that is no later than
  `fpga/dual/tests/test_can_regs2.py` (row 3 of the table above), so it never reaches `bom.py`, `build.py` or the
  board checks. `board/STATUS.md`'s "`make check` stops there" (at `board/dual/check.py`) is out of date, like
  `LAYOUT.md`'s line (Appendix B).
- **What OPEN means.** A line printed OPEN passes only while its entry is in `circuit.OPEN`. If the entry is taken
  out, the line fails (`board/decisions.md` 42, introduction). OPEN lines are the owner's decisions, not passes.

#### What `make check` does not run

These checks exist but are **not** in the Makefile. A change can break them and `make check` will not notice:

- `fpga/dual/fit.py`: yosys count only; needs yosys from `~/.local/opt` (`board/decisions.md` 38).
- `fpga/dual/formal/tang25k-gating/run.sh`: a proof by temporal induction (yosys `sat -tempinduct`) that the pins
  are held while the PLL is not locked. Its header lists what it does not cover.
- `host/tests/` (the `motorctl` host library). `tests/test_verilog.py` needs Verilator (`host/README.md`).
- `board/dual/bringup_check.py`: checks that `BRINGUP.md`'s numbers still follow from the design.
- `board/dual/layout.py`: builds the board, then `check.py` part 12 checks it.
- The router benchmark `tools/router/bench.py` and the stall studies in `tools/router/stall/`.
- Lessons 21 and 22 are on branches, not in the main checkout (7.6). **Each fails on purpose**: lesson 21 has 8
  deliberate failures for six findings, lesson 22 has 7 (commits `9e5d01e`, `cd12634`). Once merged, the
  `sim/*/run.py` loop will stop at `sim/21_faults/run.py` unless those findings are fixed or the owner decides.

---

### 7.2 The local tool installs

**Why they are local.** Installing system-wide needs a password. Packages from Arch Linux's own archive are
therefore unpacked under `~/.local/opt`, after their signatures are checked. `CLAUDE.md` allows this without asking
(`board/decisions.md` 36 s; 38, "Tools used for this"). **Each script finds its tool on `PATH` first and in
`~/.local/opt` second.**

| Folder | What | Used by | Source |
|---|---|---|---|
| `~/.local/opt/arch-verilator/usr` | Verilator 5.054 (Arch package, `.pkg.tar.zst` and `.sig` kept beside it). Turns Verilog into C++ | `sim/14_closed_loop/rig.py` `verilator()` (lines 28-36); `fpga/dual/test_motion.py` line 20; `test_mul_dsp.py` line 33. Each sets `VERILATOR_ROOT=…/usr/share/verilator` | `board/decisions.md` 36 s |
| `~/.local/opt/arch-yosys/usr/bin` | yosys 0.66 (synthesis), `yosys-abc`, `yosys-smtbmc` | `fpga/dual/fit.py` line 55, `build.py` | `fit.py` docstring lines 28-29; `fpga/dual/README.md` "How it is built" |
| `~/.local/opt/arch-abc/usr` | abc (logic optimiser) **and its shared libraries** | `fit.py` line 56; `build.py` | as above |
| `~/.local/opt/arch-build/usr/lib` | Libraries unpacked only so that nextpnr can run: boost 1.92, cmake, eigen, cppdap, rhash (the Arch packages are kept in the folder) | `build.py` puts it on `LD_LIBRARY_PATH` | folder contents |
| `~/.local/opt/fpga-tools/nextpnr`, `nextpnr-install/bin/nextpnr-himbaechel` | nextpnr 0.11.1, **built from source** (place and route for Gowin) | `build.py` | "the owner's permission, 2026-12-10" (`build.py` docstring; `board/datasheet-log.md` about line 1659) |
| `~/.local/opt/fpga-tools/venv` | A Python virtual environment with apicula 0.36 (`apycula`: `gowin_pack`, `gowin_unpack`, the chip database) | `build.py`; `fpga/dual/pnr_facts.py` runs under this venv's Python | same |

**`LD_LIBRARY_PATH`.** The scripts set it themselves. The user's shell does not need it:

- `fit.py` line 57 adds `~/.local/opt/arch-abc/usr/lib`.
- `build.py` (about line 74) adds `arch-abc/usr/lib` and `arch-build/usr/lib`.

To run one of these tools by hand, set the same variable first, or the tool will not find its libraries.

**Also used, from the system:** ngspice (lessons 1 to 13, 17 to 20; lesson 14's referee check), KiCad and its
`pcbnew` Python module, and g++. `python-pyopencl` with Mesa's `rusticl` runs the router's graphics-card maps.
Setting `ROUTER_GPU=0` uses numpy instead (`tools/router/README.md`, "The graphics card").

**What the tool notes do not cover.** The tools' own behaviour is read from their installed source, not from
Gowin. Those readings are logged as such, several of them as **unverified** (`board/datasheet-log.md`, "What the
open tools were read to do"). Nothing built by these tools has been loaded into a real module.

---

### 7.3 Datasheets are out of git

- They are kept in `docs/datasheets/` (57 files, about 160 MB today). `.gitignore` excludes the folder.
- Makers' datasheets may be downloaded without asking (the owner, 2026-12-09: `CLAUDE.md` "Tools"; memory note
  "Datasheets: download without asking").
- **Every download is logged** in `board/datasheet-log.md`, with the page or figure used.
- A fresh clone has none of them. A check that needs one says so. Example: `board/dual/check.py` part 11 needs
  Sipeed's own KiCad file and is "SKIPPED, and says so; it is not a pass" without it (`check.py` lines 58-60).
- **Worktrees** reach the folder through a symbolic link, `docs/datasheets` pointing to the main checkout. One WIP
  commit (`ca6150a`, branch `worktree-agent-a67312b2bbf4fd166`) **committed that link**. Leave it out when merging.
  `.gitignore`'s `docs/datasheets/` pattern matches only a folder, not a link.

---

### 7.4 Lessons 14 to 16 (and 21, 22) share one build folder

- `sim/14_closed_loop/rig.py` defines `BUILD = HERE / "build"`, that is `sim/14_closed_loop/build/`.
- `rig.build()` does three things into that folder:
  - writes the board's netlist (`board_gen.hpp`);
  - has Verilator compile the FPGA's Verilog with `sim.cpp`: `--build -j 8 -O3`, `-march=native`, objects in
    `build/obj`;
  - leaves one program, `build/sim` (rig.py lines 39-55).
- Lessons 15 and 16 `import rig` and call `rig.build()`, so they **rebuild and use the same program in the same
  folder**. Each run also writes its result files there (`<name>.csv`, `.events`, `.summary`, `.scenario`).
- Lessons 21 and 22 (on branches) do the same.
- Lesson 21's `FAULTS_REUSE=1`, and lesson 22's reuse of missing runs, read earlier `.summary` files from that
  folder (lesson 21 README line 29; lesson 22 `run.py` line 567).
- **So:**
  - **Never run two of lessons 14, 15, 16, 21, 22 at once in one checkout.** One rebuilds `build/sim` while the
    other is running it.
  - **Reuse modes can pick up stale results** from another lesson's or another version's run. Clear the folder
    when in doubt.
  - **Each worktree has its own** `sim/14_closed_loop/build/`. It is ignored by git (`.gitignore` `sim/*/build/`).
    Even so, WIP commit `ca6150a` committed it: 74 files under `build/`, including `fpga/dual/build/tang25k.json`
    at about 722,000 lines. Leave those out when merging.
- **Both lesson branches change `sim/14_closed_loop/sim.cpp` and `rig.py`.** Both branched from `8d0393e`, not
  `396fdb4` (`git merge-base`). Expect a conflict in `sim.cpp`. After merging, re-run lessons 14, 15 and 16, one
  at a time. Lesson 22 says its models are "off unless a scenario asks" (commit `cd12634`). Lesson 21 records
  41/38/50 passes with its changed rig (README, "Changes to lesson 14's rig").

---

### 7.5 Which jobs are heavy, and the rule learned today

**The rule (2026-12-10): run heavy jobs one at a time.** At about 15:08 the machine crashed while many jobs ran
together: several helper agents, each with simulations and builds, and workflows of reviewers. The three WIP
commits say "stopped by a machine crash at 15:08; unverified" (`ca6150a`, `f8a60cf`, `b23b4da`). The machine has
16 cores and about 30 GB of memory (`nproc`, `free`). The cause of the crash was not found. Memory and cores used
by too many parallel jobs is the likely cause, **not a measured one**.

What each heavy job costs, as far as the files say:

| Job | Time | Parallel inside it | Memory |
|---|---|---|---|
| Verilator build of the closed-loop rig (`rig.build()`) | not recorded | `-j 8` compiler jobs | not measured |
| Lesson 14 `sim/14_closed_loop/run.py` | about 2.5 min (README line 14) | | not measured |
| Lesson 15 | about 3 min (README line 8) | 5 threads (`ThreadPoolExecutor(5)`, run.py line 149) | not measured |
| Lesson 16 | about 10 min (README line 7) | 5 threads (run.py line 77) | not measured |
| Lesson 21 (branch) | 5 to 8 min on 16 free cores; 11 min measured busy (README line 28) | **16 threads** (run.py line 155) | not measured |
| Lesson 22 (branch) | 5 min alone; 20 min when shared; all 60 boards about 25 min (README lines 64-66) | **14 threads** (run.py line 570) | not measured |
| `fpga/dual/test_can_fd.py`, `test_motion.py`, `test_safety.py` | 1 to 2, about 2, about 1 min (docstrings) | Verilator builds | not measured |
| `fpga/dual/build.py` (yosys, nextpnr) | about 5 min (`fpga/dual/README.md`) | | not measured |
| `board/*/planted.py` | about 12 min (Makefile) | KiCad | |
| Router: `board/dual/layout.py` | "left" stage about 15 min (`LAYOUT.md`); the single-channel board about 3½ h (`board/STATUS.md` line 119) | GPU maps via OpenCL | **measured 3.3 GB** at its peak on 2026-12-09 (scratch `run1.memory.log`); a run was "killed for using 4 GB" (`tools/router/README.md` line 59) |
| Router stall sweeps `tools/router/stall/sweep.sh` | up to 40 min a case (`STALL_TIMEOUT` 2400 s) | `xargs -P <jobs>` runs at once; sets `ROUTER_GPU=0` because "many runs share one card" | |

"Several GB" for a Verilator run is **not recorded anywhere** read for this note. Measure it before relying on it
(for example `/usr/bin/time -v` on one run, alone).

**In practice:**

- One heavy job at a time: a lesson 14/15/16/21/22 run, `build.py`, a router run, or `make check` itself. The
  lessons already use 5 to 16 threads each, and `rig.build()` 8 compiler jobs.
- Do not let helper agents start simulations or builds in parallel worktrees. Give each one "read-only" or "one
  job at a time" in its brief. The owner asked for this on 2026-12-10: keep sub-agents "on a leash".
- A full `make check`, when it gets that far, takes well over half an hour: build 5 min, planted 12 min, lesson 16
  10 min, and the rest. Run it alone.
- KiCad's Python module sometimes crashes as a script ends (`board/STATUS.md` about line 562). `check.py` refuses
  a stale report, so a crash there shows as a failure, not a pass.

---

### 7.6 Work in flight: uncommitted files and helper branches

**What is not committed** is listed in 1.0 and grouped by purpose in 3.10. **The helper branches** are described in 3.1
to 3.6, and 3.8 gives the merge commands. In short, diff each WIP branch from its own baseline commit, not from
`396fdb4`:

| Branch | How to diff |
|---|---|
| `worktree-agent-a5f06cdf5fdd45424` (lesson 21) | `git diff mkvi-features-9xjqow...worktree-agent-a5f06cdf5fdd45424` (three dots: the base is `8d0393e`) |
| `worktree-agent-aaabf56e3ba05300d` (lesson 22) | three-dot diff as above |
| `worktree-agent-ad96181e54eda64b9` (identify fixes) | `git diff f4737f8..b23b4da` |
| `worktree-agent-aa80f6f69bc6162e8` (protection fixes) | `git diff bf40f52..f8a60cf` |
| `worktree-agent-a67312b2bbf4fd166` (top, CAN, PLL) | `git diff 12d633c..ca6150a -- . ':!sim/14_closed_loop/build' ':!fpga/dual/build' ':!docs/datasheets'` |

Three of the worktrees were marked `locked` while their helpers ran. At 15:28 `git worktree list --porcelain`
showed none locked; check again before removing any.

### 7.7 How the reviews were done, and where their outputs are

**The method: a finder, then an adversarial verifier.** One reviewer agent per area reads the files and the
datasheets and reports findings. For each finding, a **second** agent is told to *refute* it:

- open the file and line;
- read the cited datasheet page and check that the figure is there and means that;
- look for a part, net or line of code the first reviewer missed.

The workflow script's prompt is quoted in
`~/.claude/projects/-home-elliot-Projects-fpga-motor-controller-board/0515f9ea-…/workflows/scripts/audit-board-and-fpga-wf_8df807b8-050.js`
(lines 27-29). **Only findings the verifier could not refute are kept.** The verifier's own reasoning is kept
under each finding as "verifier:" and "corrected fix:". It often corrects the severity or the numbers (examples:
`board/reviews/footprints-2026-12-10.md` §1, where the wire shortfall goes from 1.9-2.4 times down to 1.1 times;
`board/reviews/claims-2026-12-10.md` §0, where half the finding is refuted). **Read the verifier's part before
acting on a finding.**

| Review (all in `board/reviews/`) | Scope | Header says |
|---|---|---|
| `audit-2026-12-10.md` | schematic against datasheets, and the FPGA code | "Ten reviewers, each finding checked by a second reviewer told to refute it" |
| `claims-2026-12-10.md` | every claim in the documents and lessons 14-20 against a check that can be rerun | confirmed only |
| `fmea-2026-12-10.md` | failure modes and effects, block by block (H0, H1, …) | new hazards refute-checked |
| `footprints-2026-12-10.md` | each footprint against the maker's drawing | confirmed defects only |
| `pins-2026-12-10.md` + `board/dual/pinlog/` | every pin of every IC type; per-part reference logs | confirmed defects only |
| `lessons-dual-2026-12-10.md` | lessons 01-13 redone on the two-channel board ("second wave") | confirmed and still present |

- **What was done with them.** Entries 41 and 42 of `board/decisions.md` list the fixes. Each was first written as
  a check that failed, then fixed or moved to `circuit.OPEN`.
- **Still open:** `claims-2026-12-10.md` findings 11-26, about the checks of lessons 14-16 (`STATE.md`;
  `integration_todo.md`).
- **Where the raw outputs are.** The unfiltered and rejected findings are only in the session scratchpad
  `/tmp/claude-1000/s/375823816851/scratchpad/`: `audit_raw.json`, `audit.json`, `audit_confirmed.md`,
  `claims_confirmed.md`, `footprint_confirmed.md`, `fmea.md`, `wave2_faults.json`, `wave2_open.md`. **That folder
  can be cleared by a reboot.** Copy anything worth keeping into the project.
- **The workflow scripts** are under `~/.claude/projects/…/workflows/scripts/`: audit, claims, footprints, pins,
  fmea, wave-2 verification, widen-validation, formal-safety-proofs, register-robustness, fmea-responses,
  ship-readiness and handover-narrative.

**What the reviews do not cover.** A verifier that cannot refute a finding has not proved it. Many verdicts say
"derived from reading, not simulated" (`audit-2026-12-10.md` §0). Several reviewers saw files changing while they
read them, because other agents were editing them (`claims-2026-12-10.md` §0 and §1; `audit` around line 1232).
Line numbers in the reviews may therefore have moved.

---

### 7.8 Commit and working conventions

From `CLAUDE.md`:

- Only open-source tools. Ask before taking anything from outside the distribution's archive, except makers'
  datasheets.
- Every claim needs a check that `make check` reruns.
- Every failure seen becomes a small test with a known answer before it is fixed. For the router these go in
  `tools/router/cases.py`.
- A custom design rule gets a planted-violation test.
- Never weaken a check without saying so.
- Never state a pinout or rating from memory.
- **Nothing goes to fabrication without the owner's own review.**
- Changes to KiCad files are made by a script kept in the project.

From `git log` (49 commits):

- **The subject line names the area first**, then the result in plain words:
  - "FPGA: the two-channel design places, routes and meets 36 MHz …" (`396fdb4`);
  - "Lesson 16: …" (`5b7f2d7`);
  - "Two-channel board: …" (`8d0393e`);
  - "Decisions 38, STATUS, features: …" (`cdcfcd6`).
- **The body has one bullet per file or block**, with:
  - the figures (for example "LUT4 78 %, clk36 65.7 MHz");
  - "test first": which checks failed before the fix;
  - what is **not** covered, and hazards ("dual_top.v still holds chip select high: do not power a bridge";
    "Nothing loaded into hardware").
- **Choices Claude made without asking** go into a numbered entry of `board/decisions.md` ("Claude's choices, for
  the owner to confirm"). Each entry has a table: choice, why, alternative, cost.
- **The last line** is `Co-Authored-By: Claude <model> <noreply@anthropic.com>`: 30 commits say Fable 5.2, 17 say
  Opus 5.5.
- **Mind KiCad's rewrites.** Running a check can make KiCad rewrite a schematic's format, and one such rewrite was
  committed by mistake. It was undone in `bcf7022`. Look at `git diff` on `*.kicad_sch` and `*.kicad_pcb` before
  committing. `board/dual/kicad/dual.kicad_sch` shows as modified right now.
- Commit and push only when the owner asks, on the feature branch. Leave helper branches' build outputs out
  (7.4).

---

## Appendix A. The FPGA integration list (copied from the scratch folder)

This is the helpers' list of FPGA changes to make after the three WIP branches are merged. It is copied here from
`/tmp/claude-1000/s/375823816851/scratchpad/integration_todo.md` (as it stood at about 15:20) because a reboot can
clear that folder. The wording has been made plain, and the facts are unchanged. Sections 2, 3.9, 4 and 5 (stage 1)
refer to it.

1. **Gate-driver setup.** Wire in `fpga/dual/rtl/drv8353_cfg.v` using the changes in `fpga/dual/DRV8353.md`
   section 6. Add a model of the driver's serial port to `sim/14_closed_loop/sim.cpp`. Add lines for it in
   `fit.py`, `build.py`, `rig.py` and the Makefile test.
2. **`sys_ok` input** (J1 pin 18, ball G8, net `SYS_OK_R`). Low means stop. Restarting needs a new run command, and
   the gate-driver setup must be run again, because ENABLE may have been low.
3. **Speed bound.** Keep the back-EMF's line-to-line peak at or under 58 V (√3 × flux × electrical speed). That is
   15,660 rpm for lesson 15's motor. Work it out from the flux that identification measures.
4. **Held-current fold-back.** Fold back to about 35 A held in both motors (the bulk capacitors' ripple,
   `sim/09_bus_capacitors/DUAL.md`), or set a time limit.
5. **Over-temperature.** Read `M<n>_TEMP_FET` (converter 1, input 4) and the motor thermistor (converter 2,
   input 3). A full-scale reading means the cable is out.
6. **A second `SAMPLE_LAG`** for the slow filter, chosen by aux[0]: about 292 clocks (lesson 03).
7. **Minimum pulse width.** One-clock pulses reach the pins. Keep the compare value away from 0 and HALF.
8. **Dead-time counter width.** Stop the build with an error if DEAD is over 255.
9. **Register 32 against the measured inductance.** The owner decides (lesson 01; section 4, B2).
10. **Lessons 14 to 16's weak checks:** `board/reviews/claims-2026-12-10.md` findings 11 to 26. Do these after the
    merge, because `sim/14` to `16`'s `run.py` are changed on the branches.
11. **Lesson 22** (branch `worktree-agent-aaabf56e3ba05300d`, `cd12634`). Merge `sim.cpp`, `rig.py` and `sim/22`.
    - The trip is below the FPGA's limit on corner boards. Fix it in the circuit with a 20.5 kΩ middle trip
      resistor, or in the FPGA with a 66 A default `i_max`.
    - Set `SENSE_LIMIT` to 6.4 A (1271).
    - Set the ADS7038's CAL bit, which is never set today.
    - The 16 µH motor's inductance reading is noisy: give `identify.v` more steps.
    - Use 0.1 % resistors in the rail's feedback.
12. **FMEA H13:** the FPGA answers TRIP with a ramp, not a stop (the current-trip block). **H23:** give `sys_ok` a
    pull-down in `make_cst.py`, not a pull-up.
13. **Lesson 21** (branch `worktree-agent-a5f06cdf5fdd45424`, `9e5d01e` and `2175c2e`). It adds the surge diode,
    `drv_sleep`, `vbus_sense_c` and fault events to `sim.cpp`, and `tvs_v` and `tvs_r` to `netlist.py`. Merge it,
    then make these FPGA changes:
    - a speed limit from `ff` (speed × flux) and a register;
    - latch `sys_ok` low the same way as `tripped`, so the board does not restart by itself;
    - starting into a turning motor: the "zeroing `moved`" change, near `channel_core.v` line 271;
    - 'clear' ignored after a trip above base speed: `.fast(fast && !t2 && nf2)`;
    - detect a lost encoder or a slow position error from `vq − ff` and `vd` over several periods.

    It also proposes two circuit changes:
    - AND `SYS_OK` into the trip gates' B inputs, for a 0.2 µs cut-off;
    - change the `VBUS_SENSE` capacitor from 100 nF to 10 nF (the bus peak falls from 74.2 V to 66.7 V).

**Also kept only in the scratch folder:** the Gowin UG714 PDF (`scratchpad/dl_ug714/UG714E.pdf`, section 3.6), and
the reviews' raw and rejected findings (`audit_raw.json` and the others, section 7.7). The PDF belongs in
`docs/datasheets/`, which is out of git. Whether to copy the raw review files into the project is the owner's call.

---

## Appendix B. Where the sections disagreed, and what the source files say

The seven sections were written at the same time from the same files, and in a few places they disagreed or had
gone out of date. Each point below was checked against the source file named, and the sections above were
corrected to match. Nothing was run to check them.

| Point | What the sections said | What the files say |
|---|---|---|
| Where `make check` stops | "at `board/dual/check.py`" (sections 1 and 2, after `board/STATUS.md`, row "Checked by") | `board/dual/check.py` exits 1 when run alone (85 PASS, 6 FAIL, 11 OPEN at 14:48). But the `Makefile` runs `sim/*/run.py`, `sim/*/dual.py` and `fpga/dual/tests/test_*.py` before it. `fpga/dual/tests/test_can_regs2.py` fails on purpose (its docstring, "FAILS ON PURPOSE, 2026-12-10"), so `make check` stops there at the latest. It may stop even earlier, at `sim/baseline_vesc6/run.py`, which failed on 2026-12-09 (section 7.1). `board/channel/check.py` also runs before `board/dual/check.py` (`Makefile` line 17). `board/STATUS.md` and `board/dual/LAYOUT.md` line 30 are out of date on this |
| Numbering of `circuit.py`'s OPEN list | Section 1 counted entries from 0; section 4 used numbers such as "OPEN line 26" that matched no single scheme | Section 4 now uses entries counted from 0, as section 1 does (`board/dual/circuit.py` lines 1318 to 1352, 20 entries) |
| Line ranges of OPEN and FPGA_MUST | 1318-1352 and 1318-1360; 1288-1296 | 1318-1352; 1288-1295 (`board/dual/circuit.py`) |
| Build output committed on `ca6150a` | "about 740,000 lines" and "about 774,000 lines"; "74 files under `sim/14_closed_loop/build/`" | 74 files, 772,337 lines, under both `fpga/dual/build/` and `sim/14_closed_loop/build/`. Two of them are precompiled headers of 86.7 MB each (`git diff --shortstat 12d633c ca6150a -- fpga/dual/build sim/14_closed_loop/build`; `git ls-tree -l ca6150a`) |
| Order of lesson 21's six findings | Section 3 had findings 3 and 4 swapped | `sim/21_faults/README.md` on the branch: 3 is "run into a turning motor", 4 is "clear faults ignored above base speed". The commit message of `9e5d01e` lists them in another order |
| Lesson 21's trip time into a turning motor | "within 60 µs" and "within 63 µs" | Both are in the files: the README's summary says 60 µs, and its table says 63 µs (hand figure 58 µs) |
| Speed at which the bus reaches 60.3 V | 16,300 rpm (section 2) and 16,650 rpm (section 4) | The audit's finding 12 gives the back-EMF itself, 60.3 V at 16,300 rpm. Lesson 21 subtracts two diode drops (1.4 V) to get the bus, so 60.3 V on the bus comes at 16,650 rpm. Both are right for what they measure |
| Gate-drive heat at 76 A | "1.85 to 8.2 W" (section 2); "3.2 W at reset, 8.2 or 12.5 W at 300 mA" (section 4) | There are two estimates. Lesson 02 gives 1.85 → 8.2 W and lesson 06 gives 3.2 → 12.5 W. They have not been reconciled (`board/reviews/lessons-dual-2026-12-10.md`, owner-decision-4 and -8) |
| Lessons 21 and 22 in `make check` | "should be added" (section 5); "will be picked up" (sections 3 and 7) | The first line of the `Makefile` loops over `sim/*/run.py`, so both are run once merged. Lesson 21's README says otherwise ("not in the Makefile"). That is the trap described in 3.2 |
| The FPGA's fit | "nextpnr placed 17,436 places … refused 18,759" (section 6) | `fit.py` counts 17,436 places for the design that placed. A trial at 18,759 did not place. So the most that places lies between the two (`board/STATUS.md`, row "FPGA code") |
| Layout marks and jumpers | No + / − at the battery pads; no "BRIDGE FOR DIFFERENTIAL"; jumpers drawn bridged; no vias under the 12 V regulator's pad (sections 2 and 5, from reviews written before 15:04) | `board/dual/layout.py` and `layoutcheck.py` (both last written at 15:04) now draw all four and check them in `layoutcheck.py` part 4b. They have never been run. See 2.7 |
| A seventh review | Not mentioned | `board/reviews/ship-readiness-2026-12-10.md` (15:15, 47 gaps). It is summarised in 2.7 |
| Fact-check at 15:28 (read-only, about 60 claims) | Line counts in 3.2 to 3.5 were whole-commit or changed-line totals; `before.txt` "20 FAIL"; `test_cst_after.txt` "PASS apart from the bank check"; worktrees "locked"; "all six reviews" | Corrected in place: `git show --numstat` gives `sim.cpp` +72/−11 (lesson 21) and +151/−22 (lesson 22), `identify.v` +62/−24, `channel_core.v` +133/−30. `identify_audit/before.txt` has 18 FAIL and 1 PASS. `test_cst_after.txt` passes the bank check; the NOT RUN line is in `f42_after_nopdf.txt`. No worktree is locked now. Seven reviews are untracked. 3.9's fit comparison now says nextpnr's LUT4 and `fit.py`'s places are different counts |
