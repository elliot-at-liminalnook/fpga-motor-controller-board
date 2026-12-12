#!/usr/bin/env python3
"""Writes rtl/foc_core2.v: the two-channel board's copy of ../trial/rtl/foc_core.v, with its differences.

Each difference is one text replacement below. If the original no longer has a line this script changes, it stops,
so the copy cannot silently fall behind the original. Run it after changing either.

usage: make_foc_core2.py [--check]     (--check: fail if rtl/foc_core2.v is not what this script would write)
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).parent
text = (HERE.parent / "trial" / "rtl" / "foc_core.v").read_text()

CHANGES = [
    ("`default_nettype none\n", """`default_nettype none
// THE TWO-CHANNEL BOARD'S COPY of ../../trial/rtl/foc_core.v (2026-12-09), with these differences, each marked "DUAL":
//   - "open": the two voltages are taken from outside (vd_set, 0) and the two controllers rest. identify.v uses it.
//   - FULL VOLTAGE. 1.0 of voltage is now bus / sqrt 3, the most the centred PWM can make without distortion; it
//     was half the bus, and the 15 % above that could not be asked for. Gains worked out for the original are
//     1.1547 times too large here. Top speed on 50.4 V went from 1221 rad/s in the simulation of 2026-12-09.
//   - NO WIND-UP AT THE VOLTAGE LIMIT. While a controller's output is at its limit and the error pushes further,
//     its sum is not added to. Asked to brake hard from top speed, the wound-up sums overshot to 81 A and tripped.
//   - BACK-EMF FED FORWARD. "ff" is added to the q voltage: the voltage the turning motor makes, worked out outside
//     from the speed. Without it a slow loop trails a motor that is speeding up: 15 to 20 % of the torque asked.
//   - THE ANGLE FOR THE WAY BACK IS A PERIOD AHEAD ("angle_out"). The voltages worked out now are applied over the
//     next period, by when the rotor has turned on: 23 degrees at 11,000 rpm with 7 pole pairs.
//   - The compare values' leftovers are carried from one period to the next. One step of a compare value is 28 mV
//     of phase voltage on a 50 V bus. A 40 milliohm motor at 5 A is 200 mV, seven steps: too coarse to measure it
//     by, and coarse for the loop too. Carrying what the rounding leaves over makes the AVERAGE voltage as fine as
//     the sum itself, 32768 steps to half the bus. Found by identify.v in simulation, 2026-12-09.
//   - THE MULTIPLIER IS ONE OF THE FPGA'S OWN MULTIPLIER BLOCKS (mul_dsp.v, 2026-12-10), not built from logic cells.
//     Same products at the same steps. The block checks itself after reset; "mul_checked" and "mul_bad" say how it went.
// Made by fpga/dual/make_foc_core2.py from the original, so the two cannot drift apart unseen: that script fails
// if the original no longer has the lines it changes.
"""),
    ("module foc_core #(", "module foc_core2 #("),
    ("    input  wire signed [15:0] kp, ki,\n",
     "    input  wire signed [15:0] kp, ki,\n    input  wire               open,           // DUAL\n    input  wire signed [15:0] vd_set,         // DUAL\n"),
    ("oh[24]: begin integ_d <= hold ? 32'sd0 : iclamp; pd <= p12; end", "oh[24]: begin integ_d <= (hold || open) ? 32'sd0 : iclamp; pd <= p12; end"),
    ("oh[26]: begin integ_q <= hold ? 32'sd0 : iclamp; pq <= p12; end", "oh[26]: begin integ_q <= (hold || open) ? 32'sd0 : iclamp; pq <= p12; end"),
    ("oh[29]: vd <= s16;", "oh[29]: vd <= open ? vd_set : s16;                  // DUAL"),
    ("oh[30]: vq <= s16;", "oh[30]: vq <= open ? 16'sd0 : s16;                  // DUAL"),
    # full voltage
    ("    localparam signed [15:0] HS        = HALF / 2;\n", "    localparam signed [15:0] HS        = HALF / 2;\n    localparam signed [15:0] HSV       = (HALF * 18919) / 32768;   // DUAL: HALF / 2 x 2 / sqrt 3\n"),
    ("            oh[57]: begin ma_n = s16; mb_n = HS; end\n            oh[58]: begin ma_n = s16; mb_n = HS; end\n            oh[59]: begin ma_n = s16; mb_n = HS; end\n",
     "            oh[57]: begin ma_n = s16; mb_n = HSV; end          // DUAL\n            oh[58]: begin ma_n = s16; mb_n = HSV; end          // DUAL\n            oh[59]: begin ma_n = s16; mb_n = HSV; end          // DUAL\n"),
    # no wind-up, feed-forward
    ("    input  wire signed [15:0] vd_set,         // DUAL\n", "    input  wire signed [15:0] vd_set,         // DUAL\n    input  wire signed [15:0] ff,             // DUAL\n    input  wire        [15:0] angle_out,      // DUAL\n"),
    ("oh[24]: begin integ_d <= (hold || open) ? 32'sd0 : iclamp; pd <= p12; end", "oh[24]: begin integ_d <= (hold || open) ? 32'sd0 : stuck_d ? integ_d : iclamp; pd <= p12; end      // DUAL"),
    ("oh[26]: begin integ_q <= (hold || open) ? 32'sd0 : iclamp; pq <= p12; end", "oh[26]: begin integ_q <= (hold || open) ? 32'sd0 : stuck_q ? integ_q : iclamp; pqw <= p12 + ff; end      // DUAL"),
    ("            oh[27]: begin xa_n = pq; xb_n = integ_q[31:15]; xsub_n = 1'b0; end\n", "            oh[27]: begin xa_n = pqw; xb_n = integ_q[31:15]; xsub_n = 1'b0; end      // DUAL\n"),
    ("    reg gab, gac, gbc;                                  // va > vb, va > vc, vb > vc\n",
     "    reg gab, gac, gbc;                                  // va > vb, va > vc, vb > vc\n"
     "    reg signed [16:0] pqw;                              // DUAL: the q controller's kp x error, plus the feed-forward\n"
     "    reg signed [15:0] sin2, cos2;                       // DUAL: of angle_out\n"
     "    // DUAL: last period's output is at a limit and this period's error pushes further\n"
     "    wire stuck_d = (vd == 16'sd32767 && !errd[15]) || (vd == -16'sd32768 && errd[15]);\n"
     "    wire stuck_q = (vq == 16'sd32767 && !errq[15]) || (vq == -16'sd32768 && errq[15]);\n"),
    # the angle a period ahead
    ("                oh[7]:  t1 <= p15;\n", "                oh[7]:  t1 <= p15;\n                oh[10]: rom_addr <= angle_out[15:6];                // DUAL\n                oh[11]: rom_addr <= rom_addr + 10'd256; // use the same angle even if the encoder advances\n"
     "                oh[12]: sin2 <= rom_q;                              // DUAL\n                oh[13]: cos2 <= rom_q;                              // DUAL\n"),
    ("            oh[30]: begin ma_n = vd; mb_n = cos; end\n            oh[31]: begin ma_n = vq; mb_n = sin; end\n            oh[32]: begin ma_n = vd; mb_n = sin; end\n            oh[33]: begin ma_n = vq; mb_n = cos; end\n",
     "            oh[30]: begin ma_n = vd; mb_n = cos2; end          // DUAL\n            oh[31]: begin ma_n = vq; mb_n = sin2; end          // DUAL\n            oh[32]: begin ma_n = vd; mb_n = sin2; end          // DUAL\n            oh[33]: begin ma_n = vq; mb_n = cos2; end          // DUAL\n"),
    # the leftovers
    ("    reg gab, gac, gbc;                                  // va > vb, va > vc, vb > vc\n",
     "    reg gab, gac, gbc;                                  // va > vb, va > vc, vb > vc\n"
     "    reg [14:0] fa, fb, fc;                              // DUAL: what each compare value's rounding left over, carried to the next period\n"
     "    reg ca, cb, cc;                                     // DUAL: 1: the leftovers have added up to a whole step\n"),
    ("cmp_a <= HALF / 2; cmp_b <= HALF / 2; cmp_c <= HALF / 2; rom_addr <= 0;", "cmp_a <= HALF / 2; cmp_b <= HALF / 2; cmp_c <= HALF / 2; rom_addr <= 0;\n            fa <= 0; fb <= 0; fc <= 0; ca <= 1'b0; cb <= 1'b0; cc <= 1'b0;"),
    ("                oh[63]: cmp_a <= lim(s16);\n                oh[64]: cmp_b <= lim(s16);\n                oh[65]: begin cmp_c <= lim(s16); done <= 1'b1; end\n",
     "                oh[60]: {ca, fa} <= fa + mpr[14:0];           // DUAL\n                oh[61]: {cb, fb} <= fb + mpr[14:0];           // DUAL\n"
     "                oh[62]: {cc, fc} <= fc + mpr[14:0];           // DUAL\n"
     "                oh[63]: cmp_a <= lim(s16 + {15'd0, ca});      // DUAL\n                oh[64]: cmp_b <= lim(s16 + {15'd0, cb});      // DUAL\n"
     "                oh[65]: begin cmp_c <= lim(s16 + {15'd0, cc}); done <= 1'b1; end      // DUAL\n"),
    # the multiplier is one of the FPGA's own multiplier blocks (2026-12-10)
    ("    reg signed [15:0] ma, mb, p15, p12;\n    reg signed [31:0] mp, mpr;\n",
     "    reg signed [15:0] p15, p12;\n    reg signed [31:0] mpr;\n"),
    ("    always @(posedge clk) begin\n        mp <= ma * mb;\n        p15 <= sat16(mp >>> 15); p12 <= sat16(mp >>> 12); mpr <= mp;\n    end\n",
     "    // DUAL: THE MULTIPLIER IS ONE OF THE FPGA'S OWN MULTIPLIER BLOCKS (mul_dsp.v). It keeps what the original keeps\n"
     "    // in ma and mb, and what it keeps in mp, in registers of its own, so every product is ready at the same step\n"
     "    // as before. Its self-check goes out to channel_core.v.\n"
     "    wire signed [44:0] mpw;\n"
     "    reg  signed [15:0] ma_n, mb_n;\n"
     "    mul_dsp mul (.clk(clk), .rst(rst), .a({{11{ma_n[15]}}, ma_n}), .b({{2{mb_n[15]}}, mb_n}), .p(mpw), .checked(mul_checked), .bad(mul_bad));\n"
     "    wire signed [31:0] mp = mpw[31:0];\n"
     "    always @(posedge clk) begin\n        p15 <= sat16(mp >>> 15); p12 <= sat16(mp >>> 12); mpr <= mp;\n    end\n"),
    ("    reg signed [15:0] ma_n, mb_n;\n    reg signed [16:0] xa_n, xb_n;\n", "    reg signed [16:0] xa_n, xb_n;\n"),
    ("    always @(posedge clk) begin ma <= ma_n; mb <= mb_n; xa <= xa_n; xb <= xb_n; xsub <= xsub_n; end\n",
     "    always @(posedge clk) begin xa <= xa_n; xb <= xb_n; xsub <= xsub_n; end      // DUAL: ma, mb are in mul_dsp.v\n"),
    ("    output reg                done\n);", "    output reg                done,\n    output wire               mul_checked, mul_bad      // DUAL: the multiplier block's self-check\n);"),
]
for old, new in CHANGES:
    if text.count(old) != 1:
        raise SystemExit(f"the original has changed: expected exactly one of\n{old}")
    text = text.replace(old, new)
out = HERE / "rtl" / "foc_core2.v"
if "--check" in sys.argv:
    sys.exit(0 if out.read_text() == text else "rtl/foc_core2.v is not what make_foc_core2.py writes: run it")
out.write_text(text)
