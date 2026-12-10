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
module motion #(parameter EVERY = 20, parameter CPR = 8192, parameter W = 13) (
    input  wire               clk, rst,
    input  wire               tick,           // one clock per PWM period
    input  wire               hold,           // 1: the bridge is off; the sum is kept at zero
    input  wire [1:0]         mode,
    input  wire [W-1:0]       count,          // the encoder, 0 .. CPR-1
    input  wire signed [15:0] target, limit, g1, g2,
    output reg  signed [15:0] iq_out,
    output reg  signed [31:0] position,
    output reg  signed [15:0] speed
);
    reg [W-1:0] last;
    reg [7:0]   n;
    reg signed [31:0] pos_then, integ;
    wire signed [W:0] raw = {1'b0, count} - {1'b0, last};
    // the shortest way round: a step of more than half a turn is the wrap from CPR-1 to 0 or back
    wire signed [W:0] step = (raw > CPR / 2) ? raw - CPR : (raw < -(CPR / 2)) ? raw + CPR : raw;
    wire signed [15:0] lim = (limit < 0) ? -limit : limit;
    function signed [15:0] clamp(input signed [37:0] x, input signed [15:0] l);
        clamp = (x > l) ? l : (x < -l) ? -l : x[15:0];
    endfunction
    wire signed [31:0] moved = position - pos_then;
    wire signed [31:0] err_now = (mode == 2'd2) ? {{16{target[15]}}, target} - position : {{16{target[15]}}, target} - moved;
    // ONE MULTIPLIER, USED THREE TIMES IN A ROW (2026-12-09). Written as three "*" this module took 3,250 of the
    // FPGA's logic cells per channel, and the two-channel design did not fit the GW5A-25 (23,040). The update
    // happens once a millisecond; three more clocks (83 ns) do not matter.
    reg  signed [31:0] err, mv;
    reg  signed [15:0] ma;
    reg  signed [19:0] mb;
    wire signed [35:0] prod = ma * mb;
    // The errors are kept within +-2^19 counts (64 turns) before multiplying. Beyond that the answer is at its limit
    // anyway for any gain of 2 or more (2 x 2^19 / 16 = 65536, over the largest limit, 32767).
    function signed [19:0] sat20(input signed [31:0] x);
        sat20 = (x > 32'sd524287) ? 20'sd524287 : (x < -32'sd524288) ? -20'sd524288 : x[19:0];
    endfunction
    reg  signed [35:0] p_term, d_term, i_inc;   // the product is 36 bits; nothing wider is needed
    reg  [2:0] phase;                         // 0 idle; 1, 2, 3 the three products; 4 the update
    wire signed [36:0] i_next = integ + (i_inc >>> 8);
    wire signed [15:0] i_lim = clamp(i_next, lim);
    // No wind-up: while the answer is already at the limit and the error would push it further, the sum is not
    // added to. (Clamping the sum alone was not enough: it filled to the limit during a long acceleration and the
    // speed overshot by 10 %, in the closed-loop simulation of 2026-12-09.)
    wire signed [36:0] sum_now = p_term + integ;
    wire stuck = (sum_now > lim && err > 0) || (sum_now < -lim && err < 0);
    always @(*) begin
        case (phase)
            3'd1: begin ma = g1; mb = sat20(err); end
            3'd2: begin ma = g2; mb = sat20(mv); end
            default: begin ma = g2; mb = sat20(err); end
        endcase
    end
    always @(posedge clk) begin
        if (rst) begin
            last <= 0; n <= 0; position <= 0; pos_then <= 0; speed <= 0; integ <= 0; iq_out <= 0; phase <= 0;
            err <= 0; mv <= 0; p_term <= 0; d_term <= 0; i_inc <= 0;
        end else begin
            last <= count;
            position <= position + step;
            case (phase)
                3'd1: begin p_term <= prod >>> 4; phase <= 3'd2; end
                3'd2: begin d_term <= prod >>> 4; phase <= 3'd3; end
                3'd3: begin i_inc <= prod; phase <= 3'd4; end
                3'd4: begin
                    phase <= 3'd0;
                    case (mode)
                        2'd1: begin
                            integ <= hold ? 32'sd0 : stuck ? integ : {{16{i_lim[15]}}, i_lim};
                            iq_out <= clamp(p_term + (stuck ? integ : {{16{i_lim[15]}}, i_lim}), lim);
                        end
                        2'd2: begin integ <= 0; iq_out <= clamp(p_term - d_term, lim); end
                        default: begin integ <= 0; iq_out <= limit; end
                    endcase
                end
                default: ;
            endcase
            if (tick) begin
                n <= (n == EVERY - 1) ? 8'd0 : n + 1'b1;
                if (n == EVERY - 1) begin
                    speed <= moved[15:0];
                    pos_then <= position;
                    err <= err_now; mv <= moved; phase <= 3'd1;
                end
                if (mode == 2'd0) iq_out <= limit;
            end
        end
    end
endmodule
