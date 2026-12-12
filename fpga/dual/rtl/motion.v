`default_nettype none
// The outer loop: from where the motor is and where it should be, the torque-making current to ask for.
// TRIAL: written on 2026-12-09 for the closed-loop simulation (sim/14_closed_loop). The gains' formats and the
// update rate are first choices, not tuned on a motor.
//
//   mode 0  torque    the current target is passed straight through
//   mode 1  speed     current = g1 x (target - speed) / 16 + sum of g2 x (target - speed) / 256
//   mode 2  position  current = g1 x (target - position) / 16 - g2 x speed / 16
// In modes 1 and 2 the result is kept within +-limit (the current-target register, used as the limit).
//
// Units. Position: encoder counts, 8192 to a turn, counted across turns in 32 bits. Speed: counts per EVERY
// periods (20 PWM periods = 1 ms at 20 kHz). Current: Q15 of the converter's full scale, as everywhere else.
// The loop runs once per EVERY periods. Its three multiplications share one multiplier, one after another.
//
// DIRECTION (2026-12-10, audit finding 5). "dir" = 1: the sensor counts down when the windings turn the rotor
// forwards. Each step of the count is then taken the other way, so position, speed (registers 14, 15) and the two
// loops all count the way the windings turn. Without it, speed and position mode were positive feedback with a
// backwards sensor and ran to the current limit. channel_core.v holds dir at 0 while identify.v runs: identify.v
// measures dir from this position, and must see the raw count or a second identification would flip its answer.
// THE MODE OF AN UPDATE is the mode at its tick (2026-12-10): read again 67 clocks later, a change in between fed the
// position error to the speed formula (fpga/dual/tests/test_motion.py, "one mode").
// THE SPEED LOOP'S SUM KEEPS ITS FRACTION (2026-12-10, audit finding 26): g2 x error / 256 was rounded down at each
// update, so with a small g2 positive errors under 256 / g2 were never summed and negative ones always were. The
// 256ths left over are kept (rem) and added into the next product, so the sum is exact over time.
module motion #(parameter EVERY = 20, parameter CPR = 8192, parameter W = 13) (
    input  wire               clk, rst,
    input  wire               tick,           // one clock per PWM period
    input  wire               hold,           // 1: the bridge is off; the sum is kept at zero
    input  wire               dir,            // 1: the count runs backwards (above)
    input  wire [1:0]         mode,
    input  wire [W-1:0]       count,          // the encoder, 0 .. CPR-1
    input  wire signed [15:0] target, limit, g1, g2,
    output reg  signed [15:0] iq_out,
    output reg  signed [31:0] position,
    output reg  signed [15:0] speed,
    output wire at_target
);
    reg [W-1:0] last;
    reg [7:0]   n;
    reg signed [31:0] pos_then, integ;
    wire signed [W:0] raw = {1'b0, count} - {1'b0, last};
    // the shortest way round: a step of more than half a turn is the wrap from CPR-1 to 0 or back
    wire signed [W:0] step0 = (raw > CPR / 2) ? raw - CPR : (raw < -(CPR / 2)) ? raw + CPR : raw;
    wire signed [W:0] step = dir ? -step0 : step0;
    // the limit's size; -32768 has none in 16 bits (its negative wraps back to -32768 and held the answer at full
    // reverse current whatever was asked: review, 2026-12-09), so it is taken as 32767
    wire signed [15:0] lim = (limit == -16'sd32768) ? 16'sd32767 : (limit < 0) ? -limit : limit;
    function signed [15:0] clamp(input signed [37:0] x, input signed [15:0] l);
        reg signed [15:0] bottom;
        begin
            bottom=-l;
            if (x[37]) clamp = !(&x[37:15]) || x[14:0]<bottom[14:0] || l==0 ? bottom : x[15:0];
            else clamp = |x[37:15] || x[14:0]>l[14:0] ? l : x[15:0];
        end
    endfunction
    wire signed [31:0] moved = position - pos_then;
    wire signed [31:0] sensed = mode == 2'd2 ? position : moved;
    wire signed [31:0] err_now = target - sensed;
    // Use full position, including the high word that CAN reads omit.
    assign at_target = mode == 2 && err_now >= -32'sd64 && err_now <= 32'sd64;
    // ONE MULTIPLIER, USED THREE TIMES IN A ROW (2026-12-09). Written as three "*" this module took 3,250 of the
    // FPGA's logic cells per channel, and the two-channel design did not fit the GW5A-25 (23,040). The update
    // happens once a millisecond; a few more clocks do not matter.
    reg  signed [19:0] err, mv;               // kept already held within 20 bits (sat20, below)
    reg  signed [15:0] ma;
    reg  signed [19:0] mb;
    // AND THAT MULTIPLIER IS SERIAL, one bit of mb a clock (2026-12-09): 22 clocks a product, 66 for the three,
    // 1.8 us of the millisecond. Built as one "*" it took about 850 of this module's logic cells, and the two-channel
    // design was still over the GW5A-25. Shift and add: acc gets ma x 2^k for each bit k of mb that is 1, and the top
    // bit, whose weight is -2^19, is taken off instead. 36 bits hold every product exactly, so prod is the same number
    // that ma * mb gave.
    reg  [4:0] k;                             // 0 start; 1 .. 20 bit k-1 of mb; 21 the product is ready
    // Add to the high 16 bits then shift the partial product right.
    // On the last step the multiplier's sign bit has negative weight.
    reg  signed [35:0] acc;
    reg  signed [15:0] mc;
    wire signed [16:0] upper = $signed(acc[35:20]);
    wire signed [16:0] partial = !mb[k-1] ? 17'sd0 : k==20 ? -mc : mc;
    wire signed [16:0] total = upper + partial;
    wire signed [35:0] prod = acc;
    // The errors are kept within +-2^19 counts (64 turns) before multiplying. Beyond that the answer is at its limit
    // anyway for any gain of 2 or more (2 x 2^19 / 16 = 65536, over the largest limit, 32767).
    function signed [19:0] sat20(input signed [31:0] x);
        sat20 = x[31] ? (&x[30:19] ? x[19:0] : 20'h80000) :
                        (|x[30:19] ? 20'h7ffff : x[19:0]);
    endfunction
    // Form P-D at full precision before narrowing. P and D can nearly
    // cancel even when both exceed the current limit. After this point,
    // each term can only be added to a signed 16-bit value then clamped
    // to +/-32767. At +65535 even subtracting 32768 leaves 32767.
    // At -65536 even adding 32767 leaves -32769. Preserve the low
    // fractional byte of I separately for the next update.
    function signed [16:0] sat17(input signed [35:0] x);
        sat17 = x[35] ? (&x[34:16] ? x[16:0] : 17'h10000) :
                        (|x[34:16] ? 17'h0ffff : x[16:0]);
    endfunction
    reg signed [31:0] p_full;
    reg signed [16:0] p_term, i_inc;
    wire signed [35:0] pd = p_full - (prod >>> 4);
    wire signed [15:0] previous = integ[15:0];
    reg  [2:0] phase;                         // 0 idle; 1, 2, 3 the three products; 4 the update
    reg  [1:0] mode_u;                        // the mode at the update's tick
    reg  [7:0] rem, frac;                     // the sum's 256ths: kept, and this update's
    wire signed [17:0] i_next = previous + i_inc;
    wire signed [15:0] i_lim = clamp(i_next, lim);
    // No wind-up: while the answer is already at the limit and the error would push it further, the sum is not
    // added to. (Clamping the sum alone was not enough: it filled to the limit during a long acceleration and the
    // speed overshot by 10 %, in the closed-loop simulation of 2026-12-09.)
    wire signed [17:0] sum_now = p_term + previous;
    wire signed [15:0] neg_lim = -lim;
    wire too_low = !(&sum_now[17:15]) || sum_now[14:0]<neg_lim[14:0] || lim==0;
    wire too_high = |sum_now[17:15] || sum_now[14:0]>lim[14:0];
    wire stuck = sum_now[17] ? (too_low && err[19]) : (too_high && err>0);
    wire signed [16:0] integral = stuck ? previous : i_lim;
    wire signed [17:0] demand = p_term + (mode_u==2 ? 17'sd0 : integral);
    wire signed [15:0] bounded = clamp(demand,lim);
    always @(*) begin
        case (phase)
            3'd1: begin ma = g1; mb = err; end
            3'd2: begin ma = g2; mb = mv; end
            default: begin ma = g2; mb = err; end
        endcase
    end
    always @(posedge clk) begin
        if (rst) begin
            last <= 0; n <= 0; position <= 0; pos_then <= 0; speed <= 0; integ <= 0; iq_out <= 0; phase <= 0;
            err <= 0; mv <= 0; k <= 0; acc <= 0; mc <= 0; p_term <= 0; p_full <= 0; i_inc <= 0; mode_u <= 0; rem <= 0; frac <= 0;
        end else begin
            last <= count;
            position <= position + step;
            if (phase >= 3'd1 && phase <= 3'd3 && k != 5'd21) begin
                if (k == 5'd0) begin acc <= (phase == 3'd3) ? {8'd0, rem, 20'd0} : 36'sd0; mc <= ma; end     // the third: g2 x err + rem
                else begin
                    acc <= {total,acc[19:1]};
                end
                k <= k + 5'd1;
            end else case (phase)
                3'd1: begin p_full <= prod[35:4]; phase <= 3'd2; k <= 5'd0; end
                3'd2: begin p_term <= mode_u==2 ? sat17(pd) : sat17(p_full); phase <= 3'd3; k <= 5'd0; end
                3'd3: begin i_inc <= sat17(prod >>> 8); frac <= prod[7:0]; phase <= 3'd4; k <= 5'd0; end
                3'd4: begin
                    phase <= 3'd0;
                    case (mode_u)
                        2'd1: begin
                            // i_lim is signed and widens with its sign by itself. (It was {..., i_lim}, a concatenation,
                            // which Verilog treats as UNSIGNED: the whole sum went unsigned and every negative answer
                            // came out as +limit, so speed mode could not brake or reverse. fpga/dual/test_motion.py.)
                            integ <= hold ? 32'sd0 : stuck ? integ : i_lim;
                            rem <= hold ? 8'd0 : stuck ? rem : frac;
                            iq_out <= bounded;
                        end
                        2'd2: begin integ <= 0; rem <= 0; iq_out <= bounded; end
                        default: begin integ <= 0; rem <= 0; iq_out <= limit; end
                    endcase
                end
                default: ;
            endcase
            if (tick) begin
                n <= (n == EVERY - 1) ? 8'd0 : n + 1'b1;
                if (n == EVERY - 1) begin
                    speed <= moved[15:0];
                    pos_then <= position;
                    err <= sat20(err_now); mv <= sat20(moved); phase <= 3'd1; k <= 5'd0; mode_u <= mode;
                end
                if (mode == 2'd0) iq_out <= limit;
            end
        end
    end
endmodule
