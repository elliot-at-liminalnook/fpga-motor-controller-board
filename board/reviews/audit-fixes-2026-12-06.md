# What was done about the audit of 2026-12-06

**What to take away:** every circuit fault the audit found is fixed in
`channel/circuit.py`, each with a check that fails if the fix is undone.
The layout faults are fixed where a script could fix them. Four findings
could not be fixed, because each rests on a decision that is the
owner's; they are listed at the end and in `questions.md`, 28.
**The board is still not ready to build, and the board file is behind
the layout script** (section 6).

The audit is [full-audit-2026-12-06.md](full-audit-2026-12-06.md). The
owner's instruction: "Fix every single one of those issues, don't test
as you go, just go by code, write tests and run them at the end."

## How this was done

- All the changes were written first, then run. That departs from two
  defaults in CLAUDE.md ("build in blocks and check after each", "ERC
  after a schematic block, DRC after a layout block"), on the owner's
  instruction.
- The work that existed was committed first, as a snapshot (`946b7d5`),
  so that the fixes can be read as their own change.
- Every part figure below was read from a datasheet and is cited in
  `datasheet-log.md`, "The audit fixes". FTDI's datasheet could not be
  fetched; nothing rests on it.
- The choices made are Claude's, listed for the owner in
  `decisions.md`, 35.

## 1. The circuit

A **net** is one electrical connection: every pin on it is joined.

| Audit | What was wrong | What was done | The check that guards it |
|---|---|---|---|
| 1.1 | The board switched itself off as soon as its 3.3 V came up: the gate that holds it on drove the "on" line low | A diode (BAS16) between that gate and the line, so the gate can only raise it. The button's two dividers were also made stiffer; the old sum had left one of them out and was 7 % high | `blocks.py` "power hold", "power button"; lesson [12](../../sim/12_power_on) simulates the start with and without the diode |
| 1.2 | The surge diode clamps at 93.6 V, above the 80 V parts | **Not as the audit said.** No diode of this kind can clamp under 80 V and stay off in ordinary braking. Instead: a hardware over-voltage trip at 60.3 V on the spare comparator. Brake resistor (57 V), trip (60 V) and surge diode (from 64 V) now form a ladder | `blocks.py` 7a; lesson [13](../../sim/13_overvoltage_ladder) |
| 1.2 | The reverse-battery MOSFET's gate passed its 20 V limit above 80.6 V | A 15 V Zener diode from gate to source. The check now goes to the surge diode's 93.6 V, not 75 V | `blocks.py` "reverse-battery MOSFET's gate" |
| 1.3 | A 5 V Hall sensor could put 5 V on FPGA pins rated 3.63 V | Each Hall line passes a Schmitt inverter whose input takes 5.5 V. **The FPGA's Hall signals are now inverted** | `blocks.py` 7c traces every sensor connector pin to the FPGA |
| 1.4 | The USB bridge's oscillator drove the bridge chip while the chip had no power | The oscillator's output is switched off unless the USB cable is powering the board | `blocks.py` 7d |
| 1.5 | Every hardware stop went through the gate driver's ENABLE pin: up to 1 ms, and it resets the driver's settings | Six AND gates take the switch commands low on a trip. The driver then switches the MOSFETs off in about 200 ns and keeps its settings. ENABLE still falls as well | `blocks.py` "from a fault to the gate driver's output": 1.67 µs in all; `failsafe.py` |
| 1.6 | The bus voltage read full scale at 59.3 V; nothing in hardware stopped an over-voltage | Dividers changed: full scale 85.7 V. The over-voltage trip of row 1.2 | `blocks.py` 7b, 7a |
| 1.7 | Braking current through the battery switch's sense circuit "not verified" | Read again in TI's datasheet. The pins are within their limits either way. What the monitor reads while braking is not stated anywhere: **still not verified**, and the firmware notes now say not to use it then | none: a datasheet gap |
| 1.7 | The current reading uses a fifth of the converter's range | **Left as it is, with the reason now checked.** The ±80 A trip levels must fit inside the amplifier's output swing; with the next gain made they would not | `blocks.py` 7f |
| 1.7 | The converters' reference was the unfiltered 3.3 V rail | A 2.2 Ω resistor and the existing capacitors filter it | `blocks.py` 7e |
| 1.7 | The CAN connectors could be plugged in turned round | Keyed connectors (JST GH). A resistor and a Zener diode in the stop line. A surge diode on the 5 V | `blocks.py` 7g. **Not covered:** a steady wrong voltage on the 5 V pin |
| 1.7 | A stale comment | Corrected | |

## 2. The layout

| Audit | What was wrong | What was done | Measured on the board |
|---|---|---|---|
| 2.1 | No mounting holes, test points or alignment marks | Six unplated M3 holes with no copper within 3.6 mm on any layer; 23 test points; three alignment marks | `test_audit.py`, part 3 |
| 2.2 | The battery's own copper was 5.8 mm wide and not measured | 12 mm or more on each of two faces, with a grid of vias between them. `powerpaths.py` now follows the current all the way round, fuse included, and estimates the fuse's temperature | `powerpaths.py`, "the battery's own path", "fuse body" |
| 2.2 | (found while doing it) The reverse-battery MOSFET handed the whole battery current to the ground layer through one or two vias | 24 vias and a ground area at its source, and the same at the brake resistor's MOSFET | `powerpaths.py` |
| 2.3 | 373 A per mm² in the phase copper; no stack-up chosen | **Not fixed.** It needs a fabricator and a copper thickness: the owner's decision (`questions.md`, 28 c) | |
| 2.4 | Capacitors far from the pins they serve | Each regulator's input capacitor now stands at its input pin; the battery switch controller's own parts round it; the stray capacitor and pull-up moved to their chips | `test_audit.py`, part 3: nine distances, each with a limit |
| 2.5 | The FPGA's core capacitors 20 to 25 mm from it | **Not fixed.** Nothing may go on the back, and the front is taken by the tracks leaving the chip. What was done: the 1.1 V supply no longer narrows to a 0.2 mm track. The real fix is a different package or parts on the back: the owner's decision (`questions.md`, 28 b) | |
| 2.6 | The unmade connections included the safety lines | The nets every hardware stop runs on are now routed in a pass of their own, before the rest. No test point may stand within 18 mm of the FPGA | **Not yet on the board file:** there `nFAULT` and `USB_ABSENT` are unrouted, and `test_audit.py` fails on them. With the test point moved the safety pass routed all 58 nets, twice (section 6) |
| | (found while doing it) Two parts were both named R33 | One resistor was placed twice. Fixed | KiCad's schematic-against-board comparison |
| | (found while doing it) Two 3.3 V copper areas overlapped with the same priority: the rule check's one error | Different priorities | KiCad's rule check |
| | (found while doing it) A step that keeps the 3.3 V plane 0.6 mm from battery-voltage vias had not run since 2026-11-29 | Runs again: 155 places cleared | printed by `layout.py` |

## 3. The checks

| Audit | What was wrong | What was done |
|---|---|---|
| 3 | "By hand" lines repeated the script's own formula | The lines that guard a pin now look at what is joined to that pin, and the button's levels are solved from every resistor on its wires. Not every older line was rewritten |
| 3 | A PASS line printed a negative resistance | A link must now have a positive length, copper and resistance, or the line fails. The link in question was being measured backwards since the battery pads moved |
| 3 | New blocks had sums and no simulation | Two lessons: 12 (switching on) and 13 (the over-voltage ladder). The regulators are still not simulated |
| 3 | `planted.py` could not show 91 lines able to fail, and takes an hour | **Partly.** A new, fast script, `planted_sums.py`, plants a fault for each of the 36 lines of `blocks.py` (a minute). `test_audit.py` does the same for each audit fix. `planted.py` itself is still out of date for the board's own lines |
| 3 | The documents disagreed with the board | `channel/README.md`, `STATUS.md`, `features.md`, the datasheet log and the firmware notes brought up to date |
| 3 | A week of work not committed | Committed on 2026-12-09 |

## 4. What could not be fixed, and why

1. **One channel or two boards** (audit 4). A decision about the whole
   robot. `questions.md`, 28 a.
2. **The FPGA's package** (audit 2.5). 28 b.
3. **The copper's thickness and the fabricator** (audit 2.3). 28 c.
4. **The surge diode** (audit 1.2). The audit's own fix does not work;
   the ladder replaces it. Whether the gate driver's supply pin should
   move to the 12 V rail is 28 d.

Also still open: `planted.py`. The FPGA's design files were updated for
the renamed Hall signals; `fpga/board/check.py --skip-build` passes, and
the full build was not rerun.

## 5. What the tests do not cover

- Nothing has been built. Every result is a sum, a simulation or a
  measurement of a file.
- The two new lessons use simple models with stated guesses (the time
  the 3.3 V rail takes to come up; a 100 µH example motor).
- The distances asked for in `test_audit.py` are design decisions with
  no standard behind them.

## 6. Where the board file stands (2026-12-09)

**What to take away:** the layout script has every fix above, but the
board file in `channel/kicad/` was routed before four of them, and no
full routing run has finished since.

- **The board file** is from the first full run of 2026-12-06. On it
  `check.py` passes 170 lines and fails 10, and 105 connections are not
  routed. `STATUS.md` has the table.
- **Found on that board, and fixed in the scripts afterwards:**
  - a ground test point at the FPGA's corner blocked `nFAULT` and
    `USB_ABSENT` (`decisions.md`, 35 r);
  - the battery path's own rows of vias narrowed it to 18.6 mm, under
    the 20 mm asked for (35 u);
  - one net had 27 pairs of holes too close (35 t);
  - the router left off every net in a conflict, where one of each pair
    would do (35 s);
  - two loose track ends.
- **The second full run was killed for memory** after two hours of its
  last pass. Three router changes followed (35 v to x), each with a test
  in `tools/router/test_negotiate.py`.
- **The third run stopped with the session, before its last pass.** Its
  first two passes finished: every battery-voltage, gate and safety net
  routed.
- **Not shown by anything:** that the last pass now finishes inside its
  memory, or how many connections it leaves. That takes one full run,
  about 3½ hours.
- **A new part count broke the price estimate;** it is worked again
  (`docs/research/price-estimate.md`): about $4 more a board.
