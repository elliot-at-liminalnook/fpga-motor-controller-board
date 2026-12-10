# w06-detect: a check on the position sensor (lost at low speed, slow false counts)

Study for the FPGA wiring plan. Nothing in the project was changed. No simulation, build or synthesis was run. The
figures marked "logs" come from reading the CSV logs that lesson 21's last run left on disk
(`.claude/worktrees/agent-a5f06cdf5fdd45424/sim/14_closed_loop/build/faults_*.csv` and `limits_*.csv`). The check
proposed here was replayed on those logs by a small script (one pass over each file, no simulator). The scripts
are in `/tmp/claude-1000/s/375823816851/scratchpad/w06/` (`resid_v4.py`, `pick4.py`, `steady4.py`, `resid_v5.py`).

**What to take away.**

- The FPGA can tell that the angle it is using is wrong by comparing the voltage it applies with the voltage
  the motor should need. The cheap, clean signal is the d-axis voltage `vd` (defined under "Terms" below). For
  this motor it carries the fault and almost nothing else.
- It has to be compared **in volts, not in fractions of the bus**. Done in fractions, the replay gave false
  faults in two normal runs: lesson 15's 36 V battery and lesson 21's 18 V brown-out. Done in volts, it gave
  none in any normal run.
- With the limits below, the replay caught three faults. Times here count the safety block's 3 periods. A
  cable pulled out at 1,960 rpm was caught after 1.3 ms (both halves) to 1.6 ms (d half alone); by hand,
  1.6 ms. A cable pulled out at about 500 rpm (470 rpm in lesson 21's README) was caught after 4.3 ms; that one
  is marginal. The slow 400-count error was caught 12.7 ms after it began (by hand, 11.4 ms). That is before the
  torque reversed, which happens at about 14.6 ms.
- A rotor that ends up **held still** at the frozen angle cannot be told apart from a stalled motor by any
  voltage. Below about 470 rpm (peak) this check sees nothing, by design.
- **The limits are for the D5065 motor.** Of lesson 16's five motors, at that lesson's own test currents the
  servo motor would get a false q fault (and is marginal on d). At 70 A the hub and joint motors would get
  false faults too (table in section 5). The limits must become per-motor settings before the check means
  anything for other motors.
- **Cost: about 200 logic places a channel for the d half alone, about 350 with the q half.** The room left is
  about 560 to 640 places below `fit.py`'s line, and other wiring items want some of it. So the d half is the
  recommendation, and `fit.py` and `build.py` decide.

## Terms (once each)

- **d and q axes.** The current loop (`foc_core2.v`) turns the three phase currents into two numbers that rotate
  with the rotor. `d` points along the magnets; `q` is at right angles to them and makes the torque. `vd` and
  `vq` are the voltages the loop asks for on each axis. They are Q15 fractions, where 1.0 = bus / sqrt 3.
- **Back-EMF.** The voltage a turning motor makes, here `ωψ`: electrical speed (rad/s) times the magnets'
  flux. For the D5065 it is 2.14 mV per rpm at the peak of one phase (3.70 mV per rpm between two wires, lesson
  21 README).
- **`ff` (feed-forward).** `channel_core.v` line 182: the back-EMF that the FPGA *expects*. It is worked out each
  period as (how far the encoder moved) x `kff` (register 29).
- **Residual.** What is left of the applied voltage after the expected parts are taken away. With a correct angle,
  the steady-state motor equations (lesson 05's plant) give:

      vd = R id - ωL iq                 (no back-EMF on d)
      vq = R iq + ωL id + ωψ            (ff stands for the last term)

  So with a correct angle, `vd` and `vq - ff` stay small: a few volts, set by resistance and inductance.
- **Up/down counter.** It adds 1 for each PWM period (50 µs) in which a residual is over its limit, takes 1 away
  for each period in which none is, and stops at 0. The fault is set when it reaches N. This is what "over several
  periods" means here. Unlike a count "in a row", it still adds up when the signal swings, as it does with a
  frozen sensor.

## 1. What the change must do, and why

**The findings.**

- Lesson 21 (branch `worktree-agent-a5f06cdf5fdd45424`, commits 9e5d01e and 2175c2e; `sim/21_faults/README.md`).
  - Finding 5: "A position sensor that fails at low speed is not noticed at all."
  - Finding 6: "A slow error in the position (400 counts over 20 ms) reverses the torque and is not noticed
    either."
  - Part 5's table has two FAIL rows, both "is that detected? no". Proposal E says: "Compare `vq - ff` and
    `vd` with a limit for a number of periods, as the three-currents check does, and set `fault_sense`."
- `board/reviews/audit-2026-12-10.md`, finding 27 ("A dead or unplugged encoder is not detected"). Its verifier
  rejected two of the audit's proposed cures, and this design avoids both:
  - "A = B = Z = 1 for a while": a healthy encoder can rest in that state.
  - "current with no movement": that is normal holding in position mode.
- The scratch list (`integration_todo.md`, lesson 21 line): "encoder-loss/slow error detection via vq-ff and vd
  over several periods."

**What happens today** (`channel_core.v`, the angle at lines 136-142, `turn` at 177; `speed` comes from
`motion.v`, instance at 302-303). Pull the cable out, and A, B and Z go to a steady high. On this board that is
the work of the bias resistors on each pair, not of the receiver: they put 1.65 V between the wires
(`board/dual/circuit.py` lines 570-582). The receiver's own fail-safe is promised for open inputs only
(AM26LV32E, SLLS849E p1, "Open circuit fail-safe", and p8 section 8.3.2; re-read for this review). Audit 27 credits
the receiver; its verifier notes the bias sets the level. Either way the count freezes. `turn`, `ff` and `speed` read 0. The loop then holds its
current at one fixed angle, like a stepper motor. The safety block (`fpga/trial/rtl/safety.v`) has three latched
faults: overcurrent, link lost, and the three currents not adding up to zero. None of them sees this.

**What the change must do.**

1. Each PWM period, once the loop's voltages are new:
   - work out the d residual `rd = |vd| x bus`, and optionally the q residual `rq = |vq x bus - ff x bus_kff|`;
   - convert both to volts;
   - compare each with a limit made of three parts: a fixed floor, a part that grows with speed, and a part
     that grows with current.
2. Count the result in an up/down counter. At N, hold a "position bad" signal until the channel is off.
3. That signal joins `sense_bad`, so the existing safety block switches the bridge off and latches
   `fault_sense` (status bit 6), exactly as it does for the three-currents check.
4. Also latch a new status bit 11, so the host can tell an angle fault from a current-sensor fault. It is
   cleared by 'clear faults', as bit 6 is.
5. Check only when the numbers mean something:
   - the loop is working (`going`);
   - not identifying (`ident_active`, `ident_open`);
   - no trip (`t2`, `tripped`) and no gate-driver fault (`nf2`);
   - a back-EMF constant has been set (`kff != 0`). Lesson 14 never sets one, so `ff` is 0 there.
   - Hold the count, without adding or clearing, while either voltage is at its clamp (±32767). There the loop
     is not controlling the current, and the motor equations do not apply.

## 2. The hand calculation

**What a frozen sensor does.** `ff = 0`, and the FPGA's frame stands still while the rotor turns. In that frame
the back-EMF is a vector of size `ωψ` that turns round. Its d part is `ωψ sin δ(t)`, where δ is the angle error,
and it grows steadily. The currents are DC in the FPGA's frame, so the `ωL` terms vanish. So:

    rd = |ωψ sin δ(t) + R id|,  with id = 0 below base speed:  rd swings between 0 and ωψ.

The limit with `ff = 0` is just the floor V0 (= 1.0 V). So:

- **Never detected below `ωψ = V0`**, which is 1.0 V / 2.14 mV per rpm = **468 rpm**.
- The fraction of each electrical turn spent over the limit is f = 1 - (2/π) asin(V0/ωψ). The up/down counter
  rises only while f > 1/2. So detection is **sure above √2 x V0 / 2.14 mV per rpm = 661 rpm**.
- The time to detect is N / (2f - 1) periods, plus safety.v's 3 (TRIP_N).
  - At 1,960 rpm (lesson 21, `enc_low`, channel 1): ωψ = 4.19 V and f = 0.847, so 20 / 0.693 = 28.8 periods,
    plus 3: **1.59 ms**.
  - Replay of the logs: the counter reached 20 at 1.12 ms after the fault with both halves (1.42 ms with the
    d half alone), plus 0.15 ms: 1.27 to 1.57 ms, 20 % to 1 % under the hand figure.
- **A rotor caught and held still** at the frozen angle (lesson 21: "caught like a stepper", below 692 rpm at
  30 A) has ωψ → 0. Then `vd = R id = 0`, which is exactly what a stalled motor with a working sensor shows.
  **No voltage check can see this.** It needs the index pulse (below) or a rule about how long a stall may last.

**What a slow false count does** (lesson 21, `enc_drift`, channel 2). There are 400 false counts over 20 ms, from 60 ms,
while the motor speeds up from about 1,700 to 2,500 rpm (the log: 1,699 rpm at 60 ms, 2,408 at 70 ms, 2,485 at
72.5 ms). The false counts run the same way as the true ones, so the encoder reads one count a period fast. That is one count each PWM period, so δ grows by 400 x 7 x 360 / 8192 / 20 ms =
**6.15° per ms**. In the FPGA's frame, with iq held at 30 A:

    rd = ωψ sin δ - ωL iq          limit_d = V0 + ffV/2 + |id|/4

At 2,400 rpm:

| quantity | value |
|---|---|
| ωψ | 5.13 V |
| ωL iq | 0.84 V |
| ff, as the FPGA reads it (5.13 V plus the false count's 0.31 V) | 5.44 V |
| sin δ needed to pass the limit: (1.0 + 2.72 + 0.84) / 5.13 | 0.890 |
| δ at which it passes | 62.9° |
| δ when the counter reaches 20 (1 ms later) | 69.0° |
| time after the drift starts, plus 3 periods | 11.22 + 0.15 = **11.4 ms** |
| replay of the logs | 12.53 ms + 0.15 = 12.7 ms (12 % later) |
| torque turns negative (δ = 90°) | 14.6 ms after the start; the log shows true iq crossing zero at about 74.6 ms, that is 14.6 ms |

So by hand the check stops the channel while the torque is down to about a third (cos 69° = 0.36), **before it
reverses**. In the replay it acts later, when δ is about 78° and the true torque current is down to a fifth (the
log: 6.3 A of 30 at 72.53 ms).

**What a correct angle gives** (the false-fault side), for the D5065 at up to 70 A:

- d axis: `|R id - ωL iq|`.
  - `ωL iq / ωψ = L iq / ψ`, which is 0.38 at 70 A (16 µH x 70 A / 2.917 mV s).
  - The ff/2 term allows 0.5. In the logs the worst at top speed is 14.4 V against a limit of 18.3 V, a
    ratio of 0.79 (60 A braking at 15,500 rpm, `brake_open2_fast`).
- q axis: `|R iq + ωL id + dead-time + (kff error) ωψ|`.
  - `R x 70 A` = 2.95 V, against an allowance of 0.075 Ω x 70 A + V0 = 6.25 V.
  - Dead time is about 0.42 V a phase at 50 V (15 clocks of 1800, x the bus); its fundamental is about 0.54 V.
  - ωL id appears only with field weakening, and then the allowance is ff/2.

## 3. Why volts and not fractions of the bus (found by the replay)

The first version compared `vd` and `vq - ff` as they stand, in fractions of the bus. Replayed on the logs, it
set a false fault in two normal runs:

- lesson 15's `limits_low`: a 36 V battery with 0.1 Ω, so the bus sags under load;
- lesson 21's `brownout`: the bus at 18 V.

There are two reasons:

1. `R x i` and the dead time are volts. As a fraction of a lower bus they are larger.
2. `kff` (register 29) is a fraction **of the bus it was made for**. Lesson 15 writes the 50.4 V figure even
   when it runs on 36 V, and `identify.v` (line 312) makes it from voltages in fractions of the bus at the time.
   So at 36 V, `ff` is 29 % short of what `vq` needs.

**The cure:** multiply by the bus reading.

- `vd x vbus` and `vq x vbus` are volts.
- The expected back-EMF is `ff x VB0`, where VB0 is the bus code that `kff` was made for: 2408 for 50.4 V. The
  logs show `vbus_code` = 2408 at 50.4 V and 1720 at 36.0 V.
- The products come from the channel's own multiplier block (`mul_dsp.v`), which sits idle for about 1,790 of
  the 1,800 clocks in each period. They cost only the wider choice of inputs in front of it.
- Units: (Q15 voltage x bus code) >> 12. **1 V = 662 units** (32768 x 2408 / 4096 / 29.1 V).

Replayed in volts, no normal run comes near a fault. The worst steady ratio of residual to limit is 0.79, and
the counter never left 0.

## 4. The thresholds, with numbers (D5065, placeholders)

| name | value | units | why |
|---|---|---|---|
| `POS_V0`, the floor | 662 | 1.0 V | Covers the dead-time fundamental (0.54 V), one count of `ff` quantisation (0.31 V at 50 µs) and noise. With 1.25 V the 500 rpm case was caught only after 24.5 ms; with 1.5 V after 25.3 ms, and the drift was then not caught by the d half at all (both halves: at 79.0 ms, after the torque had reversed). (Replay, re-run for this review.) |
| d speed part | `|ffV| / 2` | k_d = 0.5 | L x 70 A / ψ = 0.38 for this motor, plus the kff and bus-reading errors (lesson 22: bus reading -6.1 to +5.4 % at worst by hand, -2.9 to +2.0 % on the drawn boards; kff follows the bus reading's error, up to +6.1 % on one servo board, and is 2.3 to 3.1 % beyond what that explains on the hub and servo motors). k_d = 5/8 gives more margin (worst 0.65) but the d half then never caught the drift (counter peaked at 1); with both halves it was caught at 77.8 ms, after the torque had reversed. |
| q speed part | `|ffV| / 4`; `/ 2` while field weakening (`fast`) | | The q side has no ωL iq. 1/4 leaves 25 % for kff error (for example, kff identified at a bus other than VB0). 1/8 and 3/16 caught the faults at the same times. |
| current part | `|i| >> 2` (in Q15 of 165 A) | 0.075 Ω equivalent | R + board = 0.042 Ω here. Twice that leaves room for the current rising (L di/dt = 2.56 V at the 8 A-a-period slew: 8 periods from 0 to 60 A, but 15 for a reversal from +60 to -60 A; whether the replay's braking runs include a step that large was not checked). |
| `ff` | not clipped at 16 bits: `ff17`, ±65535 | | `ff` clips at 29.1 V (13,600 rpm). Above that the d margin shrank to 0.86 (logs). Unclipped, it is 0.79. |
| `POS_VB0` | 2408 | bus code | 50.4 V: the bus lessons 15 and 21 make `kff` for |
| `POS_N` | 20 | net periods | 1.0 ms at least, then 3 more in `safety.v`. 40 detected the 500 rpm case only at 51.0 ms (25 ms after the fault) and the drift at 73.5 ms (13.5 ms after it began). |

**Replay of the logs** (status bit 11 would be set; times in ms; "–" = never):

| run (lesson 21 unless named) | what happens | d only (POS_Q = 0) | d and q | hand |
|---|---|---|---|---|
| `enc_low` ch 1 | cable out at 1,960 rpm, 43 ms | 44.42 | 44.12 | 44.6 |
| `enc_low` ch 2 | cable out at ~500 rpm, 26 ms | 30.18 | 30.18 | marginal: needs >468 rpm, sure >661 |
| `enc_drift` ch 2 | 400 counts over 20 ms from 60 ms | 72.53 | 72.53 | 71.4 |
| `enc_top`, `enc_burst` | sudden errors at speed | – | – | the overcurrent trip acts first (lesson 21: 95 to 138 µs) |
| `stop_still`; lesson 15 `limits_features` after 260 ms | stop line: bridge off, FPGA still "running" | – | 36.0 / 262.1 | not a sensor fault: `sys_ok`'s job |
| `conv_amp`, `conv_amp_low` | an amplifier stuck | – (counter peaked at 14) | – (peak 14) | the three-currents check and the trip |
| `conv_a`, `conv_b` | a converter's data wire stuck | – (counter peaked at 2) | – (peak 2) | the FPGA's own checks (lesson 21: off after 138 µs) |
| 17 normal runs: `brake_open*`, `brownout`, `heartbeat*`, `short_speed`, `supply_lost`, `trip_*`, `watchdog`, `stop`, `stop_sleep`; lesson 15 `limits_full`, `limits_stops`, `limits_low` | | – (counter 0, worst ratio 0.79, steady) | – (counter 0; the q half reached 0.98 of its limit in the first 0.2 ms of current rising) | – |

**What the replay does not show.**

- **It is not a closed loop.** Once the check stops a channel, the rest of that run would be different. The
  times above are the first moment only.
- `fast` was stood in for by "|id| over 10 A".
- `going` was stood in for by "45 periods after the status shows run and awake". The FPGA's zeroing takes 40
  (`ZERO_SKIP` + 32), so the replay skips about 5 periods the RTL would check. In these runs the current is
  asked for after that, so it should not matter, but it is not the same.
- The d limit's current part used the FPGA's measured `id` (`id_fpga` in the log). The RTL above uses `aid`,
  the size of the asked-for `id`. They differ while the current is moving.
- The q half in `resid_v5.py` is switched off by adding 10^9 to its limit; the "d only" column comes from it.
- The log is read once a period, at the moment nearest to each 50 µs.
- **The limits were chosen on these same runs.** A run that was not used to choose them is the real test:
  lessons 16 and 22, and the closed-loop re-run of lesson 21.
- Lesson 14's runs are not covered: they set no `kff`, so the check is off there.

## 5. The proposed change (NOT applied)

Line numbers are those of `fpga/dual/rtl/channel_core.v` at HEAD `f89fa19`. The audit-fix and lesson-21 merges
touch the same file (lines 271-284 and 305), so the hunks may move.

```diff
--- a/fpga/dual/rtl/channel_core.v
+++ b/fpga/dual/rtl/channel_core.v
@@ -38,7 +38,16 @@ module channel_core #(
     parameter SENSE_N = 16,                               // PWM periods in a row: 0.8 ms         PLACEHOLDER
     parameter EVERY = 20,
     parameter WAKE = 24,                                  // PWM periods: 1.2 ms
-    parameter signed [15:0] I_BRAKE = 16'sd1986           // 10 A: the braking current when a stop is asked for above base speed
+    parameter signed [15:0] I_BRAKE = 16'sd1986,          // 10 A: the braking current when a stop is asked for above base speed
+    // THE POSITION SENSOR'S CHECK (below). Its volts are "check units", 662 to the volt.
+    parameter POS_CHECK = 1,                              // 0: left out (the block tests of the other rules build it so)
+    parameter POS_Q = 0,                                  // 1: the q-axis half too (about 145 more logic places a channel)
+    parameter signed [17:0] POS_V0 = 18'sd662,            // 1.0 V: the floor of both limits               PLACEHOLDER (D5065)
+    parameter signed [16:0] POS_VB0 = 17'sd2408,          // the bus code kff is made for: 50.4 V          PLACEHOLDER
+    parameter [5:0] POS_N = 6'd20                         // net periods over a limit: 1.0 ms at the least PLACEHOLDER
 ) (
@@ -118,7 +127,7 @@
     reg  signed [15:0] ic;
-    reg  sense_bad, sum_off, sample_late;
+    reg  sense_bad, sum_off, sample_late, pos_bad;
     reg  [7:0] lag;
@@ -128,7 +137,8 @@
         if (rst) off_run <= 0;
         else if (done_d[2]) off_run <= !sum_off ? 8'd0 : (off_run == SENSE_N) ? off_run : off_run + 1'b1;
-        sense_bad <= (off_run == SENSE_N);
+        // the three currents not adding up, OR the position sensor's check (below): the safety block treats both alike
+        sense_bad <= (off_run == SENSE_N) || pos_bad;
     end
@@ -144,6 +154,10 @@
     reg  [15:0] angle_then;
     reg  signed [15:0] turn, ff;
+    reg  signed [16:0] ff17;                 // ff not clipped at 16 bits (it clips at 13,600 rpm on this motor): for the check only
+    // The check's products, (Q15 x bus code) >> 12 = volts x 662: vd x bus, vq x bus, ff x VB0, |ff| x VB0, |iq_ref| / 4
+    reg  signed [17:0] pv_d, pv_q, pf_v, pa_v, pa_i;
@@ -167,10 +181,17 @@
     always @(*) begin
         case (mstep)
             4'd1: begin m_a = turn; m_b = kff; end
             4'd2: begin m_a = vd;   m_b = id;  end
             4'd3: begin m_a = vq;   m_b = iq;  end
             4'd6: begin m_a = p_loop >>> 15; m_b = 17'sd28378; end   // x sqrt 3 / 2, for the battery current
+            // THE POSITION CHECK'S PRODUCTS, after the loop has made this period's vd and vq (foc_done):
+            4'd9:  begin m_a = vd;   m_b = $signed({5'd0, vbus}); end
+            4'd10: begin m_a = POS_Q ? vq : 17'sd0;   m_b = POS_Q ? $signed({5'd0, vbus}) : 17'sd0; end
+            4'd11: begin m_a = POS_Q ? ff17 : 17'sd0; m_b = POS_Q ? POS_VB0 : 17'sd0; end
+            4'd12: begin m_a = ff17; m_b = ff17[16] ? -POS_VB0 : POS_VB0; end           // |ff| x VB0, the sign folded in
+            4'd13: begin m_a = POS_Q ? iq_ref : 16'sd0; m_b = !POS_Q ? 17'sd0 : iq_ref[15] ? -17'sd1024 : 17'sd1024; end
             default: begin m_a = iq_want_raw; m_b = $signed({1'b0, cut}); end
         endcase
     end
     always @(posedge clk) begin
         if (adc_done) begin turn <= angle - angle_then; angle_then <= angle; end
-        if (rst) begin mstep <= 0; ff <= 0; vdid <= 0; vqiq <= 0; iq_cut <= 0; i_batt <= 0; end   // i_batt: as (0 + 0) x 28378 was
+        if (rst) begin mstep <= 0; ff <= 0; ff17 <= 0; vdid <= 0; vqiq <= 0; iq_cut <= 0; i_batt <= 0;   // i_batt: as (0 + 0) x 28378 was
+                       pv_d <= 0; pv_q <= 0; pf_v <= 0; pa_v <= 0; pa_i <= 0; end
         else if (adc_done) mstep <= 4'd1;
+        else if (foc_done) mstep <= 4'd9;      // the check's products: foc_done comes about 67 clocks after adc_done, long after step 8
         else case (mstep)                      // the product kept at step n went in at step n - 2
             4'd0: ;
-            4'd3: begin ff <= (ff_w > 34'sd32767) ? 16'sd32767 : (ff_w < -34'sd32768) ? -16'sd32768 : ff_w[15:0]; mstep <= 4'd4; end
+            4'd3: begin ff <= (ff_w > 34'sd32767) ? 16'sd32767 : (ff_w < -34'sd32768) ? -16'sd32768 : ff_w[15:0];
+                        ff17 <= (ff_w > 34'sd65535) ? 17'sd65535 : (ff_w < -34'sd65536) ? -17'sd65536 : ff_w[16:0]; mstep <= 4'd4; end
             4'd4: begin vdid <= m_p; mstep <= 4'd5; end
             4'd5: begin vqiq <= m_p; mstep <= 4'd6; end
             4'd6: begin iq_cut <= m_p; mstep <= 4'd7; end      // of step 4: the torque current x cut
             4'd8: begin i_batt <= m_p[30:15]; mstep <= 4'd0; end      // of step 6
-            default: mstep <= mstep + 1'b1;    // 1, 2, 7: nothing to keep yet
+            4'd11: begin pv_d <= m_p >>> 12; mstep <= 4'd12; end    // of step 9:  vd x bus           (at most 32,760)
+            4'd12: begin pv_q <= m_p >>> 12; mstep <= 4'd13; end    // of step 10: vq x bus
+            4'd13: begin pf_v <= m_p >>> 12; mstep <= 4'd14; end    // of step 11: ff x VB0           (at most 38,528)
+            4'd14: begin pa_v <= m_p >>> 12; mstep <= 4'd15; end    // of step 12: |ff| x VB0
+            4'd15: begin pa_i <= m_p >>> 12; mstep <= 4'd0;  end    // of step 13: |iq_ref| x 1024 / 4096 = |iq_ref| / 4
+            default: mstep <= mstep + 1'b1;    // 1, 2, 7, 9, 10: nothing to keep yet
         endcase
     end
@@ -294,6 +315,52 @@
         end
     end
     assign trip_reset = (pulse != 0);
+
+    // THE POSITION SENSOR'S CHECK (proposed 2026-12-10: lesson 21, findings 5 and 6; audit-2026-12-10, finding 27).
+    // With the angle right, the voltage the loop applies along the magnets is small: vd = R id - speed x L x iq, and
+    // across them vq = ff + R iq + speed x L x id. With the angle wrong, the motor's own voltage (speed x flux) appears
+    // on d by the sine of the error, and on q by its cosine less ff. A sensor that stops (cable out) makes vd swing by
+    // the whole motor voltage; a slow false count makes it grow as the error grows. Compared IN VOLTS (x the bus
+    // reading), not as fractions of the bus: as fractions, a 36 V battery and an 18 V brown-out looked like faults.
+    // Limits (D5065 figures, PLACEHOLDERS):  d: 1.0 V + |ff| / 2 + |id| x 0.075 ohm
+    //                                        q: 1.0 V + |ff| / 4 (/ 2 while field weakening) + |iq| x 0.075 ohm
+    // An up/down count of periods over a limit (1 up, 1 down, not below 0) reaching POS_N holds pos_bad until the
+    // channel is off; the safety block then stops it and sets fault_sense, and status bit 11 says why.
+    // NOT COVERED: a rotor held still at the frozen angle (it looks exactly like a stalled motor); a sensor lost below
+    // 470 rpm on this motor (1.0 V of motor voltage); any motor whose R, L and flux are far from the D5065's.
+    reg  [2:0]  pos_s;
+    reg  signed [17:0] pos_ad, pos_rq, pos_aq, pos_td, pos_tq, pos_ld, pos_lq, pos_aid;
+    reg  [5:0]  pos_run;
+    reg         pos_fault;
+    wire pos_on   = (POS_CHECK != 0) && going && !ident_active && !ident_open && !t2 && !tripped && nf2 && (kff != 16'sd0);
+    wire pos_sat  = (vd == 16'sd32767) || (vd == -16'sd32768) || (vq == 16'sd32767) || (vq == -16'sd32768);
+    wire pos_over = (pos_ad > pos_ld) || ((POS_Q != 0) && (pos_aq > pos_lq));
+    always @(posedge clk) begin
+        pos_s <= {pos_s[1:0], mstep == 4'd15};              // one adder or comparator per clock, after the last product
+        if (pos_s[0]) begin
+            pos_ad  <= pv_d[17] ? -pv_d : pv_d;
+            pos_rq  <= pv_q - pf_v;
+            pos_td  <= POS_V0 + (pa_v >>> 1);
+            pos_tq  <= POS_V0 + (fast ? (pa_v >>> 1) : (pa_v >>> 2));
+            pos_aid <= aid;                                  // kept first: aid is the end of a chain of adders already
+        end
+        if (pos_s[1]) begin
+            pos_aq <= pos_rq[17] ? -pos_rq : pos_rq;
+            pos_ld <= pos_td + (pos_aid >>> 2);
+            pos_lq <= pos_tq + pa_i;
+        end
+        if (rst || !pos_on) pos_run <= 6'd0;
+        else if (pos_s[2] && !pos_sat) begin                 // at a voltage clamp the count is held, not added to or cleared
+            if (pos_over) begin if (pos_run != POS_N) pos_run <= pos_run + 1'b1; end
+            else if (pos_run != 6'd0) pos_run <= pos_run - 1'b1;
+        end
+        if (rst || !run) pos_bad <= 1'b0; else if (pos_run == POS_N) pos_bad <= 1'b1;
+        if (rst) pos_fault <= 1'b0;
+        else if (pos_bad) pos_fault <= 1'b1;
+        else if (clear_fault && state == 2'd0) pos_fault <= 1'b0;
+    end
 
     pwm3 #(.HALF(HALF), .W(W), .DEAD(DEAD)) pwm (...unchanged...)
@@ -321,6 +388,7 @@
-    // bit 10 (2026-12-10): a multiplier block did not pass its self-check (mul_dsp.v); this channel will not run
-    assign status = {5'd0, !mul_ok, awake, adc_ready, tripped, fault_sense, nf2, fault_link, fault_over, run, state};
+    // bit 10 (2026-12-10): a multiplier block did not pass its self-check (mul_dsp.v); this channel will not run
+    // bit 11 (proposed): the position sensor's check stopped this channel (bit 6, the sensor fault, is set with it)
+    assign status = {4'd0, pos_fault, !mul_ok, awake, adc_ready, tripped, fault_sense, nf2, fault_link, fault_over, run, state};
```

`fpga/dual/rtl/can_regs2.v`, comment at line 24: add "(status bit 11, proposed: the position sensor's check stopped
the channel)". `dual_top.v` needs no change (the defaults apply). `fast`, `aid`, `going`, `tripped`, `t2` and `nf2` are
all declared before the new block (lines 227, 257, 266, 281).

**Why `pos_bad` is held until the channel is off.** `safety.v` needs `sense_bad` for TRIP_N = 3 ticks in a row
(lines 81 and 105). An up/down count sitting at its top drops by one at the first period under the limit. Without
the hold, a frozen sensor's swinging signal could keep restarting that 3-tick count.

**The settings the D5065 numbers stand for.** Before the check is used with any other motor, decide one of these:

- (a) Keep them as parameters. Then the check is right only for this motor, and only with `kff` made for
  50.4 V.
- (b) Make three registers per channel, and have the host or `identify.v` fill them:
  - k_d, a fraction of |ff|;
  - R, the current allowance;
  - VB0, the bus code at which `kff` was found. `identify.v` could latch `vbus` when it loads `kff`.

  The products would go through the same multiplier block. That would cost about 3 x 16 flip-flops, about 40
  places for the CAN read-back and about 35 for the multiplier's wider input choice.

Lesson 16's five motors against the fixed numbers, by hand:

| motor | ψ (mV s) | L x i / ψ at its test current (limit 0.5) | R x i at its test current against V0 + 0.075 Ω x i | at 70 A |
|---|---|---|---|---|
| D5065 | 2.92 | 0.05 | 0.42 V against 1.75 V | L i/ψ 0.38: ok |
| 6374 | 4.63 | 0.05 | 0.28 against 1.75 | 0.33: ok |
| hub, 30 pole | 22.2 | 0.11 | 1.02 against 1.38 | **1.58: false d fault at speed**; R x i 14.2 V: false q fault |
| joint, 42 pole | 2.63 | 0.18 | 0.83 against 1.60 | **1.60: false d fault at speed**; R x i 7.2 V against 6.25: false q fault |
| servo, 8 pole | 10.0 | **0.45** (marginal) | **1.77 against 1.38: false q fault** (if POS_Q) | 6.3 |

## 6. The test that proves it

**A. The block bench: `fpga/dual/tests/test_channel_core_props.py`.** This checks the arithmetic, bit for bit, and
the rules. The harness has no motor, so it cannot make the fault itself (C does that).

1. Build the existing runs with `-GPOS_CHECK=0`, so they test exactly what they test today. Their fixed-code
   mode lets the loop's sums run up, which would trip the new check. Say so in the test's text.
2. A second build with `POS_CHECK=1`, both `POS_Q` values. `channel_core_props_harness.cpp`'s P record logs
   `vd`, `vq`, `vbus`, `ff17`, `iq_ref`, `aid`, `fast`, the gating inputs, and `pos_run`, `pos_bad`,
   `pos_fault`.
3. New checks:
   - `pos=m`: every period, `pos_run` equals a Python model of section 4's arithmetic, bit for bit, over the
     seeded random runs.
   - `pos-trip`, with a known answer:
     - Set mode 1 (the currents answer the loop), `trk = 256`, `sid = +S` on d, encoder rate 0, `kff != 0`,
       and `vb = 2408`.
     - The d error is then the constant −S. The integrator grows by `ki x S` each period, so `vd(n)` is known
       in closed form.
     - The period in which `|vd(n)| x 2408 >> 12` first exceeds 662 + `aid >> 2` is worked out by hand. Then:
       `pos_bad` at that period + 20; `fault_sense` and state OFF 3 ticks later; status bit 11 set; both
       cleared by 'clear faults' in OFF.
   - `pos-hold`: with vd at +32767 (fixed codes that make the loop saturate), `pos_run` does not change.
   - `pos-off`: no count with `kff = 0`, while identifying, or with `trip` high.
4. Planted faults (CLAUDE.md: a new rule gets a planted violation that the test must catch):
   - `POS_N - 1` in the compare;
   - the sign of `pos_ad` dropped;
   - the saturation hold removed;
   - `pos_bad` not held.

   Each must turn at least one check above to FAIL.

**B. The closed loop: lesson 21's `run.py`**, after its branch is merged. Its sim.cpp events `enc_freeze`,
`enc_slip`, `enc_slip_every` and the status column are already there.

1. Turn the two "DETECTED?" lines into timed known answers:
   - `enc_low`, channel 1 (cable out at 1,960 rpm): status bit 6 and bit 11 set, state OFF. By hand 1.59 ms
     after the fault (section 2). Allowed: half to 1.5 times that, 0.8 to 2.4 ms. The replay gives 1.57 ms with the d half alone (1.27 ms
     with both).
   - `enc_drift`, channel 2: set between 8 ms (δ = 49°) and 14.6 ms (δ = 90°, the torque reverses) after the
     drift starts. The lower bound is a margin below the hand sum's crossing (δ = 62.9°, 10.2 ms): no
     reference, a design decision. By hand 11.4 ms; replay 12.7 ms.
   - `enc_low`, channel 2 (about 500 rpm): **reported, not required.** The hand sum says it is marginal
     (468 to 661 rpm band). The README says so.
2. Change the check "(a) cable out at low speed … NO trip, NO fault". After detection, channel 1 stops and
   coasts; its torque statistics after `T_LOW1 + 5 ms` no longer describe a channel that is still driving.
3. Add one line: status bit 11 is never set in the other 21 runs. Known answer: 0, with `POS_Q = 0`. (With
   `POS_Q = 1` the replay set it in `stop_still`, section 8, until `sys_ok` is wired.)
4. Exit code: the six findings fall to four. Findings 5 and 6 are closed as far as this lesson can test.

**C. No false faults elsewhere.** Re-run lessons 15, 16 and 22 (22 brings noise, bus-reading error and kff error
board by board) and check that status bit 11 is never set. Lesson 16 is the one at risk: see the motor table
above. If any of its motors trips, that motor needs settings (b). It must not be met by weakening the limits for
everyone; if that were done, the report would say so. Lesson 14 sets no `kff`, so the check is off there. Say
so: lesson 14 does not exercise it.

## 7. Cost in logic, and timing (estimates by hand, NOT from `fit.py`)

Counting rule used: one place per bit of an adder, subtractor or comparator (a Gowin ALU cell), and about one
LUT per bit of a 2-way choice. `fit.py` counts LUT4 + ALU as "places".

| part, per channel | d only (POS_Q = 0) | q half adds |
|---|---|---|
| `ff17` saturation | ~30 | |
| wider multiplier input choice (`vbus`, `ff17`, ±VB0; q: `iq_ref`, ±1024) | ~37 | ~20 |
| `|vd x bus|` | ~33 | |
| `vq x bus - ff x VB0`, and its size | | ~51 |
| limit: two additions | ~36 | ~54 (with the 1/2 or 1/4 choice) |
| comparator | ~18 | ~18 |
| up/down counter, saturation test, gating, latches | ~50 | |
| **total** | **~205** (range 150 to 270) | **+~145** |
| **two channels** | **~410** | **~700 with q** |

**The room.**

- `fit.py` draws its line at 18,000.
- The design is 17,436 places with the module's top (`fpga/dual/README.md`, "How full it can get"), or about
  17,361 as `fit.py` counts it: `fit.py`'s docstring (lines 13-19) says the top adds about 75 places. (The
  README calls 17,436 "what `fit.py` prints"; the two files disagree on this.) That leaves about 560 to 640
  places.
- nextpnr placed 17,436 and failed at 18,759, so the true limit lies somewhere between.
- `drv8353_cfg.v` is to be wired in too: 53 places a channel, 106 in all (`DRV8353.md`, line 25).
- So the d half fits below the line only just. The d and q version does not, unless room is made elsewhere.
- **Cheaper still:** without `ff17` (use the clipped `ff`), about 30 a channel fewer, at the cost of the
  top-speed margin (0.86 in place of 0.79).
- **Not a measurement.** `fit.py` then `build.py` must be run before this is called done.

**Timing.**

- Each new stage is one adder or comparator of 18 bits (about 18 to 22 cells in a chain) behind a flip-flop,
  so roughly 7 to 10 ns against the 27.8 ns of a 36 MHz clock. The slowest path today is 15.2 ns, 44 cells
  (`regs.i_max` → `iq_paced`).
- `aid` is kept in `pos_aid` before it is added. Used directly, it would have put about four adders in a row
  (`id_fw` → `id_sum` → `aid` → limit), longer than today's slowest path.
- The extra fan-out on `aid` and `fast` may lengthen the i_max path a little: 0.5 ns is a guess.
- The multiplier's inputs are still taken into `mul_dsp.v`'s own `a_r`/`b_r` flip-flops (lines 86-87). So
  `build.py`'s "every input straight from a flip-flop" rule and its 8.17 ns block path do not change. The
  choice in front of `a_r` gains about one LUT level.

## 8. Risks and interactions with the other wiring items

- **The multiplier's steps are now all taken.** `mstep` is 4 bits, and this uses 9 to 15. The bus
  feed-forward (lesson 21 G) and anything else that wants the multiplier will need a 5-bit `mstep`. That is cheap,
  but plan it.
- **The speed limit from `ff`** (scratch list: lesson 21, proposal A). It should use `pa_v`, the size of the
  motor's voltage in volts, bus-independent. Its limit is then simply "33.5 V a phase" (58 V between two
  wires) x 662. Sharing saves that item its own `abs` and scaling.
- **The bus feed-forward (G) and the `kff` convention.**
  - Both need to know which bus `kff` was made for (`POS_VB0` here).
  - `identify.v` makes `kff` at whatever the bus is during identification. If that is far from 50.4 V (a
    12S pack part-discharged, 42 to 46 V), `ff x VB0` reads 10 to 20 % high (50.4 / 46 to 50.4 / 42). That is
    inside k_q = 1/4 but eats most of its margin.
  - Decide one convention, and latch `vbus` with `identify.v`'s `load_f`.
- **`sys_ok` (lesson 21 B; FMEA H23).**
  - With `POS_Q = 1`, the stop line looks like a sensor fault. The replay set it 1.0 ms after the stop line in
    `stop_still`, and in lesson 15's `features` at 262 ms.
  - That would by accident cure lesson 21's "starts again by itself" for a rotor at rest, but for the wrong
    reason and with the wrong status bit.
  - Wire `sys_ok` first, and add `sys_ok` to `pos_on`. With `POS_Q = 0` the replay showed no such set.
  - Lesson 15's `limits_features` checks after 260 ms must be re-read if `POS_Q = 1`.
- **Starting into a turning motor (C).** After a start with the zeros kept, the integrators start at 0 with `ff`
  fed forward. In the replay, the q half reached up to 0.98 of its limit in the first 0.2 ms of most starts,
  but no count (the d half stayed under 0.3 there). The counter
  absorbs it; check again once C is in.
- **Clearing after a trip above base speed (D), the trip answered with a ramp (FMEA H13).** The check is off
  while `t2`/`tripped`/`!nf2`, so the bridge being off after a trip is never called a sensor fault.
- **Lesson 22's `SENSE_LIMIT` proposal (6.4 A, 1271).** It is a parameter value at line 33, a few lines above
  this diff's parameter hunk. Lesson 22's branch does not change `channel_core.v`, so there is no merge
  conflict, only two edits near each other. Its bus-reading error (−6.1 to +5.4 % at worst) and kff error (up
  to +6.1 % on one servo board) are inside k_q = 1/4, and scale with |ff| on d.
- **The block bench (`test_channel_core_props.py`).** Without `-GPOS_CHECK=0` its fixed-code runs would now stop
  themselves with `fault_sense`. That is not a weaker check, but it must be said in the test's text.
- **`safety.v` and `test_safety.py`:** unchanged. The new signal arrives on `sense_bad`, which they already
  test.
- **Branches.** Lesson 21's and lesson 22's `sim.cpp` both change; they must be merged before test B can run.
- **Overfitting.** The limits were picked on the same runs that show them working. Lessons 16 and 22 and the
  closed-loop re-run are the honest test.

## 9. What this does not cover

- A rotor that ends up held at the frozen angle, or a sensor lost below about 470 rpm (661 rpm to be sure) on
  this motor. Two cheap checks for that, not in this diff:
  - **The index pulse.** `quad_enc.v` line 14 sets the count to 0 at Z. A check that the count was within a
    few of 0 or 8191 when Z came catches slow drift once a turn. Note that today Z also silently
    *corrects* drift once a turn; the rig does not model Z. About 15 to 20 places.
  - **Illegal steps.** A and B both changing in one sample: `quad_enc.v` line 9, about 5 places. Noise often
    makes such steps; lesson 21's injected counts are legal ones.
- Policy for a long stall at full current (audit 27 asked for one; its verifier noted it cannot be an instant
  fault). Motor temperature is the real guard and is a separate item.
- Sudden errors near 180° at low speed with `POS_Q = 0`: the d residual there is small. It is caught at speed by
  the overcurrent trip (lesson 21: 95 to 134 µs), and below that only by the q half.
- Any motor but the D5065, without settings (b).
- The rig's encoder is ideal apart from the injected events. Cable noise, Z, and the receiver's own timing
  (lesson 19) are not in it.
- The rig's "cable out" freezes A and B where they were. On the board they all go high, Z included. If Z was
  low, that is a rising edge, and `quad_enc.v` line 14 sets the count to 0: the angle jumps once, then
  freezes. At speed the overcurrent trip should catch the jump; at low speed this check sees the same frozen
  angle as before. Not simulated.

**Where this goes when done.** `board/features.md` and `fpga/dual/README.md` need a line for the check: what it
is, where it has got (schematic: not applicable; simulation: lesson 21 B when re-run; board: no), and its cost
(the places above, one status bit, and the multiplier's last free steps).

## Reviewed (2026-12-10)

Every figure was checked against its source: `channel_core.v`, `safety.v`, `quad_enc.v`, `mul_dsp.v`,
`identify.v`, `can_regs2.v`, `foc_core2.v`, lesson 21's README and `scenarios.py` (branch
`worktree-agent-a5f06cdf5fdd45424`), lesson 22's README (branch `worktree-agent-aaabf56e3ba05300d`), lessons 15
and 16's `run.py`, audit 27, `fit.py`, `fpga/dual/README.md`, `DRV8353.md`, and AM26LV32E SLLS849E p1 and p8. The
replay was re-run with the study's own scripts (`resid_v4.py`, `resid_v5.py`) on the logs, one file at a time; no
simulation was run. Most figures held: the line numbers, the 662 units to the volt, 468 and 661 rpm, the
1,960 rpm hand sum (1.59 ms), the replay times 44.12, 44.42, 30.18 and 72.53 ms, 0.79 worst steady d ratio,
0.86 with `ff` clipped, the lesson 16 table, 1.25 V and N = 40 sweep results, the room figures.

Corrected:

1. **The drift hand sum.** `ff` at 2,400 rpm is 5.13 + 0.31 = 5.44 V, not 5.64. So sin δ = 0.890, δ = 62.9°
   then 69.0°, and the hand time is 11.4 ms (11.2 without the safety block), not 11.8 (11.6). The replay is
   12 % later, not 8 %. The torque at detection is a third by hand but a fifth in the replay (6.3 A of 30 in the
   log). Changed in the take-away, section 2, the replay table (71.4) and test B.
2. **The drift's speed** was 1,700 rising to 2,500 rpm (scenarios.py docstring and the log), not "2,000 to
   2,500".
3. **Two sweep results did not match the cited scripts.** With a 1.5 V floor the 500 rpm case was caught after
   25.3 ms, not "not within 30 ms" (the drift was then missed by the d half). With k_d = 5/8 the worst margin is
   0.65, not 0.69, and the d half never caught the drift; both halves caught it at 77.8 ms, not 76.3.
   (`sweep.py` imports `resid_v2.py`, which differs from v4 only in clipping `ff`; that does not change these
   runs.)
4. **The take-away's times** mixed counts with and without the safety block's 3 periods; made consistent.
5. **Lesson 16's motors.** The joint motor at 70 A also fails (d 1.60, q 7.2 V against 6.25 V). And at lesson
   16's own test currents only the servo is at risk; the hub at 70 A is not a lesson 16 condition.
6. **Cable out.** The steady high comes from the board's bias resistors (`circuit.py` 570-582). The receiver's
   fail-safe is promised for open inputs only (SLLS849E p1, p8). Also, line 177 is `turn`, not `speed`.
7. **Lesson 22's kff error** is not "2 to 3 %": that is the unexplained part on the hub and servo motors. kff
   follows the bus reading's error, up to +6.1 % on one servo board. And lesson 22's branch does not touch
   `channel_core.v`, so there is no merge conflict with `SENSE_LIMIT`.
8. **The 0.98 at start-up** is the q half's ratio, not the d half's (the d half stays under 0.3).
9. **A bus 42 to 46 V at identification** makes `ff x VB0` 10 to 20 % high, not "9 to 17 %".
10. **Small ones.** The `drv8353_cfg` cost is 106 places, not about 110. The 17,361 count comes from `fit.py`'s
    docstring, not the README, and the two disagree. A slew reversal takes 15 periods, not "at most 8". The
    replay of the d-only half is 1.57 ms, so test B's figure is now given for both halves. Test B3's "never
    set" holds only with `POS_Q = 0`. The 8 ms lower bound in test B is a margin, not a hand result.

Added: `conv_a`, `conv_b` to the replay table (no set, peak 2). Under what the replay does not show: `going`
stood in for by a 45-period skip, and the measured `id` used in place of `aid`. Under what is not covered: Z
going high when the cable comes out.

Not checked: the logic-place estimates in section 7 and the RTL diff (not built, by design). The lesson 15
"fractions" replay that found the two false faults was not re-run, because `resid.py`'s arguments are not
recorded.
