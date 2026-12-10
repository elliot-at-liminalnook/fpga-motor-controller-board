# Suggested edits: board/HANDOVER.md, section 3 (lines 1042 to 1366)

Read as an owner new to power electronics and to git. Each item gives the original text, the problem, and suggested text. Nothing was run; line numbers are from the file as read on 2026-12-10.

## 1. Contradiction: section 3 still says the main folder's work is uncommitted (lines 1263-1268, 1336-1356)
- Original (3.8 step 0): "**Commit the main folder's own work first**, in the groups of 3.10 ... which only exist untracked in the main folder today."
- Original (3.10, line 1356): "`board/HANDOVER.md` (this document) is a further untracked file."
- Problem: "Where this stands" (line 25) and 1.0 (line 288) say commit `f89fa19` (15:30) saved all of it in one commit, not in 3.10's groups, and HANDOVER.md is in it. Section 3 never says so.
- Suggested: add a note at the top of 3.8 and 3.10: "**Added after: out of date.** Commit `f89fa19` (15:30) has since saved all of this in one commit, not in these groups, as a state it calls not verified. Step 0 is done except adding `.claude/` to `.gitignore`. The table below shows what that commit holds, by purpose. Still outside git: `board/GUIDE.md`, `board/reviews/fmea-responses-2026-12-10.md`, `.claude/`."

## 2. Contradiction: where the main line is (line 1077-1078)
- Original: "The main line (`mkvi-features-9xjqow`) is at 396fdb4."
- Problem: the main line has moved on to `f89fa19` (lines 25, 288). Readers may take 396fdb4 as current and diff against the wrong commit.
- Suggested: "At 15:15 the main line (`mkvi-features-9xjqow`) was at 396fdb4; it is now at `f89fa19` or later. The comparisons below were made against 396fdb4."

## 3. Stale pointer: the integration list is no longer only in scratch (lines 1146, 1328-1329)
- Original: "**Follow-ups**, from `scratchpad/integration_todo.md`:" and "Then the FPGA integration list in the integration list (Appendix A)"
- Problem: the list is now committed as `fpga/dual/INTEGRATION-TODO.md` (line 30). The second phrase also repeats itself.
- Suggested: "**Follow-ups**, from the integration list (`fpga/dual/INTEGRATION-TODO.md`, also Appendix A):" and "Then the FPGA integration list (`fpga/dual/INTEGRATION-TODO.md`, Appendix A):"

## 4. Unexplained term: LUT4 (lines 1168, 1208, 1310-1313)
- Original: "passes every part: LUT4 18,279 of 23,040 (79 %)"
- Suggested: add to "Words used here": "**LUT4:** the FPGA's basic logic cell, a small look-up table with four inputs. The GW5A-25 has 23,040 of them; how many a design uses is the usual measure of how full the FPGA is. **Place:** the step (done by nextpnr) that gives each piece of logic a cell on the chip; a design that does not place cannot be built."

## 5. Unclear and too long: the fit figures (lines 1310-1315)
- Original: "The last full build was identify's alone, at 18,279 LUT4 by nextpnr's count. `fit.py` counts differently (17,436 of its places for the design that nextpnr counted as 18,028 LUT4), and a trial at 18,759 of `fit.py`'s places did not place (`fpga/dual/fit.py`, lines 13 to 21). The two figures are not on one scale, but the room is small, so **the design may no longer place.**"
- Problem: four numbers on two scales in two sentences; and 5.1 (line 1959) gives 78 % (18,028) while 3.4 gives 79 % (18,279) with no word on why they differ.
- Suggested: "The last full build (identify's branch alone) used 18,279 of 23,040 LUT4 (79 %). The main line before it used 18,028 (78 %, the figure in 5.1). `fit.py` uses its own count, which is not the same scale: it called that 18,028-LUT4 design 17,436, and a trial design it called 18,759 failed to place (`fpga/dual/fit.py`, lines 13 to 21). So by `fit.py`'s count there was room for only about 1,300 more. The merged design adds more than either branch alone, so **it may no longer place.**"

## 6. Number without its condition: the clock margin (line 1169)
- Original: "the 36 MHz clock could run at 74.2 MHz"
- Problem: 3.9's closing paragraph (line 1332-1334) says all timing comes from apicula's open tables, not Gowin's. Without that here, 74.2 MHz reads as a proven margin.
- Suggested: "the 36 MHz clock could run at 74.2 MHz by apicula's timing tables (open tables, not Gowin's; not checked on a real chip)"

## 7. Unexplained term: "balls" and "bank check" (lines 1169, 1206, 1218, 1223)
- Original: "all 42 pins are on their balls"; "checks the placed balls"; "the bank check included"
- Suggested: add to "Words used here": "**Ball:** one of the solder bumps under the FPGA chip, each a pin with a name such as A12. **Bank:** a group of balls that share one supply voltage; the bank check confirms each signal sits in a bank powered at the voltage it needs." Then: "all 42 signals are assigned to the balls the schematic expects".

## 8. Unexplained terms in 3.4: the identify steps (lines 1158-1161)
- Original: "a voltage limit in the RAMP2 step; a time-out in RAMP2, SET2, STEP and ROT1; clearing `waiting` ..."
- Problem: RAMP2, SET2, STEP, ROT1 and `waiting` are state names in `identify.v`, never explained. The sentence carries five fixes in one.
- Suggested: "`identify.v` measures a motor's resistance, inductance and magnet strength in a fixed series of steps (named RAMP2, SET2, STEP, ROT1 and so on in the code). The fixes: (a) a voltage limit in RAMP2; (b) a time-out in RAMP2, SET2, STEP and ROT1, so a step cannot wait forever; (c) the `waiting` flag is cleared when a run is abandoned or restarted; (d) the test current is held to `i_max`, and a start with an out-of-range test current is refused; (e) the results are zeroed when a start is refused."

