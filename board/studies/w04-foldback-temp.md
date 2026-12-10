# w04-foldback-temp: wiring plan for the held-current fold-back and the over-temperature guard

Written 2026-12-10, read-only. Nothing was built, simulated or synthesised. The only things run were
`pdftotext` on two datasheets already in `docs/datasheets/` and a few lines of Python arithmetic. Every
LUT figure below is an **estimate**. It stays unverified until `fpga/dual/fit.py` and `fpga/dual/build.py`
have run on the changed design.

## 1. What to take away

- **Two FPGA_MUST items are closed by one change.** `board/dual/circuit.py` lines 1291 and 1294 ask the FPGA
  to (a) hold both motors to about 35 A for the bulk capacitors and (b) read and act on the two
  thermistors. Nothing in `fpga/dual/rtl` does either today.
- **The thermistors can be read without touching the current loop.** A third converter frame is added after
  the loop's readings, once every 32 PWM periods. The loop's readings come at the same clock as before.
- **The capacitors' limit is a shared "budget".** The sum of the two winding currents fills it when the sum
  is above 66 A and empties it when the sum is below. When the budget is full, both channels fold to 30 A.
- **It probably does not fit as it stands.** The estimate is about 810 to 1,200 places, against about 640
  left under `fit.py`'s pass line (and at most about 1,320 before nextpnr was seen to fail). Room has to be
  made first. Section 7 lists where it could come from.
- **Owner decisions are needed** for the fold level, the budget length and the temperature line (section 10).

## 2. Terms used here

- **Place**: one LUT4 (a four-input logic cell) or one ALU (one bit of an adder or a comparator). `fit.py`
  counts LUT4 + ALU and calls the total "places".
- **Q15 of 165 A**: how the FPGA writes a current. 32768 is 165 A, so 1 A is 198.6 counts
  (`sim/14_closed_loop/rig.py` line 21, `FS_I`).
- **Winding current's size**: the current in the motor's windings, sqrt(id² + iq²). `id` is the current along
  the magnets, `iq` the current across them that makes torque. `foc_core2.v` line 130 uses alpha = ia, so this
  size equals the phase current's peak. The capacitor lesson uses peak values too (`sim/09_bus_capacitors/DUAL.md`
  line 47).
- **Converter code**: the 12-bit number (0 to 4095) an ADS7038 converter gives.
- **Thermistor (NTC)**: a resistor whose value falls as it warms. Here it sits between the converter input
  and ground, with 10 kΩ up to 3.3 V. So **a low code means hot**, full scale (4095) means the thermistor is
  open or its cable is out, and 0 means a short.
- **Fold-back**: the FPGA lowers the winding current limit for a while, then lets it back up.
- **Register 32 (`i_max`)**: the host's winding current limit, 70 A after reset (`can_regs2.v` line 88).

## 3. What the change must do, and why

