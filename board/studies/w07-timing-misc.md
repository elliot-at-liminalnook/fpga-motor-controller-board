# Wiring plan w07-timing-misc: six small FPGA items

Study only. Nothing in the project was changed, built or simulated. The diffs below are proposals and have not
been applied. The line numbers are from the working tree at f89fa19 (branch mkvi-features-9xjqow). Datasheet pages
are PDF pages of the files in `docs/datasheets/`, read for this study with `pdftotext`.

The six items:

| # | Item | Where | Source finding |
|---|---|---|---|
| A | A second `SAMPLE_LAG` for the slow filter | `channel_core.v` | lessons-dual fpga-9; lesson 03 DUAL.md finding 3 |
| B | Minimum pulse width | `fpga/trial/rtl/pwm3.v` (deadtime), `channel_core.v` | lessons-dual fpga-12 |
| C | Size the dead-time counter from its parameter | `fpga/trial/rtl/pwm3.v` | lessons-dual fpga-13 |
| D | Set the ADS7038's CAL bit | `ads7038_link.v` plus three converter stand-ins | lesson 22 "Not failures, but to settle" |
| E | `SENSE_LIMIT` 5 A to 6.4 A (993 to 1271) | `channel_core.v` | lesson 22 "Not failures"; HANDOVER S2-14 |
| F | Less noise in the inductance reading | `identify.v` | lesson 22, failure 2 |

What the reader should take away:

- A, C and E are small and safe.
- B and D need a choice from the owner first. B needs the shortest pulse to allow, which the DRV8353 datasheet
  does not give. D needs a calibration time, which the ADS7038 datasheet does not give either, so the design has
  to poll the CAL bit instead.
- F's cheapest version costs 3 to 4 s more identification and about 3 to 4 times the simulation time of lessons
  16 and 22. It may not be enough to bring every board inside 10 %. See the risks under F.

---

## A. A second SAMPLE_LAG for the slow filter

### What and why

The FPGA reads the phase currents `SAMPLE_LAG` = 58 clocks (1.61 µs) after the top of the PWM counter. That
delay matches the fast filter, so the reading lands on the ripple's average. The slow filter (15 nF switched in)
is 16.6 µs behind. Read at the same moment, it is up to 3.44 A out at 11,000 rpm, against 0.32 A for the fast
filter, and 6.9° late (sim/03_switchable_filter/DUAL.md finding 3; board/reviews/lessons-dual-2026-12-10.md
fpga-9, confirmed by hand there: 0.445 gain and a 63.6° shift on a 24.5 A peak-to-peak triangle give about 3.5 A).
Lesson 03 found that reading 292 clocks (8.1 µs) after the top is the best single moment over the three speeds it
tried, and leaves up to 0.9 A.

The counter `lag` is 8 bits (channel_core.v:122), so 255 is the most it can count. It has to be 9 bits.

`board/decisions.md` row 36 l (line 932) already lists "a second figure for the slow setting" as the
alternative. That row should be updated when this goes in.

### Files and lines

`fpga/dual/rtl/channel_core.v`:

- line 37: the parameter;
- line 122: `reg [7:0] lag`;
- lines 127-128: the counter;
- lines 19-24: the comment.

`aux[0]` is the slow-filter bit (can_regs2.v:3; ads7038_link.v:36).

```diff
@@ channel_core.v:19-24 (comment)
-// 2000 rpm, in the simulation of 2026-12-09. Reading 1.6 us later takes that out. It is right for the fast
-// filter setting only; the slow setting (16 us) is for a different kind of motor.
+// 2000 rpm, in the simulation of 2026-12-09. Reading 1.6 us later takes that out. That is right for the fast
+// filter setting. THE SLOW SETTING (aux bit 0) IS READ SAMPLE_LAG_SLOW = 292 CLOCKS (8.1 us) AFTER THE MIDDLE:
+// it is 16.6 us behind, and read at 1.6 us it was up to 3.4 A out at 11,000 rpm; at 8.1 us, 0.9 A
+// (sim/03_switchable_filter/DUAL.md, finding 3). The choice is taken at the middle of the period, so a change of
+// setting part-way through a count cannot make the count miss its end.
@@ channel_core.v:37
-    parameter SAMPLE_LAG = 58,                            // clocks: 1.6 us
+    parameter SAMPLE_LAG = 58,                            // clocks: 1.6 us, the fast filter
+    parameter SAMPLE_LAG_SLOW = 292,                      // clocks: 8.1 us, the slow filter (aux bit 0). Lesson 03
@@ channel_core.v:120-128
     reg  signed [15:0] ic;
     reg  sense_bad, sum_off, sample_late;
-    reg  [7:0] lag;
+    reg  [8:0] lag;                                       // up to 511 clocks
+    reg        lag_slow;                                  // aux bit 0 as it was at the middle of this period
+    localparam [8:0] LAG_F = SAMPLE_LAG, LAG_S = SAMPLE_LAG_SLOW;
+    wire [8:0] lag_end = lag_slow ? LAG_S : LAG_F;
     reg  [7:0] off_run;
     always @(posedge clk) begin
         ic <= (nsum > 17'sd32767) ? 16'sd32767 : (nsum < -17'sd32768) ? -16'sd32768 : nsum[15:0];
         sum_off <= (left_over > SENSE_LIMIT) || (left_over < -SENSE_LIMIT);
-        sample_late <= (lag == SAMPLE_LAG);
-        if (rst) lag <= 0; else if (sample) lag <= 8'd1; else if (lag != 0) lag <= (lag == SAMPLE_LAG) ? 8'd0 : lag + 1'b1;
+        sample_late <= (lag == lag_end);
+        if (sample) lag_slow <= aux[0];
+        if (rst) lag <= 0; else if (sample) lag <= 9'd1; else if (lag != 0) lag <= (lag == lag_end) ? 9'd0 : lag + 1'b1;
```

Why `lag_slow` is latched at `sample`: if `aux[0]` changed while the counter was between 58 and 292, a live
compare would never match. The counter would then run on to 511, wrap to 0 and stop, so that period would give no
reading. Latching the choice once per period removes that case for the cost of one flip-flop.

The name `SAMPLE_LAG_SLOW` does not upset `sim/10_current_sensing/dual.py:140`'s `parameter()` regex. That regex
needs `SAMPLE_LAG\s*=`, so it still finds the 58.

