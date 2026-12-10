# Suggested edits: board/HANDOVER.md section 7 (read as an owner new to power electronics)

Read-only review. Nothing in the project was edited or run. Line numbers are those of board/HANDOVER.md as read on 2026-12-10.

1. **Unexplained term: Makefile target, exit code** (7.1, line 2718-2720)
   - Original: "`make check` is one Makefile target (`Makefile`, target `check`). ... exits 1 if any line fails. **The target stops at the first script that exits non-zero**"
   - Suggested: "`make check` is one named recipe (a "target") in the file `Makefile`. ... Each script ends with a number, its exit code: 0 means every line passed, 1 means at least one failed, 2 means it could not run. **`make check` stops at the first script whose exit code is not 0**"

2. **Contradiction with the stop rule: which script stops `make check` first** (7.1, lines 2743-2744 and 2765-2766)
   - Original: "If it still fails, **`make check` stops here**, before any `dual.py` ..." and later "On today's files that is no later than `fpga/dual/tests/test_can_regs2.py` (row 3 of the table above)"
   - Suggested: "On today's files it stops at row 1 if `sim/baseline_vesc6/run.py` still fails (not re-checked), and otherwise at row 3, `fpga/dual/tests/test_can_regs2.py`, which fails on purpose. Either way it never reaches `bom.py`, `build.py` or the board checks."

3. **Unclear phrase: "unchanged" counts from KiCad's rule check** (7.1, line 2741-2742)
   - Original: "four "unchanged" counts from KiCad's rule check no longer matched the recorded ones"
   - Suggested: "the script records how many errors KiCad's design rule check (DRC: KiCad's automatic test of spacing and connections) should find on the reference board. On 2026-12-09 four of those counts came out different from the recorded numbers"

4. **Unexplained shorthand: "entry 42", "part 12"** (7.1, lines 2759-2761)
   - Original: "Four of the fails are new checks from entry 42. Two come from part 12, the layout"
   - Suggested: "Four of the fails are new checks added under entry 42 of `board/decisions.md`. Two come from part 12 of `check.py`, which checks the layout"

5. **Unexplained terms: schematic parity, unrouted connections** (7.1, line 2761)
   - Original: "rule-check errors, schematic parity, unrouted connections"
   - Suggested: "rule-check errors, parts or wires on the board that do not match the schematic ("schematic parity"), and connections not yet drawn as copper ("unrouted")"

6. **Unexplained term: proof by temporal induction** (7.1, line 2777)
   - Original: "a proof by temporal induction (yosys `sat -tempinduct`) that the pins are held while the PLL is not locked"
   - Suggested: "a mathematical proof, not a simulation, that the FPGA holds its output pins safe while its clock multiplier (PLL) has not yet settled ("locked"). It uses yosys's `sat -tempinduct`, which shows the property holds at start and stays true from each clock tick to the next"

7. **Unexplained shorthand in a source: "36 s"** (7.2, lines 2793 and 2798)
   - Original: "(`board/decisions.md` 36 s; 38, "Tools used for this")"
   - Suggested: "(`board/decisions.md` entry 36, item s; entry 38, "Tools used for this")"

8. **Unexplained terms: PATH, LD_LIBRARY_PATH, virtual environment, synthesis, place and route** (7.2, lines 2794-2810)
   - Original: "**Each script finds its tool on `PATH` first and in `~/.local/opt` second.**" ... "**`LD_LIBRARY_PATH`.** The scripts set it themselves."
   - Suggested: "**Each script looks for its tool first in the folders the shell normally searches for programs (`PATH`) and then in `~/.local/opt`.**" ... "**`LD_LIBRARY_PATH`** is the list of extra folders where a program looks for the shared libraries it needs. The scripts set it themselves." Also add on first use: "synthesis (turning Verilog into a list of logic blocks)", "place and route (choosing where each block sits in the chip and how they are wired)", "virtual environment (a private Python install for one project)".

9. **Unexplained number: 41/38/50 passes** (7.4, line 2860)
   - Original: "Lesson 21 records 41/38/50 passes with its changed rig"
   - Suggested: "With lesson 21's changes to the rig, lessons 14, 15 and 16 record 41, 38 and 50 PASS lines (lesson 21 README, "Changes to lesson 14's rig"). Compare with the main checkout's counts after merging." (Confirm the order 14/15/16 against the README before using.)

10. **Sentence unclear: cause of the crash** (7.5, lines 2869-2870)
   - Original: "Memory and cores used by too many parallel jobs is the likely cause, **not a measured one**."
   - Suggested: "The likely cause is too many jobs at once running out of memory or overloading the processor. **That is a guess; nothing was measured.**"

11. **Number without its condition: lesson 21 and 22 run times** (7.5, lines 2880-2881)
   - Original: "5 to 8 min on 16 free cores; 11 min measured busy" and "5 min alone; 20 min when shared"
   - Suggested: "5 to 8 min when nothing else is running (16 cores free); 11 min measured once while other jobs were running (README line 28)" and "5 min when it is the only job; 20 min when other jobs share the machine; all 60 boards about 25 min (README lines 64-66)"

12. **Reference to a claim the document does not make** (7.5, lines 2888-2889)
   - Original: ""Several GB" for a Verilator run is **not recorded anywhere** read for this note."
   - Suggested: "How much memory one Verilator run uses is **not recorded anywhere** read for this note. Measure it before relying on any figure (for example `/usr/bin/time -v` on one run, alone)." (Or say where the "several GB" figure was claimed.)

13. **Contradiction with the glossary: "WIP branch"** (7.6, lines 2906-2913)
   - Original: "In short, diff each WIP branch from its own baseline commit" (the table then lists lessons 21 and 22)
   - Suggested: "In short, diff each helper branch from the commit it started from, not from `396fdb4`. (Only the last three are WIP branches; lessons 21 and 22 are finished, section 3.1.)" Also explain on first use: "three-dot diff (`A...B`: only the changes made on B since it split from A)" and "`locked` (git's mark that stops a worktree folder being removed)".

14. **Number without its condition: the wire shortfall** (7.7, lines 2934-2935)
   - Original: "where the wire shortfall goes from 1.9-2.4 times down to 1.1 times"
   - Suggested: "where the reviewer said the wire pads were too small by 1.9 to 2.4 times for the rated current, and the verifier, rechecking against the maker's drawing, found 1.1 times"  (confirm wording against `board/reviews/footprints-2026-12-10.md` §1)

15. **Numbers that do not add up: commit counts** (7.8, lines 2981 and 2995-2996)
   - Original: "From `git log` (49 commits): ... 30 commits say Fable 5.2, 17 say Opus 5.5."
   - Suggested: "From `git log` (49 commits on 2026-12-10, at commit `927fb46` or whichever was read): ... 30 say Fable 5.2, 17 say Opus 5.5, and the other 2 have no such line." (30 + 17 = 47, so two commits are unaccounted for; check and state what they say.)
