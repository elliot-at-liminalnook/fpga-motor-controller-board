# FPGA wiring plan w02: the `sys_ok` input, latched like `tripped`

Study only. Nothing in the project was changed, built or simulated for it (the
machine crashed under load today). Every diff below is **unapplied**. Line
numbers are of the files as they stand on branch `mkvi-features-9xjqow`, read on
2026-12-10.

## 1. What the reader should take away

- The board already cuts both gate drivers when its "may run" line, `SYS_OK`,
  goes low. (`SYS_OK` is high only while the watchdog is being fed, the stop
  wire says run, and the 3.3 V rail is good.) The FPGA cannot see that line yet.
  So when the line comes back, the bridge restarts by itself with the current
  loop wound up to full voltage. Lesson 21 measured this: an 83 to 84 A trip,
  51 to 73 µs after each restart.
- The change gives the FPGA one new input, `sys_ok`. It has a pull-**down** in
  the pin file. It is synchronised once in `dual_top.v`. Each channel then gets
  a latch, `stopped`, which:
  - takes the six gate commands low about 0.14 µs after the pin falls,
  - drops `fpga_en`, and
  - is cleared only by a clear-faults command while the channel is off and the
    line is high.
  There is no restart by itself.
- It costs about 15 logic places and 5 flip-flops (0.1 % of the part). It adds
  no arithmetic and does not touch the slowest path. These figures are
  estimates; `fit.py` and `build.py` have to confirm them.
- It must land in **one commit** with three other changes, or `make check`
  breaks:
  - the line in `sim/14_closed_loop/sim.cpp` that drives the new input,
  - the pin-file and port-count changes,
  - one line in each of three test benches.

Terms used once and explained here:

- **Latch**: a flip-flop that is set by an event and stays set until something
  clears it on purpose.
- **Synchroniser**: two flip-flops in a row that bring an outside signal into
  the FPGA's clock, so that a level changing between clock edges cannot upset
  the logic.
- **Pull-down / pull-up**: a weak current inside the FPGA pin that holds an
  unconnected pin low or high.

## 2. What the change must do, and why

### The findings it answers

| source | what it says |
|---|---|
| `board/reviews/audit-2026-12-10.md`, finding 0 (safety, verifier high) | Releasing the stop line or a watchdog recovery re-enables the bridges while the FPGA is still driving a saturated loop. Fix: treat `sys_ok` low as a stop, latch a fault bit cleared only by clear-faults, and re-arm the 1.2 ms wake hold and current zeroing. Corrected fix, points 1 to 6: two flip-flops, drop `run_req`, latch, hardware path unchanged, a sim/14 run and a planted case, pin constraints. |
| same, finding 7 (safety, verifier high) | Same cause. With field weakening on, `fast` sticks at 1 and `safety.v` stays in RAMP for ever (`safety.v` line 93), so even a host stop and clear-faults are ignored. Corrected fix, point 2: go to OFF at once, not RAMP. |
| `board/reviews/fmea-2026-12-10.md`, H23 (medium) | `make_cst.py` would give `sys_ok` a pull-UP (lines 29-33, 101-105). An open R158 or socket contact would then read "may run" for ever. Fix: `PULL_MODE=DOWN` and a `test_cst.py` case. Corrected fix, point 3: require `sys_ok` to be seen low after reset, before the first watchdog kick. |
| `board/reviews/claims-2026-12-10.md`, finding 40 | `test_cst.py` fails today, because `circuit.py`'s pin table has `sys_ok` and the RTL does not. Port counts 41/42 at `test_cst.py:178`, README lines 162 and 198. |
| lesson 21 (branch `worktree-agent-a5f06cdf5fdd45424`, `sim/21_faults/README.md`, part 3 and "B") | Three checks **FAIL** on purpose: stop line back at speed, stop line back with the rotor still at 30 A, and watchdog line back. Each time the "bridge starts by itself": trips at 83 A 54 µs, 84 A 51 µs and 84 A 73 µs later. Proposal B: "set the same latch as `tripped`, so that 'run' is dropped and only 'clear faults' brings it back". |
| `board/dual/circuit.py` line 1293, `FPGA_MUST["sys_ok"]` | "treat sys_ok low (J1 18) as a stop, and ask for a new run command after it returns". Printed as OPEN by `check.py` part 13. |
| `board/decisions.md` 41 a | `SYS_OK` → R158 1 kΩ → `SYS_OK_R` → J1 pin 18, ball G8, port `sys_ok`. "The FPGA's side is not done here". This is still Claude's choice, for the owner to confirm. |

### The behaviour asked for, rule by rule

1. **`sys_ok` low means stop, at once.** The board has already taken ENABLE low
   (`M<n>_EN = FPGA_EN AND TRIP_OK AND SYS_OK`, `circuit.py` line 366). The
   driver may go on obeying its commands for up to tSLEEP = 1 ms (DRV8353
   SLVSDY6A p12; p53, 8.4.1.1). Lesson 21 assumes it does. So the FPGA takes
   the six commands low itself. It does not ramp or brake: the bridge is gone,
   and braking needs it. The hardware stop is unchanged and still comes first.
2. **Latched.** The stop stays until a clear-faults command arrives while the
   channel is OFF (state 0) and `sys_ok` is high. That clear also lets the run
   request through again. A host that leaves its run bit set still has to send
   clear-faults: this is the "new run command" of `FPGA_MUST`.
3. **The restart goes through the whole start.** That means the 1.2 ms wake,
   a fresh zero-current measurement, and the 8 A per period slew, all from
   zero. It also means the gate driver's registers are written again once
   w01 (`drv8353_cfg`) is in: the driver loses them in sleep (p53).