| # | Must do | Why (finding) |
|---|---|---|
| 1 | Hold the **sum** of both motors' winding currents so the bulk capacitors stay within their ripple rating, except for bursts | `circuit.py` 1291 (FPGA_MUST `held_current_bulk_caps_A`, 35 A); `sim/09_bus_capacitors/DUAL.md` (the two bridges' ripple adds in full: 2.47 A per can at 30 A in both, against 2.98 A); audit 2026-12-10 finding 14 ("A lower reset value for register 32 alone is not enough, because the register is writable"); decision 41 k (`board/decisions.md` 1341) |
| 2 | Allow row O: "30 A all day, 60 A peak for a few seconds" | `board/features.md` line 418 (decided 2026-11-25) |
| 3 | Read converter 1 input 4 (`M<n>_TEMP_FET`, the thermistor beside the MOSFETs) and lower the current as it warms | `circuit.py` 1294 (FPGA_MUST `temperature`); `board/reviews/lessons-dual-2026-12-10.md` fpga-5 (lower register 32 "in a straight line from a set temperature down to zero at a second one"); audit finding 27, fix 1 |
| 4 | Read converter 2 input 3 (`M<n>_TEMP_MOTOR`, the motor's own thermistor, from encoder plug pin 9), trip on a set level, and treat full scale as cable out | `circuit.py` 1294 ("full scale = cable out"); audit finding 27 fix 1 ("a trip-level register and a latched fault bit ... treat a reading at either rail ... as a fault") |
| 5 | Show both readings to the host over CAN | audit finding 27 fix 1 ("expose the readings over CAN") |
| 6 | Treat an open MOSFET thermistor as a fault | FMEA row "TH ... open (crack): MOSFET protection defeated unless a rail check" (`fmea-2026-12-10.md` line 2385); row "ADS7038 AIN3 / AIN4 not sampled ... certain today" (line 2389) |

Both items are on the integration list
(`/tmp/claude-1000/s/375823816851/scratchpad/integration_todo.md`, lines 5 and 6).

The scratch studies d04 (held current) and d09 (thermal) in the same scratchpad give the background. This
plan follows d04's option B and d09's suggested FPGA rule. Where it departs from them, it says so (section 4.3).

## 4. The design, and the numbers behind it

### 4.1 Reading the thermistors: a third frame, every 32 periods

The link (`fpga/dual/rtl/ads7038_link.v`) runs two 12-bit frames each PWM period. Frame 1 gives A and B and
asks for input 1. Frame 2 gives C and the bus and asks for input 0. Then chip select stays low until the next
sample. Both converters always get the same input number, because they share one data-in wire (header lines 5 to 11).

**What the datasheet says.** In on-the-fly mode the first five bits after chip select falls are a 1 and a
4-bit input number. The converter samples that input when chip select rises, "without waiting for the CS
rising edge" to select it (SBAS979C p26, section 7.4.3 and figure 7-15, read again for this study).

**The change.** On one period in every `SLOW_EVERY` = 32, frame 2 asks for input 3 or 4 (they take turns)
instead of input 0. Chip select rises at the end of frame 2, which samples that input. A third frame then
brings both converters' results back and asks for input 0. Chip select stays low, so the link ends the period
in the same state as today.

- **The pairs this gives.** Input 3: converter 1 reads `SENS_C` (the phase C voltage) and converter 2 reads
  `TEMP_MOTOR`. Input 4: converter 1 reads `TEMP_FET` and converter 2 reads GND (`circuit.py` lines 293 to 297).
  Both halves are output, so later items can use them (see section 8) at no extra cost.
- **Cost in time:** one frame plus the gap, 12 × 4 + 22 = 70 clocks (1.94 µs), on 1 period in 32. It comes after
  `done`, and the loop's sum starts at `done` (`channel_core.v` line 309). **The loop's timing does not change.**
- **How often each value is new:** every 64 periods (3.2 ms). The thermistor's own cooling time constant on a
  board is "approx. 4 s" (TDK B57330V2103F260 sheet, `tdk_ntc_smd_0603_standard.pdf` p2), so 3.2 ms is ample.
- **Settling.** Converter 1's AIN4 has no filter capacitor (FMEA line 2388). The ADS7038 asks for at least
  300 ns of acquisition time (SBAS979C p6, tACQ). The input is selected at bit 5 of frame 2 and sampled at its
  end: 7 bits × 4 clocks × 27.8 ns = 0.78 µs, more than double. This is my sum from the link's constants. The
  converter's own settling was not modelled.

### 4.2 The MOSFET thermistor: a straight-line limit, then a stop

Converter codes from the TDK R/T 8509 table (p6), with the 10 kΩ pull-up. The converter's reference is its own
supply, which comes from the same 3.3 V rail, so the rail's value cancels (d09). My arithmetic:

| Board at | RT/R25 (p6) | R | Code |
|---|---|---|---|
| −55 °C | 44.605 | 446 kΩ | 4006 |
| −40 °C | 19.003 | 190 kΩ | 3891 |
| 25 °C | 1.0000 | 10.0 kΩ | 2048 |
| 80 °C | 0.16681 | 1.67 kΩ | 586 |
| 100 °C | 0.097381 | 974 Ω | 363 |
| 125 °C | 0.053146 | 531 Ω | 207 |
| 150 °C | 0.030925 | 309 Ω | 123 |

(The minus signs of the cold rows were lost in text extraction. The rows printed before 25 °C, with RT/R25 above 1,
are the cold side, −55 to −5 °C, as d09 also notes.) The part's operating range is "−55 ... 125 °C" (p2).

**The rule** (d09's suggestion of 80 °C to 100 °C, not derived; see decision W3):
- limit_T = 62 × (code − 363), held between **10 A** and 165 A. 62 per code gives 13,826 counts (69.6 A) at
  80 °C (code 586) and 0 at 100 °C. The exact slope for 70 A at 80 °C would be 62.3, so 62 is 0.5 % low, on the
  safe side. 62 = 64 − 2, which takes a shift and a subtraction and no multiplier.
- **The floor of 10 A** is `I_BRAKE` (`channel_core.v` line 41). Without it, a hot board above base speed could
  not brake before stopping. The stop-above-base-speed rule brakes at `I_BRAKE` (lines 211 to 221), and the
  braking current is itself clamped by the winding limit (line 233). **Review correction:** the floor does not
  guarantee a 10 A brake. The torque-current limit is what is left of `i_eff` beside the current along the magnets
  (`room_i = i_max - aid`, line 228, with `aid` = |id_cmd + id_fw|, lines 227 and 258). Above base speed `id_fw` is
  not zero by definition, so with `i_eff` at 10 A the brake is under 10 A, and zero once the field-weakening current
  reaches 10 A. A fault above base speed with a large field-weakening current therefore gives little or no braking.
  A floor of I_BRAKE plus the field-weakening current, or keeping `i_max` while `stopping`, would close this; it is
  left open here for the owner (W3).
- **At or below code 363 (100 °C), or above code 4060** (colder than −55 °C: open, or cracked), for 2 readings in a
  row: a latched fault `fet_bad`. It takes the run request away, so the safety block ramps down (or brakes first
  if field weakening is on). Clear-faults clears it only while the channel is off. If the reading is still bad,
  it latches again 2 readings later.
- A shorted thermistor (code 0) is caught by the same "≤ 363" test. No separate short threshold is needed.
- **The motor will not run until both inputs have been read once** since reset (`t_seen`). That happens about
  1.6 ms after the link is ready. In the simulations the link is ready long before the first run.

What this does not cover (from d09): the thermistor reads the board, not the MOSFET junction. The junction can be
about 20 °C above the heatsink at 60 A turning and 56 °C above it at 70 A held still (d09 gives these over the sink,
not over the board; the thermistor reads somewhere between tab and sink, not modelled). It is also slow. **It does not protect a
stalled motor at high current.** That needs a current-squared-time limit (audit 27 fix 2; FMEA-responses H33),
which is a separate item (section 8).

### 4.3 The motor thermistor: a trip only

The motor's thermistor type is unknown, because any thermistor can be plugged in (`circuit.py` 647 to 649; d09). So it
gets one host register, **register 42, the trip code**. 0 (the reset value) means "no thermistor fitted": the input is
read and shown but not acted on. If register 42 is not 0, the fault `mot_bad` latches when the code is at or below
register 42 (hot, or shorted) or above 4060 (open, or cable out), for 2 readings in a row. It works like `fet_bad`.

There is no straight-line limit for the motor. A line would need a gain register and a multiplier. The audit asks for
a trip, not a line. **This agrees with d09:** its rule 2 (a straight line) is for the board thermistor, and its rule 5
leaves the motor's limit to a setting from the motor maker, which register 42 is.

Known weakness (FMEA H33, `fmea-2026-12-10.md` lines 1658 to 1716): if pin 9 shorts to pin 8 (Z−), the reading can
be a plausible mid-scale value (FMEA: "a plausible, mid-scale, wrong motor temperature"). The trip then never acts. The fix is in the circuit (swap pins 9 and 10, FMEA H33 fix 1),
not here.

### 4.4 The bulk capacitors' fold-back: a shared budget

**Departure from d04.** d04 recommends folding to 33 A each until the budget empties. But at 33 A each the sum is
exactly 66 A, so the budget never empties while the host keeps asking for more. This plan folds to **30 A each**
(row O's "all day"), which leaves 6 A of drain.

The numbers (my arithmetic, from DUAL.md's 2.52 A per can at 30 A in both with dead time, rating 2.98 A, as d04):
- Held for as long as wanted: 2.98 / (2.52 / 30) = 35.5 A each. d04 takes **66 A summed** (33 A each) for a 7 %
  margin. One motor alone may then hold 66 A. DUAL.md's table (line 65; explained in finding 4) gives 1.32 A per own can at
  30 A, so 67.7 A alone is the limit, if the bus copper is as planned (d04: five times worse, and 66 A alone is over).
- Every PWM period: s = size₁ + size₂ (Q15, each 0 while that channel is off).
  budget += (s − 13,107) >> 6, held between 0 and B_FULL. 13,107 is 66 A.
- B_FULL = 167 × 40,000 = **6,680,000**: 60 A in both (s = 23,832; (23,832 − 13,107) >> 6 = 167 a period) lasts
  exactly 40,000 periods, **2.000 s**. A 23-bit counter.
- `fold` is set when the budget reaches B_FULL and cleared when it reaches 0. While `fold` is set, each channel's
  limit is at most 5,958 counts (30 A).
- **Why proportional to the excess, not its square.** Heat goes as current squared. A linear fill, sized at 60 A,
  is conservative (it fills faster than the square would) for every sum up to 120 A. Between 120 A and 140 A (both
  at the 70 A reset limit) it is up to 10 % under the square law. So with register 32 at its 70 A reset value the board
  gets 1.46 s at 70 A in both, where a square-law budget (fill in proportion to s² − 66², the same 2 s at 60 A both)
  would give about 1.32 s. **This is a design choice with no
  reference.** Panasonic gives no time over which a burst above the rating may be averaged (d04; ZSU p6, caution
  (5)).
- **The size estimate** for each channel is the larger of |id| and |iq| plus half the smaller. It is never under
  the true size, and at most 11.8 % over (when |id| = |iq|/2). It is exact when id = 0. It is worked out from the
  measured `id`, `iq` (`channel_core.v` outputs) and is 0 while the channel is not running. Using it is conservative,
  because DUAL.md's figures are at the worst modulation depth.

| Case | Fill per period | Time | Hand figure |
|---|---|---|---|
| 60 A both | +167 | folds at period 40,000 | 2.000 s |
| 70 A both | +229 | folds at period 29,171 | 1.459 s |
| 76 A both | +266 | 25,113 | 1.256 s |
| 33 A both, or 66 A one alone | 0 | never | |
| 35 A both | +12 | 556,667 | 27.8 s |
| 30 A both, folded | −19 | empties at period 351,579 | 17.6 s |
| 0 A both | −205 | empties at period 32,586 | 1.63 s |

The tick is channel 1's PWM valley. `pwm3.v`'s counter runs whether or not the bridge is on (`fpga/trial/rtl/pwm3.v`
lines 19 to 25), and both channels' counters start together, so it is one tick per period, always. Channel 1's
`adc_done` would **not** do: it stops while `drv8353_cfg` holds the link in reset (`fpga/dual/DRV8353.md` section 6).

### 4.5 The limit in force: one register, so the critical path does not grow

i_eff = min(i_max, limit_T, fold ? 30 A : no cap). It is **registered** once a clock and replaces `i_max` in
`channel_core.v` lines 228 and 229. The design's slowest path today is "from `dual.ch[1].regs.i_max` to
`iq_paced`: 44 logic cells, 15.2 ns of 27.8 ns" (`fpga/dual/build/report.txt`). Starting it from the new register
`i_eff` keeps the same chain. If the minimum were put in front of that path without a register, it would add two
16-bit compares and two multiplexers (my estimate: 4 to 6 ns).

Field weakening's current (`id_fw`) is not bounded by `i_max` today. Only the torque current is cut, by
`iq_lim` (lines 227 to 233). The same holds for `i_eff`: at a low limit the motor still gets the field-weakening current it
needs above base speed. That is deliberate, because removing it lets the bus be charged through the diodes
(lines 211 to 218). It also means **the winding current can be above i_eff by the field-weakening current**. This was
already true of `i_max`.

### 4.6 What the host sees

| Register | Read / write | Contents |
|---|---|---|
| 40 | read | `TEMP_FET` code (lower = hotter) |
| 41 | read | `TEMP_MOTOR` code |
| 42 | read and write | motor thermistor trip code; 0 = none fitted (reset) |
| 43 | read | the winding limit in force, `i_eff` |
| 44 | read | "heat": bit 0 `fet_bad`, 1 `mot_bad`, 2 `fold`, 3 temperature line below `i_max`, 5:4 `t_seen`, 15:10 the budget's top 6 bits (budget >> 17: 0 when empty, 50 when full, because B_FULL is 6,680,000 and 2^23 is 8,388,608) |

**Why not the main status word (register 8).** Its 5 spare bits (11 to 15) are claimed several times over already:
bit 11 by `drv8353_cfg` (DRV8353.md lines 323 to 327), and bits 11 to 13 by three separate FMEA responses (H14, H25,
H33; `board/reviews/fmea-responses-2026-12-10.md` lines 479, 1011, 1298). Registers 35 and 36 are claimed by H33
(line 1297). So this plan takes **40 to 44** and leaves the main word alone. Whoever merges should agree one register
map for all of them.

## 5. The proposed change (NOT applied)

Line numbers are those of the files as they stand on branch `mkvi-features-9xjqow`. The hunks for `drv8353_cfg`
(DRV8353.md section 6) touch the same lines in places. Apply those first, then these.

### 5.1 `fpga/dual/rtl/ads7038_link.v`

```diff
@@ header, after line 26
+//   SLOW INPUTS (2026-12-xx: circuit.py FPGA_MUST "temperature"): once every SLOW_EVERY periods frame 2 asks for
+//   input 3 or 4 (in turn) instead of input 0; chip select rises at its end and samples it [p26, 7.4.3: the input
+//   is chosen by the first five bits]; a third frame brings both converters' results back and asks for input 0,
+//   and chip select then stays low as before. It comes after "done", so the loop is not delayed. 70 clocks.
+//       input 3: converter 1 SENS_C, converter 2 TEMP_MOTOR      input 4: converter 1 TEMP_FET, converter 2 GND
@@ line 33
-module ads7038_link #(parameter DIV = 4, parameter GAP = 22) (
+module ads7038_link #(parameter DIV = 4, parameter GAP = 22, parameter SLOW_EVERY = 32) (
@@ lines 40-41
     output reg         done,                // one clock: da, db, dc and vbus are all new
-    output reg         ready                // the converters are set up
+    output reg         ready,               // the converters are set up
+    output reg  [11:0] slow_a, slow_b,      // a slow input's results: converter 1's, converter 2's
+    output reg  [2:0]  slow_in,             // which input they are (3 or 4)
+    output reg         slow_new             // one clock: slow_a, slow_b, slow_in are new
 );
@@ line 46
-    reg [1:0]  phase;                       // 0: frame 1, 1: frame 2, 2: a register write
+    reg [1:0]  phase;                       // 0: frame 1, 1: frame 2, 2: a register write, 3: a slow frame
+    reg [5:0]  slow_n;                      // periods since the last slow frame
+    reg        slow_due, slow_sel, slow_asked;   // slow_sel: 0 = input 3 next, 1 = input 4
@@ lines 63-66
-        done <= 1'b0;
+        done <= 1'b0; slow_new <= 1'b0;
         if (rst) begin
             state <= S_GAP; init <= 0; phase <= 2'd2; filt_set <= 0; rewrite <= 1'b0; bits <= 0; div <= 0; out <= 0;
             sclk <= 1'b0; cs_n <= 1'b1; mosi <= 1'b0; da <= 0; db <= 0; dc <= 0; vbus <= 0; ready <= 1'b0; sha <= 0; shb <= 0;
+            slow_a <= 0; slow_b <= 0; slow_in <= 0; slow_n <= SLOW_EVERY - 1; slow_due <= 1'b1; slow_sel <= 1'b0; slow_asked <= 1'b0;
@@ lines 78-82
                     end else if (phase == 2'd0) begin                    // frame 1: ask for input 1
                         bits <= 6'd12; out <= {5'b10001, 19'b0}; mosi <= 1'b1;
-                    end else begin                                       // frame 2 (or the first frame of all): ask for input 0
+                    end else if (phase == 2'd1 && slow_due && ready) begin   // frame 2 of a slow period: ask for input 3 or 4
+                        bits <= 6'd12; out <= {2'b10, slow_sel ? 3'b100 : 3'b011, 19'b0}; mosi <= 1'b1; slow_asked <= 1'b1;
+                    end else begin                                       // frame 2, the first frame of all, or a slow frame: ask for input 0
                         bits <= 6'd12; out <= {5'b10000, 19'b0}; mosi <= 1'b1;
@@ lines 104-107
-                end else begin                                           // frame 2 is finished: C and the bus
+                end else if (phase == 2'd1) begin                        // frame 2 is finished: C and the bus
                     if (ready) begin dc <= sha; vbus <= shb; done <= 1'b1; end
-                    ready <= 1'b1; state <= S_HOLD;                      // chip select stays low
+                    ready <= 1'b1;
+                    if (slow_asked) begin cs_n <= 1'b1; state <= S_GAP; div <= 0; phase <= 2'd3; end   // samples the slow input
+                    else state <= S_HOLD;                                // chip select stays low
+                end else begin                                           // the slow frame is finished; input 0 is asked for
+                    slow_a <= sha; slow_b <= shb; slow_in <= slow_sel ? 3'd4 : 3'd3; slow_new <= 1'b1;
+                    slow_sel <= !slow_sel; slow_due <= 1'b0; slow_asked <= 1'b0; state <= S_HOLD;   // chip select stays low
                 end
@@ lines 110-111
             S_HOLD: if (sample) begin
                 cs_n <= 1'b1; state <= S_GAP; div <= 0;
+                if (slow_n == SLOW_EVERY - 1) begin slow_n <= 0; slow_due <= 1'b1; end else slow_n <= slow_n + 1'b1;
```

If a filter change (`rewrite`) falls on a slow period, the slow frame simply waits, because `slow_due` stays set.

### 5.2 `fpga/dual/rtl/cap_fold.v` (new, about 35 lines)

```verilog
`default_nettype none
// THE BULK CAPACITORS' HELD-CURRENT FOLD-BACK (2026-12-xx; ../../board/dual/circuit.py FPGA_MUST
// "held_current_bulk_caps_A"). The two bridges share twelve cans, and with the PWM counters in step their ripple
// adds in full (sim/09_bus_capacitors/DUAL.md, finding 1): 2.52 A a can at 30 A in both (dead time counted),
// against 2.98 A (Panasonic ZSU p2, x 0.85 for 20 to 50 kHz). 2.98 / (2.52 / 30) = 35.5 A each; S_CONT is 66 A
// summed (33 A each, or 66 A in one motor alone), a 7 % margin. Above S_CONT a budget fills in proportion to the
// excess, below it it empties the same way. Full: both windings' limits fold to I_FOLD (channel_core.v) until it
// is empty. B_FULL lets 60 A in both last 2.0 s (board/features.md row O, "60 A peak for a few seconds").
// NO REFERENCE, DESIGN DECISION: Panasonic gives no time over which a burst above the rating may be averaged.
// Linear, not squared: conservative up to 120 A summed; up to 10 % short of a square law at 140 A.
module cap_fold #(
    parameter [16:0] S_CONT = 17'd13107,        // 66 A summed, Q15 of 165 A
    parameter [22:0] B_FULL = 23'd6680000       // 167 a period ((23832 - 13107) >> 6, 60 A both) x 40,000 periods
) (
    input  wire        clk, rst, tick,          // tick: one clock a PWM period
    input  wire [15:0] size0, size1,            // each winding current's size, 0 while that channel is off
    output reg         fold,
    output reg  [22:0] budget
);
    wire [16:0]        s      = {1'b0, size0} + {1'b0, size1};
    wire signed [18:0] excess = $signed({2'b0, s}) - $signed({2'b0, S_CONT});
    wire signed [24:0] next   = $signed({2'b0, budget}) + (excess >>> 6);
    wire               full   = next >= $signed({2'b0, B_FULL});
    always @(posedge clk)
        if (rst) begin budget <= 0; fold <= 1'b0; end
        else if (tick) begin
            budget <= next[24] ? 23'd0 : full ? B_FULL : next[22:0];
            if (full) fold <= 1'b1; else if (next[24] || next == 0) fold <= 1'b0;
        end
endmodule
```

### 5.3 `fpga/dual/rtl/channel_core.v`

```diff
@@ parameters, line 41
-    parameter signed [15:0] I_BRAKE = 16'sd1986           // 10 A: the braking current when a stop is asked for above base speed
+    parameter signed [15:0] I_BRAKE = 16'sd1986,          // 10 A: the braking current when a stop is asked for above base speed
+    // TEMPERATURE (FPGA_MUST "temperature"). TEMP_FET is the TDK B57330V2103F260 to ground with 10 kohm up; the
+    // converter's reference is the same rail, so code = 4096 R / (R + 10k). R/T 8509 (tdk_ntc_smd_0603_standard.pdf p6):
+    // 100 C 0.097381 -> 363; 80 C 0.16681 -> 586; -55 C 44.605 -> 4006.
+    parameter [11:0] FET_END = 12'd363,                   // 100 C: stop at or under (d09's suggestion, not derived)
+    parameter [11:0] T_OPEN  = 12'd4060,                  // over it: colder than -55 C, so open or unplugged
+    parameter [1:0]  T_N     = 2'd2,                      // readings in a row before a temperature fault latches
+    parameter signed [15:0] I_FOLD = 16'sd5958            // 30 A: each winding's limit while cap_fold.v's fold is on
 ) (
@@ ports, after line 55 (i_max)
+    input  wire               fold,           // cap_fold.v (dual_top.v): the bulk capacitors' budget is spent
+    input  wire        [11:0] m_trip,         // register 42: the motor thermistor's trip code (lower = hotter); 0 = none fitted
@@ ports, before line 76 (foc_done)
+    output reg         [15:0] i_size,         // this winding current's size, for cap_fold.v; 0 while off
+    output wire               period,         // one clock a PWM period, always (pwm3's valley)
+    output reg         [11:0] t_fet, t_mot,   // registers 40, 41
+    output reg  signed [15:0] i_eff,          // register 43: the winding limit in force
+    output wire        [15:0] heat,           // register 44
@@ after line 189 (end of the multiplier steps), new block
+    // ---- TEMPERATURES (2026-12-xx). The link reads inputs 3 and 4 in turn, each every 64 periods (3.2 ms).
+    wire [11:0] slow_a, slow_b;
+    wire [2:0]  slow_in;
+    wire        slow_new;
+    reg  [1:0]  t_seen, n_fet, n_mot;                 // t_seen: bit 0 input 3 read since reset, bit 1 input 4
+    reg         fet_bad, mot_bad;                     // latched; clear-faults while off clears them
+    always @(posedge clk) begin
+        if (rst) begin t_fet <= 12'd2048; t_mot <= 12'd4095; t_seen <= 0; n_fet <= 0; n_mot <= 0; fet_bad <= 1'b0; mot_bad <= 1'b0; end
+        else begin
+            if (slow_new && slow_in == 3'd4) begin
+                t_fet <= slow_a; t_seen[1] <= 1'b1;
+                n_fet <= (slow_a > T_OPEN || slow_a <= FET_END) ? ((n_fet == T_N) ? n_fet : n_fet + 1'b1) : 2'd0;
+            end
+            if (slow_new && slow_in == 3'd3) begin
+                t_mot <= slow_b; t_seen[0] <= 1'b1;
+                n_mot <= (m_trip != 0 && (slow_b > T_OPEN || slow_b <= m_trip)) ? ((n_mot == T_N) ? n_mot : n_mot + 1'b1) : 2'd0;
+            end
+            if (n_fet == T_N) fet_bad <= 1'b1;
+            if (n_mot == T_N) mot_bad <= 1'b1;
+            if (clear_fault && state == 2'd0) begin fet_bad <= 1'b0; mot_bad <= 1'b0; end   // set again next clock if still bad
+        end
+    end
+    // The straight line: 62 x (code - FET_END), 70 A at 80 C, 0 at 100 C; never under I_BRAKE so a stop can brake.
+    wire signed [13:0] t_room = $signed({2'b0, t_fet}) - $signed({2'b0, FET_END});
+    wire signed [19:0] t_wide = {{6{t_room[13]}}, t_room};
+    wire signed [19:0] t_line = (t_wide <<< 6) - (t_wide <<< 1);
+    reg  signed [15:0] lim_t;
+    always @(posedge clk) lim_t <= (t_line > 20'sd32767) ? 16'sd32767 : (t_line < I_BRAKE) ? I_BRAKE : t_line[15:0];
+    // THE LIMIT IN FORCE, one register: the least of register 32, the line and the fold. A register so that the
+    // slowest path (i_max -> iq_paced, 15.2 ns, build/report.txt) starts from a flip-flop as before.
+    wire signed [15:0] i_a = (lim_t < i_max) ? lim_t : i_max;
+    always @(posedge clk) i_eff <= (fold && I_FOLD < i_a) ? I_FOLD : i_a;
+    // The winding current's size for the capacitors: the larger plus half the smaller, never under, at most 11.8 % over.
+    wire [15:0] aim = id[15] ? -id : id, aqm = iq[15] ? -iq : iq;
+    wire [15:0] i_big = (aim > aqm) ? aim : aqm, i_small = (aim > aqm) ? aqm : aim;
+    always @(posedge clk) i_size <= run ? i_big + (i_small >> 1) : 16'd0;
+    assign heat = {6'd0, 4'd0, t_seen, (lim_t < i_max), fold, mot_bad, fet_bad};   // dual_top.v puts the budget in 15:10
@@ lines 228-229
-    wire signed [17:0] room_i = i_max - aid;
-    wire signed [17:0] lim1 = i_max - (aid >>> 2) - (aid >>> 3);                     // while the torque current is the larger
+    wire signed [17:0] room_i = i_eff - aid;
+    wire signed [17:0] lim1 = i_eff - (aid >>> 2) - (aid >>> 3);                     // while the torque current is the larger
@@ lines 299-300
-        .miso_a(adc_miso_a), .miso_b(adc_miso_b), .da(d0), .db(d1), .dc(d2), .vbus(vbus), .done(adc_done), .ready(adc_ready));
+        .miso_a(adc_miso_a), .miso_b(adc_miso_b), .da(d0), .db(d1), .dc(d2), .vbus(vbus), .done(adc_done), .ready(adc_ready),
+        .slow_a(slow_a), .slow_b(slow_b), .slow_in(slow_in), .slow_new(slow_new));
+    assign period = valley;
@@ line 305
-        .run_req(run_req && nf2 && !t2 && !tripped && adc_ready && mul_ok),
+        .run_req(run_req && nf2 && !t2 && !tripped && !fet_bad && !mot_bad && (&t_seen) && adc_ready && mul_ok),
```

The comment block at lines 222 to 226 should say "held to the least of i_max (register 32), the temperature line
and the capacitors' fold-back".

### 5.4 `fpga/dual/rtl/dual_top.v`

```diff
@@ header, lines 7-8
-// NOT HERE YET: the gate driver's own serial settings (...), the
-// phase voltage and temperature readings, (clk is taken as 36 MHz: ...).
+// Temperatures (registers 40 to 44) and the bulk capacitors' fold-back (cap_fold.v, shared by both channels).
+// NOT HERE YET: the gate driver's own serial settings (...), the phase voltage readings, (clk ...).
@@ after line 45
+    wire [31:0] size_v;
+    wire [1:0]  period_v;
+    wire        fold;
+    wire [22:0] budget;
+    cap_fold caps (.clk(clk), .rst(rst), .tick(period_v[0]), .size0(size_v[15:0]), .size1(size_v[31:16]), .fold(fold), .budget(budget));
@@ inside the generate block, after line 68
+        wire [11:0] t_fet, t_mot, m_trip;
+        wire signed [15:0] i_eff;
+        wire [15:0] heat, i_size;
+        wire        period;
+        assign size_v[16 * n +: 16] = i_size; assign period_v[n] = period;
@@ can_regs2 instance, line 95
-            .ident_flags(ident_flags), .vbus(vbus));
+            .ident_flags(ident_flags), .vbus(vbus), .t_fet(t_fet), .t_mot(t_mot), .m_trip(m_trip), .i_eff(i_eff),
+            .heat({budget[22:17], heat[9:0]}));
@@ channel_core instance, line 106
-            .status(status), .id(id), .iq(iq), .angle(angle), .speed(speed), .position(position), .vbus(vbus), .foc_done(done[n]));
+            .status(status), .id(id), .iq(iq), .angle(angle), .speed(speed), .position(position), .vbus(vbus), .foc_done(done[n]),
+            .fold(fold), .m_trip(m_trip), .i_size(i_size), .period(period), .t_fet(t_fet), .t_mot(t_mot), .i_eff(i_eff), .heat(heat));
```

### 5.5 `fpga/dual/rtl/can_regs2.v`

```diff
@@ header, after line 14
+//   40 read: TEMP_FET's converter code (lower = hotter)     41 read: TEMP_MOTOR's code
+//   42 the motor thermistor's trip code (0 = none fitted, after reset)   43 read: the winding limit in force
+//   44 read: bit 0 MOSFET thermistor fault, 1 motor thermistor fault, 2 bulk capacitors' fold-back, 3 the
+//      temperature line is under register 32, 5:4 each thermistor read since reset, 15:10 the capacitors' budget >> 17 (50 = full)
@@ ports
+    output reg         [11:0] m_trip,
+    input  wire        [11:0] t_fet, t_mot,
+    input  wire signed [15:0] i_eff,
+    input  wire        [15:0] heat,
@@ read case, line 79
-        ... 6'd32: rd = i_max;
+        ... 6'd32: rd = i_max;
+        6'd40: rd = {4'd0, t_fet}; 6'd41: rd = {4'd0, t_mot}; 6'd42: rd = {4'd0, m_trip}; 6'd43: rd = i_eff; 6'd44: rd = heat;
@@ reset, line 88: add m_trip <= 0;
@@ write case, line 118
                         6'd32: i_max <= value;
+                        6'd42: m_trip <= value[11:0];
```

### 5.6 Source lists, and the simulation's stand-ins

- Add `cap_fold.v` to every list that builds `dual_top`: `fpga/dual/fit.py` line 46, `fpga/dual/build.py` line 57,
  `fpga/dual/test_mul_dsp.py` line 34, `fpga/dual/test_cst.py` line 51, `fpga/dual/tests/test_tang25k_top.py`
  line 77, and `sim/14_closed_loop/rig.py` line 24. Sub-lists that build `channel_core` alone
  (`tests/test_channel_core_props.py` line 112) need no new file.
- `sim/14_closed_loop/sim.cpp`: the converter model already selects any input (`a.mux = first & 7`, line 290), so
  the slow frames work there unchanged. The thermistor is a fixed 10 kΩ (`netlist.py` line 52) and reads 25 °C.
  `TEMP_MOTOR_IN` has only its pull-up, so it reads 4095. With register 42 at 0, that is ignored. **So lessons 14
  to 16 should see no change except the extra frame.** For the new tests (section 6) add one event:
  `else if (k == "ntc") { b.s.res[b.th[ch]].g = 1 / e.value; b.s.cache.clear(); }`. Here `b.th[ch]` is the
  thermistor's index, kept when the netlist's `Thermistor_NTC` resistor is made (netlist.py lines 161 and 162; lesson
  22's branch adds a `rindex` map that does this). The `cache.clear()` is needed because the solver keeps its LU
  factors by switch pattern (sim.cpp lines 55 and 56, the cache, and 74 to 112, `factors()`) and would otherwise use the old resistor. Add a resistor
  "RTM<n>" of 1e12 Ω from `M<n>_TEMP_MOTOR_IN` to GND in the rig, and change it with a `tmot` event the same way.
- `fpga/dual/tests/channel_core_props_harness.cpp` lines 67 and 68: today any input other than 0 answers with
  phase C and the bus code (`else` branch). It must answer input 3 with (cc, `tm`) and input 4 with (`tf`, 0), where
  `tf` defaults to 2048 and `tm` to 4095. Otherwise a run that sets `cc` low would read as a hot MOSFET and refuse to
  run. Its "L" record (lines 105 and 264; line 134 logs `t.i_max` too) must log `i_eff`, not `t.i_max`, because the limit now lags `i_max` by one
  clock.
- `fpga/dual/tests/quad_enc_adc_adc.cpp` and `test_quad_enc_adc.py`: the rule "input 0 when sample arrives, input 1
  one frame later" (test_quad_enc_adc.py line 46) still holds. Any rule that counts two frames a period must allow a
  third on slow periods. Its model must answer inputs 3 and 4.

## 6. The tests that prove it, with known answers

All three are new or extended files. None was run for this study.

### 6.1 `fpga/dual/tests/test_cap_fold.py` (new; Verilator, `cap_fold.v` alone, seconds)

`tick` is pulsed every clock, so millions of periods take seconds. These are known answers from section 4.4. Each
must be exact, because the arithmetic is integer:

| Sizes (counts) | Known answer |
|---|---|
| 11,916 + 11,916 (60 A both) | `fold` rises on tick 40,000, not 39,999 |
| 13,902 + 13,902 (70 A both) | rises on tick 29,171 |
| 6,554 + 6,554 (33 A both); 13,107 + 0 (66 A alone) | budget stays 0 for 10⁶ ticks |
| 13,306 + 0 (67 A alone) | rises on tick 2,226,667 (excess 199, >> 6 = 3) |
| full, then 5,958 + 5,958 (30 A both) | `fold` falls on tick 351,579 |
| full, then 0 + 0 | falls on tick 32,586 |
| a run of random sizes | the budget is always within 0 and B_FULL; it changes only on a tick |

**Planted faults**, each of which must make a named line fail: the shift >> 7 instead of >> 6; `fold` cleared at
B_FULL / 2 instead of 0; S_CONT for 70 A; `size1` left out of the sum.

### 6.2 `fpga/dual/tests/test_channel_core_props.py` (extended; the real `channel_core.v` with the stand-ins)

New rules, with hand figures written into the script:

- **slow**: after ready, the link asks for input 3 or 4 on exactly one period in 32, alternately. It never asks for
  input 3 or 4 in frame 1. On every period, `done` comes at the same clock after `sample` as on a period with no slow
  frame. The loop is not delayed.
- **t-line**: `i_eff` against the tf code, with i_max = 70 A, no fold. 2048 gives 13,902 (i_max); 586 gives 13,826
  (69.6 A); 474 gives 6,882 (34.7 A); 400 gives 2,294 (11.6 A); 380 gives 1,986 (the 10 A floor; 62 × 17 = 1,054 is
  under it).
- **t-fault**: tf = 364 for 10 readings gives no fault. tf = 363 latches `fet_bad` on the 2nd reading (at most
  2 × 64 + 32 periods, 8 ms). The run request drops, and the state leaves RUN within one period. Clear-faults with
  tf still 363 does not let it run. tf = 4060 gives no fault; 4061 does. tm = 4095 with m_trip = 0 gives no fault.
  m_trip = 500 and tm = 500 gives a fault; tm = 501 does not.
- **t-seen**: with run asked from reset, the state does not leave OFF before input 3 and input 4 have each been read once.
- **fold**: with `fold` forced high and i_max = 70 A, `i_eff` = 5,958, and the limit rule holds against 5,958.
- **Planted** (as the file's existing PLANTED list does): `!fet_bad` taken out of the run request (t-fault must fail);
  62 changed to 64 (t-line must fail); `t_seen` taken out (t-seen must fail); `i_eff` replaced by `i_max` in `room_i`
  (fold must fail).

### 6.3 The closed loop: a "heat" part in `sim/14_closed_loop/run.py` (or lesson 15's "limits")

This is the FPGA's code against the board's circuit. To keep the run short, build with `-Gcap_fold.B_FULL=66800`
(1/100). The budget then fills in 400 periods (20 ms) at 60 A in both. The full-size figure is proven by 6.1.

1. Channel 1, rotor locked, asked for 60 A. Channel 2 off. At 10 ms, `ntc1` = 1,451 Ω (85 °C, TDK p6 0.1451),
   which gives code 519. **Known answer:** the limit becomes 62 × 156 = 9,672 counts (48.7 A). The measured current
   settles at 48.7 A ± 1.5 A within 8 ms. A tolerance of 3 % allows for the converter's steps and the loop's ripple.
   One motor at 60 A is under 66 A summed, so no fold.
2. At 25 ms, `ntc1` = 1 GΩ (open). **Known answer:** register 44 bit 0 is set within 8 ms, and channel 1's bridge is
   off within the ramp time after that.
3. A second run: both channels locked, both asked for 60 A. **Known answer:** the fold comes 400 ± 2 periods after
   the sum first passes 66 A. Both currents are at 30 A ± 1.5 A within 1 ms after that (the slew of 8 A a period takes
   4 periods).
4. **Planted:** the same run built with `-Gcap_fold.S_CONT=131071` (fold never) must fail line 3.

**Before running 6.3:** it is a closed-loop Verilator build and run, the heavy kind that loaded the machine today.
6.1 and 6.2 are light.

### 6.4 `board/dual/check.py` part 13

Turn the OPEN lines `held_current_bulk_caps_A` and `temperature` (circuit.py 1291 and 1294) into checks that read
`S_CONT` and `B_FULL` from `cap_fold.v`, and `FET_END` and `T_OPEN` from `channel_core.v`. They then compare those with
DUAL.md's 35.5 A and with the TDK table. **Planted:** an S_CONT for 80 A must fail. Also correct the FPGA_MUST text
"shifts one channel's PWM by half a period" (line 1292) to "a quarter", as DUAL.md finding 5 shows (d04 found this).

## 7. LUT and timing estimate

**Calibration** (from `fpga/dual/build/yosys.log`, 2026-12-10 14:32; LUT4 + ALU per module, own logic only):
`can_regs2` 565 for about 33 registers, so **about 17 places per 16-bit register** with its read path;
`ads7038_link` 111; `channel_core` 2,171; `can_fd` 527; `identify` 3,179. One ALU per bit of an adder or
comparator.

| Block | Where | Estimate (places) | How |
|---|---|---|---|
| Slow frame: counter, three flags, one more input number, phase 3 | `ads7038_link`, each channel | 30 to 50 | 6-bit counter, about 15 LUT of control |
| Temperature: two subtractions, the line, its clamp, two fault tests each, counters, latches | `channel_core`, each | 120 to 170 | 14 + 20 ALU, 2 × ~18 compares, 16 LUT mux, about 25 LUT control |
| `i_eff`: two 16-bit compares and two multiplexers | `channel_core`, each | 50 to 70 | |
| Winding size: two absolute values, a compare, two multiplexers, an add | `channel_core`, each | 90 to 140 | |
| Registers 40 to 44 | `can_regs2`, each | 70 to 100 | 5 read paths, one 12-bit write |
| `cap_fold` | once | 90 to 140 | 17 + 19 + 25 ALU add/sub, one 25-bit compare, 23-bit clamp |
| **Total** | | **about 810 to 1,200** (the rows' sum: each per-channel row twice, `cap_fold` once) | ±25 %, not verified |

**Against the room:** `fit.py` counts 17,436 with the module's top, or about 17,360 without it (its docstring: the top
adds about 75). It passes at 18,000 or less, so **about 640 places are left by fit.py's line**. nextpnr placed 17,436
and failed at 18,759, so at most about 1,320 are left (`fit.py` lines 13 to 23; `board/STATUS.md` FPGA row). **As
written, this change is over fit.py's line and near or over what was seen to place.** This is before
`drv8353_cfg` (about 110 more, DRV8353.md section 6) and the other integration items.

**Ways to make it smaller** (with estimated savings):
1. Show the two temperatures as 8 bits each in one register, and drop register 43: about 50 a channel, 100 in all.
2. Work out the winding size once in `dual_top`, for one channel on even periods and the other on odd, and fill the
   budget every other period with twice the step: about 70 to 100.
3. Fill the budget in larger steps (>> 8, a 21-bit counter): about 10.
4. **Outside this item, and the large one:** the two channels each have their own `can_fd` (527 places each) on one
   CAN bus. One `can_fd` shared by both register sets would free about 500 places. It is not a change for this plan,
   but it is the most likely way to make room for all the integration items together.

**Timing.** The 36 MHz clock can run at 65.7 MHz (seed 1; 14.0 to 15.2 ns over three seeds), slowest path
`i_max` → `iq_paced`, 44 cells (`build/report.txt`; README lines 132 to 138). With `i_eff` registered, that path starts
at `i_eff` and has the same cells, so **no change is expected there**. The new paths are short: the longest is
`cap_fold`'s 25-bit add, then compare, then clamp, about 50 cells in carry chains, roughly 8 to 11 ns by comparison with
the 15.2 ns / 44-cell path. **Today's margin is +82 % (seed 1; +91 % and +98 % on seeds 2 and 3, from README's table), and it is expected to
stay near that.** None of this is verified until
`build.py` runs. Placement moves when the design grows, and the seed spread alone is 8 %.

## 8. Risks and interactions with the other wiring items

| Item | Interaction | What to do |
|---|---|---|
| `drv8353_cfg` (DRV8353.md section 6) | It holds the converter link in reset (`rst || drv_busy`) after each rise of enable. The slow outputs reset with it. | The readings and `t_seen` live in `channel_core` and are not cleared by the link's reset, so nothing is lost. The tick is `valley`, not `adc_done`, for this reason. It changes the same `run_req` line (305) and the status word; apply its hunks first. Status bit 11 is its. |
| `sys_ok` (J1 18) and lesson 21's "latch sys_ok low like tripped" | It adds another term to the same `run_req` line. | Merge both terms. No other conflict. |
| Speed bound, back-EMF ≤ 58 V (FPGA_MUST line 1289) | A temperature stop above base speed goes through the safety block's ramp, which brakes first when `fast` is set (lines 211 to 221). The braking current is clamped by `i_eff`. | Hence the 10 A floor on the line. A fault at 100 °C cannot take the limit below `I_BRAKE`, but the brake itself can still be under 10 A, or zero, while field weakening's current is large (section 4.2, review correction). Field-weakening current is not cut by `i_eff` (section 4.5). |
| FMEA H13 (TRIP answered with a ramp) | No overlap. The temperature stop is meant to be a ramp. | |
| SAMPLE_LAG_SLOW (lesson 03, about 292 clocks) and fpga-8 (two readings a period) | Both make the link busier. Worst case: 292 + 3 × 70 + 22 ≈ 525 clocks, against the 900 of a half period. | It fits. Recheck after both. |
| Lesson 22 (branch `worktree-agent-aaabf56e3ba05300d`) | (a) It proposes register 32's reset value at 66 A. Independent: `i_eff` takes the least. (b) "The converter's offset calibration is never asked for" (its README line 154). Offset is given only "post offset calibration" (SBAS979C p5, as lesson 22 reads it). At 100 °C the code moves 8.6 per °C (d09), so ±2 codes is about ±0.23 °C, but **without calibration no figure exists**. (c) Its `sim.cpp` changes the converter's code sum and adds `rindex`. | Do lesson 22's calibration fix before relying on the thresholds. Merge lesson 22's `sim.cpp` before adding the `ntc` event. Run 6.3 with its tolerances on as well. |
| Lesson 21 (branch `worktree-agent-a5f06cdf5fdd45424`) | Its `sim.cpp` adds fault events in the same dispatch lines (sim.cpp lines 433 to 439) as the `ntc` event. | Merge 21 first; add `ntc` and `tmot` after. |
| FMEA responses (`fmea-responses-2026-12-10.md`): H0/H37 line 37 (IBATT on converter 2 AIN4, a round-robin third frame over inputs 2, 3, 4), H14 line 509 (inputs 4 and 7), H18 line 784 (SUP_REF, from H16's TL431B, on converter 2 AIN4), TRIP_OK line 443 (converter 2 AIN4) | **They all want the same third frame, and four of them want converter 2's AIN4.** | This plan's slow frame keeps both halves of every result and names the input, so a list of inputs (3, 4, 2, 7, ...) can replace the 3/4 alternation with one more counter bit. Converter 2's AIN4 is GND here and only that is assumed. Whoever takes it must change the "input 4" pair, not the rule. The owner should choose which proposal gets converter 2's AIN4. |
| FMEA H33 (winding current-squared-time fold-back, registers 35 and 36, status bit 11) | It is the stalled-motor protection the thermistors cannot give (section 4.2). Its structure is the same as `cap_fold` (a budget, a fold, a release). | Build H33 on a copy of `cap_fold`, per channel, with a square-law step if room allows. Its fold level then joins the `min` for `i_eff`. Registers: see section 4.6. |
| FMEA H33 fix 1 (swap encoder plug pins 9 and 10) | It makes a short to the neighbouring pin read 0 V, which `mot_bad` then catches. | A circuit change. Recommended alongside. |
| Quarter-period PWM shift (DUAL.md finding 5, d04) | If adopted, equal loads ripple 79 % less, and 66 A summed becomes very conservative for them. A motor alone is unchanged. | Then S_CONT could rise for equal loads only, which a plain sum cannot tell apart. Leave as is until lesson 14 checks the shift. |
| `test_channel_core_props.py` | Its "limit" rule models the rule with the logged `t.i_max` at the same clock. `i_eff` lags by one clock, so the rule would fail on the clock after every `i_max` change. The converter stand-in answers inputs 3 and 4 with C and the bus code. | Change the log and the stand-in in the same commit (5.6). Otherwise `make check` fails, and that would not mean the design is wrong. |
| Existing lessons 14 to 16 | The extra frame adds 70 clocks on 1 period in 32. The motor cannot start until both thermistors are read once (about 1.6 ms after the link is ready). | Their scenarios start the run well after that. Any check timed from the first frame should be looked at. |
| `check.py`'s wire check (line 867: `HELD_A`) | It uses FPGA_MUST's 35 A against the 54 A wire. 33 A each is lower, so the check still holds. | None. |

**Risks of the design itself:**
- The budget's length (2 s at 60 A) and the linear fill are design decisions without a reference. Only the first board
  with a thermocouple on a can (d04 check 5) can measure them.
- The board thermistor is slow and reads the board. A motor held still at high current can overheat a MOSFET before it
  reads 100 °C (d09: the junction 56 °C over the heatsink at 70 A held still). Section 4.2 and H33 cover this.
- A motor thermistor wire shorted to a live signal reads plausibly. The trip is then silently defeated (FMEA H33).
- An open MOSFET thermistor stops the channel. That is the safe side, but a cracked 0603 by the MOSFETs (FMEA line
  2385) becomes a "won't run" in the field. That is intended.
- Two converter frames are now ours by assumption: that a register-write-free on-the-fly frame can follow `done`, and
  that chip select may then stay low for most of the period. The second is already assumed today (`ads7038_link.v`
  lines 31 and 32, "NOT VERIFIED").

## 9. What this plan does not cover

- Nothing was built, run or counted. Every place figure is an estimate. The fit and timing claims need `fit.py` and
  `build.py`.
- The capacitors' thermal time constant and the burst length: not published in what was read (d04).
- The 80 °C and 100 °C board limits are d09's suggestion. Lesson 23 (`sim/23_thermal_dual`, committed in f89fa19) has not
  confirmed them against the driver's 114 °C board limit or a chosen heatsink and pad.
- The winding (current-squared-time) fold-back for a stalled motor: H33, a separate item.
- The motor thermistor's curve: not known. Register 42 is a raw code that the host works out from the motor maker's
  sheet.
- Converter gain and offset errors and the 1 % pull-up: at 100 °C, ±1.7 °C from the three 1 % tolerances (d09's table,
  converter error left out). Without the calibration bit, the converter's offset has no figure (lesson 22).
- Whether converter 2's GND reading on input 4 is worth a check (a free "converter 2 answers" test). It is not
  proposed here, to save places.

## 10. Decisions for the owner

- **W1. Fold level and threshold:** 66 A summed held (d04's 7 % margin), folding to 30 A each (row O). Or 70 A summed
  (35 A each, no margin, and then the fold must be under 35 A).
- **W2. Burst length:** 2.0 s at 60 A in both (1.46 s at 70 A). Row O says "a few seconds". This is a decision with no
  reference.
- **W3. MOSFET thermistor line:** 70 A at 80 °C down to a stop at 100 °C board temperature (d09's suggestion), with a
  10 A floor.
- **W4. Room in the FPGA:** accept a trim from section 7, or first share one `can_fd` between the channels (about 500
  places, estimate).
- **W5. Register map:** 40 to 44 here. One map is needed for this plan, drv8353_cfg and the FMEA responses (bits 11 to
  13; registers 35 and 36).
- **W6. Who gets converter 2's AIN4:** GND today, wanted by IBATT, OV_SENSE, SUP_REF and TRIP_OK in the FMEA
  responses.

## Reviewed

Reviewed 2026-12-10, read-only. Nothing was built or run except `pdftotext` and Python arithmetic. Every number in
sections 2 to 7 was checked again: the TDK table (p2, p6), SBAS979C (p5, p6, p26), Panasonic ZSU (p2, p6), the RTL
line numbers, `fit.py`, `build/yosys.log`, `build/report.txt`, DUAL.md, the reviews, d04, d09, and the branches for
lessons 21 and 22. The converter codes, the Q15 counts, the budget's fill and drain times, the test's known answers
and most line citations were right. Corrected:

1. **Place total:** the table's rows add up to 810 to 1,200, not 750 to 1,150 (sections 1 and 7). The conclusion
   (over `fit.py`'s line) does not change.
2. **The 10 A floor does not ensure a 10 A brake.** `iq_lim` is what is left of the limit beside |id_cmd + id_fw|
   (channel_core.v 227 to 231, 258), so above base speed the brake is under 10 A, and zero once field weakening uses
   10 A or more (sections 4.2 and 8). This is a design gap, left open for W3.
3. **The junction temperatures over the heatsink:** d09 gives 20 °C and 56 °C above the heatsink, not above the
   board or thermistor (d09 line 224, and its own correction 4) (sections 4.2 and 8).
4. **Register 44 bits 15:10** read 0 to 50, not 0 to 63 ("64ths"): B_FULL >> 17 = 50 (sections 4.6 and 5.5).
5. **The square-law time at 70 A in both** is 1.32 s, not 1.33 s. Register 32 is already 70 A after reset, so
   "a host that raises it to 70 A" was reworded.
6. **The FMEA response numbers:** line 1011 is H25 (the stop_check change of H24 and H25), not H26. Line 784 is in
   H18's entry, not H16's.
7. **Lesson 23** is committed (f89fa19). It was not uncommitted.
8. **The d09 comparison** in 4.3 said "departs ... so the two agree". It agrees with d09: d09's rule 2 is for the
   board thermistor and its rule 5 leaves the motor's limit to a setting.
9. **The H33 short reading** is a plausible mid-scale value in the FMEA, not a "cold" one.
10. **Line numbers:** the sim.cpp LU cache is at lines 55 and 56 and 74 to 112 (not 52 to 71). The harness's
    converter stand-in is at lines 67 and 68 (not 66 and 67). Line 134 also logs `t.i_max`.
11. **Small items:** 2/8.6 is about ±0.23 °C (not ±0.25). The 1.32 A per own can comes from DUAL.md's table, line 65.
    The cold-row note on the TDK table was reworded: the rows printed before 25 °C are the cold side. The timing
    margin is +82 % today (+91 % and +98 % on seeds 2 and 3), not "+60 to +80 %".

Not corrected, because it is a design choice, but worth a look: the `ads7038_link` hunk's note that a slow frame
"waits" for a filter change. After a register write the link goes to phase 1, so the slow request is taken in the
very next frame. It works either way. The test harness's default `i_max` is 13,903 (line 216), and section 6.2
uses 13,902. A test that leaves the default should expect 13,903.
