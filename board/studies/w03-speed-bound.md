# Wiring plan w03: a speed bound from the back-EMF figure (`ff`)

Written 2026-12-10, read-only. Nothing was built, simulated or synthesised. The only thing run was a few lines of
python arithmetic, and every figure from it is shown with its sum. "Unverified" means nobody has checked it
against a source or a run.

## In one paragraph

No part on this board limits the bus once a bridge is off and the battery's path is open. In that state the
MOSFETs' diodes charge the bus to the motor's own voltage. So the FPGA has to keep that voltage under 58 V
(`board/dual/circuit.py` line 1289, `FPGA_MUST["back_emf_line_peak_V"]`). The FPGA already works out a figure
proportional to that voltage every PWM period: the feed-forward product `turn x kff`. The plan is to compare that
product, **before it is held to 16 bits**, with a new register (33). Above the limit, torque that would drive the
motor faster is set to zero. Braking torque and field weakening carry on. Field weakening is allowed only when
`kff` is set, because otherwise the bound cannot work. The bench check has exact known answers, worked out
below. The closed-loop proof is lesson 21's `trip_open_deep` case, which fails today and should pass afterwards.

## Terms (each used below)

- **Back-EMF**: the voltage a turning motor makes. It rises with speed. For the D5065 in lessons 15 and 21 it is
  3.70 mV per rpm between two wires, at the peak (`sim/21_faults/README.md` line 45; python below: 3.7037).
- **Flux** (more exactly, flux linkage): the motor constant that links speed to voltage. Line-to-line peak
  back-EMF = sqrt 3 x flux x electrical speed.
- **Field weakening**: current pushed against the magnets so that the motor can go faster than the bus would
  otherwise allow. It only works while the bridge is switching (lesson 21, terms).
- **`turn`**: how far the electrical angle moved in the last PWM period, where 65536 is one electrical turn
  (`channel_core.v` line 177).
- **`kff`**: register 29, the back-EMF constant in the units the loop wants. It is set by identification
  (`identify.v` line 312: "dvq x 4096 / (counts per 128 ticks x pairs)") or written by the host.
- **`ff`**: `turn x kff / 256`, the voltage the loop adds to its q axis. It is a Q15 number, where 32768 = 1.0
  of voltage = bus / sqrt 3 (`foc_core2.v` lines 4-5).
- **PWM period**: 50 us (HALF = 900 at 36 MHz, `channel_core.v` line 31; line 35: "5.3 us of the 50 us period").
- **Place**: one LUT4 or one ALU cell. That is what `fpga/dual/fit.py` counts.

## 1. What the change must do, and why

### The findings it answers

| Source | What it says |
|---|---|
| `board/reviews/audit-2026-12-10.md` finding 12 (lines 526-566) | Field weakening has no speed bound. A hard stop above about 16,300 rpm with the battery path open puts 60 to 80 V on the bus. The verifier's corrected fix has three points: (1) the limit must be absolute volts, not a ratio of the bus; (2) do not rely on `ff` alone, because `kff` resets to 0 and with `kff` = 0 the bound never acts (hold `id_fw` at 0 while `kff` is 0, or add a plain limit on `turn`); above the limit, take the torque current to zero or to braking; (3) bound register 6 itself, with a documented ceiling of 30 A (the figure lesson 15 showed safe). **This plan does points 1 and 2 only; point 3 is left open for the owner** (review correction) |
| audit finding 20 (lines 840-875) | Above about 17,400 rpm the SMBJ58A conducts steadily. The fix is to enforce a limit on speed in the FPGA, not on amps |
| `sim/21_faults/README.md` (branch `worktree-agent-a5f06cdf5fdd45424`), finding 1 and proposal A (lines 10-13, 258-268) | With 60 A of field weakening the motor reaches 19,040 rpm. After a trip with the battery open, the surge diode holds 66.5 V and has to lose 23 W (FAIL). Proposal: "compare the feed-forward voltage `ff` ... with a limit from a new register, and above it take the torque target to zero" |
| `board/decisions.md` line 1334 (41 d) | "Written as a limit for the FPGA: back-EMF under 58 V line to line at the peak". 58 V is the surge diode's stand-off voltage |
| `board/dual/circuit.py` lines 1168-1181, 1289 | `FPGA_MUST`: "keep each motor's back-EMF under 58 V ... whatever the bus reads and however much field weakening is asked" |
| `board/features.md` line 186 | The same limit, listed under "Limits the FPGA must keep, because no part on the board does" |