4. **The stuck-high pin is caught at boot.** After every reset `SYS_OK` must
   read low at least once, because the watchdog's output is low until the
   first kick. SN74LVC1G123 SCES586E table 7-1, p13: B held low gives
   Q = L, once any pulse already started has run out (the table's note 1).
   On this board B is `WDT_KICK` and A is tied to ground (`circuit.py`, the
   watchdog part). Nothing kicks before `dual_top.v` leaves reset: `tang25k_top.v`
   holds `wdt_kick` low until "go", which comes 2.62 ms or more after lock,
   longer than the 1.0 to 1.1 ms pulse. A line that never reads low is
   treated as "may not run".
5. **The pin reads "stop" when its wire is open**: `PULL_MODE=DOWN` (H23).

### Why the latch is set when "run is on or asked for", not on every low

`SYS_OK` is low at every power-up until the first kick. If any low set the
latch, every host would have to clear after power-up. The lessons do this
already ("clear the trip the power-up left", `sim/14_closed_loop/run.py` line
72). The bench in `test_mul_dsp.py` does not: it forces `run_req` and never
clears.

The rule chosen sets the latch on `!sys_ok && (run || run_req)`:

- **A stop while running** is latched.
- **A host asking to run while the line is low** is latched. This is the case of
  an operator holding the stop at power-up while the host repeats "run". So
  releasing a stop never starts a motor unasked.
- **A low while nobody asks** (the boot low) is not latched. It has nothing to
  restart.

The run request also carries `sys_ok` itself, so a low on the very clock of a
PWM tick cannot let OFF go to RUN for one clock.

This is a design decision, not from a datasheet. The audit's corrected fix,
point 3, leaves "latch or auto-resume" to the owner. `FPGA_MUST` already states
the latch.

## 3. The files and lines, with the proposed diff (unapplied)

### 3.1 `fpga/dual/rtl/dual_top.v`

There is one board-wide synchroniser, plus the boot check of rule 4. Both
channels get the same `may_run`. That costs 3 flip-flops, not 3 per channel.

```diff
@@ -19,7 +19,8 @@ module dual_top #(  (port list, lines 13-25)
     input  wire [1:0] enc_a, enc_b, enc_z,
     input  wire [1:0] trip,
     output wire [1:0] trip_reset,
+    input  wire sys_ok,                  // SYS_OK through 1 kohm (board/dual/circuit.py, J1 18): high = the board lets the bridges run
     input  wire can_rx,
     output wire can_tx,
     output reg  wdt_kick
 );
     reg [8:0] por = 0;                       // reset for the first 256 clocks after the design loads
     wire rst = !por[8];
     always @(posedge clk) if (hold) por <= 9'd0; else if (rst) por <= por + 1'b1;
+    // THE BOARD'S MAY-RUN LINE (audit 2026-12-10, findings 0 and 7; lesson 21, finding 2). SYS_OK is high while the
+    // watchdog is fed AND the stop line says run AND the 3.3 V rail is good. When it is low the board has already
+    // taken both gate drivers' ENABLE low; each channel_core.v then stops as well and stays stopped until a
+    // clear-faults command (channel_core.v, "THE BOARD'S MAY-RUN LINE"). Two flip-flops bring it into this clock.
+    // IT MUST BE SEEN LOW ONCE AFTER EVERY RESET: the watchdog's output is low until its first kick (SN74LVC1G123,
+    // SCES586E table 7-1, p13: B held low gives Q low), and no kick reaches the pin before this module leaves
+    // reset (tang25k_top.v holds wdt_kick low until "go", 2.62 ms or more). A line that reads high from the start
+    // (SYS_OK stuck high, R158 or the socket contact open against a pin that pulls up) is read as "may not run",
+    // so the fault shows at the first start, not at the first stop (fmea-2026-12-10 H23, corrected fix 3).
+    reg [1:0] so;
+    reg       so_seen;
+    always @(posedge clk) begin
+        so <= {so[0], sys_ok};
+        if (rst) so_seen <= 1'b0; else if (!so[1]) so_seen <= 1'b1;
+    end
+    wire may_run = so[1] && so_seen;
@@ -97,7 +115,7 @@  (the channel_core instance, lines 96-106)
             .adc_miso_b(adc_miso_b[n]), .enc_a(enc_a[n]), .enc_b(enc_b[n]), .enc_z(enc_z[n]), .trip(trip[n]),
-            .trip_reset(trip_reset[n]), .run_req(run_req), .clear_fault(clear_fault), .heartbeat(heartbeat),
+            .trip_reset(trip_reset[n]), .sys_ok(may_run), .run_req(run_req), .clear_fault(clear_fault), .heartbeat(heartbeat),
```

The header (lines 1-8) should also say that `sys_ok` is now a port.

### 3.2 `fpga/dual/rtl/channel_core.v`

Most of the stop comes from clearing `awake`. `awake` already gates
everything that must stop:

- the PWM, through `.run(run && awake)` at line 297,
- the current loop's sums, through `.hold(!run || t2 || !awake)` at line 320,
- the paced torque current, at line 263,
- the motion loop, through `going` at lines 281 and 302,
- identify, through `ident_enabled`,
- the zero measurement, which is done again, at line 284.

Only `fpga_en`, the run request and `fast` need their own terms.

`fast` gets one as a safeguard. With today's code it is not strictly needed
(corrected in review). Clearing `awake` also clears `zeroed` (line 284), and
`!zeroed` puts the current loop into its open mode (`.open(ident_open || !zeroed)`,
line 320). In that mode `foc_core2.v` writes `vd = vd_set = 0` and `vq = 0`
(lines 208 and 210). `vd_set` is `zeroed ? ident_vd : 0` (line 320), so 0
here. So `vmag` falls to 0. Then `id_fw` moves
toward zero by (31130 − 0) >> 5 = 972 each period (line 252), and `fast` falls
within about 7 periods at 30 A of field weakening (5940 / 972), or 34 at the
most (32767 / 972, 1.7 ms). The latch-up of audit finding 7 needed `awake` to
stay 1, and here it does not.

The term is still worth having, for two reasons:

- RAMP then starts on the first tick, and does not wait for `id_fw` to unwind.
- It does not depend on the open-mode path. Lesson 21's proposal C (risk 5
  below) keeps `zeroed` at 1 while `!awake` once the rotor has moved. The loop
  is then not open: the proportional term and the feed-forward `ff`
  (speed × flux) act again, and `vmag` can stay near the limit at speed. Only
  the hold on the sums applies (`foc_core2.v` lines 205-207). With C applied,
  `fast && !stopped` is what ends RAMP.

