# w08: merging the five side branches into the main line, and what to re-run afterwards

Written 2026-12-10, about 15:45. Read-only study: nothing in the project folder was changed, built or run.
Every merge below was **tried for real**, but in a throw-away copy of the repository in the scratch folder
(`/tmp/claude-1000/s/375823816851/scratchpad/w08/repo.git`, a bare clone sharing the project's objects) with
`git merge-tree`, which merges text without touching any working folder. No compiler, simulator, Verilator, yosys
or nextpnr was run.

## 1. What the reader should take away

- **All five can come in, in the order lesson 21, lesson 22, identify, protection, top**, and the text merges are
  small: one file with seven conflicts (`sim/14_closed_loop/sim.cpp`, lessons 21 and 22) and two one-hunk
  conflicts (`dual_top.v`, `channel_core.v`, identify against protection). Section 4 gives a resolution for each,
  and the whole merged result already exists as a trial commit in the scratch clone (`refs/trial/d3`).
- **The text merges are not the danger. Eight places where the merged code will compile but behave or test
  wrongly are** (section 5). Three of them would make `make check` fail on their own, whatever the design does:
  `tests/test_channel_core_props.py` checks the *old* current-limit rules that the protection branch changed;
  `tests/test_build_pins.py` runs before `build.py` in the Makefile and exits "not run"; and lessons 21 and 22
  fail on purpose inside the `sim/*/run.py` loop. One is a silent C++ trap in the `sim.cpp` resolution.
- **The merged design will sit right at `fit.py`'s 18,000-place line**: about 18,200 places by estimate counted
  with the module's top (18,000 to 18,400), against 17,436 today and 18,759 seen not to place. `fit.py` itself
  synthesises `dual_top` without the module's top (about 75 places fewer, its docstring; the top branch's
  PLL-reset counter, about 40 places, sits in the module's top too), so its own count should
  be about 18,070 (17,900 to 18,250): it may pass or fail. Only `build.py` can say whether it places.
  Timing should still pass, but the slowest path today runs through exactly the logic protection makes longer.
- **Re-runs, one at a time, take about an hour on an idle machine** (section 8), plus `make check` (well over an
  hour). Run each alone; the machine crashed at 15:08 with several running together.

## 2. Terms used here

- **Branch / worktree / baseline / WIP commit:** as in the handover (`scratchpad/handover/03-branches.md`, "Terms used
  here").
  A *WIP commit* is the helper's half-finished work saved at 15:09; a *baseline commit* is a copy of the main
  folder's uncommitted files taken when the helper started. It is not new work.
- **Merge:** bring a branch across with its history. **Cherry-pick:** bring across one commit's change only.
- **Text conflict:** two branches changed the same lines; git stops and a person combines them.
- **Semantic conflict:** git merges without complaint, but the combined code is wrong: for example a test written
  against the old behaviour, or two changes that each assume the other is absent.
- **Place (yosys count):** one LUT4 (a 4-input logic cell) or one ALU cell (one bit of an adder); `fit.py` counts
  LUT4 + ALU. **nextpnr's LUT4 count** is what `build.py` prints after placing; it is about 600 higher than
  yosys's for the same design (18,028 against 17,436, `board/STATUS.md` FPGA row).
- **Critical path:** the slowest chain of logic between two flip-flops. At 36 MHz it must take under 27.8 ns;
  `build.py` asks for 10 % to spare, so under 25.25 ns (1000 / 39.6).

## 3. What has changed since the handover was written

The handover's step 0 ("commit the main folder's own work first") is done: f89fa19 committed it, including
`fpga/dual/tests/`, `host/`, the reviews and the Makefile. The main line is now **f89fa19**, not 396fdb4.
`git diff 396fdb4 f89fa19 -- fpga/dual/rtl fpga/trial sim/14_closed_loop sim/15_limits sim/16_identify` is empty
(only the Makefile changed among the files that matter here), so the handover's analysis still holds, with
f89fa19 as the base. Checked for each WIP commit: every file it touches is **byte-for-byte the same** in its
parent and in f89fa19, except `board/datasheet-log.md` and `board/reviews/claims-2026-12-10.md` for the top
branch (the claims file in f89fa19 is identical to the WIP's copy, so it adds nothing). So the WIP changes apply
to f89fa19 as their authors wrote them.

`.claude/` (the worktrees) is still untracked and not in `.gitignore`. A `git add -A` during conflict resolution
would add the nine worktrees as embedded repositories. Use `git add <path>` only, or add `.claude/` to
`.gitignore` first (a configuration change: ask the owner).

## 4. Conflicts, file by file (found by trial merge, not forecast)

| Step | Onto | Result | Files |
|---|---|---|---|
| 1. `git merge worktree-agent-a5f06cdf5fdd45424` (lesson 21) | f89fa19 | **clean** | sim.cpp, netlist.py, sim/21_faults/* |
| 2. `git merge worktree-agent-aaabf56e3ba05300d` (lesson 22) | step 1 | **1 file, 7 hunks** | `sim/14_closed_loop/sim.cpp`; `rig.py` merges by itself |
| 3. `git cherry-pick -x b23b4da` (identify) | step 2 | **clean** | identify.v, dual_top.v, can_regs2.v, channel_core.v (comment), sim/16 run.py, 2 new tests |
| 4. `git cherry-pick -x f8a60cf` (protection) | step 3 | **2 files, 1 hunk each** | `fpga/dual/rtl/dual_top.v` line 87; `fpga/dual/rtl/channel_core.v` line 259 |
| 5. top, filtered diff applied with `git apply -3 --index` | step 4 | **clean** (offsets only: datasheet-log −2 lines, can_regs2.v +2) | 15 files, section 6 |

Each of steps 1, 2, 3, 4 and 5 was also tried alone on f89fa19: all clean. The only overlaps are between pairs.
Applying the top WIP commit as a cherry-pick instead of a filtered diff gives one more conflict
(`closed_loop.png`, binary) and would add the build output and the `docs/datasheets` symlink. `docs/datasheets/`
is a real, ignored folder in the main checkout, so checking out a symlink there would fail or replace it.

### 4.1 `sim/14_closed_loop/sim.cpp` (lessons 21 and 22): seven hunks

The resolved file is at `/tmp/claude-1000/s/375823816851/scratchpad/w08/simcpp_resolved.cpp`, made by
`w08/resolve_simcpp.py` from the conflicted file `w08/simcpp_conflict.cpp`. Its braces and brackets balance as both
sides' do (counted; not compiled). Line numbers are in the conflicted file.

| # | Line | Lesson 21 adds | Lesson 22 adds | Resolution |
|---|---|---|---|---|
| 1 | 225 `struct Amp` | `bool stuck` | eight `double`s with defaults (five error figures, three running values `y`, `cm`, `vcm_was`), `bool begun` | `struct Amp { int out, inp, inn, r1, r2, vs; bool stuck = false; double vos = 0, gain = 0, div = 0, cm_dc = 0, cm_ac = 0, y = 0, cm = 0, vcm_was = 0; bool begun = false; };` keeping lesson 22's comment. **`stuck` must come straight after `vs`** (5.1) |
| 2 | 287 `struct Drv` | `double low_for` at the end | `g` becomes `std::array<int, 6>` | both: `... std::array<int, 6> g; ... std::array<int, 6> off_for; double low_for; };` |
| 3 | 302 `drv()` | push `..., {}, 1.0` | looks up `gi` first | lesson 22's `gi` line, then `drvs.push_back({en, dnet(nfault), in, gi, 0, std::deque<...>(...), {}, 1.0});` |
| 4 | 485 rig figures (`G`) | `if (key == "drv_sleep")`, `"vbus_sense_c"`, `"tvs_v"`, `"tvs_r"` | `else if (key == "rail")` | lesson 22's `else if` first (it continues the `supply_r` chain), then lesson 21's four `if`s |
| 5 | 565 log header | `",wdt_ok,count1,count2,itvs\n"` | `.sense` file, `true_peak`, `trip_at` … | lesson 21's header line, then lesson 22's two declaration lines |
| 6 | 633 each step | a `{ ... }` block for the surge diode's current | `if (b.tol.on) for (...) { ... }` | lesson 21's block, **one added `}`**, then lesson 22's loop; the `}` after the hunk closes lesson 22's |
| 7 | 686 encoder | slip, frozen wires, wire A stuck, converter wires stuck | off-centre disc and edge error when `tol.on` | lesson 21's `slip` update line, then lesson 22's count `c` (with its `if (b.tol.on)` block), then `c += slip[ch];`, then lesson 21's `qa`/`qb` and wire faults |

### 4.2 `fpga/dual/rtl/dual_top.v` line 87 (identify against protection)

```diff
-        assign itest_v[16 * n +: 16] = i_test; assign id_v[16 * n +: 16] = id; assign vq_v[16 * n +: 16] = ident_vq;
+        assign itest_v[16 * n +: 16] = ident_i_test; assign imax_v[16 * n +: 16] = i_max; assign id_v[16 * n +: 16] = id; assign vq_v[16 * n +: 16] = ident_vq;
```

`ident_i_test` is protection's clamped test current (declared at line 69 of the merged file); `imax_v` feeds
identify's new `i_max` input (line 49).

### 4.3 `fpga/dual/rtl/channel_core.v` line 259 (comments only)

Take protection's comment block. Identify's first line says identification's currents "bypass the clamp below";
after protection that is no longer true, so it becomes:

```diff
-    // While identify.v works on this channel its currents bypass the clamp below, but identify.v holds its own test
+    // While identify.v works on this channel its currents are clamped below like every other source (id_pick, iq_src), and identify.v holds its own test
     // current to the same i_max (audit 2026-12-10, finding 22). The battery limits (iq_cut) are NOT applied to it.
```

The second line stays true: in the merged file `iq_src = ident_active ? ident_iq : iq_cut16` (line 332).
Resolved copies: `w08/res_channel_core.v`, `w08/res_dual_top.v`. (Those copies, and `refs/trial/d2`, say
"(ident_i_test)" in place of "(id_pick, iq_src)". `ident_i_test` is the clamp on the test-current *setting*
(merged line 278). Identification's own d and q currents are clamped through `id_pick` (line 322) and `iq_src`
(line 332). Use the wording above.)

### 4.4 Files to leave out on purpose

- From protection: `sim/14_closed_loop/closed_loop.png` (keep f89fa19's; lesson 14 redraws it). It applies without
  conflict, so it has to be put back by hand: `git checkout HEAD -- sim/14_closed_loop/closed_loop.png`.
- From top: everything under `fpga/dual/build/` and `sim/14_closed_loop/build/` (74 files, including two 86 MB
  precompiled headers), the `docs/datasheets` symlink, `closed_loop.png`, and `board/reviews/claims-2026-12-10.md`
  (identical to f89fa19's).
- All four baseline commits: `f4737f8` (identify), `bf40f52` (protection), `6a9132b` and `12d633c` (top). None
  of them is new work (section 2).

## 5. Semantic conflicts: merges that are clean but wrong

### 5.1 The `struct Amp` order trap (sim.cpp, step 2)

`amp()` builds each amplifier with a brace list of seven values, the seventh being lesson 21's `false`. The
merge keeps that line from lesson 21 untouched. If the combined struct put `stuck` after lesson 22's doubles,
the `false` would silently set `vos` (the amplifier's offset) to 0 and leave `stuck` at its default: it compiles,
and lesson 21's stuck-amplifier fault would never act. Hence the order in 4.1 row 1. **The test:** lesson 21's
amplifier-stuck case must still give its old figure.

Related, and not a conflict: lesson 21's `if (a.stuck)` is only in the amplifier model used when part errors are
off (`if (!tol.on)` branch). A run with both a stuck amplifier and part errors would ignore the fault. No scenario
does that today. Proposed one-line follow-up: the same `if (a.stuck) { s.src[a.out].v = vs / 2; continue; }` at
the top of the `else` branch.

### 5.2 `tests/test_channel_core_props.py` checks the rules protection replaced (step 4)

This test arrived in f89fa19, after protection's helper started, so that helper never ran it. Read against the
merged `channel_core.v`:

- Two of its planted faults search for text that is gone: #3 `"(iq_cut16 < -iq_lim) ? -iq_lim : iq_cut16;"` (now
  `iq_src`) and #9 `"(fw_w > 17'd32767) ? 16'sd32767 :"` (now held to `fw_cap`). Checked by searching the merged
  file for all 18 planted texts: those two are missing, 16 are found. A missing text is not a failure but a
  refusal: the test prints "not run: the line for planted fault 3 is not in channel_core.v exactly once" and
  exits 2 (lines 1083 to 1085) before it simulates anything. The Makefile counts exit 2 as a failure ("NOT
  RUN"). So the three points below are only seen once the anchors are fixed, or with `--no-planted`.
- Its model of field weakening's floor is `fw_max = min(amps x 198, 32767)` (line 659). Protection holds it to
  `i_max - 1024` (5.2 A under the winding limit) and keeps the old setting until `id_fw` is back at 0 when the
  setting is lowered (`fw_amps`). The test sets `i_max` to 13,903 in every script (`set i_max 13903`, line 207;
  the harness starts it there too, `channel_core_props_harness.cpp` line 216), not to the 13,902 the registers
  take after reset (`can_regs2.v` line 88 in f89fa19, line 100 merged). So the known answer "id_fw with 200 A allowed: -32767" (line 902)
  becomes -(13903 - 1024) = **-12,879** (64.9 A), and the "narrow" step (200 A to 40 A) follows `fw_amps`, not
  `aux`.
- Its current-limit model lets identification bypass the limit (`np.where(ia == 1, iiq, want)`, line 575).
  Protection now limits identification too.
- Protection's `fast` now also needs `turning`: an angle step of 256 or more a period, in 65536ths of an
  electrical turn (merged `channel_core.v` lines 170 and 314 to 319: "78 Hz electrical: 670 rpm with 7 pole
  pairs"). **Checked, and not a problem for reaching `fast`:** the three `s.until("fast", ...)` waits (lines 273,
  284, 354) all run the stand-in encoder at `set rate 2560`, which is 10 counts a period (rate is in 256ths of a
  count, harness line 13). The harness turns counts into angle as count x pairs x 8 (line 56) with 7 pairs (line
  216): a step of 560 a period, over 256. Not checked: `sc_brake`'s later random rates of 100 to 600 (0.4 to 2.3
  counts a period, steps of 21 to 131) now leave `turning`, and so `fast`, low. The brake check reads the
  design's own `fast` (line 741), so it should follow, but that was not traced.

So **expect this test to stop "not run" (exit 2) straight after step 4, and, with `--no-planted`, to FAIL.**
That is a correct result: it is the old rule. Updating it is a change to a check and must be said so in its commit
(section 7, item 9). The new rule is stricter, not weaker.

### 5.3 `tests/test_can_regs2.py`: 8-bit flags, and a stale "fails on purpose" (steps 3 and 5)

- It declares `ident_flags` as 8 bits (line 61) and reads register 27 through mask `0xFF` (line 80). It builds with
  `-Wno-WIDTH` (line 797), so the 9-bit port compiles and **bit 8 ("did not settle") is never tested**.
- Its header (lines 27 to 30) says the "two reads back to back" check fails on purpose. After step 5 (the read
  queue) it passes: the top helper's log `scratchpad/top_audit/canregs_after.txt` ends "PASS (256 s)". The header
  must say it was fixed.

### 5.4 `tests/test_build_pins.py` runs before there is a build (step 5)

It reads `fpga/dual/build/tang25k_pnr.json`, written by `build.py`, and "without them exits 2, not run" (its
docstring). The Makefile's `fpga/dual/tests/test_*.py` loop runs **before** `build.py` and counts exit 2 as a
failure. On a fresh checkout (`fpga/dual/build/` is in `.gitignore`) `make check` therefore stops there. On a
machine with an old build it checks a **stale** placement. Fix: run it right after `build.py` (section 7, item 3).

### 5.5 Lessons 21 and 22 inside `make check` (steps 1 and 2)

`for s in sim/*/run.py ... || exit 1` picks both up. Lesson 21 exits 1 on purpose (8 checks), and `make check`
stops at `sim/21_faults` before lesson 22, 23 and everything after the lessons. Lesson 21's README (line 31)
says it is "**not** in the Makefile", which is wrong. Lesson 22's README does not mention the Makefile at all,
though it too "fails on purpose" (its line 9; 7 failures in the helper's last log, `tol22/final.out`). The handover noted it (3.2); the proposal is section 7, item 4.

### 5.6 A scratch path written into a test (step 4)

`fpga/dual/tests/test_protection_audit.py` line 36:
`BUILD = pathlib.Path("/tmp/claude-1000/s/375823816851/scratchpad/protection_audit")`, the default of `--work`
(line 441). On anyone else's machine it writes into a made-up `/tmp` path; on this one it builds into the folder
holding the helper's own before and after logs. No other merged file has such a path (searched `fpga`, `sim/14`
to `16`, `host`, the Makefile, and both lesson branches).

### 5.7 Status bit 11 is claimed twice (protection against the gate-driver wiring item)

Protection uses status bits 11 to 14 (`fault_drv`, `fault_brake`, `fault_still`, `z_seen`; merged
`channel_core.v` line 429) and leaves only bit 15 free. `fpga/dual/DRV8353.md` section 6 (the `channel_core.v`
part, item 7 and "Status bit 11 is free today", lines 322 to 328) puts `drv_bad` in **bit 11**, and its `run_req`
hunk is written against the pre-protection line. Those hunks must be rewritten after the merge. Protection's own
comment already says how (merged `channel_core.v` lines 344 to 351): `drv_bad` **shares bit 11** with nFAULT
("both say 'the gate driver'": OR it into `fault_drv`'s set line), and **bit 15 is kept** for the stop line read
back (`line_ok`, `sys_ok`, findings 0 and 7). DRV8353.md's own fallback ("use the next free one") would take bit
15 from the stop line, so follow protection's comment. After both, the status word is full: over-temperature and
the speed bound will need a second status register (address 33 or above), a choice for the owner.

### 5.8 Smaller ones

- **Lesson 22's "finished" test ignores bit 8.** `sim/22_tolerances/run.py` line 432 uses
  `not flags & 0b11110`, as lesson 16 did before identify's fix. After step 3, a board whose inductance reading did
  not settle (bit 8) still counts as finished. Bit 8 is a time-out: a wait for the rotor or the current to settle
  gave up after 16,383 ticks, 0.82 s (`identify.v` lines 36 to 37 after step 3). It is **not** the noisy
  inductance figure of lesson 22's finding 2 (the 16 µH motor, one board of twelve at -14.7 %, README line 127):
  that run finishes, with a wrong figure, and bit 8 does not catch it. Lesson 22's counts change after the merge
  only if some board's wait times out. Not checked.
- **The host library.** `host/motorctl/registers.py` line 70 describes register 27 as 8 bits; lines 154 to 173 say
  "bits 15:11 always 0", and `host/tests/test_registers.py` line 164 checks that. After step 4 those bits carry
  faults the host would not show. `host/` is not in the Makefile.
- **build.py's known warnings.** `build.py` (top branch, line 154) accepts only the dedicated-routing warning for
  `enc.a` and `adc.miso_a`, and fails on any other. Protection now puts `enc_z` straight into a flip-flop
  (`zs <= {zs[1:0], enc_z}`). nextpnr might give the same kind of warning for that pin. If it does, `build.py`
  fails, and the warning has to be read and added by name. Not checked: no build was run.
- **`sim/15_limits/README.md` line 159** has the placeholders `PART7A` and `PART7B`. They are filled from the lesson
  15 re-run.
- **`fpga/dual/formal/tang25k-gating/`** (in f89fa19, not in the Makefile) proves the gating in `tang25k_top.v`.
  Top's PLL-reset counter changes that file, so the proof should be run again (`run.sh`). It uses yosys: run it on
  its own.

## 6. The order, with commands

The order is the handover's, kept after the trial: the two finished lessons first (they touch only the simulation
rig), then the three FPGA fixes from best-checked to least, so that when something breaks there are fewer suspects.
Changing it would not remove any conflict: the conflicting pairs are (21, 22) and (identify, protection) whichever
goes first. Run only the quick checkpoint listed after each step. The heavy re-runs come at the end (section 8).

0. **Before anything:** copy `/tmp/claude-1000/s/375823816851/scratchpad/dl_ug714/UG714E.pdf` (2.0 MB, present at
   15:39) to `docs/datasheets/gowin_ug714e.pdf` **before a reboot clears scratch**. It is a maker's datasheet, so
   this needs no permission. The WIP's datasheet-log row says it is "fetched into a helper's scratch"; correct that
   row in step 5. Optional checkpoint **C0**: lesson 14 at f89fa19 alone (2.5 min). No run of lesson 14 against
   f89fa19's `circuit.py` (393 lines changed by the audit) was found: the latest, `top_audit/lesson14_after.txt`, used
   the 14:17 copy. Known answer: 41 PASS, 0 FAIL.
1. `git merge --no-ff worktree-agent-a5f06cdf5fdd45424` (clean).
2. `git merge --no-ff worktree-agent-aaabf56e3ba05300d`; resolve `sim.cpp` as 4.1 (or copy
   `w08/simcpp_resolved.cpp` after reading it); `git add sim/14_closed_loop/sim.cpp`; commit.
   **Checkpoint C1:** lesson 14 (2.5 min). Known answer: 41 PASS, 0 FAIL, and the same printed figures as C0 (lesson
   22's helper reports byte-for-byte equal output with its models off; lesson 21's reports 41 PASS).
3. `git cherry-pick -x b23b4da` (clean). **Checkpoint:** `fpga/dual/tests/test_identify_audit.py` (about half a
   minute). Known answer: every line PASS, ending "All passed." (`scratchpad/identify_audit/after.txt`: 19 PASS).
4. `git cherry-pick -x f8a60cf`; resolve 4.2 and 4.3; `git checkout HEAD -- sim/14_closed_loop/closed_loop.png`;
   commit. **Checkpoint:** `test_protection_audit.py --work <a folder under fpga/dual/build/>` ("a few minutes").
   Known answer: "PASS: 0 failing case(s)" (`scratchpad/protection_audit/after.txt`, 27 PASS). Then
   `test_channel_core_props.py`, **expected to stop "not run" (exit 2) on planted fault 3**, and with
   `--no-planted` to FAIL, as in 5.2. That reproduces the semantic conflict before it is fixed (the project's
   rule). Then apply item 9 of section 7 and re-run until it passes.
5. `git diff 12d633c ca6150a -- . ':!fpga/dual/build' ':!sim/14_closed_loop/build' ':!docs/datasheets' ':!sim/14_closed_loop/closed_loop.png' ':!board/reviews/claims-2026-12-10.md' | git apply -3 --index`;
   commit. The same filtered diff is saved as `w08/top.patch`.
   **Checkpoint:** `test_ads7038_filter_change.py` (known: 8 PASS, `top_audit/f24_after.txt`), `test_pll_reset.py`
   (known: 7 PASS, `f25_after.txt`).

Commit messages say "unverified until the re-runs of w08 section 8". Nothing is pushed as done before then.

## 7. Proposed changes beyond the merge (none applied)

1. **dual_top.v, channel_core.v, sim.cpp**: the resolutions of section 4.
2. **`fpga/dual/tests/test_protection_audit.py` line 36:**
   ```diff
   -BUILD = pathlib.Path("/tmp/claude-1000/s/375823816851/scratchpad/protection_audit")
   +BUILD = ROOT / "fpga" / "dual" / "build" / "protection_audit"      # out of git (.gitignore: fpga/dual/build/)
   ```
3. **Makefile: `test_build_pins.py` after `build.py`:**
   ```diff
   -	@for s in fpga/dual/tests/test_*.py; do echo "== $$s"; python3 $$s; rc=$$?; \
   +	@for s in $$(ls fpga/dual/tests/test_*.py | grep -v test_build_pins); do echo "== $$s"; python3 $$s; rc=$$?; \
   @@ after the build.py line
   +	@echo "== fpga/dual/tests/test_build_pins.py (build.py part 4's pin check, shown able to fail, on the build just made)"; python3 fpga/dual/tests/test_build_pins.py || exit 1
   ```
   Exit 2 ("not run") still fails through `|| exit 1`. Nothing is skipped; it moves.
4. **Makefile: the lesson loop.** Proposed: run every lesson, then fail at the end of the loop, naming the failed ones:
   ```diff
   -	@for s in sim/*/run.py; do echo "== $$s"; python3 $$s || exit 1; done
   +	@bad=""; for s in sim/*/run.py; do echo "== $$s"; python3 $$s || bad="$$bad $$s"; done; \
   +	  if [ -n "$$bad" ]; then echo "FAIL:$$bad (lessons 21 and 22 fail on purpose until their findings are fixed: see their READMEs)"; exit 1; fi
   ```
   This weakens nothing: `make check` stays red while lessons 21 and 22 fail, and every lesson now runs instead
   of stopping at the first. It does mean nothing after the lessons runs until those findings are fixed. The other
   way is to list the two by name as "known failing" and carry on. **That would weaken a check: the owner's
   choice**, stated as such (CLAUDE.md). Either way, correct "not in the Makefile" in lesson 21's README (line 31)
   and add a line on it to lesson 22's, which says nothing about the Makefile.
5. **`fpga/dual/tests/test_can_regs2.py`:** `("ident_flags", 8)` → `9` (line 61); `27: ("ident_flags", 0xFF)` →
   `0x1FF` (line 80); lines 27 to 30 rewritten: "Failed until 2026-12-10 … fixed by can_regs2.v's one-deep read
   queue (its header, 'ONE READ MAY WAIT')". These make the check stricter.
6. **`sim/22_tolerances/run.py` line 432:** `not flags & 0b11110` → `not flags & 0b1_0001_1110`, with comment
   "bit 8: did not settle (identify.v, 2026-12-10)"; line 620 prints `flags & 0x1FF` as 9 bits. Stricter.
7. **`host/motorctl/registers.py`:** register 27 text gains "8 did not settle"; `Status` gains `fault_drv` (11),
   `fault_brake` (12), `fault_still` (13), `z_seen` (14), and `unused = raw >> 15`.
   `host/tests/test_registers.py` line 164 then checks `0x8000`. That is a change to a check, made to follow the
   design.
8. **`.gitignore`: `.claude/`.** Configuration change: ask the owner.
9. **`fpga/dual/tests/test_channel_core_props.py`, to the new rules:**
   - `fw_max(a8)` → `fw_max(a8, imax)`: `cap = 0 if imax < 1024 else imax - 1024` (`imax < 0` counts as 0), then
     `min(a8 * 198, cap)`. The harness logs `fw_amps` (add `R(fw_amps)`) and the model uses it in place of
     `aux >> 8`.
   - Known answer line 902: `-32767` → `-12879`, text "200 x 198 = 39600, held at i_max - 1024 = 13903 - 1024 =
     12879: 64.9 A" (the test's own `i_max`, line 207).
   - `limit_model`: identification's current goes through the same clamp
     (`src = np.where(ia == 1, iiq, cut16)`, then the clamp).
   - Planted #3 anchor: `"(iq_src < -iq_lim) ? -iq_lim : iq_src;"`. Planted #9 becomes "field weakening is not held
     under the winding limit", anchor `"(fw_w > {1'b0, fw_cap}) ? $signed(fw_cap) :"`.
   - The `turning` concern of 5.2 does not hold for the waits on `fast` (all at 10 counts a period). Read the
     brake check against `sc_brake`'s slow random rates before calling the update done.
   These change a check to follow a design change. The commit and the test's header must say so.
10. **`sim.cpp`**: the `stuck` line in the part-error branch (5.1). Optional.
11. **`fpga/dual/DRV8353.md` section 6**: `drv_bad` joined to `fault_drv` on bit 11, as protection's comment says
    (5.7), with bit 15 left for the stop line; the `run_req` hunk
    rewritten against the merged line (`run_req && (nf2 || run) && !t2 && !tripped && adc_ready && mul_ok && !halt
    && drv_ok`). Note that protection already left `wire drv_ok = 1'b1;` and `wire line_ok = 1'b1;` in
    `channel_core.v` as the hooks for the gate-driver and `sys_ok` items.

## 8. Re-runs after the merge: one at a time, in this order

Machine: 16 cores, 30 GB (`nproc`, `free -g` at 15:40; 13 GB available then). Many of these use most of it alone:
`test_protection_audit` (`-j 8` and a pool the size of the CPU count), `test_safety` (16 processes), the lesson 14
rig (Verilator `-j 8 -O3`), lessons 15 and 16 (5 to 6 threads each, all sharing `sim/14_closed_loop/build/`, so two
lessons at once would also overwrite each other's simulator). **Nothing else runs alongside.** Stop at the first
unexpected result.

| # | Run | Time (idle) | Source of the time | Known answer |
|---|---|---|---|---|
| 1 | `tests/test_identify_audit.py` | ~0.5 min | its docstring | all PASS (19) |
| 2 | `tests/test_protection_audit.py --work fpga/dual/build/pa` | a few min | its docstring | "PASS: 0 failing case(s)" (27) |
| 3 | `tests/test_channel_core_props.py` | 1 to 2 min | its docstring | "not run" (exit 2) before item 9, FAIL with `--no-planted`; PASS after |
| 4 | `tests/test_motion.py`, then `fpga/dual/test_motion.py` | ~2 min, short | docstring; none stated | PASS (protection changed both) |
| 5 | `tests/test_safety.py` | ~1 min | docstring | PASS; it sees the count that stops at 15 (`SAT_LINE`, line 115) |
| 6 | `tests/test_ads7038_filter_change.py`, `tests/test_pll_reset.py` | under 1 min each (estimate, not stated) | — | 8 and 7 PASS |
| 7 | `tests/test_can_regs2.py` (after item 5) | ~4.5 min | 256 s logged, busy machine | PASS, "b2b_reads" answered |
| 8 | `tests/test_can_fd.py`, `test_tang25k_top.py`, `test_drv8353_cfg.py`, `test_pwm3_deadtime.py`, `test_quad_enc_adc.py` | ~2 min + not stated | docstrings | PASS, as at f89fa19 (the merge does not touch their modules, except the PLL reset for `test_tang25k_top`) |
| 9 | `fpga/dual/test_cst.py`, `fpga/dual/test_mul_dsp.py` | ~25 s, ~1 min | docstrings | PASS; the bank check now runs (UG985 is in `docs/datasheets`) |
| 10 | `fpga/dual/fit.py` | under 1 min (43.7 s logged for an older design, `scratchpad/fit0.txt`) | — | **at its 18,000 line, either side**: about 18,070 by its own count, which leaves out the module's top (section 9). A FAIL is a finding, not a limit to raise |
| 11 | `fpga/dual/build.py` | ~5 min | its docstring | places, 36 MHz with ≥ +10 %; see section 9 |
| 12 | `tests/test_build_pins.py` (then `--full`, a few minutes) | seconds | docstring | every planted case caught |
| 13 | lesson 14 `sim/14_closed_loop/run.py` | ~2.5 min | README line 14 | 41 PASS (before) |
| 14 | lesson 15 `sim/15_limits/run.py` | ~3 min (10 busy) | README line 8; log times 14:48 → 14:58 | 38 PASS + part 7: 5 more report lines, none in a loop: **43**. Fill PART7A/B |
| 15 | lesson 16 `sim/16_identify/run.py` | 6 to 10 min | run.py line 73, README line 7 | 50 PASS |
| 16 | lesson 21 `sim/21_faults/run.py` | 5 to 8 min (11 busy) | README line 28; commit 2175c2e ("11 minutes with the machine busy") | 42 PASS, 8 FAIL before. **Expect fewer failures**: protection gates `fast` with `nf2 && !t2 && !tripped`, which is the integration list's own fix for finding 4 ("clear ignored after a trip above base speed"). Update its README from the result. `FAULTS_REUSE=1` re-checks in 12 s |
| 17 | lesson 22 `sim/22_tolerances/run.py` (after item 6) | ~5 min idle for 23 boards (20 busy); `run.py 12` ~25 min | README lines 62 to 67 | 7 deliberate failures before; may move (5.8; protection's `C_LATE` 27 → 10 and the identify-current clamp) |
| 18 | `formal/tang25k-gating/run.sh` | not stated | — | proof holds with the PLL reset counter |
| 19 | `host/tests/run_all.py` (after item 7) | not stated | — | PASS |
| 20 | `make check` | well over an hour (it includes `build.py` 5 min, `planted.py` about 12 min, all lessons) | Makefile echo lines | fails at the lesson loop while 21 and 22 fail (item 4). Past that, it would stop at the `board/*/check.py` loop: `board/STATUS.md` says `board/dual/check.py` exits 1 today (the two-channel board's table, "Checked by" row), and its 2026-12-09 section says `make check` stops at `board/channel/check.py`, which the loop runs first |

Rows 1 to 17 add up to roughly 50 to 60 minutes on an idle machine, perhaps twice that on a busy one.

**Where a failure points.** C0/C1 separate "the rig merge broke lesson 14" from "the FPGA fixes changed it". If
lesson 14, 15 or 16 changes in rows 13 to 15, the suspects are steps 3 to 5. Bisect by re-running lesson 14 on the
commits of steps 3 and 4 (2.5 min each, three runs at most).

## 9. Fit and timing (estimates from logged figures; nothing synthesised)

| | Count | Source |
|---|---|---|
| f89fa19 (= 396fdb4 RTL), with the module's top | 17,436 places (yosys); nextpnr 18,028 LUT4 | `fit.py` docstring; `board/STATUS.md` |
| identify alone | nextpnr 18,279 LUT4: **+251** (and ALU 7,154 → 7,210) | `scratchpad/identify_audit/build.txt` line 7; the "before" build `top_audit/f30_before_oldbuild_swapped.txt` |
| top alone | 17,514 places: **+78** (read queue, PLL reset counter, ADS7038 skip) | `scratchpad/top_audit/test_cst_after.txt` line 15 |
| protection alone | **not measured.** Hand count from its diff: about +170 a channel in `channel_core.v` (the `i_test` clamp ~32, `i_cap` 16, `fw_amps` and its compare ~16, `fw_cap` ~24, wider `fw_max` compare ~11, the `aid` mux 18, the 2 s counter and compare ~26, faults, Z edge and stall ~20, the rest small) and ~40 a channel in `motion.v` (the `dir` negation and the sum's remainder). About **+420 in all, perhaps 250 to 600** | this study |
| **merged** | 17,436 + 251 + 78 + 420 ≈ **18,185** (18,015 to 18,365), with the module's top | arithmetic; assumes nextpnr's delta for identify is close to yosys's (not checked) |
| **merged, as `fit.py` counts it** | about 18,185 − 75 (the module's top, which `fit.py` does not synthesise: it reads `dual_top` only, docstring and `FILES`) − about 40 (top's 21-bit PLL-reset counter is in `tang25k_top.v`, so `fit.py` does not see it; hand count) ≈ **18,070** (17,900 to 18,250) | arithmetic |

- `fit.py`'s line is 18,000 (a design decision, no reference), applied to its own count without the module's
  top. The merge lands at that line: it may pass or fail it. 18,759 was seen
  **not** to place, which leaves 400 to 750 places of the "about 1,300" left today. The wiring items still to come
  (the gate-driver writer alone: 106 places, `DRV8353.md` section 1) have to fit in that. **Measure after the
  merge, before starting any of them.**
- **Timing.** The slowest path at 36 MHz runs from `regs.i_max` to `core.iq_paced`: 15.3 ns (44 cells; f89fa19's
  RTL, `f30_before_oldbuild_swapped.txt`) and 13.5 ns (45 cells; identify's build). Protection adds to exactly that
  path: `i_cap` (one level), the 17-bit comparison `aid_raw > i_cap` and the `aid` choice. That is 2 to about 19
  cells in series. At the logged average of 0.30 ns a cell ((8.5 + 4.9) / 45), the path becomes 14 to 21 ns: 48 to
  71 MHz, against the 39.6 MHz `build.py` asks for (25.25 ns). **Expected to pass, with as little as 4 ns to
  spare.** If it does not: register `iq_lim` one clock. The limit changes only when the host writes `i_max` or the d
  current moves, so one clock of delay costs nothing. The delay figures are apicula's, not Gowin's (`build.py`
  docstring).

## 10. Risks, and how this merge meets the other wiring items

- **Every other wiring item touches the files the merge rewrites** (`channel_core.v`, 135 lines added and 30 removed; `dual_top.v`;
  `tang25k_top.v`; `ads7038_link.v`; `can_regs2.v`; `identify.v`; `sim.cpp`'s `Drv`). Do them after the merge, never
  in parallel with it. Line numbers quoted in `scratchpad/integration_todo.md` and `DRV8353.md` (for example
  "channel_core.v ~271") will all have moved.
- **Already done, or partly, by the merge:**
  - Lesson 21's "clear ignored after trip above base speed" `.fast(fast && !t2 && nf2)`: protection's `fast`
    includes it.
  - Lesson 21's "encoder-loss detection": protection's `fault_still` catches a rotor that does not turn while
    holding current, after `N_LONG` = 2 s (marked PLACEHOLDER).
  - "Held-current fold-back … or time limit": protection's 2 s bound on the braking hold and the stall, also the
    placeholder.
  Overlapping, not finished: decide the numbers once, in one place.
- **Hooks left by protection:** `line_ok` (for `sys_ok`) and `drv_ok` (for `drv8353_cfg.v`) are tied to 1 in
  `channel_core.v`; `halt` already stops the bridge with no ramp. The `sys_ok` item also has to leave `make_cst.py`'s
  `PENDING` list (top branch, claims finding 40) and get a pull-**down** (FMEA H23).
- **Status register full** after `drv_bad` (5.7).
- **The ADS7038 calibration bit** (lesson 22 follow-up) edits `ads7038_link.v`, which top changes: after step 5.
  **The 16 µH motor needing more steps** edits `identify.v`: after step 3. Bit 8 does not report that error (5.8): bit 8 is a time-out.
- **Lesson 22's `i_max` 66 A default** would move protection's field-weakening cap to 66 - 5.2 = 60.8 A. That is
  just above lesson 21's 60 A of field weakening (60 x 198 = 11,880 against 13,107 - 1,024 = 12,083; 66 A = 66 / 165 x 32768 = 13,107). Re-check
  lessons 15 and 21 if it is taken. (Lesson 22's README line 123 says to change the default "in
  `channel_core.v`"; the reset value is in `can_regs2.v`, `i_max <= 16'sd13902`, line 100 merged.)
- **Protection is the least-checked of the three** (no lesson 14, 16 or build log on its branch; lesson 15 part 7
  unfinished), and it is the largest and sits on the critical path. If the re-runs go badly, it is the first suspect.
- **The worktrees stay.** Cherry-picking does not need them unlocked. Removing them deletes folders: ask the owner.

## 11. What this study does not cover

- Nothing was compiled. The `sim.cpp` resolution was checked only for balanced braces and by reading; the RTL
  resolutions only by reading. `git merge-tree` finds text conflicts only.
- Protection's size is a hand count, not a synthesis. The timing estimate uses an average delay per cell taken
  from one log.
- The scenario speeds in `test_channel_core_props.py` were read at review: the waits on `fast` are safe; how its
  brake check meets the slow random rates of `sc_brake` was not traced (5.2, `turning`).
- What each WIP fixes was not re-checked against the audit's findings line by line. The helpers' logs were taken as
  they stand, and none was re-run after the crash.
- Lesson 14 has not been seen run against f89fa19's `circuit.py`; C0 is there to find out.
- Trial artefacts, for whoever does the merge: `w08/repo.git` refs `trial/m1` (lesson 21), `trial/m2` (+22,
  resolved), `trial/d1` (+identify), `trial/d2` (+protection, resolved, png kept), `trial/d3` (+top, filtered).
  `git diff f89fa19 trial/d3` is 41 files, +5,154 −239. Fetching from that clone into the project would write to
  the project's `.git`, so it is left for the merge itself.

## Reviewed (2026-12-10, a second pass; read-only, nothing built or run)

Checked against the sources: the trial merges (redone with `git merge-tree` in the scratch clone: step 1 clean,
step 2 seven hunks in `sim.cpp`), `refs/trial/m2` equal to `w08/simcpp_resolved.cpp`, the RTL conflicts and
`refs/trial/d2`, every WIP file against f89fa19, the logs quoted (27, 19, 8, 7, 41 and 38 PASS; 256 s; 7
lesson 22 failures), `fit.py`, `build.py`, the Makefile, `STATUS.md`, the tests' line numbers, and the timing
arithmetic. Most of it holds. Corrected:

1. **5.2, planted texts:** a missing anchor makes the test print "not run" and exit 2 before any simulation (lines
   1083 to 1085), not report a failure. Step 4's checkpoint and section 8 row 3 changed to match.
2. **5.2 and 7.9, known answer:** the test sets `i_max` to 13,903 (line 207; harness line 216), not the reset
   13,902, so the new floor is -12,879, not -12,878.
3. **5.2, `turning`:** no longer "assumed" or "not checked". `turn`'s unit is stated in `channel_core.v` (line
   170, and the 670 rpm figure at lines 314 to 319). All three waits on `fast` run at 10 counts a period, a step
   of 560, so they still reach it. 7.9 and section 11 updated.
4. **5.7 and 7.11, status bits:** protection's own comment (merged `channel_core.v` lines 344 to 351) puts
   `drv_bad` on bit 11 with `fault_drv` and keeps bit 15 for the stop line (`sys_ok`). The study had proposed bit
   15 for `drv_bad`, and a second register for `sys_ok`. The DRV8353.md location is now given exactly; it has no
   section called "the status word".
5. **5.8 and section 10, identify's bit 8:** it is a 0.82 s time-out (`identify.v` lines 36 to 37), not the
   noisy inductance of lesson 22's finding 2. The claim that lesson 22's figures "may change" because of it is
   withdrawn.
6. **5.5 and 7.4:** only lesson 21's README says "not in the Makefile" (line 31). Lesson 22's does not mention
   it.
7. **Sections 1, 8 and 9, fit:** `fit.py` synthesises `dual_top` without `tang25k_top.v` (its `FILES` and
   docstring), but 17,436 and the 18,185 estimate include it. As `fit.py` counts it, the estimate is about
   18,070 (17,900 to 18,250): at the 18,000 line, not "most likely" over it.
8. **5.3:** `-Wno-WIDTH` is on line 797, not 799.
9. **4.4:** there are four baseline commits (top has two: `6a9132b`, `12d633c`), not three.
10. **Section 8 row 16:** "664 s logged" had no log behind it; the source is README line 28 and commit 2175c2e.
    **Row 20:** the `board/*/check.py` loop runs `board/channel/check.py` before `board/dual/check.py`, and
    STATUS.md says each stops `make check`.
11. **Section 10:** `channel_core.v` gains 135 lines and loses 30 (it is not "+165"). Also noted: lesson 22's
    README puts `i_max`'s default in the wrong file.
12. **4.3:** the proposed comment pointed at `ident_i_test`, the clamp on the test-current setting. It now names
    `id_pick` and `iq_src`. The resolved copies in `w08/` and `refs/trial/d2` still carry the old wording.
13. Small ones: 4.1 row 1 (three of lesson 22's eight doubles are running values, not error figures). Row 7
    (lesson 21's `slip` update line comes first). Section 2 (the handover's terms are in "Terms used here",
    not 3.1).

Not re-checked: the protection size hand count (+420), the machine figures at 15:40, the helpers' C1 claims, and
step 5's offsets. The reviewer made one slip in method. The first `git merge-tree --write-tree` calls (three) were run in
the project's own repository, not the scratch clone. They wrote a few unreferenced tree and blob objects into its
`.git/objects`.
They change no branch, file or index, and `git gc` will remove them.
