# w05 restart fixes: run into a turning motor, take 'clear faults' after a trip, answer TRIP with a stop

Wiring plan, written 2026-12-10. **Nothing here was applied, built or simulated.** The machine crashed under
load today, so this was done by reading. Arithmetic was done in single lines of python, and the gate driver's
datasheet was re-read with pdftotext for the citations in section 5.

Sources read: `fpga/dual/rtl/channel_core.v` (326 lines, as on branch `mkvi-features-9xjqow`),
`fpga/trial/rtl/safety.v`, `fpga/trial/rtl/pwm3.v`, `fpga/trial/rtl/quad_enc.v`, `fpga/dual/rtl/foc_core2.v`,
`fpga/dual/rtl/can_regs2.v`, `fpga/dual/DRV8353.md` section 6, `fpga/dual/README.md`, `fpga/dual/fit.py`,
`fpga/dual/build/report.txt`, `fpga/dual/tests/test_channel_core_props.py`, `fpga/dual/tests/test_safety.py`,
`board/reviews/fmea-2026-12-10.md` (H13), `board/reviews/audit-2026-12-10.md` (findings 3 and 8), and lesson 21
(`git show worktree-agent-a5f06cdf5fdd45424:sim/21_faults/{README.md,run.py,scenarios.py}`). Lesson 21 did not
change `channel_core.v`, but its branch starts from commit 8d0393e, two commits behind this branch. Its runs used
the `channel_core.v` of that commit (311 lines: no `mul_ok`, no `angle_s`), where the zero measurement's line is
271 ("around line 270" in its README). In the file as it is now that line is 284. Its results must be re-run on
the current RTL after the merge in any case.

## 1. What to take away

- There are three faults. All three are in how the FPGA starts again after something has stopped it.
- **Fix C** stops the zero-current measurement from shorting a motor that is still turning. Lesson 21 found
  that 'run' into a turning motor ends in the 80 A trip within 60 µs.
- **Fix D, together with FMEA H13,** sends the FPGA straight to *off* when the board's trip latch is set, and
  the FPGA also takes its own six gate commands low. Today the FPGA ramps its targets down instead, and while it
  ramps it ignores 'clear faults'. Above base speed it holds the ramp until the motor has coasted below base
  speed (lesson 21, finding 4), and for ever if nothing slows the motor or no current can flow (audit 3).
- Each change is a few lines, in `channel_core.v` and `safety.v`. It costs about 20 to 90 of the roughly 560
  places left (section 4). Two existing tests must change in the same commit, or `make check` stops with
  "not run" (section 3.3).
- **The main risk is a restart above base speed.** The answer for lesson 21's case 8 restart at 14,940 rpm is
  not known by hand well enough to predict the result. The lesson 21 run decides it (section 5.1).

Terms used once and then freely:
- **Zero measurement**: at every start `channel_core.v` drives all three motor wires to the same voltage for 40
  PWM periods (2 ms) and averages what the converters read. That average is "zero current" until the next start.
- **Legs driven alike**: all three half-bridges at the same duty. No voltage is applied between any two wires.
  For a turning motor this is a **short circuit across its own voltage**.
- **Tick**: the one clock in each 50 µs PWM period on which `safety.v` acts (`adc_done`).
- **t2**: the board's trip latch output after two synchronising flip-flops in the FPGA (2 clocks, 56 ns at 36 MHz).
- **nf2**: the gate driver's nFAULT pin after the same two flip-flops. Low means a fault.
- **Base speed**: where the motor's own voltage equals what the bridge can make, about 13,000 rpm for the
  lesson 15 motor (lesson 21 README, "Terms").

## 2. What each change must do, and why

### 2.1 Fix C: run into a turning motor (lesson 21, finding 3)

**Finding.** Lesson 21 part 8: after the heartbeat was lost at top speed, 'clear faults' and 'run' were sent
with the motor still at 11,950 rpm. The result was an *overcurrent trip 63 µs after the gates came on* (hand
58 µs). The cause is the zero measurement. Legs driven alike put the motor's own voltage across two windings:

    e_ll = 3.70 mV/rpm x 11,950 rpm = 44.3 V        across 2 x 16 µH = 1.38 A/µs        80 A in 58 µs

(The motor is lesson 15's D5065. 3.70 mV/rpm is lesson 21's figure, worked from KT = 8.27/270 and 7 pole pairs in
`scenarios.py`.) At 14,940 rpm the same sum gives 55.3 V, 1.73 A/µs and 46 µs.

**Why the code does it.** Today the measurement gives up as soon as the encoder count moves (line 286). But it
only starts *after* the 1.2 ms wake (line 284: `zcount <= count` while `!awake`). So it notices the movement
only at the first reading after the PWM has started. By then the legs have been alike for a whole period, 50 µs,
which is about as long as the current takes to reach 80 A.