### Does a reading 8.1 µs later still finish before the loop's update? (review fpga-9's open question)

This was counted by hand from the RTL. Clocks are counted from the `sample` pulse at the top of the counter.

| Clocks after `sample` | Event | Source |
|---|---|---|
| L + 1 | `sample_late` | |
| L + 2 | CS rises: A and B are sampled | |
| about L + 73 | C and the bus are sampled | the 71 clocks of a frame: GAP 22 + 12 bits × 4 + latch 1, ads7038_link.v:28-30, matching review fpga-11 |
| about L + 143 | `done` | |
| about L + 210 | `foc_core2` writes the compare values | 66 clocks, foc_core2.v:23 |

pwm3 takes new compare values at the valley, HALF = 900 clocks after the top. So:

- At L = 292: `done` at about 435 clocks and the compare values written at about 502, which leaves about 398
  clocks (11 µs) spare.
- At L = 58: `done` at about 201 clocks, compare values written at about 268.
- The `mstep` products (up to 8 clocks after done) and `motion` (on `adc_done`) are far inside this.

What this does not cover:

- At 292 + 71 clocks, phase C is read 10.1 µs after the middle. At high duty that falls in the switching part of
  the period. On the slow setting the signal is smoothed anyway, but the edge pulses were not looked at.
- Review fpga-8 (reading at both the middle and the start of the period above 79.5 % duty) would rebuild this
  counter. If fpga-8 goes ahead, A must be folded into it.

### Test that proves it

1. **Bench, exact: `fpga/dual/tests/test_channel_core_props.py`.** Add a rule `lag`. With aux = 0, the clock where
   `adc_cs_n` rises after `sample` is L + 2 = **60** clocks after the `sample` pulse. With aux = 1 it is
   **294**. It must be exact, every period.
   - Plant a fault: put `reg [7:0] lag` back. With aux = 1 the count wraps, CS never rises and no `adc_done`
     follows, so the rule must fail.
   - Add a case that toggles aux at clock `sample` + 100 (between the two ends). That period must still give
     exactly one reading at the value latched at `sample`.
   - The harness already answers the link's real frames (channel_core_props_harness.cpp:52-80), and line 363 has
     a "set aux 1" case to build from.
2. **Closed loop, known answer from lesson 03: a sim/14 scenario at 11,000 rpm on the slow setting.** The FPGA's
   current reading must be within **0.9 A** of the true average (lesson 03's figure at 292 clocks; it was 3.44 A at
   58). This needs a sim/14 run, so it waits until the machine can take it.

### Logic and timing

- Places: `lag` goes from 8 to 9 bits (+1 adder cell, +1 flip-flop), plus `lag_slow` (+1 flip-flop). The compare
  against a 2-way choice of constants is about 5 LUT4. In all, about 8 places per channel, **about 16 for the
  design**.
- Timing: a 9-bit counter and compare. Not near the slowest path, which runs from `regs.i_max` to
  `core.iq_paced` (README.md, about 40 to 44 cells, 15.2 ns of 27.8 ns).

### Risks and interactions

- C_LATE (review fpga-11, another item: 27 corrects for 5.3 µs but C is read 1.97 µs after A and B) does not
  change with L. C is always 71 clocks after A and B.
- When the setting changes, finding 7 of lesson 03 still holds: one period is skipped for the GPO write, and the
  next reading is 2.4 A out.
- **DRV8353 wiring (DRV8353.md section 6)** edits the `ads7038_link` instance line 299 (`rst || drv_busy`, shared
  SCLK and MOSI). There is no conflict, because A does not touch that line.

---

## B. Minimum pulse width

### What and why

On-pulses one clock long (27.8 ns) reach the gate driver's pins. With DEAD = 15:

- a compare value of 9 gives a 1-clock high pulse;
- 892 gives a 1-clock low pulse.

The high on-time is 2c − DEAD − 2 clocks and the low on-time 2(HALF − c) − DEAD (test_pwm3_deadtime.py hand sums).
`foc_core2.v:118-119` `lim()` clamps only to 0..HALF. The review re-simulated pwm3 and confirmed this (fpga-12).

**The DRV8353 datasheet gives no minimum input pulse width.**

- `drv8353.pdf` p37 says the propagation delay "has three parts consisting of the digital input deglitcher
  delay, the digital propagation delay, and the delay through the analog gate drivers". It gives no figure for
  the deglitcher.
- p12 gives tPD = 200 ns, typical only.
- p13 gives its own dead time tDEAD of 50 to 400 ns (SPI setting).

So what the driver does with a 28 ns pulse is **unverified**. This is not a shoot-through risk: the dead time
still holds.

**A gap the review's proposal leaves open.** The review proposed clamping in `lim()`: compare values below LO go
to 0, and above HALF − LO + 1 to HALF. That removes short pulses while the compare value holds still. It does
**not** remove a short pulse when the compare value changes at a valley. The high pulse that spans the valley is
made of half from the old value and half from the new (test_pwm3_deadtime.py docstring, "When the compare value
CHANGES at a valley"). I checked this with a small Python cycle model of pwm3 and deadtime (scratch only, not the
RTL): a change from 0 to 17 still gives a **1-clock** high pulse, even though both values would pass a clamp at
LO = 13. So the guarantee belongs in the deadtime module.

### Proposed change: a minimum on-time in `deadtime`

Once a switch is on, it stays on for at least MINON + 1 clocks. The only exception is when neither switch is
wanted (run = 0, or reset). That case still switches off at once, so `run_off`, `reset_off` and channel_core's
`trip-stop` (8 clocks) do not change. The dead time is untouched: the other switch can still only come on DEAD
clocks after this one goes off.

With MINON = 0 the module behaves exactly as it does now, clock for clock: `t` is already 0 when a switch turns
on, and the hold condition `t == 0` is then always true. So the trial design and the existing test are unaffected.

