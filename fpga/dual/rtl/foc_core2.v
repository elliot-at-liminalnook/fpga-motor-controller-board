`default_nettype none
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
// The current loop, once per PWM period. From three phase currents and the rotor's electrical angle it works out
// three compare values for the PWM. All the multiplying goes through ONE 16 x 16 multiplier, one product per clock,
// and all the adding through ONE adder, so the whole sum takes 66 clocks (1.8 microseconds at 36 MHz).
//
// Number formats. "Q15" is a signed 16-bit number read as a fraction: 32768 would be 1.0.
//   currents  Q15, 1.0 = the converter's full scale
//   voltages  Q15, 1.0 = half the bus voltage (the largest phase voltage plain PWM can make)
//   kp        Q12 (so it can be as large as 8), volts-fraction per current-fraction
//   ki        Q15, already multiplied by the PWM period
//
// The steps, in the usual names:
//   Clarke   three currents -> two at right angles (alpha, beta)
//   Park     turn alpha, beta by the rotor angle -> d (along the magnet) and q (across it: this makes torque)
//   PI       one controller for d and one for q: voltage = kp x error + sum of ki x error
//   inverse Park, inverse Clarke   back to three phase voltages
//   centring ("min-max injection")   shift all three by the same amount so the largest and smallest sit evenly
//            about the middle; this gives 15 % more voltage than plain sine PWM
module foc_core2 #(parameter HALF = 900, parameter W = 11) (
    input  wire               clk, rst,
    input  wire               start,          // one clock: the currents and angle are ready
    input  wire               hold,           // 1: keep the integrators at zero (the bridge is off)
    input  wire signed [15:0] ia, ib, ic,
    input  wire        [15:0] angle,          // electrical angle, 65536 = one turn
    input  wire signed [15:0] id_ref, iq_ref,
    input  wire signed [15:0] kp, ki,
    input  wire               open,           // DUAL
    input  wire signed [15:0] vd_set,         // DUAL
    input  wire signed [15:0] ff,             // DUAL
    input  wire        [15:0] angle_out,      // DUAL
    output reg  signed [15:0] id, iq, vd, vq,
    output reg         [W-1:0] cmp_a, cmp_b, cmp_c,
    output reg                done,
    output wire               mul_checked, mul_bad      // DUAL: the multiplier block's self-check
);
    localparam signed [15:0] INV_SQRT3 = 16'sd18919;   // 1/sqrt(3) in Q15
    localparam signed [15:0] SQRT3_2   = 16'sd28378;   // sqrt(3)/2 in Q15
    localparam signed [15:0] HS        = HALF / 2;
    localparam signed [15:0] HSV       = (HALF * 18919) / 32768;   // DUAL: HALF / 2 x 2 / sqrt 3

    // sine table: 1024 entries of 32767 x sin, in block memory
    reg [15:0] rom [0:1023];
    initial $readmemh("sin1024.hex", rom);
    reg [9:0]  rom_addr;
    reg signed [15:0] rom_q, sin, cos;
    always @(posedge clk) rom_q <= rom[rom_addr];

    // The one multiplier. A product asked for at step n (by loading ma and mb) is ready at step n+3:
    // mpr is the whole product, p15 is it as Q15 x Q15 -> Q15, p12 as Q15 x Q12 gain -> Q15, both limited to 16 bits.
    reg signed [15:0] p15, p12;
    reg signed [31:0] mpr;
    // limit to 16 bits: x fits when its top five bits are all the same (all sign)
    function signed [15:0] sat16(input signed [19:0] x);
        sat16 = (x[19:15] == 5'b00000 || x[19:15] == 5'b11111) ? x[15:0] : x[19] ? -16'sd32768 : 16'sd32767;
    endfunction
    // DUAL: THE MULTIPLIER IS ONE OF THE FPGA'S OWN MULTIPLIER BLOCKS (mul_dsp.v). It keeps what the original keeps
    // in ma and mb, and what it keeps in mp, in registers of its own, so every product is ready at the same step
    // as before. Its self-check goes out to channel_core.v.
    wire signed [44:0] mpw;
    reg  signed [15:0] ma_n, mb_n;
    mul_dsp mul (.clk(clk), .rst(rst), .a({{11{ma_n[15]}}, ma_n}), .b({{2{mb_n[15]}}, mb_n}), .p(mpw), .checked(mul_checked), .bad(mul_bad));
    wire signed [31:0] mp = mpw[31:0];
    always @(posedge clk) begin
        p15 <= sat16(mp >>> 15); p12 <= sat16(mp >>> 12); mpr <= mp;
    end

    // The one adder, used the same way: a sum or difference asked for at step n (xa, xb, xsub) is in "sum" at step
    // n+2 and, limited to 16 bits, in s16 at step n+3. Adding and limiting in one clock was too slow.
    reg signed [16:0] xa, xb;
    reg               xsub;
    reg signed [17:0] sum;
    reg signed [15:0] s16;
    always @(posedge clk) begin
        sum <= xsub ? xa - xb : xa + xb;
        s16 <= sat16(sum);
    end

    // the two integrators: Q30, limited to +-1.0
    // the two integrators, Q30
    reg signed [31:0] integ_d, integ_q;
    reg signed [32:0] isum;
    // limited to -1.0 .. +1.0 in Q30: isum fits when its top three bits are all the same
    wire signed [31:0] iclamp = (isum[32:30] == 3'b000 || isum[32:30] == 3'b111) ? isum[31:0]
                              : isum[32] ? -32'sh40000000 : 32'sh3fffffff;

    // One flip-flop per step, the 1 moving along ("one-hot"): each step's actions then hang off one wire. A plain
    // step counter needed a deep decoder in front of every operand, which was the slowest path.
    reg [65:0] oh;
    reg signed [15:0] ibeta, t1, t3, errd, errq, pd, pq, a, c, valpha, vbeta, e, ne, va, vb, vc, mx, mn, off;
    reg gab, gac, gbc;                                  // va > vb, va > vc, vb > vc
    reg [14:0] fa, fb, fc;                              // DUAL: what each compare value's rounding left over, carried to the next period
    reg ca, cb, cc;                                     // DUAL: 1: the leftovers have added up to a whole step
    reg signed [16:0] pqw;                              // DUAL: the q controller's kp x error, plus the feed-forward
    reg signed [15:0] sin2, cos2;                       // DUAL: of angle_out
    // DUAL: last period's output is at a limit and this period's error pushes further
    wire stuck_d = (vd == 16'sd32767 && !errd[15]) || (vd == -16'sd32768 && errd[15]);
    wire stuck_q = (vq == 16'sd32767 && !errq[15]) || (vq == -16'sd32768 && errq[15]);
    wire signed [15:0] half_alpha = valpha >>> 1;
    function [W-1:0] lim(input signed [15:0] x);
        lim = (x < 0) ? 0 : (x > HALF) ? HALF : x[W-1:0];
    endfunction

    // What goes into the multiplier and the adder at each step. At a step that asks for nothing they get zeros.
    reg signed [16:0] xa_n, xb_n;
    reg               xsub_n;
    always @* begin
        ma_n = 0; mb_n = 0; xa_n = 0; xb_n = 0; xsub_n = 1'b0;
        (* parallel_case *) case (1'b1)
            // sine and cosine from the table (the memory answers one clock after the address)
            oh[2]:  begin xa_n = ib; xb_n = ic; xsub_n = 1'b1; end   // ib - ic
            // Clarke: alpha = ia, beta = (ib - ic) / sqrt 3.   Park: id = alpha cos + beta sin, iq = beta cos - alpha sin
            oh[4]:  begin ma_n = ia; mb_n = cos; end
            oh[5]:  begin ma_n = s16; mb_n = INV_SQRT3; end
            oh[6]:  begin ma_n = ia; mb_n = sin; end
            oh[9]:  begin ma_n = ibeta; mb_n = sin; end
            oh[10]: begin ma_n = ibeta; mb_n = cos; end
            oh[12]: begin xa_n = t1; xb_n = p15; xsub_n = 1'b0; end
            oh[13]: begin xa_n = p15; xb_n = t3; xsub_n = 1'b1; end
            oh[16]: begin xa_n = id_ref; xb_n = id; xsub_n = 1'b1; end
            oh[17]: begin xa_n = iq_ref; xb_n = iq; xsub_n = 1'b1; end
            // the two PI controllers
            oh[20]: begin ma_n = errd; mb_n = ki; end
            oh[21]: begin ma_n = errd; mb_n = kp; end
            oh[22]: begin ma_n = errq; mb_n = ki; end
            oh[23]: begin ma_n = errq; mb_n = kp; end
            oh[26]: begin xa_n = pd; xb_n = integ_d[31:15]; xsub_n = 1'b0; end
            oh[27]: begin xa_n = pqw; xb_n = integ_q[31:15]; xsub_n = 1'b0; end      // DUAL
            // inverse Park: alpha = vd cos - vq sin, beta = vd sin + vq cos
            oh[30]: begin ma_n = vd; mb_n = cos2; end          // DUAL
            oh[31]: begin ma_n = vq; mb_n = sin2; end          // DUAL
            oh[32]: begin ma_n = vd; mb_n = sin2; end          // DUAL
            oh[33]: begin ma_n = vq; mb_n = cos2; end          // DUAL
            oh[34]: begin xa_n = a; xb_n = p15; xsub_n = 1'b1; end
            oh[36]: begin xa_n = c; xb_n = p15; xsub_n = 1'b0; end
            // inverse Clarke: a = alpha, b = -alpha/2 + (sqrt 3 / 2) beta, c = -alpha/2 - (sqrt 3 / 2) beta
            oh[40]: begin ma_n = vbeta; mb_n = SQRT3_2; end
            oh[41]: begin ma_n = vbeta; mb_n = -SQRT3_2; end
            oh[44]: begin xa_n = e; xb_n = half_alpha; xsub_n = 1'b1; end
            oh[45]: begin xa_n = ne; xb_n = half_alpha; xsub_n = 1'b1; end
            // centring: take half of (largest + smallest) off all three
            oh[51]: begin xa_n = mx; xb_n = mn; xsub_n = 1'b0; end
            oh[54]: begin xa_n = va; xb_n = off; xsub_n = 1'b1; end
            oh[55]: begin xa_n = vb; xb_n = off; xsub_n = 1'b1; end
            oh[56]: begin xa_n = vc; xb_n = off; xsub_n = 1'b1; end
            // scale to compare values: HALF/2 + HALF/2 x u
            oh[57]: begin ma_n = s16; mb_n = HSV; end          // DUAL
            oh[58]: begin ma_n = s16; mb_n = HSV; end          // DUAL
            oh[59]: begin ma_n = s16; mb_n = HSV; end          // DUAL
            oh[60]: begin xa_n = HS; xb_n = p15; xsub_n = 1'b0; end
            oh[61]: begin xa_n = HS; xb_n = p15; xsub_n = 1'b0; end
            oh[62]: begin xa_n = HS; xb_n = p15; xsub_n = 1'b0; end
            default: ;
        endcase
    end
    always @(posedge clk) begin xa <= xa_n; xb <= xb_n; xsub <= xsub_n; end      // DUAL: ma, mb are in mul_dsp.v

    // What is kept at each step.
    always @(posedge clk) begin
        done <= 1'b0;
        if (rst) begin
            oh <= 0; integ_d <= 0; integ_q <= 0; id <= 0; iq <= 0; vd <= 0; vq <= 0;
            cmp_a <= HALF / 2; cmp_b <= HALF / 2; cmp_c <= HALF / 2; rom_addr <= 0;
            fa <= 0; fb <= 0; fc <= 0; ca <= 1'b0; cb <= 1'b0; cc <= 1'b0;
        end else begin
            oh <= start ? 66'd1 : {oh[64:0], 1'b0};
            (* parallel_case *) case (1'b1)
                // sine and cosine from the table (the memory answers one clock after the address)
                oh[0]:  rom_addr <= angle[15:6];
                oh[1]:  rom_addr <= angle[15:6] + 10'd256;
                oh[2]:  sin <= rom_q;
                oh[3]:  cos <= rom_q;
                // Clarke: alpha = ia, beta = (ib - ic) / sqrt 3.   Park: id = alpha cos + beta sin, iq = beta cos - alpha sin
                oh[7]:  t1 <= p15;
                oh[10]: rom_addr <= angle_out[15:6];                // DUAL
                oh[11]: rom_addr <= rom_addr + 10'd256; // use the same angle even if the encoder advances
                oh[12]: sin2 <= rom_q;                              // DUAL
                oh[13]: cos2 <= rom_q;                              // DUAL
                oh[8]:  ibeta <= p15;
                oh[9]:  t3 <= p15;
                oh[15]: id <= s16;
                oh[16]: iq <= s16;
                // the two PI controllers
                oh[19]: errd <= s16;
                oh[20]: errq <= s16;
                oh[23]: isum <= integ_d + mpr;
                oh[24]: begin integ_d <= (hold || open) ? 32'sd0 : stuck_d ? integ_d : iclamp; pd <= p12; end      // DUAL
                oh[25]: isum <= integ_q + mpr;
                oh[26]: begin integ_q <= (hold || open) ? 32'sd0 : stuck_q ? integ_q : iclamp; pqw <= p12 + ff; end      // DUAL
                oh[29]: vd <= open ? vd_set : s16;                  // DUAL
                // inverse Park: alpha = vd cos - vq sin, beta = vd sin + vq cos
                oh[30]: vq <= open ? 16'sd0 : s16;                  // DUAL
                oh[33]: a <= p15;
                oh[35]: c <= p15;
                oh[37]: valpha <= s16;
                oh[39]: vbeta <= s16;
                // inverse Clarke: a = alpha, b = -alpha/2 + (sqrt 3 / 2) beta, c = -alpha/2 - (sqrt 3 / 2) beta
                oh[43]: e <= p15;
                oh[44]: ne <= p15;
                oh[47]: begin vb <= s16; va <= valpha; end
                oh[48]: vc <= s16;
                // centring: take half of (largest + smallest) off all three
                oh[49]: begin gab <= va > vb; gac <= va > vc; gbc <= vb > vc; end
                oh[50]: begin
                    mx <= (gab && gac) ? va : (!gab && gbc) ? vb : vc;
                    mn <= (!gab && !gac) ? va : (gab && !gbc) ? vb : vc;
                end
                oh[53]: off <= sum[16:1];
                // scale to compare values: HALF/2 + HALF/2 x u
                oh[60]: {ca, fa} <= fa + mpr[14:0];           // DUAL
                oh[61]: {cb, fb} <= fb + mpr[14:0];           // DUAL
                oh[62]: {cc, fc} <= fc + mpr[14:0];           // DUAL
                oh[63]: cmp_a <= lim(s16 + {15'd0, ca});      // DUAL
                oh[64]: cmp_b <= lim(s16 + {15'd0, cb});      // DUAL
                oh[65]: begin cmp_c <= lim(s16 + {15'd0, cc}); done <= 1'b1; end      // DUAL
                default: ;
            endcase
        end
    end
endmodule