## 9. Unexplained term: `i_max` (lines 1147-1148, 1159, 1178, 1247, 1256-1257)
- Original: "set the default `i_max` to 66 A"
- Problem: "Words used throughout" explains register 32 but never says `i_max` is its name inside the FPGA.
- Suggested: on first use, "`i_max` (the FPGA's name for register 32, the winding-current limit; 70 A after reset)".

## 10. Unexplained and unsourced: "corner boards" and the 20.5 kΩ / 66 A options (lines 1147-1149)
- Original: "The trip lands below the FPGA's limit on the corner boards. Either use a 20.5 kΩ middle trip resistor (a circuit change) or set the default `i_max` to 66 A. SENSE_LIMIT should be 6.4 A (1271)."
- Problem: "corner boards", "middle trip resistor", SENSE_LIMIT and "1271" are not explained; the 20.5 kΩ figure is by hand only (S2-25, line 919) but that is not said here; and the decision belongs to the owner (4.B, B2), which is not pointed to.
- Suggested: "On the simulated boards whose parts sit at the worst ends of their tolerances ("corner" boards), the hardware trip acts below the FPGA's own limit. Two fixes, an owner decision (4.B, B2): change the middle resistor of the trip divider, 18.7 kΩ, to 20.5 kΩ (trip at about 83.5 A; worked by hand only, not simulated), or lower register 32's default to 66 A. Also: SENSE_LIMIT, the FPGA's limit on how far the three phase currents may fail to sum to zero before it calls a sensor faulty, should be 6.4 A (1271 in FPGA units)."

## 11. Number without its condition: lesson 22's "6.1 % out" and "16 µH motor" (lines 1139-1140, 1151)
- Original: "the 16 µH motor's inductance reading is too noisy; the servo motor's back-EMF constant ... is 6.1 % out on one board"
- Problem: which motors these are, and "out" against what, are not said.
- Suggested: "the inductance reading of the smallest motor (16 µH, `<name from sim/22_tolerances/README.md>`) is too noisy; on one board the measured back-EMF constant of the servo motor (`<name>`) is 6.1 % away from its true value, against a tolerance of `<x>` % (`sim/22_tolerances/README.md`, line `<n>`)."

## 12. Unexplained terms in 3.2: surge diode, base speed, field weakening figure (lines 1101-1102, 1114-1119)
- Original: "a model of the bus surge diode"; "leaves the surge diode holding 66.5 V and losing 23 W. It is rated 5 W."; "'Clear faults' is ignored after a trip above base speed."
- Problem: "surge diode" (a TVS) and "base speed" are new terms; "rated 5 W" has no source or condition (TVS diodes are usually rated for a short pulse, so a steady 23 W against which rating matters).
- Suggested: "the bus surge diode (a TVS, transient-voltage suppressor: a diode that conducts above a set voltage to clamp spikes on the bus)"; "... losing 23 W continuously; its steady rating is 5 W (`<part>` datasheet, page `<n>`)"; "above base speed (the speed at which the motor's back-EMF equals the battery voltage; faster needs field weakening)".

## 13. Unexplained git terms (lines 1077, 1092-1095, 1269, 1279)
- Original: "`git cherry HEAD` marks 2989a89 and b70299a as already applied"; "Three worktrees ... were *locked*"; "an ancestor of HEAD"; "`| git apply -3`"
- Problem: HEAD, ancestor, locked worktree and `git apply -3` are not in either glossary.
- Suggested: add to "Words used here": "**HEAD:** the commit the main folder currently has checked out. **Ancestor:** a commit already in a branch's history, so its changes are already there. **Locked worktree:** one git refuses to remove until it is unlocked; a helper locks its own while it works. **`git apply -3`:** apply a saved set of changes, and where they do not fit cleanly, leave conflict marks for a person to resolve, as a merge would."

## 14. Unexplained build terms in 3.6 (lines 1228-1231)
- Original: "compiled `.o`/`.a` files and two precompiled headers of 86.7 MB each"; "`docs/datasheets`, committed as a *symlink* to the main folder's absolute path."
- Suggested: "files made by compiling (object files `.o`, libraries `.a`, and two precompiled headers of 86.7 MB each: none are source, and all are remade by the build)"; "`docs/datasheets`, committed as a *symlink* (a pointer to another folder, here `/home/.../docs/datasheets` on this machine only; on any other machine it points at nothing, and it would put datasheets, which are kept out of git, back into reach of a commit)."

## 15. Unclear sentence and missing condition: lesson 22's run time (lines 1142-1143, 1321-1322)
- Original: "only 23 of the 60 boards asked for were run (12, 2, 3, 3, 3 for the five motors)" and "(`sim/22_tolerances/run.py`: about 20 minutes for 23 boards, about 25 for `run.py 12` on an idle machine)"
- Problem: "boards" here means simulated boards with randomly drawn part values, not real boards; and "`run.py 12`" is not explained (12 boards? motor 12?). 3.3 says each run took 20 minutes rather than 5, which reads as per board, while 3.9 gives 20 minutes for all 23.
- Suggested: "only 23 of the 60 simulated boards asked for were run (each a copy of the board with part values drawn at random within their tolerances; 12, 2, 3, 3 and 3 for the five motors)" and "(about 20 minutes for the 23 boards run so far on a shared machine; `run.py 12`, which `<runs 12 boards per motor>`, about 25 minutes on an idle machine, `sim/22_tolerances/README.md` lines 62 to 67)". Also make 3.3 say "the whole run took 20 minutes rather than 5" if that is what the README means.