**The turn-on branches must not fire again while the switch is already on** (review correction). In today's RTL
`else if (want_h && !l) h <= 1'b1;` is taken on every clock that the high switch is on, wanted, and `t` is 0. That
is harmless today, but with `t <= MINON` added it reloads `t` every MINON + 1 clocks for the whole on-time. The
hold then catches the END of every pulse at a random point of that cycle, delaying turn-off by 0 to MINON clocks.
A scratch cycle model of this diff without the guard (reviewer's, not the RTL) gave, at MINON = 8: c = 9 held
still alternating a 9-clock high pulse and no pulse at all (the low switch's delayed turn-off ate the high pulse),
c = 892 giving no low pulse at all, and long low pulses varying by up to 18 clocks from period to period (a duty
error). With `&& !h` / `&& !l` added to the two turn-on branches, the same model gives exactly the old pulses for
every c from 13 to 888 in steady state, and 9 clocks for c = 9 to 12 and 889 to 892. The guard changes nothing at
MINON = 0.

`fpga/trial/rtl/pwm3.v` (this diff includes item C):

```diff
@@ pwm3.v:7
-module pwm3 #(parameter HALF = 900, parameter W = 11, parameter DEAD = 15) (
+module pwm3 #(parameter HALF = 900, parameter W = 11, parameter DEAD = 15, parameter MINON = 0) (
@@ pwm3.v:36-38
-    deadtime #(.DEAD(DEAD)) da (...);
-    deadtime #(.DEAD(DEAD)) db (...);
-    deadtime #(.DEAD(DEAD)) dc (...);
+    deadtime #(.DEAD(DEAD), .MINON(MINON)) da (...);
+    deadtime #(.DEAD(DEAD), .MINON(MINON)) db (...);
+    deadtime #(.DEAD(DEAD), .MINON(MINON)) dc (...);
@@ pwm3.v:41-62
-// One half-bridge: never both switches on, and DEAD clocks with both off between one going off and the other on.
-module deadtime #(parameter DEAD = 15) (
+// One half-bridge: never both switches on, and DEAD clocks with both off between one going off and the other on.
+// MINON: a switch that has come on stays on at least MINON + 1 clocks, unless neither switch is wanted (the
+// bridge is being stopped), which still turns it off at the next clock. 0 = no minimum, as before.
+// The counter is sized from the larger of DEAD and MINON, so neither can be cut down (it was 8 bits: a DEAD
+// above 255 was silently shortened, review fpga-13).
+module deadtime #(parameter DEAD = 15, parameter MINON = 0) (
     input  wire clk, rst, want_h, want_l,
     output reg  h, l
 );
-    reg [7:0] t;
+    localparam TOP = (DEAD > MINON) ? DEAD : MINON;
+    localparam TW  = (TOP < 2) ? 1 : $clog2(TOP + 1);
+    reg [TW-1:0] t;
     always @(posedge clk) begin
         if (rst) begin
             h <= 1'b0; l <= 1'b0; t <= DEAD;
-        end else if (h && !want_h) begin
+        end else if (h && !want_h && (t == 0 || !want_l)) begin
             h <= 1'b0; t <= DEAD;
-        end else if (l && !want_l) begin
+        end else if (l && !want_l && (t == 0 || !want_h)) begin
             l <= 1'b0; t <= DEAD;
         end else if (t != 0) begin
             t <= t - 1'b1;
-        end else if (want_h && !l) begin
-            h <= 1'b1;
+        end else if (want_h && !l && !h) begin               // !h: do not reload t while already on
+            h <= 1'b1; t <= MINON;
-        end else if (want_l && !h) begin
-            l <= 1'b1;
+        end else if (want_l && !h && !l) begin               // !l: likewise
+            l <= 1'b1; t <= MINON;
         end
     end
 endmodule
```

`fpga/dual/rtl/channel_core.v`:

```diff
@@ :31
-    parameter HALF = 900, parameter DEAD = 15,
+    parameter HALF = 900, parameter DEAD = 15,
+    parameter MINON = 8,                                  // clocks held on at the least, less one: 9 = 250 ns. OWNER'S CHOICE (no datasheet figure)
@@ :297
-    pwm3 #(.HALF(HALF), .W(W), .DEAD(DEAD)) pwm (...
+    pwm3 #(.HALF(HALF), .W(W), .DEAD(DEAD), .MINON(MINON)) pwm (...
```

MINON = 8 (so 9 clocks, 250 ns, above the 200 ns typical tPD) is **no reference, design decision**, for the owner
to confirm or change.

Optional addition: the review's `lim()` clamp, with LO = (DEAD + 3 + MINON) / 2. It snaps the steady-state short
pulses to 0 or full instead of stretching them. It costs almost nothing: the same two compares with different
constants. But `foc_core2.v` is generated by `fpga/dual/make_foc_core2.py`, so the change would go there as one
more "DUAL" replacement of line 81 of `fpga/trial/rtl/foc_core.v`. It is not needed for the guarantee.

What the change costs the motor:

- Near 0 % and 100 % duty, the volt-seconds step from 0 to about MINON clocks instead of rising smoothly. That
  happens only above about 96 % modulation, in over-modulation (review fpga-12).
- Below the step it is a flat band of about 4 compare counts, where the loop's output changes nothing.
- Not simulated in closed loop.

### Test that proves it

**Bench: `fpga/dual/tests/test_pwm3_deadtime.py`.**

1. Unchanged at MINON = 0. Every existing check (including `model`, `duty`, `edges` and `min_pulse` = 1 clock)
   must still pass bit for bit. This proves that the default is the old module.
2. A second build with `-GMINON=8`, the same random inputs, including compare values that change at valleys.
   - New property `min_on`: every on-pulse is at least **9** clocks.
   - `both_on`, `dead_min`, `min_off`, `run_off` and `reset_off` stay as they are.
   - `duty`, `edges`, `min_pulse` and `model` are hand sums for MINON = 0. Either skip them in this build or extend
     the harness model.
   - Known answers by hand:
     - c = 9 held still: high pulse 9 clocks instead of 1 (my scratch model gives 9).
     - c = 892 held still: low pulse 9 instead of 1.
     - c = 8: no high pulse at all, unchanged.
3. Planted fault: drop `&& (t == 0 || !want_l)`. Then `min_on` must fail, on the 1-clock pulse at c = 9.
   Second planted fault: drop the `&& !h` guard. Then c = 9 gives a 9-clock pulse only every other period and long
   pulses lengthen by 0 to 8 clocks, so a steady-sweep check (`duty` or `edges`, with the MINON = 8 hand sums:
   unchanged for 13 <= c <= 888) must fail.
4. **`test_channel_core_props.py` `trip-stop`**: all six gate commands low 8 clocks after trip, with MINON = 8
   built in. The known answer is unchanged.

### Logic and timing

- 6 deadtime modules in the design (3 per pwm3, one pwm3 per channel).
- Per module: two extra terms in the turn-off conditions, and a load of MINON on turn-on, which is a mux input. That
  is about 3 LUT4.
- Item C shrinks `t` from 8 to 4 bits (TOP = 15). That saves about 4 flip-flops and 2 to 4 cells per module.
- **Net, B and C together: about −10 to +10 places, so no change in effect.**
- Timing: local, 4-bit logic.

### Risks and interactions

- **Owner decision 3** (lessons-dual): how the DRV8353's own dead time (p13) combines with the FPGA's 444 ns is
  not known. The driver may itself swallow pulses shorter than its dead time. MINON should be chosen with that
  decision, and ideally measured on the bench with a scope.
- Field weakening runs near full voltage (95 %, channel_core.v:237), so the step at the edges is reached in normal
  use at top speed. Lesson 15's top-speed run should be re-run as a check.
- Interaction with fpga-8 (reading at the start of the period above 79.5 % duty): none in the logic.

---

## C. Dead-time counter width

### What and why

`fpga/trial/rtl/pwm3.v:46` has `reg [7:0] t;`, and lines 49, 51 and 53 load `t <= DEAD`. A DEAD above 255 is
silently cut. For example, DEAD = 300 gives 44 + 1 clocks of dead time, and a dead time that is too short can mean
shoot-through.

This is latent: the board uses 15 (channel_core.v:31, dual_top.v:10). test_pwm3_deadtime.py:57 lists it as not
covered (review fpga-13).

### Proposed change

The fix is in B's diff: `localparam TW ... reg [TW-1:0] t;`. It sizes the counter instead of adding an
elaboration `$error`, for three reasons:

- it has no failure mode at all;
- it saves flip-flops;
- it does not depend on whether yosys, Verilator and Gowin's flow each support `$error` in a generate block. I did
  not check that, and nothing was run.

If the owner prefers the guard named in INTEGRATION-TODO ("elaboration error if DEAD > 255"), the alternative is to
keep `[7:0]` and add `generate if (DEAD > 255 || MINON > 255) begin : too_big initial $error("..."); end
endgenerate`. That must then be shown to stop each of the three tools.

### Test that proves it

**Bench: `test_pwm3_deadtime.py`, one more build with `-GDEAD=300 -GHALF=400`.** (HALF must be above DEAD + 4;
see the docstring.)

- Known answer: `dead_exact` = **301** clocks.
- Planted fault: the counter put back to `reg [7:0] t`. `dead_exact` must then fail, reading **45**.

Following the 2026-12-09 rule, the failure is reproduced in a test before it is fixed: add the planted case first.

### Logic and timing

Saves about 24 flip-flops in all: 6 modules, one `t` each, 8 bits down to 4. The number of places falls slightly. No timing effect.

### Risks

`$clog2` in a localparam is Verilog-2005. yosys, Verilator and the trial build already read `-sv`. Not checked by
running.

---

## D. ADS7038 offset calibration (CAL bit)

### What and why

The ADS7038 offset figure of ±2 steps is given only "Post offset calibration" (`ads7038.pdf` p5, V(OS) −2 / ±0.3 /
2 LSB). The datasheet gives **no figure without calibration**. `ads7038_link.v` never sets CAL, so every offset
assumption on the board, including lesson 22's error model, rests on a condition the FPGA does not create
(lesson 22 README, "Not failures, but to settle").

- For the phase currents, the FPGA's own zero reading at each start removes any offset (channel_core.v:85-91).
- For **the bus voltage and the two temperatures**, nothing does.

What the datasheet says:

- p15, §7.3.4: "calibrated by setting the CAL bit in the GENERAL_CFG register. The CAL bit is reset to 0 after
  calibration. The host can poll the CAL bit to check the ADC offset calibration completion status."
- GENERAL_CFG is address 0x01, CAL is bit 1, and the reset value is 0x00 (p33-34, table 8-4).
- The datasheet's mode flowcharts put the calibration straight after PIN_CFG and before the mode is chosen:
  manual mode p25 figure 7-13, autonomous mode p28 figure 7-17, turbo comparator mode p29 figure 7-18. (The
  on-the-fly mode the board uses, p26, and auto-sequence, p27, have no such flowchart.)
- A register read is two frames: `0x10, address, 0x00`, then the register's 8 bits come first on SDO in the next
  frame (p22 table 7-8; p23 §7.3.12.2.2, figure 7-11).
- **The datasheet gives no calibration time**: none was found on pages 5 to 7 or in §7.3.4. So a fixed wait cannot
  be sized from a reference, and the link must poll.

### Proposed change: `fpga/dual/rtl/ads7038_link.v`

Insert two steps into the set-up after PIN_CFG:

1. write GENERAL_CFG = 0x02;
2. read GENERAL_CFG, repeatedly, until bit 1 reads 0 on **both** converters.

The second read is the first one with a valid answer. `init` grows from 0..5 to 0..7, with 7 = finished.

```diff
@@ :13-18 (comment)
 //   once, after reset (24-bit register writes: 0x08, address, data [p23]; the same go to both converters):
 //       PIN_CFG  0x05 = 0x60   inputs 5 and 6 are digital pins              [p36]
+//       GENERAL_CFG 0x01 = 0x02  CAL: calibrate the offset                  [p15 7.3.4, p33-34; order: p25 fig 7-13]
+//       read GENERAL_CFG (0x10, 0x01, 0x00), again and again, until CAL reads 0 on both converters. The answer
+//       comes in the first 8 bits of the NEXT frame [p23 fig 7-11], so the first read's answer is ignored. The
+//       datasheet gives no time for the calibration, so it is polled [p15]. If CAL never clears, "ready" never
+//       rises and the channel never runs (status bit 8 stays 0).
 //       GPIO_CFG 0x07 = 0x60   ... and outputs                              [p36]
@@ :45-52
-    reg [2:0]  init;                        // which set-up write comes next; 5 = finished
+    reg [2:0]  init;                        // which set-up step comes next; 7 = finished
+    reg        polled, cal_a, cal_b;        // a GENERAL_CFG read has been sent; its CAL bit as each converter sent it
@@ :53-61
     function [23:0] setup(input [2:0] k, input [1:0] f);
         case (k)
             3'd0: setup = 24'h08_05_60;
-            3'd1: setup = 24'h08_07_60;
-            3'd2: setup = 24'h08_09_60;
-            3'd3: setup = {16'h08_0B, 1'b0, f, 5'b0};
+            3'd1: setup = 24'h08_01_02;                 // GENERAL_CFG: CAL
+            3'd2: setup = 24'h10_01_00;                 // read GENERAL_CFG
+            3'd3: setup = 24'h08_07_60;
+            3'd4: setup = 24'h08_09_60;
+            3'd5: setup = {16'h08_0B, 1'b0, f, 5'b0};
             default: setup = 24'h08_10_02;
         endcase
     endfunction
@@ :65 (reset)
-            state <= S_GAP; init <= 0; ...
+            state <= S_GAP; init <= 0; polled <= 1'b0; cal_a <= 1'b1; cal_b <= 1'b1; ...
@@ :73-77 (S_GAP)
-                    if (init != 3'd5) begin                              // set-up write
+                    if (init != 3'd7) begin                              // set-up write or read
                         phase <= 2'd2; bits <= 6'd24; out <= setup(init, filt); mosi <= 1'b0;
-                        if (init == 3'd3) filt_set <= filt;
+                        if (init == 3'd5) filt_set <= filt;
                     end else if (rewrite) begin                          // a changed filter setting
-                        phase <= 2'd2; bits <= 6'd24; out <= setup(3'd3, filt); mosi <= 1'b0; filt_set <= filt;
+                        phase <= 2'd2; bits <= 6'd24; out <= setup(3'd5, filt); mosi <= 1'b0; filt_set <= filt;
@@ :86-88 (S_SHIFT, rising clock edge)
                 if (div == DIV / 2 - 1) begin sclk <= 1'b1; sha <= {sha[10:0], miso_a}; shb <= {shb[10:0], miso_b}; end
+                // the 7th bit of a 24-bit frame is bit 1 of a register read's answer: CAL [p23 fig 7-11, p33]
+                if (div == DIV / 2 - 1 && bits == 6'd18) begin cal_a <= miso_a; cal_b <= miso_b; end
@@ :96-101 (S_LATCH, a write finished)
                 if (phase == 2'd2) begin                                 // a write is finished
                     cs_n <= 1'b1; state <= S_GAP; div <= 0;
-                    if (init != 3'd5) begin
-                        init <= init + 1'b1;
-                        if (init == 3'd4) phase <= 2'd1;                 // next: a frame that asks for input 0, then hold
+                    if (init == 3'd2) begin                              // a GENERAL_CFG read: go on once CAL has cleared
+                        polled <= 1'b1;
+                        if (polled && !cal_a && !cal_b) init <= 3'd3;
+                    end else if (init != 3'd7) begin
+                        init <= init + 1'b1;
+                        if (init == 3'd6) phase <= 2'd1;                 // next: a frame that asks for input 0, then hold
                     end else begin rewrite <= 1'b0; phase <= 2'd1; end
```

`sha` and `shb` keep the last 12 bits of a frame, so the first 8 bits, where the register comes [p23], are lost.
That is why the bit is caught separately.

A poll frame is 22 + 96 + 1 = 119 clocks, 3.3 µs. Each poll frame also starts a conversion in manual mode. That
is expected to be harmless, but the datasheet does not say so (see the risks below).

### The converter stand-ins must change in the same commit (or the benches hang or lie)

All three converter models shift out conversion data in every frame and ignore `0x10` reads:

- `sim/14_closed_loop/sim.cpp:280-301`;
- `fpga/dual/tests/quad_enc_adc_adc.cpp:96-106`;
- `fpga/dual/tests/channel_core_props_harness.cpp:52-80`.

With the change, the link would read bit 10 of some conversion result as "CAL". It would either pass by chance or
wait forever. Each model needs:

- a read: on CS rising after 24 bits with opcode 0x10, the next frame's first 8 bits are `reg[addr]`;
- a write to 0x01 that sets bit 1 and clears it after K frames (K = 3: a stand-in, no reference).

### Test that proves it

**Bench, exact: `fpga/dual/tests/test_quad_enc_adc.py` rule `setup`.** The expected sequence (line 637) becomes:

1. `0x080560`
2. `0x080102`
3. `0x100100` × (K + 2)
4. `0x080760`, `0x080960`, GPO_VALUE, `0x081002`

The known answer is K + 2 read frames when CAL clears after K frames.

New planted faults:

- the converter never clears CAL: `ready` must never rise, and no `done` follows;
- the link moves on after the first read, with `polled` dropped: the rule must fail with K ≥ 1.

The existing plant that matches `if (init == 3'd4) phase <= 2'd1;` (line 823) must be rewritten to the new text
(`init == 3'd6`). Otherwise the planted-fault step reports "not found" or, worse, passes without testing anything.
The plant on `default: setup = 24'h08_10_02;` (line 803) still finds its text, because the diff leaves that line
as it is; it should still be rerun to confirm it trips `setup`. Check how test_quad_enc_adc.py treats a plant whose text is missing before
relying on it.

**Closed loop:** sim.cpp's summary line (sim.cpp:531) prints the registers. Add `reg[1]`, and lessons 14 to 16
must give the same figures. Only the start-up time grows, by (K + 3) × 3.3 µs ≈ 20 µs.

### Logic and timing

- Per link: 3 flip-flops, a 3-bit init that now goes to 7 (the same width), two more entries in `setup()`
  (about 6 LUT4 on the 24-bit mux), the bits == 18 capture (about 3) and the poll condition (about 3). That is
  about **20 to 30 places per link, 40 to 60 for the design**.
- Timing: small, on the link's own state, away from the slowest path.

### Risks and interactions

- **Unverified against the datasheet**:
  - whether a calibration started in manual mode survives the later SEQUENCE write;
  - whether conversions started by the poll frames' CS edges disturb the calibration.

  The datasheet is silent on both. Bench check on a real part: read the bus voltage at 0 V input, with and without
  CAL.
- A converter whose MISO is stuck high, or not fitted, now holds `ready` low for ever. That is safe, since
  `adc_ready` gates `run_req` (channel_core.v:305), and it shows as status bit 8 = 0 (channel_core.v:324: bit 8
  is `adc_ready`; bit 7 is `tripped`). Today the same board would
  start, with nonsense readings. Lesson 21's "data wire stuck at 0 or 1" faults are injected mid-run, after
  set-up, so they are not affected.
- **DRV8353 wiring** puts the link in reset while the driver is being configured (`rst || drv_busy`). That redoes
  the whole set-up, CAL included, each time the driver is configured, for example after sys_ok drops. That is
  harmless and about 20 µs longer.
- The lesson 22 error model (sim.cpp, on that branch) assumes a post-calibration ±2 steps. That assumption becomes
  true with this change. Lesson 22's README should then drop its caveat.

---

## E. SENSE_LIMIT 5 A to 6.4 A (993 to 1271)

### What and why

`SENSE_LIMIT` (channel_core.v:33, marked PLACEHOLDER) is how far ia + ib + ic (with C put back to A and B's
moment) may be from zero before a period counts towards a sensor fault. Lesson 22 (branch
worktree-agent-aaabf56e3ba05300d, README "Not failures, but to settle", run.py:796-798) gives a figure with its sum:

| Part of the sum | Amount |
|---|---|
| the parts' mismatch: 2.59 % of the 76 A peak | 1.97 A |
| what perfect parts leave at speed, 99 periods of 100 ("phase C read 5.3 µs late") | 4.05 A |
| four times the noise | 0.34 A |
| **Total** | **6.4 A** |

- The FPGA's scale is 32768 = 165 A, so 6.4 × 32768 / 165 = 1271.0, giving **1271**.
- With perfect parts the sum already goes over 5 A at speed (4.6 A for whole stretches), and up to 8.0 A in single
  periods with mismatched parts. It never reached 16 periods in a row (5 at most), so no false alarm was seen.
- Keep `SENSE_N` = 16. HANDOVER S2-14 and line 2645 carry the same item.

### Files and lines

```diff
@@ fpga/dual/rtl/channel_core.v:33
-    parameter signed [15:0] SENSE_LIMIT = 16'sd993,      // 5 A                              PLACEHOLDER
+    parameter signed [15:0] SENSE_LIMIT = 16'sd1271,     // 6.4 A: parts' mismatch 1.97 A + what perfect parts leave
+                                                          // at speed 4.05 A + 4 x noise 0.34 A (lesson 22). Re-derive
+                                                          // if C_LATE changes (review fpga-11)
```

After lesson 22 is merged:

- `sim/22_tolerances/run.py:773-774` hard-codes `993` and the text "5 A, a placeholder". It should read the figure
  from channel_core.v, the way `sim/10_current_sensing/dual.py:150` does. Otherwise its check 5 keeps judging
  against 5 A.
- `fpga/trial/rtl/trial_top.v:9` (993) is the trial and stays as it is.

### Test that proves it

1. **Bench, exact: `test_channel_core_props.py`, new rule `sense`.** Fixed converter codes with a static imbalance
   in C, the compare value held, and the motor still, so the C_LATE term is 0. One converter step is 16 Q15
   counts (0.0806 A).
   - Known answer: **79 steps (1264 counts, 6.37 A) never sets status bit 6, and 80 steps (1280, 6.45 A) sets it**
     on the 17th period after the imbalance starts (SENSE_N = 16, then `sense_bad` and the safety tick).
   - Planted fault: 993 put back. Then 79 steps trips, and the rule must fail.
2. **Lesson 22, check 5** (after the merge): "no false alarm" with the largest sum under 6.4 A, and fewer than 16
   periods in a row at speed.
3. **Lesson 21, faults table, row "the same at 20 A, winding with half"** must still be stopped by the
   three-currents check in at most 16 + 3 periods (0.95 ms). By hand, the blind winding carries about 10 A, which
   is over both 5 A and 6.4 A from the first period, so the count is the same.
4. `sim/10_current_sensing/dual.py` reads SENSE_LIMIT and prints "% of rotor angles over the limit". Its figures
   change; check that none of its checks used the 5 A as a pass line (lines 662-688 print it; I did not see a
   `check()` on it).

### Logic and timing

A constant changes: 0 places, no timing effect.

### Risks and interactions

- **C_LATE (fpga-11)**: the 4.05 A "phase C read 5.3 µs late" term was measured with C_LATE = 27, which corrects
  for 5.27 µs while C is really read 1.97 µs after A and B. Much of the 4.05 A may be that over-correction. If the
  C_LATE item goes in first, re-run lesson 22's check 5 and re-derive. The limit could then come down, which makes
  the check more sensitive. **Order: C_LATE, then E, then re-derive.** Until then 1271 is the conservative
  (looser) figure.
- A looser limit means a sensor gain fault worth under 6.4 A of imbalance goes unseen. At 76 A that is an 8 % gain
  error.
- The 76 A in the sum follows register 32. If i_max's default drops to 66 A (lesson 22, failure 1, "or FPGA"), the
  mismatch term falls to 1.71 A.
- The slow filter (A) smooths the readings, so the at-speed term should be smaller there. Not checked.

---

## F. Inductance noise on the 16 µH motor (identify.v)

### What and why

Lesson 22, failure 2: one board of twelve read the 16 µH motor's inductance at **−14.7 %**, outside lesson 16's
10 %.

`identify.v` forms the area as n × i2 − Σ i (identify.v:137, mu = n × i2). Here i2 is the average of the last 32
readings, and it enters the sum n = 384 times. Its noise is then counted 384 times:

  σ × √(n²/32 − n) / (√8 × Δi) / τ        (τ = L/R in PWM periods; run.py on the lesson 22 branch, about line 656)

That works out at 5.9 % by hand and 4.7 % rms simulated (run.py:656-663).

Lesson 22 proposes either:

- (a) eight times as many repeats: the noise falls by √8, so 4.7 to 1.7 %, and 5.9 to 2.1 % by hand; or
- (b) forming the sum without the final current (second half of the step less the first half).

**(b) is biased, by my hand sum.** Σ₂ − Σ₁ equals the true area less twice the tail area after the "settled"
point, a relative error of about −2·e^(−t_s/τ):

- For the 16 µH motor (τ ≈ 7.6 periods, t_s ≥ 128 periods) that is nothing.
- For the 900 µH servo (L/R = 51 periods: 900 µH / (350 + 3.2) mΩ / 50 µs; identify.v:229-230 and lesson 16
  README, the paragraph after finding 12, give the same 51) t_s may be only 2.5 τ: about −16 %.

That is why lesson 16 made the step run twice as long as it takes to look settled. So **(a)** is proposed.

### Proposed change: 64 repeats in place of 8

The offset of an eighth of a converter step (identify.v:144-146) still cycles through 8 places, so the converter-step averaging of lesson 16, finding 12,
is kept. The ratios divide out unchanged.

`fpga/dual/rtl/identify.v`:

```diff
@@ :141-152
-    // THE STEP IS MADE EIGHT TIMES, each a little higher than the last, and the eight are added up (2026-12-10).
+    // THE STEP IS MADE 64 TIMES: eight rounds of the eight places below, added up. Eight were not enough on a 16 uH
+    // motor: the final current's noise enters the sum hundreds of times, and one board in twelve read L 14.7 % out
+    // (sim/22_tolerances, failure 2). 64 cut that noise by sqrt 8 (4.7 % to 1.7 % rms, lesson 22's figures).
+    // Cost: about 3 s more per identification.
     ...
-    reg [2:0]  rep;
+    reg [5:0]  rep;                                  // 64 repeats; rep[2:0] is the place across one converter step
     reg [23:0] sh_q, sh_acc;
-    wire [23:0] sh_next = sh_acc + sh_q;
+    wire [23:0] sh_next = (rep[2:0] == 3'd7) ? 24'd0 : sh_acc + sh_q;   // back to the first place after each eight
     wire signed [15:0] sh = sh_acc[23:8];
-    reg signed [43:0] area_acc;
-    reg signed [19:0] di_acc;
+    reg signed [46:0] area_acc;                      // 3 bits more: 64 areas
+    reg signed [22:0] di_acc;                        // 3 bits more: 64 rises
@@ :238-240 (ACC)
-                    if (rep == 3'd7) begin vd_set <= vb; st <= DIV1; end
+                    if (rep == 6'd63) begin vd_set <= vb; st <= DIV1; end
                     else begin sh_acc <= sh_next; vd_set <= va + $signed(sh_next[23:8]); restart_settle; st <= STEP; end
@@ :242-249 (DIV1, DIV2): the same ratios, scaled back by 8 so the 48-bit divider still fits
-                    if (di_acc <= 0 || vb <= va) ...
-                    else begin num_in <= {17'd0, vb - va, 15'd0}; den <= {12'd0, di_acc}; ...
+                    if (di_acc <= 0 || vb <= va) ...
+                    else begin num_in <= {17'd0, vb - va, 15'd0}; den <= {12'd0, di_acc[22:3]}; ...   // di_acc / 8 = the old eight-rise sum
 ...
-                    r_dv <= vb - va; r_di <= di_acc[18:3]; ...
+                    r_dv <= vb - va; r_di <= di_acc[21:6]; ...                                         // the mean rise, as before
 ...
-                    num_in <= area_acc[43] ? 48'd0 : {area_acc, 4'd0}; den <= {12'd0, di_acc}; ...
+                    num_in <= area_acc[46] ? 48'd0 : {area_acc[46:3], 4'd0}; den <= {12'd0, di_acc[22:3]}; ...
```

Notes on the diff:

- Dropping 3 low bits of `area_acc` and `di_acc` loses at most 7/8 of a count out of sums of thousands. That is
  negligible, but it should be stated in the comment.
- The DIV1 line with `di_acc <= 0` already compares the full width.
- Lines 197 (start) and 244 keep their meaning. `r_di` keeps its meaning (the mean rise), so `sim/16_identify/run.py`
  and the host's conversion do not change.

Better still is a parameter `REPS_LOG2` (3 or 6) with these widths derived from it. Then the old behaviour can be
rebuilt for comparison. The default must be the board's value (6), so the simulations test the design as built.

### Test that proves it

1. **Lesson 22, `run.py 12`** (all 12 boards on the first motor, after the merge).
   - Known answers: check "L, the noise's part" is by hand 5.9 / √8 = **2.1 % rms**, simulated expected about 1.7 %,
     within a factor of 2.
   - "L against lesson 16's 10 %": every board inside.
2. **Lesson 16 `run.py`** with perfect parts: all 50 checks still pass. The L figures move by the noise-free method
   only, which should not change, because 64 repeats are 8 rounds of the same 8 places. Its stated run time goes
   from about 1.1 s to about **4.3 s**: lesson 16 finding 12 gives 0.4 s for 7 more repeats, about 57 ms each, × 56.
3. **test_channel_core_props / identify bench**: none exercises identify's repeat count directly that I found. The
   lesson runs are the test.

### Logic and timing

- +3 bits each on `rep`, `area_acc` and `di_acc`: +9 flip-flops and about +9 adder cells, plus a 3-bit compare and a
  24-bit mux (the zero on wrap, which yosys may fold into a reset-like enable), about 6 LUT4.
- identify.v is shared by both channels, so this counts once. **About +15 places.**
- Timing: the adders grow by 3 bits. They are not on the slowest path.

### Risks and interactions

- **It may not be enough.** Lesson 16 gives this motor a method error of +7.1 % with perfect parts. With 1.7 % rms
  of noise, the 10 % line is only about 1.7 σ above the bias, so a few boards in a hundred could still read over
  +10 %.
- **The −14.7 % board does not fit the noise alone.** It is 21.8 % below the perfect-parts +7.1 %, which is 4.6 ×
  the 4.7 % rms. The cause of that one board may be something else, such as the R gain error of that board (±1.9 %)
  or the converter's INL. Worth looking at in lesson 22's per-board output before trusting the fix. Not run here.
- **Simulation cost.** Identification's step 2 is the longest part of lessons 16 and 22. Making it 8 times longer
  will make those lessons roughly 3 to 4 times slower: lesson 22's 60 boards were already 25 min on 16 idle cores.
  Given today's crash, this is a real cost. A `REPS_LOG2` parameter would allow a quick run at 3, but the run that
  counts must be at 6.
- Register 32 against inductance (owner decision 1, lesson 01) will use the measured L. A less noisy L helps that
  decision.
- Lesson 21's "run into a turning motor" and the speed bound from the flux do not touch step 2.

---

## Totals and order

| Item | Places (estimate, not built) | Flip-flops | Timing |
|---|---|---|---|
| A SAMPLE_LAG_SLOW | +16 | +4 | none |
| B min on-time | about +20 | 0 | none |
| C counter width | about −10 to −20 | −24 | none |
| D CAL poll | +40 to +60 | +6 | none |
| E SENSE_LIMIT | 0 | 0 | none |
| F 64 repeats | +15 | +9 | none |
| **Total** | **about +70 to +100** | about −5 | slowest path untouched (65.7 MHz on seed 1) |

These are hand estimates from reading the RTL; `fit.py` and `build.py` were not run. Against `fit.py`'s 17,436
places and its 18,000 line this is well inside. But the README (fpga/dual/README.md:166-177) shows 17,436 placed
and 18,759 did not, and puts the real limit "somewhere between 76 % and 81 % of the part"; other wiring items (drv8353_cfg, sys_ok, speed bound, fold-back, over-temperature) compete
for the same room. When the machine can take it, run `fit.py` and then `build.py` once after all the w0x items, not
after each one.

Suggested order:

1. **C**, then **B**: the same file and one test run.
2. **A**.
3. **E**, after the C_LATE item (fpga-11) and the lesson 22 merge.
4. **D**: needs the three converter models changed together.
5. **F**: the most simulation time; after the lesson 22 merge.

Docs to update with them:

- `board/decisions.md` 36 l (line 932) and 36 m (the 5.3 µs there is also fpga-11's error);
- `fpga/dual/INTEGRATION-TODO.md` lines 7-9 and 12;
- `board/HANDOVER.md` S2-14 and S3-15;
- the pwm3.v comments that review docs-or-check-22 and 23 found off: the real dead time is DEAD + 1, and the duty
  formula.

## What this study does not cover

- Nothing was simulated, synthesised or built. Every count, place estimate and "known answer" above is by hand from
  the RTL and the lesson texts, or from a 40-line scratch Python model of one pwm3 leg (B only). That model is not
  the RTL.
- No new datasheet was downloaded. Both gaps (the DRV8353's minimum pulse and the ADS7038's calibration time) are
  absent from the datasheets in `docs/datasheets`, not merely unread.
- Lesson 22's other items (the 66 A i_max or the 20.5 kΩ trip resistor, 0.1 % rail resistors) belong to other
  plans.

## Reviewed (2026-12-10)

Every line number, figure and datasheet page above was checked against its source: channel_core.v,
ads7038_link.v, foc_core2.v, identify.v, pwm3.v, the tests, lesson 03 DUAL.md, lesson 16 README, lessons 21 and 22
on their branches (git show), review lessons-dual fpga-8 to 13, decisions.md, HANDOVER, INTEGRATION-TODO,
drv8353.pdf p12, p13, p37 and ads7038.pdf p5, p15, p22-29, p33-34 (pdftotext). The B and C known answers were
rechecked with a reviewer's scratch cycle model of pwm3 and deadtime, which is not the RTL. Nothing was built or
simulated. What was corrected:

1. **B, a bug in the proposed deadtime diff.** The turn-on branches re-fire while the switch is already on, so
   `t <= MINON` reloaded every MINON + 1 clocks and the hold delayed the end of EVERY pulse by 0 to MINON clocks.
   At MINON = 8 that gave c = 9 a pulse only every other period, no low pulse at c = 892, and a duty error on long
   pulses. Fixed by adding `&& !h` / `&& !l` to the turn-on branches; a second planted fault is added for it. With
   the guard, the model confirms the stated known answers (9 clocks at c = 9 and 892, none at c = 8, old pulses
   for 13 <= c <= 888, a 0 to 17 change gives 9 not 1). It also confirms the 1-clock pulses today and the C
   figures (301 clocks; 45 with an 8-bit counter).
2. **D, status bit.** `adc_ready` is status bit 8, not 7 (channel_core.v:324). Corrected in the diff comment and
   the risks.
3. **D, datasheet pages.** p28 is the autonomous-mode flowchart (figure 7-17), not auto-sequence; turbo comparator
   is p29 figure 7-18.
4. **D, planted faults.** Only the line 823 plant loses its text; the `default:` line (803) is unchanged by the
   diff.
5. **D.** "Each poll frame starts a conversion, which does no harm" was stated without a source, and it
   contradicted the study's own list of unverified points. It is now marked as not confirmed.
6. **A, timing table.** 502 and 268 clocks are when the compare values are written; `done` is at about 435 and
   201 clocks.
7. **F.** The repeat offset is an eighth of a converter step, not a quarter. The noise formula lacked "÷ τ".
   The servo's 51 periods are now cited to where that figure is actually stated.
8. **Totals.** The places add to about +70 to +100, not +70 to +90. The README's limit was shown in quotation
   marks but was not its wording; it is now quoted correctly.

Checked and found right: 58 and 292 clocks (1.61 and 8.1 µs), 3.44 / 0.32 / 0.88 A, 16.6 µs, 6.9°, the
L + 2 / L + 73 frame count, 66 clocks, 398 clocks spare, the 8-bit `lag` and line numbers, the regex in sim/10
dual.py, DRV8353 tPD 200 ns typical (p12), tDEAD 50 to 400 ns (p13), the p37 deglitcher text with no figure (and
none anywhere else in the datasheet). Also right: ADS7038 V(OS) ±2 LSB post-calibration only (p5), §7.3.4 on p15,
GENERAL_CFG 0x01 with CAL in bit 1 (p33-34), the read opcode 0x10 and next-frame answer (p22-23), and no
calibration time anywhere in the datasheet. On E: 1271 = 6.4 A, 16 counts per step, 1264 / 1280 counts. On F:
lesson 22's 1.97 + 4.05 + 0.34 A, 5.9 / 4.7 / 1.7 %, −14.7 %, +7.1 %, n = 384, τ = 7.6 periods for the 16 µH
motor, and 1.1 s + 56 × 57 ms ≈ 4.3 s. The lesson 21 row (0.94 ms, 16 + 3 periods) and the fit and timing
figures from fpga/dual/README.md also check out.
