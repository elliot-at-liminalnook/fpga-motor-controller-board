# w01-drv-cfg: wiring `drv8353_cfg.v` into the two-channel FPGA design

Study written 2026-12-10, read-only. Nothing in the project was changed, built or
simulated for it. Every line number is from the working tree as it stood today
(the files are uncommitted in places; re-read before applying).

**What the reader should take away**

- The module that writes the gate driver's settings exists and passes its own
  test, but nothing uses it. Wiring it in is about 35 lines of Verilog in two
  files (a third, `ads7038_link.v`, if the optional 3.2 is taken). The joined-up design will **not** pass `make check` unless about a
  dozen other files change in the same step. The biggest is the closed-loop
  simulation's driver model (`sim/14_closed_loop/sim.cpp`), which has no serial
  port today. Without one, every simulated start would end in a refusal.
- Three lesson scripts were written to **fail on purpose** the day
  `cs_drv_n = 2'b11` disappears (lessons 02, 06 and 08). Lesson 23 was written
  to change what it reports, but has a detection bug: with the planned hunks it
  would go on reporting "reset values". Lesson 03 does not look at the RTL at
  all: its power-up VDS level is a fixed constant and will simply go stale.
- Cost: about **126 logic places** (LUTs and adder cells) and about 68
  flip-flops. That is about a fifth of the ~640 places left under `fit.py`'s
  18,000 line (that line applies to `fit.py`'s own count, which leaves out the
  module's top; counting the top, ~560 are left and it is about 23 %).
  Timing is not a concern: the new paths are 4 to 6 logic levels, against a
  44-cell critical path that already has 12.6 ns of slack.
- The wiring does **not** close the SYS_OK hole (DRV8353.md section 7; audit
  findings 0 and 7; lesson 21 proposal B). The sys_ok item has to clear
  `drv_go` and `awake` **directly**. Dropping the run request is not enough,
  because the safety block's RAMP state keeps `run` high.

Terms used: **SPI** is the four-wire serial port: clock SCLK, data out MOSI,
data in MISO, and a chip select that is low while a chip is being spoken to.
**Chip select (CS)**: the wire that picks which chip on a shared bus listens.
**Open-drain**: an output that can only pull a wire low; a resistor pulls it
high. **LUT/place**: one 4-input logic cell of the FPGA. `fit.py` counts LUT4 +
ALU (adder) cells as "places". **Tripwire**: a check written to fail when a
known condition changes, so that nobody forgets to revisit it.

---

## 1. What the change must do, and why

### The finding

Audit 2026-12-10, finding 9 (damage, verifier high) and finding 10 (damage,
verifier medium), `board/reviews/audit-2026-12-10.md` lines 391-488:

- `dual_top.v:31` is `assign cs_drv_n = 2'b11;`. The DRV8353RS is never written,
  so it runs at its reset values. Those are 1000 mA into the gate and 2000 mA
  out (SLVSDY6A p60 table 15, p61 table 16). They also mean automatic-retry
  over-current with cycle-by-cycle clearing (p62 table 17; p50-51, 8.3.6.3), and
  OCP_ACT = 0.
- The verifier's corrected damage path: 2 A turn-off through the assumed 10 nH
  gives about 120 V of spike above a 50 V bus, on a 100 V MOSFET. The 1.8 V Miller bump fails
  lesson 08's half-threshold rule. Both figures are the project's own hand sums,
  with no measurement behind them.
- The registers are lost on every fall of ENABLE: "In sleep mode all the device
  registers will reset to their default values" (SLVSDY6A p53, 8.4.1.1). On
  this board ENABLE = FPGA_EN AND TRIP_OK AND SYS_OK (`board/dual/circuit.py`
  line 366, the SN74LVC2G08 `EN` gate). So a write once at power-up is not
  enough.
- The audit's item 5 for finding 10: "a testbench case that fails if any
  INH/INL rises before the write and read-back complete, including after a trip
  and reset".

### What the joined design must do

1. After every start (`run` rising, which raises FPGA_EN), wait for the driver's
   port to be ready. That is at most 1 ms (p18, tREADY; p12, tWAKE). The
   existing 24-period wake count is 1.2 ms.
2. Take the shared SCLK/MOSI/MISO wires from the converter link. Write
   registers 2 to 6, read each back, then read register 0 (FAULT bit, p57).
3. Let the bridge switch (`awake`) only if all of them matched. Otherwise
   latch a fault (`drv_bad`), drop the run request, show it in the status
   word, and clear it only with clear-faults while stopped.
4. Give the wires back to the converter link. It sets the converters up again
   and resumes.

The five words are proposals in `fpga/dual/DRV8353.md` section 3:
0x400, 0x343, 0x243, 0x329, 0x2A3. Two of them differ from lesson 08 and need
the owner's decision first: CBC = 0 in register 4, and VDS_LVL = 0.6 V in
register 5. Lesson 02's `DUAL.md` lines 216-219 still give register 4 as
`16'h2643` (CBC 1), so the text disagrees until the owner decides.

### Why the two chips take turns (from the datasheets, re-read for this study)

| Fact | Value | Source |
|---|---|---|
| DRV8353 takes SDI on the **falling** edge, changes SDO on the rising edge | | SLVSDY6A p55 |
| ADS7038 (SPI-00 after power-up) takes data on the **rising** edge | | SBAS979C p22, the protocol table and the text under it (re-read in review) |
| DRV8353 SDO goes Hi-Z after nSCS rises | 10 ns **typical** (NOM column), tDIS_nSCS; **no maximum is given** | SLVSDY6A p18 (column checked with `pdftotext -bbox` in review) |
| ADS7038 SDO goes Hi-Z after CS rises | at most 15 ns, tDZ_CSDO | SBAS979C p7 (read for this study) |
| DRV8353 ignores SCLK/SDI while nSCS is high | | SLVSDY6A p54 |
| ADS7038 ignores SCLK/SDI while CS is high | **not stated: unverified** | DRV8353.md section 2 |
| `ads7038_link.v` keeps the converters' CS **low** for most of each PWM period | | its header, lines 20-23, and S_HOLD at line 110 |

So the driver cannot be fitted between converter bursts. The link has to be
stopped for the 156 µs the driver needs. In the handover the ADS7038 lets go
of MISO within 15 ns at most. The DRV8353's figure is 10 ns typical, with no
maximum stated; its SDO is open-drain, so it can only ever pull the wire low.
The gap the design leaves is 611 ns (the link's GAP of 22 clocks) or more,
about 60 times the typical figure. So the two should never drive at once, but
on the driver's side that rests on a typical value, not a guaranteed one.

---

## 2. The plan, step by step (merge order matters)

1. Merge lessons 21 and 22 (branches `worktree-agent-a5f06cdf5fdd45424` and
   `worktree-agent-aaabf56e3ba05300d`) and the audit-fix worktrees **first**.
   Both lessons rewrite `struct Drv`, `drv()` and `drivers()` in `sim.cpp`:
   - lesson 21 adds `low_for` and `drv_sleep`;
   - lesson 22 replaces the gate-name map with numbered gates (`gnet`, `std::array<int, 6> g`).

   The serial-port model goes on top of both.
2. Lift the driver model out of the unit-test harness into a header that both
   the harness and `sim.cpp` include (section 3.4). `test_drv8353_cfg.py` must
   still pass with the same known answers.
3. Add the port to `sim.cpp` and `netlist.py`, with the new counters. At first
   they only report; they do not yet fail.
4. Apply the RTL hunks (sections 3.1-3.3) and the file lists (3.5) in one
   commit, together with the lesson tripwire updates (3.6) and the host/status
   changes (3.7). Then make the sim counters fail (section 4).
5. Run `fit.py`, then `build.py`. The owner should run these, given today's
   crash under load.
6. Apply the sys_ok item straight after (section 6, risk 1). Lesson 21 part 3
   is its known-answer test.

---

## 3. Files, lines and proposed diffs (NOT applied)

### 3.1 `fpga/dual/rtl/channel_core.v`

This refreshes DRV8353.md section 6's hunks against the current file. Changes
from that note:

- the converter link's hold is **registered** (`link_hold`), so its reset net
  (about 120 flip-flops) is driven by a flip-flop, not by logic;
- the link keeps its last readings while held (3.2, optional).

```diff
@@ port list, line 45-46
     output wire       fpga_en,
+    output wire       cs_drv_n,           // the gate driver's chip select (drv8353_cfg.v, ../DRV8353.md)
     input  wire       nfault,
@@ the wake-up block, lines 266-280
-    reg nf1, nf2, t1, t2, tripped, booted, awake;
+    // THE GATE DRIVER'S REGISTERS ARE WRITTEN AND READ BACK AFTER EVERY RISE OF ENABLE (drv8353_cfg.v, ../DRV8353.md):
+    // it loses them whenever ENABLE is low (SLVSDY6A p53), and at their reset values the gate currents are 1 A and
+    // 2 A, which lesson 08 forbids for this MOSFET. After the wake-up wait drv_go rises; the converter link is held
+    // while the driver has the shared wires; "awake" rises only when the registers have read back right. If they
+    // have not, drv_bad is latched: no run until clear-faults. Status bit 11.
+    reg nf1, nf2, t1, t2, tripped, booted, awake, drv_go, drv_bad, link_hold;
+    wire drv_busy, drv_ok, drv_fail, drv_sclk, drv_mosi, link_sclk, link_mosi;
     reg [5:0] waking;
     reg [3:0] pulse;
     always @(posedge clk) begin
         nf1 <= nfault; nf2 <= nf1; t1 <= trip; t2 <= t1;
-        if (rst) begin tripped <= 1'b0; booted <= 1'b0; pulse <= 0; awake <= 1'b0; waking <= 0; end
+        link_hold <= drv_busy;
+        if (rst) begin tripped <= 1'b0; booted <= 1'b0; pulse <= 0; awake <= 1'b0; waking <= 0; drv_go <= 1'b0; drv_bad <= 1'b0; end
         else begin
-            if (!run) begin awake <= 1'b0; waking <= 0; end
-            else if (adc_done && !awake) begin waking <= waking + 1'b1; if (waking == WAKE - 1) awake <= 1'b1; end
+            if (!run) begin awake <= 1'b0; waking <= 0; drv_go <= 1'b0; end
+            else if (!drv_go) begin if (adc_done) begin waking <= waking + 1'b1; if (waking == WAKE - 1) drv_go <= 1'b1; end end
+            else if (drv_ok && adc_ready) awake <= 1'b1;
+            if (drv_fail) drv_bad <= 1'b1;
             if (pulse != 0) pulse <= pulse - 1'b1;
             if (!booted) begin booted <= 1'b1; pulse <= 4'd8; end            // clock the board's latch once after reset
             if (t2 && run) tripped <= 1'b1;
-            if (clear_fault && state == 2'd0) begin tripped <= 1'b0; pulse <= 4'd8; end
+            if (clear_fault && state == 2'd0) begin tripped <= 1'b0; drv_bad <= 1'b0; pulse <= 4'd8; end
         end
     end
@@ the converter link, lines 299-300
-    ads7038_link adc (.clk(clk), .rst(rst), .sample(sample_late), .filt(aux[1:0]), .sclk(adc_sclk), .cs_n(adc_cs_n), .mosi(adc_mosi),
+    // the link is held while the driver has the wires: its chip select is then high, its clock and data low. Each side's
+    // clock and data are low when it is not its turn, so the pins carry the OR of the two.
+    ads7038_link adc (.clk(clk), .rst(rst), .hold(link_hold), .sample(sample_late), .filt(aux[1:0]), .sclk(link_sclk), .cs_n(adc_cs_n), .mosi(link_mosi),
         .miso_a(adc_miso_a), .miso_b(adc_miso_b), .da(d0), .db(d1), .dc(d2), .vbus(vbus), .done(adc_done), .ready(adc_ready));
+    drv8353_cfg drv (.clk(clk), .rst(rst), .go(drv_go), .miso(adc_miso_a), .sclk(drv_sclk), .cs_n(cs_drv_n), .mosi(drv_mosi),
+        .busy(drv_busy), .ok(drv_ok), .fail(drv_fail), .rd_data(), .rd_addr(), .rd_valid());
+    assign adc_sclk = link_sclk | drv_sclk;
+    assign adc_mosi = link_mosi | drv_mosi;
@@ the safety block, line 305
-        .tick(adc_done), .heartbeat(heartbeat), .fast(fast), .logic_present(1'b1), .run_req(run_req && nf2 && !t2 && !tripped && adc_ready && mul_ok),
+        // (adc_ready || drv_go): the link is not "ready" while it is held for the driver, and was ready 24 times before
+        .tick(adc_done), .heartbeat(heartbeat), .fast(fast), .logic_present(1'b1), .run_req(run_req && nf2 && !t2 && !tripped && !drv_bad && (adc_ready || drv_go) && mul_ok),
@@ the status word, line 324
-    assign status = {5'd0, !mul_ok, awake, adc_ready, tripped, fault_sense, nf2, fault_link, fault_over, run, state};
+    // bit 11 (2026-12-1x): the gate driver's registers did not read back as written, or it reported a fault (drv8353_cfg.v)
+    assign status = {4'd0, drv_bad, !mul_ok, awake, adc_ready, tripped, fault_sense, nf2, fault_link, fault_over, run, state};
```

If 3.2 is not taken, use `.rst(rst || link_hold)` and no `.hold`.

Notes, checked against the code:

- **Why `awake` cannot rise early.** `drv_ok = !active && !fail`
  (`drv8353_cfg.v:87`), and `active` is set while `go` is low (`:92`). Holding
  the link clears `ready` (`ads7038_link.v:66`). It comes back only after the
  five set-up writes and one frame, at least 666 clocks after the hold ends.
  So `drv_ok && adc_ready` cannot be true before the sequence has finished
  and the converters are set up again.
- **No early start from the safety block.** It acts only on `tick` = `adc_done`
  (`safety.v:79`), and there are no `adc_done`s during the hold. So
  `drv_bad` or `tripped` set during the hold take effect at the first tick
  after it. Until then `awake` is 0 and `pwm3`'s `run && awake` keeps the
  bridge off.
- **The over-current test is not fooled by the hold.** Its `ov` flip-flop
  (`safety.v:64`) sees whatever `ia` is during the hold, but `hits` counts only
  on a tick. By then frame 1 has refreshed `da`/`db`, about 2 µs earlier.
- `channel_core.v` already has a `reg go` (line 308), which is why the new
  signal is called `drv_go`.

### 3.2 `fpga/dual/rtl/ads7038_link.v` (optional, recommended)

Today a reset clears `da, db, dc, vbus` (line 66). With the plain
`rst || link_hold`, register 28 (bus voltage) reads **0** for about 0.2 ms at
every start. The same goes for any future use of `vbus` inside the FPGA:
lesson 21's proposal G (bus feed-forward), an over-voltage use, or the
speed-bound item. This change keeps the readings while held:

```diff
@@ ports, line 34
     input  wire        clk, rst,
+    input  wire        hold,                // the gate driver has the shared wires: start again as after reset, keep the readings
@@ line 64-66
-        if (rst) begin
+        if (rst || hold) begin
             state <= S_GAP; init <= 0; phase <= 2'd2; filt_set <= 0; rewrite <= 1'b0; bits <= 0; div <= 0; out <= 0;
-            sclk <= 1'b0; cs_n <= 1'b1; mosi <= 1'b0; da <= 0; db <= 0; dc <= 0; vbus <= 0; ready <= 1'b0; sha <= 0; shb <= 0;
+            sclk <= 1'b0; cs_n <= 1'b1; mosi <= 1'b0; ready <= 1'b0; sha <= 0; shb <= 0;
+            if (rst) begin da <= 0; db <= 0; dc <= 0; vbus <= 0; end
```

Costs: 1 to 2 places. `test_quad_enc_adc.py` uses this module directly, and
Verilator holds an undriven input at 0, so it should need nothing. **Check
that.** If the audit-finding-24 fix (a `skip` flag) lands, `skip` must be
cleared under `rst || hold` too.

### 3.3 `fpga/dual/rtl/dual_top.v`

```diff
@@ header, lines 7-8
-// NOT HERE YET: the gate driver's own serial settings (its reset values are used; chip select is held high), the
-// phase voltage and temperature readings, (clk is taken as 36 MHz: tang25k_top.v makes it from the module's 50 MHz).
+// The gate driver's registers are written and read back by each channel after every rise of its enable
+// (channel_core.v, drv8353_cfg.v, ../DRV8353.md); cs_drv_n is its chip select, on the converters' clock and data wires.
+// NOT HERE YET: the phase voltage and temperature readings. (clk is taken as 36 MHz: tang25k_top.v makes it from
+// the module's 50 MHz.)
@@ line 31
-    assign cs_drv_n = 2'b11;
@@ line 97
-            .clk(clk), .rst(rst), .inh(inh[3 * n +: 3]), .inl(inl[3 * n +: 3]), .fpga_en(fpga_en[n]), .nfault(nfault[n]),
+            .clk(clk), .rst(rst), .inh(inh[3 * n +: 3]), .inl(inl[3 * n +: 3]), .fpga_en(fpga_en[n]), .cs_drv_n(cs_drv_n[n]), .nfault(nfault[n]),
```

Keep the phrase "clk is taken as 36 MHz" word for word.
`sim/06_heat_path/dual.py` and `sim/23_thermal_dual/run.py` parse it with
`r"clk is taken as (\d+) MHz"`. Pins need nothing: `cs_drv_n` is already a port
with balls H2/G10 (`circuit.py` lines 965 and 984). A 2.2 kΩ pull-up holds
CS_DRV high while the FPGA loads (`circuit.py` lines 222-223).

### 3.4 The simulation's driver model

**(a) One model, two users.** Move `struct Drv8353` and its constants
(`fpga/dual/tests/drv8353_cfg_harness.cpp` lines 35-135: the time constants,
`struct Frame` and `struct Drv8353`) into a new header,
`fpga/dual/tests/drv8353_model.h`. The harness then has
`#include "drv8353_model.h"`. The model was written from the datasheet, not
from the module. It checks every minimum of the p18 timing table and
tREADY; tD_SDO is used as the driver's delay, and tDIS_nSCS is not modelled
(harness lines 9-25). Sharing it
means the closed-loop board checks the same rules.

**(b) `sim/14_closed_loop/netlist.py` line 181.** Hand the driver its four port nets:

```diff
-            out.append(f'b.drv({q(ref)}, {sig(pins["ENABLE"])}, {q(pins["nFAULT"])}, {{{ins}}}, {{{gates}}});')
+            out.append(f'b.drv({q(ref)}, {sig(pins["ENABLE"])}, {q(pins["nFAULT"])}, {sig(pins["nSCS"])}, {sig(pins["SCLK"])}, '
+                       f'{sig(pins["SDI"])}, {q(pins["SDO"])}, {{{ins}}}, {{{gates}}});')
```

Also add the expected words as constants. Import `WANT` from
`fpga/dual/tests/test_drv8353_cfg.py`, which builds them from the datasheet's
field tables, so they do not come from the RTL under test. It does **not** guard
its run today: lines 180-187 build and run everything at import, then call
`sys.exit`. So either add `if __name__ == "__main__":` around them, or move the
field tables and `WANT` (lines 30-46) into a small shared module that both
import. Emit the words as `DRV_WANT_2 .. DRV_WANT_6`.

Correct the `drv_dead` comment at line 48: "ASSUMED: its reset setting was not
read". It has now been read: DEAD_TIME resets to 01b = 100 ns, and the
proposed word sets 11b = 400 ns (p62 table 17).

**(c) `sim/14_closed_loop/sim.cpp`.** This diff is against HEAD. Rebase it onto
lessons 21 and 22: their `low_for`/`drv_sleep` and their `int` gate indices
stay as they are.

```diff
@@ top of file
+#include "../../fpga/dual/tests/drv8353_model.h"   // the driver's serial port: the same model test_drv8353_cfg.py uses
@@ struct Drv, line 230
-    struct Drv { Sig en; int nfault; std::array<Sig, 6> in; std::array<std::string, 6> g; double awake; std::deque<std::array<char, 6>> line; std::array<int, 6> off_for; };
+    // The serial port (2026-12-1x): registers, their reset on ENABLE low (p53), the open-drain SDO, and the p18 timing
+    // rows. "unset" counts clocks in which any gate is on while registers 2 to 6 are not the five words: the audit's
+    // "fails if any INH/INL rises before the write and read-back" (finding 10, item 5), made a count.
+    struct Drv { Sig en; int nfault; Sig cs, sclk, sdi; int sdo; std::array<Sig, 6> in; std::array<std::string, 6> g; double awake;
+                 std::deque<std::array<char, 6>> line; std::array<int, 6> off_for; Drv8353 port; long unset = 0, both = 0; bool en_now = false; };
@@ drv(), line 232
-    void drv(const std::string&, Sig en, const std::string& nfault, std::array<Sig, 6> in, std::array<std::string, 6> g) {
-        drvs.push_back({en, dnet(nfault), in, g, 0, ...});
+    void drv(const std::string&, Sig en, const std::string& nfault, Sig cs, Sig sclk, Sig sdi, const std::string& sdo,
+             std::array<Sig, 6> in, std::array<std::string, 6> g) {
+        Drv v{}; v.en = en; v.nfault = dnet(nfault); v.cs = cs; v.sclk = sclk; v.sdi = sdi; v.sdo = dnet(sdo); v.in = in; v.g = g;
+        v.line = std::deque<std::array<char, 6>>((size_t)std::lround(DRV_TPD / H), std::array<char, 6>{}); v.off_for.fill(1000);
+        drvs.push_back(v);
     }
+    bool configured(const Drv& v) const {
+        return v.port.reg[2] == DRV_WANT_2 && v.port.reg[3] == DRV_WANT_3 && v.port.reg[4] == DRV_WANT_4
+            && v.port.reg[5] == DRV_WANT_5 && v.port.reg[6] == DRV_WANT_6;
+    }
@@ drivers(): keep en for the port; count gates on while unset
             bool en = read(v.en);                      // (lesson 21: pin || low_for <= drv_sleep)
+            v.en_now = en;
             ...
             for (int k = 0; k < 6; k++) v.off_for[k] = gate[v.g[k]] ? 0 : v.off_for[k] + 1;
+            bool any = false; for (int k = 0; k < 6; k++) any |= gate[v.g[k]] != 0;
+            if (any && !configured(v)) v.unset++;
@@ new, called right after converters() so a pull-low wins over the pull-up and a converter's drive is seen
+    void driver_ports(long n) {
+        long long t = (long long)n * TCK;                                  // TCK from the model header: 27,778 ps
+        for (auto& v : drvs) {
+            bool cs = read(v.cs);
+            v.port.step(t, v.en_now, cs, read(v.sclk), read(v.sdi));
+            if (!v.port.sdo(t)) d[v.sdo] = 0;                               // open-drain: it can only pull the wire low
+        }
+        for (size_t k = 0; k < drvs.size() && k < adcs.size() / 2; k++)    // channel k: converter 2k shares the driver's wires
+            if (!read(drvs[k].cs) && !read(adcs[2 * k].cs)) drvs[k].both++;
+    }
@@ main loop, after b.converters();
+        b.driver_ports(n);
@@ summary
+    for (size_t k = 0; k < b.drvs.size(); k++) {
+        const auto& v = b.drvs[k]; long taken = 0; for (auto& f : v.port.frames) taken += f.taken;
+        fprintf(sum, "drv %zu unset %ld both %ld words %zu taken %ld broken %zu regs %03x %03x %03x %03x %03x\n", k + 1, v.unset, v.both,
+                v.port.frames.size(), taken, v.port.broken.size(), v.port.reg[2], v.port.reg[3], v.port.reg[4], v.port.reg[5], v.port.reg[6]);
+    }
```

The `-` lines above are abridged. Today's `drv()` is lines 232-235 and has a
second line, `drvs.back().off_for.fill(1000);` (line 234). It goes too: the
new body does the same fill.

Points to settle when writing it:

- **Converter-to-driver pairing.** It must come from the netlist (which ADS7038
  shares the driver's SDO net), not from list order. The `2 * k` above is a
  placeholder.
- **Step order.** Today's step 1 sets MISO to 1 ("pulled up"). Then
  `converters()` drives it while its CS is low. `driver_ports()` then pulls it
  low. `both` catches the case where the two are selected together.
- **The rise time.** The model's `T_RISE` (0.93 × 4.7 kΩ × 50 pF = 219 ns) is
  an allowance with no reference. The sim then reads MISO one clock later
  than the board net shows, the same way the unit test does.
- **Optional, as a separate step.** Take `DRV_DEAD` from the DEAD_TIME field of
  `port.reg[5]` (100 ns at reset, 400 ns written). That moves lesson 14-16
  waveforms, so keep it out of the first commit. Then any change can be
  put down to one cause.

### 3.5 File lists that elaborate `channel_core.v` (each needs `drv8353_cfg.v`)

| File | Line | Note |
|---|---|---|
| `fpga/dual/fit.py` | 46 | `FILES` |
| `fpga/dual/build.py` | 57 | `FILES` |
| `sim/14_closed_loop/rig.py` | 24 | `RTL` (also in lessons 21 and 22's copies) |
| `fpga/dual/test_cst.py` | 51 | `OTHERS` |
| `fpga/dual/test_mul_dsp.py` | 34 | `RTL` |
| `fpga/dual/tests/test_tang25k_top.py` | 77 | `RTL` |
| `fpga/dual/tests/test_channel_core_props.py` | 112 | `DUAL`. Its harness also needs a driver on `adc_miso_a`: include `drv8353_model.h` (see section 4, test 2) |

**Makefile: no change needed.** Line 5 already runs every
`fpga/dual/tests/test_*.py`, so `test_drv8353_cfg.py` is in `make check`
today. DRV8353.md section 6 ("the line to add") is out of date on this.

### 3.6 Lesson tripwires (must change in the same commit)

| File | Line | What happens when `cs_drv_n = 2'b11` goes | Change |
|---|---|---|---|
| `sim/02_gate_drive/dual.py` | 163, 323-327 | `ok = False`: **FAIL**, "THIS LESSON'S OPERATING POINT NEEDS ANOTHER LOOK" | Parse W3/W4 from `drv8353_cfg.v` and run the tables at 300 mA / 300 mA. The lesson's spike table already has those rows |
| `sim/08_dead_time_and_overcurrent/dual.py` | 127-129, 228-231 | `report(False, ...)`: **FAIL**, "put them in AS_BUILT" | AS_BUILT ← the five words; the rule "the FPGA writes the registers" turns PASS. The README results table (DUAL.md line 73) moves |
| `sim/06_heat_path/dual.py` | 147-155 | `report(False, ...)`, "Taken as 0.3 A" | Read IDRIVE from W3/W4 |
| `sim/23_thermal_dual/run.py` | 181 | **Detection bug.** It looks for `drv8353_cfg` in comment-stripped `dual_top.v`. With these hunks the instance is in `channel_core.v`, so it keeps reporting "reset values" with no failure | Search `channel_core.v` too (or instead) |
| `sim/03_switchable_filter/dual.py` | 94-96, 387-388 | Nothing: it does not read `dual_top.v`. `VDS_DEFAULT = (0.6, 1.0)` is a fixed constant, and the comment "the power-up value is what runs" and the note at line 388 simply go stale. It keeps passing | Use the written VDS_LVL, 0.6 V (W5), or note that it is now set |
| `sim/20_module_socket/run.py` | 34 | docstring only | text |

### 3.7 Host side, bring-up, and text

- `host/motorctl/registers.py` lines 155-219: decode bit 11 as
  `driver_config_bad` (today it is `unused = raw >> 11`). Update
  `encode_status`, and `host/tests/test_registers.py` line 151-153.
- `host/motorctl/simboard.py:121`: wake time 1.2 ms becomes about 1.375 ms.
  `host/tests/test_controller.py:133` allows 1.2 to 3 ms, so it still passes.
- `board/dual/bringup_check.py:701` (row 5.1, "PWM starts 1.2 ms later"):
  becomes 1.2 ms + 0.156 ms + about 0.019 ms. Add a bring-up row: watch CS_DRV
  for 11 words after each enable, and read status bit 11.
- `board/dual/BRINGUP.md` lines 56, 74 and 456: the 30 A ceiling "until the
  FPGA writes the registers" can be lifted only after the bring-up row above is
  seen on the real board.
- Text now out of date:
  - `board/decisions.md` 36 d (line 919) and 35 i (line 881: "keeps its registers", which is not true after a latched trip; the audit's verifier notes 35 i is about the old one-channel board, so it is a text error there). These need a new decision, for the owner;
  - `fpga/dual/README.md` line 221;
  - DRV8353.md's `circuit.py` line references, which have drifted: 172 → 177 (nSCS), 187 → 195, 215 → 222, 330 → 366, 339 → 375 (watchdog); and its `README.md` line 127 → 221.

---

## 4. The tests that prove it, with known answers

**1. Module (exists, unchanged).** `fpga/dual/tests/test_drv8353_cfg.py`.
Known answers:

- words 0x400 0x343 0x243 0x329 0x2A3, built from the p59-p63 field tables;
- 11 frames of 16 clocks in order W2 R2 … W6 R6 R0;
- `clocks_to_ok` = (512 − 16) + 10 × 512 + 16 = **5,632** (within 2), which is 156.4 µs;
- no p18 timing row broken;
- all 55 single-bit read-back errors refused;
- 4 planted mutants caught.

After the move to `drv8353_model.h` it must print the same.

**2. Channel block.** `test_channel_core_props.py`, its harness extended with
the shared driver model on `adc_miso_a` / `cs_drv_n`. New rules:

- R-D1: clocks with any of `inh`/`inl` high while the model's registers ≠
  WANT = **0**, across every scenario, including the existing trip and restart
  scripts;
- R-D2: clocks with `adc_cs_n` and `cs_drv_n` both low = **0**;
- R-D3: `awake` rises (fpga_en rise) + 24 periods + 5,632 + 666 clocks
  ≈ **1.375 ms** after `fpga_en`, ±1 period (hand: 1.2 + 0.1564 + 0.0185 ms);
- R-D4: with MISO stuck at 1 or 0, `awake` never rises, status bit 11 is set,
  the state reaches OFF, and clear-faults in OFF clears it.

Planted faults, each of which must fail a named rule:

- (a) `else if (drv_ok && adc_ready)` changed to `else if (adc_ready)`: R-D1;
- (b) `.hold(link_hold)` changed to `.hold(1'b0)`: R-D2;
- (c) `!drv_bad &&` removed from `run_req`: R-D4.

**3. Closed loop, lesson 14** (`sim/14_closed_loop/run.py`, run A). New checks on
the summary's `drv` lines:

- `unset` = **0** and `both` = **0** for both channels;
- `broken` = 0;
- `regs` = WANT;
- `taken` = `words` = **11 × the number of starts** (11 for run A).

Also, from the events:

- the first gate edge comes ≈ **1.375 ms** after the M1_EN rise, ±1 PWM period;
- the longest gap between watchdog kicks during the start is about
  **0.20 to 0.25 ms**, and WDT_OK never falls.

By hand for the kick gap: the hold starts 3.9 µs after a sample instant
(two 71-clock frames). It lasts 156.4 + 18.5 µs, so 178.9 µs since that
sample, which is 3.58 periods. The next sample is 4 periods (200 µs) on, and
the channel's `foc_done` resumes there. The alternating kick can add up to
half a period. The watchdog is 1.0 to 1.1 ms (`circuit.py` line 375). That
is about 4 times the gap.

**Planted fault for this check:** run once with `assign cs_drv_n = 2'b11` and no
instance. It must give `unset` > 0, which is today's state.

**4. Lesson 21, part 3** (stop line and watchdog restart by themselves, the
"yes: FAIL" row). With the SPI model in place and **before** the sys_ok fix,
`unset` must be **> 0**: SYS_OK came back while `run` was high, the driver
woke with reset registers, and `drv_ok` was stale. That is DRV8353.md section
7's hole, reproduced. Following the owner's rule that a failure becomes a
small, reproducible case, keep this as a known-fail case that turns to 0 when
the sys_ok item lands.

**Not covered by any of these:**

- the real part, and the FPGA's pin delays;
- the true capacitance on MISO. The module reads 389 ns after the edge, which is good for up to 82 pF; the sum of what is really on the wire is unverified;
- whether the ADS7038 really ignores SCLK while CS is high;
- what a DRV8353 does with a word that breaks a timing row;
- tSLEEP's 1 ms window (lesson 21's `drv_sleep` is the only stand-in).

---

## 5. LUT and timing impact

Figures from `fpga/dual/fit.py`'s docstring and `fpga/dual/README.md`
"How full it can get", 2026-12-10:

| | places (LUT4 + ALU, fit.py's count) |
|---|---|
| design today, with the module's top | 17,436 (placed and routed) |
| fit.py's line | 18,000 (a design decision between pass and fail) |
| seen not to place | 18,759 |
| `drv8353_cfg`, per channel (DRV8353.md section 1, by yosys `synth_gowin -family gw5a`, fit.py's method) | 53 (44 LUT + 9 ALU), 31 flip-flops |
| joins per channel (estimate, by hand): drv_go/drv_bad/link_hold, wake-block rewrite, two ORs, run_req term, link hold | about 8-12 |
| **total, two channels** | **about 126** (2 × (53 + 10)) |
| after | **about 17,562** with the top; fit.py's own count (without the top, about 75 fewer) about 17,487 |

- `fit.py`'s 18,000 line applies to its own count, without the top: about
  17,361 today, so about 639 places are left and this uses about 20 % of them
  (about 23 % of the 564 left if the top's 17,436 is compared instead). It is
  about 10 % of the 1,323 to the size seen to fail (both counts with the top).
- Flip-flops: 2 × (31 + 3 new: `drv_go`, `drv_bad`, `link_hold`) = about 68.
  They go from 6,903 (nextpnr's count) to about 6,971 of 23,040: not a concern.
- No multiplier blocks are added; `fit.py`'s "5 multipliers" check is unchanged.
- **Sharing one sequencer between both channels** (the audit's finding 9
  item 3, as was done for `identify.v`) would save about 40 places. It would
  cost a 2:1 MISO mux, a demux of SCLK/MOSI/CS, and an arbiter. A second
  channel starting during the first one's sequence would also wait up to
  156 µs. Not recommended unless the fit fails. Keep it as the fallback.

**Timing.** The critical path is 15.2 ns of the 27.8 ns clock: 44 cells,
`ch[1].regs.i_max` → `iq_paced` (`build/report.txt`; 65.7 MHz possible, seed 1).
The new paths:

- `drv8353_cfg`: `c` → `n` → word bit `w[n]` (a function of `a` and `n`, 7
  inputs, about 2-3 LUT levels) → `tx`/`fail` compare (1-2 more). About 4-5
  levels, roughly 5-6 ns;
- the 9-bit counter: one 9-cell carry chain;
- `awake <= drv_ok && adc_ready`: 1-2 levels;
- the link hold: registered (`link_hold`), so its reset net of about 120
  flip-flops starts at a flip-flop. Only routing delay, a few ns, is added.

None comes near 15.2 ns. **Estimate only:** yosys and nextpnr were not run.
A design this full may place differently. `build.py`'s +10 % margin check is
what decides.

---

## 6. Risks and interactions with the other wiring items

1. **SYS_OK (integration list item 2; lesson 21 B; audit 0 and 7; FMEA H23).**
   - This change alone leaves `drv_ok` stale if SYS_OK falls and returns while
     `run` is high.
   - Dropping `run_req` does not fix it. The safety block goes to RAMP with
     `run` still 1, so `drv_go` and `awake` stay 1. With `fast` set (audit
     finding 3), RAMP may never end.
   - The sys_ok item must, on a synchronised `sys_ok` low, clear `awake`,
     `drv_go` and `waking` in the same block as `!run`. It should also latch,
     like `tripped`.
   - It should add `sys_ok` to `run_req`, so the 24-period count starts from the
     real ENABLE. Today the count starts from FPGA_EN. A start made while the
     stop line is held would put the words before tREADY. That gives `fail` and
     `drv_bad`: safe, but it needs a clear-faults.
   - Make_cst needs a pull-down on that pin (H23).
   - Lesson 21 part 3 is the test for both items together.
2. **Lessons 21 and 22 `sim.cpp`.** All three edit `struct Drv`, `drv()` and
   `drivers()`. Merge 21 and 22 first. Then the driver's register reset should
   use the same delayed `en` as lesson 21's `drv_sleep`. Lesson 21's
   `miso_a` stuck event now also hits the driver's read-back: a restart under
   that fault must end in `drv_bad`. That is a new known answer for lesson 21.
3. **Lesson 21 D (`.fast(fast && !t2 && nf2)`)** edits the same line (305) as
   this change's `run_req`. Merge it by hand. **Lesson 21 C** (`moved`, the
   zeroing block lines 283-284) is next to this change's hunk. The wake window
   grows by 0.175 ms, which only helps it see movement. The props test's
   PROPOSED `pwm3` line (297) is also next to it.
4. **The link's re-setup on every start.** The five ADS7038 register writes now
   happen in on-the-fly mode at each start. Before, they happened once at
   power-up, with only the filter rewrite later. That a write in on-the-fly mode
   leaves the selected input alone is unverified (`ads7038_link.v:31-32`).
   **Lesson 22's CAL bit:** if it is added to the set-up list, every start
   recalibrates. The ADS7038 says the host "can poll the CAL bit"
   (SBAS979C 7.3.4) and gives no time in what was read here. Set it at
   power-up only (`init` from `rst`, not from `hold`), or poll it.
5. **Audit finding 24** (filter-change `skip` flag): its new register must be
   cleared by the hold as well as the reset.
6. **Over-temperature item** (reads AIN4 on converter 1 and AIN3 on converter 2):
   it changes the link's frames and probably PIN_CFG. The hold/re-setup path
   must re-send the new set-up. It does not touch the driver window.
7. **`vbus` reads 0 during the hold** unless 3.2 is taken. That matters for the
   speed-bound item, held-current fold-back, or lesson 21 G, if any of them
   uses `vbus` in the FPGA.
8. **Status bits.** Bit 11 goes to `drv_bad`. The sys_ok latch, the sensor
   check (lesson 21 E) and over-temperature will want bits too. Allocate them
   in one place (`can_regs2.v` header and `host/motorctl/registers.py`). A
   spare CAN register for register 0's 11 bits (`rd_data` when `rd_addr == 0`)
   costs about 11 flip-flops and 11 LUTs a channel. It is useful at bring-up.
9. **FMEA H13** (TRIP answered with a ramp): `drv_bad` also goes through RAMP.
   It is harmless here because `awake` = 0 keeps PWM off, but ENABLE stays
   high while the ramp runs: about max(|id_ref|, |iq_ref|) / 60 PWM periods
   (RAMP_STEP = 60 per period; `iq_paced` is 0 while not awake, so in
   practice |id_ref| / 60), never more than RAMP_MAX = 2000 periods (100 ms)
   unless `fast` holds RAMP open (`safety.v` lines 92-98).
10. **Owner decisions first:** VDS_LVL 0.6 V and CBC = 0 (DRV8353.md
    section 7). The register 32 cap is the integration list's item 9. If the
    owner moves i_max past 80 A, the VDS_LVL table changes.
11. **The start time moves** by +0.175 ms in lessons 14 to 16, 21 and 22, and
    3 converter readings are missed at each start. Lesson 14 is safe: run at
    4 ms, awake at about 5.4 ms, zeros done about 7.4 ms, torque at 10 ms.
    Any figure in lessons 15, 16, 21 or 22 that is timed from "run" must be
    re-checked: lesson 21's "60 A back 4.1 ms after run (hand 4.2 ms, 20 %)" is
    one.
12. **Tests that run the whole top with no driver model on MISO**
    (`tests/tang25k_top_harness.cpp`: line 108, a simple converter stand-in,
    and line 133, random bits) will now see refusals
    (`drv_bad`). Line 409 ("fpga_en … in RUN") may need the driver model, or a
    tolerance for RAMP after a refusal. Re-run and read before calling it a
    pass.
13. **The machine.** `fit.py` takes seconds. `build.py` takes about 5 minutes
    per seed, and the closed-loop lessons are long. Given today's crash,
    schedule them one at a time.

---

## Reviewed (2026-12-10, read-only, against the sources)

Checked: every datasheet citation (SLVSDY6A p12, p18, p50-55, p57, p59-63;
SBAS979C p7, p22, 7.3.4), every code line cited in `drv8353_cfg.v`,
`channel_core.v`, `dual_top.v`, `ads7038_link.v`, `safety.v`, `sim.cpp`,
`netlist.py`, the test and harness, the file lists, the lesson tripwires,
`circuit.py`, the audit, the lesson 21/22 branches and the hand sums (5,632
clocks = 156.4 µs; 666 clocks = 18.5 µs; 142 clocks = 3.9 µs; 82 pF; 1.375 ms;
126 places). Corrected:

1. **tDIS_nSCS is 10 ns typical, not "at most".** The figure sits in the NOM
   column of p18, and no maximum is given. The table row and the handover
   paragraph now say so.
2. **Lesson 03 does not detect the change.** It reads nothing from the RTL. So
   three lessons fail on purpose (02, 06, 08), lesson 23 should change its
   report but has the bug, and lesson 03 goes stale while still passing
   (takeaway and table 3.6).
3. **Room under fit.py's line.** The 18,000 line applies to `fit.py`'s count,
   which leaves out the top. That leaves about 639 places, so the change uses
   about 20 %, not 23 %. The study had compared the line with the count that
   includes the top.
4. **Flip-flops: about 68, not 66** (2 × (31 + 3)).
5. **Verilog size:** about 35 lines, not about 60 (counted from the hunks).
6. **Line numbers:** `fit.py` FILES is line 46, not 45. The model to move is
   harness lines 35-135, not 36-133. DRV8353.md has more drifted
   `circuit.py` references than listed (172 → 177, 339 → 375), and a stale
   README line 127.
7. **The model's coverage:** it checks the p18 minimums and tREADY. It does
   not check "every row": tD_SDO is used as a delay, and tDIS_nSCS is not
   modelled.
8. **Wording:** the 120 V spike is above a 50 V bus (the verifier's sum).
   The RAMP length in risk 9 was garbled. Line 108 of the top-level harness is
   a converter stand-in, not random. Decision 35 i concerns the old board.
   A note was added that the `sim.cpp` diff's removed lines are abridged
   (line 234 goes too).

Not changed, but worth knowing: in the proposed hunk, `awake` rises when
`adc_ready` does. That is at the end of the link's re-setup, partway through a
PWM period, not on an `adc_done` as today. The 1.375 ms figures already assume
this. Whether `pwm3` minds starting mid-period was not checked.