Every line that `fpga/dual/tests/test_channel_core_props.py` patches by exact
text is left unchanged:

- `.run(run && awake), .cmp_a(cmp_a)`
- `if (t2 && run) tripped <= 1'b1;`
- `if (clear_fault && state == 2'd0) begin tripped <= 1'b0; pulse <= 4'd8; end`
- `if (!booted) ...`
- the `pwm3 #(` line
- `localparam W = 11;`

```diff
@@ header, after line 29 (new paragraph)
+//
+// THE BOARD'S MAY-RUN LINE (sys_ok, from dual_top.v; 2026-12-1x). When the stop line or the watchdog cuts the gate
+// drivers' ENABLE, the board does it by itself; this block used not to know, and its sums ran up against a bridge
+// that was not there, so the motor was hit with full voltage when the line came back (audit 2026-12-10, findings
+// 0 and 7; lesson 21 measured 83 to 84 A trips 51 to 73 us after each such restart). Now sys_ok low stops the
+// channel at once: "awake" is cleared (the PWM stops, the sums and the paced current go to zero, the zero
+// measurement is done again), fpga_en falls, and "stopped" is set if the channel was running or was asked to run.
+// It is cleared only by clear-faults while the channel is off and sys_ok is high: releasing a stop never starts
+// a motor by itself. No braking first: the bridge is already cut. The board's own path (SYS_OK on ENABLE) is
+// unchanged; this only makes the FPGA agree with it, and takes the six commands low about 0.14 us after the pin
+// instead of waiting up to 1 ms for the gate driver to sleep (SLVSDY6A p12, tSLEEP).
@@ -50,6 +61,7 @@  (port list)
     input  wire trip,
     output wire trip_reset,
+    input  wire sys_ok,                             // the board's may-run line, already in this clock (dual_top.v)
     input  wire run_req, clear_fault, heartbeat,
@@ -266,16 +278,19 @@  (the wake-up block, lines 266-280)
-    reg nf1, nf2, t1, t2, tripped, booted, awake;
+    reg nf1, nf2, t1, t2, tripped, booted, awake, stopped;
     reg [5:0] waking;
     reg [3:0] pulse;
     always @(posedge clk) begin
         nf1 <= nfault; nf2 <= nf1; t1 <= trip; t2 <= t1;
-        if (rst) begin tripped <= 1'b0; booted <= 1'b0; pulse <= 0; awake <= 1'b0; waking <= 0; end
+        if (rst) begin tripped <= 1'b0; booted <= 1'b0; pulse <= 0; awake <= 1'b0; waking <= 0; stopped <= 1'b0; end
         else begin
-            if (!run) begin awake <= 1'b0; waking <= 0; end
+            if (!run || !sys_ok || stopped) begin awake <= 1'b0; waking <= 0; end
             else if (adc_done && !awake) begin waking <= waking + 1'b1; if (waking == WAKE - 1) awake <= 1'b1; end
             if (pulse != 0) pulse <= pulse - 1'b1;
             if (!booted) begin booted <= 1'b1; pulse <= 4'd8; end            // clock the board's latch once after reset
             if (t2 && run) tripped <= 1'b1;
             if (clear_fault && state == 2'd0) begin tripped <= 1'b0; pulse <= 4'd8; end
+            if (!sys_ok && (run || run_req)) stopped <= 1'b1;               // the board stopped us, or would not let us start
+            else if (clear_fault && state == 2'd0 && sys_ok) stopped <= 1'b0;
         end
     end
@@ -305,1 +320,1 @@  (the safety instance)
-        .tick(adc_done), .heartbeat(heartbeat), .fast(fast), .logic_present(1'b1), .run_req(run_req && nf2 && !t2 && !tripped && adc_ready && mul_ok),
+        .tick(adc_done), .heartbeat(heartbeat), .fast(fast && !stopped), .logic_present(1'b1), .run_req(run_req && sys_ok && !stopped && nf2 && !t2 && !tripped && adc_ready && mul_ok),
@@ -323,4 +338,6 @@  (the status word and fpga_en)
     // bit 10 (2026-12-10): a multiplier block did not pass its self-check (mul_dsp.v); this channel will not run
-    assign status = {5'd0, !mul_ok, awake, adc_ready, tripped, fault_sense, nf2, fault_link, fault_over, run, state};
-    assign fpga_en = run;
+    // bit 12: stopped by the board's may-run line, until clear-faults. bit 13: that line as read now (1 = may run;
+    // reads 0 until the line has been seen low once after reset, dual_top.v's boot check).
+    // bit 11 is kept for the gate driver's set-up (w01, drv8353_cfg.v: ../DRV8353.md section 6).
+    assign status = {2'd0, sys_ok, stopped, 1'b0, !mul_ok, awake, adc_ready, tripped, fault_sense, nf2, fault_link, fault_over, run, state};
+    assign fpga_en = run && !stopped;
```

How long it takes, by hand, from the ball to the pins. The clock is 27.8 ns.

| step | clock |
|---|---|
| `so[0]` | 1 |
| `so[1]` | 2 |
| `awake` and `stopped` set | 3 |
| `fpga_en` low (a gate after `stopped`) | 3 = **83 ns** |
| `pwm3`'s `ha/la` flip-flops | 4 |
| `deadtime` `h/l` | 5 |

So the six commands are low **5 clocks = 139 ns** after the ball, give or take
one clock for where the edge falls. Add the gate driver's 0.2 µs (SLVSDY6A
p12; `netlist.py` `drv_tpd`) and the gates are off **0.34 µs** after `SYS_OK`
falls.

After that the safety block goes from RUN to RAMP on the next PWM tick. How
long RAMP lasts depends on the targets it holds at that tick (corrected in
review). In `safety.v` the RUN case copies `id_cmd` and `iq_cmd` into the
targets on the same tick that it leaves for RAMP (lines 88-90). By then
`iq_paced`, the torque target, is already 0: line 263 zeroes it one clock
after `awake` falls. So only the d-axis target is left, `id_total` = the
host's `id_cmd` + `id_fw`. In RAMP it steps to zero at 60 per period, with
`fast` held at 0, and then the state goes to OFF:

