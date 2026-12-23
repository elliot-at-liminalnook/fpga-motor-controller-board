# The stop board's program

What came out: [BOARDFIRMWARE](../../../../docs/independent-commercial/topics/BOARDFIRMWARE.md). Our own code is MIT. **Never run on hardware.** The emulator is built from the maker's processor model (Apache-2.0); we do not copy it here.

| File | What |
|---|---|
| `fw/stopboard.c`, `.h` | Everything the program decides. One step each 0.5 ms. No heap, no interrupts, no recursion |
| `fw/decide.h` | The two functions that may start, stop and cut. Whole numbers only, so that a solver can read them |
| `fw/board_g474.c`, `g474.ld` | Pins, timers, converters, buses, watchdog of the STM32G474VE |
| `pins.csv` | Each signal, its pin and where that is written. The signals are those of `studies/stopspec/signals.csv` |
| `fw/host.c`, `board.py` | The same source inside the virtual joint, fed with raw readings |
| `build.py` | Compiles for the board. Refuses a recursion and an instruction the emulator would skip |
| `emu/`, `emulate.py` | Our model of the peripherals around the maker's processor model; the comparison |
| `fw/search.c`, `search.py` | Every order of inputs, waiting times shortened |
| `prove.py`, `fetch.sh` | Solver proof with the real times. `fetch.sh` unpacks z3 from the signed Arch archive |
| `flips.py` | One wrong bit in memory, readings or limits; a restart at any moment |
| `injoint.py` | Against the modelled board in the virtual joint |
| `run_all.sh` | Everything again |

Quick check: `independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_boardfirmware`

**Old mistakes** stay in the source behind `SB_OLD_...`, planted ones behind `SB_PLANT_...`. Neither is in the program unless a test asks for it.

**Choices without a source** (ours): converter ranges 66 V, 330 A in total, 6.6 V, 40 V and 20 V, so the board needs dividers and amplifiers with those ranges. Bus number 0x60 for the board, drives 1 to 4. The button must be held for 100 ms and released for 20 ms, and the press is forgotten after 10 s. A drive with nobody asking for its brake goes back to reset after 10 s.

**Clock settings, timer modes and register offsets** follow ST RM0440 Rev 9; the section is named at each line. The angle chip's frame is MA600 Rev 1.0 table 25.

**Confirmation machines** were opened on 2026-12-23 at 18:52 UTC, six machines, for `injoint.py` only. No rule or limit was changed after a look at them. The program had been compared on three development machines before. The virtual joint was not final then (`build/JOINT_READY` missing); `results/injoint.json` holds the hashes of the joint it ran with. If the joint changes, run `run_all.sh joint` again.