Datasheet check (CLAUDE.md "always" rule), read again for this study in `docs/datasheets/vishay_smbj.pdf`
(Vishay doc. 88392):
- p2, row SMBJ58A: stand-off 58 V; breakdown 64.4 to 71.2 V at 1.0 mA; 93.6 V at 6.4 A.
- p1: 600 W for a 10/1000 us pulse; 5.0 W only "on infinite heatsink at TA = 50 C".

### Why 58 V is the right figure to compare with

Lesson 21's rule (README lines 83-89) is that with the bridge off and the battery gone, the bus rises to the
motor's voltage less two diode drops, and no further:

    bus = back-EMF - 1.4 V

So a back-EMF of 58 V leaves 56.6 V on the bus. That is under the lowest over-voltage trip, 58.2 V
(`board/features.md` line 124: "trip 58.2 to 63.1 V, at rest"), and under the diode's 64.4 V.

### Why `ff` as it stands cannot be used: it is held at 16 bits

`ff` is held to +32767 / -32768 (`channel_core.v` line 182). In its units, 32768 means a line-to-line peak equal to the
bus voltage that `kff` was found at. (Phase peak = ff/32768 x V/sqrt 3, and line to line is sqrt 3 times that.)
On a 50.4 V bus, 58 V is 58 / 50.4 x 32768 = **37,709**, above anything `ff` can hold. `ff` saturates at about
13,600 rpm (turn 5,201: 5,201 x 1613 >> 8 = 32,771), just above base speed. Above that it cannot tell 13,700 rpm from 19,000. The bound has to read the
product **before** it is held: `ff_w = m_p >>> 8` (line 166), at the step where it is valid (`mstep == 3`).

Arithmetic (python; `KFF` exactly as `sim/21_faults/scenarios.py` line 24 computes it, FLUX = 8.27/270/(1.5 x 7)):

| rpm | turn per period | ff_w = turn x 1613 / 256 | back-EMF (3.7037 mV/rpm) | ff_w / 32768 x 50.4 V |
|---|---|---|---|---|
| 13,300 (top speed without field weakening, lesson 15) | 5,085 | 32,039 | 49.26 V | 49.28 V |
| 15,480 (lesson 21, 30 A of field weakening) | 5,918 | 37,288 | 57.33 V | 57.35 V |
| **15,660** (58 V) | 5,987 | 37,722 | 58.00 V | 58.02 V |
| 19,040 (lesson 21, 60 A of field weakening) | 7,279 | 45,863 | 70.5 V | 70.5 V |

(58 V exactly is ff_w = 58 / 50.4 x 32768 = 37,709; `turn` at 15,660 rpm rounds to 5,987, which gives 37,722.)

The last two columns agree. So `ff_w / 32768 x V` is the back-EMF, where V is the bus `kff` was found at.
KFF = 1612.5, which rounds to 1613.

### Units: why the limit is "absolute volts" only relative to the bus `kff` was found at

The current loop does not scale its voltage by the bus it measures (lesson 21, G). `kff` is therefore a figure
relative to **the bus at the moment it was identified** (or the bus the host assumed when it wrote register 29).
It is not relative to the bus now. The true back-EMF is `ff_w / 32768 x V_kff`, whatever the bus reads now. A
fixed register therefore **is** a fixed number of volts, once V_kff is known. The audit verifier's warning
(finding 12, point 1) applies to a host that writes one fixed ratio whatever its battery. The register's
description must say "58 / V_kff x 32768", not "a ratio".

### What "above the limit" does: zero driving torque only

- **Torque that would drive the motor faster** (the same sign as `turn`) is set to zero. The code already takes
  the sign of `turn` as the direction of rotation: `brake` on line 220.
- **Braking torque is not touched.** The stop-above-base-speed path (`I_BRAKE`, lines 211-221) and a host
  asking to slow down must still work above the bound. Zeroing all torque would take away the only way to bring
  the speed down.
- **Field weakening is not touched.** Above base speed it is what keeps the current under control. Cutting it
  while the motor turns is exactly the uncontrolled diode current the project wants to avoid (lesson 15:
  12.5 A; audit finding 23).