- rotor still, no field weakening (lesson 21's `stop_still`): both targets are
  already 0, so OFF comes **1 or 2 periods** after the tick (the registered
  `at_zero`);
- at speed with 30 A of field weakening (lesson 21's `stop`): `id_fw` is at
  most 30 × 198 = 5940 in Q15 (line 249). That is 99 periods, about **5.0 ms**,
  plus 1 or 2;
- 60 A of field weakening: 11,880 / 60 = 198 periods, 9.9 ms;
- 100 ms at most (RAMP_MAX).

There is one rare exception. If the tick falls in the 2 clocks between the
run request dropping (clock 2) and `iq_paced` being zeroed (clock 4), RAMP
starts from the old torque target: 99 periods from 30 A. That is about 2
chances in 1800.

During that time `fpga_en` and the PWM are already off. A clear-faults sent
before OFF is ignored, as after a trip (lesson 21 part 8). The host waits for
state 0 in the status word.

This departs from audit finding 7's corrected fix, point 2 ("go to OFF at
once, not RAMP"). The bridge is off either way. The only cost is the wait
before a clear is accepted. Going to OFF at once needs the `hard_stop` input
below.

**If w-H13 lands** (the trip answered with a hard stop: a `hard_stop` input
added to `safety.v`, fmea H13's corrected fix), feed `stopped` into it too:
`.hard_stop(t2 || tripped || stopped)`. The channel then reaches OFF on the
next tick and accepts the clear at once. Not proposed here alone: `safety.v` is
shared with `fpga/trial` and has its own `tests/test_safety.py`.

### 3.3 `fpga/dual/rtl/tang25k_top.v`

```diff
@@ -113,6 +113,7 @@ module tang25k_top (
     input  wire [1:0] trip,
     output wire [1:0] trip_reset,
+    input  wire sys_ok,                      // ball G8 (J1 18): SYS_OK through 1 kohm. Pulled DOWN in tang25k.cst (make_cst.py)
     input  wire can_rx,
@@ -154,1 +155,1 @@
-        .enc_a(enc_a), .enc_b(enc_b), .enc_z(enc_z), .trip(trip), .trip_reset(d_trip_reset),
+        .enc_a(enc_a), .enc_b(enc_b), .enc_z(enc_z), .trip(trip), .trip_reset(d_trip_reset), .sys_ok(sys_ok),
```

An input needs no gating before "go". `dual_top.v` is held in reset until then
(section 5 of the header).

### 3.4 `fpga/dual/make_cst.py` (H23)

```diff
@@ -29,5 +29,10 @@  (docstring, "THE PIN SETTINGS")
   every input    PULL_MODE=UP. The lines with a resistor on the board have pull-ups there (nFAULT, MISO), so the
                  pin's own agrees with them; ...
+  sys_ok         PULL_MODE=DOWN, the one exception (fmea-2026-12-10 H23). Low means "the board will not let the
+                 bridges run", so an open R158 or socket contact must read low: the channels then refuse to start
+                 (dual_top.v, the check that SYS_OK is seen low after reset). A pull-up would read "may run" for ever.
+                 The pull's strength (DS1103-1.1.1E table 3-16, p53 and p54): at most 400 / 150 / 50 uA for strong /
+                 medium / weak. No minimum is given: whether it holds an open pin low against the 10 uA leakage
+                 (same table) is NOT VERIFIED.
@@ -66,1 +71,3 @@
 PULLED_DOWN = {f"M{n}_{s}" for n in circuit.CHANNELS for s in circuit.PULLED_DOWN} | {"WDT_KICK"}
+# inputs the board does NOT pull, that must read "stop" when their wire is open: the pin pulls them down
+INPUT_PULL_DOWN = {"SYS_OK_R"}
@@ -105,1 +112,1 @@
-            lines.append(f'IO_PORT "{port}" IO_TYPE=LVCMOS33 PULL_MODE=UP;')
+            lines.append(f'IO_PORT "{port}" IO_TYPE=LVCMOS33 PULL_MODE={"DOWN" if net in INPUT_PULL_DOWN else "UP"};')
```

Then run `make_cst.py` again to rewrite `tang25k.cst`. This adds 2 lines: the
`IO_LOC` for ball G8 and the `IO_PORT` with `PULL_MODE=DOWN`.

**The high level with the pull-down.** The may-run gate (SN74LVC1G08) gives
VOH ≥ 2.4 V at −16 mA and VCC 3 V (SCES217AA p6, 5.5). Reading the output as no
lower at 0.4 mA than at 16 mA gives these levels at the FPGA, against its
VIH of 2.0 V (DS1103 table 3-23, p61):

| pull strength | most current | drop across R158 1 kΩ | level at the FPGA | margin |
|---|---|---|---|---|
| strong | 400 µA | 0.40 V | ≥ 2.00 V | **none** at that corner |
| medium | 150 µA | 0.15 V | ≥ 2.25 V | 0.25 V |
| weak | 50 µA | 0.05 V | ≥ 2.35 V | 0.35 V |

So ask for `PULL_STRENGTH=WEAK` or `MEDIUM` as well (UG304-1.3.8E 3.5.11,
p9). Two things are **not verified**:

- whether nextpnr 0.11.1 and apicula carry `PULL_STRENGTH`, and which strength
  they use when none is given;
- whether apicula's `gowin_pack` writes `PULL_MODE=DOWN` into the file for
  GW5A-25 at all. `build.py` part 4 shows only what nextpnr carried over. Part 6
  reads back only the PLL.

R158 with the pin's 8 pF (DS1103 table 3-16, C1 max) is 8 ns: nothing against a
27.8 ns clock.

### 3.5 `fpga/dual/test_cst.py`

- Line 178: `len(ports) == 41` becomes `== 42`. Better: work the count out from
  `make_cst.table()`, as claims finding 40 asks.
- In `check_cst()`, after the output-pull check at lines 159-160:
  `if port in PULL_DOWN_PORTS and a.get("PULL_MODE") != "DOWN": bad.append(f"{port} must be pulled DOWN: an open wire must read 'stop' (fmea H23)")`.
  `PULL_DOWN_PORTS` comes from `make_cst.INPUT_PULL_DOWN` through the table.
- Add to `PLANTED` (lines 187-191):
  `("sys_ok pulled up", lambda t: t.replace('IO_PORT "sys_ok" IO_TYPE=LVCMOS33 PULL_MODE=DOWN;', 'IO_PORT "sys_ok" IO_TYPE=LVCMOS33 PULL_MODE=UP;'), "must be pulled DOWN")`.

### 3.6 `fpga/dual/build.py` lines 212-214, and `README.md`

- `build.py`: count `PULL_MODE=DOWN` lines too, and require
  `settings["IO_TYPE=LVCMOS33 PULL_MODE=DOWN"] == 1`. Today a DOWN pin would
  pass unremarked: `sum(settings.values()) == len(want)` still holds.
- `README.md` line 162 becomes "All 43 are on the ball …, 15 with the pull-up,
  1 with the pull-down". Line 198 becomes "43 pin buffers". `test_cst.py`'s
  docstring line 17 says "42 pins" and must change too.

### 3.7 Test benches that build `dual_top.v` or `channel_core.v`

Verilator starts an undriven input at 0. So each bench must drive `sys_ok`, or
nothing runs in it:

| file | change |
|---|---|
| `sim/14_closed_loop/sim.cpp` | see 3.8 |
| `fpga/dual/test_mul_dsp.py`, the C++ at lines 90-126 (the loop at 106-123) | in the loop, `t.sys_ok = c > 280;` low through `dual_top`'s 256-clock reset, so that `so_seen` is set, then high before `run_req` at c > 300. No clear is needed: nothing asked to run while it was low |
| `fpga/dual/tests/channel_core_props_harness.cpp` line 216 | `t.sys_ok = 1;` among the start values, plus `IN(sys_ok)` at line 182 so scripts can move it |
| `fpga/dual/tests/tang25k_top_tb.v` (port list and instance) and `tang25k_top_harness.cpp` line 129 `benign()` | add the port. **Not** a constant 1 (corrected in review): the test needs both channels to reach RUN and switch (harness lines 403-409, "no gate command rose"), and a line that is never low fails `dual_top.v`'s boot check, so nothing would run. The test also drops and restores the PLL's lock, and each time `dual_top.v` is reset and must see the line low again. So model the board's watchdog in `benign()`: `sys_ok` high only within 1.0 ms of the last rising edge of `wdt_kick`, as `SYS_OK` is with the stop line at "run". Randomise it in `random_inputs()` (line 130) |
| `fpga/dual/formal/tang25k-gating/stubs.v` | add `input wire sys_ok,` to the `dual_top` stub |

### 3.8 `sim/14_closed_loop/sim.cpp`

`netlist.py` leaves R158 out, as "a pull resistor on a driven logic net"
(lines 147-148). `SYS_OK` is a logic net of the rig: the may-run gate U44 and
the watchdog one-shot are both in the "system" group, which is modelled. So the
FPGA reads `SYS_OK` directly:

```diff
@@ -417,1 +417,3 @@
     int kick = b.dnet("WDT_KICK"), wdt_ok = b.dnet("WDT_OK");
+    int sysok = b.dnet("SYS_OK");          // the FPGA's sys_ok (J1 18). R158 (1 kohm) is left out by netlist.py, as a resistor on a logic net
+    int sysok_forced = -1;                 // a planted fault (lesson 21): -1 free; 1 = the FPGA reads "may run" whatever the board says (set it after start-up: from t = 0 the boot check keeps the channels off); 0 = the wire open, with the pin's pull-down
@@  (events)
+            else if (e.key == "sysok_forced") sysok_forced = (int)e.value;
@@ -498,1 +500,2 @@
         top->adc_miso_a = ma; top->adc_miso_b = mb; top->trip = tr; top->nfault = nf; top->enc_a = ea; top->enc_b = eb; top->enc_z = 0;
+        top->sys_ok = sysok_forced >= 0 ? sysok_forced : b.d[sysok];
```

The rig's one-shot starts with Q = 0, so `SYS_OK` is low at the start and
`so_seen` is set, as on the board. Lesson 14 already checks that `wdt_ok` is 1
from 1 ms on (`run.py` line 269). Every lesson writes "run" at 4 ms or later,
after a clear. So no boot latch is expected in lessons 14, 15, 16 and 22.

## 4. The test that proves it

### 4.1 The one that matters: lesson 21, part 3 ("scenario 2" in `scenarios.py`)

These are the runs `stop`, `stop_sleep`, `stop_still` and `watchdog`
(`scenarios.py` lines 125-145 and 256-266). They need the lesson 21 rig hunks
(`drv_sleep`, `kick_stuck`, the `mark` event) merged first. The known answers:

| check (`sim/21_faults/run.py`) | today | after the change: known answer | tolerance |
|---|---|---|---|
| lines 242-250, `stop`: line back 20 ms later at speed | FAIL, restarts 1.0 ms later, 83 A trip | **no M1_GATES_OFF 0 event after t_back** (the bridge stays off; the scenario sends no clear) | exact |
| `stop_still`: rotors clamped at 30 A, line low 10 ms | FAIL, restarts, 84 A | **no restart** | exact |
| `watchdog`: kick line back 20 ms later | FAIL, restarts, 84 A trip 73 µs later | **no restart** | exact |
| new: `stop_sleep` (gate driver at its slowest, 1 ms): gates off after the line falls | 1.0 ms | **0.34 µs** (5 clocks + 0.2 µs) | under 1 µs |
| new: `watchdog`: gates off after WDT_OK falls | up to tSLEEP later (lesson 21 reads 1.94 ms from the kicks stopping to the gates off: the watchdog's time plus tSLEEP) | **0.34 µs after WDT_OK falls** (the FPGA is alive and reads SYS_OK) | under 1 µs |
| new: status bit 12 from T_F + 1 period to the end; bit 13 = 0 while the line is low | — | as stated | exact |
| new: `stop_still`, state 0 reached after the line falls | stays 1 | **1 to 2 periods** after the first tick (0.05 to 0.15 ms): the torque target is already 0 when RUN hands over to RAMP, and there is no field weakening (3.2). Rarely (about 2 in 1800) 99 periods, 5.0 ms | 3 periods, or the rare case |
| new: `stop` (30 A of field weakening), state 0 reached after the line falls | stays 1 | at most 99 + 2 periods, about **5.0 ms** (5940 / 60, `id_fw` at its limit) | +3 periods |
| new run `stop_clear` = `stop_still` + clear at T_C + 12 ms + run at T_C + 13 ms: 30 A back | — | **4.0 ms** after "run", by the hand sum `run.py` line 488 already uses (0.1 ms frame + 1.2 ms wake + 2.0 ms zero + 30/8 periods + 0.5 ms loop). Peak under 33 A, no trip | 20 % |
| **planted**: `stop` with `sysok_forced 1` from after start-up (for example T_F − 1 ms) | — | the restart and the 83 A trip **come back**, as today: the check above must FAIL on it. (Corrected in review: forced from t = 0 the line is never seen low, so the boot check of rule 4 keeps both channels off and the run never reaches speed. That is a second planted case, "never starts", not this one.) | must fail |

The `stop_sleep` row (line 224) and the `watchdog` row (line 237) still pass as
written, because their bound is DRV_SLEEP or WDT + DRV_SLEEP. Their tighter
"under 1 µs" bound is new.

The sentence at line 227, "The stop line acts on ENABLE alone; the six commands
are not taken low", is then false. It must change to say the FPGA takes them low
0.14 µs after the pin. The README's part 3 table, the part 8 table row "stop
line, watchdog: yes: FAIL", and "What should change, B" must change with it.

### 4.2 Block tests

- **`fpga/dual/tests/test_channel_core_props.py`.** Add a rule "sys-stop":
  - after `sys_ok` falls with the channel in any state, all six commands are
    low from 3 clocks later and `fpga_en` from 1 clock later;
  - they stay low until a clear-faults with state 0 and `sys_ok` high;
  - `sys_ok` rising never starts the PWM by itself.

  Planted faults:
  - `stopped` never set (the latch line dropped);
  - clear accepted with `sys_ok` low (`&& sys_ok` dropped from the clear);
  - `fpga_en = run` (the gate dropped).

  Each must fail. No motor is needed. This bench has no back-EMF, so it cannot
  show the `fast` latch-up. Lesson 21's `stop` run at 30 A of field weakening
  is what exercises it. With today's code the open-mode path already ends the
  latch-up (3.2), so a planted `.fast(fast)` would not fail there. It would
  fail only once lesson 21's C is in.
- **`fpga/dual/test_mul_dsp.py`.** Known answer unchanged: both channels run
  with the right multipliers. Planted: with `t.sys_ok = 1` from c = 0 (never
  seen low), neither channel may enable. That is the boot check of rule 4.
- **`fpga/dual/test_cst.py`.** The planted pull-up of 3.5 must be caught. This
  also makes the test pass again (claims finding 40).

### 4.3 What must still pass unchanged

- **Lessons 14, 15 and 16.** Lesson 14 run B checks that channel 2's ENABLE and
  gates are off under 2 clocks after the line falls, which is the hardware path,
  unchanged. Lesson 15 line 106 pulls the line at the end. Its rig obeys ENABLE
  at once, so the FPGA's cut adds nothing physical.
- **Lesson 22.**
- **`make check`.**

All of these must be **re-run**. They were not run here.

### 4.4 What the tests do not cover

- R158 itself, and the pin's pull: the rig leaves R158 out, and the planted
  pull-up is a text check of the pin file.
- `PULL_MODE=DOWN` reaching the bitstream (3.4).
- A sub-clock glitch on `SYS_OK`: it may be missed, or may cause a nuisance
  stop (5).
- A stopped FPGA clock. Its outputs freeze, and only the watchdog and tSLEEP act
  (lesson 14 runs C and D). This change helps only while the FPGA runs.

## 5. Logic and timing, estimated from `fit.py` and README figures

Today: 17,436 places by yosys's count with the module's top; 18,028 by
nextpnr. `fit.py` fails above 18,000. A trial of 18,759 did not place. Slowest
path: `regs.i_max` → `core.iq_paced`, 15.2 ns of 27.8 ns (65.7 MHz, seed 1).
Seeds 2 and 3 reach 68.7 and 71.3 MHz.

| where | flip-flops | LUT4 (estimate) |
|---|---|---|
| `dual_top`: `so[1:0]`, `so_seen`, `may_run` | 3 | 1 to 2 |
| per channel: `stopped` and its next state (`sys_ok`, `run`, `run_req`, `clear_fault`, `state[1:0]`, itself: 7 inputs) | 1 | 2 to 3 |
| per channel: `awake`/`waking` clear (+2 inputs), run request (+2), `fast` (+1), `fpga_en` | 0 | 3 to 4 |
| status bits | 0 | 0 |
| **total** | **5** | **about 13 to 18** |

That gives about 17,450 places of the 18,000 line (75.7 % of the part): about
0.1 % added. It is far inside the room `fit.py` describes. yosys and abc
re-optimise the whole netlist on any change, though, and runs have moved by
tens of places for unrelated reasons. So the true change may be larger or
smaller. **Not measured.**

Timing: there is no new adder or comparator. Every new path is one to three
logic levels between flip-flops. The `iq_paced` reset term
(`rst || !run || !awake || !zeroed`) keeps its form, because `awake` is a
register. So the slowest path is not touched. Expect Fmax to stay within the
seed-to-seed spread (about 8 %).

The ball-to-flip-flop path of `sys_ok` is unconstrained, like `trip` and
`nfault` (no `set_input_delay` in `tang25k.sdc`). nextpnr may add a fourth
"could not use the short dedicated wire from a pin's input buffer" warning
(README line 145 lists three). That is harmless, but `build.py` prints the
count.

## 6. Risks, and how this item meets the other wiring items

1. **It must land in one commit with sim.cpp and the benches (3.7, 3.8).** An
   undriven `sys_ok` is 0 in Verilator, so `may_run` is 0 and no channel runs.
   Lessons 14 to 16, 21 and 22, `test_mul_dsp`, the props test and
   `test_tang25k_top` would all fail.
2. **w01, gate-driver set-up (`DRV8353.md` section 6).** Both edit the same
   wake-up block, the run-request line and the status word. Merge them into
   one form:
   - `if (!run || !sys_ok || stopped) begin awake <= 1'b0; waking <= 0; drv_go <= 1'b0; end`.
     Clearing `drv_go` aborts a set-up under way: go low stops it at once
     (`drv8353_cfg.v` header).
   - run request:
     `run_req && sys_ok && !stopped && nf2 && !t2 && !tripped && !drv_bad && (adc_ready || drv_go) && mul_ok`.
   - status: bit 11 `drv_bad`, bit 12 `stopped`, bit 13 `sys_ok`.

   Because `stopped` is cleared only in OFF, every restart after a stop runs the
   set-up again. That is what the driver needs after a sleep: registers reset,
   p53. It also answers the integration list's note "also makes drv8353_cfg
   redo".
3. **Lesson 21 D (`.fast(fast && !t2 && nf2)`), and audit finding 3.** These
   are the same port. Combine them: `.fast(fast && !t2 && nf2 && !stopped)`.
4. **H13, the trip answered with a hard stop.** Combine:
   `assign fpga_en = run && !hw_trip && !stopped;` and
   `.hard_stop(hw_trip || stopped)`. The props test's proposed change
   `.run(run && awake && !t2 && !tripped)` stays compatible with this item.
   This item keeps `.run(run && awake)` and stops through `awake`.
5. **Lesson 21 C, starting into a turning motor (the `moved` hunk at line
   284).** With `awake` cleared while `run` is still 1 (RAMP), C's `!awake`
   branch runs and watches the count. The PWM stays off, because `going` needs
   `awake` too, and `stopped` clears only in OFF, where C's `!run` branch
   resets `moved`. One effect is not harmless (added in review). Under C,
   `zeroed` stays 1 while `!awake` once the rotor has moved, so the current
   loop is no longer open during the stop. Its P term and `ff` then hold
   `vmag` high at speed, and only `fast && !stopped` ends RAMP (3.2). So C
   needs this item's `fast` term, or lesson 21 D's. Apply C after this item
   and re-check the props `zero` rule.
6. **Status bits are running out.** Bits 15 and 14 are the last free ones. The
   over-temperature item and the pins review's "raw `t2` in a spare bit" want
   them. If more items come, a second status register in `can_regs2.v` is the
   way out. Its header (lines 23-24) must list bits 11 to 13 either way.
7. **Nuisance stops.** There is no filter. A noise pulse on `SYS_OK` long enough
   to be sampled (about 28 ns) stops both channels until a clear. That is
   fail-safe, but it can be annoying. RUN's slow edge (pins review P4/P9; the
   OPEN line about the may-run gate's 10 ns/V) can make `SYS_OK` chatter at a
   stop or run edge. That does not matter here, because the latch is already
   set by then. A filter of N clocks is possible. A low shorter than tRST
   (5 µs min, SLVSDY6A p12) is not shown by the datasheet to do anything to the
   driver, but nor is it shown to do nothing. **Owner's choice; none
   proposed.**
8. **The latch changes the host's procedure only slightly.** After a stop: wait
   for state 0, clear, run. That is the same as after a trip. A host that sets
   "run" while the line is low gets a latched stop and must clear: this is
   intended.
9. **The pull-down is unverified in the tools** (3.4), and IPD has no minimum.
   The boot check in `dual_top.v` does not depend on the pull. It catches a line
   that never reads low, with either pull. The pull matters only for an open
   wire, which reads low and so refuses to run: fail-safe in either case. The
   board pull-down on `SYS_OK` that fmea H22 proposes is a separate circuit item
   and covers U44's output being open.
10. **No circuit change is needed for the 0.2 µs cut.** Lesson 21 B proposed
    ANDing `SYS_OK` into the trip gates. The FPGA now gives the same cut
    (0.34 µs) whenever its clock runs. The circuit proposal still covers a hung
    FPGA during the driver's 1 ms tSLEEP. It stays a separate decision for the
    owner.
11. **Paperwork once applied:**
    - `circuit.py` `FPGA_MUST["sys_ok"]` (line 1293; `check.py` part 13
      prints it as OPEN), and the comments about `sys_ok` at lines 444 and
      488-491. (Corrected in review: line 448 is about losing the cable, and
      "The FPGA's side is not done here" is in `decisions.md` 41 a, not
      `circuit.py`.)
    - `decisions.md` 41 a's cost column ("The FPGA's side is not done here"),
      and a new entry: latch, the boot check, pull-down, status bits;
    - `features.md` line 186;
    - `datasheet-log.md` rows for:
      - DS1103 table 3-16 (IPD) and table 3-23 (VIH),
      - UG304 3.5.4 and 3.5.11,
      - SN74LVC1G08 VOH (SCES217AA p6),
      - SN74LVC1G123 table 7-1 (p13), as used here.

## 7. Sources read

**Project files:**

- `fpga/dual/rtl/channel_core.v` (whole), `dual_top.v` (whole),
  `tang25k_top.v` (whole), `drv8353_cfg.v` (header), `foc_core2.v` (hold)
- `fpga/trial/rtl/safety.v` and `pwm3.v`
- `fpga/dual/make_cst.py`, `test_cst.py`, `build.py`, `fit.py`,
  `test_mul_dsp.py`, `README.md`, `DRV8353.md` section 6, `INTEGRATION-TODO.md`
- `fpga/dual/tests/test_channel_core_props.py`,
  `channel_core_props_harness.cpp`, `tang25k_top_tb.v`
- `fpga/dual/formal/tang25k-gating/stubs.v` and `wrapper.v`
- `board/dual/circuit.py`: the stop line, the may-run gate, the pin table,
  BOARD_PINS, R158, FPGA_MUST, OPEN
- `board/decisions.md` 41
- `board/features.md`
- `board/reviews/audit-2026-12-10.md` (0, 7, 8), `fmea-2026-12-10.md` (H13,
  H22, H23), `claims-2026-12-10.md` (40), `pins-2026-12-10.md`
- `sim/14_closed_loop/sim.cpp`, `netlist.py`, `rig.py`, `run.py` (run B)
- the scratch list `integration_todo.md`

**Branches:**

- lesson 21, `worktree-agent-a5f06cdf5fdd45424`: `sim/21_faults/README.md`,
  `scenarios.py`, `run.py` part 3, and its `sim.cpp` and `netlist.py` diff
- lesson 22, `worktree-agent-aaabf56e3ba05300d`: its `sim.cpp` diff in the same
  region, and its host start sequence

**Datasheets** (all already in `docs/datasheets`; none downloaded):

| document | what was read |
|---|---|
| Gowin DS1103-1.1.1E | table 3-16 pp53-54; table 3-23 p61 |
| Gowin UG304-1.3.8E | p5, 3.5.4 p8, 3.5.11 p9 |
| TI SN74LVC1G08 SCES217AA | 5.5 p6 |
| TI SN74LVC1G123 SCES586E | table 7-1 p13 |
| TI DRV8353 SLVSDY6A | p12 (tWAKE, tSLEEP, tRST); p53 (8.4.1.1) |

## Reviewed (2026-12-10)

Every line number, figure and datasheet page above was checked against its
source:

- the RTL: `dual_top.v`, `channel_core.v`, `tang25k_top.v`, `foc_core2.v`,
  `safety.v`, `pwm3.v`, `drv8353_cfg.v`;
- `make_cst.py`, `test_cst.py`, `build.py`, `fit.py`, `README.md`,
  `test_mul_dsp.py`, and the props and `tang25k_top` harnesses;
- `circuit.py`, `decisions.md` 41, `features.md`, and the audit, fmea and
  claims reviews;
- lesson 14's `run.py`, `sim.cpp` and `netlist.py`, and lesson 21's
  `README.md`, `scenarios.py` and `run.py` (on its branch);
- the datasheets: DS1103 tables 3-16 and 3-23, UG304 3.5.4 and 3.5.11,
  SCES217AA 5.5, SCES586E table 7-1, and SLVSDY6A p12 and p53.

Nothing was run.

Most of it held. These were corrected:

1. **Why `fast` needs a term (3.2).** The study said the field-weakening
   latch-up would hold RAMP for ever without it. That is wrong for today's
   code. Clearing `awake` clears `zeroed` (line 284), which opens the current
   loop (`vd = vq = 0`, `foc_core2.v` lines 208 and 210). So `id_fw` unwinds
   by 972 per period and `fast` falls within 7 to 34 periods. The term is kept
   as a safeguard. It becomes necessary once lesson 21's C is applied. Risk 5
   and 4.2 were changed to match.
2. **How long the stop takes to reach OFF (3.2, 4.1).** `safety.v` copies
   `iq_cmd` into the targets on the same tick it leaves RUN (lines 88-90), and
   by then `iq_paced` is already 0. So `stop_still` (30 A, rotor still, no
   field weakening) reaches OFF in 1 to 2 periods, not 100 periods (5.0 ms).
   About 5.0 ms is right only for the field-weakening target at speed:
   5940 / 60 = 99 periods, using `fw_max` = 30 × 198, not 5958. A rare
   2-in-1800 timing case is noted. A row for the `stop` run was added. The
   departure from audit finding 7's corrected fix, point 2, is now stated.
3. **The planted case in 4.1** forced `sys_ok` to 1 from t = 0. With the
   boot check that keeps the channels off, so it would not bring the restart
   back. It must be forced after start-up. The `sysok_forced` comment in 3.8
   was changed to match.
4. **The `tang25k_top` harness (3.7).** `top->sys_ok = 1` in `benign()` would
   fail its own "no gate command rose" check (lines 403-409) through the boot
   check, and lock loss resets `dual_top.v`. It must model the watchdog
   instead.
5. **The citation for SN74LVC1G123 table 7-1.** Table 7-1 gives Q = L for B
   held *low* (after any pulse, note 1), not for "B held steady".
6. **Wrong references:**
   - "comment at `circuit.py` line 448": the quoted sentence is in
     `decisions.md` 41 a; the `circuit.py` comments are at lines 444 and
     488-491;
   - `test_cst.py` `PLANTED` is at lines 187-191;
   - `test_mul_dsp.py`'s C++ is at lines 90-126;
   - `random_inputs()` is at line 130;
   - the "1.94 ms" of lesson 21 is measured from the kicks stopping, not
     from WDT_OK falling.
7. Status bit 13 shows `may_run`, so it reads 0 until the boot check has
   passed. The status-word comment now says so.

Confirmed unchanged, among others:

- the clock arithmetic: 27.8 ns, 5 clocks = 139 ns, plus tPD 200 ns =
  0.34 µs;
- the datasheet figures: DS1103 IPD 400/150/50 µA, leakage 10 µA, C1 8 pF
  and VIH 2.0 V (pp53, 54 and 61); VOH 2.4 V at −16 mA (SCES217AA p6);
  tSLEEP, tWAKE and tRST (SLVSDY6A p12);
- the margins of the R158 pull-down table;
- the port and pin counts: 41 → 42 ports, 42 → 43 pins;
- the fit figures (17,436 / 18,028 / 18,000 / 18,759 places, 65.7, 68.7 and
  71.3 MHz);
- lesson 21's 83 and 84 A trips at 54, 51 and 73 µs, and the run.py lines
  224, 227, 237, 242-250 and 488.
