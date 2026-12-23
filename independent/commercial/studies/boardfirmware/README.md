# The stop board's program

What came out: [BOARDFIRMWARE](../../../../docs/independent-commercial/topics/BOARDFIRMWARE.md). Our own code is MIT. **Never run on hardware.** The emulator is built from the maker's processor model (Apache-2.0); we do not copy it here.

| File | What |
|---|---|
| `fw/stopboard.c`, `.h` | Everything the program decides. One step each 0.5 ms. No heap, no interrupts, no recursion |
| `fw/decide.h` | The two functions that may start, stop and cut. Whole numbers only, so that a solver can read them |
| `fw/board_g474.c`, `g474.ld` | Pins, timers, converters, buses, watchdog of the STM32G474VE |
| `pins.csv` | Each signal, its pin and where that is written. The signals are those of `studies/stopspec/signals.csv`, plus the two contacts of the start button |
| `option_bits.csv` | Settings the chip needs before this program can be trusted to start |
| `fw/host.c`, `board.py` | The same source inside the virtual joint, fed with raw readings |
| `build.py` | Compiles for the board. Refuses a recursion and an instruction the emulator would skip |
| `emu/`, `emulate.py` | Our model of the peripherals around the maker's processor model; the comparison |
| `fw/search.c`, `search.py` | Every order of inputs, waiting times shortened |
| `prove.py`, `fetch.sh` | Solver proof with the real times. `prove mutants` changes one place at a time and asks what the rules miss; `not_noticed.json` gives our reason for each change they miss, and `unnoticed.py` asks the solver whether it changes anything. `fetch.sh` unpacks z3 from the signed Arch archive |
| `flips.py` | One wrong bit in memory, readings or limits; a wire that gives way and comes back; a restart at any moment |
| `injoint.py` | Against the modelled board in the virtual joint |
| `run_all.sh` | Everything again |

Quick check: `independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_boardfirmware`

**Old mistakes** stay in the source behind `SB_OLD_...`, planted ones behind `SB_PLANT_...`. Neither is in the program unless a test asks for it. `SB_LATE_CUT` is not a mistake: it is the later supply cut that we tried and did not keep.

**Choices without a source** (ours): converter ranges 66 V, 330 A in total, 6.6 V, 40 V and 20 V, so the board needs dividers and amplifiers with those ranges. Bus number 0x60 for the board, drives 1 to 4. The start button must be held for 100 ms and released for 20 ms while the stop loop is closed, and the press is forgotten after 10 s. A joint in "ready" may be without an angle for 20 ms. A drive with nobody asking for its brake goes back to reset after 10 s.

**Clock settings, timer modes and register offsets** follow ST RM0440 Rev 9; the section is named at each line. The angle chip's frame is MA600 Rev 1.0 table 25.

**Confirmation machines.** `injoint.py` uses seven machines (`confirmation`, 9100 to 9106) with a draw of moments of its own. They were opened on 2026-12-23 from 20:17 to 20:33 UTC, after the last change of the program (19:44 UTC). The six machines of the version before are not used again, because rules changed after them. **The joint is not final yet:** `build/JOINT_READY` did not exist. The hashes of its files are in `results/injoint.json`. When the joint is final, run `run_all.sh joint` again: the same machines will do as a check of the joint, but not as fresh evidence if a rule changes.

**Environment.** `BOARDFIRMWARE_WORK` moves the build folder, for work on a copy.