- **Field weakening needs `kff`.** If `kff` is 0, `ff_w` is 0 and the bound can never act (audit finding 12,
  point 2). Field weakening is the only way this motor gets over base speed by its own doing ("a board that
  never weakens the field cannot over-volt its own bus by its own doing", lesson 21 line 100). So field
  weakening is allowed only if `kff` was non-zero when the run began. This is latched while the bridge is off,
  so that writing register 29 mid-run cannot remove field weakening in one clock (the hazard of audit
  finding 23).

### What it does NOT cover (to be written into the code comment and `features.md`)

- A motor **driven faster from outside** (downhill, a second motor on the shaft). Zero torque does not slow it
  down. Only a brake resistor or a motor whose voltage at that speed is under 58 V cures that (lesson 21, A).
- A **wrong `kff`**. Lesson 16 allows 6 %. Lesson 22 (branch `worktree-agent-aaabf56e3ba05300d`, README
  lines 85-86, 134-137) found +6.1 % on one board and says the bus reading the host would use to convert is
  -6.1 / +5.4 % at worst. A `kff` that is 6 % low, combined with a bus reading 6.1 % low, lets the back-EMF reach
  58 / (0.94 x 0.939) = 65.7 V, above the diode's 64.4 V. The method has so far read **high** on every motor
  (lesson 16 table: 0 to +3 %), and that errs on the safe side. That is an observation, not a guarantee. See
  section 5, risk 1.
- **Encoder faults**: a slow false count (lesson 21 finding 6) makes `turn` too small, and the bound is then too
  lax. A dead encoder reads speed 0. Lesson 21 shows that at top speed that ends in an overcurrent trip within
  about 140 us anyway.
- **Identification** (`ident_active`). Its torque bypasses the bound, as it bypasses register 32 today (audit
  finding 22). `kff` is unknown at that point in any case.

## 2. Files, lines and the proposed diff (NOT applied)

Two ways to act at the limit were weighed:

| | A: hard zero (proposed) | B: taper over a band below the limit |
|---|---|---|
| What | above the limit, driving torque = 0 | driving torque held to 16 x (limit - emf), so 0 at the limit |
| Places, both channels (by hand, sec. 4) | about 190 | about 340 (needs a 16-period average: one encoder count is 353 ff units, so an unaveraged taper jumps by 16 x 353 = 5,645 units = 28 A per count) |
| Behaviour when held at the limit | torque chatters between 0 and a few amps, paced at 8 A per period by `I_SLEW` | smooth |
| Bench answer | exact: 0 or unchanged | exact, but more cases |

**A is proposed.** The bound is protection, not a speed controller: a host that wants a top speed sets it in
speed mode. The FPGA's room is about 560 to 640 places (sec. 4). The task's own wording is "zero torque above".
B is the upgrade if lesson 21's rerun shows chatter that matters.

### `fpga/dual/rtl/channel_core.v`

```diff
@@ line 55, the ports
     input  wire signed [15:0] i_max,                // the most current in the windings (register 32)
+    input  wire        [15:0] emf_max,              // register 33: the most back-EMF, in ff's units before ff is held
+                                                    // to 16 bits (32768 = the bus kff was found at, line to line, peak)
@@ after line 166 (wire signed [33:0] ff_w = m_p >>> 8;)
+    // THE SPEED BOUND (proposed 2026-12-10; audit findings 12 and 20; lesson 21 finding 1; circuit.py FPGA_MUST).
+    // Nothing on the board holds the bus once a bridge is off and the battery's path is open: the MOSFETs' diodes
+    // charge it to the motor's own voltage. So the motor must not be driven past the speed at which that voltage is
+    // 58 V line to line (15,660 rpm for lesson 15's motor). ff_w, the feed-forward product before it is held to 16
+    // bits, IS that voltage: ff_w / 32768 x the bus kff was found at. (ff itself saturates just above base speed.)
+    // Above emf_max no torque is given that would drive the motor faster. Braking torque and field weakening go on.
+    // NOT COVERED: a motor driven faster from outside; a wrong kff (register 29); a sensor that under-counts.
+    wire        ff_big = ff_w[33] ? !(&ff_w[32:17]) : (|ff_w[32:17]);          // |ff_w| over 17 bits
+    wire [16:0] ff_abs = ff_big ? 17'h1FFFF : ff_w[33] ? ~ff_w[16:0] : ff_w[16:0]; // ~ : 1 count low, 1.5 mV
+    reg         over;                                                          // above the bound, last period
@@ line 178, the reset of the multiplier's products
-        if (rst) begin mstep <= 0; ff <= 0; vdid <= 0; vqiq <= 0; iq_cut <= 0; i_batt <= 0; end
+        if (rst) begin mstep <= 0; ff <= 0; vdid <= 0; vqiq <= 0; iq_cut <= 0; i_batt <= 0; over <= 1'b0; end
@@ line 182, step 3 (turn x kff is kept here)
-            4'd3: begin ff <= (ff_w > 34'sd32767) ? 16'sd32767 : (ff_w < -34'sd32768) ? -16'sd32768 : ff_w[15:0]; mstep <= 4'd4; end
+            4'd3: begin ff <= (ff_w > 34'sd32767) ? 16'sd32767 : (ff_w < -34'sd32768) ? -16'sd32768 : ff_w[15:0];
+                        over <= (ff_abs > {1'b0, emf_max}); mstep <= 4'd4; end
@@ line 221
-    wire signed [15:0] iq_want_raw = ident_active ? ident_iq : stopping ? brake : iq_want;
+    // torque the same way as the motor turns, while it is over the bound (the sign rule is brake's, line 220)
+    wire speeding = over && ((turn > 16'sd0 && iq_want > 16'sd0) || (turn < 16'sd0 && iq_want < 16'sd0));
+    wire signed [15:0] iq_want_raw = ident_active ? ident_iq : stopping ? brake : speeding ? 16'sd0 : iq_want;
@@ lines 251-256, field weakening
     reg  signed [15:0] id_fw;
+    // FIELD WEAKENING ONLY WHILE THE SPEED BOUND CAN ACT: kff (register 29) non-zero when the run began. Latched while
+    // the bridge is off, so writing register 29 at speed cannot take field weakening away in one clock.
+    reg  fw_armed;
     wire signed [17:0] fw_n = id_fw + ($signed({1'b0, 17'd31130} - {1'b0, vmag}) >>> 5);
     always @(posedge clk) begin
-        if (rst || !run || aux[15:8] == 0) id_fw <= 0;
+        if (rst) fw_armed <= 1'b0; else if (!run) fw_armed <= (kff != 16'sd0);
+        if (rst || !run || aux[15:8] == 0 || !fw_armed) id_fw <= 0;
         else if (adc_done) id_fw <= (fw_n > 18'sd0) ? 16'sd0 : (fw_n < -fw_max) ? -fw_max : fw_n[15:0];
     end
@@ line 324, status
-    assign status = {5'd0, !mul_ok, awake, adc_ready, tripped, fault_sense, nf2, fault_link, fault_over, run, state};
+    // bit 14 (proposed): over the speed bound (register 33) last period. Bit 11 is already promised to drv_bad
+    // (fpga/dual/DRV8353.md lines 323-327 and 399-402), bits 12 and 13 to the sys_ok latch (study w02).
+    assign status = {1'd0, over, 3'd0 /* 13:11, the other changes */, !mul_ok, awake, adc_ready, tripped, fault_sense, nf2, fault_link, fault_over, run, state};
```

Timing within the period. `over` is set at the clock where `mstep == 3`. At `mstep == 4` the multiplier's input
is `iq_want_raw` (the `default` row of the case on line 173), so the zero goes into `iq_cut` in the same period:
it is kept at step 6 (line 185). From there it goes through `iq_asked` (line 233) to `iq_paced` at the next
reading, falling at 8 A per period. Nothing new reads the multiplier, so the step sequence (lines 176-189) is
unchanged.

### `fpga/dual/rtl/can_regs2.v`

```diff
@@ header, after line 14
+//   33 the most back-EMF the motor may make (2026-12-10, proposed), in the feed-forward's units: 32768 = the bus
+//      voltage kff (29) was found at, line to line, at the peak. Above it no torque is given that drives the motor
+//      faster. For a kff found on a bus of V volts write 58 / V x 32768 (37709 at 50.4 V). 31676 after reset: 58 V
+//      for any kff found on a bus up to 60 V. NOTE: on a full battery it is reached even WITHOUT field weakening
+//      (about 13,150 rpm against 13,300 rpm for lesson 15's motor on 50.4 V), so the host must write it.
@@ line 42
     output reg  signed [15:0] batt_max, regen_max, i_max,
+    output reg         [15:0] emf_max,
@@ line 79, the read side
-        ... 5'd31: rd = regen_max; 6'd32: rd = i_max;
+        ... 5'd31: rd = regen_max; 6'd32: rd = i_max; 6'd33: rd = emf_max;
@@ line 88, reset: add
+            emf_max <= 16'd31676;
@@ line 118, the write side
                         6'd32: i_max <= value;
+                        6'd33: emf_max <= value;
```

### `fpga/dual/rtl/dual_top.v`

```diff
@@ line 67
         wire signed [15:0] batt_max, regen_max, i_max;
+        wire        [15:0] emf_max;
@@ line 92 (regs instance): after .i_max(i_max)
+            .emf_max(emf_max),
@@ line 102 (core instance): after .i_max(i_max)
+            .emf_max(emf_max),
```

### The register's default: an owner decision

| Default | Meaning | For | Against |
|---|---|---|---|
| **31,676** (proposed) = 58/60 x 32768 | 58 V for a `kff` found on any bus up to 60 V | Safe whatever bus identification ran on | Field weakening gains nothing until the host writes register 33. **And it binds even without field weakening** (review correction): the 95 % hold (31,130, line 252) belongs to field weakening only; with `aux[15:8]` = 0 the loop may use the full voltage, and the motor's lightly loaded top speed on 50.4 V, 13,300 rpm, is ff_w = 32,039, above 31,676. On 50.4 V it binds at 13,154 rpm, about 150 rpm under the speed the motor reaches without field weakening. It binds whenever the bus now is within about 1 % of the bus `kff` was found at, or above it |
| 37,709 = 58/50.4 x 32768 | 58 V on a full 12-cell battery (`features.md` row N) | Lesson 21 runs unchanged (15,480 rpm is 105.7 counts a period, never 107). Lesson 15 part 5 is **not** quite unchanged: its 15,600 rpm is 106.5 counts a period, so about half its periods read 107 counts (ff_w 37,754) and are over the bound (review correction; see sec. 3b) | If `kff` was found on a 60 V bus, it allows 69 V |
| 0 | no driving torque once the motor turns one count a period (146 rpm) or more; at rest `ff_w` is 0 and torque is given | Fails safe and loudly | The board does almost nothing until it is set |

### Documents to change when it is applied

- `fpga/dual/README.md`: the register list.
- `host/motorctl/registers.py` (the host library's register table, line 75 for register 32, and its `RESET`
  dict, line 81): add register 33 and its reset value, and decode status bit 14 (review addition).
- `board/features.md`: the "Limits the FPGA must keep" row (line 186). It becomes "FPGA: bench-checked;
  closed-loop: lesson 21". Keep it OPEN until lesson 21 passes.
- `circuit.py` `FPGA_MUST` (line 1289) and `check.py` part 13: leave them OPEN until then. Say why.
- `channel_core.v` header: add the bound to what the block does.

## 3. The tests that prove it

### 3a. Bench: `fpga/dual/tests/test_channel_core_props.py` (in `make check`)

The harness turns the encoder at a set rate and has no motor (its docstring, lines 10-18). That is enough here,
because the bound depends only on `turn`, `kff` and `iq_want`.

Changes needed first, or the existing checks break:
1. `channel_core_props_harness.cpp`: add `IN(emf_max)` (line 183), and give it 65535 by default (bound off) for
   the existing scenarios. An undriven input reads 0 in Verilator, and **0 means no driving torque once the
   encoder moves a count a period**. Export `over` and `fw_armed` to the log.
2. **`kff` = 0 in the existing field-weakening cases.** `BASE` (line 297) and the case at line 270 set
   `kff 0` and then wait for `fast`. With `fw_armed` they would time out. Set `kff 1`. That makes `ff` at most
   128 units, too small to matter. Say so in the test's text (CLAUDE.md: a check is never changed without
   saying so).

