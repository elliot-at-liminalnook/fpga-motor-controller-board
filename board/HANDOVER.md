# Handover: the two-channel motor controller

## Start here · December 12 · Rev A R on hold

Use [the final regression](dual/REGRESSION.md) at 93bbe87 and
[latest braking results](dual/BRAKING.md#integrated-braking-at-93bbe87).
The first candidate for redesign is a local 470 nF effective, 0.22 Ω
series branch with a 4 nH assumed connection across each bridge supply.
It is absent on R. Check feasibility under bias and pulse loading before
rerouting. Keep the 25K FPGA for now. Repeat braking with staged commands
and a failed branch. No full stopping distance is established.

Read [current results](STATUS.md#checks-2026-12-12), the
[review plan](dual/REV-A-PLAN.md) and [decision 44](decisions.md#owner-44).
The routed candidate has review exports. Keep the release hold through
all rework. Use the board digest in STATUS to match simulation evidence.
Start with [switch stress](../sim/02_gate_drive/MITIGATION.md) and
[driver pins](dual/fields/README.md). Resolve normal pulse stress and
fault shutdown separately, then recheck sensing, timing, both-axis stops,
thermal limits and manufacturing exceptions. Refill copper, extract loops
again and regenerate all outputs after layout changes.

Collect actual motor parameters, gear ratio, inertia, stationary loads,
stop frequency, pack acceptance, wiring and cooling contact before
claiming speed, torque or price. See [deferred options](REV-B-BACKLOG.md).
The old channel and comparison projects are historical controls.

## Archive

**Update, 2026-12-11.** See the [owner's answers](decisions.md#owner-43),
[rerun results](STATUS.md#checks-2026-12-11) and [proposed work plan](dual/REV-A-PLAN.md).
The sections below are the December 10 snapshot.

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
today's work was not committed to git at 15:15. (Since 15:30 it is, in `f89fa19`, but not verified.) A first power-up is at least one finished layout, one owner's review, one
board order and one parts order away. A motor turning is further still (section 1.3; section 5).

**Added at about 15:50: what changed after this handover was assembled.** The rest of this summary describes the
project at about 15:15 to 15:30. The points below come from files written between 15:25 and 15:45, with a few
notes from files committed up to 16:06 (`f504dd4`; checked about 16:20). Nothing was run for them either.
Section 1.4 lists each new file and what it recommends; Appendix B lists what the 16:20 pass corrected.

- **Today's work is now committed, but not verified.** Commit `f89fa19` (15:30) saved the main checkout:
  - the layout, the parts list, the bring-up plan and today's reviews;
  - the host library and the FPGA tests;
  - this handover;
  - `fpga/dual/INTEGRATION-TODO.md`, the integration list, so it is no longer only in scratch.

  Its message says it is "NOT a verified state".
  - **The newer files are committed too** (checked about 16:17). Commits `4a33dfe` to `f504dd4` (15:53 to 16:06)
    added `board/GUIDE.md`, `board/reviews/fmea-responses-2026-12-10.md`, the studies and wiring plans
    (`board/studies/`), the drafted lesson corrections (`board/reviews/lesson-corrections/`) and the bring-up dry
    run (`board/reviews/bringup-dryrun/`). The project copies of the studies, plans, dry run and correction notes
    are byte-for-byte the same as their scratch copies (`cmp`). `git status` now shows only this file modified and
    `.claude/` untracked.
  - **Still only in the scratch folder:** Gowin's UG714 PDF
    (`/tmp/claude-1000/s/375823816851/scratchpad/dl_ug714/UG714E.pdf`), and a few working files the new material
    points to (5.0 lists them).
  - **Maybe not pushed:** git's local copy of the remote branch (`origin/mkvi-features-9xjqow`, `db853d3`) is
    39 commits behind `f504dd4` (it was 34 behind `f89fa19`). Nobody checked the server itself.
- **Proposed answers to the failure-mode review: 51 changes, none applied**
  (`board/reviews/fmea-responses-2026-12-10.md`). Between them they cover hazards H0 to H39. The file gives each
  one a priority:
  - 18 before first power;
  - 20 before a motor turns;
  - 11 before full power;
  - 2 later.

  Examples of the "before first power" changes:
  - bus capacitors of a kind that fail open, not shorted;
  - an amplifier across the fuse, so that the board can see a partial short;
  - a resistor from each MOSFET's gate to its source;
  - two resistors that let the FPGA find a shorted MOSFET before switching anything.

  The file records 16 verdicts from a second reviewer. Seven say a proposal was not sound as drafted. Read those
  before applying anything.

  **Since then, a sceptical re-check of all 51** (`board/reviews/fix-recheck/`, one file per proposal and a
  README; commit `f504dd4`, 16:06; read-only). Its README judges 49 of the 51 to need changes, H17's crowbar
  "wrong as written" (it does not latch, so it holds +5V near 5.3 V and never shuts the board down), and only
  H21 sound, with small corrections. One example that changes a figure used below: the open-mode bus ceramics
  (FR H0/H37) are a net +4 parts, not +10. None of its corrections is folded into the rows of this document.
- **A reviewer re-worked the hand figures of 21 lessons and judged the lesson wrong in 55 places**
  (`board/reviews/hand-calcs-2026-12-10.md`: 478 figures re-worked, 405 agree). Most of the 55 change only the
  wording. These change a result or a choice:
  - **Lesson 05:** "76 A held, parts at their worst" goes from PASS to FAIL, with no room left under the trip.
    70 A held still keeps about 6 A of room.
  - **Lesson 01:** at a 60.3 V bus, 70 A has about −0.34 A of room under the trip with 1 % parts at their worst,
    not +0.9 A (HC-01 in 2.9; draft correction 00 puts it at −0.02 A).
  - **Lesson 08:** at the proposed 300 mA gate drive, the FPGA's 417 ns dead time no longer covers the gate twice.
    The rule fails, so safety then rests on the driver's own handshake.
  - **Lesson 11:** a short pulse pulls the trip input down by about 11 A, not 8.3 A. The current that can safely
    flow into the bridge falls from about 71 A to about 68 A.
  - **Lesson 23:** 30 A all day needs a heatsink of about 2.0 °C/W, not 2.2 °C/W. Separately, OPEN entry 6 (the
    shunts' heat) can mostly be closed.

  Corrections are drafted for all 55. None is applied (section 1.4).
- **A guide for newcomers** explains each block of the board in plain words, with its sources (`board/GUIDE.md`:
  12 sections and a glossary; in git since `4a33dfe`).
- **Twelve owner-decision studies (d01 to d12) and eight FPGA wiring plans (w01 to w08)** each end in a
  recommendation and a second reader's "Reviewed" section. They are in `board/studies/` (commit `ecd08a1`), with
  a README that gives each one's summary and its review notes. Section 1.4 gives each one's recommendation in one
  line. Read together, they show three things:
  - **The remaining FPGA work is larger than the room left for it.** Each plan estimates its own size, and the
    merge (w08) adds more. Together that is well over the room `fit.py` allows, so room must be made first, or a
    larger FPGA chosen (w04, w08, d08).
  - **Two studies give different power-up values for register 32** (the limit on each motor's winding current):
    66 A in d05; 60 A or less, perhaps 54 A, in d06.
  - **Two proposals use the same register number:** the speed bound (w03) and the FMEA's build identity (H36)
    both put a new setting at register 33 (2.8 lists the other clashes).
- **A dry run of all eight bring-up stages, and a check on parts stock** (the stock check was still running at
  15:45; `board/reviews/bringup-dryrun/`).
  - **The bring-up stages:** none is yet a procedure a newcomer can follow safely as written. Some expected
    readings are wrong, some probe points are unnamed, and several stages give no point at which to stop.
  - **The parts:**
    - no seller that could be read had the gate driver in stock;
    - every reseller read has dropped the FPGA module;
    - the converter chip now costs nearly twice what the parts list says;
    - the parts list prices the surge diode from the wrong part.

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
- **Added after:** a plain-words guide to the whole board (`board/GUIDE.md`).

**What is not proven**

- No board has been made, no part bought, no FPGA module loaded ("No board exists yet", `board/dual/BRINGUP.md`
  line 9).
- **The layout fails its checks:** 499 unrouted connections, 130 rule-check errors and 105 differences from the
  schematic. It also lacks the audit's 22 new parts (`board/features.md`; section 1.1, "Layout").
- **`make check` does not pass.** Section 1.2 says where it stops.
- Whether the FPGA's clock multiplier (the PLL) locks, whether its multiplier blocks multiply correctly, and every
  timing figure rest on open tools only (`fpga/dual/README.md`, "Not checked"; section 6.1).
- The three FPGA fix branches were saved half-way when the machine crashed. Their commits say "unverified" (section 3).
- **Added after:** some lesson results stand only because of an error in the hand figure. With the corrected
  figures, 76 A held with parts at their worst has no room under the trip, and neither has 70 A at a 60.3 V bus
  (`board/reviews/hand-calcs-2026-12-10.md`, lessons 05 and 01).

**The five most important open items**

1. **Most of today's work was not committed at 15:15.** That was 141 paths, 93 of them never added to git: the
   layout, the parts list, the bring-up plan, all of today's reviews, the host library and the FPGA tests
   (`git status`; section 3.10). The FPGA integration list and one Gowin PDF existed only in a scratch folder that
   a reboot can clear (Appendix A; section 3.6).
   - **Added after:** commit `f89fa19` (15:30) has since saved all of it, as a state it calls not verified. The
     integration list is now also in `fpga/dual/INTEGRATION-TODO.md`.
   - **What is still at risk:** the Gowin PDF and a few scratch working files (5.0). The studies, `board/GUIDE.md`
     and `board/reviews/fmea-responses-2026-12-10.md` were committed after 15:50 (`4a33dfe`, `ecd08a1`).
2. **The gate drivers are never set up.** `fpga/dual/rtl/dual_top.v` line 31 holds their chip select high, so they
   run at reset strength. That gives a simulated 197 V spike on 100 V MOSFETs if the power loop has the assumed
   10 nH (`fpga/dual/DRV8353.md` lines 3 to 8; `sim/02_gate_drive/DUAL.md`). The module that sets them up exists but
   is not wired in. How hard to drive the gates is the owner's choice between voltage spike and heat (section 4,
   B4; section 6.1 g).
   - **Added after, the recommendation:** study d06 says wire the module in as it is, at 300 mA both ways, and
     lower register 32 at the same time.
   - **Added after, the plan:** w01 gives the change. It is about 126 logic places, and about a dozen files must
     change in the same commit (section 1.4).
3. **The FPGA does not read `sys_ok`, the stop line's signal.** Releasing a stop while a run command is still
   standing restarts the bridge at full voltage (`board/reviews/audit-2026-12-10.md` finding 0; lesson 21
   finding 2). The pin must also get a pull-down, not a pull-up (`board/reviews/fmea-2026-12-10.md` H23). Section 2,
   rows S1-01 and S1-02.
   - **Added after, the plan:** w02 adds a latch that only a clear-faults command resets. It is about 15 places.
   - **Added after, the recommendation:** study d10 recommends the same latch, plus SYS_OK into the trip gates
     (section 1.4).
4. **Nothing enforces the limits that sit below the FPGA's 70 A.**
   - There is no brake resistor, so a speed ceiling must keep the motor's back-EMF under 58 V. That ceiling is not
     written yet.
   - The bulk capacitors allow about 35 A held in both motors, the wire pads 54 A, and the fuse 83 A when warm.
   - A bare board in still air holds only about 23 A per channel, and no heatsink is chosen.
   - Sources: `board/dual/circuit.py` `FPGA_MUST`; `sim/23_thermal_dual/README.md`; section 6.4.
   - **Added after:** the studies recommend an answer for each limit (section 1.4):
     - a speed limit of 15,660 rpm and no brake resistor (d01);
     - a held-current fold-back in the FPGA: d04 folds to 66 A summed (33 A each); its wiring plan w04 folds to
       30 A each instead, once 60 A in both has lasted 2 s, because at 33 A d04's budget would never empty (B1);
     - one Class T fuse at the battery and none on the board (d02);
     - a heatsink target of 1.0 °C/W, with a named insulating pad (d09).
5. **Single faults that nothing notices.** None of the failure-mode review's 40 hazards has a change made for it
   yet (`board/reviews/fmea-2026-12-10.md`). Examples:
   - a partial short across the bus that burns with nothing to see or clear it;
   - a MOSFET shorted while the motor turns;
   - one open resistor or bridged pin that silently defeats the stop line or the over-current trip.

   Section 2, rows S1-12 to S1-20.

   **Added after:** `board/reviews/fmea-responses-2026-12-10.md` now proposes a change for every hazard. None is
   applied, so the statement above still holds.

**The next three steps**

1. **Make today's work safe** (section 5, stage 0; section 3.10).
   - Read the half-edited circuit and layout diffs first.
   - Then commit in the groups of 3.10, each commit saying "unverified".
   - Copy the Gowin UG714 PDF into `docs/datasheets/` (section 3.6).
   - Ask the owner about adding `.claude/` to `.gitignore`.

   **Added after: what is done, and what is left.** `f89fa19` did the commit in one piece, not in 3.10's groups.
   Reading the half-edited circuit and layout diffs is still worth doing before building on them.

   Done since: `board/GUIDE.md`, the FMEA responses, the studies, the corrections and the dry run are committed
   (`4a33dfe`, `ecd08a1`; 1.4 gives their folders).

   Still to do:
   - copy the UG714 PDF from `/tmp/claude-1000/s/375823816851/scratchpad/dl_ug714/UG714E.pdf`;
   - decide whether the scratch working files listed in 5.0 are worth keeping;
   - ask about `.claude/`;
   - check whether `f89fa19` and the commits after it have been pushed.
2. **Bring the five side branches in, then rerun the checks one job at a time** (sections 3.8 and 3.9; the rule on
   heavy jobs is in 7.5). First decide what `make check` does with the checks lessons 21 and 22 fail on purpose
   (section 3.2).

   **Added after:** w08 tried every merge in a throw-away copy of the repository.
   - **The order:** lesson 21, lesson 22, identify, protection, top.
   - **Conflicts in the text are few.** Eight places merge cleanly but give wrong code or wrong tests, and three of
     those break `make check` by themselves.
   - **The merged design sits right at `fit.py`'s 18,000-place line.** About 18,200 places counted with the
     module's top, but about 18,070 (17,900 to 18,250) as `fit.py` counts it, so it may pass or fail. Only
     `build.py` can say whether it places (w08 sections 1 and 9, as corrected by its review).

   (`board/studies/w08-merge-order.md`)
3. **The owner's decisions** (section 4). Start with the four that block a first power-up:
   - the speed ceiling;
   - the battery fuse, lead and pre-charge;
   - what releasing a stop does;
   - the gate driver's settings.

   Then the FPGA integration list (Appendix A) can be written in.

   **Added after:** studies d01 to d12 give a recommendation for each of these four. They also cover held current,
   the trip, the encoder supply, the module, heat, the bulk capacitors, protection against static, and the
   fabrication spec (section 1.4). The w-plans give the FPGA changes as diffs, none of them applied.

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
| Appendix A | The FPGA integration list, copied out of the scratch folder (also in `fpga/dual/INTEGRATION-TODO.md`) |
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
  and copied whole into Appendix A, because a reboot can clear that folder. Since `f89fa19` it is also in the
  project as `fpga/dual/INTEGRATION-TODO.md`.

---

## 1. What exists, and what is proven (2026-12-10, about 15:15)

**What to take away.** The two-channel board exists as a complete schematic (429 parts, nothing left
undrawn), a bill of materials whose ratings pass their check, an FPGA design that places, routes and meets
timing with the open tools, a host library, and a written bring-up plan. **None of it has met hardware.** No
board has been made, no part has been bought, and no FPGA module has been loaded. The layout is started but
not finished, and `make check` does not pass today (1.2 says where it stops).

**Added after (about 15:50).** Most of this section was written at about 15:15. Lines marked **Added after** come
from files written between 15:25 and 15:45:
- the FMEA responses;
- the independent hand calculations;
- the newcomer's guide;
- the studies and wiring plans, the lesson corrections and the bring-up dry run (written in scratch, committed
  into the project after 15:50).

Section 1.4 lists them all. None of them changes what has met hardware, which is still nothing.

The terms used here are explained under "Words used throughout" at the top of this document.

### 1.0 Before reading the table: much of today's work is not committed

**Added after: this is now out of date.** The list below was true at 15:15.
- **What `f89fa19` saved:** commit `f89fa19` (15:30) added all of these files and the tracked files' edits, in
  one commit whose message says it is "NOT a verified state". The files written after it (`board/GUIDE.md`, the
  FMEA responses and the scratch material of 1.4) followed in `4a33dfe` to `f504dd4`. At about 16:17,
  `git status` showed only this file modified and `.claude/` untracked.
- **Maybe not pushed:** git's local copy of the remote branch is at `db853d3`, 39 commits behind `f504dd4`.
  Whether any of them is on the server was not checked.
- **What still holds:** the paragraph about the five side branches.

At 15:15, `git status` showed these as untracked (never committed): `host/`, `board/dual/layout.py`, `layoutcheck.py`,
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
- **Evidence:** lessons 01 to 13 redone on this board (`sim/NN/dual.py`, `DUAL.md`, untracked at 15:15, run by
  `make check`); `sim/15_limits`: 76 A held with typical parts and a cool motor, 70 A with tolerances counted
  (`board/features.md`, table "Shown in simulation only"; `sim/05_motor_plant/DUAL.md`); 2.0 kW a channel at
  50.4 V. Lesson 21 (branch): no fault tried takes a part past its rating at up to 30 A of field weakening.
- **Limits that override the 76 A:** the bulk capacitors allow about 35 A held in both motors (`decisions.md`
  41 k; `sim/09_bus_capacitors/DUAL.md`); the motor wire pads now take 6 mm² wire, rated 54 A (`decisions.md`
  42 g); the shunts at 76 A hold the project's half-power rule only up to a 73.7 °C terminal (`decisions.md`
  42 n; `board/reviews/pins-2026-12-10.md`, P0). Lesson 23 (`sim/23_thermal_dual/README.md`, untracked at 15:15): **bare,
  in still air at 40 °C, the board holds only about 23 A per channel**; 30 A all day needs a heatsink of
  2.2 °C/W or better, and no heatsink is chosen anywhere.
- **Not proven:** nothing limits the bus when a bridge is off and the battery's path is open; the FPGA must
  keep back-EMF under 58 V line to line (`circuit.py` OPEN 8; `decisions.md` 41 d). A resistive short across the
  bus is neither cleared nor seen (`board/reviews/fmea-2026-12-10.md`, H0 and H37). A shorted MOSFET with the
  motor turning cannot be stopped (FMEA H1). Phase B's back copper narrows to 2.8 mm, 32 °C rise (`LAYOUT.md`).
- **Added after, the hand-figure review** (`board/reviews/hand-calcs-2026-12-10.md`):
  - **Lesson 05, part 5:** "76 A held, parts at their worst" should be FAIL, with no room under the trip, not
    0.20 A. 70 A keeps about 6 A.
  - **Heatsink:** 30 A all day needs about 2.0 °C/W (1.75 to 2.1), not 2.2 °C/W (lesson 23).
  - **Bare board:** the 23 A per channel is itself a middle figure, with a range of 14 to 30 A (d09).
  - **Shunts:** the hand figures show OPEN entry 6 (the shunts' heat) can mostly be closed (lesson 23).
- **Added after, proposed, none applied:**
  - **Against a soft short** (`board/reviews/fmea-responses-2026-12-10.md`, H0 to H3 and H37):
    - bus ceramics of a kind that fail open (net +10 parts by the response; +4 by its re-check,
      `board/reviews/fix-recheck/`);
    - a battery-current amplifier across the fuse (6 parts);
    - a 10 kΩ resistor from gate to source on each MOSFET (12 parts);
    - two pull-up resistors per channel, so that a shorted MOSFET shows with everything off (4 parts);
    - a bridge self-test in the FPGA at each start.
    - The re-check judges each of these to need changes before use (summary, "Since then").
  - **The bus limits** (studies in `board/studies/`, section 1.4):
    - d01: keep no brake resistor and hold the speed limit;
    - d02: one Class T fuse at the battery;
    - d03: pre-charge through a resistor and a button;
    - d04: fold-back at 66 A summed (w04 plans 30 A each instead; B1);
    - d09: a 1.0 °C/W sink target and a named insulating pad.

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
- **Added after, the hand-figure review** (`board/reviews/hand-calcs-2026-12-10.md`):
  - **Lesson 02's bump:** the bump on the gate held off is about 1.43 V, not 1.80 V. The lesson was too pessimistic
    there. Its FAIL still stands, because of the 197 V spike.
  - **Lesson 08's dead-time rule:** with the proposed 300 mA words, the rule turns from PASS to FAIL. The 417 ns
    covers the off-going gate once, not twice.
- **Added after, the recommendation:** study d06 says:
  - wire `drv8353_cfg.v` in as it is (300/300 mA), with register 32 at 60 A or less;
  - raise the turn-off strength to 600 mA only once the loop inductance is measured at about 5 nH or less;
  - set VDS_LVL to 0.6 V and CBC to 0.
- **Added after, the plan:** w01 gives the diff. It also lists the lessons that fail on purpose once the module
  is wired in (02, 06 and 08). FMEA response H35 would add a check that re-reads the driver's settings while it
  runs.
- **Added after, stock** (`board/reviews/bringup-dryrun/stock-drv8353.md`): no seller that
  could be read had the DRV8353RSRGZR. The nearest swap is the DRV8350RSRGZR, which uses the same package and the
  same pins for everything this board connects. It comes with three small changes, one of them in the FPGA.

#### Sensing and trips (INA240A1 amplifiers, ADS7038 converters, LM339LV comparators, trip latch)

- **Exists:** drawn, including the audit's additions: a fixed 1 kΩ / 1 nF filter for each current comparator,
  and a separate 0.1 % divider for the over-voltage comparator, trip 58.2 to 63.1 V (`decisions.md` 41 f, j).
- **Evidence:** `sim/14_closed_loop` exercises the overcurrent trip (`features.md`, block 5 row); lessons 10 and
  11 on this board; lesson 22 (branch): trip level 79.73 A with perfect parts, 74.4 to 86.1 A at the corners.
- **Not proven:** **no run of this work reaches the over-voltage trip** (`features.md`, block 5 and the "After
  the audit" row). `sim/14_closed_loop` was **not re-run** after the audit's 22 parts (same row). On a corner
  board the hardware trip can act below the 70 A the FPGA may ask for (lesson 22, branch; proposed fixes in
  `integration_todo.md`, Appendix A item 11). The FPGA answers TRIP with a ramp, not a stop (FMEA H13). The
  ADS7038's offset figure assumes a calibration `ads7038_link.v` never asks for (lesson 22 README, error-model table).
- **Added after, the hand-figure review** (`board/reviews/hand-calcs-2026-12-10.md`):
  - **Lesson 01:** with 1 % divider parts at their worst, 70 A at a 60.3 V bus has about −0.34 A of room under the
    trip, not +0.9 A (HC-01; 6.7, M1).
  - **Lesson 11:** a short pulse dips the trip input by about 11 A, not 8.3 A. The current that can safely flow
    into the bridge falls from about 71 A to about 68 A.
  - **Lesson 10:** the 3.3 V rail is really about 3.318 V, which moves every scale the FPGA uses to turn counts into
    amps.
- **Added after, the recommendation:** study d05 says set register 32's power-up value to 66 A, leave the trip
  resistors as drawn, and revisit once the real switching spike is measured. d06 says 60 A or less. The owner
  must reconcile the two.
- **Added after, the plan:** w07 sets the converter's CAL bit, raises SENSE_LIMIT to 6.4 A and adds a second
  sample delay for the slow filter (about 70 to 90 places for its six items).

#### Supplies (12 V, 5 V, 3.3 V from the battery)

- **Evidence:** `sim/17_supplies`, 32 lines PASS (`board/STATUS.md`, Simulated row; confirmed by the claims
  review, `board/reviews/claims-2026-12-10.md`, finding 0). It found the 12 V coil saturating; fixed with a
  Bourns SRR1208 (`decisions.md` 40 a). `board/dual/check.py` part 5 adds up the loads.
- **Not proven:** **the module's running current is an allowance** (200 mA at 5 V), because no maker publishes
  it (`circuit.py` OPEN 0; `features.md` block 3 row). A failed regulator feedback puts 34 to 56 V on the 12 V
  rail or 12 V on the 5 V rail with nothing noticing (FMEA H16, H17). A 3.3 V rail that runs high is not
  detected, and every scale on the board moves with it (FMEA H18; lesson 22 README). With half the printed
  capacitance the 5 V rail dips to 3.1 V in an encoder short (`circuit.py` OPEN 13).
- **Added after, proposed, none applied** (`board/reviews/fmea-responses-2026-12-10.md`):
  - **H16 to H19:** an over-voltage watch on the 12 V rail, a crowbar on the 5 V rail, a window supervisor on
    3.3 V, and the 3.3 V regulator's power-good taken off `RUN`.
  - **A regulator's own switch stuck on** would be accepted and written down, not fixed.
  - The second reviewer judged the H16 proposal not sound as drafted.
- **Added after, stock** (`board/reviews/bringup-dryrun/stock-analog.md`): the LM5164 (the
  12 V regulator) is short at the easy sellers. Sellers listed on LCSC's own pages have it, 1 to 3 weeks later.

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
- **Added after, the plan:** w02 gives the `sys_ok` change: a pull-down and a per-channel latch, about 15 places.
  It must land in one commit with `sim/14_closed_loop/sim.cpp`, the pin file and three test benches.
- **Added after, the recommendation:** study d10 says:
  - on a pulled cable, coast at once;
  - the FPGA brakes only for a host that has gone silent;
  - latch to OFF after any stop;
  - add one AND gate per channel taking SYS_OK into the trip gates.
- **Added after, proposed:** FMEA responses H20, H22, H27 and H28 propose resistors and pin changes so that an
  open or shorted stop wire cannot read "run" (`board/reviews/fmea-responses-2026-12-10.md`).

#### CAN (TCAN1044A behind an ISO7763 isolator)

- **Evidence:** `sim/18_can`, 21 lines PASS: bus levels, timing at 1 and 2 Mbit/s, the stop line
  (`features.md`, block 7 row). Three faults found and fixed (`decisions.md` 40 b, c).
- **Not proven:** in lesson 14 the frames go straight to the FPGA's pin (`features.md`, block 7 row). The
  protocol in `fpga/dual/rtl/can_regs2.v` calls itself a placeholder, with no sequence number (`host/README.md`,
  "The protocol, in short"). The cable's 5 V and ground swapped is not survived (`decisions.md` 42 p). Nothing
  limits the cable's 5 V across boards (FMEA H29). The programming header's ground is the battery's negative
  (`decisions.md` 42 j).
- **Added after, the hand-figure review:** seven of lesson 18's figures were judged wrong. For example, the spare
  time when sending at 2 Mbit/s is about 19 ns, not 47 ns. No PASS or FAIL changes
  (`board/reviews/hand-calcs-2026-12-10.md`, 18_can).
- **Added after, the recommendation:** study d11 says:
  - keep the ESD2CAN24 on the CAN pair;
  - add a second ESD2CAN24 on the stop wire, and a TPD4E1U06 with 100 nF at the programming header;
  - program through an isolator off the board.
- **Added after, proposed:** FMEA response H36 would add a build identity at registers 33 and 34. The host would
  check it before releasing the stop wire. That clashes with w03, which also uses register 33.

#### Encoder ports (one per motor, AM26LV32E receiver, current-limited 5 V)

- **Evidence:** `sim/19_encoder_ports`, 22 lines PASS (counted 14:43; `STATUS.md`); two faults found and fixed
  (`decisions.md` 40 d to f); pull-ups changed to 2.2 kΩ (`decisions.md` 42 q).
- **Not proven:** an open-collector encoder on 2 m of cable is good to 314 kHz, too slow for the fastest motor
  with 2048 lines (`features.md`, block 8 row). No protection diode on the six signal wires (`circuit.py` OPEN 17;
  FMEA H32). The encoder's 5 V at the limit is 4.748 V against 4.75 V asked (`decisions.md` 42 s). **A dead
  encoder is not detected**, and a slow position error can reverse the torque unnoticed (`circuit.py` OPEN 11;
  lesson 21 findings 5 and 6). The motor thermistor shares the encoder plug and can be faked by an encoder
  signal (FMEA H33).
- **Added after, the hand-figure review:** lesson 19's README headline ("2 FAIL, exit 1") and its idle levels do
  not fit the board as drawn. With today's 2.2 kΩ pull-ups, the worst-case limit for an open-collector encoder is
  about 415 kHz, not 314 or 648 kHz (`board/reviews/hand-calcs-2026-12-10.md`, 19_encoder_ports; correction 44).
- **Added after, the recommendation:** study d07 says limit the encoder supply with 100 kΩ, use 0.1 % feedback
  resistors and keep the 0.27 Ω. The 4.75 V check would then start from the regulator's lowest output. Revisit
  this once an encoder is chosen.

#### FPGA module and its socket (Sipeed Tang Primer 25K, Gowin GW5A-25)

- **Evidence:** all 120 pins compared with Sipeed's own schematic (`features.md`, block 2 row); socket
  placement checked against Sipeed's footprint file (`check.py` part 11) and on the board (`layoutcheck.py`
  section 4); `sim/20_module_socket`, 18 lines PASS. Start-up resistors from Gowin UG987.
- **Not proven:** the module's current (above). **It can be plugged in half a turn round** (`circuit.py` OPEN 15).
  It is listed as retired by two shops (`board/dual/BOM.md`, "What to take away" 5 and the dearest-lines table).
  5 V sits on the pin beside the module's 3.3 V (FMEA H34).
- **Added after, stock** (`board/reviews/bringup-dryrun/stock-tang25k.md`):
  - **The socket is easy to get:** about 9,900 at Newark, figures from an aggregator site.
  - **The module is the risk:** every reseller read has dropped it, and Sipeed's own shop could not be read.
- **Added after, the recommendation:** study d08 says:
  - **for the first board:** if Sipeed still sells the module, buy spares now (five suggested) and keep the
    socket;
  - **for boards others build:** plan the GW5A-25 on the board itself.
- **Added after, the dry run of bring-up stage 4:** nothing checks for a module plugged in half a turn round.
  Read from the pin tables, that fit shorts the 5 V and 3.3 V rails to ground, which an ohmmeter would find
  before power (`board/reviews/bringup-dryrun/stage4.md`).

#### FPGA design (`fpga/dual/rtl`)

- **Exists:** two channels with current, speed and position control, motor identification, battery-current
  limits, field weakening, a self-checking multiplier block, and a top for the module with a 50 to 36 MHz PLL
  (`fpga/dual/README.md`).
- **Evidence:** `fpga/dual/build.py` report of 13:48: 18,028 of 23,040 logic cells (78 %), the 36 MHz clock good
  to 65.7 MHz on seed 1 (68.7 and 71.3 MHz on seeds 2 and 3); `test_cst.py`, `test_mul_dsp.py`, `test_motion.py`;
  the closed-loop lessons 14 to 16, which found 21 faults in the FPGA code, all fixed (`STATUS.md`, Simulated
  row); unit tests in `fpga/dual/tests/` (untracked at 15:15). Lesson 21 (branch) records a re-run of lessons 14 to 16.
- **Room left:** at most about 1,300 more places; a trial 1,300 larger did not place (`fpga/dual/README.md`, "How
  full it can get").
- **Not proven:** **nothing has been loaded into a module**; no loader tool is chosen (README section 4). Every
  delay comes from apicula's tables, not from Gowin. Whether the PLL locks with apicula's loop-filter settings is
  not known. The multiplier blocks are untimed by nextpnr and checked only by `build.py`'s own sum and the
  on-chip self-check (README, "Not checked"). **Missing pieces the board relies on** (`circuit.py` `FPGA_MUST`;
  `integration_todo.md`): reading `sys_ok`; writing the gate drivers' registers; reading the two thermistors per
  motor; a speed bound that keeps back-EMF under 58 V; a held-current limit near 35 A. The audit's FPGA findings
  (3 to 6, 8, 11 to 13, 21 to 27, 29) are being fixed on the three WIP branches, none verified.
- **Added after, the plans** (`board/studies/`, none applied; section 1.4): w01 to w07 give the missing pieces as
  diffs, with tests whose answers are known.
- **Added after, the room left in the FPGA:**
  - **The studies count it differently from the 1,300 above.** They measure against `fit.py`'s 18,000-place
    limit and find about 560 to 640 places left. The 1,300 runs from 17,436 up to the 18,759 that was seen to
    fail.
  - **The plans' own estimates, as corrected by their reviews:** drv8353_cfg about 126, sys_ok about 15, the
    speed bound about 170 to 190, the fold-back and temperature reading 810 to 1,200 (750 to 1,150 before its
    review), the restart fixes 20 to 90, the encoder check (w06) about 200 a channel for its d half, and w07's
    items 70 to 100. 5.1 sums them.
  - **The merge (w08) alone** brings the design to about 18,200 counted with the module's top, or about 18,070
    as `fit.py` counts it: right at its 18,000 line (w08 section 9).
  - **So the work does not fit as it stands.** Room must be made first, or a larger FPGA chosen (w04 section 7;
    d08).
- **Added after, the hand-figure review:** in lesson 16, the servo motor's gains would need a third halving if the
  hand figure did not borrow the simulation's own count. The check would then fail
  (`board/reviews/hand-calcs-2026-12-10.md`, 16_identify).

#### Host software (`host/motorctl`; untracked at 15:15, in `f89fa19` since)

- **Evidence:** tested against the real Verilog of `can_regs2.v` in Verilator and the project's CAN FD reference
  (`host/README.md`, "What to take away"); a simulated board in Python.
- **Not proven:** `PythonCanTransport` has never talked to a real adapter ("UNTESTED", `host/motorctl/transport.py`;
  `BRINGUP.md` blocked table). It follows a protocol its own Verilog calls a placeholder.
- **Added after, the dry run of stage 5:** stage 5 leaves out the whole CAN and host setup, and its command does
  not run as written (`board/reviews/bringup-dryrun/stage5.md`).

#### Layout (`board/dual/kicad/dual.kicad_pcb`; untracked at 15:15, in `f89fa19` since)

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
- **Added after, the recommendation:** study d12 proposes the fabrication spec:
  - 2 oz outer and 1 oz inner copper, with JLCPCB as the reference maker;
  - ENIG finish, filled and capped vias in pads, and a 0.12 mm stencil;
  - two questions to the maker about vias, answered before the layout is finished.
- **Added after, proposed:** FMEA responses add layout rules, for example bus ceramics at least 5 mm from holes,
  edges and wire pads, and a bulk can within 10 mm of each driver.
- **Added after, the dry run of stage 1:** every point stage 1 needs can be reached, but all 429 parts are on the
  top side and there are no test points (`board/reviews/bringup-dryrun/stage1.md`).

#### Bill of materials (`board/dual/BOM.md`, `bom.py`; untracked at 15:15, in `f89fa19` since)

- **Evidence:** `bom.py` **passes since 2026-12-10** (every part's rating against its net's worst voltage or
  power, `decisions.md` 42 a to e, m); 99 lines; about $224 for one board, $194 each at a hundred (`BOM.md`, Cost).
- **Not proven:** a third of the price is weak: $36 guessed (the twelve bulk capacitors, no seller found), $40
  from search summaries; LCSC prices are dated 2026-11-29 to 12-06 and cannot be refreshed on this machine
  (`BOM.md`, "How far to trust the prices"). **Zero stock at LCSC** for the gate drivers, the converters, the
  shunts and the fuse when read (`BOM.md`, dearest-lines table).
- **Added after, stock and price** (`board/reviews/bringup-dryrun/`, the `stock-*.md` files; read on 2026-12-10):
  - **The converter:** the ADS7038 now costs $11.53 at LCSC against $6.04 in the parts list. That is $21.96 more
    per board. ADS7038HIRTER is a drop-in with the same pins (`stock-analog.md`).
  - **The surge diode:** the parts list prices the SMBJ58A from an LCSC number that is now a 78L12 regulator
    (`stock-power.md`).
  - **The fuse:** 988 Bel 0ACH-K100 at DigiKey, and none at any other seller read (`stock-power.md`).
  - **The gate driver and the module:** see their rows above.
- **Added after, the recommendation:** study d11 says keep the EEHZS1K101UP bulk capacitors but get a real quote.
  The fallback is EEHZS1K820P (82 µF), which allows about 33 to 34 A held in both motors. The stock check
  (`stock-bulkcap.md`) found no seller for either part, and names TDK's B40910A0117M000 instead (4.E, E2).

#### Bring-up plan (`board/dual/BRINGUP.md`; untracked at 15:15, in `f89fa19` since)

- **Exists:** eight stages from "look and measure with no power" to "the limits", each with a table of expected
  readings written by `bringup_check.py` from the circuit and the FPGA source.
- **Not proven:** never used, and no board exists ("No board exists yet", line 9). `bringup_check.py`, which keeps
  those tables in step with the design, fails today and is not in `make check`
  (`board/reviews/ship-readiness-2026-12-10.md`, gap "bringup_check.py fails today"). Blocked today: stage 4 (no
  loader, no programmer), stages 5 to 8 (no `sys_ok`), stage 8 (driver registers not written, so no more than
  30 A), stages 4 to 8 (host never on a real adapter), every stage (no test points) (`BRINGUP.md`, "What stands in
  the way today").
- **Added after, a dry run of all eight stages** (read-only, one file per stage,
  `board/reviews/bringup-dryrun/stage1.md` to `stage8.md`):
  - **No stage is yet a procedure a newcomer can follow safely as written.**
  - **Stage 1:** four of its fourteen expected readings are wrong or misleading on a good board. In two of them
    (rows 1.6 and 1.7) the MOSFETs' own diodes pull the reading down, because `bringup_check.py` counts resistors
    only. Two safety faults are missed: an open fuse, and a gate whose driver trace is open.
  - **Stage 2:** nothing guards against a 5 V rail that runs high.
  - **Stage 3:** 22 gaps.
  - **Stage 6:** rows 6.5 to 6.8 fail before they start, because after reset the current loop's gains are 0.
  - **Stage 7:** it never says to plug in and check the encoder.
  - **Stage 8:** it is limits, not steps. Its 30 A ceiling is never put into the board, and its over-voltage test
    cannot be done on the stated battery.
  - **Two-channel scope:** several stages ask for more traces than the two-channel scope in the equipment list can
    show.
  - **Where to fix the tables:** in `bringup_check.py`, not in `BRINGUP.md` (stage1.md).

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

**Added after: two more review files.**

1. **The FMEA responses** (`board/reviews/fmea-responses-2026-12-10.md`; 15:34; in git since `4a33dfe`) now
   answer the 40 hazards with 51 proposed changes. So the "mostly not yet answered" above now means "answered in
   proposals, none applied".
   - **Kind:** 12 circuit, 12 FPGA, 12 both, 1 layout, 7 bring-up or service tests, and 7 accepted and written
     down.
   - **Priority:** as in the summary.
   - **Second reviewer:** 7 of the 16 verdicts it recorded say a proposal was not sound as drafted. A later
     re-check of all 51 (`board/reviews/fix-recheck/`, 16:06) finds 49 need changes (summary, "Since then").
   - **Unchecked figures:** several FPGA costs are estimates marked "NOT built".
   - **Nothing is applied,** so every hazard is still open in the files.
2. **The independent hand calculations** (`board/reviews/hand-calcs-2026-12-10.md`; 15:25; in `f89fa19`).
   - **What was checked:** a reviewer who saw only each check's claim re-worked 478 hand figures from 21 lessons.
     Where the result disagreed with the lesson, a third reviewer judged which was right.
   - **The result:** 405 agree, and the lesson was judged wrong in 55 places.
   - **What changes:** the summary at the top lists the ones that change a result or a choice. The rest change
     wording, or a figure that no check uses.
   - **What the file does not cover:** its totals do not add up (405 + 55 = 460 of 478), and two rows of its table
     (lessons 03 and 10) count more figures than were re-worked. The file does not say why.
   - **The lesson files are unchanged.** No simulation was run for it, and its corrections are only drafts (1.4).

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

**Added after.** The newer files add to that distance in four places:

- **The bring-up plan needs rewriting before anyone uses it.** The dry run finds every stage short of a
  procedure a newcomer could follow safely.
- **The FMEA responses add 18 changes marked "before first power"**, most of them new parts. They would have to
  go into the schematic and the layout before the layout is finished.
- **Some parts may be hard to get.** No stock was seen for the gate driver, and the FPGA module may no longer be
  sold.
- **The fabrication spec (d12) is still to be settled.** It needs answers from the maker.

(Section 1.4 gives the sources for all four.)

### 1.4 Written after this handover was assembled (15:25 to 15:45)

**What to take away.** None of these files changes the design, and none was checked by running anything. Most
were first written in the session's scratch folder, `/tmp/claude-1000/s/375823816851/scratchpad/`, which a reboot
can clear. **All of them are now in the project** (commits `4a33dfe` and `ecd08a1`, 15:53 to 15:59), and the
links below point at the project copies. `cmp` found the studies, plans, dry-run files and correction notes
byte-for-byte the same as their scratch copies at about 16:17. Each study's recommendation is still given here in
one line. Each study cites its own datasheet pages. **All twelve d-studies and all eight w-plans end with a
"Reviewed" section** from a second reader, and `board/studies/README.md` lists each review's corrections. (When
this subsection was first written, w04 and w08 had no review yet and w06 did not exist; the lines below follow the
reviewed text.) A recommendation is Claude's proposal. The owner decides.

**In the project**

| File | What it is |
|---|---|
| `board/reviews/fmea-responses-2026-12-10.md` (in `4a33dfe`) | 51 proposed changes for the 40 FMEA hazards, each with its cost, its priority and the check that would prove it (1.2) |
| `board/reviews/hand-calcs-2026-12-10.md` (in `f89fa19`) | 478 hand figures re-worked independently; the lesson judged wrong in 55 places (1.2) |
| `board/GUIDE.md` (in `4a33dfe`) | A guide for newcomers: what each block does and why, in 12 sections and a glossary, each figure with its source. Nothing was run for it |
| `fpga/dual/INTEGRATION-TODO.md` (in `f89fa19`) | The FPGA integration list, the same as Appendix A |

**Committed later still, not folded into this document** (named so they are not missed; read-only reviews, by
their commit messages):
- `board/FAQ.md`, `sim/LESSONS.md` and `board/reviews/rtl-read-2026-12-10.md` (a read-through of the FPGA sources,
  "29 new bugs confirmed by a second reader, none fixed"; `927fb46`);
- `board/reviews/proofread/` (suggested edits for GUIDE, HANDOVER, FAQ and the lesson index, not applied;
  `aade213`);
- `board/reviews/pin-recheck/` (the pin logs re-checked against datasheets, 24 parts) and
  `board/reviews/fix-recheck/` (a second review of each of the 51 FMEA fixes; see the summary) (`f504dd4`).

**Owner-decision studies** (`board/studies/`)

| Study | Recommends |
|---|---|
| `d01-brake.md` | No brake resistor. The FPGA holds the D5065 under 15,660 rpm, so the bus stays under 56.6 V, and this becomes a check before fabrication. Add a chopper only if more than about 35 A of field weakening is wanted |
| `d02-fuse.md` | One Class T fuse (Eaton JJN-100) at the battery's + terminal and none on the board. First read the JJN's clearing I²t, and settle the 54 A lead against the fuse rating (JJN-50 if the battery limit stays at 54 A or less) |
| `d03-precharge.md` | Pre-charge through a 4.7 to 10 Ω pulse-rated resistor and a button around the isolator, with the plug mated only while the isolator is open. Add a UVLO divider on the 12 V regulator as a safety net |
| `d04-held-current.md` | No more bulk capacitors. The FPGA folds back at 66 A summed across both motors (33 A each), with a budget that allows 60 A in both for 2 s. Its wiring plan, w04, folds to 30 A each instead (B1) |
| `d05-trip-vs-limit.md` | Register 32 powers up at 66 A (67 A at most). Leave the trip resistors as drawn, and revisit once the real switching spike is measured |
| `d06-gate-drive.md` | Wire in `drv8353_cfg.v` as it is (300/300 mA), with register 32 at 60 A or less. Go to 600 mA turn-off only once the loop inductance is known to be about 5 nH or less. VDS_LVL 0.6 V; CBC = 0 |
| `d07-encoder5v.md` | Limit the encoder supply with 100 kΩ, use 0.1 % feedback resistors and keep the 0.27 Ω. The 4.75 V check starts from the regulator's lowest output. Revisit once an encoder is chosen |
| `d08-module.md` | Buy spare Tang Primer 25K modules now if Sipeed still sells them, and keep the socket for the first board. For boards others build, put the GW5A-25 on the board itself |
| `d09-thermal.md` | Aim for 1.0 °C/W from sink to air at 40 °C. Name an insulating pad rated well over 100 V, and use a 5 mm aluminium plate as the board's own sink. Before any bare-board test above about 14 A per channel, the FPGA must read the thermistors and fold back |
| `d10-can-loss-estop.md` | On a pulled cable, coast at once; the FPGA brakes only for a host that has gone silent. Latch to OFF in the FPGA after any stop, with no restart by itself. Add one AND gate per channel taking SYS_OK into the trip gates |
| `d11-bulkcap-esd-misc.md` | Keep EEHZS1K101UP and get a quote (fallback EEHZS1K820P). Add an ESD2CAN24 on the stop wire and a TPD4E1U06 at the programming header. Program through an isolator off the board. Keep the 6 mm² pads with silicone wire, held still to 54 A |
| `d12-fab-spec.md` | 2 oz outer and 1 oz inner copper, with JLCPCB as the reference maker. ENIG finish, filled and capped vias in pads, a 0.12 mm stencil and three fiducials. Ask the maker two questions about vias first |

**FPGA wiring plans** (same folder; each a diff with known-answer tests; none applied, nothing built)

| Plan | Recommends |
|---|---|
| `w01-drv-cfg.md` | Wire in `drv8353_cfg.v`: about 35 lines and about 126 places. About a dozen files must change in the same commit, including a serial-port driver model in `sim/14_closed_loop/sim.cpp`. It does not close the `sys_ok` hole |
| `w02-sysok-latch.md` | A `sys_ok` input with a pull-down, and a per-channel latch that only clear-faults resets: about 15 places. One commit with `sim.cpp`, the pin file and three test benches |
| `w03-speed-bound.md` | Compare the feed-forward back-EMF figure with a new register 33, and above it allow no torque that would speed the motor up: about 170 to 190 places. Lesson 21's `trip_open_deep` should then pass. Register 33 is also claimed by FMEA response H36 |
| `w04-foldback-temp.md` | A shared current budget that folds both channels to 30 A each once 60 A in both has lasted 2 s (it departs from d04's 33 A), plus a thermistor reading in a third converter frame. At 810 to 1,200 places (750 to 1,150 before its review) it probably does not fit as it stands. Owner choices are in its section 10 |
| `w05-restart-fixes.md` | Three restart fixes: no zero-current measurement into a turning motor; TRIP goes straight to OFF (FMEA H13); clear-faults is obeyed after a trip. About 20 to 90 places. Lesson 21 must settle a restart above base speed |
| `w06-detect.md` | A check that the position sensor is still right: compare the voltage the loop applies with what the motor should need, in volts, and set `fault_sense` and a new status bit 11 when they part. Replayed over lesson 21's saved logs (nothing run), it caught a pulled cable and the slow drift with no false faults. About 200 places a channel for the d half, about 350 with the q half. Its limits fit the D5065 only. Written at 15:58 |
| `w07-timing-misc.md` | Six small items: a slow-filter sample delay, the shortest pulse, the dead-time counter width, the converter's CAL bit, SENSE_LIMIT at 6.4 A, and inductance noise. About 70 to 100 places (70 to 90 before its review). The shortest pulse and the CAL bit need owner choices |
| `w08-merge-order.md` | Merge lesson 21, lesson 22, identify, protection, top, in that order (tried in a scratch clone, `refs/trial/d3`). Eight merges are clean but wrong, and three of them break `make check`. After the merge, about 18,200 places counted with the module's top, about 18,070 as `fit.py` counts it: right at its 18,000 line. The re-runs take about an hour, one at a time |

**Drafted lesson corrections** (`board/reviews/lesson-corrections/`)

- **What they are:** one file for each of the 55 places in `hand-calcs-2026-12-10.md`, in the same order
  (`00.md` is lesson 01, `54.md` is the last of lesson 23).
- **Progress:** all 55 files existed at about 15:50, and all 55 are in the project, with a README giving each
  draft's one-line result.
- **What each holds:** what is affected, and a proposed change to the lesson's text or script. Two come with a
  `.patch` file in the project (`00.patch`, `39.patch`). The `26.diff` and `46.diff` files and the drafters'
  working folders stayed in the scratch folder only.
- **Where they disagree with the review:** some differ from it in the detail. For example, correction 06 puts
  the lesson 05 shortfall at about 0.16 A, where the review gives 0.02 to 0.12 A.
- **None is applied.** The project rule still holds: each needs its lesson re-run against its hand figure,
  one job at a time.

**Bring-up dry run and parts stock** (`board/reviews/bringup-dryrun/`, with a README; still being written at
15:45, finished by 15:53)

| File | Finds |
|---|---|
| `stage1.md` to `stage8.md` | Each stage walked through against the circuit, the board file and the datasheets, with a corrected version. The findings are under "Bring-up plan" in 1.1. Fix the tables in `bringup_check.py`, not in `BRINGUP.md` |
| `stock-tang25k.md` | The socket is easy to get; the module is the risk |
| `stock-drv8353.md` | The gate driver is still made, but no stock was seen. DRV8350RSRGZR is the nearest swap |
| `stock-analog.md` | All seven TI chips are still made. The ADS7038 is $21.96 dearer per board than the parts list says. The LM5164 is short |
| `stock-power.md` | The SMBJ58A price comes from the wrong part. The Bel fuse is in stock only at DigiKey |
| `stock-bulkcap.md` | No seller for EEHZS1K101UP or its 82 µF sister. TDK's B40910A0117M000 fits the same pads (4.E, E2) |

---

## 2. Today's findings in one register (2026-12-10)

**What to take away.** Six reviews and two new lessons were written on 2026-12-10. Between them they found
256 faults. Once the same fault found by several reviews is counted once, there are **104 rows** below. Of those:

- **18 are fixed in the main checkout.** At 15:15 none of these was committed: `git status` showed
  `board/decisions.md`, `board/dual/circuit.py`, the lessons' files and the Makefile as modified. Commit
  `f89fa19` (15:30) has since saved them, as a state it calls not verified.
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

**Added after the register was assembled (about 16:00).** Three things changed in this section. Nothing was run
for them.

- **The FMEA responses are finished.** `board/reviews/fmea-responses-2026-12-10.md` holds 51 proposed fixes for
  the 40 hazards. None is applied. Each S1 and S2 row that cites an F hazard now ends with a note naming its
  response, and 2.8 lists the places where responses clash with each other.
- **The lesson hand-figure review is added.** 2.9 holds 23 new rows (HC-01 to HC-23). They come from the places in
  `board/reviews/hand-calcs-2026-12-10.md` where a lesson's figure was judged wrong and the error matters. They are
  counted apart from the 104 rows, so the totals in 2.1 do not change.
- **The owner studies are linked.** 2.10 says which study (now in `board/studies/`) answers which row.
- **Later still (16:06):** a re-check of all 51 FMEA fixes (`board/reviews/fix-recheck/`) judges 49 to need
  changes. The FR notes in the rows below give each response as first written, not as re-checked.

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
- **Status words.** FIXED-MAIN: done in the main checkout (uncommitted at 15:15; in `f89fa19` since, unverified). FIXED-BR: done on an unmerged branch,
  unverified. ASSIGNED: someone was given it and did not finish. OWNER: written down as OPEN or as a limit, and
  waiting for the owner to decide. OPEN: nothing done yet.
- **Proposed fixes are the reviewers' proposals.** No new datasheet was read for this register. Where a fix
  names a part (for example a BZX84C5V1 or an SN74LVC1G11), that part's own datasheet still has to be read
  before the fix is accepted.
- **FR Hn (line N)** = the response to FMEA hazard n in `board/reviews/fmea-responses-2026-12-10.md`, starting at
  that line. Each note gives the response's kind (circuit, fpga, both, layout, a bring-up or service test, or
  accept and document) and its priority. The priorities are: before first power, before first motor, before full
  power, later. A second agent reviewed each response. Figures the file marks "NOT built" or "NOT simulated" are
  estimates. Where a response gives a different fix from the row's own "Proposed fix", the note says so.

---

### 2.2 S1: Safety (20)

| ID | Subsystem | Finding | Found by | Status | Proposed fix |
|---|---|---|---|---|---|
| S1-01 | Stop line / FPGA | The stop line or the watchdog can cut the bridge without the FPGA knowing. The loop keeps winding up, and when the stop is released the motor gets full voltage and the bridge starts again by itself | A0, A7, L21 #2 (B) | Circuit side FIXED-MAIN: `SYS_OK_R` goes to J1 pin 18 through 1 kΩ (D41a). FPGA side ASSIGNED: integration_todo "sys_ok input". BR-TOP's `make_cst.PENDING` prints `sys_ok` as OPEN, and BR-PROT's test says "findings 0/7 ... not done" | Latch `sys_ok` low in the same way as `tripped`, so only clear-faults plus a new run command restarts. Optionally AND `SYS_OK` into the trip gates' B inputs, for a 0.2 µs cut (L21 B). **FMEA (related; this row cites no F hazard):** FR H26 (line 1038) and FR H25 (line 991) add the `sys_ok` input and a check of the stop chain at each power-up. See S1-02 and S1-19 |
| S1-02 | Stop line / FPGA pins | `sys_ok` will be given the FPGA's internal pull-UP by the constraint generator's rule. A broken R158 or a bad socket contact then reads "run" and hides every stop | F H23 | ASSIGNED: integration_todo ("H23: sys_ok must get a pull-DOWN") | `PULL_MODE=DOWN` for `sys_ok` in `make_cst.py`, plus a `test_cst.py` case that fails if it is pulled up. **FMEA:** FR H23 (line 942; fpga; before first motor), the same fix with `PULL_STRENGTH=WEAK`. Not verified: whether the open tools honour `PULL_STRENGTH`. The response says H25's start-up test (S1-19) is what really closes it |
| S1-03 | Module socket | An open or intermittent FPGA_EN contact cuts a channel's ENABLE without the FPGA knowing. This brings back audit finding 7 through the socket, and the SYS_OK fix does not see it | F H35 | OPEN | Read each channel's real enable back: `M1_EN` and `M2_EN` to J12 pins 20 and 22 through 1 kΩ. If the FPGA is running and awake but reads EN low, go to OFF and latch the fault. **FMEA, a different route:** FR H35 (line 1342; fpga; before first motor) needs no new pins. Wire in `drv8353_cfg.v` (S2-01) and read the driver's register 3 every few periods. A sleeping driver reads 0x7FF and a reset one 0x3FF, not the 0x343 written, so the channel goes to OFF and latches. J1 pins 20 and 22 stay in reserve for the read-back drawn here |
| S1-04 | FPGA protection | A stop never switches the bridge off while the loop's voltage is saturated for a reason other than speed (for example, no motor connected). `fast` latches, and clear-faults and loss of the link do nothing | A3 | FIXED-BR (BR-PROT: cases F3a to F3c; a 2 s backstop sets status bit 12; `sim/15_limits/README.md` part 7) | As done on the branch: a braking stop needs the rotor to be turning, and lasts 2 s at most |
| S1-05 | FPGA protection | The FPGA answers the board's hardware TRIP with a ramp or the brake-first path, not a stop. If the latch's output side fails, the bridge keeps switching. After a trip above base speed, clear-faults is refused until the motor has coasted down. A TRIP_OK track bridged to FPGA_EN shows nothing until a trip | F H13, F H12, L21 #4 (D), L owner-decision-16 | ASSIGNED: integration_todo ("H13" and lesson 21's `.fast(fast && !t2 && nf2)`). BR-PROT adds a `halt` input to `safety.v`, but uses it only for nFAULT and the time-outs, not for TRIP | When `t2` is set, go straight to OFF using `halt`. Set `fpga_en = run && !t2` and gate pwm3 with `!t2`. Add a 100 kΩ pull-down at the far end of TRIP_OK. **FMEA:** FR H13 (line 431; both; before first motor): `hw_trip = t2 || tripped` takes `fpga_en` and pwm3 low, and a new `hard_stop` input puts `safety.v` straight to OFF. TRIP_OK is read back through 10 kΩ on converter 2's AIN4, with 100 kΩ to ground at U21 pin 2, and a wrong level refuses run. After a trip, the "brake first" path no longer runs. FR H12 (line 406; both; before first power): 150 Ω in series with FPGA_EN, and the 1.5 kΩ pull-down moved to the gate side, so the latch wins over a U21/U42 pin 1-2 bridge |
| S1-06 | FPGA current limit | The winding current limit (register 32) holds only iq. The d current, field weakening's own maximum and the identification test current can all go past `i_max` | A4, A22 | FIXED-BR (BR-PROT cases F4a to F4d; BR-ID finding 22) | As done on the branches: clip d to ±`i_max` first, then q to what is left |
| S1-07 | FPGA position and speed loops | Speed and position modes run away when the sensor counts backwards (`dir = 1`): `motion.v` ignored `dir` | A5 | FIXED-BR (BR-PROT, `motion.v`, cases F5a to F5c) | As done on the branch |
| S1-08 | FPGA encoder | The encoder's Z (index) pulse zeroes the count in the middle of a run, so the commutation angle and the position jump | A6 | FIXED-BR (BR-PROT, case F6; status bit 14) | Z no longer zeroes the count; it only sets a status bit |
| S1-09 | FPGA gate-driver faults | The driver's nFAULT signal is not latched (the board restarts into the fault). With field weakening the stop's ramp never ends. The board may never start during the driver's wake-up | A8 | FIXED-BR (BR-PROT cases F8a to F8c; status bit 11. Ignoring nFAULT during tWAKE is UNVERIFIED: the datasheet is silent on it) | As done on the branch |
| S1-10 | FPGA sensors | A dead or unplugged encoder is not detected, so the motor is held at full current standing still. A sensor that fails at low speed, or drifts slowly (400 counts over 20 ms), reverses the torque without being noticed | A27 (encoder part), L21 #5, L21 #6, OPEN list | Partly FIXED-BR: BR-PROT's status bit 13 trips on 20.6 A or more with no count for 2 s (its figures are marked PLACEHOLDERS). Failure at low speed and slow drift are OPEN | Compare `vq − ff` and `vd` with a limit over several periods, and set `fault_sense` (L21 E) |
| S1-11 | Battery entry | No battery can meet both the board's own battery requirement and the fuse's 1000 A breaking limit. The 100 A fuse is sure of only 83 A on a warm board, under the 95 A the two channels take at their corner. That 95 A is 2 × 47 A worked by hand, not simulated | A2, C9 | OWNER: D41b (a fuse at the battery is REQUIRED, off the board); OPEN list; correction in `decisions.md` line 1172 | A fuse at the battery terminals; the owner sets the battery's figures. See also S1-12. Related: FR H39 (line 682, see S2-09). HC-10 and HC-11 add a braking limit to the battery's figures |
| S1-12 | Bus capacitors | A resistive short across the bus (a cracked 2.2 µF 1210 capacitor, or a leaking bulk can) is never cleared and never seen: a fire on the board | F H0, F H6, F H37 | OPEN | Bus ceramics that fail open (two in series, or soft-termination parts). A layout rule keeping them away from edges, holes and wire pads. A battery-current reading compared with the loop's own estimate (H37 a). **FMEA:** to prevent it, FR H0/H37 (line 7; circuit; before first power) and FR H6 (line 244): every bus ceramic becomes a KEMET open-mode, flexible-termination part. That means three 1.5 µF per half-bridge with CVM2 deleted, net +10 parts. The capacitance left at 50 V is unknown. FR H6/H4 (line 257; layout) adds a 5 mm keep-out from holes, edges and wire pads. To detect it, FR H0/H37 (line 26; both; before first power): an INA240 across the fuse F1 reads battery current. A "bus leak" bit is set when both bridges are off, and the host must open an isolator off the board. Service steps are at line 155; what is left is written down at line 296 |
| S1-13 | Power stage | A shorted MOSFET with the motor turning: nothing on the board can stop the motor's short-circuit current | F H1 | OPEN | Write it down for the builder (`features.md`, BRINGUP). Add a bridge test before each start in the FPGA. Consider switching on all three FETs on the shorted side. **FMEA:** FR H1 (line 132; accept and document; before first motor): write it down. FR H1/H3/H2 (line 66; circuit; before first power): two 100 kΩ from VBUS to phase A per channel, so a shorted FET shows at rest. FR H1/H3/H2 (line 87; fpga; before first motor): `bridge_test.v` pulses each pair of FETs before every start. That is 300 to 450 LUT4, not built, and may not fit with the other FPGA items |
| S1-14 | Gate driver | The gate driver is a single point of failure for every stop path, and its short-circuit (VDS) monitor is never shown working or even set up | F H8, L21 G | OPEN (depends on S2-01) | Record it in the OPEN list. Add an FPGA fault for current seen while enable is off. Configure the VDS monitor once S2-01 is done. **FMEA:** FR H7/H8 (line 179; fpga; before first motor): hold ENABLE about 35 µs after a fault to read the driver's fault registers. This builds on `drv8353_cfg`. FR H8 (line 205; fpga; before full power): a report-only bit for "current while the bridge is off" (5 A for 0.8 ms). FR H8/H7/H4 (line 192; bring-up and service): a bridge self-test that shows the VDS monitor and nFAULT working on all twelve FETs. FR H8 (line 218): accept the single point and write it down |
| S1-15 | Over-current trip | One open resistor (R43/R92, 18.7 kΩ) stops all six of a channel's comparators from ever switching. A pin bridge on U19/U40 holds the latch untripped. Both are silent | F H9, F H10 | OPEN | Read OC_HI_REF and OC_LO_REF back on spare converter inputs and refuse to run if either is wrong. Inject a test trip at start-up. **FMEA:** FR H9 (line 313; both; before first power): converter 2's AIN7 reads OC_HI_REF through 2.2 kΩ. Reading that one node is enough, because any single fault in the divider moves it. The second reviewer asks for a band of about ±3 % and the CAL bit set. FR H10 (line 346; both; before full power): the same pin, driven low as an output, injects a test trip through both comparator packages and the latch. It runs in OFF after each reset and adds up to 10 ms at start |
| S1-16 | Stop line | A single fault can defeat the stop line: 5 V bridged to U53's PG pin holds RUN high | F H19 | OPEN | Take PG off RUN and give it its own input on the may-run gate (a three-input AND such as SN74LVC1G11). Ties in with S3-06. **FMEA:** FR H19 (line 793; circuit; before first motor), as proposed here. U44 becomes an SN74LVC1G11 whose inputs are RAIL_OK (from H18's supervisor, S2-15), WDT_OK and RUN. R159 is deleted and RUN is driven push-pull |
| S1-17 | Stop line | One open resistor at the stop wire's input (R103, R102 or U54 pin 2) leaves the input floating, and the diode's leakage pulls it toward "run" | F H20, F H27 | OPEN | A second pull-down from RUN_F to GND_F (22 to 47 kΩ, worked in H20 and H27). **FMEA:** FR H20 (line 858; both; before first power) gives 22 kΩ at U54 pin 2. FR H27 (line 1084; circuit; before first power) gives 24 kΩ in the same place. Both reject 47 kΩ. **It is one resistor with two values.** H21's shared-wire sum (S1-18) was worked at 22 kΩ, so redo it if 24 kΩ is chosen |
| S1-18 | Stop line | A clamp that fails short (D2 or the BAS16) reads "run" on every board on the cable. Battery-side nets (RUN, WDT_OK, SYS_OK, the gates' 2B inputs) have no defined level when their driver opens. CANL sits next to the stop wire (GH pins 4 and 5) | F H21, F H26, F H22, F H28 | OPEN | Clamp toward GND_F. Pull-downs wherever low means stop. Re-order the CAN connector so the stop wire's only neighbour is GND_F. **FMEA, partly a different fix:** FR H21 (line 884; both; before first motor) says do **not** move the clamp to GND_F, because that brings back the old Zener's fault. Keep the BAS16 and rely on H20's 22 kΩ plus the start-up stop test. FR H26 (line 1038; fpga; before first motor) proves the stop chain at each power-up and also keeps the BAS16. FR H22 (line 903; both; before first power) adds six pull resistors: RUN 33 kΩ, WDT_OK 33 kΩ, SYS_OK 15 kΩ at each enable gate, and 100 kΩ pull-ups on STOP_ISO and FAR_LOST. The reviewer's 100 kΩ on RUN fails. FR H28 (line 1124; circuit; before first power) makes the GH pin order RUN_F_IN, GND_F, CANH, CANL, +5V_F. Old cables no longer fit |
| S1-19 | Stop line / watchdog | The watchdog can fail silently (R99 open, U43 stuck), and a stop chain stuck at "run" is found at most once, by bring-up stage 3 | F H24, F H25 | OPEN | An FPGA self-test at each start (withhold the kicks for 2 ms). Arming: accept run only after the FPGA has seen `sys_ok` go low and then high. **FMEA:** FR H24 (line 964) and FR H25 (line 991), both fpga, before first motor, as one module, `stop_check.v`. It is a scratch draft that synthesised to 57 LUT4, 44 ALU and 36 FF. At each start it freezes the kick and expects `sys_ok` to fall within 0.5 to 2.0 ms. It accepts run only after a stop press seen while CAN traffic runs. The owner must accept pressing and releasing the stop at every start. FR H26 (line 1038) proposes a similar power-up check of its own; the two should become one |
| S1-20 | Module | A module carrying any design but ours can drive every pin in the gate chain. The only safeguard is a bring-up step for the first board | F H36 | OPEN | The first time a module is powered, keep the cable side unpowered. The host refuses to send run unless the design's identity register matches. **FMEA:** FR H36 (line 1375; fpga; before first motor): a 32-bit build identity (SHA-256 of the sources and pin map) in read-only registers 33 and 34. The host keeps the stop wire at "stop" until every node reports an identity on its list. Registers 33 and 34 are also claimed by other proposals (2.8) |

### 2.3 S2: Damage or will not work (26)

| ID | Subsystem | Finding | Found by | Status | Proposed fix |
|---|---|---|---|---|---|
| S2-01 | Gate driver setup | The FPGA never writes the DRV8353's registers, so the driver runs on its reset values. IDRIVE (gate current) is 1 A on and 2 A off: 197 V simulated at turn-off on a 100 V MOSFET, assuming 10 nH of loop inductance, and a possible gate bump. The power-up VDS level is reset too. The registers are wiped again whenever ENABLE is low for 1 ms, which happens on every stop | A9, A10, L fpga-1, fpga-2, fpga-3, fpga-4, fpga-6, fpga-7, fpga-10 | ASSIGNED: `drv8353_cfg.v` is in commit 396fdb4 but not wired in. The pieces still to add are listed in `fpga/dual/DRV8353.md` section 6 and in integration_todo item 1 | Wire `drv8353_cfg` in, and rewrite the registers after every time ENABLE goes low. The owner picks IDRIVE. It is a trade. At 76 A, 0.3 A raises the switching heat per MOSFET from 1.85 to 8.2 W by lesson 02's sum, or from 3.2 to 12.5 W by lesson 06's. The two sums are not reconciled (L owner-decision-4, owner-decision-8; section 4, B4). Related FMEA responses that need `drv8353_cfg` first: FR H35 (line 1342) and FR H7/H8 (line 179). HC-05 to HC-08 correct figures used in this choice |
| S2-02 | Back-EMF over the bus | Field weakening has no speed limit. With the bridge off and the battery's path open, the MOSFETs' diodes charge the bus to the motor's own voltage: 60 to 80 V above about 16,300 rpm (the audit's back-EMF figure; on the bus, after two diode drops, 60.3 V comes at 16,650 rpm: section 4, A1), on 80 V parts, with only a 5 W surge diode to hold it. Past about 17,800 rpm that diode cannot hold it | A12, A20, L21 #1 (A) | Circuit side OWNER: D41d, "back-EMF under 58 V", OPEN list. FPGA side ASSIGNED: integration_todo "speed bound" | A speed ceiling in `channel_core.v`: compare `ff` (speed × flux) with a new register limit. A motor driven from outside is not covered except by a brake resistor or clamp. HC-09: current through the diodes starts at about 14,000 rpm, not 15,040 |
| S2-03 | FPGA identify | RAMP2 raises the open-loop voltage with no V_MAX limit, until it wraps to full negative | A11 | FIXED-BR (BR-ID) | As done on the branch |
| S2-04 | FPGA identify | RAMP2, SET2, STEP and ROT1 have no timeout. The test current is held for ever, and identification locks up for both channels | A13 | FIXED-BR (BR-ID: flag 8, TIMEOUT) | As done on the branch |
| S2-05 | Battery plug-in | The driver's VDRAIN pin allows at most 2 V/µs. Plugging in with no pre-charge can exceed that and ring the bus past 80 V. The pre-charge requirement can be met on paper and still give a plug-in with no pre-charge | A15, F H38, C8 | OWNER: D41e (pre-charge REQUIRED, off the board); correction under D41 "Corrections, row e". H38 OPEN | Rewrite the requirement: pre-charge through 1 to about 15 Ω, hold at least 5 RC, at every contact that closes (H38). **FMEA:** FR H38 (line 619; bring-up or service test; before full power) narrows it to 1 to 10 Ω, held at least 0.1 s, at every contact that can close the battery path. Above about 16.7 Ω the logic's 10.8 W can stall the charge. The text changes in four places; no board parts change |
| S2-06 | Over-voltage trip | The trip level was a typed constant, not worked from the resistors. The comparator read the bus through a 317 µs filter, 8 to 14 V late on a rising bus | A28, A31 (lessons 04 and 13, per D42) | FIXED-MAIN: D41j gives it its own 3.2 µs divider with 0.1 % parts, 58.2 to 63.1 V | Done |
| S2-07 | Over-voltage trip | One open or short in the over-voltage path silently removes that channel's trip. An open R151/R157 drives the LM339LV's input far past its 6 V rating, and the same package holds phase C's current comparators | F H14, F H15 | OPEN | A second over-voltage trip in the FPGA, from its own bus reading. A clamp on OV_SENSE (the FMEA proposes a BZX84C5V1, which costs about 0.27 % of the level). **FMEA:** FR H14 part 1 (line 458; fpga; before first motor) adds a second over-voltage stop from the FPGA's own bus reading, with no parts. Charging stops at 54.0 V and the bridge stops at 56.5 V. FR H14 part 2 (line 497; both; before first motor): 1 kΩ links put OV_SENSE and OV_TRIP_REF on converter 2's AIN4 and AIN7, so the FPGA watches the hardware path. FR H15 (line 577; circuit; before first power): that same 1 kΩ link limits the LM339LV's input when R151/R157 opens, **so no BZX84C5V1 is needed**. The diode drop it relies on is not in TI's sheet (unverified) |
| S2-08 | Bus reading | The FPGA's bus reading (`M<n>_VBUS_SENSE`, 100 nF) is slow. With both channels braking at 60 A and the battery lost, the bus reaches 74.2 V; with 10 nF it would stop at 66.7 V | L21 F | ASSIGNED as a proposal (integration_todo "VBUS_SENSE cap 100n->10n") | Change to 10 nF, after checking what the ADS7038's input needs from its source |
| S2-09 | Wire pads | The motor pads took 2.5 mm² wire, rated 32 A, against 60 A continuous. The battery pads now take 6 mm² (54 A), against the 61.7 to 95 A the board draws | FP1, F H39 | Partly FIXED-MAIN: D42g moves all eight pads to 6 mm² (54 A). The layout still has the old footprints. H39 is OPEN | Size the battery lead for the current the owner allows all day (10 mm² or 16 mm²) and give it a lug or bolt, or hold register 30 under the lead's rating. **FMEA:** FR H39 (line 682; fpga; before full power): a board-total battery limit, `BATT_TOTAL` = 50 A, set as an FPGA build parameter and shared by both channels. It costs about 40 to 80 LUT4, an estimate. Registers 30 and 31 stay as they are |
| S2-10 | Fuse copper | The fuse's copper is below the maker's minimum (Bel asks for 6 oz, 33 mm wide) | FP26 | OPEN (`board/dual/LAYOUT.md` line 86) | Wider or heavier copper at the fuse, in the layout |
| S2-11 | Battery entry | A reversed battery destroys the board, and there is no + / − marking at the battery pads | FP24, OPEN list | OPEN (the marking was added to `layout.py` by 15:04, not yet run: 2.7) | Silkscreen marking. The owner decides on reverse protection (the battery switch and plug are off the board) |
| S2-12 | Programming port | The programming header's ground is the battery's negative, so a programmer joins the computer's ground to the battery. There is no ESD array and no capacitor at its reference pin (both are in Gowin's reference circuit) | FP20, P43 | OWNER: D42j, OPEN list. P43 OPEN | A USB isolator off the board, or programme only with nothing else earthed. Add Gowin's ESD array |
| S2-13 | FPGA start | A motor that is still turning cannot be started again: the zero-current measurement drives all three legs alike, which shorts the turning motor, and the run trips within about 60 µs (63 µs in the README's table) | L21 #3 (C) | ASSIGNED: integration_todo ("run into turning motor") | If the encoder moved during wake-up, skip the measurement and keep the last zeros (the `moved` change in L21 C, around `channel_core.v` line 270; not tried) |
| S2-14 | FPGA sensing | A current amplifier that goes blind reaches 145 A at 60 A before the other comparators act. The three-currents check waits 16 periods (`SENSE_N`, a PLACEHOLDER). A step in the bus voltage ends in an over-current trip, because there is no bus feed-forward | L21 G, L22 (SENSE_LIMIT) | OPEN | Feed forward the bus reading (register 28). Set `SENSE_LIMIT` to 6.4 A (1271 in FPGA units) and keep 16 periods (L22). Set up the VDS monitor (S2-01) |
| S2-15 | Supplies | If a regulator loses its feedback: 34 to 56 V appears on the 12 V rail (U51), or about 12 V on the 5 V rail (U52). A 3.3 V rail that runs high is not detected, so the trips move up and the module's I/O gets 5 V | F H16, F H17, F H18 | OPEN | A supervisor or crowbar with a fuse or PTC on each rail. Add an over-voltage term to the rail-good signal. **FMEA:** FR H16 (line 728; both; before full power) and FR H17 (line 748; circuit; before first power) share one TLV1702 and a TL431B on +12V. Comparator 1 holds U51 off while +12V is above about 14.7 V, and a divider on U51's EN pin adds an under-voltage start at about 18 V. Comparator 2 fires a crowbar MOSFET (DMN3404L) on +5V. No fuse or PTC is proposed: only U51's current limit holds the crowbar. FR H18 (line 771; both; before first motor): a TPS3700 window on +3V3 makes RAIL_OK, an input of S1-16's gate. A regulator's own FET stuck on is accepted (line 818). The new monitors get bring-up rows (line 835) |
| S2-16 | MOSFETs | No gate-source resistor at any MOSFET: an open gate floats, is turned on by the other FET's edges, and causes shoot-through | F H2 | OPEN | 12 resistors, 10 to 100 kΩ, at the FETs' own pins. The value is a design decision with no reference. **FMEA, two values:** FR H2 (line 47; circuit; before first power) gives 10 kΩ at each FET's own pads. It cannot stop the gate lift on each edge, and it does not help a cracked gate lead. FR H4 (line 270) offers 47 kΩ, as an owner option, for the same twelve places. Pick one. Bring-up row 1.8's expected reading follows it (9.4 kΩ or 35.8 kΩ). HC-04 adds a reason to fit them |
| S2-17 | MOSFETs | An open source or drain on one FET drives the phase to −50 V or +105 V by avalanche every period, past SHx's and the INA240's ratings. The VDS monitor cannot see it | F H3 | OPEN | First a small ngspice case with a hand figure. Then a bridge test before start, and a check of phase voltage against command while running. **FMEA:** FR H1/H3/H2 (line 66) and `bridge_test.v` (line 87) find an open FET before a start (see S1-13). FR H3 (line 110; fpga; before full power) checks each phase voltage against its command while running, with the phase filter kept on. That is 200 to 300 LUT4, not built |
| S2-18 | Gate driver | One open joint on SHx or GLx leaves a gate with no path to turn it off. Neighbouring-pin bridges put the bus on low-voltage parts: VIN-VCC (pins 43 and 44), and possibly VGLS-CPL | F H4, F H5 | OPEN | Rate CVCC (C21, C80) at 100 V. First driver wake-up at the lowest allowed bus voltage. Inspect the QFN joints. **FMEA, a different fix:** FR H5 (line 231; circuit; before first power): tie the driver's unused buck input VIN (pin 43) to GND instead of VBUS, so no bus voltage sits next to VCC. CVCC stays at 16 V. The response marks this unverified until it is logged in `datasheet-log.md`. Its second reviewer refuted the VGLS-CPL half. FR H4 (line 270; 47 kΩ option), FR H4/H7 (line 283; bring-up rows and an X-ray of U1/U22), FR H6/H4 (line 257; flex keep-out) |
| S2-19 | Gate driver | An open nFAULT joint, or nFAULT stuck at the rail, hides every driver fault from the FPGA | F H7 | OPEN (needs S2-01) | Read register 0 over SPI every few ms and compare its FAULT bit with the pin. **FMEA:** FR H7/H8 (line 179) reads the fault registers before ENABLE drops. FR H8/H7/H4 (line 192) and FR H4/H7 (line 283) add bring-up rows that show nFAULT going low. All need S2-01 |
| S2-20 | Comparators | Neighbouring comparator pins carry two different phases' trip nodes (U16 and U17, pins 7 and 8) | F H11 | OPEN | Reorder the comparator inputs so pins 7 and 8 carry the same node. No parts change. **FMEA: refuted.** FR H11 (line 380; accept and document; before full power): pins 7 and 8 sit on opposite sides of the package, 4.3 mm apart, so **do not reorder**. The real close pair is U17/U38 pins 8-9, the over-voltage comparator's own two inputs. The response covers it with an FPGA over-voltage stop at 63.5 V, and with 0.1 % parts in the converter's bus divider |
| S2-21 | CAN cable | Nothing limits the cable's 5 V: one shorted part shorts every node. The CAN ESD diode (24 V working) and the chip (58 V) are below the 60.3 V battery, so a CAN wire touching battery+ conducts battery current | F H29, F H30, P28, P29 | OPEN | A fuse or PTC on the board's +5V_F, and REQUIRED_OFF_BOARD wording for the cable source. Either decide CAN wiring is kept apart from battery wiring, or use protection above 60 V. **FMEA:** FR H29 (line 1159; bring-up or service; before first motor) adds no board part. REQUIRED_OFF_BOARD gets "the cable's 5 V is limited to 1.0 A and switches off within about 10 ms" (example: a TPS2553-1 at the host). FR H30 (line 1190; accept and document): the GH connector itself is rated only 50 V, so keep CAN wiring apart from battery wiring |
| S2-22 | Encoder ports | Phase or bus voltage on the encoder supply pin reaches +5V and takes out both channels' logic. On a signal pin it destroys the receiver, whose outputs reach the FPGA with no series resistor | F H31, F H32, OPEN list ("six encoder wires have no protection diode") | OPEN | A protection switch rated for the bus on pin 1. Series resistors and clamps sized for 60 V, or an off-board requirement to keep the cables apart. **FMEA:** FR H31 (line 1222; circuit; before first motor): one MBR1H100SFT3G Schottky in series with each encoder port's 5 V. FR H32 (line 1252; accept and document): contain it off the board. Encoder cables run apart from the phase leads, and hub motors whose sensor wires share the phase harness are not supported. H31 and H32 are one owner decision |
| S2-23 | Thermistor | An encoder signal can fake the motor-temperature reading silently, with a plausible value | F H33 | OPEN | Swap pins 9 and 10, so that the thermistor's only neighbour is ground. **FMEA:** FR H33 (line 1283; both; before full power), the same swap. It adds an I²t winding-heat fold-back in the FPGA, using registers 35 and 36 with placeholder values |
| S2-24 | Module socket | MOD_3V3 (J13 pin 50) is next to +5V (pin 52). One bridge puts 5 V on the module's 3.3 V rail, and no bring-up step looks for it | F H34 | OPEN | Bring-up stage 1 and 2 rows that measure MOD_3V3 against +5V. **FMEA:** FR H34 (line 1316; bring-up; before first power), as proposed: rows 1.15 and 2.15 and a stage 4 step, written through `bringup_check.py`. A contact bent while the module is being fitted is still not caught |
| S2-25 | Trip margin | The hardware trip can act below the FPGA's own current limit. On the lowest-tolerance board, 70 A plus field weakening reaches 78.5 A against a trip at 77.6 A, and that board tripped. At 76 A the margin is 0.2 A at worst, and the edge disturbance alone can trip it | L22 #1, L owner-decision-2, owner-decision-9, owner-decision-10 | ASSIGNED: integration_todo (lesson 22) | Middle trip resistor 18.7 k → 20.5 k (83.5 A nominal; worked by hand only, not simulated), or a default `i_max` of 66 A. HC-01 to HC-03 make the margin smaller still |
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

### 2.8 The FMEA responses, and where they clash (added about 16:00)

**What to take away.** Every FMEA hazard now has a proposed fix, written down in
`board/reviews/fmea-responses-2026-12-10.md`. Each S1 and S2 row above names its fix. The fixes were written one
hazard at a time, and several of them claim the same converter input, register number or status bit. Those
clashes must be settled before any of the fixes is coded. Nothing in this subsection was run.

- **What the file holds:** 51 proposals for the 40 hazards (H0 to H39). Each has its kind, priority, cost, the
  check that would prove it, and its sources. The file says a second agent reviewed each one, but it records only
  16 verdicts (7 not sound as drafted).
- **A later re-check** (`board/reviews/fix-recheck/`, 16:06, read-only) gave each of the 51 a sceptical second
  review. It judges 49 to need changes, H17's crowbar wrong as written, and H21 sound with small corrections.
  Several of its points touch the clashes below: for example, it finds H6's ceramics conflict with H0/H37's on the
  same 20 parts, and puts H0/H37's net cost at +4 parts, not +10. Read a fix's re-check file before using it.
- **By priority:** 18 before first power, 20 before first motor, 11 before full power, 2 later. (Counted from the
  file's "Priority" lines.)
- **By kind:** 12 circuit, 12 FPGA, 12 both, 7 bring-up or service test, 7 accept and document, 1 layout.
- **Where a response replaces the fix written in a row:**
  - S1-03: the driver's own SPI is used, not new pins;
  - S1-18: the BAS16 clamp stays, and is not moved to GND_F;
  - S2-07: no BZX84C5V1;
  - S2-15: no fuse or PTC on the rails;
  - S2-18: VIN goes to GND, rather than a 100 V CVCC;
  - S2-20: refuted, so the pins are not reordered.
- **Converter inputs claimed twice.** Converter 2's spare inputs are each claimed by more than one response:
  - AIN4 by FR H0/H37 (battery current, motor 1's converter only), FR H12/H13 (TRIP_OK read-back) and FR H14 part
    2 / H15 (OV_SENSE read-back);
  - AIN7 by FR H9/H10 (OC_HI_REF read-back and test trip) and FR H14 part 2 (OV_TRIP_REF read-back).
- **Register numbers claimed twice:**
  - registers 33 and 34 by FR H14 part 2 (the two over-voltage readings) and FR H36 (the build identity);
  - register 33 also by plan `w03-speed-bound.md` (the speed bound).
  - FR H33 claims registers 35 and 36.
- **Status bits.** The responses read the main checkout, where status bits 11 to 13 are spare. They claim bit 11
  (H14, H15, H24, H33, H35), bit 12 (H14 part 1, H24) and bit 13 (H24, H38). But the unmerged BR-PROT branch
  already uses bits 11 to 14 (S1-04, S1-08, S1-09, S1-10). The wiring plans add more claims: bit 11 by w01
  (`drv_bad`) and w06 (`fault_sense`), bits 12 and 13 by w02, bit 14 by w03 (5.1, "Two cautions").
- **Proposals that overlap:**
  - two FPGA over-voltage stops built on the same bus reading: H14 part 1 (54.0 V and 56.5 V) and H11 (63.5 V);
  - two start-up proofs of the stop chain: H24/H25 (`stop_check.v`) and H26;
  - two values for one resistor: H20 and H27 (22 kΩ or 24 kΩ);
  - two values for the gate-source resistors: H2 and H4 (10 kΩ or 47 kΩ).
- **FPGA room.** The FPGA responses quote different figures for what is used or left: about 1,300 places left in
  H0/H37, 18,028 used in H26, and 22,503 of 23,040 used in H35. Nobody has fitted all the proposals together. H1's
  bridge test (line 87) says itself that the FPGA items may not all fit.
- **Scratch work it cites:** several responses point to `/tmp/claude-1000/s/375823816851/scratchpad/fmeafix/`.
  The draft `stop_check.v` and the `sums.py` checks for H20 to H25 are there, and a reboot can clear them. The
  response text in the project file states each result, so the scratch files are back-up, not the only record.

### 2.9 Lesson hand figures judged wrong, where it matters (HC-01 to HC-23; added about 16:00)

**What to take away.** An independent review re-worked 478 of the lessons' hand figures and judged the lesson
wrong in 55 places (`board/reviews/hand-calcs-2026-12-10.md`). Thirty of those 55 were judged here to matter: they
change a design choice, an owner decision or a check's real verdict, or they leave text a reader would act on.
They make up the 23 rows below. The most serious: on
a board with its worst parts, neither 70 A at the over-voltage edge nor 76 A held has any room under the hardware
trip (HC-01, HC-02). The 300 mA gate drive that study d06 recommends breaks the counted dead-time rule (HC-05), and
it heats a held-still MOSFET past 125 °C (HC-06).

- **Status of every HC row:** OPEN. A draft correction exists for each in
  `board/reviews/lesson-corrections/NN.md`. NN is the place's number in the review: `00.md`
  is lesson 01, and `54.md` is the last place in lesson 23. The drafts are in git since `4a33dfe`. Each
  proposes changing the lesson's text or script to the corrected figure given in the row. Where a draft and the
  review disagree, the row says so. None is applied. Each lesson must be re-run against its hand figure, one job at
  a time.
- **Columns.** "Review line" is the line in `hand-calcs-2026-12-10.md` where that place's section starts. The class
  (S2 to S4) is this register's own judgement, on the scale in 2.1. The rows are not part of the 104 or the totals
  in 2.1.
- **The other 25 places** were judged not to change a decision: wording, stale figures, or small gaps inside a
  check's tolerance. They are in the review, and each has a draft.

| ID | Class | Lesson: what | Lesson said → corrected figure | Why it matters; rows it touches | Review line; draft |
|---|---|---|---|---|---|
| HC-01 | S2 | 01: room between 70 A and the trip at a 60.3 V bus | "About 0.9 A, ENOUGH". The divider's share was put at "about 1 %" and left out. → With 1 % parts the divider alone moves the trip down by up to 1.59 %. The lowest trip is 77.50 A against a 77.85 A peak: **−0.34 A, NOT ENOUGH** (+0.95 A at 50.4 V). Draft 00 also finds no room. It says the review mixed two frames: the shunt and gain errors also scale register 32 | A printed note; no check flips. New evidence for S2-25 and B2: plain 70 A at the over-voltage edge reaches the trip on a worst-case board. It supports 20.5 kΩ or 66 A. Draft 00: 0.1 % divider parts alone are not enough | 33; `00.md` |
| HC-02 | S2 | 05 part 5: 76 A held, parts at their worst | 0.20 A of room, PASS → −0.02 A (−0.12 A counting the converter's non-linearity): **FAIL**. Draft 06: about 0.16 A short, because the amplifier's zero error was left out. 70 A keeps about 5.9 to 6.0 A | A check that should fail passes. 76 A is not a safe default (S2-25, B2) | 221; `06.md` |
| HC-03 | S2 | 11: deepest dip at the trip input from a short pulse | 8.3 A → about 10.9 A. The lesson's duty sweep stopped at 96 %, so it missed shorter pulses. The current into the bridge that can trip falls from about 71 A to 68.5 A. The "lower FPGA limit" option falls from about 65 A to 62 A while turning. The 24.3 kΩ trip option still clears (87.2 A against 90.5 A) | No check flips; the two disturbance checks already fail. It changes the figures in S2-25 and B2 | 550; `18.md` |
| HC-04 | S2 | 12: plugging the battery in, worst MOSFET on a hot board | How far the threshold falls when hot: 0.55 → 0.61 V, so 1.59 V hot. Current through one leg: 7.1 → about 9.5 A. Worst-case Crss scale: 1.48 → about 1.75. Draft 24: neither is a datasheet bound. What the MOSFET stands at 25 V (SOA): 19 → about 26.6 A, an error on the safe side. With 1.75 at 100 °C, about 25 A flows at the lesson's 1.65 V threshold, and more at 1.59 V. All of these are read from graphs | Little or no margin at plug-in. That supports a pre-charge (S2-05, FR H38) or gate-source resistors (S2-16, FR H2). The difference between hand and simulation is past the row's 30 % tolerance | 662, 697, 728; `22.md`, `23.md`, `24.md` |
| HC-05 | S3 | 08: dead-time rule at the proposed 300 mA turn-off | PASS at 123 ns (Qgs / IDRIVEN, the wrong quantity) → the off-going gate takes 257 to 418 ns. Twice that is 514 to 835 ns, over the FPGA's 417 ns: **FAIL**. At today's 2 A: 63 ns, PASS. Draft 11: right for `dual.py`, but not for the single-channel `run.py` | Study d06 recommends 300/300 mA. Shoot-through would then be prevented only by the driver's own VGS handshake and dead time, which DUAL.md calls unverified (S2-01, S3-21, B4, B5) | 357; `11.md` |
| HC-06 | S3 | 06: 60 A held still, 0.3 A gate drive, 50 °C frame | "One FET takes it all": 110 °C → about 127 °C, over 125 °C. Shared by the pair: 80 → 97 °C. The held-still formula left out switching heat | The two-channel `dual.py` counts it, and passes at today's 1 A / 2 A drive (120 °C). DUAL.md part 5 gives 120 °C at 60 A and 150 °C at 76 A with 0.3 A. It weighs on d06's 300 mA, and on S3-21 | 304, 324; `09.md`, `10.md` |
| HC-07 | S3 | 02: avalanche energy per turn-off at the reset setting (10 nH, 80 A, 60.3 V) | 32 µJ, 0.64 W → about 81 µJ, 1.6 W at 20 kHz. The MOSFET takes more than the energy stored in the inductance | A note. It strengthens S2-01: the reset setting must not be used. Compare the avalanche rating with the larger figure | 84; `02.md` |
| HC-08 | S4 | 02: bump on the gate held off, reset 1000 mA, worst gate resistance | 1.80 V, FAIL, "850 mA largest" → about 1.44 V at 50.4 V and 1.54 V at 60.3 V (draft 01), under the 1.55 V hot limit. A cautious FAIL can still be defended, since Cgd near 0 V is larger | The "850 mA" limit used in the IDRIVE choice (B4) is not what the model gives | 57; `01.md` |
| HC-09 | S2 | 15: current through the MOSFET diodes after a stop at speed | Starts at about 15,040 rpm; 6.9 A at 15,600 rpm → starts at about 14,000 rpm (50.5 V bus); about 14.2 A peak at 15,600 rpm (simulated 12.5 A). The check allows three times the hand figure | An input to S2-02's speed ceiling (studies d01, w03): the pumping starts about 7 % lower in speed than the lesson says | 900; `30.md` |
| HC-10 | S3 | 15: what braking sends back to the battery | "Up to 26 A" → one channel braking at 60 A from top speed sends about 35 to 43 A (draft 29: 39 to 43 A). Both channels together send about 83 A. The 60.3 V trip is reached at about 0.13 to 0.15 Ω of battery and lead | The battery requirement needs a braking limit (S1-11, A1, A2). S4-14 already lists the "26 A" text | 870; `29.md` |
| HC-11 | S3 | 04: battery-and-lead resistance at which the worst braking reaches the trip (both channels 76 A from 12,900 rpm) | 0.107 Ω → 0.082 Ω if every board must be safe (lowest trip 58.2 V); 0.111 Ω at the nominal 60.6 V | The same battery requirement as HC-10 | 198; `05.md` |
| HC-12 | S3 | 10: the 3.3 V rail is 3.318 V | Trip ±80.16 A, and one count is 81.01 mA, not 80.57 mA (0.55 %). With the regulator's ±2 % feedback tolerance, the trip spans about 78.6 to 81.8 A | An FPGA scale fixed at 80.57 mA carries a 0.55 % gain error (S3-29). Draft 00 adds that the trip in true amperes moves with the rail | 504; `16.md` |
| HC-13 | S3 | 17: 3.3 V regulator ripple at light load | About 11 to 12 mV → about 27 to 36 mV. Draft 34: about 31 mV, up to 41 mV. The review: up to 50 mV once the capacitors lose capacitance under DC voltage | This rail is the converters' reference, so about 0.8 % goes into the current-reading error budget (S3-29) | 1023; `34.md` |
| HC-14 | S4 | 10 and 11: what the trip comparators see | "Trip 16 µs slower in the slow setting"; "80.5 A"; "the same filtered signal" → since D41f the comparators have their own 1 kΩ / 1 nF. The delay is the same in both settings (about 0.7 µs), and the trip is at about 79.7 A | Stale text that would mislead the choice of filter setting (S3-02) | 526, 607; `17.md`, `20.md` |
| HC-15 | S3 | 19: open-collector encoder speed limit (2 m, 200 pF, 2.2 kΩ) | 648 kHz → about 415 kHz. The D5065 with a 2048-line encoder (464 kHz) is out; the 6374 (292 kHz) is in | Choosing an encoder (C1, C2; d07 says revisit once one is chosen) | 1307; `44.md` |
| HC-16 | S3 | 19: dead short at the encoder connector, 0.27 Ω resistor | About 14 A, 53 W, 0.1 mJ → about 17 to 18 A and 74 to 86 W at the start, and 0.12 to 0.19 mJ over 2 µs. The review and draft 47 differ inside these ranges | The resistor's pulse rating is still unverified. The figure changes in the 0.27 or 0.22 Ω choice (S3-27, D42s) | 1396; `47.md` |
| HC-17 | S4 | 19: README headline and idle levels | "20 PASS, 2 FAIL, exit 1" → with the 2.2 kΩ pull-up, all four idle cases read HIGH. The script already uses 2.2 kΩ; the README is stale | The README is what a reader trusts | 1272; `43.md` |
| HC-18 | S3 | 23: sink-to-air needed for 30 A in both channels all day | 2.18 °C/W, which is only an upper bound → about 2.0 (1.75 to 2.1). In the 2.0 °C/W column, 32 A at 40 °C becomes about 28 to 30 A | Layout requirement e, and B3. Study d09 aims for 1.0 °C/W, well inside either figure | 1460; `50.md` |
| HC-19 | S3 | 23: shunt rating above a 70 °C terminal | OPEN item 6 → the rating falls as 6 W × (170 − T)/100. At 60 to 70 A while turning, the shunts are inside it wherever the MOSFETs and drivers are inside theirs. Held still at 70 A, the terminal limit is 129 °C (88 °C under the half-rating rule) | Mostly closes the shunt half of S3-22. Here the lesson was on the safe side | 1476; `51.md` |
| HC-20 | S3 | 23: bus capacitor ripple, motor held still at 70 A | "No ripple to speak of" → about 3.4 A in each of the six capacitors, over their 2.98 A all-day rating (5.8 A when turning) | Adds to S3-01 and B1: held still is also over the rating | 1507; `52.md` |
| HC-21 | S4 | 16: servo motor loop gains, and how many times they are halved | The hand figure borrows the board's own count (two halvings, 250 Hz). The rule applied to the model gives three (125 Hz). A 900 µH motor sits on the edge between the two | The same finding as S4-01's claims item 25 | 975; `32.md` |
| HC-22 | S4 | 18: CAN margins at 2 Mbit/s | Sending: 47 → about 19 ns. Receiving: 45 → 129 ns. The planted "DSP 15 → FAIL" would really pass | A planted case that does not fail. Sending is the tight side, which matters only if fast sending is switched on | 1083, 1109; `36.md`, `37.md` |
| HC-23 | S4 | 14 and 15: tolerances and gap explanations | Time from a stopped clock to the trip: 30.6 → about 34 µs, inside a ±14.3 µs tolerance loose enough to pass much worse. Watchdog: "up to one period" → two. Clamped-rotor heat: the stated cause of the 2.6 % gap is wrong; it is mostly the capacitors' ESR | Tolerances that hide errors, and the rule "explain any remaining gap" (S4-01, S4-02) | 809, 843, 920; `27.md`, `28.md`, `31.md` |

### 2.10 Which study answers which row (added about 16:00)

**What to take away.** Most owner decisions behind the open rows now have a study with a recommendation. The
studies are in `board/studies/`, and the parts-stock notes are in `board/reviews/bringup-dryrun/` (both
committed after 15:50; they were first written in the scratch folder). Each study's recommendation is given once,
in one line, in 1.4; this table does not repeat it. It says only which rows each study answers, and what bears on
it from this section. Each is Claude's proposal. The owner decides. Nothing was run for them.

| Rows | Study | For these rows |
|---|---|---|
| S1-01, S1-02 | `w02-sysok-latch.md` | The `sys_ok` input with a pull-down (S1-02) and the latch (S1-01). Its status bits clash (2.8) |
| S1-01, S1-18 | `d10-can-loss-estop.md` | The same latch, plus the AND gate into the trip gates that S1-01 lists as optional |
| S1-10 | `w06-detect.md` | Covers the slow drift and a lost encoder above about 470 rpm; not a rotor held still. Its limits fit the D5065 only |
| S1-05, S2-13 | `w05-restart-fixes.md` | Carries the FPGA half of FR H13 (S1-05) and the turning-motor start (S2-13) |
| S1-11, S2-10 | `d02-fuse.md` | Removing the on-board fuse would also remove S2-10. It clashes with FR H0/H37's reading across F1 (4.A, A2) |
| S1-14, S2-01, S2-19 | `d06-gate-drive.md` | HC-05 and HC-06 bear on its 300 mA. It differs from d05 on register 32 (S2-25) |
| S1-14, S2-01, S2-19 | `w01-drv-cfg.md` | The wiring for S2-01. It does not close S1-01 |
| S2-02 | `d01-brake.md` | HC-09 bears on it |
| S2-02 | `w03-speed-bound.md` | Register 33 is contested (2.8) |
| S2-05 | `d03-precharge.md` | Its 4.7 to 10 Ω sits inside both wordings on file, d03's 1 to 15 Ω and FR H38's 1 to 10 Ω (4.A, A3). HC-04 supports it |
| S2-09, S2-12, S4-17 | `d11-bulkcap-esd-misc.md` | The 54 A held-still lead (S2-09), the programming isolator and ESD array (S2-12), the bulk capacitor part (S4-17) |
| S2-14, S3-15, S3-16, S3-29 | `w07-timing-misc.md` | SENSE_LIMIT (S2-14), the slow-filter delay (S3-15), the shortest pulse and counter width (S3-16), the CAL bit (S3-29) |
| S2-25 | `d05-trip-vs-limit.md` | HC-01 to HC-03 bear on it. d06 says 60 A or less, so the two differ (4.B, B2) |
| S3-01 | `d04-held-current.md` | HC-20 bears on it. w04 folds to 30 A each, not d04's 33 A |
| S3-01, S3-21 | `w04-foldback-temp.md` | 810 to 1,200 places: probably does not fit as it stands |
| S3-21, S3-22 | `d09-thermal.md` | HC-18 and HC-19 bear on it |
| S3-27 | `d07-encoder5v.md` | HC-15 and HC-16 bear on it |
| S3-30 | `d08-module.md` | The module's supply |
| S3-30, S4-17 | `board/reviews/bringup-dryrun/stock-*.md` | Read on 2026-12-10; summarised in 1.4 and 4.E. EEHZS1K101UP is listed by no seller, which bears on S4-17 |
| 2.7 (no fabrication spec) | `d12-fab-spec.md` | Answers the ship-readiness gap "no fabrication spec" |
| Every FIXED-BR row | `w08-merge-order.md` | The order to bring the branches in, and the re-runs that would turn FIXED-BR into checked (3.8, 5.1) |

### 2.11 What this register does not cover

- **No fix was checked here.** Every FIXED-BR row is unverified. All three branches were stopped by the crash
  before their tests were run again, and their own commit messages say so. Every FIXED-MAIN row rests on the
  decisions entry or file named. `dual/check.py`, `bom.py` and the lessons were not run for this register.
- **The FMEA's own tables by block** (`board/reviews/fmea-2026-12-10.md` lines 1936 to 2482) list failure modes
  judged safe. They are not repeated here. Only the 40 confirmed hazards are.
- **The FMEA responses** (`board/reviews/fmea-responses-2026-12-10.md`) are linked from the rows and summarised
  in 2.8, but no row's status was changed for them, because none is applied. Their later re-check
  (`board/reviews/fix-recheck/`) was not folded into the rows either.
- **The hand-figure rows (2.9) were not re-derived here.** Each one rests on the review and its draft correction.
  Where those two disagree, both figures are given. The 25 places left out were judged against the review's own
  "Does it matter" line.
- **The newcomer's guide** (`board/GUIDE.md`) was not checked against this register.
- **The severity classes are this register's own** (S1 to S5). Each review's own label is in that review.
  Grouping sometimes put a reviewer's "minor" next to a "medium". Where faults were merged, the row takes the
  most severe of them.
- **"FIXED-MAIN" meant uncommitted** when the register was written. Commit `f89fa19` has since saved those
  fixes, as a state it calls not verified.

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

**Since then, w08 tried them** (`board/studies/w08-merge-order.md`, written after this section, with
`git merge-tree` in a throw-away clone; nothing compiled or run). It confirms the forecast below: the only text
conflicts are seven hunks in `sim.cpp` and one each in `dual_top.v` and `channel_core.v`. It also finds eight merges
that go in cleanly but come out wrong, which a line-range comparison cannot see (its section 5; 5.1 here).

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
   existed untracked in the main folder at 15:15. The main folder's copies of those two match the baseline's, so
   the WIP changes will apply cleanly. Add `.claude/` to `.gitignore` (a configuration change: ask the owner) so the
   worktrees are never committed by mistake.
   **Since then:** `f89fa19` (15:30) committed all of it in one piece, not in 3.10's groups, so this step is done
   apart from the sanity check of the diffs and the `.gitignore` question.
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

`board/HANDOVER.md` (this document) was a further untracked file. All of the above, this document included, went
into `f89fa19` at 15:30 (5.0).

### 3.11 What this section does not cover

- No merge was tried for this section, so the conflict list in 3.7 is a forecast from line ranges. The later
  trial in w08 (3.7) agrees with it on the text conflicts and adds eight clean-but-wrong merges.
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

**The studies (added about 16:05).** Most decisions below now have a study written for the owner, and some
have an FPGA wiring plan. Each decision has a **Study** line: the file, and its recommendation in one line.
Where newer material bears on a decision, a **Since then** line names it: the FMEA responses, the hand-figure
rows HC-01 to HC-23 (2.9), or the bring-up dry run and parts-stock notes. Things to keep in mind:
- **The studies are in the project**, in `board/studies/` (commit `ecd08a1`), with identical copies in the
  scratch folder. When these lines were first written they were only in scratch, which is why each
  recommendation is written out here.
- **A recommendation is Claude's proposal.** The owner decides. Nothing was run for any study except small
  arithmetic, and none is applied.
- **All twelve studies (d01 to d12) and all eight plans (w01 to w08) now end with a "Reviewed" section** from a
  second reader. w04 and w08 had none when 1.4 was written, and w06 did not exist yet; all three have one now
  (seen about 16:00). The one-line summaries here follow the reviewed text.
- **Where two studies disagree,** both are given (for example d05 and d06 on register 32, under B2).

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
- **`studies/`** is short for `board/studies/`. **d01 to d12** there
  are owner-decision studies. **w01 to w08** are FPGA wiring plans: each is a proposed change with tests that have
  known answers. None is applied.
- **`dryrun/`** is short for `board/reviews/bringup-dryrun/`: the bring-up dry run
  (`stage1.md` to `stage8.md`) and the parts-stock notes (`stock-*.md`).
- **"FR H*n*, line *m*"** is the FMEA response to hazard H*n*, at line *m* of
  `board/reviews/fmea-responses-2026-12-10.md` (in the project). Each gives a priority, such as "before first power".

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
- **Study** (`studies/d01-brake.md`). Option 1: "keep the FPGA speed limit at 15,660 rpm for the D5065. Make it
  a check before fabrication. Leave the chopper off." The bus then stays under 56.6 V. Choose the limit **and** a
  chopper only if more than about 35 A of field weakening, or hard braking on a bench supply, is wanted.
- **Wiring plan** (`studies/w03-speed-bound.md`). Compare the FPGA's feed-forward back-EMF figure with a new
  register 33. Above it, allow no torque that would speed the motor up. About 170 to 190 places. **Its default is
  itself an owner choice** (w03, "The register's default: an owner decision"):
  - 31,676: 58 V whatever bus `kff` was found on. It also binds without field weakening, at about 13,154 rpm on
    50.4 V.
  - 37,709: 58 V on a full 50.4 V battery. It allows 69 V if `kff` was found on a 60 V bus.
  - 0: no driving torque until the host sets it.
  - Register 33 is also claimed by FR H14 part 2 and FR H36 (2.8).
- **Since then.** HC-09 (2.9): the diode current starts at about 14,000 rpm (a 50.5 V bus). That is about 7 %
  lower than lesson 15 says, and it is an input to the ceiling.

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
- **Study** (`studies/d02-fuse.md`). "One fuse, a JJN-100 (Class T) at the battery's + terminal, and no fuse on
  the board." That also removes the fuse-copper problem.
  - First read the JJN-100's clearing I²t. It must be well under about 61,600 A²s.
  - Use a JJN-50 if the battery limit stays at 54 A or less. It needs a clip-type fuse block.
  - If the owner keeps the 0ACH as a backup, the JJN's I²t must also be under the 0ACH's, and the copper still
    needs a fix.
- **Study for the lead** (`studies/d11-bulkcap-esd-misc.md`, section 4). Keep the 6 mm² pads and name
  silicone-insulated 6 mm² wire (for example Stäubli SILI-S 6,0). The held-still limit is 54 A, so the FPGA needs
  a fold-back or a time limit.
- **FMEA response** (FR H39, line 682, before full power). A board-total battery limit of 50 A, fixed when the
  FPGA is built (`BATT_TOTAL`) and shared by both channels. A 10 or 16 mm² lead later is the owner's choice.
- **Since then.**
  - HC-10, HC-11 (2.9): one channel braking at 60 A from top speed sends about 35 to 43 A back to the battery,
    about 83 A for both. On a worst-case board the trip is reached at 0.082 Ω of battery and lead. So the battery
    requirement needs a braking limit too.
  - `dryrun/stock-power.md`: the Bel 0ACH-K100-TE was seen only at DigiKey (988).
  - **A clash:** FR H0/H37 (line 26) reads battery current across the on-board fuse F1. d02 removes F1. If d02 is
    chosen, that reading (A8 a) needs a shunt of its own.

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
- **Study** (`studies/d03-precharge.md`). Option 1 plus option 2: "a 4.7 to 10 Ω pulse-rated resistor through a
  pre-charge button around the isolator, with the plug mated only while the isolator is open", and the UVLO
  divider as a safety net.
  - Not the anti-spark plug alone: its resistor and current rating are unverified.
  - Option 3 (active pre-charge on the board) is the better engineering. But it reopens cut 4 and needs a 95 A
    switch.
- **Two wordings on file.** d03 uses the FMEA's corrected H38 wording: 1 to 15 Ω, at least 5 RC. The FMEA
  response (FR H38, line 619, before full power) says 1 to 10 Ω, held at least 0.1 s, at every contact that can
  close the battery path. The owner picks one.
- **Since then.** HC-04 (2.9): on a hot board with the worst MOSFET there is little or no margin at plug-in. That
  supports a pre-charge.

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
- **Study.** None of its own. Two studies touch it:
  - `studies/d03-precharge.md`, option 3, is the only one that brings back a battery switch and reverse
    protection on the board. It is not recommended for now (A3).
  - `studies/d02-fuse.md`: the fuse at the battery's terminals also protects the lead when the battery is
    reversed.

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
- **Study** (`studies/d10-can-loss-estop.md`). "1C + 2B + 3B". For this question that means: latch to OFF in the
  FPGA after any stop, with no restart by itself (option a), and one AND gate per channel taking SYS_OK into the
  trip gates.
- **Wiring plan** (`studies/w02-sysok-latch.md`). A `sys_ok` input with a pull-down, and a per-channel latch that
  only "clear faults" resets. About 15 places, in one commit with `sim.cpp`, the pin file and three test benches.
  The pull-down is 10 to 47 kΩ (d10's review, from FR H22, line 903).
- **Since then.**
  - Two proposals to prove the stop at power-up overlap (2.8): FR H24/H25 (`stop_check.v`, lines 964 and 991) and
    FR H26 (line 1038). The owner picks one.
  - `studies/w05-restart-fixes.md`: TRIP goes straight to OFF (FR H13, line 431). It also records that a channel
    still starts again by itself when the driver's nFAULT clears with "run" still asked, and leaves that to the
    owner (w05 section 5.4).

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
- **Study** (`studies/d10-can-loss-estop.md`, option 1C). "Coast at once on a pulled cable; the FPGA brakes only
  for a silent host." That keeps today's hardware cut. Reword `decisions.md` 36 b to say what the board does.
  The one case where coasting harms the board is a cut above about 16,650 rpm with the battery's lead open. A1's
  speed ceiling closes it.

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
- **Study.** No d-study. The FMEA response (FR H1, line 132, accept and document, before first motor) proposes:
  - accept it, and write it down with lesson 15's motor figures (251 A peak in the shorted phase at 10,000 rpm);
  - refuse to start a bridge that has a shorted MOSFET;
  - report "FET short" over CAN once `drv8353_cfg.v` is wired in;
  - require the machine to stand an unasked brake from top speed, or to fit phase disconnects off the board;
  - not fit phase disconnects on the board: they would be 12 more MOSFETs of this size, with their gate drive.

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
- **Study.** No d-study. The FMEA responses propose (all before first power):
  - for (c): open-mode, flexible-termination ceramics for all 20 bus ceramics (FR H0/H37, line 7). FR H6 (line 244)
    names KEMET C1210J155K1RAC, 1.5 µF, in place of the 2.2 µF 1210s;
  - for (a): a battery-current reading across the fuse F1, with one more INA240A1 (FR H0/H37, line 26);
  - for (d): a flex keep-out rule, 5 mm from holes, edges and wire pads (FR H6/H4, line 257);
  - for (e): a bring-up check (FR H0/H37, line 155).
- **Clashes.** The reading in (a) needs converter 2's AIN4, which three responses claim (2.8;
  `studies/w04-foldback-temp.md` section 10, W6). It also needs F1, which `studies/d02-fuse.md` removes (A2).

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
- **Study** (`studies/d04-held-current.md`). Option 1: "fold-back in the FPGA, at a summed 66 A (33 A each), with
  a budget that allows row O's 60 A in both for 2 s. Do not add capacitors now." The quarter-period shift is a
  later follow-up, not a replacement.
- **Wiring plan** (`studies/w04-foldback-temp.md`). A shared current budget that folds both channels to 30 A,
  plus a thermistor reading (B3). Its review puts it at 810 to 1,200 places (750 to 1,150 before), over `fit.py`'s
  line, so it probably does not fit as it stands. Its section 10 lists six owner choices:
  - W1, the fold level: 66 A summed folding to 30 A each, or 70 A summed;
  - W2, the burst length: 2.0 s at 60 A in both. No reference;
  - W3, the MOSFET thermistor line (B3);
  - W4, room in the FPGA: trim, or share one CAN block between the channels first;
  - W5, one register map for this plan, `drv8353_cfg` and the FMEA responses;
  - W6, who gets converter 2's AIN4 (2.8).
- **Since then.**
  - HC-20 (2.9): held still at 70 A is also over the capacitors' rating, about 3.4 A each against 2.98 A.
  - If E2 falls back to the 82 µF part, the held limit falls to about 33 to 34 A (d11's review).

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
- **Study** (`studies/d05-trip-vs-limit.md`). Option (b): "register 32's reset value becomes 66 A (or 67 A at
  most)". Write the inductance rule beside register 32. Leave the trip divider as drawn until the turn-off spike is
  measured. Then reconsider 20.5 kΩ if 70 A is wanted back.
- **The studies disagree.** `studies/d06-gate-drive.md` says 60 A or less, and 54 A to match the wire (B4).
- **Since then** (2.9):
  - HC-01, HC-02: on a worst-case board, 70 A at the over-voltage edge (−0.34 A) and 76 A held (−0.02 A) have no
    room under the trip. 0.1 % divider parts alone are not enough (draft `00.md`).
  - HC-03: the deepest dip is about 10.9 A, not 8.3 A. The "lower FPGA limit" option falls from about 65 A to
    62 A while turning. The 24.3 kΩ option still clears.
  - HC-12: with the 3.3 V regulator's tolerance, the trip spans about 78.6 to 81.8 A.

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
- **Study** (`studies/d09-thermal.md`). Keep the frame (row AE) as the robot's answer, but:
  - aim for 1.0 °C/W from sink to air at 40 °C air;
  - name an insulating pad rated well over 100 V, and add it to `REQUIRED_OFF_BOARD`;
  - use a board-sized 5 mm aluminium plate as the board's own sink;
  - before any bare-board test above about 14 A on each channel with both running (8 A at the 0.3 A gate
    drive), the FPGA must read both thermistors and fold back register 32.
- **Wiring plan** (`studies/w04-foldback-temp.md`, W3). Register 32 falls in a straight line from 70 A at 80 °C
  to a stop at 100 °C on the board, with a 10 A floor. Its review notes that the floor does not ensure a 10 A
  brake above base speed.
- **Since then.**
  - HC-18 (2.9): sink to air for 30 A in both all day is about 2.0 °C/W (1.75 to 2.1), not 2.18. d09's 1.0 °C/W
    is well inside it.
  - HC-19: the shunt's rating falls as 6 W × (170 − T)/100. While turning at 60 to 70 A the shunts are inside it.
    Held still at 70 A the terminal limit is 129 °C (88 °C under the half-rating rule). This mostly closes the
    shunt question.
  - FR H33 part 2 (line 1283, before full power): a winding-heat (I²t) fold-back that does not need the
    thermistor, on registers 35 and 36. Its values are placeholders until the motor's rating is read.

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
- **Study** (`studies/d06-gate-drive.md`). "Wire in `drv8353_cfg.v` now with IDRIVE 300 / 300 mA", and lower
  register 32's power-up value to 60 A or less (54 A to match the wire) at the same time. Go to 600 mA turn-off
  only once the loop inductance is known to be about 5 nH or less. Do not keep the reset values.
- **Wiring plan** (`studies/w01-drv-cfg.md`). About 35 lines and about 126 places, with about a dozen files in one
  commit. It does not close the `sys_ok` hole (A5).
- **Since then, against the 300 mA** (2.9):
  - HC-05: at 300 mA turn-off the gate takes 257 to 418 ns to empty. Twice that is over the FPGA's 417 ns dead
    time, so the lesson's PASS is a FAIL. Shoot-through is then stopped only by the driver's own handshake, which
    is unverified.
  - HC-06: 60 A held still at 0.3 A heats one MOSFET to about 127 °C, over 125 °C.
  - HC-07: at the reset setting each turn-off puts about 81 µJ (1.6 W) into avalanche, more than the lesson said.
  - HC-08: the "850 mA largest" limit is not what the model gives.
  - d09 adds that a middle setting avoids its 3 to 4 s held-still case.
  - `dryrun/stage8.md` (G25): whether to count on the MOSFET's avalanche rating (502 mJ, one pulse) is the
    owner's call. The project's rule treats 100 V as a hard line.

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
- **Study** (`studies/d06-gate-drive.md`). "VDS_LVL = 0.6 V" and "CBC = 0", paired with the FPGA's fault latch.
  Dead time is left to this decision: W5 = 0x329 (400 ns) or 0x129 (100 ns). Record the choice as a new
  `decisions.md` entry that replaces 36 d.
- **Since then.** HC-05 (B4) bears on the dead time. `studies/w07-timing-misc.md` item C sizes the FPGA's
  dead-time counter. It needs no owner choice.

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
- **Study** (`studies/d07-encoder5v.md`). "Choose F: limit 100 kΩ, 0.1 % feedback resistors, keep 0.27 Ω."
  Start the 4.75 V check from the regulator's lowest output, which makes it stricter. The least current limit is
  then 234 mA. Revisit once an encoder is chosen. If the owner would rather wait, keep things as they are and write
  the encoder's current ceiling (about 135 mA) into `features.md`.
- **Since then.** HC-16 (2.9): a dead short at the connector draws about 17 to 18 A and 74 to 86 W at the start.
  The 0.27 Ω resistor's pulse rating is still unverified.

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
- **Studies and responses since then.**
  - `studies/d07-encoder5v.md` records the pull-ups as already changed from 4.7 kΩ to 2.2 kΩ (decision 42 q).
  - HC-15 (2.9): an open-collector encoder on 2 m of cable manages about 415 kHz, not 648 kHz. A 2048-line
    encoder on the D5065 (464 kHz) is then out.
  - The thermistor pin swap: FR H33 part 1 (line 1283, before full power) proposes the same swap. It is free only
    before layout.
  - Protection on the encoder wires: FR H31 (line 1222, before first motor) adds a reverse-blocking Schottky in
    each port's 5 V. FR H32 (line 1252) accepts phase voltage on a signal pin for this board, with a cabling rule
    off the board. It asks for one owner decision covering both.
  - A check that the position sensor is still right: `studies/w06-detect.md` compares the voltage the FPGA applies
    with what the motor should need, in volts. It recommends the d half only, about 200 places a channel. Its
    limits fit the D5065 only, and must become per-motor settings. Whether to add it is the owner's call.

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
- **Study** (`studies/d11-bulkcap-esd-misc.md`, section 2). Keep the ESD2CAN24 on the CAN pair. Write down its
  24 V steady limit and a rule that the CAN harness never meets battery wires. Add a second ESD2CAN24 on the stop
  wire (pin 5), and a TPD4E1U06 at the programming header. Cost: two new parts and one capacitor.
- **FMEA responses.**
  - FR H30 (line 1190, accept and document): accept on the board. The GH connector is itself rated only 50 V.
  - FR H29 (line 1159, before first motor): limit the cable's 5 V at its source, as a `REQUIRED_OFF_BOARD` entry.
  - FR H28 (line 1124, before first power): change the GH connectors' pin order, so that CANL no longer sits
    beside the stop wire. A new circuit choice.

#### C4. Programming: the ground and the loader

- **Header ground** (`decisions.md` 42 j). The programming header's ground is the battery's negative. A
  programmer on an earthed computer joins the two. Options:
  - a USB isolator, off the board;
  - or programme only with the charger unplugged and nothing else earthed.
  - Sipeed's base board does not help: it shares the same ground.
- **Which loader and programmer** (`BRINGUP.md`, stage 4; `fpga/dual/README.md` section 4). It must be
  open source, and the project rule says ask before installing it.
  - That rule applies to tools from outside Arch's own archive. The dry run (`dryrun/stage4.md`) found
    `openfpgaloader` 1.2.0 (Apache-2.0) in Arch's `extra` archive. `pacman -Si openfpgaloader` confirmed it at
    about 16:00. CLAUDE.md lets it be installed without asking; the blocked table in `BRINGUP.md` asks the owner,
    which is stricter.
  - Whether it supports the GW5A-25, and with which cable, was not checked.
- **Blocks.** BRINGUP stage 4 and everything after it.
- **Study** (`studies/d11-bulkcap-esd-misc.md`, section 3). Program through a USB isolator off the board. The
  fallback rule: the charger unplugged and nothing else earthed. Choose the isolator together with the programmer
  and the loader.
- **Since then.** `dryrun/stage4.md`: if the CAN adapter for row 4.7 sits on the same computer and is not
  isolated, the board's isolator is bridged through the computer.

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
| D10 | A resistor from each MOSFET's gate to its source (12 per board) | 10 kΩ (FR H2, line 47, before first power) or 47 kΩ as an owner option (FR H4, line 270). Twelve 0603 parts either way. Bring-up row 1.8's expected reading changes with the value | 2.8 |
| D11 | A second pull-down on the stop line, RUN_F to GND_F at the inverter | 22 kΩ (FR H20, line 858) or 24 kΩ (FR H27, line 1084). One 0603 part. H27 prefers 24 kΩ for a little more margin when the wire says "run" (3.12 V against 3.04 V with 22 kΩ, both over the 3.01 V needed at 4.5 V). Both say 47 kΩ fails | 2.8 |

**Studies for 4.D.** No study covers D1 to D11.
- For D9, the dry run (`dryrun/stage1.md`, `stage2.md`, `stage6.md`) adds detail. All 429 parts sit on the top
  side, and none is a test point. Several stage 2 rows name a net, not a part, so a newcomer cannot find the probe
  point.
- It also raises one more layout choice (`dryrun/stage2.md`, section 4): print the hidden reference labels (R35,
  R45/R46, R94/R95, C112, R151) on the board, or accept an assembly drawing as part of the bring-up kit.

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
- **Study** (`studies/d08-module.md`). "Now: option A": the owner reads Sipeed's own shop and, if it still sells
  the module, buys spares (five is a reasonable start). Keep the socket for the first board.
  - For boards others build, plan the same GW5A-25 chip on the board itself ("chip-down"). Choose its package
    once two facts are known: can the chip be bought, and can the board maker do a 0.5 mm ball grid.
  - Do not change module or FPGA family for supply alone. Whether the logic still fits (4.G) is a separate
    decision, but take the two together.
- **Since then.** `dryrun/stock-tang25k.md`: every reseller read on 2026-12-10 had dropped the module. Sipeed's
  own shop could not be read, and no other Sipeed module with the same socket was found. The socket is easy to
  get.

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
- **Study** (`studies/d11-bulkcap-esd-misc.md`, section 1). "A, with B named as the drop-in fallback": keep
  EEHZS1K101UP and get a real quote. The fallback is Panasonic's 82 µF EEHZS1K820P on the same pads. Its review
  found the fallback's rating is 2.80 A a can, so the held limit falls to about 33 to 34 A (B1).
- **Since then** (`dryrun/stock-bulkcap.md`), and it differs from d11 on the fallback:
  - no seller lists EEHZS1K101UP, and none lists EEHZS1K820P either;
  - TDK's B40910A0117M000 (80 V, 110 µF) fits the same pads, with 1,450 seen at DigiKey UK;
  - but it stands less over-voltage (92 V against 100 V), and its ripple rating at 40 kHz was not read. Lessons
    04, 09 and 12 would need redoing for it.

#### E3. Other single-source parts with no stock seen

DRV8353RSRGZR, ADS7038IRTER, CSS2H-2512R-L500F, LM5164DDAR and 0ACH-K100-TE showed 0 at LCSC on
2026-11-29 (11 days old). Other sellers were mostly not read. DF40C-60DS-0.4V(51) may be "not recommended
for new designs" (unconfirmed). The owner decides whether to record second sources before ordering
(owner-decision-15; `BOM.md`). Cheaper choices are listed, none made, in `BOM.md`, "Cheaper choices for the
owner to decide".

**Since then: the stock checks of 2026-12-10** (`dryrun/stock-*.md`; read without signing in, and several sellers'
pages could not be read):
- **Gate driver** (`stock-drv8353.md`): DRV8353RSRGZR is still made, but no seller read had stock. The nearest
  swap is DRV8350RSRGZR, on the same footprint. Small changes come with it. Its VREF pin (26) must be left open
  or tied to ground, which removes one capacitor per channel. `drv8353_cfg.v` must stop writing its register 6,
  which is reserved on that part. The pin log and the datasheet log need entries for it.
- **Analog chips** (`stock-analog.md`): all seven TI chips are still made. ADS7038IRTER and LM5164DDAR are short
  at the easy sellers, with 1 to 3 weeks' extra wait. The ADS7038 now costs $21.96 more per board than `BOM.md`
  says. ADS7038HIRTER is a drop-in with the same pins.
- **Power parts** (`stock-power.md`):
  - the SMBJ58A line in the parts list is priced from the wrong LCSC part, a 78L12 regulator. Vishay
    SMBJ58A-E3/52 had 9,936 at DigiKey;
  - the 0ACH-K100-TE fuse was seen only at DigiKey (988), and CSS2H-2512R-L500F only at DigiKey (1,319);
  - the "not recommended for new designs" note on Hirose's page belongs to the plug DF40C-60DP-0.4V(61), not to
    the (51) socket. The socket is active.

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

#### F3. The fabrication spec (new; no question was written for it before)

- **Question.** What does the board maker get told: copper weight, finish, how holes under pads are treated,
  stencil, fiducials (the marks a placing machine lines up on)? Nothing is written today (2.7).
- **Study** (`studies/d12-fab-spec.md`). 2 oz outer and 1 oz inner copper, written into the order and the board
  file. JLCPCB as the reference maker for 2 oz. ENIG finish. Filled and capped vias in every pad. One laser-cut
  0.12 mm stencil. Three fiducials. Before ordering, ask the maker two questions about vias: does its 2 oz ring
  rule apply to 0.6/0.3 mm vias, and is its fill range the hole or the copper?
- **Costs and gaps.** The "two makers" in feature F is not met at 2 oz until a second maker's page is read. No
  price or lead time was read. If 25 µm hole plating cannot be ordered, lesson 06 must be rerun at 18 µm first.
- **Blocks.** Stage 5 of section 5 (the maker's files), and ordering.

---

### 4.G Choices the FPGA wiring plans add (new)

**What to take away.** The wiring plans in `studies/` turn several FPGA items into code. On the way, they
found choices only the owner can make. The ones tied to a decision above are listed there: w03's register 33
default (A1), w04's W1 to W6 (B1, B3), w02 (A5), w01 (B4). These are the rest.

- **Restarting into a turning motor** (`studies/w05-restart-fixes.md`, sections 5.2 to 5.4).
  - Either tell the host to set `kff` before starting into a turning motor, or refuse "run" when the motor is
    moving and `kff` is 0 (about 5 places).
  - Accept the zero-current figures the board starts with after a reset, or refuse "run" into a turning motor
    until one zero measurement has been made (one flip-flop).
  - Whether a channel restarts by itself when the driver's nFAULT clears (A5).
  - w05 says lesson 21 must also settle a restart above base speed.
- **Two small FPGA items** (`studies/w07-timing-misc.md`): the shortest pulse to allow (item B), which the
  DRV8353 datasheet does not give, and the converter's calibration (item D). The ADS7038 datasheet gives no
  calibration time, so the plan polls the CAL bit. Items A, C, E and F need no choice.
- **A check on the position sensor** (`studies/w06-detect.md`; C2): whether to add it. Its limits must be set
  per motor.
- **Room in the FPGA.** The plans together ask for more logic than is left: w04 alone is 810 to 1,200 places, and
  `studies/w08-merge-order.md` puts the merged branches at about 18,200 places with the module's top, or about
  18,070 as `fit.py` counts it, right at its 18,000 line.
  The owner decides which items come first. A larger chip ties in with E1.
- **One register and status-bit map.** Registers 33 to 36, converter 2's AIN4 and status bits 11 to 14 are each
  claimed more than once, and bit 15, the last free one, is kept for the stop line after the merge (2.8; 5.1;
  w04 section 10, W5). One map has to be chosen before any of these is coded.
- **For reference, not a decision:** `studies/w08-merge-order.md` recommends merging lesson 21, lesson 22,
  identify, protection, top, in that order. In eight places the merged code would merge cleanly but behave or
  test wrongly, and three of those would break `make check` (section 3).

---

### What this section does not cover

- **Anything after the 15:08 crash on the three WIP branches** (`b23b4da`, `f8a60cf`, `ca6150a`, "unverified").
  Those helpers may have made some of the FPGA choices above (for example a speed bound or the `sys_ok`
  latch) without the owner. Their diffs were only searched for the word "owner", not read in full.
- **Figures were not recomputed.** Each is as its source gives it, and several are hand sums or rest on an
  assumed 10 nH, an assumed 50 °C frame, or an assumed 82 °C shunt terminal.
- **The order of importance is this file's judgment.** No review ranks the owner's decisions against one
  another.
- **The study lines (added about 16:05) were copied, not re-derived.** Each one-line recommendation was read from
  the study's "Recommendation" section and its review. No study's figures were recomputed here. Where a study
  and a later file disagree, both are given (A2, A3, B2, B4, E2). Other clashes between studies may remain
  unseen: the studies were not read side by side in full.
- **The studies' reasons and checks are in their files** in `board/studies/`, not here. These lines give only
  the recommendations.
- **The stock notes are one day's reading** (2026-12-10). Several sellers' pages could not be read, and
  "no seller found" means none of those read.
- **The lesson corrections** (`board/reviews/lesson-corrections/`) and the newcomer's guide
  (`board/GUIDE.md`) are not linked from the decisions, except where a hand-figure row (2.9) names a draft.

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

**Added about 16:10: two new inputs change the stages.** Neither was run or built; both are proposals.

- **The FMEA fixes now have priorities.** `board/reviews/fmea-responses-2026-12-10.md` gives each of its 51
  proposed fixes a priority: 18 before first power, 20 before first motor, 11 before full power, 2 later (2.8).
  The priority says by which bench stage a fix must be working. It does **not** say when a part can be added.
  Parts cannot be added once the boards are made. So every fix that changes the circuit or the layout goes into
  stages 3 and 4, whatever its priority, unless the owner chooses to leave it for a second board. That is 25 of
  the 51: the 12 marked circuit, the 1 marked layout and the 12 marked both. Two of the "both" fixes (H10, H21)
  reuse parts that H9 and H20 add rather than adding their own (5.3, 5.4). The FPGA halves go into stage 1.
  The bring-up edits and the "accept and write it down" items go into stages 2 and 3. 5.14 lists them all by
  stage.
- **The FPGA wiring plans give stage 1 its order, and show it does not all fit.** Eight plans,
  `board/studies/w01-drv-cfg.md` to `w08-merge-order.md` (committed in `ecd08a1`), turn the integration list into
  unapplied diffs with known-answer tests. By their own hand counts the seven plans after the merge want about
  1,500 to 2,300 logic places. The merged design is expected to sit right at `fit.py`'s 18,000 line before any
  of them (`w08-merge-order.md` section 9). Something has to give: trims, a shared CAN block, or a larger chip
  (5.1, "Room in the FPGA").

Words used here (merge and branch are explained in section 3 and at the top):

- **Exit check:** the script that must pass before the next stage starts. "Pass" means exit code 0. A line marked
  OPEN passes only while the owner has accepted that item (decisions.md 42, introduction).
- **Layout:** the drawing of the copper on the board, as opposed to the schematic, which says only what joins
  what.
- **Gerbers:** the files a board maker builds from: one picture of each copper, mask and print layer, plus a drill
  file.
- **Bring-up:** powering a new board for the first time, a step at a time, measuring as you go.
- **Priority (of an FMEA fix):** the latest bench stage by which the fix must be working. The responses file
  uses four words and does not define them. This section reads them as follows. *Before first power* means
  before stage 9, when 24 V first goes on. *Before first motor* means before stage 10, when a motor is first
  connected and current flows (BRINGUP stage 6). *Before full power* means before stage 12. *Later* means after
  the first board works. The reading is this file's, not the responses'.
- **FR line N:** the FMEA response that starts at line N of `board/reviews/fmea-responses-2026-12-10.md`. Two
  responses can share a hazard number, so the line is the exact pointer.
- **Place:** one LUT4 (a 4-input logic cell) or one ALU cell (one bit of an adder) in the FPGA. `fit.py` counts
  the two together.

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
- **Update (about 16:10): task 1 is done.** The main checkout's work was committed in `f89fa19`. The later
  reviews followed in `4a33dfe`, `927fb46`, `ecd08a1`, `aade213` and `f504dd4`. After `f504dd4` (checked about
  16:17), `git status --short` showed only this file modified and `.claude/` (the worktrees) untracked. The
  studies and wiring plans are now in the project, in `board/studies/`. `cmp` found each of its 20 files
  byte-for-byte the same as its scratch copy. The bring-up dry run and the lesson corrections are in
  `board/reviews/bringup-dryrun/` and `board/reviews/lesson-corrections/`. A second `cmp` at about 16:17 found
  their 13 dry-run files and 55 correction notes the same as the scratch copies too; only the corrections'
  `26.diff`, `46.diff` and working folders were not brought across. **Still only in the scratch folder**, and lost
  if it is cleared:
  - `/tmp/claude-1000/s/375823816851/scratchpad/dl_ug714/UG714E.pdf` (2.0 MB, Gowin UG714). `w08-merge-order.md`
    section 6, step 0, says to copy it to `docs/datasheets/gowin_ug714e.pdf` before anything else. It is a
    maker's datasheet, so no permission is needed. At about 16:05 it was not in `docs/datasheets/`.
  - The draft `stop_check.v` and `sums.py` for FMEA H20 to H25
    (`/tmp/claude-1000/s/375823816851/scratchpad/fmeafix/h20-25/`). The responses file states their results
    (2.8), so these are back-up.
  - w08's trial merge: the scratch clone `/tmp/claude-1000/s/375823816851/scratchpad/w08/repo.git` (refs
    `trial/m1` to `trial/d3`), the resolved `simcpp_resolved.cpp` and the filtered `top.patch`. Without them the
    merge must be redone by hand from `w08-merge-order.md` sections 4 and 6.
  - `STATE.md` and `integration_todo.md` (task 3 above).
- **A trap for the commit, from w08 section 3.** `.claude/` is untracked and not in `.gitignore`. A `git add -A`
  would add the nine worktrees as embedded repositories. Add paths by name, or ask the owner to add `.claude/`
  to `.gitignore` (a configuration change).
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

  **The merge plan** is `board/studies/w08-merge-order.md` (reviewed). It recommends merging lesson 21, lesson
  22, identify, protection, top, in that order, and was tried in a scratch clone. The text conflicts are small:
  seven hunks in `sim.cpp`, and one each in `dual_top.v` and `channel_core.v` (its section 4). The danger is
  eight merges that are clean but wrong (its section 5). Three of those break `make check` by themselves: a test
  that still checks the old current-limit rules, `test_build_pins.py` running before there is a build, and
  lessons 21 and 22 failing on purpose. Its section 7 lists the fixes. Its section 8 lists 20 re-runs, one at a
  time, each with a known answer: about an hour on an idle machine, plus `make check`, which takes well over
  an hour. **Measure `fit.py` and `build.py` after the merge, before starting any wiring item** (its section 9).
  The protection branch already does part of the list. It gates `fast` the way lesson 21's finding 4 asks. It
  stops a rotor that holds current without turning after 2 s, and bounds the braking hold at 2 s; both
  figures are marked PLACEHOLDER. It leaves `line_ok` and `drv_ok` tied to 1 as hooks for items 2 and 1 below
  (its section 10).
- **Then the integration list** (Appendix A, 13 items). Each group now has a wiring plan in `board/studies/`.
  Each plan is an unapplied diff with known-answer tests, reviewed by a second reader, and nothing was built.
  The table after the list gives the order. Grouped:
  1. **Gate-driver setup.** Wire `rtl/drv8353_cfg.v` in, using the hunks in `fpga/dual/DRV8353.md` section 6,
     which have never been applied, built or simulated. Add the driver's serial model to `sim.cpp`, and
     `fit.py`/`build.py`/`rig.py`/Makefile lines. Until this is done the drivers run at their reset settings.
     BRINGUP's hazards table works that out as a ceiling of 30 A on 50.4 V (`BRINGUP.md`, "Gate drivers at their
     reset settings"). **Plan:** `w01-drv-cfg.md`.
  2. **`sys_ok`.** A low on `sys_ok` is a stop. It latches like a trip, needs a new run command, and makes the
     driver setup run again (`DRV8353.md` section 7, first item). The pin gets a pull-**down**, not a pull-up
     (FMEA H23, `board/reviews/fmea-2026-12-10.md`). Also FMEA H13: the FPGA answers TRIP with a ramp, not a stop.
     **Plans:** `w02-sysok-latch.md` (`sys_ok`, H23) and `w05-restart-fixes.md` (H13).
  3. **The limits in `circuit.py`'s FPGA_MUST** (`board/dual/circuit.py` lines 1288-1295): back-EMF under 58 V line
     to line (a speed bound taken from the measured flux); about 35 A held across both motors, or a time limit
     (bulk capacitors); act on the two thermistors. **Plans:** `w03-speed-bound.md` (back-EMF) and
     `w04-foldback-temp.md` (held current and thermistors).
  4. **Lesson 21's FPGA findings:** restart after a stop must be latched; starting into a turning motor; 'clear'
     refused above base speed; detect a dead encoder or a slow encoder error. **Plans:** `w02` (the latch),
     `w05` (starting into a turning motor; clear after a trip) and `w06-detect.md` (the encoder check).
  5. **Smaller items:** the slow filter's SAMPLE_LAG; a minimum pulse width; a check on the dead-time counter's
     width; lesson 22's ADS7038 CAL bit and more `identify.v` steps. **Plan:** `w07-timing-misc.md`.
  6. **Lessons 14 to 16's weak checks:** `board/reviews/claims-2026-12-10.md` findings 11 to 26 (for example 13,
     "stop check has no lower bound"; 17, "a check that can never fail").
  7. **Owner choices that block code:** register 32 against inductance (lessons-dual owner-decision 1); dead time
     W5 (owner-decision 3); gate current W3/W4, which is a trade of heat against switching spike (owner-decisions 4
     and 8).
- **The wiring plans in order.** All are in `board/studies/`, with identical copies in the scratch folder
  `board/studies/`. The "after" column gives only what the plans themselves
  require. Where a plan fixes nothing, the order is this file's suggestion. Places are the plans' own hand
  estimates; only `fit.py` gives real counts.

  | # | Plan | What it does | Places | Must come after, or with | FMEA fixes it carries |
  |---|---|---|---|---|---|
  | 1 | `w08-merge-order.md` | The merge above | lands at about 18,070 by `fit.py`'s count (17,900 to 18,250), against its 18,000 line | stage 0 | none |
  | 2 | `w01-drv-cfg.md` | Writes the gate drivers' settings over their serial port. About 35 lines of Verilog, but about a dozen files in one commit, including a driver serial model in `sim.cpp`. Lessons 02, 06 and 08 are written to fail on purpose when it lands and must change in the same commit. It does not close the `sys_ok` hole | about 126 (`DRV8353.md` gives 106 for the module alone) | the merge (w01 section 2). Its `run_req` and status hunks must be rewritten against the merged code (w08 section 5.7) | the base for FR line 179 (read why the driver stopped) and FR line 1342 (H35) |
  | 3 | `w02-sysok-latch.md` | `sys_ok` input with a pull-down; a per-channel latch that only clear-faults resets; no restart by itself | about 15 | straight after w01 (w01 section 2, step 6; its risk 1). One commit with `sim.cpp`, the pin file and three test benches | FR line 942 (H23) |
  | 4 | `w05-restart-fixes.md` | TRIP goes straight to OFF; no zero-current measurement into a turning motor; clear-faults obeyed after a trip | about 20 to 90 | after w02 (w05 section 5.6). With w01 it needs a companion change: wait for two fresh readings before the bridge wakes (w05 section 5.5) | FPGA half of FR line 431 (H13) |
  | 5 | `w07-timing-misc.md` | Six small items, in its own order C, B, A, E, D, F. B (shortest pulse) and D (converter calibration) need owner choices (4.G) | about 70 to 100 | E and F after the lesson 22 merge; D changes three converter stand-ins in the same commit | none |
  | 6 | `w03-speed-bound.md` | No driving torque above a back-EMF limit in a new register 33. The default is an owner choice: 31,676 binds about 150 rpm under the motor's top speed on 50.4 V, even without field weakening | about 170 to 190 | the register and status-bit map (below) | none; it answers FPGA_MUST's 58 V |
  | 7 | `w06-detect.md` | Compares the voltage the loop applies with what the motor should need, in volts, to catch a lost or slipping encoder above about 470 rpm. Its limits fit the D5065 only, and must become per-motor settings | about 205 a channel for the d half (150 to 270); about 350 with the q half | after w02 (w06 section 8); it can share scaling with w03 | none |
  | 8 | `w04-foldback-temp.md` | A shared current budget that folds both channels to 30 A once the summed held current has been over 66 A too long; the thermistors read in a third converter frame. Owner choices W1 to W6 (its section 10) | about 810 to 1,200 | after w01 (w04 section 8); only once room is made | shares the third frame with FR lines 26, 313, 497 and 771; FR line 1283 (H33) is meant to be built on its `cap_fold` |

  Two cautions for the table:
  - **w01 wires in `drv8353_cfg.v` as it is, whose gate-current words W3/W4 are 300 mA / 300 mA (w01 section
    3.6; d06's recommendation).** Two hand-figure rows find problems with that.
    HC-05: the counted dead-time rule fails at 300 mA turn-off. HC-06: a MOSFET held still at 60 A passes
    125 °C (2.9). The gate-current value is owner decision B4, so settle it before w01 lands.
  - **The status word is full after the merge.** Protection uses bits 11 to 14 and keeps bit 15 for the stop
    line. w02 (bits 12 and 13) and w03 (bit 14) were written before that was known, so their bits must move
    (w08 section 5.7). Registers 33 to 36 and converter 2's AIN4 are also claimed more than once (2.8). Choose
    one map before coding any of them (4.G).
- **The FMEA fixes that need FPGA code**, by priority. Each must be in the build that is loaded before its stage
  (5.14).
  - **Before first power** (the build loaded at BRINGUP row 4.0): the FPGA halves of FR lines 26 (battery
    current and a "bus leak" flag), 313 (H9, reading the trip reference), 406 (H12), 858 (H20) and 903 (H22).
    The last two lean on `stop_check.v`, the start-up test of FR lines 964 and 991.
  - **Before first motor:** FR lines 87 (`bridge_test.v`, a check for a shorted or open MOSFET at each start),
    179 (read why the driver stopped; needs w01), 431 (H13; w05), 458 (H14 part 1, a second over-voltage stop
    from the bus reading), 497 (H14 part 2), 771 (H18), 884 (H21), 942 (H23; w02), 964 and 991 (H24, H25:
    `stop_check.v`), 1038 (H26, a second proof of the stop chain that overlaps H24 and H25; 2.8), 1342 (H35;
    needs w01), 1375 (H36: the build carries an identity in registers 33 and 34, and the host releases the stop
    wire only when every node reports a known identity).
  - **Before full power:** FR lines 110 (H3 in service), 205 (H8: current while the bridge is off), 346 (H10: a
    test trip through H9's part), 682 (H39: a board-wide battery-current limit), 728 (H16), 1283 (H33). FR
    line 380 (H11) is marked "accept and document", but it too proposes an FPGA over-voltage stop, at 63.5 V
    (the pair in 5.2).
  - **Nobody has added these to the plans' counts.** FR line 26 alone estimates 150 to 250 LUT4, and 2.8 notes
    the responses quote three different figures for the room left.
- **Exit check:** each `fpga/dual/tests/test_*.py`, then `fpga/dual/test_motion.py`, `test_cst.py` (it fails
  today: the `sys_ok` port is in `circuit.py` but not in the code, claims finding 40), `test_mul_dsp.py`,
  `fpga/dual/build.py` (it must still fit and meet 36 MHz), `sim/14_closed_loop`, `15_limits` and `16_identify`'s
  `run.py`, then `sim/21_faults/run.py` and `sim/22_tolerances/run.py` with each finding either fixed or written down
  as accepted by the owner. All of these are in the `Makefile` (lines 3 to 14). Lessons 21 and 22 need no new line: the `sim/*/run.py` loop
  picks them up once merged, and their deliberate failures will then stop `make check` (3.2).
  **Added from the plans:** after the merge, the 20 re-runs in `w08-merge-order.md` section 8, each with its
  known answer. Then, for each wiring plan, the known-answer tests in its own "tests" section, and the planted
  cases it adds. Some plans change an existing test in the same commit. Each says so, and the commit message
  must say so too: a check is never weakened without saying so (CLAUDE.md). w08 section 7 item 4 offers two ways
  to keep the lesson loop running while lessons 21 and 22 fail on purpose. One of them weakens a check, so it is
  the owner's choice.
- **Effort:** guessed at several working sessions. The merges alone are one. Each integration group above is
  probably one session, with its tests. w08 estimates the merge's re-runs at 50 to 60 minutes on an
  idle machine, run one at a time, and perhaps twice that on a busy one, plus `make check`.
- **Risks.**
  - **Room in the FPGA.** It is 78 % full (18,028 of 23,040 LUT4). The most it was seen to place leaves about 1,300
    places at most (`board/STATUS.md`, "FPGA code"). The driver setup, `sys_ok`, temperature, speed bound, current
    fold-back and encoder-loss logic all add to that. If it no longer fits, something has to be cut or moved.
    **Since then, from the wiring plans:**
    - The merge alone takes the design to about 18,070 places as `fit.py` counts them (17,900 to 18,250). That
      is at its 18,000 line, and it may pass or fail. Before the 18,759 that was seen not to place, it leaves
      400 to 750 places (`w08-merge-order.md` section 9).
    - Plans w01 to w07 want about 1,500 to 2,300 more by their own counts (the table above; w06's d half only),
      before any FMEA FPGA item.
    - **So the whole list cannot go in as it stands.** The ways out in the plans: trims (`w04-foldback-temp.md`
      section 7); one CAN block shared by both channels, about 500 places (w04 owner choice W4); or a larger
      chip or the GW5A-25 on the board (4.E, E1; `board/studies/d08-module.md`, which recommends buying spare
      modules now and putting the chip on the board for boards others build). The owner decides which items
      come first (4.G).
    - The merge's timing is also expected to get closer. Protection adds logic to the slowest path. w08 still
      expects it to pass with as little as 4 ns to spare, and offers a one-clock fix if it does not (section
      9).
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
    **Now answered in proposals** (`board/reviews/fmea-responses-2026-12-10.md`; 2.8). For the owner this
    leaves four kinds of choice:
    - **Which fixes go on the first board.** All 25 circuit, layout and "both" fixes must be drawn before
      ordering (5.3), including those marked before first motor or before full power. Leaving any of them for a
      second board is the owner's call.
    - **Pairs that answer the same thing two ways** (2.8). Gate-source resistors of 10 kΩ (FR line 47) or 47 kΩ
      (FR line 270, offered as an owner option). One resistor from RUN_F to GND_F, 22 kΩ (FR line 858) or 24 kΩ
      (FR line 1084). Open-mode bus ceramics, two ways: FR line 7 fits three 1.5 µF per half-bridge and deletes
      C14/C73; FR line 244 keeps two (32 % less capacitance) and makes C14/C73 a non-ceramic. 2.8 does not list
      this third pair. Two FPGA over-voltage stops (FR line 458 at 54.0 and 56.5 V, FR line 380 at 63.5 V), and two
      start-up proofs of the stop chain (FR lines 964/991 and 1038).
    - **Seven "accept and write it down" items.** Each needs the owner's yes before its text goes into
      `features.md`, `circuit.py`'s OPEN list and `decisions.md`. They are FR lines 132 (H1, shorted MOSFET while
      turning), 1252 (H32, encoder pins), 218 (H8, the gate driver as the one point every stop ends at), 380 (H11,
      refuted: do not reorder the pins), 1190 (H30, CAN wires touching battery +), 296 and 818 (what is left of H6,
      H4 and H16 to H18 after the fixes).
    - **One map of converter inputs, registers and status bits.** Converter 2's AIN4 is wanted by FR lines 26,
      431 and 497/577, and by `w04-foldback-temp.md` (owner choice W6). Registers 33 to 36 and status bits 11 to
      15 are claimed more than once (2.8; 5.1). This blocks stage 1 as well as stage 3.
  - the choices the wiring plans add (4.G): restarting into a turning motor (`w05-restart-fixes.md` sections 5.2
    to 5.4), the shortest pulse and the converter calibration (`w07-timing-misc.md` B and D), whether to add the
    encoder check (`w06-detect.md`), register 33's default (`w03-speed-bound.md`, "The register's default"),
    w04's W1 to W6, and which items get the FPGA's room (5.1).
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
     **The FMEA's circuit fixes, as proposed** (none applied; the stage 2 choices pick among them). The priority
     says when each must work. All of them must be drawn here, before ordering:
     - *Before first power:* open-mode bus ceramics (FR lines 7 or 244); a battery-current reading across the
       fuse F1, one more INA240 and five small parts (26); gate-source resistors at the 12 MOSFETs (47 or 270);
       two 100 kΩ per channel from VBUS to phase A, so a shorted MOSFET shows with the gates off (66); the
       driver's unused buck input VIN to GND, not VBUS (231, H5); a 2.2 kΩ path from converter 2's AIN7 to the
       trip reference (313, H9); FPGA_EN split with a 150 Ω resistor (406, H12); a 1 kΩ link from OV_SENSE to
       converter 2 (577, H15); a crowbar on +5 V from a TLV1702 comparator (748, H17); one resistor from RUN_F
       to GND_F (858 or 1084); six resistors that give battery-side nets a defined level (903, H22); a new pin
       order for both GH connectors, so CANL is not next to the stop wire (1124, H28).
     - *Before first motor:* TRIP_OK read back through 10 kΩ, with 100 kΩ to GND (431, H13); the over-voltage
       path read back (497, H14 part 2); a window supervisor on +3V3 feeding a new RAIL_OK net (771, H18); the
       3.3 V regulator's PG taken off RUN and given its own gate input (793, H19); a 100 V Schottky diode in
       each encoder port's 5 V (1222, H31).
     - *Before full power:* an over-voltage monitor on +12 V, a TL431B and the other half of H17's TLV1702
       (728, H16); swap encoder plug pins 9 and 10 (1283, H33). H10 (346) reuses H9's part.
     - Some responses read a maker's part table with `pdftotext` and ask for the code to be confirmed on the
       PDF before ordering (for example FR line 244). Each response also names the planted case that proves
       it; those go into `board/dual/check.py`.
     - **Bring-up edits** from the FMEA go into `board/dual/bringup_check.py`, which generates the BRINGUP
       tables. FR lines 155 and 1316 (H34) are needed before first power, 283 and 835 before first motor, and
       192 (a bridge self-test) before full power. FR line 619 (H38) rewrites the pre-charge requirement in four
       places, and FR line 1159 (H29) adds a limit on the cable's 5 V to REQUIRED_OFF_BOARD. Both are about parts
       off the board, which are bought in stage 7.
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
- **Effort:** guessed at one or two sessions, plus a re-run of the block simulations. The FMEA fixes add about
  twenty circuit changes, each with its planted check (the list above). That may well double this guess, which
  is still only a guess.
- **Risks.** The FMEA fixes add parts to a board whose layout is already tight (5.4). FR line 7 alone is a net
  10 more parts (+4 by its re-check, `board/reviews/fix-recheck/`) and taller bridge ceramics. The responses file gives each fix's cost but no total area for all
  25. Each circuit change moves figures in BRINGUP, the lessons and the layout. Fixes made in a hurry have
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
  9. **Layout rules from the FMEA** (proposed, not applied). FR line 257 (H6 and H4: board flex cracks
     ceramics and joints): no bus capacitor, gate driver or MOSFET gate pad within 5 mm of a mounting hole, the
     board edge or a wire pad, and each bus ceramic's long axis parallel to the nearest edge. FR line 7 adds a
     bulk can within 10 mm of each driver's VM pin, and Panasonic's "no copper under the can". FR line 47 puts
     each gate-source resistor within 3 mm of its gate pad. FR line 26 needs two Kelvin traces from F1's pads
     (a Kelvin trace is a separate thin track that measures voltage right at the pad, carrying no load current).
     Several of these are "no reference, design decision". Each new `layoutcheck.py` rule needs a planted
     violation that DRC catches (CLAUDE.md, "Verification"). The responses name one for FR lines 7 and 257.
     And every part stage 3 adds must be placed and routed, so the FMEA's circuit fixes make this stage larger.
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
- **FMEA rows to have in BRINGUP before this stage** (proposed): FR line 155 (find a soft short or a lifted gate
  lead), FR line 1316 (H34: a bridge from the module's 3.3 V pin to +5 V destroys the module the moment it is
  powered, so look before fitting it), and FR line 283's change to row 1.8 (an open driver pin reads high, not
  only a short reading low) with an X-ray of the two drivers.

---

### 5.9 Stage 9: First power, no motor (BRINGUP stages 2 to 5)

- **Entry:** stage 8 passes. Stage 1's FPGA work is merged and `fpga/dual/build.py` has produced the file to load
  (row 4.0). **Every FMEA fix marked before first power is in force**: its parts on the board (5.3), its FPGA
  half in that build (5.1), its rows in BRINGUP (5.14). If the owner left any out, that is written in
  `decisions.md` first.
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

- **Entry:** stage 9 passes. **Every FMEA fix marked before first motor is in force** (5.14): in the FPGA
  these include `w02`'s `sys_ok` latch (H23), `w05`'s straight stop on TRIP (H13), the stop-chain start test
  (H24, H25) and the bridge test for a shorted MOSFET (FR line 87).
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
  fault is not detected until stage 1's item 4 is done (its plan, `w06-detect.md`, catches it only above about
  470 rpm on the D5065, and only with per-motor limits).

---

### 5.12 Stage 12: Full power, on a battery (BRINGUP stage 8)

- **Entry:** stage 11 passes. **The gate-driver setup is merged and has been measured.** Without it, the ceiling
  is 30 A on 50.4 V (row 8.3). Battery fuse, pre-charge and isolator switch fitted. **Every FMEA fix marked
  before full power is in force** (5.14). Among them: the bridge self-test that proves each driver's fault
  monitor trips (FR line 192, with the stage 6 test resistors removed first), a board-wide battery-current
  limit for the 54 A lead (FR line 682, H39), and the reworded pre-charge requirement (FR line 619, H38).
  `w04-foldback-temp.md`'s held-current fold-back and thermistor reading belong here too, if the FPGA has room
  for them (5.1). `d09-thermal.md` wants the thermistor reading sooner, before any bare-board test above
  about 14 A per channel (1.4).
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

Added about 16:10, using the FMEA priorities (5.14) and the wiring plans (5.1). The table above is unchanged.
These are the extra gates:

| # | Stage | Now also blocked by |
|---|---|---|
| 1 | FPGA work | `w08`'s merge and its re-runs first; one map of registers, status bits and converter inputs; room in the FPGA for the plans and the FMEA's FPGA halves |
| 2 | Owner's decisions | which of the 25 board-changing FMEA fixes go on the first board; the pairs and the 7 "accept" items |
| 3, 4 | Circuit and layout | every board-changing FMEA fix the owner keeps, whatever its priority |
| 9 | First power | FMEA "before first power" fixes in force |
| 10 | First current into a motor | FMEA "before first motor" fixes in force |
| 12 | Full power | FMEA "before full power" fixes in force |

---

### 5.14 The FMEA fixes, sorted by stage (added about 16:10)

**What to take away.** Read a fix's priority as "working by this bench stage", and its kind as "where the work
is done". Every fix that touches the board is drawn in stages 3 and 4, before ordering. The FPGA work goes into
stage 1. Nothing here is applied. The numbers are the line where each response starts in
`board/reviews/fmea-responses-2026-12-10.md`. The kind and priority are as that file gives them. The stage is
this file's reading (5, "Priority").

| Priority (count) | Board: circuit, layout, or both (drawn in stages 3 and 4) | FPGA only (stage 1) | Bring-up or service test (into `bringup_check.py`) | Accept and write it down (stage 2) |
|---|---|---|---|---|
| Before first power, by stage 9 (18) | 7, 26, 47, 66, 231, 244, 257 (layout), 270, 313, 406, 577, 748, 858, 903, 1084, 1124 | none | 155, 1316 | none |
| Before first motor, by stage 10 (20) | 431, 497, 771, 793, 884, 1222 | 87, 179, 458, 942, 964, 991, 1038, 1342, 1375 | 283, 835, 1159 | 132, 1252 |
| Before full power, by stage 12 (11) | 346, 728, 1283 | 110, 205, 682 | 192, 619 | 218, 380, 1190 |
| Later (2) | none | none | none | 296, 818 |

- **Counts.** The lines add up to 51: 18, 20, 11 and 2, as in 2.8. In the board column, "both" items (26, 313,
  406, 431, 497, 771, 858, 884, 903, 346, 728, 1283) also have an FPGA half, listed in 5.1.
- **Where each is summarised:** the circuit parts in 5.3, the layout rules in 5.4, the FPGA halves in 5.1, the
  bring-up rows in 5.3 and 5.8, the accept items and the clashing pairs in 5.2 and 2.8.
- **Which wiring plan carries which fix:** `w02-sysok-latch.md` carries 942 (H23); `w05-restart-fixes.md` carries
  the FPGA half of 431 (H13); `w01-drv-cfg.md` must land before 179 and 1342; `w04-foldback-temp.md`'s third
  converter frame is the one 26, 313, 497 and 771 also want, and 1283 is meant to be built on its `cap_fold`.

---

**What section 5 does not cover.** No script was run to write it. Every count is quoted from the files named,
and those files say when their own figures were taken. The effort figures are guesses, not measurements. Delivery
times and the makers' rules were not read.

- **Additions of about 16:10** (the FMEA priorities and the wiring plans). They were read from
  `board/reviews/fmea-responses-2026-12-10.md` and `board/studies/w01` to `w08`, using each plan's take-away,
  cost, order, risks and "Reviewed" sections. Not every line of every diff was read. No figure was recomputed,
  except one sum: 1,500 to 2,300 places for w01 to w07. That sum adds the plans' own ranges, with w06 as its d
  half in both channels (300 to 540) and w03 as 170 to 190.
- **The mapping from priority words to stages is this file's own.** The responses file does not define them.
- **The one-line summaries of the FMEA fixes are shortened.** Each response has its own cost, its check and the
  residual it leaves. Read the response before acting on it.
- **The FPGA halves of the FMEA fixes were not costed together**, and neither was the area of the 25 board
  fixes.
- The hand-figure corrections (2.9), the bring-up dry run (`board/reviews/bringup-dryrun/`) and the parts-stock
  notes were not folded into this section, except where a wiring plan depends on them (HC-05 and HC-06 in 5.1).
- Neither was the re-check of the 51 FMEA fixes (`board/reviews/fix-recheck/`, 16:06), which judges 49 of them to
  need changes. The lists above give each fix as first proposed.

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

**Added about 16:20: several margins here are thinner than first written.** An independent review re-worked the
lessons' hand figures (`board/reviews/hand-calcs-2026-12-10.md`). Where it changes a margin this section relies on,
the change is listed in 6.7, and a short "Since then" note sits at the place it touches. The most important: on a
board whose parts all sit at the wrong end of their tolerances, **70 A at the 60.3 V over-voltage edge has no room
under the over-current trip.** The review puts the lowest trip at 77.50 A against a 77.85 A peak (6.7, M1).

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
- *Since then (5.1, "Risks"):* the wiring plans put sizes on most of the list. The merge alone lands at about
  18,070 places as `fit.py` counts it, right at its 18,000 line, and plans w01 to w07 want about 1,500 to 2,300
  more by their own hand counts, before any FMEA item. w01's 126 places for the gate-driver writer include its
  wiring; the 106 above is the module alone. Study d08 adds the GW5A-25 on the board as an option for boards
  others build.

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
    starts to conduct at about 1.55 V. *Since then (6.7, M5):* 1.80 V is the most the bump could reach. The
    lesson's own model gives 1.44 V at 50.4 V and 1.54 V at 60.3 V, only about 0.01 to 0.02 V under 1.55 V. The
    real part may be worse than the model.
  - Cutting 80 A off on an **assumed** 10 nH puts 197 V across a 100 V MOSFET (`sim/02_gate_drive/DUAL.md`).
- **The writer exists but is not connected.** `fpga/dual/rtl/drv8353_cfg.v` exists and passes its test. It is not
  joined to the design ("the design must not be run on a powered bridge", `fpga/dual/DRV8353.md`). The driver
  forgets its registers every time ENABLE is low (p53), so they must be written after every stop and trip
  (lessons-dual fpga-3).
- **The fix pulls against heat.** At lesson 08's 300 mA the switching heat at 76 A rises to between 8.2 W (lesson
  02's hand figure) and 12.5 W (lesson 06's). 76 A held still then reaches about 150 °C, not 115 °C, against the
  125 °C limit (lessons-dual owner-decision-4 and -8; `sim/06_heat_path/DUAL.md` finding 6). The two estimates
  disagree and have not been reconciled.
- **Since then, against the 300 mA (6.7, M6 to M8).** At 300 mA turn-off the counted dead-time rule fails: twice
  the gate's emptying time is 514 to 835 ns, against the FPGA's 417 ns. 60 A held still heats one MOSFET to about
  127 °C. At the reset setting each turn-off puts about 81 µJ into avalanche, not 32 µJ. Study d06 still
  recommends 300/300 mA, with register 32 at 60 A or less (6.7, "Studies").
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

*Since then (6.7, M12):* after a stop at speed, current starts to flow through the MOSFETs' diodes at about
14,000 rpm, not 15,040 rpm. The speed bound must allow for that.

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

*Since then (6.7, M17, M18):* the dead short that the 0.27 Ω resistor must survive is larger than lesson 19
said: about 17 to 18 A at the start, not 14 A.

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

*Since then* (the stock checks of 2026-12-10, `board/reviews/bringup-dryrun/stock-*.md`; 4.E, E3): no seller read
had the DRV8353RSRGZR (the DRV8350RSRGZR is the nearest swap); the fuse showed 988 at DigiKey and none elsewhere;
the shunt only at DigiKey (1,319); every reseller read had dropped the module; no seller lists the bulk capacitor
or its 82 µF sister (TDK's B40910A0117M000 fits the pads). The "not recommended for new designs" note belongs to
the DF40C plug, not the (51) socket, which is active.

The price is also weak: $36 of the $224 is a guess, and $40 comes from search summaries (`BOM.md`, "What to take
away"). The stock check adds that the ADS7038 now costs $21.96 more per board than `BOM.md` says, and that the
SMBJ58A line is priced from the wrong part. **What to do:** before ordering, read stock again at DigiKey, Mouser and the makers, and record a second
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
- **Since then (6.7, M14, M15).** The sink needed for 30 A in both channels all day is about 2.0 °C/W, not
  2.18. The shunt's rating above 70 °C is now read (6 W × (170 − T)/100). While turning at 60 to 70 A the shunts
  stay inside it wherever the MOSFETs and drivers stay inside theirs. That margin is wider than feared.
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
  - *Since then (6.7, M4):* taken as drawn, the deepest dip is about 11 A, not 8.3 A. Lesson 11 stopped its
    sweep at 96 % duty and missed the shortest pulses. The "lower register 32" option below then becomes about
    62 A, not 65 A.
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
- **Since then (6.7, M13).** Held still at 70 A, each can carries about 3.4 A, also over its rating. Lesson 23
  had said there is no ripple to speak of.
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
- **Since then, both figures were judged wrong (6.7, M1 to M3).** With every part at its worst there is no room
  in either case. 70 A at 60.3 V is short by between 0.02 and about 0.4 A, depending on how the errors are
  counted. 76 A held is short by 0.02 to 0.16 A. 70 A held still keeps about 6 A. The trip's own level also moves
  with the 3.3 V rail: about 78.6 to 81.8 A over the regulator's tolerance.
- The trip errs early: a nuisance stop, not damage.
- **How it will be found out.**
  - Row 2.9: the trip level read as two voltages with a meter.
  - Row 8.1: read again after the test resistors come off. Expect ±80.2 A, between 74.6 and 86.0 A.
- **If it goes wrong.** The 18.7 kΩ middle resistor to 20.5 kΩ (about 83.5 A nominal, by hand only), or register 32
  to 66 A (lesson 22).
- **The worst corner cannot be seen at bring-up.** Rows 2.9 and 8.1 measure one board's trip, not the worst one
  that could be built. So the choice has to be made on paper, before ordering. Study d05 recommends register 32 at
  66 A (67 A at most); study d06 says 60 A or less (6.7, "Studies").

#### d. Requirements placed off the board

None of these is checked by anything. Each is an OPEN line in `board/dual/circuit.py`:

- **A fuse at the battery is required.** A short fed by a battery that meets `features.md` (0.05 Ω or less) is
  1,206 A or more, over the on-board fuse's 1,000 A breaking limit (41 b).
- **Pre-charge is required.** Without it, plugging in can pass the driver's 2 V/µs VDRAIN slew limit and ring the
  bus past 80 V (41 e and its correction). FMEA H38: the requirement "can be met on paper and still give an
  un-precharged plug-in". *Since then (6.7, M9):* with the worst MOSFET on a hot board there is little or no
  margin at plug-in, which strengthens this requirement.
- **The battery needs a braking limit as well (new; 6.7, M10, M11).** One channel braking at 60 A from top speed
  sends about 35 to 43 A back into the battery, not 26 A. Both channels send about 83 A. For no nuisance
  over-voltage trip on every board, the battery and its lead need under about 0.08 Ω, not 0.107 Ω. The FMEA
  response FR H39 proposes a 50 A board-total battery limit in the FPGA, applied both when drawing and when
  charging (`board/reviews/fmea-responses-2026-12-10.md` lines 682 to 690; 4.A A2). It is not applied.
- **Reversed battery is not protected against.** It destroys the board. The battery pads carry no + / − marking
  (footprints review #24).
- **The battery switch and plug are not chosen** (39 b, c).
- **How it will be found out.** It must not be. These are rules for the builder, written into BRINGUP's safety
  list and stage 8 ("From here the supply is the battery, through its own fuse, its pre-charge and an isolator
  switch").

---

### 6.5 Failures nothing on the board would notice

`board/reviews/fmea-2026-12-10.md` lists 40 confirmed hazards (H0 to H39). Those most likely to matter on a first
board, none answered yet in the design (each now has a proposed fix, none applied; 2.8):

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
| No trip room at all on a worst-corner board (6.7, M1, M2; added) | On paper only: rows 2.9 and 8.1 measure one board | Register 32 at 66 A (d05) or 60 A or less (d06); or 20.5 kΩ |
| Dead time too short at 300 mA turn-off (6.7, M6; added) | Stage 5, rows 5.6 to 5.8 (both gates under threshold) | Rely on the driver's handshake only once measured; a longer FPGA dead time or a stronger turn-off |
| Braking current into the battery (6.7, M10, M11; added) | Never on purpose | Battery and lead under about 0.08 Ω; a charging limit in the FPGA (FR H39) |
| Bulk capacitors and module not buyable | Before ordering | Second sources; new capacitor choice (lesson 09); module spares |
| Off-board fuse, pre-charge, reversed battery | Never on purpose | Builder's rules |

### 6.7 Margins the hand-calculation review changed (added about 16:20)

**What to take away.** An independent review re-worked 478 of the lessons' hand figures and judged the lesson
wrong in 55 places (`board/reviews/hand-calcs-2026-12-10.md`). The table below keeps only those that change a
margin this section relies on. Most margins get thinner. One gets wider (M15). The biggest change is M1: on a
board with its worst parts, 70 A while braking hard has no room under the over-current trip. 2.9 lists the same
places as rows HC-01 to HC-23, judged by what they change in a decision. This table is judged by margin.

**Words used here.**
- **Worst corner:** every part at the edge of its tolerance, each in the direction that hurts.
- **True amperes, and the FPGA's amperes:** the current really in the wire, and the current as the FPGA reads it.
  The FPGA reads through the same shunt and amplifier that the trip watches. So errors that both share (the
  shunt, the amplifier's gain, the 3.3 V rail) partly cancel when the trip is compared with register 32.
- **Avalanche:** a MOSFET pushed past its voltage rating conducts anyway and absorbs the energy as heat.

**Status.** None of these figures was worked again for this section. Each rests on the review line given and, where
named, a draft correction in `board/reviews/lesson-corrections/NN.md` (in git since `4a33dfe`). No correction is
applied, and no lesson has been re-run with a corrected
figure. Where the review and its draft disagree, both are given.

| # | Margin (where in 6) | The lesson said | Judged now | Review line; draft |
|---|---|---|---|---|
| M1 | Over-current trip against 70 A at the 60.3 V over-voltage edge, worst corner (6.4 c) | 0.9 A of room, "ENOUGH" | **None.** Review: the 1 % divider moves the trip by up to 1.59 %, not about 1 %, so the lowest trip is 77.50 A against a 77.85 A peak: −0.34 A (+0.95 A at 50.4 V). Draft 00 works in the FPGA's amperes, where the shunt and gain cancel, but adds the comparator's 3 mV and the amplifier's zero: 77.94 A against 77.96 A, −0.02 A (+1.3 A at 50.4 V). Lesson 22 (unmerged) counts more sources: about −0.4 A. Draft 00: 0.1 % divider parts alone are not enough. It also finds an arithmetic slip in the review: its "68 A" rule really gives 69.85 A, which restores only about 0.15 A | 33; `00.md` |
| M2 | 76 A held, worst corner (6.4 c) | 0.20 A, PASS | **None:** −0.02 A (review; −0.12 A with the converter's non-linearity), −0.16 A (draft 06, which counts the amplifier's zero). 70 A keeps about 5.9 to 6.0 A. 0.1 % divider parts give about 1.0 A at 76 A | 221; `06.md` |
| M3 | Where the trip sits (6.4 c) | ±79.73 A, at a rail of exactly 3.3 V | ±80.16 A at the rail's real 3.318 V. Over the regulator's ±2 % feedback tolerance (TLV62569 p4), about 78.6 to 81.8 A in true amperes. An FPGA scale fixed at 80.57 mA per count is 0.55 % off (81.01 mA) | 504; `16.md` |
| M4 | Edge disturbance at the trip input, shortest pulse (6.3 d) | 8.3 A; about 71 A into the bridge can trip; "about 65 A turning" as the lower-limit option | About 10.9 A (review) or 11.9 A (draft 18). About 68.5 A into the bridge can trip. The lower-limit option becomes about 62 A (review) or 61 A (draft 18). The 24.3 kΩ option still clears (87.2 A against 90.5 A), by about 2 A before that resistor's own tolerance, which nobody has worked out | 550; `18.md` |
| M5 | Bump on the gate held off, reset setting, worst part (6.1 g) | 1.80 V, over 1.55 V; "850 mA largest" | 1.80 V is a ceiling. The lesson's model gives 1.44 V at 50.4 V and 1.54 V at 60.3 V: about 0.01 to 0.02 V under the hot threshold. The real part's gate-drain capacitance near 0 V is larger than the model's, so a cautious FAIL is still defensible. "850 mA" does not follow from the model | 57; `01.md` |
| M6 | Dead time at the proposed 300 mA turn-off (6.1 g) | PASS, 123 ns | **FAIL:** the off-going gate takes 257 to 418 ns to empty. Twice that is 514 to 835 ns, over the FPGA's 417 ns. Shoot-through is then stopped only by the driver's own gate handshake (DRV p36), unverified. At today's 2 A: 63 ns, PASS. Draft 11: the single-channel `run.py` is right for what it checks | 357; `11.md` |
| M7 | 60 A held still, 0.3 A gate drive, 50 °C frame (6.1 g, 6.3 b) | One MOSFET 110 °C; shared 80 °C | About 127 °C, over 125 °C; shared about 97 °C. The single-channel lesson left out switching heat. The two-channel `dual.py` counts it | 304, 324; `09.md`, `10.md` |
| M8 | Avalanche energy per turn-off, reset setting, 10 nH, 80 A, 60.3 V (6.1 g) | 32 µJ, 0.64 W | About 81 µJ, 1.6 W at 20 kHz | 84; `02.md` |
| M9 | Plugging the battery in, worst MOSFET, hot board (6.4 d) | "A factor of three to spare" | Threshold 1.59 V hot, not 1.65 V. Leg current about 9.5 A, not 7.1 A. With the worst-case drain-gate capacitance (×1.75, not ×1.48) about 25 A flows at 100 °C, against the 19 A the lesson reads the MOSFET to stand (about 26.6 A read again). Little or no margin, and every figure is read from a graph | 662, 697, 728; `22.md`, `23.md`, `24.md` |
| M10 | Braking current back into the battery (6.4 d) | "Up to 26 A" | One channel at 60 A from top speed: about 35 to 43 A. Both: about 83 A. The 60.3 V trip is reached at about 0.13 to 0.15 Ω of battery and lead | 870; `29.md` |
| M11 | Battery and lead resistance before hard braking trips the bus (6.4 d) | 0.107 Ω | About 0.082 Ω if every board must be safe (lowest trip 58.2 V); 0.111 Ω at the nominal 60.6 V | 198; `05.md` |
| M12 | Diode current after a stop at speed (6.1 h) | Starts at about 15,040 rpm; 6.9 A at 15,600 rpm | Starts at about 14,000 rpm (50.5 V bus); about 14.2 A peak at 15,600 rpm (simulated 12.5 A). The band above base speed where a hard stop is harmless is about 3 to 5 %, not about 13 % (draft 30) | 900; `30.md` |
| M13 | Bulk capacitor ripple, held still at 70 A (6.4 a) | "No ripple to speak of" | About 3.4 A in each can, over the 2.98 A all-day rating (5.8 A when turning) | 1507; `52.md` |
| M14 | Sink to air for 30 A in both channels all day (6.3 b) | 2.18 °C/W | About 2.0 °C/W (1.75 to 2.1). At 2.0 °C/W the 32 A at 40 °C cell falls to about 28 to 30 A | 1460; `50.md` |
| M15 | Shunt rating above a 70 °C terminal (6.3 b) | Open | **Wider than feared.** 6 W × (170 − T)/100. While turning at 60 to 70 A the shunts are inside it wherever the MOSFETs and drivers are inside theirs. Held still at 70 A the terminal limit is 129 °C (88 °C under the half-rating rule) | 1476; `51.md` |
| M16 | 3.3 V rail ripple, which is the converters' reference (new) | 11 to 12 mV | About 27 to 36 mV (draft 34: about 31, up to 41 mV), up to 50 mV if the capacitors lose capacitance under voltage. About 0.8 % goes into the current-reading error budget | 1023; `34.md` |
| M17 | Open-collector encoder speed, 2 m cable (new; 4.C C1, C2) | 648 kHz | About 415 kHz. The D5065 with a 2048-line encoder (464 kHz) is out; the 6374 (292 kHz) is in | 1307; `44.md` |
| M18 | Dead short at the encoder connector, 0.27 Ω resistor (6.2 a) | About 14 A, 53 W, 0.1 mJ | About 17 to 18 A and 74 to 86 W at the start; 0.12 to 0.19 mJ over 2 µs. The resistor's pulse rating is still unread | 1396; `47.md` |
| M19 | Bus after both channels trip at about 80 A from 63.9 V (new) | 65.77 V | 66.39 V (about 67.0 V with the electrolytics 20 % low). Room to the INA240's recommended 80 V is about 13 V, not 14 V | 627; no row in 2.9 |

**Studies these bear on.** The studies are in `board/studies/`; each is given here in one line. Each is Claude's
proposal; the owner decides.

- `d05-trip-vs-limit.md` (M1 to M4): register 32 powers up at 66 A (67 A at most). Leave the trip divider as drawn
  until the turn-off spike is measured.
- `d06-gate-drive.md` (M5 to M8): wire in `drv8353_cfg.v` at 300/300 mA, with register 32 at 60 A or less. It
  already uses the corrected dead-time rule and relies on the driver's handshake. It differs from d05 on
  register 32.
- `d03-precharge.md` (M9): pre-charge through a 4.7 to 10 Ω pulse-rated resistor and a button, and add a UVLO
  divider on the 12 V regulator.
- `d02-fuse.md` (M10, M11): one Class T fuse at the battery's + terminal and none on the board.
- `d01-brake.md` (M12): no brake resistor; the FPGA holds the D5065 under 15,660 rpm so the bus stays under 56.6 V.
- `d04-held-current.md` (M13): no more bulk capacitors; fold back at 66 A summed over both motors (its wiring
  plan, w04, folds to 30 A each instead; 4.B, B1).
- `d09-thermal.md` (M14, M15): aim for 1.0 °C/W from sink to air, well inside either figure in M14.
- `d07-encoder5v.md` (M17, M18): keep the 0.27 Ω and revisit once an encoder is chosen.

**What this does not cover.**
- The review's other places were judged not to change a margin. They are in the review, each with a draft.
- No figure here was measured. M1 to M3 can never be seen on one board at bring-up, because they are about the
  worst board that could be built. M5 and M6 can be watched at stage 5 (rows 5.6 to 5.8), and M9 when the battery
  first goes on at stage 8, but only on the board in hand.
- The correction drafts were read here only for their headline figures, not checked line by line.

---

## 7. Working notes for whoever continues

**What to take away:** `make check` is the project's one way to check everything, and today it does not pass. It
also stops at the first script that fails, so one early failure hides whether the later scripts pass. The tools
live in `~/.local/opt`, not in the system. The datasheets are not in git. Several of the checks are heavy, and
**the machine crashed at about 15:08 on 2026-12-10 with many of them running at once. Run heavy jobs one at a time.**
A great deal of today's work was not committed at 15:15 (it is now, in `f89fa19` and the commits after it), and
three helper branches stop half-way through their work.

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

**What was not committed at 15:15** is listed in 1.0 and grouped by purpose in 3.10 (all of it is committed
now). **The helper branches** are described in 3.1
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

Reviews written after this table: `ship-readiness-2026-12-10.md` (2.7), `fmea-responses-2026-12-10.md` and
`hand-calcs-2026-12-10.md` (1.2), the dry run in `bringup-dryrun/`, and the later read-only passes named at the end
of 1.4 (`rtl-read-2026-12-10.md`, `fix-recheck/`, `pin-recheck/`, `proofread/`). Their method is stated in each
file's own header.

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

From `git log` (49 commits at 15:15):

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
  committing. `board/dual/kicad/dual.kicad_sch` showed as modified at 15:15, and that state went into `f89fa19`.
  Read its diff against `396fdb4` before building on it (the summary's next step 1).
- Commit and push only when the owner asks, on the feature branch. Leave helper branches' build outputs out
  (7.4).

---

## Appendix A. The FPGA integration list (copied from the scratch folder)

This is the helpers' list of FPGA changes to make after the three WIP branches are merged. It is copied here from
`/tmp/claude-1000/s/375823816851/scratchpad/integration_todo.md` (as it stood at about 15:20) because a reboot can
clear that folder. The wording has been made plain, and the facts are unchanged. Sections 2, 3.9, 4 and 5 (stage 1)
refer to it. Since `f89fa19` the list is also in the project as `fpga/dual/INTEGRATION-TODO.md`, and the wiring
plans `board/studies/w01` to `w07` turn its items into proposed diffs (5.1 maps item to plan).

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
| Pass of about 16:20 (read-only, against the files committed up to `f504dd4`) | The summary, 1.0, 1.4, 2.10, 4, 6.7 and Appendix A said the studies, corrections, dry run, `board/GUIDE.md` and the FMEA responses were untracked or scratch-only; 1.4 said seven wiring plans, "no w06", and that w04 and w08 had no review | All of them were committed in `4a33dfe` and `ecd08a1`, and the project copies match the scratch copies byte for byte. All eight plans (w06 included) and all twelve studies end with a "Reviewed" section. Links now point at `board/studies/`, `board/reviews/lesson-corrections/` and `board/reviews/bringup-dryrun/`. Only UG714 and a few working files are still scratch-only (5.0) |
| The merged design's size | "about 18,200 places, over `fit.py`'s 18,000 limit" (summary, 1.1, 1.4, 4.G) against "about 18,070 by `fit.py`'s count" (5.1) | `w08-merge-order.md` sections 1 and 9, as corrected by its review: about 18,200 with the module's top, about 18,070 (17,900 to 18,250) as `fit.py` counts it, so at the line, either side. Both now say so |
| The held-current fold-back | "a fold-back to 66 A summed (d04, planned in w04)" (summary) against "w04 folds both channels to 30 A" (1.4, B1) | w04 folds to 30 A each once 60 A in both has lasted 2 s; it departs from d04's 33 A on purpose (`board/studies/README.md`, w04). The summary, 1.1, 1.4, 2.10 and 6.7 now say so |
| Lesson 01's room under the trip | −0.35 A (summary, 1.1) against −0.34 A (2.9 HC-01, 6.7 M1) | `hand-calcs-2026-12-10.md`: the first reviewer wrote −0.35 A, the judged correct figure is −0.34 A (line 55). Draft 00 gives −0.02 A. All now say −0.34 A |
| Plan sizes after review | w04 750 to 1,150 and w07 70 to 90 (1.1, 1.4, 2.10) against 810 to 1,200 and 70 to 100 (4.B, 5.1) | The reviews in `board/studies/README.md` give 810 to 1,200 for w04 and 70 to 100 for w07. All now use the reviewed figures |
| The FMEA fixes' second review | "16 verdicts, 7 not sound" (summary, 1.2) | The file records 16 verdicts. A later re-check of all 51 (`board/reviews/fix-recheck/`, `f504dd4`) judges 49 to need changes; it is now named in the summary, 1.2, 2.8 and 5. Its corrections are not folded into the rows |
| Bring-up stage 1 | "four readings wrong because the meter also turns on the MOSFETs" (1.1) | `bringup-dryrun/README.md`: two of the four (rows 1.6 and 1.7) are pulled down by the MOSFETs' own diodes; the other two are a settling time and an impossible "well over". 1.1 now says so |
| Section 2.10 | Repeated each study's one-line recommendation from 1.4 | Now gives only which rows each study answers and what bears on it, and points to 1.4 |