**What the change must do.** Watch the encoder from the moment 'run' rises. If the count moves during the wake,
when the bridge is still off, skip the measurement and keep the zeros from the last start (or 2048 codes, if
none has been made since reset). Mark the channel `zeroed` *before* `awake` rises. The current loop then
computes its first period closed-loop, with the back-EMF feed-forward `ff`, while the bridge is still off. So
the first compare values `pwm3` latches are the right voltage, not "legs alike". This works because `pwm3`'s
counter, the converter link and `foc_core2` keep running while the bridge is off (`pwm3.v` lines 15-27 run
whatever `run` is; `foc_core2` `hold` only zeroes the integrators, lines 205-207).

### 2.2 Fix D and FMEA H13: a trip means stop, not ramp

**Finding, lesson 21 part 8.** After the board's trip at 15,480 rpm, 'clear faults' was sent 15 ms later at
14,940 rpm and **was not taken: the FPGA was still in its ramp state.** Here is why. `t2` drops `run_req`
(line 305), so `safety.v` goes RUN to RAMP (lines 88-90). `foc_core2` still computes `vq = kp·err + ff`, and
`ff` (speed × flux) is near full scale, so `vmag` stays above 31130, `id_fw` stays negative, and `fast` stays 1.
In RAMP with `fast` high, `safety.v` line 93 only follows the targets: the ramp and the `RAMP_MAX` count are in
the `else` (lines 94-98) and do not run. `clear_fault` is taken only
in OFF (`safety.v` 78, `channel_core.v` 278). Below base speed the ramp still takes up to 10 ms from 60 A (lesson
21's `conv_amp` check: 9.9 ms by hand, 60 counts per period).

**Finding, FMEA H13.** "The FPGA's answer to TRIP is a ramp, not a stop." Suppose the latch's *other* output,
TRIP_OK, or its track fails, while TRIP still reaches the FPGA. Then the board's own cut is lost, and the FPGA
keeps switching: `fpga_en = run` (line 325) and `pwm3 .run(run && awake)` (line 297). The only quick exit is
the FPGA's own 80 A × 3-period check: 100 to 150 µs by the FMEA's reviewer, 150 to 200 µs by its verifier.
(The verifier also notes that the gate driver's own VDS monitor still cuts a hard short, at very roughly 110 to
240 A, and that an over-voltage trip has no fast FPGA stop at all.) The FMEA's corrected fix: `hw_trip = t2 ||
tripped`, so that a short TRIP pulse is not missed; `fpga_en = run && !hw_trip`; `pwm3`'s run gated with
`!hw_trip`; and `.hard_stop(hw_trip)` into a new `safety.v` input that goes straight to OFF whatever `fast` says.

**Audit finding 3 and finding 8** (`audit-2026-12-10.md`) say the same of nFAULT. The gate driver has already
switched every MOSFET off when it pulls nFAULT low, so a ramp or a brake does nothing.

**What the change must do.**
1. Take the six commands low within a few clocks of `t2`, and hold them low until 'clear faults'
   (`!t2 && !tripped` on `pwm3`'s run). Drop `fpga_en` the same way.
2. Send `safety.v` to OFF at its next tick when the bridge has been cut from outside: `t2`, `tripped` (as the
   FMEA's corrected fix asks), or `nf2` low. This happens whatever `fast` says, so 'clear faults' is taken at once.
3. Keep `fast` out of RAMP when the bridge cannot act: `.fast(fast && !t2 && nf2)`. This is lesson 21's
   proposal D. Once item 2 is in, it is redundant, because the stop wins over the `fast` branch. It is kept as
   a second guard because it costs one LUT. The owner may drop it.

**Gate driver facts behind including nFAULT** (DRV8353, SLVSDY6A, `docs/datasheets/drv8353.pdf`, read today):
- Table 6, p53: every fault that pulls nFAULT low puts the gate driver outputs in Hi-Z, which means all MOSFETs
  off. There are two exceptions: OCP_MODE = 10b (report only) and OTW_REP = 1b (thermal warning).
- p59, register 0x02 field table (table 14): OTW_REP resets to 0b, and so does OCP_ACT.
- p51: with OCP_ACT = 0 "a VDS_OCP fault will only effect the half-bridge in which it occurred". So at reset a
  VDS overcurrent pulls nFAULT low but may leave the other two half-bridges switching. (8.3.6.3.1-2 on the same
  page say "all the external MOSFETs are disabled"; the datasheet reads both ways.)
- `DRV8353.md` section 3 plans to write OCP_MODE = 00b (latched, p51) and 0x02 = 0x400, which is OCP_ACT = 1
  (one half-bridge's trip turns off all three) with OTW_REP = 0.
- So once `drv8353_cfg.v` is in, nFAULT low means the whole bridge is already off. Until then the reset values
  apply: OCP_MODE = 01b (retry, p62 per the audit's verifier) and OCP_ACT = 0, so after a VDS trip only the
  faulted half-bridge is surely off. Going to OFF on `!nf2` is then not only redundant but needed: it takes the
  FPGA's commands to the other two half-bridges low.

## 3. Files, lines and proposed diffs (not applied)

### 3.1 `fpga/dual/rtl/channel_core.v`

```diff
@@ lines 6-10, the header: what a trip does
-// THE HARDWARE TRIP (board/dual/circuit.py). "trip" is the board's latch: high once any current has passed 80 A or
-// the bus 60 V. The board has then already taken the six commands low by itself. Here it only stops the loop:
-// the sums are held at zero, the run request is dropped, and "tripped" stays set until a clear-faults command,
-// which also clocks the board's latch (trip_reset) to let the commands through again. The latch's state at
-// power-up is not known, so it is clocked once after reset too.
+// THE HARDWARE TRIP (board/dual/circuit.py). "trip" is the board's latch: high once any current has passed 80 A or
+// the bus 60 V. The board has then already taken the six commands low by itself. The FPGA takes them low too, 4
+// clocks after the trip reaches it (0.11 us), and drops its enable, so the bridge stops even if the latch's other
+// output (TRIP_OK) or its track has failed (FMEA H13, board/reviews/fmea-2026-12-10.md). The safety block goes
+// straight to off at its next tick: no ramp and no braking, since the bridge is already off. (Before 2026-12-10 it
+// ramped, ignored 'clear faults' meanwhile, and above base speed held the ramp until the motor had coasted below
+// base speed: lesson 21, finding 4.) A gate
+// driver fault (nFAULT low; its MOSFETs are then off, SLVSDY6A p53 table 6) also goes straight to off.
+// "tripped" stays set until a clear-faults command, which also clocks the board's latch (trip_reset) to let the
+// commands through again. The latch's state at power-up is not known, so it is clocked once after reset too.
```

```diff
@@ lines 85-96, the zero measurement: comment and one new flip-flop
     // reads with the bridge off (0.2 A, which was 7 % of a small motor's test current), so measuring it with the
     // bridge off, tried first, did not help. Legs driven alike are a short across a motor that is turning, so if the
     // sensor moves by one count the measurement is given up at once and the zeros from the last start are kept.
+    // THE SENSOR IS WATCHED FROM THE MOMENT 'run' RISES (2026-12-10), not from the end of the wake: if it has moved
+    // by then, the measurement is not begun at all, and the loop starts closed, with the last zeros (2048 codes
+    // if none has been made since reset). Watching only from the end of the wake, one whole period of legs alike
+    // came first: at 11,950 rpm, 44 V across 32 uH, the 80 A trip 63 us after the gates came on (lesson 21, finding 3).
     reg [16:0] zsum_a, zsum_b, zsum_c;
     reg [15:0] zero_a, zero_b, zero_c;                       // code x 16
     reg [5:0]  zn;
     reg        zeroed;
+    reg        moved;                                        // the sensor has moved since 'run' rose
     reg [12:0] zcount;
```

```diff
@@ lines 282-286, the zero measurement
     always @(posedge clk) begin
-        if (rst) begin zero_a <= 16'h8000; zero_b <= 16'h8000; zero_c <= 16'h8000; zeroed <= 1'b0; zn <= 0; zsum_a <= 0; zsum_b <= 0; zsum_c <= 0; zcount <= 0; end
-        else if (!run || !awake) begin zeroed <= 1'b0; zn <= 0; zsum_a <= 0; zsum_b <= 0; zsum_c <= 0; zcount <= count; end
+        if (rst) begin zero_a <= 16'h8000; zero_b <= 16'h8000; zero_c <= 16'h8000; zeroed <= 1'b0; moved <= 1'b0; zn <= 0; zsum_a <= 0; zsum_b <= 0; zsum_c <= 0; zcount <= 0; end
+        else if (!run) begin zeroed <= 1'b0; moved <= 1'b0; zn <= 0; zsum_a <= 0; zsum_b <= 0; zsum_c <= 0; zcount <= count; end
+        else if (!awake) begin                               // waking: the bridge is still off
+            if (count != zcount) moved <= 1'b1;
+            zeroed <= moved;                                 // moved: no measurement; the loop computes closed from here
+        end
         else if (!zeroed && adc_done) begin
             if (count != zcount) zeroed <= 1'b1;
```

The line `if (count != zcount) zeroed <= 1'b1;` stays word for word. `test_channel_core_props.py` uses that
exact text for its planted fault 15. Because the expression `count != zcount` is the same in both places, yosys
should share the comparator between the two branches.

```diff
@@ line 297, the PWM
-    pwm3 #(.HALF(HALF), .W(W), .DEAD(DEAD)) pwm (.clk(clk), .rst(rst), .run(run && awake), .cmp_a(cmp_a), .cmp_b(cmp_b),
+    // the commands go low 4 clocks after the trip reaches the FPGA (t2 is 2 clocks, pwm3 and deadtime one each), and stay
+    // low until 'clear faults' (tripped), whatever the board's own cut does (FMEA H13)
+    pwm3 #(.HALF(HALF), .W(W), .DEAD(DEAD)) pwm (.clk(clk), .rst(rst), .run(run && awake && !t2 && !tripped), .cmp_a(cmp_a), .cmp_b(cmp_b),
```

This is exactly the "proposed change" `test_channel_core_props.py` already carries (its line 194).

```diff
@@ lines 304-305, the safety block
     safety #(.TIMEOUT(TIMEOUT), .RAMP_STEP(RAMP_STEP), .RAMP_MAX(RAMP_MAX)) safe (.clk(clk), .rst(rst),
-        .tick(adc_done), .heartbeat(heartbeat), .fast(fast), .logic_present(1'b1), .run_req(run_req && nf2 && !t2 && !tripped && adc_ready && mul_ok),
+        // the bridge cut from outside (the board's trip, or the gate driver's fault): off at the next tick, no ramp,
+        // no braking (lesson 21 finding 4, FMEA H13, audit 8). 'fast' is gated too, a second guard (lesson 21, D).
+        .tick(adc_done), .heartbeat(heartbeat), .fast(fast && !t2 && nf2), .hard_stop(t2 || tripped || !nf2), .logic_present(1'b1),
+        .run_req(run_req && nf2 && !t2 && !tripped && adc_ready && mul_ok),
```

```diff
@@ line 325
-    assign fpga_en = run;
+    assign fpga_en = run && !t2 && !tripped;                 // FMEA H13: the gate driver's ENABLE falls with the trip, 2 clocks after it
```

### 3.2 `fpga/trial/rtl/safety.v`, shared with the trial design

```diff
@@ lines 2-16, the header
 //         ramp's clock does not run, and the ramp to zero starts when "fast" has gone.
+//   hard_stop (2026-12-10): the bridge has already been switched off from outside (the board's trip latch, the gate
+//         driver's own fault). From RUN or RAMP -> OFF at the next tick, whatever "fast" says, targets to zero. No
+//         fault flag is set here: the caller keeps its own (channel_core.v "tripped"). A ramp or a brake does nothing
+//         to a bridge that is off, and 'clear faults' is only taken in OFF (lesson 21, finding 4; FMEA H13).
@@ line 30, the ports
     input  wire               fast,            // too fast to switch off safely (above)
+    input  wire               hard_stop,       // the bridge is off already: OFF at the next tick (above)
@@ lines 101-102, after the case statement and before the two fault checks
                 endcase
+                if (state != OFF && hard_stop) begin
+                    state <= OFF; id_ref <= 0; iq_ref <= 0;
+                end
                 if (state != OFF && tripped && ov) begin
```

The two fault checks stay *after* the new lines, so an 80 A reading or a bad sensor sum in the same tick still
sets its fault flag.

`fpga/trial/rtl/trial_top.v`, the safety instance (lines 68-71; `.fast(1'b0)` is on line 69): add
`.hard_stop(1'b0)`. The trial is not simulated with Verilator: `fpga/trial/check.py` uses iverilog (line 56) and
yosys with nextpnr-ice40 (lines 224, 230). Left out, the pin would float (`z` in iverilog, undriven in yosys), so
tying it to 0 is required, not cosmetic. Tied to 0, the trial behaves as before. `fpga/trial/check.py`, `fpga/trial/planted.py`, `fpga/board/check.py`
and `fpga/power/power.py` all list `safety.v`. Their planted-fault strings (`planted.py` lines 23-36) are not
touched by this diff.

### 3.3 Tests that must change in the same commit

- **`fpga/dual/tests/test_channel_core_props.py`.** After 3.1 the strings `.run(run && awake), .cmp_a(cmp_a)` in
  `PROPOSED` (line 194) and in planted fault 12 (line 162) are gone. The script then exits 2, "not run" (lines
  1083-1089), and `make check` fails.
  - Retire `PROPOSED`, `ON_FIX` and the "fix" re-runs (line 1105). The real module now passes `trip-stop` and
    `trip-go` itself.
  - Rework planted faults 12, 16 and 18. Only 12's text (line 162) holds the old `.run(...)` string. 16 has no
    line of its own (it rides in 13's replacement, `plant != 8'd16`, line 166), and 18 (lines 178-183) adds the
    delayed `gate_p` that only 12's replacement uses, behind `fixon`. With the change in the real module there is
    no `fixon` copy left, so all three must act on the new real line `.run(run && awake && !t2 && !tripped),
    .cmp_a(cmp_a)` directly.
  - Add `hard_stop` and `moved` rules (section 4.1), each with a planted fault.
  - Update the header's "NOT COVERED: a gate-driver fault (nfault) is not exercised". The harness already lets
    a script set `nfault` (`channel_core_props_harness.cpp` line 183, default 1 at line 216).
- **`fpga/dual/tests/test_safety.py`.** `model()` gains the `hard_stop` input and one rule. The harness
  (`safety_harness.cpp`) must drive the new port. Verilator starts an input that is not driven at 0, so the
  model comparison would pass while saying nothing. Its flag byte is already full (line 5: eight flags, rst to
  sense_bad), so `hard_stop` needs a new field in the record, and `stimulus()` its own timetable.
- **Lesson 21 `run.py`, once merged.** The `conv_amp` check (`run.py` lines 493-499) records today's behaviour:
  "A 'clear faults' is IGNORED while the FPGA is still ramping... 9.9 ms by hand, within 10 %". After the change
  that check fails. Its known answer becomes the one in section 4.1. The README's part 8 table and its section
  "What should change" C and D must say what was done.

## 4. The tests that prove it, with known answers

### 4.1 Block tests (part of `make check`: `Makefile` line 5 runs every `fpga/dual/tests/test_*.py`)

| check | what is done | known answer | planted fault it must catch |
|---|---|---|---|
| `trip-stop` (exists) | trip in every state: off, wake, zero, running, ramp, braking | all six commands low from N_STOP = 8 clocks (0.22 µs) after the trip, until clear-faults. By hand: 4 clocks, 0.11 µs (2 sync + `pwm3` `ha` + `deadtime` `h`) | 16, 18 re-pointed |
| `trip-go` (exists) | as above | the PWM never starts after a trip until clear-faults | 12 re-pointed |
| **`trip-off`** (new) | trip in RUN, in RAMP, and in RAMP with `fast` held at 1 (aux[15:8] ≠ 0, currents held at 0 as in audit 3's bench) | `state` = 0 at the first tick at least 3 clocks after the trip rises: at most 1,800 + 3 clocks. A `clear_fault` one tick later clears `tripped` and pulses `trip_reset` 8 clocks. Before the change: still RAMP after 600 periods with `fast` (audit 3's bench: for ever) | `.hard_stop(1'b0)` in place of `t2 \|\| tripped \|\| !nf2` |
| **`drv-off`** (new) | `nfault` low for 3 periods, in RUN and in RAMP with `fast` | state 0 at the first tick at least 3 clocks after; `fpga_en` low with it. Then `nfault` high again: with `run_req` still high the channel **starts again by itself** (today's behaviour, audit 8 (1)). The test records this, and the owner decides (section 5.4) | drop `!nf2` from `hard_stop` |
| **`trip-short`** (new, FMEA H13's reason for `tripped`) | `trip` high for 3 clocks only, between two ticks, in RAMP with `fast` held | `state` = 0 at the next tick, though `t2` has gone low by then | `tripped` dropped from `hard_stop` |
| **`zero-skip`** (new) | the encoder turning at a fixed rate from before 'run' (e.g. 64/256 count a period); and a second run with it still | turning: `zeroed` is 1 on the first clock `awake` is 1, the zeros equal those before 'run', and `foc.open` is never 1 while the PWM runs. Still: the 40-reading measurement happens as today (existing `zero` rule) | `zeroed <= moved;` → `zeroed <= moved && plant != 8'd20;` |
| `zero` (exists) | unchanged wording; `zcount` is now the count when 'run' rose. While still during the wake, that is the same number as at `awake` | as today | 15 (unchanged text) |
| `reach` (exists) | scripts whose encoder turns from the start will no longer reach the "zero" state | check that `trip_zero` in `trip-stop`'s notes is still reached by a still-encoder script. If not, add one | — |

In `test_safety.py`, a new rule and directed case for **`stop`**. On any tick with `hard_stop` = 1 and state ≠
OFF: the state is OFF and `id_ref` = `iq_ref` = 0 on that tick, and the three fault flags are unchanged unless
the same tick sets one by its own rule: `fault_over` (`tripped && ov`), `fault_sense` (`bad_long && sense_bad`),
or `fault_link` (RUN with the link lost, `safety.v` line 89, which is inside the case statement and still runs). Directed case: RAMP with `fast` = 1 held, then `hard_stop` →
OFF in **1 tick** (without it: never, by audit 3). Planted fault: `if (state != OFF && hard_stop && !fast)`.

### 4.2 Lesson 21: the two failing checks that should pass, and one to rewrite

All of these need the lesson 21 branch merged first (it brings the trip event, the fault events and `run.py`).

| `run.py` check (branch line) | today | known answer after this change |
|---|---|---|
| part 8, `trip_batt`, "'clear faults' 15 ms after it and 'run' 1 ms later, the motor still at ~14,940 rpm" (453-462) | **FAIL**: state was ramp, clear not taken | bridge driven again a frame (~0.1 ms) + WAKE 1.2 ms after 'run', no second `M1_TRIP`, `en1` high at the end, speed rising. **Tighten it:** `again - t_run` = 1.3 ms ± 25 % (1.55 ms if `drv8353_cfg` is in, `DRV8353.md` §6: about 0.25 ms more) |
| part 8, `heartbeat`, "'clear faults' then 'run', the motor still at 11,950 rpm" (463-478) | **FAIL**: trip 63 µs after the gates came on | back at 30 A at 0.1 + 1.2 + 30/8 × 0.05 + 0.5 = **1.99 ms** after 'run', within 35 % (this hand sum is already in `run.py` and already has no 2 ms zero measurement in it), no trip |
| part 8, `conv_amp`, "A 'clear faults' is IGNORED while ramping" (493-499) | PASS (documents 9.9 ms) | **rewrite:** status reads off at most **1 period + 3 clocks (50.1 µs)** after `M1_TRIP`, by hand from section 2.2 |
| part 8, `conv_a`, rotor still, "60 A back 4.1 ms after 'run'" (hand 4.2 ms with the 2.0 ms measurement) | PASS | **unchanged.** This is the guard that a still rotor still gets its zero measurement |
| parts 2-4, every bus and current figure after a trip | PASS | unchanged: the board had already cut the gates, and the FPGA now does the same a few clocks later |

So lesson 21's eight failing checks become six, **if** the restart at 14,940 rpm does not trip (section 5.1
says this is not known). If it trips, `trip_batt` still fails, for a new reason, and seven remain. Findings 1, 2, 5 and 6 belong to other wiring items: the speed
ceiling, the `sys_ok` latch, and the sensor check.

### 4.3 A new case for H13 (the project rule: every failure seen becomes a small test case)

Add to `sim/14_closed_loop/sim.cpp` an event `tripok_stuck<ch>` that holds net `M<ch>_TRIP_OK` high after the
gates are evaluated. The rig already finds that net (`sim.cpp` line 440 on the branch, `tripok[ch]`). Add a
scenario to lesson 21 (or to a new small file under `sim/21_faults`): channel 1 at 30 A, rotor clamped, then
`tripok_stuck1` and `trip1` together. (FMEA H13 asks for a 20 A run with field weakening on, which also holds
`fast` high. The clamped case does not exercise `fast`; add the FMEA's case as well, or instead.) **Known answer:** all six gate commands at the driver's inputs low within
4 clocks + the rig's gate delays (FMEA H13's bound: **under 1 µs**). Before the change: the commands go on
switching until the FPGA's own 80 A × 3 periods (100-150 µs) or the end of the ramp. Write this case and see it
fail *before* applying 3.1, as the owner's rule of 2026-12-09 asks.

### 4.4 Regressions to re-run (when the machine allows)

These are lessons 14, 15 and 16. Lesson 15 part 6, "a stop above base speed brakes first", has no trip in it and
must still pass. Lesson 14's start from still must still take the 2 ms measurement. Then come `fit.py` and
`build.py` (section 4.5), and `fpga/trial/check.py` for the `safety.v` port.

### 4.5 LUT and timing estimate (by reading; nothing synthesised)

`fit.py`'s line is 18,000 places, counted as LUT4 + ALU (`fit.py` header). The design was 17,436 with the
module's top on 2026-12-10 (`fpga/dual/README.md`, "How full it can get"; `fit.py` itself counts about 75
fewer). **That leaves about 560 places.** `drv8353_cfg.v` alone wants about 110 of them (`DRV8353.md` §1: 53 a channel, 106 for two; §6: "expect about
110 more places" with the joins).

| change, per channel | flip-flops | places (LUT4 + ALU), estimated |
|---|---|---|
| C: `moved`, its set term, the new branch on `zeroed`; the 13-bit `count != zcount` shared with the existing one | +1 | 3-6 (about 15 more if the comparator is not shared) |
| D: `fast && !t2 && nf2` | 0 | 1 |
| H13: `pwm3` run term, `fpga_en` | 0 | 2 |
| H13: `hard_stop` in `safety.v`, the 2-bit `state` next value and the 32 bits of `id_ref`/`iq_ref`. If yosys merges the "set to zero" term with the two fault branches' it is about 3; one LUT per bit is about 34 | 0 | 3-36 |
| **two channels** | **+2** | **about 20-90** |

**Timing.** The slowest path is `regs.i_max` → `core.iq_paced`: 15.2 ns of 27.8 ns on seed 1, 65.7 MHz possible
(`build/report.txt`). None of these changes is on it. Every new term starts at a flip-flop (`t2`, `nf2`,
`tripped`, `count`, `zcount`, `moved`) and is one to three LUTs deep, so no measurable change is expected. The
spread between seeds is already 8 %. `fpga_en` stays a combinational output, as it is today. The `.sdc` has no
output constraints, so that path is untimed now and stays untimed.

## 5. Risks, and how this item meets the others

### 5.1 A restart above base speed (lesson 21 `trip_batt`, 14,940 rpm)

With fix C the loop starts closed with `ff`. Above base speed, though, `vq` saturates: the bridge can make
about 47 V line to line under load (lesson 21 README), and the motor makes 55.3 V. A rough steady-state sum,
with the q voltage at its limit, `vd` ≈ 0, R neglected, and ω_e = 10,950 rad/s:

    id ≈ (V_max,ph - E_ph) / (ω_e L) = (27.1 - 31.9) V / 0.175 Ω = -27.4 A

That is current against the magnets, which the deficit forces through the windings. A step from zero to a
lightly damped steady state (L/R = 0.38 ms with R = 39 mΩ motor + 3.2 mΩ board, `sim/15_limits/run.py` lines
42-46; ω_e·L/R ≈ 4) can overshoot towards twice that, about 55 A, plus the
torque current ramping at 8 A per period. **This sum is rough. It is not a known answer for a check.** The
margin to 80 A is not large. The lesson 21 run decides it.

- If it trips, the cures are other items: the speed ceiling (finding 1, A), or refusing 'run' while the speed
  is above base speed. The second could compare `ff` with a fraction of the bus, which costs about 20 places.
- **Watch also:** with `zeroed` set during the wake, `id_fw` is no longer held at 0 until `awake`. Its reset is
  `rst`, `!run` or no field weakening asked (`aux[15:8] == 0`, line 254), not `!awake`. Today it stays at 0
  during the wake only because the loop is open there (`vd` = `vq` = 0, so `vmag` is small). With `zeroed` the
  loop is closed, so above base speed `id_fw` can reach `-fw_max` during the wake (at most -436 counts a
  period, with both voltages at full scale; 24 periods). That may help, by having field weakening
  ready, or it may hurt, with full `id` asked from the first period. Log `id_fw` at `awake` in the run. If it
  hurts, add `|| !awake` to the `id_fw` reset. The props test's `id_fw` rule must then follow.

### 5.2 Starting into a turning motor needs `kff`

If `kff` (register 29) is 0, which is its reset value (`can_regs2.v` line 88; identification sets it, line
85), `ff` is 0. The first period then applies `kp·err` alone, about 0.28 of full scale at 80 A of error with
lesson 14's `kp = 2335` (Q12, so 2335/4096; `sim/14_closed_loop/run.py` line 48). `kp` itself resets to 0 and
is written by the host. Against 44 V of back-EMF that is close to a short.
This is no worse than today (the trip still protects), but fix C does not help a host that has not written
`kff`. Say this in the host notes. Or, as an owner decision, refuse 'run' when `moved && kff == 0`, for about
5 places.

### 5.3 The zeros used when the first start after reset is into a turning motor

These are the reset values, 2048 codes (`16'h8000`, line 283). Lesson 22 found that `ads7038_link.v` never sets
the converter's CAL bit. The ±2-step offset is promised only "post offset calibration" (SBAS979C p5; the CAL bit
is in section 7.3.4; both as lesson 22's README cites them, on its branch), and no figure is given without it. So the error of the 2048 default is
**unverified**. Options for the owner: accept it, or refuse 'run' into a turning motor until one zero
measurement has been made since reset (one flip-flop, `have_zero`).

### 5.4 nFAULT: what this item does and does not do

`hard_stop` includes `!nf2`, so a driver fault now goes straight to OFF and `fpga_en` falls. After tSLEEP (at
most 1 ms, SLVSDY6A p12) the driver sleeps, and in sleep all its registers reset (p53, 8.4.1.1), which clears a
latched driver fault. (Table 6 on p53 names the shorter way, an ENABLE pulse of tRST, 5 to 40 µs, p12.) This item does **not** latch nFAULT. With
`run_req` (a level, `can_regs2.v` line 100) still high, the channel **starts again by itself** once nFAULT is
released. This is audit 8 (1), and it is the same kind of fault as lesson 21's finding 2 (`sys_ok`). It needs
its own `fault_drv` latch and a status bit, which `drv8353_cfg`'s bit 11 also wants. Recommended: the audit 8
item ORs `fault_drv` into `hard_stop` and into the `pwm3` gate.

Unverified: whether nFAULT goes low during tWAKE. SLVSDY6A says nothing about it, and audit 8's verifier read
it the same way. Today's `run_req && nf2` already aborts a start in that case, so including `!nf2` in
`hard_stop` changes nothing there. It is a bench question for `BRINGUP.md`.

### 5.5 `drv8353_cfg.v` (`DRV8353.md` section 6): a real interaction

- **The same lines are edited:** the wake block (266-280), the safety instance (305), the status word (324).
  The combined line 305 would be:
  `.fast(fast && !t2 && nf2), .hard_stop(t2 || tripped || !nf2), .logic_present(1'b1), .run_req(run_req && nf2 && !t2 && !tripped && !drv_bad && (adc_ready || drv_go) && mul_ok),`
  Fix C's `!awake` branch still covers the whole wake and the register writes, because `awake` then rises only
  on `drv_ok && adc_ready`.
- **Stale values at the first period (only together with fix C).** While `drv_busy` (about 0.25 ms) there is no
  `adc_done`. So `foc_core2` does not recompute, and `turn`/`ff` are not updated. When `awake` rises, `pwm3`
  starts with compare values computed about five periods earlier. At 12,000 rpm and 7 pole pairs the rotor has
  turned 126 electrical degrees in 0.25 ms, so the first period's voltage points the wrong way. The first
  `turn` after the gap is also about five times too large, so `ff` is wrong for one more period.
  **Required companion change:** after `drv_ok && adc_ready`, wait for two fresh `adc_done` before `awake`
  rises (2 flip-flops, about 3 places). Two are needed: one refreshes `angle_then`, and the next gives a true
  `turn`, `ff` and compare values.
- Every trip and every driver fault now drops `fpga_en` sooner. The driver loses its registers in sleep (p53),
  and `drv8353_cfg` already redoes them on every rise of ENABLE. No change is needed there.

### 5.6 Other wiring items

- **`sys_ok` latch (lesson 21 finding 2, H23).** It can reuse both mechanisms. Fold a synchronised `!sys_ok`
  into `tripped` (or into its own latch) and into `hard_stop`. A stop then goes straight to OFF and needs
  'clear faults', with no new path. Apply this item first, then extend `hard_stop`.
- **Audit 3 (`fast` latched with no motor).** Its backstop counter belongs in the same `safety.v` edit. Make both
  changes together, so `test_safety.py` and `fpga/trial/check.py` are re-run once. `hard_stop` does not fix
  audit 3, because no trip occurs in that case.
- **Speed ceiling (finding 1).** It bounds the speed at which a restart can be asked for (section 5.1).
- **Encoder-loss check (findings 5 and 6, via `vq - ff`).** No line is shared. A restart into a turning motor
  with the sensor cable out (lesson 21 `enc_top`) still trips within 53 µs, which is protected and unchanged.
- **Encoder jitter.** A sensor resting on an edge and toggling one count makes `moved` true and skips the
  measurement. Today's code already gives up the measurement on the same one-count change, so this is the same
  rule applied earlier, not a new weakness. A threshold such as |Δcount| > 3 would cost about 15 places a
  channel. Not proposed. A Z pulse during the wake (`quad_enc.v` sets count to 0) also counts as moved, which is
  right.

## 6. What this does not cover

- It was not built, synthesised or simulated. The LUT figures are estimates by reading.
- It does not say whether a restart at 14,940 rpm stays under 80 A (section 5.1).
- It does not cover nFAULT during the driver's wake, or latching a driver fault (audit 8).
- The rig always holds nFAULT high (`sim.cpp` line 246 on the branch, `d[v.nfault] = 1`), so the lessons cannot
  exercise the `!nf2` path. Only the block test (4.1) does.
- It does not cover the trial design's own trip behaviour: `hard_stop` is tied to 0 there.
- The stuck-TRIP_OK sim case (4.3) needs a new rig event. It is described, not written.

## Reviewed (2026-12-10)

Every line number, figure and citation above was checked against its source: `channel_core.v`, `safety.v`,
`pwm3.v`, `foc_core2.v`, `can_regs2.v`, `quad_enc.v`, the two test scripts and harnesses, `fit.py`,
`build/report.txt`, `DRV8353.md`, the FMEA and audit, lesson 21 and 22 on their branches, and SLVSDY6A by
pdftotext (its PDF page numbers match its printed ones). Arithmetic was re-done in single python lines. Nothing
was built or simulated. Most of it held: 44.3 V, 1.38 A/µs, 58 µs; 55.3 V, 46 µs; 9.9 ms; 0.11 and 0.22 µs;
50.1 µs; 1.99 ms; 4.2 ms; 126°; 0.28 of full scale; 560 places; Table 6 p53; p59; p62; the run.py and test lines.

Corrected:
- **Design, against its own source.** `hard_stop` was `t2 || !nf2`. FMEA H13's *corrected* fix uses
  `t2 || tripped`, so that a short TRIP pulse is not missed, and section 2.2 had quoted the reviewer's first
  fix, not the corrected one. Now `t2 || tripped || !nf2` in 2.2, 3.1, 4.1 and 5.5. A `trip-short` test row
  was added for it.
- **Datasheet.** The claim that nFAULT low always means the whole bridge is off left out OCP_ACT. At its reset
  value 0, a VDS overcurrent shuts only its own half-bridge (p51). `DRV8353.md`'s 0x02 = 0x400 *is* OCP_ACT = 1,
  which the study described only as OTW_REP = 0. The tSLEEP citation was p53 table 6; tSLEEP is on p12, and the
  sleep register reset on p53 (8.4.1.1).
- **Trial build.** The study said Verilator would warn about the missing `hard_stop` pin. The trial is checked
  with iverilog and yosys/nextpnr-ice40 (`fpga/trial/check.py` lines 56, 224, 230), where the pin would float.
- **Lesson 21's base.** Its branch starts at 8d0393e, two commits back, so its results came from an older
  `channel_core.v` (line 271 there, 284 now). Before, the study implied the RTL was the same.
- **Overstatement.** "Above base speed it can ramp for ever" became "until the motor has coasted below base
  speed" (lesson 21, finding 4), and "for ever" only in audit 3's case. Fixed in section 1 and in the header
  comment of 3.1.
- **"Eight failing checks become six"** now depends on the 14,940 rpm restart not tripping, which section 5.1
  says is not known.
- **Planted faults 12, 16, 18.** Only 12 holds the old string. 16 and 18 work through `fixon` and `gate_p`.
- **The `stop` rule in `test_safety.py`.** A lost link in RUN also sets `fault_link` in the same tick (line 89).
  Also noted: the safety harness's flag byte is full.
- **Small figures.** id ≈ -27.4 A, not -27.5. `id_fw`'s step is at most -436 counts, not -434. Its reset also
  includes `rst` and `aux[15:8] == 0`. The zero line is 284, not 284-285. The "neither ramp nor count" line is
  93, with the else at 94-98. The ±2-step figure is SBAS979C p5 (CAL bit, 7.3.4). The 110 places are
  `DRV8353.md` §6; §1 says 53 a channel, 106 for two.
- **Added sources.** `kp = 2335` is lesson 14's gain (the register resets to 0). Identification also sets
  `kff`. FMEA H13's verifier gives 150 to 200 µs for the FPGA's 80 A stop and mentions the VDS monitor. FMEA
  H13's own sim case is 20 A with field weakening, not the clamped rotor.