New scenario `speedbound`: torque mode, `kff` = 1613, `emf_max` = 37,709, `iq_cmd` = 30 A (5,958), `pairs` = 7,
encoder 8192 counts per turn. One count per period is 56 units of `turn` (7 x 8). Known answers (python, exact
integer arithmetic as the RTL does it):

| encoder counts per period | rpm | turn | ff_w = turn x 1613 >> 8 | over | iq_want_raw at step 4 |
|---|---|---|---|---|---|
| 100 | 14,648 | 5,600 | 35,284 | 0 | 5,958 (unchanged) |
| 106 | 15,527 | 5,936 | 37,401 | 0 | 5,958 |
| 107 | 15,674 | 5,992 | 37,754 | **1** | **0** |
| 110 | 16,113 | 6,160 | 38,812 | 1 | 0 |
| 110, `iq_cmd` = -30 A (braking) | | 6,160 | 38,812 | 1 | -5,958 (unchanged) |
| -110 (turning backwards), `iq_cmd` = -30 A | | -6,160 | -38,813 (ff_abs 38,812) | 1 | 0 |
| -110, `iq_cmd` = +30 A | | | | 1 | +5,958 (unchanged) |
| 110, run stopped (state 2) | | | | 1 | `-I_BRAKE` (-1,986), unchanged |

Also check:
- `iq_paced` falls to 0 within 4 periods of `over` (5,958 / 1,589 rounded up).
- Status bit 14 equals `over`.
- `kff` = 0 when `run` began, `aux` = 40 << 8, voltage near its limit: `id_fw` stays 0 for the whole run.
- `kff` written from 0 to 1613 during the run: `id_fw` still stays 0 until the next stop and run.

Planted faults (the file's `plant` mechanism, described at lines 62-67, listed at lines 122-192), each of which must turn a line to FAIL:
(P1) `speeding` forced to 0; (P2) the `!fw_armed` term removed; (P3) the sign test inverted, so that braking is
cut. Add `test_can_regs2.py` cases too: register 33 reads 31,676 after reset, and takes a write and reads it back.

**What the bench does not cover:** no motor, so nothing about speed, voltage or the bus.

### 3b. Closed loop: lesson 21 (branch `worktree-agent-a5f06cdf5fdd45424`, not in `make check`)

`trip_open_deep` (scenarios.py line 296): 60 A of field weakening, trip, battery lead open. Today it reaches
19,040 rpm and the diode holds 66.5 V at 23 W (FAIL). With the change, and the scenario writing register 33 =
37,709, the hand figures are:
- The speed settles where driving torque equals friction. The rig's B = 1e-4 N m s gives 0.164 N m at
  1,640 rad/s = 5.35 A of torque current (python). The hard zero then holds the speed within one encoder count
  per period of the bound (146 rpm per count): **15,520 to 15,700 rpm**. Not 19,040.
- The bus after the trip with the battery open is the back-EMF less 1.4 V: **about 56.7 V at most** (58.05 V
  at 15,674 rpm, the top of the band). The -1.5 / +0.3 V tolerance is the one lesson 21 uses for the 30 A
  battery-open row (README line 128, `run.py` line 186); it suits this row too. It must stay under 64.4 V,
  so the surge diode carries **0 W**: the power row (README line 130) turns from FAIL to PASS.
- **The 60 A bus row must be rewritten in the same change** (review correction). Today `run.py` line 202
  passes only if the bus is *above* the diode's 64.4 V (`TVS_FIRST < vmax_d < hand_d + 0.3`). With the bound
  the bus stays near 56.7 V, so that row would turn from PASS to FAIL. Replace it with the hand figure above
  and say so in the README (CLAUDE.md: a check is never changed without saying so).
- The planted case is the same run with register 33 = 65535. It must reproduce today's 66.5 V and 23 W.
- A second run left at the default (31,676) must settle between 89 and 90 counts a period: **13,040 to
  13,190 rpm** (90 counts gives ff_w 31,756, over; 89 gives 31,403, under). Not "13,154 or less": the hard
  zero holds the speed within a count of the bound, as above.

Before the merge, the rigs of lessons 15, 21 and 22 that use field weakening (`spin()` in lesson 21; lesson 15
part 5, line 108) must write register 33 = 37,709. Their `KFF` is worked out for 50.4 V. Otherwise the default
binds at 13,154 rpm and lesson 15's "18 % more top speed" check fails. Since the default also binds without
field weakening (sec. 2, the default), any rig that runs a motor to its top speed on 50.4 V is slowed by about
1 %: write register 33 in every lesson's `start()`, not only where field weakening is used.

**Lesson 15 part 5 even at 37,709** (review correction). Its README (line 101) gives 15,600 rpm with 30 A of
field weakening: 106.5 counts a period, only 60 rpm under 15,660. About half its periods read 107 counts and
are over the bound, so its top speed will fall towards 15,527 rpm (106 counts), and its "within 0.5 %" check
may fail. Lesson 21's rig reaches only 15,480 rpm with the same setting; why the two differ was not looked
into. Either rerun lesson 15 and accept the new figure (saying why it moved), or give part 5 a little more
(for example 38,100, 58.6 V) and say so.

**Lesson 15 part 6 and lesson 22 finding 1** test something else: the winding limit and the trip with 60 A of
field weakening at speed. The bound would stop the motor reaching the speed where 60 A of field weakening is
used, so those checks would pass for a new reason, or fail. Set register 33 = 65535 there, and write in the
README that the bound is switched off for that part and why.

## 4. LUT and timing impact

The room, from `fpga/dual/fit.py` (docstring and `LIMIT = 18000`) and `fpga/dual/README.md` ("How full it can
get"): 17,436 places placed and routed (with the module's top, about 75 more than fit.py's own count). 18,759
did not place. fit.py's line is 18,000. **The room is about 560 to 640 places for every integration item
together.** The gate-driver configuration alone is expected to take about 110 (`fpga/dual/DRV8353.md` lines 25
and 451).

By hand, per channel. These are estimates. Only `fit.py` gives the real count, and it was not run.

| Piece | LUT4 | ALU | FF |
|---|---|---|---|
| `ff_abs`: 17 inverters merged with the saturate mux, plus `ff_big`. In value `ff_w[33:23]` are copies of the sign (|turn x kff| is at most 2^30), but yosys cannot know that through the multiplier block, so `ff_big` reads all 16 bits 32:17 (about 6 LUT4 more; review note) | ~20 to 26 | | |
| `over`: 17-bit compare with `emf_max` | | ~17 | 1 |
| `speeding`: `turn` and `iq_want` sign / non-zero, AND | ~8 | | |
| `iq_want_raw`: one more input to an existing 16-bit mux | ~16 | | |
| `fw_armed`: 16-input OR of `kff`, one more reset term on `id_fw` | ~6 | | 1 |
| status bit 14 | ~1 | | |
| `can_regs2.v` register 33: write enable, one more 16-bit input on the read mux | ~18 | | 16 |
| **Per channel** | **~69** | **~17** | **~18** |

**Both channels: about 170 to 190 places (say 100 to 280 allowing for the error of a hand count), and 36
flip-flops.** That is a third of the room. The taper (B) would be about 340.

**Timing.** The slowest path is "from the current-limit register (`regs.i_max`) to the paced torque current
(`core.iq_paced`)" (README line 141, 15.2 ns of 27.8 ns on seed 1). This plan does **not** add to that path.
The new logic sits:
- between the multiplier's output flip-flops (`m_p`) and the new `over` flip-flop: a few LUT levels and a 17-bit
  carry chain, alongside the existing `ff` saturation, which already compares the same 34 bits;
- in front of the multiplier's input register, through `iq_want_raw` and `m_a`: one more LUT level.

Neither path reaches a multiplier block's untimed paths differently: `build.py` checks that each block's inputs
come straight from flip-flops (`mul_dsp.v` keeps `a_r`/`b_r` and `p`), and that stays true. Expect no change in
the slowest path. Placement spreads the result over about 8 % between seeds (README line 138; table: 65.7 to 71.3 MHz). The build has
82 % in hand, and needs 10 %. Not checked: `build.py` must be run after the change.

## 5. Risks, and how it meets the other wiring items

### Risks

1. **`kff` and the bus reading set the margin.** Section 1 gives the stack: up to 65.7 V in the worst case of
   lesson 16 and lesson 22 together. The owner chooses between: accept it (the observed error is on the safe
   side); write register 33 for less than 58 V (say 54 V; that costs about 1,080 rpm of field weakening on the
   D5065); or take up lesson 22's 0.1 % bus divider and rail resistors (README lines 136-137), which halve the
   bus reading's error.
2. **Writing register 29 or 33 at speed.** A host can write register 33 = 65535 (bound off) or a wrong `kff`
   at any time. That is the same kind of trust as `batt_max` today. `fw_armed` only stops `kff` = 0 from
   removing field weakening in one clock. It does not check the value.
3. **After identification**, `kff` arrives mid-run (`load_f`), and `fw_armed` stays 0 until the next stop and
   run. That errs on the safe side, but the host must know it.
4. **Chatter at the bound** (hard zero), with steps of 8 A per period. The torque averages to the friction load.
   If lesson 21's rerun shows ripple that matters, move to the taper (B).
5. **Speed mode** (`motion.v`): a target above the bound winds the speed loop's sum up to its own limit. It stops
   there (decisions.md, n/o), but a later lower target answers late. Minor. Worth a line in the README.
6. **The existing tests**: the props harness's undriven `emf_max` = 0, and its `kff 0` field-weakening cases.
   Both are handled in section 3a, but they must be done in the same commit.

### The other wiring items (from `integration_todo.md`)

| Item | Interaction |
|---|---|
| `sys_ok` input and latch (lesson 21 B; FMEA H23) | Both edit `channel_core.v` and both want a status bit. Bit 11 is already promised to `drv_bad` (`DRV8353.md` line 323), w02 takes 12 and 13, so `over` takes 14, which leaves only bit 15 free. No logic shared |
| `.fast(fast && !t2 && nf2)` (lesson 21 D) and audit finding 3, "make `fast` mean speed" | Helps: `ff_abs` is the speed figure finding 3 asks for. `fast = (id_fw != 0) && (ff_abs > ~31,000)` would cost one more 17-bit compare. Do it as a separate change with its own test |
| Encoder-loss check via `vq - ff` (lesson 21 E) | It needs the back-EMF above base speed, where `ff` is saturated. It should use `ff_w` as this plan does (signed, before it is held). Share the wire |
| Run into a turning motor (zeroing hunk, about line 284) | No conflict. A motor turning above the bound when `run` comes gets no driving torque, only braking |
| Held-current fold-back (about 35 A, both motors) | Independent. Both only lower torque. The fold-back will likely act on `i_max`, which is the slowest path. This plan stays off it |
| Over-temperature | Independent. Places budget |
| Lesson 22: `i_max` default 66 A, trip below the FPGA limit | Its case uses 60 A of field weakening at speed. Set register 33 = 65535 there (sec. 3b), or the bound hides the finding |
| Lesson 21 G: bus feed-forward | **If the loop is ever scaled by the measured bus**, `kff`'s units become a fixed nominal voltage and register 33 becomes plain volts. Then the default must be worked out again |
| `drv8353_cfg.v`, minimum pulse width, dead-time width check, `SAMPLE_LAG` | No logic interaction. They share the about 600 places: drv8353_cfg ~110 plus this ~190 leaves ~260 to ~340 |
| Register 32 cap (owner decision, lesson 01) | None |

## Sources read

`fpga/dual/rtl/channel_core.v`, `foc_core2.v`, `can_regs2.v`, `dual_top.v`, `identify.v` (lines 280-323),
`motion.v` (head), `mul_dsp.v` (head); `fpga/dual/fit.py`, `README.md` (lines 120-175),
`INTEGRATION-TODO.md`, `DRV8353.md` (place counts); `fpga/dual/tests/test_channel_core_props.py` (head, lines
145-153, 232-297) and its harness (signal list); `board/dual/circuit.py` lines 1160-1181, 1281-1295, 1318-1341;
`board/decisions.md` line 1334; `board/features.md` lines 124, 184-190; `board/reviews/audit-2026-12-10.md`
findings 3, 4, 12, 20; `sim/15_limits/README.md` and `run.py` (field-weakening lines); `sim/16_identify/README.md`
results; lesson 21 `README.md` and `scenarios.py` (git show); lesson 22 `README.md` (git show);
`docs/datasheets/vishay_smbj.pdf` p1, p2; the scratch `integration_todo.md`.

## Reviewed (2026-12-10)

The reviewer checked every number and citation against its source, read-only: `channel_core.v`, `can_regs2.v`,
`dual_top.v`, `foc_core2.v`, `identify.v`, `mul_dsp.v`, `fit.py`, the `fpga/dual` README and `DRV8353.md`, the
props test and its harness, `circuit.py`, `decisions.md`, `features.md`, audit findings 3, 12, 20 and 23,
lessons 15 and 16, lessons 21 and 22 by `git show` (README, `scenarios.py`, `run.py`), and the Vishay SMBJ
datasheet, pages 1 and 2. The arithmetic was redone in python. Nothing was built or run. These were correct
and are unchanged: the datasheet figures; the `KFF` value (1612.5, so 1613); 3.70 mV per rpm; 15,660, 13,154
and 1,080 rpm; 65.7 V; the bench table's answers; the friction figure (5.35 A); the room in the FPGA (560 to
640 places); and nearly all the line numbers.

What was corrected:
1. The PWM period's source is `channel_core.v` lines 31 and 35, not line 108.
2. Audit finding 12's point 3 was misquoted. "Take the torque to zero or to braking" belongs to point 2. Point 3
   is "bound register 6 itself (30 A)", and this plan does not do it. That is now said, and left to the owner.
3. The arithmetic table: ff_w is 32,039 (not 32,036) and 37,288 (not 37,287). At 15,660 rpm it is 37,722,
   because `turn` is rounded. 37,709 is the exact 58 V figure. `ff` saturates at about 13,600 rpm, not 13,620.
   `ff` is held to +32767 / -32768.
4. The taper (B) jumps by 28 A for each encoder count, not 57 A: 16 x 353 = 5,645 units.
5. **Status bit 11 is already promised** to `drv_bad` (`DRV8353.md` lines 323-327 and 399-402). Study w02
   takes bits 12 and 13. So `over` moves to bit 14 in the diff, the bench check, the cost table and the
   interaction table.
6. **The default of 31,676 does bind without field weakening.** The 95 % hold belongs to field weakening only.
   On 50.4 V the motor's top speed without field weakening (13,300 rpm, ff_w 32,039) is above the bound
   (13,154 rpm). The register's comment and the defaults table are corrected. Sec. 3b now says to write
   register 33 in every lesson's `start()`.
7. **"Lessons 15 and 21 run unchanged at 37,709" is only half true.** Lesson 15 part 5's 15,600 rpm is 106.5
   counts a period, so about half its periods are over the bound. Options for the owner were added.
8. Sec. 3b: the -1.5 / +0.3 V tolerance belongs to lesson 21's 30 A row (README line 128), not the 60 A row.
   That row's check (`run.py` line 202) needs the bus *above* 64.4 V, so the change would make it FAIL. It must
   be rewritten in the same change. The bus figure is now "about 56.7 V at most". The settled speed at the
   default is now 13,040 to 13,190 rpm, not "13,154 or less".
9. Smaller points:
   - The seed spread is "about 8 %" (README line 138), not "+-8 %".
   - The `plant` mechanism is described at lines 62-67 of the props test and listed at lines 122-192.
   - "Register 33 = 0" still gives torque at rest.
   - The cost of `ff_big` was raised a little. Yosys cannot see the sign copies through the multiplier block.
   - `host/motorctl/registers.py` was added to the documents to change.

Not checked by the reviewer: the place and flip-flop counts. They are hand estimates, and only `fit.py` can
confirm them.
